"""Posh little restaurant: panelled green walls, checkered floor, gold sconces, bar with bottles, tall windows, side tables.

    from sets.restaurant import restaurant, TH, SEAT, YSEAT
    PROPS += restaurant()

Room x -14..14, z -11..13, ceiling y 12. The main table (top y TH) is at x TX0..TX1, z TZ0..TZ1 with the customer's chair behind it
at (0, CZ), facing +z; a waiter stands at its right end, about (2.8, 0, -0.5). LIGHTS go in the script's "lights"."""
import math

PI = math.pi
X0, X1, Z0, Z1, H, T = -14.0, 14.0, -11.0, 13.0, 12.0, 0.6
TH, SEAT = 3.2, 2.175                       # table top, chair seat top
YSEAT = SEAT - 0.5                          # y of a character sitting on it
CZ = -2.75
TX0, TX1, TZ0, TZ1 = -3.4, 2.0, -1.8, 1.5
GREEN, GREEN_D, CREAM, WOOD, WOOD_D, GOLD, CLOTH = "#2F5D50", "#274D43", "#CDB58C", "#6B432A", "#54331F", "#B98A3E", "#DDD6CA"

LIGHTS = [{"pos": [0.5, 8.6, 1.2], "color": "#FFD9A0", "intensity": 0.55, "range": 15},
          {"pos": [-7.5, 7.0, -9.6], "color": "#FFC27A", "intensity": 0.6, "range": 9},
          {"pos": [7.0, 7.0, -9.6], "color": "#FFC27A", "intensity": 0.6, "range": 9},
          {"pos": [12.0, 8.0, 0.5], "color": "#FFC98A", "intensity": 0.6, "range": 11}]


def restaurant():
    PROPS = []

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color:
            p["color"] = color
        p.update(kw); PROPS.append(p); return p

    # floor: cream / burgundy check on a dark bed
    P([X1 - X0, 0.4, Z1 - Z0], [0, -0.2, (Z0 + Z1) / 2], "#3A2A24", floor=True, noShadow=True)
    n, m = 14, 12
    for i in range(n):
        for k in range(m):
            P([2.0 - 0.05, 0.1, 2.0 - 0.05], [X0 + 1 + 2 * i, 0.05, Z0 + 1 + 2 * k], "#E6D8C0" if (i + k) % 2 else "#8A3B36", floor=True, noShadow=True)
    # ceiling, beams
    P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, (Z0 + Z1) / 2], "#CFC2AC", flat=True, noShadow=True)
    for x in (-9.3, -3.1, 3.1, 9.3):
        P([0.7, 0.7, Z1 - Z0], [x, H - 0.35, (Z0 + Z1) / 2], "#7A5236", flat=True, noShadow=True)
    # walls: cream above, green panelling below, gold rail
    zc, zl = (Z0 + Z1) / 2, Z1 - Z0
    P([X1 - X0 + 2 * T, H, T], [0, H / 2, Z0 - T / 2], CREAM); P([X1 - X0 + 2 * T, H, T], [0, H / 2, Z1 + T / 2], CREAM)
    P([T, H, zl], [X0 - T / 2, H / 2, zc], CREAM); P([T, H, zl], [X1 + T / 2, H / 2, zc], CREAM)
    P([X1 - X0, 5.0, 0.2], [0, 2.6, Z0 + 0.1], GREEN); P([X1 - X0 - .1, 0.22, 0.36], [0, 5.2, Z0 + 0.18], GOLD); P([X1 - X0 - .1, 0.6, 0.32], [0, 0.47, Z0 + 0.17], GREEN_D)
    for i in range(9):
        x = X0 + 1.7 + 3.07 * i
        P([2.5, 3.4, 0.1], [x, 2.85, Z0 + 0.25], GREEN_D); P([2.1, 3.0, 0.12], [x, 2.85, Z0 + 0.29], GREEN)
    for sx, x in ((1, X0), (-1, X1)):
        P([0.26, 4.9, zl - .1], [x + sx * 0.13, 2.6, zc + .05], GREEN); P([0.42, 0.3, zl - .1], [x + sx * 0.21, 5.2, zc + .05], GOLD); P([0.38, 0.68, zl - .1], [x + sx * 0.19, 0.44, zc + .15], GREEN_D)
    # back wall: paintings (gold frames; a cheese still life in the middle), sconces
    def painting(x, y, w, h, bg, shapes):
        P([w + 0.5, h + 0.5, 0.2], [x, y, Z0 + 0.1], GOLD); P([w + 0.16, h + 0.16, 0.1], [x, y, Z0 + 0.23], WOOD_D); P([w, h, 0.08], [x, y, Z0 + 0.29], bg)
        for i, (sx, sy, sw, sh, c, shp) in enumerate(shapes):
            P([sw, sh, 0.06 + 0.02 * i], [x + sx, y + sy, Z0 + 0.36 + 0.02 * i], c, shape=shp, noShadow=True)
    painting(-3.6, 8.3, 3.6, 2.7, "#7C3F33", [(0, -0.95, 3.5, 0.75, "#5A3322", "box"), (-0.3, -0.2, 1.7, 0.9, "#F3B93A", "box"), (0.95, -0.25, 0.7, 0.7, "#C73A30", "sphere"),
                                              (-0.7, 0.0, 0.26, 0.26, "#D7951F", "sphere"), (0.1, -0.35, 0.34, 0.3, "#D7951F", "sphere")])
    painting(3.2, 8.3, 2.5, 3.1, "#35506B", [(0, -0.9, 1.7, 1.3, "#23252C", "box"), (0, 0.35, 1.1, 1.2, "#E8BE94", "sphere"), (0, 1.0, 1.2, 0.5, "#4A2F20", "sphere"), (0, 0.12, 0.7, 0.14, "#2B1B12", "box")])
    for x in (-7.5, 0.0, 7.0):
        P([0.5, 0.9, 0.2], [x, 7.6, Z0 + 0.1], GOLD); P([0.14, 0.14, 0.6], [x, 7.5, Z0 + 0.45], GOLD)
        P([0.62, 0.8, 0.62], [x, 8.05, Z0 + 0.75], None, shape="cylinder", glow="#FFD796")
    # kitchen double door, back left
    P([5.0, 8.2, 0.5], [-10.8, 4.14, Z0 + 0.13], WOOD_D)
    for sx in (-1, 1):
        P([2.16, 7.6, 0.2], [-10.8 + sx * 1.12, 3.85, Z0 + 0.36], WOOD); P([1.0, 1.0, 0.1], [-10.8 + sx * 1.12, 5.7, Z0 + 0.46], "#CFE3E8", shape="box")
        P([0.12, 1.2, 0.2], [-10.8 + sx * 0.3, 3.7, Z0 + 0.5], GOLD)
    # bar on the right wall: counter, shelves of bottles
    BX, B0, B1 = X1 - 0.2, -8.5, 6.5; bc, bl = (B0 + B1) / 2, B1 - B0
    P([1.9, 3.7, bl], [X1 - 3.6, 1.95, bc], WOOD); P([2.4, 0.26, bl + 0.5], [X1 - 3.6, 3.95, bc], "#2B2024"); P([0.14, 0.14, bl], [X1 - 4.9, 0.9, bc], GOLD)
    for k in range(5):
        P([0.1, 2.6, 2.3], [X1 - 4.6, 2.1, B0 + 1.6 + k * 2.95], WOOD_D)
    P([0.24, 6.4, bl], [BX, 8.1, bc], WOOD_D)
    cols = ["#2E6B3A", "#8C2F2A", "#D9A13B", "#3B5F8A", "#5B2F52", "#C9C4B4", "#2B2B30", "#B5562B"]
    for r, y in enumerate((5.6, 7.7, 9.8)):
        P([1.0, 0.16, bl - 0.4], [BX - 0.55, y, bc], WOOD); P([0.08, 0.07, bl - 0.6], [BX - 0.2, y - 0.14, bc], None, glow="#FFCB80")
        for i in range(17):
            z = B0 + 0.8 + i * 0.85; h = 1.0 + 0.18 * ((i * 3 + r) % 3); c = cols[(i * 5 + r * 3) % 8]
            P([0.4, h, 0.4], [BX - 0.6, y + 0.08 + h / 2, z], c, shape="cylinder", noShadow=True); P([0.15, 0.45, 0.15], [BX - 0.6, y + h + 0.28, z], c, shape="cylinder", noShadow=True)
    # left wall: two tall windows with curtains
    for z in (-4.5, 4.0):
        P([0.3, 7.0, 4.6], [X0 + 0.15, 7.2 - 0.6, z], GOLD); P([0.14, 6.4, 4.0], [X0 + 0.40, 6.6, z], None, glow="#BFD9EE")
        P([0.14, 6.3, 0.16], [X0 + 0.5, 6.6, z + .02], WOOD); P([0.12, 0.16, 4.0], [X0 + 0.49, 7.2, z], WOOD)
        P([0.2, 0.2, 7.0], [X0 + 0.8, 10.5, z], GOLD)
        for s in (-1, 1):
            for k in range(4):
                P([0.1, 9.6, 0.5], [X0 + (0.75 if k % 2 else 0.9), 5.6, z + s * (2.1 + 0.36 * k)], "#8E2F3C", rotY=0.3 if k % 2 else -0.3)
    # chandelier over the table (high, out of the low cameras' way)
    P([0.1, 1.6, 0.1], [0, H - 0.8, 2.6], GOLD, shape="cylinder", noShadow=True); P([3.2, 0.14, 3.2], [0, 10.2, 2.6], GOLD, shape="cylinder", noShadow=True)
    for i in range(8):
        a = i * PI / 4
        P([0.36, 0.55, 0.36], [1.45 * math.cos(a), 10.55, 2.6 + 1.45 * math.sin(a)], None, shape="sphere", glow="#FFE2AC")

    # tables: cloth top + skirt, a candle; chairs
    def chair(x, z, rot, col="#8E2F3C", low=False):         # low: a short back, so a sitter's head can hang over it
        i = f"rc{len(PROPS)}"; P([2.0, 0.4, 1.9], [x, SEAT - 0.2, z], col, id=i, rotY=rot, noCollide=True)
        ch = lambda size, pos, c, **k: P(size, pos, c, parent=i, noCollide=True, **k)
        h, y = (1.75, 1.125) if low else (3.0, 1.75)
        ch([2.0, h, 0.34], [0, y, -0.92], WOOD); ch([1.56, h - 0.7, 0.46], [0, y, -0.9], col)
        for sx in (-1, 1):
            for sz in (-1, 1):
                ch([0.2, SEAT - 0.4, 0.2], [sx * 0.85, -(SEAT - 0.4) / 2 - 0.2, sz * 0.8], WOOD_D)
    def table(x0, x1, z0, z1, candle=None):
        x, z, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        P([w, 0.2, d], [x, TH - 0.1, z], CLOTH, noCollide=True)
        for s in (-1, 1):                                     # cloth hanging on the four sides
            P([w - 0.03, 1.5, 0.07], [x, TH - 0.8, z + s * (d / 2 - 0.08)], "#D3CBBD", noCollide=True); P([0.07, 1.4, d - 0.2], [x + s * (w / 2 - 0.09), TH - 0.8, z], "#D3CBBD", noCollide=True)
            P([w + 0.03, 0.12, 0.1], [x, TH - 1.46, z + s * (d / 2 - 0.05)], GOLD, noCollide=True)
        P([0.8, TH - 0.4, 0.8], [x, (TH - 0.4) / 2 + 0.1, z], WOOD_D, noCollide=True)
        if candle:
            cx, cz = candle
            P([0.6, 0.12, 0.6], [cx, TH + 0.06, cz], GOLD, shape="cylinder"); P([0.22, 0.9, 0.22], [cx, TH + 0.55, cz], "#FBF6E8", shape="cylinder"); P([0.14, 0.3, 0.14], [cx, TH + 1.16, cz], None, shape="sphere", glow="#FFC45A")
    table(TX0, TX1, TZ0, TZ1); chair(0, CZ, 0, low=True)
    for x, z in ((-8.0, -5.8), (6.2, -6.6), (-8.2, 3.4)):
        table(x - 1.7, x + 1.7, z - 1.5, z + 1.5, (x, z)); chair(x, z - 2.4, 0); chair(x, z + 2.4, PI)
        P([1.3, 0.08, 1.3], [x + 0.8, TH + 0.04, z + 0.6], "#FFFFFF", shape="cylinder"); P([1.3, 0.08, 1.3], [x - 0.8, TH + 0.04, z - 0.6], "#FFFFFF", shape="cylinder")
    return PROPS
