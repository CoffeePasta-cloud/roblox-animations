"""Bedroom short: dad and mom check on a "sick" noob. Run: python3 shorts/bedroom/build_script.py [--views]

The room is sets/bedroom.py, the characters' looks are characters/cast.py; this file stages the scene (timeline, shots,
actions, moves, the thrown slipper and wall crack). Default: the ~18 s, 60 fps scene. --views: 18 static inspection views of the set.
Writes script.json next to this file and runs the z-fighting check (tools/zfight.py); exits 1 if any pair is found.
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
from sets.bedroom import *  # noqa: E402,F401,F403  (the room: PROPS, P(), box(), its measurements, VIEWS)
from characters import cast  # noqa: E402  (the noob, dad and mom: looks only; the scene places them)


# ================================================================== z-fighting check
bad = report(PROPS)
_open = [dict(q) for q in PROPS]
next(q for q in _open if q.get("id") == "door")["rotY"] = OPEN if "OPEN" in globals() else 0.8    # and with the door wide open
bad = bad + report(_open, "z-fight, door open")

VIEWS_MODE = "--views" in sys.argv     # 18 static inspection views instead of the scene

# ================================================================== scene: early morning, the noob sits on the bed, then lies back
SURF = MT + 0.26                          # resting height on the blanket
SC = 0.8                                  # characters at 0.8 scale (smaller against the room)
SIT = [-2.4, SURF - 0.5 * SC, BZ1 - 0.55]      # sit pose: leg undersides 0.5 * scale above y; facing +z (into the room)
LIE = [-2.4, SURF + 0.06 - 0.5 * SC, -5.6]     # lie pose (0.06 higher: the back clears the blanket fold); yaw pi/2: head toward -x
# fast cut: knock, the door flies open with dad already peeking round it, the noob coughs and looks (sick face), dad nods and
# gives a thumbs up, goes and shuts the door; the noob smirks. Knock again: mom peeks in (^_^ then :o), the noob plays sick, then panics.
KNOCKS = [0.06, 0.22, 0.38]               # 0.5 s of knocking (the door jolts on each)
T_OPEN0, T_OPEN1 = 0.5, 1.1               # door opens and dad peeks round it together (ease-out back); the camera zooms in
OPEN = 1.0                                # door angle the hold is set up at (right hand curled round the free edge)
OPEN_P = OPEN + 0.25                      # door angle while peeking
T_C = 2.2                                 # cut (whip): the noob covers its mouth with its right arm, coughs twice in 0.5 s ...
T_COUGH0, T_COUGH1 = 2.45, 2.95
T_LOOK0, T_LOOK1 = 2.95, 3.2              # ... then turns its head to dad, sick face on
T_D = 4.2                                 # cut (whip): dad close, from the noob's side
T_NOD0, T_NOD1 = 4.45, 5.0                # nods
T_TH0 = 5.05                              # thumbs up: raises the arm (0.4 s, in-out quad), swings down with the thumb up (0.2 s, out back)
T_TH1 = T_TH0 + 1.0
T_SHUT0, T_SHUT1 = 6.1, 6.5               # goes out and shuts the door at the same time (0.4 s, ease-in back)
T_E = 7.05                                # cut (whip): the noob, sick face ...
T_SMIRK = 7.45                            # ... turns into a smirk
T_F = 8.8                                 # cut (whip): the door again
KNOCKS2 = [T_F + 0.3 + k for k in (0.06, 0.22, 0.38)]
T_OPEN20, T_OPEN21 = T_F + 0.8, T_F + 1.4  # mom peeks in the same way, happy (^_^) ...
T_OOH = T_OPEN21 + 0.4                    # ... then :o
T_G = T_OOH + 1.05                        # cut (whip): the noob plays sick again, coughing ...
T_PANIC = T_G + 0.25 + 1.1                # ... 1.1 s on screen (after the camera lands), then panics: hands on its head, turned to mom
T_THROW = T_PANIC + 0.7                   # mom (off screen) throws a slipper at its head; it flings itself back just in time ...
T_HIT = T_THROW + 0.18                    # ... and the slipper smashes into the wall behind it and sticks there
T_TOP = T_HIT + 0.85                      # cut (whip): the slipper from above, stuck in the cracked wall
T_MOM = T_TOP + 1.2                       # cut (whip): mom, sweet smile (^_^), smacking the other slipper into her palm, head tilted
DUR = T_MOM + 1.9
NOOB_YAW = PI / 2                         # sitting on the bed facing its foot (legs along the mattress); only its head turns to the door
NOOB_SIT = [-2.0, SIT[1], -5.6]
MOM_IN = [3.7, 0, 6.55]                    # where mom stops inside the door
MOM_THROW = [3.2, 0, -1.4]                # where she is for the throw and the last shot (off screen till then)
NOOB_PANIC_YAW = round(math.atan2(MOM_THROW[0] - NOOB_SIT[0], MOM_THROW[2] - NOOB_SIT[2]), 4)   # turned to face her
MOM_IN_YAW = round(math.atan2(NOOB_SIT[0] - MOM_IN[0], NOOB_SIT[2] - MOM_IN[2]), 4)
MOM_THROW_YAW = round(math.atan2(NOOB_SIT[0] - MOM_THROW[0], NOOB_SIT[2] - MOM_THROW[2]), 4)
DAD_IN = [2.88, 0, 8.3]                   # place behind the door at angle OPEN (hand on its free edge)
DAD_YAW = -PI / 2
door_keys = []
for k in KNOCKS + KNOCKS2:
    door_keys += [{"t": k - 0.01, "rotY": 0}, {"t": k + 0.04, "rotY": 0.012}, {"t": k + 0.12, "rotY": 0}]
door_keys += [{"t": T_OPEN0, "rotY": 0}, {"t": T_OPEN1, "rotY": OPEN_P, "ease": "outBack"},
              {"t": T_SHUT0, "rotY": OPEN_P}, {"t": T_SHUT1, "rotY": 0, "ease": "inBack"},
              {"t": T_OPEN20, "rotY": 0}, {"t": T_OPEN21, "rotY": OPEN_P, "ease": "outBack"}]
door_keys.sort(key=lambda q: q["t"])

def dad_on_door(a, k=0.0):
    """Dad's place and yaw when the door is at angle a: he is held rigidly to the leaf (as at OPEN), so he turns with it.
    k > 0 pulls him toward the hinge on the way (most half-way, none at either end), clear of the frame."""
    d = a - OPEN; u = 1 - a / OPEN_P; f = 1 - k * 4 * u * (1 - u); ox, oz = (DAD_IN[0] - HGX) * f, (DAD_IN[2] - HGZ) * f
    return [round(HGX + ox * math.cos(d) + oz * math.sin(d), 4), 0, round(HGZ - ox * math.sin(d) + oz * math.cos(d), 4)], DAD_YAW + d

def quad(u):
    return 2 * u * u if u < 0.5 else 1 - (-2 * u + 2) ** 2 / 2

def out_back(u):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def in_back(u):
    c1 = 1.70158
    return (c1 + 1) * u ** 3 - c1 * u ** 2

def dad_swing(t0, t1, a0, a1, ease=quad, n=16, k=0.0, who="dad"):   # dense keys along the door's own curve (linear between them): he swings with it
    out = []
    for i in range(1, n + 1):
        pos, yaw = dad_on_door(a0 + (a1 - a0) * ease(i / n), k)
        out.append({"char": who, "t": round(t0 + (t1 - t0) * i / n, 4), "pos": pos, "yaw": yaw, "faceDir": False, "ease": "linear"})
    return out
DAD_HALL, DAD_HALL_YAW = dad_on_door(0)   # door shut: he is behind it in the hall
DAD_AWAY, MOM_AWAY = [20.0, 0, 20.0], [26.0, 0, 20.0]   # off stage (outside the hall walls)
if not VIEWS_MODE:
    DOOR["keys"] = door_keys

# ------------------------------------------------------------------ the slipper: thrown from beside the camera at the noob's head,
# it misses (the noob flings itself back) and buries its toe in the wall behind, cracking the plaster; then it quivers to a stop
SL_LEN = 1.4                                       # slipper length (studs); the model's toe tip is its origin, its heel along -z
HEAD = [NOOB_SIT[0], 5.15, NOOB_SIT[2]]           # where its head was, sitting
SL_START = [2.2, 4.9, -3.0]                       # just off frame, near the camera (mom's hand)
_d = [HEAD[k] - SL_START[k] for k in range(3)]
_n = math.sqrt(sum(v * v for v in _d)); SL_DIR = [v / _n for v in _d]
_k = (Z0 - HEAD[2]) / SL_DIR[2]                    # on along the same line to the back wall
WALL_HIT = [round(HEAD[0] + SL_DIR[0] * _k, 3), round(HEAD[1] + SL_DIR[1] * _k, 3), Z0]
SL_YAW = round(math.atan2(SL_DIR[0], SL_DIR[2]), 4)
SL_PITCH = round(-math.asin(SL_DIR[1]), 4)
SL_STUCK = [round(WALL_HIT[k] + SL_DIR[k] * 0.16, 3) for k in range(3)]   # toe 0.16 into the plaster
SL_FLY0 = [round(SL_START[k] + SL_DIR[k] * SL_LEN, 3) for k in range(3)]  # toe position at the throw (the heel at the start point)
sl_keys = [{"t": T_THROW, "pos": SL_FLY0, "rotY": SL_YAW, "rotX": SL_PITCH, "rotZ": 2 * PI, "ease": "linear"},
           {"t": T_HIT, "pos": SL_STUCK, "rotY": SL_YAW, "rotX": SL_PITCH, "rotZ": 0.12, "ease": "linear"}]
for i, (dy, dx) in enumerate(((0.16, -0.10), (-0.11, 0.07), (0.07, -0.045), (-0.04, 0.03), (0.02, -0.012), (0, 0))):   # quivering, dying away
    sl_keys.append({"t": round(T_HIT + 0.05 * (i + 1), 3), "pos": SL_STUCK, "rotY": SL_YAW + dy, "rotX": SL_PITCH + dx, "rotZ": 0.12, "ease": "quad"})
if not VIEWS_MODE:
    P([1, 1, 1], SL_FLY0, None, "thrown slipper", id="slipper", model="/assets/props/slipper.glb", scale=SL_LEN, rotY=SL_YAW, rotX=SL_PITCH,
      rotZ=2 * PI, keys=sl_keys, show=[T_THROW, 99])
    P([1.8, 1.8, 0.01], [WALL_HIT[0], WALL_HIT[1], Z0 + 0.012], None, "crack", decal="/assets/props/wall_crack.png",
      normal="/assets/props/wall_crack_n.png", bump=1.2, rotY=PI, show=[T_HIT, 99])
    for i in range(10):   # plaster chips knocked out of the wall, falling
        a = 2 * PI * i / 10 + 0.3
        sz = 0.05 + 0.035 * ((i * 7) % 4)
        P([sz, sz * 0.7, sz * 0.5], [WALL_HIT[0] + 0.25 * math.cos(a), WALL_HIT[1] + 0.25 * math.sin(a), Z0 + 0.08], "#E4DCCB" if i % 3 else "#CFC4AE",
          "plaster chip", noShadow=True, noCollide=True, show=[T_HIT, T_HIT + 0.7],
          fall={"t": T_HIT, "dx": round(1.6 * math.cos(a), 3), "dz": round(1.2 + 0.4 * (i % 3), 3), "g": 26, "spin": 9 + i})

HH = 0.05   # handheld sway (studs)
WHIP = {"in": "whip", "whipLen": 0.25, "whipEase": "inOutBack"}   # 0.5 s camera turn over each cut, ease in-out back, motion blur
DOOR_CAM = {"pos": [2.2, 4.5, -1.6], "target": [2.4, 3.5, 8.0], "fov": 54}
DOOR_ZOOM = {"endPos": [2.3, 4.3, 2.6], "endTarget": [2.4, 3.6, 8.0], "endFov": 46, "moveEase": "outBack"}
NOOB_CAM = {"pos": [2.4, 6.2, -2.4], "target": [-2.0, 4.1, -5.6], "endPos": [2.0, 6.15, -2.7], "endTarget": [-2.0, 4.1, -5.6], "fov": 46}
SHOTS = [
    {"start": 0, **DOOR_CAM},                                                                           # the door: knocks
    {"start": T_OPEN0, **DOOR_CAM, **DOOR_ZOOM, "moveT": [T_OPEN0, T_OPEN1]},                          # zoom in as it flies open, dad peeking
    {"start": T_C, **NOOB_CAM, **WHIP, "whipDir": "left"},                                              # the noob coughs, then looks at dad
    {"start": T_D, "pos": [0.6, 5.4, -4.5], "target": [2.45, 3.4, 6.9], "endPos": [0.7, 5.35, -3.9], "endTarget": [2.45, 3.4, 6.9], "fov": 26,
     **WHIP, "whipDir": "right"},                                                                       # dad from the noob's side: nod, thumbs up, goes, door shuts
    {"start": T_E, "pos": [2.9, 4.7, -5.55], "target": [-2.0, 3.95, -5.6], "endPos": [2.6, 4.7, -5.55], "endTarget": [-2.0, 4.0, -5.6], "fov": 36,
     **WHIP, "whipDir": "left"},                                                                       # the noob from the front: sick face, then smirks at the camera
    {"start": T_F, **DOOR_CAM, **WHIP, "whipDir": "right"},                                             # the door: knocks again
    {"start": T_OPEN20, **DOOR_CAM, "endPos": [2.45, 4.5, 0.4], "endTarget": [3.2, 3.3, 8.0], "endFov": 50, "moveEase": "outBack", "moveT": [T_OPEN20, T_OPEN21], "focus": "mom"},       # zoom in as mom comes in side-on: ^_^, then :o
    {"start": T_G, **NOOB_CAM, "target": [-2.0, 4.35, -5.6], "endTarget": [-2.0, 4.6, -5.6], "moveT": [T_G, T_G + 2.24], **WHIP, "whipDir": "left"},                                              # the noob plays sick, panics, dodges the slipper
    {"start": T_TOP, "pos": [WALL_HIT[0] + 0.6, WALL_HIT[1] + 3.4, WALL_HIT[2] + 1.05], "target": [WALL_HIT[0] + 0.55, WALL_HIT[1], WALL_HIT[2] + 0.42],
     "endPos": [WALL_HIT[0] + 0.6, WALL_HIT[1] + 3.1, WALL_HIT[2] + 1.0], "endTarget": [WALL_HIT[0] + 0.55, WALL_HIT[1], WALL_HIT[2] + 0.42], "fov": 44,
     "focus": "slipper", **WHIP, "whipDir": "up"},                                                                          # the slipper from above, stuck in the cracked wall
    {"start": T_MOM, "pos": [2.75, 4.3, -6.6], "target": [MOM_THROW[0], 2.7, MOM_THROW[2]], "endPos": [2.75, 4.25, -6.2], "endTarget": [MOM_THROW[0], 2.75, MOM_THROW[2]],
     "fov": 58, "focus": "mom", **WHIP, "whipDir": "right"},                                                            # mom: sweet smile, smacking the other slipper
]

for p in PROPS:
    p.pop("name", None)
script = {
    "fps": 60,
    "duration": len(VIEWS) if VIEWS_MODE else DUR,
    "title": "",
    "captions": False,
    "transitions": False,
    "autoFrame": False,
    "lighting": "skit",
    "ease": "quad",
    "motionBlur": 1, "motionBlurOn": "in",   # camera motion blur only as each whip lands in the new shot
    "propSpecular": 0,   # matte props: wood, paint and fabric do not shine
    "characters": {   # noob: no outfit, its scarf on
        "noob": {**cast.noob(), "position": NOOB_SIT, "rotationY": NOOB_YAW, "scale": SC, "autoWalk": False, "bob": False},
        "dad": {**cast.dad(extra=[cast.dad_thumbs_up([T_TH0 + 0.4, T_TH1 - 0.2])]), "position": DAD_HALL if not VIEWS_MODE else [2.5, 0, 12.5],
                "rotationY": DAD_HALL_YAW, "scale": SC, "bob": False, "autoWalk": False},
        "mom": {**cast.mom(extra=[cast.slipper_in_hand([T_MOM - 0.2, 99])]), "position": MOM_AWAY if not VIEWS_MODE else [4.5, 0, 12.5],
                "rotationY": DAD_HALL_YAW, "scale": SC, "bob": False, "autoWalk": False},
    },
    "actions": [
        {"char": "noob", "anim": "sit", "start": -1, "end": 99, "fade": 0.01},
        {"char": "noob", "anim": "sitCough2", "start": T_COUGH0 - 0.2, "end": T_LOOK0 + 0.05, "fadeIn": 0.2, "fadeOut": 0.25},
        {"char": "noob", "anim": "sitLookR", "start": T_LOOK0, "end": T_SMIRK + 0.25, "fadeIn": T_LOOK1 - T_LOOK0, "fadeOut": 0.25},   # turns to the camera to smirk
        {"char": "noob", "anim": "sitLookR", "start": T_F, "end": T_PANIC + 0.05, "fadeIn": 0.1, "fadeOut": 0.15},
        {"char": "noob", "anim": "sitCough2", "start": T_G + 0.12, "end": T_G + 0.75, "fadeIn": 0.15, "fadeOut": 0.15},   # coughs again (two coughs)
        {"char": "noob", "anim": "sitOhNo", "start": T_PANIC, "end": T_THROW + 0.03, "fadeIn": 0.12, "fadeOut": 0.01},
        {"char": "noob", "anim": "dodgeBack", "start": T_THROW, "end": 99, "fadeIn": 0.01},
        {"char": "noob", "face": "sick", "start": T_LOOK0 + 0.1, "end": T_SMIRK},
        {"char": "noob", "face": "smirk", "start": T_SMIRK, "end": T_G},
        {"char": "noob", "face": "sick", "start": T_G, "end": T_PANIC},
        {"char": "noob", "face": "panic", "start": T_PANIC, "end": 99},
        {"char": "dad", "anim": "armFwdR", "start": -1, "end": 99, "fade": 0.01},   # right arm held in, clear of the door frame, while the door is nearly shut
        {"char": "dad", "anim": "holdEdge", "start": T_OPEN0 + 0.1, "end": T_SHUT0 + 0.12, "fadeIn": 0.1, "fadeOut": 0.12},   # grips the edge only once it is clear of the frame
        {"char": "dad", "anim": "peekFace", "start": T_OPEN0, "end": T_SHUT1, "fadeIn": T_OPEN1 - T_OPEN0, "fadeOut": T_SHUT1 - T_SHUT0},
        {"char": "dad", "anim": "peekNod", "start": T_NOD0, "end": T_NOD1, "fade": 0.12},
        {"char": "dad", "anim": "peekThumb", "start": T_TH0, "end": T_TH1, "fadeIn": 0.4, "fadeOut": 0.25},
        {"char": "mom", "anim": "enterSide", "start": T_OPEN20, "end": T_OPEN21 + 0.15, "fadeIn": 0.1, "fadeOut": 0.25},   # in side-on, face to the noob
        {"char": "mom", "anim": "gasp", "start": T_OOH, "end": T_OOH + 2, "fadeIn": 0.12},
        {"char": "mom", "face": "ooh", "start": T_OOH, "end": T_MOM - 0.5},
        {"char": "mom", "anim": "slipperSmack", "start": T_MOM - 0.3, "end": 99, "fade": 0.01},
    ],
    "moves": [
        {"char": "dad", "t": T_OPEN0, "pos": DAD_HALL, "yaw": DAD_HALL_YAW, "faceDir": False},
        *dad_swing(T_OPEN0, T_OPEN1, 0, OPEN_P, out_back),
        {"char": "dad", "t": T_SHUT0, "pos": dad_on_door(OPEN_P)[0], "yaw": dad_on_door(OPEN_P)[1], "faceDir": False},
        *dad_swing(T_SHUT0, T_SHUT1, OPEN_P, 0, in_back, k=0.12),
        {"char": "dad", "t": T_SHUT1 + 0.3, "pos": DAD_HALL, "yaw": DAD_HALL_YAW, "faceDir": False},
        {"char": "dad", "t": T_SHUT1 + 0.31, "pos": DAD_AWAY, "yaw": DAD_HALL_YAW, "faceDir": False, "ease": "step"},   # gone down the hall (off screen)
        {"char": "mom", "t": T_OPEN20 - 0.5, "pos": MOM_AWAY, "yaw": -PI / 2, "faceDir": False},
        {"char": "mom", "t": T_OPEN20 - 0.49, "pos": [2.5, 0, 10.4], "yaw": -PI / 2, "faceDir": False, "ease": "step"},   # waiting in the hall, side-on
        {"char": "mom", "t": T_OPEN20 + 0.1, "pos": [2.5, 0, 10.4], "yaw": -PI / 2, "faceDir": False},
        {"char": "mom", "t": T_OPEN21 - 0.1, "pos": [2.6, 0, 7.3], "yaw": -PI / 2, "faceDir": False, "ease": "linear"},   # through the doorway side-on
        {"char": "mom", "t": T_OPEN21 + 0.15, "pos": MOM_IN, "yaw": MOM_IN_YAW, "faceDir": False, "ease": "out"},   # turns to face the noob
        {"char": "mom", "t": T_G + 0.3, "pos": MOM_IN, "yaw": MOM_IN_YAW, "faceDir": False},
        {"char": "mom", "t": T_G + 0.31, "pos": MOM_THROW, "yaw": MOM_THROW_YAW, "faceDir": False, "ease": "step"},   # (off screen) by the bed for the throw
        {"char": "noob", "t": T_PANIC, "pos": NOOB_SIT, "yaw": NOOB_YAW, "faceDir": False},
        {"char": "noob", "t": T_PANIC + 0.2, "pos": NOOB_SIT, "yaw": NOOB_PANIC_YAW, "faceDir": False, "ease": "outBack"},   # turns to mom
        {"char": "noob", "t": T_THROW, "pos": NOOB_SIT, "yaw": NOOB_PANIC_YAW, "faceDir": False},
        {"char": "noob", "t": T_THROW + 0.04, "pos": [NOOB_SIT[0], NOOB_SIT[1] + 0.3, NOOB_SIT[2]], "yaw": NOOB_PANIC_YAW, "faceDir": False},
    ],
    # bright room: the ceiling light is on (warm pendant), plus warm daylight through the window
    "lightingOverrides": {
        "ambient": 0.62, "ambientSky": "#E6D6BA", "ambientGround": "#8A735A",
        "key": 1.5, "keyColor": "#FFC98A", "keyDir": [0.45, -0.5, 1.0],
        "fill": 0.2, "fillColor": "#C9C3B4", "fillDir": [-0.4, -0.5, -0.8],
        "rim": 0.15, "rimColor": "#FFD2A0", "rimDir": [0.3, -0.3, 1.0],
        "shadowDarkness": 0.3, "exposure": 0.95, "vignette": 1.5, "bloom": None, "glow": 0, "specular": 0,   # no bloom or glow halo; matte characters
        "grade": {"globalSaturation": -4, "shadowsHue": 30, "shadowsDensity": 10, "highlightsHue": 40, "highlightsDensity": 14},
    },
    "lights": [
        {"pos": [PDX, H - 3.1, PDZ], "color": "#FFE2B8", "intensity": 0.8, "range": 16},   # ceiling pendant (on)
        {"pos": [PDX, H - 1.6, PDZ], "color": "#FFE6C4", "intensity": 0.5, "range": 8},    # pendant up-light on the ceiling
        {"pos": [-1.0, 5.5, -6.0], "color": "#FFD9A8", "intensity": 0.45, "range": 12},    # window spill
        {"pos": [2.4, H - 1.2, 11.2], "color": "#FFE6C8", "intensity": 0.7, "range": 10},   # hallway light
    ],
    "shots": ([{"start": k, "type": "medium", "focus": "noob", "pos": v[1], "target": v[2], "fov": v[3], "move": "static"}
               for k, v in enumerate(VIEWS)] if VIEWS_MODE else
              [{"type": "medium", "focus": "noob", "move": "static", "handheld": 0, "sway": HH, "follow": False, **sh} for sh in SHOTS]),
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
with open(os.path.join(HERE, "build", "timeline.json"), "w") as f:   # silent: no dialogue, the timeline is just the length
    json.dump({"duration": script["duration"], "lines": []}, f)
if VIEWS_MODE:
    print("views:", ", ".join(f"{k}s {v[0]}" for k, v in enumerate(VIEWS)))
if bad:
    sys.exit(1)
