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
FLOORS = range(-5, 5)     # floor index k: y = k * FH; floor 0 is "4,012"

# ---------------------------------------------------------------- palette
WOOD_D, WOOD, WOOD_L = "#3E2618", "#6E4429", "#9C6A40"
GOLD, BRASS = "#C9A04A", "#B08A3E"
CARPET, CARPET_EDGE = "#7A1E28", "#C9A04A"
WALL = "#4A2E1F"
CREAM, TRIM = "#EFE3C8", "#F2EBDD"
WARM_GLOW, WINDOW_GLOW = "#FFB45A", "#D9944E"
BOOKS = ["#8E2B2B", "#2B4F8E", "#2E6B3A", "#C9A04A", "#6B3A7A", "#B8642B", "#1F5B5B", "#D9CBA6", "#5A2E1E"]
HOUSE_BODIES = ["#D9C3A0", "#B9CFD8", "#E2B9B0", "#C8D6B0", "#E6D5A8", "#C9B6D6", "#D7A98A", "#BFC7CC"]
DOORS = ["#2F5D8C", "#7A2E2E", "#2E5E3A", "#6B4226", "#4B3B6B", "#8C5A1E"]
ROOFS = ["#7A2E2E", "#3B4F6B", "#4C5B2E", "#5A3A2A", "#6A4C93"]

props, lights = [], []


def P(size, pos, color, **kw):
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
    """The band of bookshelves above a bay, up to the underside of the next floor."""
    h = y1 - y0
    fr.P([w, h, 0.6], [0, y0 + h / 2, 0.3], WOOD_D, noShadow=True, **kw)
    rows = [y0 + 0.15, y0 + h / 2 + 0.1]
    for ry in rows:
        fr.P([w, 0.3, 1.8], [0, ry - 0.15, 0.9], WOOD, noShadow=True, **kw)
    fr.P([w, 0.5, 2.0], [0, y1 - 0.25, 1.0], WOOD, noShadow=True, **kw)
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
        flat_text(fr, name, 0, 11.4, 1.55, 0.22 if len(name) <= 6 else 0.18, "#FFE3A0", **kw)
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
            P([0.8, 1.0, 0.8], ring(phi + 5 * D, R_RAIL, y + 4.4), "#000", glow=WARM_GLOW, shape="cylinder")  # lamp on the post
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


def bay(k, i, detail):
    phi = i * 10 * D
    fr = Fr(phi, R_WALL, k * FH)
    w = chord(R_WALL) - 0.2
    spec = MAIN[i] if k == 0 else None
    if spec is None:
        r = rng.random()
        spec = ("house",) if r < 0.55 else ("shop", rng.choice(list(SHOP_COLORS))) if r < 0.75 else ("case",)
    kind = spec[0]
    band = True
    if kind in ("house", "party"):
        house(fr, rng.choice(HOUSE_BODIES), rng.choice(DOORS), rng.choice(ROOFS), detail, w=w)
    elif kind == "home":
        house(fr, "#E6D5A8", spec[1], "#3B4F6B", detail, w=w, show=[0, "L22"])
        bookcase(fr, detail, w=w, ladder=False, show=["L22", 999])
        band = False
    elif kind == "loud":
        house(fr, "#E2B9B0", "#8C5A1E", "#7A2E2E", detail, w=w, show=[0, "L10"])
        bookcase(fr, detail, w=w, ladder=False, show=["L10", 999])
    elif kind == "shop":
        shop(fr, spec[1], detail, w=w)
    else:
        bookcase(fr, detail, w=w)
    if band:
        shelf_band(fr, w, detail)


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
flat_text(home, "4012", 0, 17.9, 2.45, 0.5, "#FFD27A")
Fr(PI, R_WALL, 17.9).P([19.5, 6.4, 0.3], [0, 0, 1.85], WOOD_D, noShadow=True, id="quiet")
wall_text("QUIET", PI, 17.9, 0.62, R_WALL, "#FFD27A", lz=2.0)
for k in (-1, 1, 2, -2):
    wall_text("QUIET", PI + (k * 40) * D, 17.9 + k * FH, 0.62, R_WALL, "#FFD27A", lz=2.0)
wall_text("SHHH", 90 * D, 17.9, 0.55, R_WALL, "#FFB060", lz=2.0)
wall_text("SHHH", 270 * D, 17.9, 0.55, R_WALL, "#FFB060", lz=2.0)


# ---------------------------------------------------------------- the well: chandeliers, chains, reading bridges
def chandelier(y, r=8.0, glow=WARM_GLOW):
    for a in range(12):
        phi = a * 30 * D
        P([chord(r, 30) + 0.2, 0.5, 0.6], ring(phi, r, y), BRASS, rotY=round(phi + PI, 4))
        P([0.5, 1.1, 0.5], ring(phi, r, y + 0.8), "#000", glow=glow, shape="cylinder")
        P([0.18, 4.0, 0.18], [r * 0.5 * math.sin(phi), y + 2.2, r * 0.5 * math.cos(phi)], BRASS, rotY=round(phi, 4), rotX=0.45)
    P([0.9, 1.6, 0.9], [0, y, 0], BRASS, shape="cylinder")
    P([0.7, 1.4, 0.7], [0, y - 1.2, 0], "#000", glow=glow, shape="sphere")
    P([0.25, FH * 2, 0.25], [0, y + FH + 3, 0], "#2A2A2A")                    # chain into the dark


for y in (18, -FH + 18, -2 * FH + 18, FH + 18, -4 * FH + 18, 2 * FH + 18):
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

# ---------------------------------------------------------------- story props on floor 0
def char_frame(pos, yaw):
    """local (lx, ly, lz) of a character at pos facing yaw -> world"""
    c, s = math.cos(yaw), math.sin(yaw)
    return lambda lx, ly, lz: [pos[0] + lx * c + lz * s, pos[1] + ly, pos[2] - lx * s + lz * c]


# positions on floor 0 (phi in degrees, R)
def at(deg, R, y=0.0):
    return ring(deg * D, R, y)


ME0 = at(1.8, 53.6)
BEN0 = at(-2.2, 53.4)
BAKER = at(20, 56.4)
BARBER = at(40.5, 55.6)
OWNER = at(50.5, 55.0)
PARTY = [at(27.2, 54.2), at(31.0, 55.6), at(34.6, 54.2)]
LOUD = at(100, 54.2)
LIB_A, LIB_B = at(126, 49.8), at(104.6, 50.6)          # librarian comes for the loud neighbour
LIB_PATH = [at(a, 49.6) for a in (60, 50, 40, 30, 20, 12)]   # and later walks toward Benny
LIB_END = at(7.0, 50.6)

# bread cart in front of the bakery
bk = Fr(20 * D, R_WALL, 0)
bk.P([5.2, 2.8, 2.2], [0, 1.4, 6.2], WOOD_L)
bk.P([5.6, 0.3, 2.6], [0, 2.95, 6.2], WOOD)
for k in range(4):
    bk.P([1.0, 1.0, 1.9], [-1.8 + k * 1.2, 3.55, 6.2], "#D8A05A", shape="cylinder", rotZ=PI / 2)
bk.P([1.5, 1.2, 2.6], [0.0, 4.2, 6.1], "#E3B06A", shape="sphere", id="bread")
bk.P([5.4, 0.3, 2.4], [0, 6.9, 6.2], "#E8A0B0")                         # little canopy
for sx in (-1, 1):
    bk.P([0.25, 4.0, 0.25], [sx * 2.5, 4.9, 6.2], WOOD_D)

# the party: a table with a cake and a candle, streamers on the house
pt = Fr(31 * D, R_WALL, 0)
pt.P([2.6, 2.6, 2.4], [0, 1.3, 8.6], "#F2F2F2", shape="cylinder")
pt.P([1.8, 1.0, 1.8], [0, 3.1, 8.6], "#F6D6DE", shape="cylinder", id="cake")
pt.P([1.9, 0.25, 1.9], [0, 3.6, 8.6], "#E8A0B0", shape="cylinder")
pt.P([0.15, 0.7, 0.15], [0, 4.05, 8.6], "#F2F2F2")
pt.P([0.3, 0.4, 0.3], [0, 4.55, 8.6], "#000", glow="#FFB040", shape="sphere")
for k, col in enumerate(("#E0505A", "#F2C94C", "#3FA0E0", "#7ACB5A", "#E07AC0")):
    pt.P([1.9, 0.5, 0.15], [-4 + k * 2, 12.0 - 0.6 * (k % 2), 1.5], col)

# the dog: built from parts, facing the well; it "barks" by signing with its front paw
DOG = at(46.2, 53.8)
dyaw = yaw_center(46.2 * D)
P([1.5, 1.3, 2.6], [DOG[0], 1.75, DOG[2]], "#C8935A", id="dog", rotY=round(dyaw, 4))
def DP(size, pos, color, **kw):
    P(size, pos, color, parent="dog", **kw)
DP([1.3, 1.2, 1.3], [0, 0.9, 1.5], "#C8935A")                            # head
DP([0.8, 0.6, 0.8], [0, 0.65, 2.3], "#E2B784")                           # snout
DP([0.35, 0.3, 0.2], [0, 0.85, 2.72], "#1A1A1A")                         # nose
for sx in (-1, 1):
    DP([0.22, 0.22, 0.1], [0.32 * sx, 1.15, 2.16], "#111")                # eyes
    DP([0.35, 0.8, 0.5], [0.62 * sx, 1.2, 1.3], "#8A5A30", rotZ=0.3 * sx)  # floppy ears
    DP([0.45, 1.2, 0.45], [0.45 * sx, -1.15, -0.9], "#C8935A")            # back legs
DP([0.45, 1.2, 0.45], [-0.45, -1.15, 0.9], "#C8935A")                    # front leg (left)
DP([0.25, 0.25, 1.2], [0, 0.4, -1.6], "#C8935A", rotX=-0.6)              # tail
DP([0.5, 0.18, 0.5], [0, 0.15, 0.85], "#D93030")                         # collar
paw_keys = []
for j in range(18):                                                      # signing paw: up, down, up...
    t = f"L5{-0.4 + j * 0.22:+.2f}"
    paw_keys.append({"t": t, "pos": [0.45, -0.3 if j % 2 else 0.3, 1.45 if j % 2 else 1.75]})
P([0.45, 1.2, 0.45], [0.45, -1.15, 0.9], "#C8935A", parent="dog", id="paw", keys=paw_keys)

# the balloon (Benny's): held up on a string, squeezed, grabbed by me, then Bang
bf = char_frame(BEN0, yaw_center(-2.2 * D))
mf = char_frame(ME0, yaw_to(ME0, BEN0) * 0 + yaw_center(1.8 * D))
UP = bf(-1.35, 7.4, 0.3)
HUG_B = bf(0, 1.75, 1.45)
HUG_M = mf(0, 2.6, 1.6)
P([2.2, 2.6, 2.2], UP, "#D9262E", shape="sphere", id="balloon", noCollide=True, show=["L13@balloon-0.15", "L19@Bang"],
  keys=[{"t": "L14-0.3", "pos": UP}, {"t": "L14", "pos": HUG_B},
        {"t": "L14@squeezed+0.1", "pos": [HUG_B[0], HUG_B[1] + 0.1, HUG_B[2]]}, {"t": "L14@Squeak", "pos": [HUG_B[0], HUG_B[1] - 0.12, HUG_B[2]]},
        {"t": "L18@grabbed", "pos": HUG_B}, {"t": "L18@grabbed+0.35", "pos": HUG_M, "ease": "out"},
        {"t": "L18@hard-0.1", "pos": [HUG_M[0], HUG_M[1] + 0.08, HUG_M[2]]}, {"t": "L19@Bang", "pos": [HUG_M[0], HUG_M[1] - 0.15, HUG_M[2]]}])
P([0.4, 0.35, 0.4], [0, -1.4, 0], "#B01E25", parent="balloon", shape="sphere")
P([0.06, 2.2, 0.06], [0, -2.6, 0], "#EEEEEE", parent="balloon", id="string", show=["L13", "L14"])
P([0.7, 0.5, 0.1], [0.45, 0.55, 0.95], "#FFFFFF", parent="balloon", glow="#FFE6E6")   # shine
# Bang: a flash and rubber bits flying
P([4.5, 4.5, 4.5], HUG_M, "#000", glow="#FFF2C0", shape="sphere", id="bang", show=["L19@Bang", "L19@Bang+0.18"])
for j in range(14):
    a = j / 14 * 2 * PI
    P([0.35, 0.12, 0.35], [HUG_M[0] + 0.6 * math.sin(a), HUG_M[1] + 0.3, HUG_M[2] + 0.6 * math.cos(a)], "#D9262E",
      show=["L19@Bang", "L20.end"], fall={"t": "L19@Bang", "g": 14, "spin": 4, "dx": 5 * math.sin(a), "dz": 5 * math.cos(a)}, noShadow=True, noCollide=True)

# the echo: glowing rings dropping down the well, one after another
for e in range(3):
    eid = f"echo{e}"
    t0 = f"L19@Bang+{0.05 + e * 0.4:.2f}"
    P([0.1, 0.1, 0.1], [0, -0.5, 0], "#000", glow="#FFE6B0", id=eid, show=[t0, "L21+0.5"],
      keys=[{"t": t0, "pos": [0, -0.5, 0]}, {"t": f"L20.end+{0.6 + e * 0.4:.2f}", "pos": [0, -120, 0], "ease": "linear"}])
    for a in range(24):
        phi = a * 15 * D
        P([chord(42 - e * 2, 15) + 0.1, 0.7, 0.7], ring(phi, 42 - e * 2, 0), "#000", glow="#FFE6B0", parent=eid, rotY=round(phi + PI, 4))

# wiggling books (people partying inside them) on my new bookcase, and the one I'm in
hm = Fr(0, R_WALL, 0)
for j, (bx, by, col) in enumerate(((-2.2, 5.8, "#8E2B2B"), (1.6, 8.4, "#2B4F8E"), (3.0, 3.2, "#6B3A7A"), (-3.4, 8.4, "#2E6B3A"))):
    p0 = hm.w(bx, by + 1.25, 1.85)
    keys = []
    for q in range(26):
        keys.append({"t": f"L23+{q * 0.16:.2f}", "pos": [p0[0], p0[1] + (0.18 if (q + j) % 2 else 0), p0[2]], "rotY": round(PI + (0.06 if (q + j) % 3 == 0 else -0.04), 3)})
    P([0.8, 2.5, 1.4], p0, col, rotY=round(PI, 4), id=f"wbook{j}", show=["L22", 999], keys=keys)
    P([0.82, 0.14, 0.2], [0, 0.6, 0.66], GOLD, parent=f"wbook{j}")
my_book = hm.w(-0.3, 3.2 + 1.3, 1.85)
P([1.0, 2.6, 1.45], my_book, "#F5CD30", rotY=round(PI, 4), id="myBook", show=["L22", 999],
  keys=[{"t": f"L23+{q * 0.14:.2f}", "pos": [my_book[0], my_book[1] + (0.2 if q % 2 else 0), my_book[2]]} for q in range(40)])
P([1.02, 0.16, 0.2], [0, 0.5, 0.68], "#0D69AC", parent="myBook")
P([1.02, 0.16, 0.2], [0, -0.6, 0.68], "#A4BD47", parent="myBook")

# ---------------------------------------------------------------- inside the book: the loudest party ever
BX, BZ = 600.0, 0.0
PAGE = "#F3E9D2"
P([70, 1.0, 46], [BX, -0.5, BZ], PAGE, noShadow=True)                     # the open book is the floor
P([1.2, 0.08, 46], [BX, 0.02, BZ], "#C9B88F", noShadow=True, noCollide=True)   # the spine crease
for side in (-1, 1):
    for row in range(16):
        x0 = BX + side * 4 + (0 if side > 0 else -30)
        x = x0
        while x < x0 + 30:
            wd = rng.uniform(1.5, 5)
            if x + wd > x0 + 30:
                break
            P([wd, 0.04, 0.5], [x + wd / 2, 0.02, BZ - 20 + row * 2.6], "#3A3026", noShadow=True, noCollide=True)
            x += wd + 0.9
# the other half of the book stands up behind like a wall
for side in (-1, 1):
    P([34, 40, 1.2], [BX + side * 17.3, 20, BZ - 23.5], PAGE, rotY=round(-side * 0.12, 3))
    for row in range(14):
        x = -14.0
        while x < 14:
            wd = rng.uniform(1.5, 5)
            if x + wd > 14:
                break
            fx = BX + side * 17.3 + (x + wd / 2) * math.cos(side * 0.12)
            fz = BZ - 23.5 + 0.7 + (x + wd / 2) * math.sin(side * 0.12) * -1
            P([wd, 0.5, 0.1], [fx, 36 - row * 2.4, fz], "#3A3026", rotY=round(-side * 0.12, 3), noShadow=True)
            x += wd + 0.9
P([1.6, 40, 1.6], [BX, 20, BZ - 24.2], "#8E2B2B")                         # spine
# party: disco ball, colour lights, LOUD sign, speakers, confetti
P([3.2, 3.2, 3.2], [BX, 17, BZ], "#D8D8E0", shape="sphere", id="disco",
  keys=[{"t": "L25-0.5", "pos": [BX, 17, BZ], "rotY": 0}, {"t": "L26.end+2", "pos": [BX, 17, BZ], "rotY": 12, "ease": "linear"}])
P([0.2, 10, 0.2], [BX, 23, BZ], "#888")
for sx, col in ((-1, "#FF3FA0"), (1, "#3FD8FF")):
    P([3.6, 6.4, 3.0], [BX + sx * 13, 3.2, BZ - 8], "#1A1A1A")             # speakers
    for yy in (1.8, 4.6):
        P([2.2, 2.2, 0.3], [BX + sx * 13, yy, BZ - 6.4], "#000", glow=col, shape="cylinder", rotX=PI / 2)
flat_px = Fr(PI, 0, 0)        # a frame facing +z (rotY 0) at the origin, for the LOUD sign
for k, ch in enumerate("LOUD!"):
    sx = BX - 9.6 + k * 4.8
    for r, row in enumerate(FONT[ch]):
        for c, v in enumerate(row):
            if v == "#":
                P([0.74, 0.74, 0.3], [sx + (c - 2) * 0.78, 27 - r * 0.78, BZ - 22.2], "#000",
                  glow=["#FF3FA0", "#FFD23F", "#3FD8FF", "#7CFF6B", "#FF8A3F"][k])
for j in range(70):
    cx, cz = BX + rng.uniform(-22, 22), BZ + rng.uniform(-16, 12)
    t0 = f"L25{rng.uniform(-0.6, 1.5):+.2f}"
    P([0.45, 0.06, 0.3], [cx, rng.uniform(16, 30), cz], "#000", glow=rng.choice(["#FF3FA0", "#FFD23F", "#3FD8FF", "#7CFF6B", "#FF8A3F"]),
      show=["L25-0.6", 999], fall={"t": t0, "g": 2.2, "spin": rng.uniform(2, 5)}, noShadow=True)
lights.append({"pos": [BX - 8, 10, BZ + 4], "color": "#FF4FB0", "intensity": 1.2, "range": 30})
lights.append({"pos": [BX + 8, 10, BZ + 4], "color": "#4FD8FF", "intensity": 1.2, "range": 30})
lights.append({"pos": [0, 9, 50], "color": "#FFC27A", "intensity": 0.7, "range": 22})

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

chars = {
    "me": C(pos=ME0, yaw=yc(ME0), bob=False, voice={"exaggeration": 0.5, "cfg_weight": 0.5}),
    "benny": C(T("#E67E22", "#2B3A55"), pos=BEN0, yaw=yc(BEN0), scale=0.72, accessories=["redCap"]),
    "librarian": C({"torso": "#2B2233", "legs": "#2B2233", "arms": "#3B2F45", "head": SKIN}, pos=LIB_A, yaw=yaw_to(LIB_A, LIB_B),
                   scale=1.75, accessories=["bunHair", "roundGlasses"]),
    "baker": C(T("#F2F2F2", "#5A4632"), pos=BAKER, yaw=yc(BAKER), accessories=["shortHair"]),
    "barber": C(T("#2F5D8C", "#2B2B2B"), pos=BARBER, yaw=yc(BARBER), accessories=["glasses"]),
    "owner": C(T("#3E8E3A", "#3B3B6D"), pos=OWNER, yaw=yaw_to(OWNER, DOG), accessories=["longHair"]),
    "party1": C(T("#E84393", "#2D3436"), pos=PARTY[0], yaw=yc(PARTY[0]), scale=0.72),
    "party2": C(T("#F1C40F", "#7F8C8D"), pos=PARTY[1], yaw=yc(PARTY[1]), accessories=["topHat"]),
    "party3": C(T("#1ABC9C", "#2C3E50"), pos=PARTY[2], yaw=yc(PARTY[2])),
    "loud": C(T("#C0392B", "#34495E"), pos=LOUD, yaw=yc(LOUD)),
}
# neighbours on other floors and across the well: they walk on tiptoe at first, then all stare at us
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
# a few neighbours near home on the floors above and below (seen in the first shots)
near = [("nx0", 1, -14), ("nx1", 1, 12), ("nx2", -1, -8), ("nx3", -1, 16), ("nx4", 0, -16), ("nx5", 0, 14)]
for j, (nid, k, deg) in enumerate(near):
    p = at(deg, 52.0, k * FH)
    chars[nid] = C(T(EXTRA_TORSO[(j + 3) % len(EXTRA_TORSO)], "#2B2B2B"), pos=p, yaw=round(deg * D + PI / 2, 4))

# ---------------------------------------------------------------- moves
moves = []
def M(char, t, pos, yaw=None, ease="io"):
    m = {"char": char, "t": t, "pos": [round(v, 3) for v in pos], "ease": ease}
    if yaw is not None:
        m["yaw"] = round(yaw, 4)
    moves.append(m)

# tiptoeing neighbours near home (opening shots): each walks 8 degrees along the ring
for j, (nid, k, deg) in enumerate(near):
    p0, p1 = at(deg, 52.0, k * FH), at(deg + 8, 52.0, k * FH)
    M(nid, 0, p0, deg * D + PI / 2, "step")
    M(nid, "L2.end", p1, (deg + 8) * D + PI / 2, "linear")
    M(nid, "L14@Squeak", p1, (deg + 8) * D + PI / 2, "step")
    M(nid, "L15", p1, yaw_to(p1, ME0))
# the librarian comes for the loud neighbour, then is gone; later she walks along the ring toward Benny
M("librarian", "L7@Librarian-0.2", LIB_A, yaw_to(LIB_A, LIB_B), "step")
M("librarian", "L8@feet", LIB_B, yaw_to(LIB_A, LIB_B), "io")
M("librarian", "L9-0.1", LIB_B, yaw_to(LIB_B, LOUD))
M("librarian", "L10-0.05", at(150, 49.6), 0, "step")
M("librarian", "L16-0.4", LIB_PATH[0], 60 * D - PI / 2, "step")
for j in range(1, len(LIB_PATH)):
    a = (60 - 10 * j) * D
    M("librarian", f"L16{-0.4 + j * 0.75:+.2f}" if j < 4 else f"L17{(j - 4) * 0.7:+.2f}", LIB_PATH[j], a - PI / 2, "linear")
M("librarian", "L17.end", LIB_END, yaw_to(LIB_END, BEN0), "out")
M("librarian", "L18@grabbed+0.3", LIB_END, yaw_to(LIB_END, ME0))
M("librarian", "L21", at(5.0, 51.4), yaw_to(at(5.0, 51.4), ME0))
M("librarian", "L22-0.05", at(150, 49.6), 0, "step")
# loud neighbour is gone the next morning
M("loud", "L10-0.05", [BX - 6, 0, BZ + 2], 0, "step")
# everyone on our floor turns to stare at us
for cid, p in (("baker", BAKER), ("barber", BARBER), ("owner", OWNER), ("party1", PARTY[0]), ("party2", PARTY[1]), ("party3", PARTY[2])):
    M(cid, "L14@Squeak", p, yc(p), "step")
    M(cid, "L15-0.1", p, yaw_to(p, ME0))
# me: I step toward Benny to grab the balloon
ME1 = at(0.6, 53.0)
M("me", "L18@grabbed-0.2", ME0, yc(ME0))
M("me", "L18@grabbed+0.2", ME1, yc(ME1))
M("me", "L20", ME1, yaw_to(ME1, LIB_END))
M("me", "L22-0.05", [BX + 1.5, 0, BZ + 4], 0, "step")          # I'm in the book now
M("benny", "L22-0.05", at(-0.6, 53.6), yc(at(-0.6, 53.6)), "step")
M("benny", "L16.end", BEN0, yc(BEN0), "step")
M("benny", "L17", BEN0, yaw_to(BEN0, LIB_END))
# into the book: the party crowd
for cid, pos in (("loud", [BX - 6, 0, BZ + 2]), ("party1", [BX - 3, 0, BZ - 4]), ("party2", [BX + 6, 0, BZ - 2]), ("party3", [BX + 9.5, 0, BZ + 3]),
                 ("ex0", [BX - 9.5, 0, BZ - 1]), ("ex1", [BX + 2.5, 0, BZ - 7]), ("ex2", [BX - 6.5, 0, BZ - 8]), ("ex3", [BX + 12.5, 0, BZ + 0.5])):
    M(cid, "L22-0.05", pos, 0, "step")

# ---------------------------------------------------------------- actions and faces
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})

for nid, *_ in near:
    A(nid, "tiptoe", 0, "L2.end", 0.1)
A("me", "shush", "L1@nobody-0.2", "L1.end+0.2")
F("me", "smug", "L1@nobody", "L1.end")
A("baker", "point", "L4@soft", "L4.end")
F("baker", "happy", "L4", "L4.end")
A("owner", "laugh", "L5@sign", "L5.end+0.2")
for j, cid in enumerate(("party1", "party2", "party3")):
    A(cid, "wave", "L6-0.2", "L6.end+0.3", 0.1)
    A(cid, "cheer", "L6@waving", "L6.end+0.2", 0.15) if j == 1 else None
    F(cid, "happy", "L6", "L6.end+0.3")
A("loud", "laugh", "L7-0.3", "L8@tall")
F("loud", "laugh", "L7-0.3", "L8")
A("loud", "scared", "L8@tall", "L10")
F("loud", "scared", "L8", "L10")
A("librarian", "walk", "L7@Librarian-0.2", "L8@feet", 0.15)
A("librarian", "shush", "L9-0.15", "L9.end+0.4", 0.12)
F("librarian", "angry", "L9-0.1", "L9.end+0.3")
F("librarian", "smug", "L8", "L9-0.1")
A("me", "think", "L11@quietest", "L11.end")
F("me", "smug", "L11@quietest", "L11.end")
A("benny", "jump", "L12@Benny", "L12@Benny+0.55", 0.05)
A("benny", "jump", "L12@Not", "L12@Not+0.55", 0.05)
A("benny", "jump", "L12@much", "L12.end+0.3", 0.05)
F("benny", "laugh", "L12", "L13")
A("benny", "holdUp", "L13@balloon-0.2", "L14", 0.15)
F("benny", "happy", "L13", "L14")
A("benny", "hug", "L14", "L18@grabbed", 0.15)
F("benny", "evil", "L14", "L15")
F("benny", "nervous", "L15", "L17")
A("me", "shocked", "L14@Squeak", "L15.end", 0.1)
F("me", "shocked", "L14@Squeak", "L16")
for cid in ("baker", "barber", "owner", "party1", "party2", "party3"):
    A(cid, "shocked", "L14@Squeak+0.1", "L16", 0.15)
    F(cid, "shocked", "L14@Squeak+0.1", "L16")
for cid, *_ in extras:
    A(cid, "shocked", "L14@Squeak+0.2", "L16", 0.2)
A("librarian", "walk", "L16-0.4", "L17.end", 0.15)
F("librarian", "angry", "L16", "L19")
A("benny", "scared", "L18@grabbed", "L22", 0.15)
F("benny", "scared", "L17", "L22")
A("me", "hug", "L18@grabbed+0.2", "L19@Bang+0.05", 0.12)
F("me", "angry", "L18@grabbed", "L19@Bang")
A("me", "shocked", "L19@Bang", "L21.end", 0.05)
F("me", "shocked", "L19@Bang", "L22")
A("librarian", "shocked", "L19@Bang", "L20.end", 0.05)
A("librarian", "shush", "L21@leaned", "L21.end+0.3", 0.2)
F("librarian", "evil", "L21", "L22")
A("benny", "sad", "L22", "L26.end+2", 0.2)
F("benny", "sad", "L22", "L23")
# the party
for cid, anim in (("me", "dance"), ("loud", "cheer"), ("party1", "dance"), ("party2", "dance"), ("party3", "cheer"), ("ex0", "dance"), ("ex1", "cheer"), ("ex2", "dance"), ("ex3", "dance")):
    A(cid, anim, "L25-0.3", "L26.end+2", 0.1)
    F(cid, "laugh", "L25-0.3", "L26.end+2")
F("me", "smug", "L26@beats", "L26.end+2")

# ---------------------------------------------------------------- dialogue, shots and framing
# camera helpers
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


LIB_HEAD, BEN_HEAD = 8.0, 3.35
LIB_C = at(5.0, 51.4)
BEN1 = at(-0.6, 53.6)
back = [ME1[0] - (LIB_C[0] - ME1[0]) * 0.35, 0, ME1[2] - (LIB_C[2] - ME1[2]) * 0.35]
L = [
    # 0 the rule in one picture: the giant round library, floors above and below, lit doors all round
    (["establish", "establish"], [[0, 2, 52], [0, 2, 52]], [
        cam([-17, 8, -34], [0, -1, 46], 64, endPos=[-12, 6.5, -20], endTarget=[0, 0, 50]),
        cam(at(-30, 46.8, 7), at(4, 53, 3), 56, endPos=at(-24, 47.2, 6.5), endTarget=at(8, 53, 3))], None),
    # 1 nobody makes a sound: the QUIET sign across the well, then me: shh
    (["establish", "close"], ["quiet", "me"], [cam([4, 15, 4], at(180, 56, 17.9), 40, endPos=[3, 15.5, -8], endTarget=at(180, 56, 17.9)), E], ["quiet"]),
    # 2 floors forever: straight down the well past me, then up
    (["establish", "establish"], [[0, -60, 0], [0, 60, 0]], [
        cam(at(0, 38, 9), [0, -90, -30], 66, endPos=at(0, 36, 7), endTarget=[0, -100, -28]),
        cam(at(180, 40, -6), [0, 90, 10], 64, endPos=at(180, 38, -7), endTarget=[0, 95, 12])], None),
    # 3 a ring of houses, shops, even a school: dolly along the railing, then the school
    (["establish", "establish"], [[0, 0, 0], [0, 0, 0]], [
        cam(at(-12, 45.5, 6.5), at(14, 59, 6), 58, endPos=at(4, 45.5, 6.5), endTarget=at(30, 59, 6)),
        cam(at(110, 38, 5.5), at(110, 60, 7), 50, endPos=at(110, 41, 5.8), endTarget=at(110, 60, 7.2))], None),
    # 4 the bakery: soft bread only
    (["medium", "close"], ["baker", "bread"], [cam(at(14, 39, 7.0), at(20, 56, 4.6), 46, endPos=at(14.5, 41, 6.8)),
                                               cam(at(15.5, 49, 5.2), at(20, 54, 4.0), 44, endPos=at(16.5, 50.5, 5.0))], ["baker", "bread"]),
    # 5 dogs bark in sign language
    (["low", "medium"], ["dog", "owner"], [cam(at(43, 46.5, 2.0), [DOG[0], 2.0, DOG[2]], 48, endPos=at(43.6, 47.6, 2.0)), E], ["dog"]),
    # 6 birthday parties: waving really hard
    (["wide", "medium"], ["party2", "party1"], [E, E], ["party2"]),
    # 7 if anyone gets loud... the Librarian comes (she walks in down the ring)
    (["medium", "wide"], ["loud", "librarian"], [E, cam(at(90, 47.5, 5.5), at(118, 50.2, 5.0), 50, endPos=at(91, 47.8, 5.5), endTarget=at(110, 50.4, 5.0))], ["loud"]),
    # 8 nine feet tall, one word: low angle up at her, then her over the loud neighbour
    (["low", "two"], ["librarian", "librarian"], [cam(at(95, 49, 1.3), [LIB_B[0], 6.0, LIB_B[2]], 60, endPos=at(96, 49.3, 1.3), endTarget=[LIB_B[0], 6.3, LIB_B[2]]),
                                                 cam(at(98.5, 57.0, 5.8), [LIB_B[0], 6.4, LIB_B[2]], 56, endPos=at(98.8, 56.6, 5.8))], None),
    # 9 Shhh.
    (["face"], ["librarian"], [face_cam(LIB_B, yaw_to(LIB_B, LOUD), 9.0, LIB_HEAD - 0.6, 38, side=0.3, up=-0.4, shake=3)], None),
    # 10 their door is gone: just another bookshelf
    (["establish", "establish"], [[0, 0, 0], [0, 0, 0]], [
        cam(at(100, 26, 7), at(100, 60, 7.5), 52, endPos=at(100, 30, 7), endTarget=at(100, 60, 7.5)),
        cam(at(112, 47.5, 2.2), at(98, 59, 6.5), 56, endPos=at(110, 48.5, 2.4), endTarget=at(98.5, 59, 6.8))], None),
    # 11 me, the quietest kid on floor 4,012
    (["close", "establish"], ["me", "floorNum"], [E, cam(at(-6, 31, 6.5), at(0, 58, 8.5), 56, endPos=at(-5, 34, 6.5), endTarget=at(0, 58, 9))], ["floorNum", "me"]),
    # 12 my little brother Benny? not so much
    (["medium", "two"], ["benny", "benny"], [E, E], ["benny"]),
    # 13 he found a balloon
    (["low", "medium"], ["benny", "benny"], [E, E], ["balloon"]),
    # 14 he squeezed it. Squeak.
    (["close", "face"], ["benny", "benny"], [E, face_cam(BEN0, yc(BEN0), 6.0, BEN_HEAD - 0.6, 46, side=0.5, up=2.6)], ["balloon"]),
    # 15 every floor froze, thousands of faces: over our heads across the well, then the neighbours on our floor
    (["establish", "medium"], [[0, 0, -46], "party2"], [cam(at(0, 58.5, 6.6), at(180, 46, 2.0), 34, endPos=at(0, 57.5, 6.5), endTarget=at(180, 46, 2.4)), E], None),
    # 16 footsteps: tap, tap, tap (she walks toward the camera along the ring)
    (["low", "side", "face"], ["librarian", "librarian", "benny"], [
        cam(at(36, 46.5, 1.4), at(52, 49.6, 5.0), 54, endPos=at(37, 46.8, 1.4)),
        cam(at(16, 47.5, 4.5), at(36, 49.8, 4.6), 50, endPos=at(17, 47.7, 4.5), endTarget=at(32, 49.8, 4.6)),
        face_cam(BEN0, yc(BEN0) - 0.5, 5.2, BEN_HEAD, 40, side=0.0, up=0.2)], None),
    # 17 walking straight toward Benny: Benny in front, her behind; then Benny's face
    (["two", "face"], ["librarian", "benny"], [cam(at(-16, 46.5, 4.6), at(2, 52, 4.2), 50, endPos=at(-14, 47, 4.6)),
                                         face_cam(BEN0, yaw_to(BEN0, LIB_END), 5.2, BEN_HEAD, 40, side=0.35, up=0.2)], None),
    # 18 I grabbed the balloon and hugged it hard
    (["medium", "close"], ["me", "me"], [E, face_cam(ME1, yc(ME1), 8.0, 3.4, 46, side=-0.75, up=1.8)], ["balloon"]),
    # 19 Bang!
    (["close"], ["me"], [{"shake": 7}], ["bang"]),
    # 20 the echo rolled down a thousand floors
    (["establish", "establish"], [[0, -40, 0], [0, -40, 0]], [
        cam(at(0, 40, 9), [0, -70, -26], 64, endPos=at(0, 39, 8), endTarget=[0, -90, -24]),
        cam(at(200, 30, -10), [0, -60, 0], 60, endPos=at(200, 28, -14), endTarget=[0, -80, 0])], ["echo0"]),
    # 21 the Librarian leaned over me: from behind me looking up at her, then her face: shhh
    (["low", "face"], ["librarian", "librarian"], [cam([back[0], 3.2, back[2]], [LIB_C[0] * 0.8 + ME1[0] * 0.2, 5.2, LIB_C[2] * 0.8 + ME1[2] * 0.2], 60, endPos=[back[0] * 0.9 + ME1[0] * 0.1, 3.2, back[2] * 0.9 + ME1[2] * 0.1]),
                                      face_cam(LIB_C, yaw_to(LIB_C, ME1), 9.0, LIB_HEAD - 0.6, 38, side=-0.3, up=-1.0)], None),
    # 22 next morning, my front door was a bookshelf (Benny alone in front of it)
    (["establish", "face"], [[0, 0, 0], "benny"], [cam(at(-6, 40, 5), at(0, 60, 6.5), 50, endPos=at(-4, 43, 5.2), endTarget=at(0, 60, 6.5)),
                                                 face_cam(BEN1, yc(BEN1), 5.2, BEN_HEAD, 40, side=-0.3, up=0.6)], ["benny"]),
    # 23 here's what nobody knows: push in on the books (they're wiggling)
    (["establish"], [[0, 0, 0]], [cam(at(-3, 42, 6.5), at(0, 60, 6.6), 46, endPos=at(-2, 45, 6.2), endTarget=at(0, 60, 6.4))], ["myBook"]),
    # 24 every book is someone who got loud
    (["establish", "establish"], [[0, 0, 0], [0, 0, 0]], [
        cam(at(6, 46, 7.5), at(-0.5, 59, 6.6), 50, endPos=at(5, 47.5, 7.2), endTarget=at(-0.5, 59, 6.4)),
        cam(at(0.4, 52.0, 4.8), at(0.3, 59, 4.5), 40, endPos=at(0.3, 56.6, 4.5), endTarget=at(0.3, 59, 4.5))], ["myBook"]),
    # 25 inside the books: the loudest party ever
    (["establish", "medium"], [[BX, 0, BZ], "me"], [cam([BX - 4, 9, BZ + 30], [BX, 6, BZ - 6], 58, endPos=[BX - 2, 7, BZ + 22], endTarget=[BX, 6, BZ - 6]), E], ["disco"]),
    # 26 honestly? it beats living in a library
    (["medium", "establish"], ["me", [BX, 0, BZ]], [E, cam([BX + 2, 5, BZ + 12], [BX + 1.5, 3.4, BZ + 4], 44, endPos=[BX + 6, 16, BZ + 40], endTarget=[BX, 8, BZ - 6])], None),
]
assert len(L) == len(LINES), (len(L), len(LINES))

# explicit shots: each line's shots split its time evenly, each cut snapped to the nearest word start
TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "timeline.json")))
dialogue, shots_out = [], []
for i, (text, (types, focus, opts, show)) in enumerate(zip(LINES, L)):
    d = {"char": "me", "text": text, "focus": focus[0], "cut": True}
    if show:
        d["show"] = show
    dialogue.append(d)
    ln = TL["lines"][i]
    nxt = TL["lines"][i + 1]["start"] if i + 1 < len(TL["lines"]) else TL["duration"]
    t0, t1 = (0.0 if i == 0 else ln["start"]), nxt
    starts = [ln["start"] + j * (ln["end"] - ln["start"]) / len(types) for j in range(len(types))]
    for j, ty in enumerate(types):
        st = t0 if j == 0 else min((w["start"] for w in ln["words"]), key=lambda x: abs(x - starts[j]))
        sh = {"start": round(st, 3), "type": ty, "focus": focus[j]}
        if opts[j]:
            sh.update(opts[j])
        shots_out.append(sh)

script = {
    "title": "The Quiet Library 📚",
    "faces": {"sad": "/assets/faces/nervous.png"},
    "fps": 30,
    "lighting": "cinematic",
    "lightingOverrides": {
        "sky": ["#5A3A22", "#4A2E1C"], "fog": [70, 250],
        "ambient": 0.62, "ambientSky": "#FFD9A8", "ambientGround": "#6A4630",
        "key": 1.25, "keyColor": "#FFD39A", "keyDir": [-0.55, -1, -0.35],
        "fill": 0.55, "fillColor": "#FFE2C0", "rim": 0.9, "rimColor": "#FFC98A",
        "shadowDarkness": 0.45, "glow": 0.3, "exposure": 0.92, "contrast": 1.3,
        "bloom": {"threshold": 0.7, "weight": 0.3},
        "particles": {"count": 90, "color": "#FFE2A8", "area": [40, 14, 40], "size": 0.05},
    },
    "environment": {"ground": False, "sky": ["#5A3A22", "#4A2E1C"]},
    "openShake": {"dur": 1.1, "amp": 0.9},
    "captionStyle": "gneef",
    "pause": 0.2,
    "tail": 1.0,
    "mainCharacter": "me",
    "characters": chars,
    "dialogue": dialogue,
    "shots": shots_out,
    "actions": acts,
    "moves": moves,
    "props": props,
    "lights": lights,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")
json.dump(script, open(out, "w"), separators=(",", ":"))
print(f"wrote {out}: {len(dialogue)} lines, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves, {os.path.getsize(out) // 1024} KB")
