"""The live simulator window. It runs the robot's own code from ../firmware/lib/brain.
  python play.py            PID, with sliders for the gains (right-hand panel, "Control")
  python play.py cnn        the trained CNN
On a Mac run it with mjpython in place of python.

Leave it open while you edit brain.cpp, settings.h or gains.h. Save the file and the window runs the new code within a second.
If the code doesn't compile, the error appears in the terminal and the old code keeps running.

Keys: Up/Down drive   Left/Right turn   Space stop   P/O push from behind/front   R restart upright   B restart on a bumper   N new random robot
You can also grab the robot: double-click it, then Ctrl + drag with the right mouse button."""
import argparse, csv, math, os, time
import numpy as np, mujoco, mujoco.viewer
import brain, robot
from sim import Sim

RANGES = {"Kp": (0, 20), "Ki": (0, 1), "Kd": (0, 1.5), "K_pos": (0, 8), "K_speed": (0, 20)}
ZERO = np.array([0])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", nargs="?", default="pid", choices=["pid", "cnn"]); p.add_argument("--perfect", action="store_true", help="no noise, delay or differences between robots")
    p.add_argument("--no-bumpers", action="store_true"); p.add_argument("--seconds", type=float, help="stop after this long")
    p.add_argument("--log", help="save the sensor readings to this file, as the robot does"); a = p.parse_args()
    cnn = a.kind == "cnn"; mode = brain.CNN if cnn else brain.PID; cfg = robot.load(bumpers=False if a.no_bumpers else None)
    sim = Sim(1, cfg, vary=0 if a.perfect else 1, seed=int(time.time())); b = brain.Brains(1, mode); saved = b.default_gains(); code = brain.stamp()
    m = robot.build(cfg, sliders=None if cnn else RANGES, plain=False); d = mujoco.MjData(m)
    S = {"drive": 0.0, "turn": 0.0, "do": None}; rows = []

    def restart(bumper=False):
        sim.reset(ZERO, tilt=None if bumper else 0.0, on_bumper=bumper); b.start(ZERO, sim.zero); S.update(drive=0.0, turn=0.0)

    def key(k):
        c = {265: "up", 264: "down", 263: "left", 262: "right", 32: "stop"}.get(k, chr(k) if k < 256 else "")
        if c == "up": S["drive"] = min(S["drive"] + .02, .08)
        elif c == "down": S["drive"] = max(S["drive"] - .02, -.08)
        elif c == "left": S["turn"] = min(S["turn"] + .25, 1)
        elif c == "right": S["turn"] = max(S["turn"] - .25, -1)
        elif c == "stop": S.update(drive=0.0, turn=0.0)
        else: S["do"] = c

    restart()
    with mujoco.viewer.launch_passive(m, d, key_callback=key, show_left_ui=False, show_right_ui=not cnn) as v:
        v.cam.distance = .6; v.cam.azimuth = 130; v.cam.elevation = -14
        if not cnn: d.ctrl[2:] = saved
        t0 = time.time(); n = 0
        while v.is_running() and not (a.seconds and n * robot.DT > a.seconds):
            do, S["do"] = S["do"], None
            if do in ("R", "B", "N"): restart(do == "B")
            if do in ("P", "O"): sim.push(ZERO, .1 if do == "P" else -.1)
            if n % 100 == 0 and brain.stamp() != code:       # you saved a change to the robot's code
                code = brain.stamp()
                try:
                    b = brain.Brains(1, mode); saved = b.default_gains(); b.start(ZERO, sim.zero)
                    if not cnn: d.ctrl[2:] = saved
                    if sim.fallen[0]: restart()
                    print("\nNew code running.")
                except brain.CompileError as e: print(f"\nYour change doesn't compile, so the old code is still running:\n{e}")
                t0 = time.time() - n * robot.DT
            if not cnn: b.set_gains(d.ctrl[2:].astype(np.float32))
            b.ask(S["drive"], S["turn"]); left, right = b.step(sim.raw)
            if a.log: rows.append([n * robot.DT, *sim.raw[:, 0], left[0], right[0], S["drive"], S["turn"], float(sim.zero[0])])
            sim.step(left, right); n += 1
            if n % 3 == 0:
                with v.lock():
                    d.qpos[:] = sim.state[0, 1:1 + sim.nq]; d.qvel[:] = sim.state[0, 1 + sim.nq:1 + sim.nq + sim.nv]
                    if v.perturb.active and v.perturb.select:       # a pull with the mouse becomes a change of speed
                        d.xfrc_applied[:] = 0; mujoco.mjv_applyPerturbForce(m, d, v.perturb)
                        sim.state[0, 1 + sim.nq:4 + sim.nq] += np.clip(d.xfrc_applied[1:, :3].sum(0) / .4 * robot.DT * 3, -.1, .1)
                    mujoco.mj_forward(m, d); v.cam.lookat[:] = [d.qpos[0], d.qpos[1], .05]
                v.sync()
            if n % 100 == 0:
                k = b.look(); print(f"\rtilt {math.degrees(sim.lean[0]):6.1f} deg   speed {sim.true_speed[0]:5.2f} m/s   moved {sim.x[0]*100:6.1f} cm   {'balancing' if k['running'][0] else 'motors off'}   ", end="", flush=True)
            wait = t0 + n * robot.DT - time.time()
            if wait > 0: time.sleep(wait)
            elif wait < -.5: t0 = time.time() - n * robot.DT
        final = None if cnn else d.ctrl[2:].copy()
    time.sleep(.5)      # let the window finish closing
    print()
    if final is not None and np.abs(final - saved).max() > 2e-3 and brain.stamp() == code: brain.save_gains(final); print("Saved your gains to firmware/lib/brain/gains.h")
    if a.log:
        with open(a.log, "w", newline="") as f: w = csv.writer(f); w.writerow("t,gyro,acc_x,acc_z,enc_left,enc_right,left,right,drive,turn,zero".split(",")); w.writerows([[f"{x:.6g}" for x in r] for r in rows])
        print("Saved", a.log)


if __name__ == "__main__": main()
