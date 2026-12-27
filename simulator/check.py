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

def blocked(mode, degrees, side=None):
    """Seconds until the motors are cut when it leans and its wheels can't turn. Then it must stay off for 10 s, and start again only after Stop and Start."""
    q = brain.Brains(1, mode); a = np.radians(degrees); raw = [0, -9.81 * np.sin(a), 9.81 * np.cos(a), 0, 0]; q.start([0], np.zeros(1)); cut = None; stays = True
    for t in range(int(16 / robot.DT)):
        if side is not None: raw[3 + side] += 3        # one wheel turns, the other is blocked
        l, r = q.step(raw); on = abs(l[0]) + abs(r[0]) > 0
        if cut is None: cut = t * robot.DT if not on else None
        else: stays &= not on
    return cut, cut is not None and cut < 2.5 and stays and restarts(q, raw)

def restarts(q, raw):
    """After such a cut it must need Stop and Start."""
    again = True
    if q.stuck():
        up = [0, 0, 9.81, raw[3], raw[4]]; go = lambda s: [q.step(up) for _ in range(int(s / robot.DT))]
        go(2); again = q.look()["running"][0] == 0; q.arm(0); go(.1); q.arm(1); go(2); again &= q.look()["running"][0] == 1
    return again

def runs_away(mode, way):
    """Seconds until the motors are cut when it leans one way on a paw and speeds off the other way."""
    q = brain.Brains(1, mode); a = np.radians(9) * -way; raw = [0, -9.81 * np.sin(a), 9.81 * np.cos(a), 0, 0]; q.start([0], np.zeros(1)); cut = None; stays = True
    for t in range(int(10 / robot.DT)):
        if cut is None: raw[3] += way * .7 * robot.DT / (2 * np.pi * L.brain_wheel_radius()) * L.brain_counts(); raw[4] = raw[3]
        l, r = q.step(raw); on = abs(l[0]) + abs(r[0]) > 0
        if cut is None: cut = t * robot.DT if not on else None
        else: stays &= not on
    return cut, cut is not None and cut < 1 and q.stuck() == 2 and stays and restarts(q, raw)

for name, mode in (("PID", brain.PID), ("CNN", brain.CNN)):
    r = [blocked(mode, d, s) for d, s in ((12, None), (-12, None), (20, None), (-20, None), (12, 0), (12, 1), (35, None))]
    check(f"{name} cuts the motors when a wheel is blocked, and stays off", all(x[1] for x in r), "after " + ", ".join("never" if x[0] is None else f"{x[0]:.1f}" for x in r) + " s")
for name, mode in (("PID", brain.PID), ("CNN", brain.CNN)):
    r = [runs_away(mode, w) for w in (1, -1)]
    check(f"{name} cuts the motors when it runs away, and stays off", all(x[1] for x in r), "after " + ", ".join("never" if x[0] is None else f"{x[0]:.1f}" for x in r) + " s")
for name, mode in (("PID", brain.PID), ("CNN", brain.CNN)):
    r = report(mode, n=60, log=lambda s: None); hard = "Recover from a 0.4 m/s knock"; worst = min((q for q in r if q != hard), key=lambda q: r[q][0])
    check(f"{name} balances", r[worst][0] > .9, f"worst: {worst}, {r[worst][0]:.0%}. A hard 0.4 m/s knock isn't part of this check: {r[hard][0]:.0%}")
sys.exit(0 if ok else 1)
