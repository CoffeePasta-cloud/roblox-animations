"""Don't laugh: a girl walks along glued to her phone, hits a street pole, and from then on she watches the noob's face for a laugh: in the street, over his drink, in the
elevator, from the bathroom (a tissue under her nose), in bed. He holds on to the very end, then bursts out laughing and gets a hand in the face.
Cuts and beats follow the user's reference video second by second (its sound is sounds/reference_audio.m4a).

Run from the repo root:  python3 shorts/dont-laugh/build_script.py && scripts/render-parallel.sh shorts/dont-laugh
Her face: change GIRL (one entry per mood; the same picture for all of them is fine), then run both again."""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from grip import grip  # noqa: E402
from make_stare_props import STRAW  # noqa: E402
from sets import night_out as S  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI, PAD = math.pi, 0.04
# ============================================================ her face: PLACEHOLDERS until the user sends theirs (names in assets/faces/)
GIRL = {"phone": "lashes_pink", "ouch": "shy", "stare": "unamused", "slap": "unamused"}
# ============================================================ timing (s), from the reference
T_HIT = 1.12                                                       # her forehead meets the pole
T_RUB = T_HIT + 0.72                                               # a hand on the forehead, turning to him
T_LOOK = 2.95                                                      # hand down: did he laugh? he looks ahead
T_LEAN = 3.30                                                      # she leans in and stares
T2, T3, T4, T5 = 5.30, 7.967, 10.40, 12.333                        # cuts: drink, elevator, bathroom, bed
T_GRIN = 14.03                                                     # the music stops: his mouth goes
T_LAUGH = 14.30                                                    # he laughs
T_SLAP = 14.68                                                     # her hand lands on his face
DUR = 15.5
X2, X3, X4, X5 = 42.0, 200.0, 300.0, 400.0                         # the places, side by side (2 is further down the same street)

PROPS, LIGHTS, LIGHT = [], [], {}
for n, (p, a) in {1: S.street(0), 3: S.lift(X3), 4: S.bathroom(X4), 5: S.bedroom(X5)}.items():
    PROPS += p; LIGHTS += a["lights"]; LIGHT[n] = a["light"]
# ------------------------------------------------------------ the pole
WALK, V = 1.20, 2.7                                                # direction they walk in (yaw), studs/s
D = (math.sin(WALK), math.cos(WALK))
GH = (0.75, -0.3)                                                  # where she stands as she hits it
POLE = (GH[0] + 1.40 * D[0], GH[1] + 1.40 * D[1])
PROPS += [{"size": [0.84, 15, 0.84], "pos": [round(POLE[0], 3), 7.5, round(POLE[1], 3)], "color": "#B9AD97", "shape": "cylinder"},
          {"size": [0.96, 0.4, 0.96], "pos": [round(POLE[0], 3), 0.2, round(POLE[1], 3)], "color": "#8F8674", "shape": "cylinder"},
          *[{"size": [0.88, h, 0.88], "pos": [round(POLE[0], 3), y, round(POLE[1], 3)], "color": c, "shape": "cylinder", "noContact": True} for y, h, c in ((2.4, 0.9, "#E8B93A"), (6.2, 0.09, "#6F685B"), (6.9, 0.09, "#6F685B"))]]
print(f"[z-fight] {len(zfight_check([p for p in PROPS if 'model' not in p and 'decal' not in p and p.get('shape') != 'sphere']))} pairs, {len(PROPS)} props")

# ============================================================ cast
SIP = {"rArmP": 1.12, "rArmX": 0.62, "rArmR": -0.10, "rArmZ": 0.1}                       # the arm with the cup at his mouth
MOUTH = [0.05, 4.22, 0.68]
CUP = [round(MOUTH[i] - STRAW[i], 3) for i in range(3)]
acc = lambda f, j, show, **kw: {"file": f"/assets/accessories/{f}.glb", "joint": j, "show": show, **kw}
chars = {
    "noob": {**cast.noob([acc("bubble_tea", "rsh", [T2, T3], **grip("rsh", SIP, CUP))]), "faceY": 0.12},
    "girl": {**cast.friend_mia([{"preset": "phoneHandR", "show": [-1, T2]},
                                acc("bump", "neck", [T_HIT, DUR + 1], at=[-0.24, 0.93, 0.50], q=[0, 0, 0, 1]),
                                acc("nose_tissue", "neck", [T4, T5], scale=0.8, at=[0, 0.40, 0.61], q=[0, 0, 0, 1])]), "face": GIRL["stare"]},
}
moves, A = [], []
mv = lambda c, t, pos, yaw=None, ease="quad", **kw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 4) for v in pos], **({} if yaw is None else {"yaw": round(yaw, 4)}), "ease": ease, "faceDir": False, **kw})
act = lambda c, anim, s, e, fade=0.01, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
keys = lambda c, s, e, ks, br=0.6, **kw: act(c, "keys", s, e, breathe=br, keys=[{**k, "t": round(k["t"] - s, 3)} for k in ks], **kw)
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
Q, O = {"ease": "quad"}, {"ease": "outBack"}
back = lambda p, s: [p[0] - s * D[0], PAD, p[1] - s * D[1]]        # s studs earlier on the walk
UP = ["headPitch", "headYaw", "headRoll", "lArmP", "lArmR", "lArmX", "rArmP", "rArmR", "rArmX", "lean", "tilt", "twist"]
T0 = -1.0; DIST = V * (T_HIT - T0)

# ============================================================ 1: the street
N1, N1B = (-1.60, 2.15), (-1.58, 3.40)
G1 = (1.50, 1.80)                                                  # where she ends up, in front of the pole
chars["noob"].update(position=back(N1, DIST), rotationY=WALK); chars["girl"].update(position=back(GH, DIST), rotationY=WALK)
mv("girl", T0, back(GH, DIST), WALK, "step"); mv("girl", T_HIT, [GH[0], PAD, GH[1]], WALK, "linear")
mv("girl", T_HIT + 0.20, back(GH, 0.42), WALK - 0.1, "out"); mv("girl", T_HIT + 0.38, back(GH, 0.45), WALK - 0.35); mv("girl", T_HIT + 0.68, [0.25, PAD, 1.30], 0.45); mv("girl", T_HIT + 1.10, [G1[0], PAD, G1[1]], -0.30)
mv("girl", T_LOOK, [G1[0], PAD, G1[1]], -0.30); mv("girl", T_LEAN + 0.35, [G1[0] - 0.20, PAD, G1[1] + 0.05], -0.40); mv("girl", T2 - 0.02, [G1[0] - 0.20, PAD, G1[1] + 0.05], -0.40)
mv("noob", T0, back(N1, DIST), WALK, "step"); mv("noob", T_HIT + 0.08, [N1[0] + 0.08 * V * D[0], PAD, N1[1] + 0.08 * V * D[1]], WALK, "linear")
mv("noob", T_HIT + 0.35, [N1B[0], PAD, N1B[1]], 0.38, "out"); mv("noob", T_LOOK - 0.25, [N1B[0], PAD, N1B[1]], 0.38); mv("noob", T_LOOK + 0.20, [N1B[0], PAD, N1B[1]], 0.32); mv("noob", T2 - 0.02, [N1B[0], PAD, N1B[1]], 0.32)
PH = {"rArmP": 1.28, "rArmX": 0.22, "rArmR": 0.0, "lArmP": 1.05, "lArmR": 0.05, "lArmX": 0.0, "headPitch": 0.40, "headYaw": -0.20, "headRoll": 0.05}
keys("girl", T0, T_HIT + 0.02, [{"t": T0, **PH}, {"t": 0.35, "headRoll": 0.02, "lArmP": 1.16}, {"t": 0.6, "lArmP": 1.02, "headPitch": 0.43}, {"t": 0.85, "lArmP": 1.15}, {"t": T_HIT, "headPitch": 0.36}], only=UP)
STAND = {"plant": 1, "lLegP": 0.05, "rLegP": -0.06, "rLegR": 0.04}
keys("girl", T_HIT, T2, [
    {"t": T_HIT, **STAND, **PH, "headPitch": 0.30, "lean": 0.05}, {"t": T_HIT + 0.07, "headPitch": -0.42, "lean": -0.20, "lArmP": 1.0, "lArmR": 0.35, "rArmP": 1.45, "rArmR": 0.25, "ease": "out"},
    {"t": T_HIT + 0.22, "headPitch": -0.30, "headYaw": 0.0, "headRoll": 0.12, "lean": -0.24, "lArmP": 0.8, "lArmR": 0.25, "rArmP": 1.0}, {"t": T_HIT + 0.36, "lArmP": 2.45, "lArmR": 0.55, "lArmX": -0.45, "lArmY": 0.45, "rArmP": 0.35, "rArmR": 0.0, "lean": -0.02}, {"t": T_RUB, "headPitch": 0.30, "lean": 0.16, "lArmP": 2.50, "lArmR": 0.62, "lArmX": -0.12, "lArmY": 0.52, "rArmP": 0.10, "rArmR": 0.06, "headRoll": -0.10, "headYaw": -0.05, **Q},
    {"t": T_RUB + 0.20, "lArmP": 2.58, "headRoll": -0.02}, {"t": T_RUB + 0.38, "lArmP": 2.46, "headPitch": 0.18, "headRoll": -0.10}, {"t": T_RUB + 0.58, "lArmP": 2.58, "headPitch": 0.10, "headYaw": -0.30, "headRoll": 0.02},
    {"t": T_RUB + 0.72, "lArmP": 2.47, "headPitch": 0.02, "lean": 0.06, "headYaw": -0.40}, {"t": T_RUB + 0.86, "lArmP": 2.55, "headRoll": 0.08}, {"t": T_LOOK, "lArmP": 2.45, "headYaw": -0.45, "headPitch": -0.02},
    {"t": T_LOOK + 0.35, "lArmP": 0.12, "lArmR": 0.07, "lArmX": 0, "lArmY": 0, "rArmP": 0.06, "headYaw": -0.35, **Q}, {"t": T_LEAN + 0.45, "lean": 0.20, "twist": -0.18, "tilt": 0.10, "headPitch": -0.16, "headYaw": -0.12, "headRoll": 0.12, **Q},
    {"t": 4.25, "headRoll": 0.05, "lean": 0.22}, {"t": 4.65, "headRoll": 0.16, "lean": 0.27, "headYaw": -0.20, **Q}, {"t": T2, "headRoll": 0.12, "lean": 0.28}])
keys("noob", T0, T_HIT + 0.12, [{"t": T0, "headYaw": -0.45, "headPitch": -0.04}, {"t": 0.6, "headYaw": -0.38}, {"t": T_HIT + 0.1, "headYaw": -0.35}], only=["headPitch", "headYaw", "headRoll"])
keys("noob", T_HIT + 0.10, T2, [
    {"t": T_HIT + 0.10, **STAND, "headYaw": -0.35, "headPitch": -0.04, "lArmR": 0.05, "rArmR": 0.07, "lArmP": 0.1}, {"t": T_HIT + 0.32, "headYaw": 0.78, "headPitch": 0.05, "lean": 0.04, **O}, {"t": T_LOOK - 0.35, "headYaw": 0.84, "headPitch": 0.08},
    {"t": T_LOOK + 0.10, "headYaw": -0.22, "headPitch": -0.10, "lArmP": 0.03, "lean": 0, **Q}, {"t": 3.95, "headPitch": -0.08}, {"t": 4.20, "headPitch": 0.05, "lArmY": 0.05, "rArmY": 0.05}, {"t": 4.50, "headPitch": -0.11, "headYaw": -0.28, "lArmY": 0, "rArmY": 0}, {"t": T2, "headYaw": -0.30, "headPitch": -0.10}])
face("noob", "decal_25", -1, T_HIT + 0.10); face("noob", "mindblown", T_HIT + 0.10, T_LOOK - 0.12); face("noob", "decal_25", T_LOOK - 0.12, 4.18); face("noob", "i_c_2_my_left", 4.18, 4.62); face("noob", "decal_25", 4.62, T2)
face("girl", GIRL["phone"], -1, T_HIT); face("girl", GIRL["ouch"], T_HIT, T_RUB + 0.72); face("girl", GIRL["stare"], T_RUB + 0.72, DUR + 1)

# ============================================================ 2: his drink
E = 0.02


def place(t, t1, n, yn, g, yg):
    for c, p, y in (("noob", n, yn), ("girl", g, yg)):
        mv(c, t - E, p, y, "step"); mv(c, t1 - 0.02, p, y)


place(T2, T3, [X2 - 1.05, PAD, 2.5], 0.30, [X2 + 1.35, PAD, 0.95], -0.35)
keys("noob", T2 - E, T3, [
    {"t": T2 - E, **STAND, **SIP, "headPitch": 0.06, "headYaw": -0.06, "lArmR": 0.05}, {"t": 5.75, "headPitch": 0.03}, {"t": 6.10, "headPitch": 0.07}, {"t": 6.45, "headPitch": 0.05},
    {"t": 6.72, "rArmP": 0.84, "headPitch": -0.06, **Q}, {"t": 7.00, "headYaw": 0.52, "headPitch": -0.02, **Q}, {"t": 7.38, "headYaw": 0.55}, {"t": 7.68, "headYaw": -0.14, "headPitch": -0.10, **Q}, {"t": T3, "headYaw": -0.16}])
keys("girl", T2 - E, T3, [{"t": T2 - E, **STAND, "lean": 0.24, "twist": -0.18, "tilt": 0.12, "headPitch": -0.10, "headYaw": -0.15, "headRoll": 0.08}, {"t": 6.3, "headRoll": 0.14, "lean": 0.28}, {"t": 7.1, "headRoll": 0.05, "headYaw": -0.22}, {"t": T3, "headRoll": 0.10, "lean": 0.30}])
face("noob", "flat", T2, 5.95); face("noob", "decal_25", 5.95, 6.80); face("noob", "i_c_2_my_left", 6.80, 7.50); face("noob", "decal_25", 7.50, T3)

# ============================================================ 3: the elevator
place(T3, T4, [X3 - 1.10, PAD, 1.3], 0.34, [X3 + 1.30, PAD, -0.25], -0.38)
keys("noob", T3 - E, T4, [{"t": T3 - E, **STAND, "headYaw": -0.14, "headPitch": -0.16, "lArmR": 0.05, "rArmR": 0.06}, {"t": 8.9, "headPitch": -0.13}, {"t": 9.12, "headPitch": 0.0, "lArmY": 0.07, "rArmY": 0.07}, {"t": 9.40, "headPitch": -0.20, "headYaw": -0.26, "lArmY": 0, "rArmY": 0}, {"t": T4, "headPitch": -0.22, "headYaw": -0.30}])
keys("girl", T3 - E, T4, [{"t": T3 - E, **STAND, "lean": 0.16, "twist": -0.18, "tilt": 0.10, "headPitch": -0.20, "headYaw": -0.12, "headRoll": 0.10}, {"t": 8.8, "headRoll": 0.02}, {"t": 9.5, "lean": 0.28, "headRoll": 0.20, "tilt": 0.15, "headYaw": -0.20, **Q}, {"t": T4, "lean": 0.30}])
face("noob", "decal_25", T3, 8.95); face("noob", "caught1", 8.95, T4)

# ============================================================ 4: the bathroom door, a tissue under her nose
place(T4, T5, [X4 - 1.30, PAD, 1.6], 0.45, [X4 + 1.75, PAD, -3.2], -0.22)
keys("noob", T4 - E, T5, [{"t": T4 - E, **STAND, "headYaw": -0.20, "headPitch": -0.16, "lArmR": 0.05, "rArmR": 0.06}, {"t": 11.2, "headPitch": -0.19, "headYaw": -0.26}, {"t": 11.55, "headPitch": -0.14, "headYaw": -0.05, **Q}, {"t": 11.95, "headYaw": -0.30, "headPitch": -0.20, **Q}, {"t": T5, "headYaw": -0.32}])
keys("girl", T4 - E, T5, [{"t": T4 - E, **STAND, "tilt": 0.20, "lean": 0.16, "headYaw": -0.12, "headPitch": 0.05, "headRoll": 0.14, "lArmR": 0.06}, {"t": 11.3, "tilt": 0.25, "headRoll": 0.20}, {"t": T5, "tilt": 0.27, "headRoll": 0.24}])
face("noob", "idk", T4, 11.40); face("noob", "i_c_2_my_left", 11.40, 11.75); face("noob", "idk", 11.75, T5)

# ============================================================ 5: in bed: he "sleeps", she hangs over him
HX, HZ = X5 - 0.55, 1.30                                           # his feet-to-head line is along -x; his hips
LIE = {"lean": -PI / 2 + 0.02, "rootY": -2.0, "headPitch": 0.36, "headYaw": -0.55, "lArmR": 0.12, "rArmR": 0.12, "lArmP": 0.05, "rArmP": 0.05}
GX, GZ = X5 - 2.45, -1.25
place(T5, DUR + 1, [HX, S.BED_Y - 0.36, HZ], PI / 2, [GX, S.BED_Y - 1.5, GZ], -0.10)
ks = [{"t": T5 - E, **LIE}, {"t": 12.9, "rootY": -1.97}, {"t": 13.5, "rootY": -2.0}, {"t": T_GRIN - 0.1, "rootY": -1.98, "headRoll": 0.0}, {"t": T_GRIN + 0.10, "rootY": -2.0, "headPitch": 0.18}]
t, k = T_LAUGH, 0
while t < DUR:                                                     # the laugh shakes him
    hit = t > T_SLAP
    ks.append({"t": t, "headPitch": (0.44 if k % 2 else 0.24) + (0.06 if hit else 0), "headYaw": -0.50 - 0.10 * (k % 2) + (-0.45 if T_SLAP < t < T_SLAP + 0.35 else 0), "headRoll": 0.08 * (1 if k % 4 < 2 else -1), "lArmP": 0.05 + 0.22 * (k % 2), "rArmP": 0.05 + 0.15 * ((k + 1) % 2), "rootY": -2.0 + 0.07 * (k % 2)}); t += 0.095; k += 1
keys("noob", T5 - E, DUR + 1, ks, br=0.3)
KNEEL = {"lLegP": -PI / 2, "rLegP": -PI / 2, "lean": 0.40, "headPitch": 0.12, "headYaw": -0.18, "headRoll": -0.04, "lArmP": 0.25, "rArmP": 0.25, "lArmR": 0.30, "rArmR": 0.05}
keys("girl", T5 - E, DUR + 1, [{"t": T5 - E, **KNEEL}, {"t": 13.2, "lean": 0.50, "headRoll": -0.12}, {"t": T_GRIN + 0.12, "lean": 0.52, "headRoll": -0.10}, {"t": T_LAUGH + 0.10, "lean": 0.30, "headPitch": 0.10, "headRoll": 0.05, **Q},
    {"t": T_SLAP - 0.12, "lArmP": 1.9, "lArmR": 0.85, "twist": 0.35, "lean": 0.24, **Q}, {"t": T_SLAP, "lArmP": 1.92, "lArmR": -0.05, "lArmZ": 0.35, "twist": -0.58, "lean": 0.62, "headYaw": 0.50, "headPitch": 0.0, "ease": "in"}, {"t": T_SLAP + 0.10, "twist": -0.62, "lArmP": 1.98, "ease": "out"}, {"t": T_SLAP + 0.42, "twist": -0.25, "lArmP": 2.25, "lArmR": 0.35, "lean": 0.42, "headYaw": 0.15, **Q}, {"t": DUR + 1}], br=0.3)
face("noob", "mmm", T5, T_GRIN); face("noob", "decal_43", T_GRIN, T_LAUGH); face("noob", "openly", T_LAUGH, DUR + 1); face("girl", GIRL["slap"], T_LAUGH, DUR + 1)

# ============================================================ shots
c1, tr = (0.35, 4.1, 13.4), V * T_HIT
shots = [
    {"start": 0, "focus": "noob", "require": ["girl"], "pos": [c1[0] - tr * D[0], c1[1], c1[2] - tr * D[1]], "target": [0.05 - tr * D[0], 4.0, 0.8 - tr * D[1]], "endPos": list(c1), "endTarget": [0.05, 4.0, 0.8], "fov": 50, "moveT": [0, T_HIT + 0.04], "moveEase": "linear", "light": LIGHT[1]},
    {"start": T_LEAN - 0.45, "focus": "noob", "require": ["girl"], "pos": list(c1), "target": [0.05, 4.0, 0.8], "fov": 50, "endPos": [0.15, 3.9, 12.4], "endTarget": [0.0, 4.2, 1.2], "endFov": 46, "moveT": [T_LEAN - 0.45, T_LEAN + 0.55], "moveEase": "quad", "in": "cut"},
    {"start": T2, "focus": "noob", "require": ["girl"], "pos": [X2 + 0.2, 3.8, 12.0], "target": [X2 + 0.0, 4.1, 1.2], "fov": 45, "endPos": [X2 + 0.1, 3.8, 11.5], "moveEase": "linear", "in": "cut"},
    {"start": T3, "focus": "noob", "require": ["girl"], "pos": [X3 + 0.2, 3.6, 10.9], "target": [X3 + 0.0, 4.2, 0], "fov": 45, "endPos": [X3 + 0.1, 3.6, 10.4], "moveEase": "linear", "in": "cut", "light": LIGHT[3]},
    {"start": T4, "focus": "noob", "require": ["girl"], "pos": [X4 - 0.3, 3.9, 11.6], "target": [X4 - 0.05, 4.2, 0.0], "fov": 44, "endPos": [X4 - 0.25, 3.9, 11.1], "moveEase": "linear", "in": "cut", "light": LIGHT[4]},
    {"start": T5, "focus": "noob", "require": ["girl"], "pos": [X5 - 2.1, 6.3, 8.0], "target": [X5 - 2.5, 3.6, -0.4], "fov": 46, "endPos": [X5 - 2.15, 6.15, 7.6], "moveEase": "linear", "in": "cut", "light": LIGHT[5]},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.45, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]

script = {
    "fps": 30, "duration": DUR, "title": "He tried his best \U0001F602", "titleSize": 58, "captions": False, "transitions": False, "autoFrame": False, "beatCuts": False, "ease": "quad", "sway": 0.04, "propSpecular": 0.03,
    "lighting": "skit", "mainCharacter": "noob", "talkFace": False, "characters": {k: {**v, "bob": False} for k, v in chars.items()}, "moves": sorted(moves, key=lambda m: m["t"]), "actions": A, "shots": shots, "lights": LIGHTS,
    "shakes": [{"t": T_HIT, "amp": 0.035, "len": 0.30}, {"t": T_SLAP, "amp": 0.022, "len": 0.25}],
    "environment": {"sky": S.NIGHT["sky"], "ground": "#2B2C36", "groundY": -1.5}, "lightingOverrides": {"fog": [70, 260], "vignette": 1.3, "dof": {"fStop": 9, "focalLength": 50}}, "props": PROPS,
}
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(B, "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "sounds", "reference_audio.m4a"), "-af", f"apad,atrim=0:{DUR},afade=t=out:st={DUR - 0.35}:d=0.35", "-ar", "48000", os.path.join(B, "voice.wav")], check=True)
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| {DUR}s")
