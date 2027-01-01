"""dark-hall: the noob leads three chatting friends down a dark corridor with a torch. A creepy sound, he stops, turns round: only flickering white outlines are
left of them. Behind him a giant face fills the corridor; its hand grabs him and drags him into the dark.
    python3 shorts/dark-hall/build_script.py      writes script.json, build/timeline.json, build/voice.wav
The creepy sound is the user's: put it at shorts/dark-hall/sounds/creepy.(mp3|wav|ogg|m4a); it starts at T_SND."""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); BUILD = os.path.join(HERE, "build"); os.makedirs(BUILD, exist_ok=True)
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast                       # noqa: E402
from grip import grip                             # noqa: E402
from sets.dark_hall import dark_hall              # noqa: E402
from zfight import zfight_check                   # noqa: E402

PI = math.pi; FPS = 30
# ---- timeline (s)
T_B, T_C, T_D = 2.9, 5.0, 6.9                     # cuts: group from the front / the friends chatting / from behind / the noob alone in front
T_SND = 8.1                                       # the creepy sound starts; the torch blinks, the friends are gone
T_STOP = T_SND + 0.45                             # he stops walking
T_E = T_STOP + 1.55                               # cut: over his shoulder
T_TURN = T_E + 0.35                               # he turns round
T_GH0, T_GH1 = T_TURN + 0.45, T_TURN + 2.85       # the outlines flicker, then die
T_F = T_GH1 + 0.35                                # cut: far shot of his shocked face, the dark corridor behind him
T_EYES = T_F + 1.3                                # two points of light in the dark
T_FACE0, T_FACE1 = T_EYES + 0.5, T_EYES + 3.3     # the face comes out of the dark
T_HAND = T_FACE1 - 0.7                            # the hand comes past it
T_GRAB = T_HAND + 1.95                            # snap
T_PULL = T_GRAB + 1.5                             # held for 1.5 s, then yanked back into the dark while the face fades
T_DEAD = T_PULL + 1.15                            # the torch dies in the empty corridor
DUR = T_DEAD + 0.75
V, Z0 = 2.6, -1.0                                 # walking speed (studs/s), noob's z at t 0
zn = lambda t: Z0 + V * min(t, T_STOP)
ZS = zn(99)                                       # where he stops
OFF = {"red": (1.95, -2.3), "mia": (-2.35, -2.5), "max": (-0.35, -4.9)}   # friends, relative to him
LAG = {"red": (1.9, -5.5), "mia": (-2.6, -5.6), "max": (-0.75, -8.0)}   # where the sound catches them
NX = 0.55                                         # the noob walks a little to one side so every face shows

PROPS, SHAFTS, HALL = dark_hall()

# ---- acting
TORCH = {"rArmP": 1.08, "rArmR": 0.02}
act = []
def A(ch, anim, a, b, **kw): act.append({"char": ch, "anim": anim, "start": round(a, 3), "end": round(b, 3), **kw})
def F(ch, face, a, b): act.append({"char": ch, "face": face, "start": round(a, 3), "end": round(b, 3)})
def K(ch, a, b, keys, **kw): A(ch, "keys", a, b, keys=keys, **kw)

ARM = ["rArmP", "rArmR", "rArmT"]
# the torch arm: level while walking, drops as he freezes, shaking once he has seen it
K("noob", -1, T_GRAB, [{"t": 0, **TORCH}, {"t": T_SND + 1.0, **TORCH}, {"t": T_SND + 1.25, "rArmP": 1.0}, {"t": T_TURN + 1, "rArmP": 1.12}, {"t": T_TURN + 2.2, "rArmP": 1.06}, {"t": T_F + 1, "rArmP": 1.0}, {"t": T_F + 1.6, "rArmP": 0.94}], only=ARM, fade=0.01, breathe=0.6)
HEAD = ["headYaw", "headPitch", "headRoll"]
K("noob", 0.4, 4.6, [{"t": 0}, {"t": .5, "headYaw": .35, "headPitch": -.03}, {"t": 1.3, "headYaw": .3}, {"t": 1.7, "headYaw": -.05}, {"t": 2.8, "headYaw": -.3}, {"t": 3.5, "headYaw": -.25}, {"t": 4.1}], only=HEAD)
# hears it: freezes, eyes front, a slow look to the side
K("noob", T_SND + .1, T_TURN + .2, [{"t": 0}, {"t": .22, "headPitch": -.10, "lean": -.05, "rootY": .05}, {"t": .5, "headPitch": -.04, "lean": -.03}, {"t": .95, "headYaw": -.42, "headRoll": .05}, {"t": 1.35, "headYaw": -.5}, {"t": 1.7, "headYaw": 0}], only=HEAD + ["lean", "rootY", "lArmP", "lArmR"], fadeIn=.1, fadeOut=.3)
# seen it: pulls back, trembles
def shiver(a, b, amp):
    n = int((b - a) * 15); r = np.random.default_rng(4).normal(0, 1, (n + 1, 3)) * amp
    return [{"t": round(i / 15, 3), "ease": "linear", "headYaw": float(r[i, 0]), "headRoll": float(r[i, 1]), "headPitch": -.06 + float(r[i, 2]), "lArmP": .35 + float(r[i, 0]) * 2, "lArmR": .30, "lean": -.10, "twist": float(r[i, 1]) * .6} for i in range(n + 1)]
K("noob", T_TURN + 1.25, T_GRAB, shiver(T_TURN + 1.25, T_GRAB, .012), only=HEAD + ["lean", "lArmP", "lArmR", "twist"], fadeIn=.25, fadeOut=.01)
F("noob", "happy", 0, 4.9); F("noob", "neutral", 4.9, T_SND + .12); F("noob", "nervous", T_SND + .12, T_GRAB); F("noob", "shocked", T_GRAB, 99)   # nervous until the hand has him

UP = ["lArmP", "lArmR", "rArmP", "rArmR", "headYaw", "headPitch", "headRoll", "tilt", "lArmT", "rArmT"]
def chat(ch, keys, loop, a=-0.5, b=99.0):         # gestures on the upper body while the legs walk; repeats every `loop` s
    ks = [];  n = int((min(b, T_SND + 1) - a) / loop) + 1
    for i in range(n): ks += [{**k, "t": round(k["t"] + i * loop, 3)} for k in keys]
    K(ch, a, b, ks, only=UP, fade=.2)
chat("red", [{"t": 0, "lArmP": .9, "lArmR": .1, "rArmP": .5, "rArmR": .15, "headYaw": -.75, "headPitch": .02, "headRoll": .05}, {"t": .45, "lArmP": 1.2, "rArmP": .35, "rArmR": .3, "headYaw": -.7, "headPitch": -.10, "headRoll": -.08},
             {"t": .95, "lArmP": .8, "lArmR": .15, "rArmP": .55, "rArmR": .1, "headYaw": -.8, "headPitch": .05}, {"t": 1.4, "lArmP": 1.1, "lArmR": .1, "rArmP": .7, "rArmR": .2, "headYaw": -.55, "headRoll": .1}], 1.9)
chat("mia", [{"t": 0, "lArmP": .35, "lArmR": .1, "rArmP": .35, "rArmR": .15, "headYaw": .3, "headPitch": .05, "headRoll": .10}, {"t": .5, "rArmP": 2.1, "rArmR": -.42, "lArmP": .25, "headYaw": .2, "headPitch": .16, "headRoll": .05},
             {"t": 1.25, "rArmP": 2.05, "rArmR": -.42, "headYaw": .25, "headPitch": -.08, "headRoll": .12}, {"t": 1.7, "rArmP": .6, "rArmR": .2, "lArmP": .6, "lArmR": .25, "headYaw": .4, "headPitch": 0}], 2.25)
chat("max", [{"t": 0, "lArmP": .4, "lArmR": .3, "rArmP": .5, "rArmR": .3, "headYaw": .25, "headPitch": -.18}, {"t": .22, "headPitch": -.05, "lArmP": .5}, {"t": .44, "headPitch": -.2, "rArmP": .7}, {"t": .66, "headPitch": -.06}, {"t": .88, "headPitch": -.2, "headYaw": .1},
             {"t": 1.4, "rArmP": 1.5, "rArmR": .35, "lArmP": .2, "headYaw": -.3, "headPitch": .0}, {"t": 1.9, "rArmP": 1.35, "rArmR": .55, "headYaw": -.3}], 2.45)
def talkfaces(ch, seq, a=0.0):                    # quick mouth changes read as chatter with the sound off
    i, t = 0, a
    while t < T_SND + .3: f, d = seq[i % len(seq)]; F(ch, f, t, t + d); t += d; i += 1
talkfaces("red", [("talk", .22), ("happy", .16), ("talk", .2), ("happy", .2), ("talk", .26), ("laugh", .75), ("happy", .3)])
talkfaces("mia", [("lashes_joy_pink", 1.5), ("lashes_wow", .14), ("lashes_joy_pink", .5), ("lashes_wow", .16), ("lashes_joy_pink", 1.1), ("lashes_wow", .2)], .0)
talkfaces("max", [("laugh", .9), ("happy", .4), ("talk", .24), ("happy", .18), ("talk", .28)], .0)

# grabbed: squeezed, legs kicking
n = int((T_DEAD + .6 - T_GRAB) * 12); kick = []
for i in range(n): s = 1 if i % 2 else -1; kick.append({"t": round(.06 + i / 12, 3), "lLegP": .55 * s + .25, "rLegP": -.55 * s + .25, "lLegR": .18, "rLegR": .18, "headYaw": .22 * s * (i % 3 > 0), "headPitch": -.22 + .1 * s, "headRoll": .07 * s, "lArmP": .25, "rArmP": .28 + .05 * s, "lArmR": -.05, "rArmR": -.05, "lean": -.10})
K("noob", T_GRAB, 99, [{"t": 0, "lArmR": .1}] + kick, fade=.05, breathe=0)

# ---- where everybody is
mv = []
def M(ch, t, pos, **kw): mv.append({"char": ch, "t": round(t, 4), "pos": [round(v, 4) for v in pos], **kw})
M("noob", -2, [NX, zn(-2)], ease="linear", faceDir=False, yaw=0); M("noob", T_STOP - .3, [NX, zn(T_STOP - .3)], ease="linear", faceDir=False, yaw=0); M("noob", T_STOP, [NX * .7, zn(T_STOP) - .25], ease="out", faceDir=False, yaw=0)
ZS = zn(T_STOP) - .25; XS = NX * .7
M("noob", T_TURN, [XS, ZS], faceDir=False, yaw=0); M("noob", T_TURN + .75, [XS, ZS], faceDir=False, yaw=PI, turn=.75)
for c, (dx, dz) in OFF.items():
    M(c, -2, [NX + dx, zn(-2) + dz], ease="linear", faceDir=False, yaw=0); M(c, T_C + 1, [NX + dx, zn(T_C + 1) + dz], ease="linear", faceDir=False, yaw=0)
    lx, lz = LAG[c]; M(c, T_SND + .15, [lx, zn(T_SND + .15) + lz], ease="linear", faceDir=False, yaw=0)      # busy talking, they fall behind a little

# ---- the monster. The hand's wrist is its origin: fingers toward -z, palm facing -x; HOLD = wrist minus noob when it has him
HOLD = (2.05, 3.0, 2.75); PATH = [(0, 0, 0, 0), (.10, .12, .18, -.25), (.35, -.10, .42, .15), (.60, .10, .34, -.05), (.85, .0, .40, .0), (1.08, .10, .34, -.10), (1.30, -.08, .46, .10), (1.5, .0, .40, .0)]   # (s after the grab, dx, dy, dz): shaken
PULL = [(.0, 0, .40, 0), (.09, 0, .46, -.45), (.18, -.05, .60, .9), (.28, -.1, .9, 4.6), (.38, -.2, 1.2, 10.5), (.48, -.3, 1.5, 17.5), (.60, -.3, 1.8, 26.0)]   # a small wind-up, then gone
hw = lambda d: [round(XS + HOLD[0] + d[0], 4), round(HOLD[1] + d[1], 4), round(ZS + HOLD[2] + d[2], 4)]
hand = [{"t": T_HAND - .1, "pos": [4.35, 3.4, ZS + 15], "rot": [.05, .04, .35], "lit": 0, "curl": .30, "spread": .9, "thumb": -.7},
        {"t": T_HAND + .75, "pos": [4.2, 4.1, ZS + 10.2], "rot": [.12, .06, .30], "lit": .8, "curl": .12, "spread": 1.25, "thumb": -.9},
        {"t": T_HAND + 1.25, "pos": [3.9, 4.4, ZS + 8.4], "rot": [.14, .08, .18], "lit": 1, "curl": .30, "spread": 1.0, "thumb": -.7},
        {"t": T_GRAB - .22, "pos": [XS + 3.5, 4.5, ZS + 7.2], "rot": [.12, .06, .08], "lit": 1, "curl": .00, "spread": 1.6, "thumb": -1.2},
        {"t": T_GRAB, "pos": hw((0, 0, 0)), "rot": [0, 0, 0], "lit": 1, "curl": .86, "spread": .25, "thumb": 1.0, "ease": "in"}]
hand += [{"t": T_GRAB + s, "pos": hw(d), "rot": [0, 0, 0], "ease": "quad"} for s, *d in PATH[1:]] + [{"t": T_PULL + s, "pos": hw(d), "ease": "linear", "lit": 1 - max(0, min(1, (s - .2) / .3))} for s, *d in PULL[1:]]
for s, *d in PATH[1:]: M("noob", T_GRAB + s, [XS + d[0], d[1], ZS + d[2]], ease="quad", faceDir=False, yaw=PI)
for s, *d in PULL[1:]: M("noob", T_PULL + s, [XS + d[0], d[1], ZS + d[2]], ease="linear", faceDir=False, yaw=PI)
# The face is the user's picture, half as tall as the corridor: shorts/dark-hall/monster_face.(png|jpg|webp). It comes slowly out of the dark and is gone in 0.4 s.
# Without the picture only the hand shows; `--face3d` puts the modelled face (half size) in its place as a stand-in.
ZF = ZS + 12.5; FACE_H, FACE_Y = 6.4, 8.1
face = [{"t": T_EYES, "pos": [0, FACE_Y + .2, ZF + 6], "lit": 0}, {"t": T_FACE1, "pos": [0, FACE_Y, ZF + .6], "lit": 1}, {"t": T_GRAB, "pos": [0, FACE_Y, ZF]}, {"t": T_PULL + .05, "pos": [0, FACE_Y, ZF - .2], "lit": 1, "ease": "linear"}, {"t": T_PULL + .42, "pos": [0, FACE_Y + .2, ZF + 5], "lit": 0, "ease": "linear"}]
IMG = [p for e in ("png", "jpg", "jpeg", "webp") for p in glob.glob(os.path.join(HERE, "monster_face." + e))]
M("noob", T_PULL + .62, [0, -30, 50], ease="step", faceDir=False, yaw=PI)
HAND = {"id": "hand", "file": "/assets/creatures/hand.json", "scale": 1.0, "keys": hand, "show": [T_HAND - .1, T_PULL + .56], "tremble": 1.0}
CREATURES = [HAND]
if IMG: CREATURES.append({"id": "face", "image": "/shorts/dark-hall/" + os.path.basename(IMG[0]), "height": FACE_H, "keys": face, "show": [T_EYES, T_PULL + .45], "tremble": 1.0})
elif "--face3d" in sys.argv:
    f3 = [{**k, "rot": [.02, PI, 0], "gone": 1 if i in (0, 4) else 0, "lit": 1, "eye": 1, "jaw": [0, .1, .5, .8, 1][i]} for i, k in enumerate(face)]
    CREATURES.append({"id": "face", "file": "/assets/creatures/face.json", "scale": .5, "keys": f3, "show": [T_EYES - .2, T_PULL + .43]})
print("monster face:", IMG[0] if IMG else "stand-in model" if len(CREATURES) > 1 else "none yet (put monster_face.png in shorts/dark-hall/)")

# ---- torch: blinks at the sound, falls when he is grabbed, rolls round to light the corridor behind him, dies
B = lambda t, *s: [[round(t + dt, 3), v, "step"] for dt, v in s]
flick = [[0, 1, "step"]] + B(T_SND, (0, .15), (.05, .9), (.10, 0), (.36, .5), (.40, .05), (.47, 1)) + B(T_F + .9, (0, .6), (.05, 1)) + B(T_EYES + .1, (0, .35), (.06, .9), (.1, .2), (.2, .85)) \
    + B(T_GRAB + .04, (0, .2), (.08, 1)) + B(T_GRAB + .8, (0, .3), (.07, 1)) + B(T_PULL + .50, (0, .1), (.08, .9), (.20, .05), (.32, .7), (.42, 0), (.58, .45), (.65, 0))
FLASH = {"char": "noob", "joint": "rsh", **grip("rsh", TORCH, pos=[-1.5, 2.93, 1.75], rot=[13, 0, 0]), "intensity": 5200, "angle": 1.05, "inner": .30, "beam": 1.5, "bounce": 3.8, "flicker": flick, "hall": {"min": HALL["min"], "max": HALL["max"]},
         # let go as the fist closes: falls in front of him, bounces twice, rolls round until it shines down the corridor after him
         "drop": {"t": T_GRAB + .08, "keys": [{"t": T_GRAB + .28, "pos": [XS + 1.55, 2.0, ZS - 2.0], "rot": [1.1, PI - .6, .5], "ease": "in"}, {"t": T_GRAB + .46, "pos": [XS + 1.5, .42, ZS - 2.3], "rot": [.25, PI - 1.3, 1.4], "ease": "linear"},
                   {"t": T_GRAB + .62, "pos": [XS + 1.4, 1.05, ZS - 2.55], "rot": [-.35, PI - 2.0, 2.2], "ease": "out"}, {"t": T_GRAB + .78, "pos": [XS + 1.3, .38, ZS - 2.75], "rot": [-.05, PI - 2.5, 2.8], "ease": "in"},
                   {"t": T_GRAB + .86, "pos": [XS + 1.25, .52, ZS - 2.82], "rot": [-.12, PI - 2.7, 3.1], "ease": "out"}, {"t": T_GRAB + .94, "pos": [XS + 1.2, .37, ZS - 2.88], "rot": [-.07, PI - 2.9, 3.4], "ease": "in"}, {"t": T_GRAB + 1.45, "pos": [XS + .95, .37, ZS - 3.0], "rot": [-.07, -.18, 4.8], "ease": "out"}]}}

# ---- monster light (lights only the face and the hand): sickly from below, cold from the side
LM = lambda k: [[T_EYES, 0], [T_FACE1, k], [T_PULL + .25, k], [T_PULL + .5, 0]]
LIGHTS = [{"pos": [-2.5, 1.0, ZF - 5.0], "color": "#C9D6B8", "intensity": 0, "range": 30, "spec": .6, "only": ["face", "hand"], "keys": LM(5.5)},
          {"pos": [4.4, 11.0, ZF - 2.0], "color": "#7F9BE0", "intensity": 0, "range": 24, "spec": 1, "only": ["face", "hand"], "keys": LM(6)}]

# ---- shots
def S(t, **kw): return {"start": round(t, 3), "type": "medium", "focus": "noob", "move": "static", "handheld": .35, "follow": False, "moveEase": "linear", **kw}
REQ = ["noob", "red", "mia", "max"]
def track(t0, t1, pos, target, drift=(0, 0, 0)):  # the camera walks with them
    return {"pos": [pos[0], pos[1], round(zn(t0) + pos[2], 3)], "target": [target[0], target[1], round(zn(t0) + target[2], 3)], "endPos": [pos[0] + drift[0], pos[1] + drift[1], round(zn(t0) + V * (t1 - t0) + pos[2] + drift[2], 3)], "endTarget": [target[0], target[1], round(zn(t0) + V * (t1 - t0) + target[2], 3)]}
SHOTS = [S(0, **track(0, T_B, (-1.0, 3.3, 11.5), (.1, 4.2, 0), (.5, 0, -1.2)), fov=52, require=REQ, **{"in": "cut"}),
         S(T_B, **track(T_B, T_C, (-.5, 6.3, 5.4), (.1, 3.5, -3.4), (.3, 0, 0)), fov=56, focus="red", require=["mia", "max", "red"]),
         S(T_C, **track(T_C, T_D, (1.0, 9.2, -13.0), (.1, 2.6, 5), (-.7, -.2, .8)), fov=54, require=REQ),
         S(T_D, **{**track(T_D, T_STOP, (-.1, 5.7, 7.6), (.25, 4.05, 0)), "moveT": [T_D, T_STOP]}, fov=46, require=["red", "mia", "max"]),
         S(T_E, pos=[XS - 2.3, 6.3, ZS + 8.0], target=[XS - 1.35, 3.3, ZS - 5], endPos=[XS - 2.1, 6.0, ZS + 6.9], endTarget=[XS - 1.35, 3.3, ZS - 5], fov=56, moveT=[T_E, T_F], moveEase="quad"),
         S(T_F, pos=[-.6, 7.6, ZS - 16.5], target=[0, 5.1, ZS], endPos=[-.5, 7.9, ZS - 14.5], endTarget=[0, 5.3, ZS], fov=52, moveT=[T_F, T_GRAB], moveEase="quad")]

chars = {"noob": {**cast.noob(), "position": [NX, 0, zn(0)], "rotationY": 0, "bob": False, "dim": [[0, 1], [T_PULL + .22, 1], [T_PULL + .50, 0]]}}
for c, fn in (("red", cast.friend_red), ("mia", cast.friend_mia), ("max", cast.friend_max)): chars[c] = {**fn(), "position": [NX + OFF[c][0], 0, zn(0) + OFF[c][1]], "rotationY": 0, "bob": False}

fl = [(0, .0), (.04, .9), (.13, .15), (.18, 1), (.42, .25), (.47, .95), (.80, 0), (.90, 1), (1.02, .35), (1.08, .9), (1.40, .0), (1.47, .75), (1.56, .15), (1.62, .85), (1.84, .05), (2.02, .6), (2.10, .0), (2.24, .45), (2.30, 0)]
script = {"fps": FPS, "duration": round(DUR, 3), "pbr": True, "lighting": "darkhall", "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "mainCharacter": "noob", "environment": {"groundY": -1.5},
          "characters": chars, "actions": act, "moves": mv, "props": PROPS, "shafts": SHAFTS, "shots": SHOTS, "flashlight": FLASH, "creatures": CREATURES, "lights": LIGHTS,
          "ghosts": [{"chars": ["red", "mia", "max"], "t0": T_SND + .12, "flicker": B(T_GH0, *fl) + [[round(T_GH1, 3), 0]], "front": ["noob"]}],
          "blackout": [[DUR - .45, 0], [DUR - .12, 1]],
          "shakes": [{"t": T_SND, "amp": .012, "len": .5}, {"t": T_GRAB, "amp": .05, "len": .6}, {"t": T_PULL + .1, "amp": .045, "len": .5}]}
ZP = [p for p in PROPS if not p.get("flat")]; bad = zfight_check(ZP); print("z-fight pairs:", len(bad)); [print("  ", ZP[b[0]]["pos"], ZP[b[0]]["size"], ZP[b[1]]["pos"], ZP[b[1]]["size"], b[2:]) for b in bad]
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1); json.dump({"duration": round(DUR, 3), "lines": []}, open(os.path.join(BUILD, "timeline.json"), "w"))
print({k: round(v, 2) for k, v in dict(T_SND=T_SND, T_STOP=T_STOP, T_E=T_E, T_GH0=T_GH0, T_F=T_F, T_EYES=T_EYES, T_FACE1=T_FACE1, T_HAND=T_HAND, T_GRAB=T_GRAB, T_PULL=T_PULL, T_DEAD=T_DEAD, DUR=DUR).items()})

# ---- sound: quiet foley made here (room tone, footsteps, torch clicks and fall) + the user's creepy sound
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(2); mix = np.zeros(N + SR * 3)
def lowpass(x, hz):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (q / hz) ** 4), len(x))
def put(t, x, g=1.0): i = int(t * SR); mix[i:i + len(x)] += x[:len(mix) - i] * g
def hit(d, hz, decay): n = int(d * SR); x = lowpass(rng.normal(size=n), hz) * np.exp(-np.arange(n) / SR / decay); return x / (np.abs(x).max() + 1e-9)
def echo(x, t=.085, k=.35, n=5):                  # bare corridor
    y = np.zeros(len(x) + int(t * n * 1.35 * SR) + 1)
    for i in range(n): o = int(t * i * (1 + .07 * i) * SR); y[o:o + len(x)] += (x if i == 0 else lowpass(x, 2600 / i)) * k ** i
    return y
mix += lowpass(rng.normal(size=len(mix)), 120) * .05 + lowpass(rng.normal(size=len(mix)), 420) * .012
step = math.pi * 1.0 / (V * math.pi / (4 * math.sin(.55)))                                     # the engine's stride at this speed: one footfall per half cycle
def steps(t1, off, g, hz):
    t = off
    while t < t1: put(t, echo(hit(.10, hz * rng.uniform(.85, 1.15), .018) * .8 + .5 * hit(.10, 180, .03)), g * rng.uniform(.8, 1.1)); t += step
steps(T_STOP, .2, .11, 1500)
for o, hz in ((.33, 1200), (.05, 1900), (.47, 1000)): steps(T_SND + .1, o, .07, hz)
click = lambda: hit(.03, 5200, .004)
for t in (T_SND, T_SND + .1, T_SND + .36, T_SND + .47, T_F + .9, T_PULL + .50, T_PULL + .70, T_PULL + .92, T_PULL + 1.08): put(t, click(), .10)
for t, g in ((T_GRAB + .46, .5), (T_GRAB + .78, .28), (T_GRAB + .94, .12)): put(t, echo(hit(.2, 2600, .03) + .6 * hit(.2, 260, .05)), g)
put(T_GRAB - .04, echo(hit(.35, 300, .09), k=.45), .8)                                          # the grab
roll = lowpass(rng.normal(size=int(.6 * SR)), 900) * np.linspace(1, 0, int(.6 * SR)) * (.5 + .5 * np.sin(np.arange(int(.6 * SR)) / SR * 2 * math.pi * 9)); put(T_GRAB + .96, roll / np.abs(roll).max(), .09)
n = int(.7 * SR); u = np.arange(n) / SR; whoosh = (lowpass(rng.normal(size=n), 1800) * np.exp(-((u - .30) / .10) ** 2) + .8 * lowpass(rng.normal(size=n), 260) * np.exp(-((u - .26) / .12) ** 2)); put(T_PULL, echo(whoosh / np.abs(whoosh).max(), k=.4), .45)   # the yank
mix = mix[:N]
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
user = [p for e in ("mp3", "wav", "ogg", "m4a") for p in glob.glob(os.path.join(HERE, "sounds", "creepy." + e))]
if user: x = load(user[0]); x = x / (np.abs(x).max() + 1e-9) * .85; i = int(T_SND * SR); n = min(len(x), N - i); mix[i:i + n] += x[:n]; print("creepy sound:", user[0], f"{len(x) / SR:.1f} s, from {T_SND:.2f} s")
else: print(f"no creepy sound yet: put it at sounds/creepy.mp3 (it starts at {T_SND:.2f} s)")
mix *= np.clip((N - np.arange(N)) / (.25 * SR), 0, 1); mix = np.clip(mix, -1, 1).astype(np.float32)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(BUILD, "voice.wav")], input=mix.tobytes(), check=True)
