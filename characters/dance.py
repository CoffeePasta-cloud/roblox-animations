"""Dances as keyframed acting ("anim": "keys"), timed to a beat.

hop_dance(t0, beat, n) -> actions (body, limbs): the four-hop dance read frame by frame off the Randy clip (a 4-beat loop). Every beat he drops into a
crouch, then pops into the next pose and hops forward in it:
  1 back to camera, leaning right, right arm up, left arm low, left knee up      2 head thrown right, both arms wide, right leg kicked out level
  3 head thrown left, elbows out, legs split under him in mid-air                4 left arm up, right arm out, right knee up
hop_moves(t0, beat, n, a, b) -> the moves that carry him from a to b: he covers the ground while he is in the air, so his feet don't slide.
t0 = the time of the first beat."""
import math

import numpy as np

REST = dict(headY=0, lArmY=0, rArmY=0, rootY=0, lean=0, twist=0, tilt=0, headPitch=0, headYaw=0, headRoll=0, lArmP=0, lArmR=0, rArmP=0, rArmR=0, lLegP=0, lLegR=0, rLegP=0, rLegR=0,
            lLegY=0, rLegY=0, lLegZ=0, rLegZ=0)
# + yaw / twist = his left, + tilt = leans to his right, arm R: 0 hangs, 1.57 level, more = up
HOPS = [
    dict(twist=0.12, tilt=0.17, lean=0.05, headYaw=-0.10, headRoll=0.05, rArmR=2.42, rArmP=0.10, lArmR=0.86, lArmP=0.05, lLegP=1.20, lLegR=0.72, lLegY=0.10, rLegP=-0.10, rLegR=0.20, up=0.55),
    dict(twist=-0.38, tilt=-0.15, lean=-0.04, headYaw=-1.36, headPitch=-0.05, rArmR=1.42, rArmP=0.20, lArmR=2.05, lArmP=0.05, rLegP=0.30, rLegR=1.42, lLegP=-0.12, lLegR=0.16, up=0.50),
    dict(twist=0.38, tilt=-0.12, lean=0.12, headYaw=1.36, headPitch=-0.05, lArmR=0.92, lArmP=-0.25, rArmR=0.98, rArmP=-0.25, lLegP=0.45, lLegR=1.05, rLegP=-0.40, rLegR=1.12, up=0.95),
    dict(twist=-0.10, tilt=0.06, lean=0.06, headYaw=0.10, headRoll=-0.05, lArmR=2.38, lArmP=0.10, rArmR=1.36, rArmP=0.10, rLegP=1.20, rLegR=0.80, rLegY=0.10, lLegP=-0.40, lLegR=0.10, up=0.55),
]
CROUCH = [   # what the arms and head do in the crouch before each hop; the legs always fold the same way
    dict(twist=-0.30, lArmR=0.50, rArmR=0.50, lArmP=-0.15, rArmP=-0.15, headYaw=-0.20),
    dict(lArmR=0.85, rArmR=2.25, rArmP=0.30, headYaw=0.0),
    dict(lArmR=1.10, rArmR=1.10, lArmP=0.75, rArmP=0.75, headYaw=0.0),
    dict(lArmR=0.85, rArmR=0.85, lArmP=-0.45, rArmP=-0.45, headYaw=0.0),
]
FOLD = dict(lean=0.26, headPitch=0.05, lLegP=0.42, rLegP=0.12, lLegR=0.44, rLegR=0.44, lLegY=0.52, rLegY=0.52, lLegZ=0.10, rLegZ=0.05)


def _rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def lowest(p):
    """Height of the lowest corner of the legs with rootY 0 (the R6 rig: hips at +-0.5, 2, 0; legs 1 x 2 x 1)."""
    R = _rx(p["lean"]) @ _ry(p["twist"]) @ _rz(p["tilt"]); lo = 9
    for s, k in ((1, "l"), (-1, "r")):
        L = _rz(s * p[k + "LegR"]) @ _rx(-p[k + "LegP"]); h = np.array([s * 0.5, -1 + p[k + "LegY"], p[k + "LegZ"]])
        for x in (-.45, .45):
            for z in (-.45, .45):
                for y in (0, -2):
                    lo = min(lo, 3 + (R @ (h + L @ np.array([x, y, z])))[1])
    return lo


def planted(p, up=0.0):
    p = {**REST, **{k: v for k, v in p.items() if k != "up"}}
    p["rootY"] = -lowest(p) + up
    return {k: round(float(v), 4) for k, v in p.items()}


LIMBS = ["lArmP", "lArmR", "rArmP", "rArmR", "headPitch", "headYaw", "headRoll", "lArmY", "rArmY", "headY", *(LEGS := ["lLegP", "lLegR", "lLegY", "lLegZ", "rLegP", "rLegR", "rLegY", "rLegZ"])]


def _back(u):
    return 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2


def hop_dance(t0, beat, n, char="noob", lead=0.6, drag=0.36, arm_lag=0.6, head_lag=0.3, leg_lag=0.4, look=None, high=1.0):
    """-> two actions: the body (the torso pops up in ~0.15 s) and the limbs (arms, legs, head), which are dragged: on every hop they are left
    behind, up to arm_lag / leg_lag / head_lag studs below their sockets, and rise after the torso with a quad ease-out over `drag` s. drag=0: no drag.
    look={hop: headYaw}: another head turn on those hops (2 = right round to his left, so a camera behind him sees the face).
    high: how high he jumps (1 = as in the clip). lead: the action starts this long before the first beat; in a second scene keep it inside that scene,
    or it takes over from the dance still running before the cut."""
    start = planted({**FOLD, **CROUCH[0]}); body, limbs = [{"t": 0, **start}], [{"t": 0, **{k: start.get(k, 0) for k in LIMBS}}]
    for i in range(n):
        b = lead + i * beat; h, c, c2 = {**HOPS[i % 4], "up": HOPS[i % 4]["up"] * high, **({"headYaw": look[i]} if look and i in look else {})}, {**FOLD, **CROUCH[i % 4]}, {**FOLD, **CROUCH[(i + 1) % 4]}
        soft = {k: v * 0.93 for k, v in h.items() if k != "up"}                      # the pose settles a little as he comes down
        P0, P1, P2, P3 = planted({**c, "lean": c["lean"] + 0.05}), planted(h, h["up"] * 0.86), planted({**h}, h["up"]), planted(soft, 0.0)
        body += [{"t": round(t, 4), "ease": e, **p} for t, e, p in [(b - 0.035, "in", planted(c)), (b + 0.045, "linear", P0), (b + 0.150, "outBack", P1), (b + 0.225, "out", P2),
                                                                    (b + 0.400, "in", P3), (b + beat - 0.095, "linear", P3)]]
        c0, s = planted(c), {**REST, **soft}
        limbs.append({"t": round(b - 0.035, 4), "ease": "in", **{k: c0.get(k, 0) for k in LIMBS}})
        if drag:
            t1 = b + 0.045; r0, r1 = P0["rootY"], P2["rootY"]                          # the torso leaves the ground at t1
            low = {**c0, "lArmR": c0["lArmR"] * 0.6, "rArmR": c0["rArmR"] * 0.6, "headPitch": c0["headPitch"] + 0.22}      # pulled down by their weight
            limbs.append({"t": round(t1, 4), "ease": "linear", **{k: c0.get(k, 0) for k in LIMBS}})
            m = max(2, round(drag * 60))
            for q in range(1, m + 1):
                dt = drag * q / m; e = 1 - (1 - q / m) ** 2                            # quad out
                root = r0 + (P1["rootY"] - r0) * _back(dt / 0.105) if dt < 0.105 else P1["rootY"] + (r1 - P1["rootY"]) * (1 - (1 - min(1, (dt - 0.105) / 0.075)) ** 2)
                if dt > 0.18:
                    root = r1 + (P3["rootY"] - r1) * min(1, (dt - 0.18) / 0.175) ** 2
                lag = min(0.0, r0 + (r1 - r0) * e - root); w = min(1.0, dt / 0.05)      # w: from the crouch into the dragged-down pose
                v = min(1, max(0, dt - 0.18) / 0.175) ** 2; goal = lambda k: {**REST, **h}.get(k, 0) * (1 - v) + s.get(k, 0) * v
                k_ = {k: (c0.get(k, 0) * (1 - w) + low.get(k, 0) * w) * (1 - e) + goal(k) * e for k in LIMBS}
                k_.update(lArmY=-arm_lag * math.tanh(-lag / arm_lag), rArmY=-arm_lag * math.tanh(-lag / arm_lag), headY=-head_lag * math.tanh(-lag / head_lag * 0.6))
                bu = _back(dt / 0.105) if dt < 0.105 else 1.0
                body_ = {k: P0[k] + (P1[k] - P0[k]) * bu if dt < 0.18 else goal(k) for k in ("lean", "twist", "tilt")}
                for a in "lr":                                                         # the legs trail below their hips, but never through the floor
                    k_[a + "LegY"] -= leg_lag * math.tanh(-lag / leg_lag)
                under = lowest({**REST, **k_, **body_}) + root
                if under < 0:
                    for a in "lr":
                        k_[a + "LegY"] -= under / math.cos(body_["lean"])
                limbs.append({"t": round(t1 + dt, 4), "ease": "linear", **{k: round(v, 4) for k, v in k_.items()}})
        else:
            limbs.append({"t": round(b + 0.15, 4), "ease": "outBack", **{k: {**REST, **h}.get(k, 0) for k in LIMBS}})
        limbs.append({"t": round(b + beat - 0.095, 4), "ease": "quad", **{k: round(s.get(k, 0), 4) for k in LIMBS}})
    base = {"char": char, "anim": "keys", "start": round(t0 - lead, 4), "end": round(t0 + n * beat, 4), "fade": 0.001, "breathe": 0}
    return [{**base, "keys": body}, {**base, "keys": limbs, "only": LIMBS}]


def hop_moves(t0, beat, n, a, b, char="noob", yaw=0.0):
    out = []
    at = lambda u: [round(a[k] + (b[k] - a[k]) * u, 4) for k in range(2)]
    for i in range(n):
        t = t0 + i * beat
        for dt, u, e in ((0.05, 0.0, "linear"), (0.40, 1.0, "quad"), (beat, 1.0, "linear")):     # all of the way in the air: planted feet never slide
            out.append({"char": char, "t": round(t + dt, 4), "pos": at((i + u) / n), "yaw": yaw, "faceDir": False, "ease": e})
    return out
