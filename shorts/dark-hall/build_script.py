"""dark-hall: "when you playing horror games in a group". Hook: in the torch beam a friend leaps out with a monster grin, the noob screams. They walk on down a dark
corridor, chatting. Out of shot the friends quit the game: he looks back and finds only dashed white outlines blinking on and off. Seriously? Then the dark behind him
turns bright red and Ao Oni stands there, and comes running with flailing arms. The noob just accepts it; everything drops into very slow motion with Ao Oni right behind him, and the video ends before he is reached.
    python3 shorts/dark-hall/build_script.py      writes script.json, build/timeline.json, build/voice.wav (the sounds in sounds/, else silent)"""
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

PI = math.pi; FPS = 60
# ---- timeline (s)
T_POP, T_SCR, T_A = 0.38, 1.0, 1.95               # hook: the friend leaps into the beam / cut: the noob screams / cut: they walk on, laughing
T_B, T_C, T_D = T_A + 2.0, T_A + 3.75, T_A + 5.45  # cuts: the friends chatting / from behind / the noob alone (the friends are gone by then)
T_STOP = T_D + 1.35                               # still talking, he notices how quiet it is and stops
T_E = T_STOP + 1.0                                # cut: over his shoulder
T_TURN = T_E + 0.15                               # he turns round
T_GH0, BLINK, NB = T_TURN + 0.75, 0.4, 4          # the outlines: 0.4 s there, 0.4 s gone, four times
T_F = T_GH0 + (2 * NB - 1) * BLINK + 0.15         # cut: his face: seriously?
T_G = T_F + 2.1                                   # cut: far shot, the dark behind him
T_RED = T_G + 0.9                                 # bright red: Ao Oni stands there
T_M = T_RED + 1.15                                # cut: Ao Oni
T_RUN = T_M + 0.55                                # starts flailing and running
T_S = T_RUN + 0.85                                # cut: the noob's face, Ao Oni coming up behind him
T_END = T_S + 2.2                                 # scene time of the last frame: one more step and he is there
T_SLOW, SLOW, RAMP, LEN = T_S + 1.66, .11, .30, 3.0   # Ao Oni right behind him: everything but the camera drops into very slow motion for LEN s
DUR = T_SLOW + LEN
RATES = [[T_SLOW, 1]] + [[round(T_SLOW + RAMP * k / 6, 3), round(1 + (SLOW - 1) * (k / 6) ** 2 * (3 - 2 * k / 6), 3)] for k in range(1, 7)] + [[DUR + 1, SLOW]]
V, Z0 = 2.6, -1.0                                 # walking speed (studs/s), where the noob stands at the start
zn = lambda t: Z0 + V * max(0, min(t, T_STOP) - T_A)
ZS = zn(99)                                       # where he stops
OFF = {"red": (1.95, -2.3), "mia": (-2.35, -2.5), "max": (-0.35, -4.9)}   # friends, relative to him
LAG = {"red": (0.95, -6.6), "mia": (-2.75, -5.6), "max": (-.95, -8.0)}   # where they stand when they quit (relative to him at T_D)
NX = 0.55                                         # the noob walks a little to one side so every face shows

PROPS, SHAFTS, HALL = dark_hall()

# ---- acting
T_DROP = T_S + .62                                # his hand lets go of the torch
TORCH = {"rArmP": 1.08, "rArmR": 0.02}
act = []
def A(ch, anim, a, b, **kw): act.append({"char": ch, "anim": anim, "start": round(a, 3), "end": round(b, 3), **kw})
def F(ch, face, a, b): act.append({"char": ch, "face": face, "start": round(a, 3), "end": round(b, 3)})
def K(ch, a, b, keys, **kw): A(ch, "keys", a, b, keys=keys, **kw)

ARM = ["rArmP", "rArmR", "rArmT"]
# the torch arm: level while walking, hangs once he sees they have gone
K("noob", -1, T_DROP, [{"t": 0, **TORCH}] + [{"t": 1 + a, "rArmP": p, "rArmR": r} for a, p, r in ((.0, 1.25, .25), (.14, 1.16, -.16), (.30, 1.05, .03), (T_POP, 1.07, .02), (T_POP + .12, 1.22, .08), (T_SCR, 1.15, .05), (T_SCR + .10, 2.3, .3), (T_SCR + .22, 2.0, .5), (T_SCR + .34, 2.5, .2), (T_SCR + .46, 2.1, .5), (T_SCR + .58, 2.5, .25), (T_SCR + .70, 2.2, .45), (T_SCR + .82, 2.45, .3), (T_A, 1.3, .1), (T_A + .3, 1.08, .02))]
  + [{"t": T_STOP + 2.0, **TORCH}, {"t": T_TURN + 2.8, "rArmP": 1.1}, {"t": T_F + 1.7, "rArmP": 1.0}, {"t": T_F + 2.25, "rArmP": .55, "ease": "out"}, {"t": T_RED + 1, "rArmP": .55}, {"t": T_RED + 1.2, "rArmP": .8, "ease": "out"}, {"t": T_DROP + 1, "rArmP": .7}], only=ARM, fade=0.01, breathe=0.6)
HEAD = ["headYaw", "headPitch", "headRoll"]
K("noob", T_SCR - .05, T_A + .25, [{"t": 0, "lArmP": 1.0}] + [{"t": .12 * (i + 1), "ease": "linear", "lArmP": 2.5 - .5 * (i % 2), "lArmR": .25 + .3 * (i % 2), "headYaw": .10 * (-1) ** i, "headPitch": -.16, "lean": -.02, "tilt": .05 * (-1) ** i} for i in range(7)], only=HEAD + ["lArmP", "lArmR", "lean", "tilt"], fadeIn=.05, fadeOut=.25)
K("noob", T_A + .9, T_A + 5.0, [{"t": 0}, {"t": .5, "headYaw": .35, "headPitch": -.03}, {"t": 1.3, "headYaw": .3}, {"t": 1.7, "headYaw": -.05}, {"t": 2.8, "headYaw": -.3}, {"t": 3.5, "headYaw": -.25}, {"t": 4.1}], only=HEAD)
# chats on to nobody, then stops: no answer?
K("noob", T_D, T_TURN + .2, [{"t": 0, "headYaw": .12}, {"t": .5, "headYaw": .3, "headPitch": -.05, "lArmP": .7, "lArmR": .3}, {"t": 1.0, "headYaw": .15, "headPitch": .04, "lArmP": .9, "lArmR": .2}, {"t": T_STOP - T_D, "headYaw": .0, "lArmP": .1}, {"t": T_STOP - T_D + .35, "headRoll": .10}, {"t": T_STOP - T_D + .75, "headYaw": -.42, "headRoll": .05}, {"t": T_TURN - T_D + .15, "headYaw": -.5}],
  only=HEAD + ["lArmP", "lArmR"], fadeIn=.1, fadeOut=.3)
# seriously? a beat of nothing, the free hand goes out, drops again; a slow shake of the head. Then he just stands there
SER = ["headYaw", "headPitch", "headRoll", "lArmP", "lArmR", "lArmT", "tilt", "lean"]
K("noob", T_F - .1, 99, [{"t": 0, "headPitch": -.03}, {"t": .55, "headPitch": -.03}, {"t": .85, "headRoll": .13, "headPitch": .03, "lArmP": .95, "lArmR": .38, "ease": "out"}, {"t": 1.35, "lArmP": .9, "lArmR": .42}, {"t": 1.62, "lArmP": .05, "lArmR": .06, "headPitch": .08, "ease": "in"}, {"t": 2.3, "headRoll": .08, "headPitch": .05},
                             {"t": T_RED - T_F + .05, "headRoll": .05, "headPitch": .04}, {"t": T_RED - T_F + .25, "headYaw": -.12, "headRoll": 0, "headPitch": -.06, "lean": -.04, "lArmP": .2, "lArmR": .15, "ease": "out"}, {"t": T_RED - T_F + .75, "headYaw": -.75, "headPitch": 0}, {"t": T_M - T_F, "headYaw": -.8},
                             {"t": T_S - T_F, "headYaw": -.25}, {"t": T_S - T_F + .35, "headYaw": 0, "headPitch": -.02}, {"t": T_S - T_F + .8, "headPitch": .16, "lean": .05, "lArmR": .05, "lArmP": .05}, {"t": T_S - T_F + 1.2, "headPitch": -.10, "lean": -.05, "headRoll": .05}, {"t": T_S - T_F + 2.3, "headPitch": -.14}], only=SER, fadeIn=.25, fadeOut=.01)
# gives himself up: both arms drift out to the sides
K("noob", T_DROP, 99, [{"t": 0, "rArmP": .7, "rArmR": .05, "lArmP": .05, "lArmR": .05}, {"t": .25, "rArmP": .1, "rArmR": .1}, {"t": .95, "rArmP": .25, "rArmR": .95, "lArmP": .25, "lArmR": .95, "ease": "out"}, {"t": 2.0, "rArmR": 1.0, "lArmR": 1.0}], only=ARM + ["lArmP", "lArmR"], fadeIn=.12)
# faces: the user's new pack (assets/faces/README.md)
def talk_noob(a, b, seq):
    i, t = 0, a
    while t < b - .01: f, d = seq[i % len(seq)]; d = min(d, b - t); F("noob", f, t, t + d); t += d; i += 1
F("noob", "caught1", -1, T_POP + .1); F("noob", "decal_68", T_POP + .1, T_A); F("noob", "decal_84", T_A, T_A + 1.25)   # screams, then sulks
talk_noob(T_A + 1.25, T_D, [("chuckles", .9), ("decal_26", .5), ("chuckles", .7), ("decal_72", .6)])
talk_noob(T_D, T_STOP - .1, [("decal_72", .35), ("decal_26", .3)])
F("noob", "durrr1", T_STOP - .1, T_STOP + .45); F("noob", "i_c_2_my_left", T_STOP + .45, T_F)
F("noob", "decal_55", T_F, T_F + .62); F("noob", "decal_37", T_F + .62, T_RED + .18); F("noob", "flabbergasted", T_RED + .18, T_S + .5); F("noob", "decal_51", T_S + .5, 99)   # blank stare / seriously? / oh. / fine, take me

UP = ["lArmP", "lArmR", "rArmP", "rArmR", "headYaw", "headPitch", "headRoll", "tilt", "lArmT", "rArmT"]
def chat(ch, keys, loop, a=-0.5, b=99.0):            # gestures on the upper body while the legs walk; repeats every `loop` s
    ks = [];  n = int((min(b, T_D + 1) - a) / loop) + 1
    for i in range(n): ks += [{**k, "t": round(k["t"] + i * loop, 3)} for k in keys]
    K(ch, a, b, ks, only=UP, fade=.2)
chat("red", [{"t": 0, "lArmP": .9, "lArmR": .1, "rArmP": .5, "rArmR": .15, "headYaw": -.75, "headPitch": .02, "headRoll": .05}, {"t": .45, "lArmP": 1.2, "rArmP": .35, "rArmR": .3, "headYaw": -.7, "headPitch": -.10, "headRoll": -.08},
             {"t": .95, "lArmP": .8, "lArmR": .15, "rArmP": .55, "rArmR": .1, "headYaw": -.8, "headPitch": .05}, {"t": 1.4, "lArmP": 1.1, "lArmR": .1, "rArmP": .7, "rArmR": .2, "headYaw": -.55, "headRoll": .1}], 1.9, a=T_A - .1)
chat("mia", [{"t": 0, "lArmP": .35, "lArmR": .1, "rArmP": .35, "rArmR": .15, "headYaw": .3, "headPitch": .05, "headRoll": .10}, {"t": .5, "rArmP": 2.1, "rArmR": -.42, "lArmP": .25, "headYaw": .2, "headPitch": .16, "headRoll": .05},
             {"t": 1.25, "rArmP": 2.05, "rArmR": -.42, "headYaw": .25, "headPitch": -.08, "headRoll": .12}, {"t": 1.7, "rArmP": .6, "rArmR": .2, "lArmP": .6, "lArmR": .25, "headYaw": .4, "headPitch": 0}], 2.25)
chat("max", [{"t": 0, "lArmP": .4, "lArmR": .3, "rArmP": .5, "rArmR": .3, "headYaw": .25, "headPitch": -.18}, {"t": .22, "headPitch": -.05, "lArmP": .5}, {"t": .44, "headPitch": -.2, "rArmP": .7}, {"t": .66, "headPitch": -.06}, {"t": .88, "headPitch": -.2, "headYaw": .1},
             {"t": 1.4, "rArmP": 1.5, "rArmR": .35, "lArmP": .2, "headYaw": -.3, "headPitch": .0}, {"t": 1.9, "rArmP": 1.35, "rArmR": .55, "headYaw": -.3}], 2.45)
def talkfaces(ch, seq, a=T_A):                    # quick mouth changes read as chatter with the sound off
    i, t = 0, a
    while t < T_D + .1: f, d = seq[i % len(seq)]; F(ch, f, t, t + d); t += d; i += 1
# Red's prank: leaps in from the side, claws up, monster grin
K("red", -1, T_SCR, [{"t": 0, "lArmP": 3.0, "rArmP": 3.0, "lArmR": 0, "rArmR": 0}, {"t": 1 + T_POP, "lArmP": 3.0, "rArmP": 3.0, "headRoll": .18}, {"t": 1 + T_POP + .1, "lArmP": 2.1, "rArmP": 2.1, "lArmR": .6, "rArmR": .6, "lean": .12}] + [{"t": 1 + T_POP + .1 * (i + 2), "lArmP": 2.05 + .22 * (-1) ** i, "rArmP": 2.05 - .22 * (-1) ** i, "lArmR": .55, "rArmR": .55, "headRoll": .14 * (-1) ** i, "lean": .14, "headPitch": -.08} for i in range(5)], fade=.01)
F("red", "sus", -1, T_SCR); F("red", "openly", T_SCR, T_A)
talkfaces("red", [("decal_26", .24), ("decal_72", .3), ("decal_26", .2), ("openly", .8), ("decal_36", .4), ("decal_94", .5)])
talkfaces("mia", [("lashes_joy_pink", 1.5), ("lashes_wow", .14), ("lashes_joy_pink", .5), ("lashes_wow", .16), ("lashes_joy_pink", 1.1), ("lashes_wow", .2)], -.5)
talkfaces("max", [("decal_72", .5), ("chuckles", .35), ("decal_46", .7), ("decal_26", .25), ("openly", .6), ("decal_43", .4)], -.5)

# ---- where everybody is
mv = []
def M(ch, t, pos, **kw): mv.append({"char": ch, "t": round(t, 4), "pos": [round(v, 4) for v in pos], **kw})
M("noob", -2, [NX, Z0], faceDir=False, yaw=0); M("noob", T_A, [NX, Z0], ease="linear", faceDir=False, yaw=0); M("noob", T_STOP - .3, [NX, zn(T_STOP - .3)], ease="linear", faceDir=False, yaw=0); M("noob", T_STOP, [NX * .7, zn(T_STOP) - .25], ease="out", faceDir=False, yaw=0)
ZS = zn(T_STOP) - .25; XS = NX * .7
M("noob", T_TURN, [XS, ZS], faceDir=False, yaw=0); M("noob", T_TURN + .75, [XS, ZS], faceDir=False, yaw=PI, turn=.75)
for c, (dx, dz) in OFF.items():
    
    if c == "red":                                # the leap: from the dark at the side into the beam, a hop, then back to his place during the next cut
        M(c, -2, [NX + 2.6, 0, Z0 - 1.5], faceDir=False, yaw=PI); M(c, T_POP, [NX + 2.6, 0, Z0 - 1.5], faceDir=False, yaw=PI); M(c, T_POP + .09, [NX + 1.6, .55, Z0 + 3.9], ease="linear", faceDir=False, yaw=PI); M(c, T_POP + .18, [NX + .0, 0, Z0 + 3.5], ease="linear", faceDir=False, yaw=PI); M(c, T_SCR, [NX, 0, Z0 + 3.2], faceDir=False, yaw=PI); M(c, T_SCR + .01, [NX + dx, 0, Z0 + dz], ease="step", faceDir=False, yaw=0)
    else: M(c, -2, [NX + dx, Z0 + dz], faceDir=False, yaw=0)
    M(c, T_A, [NX + dx, Z0 + dz], ease="linear", faceDir=False, yaw=0); M(c, T_C + .8, [NX + dx, zn(T_C + .8) + dz], ease="linear", faceDir=False, yaw=0)
    lx, lz = LAG[c]; M(c, T_D - .002, [NX + dx, zn(T_D) + dz], ease="linear", faceDir=False, yaw=0); M(c, T_D - .001, [lx, zn(T_D) + lz], ease="step", faceDir=False, yaw=0)      # with him until the cut; where they quit, they had fallen behind

# ---- Ao Oni (the user's model): stands in the red light, twitches, then comes running, arms flailing every which way
SC, ZM = 1.6, ZS + 22.0                           # 10.7 studs tall; where he stands
mon = [{"t": T_RED - .1, "pos": [0, 0, ZM], "rot": [0, PI, 0], "lit": 1, "lArmP": .05, "rArmP": .05, "lArmR": .06, "rArmR": .06, "headR": 0, "headP": .0, "lean": 0}, {"t": T_RED + .55, "headR": 0}, {"t": T_RED + .62, "headR": .22, "ease": "out"}, {"t": T_M + .2, "headR": .22}, {"t": T_M + .28, "headR": -.2, "ease": "out"}, {"t": T_RUN - .08, "headR": -.2, "lean": .06}]
ZB = ZS + 18.5; ZE = ZS + 5.0                     # his place at the cut to the noob's face, and at the last frame
def run(t):                                       # a running pose at time t: legs scissor, arms whip round in big uneven circles, head rattles
    w = 2 * PI * 3.6 * t; a = 2 * PI * 4.6 * t; u = min(1, (t - T_RUN) / .18)
    z = ZM - 8.5 * max(0, t - T_RUN) if t < T_S else ZB + (ZE - ZB) * (t - T_S) / (T_END - T_S)
    return {"t": round(t, 4), "ease": "linear", "pos": [round(.35 * math.sin(w / 2), 3), round(.32 * abs(math.sin(w)), 3), round(z, 3)], "rot": [0, round(PI + .07 * math.sin(w / 2), 3), 0], "lLegP": round(u * 1.0 * math.sin(w), 3), "rLegP": round(-u * 1.0 * math.sin(w), 3),
            "lArmP": round(u * (2.1 + 1.15 * math.sin(a)), 3), "rArmP": round(u * (2.1 + 1.15 * math.sin(a + 2.5)), 3), "lArmR": round(u * (.55 + .5 * math.cos(a)), 3), "rArmR": round(u * (.55 + .5 * math.cos(a + 2.5)), 3),
            "headR": round(.20 * math.sin(a * .8), 3), "headY": round(.16 * math.sin(a * .55 + 1), 3), "headP": round(-.05 + .10 * math.sin(w), 3), "lean": .20 * u, "twist": round(.28 * math.sin(w), 3), "roll": round(.10 * math.sin(w / 2 + .6), 3)}
k0 = math.ceil(T_RUN * 60); KT = [k / 60 for k in range(k0, int(T_END * 60) + 30)]; KT = sorted(set([k for k in KT if k < T_SLOW] + [T_SLOW + k / 360 for k in range(int((T_END - T_SLOW) * 360))] + [T_S - .002, T_S]))   # finer where it is seen in slow motion
mon += [run(t) for t in KT]
CREATURES = [{"id": "oni", "file": "/assets/creatures/ao_oni.json", "scale": SC, "keys": mon, "show": [T_RED, 99], "tremble": 0, "env": .25}]
# the red light: where he stands the corridor is suddenly bright red; it stays on him as he runs
RED = [[0, 0, "step"], [T_RED, 1, "step"], [T_RED + .06, .25, "step"], [T_RED + .11, 1, "step"]]; rk = lambda k: [[t, round(v * k, 3), *e] for t, v, *e in RED]
LIGHTS = [{"pos": [0, 11.5, -3.5], "follow": "oni", "color": "#FF1408", "intensity": 0, "range": 30, "spec": .8, "except": ["oni"], "keys": rk(26)}, {"pos": [0, 5.0, -7.0], "follow": "oni", "color": "#FF2A18", "intensity": 0, "range": 26, "spec": .5, "except": ["oni"], "keys": rk(12)},
          {"pos": [0, 12, 4], "follow": "oni", "color": "#FF1408", "intensity": 0, "range": 30, "spec": .8, "only": ["oni"], "keys": rk(14)},
          {"pos": [1.5, 9.5, -11], "follow": "oni", "color": "#B8A8FF", "intensity": 0, "range": 34, "spec": .6, "only": ["oni"], "keys": rk(3.2)},          # keeps his own purple readable in all that red
          {"pos": [XS + 2.5, 7.5, ZS - 7.5], "color": "#FFD9C0", "intensity": 0, "range": 16, "spec": .2, "only": ["noob"], "keys": [[0, 0, "step"], [T_F, .9, "step"], [99, .9]]},
          {"pos": [NX - 1.5, 3.6, Z0 - .5], "color": "#FFE2B8", "intensity": 2.2, "range": 9, "spec": .2, "only": ["red"], "keys": [[0, 2.2, "step"], [T_SCR, 0, "step"], [99, 0]]}]   # the torch full in the prankster's face
SHAFTS += [{"o": [-5.5, 13, ZM - 7], "a": [0, 0, 13], "b": [11, 0, 0], "dir": [0, -1, 0], "len": 13, "color": "#FF1A0A", "k": .06, "keys": rk(1) + [[T_S, 1], [T_S + .01, .5]]}]

# ---- torch: blinks at the sound, falls when he is grabbed, rolls round to light the corridor behind him, dies
B = lambda t, *s: [[round(t + dt, 3), v, "step"] for dt, v in s]
flick = [[0, .0, "step"], [.05, 1, "step"], [.11, .3, "step"], [.17, 1, "step"]] + B(T_RED - .1, (0, .3), (.06, 1), (.1, .2), (.2, 1))
FLASH = {"char": "noob", "joint": "rsh", **grip("rsh", TORCH, pos=[-1.5, 2.93, 1.75], rot=[13, 0, 0]), "intensity": 5200, "angle": 1.05, "inner": .30, "beam": 1.5, "bounce": 3.8, "flicker": flick, "hall": {"min": HALL["min"], "max": HALL["max"]},
         # slips out of his hand when he gives up, falls in front of him and rolls
         "drop": {"t": T_DROP, "keys": [{"t": T_DROP + .30, "pos": [XS + 1.55, .42, ZS - 1.5], "rot": [.5, PI - .5, .6], "ease": "in"}, {"t": T_DROP + .46, "pos": [XS + 1.5, .9, ZS - 1.8], "rot": [-.2, PI - 1.0, 1.2], "ease": "out"}, {"t": T_DROP + .62, "pos": [XS + 1.4, .37, ZS - 2.0], "rot": [-.07, PI - 1.4, 1.6], "ease": "in"}, {"t": T_DROP + 1.3, "pos": [XS + 1.2, .37, ZS - 2.2], "rot": [-.07, PI - 2.0, 2.6], "ease": "out"}]}}

# ---- shots
def S(t, whip=None, **kw): return {"start": round(t, 3), "type": "medium", "focus": "noob", "move": "static", "handheld": 1.0, "follow": False, "moveEase": "linear", **({"in": "whip", "whipLen": .25, "whipEase": "inOutBack", "whipDir": whip} if whip else {"in": "cut"}), **kw}
REQ = ["noob", "red", "mia", "max"]
def track(t0, t1, pos, target, drift=(0, 0, 0)):  # the camera walks with them
    return {"pos": [pos[0], pos[1], round(zn(t0) + pos[2], 3)], "target": [target[0], target[1], round(zn(t0) + target[2], 3)], "endPos": [pos[0] + drift[0], pos[1] + drift[1], round(zn(t0) + V * (t1 - t0) + pos[2] + drift[2], 3)], "endTarget": [target[0], target[1], round(zn(t0) + V * (t1 - t0) + target[2], 3)]}
SHOTS = [S(0, pos=[NX - .15, 5.0, Z0 - .6], target=[NX, 4.5, Z0 + 4], endPos=[NX - .1, 4.95, Z0 - .9], endTarget=[NX + .05, 4.55, Z0 + 4], moveT=[T_POP, T_SCR], moveEase="quad", fov=56, focus="red", handheld=1.3),          # his own eyes: the beam in the dark
         S(T_SCR, "right", pos=[NX + .3, 4.6, Z0 + 7.2], target=[NX, 4.5, Z0], endPos=[NX + .15, 4.6, Z0 + 4.9], endTarget=[NX, 4.6, Z0], moveT=[T_SCR + .1, T_SCR + .55], moveEase="outBack", fov=50, require=["mia", "max"], handheld=1.3),
         S(T_A, "left", **track(T_A, T_B, (-1.0, 3.5, 11.0), (.1, 4.3, 0), (.5, 0, -1.2)), fov=52, require=REQ),
         S(T_B, "right", **track(T_B, T_C, (-.3, 6.1, 6.9), (.1, 4.1, -3.4), (.3, 0, 0)), fov=58, focus="red", require=["mia", "max", "red"]),
         S(T_C, "left", **track(T_C, T_D, (1.0, 9.2, -13.0), (.1, 2.9, 5), (-.7, -.2, .8)), fov=54, require=REQ),
         S(T_D, "right", **{**track(T_D, T_STOP, (-.1, 5.5, 7.4), (.25, 4.3, 0)), "moveT": [T_D, T_STOP]}, fov=46),
         S(T_E, "left", pos=[XS - 1.9, 6.2, ZS + 7.6], target=[XS - 1.0, 3.9, ZS - 5], endPos=[XS - 1.8, 6.1, ZS + 7.1], endTarget=[XS - 1.0, 3.9, ZS - 5], fov=61, moveT=[T_E, T_F], moveEase="quad", handheld=.7),
         S(T_F, "right", pos=[XS + .5, 4.75, ZS - 7.0], target=[XS, 4.5, ZS], endPos=[XS + .35, 4.7, ZS - 6.1], endTarget=[XS, 4.6, ZS], fov=44, moveT=[T_F, T_G], moveEase="quad"),
         S(T_G, "up", pos=[-.6, 6.6, ZS - 12.5], target=[0, 5.3, ZS], endPos=[-.5, 6.7, ZS - 11.5], endTarget=[0, 5.5, ZS], fov=54, moveT=[T_G, T_M], moveEase="quad"),
         S(T_M, "left", pos=[1.3, 2.9, ZS + 5.0], target=[0, 6.3, ZM], endPos=[1.0, 2.7, ZS + 2.6], endTarget=[0, 6.3, ZM - 4], fov=52, moveT=[T_M, T_S], moveEase="quad", focus="red", handheld=1.4),
         S(T_S, "right", pos=[XS + .8, 5.2, ZS - 7.6], target=[XS, 5.3, ZS], endPos=[XS + .45, 4.8, ZS - 6.3], endTarget=[XS - .05, 5.75, ZS], fov=50, moveT=[T_S, DUR], moveEase="linear")]

chars = {"noob": {**cast.noob(), "position": [NX, 0, zn(0)], "rotationY": 0, "bob": False}}
for c, fn in (("red", cast.friend_red), ("mia", cast.friend_mia), ("max", cast.friend_max)): chars[c] = {**fn(), "position": [NX + OFF[c][0], 0, zn(0) + OFF[c][1]], "rotationY": 0, "bob": False}

script = {"fps": FPS, "duration": round(DUR, 3), "pbr": True, "lighting": "darkhall", "motionBlur": 1, "motionBlurOn": "in", "lightingOverrides": {"fog": [17, 36]}, "fogKeys": [[0, [17, 36]], [T_RED, [24, 52]]], "title": "when you playing horror games\nin a group", "captions": False, "slowmo": [{"start": T_S, "end": round(DUR + 1, 3), "rates": RATES}], "transitions": False, "autoFrame": False, "ease": "quad", "mainCharacter": "noob", "environment": {"groundY": -1.5, "sky": ["#000000", "#000000"]},
          "characters": chars, "actions": act, "moves": mv, "props": PROPS, "shafts": SHAFTS, "shots": SHOTS, "flashlight": FLASH, "creatures": CREATURES, "lights": LIGHTS,
          "ghosts": [{"chars": ["red", "mia", "max"], "t0": round(T_D - .001, 3), "dash": [30, 20], "width": 6, "flicker": [[round(T_GH0 + i * BLINK, 3), 1 - i % 2, "step"] for i in range(2 * NB)], "front": ["noob"]}],
          "shakes": [{"t": T_POP + .12, "amp": .07, "len": .6}, {"t": T_SCR + .15, "amp": .035, "len": .9}, {"t": T_RED, "amp": .045, "len": .7}] + [{"t": round(T_RUN + i * .28, 3), "amp": round(.016 + .004 * i, 3), "len": .3} for i in range(int((T_SLOW - T_RUN) / .28))]}
ZP = [p for p in PROPS if not p.get("flat")]; bad = zfight_check(ZP); print("z-fight pairs:", len(bad)); [print("  ", ZP[b[0]]["pos"], ZP[b[0]]["size"], ZP[b[1]]["pos"], ZP[b[1]]["size"], b[2:]) for b in bad]
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1); json.dump({"duration": round(DUR, 3), "lines": []}, open(os.path.join(BUILD, "timeline.json"), "w"))
print({k: round(v, 2) for k, v in dict(T_A=T_A, T_B=T_B, T_C=T_C, T_D=T_D, T_STOP=T_STOP, T_E=T_E, T_GH0=T_GH0, T_F=T_F, T_G=T_G, T_RED=T_RED, T_M=T_M, T_RUN=T_RUN, T_S=T_S, T_SLOW=T_SLOW, DUR=DUR).items()})

# ---- only the sounds the user asked for
# sound: the friend's deep distorted scream, the noob's girly shriek, Ao Oni's distorted scream while he runs (cut dead when the slow motion starts), a sting when he appears, a blip each time the outlines show; the rest is silent
SND = [("friend_raah", T_POP - .03, T_SCR + .12, -10, .03), ("noob_scream", T_SCR, T_A + .22, 9, .07), ("monster_scream", T_RUN, T_SLOW + .04, -14, 0),
       ("monster_sting", T_RED, T_RED + 1.4, -1, .015)] + [("outline_blip", T_GH0 + 2 * i * BLINK, T_GH0 + 2 * i * BLINK + .3, 0, .09) for i in range(NB)]   # file, from, to, gain dB, skipped at the start of the file
fl = [f"[{i}]aresample=48000,aformat=channel_layouts=mono,atrim={p}:{p + b - a:.3f},asetpts=N/SR/TB,volume={g}dB,afade=t=in:d=0.005,afade=t=out:st={b - a - (.04 if n == 'monster_scream' else .15):.3f}:d={.04 if n == 'monster_scream' else .15},adelay={round(a * 1000)}[s{i}]" for i, (n, a, b, g, p) in enumerate(SND)]
fl.append("".join(f"[s{i}]" for i in range(len(SND))) + f"amix={len(SND)}:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:{DUR:.3f}[o]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum((["-i", os.path.join(HERE, "sounds", n + ".mp3")] for n, *_ in SND), []), "-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "48000", os.path.join(BUILD, "voice.wav")], check=True)
