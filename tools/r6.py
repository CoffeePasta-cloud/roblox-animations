"""The engine's R6 skeleton in Python (same joints and rotation order as Character.apply in src/engine.js), to work poses out against the world:
where a hand or head is, the arm angles that put a hand on a point, and legs that stay on the floor.

    c = R6(scale=0.95)
    c.point(pose, pos, yaw, "rsh", [0, -1.65, 0])        # world place of the right hand
    c.reach(pose, pos, yaw, "l", target)                 # sets lArmP / lArmR (and a small shoulder shift) so the left hand touches target; returns the miss in studs
    c.aim(pose, "r", [x, y, z])                          # arm along a direction given in the torso's own frame
    kneel_legs(a, b)                                     # both legs folded back by a (left), b (right); 0 = standing, PI/2 = fronts flat on the floor
"""
import math

import numpy as np

PIV = {"root": np.array([0, 3.0, 0]), "neck": np.array([0, 4.0, 0]), "lsh": np.array([1.5, 3.65, 0]), "rsh": np.array([-1.5, 3.65, 0]), "lhip": np.array([0.5, 2.0, 0]), "rhip": np.array([-0.5, 2.0, 0])}
HAND = np.array([0, -1.65, 0.0])


def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class R6:
    def __init__(self, scale=1.0):
        self.s = scale

    def torso(self, p, pos, yaw):
        g = lambda k: p.get(k, 0.0)
        return ry(yaw) @ rx(g("lean")) @ ry(g("twist")) @ rz(g("tilt")), np.array(pos, float) + ry(yaw) @ np.array([0, 3 + g("rootY"), 0]) * self.s

    def joint(self, p, pos, yaw, j):
        g = lambda k: p.get(k, 0.0); A, o = self.torso(p, pos, yaw)
        if j == "root":
            return A, o
        d = PIV[j] - PIV["root"]
        if j == "neck":
            L = ry(g("headYaw")) @ rx(g("headPitch")) @ rz(g("headRoll"))
        else:
            sd, k = (1, j[0] + ("Arm" if "sh" in j else "Leg")) if j[0] == "l" else (-1, "r" + ("Arm" if "sh" in j else "Leg"))
            d = d + np.array([g(k + "X"), g(k + "Y"), g(k + "Z")]); L = rz(sd * g(k + "R")) @ rx(-g(k + "P")) @ ry(-sd * g(k + "T"))
        return A @ L, o + A @ d * self.s

    def point(self, p, pos, yaw, j, local):
        A, o = self.joint(p, pos, yaw, j); return o + A @ np.array(local, float) * self.s

    @staticmethod
    def aim(p, side, d):
        d = np.array(d, float); d = d / (np.linalg.norm(d) or 1); s = 1 if side == "l" else -1
        p[side + "ArmP"] = math.asin(max(-1, min(1, d[2]))); p[side + "ArmR"] = math.atan2(s * d[0], -d[1]) if math.hypot(d[0], d[1]) > 1e-6 else 0.0

    @staticmethod
    def armdir(p, side):
        P, R, s = p.get(side + "ArmP", 0.0), p.get(side + "ArmR", 0.0), 1 if side == "l" else -1
        return np.array([s * math.cos(P) * math.sin(R), -math.cos(P) * math.cos(R), math.sin(P)])

    def reach(self, p, pos, yaw, side, target, w=1.0, slack=0.35, length=1.65):
        """w blends from the arm's present direction (0) to the target (1)."""
        A, o = self.torso(p, pos, yaw); sh = o + A @ (PIV[side + "sh"] - PIV["root"]) * self.s
        v = A.T @ (np.array(target, float) - sh) / self.s; n = np.linalg.norm(v); d = v / n; e = n - length; k = max(-slack, min(slack, e))
        d0 = self.armdir(p, side); m = d0 * (1 - w) + d * w; self.aim(p, side, m)
        for i, ax in enumerate("XYZ"):
            p[side + "Arm" + ax] = p.get(side + "Arm" + ax, 0.0) * (1 - w) + float(d[i] * k * w)
        return abs(e - k) * self.s


def put_leg(c, p, pos, yaw, side, H, R):
    """Leg placed in the world whatever the torso does: its top end (hip) at H, turned by the matrix R (identity = straight down, facing +z)."""
    A, o = c.torso(p, pos, yaw); sd = 1 if side == "l" else -1; L = A.T @ R; k = side + "Leg"                      # L = Rz(sd r) Rx(-P) Ry(-sd T)
    P = -math.asin(max(-1, min(1, L[2, 1]))); r = math.atan2(-L[0, 1], L[1, 1]); T = math.atan2(-L[2, 0], L[2, 2]); d = A.T @ (np.array(H, float) - o) / c.s - (PIV[side + "hip"] - PIV["root"])
    p[k + "P"], p[k + "R"], p[k + "T"] = P, sd * r, -sd * T
    for i, ax in enumerate("XYZ"):
        p[k + ax] = float(d[i])


def plant(c, p, pos, yaw, side, foot, turn=0.0):
    """A standing leg: the sole stays on `foot` (world), the leg swings about it so its top stays under the hip."""
    A, o = c.torso(p, pos, yaw); hip = o + A @ (PIV[side + "hip"] - PIV["root"]) * c.s; f = np.array(foot, float); u = hip - f; u = u / np.linalg.norm(u); f = f + [0, 0.46 * c.s * (abs(u[0]) + abs(u[2])), 0]; z = ry(turn) @ np.array([0, 0, 1.0]); x = np.cross(u, z); x /= np.linalg.norm(x); z = np.cross(x, u)
    put_leg(c, p, pos, yaw, side, f + u * 2 * c.s, np.column_stack([x, u, z]))


def lowest(c, p, pos, yaw):
    """Height of the lowest corner of the two legs (legs are 1 x 2 x 1 with rounded edges)."""
    return min(c.point(p, pos, yaw, j, [x, y, z])[1] for j in ("lhip", "rhip") for x in (-0.46, 0.46) for y in (-1.98, -0.04) for z in (-0.46, 0.46))


drop = lambda a: 2 * math.cos(a) + 0.5 * math.sin(abs(a))          # height of the hip of a leg turned by a, its lowest corner on the floor


def kneel_legs(a, b=None):
    """Legs folded back by a / b, toes or fronts on the floor; the torso rests on the more folded leg's thigh end."""
    b = a if b is None else b; m = max(a, b); root = 2 * math.cos(m) + math.sin(m) - 2; o = {"rootY": root}
    for s, q in (("l", a), ("r", b)):
        o[s + "LegP"] = -q; o[s + "LegY"] = drop(q) - 2 - root; o[s + "LegZ"] = 0.78 * math.sin(max(0, q)) ** 2 if q > 0 else 0.62 * min(1, -q / 0.36) * min(1, max(0, -root) * 1.4)
    return o


EASES = {"io": lambda x: 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2, "in": lambda x: x * x, "in3": lambda x: x ** 3, "out": lambda x: 1 - (1 - x) ** 2, "out3": lambda x: 1 - (1 - x) ** 3, "lin": lambda x: x,
         "back": lambda x: 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2, "sine": lambda x: (1 - math.cos(math.pi * x)) / 2}


def track(*keys):
    """track((t, v), (t, v, ease), ...) -> f(t); v a number or a list; the ease is the way INTO that key (default io)."""
    ks = [(k[0], np.array(k[1], float), k[2] if len(k) > 2 else "io") for k in keys]

    def f(t):
        if t <= ks[0][0]:
            r = ks[0][1]
        elif t >= ks[-1][0]:
            r = ks[-1][1]
        else:
            i = next(i for i in range(1, len(ks)) if t < ks[i][0]); a, b = ks[i - 1], ks[i]; r = a[1] + (b[1] - a[1]) * EASES[b[2]]((t - a[0]) / (b[0] - a[0]))
        return float(r) if r.ndim == 0 else r
    return f
