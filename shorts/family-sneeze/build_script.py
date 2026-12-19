"""How everyone in my family sneezes: sister, mom, brother, then dad (the big one).

One family member at a time, with the kid noob (no outfit, red scarf) sitting near them; nobody else in the room.
  sister  - dining table, on her phone (kid in the chair next to her)
  mom     - kitchen counter, chopping (kid on a stool)
  brother - dining table, doing homework (kid at the end of the table)
  dad     - sofa, watching TV (kid in the armchair); four inhales, head going further back each time, then the sneeze.
            The user drops an explosion video on top at the sneeze (T_DAD_SNEEZE, printed by this script).

Sneeze sounds (from the user): put sounds/sister.*, sounds/mom.*, sounds/brother.*, sounds/dad.* (wav/mp3/m4a) in this
folder and run the script again: each sound is placed so its loudest moment lands on that character's sneeze.
Without them the video is silent.
Faces: only the brother and sister use the anime-style faces (cool, unamused, smile); mom and the kid use the cartoon ones, the kid
reacting with :3 (cat) to everyone but dad; dad keeps his beard on every face (dad, dad_scared, dad_laugh).

Run: python3 shorts/family-sneeze/build_script.py   then   node scripts/render.mjs shorts/family-sneeze
Dining room (kitchen counter on its right wall) at x 0; living room at x 120.
"""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "shorts", "dining-room"))
from zfight import zfight_check  # noqa: E402
from build_script import dining_room  # noqa: E402
sys.path.insert(0, ROOT)
from characters import cast  # noqa: E402

PI = math.pi
PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


# ============================================================ dining room + kitchen (x 0)
PROPS.extend(dining_room(ox=0.0))
TH = 3.2                                    # table top
SEAT = 2.175                                # chair seat top
# sister's homework at c2 (she sits at x -1), brother's at c1 (x -4.2)
SISX, BROX, SITZ = -1.0, -4.2, -2.75
for cx, img, cover in ((BROX, "/shorts/homework-intro/bro_homework.png", "#3B7DD8"),):   # brother's homework (the sister is on her phone)
    px, pz = cx - 1.1, -1.15
    P([1.24, 0.08, 1.62], [px, TH + 0.1, pz], cover, rotY=-0.08, noCollide=True)
    P([1.64, 0.05, 1.16], [px, TH + 0.165, pz], None, image=img, rotY=PI / 2 - 0.08, noCollide=True)
# kitchen stool for the kid, near mom at the counter
STX, STZ, STOP = 8.0, -7.6, 2.6
P([1.7, 0.25, 1.7], [STX, STOP - 0.125, STZ], "#C0392B", shape="cylinder", noCollide=True)
P([0.3, STOP - 0.45, 0.3], [STX, (STOP - 0.45) / 2 + 0.17, STZ], "#8A8A88", shape="cylinder", noCollide=True)
P([1.3, 0.1, 1.3], [STX, 0.12, STZ], "#8A8A88", shape="cylinder", noCollide=True)
P([1.2, 0.08, 1.2], [STX, 0.9, STZ], "#8A8A88", shape="cylinder", noCollide=True)   # foot ring (disc)
# a pot and veg on the counter where mom chops
P([0.9, 0.08, 0.6], [14.0, 3.31, -5.4], "#C89B66", noCollide=True)                 # second cutting board
for i, col in enumerate(("#E8742B", "#E8742B", "#7DB043")):
    P([0.22, 0.22, 0.5], [13.9 + 0.12 * i, 3.46, -5.5 + 0.25 * i], col, shape="cylinder", rotX=PI / 2, noCollide=True)

# ============================================================ living room (x 120)
LX = 120.0
X0, X1, Z0, Z1, H, T = -14.0, 14.0, -11.0, 11.0, 12.0, 0.6
WALL, WALL2, CEIL = "#DCE6EE", "#CFDCE6", "#F4F1EA"
PLANK = ["#A9764A", "#9F6E43", "#A57249"]


def L(size, pos, color=None, **kw):
    return P(size, [pos[0] + LX, pos[1], pos[2]], color, **kw)


pw = 1.6
for i in range(int(round((Z1 - Z0) / pw)) + 1):
    z0 = Z0 + pw * i
    if z0 >= Z1:
        break
    w = min(pw, Z1 - z0)
    L([X1 - X0, 0.4, w - 0.05], [0, -0.2, z0 + w / 2], PLANK[i % 3], floor=True, noShadow=True)
L([X1 - X0, 0.3, Z1 - Z0], [0, -0.55, 0], "#5A3E28", floor=True, noShadow=True)
L([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True)
L([3.0, 0.2, 3.0], [0, H - 0.1, 0], None, shape="cylinder", glow="#FFF4DE")          # ceiling light
L([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], WALL)                              # right
L([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], WALL2)                                     # back (TV wall)
L([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], WALL2)                                     # front (behind the sofa)
# left wall with a window z -5..1, y 3.5..9
WZ0, WZ1, WY0, WY1 = -5.0, 1.0, 3.5, 9.0
L([T, H, WZ0 - Z0 + T], [X0 - T / 2, H / 2, (Z0 - T + WZ0) / 2], WALL)
L([T, H, Z1 + T - WZ1], [X0 - T / 2, H / 2, (WZ1 + Z1 + T) / 2], WALL)
L([T, WY0, WZ1 - WZ0], [X0 - T / 2, WY0 / 2, (WZ0 + WZ1) / 2], WALL)
L([T, H - WY1, WZ1 - WZ0], [X0 - T / 2, (H + WY1) / 2, (WZ0 + WZ1) / 2], WALL)
WCZ, WCY = (WZ0 + WZ1) / 2, (WY0 + WY1) / 2
L([0.8, 0.36, WZ1 - WZ0 + 0.5], [X0 + 0.1, WY0 - 0.1, WCZ], "#F6F5F0")               # sill
L([0.16, 0.18, WZ1 - WZ0 - 0.4], [X0 - 0.27, WCY, WCZ], "#F6F5F0")                    # cross bar
L([0.28, WY1 - WY0 - 0.2, 0.18], [X0 - 0.27, WCY, WCZ], "#F6F5F0")
L([0.06, WY1 - WY0 - 0.3, WZ1 - WZ0 - 0.3], [X0 - 0.5, WCY, WCZ], "#DDEEF7", alpha=0.15)
L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#26345E", flat=True, noShadow=True)              # evening sky outside
for k in range(4):                                                                     # curtains
    for side, z0 in ((-1, WZ0 - 1.4), (1, WZ1 + 0.1)):
        L([0.06, WY1 - WY0 + 3.0, 0.42], [X0 + (0.45 if k % 2 else 0.6), WCY - 0.5, z0 + 0.33 * k], "#8E2F3C", rotY=0.3 if k % 2 else -0.3)
L([0.14, 0.14, WZ1 - WZ0 + 3.2], [X0 + 0.7, WY1 + 0.7, WCZ], "#6B4A33")
SK = "#CDBFAA"
L([X1 - X0 - 0.04, 0.5, 0.14], [0, 0.35, Z0 + 0.07], SK)
L([0.14, 0.5, Z1 - Z0 - 0.3], [X1 - 0.07, 0.36, 0], SK)

# TV wall: stand, TV, glowing screen, speakers, shelves
L([9.0, 2.0, 2.2], [0, 1.0, Z0 + 1.1], "#3B3B40")
for i in range(3):
    L([2.6, 1.4, 0.06], [-2.9 + 2.9 * i, 1.0, Z0 + 2.23], "#4A4A50")
L([8.0, 4.4, 0.35], [0, 5.2, Z0 + 0.2], "#151517")                                   # TV frame
L([7.5, 3.95, 0.06], [0, 5.2, Z0 + 0.41], None, glow="#6FA8E8", id="tv")              # screen
L([1.0, 2.4, 1.0], [-5.6, 3.2, Z0 + 1.1], "#222226")                                 # speakers
L([1.0, 2.4, 1.0], [5.6, 3.2, Z0 + 1.1], "#222226")
L([3.2, 0.16, 1.2], [-8.6, 7.2, Z0 + 0.6], "#7A5636")                                # wall shelf + books
for i in range(6):
    L([0.3, 1.0 + 0.1 * (i % 3), 0.9], [-9.8 + 0.42 * i, 7.8 + 0.05 * (i % 3), Z0 + 0.6], ["#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A", "#8E5CC2", "#F08A3C"][i])
L([2.6, 1.8, 0.12], [8.6, 7.5, Z0 + 0.06], "#F4EFE3")                                 # framed photo
L([2.2, 1.4, 0.06], [8.6, 7.5, Z0 + 0.15], "#7FA7C9")

# sofa (faces -z, toward the TV): seat top y 2.0
SZ = 4.8
L([9.0, 1.4, 3.2], [0, 0.7, SZ], "#55606E", noCollide=True)
L([8.2, 0.6, 3.0], [0, 1.7, SZ - 0.05], "#66727F", noCollide=True)                    # seat cushions
L([0.06, 0.5, 2.9], [0, 1.72, SZ - 0.05], "#55606E", noCollide=True)                  # cushion seam
L([9.0, 4.2, 1.0], [0, 2.1, SZ + 2.1], "#55606E", noCollide=True)                    # back
for sx in (-1, 1):
    L([0.9, 2.7, 3.7], [sx * 4.95, 1.35, SZ + 0.25], "#4C5662", noCollide=True)       # arms
    L([1.6, 1.5, 0.5], [sx * 3.2, 2.85, SZ + 1.35], "#E3B04B" if sx < 0 else "#C55A4A", rotX=-0.2, noCollide=True)   # throw pillows
L([1.1, 0.1, 0.6], [2.4, 2.06, SZ - 0.3], "#1E1E22", noCollide=True)                   # TV remote on the cushion
# coffee table, rug
L([5.4, 0.3, 2.6], [0, 1.55, 0.3], "#7A5636")
for sx in (-1, 1):
    for sz in (-1, 1):
        L([0.3, 1.4, 0.3], [sx * 2.4, 0.7, 0.3 + sz * 1.0], "#5E412A")
L([1.0, 0.5, 1.0], [-1.2, 1.95, 0.4], "#F1F1EC", shape="cylinder")                    # mug
L([1.6, 0.12, 1.1], [1.0, 1.76, 0.1], "#3B7DD8")                                       # magazine
L([16, 0.06, 10], [0, 0.03, 1.5], "#B5473A", floor=True, noShadow=True)
L([14, 0.06, 8], [0, 0.09, 1.5], "#D8B38A", floor=True, noShadow=True)
# armchair for the kid (faces +x, toward dad): seat top y 2.3
AX, AZ = -8.4, 4.0
L([3.2, 1.6, 3.2], [AX, 0.8, AZ], "#7A8C5E", noCollide=True)
L([2.6, 0.5, 2.6], [AX + 0.2, 1.85, AZ], "#8A9C6E", noCollide=True)
L([0.9, 4.2, 3.2], [AX - 2.05, 2.1, AZ], "#7A8C5E", noCollide=True)
for sz in (-1, 1):
    L([3.2, 2.6, 0.7], [AX, 1.3, AZ + sz * 1.95], "#6E8054", noCollide=True)
# floor lamp beside the sofa, side table
L([1.0, 0.12, 1.0], [6.6, 0.12, 7.6], "#2F2F33", shape="cylinder")
L([0.16, 6.0, 0.16], [6.6, 3.1, 7.6], "#2F2F33", shape="cylinder")
L([1.8, 1.4, 1.8], [6.6, 6.6, 7.6], "#F4EBDC", shape="cylinder")
L([0.6, 0.5, 0.6], [6.6, 6.2, 7.6], None, shape="sphere", glow="#FFE6B0")
L([1.8, 2.0, 1.8], [-6.2, 1.0, 7.8], "#7A5636")
L([0.6, 0.9, 0.6], [-6.2, 2.45, 7.8], "#2F6FB3", shape="cylinder")
# Christmas tree in the back-left corner with glowing baubles and a star
TX_, TZ_ = -11.0, -8.0
L([0.6, 1.2, 0.6], [TX_, 0.6, TZ_], "#6B4A33", shape="cylinder")
for i, (d, h) in enumerate(((4.4, 2.6), (3.6, 2.4), (2.7, 2.2), (1.7, 1.9))):
    L([d, h, d], [TX_, 1.9 + i * 1.6, TZ_], "#2E6B3A" if i % 2 else "#357A42", shape="cylinder")
for i in range(12):
    a = i * 2.4
    r = 2.1 - 0.15 * (i % 4) * 3 / 3 - 0.35 * (i // 4)
    L([0.36, 0.36, 0.36], [TX_ + r * math.cos(a), 2.2 + 1.3 * (i // 4) + 0.3 * (i % 2), TZ_ + r * math.sin(a)], None,
      shape="sphere", glow=["#FF4D4D", "#FFD447", "#4DA6FF", "#FF7AE0"][i % 4])
L([0.7, 0.7, 0.7], [TX_, 8.6, TZ_], None, shape="sphere", glow="#FFE680")
L([1.6, 1.0, 1.2], [TX_ + 1.6, 0.5, TZ_ + 1.8], "#D9473B")                            # gifts
L([1.2, 0.8, 1.2], [TX_ + 2.6, 0.4, TZ_ + 0.4], "#3B7DD8")
# door on the right wall
L([0.5, 7.8, 4.6], [X1 - 0.25, 3.9, 5.5], "#F6F5F0")
L([0.56, 7.4, 4.0], [X1 - 0.3, 3.7, 5.5], "#B98E5C")

bad = zfight_check(PROPS)
for ia, ib, d, where in bad:
    print(f"[z-fight] {ia} {PROPS[ia]['size']}@{PROPS[ia]['pos']} vs {ib} {PROPS[ib]['size']}@{PROPS[ib]['pos']} gap {d} near {where}")
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

# ============================================================ timing
S_SIS, S_MOM, S_BRO, S_DAD = 0.0, 4.8, 9.6, 14.4
AT = 1.5                      # sister/mom/brother: two inhales over 1.5 s, then the sneeze
SNZ = {"sister": S_SIS + 1.1 + AT, "mom": S_MOM + 1.3 + AT, "brother": S_BRO + 1.1 + AT}
DAD_IN0, DAD_AT = S_DAD + 1.4, 4.8   # four inhales over 4.8 s
SNZ["dad"] = DAD_IN0 + DAD_AT
STAR = 0.6                    # dad's sneeze: black screen, a star grows and shrinks over his face, turning
LINES = 1.75                  # then the impact frame on the high shot (blink, lines pulse short/long and shrink away)
IMP = STAR                    # impact starts right after the star
HOLD = STAR + LINES + 1.9     # then the kid's close-up: the lines restart and shrink away
INH_DAD = [DAD_IN0 + k * DAD_AT / 4 for k in range(4)]   # dad's inhale starts (head tilts back over 0.7 s each)
CUT = None                    # set below: the hard cut to the kid's close-up
DUR = SNZ["dad"] + HOLD
OFF = lambda i: [400.0 + 20 * i, 0, 400.0]   # off stage

SKIN = "#CC8E69"
KIDY_CHAIR = SEAT - 0.5
chars = {
    "noob": {"position": [SISX + 3.2, KIDY_CHAIR, SITZ], "rotationY": 0, "outfit": False, "faceY": 0.12},   # normal size
    "sister": {"position": [SISX, SEAT - 0.5, SITZ], "rotationY": 0, "outfit": "femaleStudent",
               "faceY": 0.1, "colors": {"head": SKIN, "arms": SKIN, "skin": SKIN, "torso": "#C2477A", "legs": "#2B2B30"},
               "accessories": ["blackHair", {"preset": "phoneHandR", "show": [-1, S_MOM]}]},
    "mom": {**cast.mom(), "position": OFF(1), "rotationY": 0},   # the user's mom model (characters/cast.py)
    "brother": {"position": OFF(2), "rotationY": 0, "outfit": "maleStudent", "accessories": ["coolHair"], "faceY": 0.1,
                "colors": {"head": SKIN, "arms": SKIN, "skin": SKIN, "torso": "#2B3A55", "legs": "#2B2B30"},
                "pencil": {"hand": "r", "pen": True, "lean": -0.35, "color": "#2457C5", "rotX": 1.04, "length": 0.9, "surface": TH + 0.19,
                           "show": [[S_BRO, SNZ["brother"] - 1.6]]}},
    "dad": {**cast.dad(), "position": OFF(3), "rotationY": 0},   # the user's dad model
}
step = lambda c, t, pos, yaw: {"char": c, "t": t, "pos": pos, "yaw": yaw, "ease": "step", "faceDir": False}
moves = [
    # sister leaves, mom + kid in the kitchen
    step("sister", S_MOM, OFF(0), 0),
    step("mom", S_MOM, [12.0, 0, -5.4], PI / 2),
    step("noob", S_MOM, [STX, STOP - 0.5, STZ], 1.13),
    # mom turns round to the kid, then sneezes at him
    {"char": "mom", "t": S_MOM + 0.9, "pos": [12.0, 0, -5.4], "yaw": PI / 2, "faceDir": False},
    {"char": "mom", "t": S_MOM + 1.35, "pos": [12.0, 0, -5.4], "yaw": -2.0, "faceDir": False, "ease": "quad"},
    # brother at the table (chair c1), kid at the end of the table (c6)
    step("mom", S_BRO, OFF(1), 0),
    step("brother", S_BRO, [BROX, SEAT - 0.5, SITZ], 0),
    step("noob", S_BRO, [-7.85, KIDY_CHAIR, 0.5], PI / 2),
    # dad on the sofa, kid in the armchair
    step("brother", S_DAD, OFF(2), 0),
    step("dad", S_DAD, [LX, 2.0 - 0.5, SZ + 0.25], PI),
    step("noob", S_DAD, [LX + AX - 0.05, 2.1 - 0.5, AZ], PI / 2),
]
A = []
act = lambda c, anim, s, e, fade=0.3, **kw: A.append({"char": c, "anim": anim, "start": s, "end": e, "fade": fade, **kw})
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": s, "end": e})
sit_kid = lambda s, e: act("noob", "sit", s, e, 0.0)

# --- sister: on her phone, two inhales (ah... ah...), sneeze, kid shocked
s, z = S_SIS, SNZ["sister"]
act("sister", "sitScroll", -1, z - AT + 0.1, 0.0)
act("sister", "sneeze", z - AT, S_MOM, 0.3, sit=True, inhales=2, at=AT, power=0.8, cover="lhand", holdR={"P": 1.3, "R": -0.25})
face("sister", "cool", -1, z - AT); face("sister", "unamused", z - AT, z); face("sister", "smile", z, z + 0.7); face("sister", "cool", z + 0.7, S_MOM)
sit_kid(-1, S_MOM)
face("noob", "happy", -1, z); face("noob", "cat", z + 0.05, S_MOM)
act("noob", "sitStunned", z + 0.05, S_MOM, 0.15)

# --- mom: chopping at the counter, turns round, sneezes at the kid
s, z = S_MOM, SNZ["mom"]
act("mom", "holdOut", s - 0.1, s + 1.0, 0.0)
act("mom", "sneeze", z - AT, S_BRO, 0.35, inhales=2, at=AT, power=1.0, cover="hands")
face("mom", "happy", s, z - AT); face("mom", "scared", z - AT, z); face("mom", "laugh", z, z + 0.7); face("mom", "happy", z + 0.7, S_BRO)
sit_kid(s, S_BRO)
face("noob", "happy", s, z); face("noob", "cat", z + 0.05, S_BRO)
act("noob", "sitStunned", z + 0.05, S_BRO, 0.15)

# --- brother: writing, sneezes, kid unamused
s, z = S_BRO, SNZ["brother"]
act("brother", "write", s - 0.1, z - AT + 0.1, 0.0, armP=1.32)
act("brother", "sneeze", z - AT, S_DAD, 0.3, sit=True, inhales=2, at=AT, power=0.9, cover="arm")
face("brother", "cool", s, z - AT); face("brother", "unamused", z - AT, z); face("brother", "smile", z, z + 0.7); face("brother", "cool", z + 0.7, S_DAD)
sit_kid(s, S_DAD)
face("noob", "happy", s, z); face("noob", "cat", z + 0.05, S_DAD)

# --- dad: watching TV; four slow inhales, head further back each time; the big one
s, z = S_DAD, SNZ["dad"]
act("dad", "sit", s - 0.1, DUR + 1, 0.0)
act("dad", "sneeze", DAD_IN0, DUR + 1, 0.4, sit=True, inhales=4, at=DAD_AT, inhaleLen=0.7, power=1.15, snap=1.7, hold=1.5, armP=0.45)
face("dad", "dad", s, DAD_IN0); face("dad", "dad_scared", DAD_IN0, z); face("dad", "dad_laugh", z, DUR + 1)   # bearded faces (tools/beard_faces.py)
sit_kid(s, DUR + 1)
CUT = z + IMP + LINES
face("noob", "happy", s, INH_DAD[0] + 0.7); face("noob", "nervous", INH_DAD[0] + 0.7, INH_DAD[1] + 0.7)   # after the 1st tilt
face("noob", "shocked", INH_DAD[1] + 0.7, z); face("noob", "stunned", z, CUT); face("noob", "flat", CUT, DUR + 1)   # o_o after the 2nd; -_- on the close-up
act("noob", "sitStunned", z, DUR + 1, 0.1)

# ============================================================ shots
D = lambda p: [p[0] + LX, p[1], p[2]]
shots = [
    # sister: two-shot across the table (kid beside her), orbit + elastic intro
    {"start": S_SIS, "type": "two", "focus": "sister", "pos": [SISX + 3.4, 5.1, 6.2], "target": [SISX + 1.2, 4.0, SITZ], "fov": 62, "move": "static",
     "orbit": -12, "orbitEase": "linear", "intro": {"back": 1.6, "up": 0.3, "dur": 1.1}},
    {"start": SNZ["sister"] - AT, "type": "close", "focus": "sister", "pos": [SISX + 0.3, 5.3, 2.2], "target": [SISX, 4.9, SITZ], "fov": 46, "move": "static", "in": "zoomIn"},
    {"start": SNZ["sister"] - 0.6, "type": "close", "focus": "sister", "pos": [SISX - 0.5, 4.7, 2.2], "target": [SISX - 0.4, 4.5, SITZ], "fov": 46, "move": "static", "in": "cut"},
    {"start": SNZ["sister"] + 0.75, "type": "face", "focus": "noob", "pos": [SISX + 3.2, 5.45, 0.9], "target": [SISX + 3.2, 5.2, SITZ], "fov": 46, "move": "static", "in": "right"},
    # mom: at the counter (from the room), turns to the kid
    {"start": S_MOM, "type": "medium", "focus": "mom", "pos": [12.4, 5.0, 0.4], "target": [12.3, 4.1, -5.4], "fov": 54, "move": "static", "in": "left"},
    {"start": SNZ["mom"] - AT, "type": "close", "focus": "mom", "pos": [8.4, 4.9, -6.6], "target": [12.0, 4.6, -5.4], "fov": 46, "move": "static", "in": "zoomIn"},
    {"start": SNZ["mom"] - 0.6, "type": "close", "focus": "mom", "pos": [8.4, 4.3, -7.0], "target": [12.0, 4.6, -5.4], "fov": 42, "move": "static", "in": "cut"},
    {"start": SNZ["mom"] + 0.75, "type": "face", "focus": "noob", "pos": [10.4, 5.75, -6.4], "target": [STX, 5.55, STZ], "fov": 44, "move": "static", "in": "right"},
    # brother: across the table, kid at the end
    {"start": S_BRO, "type": "two", "focus": "brother", "pos": [-1.0, 8.2, 7.4], "target": [-6.0, 3.6, -1.0], "fov": 56, "move": "static", "in": "down"},
    {"start": SNZ["brother"] - AT, "type": "close", "focus": "brother", "pos": [BROX + 0.3, 5.3, 2.2], "target": [BROX, 4.9, SITZ], "fov": 46, "move": "static", "in": "zoomIn"},
    {"start": SNZ["brother"] - 0.6, "type": "close", "focus": "brother", "pos": [BROX + 3.6, 5.6, 1.6], "target": [BROX, 4.7, SITZ], "fov": 50, "move": "static", "in": "cut"},
    {"start": SNZ["brother"] + 0.75, "type": "face", "focus": "noob", "pos": [-4.9, 5.3, 0.8], "target": [-7.85, 5.2, 0.5], "fov": 46, "move": "static", "in": "left"},
    # dad: living room, TV on; inhales one by one
    {"start": S_DAD, "type": "wide", "focus": "dad", "pos": D([9.5, 6.5, -6.5]), "target": D([-4.2, 2.8, 3.6]), "fov": 62, "move": "static", "in": "right",
     "light": {"keyDir": [0.9, -0.34, 0.25], "rimDir": [0.9, -0.3, 0.3], "ambient": 0.8, "exposure": 1.1}},
    {"start": DAD_IN0, "type": "medium", "focus": "dad", "pos": D([0.6, 4.4, -1.0]), "target": D([0, 4.1, SZ + 0.25]), "fov": 52, "move": "static", "in": "zoomIn"},
    {"start": INH_DAD[0] + 0.75, "type": "face", "focus": "noob", "pos": D([AX + 3.2, 5.05, AZ - 0.4]), "target": D([AX, 5.0, AZ]), "fov": 46, "move": "static", "in": "left"},   # 1st look: nervous
    {"start": INH_DAD[1] - 0.05, "type": "close", "focus": "dad", "pos": D([0.6, 4.6, -0.2]), "target": D([0, 4.4, SZ + 0.25]), "fov": 48, "move": "static", "in": "cut"},
    {"start": INH_DAD[1] + 0.75, "type": "face", "focus": "noob", "pos": D([AX + 3.2, 5.05, AZ - 0.4]), "target": D([AX, 5.0, AZ]), "fov": 44, "move": "static", "in": "cut"},   # 2nd look: o_o
    {"start": DAD_IN0 + 2.4, "type": "close", "focus": "dad", "pos": D([-0.6, 5.5, 1.6]), "target": D([0, 4.8, SZ + 0.25]), "fov": 46, "move": "static", "in": "right"},
    {"start": DAD_IN0 + 3.6, "type": "face", "focus": "dad", "pos": D([0.2, 5.6, 2.3]), "target": D([0, 4.9, SZ + 0.25]), "fov": 42, "move": "push", "in": "zoomIn"},
    # the sneeze: black + star (drawn over the face shot), then the impact frame on a high angle with dad and the kid, then a hard cut to the kid's face
    {"start": SNZ["dad"] + IMP, "type": "high", "focus": "dad", "pos": D([4.5, 10.0, 1.0]), "target": D([-2.6, 3.2, 4.6]), "fov": 68, "move": "static", "in": "cut"},
    {"start": CUT, "type": "close", "focus": "noob", "pos": D([AX + 3.3, 6.0, AZ - 3.4]), "target": D([AX - 0.6, 5.25, AZ + 0.2]), "fov": 50, "move": "static", "in": "cut", "handheld": 0},
]

LBL = [(S_SIS, S_MOM, "Sister:"), (S_MOM, S_BRO, "Mom:"), (S_BRO, S_DAD, "Brother:"), (S_DAD, DUR, "Dad:")]
script = {
    "fps": 60, "duration": round(DUR, 3), "captions": False, "transitions": False, "autoFrame": False,
    "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018},
    "title": "How everyone in my family sneezes",
    "labels": [{"start": a, "end": b, "text": t} for a, b, t in LBL],
    "lighting": "skit", "mainCharacter": "noob",
    "characters": chars, "moves": moves, "actions": A, "shots": shots,
    # dad's sneeze: the screen goes black and the user's star grows and shrinks over his face, turning (quad in-out)
    "star": {"start": SNZ["dad"], "end": SNZ["dad"] + STAR, "img": "/assets/fx/star.png", "at": [0.5, 0.36], "size": 0.62, "spin": 0.5},
    # impact frames at 24 fps: two-tone streaks. First on the high shot, bursting from dad's head: 4 drawings blink white/black,
    # then the lines move out, every other drawing short then long again, and shrink away (the ones nearest his head first).
    # They restart on the cut to the kid (pointing off screen bottom left) and shrink away the same way.
    "impact": [
        {"start": SNZ["dad"] + IMP, "end": CUT, "fps": 24, "blink": 4, "solid": 2, "grow": [SNZ["dad"] + IMP + 0.17, CUT], "len": [25, 70], "maxLen": 70,
         "move": [0, 160], "moveEase": 3, "pulse": 0.45, "shrink": {"from": SNZ["dad"] + IMP + 0.6, "dur": 0.5, "spread": 0.6},
         "thick": [2, 5], "gap": [1, 3], "edge": 32, "focus": [0.18, 0.47]},
        {"start": CUT, "end": DUR + 1, "fps": 24, "solid": 2, "grow": [CUT, CUT + 1.2], "len": [25, 70], "maxLen": 70,
         "move": [0, 300], "moveEase": 3, "pulse": 0.45, "shrink": {"from": CUT + 0.6, "dur": 0.5, "spread": 0.6},
         "thick": [2, 5], "gap": [1, 3], "edge": 32, "focus": [-0.35, 0.8]}],
    # camera shake through the impact: small at first, stronger and stronger (no shake on the inhales)
    "shakes": [{"t": round(SNZ["dad"] + IMP + 0.12 * i, 3), "amp": round(0.004 + 0.05 * (i / 15) ** 2, 4), "len": 0.3} for i in range(16)],
    "lightingOverrides": {"ambient": 0.58, "ambientSky": "#B9A58C", "ambientGround": "#6E5A46",
                          "key": 2.2, "keyColor": "#FFB066", "keyDir": [0.35, -0.34, 1.0],
                          "fill": 0.3, "fillColor": "#8C96B8", "fillDir": [0.7, -0.3, 0.6],
                          "rim": 0.12, "rimColor": "#FFC890", "rimDir": [0.4, -0.3, 1.0],
                          "shadowDarkness": 0.12, "exposure": 1.0, "vignette": 1.9,
                          "bloom": {"threshold": 0.8, "weight": 0.3, "kernel": 64}, "glow": 0.55,
                          "grade": {"globalSaturation": -5, "shadowsHue": 25, "shadowsDensity": 12, "highlightsHue": 35, "highlightsDensity": 15}},
    "lights": [{"pos": [1.0, 8.4, 0.3], "color": "#FFC98A", "intensity": 0.5, "range": 13},      # dining pendant
               {"pos": [-1.5, 6.0, -10.5], "color": "#FFB873", "intensity": 0.65, "range": 18},  # patio door
               {"pos": [11.5, 11.0, -4.0], "color": "#FFE6C4", "intensity": 0.35, "range": 12},  # kitchen ceiling light
               {"pos": [LX, 5.0, -8.5], "color": "#8FB8FF", "intensity": 0.8, "range": 16},     # TV glow
               {"pos": [LX + 6.6, 6.0, 7.6], "color": "#FFC98A", "intensity": 0.8, "range": 10}, # floor lamp
               {"pos": [LX - 11.0, 4.0, -8.0], "color": "#FFB0C8", "intensity": 0.4, "range": 7}, # tree lights
               {"pos": [LX, 10.5, 0], "color": "#FFE6C4", "intensity": 0.3, "range": 16}],     # ceiling light
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)

# ============================================================ audio: the user's sneeze sounds, loudest moment on the sneeze
build = os.path.join(HERE, "build")
os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
SR = 48000
mix = np.zeros(int((DUR + 0.5) * SR), np.float32)
used = []
# sound: everyone's sneeze (sounds/<who>.mp3, the loudest moment on the sneeze) and dad's inhale on each head tilt back
# (the user's sounds/dad_inhale_user.wav, its peak near the end of the tilt): each one 1.05x higher in pitch and a bit louder
GAIN = {"sister": 0.45, "mom": 0.75, "brother": 0.75, "dad": 1.0}
cues = [(w, t, 1.0, GAIN[w]) for w, t in SNZ.items()] + [("dad_inhale_user", t0 + 0.6, 1.05 ** k, 0.5 * 1.12 ** k) for k, t0 in enumerate(INH_DAD)]
for who, tz, pitch, gain in cues:
    fs = sorted(glob.glob(os.path.join(HERE, "sounds", who + ".*")))
    if not fs:
        continue
    sr0 = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=sample_rate", "-of", "csv=p=0", fs[0]],
                             capture_output=True, text=True).stdout.split()[0])
    af = f"asetrate={int(sr0 * pitch)},aresample={SR}" if pitch != 1.0 else f"aresample={SR}"   # pitch up (and a touch shorter)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", fs[0], "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    x = x / (np.max(np.abs(x)) + 1e-9) * gain
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    peak = int(np.argmax(env))
    i0 = int(tz * SR) - peak
    a, b = max(0, i0), min(len(mix), i0 + len(x))
    mix[a:b] += x[a - i0:b - i0]
    used.append(f"{who}@{tz:.2f}")
mx = float(np.max(np.abs(mix))) if len(mix) else 0
if mx > 0.98:
    mix *= 0.98 / mx
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-t", f"{DUR}",
                os.path.join(build, "voice.wav")], input=mix.tobytes(), check=True)
print("sounds:", ", ".join(used) if used else "none yet (silent)")
print("sneezes at:", ", ".join(f"{k} {v:.2f}s" for k, v in SNZ.items()), f"| video ends {DUR:.2f}s")
if bad:
    sys.exit(1)
