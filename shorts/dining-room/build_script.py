"""Dining room set, modelled on a sunny Mediterranean dining room photo:
terracotta tile floor, geometric orange rug, walnut table with beige upholstered chairs and a white kid's high chair,
glass patio door with sheer curtains, tall white glass-front cabinets, kitchen counter, dark ceiling beams, bulb pendant.

Import:  from build_script import dining_room   (returns a list of props, offset by ox, oz)
Run:     python3 shorts/dining-room/build_script.py   -> writes script.json (inspection views, 1 s each) + z-fight check.

Local layout (before the offset): room x -16..16, z -13 (patio door wall) .. 13, floor y 0, ceiling y 13.
Table centre (-1, 0.5). Scale: a character is 5 studs tall.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from zfight import zfight_check  # noqa: E402

PI = math.pi
X0, X1, Z0, Z1, H, T = -16.0, 16.0, -13.0, 13.0, 13.0, 0.6

PLASTER = "#E3DACB"
PLASTER_D = "#D6CCBC"
CEIL = "#F2EEE6"
BEAM = "#4A3526"
TILE = ["#B9663F", "#C2714A", "#AE5D3A", "#B66A47"]
GROUT = "#8E5A40"
WALNUT = "#5C4635"
WALNUT_D = "#4A3829"
FABRIC = "#D8CDBE"
FABRIC_D = "#CBBFAF"
WHITE = "#F4F2EC"
FRAME = "#4B3324"
GLASS = "#DDEFF5"
RUG_BASE = "#F1E6D3"
RUG_OR = "#D9772F"
RUG_RUST = "#B9502A"
RUG_MAR = "#6B2A22"
RUG_BLUE = "#AFC3D2"
LEAF = "#2F5B2A"
LEAF_L = "#3E7034"
OAK = "#C9A26C"
BRASS = "#B08A4E"


def dining_room(ox=0.0, oz=0.0, idp="dr_"):
    PROPS = []

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + (0 if "parent" in kw else ox), 4), round(pos[1], 4),
                                                          round(pos[2] + (0 if "parent" in kw else oz), 4)]}
        if color:
            p["color"] = color
        if "id" in kw:
            kw["id"] = idp + kw["id"]
        if "parent" in kw:
            kw["parent"] = idp + kw["parent"]
        p.update(kw)
        PROPS.append(p)
        return p

    # ------------------------------------------------------------ floor: terracotta tiles on a grout bed
    P([X1 - X0, 0.4, Z1 - Z0], [0, -0.2, 0], GROUT, floor=True, noShadow=True)
    ts, gap = 2.6, 0.08
    nx, nz = int((X1 - X0) / ts), int((Z1 - Z0) / ts)
    for i in range(nx):
        for k in range(nz):
            x = X0 + (i + 0.5) * (X1 - X0) / nx
            z = Z0 + (k + 0.5) * (Z1 - Z0) / nz
            P([(X1 - X0) / nx - gap, 0.1, (Z1 - Z0) / nz - gap], [x, 0.05, z], TILE[(i * 3 + k * 5 + i * k) % 4], floor=True, noShadow=True)

    # ------------------------------------------------------------ ceiling + beams
    P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True)
    for bz in (-10.2, -1.5, 7.5):
        P([X1 - X0, 0.9, 0.9], [0, H - 0.45, bz], BEAM, flat=True, noShadow=True)
    P([X1 - X0 - 0.04, 0.5, 0.5], [0, H - 0.25, Z0 + 0.25], BEAM, flat=True, noShadow=True)   # wall plate over the patio door

    # ------------------------------------------------------------ walls (outside the room box), skirting
    DX0, DX1, DTOP = -6.5, 3.5, 10.4          # patio door opening in the back wall
    # back wall around the opening
    P([DX0 - X0, H, T], [(X0 + DX0) / 2, H / 2, Z0 - T / 2], PLASTER)
    P([X1 - DX1, H, T], [(DX1 + X1) / 2, H / 2, Z0 - T / 2], PLASTER)
    P([DX1 - DX0, H - DTOP, T], [(DX0 + DX1) / 2, (H + DTOP) / 2, Z0 - T / 2], PLASTER)
    P([T, H, Z1 - Z0 + 2 * T], [X0 - T / 2, H / 2, 0], PLASTER_D)     # left
    P([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], PLASTER_D)     # right
    P([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], PLASTER)               # front (behind the usual camera)
    SK = "#CDBFAA"
    P([DX0 - X0 - 0.04, 0.5, 0.14], [(X0 + DX0) / 2, 0.35, Z0 + 0.07], SK)
    P([6.0 - DX1 - 0.04, 0.5, 0.14], [(DX1 + 6.0) / 2, 0.35, Z0 + 0.07], SK)
    P([0.14, 0.5, Z1 - Z0 - 0.3], [X0 + 0.07, 0.36, 0], SK)
    P([X1 - X0 - 0.3, 0.5, 0.14], [0, 0.37, Z1 - 0.07], SK)

    # ------------------------------------------------------------ patio door: dark frame, glass, sliding panel
    FW = 0.45
    P([FW, DTOP - FW, 0.7], [DX0 + FW / 2, (DTOP - FW) / 2, Z0 - 0.05], FRAME)
    P([FW, DTOP - FW, 0.7], [DX1 - FW / 2, (DTOP - FW) / 2, Z0 - 0.05], FRAME)
    P([DX1 - DX0, FW, 0.78], [(DX0 + DX1) / 2, DTOP - FW / 2, Z0 - 0.04], FRAME)
    P([DX1 - DX0 - 2 * FW, 0.25, 0.8], [(DX0 + DX1) / 2, 0.125, Z0 - 0.06], FRAME, floor=True)    # threshold
    xm = (DX0 + DX1) / 2
    P([0.3, DTOP - FW - 0.25, 0.5], [xm + 2.0, (DTOP - FW + 0.25) / 2, Z0 - 0.15], FRAME)          # sliding panel mullion
    P([DX1 - DX0 - 2 * FW, DTOP - FW - 0.25, 0.08], [xm, (DTOP - FW + 0.25) / 2, Z0 - 0.2], GLASS, alpha=0.12)

    # ------------------------------------------------------------ outside: patio, roof overhang, white wall, outdoor furniture
    PZ = Z0 - T
    P([36, 0.4, 26], [-1, -0.21, PZ - 13], "#D8D2C6", floor=True, noShadow=True)                    # patio slabs
    P([40, 12, 1.0], [-1, 6, PZ - 26], "#F3F1EA")                                                     # white garden wall
    P([40.4, 0.5, 1.3], [-1, 12.2, PZ - 26], "#D9D2C4")                                                 # wall coping
    # terracotta roof overhang, rows of half-round tiles (cylinders) on a sloped deck
    slope = 0.32
    P([24, 0.3, 8.5], [-1, 11.6, PZ - 4.0], "#E8E2D6", rotX=-slope)                                   # deck
    for r in range(13):
        P([0.75, 8.8, 0.75], [-12.6 + r * 1.93, 11.98, PZ - 4.0], "#C4643A", shape="cylinder", rotX=PI / 2 - slope)
    for r in range(12):
        P([0.6, 8.75, 0.6], [-11.63 + r * 1.93, 11.86, PZ - 4.0], "#A9512E", shape="cylinder", rotX=PI / 2 - slope)
    P([24.4, 0.35, 0.35], [-1, 10.25, PZ - 8.1], "#6B4A33")                                             # eave beam
    for bx in (-11, -1, 9):
        P([0.6, 10.2, 0.6], [bx, 5.1, PZ - 7.9], "#6B4A33")                                           # posts
    # outdoor table + slatted chairs (pale wood)
    P([7, 0.25, 3.4], [-3, 3.0, PZ - 14], OAK)
    for sx in (-1, 1):
        for sz in (-1, 1):
            P([0.3, 2.85, 0.3], [-3 + sx * 3.0, 1.43, PZ - 14 + sz * 1.3], "#B48E5B")
    for cx in (-5, -1):
        P([2.0, 0.2, 2.0], [cx, 1.9, PZ - 11.3], OAK)
        for s in range(5):
            P([1.9, 0.28, 0.12], [cx, 2.4 + s * 0.6, PZ - 10.15 + s * 0.12], OAK, rotX=-0.2)
        for sx in (-1, 1):
            P([0.18, 4.6, 0.18], [cx + sx * 0.82, 2.3, PZ - 10.3], "#B48E5B", rotX=-0.2)
            P([0.18, 1.8, 0.18], [cx + sx * 0.85, 0.9, PZ - 12.1], "#B48E5B")
    # grill + bushes
    P([3.0, 1.6, 2.0], [7, 4.2, PZ - 22], "#C9CBCC")
    P([3.2, 0.2, 2.2], [7, 3.3, PZ - 22], "#A9ABAD")
    for sx in (-1, 1):
        P([0.18, 3.2, 0.18], [7 + sx * 1.3, 1.6, PZ - 22], "#8E9092")
    for bx, by, bs in ((5.5, 2.4, 4.5), (11, 2.8, 5.5), (-13, 2.6, 5.0), (1.0, 2.0, 3.6)):
        P([bs, bs * 0.85, bs], [bx, by, PZ - 24], "#7FA05A", shape="sphere")
        P([bs * 0.5, bs * 0.45, bs * 0.5], [bx + 1.1, by + 1.5, PZ - 23.2], "#E9DB6A", shape="sphere")

    # ------------------------------------------------------------ curtain rail + sheer curtains (left of the door)
    P([X1 - X0 - 10.5, 0.16, 0.16], [X0 + (X1 - X0 - 10.5) / 2 + 0.1, 11.3, Z0 + 0.75], WHITE, shape="box")
    for bx in (X0 + 0.6, -5.5, 4.6):
        P([0.16, 0.16, 0.7], [bx, 11.3, Z0 + 0.38], WHITE)
    # pleats: alternating depth, each its own panel so nothing is coplanar
    x = X0 + 0.35
    k = 0
    while x < -4.6:
        dz = 1.0 if k % 2 == 0 else 1.18
        P([0.62, 11.0, 0.05], [x, 5.62, Z0 + dz], "#FBFAF6", alpha=0.6, rotY=0.22 if k % 2 == 0 else -0.22)
        x += 0.42
        k += 1

    # ------------------------------------------------------------ fiddle-leaf fig in a pot (left corner, by the curtains)
    fx, fz = X0 + 2.6, Z0 + 3.4
    P([2.4, 2.4, 2.4], [fx, 1.2, fz], "#E8E3DA", shape="cylinder")
    P([2.2, 0.12, 2.2], [fx, 2.3, fz], "#4A3A2C", shape="cylinder")
    P([0.25, 7.5, 0.25], [fx, 5.9, fz], "#6B5038", shape="cylinder")
    import random
    rnd = random.Random(7)
    for i in range(7):
        a = i * 0.9
        P([0.09, 1.6, 0.09], [fx + math.cos(a) * 0.55, 5.0 + i * 0.85, fz + math.sin(a) * 0.55], "#6B5038", shape="cylinder",
          rotZ=-math.cos(a) * 0.9, rotX=math.sin(a) * 0.9)
    for i in range(46):
        a = i * 2.4
        hgt = 4.0 + (i % 23) * 0.36
        r = 0.5 + rnd.random() * 1.1
        P([1.35, 0.12, 1.0], [fx + math.cos(a) * r, hgt, fz + math.sin(a) * r], LEAF if i % 3 else LEAF_L,
          shape="sphere", rotY=-a, rotZ=0.35 + rnd.random() * 0.5, noShadow=False)

    # ------------------------------------------------------------ tall white cabinets with glass doors (back wall, right)
    CX0, CW, CD = 6.0, 3.0, 2.2
    for c in range(2):
        cx = CX0 + CW * (c + 0.5) + 0.04 * c
        cz = Z0 + CD / 2
        P([CW - 0.02, 12.9, 0.12], [cx, 6.45, Z0 + 0.06], WHITE)                          # back panel
        for sx in (-1, 1):
            P([0.14, 12.9, CD - 0.14], [cx + sx * (CW / 2 - 0.08), 6.45, cz + 0.05], WHITE)   # sides
        P([CW - 0.3, 0.18, CD - 0.3], [cx, 0.6, cz], WHITE)                               # bottom
        P([CW - 0.3, 0.25, CD - 0.3], [cx, 3.1, cz], WHITE)                               # waist
        P([CW - 0.3, 0.25, CD - 0.3], [cx, 7.6, cz], WHITE)
        P([CW - 0.3, 0.2, CD - 0.3], [cx, 12.75, cz], WHITE)                              # top
        P([CW - 0.3, 0.5, 0.12], [cx, 0.25, Z0 + CD - 0.1], "#E2DED6")                    # toe kick
        # glass doors: lower 0.7..3.0, middle 3.2..7.5, upper 7.7..12.6; white rails around each
        for y0, y1 in ((0.7, 3.0), (3.22, 7.48), (7.72, 12.65)):
            ym, hh = (y0 + y1) / 2, y1 - y0
            P([CW - 0.38, hh - 0.3, 0.05], [cx, ym, Z0 + CD - 0.04], GLASS, alpha=0.18)
            P([CW - 0.3, 0.15, 0.12], [cx, y0 + 0.075, Z0 + CD + 0.06], WHITE)
            P([CW - 0.3, 0.15, 0.12], [cx, y1 - 0.075, Z0 + CD + 0.06], WHITE)
            for sx in (-1, 1):
                P([0.15, hh - 0.3, 0.12], [cx + sx * (CW / 2 - 0.22), ym, Z0 + CD + 0.06], WHITE)
        # shelves + dishes
        for sy in (5.4, 9.3, 11.0):
            P([CW - 0.32, 0.1, CD - 0.4], [cx, sy, cz - 0.05], WHITE)
        for j, sy in enumerate((3.22, 5.45, 7.72, 9.35, 11.05)):
            base = sy + 0.12 + (0.02 if sy in (5.4, 9.3, 11.0) else 0.1)
            if (j + c) % 3 == 0:
                for b in range(3):
                    P([0.9, 0.12, 0.9], [cx - 0.55 + 0.05 * b, base + 0.06 + 0.14 * b, cz - 0.1], "#EFEBE3", shape="cylinder")
                P([0.7, 1.4, 0.7], [cx + 0.75, base + 0.7, cz - 0.2], "#E7C766" if c == 0 else "#DCD5C7", shape="sphere")
            elif (j + c) % 3 == 1:
                P([1.0, 0.45, 1.0], [cx - 0.45, base + 0.23, cz - 0.15], "#ECE7DD", shape="cylinder")
                P([0.6, 0.3, 0.6], [cx + 0.6, base + 0.15, cz], "#C9A57A", shape="cylinder")
            else:
                for b in range(4):
                    P([0.4, 0.55, 0.4], [cx - 0.85 + b * 0.55, base + 0.28, cz - 0.1], "#F7F6F1", shape="cylinder", alpha=0.6)
        # handles
        P([0.06, 0.6, 0.1], [cx + (0.95 if c == 0 else -0.95), 3.7, Z0 + CD + 0.17], "#B9B4AA")

    # ------------------------------------------------------------ kitchen counter along the right wall + backsplash + rail
    KX = X1 - 1.4
    KZ0, KZ1 = -10.5, 4.0
    P([2.6, 2.9, KZ1 - KZ0], [KX - 0.1, 1.55, (KZ0 + KZ1) / 2], WHITE)                     # base cabinets
    P([2.4, 0.4, KZ1 - KZ0 - 0.36], [KX + 0.05, 0.3, (KZ0 + KZ1) / 2], "#DDD8CF")         # toe kick (inset)
    P([3.0, 0.25, KZ1 - KZ0 + 0.3], [KX - 0.1, 3.125, (KZ0 + KZ1) / 2], "#B98E5C")       # wood top
    n = 5
    for i in range(n):
        zc = KZ0 + (i + 0.5) * (KZ1 - KZ0) / n
        P([0.06, 2.3, (KZ1 - KZ0) / n - 0.2], [KX - 1.43, 1.6, zc], "#EDEAE3")               # door fronts
        P([0.08, 0.1, 0.9], [KX - 1.5, 2.5, zc], "#9E9890")                                   # handles
    P([0.14, 5.0, KZ1 - KZ0], [X1 - 0.07, 5.75, (KZ0 + KZ1) / 2], "#F6F5F1")               # backsplash
    for gy in range(1, 10):
        P([0.04, 0.05, KZ1 - KZ0 - 0.1], [X1 - 0.16, 3.25 + gy * 0.5, (KZ0 + KZ1) / 2], "#D8D6D0", noShadow=True)
    P([0.12, 0.12, 7.0], [X1 - 0.5, 6.2, -4.0], "#8A8A88", shape="box")                     # utensil rail
    for i, col in enumerate(("#5B4636", "#A07A50", "#6E6C69", "#A07A50", "#3C3C3C", "#B08A4E")):
        P([0.1, 1.5, 0.22], [X1 - 0.55, 5.4, -6.8 + i * 1.1], col)
    P([1.2, 0.08, 6.5], [X1 - 0.75, 8.6, -4.0], "#B98E5C")                                  # open shelf
    for i in range(4):
        P([0.8, 0.9, 0.8], [X1 - 0.75, 9.1, -6.5 + i * 1.6], ("#EFEBE3", "#C98D5A", "#EFEBE3", "#7C9AA8")[i], shape="cylinder")
    P([1.2, 1.4, 1.6], [KX - 0.3, 3.95, 1.8], "#3D3D3F")                                    # coffee machine
    P([0.9, 0.12, 1.2], [KX - 0.7, 3.32, -7.5], "#C89B66")                                  # cutting board
    P([1.0, 0.7, 1.0], [KX - 0.4, 3.6, -2.0], "#E6E2DA", shape="cylinder")                  # fruit bowl
    for i, col in enumerate(("#E0A23A", "#C9452F", "#8EB43F")):
        P([0.42, 0.42, 0.42], [KX - 0.55 + 0.25 * (i - 1), 4.05, -2.0 + 0.2 * (i - 1)], col, shape="sphere")

    # ------------------------------------------------------------ rug: cream base with staggered orange blocks, maroon + blue bars
    RX, RZ, RW, RD = -1.0, 0.8, 17.0, 13.0
    P([RW, 0.06, RD], [RX, 0.13, RZ], RUG_BASE, floor=True, noShadow=True)
    row_h = 1.3
    nrows = int((RD - 0.6) / row_h)
    xa, xb = RX - RW / 2 + 0.35, RX + RW / 2 - 0.35
    for r in range(nrows):
        z = RZ - RD / 2 + 0.45 + r * row_h
        x = xa - (1.7 if r % 2 else 0.0)
        while x < xb:
            x0, x1 = max(x, xa), min(x + 1.9, xb)
            if x1 - x0 > 0.4:
                P([x1 - x0, 0.07, 0.62], [(x0 + x1) / 2, 0.165, z + 0.31], RUG_OR if r % 3 else RUG_RUST, noShadow=True, noCollide=True)   # block
                P([x1 - x0, 0.07, 0.18], [(x0 + x1) / 2, 0.165, z + 0.73], RUG_MAR, noShadow=True, noCollide=True)                       # dark bar under it
            c0, c1 = max(x + 2.05, xa), min(x + 3.25, xb)
            if c1 - c0 > 0.3:
                P([c1 - c0, 0.07, 0.22], [(c0 + c1) / 2, 0.165, z + 0.5], RUG_BLUE, noShadow=True, noCollide=True)                        # pale blue dash in the gap
            x += 3.4
    # fringe-free border stripe
    for sz in (-1, 1):
        P([RW - 0.2, 0.11, 0.14], [RX, 0.185, RZ + sz * (RD / 2 - 0.12)], RUG_MAR, noShadow=True, noCollide=True)

    # ------------------------------------------------------------ dining table (walnut) — top y 3.2
    TX, TZ, TW, TD, TH = -1.0, 0.5, 10.5, 4.6, 3.2
    P([TW, 0.26, TD], [TX, TH - 0.13, TZ], WALNUT)
    P([TW - 0.2, 0.06, TD - 0.2], [TX, TH + 0.03, TZ], "#64503F", noShadow=True)          # leaf seam inlay (raised a hair, smaller)
    P([TW - 1.4, 0.4, TD - 1.0], [TX, TH - 0.46, TZ], WALNUT_D)                          # apron
    for sx in (-1, 1):
        for sz in (-1, 1):
            P([0.38, TH - 0.26, 0.38], [TX + sx * (TW / 2 - 0.55), (TH - 0.26) / 2, TZ + sz * (TD / 2 - 0.5)], WALNUT_D)

    # wooden toys on the table
    toys = [([0.6, 0.35, 0.6], [-0.4, 0.18, 0.0], "#D9B98E", "box"), ([0.5, 0.5, 0.5], [0.4, 0.25, 0.3], "#E2C59C", "box"),
            ([0.35, 0.8, 0.35], [-0.9, 0.4, -0.4], "#2A2A2C", "box"), ([0.45, 0.45, 0.45], [-0.9, 1.0, -0.4], "#2A2A2C", "sphere"),
            ([0.5, 0.6, 0.45], [0.0, 0.3, -0.6], "#F4F3EF", "sphere"), ([0.2, 0.55, 0.12], [-0.1, 0.85, -0.6], "#F4F3EF", "box"),
            ([0.2, 0.55, 0.12], [0.12, 0.85, -0.6], "#F4F3EF", "box"), ([0.45, 0.9, 0.45], [0.9, 0.45, -0.5], "#E5C93A", "cylinder"),
            ([0.7, 0.55, 0.7], [-1.6, 0.28, 0.1], "#7FA05A", "sphere"), ([0.9, 0.25, 0.4], [1.3, 0.13, 0.5], "#D6B48A", "box"),
            ([0.3, 0.3, 0.6], [1.9, 0.15, 0.1], "#C8A276", "cylinder"), ([0.55, 0.3, 0.55], [-0.6, 0.15, 0.8], "#CFAE84", "cylinder")]
    for s, p, c, shp in toys:
        P(s, [TX + 0.8 + p[0], TH + 0.06 + p[1], TZ - 0.3 + p[2]], c, shape=shp, noCollide=True,
          **({"rotX": PI / 2} if shp == "cylinder" and s[2] > s[0] else {}))
    # black cat ears
    for sx in (-1, 1):
        P([0.12, 0.2, 0.1], [TX + 0.8 - 0.9 + sx * 0.13, TH + 0.06 + 1.3, TZ - 0.3 - 0.4], "#2A2A2C", noCollide=True)
    # placemats + a water jug
    for mx in (-3.3, 1.3):
        P([2.0, 0.04, 1.4], [TX + mx, TH + 0.08, TZ + 1.4], "#E9E0CF", noShadow=True)
    P([0.8, 1.4, 0.8], [TX - 3.8, TH + 0.76, TZ - 0.6], "#EAF2F4", shape="cylinder", alpha=0.55)

    # ------------------------------------------------------------ upholstered chairs (face +z at rotY 0, children of the seat)
    def chair(cid, x, z, rot, throw=False):
        SH = 1.95
        P([2.2, 0.45, 2.1], [x, SH, z], FABRIC, id=cid, rotY=rot)
        ch = lambda size, pos, color, **kw: P(size, pos, color, parent=cid, noCollide=True, **kw)
        ch([2.2, 2.8, 0.4], [0, 1.62, -0.88], FABRIC_D, rotX=-0.08)                    # back (behind the seat)
        ch([2.05, 0.08, 1.95], [0, -0.27, 0.0], "#BFB3A2")                              # seat underside rail
        for sx in (-1, 1):
            for sz in (-1, 1):
                ch([0.2, SH - 0.1, 0.2], [sx * 0.85, -(SH - 0.1) / 2 - 0.24, sz * 0.8], WALNUT, rotX=-sz * 0.12, rotZ=sx * 0.12)
        if throw:
            ch([1.1, 0.12, 0.6], [-0.35, 3.08, -0.85], "#3A4048")                       # grey throw over the top
            ch([1.0, 1.7, 0.1], [-0.35, 2.2, -0.6], "#3A4048", rotX=-0.08)             # hanging front
            ch([1.0, 1.0, 0.1], [-0.35, 2.55, -1.15], "#3A4048", rotX=-0.08)            # hanging back

    # rotY 0: the back sits at local -z, so the sitter faces +z. Backs always point away from the table.
    chair("c1", TX - 3.2, TZ - 3.0, 0)                  # far side, facing the table (+z)
    chair("c2", TX + 0.0, TZ - 3.0, 0)
    chair("c3", TX + 3.2, TZ - 3.0, 0)
    chair("c4", TX - 3.0, TZ + 3.0, PI, throw=True)     # near side, facing -z
    chair("c5", TX + 0.4, TZ + 3.0, PI)
    chair("c6", TX - 6.6, TZ, PI / 2)                   # left end, facing +x

    # ------------------------------------------------------------ white kid's high chair (near side, right)
    hx, hz = TX + 3.6, TZ + 3.3
    P([1.7, 0.2, 1.6], [hx, 3.1, hz], WHITE, id="hc")
    hc = lambda size, pos, **kw: P(size, pos, WHITE, parent="hc", noCollide=True, **kw)
    hc([1.7, 2.3, 0.2], [0, 1.25, 0.75], rotX=0.08)                    # back
    for sx in (-1, 1):
        hc([0.2, 0.9, 1.4], [sx * 0.85, 0.5, 0.0])                     # side arms
        for sz in (-1, 1):
            hc([0.2, 3.3, 0.2], [sx * 0.75, -1.7, sz * 0.6], rotX=sz * 0.14, rotZ=-sx * 0.1)
    hc([1.6, 0.14, 0.6], [0, -1.6, -0.75])                             # footrest
    P([0.6, 0.35, 0.4], [hx - 0.2, 3.4, hz - 0.1], "#AFC7C8", shape="sphere", noCollide=True)   # soft toy on the seat

    # ------------------------------------------------------------ pendant: cord, brass holder, glass bulb with a glowing filament
    px, pz = TX + 1.0, TZ - 0.2
    P([0.05, 3.6, 0.05], [px, H - 1.8, pz], "#2B2B2B", shape="cylinder", noShadow=True)
    P([0.3, 0.6, 0.3], [px, H - 3.9, pz], BRASS, shape="cylinder")
    P([0.9, 1.1, 0.9], [px, H - 4.65, pz], "#F2F4F0", shape="sphere", alpha=0.35)
    P([0.22, 0.4, 0.22], [px, H - 4.6, pz], None, shape="sphere", glow="#FFD9A0")
    P([0.6, 0.12, 0.6], [px, H - 0.06, pz], WHITE, shape="cylinder", noShadow=True)          # ceiling rose

    # ------------------------------------------------------------ left wall: sideboard, mirror, lamp, art
    SBZ = 4.5
    P([2.0, 2.6, 6.0], [X0 + 1.0, 1.55, SBZ], OAK)
    P([1.6, 0.25, 5.6], [X0 + 1.0, 0.125, SBZ], "#8C6A45")
    for i in range(3):
        P([0.05, 2.1, 1.8], [X0 + 2.03, 1.6, SBZ - 1.95 + i * 1.95], "#BF955F")
        P([0.08, 0.5, 0.1], [X0 + 2.1, 1.9, SBZ - 1.95 + i * 1.95 + 0.6], BRASS)
    P([0.6, 1.6, 0.6], [X0 + 1.0, 3.65, SBZ - 2.0], "#2F2F33", shape="cylinder")             # lamp base
    P([1.6, 1.1, 1.6], [X0 + 1.0, 4.9, SBZ - 2.0], "#F4EBDC", shape="cylinder")
    P([0.7, 1.1, 0.7], [X0 + 1.0, 3.4, SBZ + 1.6], "#C4643A", shape="sphere")                 # vase
    P([0.15, 4.0, 3.2], [X0 + 0.08, 6.9, SBZ], OAK)                                           # round-ish mirror frame
    P([0.1, 3.5, 2.7], [X0 + 0.2, 6.9, SBZ], "#C9D6DC")
    P([0.12, 3.2, 4.6], [X0 + 0.06, 7.5, -4.0], "#E3D3B6")                                    # framed print
    P([0.06, 2.8, 4.2], [X0 + 0.15, 7.5, -4.0], "#C88D5C")
    P([0.04, 1.4, 1.6], [X0 + 0.2, 7.6, -4.6], "#6C8E78")

    # ------------------------------------------------------------ front wall (z = Z1): doorway, clock, bench
    P([4.6, 8.1, 0.5], [-7.0, 4.05, Z1 - 0.25], WHITE)                                        # door casing
    P([4.0, 7.6, 0.56], [-7.0, 3.8, Z1 - 0.3], "#B98E5C")                                      # door
    P([0.25, 0.25, 0.35], [-5.4, 3.7, Z1 - 0.62], BRASS, shape="sphere")
    P([1.8, 0.2, 1.8], [3.0, 9.0, Z1 - 0.1], "#2C2C2C", shape="cylinder", rotX=PI / 2)        # wall clock
    P([1.55, 0.1, 1.55], [3.0, 9.0, Z1 - 0.25], "#FAF8F2", shape="cylinder", rotX=PI / 2)
    P([0.08, 0.6, 0.05], [3.0, 9.2, Z1 - 0.32], "#222222")
    P([0.45, 0.06, 0.05], [3.15, 9.0, Z1 - 0.37], "#222222")
    P([7.0, 0.4, 2.0], [9.5, 1.9, Z1 - 1.1], OAK)                                             # bench by the wall
    for sx in (-1, 1):
        P([0.35, 1.7, 1.7], [9.5 + sx * 3.1, 0.85, Z1 - 1.1], "#A88459")
    for i, col in enumerate(("#E2C99A", "#9DB2B9")):
        P([1.6, 1.4, 0.5], [8.3 + i * 2.2, 2.75, Z1 - 0.5], col, rotX=-0.15)                     # cushions

    # ------------------------------------------------------------ dark slatted room divider (front right, toward the kitchen)
    for i in range(5):
        P([0.35, 12.95, 0.5], [12.6 - i * 0.0, 6.48, 6.2 + i * 1.1], "#3E2E22")
    P([0.6, 0.2, 5.4], [12.6, 0.1, 8.4], "#3E2E22")

    # ------------------------------------------------------------ ceiling light over the kitchen (flush disc)
    P([2.2, 0.15, 2.2], [11.5, H - 0.075, -4], None, shape="cylinder", glow="#FFF1D8")

    return PROPS


# ---------------------------------------------------------------- inspection sample
if __name__ == "__main__":
    PROPS = dining_room()
    bad = zfight_check(PROPS)
    for ia, ib, d, where in bad:
        print(f"[z-fight] {ia} {PROPS[ia]['size']}@{PROPS[ia]['pos']} vs {ib} {PROPS[ib]['size']}@{PROPS[ib]['pos']} gap {d} near {where}")
    print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")
    VIEWS = [
        ("like the photo", [10.5, 5.6, 12.2], [-3, 3.6, -9], 58),
        ("centre, toward the patio", [0, 6.5, 12], [-1, 4.5, -13], 62),
        ("patio door close", [-1, 5, -3], [-1, 6, -20], 62),
        ("toward the front wall", [2, 6, -10], [-2, 4, 13], 62),
        ("left wall: sideboard + mirror", [6, 5.5, 2], [-16, 4.5, 3], 62),
        ("right wall: kitchen", [-6, 5.5, -2], [16, 4, -3], 62),
        ("cabinets close", [3, 5.5, -3], [9, 6, -13], 58),
        ("table + toys close", [3.8, 6.4, 7.8], [-0.5, 3.4, 0], 50),
        ("chairs from the side", [-12, 3.8, 8.5], [0, 2.2, 0.5], 58),
        ("high chair close", [7, 4.0, 8], [2.6, 3.0, 3.8], 52),
        ("pendant, looking up", [3, 3.8, 4], [0, 9.5, 0.3], 60),
        ("rug, low", [8, 0.9, 9], [-3, 0.2, 0], 60),
        ("plant + curtains", [-6, 5.5, -3], [-14, 6, -10], 60),
        ("top down", [-1, 12.4, 0.6], [-1, 0, 0.5], 80),
    ]
    script = {
        "fps": 30, "duration": len(VIEWS), "title": "", "captions": False, "transitions": False, "autoFrame": False,
        "lighting": "skit",
        "characters": {"noob": {"position": [-11.0, 0, 10.0], "rotationY": 0.6, "scale": 0.72, "headScale": 1.3}},
        "lightingOverrides": {
            "ambient": 0.75, "ambientSky": "#C9BBA6", "ambientGround": "#7A5A44",
            "key": 2.3, "keyColor": "#FFE2B8", "keyDir": [0.35, -0.55, 0.75],
            "fill": 0.2, "fillColor": "#B9C4D8", "fillDir": [-0.5, -0.3, -0.8],
            "rim": 0.1, "shadowDarkness": 0.2, "exposure": 1.1,
            "grade": {"globalSaturation": -4, "highlightsHue": 40, "highlightsDensity": 10},
        },
        "lights": [{"pos": [0, 9.6, 0.3], "color": "#FFD9A0", "intensity": 0.45, "range": 14},
                   {"pos": [-1, 6, -9], "color": "#FFF0DA", "intensity": 0.6, "range": 18}],
        "shots": [{"start": k, "type": "medium", "focus": "noob", "pos": v[1], "target": v[2], "fov": v[3], "move": "static"}
                  for k, v in enumerate(VIEWS)],
        "props": PROPS,
    }
    with open(os.path.join(HERE, "script.json"), "w") as f:
        json.dump(script, f, indent=1)
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    json.dump({"duration": len(VIEWS), "lines": []}, open(os.path.join(build, "timeline.json"), "w"))   # no voice: silent timeline
    os.system(f"ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=24000:cl=mono -t {len(VIEWS)} {build}/voice.wav")
    print("views:", ", ".join(f"{k}s {v[0]}" for k, v in enumerate(VIEWS)))
    if bad:
        sys.exit(1)
