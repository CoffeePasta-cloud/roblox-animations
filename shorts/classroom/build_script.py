"""Classroom set (Japanese-style school room). Run: python3 shorts/classroom/build_script.py

Writes script.json next to this file and checks every pair of prop faces for z-fighting:
two faces pointing the same way, closer than MIN_GAP studs and overlapping in area, are an error.
Scale: a character is 5 studs tall (~3 studs per metre).

Room: x -19..19 (windows on -x, doors on +x), z -20 (blackboard) .. 18 (lockers), floor y 0, ceiling y 13.
Students face -z, toward the board.
"""
import json
import math
import os
import sys

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 0.03

X0, X1, Z0, Z1, H = -19.0, 19.0, -20.0, 18.0, 13.0
T = 0.6                     # wall thickness (walls sit outside the room box)

# palette (from the photo)
CREAM = "#EEE7DA"           # lower walls, pillars
TAN = "#D9A06A"             # warm front-wall panel
WALL = "#E7DDCC"            # side/back walls
CEIL = "#F1EFEA"
WOOD_A, WOOD_B = "#C99A5E", "#BE8E53"     # floor planks
DESK_TOP = "#C8783A"        # orange laminate
DESK_EDGE = "#8E5A30"
METAL = "#A9A79F"           # desk/chair frames
TRAY = "#5E5E5C"
SEAT = "#C8803F"
BOARD = "#527A6B"
ALU = "#B9BDB8"
WHITE = "#F7F5EF"
DARK_FRAME = "#5B5F63"
OAK = "#D6A45E"

PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


# ------------------------------------------------------------------ shell
# floor: planks along z, alternating tones (tops share y but never overlap)
pw = 1.9
n = int(round((X1 - X0) / pw))
for i in range(n):
    x = X0 + pw * (i + 0.5)
    P([pw, 0.4, Z1 - Z0], [x, -0.2, (Z0 + Z1) / 2], WOOD_A if i % 2 == 0 else WOOD_B, floor=True, noShadow=True)
# seam lines between planks, slightly raised
for i in range(1, n):
    P([0.06, 0.04, Z1 - Z0 - 0.02], [X0 + pw * i, 0.02, (Z0 + Z1) / 2], "#9C7446", noShadow=True, noCollide=True)

# ceiling + ceiling panel grid (strips hang 0.04 below)
P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, (Z0 + Z1) / 2], "#7E766A", flat=True)
for gx in range(-15, 19, 5):
    P([0.12, 0.05, Z1 - Z0 - 0.1], [gx, H - 0.025, (Z0 + Z1) / 2], "#625C54", flat=True, noShadow=True)
for gz in range(-16, 18, 5):
    P([X1 - X0 - 0.1, 0.04, 0.12], [0, H - 0.07, gz], "#625C54", flat=True, noShadow=True)   # below the x-strips: no shared plane

# front wall (blackboard wall), z = Z0
P([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], CREAM)
P([28, 9.0, 0.1], [2.5, 3.0 + 4.5, Z0 + 0.05], TAN)                  # warm panel around the board
P([X1 - X0 - 1.64, 0.35, 0.2], [(X0 + 1.6 + X1) / 2 - 0.02, 10.65, Z0 + 0.1 + 0.1], WHITE)   # picture rail above the board
P([X1 - X0 - 0.04, 0.6, 0.18], [0, 0.3, Z0 + 0.09], "#B8AE9C")       # skirting

# back wall, z = Z1
P([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], WALL)
P([X1 - X0 - 0.04, 0.6, 0.18], [0, 0.3, Z1 - 0.09], "#B8AE9C")

# left wall with windows, x = X0. Sill at y 3.4, glass to y 11.4, bays between pillars
SILL, WTOP = 3.4, 11.4
bays = [(-17.5, -9.5), (-8.0, 0.0), (1.5, 9.5)]     # z ranges of window bays
P([T, SILL, Z1 - Z0], [X0 - T / 2, SILL / 2, (Z0 + Z1) / 2], CREAM)                 # below sill
P([T, H - WTOP, Z1 - Z0], [X0 - T / 2, (WTOP + H) / 2, (Z0 + Z1) / 2], CREAM)       # above windows
edges = [Z0] + [v for b in bays for v in b] + [Z1]
for a, b in zip(edges[0::2], edges[1::2]):                                         # solid parts between bays
    P([T, WTOP - SILL, b - a], [X0 - T / 2, (SILL + WTOP) / 2, (a + b) / 2], CREAM)
for a, b in bays:
    zc, w = (a + b) / 2, b - a
    P([0.5, 0.3, w], [X0 + 0.25, SILL + 0.15, zc], WHITE)                            # sill board
    P([0.3, 0.25, w - 0.1], [X0 + 0.15, WTOP - 0.125, zc], DARK_FRAME)               # head
    P([0.3, WTOP - SILL - 0.55, 0.25], [X0 + 0.15, (SILL + WTOP) / 2 + 0.025, a + 0.125], DARK_FRAME)
    P([0.3, WTOP - SILL - 0.55, 0.25], [X0 + 0.15, (SILL + WTOP) / 2 + 0.025, b - 0.125], DARK_FRAME)
    P([0.36, WTOP - SILL - 0.55, 0.22], [X0 + 0.2, (SILL + WTOP) / 2 + 0.025, zc], DARK_FRAME)   # meeting stile
    P([0.3, 0.2, w - 0.6], [X0 + 0.2, 7.6, zc], DARK_FRAME)                       # transom bar
    P([0.08, WTOP - SILL - 0.2, w - 0.3], [X0 + 0.12, (SILL + WTOP) / 2 + 0.05, zc], "#DDEBF2", alpha=0.25)  # glass
    # bright outdoors behind the glass (over-exposed like the photo)
    # bunched white curtains at both ends of the bay
    for side, z0 in ((-1, a + 0.9), (1, b - 0.9)):
        for k in range(4):
            zz = z0 - side * k * 0.42
            P([0.62, WTOP - SILL + 0.2 - k * 0.07, 0.62], [X0 + 0.75 + (k % 2) * 0.12, (SILL + WTOP) / 2 + 0.6 + k * 0.1, zz],
              "#F3EFE6", shape="cylinder")
    P([0.12, 0.12, w], [X0 + 0.75, WTOP + 0.95, zc], "#C9C6BF")                      # curtain rail
    P([0.9, 0.15, w + 0.4], [X0 + 0.45, WTOP + 1.11, zc], CREAM)                     # rail cover

P([0.2, H + 2, Z1 - Z0 + 6], [X0 - 3.0, H / 2, (Z0 + Z1) / 2], glow="#FFD9A8")   # warm late-afternoon outdoors behind all windows

# right wall with two sliding doors, x = X1
DOORS = [(-15.0, -10.6), (9.6, 14.0)]
DH = 8.0
P([T, H - DH, Z1 - Z0], [X1 + T / 2, (DH + H) / 2, (Z0 + Z1) / 2], WALL)
dedges = [Z0] + [v for d in DOORS for v in d] + [Z1]
for a, b in zip(dedges[0::2], dedges[1::2]):
    P([T, DH, b - a], [X1 + T / 2, DH / 2, (a + b) / 2], WALL)
for a, b in DOORS:
    zc, w = (a + b) / 2, b - a
    P([0.3, 0.3, w + 0.6], [X1 - 0.15, DH + 0.15, zc], DARK_FRAME)                  # head
    for zz in (a - 0.15, b + 0.15):
        P([0.3, DH, 0.3], [X1 - 0.15, DH / 2, zz], DARK_FRAME)                     # jambs
    P([0.3, DH - 0.3, w / 2 + 0.2], [X1 + 0.19, (DH - 0.3) / 2, a + w / 4], "#B78A5A")   # door leaf (closed)
    P([0.3, DH - 0.3, w / 2 + 0.2], [X1 + 0.5, (DH - 0.3) / 2, b - w / 4], "#B78A5A")   # second leaf, other track
    P([0.12, 2.0, 1.4], [X1 - 0.06, 5.6, a + w / 4], "#DDEBF2", alpha=0.35)        # door windows
    P([0.1, 1.2, 0.22], [X1 - 0.05, 3.6, a + w / 2 - 0.3], "#6C6C6C")               # handle
P([0.2, 0.55, Z1 - Z0 - 0.04], [X1 - 0.1, 0.275, (Z0 + Z1) / 2], "#B8AE9C")        # skirting (doors stand behind it)
# corridor beyond the doors (seen through the glass)
P([0.3, DH, Z1 - Z0], [X1 + 6, DH / 2, (Z0 + Z1) / 2], "#E2DDD2")
P([6.0, 0.4, Z1 - Z0], [X1 + 3.0, -0.2, (Z0 + Z1) / 2], "#9FA3A0", floor=True, noShadow=True)   # corridor floor

# pillars in the corners (window side), like the photo
for z in (Z0 + 0.9, Z1 - 0.9):
    P([1.6, H - 0.02, 1.8], [X0 + 0.8, (H - 0.02) / 2, z], CREAM)

# ------------------------------------------------------------------ ceiling lights (long fluorescent fittings, along x)
for lz in (-14, -5, 4, 13):
    for lx in (-9, 9):
        P([9.0, 0.4, 1.4], [lx, H - 0.2, lz], "#E8E6E1")                         # housing
        P([8.6, 0.06, 1.0], [lx, H - 0.45, lz], "#CFCBC2")                          # diffuser (lights off)
# air vents
for vx, vz in ((-16.5, 11.5), (16.5, -8.5)):
    P([2.4, 0.08, 2.4], [vx, H - 0.04, vz], "#D2CFC8")
    for k in range(-2, 3):
        P([2.0, 0.06, 0.1], [vx, H - 0.13, vz + k * 0.4], "#A9A59D")

# ------------------------------------------------------------------ blackboard
BX, BY0, BY1, BW = 3.0, 3.4, 10.0, 22.0
by = (BY0 + BY1) / 2
P([BW + 0.6, BY1 - BY0 + 0.6, 0.3], [BX, by, Z0 + 0.1 + 0.15], ALU)               # aluminium frame (on the panel)
P([BW, BY1 - BY0, 0.3], [BX, by, Z0 + 0.1 + 0.3 + 0.15 - 0.2], BOARD)               # board face 0.1 proud of the frame
P([BW + 0.8, 0.18, 1.0], [BX, BY0 - 0.15, Z0 + 0.5 + 0.1], ALU)                    # chalk tray
P([BW + 0.8, 0.5, 0.12], [BX, BY0 - 0.15 + 0.16, Z0 + 1.0 + 0.1 + 0.06], ALU)        # tray lip
for ex in (-3.5, -2.6):
    P([0.75, 0.3, 0.42], [BX + ex, BY0 + 0.1, Z0 + 0.55], "#3D6FB8")               # erasers
    P([0.83, 0.1, 0.5], [BX + ex, BY0 - 0.0, Z0 + 0.55], "#E9E3D2")
for k, c in enumerate(("#FFFFFF", "#F6E05E", "#F28B82", "#FFFFFF")):
    P([0.5, 0.12, 0.12], [BX + 1 + k * 0.7, BY0 + 0.0, Z0 + 0.5], c, noShadow=True)  # chalk sticks
board_face = Z0 + 0.1 + 0.3 + 0.15 - 0.2 + 0.15
P([1.4, 2.0, 0.04], [BX - BW / 2 + 1.4, BY1 - 1.3, board_face + 0.05], WHITE)     # taped notice
P([0.5, 0.2, 0.04], [BX - BW / 2 + 1.4, BY1 - 0.35, board_face + 0.1], "#E6D9A8")  # tape (in front of the notice)
for k in range(9):                                                                 # vertical chalk writing (date/duty)
    P([0.42, 0.28, 0.03], [BX + BW / 2 - 0.8, BY1 - 0.7 - k * 0.6, board_face + 0.05], "#E5E8E4", noShadow=True)
P([0.03, BY1 - BY0 - 0.4, 0.03], [BX + BW / 2 - 1.5, by, board_face + 0.05], "#C9CEC9", noShadow=True)  # chalk divider line

# clock above the board's left end
CX, CY = BX - BW / 2 + 4.2, 11.9
P([2.0, 0.25, 2.0], [CX, CY, Z0 + 0.1 + 0.125], "#3A3A3A", shape="cylinder", rotX=PI / 2)       # rim
P([1.76, 0.1, 1.76], [CX, CY, Z0 + 0.1 + 0.25 + 0.05], WHITE, shape="cylinder", rotX=PI / 2)  # face
for k in range(12):
    a = k * PI / 6
    P([0.06, 0.18 if k % 3 else 0.28, 0.03], [CX + 0.72 * math.sin(a), CY + 0.72 * math.cos(a), Z0 + 0.1 + 0.35 + 0.05], "#222222",
      rotZ=-a, noShadow=True)
P([0.08, 0.5, 0.03], [CX + 0.1, CY + 0.18, Z0 + 0.1 + 0.35 + 0.1], "#111111", rotZ=-PI / 3, noShadow=True)   # hour hand
P([0.06, 0.58, 0.03], [CX + 0.01, CY - 0.28, Z0 + 0.1 + 0.35 + 0.15], "#111111", rotZ=PI * 0.98, noShadow=True)  # minute hand

# poster left of the board, sign + speaker right
P([2.2, 1.6, 0.05], [BX - BW / 2 - 2.6, 9.0, Z0 + 0.1 + 0.025], WHITE)
P([1.6, 0.25, 0.03], [BX - BW / 2 - 2.6, 9.3, Z0 + 0.1 + 0.05 + 0.03], "#7C8FA8")
P([1.4, 0.2, 0.03], [BX - BW / 2 - 2.6, 8.8, Z0 + 0.1 + 0.05 + 0.03], "#9AA6B4")
P([1.6, 2.0, 0.05], [X1 - 1.6, 5.6, Z0 + 0.1 + 0.025], "#F2D44A")                 # yellow notice
P([1.0, 0.18, 0.03], [X1 - 1.6, 6.1, Z0 + 0.1 + 0.05 + 0.03], "#8A7420")
P([1.8, 1.4, 0.8], [X1 - 1.8, 11.6, Z0 + 0.1 + 0.4], "#EDEAE2")                   # speaker box
P([1.3, 0.9, 0.03], [X1 - 1.8, 11.6, Z0 + 0.1 + 0.8 + 0.03], "#B9B5AC")

# ------------------------------------------------------------------ teacher area
# lectern (centre front)
P([3.6, 3.4, 2.6], [BX, 1.7, Z0 + 5.0], OAK)
P([3.9, 0.2, 2.9], [BX, 3.5, Z0 + 5.0], "#C08A48")                                  # top lip
P([3.0, 2.4, 0.05], [BX, 1.7, Z0 + 5.0 + 1.3 + 0.025], "#C8934F")                   # front inset panel
# teacher desk (left of lectern) with drawers
TDX, TDZ = BX - 8.5, Z0 + 5.5
P([7.0, 0.3, 3.2], [TDX, 2.85, TDZ], "#B9874D")
P([2.4, 2.7, 3.0], [TDX + 2.2, 1.35, TDZ], OAK)                                      # drawer pedestal
for k in range(3):
    P([2.1, 0.75, 0.05], [TDX + 2.2, 0.55 + k * 0.85, TDZ + 1.5 + 0.025], "#C9984F")
    P([0.6, 0.1, 0.1], [TDX + 2.2, 0.75 + k * 0.85, TDZ + 1.55 + 0.05], "#6B6B6B")
for sx in (-1,):
    for sz in (-1, 1):
        P([0.25, 2.7, 0.25], [TDX + sx * 3.25, 1.35, TDZ + sz * 1.35], METAL)
P([6.3, 1.7, 0.1], [TDX - 0.6, 1.75, TDZ - 1.2], "#B08048")                          # modesty panel
# items on the teacher desk
P([1.6, 0.35, 1.2], [TDX - 1.5, 3.175, TDZ - 0.2], "#2E6FA8")                       # binders
P([1.4, 0.3, 1.0], [TDX - 1.5, 3.5, TDZ - 0.2], "#D94B3A")
P([0.5, 0.7, 0.5], [TDX + 0.4, 3.35, TDZ - 0.6], "#3F6E45", shape="cylinder")      # pen cup

# small side table + green box + trash bin
P([2.6, 0.2, 2.0], [X1 - 2.0, 2.7, Z0 + 2.2], "#B9874D")
for sx in (-1, 1):
    for sz in (-1, 1):
        P([0.18, 2.6, 0.18], [X1 - 2.0 + sx * 1.1, 1.3, Z0 + 2.2 + sz * 0.8], METAL)
P([1.5, 1.0, 1.3], [X1 - 2.0, 3.3, Z0 + 2.2], "#3E9B58")
P([1.6, 0.12, 1.4], [X1 - 2.0, 3.86, Z0 + 2.2], "#2F7A44")                           # lid
P([1.6, 2.4, 1.6], [X0 + 3.0, 1.2, Z0 + 5.0], "#8C8C88", shape="cylinder")         # bin
P([1.45, 0.08, 1.45], [X0 + 3.0, 2.44, Z0 + 5.0], "#2B2B2B", shape="cylinder")      # bin opening

# ------------------------------------------------------------------ white bookcase (left wall, back), like the photo
BKX, BKZ = X0 + 2.2, Z1 - 7.0
P([2.6, 6.4, 0.2], [BKX, 3.2, BKZ - 2.4], WHITE)                                    # sides
P([2.6, 6.4, 0.2], [BKX, 3.2, BKZ + 2.4], WHITE)
P([0.2, 6.4, 4.6], [BKX - 1.2, 3.2, BKZ], "#E9E6DF")                                # back
for k, y in enumerate((0.15, 2.2, 4.25, 6.3)):
    P([2.35, 0.2, 4.6], [BKX + 0.075, y + 0.1 - (0.1 if k == 0 else 0), BKZ], WHITE)
cols = ["#C0392B", "#2E86C1", "#F1C40F", "#27AE60", "#8E44AD", "#E67E22", "#16A085"]
for shelf, y in enumerate((0.35, 2.4, 4.45)):
    z = BKZ - 2.1
    k = 0
    while z < BKZ + 1.6:
        w = 0.28 + ((k * 37 + shelf * 11) % 5) * 0.05
        hgt = 1.2 + ((k * 13 + shelf) % 4) * 0.12
        P([1.5, hgt, w], [BKX + 0.1, y + hgt / 2 + 0.02, z + w / 2], cols[(k + shelf * 3) % len(cols)])
        z += w + 0.04
        k += 1

# ------------------------------------------------------------------ back wall: cubby lockers + notice board
LK_Z = Z1 - 1.2
for r in range(2):
    for c in range(12):
        x = -13.2 + c * 2.4
        y0 = 0.6 + r * 2.4
        P([2.4, 0.15, 2.1], [x, y0 + 0.075, LK_Z + 0.05], WHITE)                     # shelf (front set back)
P([29.0, 0.15, 2.35], [0, 0.6 + 2 * 2.4 + 0.075 + 0.075, LK_Z - 0.075], WHITE)       # top, overhangs
for c in range(13):
    P([0.15, 4.95, 2.2], [-14.4 + c * 2.4, 0.6 + 4.95 / 2 - 0.075, LK_Z], WHITE)           # dividers
P([28.8, 4.7, 0.1], [0, 0.6 + 4.7 / 2, Z1 - 0.05 - 0.02], "#DEDAD1")           # back panel (just off the wall)
P([28.6, 0.6, 2.0], [0, 0.3, LK_Z + 0.1], "#CFCAC0")                                    # plinth
for c in range(12):                                                                # bags / gym kits in some cubbies
    if c % 3 == 1:
        continue
    for r in range(2):
        if (c + r) % 2:
            x = -13.2 + c * 2.4
            P([1.6, 1.4, 1.2], [x, 0.6 + r * 2.4 + 0.15 + 0.7, LK_Z + 0.1], cols[(c * 2 + r) % len(cols)])
P([20, 4.2, 0.3], [-2.0, 8.6, Z1 - 0.15], "#A9774A")                               # cork board frame
P([19.4, 3.6, 0.1], [-2.0, 8.6, Z1 - 0.3 - 0.05], "#C9A27A")                        # cork
for k in range(8):                                                                 # pinned papers
    x = -10.5 + k * 2.45
    P([1.6, 2.1 - (k % 3) * 0.2, 0.03], [x, 8.6 + ((k * 7) % 3 - 1) * 0.3, Z1 - 0.4 - 0.05], WHITE if k % 2 else "#F6EBC8")

# right wall: notice board between the doors + yellow card
P([12, 3.2, 0.3], [X1 - 0.15, 7.6, -1.0], "#A9774A", rotY=PI / 2)
P([11.4, 2.6, 0.1], [X1 - 0.3 - 0.05, 7.6, -1.0], "#C9A27A", rotY=PI / 2)
for k in range(5):
    P([1.7, 1.9, 0.03], [X1 - 0.4 - 0.05, 7.6, -5.0 + k * 2.0], WHITE if k % 2 == 0 else "#DDEFF7", rotY=PI / 2)

# ------------------------------------------------------------------ student desks and chairs (6 columns x 5 rows)
DW, DD, DH_ = 3.4, 2.5, 2.7    # desk top size and height (top surface)
COLS = [-13.0, -7.6, -2.2, 3.2, 8.6, 14.0]
ROWS = [-9.0, -3.8, 1.4, 6.6, 11.8]


def desk(x, z, i):
    """A school desk centred at (x, z): orange top with dark edge band, open book tray, steel frame."""
    top = DH_
    P([DW, 0.16, DD], [x, top - 0.08, z], DESK_TOP)                                  # top
    P([DW + 0.04, 0.1, DD + 0.04], [x, top - 0.21, z], DESK_EDGE)                   # edge band (under top)
    # book tray: bottom, back, sides (open toward the student, +z)
    P([DW - 0.5, 0.06, DD - 0.3], [x, top - 0.95, z], TRAY)
    P([DW - 0.5, 0.65, 0.06], [x, top - 0.6, z - DD / 2 + 0.18], TRAY)
    for sx in (-1, 1):
        P([0.06, 0.58, DD - 0.36], [x + sx * (DW / 2 - 0.28), top - 0.63, z + 0.03], TRAY)
    # frame: four legs, side rails, foot bars
    for sx in (-1, 1):
        for sz in (-1, 1):
            P([0.16, top - 0.26, 0.16], [x + sx * (DW / 2 - 0.1), (top - 0.26) / 2, z + sz * (DD / 2 - 0.12)], METAL)
        P([0.12, 0.12, DD - 0.4], [x + sx * (DW / 2 - 0.1), 0.45, z], METAL)          # low side rail
        P([0.1, 0.1, DD - 0.4], [x + sx * (DW / 2 - 0.1), top - 0.4, z], METAL)       # high side rail
    # a hook with a bag on some desks
    if i % 4 == 1:
        P([0.6, 1.0, 0.8], [x + DW / 2 + 0.35, top - 1.1, z], cols[i % len(cols)])


def chair(x, z, rot, i):
    """A school chair: wooden seat + back on a steel frame; faces -z (toward the board) when rot = 0.
    Built as children of the seat so the whole chair can be turned."""
    sid = f"chair{i}"
    SH = 1.55
    P([2.1, 0.14, 1.9], [x, SH, z], SEAT, id=sid, rotY=rot)                          # seat
    ch = lambda size, pos, color: P(size, pos, color, parent=sid, noCollide=True)
    ch([0.12, SH - 0.07, 0.12], [-0.9, -(SH - 0.07) / 2 - 0.07 - 0.005, -0.8], METAL)  # legs (local)
    ch([0.12, SH - 0.07, 0.12], [0.9, -(SH - 0.07) / 2 - 0.07 - 0.005, -0.8], METAL)
    ch([0.12, SH - 0.07 + 2.0, 0.12], [-0.9, -(SH - 0.07) / 2 - 0.07 - 0.005 + 1.0, 0.85], METAL)   # rear legs go up as back posts
    ch([0.12, SH - 0.07 + 2.0, 0.12], [0.9, -(SH - 0.07) / 2 - 0.07 - 0.005 + 1.0, 0.85], METAL)
    ch([1.9, 0.75, 0.1], [0, 1.45, 0.98], SEAT)                                     # backrest (behind posts)
    ch([0.1, 0.1, 1.5], [-0.9, -1.1, 0.02], METAL)                                  # side foot rails
    ch([0.1, 0.1, 1.5], [0.9, -1.1, 0.02], METAL)
    ch([1.7, 0.07, 0.07], [0, -0.5, -0.8], METAL)                                     # front stretcher


i = 0
for zi, z in enumerate(ROWS):
    for xi, x in enumerate(COLS):
        if (zi, xi) in ((4, 5),):           # one empty spot at the back
            i += 1
            continue
        desk(x, z, i)
        # chairs: most tucked in, some pulled out / turned like in the photo
        pull = 1.9 + ((i * 7) % 4) * 0.25
        rot = ((i * 37) % 9 - 4) * 0.06
        if i % 5 == 3:
            rot += 0.35
            pull = 1.9                      # turned chairs stay clear of the desk behind
        chair(x + ((i * 5) % 3 - 1) * 0.15, z + pull, rot, i)
        i += 1

# ------------------------------------------------------------------ z-fighting check

def rot_y(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]]


def rot_x(v, a):
    c, s = math.cos(a), math.sin(a)
    return [v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]]


def rot_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


def world(p, v):
    """Local vector of prop p -> world vector (rotation only), following Babylon's X, Y, Z order and parent."""
    v = rot_x(v, p.get("rotX", 0)) if p.get("rotX") else v
    v = rot_y(v, p.get("rotY", 0)) if p.get("rotY") else v
    v = rot_z(v, p.get("rotZ", 0)) if p.get("rotZ") else v
    return v


BYID = {p["id"]: p for p in PROPS if "id" in p}


def frame(p):
    """World centre and 3 world axes of prop p."""
    axes = [world(p, a) for a in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
    c = p["pos"]
    if "parent" in p:
        q = BYID[p["parent"]]
        axes = [world(q, a) for a in axes]
        c = [q["pos"][k] + world(q, c)[k] for k in range(3)]
    return c, axes


def faces(p):
    sh = p.get("shape", "box")
    if sh == "sphere":
        return []
    c, ax = frame(p)
    s = p["size"]
    out = []
    for k in range(3):
        if sh == "cylinder" and k != 1:
            continue                      # curved side: never flat-coplanar
        u, w = [j for j in range(3) if j != k]
        for sg in (-1, 1):
            n = [sg * ax[k][j] for j in range(3)]
            fc = [c[j] + n[j] * s[k] / 2 for j in range(3)]
            out.append((n, fc, ax[u], s[u] / 2, ax[w], s[w] / 2))
    return out


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def quad2d(f, e1, e2, origin, inset):
    n, c, a1, h1, a2, h2 = f
    h1, h2 = max(h1 - inset, 0), max(h2 - inset, 0)
    pts = []
    for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = [c[j] + s1 * h1 * a1[j] + s2 * h2 * a2[j] - origin[j] for j in range(3)]
        pts.append((dot(q, e1), dot(q, e2)))
    return pts


def sat(A, B):
    for poly in (A, B):
        for i in range(4):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % 4]
            nx, ny = y2 - y1, x1 - x2
            if abs(nx) + abs(ny) < 1e-9:
                continue
            pa = [nx * x + ny * y for x, y in A]
            pb = [nx * x + ny * y for x, y in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return False
    return True


def visible(p):
    return p.get("alpha") is None or True


SOLIDS = [p for p in PROPS if p.get("alpha") is None and p.get("shape", "box") in ("box", "cylinder")]


def inside(p, q, tol=0.0):
    c, ax = frame(p)
    d = [q[j] - c[j] for j in range(3)]
    loc = [dot(d, a) for a in ax]
    s = p["size"]
    if p.get("shape") == "cylinder":
        return abs(loc[1]) < s[1] / 2 - tol and (loc[0] / (s[0] / 2)) ** 2 + (loc[2] / (s[2] / 2)) ** 2 < 1
    return all(abs(loc[k]) < s[k] / 2 - tol for k in range(3))


def hidden(ia, ib, fa, fb):
    """True when every sample point of the overlap of faces fa and fb has something solid right in front of it."""
    n, c, a1, h1, a2, h2 = fa
    Bq = quad2d(fb, a1, a2, c, 0.0)
    pts = 0
    for u in range(9):
        for v in range(9):
            s1, s2 = (u / 8 * 2 - 1) * (h1 - 0.004), (v / 8 * 2 - 1) * (h2 - 0.004)
            if not sat([(s1 - 1e-4, s2 - 1e-4), (s1 + 1e-4, s2 - 1e-4), (s1 + 1e-4, s2 + 1e-4), (s1 - 1e-4, s2 + 1e-4)], Bq):
                continue
            pts += 1
            q = [c[j] + s1 * a1[j] + s2 * a2[j] + n[j] * 0.02 for j in range(3)]
            if not any(inside(p, q, -0.002) for p in SOLIDS if p is not PROPS[ia] and p is not PROPS[ib]):
                return False
    return True


def zfight_check():
    F = []
    for i, p in enumerate(PROPS):
        for f in faces(p):
            F.append((i, f))
    bad = []
    # bucket by rounded normal for speed
    from collections import defaultdict
    buckets = defaultdict(list)
    for i, f in F:
        key = tuple(round(v, 2) for v in f[0])
        buckets[key].append((i, f))
    for key, L in buckets.items():
        for a in range(len(L)):
            ia, fa = L[a]
            na, ca = fa[0], fa[1]
            for b in range(a + 1, len(L)):
                ib, fb = L[b]
                if ia == ib:
                    continue
                if dot(na, fb[0]) < 0.999:
                    continue
                d = dot([fb[1][j] - ca[j] for j in range(3)], na)
                if abs(d) >= MIN_GAP:
                    continue
                e1 = fa[2]
                e2 = fa[4]
                A = quad2d(fa, e1, e2, ca, 0.005)
                B = quad2d(fb, e1, e2, ca, 0.005)
                if sat(A, B) and not hidden(ia, ib, fa, fb):
                    bad.append((ia, ib, round(d, 4), [round(v, 2) for v in ca] + [tuple(round(v, 2) for v in na)]))
    return bad


bad = zfight_check()
for ia, ib, d, where in bad:
    print(f"[z-fight] prop {ia} {PROPS[ia]['size']}@{PROPS[ia]['pos']} vs prop {ib} {PROPS[ib]['size']}@{PROPS[ib]['pos']} gap {d} near {where}")
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

# ------------------------------------------------------------------ inspection camera: one fixed angle per second
VIEWS = [
    ("back, like the photo", [-14, 7.5, 16], [4, 4.5, -20], 60),
    ("back centre", [0, 7, 14.3], [2, 4.5, -20], 62),
    ("front, looking back", [4, 7, -15], [-2, 3.5, 18], 62),
    ("window side", [16, 6, 0], [-19, 5, 0], 62),
    ("door side", [-14, 6, 2], [19, 4.5, 2], 62),
    ("top down", [0, 12.4, 0.5], [0, 0, 0], 80),
    ("blackboard close", [3, 6, -11], [3, 6.5, -20], 55),
    ("clock + rail close", [-1, 10.5, -15], [-4.8, 11.5, -20], 45),
    ("desk + chair close", [-5, 4.5, -0.5], [-7.6, 2.2, 2.6], 50),
    ("chairs from the aisle", [-4.9, 4.4, 12.2], [-2.2, 1.6, 8.4], 55),
    ("curtains + window", [-12, 6, -2], [-19, 7, -9], 55),
    ("lockers + cork board", [-2, 5.5, 4], [-2, 5, 18], 62),
    ("teacher desk + lectern", [-1, 5.5, -9], [-1, 2.5, -15], 58),
    ("ceiling lights, looking up", [0, 2.5, 6], [0, 13, -6], 66),
    ("doors close", [12, 5, -3], [19, 4.5, -12.8], 55),
    ("bookcase close", [-12, 4, 6], [-16.8, 3.2, 11], 55),
    ("floor under desks", [6, 0.6, 9], [-6, 0.8, -4], 66),
    ("side table + bin", [10, 4.5, -10], [17, 2.5, -17.8], 55),
]

script = {
    "fps": 30,
    "duration": len(VIEWS),
    "title": "",
    "captions": False,
    "transitions": False,
    "autoFrame": False,
    "lighting": "skit",
    "characters": {
        "kid": {"position": [-2.0, 0, -12.5], "rotationY": 0.3,
                "colors": {"head": "#F2D3B3", "arms": "#F2D3B3", "torso": "#FFFFFF", "legs": "#2D4F9E"}},
    },
    # dim room, lights off: warm low sun comes in through the windows (-x) and crosses the room toward +x
    "lightingOverrides": {
        "ambient": 0.6, "ambientSky": "#B9A58C", "ambientGround": "#6E5A46",
        "key": 2.2, "keyColor": "#FFB066", "keyDir": [1, -0.32, 0.3],
        "fill": 0.12, "fillColor": "#8C96B8", "fillDir": [-0.7, -0.3, -0.6],
        "rim": 0.12, "rimColor": "#FFC890", "rimDir": [1, -0.3, 0.4],
        "shadowDarkness": 0.15, "exposure": 1.1, "vignette": 1.8, "bloom": {"threshold": 0.7, "weight": 0.35, "kernel": 64}, "glow": 0.5,
        "grade": {"globalSaturation": -5, "shadowsHue": 25, "shadowsDensity": 12, "highlightsHue": 35, "highlightsDensity": 15},
    },
    "lights": [   # warm bounce just inside the windows so the window side glows
        {"pos": [-15, 5, -12], "color": "#FFB873", "intensity": 0.5, "range": 16},
        {"pos": [-15, 5, 2], "color": "#FFB873", "intensity": 0.5, "range": 16},
    ],
    "shots": [{"start": k, "type": "medium", "focus": "kid", "pos": v[1], "target": v[2], "fov": v[3], "move": "static"}
              for k, v in enumerate(VIEWS)],
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)
print("views:", ", ".join(f"{k}s {v[0]}" for k, v in enumerate(VIEWS)))
if bad:
    sys.exit(1)
