"""Finds good PID gains by itself and writes them to ../firmware/lib/brain/gains.h:  python tune.py"""
import numpy as np
import robot
from brain import Brains, GAINS, save_gains
from sim import Sim

START = np.array([9.5, .13, .45, 2.4, 9.5])


def score(sim, gains, seconds=5.0):
    """gains: one row for each robot. Returns the average cost of each robot, lower is better."""
    n = sim.n; every = np.arange(n); sim.reset(every); b = Brains(n, gains=gains); b.start(every, sim.zero); cost = np.zeros(n); down = np.zeros(n, bool); last = np.zeros(n)
    steps = int(seconds / robot.DT); top = b.lib.brain_max_speed(); ask = sim.rng.choice([-1, 0, 1], n) * top      # some stand, some drive
    for t in range(steps):
        if t == steps // 3: b.ask(ask)
        if t == steps * 3 // 4: sim.push(every, sim.rng.choice([-1, 1], n) * .15)
        left, right = b.step(sim.raw); u = (left + right) / 2; sim.step(left, right); down |= sim.fallen
        cost += np.where(down, 3, np.minimum((sim.lean / .1) ** 2, 2) + np.minimum(((sim.x - b.look()["goal_pos"]) / .1) ** 2, 2) * .5 + .1 * np.minimum((u - last) ** 2, 1)); last = u
    return cost / steps


def tune(cfg=None, rounds=12, pop=48, repeat=8, seed=0):
    sim = Sim(pop * repeat, cfg, seed=seed); rng = np.random.default_rng(seed); mean = np.log(START); sd = np.full(5, .6)
    for k in range(rounds):
        z = mean + sd * rng.normal(size=(pop, 5)); z[0] = mean
        c = score(sim, np.repeat(np.exp(z), repeat, 0)).reshape(pop, repeat).mean(1)
        best = z[np.argsort(c)[:pop // 5]]; mean = .3 * mean + .7 * best.mean(0); sd = .3 * sd + .7 * best.std(0) + .02
        print(f"round {k+1:2d}  cost {np.sort(c)[:5].mean():.3f}  " + "  ".join(f"{n}={np.exp(v):.2f}" for n, v in zip(GAINS, mean)), flush=True)
    return np.exp(mean)


if __name__ == "__main__": save_gains(tune()); print("Saved firmware/lib/brain/gains.h")
