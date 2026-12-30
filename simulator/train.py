"""Trains the small CNN by trial and error in simulation (PPO):  python train.py
It starts from random weights. CNN_BASE in ../firmware/lib/brain/settings.h says whether the PID helps it (1) or it learns to balance from nothing (0).
Stop with Ctrl+C at any time: the best network so far is saved, and written to the robot's code."""
import argparse, os, time
import numpy as np, torch, torch.nn as nn
from robot import DT
import export
from brain import Brains, CNN, HERE
from sim import Sim

HIST = 16


class Policy(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1 = nn.Conv1d(5, 8, 5, stride=2); self.c2 = nn.Conv1d(8, 8, 3); self.d1 = nn.Linear(32, 16); self.d2 = nn.Linear(16, 1)
        nn.init.orthogonal_(self.d2.weight, .01); nn.init.zeros_(self.d2.bias)
        self.logstd = nn.Parameter(torch.tensor(-.7))

    def forward(self, x):
        x = torch.relu(self.c1(x)); x = torch.relu(self.c2(x)).flatten(1)
        return torch.tanh(self.d2(torch.tanh(self.d1(x))))[:, 0]

    def save(self, path):
        g = lambda t: t.detach().numpy()
        np.savez(path, c1w=g(self.c1.weight), c1b=g(self.c1.bias), c2w=g(self.c2.weight), c2b=g(self.c2.bias),
                 d1w=g(self.d1.weight), d1b=g(self.d1.bias), d2w=g(self.d2.weight), d2b=g(self.d2.bias))


def run(minutes=10, n=256, T=64, seed=0, out=os.path.join(HERE, "cnn.npz"), log=print, start=None):
    torch.set_num_threads(max(1, (os.cpu_count() or 2) // 4)); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    sim = Sim(n, seed=seed); b = Brains(n, CNN); b.start(np.arange(n), sim.zero); pi = Policy()
    if start:
        z = np.load(start)
        with torch.no_grad():
            for k, p in (("c1w", pi.c1.weight), ("c1b", pi.c1.bias), ("c2w", pi.c2.weight), ("c2b", pi.c2.bias),
                         ("d1w", pi.d1.weight), ("d1b", pi.d1.bias), ("d2w", pi.d2.weight), ("d2b", pi.d2.bias)): p.copy_(torch.tensor(z[k]))
            pi.logstd.fill_(-1.6)
    # Only the trainer sees the true state. The robot never needs this second network
    V = nn.Sequential(nn.Linear(7, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1))
    opt = torch.optim.Adam([*pi.parameters(), *V.parameters()], 7e-4)
    u = np.zeros(n); age = np.zeros(n, int); ts = np.zeros(n); best = -1e9; hist = []
    limit = rng.integers(200, 1200, n); see = lambda: (b.sense(sim.raw), b.seen().copy())[1]; x = see(); L_ = b.look(); top = b.lib.brain_max_speed(); t0 = time.time(); it = 0; steps = 0
    priv = lambda: np.stack([sim.lean * 6, L_["rate"] * .4, np.clip(sim.x - L_["goal_pos"], -1, 1) * 4, (sim.true_speed - L_["goal_speed"]) * 8, u, ts / top, L_["trim"] * 15], 1).astype(np.float32)
    try:
        while time.time() - t0 < minutes * 60:
            X, S, A, L, R, D, B = [], [], [], [], [], [], []
            for _ in range(T):
                s = priv()
                with torch.no_grad(): mu = pi(torch.from_numpy(x)).numpy()
                sd = pi.logstd.exp().item(); a = mu + sd * rng.normal(size=n)
                X.append(x.copy()); S.append(s); A.append(a.astype(np.float32)); L.append(-.5 * ((a - mu) / sd) ** 2 - np.log(sd))
                left, right = b.act(np.clip(a, -1, 1)); new = (left + right) / 2; sim.step(left, right); goal, want = L_["goal_pos"], L_["goal_speed"]
                k = np.where(rng.random(n) < .002)[0]
                if len(k): sim.push(k, rng.uniform(-.2, .2, len(k)))
                k = np.where(rng.random(n) < .004)[0]; ts[k] = np.where(rng.random(len(k)) < .5, 0, rng.uniform(-top, top, len(k))); b.ask(ts)
                far = np.abs(sim.x - goal); tilt = sim.lean
                r = (np.exp(-(tilt / .06) ** 2) + .5 * np.exp(-(far / .1) ** 2) + .4 * np.exp(-((sim.true_speed - want) / .06) ** 2) - .15 * (new - u) ** 2 - .03 * new ** 2
                     - .3 * (np.abs(sim.lean) > .2) - .3 * np.maximum(np.abs(sim.true_speed) - .6, 0) - .6 * np.minimum(far, 1))
                u = new; age += 1; dead = sim.fallen | (far > 1.0); cut = age > limit
                r = np.where(dead, -5, r); x = see(); L_ = b.look()
                boot = np.zeros(n, np.float32)
                if cut.any():
                    with torch.no_grad(): boot = np.where(cut & ~dead, V(torch.from_numpy(priv()))[:, 0].numpy(), 0)
                R.append(r + .99 * boot); D.append(dead | cut)
                k = np.where(dead | cut)[0]
                if len(k):
                    sim.reset(k); b.start(k, sim.zero); u[k] = 0; age[k] = 0; ts[k] = 0; b.ask(ts); limit[k] = rng.integers(200, 1200, len(k)); again = b.fresh_sense(k, sim.raw); x[k] = again; L_ = b.look()
            S.append(priv())
            with torch.no_grad(): val = V(torch.from_numpy(np.stack(S)))[..., 0].numpy()
            adv = np.zeros((T, n), np.float32); g = 0
            for t in reversed(range(T)):
                nd = 1 - D[t]; g = R[t] + .99 * val[t + 1] * nd - val[t] + .99 * .95 * nd * g; adv[t] = g
            ret = torch.from_numpy((adv + val[:-1]).reshape(-1).astype(np.float32)); ad = torch.from_numpy(adv.reshape(-1)); ad = (ad - ad.mean()) / (ad.std() + 1e-6)
            X = torch.from_numpy(np.stack(X).reshape(-1, 5, HIST)); Sx = torch.from_numpy(np.stack(S[:-1]).reshape(-1, 7)); A = torch.from_numpy(np.stack(A).reshape(-1)); L = torch.from_numpy(np.stack(L).reshape(-1).astype(np.float32))
            for _ in range(4):
                for k in torch.randperm(len(A)).split(4096):
                    mu, sd = pi(X[k]), pi.logstd.exp(); lp = -.5 * ((A[k] - mu) / sd) ** 2 - pi.logstd
                    ratio = (lp - L[k]).exp(); loss = -torch.min(ratio * ad[k], ratio.clamp(.8, 1.2) * ad[k]).mean() + .02 * ((V(Sx[k])[:, 0] - ret[k]) ** 2).mean() - .001 * pi.logstd
                    opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_([*pi.parameters(), *V.parameters()], .5); opt.step()
            with torch.no_grad(): pi.logstd.clamp_(-2.5, 0)
            it += 1; steps += T * n; score = float(np.mean(R)); up = float((np.abs(sim.lean) < .1).mean()); hist.append((steps, score, up))
            if it % 10 == 0:
                m = np.mean([h[1] for h in hist[-10:]]); log(f"{(time.time()-t0)/60:5.1f} min  {steps*DT/3600:6.1f} robot-hours  reward {m:6.3f} of 1.9  upright {np.mean([h[2] for h in hist[-10:]]):4.0%}")
                if m > best: best = m; pi.save(out)
    except KeyboardInterrupt: log("Stopped.")
    np.savetxt(out.replace(".npz", "_log.csv"), hist, delimiter=",", header="steps,reward,upright", fmt="%.5g")
    log(f"Saved {out}: {sum(p.numel() for p in pi.parameters())-1} numbers"); return best


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--minutes", type=float, default=15); p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default=os.path.join(HERE, "cnn.npz")); p.add_argument("--continue-from", dest="start"); a = p.parse_args()
    run(a.minutes, seed=a.seed, out=a.out, start=a.start, log=lambda s: print(s, flush=True))
    print("Wrote", os.path.normpath(export.write(a.out)), "for the robot")
