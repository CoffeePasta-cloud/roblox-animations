"""Hold-the-elevator skit: three ways to answer "hold the elevator!". Run: python3 shorts/hold-elevator/build_script.py

1 Normal: the guy inside holds the open button; the runner gets in, thumbs up.
2 Evil: the runner is one step away and the guy inside presses close, waving bye-bye.
3 Psychopath (the noob): holds the door, the runner gets in, the noob steps out, flattens itself on the wall beside the door
  and holds the UP call button from outside, so the doors never shut while the runner mashes close inside.
Silent (no voice), 30 fps. Set: sets/elevator.py. Writes script.json + build/timeline.json; exits 1 on z-fighting.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)
from zfight_babylon import report  # noqa: E402
from sets.elevator import *  # noqa: E402,F401,F403
from characters import cast  # noqa: E402

make_decals(HERE)

SKIN_A, SKIN_B = "#CC8E69", "#8D5A3B"
def skin(c):
    return {"head": c, "arms": c, "legs": c, "skin": c}

AWAY = {"noob": [40, 0, 40], "runner": [46, 0, 40], "nice": [52, 0, 40], "evil": [58, 0, 40]}
PANEL = [PX + 1.5, 0, -2.42]        # standing at the inside panel, facing the lobby; the right hand reaches the buttons
START = [0.6, 0, 17.8]            # the runner's start, by the lobby's far right corner
DOOR_IN = [0.3, 0, 1.4]            # just outside the door
INSIDE = [1.2, 0, -4.3]            # where the runner ends up in the cab
WALL_SPOT = [6.9, 0, 1.6]          # the noob flat on the wall, right arm out to the UP button

# ------------------------------------------------------------------ timeline
S1 = 0.0
T_B = 1.4               # cut: the nice guy presses open
T_PRESS1 = 1.6
T_C = 2.6               # cut: two-shot, the runner comes in
T_IN1 = T_C + 0.35      # at the door
T_STOP1 = T_C + 1.0     # inside
T_THUMB1 = T_STOP1 + 0.3
T_SHUT1 = T_THUMB1 + 1.0  # doors close
S2 = T_SHUT1 + 1.3
T_E = S2 + 1.2          # cut: the evil guy's face
T_SMIRK = T_E + 0.3
T_CLOSE2 = T_E + 0.55   # presses close, then waves bye-bye
T_F = T_E + 1.45        # cut: wide, the doors shut in the runner's face
T_BUMP = T_E + 1.8
T_G = T_F + 1.9         # cut: the runner turns round, -_-
S3 = T_G + 1.6
T_PRESS3 = S3 + 0.4
T_I = S3 + 1.4          # cut: the noob holding the door (happy)
T_J = T_I + 0.9         # cut: two-shot, runner inside, thumbs up
T_IN3 = T_J + 0.35
T_STOP3 = T_J + 1.0
T_THUMB3 = T_STOP3 + 0.3
T_K = T_J + 2.0         # cut: wide, the noob walks out ...
T_OUT0 = T_K + 0.25
T_OUT1 = T_OUT0 + 1.1   # ... to beside the door
T_FLAT = T_OUT1 + 0.75  # flat on the wall, presses UP
T_L = T_FLAT + 0.75     # cut: the runner presses close, confused, then angry
T_MASH = T_L + 0.2
T_M = T_L + 1.6         # cut: the slide shot
T_SLIDE0, T_SLIDE1 = T_M + 0.9, T_M + 2.1
T_N = T_M + 3.4         # cut: runner, panicking, mashing
T_O = T_N + 1.3         # cut: the noob's evil face
DUR = T_O + 2.0

# ------------------------------------------------------------------ the doors
keysL, keysR = [], []
def door(t, u, ease="quad"):
    y, z = PROPS_LEAF_Y, -0.15
    keysL.append({"t": round(t, 3), "pos": [round(leaf_x(u), 4), y, z], "ease": ease})
    keysR.append({"t": round(t, 3), "pos": [round(-leaf_x(u), 4), y, z], "ease": ease})
PROPS_LEAF_Y = (DH + 0.1) / 2 + 0.06
door(T_SHUT1, 1); door(T_SHUT1 + 0.9, 0)                       # 1: shut after the thumbs up
door(S2 - 0.01, 0); door(S2, 1, "step")                         # 2: open again (reset)
door(T_CLOSE2 + 0.1, 1); door(T_BUMP - 0.05, 0.0, "quad")       #    shut in his face
door(S3 - 0.01, 0); door(S3, 1, "step")                         # 3: open again (reset)
door(T_OUT1 - 0.2, 1); door(T_FLAT + 0.05, 0.45, "quad")         #    the noob let go: they start to close ...
door(T_FLAT + 0.45, 1, "out")                                    #    ... UP is pressed outside: they open again
jit = T_MASH + 0.05
while jit < DUR - 0.4:                                           # every close jab: a twitch, then wide open again
    door(jit, 1); door(jit + 0.1, 0.9, "out"); door(jit + 0.3, 1, "quad"); jit += 1 / 2.6
door_leaves(keysL, keysR)

glow_btn(PX, OPEN_Y, CZ1 - 0.12, -1, [T_PRESS1 + 0.1, T_SHUT1 - 0.1], "open glow 1")
glow_btn(PX, CLOSE_Y, CZ1 - 0.12, -1, [T_CLOSE2 + 0.05, T_CLOSE2 + 0.5], "close glow 2")
glow_btn(PX, OPEN_Y, CZ1 - 0.12, -1, [T_PRESS3 + 0.1, T_OUT0], "open glow 3", 1)
glow_btn(CALL_X, UP_Y, WZ1 + 0.12, 1, [T_FLAT, 99], "up glow")
glow_btn(PX, CLOSE_Y, CZ1 - 0.12, -1, [T_MASH, 99], "close glow 3", 1)

bad = report(PROPS)

# ------------------------------------------------------------------ characters' moves
def mv(c, t, pos, yaw=None, ease="io", **kw):
    m = {"char": c, "t": round(t, 3), "pos": pos, "ease": ease, **kw}
    if yaw is not None:
        m["yaw"] = yaw
    return m

def step(c, t, pos, yaw):   # teleport (between segments)
    return [mv(c, t - 0.01, AWAY[c] if pos != AWAY[c] else pos, yaw, "step", faceDir=False), mv(c, t, pos, yaw, "step", faceDir=False)]

def run_in(t0, t_mid, t_door, t_stop):
    return [mv("runner", t0, START, PI, "step", faceDir=False),
            mv("runner", t_mid, [0.4, 0, 4.4], None, "linear"),
            mv("runner", t_door, DOOR_IN, None, "linear"),
            mv("runner", t_stop, INSIDE, 0.0, "out", turn=0.4)]

MOVES = [
    # 1
    mv("nice", 0, PANEL, 0.0, faceDir=False), mv("noob", 0, AWAY["noob"], 0.0, faceDir=False), mv("evil", 0, AWAY["evil"], 0.0, faceDir=False),
    *run_in(0, T_C - 0.05, T_IN1, T_STOP1),
    # 2
    mv("nice", S2 - 0.02, PANEL, 0.0, faceDir=False), mv("nice", S2, AWAY["nice"], 0.0, "step", faceDir=False),
    mv("evil", S2 - 0.02, AWAY["evil"], 0.0, faceDir=False), mv("evil", S2, PANEL, 0.0, "step", faceDir=False),
    mv("runner", S2 - 0.02, INSIDE, 0.0, faceDir=False), mv("runner", S2, START, PI, "step", faceDir=False),
    mv("runner", T_F - 0.05, [0.4, 0, 4.4], None, "linear"),
    mv("runner", T_BUMP, [0.4, 0, 2.0], None, "linear"),                # straight into the shut doors
    mv("runner", T_BUMP + 0.25, [0.4, 0, 3.0], PI, "out", faceDir=False),  # bounces back a little
    mv("runner", T_G + 0.1, [0.4, 0, 3.0], PI, faceDir=False),
    mv("runner", T_G + 0.55, [0.4, 0, 3.0], 0.0, "quad", faceDir=False),  # turns round to the camera
    # 3
    mv("evil", S3 - 0.02, PANEL, 0.0, faceDir=False), mv("evil", S3, AWAY["evil"], 0.0, "step", faceDir=False),
    mv("noob", S3 - 0.02, AWAY["noob"], 0.0, faceDir=False), mv("noob", S3, PANEL, 0.0, "step", faceDir=False),
    mv("runner", S3 - 0.02, [0.4, 0, 3.0], 0.0, faceDir=False),
    *run_in(S3, T_J - 0.05, T_IN3, T_STOP3),
    mv("noob", T_OUT0, PANEL, 0.0, faceDir=False),
    mv("noob", T_OUT0 + 0.35, [-0.3, 0, -1.4], None, "linear"),
    mv("noob", T_OUT0 + 0.75, [0.3, 0, 1.9], None, "linear"),
    mv("noob", T_OUT1 - 0.15, [3.6, 0, 3.1], None, "linear"),
    mv("noob", T_OUT1, [4.6, 0, 3.1], 0.0, "out", turn=0.3),     # back to the wall ...
    mv("noob", T_FLAT - 0.1, WALL_SPOT, 0.0, "linear", faceDir=False),   # ... slides along it to the button
    mv("runner", T_FLAT, INSIDE, 0.0, faceDir=False),
    mv("runner", T_L, PANEL, PI / 2 * 0, "io"),                           # to the panel
]
# the runner's turn to the panel: walk there, face the lobby
MOVES[-1]["yaw"] = 0.0

# ------------------------------------------------------------------ actions
A = []
def act(c, anim, t0, t1, **kw):
    A.append({"char": c, "anim": anim, "start": round(t0, 3), "end": round(t1, 3), **kw})
def face(c, f, t0, t1):
    A.append({"char": c, "face": f, "start": round(t0, 3), "end": round(t1, 3)})

# 1 normal
act("runner", "runReach", 0, T_IN1 + 0.1, fadeIn=0.01, fadeOut=0.25, speed=0.85)
act("nice", "pressBtn", T_PRESS1, T_SHUT1, fadeIn=0.3, fadeOut=0.3, lift=0.08, look=0.0, headYaw=-0.3)
face("nice", "happy", 0, S2)
face("runner", "happy", T_STOP1, S2)
act("runner", "thumbsUp", T_THUMB1, T_THUMB1 + 1.0, fadeIn=0.25, fadeOut=0.3)
act("nice", "nod", T_THUMB1 + 0.3, T_THUMB1 + 1.1, fade=0.2)
# 2 evil
act("runner", "runReach", S2, T_BUMP, fadeIn=0.01, fadeOut=0.08, speed=0.85)
act("runner", "scared", T_BUMP, T_G, fadeIn=0.08, fadeOut=0.3)
face("runner", "shocked", T_BUMP - 0.05, T_G + 0.4)
face("runner", "unamused", T_G + 0.4, S3)
face("evil", "cool", S2, T_SMIRK)
face("evil", "evil", T_SMIRK, S3)
act("evil", "pressBtn", T_CLOSE2 - 0.2, T_CLOSE2 + 0.45, fadeIn=0.2, fadeOut=0.15, lift=-0.2, look=0.0, headYaw=-0.35)
act("evil", "waveL", T_CLOSE2 + 0.4, T_G, fadeIn=0.2, fadeOut=0.3)
# 3 psychopath
act("runner", "runReach", S3, T_IN3 + 0.1, fadeIn=0.01, fadeOut=0.25, speed=0.85)
act("noob", "pressBtn", T_PRESS3, T_OUT0, fadeIn=0.3, fadeOut=0.25, lift=0.08, look=0.0, headYaw=-0.3)
face("noob", "happy", S3, T_OUT0 + 0.6)
face("noob", "smug", T_OUT0 + 0.6, T_FLAT)
face("noob", "evil", T_FLAT, 99)
face("runner", "happy", T_STOP3, T_OUT0 + 0.2)
face("runner", "confused", T_OUT0 + 0.2, T_L + 0.7)
face("runner", "angry", T_L + 0.7, T_N + 0.3)
face("runner", "panic", T_N + 0.3, 99)
act("runner", "thumbsUp", T_THUMB3, T_THUMB3 + 0.9, fadeIn=0.25, fadeOut=0.3)
act("noob", "nod", T_THUMB3 + 0.25, T_THUMB3 + 0.9, fade=0.2)
act("noob", "wallSlide", T_OUT1, T_FLAT - 0.1, fadeIn=0.15, fadeOut=0.15)
act("noob", "wallFlat", T_FLAT - 0.25, 99, fadeIn=0.3, reach=1.5, back=-0.22)
act("runner", "pressBtn", T_MASH - 0.2, T_L + 0.75, fadeIn=0.2, fadeOut=0.1, rate=2.6, look=0.0, lift=-0.2)
act("runner", "pressBtn", T_L + 0.75, 99, fadeIn=0.1, rate=2.6, angry=True, look=0.0, lift=-0.2)

# ------------------------------------------------------------------ shots
HH = 0.05
W = {"in": "whip", "whipLen": 0.22, "whipEase": "inOutBack"}
LOBBY_WIDE = {"pos": [2.5, 4.5, -6.9], "target": [0.2, 3.3, 12.0], "fov": 56, "endPos": [2.4, 4.5, -6.6], "focus": "runner", "require": ["runner"]}   # from the back of the cab, out through the doors
PANEL_CAM = {"pos": [2.2, 4.7, 3.9], "target": [-2.2, 4.0, -1.6], "endPos": [2.0, 4.65, 3.5], "fov": 46}
TWO = {"pos": [0.2, 4.5, 10.5], "target": [0.2, 3.7, -3.0], "endPos": [0.2, 4.45, 9.8], "fov": 46}
SHOTS = [
    {"start": 0, **LOBBY_WIDE},                                                                                       # 1: the runner runs in
    {"start": T_B, **PANEL_CAM, "focus": "nice", **W, "whipDir": "left"},                                              # holds open
    {"start": T_C, **TWO, "focus": "runner", "require": ["nice"], **W, "whipDir": "right"},                            # gets in, thumbs up
    {"start": S2, **LOBBY_WIDE, **W, "whipDir": "left"},   # 2: runs at us
    {"start": T_E, **PANEL_CAM, "focus": "evil", **W, "whipDir": "right"},                                             # smirks, presses close, waves bye
    {"start": T_F, "pos": [3.6, 4.3, 9.5], "target": [0.0, 3.6, 0.0], "endPos": [3.3, 4.25, 9.0], "fov": 50, "focus": "runner", **W, "whipDir": "left"},
    {"start": T_G, "pos": [0.4, 4.75, 7.4], "target": [0.4, 4.35, 3.0], "endPos": [0.4, 4.75, 7.0], "fov": 38, "focus": "runner", **W, "whipDir": "up"},
    {"start": S3, **LOBBY_WIDE, **W, "whipDir": "right"},                                                             # 3
    {"start": T_I, **PANEL_CAM, "focus": "noob", **W, "whipDir": "left"},
    {"start": T_J, **TWO, "focus": "runner", "require": ["noob"], **W, "whipDir": "right"},
    {"start": T_K, "pos": [-3.5, 4.6, 13.5], "target": [3.6, 3.4, 0.5], "endPos": [-3.2, 4.55, 13.0], "fov": 54, "focus": "noob", **W, "whipDir": "left"},
    {"start": T_L, **PANEL_CAM, "focus": "runner", **W, "whipDir": "down"},
    {"start": T_M, "pos": [-0.4, 4.3, 10.0], "target": [-1.2, 3.8, -2.0], "fov": 46, "focus": "runner",
     "endPos": [10.5, 4.4, 9.5], "endTarget": [5.4, 3.5, 1.0], "endFov": 50, "moveT": [T_SLIDE0, T_SLIDE1], "moveEase": "quad", "require": ["noob"], **W, "whipDir": "right"},
    {"start": T_N, "pos": [-0.9, 4.65, 2.6], "target": [-1.6, 4.2, -2.5], "endPos": [-1.0, 4.6, 2.2], "fov": 38, "focus": "runner", **W, "whipDir": "left"},
    {"start": T_O, "pos": [5.2, 4.7, 6.6], "target": [6.6, 4.1, 1.6], "endPos": [5.4, 4.65, 5.9], "fov": 46, "focus": "noob", **W, "whipDir": "right"},
]

for p in PROPS:
    p.pop("name", None)
script = {
    "fps": 30,
    "duration": round(DUR, 3),
    "title": "When someone tells you to hold the elevator",
    "labels": [{"start": 0, "end": S2, "text": "Normal:"}, {"start": S2, "end": S3, "text": "Evil:"}, {"start": S3, "end": 99, "text": "Psychopath:"}],
    "bubbles": [{"char": "runner", "start": 0.15, "end": T_B - 0.05, "text": "HOLD THE\nELEVATOR!"},
                {"char": "runner", "start": S2 + 0.1, "end": T_E - 0.05, "text": "HOLD THE\nELEVATOR!"},
                {"char": "runner", "start": S3 + 0.1, "end": T_I - 0.05, "text": "HOLD THE\nELEVATOR!"}],
    "captions": False,
    "transitions": False,
    "autoFrame": False,
    "lighting": "skit",
    "ease": "quad",
    "motionBlur": 1, "motionBlurOn": "in",
    "propSpecular": 0.05,
    "mainCharacter": "noob",
    "characters": {
        "noob": {**cast.noob(), "position": AWAY["noob"], "rotationY": 0, "bob": False},
        "runner": {"outfit": "maleStudent", "accessories": ["shortHair", "roundGlasses"], "colors": skin(SKIN_A), "position": START, "rotationY": PI, "bob": False},
        "nice": {"outfit": "dad", "accessories": ["redCap"], "colors": skin("#EAB892"), "position": PANEL, "rotationY": 0, "bob": False},
        "evil": {"outfit": "maleStudent", "accessories": ["coolHair"], "colors": skin(SKIN_B), "position": AWAY["evil"], "rotationY": 0, "bob": False},
    },
    "actions": A,
    "moves": MOVES,
    "lightingOverrides": {
        "ambient": 0.66, "ambientSky": "#EDE3D0", "ambientGround": "#9A8670",
        "key": 1.3, "keyColor": "#FFE2B8", "keyDir": [0.35, -0.75, -0.6],
        "fill": 0.25, "fillColor": "#CFCBC2", "rim": 0.15, "rimColor": "#FFE0B8", "rimDir": [-0.3, -0.3, -1.0],
        "shadowDarkness": 0.3, "exposure": 1.0, "vignette": 1.4, "bloom": None, "glow": 0.35, "specular": 0,
        "grade": {"globalSaturation": -3, "shadowsHue": 30, "shadowsDensity": 8, "highlightsHue": 40, "highlightsDensity": 10},
    },
    "lights": [
        {"pos": [0, 8.0, -4.0], "color": "#FFF0D8", "intensity": 0.8, "range": 12},    # cab light
        {"pos": [0, 9.5, 6.0], "color": "#FFF2DE", "intensity": 0.5, "range": 18},
        {"pos": [7.0, 9.5, 4.0], "color": "#FFF2DE", "intensity": 0.4, "range": 14},
    ],
    "shots": [{"type": "medium", "move": "static", "handheld": 0, "sway": HH, "follow": False, **sh} for sh in SHOTS],
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
with open(os.path.join(HERE, "build", "timeline.json"), "w") as f:
    json.dump({"duration": script["duration"], "lines": []}, f)
print("duration", round(DUR, 2), "cuts", [round(s["start"], 2) for s in SHOTS])
if bad:
    sys.exit(1)
