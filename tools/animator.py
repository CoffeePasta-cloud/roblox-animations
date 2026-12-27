"""Hand-keyed R6 acting, baked to every frame: hands that go where you put them (IK), bodies that lag and overshoot, and props that are really
held, thrown and caught.

    from animator import Actor, Prop, bake
    dad = Actor(x=2.4, y=1.5, z=6.1, yaw=PI, sit=True)
    dad.key("lean", 0, 0.0); dad.key("lean", 1.2, 0.2, "outBack")          # channels: px py pz yaw rooty lean twist tilt | hy hp hr (head) | lt rt (wrist roll)
    dad.hand("l", 1.0, ang(0.8, -0.2)); dad.hand("l", 1.3, world(0, 2.3, 5.2), "in")
    chars["dad"]["rig"] = dad.bake(dur, fps)                               # the engine plays it back (applyRig)

Character frame: feet y 0, faces +z, its left is +x. Hand targets are the middle of the grip (REACH from the shoulder, just past the fist):
ang(P, R): the arm pitched / rolled as in the engine's lArmP / lArmR, moving with the torso; body(x, y, z): a place in the character's frame;
world(x, y, z): a place in the world; or any function of (actor, t) that returns a world point. The arm is rigid (R6), so a target that is
nearer or further than REACH slides the shoulder a little (SLIDE at most). Head angles are kept against the character, not the torso, so the
face stays steady while the body moves."""
import bisect
import math

import numpy as np
from scipy.spatial.transform import Rotation as R

PI = math.pi
SH = {"l": np.array([1.5, 3.65, 0.0]), "r": np.array([-1.5, 3.65, 0.0])}
HIP = {"l": np.array([0.5, 2.0, 0.0]), "r": np.array([-0.5, 2.0, 0.0])}
ROOT, NECK = np.array([0, 3.0, 0]), np.array([0, 4.0, 0])
REACH, SLIDE = 1.92, 0.42
TOE = 0.5                                                       # "mj" tips over the toes, half a stud in front of the feet's middle


def back(k):
    return lambda x: 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


EASE = {
    "linear": lambda x: x, "step": lambda x: 0.0 if x < 1 else 1.0,
    "quad": lambda x: 2 * x * x if x < 0.5 else 1 - 2 * (1 - x) ** 2,
    "io": lambda x: 4 * x ** 3 if x < 0.5 else 1 - 4 * (1 - x) ** 3,
    "sine": lambda x: 0.5 - 0.5 * math.cos(PI * x),
    "in": lambda x: x * x, "in3": lambda x: x ** 3, "out": lambda x: 1 - (1 - x) ** 2, "out3": lambda x: 1 - (1 - x) ** 3,
    "outBack": back(1.4), "softBack": back(0.7), "bigBack": back(2.2),
    "inBack": lambda x: 2.4 * x ** 3 - 1.4 * x * x,
}


class Track:
    """Keys (t, value, ease into that key); holds its ends."""

    def __init__(self, v0=0.0):
        self.k = [(-1e9, v0, "step")]

    def add(self, t, v, ease="quad"):
        self.k.append((t, v, ease)); self.k.sort(key=lambda q: q[0])

    def seg(self, t):
        i = bisect.bisect_right(self.k, t, key=lambda q: q[0]) - 1; a = self.k[max(i, 0)]
        if i + 1 >= len(self.k):
            return a[1], a[1], 0.0
        b = self.k[i + 1]
        if a[0] < -1e8:
            return a[1], a[1], 0.0
        return a[1], b[1], EASE[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0]))

    def at(self, t):
        a, b, u = self.seg(t); return a + (b - a) * u


def ang(P, Rr, reach=REACH):
    def f(actor, t, side):
        s = 1 if side == "l" else -1; d = np.array([s * math.sin(Rr) * math.cos(P), -math.cos(Rr) * math.cos(P), math.sin(P)])
        return actor.torso_point(SH[side] + reach * d, t)
    return f


def body(x, y, z):
    return lambda actor, t, side: actor.to_world(np.array([x, y, z], float), t)


def world(x, y, z):
    return lambda actor, t, side: np.array([x, y, z], float)


def swing(a, b):
    """The shortest turn that takes direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); w = 1 + float(a @ b)
    if w < 1e-6:
        return R.from_rotvec([PI, 0, 0])
    return R.from_quat([*c, w])


FWD = R.from_euler("x", -PI / 2)


class Actor:
    CH = ("px", "py", "pz", "yaw", "rooty", "lean", "twist", "tilt", "hy", "hp", "hr", "lt", "rt", "sit", "ll", "rl", "mj")

    def __init__(self, x, y, z, yaw, sit=True, breathe=0.6, phase=0.0):
        self.c = {k: Track() for k in self.CH}; self.breathe, self.phase = breathe, phase
        for k, v in (("px", x), ("py", y), ("pz", z), ("yaw", yaw), ("sit", 1.0 if sit else 0.0)):
            self.c[k] = Track(v)
        self.h = {"l": Track(ang(0.75, -0.1)), "r": Track(ang(0.75, -0.1))}; self.noise = []

    def key(self, ch, t, v, ease="quad"):
        self.c[ch].add(t, v, ease); return self

    def keys(self, t, ease="quad", **kw):
        for k, v in kw.items():
            self.key(k, t, v, ease)
        return self

    def hand(self, side, t, target, ease="quad"):
        self.h[side].add(t, target, ease); return self

    def val(self, ch, t):
        v = self.c[ch].at(t); b, p = self.breathe, self.phase
        if ch == "rooty":
            v += 0.018 * b * math.sin(t * 2.3 + p)
        elif ch == "hp":
            v += 0.016 * b * math.sin(t * 1.7 + p)
        elif ch == "hr":
            v += 0.014 * b * math.sin(t * 1.1 + 2 * p)
        elif ch == "tilt":
            v += 0.007 * b * math.sin(t * 0.9 + p)
        return v

    # ---- frames
    def base(self, t):
        q = R.from_euler("y", self.val("yaw", t)); m = self.c["mj"].at(t)                                  # "mj": the whole stiff body leaning over its toes
        return np.array([self.val("px", t), self.val("py", t), self.val("pz", t)]) + q.apply([0, 0, 3 * math.sin(m) + TOE * (1 - math.cos(m))]), q

    def torso(self, t):
        m = self.c["mj"].at(t)
        return R.from_euler("x", self.val("lean", t) + m) * R.from_euler("y", self.val("twist", t)) * R.from_euler("z", self.val("tilt", t)), self.val("sit", t) * -1.0 + self.val("rooty", t) + 3 * math.cos(m) - 3 + TOE * abs(math.sin(m))

    def to_world(self, p, t):
        o, q = self.base(t); return o + q.apply(p)

    def torso_point(self, p, t):
        """A place given in the rest frame of the torso (standing, feet y 0) -> world."""
        q, dy = self.torso(t); return self.to_world(ROOT + [0, dy, 0] + q.apply(p - ROOT), t)

    def hand_target(self, side, t):
        a, b, u = self.h[side].seg(t); pa = a(self, t, side)
        return pa if u == 0 else pa + (b(self, t, side) - pa) * u

    def arm(self, side, t):
        """(shoulder shift, arm rotation) in the torso frame."""
        o, qb = self.base(t); q, dy = self.torso(t)
        p = q.inv().apply(qb.inv().apply(self.hand_target(side, t) - o) - ROOT - [0, dy, 0]) + ROOT
        d = p - SH[side]; L = np.linalg.norm(d); u = d / max(L, 1e-6); e = L - REACH
        slide = SLIDE * math.tanh(e / SLIDE)
        roll = R.from_euler("y", self.val(side + "t", t) * (-1 if side == "l" else 1))
        return u * slide, swing(np.array([0, 0, 1.0]), u) * FWD * roll

    def hand_frame(self, side, t):
        """World place and rotation of the grip: the arm's own axes (-y = out of the fist, +z = thumb side)."""
        s, qa = self.arm(side, t); o, qb = self.base(t); q, dy = self.torso(t); Q = qb * q
        return o + qb.apply(ROOT + [0, dy, 0] + q.apply(SH[side] + s + qa.apply([0, -REACH, 0]) - ROOT)), Q * qa

    def head(self, t):
        q, dy = self.torso(t); return self.to_world(ROOT + [0, dy, 0] + q.apply(NECK + [0, 0.6, 0] - ROOT), t)

    def look(self, t, p):
        """(hy, hp) that points the face at a world place at time t."""
        o, q = self.base(t); d = q.inv().apply(np.array(p, float) - self.head(t)); return math.atan2(d[0], d[2]), -math.atan2(d[1], math.hypot(d[0], d[2]))

    def look_at(self, t, p, ease="quad", amt=1.0, up=0.0, roll=None):
        """Key the head to look at a world place (amt < 1: only part of the way)."""
        y, x = self.look(t, p); self.keys(t, ease, hy=y * amt, hp=x * amt - up)
        if roll is not None:
            self.key("hr", t, roll, ease)
        return self

    def legs(self, t):
        """Seated: the legs lie straight ahead whatever the torso does. Standing: they go with the body (rigid lean)."""
        q, _ = self.torso(t); k = self.val("sit", t); out = []
        for s in "lr":
            lift = self.val(s + "l", t); free = R.from_euler("x", lift)                                  # "ll" / "rl": the leg swung back (+) or up (-)
            want = q.inv() * R.from_euler("x", -PI / 2) * free
            loc = q.inv().apply(HIP[s] - ROOT + np.array([0, 0, 0])) - (HIP[s] - ROOT)                    # the hip stays on the seat
            if k > 0.999:
                out.append((loc, want))
            elif k < 0.001:
                out.append((np.zeros(3), free))
            else:
                key = R.concatenate([free, want]); from_ = key[0]; rv = (from_.inv() * key[1]).as_rotvec(); out.append((loc * k, from_ * R.from_rotvec(rv * k)))
        return out

    def frame(self, t):
        o, _ = self.base(t); q, dy = self.torso(t)
        neck = q.inv() * R.from_euler("y", self.val("hy", t)) * R.from_euler("x", self.val("hp", t)) * R.from_euler("z", self.val("hr", t))
        row = [*o, self.val("yaw", t), *q.as_quat(), dy, *neck.as_quat()]
        for s in "lr":
            sh, qa = self.arm(s, t); row += [*sh, *qa.as_quat()]
        for sh, ql in self.legs(t):
            row += [*sh, *ql.as_quat()]
        return row

    def bake(self, dur, fps=60, t0=0.0):
        rows = [self.frame(t0 + i / fps) for i in range(int(round((dur - t0) * fps)) + 2)]
        for i in range(1, len(rows)):                                    # neighbouring quaternions on the same side
            for a in (4, 9, 16, 23, 30, 37):
                if sum(rows[i][a + k] * rows[i - 1][a + k] for k in range(4)) < 0:
                    rows[i][a:a + 4] = [-v for v in rows[i][a:a + 4]]
        return {"t0": t0, "fps": fps, "v": [round(float(v), 4) for r in rows for v in r]}


class Prop:
    """A held / thrown object. Phases in order of time: rest(t, pos, rot), held(t, actor, side, local, rot, blend), fly(t, h, axis, turns): a throw that
    leaves from wherever it is at t, turns `turns` times and lands exactly in the next phase."""

    def __init__(self):
        self.p = []

    def rest(self, t, pos, rot):
        self.p.append(("rest", t, np.array(pos, float), rot)); return self

    def held(self, t, actor, side, local=(0, 0, 0), rot=None, blend=0.12, spin=None):
        self.p.append(("held", t, actor, side, np.array(local, float), rot or R.from_euler("x", PI / 2), blend, spin)); return self

    def fly(self, t, h, axis, turns, ease="linear"):
        self.p.append(("fly", t, h, np.array(axis, float) / np.linalg.norm(axis), turns, ease)); return self

    def custom(self, t, f):
        self.p.append(("custom", t, f)); return self

    def _raw(self, i, t):
        q = self.p[i]
        if q[0] == "rest":
            return q[2], q[3]
        if q[0] == "custom":
            return q[2](t)
        if q[0] == "held":
            o, h = q[2].hand_frame(q[3], t); rot = q[5]
            if q[7]:
                rot = R.from_euler("z", q[7](t)) * rot                   # a flourish: spun in the fingers about the thumb axis
            return o + h.apply(q[4]), h * rot
        (p0, r0), (p1, r1) = self.at(q[1] - 1e-6), self._raw(i + 1, self.p[i + 1][1]); T = self.p[i + 1][1] - q[1]
        u = EASE[q[5]](min(1, max(0, (t - q[1]) / T))); p = p0 + (p1 - p0) * u + np.array([0, 4 * q[2] * u * (1 - u), 0])
        rv = (r1 * r0.inv()).as_rotvec(); return p, R.from_rotvec(q[3] * 2 * PI * q[4] * u) * R.from_rotvec(rv * u) * r0

    def at(self, t):
        i = max([k for k, q in enumerate(self.p) if q[1] <= t + 1e-9] or [0]); q = self.p[i]; p, r = self._raw(i, t)
        if q[0] == "held" and q[6] and t < q[1] + q[6] and i and self.p[i - 1][0] != "fly":      # slides from how it lay into the grip
            p0, r0 = self.at(q[1] - 1e-6); h0 = q[2].hand_frame(q[3], q[1]); h = q[2].hand_frame(q[3], t); u = EASE["quad"]((t - q[1]) / q[6])
            pl, rl = h[0] + h[1].apply(h0[1].inv().apply(p0 - h0[0])), h[1] * h0[1].inv() * r0
            return pl + (p - pl) * u, rl * R.from_rotvec((rl.inv() * r).as_rotvec() * u)
        return p, r

    def bake(self, dur, fps=60, t0=0.0):
        v = []; last = None
        for i in range(int(round((dur - t0) * fps)) + 2):
            p, r = self.at(t0 + i / fps); q = r.as_quat()
            if last is not None and q @ last < 0:
                q = -q
            last = q; v += [round(float(c), 4) for c in (*p, *q)]
        return {"t0": t0, "fps": fps, "v": v}
