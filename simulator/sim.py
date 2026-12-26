"""Many robots at once, each slightly different, with the faults a real one has:
noisy sensors, a crooked sensor, delay, gear play, weak or uneven motors and a sagging battery.
It takes the two motor commands and gives back raw sensor readings, as the real robot's wires do. The brain in between is the robot's own code."""
import math, os
import numpy as np
import mujoco
from mujoco import rollout
import robot
from robot import DT, SUB

MAX_VOLTS = 6.0          # the program never gives the motors more than this on average
FALL = 0.50              # rad. The same as STOP_TILT in settings.h: past this the motors are off


class Sim:
    def __init__(self, n=64, cfg=None, vary=1.0, seed=0, threads=None):
        self.cfg = cfg or robot.load(); self.n = n; self.vary = vary
        self.rng = np.random.default_rng(seed)
        self.base = robot.build(self.cfg)
        self.models = [robot.build(self.cfg) for _ in range(n)] if vary else [self.base] * n
        self.threads = threads or os.cpu_count() or 1
        self.datas = [mujoco.MjData(self.base) for _ in range(self.threads)]
        self.roll = rollout.Rollout(nthread=self.threads)
        self.r = self.cfg["wheel_diameter"] / 2000
        b = self.cfg.get("bumpers"); self.bumpers = bool(b)
        self.rest = math.radians(b["touch_angle_deg"] if b else 12)    # the lean it starts from in the hardest starts
        self.nq, self.nv = self.base.nq, self.base.nv
        self.state = np.zeros((n, 1 + self.nq + self.nv + self.base.na))
        self.counts = self.cfg["motor"]["encoder_counts_per_wheel_turn"] / (2 * math.pi)
        z = lambda *s: np.zeros((n, *s))
        self.volts, self.gyro_bias, self.zero, self.delay = z(), z(), z(), np.zeros(n, int)
        self.uneven, self.queue, self.acc_noise = np.ones((n, 2)), z(4, 2), z()
        self.lean0, self.lean = z(), z()    # lean0: the tilt at which this robot really balances
        self.true_tilt, self.true_speed, self.x, self.yaw = z(), z(), z(), z()
        self.raw = z(5).T        # gyro (rad/s), acc x, acc z (m/s2), left and right encoder counts
        self.fallen = np.zeros(n, bool)
        self.reset(np.arange(n))

    def _vary_model(self, i):
        m, b, rng, v = self.models[i], self.base, self.rng, self.vary
        u = lambda lo, hi: 1 + v * rng.uniform(lo, hi)
        k = u(-.12, .12); m.body_mass[1] = b.body_mass[1] * k; m.body_inertia[1] = b.body_inertia[1] * k * u(-.15, .15)
        m.body_ipos[1] = b.body_ipos[1] + v * rng.uniform([-.003, -.002, -.005], [.003, .002, .005])
        t = u(-.35, .35)      # stall torque
        s = u(-.12, .12)      # top speed
        m.actuator_gainprm[:2, 0] = b.actuator_gainprm[:2, 0] * t
        m.actuator_biasprm[:2, 2] = b.actuator_biasprm[:2, 2] * t / s
        dof = [m.joint("shaft_left").dofadr[0], m.joint("shaft_right").dofadr[0]]
        m.dof_frictionloss[dof] = b.dof_frictionloss[dof] * u(-.5, 1.0)
        m.dof_armature[dof] = b.dof_armature[dof] * u(-.4, .4)
        play = b.jnt_range[m.joint("play_left").id, 1] * u(-.6, .6)
        for s_ in ("left", "right"): m.jnt_range[m.joint("play_" + s_).id] = (-play, play)
        fr = .9 * u(-.4, .2)
        m.geom_friction[:, 0] = np.where(b.geom_friction[:, 0] > .8, fr, b.geom_friction[:, 0])

    def reset(self, idx, tilt=None, on_bumper=None, rate=None):
        rng, v = self.rng, self.vary
        for j, i in enumerate(np.atleast_1d(idx)):
            if v: self._vary_model(i)
            if tilt is not None: a = np.broadcast_to(tilt, np.shape(idx))[j] if np.ndim(tilt) else tilt
            elif on_bumper or (on_bumper is None and self.bumpers and rng.random() < .5): a = rng.choice([-1, 1]) * self.rest
            else: a = rng.uniform(-.7, .7) * self.rest * (1 if self.bumpers else 1.3)
            c = self.models[i].body_ipos[1]; self.lean0[i] = -math.atan2(c[0], c[2]); a = a + self.lean0[i] * (not self.bumpers or abs(a) < .7 * self.rest)
            q = np.zeros(self.nq); q[2] = self.r + 2e-4; q[3], q[5] = math.cos(a / 2), math.sin(a / 2)
            qv = np.zeros(self.nv); qv[4] = 0 if rate is None else rate
            self.state[i] = 0; self.state[i, 1:1 + self.nq] = q; self.state[i, 1 + self.nq:1 + self.nq + self.nv] = qv
            self.volts[i] = MAX_VOLTS * (1 - v * rng.uniform(0, .12))
            self.gyro_bias[i] = v * rng.normal(0, .004)
            self.delay[i] = rng.integers(0, 3) if v else 1
            self.uneven[i] = 1 + v * rng.uniform(-.07, .07, 2); self.queue[i] = 0
            # The robot is calibrated once by hand, so its zero is close to where it balances, within about a degree
            self.zero[i] = self.lean0[i] + v * rng.normal(0, .014)
            self.raw[:, i] = (0, -9.81 * math.sin(a), 9.81 * math.cos(a), 0, 0); self.fallen[i] = False
            self.true_tilt[i] = a; self.yaw[i] = 0; self.lean[i] = a - self.lean0[i]; self.true_speed[i] = 0; self.x[i] = 0

    def push(self, idx, speed):
        """A sudden knock, given as the change of forward speed in m/s."""
        self.state[idx, 1 + self.nq] += speed

    def step(self, left, right):
        """The two motor commands from -1 to 1 for each robot, held for one control step of 5 ms."""
        self.queue = np.roll(self.queue, 1, axis=1); self.queue[:, 0] = np.clip(np.stack([left, right], 1), -1, 1)
        late = self.queue[np.arange(self.n), self.delay]
        ctrl = np.zeros((self.n, SUB, self.base.nu)); ctrl[:, :, :2] = (late * self.uneven * self.volts[:, None])[:, None]
        st, sens = self.roll.rollout(self.models, self.datas, self.state, ctrl)
        self.state = st[:, -1].copy(); s = sens[:, -1]; noise = lambda sd: self.rng.normal(0, sd, self.n) if self.vary else 0.0
        self.raw[0] = s[:, 1] + self.gyro_bias + noise(.008)
        self.raw[1] = sens[:, :, 3].mean(1) + noise(.3); self.raw[2] = sens[:, :, 5].mean(1) + noise(.3)
        self.raw[3] = np.round(s[:, 10] * self.counts); self.raw[4] = np.round(s[:, 11] * self.counts)
        w, x, y, z = s[:, 6:10].T
        self.true_tilt = np.arctan2(2 * (w * y - z * x), 1 - 2 * (x * x + y * y)); self.yaw = np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        qv = self.state[:, 1 + self.nq:3 + self.nq]
        self.true_speed = qv[:, 0] * np.cos(self.yaw) + qv[:, 1] * np.sin(self.yaw); self.x = self.x + self.true_speed * DT
        self.lean = self.true_tilt - self.lean0
        self.fallen = np.abs(self.true_tilt) > FALL
