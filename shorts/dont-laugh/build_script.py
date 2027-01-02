"""Don't laugh: a girl walks along glued to her phone, hits a street lamp, and from then on she watches the noob's face for a laugh: in the street, over his bubble tea, in the
elevator, at the bathroom door, in bed. He holds on to the very end, then bursts out laughing and gets a hand in the face.
The noob films it all himself, phone in his outstretched right hand: the camera is fixed to his body ("selfie" shots). Cuts and beats follow the user's reference video
(its sound is sounds/reference_audio.m4a). Places: sets/night_out.py; light: PBR, one photographed surrounding per place (assets/env/night_*.env, see ENV at the end).

Run from the repo root:  python3 shorts/dont-laugh/build_script.py && scripts/render-parallel.sh shorts/dont-laugh
Her face: change GIRL (one entry per mood; the same picture for all of them is fine), then run both again. Light: node scripts/view.mjs shorts/dont-laugh"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Rot

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from grip import grip  # noqa: E402
from sets import night_out as S  # noqa: E402

PI, PAD = math.pi, 0.02
# ============================================================ her face: PLACEHOLDERS until the user sends theirs (names in assets/faces/)
GIRL = {"phone": "date_girl", "ouch": "date_girl_ouch", "stare": "date_girl_stare", "slap": "date_girl_stare"}   # the user's two faces (pupils cut out by tools/eye_rig.py, so they can move)
# ============================================================ timing (s), from the reference
T_HIT = 1.12                                                       # her forehead meets the lamp post
T_RUB = T_HIT + 0.40                                               # a hand on the forehead
T_GO = T_HIT + 0.74                                                # off she goes, round the post and past him
T_STAND = 3.42                                                     # she is in front of him, still holding her head
T_LOOK = 3.76                                                      # hand down: did he laugh?
T2, T3, T4, T5 = 5.30, 7.960, 10.40, 12.330                        # cuts: drink, elevator, bathroom, bed
T_GRIN = 14.03                                                     # the music stops: his mouth goes
T_LAUGH = 14.30                                                    # he laughs
T_SLAP = 14.68                                                     # her hand lands on his face
DUR = 15.5
X2, X3, X4, X5 = 150.0, 300.0, 400.0, 500.0                        # the places, side by side
PROPS = S.PROPS("street") + S.PROPS("boba", X2) + S.PROPS("lift", X3) + S.PROPS("bath", X4) + S.PROPS("bed", X5)

# ============================================================ small tools
def frame(pos, yaw, p):
    """a character's root: (rotation, where its pivot is)"""
    R = Rot.from_euler("y", yaw) * Rot.from_euler("x", p.get("lean", 0)) * Rot.from_euler("y", p.get("twist", 0)) * Rot.from_euler("z", p.get("tilt", 0))
    return R, np.array(pos, float) + [0, 3 + p.get("rootY", 0), 0]


def hand(pos, yaw, p, side="l", at=(0, -1.75, 0)):
    """where a point of an arm (from its shoulder) is in the world"""
    R, o = frame(pos, yaw, p); k, sg = (side + "Arm", 1 if side == "l" else -1); g = lambda n: p.get(k + n, 0)
    A = Rot.from_euler("z", sg * g("R")) * Rot.from_euler("x", -g("P"))
    return o + R.apply(np.array([1.5 * sg + g("X"), 0.65 + g("Y"), g("Z")]) + A.apply(at))


def head(pos, yaw, p, at=(0, 0.57, 0)):
    R, o = frame(pos, yaw, p); N = Rot.from_euler("y", p.get("headYaw", 0)) * Rot.from_euler("x", p.get("headPitch", 0)) * Rot.from_euler("z", p.get("headRoll", 0))
    return o + R.apply(np.array([0, 1, 0]) + N.apply(at))


def reach(pos, yaw, p, target, side="l", at=(0, -1.75, 0), start=(1.5, 0.3, 0), dz=0.0):
    """the arm pose (pitch, roll, shoulder moved along x a little) that puts that point of the arm on a target"""
    k = side + "Arm"; q = lambda v: {**p, k + "P": v[0], k + "R": v[1], k + "X": v[2], k + "Z": dz}
    r = minimize(lambda v: float(np.sum((hand(pos, yaw, q(v), side, at) - target) ** 2) + .02 * v[2] ** 2), start, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-4, "fatol": 1e-7})
    return {k + "P": round(r.x[0], 3), k + "R": round(r.x[1], 3), k + "X": round(r.x[2], 3), k + "Z": dz}, r.fun ** .5


# ============================================================ cast
SIP = {"lArmP": 1.24, "lArmX": -0.62, "lArmR": -0.04, "lArmZ": -0.20, "lArmY": -0.10}                      # the left arm with the cup at his mouth; the right one holds the phone that films
MOUTH = [-0.02, 4.36, 0.66]
CA = math.radians(51.0); STR = (S.STRAW[0] * math.cos(CA) + S.STRAW[2] * math.sin(CA), S.STRAW[1], -S.STRAW[0] * math.sin(CA) + S.STRAW[2] * math.cos(CA))
CUP = [round(MOUTH[i] - STR[i], 3) for i in range(3)]
acc = lambda f, j, show, **kw: {"file": f, "joint": j, "show": show, **kw}
skin = cast.skin("#F0C3A0")
chars = {
    "noob": {**cast.noob([acc("/assets/night/cup.glb", "lsh", [T2, T3], **grip("lsh", SIP, CUP, [0, 51.0, 0]))]), "faceY": 0.12, "walk": {"phase": 0.45, "arm": 0.5}},
    "girl": {"outfit": "/assets/clothing/date_girl.png", "body": "female", "colors": skin, "face": GIRL["stare"], "walk": {"phase": 0.12, "hips": 0.14, "roll": 0.05},
             "accessories": [{"preset": "mediumHair", "show": [-1, T5], "wind": {"amp": .05, "rate": .8, "from": .3, "len": 1.6, "drape": [.65, .05], "t": [-1, T5]}}, {"preset": "mediumHairBed", "show": [T5, 99]}, {"preset": "phoneHandR", "show": [-1, T2]}]},
}
moves, A = [], []
mv = lambda c, t, pos, yaw=None, ease="quad", **kw: moves.append({"char": c, "t": round(t, 3), "pos": [round(float(v), 4) for v in pos], **({} if yaw is None else {"yaw": round(yaw, 4)}), "ease": ease, "faceDir": False, **kw})
act = lambda c, anim, s, e, fade=0.01, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
keys = lambda c, s, e, ks, br=0.6, **kw: act(c, "keys", s, e, breathe=br, keys=[{"ease": "quad", **k, "t": round(k["t"] - s, 3)} for k in ks], **kw)   # every limb eases quad in-out
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
FACEKEYS = ["eyeX", "eyeY", "mouthX", "mouthY", "pupilX", "pupilY"]
UP = ["headPitch", "headYaw", "headRoll", "lArmP", "lArmR", "lArmX", "lArmY", "lArmZ", "rArmP", "rArmR", "rArmX", "lean", "tilt", "twist", *FACEKEYS]
CAM2 = {"rArmP": 1.28, "rArmR": 1.45, "rArmX": 0.0}
CAM = {"rArmP": 1.50, "rArmR": 0.10, "rArmX": 0.10}                # his right arm, stretched out to the lens
STAND = {"plant": 1, "lLegP": 0.05, "rLegP": -0.06, "rLegR": 0.04}
E, W = 0.02, PI / 2                                                # W: they walk along +x

# ============================================================ 1: the street. Two speeds, 10 % apart; he is a bit ahead of her, she is on the kerb side
VN, VG = 5.5, 5.0
ZN, ZG = 2.0, -1.78                                               # the post stands at (0, LAMP_Z): her forehead meets its near edge
HX = -0.96                                                         # where she stands as she hits it
NX = 1.10                                                          # where he is then
T0 = -1.0
chars["noob"].update(position=[NX - VN * (T_HIT - T0), PAD, ZN], rotationY=W); chars["girl"].update(position=[HX - VG * (T_HIT - T0), PAD, ZG], rotationY=W)
mv("noob", T0, [NX - VN * (T_HIT - T0), PAD, ZN], W, "step"); T_BRK = T_HIT + 0.20; T_STOP = T_BRK + 0.36     # he hears it, one more step, then he stops
mv("noob", T_BRK, [NX + VN * 0.20, PAD, ZN], W, "linear"); NS = NX + VN * 0.20 + VN * 0.18; mv("noob", T_STOP, [NS, PAD, ZN], W, "out"); mv("noob", T2 - E, [NS, PAD, ZN], W)
mv("girl", T0, [HX - VG * (T_HIT - T0), PAD, ZG], W, "step"); mv("girl", T_HIT, [HX, PAD, ZG], W, "linear")
mv("girl", T_HIT + 0.20, [HX - 1.45, PAD, ZG + 0.02], W + 0.06, "out"); mv("girl", T_GO, [HX - 1.60, PAD, ZG + 0.60], W - 0.10)
ND = lambda lx, lz: [NS + lz, PAD, ZN - lx]                        # a place next to the noob: lx studs to his left, lz in front of him
PATH = [(-0.75, 0.38, W - 0.45), (0.55, 0.40, W + 0.02), (1.32, -0.90, W + 0.30), (2.15, -2.35, W + 0.40)]                            # round the post, between it and where he stopped, then out to his front
tt = [T_GO + 0.50, T_GO + 0.72, T_GO + 0.97, T_GO + 1.24]
for t, (x, z, y) in zip(tt, PATH): mv("girl", t, [x, PAD, z], y, "in" if t == tt[0] else "linear")
GS = ND(4.08, 0.72); mv("girl", T_STAND, GS, 0.25, "out"); mv("girl", T_LOOK + 0.10, GS, 0.25); GS2 = ND(2.95, 0.62); mv("girl", T_LOOK + 0.60, GS2, 0.20); mv("girl", T2 - E, GS2, 0.20)
PH = {"rArmP": 1.28, "rArmX": 0.36, "rArmR": 0.0, "lArmP": 1.05, "lArmR": 0.05, "lArmX": 0.0, "headPitch": 0.40, "headYaw": -0.20, "headRoll": 0.05}
keys("girl", T0, T_HIT + 0.02, [{"t": T0, **PH, "pupilX": -0.10, "pupilY": -0.10}, {"t": 0.10, "pupilX": -0.24}, {"t": 0.30, "headRoll": 0.02, "lArmP": 1.18}, {"t": 0.42, "pupilX": 0.06}, {"t": 0.55, "lArmP": 1.02, "headPitch": 0.43, "pupilX": 0.06}, {"t": 0.68, "pupilX": -0.26}, {"t": 0.80, "lArmP": 1.16}, {"t": 0.98, "pupilX": 0.04}, {"t": T_HIT, "headPitch": 0.34}], only=UP)
HOLD = {"lArmP": 2.50, "lArmR": 0.62, "lArmX": -0.12, "lArmY": 0.52}                     # her left hand on her forehead
keys("girl", T_HIT, T2, [
    {"t": T_HIT, **PH, "headPitch": 0.30, "lean": 0.05}, {"t": T_HIT + 0.08, "headPitch": -0.45, "lean": -0.20, "lArmP": 1.0, "lArmR": 0.35, "rArmP": 1.45, "rArmR": 0.25, "eyeY": 0.03, "mouthY": 0.02, "ease": "out"},
    {"t": T_HIT + 0.24, "headPitch": -0.25, "headYaw": 0.0, "headRoll": 0.14, "lean": -0.22, "lArmP": 1.6, "lArmR": 0.45, "rArmP": 0.9, "rArmX": 0.1, "mouthX": 0.10}, {"t": T_RUB, **HOLD, "headPitch": 0.30, "lean": 0.16, "rArmP": 0.45, "rArmR": 0.0, "headRoll": -0.12, "headYaw": -0.05, "mouthX": -0.06},
    {"t": T_RUB + 0.20, "lArmP": 2.60, "headRoll": 0.04, "headPitch": 0.34, "mouthX": 0.06}, {"t": T_GO + 0.14, "lArmP": 2.47, "headRoll": -0.10, "headPitch": 0.24, "mouthX": -0.05}, {"t": T_GO + 0.45, "rArmP": 0.10, "rArmX": 0.25, "lArmP": 2.58, "headRoll": 0.06, "lean": 0.12, "mouthX": 0.05},
    {"t": T_GO + 0.75, "lArmP": 2.47, "headRoll": -0.08, "headPitch": 0.14, "mouthX": -0.04}, {"t": T_GO + 1.05, "lArmP": 2.58, "headYaw": -0.25, "headRoll": 0.04, "mouthX": 0.04}, {"t": T_STAND, "lArmP": 2.48, "lean": 0.03, "headYaw": -0.25, "headPitch": 0.04, "headRoll": 0.08, "rArmP": 0.20, "rArmX": 0.0, "eyeY": 0, "mouthX": 0, "mouthY": 0},
    {"t": T_LOOK, "lArmP": 2.54, "headYaw": -0.38, "headRoll": 0.05, "eyeX": 0, "pupilX": 0.10, "pupilY": 0}, {"t": T_LOOK + 0.42, "lArmP": 0.10, "lArmR": 0.06, "lArmX": 0, "lArmY": 0, "rArmP": 0.08, "headYaw": -0.22, "pupilX": -0.42},
    {"t": T_LOOK + 0.70, "tilt": 0.11, "lean": 0.05, "headPitch": 0.0, "headYaw": -0.20, "headRoll": 0.06, "eyeX": -0.05, "mouthX": -0.10, "pupilX": -0.45}, {"t": 4.34, "pupilX": -0.45}, {"t": 4.48, "pupilX": -0.18, "pupilY": -0.05}, {"t": 4.72, "headRoll": 0.15, "tilt": 0.14, "eyeX": -0.06, "mouthX": -0.16, "pupilX": -0.50, "pupilY": 0.03}, {"t": T2, "headRoll": 0.12, "tilt": 0.15}], only=UP)
keys("noob", T0, T_HIT + 0.12, [{"t": T0, **CAM, "headYaw": 0.02, "headPitch": 0.0}, {"t": 0.35, "headYaw": 0.10}, {"t": 0.75, "headYaw": 0.02, "headPitch": 0.03}, {"t": T_HIT + 0.1, "headYaw": 0.04}], only=UP)
keys("noob", T_HIT + 0.10, T2, [
    {"t": T_HIT + 0.10, **CAM, "lArmR": 0.06, "lArmP": 0.05, "headYaw": 0.04}, {"t": T_STOP - 0.06}, {"t": T_STOP + 0.30, "headYaw": 1.02, "headPitch": 0.04, "eyeX": 0.16},
    {"t": T_GO + 0.45, **CAM}, {"t": T_STAND + 0.02, **CAM2, "headYaw": 0.62, "headPitch": 0.02, "eyeX": 0.10}, {"t": T_LOOK - 0.10, "headYaw": 0.60},
    {"t": T_LOOK + 0.32, "headYaw": -0.42, "headPitch": -0.06, "eyeX": 0, "mouthX": 0}, {"t": 4.15}, {"t": 4.42, "eyeX": 0.15}, {"t": 4.70, "eyeX": 0.15}, {"t": 4.92, "eyeX": -0.05, "headYaw": -0.46, "headPitch": -0.08}, {"t": T2}], only=UP, br=0.25)
face("noob", "decal_25", -1, T_BRK + 0.10); face("noob", "mindblown", T_BRK + 0.10, T_LOOK + 0.10); face("noob", "decal_25", T_LOOK + 0.10, 4.36); face("noob", "i_c_2_my_left", 4.36, 4.82); face("noob", "decal_25", 4.82, T2)
face("girl", GIRL["phone"], -1, T_HIT); face("girl", GIRL["ouch"], T_HIT, T_LOOK - 0.10); face("girl", GIRL["stare"], T_LOOK - 0.10, DUR + 1)


def place(t, t1, n, yn, g, yg):
    for c, p, y in (("noob", n, yn), ("girl", g, yg)):
        mv(c, t - E, p, y, "step"); mv(c, t1 - E, p, y)


# ============================================================ 2: his bubble tea; her face next to his
BZ = 3.0
place(T2, T3, [X2 - 0.50, PAD, BZ], 0.06, [X2 + 1.98, PAD, BZ - 1.66], -0.10)
NEXT = {**STAND, "rootY": 0.30, "tilt": 0.34, "lean": 0.26, "headPitch": -0.10, "headYaw": -0.34, "headRoll": -0.14, "eyeX": -0.04, "mouthX": -0.08, "pupilX": -0.45, "pupilY": 0.0, "rArmR": 0.02, "lArmR": 0.05}
keys("noob", T2 - E, T3, [
    {"t": T2 - E, **STAND, **CAM, **SIP, "headPitch": 0.05, "headYaw": -0.04}, {"t": 5.75, "headPitch": 0.02}, {"t": 6.10, "headPitch": 0.06}, {"t": 6.45, "headPitch": 0.04},
    {"t": 6.74, "lArmP": 0.90, "headPitch": -0.06}, {"t": 7.02, "headYaw": 0.34, "headPitch": -0.02, "eyeX": 0.14}, {"t": 7.40, "headYaw": 0.36}, {"t": 7.70, "headYaw": -0.14, "headPitch": -0.08, "eyeX": 0}, {"t": T3, "headYaw": -0.16}], br=0.3)
keys("girl", T2 - E, T3, [{"t": T2 - E, **NEXT}, {"t": 5.90, "pupilX": -0.45}, {"t": 6.02, "pupilX": -0.30, "pupilY": -0.18}, {"t": 6.2, "headRoll": -0.05, "lean": 0.28}, {"t": 6.50, "pupilX": -0.30}, {"t": 6.62, "pupilX": -0.55, "pupilY": 0.04}, {"t": 7.0, "headRoll": -0.14, "headYaw": -0.38, "eyeX": -0.04}, {"t": T3, "headRoll": -0.06, "lean": 0.29}])
face("noob", "flat", T2, 5.95); face("noob", "decal_25", 5.95, 6.86); face("noob", "i_c_2_my_left", 6.86, 7.52); face("noob", "decal_25", 7.52, T3)

# ============================================================ 3: the elevator
place(T3, T4, [X3 - 0.55, PAD, 1.30], 0.10, [X3 + 2.04, PAD, -0.36], -0.08)
keys("noob", T3 - E, T4, [{"t": T3 - E, **STAND, **CAM, "headYaw": -0.10, "headPitch": -0.10, "lArmR": 0.05, "lArmY": -0.22}, {"t": 8.9, "headPitch": -0.08}, {"t": 9.12, "headPitch": 0.02, "lArmY": -0.14, "eyeX": 0.05}, {"t": 9.40, "headPitch": -0.14, "headYaw": -0.20, "lArmY": -0.22, "mouthX": -0.12}, {"t": T4, "headPitch": -0.16, "headYaw": -0.24}], br=0.3)
keys("girl", T3 - E, T4, [{"t": T3 - E, **NEXT, "headRoll": -0.02}, {"t": 8.52, "pupilX": -0.45}, {"t": 8.64, "pupilX": 0.05}, {"t": 8.8, "headRoll": -0.10}, {"t": 8.92, "pupilX": 0.05}, {"t": 9.04, "pupilX": -0.52}, {"t": 9.5, "lean": 0.29, "headRoll": -0.02, "tilt": 0.37, "headYaw": -0.38, "eyeX": -0.04, "mouthX": -0.14}, {"t": T4, "lean": 0.30}])
face("noob", "decal_25", T3, 8.98); face("noob", "caught1", 8.98, T4)

# ============================================================ 4: she leans out of the bathroom
place(T4, T5, [X4 + 0.20, PAD, 1.30], 0.12, [X4 + 2.72, PAD, -0.38], -0.06)
keys("noob", T4 - E, T5, [{"t": T4 - E, **STAND, **CAM, "headYaw": -0.16, "headPitch": -0.10, "lArmR": 0.05, "lArmY": -0.22}, {"t": 11.2, "headPitch": -0.13, "headYaw": -0.20}, {"t": 11.55, "headPitch": -0.08, "headYaw": -0.02, "eyeX": 0.10}, {"t": 11.95, "headYaw": -0.24, "headPitch": -0.14, "eyeX": 0}, {"t": T5, "headYaw": -0.26}], br=0.3)
keys("girl", T4 - E, T5, [{"t": T4 - E, **NEXT, "tilt": 0.36, "headYaw": -0.34}, {"t": 11.0, "pupilX": -0.45}, {"t": 11.14, "pupilX": -0.56, "pupilY": 0.05}, {"t": 11.3, "tilt": 0.40, "headRoll": -0.02}, {"t": 11.60, "pupilX": -0.38, "pupilY": -0.10}, {"t": 11.74, "pupilX": -0.54, "pupilY": 0.03}, {"t": T5, "tilt": 0.41, "headRoll": 0.02}])
face("noob", "idk", T4, 11.44); face("noob", "i_c_2_my_left", 11.44, 11.78); face("noob", "idk", 11.78, T5)

# ============================================================ 5: in bed, his head in the hollow of the pillow; she is propped up next to him, her head by his
INC = 0.13                                                         # the pillow lifts his head: the whole R6 body lies on a slight slope, its lower end under the cover
NB = [X5 + S.PILLOW[0] + 1.6, S.BED_Y - 3 + 0.86, S.PILLOW[2]]
LIE = {"lean": -PI / 2 + INC, "headPitch": 0.16, "headYaw": -0.42, "lArmR": 0.0, "rArmR": 0.04, "lArmX": -0.72, "lArmP": 0.02, "rArmP": 0.02}
GB = [X5 - 2.30, S.BED_Y - 3 + 1.42, -1.28]; GB2 = [GB[0] - 0.30, GB[1] + 0.16, GB[2] + 0.24]                                 # GB2: she throws herself forward with the slap
GY = 0.30
PROP = {"tilt": 0.98, "headPitch": 0.02, "headYaw": -0.05, "headRoll": -0.55, "rArmX": 0.85, "rArmP": 0.3, "lArmP": 0.35, "lArmR": -0.05, "pupilX": -0.10, "pupilY": -0.22, "lLegP": 0.1}
mv("noob", T5 - E, NB, PI / 2, "step"); mv("girl", T5 - E, GB, GY, "step"); mv("girl", T_SLAP - 0.10, GB, GY); mv("girl", T_SLAP, GB2, GY, "in"); mv("girl", T_SLAP + 0.12, GB2, GY); mv("girl", T_SLAP + 0.5, GB, GY)
ks = [{"t": T5 - E, **LIE}, {"t": 12.9, "rootY": 0.025}, {"t": 13.5, "rootY": 0.0}, {"t": T_GRIN - 0.1, "rootY": 0.02, "headRoll": 0.0}, {"t": T_GRIN + 0.10, "rootY": 0.0, "headPitch": 0.08, "mouthX": -0.05}]
t, k = T_LAUGH, 0
while t < T_SLAP - 0.02:                                           # the laugh shakes him
    ks.append({"t": t, "headPitch": 0.28 if k % 2 else 0.08, "headYaw": -0.40 - 0.08 * (k % 2), "headRoll": 0.07 * (1 if k % 4 < 2 else -1), "lArmP": 0.02 + 0.18 * (k % 2), "rArmP": 0.02 + 0.14 * ((k + 1) % 2), "rootY": 0.06 * (k % 2), "mouthY": 0.015 * (k % 2)}); t += 0.095; k += 1
ks += [{"t": T_SLAP, "headYaw": -0.44, "headRoll": 0.0, "headPitch": 0.15, "mouthY": 0, "rootY": 0.02}, {"t": T_SLAP + 0.07, "headYaw": -0.98, "headRoll": -0.16, "headPitch": 0.10, "eyeX": -0.34, "mouthX": -0.50, "mouthY": -0.03, "rootY": -0.05, "ease": "out"}, {"t": T_SLAP + 0.20, "headYaw": -1.02, "headRoll": -0.10, "eyeX": -0.26, "mouthX": -0.40},
       {"t": T_SLAP + 0.52, "headYaw": -0.72, "headRoll": 0.0, "eyeX": -0.10, "mouthX": -0.16, "rootY": 0}, {"t": DUR + 1}]
keys("noob", T5 - E, DUR + 1, ks, br=0.25)
LN = {**LIE, "headYaw": -0.44, "headPitch": 0.15}; CHEEK = head(NB, PI / 2, LN, (0.34, 0.50, 0.66))                                 # his left cheek: where her palm lands
def swing(target, lean, twist, start, at=None):                             # arm + a bend of the body that bring her palm there
    q = lambda v: {**PROP, "lArmP": v[0], "lArmR": v[1], "lArmX": v[2], "lArmZ": v[5], "lean": v[3], "twist": v[4]}
    f = lambda v: float(np.sum((hand(at or GB, GY, q(v)) - target) ** 2) + .05 * v[2] ** 2 + .5 * (v[3] - lean) ** 2 + .3 * (v[4] - twist) ** 2 + .05 * v[5] ** 2)
    r = min((minimize(f, s0, method="Nelder-Mead", options={"maxiter": 6000, "maxfev": 9000}) for s0 in start), key=lambda o: o.fun); print("hand misses by", round(float(np.linalg.norm(hand(at or GB, GY, q(r.x)) - target)), 3), r.x.round(2))
    if abs(r.x[1]) > PI / 2: r.x[0], r.x[1] = PI - r.x[0], r.x[1] - math.copysign(PI, r.x[1])      # the same place, without a turn over the top
    return {k: round(float(v), 3) for k, v in q(r.x).items() if k in ("lArmP", "lArmR", "lArmX", "lArmZ", "lean", "twist")}


SL = swing(CHEEK + [-0.22, 0.44, 0.12], 0.45, -0.45, [(2.2, .1, -.3, .5, -.3, .3), (1.6, -.6, 0, .4, -.2, .3), (1.2, .4, 0, .4, -.4, .3)], GB2); WIND = swing(CHEEK + [1.1, 2.6, -1.0], 0.0, 0.20, [(2.4, .3, 0, 0, .2, 0), (1.8, .8, 0, 0, .2, 0)])
RST = {"lArmX": 0, "lArmZ": 0}
keys("girl", T5 - E, DUR + 1, [{"t": T5 - E, **PROP, **RST}, {"t": 12.85, "pupilX": -0.10}, {"t": 12.98, "pupilX": 0.16}, {"t": 13.1, "headRoll": -0.46, "headPitch": 0.05}, {"t": 13.40, "pupilX": 0.16}, {"t": 13.54, "pupilX": -0.14, "pupilY": -0.26}, {"t": 13.8, "headRoll": -0.58}, {"t": T_LAUGH + 0.06, "headRoll": -0.50}, {"t": T_LAUGH + 0.18, "headPitch": -0.06, "headRoll": -0.42},
    {"t": T_SLAP - 0.10, **WIND}, {"t": T_SLAP, **SL, "headPitch": -0.30, "headYaw": 0.0, "headRoll": -0.40, "ease": "in"}, {"t": T_SLAP + 0.16}, {"t": T_SLAP + 0.50, "lean": SL["lean"] - 0.12, "lArmP": SL["lArmP"] - 0.25, "lArmR": SL["lArmR"] + 0.20}, {"t": DUR + 1}], br=0.25)
face("noob", "mmm", T5, T_GRIN); face("noob", "decal_43", T_GRIN, T_LAUGH); face("noob", "openly", T_LAUGH, T_SLAP); face("noob", "decal_58", T_SLAP, DUR + 1); face("girl", GIRL["slap"], T_LAUGH, DUR + 1)

# ============================================================ light: PBR. One shadowed light from above per place, a photographed surrounding, lamps as point lights; no flat fill
WARM, NIGHT = "#FFC98E", ["#060A1A", "#1A2148"]
ENV = {1: "night_street", 2: "night_boba", 3: "night_lift", 4: "night_bath", 5: "night_bed"}
pbr = lambda k, **v: {"env": f"/assets/env/{ENV[k]}.env", **v}
LIGHT = {1: {"keyDir": [-0.16, -1, 0.34], "keyColor": "#FFD3A2", "glow": 0.45, "pbr": pbr(1, key=1.9, envIntensity=1.0, exposure=1.3)}, 2: {"keyDir": [0.20, -1, -0.50], "keyColor": "#FFD9AE", "pbr": pbr(2, key=1.7, envIntensity=1.0, exposure=1.3)},
         3: {"keyDir": [0.10, -1, -0.42], "keyColor": "#FFF1DC", "pbr": pbr(3, key=1.5, envIntensity=1.0, exposure=1.1)}, 4: {"keyDir": [0.14, -1, -0.45], "keyColor": "#FFE2BC", "pbr": pbr(4, key=1.5, envIntensity=1.0, exposure=1.1)}, 5: {"keyDir": [0.30, -1, -0.42], "keyColor": "#FFD2A0", "pbr": pbr(5, key=1.0, envIntensity=1.0, exposure=1.3)}}
pt = lambda x, y, z, c, i, r, t0, t1: {"pos": [round(x, 3), y, z], "color": c, "intensity": i, "range": r, "show": [round(t0, 3), round(t1, 3)]}
LIGHTS = [*[pt(x, S.LAMP_Y - 0.1, S.LAMP_Z + 1.75, WARM, 2.2, 26, -1, T2) for x in (0, -19)], pt(5.2, 4.6, 3.2, "#FFD9A8", 0.9, 11, -1, T2), pt(-10, 5.5, 2.6, "#FFE2BD", 0.9, 14, -1, T2), pt(-26, 7, -14, "#FFB6C8", 0.8, 30, -1, T2),
          pt(X2 - 0.2, 6.2, 0.2, "#FFE0B4", 1.3, 13, T2, T3), pt(X2 + 0.6, 5.6, 8.4, "#FFD9B0", 1.2, 12, T2, T3), pt(X2 + 6.2, S.LAMP_Y - 0.1, 0.65, WARM, 1.3, 20, T2, T3),
          pt(X3 - 1.9, 8.9, 1.4, "#FFF3E0", 1.1, 15, T3, T4), pt(X3 + 1.9, 8.9, 1.4, "#FFF3E0", 1.1, 15, T3, T4), pt(X3 + 0.9, 5.2, 5.4, "#FFF0DE", 2.0, 11, T3, T4),
          pt(X4 + 2.9, 9.4, -5.6, "#F4FAFF", 2.0, 17, T4, T5), pt(X4 - 1.5, 9.5, 3.5, "#FFD8A6", 1.2, 18, T4, T5), pt(X4 + 1.6, 5.2, 5.4, "#FFE4C4", 1.3, 11, T4, T5),
          pt(X5 - 7.2, 4.9, -2.8, "#FFB46A", 2.4, 17, T5, DUR + 1), pt(X5 - 3.2, 7.6, 5.2, "#FFC68C", 0.9, 13, T5, DUR + 1)]

# ============================================================ shots. In "selfie" shots pos / target are in the noob's own space (x = his left, z = in front of him)
bx = lambda i, x0, x1, y0, y1, z0, z1: {"id": i, "size": [x1 - x0, y1 - y0, z1 - z0], "pos": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]}   # solid places for --contacts
k_ = lambda t, pos, target, fov: {"t": round(t, 3), "pos": pos, "target": target, "fov": fov, "ease": "quad"}
shots = [
    {"start": 0, "selfie": "noob", "keys": [k_(0, [-0.95, 4.85, 3.2], [0.98, 4.15, 0], 78), k_(T_HIT, [-0.95, 4.85, 3.2], [0.92, 4.15, 0], 78), k_(T_STOP + 0.25, [-0.35, 4.90, 3.45], [0.72, 4.20, 0], 74), k_(T_GO + 0.45, [-0.45, 4.90, 3.45], [0.74, 4.20, 0], 74), k_(T_STAND, [-2.35, 4.85, 3.60], [1.72, 4.22, 0], 77), k_(T_LOOK + 0.7, [-2.55, 4.82, 3.30], [1.55, 4.30, 0], 67), k_(T2, [-2.50, 4.80, 3.20], [1.50, 4.32, 0], 64)], "light": LIGHT[1]},
    {"start": T2, "selfie": "noob", "keys": [k_(T2, [-0.55, 5.10, 4.0], [0.62, 4.42, 0], 59), k_(T3, [-0.50, 5.10, 3.8], [0.66, 4.45, 0], 57)], "light": LIGHT[2]},
    {"start": T3, "selfie": "noob", "keys": [k_(T3, [-0.60, 5.0, 3.9], [0.68, 4.36, 0], 57), k_(T4, [-0.55, 5.0, 3.65], [0.74, 4.40, 0], 55)], "light": LIGHT[3]},
    {"start": T4, "selfie": "noob", "keys": [k_(T4, [-0.70, 5.1, 4.0], [0.68, 4.36, 0], 57), k_(T5, [-0.64, 5.1, 3.75], [0.72, 4.40, 0], 55)], "light": LIGHT[4]},
    {"start": T5, "keys": [k_(T5, [X5 - 2.75, 7.6, 6.9], [X5 - 3.05, 3.55, 0.45], 40), k_(T_LAUGH, [X5 - 2.80, 7.45, 6.6], [X5 - 3.08, 3.62, 0.45], 39), k_(T_SLAP + 0.1, [X5 - 2.85, 7.45, 6.7], [X5 - 3.12, 3.82, 0.45], 42), k_(DUR, [X5 - 2.85, 7.4, 6.5], [X5 - 3.14, 3.80, 0.45], 42)], "light": LIGHT[5]},
]
shots = [{"type": "medium", "focus": "noob", "require": ["girl"], "move": "static", "handheld": 1.0, "follow": False, "pos": s["keys"][0]["pos"], "target": s["keys"][0]["target"], "fov": s["keys"][0]["fov"], "in": "cut", **s, "start": round(s["start"], 3)} for s in shots]

script = {
    "fps": 30, "duration": DUR, "title": "He tried his best \U0001F602", "titleSize": 58, "captions": False, "transitions": False, "autoFrame": False, "beatCuts": False, "ease": "quad", "sway": 0.04, "propSpecular": 0.03,
    "lighting": "skit", "mainCharacter": "noob", "talkFace": False, "characters": {k: {**v, "bob": False} for k, v in chars.items()}, "moves": sorted(moves, key=lambda m: m["t"]), "actions": A, "shots": shots, "lights": LIGHTS,
    "shakes": [{"t": T_HIT, "amp": 0.030, "len": 0.30}, {"t": T_SLAP, "amp": 0.020, "len": 0.28}],
    "pbr": {**pbr(1), "envIntensity": 1.0, "toneMapping": "aces", "exposure": 1.3, "contrast": 1.08, "key": 1.9, "hemi": 0, "fill": 0, "rim": 0, "maxLights": 6, "shadow": {"type": "pcf", "normalBias": .05, "bias": .002, "darkness": 0}, "mats": S.NMATS},
    "contactBoxes": [bx("post", -.21, .21, 1.9, 10, S.LAMP_Z - .21, S.LAMP_Z + .21), bx("post foot", -.36, .36, 0, 1.8, S.LAMP_Z - .36, S.LAMP_Z + .36), bx("bin", -10.1, -8.7, 0, 3, -3.2, -1.8), bx("lift wall", X3 - 4, X3 + 4, 0, 9, -3, -2.25), bx("bath wall", X4 - 9, X4 + 1.17, 0, 11, -1.85, -1.19), bx("bath wall right", X4 + 4.73, X4 + 9, 0, 11, -1.85, -1.19), bx("mattress", X5 - 4.9, X5 + 3, 1, S.BED_Y - .12, -3.3, 3.4)],
    "environment": {"sky": NIGHT, "ground": "#14172A", "groundY": -3}, "lightingOverrides": {"fog": [120, 420], "vignette": 1.2, "glow": 0.4, "grain": 0, "dof": {"fStop": 7, "focalLength": 50}}, "props": PROPS,
}
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(B, "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "sounds", "reference_audio.m4a"), "-af", f"apad,atrim=0:{DUR},afade=t=out:st={DUR - 0.35}:d=0.35", "-ar", "48000", os.path.join(B, "voice.wav")], check=True)
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| {DUR}s")
