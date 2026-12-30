"""Toilet bullies, part 1: a noob on his knees, held by two bullies, gets slapped, the dark comes down over his face, he rips an arm free, stands up and plants the slapper's
face in the floor; the other one runs, and meets him again in the hallway.

Music: the user's song (song.mp3) as it is; everything hits its kicks: slap 2.04, the dark creeps in round 4, arm ripped free 6.08, grab 7.00, slam 8.10 (the drop), teleport 15.01.
Every motion is worked out here in Python on the R6 skeleton (tools/r6.py), 60 poses a second, so hands really hold what they hold: the bullies' hands
follow the noob's wrists, the noob's hand stays on the bully's head all the way into the floor. scene(t) is the slow motion after the slam.

Run: .venv/bin/python shorts/toilet-bully/build_script.py, then node scripts/render.mjs shorts/toilet-bully --still ... or scripts/render-parallel.sh shorts/toilet-bully
Faces: stand_in/*.png are stand-ins; the user's own go in faces/ under the same names.
"""
import json
import functools
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from r6 import EASES, PIV, R6, kneel_legs, lowest, plant, put_leg, rx, ry, track  # noqa: E402
from sets.school_hallway import hallway  # noqa: E402
from sets.school_toilet import FLOOR, toilet  # noqa: E402

PI, S, FPS, W = math.pi, math.sin, 60, "/shorts/toilet-bully/"
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)

# ============================================================ timing (s; hits of the song: 1.42 2.04 4.06 6.08 7.48 8.10 9.45 10.09 11.47 12.10 12.49 13.49 14.11 15.01 15.50, second drop 16.14)
T_B, SLAP, T_D, FADE, DARK, T_POV, LOOK, T_E, T_F, RIP, RISE, GRAB, WIND, HIT, T_I = 1.42, 2.04, 2.72, 3.30, 4.40, 4.62, 4.88, 5.46, 5.92, 6.08, 6.26, 7.00, 7.96, 8.10, 9.45
SWAP = 4.16                                                       # the hurt face has faded away. T_POV to T_E: seen by the bully who is about to be slammed, the only time an eye glows
T_J, TURN, SHOVE, T_L, T_L2, T_SIDE, TP, FACE, T_SM = 10.09, 11.40, 12.10, 12.49, 13.49, 14.50, 15.01, 15.51, 15.85      # TP: grabbed by the collar; FACE: he turns round; T_SM: what he sees
TILT, T_DK, T_P, T_AU, DUR = 16.14, 16.65, 18.16, 20.18, 23.18                  # the smiling head tips over, the dark comes back, both fists, the last scene (eyes shut, right hand only)
DARK1, DARK2, DARK3 = 1, 0.33, 0.29                                  # the black on the top half of his head: toilet (solid black, the user: "fully, only in the toilet"), hallway, fists. The hallway ones come out at about 40% opacity on the screen, measured (the user: "like 40%"); a face in the shade needs a smaller number
FINAL = os.environ.get("FINAL") == "1"                              # motion blur on the fists is slow to render: only for the finished video (FINAL=1), the user's wish
BEAT = 0.505                                                      # kick to kick after the second drop (16.14)
SLOW = 0.062                                                      # speed of the world after the slam
HX = 60.0                                                         # the school hallway stands here


def scene(t):
    """Scene time: real time, very slow after the slam, real time again (dust down, body flat) from the cut to the other bully."""
    u = t - HIT; r = 0.10
    if u <= 0:
        return t
    if t >= T_J:
        return HIT + 0.95 + (t - T_J)
    v = min(u, r); return HIT + SLOW * u + (1 - SLOW) * (r / 3) * (1 - (1 - v / r) ** 3)


N, A, B = R6(1.05), R6(1.05), R6(1.05)                            # all three the same size
V = lambda *a: np.array(a, float)
P1 = V(-0.15, 0, 0.55)                                            # where the noob stands up, and drops again with the slam
SPOT = V(-2.18, 0.0, 1.05)                                        # where the face meets the floor
hc = V(0, 0.6, 0)                                                 # middle of a head, from the neck
FAR = V(200, 0, 200)                                              # off stage
clip = lambda x: min(1.0, max(0.0, x)); smooth = lambda x: (lambda q: q * q * (3 - 2 * q))(clip(x))


def stand(c, p, pos, yaw, feet, turn=None, lift=(0, 0)):
    """Feet planted at feet = (left, right) in the world, whatever the body does; the body comes down just enough for the leg tops to stay inside it.
    It leans about the hips, so laughing or swaying never moves the legs. Returns the place of the body."""
    p["rootY"] = 0.0; pos = pos + (c.torso(p, [0, 0, 0], yaw)[0] @ V(0, 1, 0)) * [1, 0, 1] * c.s; T, o = c.torso(p, pos, yaw); dy = 9.0
    for s, x, f, up in (("l", 0.5, feet[0], lift[0]), ("r", -0.5, feet[1], lift[1])):
        h = o + T @ V(x, -1, 0) * c.s; d = math.hypot(h[0] - f[0], h[2] - f[2]); dy = min(dy, f[1] - up + math.sqrt(max(0.5, (2 * c.s) ** 2 - d * d)) - h[1])
    p["rootY"] = (min(dy, 0.0) - 0.04) / c.s
    for s, f in (("l", feet[0]), ("r", feet[1])):
        plant(c, p, pos, yaw, s, f, yaw if turn is None else turn)
    return pos


class Steps:
    """Feet that stay put and step one at a time: Steps(left, right, [(side, t0, t1, to), ...]) -> (positions, lifts) at t."""
    def __init__(self, l, r, steps):
        self.q = {"l": V(*l), "r": V(*r)}; self.st = steps

    def __call__(self, t):
        q = dict(self.q); up = {"l": 0.0, "r": 0.0}
        for s, a, b, to in self.st:
            if t >= b:
                q[s] = V(*to)
            elif t > a:
                u = (t - a) / (b - a); q[s] = q[s] + (V(*to) - q[s]) * smooth(u); up[s] = 0.32 * S(PI * u)
        return (q["l"] + [0, up["l"], 0], q["r"] + [0, up["r"], 0]), (up["l"], up["r"])


def spots(c, pos, yaw, w=0.58):
    side = ry(yaw) @ V(1, 0, 0) * w * c.s; return V(*pos) + side, V(*pos) - side


# ============================================================ the noob: on his knees the whole fight (legs stay where they are, only the body moves on top of them)
KNEE = 1.24                                                       # legs tipped back from standing (PI/2 = flat on the floor): the knee end is up, the toes are down
n_lean = track((0, 0.42), (0.28, 0.47), (1.05, 0.10), (1.3, 0.05, "out"), (1.9, 0.07), (SLAP, 0.05), (2.15, 0.24, "out"), (2.7, 0.30), (FADE, 0.16), (DARK, 0.24), (LOOK, 0.24), (LOOK + 0.24, 0.10, "out"), (5.93, 0.12), (6.02, 0.24), (RIP + 0.10, -0.06, "out"), (RISE + 0.10, 0.22), (6.74, 0.02), (6.88, -0.06), (GRAB, 0.16, "in"), (7.40, 0.26), (7.80, -0.02), (WIND, -0.10), (HIT, 0.80, "in"), (HIT + 0.2, 0.90, "out"))
n_tilt = track((0, 0.05), (0.6, -0.04), (1.3, 0.02), (SLAP, 0.0), (2.14, -0.16, "out"), (2.7, -0.08), (FADE, -0.03), (4.2, 0), (5.95, 0), (RIP + 0.08, 0.08, "out"), (6.6, 0), (GRAB, 0.05), (WIND, 0.08), (HIT, -0.08, "in"))
n_twist = track((0, 0), (1.95, -0.04), (SLAP, 0), (2.14, 0.22, "out"), (2.8, 0.08), (4.2, 0), (LOOK, 0), (LOOK + 0.25, -0.12, "out"), (5.95, -0.12), (6.03, 0.14), (RIP + 0.10, -0.40, "out"), (6.60, -0.20), (6.86, -0.35), (GRAB, 0.68, "in"), (7.40, 0.60), (7.80, 0.30), (WIND, 0.22), (HIT, 0.50, "in"), (HIT + 0.2, 0.58, "out"))
n_yaw = track((RIP, 0), (6.80, -1.20, "io"), (WIND, -1.20), (HIT, -1.18))
n_hp = track((0, 0.84), (0.28, 0.92), (0.72, 0.42), (0.88, 0.50), (1.28, -0.16, "out"), (1.9, -0.10), (SLAP, -0.08), (2.12, 0.10, "out"), (2.6, 0.26), (FADE - 0.15, 0.04), (DARK + 0.12, 0.60, "sine"), (LOOK, 0.62), (LOOK + 0.24, -0.26, "back"), (5.95, -0.22), (6.2, -0.05), (6.8, -0.10), (GRAB, 0.0), (7.4, 0.22), (WIND, 0.16), (HIT, 0.12, "in"), (HIT + 0.2, -0.05, "out"))      # his head sinks slowly while the dark comes down over it
n_hy = track((0, 0.10), (0.7, -0.08), (1.28, 0.0), (1.85, -0.10), (SLAP - 0.02, -0.08), (2.11, 0.98, "out"), (2.32, 0.80), (2.7, 0.60), (FADE - 0.15, 0.12), (DARK, 0.06))
n_wy = track((DARK, 0.06), (LOOK, 0.12), (LOOK + 0.24, -1.14, "back"), (6.0, -1.12), (6.8, -1.18), (WIND, -1.10), (HIT, -0.45, "in"), (HIT + 0.2, -0.40))      # from the dark on: where the face points in the world. He snaps round to the bully he is about to slam and never lets go of him
n_hr = track((0, 0.10), (0.6, -0.08), (1.28, 0.05), (SLAP, 0), (2.11, -0.30, "out"), (2.7, -0.12), (FADE, 0.0), (LOOK, 0), (LOOK + 0.24, 0.16, "back"), (6.0, 0.12), (6.4, 0))
n_down = track((RISE, 1.0), (6.74, 0.0, "io"), (WIND, 0.0), (HIT, 1.0, "in"))                         # 1 = on his knees, 0 = standing; he only ever drops with the slam, no jump
n_base = track((RISE, [0, 0, 0]), (6.74, P1, "io"))
HOLD = {"r": V(-1.88, 4.12, 0.42), "l": V(1.88, 4.12, 0.42)}      # the bullies keep his fists here
n_la = track((6.20, [0.05, 2.38]), (6.42, [-0.20, 1.70], "out"), (6.70, [-0.10, 0.30]), (6.88, [0.45, 0.35]), (GRAB, [-0.55, 0.35]), (WIND, [-0.75, 0.45]), (HIT, [-0.95, 0.40], "in"), (HIT + 0.2, [-1.10, 0.50], "out"))
n_rip = track((6.02, [0, 0, 0]), (RIP + 0.09, [0.35, -0.25, 0.90], "out3"), (6.36, [0.20, -0.60, 0.55]), (6.62, [-0.25, -0.95, 0.10]), (6.86, [-0.75, 0.15, -0.55]))              # the freed right arm: direction in the torso's frame


def kneel(p, base, yaw, down=1.0):
    """down 1: both legs on their toes and tipped back by KNEE, fixed on the floor, the torso sunk into their top sides, so there is never a gap. down 0: standing, one foot ahead."""
    c = N; R = ry(yaw); f = p["lean"]; hy = lambda a: 2 * math.cos(a) + 0.5 * S(abs(a)); HK = V(0, hy(KNEE), 0.70) * c.s
    top = lambda z: (HK[1] + 0.5 * c.s * S(KNEE)) - ((HK[2] - 0.5 * c.s * math.cos(KNEE)) - z) / math.tan(KNEE)              # height of the legs' upper side at depth z
    ang = {"l": -0.24 * (1 - down) + KNEE * down, "r": 0.26 * (1 - down) + KNEE * down}
    y = (min(hy(a) for a in ang.values()) - 0.10 * (1 - down)) * c.s + down * (top(-0.475) - 0.05 - HK[1]) - 0.475 * abs(S(f)) * 0.75 - 0.6 * abs(S(p["tilt"])); T = c.torso(p, [0, 0, 0], yaw)[0]
    o = V(*base) + [0, y, 0] + T @ V(0, 1, 0) * c.s; p["rootY"] = o[1] / c.s - 3; pos = V(o[0], 0, o[2])
    for s, x in (("l", 0.5), ("r", -0.5)):
        put_leg(c, p, pos, yaw, s, V(*base) + R @ V(x * c.s, hy(ang[s]) * c.s, HK[2] * down), R @ rx(ang[s]))
    return pos


def noob(ts, t=None, st={}):
    t = ts if t is None else t
    if t >= T_J:
        return noob_after(t)
    hold = clip((6.0 - ts) / 0.3); b = S(ts * 6.6)                # breathing hard, trembling
    p = dict(lean=n_lean(ts) + 0.020 * b, tilt=n_tilt(ts) + 0.030 * S(ts * 3.4 + 0.6) * hold, twist=n_twist(ts) + 0.045 * S(ts * 4.3) * hold,
             headPitch=n_hp(ts) - 0.018 * b + 0.007 * S(ts * 41) * hold, headYaw=n_hy(ts) + 0.02 * S(ts * 2.3) * hold, headRoll=n_hr(ts) + 0.03 * S(ts * 3.1 + 1) * hold)
    yaw = n_yaw(ts); hw = smooth((ts - DARK) / 0.1); p["headYaw"] = p["headYaw"] * (1 - hw) + (n_wy(ts) - yaw - p["twist"]) * hw; pos = kneel(p, n_base(ts), yaw, n_down(ts)); jig = V(0.05 * S(ts * 5.3), 0.05 * S(ts * 7.1 + 1), 0.04 * S(ts * 6.3)); kick = math.exp(-max(0, ts - SLAP) / 0.18) * (ts > SLAP) * S((ts - SLAP) * 26) * 0.10
    for s, off in (("l", 6.20), ("r", 6.02)):
        N.reach(p, pos, yaw, s, HOLD[s] + jig * (1 if s == "l" else -1) + [kick, 0, 0], slack=0.45)
        if ts > off:                                              # let go / ripped free: from there to its own swing
            if s not in st:
                q = noob(off); st[s] = (R6.armdir(q[0], s), [q[0][s + "Arm" + k] for k in "XYZ"])
            d0, o0 = st[s]; w = smooth((ts - off) / 0.12)
            if s == "l":
                q = {}; q["lArmP"], q["lArmR"] = n_la(ts); d1 = R6.armdir(q, "l")
            else:
                d1 = n_rip(ts)
            R6.aim(p, s, d0 * (1 - w) + d1 * w)
            for k, v in zip("XYZ", o0):
                p[s + "Arm" + k] = v * (1 - w)
    return p, pos, yaw


RUN_V, Z0 = 11.4, -19.0                                           # the other bully comes out of the toilet door and runs down the hallway
ZG = Z0 + RUN_V * (TP - T_L); ZE = ZG + 0.25                      # grabbed here; comes to rest here
bz = track((T_L - 0.2, Z0 - 0.2 * RUN_V), (TP, ZG, "lin"), (TP + 0.10, ZG + 0.62, "out"), (TP + 0.42, ZE, "io"))
NO, BYAW, NYAW = V(HX + 0.80, 0, ZE - 2.75), math.atan2(0.80, -2.75), math.atan2(-0.80, 2.75)          # the noob behind him, and the ways they face each other
kick_ = lambda x, up, d: 0.0 if x <= 0 else min(1.0, x / up) * math.exp(-max(0.0, x - up) / d)
rj = random.Random(5); RV = [V(rj.uniform(-1, 1), rj.uniform(-0.6, 1.2), rj.uniform(-1, 1)) for _ in range(400)]
HB = V(HX, 4.6 * B.s, ZE); _d = (NO - V(HX, 0, ZE)) / 2.864; _e = ry(NYAW) @ V(1, 0, 0)                               # his head's place, the way to the noob, the noob's left
# both fists: five blows a kick, the gap between them always the same (the user), the first of each five a heavy one; the kinds of punches vary
_kd = ["jab", "hook", "jab", "upper", "over", "jab", "hook", "over", "jab", "hook", "upper", "jab", "over"]
JABS = [{"h": T_P + BEAT / 5 * k, "s": "rl"[k % 2], "kind": _kd[k % len(_kd)], "heavy": k % 5 == 0, "dur": 0.055 + 0.025 * abs(RV[k][0]) + 0.02 * (k % 5 == 0)} for k in range(int(round((T_AU - T_P) / BEAT * 5)))]
# while the fists fly the noob walks at him and he staggers backwards, always a step out of reach of a short arm
GAP, WD, WV, WP = 0.36, V(-0.10, 0, 0.995), 1.45, 0.337            # how much further apart they are than at the grab, the way down the hallway, studs/s, a step every WP s
go = lambda t: WD * WV * (t - T_P)
HB2 = V(HX, 0, ZE) - _d * GAP


def strides(c, p0, yaw, t0, w, first):
    """Feet for a steady walk (forwards or backwards) of a body at p0 + go(t): each foot comes down half a stride ahead and stays put."""
    at = lambda s, t: spots(c, p0 + go(t), yaw, w)[0 if s == "l" else 1]; o = "r" if first == "l" else "l"; du = 0.27; mid = (2 * WP - du) / 2; q = {first: at(first, t0 - mid), o: at(o, t0 - mid + WP)}
    return Steps(q["l"], q["r"], [(s, a, a + du, at(s, a + du + mid)) for k in range(8) for s in [first if k % 2 == 0 else o] for a in [t0 + k * WP]])


n_walk, b_walk = strides(N, NO, NYAW, T_P - 0.10, 0.62, "l"), strides(B, HB2, BYAW, T_P - 0.02, 0.62, "r")
# the last scene: the right fist alone, four blows a kick, again evenly spaced
_ak = ["over", "side", "upper", "over", "side", "over", "upper", "side"]
AURA = [{"h": T_AU + BEAT / 4 * k, "s": "r", "kind": _ak[k % 8], "heavy": k % 4 == 0, "dur": 0.05 + 0.02 * abs(RV[k + 60][0])} for k in range(int((DUR - 0.05 - T_AU) / BEAT * 4) + 1)]
AN, AB = V(HX + 0.55, 0, ZE - 2.4), V(HX - 1.05, 0, ZE - 4.75); ABYAW = 0.06                                                    # the last scene, same hallway: the bully behind his right shoulder
TIP, SIDE = 0.42, 0.95; T_FALL = DUR - 1.05                                              # from here he goes down
COCK = {"jab": ([1.40, 0.45, 0.45], None), "hook": ([2.55, 0.75, 0.30], [2.45, 1.0, 1.7]), "upper": ([1.45, -0.95, 0.75], [1.05, -0.5, 1.9]), "over": ([2.10, 2.0, 0.25], [1.5, 2.3, 1.6]),
        "a_over": ([2.05, 2.25, 0.35], [2.1, 2.2, -1.2]), "a_side": ([3.15, 0.75, 0.15], [3.0, 1.1, -1.2]), "a_upper": ([2.25, -1.0, 0.10], [2.2, -0.6, -1.5])}      # where a fist winds up, and the bend in its way in (torso frame, mirrored for the right)
STICK = 0.022


def limb(c, p, pos, yaw, s, target, slack=0.85):
    """An arm to a world point by the shortest turn from hanging down, so it never spins about its own length."""
    A, o = c.torso(p, pos, yaw); sd = 1 if s == "l" else -1; sh = o + A @ (PIV[s + "sh"] - PIV["root"]) * c.s; v = A.T @ (np.array(target, float) - sh) / c.s; n = np.linalg.norm(v); d = v / n; k = max(-slack, min(slack, n - 1.65))
    turn(p, s, d)
    for i, ax in enumerate("XYZ"):
        p[s + "Arm" + ax] = float(d[i] * k)
    return abs(n - 1.65 - k) * c.s


def turn(p, s, d):
    d = np.array(d, float); d = d / np.linalg.norm(d); a = V(0, -1, 0); x = np.cross(a, d); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); L = np.eye(3) + K + K @ K / max(1e-6, 1 + a @ d); sd = 1 if s == "l" else -1
    p[s + "ArmP"], p[s + "ArmR"], p[s + "ArmT"] = -math.asin(max(-1, min(1, L[2, 1]))), sd * math.atan2(-L[0, 1], L[1, 1]), -sd * math.atan2(-L[2, 0], L[2, 2])


_ft = {}


def fist_at(H, k):
    """Where blow k lands: on the bully's face where it really is at that moment."""
    q = H[k]; key = (q["h"], q["s"])
    if key not in _ft:
        c = B.point(*bully_b_end(max(T_AU if H is AURA else T_P, q["h"] - 1e-4)), "neck", [0, 0.6, 0]); sg = 1 if q["s"] == "l" else -1; j = RV[k + 150]
        if H is AURA:
            m = AN + V(-1.55, 0, 0) - c; m[1] = 0; m = m / np.linalg.norm(m); f = c + m * 0.62 + {"over": V(0.05, 0.30, 0), "side": V(-0.32, 0.0, -0.02), "upper": V(0.0, -0.40, 0)}[q["kind"]]
        else:
            f = c + {"jab": _d * 0.62 + _e * sg * 0.16, "hook": _d * 0.46 + _e * sg * 0.66, "upper": _d * 0.62 + _e * sg * 0.08 + V(0, -0.42, 0), "over": _d * 0.56 + _e * sg * 0.18 + V(0, 0.36, 0)}[q["kind"]] + V(0, 0.08 * j[0], 0)
        _ft[key] = f
    return _ft[key]


def punch(c, p, pos, yaw, s, t, H):
    """The fist of side s: stays on the face for a blink, snaps back, winds up its own way, and comes in along its own curve."""
    sg = 1 if s == "l" else -1; I = [k for k, q in enumerate(H) if q["s"] == s]; a = [k for k in I if H[k]["h"] <= t]; z = [k for k in I if H[k]["h"] > t]; W_ = lambda v: c.point(p, pos, yaw, "root", V(sg * v[0], v[1], v[2]))
    if H is AURA and s == "r" and not z and t >= H[a[-1]]["h"] + STICK:                 # the last blow: the arm swings on through and down, so the falling bully stays in view
        w_ = EASES["out"](clip((t - H[a[-1]]["h"] - STICK) / 0.12)); return limb(c, p, pos, yaw, s, fist_at(H, a[-1]) + V(0.10, -1.15, 0.25) * w_)
    pre = "a_" if H is AURA else ""; zk = H[z[0]] if z else None; ck, ct = COCK[pre + (zk["kind"] if zk else "over" if pre else "jab")]
    if a and t < H[a[-1]]["h"] + STICK:
        return limb(c, p, pos, yaw, s, fist_at(H, a[-1]))
    t0 = H[a[-1]]["h"] + STICK if a else t - 1; T = (zk["h"] - t0) if zk else 9; amp = max(0.62, clip(T / 0.24)); C = W_(ck)
    if not pre:
        C = C * amp + W_([1.35, 0.55, 1.05]) * (1 - amp)
    F0 = fist_at(H, a[-1]) if a else C; ds = min(zk["dur"], 0.5 * T) if zk else 0; q = EASES["out"](clip((t - t0) / max(1e-3, min(0.11, T - ds)))) if a else 1.0
    if pre and a and q < 1:                                       # back out round his own shoulder, never through his body
        M_ = W_([3.0, 0.9, -0.8]); P_ = F0 * (1 - q) ** 2 + M_ * 2 * q * (1 - q) + C * q * q
    else:
        P_ = F0 * (1 - q) + C * q
    if zk and t > zk["h"] - ds:
        v = clip((t - zk["h"] + ds) / ds) ** 1.5; F1 = fist_at(H, z[0]); M_ = W_(ct) if ct else (P_ + F1) / 2; P_ = P_ * (1 - v) ** 2 + M_ * 2 * v * (1 - v) + F1 * v * v
    return limb(c, p, pos, yaw, s, P_)


def noob_after(t):
    b = S(t * 2.2); p = dict(lean=0.03 + 0.01 * b, tilt=0.0, twist=0.0, headPitch=0.04, headYaw=0.0, headRoll=0.0, lArmR=0.10, rArmR=0.10)
    if t < TP - 0.10:                                             # not in the picture while the other bully backs off and runs
        return p, FAR, 0.0
    if t >= T_AU:
        return noob_aura(t)
    grab = smooth((t - TP + 0.10) / 0.09) * (1 - smooth((t - FACE + 0.02) / 0.14)); mv = clip((T_P - 0.16 - t) / -0.16); pos = V(NO[0], 0, bz(t) - 2.75) + (go(t) if t >= T_P else 0)
    p["twist"] = 0.45 * grab; p["lean"] += 0.16 * grab
    p["headRoll"] = 0.34 * EASES["back"](clip((t - TILT) / 0.34)) * (1 - 0.65 * mv); p["headPitch"] += 0.10 * smooth((t - T_DK) / 1.2); p["headYaw"] = 0.30 * (1 - mv) * (t > FACE - 0.1) * smooth((t - FACE) / 0.3)
    if t > T_P - 0.4:                                             # shoulders swing with every punch
        tw = track((T_P - 0.36, 0.0), (T_P - 0.12, -0.30), *[(q["h"], (0.52 if q["heavy"] else 0.42) * (1 if q["s"] == "r" else -1), "io") for q in JABS], (T_AU + 0.3, 0.3)); p["twist"] = tw(t); p["headYaw"] -= 0.8 * p["twist"]; p["lean"] = 0.03 + 0.30 * mv; p["headRoll"] += 0.05 * S(t * 12.4)
    feet, up = n_walk(t) if t >= T_P else (spots(N, pos, NYAW, 0.62), (0, 0)); pos = stand(N, p, pos, NYAW, feet, lift=up)
    if grab > 0:
        N.reach(p, pos, NYAW, "r", B.point(*bully_b_after(t), "root", [0.18, 0.92, -0.75]), grab, slack=0.75)
    if mv > 0:
        for s, sg in (("l", 1), ("r", -1)):
            q = dict(p); punch(N, q, pos, NYAW, s, t, JABS); w = smooth(mv); d0, d1 = N.point(p, pos, NYAW, s + "sh", [0, -1.65, 0]), N.point(q, pos, NYAW, s + "sh", [0, -1.65, 0]); m = limb(N, p, pos, NYAW, s, d0 * (1 - w) + d1 * w)
    return p, pos, NYAW


# ---- his left hand (the way of v4, the user's pick), all in one smooth move without a stop: from under the chin over the side of his face and onto his head, where it stays. From the neck
H_WAY = V([1.15, -0.55, 1.72], [0.92, 0.45, 1.85], [0.70, 1.36, 1.35], [0.70, 1.38, 0.12]); H_LEN = 1.70


def h_go(x):
    q = clip(x / H_LEN); return q * q * q * (q * (6 * q - 15) + 10)


def a_hand(x):
    q = h_go(x); return H_WAY[0] * (1 - q) ** 3 + H_WAY[1] * 3 * q * (1 - q) ** 2 + H_WAY[2] * 3 * q * q * (1 - q) + H_WAY[3] * q ** 3


def _head():
    """The real head of the rig as a set of planes (from the neck), and points all over an arm's lower part."""
    raw = open(os.path.join(ROOT, "assets", "RobloxRig.glb"), "rb").read(); n = int.from_bytes(raw[12:16], "little"); js = json.loads(raw[20:20 + n]); bn = raw[28 + n:]; a = js["accessors"][js["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]; w = js["bufferViews"][a["bufferView"]]
    P = np.frombuffer(bn, "<f4", a["count"] * 3, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(float); P = P[(P[:, 1] > 4.1) & (abs(P[:, 0]) < 0.61)] - [0, 4, 0]
    k = np.arange(160) + 0.5; ph, th = np.arccos(1 - 2 * k / 160), PI * (1 + 5 ** 0.5) * k; D = np.r_[np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], np.eye(3), -np.eye(3)]; e = np.linspace(-0.5, 0.5, 5)
    arm = [[u, y, v] for y in np.linspace(-1.65, 0.0, 10) for q in e for u, v in ((q, 0.5), (q, -0.5), (0.5, q), (-0.5, q))] + [[u, -1.65, v] for u in e for v in e]
    return D, (P @ D.T).max(0), np.array(arm, float)


HEAD_D, HEAD_H, ARM_P = _head(); HAND_P = ARM_P[ARM_P[:, 1] < -1.25]                 # the hand: the yellow end of the arm


def head_gap(p, pos, yaw, s="l", Q=None):
    """Distance (studs, < 0 = inside) from an arm to his own head; also where on the head and where on the arm."""
    A, o = N.joint(p, pos, yaw, "neck"); M, m = N.joint(p, pos, yaw, s + "sh"); Q = ARM_P if Q is None else Q; L = (m + Q @ M.T * N.s - o) @ A / N.s; d = (L @ HEAD_D.T - HEAD_H).max(1); k = d.argmin(); return d[k], L[k], Q[k]


def touch(p, pos, yaw, x):
    """How far the arm has to be shifted for the left hand to rest on his head (nothing before it gets there) and to stay clear of his chest and scarf."""
    limb(N, p, pos, yaw, "l", N.point(p, pos, yaw, "neck", a_hand(x)), slack=0.6); w = smooth((h_go(x) - 0.22) / 0.33); o = V(*(p["lArm" + k] for k in "XYZ")); T, to = N.torso(p, pos, yaw); A, _ = N.joint(p, pos, yaw, "neck"); d = a_hand(x) - [0, 0.6, 0]; d = T.T @ A @ (d / np.linalg.norm(d)); lo, hi = -0.9, 0.9
    for _ in range(12):
        k = (lo + hi) / 2; p["lArmX"], p["lArmY"], p["lArmZ"] = (float(v) for v in o + d * k)
        lo, hi = (k, hi) if head_gap(p, pos, yaw, Q=HAND_P)[0] < -0.18 else (lo, k)      # pressed in a little (the user: better inside a bit than a gap)
    return d * k * w


@functools.lru_cache(None)
def _shift():
    """Those shifts for the whole scene, smoothed over time: the corners of the head must not make the hand jerk."""
    n = int((DUR + 0.2 - T_AU) * 60) + 1; Q = np.array([touch(*_body(T_AU + i / 60), i / 60) for i in range(n)]); g = np.exp(-0.5 * (np.arange(-27, 28) / 9.0) ** 2); g = g / g.sum(); P = np.pad(Q, ((27, 27), (0, 0)), mode="edge"); return np.array([np.convolve(P[:, j], g, "valid") for j in range(3)]).T


def left_hand(p, pos, yaw, x):
    limb(N, p, pos, yaw, "l", N.point(p, pos, yaw, "neck", a_hand(x)), slack=0.6); Q = _shift(); i = np.arange(len(Q)) / 60
    for j, k in enumerate("XYZ"):
        p["lArm" + k] += float(np.interp(x, i, Q[:, j]))


a_pitch, a_roll = track((0, 0.08), (0.27, 0.12), (0.45, 0.02), (0.70, -0.16), (1.0, -0.30)), track((0, 0.0), (0.27, -0.03), (0.60, -0.08), (1.0, -0.20))


def _body(t):
    """Facing the camera, eyes shut, left hand going up his face and onto his head, while the right fist keeps hitting the other one without a look."""
    u = min(1.0, (t - T_AU) / 2.8); q_ = S(t * 1.7) * smooth((t - T_AU - 2.2) / 0.8)
    p = dict(lean=-0.03 - 0.04 * u, tilt=-0.02 - 0.02 * u, twist=-0.34 + 0.015 * S(t * 2.1), headPitch=float(a_pitch(u)) + 0.035 * q_, headYaw=0.30, headRoll=float(a_roll(u)) + 0.03 * S(t * 1.1) * smooth((t - T_AU - 2.2) / 0.8), lLegR=0.05, rLegR=0.05); pos = AN      # his body stays calm: only the arm works
    pos = stand(N, p, pos, 0.0, spots(N, pos, 0.0, 0.6)); return p, pos, 0.0


@functools.lru_cache(None)
def _aura(t):
    p, pos, yaw = _body(t); punch(N, p, pos, yaw, "r", t, AURA); left_hand(p, pos, yaw, t - T_AU); return p, pos, yaw


def noob_aura(t):
    p, pos, yaw = _aura(round(float(t), 6)); return dict(p), pos.copy(), yaw


# ============================================================ bully A (slaps, gets slammed; beside the noob and a little in front, screen left)
A0, AY = V(-2.72, 0, 0.95), 1.80
AF = ry(AY) @ V(0, 0, 1); _l, _r = spots(A, A0, AY)
a_feet = Steps(_l - AF * 0.12, _r + AF * 0.05, [("r", 1.72, SLAP - 0.02, _r + AF * 0.62)])                       # one step into the slap; after that the feet do not move, however hard he laughs
a_pos = track((0, A0), (1.5, A0), (1.84, A0 - AF * 0.12), (SLAP, A0 + AF * 0.34, "in"), (2.25, A0 + AF * 0.38, "out"), (2.7, A0 + AF * 0.22), (6.02, A0 + AF * 0.22), (RIP + 0.14, A0 + AF * 0.34, "out"), (6.60, A0 + AF * 0.24), (GRAB, A0 + AF * 0.26))
a_twist = track((0, 0), (1.45, 0), (1.84, -0.62), (SLAP, 0.72, "in"), (2.20, 0.95, "out"), (2.75, 0.05), (6.02, 0.0), (RIP + 0.12, -0.30, "out"), (6.6, 0.0))
a_lean = track((0, 0.08), (1.4, 0.05), (1.86, -0.08), (SLAP, 0.14, "in"), (2.2, 0.18, "out"), (2.7, 0.04), (6.02, 0.02), (RIP + 0.14, 0.06, "out"), (6.60, -0.06), (GRAB, -0.04))      # he stands straight until the hand is on his head
a_hp = track((0, 0.16), (5.3, 0.14), (5.8, 0.10), (6.2, 0.16), (6.8, 0.0), (GRAB, -0.08), (7.25, 0.05), (WIND, 0.0))
a_hy = track((0, -0.18), (1.4, -0.10), (1.86, 0.55), (SLAP, -0.45, "in"), (2.2, -0.75, "out"), (2.7, -0.20), (5.1, -0.10), (6.02, -0.05), (6.3, -0.10), (GRAB, -0.45))
GR = track((GRAB, [0.10, 1.10, 0.30]), (7.40, [0, 1.20, -0.10]), (WIND, [0, 1.18, -0.20]), (HIT, [0, 0.82, -0.72], "in"))      # where the noob's hand sits on his head (from his neck)
a_free = track((0, [-0.30, -1, 0.35]), (1.42, [-0.5, -0.9, 0.3]), (1.62, [-1.0, -0.15, 0.10]), (1.86, [-1.0, 0.30, -0.45]), (SLAP - 0.05, [-0.85, 0.05, 0.62], "in"), (SLAP, [-0.25, -0.15, 1.0], "lin"), (2.16, [0.65, -0.20, 0.72], "out"), (2.45, [0.30, -0.60, 0.62]), (2.85, [-0.30, -1, 0.45]), (6.0, [-0.35, -1, 0.35]), (6.30, [-0.45, -0.80, -0.30], "out"), (6.75, [-0.35, -1, 0.05]), (GRAB, [-0.40, -0.90, -0.20]))      # hangs at his side: nothing between the lens and the noob


def head_h(ts, h0):
    """The path of A's head once the noob has it: dragged down, struggling, hauled up a little, then into the floor in 0.14 s."""
    low, up, f = V(-2.08, 3.45, 1.10), V(-2.08, 3.85, 1.10), SPOT + [0, 0.60 * A.s, 0]
    if ts < WIND:
        w, v = smooth((ts - GRAB - 0.03) / 0.36), smooth((ts - 7.52) / 0.34); fight = clip((ts - GRAB) / 0.3) * clip((WIND - 0.10 - ts) / 0.1); return (h0 * (1 - w) + low * w) * (1 - v) + up * v + V(0.07 * S(ts * 23), 0.08 * S(ts * 19), 0.05 * S(ts * 29)) * fight
    if ts < HIT:
        w = ((ts - WIND) / (HIT - WIND)) ** 1.5; return up + (f - up) * w
    return f


def bully_a(ts, n, t=None, st={}):
    t = ts if t is None else t; np_, npos, nyaw = n; laugh = clip((ts - 2.25) / 0.15) * (1.0 if ts < 5.0 else max(0, 1 - (ts - 5.0) / 0.3)) + 0.35 * (ts < 1.5); yaw = AY
    if t >= T_J:                                                  # flat on his face
        p = {"lean": PI / 2, "headPitch": 0.0, "headYaw": 0.12, "twist": 0.0, "tilt": 0.0, "lLegR": 0.16, "rLegR": 0.22}; R6.aim(p, "l", [0.80, 0.55, 0.0]); R6.aim(p, "r", [-0.95, -0.25, 0.0]); H = SPOT + [0, 0.56, 0]; pos = H - A.point(p, [0, 0, 0], yaw, "neck", hc); p["rootY"] = pos[1] / A.s; return p, pos * [1, 0, 1], yaw
    p = {"lean": a_lean(ts) + 0.055 * S(ts * 17) * laugh, "headPitch": a_hp(ts) + 0.08 * S(ts * 17 + 1) * laugh - 0.10 * laugh, "headYaw": a_hy(ts) + 0.05 * S(ts * 2.1), "headRoll": 0.10 * S(ts * 1.7) * laugh, "tilt": 0.03 * S(ts * 2.6), "twist": a_twist(ts)}
    R6.aim(p, "r", a_free(ts) + V(0, 0.10, 0.06) * S(ts * 17) * laugh); wrist = N.point(np_, npos, nyaw, "rsh", [-0.50, -1.28, 0.0])
    if ts < GRAB:
        pos = a_pos(ts); feet, up = a_feet(ts); pos = stand(A, p, pos, yaw, feet, lift=up)
        if abs(ts - SLAP) < 0.13:                                 # the palm lands on the cheek
            q = 1 - abs(ts - SLAP - 0.005) / 0.125; q = max(0, q) ** 0.8; m = A.reach(p, pos, yaw, "r", N.point(np_, npos, nyaw, "neck", [-0.66, 0.62, 0.34]), q, slack=0.55)
            if abs(ts - SLAP) < 0.02:
                st["slap"] = m
        if ts < RIP:
            m = A.reach(p, pos, yaw, "l", wrist, slack=0.60); st["miss"] = max(st.get("miss", 0), m); st.setdefault("log", {})[round(ts, 2)] = round(float(m), 2); st["dir"] = R6.armdir(p, "l"); st["off"] = [p["lArm" + k] for k in "XYZ"]
        else:                                                     # the hand flies open
            x = ts - RIP; d = V(0.35, 0.75 - 0.4 * x, 0.75) if x > 0.12 else st["dir"] * (1 - x / 0.12) + V(0.35, 0.75, 0.75) * (x / 0.12); R6.aim(p, "l", d + 0.25 * V(S(x * 19), S(x * 23 + 1), 0)); k = max(0, 1 - x / 0.12)
            for i, ax in enumerate("XYZ"):
                p["lArm" + ax] = st["off"][i] * k
        if ts >= GRAB - 0.02:
            st["h0"] = A.point(p, pos, yaw, "neck", hc); st["p0"] = dict(p)
        return p, pos, yaw
    x = ts - GRAB; dn = clip((ts - WIND) / (HIT - WIND)); sl = max(0, ts - HIT); H = head_h(ts, st["h0"]); q = st["p0"]; k = 1 - smooth(x / 0.2)
    bend = math.acos(max(-1, min(1, (H[1] - 2.0) / (2.6 * A.s)))); bend0 = st.setdefault("bend0", None)
    if ts < WIND:
        p["lean"] = q["lean"] * k + bend * (1 - k); st["bend0"] = p["lean"]
    else:
        p["lean"] = track((WIND, bend0 or 0.8), (HIT, 2.02, "in"), (HIT + 0.24, 2.92, "out"))(ts); p["headPitch"] = track((WIND, 0.0), (HIT, PI / 2 - 2.02, "in"), (HIT + 0.24, PI / 2 - 2.92 + 0.10, "out"))(ts)
    p.update(tilt=0.07 * S(ts * 11) * (1 - dn), twist=0.10 * dn + 0.5 * sl, headYaw=(-0.45 - 0.15 * smooth(x / 0.3)) * (1 - dn), headRoll=0.0, rootY=0.0)
    pos = H - A.point(p, [0, 0, 0], yaw, "neck", hc)
    lag = track((WIND, 0.0), (WIND + 0.06, 0.5), (HIT, 0.30), (HIT + 0.24, -0.42, "out"))(ts); free = {"lLegP": lag, "rLegP": lag * 0.55 + 0.18 * dn - 1.1 * sl, "lLegR": 0.10 + 0.10 * dn, "rLegR": 0.10 + 0.22 * dn}
    if dn < 1:                                                    # feet scrabble on the floor under him until he is whipped down
        T, o = A.torso(p, pos, yaw)
        for s, sx, ph in (("l", 0.5, 0), ("r", -0.5, PI)):
            h = o + T @ V(sx, -1, 0) * A.s; plant(A, p, pos, yaw, s, (lambda q0, m: q0 * (1 - m) + (V(h[0], 0, h[2]) + AF * (0.30 * S(ts * 17 + ph) - 0.10) + [0, 0.12 * max(0, S(ts * 17 + ph + PI / 2)), 0]) * m)(a_feet(GRAB)[0][0 if s == "l" else 1], smooth((x - 0.10) / 0.25)), yaw)
    for s in "lr":
        for a in "PRTXYZ":
            key = s + "Leg" + a; p[key] = p.get(key, 0.0) * (1 - dn) + free.get(key, 0.0) * dn
    fore = N.point(np_, npos, nyaw, "rsh", [0, -0.75, 0.3]); T = A.torso(p, pos, yaw)[0]                       # one hand claws at the arm that holds him, the other thrashes, then both fly
    for s, sd in (("l", 1), ("r", -1)):
        fl = T.T @ (ry(yaw) @ (V(0.85 + 1.2 * sl, 0.75 - 2.2 * sl, -0.35 + 0.5 * sl) if s == "l" else V(0.30, 1.6 - 1.0 * sl, -0.30 - 0.5 * sl))); R6.aim(p, s, fl); free_ = R6.armdir(p, s); c = min(1, x / 0.22) * (1 - min(1, dn / 0.35))
        base = R6.armdir(q, s); p0 = dict(p); A.reach(p0, pos, yaw, s, fore + V(0, 0.25 * sd, 0), slack=0.3); d = R6.armdir(p0, s); w0 = max(0, 1 - x / 0.22)
        if s == "r":                                              # the arm on the camera's side thrashes behind him, so his face stays visible
            d = T.T @ V(-0.95, -0.45 + 0.30 * S(ts * 19), 0.12 + 0.10 * S(ts * 13)); c = 0
        m = (base * w0 + d * (1 - w0)) * (1 - min(1, dn / 0.4)) + free_ * min(1, dn / 0.4); R6.aim(p, s, m + 0.05 * V(S(ts * 27), S(ts * 31 + sd), 0) * (1 - dn))
        for ax in "XYZ":
            p[s + "Arm" + ax] = p0[s + "Arm" + ax] * c
    p["rootY"] = pos[1] / A.s; return p, pos * [1, 0, 1], yaw


# ============================================================ bully B (holds the other arm, laughs, lets go; later backs off, runs, and meets the noob in the hallway)
B0, BY = V(2.72, 0, 0.95), -1.80
BF = ry(BY) @ V(0, 0, 1); _bl, _br = spots(B, B0, BY); B1 = V(3.05, 0, 0.55)
b_feet0 = Steps(_bl + BF * 0.10, _br - BF * 0.10, [("r", 6.24, 6.42, B1 + (_br - B0)), ("l", 6.36, 6.56, B1 + (_bl - B0))])
b_pos = track((0, B0), (6.2, B0), (6.5, B1, "out"))
b_lean = track((0, 0.10), (SLAP, 0.06), (2.4, -0.06), (3.0, 0.08), (5.4, 0.02), (6.15, 0.05), (6.45, -0.18, "out"), (7.3, -0.10), (HIT, -0.08), (HIT + 0.06, -0.24, "out"))
b_l = track((0, [0.10, -0.55, 0.9]), (1.5, [0.25, -0.75, 0.7]), (2.15, [0.40, -0.80, 0.50]), (2.5, [0.40, -0.95, 0.35]), (4.0, [0.35, -0.9, 0.5]), (6.15, [0.35, -0.9, 0.5]), (6.42, [0.65, 0.25, 0.85], "out"), (7.2, [0.45, -0.15, 0.95]), (HIT, [0.45, -0.05, 0.95]), (HIT + 0.08, [0.70, 0.60, 0.70], "out"))
b_r = track((6.18, [0.0, 0.2, 0.9]), (6.42, [-0.65, 0.30, 0.80], "out"), (7.2, [-0.40, -0.10, 0.95]), (HIT, [-0.40, 0.0, 0.95]), (HIT + 0.08, [-0.75, 0.55, 0.70], "out"))
# backing off: four steps backwards, eyes on them
back = [V(2.55, 0, 0.30), V(2.20, 0, -0.75), V(1.75, 0, -1.90), V(1.45, 0, -2.75)]; BK = -0.52
_k = lambda p: spots(B, p, BK, 0.55)
b_feet1 = Steps(_k(V(2.75, 0, 0.85))[0], _k(V(2.75, 0, 0.85))[1], [("r", 10.20, 10.46, _k(back[0])[1] + V(-0.10, 0, -0.45)), ("l", 10.46, 10.72, _k(back[1])[0] + V(-0.10, 0, -0.40)), ("r", 10.72, 10.98, _k(back[2])[1] + V(-0.05, 0, -0.35)), ("l", 10.98, 11.22, _k(back[3])[0])])
b_back = track((10.09, V(2.75, 0, 0.85)), (10.24, V(2.72, 0, 0.75)), (10.46, back[0], "lin"), (10.72, back[1], "lin"), (10.98, back[2], "lin"), (11.24, back[3], "out"), (TURN, back[3]))
b_run = track((TURN, back[3]), (TURN + 0.12, V(1.38, 0, -3.05), "in"), (11.90, V(0.15, 0, -7.20), "lin"), (SHOVE, V(0.0, 0, -9.35), "lin"), (12.24, V(0.0, 0, -10.6), "lin"), (12.50, V(-1.2, 0, -13.6), "lin"))
b_ryaw = track((TURN - 0.02, BK), (TURN + 0.20, -PI + 0.22, "io"), (12.2, -PI + 0.02), (12.5, -PI + 0.55))
bx = track((T_L, HX - 4.2), (13.10, HX, "out"))
h_yaw = track((T_L, 0.0), (FACE + 0.08, 0.0), (FACE + 0.14, -0.10), (FACE + 0.44, BYAW, "back"))


def runner(p, dist, k=1.0):
    ph = dist * PI / 3.3; s = S(ph); p.update(lLegP=0.95 * s * k + p["lean"] * 0.8, rLegP=-0.95 * s * k + p["lean"] * 0.8, lLegR=0.04, rLegR=0.04, twist=p.get("twist", 0) - 0.16 * s * k); return s


def bully_b(ts, n, t=None, st={}):
    t = ts if t is None else t; np_, npos, nyaw = n; laugh = clip((ts - 2.2) / 0.15) * (1.0 if ts < 4.0 else max(0.0, 1 - (ts - 4.0) / 0.4)) + 0.4 * (ts < 1.9); fear = clip((ts - 6.2) / 0.3)
    if t >= T_J:
        return bully_b_after(t)
    pos, yaw = b_pos(ts), BY
    p = {"lean": b_lean(ts) + 0.06 * S(ts * 15.5) * laugh, "headPitch": 0.10 + 0.09 * S(ts * 15.5 + 1) * laugh - 0.14 * laugh - 0.05 * fear, "headYaw": 0.20 + 0.05 * S(ts * 1.9) - 0.10 * fear, "headRoll": -0.10 * laugh + 0.02 * S(ts * 37) * fear, "tilt": 0.03 * S(ts * 2.2 + 1), "twist": 0.0}
    feet, up = b_feet0(ts); pos = stand(B, p, pos, yaw, feet, lift=up)
    R6.aim(p, "l", b_l(ts) + V(0, 0.12 * S(ts * 15.5) * laugh + 0.03 * S(ts * 33) * fear, 0)); R6.aim(p, "r", b_r(ts)); wrist = N.point(np_, npos, nyaw, "lsh", [0.50, -1.28, 0.0]); w = clip(1 - (ts - 6.20) / 0.10)
    if w > 0:
        m = B.reach(p, pos, yaw, "r", wrist, w, slack=0.60); st["miss"] = max(st.get("miss", 0), m * (w == 1)); st.setdefault("log", {})[round(ts, 2)] = round(float(m), 2)
    return p, pos, yaw


def bully_b_after(t):
    if t >= FACE - 0.05:
        return bully_b_end(t)
    sh = S(t * 34); p = {"lean": -0.10, "headPitch": 0.02 + 0.012 * sh, "headYaw": 0.0, "headRoll": 0.02 * S(t * 41), "tilt": 0.03 * S(t * 5.8), "twist": 0.0}
    if t < TURN:                                                  # eyes on them, hands up, one step back after another
        pos = b_back(t); d = V(-0.6, 0, 0.6) - pos; yaw = BK; p["headYaw"] = math.atan2(d[0], d[2]) - yaw; feet, up = b_feet1(t); p["lean"] = -0.10 - 0.05 * S(t * 11); pos = stand(B, p, pos, yaw, feet, lift=up); w = 0.10 * S(t * 12)
        R6.aim(p, "l", [0.35, 0.05 + w + 0.03 * sh, 0.95]); R6.aim(p, "r", [-0.35, 0.15 - w - 0.03 * sh, 0.95]); return p, pos, yaw
    if t < T_L:                                                   # turns and bolts through the door, through everybody
        pos, yaw = b_run(t), float(b_ryaw(t)); u = clip((t - TURN) / 0.25); p["lean"] = -0.10 + 0.50 * u; p["headPitch"] = -0.28 * u; s = runner(p, 12.0 * max(0, t - TURN - 0.04), u)
        g = smooth((t - 11.76) / 0.12) * (1 - 0.5 * smooth((t - 12.26) / 0.2)); o = EASES["back"](clip((t - SHOVE - 0.045) / 0.15))
        for a, sg in (("l", 1), ("r", -1)):                       # arms pump, then shoot forward and sweep the crowd aside
            R6.aim(p, a, V(sg * 0.15, -0.75, -0.75 * s * sg) * (1 - g) + V(sg * (0.05 + 1.05 * o), 0.20, 1.0 - 0.35 * o) * g)
    else:                                                         # the hallway
        z = float(bz(t)); pos, yaw = V(bx(t), 0, z), math.atan2(bx(t + 0.01) - bx(t), 0.01 * RUN_V) * (t < 13.3); k = 1 - clip((t - TP) / 0.09); look = smooth((t - 12.92) / 0.14) * (1 - smooth((t - 13.36) / 0.14)); yk = kick_(t - TP, 0.09, 0.16)
        p["lean"] = 0.36 * k - 0.46 * yk; p["headPitch"] = -0.26 * k + 0.50 * kick_(t - TP, 0.05, 0.07) - 0.12 * (1 - k); p["headYaw"] = 1.45 * look + 0.55 * smooth((t - TP - 0.12) / 0.14); p["twist"] = 0.42 * look; s = runner(p, z + 20, k * 1.02)      # caught by the collar: the head snaps back, the legs run on
        p["lLegP"] += 0.75 * yk; p["rLegP"] += 0.45 * yk
        for a, sg in (("l", 1), ("r", -1)):
            R6.aim(p, a, V(sg * 0.18, -0.72, -0.78 * s * sg) * k + (1 - k) * ((V(0.05, -0.40, 0.95) if a == "l" else V(-0.35, 0.45, 0.95)) * min(1, 1.6 * yk) + V(sg * 0.30, -0.9, 0.35) * (1 - min(1, 1.6 * yk))))
    p["rootY"] = 0.0; hop = 0.0; p["rootY"] = -lowest(B, p, pos, yaw) / B.s + hop; return p, pos, yaw


def bully_b_end(t):
    if t >= T_AU:                                                 # the last scene: a punch bag, arms and head thrown about by every hit
        p = {"lean": -0.16, "headPitch": -0.14, "headYaw": 0.0, "headRoll": 0.0, "tilt": 0.03, "twist": 0.0, "lLegR": 0.05, "rLegR": 0.05}; al, ar = V(0.95, 0.25, 0.10), V(-0.85, -0.20, 0.30); off = V(0, 0, 0)
        for k, q in enumerate(AURA):
            x = t - q["h"]
            if 0 < x < 1.2:
                m = (1.0 if q["heavy"] else 0.6); w, z, kd = m * kick_(x, 0.03, 0.09), RV[k + 60], q["kind"]
                p["headYaw"] += w * {"over": 0.35, "side": 0.75, "upper": -0.20}[kd]; p["headPitch"] += w * {"over": 0.30, "side": -0.15, "upper": -0.60}[kd]; p["headRoll"] += w * 0.35 * z[2]; p["lean"] -= 0.12 * w; p["twist"] += w * 0.22 * z[0]
                w = m * kick_(x, 0.05, 0.20); al = al + 0.8 * w * z * [1, 1, 0.7]; ar = ar + 0.8 * w * RV[k + 200] * [1, 1, 0.7]
        g = smooth((t - T_AU - 0.9) / 1.0); u = clip((t - T_FALL) / (DUR - T_FALL)) ; f = 0.62 * u ** 1.7; bk = ry(ABYAW) @ V(0, 0, -1); w = S((t - T_AU) * 5.2)          # legs go soft, he sways, then he tips over backwards: at the last frame he is past saving
        p["tilt"] += 0.10 * g * w * (1 - u) + TIP * u ** 1.3; p["headRoll"] += 0.45 * TIP * u; p["lean"] -= 0.06 * g + f; p["headPitch"] += 0.75 * f; ph = (t - T_FALL) * 11.0
        v = smooth(u / 0.45); al = al * (1 - v) + v * V(0.62 + 0.22 * S(ph), 1.0, 0.45 * math.cos(ph)); ar = ar * (1 - v) + v * V(-0.62 - 0.22 * S(ph + 2.2), 1.0, 0.45 * math.cos(ph + 2.2))      # arms thrown up, grabbing at the air
        fl, fr = spots(B, AB - bk * 1.15 * u, ABYAW, 0.6); hips = AB - bk * 0.35 * u + V(0.12 * g * w * (1 - u) + SIDE * u ** 1.3, 0, 0)
        pos = stand(B, p, hips, ABYAW, (fl, fr - bk * 0.35 * u ** 2)); p["rootY"] += 0.95 * u ** 1.6; turn(p, "l", al); turn(p, "r", ar); return p, pos, ABYAW      # his feet leave the floor
    yaw = float(h_yaw(t)); a0 = V(HX, 0, float(bz(t))); fz = smooth((t - FACE - 0.42) / 0.12); tr = 0.02 * S(t * 47) * fz
    p = {"lean": -0.12 * fz, "headPitch": -0.12 * (1 - fz) - 0.03 * fz, "headYaw": 0.55 * (1 - smooth((t - FACE - 0.15) / 0.25)) + tr, "headRoll": 0.02 * S(t * 41) * fz, "tilt": 0.02 * S(t * 3), "twist": 0.0}
    al, ar = V(0.30, -0.9, 0.35) * (1 - fz) + V(0.32, -0.72 + 2 * tr, 0.45) * fz, V(-0.30, -0.9, 0.35) * (1 - fz) + V(-0.32, -0.72 - 2 * tr, 0.45) * fz; off = V(0, 0, 0); g = smooth((t - T_P) / 0.25)
    al = al * (1 - g) + g * V(0.55, -0.75 + 0.25 * S(t * 12.5), 0.45 * S(t * 9.1 + 1) - 0.70); ar = ar * (1 - g) + g * V(-0.65, 0.10 + 0.60 * S(t * 11.3 + 2), 0.45 * S(t * 10.3) + 0.15)      # the arm on the camera's side thrashes behind him, so his face stays in view
    for k, q in enumerate(JABS):                                  # hit from the noob's right = his own left: the head goes the other way
        x = t - q["h"]
        if 0 < x < 1.2:
            m = 1.0 if q["heavy"] else 0.55; w, sg, kd = m * kick_(x, 0.03, 0.09), -1 if q["s"] == "r" else 1, q["kind"]; p["headYaw"] += sg * w * {"jab": 0.30, "hook": 0.85, "upper": 0.10, "over": 0.35}[kd]; p["headPitch"] += w * {"jab": -0.30, "hook": -0.10, "upper": -0.62, "over": 0.34}[kd]
            p["headRoll"] -= 0.20 * sg * w; p["lean"] -= 0.10 * w; p["twist"] += 0.22 * sg * w; off = off - _d * 0.07 * w; w = m * kick_(x, 0.05, 0.18); al = al + 0.2 * w * RV[k]; ar = ar + 0.6 * w * RV[k + 100]
    if t >= T_P:
        feet, up = b_walk(t); a0 = HB2 + go(t)
    else:
        feet, up = spots(B, a0, yaw, 0.60), (0, 0)
    pos = stand(B, p, a0 + off, yaw, feet, lift=up); turn(p, "l", al); turn(p, "r", ar); return p, pos, yaw


# ============================================================ three students at the door, each in a pose of their own; the bully goes right through them
SC = {"p1": 0.86, "p2": 0.90, "p3": 1.06}
hit = lambda t, t0, d=0.22: EASES["out"](clip((t - t0) / d))


def peeker(k, ts, t):
    c = R6(SC[k]); S1, S2, S3 = S(ts * 1.9), S(ts * 2.7 + 1), S(ts * 1.3 + 2); jump = 0.0 if t < SLAP else sum(a * math.exp(-max(0, ts - t0) / 0.5) * clip((ts - t0) / 0.05) for t0, a in ((SLAP + 0.05, 1.0), (RIP + 0.1, 0.8), (HIT + 0.01, 1.3)))
    see = smooth((t - 11.62) / 0.16) if t >= T_J else 0.0         # he comes straight at them
    if k == "p1":                                                 # crouched low at the left jamb, both hands on it, head round the corner
        h = hit(t, SHOVE + 0.02, 0.30); p = {**kneel_legs(1.45), "lean": 0.16 - 0.10 * jump * 0.5, "twist": 0.0, "tilt": -0.42 * (1 + 0.06 * S1 - 0.25 * jump * 0.4) + 0.25 * see + 1.0 * h, "headPitch": -0.10 + 0.05 * S2 - 0.25 * see, "headYaw": 0.05 * S3, "headRoll": 0.24 + 0.05 * S2}; pos, yaw = V(-1.62 - 1.9 * h, 0, -10.55 - 1.9 * h), 0.22 + 0.9 * h
        if h < 0.05:
            c.reach(p, pos, yaw, "r", [-1.92, 2.45, -10.14], slack=0.5); c.reach(p, pos, yaw, "l", [-1.92, 1.35, -10.14], slack=0.5)
        else:
            R6.aim(p, "l", [0.7, 0.6, 0.5]); R6.aim(p, "r", [-0.4, 0.5, -0.5])
    elif k == "p2":                                               # girl on the right, leaning in, both hands clapped over her mouth
        h = hit(t, SHOVE + 0.03, 0.26); p = {"lean": 0.10 - 0.12 * jump * 0.5 - 0.2 * see, "twist": 0.6 * h, "tilt": 0.30 * (1 + 0.08 * S2) * (1 - h) - 0.55 * h, "headPitch": 0.02 + 0.03 * S1 - 0.05 * jump, "headYaw": -0.05 + 0.05 * S3, "headRoll": -0.20 + 0.04 * S1, "lLegR": 0.0, "rLegR": 0.0}; pos, yaw = V(1.62 + 1.7 * h, 0, -10.75 - 1.7 * h), -0.16 - 1.1 * h
        for s, sg in (("l", 1), ("r", -1)):
            c.reach(p, pos, yaw, s, c.point(p, pos, yaw, "neck", [sg * 0.20, 0.30 + 0.02 * S(ts * 9 + sg), 0.86]), slack=0.55); d = R6.armdir(p, s); R6.aim(p, s, d * (1 - h) + V(sg * 0.9, 0.7, 0.5) * h)
            for a in "XYZ":
                p[s + "Arm" + a] *= 1 - h
    else:                                                         # tall one behind them, on his toes, filming it over their heads
        h = hit(t, SHOVE + 0.03, 0.34); p = {"lean": 0.12 - 0.10 * jump * 0.5 - 0.25 * see - 1.05 * h, "twist": -0.5 * h, "tilt": -0.10 + 0.05 * S1 + 0.25 * h, "headPitch": -0.02 + 0.03 * S2, "headYaw": 0.08 + 0.04 * S3, "headRoll": 0.10 + 0.04 * S1, "lLegR": 0.06, "rLegR": 0.06, "lLegP": 0.9 * h, "rLegP": 0.5 * h}; pos, yaw = V(-0.30 - 1.5 * h, 0, -12.05 - 1.2 * h), 0.05 - 0.5 * h
        R6.aim(p, "r", V(0.12, 0.42 + 0.03 * S2, 0.9) * (1 - h) + V(-0.7, 0.9, 0.2) * h); p["rArmX"] = 0.55 * (1 - h); R6.aim(p, "l", V(0.35, -0.8, 0.45) * (1 - h) + V(0.9, 0.6, 0.3) * h)
    p["rootY"] = p.get("rootY", 0.0); q = -lowest(c, p, pos, yaw); T, o = c.torso(p, pos, yaw); low = min((o + T @ V(x, y, z) * c.s)[1] for x in (-1, 1) for y in (-1, 1) for z in (-0.5, 0.5)); p["rootY"] += max(q, -low) / c.s
    return p, pos, yaw


# ============================================================ bake: 60 poses a second for everyone
KEYS = ["rootY", "lean", "twist", "tilt", "headPitch", "headYaw", "headRoll"] + [s + m + a for m in ("Arm", "Leg") for s in "lr" for a in "PRXYZ"] + ["lLegT", "rLegT"]
tl = {k: [] for k in ("noob", "bullyA", "bullyB", *SC)}; miss, info = 0, {}
for i in range(int(DUR * FPS) + 2):
    t = i / FPS; ts = scene(t); n = noob(ts, t); a = bully_a(ts, n, t)
    if GRAB - 0.10 <= t < T_J:                                    # his hand goes to the bully's head and stays there
        w = clip((ts - (GRAB - 0.10)) / 0.10); m = N.reach(n[0], n[1], n[2], "r", A.point(*a, "neck", GR(ts)), w * w, slack=0.55)
        if w == 1:
            miss = max(miss, m); info[round(t, 2)] = round(m, 2)
        if GRAB <= ts < HIT:                                      # and the head goes where the hand goes
            g = N.point(*n, "rsh", [0, -1.65, 0]) - A.point(*a, "neck", GR(ts)); g = g * clip((ts - GRAB) / 0.10) * clip((HIT - ts) / 0.05); a[0]["rootY"] += g[1] / A.s; a = (a[0], a[1] + g * [1, 0, 1], a[2])
            for s, o in (("l", "r"), ("r", "l")):                 # his feet drag over the floor, not through it
                for _ in range(3):
                    a[0][s + "LegY"] += max(0, -lowest(A, {**a[0], **{o + "Leg" + x: a[0].get(s + "Leg" + x, 0.0) for x in "PRTYZ"}}, a[1], a[2])) / A.s
    tl["noob"].append((t, n)); tl["bullyA"].append((t, a)); tl["bullyB"].append((t, bully_b(ts, n, t)))
    for k in SC:
        tl[k].append((t, peeker(k, ts, t)))
print(f"hands off target by at most: A on wrist {bully_a.__defaults__[1].get('miss', 0):.2f}, B on wrist {bully_b.__defaults__[1].get('miss', 0):.2f}, slap on cheek {bully_a.__defaults__[1]['slap']:.2f}, noob on head {miss:.2f}", [f'{k}:{v}' for k, v in info.items() if v > 0.02][::6])
for f in (bully_a, bully_b):
    print("  wrist misses", f.__name__, [f"{k}:{v}" for k, v in f.__defaults__[1]["log"].items() if v > 0.05][::12])
for k, c, a_, b_ in (("bullyA", A, 2.3, 5.9), ("bullyB", B, 0.0, 6.1)):           # while they laugh the soles must not move
    f = [[c.point(*q, s, [0, -2, 0]) for s in ("lhip", "rhip")] for t, q in tl[k] if a_ <= t <= b_]; print(f"  {k}: feet move {max(np.linalg.norm(np.array(x) - np.array(f[0]), axis=1).max() for x in f):.4f} studs while laughing")
fine = [T_P - 0.3 + i / 240 for i in range(int((DUR + 0.05 - T_P + 0.3) * 240)) if i % 4]; actions, moves = [], []
for k, L in tl.items():
    if k in ("noob", "bullyB"):
        L = sorted(L + [(t, noob_after(t) if k == "noob" else bully_b_after(t)) for t in fine], key=lambda z: z[0])
    ks = [{"t": round(t + 1, 5), "ease": "linear", **{q: round(float(p.get(q, 0.0)), 4) for q in KEYS}} for t, (p, _, _) in L]; actions.append({"char": k, "anim": "keys", "start": -1, "end": 99, "fade": 0.001, "breathe": 0, "keys": [{**ks[0], "t": 0}, *ks]})      # starts a second early: the very first frame is already the pose
    moves += [{"char": k, "t": round(t, 5), "pos": [round(float(v), 4) for v in pos], "yaw": round(float(yaw), 4), "faceDir": False, "ease": "linear"} for t, (_, pos, yaw) in L]

face = lambda c, f, a, b: actions.append({"char": c, "face": f, "start": a, "end": b})
face("noob", "noob_bruised", -1, SLAP); face("noob", "noob_hurt", SLAP, SWAP); face("noob", "none", SWAP, T_POV); face("noob", "noob_dark_right", T_POV, T_E); face("noob", "none", T_E, T_J)      # an eye glows only while he looks at the bully
face("noob", "noob_smile", T_J, T_AU); face("noob", "noob_closed", T_AU, T_AU + 1.7); face("noob", "noob_closed_open", T_AU + 1.7, 99)
face("bullyA", "smug", -1, 1.5); face("bullyA", "evil", 1.5, 2.3); face("bullyA", "laugh", 2.3, 5.0); face("bullyA", "smug", 5.0, 5.64); face("bullyA", "nervous", 5.64, RIP); face("bullyA", "scared", RIP, GRAB); face("bullyA", "shocked", GRAB, 99)
face("bullyB", "evil", -1, 1.9); face("bullyB", "laugh", 1.9, 4.2); face("bullyB", "smug", 4.2, 6.14); face("bullyB", "ooh", 6.14, 7.4); face("bullyB", "scared", 7.4, HIT); face("bullyB", "shocked", HIT, TURN - 0.4); face("bullyB", "panic", TURN - 0.4, TP + 0.02); face("bullyB", "shocked", TP + 0.02, FACE + 0.30); face("bullyB", "scared", FACE + 0.30, T_P)
for k in range(0, int((DUR + 0.5 - T_P) / BEAT) + 1):                  # punched: eyes squeezed, then wide, never a bruise
    face("bullyB", ("bully_hurt", "bully_hurt", "shocked")[k % 3], T_P + k * BEAT, T_P + (k + 1) * BEAT)
face("bullyB", "panic", T_FALL + 0.35, 99)
for c, f0, f1, f2 in (("p1", "scared", "shocked", "panic"), ("p2", "ooh", "scared", "shocked"), ("p3", "smug", "ooh", "shocked")):
    face(c, f0, -1, RIP); face(c, f1, RIP, 11.62); face(c, f2, 11.62, 99)

# ============================================================ set, and what the slam does to the floor
PROPS, SET = toilet(cache=os.path.join(HERE, "build", "set_sizes.json"))
for q in PROPS:                                                    # the toilet is only drawn until the cut to the hallway
    q["show"] = [-9, T_L]
rnd = random.Random(9); C = SPOT
STAGES = 12; when = [HIT + 0.55 * (k / 7) ** 1.6 if k < 7 else HIT + 0.55 + 1.3 * ((k - 6) / 5) for k in range(STAGES)]
for k in range(STAGES):
    PROPS.append({"size": [8.2, 8.2, 0], "pos": [C[0], 0.05, C[2]], "rotX": PI / 2, "decal": f"/assets/props/toilet/floor_crack{k:02d}.png", "show": [round(when[k], 3), round(when[k + 1], 3) if k + 1 < STAGES else T_L], "zOffset": -4})
quat = lambda ax, a: [*(np.array(ax) / np.linalg.norm(ax) * S(a / 2)), math.cos(a / 2)]


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return [w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2]


def bake(size, color, f, **kw):
    v = []
    for i in range(int(round((T_L - HIT) * FPS)) + 2):
        v += [round(float(q), 4) for q in f(scene(HIT + i / FPS) - HIT)]
    PROPS.append({"size": size, "pos": [round(q, 3) for q in v[:3]], "color": color, "show": [HIT, T_L], "bake": {"t0": HIT, "fps": FPS, "v": v}, "noContact": True, "noCollide": True, **kw})


def broken(s, n, uneven=0.30):
    """Outline of a broken tile piece: 3 corners (a splinter), 4 (never quite square) or 5, all different."""
    a0 = rnd.uniform(0, 2 * PI); q = [a0 + 2 * PI * (i + rnd.uniform(-uneven, uneven) * 0.8) / n for i in range(n)]
    return [[round(s * 0.62 * rnd.uniform(1 - uneven, 1 + uneven) * math.cos(v), 3), round(s * 0.62 * rnd.uniform(1 - uneven, 1 + uneven) * S(v), 3)] for v in q]


for ring, n_, r0, tilt in ((0, 9, 0.98, 0.50), (1, 11, 1.62, 0.24)):                                  # floor tiles heaved up round the head, tipped outward
    for k in range(n_):
        an = 2 * PI * (k + 0.3 * rnd.random()) / n_ + 0.2 * ring; r = r0 * rnd.uniform(0.92, 1.1); s = rnd.uniform(0.55, 0.85) * (1.0 if ring == 0 else 0.9); tl_ = tilt * rnd.uniform(0.6, 1.25); x, z = C[0] + r * math.cos(an), C[2] + r * math.sin(an); yw = rnd.uniform(0, PI); d = 0.012 + 0.035 * ring

        def plate(u, an=an, x=x, z=z, tl_=tl_, yw=yw, d=d, s=s):
            w = min(1, max(0, (u - d) / 0.035)); w = 1 - (1 - w) ** 3; w *= 1 + 0.25 * S(min(PI, max(0, u - d) * 40)); ax = [math.sin(an), 0, -math.cos(an)]
            return [x, 0.0 + (S(tl_) * s * 0.42 + 0.02) * w - 0.07 * (1 - w), z, *qmul(quat(ax, -tl_ * w), quat([0, 1, 0], yw))]
        m = rnd.choice([3, 3, 4, 4, 5]); bake([round(s, 3), 0.13, round(s, 3)], "#FFFFFF", plate, shape="shard", poly=broken(s * (1.25 if m == 3 else 1.05), m), tile={**FLOOR, "bump": 0.4})
for k in range(74):                                              # chips
    an, sp, up = rnd.uniform(0, 2 * PI), rnd.uniform(2.5, 11), rnd.uniform(5, 19); r = rnd.uniform(0.45, 0.95); s = rnd.choice([0.09, 0.12, 0.16, 0.22, 0.32]) * rnd.uniform(0.8, 1.2); ax = [rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]; w0 = rnd.uniform(8, 26); a0 = rnd.uniform(0, 6)

    def chip(u, an=an, sp=sp, up=up, r=r, ax=ax, w0=w0, a0=a0):
        u = min(u, (up + math.sqrt(up * up + 84 * 0.02)) / 42)       # lands and stays
        return [C[0] + (r + sp * u) * math.cos(an), max(0.06, 0.08 + up * u - 21 * u * u), C[2] + (r + sp * u) * math.sin(an), *quat(ax, a0 + w0 * u)]
    bake([round(s, 3), round(s * rnd.uniform(0.35, 0.6), 3), round(s, 3)], rnd.choice(["#A9BBBB", "#94AAAD", "#C3CFCC", "#8C8A80", "#6F6A62", "#B2C1BF"]), chip, shape="shard", poly=broken(s * 1.15, rnd.choice([3, 3, 3, 4, 4, 5]), 0.35))
for k in range(15):                                              # dust rolling outward
    an = 2 * PI * k / 15 + rnd.uniform(-0.2, 0.2); far = rnd.uniform(1.9, 3.3); h = rnd.uniform(0.3, 1.1); s = rnd.uniform(1.7, 2.7); T0 = HIT + 0.01 * (k % 3)
    ks = [(0.0, 0.25, 0.25, 0.0), (0.10, 0.55, 0.60, 0.50), (0.5, 0.75, 0.8, 0.42), (2.0, 0.92, 1.05, 0.24), (3.6, 1.0, 1.25, 0.0)]
    PROPS.append({"size": [s, s, 0], "pos": [C[0], 0.4, C[2]], "decal": "/assets/props/toilet/dust.png", "billboard": True, "zOffset": 0, "noShadow": True, "show": [T0, T_L], "keys": [{"t": round(T0 + a, 3), "pos": [round(C[0] + far * b * math.cos(an), 3), round(0.25 + h * b, 3), round(C[2] + far * b * math.sin(an), 3)], "ease": "out"} for a, b, _, _ in ks],
                  "scaleKeys": [{"t": round(T0 + a, 3), "s": c, "ease": "out"} for a, _, c, _ in ks], "alphaKeys": [{"t": round(T0 + a, 3), "a": d, "ease": "linear"} for a, _, _, d in ks]})
PROPS.append({"size": [5.4, 5.4, 0], "pos": [C[0], 0.12, C[2]], "rotX": PI / 2, "decal": "/assets/props/toilet/dust_ring.png", "show": [HIT, HIT + 1.3], "zOffset": -5, "scaleKeys": [{"t": HIT, "s": 0.2}, {"t": HIT + 0.35, "s": 1.0, "ease": "out"}, {"t": HIT + 1.3, "s": 1.45, "ease": "out"}], "alphaKeys": [{"t": HIT, "a": 0.9}, {"t": HIT + 0.35, "a": 0.6, "ease": "linear"}, {"t": HIT + 1.3, "a": 0.0, "ease": "linear"}]})
for id_, x, y in (("slapmark", 0, 0),):                          # a puff off the slapped cheek
    n = noob(SLAP); q = N.point(*n, "neck", [-0.62, 0.62, 0.35]); PROPS.append({"size": [1.5, 1.5, 0], "pos": [round(float(v), 3) for v in q], "decal": "/assets/props/toilet/dust_ring.png", "unlit": True, "billboard": True, "zOffset": -6, "show": [SLAP, SLAP + 0.30], "scaleKeys": [{"t": SLAP, "s": 0.25}, {"t": SLAP + 0.3, "s": 1.25, "ease": "out"}], "alphaKeys": [{"t": SLAP, "a": 0.95}, {"t": SLAP + 0.3, "a": 0.0, "ease": "linear"}]})


L_ = lambda v: [round(float(q), 3) for q in v]

# ============================================================ the school hallway: same warm lockers as behind the toilet door, and that blue door in its wall
HALL, HA = hallway(HX)
WARM = {"#6FB3AA": "#DE8453", "#67AAA1": "#D77A4A", "#78BBB1": "#E8935F", "#4C857E": "#8A4A2C", "#F3E6CB": "#E3D3AE", "#D9A78A": "#2F8F8C", "#B97F62": "#8C6A4A"}
DOOR = (HX - 7.0, -19.4)
HALL = [q for q in HALL if not (q["pos"][0] < HX - 4.5 and abs(q["pos"][2] - DOOR[1]) < 3.0 and q["size"][2] < 3 and q["pos"][1] < 7.9)]
for q in [q for q in HALL if q["size"][2] > 40 and q["size"][0] > 1 and q["size"][1] < 0.3 and q["pos"][0] < HX]:         # the shelf over the lockers stops at the door
    HALL.remove(q); a, c = q["pos"][2] - q["size"][2] / 2, q["pos"][2] + q["size"][2] / 2
    HALL += [{**q, "size": [*q["size"][:2], round(z1 - z0, 3)], "pos": [*q["pos"][:2], round((z0 + z1) / 2, 3)]} for z0, z1 in ((a, DOOR[1] - 3.0), (DOOR[1] + 3.0, c))]
for q in HALL:
    q["color"] = WARM.get(q.get("color"), q.get("color")) or "#FFFFFF"; q["show"] = [T_L, 99]
x0, z0 = DOOR
for size, pos, col, kw in (([0.5, 7.9, 0.45], [x0 + 0.2, 3.95, z0 - 2.3], "#E9E4D4", {}), ([0.5, 7.9, 0.45], [x0 + 0.2, 3.95, z0 + 2.3], "#E9E4D4", {}), ([0.60, 0.45, 5.15], [x0 + 0.24, 8.20, z0], "#E9E4D4", {}), ([0.3, 7.7, 4.14], [x0 + 0.20, 3.93, z0], "#2D6FA3", {}), ([0.30, 1.1, 3.7], [x0 + 0.26, 0.75, z0], "#B9C4C4", {}), ([0.40, 1.5, 0.55], [x0 + 0.21, 3.9, z0 + 1.6], "#B9C4C4", {}), ([1.5, 1.5, 0], [x0 + 0.42, 5.7, z0], None, {"decal": "/assets/props/toilet/sign_boys.png", "letters": True, "rotY": -PI / 2})):
    HALL.append({"size": size, "pos": L_(pos), "show": [T_L, 99], "noCollide": True, **({"color": col} if col else {}), **kw})
from zfight import zfight_check  # noqa: E402
HF = [q for q in HALL if q["size"][2]]; hz = zfight_check(HF); [print('   z-fight', HF[i]["size"], HF[i]["pos"], '|', HF[j]["size"], HF[j]["pos"]) for i, j, *_ in hz]; hz = hz if isinstance(hz, int) else len(hz); PROPS += HALL

# ============================================================ camera
head = lambda who, t: {"noob": N, "bullyA": A, "bullyB": B}[who].point(*tl[who][int(round(t * FPS))][1], "neck", hc)
hA = head("bullyA", 5.55)
DIM = {**SET["light"], "ambient": 0.34, "ambientSky": "#9FB4CC", "ambientGround": "#5A6A78", "key": 0.75, "keyColor": "#DCE6FF", "fill": 0.22, "rim": 1.5, "rimDir": [0.5, -0.5, 1], "exposure": 0.96, "vignette": 3.0}
HALLWAY = {**HA["light"], "ambient": 0.46, "exposure": 0.92}
SMILE = {**HA["light"], "ambient": 0.60, "exposure": 0.98, "fill": 0.40}
HIT_L = {**HALLWAY, "ambient": 0.40, "fill": 0.12, "key": 0.7 * HALLWAY["key"], "exposure": 0.84}               # the usual hallway light, so that his face is not darker than its shadow makes it
MOOD = {**SET["light"], "ambient": 0.46, "ambientSky": "#BFD0DC", "ambientGround": "#93A5A8", "key": 1.0, "fill": 0.26, "rim": 0.9, "exposure": 1.0}


def chase(t0, t1, off0, off1, fov0, fov1, lag=0.10, aim=(0, 0, 0), who="noob", keep=1.0, ease="io", roll=(0, 0), look=None):
    """The camera watches a head and goes where it goes, a touch late (like a hand-held camera): off = from the head to the lens."""
    c = head(who, t0); mid = c.copy(); out = []; k0 = c.copy()
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS)) + 8):
        t = i / FPS; h = head(who, min(t, DUR)); c = c + (h - c) * min(1, (1 / FPS) / lag); mid = mid + (c - mid) * min(1, (1 / FPS) / (lag * 0.6)); u = EASES[ease](min(1, max(0, (t - t0) / (t1 - t0)))); o = np.array(off0) * (1 - u) + np.array(off1) * u
        out.append({"t": round(t, 5), "pos": L_(k0 * (1 - keep) + mid * keep + o), "target": L_(mid + (look(t) if look else aim)), "fov": round(fov0 + (fov1 - fov0) * u, 3), "roll": round(roll[0] + (roll[1] - roll[0]) * u, 4)})
    return {"path": out, "pos": out[0]["pos"], "target": out[0]["target"], "fov": fov0}


def dolly(t0, t1, pos, target, fov, roll):
    """A camera on tracks: every value a track() of time."""
    out = [{"t": round(i / FPS, 5), "pos": L_(pos(i / FPS)), "target": L_(target(i / FPS)), "fov": round(float(fov(i / FPS)), 3), "roll": round(float(roll(i / FPS)), 4)} for i in range(int(round(t0 * FPS)), int(round(t1 * FPS)) + 8)]
    return {"path": out, "pos": out[0]["pos"], "target": out[0]["target"], "fov": out[0]["fov"]}


def soft(who, lag):
    """That head's place, followed a touch late."""
    c = head(who, 0); q = []
    for i in range(int(DUR * FPS) + 12):
        h = head(who, min(i / FPS, DUR)); c = h if np.linalg.norm(h - c) > 6 else c + (h - c) * min(1, (1 / FPS) / lag); q.append(c.copy())
    return lambda t: q[min(len(q) - 1, int(round(t * FPS)))]


bB = soft("bullyB", 0.10); bB2 = soft("bullyB", 0.05)
run_cam = dolly(T_J, T_L, track((T_J, [2.20, 2.9, 8.8]), (TURN - 0.1, [2.35, 2.6, 5.6]), (11.78, [2.0, 2.8, 0.6]), (SHOVE, [1.10, 3.0, -1.7]), (T_L, [0.75, 3.2, -3.6])), lambda t: bB(t) + [-0.25, -0.95, 0], track((T_J, 50), (TURN, 50), (T_L, 54)), track((T_J, 0.10), (TURN, 0.17), (T_L, 0.12)))
eA, eN = soft("bullyA", 0.05), soft("noob", 0.07)                  # through the eyes of the bully: the lens sits just in front of his face
pov = dolly(T_POV, T_E, lambda t: eA(t) + (lambda d: d / np.linalg.norm(d))(eN(t) - eA(t)) * [0.10, 0, 0.10] + [0, 0.10, 0.0], lambda t: eN(t) + [-0.08, -0.05, -0.12], track((T_POV, 58), (LOOK, 56), (LOOK + 0.24, 46, "back"), (T_E, 43)), track((T_POV, 0.05), (T_E, -0.03)))
zs = lambda t: float(bB2(t)[2])
away_cam = dolly(T_L, T_L2, lambda t: V(HX, 0, zs(t)) + track((T_L, [-0.2, 3.6, -9.0]), (13.1, [2.6, 3.8, -8.2]), (T_L2, [3.4, 3.8, -6.6]))(t), lambda t: V((bx(t) + HX) / 2, 0, zs(t)) + [0, 3.15, 0.4], track((T_L, 57), (T_L2, 52)), track((T_L, 0.08), (T_L2, -0.05)))
hall_cam = dolly(T_L2, T_SIDE, lambda t: V(HX, 0, zs(t)) + track((T_L2, [-1.5, 3.0, 6.9]), (T_SIDE, [-1.2, 3.4, 6.0]))(t), lambda t: V(HX, 0, zs(t)) + [0.0, 3.8, 0], track((T_L2, 52), (T_SIDE, 50)), track((T_L2, -0.05), (T_SIDE, 0.05)))
side_cam = dolly(T_SIDE, T_SM, lambda t: V(HX, 0, zs(t)) + track((T_SIDE, [4.5, 4.9, 2.4]), (TP - 0.05, [4.5, 5.2, 1.5]), (TP + 0.12, [4.3, 5.5, -1.0], "io"), (T_SM, [4.2, 5.4, -1.1]))(t), lambda t: V(HX, 0, zs(t)) + track((T_SIDE, [0, 4.2, 0.95]), (TP, [0, 4.3, 0.80]), (TP + 0.12, [0, 4.35, 0.12], "io"), (T_SM, [0, 4.4, 0.05]))(t), track((T_SIDE, 52), (TP, 50), (TP + 0.12, 46, "out"), (T_SM, 45)), track((T_SIDE, 0.05), (T_SM, -0.03)))
soft_n = soft("noob", 0.08); smile_cam = dolly(T_SM, T_P, lambda t: HB + _d * track((T_SM, -3.0), (TILT, -2.7), (T_P, -2.1))(t) + [0, 0.25, 0], lambda t: NO + [0.02, 4.10, 0] + (soft_n(t) - soft_n(TILT)) * 0.5, track((T_SM, 48), (T_P, 45)), track((T_SM, -0.05), (T_P, 0.04)))      # far enough for his head and chest


def fist_blur():
    """True motion blur while fists fly: as many sub-frames as the faster hand needs on the screen in that frame (one per 12-14 px), so that it is a smear and not a row of ghosts. The camera holds still inside a frame."""
    out = []; sh = 0.011; at = lambda t: [N.point(*noob_after(t), s + "sh", [x, -1.65, z]) for s in "lr" for x in (-0.5, 0.5) for z in (-0.5, 0.5)]
    for i in range(int(math.ceil((T_P + 0.02) * FPS)), int(DUR * FPS) + 1):
        t = i / FPS; e, l, fov = (jab_eye(t), jab_look(t), 84) if t < T_AU else (aura_eye(t), aura_look(t), 85); e, l = np.array(e, float), np.array(l, float); f = (l - e) / np.linalg.norm(l - e); r = np.cross(f, V(0, 1, 0)); r = r / np.linalg.norm(r); u = np.cross(r, f)
        def px(q): d = max(0.4, float((q - e) @ f)); k = 960 / math.tan(math.radians(fov / 2)) / d; return np.array([(q - e) @ r * k, (q - e) @ u * k])
        P = [[px(q) for q in at(t + sh * w)] for w in (-0.5, 0, 0.5)]; vis = lambda k: any(abs(P[w][k][0]) < 640 and abs(P[w][k][1]) < 1060 for w in range(3))
        d = max([np.linalg.norm(P[1][k] - P[0][k]) + np.linalg.norm(P[2][k] - P[1][k]) for k in range(8) if vis(k)] or [0]); n = int(min(28, math.ceil(d / (12 if t < T_AU else 14))))
        if n > 1: out.append({"t": [round(t - 0.004, 4), round(t + 0.004, 4)], "samples": max(4, n), "shutter": sh, "holdCam": True})
    return out


along = lambda f: (lambda t: np.array(f(t), float) + go(t))
jab_eye = along(track((T_P, [HX - 5.0, 4.8, ZE - 2.45]), (T_AU, [HX - 4.75, 4.7, ZE - 2.15]))); jab_look = along(track((T_P, [HX + 0.35, 3.95, ZE - 0.60]), (T_AU, [HX + 0.30, 4.1, ZE - 0.58])))
jab_cam = dolly(T_P, T_AU, jab_eye, jab_look, track((T_P, 85), (T_AU, 82)), track((T_P, 0.05), (T_AU, -0.05)))      # all the punches in one shot, walking along with them
aura_eye = track((T_AU, AN + [-0.45, 5.35, 3.05]), (DUR, AN + [-0.40, 5.25, 2.80])); aura_look = track((T_AU, AN + [-0.30, 5.05, 0]), (DUR, AN + [-0.22, 5.00, 0]))
aura_cam = dolly(T_AU, DUR + 0.1, aura_eye, aura_look, track((T_AU, 84), (DUR, 86)), track((T_AU, 0.0), (DUR, 0.05)))      # about head height, close and very wide: everything stretches
shots = [
    {"start": 0, **chase(0, T_B, [0.30, -0.95, 3.7], [0.0, -0.28, 3.2], 42, 38, aim=(0, -0.10, 0)), "focus": "noob"},
    {"start": T_B, "pos": [0.45, 2.6, 10.2], "endPos": [0.1, 2.5, 9.6], "target": [-0.10, 3.25, 0], "endTarget": [-0.05, 3.15, 0], "fov": 62, "focus": "noob", "follow": False, "in": "whip", "whipDir": "left"},
    {"start": T_D, **chase(T_D, T_POV, [0.30, -0.55, 5.0], [0.12, -0.62, 3.5], 46, 42, aim=(0, -0.02, 0)), "focus": "noob", "in": "whip", "whipDir": "right"},
    {"start": T_POV, **pov, "pov": "bullyA", "focus": "noob", "light": DIM, "in": "whip", "whipDir": "left"},
    {"start": T_E, "pos": L_(hA + [3.15, 0.45, 1.75]), "endPos": L_(hA + [2.90, 0.40, 1.55]), "target": L_(hA + [0.05, -0.12, 0]), "fov": 46, "endFov": 42, "focus": "bullyA", "follow": False, "light": MOOD, "in": "whip", "whipDir": "left"},
    {"start": T_F, "pos": [-1.6, 2.4, 10.0], "endPos": [-2.9, 2.7, 9.3], "target": [-0.75, 3.0, 0.2], "endTarget": [-1.15, 3.35, 0.6], "fov": 58, "focus": "noob", "follow": False, "in": "whip", "whipDir": "right"},
    {"start": GRAB - 0.08, "pos": [-1.7, 3.4, 8.9], "endPos": [-2.0, 3.0, 8.5], "target": [-1.35, 3.60, 0.8], "endTarget": [-1.35, 3.40, 0.8], "fov": 51, "focus": "noob", "follow": False},
    {"start": 7.48, "pos": [-2.4, 1.5, 10.4], "endPos": [-1.9, 0.9, 9.5], "target": [-1.45, 3.1, 0.8], "endTarget": [-2.00, 2.6, 0.7], "fov": 57, "focus": "noob", "follow": False, "moveT": [WIND - 0.04, HIT + 0.05], "moveEase": "in"},
    {"start": T_I, "pos": [-2.5, 3.5, 7.9], "endPos": [-1.9, 3.0, 7.6], "target": [-2.05, 2.30, 0.8], "endTarget": [-2.05, 2.40, 0.8], "fov": 57, "focus": "noob", "follow": False, "moveEase": "linear", "in": "whip", "whipDir": "right"},
    {"start": T_J, **run_cam, "focus": "bullyB", "in": "whip", "whipDir": "left"},
    {"start": T_L, **away_cam, "focus": "bullyB", "light": HALLWAY, "in": "whip", "whipDir": "right"},
    {"start": T_L2, **hall_cam, "focus": "bullyB", "light": HALLWAY, "in": "whip", "whipDir": "left"},
    {"start": T_SIDE, **side_cam, "focus": "bullyB", "light": HALLWAY, "in": "whip", "whipDir": "right"},
    {"start": T_SM, **smile_cam, "require": ["noob"], "focus": "noob", "light": SMILE, "in": "whip", "whipDir": "left"},
    {"start": T_P, **jab_cam, "focus": "bullyB", "light": HIT_L, "in": "whip", "whipDir": "right"},
    {"start": T_AU, **aura_cam, "focus": "noob", "light": HALLWAY, "in": "whip", "whipDir": "left"},
]
everyone = list(tl)
# the red neon line behind the glowing eye
def bursts():
    """The user's hand-drawn hit effect (fx/punch1-3.png), one per punch: three drawings of two video frames each, on the spot the fist hits, each turned its own way and up to 30 % bigger or smaller, never nearly the size of the one before."""
    rb = random.Random(412); L = []; z = 1.0
    for H, end in ((JABS, T_AU), (AURA, DUR)):
        for k, q in enumerate(H):
            z = next(v for v in iter(lambda: rb.uniform(0.7, 1.3), None) if abs(v - z) > 0.15)
            L.append({"t": round(math.ceil(q["h"] * FPS - 0.1) / FPS, 5), "end": round(end, 4), "pos": [round(float(v), 3) for v in fist_at(H, k)], "size": round(FX * z, 3), "rot": round(rb.uniform(0, 2 * PI), 3), "near": 0.7})
    return {"images": [f"/shorts/toilet-bully/fx/punch{i}.png" for i in (1, 2, 3)], "hold": round(2 / FPS, 5), "pivot": [0.503, 0.532], "over": "bullyB", "alpha": 0.75, "list": L}


FX = 4.1      # studs across a whole drawing (the ring of the first one is a third of that)


EYE = {"l": [0.167, 0.81, 0.70], "r": [-0.215, 0.80, 0.64]}; trails = []                  # from the neck, on the front of the face
for s, spans in (("r", ((T_POV, T_E),)),):
    for t0, t1 in spans:
        L = [(t, q) for t, q in tl["noob"] if t0 - 1e-6 <= t < t1 + (0.05 if t1 == DUR else -1e-6)]; Q = np.array([N.point(*q, "neck", EYE[s]) for t, q in L]); n = len(Q)
        Q = np.array([Q[max(0, i - m):i + m + 1].mean(0) for i in range(n) for m in [min(1, i, n - 1 - i)]])                     # smoothed: the tremble of the head draws no spikes
        trails.append({"path": [[round(t, 4), round(scene(t), 5), *(round(float(v), 4) for v in q)] for (t, _), q in zip(L, Q)], "len": 0.55, "width": 1.20, "round": True, "color": "#FF1022"})
shots = [{"type": "medium", "move": "static", "require": everyone, **({"whipLen": 0.12, "whipEase": "inOutBack"} if s.get("in") == "whip" else {}), **s} for s in shots]


def fpath(name):
    return f"{W}{'faces' if os.path.exists(os.path.join(HERE, 'faces', name + '.png')) else 'stand_in'}/{name}.png"


_im = np.array(Image.open(os.path.join(ROOT, fpath("noob_dark").lstrip("/"))).convert("RGBA")); _w = _im.shape[1]             # only his right eye: the viewer's right half of the picture faded out
_im[..., 3] = (_im[..., 3] * np.clip((0.53 - np.arange(_w) / _w) / 0.04, 0, 1)[None]).astype("uint8"); Image.fromarray(_im).save(os.path.join(HERE, "build", "noob_dark_right.png")); Image.new("RGBA", (64, 64)).save(os.path.join(HERE, "build", "none.png"))
skin = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
who = lambda k, **kw: {"position": L_(tl[k][0][1][1]), "rotationY": round(float(tl[k][0][1][2]), 4), "autoWalk": False, "bob": False, "talkFace": False, **kw}
pk = lambda k, sk, hair, fem=False, **kw: who(k, scale=SC[k], outfit="femaleStudent" if fem else "maleStudent", **({} if fem else {"outfitLift": 1.7}), colors=skin(sk), accessories=[*hair] if isinstance(hair, list) else [hair], **({"body": "female"} if fem else {}), **kw)
script = {
    "fps": FPS, "duration": DUR, "lighting": "skit", "lightingOverrides": SET["light"], "lights": SET["lights"] + HA["lights"], "handheld": 1.5, "sway": 0.06, "trails": trails, "bursts": bursts(), "echoes": [{"t": LOOK + 0.12, "len": 0.40, "scale": 1.45, "alpha": 0.6}], "blurAt": [{"t": [WIND + 0.02, HIT + 0.012], "samples": 8, "shutter": 0.022}, *(fist_blur() if FINAL else [])], "propSpecular": 0.12, "environment": {"groundY": -1.5, "fog": False}, "captions": False, "autoFrame": False, "transitions": False, "ease": "quad", "motionBlur": 1, "motionBlurOn": "in",
    "mainCharacter": "noob", "faces": {**{k: fpath(k) for k in ("noob_bruised", "noob_hurt", "noob_smile", "noob_closed", "noob_closed_open", "bully_hurt")}, "noob_dark_right": W + "build/noob_dark_right.png", "none": W + "build/none.png"},
    "characters": {
        "noob": who("noob", scale=N.s, outfit="maleStudent", outfitLift=1.7, accessories=["scarf"], faceY=0.09, headGradient=[{"t": FADE, "s": 0}, {"t": DARK, "s": DARK1}, {"t": T_L, "s": 0, "ease": "step"}, {"t": T_DK, "s": 0}, {"t": T_P - 0.10, "s": DARK2}, {"t": T_P, "s": DARK3, "ease": "step"}, {"t": T_AU, "s": 0, "ease": "step"}], headGradientRange=[0.40, 0.50], headGradientEven=True, faceFadeRange=[0.36, 0.44], faceFade=[{"t": T_DK, "s": 0}, {"t": T_P - 0.10, "s": 1}, {"t": T_AU, "s": 0, "ease": "step"}],
                    faceGlow=[{"t": T_POV - 0.01, "s": 0}, {"t": T_POV, "s": 1, "ease": "step"}, {"t": T_E, "s": 0, "ease": "step"}], faceAlpha=[{"t": FADE + 0.15, "a": 1}, {"t": SWAP, "a": 0}, {"t": LOOK, "a": 0}, {"t": LOOK + 0.14, "a": 1}]),
        "bullyA": who("bullyA", scale=A.s, outfit="maleStudent", colors=skin("#CC8E69"), accessories=["coolHair"], outfitLift=1.7),
        "bullyB": who("bullyB", scale=B.s, outfit="maleStudent", colors=skin("#EAB892"), accessories=[{"preset": "shortHair", "color": "#7A3E1D"}], outfitLift=1.7),
        "p1": pk("p1", "#EAB892", "youngHair"), "p2": pk("p2", "#EAB892", "blondeHair", True), "p3": pk("p3", "#B97A56", [{"preset": "shortHair", "color": "#2A2430"}, "phoneHandR"]),
    },
    "dialogue": [], "actions": actions, "moves": moves, "shots": shots, "props": PROPS,
    "shakes": [{"t": SLAP, "amp": 0.035, "len": 0.50}, {"t": LOOK + 0.12, "amp": 0.022, "len": 0.25}, {"t": HIT, "amp": 0.050, "len": 0.30}, {"t": HIT + 0.30, "amp": 0.075, "len": 1.1}, {"t": SHOVE + 0.03, "amp": 0.055, "len": 0.55}, *[{"t": round(float(q["h"]), 4), "amp": 0.017 if q["heavy"] else 0.010, "len": 0.22 if q["heavy"] else 0.14, "freq": 11} for q in JABS + AURA if q["h"] < DUR]], "shakeBlur": 1.6,                   # the slap, the slam and the shove at the door shake the camera hard, every punch a little
    "impact": {"start": HIT, "end": HIT + 0.30, "fps": 24, "blink": 1, "invert": [1, 2, 5], "rays": 90, "raysIn": [0.55, 0.95], "grow": [HIT + 0.04, HIT + 0.30], "len": [2, 26], "focus": [0.36, 0.78], "gamma": 0.45, "edge": 30, "dark": 108, "line": 1.0, "thick": [3, 6], "gap": [0, 1], "slide": 2},
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
print(len(PROPS), "props, flickering faces: toilet", SET["zfight"], "hallway", hz, "| cuts", [round(s["start"], 2) for s in shots])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.12}:d=0.12", "-ar", "48000", "-ac", "2", os.path.join(HERE, "build", "voice.wav")], check=True)
if SET["zfight"] or hz:
    sys.exit(1)
