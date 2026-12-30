"""Try the robot in your browser, on your own computer:  python tryit.py
It runs the robot's own code from ../firmware/lib/brain against the simulated robot. Nothing is sent to the internet.

Two scenes: "Learn to balance" and "Drive by phone". "Car" puts it on two casters and drives it without balancing.
Leave it open while you edit brain.cpp, settings.h or gains.h: save the file and the page runs the new code within a second.
Stop it with Ctrl+C."""
import argparse, json, math, os, queue, re, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import numpy as np
import brain, robot
from sim import Sim

ZERO = np.array([0])
MODES = dict(pid=brain.PID, cnn=brain.CNN, car=brain.CAR)
WEB, MESHES = os.path.join(robot.HERE, "web"), os.path.join(robot.HERE, "meshes")
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".stl": "model/stl", ".txt": "text/plain; charset=utf-8"}
TOY = (0.95, 0.0, 0.055)        # the teddy: x, y and radius in m
EYES = 0.036                    # m from the axle to the front of the distance sensor
SIGHT = 1.03                    # m, as far as the robot waits for an echo


def stop_distance():
    """STOP_DISTANCE in cm, from the robot's config.h."""
    with open(os.path.join(robot.HERE, "..", "firmware", "include", "config.h"), encoding="utf-8") as f: return float(re.search(r"#define STOP_DISTANCE\s+(\d+)", f.read())[1])


class World:
    """One robot in one room, running in real time in its own thread."""
    def __init__(self, seed=None):
        self.todo = queue.Queue(); self.fresh = threading.Condition(); self.now = "{}"; self.count = 0
        self.seed = int(time.time()) if seed is None else seed; self.stop_cm = stop_distance()
        self.scene, self.mode, self.paws, self.note, self.note_ends = "learn", brain.PID, True, "", 0
        self.code = brain.stamp(); self.build()

    def build(self):
        cfg = robot.load(bumpers=self.paws, casters=self.mode == brain.CAR)
        if self.scene == "drive": x, y, r = TOY; cfg["scenery"] = f'<geom name="toy" type="cylinder" pos="{x} {y} .07" size="{r} .07" friction=".5 .003 .0001"/>'
        self.sim = Sim(1, cfg, seed=self.seed, threads=1); self.new_brain(); self.restart()

    def new_brain(self): self.b = brain.Brains(1, self.mode); self.gains = self.b.default_gains()

    def restart(self):
        """Back to the start of the scene: leaning on a paw and switched off, or standing and ready to drive."""
        self.t = self.tries = 0; self.note_ends = min(self.note_ends, .01); self.on = self.scene == "drive"; self.place()
        if self.on: self.tries = 1

    def place(self):
        learn = self.scene == "learn"
        self.sim.reset(ZERO, tilt=None if learn and self.paws else 0.0, on_bumper=learn and self.paws)
        self.skill = min(1, .06 + .1 * max(self.tries - 1, 0)) if learn else 1.0      # it gets better with every try
        self.b.set_gains(self.gains * self.skill); self.b.start(ZERO, self.sim.zero)
        self.down = self.up = self.age = 0.0; self.drive = self.turn = 0.0; self.asked = -9.0; self.close = False

    def do(self, c):
        k, v = c.get("do"), c.get("value")
        if k == "drive":
            self.drive = float(np.clip(float(c.get("d", 0)), -.4, .4)); self.turn = float(np.clip(float(c.get("t", 0)), -2.5, 2.5)); self.asked = time.time()
        elif k == "switch":
            self.on = not self.on
            if self.on: self.tries += 1; self.place()
        elif k in ("nudge", "shove"): self.sim.push(ZERO, (-1 if c.get("back") else 1) * (.1 if k == "nudge" else .5))
        elif k == "restart": self.restart()
        elif k == "robot": self.seed += 1; self.build()
        elif k == "scene" and v in ("learn", "drive"): self.scene = v; self.mode = brain.PID if v == "learn" and self.mode == brain.CAR else self.mode; self.build()
        elif k == "mode" and v in MODES:
            self.mode = MODES[v]
            if v == "car": self.scene, self.paws = "drive", True      # the casters sit in the paws
            self.build()
        elif k == "paws": self.paws = bool(v) or self.mode == brain.CAR; self.build()

    def gap(self):
        """What the distance sensor would say, in cm, or -1 with nothing in front."""
        if self.scene != "drive": return -1
        x, y = self.sim.state[0, 1:3]; a = float(self.sim.yaw[0]); dx, dy = TOY[0] - x - EYES * math.cos(a), TOY[1] - y - EYES * math.sin(a); d = math.hypot(dx, dy)
        off = abs((math.atan2(dy, dx) - a + math.pi) % (2 * math.pi) - math.pi)
        return max(d - TOY[2], .02) * 100 if d - TOY[2] < SIGHT and off < math.radians(7.5) + math.asin(min(1, TOY[2] / d)) else -1

    def reload(self):
        self.code = brain.stamp()
        try: self.new_brain(); self.restart(); self.note = "Your new code is running."; self.stop_cm = stop_distance()
        except brain.CompileError as e: self.note = "Your change doesn't compile, so the old code is still running:\n" + str(e)
        print(self.note, flush=True)

    def step(self):
        s = self.sim; gap = self.gap(); held = time.time() - self.asked < .6       # like the phone: no signal, no driving
        d, t = (self.drive, self.turn) if held else (0.0, 0.0)
        self.close = 0 <= gap < self.stop_cm + (15 if self.close else 0)            # the same rule as in main.cpp
        if d > 0 and self.close: d = 0.0
        self.b.ask(d, t); left, right = self.b.step(s.raw)
        if not self.on: left, right = left * 0, right * 0
        s.step(left, right); self.t += robot.DT; k = self.b.look(); self.running = bool(k["running"][0]) and self.on; lean = abs(math.degrees(s.lean[0]))
        # It has failed when it lies on a paw or on the floor, or has run away while still learning
        self.age += robot.DT * self.on; slow = self.skill < 1 and self.age > 6        # still rocking: try again
        lying = slow or not self.running or abs(s.true_tilt[0]) > s.rest - math.radians(1.5) or (self.skill < 1 and abs(s.x[0]) > .4)
        self.down = self.down + robot.DT if self.on and lying else 0.0; self.up = self.up + robot.DT if self.on and lean < 6 and self.running else 0.0
        if self.up > .5 and self.skill < 1: self.age = 0; self.skill = min(1, self.skill + robot.DT / 6); self.b.set_gains(self.gains * self.skill)       # and with practice
        why = self.b.stuck() if self.on else 0
        if why: self.note = ("It was speeding away" if why == 2 else "A wheel was blocked") + ", so the motors were cut. Here it starts again by itself. The real robot stays off until you press Stop, then Start."; self.note_ends = self.t + 8
        elif self.note_ends and self.t > self.note_ends: self.note = ""; self.note_ends = 0
        if self.down > 1.2: self.tries += 1; self.place()
        self.last = dict(q=[round(float(v), 5) for v in s.state[0, 1:1 + s.nq]], scene=self.scene, mode=next(k for k, m in MODES.items() if m == self.mode), paws=self.paws, on=self.on, tries=self.tries,
                         skill=round(self.skill, 2), steady=self.up > 1.5, tilt=round(math.degrees(s.lean[0]), 1), speed=round(float(s.true_speed[0]) * 100), moved=round(float(s.x[0]) * 100),
                         gap=round(gap), stop=self.close, note=self.note)

    def tell(self):
        with self.fresh: self.now = json.dumps(self.last); self.count += 1; self.fresh.notify_all()

    def run(self):
        n = 0; t0 = time.time()
        while True:
            while not self.todo.empty():
                try: self.do(self.todo.get())
                except (TypeError, ValueError): pass
            if n % 100 == 0 and brain.stamp() != self.code: self.reload()
            self.step(); n += 1
            if n % 4 == 0: self.tell()
            wait = t0 + n * robot.DT - time.time()
            if wait > 0: time.sleep(wait)
            elif wait < -.5: t0 = time.time() - n * robot.DT


def handler(world):
    class Page(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def mine(self):     # only pages opened from this computer
            ok = self.headers.get("Host", "").rsplit(":", 1)[0] in ("localhost", "127.0.0.1")
            if not ok: self.send_error(403)
            return ok

        def send(self, body, kind):
            self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-cache"); self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            if not self.mine(): return
            path = urlparse(self.path).path
            if path == "/robot":
                c = robot.load(bumpers=True, casters=True); return self.send(json.dumps(dict(look=c["look"], wheel=c["wheel_diameter"] / 2000, side=c["wheel_centre_x"] / 1000, toy=TOY)).encode(), "application/json")
            if path == "/live": return self.live()
            name = os.path.basename(path) or "index.html"; folder = MESHES if path.startswith("/meshes/") else WEB; full = os.path.join(folder, name); kind = TYPES.get(os.path.splitext(name)[1])
            if not kind or not os.path.isfile(full): return self.send_error(404)
            with open(full, "rb") as f: self.send(f.read(), kind)

        def live(self):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-cache"); self.end_headers(); seen = -1
            try:
                while True:
                    with world.fresh: world.fresh.wait_for(lambda: world.count != seen); seen, text = world.count, world.now
                    self.wfile.write(f"data: {text}\n\n".encode()); self.wfile.flush()
            except OSError: pass        # the page was closed

        def do_POST(self):
            if not self.mine(): return
            try: c = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 2000)))
            except ValueError: return self.send_error(400)
            if isinstance(c, dict): world.todo.put(c)
            self.send_response(204); self.end_headers()
    return Page


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", type=int, default=8000); p.add_argument("--no-browser", action="store_true", help="only print the address"); a = p.parse_args()
    print("Getting the robot ready. The first start can take a minute or two.", flush=True)
    try: world = World()
    except brain.CompileError as e: raise SystemExit(f"The robot's code doesn't compile:\n{e}")
    ThreadingHTTPServer.daemon_threads = True; ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
    try: server = ThreadingHTTPServer(("127.0.0.1", a.port), handler(world))
    except OSError: server = ThreadingHTTPServer(("127.0.0.1", 0), handler(world))       # that port is taken: use any free one
    threading.Thread(target=server.serve_forever, daemon=True).start(); url = f"http://localhost:{server.server_address[1]}"
    print(f"Open {url} in your browser. Stop with Ctrl+C.", flush=True)
    if not a.no_browser: webbrowser.open(url)
    try: world.run()
    except KeyboardInterrupt: print("\nStopped.")


if __name__ == "__main__": main()
