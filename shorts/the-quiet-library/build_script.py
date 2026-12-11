"""Generates script.json for "The Quiet Library". Run: python3 shorts/the-quiet-library/build_script.py

The set is one huge round library: a well 88 studs across, ringed by walkway floors that go on forever
up and down (fog hides the ends). Every floor is a ring of 36 bays on the outer wall: house fronts with
doors, shops with awnings and signs, and tall bookcases. Above every bay runs a band of bookshelves.
Floor 0 ("floor 4,012") is hand-laid; the others are generated with less detail the farther they are.

Angles: a point at angle phi (radians) and radius R is (R sin phi, y, R cos phi). A bay's local frame has
+x to the viewer's right (seen from the well) and +z toward the centre of the well; props get rotY = phi + pi.
Character yaw that faces the well is phi + pi too.
"""
import json
import re
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES

PI = math.pi
D = PI / 180
rng = random.Random(4012)

# ---------------------------------------------------------------- dimensions (studs; a character is 5 tall)
N = 36                    # bays per floor (10 degrees each)
FH = 22                   # floor-to-floor height
R_IN, R_WALL = 44.0, 60.0  # walkway inner edge (railing) and the face of the outer wall
R_RAIL = 44.6
FLOORS = range(-6, 9)     # floor index k: y = k * FH; floor 0 is "4,012". Fog swallows both ends

# ---------------------------------------------------------------- palette
WOOD_D, WOOD, WOOD_L = "#3E2618", "#6E4429", "#9C6A40"
GOLD, BRASS = "#C9A04A", "#B08A3E"
CARPET, CARPET_EDGE = "#7A1E28", "#C9A04A"
WALL = "#4A2E1F"
CREAM, TRIM = "#EFE3C8", "#F2EBDD"
WARM_GLOW, WINDOW_GLOW = "#FFB45A", "#D9944E"
NEON = ["#FF3FA0", "#3FE8FF", "#B45CFF", "#FFB43F"]     # neon tubes: pink, cyan, violet, amber
BOOKS = ["#8E2B2B", "#2B4F8E", "#2E6B3A", "#C9A04A", "#6B3A7A", "#B8642B", "#1F5B5B", "#D9CBA6", "#5A2E1E"]
HOUSE_BODIES = ["#D9C3A0", "#B9CFD8", "#E2B9B0", "#C8D6B0", "#E6D5A8", "#C9B6D6", "#D7A98A", "#BFC7CC"]
DOORS = ["#2F5D8C", "#7A2E2E", "#2E5E3A", "#6B4226", "#4B3B6B", "#8C5A1E"]
ROOFS = ["#7A2E2E", "#3B4F6B", "#4C5B2E", "#5A3A2A", "#6A4C93"]

props, lights = [], []


OFF = [0.0, 0.0, 0.0]      # set while building floor 1, which stands apart from the main library


def P(size, pos, color, **kw):
    pos = [pos[0] + OFF[0], pos[1] + OFF[1], pos[2] + OFF[2]] if "parent" not in kw else pos
    props.append({"size": [round(v, 3) for v in size], "pos": [round(v, 3) for v in pos], "color": color, **kw})


def ring(phi, R, y=0.0):
    return [R * math.sin(phi), y, R * math.cos(phi)]


def yaw_center(phi):          # yaw (and prop rotY) that faces the centre of the well from angle phi
    return phi + PI


def yaw_to(a, b):             # yaw for something at a to face b (xz)
    return math.atan2(b[0] - a[0], b[2] - a[2])


def chord(R, deg=360 / N):
    return 2 * R * math.sin(deg * D / 2)


class Fr:
    """A local frame on the ring: origin at radius R, angle phi, height y; +z toward the well, +x viewer's right."""

    def __init__(self, phi, R, y):
        self.phi, self.R, self.y = phi, R, y
        self.c, self.s = math.cos(phi), math.sin(phi)

    def w(self, lx, ly, lz):
        return [self.R * self.s - lx * self.c - lz * self.s, self.y + ly, self.R * self.c + lx * self.s - lz * self.c]

    def P(self, size, lpos, color, rot=0.0, **kw):
        P(size, self.w(*lpos), color, rotY=round(self.phi + PI + rot, 4), **kw)


# ---------------------------------------------------------------- 5x7 pixel font (glowing sign letters)
FONT = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "!": ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "],
    " ": ["     "] * 7,
}


def glyph(fr, ch, cx, cy, lz, px, glow, **kw):
    """One letter in frame fr, centred at local (cx, cy); rows of lit pixels merged into bars."""
    rows = FONT[ch]
    for r, row in enumerate(rows):
        c = 0
        while c < 5:
            if row[c] != "#":
                c += 1
                continue
            e = c
            while e < 5 and row[e] == "#":
                e += 1
            n = e - c
            x = cx + (c + n / 2 - 2.5) * px
            y = cy + (3 - r) * px
            fr.P([n * px * 0.98, px * 0.9, 0.2], [x, y, lz], "#000", glow=glow, **kw)
            c = e


def wall_text(text, phi_c, y, px, R, glow, plaque=WOOD_D, lz=0.0, **kw):
    """Curved sign: each letter sits at its own angle around the ring. Reads left to right from the well."""
    adv = 6 * px
    width = len(text) * adv - px
    for k, ch in enumerate(text):
        s = -width / 2 + k * adv + 2.5 * px            # letter centre along the arc (viewer's left to right)
        phi = phi_c - s / R                            # local +x runs toward smaller angles
        fr = Fr(phi, R, y)
        if plaque:
            fr.P([adv + 0.05, 9 * px, 0.4], [0, 0, lz + 0.2], plaque, noShadow=True, **kw)
            fr.P([adv + 0.05, 0.25, 0.5], [0, 4.6 * px, lz + 0.25], GOLD, noShadow=True, **kw)
            fr.P([adv + 0.05, 0.25, 0.5], [0, -4.6 * px, lz + 0.25], GOLD, noShadow=True, **kw)
        glyph(fr, ch, 0, 0, lz + 0.5, px, glow, **kw)


def text_sign(fr, text, cx, cy, lz, w, h, glow=None, color=None, font=None, **kw):
    """Real font text on a flat plane (engine "text" prop), facing the frame's +z."""
    t = {"str": text}
    if glow:
        t["glow"] = glow
    if color:
        t["color"] = color
    if font:
        t["font"] = font
    fr.P([w, h, 0.05], [cx, cy, lz], "#000", text=t, **kw)


def wall_sign(phi, y, text, glow, w, h, lz=2.0, board=True, **kw):
    """A neon word on a wooden board hung on the outer wall."""
    fr = Fr(phi, R_WALL, y)
    if board:
        fr.P([w + 1.4, h + 1.2, 0.3], [0, 0, lz - 0.2], WOOD_D, noShadow=True)
        for sy in (1, -1):
            fr.P([w + 1.4, 0.25, 0.4], [0, sy * (h / 2 + 0.55), lz - 0.15], GOLD, noShadow=True)
    text_sign(fr, text, 0, 0, lz, w, h, glow=glow, **kw)


def flat_text(fr, text, cx, cy, lz, px, glow, **kw):
    adv = 6 * px
    width = len(text) * adv - px
    for k, ch in enumerate(text):
        glyph(fr, ch, cx - width / 2 + k * adv + 2.5 * px, cy, lz, px, glow, **kw)


# ---------------------------------------------------------------- bay fronts (local frame on the wall face, front toward +z)
def books_row(fr, x0, x1, y0, lz, hmin, hmax, detail, **kw):
    """Books standing on a shelf from x0 to x1 (bottom at y0)."""
    if detail < 2:                       # far floors: a few wide colour blocks
        x = x0
        while x < x1 - 0.3:
            w = min(x1 - x, rng.uniform(1.4, 2.6))
            fr.P([w - 0.08, hmax * 0.9, 1.1], [x + w / 2, y0 + hmax * 0.45, lz], rng.choice(BOOKS), noShadow=True, **kw)
            x += w
        return
    x = x0
    while x < x1 - 0.35:
        w = min(x1 - x, rng.uniform(0.38, 0.8))
        h = rng.uniform(hmin, hmax)
        if rng.random() < 0.06 and x1 - x > 2.5:      # a leaning book
            fr.P([w, h, 1.3], [x + w / 2 + 0.3, y0 + h / 2 - 0.05, lz], rng.choice(BOOKS), rot=0.0, rotZ=0.0, noShadow=True, **kw)
        else:
            fr.P([w - 0.05, h, 1.3], [x + w / 2, y0 + h / 2, lz], rng.choice(BOOKS), noShadow=True, **kw)
        if rng.random() < 0.35:                         # gold band on the spine
            fr.P([w - 0.04, 0.12, 0.1], [x + w / 2, y0 + h * 0.8, lz + 0.66], GOLD, noShadow=True, **kw)
        x += w
        if rng.random() < 0.05:
            x += rng.uniform(0.4, 1.0)                  # a gap


def shelf_band(fr, w, detail, y0=15.4, y1=20.4, **kw):
    kw = dict(kw)
    neon = kw.pop("neon", NEON[1])
    """The band of bookshelves above a bay, up to the underside of the next floor."""
    h = y1 - y0
    fr.P([w, h, 0.6], [0, y0 + h / 2, 0.3], WOOD_D, noShadow=True, **kw)
    rows = [y0 + 0.15, y0 + h / 2 + 0.1]
    for ry in rows:
        fr.P([w, 0.3, 1.8], [0, ry - 0.15, 0.9], WOOD, noShadow=True, **kw)
    fr.P([w, 0.5, 2.0], [0, y1 - 0.25, 1.0], WOOD, noShadow=True, **kw)
    fr.P([w, 0.18, 0.18], [0, y1 - 0.6, 2.05], "#000", glow=neon, noShadow=True, **kw)
    if detail >= 1:
        for sx in (-1, 1):
            fr.P([0.5, h, 2.0], [sx * (w / 2 - 0.25), y0 + h / 2, 1.0], WOOD, noShadow=True, **kw)
    for ry in rows:
        books_row(fr, -w / 2 + 0.6, w / 2 - 0.6, ry, 0.95, 1.35, 2.0, detail, **kw)


def house(fr, body, door, roof, detail, w=10.2, **kw):
    """A house front: door, window, lamp, cornice and a little roof. Door 4 x 7.5 (a character is 5 tall)."""
    fr.P([w, 13, 1.0], [0, 6.5, 0.5], body, **kw)                           # wall of the house
    for sx in (-1, 1):
        fr.P([0.7, 13, 1.4], [sx * (w / 2 - 0.35), 6.5, 0.7], TRIM, **kw)   # corner pilasters
    fr.P([w + 0.4, 0.7, 1.8], [0, 13.0, 0.9], TRIM, **kw)                  # cornice
    fr.P([w + 0.6, 2.0, 2.6], [0, 14.4, 1.3], roof, shape="wedge", **kw)   # little roof
    fr.P([w + 0.6, 0.4, 0.4], [0, 15.4, 0.2], roof, **kw)                  # ridge
    fr.P([0.6, 0.5, 1.6], [0, 0.25, 0.8], "#8A7A66", **kw)                 # footing under the door step line
    # door
    fr.P([5.0, 8.4, 0.3], [-1.9, 4.2, 1.05], TRIM, **kw)
    fr.P([4.0, 7.5, 0.4], [-1.9, 3.75, 1.15], door, **kw)
    if detail >= 1:
        for py in (2.0, 5.2):
            fr.P([3.0, 2.2, 0.15], [-1.9, py, 1.38], door, **kw)           # door panels (raised)
        fr.P([0.45, 0.45, 0.45], [-0.6, 3.6, 1.45], GOLD, shape="sphere", **kw)
        fr.P([5.6, 0.9, 1.8], [-1.9, 9.0, 1.9], roof, shape="wedge", **kw)  # little door canopy
        fr.P([1.4, 0.6, 0.15], [-1.9, 8.1, 1.28], "#000", glow=WARM_GLOW, **kw)  # house number light
    # windows: one lit downstairs, one upstairs
    for (wx, wy, ws) in ((2.6, 5.6, 3.6), (2.6, 10.4, 2.8), (-1.9, 10.4, 2.8)):
        fr.P([ws + 0.6, ws + 0.6, 0.3], [wx, wy, 1.05], TRIM, **kw)
        fr.P([ws, ws, 0.3], [wx, wy, 1.1], "#000", glow=WINDOW_GLOW if rng.random() < 0.75 else "#C9783A", **kw)
        if detail >= 1:
            fr.P([0.22, ws, 0.45], [wx, wy, 1.25], TRIM, **kw)
            fr.P([ws, 0.22, 0.45], [wx, wy, 1.25], TRIM, **kw)
            fr.P([ws + 1.0, 0.35, 0.8], [wx, wy - ws / 2 - 0.45, 1.35], TRIM, **kw)
    if detail >= 2:
        fr.P([3.6, 0.8, 0.8], [2.6, 3.1, 1.6], WOOD, **kw)                  # flower box
        for fx, fc in ((1.4, "#E0505A"), (2.3, "#F2C94C"), (3.1, "#E07AC0"), (3.8, "#F2F2F2")):
            fr.P([0.6, 0.6, 0.6], [fx, 3.75, 1.6], fc, **kw)
        fr.P([0.5, 1.0, 0.5], [0.85, 6.9, 1.3], BRASS, **kw)                # wall lamp
        fr.P([0.7, 0.8, 0.7], [0.85, 6.4, 1.55], "#000", glow=WARM_GLOW, **kw)
        fr.P([1.2, 1.2, 1.2], [4.1, 0.6, 2.0], "#9A5B3A", shape="cylinder", **kw)   # potted plant
        fr.P([1.7, 1.7, 1.7], [4.1, 1.9, 2.0], "#3E7E3A", shape="sphere", **kw)
        fr.P([3.2, 0.06, 1.6], [-1.9, 0.03, 2.2], "#8C3B2E", noCollide=True, noShadow=True, **kw)  # doormat


SHOP_COLORS = {"BAKERY": ("#E8A0B0", "#F6D6DE"), "BARBER": ("#C0392B", "#F2F2F2"), "GROCER": ("#3E8E3A", "#EFE3C8"),
               "SCHOOL": ("#2F5D8C", "#F2C94C"), "CAFE": ("#8C5A1E", "#EFE3C8"), "BOOKS": ("#6B3A7A", "#EFE3C8"),
               "TEA": ("#1F5B5B", "#EFE3C8"), "TOYS": ("#E67E22", "#F2F2F2")}


def shop(fr, name, detail, w=10.2, **kw):
    """A shop front: name sign, striped awning, display window with goods, door."""
    c1, c2 = SHOP_COLORS[name]
    body = "#5E3B26" if name != "SCHOOL" else "#C9B79A"
    fr.P([w, 13, 1.0], [0, 6.5, 0.5], body, **kw)
    for sx in (-1, 1):
        fr.P([0.8, 13, 1.5], [sx * (w / 2 - 0.4), 6.5, 0.75], WOOD_D, **kw)
    fr.P([w + 0.4, 0.8, 1.9], [0, 13.0, 0.95], WOOD_D, **kw)
    # sign
    fr.P([8.6, 2.2, 0.5], [0, 11.4, 1.25], WOOD_D, **kw)
    fr.P([8.9, 0.25, 0.6], [0, 12.55, 1.3], GOLD, **kw)
    fr.P([8.9, 0.25, 0.6], [0, 10.25, 1.3], GOLD, **kw)
    if detail >= 1:
        text_sign(fr, name, 0, 11.4, 1.55, 7.8, 1.75, glow=NEON[len(name) % 4], **kw)
        fr.P([8.9, 0.14, 0.14], [0, 12.75, 1.65], "#000", glow=NEON[(len(name) + 1) % 4], **kw)
    else:
        fr.P([7.0, 1.0, 0.2], [0, 11.4, 1.5], "#000", glow=c1, **kw)
    # awning: stripes sloping out over the walkway
    n = 6
    for k in range(n):
        x = -w / 2 + 0.2 + (k + 0.5) * (w - 0.4) / n
        fr.P([(w - 0.4) / n + 0.02, 1.6, 3.0], [x, 9.1, 2.0], c1 if k % 2 == 0 else c2, shape="wedge", **kw)
    if detail >= 1:
        for k in range(n):
            x = -w / 2 + 0.2 + (k + 0.5) * (w - 0.4) / n
            fr.P([(w - 0.4) / n - 0.1, 0.6, 0.15], [x, 8.1, 3.5], c1 if k % 2 == 0 else c2, **kw)   # scalloped edge
    # display window (lit) and door
    fr.P([6.0, 5.4, 0.3], [1.6, 4.4, 1.05], GOLD, **kw)
    fr.P([5.4, 4.8, 0.3], [1.6, 4.4, 1.1], "#000", glow="#F2C07A", **kw)
    fr.P([6.4, 0.5, 1.4], [1.6, 1.45, 1.5], WOOD, **kw)                     # sill / display shelf
    fr.P([4.2, 8.2, 0.3], [-3.0, 4.1, 1.05], GOLD, **kw)
    fr.P([3.4, 7.5, 0.4], [-3.0, 3.75, 1.15], c1 if name != "SCHOOL" else "#7A2E2E", **kw)
    fr.P([2.2, 2.6, 0.2], [-3.0, 5.4, 1.38], "#000", glow="#FFE2A8", **kw)  # door glass
    if detail >= 2:
        fr.P([0.4, 0.4, 0.4], [-1.8, 3.6, 1.45], GOLD, shape="sphere", **kw)
        if name == "BAKERY":
            for k in range(5):                                             # loaves in the window
                fr.P([0.9, 0.9, 1.6], [-0.4 + k * 1.0, 2.2, 1.6], "#D29A55", shape="cylinder", rotZ=PI / 2, **kw)
            fr.P([1.6, 1.2, 1.6], [3.6, 4.6, 1.5], "#F6D6DE", shape="cylinder", **kw)  # cake on a stand
            fr.P([1.7, 0.3, 1.7], [3.6, 5.3, 1.5], "#E8A0B0", shape="cylinder", **kw)
        elif name == "BARBER":
            for k in range(6):                                             # the striped pole
                fr.P([0.7, 0.6, 0.7], [4.55, 3.0 + k * 0.6, 2.0], ["#C0392B", "#F2F2F2", "#2F5D8C"][k % 3], shape="cylinder", **kw)
            fr.P([0.85, 0.4, 0.85], [4.55, 6.8, 2.0], GOLD, shape="cylinder", **kw)
            fr.P([0.85, 0.4, 0.85], [4.55, 2.5, 2.0], GOLD, shape="cylinder", **kw)
            fr.P([1.6, 2.4, 0.15], [0.6, 4.6, 1.3], "#BFD8E8", **kw)        # mirror in the window
        elif name == "GROCER":
            for k, col in enumerate(("#D93030", "#F2C94C", "#3E8E3A", "#E67E22")):
                fr.P([2.0, 1.2, 1.6], [-1.6 + (k % 2) * 6.2 - (1 if k > 1 else 0) * 0.0, 0.6 + (k // 2) * 1.25, 2.6], WOOD_L, **kw)
                fr.P([1.8, 0.4, 1.4], [-1.6 + (k % 2) * 6.2, 1.35 + (k // 2) * 1.25, 2.6], col, **kw)
        elif name == "SCHOOL":
            fr.P([2.4, 2.4, 0.3], [1.6, 8.0, 1.3], TRIM, shape="cylinder", rotX=PI / 2, **kw)   # clock
            fr.P([0.15, 0.9, 0.1], [1.6, 8.3, 1.5], "#222", **kw)
            fr.P([0.7, 0.15, 0.1], [1.85, 8.0, 1.5], "#222", **kw)
            fr.P([1.0, 1.0, 1.0], [-3.0, 9.0, 1.6], GOLD, shape="cylinder", **kw)            # bell (it has no clapper)
        elif name == "CAFE":
            for k in range(3):
                fr.P([0.9, 0.7, 0.9], [0.2 + k * 1.4, 2.05, 1.6], TRIM, shape="cylinder", **kw)  # cups
        else:
            books_row(fr, -1.0, 4.2, 1.7, 1.6, 1.0, 1.6, 2, **kw)


def bookcase(fr, detail, w=10.2, ladder=True, **kw):
    """A tall bookcase filling the bay from the floor up, with a rolling ladder."""
    H = 13.4
    fr.P([w, H, 0.6], [0, H / 2, 0.3], WOOD_D, **kw)
    for sx in (-1, 1):
        fr.P([0.7, H, 2.4], [sx * (w / 2 - 0.35), H / 2, 1.2], WOOD, **kw)
    fr.P([w + 0.5, 0.8, 2.8], [0, H + 0.1, 1.3], WOOD, **kw)                 # crown
    fr.P([w + 0.5, 0.6, 2.6], [0, 0.3, 1.3], WOOD, **kw)                     # plinth
    shelves = [0.6, 3.2, 5.8, 8.4, 11.0]
    for sy in shelves[1:]:
        fr.P([w - 1.2, 0.3, 2.2], [0, sy - 0.15, 1.2], WOOD, **kw)
    for sy in shelves:
        books_row(fr, -w / 2 + 0.75, w / 2 - 0.75, sy, 1.1, 1.6, 2.3, detail, **kw)
    if ladder and detail >= 2:
        for sx in (-0.8, 0.8):
            fr.P([0.25, 13.6, 0.3], [2.6 + sx, 6.8, 3.0], WOOD_L, **kw)
        for k in range(9):
            fr.P([1.8, 0.2, 0.25], [2.6, 0.9 + k * 1.5, 3.0], WOOD_L, **kw)
        fr.P([w, 0.2, 0.2], [0, 13.2, 2.75], BRASS, **kw)                    # ladder rail


# ---------------------------------------------------------------- one floor of the ring
def walkway(k, detail):
    y = k * FH
    for i in range(N):
        phi = i * 10 * D
        # floor: inner wood, gold line, carpet, gold line, outer wood (all flush on top)
        for r0, r1, col in ((R_IN, 48.4, WOOD), (48.4, 48.9, CARPET_EDGE), (48.9, 55.1, CARPET), (55.1, 55.6, CARPET_EDGE), (55.6, R_WALL + 1.2, WOOD)):
            if detail == 0 and col != WOOD and col != CARPET:
                continue
            rr = (r0 + r1) / 2
            P([chord(r1) + 0.12, 1.6, r1 - r0], ring(phi, rr, y - 0.8), col, rotY=round(phi + PI, 4), noShadow=True)
        if detail == 0:
            continue
        # carpet pattern: a gold diamond in the middle of each bay
        if detail >= 2:
            P([1.2, 0.04, 1.2], ring(phi, 52.0, y + 0.02), GOLD, rotY=round(phi + PI / 4, 4), noShadow=True, noCollide=True)
        # fascia on the inner edge, facing the well, and a beam under the floor
        P([chord(R_IN) + 0.1, 2.6, 0.8], ring(phi, R_IN - 0.3, y - 1.3), WOOD_D, rotY=round(phi + PI, 4), noShadow=True)
        P([chord(R_IN) + 0.1, 0.4, 1.0], ring(phi, R_IN - 0.4, y - 0.15), GOLD, rotY=round(phi + PI, 4), noShadow=True)
        P([chord(R_IN - 0.75) + 0.12, 0.32, 0.3], ring(phi, R_IN - 0.75, y - 1.0), "#000", glow=NEON[k % 4], rotY=round(phi + PI, 4), noShadow=True)  # neon tube under the edge
        P([0.8, 1.2, R_WALL - R_IN], ring(phi + 5 * D, (R_IN + R_WALL) / 2, y - 2.2), WOOD_D, rotY=round(phi + 5 * D, 4), noShadow=True)


def railing(k, detail):
    y = k * FH
    for i in range(N):
        phi = i * 10 * D
        rot = round(phi + PI, 4)
        P([chord(R_RAIL) + 0.1, 0.45, 0.8], ring(phi, R_RAIL, y + 3.4), WOOD_L, rotY=rot)          # hand rail
        if detail >= 1:
            P([chord(R_RAIL) + 0.1, 0.3, 0.5], ring(phi, R_RAIL, y + 0.55), WOOD, rotY=rot)       # bottom rail
            for b in (-1, 0, 1):
                P([0.3, 2.6, 0.3], ring(phi + b * 2.6 * D, R_RAIL, y + 1.95), BRASS, rotY=rot)    # balusters
        P([0.9, 3.9, 0.9], ring(phi + 5 * D, R_RAIL, y + 1.95), WOOD_D, rotY=round(phi + 5 * D + PI, 4))  # posts
        if i % 2 == 0:
            P([0.8, 1.0, 0.8], ring(phi + 5 * D, R_RAIL, y + 4.4), "#000", glow=NEON[(i // 2 + k) % 4], shape="cylinder")  # neon lamp on the post
            if detail >= 1:
                P([1.1, 0.25, 1.1], ring(phi + 5 * D, R_RAIL, y + 5.0), BRASS, shape="cylinder")


def outer_wall(k):
    y = k * FH
    for i in range(N):
        phi = i * 10 * D
        P([chord(R_WALL + 1.6) + 0.1, FH, 1.0], ring(phi, R_WALL + 1.1, y + FH / 2 - 1.6), WALL, rotY=round(phi + PI, 4), noShadow=True)


# ---------------------------------------------------------------- floor 0 bays (the story happens here), then the rest
MAIN = {0: ("home", "#2F5D8C"), 1: ("case",), 2: ("shop", "BAKERY"), 3: ("party",), 4: ("shop", "BARBER"), 5: ("house",),
        6: ("case",), 7: ("shop", "GROCER"), 8: ("house",), 9: ("case",), 10: ("loud",), 11: ("shop", "SCHOOL"), 12: ("house",),
        13: ("case",), 14: ("shop", "CAFE"), 15: ("house",), 16: ("case",), 17: ("house",), 18: ("case",), 19: ("house",),
        20: ("shop", "TEA"), 21: ("house",), 22: ("case",), 23: ("house",), 24: ("shop", "TOYS"), 25: ("house",), 26: ("case",),
        27: ("house",), 28: ("shop", "BOOKS"), 29: ("house",), 30: ("case",), 31: ("house",), 32: ("house",), 33: ("case",),
        34: ("house",), 35: ("house",)}


BAYKIND = {}
def bay(k, i, detail):
    phi = i * 10 * D
    fr = Fr(phi, R_WALL, k * FH)
    w = chord(R_WALL) - 0.2
    spec = MAIN[i] if k == 0 else None
    if spec is None:
        r = rng.random()
        spec = ("house",) if r < 0.55 else ("shop", rng.choice(list(SHOP_COLORS))) if r < 0.75 else ("case",)
    kind = spec[0]
    BAYKIND[(k, i)] = kind
    band = True
    if kind in ("house", "party"):
        house(fr, rng.choice(HOUSE_BODIES), rng.choice(DOORS), rng.choice(ROOFS), detail, w=w)
    elif kind == "home":
        house(fr, "#E6D5A8", spec[1], "#3B4F6B", detail, w=w)
    elif kind == "loud":
        house(fr, "#E2B9B0", "#8C5A1E", "#7A2E2E", detail, w=w)
    elif kind == "shop":
        shop(fr, spec[1], detail, w=w)
    else:
        bookcase(fr, detail, w=w)
    if band:
        shelf_band(fr, w, detail, neon=NEON[(i + k) % 4])


for k in FLOORS:
    detail = 2 if k == 0 else 1 if abs(k) <= 2 else 0
    walkway(k, detail)
    railing(k, detail)
    outer_wall(k)
    for i in range(N):
        bay(k, i, detail)

# floor 0 extras: a plaque with the floor number over my door, a QUIET sign across the well, SHHH signs
home = Fr(0, R_WALL, 0)
home.P([chord(R_WALL) - 0.2, 5.0, 0.6], [0, 17.9, 0.3], WOOD_D, noShadow=True)
home.P([chord(R_WALL) - 0.2, 0.35, 1.0], [0, 20.25, 0.5], GOLD, noShadow=True)
home.P([chord(R_WALL) - 0.2, 0.35, 1.0], [0, 15.55, 0.5], GOLD, noShadow=True)
home.P([chord(R_WALL) - 1.0, 4.6, 0.4], [0, 17.9, 2.1], WOOD_D, noShadow=True, id="floorNum")
text_sign(home, "4012", 0, 17.9, 2.35, 8.6, 3.9, glow="#FFD27A")
Fr(PI, R_WALL, 17.9).P([19.5, 6.4, 0.3], [0, 0, 1.85], WOOD_D, noShadow=True, id="quiet")
text_sign(Fr(PI, R_WALL, 17.9), "QUIET", 0, 0, 2.1, 17.5, 5.0, glow="#FFD27A", show=[0, "L47@loudest"])
text_sign(Fr(PI, R_WALL, 17.9), "LOUD!", 0, 0, 2.1, 17.5, 5.0, glow="#FF3FA0", show=["L47@loudest", 999])
for k in (-1, 1, 2, -2):
    wall_sign(PI + (k * 40) * D, 17.9 + k * FH, "QUIET", "#FFD27A", 15.0, 4.2)
wall_sign(90 * D, 17.9, "SHHH", NEON[0], 12.0, 4.0)
wall_sign(270 * D, 17.9, "SHHH", NEON[1], 12.0, 4.0)


# ---------------------------------------------------------------- the well: chandeliers, chains, reading bridges
def chandelier(y, r=8.0, glow=WARM_GLOW):
    for a in range(12):
        phi = a * 30 * D
        P([chord(r, 30) + 0.2, 0.5, 0.6], ring(phi, r, y), BRASS, rotY=round(phi + PI, 4))
        P([0.5, 1.1, 0.5], ring(phi, r, y + 0.8), "#000", glow=NEON[a % 2] if a % 3 else glow, shape="cylinder")
        P([0.18, 4.0, 0.18], [r * 0.5 * math.sin(phi), y + 2.2, r * 0.5 * math.cos(phi)], BRASS, rotY=round(phi, 4), rotX=0.45)
    P([0.9, 1.6, 0.9], [0, y, 0], BRASS, shape="cylinder")
    P([0.7, 1.4, 0.7], [0, y - 1.2, 0], "#000", glow=glow, shape="sphere")
    for a in range(24):                                                         # neon ring around it
        phi = a * 15 * D
        P([chord(r + 0.8, 15) + 0.1, 0.22, 0.22], ring(phi, r + 0.8, y - 0.3), "#000", glow=NEON[1] if int(y) % 2 else NEON[0], rotY=round(phi + PI, 4))
    P([0.25, FH * 2, 0.25], [0, y + FH + 3, 0], "#2A2A2A")                    # chain into the dark


for y in (18, -FH + 18, -2 * FH + 18, FH + 18, -4 * FH + 18, 2 * FH + 18, 4 * FH + 18, 6 * FH + 18):
    chandelier(y)


def bridge(k, ang):
    y = k * FH
    c, s = math.cos(ang), math.sin(ang)
    L = 2 * R_IN + 2
    P([6, 1.2, L], [0, y - 0.6, 0], WOOD, rotY=round(ang, 4), noShadow=True)
    P([2.2, 0.06, L], [0, y + 0.03, 0], CARPET, rotY=round(ang, 4), noShadow=True, noCollide=True)
    for side in (-1, 1):
        ox, oz = 2.8 * side * c, -2.8 * side * s
        P([0.4, 0.4, L], [ox, y + 3.2, oz], WOOD_L, rotY=round(ang, 4))
        for t in range(-10, 11, 2):
            P([0.3, 3.2, 0.3], [ox + t * 4 * s, y + 1.6, oz + t * 4 * c], BRASS)


bridge(2, 35 * D)
bridge(-2, 110 * D)
bridge(-4, 160 * D)
bridge(4, 70 * D)
bridge(6, 140 * D)
bridge(-5, 60 * D)

# ---------------------------------------------------------------- story props on floor 0
def char_frame(pos, yaw):
    """local (lx, ly, lz) of a character at pos facing yaw -> world"""
    c, s = math.cos(yaw), math.sin(yaw)
    return lambda lx, ly, lz: [pos[0] + lx * c + lz * s, pos[1] + ly, pos[2] - lx * s + lz * c]


def at(deg, R, y=0.0):           # a point on floor 0 (phi in degrees, radius R)
    return ring(deg * D, R, y)


ME0 = at(1.8, 53.6)
ME1 = at(0.6, 53.0)
BEN0 = at(-2.2, 53.4)
BAKER = at(20, 56.4)
BARBER = at(40.5, 55.6)
OWNER = at(50.5, 55.0)
PARTY = [at(27.2, 54.2), at(31.0, 55.6), at(34.6, 54.2)]
LOUD = at(100, 54.2)
LIB_A, LIB_B = at(126, 49.8), at(104.6, 50.6)          # librarian comes for the loud neighbour
LIB_M = at(116, 50.0)
TELE_1, TELE_2 = at(190, 51.2), at(140, 51.4, FH)      # there's only one of her, but she teleports anywhere
LIB_SHELF9 = at(94.6, 54.6)                            # where she stands to shelve the loud neighbour's book (bay 9)
LIB_PATH = [at(a, 49.6) for a in (60, 50, 40, 30, 20, 12)]   # and later walks toward Benny
LIB_END = at(7.0, 50.6)
LIB_CATCH = at(3.8, 51.0)
LIB_READ = at(20, 50.2)
BEN_SHELF = at(12.5, 55.6)                             # Benny in front of the shelf with my book (bay 1)
ME_BACK = at(15.3, 55.2)
BEN_READ = at(280, 52.4)                               # Benny reading every rule book, at the BOOKS shop
BEN_LECT = at(286, 51.6)                               # ...and at the old book on its stand
HIDE = lambda j: [900 + 9 * j, -300, 0]                # off stage (deep in the fog under the library)


def hidden_t(t):
    return t


# bread cart in front of the bakery
bk = Fr(20 * D, R_WALL, 0)
bk.P([5.2, 2.8, 2.2], [0, 1.4, 6.2], WOOD_L)
bk.P([5.6, 0.3, 2.6], [0, 2.95, 6.2], WOOD)
for k in range(4):
    bk.P([1.0, 1.0, 1.9], [-1.8 + k * 1.2, 3.55, 6.2], "#D8A05A", shape="cylinder", rotZ=PI / 2)
bk.P([1.5, 1.2, 2.6], [0.0, 4.2, 6.1], "#E3B06A", shape="sphere", id="bread")
bk.P([5.4, 0.3, 2.4], [0, 6.9, 6.2], "#E8A0B0")
bk.P([5.4, 0.16, 0.16], [0, 6.7, 7.45], "#000", glow=NEON[0])                  # neon trim on the cart canopy
for sx in (-1, 1):
    bk.P([0.25, 4.0, 0.25], [sx * 2.5, 4.9, 6.2], WOOD_D)

# the party house: a table with a cake and streamers
pt = Fr(31 * D, R_WALL, 0)
pt.P([2.6, 2.6, 2.4], [0, 1.3, 7.4], "#F2F2F2", shape="cylinder")
pt.P([1.8, 1.0, 1.8], [0, 3.1, 7.4], "#F6D6DE", shape="cylinder", id="cake")
pt.P([1.9, 0.25, 1.9], [0, 3.6, 7.4], "#E8A0B0", shape="cylinder")
for k, col in enumerate(("#E0505A", "#F2C94C", "#3FA0E0", "#7ACB5A", "#E07AC0")):
    pt.P([1.9, 0.5, 0.15], [-4 + k * 2, 12.0 - 0.6 * (k % 2), 1.5], col)

# the dog: built from parts; it "barks" by signing with its front paw
DOG = at(46.2, 53.8)
dyaw = yaw_center(46.2 * D)
P([1.5, 1.3, 2.6], [DOG[0], 1.75, DOG[2]], "#C8935A", id="dog", rotY=round(dyaw, 4))
def DP(size, pos, color, **kw):
    P(size, pos, color, parent="dog", **kw)
DP([1.3, 1.2, 1.3], [0, 0.9, 1.5], "#C8935A")
DP([0.8, 0.6, 0.8], [0, 0.65, 2.3], "#E2B784")
DP([0.35, 0.3, 0.2], [0, 0.85, 2.72], "#1A1A1A")
for sx in (-1, 1):
    DP([0.22, 0.22, 0.1], [0.32 * sx, 1.15, 2.16], "#111")
    DP([0.35, 0.8, 0.5], [0.62 * sx, 1.2, 1.3], "#8A5A30", rotZ=0.3 * sx)
    DP([0.45, 1.2, 0.45], [0.45 * sx, -1.15, -0.9], "#C8935A")
DP([0.45, 1.2, 0.45], [-0.45, -1.15, 0.9], "#C8935A")
DP([0.25, 0.25, 1.2], [0, 0.4, -1.6], "#C8935A", rotX=-0.6)
DP([0.5, 0.18, 0.5], [0, 0.15, 0.85], "#D93030")
paw_keys = []
for j in range(18):
    t = f"L5{-0.4 + j * 0.22:+.2f}"
    paw_keys.append({"t": t, "pos": [0.45, -0.3 if j % 2 else 0.3, 1.45 if j % 2 else 1.75]})
P([0.45, 1.2, 0.45], [0.45, -1.15, 0.9], "#C8935A", parent="dog", id="paw", keys=paw_keys)


# ---------------------------------------------------------------- effects
def mix(a, b, w):
    return [a[k] + (b[k] - a[k]) * w for k in range(3)]


import re as _re
def shift(t, d):
    """time anchor + d seconds (anchors allow only one offset, so fold them together)"""
    if not isinstance(t, str):
        return t + d
    m = _re.match(r"^(.*?)([+-][\d.]+)?$", t)
    off = float(m.group(2) or 0) + d
    return f"{m.group(1)}{off:+.2f}" if abs(off) > 1e-9 else m.group(1)


PARTICLES = []


def poof(c, t, n=14, size=1.0, col="#FFF1C8", tag="p"):
    """Turn-into-a-book (or back) puff: a bright flash, a ball of white smoke rolling out, neon sparkles flying."""
    P([2.6 * size] * 3, c, "#000", glow="#FFF6DA", shape="sphere", show=[t, shift(t, 0.1)], noCollide=True, noShadow=True)
    PARTICLES.append({"t": t, "count": int(18 * size), "pos": c, "radius": 0.6 * size, "speed": [2.5 * size, 5 * size], "spread": 1,
                      "drag": 2.2, "gravity": -0.8, "life": [0.7, 1.2], "size": [1.0 * size, 2.0 * size], "sizeVar": 0.5,
                      "colors": ["#F4F1EC", "#E8E2EE", "#FFFFFF"], "alpha": 0.6, "blend": "alpha", "fadeIn": 0.05})
    PARTICLES.append({"t": t, "count": int(40 * size), "pos": c, "radius": 0.3, "speed": [5 * size, 9 * size], "spread": 1,
                      "drag": 1.6, "gravity": 3, "life": [0.5, 0.9], "size": [0.32 * size, 0.05], "sizeVar": 0.6,
                      "colors": [col, NEON[0], NEON[1], NEON[3]], "alpha": 1, "blend": "add"})


def tele(pos, t):
    """The Librarian teleporting in or out: a violet column of light and violet sparkles (she's 9 feet tall)."""
    P([2.6, 10.5, 2.6], [pos[0], pos[1] + 5.2, pos[2]], "#000", glow="#C98BFF", alpha=0.35, shape="cylinder", show=[t, shift(t, 0.14)], noCollide=True, noShadow=True)
    PARTICLES.append({"t": t, "count": 46, "pos": [pos[0], pos[1] + 4.5, pos[2]], "box": [2.0, 8.0, 2.0], "dir": [0, 1, 0], "speed": [1.0, 3.5], "spread": 0.7,
                      "drag": 1.2, "gravity": -1.0, "life": [0.5, 1.1], "size": [0.3, 0.04], "sizeVar": 0.5,
                      "colors": ["#C98BFF", "#B45CFF", "#FFFFFF", "#FF9FD0"], "alpha": 1, "blend": "add"})


def sparks(c, t0, t1, n, tag, spread=0.5):
    """Glowing motes rising out of a book that's being read (the magic that brings people back)."""
    PARTICLES.append({"t": [shift(t0, 0.2), t1], "rate": n * 1.5, "pos": c, "box": [spread * 2, 0.3, spread * 2], "dir": [0, 1, 0],
                      "speed": [0.6, 1.3], "spread": 0.35, "life": [1.2, 2.0], "size": [0.16, 0.03], "sizeVar": 0.5,
                      "colors": ["#FFE3A0", NEON[0], NEON[1], NEON[3]], "alpha": 0.9, "blend": "add"})


def book(bid, color, pos, rotY=0.0, size=(0.5, 2.1, 1.4), band="#C9A04A", **kw):
    """A closed book standing up: size = (thickness, height, depth); the spine faces local +z."""
    P(list(size), pos, color, id=bid, rotY=round(rotY, 4), **kw)
    for by in (0.32, -0.32):
        P([size[0] + 0.03, 0.14, size[2] * 0.3], [0, by * size[1], size[2] * 0.36], band, parent=bid)


def open_book(bid, cover, pages="#F7EEDA", w=0.9, h=1.25, **kw):
    """An open book held in both hands; pages face the reader (local -z), opened in a shallow V."""
    P([0.14, h, 0.14], [0, 0, 0], cover, id=bid, **kw)
    for sx in (-1, 1):
        P([w, h, 0.07], [sx * w / 2 * 0.96, 0, 0.12 * 1.0], cover, parent=bid, rotY=round(sx * 0.28, 3))
        P([w - 0.1, h - 0.1, 0.12], [sx * w / 2 * 0.92, 0, 0.02], pages, parent=bid, rotY=round(sx * 0.28, 3))
        for r in range(4):
            P([w * 0.6, 0.05, 0.02], [sx * w / 2 * 0.92, 0.35 - r * 0.2, -0.05], "#5A4A3A", parent=bid, rotY=round(sx * 0.28, 3))


HOLD_BOOK = {"hand": "both", "offset": [0, 0.25, -0.3], "rot": [0.9, 0, 0]}      # open book in both hands, tilted up to the face
HOLD_HAND = {"hand": "r", "offset": [0, -0.85, 0.55], "rot": [PI / 2, 0, 0]}           # closed book upright in one hand


def held(char, t0, t1, how, settle=None):
    return {"char": char, "t": [t0, t1], **how, **({"settle": settle} if settle else {})}


# ---------------------------------------------------------------- the balloon (Benny's): held up, squeezed, grabbed, Bang
P([1.6, 1.9, 1.6], BEN0, "#D9262E", shape="sphere", id="balloon", noCollide=True, show=["L13-0.2", "L18@Bang"],
  hold=[held("benny", "L13-0.2", "L13@squeezed", {"hand": "r", "offset": [0, -3.2, 0], "rot": [0, 0, PI]}),
        held("benny", "L13@squeezed", "L17@grabbed+0.15", {"hand": "both", "offset": [0, 0.1, 0.85]}),
        held("me", "L17@grabbed+0.15", "L18@Bang", {"hand": "both", "offset": [0, 0.2, 0.95]})])
P([0.32, 0.28, 0.32], [0, -1.02, 0], "#B01E25", parent="balloon", shape="sphere")
P([0.06, 2.2, 0.06], [0, -2.2, 0], "#EEEEEE", parent="balloon", id="string", show=["L13-0.2", "L13@squeezed"])
P([0.5, 0.36, 0.1], [0.33, 0.4, 0.7], "#FFFFFF", parent="balloon", glow="#FFE6E6")
HUG_M = char_frame(ME1, yaw_center(0.6 * D))(0, 3.0, 1.0)
P([4.5, 4.5, 4.5], HUG_M, "#000", glow="#FFF2C0", shape="sphere", id="bang", show=["L18@Bang", "L18@Bang+0.18"], noCollide=True)
PARTICLES.append({"t": "L18@Bang", "count": 70, "pos": [HUG_M[0], HUG_M[1], HUG_M[2]], "radius": 0.4, "speed": [7, 13], "spread": 1, "drag": 1.4,
                  "gravity": 6, "life": [0.5, 1.0], "size": [0.3, 0.05], "colors": ["#FFF2C0", "#FFB43F", "#D9262E"], "blend": "add"})
for j in range(14):
    a = j / 14 * 2 * PI
    P([0.35, 0.12, 0.35], [HUG_M[0] + 0.6 * math.sin(a), HUG_M[1] + 0.3, HUG_M[2] + 0.6 * math.cos(a)], "#D9262E",
      show=["L18@Bang", "L20+0.5"], fall={"t": "L18@Bang", "g": 14, "spin": 4, "dx": 5 * math.sin(a), "dz": 5 * math.cos(a)}, noShadow=True, noCollide=True)
# the echo: glowing rings dropping down the well into the fog
for e in range(3):
    eid = f"echo{e}"
    t0 = f"L18@Bang+{0.05 + e * 0.25:.2f}"
    P([0.1, 0.1, 0.1], [0, -0.5, 0], "#000", glow="#FFE6B0", id=eid, show=[t0, "L20.end"],
      keys=[{"t": t0, "pos": [0, -0.5, 0]}, {"t": f"L20.end+{e * 0.3:.2f}", "pos": [0, -90, 0], "ease": "linear"}])
    for a in range(24):
        phi = a * 15 * D
        P([chord(42 - e * 2, 15) + 0.1, 0.7, 0.7], ring(phi, 42 - e * 2, 0), "#000", glow=NEON[e % 2], parent=eid, rotY=round(phi + PI, 4))

# ---------------------------------------------------------------- people turn into books
# the loud neighbour: poof, a red book floats up, the Librarian catches it and shelves it in bay 9
LOUD_C = [LOUD[0], 3.0, LOUD[2]]
poof(LOUD_C, "L10")
f9 = Fr(90 * D, R_WALL, 0)
LB_SHELF = f9.w(-2.0, 5.8 + 1.15, 2.05)
book("loudBook", "#C0392B", LOUD_C, yc_ := yaw_center(100 * D), show=["L10", "L45@Poof"],
     keys=[{"t": "L10", "pos": LOUD_C, "rotY": yc_}, {"t": "L10+0.55", "pos": [LOUD_C[0], 4.3, LOUD_C[2]], "rotY": yc_ + 2 * PI, "ease": "out"},
           {"t": "L10@shelf+0.35", "pos": LB_SHELF, "rotY": 90 * D + PI, "ease": "step"},
           {"t": "L45@Poof", "pos": LB_SHELF, "rotY": 90 * D + PI, "ease": "step"}],
     hold=[held("librarian", "L10+0.9", "L10@shelf+0.35", HOLD_HAND)])
# me: poof, a little yellow book; the Librarian catches it; next cut it's on the shelf in bay 1 (low, Benny's height)
ME_C = [ME1[0], 3.0, ME1[2]]
poof(ME_C, "L20", col="#FFE36B")
f1 = Fr(10 * D, R_WALL, 0)
MB_SHELF = f1.w(-2.5, 3.2 + 1.1, 2.0)
yme = yaw_center(0.6 * D)
book("myBook", "#F5CD30", ME_C, yme, size=(0.45, 1.9, 1.3), band="#0D69AC", show=["L20", "L35"],
     keys=[{"t": "L20", "pos": ME_C, "rotY": yme}, {"t": "L20+0.5", "pos": [ME_C[0], 4.2, ME_C[2]], "rotY": yme + 2 * PI, "ease": "out"},
           {"t": "L21-0.05", "pos": MB_SHELF, "rotY": 10 * D + PI, "ease": "step"}],
     hold=[held("librarian", "L21-0.35", "L21-0.05", HOLD_HAND),
           held("benny", "L22+0.35", "L22+0.8", HOLD_HAND),                                          # 22: Benny takes my book down...
           held("benny", "L22+0.8", "L35", {"hand": "back", "offset": [0, 0.2, -0.84], "rot": [0, PI / 2, 0], "scaleWith": True})])   # ...and keeps it in his backpack
# Benny's backpack (from line 22 on, everywhere he goes): my book stands in it, its top showing over the open rim.
# Built in torso studs (torso 2 wide, 2 tall, 1 deep; -z is behind him) and it grows with him (scaleWith).
BACK = {"hand": "back", "offset": [0, 0.0, -0.84], "scaleWith": True}
PK, PK_D, PK_L = "#2E6B9E", "#245A86", "#163A5C"
P([1.5, 1.5, 0.6], [0, 0, 0], PK, id="pack", show=["L22-0.05", 999], noCollide=True, hold=[held("benny", "L22-0.05", 999, BACK)])
def pk(size, pos, col, **kw):
    P(size, pos, col, parent="pack", noCollide=True, noShadow=True, **kw)
pk([1.56, 0.12, 0.66], [0, 0.74, 0], PK_L)                                  # the open rim
pk([1.56, 0.14, 0.66], [0, -0.74, 0], PK_L)                                 # the bottom
pk([1.1, 0.66, 0.22], [0, -0.32, -0.39], PK_D)                              # front pocket
pk([1.12, 0.05, 0.24], [0, 0.0, -0.39], PK_L)                               # its zip
pk([0.13, 0.22, 0.05], [0.34, -0.1, -0.52], "#F5CD30")                      # zip pull
for sx in (-1, 1):
    pk([0.13, 0.56, 0.42], [sx * 0.8, -0.38, 0], PK_D)                      # side pockets
    pk([0.15, 0.05, 0.44], [sx * 0.8, -0.1, 0], PK_L)
    pk([0.07, 0.17, 0.07], [sx * 0.2, 0.86, 0.2], PK_L)                      # grab loop legs
    pk([0.26, 0.34, 0.08], [sx * 0.5, 0.92, 0.26], PK_D)                    # strap from the rim up to the shoulder
    pk([0.26, 0.08, 1.2], [sx * 0.5, 1.05, 0.86], PK_D)                     # over the shoulder
    pk([0.24, 1.5, 0.08], [sx * 0.5, 0.28, 1.37], PK_D)                     # down the chest
pk([0.47, 0.07, 0.07], [0, 0.95, 0.2], PK_L)                                # grab loop
pk([1.06, 0.1, 0.06], [0, 0.42, 1.41], PK_L)                                # chest strap
pk([0.2, 0.15, 0.07], [0, 0.42, 1.44], "#1A1A1A")                           # its clip
# Benny reading my book out loud, then me popping out of it
open_book("myOpen", "#F5CD30", show=["L35", "L43@back"], hold=[held("benny", "L35", "L39", HOLD_BOOK),
                                                             held("benny", "L39", "L42-0.05", {"hand": "l", "offset": [0, -0.75, 0.55], "rot": [PI / 2, 0, 0]}),
                                                             held("benny", "L42-0.05", "L43@back", HOLD_BOOK)])
BEN_BOOK_C = [BEN_SHELF[0] * 0.985, 3.0, BEN_SHELF[2] * 0.985]
LIFE = (("Day one:\nI was born!", "Mom cried.\nDad cried.\nI cried.", "L35", "L36"),
        ("My first\nsteps!", "...right into\na bookshelf.", "L36", "L36@The"),
        ("Benny was\nborn today!", "He is SO\nloud.", "L36@The", "L42"),
        ("...and I\nhugged the\nballoon.", "THE END", "L42", 999))
for k, (left, right, t0, t1) in enumerate(LIFE):
    P([0.78, 1.1, 0.02], [0.41, 0.0, -0.1], "#000", parent="myOpen", rotY=round(PI + 0.28, 3), show=[t0, t1],
      text={"str": left, "color": "#111111", "bg": "#F3E6C8", "scale": 0.78, "res": 256, "font": "italic 700 {px}px Georgia, 'DejaVu Serif', serif"})
    P([0.78, 1.1, 0.02], [-0.41, 0.0, -0.1], "#000", parent="myOpen", rotY=round(PI - 0.28, 3), show=[t0, t1],
      text={"str": right, "color": "#111111", "bg": "#F3E6C8", "scale": 0.78, "res": 256, "font": "italic 700 {px}px Georgia, 'DejaVu Serif', serif"})
P([0.9, 0.9, 0.05], [-0.41, 0.05, -0.14], "#000", parent="myOpen", glow="#FFE36B", alpha=0.25, show=["L42@last", 999])   # the last page glows
poof([ME_BACK[0], 3.0, ME_BACK[2]], "L43", col="#FFE36B")
sparks([BEN_SHELF[0] * 0.975, 3.0, BEN_SHELF[2] * 0.975], "L35", "L42", 2, "benMine", 0.3)   # my book glowing as he reads

# Benny's trap: a string tied low across the walkway, railing post to a post by the bakery. The Librarian stomps over,
# trips on it, CRASH (her noise); Benny says Shhh to her, and poof: she's a book nobody wants to read
STRING_DEG = 25.0
LIB_IN = at(42, 49.8)
LIB_YELL = at(31.5, 49.7)
LIB_TRIP = at(24.6, 49.8)      # her feet catch the string here; she falls flat on her face, toward Benny
TIE_A = at(STRING_DEG + 0.9, 46.0)      # Benny crouched at the railing end
TIE_B = at(STRING_DEG + 0.9, 56.4)      # ...and at the other end
P([0.07, 0.07, 57.6 - 44.7], at(STRING_DEG, (44.7 + 57.6) / 2, 0.55), "#F4F1E8", id="trip", rotY=round(STRING_DEG * D, 4), noCollide=True, noShadow=True,
  show=["L34@tied-0.1", "L42"])
P([0.6, 1.3, 0.6], at(STRING_DEG, 57.9, 0.65), WOOD_L, id="tripPost")                         # the post by the bakery it's tied to
for rr in (44.9, 57.6):                                                                    # the knots
    P([0.22, 0.22, 0.22], at(STRING_DEG, rr, 0.55), "#F4F1E8", shape="sphere", show=["L34@tied-0.1", "L42"], noCollide=True)
s_fwd = [LIB_TRIP[0] - LIB_YELL[0], LIB_TRIP[2] - LIB_YELL[2]]
_n = math.hypot(*s_fwd); s_fwd = [s_fwd[0] / _n, s_fwd[1] / _n]
LIB_BODY = [LIB_TRIP[0] + s_fwd[0] * 4.4, 1.2, LIB_TRIP[2] + s_fwd[1] * 4.4]     # flat on her face, body ahead of her feet
BEN_SHH = at(15.6, 50.6)                                                            # Benny standing over her head
poof(LIB_BODY, "L41", size=1.6, col=NEON[2])
LIB_FLOOR = [LIB_BODY[0], 0.35, LIB_BODY[2]]
libyaw = math.atan2(s_fwd[0], s_fwd[1])
P([2.1, 0.6, 1.5], LIB_FLOOR, "#6B3A7A", id="libBook", rotY=round(libyaw, 4), show=["L41", 999])     # lying flat, alone
for bz in (0.32, -0.32):
    P([0.14, 0.63, 1.53], [bz * 2.1, 0, 0], "#FFD27A", parent="libBook")
for j in range(5):   # dust on it: nobody touches it
    P([0.25, 0.02, 0.25], [rng.uniform(-0.8, 0.8), 0.31, rng.uniform(-0.5, 0.5)], "#8A7A8E", parent="libBook", show=["L46", 999])
open_book("benEnd", "#2E8B57", show=["L44-0.05", "L47@loudest"], hold=[held("benny", "L44-0.05", "L47@loudest", HOLD_BOOK)])
open_book("meRead", "#2E6B3A", show=["L44-0.05", "L47@loudest"], hold=[held("me", "L44-0.05", "L47@loudest", HOLD_BOOK)])

# ---------------------------------------------------------------- Benny reads book after book (BOOKS shop), for years
open_book("benRead", "#2B4F8E", show=["L25-0.05", "L26-0.05"], hold=[held("benny", "L25-0.05", "L26-0.05", HOLD_BOOK)])
fr_b = Fr(280 * D, 52.4, 0)
piles = [(-2.6, 0.2), (2.6, 0.0), (-2.2, 2.4), (2.0, 2.6), (0.2, 3.2), (-3.6, 1.4), (3.6, 1.4)]
for j, (px_, pz_) in enumerate(piles):
    for q in range(4 + j % 3 + 5):                       # the piles keep growing while the years go by (line 22)
        tshow = "L25-0.05" if q < 4 + j % 3 else f"L25{0.1 + 0.11 * (j * 3 + q) % 2.2:+.2f}"
        fr_b.P([1.3, 0.38, 0.95], [px_ + rng.uniform(-0.12, 0.12), 0.19 + q * 0.4, -pz_], rng.choice(BOOKS),
               rot=rng.uniform(-0.25, 0.25), show=[tshow, "L26"], noShadow=False, noCollide=True)
fr_b.P([0.4, 1.2, 0.4], [-3.6, 1.4 + 0.19 + 6 * 0.4 + 0.6, -1.4], "#000", glow=WARM_GLOW, show=["L25-0.05", "L26-0.05"], noCollide=True)   # a candle on a pile
# lines 21-23: Benny everywhere there are shelves (each spot is a bookcase bay: see BAYKIND)
BEN_TIP0, BEN_TIP1 = at(-41, 51.4), at(-34, 51.4)      # tiptoeing past the neighbours, quiet as a mouse
SH1 = at(258.6, 55.4)                                  # floor 0, bay 26: gazing up the shelves
SH2 = at(301.6, 55.5)                                  # floor 0, bay 30: pulling a book off a high shelf
BEN_F1, BEN_F1b = at(304.0, 54.4, -FH), at(315.5, 54.4, -FH)   # floor -1, bay 31: walking along the shelf with a stack
SH3 = at(331.2, 55.4, FH)                              # floor +1, bay 33: scanning the shelf
SH4 = at(241.4, 55.4, -FH)                             # floor -1, bay 24: one more shelf, looking all the way up
LIB_WARN = at(47, 50.2)
# going down floor by floor: each stop has its floor number on a plaque over the shelf (only in that shot)
for k, deg, label, y, t0, t1 in ((-1, 310, "FLOOR 4,011", 5.9, "L24-0.05", "L24@floor:2"), (1, 330, "FLOOR 2,306", 7.6, "L24@floor:2-0.05", "L24@reading"),
                                 (-1, 240, "FLOOR 517", 9.2, "L24@reading-0.05", "L25")):
    fp_ = Fr(deg * D, R_WALL, k * FH)
    fp_.P([6.6, 1.9, 0.3], [0, y, 2.75], WOOD_D, noShadow=True, show=[t0, t1], noCollide=True)
    text_sign(fp_, label, 0, y, 2.95, 5.8, 1.3, glow="#FFC870", show=[t0, t1])
for k, deg in ((0, 260), (0, 300), (-1, 310), (1, 330), (-1, 240)):
    assert BAYKIND[(k, deg // 10)] == "case", (k, deg)
P([1.25, 0.38, 0.9], [0, 0, 0], "#8E2B2B", id="stack", show=["L24-0.05", "L24@floor:2-0.05"], noCollide=True,
  hold=[held("benny", "L24-0.05", "L24@floor:2-0.05", {"hand": "both", "offset": [0, 0.35, 0.75]})])   # out in front of his chest
for q, col in enumerate(("#2B4F8E", "#C9A04A", "#2E6B3A")):
    P([1.15 - q * 0.08, 0.36, 0.85], [0.05 * (q % 2), 0.37 + q * 0.36, 0], col, parent="stack", rotY=0.12 * (q - 1))
P([0.45, 1.6, 1.1], SH2, "#6B3A7A", id="pulled", show=["L23@learn+0.25", "L24-0.05"], noCollide=True,
  hold=[held("benny", "L23@learn+0.25", "L24-0.05", HOLD_HAND)])                                # the book he pulls down
P([0.45, 1.6, 1.1], SH4, "#1F5B5B", id="pulled2", show=["L24@reading+0.5", "L25-0.05"], noCollide=True,
  hold=[held("benny", "L24@reading+0.5", "L25-0.05", HOLD_HAND)])

# ---------------------------------------------------------------- floor 1: the very bottom. Nobody lives here: only books
F1X = 430.0                                   # floor 1 is built 430 studs away (the fog hides each place from the other)
def W(p):
    return [p[0] + F1X, p[1], p[2]]
def at1(deg, R, y=0.0):
    return W(at(deg, R, y))
OFF[0] = F1X
DUST, DEAD_WOOD = "#4A3D33", "#3A2C22"
DEAD_BODIES = ["#8A8070", "#7A8086", "#8C7A72", "#7C8270", "#857C68"]
for i in range(N):                            # the walkway, grey with dust; no neon down here
    phi = i * 10 * D
    for r0, r1, col in ((R_IN, 48.4, DEAD_WOOD), (48.4, 55.6, "#4E3A34"), (55.6, R_WALL + 1.2, DEAD_WOOD)):
        P([chord(r1) + 0.12, 1.6, r1 - r0], ring(phi, (r0 + r1) / 2, -0.8), col, rotY=round(phi + PI, 4), noShadow=True)
    P([chord(R_IN) + 0.1, 2.6, 0.8], ring(phi, R_IN - 0.3, -1.3), "#2A2018", rotY=round(phi + PI, 4), noShadow=True)
    if i % 3 != 1:                            # a broken railing: some rails gone
        P([chord(R_RAIL) + 0.1, 0.45, 0.8], ring(phi, R_RAIL, 3.4), "#5A4836", rotY=round(phi + PI, 4))
    P([0.9, 3.9, 0.9], ring(phi + 5 * D, R_RAIL, 1.95), "#2E241C", rotY=round(phi + 5 * D + PI, 4))
    P([chord(R_WALL + 1.6) + 0.1, FH, 1.0], ring(phi, R_WALL + 1.1, FH / 2 - 1.6), "#33261C", rotY=round(phi + PI, 4), noShadow=True)
    fr = Fr(phi, R_WALL, 0)
    w = chord(R_WALL) - 0.2
    if i % 3 == 2:
        bookcase(fr, 1, w=w)                  # shelves packed with books (they were all people once)
    else:                                     # an empty house: dark windows, door hanging open, cobwebs
        body = rng.choice(DEAD_BODIES)
        fr.P([w, 13, 1.0], [0, 6.5, 0.5], body)
        for sx in (-1, 1):
            fr.P([0.7, 13, 1.4], [sx * (w / 2 - 0.35), 6.5, 0.7], "#9A9284")
        fr.P([w + 0.4, 0.7, 1.8], [0, 13.0, 0.9], "#9A9284")
        fr.P([w + 0.6, 2.0, 2.6], [0, 14.4, 1.3], "#4A3E38", shape="wedge")
        fr.P([5.0, 8.4, 0.3], [-1.9, 4.2, 1.05], "#9A9284")
        fr.P([4.0, 7.5, 0.3], [-1.9, 3.75, 0.95], "#0E0B09")                     # the dark doorway
        fr.P([4.0, 7.5, 0.3], [-3.7, 3.75, 2.75], rng.choice(DOORS), rot=-1.25)  # door swung open
        for (wx, wy, ws) in ((2.6, 5.6, 3.6), (2.6, 10.4, 2.8), (-1.9, 10.4, 2.8)):
            fr.P([ws + 0.6, ws + 0.6, 0.3], [wx, wy, 1.05], "#9A9284")
            fr.P([ws, ws, 0.3], [wx, wy, 1.1], "#12100E")
            fr.P([ws + 0.8, 0.35, 0.2], [wx, wy, 1.35], "#5A4630", rot=0.35 if rng.random() < 0.5 else -0.35)   # boarded up
            fr.P([1.3, 1.3, 0.03], [wx - ws / 2 + 0.5, wy + ws / 2 - 0.5, 1.4], "#E8E4DC", alpha=0.35, rot=0, noShadow=True, noCollide=True)  # cobweb
    shelf_band(fr, w, 0, neon="#3A2E26")
OFF[0] = F1X
# the bottom of the well: a flat stone floor, covered in books lying flat (one layer: everyone who ever died here)
P([2 * R_IN, 1.0, 2 * R_IN], [0, -1.0, 0], "#3A3128", shape="cylinder", noShadow=True)
for j in range(520):
    a, r = rng.uniform(0, 2 * PI), R_IN * math.sqrt(rng.random()) * 0.97
    P([rng.uniform(1.0, 1.6), 0.36, rng.uniform(0.8, 1.1)], [r * math.sin(a), -0.32, r * math.cos(a)], rng.choice(BOOKS),
      rotY=round(rng.uniform(0, PI), 3), noShadow=j % 4 != 0, noCollide=True)
# books scattered all over the walkway where Benny walks (angles -40..45)
STORY_PATH = [(deg, rad) for deg, rad in ((-25, 52.0), (-12, 52.0), (2, 52.0), (8, 52.6), (16, 51.6), (22, 51.6), (30, 51.6))]
def near_path(x, z):
    return min(math.hypot(x - at(d, r)[0], z - at(d, r)[2]) for d, r in STORY_PATH)
for j in range(420):
    deg, r = rng.uniform(-45, 50), rng.uniform(R_RAIL + 0.8, R_WALL - 0.6)
    p0 = at(deg, r)
    if near_path(*p0[::2]) < 1.9:
        continue
    layers = 1                                 # flat on the floor, never piled
    for q in range(layers):
        P([rng.uniform(1.0, 1.5), 0.36, rng.uniform(0.75, 1.0)], [p0[0] + rng.uniform(-0.2, 0.2), 0.18 + q * 0.36, p0[2] + rng.uniform(-0.2, 0.2)],
          rng.choice(BOOKS), rotY=round(rng.uniform(0, PI), 3), noShadow=q > 0, noCollide=True)
# rare books: they glow
RARE = []
for j, (deg, r) in enumerate(((14.2, 54.4), (18.8, 49.6), (21.0, 55.0), (24.5, 48.8), (11.5, 49.0), (26.8, 55.2), (19.6, 53.9))):
    p0 = at(deg, r)
    col = ["#FFD27A", "#7FE8FF", "#D49CFF", "#FF9FD0"][j % 4]
    P([1.3, 0.4, 0.95], [p0[0], 0.2, p0[2]], "#000", glow=col, rotY=round(rng.uniform(0, PI), 3), noCollide=True)
    RARE.append((W([p0[0], 0.6, p0[2]]), col))
OFF[0] = 0.0
for c, col in RARE:
    PARTICLES.append({"t": ["L28", "L35"], "rate": 5, "pos": c, "box": [1.0, 0.2, 1.0], "dir": [0, 1, 0], "speed": [0.4, 0.9], "spread": 0.3,
                      "life": [1.0, 1.8], "size": [0.14, 0.02], "colors": [col, "#FFFFFF"], "alpha": 0.9, "blend": "add"})
# dust hanging in the air
PARTICLES.append({"t": [0, 999], "rate": 30, "pos": at1(10, 51, 5), "box": [40, 10, 40], "dir": [0, -1, 0], "speed": [0.05, 0.2], "spread": 1,
                  "life": [5, 8], "size": [0.09, 0.09], "colors": ["#D8CDBA", "#BFB4A0"], "alpha": 0.5, "blend": "alpha", "fadeIn": 1.0})
# floors above floor 1 (living floors, lit), fading up into the fog
OFF[0] = F1X
for k in range(1, 6):
    walkway(k, 0)
    railing(k, 0)
    outer_wall(k)
    for i in range(N):
        bay(k, i, 0)
# the FLOOR 1 plaque over the empty houses
f1p = Fr(-12 * D, R_WALL, 0)
f1p.P([chord(R_WALL) - 1.0, 4.6, 0.4], [0, 17.9, 2.1], "#2E241C", noShadow=True, id="floor1")
text_sign(f1p, "FLOOR 1", 0, 17.9, 2.35, 8.6, 3.0, glow="#C9A86A")
# the armchair where an old man sat: now a book wearing his hat, his cane against the arm
ach = Fr(8 * D, 56.6, 0)
ach.P([3.0, 1.2, 2.6], [0, 1.2, 0], "#5A3A3A", id="armchair")
ach.P([3.0, 3.2, 0.6], [0, 2.8, -1.1], "#5A3A3A")
for sx in (-1, 1):
    ach.P([0.5, 1.0, 2.6], [sx * 1.5, 2.1, 0], "#4A2E2E")
    ach.P([0.3, 0.6, 0.3], [sx * 1.2, 0.3, 0.9], DEAD_WOOD)
ach.P([1.3, 0.45, 0.95], [0, 0.23, 2.3], "#2B4F8E", id="grandpaBook")    # on the floor in front of his chair
ach.P([0.8, 0.8, 0.8], [0, 0.9, 2.3], "#1A1A1A", shape="cylinder")         # his hat
ach.P([1.3, 0.08, 1.3], [0, 0.5, 2.3], "#1A1A1A", shape="cylinder")
ach.P([0.12, 3.0, 0.12], [1.95, 1.5, 0.8], "#6B4226", rot=0.0)               # cane
ach.P([0.9, 0.12, 0.12], [1.6, 3.0, 0.8], "#6B4226")
tbl = Fr(4 * D, 57.2, 0)
tbl.P([1.6, 0.15, 1.6], [0, 2.4, 0], DEAD_WOOD, shape="cylinder")
tbl.P([0.25, 2.4, 0.25], [0, 1.2, 0], DEAD_WOOD)
tbl.P([1.2, 0.4, 0.9], [0, 0.2, 1.6], "#B8642B")                              # grandma's book on the floor, with her knitting
tbl.P([0.6, 0.6, 0.6], [0.45, 0.7, 1.8], "#C0395B", shape="sphere")
tbl.P([0.05, 1.1, 0.05], [0.1, 0.6, 1.5], "#C9C9C9", rotZ=1.2)
# a shaft of pale light from far above
P([7, 60, 7], [0, 30, 0], "#000", glow="#FFE6B0", alpha=0.05, shape="cylinder", noShadow=True, noCollide=True)
# the book that explains everything: lying open on a white round table, in a beam of light from far above
fl = Fr(30 * D, 54.6, 0)
fl.P([4.8, 0.25, 4.8], [0, 3.0, 0], "#F4F2EE", shape="cylinder")                    # white round table top
fl.P([4.9, 0.12, 4.9], [0, 2.84, 0], "#DAD6CE", shape="cylinder")
fl.P([0.7, 2.8, 0.7], [0, 1.45, 0], "#ECE8E0", shape="cylinder")                    # pedestal
fl.P([2.4, 0.22, 2.4], [0, 0.11, 0], "#DAD6CE", shape="cylinder")
fl.P([4.1, 0.1, 2.7], [0, 3.18, 0], "#4A2A18")                                     # leather cover, lying open
for sx in (-1, 1):
    fl.P([1.9, 0.1, 2.5], [sx * 0.98, 3.25, 0], "#F7F2E4")                         # pages
fl.P([0.1, 0.12, 2.5], [0, 3.27, 0], "#B89A6A")                                    # the crease
PAGE_INK = {"color": "#111111", "font": "italic 700 {px}px Georgia, 'DejaVu Serif', serif", "align": "left", "res": 512, "scale": 0.82}
LEFT_PAGE = ("HOW THE LIBRARY WORKS\n\n1. Never make a sound.\n2. There is one Librarian.\n    She can teleport anywhere.\n"
             "3. Make a noise and hear\n    \"Shhh\": POOF, a book.\n4. Anyone can say \"Shhh\".")
RIGHT_PAGE = ("5. Every book holds a whole\n    life, from the day of birth.\n6. When people die,\n    they become books too.\n\n"
              "7. To bring someone back,\n    read their book\n    OUT LOUD, start to finish.")
for sx, txt in ((-1, LEFT_PAGE), (1, RIGHT_PAGE)):                                 # black ink, small, lying on the pages (top edge away from the reader)
    fl.P([1.75, 2.3, 0.02], [sx * 0.98, 3.31, 0], "#000", text={"str": txt, **PAGE_INK}, rotX=round(-PI / 2, 4), show=["L30@found-0.2", 999])
fl.P([2.0, 40, 2.0], [0, 23.3, 0], "#000", glow="#FFF4D6", alpha=0.11, shape="cylinder", noShadow=True, noCollide=True)   # the beam of light
fl.P([5.2, 0.04, 5.2], [0, 3.14, 0], "#000", glow="#FFF6E0", alpha=0.12, shape="cylinder", noShadow=True, noCollide=True)  # its pool on the table
for q in range(14):                                                                # books lying flat around the table
    a_, r_ = rng.uniform(0, 2 * PI), rng.uniform(2.9, 4.6)
    if r_ * math.cos(a_) > 1.6 and abs(r_ * math.sin(a_)) < 1.6:
        continue                                                                   # keep Benny's spot clear
    fl.P([1.3, 0.36, 0.95], [r_ * math.sin(a_), 0.18, r_ * math.cos(a_)], rng.choice(BOOKS), rot=rng.uniform(-PI, PI), noCollide=True)
# some books float: they drift slowly up and down and turn (only while Benny is down here)
for j in range(34):
    deg_, r_ = rng.uniform(-40, 50), rng.uniform(20, 58)
    if r_ > R_IN - 0.5 and abs(r_ - 51.8) < 2.5:
        r_ += 4.0 if r_ > 51.8 else -4.0                                           # not in Benny's way
    y0, ph, amp = rng.uniform(2.5, 11.0), rng.uniform(0, 2 * PI), rng.uniform(0.25, 0.6)
    p0 = at(deg_, r_)
    rz = round(rng.uniform(-0.5, 0.5), 3)
    col = rng.choice(BOOKS)
    glow_ = ["#FFD27A", "#7FE8FF", "#D49CFF"][j % 3] if j % 5 == 0 else None
    keys_ = []
    for q in range(0, 46):
        tq = 0.45 * q
        keys_.append({"t": shift("L26-0.05", tq), "pos": [round(p0[0] + OFF[0], 3), round(y0 + amp * math.sin(ph + tq * 1.3) + OFF[1], 3), round(p0[2] + OFF[2], 3)],
                      "rotY": round(ph + 0.35 * tq, 3), "ease": "linear"})
    P([rng.uniform(1.0, 1.4), 0.34, rng.uniform(0.8, 1.0)], [p0[0], y0, p0[2]], "#000" if glow_ else col, glow=glow_, rotZ=rz,
      id=f"float{j}", keys=keys_, noCollide=True, noShadow=True)
OFF[0] = 0.0
flw = lambda lx, ly, lz: W(fl.w(lx, ly, lz))
lights.append({"pos": flw(0, 9.0, 0), "color": "#FFF2D8", "intensity": 1.0, "range": 9})   # the light on the white table
for deg in (-20, 0, 18):
    lights.append({"pos": at1(deg, 50, 7), "color": "#C8B8FF", "intensity": 0.5, "range": 16})
BEN_LECT = at1(30, 50.5)

# ---------------------------------------------------------------- characters
SKIN = "#CC8E69"
def T(torso, legs=None, head=SKIN):
    return {"torso": torso, "head": head, "arms": SKIN, **({"legs": legs} if legs else {})}

def C(colors=None, pos=(0, 0, 0), yaw=0.0, **kw):
    d = {"position": [round(v, 3) for v in pos], "rotationY": round(yaw, 4)}
    if colors:
        d["colors"] = colors
    d.update(kw)
    return d

def yc(p):
    return yaw_center(math.atan2(p[0], p[2]))

def yout(p):                     # facing the outer wall
    return math.atan2(p[0], p[2])

chars = {
    "me": C(pos=ME0, yaw=yc(ME0), bob=False, voice={"exaggeration": 0.5, "cfg_weight": 0.5}),
    "benny": C(T("#E67E22", "#2B3A55"), pos=BEN0, yaw=yc(BEN0), scale=0.72, accessories=["redCap"],
               grow=[{"t": "L25", "scale": 0.72}, {"t": "L25@Benny-0.02", "scale": 0.84}, {"t": "L25@Benny", "scale": 1.0}],
               outfit="hoodie", outfitColor="#F07A1A", outfitFrom="L25@Benny"),      # grown up: an orange hoodie
    "librarian": C({"torso": "#2B2233", "legs": "#2B2233", "arms": "#3B2F45", "head": SKIN}, pos=LIB_A, yaw=yaw_to(LIB_A, LIB_B),
                   scale=1.75, body="female", accessories=["bunHair", "roundGlasses"]),
    "baker": C(T("#F2F2F2", "#5A4632"), pos=BAKER, yaw=yc(BAKER), accessories=["shortHair"]),
    "barber": C(T("#2F5D8C", "#2B2B2B"), pos=BARBER, yaw=yc(BARBER), accessories=["glasses"]),
    "owner": C(T("#3E8E3A", "#3B3B6D"), pos=OWNER, yaw=yaw_to(OWNER, DOG), body="female", accessories=["longHair"]),
    "party1": C(T("#E84393", "#2D3436"), pos=PARTY[0], yaw=yc(PARTY[0]), scale=0.72, body="female", accessories=["longHair"]),
    "party2": C(T("#F1C40F", "#7F8C8D"), pos=PARTY[1], yaw=yc(PARTY[1]), accessories=["topHat"]),
    "party3": C(T("#1ABC9C", "#2C3E50"), pos=PARTY[2], yaw=yc(PARTY[2])),
    "loud": C(T("#C0392B", "#34495E"), pos=LOUD, yaw=yc(LOUD)),
}
def girls(d):
    for c in d.values():
        if any(a in ("longHair", "bunHair") for a in c.get("accessories", [])):
            c["body"] = "female"

EXTRA_TORSO = ["#3A7BD5", "#8E44AD", "#16A085", "#D35400", "#7F8C8D", "#2C3E50", "#C0392B", "#27AE60", "#F39C12", "#9B59B6"]
extras = []
spots = [(0, 172), (0, 180), (0, 188), (0, 196), (0, 164), (1, 176), (1, 184), (1, 192), (-1, 178), (-1, 186), (-1, 170),
         (1, 168), (2, 180), (-2, 182), (0, 205), (0, 155), (1, 200), (-1, 160)]
for j, (k, deg) in enumerate(spots):
    p = at(deg, 46.6, k * FH)
    extras.append((f"ex{j}", p, k, deg))
    chars[f"ex{j}"] = C(T(EXTRA_TORSO[j % len(EXTRA_TORSO)], rng.choice(["#2B2B2B", "#3B3B6D", "#5A4632", "#34495E"])),
                        pos=p, yaw=yc(p), **({"scale": 0.72} if j % 5 == 3 else {}),
                        **({"accessories": [["redCap"], ["shortHair"], ["longHair"], ["topHat"], ["bunHair"]][j % 5]} if j % 3 == 0 else {}))
near = [("nx0", 1, -14), ("nx1", 1, 12), ("nx2", -1, -8), ("nx3", -1, 16), ("nx4", 0, -16), ("nx5", 0, -24)]
for j, (nid, k, deg) in enumerate(near):
    p = at(deg, 53.3 if nid == "nx5" else 52.0, k * FH)
    chars[nid] = C(T(EXTRA_TORSO[(j + 3) % len(EXTRA_TORSO)], "#2B2B2B"), pos=p, yaw=round(deg * D + PI / 2, 4))
# people who got loud long ago: they come back out of their books at the end
returners = [("rx0", 0, 200.5, "L45@Poof:2"), ("rx1", 0, 159.5, "L45@Poof:3"), ("rx2", 1, 172, "L45@home-0.3"), ("rx3", -1, 191.5, "L45@home-0.2"),
             ("rx4", 1, 188, "L45@home-0.1"), ("rx5", -1, 165.5, "L45@home"), ("rx6", 2, 186, "L45@home-0.25"), ("rx7", 0, 210.5, "L45@home-0.15")]
for j, (rid, k, deg, t) in enumerate(returners):
    p = at(deg, 47.0, k * FH)
    chars[rid] = C(T(EXTRA_TORSO[(j + 5) % len(EXTRA_TORSO)], rng.choice(["#2B2B2B", "#3B3B6D", "#5A4632"])), pos=HIDE(j), yaw=yc(p),
                   **({"accessories": [["topHat"], ["longHair"], ["shortHair"], ["bunHair"]][j % 4]} if j % 2 == 0 else {}))
    poof([p[0], p[1] + 3.0, p[2]], t, size=0.9)

girls(chars)

# ---------------------------------------------------------------- moves
moves = []
def M(char, t, pos, yaw=None, ease="io"):
    m = {"char": char, "t": t, "pos": [round(v, 3) for v in pos], "ease": ease}
    if yaw is not None:
        m["yaw"] = round(yaw, 4)
    moves.append(m)

for j, (nid, k, deg) in enumerate(near):     # tiptoeing neighbours near home: each walks along the ring (nx5 the other way, clear of the cart)
    d8, R_ = (-4, 53.3) if nid == "nx5" else (8, 52.0)
    p0, p1 = at(deg, R_, k * FH), at(deg + d8, R_, k * FH)
    wy = PI / 2 if d8 > 0 else -PI / 2
    M(nid, 0, p0, deg * D + wy, "step")
    M(nid, "L2.end", p1, (deg + d8) * D + wy, "linear")
    M(nid, "L13@Squeak", p1, (deg + d8) * D + wy, "step")
    M(nid, "L14", p1, yaw_to(p1, ME0))
    M(nid, "L44-0.3", p1, yc(p1))
# the librarian: comes for the loud neighbour, poof, carries the book to the shelf, gone
M("librarian", "L6@Librarian-0.2", LIB_A, yaw_to(LIB_A, LIB_B), "step")      # she teleports in, starts walking...
M("librarian", "L6.end", LIB_M, yaw_to(LIB_A, LIB_B), "linear")
M("librarian", "L7-0.05", TELE_1, yc(TELE_1), "step")                         # 7: ...one Librarian, anywhere: across the well,
M("librarian", "L7@teleport-0.05", TELE_2, yc(TELE_2), "step")                 # up a floor,
M("librarian", "L8-0.05", LIB_B, yaw_to(LIB_A, LIB_B), "step")                 # and right next to the loud neighbour
M("librarian", "L9-0.1", LIB_B, yaw_to(LIB_B, LOUD))
M("librarian", "L10+0.7", LIB_B, yaw_to(LIB_B, LIB_SHELF9), "out")
M("librarian", "L10@shelf-0.15", LIB_SHELF9, yout(LIB_SHELF9), "linear")
M("librarian", "L11-0.05", HIDE(20), 0, "step")
# ...and later walks along the ring toward Benny
M("librarian", "L15-0.4", LIB_PATH[0], 60 * D - PI / 2, "step")
for j in range(1, len(LIB_PATH)):
    a = (60 - 10 * j) * D
    M("librarian", f"L15{-0.4 + j * 0.62:+.2f}" if j < 4 else f"L16{(j - 4) * 0.55:+.2f}", LIB_PATH[j], a - PI / 2, "linear")
M("librarian", "L16.end", LIB_END, yaw_to(LIB_END, BEN0), "out")
M("librarian", "L17@grabbed+0.3", LIB_END, yaw_to(LIB_END, ME1))
M("librarian", "L20+0.1", LIB_CATCH, yaw_to(LIB_CATCH, ME1), "out")
M("librarian", "L21-0.05", HIDE(20), 0, "step")
# ...she finds Benny reading, walks up and yells STOP: poof, a book; she's back when Benny reads her
M("librarian", "L33@Reading-0.05", LIB_WARN, yaw_to(LIB_WARN, at(50, 56)), "step")     # 32: what happens to anyone who reads out loud
M("librarian", "L34-0.05", HIDE(20), 0, "step")
M("librarian", "L37-0.3", LIB_IN, yaw_to(LIB_IN, LIB_YELL), "step")
M("librarian", "L37.end", LIB_YELL, yaw_to(LIB_YELL, BEN_SHELF), "linear")
M("librarian", "L38@stomped-0.1", LIB_YELL, yaw_to(LIB_YELL, LIB_TRIP))
M("librarian", "L38@tripped", LIB_TRIP, yaw_to(LIB_YELL, LIB_TRIP), "linear")
M("librarian", "L41+0.02", HIDE(20), 0, "step")
# every time she appears or vanishes, she teleports
for t_, p_ in (("L6@Librarian-0.2", LIB_A), ("L7-0.05", LIB_M), ("L7-0.05", TELE_1), ("L7@teleport-0.05", TELE_1), ("L7@teleport-0.05", TELE_2),
               ("L8-0.05", TELE_2), ("L8-0.05", LIB_B), ("L11-0.05", LIB_SHELF9), ("L15-0.4", LIB_PATH[0]), ("L21-0.05", LIB_CATCH),
               ("L33@Reading-0.05", LIB_WARN), ("L34-0.05", LIB_WARN), ("L37-0.3", LIB_IN)):
    tele(p_, t_)
# the loud neighbour: a book from L9 until the first Poof of the ending, then out again in front of the shelf
M("loud", "L10+0.02", HIDE(21), 0, "step")
LOUD_BACK = at(95.5, 53.4)
M("loud", "L45@Poof", LOUD_BACK, yc(LOUD_BACK), "step")
poof([LOUD_BACK[0], 3.0, LOUD_BACK[2]], "L45@Poof")
# returners pop out of their books
for j, (rid, k, deg, t) in enumerate(returners):
    M(rid, t, at(deg, 47.0, k * FH), yc(at(deg, 47.0, k * FH)), "step")
# everyone on our floor turns to stare at us, then back to the well to read
for cid, p in (("baker", BAKER), ("barber", BARBER), ("owner", OWNER), ("party1", PARTY[0]), ("party2", PARTY[1]), ("party3", PARTY[2])):
    M(cid, "L13@Squeak", p, yc(p) if cid != "owner" else yaw_to(OWNER, DOG), "step")
    M(cid, "L14-0.1", p, yaw_to(p, ME0))
    M(cid, "L44-0.3", p, yc(p))
for cid, p, k, deg in extras:
    M(cid, "L13@Squeak", p, yc(p), "step")
    M(cid, "L14-0.1", p, yaw_to(p, ME0))
    M(cid, "L44-0.3", p, yc(p))
# me: step toward Benny to grab the balloon; a book from L18; back out in front of Benny at L24
M("me", "L17@grabbed-0.2", ME0, yc(ME0))
M("me", "L17@grabbed+0.2", ME1, yc(ME1))
M("me", "L18", ME1, yaw_to(ME1, LIB_END))
M("me", "L20+0.02", HIDE(22), 0, "step")
M("me", "L43", ME_BACK, yaw_to(ME_BACK, BEN_SHELF), "step")
M("me", "L44-0.2", ME_BACK, yc(ME_BACK))
# Benny
M("benny", "L15.end", BEN0, yc(BEN0), "step")
M("benny", "L16", BEN0, yaw_to(BEN0, LIB_END))
M("benny", "L21-0.05", BEN_SHELF, yout(BEN_SHELF), "step")
# 21: the quietest person in the library: tiptoeing past the neighbours
M("benny", "L22@quietest-0.05", BEN_TIP0, yaw_to(BEN_TIP0, BEN_TIP1), "step")
M("benny", "L22.end+0.1", BEN_TIP1, yaw_to(BEN_TIP0, BEN_TIP1), "linear")
# 22-23: shelf after shelf, floor after floor (each cut is somewhere else)
M("benny", "L23-0.05", SH1, yout(SH1), "step")
M("benny", "L23@learn-0.05", SH2, yout(SH2), "step")
M("benny", "L24-0.05", BEN_F1, yaw_to(BEN_F1, BEN_F1b), "step")
M("benny", "L24@floor:2-0.3", BEN_F1b, yaw_to(BEN_F1, BEN_F1b), "linear")
M("benny", "L24@floor:2-0.05", SH3, yout(SH3), "step")
M("benny", "L24@reading-0.05", SH4, yout(SH4), "step")
M("benny", "L25-0.05", BEN_READ, yc(BEN_READ), "step")
# floor 1: walk in, past the empty houses, to the armchair, through the books, to the oldest rule book
F1P = [at1(d, r) for d, r in STORY_PATH]
M("benny", "L26-0.05", F1P[0], yaw_to(F1P[0], F1P[1]), "step")
M("benny", "L26.end", F1P[1], yaw_to(F1P[0], F1P[1]), "linear")
M("benny", "L27.end", F1P[2], yaw_to(F1P[1], F1P[2]), "linear")
M("benny", "L28@die", F1P[3], yaw_to(F1P[3], at1(8, 56.6)), "out")
M("benny", "L29", F1P[3], yaw_to(F1P[3], F1P[4]))
M("benny", "L29.end", F1P[5], yaw_to(F1P[4], F1P[5]), "linear")
M("benny", "L30", BEN_LECT, yout(BEN_LECT), "io")
M("benny", "L34-0.05", TIE_A, yc(TIE_A), "step")                 # 33: ties one end at the railing...
M("benny", "L34@tied-0.05", TIE_B, yout(TIE_B), "step")             # ...and the other by the bakery
M("benny", "L35-0.05", BEN_SHELF, yc(BEN_SHELF), "step")
M("benny", "L39", BEN_SHELF, yaw_to(BEN_SHELF, BEN_SHH))           # 38-40: walks over to her and says Shhh
M("benny", "L40@down", BEN_SHH, yaw_to(BEN_SHH, LIB_BODY), "io")
M("benny", "L42-0.05", BEN_SHELF, yc(BEN_SHELF), "step")
M("benny", "L43@back", BEN_SHELF, yaw_to(BEN_SHELF, ME_BACK))
M("benny", "L44-0.2", BEN_SHELF, yc(BEN_SHELF))

# ---------------------------------------------------------------- actions and faces
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})
def FM(char, eyes, mouth, start, end):      # mixed face: one face's eyes with another's mouth (assets/faces/eyes, mouths)
    acts.append({"char": char, "eyes": eyes, "mouth": mouth, "start": start, "end": end})

for nid, *_ in near:
    A(nid, "tiptoe", 0, "L2.end", 0.1)
A("me", "shush", "L1@nobody-0.2", "L1.end+0.2")
F("me", "smug", "L1@nobody", "L1.end")
A("baker", "point", "L4@soft", "L4.end")
F("baker", "happy", "L4", "L4.end")
A("owner", "laugh", "L5@sign", "L5.end+0.2")
A("loud", "laugh", "L6-0.3", "L8@tall")
F("loud", "laugh", "L6-0.3", "L8")
A("loud", "scared", "L8@tall", "L10")
F("loud", "scared", "L8", "L10")
A("librarian", "walk", "L6@Librarian-0.2", "L6.end", 0.15)
A("librarian", "shush", "L9-0.15", "L9.end+0.3", 0.12)
F("librarian", "angry", "L9-0.1", "L10")
F("librarian", "smug", "L8", "L9-0.1")
FM("librarian", "evil", "smile", "L7", "L8")                   # 7: anywhere she wants
A("librarian", "carry", "L10+0.5", "L10@shelf-0.15", 0.15)
A("librarian", "walk", "L10+0.7", "L10@shelf-0.15", 0.1)
A("librarian", "shelve", "L10@shelf-0.15", "L11", 0.15)
F("librarian", "smug", "L10", "L11")
A("me", "think", "L11@quietest", "L11.end")
F("me", "smug", "L11@quietest", "L11.end")
A("benny", "jump", "L12@Benny", "L12@Benny+0.55", 0.05)
A("benny", "jump", "L12@much", "L12.end+0.3", 0.05)
F("benny", "laugh", "L12", "L13")
A("benny", "holdUp", "L13-0.2", "L13@squeezed", 0.15)
F("benny", "happy", "L13", "L13@squeezed")
A("benny", "hug", "L13@squeezed", "L17@grabbed+0.1", 0.12)
F("benny", "evil", "L13@squeezed", "L14")
F("benny", "nervous", "L14", "L16")
A("me", "shocked", "L13@Squeak", "L14.end", 0.1)
F("me", "shocked", "L13@Squeak", "L15")
for cid in ("baker", "barber", "owner", "party1", "party2", "party3"):
    A(cid, "shocked", "L13@Squeak+0.1", "L15", 0.15)
    F(cid, "shocked", "L13@Squeak+0.1", "L15")
for cid, *_ in extras:
    A(cid, "shocked", "L13@Squeak+0.2", "L15", 0.2)
A("librarian", "walk", "L15-0.4", "L16.end", 0.15)
F("librarian", "angry", "L15", "L20")
A("benny", "scared", "L17@grabbed+0.1", "L21-0.05", 0.15)
F("benny", "scared", "L16", "L20")
A("me", "hug", "L17@grabbed+0.1", "L18@Bang+0.05", 0.12)
F("me", "angry", "L17@grabbed", "L18@Bang")
A("me", "shocked", "L18@Bang", "L20", 0.05)
F("me", "shocked", "L18@Bang", "L20")
A("librarian", "shocked", "L18@Bang", "L19-0.1", 0.05)
A("librarian", "shush", "L19-0.1", "L19.end+0.2", 0.1)             # 18: Shhh. (at me)
FM("librarian", "angry", "smug", "L19-0.1", "L20")                # angry eyes, a smug little mouth
A("librarian", "carry", "L21-0.45", "L21", 0.15)
F("librarian", "evil", "L20", "L21")
F("benny", "crying", "L20", "L22@quietest")
A("benny", "sad", "L21-0.05", "L22", 0.2)
A("benny", "reachUp", "L22-0.05", "L22+0.4", 0.12)                 # 22: takes my book off the shelf...
A("benny", "carry", "L22+0.4", "L22+0.8", 0.12)
A("benny", "hug", "L22+0.8", "L22@quietest", 0.15)                 # ...into his backpack, hugging the straps
A("benny", "tiptoe", "L22@quietest-0.05", "L23-0.05", 0.1)        # 21: the quietest person in the library
FM("benny", "nervous", "sad", "L22@quietest", "L23")
A("benny", "scanShelf", "L23-0.05", "L23@learn-0.05", 0.1)         # 22: looking up the shelves for the answer
FM("benny", "happy", "sad", "L23", "L23@learn")
A("benny", "reachUp", "L23@learn-0.05", "L23@learn+0.45", 0.1)           # pulls a book down and looks at it
A("benny", "carry", "L23@learn+0.45", "L24-0.05", 0.15)
F("benny", "shocked", "L23@learn", "L24")
A("benny", "walkCarry", "L24-0.05", "L24@floor:2-0.05", 0.1)       # 23: floor -1, a stack in his arms
FM("benny", "angry", "sad", "L24", "L24@floor:2")
A("benny", "scanShelf", "L24@floor:2-0.05", "L24@reading-0.05", 0.1)   # floor +1, scanning a shelf
FM("benny", "shocked", "smile", "L24@floor:2", "L24@reading")
A("benny", "reachUp", "L24@reading-0.05", "L24@reading+0.5", 0.1)    # floor -1, one more book from the top
A("benny", "carry", "L24@reading+0.5", "L25-0.05", 0.15)
F("benny", "sad", "L24@reading", "L25")
A("benny", "read", "L25-0.05", "L26-0.05", 0.15)                  # 24: years of reading; he grows up
F("benny", "sad", "L25", "L25@Benny")
FM("benny", "angry", "smile", "L25@Benny", "L26")                 # grown up and determined
A("benny", "walk", "L26-0.05", "L27.end", 0.15)
A("benny", "walk", "L27.end", "L28@die", 0.15)
A("benny", "sad", "L28@die", "L29", 0.2)
F("benny", "scared", "L26", "L29")
A("benny", "walk", "L29", "L30+0.3", 0.15)
F("benny", "shocked", "L29", "L29.end")
A("benny", "think", "L30", "L30@found", 0.15)
A("benny", "shocked", "L30@found", "L32.end", 0.1)
F("benny", "shocked", "L30@found", "L32@loud")
F("benny", "happy", "L32@loud", "L33")
A("benny", "think", "L33", "L34-0.05", 0.15)                       # 32: so that's why nobody ever tried
FM("benny", "nervous", "scared", "L33", "L34")
A("librarian", "shush", "L33@Reading", "L34-0.05", 0.12)
FM("librarian", "evil", "angry", "L33@Reading", "L34")
A("benny", "tie", "L34-0.05", "L35-0.05", 0.15)                    # 33: tying the string, one end then the other
FM("benny", "evil", "smile", "L34", "L35")
A("benny", "readAloud", "L35", "L39", 0.15)                        # 34: reading my book OUT LOUD
FM("benny", "angry", "laugh", "L35", "L36")
FM("benny", "happy", "laugh", "L36", "L37")
FM("benny", "smug", "laugh", "L37", "L39")                        # he knows she's coming
A("benny", "walk", "L39", "L40@down", 0.12)                        # 38-40: he walks over to her...
F("benny", "shocked", "L39", "L40")
A("benny", "shush", "L40@down", "L41.end", 0.12)                   # ...and says Shhh
FM("benny", "angry", "smile", "L40", "L42")
A("benny", "readAloud", "L42-0.05", "L43@back", 0.15)             # 41: my very last page, out loud
FM("benny", "happy", "laugh", "L42", "L43@back")
A("librarian", "walk", "L37-0.3", "L37.end", 0.15)
F("librarian", "angry", "L37", "L38@tripped")
A("librarian", "walk", "L38@stomped-0.1", "L38@tripped", 0.1)
A("librarian", "faceplant", "L38@tripped", "L41+0.05", 0.04)
F("librarian", "shocked", "L38@tripped", "L40@Shhh")
FM("librarian", "shocked", "crying", "L40@Shhh", "L41+0.05")       # the Shhh is for her
A("benny", "readAloud", "L44-0.05", "L47@loudest", 0.15)
F("benny", "happy", "L44", "L47@loudest")
A("me", "read", "L44-0.05", "L47@loudest", 0.15)
A("benny", "cheer", "L43@back", "L44-0.2", 0.1)
F("benny", "crying", "L43@back", "L44")
A("me", "hug", "L43@back-0.1", "L44-0.2", 0.1)
F("me", "happy", "L43", "L47.end+2")
# the whole library reads out loud
readers = ["baker", "barber", "owner", "party1", "party2", "party3"] + [n for n, *_ in near] + [c for c, *_ in extras]
for j, cid in enumerate(readers):
    bid = f"rb{j}"
    open_book(bid, rng.choice(BOOKS), show=["L44-0.3", "L47@loudest"], hold=[held(cid, "L44-0.3", "L47@loudest", HOLD_BOOK)])
    A(cid, "readAloud", "L44-0.3", "L47@loudest", 0.15)
    if cid not in ("me", "benny"):
        F(cid, "laugh", "L44-0.3", "L47.end+2")
for cid, p, k, deg in extras[:10]:
    sparks([p[0] * 0.97, p[1] + 3.6, p[2] * 0.97], "L44", "L47.end+2", 4, cid, 0.3)
for cid, p in (("baker", BAKER), ("party2", PARTY[1]), ("barber", BARBER)):
    sparks([p[0] * 0.97, 3.6, p[2] * 0.97], "L44", "L47.end+2", 5, cid, 0.3)
sparks([BEN_SHELF[0] * 0.975, 3.0, BEN_SHELF[2] * 0.975], "L44", "L47.end+2", 5, "ben2", 0.3)
for cid, *_ in returners:
    A(cid, "cheer", "L45@home", "L47.end+2", 0.1)
    F(cid, "laugh", "L45@home", "L47.end+2")
A("loud", "cheer", "L45@Poof+0.1", "L47.end+2", 0.1)
F("loud", "happy", "L45@Poof", "L47.end+2")
for cid in readers + ["me", "benny"]:
    A(cid, "cheer", "L47@loudest", "L47.end+2", 0.1)
F("benny", "laugh", "L47@loudest", "L47.end+2")
F("me", "laugh", "L47@loudest", "L47.end+2")
# confetti all down the well
for j in range(110):
    a, r = rng.uniform(0, 2 * PI), rng.uniform(4, 40)
    t0 = f"L47@loudest{rng.uniform(-0.1, 1.0):+.2f}"
    P([0.5, 0.06, 0.32], [r * math.sin(a), rng.uniform(8, 40), r * math.cos(a)], "#000", glow=rng.choice(NEON + ["#FFE36B", "#7CFF6B"]),
      show=[t0, 999], fall={"t": t0, "g": 2.0, "spin": rng.uniform(2, 5)}, noShadow=True, noCollide=True)

# ---------------------------------------------------------------- dialogue, shots and framing
def cam(pos, target, fov=48, endPos=None, endTarget=None, **kw):
    d = {"pos": [round(v, 3) for v in pos], "target": [round(v, 3) for v in target], "fov": fov}
    if endPos:
        d["endPos"] = [round(v, 3) for v in endPos]
    if endTarget:
        d["endTarget"] = [round(v, 3) for v in endTarget]
    d.update(kw)
    return d

E = None   # "no options" for a shot that keeps the auto camera


def face_cam(p, yaw, dist, head_y, fov, side=0.3, up=0.3, push=0.12, **kw):
    """a hand-placed close-up in front of a face: p = feet position, yaw = where the character faces"""
    a = yaw + side
    pos = [p[0] + math.sin(a) * dist, head_y + up, p[2] + math.cos(a) * dist]
    tgt = [p[0], head_y, p[2]]
    return cam(pos, tgt, fov, endPos=[pos[k] + (tgt[k] - pos[k]) * push for k in range(3)], **kw)




LIB_HEAD, BEN_HEAD, BEN_HEAD2 = 8.0, 3.35, 4.6     # Benny's head: a kid, then grown up
SNAP = {"amp": 0.45, "dur": 0.7}
LB = book_c = [LB_SHELF[0], LB_SHELF[1], LB_SHELF[2]]
L = [
    # 0 In this world, everyone lives inside one giant round library.
    (["establish", "establish"], [[0, 2, 52], [0, 2, 52]], [
        cam([-17, 8, -34], [0, -1, 46], 64, endPos=[-12, 6.5, -20], endTarget=[0, 0, 50]),
        cam(at(-30, 46.8, 7), at(4, 53, 3), 56, endPos=at(-24, 47.2, 6.5), endTarget=at(8, 53, 3))], None),
    # 1 And nobody is allowed to make a single sound.
    (["establish", "close"], ["quiet", "me"], [cam([4, 15, 4], at(180, 56, 17.9), 40, endPos=[3, 15.5, -8], endTarget=at(180, 56, 17.9)), E], ["quiet"]),
    # 2 The floors go on forever, and nobody has seen the bottom.
    (["establish", "establish"], [[0, -60, 0], [0, 60, 0]], [
        cam(at(0, 38, 9), [0, -90, -30], 66, endPos=at(0, 36, 7), endTarget=[0, -100, -28]),
        cam(at(180, 40, -6), [0, 90, 10], 64, endPos=at(180, 38, -7), endTarget=[0, 95, 12])], None),
    # 3 Every floor is a ring of houses, shops, even a school.
    (["establish", "establish"], [[0, 0, 0], [0, 0, 0]], [
        cam(at(-12, 45.5, 6.5), at(14, 59, 6), 58, endPos=at(4, 45.5, 6.5), endTarget=at(30, 59, 6)),
        cam(at(110, 38, 5.5), at(110, 60, 7), 50, endPos=at(110, 41, 5.8), endTarget=at(110, 60, 7.2))], None),
    # 4 The bakery only sells soft bread, because crusts crunch.
    (["medium", "close"], ["baker", "bread"], [cam(at(14, 39, 7.0), at(20, 56, 4.6), 46, endPos=at(14.5, 41, 6.8)),
                                               cam(at(15.5, 49, 5.2), at(20, 54, 4.0), 44, endPos=at(16.5, 50.5, 5.0))], ["baker", "bread"]),
    # 5 Dogs are trained to bark in sign language.
    (["low", "medium"], ["dog", "owner"], [cam(at(43, 46.5, 2.0), [DOG[0], 2.0, DOG[2]], 48, endPos=at(43.6, 47.6, 2.0)), E], ["dog"]),
    # 6 Because if anyone gets loud, the Librarian comes.
    (["medium", "wide"], ["loud", "librarian"], [E, cam(at(90, 47.5, 5.5), at(118, 50.2, 5.0), 50, endPos=at(91, 47.8, 5.5), endTarget=at(110, 50.4, 5.0))], ["loud"]),
    # 7 one Librarian, but she teleports anywhere: across the well, then a floor up
    (["medium", "medium"], ["librarian", "librarian"], [
        cam(at(182.5, 46.0, 5.6), [TELE_1[0], 5.6, TELE_1[2]], 54, endPos=at(183.0, 46.6, 5.6)),
        cam(at(148.0, 46.2, FH + 5.6), [TELE_2[0], FH + 5.6, TELE_2[2]], 54, endPos=at(147.4, 46.6, FH + 5.6), _at="teleport")], None),
    # 7 She's nine feet tall, and she only says one word.
    (["low", "two"], ["librarian", "librarian"], [cam(at(95, 49, 1.3), [LIB_B[0], 6.0, LIB_B[2]], 60, endPos=at(96, 49.3, 1.3), endTarget=[LIB_B[0], 6.3, LIB_B[2]]),
                                                 cam(at(98.5, 57.0, 5.8), [LIB_B[0], 6.4, LIB_B[2]], 56, endPos=at(98.8, 56.6, 5.8))], None),
    # 8 Shhh.
    (["face"], ["librarian"], [face_cam(LIB_B, yaw_to(LIB_B, LOUD), 9.0, LIB_HEAD - 0.6, 38, side=0.3, up=-0.4, shake=3)], None),
    # 9 Poof. You become a book of your whole life, on her shelf forever.
    (["medium", "wide"], ["loud", "librarian"], [
        cam(at(100, 45.8, 4.2), [LOUD[0], 3.4, LOUD[2]], 50, endPos=at(100, 46.6, 4.3), endTarget=[LOUD[0], 3.8, LOUD[2]], snap=SNAP),
        cam(at(80, 50.5, 7.4), [LB_SHELF[0] * 0.98, 6.6, LB_SHELF[2] * 0.98], 54, endPos=at(81, 50.8, 7.3))], ["loudBook"]),
    # 10 Me? I'm the quietest kid on floor four thousand and twelve.
    (["close", "establish"], ["me", "floorNum"], [E, cam(at(-6, 31, 6.5), at(0, 58, 8.5), 56, endPos=at(-5, 34, 6.5), endTarget=at(0, 58, 9))], ["floorNum", "me"]),
    # 11 My little brother Benny? Not so much.
    (["medium", "two"], ["benny", "benny"], [E, E], ["benny"]),
    # 12 This morning, he squeezed a balloon. Squeak.
    (["low", "face"], ["benny", "benny"], [E, face_cam(BEN0, yc(BEN0), 6.0, BEN_HEAD - 0.6, 46, side=0.5, up=2.6)], ["balloon"]),
    # 13 Every floor froze. Everyone stared at us.
    (["establish", "medium"], [[0, 0, -46], "party2"], [cam(at(0, 58.5, 6.6), at(180, 46, 2.0), 34, endPos=at(0, 57.5, 6.5), endTarget=at(180, 46, 2.4)), E], None),
    # 14 Then, footsteps. Tap. Tap. Tap.
    (["low", "side", "face"], ["librarian", "librarian", "benny"], [
        cam(at(36, 46.5, 1.4), at(52, 49.6, 5.0), 54, endPos=at(37, 46.8, 1.4)),
        cam(at(16, 47.5, 4.5), at(36, 49.8, 4.6), 50, endPos=at(17, 47.7, 4.5), endTarget=at(32, 49.8, 4.6)),
        face_cam(BEN0, yc(BEN0) - 0.5, 5.2, BEN_HEAD, 40, side=0.0, up=0.2)], None),
    # 15 She was walking straight toward Benny.
    (["two", "face"], ["librarian", "benny"], [cam(at(-16, 46.5, 4.6), at(2, 52, 4.2), 50, endPos=at(-14, 47, 4.6)),
                                         face_cam(BEN0, yaw_to(BEN0, LIB_END), 5.2, BEN_HEAD, 40, side=0.35, up=0.2)], None),
    # 16 So I grabbed the balloon and hugged it hard.
    (["medium", "close"], ["me", "me"], [E, face_cam(ME1, yc(ME1), 8.0, 3.4, 46, side=-0.75, up=1.8)], ["balloon"]),
    # 17 Bang!
    (["close"], ["me"], [{"shake": 4, "snap": {"amp": 1.0, "dur": 0.9}}], ["bang"]),
    # 18 Shhh.
    (["face"], ["librarian"], [face_cam(LIB_END, yaw_to(LIB_END, ME1), 12.5, LIB_HEAD - 0.4, 40, side=-0.3, up=-0.8, shake=3)], None),
    # 19 Poof. The bang was mine, so I became a little yellow book.
    (["close", "low"], ["me", "librarian"], [
        cam(mix(ME1, [0, 0, 0], 0.13)[:1] + [3.6] + mix(ME1, [0, 0, 0], 0.13)[2:], [ME1[0], 3.4, ME1[2]], 50, snap=SNAP),
        cam(mix(LIB_CATCH, ME1, 1.9)[:1] + [3.4] + mix(LIB_CATCH, ME1, 1.9)[2:], [mix(ME1, LIB_CATCH, 0.4)[0], 5.6, mix(ME1, LIB_CATCH, 0.4)[2]], 62,
            endPos=mix(LIB_CATCH, ME1, 1.75)[:1] + [3.5] + mix(LIB_CATCH, ME1, 1.75)[2:])], ["myBook"]),
    # 20 Benny didn't make a sound.
    (["face", "two"], ["benny", "benny"], [
        face_cam(BEN_SHELF, yout(BEN_SHELF), 2.6, BEN_HEAD - 0.4, 46, side=0.2, up=-0.5, push=0.1),
        cam(mix(BEN_SHELF, [0, 0, 0], 0.06)[:1] + [4.6] + mix(BEN_SHELF, [0, 0, 0], 0.06)[2:], [MB_SHELF[0], 3.6, MB_SHELF[2]], 44,
            endPos=mix(BEN_SHELF, [0, 0, 0], 0.05)[:1] + [4.6] + mix(BEN_SHELF, [0, 0, 0], 0.05)[2:])], ["myBook"]),
    # 21 From that day, Benny was the quietest person in the whole library.
    (["two", "medium"], ["benny", "benny"], [
        cam(at(10.6, 50.0, 2.8), mix([BEN_SHELF[0], 2.6, BEN_SHELF[2]], [MB_SHELF[0], 4.0, MB_SHELF[2]], 0.5), 50, endPos=at(10.9, 50.6, 2.8)),
        cam(at(-28.0, 49.4, 3.2), [BEN_TIP0[0], 2.2, BEN_TIP0[2]], 46, endTarget=[BEN_TIP1[0], 2.2, BEN_TIP1[2]], _at="quietest")], None),
    # 22 He wanted me back, so he read book after book.
    (["low", "side"], ["benny", "benny"], [
        cam(at(255.4, 49.6, 1.0), [SH1[0], 5.2, SH1[2]], 58, endPos=at(255.8, 50.2, 1.0), endTarget=[SH1[0], 6.0, SH1[2]]),
        cam(at(307.6, 49.8, 3.4), [SH2[0], 3.6, SH2[2]], 52, endPos=at(307.2, 50.2, 3.5), _at="learn")], None),
    # 23 Book after book, after book, on almost every floor.
    (["wide", "side", "low"], ["benny", "benny", "benny"], [
        cam(at(321.5, 50.0, -FH + 3.2), [BEN_F1[0], -FH + 2.6, BEN_F1[2]], 50, endTarget=[BEN_F1b[0], -FH + 2.6, BEN_F1b[2]]),
        cam(at(325.8, 49.4, FH + 3.2), [SH3[0], FH + 4.0, SH3[2]], 52, endPos=at(326.2, 49.8, FH + 3.2), _at="floor:2"),
        cam(at(237.2, 48.8, -FH + 0.9), [SH4[0], -FH + 6.0, SH4[2]], 60, endPos=at(237.5, 49.2, -FH + 0.9), _at="reading")], None),
    # 24 Years went by, and Benny grew up.
    (["medium", "medium"], ["benny", "benny"], [
        cam(at(280, 44.5, 6.0), [BEN_READ[0], 2.0, BEN_READ[2]], 52, endPos=at(280, 45.3, 6.2), endTarget=[BEN_READ[0], 2.4, BEN_READ[2]]),
        face_cam(BEN_READ, yc(BEN_READ), 8.0, 3.6, 46, side=0.45, up=1.0, _at="Benny")], None),
    # 25 Then he reached floor one, the very bottom.
    (["establish", "establish"], ["benny", "floor1"], [
        cam(at1(-62, 40, 15), at1(-20, 52, 1.5), 52, endPos=at1(-58, 40, 13), endTarget=at1(-14, 52, 1.5)),
        cam(at1(-4, 46.5, 3.2), at1(-12, 57, 8.0), 60, endPos=at1(-5, 46.8, 3.4))], ["floor1"]),
    # 26 Nobody lives there anymore.
    (["side"], ["benny"], [E], None),
    # 27 Because when people die here, they turn into books too.
    (["close", "establish"], ["grandpaBook", [0, 0, 0]], [
        cam(W(ach.w(-1.2, 4.2, 6.4)), W(ach.w(0, 0.5, 2.3)), 46, endPos=W(ach.w(-1.0, 3.9, 5.9))),
        cam(at1(2, 47, 6.5), W([0, 2.0, 0]), 62, endPos=at1(2, 47, 8.0))], ["grandpaBook"]),
    # 28 Old books, rare books, books everywhere.
    (["medium"], ["benny"], [E], None),
    # 29 There, on a white table in a beam of light, he found the book that explains everything.
    (["two", "face"], ["benny", "benny"], [
        cam(flw(-8.0, 6.0, 9.0), flw(0, 3.6, 2.0), 52, endPos=flw(-7.3, 5.8, 8.3)),
        face_cam(BEN_LECT, yout(BEN_LECT), 3.0, BEN_HEAD2, 46, side=0.2, up=0.1, _at="found")], None),
    # 30 Anyone who makes a noise becomes a book, the moment someone says Shhh to them.
    (["close", "close"], [flw(-0.98, 3.3, 0), flw(-0.98, 3.3, 0.5)], [
        cam(flw(-0.98, 6.4, 1.7), flw(-0.98, 3.3, -0.05), 42, endPos=flw(-0.98, 6.1, 1.6)),
        cam(flw(-0.98, 6.0, 1.9), flw(-0.98, 3.3, 0.2), 40, endPos=flw(-0.98, 5.8, 1.8), _at="Shhh")], None),
    # 31 And to bring a book back, you have to read it out loud.
    (["close", "face"], [flw(0.98, 3.3, 0.45), "benny"], [
        cam(flw(0.98, 6.3, 1.7), flw(0.98, 3.3, -0.05), 42, endPos=flw(0.98, 6.0, 1.6)),
        face_cam(BEN_LECT, yout(BEN_LECT), 3.0, BEN_HEAD2, 46, side=-0.25, up=0.1, _at="read")], None),
    # 32 That's why nobody ever tried. Reading out loud brings the Librarian.
    (["two", "low"], ["benny", "librarian"], [
        face_cam(BEN_LECT, yout(BEN_LECT), 4.4, BEN_HEAD2 - 0.4, 50, side=1.0, up=0.2),
        cam(at(49.6, 53.6, 1.3), [LIB_WARN[0], 6.6, LIB_WARN[2]], 60, endPos=at(49.3, 53.3, 1.3), _at="Reading")], None),
    # 33 So Benny went home, and tied a string across the walkway.
    (["close", "wide"], ["benny", "benny"], [
        cam(at(STRING_DEG + 7.6, 47.8, 3.0), [TIE_A[0], 1.3, TIE_A[2]], 50, endPos=at(STRING_DEG + 7.0, 47.6, 2.8)),
        cam(at(STRING_DEG - 1.5, 39.5, 17.0), at(STRING_DEG + 0.4, 52.0, 0.8), 50, endPos=at(STRING_DEG - 1.4, 40.5, 16.0), _at="tied")], ["trip"]),
    # 34 Then he opened my book and read it out loud, my whole life since the day I was born.
    (["medium", "close"], ["benny", "myOpen"], [
        cam([BEN_SHELF[0] * 0.9, 2.4, BEN_SHELF[2] * 0.9], [BEN_SHELF[0], 3.0, BEN_SHELF[2]], 46, endPos=[BEN_SHELF[0] * 0.92, 2.5, BEN_SHELF[2] * 0.92]),
        cam(at(13.5, 57.6, 5.7), at(12.5, 54.4, 3.9), 40, endPos=at(13.4, 57.3, 5.5))], ["myOpen"]),
    # 35 My first steps. The day Benny was born.
    (["close", "close"], ["benny", "myOpen"], [
        face_cam(BEN_SHELF, yc(BEN_SHELF), 5.0, BEN_HEAD2 - 0.4, 44, side=-0.3, up=0.3),
        cam(at(11.5, 57.6, 5.7), at(12.5, 54.4, 3.9), 40, endPos=at(11.6, 57.3, 5.5))], None),
    # 36 Then the Librarian came.
    (["two", "low"], ["librarian", "librarian"], [
        cam(at(9.5, 57.0, 4.4), at(36, 50.2, 5.0), 50, endPos=at(10.0, 56.8, 4.4), endTarget=at(32, 50.4, 5.0)),
        cam(mix(LIB_YELL, BEN_SHELF, 0.45)[:1] + [1.3] + mix(LIB_YELL, BEN_SHELF, 0.45)[2:], [LIB_YELL[0], 6.4, LIB_YELL[2]], 60)], None),
    # 37 She stomped over, and tripped right over the string.
    (["low", "side"], ["librarian", "librarian"], [
        cam(mix(LIB_YELL, LIB_TRIP, 2.1)[:1] + [1.0] + mix(LIB_YELL, LIB_TRIP, 2.1)[2:], [LIB_YELL[0], 5.8, LIB_YELL[2]], 62, shake=2),
        cam(at(23.0, 39.5, 17.0), at(21.8, 49.8, 1.2), 50, _at="tripped")], ["trip"]),
    # 38 Crash!
    (["side"], ["librarian"], [cam(at(20.0, 39.5, 17.0), [LIB_BODY[0], 1.0, LIB_BODY[2]], 50, shake=4, snap={"amp": 1.0, "dur": 0.9})], None),
    # 39 Benny looked down at her, and said, Shhh.
    (["two", "face"], ["benny", "benny"], [
        cam(at(15.0, 40.0, 15.0), mix([LIB_BODY[0], 1.0, LIB_BODY[2]], [BEN_SHH[0], 3.0, BEN_SHH[2]], 0.6), 50, endPos=at(15.0, 41.0, 14.0)),
        face_cam(BEN_SHH, yaw_to(BEN_SHH, LIB_BODY), 6.0, BEN_HEAD2 - 0.2, 50, side=0.25, up=-1.6, push=0.15, shake=2, _at="Shhh")], None),
    # 40 Poof. She was a book.
    (["low"], ["libBook"], [cam(at(24.4, 47.6, 2.6), [LIB_FLOOR[0], 1.0, LIB_FLOOR[2]], 52, endPos=at(24.0, 47.8, 2.4), snap=SNAP)], ["libBook"]),
    # 41 Benny read my very last page out loud.
    (["close", "face"], ["myOpen", "benny"], [
        cam(at(13.5, 57.6, 5.7), at(12.5, 54.4, 3.9), 38, endPos=at(13.4, 57.2, 5.4)),
        face_cam(BEN_SHELF, yc(BEN_SHELF), 4.2, BEN_HEAD2 - 0.3, 44, side=0.3, up=0.0)], ["myOpen"]),
    # 42 Poof. I was back.
    (["two"], ["me"], [cam([ME_BACK[0] * 0.88 + BEN_SHELF[0] * 0.0, 3.6, ME_BACK[2] * 0.88], mix([ME_BACK[0], 3.2, ME_BACK[2]], [BEN_SHELF[0], 2.6, BEN_SHELF[2]], 0.4), 52,
                           endPos=[ME_BACK[0] * 0.9, 3.5, ME_BACK[2] * 0.9], snap=SNAP)], ["benny"]),
    # 43 Then we read every book in the library out loud, every life, start to finish.
    (["establish", "two"], [[0, 0, -46], "benny"], [
        cam(at(8, 47, 7.5), at(180, 46, 3.0), 40, endPos=at(8, 46, 7.0), endTarget=at(180, 46, 3.6)),
        cam(at(14, 50.2, 3.6), mix([BEN_SHELF[0], 2.6, BEN_SHELF[2]], [ME_BACK[0], 3.0, ME_BACK[2]], 0.5), 50, endPos=at(14, 50.8, 3.5))], None),
    # 44 Poof. Poof. Poof. Everyone came home.
    (["medium", "establish"], ["loud", [0, 0, -46]], [
        cam(at(95.5, 45.4, 4.4), [LOUD_BACK[0], 3.4, LOUD_BACK[2]], 52, endPos=at(95.5, 46.4, 4.4), snap=SNAP),
        cam(at(10, 44.5, 9.5), at(186, 46, 3.0), 44, endPos=at(10, 44.0, 10.5), endTarget=at(186, 46, 5.0))], ["loud"]),
    # 45 Everyone except the Librarian. Nobody wants to read her.
    (["close"], ["libBook"], [cam(ring(math.atan2(LIB_FLOOR[0], LIB_FLOOR[2]) - 9 * D, 50.0, 2.6), [LIB_FLOOR[0], 0.8, LIB_FLOOR[2]], 48,
                                   endPos=ring(math.atan2(LIB_FLOOR[0], LIB_FLOOR[2]) - 8 * D, 50.0, 2.3))], ["libBook"]),
    # 46 Now it's the loudest library in this world.
    (["establish", "establish"], [[0, 18, -58], [0, 0, 0]], [
        cam([3, 14, 6], at(180, 56, 17.9), 42, endPos=[2, 15, -4], endTarget=at(180, 56, 17.9)),
        cam(at(12, 40, 3), [0, -20, -10], 62, endPos=[0, 60, 2], endTarget=[0, 10, -30])], ["quiet"]),
]
assert len(L) == len(LINES), (len(L), len(LINES))

# explicit shots: each line's shots split its time evenly, each cut snapped to the nearest word start
TLP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "timeline.json")
TL = json.load(open(TLP)) if os.path.exists(TLP) else None
fresh = TL and len(TL["lines"]) == len(LINES) and all(a["text"] == b for a, b in zip(TL["lines"], LINES))
dialogue, shots_out = [], []
for i, (text, (types, focus, opts, show)) in enumerate(zip(LINES, L)):
    d = {"char": "me", "text": text, "focus": focus[0], "cut": True}
    if show:
        d["show"] = show
    dialogue.append(d)
    if not fresh:            # first pass (no voice yet): one shot per line, enough to run the TTS
        shots_out.append({"start": 0 if i == 0 else f"L{i}", "type": "wide", "focus": [0, 0, 0]})
        continue
    ln = TL["lines"][i]
    nxt = TL["lines"][i + 1]["start"] if i + 1 < len(TL["lines"]) else TL["duration"]
    t0 = 0.0 if i == 0 else ln["start"]
    starts = [ln["start"] + j * (ln["end"] - ln["start"]) / len(types) for j in range(len(types))]
    for j, ty in enumerate(types):
        st = t0 if j == 0 else min((w["start"] for w in ln["words"]), key=lambda x: abs(x - starts[j]))
        o = dict(opts[j] or {})
        if "_at" in o:              # cut on this word ("word" or "word:2" for its 2nd time), the same anchor the staging uses
            wd, _, nth = o.pop("_at").partition(":")
            hits = [w["start"] for w in ln["words"] if re.sub(r"[^\w']", "", w["w"]).lower() == wd.lower()]
            st = hits[int(nth or 1) - 1]
        sh = {"start": round(st, 3), "type": ty, "focus": focus[j]}
        sh.update(o)
        shots_out.append(sh)

script = {
    "title": "The Quiet Library 📚",
    "faces": {"sad": "/assets/faces/nervous.png"},
    "fps": 30,
    "music": {"file": "music.mp3", "gain": -19, "length": 59, "fadeStart": 49, "fadeLength": 9},   # background track: first 59 s only, quiet under the voice, silent by 58 s
    "lighting": "cinematic",
    "lightingOverrides": {
        "sky": ["#2E2133", "#5E4560"], "fog": [70, 240],
        "ambient": 0.62, "ambientSky": "#FFD9A8", "ambientGround": "#6A4630",
        "key": 1.2, "keyColor": "#FFD39A", "keyDir": [-0.55, -1, -0.35],
        "fill": 0.55, "fillColor": "#FFE2C0", "rim": 0.9, "rimColor": "#FF9FD0",
        "shadowDarkness": 0.45, "glow": 0.55, "exposure": 0.92, "contrast": 1.3,
        "bloom": {"threshold": 0.65, "weight": 0.35},
        "particles": {"count": 90, "color": "#FFE2A8", "area": [40, 14, 40], "size": 0.05},
    },
    "environment": {"ground": False, "sky": ["#2E2133", "#5E4560"]},
    "heightFog": {"below": [-4, -58], "max": 1.0, "above": [36, 150], "aboveMax": 1.0},
    "openShake": {"style": "snap", "dur": 0.9},
    "pitch": {"ratio": 1.3, "method": "resample"},
    "captionStyle": "gneef",
    "zoomOut": 1.3,
    "pause": 0.2,
    "tail": 1.0,
    "mainCharacter": "me",
    "characters": chars,
    "dialogue": dialogue,
    "shots": shots_out,
    "actions": acts,
    "moves": moves,
    "props": props,
    "particles": PARTICLES,
    "lights": lights,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")
json.dump(script, open(out, "w"), separators=(",", ":"))
print(f"wrote {out}: {len(dialogue)} lines{'' if fresh else ' (first pass, no timeline yet)'}, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves, {os.path.getsize(out) // 1024} KB")
