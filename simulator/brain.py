"""Runs the robot's own C++ brain (../firmware/lib/brain) inside the simulator.
It is compiled again whenever you change it, so the simulator always runs the code that goes on the ESP32."""
import ctypes, glob, hashlib, os, re, shutil, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "..", "firmware", "lib", "brain")
GAINS = ("Kp", "Ki", "Kd", "K_pos", "K_speed")
PID, CNN, CAR = 0, 1, 2
F = ctypes.POINTER(ctypes.c_float)


def sources(): return sorted(glob.glob(os.path.join(FOLDER, "*.h")) + glob.glob(os.path.join(FOLDER, "*.cpp"))) + [os.path.join(HERE, "bridge.cpp")]


def stamp():
    """Changes whenever the code does."""
    h = hashlib.sha256()
    for p in sources():
        with open(p, "rb") as f: h.update(f.read())
    return h.hexdigest()[:16]


def compiler():
    for c in (os.environ.get("CXX"), "g++", "clang++"):
        if c and shutil.which(c): return [c]
    try: import ziglang  # noqa: F401  a small C++ compiler that pip installs
    except ImportError: sys.exit("No C++ compiler found. Run:  python -m pip install ziglang")
    return [sys.executable, "-m", "ziglang", "cc"]      # "cc" skips building the C++ library, which this code doesn't use


class CompileError(Exception): pass


def compile_brain():
    """Returns the compiled library's path. Raises CompileError with the compiler's own words."""
    ext = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
    folder = os.path.join(HERE, "build"); os.makedirs(folder, exist_ok=True); out = os.path.join(folder, f"brain_{stamp()}{ext}")
    if os.path.exists(out): return out
    for old in glob.glob(os.path.join(folder, "brain_*")):
        try: os.remove(old)
        except OSError: pass        # Windows keeps a loaded library locked
    tmp = os.path.join(folder, f"new_{os.getpid()}{ext}")
    cmd = compiler() + ["-std=c++14", "-O2", "-shared", "-Wall", "-o", tmp, os.path.join(HERE, "bridge.cpp")] + ([] if sys.platform == "win32" else ["-fPIC"])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise CompileError(r.stderr.strip() or r.stdout.strip())
    if r.stderr.strip(): print(r.stderr.strip())
    os.replace(tmp, out); return out


def load():
    lib = ctypes.CDLL(compile_brain()); P, I = ctypes.c_void_p, ctypes.c_int
    for name, args in dict(brains_free=[P], brains_start=[P, I, ctypes.c_float], brains_sense=[P, I] + [F] * 5, brains_seen=[P, I, F], brains_act=[P, I, F, F, F],
                           brains_ask=[P, I, F, F], brains_mode=[P, I, I], brains_arm=[P, I, I], brains_gains=[P, I, F], brains_look=[P, I, F], brain_defaults=[F]).items():
        getattr(lib, name).argtypes = args; getattr(lib, name).restype = None
    lib.brain_stuck.argtypes = [P]; lib.brain_stuck.restype = I; lib.brain_switch.argtypes = [P, I]; lib.brain_switch.restype = I
    lib.brain_size.restype = I; lib.brains_new.argtypes = [I]; lib.brains_new.restype = P; lib.brain_cnn.argtypes = [F]; lib.brain_cnn.restype = ctypes.c_float
    for n in ("brain_dt", "brain_wheel_radius", "brain_counts", "brain_max_speed", "brain_car_speed"): getattr(lib, n).restype = ctypes.c_float
    return lib


def arr(v, n): return np.ascontiguousarray(np.broadcast_to(np.asarray(v, np.float32), n), np.float32)
def ptr(a): return a.ctypes.data_as(F)


class Brains:
    """The same brain in n robots."""
    LOOK = ("tilt", "rate", "pos", "speed", "goal_pos", "goal_speed", "trim", "command", "running", "heading")

    def __init__(self, n=1, mode=PID, gains=None):
        self.n = n; self.lib = load(); self.b = self.lib.brains_new(n); self.mode = mode
        self.lib.brains_mode(self.b, n, mode)
        if gains is not None: self.set_gains(gains)
        self.see = np.zeros((n, 5, 16), np.float32); self._look = np.zeros((n, 10), np.float32); self.l = np.zeros(n, np.float32); self.r = np.zeros(n, np.float32)

    def __del__(self):
        if getattr(self, "b", None): self.lib.brains_free(self.b); self.b = None

    def default_gains(self):
        g = np.zeros(5, np.float32); self.lib.brain_defaults(ptr(g)); return g

    def set_gains(self, g): self.lib.brains_gains(self.b, self.n, ptr(arr(g, (self.n, 5))))
    def start(self, idx, zero):
        for i in np.atleast_1d(idx): self.lib.brains_start(self.b, int(i), float(zero[i]))

    def ask(self, drive=0.0, turn=0.0): d, t = arr(drive, self.n), arr(turn, self.n); self.lib.brains_ask(self.b, self.n, ptr(d), ptr(t))
    def arm(self, on): self.lib.brains_arm(self.b, self.n, int(on))
    def switch(self, mode): return bool(self.lib.brain_switch(self.b, mode))      # the first robot's, as the phone does it
    def stuck(self): return self.lib.brain_stuck(self.b)      # the first robot's: 0 no, 1 a wheel was blocked, 2 it ran away
    def sense(self, raw): v = [arr(x, self.n) for x in raw]; self.lib.brains_sense(self.b, self.n, *map(ptr, v))
    def seen(self): self.lib.brains_seen(self.b, self.n, ptr(self.see)); return self.see

    def fresh_sense(self, idx, raw):
        """First reading for the robots that just started again, without giving the others a second one."""
        idx = np.atleast_1d(idx); out = np.zeros((len(idx), 5, 16), np.float32)
        for j, i in enumerate(idx):
            v = [arr(x[i], 1) for x in raw]; at = ctypes.c_void_p(self.b + int(i) * self.lib.brain_size())
            self.lib.brains_sense(at, 1, *map(ptr, v)); self.lib.brains_seen(at, 1, ptr(out[j:j + 1]))
        return out

    def act(self, cnn=None):
        c = None if cnn is None else arr(cnn, self.n)
        self.lib.brains_act(self.b, self.n, None if c is None else ptr(c), ptr(self.l), ptr(self.r)); return self.l.copy(), self.r.copy()

    def step(self, raw): self.sense(raw); return self.act()
    def look(self): self.lib.brains_look(self.b, self.n, ptr(self._look)); return dict(zip(self.LOOK, self._look.T.copy()))


def save_gains(values):
    """Writes gains.h, which the robot and the simulator both read."""
    p = os.path.join(FOLDER, "gains.h"); s = open(p, encoding="utf-8").read()
    for name, v in zip(("KP", "KI", "KD", "K_POS", "K_SPEED"), values): s = re.sub(rf"(#define GAIN_{name}\s+)\S+", lambda m: f"{m[1]}{v:.3f}f", s)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(s)
