"""Elevator lobby set: a bright hotel/office lobby with one working elevator (two sliding door leaves, a cab with a button
panel inside) and a call panel (up/down) on the wall to the right of the door, plus a second, closed elevator on the left.

Import with `from sets.elevator import *` (repo root on sys.path). Gives PROPS, P(), box(), the measurements below,
door_leaves(keys_l, keys_r) to add the two sliding leaves with their keys, and make_decals(dir) to write the panel PNGs.

Coordinates (studs, a character is ~5 tall): the elevator wall is z 0..0.5 (lobby side faces +z); the lobby is z > 0.5;
the cab is behind it, interior x -3.8..3.8, z -7.6..-0.6. Door hole x -2.5..2.5, y 0..7.5. +x is screen right from the lobby.
"""
import math
import os

PI = math.pi
LX0, LX1, LZ1, LH = -14.0, 14.0, 20.0, 11.0     # lobby box (z from the elevator wall's face, 0.5)
WZ0, WZ1 = 0.0, 0.5                               # elevator wall
DW, DH = 2.5, 7.5                                 # door hole half width, height
CX, CZ0, CZ1, CH = 3.8, -7.6, -0.6, 8.6           # cab interior half width, back/front z, height
F = 0.04

WALL = "#E9E2D3"        # warm cream lobby walls
WALL_LOW = "#8E6F55"    # wood wainscot
FLOOR = "#CFC6B6"       # light stone floor
FLOOR_D = "#B9AF9C"
CEIL = "#F6F3EC"
STEEL = "#B8BDC2"
STEEL_D = "#8F959B"
STEEL_L = "#D6DADE"
CAB_WALL = "#C9B79A"    # warm wood-look cab panels
CAB_FLOOR = "#5A4A3C"
GOLD = "#C9A45C"

PROPS = []


def P(size, pos, color=None, name="", **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    if name:
        p["name"] = name
    p.update(kw)
    PROPS.append(p)
    return p


def box(x0, x1, y0, y1, z0, z1, color, name="", **kw):
    return P([x1 - x0, y1 - y0, z1 - z0], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], color, name, **kw)


# ================================================================== lobby shell
box(LX0, LX1, F - 0.44, F, WZ1, LZ1, FLOOR, "lobby floor", floor=True, noShadow=True)
for zs in (4.0, 8.5, 13.0, 17.5):   # darker stone strips across the floor
    box(LX0, LX1, F, F + 0.035, zs, zs + 0.4, FLOOR_D, "floor strip", noShadow=True, noCollide=True)
box(LX0 - 0.5, LX1 + 0.5, LH, LH + 0.5, CZ0 - 0.5, LZ1 + 0.5, CEIL, "ceiling")
box(LX0 - 0.5, LX0, 0, LH, WZ1, LZ1, WALL, "left wall")
box(LX1, LX1 + 0.5, 0, LH, WZ1, LZ1, WALL, "right wall")
box(LX0 - 0.5, LX1 + 0.5, 0, LH, LZ1, LZ1 + 0.5, WALL, "back wall")
# elevator wall with the door hole
box(LX0 - 0.5, -DW, 0, LH, WZ0, WZ1, WALL, "elev wall L")
box(DW, LX1 + 0.5, 0, LH, WZ0, WZ1, WALL, "elev wall R")
box(-DW, DW, DH, LH, WZ0, WZ1, WALL, "elev wall over door")
# wood wainscot along the elevator wall (stops at the door frame)
box(2.95, LX1, 0, 2.6, WZ1, WZ1 + 0.12, WALL_LOW, "wainscot R", noCollide=True)
box(2.95, LX1, 2.6, 2.75, WZ1, WZ1 + 0.18, "#6E533E", "wainscot cap R", noCollide=True)
# steel door frame on the lobby side
box(-DW - 0.45, -DW, 0, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "jamb L")
box(DW, DW + 0.45, 0, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "jamb R")
box(-DW, DW, DH, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "frame top")
# floor indicator above the door
box(-0.9, 0.9, 8.3, 9.1, WZ1, WZ1 + 0.08, "#1C1C1E", "indicator")
P([1.6, 0.6, 0.01], [0, 8.7, WZ1 + 0.14], None, "indicator decal", decal="/shorts/hold-elevator/indicator.png", rotY=PI)

# call panel (up / down) right of the door
CALL_X, CALL_Y = 3.6, 3.4          # centre of the plate on the wall face
UP_Y, DOWN_Y = CALL_Y + 0.2, CALL_Y - 0.2
box(CALL_X - 0.26, CALL_X + 0.26, CALL_Y - 0.5, CALL_Y + 0.5, WZ1, WZ1 + 0.06, STEEL_L, "call plate", noCollide=True)
P([0.5, 1.0, 0.01], [CALL_X, CALL_Y, WZ1 + 0.12], None, "call decal", decal="/shorts/hold-elevator/call.png", rotY=PI)

# a second elevator (closed, decoration) on the left
E2 = -8.5
for x0, x1 in ((LX0, E2 - 2.95), (E2 + 2.95, -2.95)):
    box(x0, x1, 0, 2.6, WZ1, WZ1 + 0.12, WALL_LOW, "wainscot L", noCollide=True)
    box(x0, x1, 2.6, 2.75, WZ1, WZ1 + 0.18, "#6E533E", "wainscot cap L", noCollide=True)
box(E2 - 2.95, E2 - 2.5, 0, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "e2 jamb L")
box(E2 + 2.5, E2 + 2.95, 0, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "e2 jamb R")
box(E2 - 2.5, E2 + 2.5, DH, DH + 0.45, WZ1, WZ1 + 0.14, STEEL, "e2 frame top")
box(E2 - 2.5, E2 - 0.02, 0, DH, WZ1, WZ1 + 0.1, STEEL_L, "e2 leaf L")
box(E2 + 0.02, E2 + 2.5, 0, DH, WZ1, WZ1 + 0.1, STEEL_L, "e2 leaf R")
box(E2 - 0.9, E2 + 0.9, 8.3, 9.1, WZ1, WZ1 + 0.08, "#1C1C1E", "e2 indicator")

# plants in pots, a bench, ceiling lights
for px, pz in ((-12.4, 3.2), (12.4, 3.2)):
    P([1.6, 2.0, 1.6], [px, 1.0, pz], "#3B3B3F", "pot", shape="cylinder")
    P([2.6, 3.0, 2.6], [px, 3.6, pz], "#3F7A3A", "leaves", shape="sphere", noCollide=True)
    P([1.8, 2.2, 1.8], [px + 0.3, 5.0, pz - 0.2], "#4E8C45", "leaves top", shape="sphere", noCollide=True)
box(9.0, 12.5, 0, 1.7, 8.0, 9.6, "#6E533E", "bench")
box(9.0, 12.5, 1.7, 2.0, 8.0, 9.6, "#8A6A4E", "bench top", noCollide=True)
for lx in (-8.0, 0.0, 8.0):
    for lz in (4.0, 12.0):
        box(lx - 1.3, lx + 1.3, LH - 0.12, LH, lz - 1.3, lz + 1.3, "#FFF4DC", "ceiling light", glow="#FFF1D6")

# ================================================================== cab
box(-CX, CX, F - 0.4, 0.07, CZ0, CZ1, CAB_FLOOR, "cab floor", floor=True, noShadow=True)
box(-DW, DW, F - 0.4, 0.06, CZ1, WZ1, STEEL_D, "sill", floor=True, noShadow=True)
box(-CX - 0.3, -CX, 0, CH, CZ0 - 0.3, CZ1, CAB_WALL, "cab wall L")
box(CX, CX + 0.3, 0, CH, CZ0 - 0.3, CZ1, CAB_WALL, "cab wall R")
box(-CX, CX, 0, CH, CZ0 - 0.3, CZ0, CAB_WALL, "cab back")
box(-CX - 0.3, CX + 0.3, CH, CH + 0.3, CZ0 - 0.3, -0.3, STEEL_L, "cab ceiling", flat=True)
box(-2.0, 2.0, CH - 0.08, CH, -5.6, -2.4, "#FFF6E0", "cab light", glow="#FFF3DA")
# cab front wall (around the door, inside face z = CZ1)
box(-CX, -DW, 0, CH, CZ1, -0.3, STEEL, "cab front L")
box(DW, CX, 0, CH, CZ1, -0.3, STEEL, "cab front R")
box(-DW, DW, DH, CH, CZ1, -0.3, STEEL, "cab front top")
# panels, handrail, mirror
box(-2.9, 2.9, 3.9, 7.6, CZ0, CZ0 + 0.05, "#DCE3E6", "mirror")
box(-3.2, 3.2, 3.05, 3.2, CZ0 + 0.3, CZ0 + 0.42, GOLD, "handrail", noCollide=True)
for hx in (-2.9, 2.9):
    box(hx - 0.06, hx + 0.06, 3.07, 3.18, CZ0, CZ0 + 0.3, GOLD, "rail bracket", noCollide=True)
box(-CX, -CX + 0.05, 1.2, 7.4, CZ0 + 0.6, -3.0, "#D8C8AE", "side panel", noCollide=True)
box(CX - 0.05, CX, 1.2, 7.4, CZ0 + 0.6, CZ1 - 0.6, "#D8C8AE", "side panel", noCollide=True)
# button panel inside, on the cab's left wall (x = -CX, facing +x) near the door: someone pressing it stands facing the door,
# right arm out to the side, so a camera in the lobby to the right sees both the face and the panel
PZ = -2.2                          # plate centre z
PXF = -CX + 0.13                   # x of the plate's face (the decal sits 0.04 in front)
OPEN_Y, CLOSE_Y = 3.9, 3.3         # the open (<|>) and close (>|<) buttons (big: radius 0.2)
box(-CX, PXF, 2.9, 4.7, PZ - 0.4, PZ + 0.4, STEEL_L, "cab panel", noCollide=True)
P([0.8, 1.8, 0.01], [PXF + 0.04, 3.8, PZ], None, "cab panel decal", decal="/shorts/hold-elevator/panel.png", rotY=-PI / 2)


def glow_btn(x, y, z, face, show, name, k=0, axis="z", d=0.3):
    """A lit ring over a button while it is pressed. axis: the wall's normal axis; face: +1/-1 along it."""
    dd, d = d, face * (0.05 + 0.04 * k)
    if axis == "z":
        P([dd, 0.02, dd], [x, y, z + d], "#FFB347", name, shape="cylinder", rotX=PI / 2, glow="#FFB347", noCollide=True, noShadow=True, show=show)
    else:
        P([dd, 0.02, dd], [x + d, y, z], "#FFB347", name, shape="cylinder", rotZ=PI / 2, glow="#FFB347", noCollide=True, noShadow=True, show=show)


def door_leaves(keys_l, keys_r, open_now=True):
    """The two sliding leaves (between the lobby wall and the cab front wall). keys_*: [{t, pos}] for each leaf."""
    zc, w = -0.15, DW + 0.05
    xl, xr = (-w / 2 - (w if open_now else 0)), (w / 2 + (w if open_now else 0))
    P([w, DH + 0.1, 0.18], [xl, (DH + 0.1) / 2 + 0.06, zc], STEEL_L, "leaf L", id="leafL", keys=keys_l)
    P([w, DH + 0.1, 0.18], [xr, (DH + 0.1) / 2 + 0.06, zc], STEEL_L, "leaf R", id="leafR", keys=keys_r)
    return xl, xr


def leaf_x(u):
    """Leaf centre x (left leaf; the right one is its mirror) at openness u (0 shut, 1 open)."""
    w = DW + 0.05
    return -w / 2 - w * u


def make_decals(d):
    from PIL import Image, ImageDraw
    os.makedirs(d, exist_ok=True)
    S = 200  # px per stud
    # inside panel 0.8 x 1.8 (y 2.9..4.7, centre 3.8)
    im = Image.new("RGBA", (int(0.8 * S), int(1.8 * S)), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    W_, H_ = im.size
    g.rounded_rectangle([4, 4, W_ - 5, H_ - 5], 14, fill=(206, 210, 214, 255), outline=(120, 125, 130, 255), width=4)
    def yp(y): return int((4.7 - y) * S)
    cx = W_ // 2
    def btn(y, r=26):
        g.ellipse([cx - r - 6, yp(y) - r - 6, cx + r + 6, yp(y) + r + 6], fill=(140, 145, 150, 255))
        g.ellipse([cx - r, yp(y) - r, cx + r, yp(y) + r], fill=(235, 237, 240, 255), outline=(90, 95, 100, 255), width=3)
    for i, y in enumerate((4.52,)):
        btn(y, 20); n = str(2 - i)
        g.text((cx - 5, yp(y) - 8), n, fill=(40, 40, 40, 255))
    # numbers bigger: draw with simple bars instead of font
    btn(OPEN_Y, 40); btn(CLOSE_Y, 40)
    y = yp(OPEN_Y)   # <|>
    g.polygon([(cx - 5, y - 16), (cx - 5, y + 16), (cx - 26, y)], fill=(30, 30, 30, 255)); g.polygon([(cx + 5, y - 16), (cx + 5, y + 16), (cx + 26, y)], fill=(30, 30, 30, 255))
    y = yp(CLOSE_Y)  # >|<
    g.polygon([(cx - 26, y - 16), (cx - 26, y + 16), (cx - 5, y)], fill=(30, 30, 30, 255)); g.polygon([(cx + 26, y - 16), (cx + 26, y + 16), (cx + 5, y)], fill=(30, 30, 30, 255))
    g.line([(cx - 1, yp(CLOSE_Y) - 17), (cx - 1, yp(CLOSE_Y) + 17)], fill=(30, 30, 30, 255), width=3)
    im.save(os.path.join(d, "panel.png"))
    # call panel 0.5 x 1.0
    im = Image.new("RGBA", (int(0.5 * S), int(1.0 * S)), (0, 0, 0, 0)); g = ImageDraw.Draw(im); W_, H_ = im.size; cx = W_ // 2
    def yc(y): return int((CALL_Y + 0.5 - y) * S)
    for y, up in ((UP_Y, True), (DOWN_Y, False)):
        r = 28; yy = yc(y)
        g.ellipse([cx - r - 5, yy - r - 5, cx + r + 5, yy + r + 5], fill=(140, 145, 150, 255))
        g.ellipse([cx - r, yy - r, cx + r, yy + r], fill=(238, 240, 242, 255), outline=(90, 95, 100, 255), width=3)
        s = 1 if up else -1
        g.polygon([(cx, yy - 13 * s), (cx - 13, yy + 9 * s), (cx + 13, yy + 9 * s)], fill=(30, 30, 30, 255))
    im.save(os.path.join(d, "call.png"))
    # floor indicator 1.6 x 0.6: red "1" and an up arrow
    im = Image.new("RGBA", (320, 120), (20, 20, 22, 255)); g = ImageDraw.Draw(im)
    g.rectangle([180, 25, 196, 95], fill=(255, 60, 40, 255)); g.polygon([(170, 40), (188, 22), (188, 40)], fill=(255, 60, 40, 255))
    g.polygon([(110, 25), (90, 60), (130, 60)], fill=(255, 60, 40, 255)); g.rectangle([103, 60, 117, 95], fill=(255, 60, 40, 255))
    im.save(os.path.join(d, "indicator.png"))
