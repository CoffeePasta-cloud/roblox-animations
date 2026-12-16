"""Video opening: the kid noob does math homework at the study desk in his room (1.2 s), then the notebook close-up (1.6 s).
The dining room set (shorts/dining-room) is built 120 studs away for the scenes that follow.

Run: python3 shorts/homework-intro/build_script.py   (writes homework.png, script.json, build/timeline.json + silent voice.wav)
Bedroom: x -12..12, z -10..10, floor y 0, ceiling y 11. Study desk against the left wall (x = -12); the kid faces -x.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "shorts", "dining-room"))
from zfight import zfight_check  # noqa: E402
from build_script import dining_room  # noqa: E402

PI = math.pi
X0, X1, Z0, Z1, H, T = -12.0, 12.0, -10.0, 10.0, 11.0, 0.6
WALL = "#B7D3E8"
WALL2 = "#A8C8E0"
CEIL = "#F3F2EE"
PLANK = ["#C99C6B", "#BF915F", "#C4976A"]
WHITE = "#F6F5F0"
DESK = "#E9E1D2"
DESK_TOP = "#D2B48C"
WOOD = "#B5835A"

PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


# ------------------------------------------------------------ shell
pw = 1.6
n = int(round((Z1 - Z0) / pw))
for i in range(n):                                   # planks run along x
    P([X1 - X0, 0.4, pw - 0.05], [0, -0.2, Z0 + pw * (i + 0.5)], PLANK[i % 3], floor=True, noShadow=True)
P([X1 - X0, 0.3, Z1 - Z0], [0, -0.55, 0], "#6E5038", floor=True, noShadow=True)   # dark gaps between planks
P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True)
P([2.6, 0.2, 2.6], [0, H - 0.1, 0], None, shape="cylinder", glow="#FFF4DE")       # ceiling light
P([T, H, Z1 - Z0 + 2 * T], [X0 - T / 2, H / 2, 0], WALL)                          # left (desk wall)
P([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], WALL)                          # right
P([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], WALL2)                                 # back
# front wall with a window opening x -7..-1, y 3.2..8.6
WX0, WX1, WY0, WY1 = -7.0, -1.0, 3.2, 8.6
P([WX0 - X0, H, T], [(X0 + WX0) / 2, H / 2, Z1 + T / 2], WALL2)
P([X1 - WX1, H, T], [(WX1 + X1) / 2, H / 2, Z1 + T / 2], WALL2)
P([WX1 - WX0, WY0, T], [(WX0 + WX1) / 2, WY0 / 2, Z1 + T / 2], WALL2)
P([WX1 - WX0, H - WY1, T], [(WX0 + WX1) / 2, (H + WY1) / 2, Z1 + T / 2], WALL2)
for (sx, sz, px, pz) in ((X1 - X0 - 0.04, 0.12, 0, Z0 + 0.06), (0.12, Z1 - Z0 - 0.3, X0 + 0.06, 0), (0.12, Z1 - Z0 - 0.3, X1 - 0.06, 0)):
    P([sx, 0.45, sz], [px, 0.3, pz], WHITE)                                       # skirting
# window: white frame, cross bars, glass, sky + tree outside, sill
WC = ((WX0 + WX1) / 2, (WY0 + WY1) / 2)
P([WX1 - WX0 + 0.5, 0.36, 0.8], [WC[0], WY0 - 0.1, Z1 - 0.1], WHITE)              # sill
P([WX1 - WX0, 0.3, 0.5], [WC[0], WY1 - 0.15, Z1 + 0.3], WHITE)
for x in (WX0 + 0.15, WX1 - 0.15):
    P([0.3, WY1 - WY0 - 0.3, 0.5], [x, (WY0 + WY1 - 0.3) / 2 + 0.0, Z1 + 0.3], WHITE)
P([0.18, WY1 - WY0 - 0.6, 0.36], [WC[0], WC[1] - 0.0, Z1 + 0.32], WHITE)
P([WX1 - WX0 - 0.6, 0.18, 0.36], [WC[0], WC[1] + 0.3, Z1 + 0.32], WHITE)
P([WX1 - WX0 - 0.5, WY1 - WY0 - 0.5, 0.06], [WC[0], WC[1], Z1 + 0.42], "#DDEEF7", alpha=0.15)
P([30, 20, 0.5], [WC[0], 6, Z1 + 12], "#9CCBF0", flat=True, noShadow=True)          # sky
P([8, 7, 6], [WC[0] - 3, 6.5, Z1 + 9], "#6FA04F", shape="sphere")                  # tree outside
P([0.8, 6, 0.8], [WC[0] - 3, 2.7, Z1 + 9], "#7A5636", shape="cylinder")
P([40, 0.4, 20], [WC[0], -0.3, Z1 + 10.6], "#86B65A", noShadow=True)                # lawn
# curtains: rod + two gathered panels, pleats alternate depth
P([WX1 - WX0 + 3.2, 0.14, 0.14], [WC[0], WY1 + 0.7, Z1 - 0.7], "#8E7A62")
for side, x0 in ((-1, WX0 - 1.4), (1, WX1 + 0.1)):
    for k in range(4):
        P([0.42, WY1 - WY0 + 3.1, 0.06], [x0 + 0.33 * k, (WY0 + WY1) / 2 - 0.5, Z1 - (0.45 if k % 2 else 0.6)], "#F0C04D",
          rotY=0.3 if k % 2 else -0.3)

# ------------------------------------------------------------ study desk on the left wall: top y 2.55
DTOP, DZ0, DZ1, DX = 2.55, -3.6, 3.6, -10.7              # desk depth x -12..-9.4
P([2.6, 0.16, DZ1 - DZ0], [DX, DTOP - 0.08, 0], DESK_TOP)
P([2.3, 0.3, DZ1 - DZ0 - 0.3], [DX - 0.1, DTOP - 0.31, 0], DESK)                   # apron under the top
P([2.4, DTOP - 0.46, 2.4], [DX - 0.05, (DTOP - 0.46) / 2, -2.3], DESK)              # drawer pedestal (left of the kid)
for k in range(3):
    y = 0.45 + k * 0.62
    P([0.06, 0.52, 2.1], [DX + 1.19, y, -2.3], "#F3EEE4")                          # drawer fronts
    P([0.1, 0.1, 0.5], [DX + 1.25, y + 0.05, -2.3], "#8C8C88")                     # handles
P([2.2, DTOP - 0.46, 0.2], [DX - 0.1, (DTOP - 0.46) / 2, 3.35], DESK)                 # end panel (right of the kid)
P([0.12, 1.5, DZ1 - DZ0 - 0.6], [X0 + 0.07, 1.3, 0], DESK)                         # modesty panel at the wall
# hutch shelf on the wall above the desk + books
P([1.4, 0.16, DZ1 - DZ0], [X0 + 0.7, 6.1, 0], WOOD)
P([1.4, 0.16, DZ1 - DZ0], [X0 + 0.7, 7.9, 0], WOOD)
BOOKC = ["#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A", "#8E5CC2", "#F08A3C", "#2E9FA6"]
z = DZ0 + 0.3
for i in range(14):
    h = 1.0 + (i * 7 % 5) * 0.12
    P([1.0, h, 0.28], [X0 + 0.65, 6.18 + h / 2 + 0.01, z], BOOKC[i % 7])
    z += 0.34
P([0.7, 0.9, 0.7], [X0 + 0.7, 8.43, -2.6], "#FFD447", shape="sphere")             # trophy-ish ball on the top shelf
P([0.5, 0.8, 0.5], [X0 + 0.7, 8.38, 2.4], "#5AB0E0", shape="cylinder")
# times-table poster on the wall above the shelf
P([0.08, 2.3, 3.0], [X0 + 0.04, 9.4, -1.4], "#FFFFFF")
for r in range(4):
    for c in range(5):
        P([0.06, 0.35, 0.42], [X0 + 0.1, 10.2 - r * 0.5, -2.45 + c * 0.53], ["#F26B5B", "#57B8E8", "#F5C542", "#7BCB6B"][(r + c) % 4])
# desk lamp (far end of the desk), pencil cup, closed textbook, eraser
P([0.9, 0.12, 0.9], [-11.2, DTOP + 0.06, 2.6], "#2F6FB3", shape="cylinder")
P([0.12, 1.5, 0.12], [-11.2, DTOP + 0.8, 2.6], "#2F6FB3", rotX=0.25)
P([0.12, 1.3, 0.12], [-11.2, DTOP + 1.85, 2.15], "#2F6FB3", rotX=-0.9)
P([0.9, 0.6, 0.9], [-11.2, DTOP + 1.95, 1.55], "#2F6FB3", shape="cylinder", rotX=0.6)
P([0.4, 0.2, 0.4], [-11.2, DTOP + 1.72, 1.4], None, shape="sphere", glow="#FFE6B0")
P([0.55, 0.8, 0.55], [-11.3, DTOP + 0.4, 1.5], "#E8503A", shape="cylinder")      # pencil cup
for k, col in enumerate(("#F2C230", "#3A9AD9", "#45B068")):
    P([0.07, 1.0, 0.07], [-11.3 + 0.1 * (k - 1), DTOP + 0.95, 1.5 + 0.08 * (k - 1)], col, shape="cylinder", rotZ=0.12 * (k - 1))
P([1.3, 0.28, 1.6], [-11.05, DTOP + 0.14, -2.2], "#2F7BCB")                          # math textbook (closed)
P([1.2, 0.04, 1.5], [-11.05, DTOP + 0.3, -2.2], "#F5C542", noShadow=True)            # its cover label (smaller, raised)
# the homework notebook: portrait page, text top toward the wall (-x)
NBX, NBZ = -10.15, -0.55   # under his writing hand
P([1.62, 0.08, 1.24], [NBX, DTOP + 0.04, NBZ], "#E04A3A", rotY=0.06)                # cover (peeks out round the page)
P([1.55, 0.05, 1.16], [NBX, DTOP + 0.105, NBZ], None, id="page", image="/shorts/homework-intro/homework.png", rotY=0.06)
P([0.32, 0.12, 0.2], [NBX + 0.25, DTOP + 0.06, NBZ + 1.0], "#F49AB4")               # eraser
# his pencil, put down on the page while we look at it (in his hand otherwise: the character's "pencil")
PY = DTOP + 0.13 + 0.065
for size, z, col in (([0.13, 0.62, 0.13], 0.0, "#F2C230"), ([0.1, 0.16, 0.1], -0.39, "#F3D5A8"), ([0.04, 0.05, 0.04], -0.49, "#333333"),
                     ([0.135, 0.07, 0.135], 0.345, "#C8C8C8"), ([0.13, 0.16, 0.13], 0.455, "#F49AB4")):   # 1.05 long, fits across the page
    P(size, [NBX + 0.55, PY, NBZ - 0.02 + z], col, shape="cylinder", rotX=PI / 2, show=[1.2, 2.8], noCollide=True, noShadow=False)

# ------------------------------------------------------------ kid's chair (back toward +x)
CX, CZ, SEAT = -8.05, 0.2, 1.5
P([1.8, 0.2, 1.8], [CX, SEAT - 0.1, CZ], "#E8503A", noCollide=True)
P([0.2, 2.0, 1.7], [CX + 0.85, SEAT + 1.0, CZ], "#E8503A", noCollide=True)
for sx in (-1, 1):
    for sz in (-1, 1):
        P([0.14, SEAT - 0.2, 0.14], [CX + sx * 0.75, (SEAT - 0.2) / 2, CZ + sz * 0.75], "#9A9A9A", noCollide=True)

# ------------------------------------------------------------ bed (right wall, head at the back wall), nightstand
BX, BZ0, BZ1 = 8.6, -9.9, -1.5
P([6.6, 1.1, BZ1 - BZ0 - 0.5], [BX, 0.75, (BZ0 + BZ1) / 2 + 0.2], WOOD)                          # frame
P([6.3, 0.9, BZ1 - BZ0 - 0.3], [BX, 1.75, (BZ0 + BZ1) / 2 + 0.1], "#F7F7F2")        # mattress
P([6.44, 0.4, 5.6], [BX, 2.32, BZ1 - 2.9], "#3E7FD0")                               # blanket
P([6.5, 1.0, 0.3], [BX, 1.82, BZ1 + 0.05], "#3E7FD0")                              # blanket fold over the foot
P([3.0, 0.6, 1.4], [BX, 2.45, BZ0 + 1.2], "#FFFFFF")                                # pillow
P([6.8, 3.6, 0.4], [BX, 1.8, BZ0 + 0.2 - 0.02], WOOD)                               # headboard
for k in range(4):
    P([0.35, 0.35, 0.35], [BX - 2 + k * 1.3, 2.7, BZ1 - 1.5], ("#F2C230", "#E8503A", "#45B068", "#FFFFFF")[k], shape="sphere")
P([2.0, 2.0, 1.8], [4.0, 1.0, BZ0 + 1.0], "#E9E1D2")                                # nightstand
P([0.05, 0.6, 1.4], [5.02, 1.5, BZ0 + 1.0], "#F3EEE4")
P([0.7, 0.6, 0.7], [4.0, 2.3, BZ0 + 1.0], "#2F6FB3", shape="cylinder")
P([1.1, 0.8, 1.1], [4.0, 3.0, BZ0 + 1.0], "#FFF3D6", shape="cylinder")
P([0.06, 3.0, 4.0], [X1 - 0.04, 6.0, -6.0], "#FFFFFF")                               # rocket poster over the bed
P([0.08, 1.8, 0.8], [X1 - 0.09, 6.2, -6.0], "#E8503A")
P([0.08, 0.6, 0.6], [X1 - 0.09, 7.4, -6.0], "#F2C230", shape="sphere")

# ------------------------------------------------------------ wardrobe (back wall, left), door (right wall), toy box, shelf, rug
P([5.0, 8.5, 2.4], [-5.5, 4.25, Z0 + 1.2], "#E9E1D2")
P([0.08, 7.9, 0.06], [-5.5, 4.45, Z0 + 2.43], "#C9BFAE")
for sx in (-1, 1):
    P([2.35, 7.9, 0.06], [-5.5 + sx * 1.22, 4.45, Z0 + 2.43], "#F3EEE4")
    P([0.12, 0.9, 0.12], [-5.5 + sx * 0.35, 4.6, Z0 + 2.5], "#8C8C88")
P([0.5, 7.8, 4.6], [X1 - 0.25, 3.9, 6.5], WHITE)                                     # door casing
P([0.56, 7.4, 4.0], [X1 - 0.3, 3.7, 6.5], "#C69A6A")                                 # door
P([0.3, 0.3, 0.3], [X1 - 0.7, 3.7, 5.0], "#C9A13F", shape="sphere")
P([3.2, 1.8, 2.0], [7.2, 0.9, 8.6], "#E8503A")                                       # toy box
P([3.3, 0.25, 2.1], [7.2, 1.93, 8.6], "#F2C230")
P([1.1, 1.1, 1.1], [4.6, 0.55, 8.2], "#FFFFFF", shape="sphere")                      # football
P([7.5, 0.06, 7.5], [1.5, 0.03, 1.0], "#7FC6A4", shape="cylinder", floor=True, noShadow=True)   # round rug
P([5.5, 0.06, 5.5], [1.5, 0.09, 1.0], "#F6E3A3", shape="cylinder", floor=True, noShadow=True)
P([1.6, 0.2, 1.6], [3.0, 9.0, -9.85], "#2C2C2C", shape="cylinder", rotX=PI / 2)    # wall clock
P([1.35, 0.1, 1.35], [3.0, 9.0, -9.7], "#FFFFFF", shape="cylinder", rotX=PI / 2)
P([0.06, 0.5, 0.04], [3.0, 9.18, -9.63], "#222222")
P([0.4, 0.06, 0.04], [3.13, 9.0, -9.59], "#222222")

# the low evening sun, seen through the bedroom window: on the line back along the bedroom key light (sun) direction,
# a hot white-yellow disc with a warm halo (blooms); beyond the tree, fogless
SD = [0.45, 0.34, 1.0]; _n = (SD[0] ** 2 + SD[1] ** 2 + SD[2] ** 2) ** 0.5; SD = [v / _n for v in SD]
SUNP = [-4.0 + SD[0] * 70, 5.9 + SD[1] * 70, 10.0 + SD[2] * 70]
P([4.2, 4.2, 4.2], SUNP, None, shape="sphere", glow="#FFF7E6", noShadow=True, noCollide=True)
P([7.5, 7.5, 7.5], SUNP, None, shape="sphere", glow="#FFC266", alpha=0.35, noShadow=True, noCollide=True)
P([13.0, 13.0, 13.0], SUNP, None, shape="sphere", glow="#FF9A40", alpha=0.12, noShadow=True, noCollide=True)
bedroom = list(PROPS)
DR = dining_room(ox=120.0)
PROPS.extend(DR)

# ------------------------------------------------------------ dining room: the brother's homework (table top y 3.2, he sits at x 119)
OX, TH = 120.0, 3.2
BRX, BRZ, KIDX, SEATZ = OX - 1.0, -2.75, OX + 2.2, -2.75          # brother in chair c2, the kid takes c3 next to him
PGX, PGZ = BRX - 1.1, -1.15                     # his page sits under his writing (right) hand
P([1.24, 0.08, 1.62], [PGX, TH + 0.1, PGZ], "#3B7DD8", rotY=-0.08)                                # notebook cover
P([1.64, 0.05, 1.16], [PGX, TH + 0.165, PGZ], None, image="/shorts/homework-intro/bro_homework.png", rotY=PI / 2 - 0.08, id="page2")
P([1.5, 0.28, 1.2], [BRX - 3.0, TH + 0.2, -1.0], "#E8503A", rotY=0.2)                                     # his textbook
# more sheets on the table (paper 0.035 thick, resting right on the table top at TH + 0.06)
PAP = "/shorts/homework-intro/"
P([1.08, 0.035, 1.46], [OX + 0.7, TH + 0.0775, -0.6], None, image=PAP + "lined_page.png", rotY=0.35, noCollide=True)
P([1.04, 0.035, 1.42], [OX + 0.85, TH + 0.1125, -0.42], "#F7F4EC", rotY=0.62, noCollide=True)                   # a blank sheet on top
P([1.08, 0.035, 1.46], [OX - 1.9, TH + 0.0775, 0.9], None, image=PAP + "extra_page.png", rotY=-0.4, noCollide=True)
# the kid's own homework and pencil: carried in from his room (left hand), then, still below the table, he tosses both up onto
# it before he hops up into the chair
NB2 = [KIDX + 0.55, -1.0]
CARRY = {"char": "noob", "joint": "lsh", "grip": [0, -1.7, 0], "phases": [{"from": 4.4, "at": [0.42, -0.5, 0], "roll": PI / 2}]}
NBR = [NB2[0], TH + 0.1, NB2[1]]
NTH = {"t0": 7.45, "t1": 8.0, "from": [KIDX + 0.4, 0.3, -2.4], "h": 2.8, "spin": [2 * PI, 0.6, 0.3], "pivot": NBR, "bounce": 0.12}
P([1.62, 0.08, 1.24], [NB2[0], TH + 5, NB2[1]], "#E04A3A", show=[4.4, 7.45], noCollide=True, carry=CARRY)   # (pos unused: the hand places it)
P([1.55, 0.05, 1.16], [NB2[0], TH + 5.1, NB2[1]], None, image="/shorts/homework-intro/homework.png", rotY=PI / 2 + 0.15, show=[4.4, 7.45],
  noCollide=True, carry=CARRY, carryLocal=[0, 0.065, 0])
P([1.62, 0.08, 1.24], NBR, "#E04A3A", rotY=PI / 2 + 0.15, show=[7.45, 99], noCollide=True, throw=NTH)
P([1.55, 0.05, 1.16], [NB2[0], TH + 0.165, NB2[1]], None, image="/shorts/homework-intro/homework.png", rotY=PI / 2 + 0.15, show=[7.45, 99],
  noCollide=True, throw=NTH)
# his pencil, tossed just after, lands on the table beside it
PCP = [KIDX - 0.35, TH + 0.06 + 0.065, -1.2]
PTH = {"t0": 7.5, "t1": 8.08, "from": [KIDX - 0.3, 0.3, -2.4], "h": 3.0, "spin": [3 * PI, 2.0, 0], "pivot": PCP, "bounce": 0.15}
for size, z, col in (([0.13, 0.62, 0.13], 0.0, "#F2C230"), ([0.1, 0.16, 0.1], -0.39, "#F3D5A8"), ([0.04, 0.05, 0.04], -0.49, "#333333"),
                     ([0.135, 0.07, 0.135], 0.345, "#C8C8C8"), ([0.13, 0.16, 0.13], 0.455, "#F49AB4")):
    # lying along z, then turned 0.5 rad: place each part along that direction
    P(size, [PCP[0] + z * math.sin(0.5), PCP[1], PCP[2] + z * math.cos(0.5)], col, shape="cylinder", rotX=PI / 2, rotY=0.5,
      show=[7.5, 99], noCollide=True, throw=PTH)
bad = zfight_check(PROPS)
for ia, ib, d, where in bad:
    print(f"[z-fight] {ia} {PROPS[ia]['size']}@{PROPS[ia]['pos']} vs {ib} {PROPS[ib]['size']}@{PROPS[ib]['pos']} gap {d} near {where}")
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(bedroom)} bedroom + {len(DR)} dining props")

subprocess.run([sys.executable, os.path.join(HERE, "make_page.py")], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "make_extra_pages.py")], check=True)

T_PEEK, T_PAGE, T_REACT = 9.2, 10.1, 11.8   # he leans over to look / his brother's page (1.7 s) / his reaction
T_BRO = 17.7                    # his brother turns to him: cool face through the tilt, smiles 1.4 s, then a flat, unimpressed look
T_UNA = T_BRO + 0.7 + 1.4
T_WAVE = T_UNA + 0.8            # the kid, still frozen
T_SWING = T_WAVE + 1.5          # after a 1.5 s pause the brother swings a hand in front of his face
DUR = T_SWING + 2.2
ORBIT = -16   # degrees, linear, round toward his face
script = {
    "fps": 60, "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018}, "duration": DUR, "title": "", "captions": False, "transitions": False, "autoFrame": False,
    "lighting": "skit",
    "characters": {
        # kid noob: small body, near-normal head; sitting on the chair seat (thigh underside 0.36 below the root offset)
        "noob": {"position": [CX - 0.15, SEAT - 0.36, CZ], "rotationY": -PI / 2, "scale": 0.72, "headScale": 1.3,
                 "outfit": False, "faceY": 0.12, "armDrag": 1,
                 "pencil": {"hand": "r", "show": [[-1, 1.2], [2.8, 7.45]], "hold": [[4.4, 7.45]], "lean": -0.35, "rotX": 1.04, "length": 1.1, "surface": DTOP + 0.13}},   # held upright at the end of his fist, tip on the page
        # his brother: a bit older, student uniform, black spiky hair; sits writing at the dining table
        "bro": {"position": [BRX, 2.175 - 0.5, BRZ], "rotationY": 0,   # normal-size body
                "outfit": "maleStudent", "accessories": ["coolHair"], "faceY": 0.1,
                "pencil": {"hand": "r", "pen": True, "lean": -0.35, "color": "#2457C5", "rotX": 1.04, "length": 0.9, "surface": TH + 0.19},   # a blue pen
                "colors": {"head": "#CC8E69", "arms": "#CC8E69", "skin": "#CC8E69", "torso": "#2B3A55", "legs": "#2B2B30"}},
    },
    "mainCharacter": "noob",
    # the kid: bedroom -> dining-room doorway (cut) -> walks toward the table -> (cut) pops up behind the table into the chair by his brother
    "moves": [
        {"char": "noob", "t": 4.4, "pos": [OX - 3.6, 0, 8.4], "yaw": 2.3, "ease": "step"},
        {"char": "noob", "t": 5.9, "pos": [OX - 3.6, 0, 8.4]},
        {"char": "noob", "t": 7.4, "pos": [OX - 1.6, 0, 6.6], "ease": "linear"},        # slow walk, constant speed (~1.8 studs/s), feet planted
        {"char": "noob", "t": 7.45, "pos": [KIDX, -2.8, SEATZ], "yaw": 0, "ease": "step"},
        {"char": "noob", "t": 8.1, "pos": [KIDX, -2.8, SEATZ], "faceDir": False},   # waits for them to land
        {"char": "noob", "t": 9.0, "pos": [KIDX, 2.175 - 0.36, SEATZ], "faceDir": False, "ease": "bouncy"},   # hops up into the chair: overshoot, bounce, settle
        {"char": "bro", "t": T_SWING, "pos": [BRX, 2.175 - 0.5, BRZ], "yaw": 0, "faceDir": False, "ease": "step"},
        {"char": "bro", "t": T_SWING + 0.35, "pos": [BRX + 0.65, 2.175 - 0.5 + 0.7, BRZ], "faceDir": False}   # half rises off the seat so the arm comes in level,          # shifts over in his chair to reach the kid
    ],
    "actions": [{"char": "noob", "anim": "write", "start": -1, "end": 1.2, "fade": 0.25, "armP": 1.5},   # arm up and out so the hand is over his page
                {"char": "noob", "anim": "write", "start": 1.2, "end": 2.8, "fade": 0.0, "armP": 1.4, "still": True},   # stops: pencil put down
                {"char": "noob", "anim": "sitConfused", "start": 2.55, "end": 4.4, "fade": 0.3},   # stuck: looks up, scratches his head
                {"char": "noob", "face": "sleepy", "start": 0, "end": 2.8},
                {"char": "noob", "face": "confused", "start": 2.8, "end": 4.4},
                {"char": "noob", "face": "sleepy", "start": 4.4, "end": 7.45},                       # walks in with the first shot's face
                {"char": "noob", "anim": "sit", "start": 7.45, "end": DUR + 1, "fade": 0.0},
                {"char": "noob", "anim": "sitArmsOut", "start": 7.95, "end": 9.35, "fade": 0.25},     # arms out to the sides as he comes up (they drag)
                {"char": "noob", "face": "cat", "start": 7.45, "end": T_REACT},                       # :3 from the moment he pops up
                {"char": "noob", "anim": "sitPeek", "start": T_PEEK, "end": T_REACT, "fade": 0.35, "look": -1.0, "down": 0.38,
                 "tilt": 0.12, "lift": 0.25, "liftAt": 0.45},                                       # rises a bit and leans over to look at his brother's page
                {"char": "noob", "anim": "sitStunned", "start": T_REACT, "end": DUR + 1, "fade": 0.0},   # frozen by what he saw
                {"char": "noob", "face": "stunned", "start": T_REACT, "end": DUR + 1},
                {"char": "bro", "face": "cool", "start": -1, "end": T_BRO + 0.7},       # still cool while he turns and tilts                           # his calm, cool face
                {"char": "bro", "anim": "write", "start": -1, "end": T_BRO, "fade": 0, "armP": 1.32},   # hand just above the page, pen tip on it
                {"char": "bro", "face": "smile", "start": T_BRO + 0.7, "end": T_UNA},    # then smiles (1.4 s)
                {"char": "bro", "face": "unamused", "start": T_UNA, "end": DUR + 1},
                {"char": "bro", "anim": "sitTurnTilt", "start": T_BRO, "end": T_SWING, "fade": 0.0, "look": 0.75, "tilt": 0.3, "in": 0.7,
                 "back": 0.14, "backAt": T_UNA - T_BRO, "backIn": 0.6},   # turns to him, smiles, tilts his head; leans back a bit as his face goes :o
                {"char": "bro", "anim": "sitReachWave", "start": T_SWING, "end": DUR + 1, "fade": 0.0, "armR": 1.6, "armP": 0.75, "tilt": 0.1, "wave": 0.75, "rate": 1.0}],                                   # waves a hand in front of his face
    # lighting: the classroom short's look (warm low sun through the windows, vignette, bloom, warm grade), a bit
    # darker; light comes in from the windows and the lamps. The bedroom sun comes through its window (+z); after the
    # cut to the dining room the shots' "light" swaps the sun to come through the patio door (-z).
    "lightingOverrides": {"ambient": 0.48, "ambientSky": "#B9A58C", "ambientGround": "#6E5A46",
                          "key": 2.2, "keyColor": "#FFB066", "keyDir": [-0.45, -0.34, -1.0],
                          "fill": 0.1, "fillColor": "#8C96B8", "fillDir": [0.7, -0.3, 0.6],
                          "rim": 0.12, "rimColor": "#FFC890", "rimDir": [-0.4, -0.3, -1.0],
                          "shadowDarkness": 0.12, "exposure": 0.98, "vignette": 1.9,
                          "bloom": {"threshold": 0.8, "weight": 0.3, "kernel": 64}, "glow": 0.55,
                          "grade": {"globalSaturation": -5, "shadowsHue": 25, "shadowsDensity": 12, "highlightsHue": 35, "highlightsDensity": 15}},
    "lights": [{"pos": [-11.0, 4.0, 1.4], "color": "#FFC98A", "intensity": 0.9, "range": 7},          # desk lamp
               {"pos": [-4.0, 6.0, 8.6], "color": "#FFB873", "intensity": 0.6, "range": 15},           # bedroom window
               {"pos": [0, 9.5, 0], "color": "#FFE6C4", "intensity": 0.18, "range": 14},            # bedroom ceiling light
               {"pos": [OX + 0.0, 8.4, 0.3], "color": "#FFC98A", "intensity": 0.5, "range": 13},    # dining pendant
               {"pos": [OX - 1.5, 6.0, -10.5], "color": "#FFB873", "intensity": 0.65, "range": 18},  # patio door
               {"pos": [OX + 11.5, 11.0, -4.0], "color": "#FFE6C4", "intensity": 0.2, "range": 10}],  # kitchen ceiling light
    # skit style: still camera with handheld drift on every shot, a placed camera on a character follows their body;
    # every cut has a motion transition (pan / tilt / zoom), eased back in-out, pans roll toward their side
    "shots": [
        # 0-1.2 s: the kid at his desk, camera slowly orbiting round him while it looks at him
        {"start": 0, "type": "medium", "focus": "noob", "pos": [-11.0, 3.5, -4.9], "target": [-8.4, 3.1, 0.6], "fov": 56, "move": "static",
         "orbit": ORBIT, "orbitEase": "linear", "intro": {"back": 1.6, "up": 0.3, "dur": 1.1}},   # settles in from further back, elastic
        # 1.2-2.8 s: the homework, three he can't answer (tilt down onto the page)
        {"start": 1.2, "type": "medium", "focus": "page", "pos": [-9.62, 4.75, NBZ + 0.15], "target": [NBX - 0.05, DTOP, NBZ + 0.15], "fov": 48,
         "move": "static", "in": "down"},
        # 2.8-4.4 s: his face, confused (zoom through the cut)
        {"start": 2.8, "type": "face", "focus": "noob", "pos": [-11.3, 4.2, -1.6], "target": [-8.4, 3.75, 0.2], "fov": 44,
         "move": "static", "in": "zoomIn"},
        # 4.4-5.9 s: new room: his brother doing homework at the dining table (whip pan); sun now through the patio door
        {"start": 4.4, "type": "medium", "focus": "bro", "pos": [OX - 0.4, 4.6, 4.4], "target": [BRX, 4.0, BRZ], "fov": 50, "move": "static",
         "in": "right", "light": {"keyDir": [0.35, -0.34, 1.0], "rimDir": [0.4, -0.3, 1.0], "ambient": 0.58, "fill": 0.3}},
        # 5.9-7.6 s: the kid walks in toward the table (camera pans with him)
        {"start": 5.9, "type": "wide", "focus": "noob", "pos": [OX + 4.5, 3.6, 11.8], "target": [OX - 3.5, 3.1, 8.5], "fov": 46, "move": "static",
         "in": "zoomOut", "followRef": 6.65, "followPos": 0.15, "followAmt": 0, "aim": [0, -0.7, 0]},   # keeps him centred
        # 7.6-10.4 s: across the table from the brother; the kid comes up from below (tilt up) and sits next to him
        {"start": 7.45, "type": "two", "focus": "bro", "pos": [OX + 2.7, 4.95, 5.2], "target": [OX + 1.35, 4.0, -2.7], "fov": 62, "followPos": 0.2, "followAmt": 0.4, "move": "static", "in": "up"},
        # his brother's homework, over the brother's shoulder (1.7 s)
        {"start": T_PAGE, "type": "medium", "focus": "page2", "pos": [PGX, TH + 2.5, PGZ - 0.75], "target": [PGX, TH + 0.19, PGZ + 0.1], "fov": 44,
         "move": "static", "in": "down"},
        # hard cut: his face, stunned; the camera slowly widens and rolls, the room fades into space, math floats past
        {"start": T_REACT, "type": "face", "focus": "noob", "pos": [KIDX, 4.55, 0.9], "target": [KIDX, 4.35, SEATZ], "fov": 24, "endFov": 50,
         "moveEase": "linear", "rollTo": 9, "move": "static", "follow": False, "in": "cut",
         "space": {"image": "/assets/backgrounds/space.jpg", "from": 0.4, "to": 2.6, "dist": 9, "behind": 3.85},
         "mathFloat": {"from": 0.6, "fadeIn": 1.4, "count": 14}},
        # his brother turns to him with a smile and a head tilt (the kid out of frame)
        {"start": T_BRO, "type": "face", "focus": "bro", "pos": [OX, 5.45, 1.0], "target": [BRX, 4.95, BRZ], "fov": 50, "move": "static", "follow": False, "in": "left"},
        # the kid, still frozen; his brother's hand waves in front of his face
        {"start": T_WAVE, "type": "face", "focus": "noob", "pos": [KIDX, 4.55, 0.9], "target": [KIDX, 4.3, SEATZ], "fov": 52, "move": "static",
         "follow": False, "in": "right", "dof": {"fStop": 0.5, "focalLength": 220, "focus": 3.25}},   # the brother's hand in the foreground is out of focus
    ],
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)
build = os.path.join(HERE, "build")
os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
os.system(f"ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=24000:cl=mono -t {DUR} {build}/voice.wav")
if bad:
    sys.exit(1)
