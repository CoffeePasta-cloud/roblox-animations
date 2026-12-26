"""More rooms of the family's house, in the living room's design (sets/living_room.py: same planks, walls, white trim, red curtains, picture frames).
`from sets.family_house import mirror_room, front_hall`

mirror_room(ox) -> (props, A): bedroom x -8..8, z -6..9, with a tall standing mirror that really reflects (prop id "mirror", facing +z);
  A["stand"] is where someone stands to look into it (facing -z).
front_hall(ox, door_keys) -> (props, A): the hall x -4.6..4.6, z -14..12, front door at the far end (prop id "fdoor", hinged, + rotY swings it out),
  outside nothing but blinding white with faint trees; A["door"] = [x, y, z] of the doorway. A["light"] is each room's own light."""
import math
import random

PI = math.pi
PLANK = ["#A9764A", "#9F6E43", "#A57249"]                          # the living room's colours
WALL, WALL2, CEIL, WHITE, SK = "#E2C6AE", "#D8B99C", "#F6F0E4", "#F6F5F0", "#CDBFAA"
DARK, WOOD, BRASS, RED = "#6B4A33", "#7A5636", "#D9B36A", "#A33B45"


def _put(out, ox):
    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + (0 if kw.get("parent") else ox), 4), round(pos[1], 4), round(pos[2], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p
    return P


def _floor(P, x0, x1, z0, z1, along="z"):
    w, i, a = 1.3, 0, x0 if along == "z" else z0
    end = x1 if along == "z" else z1
    while a < end - 1e-6:
        b = min(end, a + w)
        P([b - a - 0.05, 0.4, z1 - z0] if along == "z" else [x1 - x0, 0.4, b - a - 0.05], [(a + b) / 2, -0.2, (z0 + z1) / 2] if along == "z" else [(x0 + x1) / 2, -0.2, (a + b) / 2], PLANK[i % 3], floor=True)
        a = b; i += 1
    P([x1 - x0 + 0.4, 0.3, z1 - z0 + 0.4], [(x0 + x1) / 2, -0.6, (z0 + z1) / 2], "#5A3E28", floor=True)


def _wall(P, axis, at, a0, a1, H, side, color=WALL, holes=()):
    """A plain wall. axis "x": it runs along x at z = at; "z": along z at x = at. side: +1/-1, where its back is. holes: (a0, a1, y0, y1)."""
    cuts = sorted({a0, a1, *(h for q in holes for h in q[:2])})
    for s0, s1 in zip(cuts, cuts[1:]):
        hole = next((q for q in holes if q[0] <= s0 + 1e-6 and q[1] >= s1 - 1e-6), None)
        for y0, y1 in ([(0, hole[2]), (hole[3], H)] if hole else [(0, H)]):
            if y1 - y0 > 0.05:
                c, d = (s0 + s1) / 2, at + side * 0.3; P([s1 - s0, y1 - y0, 0.6] if axis == "x" else [0.6, y1 - y0, s1 - s0], [c, (y0 + y1) / 2, d] if axis == "x" else [d, (y0 + y1) / 2, c], color)


def _picture(P, pos, w, h, col, yaw=0.0, inner="#F4EFE3"):
    s, c = math.sin(yaw), math.cos(yaw); q = lambda d: [pos[0] + s * d, pos[1], pos[2] + c * d]
    P([w, h, 0.14], q(0.07), DARK, rotY=yaw); P([w - 0.3, h - 0.3, 0.08], q(0.16), inner, rotY=yaw); P([w - 0.7, h - 0.7, 0.06], q(0.24), col, rotY=yaw)


def _lamp(P, x, y, z):
    """A table lamp with a warm shade."""
    P([0.9, 0.14, 0.9], [x, y + 0.07, z], "#5B4636", shape="cylinder"); P([0.16, 1.3, 0.16], [x, y + 0.75, z], "#5B4636", shape="cylinder"); P([1.3, 1.0, 1.3], [x, y + 1.75, z], None, shape="cylinder", glow="#E8B772")


def mirror_room(ox=0.0):
    out = []; P = _put(out, ox); X0, X1, Z0, Z1, H = -8.0, 8.0, -6.0, 9.0, 11.0
    _floor(P, X0, X1, Z0, Z1, "x")
    P([X1 - X0 + 2.4, 0.5, Z1 - Z0 + 2.4], [0, H + 0.25, (Z0 + Z1) / 2], CEIL); P([2.6, 0.2, 2.6], [0, H - 0.1, 3.5], "#FFF4DE", shape="cylinder")
    _wall(P, "x", Z0, X0 - 0.6, X1 + 0.6, H, -1, WALL2); _wall(P, "x", Z1, X0 - 0.6, X1 + 0.6, H, 1, WALL2); _wall(P, "z", X1, Z0, Z1, H, 1)
    WZ0, WZ1, WY0, WY1 = -4.4, 0.4, 3.4, 8.8                          # window in the left wall: the morning sun comes in here
    _wall(P, "z", X0, Z0, Z1, H, -1, holes=[(WZ0, WZ1, WY0, WY1)])
    cz, cy = (WZ0 + WZ1) / 2, (WY0 + WY1) / 2
    P([0.8, 0.36, WZ1 - WZ0 + 0.5], [X0 + 0.1, WY0 - 0.1, cz], WHITE); P([0.16, 0.18, WZ1 - WZ0 - 0.4], [X0 - 0.27, cy, cz], WHITE); P([0.28, WY1 - WY0 - 0.2, 0.18], [X0 - 0.27, cy, cz], WHITE)
    P([0.4, 26, 34], [X0 - 16, 6, cz], None, glow="#FFE8BE", noShadow=True)
    for k in range(4):
        for z0 in (WZ0 - 1.35, WZ1 + 0.1):
            P([0.06, WY1 - WY0 + 2.6, 0.42], [X0 + (0.42 if k % 2 else 0.58), cy - 0.56, z0 + 0.33 * k], RED, rotY=0.3 if k % 2 else -0.3)
    P([0.14, 0.14, WZ1 - WZ0 + 3.0], [X0 + 0.7, WY1 + 0.7, cz], DARK); P([0.55, 0.6, 0.55], [X0 + 0.25, WY0 + 0.38, cz + 1.4], "#C46F52", shape="cylinder"); P([0.8, 0.9, 0.8], [X0 + 0.25, WY0 + 1.05, cz + 1.4], "#5E9A58", shape="sphere")
    P([X1 - X0 - 0.04, 0.5, 0.14], [0, 0.35, Z0 + 0.07], SK); P([X1 - X0 - 0.36, 0.5, 0.14], [0, 0.37, Z1 - 0.07], SK); P([0.14, 0.5, Z1 - Z0 - 0.3], [X1 - 0.07, 0.36, 1.5], SK); P([0.14, 0.5, Z1 - Z0 - 0.4], [X0 + 0.07, 0.38, 1.5], SK)
    # the standing mirror
    MX, MZ, MW, MH = 0.0, -4.9, 4.0, 7.6; F = "#7A5636"
    P([MW, MH, 0.12], [MX, 0.55 + MH / 2, MZ], "#BFCBD0", id="mirror", mirror=True)
    for s in (-1, 1):
        P([0.42, MH + 0.7, 0.46], [MX + s * (MW / 2 + 0.2), 0.45 + MH / 2, MZ], F); P([0.5, 0.40, 1.9], [MX + s * (MW / 2 + 0.2), 0.26, MZ], F)
    P([MW + 0.05, 0.42, 0.36], [MX, 0.36, MZ], F); P([MW + 0.05, 0.42, 0.36], [MX, 0.72 + MH, MZ], F); P([MW + 1.1, 0.24, 0.7], [MX, 1.03 + MH, MZ], "#86603E"); P([MW - 0.1, MH, 0.2], [MX, 0.55 + MH / 2, MZ - 0.17], DARK)
    # right of the mirror: a chest of drawers with a lamp, books, a framed photo; pictures above
    WX = 5.4
    P([4.0, 3.4, 2.0], [WX, 1.7, -4.95], "#6E4A30"); P([4.3, 0.24, 2.2], [WX, 3.5, -4.9], "#86603E")
    for i in range(3):
        for sx in (-1, 1):
            P([1.75, 0.92, 0.08], [WX + sx * 0.96, 0.72 + 1.02 * i, -3.92], "#7E5838"); P([0.5, 0.12, 0.12], [WX + sx * 0.96, 0.85 + 1.02 * i, -3.84], BRASS)
    _lamp(P, WX + 1.3, 3.62, -5.0)
    for i, c in enumerate(("#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A")):
        P([0.3, 1.25 + 0.12 * (i % 2), 0.95], [WX - 1.75 + 0.34 * i, 4.26 + 0.06 * (i % 2), -5.1], c)
    P([0.85, 1.0, 0.1], [WX + 0.12, 4.15, -4.6], DARK, rotX=-0.12); P([0.62, 0.76, 0.06], [WX + 0.12, 4.15, -4.52], "#8FA7B8", rotX=-0.12)
    _picture(P, [4.4, 7.6, Z0], 1.9, 2.3, "#B98B6A"); _picture(P, [6.6, 8.0, Z0], 1.6, 1.6, "#7FA7C9"); _picture(P, [-3.9, 7.0, Z0], 1.8, 2.2, "#7E9C78")
    # left corner: a plant, and a school bag's stool
    P([1.3, 1.4, 1.3], [-5.6, 0.75, -4.7], "#C46F52", shape="cylinder")
    for i in range(6):
        a = i * 1.05; P([0.9, 2.6, 0.9], [-5.6 + 0.5 * math.cos(a), 2.6 + 0.3 * (i % 2), -4.7 + 0.5 * math.sin(a)], ["#5E9A58", "#6DAE64"][i % 2], shape="sphere", rotZ=-0.35 * math.cos(a), rotX=0.35 * math.sin(a))
    # the other end (seen in the mirror): the bed, a wardrobe, pictures
    P([5.4, 1.1, 7.0], [4.9, 1.0, 5.0], "#86603E"); P([5.0, 0.8, 6.6], [4.9, 1.9, 5.05], WHITE); P([5.2, 0.5, 4.8], [4.9, 2.26, 4.1], "#4E7FB8"); P([5.32, 0.62, 0.8], [4.9, 2.37, 6.3], "#E9EEF5"); P([5.6, 4.6, 0.4], [4.9, 2.4, 8.6], WOOD)
    for sx in (-1, 1):
        P([2.1, 0.6, 1.4], [4.9 + sx * 1.2, 2.62, 7.6], "#FFFFFF")
    P([5.0, 8.2, 2.2], [-4.9, 4.1, 7.8], WHITE); P([5.3, 0.4, 2.5], [-4.9, 8.4, 7.75], SK)
    for s in (-1, 1):
        P([2.2, 7.2, 0.12], [-4.9 + s * 1.18, 4.1, 6.67], "#FBFAF6"); P([1.6, 6.4, 0.08], [-4.9 + s * 1.18, 4.1, 6.59], "#EFE9DB"); P([0.14, 0.9, 0.18], [-4.9 + s * 0.24, 4.1, 6.52], BRASS)
    _picture(P, [0.2, 7.0, Z1], 2.2, 2.6, "#C98A5A", PI); _picture(P, [X1, 7.0, 0.6], 2.4, 2.0, "#C27A6A", -PI / 2)
    P([7.4, 0.06, 5.4], [0.0, 0.03, -0.2], "#9E3F38", floor=True, noShadow=True); P([6.4, 0.06, 4.4], [0.0, 0.09, -0.2], "#DDBB90", floor=True, noShadow=True)
    A = {"stand": [ox + MX - 0.95, 0.12, MZ + 3.7], "mirror": [ox + MX, 0.55, MZ, MW, MH],
         "lights": {"lamp": [ox + WX + 1.0, 5.6, -3.8], "window": [ox - 6.4, 5.8, -1.6]},
         "light": {"keyDir": [1.0, -0.50, 0.10], "key": 1.9, "keyColor": "#FFD6A0", "ambient": 0.60, "ambientSky": "#F0DEC4", "ambientGround": "#8E735A", "fill": 0.42, "fillColor": "#FFE9D2", "rimDir": [1.0, -0.3, 0.4], "rim": 0.3, "exposure": 0.95, "shadowDarkness": 0.12}}
    return out, A


def front_hall(ox=0.0, door_keys=None):
    out = []; P = _put(out, ox); X0, X1, Z0, Z1, H = -4.6, 4.6, -14.0, 12.0, 11.0; DW, DH = 4.4, 7.7
    _floor(P, X0, X1, Z0 - 0.6, Z1, "x")
    P([X1 - X0 + 2.4, 0.6, Z1 - Z0 + 2.4], [0, H + 0.3, (Z0 + Z1) / 2], CEIL)
    for z in (-8.5, 0.5):
        P([2.2, 0.2, 2.2], [0, H - 0.1, z], "#EFE6D2", shape="cylinder")
    _wall(P, "z", X0, Z0, Z1, H, -1); _wall(P, "z", X1, Z0, Z1, H, 1); _wall(P, "x", Z1, X0 - 0.6, X1 + 0.6, H, 1, WALL2)
    _wall(P, "x", Z0, X0 - 0.6, X1 + 0.6, H, -1, WALL2, holes=[(-DW / 2, DW / 2, 0, DH)])
    for s in (-1, 1):
        P([0.5, DH + 0.4, 0.9], [s * (DW / 2 + 0.20), DH / 2 + 0.10, Z0 - 0.2], WHITE); P([0.14, 0.5, Z1 - Z0 - 0.3], [s * (X1 - 0.07), 0.36, (Z0 + Z1) / 2], SK)
    P([DW + 1.4, 0.55, 0.98], [0, DH + 0.42, Z0 - 0.2], WHITE); P([DW - 0.06, 0.14, 1.1], [0, 0.03, Z0 - 0.35], WOOD, floor=True)
    # the front door, like the living room's: white frame round warm wood, a brass knob; two small panes at the top
    P([0.12, DH - 0.14, 0.12], [-DW / 2 + 0.05, DH / 2 + 0.10, Z0 - 0.42], DARK, id="fdoor", noCollide=True, **({"keys": [{**k, "pos": [round(-DW / 2 + 0.05 + ox, 4), DH / 2 + 0.10, Z0 - 0.42]} for k in door_keys]} if door_keys else {}))
    D = lambda s, p, c=None, **kw: P(s, p, c, parent="fdoor", noCollide=True, **kw)
    w = DW - 0.16; m = 0.06 + w / 2
    D([w, DH - 0.24, 0.26], [m, 0, 0], "#B98E5C")
    for y, h in ((-2.35, 2.2), (0.15, 2.0)):
        for sx in (-1, 1):
            D([1.55, h, 0.33], [m + sx * 0.98, y, 0], "#A97E4E"); D([1.15, h - 0.4, 0.42], [m + sx * 0.98, y, 0], "#C39A68")
    for sx in (-1, 1):
        D([1.55, 1.5, 0.36], [m + sx * 0.98, 2.55, 0], WHITE); D([1.2, 1.15, 0.42], [m + sx * 0.98, 2.55, 0], None, glow="#FFEFC9", noShadow=True)
    D([0.34, 0.34, 0.9], [DW - 0.52, -0.95, 0], BRASS, shape="sphere"); D([0.4, 0.9, 0.52], [DW - 0.52, -0.95, 0], "#C39F58")
    # outside: white, white, white; the shapes of a fence, a path and trees only just there
    P([90, 60, 0.5], [0, 14, Z0 - 46], None, glow="#FFFFFF", noShadow=True); P([90, 0.3, 46], [0, -0.35, Z0 - 23.7], None, glow="#FFFEF8", noShadow=True)
    for i, x in enumerate((-9, -5.4, 4.8, 9.6, 14)):
        z = Z0 - 24 - 3 * (i % 3); P([1.0, 9, 1.0], [x, 4, z], "#C9C4A6", shape="cylinder", flat=True, noShadow=True); P([7 + i % 2, 7, 6], [x, 11, z], "#CBD6B2", shape="sphere", flat=True, noShadow=True)
    for i in range(12):
        x = -11 + 2 * i
        if abs(x) > 1.6:
            P([0.5, 2.6, 0.3], [x, 1.1, Z0 - 15], "#D2CDBA", flat=True, noShadow=True)
    for s in (-1, 1):
        P([9, 0.3, 0.2], [s * 6.9, 1.6, Z0 - 14.8], "#D2CDBA", flat=True, noShadow=True)
    # along the hall: a runner, a shoe rack under the coats, a side table with a lamp, a cabinet with a plant, pictures, an umbrella stand
    P([3.6, 0.06, 19], [0, 0.03, -2.5], "#9E3F38", floor=True, noShadow=True); P([2.8, 0.06, 18.2], [0, 0.09, -2.5], "#DDBB90", floor=True, noShadow=True)
    P([1.5, 0.24, 4.6], [X0 + 0.85, 1.75, -9.6], "#86603E"); P([1.3, 1.5, 0.3], [X0 + 0.8, 0.8, -11.6], WOOD); P([1.3, 1.5, 0.3], [X0 + 0.8, 0.8, -7.6], WOOD)
    for i, c in enumerate(("#3B7DD8", "#C93A3F", "#F1EDE2")):
        for s in (-1, 1):
            P([1.0, 0.45, 0.42], [X0 + 0.9, 0.24, -10.8 + 1.15 * i + 0.25 * s], c); P([0.42, 0.4, 0.32], [X0 + 0.67, 0.62, -10.8 + 1.15 * i + 0.25 * s], c)
    P([0.16, 0.5, 5.0], [X0 + 0.1, 6.6, -9.6], WOOD)
    for i, (c, h) in enumerate((("#4E7FB8", 3.4), ("#C8553D", 2.8), ("#D9A441", 3.5))):
        z = -11.2 + 1.6 * i; P([0.4, 0.14, 0.14], [X0 + 0.35, 6.62, z], BRASS); P([0.6, h, 1.15], [X0 + 0.5, 6.45 - h / 2, z], c); P([0.5, h * 0.75, 0.3], [X0 + 0.5, 6.25 - h * 0.375, z + 0.72], c)
    CX, CZ = X1 - 0.85, -5.0
    P([1.6, 3.4, 4.0], [CX, 1.7, CZ], WHITE); P([1.75, 0.22, 4.3], [CX - 0.02, 3.5, CZ], "#B98E5C")
    for sz in (-1, 1):
        P([0.08, 2.7, 1.75], [CX - 0.82, 1.75, CZ + sz * 0.96], "#EFE9DB"); P([0.14, 0.5, 0.12], [CX - 0.88, 1.9, CZ + sz * 0.2], BRASS)
    P([0.9, 0.9, 0.9], [CX, 4.06, CZ + 1.1], "#C46F52", shape="cylinder"); P([1.5, 1.7, 1.5], [CX, 5.1, CZ + 1.1], "#5E9A58", shape="sphere"); P([0.1, 1.2, 1.0], [CX + 0.1, 4.2, CZ - 0.9], DARK, rotZ=0.12); P([0.06, 0.9, 0.7], [CX + 0.03, 4.2, CZ - 0.9], "#8FA7B8", rotZ=0.12)
    P([1.1, 1.9, 1.1], [X1 - 0.8, 0.95, -11.8], "#4E7FB8", shape="cylinder"); P([0.12, 2.6, 0.12], [X1 - 0.85, 2.3, -11.7], "#2B2B30", rotX=0.14); P([0.12, 2.4, 0.12], [X1 - 0.6, 2.2, -11.95], "#C93A3F", rotX=-0.12)
    for z, y, w, h, c in ((-8.6, 6.8, 1.6, 2.0, "#7E9C78"), (-3.6, 7.6, 1.9, 1.5, "#C98A5A"), (-0.4, 7.0, 1.8, 2.2, "#7FA7C9"), (2.6, 7.2, 1.5, 2.0, "#C27A6A")):
        _picture(P, [X1, y, z], w, h, c, -PI / 2)
    for z, y, w, h, c in ((-4.9, 7.0, 1.7, 2.1, "#B98B6A"), (-1.6, 7.2, 2.2, 1.6, "#8FA7B8"), (2.0, 7.0, 1.6, 2.0, "#A9825E")):
        _picture(P, [X0, y, z], w, h, c, PI / 2)
    P([1.4, 0.24, 3.4], [X0 + 0.75, 3.2, -3.0], "#86603E"); P([1.0, 3.05, 0.3], [X0 + 0.7, 1.55, -4.4], WOOD); P([1.0, 3.05, 0.3], [X0 + 0.7, 1.55, -1.6], WOOD); _lamp(P, X0 + 0.75, 3.32, -2.4); P([0.7, 0.4, 1.0], [X0 + 0.75, 3.52, -3.9], "#D9473B")
    A = {"door": [ox, 3.9, Z0 - 0.6], "z0": Z0, "lights": {"lamp": [ox + X0 + 1.7, 5.4, -2.4], "door": [ox, 4.6, Z0 + 2.0]},
         "light": {"keyDir": [0.10, -0.40, 1.0], "key": 5.0, "keyColor": "#FFF1CE", "ambient": 0.20, "ambientSky": "#B9AEB4", "ambientGround": "#5E4B40", "fill": 0.10, "fillColor": "#DAD2DC", "rimDir": [0.0, -0.3, 1.0], "rim": 0.0, "exposure": 1.0, "shadowDarkness": 0.0}}
    return out, A
