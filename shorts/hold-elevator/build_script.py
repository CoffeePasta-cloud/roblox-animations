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
YAW_PANEL = 0.0                    # facing the door; the panel is on the wall to its right
PANEL = [PXF + 0.04 + 3.2, 0, PZ]  # right arm straight out sideways reaches the buttons
BACK = [-1.5, 0, -6.4]
EVIL_AT = [PANEL[0], 0, PZ - 0.55]   # a little further back: the edge of his fist on the close button, the button still in view             # stepped back, back against the cab's back wall (clear of the handrail)
START = [0.6, 0, 17.8]             # the runner's start, at the lobby's far end
MID = [0.1, 0, 4.4]
DOOR_IN = [0.0, 0, 1.4]            # just outside the door
INSIDE = [1.4, 0, -3.6]           # where the runner ends up in the cab
WALL_SPOT = [7.0, 0, 1.6]          # the noob flat on the wall, the edge of its right hand against the UP button
YAW_TO_BACK = round(math.atan2(BACK[0] - INSIDE[0], BACK[2] - INSIDE[2]), 4)

# ------------------------------------------------------------------ timeline
# 1 normal: he holds open; as the runner comes in he lets go and steps back against the back wall; they nod to each other
T_B = 1.4               # cut: the nice guy holding open
T_PRESS1 = 1.55
T_C = 2.6               # cut: from the lobby, the runner comes in
T_IN1 = T_C + 0.35      # at the door
T_STOP1 = T_C + 1.5     # inside
T_SHUT1 = T_C + 2.1     # doors close
S2 = T_C + 3.5
# 2 evil
T_E = S2 + 1.2          # cut: the evil guy at the panel
T_CLOSE2 = T_E + 0.35   # presses close (kissy face, left hand behind his back)
T_F = T_E + 0.9         # cut: the doors shut in the runner's face
T_BUMP = T_F + 0.35
T_G = T_F + 1.9         # cut: the runner turns round, -_-
S3 = T_G + 1.6
# 3 psychopath
T_PRESS3 = S3 + 0.4
T_I = S3 + 1.4          # cut: the noob holding open
T_J = T_I + 0.9         # cut: the runner comes in, the noob steps back, nods
T_IN3 = T_J + 0.35
T_STOP3 = T_J + 1.5
T_K = T_J + 2.3         # cut: the noob walks out (walking, not running) and leaves the frame
T_OUT0 = T_K + 0.15
T_DOOR = T_OUT0 + 1.6
T_EXIT = T_OUT0 + 2.6
T_L = T_EXIT + 0.4      # cut: inside, the doors start to close ... then open again by themselves
T_FLAT = T_OUT0 + 3.9   # (off screen) the noob is flat on the wall, holding UP
T_TOPANEL = T_FLAT + 0.45
T_L2 = T_FLAT + 1.3     # cut: the runner mashes close
T_MASH = T_L2 + 0.05
T_M = T_L2 + 1.7        # cut: the slide shot: the runner, then right to the noob on the wall
T_SLIDE0, T_SLIDE1 = T_M + 0.9, T_M + 2.1
T_N = T_M + 3.4         # cut: runner, panicking, mashing
T_O = T_N + 1.3         # cut: the noob's face
DUR = T_O + 2.0

# ------------------------------------------------------------------ the doors
keysL, keysR = [], []
LEAF_Y = (DH + 0.1) / 2 + 0.06
def door(t, u, ease="quad"):
    keysL.append({"t": round(t, 3), "pos": [round(leaf_x(u), 4), LEAF_Y, -0.15], "ease": ease})
    keysR.append({"t": round(t, 3), "pos": [round(-leaf_x(u), 4), LEAF_Y, -0.15], "ease": ease})
door(T_SHUT1, 1); door(T_SHUT1 + 0.9, 0)                       # 1: shut once they're in
door(S2 - 0.01, 0); door(S2, 1, "step")                         # 2: open again (reset)
door(T_CLOSE2 + 0.1, 1); door(T_BUMP - 0.03, 0.0, "quad")       #    shut in his face
door(S3 - 0.01, 0); door(S3, 1, "step")                         # 3: open again (reset)
door(T_EXIT - 0.2, 1); door(T_FLAT, 0.4, "linear")              #    the noob let go: they start to close ...
door(T_FLAT + 0.35, 1, "out")                                    #    ... UP is held outside: they open again
jit = T_MASH + 0.1
while jit < DUR - 0.4:                                           # every close jab: a twitch, then wide open again
    door(jit, 1); door(jit + 0.1, 0.9, "out"); door(jit + 0.3, 1, "quad"); jit += 1 / 2.6
door_leaves(keysL, keysR)

GB = PXF + 0.04
glow_btn(GB, OPEN_Y, PZ, 1, [T_PRESS1 + 0.1, T_C + 0.1], "open glow 1", axis="x", d=0.46)
glow_btn(GB, CLOSE_Y, PZ, 1, [T_CLOSE2 + 0.05, T_F + 1.0], "close glow 2", axis="x", d=0.46)
glow_btn(GB, OPEN_Y, PZ, 1, [T_PRESS3 + 0.1, T_J + 0.1], "open glow 3", 1, axis="x", d=0.46)
glow_btn(CALL_X, UP_Y, WZ1 + 0.12, 1, [T_FLAT, 99], "up glow")
glow_btn(GB, CLOSE_Y, PZ, 1, [T_MASH, 99], "close glow 3", 1, axis="x", d=0.46)

bad = report(PROPS)

# ------------------------------------------------------------------ characters' moves
def mv(c, t, pos, yaw=None, ease="io", **kw):
    m = {"char": c, "t": round(t, 3), "pos": pos, "ease": ease, **kw}
    if yaw is not None:
        m["yaw"] = yaw
    return m

def run_in(t0, t_mid, t_door, t_stop):
    return [mv("runner", t0, START, PI, "step", faceDir=False),
            mv("runner", t_mid, MID, None, "linear"),
            mv("runner", t_door, DOOR_IN, None, "linear"),
            mv("runner", t_stop, INSIDE, 0.0, "out", turn=0.45)]   # walks in, then turns to face the door

def step_back(c, t):   # lets go of the button and steps back (no turn first) against the back wall, facing the door
    return [mv(c, t, PANEL, YAW_PANEL, faceDir=False), mv(c, t + 0.7, BACK, 0.0, "quad", faceDir=False)]

MOVES = [
    # 1
    mv("nice", 0, PANEL, YAW_PANEL, faceDir=False), mv("noob", 0, AWAY["noob"], 0.0, faceDir=False), mv("evil", 0, AWAY["evil"], 0.0, faceDir=False),
    *run_in(0, T_C - 0.05, T_IN1, T_STOP1),
    *step_back("nice", T_C + 0.05),
    # 2
    mv("nice", S2 - 0.02, BACK, 0.0, faceDir=False), mv("nice", S2, AWAY["nice"], 0.0, "step", faceDir=False),
    mv("evil", S2 - 0.02, AWAY["evil"], 0.0, faceDir=False), mv("evil", S2, EVIL_AT, YAW_PANEL, "step", faceDir=False),
    mv("runner", S2 - 0.02, INSIDE, 0.0, faceDir=False), mv("runner", S2, START, PI, "step", faceDir=False),
    mv("runner", T_F - 0.05, [0.4, 0, 6.6], None, "linear"),
    mv("runner", T_BUMP, [0.4, 0, 2.0], None, "linear"),                # straight into the shut doors
    mv("runner", T_BUMP + 0.25, [0.4, 0, 3.0], PI, "out", faceDir=False),  # bounces back a little
    mv("runner", T_G + 0.1, [0.4, 0, 3.0], PI, faceDir=False),
    mv("runner", T_G + 0.55, [0.4, 0, 3.0], 0.0, "quad", faceDir=False),  # turns round to the camera
    # 3
    mv("evil", S3 - 0.02, EVIL_AT, YAW_PANEL, faceDir=False), mv("evil", S3, AWAY["evil"], 0.0, "step", faceDir=False),
    mv("noob", S3 - 0.02, AWAY["noob"], 0.0, faceDir=False), mv("noob", S3, PANEL, YAW_PANEL, "step", faceDir=False),
    mv("runner", S3 - 0.02, [0.4, 0, 3.0], 0.0, faceDir=False),
    *run_in(S3, T_J - 0.05, T_IN3, T_STOP3),
    *step_back("noob", T_J + 0.05),
    mv("noob", T_OUT0, BACK, 0.0, faceDir=False),                         # walks out (a walk, ~4 studs/s) ...
    mv("noob", T_OUT0 + 0.8, [-1.4, 0, -3.2], None, "linear"),
    mv("noob", T_DOOR, [0.4, 0, 0.0], None, "linear"),
    mv("noob", T_DOOR + 0.4, [0.7, 0, 2.0], None, "linear"),
    mv("noob", T_EXIT, [3.4, 0, 3.2], None, "linear"),                    # ... out of the frame to the right
    mv("noob", T_EXIT + 0.4, [4.9, 0, 3.0], 0.0, "linear", turn=0.3),     # (off screen) back to the wall ...
    mv("noob", T_FLAT - 0.1, WALL_SPOT, 0.0, "linear", faceDir=False),   # ... slides along it to the button
    mv("runner", T_TOPANEL, INSIDE, 0.0, faceDir=False),
    mv("runner", T_TOPANEL + 0.9, PANEL, YAW_PANEL, "io", turn=0.3),      # to the panel
]

# ------------------------------------------------------------------ actions
A = []
def act(c, anim, t0, t1, **kw):
    A.append({"char": c, "anim": anim, "start": round(t0, 3), "end": round(t1, 3), **kw})
def face(c, f, t0, t1):
    A.append({"char": c, "face": f, "start": round(t0, 3), "end": round(t1, 3)})
def nods(inside, t_in, t_stop):
    """The one inside nods to the runner coming in; the runner nods back while still walking in (head only)."""
    act(inside, "nod", t_in + 0.45, t_in + 1.05, fade=0.15, headOnly=True, headYaw=0.35)
    act("runner", "nod", t_in + 0.6, t_stop + 0.1, fade=0.15, headOnly=True, headYaw=0.55, speed=0.8)

# 1 normal
act("runner", "runReach", 0, T_IN1 + 0.1, fadeIn=0.01, fadeOut=0.3, speed=0.85)
act("nice", "pressBtn", T_PRESS1, T_C + 0.15, fadeIn=0.3, fadeOut=0.25, side=True, lift=0.1, headYaw=0.1)
face("nice", "happy", 0, S2)
face("runner", "happy", T_IN1, S2)
nods("nice", T_IN1, T_STOP1)
# 2 evil: kissy face pressing close, left hand behind his back
act("runner", "runReach", S2, T_BUMP, fadeIn=0.01, fadeOut=0.08, speed=0.85)
act("runner", "scared", T_BUMP, T_G, fadeIn=0.08, fadeOut=0.3)
face("runner", "shocked", T_BUMP - 0.05, T_G + 0.4)
face("runner", "unamused", T_G + 0.4, S3)
face("evil", "cool", S2, T_CLOSE2 - 0.15)
face("evil", "kissy", T_CLOSE2 - 0.15, S3)
act("evil", "pressBtn", T_E - 0.1, T_CLOSE2 - 0.25, fadeIn=0.1, fadeOut=0.25, side=True, lift=0.35, headYaw=0.15, behind=True)   # hand raised ...
act("evil", "pressBtn", T_CLOSE2 - 0.25, S3, fadeIn=0.25, side=True, lift=-0.36, headYaw=0.15, behind=True)                      # ... then on close
# 3 psychopath
act("runner", "runReach", S3, T_IN3 + 0.1, fadeIn=0.01, fadeOut=0.3, speed=0.85)
act("noob", "pressBtn", T_PRESS3, T_J + 0.15, fadeIn=0.3, fadeOut=0.25, side=True, lift=0.1, headYaw=0.1)
face("noob", "happy", S3, T_OUT0)
face("noob", "sideeye", T_FLAT - 0.6, 99)
nods("noob", T_IN3, T_STOP3)
face("runner", "happy", T_IN3, T_OUT0 + 0.3)
face("runner", "confused", T_OUT0 + 0.3, T_L + 0.5)
face("runner", "smile", T_L + 0.5, T_FLAT + 0.1)        # relieved: alone, the doors closing
face("runner", "confused", T_FLAT + 0.1, T_L2 + 0.8)
face("runner", "angry", T_L2 + 0.8, T_N + 0.3)
face("runner", "panic", T_N + 0.3, 99)
act("runner", "nod", T_OUT0 + 0.3, T_EXIT, fade=0.3, headOnly=True, headYaw=0.0, speed=0.01)   # watches the noob go (head turned)
act("noob", "wallSlide", T_EXIT + 0.4, T_FLAT - 0.1, fadeIn=0.15, fadeOut=0.15)
act("noob", "wallFlat", T_FLAT - 0.25, 99, fadeIn=0.3, reach=1.5, back=-0.3)
act("runner", "pressBtn", T_MASH - 0.25, T_L2 + 0.8, fadeIn=0.25, fadeOut=0.1, rate=2.6, side=True, lift=-0.2, headYaw=-0.5)
act("runner", "pressBtn", T_L2 + 0.8, 99, fadeIn=0.1, rate=2.6, angry=True, side=True, lift=-0.2, headYaw=-0.2)

# ------------------------------------------------------------------ shots
HH = 0.05
W = {"in": "whip", "whipLen": 0.22, "whipEase": "inOutBack"}
INCAB = {"pos": [2.5, 4.5, -6.9], "target": [0.2, 3.3, 12.0], "fov": 56, "endPos": [2.4, 4.5, -6.6], "focus": "runner", "require": ["runner"]}   # from the back of the cab, out through the doors
PANEL_CAM = {"pos": [2.4, 4.7, 5.4], "target": [-1.9, 3.9, -2.2], "endPos": [2.25, 4.65, 4.9], "fov": 40}     # from the lobby, through the door: the presser's face and the panel
LOBBY = {"pos": [0.2, 4.5, 10.5], "target": [0.4, 3.7, -3.0], "endPos": [0.2, 4.45, 9.8], "fov": 48}
SHOTS = [
    {"start": 0, **INCAB},                                                                                      # 1: the runner runs at the doors
    {"start": T_B, **PANEL_CAM, "focus": "nice", **W, "whipDir": "right"},                                      # holds open
    {"start": T_C, **LOBBY, "focus": "nice", "require": ["runner"], **W, "whipDir": "left"},                    # comes in; steps back; nods; doors shut
    {"start": S2, **INCAB, **W, "whipDir": "right"},                                                            # 2: runs at the doors
    {"start": T_E, **PANEL_CAM, "focus": "evil", **W, "whipDir": "left"},                                       # kissy face, presses close
    {"start": T_F, "pos": [3.6, 4.3, 9.5], "target": [0.0, 3.6, 0.0], "endPos": [3.3, 4.25, 9.0], "fov": 50, "focus": "runner", **W, "whipDir": "right"},
    {"start": T_G, "pos": [0.4, 4.75, 7.4], "target": [0.4, 4.35, 3.0], "endPos": [0.4, 4.75, 7.0], "fov": 38, "focus": "runner", **W, "whipDir": "up"},
    {"start": S3, **INCAB, **W, "whipDir": "left"},                                                             # 3
    {"start": T_I, **PANEL_CAM, "focus": "noob", **W, "whipDir": "right"},
    {"start": T_J, **LOBBY, "focus": "noob", "require": ["runner"], **W, "whipDir": "left"},
    {"start": T_K, "pos": [0.6, 4.5, 11.5], "target": [0.6, 3.6, -3.0], "endPos": [0.6, 4.45, 10.9], "fov": 46, "focus": "noob", "require": ["runner"], **W, "whipDir": "right"},   # the noob walks out of frame
    {"start": T_L, "pos": [-1.6, 3.9, 9.0], "target": [0.8, 3.9, -3.0], "endPos": [-1.5, 3.9, 8.5], "fov": 44, "focus": "runner", **W, "whipDir": "down"},   # inside: doors close ... and open again
    {"start": T_L2, **PANEL_CAM, "focus": "runner", **W, "whipDir": "left"},                                    # mashes close
    {"start": T_M, "pos": [-1.0, 4.4, 9.5], "target": [-0.9, 3.8, -2.4], "fov": 46, "focus": "runner",
     "endPos": [4.4, 4.3, 11.0], "endTarget": [5.6, 3.6, 1.0], "endFov": 54, "moveT": [T_SLIDE0, T_SLIDE1], "moveEase": "quad", "require": ["noob"], **W, "whipDir": "right"},
    {"start": T_N, "pos": [0.4, 4.75, 3.4], "target": [-0.45, 4.45, -2.2], "endPos": [0.35, 4.7, 2.9], "fov": 30, "focus": "runner", **W, "whipDir": "left"},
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
        "nice": {"outfit": "dad", "accessories": ["redCap"], "colors": skin("#EAB892"), "position": PANEL, "rotationY": YAW_PANEL, "bob": False},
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
