"""Small bedroom set with a single bed (cosy student room, warm low sun). Run: python3 shorts/bedroom/build_script.py [--views]

Default: a 9 s scene in the bright room with the ceiling light on: the noob sits on the bed, then lies back.
--views: 18 static inspection views (one per second) instead.

Writes script.json next to this file and runs the z-fighting check (tools/zfight.py); exits 1 if any pair is found.
Scale: a character is 5 studs tall (~3 studs per metre).

Room: x -7..7, z -8 (window wall, cream) .. 8 (door wall), floor top y 0.04, ceiling y 9.5.
Right wall (+x) is sage green. Bed under the window, head at -x. Desk + wall shelf on the left wall (-x),
chest of drawers on the right wall, wardrobe in the front-left corner, door in the front wall.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from zfight import report  # noqa: E402

PI = math.pi
X0, X1, Z0, Z1, H = -7.0, 7.0, -8.0, 8.0, 9.5
T = 0.5                    # wall thickness (outside the room box)
F = 0.04                   # floor top (just above the engine's ground plane)

# palette (from the photo)
CREAM = "#EADCBA"
SAGE = "#A7B191"
CEIL = "#F4F0E6"
CARPET = "#3E4640"
JUTE, JUTE_D = "#C7AC7E", "#A88E63"
PINE, PINE_D, PINE_L = "#C9965A", "#A97A45", "#D8A86A"
OAK = "#B98B55"
WIN_FRAME = "#74472A"
WHITE = "#F3EFE6"
LINEN = "#D9CCB0"
BLANKET = "#DCCB9F"
GREEN = "#7C8D66"
SKIRT = "#E9E1CC"
METAL = "#9A958C"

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
    """Axis-aligned box from its extents."""
    return P([x1 - x0, y1 - y0, z1 - z0], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], color, name, **kw)


# ================================================================== shell
box(X0, X1, F - 0.44, F, Z0, Z1, CARPET, "floor", floor=True, noShadow=True)
box(X0 - T, X1 + T, H, H + 0.5, Z0 - T, Z1 + T, CEIL, "ceiling")   # lit by the pendant (not flat, which made it glow)

# back wall (window wall), z = Z0, with the window hole
WX0, WX1, WY0, WY1 = -2.7, 0.7, 3.2, 7.0
WXC, WW, WH = (WX0 + WX1) / 2, WX1 - WX0, WY1 - WY0
box(X0, X1, 0, WY0, Z0 - T, Z0, CREAM, "back wall low")
box(X0, X1, WY1, H, Z0 - T, Z0, CREAM, "back wall high")
box(X0, WX0, WY0, WY1, Z0 - T, Z0, CREAM, "back wall left")
box(WX1, X1, WY0, WY1, Z0 - T, Z0, CREAM, "back wall right")
# side walls run the full depth (cover the corners)
box(X0 - T, X0, 0, H, Z0 - T, Z1 + T, CREAM, "left wall")
box(X1, X1 + T, 0, H, Z0 - T, Z1 + T, SAGE, "right wall")
# front wall with the door hole
DX0, DX1, DH = 1.0, 3.8, 6.8
box(X0, DX0, 0, H, Z1, Z1 + T, CREAM, "front wall left")
box(DX1, X1, 0, H, Z1, Z1 + T, CREAM, "front wall right")
box(DX0, DX1, DH, H, Z1, Z1 + T, CREAM, "front wall over door")

# skirting boards (corners: front/back pieces stop at the side pieces)
SK_H, SK_T = 0.45, 0.12
box(X0, X0 + SK_T, F, F + SK_H, Z0, Z1, SKIRT, "skirting L")
box(X1 - SK_T, X1, F, F + SK_H, Z0, Z1, SKIRT, "skirting R")
box(X0 + SK_T, X1 - SK_T, F, F + SK_H, Z0, Z0 + SK_T, SKIRT, "skirting back")
box(X0 + SK_T, DX0 - 0.18, F, F + SK_H, Z1 - SK_T, Z1, SKIRT, "skirting front L")
box(DX1 + 0.18, X1 - SK_T, F, F + SK_H, Z1 - SK_T, Z1, SKIRT, "skirting front R")
# coving where walls meet the ceiling
CV = 0.22
box(X0, X0 + CV, H - CV, H, Z0, Z1, WHITE, "coving L")
box(X1 - CV, X1, H - CV, H, Z0, Z1, WHITE, "coving R")
box(X0 + CV, X1 - CV, H - CV, H, Z0, Z0 + CV, WHITE, "coving back")
box(X0 + CV, X1 - CV, H - CV, H, Z1 - CV, Z1, WHITE, "coving front")

# ================================================================== window (wood casement, deep reveal, cream sill)
FZ0, FZ1 = Z0 - 0.38, Z0 - 0.12          # frame depth inside the reveal
FW = 0.24                                 # frame member width
SILL_TOP = WY0 + 0.14
box(WX0 - 0.35, WX1 + 0.35, WY0, SILL_TOP, Z0 - 0.4, Z0 + 0.1, WHITE, "window board")   # shallow: a lying body fits under it
box(WX0 - 0.3, WX1 + 0.3, WY0 - 0.22, WY0, Z0, Z0 + 0.06, WHITE, "sill apron")
box(WX0, WX1, WY1 - FW, WY1, FZ0, FZ1, WIN_FRAME, "frame head")
box(WX0, WX1, SILL_TOP, SILL_TOP + FW + 0.06, FZ0, FZ1, WIN_FRAME, "frame bottom")
box(WX0, WX0 + FW, SILL_TOP + FW + 0.06, WY1 - FW, FZ0, FZ1, WIN_FRAME, "frame jamb L")
box(WX1 - FW, WX1, SILL_TOP + FW + 0.06, WY1 - FW, FZ0, FZ1, WIN_FRAME, "frame jamb R")
TR_Y = WY1 - 1.0
box(WX0 + FW, WX1 - FW, TR_Y - 0.09, TR_Y + 0.09, FZ0 + 0.02, FZ1 - 0.02, WIN_FRAME, "transom")
# opening sash inside the lower pane (a thinner frame, 0.06 proud of the outer frame)
SX0, SX1, SY0, SY1 = WX0 + FW, WX1 - FW, SILL_TOP + FW + 0.06, TR_Y - 0.09
SZ0, SZ1 = FZ0 + 0.06, FZ1 + 0.06
box(SX0, SX1, SY0, SY0 + 0.18, SZ0, SZ1, WIN_FRAME, "sash bottom")
box(SX0, SX1, SY1 - 0.16, SY1, SZ0, SZ1, WIN_FRAME, "sash top")
box(SX0, SX0 + 0.16, SY0 + 0.18, SY1 - 0.16, SZ0, SZ1, WIN_FRAME, "sash L")
box(SX1 - 0.16, SX1, SY0 + 0.18, SY1 - 0.16, SZ0, SZ1, WIN_FRAME, "sash R")
P([0.1, 0.12, 0.08], [SX1 - 0.08, (SY0 + SY1) / 2, SZ1 + 0.04], "#C8C3B8", "handle base")
P([0.08, 0.5, 0.08], [SX1 - 0.08, (SY0 + SY1) / 2 - 0.2, SZ1 + 0.12], "#C8C3B8", "handle lever")
P([WW - 0.5, WH - 0.4, 0.04], [WXC, (WY0 + WY1) / 2, Z0 - 0.25], "#DDEBF2", "glass", alpha=0.18)

# curtain pole, rings and two gathered linen curtains
POLE_Y, POLE_Z = WY1 + 0.6, Z0 + 0.45
PX0, PX1 = WX0 - 1.9, WX1 + 1.9
P([0.13, PX1 - PX0, 0.13], [WXC, POLE_Y, POLE_Z], "#6E4A2C", "pole", shape="cylinder", rotZ=PI / 2)
for x in (PX0 - 0.12, PX1 + 0.12):
    P([0.26, 0.26, 0.26], [x, POLE_Y, POLE_Z], "#6E4A2C", "finial", shape="sphere")
for x in (PX0 + 0.25, PX1 - 0.25):
    P([0.12, 0.12, 0.42], [x, POLE_Y, Z0 + 0.21], "#6E4A2C", "bracket")
    P([0.3, 0.4, 0.06], [x, POLE_Y, Z0 + 0.03], "#6E4A2C", "bracket plate")
CUR_BOT = WY0 + 0.9                      # sill length: clears a body lying on the bed
for side, xs in ((-1, PX0 + 0.25), (1, PX1 - 0.25)):
    n = 7
    for k in range(n):
        x = xs - side * k * 0.27
        top = POLE_Y - 0.12 + (k % 3) * 0.035
        bot = CUR_BOT + (k % 4) * 0.045
        dz = 0.06 if k % 2 else -0.05
        P([0.36, top - bot, 0.36], [x, (top + bot) / 2, POLE_Z + dz], LINEN if k % 2 else "#E3D8BF", "pleat",
          shape="cylinder")
        P([0.2, 0.2, 0.2], [x, POLE_Y + 0.02, POLE_Z], "#5E3F25", "ring", shape="sphere")
    # tie-back sash gathering the curtain just below the sill line
    span = (n - 1) * 0.27
    a, b = (xs - 0.22, xs + span + 0.22) if side < 0 else (xs - span - 0.22, xs + 0.22)
    box(a, b, WY0 + 1.45, WY0 + 1.65, POLE_Z - 0.29, POLE_Z + 0.31, "#CDBD9C", "tie-back")

# ================================================================== outside (seen through the window)
box(-20, 20, -0.6, 0.3, Z0 - T - 18, Z0 - T, "#6C8A4C", "lawn", noShadow=True, flat=True)
FENCE_Z = -14.0
for k in range(-14, 15):
    x = k * 0.95
    P([0.9, 3.6, 0.12], [x, 0.3 + 1.8, FENCE_Z + (0.07 if k % 2 else 0)], "#9A7552" if k % 2 else "#A9845E", "fence board",
      noShadow=True, flat=True)
for x in range(-12, 13, 6):
    P([0.35, 3.9, 0.35], [x, 0.3 + 1.95, FENCE_Z + 0.3], "#7B5C3E", "fence post", noShadow=True, flat=True)
box(-14, 14, 2.9, 3.15, FENCE_Z + 0.13, FENCE_Z + 0.43, "#7B5C3E", "fence rail", noShadow=True, flat=True)
box(-6.5, -1.5, 0.3, 4.4, -17.5, -15.0, "#B7A589", "shed", noShadow=True, flat=True)            # shed behind the fence
P([5.6, 0.3, 3.2], [-4.0, 4.6, -16.25], "#5D5148", "shed roof", noShadow=True, rotX=0.18, flat=True)
for (x, y, z, s, c) in ((-6, 8.5, -19, 7, "#4E6B37"), (-1, 10, -21, 9, "#5A7A3E"), (4, 8, -18.5, 6.5, "#47663A"),
                        (8.5, 9.5, -21, 8, "#577539"), (-10, 9, -21.5, 8, "#4B6A35"), (1.5, 6.6, -16, 3.6, "#6A8A48")):
    P([s, s * 0.9, s], [x, y, z], c, "tree", shape="sphere", noShadow=True, flat=True)
P([60, 30, 0.2], [0, 10, -26], None, "sky glow", glow="#FFF3DC")

# ================================================================== single bed (pine, slatted headboard) under the window
BX0, BX1, BZ0, BZ1 = -5.85, 0.75, -7.85, -3.45      # Roblox-scale single: a body is 4 wide at the arms
BZC, BWD = (BZ0 + BZ1) / 2, BZ1 - BZ0
HW = BWD / 2
PS = 0.36                                  # post size
for x, ht in ((BX0, 4.3), (BX1 - PS, 2.5)):
    for z in (BZ0, BZ1 - PS):
        box(x, x + PS, F, F + ht, z, z + PS, PINE, "bed post")
        box(x - 0.04, x + PS + 0.04, F + ht, F + ht + 0.12, z - 0.04, z + PS + 0.04, PINE_D, "post cap")
HX = BX0 + PS / 2
box(HX - 0.15, HX + 0.15, 3.75, 4.15, BZ0 + PS, BZ1 - PS, PINE, "head top rail")
box(HX - 0.14, HX + 0.14, 2.2, 2.5, BZ0 + PS, BZ1 - PS, PINE, "head low rail")
for k in range(5):
    z = BZ0 + PS + (k + 1) * (BWD - 2 * PS) / 6
    box(HX - 0.09, HX + 0.09, 2.5, 3.75, z - 0.14, z + 0.14, PINE_L, "head slat")
FX = BX1 - PS / 2
box(FX - 0.15, FX + 0.15, 1.75, 2.15, BZ0 + PS, BZ1 - PS, PINE, "foot rail")
box(FX - 0.12, FX + 0.12, 1.0, 1.3, BZ0 + PS, BZ1 - PS, PINE, "foot low rail")
for z0, z1 in ((BZ0, BZ0 + 0.2), (BZ1 - 0.2, BZ1)):
    box(BX0 + PS, BX1 - PS, 0.75, 1.35, z0, z1, PINE, "side rail")
# mattress, sheet, blanket
MX0, MX1 = BX0 + PS + 0.02, BX1 - PS - 0.2
MT = 2.32
box(MX0, MX1, 1.35, MT, BZC - (HW - 0.15), BZC + (HW - 0.15), "#F5F2EA", "mattress")
KX0 = -3.3                                 # blanket starts here, folded back at the head end
box(KX0, MX1, MT, MT + 0.16, BZC - (HW - 0.05), BZC + (HW - 0.05), BLANKET, "blanket top")
for s in (-1, 1):
    zc = BZC + s * HW
    box(KX0, MX1, 1.45, MT + 0.12, zc - 0.05, zc + 0.05, BLANKET, "blanket drape")
box(MX1, MX1 + 0.1, 1.45, MT + 0.12, BZC - (HW + 0.05), BZC + (HW + 0.05), BLANKET, "blanket foot drape")
box(KX0, KX0 + 0.85, MT + 0.16, MT + 0.3, BZC - (HW - 0.02), BZC + (HW - 0.02), "#EDE3C6", "blanket fold")
box(KX0 + 0.85, KX0 + 0.9, MT + 0.16, MT + 0.2, BZC - (HW - 0.1), BZC + (HW - 0.1), "#D2C5A2", "fold shadow line")
box(MX0, KX0, MT, MT + 0.08, BZC - (HW - 0.12), BZC + (HW - 0.12), "#FBF9F4", "sheet")
for s in (-1, 1):
    box(MX0, KX0, 1.6, MT + 0.03, BZC + s * (HW - 0.1) - 0.035, BZC + s * (HW - 0.1) + 0.035, "#FBF9F4", "sheet tuck")
# pillows: a white one lying flat, a sage one leaning on the headboard
P([1.6, 0.55, 2.6], [MX0 + 0.95, MT + 0.3, BZC - 0.15], "#FBF9F4", "pillow white", shape="sphere")
P([0.75, 1.55, 1.3], [MX0 + 0.7, MT + 0.95, -7.05], GREEN, "pillow green", shape="sphere", rotZ=0.42, rotY=-0.12)   # in the window corner
# under the bed: a wicker storage basket and slippers beside the bed
box(-3.4, -1.6, F, F + 0.7, BZ1 - 1.7, BZ1 - 0.25, "#9E7B4C", "basket")
box(-3.36, -1.64, F + 0.7, F + 0.76, BZ1 - 1.66, BZ1 - 0.29, "#86663D", "basket rim")
for k in range(4):
    box(-3.43, -1.57, F + 0.12 + k * 0.15, F + 0.17 + k * 0.15, BZ1 - 1.75, BZ1 - 0.2, "#8A6A40", "basket weave")
for k, dz in enumerate((0.0, 0.5)):
    sx, sz = -1.0 + k * 0.1, BZ1 + 0.8 + dz
    P([0.95, 0.12, 0.38], [sx, F + 0.06 + 0.06, sz], "#6F7C86", "slipper sole", rotY=0.15 * (k - 0.5))
    P([0.6, 0.22, 0.4], [sx + 0.2, F + 0.12 + 0.12 + 0.06, sz], "#8794A0", "slipper top", shape="sphere")

# ================================================================== jute rug
RX0, RX1, RZ0, RZ1 = -4.4, 4.0, -3.2, 3.6
box(RX0 + 0.3, RX1 - 0.3, F, F + 0.06, RZ0 + 0.3, RZ1 - 0.3, JUTE, "rug", floor=True, noShadow=True)
box(RX0, RX1, F, F + 0.1, RZ0, RZ0 + 0.3, JUTE_D, "rug border", noShadow=True)
box(RX0, RX1, F, F + 0.1, RZ1 - 0.3, RZ1, JUTE_D, "rug border", noShadow=True)
box(RX0, RX0 + 0.3, F, F + 0.1, RZ0 + 0.3, RZ1 - 0.3, JUTE_D, "rug border", noShadow=True)
box(RX1 - 0.3, RX1, F, F + 0.1, RZ0 + 0.3, RZ1 - 0.3, JUTE_D, "rug border", noShadow=True)
z = RZ0 + 0.55
while z < RZ1 - 0.5:                       # woven ribs across the rug
    box(RX0 + 0.3, RX1 - 0.3, F, F + 0.1, z - 0.05, z + 0.05, "#BBA073", "rug rib", noShadow=True)
    z += 0.32

# ================================================================== desk (left wall) with drawer
DKX0, DKX1, DKZ0, DKZ1, TOP = X0 + 0.05, X0 + 2.15, -3.4, 1.6, 2.6
box(DKX0, DKX1, TOP - 0.18, TOP, DKZ0, DKZ1, OAK, "desk top")
box(DKX0 + 0.06, DKX1 - 0.06, TOP - 0.22, TOP - 0.18, DKZ0 + 0.06, DKZ1 - 0.06, "#A27645", "desk top underside")
LG = 0.28
for x in (DKX0 + 0.1, DKX1 - 0.1 - LG):
    for z in (DKZ0 + 0.1, DKZ1 - 0.1 - LG):
        box(x, x + LG, F, TOP - 0.22, z, z + LG, OAK, "desk leg")
AP_Y0 = TOP - 0.72
box(DKX1 - 0.1 - 0.1, DKX1 - 0.1 - 0.02, AP_Y0, TOP - 0.22, DKZ0 + 0.1 + LG, DKZ1 - 0.1 - LG, OAK, "apron front")
box(DKX0 + 0.12, DKX0 + 0.2, AP_Y0, TOP - 0.22, DKZ0 + 0.1 + LG, DKZ1 - 0.1 - LG, OAK, "apron back")
for z in (DKZ0 + 0.14, DKZ1 - 0.22):
    box(DKX0 + 0.1 + LG, DKX1 - 0.1 - LG, AP_Y0, TOP - 0.22, z, z + 0.08, OAK, "apron side")
DRZ = (DKZ0 + DKZ1) / 2 - 0.4
box(DKX1 - 0.12, DKX1 - 0.06, AP_Y0 + 0.06, TOP - 0.28, DRZ - 0.9, DRZ + 0.9, "#C39461", "drawer front")
P([0.14, 0.14, 0.14], [DKX1 - 0.0, (AP_Y0 + TOP - 0.22) / 2, DRZ], "#4A3A2A", "drawer knob", shape="sphere")
box(DKX0 + 0.1, DKX1 - 0.1, 0.45, 0.6, DKZ0 + 0.1 + LG, DKZ1 - 0.1 - LG, "#A27645", "foot stretcher")


def book_flat(cx, y, cz, w, t, d, rot, color, pid):
    """A book lying flat: two cover boards, a spine and a recessed page block (parented to the bottom board)."""
    P([w, 0.04, d], [cx, y + 0.02, cz], color, "book cover", id=pid, rotY=rot)
    ch = lambda s, p, c, n: P(s, p, c, n, parent=pid)
    ch([w, 0.04, d], [0, t - 0.04, 0], color, "book cover")
    ch([0.06, t - 0.08, d], [-w / 2 + 0.03, t / 2 - 0.02, 0], color, "book spine")
    ch([w - 0.12, t - 0.08, d - 0.1], [0.01, t / 2 - 0.02, 0], "#F4EEDC", "pages")


def book_up(x0, y0, z0, depth, ht, th, color, label=None):
    """A book standing on a shelf, spine facing +x."""
    box(x0, x0 + depth, y0, y0 + ht, z0, z0 + th, color, "book")
    if label:
        box(x0 + depth, x0 + depth + 0.04, y0 + ht * 0.55, y0 + ht * 0.7, z0 + 0.03, z0 + th - 0.03, label, "spine label")
    return z0 + th


# books, mug, notebook + pen, lamp on the desk
book_flat(-5.95, TOP, -2.55, 1.35, 0.26, 1.75, 0.08, "#4F6B5A", "bk1")
book_flat(-5.95, TOP + 0.26, -2.5, 1.25, 0.22, 1.6, -0.06, "#C7B48E", "bk2")
book_flat(-5.95, TOP + 0.48, -2.55, 1.15, 0.2, 1.5, 0.12, "#8A4B3A", "bk3")
MUGX, MUGZ = -5.75, -1.25
P([0.78, 0.05, 0.78], [MUGX, TOP + 0.025, MUGZ], "#5E4634", "coaster", shape="cylinder")
P([0.5, 0.56, 0.5], [MUGX, TOP + 0.05 + 0.28, MUGZ], "#BDB3A0", "mug", shape="cylinder")
P([0.42, 0.08, 0.42], [MUGX, TOP + 0.05 + 0.56 + 0.0, MUGZ], "#4A2E1E", "coffee", shape="cylinder")
P([0.07, 0.28, 0.11], [MUGX + 0.36, TOP + 0.38, MUGZ], "#BDB3A0", "mug handle")
P([0.14, 0.07, 0.04], [MUGX + 0.29, TOP + 0.45, MUGZ], "#BDB3A0", "mug handle")
P([0.14, 0.07, 0.04], [MUGX + 0.29, TOP + 0.31, MUGZ], "#BDB3A0", "mug handle")
book_flat(-5.55, TOP, -0.05, 1.05, 0.12, 1.45, -0.1, "#55614A", "nb")
P([0.05, 0.2, 1.53], [1.05 / 2 - 0.15, 0.04, 0], "#2F2F2F", "elastic", parent="nb")
P([0.07, 1.05, 0.07], [-5.6, TOP + 0.17, -0.05], "#2B2B33", "pen", shape="cylinder", rotX=PI / 2, rotY=0.35)
LX, LZ = -6.3, 1.15
P([0.75, 0.1, 0.75], [LX, TOP + 0.05, LZ], "#D8CDB8", "lamp foot", shape="cylinder")
P([0.62, 0.75, 0.62], [LX, TOP + 0.45, LZ], "#E4DAC6", "lamp base", shape="sphere")
P([0.08, 0.7, 0.08], [LX, TOP + 1.1, LZ], "#B9A985", "lamp stem", shape="cylinder")
P([1.1, 0.85, 1.1], [LX, TOP + 1.65, LZ], "#E6D8B8", "lamp shade", shape="cylinder")
P([1.14, 0.06, 1.14], [LX, TOP + 1.65 + 0.36, LZ], "#D7C7A2", "shade trim", shape="cylinder")
P([1.14, 0.06, 1.14], [LX, TOP + 1.65 - 0.36, LZ], "#D7C7A2", "shade trim", shape="cylinder")
P([0.06, 0.06, 1.8], [X0 + 0.08, TOP - 0.3, 0.6], "#E8E3D8", "lamp cord", rotX=0.0)
# wall socket under the desk
box(X0, X0 + 0.07, 1.0, 1.45, 0.6, 1.3, WHITE, "socket")

# ================================================================== chair (pine frame, slatted back, sage cushion); faces -x toward the desk
CHX, CHZ, SH = -3.95, -1.0, 1.5
P([1.6, 0.16, 1.6], [CHX, SH, CHZ], PINE, "chair seat", id="chair", rotY=PI / 2 + 0.12)
ch = lambda s, p, c, n="chair": P(s, p, c, n, parent="chair", noCollide=True)
ch([1.2, 0.2, 1.23], [0, 0.18, -0.065], GREEN, "cushion")
LEG = SH - 0.08 - F
for lx in (-0.66, 0.66):
    ch([0.15, LEG, 0.15], [lx, -0.08 - LEG / 2, -0.66], PINE)
    ch([0.15, LEG + 2.05, 0.15], [lx, -0.08 - LEG / 2 + 1.025, 0.66], PINE)
ch([1.17, 0.3, 0.12], [0, 1.82, 0.66], PINE, "back top rail")
ch([1.17, 0.16, 0.11], [0, 0.72, 0.66], PINE, "back low rail")
for sx in (-0.33, 0, 0.33):
    ch([0.14, 0.87, 0.08], [sx, 1.235, 0.66], PINE_L, "back slat")
ch([1.17, 0.08, 0.08], [0, -0.95, -0.66], PINE, "stretcher")
ch([1.17, 0.08, 0.08], [0, -0.95, 0.66], PINE, "stretcher")
for lx in (-0.66, 0.66):
    ch([0.08, 0.08, 1.17], [lx, -1.1, 0], PINE, "stretcher")

# ================================================================== wall shelf above the desk (two shelves + top)
SHX0, SHX1, SHZ0, SHZ1 = X0, X0 + 1.15, -2.6, 0.9
B1, B2, B3 = 5.3, 6.95, 8.45
for y in (B1, B2):
    box(SHX0, SHX1, y, y + 0.14, SHZ0 + 0.14, SHZ1 - 0.14, PINE, "shelf board")
box(SHX0, SHX1 + 0.05, B3, B3 + 0.14, SHZ0 - 0.05, SHZ1 + 0.05, PINE, "shelf top")
for z in (SHZ0, SHZ1 - 0.14):
    box(SHX0, SHX1, B1 - 0.3, B3, z, z + 0.14, PINE, "shelf side")
box(SHX0, SHX0 + 0.06, B1 - 0.3, B3, SHZ0 + 0.14, SHZ1 - 0.14, PINE_D, "shelf back")
# fern in a terracotta pot (lower shelf)
POT_X, POT_Z, PY = SHX0 + 0.6, -1.85, B1 + 0.14
P([0.7, 0.62, 0.7], [POT_X, PY + 0.31, POT_Z], "#B5603A", "pot", shape="cylinder")
P([0.82, 0.16, 0.82], [POT_X, PY + 0.62 - 0.08 + 0.04, POT_Z], "#A5532F", "pot rim", shape="cylinder")
P([0.66, 0.05, 0.66], [POT_X, PY + 0.62 + 0.04 + 0.03, POT_Z], "#3C2C20", "soil", shape="cylinder")
P([0.9, 0.05, 0.9], [POT_X, PY + 0.025, POT_Z], "#9A4E2E", "saucer", shape="cylinder")
SOIL = PY + 0.7
for k in range(13):
    a = k * 2 * PI / 13 + 0.2
    rise = 0.55 + 0.35 * ((k * 5) % 3) / 2
    ln1 = 0.8 + 0.1 * (k % 3)
    ca, sa = math.cos(a), math.sin(a)
    # inner half rises out of the pot, outer half arches over
    P([ln1, 0.03, 0.22], [POT_X + ca * ln1 / 2 * math.cos(rise), SOIL + ln1 / 2 * math.sin(rise), POT_Z - sa * ln1 / 2 * math.cos(rise)],
      "#4F7A35" if k % 2 else "#5E8C3E", "frond", rotZ=rise, rotY=a)
    ex, ey = ln1 * math.cos(rise), ln1 * math.sin(rise)
    ln2, fall = 0.75, -0.35 - 0.15 * (k % 3)
    P([ln2, 0.03, 0.14], [POT_X + ca * (ex + ln2 / 2 * math.cos(fall)), SOIL + ey + ln2 / 2 * math.sin(fall),
                         POT_Z - sa * (ex + ln2 / 2 * math.cos(fall))], "#6A9A45" if k % 2 else "#57843B", "frond tip",
      rotZ=fall, rotY=a)
# standing books on the lower shelf, leaning bookend
z = -1.05
for k, (ht, th, c, lab) in enumerate(((1.25, 0.24, "#7A2E2E", "#E2C46A"), (1.4, 0.3, "#C9B58E", None), (1.15, 0.2, "#3D5A73", "#E9E1D0"),
                                       (1.32, 0.26, "#E8DFC9", "#6D5038"), (1.2, 0.22, "#5B6B4A", None), (1.45, 0.34, "#B9874D", "#3B2B1E"),
                                       (1.1, 0.2, "#8C4A6A", None))):
    z = book_up(SHX0 + 0.12, PY, z, 0.95, ht, th, c, lab) + 0.01
P([0.9, 0.06, 0.25], [SHX0 + 0.55, PY + 0.03 + 0.12, z + 0.25], "#8A8A86", "bookend base")
box(SHX0 + 0.12, SHX0 + 0.95, PY + 0.12, PY + 1.0, z + 0.02, z + 0.08, "#8A8A86", "bookend")
# upper shelf: book pile, glass jar, small photo frame
UY = B2 + 0.14
book_flat(SHX0 + 0.6, UY, -1.9, 0.95, 0.2, 1.25, 0.1, "#2F4F4F", "bk4")
book_flat(SHX0 + 0.6, UY + 0.2, -1.88, 0.9, 0.18, 1.15, -0.08, "#D2B48C", "bk5")
P([0.46, 0.7, 0.46], [SHX0 + 0.55, UY + 0.35, -0.75], "#C08B3E", "jar", shape="cylinder")
P([0.5, 0.16, 0.5], [SHX0 + 0.55, UY + 0.78, -0.75], "#6B4A2B", "jar lid", shape="cylinder")
P([0.08, 0.9, 0.75], [SHX0 + 0.4, UY + 0.45, 0.2], "#3A2C20", "photo frame", id="pf", rotZ=0.15)
P([0.06, 0.66, 0.51], [0.06, 0, 0], "#9CB3C4", "photo", parent="pf")
for z in (-1.9, 0.2):
    for y in (B1, B2):
        box(SHX0, SHX0 + 0.55, y - 0.45, y, z - 0.06, z + 0.06, "#2E2E2E", "bracket")

# ================================================================== chest of drawers (right wall, sage)
CX0, CX1, CZ0, CZ1, CH = X1 - 2.0, X1 - 0.05, 2.0, 5.0, 4.7
box(CX0 + 0.1, CX1, F, F + 0.3, CZ0 + 0.1, CZ1 - 0.1, PINE_D, "chest plinth")
box(CX0, CX1, F + 0.3, CH, CZ0, CZ1, PINE_D, "chest carcass")
box(CX0 - 0.1, CX1, CH, CH + 0.18, CZ0 - 0.1, CZ1 + 0.1, PINE, "chest top")
rows = [(F + 0.4, 1.0), (F + 1.5, 1.0), (F + 2.6, 0.95), (F + 3.65, 0.9)]
for i, (y0, h) in enumerate(rows):
    if i == 3:
        for za, zb in ((CZ0 + 0.1, (CZ0 + CZ1) / 2 - 0.05), ((CZ0 + CZ1) / 2 + 0.05, CZ1 - 0.1)):
            box(CX0 - 0.12, CX0, y0, y0 + h, za, zb, PINE, "drawer")
            P([0.2, 0.2, 0.2], [CX0 - 0.2, y0 + h / 2, (za + zb) / 2], "#5A4330", "knob", shape="sphere")
            P([0.08, 0.06, 0.08], [CX0 - 0.15, y0 + h / 2, (za + zb) / 2], "#5A4330", "knob stem", shape="cylinder", rotZ=PI / 2)
    else:
        box(CX0 - 0.12, CX0, y0, y0 + h, CZ0 + 0.1, CZ1 - 0.1, PINE, "drawer")
        for zk in (CZ0 + 0.75, CZ1 - 0.75):
            P([0.2, 0.2, 0.2], [CX0 - 0.2, y0 + h / 2, zk], "#5A4330", "knob", shape="sphere")
            P([0.08, 0.06, 0.08], [CX0 - 0.15, y0 + h / 2, zk], "#5A4330", "knob stem", shape="cylinder", rotZ=PI / 2)
# on top: a small succulent, a standing photo, a trinket dish
TOPC = CH + 0.18
P([0.5, 0.45, 0.5], [CX0 + 0.9, TOPC + 0.225, CZ0 + 0.6], "#E4DED0", "planter", shape="cylinder")
for k in range(6):
    a = k * PI / 3
    P([0.32, 0.22, 0.14], [CX0 + 0.9 + 0.1 * math.cos(a), TOPC + 0.5, CZ0 + 0.6 - 0.1 * math.sin(a)], "#7FA27A", "succulent",
      shape="sphere", rotY=a)
P([0.08, 1.1, 0.85], [CX1 - 0.35, TOPC + 0.55, (CZ0 + CZ1) / 2 + 0.3], "#E9E3D4", "frame", rotZ=0.12)
P([0.08, 0.8, 0.6], [CX1 - 0.39, TOPC + 0.55, (CZ0 + CZ1) / 2 + 0.3], "#C7A27C", "print", rotZ=0.12)
P([0.7, 0.08, 0.7], [CX0 + 0.8, TOPC + 0.04, CZ1 - 0.7], "#C9D3CF", "dish", shape="cylinder")
# framed print on the sage wall above the chest
PZC, PYC, PWD, PHT = 3.5, 6.9, 1.9, 2.3
box(X1 - 0.14, X1, PYC - PHT / 2, PYC + PHT / 2, PZC - PWD / 2, PZC - PWD / 2 + 0.14, "#E8E0CE", "frame bar")
box(X1 - 0.14, X1, PYC - PHT / 2, PYC + PHT / 2, PZC + PWD / 2 - 0.14, PZC + PWD / 2, "#E8E0CE", "frame bar")
box(X1 - 0.14, X1, PYC - PHT / 2, PYC - PHT / 2 + 0.14, PZC - PWD / 2 + 0.14, PZC + PWD / 2 - 0.14, "#E8E0CE", "frame bar")
box(X1 - 0.14, X1, PYC + PHT / 2 - 0.14, PYC + PHT / 2, PZC - PWD / 2 + 0.14, PZC + PWD / 2 - 0.14, "#E8E0CE", "frame bar")
box(X1 - 0.08, X1, PYC - PHT / 2 + 0.14, PYC + PHT / 2 - 0.14, PZC - PWD / 2 + 0.14, PZC + PWD / 2 - 0.14, "#F3EEE2", "mount")
box(X1 - 0.11, X1 - 0.02, PYC - 0.55, PYC + 0.55, PZC - 0.45, PZC + 0.45, "#7E9AA6", "print art")
box(X1 - 0.15, X1 - 0.03, PYC - 0.5, PYC - 0.1, PZC - 0.42, PZC + 0.1, "#6C8A5A", "print hill")

# ================================================================== wardrobe (front-left corner, doors face +x)
WRX0, WRX1, WRZ0, WRZ1, WRH = X0 + 0.05, X0 + 2.3, 4.55, 7.9, 7.6
box(WRX0 + 0.1, WRX1 - 0.1, F, F + 0.3, WRZ0 + 0.1, WRZ1 - 0.1, PINE_D, "wardrobe plinth")
box(WRX0, WRX1, F + 0.3, WRH, WRZ0, WRZ1, PINE_D, "wardrobe carcass")
box(WRX0, WRX1 + 0.15, WRH, WRH + 0.25, WRZ0 - 0.12, WRZ1 + 0.05, PINE, "wardrobe cornice")
WZM = (WRZ0 + WRZ1) / 2
for za, zb in ((WRZ0 + 0.06, WZM - 0.03), (WZM + 0.03, WRZ1 - 0.06)):
    box(WRX1, WRX1 + 0.1, F + 0.4, WRH - 0.1, za, zb, PINE, "wardrobe door")
    for y0, y1 in ((F + 0.8, F + 3.3), (F + 3.7, WRH - 0.5)):
        box(WRX1 + 0.1, WRX1 + 0.15, y0, y1, za + 0.25, zb - 0.25, PINE_L, "door panel")
    kz = zb - 0.18 if za < WZM else za + 0.18
    P([0.18, 0.18, 0.18], [WRX1 + 0.22, 3.9, kz], "#5A4330", "knob", shape="sphere")
P([1.6, 0.9, 1.3], [WRX0 + 1.1, WRH + 0.25 + 0.45, WZM], "#C9B48E", "storage box")
P([1.66, 0.12, 1.36], [WRX0 + 1.1, WRH + 0.25 + 0.9 + 0.06, WZM], "#B8A27A", "box lid")

# ================================================================== door (front wall) with architraves, panels, lever handle
box(DX0 - 0.25, DX0, F, DH + 0.25, Z1 - 0.18, Z1, WHITE, "architrave")
box(DX1, DX1 + 0.25, F, DH + 0.25, Z1 - 0.18, Z1, WHITE, "architrave")
box(DX0, DX1, DH, DH + 0.25, Z1 - 0.18, Z1, WHITE, "architrave head")
box(DX0, DX0 + 0.1, F, DH, Z1, Z1 + T, WHITE, "door lining")
box(DX1 - 0.1, DX1, F, DH, Z1, Z1 + T, WHITE, "door lining")
box(DX0 + 0.1, DX1 - 0.1, DH - 0.1, DH, Z1, Z1 + T, WHITE, "door lining")
DZ0, DZ1 = Z1 + 0.1, Z1 + 0.25
# the leaf, its panels and handle hang on a hinge pin (prop id "door"); the scene turns the pin with "keys" to open it
HGX, HGZ, HGY = DX0 + 0.12, DZ0, (F + 0.12 + DH - 0.12) / 2   # hinge on the -x edge, handle on the +x edge
DOOR = P([0.07, DH - 0.6, 0.07], [HGX, HGY, HGZ], METAL, "hinge pin", shape="cylinder", id="door")


def dbox(x0, x1, y0, y1, z0, z1, color, name="", **kw):
    """A part of the door, given in room coordinates with the door shut."""
    return P([x1 - x0, y1 - y0, z1 - z0], [(x0 + x1) / 2 - HGX, (y0 + y1) / 2 - HGY, (z0 + z1) / 2 - HGZ], color, name, parent="door", **kw)


dbox(DX0 + 0.12, DX1 - 0.12, F + 0.12, DH - 0.12, DZ0, DZ1, "#D6C7A6", "door leaf")
for (y0, y1) in ((F + 0.6, 3.0), (3.5, DH - 0.6)):
    for (x0, x1) in ((DX0 + 0.45, (DX0 + DX1) / 2 - 0.15), ((DX0 + DX1) / 2 + 0.15, DX1 - 0.45)):
        dbox(x0, x1, y0, y1, DZ0 - 0.06, DZ0, "#E0D3B5", "door panel")
        dbox(x0, x1, y0, y1, DZ1, DZ1 + 0.06, "#E0D3B5", "door panel (hall side)")
for z, sgn in ((DZ0, -1), (DZ1, 1)):
    P([0.3, 0.06, 0.3], [DX1 - 0.45 - HGX, 3.2 - HGY, z + sgn * 0.03 - HGZ], "#B7B2A8", "rose", shape="cylinder", rotX=PI / 2, parent="door")
    P([0.5, 0.08, 0.1], [DX1 - 0.65 - HGX, 3.2 - HGY, z + sgn * 0.18 - HGZ], "#B7B2A8", "lever", parent="door")
    P([0.06, 0.14, 0.06], [DX1 - 0.45 - HGX, 3.2 - HGY, z + sgn * 0.11 - HGZ], "#B7B2A8", "lever neck", shape="cylinder", rotX=PI / 2, parent="door")
box(DX0 + 0.1, DX1 - 0.1, F - 0.44, F + 0.04, Z1, Z1 + T, OAK, "threshold", floor=True, noShadow=True)

# ================================================================== hallway behind the door
HX0, HX1, HZ1 = -1.6, 6.4, 14.0
HALL = "#DCD5C5"
box(HX0, HX1, F - 0.44, F, Z1 + T, HZ1, "#9C7B55", "hall floor", floor=True, noShadow=True)
for k in range(1, 8):    # floorboard seams
    box(HX0 + k, HX0 + k + 0.04, F - 0.05, F + 0.035, Z1 + T, HZ1, "#86683F", "board seam", noShadow=True)
box(HX0 - T, HX0, 0, H, Z1 + T, HZ1, HALL, "hall wall L")
box(HX1, HX1 + T, 0, H, Z1 + T, HZ1, HALL, "hall wall R")
box(HX0 - T, HX1 + T, 0, H, HZ1, HZ1 + T, HALL, "hall back wall")
box(HX0 - T, HX1 + T, H, H + 0.5, Z1 + T, HZ1 + T, CEIL, "hall ceiling")
box(HX0, HX0 + 0.12, F, F + 0.45, Z1 + T, HZ1, SKIRT, "hall skirting L")
box(HX1 - 0.12, HX1, F, F + 0.45, Z1 + T, HZ1, SKIRT, "hall skirting R")
box(HX0 + 0.12, HX1 - 0.12, F, F + 0.45, HZ1 - 0.12, HZ1, SKIRT, "hall skirting back")
box(0.6, 4.2, 3.6, 6.4, HZ1 - 0.1, HZ1, "#5B4632", "hall picture frame")
box(0.8, 4.0, 3.8, 6.2, HZ1 - 0.14, HZ1 - 0.1, "#8FB2C9", "hall picture sky")
box(0.8, 4.0, 3.8, 4.8, HZ1 - 0.18, HZ1 - 0.14, "#7E9A62", "hall picture hills")
box(HX1 - 1.6, HX1 - 0.12, F, F + 3.0, HZ1 - 1.4, HZ1 - 0.12, OAK, "hall console")
P([0.5, 0.9, 0.5], [HX1 - 0.86, F + 3.0 + 0.45, HZ1 - 0.76], "#4E6B48", "hall vase", shape="cylinder")
P([1.2, 0.1, 1.2], [2.4, H - 0.05, 11.2], WHITE, "hall light base", shape="cylinder")
P([1.0, 0.3, 1.0], [2.4, H - 0.25, 11.2], None, "hall light", shape="cylinder", glow="#FFEDD2")
# light switch, coat hooks with a tote bag and a scarf
box(DX1 + 0.55, DX1 + 0.95, 3.9, 4.5, Z1 - 0.06, Z1, WHITE, "switch plate")
box(DX1 + 0.67, DX1 + 0.83, 4.08, 4.32, Z1 - 0.1, Z1 - 0.06, "#E6E1D6", "switch rocker")
box(-3.9, -1.1, 5.6, 5.9, Z1 - 0.12, Z1, PINE, "hook rail")
for x in (-3.5, -2.5, -1.5):
    box(x - 0.05, x + 0.05, 5.65, 5.85, Z1 - 0.38, Z1 - 0.12, "#3A3A3A", "hook")
    box(x - 0.05, x + 0.05, 5.75, 6.0, Z1 - 0.48, Z1 - 0.38, "#3A3A3A", "hook tip")
box(-3.85, -3.15, 3.7, 4.9, Z1 - 0.55, Z1 - 0.25, "#C9B58E", "tote bag")
box(-3.515, -3.485, 4.9, 5.8, Z1 - 0.445, Z1 - 0.415, "#B19D77", "tote strap")
box(-2.6, -2.4, 3.6, 5.75, Z1 - 0.5, Z1 - 0.3, "#8C3B32", "scarf")
box(-2.64, -2.36, 3.45, 3.6, Z1 - 0.52, Z1 - 0.28, "#7A3029", "scarf fringe")

# ================================================================== ceiling pendant (linen drum shade)
PDX, PDZ = 0.0, -0.5
P([0.55, 0.08, 0.55], [PDX, H - 0.04, PDZ], WHITE, "ceiling rose", shape="cylinder")
P([0.04, 1.7, 0.04], [PDX, H - 0.08 - 0.85, PDZ], "#EDE8DC", "flex", shape="cylinder")
P([1.7, 0.95, 1.7], [PDX, H - 0.08 - 1.7 - 0.475 + 0.1, PDZ], "#E3D6B9", "drum shade", shape="cylinder")
P([1.5, 0.04, 1.5], [PDX, H - 0.08 - 1.7 - 0.95 + 0.1 - 0.02 - 0.03, PDZ], None, "diffuser", shape="cylinder", glow="#FFEBC8")   # light on

# ================================================================== z-fighting check
bad = report(PROPS)
_open = [dict(q) for q in PROPS]
next(q for q in _open if q.get("id") == "door")["rotY"] = OPEN if "OPEN" in globals() else 0.8    # and with the door wide open
bad = bad + report(_open, "z-fight, door open")

# ================================================================== inspection views (one per second)
VIEWS = [
    ("door view, like the photo", [4.2, 5.6, 7.2], [-1.8, 3.2, -8], 72),
    ("door view, wide", [5.5, 6.2, 7.6], [-2.5, 3.0, -6], 82),
    ("window looking back to door", [-0.5, 5.5, -3.8], [1.5, 3.5, 8], 78),
    ("right side looking left (desk, shelf)", [5.8, 5.5, -1.0], [-7, 4.0, -1.0], 78),
    ("left side looking right (chest, door)", [-4.0, 5.5, 0.5], [7, 3.5, 3.0], 78),
    ("top down", [2.6, 9.1, 2.4], [-0.6, 0, -1.0], 100),
    ("bed + headboard close", [0.5, 4.8, -2.0], [-4.5, 2.6, -6.2], 64),
    ("window + curtains close", [-1.0, 5.2, -3.0], [-1.0, 5.2, -8], 62),
    ("desk top close", [-3.4, 4.6, -1.0], [-6.0, 2.7, -1.0], 60),
    ("wall shelf + fern close", [-3.4, 6.6, -0.6], [-6.6, 6.2, -0.9], 60),
    ("chair close", [-1.5, 3.4, 1.5], [-3.95, 1.6, -1.0], 60),
    ("chest of drawers close", [1.5, 4.0, 3.2], [6, 3.0, 3.5], 66),
    ("wardrobe + hooks", [1.5, 4.5, 1.5], [-5.0, 4.0, 6.5], 70),
    ("door close", [2.4, 4.5, 1.5], [2.4, 3.5, 8], 70),
    ("ceiling pendant, looking up", [1.5, 2.5, 3.5], [0, 9, -1.5], 70),
    ("floor level under bed", [1.5, 0.7, -0.5], [-3, 0.6, -6.5], 70),
    ("foot of bed + rug", [3.5, 3.2, -1.5], [0, 1.4, -6], 66),
    ("outside garden through window", [-1.0, 5.0, -5.0], [-1.0, 5.6, -14], 60),
]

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
        "noob": {"position": NOOB_SIT, "rotationY": NOOB_YAW, "scale": SC, "outfit": False, "accessories": ["scarf"], "autoWalk": False, "bob": False},
        "dad": {"position": DAD_HALL if not VIEWS_MODE else [2.5, 0, 12.5], "rotationY": DAD_HALL_YAW, "scale": SC, "outfit": "dad", "face": "dad",
                "accessories": ["dadHair", "dadGlasses", {"preset": "thumbsUpHand", "color": "#EAB892", "show": [T_TH0 + 0.4, T_TH1 - 0.2]}],
                "colors": {"head": "#EAB892", "arms": "#EAB892", "legs": "#EAB892"}, "bob": False, "autoWalk": False},
        "mom": {"position": MOM_AWAY if not VIEWS_MODE else [4.5, 0, 12.5], "rotationY": DAD_HALL_YAW, "scale": SC, "outfit": "mom", "body": "female",
                "face": "joy", "accessories": [{"preset": "bunHair", "color": "#7A4E2D"},
                {"file": "/assets/accessories/slipper_hand.glb", "joint": "rsh", "top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0,
                 "show": [T_MOM - 0.2, 99]}], "colors": {"head": "#EAB892", "arms": "#EAB892", "legs": "#EAB892", "skin": "#EAB892"},
                "bob": False, "autoWalk": False},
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
              [{"type": "medium", "focus": "noob", "move": "static", "handheld": HH, **sh} for sh in SHOTS]),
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
