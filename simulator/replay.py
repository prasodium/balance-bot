"""Feeds a log from the real robot through the code as it is now:  python replay.py log.csv
Download the log from the robot's phone page. You see what your changed code would have done with the same sensor readings.
It draws replay.png: the tilt it worked out, and the motor command then and now."""
import argparse
import numpy as np
import brain


def replay(path, mode):
    d = np.genfromtxt(path, delimiter=",", names=True); b = brain.Brains(1, mode); b.start([0], [d["zero"][0]]); tilt, cmd = [], []
    for r in d:
        b.ask(r["drive"], r["turn"]); left, right = b.step([[r["gyro"]], [r["acc_x"]], [r["acc_z"]], [r["enc_left"]], [r["enc_right"]]]); tilt.append(b.look()["tilt"][0]); cmd.append((left[0] + right[0]) / 2)
    return d, np.degrees(tilt), np.array(cmd)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("log"); p.add_argument("--mode", choices=["pid", "cnn", "car"], default="pid"); a = p.parse_args()
    d, tilt, cmd = replay(a.log, {"pid": brain.PID, "cnn": brain.CNN, "car": brain.CAR}[a.mode]); old = (d["left"] + d["right"]) / 2
    print(f"{len(cmd)} readings, {d['t'][-1]-d['t'][0]:.1f} s. The command now differs from the logged one by {np.abs(cmd-old).mean():.3f} on average, {np.abs(cmd-old).max():.3f} at most.")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, ax = plt.subplots(2, 1, sharex=True, figsize=(10, 6)); ax[0].plot(d["t"], tilt, color="#1f7a8c"); ax[0].set_ylabel("tilt (degrees)")
    ax[1].plot(d["t"], old, label="on the robot", color="#999999"); ax[1].plot(d["t"], cmd, label="your code now", color="#d9480f", lw=1); ax[1].set_ylabel("motor command"); ax[1].set_xlabel("time (s)"); ax[1].legend()
    f.tight_layout(); f.savefig("replay.png", dpi=120); print("Saved replay.png")
