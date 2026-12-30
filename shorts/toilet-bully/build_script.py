"""Toilet bullies, part 1: a noob on his knees, held by two bullies, gets slapped, his face goes dark, he rips an arm free and plants the slapper's face in the floor.

Music: the user's song (song.mp3) as it is; everything hits its kicks: slap 2.04, face goes dark 4.06, arm ripped free 6.08, grab 6.78, slam 8.10 (the drop).
Every motion is worked out here in Python on the R6 skeleton (tools/r6.py), 60 poses a second, so hands really hold what they hold: the bullies' hands
follow the noob's wrists, the noob's hand stays on the bully's head all the way into the floor. scene(t) is the slow motion after the slam.

Run: .venv/bin/python shorts/toilet-bully/build_script.py, then node scripts/render.mjs shorts/toilet-bully --still ... or scripts/render-parallel.sh shorts/toilet-bully
Faces: stand_in/*.png are stand-ins; the user's own go in faces/ under the same names.
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from r6 import R6, drop, kneel_legs, lowest, ry, track  # noqa: E402
from sets.school_toilet import FLOOR, toilet  # noqa: E402

PI, S, FPS, W = math.pi, math.sin, 60, "/shorts/toilet-bully/"
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)

# ============================================================ timing (s; kicks of the song: 1.42 2.04 3.44 4.06 5.46 6.08 7.48 8.10 11.52)
T_B, SLAP, T_PEEK, T_D, DARK, LOOK, T_E, T_F, RIP, GRAB, T_H, HIT, T_I, DUR = 1.42, 2.04, 2.62, 3.44, 4.06, 4.62, 5.12, 5.90, 6.08, 6.78, 7.30, 8.10, 9.75, 11.52
SLOW = 0.062                                                      # speed of the world after the slam


def scene(t):
    u = t - HIT; r = 0.10
    if u <= 0:
        return t
    v = min(u, r); return HIT + SLOW * u + (1 - SLOW) * (r / 3) * (1 - (1 - v / r) ** 3)


N, A, B = R6(0.95), R6(1.05), R6(1.02)
SPOT = np.array([-1.95, 0.0, 0.55])                               # where the face meets the floor
hc = np.array([0, 0.6, 0])                                        # middle of a head, from the neck

# ============================================================ the noob
n_leg = track((0, 1.27), (0.3, 1.27), (1.2, 1.40), (1.9, 1.36), (SLAP, 1.36), (2.2, 1.50, "out"), (2.7, 1.43), (4.0, 1.46), (5.9, 1.45), (RIP, 1.36), (6.3, 1.46), (6.62, 1.30), (7.30, 0.62), (7.50, 0.58), (HIT, 1.40, "in"), (HIT + 0.2, 1.50, "out"))
n_front = track((6.30, 0.0), (6.66, 1.0))                         # his left foot comes forward: up on one knee
n_lean = track((0, 0.42), (0.28, 0.47), (1.05, 0.10), (1.3, 0.05, "out"), (1.9, 0.07), (SLAP, 0.05), (2.15, 0.24, "out"), (2.7, 0.33), (4.0, 0.35), (4.13, 0.20, "out"), (5.0, 0.16), (5.93, 0.14), (6.02, 0.24), (RIP + 0.10, -0.10, "out"), (6.45, 0.05), (GRAB, 0.38, "in"), (7.32, -0.06), (7.52, -0.16), (HIT, 0.74, "in"), (HIT + 0.2, 0.86, "out"))
n_tilt = track((0, 0.05), (0.6, -0.04), (1.3, 0.02), (SLAP, 0.0), (2.14, -0.16, "out"), (2.7, -0.08), (4.0, -0.05), (4.2, 0), (5.95, 0), (RIP + 0.08, 0.10, "out"), (6.5, 0), (7.45, 0.12), (HIT, -0.10, "in"))
n_twist = track((0, 0), (1.95, -0.04), (SLAP, 0), (2.14, 0.22, "out"), (2.8, 0.08), (4.2, 0), (LOOK, 0), (5.0, -0.12), (5.95, -0.10), (6.03, 0.16), (RIP + 0.10, -0.55, "out"), (6.45, -0.30), (GRAB, 0.45, "in"), (7.45, -0.10), (HIT, 0.62, "in"), (HIT + 0.2, 0.70, "out"))
n_yaw = track((RIP, 0), (6.4, -0.70, "out"), (GRAB, -1.15), (7.45, -1.10), (HIT, -1.22))
n_pos = track((RIP, [0, 0, 0]), (6.4, [0.30, 0, 0.05]), (GRAB, [0.18, 0, 0.0], "in"), (7.10, [0.15, 0, 0.0]), (7.50, [0.0, 1.05, -0.05], "out"), (HIT, [0.0, 0, -0.05], "in"))
n_hp = track((0, 0.84), (0.28, 0.92), (0.72, 0.42), (0.88, 0.50), (1.28, -0.16, "out"), (1.9, -0.10), (SLAP, -0.08), (2.12, 0.10, "out"), (2.7, 0.46), (3.44, 0.42), (4.0, 0.42), (4.12, 0.10, "back"), (LOOK, 0.08), (5.0, 0.02), (5.95, 0.0), (6.2, 0.05), (GRAB, 0.05), (7.45, 0.05), (HIT, 0.12, "in"), (HIT + 0.2, -0.05, "out"))
n_hy = track((0, 0.10), (0.7, -0.08), (1.28, 0.0), (1.85, -0.10), (SLAP - 0.02, -0.08), (2.11, 0.98, "out"), (2.32, 0.80), (2.8, 0.62), (3.44, 0.42), (4.0, 0.36), (4.12, 0.0, "back"), (LOOK, 0.0), (5.0, -0.98, "io"), (6.0, -0.98), (6.4, -0.20), (GRAB, 0.35), (7.45, 0.45), (HIT, 0.10))
n_hr = track((0, 0.10), (0.6, -0.08), (1.28, 0.05), (SLAP, 0), (2.11, -0.30, "out"), (2.8, -0.12), (4.0, -0.10), (4.12, 0, "back"), (LOOK, 0), (4.9, 0.10), (6.0, 0.06), (6.4, 0))
n_ra = track((0, [0.10, 2.36]), (1.3, [0.02, 2.48]), (SLAP, [0.0, 2.46]), (2.15, [0.18, 2.24], "out"), (2.8, [0.08, 2.40]), (5.9, [0.05, 2.38]), (6.02, [0.0, 2.52]))     # right arm (pitch, roll) while it is held
n_la = track((0, [0.10, 2.36]), (1.3, [0.02, 2.48]), (SLAP, [0.0, 2.46]), (2.15, [-0.05, 2.62], "out"), (2.8, [0.08, 2.40]), (5.9, [0.05, 2.38]), (RIP, [0.05, 2.38]), (6.30, [-0.20, 1.70], "out"), (6.55, [-0.45, 0.45]), (GRAB, [-0.60, 0.22]), (7.45, [-0.75, 0.30]), (HIT, [-0.95, 0.40], "in"), (HIT + 0.2, [-1.10, 0.50], "out"))
n_rip = track((6.02, [0, 0, 0]), (RIP + 0.09, [0.35, -0.25, 0.90], "out3"), (6.36, [0.30, -0.42, 0.55]), (6.60, [-0.75, 0.10, 0.10]))              # the freed right arm: direction in the torso's frame


def noob(ts):
    a = n_leg(ts); f = n_front(ts); hold = min(1, max(0, (6.0 - ts) / 0.3))
    a += 0.022 * S(ts * 5.1) * hold + 0.012 * S(ts * 13.0) * hold
    p = kneel_legs(a - f * (a + 0.40), a) if f < 1e-6 or f >= 1 else None
    if p is None:                                                 # the left leg swings from under him to the front, lifted a little on the way
        q0, q1 = kneel_legs(a), kneel_legs(-0.40, a); p = {k: q0[k] * (1 - f) + q1[k] * f for k in q0}; p["lLegY"] += 0.55 * S(PI * f)
    b = S(ts * 6.6)                                               # breathing hard, trembling
    p.update(lean=n_lean(ts) + 0.020 * b, tilt=n_tilt(ts) + 0.030 * S(ts * 3.4 + 0.6) * hold, twist=n_twist(ts) + 0.045 * S(ts * 4.3) * hold,
             headPitch=n_hp(ts) - 0.018 * b + 0.007 * S(ts * 41) * hold, headYaw=n_hy(ts) + 0.03 * S(ts * 2.3) * hold, headRoll=n_hr(ts) + 0.03 * S(ts * 3.1 + 1) * hold)
    P, R = n_la(ts); p.update(lArmP=P + 0.05 * S(ts * 7.1) * hold, lArmR=R + 0.07 * S(ts * 5.3 + 1) * hold)
    if ts < 6.02:
        P, R = n_ra(ts); p.update(rArmP=P + 0.05 * S(ts * 6.3) * hold, rArmR=R + 0.07 * S(ts * 5.9) * hold)
    else:
        P, R = n_ra(6.02); d0 = np.array([-math.cos(P) * S(R), -math.cos(P) * math.cos(R), S(P)]); w = min(1, (ts - 6.02) / 0.12); R6.aim(p, "r", d0 * (1 - w) + n_rip(ts) * w)
    pos, yaw = n_pos(ts), n_yaw(ts); return p, pos - [0, min(0, lowest(N, p, pos, yaw) - 0.0), 0], yaw


# ============================================================ bully A (slaps, gets slammed; on the noob's right, screen left)
a_pos = track((0, [-2.72, 0, -0.42]), (1.5, [-2.76, 0, -0.42]), (1.86, [-2.92, 0, -0.50]), (SLAP, [-2.42, 0, -0.25], "in"), (2.2, [-2.36, 0, -0.22], "out"), (2.7, [-2.68, 0, -0.40]), (5.2, [-2.72, 0, -0.42]), (5.8, [-2.80, 0, -0.45]), (6.02, [-2.74, 0, -0.42]), (RIP + 0.14, [-2.62, 0, -0.10], "out"), (6.45, [-2.75, 0, 0.22]), (GRAB, [-2.85, 0, 0.35]))
a_yaw = track((0, 0.95), (1.45, 0.90), (1.86, 0.42), (SLAP, 1.62, "in"), (2.18, 1.80, "out"), (2.75, 1.05), (5.2, 0.98), (6.02, 1.05), (6.35, 1.50), (GRAB, 1.66), (7.45, 1.62), (HIT, 1.50))
a_lean = track((0, 0.08), (1.4, 0.05), (1.86, -0.08), (SLAP, 0.12, "in"), (2.2, 0.16, "out"), (2.7, 0.04), (5.2, 0.05), (5.75, -0.10), (6.02, 0.0), (RIP + 0.14, 0.42, "out"), (6.45, 0.62), (GRAB, 0.80), (6.95, 0.66), (7.30, 0.10), (7.48, -0.12), (HIT, 2.02, "in"), (HIT + 0.24, 2.92, "out"))
a_hp = track((0, 0.10), (5.3, 0.10), (5.7, -0.05), (RIP, 0.0), (6.3, -0.25), (GRAB, -0.30), (6.90, 0.10), (7.30, 0.10), (7.48, 0.0), (HIT, PI / 2 - 2.02, "in"), (HIT + 0.24, PI / 2 - 2.92 + 0.10, "out"))
a_hy = track((0, 0.35), (1.4, 0.30), (1.86, 0.85), (SLAP, 0.0, "in"), (2.7, 0.35), (5.1, 0.38), (6.02, 0.30), (6.3, 0.0))
GR = track((GRAB, [0, 1.24, -0.22]), (7.45, [0, 1.20, -0.42]), (HIT, [0, 0.82, -0.72], "in"))      # where the noob's hand sits on his head (from his neck)
a_free = track((0, [-0.45, -1, 0.35]), (1.42, [-0.6, -0.9, 0.3]), (1.62, [-1.0, -0.15, 0.10]), (1.88, [-1.0, 0.42, -0.62]), (SLAP - 0.05, [-0.95, 0.10, 0.62], "in"), (SLAP, [-0.25, -0.05, 1.0], "lin"), (2.16, [0.85, -0.12, 0.62], "out"), (2.42, [0.55, -0.55, 0.62]), (2.85, [-0.45, -1, 0.30]), (6.0, [-0.45, -1, 0.35]), (6.30, [-0.45, 0.25, -0.9], "out"), (GRAB, [-0.35, -0.55, -0.75]))


def head_h(ts, h0):
    """The path of A's head once the noob has it: up, a beat at the top, down into the floor."""
    up = np.array([-2.0, 5.15, 0.22]); f = SPOT + [0, 0.60 * A.s, 0]
    if ts < 7.46:
        x = (ts - GRAB) / (7.46 - GRAB); w = 0 if x < 0.12 else (x - 0.12) / 0.88; w = w * w * (3 - 2 * w); return h0 + (up - h0) * w + np.array([0, -0.22 * S(PI * min(1, x / 0.24)) if x < 0.24 else 0, 0])
    if ts < HIT:
        x = (ts - 7.46) / (HIT - 7.46); w = x ** 2.6; q = up + (f - up) * w; out = S(PI * w ** 0.8); return q + np.array([-0.45, 0.30, 0.05]) * out
    return f


def bully_a(ts, n, st={}):
    np_, npos, nyaw = n; laugh = 1.0 if ts < 5.0 else max(0, 1 - (ts - 5.0) / 0.3)
    p = {"lean": a_lean(ts) + 0.035 * S(ts * 17) * laugh * (0.35 + 0.65 * (2.3 < ts < 5.0)), "headPitch": a_hp(ts) + 0.05 * S(ts * 17 + 1) * laugh, "headYaw": a_hy(ts) + 0.05 * S(ts * 2.1), "headRoll": 0.08 * S(ts * 1.7) * laugh, "tilt": 0.03 * S(ts * 2.6), "twist": 0.0}
    yaw = a_yaw(ts); R6.aim(p, "r", a_free(ts)); wrist = N.point(np_, npos, nyaw, "rsh", [-0.52, -1.28, 0.0])
    if ts < GRAB:
        pos = a_pos(ts); st_ = 0.0
        if ts > RIP:                                              # stumbling after the arm that slipped out of his hand
            st_ = min(1, (ts - RIP) / 0.1); ph = (ts - RIP) * 13.5; p.update(lLegP=0.62 * S(ph) * st_ - 0.1, rLegP=-0.62 * S(ph) * st_ - 0.1, rootY=0.0); p["rootY"] = min(0, max(drop(p["lLegP"]), drop(p["rLegP"])) - 2)
        else:
            sw = 0.07 * S(ts * 2.4); p.update(lLegR=0.10 + 0.02 * S(ts * 2.4), rLegR=0.10, lLegP=0.05 + sw * 0.4, rLegP=-0.05, rootY=-0.02)
            if 1.6 < ts < 2.7:
                k = S(PI * (ts - 1.6) / 1.1); p.update(rLegP=0.42 * k * (1 if ts > 1.9 else 0.5), lLegP=-0.30 * k)
        if abs(ts - SLAP) < 0.13:                                 # the palm lands on the cheek
            q = 1 - abs(ts - SLAP - 0.005) / 0.125; q = max(0, q) ** 0.8; m = A.reach(p, pos, yaw, "r", N.point(np_, npos, nyaw, "neck", [-0.66, 0.62, 0.34]), q, slack=0.55)
            if abs(ts - SLAP) < 0.02:
                st["slap"] = m
        R6.aim(p, "l", [0.5, -0.3, 0.8]); w = 1.0 if ts < RIP else 0.0
        if w:
            pos = pos - [0, lowest(A, p, pos, yaw), 0]
            for _ in range(4):                                    # out of reach: he steps in instead of holding air
                q = dict(p); m = A.reach(q, pos, yaw, "l", wrist, slack=0.45); g = wrist - A.point(q, pos, yaw, "lsh", [0, -1.65, 0]); pos = pos + g * [1, 0, 1]
            m = A.reach(p, pos, yaw, "l", wrist, slack=0.45); st["miss"] = max(st.get("miss", 0), m); st.setdefault("log", {})[round(ts, 2)] = round(float(m), 2); st["dir"] = R6.armdir(p, "l"); st["off"] = [p["lArm" + k] for k in "XYZ"]
        else:                                                     # the hand flies open
            pos = pos - [0, lowest(A, p, pos, yaw), 0]
            x = ts - RIP; d = np.array([0.35, 0.75 - 0.4 * x, 0.75]) if x > 0.12 else st["dir"] * (1 - x / 0.12) + np.array([0.35, 0.75, 0.75]) * (x / 0.12); R6.aim(p, "l", d + 0.25 * np.array([S(x * 19), S(x * 23 + 1), 0]))
            k = max(0, 1 - x / 0.12)
            for i, ax in enumerate("XYZ"):
                p["lArm" + ax] = st["off"][i] * k
        if ts >= GRAB - 0.02:
            st["h0"] = A.point(p, pos, yaw, "neck", hc); st["p0"] = dict(p)
        return p, pos, yaw
    x = ts - GRAB; dn = min(1, max(0, (ts - 7.46) / (HIT - 7.46))); sl = max(0, ts - HIT)
    if "h0" not in st:
        st["h0"] = np.array([-1.4, 4.2, 1.2])
    q = st.setdefault("p0", {}); k = max(0, 1 - x / 0.15); kick = (1 - dn) * min(1, x / 0.2)
    p.update(lLegP=q.get("lLegP", 0) * k + 0.55 * S(ts * 21) * kick + 0.15 * kick, rLegP=q.get("rLegP", 0) * k - 0.55 * S(ts * 21) * kick + 0.1 * kick, lLegR=0.10 + 0.10 * dn, rLegR=0.10 + 0.22 * dn, rootY=0.0, tilt=0.06 * S(ts * 11) * kick)
    lag = track((7.46, 0.0), (7.8, 0.62), (HIT, 0.30), (HIT + 0.24, -0.42, "out"))(ts); p["lLegP"] += lag; p["rLegP"] += lag * 0.55 + 0.18 * dn - 1.1 * sl
    p["twist"] = 0.10 * dn + 0.5 * sl; p["headYaw"] = 0.0; p["headRoll"] = 0.0
    H = head_h(ts, st["h0"]); pos = H - A.point(p, [0, 0, 0], yaw, "neck", hc)
    fore = N.point(np_, npos, nyaw, "rsh", [0, -0.75, 0.3]); T = A.torso(p, pos, yaw)[0]                       # both hands claw at the arm that holds him, then fly
    for s, sd in (("l", 1), ("r", -1)):
        fl = T.T @ (ry(yaw) @ np.array([0.85 + 1.2 * sl, 0.75 - 2.2 * sl, -0.35 + 0.5 * sl] if s == "l" else [-0.02 - 0.3 * sl, 1.25 - 1.6 * sl, -0.60 - 0.4 * sl])); R6.aim(p, s, fl); free = R6.armdir(p, s); c = min(1, x / 0.22) * (1 - min(1, dn / 0.35))
        base = R6.armdir(q, s) if q else free; p0 = dict(p); A.reach(p0, pos, yaw, s, fore + np.array([0, 0.25 * sd, 0]), slack=0.3); d = R6.armdir(p0, s); w0 = max(0, 1 - x / 0.22)
        if s == "r":                                              # the arm on the camera's side thrashes behind him instead, so his face stays visible
            d = np.array([-0.45, -0.35 + 0.35 * S(ts * 19), -0.85]); c = 0
        m = (base * w0 + d * (1 - w0)) * (1 - min(1, dn / 0.4)) + free * min(1, dn / 0.4); R6.aim(p, s, m + 0.05 * np.array([S(ts * 27), S(ts * 31 + sd), 0]) * (1 - dn))
        for ax in "XYZ":
            p[s + "Arm" + ax] = p0[s + "Arm" + ax] * c
    return p, pos, yaw


# ============================================================ bully B (holds the other arm, laughs, then lets go and backs off)
b_pos = track((0, [2.72, 0, -0.42]), (SLAP, [2.76, 0, -0.46]), (6.18, [2.72, 0, -0.42]), (6.75, [3.35, 0, -2.0], "out"), (7.7, [2.35, 0, -4.3]), (HIT, [2.30, 0, -4.4]), (HIT + 0.2, [2.42, 0, -4.75], "out"))
b_yaw = track((0, -0.95), (2.0, -1.05), (2.4, -0.85), (6.1, -1.0), (6.7, -0.95), (HIT, -0.62))
b_lean = track((0, 0.10), (SLAP, 0.06), (2.4, -0.10), (3.0, 0.08), (5.4, 0.02), (6.15, 0.05), (6.45, -0.24, "out"), (7.3, -0.12), (HIT, -0.10), (HIT + 0.06, -0.30, "out"))
b_l = track((0, [0.10, -0.55, 0.9]), (1.5, [0.25, -0.75, 0.7]), (2.15, [0.15, -0.35, 1.0]), (4.0, [0.35, -0.9, 0.5]), (6.15, [0.35, -0.9, 0.5]), (6.42, [0.75, 0.30, 0.85], "out"), (7.2, [0.50, -0.15, 0.95]), (HIT, [0.50, -0.05, 0.95]), (HIT + 0.08, [0.80, 0.70, 0.70], "out"))
b_r = track((6.18, [0.0, 0.2, 0.9]), (6.42, [-0.80, 0.35, 0.80], "out"), (7.2, [-0.45, -0.10, 0.95]), (HIT, [-0.45, 0.0, 0.95]), (HIT + 0.08, [-0.85, 0.65, 0.70], "out"))


def bully_b(ts, n, st={}):
    np_, npos, nyaw = n; laugh = 1.0 if ts < 4.0 else max(0.0, 1 - (ts - 4.0) / 0.4); fear = min(1, max(0, (ts - 6.2) / 0.3)); pos, yaw = b_pos(ts), b_yaw(ts)
    p = {"lean": b_lean(ts) + 0.05 * S(ts * 15.5) * laugh, "headPitch": 0.06 + 0.07 * S(ts * 15.5 + 1) * laugh - 0.12 * fear, "headYaw": -0.30 + 0.05 * S(ts * 1.9) + 0.10 * fear, "headRoll": -0.10 * laugh + 0.02 * S(ts * 37) * fear, "tilt": 0.03 * S(ts * 2.2 + 1), "lLegR": 0.10, "rLegR": 0.10, "rootY": -0.02}
    step = min(1, max(0, (ts - 6.18) / 0.1)) * min(1, max(0, (7.8 - ts) / 0.4)); p.update(lLegP=0.5 * S((ts - 6.18) * 12) * step, rLegP=-0.5 * S((ts - 6.18) * 12) * step); p["rootY"] = min(-0.02, max(drop(p["lLegP"]), drop(p["rLegP"])) - 2)
    R6.aim(p, "l", b_l(ts) + np.array([0, 0.10 * S(ts * 15.5) * laugh + 0.03 * S(ts * 33) * fear, 0])); R6.aim(p, "r", b_r(ts)); pos = pos - [0, lowest(B, p, pos, yaw), 0]; wrist = N.point(np_, npos, nyaw, "lsh", [0.52, -1.28, 0.0]); w = min(1, max(0, 1 - (ts - 6.14) / 0.12))
    if w > 0:
        for _ in range(4):
            q = dict(p); B.reach(q, pos, yaw, "r", wrist, slack=0.45); g = wrist - B.point(q, pos, yaw, "rsh", [0, -1.65, 0]); pos = pos + g * [1, 0, 1] * w
        m = B.reach(p, pos, yaw, "r", wrist, w, slack=0.45); st["miss"] = max(st.get("miss", 0), m * (w == 1)); st.setdefault("log", {})[round(ts, 2)] = round(float(m), 2)
    return p, pos, yaw


# ============================================================ the students at the door: heads stacked at both jambs
PEEK = {  # x, z, yaw, tilt (towards the opening), lean, legs folded, scale, hand height on the jamb, look
    "p1": dict(x=-1.95, z=-10.60, yaw=0.20, tilt=-0.50, lean=0.10, leg=1.45, scale=0.86, hand=1.2, ph=0.0),
    "p2": dict(x=-2.10, z=-11.25, yaw=0.15, tilt=-0.52, lean=0.40, leg=0.0, scale=0.93, hand=None, ph=1.7),
    "p3": dict(x=-2.30, z=-11.85, yaw=0.12, tilt=-0.46, lean=0.06, leg=0.0, scale=1.14, hand=None, ph=3.1),
    "p4": dict(x=2.00, z=-10.85, yaw=-0.20, tilt=0.50, lean=0.46, leg=0.0, scale=0.84, hand=1.7, ph=4.4),
    "p5": dict(x=2.20, z=-11.50, yaw=-0.15, tilt=0.50, lean=0.10, leg=0.0, scale=1.03, hand=None, ph=5.6),
}
flinch = lambda t: sum(a * math.exp(-max(0, t - t0) / d) * min(1, max(0, t - t0) / 0.05) for t0, a, d in ((SLAP + 0.05, 1.0, 0.5), (T_PEEK + 0.10, 0.9, 0.45), (RIP + 0.1, 0.8, 0.5), (HIT + 0.01, 1.3, 1.5)))


def peeker(id, ts):
    c = PEEK[id]; r = R6(c["scale"]); sg = 1 if c["x"] < 0 else -1; f = flinch(ts - 0.03 * c["ph"] / 6) if ts > SLAP else 0.0; ph = c["ph"]
    p = kneel_legs(c["leg"]) if c["leg"] else {"rootY": 0.0, "lLegR": 0.0, "rLegR": 0.0, "lLegP": 0.0, "rLegP": 0.0}
    out = 0.06 * S(ts * 1.9 + ph) + 0.03 * S(ts * 3.3 + 2 * ph) - 0.16 * f * -1 * 0
    p.update(tilt=c["tilt"] * (1 + out - 0.30 * f), lean=c["lean"] - 0.10 * f + 0.02 * S(ts * 2.3 + ph), headPitch=-c["lean"] * 0.75 + 0.05 * S(ts * 1.7 + ph) + 0.10 * f, headRoll=-c["tilt"] * 0.45 + 0.05 * S(ts * 1.4 + ph), headYaw=0.06 * S(ts * 1.2 + ph))
    pos, yaw = np.array([c["x"], 0, c["z"]]), c["yaw"]; near, far = ("l", "r") if sg > 0 else ("r", "l")
    R6.aim(p, far, [sg * -0.02, -1, -0.25 + 0.35 * f]); R6.aim(p, near, [sg * 0.15, -1, 0.05])
    if c["hand"]:
        r.reach(p, pos, yaw, near, [sg * -2.12, c["hand"], -10.12], slack=0.4)
    return p, pos, yaw


# ============================================================ bake: 60 poses a second for everyone
KEYS = ["rootY", "lean", "twist", "tilt", "headPitch", "headYaw", "headRoll", "lArmP", "lArmR", "rArmP", "rArmR", "lLegP", "lLegR", "rLegP", "rLegR", "lLegY", "lLegZ", "rLegY", "rLegZ", "rArmX", "rArmY", "rArmZ", "lArmX", "lArmY", "lArmZ"]
tl = {k: [] for k in ("noob", "bullyA", "bullyB", *PEEK)}; miss, info = 0, {}
for i in range(int(DUR * FPS) + 2):
    t = i / FPS; ts = scene(t); n = noob(ts); a = bully_a(ts, n)
    if ts >= GRAB - 0.10:                                         # his hand goes to the bully's head and stays there
        w = min(1, max(0, (ts - (GRAB - 0.10)) / 0.10)); m = N.reach(n[0], n[1], n[2], "r", A.point(a[0], a[1], a[2], "neck", GR(ts)), w * w, slack=0.5)
        if w == 1:
            miss = max(miss, m); info[round(t, 2)] = round(m, 2)
        if GRAB <= ts < HIT:                                      # and the head goes where the hand goes
            a = bully_a(ts, n); g = N.point(*n, "rsh", [0, -1.65, 0]) - A.point(*a, "neck", GR(ts)); a = (a[0], a[1] + g * min(1, (ts - GRAB) / 0.10) * min(1, (HIT - ts) / 0.08), a[2])
    if GRAB <= ts < HIT:                                          # his feet drag over the floor, not through it
        for s, o in (("l", "r"), ("r", "l")):
            for _ in range(3):
                a[0][s + "LegY"] = a[0].get(s + "LegY", 0.0) + max(0, -lowest(A, {**a[0], **{o + "Leg" + x: a[0].get(s + "Leg" + x, 0.0) for x in "PRYZ"}}, a[1], a[2])) / A.s
    tl["noob"].append((t, n)); tl["bullyA"].append((t, a)); tl["bullyB"].append((t, bully_b(ts, n)))
    for k in PEEK:
        q = peeker(k, ts); q[0]["rootY"] -= lowest(R6(PEEK[k]["scale"]), *q) / PEEK[k]["scale"]; tl[k].append((t, q))
print(f"hands off target by at most: A on wrist {bully_a.__defaults__[0].get('miss', 0):.2f}, B on wrist {bully_b.__defaults__[0].get('miss', 0):.2f}, slap on cheek {bully_a.__defaults__[0]['slap']:.2f}, noob on head {miss:.2f}", [f'{k}:{v}' for k, v in info.items() if v > 0.02][::6])
for f in (bully_a, bully_b):
    print("  wrist misses", f.__name__, [f"{k}:{v}" for k, v in f.__defaults__[0]["log"].items() if v > 0.05][::12])
actions, moves = [], []
for k, L in tl.items():
    actions.append({"char": k, "anim": "keys", "start": 0, "end": 99, "fade": 0.001, "breathe": 0, "keys": [{"t": round(t, 5), "ease": "linear", **{q: round(float(p.get(q, 0.0)), 4) for q in KEYS}} for t, (p, _, _) in L]})
    if k in PEEK:
        continue
    moves += [{"char": k, "t": round(t, 5), "pos": [round(float(v), 4) for v in pos], "yaw": round(float(yaw), 4), "faceDir": False, "ease": "linear"} for t, (_, pos, yaw) in L]

face = lambda c, f, a, b: actions.append({"char": c, "face": f, "start": a, "end": b})
face("noob", "noob_bruised", -1, SLAP); face("noob", "noob_hurt", SLAP, DARK); face("noob", "noob_dark", DARK, 99)
face("bullyA", "smug", -1, 1.5); face("bullyA", "evil", 1.5, 2.3); face("bullyA", "laugh", 2.3, 5.0); face("bullyA", "smug", 5.0, 5.42); face("bullyA", "nervous", 5.42, RIP); face("bullyA", "scared", RIP, GRAB); face("bullyA", "shocked", GRAB, 99)
face("bullyB", "evil", -1, 1.9); face("bullyB", "laugh", 1.9, 4.2); face("bullyB", "smug", 4.2, 6.14); face("bullyB", "ooh", 6.14, 7.4); face("bullyB", "scared", 7.4, HIT); face("bullyB", "shocked", HIT, 99)
for c, f0, f1 in (("p1", "scared", "shocked"), ("p2", "ooh", "scared"), ("p3", "nervous", "shocked"), ("p4", "scared", "ooh"), ("p5", "nervous", "shocked")):
    face(c, f0, -1, RIP); face(c, f1, RIP, 99)

# ============================================================ set, and what the slam does to the floor
PROPS, SET = toilet(cache=os.path.join(HERE, "build", "set_sizes.json")); rnd = random.Random(9); C = SPOT
STAGES = 12; when = [HIT + 0.55 * (k / 7) ** 1.6 if k < 7 else HIT + 0.55 + 2.3 * ((k - 6) / 5) for k in range(STAGES)]
for k in range(STAGES):
    PROPS.append({"size": [8.2, 8.2, 0], "pos": [C[0], 0.05, C[2]], "rotX": PI / 2, "decal": f"/assets/props/toilet/floor_crack{k:02d}.png", "show": [round(when[k], 3), round(when[k + 1], 3) if k + 1 < STAGES else 99], "zOffset": -4})
quat = lambda ax, a: [*(np.array(ax) / np.linalg.norm(ax) * S(a / 2)), math.cos(a / 2)]


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return [w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2]


def bake(size, color, f, **kw):
    v = []
    for i in range(int(round((DUR - HIT) * FPS)) + 2):
        v += [round(float(q), 4) for q in f(scene(HIT + i / FPS) - HIT)]
    PROPS.append({"size": size, "pos": [round(q, 3) for q in v[:3]], "color": color, "show": [HIT, 99], "bake": {"t0": HIT, "fps": FPS, "v": v}, "noContact": True, "noCollide": True, **kw})


for ring, n_, r0, tilt in ((0, 9, 0.98, 0.50), (1, 11, 1.62, 0.24)):                                  # floor tiles heaved up round the head, tipped outward
    for k in range(n_):
        an = 2 * PI * (k + 0.3 * rnd.random()) / n_ + 0.2 * ring; r = r0 * rnd.uniform(0.92, 1.1); s = rnd.uniform(0.55, 0.85) * (1.0 if ring == 0 else 0.9); tl_ = tilt * rnd.uniform(0.6, 1.25); x, z = C[0] + r * math.cos(an), C[2] + r * math.sin(an); yw = rnd.uniform(0, PI); d = 0.012 + 0.035 * ring

        def plate(u, an=an, x=x, z=z, tl_=tl_, yw=yw, d=d, s=s):
            w = min(1, max(0, (u - d) / 0.035)); w = 1 - (1 - w) ** 3; w *= 1 + 0.25 * S(min(PI, max(0, u - d) * 40)); ax = [math.sin(an), 0, -math.cos(an)]
            return [x, 0.0 + (S(tl_) * s * 0.42 + 0.02) * w - 0.07 * (1 - w), z, *qmul(quat(ax, -tl_ * w), quat([0, 1, 0], yw))]
        bake([round(s, 3), 0.13, round(s * rnd.uniform(0.7, 1.0), 3)], "#FFFFFF", plate, tile={**FLOOR, "bump": 0.4})
for k in range(74):                                              # chips
    an, sp, up = rnd.uniform(0, 2 * PI), rnd.uniform(2.5, 11), rnd.uniform(5, 19); r = rnd.uniform(0.45, 0.95); s = rnd.choice([0.09, 0.12, 0.16, 0.22, 0.32]) * rnd.uniform(0.8, 1.2); ax = [rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]; w0 = rnd.uniform(8, 26); a0 = rnd.uniform(0, 6)

    def chip(u, an=an, sp=sp, up=up, r=r, ax=ax, w0=w0, a0=a0):
        return [C[0] + (r + sp * u) * math.cos(an), max(0.06, 0.08 + up * u - 21 * u * u), C[2] + (r + sp * u) * math.sin(an), *quat(ax, a0 + w0 * u)]
    bake([round(s, 3), round(s * rnd.uniform(0.35, 0.6), 3), round(s * rnd.uniform(0.6, 1.0), 3)], rnd.choice(["#A9BBBB", "#94AAAD", "#C3CFCC", "#8C8A80", "#6F6A62", "#B2C1BF"]), chip)
for k in range(15):                                              # dust rolling outward
    an = 2 * PI * k / 15 + rnd.uniform(-0.2, 0.2); far = rnd.uniform(1.9, 3.3); h = rnd.uniform(0.3, 1.1); s = rnd.uniform(1.7, 2.7); T0 = HIT + 0.01 * (k % 3)
    ks = [(0.0, 0.25, 0.25, 0.0), (0.10, 0.55, 0.60, 0.50), (0.5, 0.75, 0.8, 0.42), (2.0, 0.92, 1.05, 0.24), (3.6, 1.0, 1.25, 0.0)]
    PROPS.append({"size": [s, s, 0], "pos": [C[0], 0.4, C[2]], "decal": "/assets/props/toilet/dust.png", "billboard": True, "zOffset": 0, "noShadow": True, "show": [T0, 99], "keys": [{"t": round(T0 + a, 3), "pos": [round(C[0] + far * b * math.cos(an), 3), round(0.25 + h * b, 3), round(C[2] + far * b * math.sin(an), 3)], "ease": "out"} for a, b, _, _ in ks],
                  "scaleKeys": [{"t": round(T0 + a, 3), "s": c, "ease": "out"} for a, _, c, _ in ks], "alphaKeys": [{"t": round(T0 + a, 3), "a": d, "ease": "linear"} for a, _, _, d in ks]})
PROPS.append({"size": [5.4, 5.4, 0], "pos": [C[0], 0.12, C[2]], "rotX": PI / 2, "decal": "/assets/props/toilet/dust_ring.png", "show": [HIT, HIT + 1.3], "zOffset": -5, "scaleKeys": [{"t": HIT, "s": 0.2}, {"t": HIT + 0.35, "s": 1.0, "ease": "out"}, {"t": HIT + 1.3, "s": 1.45, "ease": "out"}], "alphaKeys": [{"t": HIT, "a": 0.9}, {"t": HIT + 0.35, "a": 0.6, "ease": "linear"}, {"t": HIT + 1.3, "a": 0.0, "ease": "linear"}]})
for id_, x, y in (("slapmark", 0, 0),):                          # a puff off the slapped cheek
    n = noob(SLAP); q = N.point(*n, "neck", [-0.62, 0.62, 0.35]); PROPS.append({"size": [1.5, 1.5, 0], "pos": [round(float(v), 3) for v in q], "decal": "/assets/props/toilet/dust_ring.png", "unlit": True, "billboard": True, "zOffset": -6, "show": [SLAP, SLAP + 0.30], "scaleKeys": [{"t": SLAP, "s": 0.25}, {"t": SLAP + 0.3, "s": 1.25, "ease": "out"}], "alphaKeys": [{"t": SLAP, "a": 0.95}, {"t": SLAP + 0.3, "a": 0.0, "ease": "linear"}]})

# ============================================================ camera
head = lambda who, t: {"noob": N, "bullyA": A, "bullyB": B}[who].point(*tl[who][int(round(t * FPS))][1], "neck", hc)
L_ = lambda v: [round(float(q), 3) for q in v]
h0, hD, hA = head("noob", 0), head("noob", 4.3), head("bullyA", 5.4); hN5 = head("noob", 5.4)
DIM = {**SET["light"], "ambient": 0.20, "ambientSky": "#9FB4CC", "ambientGround": "#5A6A78", "key": 0.42, "keyColor": "#BFD6FF", "fill": 0.06, "rim": 1.5, "rimDir": [0.5, -0.5, 1], "exposure": 0.80, "vignette": 3.0}
MOOD = {**SET["light"], "ambient": 0.46, "ambientSky": "#BFD0DC", "ambientGround": "#93A5A8", "key": 1.0, "fill": 0.26, "rim": 0.9, "exposure": 1.0}


def chase(t0, t1, off0, off1, fov0, fov1, lag=0.10, aim=(0, 0, 0), who="noob", keep=1.0, ease="io"):
    """The camera watches a head and goes where it goes, a touch late (like a hand-held camera): off = from the head to the lens."""
    from r6 import EASES
    c = head(who, t0); mid = c.copy(); out = []; k0 = c.copy()
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS)) + 8):
        t = i / FPS; h = head(who, min(t, DUR)); c = c + (h - c) * min(1, (1 / FPS) / lag); mid = mid + (c - mid) * min(1, (1 / FPS) / (lag * 0.6)); u = EASES[ease](min(1, max(0, (t - t0) / (t1 - t0)))); o = np.array(off0) * (1 - u) + np.array(off1) * u
        out.append({"t": round(t, 5), "pos": L_(k0 * (1 - keep) + mid * keep + o), "target": L_(mid + aim), "fov": round(fov0 + (fov1 - fov0) * u, 3)})
    return {"path": out, "pos": out[0]["pos"], "target": out[0]["target"], "fov": fov0}


shots = [
    {"start": 0, **chase(0, T_B, [0.30, -0.95, 3.7], [0.0, -0.28, 3.2], 42, 38, aim=(0, -0.10, 0)), "focus": "noob", "handheld": 0.5},
    {"start": T_B, "pos": [0.45, 2.5, 9.9], "endPos": [0.1, 2.4, 9.0], "target": [-0.15, 3.35, 0], "endTarget": [-0.05, 3.2, 0], "fov": 57, "focus": "noob", "follow": False, "handheld": 0.6, "in": "whip", "whipDir": "left"},
    {"start": T_PEEK, "pos": [0.35, 3.2, -2.0], "endPos": [0.10, 3.2, -3.0], "target": [-0.05, 3.5, -10], "fov": 58, "focus": "p1", "follow": False, "handheld": 0.6, "in": "whip", "whipDir": "right"},
    {"start": T_D, **chase(T_D, DARK, [0.45, -0.75, 3.3], [0.30, -0.62, 2.95], 42, 40), "focus": "noob", "handheld": 0.5, "in": "whip", "whipDir": "left"},
    {"start": DARK, **chase(DARK, T_E, [0.10, -0.50, 2.9], [-0.95, -0.25, 2.35], 41, 40, lag=0.06), "focus": "noob", "handheld": 0.3, "light": DIM},
    {"start": T_E, "pos": L_(hA + [2.45, 1.10, 3.0]), "endPos": L_(hA + [2.25, 1.0, 2.75]), "target": L_(hA + [0.05, -0.12, 0]), "fov": 46, "endFov": 42, "focus": "bullyA", "follow": False, "handheld": 0.5, "light": MOOD, "in": "whip", "whipDir": "left"},
    {"start": T_F, "pos": [0.5, 2.5, 9.6], "endPos": [-0.5, 2.5, 8.3], "target": [-0.4, 3.1, 0], "endTarget": [-0.9, 3.0, 0.2], "fov": 55, "focus": "noob", "follow": False, "handheld": 0.9, "in": "whip", "whipDir": "right"},
    {"start": GRAB - 0.06, "pos": [-1.6, 3.4, 6.6], "endPos": [-1.35, 2.9, 6.3], "target": [-0.95, 3.5, 0.2], "endTarget": [-0.8, 4.2, 0.2], "fov": 50, "focus": "noob", "follow": False, "handheld": 0.8},
    {"start": T_H, "pos": [-1.1, 1.2, 10.2], "endPos": [-2.1, 0.9, 9.3], "target": [-1.0, 3.8, 0.2], "endTarget": [-2.25, 2.7, 0.3], "fov": 57, "focus": "noob", "follow": False, "handheld": 0.5, "moveT": [7.50, HIT + 0.05], "moveEase": "in"},
    {"start": T_I, "pos": [-4.6, 3.6, 7.0], "endPos": [-3.3, 3.0, 6.9], "target": [-2.10, 2.35, 0.3], "endTarget": [-2.10, 2.45, 0.3], "fov": 57, "focus": "noob", "follow": False, "handheld": 0.35, "moveEase": "linear", "in": "whip", "whipDir": "right"},
]
everyone = list(tl)
shots = [{"type": "medium", "move": "static", "require": everyone, **({"whipLen": 0.12, "whipEase": "inOutBack"} if s.get("in") == "whip" else {}), **s} for s in shots]


def fpath(name):
    return f"{W}{'faces' if os.path.exists(os.path.join(HERE, 'faces', name + '.png')) else 'stand_in'}/{name}.png"


skin = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
who = lambda k, **kw: {"position": L_(tl[k][0][1][1]), "rotationY": round(float(tl[k][0][1][2]), 4), "autoWalk": False, "bob": False, "talkFace": False, **kw}
pk = lambda k, sk, hair, fem=False, **kw: who(k, scale=PEEK[k]["scale"], outfit="femaleStudent" if fem else "maleStudent", **({} if fem else {"outfitLift": 1.7}), colors=skin(sk), accessories=[hair], **({"body": "female"} if fem else {}), **kw)
script = {
    "fps": FPS, "duration": DUR, "lighting": "skit", "lightingOverrides": SET["light"], "lights": SET["lights"], "propSpecular": 0.12, "environment": {"groundY": -1.5, "fog": False}, "captions": False, "autoFrame": False, "transitions": False, "ease": "quad", "motionBlur": 1, "motionBlurOn": "in",
    "mainCharacter": "noob", "faces": {k: fpath(k) for k in ("noob_bruised", "noob_hurt", "noob_dark")},
    "characters": {
        "noob": who("noob", scale=N.s, outfit="maleStudent", outfitLift=1.7, accessories=["scarf"], faceY=0.09, headShade=[{"t": DARK, "s": 1}, {"t": DARK + 0.05, "s": 0.30, "ease": "linear"}, {"t": T_E, "s": 0.30}, {"t": T_E + 0.01, "s": 0.16}], faceGlow=[{"t": DARK - 0.01, "s": 0}, {"t": DARK, "s": 1, "ease": "step"}]),
        "bullyA": who("bullyA", scale=A.s, outfit="maleStudent", colors=skin("#CC8E69"), accessories=["coolHair"], outfitLift=1.7),
        "bullyB": who("bullyB", scale=B.s, outfit="maleStudent", colors=skin("#EAB892"), accessories=[{"preset": "shortHair", "color": "#7A3E1D"}], outfitLift=1.7),
        "p1": pk("p1", "#EAB892", "youngHair"), "p2": pk("p2", "#CC8E69", "blackHair", True), "p3": pk("p3", "#D9A27A", {"preset": "shortHair", "color": "#2A2430"}),
        "p4": pk("p4", "#EAB892", "blondeHair", True), "p5": pk("p5", "#B97A56", "coolHair"),
    },
    "dialogue": [], "actions": actions, "moves": moves, "shots": shots, "props": PROPS,
    "shakes": [{"t": SLAP, "amp": 0.030, "len": 0.40}, {"t": DARK, "amp": 0.016, "len": 0.35}, {"t": RIP, "amp": 0.022, "len": 0.35}, {"t": GRAB, "amp": 0.020, "len": 0.30}, {"t": HIT, "amp": 0.060, "len": 0.75}, {"t": HIT + 0.75, "amp": 0.008, "len": 1.2, "freq": 14}],
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
print(len(PROPS), "props, flickering faces in the set:", SET["zfight"], "| cuts", [round(s["start"], 2) for s in shots])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.12}:d=0.12", "-ar", "48000", "-ac", "2", os.path.join(HERE, "build", "voice.wav")], check=True)
if SET["zfight"]:
    sys.exit(1)
