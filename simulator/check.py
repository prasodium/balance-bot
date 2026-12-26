"""Checks that the robot's code, the network and the simulator agree:  python check.py   (about a minute)"""
import os, sys
import numpy as np
import brain, robot
from sim import Sim
from test import report

ok = True
def check(name, good, note=""):
    global ok; ok &= bool(good); print(("pass  " if good else "FAIL  ") + name + (f"  ({note})" if note else ""))


b = brain.Brains(1); cfg = robot.load(); L = b.lib
check("The robot's code compiles", True)
check("Same time step", abs(L.brain_dt() - robot.DT) < 1e-9, f"{robot.DT*1000:g} ms")
check("Same wheel size in robot.json and settings.h", abs(L.brain_wheel_radius() * 2000 - cfg["wheel_diameter"]) < 1e-3)
check("Same encoder counts in robot.json and settings.h", abs(L.brain_counts() - cfg["motor"]["encoder_counts_per_wheel_turn"]) < 1e-3)

try:
    import torch
    from train import Policy
    z = np.load(os.path.join(brain.HERE, "cnn.npz")); p = Policy(); names = dict(c1w=p.c1.weight, c1b=p.c1.bias, c2w=p.c2.weight, c2b=p.c2.bias, d1w=p.d1.weight, d1b=p.d1.bias, d2w=p.d2.weight, d2b=p.d2.bias)
    with torch.no_grad():
        for k, v in names.items(): v.copy_(torch.tensor(z[k]))
        x = np.random.default_rng(0).normal(0, 1, (200, 5, 16)).astype(np.float32); a = p(torch.from_numpy(x)).numpy()
    c = np.array([L.brain_cnn(brain.ptr(np.ascontiguousarray(v))) for v in x]); check("The network on the robot matches the trained one", np.abs(a - c).max() < 1e-4, f"largest difference {np.abs(a-c).max():.1e}")
except ImportError: print("skip  PyTorch isn't installed, so the network wasn't compared")

s = Sim(1, vary=0); s.reset([0], tilt=.05); b.start([0], s.zero)
for _ in range(60): s.step(*b.step(s.raw))
k = b.look(); check("Tilt and distance have the right sign", abs(k["tilt"][0] - s.true_tilt[0]) < .02 and abs(k["pos"][0] - s.x[0]) < .01)
b.start([0], s.zero); s.reset([0], tilt=1.0); b.sense(s.raw); left, right = b.act(); check("It cuts the motors when it has fallen", left[0] == right[0] == 0)
for name, mode in (("PID", brain.PID), ("CNN", brain.CNN)):
    r = report(mode, n=60, log=lambda s: None); hard = "Recover from a 0.4 m/s knock"; worst = min((q for q in r if q != hard), key=lambda q: r[q][0])
    check(f"{name} balances", r[worst][0] > .9, f"worst: {worst}, {r[worst][0]:.0%}. A hard 0.4 m/s knock isn't part of this check: {r[hard][0]:.0%}")
sys.exit(0 if ok else 1)
