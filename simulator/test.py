"""Report card for the robot's code on 300 simulated robots that differ from each other:
  python test.py pid      python test.py cnn      add --no-bumpers for the robot without its training bumpers"""
import argparse, math
import numpy as np
import robot
from brain import Brains, PID, CNN
from sim import Sim


def report(mode, n=300, seed=99, bumpers=None, log=print, gains=None, only=None):
    every = np.arange(n); out = {}; cfg = robot.load(bumpers=bumpers)

    def go(name, secs, tilt=None, bumper=None, knock=0, drive=0):
        if only and only.lower() not in name.lower(): return
        s = Sim(n, cfg, seed=seed); s.reset(every, tilt=tilt, on_bumper=bumper); b = Brains(n, mode, gains); b.start(every, s.zero)
        steps = int(secs / robot.DT); T, W, X = [], [], []; low = np.zeros(n, bool)
        for t in range(steps):
            if drive and t == 300: b.ask(drive)
            if knock and t == 400: s.push(every, s.rng.choice([-1, 1], n) * knock)
            s.step(*b.step(s.raw)); low |= s.fallen
            if t > steps - 300: k = b.look(); low |= k["running"] == 0; T.append(np.degrees(s.lean)); W.append(np.degrees(s.true_tilt)); X.append(s.x - k["goal_pos"])
        T, X = np.array(T), np.array(X); resting = np.abs(np.array(W)).mean(0) > 10    # lying on a bumper (12 degrees) isn't balancing
        ok = (np.abs(T) < 9).all(0) & ~low & ~resting
        extra = f"wobble {np.sqrt((T[:, ok]**2).mean()):.1f} deg, within {np.percentile(np.abs(X[:, ok]), 90)*100:.0f} cm of its spot" if ok.any() else ""
        out[name] = (float(ok.mean()), float(np.percentile(np.abs(X[:, ok]), 90)) if ok.any() else 9.0); log(f"  {name:34s} {ok.sum():3d} of {n}   {extra}")

    go("Stand still for 10 s", 10, tilt=0.0)
    if cfg["bumpers"]: go("Get up from a bumper", 6, bumper=True)
    else: go("Let go while leaning 6 degrees", 6, tilt=math.radians(6))
    go("Recover from a 0.1 m/s knock", 6, tilt=0.0, knock=.1)
    go("Recover from a 0.2 m/s knock", 6, tilt=0.0, knock=.2)
    go("Recover from a 0.4 m/s knock", 6, tilt=0.0, knock=.4)
    top = round(Brains(1).lib.brain_max_speed(), 3); go(f"Drive at {top:g} m/s", 7, tilt=0.0, drive=top)
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("kind", choices=["pid", "cnn"]); a.add_argument("--no-bumpers", action="store_true"); a.add_argument("--only", help="run one test, for example --only knock"); a = a.parse_args()
    print(f"{a.kind.upper()} on 300 different simulated robots"); report(CNN if a.kind == "cnn" else PID, bumpers=False if a.no_bumpers else None, only=a.only)
