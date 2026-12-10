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
text_sign(Fr(PI, R_WALL, 17.9), "QUIET", 0, 0, 2.1, 17.5, 5.0, glow="#FFD27A", show=[0, "L33@loudest"])
text_sign(Fr(PI, R_WALL, 17.9), "LOUD!", 0, 0, 2.1, 17.5, 5.0, glow="#FF3FA0", show=["L33@loudest", 999])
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


HOLD_BOOK = {"hand": "both", "offset": [0, -0.55, 0.45], "rot": [-0.5, 0, 0]}      # open book in both hands, tilted up to the face
HOLD_HAND = {"hand": "r", "offset": [0, -0.5, 0], "rot": [PI / 2, 0, 0]}           # closed book upright in one hand


def held(char, t0, t1, how):
    return {"char": char, "t": [t0, t1], **how}


# ---------------------------------------------------------------- the balloon (Benny's): held up, squeezed, grabbed, Bang
P([1.6, 1.9, 1.6], BEN0, "#D9262E", shape="sphere", id="balloon", noCollide=True, show=["L12-0.2", "L17@Bang"],
  hold=[held("benny", "L12-0.2", "L12@squeezed", {"hand": "r", "offset": [0, -3.2, 0], "rot": [0, 0, PI]}),
        held("benny", "L12@squeezed", "L16@grabbed+0.15", {"hand": "both", "offset": [0, 0.1, 0.85]}),
        held("me", "L16@grabbed+0.15", "L17@Bang", {"hand": "both", "offset": [0, 0.2, 0.95]})])
P([0.32, 0.28, 0.32], [0, -1.02, 0], "#B01E25", parent="balloon", shape="sphere")
P([0.06, 2.2, 0.06], [0, -2.2, 0], "#EEEEEE", parent="balloon", id="string", show=["L12-0.2", "L12@squeezed"])
P([0.5, 0.36, 0.1], [0.33, 0.4, 0.7], "#FFFFFF", parent="balloon", glow="#FFE6E6")
HUG_M = char_frame(ME1, yaw_center(0.6 * D))(0, 3.0, 1.0)
P([4.5, 4.5, 4.5], HUG_M, "#000", glow="#FFF2C0", shape="sphere", id="bang", show=["L17@Bang", "L17@Bang+0.18"], noCollide=True)
PARTICLES.append({"t": "L17@Bang", "count": 70, "pos": [HUG_M[0], HUG_M[1], HUG_M[2]], "radius": 0.4, "speed": [7, 13], "spread": 1, "drag": 1.4,
                  "gravity": 6, "life": [0.5, 1.0], "size": [0.3, 0.05], "colors": ["#FFF2C0", "#FFB43F", "#D9262E"], "blend": "add"})
for j in range(14):
    a = j / 14 * 2 * PI
    P([0.35, 0.12, 0.35], [HUG_M[0] + 0.6 * math.sin(a), HUG_M[1] + 0.3, HUG_M[2] + 0.6 * math.cos(a)], "#D9262E",
      show=["L17@Bang", "L18+0.5"], fall={"t": "L17@Bang", "g": 14, "spin": 4, "dx": 5 * math.sin(a), "dz": 5 * math.cos(a)}, noShadow=True, noCollide=True)
# the echo: glowing rings dropping down the well into the fog
for e in range(3):
    eid = f"echo{e}"
    t0 = f"L17@Bang+{0.05 + e * 0.25:.2f}"
    P([0.1, 0.1, 0.1], [0, -0.5, 0], "#000", glow="#FFE6B0", id=eid, show=[t0, "L18.end"],
      keys=[{"t": t0, "pos": [0, -0.5, 0]}, {"t": f"L18.end+{e * 0.3:.2f}", "pos": [0, -90, 0], "ease": "linear"}])
    for a in range(24):
        phi = a * 15 * D
        P([chord(42 - e * 2, 15) + 0.1, 0.7, 0.7], ring(phi, 42 - e * 2, 0), "#000", glow=NEON[e % 2], parent=eid, rotY=round(phi + PI, 4))

# ---------------------------------------------------------------- people turn into books
# the loud neighbour: poof, a red book floats up, the Librarian catches it and shelves it in bay 9
LOUD_C = [LOUD[0], 3.0, LOUD[2]]
poof(LOUD_C, "L9")
f9 = Fr(90 * D, R_WALL, 0)
LB_SHELF = f9.w(-2.0, 5.8 + 1.15, 2.05)
book("loudBook", "#C0392B", LOUD_C, yc_ := yaw_center(100 * D), show=["L9", "L31@Poof"],
     keys=[{"t": "L9", "pos": LOUD_C, "rotY": yc_}, {"t": "L9+0.55", "pos": [LOUD_C[0], 4.3, LOUD_C[2]], "rotY": yc_ + 2 * PI, "ease": "out"},
           {"t": "L9@shelf+0.35", "pos": LB_SHELF, "rotY": 90 * D + PI, "ease": "step"},
           {"t": "L31@Poof", "pos": LB_SHELF, "rotY": 90 * D + PI, "ease": "step"}],
     hold=[held("librarian", "L9+0.9", "L9@shelf+0.35", HOLD_HAND)])
# me: poof, a little yellow book; the Librarian catches it; next cut it's on the shelf in bay 1 (low, Benny's height)
ME_C = [ME1[0], 3.0, ME1[2]]
poof(ME_C, "L18", col="#FFE36B")
f1 = Fr(10 * D, R_WALL, 0)
MB_SHELF = f1.w(-2.5, 3.2 + 1.1, 2.0)
yme = yaw_center(0.6 * D)
book("myBook", "#F5CD30", ME_C, yme, size=(0.45, 1.9, 1.3), band="#0D69AC", show=["L18", "L23"],
     keys=[{"t": "L18", "pos": ME_C, "rotY": yme}, {"t": "L18+0.5", "pos": [ME_C[0], 4.2, ME_C[2]], "rotY": yme + 2 * PI, "ease": "out"},
           {"t": "L19-0.05", "pos": MB_SHELF, "rotY": 10 * D + PI, "ease": "step"}],
     hold=[held("librarian", "L19-0.35", "L19-0.05", HOLD_HAND)])
P([1.42, 0.14, 0.12], [0, 0.1, 0.62], "#A4BD47", parent="myBook")
# shelf glow behind my book so it reads in the wide shots
f1.P([1.4, 0.12, 0.12], [-2.5, 3.25, 2.55], "#000", glow="#FFE36B", show=["L19-0.05", "L23"])
# Benny reading my book out loud, then me popping out of it
open_book("myOpen", "#F5CD30", show=["L23", "L29@back"], hold=[held("benny", "L23", "L29@back", HOLD_BOOK)])
BEN_BOOK_C = [BEN_SHELF[0] * 0.985, 3.0, BEN_SHELF[2] * 0.985]
for k, (txt, t0, t1) in enumerate((("Page 1", "L23", "L24"), ("Page 200", "L24", "L24@Page:2"), ("Page 500", "L24@Page:2", "L28"), ("THE END", "L28", 999))):
    P([0.78, 1.1, 0.02], [0.41, 0.0, -0.1], "#000", parent="myOpen", rotY=round(PI + 0.28, 3), show=[t0, t1],
      text={"str": txt, "color": "#3A2A1A", "glow": "#2A1A10", "bg": "#F3E6C8", "font": "italic 800 {px}px Georgia, 'DejaVu Serif', serif"})
    P([0.78, 1.1, 0.02], [-0.41, 0.0, -0.1], "#000", parent="myOpen", rotY=round(PI - 0.28, 3), show=[t0, t1],
      text={"str": "...and then I", "color": "#5A4A3A", "glow": "#2A1A10", "bg": "#F3E6C8", "font": "italic 600 {px}px Georgia, 'DejaVu Serif', serif"})
P([0.9, 0.9, 0.05], [0.41, 0.05, -0.14], "#000", parent="myOpen", glow="#FFE36B", alpha=0.25, show=["L28@last", 999])   # the last page glows
poof([ME_BACK[0], 3.0, ME_BACK[2]], "L29", col="#FFE36B")
sparks([BEN_SHELF[0] * 0.975, 3.0, BEN_SHELF[2] * 0.975], "L23", "L28", 2, "benMine", 0.3)   # my book glowing as he reads

# the Librarian yells STOP: poof, she's a purple book; it drops to the floor; Benny reads it later; she's back at the end
LIB_YELL = at(19.5, 50.8)
LIB_C = [LIB_YELL[0], 5.2, LIB_YELL[2]]
poof(LIB_C, "L27", size=1.6, col=NEON[2])
LIB_FLOOR = [LIB_YELL[0], 1.05, LIB_YELL[2]]
book("libBook", "#6B3A7A", LIB_C, yaw_center(19.5 * D), size=(0.6, 2.1, 1.5), band="#FFD27A", show=["L27", "L30-0.05"],
     keys=[{"t": "L27", "pos": LIB_C, "rotY": yaw_center(19.5 * D)}, {"t": "L27+0.5", "pos": [LIB_C[0], 6.0, LIB_C[2]], "rotY": yaw_center(19.5 * D) + 2 * PI, "ease": "out"},
           {"t": "L27.end", "pos": LIB_FLOOR, "rotY": yaw_center(19.5 * D) + 2.6 * PI, "ease": "in"}])
open_book("libOpen", "#6B3A7A", w=1.0, h=1.4, show=["L30-0.05", "L32@Librarian"], hold=[held("benny", "L30-0.05", "L32@Librarian", HOLD_BOOK)])
poof([LIB_YELL[0], 5.0, LIB_YELL[2]], "L32@Librarian", size=1.5, col=NEON[2])
open_book("meRead", "#2E6B3A", show=["L30-0.05", "L33@loudest"], hold=[held("me", "L30-0.05", "L33@loudest", HOLD_BOOK)])

# ---------------------------------------------------------------- Benny reads every rule book (BOOKS shop), then the oldest one
open_book("benRead", "#2B4F8E", show=["L20", "L21"], hold=[held("benny", "L20", "L21", {**HOLD_BOOK, "rot": [-0.6, 0, 0]})])
fr_b = Fr(280 * D, 52.4, 0)
piles = [(-2.6, 0.2), (2.6, 0.0), (-2.2, 2.4), (2.0, 2.6), (0.2, 3.2), (-3.6, 1.4), (3.6, 1.4)]
for j, (px_, pz_) in enumerate(piles):
    for q in range(4 + j % 3):
        tshow = f"L20{0.15 + 0.12 * (j * 5 + q) % 2.4:+.2f}"
        fr_b.P([1.3, 0.38, 0.95], [px_ + rng.uniform(-0.12, 0.12), 0.19 + q * 0.4, -pz_], rng.choice(BOOKS),
               rot=rng.uniform(-0.25, 0.25), show=[tshow, "L22"], noShadow=False)
fr_b.P([0.4, 1.2, 0.4], [-3.6, 1.4 + 0.19 + 6 * 0.4 + 0.6, -1.4], "#000", glow=WARM_GLOW, show=["L20", "L22"], noCollide=True)   # a candle on a pile
# the oldest rule book, open on a tall stand; its last page says it
fl = Fr(286 * D, 54.4, 0)
fl.P([0.5, 2.0, 0.5], [0, 1.0, -0.4], WOOD_D)                                      # stand post
fl.P([1.8, 0.3, 1.2], [0, 0.15, -0.4], WOOD_D)
fl.P([5.6, 3.6, 0.3], [0, 3.6, -0.05], "#4A2A18")                                  # leather cover
for sx in (-1, 1):
    fl.P([2.6, 3.3, 0.2], [sx * 1.35, 3.6, 0.15], "#EDE0C0")                       # pages
fl.P([0.12, 3.3, 0.25], [0, 3.6, 0.2], "#B89A6A")                                  # the crease
for r in range(9):                                                                 # faded old text
    for sx in (-1, 1):
        if r < 7:
            continue
        fl.P([2.0, 0.07, 0.04], [sx * 1.35, 4.95 - r * 0.32, 0.27], "#6A5A45")
OLD_INK = "italic 700 {px}px Georgia, 'DejaVu Serif', serif"
text_sign(fl, "The Oldest Rule", -1.35, 4.75, 0.3, 2.3, 0.5, color="#4A2A18", font=OLD_INK)
text_sign(fl, "Read a book\nfrom start\nto finish,", -1.35, 3.6, 0.3, 2.3, 1.7, glow="#FFB43F", font=OLD_INK, show=["L21@found-0.2", 999])
text_sign(fl, "and the person\ninside comes\nback.", 1.35, 3.6, 0.3, 2.3, 1.7, glow=NEON[0], font=OLD_INK, show=["L21@found-0.2", 999])
fl.P([5.0, 2.0, 0.05], [0, 3.85, 0.33], "#000", glow="#FFE6A8", alpha=0.08, show=["L21@found-0.2", 999], noShadow=True)
lights.append({"pos": fl.w(0, 4.0, 2.5), "color": "#FFD38A", "intensity": 0.9, "range": 9})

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
near = [("nx0", 1, -14), ("nx1", 1, 12), ("nx2", -1, -8), ("nx3", -1, 16), ("nx4", 0, -16), ("nx5", 0, 14)]
for j, (nid, k, deg) in enumerate(near):
    p = at(deg, 53.3 if nid == "nx5" else 52.0, k * FH)
    chars[nid] = C(T(EXTRA_TORSO[(j + 3) % len(EXTRA_TORSO)], "#2B2B2B"), pos=p, yaw=round(deg * D + PI / 2, 4))
# people who got loud long ago: they come back out of their books at the end
returners = [("rx0", 0, 200.5, "L31@Poof:2"), ("rx1", 0, 159.5, "L31@Poof:3"), ("rx2", 1, 172, "L31@home-0.3"), ("rx3", -1, 191.5, "L31@home-0.2"),
             ("rx4", 1, 188, "L31@home-0.1"), ("rx5", -1, 165.5, "L31@home"), ("rx6", 2, 186, "L31@home-0.25"), ("rx7", 0, 210.5, "L31@home-0.15")]
for j, (rid, k, deg, t) in enumerate(returners):
    p = at(deg, 47.0, k * FH)
    chars[rid] = C(T(EXTRA_TORSO[(j + 5) % len(EXTRA_TORSO)], rng.choice(["#2B2B2B", "#3B3B6D", "#5A4632"])), pos=HIDE(j), yaw=yc(p),
                   **({"accessories": [["topHat"], ["longHair"], ["shortHair"], ["bunHair"]][j % 4]} if j % 2 == 0 else {}))
    poof([p[0], p[1] + 3.0, p[2]], t, size=0.9)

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
    M(nid, "L12@Squeak", p1, (deg + d8) * D + wy, "step")
    M(nid, "L13", p1, yaw_to(p1, ME0))
    M(nid, "L30-0.3", p1, yc(p1))
# the librarian: comes for the loud neighbour, poof, carries the book to the shelf, gone
M("librarian", "L6@Librarian-0.2", LIB_A, yaw_to(LIB_A, LIB_B), "step")
M("librarian", "L7@feet", LIB_B, yaw_to(LIB_A, LIB_B), "io")
M("librarian", "L8-0.1", LIB_B, yaw_to(LIB_B, LOUD))
M("librarian", "L9+0.7", LIB_B, yaw_to(LIB_B, LIB_SHELF9), "out")
M("librarian", "L9@shelf-0.15", LIB_SHELF9, yout(LIB_SHELF9), "linear")
M("librarian", "L10-0.05", HIDE(20), 0, "step")
# ...and later walks along the ring toward Benny
M("librarian", "L14-0.4", LIB_PATH[0], 60 * D - PI / 2, "step")
for j in range(1, len(LIB_PATH)):
    a = (60 - 10 * j) * D
    M("librarian", f"L14{-0.4 + j * 0.62:+.2f}" if j < 4 else f"L15{(j - 4) * 0.55:+.2f}", LIB_PATH[j], a - PI / 2, "linear")
M("librarian", "L15.end", LIB_END, yaw_to(LIB_END, BEN0), "out")
M("librarian", "L16@grabbed+0.3", LIB_END, yaw_to(LIB_END, ME1))
M("librarian", "L18+0.1", LIB_CATCH, yaw_to(LIB_CATCH, ME1), "out")
M("librarian", "L19-0.05", HIDE(20), 0, "step")
# ...she finds Benny reading, walks up and yells STOP: poof, a book; she's back when Benny reads her
LIB_IN = at(44, 49.8)
M("librarian", "L25-0.3", LIB_IN, yaw_to(LIB_IN, LIB_YELL), "step")
M("librarian", "L25.end", LIB_YELL, yaw_to(LIB_YELL, BEN_SHELF), "linear")
M("librarian", "L26", LIB_YELL, yaw_to(LIB_YELL, BEN_SHELF))
M("librarian", "L27+0.02", HIDE(20), 0, "step")
M("librarian", "L32@Librarian", LIB_YELL, yaw_to(LIB_YELL, BEN_SHELF), "step")
# the loud neighbour: a book from L9 until the first Poof of the ending, then out again in front of the shelf
M("loud", "L9+0.02", HIDE(21), 0, "step")
LOUD_BACK = at(95.5, 53.4)
M("loud", "L31@Poof", LOUD_BACK, yc(LOUD_BACK), "step")
poof([LOUD_BACK[0], 3.0, LOUD_BACK[2]], "L31@Poof")
# returners pop out of their books
for j, (rid, k, deg, t) in enumerate(returners):
    M(rid, t, at(deg, 47.0, k * FH), yc(at(deg, 47.0, k * FH)), "step")
# everyone on our floor turns to stare at us, then back to the well to read
for cid, p in (("baker", BAKER), ("barber", BARBER), ("owner", OWNER), ("party1", PARTY[0]), ("party2", PARTY[1]), ("party3", PARTY[2])):
    M(cid, "L12@Squeak", p, yc(p) if cid != "owner" else yaw_to(OWNER, DOG), "step")
    M(cid, "L13-0.1", p, yaw_to(p, ME0))
    M(cid, "L30-0.3", p, yc(p))
for cid, p, k, deg in extras:
    M(cid, "L12@Squeak", p, yc(p), "step")
    M(cid, "L13-0.1", p, yaw_to(p, ME0))
    M(cid, "L30-0.3", p, yc(p))
# me: step toward Benny to grab the balloon; a book from L18; back out in front of Benny at L24
M("me", "L16@grabbed-0.2", ME0, yc(ME0))
M("me", "L16@grabbed+0.2", ME1, yc(ME1))
M("me", "L17", ME1, yaw_to(ME1, LIB_END))
M("me", "L18+0.02", HIDE(22), 0, "step")
M("me", "L29", ME_BACK, yaw_to(ME_BACK, BEN_SHELF), "step")
M("me", "L30-0.2", ME_BACK, yc(ME_BACK))
# Benny
M("benny", "L14.end", BEN0, yc(BEN0), "step")
M("benny", "L15", BEN0, yaw_to(BEN0, LIB_END))
M("benny", "L19-0.05", BEN_SHELF, yout(BEN_SHELF), "step")
M("benny", "L20-0.05", BEN_READ, yc(BEN_READ), "step")
M("benny", "L21-0.05", BEN_LECT, yout(BEN_LECT), "step")
M("benny", "L23-0.05", BEN_SHELF, yc(BEN_SHELF), "step")
M("benny", "L29@back", BEN_SHELF, yaw_to(BEN_SHELF, ME_BACK))
M("benny", "L30-0.2", BEN_SHELF, yc(BEN_SHELF))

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
A("loud", "laugh", "L6-0.3", "L7@tall")
F("loud", "laugh", "L6-0.3", "L7")
A("loud", "scared", "L7@tall", "L9")
F("loud", "scared", "L7", "L9")
A("librarian", "walk", "L6@Librarian-0.2", "L7@feet", 0.15)
A("librarian", "shush", "L8-0.15", "L8.end+0.3", 0.12)
F("librarian", "angry", "L8-0.1", "L9")
F("librarian", "smug", "L7", "L8-0.1")
A("librarian", "carry", "L9+0.5", "L9@shelf-0.15", 0.15)
A("librarian", "walk", "L9+0.7", "L9@shelf-0.15", 0.1)
A("librarian", "shelve", "L9@shelf-0.15", "L10", 0.15)
F("librarian", "smug", "L9", "L10")
A("me", "think", "L10@quietest", "L10.end")
F("me", "smug", "L10@quietest", "L10.end")
A("benny", "jump", "L11@Benny", "L11@Benny+0.55", 0.05)
A("benny", "jump", "L11@much", "L11.end+0.3", 0.05)
F("benny", "laugh", "L11", "L12")
A("benny", "holdUp", "L12-0.2", "L12@squeezed", 0.15)
F("benny", "happy", "L12", "L12@squeezed")
A("benny", "hug", "L12@squeezed", "L16@grabbed+0.1", 0.12)
F("benny", "evil", "L12@squeezed", "L13")
F("benny", "nervous", "L13", "L15")
A("me", "shocked", "L12@Squeak", "L13.end", 0.1)
F("me", "shocked", "L12@Squeak", "L14")
for cid in ("baker", "barber", "owner", "party1", "party2", "party3"):
    A(cid, "shocked", "L12@Squeak+0.1", "L14", 0.15)
    F(cid, "shocked", "L12@Squeak+0.1", "L14")
for cid, *_ in extras:
    A(cid, "shocked", "L12@Squeak+0.2", "L14", 0.2)
A("librarian", "walk", "L14-0.4", "L15.end", 0.15)
F("librarian", "angry", "L14", "L18")
A("benny", "scared", "L16@grabbed+0.1", "L19-0.05", 0.15)
F("benny", "scared", "L15", "L18")
A("me", "hug", "L16@grabbed+0.1", "L17@Bang+0.05", 0.12)
F("me", "angry", "L16@grabbed", "L17@Bang")
A("me", "shocked", "L17@Bang", "L18", 0.05)
F("me", "shocked", "L17@Bang", "L18")
A("librarian", "shocked", "L17@Bang", "L18", 0.05)
A("librarian", "carry", "L19-0.45", "L19", 0.15)
F("librarian", "evil", "L18", "L19")
F("benny", "crying", "L18", "L20")
A("benny", "sad", "L19-0.05", "L20", 0.2)
A("benny", "read", "L20", "L21", 0.15)
F("benny", "nervous", "L20", "L21@found")
A("benny", "think", "L21", "L21@found", 0.15)
A("benny", "shocked", "L21@found", "L22.end", 0.1)
F("benny", "shocked", "L21@found", "L22@comes")
F("benny", "happy", "L22@comes", "L24")
A("benny", "read", "L23", "L29@back", 0.15)
F("benny", "nervous", "L24", "L26")
A("benny", "scared", "L26", "L27.end", 0.1)
F("benny", "scared", "L26", "L27")
F("benny", "shocked", "L27", "L28")
F("benny", "angry", "L28", "L29@back")
A("librarian", "walk", "L25-0.3", "L25.end", 0.15)
F("librarian", "angry", "L25", "L27")
A("librarian", "point", "L26@STOP-0.1", "L27", 0.08)
A("librarian", "shocked", "L32@Librarian", "L32.end", 0.1)
F("librarian", "happy", "L32@Librarian", "L33.end+2")
A("benny", "read", "L30-0.05", "L32@Librarian", 0.15)
F("benny", "happy", "L30", "L32@Librarian")
A("benny", "cheer", "L32@Librarian+0.1", "L33.end+2", 0.1)
A("me", "read", "L30-0.05", "L33@loudest", 0.15)
A("benny", "cheer", "L29@back", "L30-0.2", 0.1)
F("benny", "crying", "L29@back", "L30")
A("me", "hug", "L29@back-0.1", "L30-0.2", 0.1)
F("me", "happy", "L29", "L33.end+2")
# the whole library reads out loud
readers = ["baker", "barber", "owner", "party1", "party2", "party3"] + [n for n, *_ in near] + [c for c, *_ in extras]
for j, cid in enumerate(readers):
    bid = f"rb{j}"
    open_book(bid, rng.choice(BOOKS), show=["L30-0.3", "L33@loudest"], hold=[held(cid, "L30-0.3", "L33@loudest", HOLD_BOOK)])
    A(cid, "readAloud", "L30-0.3", "L33@loudest", 0.15)
    if cid not in ("me", "benny"):
        F(cid, "laugh", "L30-0.3", "L33.end+2")
for cid, p, k, deg in extras[:10]:
    sparks([p[0] * 0.97, p[1] + 3.6, p[2] * 0.97], "L30", "L33.end+2", 4, cid, 0.3)
for cid, p in (("baker", BAKER), ("party2", PARTY[1]), ("barber", BARBER)):
    sparks([p[0] * 0.97, 3.6, p[2] * 0.97], "L30", "L33.end+2", 5, cid, 0.3)
sparks([BEN_SHELF[0] * 0.975, 3.0, BEN_SHELF[2] * 0.975], "L30", "L33.end+2", 5, "ben2", 0.3)
for cid, *_ in returners:
    A(cid, "cheer", "L31@home", "L33.end+2", 0.1)
    F(cid, "laugh", "L31@home", "L33.end+2")
A("loud", "cheer", "L31@Poof+0.1", "L33.end+2", 0.1)
F("loud", "happy", "L31@Poof", "L33.end+2")
F("librarian", "laugh", "L33@loudest", "L33.end+2")
for cid in readers + ["librarian", "me"]:
    A(cid, "cheer", "L33@loudest", "L33.end+2", 0.1)
F("benny", "laugh", "L33@loudest", "L33.end+2")
F("me", "laugh", "L33@loudest", "L33.end+2")
# confetti all down the well
for j in range(110):
    a, r = rng.uniform(0, 2 * PI), rng.uniform(4, 40)
    t0 = f"L33@loudest{rng.uniform(-0.1, 1.0):+.2f}"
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


def mix(a, b, w):
    return [a[k] + (b[k] - a[k]) * w for k in range(3)]


LIB_HEAD, BEN_HEAD = 8.0, 3.35
SNAP = {"amp": 0.45, "dur": 0.7}
LB = book_c = [LB_SHELF[0], LB_SHELF[1], LB_SHELF[2]]
L = [
    # 0 the rule in one picture: the giant round library, floors above and below fading into fog
    (["establish", "establish"], [[0, 2, 52], [0, 2, 52]], [
        cam([-17, 8, -34], [0, -1, 46], 64, endPos=[-12, 6.5, -20], endTarget=[0, 0, 50]),
        cam(at(-30, 46.8, 7), at(4, 53, 3), 56, endPos=at(-24, 47.2, 6.5), endTarget=at(8, 53, 3))], None),
    # 1 nobody makes a sound: the QUIET sign across the well, then me: shh
    (["establish", "close"], ["quiet", "me"], [cam([4, 15, 4], at(180, 56, 17.9), 40, endPos=[3, 15.5, -8], endTarget=at(180, 56, 17.9)), E], ["quiet"]),
    # 2 floors forever: straight down the well into the fog, then up
    (["establish", "establish"], [[0, -60, 0], [0, 60, 0]], [
        cam(at(0, 38, 9), [0, -90, -30], 66, endPos=at(0, 36, 7), endTarget=[0, -100, -28]),
        cam(at(180, 40, -6), [0, 90, 10], 64, endPos=at(180, 38, -7), endTarget=[0, 95, 12])], None),
    # 3 a ring of houses, shops, even a school
    (["establish", "establish"], [[0, 0, 0], [0, 0, 0]], [
        cam(at(-12, 45.5, 6.5), at(14, 59, 6), 58, endPos=at(4, 45.5, 6.5), endTarget=at(30, 59, 6)),
        cam(at(110, 38, 5.5), at(110, 60, 7), 50, endPos=at(110, 41, 5.8), endTarget=at(110, 60, 7.2))], None),
    # 4 the bakery: soft bread only
    (["medium", "close"], ["baker", "bread"], [cam(at(14, 39, 7.0), at(20, 56, 4.6), 46, endPos=at(14.5, 41, 6.8)),
                                               cam(at(15.5, 49, 5.2), at(20, 54, 4.0), 44, endPos=at(16.5, 50.5, 5.0))], ["baker", "bread"]),
    # 5 dogs bark in sign language
    (["low", "medium"], ["dog", "owner"], [cam(at(43, 46.5, 2.0), [DOG[0], 2.0, DOG[2]], 48, endPos=at(43.6, 47.6, 2.0)), E], ["dog"]),
    # 6 if anyone gets loud... the Librarian comes
    (["medium", "wide"], ["loud", "librarian"], [E, cam(at(90, 47.5, 5.5), at(118, 50.2, 5.0), 50, endPos=at(91, 47.8, 5.5), endTarget=at(110, 50.4, 5.0))], ["loud"]),
    # 7 nine feet tall, one word: low angle up at her, then her over the loud neighbour
    (["low", "two"], ["librarian", "librarian"], [cam(at(95, 49, 1.3), [LIB_B[0], 6.0, LIB_B[2]], 60, endPos=at(96, 49.3, 1.3), endTarget=[LIB_B[0], 6.3, LIB_B[2]]),
                                                 cam(at(98.5, 57.0, 5.8), [LIB_B[0], 6.4, LIB_B[2]], 56, endPos=at(98.8, 56.6, 5.8))], None),
    # 8 Shhh.
    (["face"], ["librarian"], [face_cam(LIB_B, yaw_to(LIB_B, LOUD), 9.0, LIB_HEAD - 0.6, 38, side=0.3, up=-0.4, shake=3)], None),
    # 9 Poof. You're a book, on her shelf forever: the poof, then she shelves it
    (["medium", "wide"], ["loud", "librarian"], [
        cam(at(100, 45.8, 4.2), [LOUD[0], 3.4, LOUD[2]], 50, endPos=at(100, 46.6, 4.3), endTarget=[LOUD[0], 3.8, LOUD[2]], snap=SNAP),
        cam(at(80, 50.5, 7.4), [LB_SHELF[0] * 0.98, 6.6, LB_SHELF[2] * 0.98], 54, endPos=at(81, 50.8, 7.3))], ["loudBook"]),
    # 10 me, the quietest kid on floor 4,012
    (["close", "establish"], ["me", "floorNum"], [E, cam(at(-6, 31, 6.5), at(0, 58, 8.5), 56, endPos=at(-5, 34, 6.5), endTarget=at(0, 58, 9))], ["floorNum", "me"]),
    # 11 my little brother Benny? not so much
    (["medium", "two"], ["benny", "benny"], [E, E], ["benny"]),
    # 12 he squeezed a balloon. Squeak.
    (["low", "face"], ["benny", "benny"], [E, face_cam(BEN0, yc(BEN0), 6.0, BEN_HEAD - 0.6, 46, side=0.5, up=2.6)], ["balloon"]),
    # 13 every floor froze, thousands of faces: over our heads across the well, then the neighbours on our floor
    (["establish", "medium"], [[0, 0, -46], "party2"], [cam(at(0, 58.5, 6.6), at(180, 46, 2.0), 34, endPos=at(0, 57.5, 6.5), endTarget=at(180, 46, 2.4)), E], None),
    # 14 footsteps: tap, tap, tap
    (["low", "side", "face"], ["librarian", "librarian", "benny"], [
        cam(at(36, 46.5, 1.4), at(52, 49.6, 5.0), 54, endPos=at(37, 46.8, 1.4)),
        cam(at(16, 47.5, 4.5), at(36, 49.8, 4.6), 50, endPos=at(17, 47.7, 4.5), endTarget=at(32, 49.8, 4.6)),
        face_cam(BEN0, yc(BEN0) - 0.5, 5.2, BEN_HEAD, 40, side=0.0, up=0.2)], None),
    # 15 walking straight toward Benny
    (["two", "face"], ["librarian", "benny"], [cam(at(-16, 46.5, 4.6), at(2, 52, 4.2), 50, endPos=at(-14, 47, 4.6)),
                                         face_cam(BEN0, yaw_to(BEN0, LIB_END), 5.2, BEN_HEAD, 40, side=0.35, up=0.2)], None),
    # 16 I grabbed the balloon and hugged it hard
    (["medium", "close"], ["me", "me"], [E, face_cam(ME1, yc(ME1), 8.0, 3.4, 46, side=-0.75, up=1.8)], ["balloon"]),
    # 17 Bang!
    (["close"], ["me"], [{"shake": 4, "snap": {"amp": 1.0, "dur": 0.9}}], ["bang"]),
    # 18 Poof. I was a little yellow book: the poof on me, then the Librarian holding me up
    (["close", "low"], ["me", "librarian"], [
        cam(mix(ME1, [0, 0, 0], 0.13)[:1] + [3.6] + mix(ME1, [0, 0, 0], 0.13)[2:], [ME1[0], 3.4, ME1[2]], 50, snap=SNAP),
        cam(mix(LIB_CATCH, ME1, 1.9)[:1] + [3.4] + mix(LIB_CATCH, ME1, 1.9)[2:], [mix(ME1, LIB_CATCH, 0.4)[0], 5.6, mix(ME1, LIB_CATCH, 0.4)[2]], 62,
            endPos=mix(LIB_CATCH, ME1, 1.75)[:1] + [3.5] + mix(LIB_CATCH, ME1, 1.75)[2:])], ["myBook"]),
    # 19 Benny didn't scream: Benny's face (crying), then over his shoulder to me on the shelf
    (["face", "two"], ["benny", "benny"], [
        face_cam(BEN_SHELF, yout(BEN_SHELF), 2.6, BEN_HEAD - 0.4, 46, side=0.2, up=-0.5, push=0.1),
        cam(mix(BEN_SHELF, [0, 0, 0], 0.06)[:1] + [4.6] + mix(BEN_SHELF, [0, 0, 0], 0.06)[2:], [MB_SHELF[0], 3.6, MB_SHELF[2]], 44,
            endPos=mix(BEN_SHELF, [0, 0, 0], 0.05)[:1] + [4.6] + mix(BEN_SHELF, [0, 0, 0], 0.05)[2:])], ["myBook"]),
    # 20 He just read, every rule book: Benny reading, then the piles growing around him
    (["close", "establish"], ["benny", "benny"], [
        face_cam(BEN_READ, yc(BEN_READ), 4.6, BEN_HEAD - 0.4, 44, side=0.35, up=0.5),
        cam(at(280, 44.5, 7.5), [BEN_READ[0], 1.6, BEN_READ[2]], 50, endPos=at(280, 45.5, 8.5))], None),
    # 21 on the last page of the oldest one, he found it: over Benny's shoulder at the giant book, then his face
    (["two", "face"], ["benny", "benny"], [
        cam(at(282.5, 48.8, 5.0), fl.w(0, 3.6, 0), 50, endPos=at(283, 49.4, 4.9)),
        face_cam(BEN_LECT, yout(BEN_LECT), 2.0, BEN_HEAD, 46, side=0.2, up=0.1)], None),
    # 22 "Reading out loud is always allowed." the page itself
    (["establish"], [fl.w(0, 3.85, 0)], [cam(fl.w(-1.3, 3.85, 6.3), fl.w(-1.3, 3.85, 0), 46, endPos=fl.w(1.3, 3.85, 6.0), endTarget=fl.w(1.3, 3.85, 0))], None),
    # 23 he opened my book to page one: Benny with the book, then over his shoulder onto the page
    (["medium", "close"], ["benny", "myOpen"], [
        cam([BEN_SHELF[0] * 0.9, 2.4, BEN_SHELF[2] * 0.9], [BEN_SHELF[0], 3.0, BEN_SHELF[2]], 46, endPos=[BEN_SHELF[0] * 0.92, 2.5, BEN_SHELF[2] * 0.92]),
        cam(at(13.6, 56.9, 3.9), at(12.3, 54.6, 1.9), 40, endPos=at(13.4, 56.6, 3.7))], ["myOpen"]),
    # 24 page two hundred, page five hundred: tired Benny, then the page again
    (["close", "close"], ["benny", "myOpen"], [
        face_cam(BEN_SHELF, yc(BEN_SHELF), 4.0, BEN_HEAD - 0.4, 44, side=-0.3, up=0.3),
        cam(at(11.6, 56.9, 3.9), at(12.6, 54.6, 1.9), 40, endPos=at(11.8, 56.6, 3.7))], None),
    # 25 then the Librarian found him: from behind Benny, she comes along the ring; then low on her
    (["two", "low"], ["librarian", "librarian"], [
        cam(at(9.5, 57.0, 4.4), at(26, 50.4, 5.0), 50, endPos=at(10.0, 56.8, 4.4), endTarget=at(22, 50.6, 5.0)),
        cam(mix(LIB_YELL, BEN_SHELF, 0.55)[:1] + [1.3] + mix(LIB_YELL, BEN_SHELF, 0.55)[2:], [LIB_YELL[0], 6.4, LIB_YELL[2]], 60)], None),
    # 26 She yelled, STOP!
    (["face"], ["librarian"], [face_cam(LIB_YELL, yaw_to(LIB_YELL, BEN_SHELF), 7.5, LIB_HEAD - 0.6, 40, side=0.25, up=-0.6, shake=4, snap={"amp": 1.0, "dur": 0.9})], None),
    # 27 Poof. The Librarian was a book: the poof, then the purple book on the floor with Benny behind it
    (["medium", "low"], ["libBook", "benny"], [
        cam(mix(LIB_YELL, BEN_SHELF, 1.3)[:1] + [4.6] + mix(LIB_YELL, BEN_SHELF, 1.3)[2:], [LIB_YELL[0], 5.0, LIB_YELL[2]], 56, snap=SNAP),
        cam(mix(LIB_YELL, BEN_SHELF, -0.35)[:1] + [0.9] + mix(LIB_YELL, BEN_SHELF, -0.35)[2:], mix([LIB_YELL[0], 1.3, LIB_YELL[2]], [BEN_SHELF[0], 2.4, BEN_SHELF[2]], 0.4), 54)], ["libBook"]),
    # 28 Benny turned the very last page: THE END, then his face
    (["close", "face"], ["myOpen", "benny"], [
        cam(at(13.6, 56.9, 3.9), at(12.3, 54.6, 1.9), 38, endPos=at(13.4, 56.5, 3.6)),
        face_cam(BEN_SHELF, yc(BEN_SHELF), 3.0, BEN_HEAD - 0.3, 44, side=0.3, up=0.0)], ["myOpen"]),
    # 29 Poof. I was back.
    (["two"], ["me"], [cam([ME_BACK[0] * 0.88 + BEN_SHELF[0] * 0.0, 3.6, ME_BACK[2] * 0.88], mix([ME_BACK[0], 3.2, ME_BACK[2]], [BEN_SHELF[0], 2.6, BEN_SHELF[2]], 0.4), 52,
                           endPos=[ME_BACK[0] * 0.9, 3.5, ME_BACK[2] * 0.9], snap=SNAP)], ["benny"]),
    # 30 then we read every book in the library: across the well, then me and Benny reading
    (["establish", "two"], [[0, 0, -46], "benny"], [
        cam(at(8, 47, 7.5), at(180, 46, 3.0), 40, endPos=at(8, 46, 7.0), endTarget=at(180, 46, 3.6)),
        cam(at(14, 50.2, 3.6), mix([BEN_SHELF[0], 2.6, BEN_SHELF[2]], [ME_BACK[0], 3.0, ME_BACK[2]], 0.5), 50, endPos=at(14, 50.8, 3.5))], None),
    # 31 Poof, poof, poof: everyone came home (the loud neighbour first, then across the well)
    (["medium", "establish"], ["loud", [0, 0, -46]], [
        cam(at(95.5, 45.4, 4.4), [LOUD_BACK[0], 3.4, LOUD_BACK[2]], 52, endPos=at(95.5, 46.4, 4.4), snap=SNAP),
        cam(at(10, 44.5, 9.5), at(186, 46, 3.0), 44, endPos=at(10, 44.0, 10.5), endTarget=at(186, 46, 5.0))], ["loud"]),
    # 32 Even the Librarian: Benny and her book, poof, she's back (smiling)
    (["two"], ["librarian"], [cam(mix(LIB_YELL, BEN_SHELF, 1.35)[:1] + [3.2] + mix(LIB_YELL, BEN_SHELF, 1.35)[2:], [LIB_YELL[0] * 0.6 + BEN_SHELF[0] * 0.4, 4.6, LIB_YELL[2] * 0.6 + BEN_SHELF[2] * 0.4], 60, snap=SNAP)], None),
    # 33 now it's the loudest library: the LOUD! sign, then a crane up the well over everyone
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
        "sky": ["#2E2133", "#5E4560"], "fog": [70, 240],
        "ambient": 0.62, "ambientSky": "#FFD9A8", "ambientGround": "#6A4630",
        "key": 1.2, "keyColor": "#FFD39A", "keyDir": [-0.55, -1, -0.35],
        "fill": 0.55, "fillColor": "#FFE2C0", "rim": 0.9, "rimColor": "#FF9FD0",
        "shadowDarkness": 0.45, "glow": 0.35, "exposure": 0.92, "contrast": 1.3,
        "bloom": {"threshold": 0.82, "weight": 0.15},
        "particles": {"count": 90, "color": "#FFE2A8", "area": [40, 14, 40], "size": 0.05},
    },
    "environment": {"ground": False, "sky": ["#2E2133", "#5E4560"]},
    "heightFog": {"below": [-4, -58], "max": 1.0, "above": [36, 150], "aboveMax": 1.0},
    "openShake": {"style": "snap", "dur": 0.9},
    "pitch": {"ratio": 1.3, "method": "resample"},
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
    "particles": PARTICLES,
    "lights": lights,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")
json.dump(script, open(out, "w"), separators=(",", ":"))
print(f"wrote {out}: {len(dialogue)} lines{'' if fresh else ' (first pass, no timeline yet)'}, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves, {os.path.getsize(out) // 1024} KB")
