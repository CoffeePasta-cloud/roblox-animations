"""Poses worked out in Python, frame by frame, for the engine's R6 rig (same joints and rotation order as Character.apply in src/engine.js).

    a = Actor("noob", scale=0.8, t0=0.0, dur=1.47, pose=lambda u: {...pose values...}, pos=lambda u: ([x, y, z], yaw))
    a.actions(), a.moves()            baked "keys" action and moves (60 fps, linear)
    a.point(u, "rsh", [0, -1.5, 0])   world place of a point of a limb; a.rot(u, "rsh") its rotation
    arm_to("r", [x, y, z])            {"rArmP", "rArmR"} pointing the arm at a place (torso frame, character studs)
    a.held(prop, "rsh", turn=lambda u: Rotation)   a prop in the fist, turned as wished in the torso frame ("bake")"""
import math

import numpy as np
from scipy.spatial.transform import Rotation as R

PI = math.pi
PIV = {"root": (0, 3, 0), "neck": (0, 4, 0), "lsh": (1.5, 3.65, 0), "rsh": (-1.5, 3.65, 0), "lhip": (0.5, 2, 0), "rhip": (-0.5, 2, 0)}
FPS = 60


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(u, a, b, ease=None):
    """0..1 progress of u through a..b, eased (quad in-out by default)."""
    x = clamp((u - a) / (b - a)); return (ease or quad)(x)


def quad(x):
    return 2 * x * x if x < 0.5 else 1 - (2 - 2 * x) ** 2 / 2


def out_back(x, c=1.70158):
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def out(x):
    return 1 - (1 - x) ** 2


def mix(a, b, w):
    return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * w for k in {**a, **b}}


def path(u, keys, ease=quad):
    """keys: [(time, value or pose dict), ...]"""
    if u <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if u <= tb:
            w = ease((u - ta) / (tb - ta)); return mix(a, b, w) if isinstance(a, dict) else a + (b - a) * w
    return keys[-1][1]


def arm_to(side, target, shift=(0, 0, 0)):
    s = -1 if side == "r" else 1; pv = PIV[side + "sh"]
    d = np.array(target, float) - np.array(pv) - np.array(shift); d /= np.linalg.norm(d)
    sg = 1 if -d[1] >= 0 else -1
    o = {side + "ArmP": math.atan2(d[2], sg * math.hypot(d[0], d[1])), side + "ArmR": math.atan2(s * d[0] * sg, -d[1] * sg)}
    for k, v in zip("XYZ", shift):
        if v:
            o[f"{side}Arm{k}"] = v
    return o


def fist(pose, joint="rsh", grip=(0, -1.5, 0)):
    """Where the fist is in the torso's frame (character studs, as arm_to takes them)."""
    q, o = Actor("x", 0, 0, lambda _: {k: v for k, v in pose.items() if "Arm" in k}, lambda _: ([0, 0, 0], 0)).frame(0, joint); return o + q.apply(grip)


class Actor:
    def __init__(self, cid, t0, dur, pose, pos, scale=1.0):
        self.id, self.t0, self.dur, self.scale = cid, t0, dur, scale
        self.n = int(math.ceil(dur * FPS)) + 1
        self._pose, self._pos = pose, pos

    def us(self):
        return [k / FPS for k in range(self.n)]

    def pose(self, u):
        return self._pose(u)

    def place(self, u):
        p, yaw = self._pos(u); return np.array(p, float), yaw

    def frame(self, u, joint):
        """(rotation, origin) of a joint in the world."""
        p, (o, yaw) = self.pose(u), self.place(u); g = lambda k: p.get(k, 0.0)
        Y = R.from_euler("y", yaw)
        J = R.from_euler("x", g("lean")) * R.from_euler("y", g("twist")) * R.from_euler("z", g("tilt"))
        c = np.array([0, 3 + g("rootY"), 0]); A = Y * J; at = lambda v: o + self.scale * Y.apply(c) + self.scale * A.apply(v)
        if joint == "root":
            return A, at([0, 0, 0])
        rel = np.array(PIV[joint]) - np.array(PIV["root"])
        if joint == "neck":
            return A * R.from_euler("y", g("headYaw")) * R.from_euler("x", g("headPitch")) * R.from_euler("z", g("headRoll")), at(rel)
        side, s = joint[0], 1 if joint[0] == "l" else -1
        if joint.endswith("sh"):
            k = side + "Arm"; rel = rel + [g(k + "X"), g(k + "Y"), g(k + "Z")]
            q = R.from_euler("z", s * g(k + "R")) * R.from_euler("x", -g(k + "P")) * R.from_euler("y", -s * g(k + "T"))
        else:
            k = side + "Leg"; rel = rel + [0, g(k + "Y"), g(k + "Z")]; q = R.from_euler("z", s * g(k + "R")) * R.from_euler("x", -g(k + "P"))
        return A * q, at(rel)

    def point(self, u, joint, v):
        q, o = self.frame(u, joint); return o + self.scale * q.apply(v)

    def rot(self, u, joint):
        return self.frame(u, joint)[0]

    def boxes(self, u):
        """[(rotation, centre, half extents)] of the torso and the legs in the world."""
        q, o = self.frame(u, "root"); L = [(q, o, self.scale * np.array([1, 1, 0.5]))]
        for h in ("lhip", "rhip"):
            q, _ = self.frame(u, h); L.append((q, self.point(u, h, [0, -1, 0]), self.scale * np.array([0.5, 1, 0.5])))
        return L

    def actions(self):
        ks = []
        for u in self.us():
            ks.append({"t": round(u, 4), "ease": "linear", **{k: round(float(v), 4) for k, v in self.pose(u).items()}})
        allk = {k for q in ks for k in q}; return [{"char": self.id, "anim": "keys", "start": round(self.t0 - 0.05, 4), "end": round(self.t0 + self.dur + 0.1, 4), "fade": 0.001, "breathe": 0,
                                                    "keys": [{"t": 0.0, "ease": "linear", **{k: v for k, v in ks[0].items() if k not in ("t", "ease")}}] +
                                                    [{**{k: 0.0 for k in allk if k not in q}, **q, "t": round(q["t"] + 0.05, 4)} for q in ks]}]

    def moves(self):
        out_ = []
        for u in self.us():
            p, y = self.place(u); out_.append({"char": self.id, "t": round(self.t0 + u, 4), "pos": [round(float(v), 4) for v in p], "yaw": round(float(y), 4), "faceDir": False, "ease": "linear"})
        if all(m["pos"] == out_[0]["pos"] and m["yaw"] == out_[0]["yaw"] for m in out_):
            return []
        return out_

    def held(self, prop, joint="rsh", grip=(0, -1.5, 0), turn=None, local=False, off=(0, 0, 0)):
        """turn(u): the prop's rotation in the torso's frame (local=True: in the hand's own frame); off: grip point inside the prop frame."""
        v = []
        for u in self.us():
            _, yaw = self.place(u); q = turn(u) if turn else R.identity()
            q = self.rot(u, joint) * q if local else self.rot(u, "root") * q
            p = self.point(u, joint, grip) - q.apply(np.array(off) * prop.get("scale", 1)); v += [round(float(x), 4) for x in (*p, *q.as_quat())]
        prop.update({"pos": v[:3], "bake": {"t0": round(self.t0, 4), "fps": FPS, "v": v}, "noCollide": True}); return prop
