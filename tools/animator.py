"""Hand-keyed R6 acting, baked to every frame: hands that go where you put them (IK), bodies that lag and overshoot, and props that are really
held, thrown and caught.

    from animator import Actor, Prop, bake
    dad = Actor(x=2.4, y=1.5, z=6.1, yaw=PI, sit=True)
    dad.key("lean", 0, 0.0); dad.key("lean", 1.2, 0.2, "outBack")          # channels: px py pz yaw rooty lean twist tilt | hy hp hr (head) | lt rt (wrist roll) | lo ro ll rl (seated legs)
    dad.step("l", 2.0, 2.3, planted(1.2, 3.0)); dad.foot("r", 2.5, under(0.1, 1.6, 1.4))   # standing feet: planted in the world or moving with the body; scoot() slides along a seat
    dad.hand("l", 1.0, ang(0.8, -0.2)); dad.hand("l", 1.3, world(0, 2.3, 5.2), "in")
    chars["dad"]["rig"] = dad.bake(dur, fps)                               # the engine plays it back (applyRig)

Everything goes through the hand-animated R6 layer (class docstring of Actor; `Actor(..., r6=0)` turns it off): keys say what happens, the layer
makes it weigh something. After a jump in the keys on a hard cut, call actor.hard_cut(t) so that nothing swings over from the shot before.

Character frame: feet y 0, faces +z, its left is +x. Hand targets are the middle of the grip (REACH from the shoulder, just past the fist):
ang(P, R): the arm pitched / rolled as in the engine's lArmP / lArmR, moving with the torso; body(x, y, z): a place in the character's frame;
world(x, y, z): a place in the world; or any function of (actor, t) that returns a world point. The arm is rigid (R6), so a target that is
nearer or further than REACH slides the shoulder a little (SLIDE at most). Head angles are kept against the character, not the torso, so the
face stays steady while the body moves. Standing legs are solved the same way, from the hips to the feet: the hips drop when the feet are apart."""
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
    edits = 0

    def __init__(self, v0=0.0):
        self.k = [(-1e9, v0, "step")]

    def add(self, t, v, ease="quad"):
        Track.edits += 1; self.k.append((t, v, ease)); self.k.sort(key=lambda q: q[0])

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

    def cut(self, t):
        """Forget what was keyed after t."""
        Track.edits += 1; self.k = [q for q in self.k if q[0] <= t]


def spring(w, z, n=24, dt=1 / 60):
    """What a stiff, underdamped spring (w rad/s, damping ratio z) makes of its target's past: weights for the target 0, dt, 2 dt ... ago. It arrives 2z/w s late, goes past and settles."""
    wd = w * math.sqrt(1 - z * z); h = np.array([math.exp(-z * w * (i + 0.5) * dt) * math.sin(wd * (i + 0.5) * dt) for i in range(n)]); return [(i * dt, float(v)) for i, v in enumerate(h / h.sum())]


def hum(t, ph):
    """-1..1: slow life that never repeats (three sines whose speeds share no common beat)."""
    return 0.5 * math.sin(1.13 * t + ph) + 0.3 * math.sin(1.79 * t + 2.3 * ph + 1.1) + 0.2 * math.sin(2.61 * t + 3.7 * ph + 2.4)


def free(f, w=1.0):
    """Marks a hand target that is a pose, not a place to touch: the arm may lag, overshoot and fidget there."""
    f.free = w; return f


def ang(P, Rr, reach=REACH):
    def f(actor, t, side):
        s = 1 if side == "l" else -1; d = np.array([s * math.sin(Rr) * math.cos(P), -math.cos(Rr) * math.cos(P), math.sin(P)])
        return actor.torso_point(SH[side] + reach * d, t)
    return free(f)


def body(x, y, z):
    return lambda actor, t, side: actor.to_world(np.array([x, y, z], float), t)


def world(x, y, z):
    return lambda actor, t, side: np.array([x, y, z], float)


def arc(c, a, b, u):
    """From a to b on an arc round c."""
    da, db = a - c, b - c; la, lb = np.linalg.norm(da), np.linalg.norm(db); w = math.acos(max(-1.0, min(1.0, float(da @ db) / (la * lb))))
    if w < 1e-3 or w > 3.1:
        return a + (b - a) * u
    return c + (da / la * math.sin((1 - u) * w) + db / lb * math.sin(u * w)) / math.sin(w) * (la + (lb - la) * u)


def planted(x, z, y=None):
    """A place on the floor for a foot (y None: the floor the character stands on)."""
    return lambda actor, t, side: np.array([x, actor.c["py"].at(t) if y is None else y, z], float)


def under(out=0.0, fwd=0.0, up=0.0):
    """A foot that moves with the body: `out` studs outward of the hip, `fwd` ahead of it, `up` off the floor."""
    def f(actor, t, side):
        o, q = actor.root(t); return o + q.apply([(0.5 + out) * (1 if side == "l" else -1), up, fwd])
    return f


def swing(a, b):
    """The shortest turn that takes direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); w = 1 + float(a @ b)
    if w < 1e-6:
        return R.from_rotvec([PI, 0, 0])
    return R.from_quat([*c, w])


FWD = R.from_euler("x", -PI / 2)


class Actor:
    """The R6 layer (r6 = its strength, 0..1):
    - no part is ever still: hum() on torso, head, arms and legs, each with its own phase, the arms a little off the torso;
    - the torso leads, the rest follows on springs: LEAD of the torso, then legs, head and arms after it (left and right not alike), so limbs go past and settle.
      A hand that touches something (any target that is not ang() / free()) stays exactly on it; the lag fades out on the way there;
    - free arms trail behind a moving or turning body, a fast swing pulls the arm up to 0.06 out of its socket;
    - the weight goes over the standing foot in every step (hips across, a tilt, a bob); the face is kept against the character, not the torso, so the eyes stay put."""
    LEAD = {"lean": 0.095, "twist": 0.095, "tilt": 0.095, "hy": 0.045, "hp": 0.045, "hr": 0.045, "lo": 0.05, "ro": 0.04, "ll": 0.05, "rl": 0.04}
    K = {"lean": spring(18, 0.5), "twist": spring(18, 0.5), "tilt": spring(18, 0.5), "hy": spring(17, 0.48), "hp": spring(17, 0.48), "hr": spring(15, 0.45),
         "lo": spring(20, 0.55), "ro": spring(19, 0.55), "ll": spring(20, 0.6), "rl": spring(19, 0.6)}
    HUM = {"lean": (0.024, 0.3), "twist": (0.030, 1.9), "tilt": (0.020, 4.1), "hy": (0.034, 2.7), "hp": (0.024, 5.3), "hr": (0.030, 0.9), "lo": (0.030, 3.3), "ro": (0.030, 5.9), "lt": (0.030, 1.4), "rt": (0.030, 4.6)}
    ARM = {"l": (spring(15, 0.42), 0.6), "r": (spring(13.8, 0.44), 3.8)}
    FOOT_LAG = {"l": 0.025, "r": 0.04}
    CH = ("px", "py", "pz", "yaw", "rooty", "lean", "twist", "tilt", "hy", "hp", "hr", "lt", "rt", "sit", "ll", "rl", "lo", "ro", "mj")

    def __init__(self, x, y, z, yaw, sit=True, breathe=0.6, phase=0.0, r6=1.0):
        self.r6, self.clock, self.cuts, self._m, self._mn = r6, 0.0, [], {}, -1        # clock: added to t for everything that never stops (breath, fidgets), so that it goes on from one part of a film to the next
        self.c = {k: Track() for k in self.CH}; self.breathe, self.phase = breathe, phase
        for k, v in (("px", x), ("py", y), ("pz", z), ("yaw", yaw), ("sit", 1.0 if sit else 0.0)):
            self.c[k] = Track(v)
        self.h = {"l": Track(ang(0.75, -0.1)), "r": Track(ang(0.75, -0.1))}; self.f = {"l": Track(under()), "r": Track(under())}; self.up = {"l": [], "r": []}; self._n, self._s = 0, {}

    def key(self, ch, t, v, ease="quad"):
        self.c[ch].add(t, v, ease); return self

    def keys(self, t, ease="quad", **kw):
        for k, v in kw.items():
            self.key(k, t, v, ease)
        return self

    def hand(self, side, t, target, ease="quad"):
        self.h[side].add(t, target, ease); return self

    def hard_cut(self, t):
        """The pose jumps at t (a cut): what comes after knows nothing of what was before."""
        Track.edits += 1; self.cuts.append(t); return self

    def _in(self, u, t):
        """Moment u, seen from t, kept on t's side of every hard cut."""
        for c in self.cuts:
            u = max(u, c) if t >= c - 1e-6 else min(u, c - 0.004)
        return u

    def _memo(self, key, f):
        if self._mn != Track.edits:
            self._mn, self._m = Track.edits, {}
        if key not in self._m:
            self._m[key] = f()
        return self._m[key]

    def weight(self, t):
        """Every step: how far the body goes over the foot it stands on (-1 .. 1, + = its left), and how much of a step it is (0 .. 1)."""
        x = n = 0.0
        for s in "lr":
            for t0, t1, _ in self.up[s]:
                if t0 < t < t1:
                    v = math.sin(PI * (t - t0) / (t1 - t0)) ** 2 * min(1.0, (t1 - t0) / 0.25); x += v * (-1 if s == "l" else 1); n = max(n, v)
        return x * self.r6, n * self.r6

    def sway(self, t):
        """The hips over the feet, in the character's frame (standing only)."""
        k = 1 - self.c["sit"].at(t)
        if not self.r6 or k <= 0 or self.c["mj"].at(t):
            return np.zeros(3)
        return np.array([0.09 * self.weight(t)[0] + 0.035 * self.r6 * hum(t + self.clock, self.phase + 0.4), 0, 0.028 * self.r6 * hum(t + self.clock, self.phase + 2.2)]) * k

    # ---- the easy way to key, in order of time: hold what it is until t0, then move, and be there at t1 (quad in and out)
    def go(self, t0, t1, ease="quad", **kw):
        for ch, v in kw.items():
            c = self.c[ch]; v0 = c.at(t0); c.cut(t0); c.add(t0, v0); c.add(t1, v, ease)
        return self

    def reach(self, side, t0, t1, target, ease="quad"):
        h = self.h[side]; a, b, u = h.seg(t0); h.cut(t0)
        fa, fb = getattr(a, "free", 0.0), getattr(b, "free", 0.0)
        h.add(t0, a if u == 0 else free(lambda actor, t, s, a=a, b=b, u=u: a(actor, t, s) + (b(actor, t, s) - a(actor, t, s)) * u, fa + (fb - fa) * u)); h.add(t1, target, ease); return self

    def spin(self, t0, t1, turns=1.0, yaw=None, cross="l"):
        """Turn on the spot, feet together, the head staying behind and then whipping round. yaw: where it faces in the end (default: `turns` more turns)."""
        y0 = self.c["yaw"].at(t0); y1 = y0 + 2 * PI * turns if yaw is None else yaw; d = 1 if y1 > y0 else -1; T = t1 - t0; o = "r" if cross == "l" else "l"
        self.go(t0, t1, yaw=y1); h0 = self.c["hy"].at(t0); self.go(t0, t0 + 0.32 * T, hy=-0.95 * d); self.go(t0 + 0.40 * T, t0 + 0.62 * T, hy=0.85 * d); self.go(t0 + 0.72 * T, t1, hy=h0)
        self.step(cross, t0 - 0.02, t0 + 0.30 * T, under(-0.28, 0.16), 0.12); self.step(o, t0, t0 + 0.30 * T, under(-0.20, -0.14), 0.05); return self

    def moonwalk(self, t0, t1, x, n=4, stride=0.42):
        """Glide backwards along x: one foot slides back flat while the other stays put, in turns."""
        x0 = self.c["px"].at(t0); d = 1 if x > x0 else -1; y = self.c["yaw"].at(t0); T = (t1 - t0) / n; self.go(t0, t1, "sine", px=x); z = self.c["pz"].at(t1)
        for i in range(n):
            s = "lr"[i % 2]; t = t0 + i * T; self.step(s, t, t + T, planted(self.c["px"].at(t + T) + d * stride * (1 if i < n - 1 else 0.3), z - 0.5 * (1 if s == "l" else -1) * math.sin(y)), 0.0)
        return self

    # ---- feet (standing). A foot target is the middle of the sole: planted(x, z) in the world, or under(out, fwd, up), which moves with the body.
    def foot(self, side, t, target, ease="quad"):
        self.f[side].add(t, target, ease); return self

    def step(self, side, t0, t1, target, lift=0.25, ease="quad"):
        """Stand on it until t0, put it down at t1; `lift` is how high it comes off the floor (0 = it slides)."""
        f = self.f[side]; a, b, u = f.seg(t0); f.cut(t0); f.add(t0, a if u == 0 else (lambda actor, t, s, a=a, b=b, u=u: a(actor, t, s) + (b(actor, t, s) - a(actor, t, s)) * u), "step" if u == 0 else "quad"); f.add(t1, target, ease); self.up[side].append((t0, t1, lift)); return self

    def scoot(self, t0, t1, x, steps=2, out=0.34, lift=0.0):
        """Slide along the seat to world x, the legs shuffling along, down on the seat all the time (the user's wish; lift > 0 raises them): the leading leg opens, the other one follows."""
        x0 = self.c["px"].at(t0); s = 1 if (x - x0) * math.cos(self.c["yaw"].at(t0)) > 0 else -1; a, b = ("l", "r") if s > 0 else ("r", "l")
        self.key("px", t0, x0); la, lb = self.c[a + "o"].at(t0), self.c[b + "o"].at(t0); T = (t1 - t0) / steps
        for n in range(steps):
            u = t0 + n * T
            self.key("px", u + T, x0 + (x - x0) * (n + 1) / steps)
            for q, leg, v, o in ((0.0, a, la, out), (0.42, b, lb, -out * 0.6)):
                self.key(leg + "o", u + q * T, v); self.key(leg + "o", u + (q + 0.30) * T, v + o); self.key(leg + "o", u + min(1.0, q + 0.62) * T, v)
                self.key(leg + "l", u + q * T, 0.0); self.key(leg + "l", u + (q + 0.26) * T, -lift); self.key(leg + "l", u + min(1.0, q + 0.56) * T, 0.0)
        return self

    def foot_at(self, side, t):
        """The sole's middle in the character's frame."""
        o, q = self.root(t); a, b, u = self.f[side].seg(t); g = self._in(t - self.FOOT_LAG[side] * self.r6, t); p = q.inv().apply(a(self, g, side) - o)
        if u:
            pb = q.inv().apply(b(self, g, side) - o)
            p = arc(HIP[side], p, pb, u) if max(p[1], pb[1]) > 0.5 else p + (pb - p) * u                  # a kick swings round the hip, a step goes along the floor
        for t0, t1, h in self.up[side]:
            if t0 < t < t1:
                p = p + [0, h * math.sin(PI * EASE["quad"]((t - t0) / (t1 - t0))), 0]
        return p

    def stand(self, t):
        """(hip height, {side: (hip place, leg rotation)}) in the character's frame: rigid legs from the hips to the feet, the corner of a tilted sole on the floor."""
        if self._n != Track.edits:                                      # solved once per moment, again after any new key
            self._n, self._s = Track.edits, {}
        if t in self._s:
            return self._s[t]
        F = {}; hy = []; w = self.sway(t)
        for s in "lr":
            f = self.foot_at(s, t); d = f - HIP[s] - w; h = min(1.7, math.hypot(d[0], d[2])); lo = math.sqrt(4 - h * h)
            c = 0.5 * (abs(d[0]) + abs(d[2])) / 2 * max(0.0, 1 - f[1] / 0.4); F[s] = f + [0, c, 0]; hy.append(F[s][1] + lo)
        y = min(hy); out = {}
        for s in "lr":
            d = F[s] - (HIP[s] * [1, 0, 1] + w + [0, y, 0]); L = np.linalg.norm(d); u = d / L; out[s] = (F[s] - 2 * u, swing(np.array([0, -1.0, 0]), u))
        self._s[t] = (y, out); return y, out

    def val(self, ch, t):
        c = self.c[ch]
        if not self.r6 or ch in ("px", "py", "pz", "yaw", "sit", "mj"):
            return c.at(t)
        return self._memo((ch, round(t, 6)), lambda: self._val(ch, t))

    def _val(self, ch, t):
        c = self.c[ch]; v = c.at(t)
        if ch in self.K:
            u = t + self.LEAD[ch]; e = sum(w * c.at(self._in(u - d, t)) for d, w in self.K[ch]); v += (e - v) * self.r6
        b, p = self.r6 * (0.6 + 0.4 * self.breathe), self.phase
        if ch in self.HUM:
            a, f = self.HUM[ch]; v += a * b * hum(t + self.clock, p + f)
        if ch == "rooty":
            w = self.weight(t)[1]; v += 0.022 * b * math.sin(1.79 * (t + self.clock) + p) + 0.010 * b * math.sin(2.61 * (t + self.clock) + 2 * p) + 0.035 * w * (1 - self.c["sit"].at(t))
        elif ch == "tilt":
            v -= 0.045 * self.weight(t)[0] * (1 - self.c["sit"].at(t))
        elif ch in ("ll", "rl"):
            v -= 0.012 * b * (1 + hum(t + self.clock, p + (2.0 if ch == "ll" else 5.0)))                       # only up: the seat is under them
        elif ch == "hr":
            v += 0.30 * self.r6 * (self.c["tilt"].at(self._in(t - 0.05, t)))                       # the head goes along with a tilt, a moment later
        return v

    # ---- frames
    def root(self, t):
        return np.array([self.val("px", t), self.val("py", t), self.val("pz", t)]), R.from_euler("y", self.val("yaw", t))

    def base(self, t):
        """The character's origin as the engine wants it: the torso bends at the waist, so its middle moves; "mj": the whole stiff body leaning over its toes."""
        o, q = self.root(t); m = self.c["mj"].at(t); w = self.turn(t).apply([0, 1.0, 0]) + (0 if m else self.sway(t))
        return o + q.apply([w[0], 0, w[2]] if m == 0 else [0, 0, 3 * math.sin(m) + math.copysign(TOE, m) * (1 - math.cos(m))]), q

    def turn(self, t):
        return R.from_euler("x", self.val("lean", t) + self.c["mj"].at(t)) * R.from_euler("y", self.val("twist", t)) * R.from_euler("z", self.val("tilt", t))

    def torso(self, t):
        m = self.c["mj"].at(t); k = self.val("sit", t); q = self.turn(t)
        if m:
            return q, k * -1.0 + self.val("rooty", t) + 3 * math.cos(m) - 3 + TOE * abs(math.sin(m))
        hip = 1.0 * k + (self.stand(t)[0] * (1 - k) if k < 1 else 0.0)
        return q, hip + q.apply([0, 1.0, 0])[1] - 3.0 + self.val("rooty", t)

    def to_world(self, p, t):
        o, q = self.base(t); return o + q.apply(p)

    def torso_point(self, p, t):
        """A place given in the rest frame of the torso (standing, feet y 0) -> world."""
        q, dy = self.torso(t); return self.to_world(ROOT + [0, dy, 0] + q.apply(p - ROOT), t)

    def _aim(self, side, t):
        a, b, u = self.h[side].seg(t); pa = a(self, t, side)
        if u == 0:
            return pa
        return arc(self.torso_point(SH[side], t), pa, b(self, t, side), u)

    def _dir(self, side, t):
        """From the shoulder to where the keys want the hand, in the character's frame."""
        return self._memo((side, round(t, 6)), lambda: self.root(t)[1].inv().apply(self._aim(side, t) - self.torso_point(SH[side], t)))

    def looseness(self, side, t):
        a, b, u = self.h[side].seg(t); a, b = getattr(a, "free", 0.0), getattr(b, "free", 0.0); return (a + (b - a) * u) * self.r6

    def _loose(self, side, t):
        """A free arm: on a spring behind its keys, dragged by the body, never still. (character's frame)"""
        K, ph = self.ARM[side]; d0 = self._dir(side, t); g = 1 if side == "l" else -1; d = sum(w * self._dir(side, self._in(t - s, t)) for s, w in K)
        d = d / max(1e-6, np.linalg.norm(d)) * np.linalg.norm(d0)
        a, b = self._in(t - 0.10, t), self._in(t - 0.02, t); h = max(0.02, b - a); (o0, q0), (o1, q1) = self.root(a), self.root(b); v = q1.inv().apply(o1 - o0) / h; w = (q0.inv() * q1).as_rotvec()[1] / h
        p = self.phase + ph; lag = -0.42 * np.tanh(0.09 * v * [1, 0, 1] / 0.42)                    # the hand hangs behind the way the body goes
        turn = R.from_euler("y", -0.40 * math.tanh(0.045 * w)) * R.from_rotvec([0.050 * hum(t + self.clock, p), 0.030 * hum(t + self.clock, p + 1.7), 0.035 * hum(t + self.clock, p + 3.1) + g * (0.045 + 0.22 * math.tanh(0.05 * abs(w)))])
        d = turn.apply(d) + lag; return d / max(1e-6, np.linalg.norm(d)) * np.linalg.norm(d0)

    def hand_target(self, side, t):
        """Between two targets the hand swings round the shoulder (an arc, never through the body's middle)."""
        p = self._aim(side, t); w = self.looseness(side, t)
        if w <= 0:
            return p
        c = self.torso_point(SH[side], t); return arc(c, p, c + self.root(t)[1].apply(self._memo(("loose", side, round(t, 6)), lambda: self._loose(side, t))), w)

    def arm(self, side, t):
        """(shoulder shift, arm rotation) in the torso frame."""
        o, qb = self.base(t); q, dy = self.torso(t)
        p = q.inv().apply(qb.inv().apply(self.hand_target(side, t) - o) - ROOT - [0, dy, 0]) + ROOT
        d = p - SH[side]; L = np.linalg.norm(d); u = d / max(L, 1e-6); e = L - REACH
        slide = SLIDE * math.tanh(e / SLIDE); w = self.looseness(side, t)
        if w > 0:                                                        # a fast swing pulls it out of its socket
            b = self._in(t - 0.03, t); slide += 0.06 * w * math.tanh(np.linalg.norm(self._dir(side, t) - self._dir(side, b)) / 0.03 / 12)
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
        """Seated: straight ahead, opened by "lo" / "ro", lifted by "ll" / "rl" (minus = up). Standing: from the hips to the feet, whatever the torso does."""
        q, dy = self.torso(t); k = self.val("sit", t); m = self.c["mj"].at(t); out = []; st = self.stand(t)[1] if k < 1 and not m else None
        o, qb = self.root(t); off = qb.inv().apply(self.base(t)[0] - o); C = ROOT + [0, dy, 0] + off                      # the torso's middle in the character's frame
        for s in "lr":
            if m:
                out.append((np.zeros(3), R.from_euler("x", self.val(s + "l", t)))); continue
            g = 1 if s == "l" else -1; hs = HIP[s] * [1, 0, 1] + [0, 1.0, 0]; sit = R.from_euler("y", g * self.val(s + "o", t)) * R.from_euler("x", -PI / 2 + self.val(s + "l", t))
            if st is None:
                H, r = hs, sit
            else:
                H, r = st[s]
                if k > 0:
                    H = H + (hs - H) * k; r = r * R.from_rotvec((r.inv() * sit).as_rotvec() * k)
            out.append((q.inv().apply(H - C) - (HIP[s] - ROOT), q.inv() * r))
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


class Fn:
    """A channel worked out by a function of time instead of keys: actor.c["px"] = Fn(lambda t: ...)."""

    def __init__(self, f):
        self.at = f


def skirt(actor, dur, fps=60, t0=0.0, top=-0.45, length=2.5):
    """Bake for an accessory's "cloth": the hem hangs on a spring behind the turns, opens when it spins and swings with the steps."""
    dt = 1 / (4 * fps); hem = actor.c["yaw"].at(t0); w = 0.0; o, q = actor.base(t0); p = np.array([o[0], o[2]]); pv = np.zeros(2); fl = 0.0; v = []
    n = int(round((dur - t0) * fps)) + 2
    for i in range(n):
        for k in range(4):
            t = t0 + i / fps + k * dt; yaw = actor.c["yaw"].at(t) + actor.c["twist"].at(t); w += (38 * (yaw - hem) - 5.5 * w) * dt; hem += w * dt
            o = actor.base(t)[0]; b = np.array([o[0], o[2]]); pv += (60 * (b - p) - 7 * pv) * dt; p = p + pv * dt; fl += (min(0.55, 0.055 * abs(w)) - fl) * 7 * dt
        q, dy = actor.torso(t); h = q.inv().apply([0, -length, 0]) - np.array([0, -length, 0])                    # it hangs down whatever the body does
        d = p - b; c, s = math.cos(yaw), math.sin(yaw); lx, lz = c * d[0] - s * d[1], s * d[0] + c * d[1]
        v += [round(float(max(-1.1, min(1.1, hem - yaw))), 4), round(float(fl), 4), round(float(max(-0.9, min(0.9, 0.8 * lx)) + 0.8 * h[0]), 4), round(float(max(-0.9, min(0.9, 0.8 * lz)) + 0.8 * h[2]), 4)]
    return {"t0": t0, "fps": fps, "top": top, "len": length, "v": v}


def hang(actor, dur, fps=60, t0=0.0, length=0.95):
    """Bake for a hair accessory's "hang": which way is down for a loose strand, in the head's own frame: a pendulum on the head, a quick and a slow one (each strand takes a mix)."""
    dt = 1 / (4 * fps); v = []; G = np.array([0, -length, 0.0]); st = [[actor.head(t0) + G, np.zeros(3), k, c] for k, c in ((85, 6.5), (42, 4.0))]
    for i in range(int(round((dur - t0) * fps)) + 2):
        for k in range(4):
            t = t0 + i / fps + k * dt; h = actor.head(t)
            for s in st:
                s[1] = s[1] + (s[2] * (h + G - s[0]) - s[3] * s[1]) * dt; s[0] = s[0] + s[1] * dt
                d = s[0] - h; n = np.linalg.norm(d); s[0] = h + d * (min(1.25, max(0.8, n / length)) * length / n)
        hq = R.from_euler("y", actor.val("yaw", t) + actor.val("hy", t)) * R.from_euler("x", actor.val("hp", t)) * R.from_euler("z", actor.val("hr", t))
        for s in st:
            d = hq.inv().apply(s[0] - h); v += [round(float(c), 4) for c in d / np.linalg.norm(d)]
    return {"t0": t0, "fps": fps, "v": v}
