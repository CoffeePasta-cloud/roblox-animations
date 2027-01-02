"""Friends only: the noob is joking with his friends in an empty grassy field, a guest joins, everyone looks at him, and the friend in the red cap tells the noob with his head to take care of him. The noob walks up to him, stops, and only then talks:
"Sorry, guest. We playing friends only. I have to kick you." The guest says nothing for 2 s, then
the user's recording (safe_chat.mp4, cut by make_clip.py): a cursor clicks "Friend" in the old safe chat. "Friend" (echo screen). "Don't make this more difficult..."

Run from the repo root:  .venv/bin/python shorts/friends-only/build_script.py && scripts/render-parallel.sh shorts/friends-only
Voices: ElevenLabs eleven_v4, see sounds/README.md. This script also mixes build/voice.wav."""
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from sets.grass_field import field  # noqa: E402
from zfight import zfight_check  # noqa: E402
sys.path.insert(0, HERE)
from make_clip import CLICKS, LENGTH  # noqa: E402
import make_kick_clip as KICK  # noqa: E402

PI, PAD, SR = math.pi, 0.04, 48000
# ============================================================ timing (s)
T_CHAT = 0.25                                                      # noob_chat.mp3 starts ("Bro, and then I fell off the map again!")
T_LAUGH = T_CHAT + 2.15                                            # the friends burst out laughing
T_B = T_LAUGH + 0.05                                               # cut: the friends laughing
T_C = T_B + 1.55                                                   # cut: the empty field ...
T_POP = T_C + 0.40; T_LAND = T_POP + 0.42                          #   ... the guest is there, in the air, and drops
LOOK = 0.75                                                        # a head turn: slow, quad in-out
T_D = T_C + 1.95; T_STARE = T_D + 0.25                             # cut: the group; the laughing dies, every head turns to him (short: the user doesn't want a long look at people)
T_R = T_STARE + LOOK + 0.65                                        # cut: over the noob's shoulder, the friend in the red cap: looks at the guest ...
T_TELL = T_R + 0.35                                                #   ... turns to the noob, tosses his head at the guest ("go handle him"), nods: only his head moves
T_E = T_R + 2.25                                                   # cut: the noob walks to the guest: no sigh, not a word
T_WALK = T_E - 0.03; T_ARR = T_WALK + 2.30                         #   (he is already a second into the walk when the shot starts)
T_E2 = T_E + 1.25                                                  # cut: from the side, he walks up to the guest and stops
T_S = T_ARR + 0.25                                                 # cut: only now he talks: "Sorry, guest"
T_KICK = T_S - 1.05                                                #   noob_kick.mp3: [its first sigh is not used] "Sorry, guest", "We playing friends only", sigh, "I have to kick you"
T_F = T_KICK + 2.95                                                # cut: over the guest's shoulder, "We playing friends only"
T_G = T_KICK + 4.86                                                # cut: the noob's face, long sigh, "I have to kick you"
T_H = T_KICK + 7.00                                                # cut: the guest, silent for exactly 2 s ...
T_CLIP = T_H + 2.00                                                #   ... here the recording goes in ...
T_FR = T_CLIP + 0.50                                               #   ... back on the guest, half a second of nothing, then "Friend" + echo screen
EVERY, COUNT, ECHO = 0.46, 6, 1.05                                 #   an echo every EVERY s; each copy of the picture lives ECHO s
T_I = T_FR + (COUNT - 1) * EVERY + ECHO - 0.10                     # cut: the noob again
T_DIFF = T_I + 0.35                                                #   noob_difficult.mp3: soft and conflicted, no sigh; his voice catches before "difficult..."
DUR = round(T_DIFF + 2.50 + 0.60, 2)

PROPS, FIELD = field()
print(f"[z-fight] {len(zfight_check([p for p in PROPS if 'model' not in p]))} pairs, {len(PROPS)} props")

# ============================================================ cast
OFF = [300.0, 0, 300.0]
common = {"bob": False}
HOME = {"noob": ([-2.5, PAD, 0.5], 0.85), "red": ([2.55, PAD, 0.0], -0.80), "mia": ([1.15, PAD, -3.4], -0.25), "max": ([-1.3, PAD, -3.8], 0.30)}
GUEST, YG = [0.0, PAD, 13.0], PI
chars = {
    "noob": {**cast.noob(), **common, "faceY": 0.12},
    "red": {**cast.friend_red(), **common}, "mia": {**cast.friend_mia(), **common}, "max": {**cast.friend_max(), **common},
    "guest": {**cast.guest(), **common, "position": OFF, "rotationY": YG, "autoWalk": False},
}
for c, (p, y) in HOME.items():
    chars[c].update(position=p, rotationY=y)
moves, A = [], []
mv = lambda c, t, pos, yaw=None, ease="quad", **kw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 4) for v in pos], **({} if yaw is None else {"yaw": round(yaw, 4)}), "ease": ease, **kw})
act = lambda c, anim, s, e, fade=0.2, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
keys = lambda c, s, e, ks, fade=0.01, br=1.0, **kw: act(c, "keys", s, e, fade, breathe=br, keys=[{**k, "t": round(k["t"] - s, 3)} for k in ks], **kw)
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})

# standing: each arm and leg has its own angle (never a mirror image); "plant": the feet stay, only the body above the waist moves
REST = {"noob": {"lArmR": 0.05, "rArmR": 0.10, "lArmP": 0.10, "rArmP": -0.07, "lLegP": 0.07, "rLegP": -0.05, "rLegR": 0.06, "tilt": 0.02, "plant": 1},
        "red": {"lArmR": 0.12, "rArmR": 0.06, "lArmP": -0.08, "rArmP": 0.12, "lLegP": -0.06, "rLegP": 0.07, "lLegR": 0.06, "tilt": -0.03, "plant": 1},
        "mia": {"lArmR": 0.04, "rArmR": 0.07, "lArmP": 0.14, "rArmP": 0.05, "lLegP": 0.05, "rLegP": -0.03, "tilt": 0.03, "plant": 1},
        "max": {"lArmR": 0.08, "rArmR": 0.04, "lArmP": 0.04, "rArmP": 0.16, "lLegP": -0.03, "rLegP": 0.06, "rLegR": 0.05, "tilt": -0.02, "plant": 1},
        "guest": {"lArmR": 0.06, "rArmR": 0.04, "lArmP": -0.05, "rArmP": 0.06, "lLegP": -0.04, "rLegP": 0.05, "lLegR": 0.04, "plant": 1}}



def gaze(ch, at, tw=0.0, most=1.15):
    """Head yaw (and body twist `tw`) that makes `ch`, standing at home, look at the person `at`. Never further than `most` off the camera (+z), or the face is lost."""
    (x, _, z), y = HOME[ch]; ax, _, az = HOME[at][0] if at in HOME else GUEST
    h = max(-most, min(most, math.atan2(ax - x, az - z)))
    return {"headYaw": round(h - y - tw, 3), "twist": tw}


Q = {"ease": "quad"}
# ============================================================ 1: the noob tells his story with his hands, the friends listen
N = REST["noob"]; c = T_CHAT
keys("noob", -1, T_WALK + 0.02, [
    {"t": -1, **N, "lArmP": 0.95, "lArmR": 0.25, "rArmP": 0.70, "rArmR": 0.10, "headYaw": 0.10}, {"t": c, "lArmP": 1.05, "headPitch": -0.04},
    {"t": c + 0.35, "lArmP": 1.55, "lArmR": 0.55, "rArmP": 0.85, "rArmR": 0.40, "headPitch": -0.12, "headRoll": 0.08, "lean": -0.05},      # "Bro!"
    {"t": c + 0.72, "lArmP": 0.90, "lArmR": 0.20, "rArmP": 0.80, "rArmR": 0.10, "headPitch": 0.02, "headRoll": -0.03, "lean": 0.05, "headYaw": -0.25},
    {"t": c + 1.08, "lArmP": 2.35, "lArmR": 0.30, "rArmP": 0.45, "rArmR": 0.12, "headPitch": -0.14, "headYaw": 0.05, "twist": 0.06},                         # "and then I ..." a hand up high
    {"t": c + 1.42, "lArmP": 0.45, "lArmR": 0.15, "headPitch": 0.24, "lean": 0.14, "twist": -0.05, "ease": "in"},                             # "... fell off": it drops
    {"t": c + 1.85, "lArmP": 1.10, "lArmR": 0.75, "rArmP": 0.75, "rArmR": 0.62, "headPitch": -0.10, "lean": -0.04, "headRoll": 0.10},         # "the map again!": palms out
    {"t": c + 2.35, "lArmR": 0.62, "rArmR": 0.74, "headRoll": -0.07}, {"t": c + 2.8, "lArmP": 0.5, "rArmP": 0.35, "lArmR": 0.2, "rArmR": 0.3, "headPitch": 0.05, "lean": 0.06},
    {"t": T_C, **N, "headPitch": 0, "headRoll": 0.04, "lean": 0, "twist": 0, "headYaw": 0.05}, {"t": T_STARE, "headYaw": 0.08},
    {"t": T_STARE + LOOK, **gaze("noob", "guest", -0.15), "headPitch": -0.03, "headRoll": -0.04, **Q}, {"t": T_TELL - 0.05, "headPitch": 0.0}, {"t": T_TELL + 0.50, **gaze("noob", "red", 0.25, 2), "headRoll": 0.04, **Q}, {"t": T_E, "headPitch": 0.02}], fadeOut=0.35)
LISTEN = {"red": (0.0, 0.16, 0.06), "mia": (0.35, -0.10, 0.05), "max": (0.7, 0.10, 0.07)}


def laugh(ch, s, e, lean, rate, arms, roll):
    """Laughing: thrown back first, then bent over and shaking, each at their own rate; the feet stay put."""
    r, ks = REST[ch], []; ks.append({"t": s, **r}); ks.append({"t": s + 0.28, **arms, "lean": -0.16, "headPitch": -0.30, "headRoll": roll})
    t, k = s + 0.62, 0
    while t < e:
        b = lean * (0.55 + 0.45 * math.sin(1.3 * (t - s))); ks.append({"t": t, "lean": b + (0.055 if k % 2 else -0.03), "headPitch": 0.10 + (0.10 if k % 2 else -0.05), "headRoll": roll * (1 if k % 4 < 2 else -0.4), "lArmY": 0.07 * (k % 2), "rArmY": 0.07 * (k % 2)})
        t += rate; k += 1
    return ks


for ch, (o, yaw, nod) in LISTEN.items():
    r = REST[ch]; ks = [{"t": -1, **r, "headYaw": yaw}]
    for i in range(4):                                             # little nods, out of step
        t = 0.15 + 0.3 * o + 0.62 * i; ks += [{"t": t, "headPitch": nod, "headRoll": 0.03}, {"t": t + 0.28, "headPitch": -0.03, "headRoll": -0.03}]
    keys(ch, -1, T_LAUGH + 0.3, [k for k in ks if k["t"] < T_LAUGH + 0.3])
ARMS = {"red": {"rArmP": 0.95, "rArmR": -0.42, "rArmX": 0.2, "lArmP": 0.35, "lArmR": 0.22}, "mia": {"rArmP": 0.72, "rArmR": -0.40, "rArmX": 0.2, "lArmP": 0.95, "lArmR": -0.44, "lArmX": -0.2}, "max": {"rArmP": 0.85, "rArmR": -0.40, "rArmX": 0.2, "lArmP": 0.30, "lArmR": 0.85}}
STOP = T_STARE - 0.15                                              # still laughing when the shot of the group comes, then it dies
for ch, d, lean, rate, roll in (("red", 0.0, 0.30, 0.15, 0.10), ("mia", 0.12, 0.16, 0.17, -0.10), ("max", 0.22, 0.22, 0.19, 0.08)):
    keys(ch, T_LAUGH + d, STOP + 0.35, laugh(ch, T_LAUGH + d, STOP + 0.4, lean, rate, ARMS[ch], roll), fadeIn=0.12, fadeOut=0.3)

# ============================================================ 2: the guest joins: out of thin air, drops, stands there, looks at them
G = REST["guest"]; gx, gy, gz = GUEST
mv("guest", T_POP, [gx, gy + 1.8, gz], YG, "step"); mv("guest", T_POP + 0.16, [gx, gy + 1.8, gz], YG, "linear", faceDir=False); mv("guest", T_LAND, GUEST, YG, "in", faceDir=False)
keys("guest", T_POP - 0.02, T_H, [
    {"t": T_POP - 0.02, **G, "plant": 0, "lArmR": 0.55, "rArmR": 1.05, "lArmP": 0.35, "rArmP": -0.15, "lLegP": 0.42, "rLegP": -0.30, "tilt": 0.08, "headPitch": -0.08},
    {"t": T_LAND, **G, "lArmR": 1.25, "rArmR": 0.85, "lArmP": 0.10, "rArmP": 0.40, "tilt": -0.04, "headPitch": 0.05}, {"t": T_LAND + 0.14, "lArmR": 0.50, "rArmR": 0.30, "lArmP": -0.20, "rArmP": 0.45, "headPitch": 0.28, "lean": 0.12, "tilt": 0.03},
    {"t": T_LAND + 0.50, **G, "tilt": 0.02, "headPitch": 0, "lean": 0}, {"t": T_LAND + 0.95, "headRoll": 0.14, "headPitch": -0.03}, {"t": T_E, "headRoll": 0.05}], br=0.6)
SILENT = {"headYaw": 0.0, "headRoll": 0.0, "headPitch": 0.02}
keys("guest", T_H - 0.02, DUR + 1, [{"t": T_H - 0.02, **G, **SILENT}, {"t": T_FR - 0.08, **SILENT}, {"t": T_FR + 0.16, "headPitch": -0.09, "headRoll": 0.09, "lean": 0.05}, {"t": T_FR + 1.2, "headRoll": 0.07}], br=0.35)
face("guest", "decal_42", T_POP - 0.1, T_KICK + 1.35); face("guest", "decal_25", T_KICK + 1.35, T_FR); face("guest", "decal_26", T_FR, T_FR + 0.55); face("guest", "decal_25", T_FR + 0.55, DUR + 1)

# ============================================================ 3: every head turns to him, one after the other; then they only watch
# delay, twist to the guest, head roll. Every turn takes LOOK seconds, quad in-out
TURN = {"red": (0.10, 0.12, 0.05), "mia": (0.18, 0.05, -0.05), "max": (0.25, -0.05, 0.05)}
for ch, (d, tw, hr) in TURN.items():
    s = T_STARE + d; g = gaze(ch, "guest", tw)
    ks = [{"t": s - 0.45, **REST[ch], "headYaw": LISTEN[ch][1]}, {"t": s, "headYaw": LISTEN[ch][1]}, {"t": s + LOOK, **g, "headRoll": hr, "headPitch": -0.02, **Q}]
    if ch == "red":                                                # his own shot: from the guest to the noob, a toss of the head back at the guest, a nod
        q = T_TELL; n = gaze("red", "noob", -0.10, 2); toss = n["headYaw"] + 0.62 * (gaze("red", "guest", -0.10)["headYaw"] - n["headYaw"])
        ks += [{"t": q, "headPitch": 0.0}, {"t": q + 0.50, **n, "headRoll": 0.0, "headPitch": 0.02, **Q}, {"t": q + 0.62, "headPitch": 0.05, **Q},
               {"t": q + 0.90, "headYaw": toss, "headPitch": -0.20, "headRoll": 0.16, **Q}, {"t": q + 1.02, "headPitch": -0.19}, {"t": q + 1.32, **n, "headPitch": 0.0, "headRoll": 0.0, **Q},
               {"t": q + 1.52, "headPitch": 0.24, **Q}, {"t": q + 1.76, "headPitch": -0.02, **Q}]
    ks += [{"t": T_E + 0.6 + d, "headPitch": 0.0}, {"t": T_E + 0.6 + d + LOOK, **g, "headRoll": hr, **Q}, {"t": T_KICK + 4, "headRoll": -hr}, {"t": DUR + 1}]      # then they watch him go
    keys(ch, s - 0.45, DUR + 1, ks, fadeIn=0.4, br=0.7)
face("noob", "decal_94", -1, T_STARE + 0.35); face("noob", "decal_41", T_STARE + 0.35, T_E - 0.005)
face("red", "decal_26", -1, T_LAUGH); face("red", "openly", T_LAUGH, T_STARE + 0.10); face("red", "decal_55", T_STARE + 0.10, DUR + 1)
face("mia", "lashes_pink", -1, T_LAUGH + 0.12); face("mia", "lashes_joy_pink", T_LAUGH + 0.12, T_STARE + 0.25); face("mia", "mindblown", T_STARE + 0.25, T_E); face("mia", "decal_74", T_E, DUR + 1)   # once the guest is there she has pack faces like the others
face("max", "chuckles", -1, T_LAUGH + 0.2); face("max", "decal_72", T_LAUGH + 0.2, T_STARE + 0.28); face("max", "decal_29", T_STARE + 0.28, DUR + 1)

# ============================================================ 4: he walks over, arms hanging, sighing
k = T_KICK; NEAR = [-0.35, PAD, 8.7]
hx, _, hz = HOME["noob"][0]; on = 1.0 / 3.3; AHEAD = math.atan2(NEAR[0] - hx, NEAR[2] - hz)
mv("noob", T_E - 0.005, [hx + on * (NEAR[0] - hx), PAD, hz + on * (NEAR[2] - hz)], AHEAD, "step"); mv("noob", T_ARR, NEAR, 0.08, "linear", turn=0.3)
UP = ["headPitch", "headYaw", "headRoll", "lArmP", "lArmR", "rArmP", "rArmR", "lArmY", "rArmY", "lean", "tilt", "twist"]
HEAD = ["headPitch", "headYaw", "headRoll", "lArmY", "rArmY", "lArmR", "rArmR", "lean"]


def sigh(t, d=1.0):
    """Shoulders and head up with the breath, then everything sinks."""
    return [{"t": t, "lArmY": 0, "rArmY": 0}, {"t": t + 0.30 * d, "lArmY": 0.13, "rArmY": 0.11, "headPitch": -0.16, "headRoll": 0.03, "lArmR": 0.14, "rArmR": 0.16, "lean": -0.07},
            {"t": t + 0.95 * d, "lArmY": -0.07, "rArmY": -0.05, "headPitch": 0.24, "headRoll": -0.07, "lArmR": 0.03, "rArmR": 0.05, "lean": 0.07}]


keys("noob", T_WALK, T_ARR + 0.12, [{"t": T_WALK}, {"t": T_E + 0.9, "headPitch": 0.03, "headRoll": 0.03}, {"t": T_E2 + 0.5, "headPitch": 0.06, "headRoll": -0.03}, {"t": T_ARR + 0.12, "headPitch": 0.04, "headRoll": 0.0}], only=HEAD, fadeIn=0.2, br=0.4)
keys("noob", T_ARR - 0.02, T_H + 0.5, [{"t": T_ARR - 0.02, **N, "headPitch": 0.06}, {"t": T_ARR + 0.10, **N}, {"t": k + 1.12, "headPitch": 0.06}, {"t": k + 1.45, "headPitch": -0.03, "headRoll": 0.08}, {"t": k + 1.95, "headPitch": 0.12, "headRoll": -0.06}, {"t": k + 2.7, "headPitch": 0.05, "headRoll": 0.0},
    {"t": k + 3.75, "lArmP": 0.85, "lArmR": 0.62, "rArmP": 0.50, "rArmR": 0.30, "headPitch": -0.03, "headRoll": 0.12, "lean": -0.02, "twist": 0.10},     # "friends": a hand back at them
    {"t": k + 4.35, "lArmP": 0.80, "lArmR": 0.70, "headRoll": 0.05, "headPitch": 0.05}, {"t": k + 4.84, **N, "headPitch": 0.05, "twist": 0, "lArmY": 0, "rArmY": 0, "headRoll": 0.02},
    *[{**q, "t": q["t"]} for q in sigh(k + 4.88, 0.72)], {"t": k + 5.85, "headPitch": 0.02, "headRoll": 0.05, "lean": 0.03}, {"t": k + 6.3, "headPitch": 0.10, "headRoll": -0.04}, {"t": k + 6.9, "headPitch": 0.16, "headRoll": -0.08}], br=0.5)
for f_, a, b in (("decal_61", T_E - 0.005, k + 1.22), ("decal_47", k + 1.22, k + 2.3), ("decal_61", k + 2.3, k + 3.02), ("decal_47", k + 3.02, k + 4.5), ("decal_61", k + 4.5, k + 4.86), ("decal_51", k + 4.86, k + 5.64), ("decal_47", k + 5.64, k + 6.75), ("decal_61", k + 6.75, T_I - 0.2)):
    face("noob", f_, a, b)                                         # eyes shut on a sigh, a tired open mouth on the words
# the last line: soft, holding it in
d0 = T_DIFF
keys("noob", T_I - 0.4, DUR + 1, [{"t": T_I - 0.4, **N, "headPitch": 0.06}, {"t": d0 + 0.05, "headPitch": 0.07, "headRoll": 0.03}, {"t": d0 + 0.55, "headPitch": 0.02, "headRoll": 0.06}, {"t": d0 + 1.15, "headPitch": 0.05, "headRoll": 0.03},
     {"t": d0 + 1.50, "headPitch": -0.03, "headYaw": -0.06, "headRoll": 0.0, "lArmY": 0.06, "rArmY": 0.05},                                 # the catch: chin up, shoulders tight, holding it in
     {"t": d0 + 2.45, "headPitch": 0.18, "headYaw": -0.28, "headRoll": -0.08, "lArmY": 0.0, "rArmY": 0.0}, {"t": DUR, "headPitch": 0.24, "headYaw": -0.36}], br=0.5)
face("noob", "decal_51", T_I - 0.2, d0 + 0.08); face("noob", "decal_47", d0 + 0.08, d0 + 1.34); face("noob", "decal_51", d0 + 1.34, d0 + 1.67); face("noob", "decal_76", d0 + 1.67, d0 + 2.50); face("noob", "decal_51", d0 + 2.50, DUR + 1)

# ============================================================ shots
W = lambda d: {"in": "whip", "whipLen": 0.22, "whipEase": "inOutBack", "whipDir": d}
ALL = ["noob", "red", "mia", "max"]
shots = [
    {"start": 0, "focus": "noob", "require": ALL, "pos": [0.9, 4.2, 13.6], "target": [0.0, 3.5, -0.6], "fov": 54, "endPos": [-0.3, 4.1, 12.5], "endTarget": [0.0, 3.6, -0.6], "moveEase": "linear"},
    {"start": T_B, "focus": "red", "require": ["mia", "max"], "pos": [0.45, 4.5, 8.4], "target": [0.75, 3.9, -1.8], "fov": 52, "endPos": [0.55, 4.4, 7.7], "moveEase": "linear", **W("right")},
    {"start": T_C, "focus": "guest", "pos": [1.5, 3.0, 2.6], "target": [0.1, 4.9, 13], "fov": 48, "endPos": [1.2, 3.1, 3.7], "moveEase": "linear", **W("left")},
    {"start": T_D, "focus": "noob", "require": ALL, "pos": [0.3, 4.2, 12.3], "target": [-0.05, 3.7, -0.8], "fov": 57, "endPos": [0.1, 4.2, 11.7], "moveEase": "linear", **W("right")},
    {"start": T_R, "focus": "red", "require": ["noob"], "pos": [-8.0, 5.9, 3.05], "target": [2.2, 4.15, -0.05], "fov": 36, "endPos": [-7.6, 5.85, 3.0], "moveEase": "linear", "in": "cut"},
    {"start": T_E, "focus": "noob", "require": ALL, "pos": [1.2, 4.0, 9.7], "endPos": [1.4, 4.1, 11.8], "aim": [0, -0.45, 0], "followAmt": 0, "target": [-1, 4, 2], "fov": 50, "moveEase": "linear", "in": "cut"},
    {"start": T_E2, "focus": "noob", "require": ["guest"], "pos": [14.6, 3.6, 9.4], "target": [0, 3.3, 10.5], "fov": 54, "endPos": [14.0, 3.6, 9.7], "moveEase": "linear", "in": "cut"},
    {"start": T_S, "focus": "noob", "pos": [1.2, 4.2, 12.6], "target": [-0.3, 3.85, 8.7], "fov": 58, "endPos": [1.1, 4.2, 12.2], "moveEase": "linear", "in": "cut"},
    {"start": T_F, "focus": "noob", "require": ["guest", "red", "mia", "max"], "pos": [3.6, 5.2, 18.6], "target": [0.15, 3.9, 8.7], "fov": 50, "endPos": [3.4, 5.1, 18.1], "moveEase": "linear", "in": "cut"},
    {"start": T_G, "focus": "noob", "pos": [0.45, 4.35, 12.7], "target": [-0.3, 4.15, 8.7], "fov": 52, "endPos": [0.35, 4.35, 12.2], "moveEase": "linear", "in": "cut"},
    {"start": T_H, "focus": "guest", "pos": [-0.25, 4.35, 8.7], "target": [0.0, 4.15, 13], "fov": 46, "endPos": [-0.2, 4.35, 9.1], "moveEase": "linear", "in": "cut"},
    {"start": T_I, "focus": "noob", "pos": [0.25, 4.3, 12.6], "target": [-0.3, 4.1, 8.7], "fov": 52, "endPos": [0.15, 4.3, 12.0], "moveEase": "linear", "in": "cut"},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.5, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]

# ============================================================ captions (word times inside each take)
word = lambda t0, ws: [{"w": w, "start": round(t0 + a, 3), "end": round(t0 + b, 3)} for w, a, b in ws]
LINES = [("noob", "Bro, and then I fell off the map again!", word(T_CHAT, [("Bro,", .10, .55), ("and", .72, .84), ("then", .86, 1.03), ("I", 1.05, 1.14), ("fell", 1.15, 1.42), ("off", 1.43, 1.63), ("the", 1.65, 1.77), ("map", 1.79, 1.98), ("again!", 2.0, 2.5)])),
         ("noob", "Sorry, guest...", word(k, [("Sorry,", 1.25, 1.60), ("guest...", 1.64, 2.2)])),
         ("noob", "We playing friends only.", word(k, [("We", 3.05, 3.28), ("playing", 3.32, 3.50), ("friends", 3.54, 3.95), ("only.", 3.97, 4.4)])),
         ("noob", "I have to kick you.", word(k, [("I", 5.68, 5.80), ("have", 5.82, 5.97), ("to", 5.99, 6.13), ("kick", 6.15, 6.38), ("you.", 6.40, 6.7)])),
         ("guest", "Friend", word(T_FR, [("Friend", 0, (COUNT - 1) * EVERY + 0.15)])),                                    # stays up for all the echoes
         ("noob", "Don't make this more difficult...", word(d0, [("Don't", 0.10, 0.40), ("make", 0.46, 0.64), ("this", 0.70, 0.92), ("more", 1.00, 1.32), ("difficult...", 1.68, 2.48)]))]
lines = [{"char": c_, "text": x, "start": w[0]["start"], "end": w[-1]["end"], "words": w} for c_, x, w in LINES]

script = {
    "fps": 60, "duration": DUR, "captions": True, "captionStyle": "gneef", "transitions": False, "autoFrame": False, "beatCuts": False, "ease": "quad", "sway": 0.04, "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0.03,
    "lighting": "skit", "mainCharacter": "noob", "talkFace": False, "characters": chars, "moves": sorted(moves, key=lambda m: m["t"]), "actions": A, "shots": shots,
    "labels": [{"start": round(T_POP, 3), "end": round(T_D, 3), "text": "Guest joined the game"}],
    "echoScreen": {"start": round(T_FR, 3), "every": EVERY, "count": COUNT, "dur": ECHO, "grow": 1.75, "alpha": 0.6, "at": [0.5, 0.38]},
    "overlayVideo": {"file": "safe_chat.mp4", "insert": True, "start": round(T_CLIP, 3), "sound": "build/voice.wav", "append": "kick.mp4"},   # the user's recording: the cursor picks "Friend" in the safe chat
    "environment": FIELD["environment"], "lightingOverrides": FIELD["lighting"], "props": PROPS,
}
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": lines}, open(os.path.join(B, "timeline.json"), "w"), indent=1)

# ============================================================ sound: the voices, the echo, a pop as he joins, a light wind
rng = np.random.default_rng(3)


def load(f, a=0.0, b=None, pitch=0):                               # pitch: semitones up, same length
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "sounds", f + ".mp3"), *(["-af", f"rubberband=pitch={2 ** (pitch / 12):.5f}:pitchq=quality"] if pitch else []), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)[int(a * SR): None if b is None else int(b * SR)].copy(); n = int(0.015 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x


def lvl(x, db):                                                    # bring the loud parts of a take to the same level
    f = 2400; r = np.sqrt(np.mean(x[:len(x) // f * f].reshape(-1, f) ** 2, 1)); x = x * 10 ** (db / 20) / np.percentile(r, 90); return 0.6 * np.tanh(x / 0.6)   # hard consonants (k, t) softened, not clipped


def lowpass(x, hz):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / hz) ** 4), len(x))


END = round(DUR * 60) / 60 + LENGTH                                # the second recording starts here: the noob kicks the guest
n = int((END + KICK.LENGTH) * SR); mix = np.zeros((n, 2))


late = lambda t: t + (LENGTH if t >= T_CLIP else 0)                # the recording goes in at T_CLIP: everything from there on comes later


def put(x, t, g=1.0, pan=0.0):
    i = int(late(t) * SR); x = x[:max(0, n - i)]; mix[i:i + len(x), 0] += g * x * min(1, 1 - pan); mix[i:i + len(x), 1] += g * x * min(1, 1 + pan)


put(lvl(load("noob_chat"), -17), T_CHAT)
for f, d, e, g, pan in (("red_laugh", 0.0, 3.2, -22, 0.25), ("mia_laugh", 0.10, 2.8, -23, 0.1)):
    x = lvl(load(f, 0, e), g); cut = int((STOP + 0.1 - T_LAUGH - d) * SR); x = x[:cut]; m = int(0.25 * SR); x[-m:] *= np.linspace(1, 0, m); put(x, T_LAUGH + d, 1, pan)
kick = lvl(load("noob_kick"), -17)[int(1.12 * SR):]; m = int(0.03 * SR); kick[:m] *= np.linspace(0, 1, m); put(kick, T_KICK + 1.12)   # without the sigh at the start
put(lvl(load("noob_difficult"), -18), T_DIFF)
fr = lvl(load("guest_friend", 1.42, 2.30, pitch=7), -16); on = np.argmax(np.abs(fr) > 0.04 * np.abs(fr).max()) / SR     # its first audible sound lands on T_FR
assert T_FR - on >= T_CLIP, "the word must not start before the recording"
pad = np.concatenate([fr, np.zeros(int(0.3 * SR))])
for i in range(COUNT + 2):                                         # the echo: one repeat every EVERY s, softer, duller, from side to side
    put(pad if i == 0 else lowpass(pad, 5200 * 0.72 ** i), T_FR - on + i * EVERY, 0.72 ** i, 0 if i == 0 else (0.45 if i % 2 else -0.45))
ir = rng.normal(0, 1, int(1.9 * SR)) * np.exp(-np.arange(int(1.9 * SR)) / (0.42 * SR)); ir /= np.sqrt(np.sum(ir ** 2))
L = len(pad) + len(ir); wet = lowpass(np.fft.irfft(np.fft.rfft(pad, L) * np.fft.rfft(ir, L), L), 3600); put(wet, T_FR - on, 0.45)
u = np.arange(int(0.16 * SR)) / SR; put(0.22 * np.sin(2 * PI * (420 * u + 2600 * u ** 2)) * np.exp(-u / 0.045) * np.minimum(1, u / 0.003), T_POP)
th = np.arange(int(0.2 * SR)) / SR; put(0.30 * np.sin(2 * PI * 85 * th) * np.exp(-th / 0.04) + 0.10 * lowpass(rng.normal(0, 1, len(th)), 1800) * np.exp(-th / 0.05), T_LAND)
tt = np.arange(n) / SR
for c_, g in zip(CLICKS, (0.16, 0.20)):                            # two soft mouse clicks (the recording has no sound)
    q = np.arange(int(0.05 * SR)) / SR; ck = lowpass(rng.normal(0, 1, len(q)), 5000) * np.exp(-q / 0.004); ck /= np.abs(ck).max()
    for dt, h in ((0, 1.0), (0.075, 0.55)):
        i = int((T_CLIP + c_ + dt) * SR); mix[i:i + len(ck)] += (g * h * ck)[:, None]
cri = load("cricket", 0.10, 1.42); m = int(0.12 * SR); cri[-m:] *= np.linspace(1, 0, m); put(cri / np.abs(cri).max() * 0.24, T_H + 0.35)   # a lone cricket in the guest's silence, "cri-cri" three times, gone before the recording
for t_, notes, g in ((KICK.BUBBLE, ((620, 0.0, 0.03), (930, 0.035, 0.05)), 0.16), (KICK.BOX, ((523, 0.0, 0.16), (392, 0.13, 0.26)), 0.15)):   # the recording has no sound: a soft pop for the bubble, two falling notes for the box
    for hz, dt, decay in notes:
        q = np.arange(int(6 * decay * SR)) / SR; i = int((END + t_ + dt) * SR); mix[i:i + len(q)] += (g * (np.sin(2 * PI * hz * q) + 0.25 * np.sin(4 * PI * hz * q)) * np.exp(-q / decay) * np.minimum(1, q / 0.004))[:n - i, None]
for c_ in (0, 1):                                                  # wind
    w = lowpass(rng.normal(0, 1, n), 420); w -= lowpass(w, 90); w /= np.sqrt(np.mean(w ** 2)); mix[:, c_] += 0.0065 * w * (1 + 0.45 * np.sin(2 * PI * 0.13 * tt + c_ * 0.6))
m = int(KICK.FADE * SR); mix[-m:] *= np.linspace(1, 0, m)[:, None]
pk = np.abs(mix).max(); mix = np.tanh(mix * 1.5) / 1.5 if pk > 0.95 else mix
sf.write(os.path.join(B, "voice.wav"), mix * 0.92 / np.abs(mix).max(), SR)
ts = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x * 1000) % 1000)
open(os.path.join(HERE, "friends-only.srt"), "w").write("".join(f"{i}\n{ts(late(q['start']))} --> {ts(late(q['end']))}\n{q['text']}\n\n" for i, q in enumerate(lines, 1)))
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| pop {T_POP:.2f} stare {T_STARE:.2f} arrive {T_ARR:.2f} friend {T_FR:.2f} | {DUR}s, peak {pk:.2f}")
