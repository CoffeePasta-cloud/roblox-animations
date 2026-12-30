"""The boys' toilet at school. `from sets.school_toilet import toilet`

toilet(ox=0, oz=0, reflect=True, cache=None) -> (props, A). Room x -9..9, z -9..16, ceiling 11, floor top y 0; the middle (x -5..5, z -7..10) is free for acting.
  back wall  (z -9): the doorway (x -2.1..2.1, 7.8 high) with its blue door swung into the room, posters, hand dryer, fire alarm; the corridor with lockers behind it
  left wall  (x -9): counter with four basins, real mirrors ("mirror" props), soap, light bar, paper towels, bin
  right wall (x  9): four urinals with dividers, three high frosted windows, radiator, the caretaker's mop and bucket
  front wall (z 16): four cubicles (z 11..16), one door ajar with the toilet showing, one out of order
A: "lights" (script lights), "light" (lighting overrides), "door" (x0, x1, h, z), "views" (inspection cameras).
Textures: tools/make_toilet_textures.py. Set "environment": {"groundY": -1.5}."""
import hashlib
import json
import math
import os
import random

PI, T = math.pi, "/assets/props/toilet/"
WALL = {"image": T + "wall_tile.png", "normal": T + "wall_tile_n.png", "size": 4.4, "bump": 0.8, "gloss": 0.28}
FLOOR = {"image": T + "floor_tile.png", "normal": T + "floor_tile_n.png", "size": 7.2, "bump": 0.7, "gloss": 0.35}
CEIL = {"image": T + "ceiling_tile.png", "normal": T + "ceiling_tile_n.png", "size": 5.0, "bump": 0.4, "gloss": 0.0}
TEAL, DTEAL, PAINT, CHROME, STEEL, WHITE, SHADE = "#2F8F8B", "#1F6A69", "#B4CBBE", "#C9D1D4", "#8E989C", "#F7FAFA", "#D5DDDE"


def settle(props):
    """Pull apart faces that would flicker: of two props sharing a plane, the later one gets a hair thinner (or thicker, if it is thin) until none are left."""
    from zfight import dot, frame, zfight_check
    solid = [p for p in props if "decal" not in p]
    for it in range(14):
        bad = zfight_check(solid)
        if not bad:
            break
        done = set()
        for ia, ib, _, where in bad:
            for i in ((ib, ia) if it % 3 < 2 else (ia, ib)):
                ax = frame(solid[i])[1]; k = max(range(3), key=lambda j: abs(dot(ax[j], where[3])))
                if "tile" in solid[i] or (i, k) in done or (ib, k) in done:
                    continue
                s = solid[i]["size"]; d = 0.066 + 0.008 * (i % 4); s[k] = round(s[k] - d if s[k] > 0.3 else s[k] + d, 4); done.add((i, k))
                if solid[i].get("shape") == "cylinder" and k != 1:
                    s[0] = s[2] = s[k]
                break
    return len(zfight_check(solid))


def toilet(ox=0.0, oz=0.0, reflect=True, cache=None):
    out, rnd = [], random.Random(4)

    def P(size, pos, color=None, **kw):
        off = (0, 0) if kw.get("parent") else (ox, oz)
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + off[0], 4), round(pos[1], 4), round(pos[2] + off[1], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    def cyl(d, h, pos, color, axis="y", **kw):
        r = {"x": {"rotZ": PI / 2}, "z": {"rotX": PI / 2}, "y": {}}[axis]
        return P([d, h, d], pos, color, shape="cylinder", **r, **kw)

    def ball(size, pos, color, **kw):
        return P(size, pos, color, shape="sphere", **kw)

    def deco(name, w, h, pos, face, **kw):
        """A picture on a surface; face: which way it looks (+x, -x, +z, -z, up)."""
        r = {"+z": {"rotY": PI}, "-z": {"rotY": 0}, "+x": {"rotY": -PI / 2}, "-x": {"rotY": PI / 2}, "up": {"rotX": PI / 2}}[face]
        return P([w, h, 0], pos, None, decal=T + name, letters=True, noCollide=True, **{**r, **kw})

    H, X, ZB, ZF = 11.0, 9.0, -9.0, 16.0
    # ------------------------------------------------------------ shell
    P([18, 0.4, 25], [0, -0.2, 3.5], "#FFFFFF", tile=FLOOR, noShadow=True, noCollide=True, **({"mirror": {"axis": [0, 1, 0], "level": 0.16, "size": 512, "blur": 14}} if reflect else {}))
    P([18.8, 0.4, 25.8], [0, H + 0.2, 3.5], "#FFFFFF", tile=CEIL, noShadow=True)

    def wall(x0, x1, z0, z1, y0=0.0, y1=H):
        """A wall piece: glazed tiles below, a teal band, paint above, a dark coved skirting."""
        cx, cz, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        if y0 < 6.4:
            P([w, 6.4 - y0, d], [cx, (6.4 + y0) / 2, cz], "#FFFFFF", tile=WALL, noShadow=True)
        a = max(6.4, y0); P([w, y1 - a, d], [cx, (y1 + a) / 2, cz], PAINT, noShadow=True)
    wall(-X, -2.1, ZB - 0.5, ZB); wall(2.1, X, ZB - 0.5, ZB); wall(-2.1, 2.1, ZB - 0.5, ZB, 7.8)
    wall(-X - 0.5, -X, ZB - 0.5, ZF + 0.5); wall(X, X + 0.5, ZB - 0.5, ZF + 0.5); wall(-X, X, ZF, ZF + 0.5)
    for y, h, t, c in ((6.48, 0.36, 0.10, TEAL), (6.74, 0.12, 0.17, DTEAL), (6.22, 0.10, 0.15, DTEAL), (0.28, 0.56, 0.13, "#3D5F63"), (H - 0.16, 0.32, 0.2, "#C4D3C9")):     # band, skirting, cornice
        for s in (-1, 1):
            P([t, h, 24.9], [s * (X - t / 2), y, 3.5], c, noShadow=True, noCollide=True)
        for a, b in ((-X + t, -2.52), (2.52, X - t)):
            if y < 7.5:
                P([b - a, h * 0.99, t], [(a + b) / 2, y, ZB + t / 2], c, noShadow=True, noCollide=True)
        if y > 7.5:
            P([2 * X - 2 * t, h * 0.99, t], [0, y, ZB + t / 2], c, noShadow=True, noCollide=True)
        P([2 * X - 2 * t, h * 0.99, t], [0, y, ZF - t / 2], c, noShadow=True, noCollide=True)
    # ------------------------------------------------------------ ceiling: strip lights, pipes, vent
    for x in (-4.3, 4.3):
        for z in (-4.0, 4.6, 12.4):
            P([1.7, 0.26, 5.6], [x, H - 0.13, z], "#DfE5E4".upper(), noShadow=True); P([1.42, 0.1, 5.3], [x, H - 0.29, z], None, glow="#F4FBFF")
            for k in (-1, 1):
                P([1.5, 0.12, 0.12], [x, H - 0.33, z + 1.35 * k], "#C6CFCF", noShadow=True)
    for y, x, d, c in ((10.35, 7.9, 0.42, "#B9C4C4"), (10.05, 7.45, 0.26, "#B4694A")):
        cyl(d, 24.8, [x, y, 3.5], c, "z", noShadow=True)
        for z in (-7.0, -1.0, 5.0, 11.0):
            cyl(d + 0.14, 0.24, [x, y, z], STEEL, "z", noShadow=True); P([0.09, H - y, 0.09], [x, (H + y) / 2, z + 0.02], STEEL, noShadow=True)
    cyl(0.36, 10.3, [8.62, 5.2, 9.9], "#B9C4C4"); cyl(0.5, 0.2, [8.62, 3.0, 9.9], STEEL); cyl(0.5, 0.2, [8.62, 8.6, 9.9], STEEL)
    P([2.2, 0.12, 2.2], [0, H - 0.06, 0.4], "#C5CCC8", noShadow=True)
    for k in range(6):
        P([1.9, 0.1, 0.14], [0, H - 0.15, -0.35 + 0.3 * k], "#7F8A88", noShadow=True)
    # ------------------------------------------------------------ doorway: frame, door leaf (hinge at x 2.1), corridor
    BLUE, DBLUE = "#2D6FA3", "#235982"
    for s in (-1, 1):
        P([0.42, 7.8, 0.86], [s * 2.31, 3.9, ZB - 0.2], "#E9E4D4")
    P([5.04, 0.42, 0.86], [0, 8.01, ZB - 0.2], "#E9E4D4"); P([4.2, 0.07, 0.6], [0, 0.02, ZB - 0.25], CHROME, noCollide=True)
    P([0.16, 7.62, 0.16], [2.0, 3.86, ZB + 0.3], STEEL, id="wc_hinge", rotY=2.12, noShadow=True)                                       # the leaf hangs on this pin, open into the room; local -x = along the leaf
    k = {"parent": "wc_hinge"}
    P([4.0, 7.56, 0.24], [-2.05, 0, 0], BLUE, **k)
    for z in (-0.14, 0.14):
        P([3.9, 1.1, 0.05], [-2.05, -3.2, z], CHROME, **k); P([0.62, 1.7, 0.05], [-3.55, 0.3, z], CHROME, **k)
        P([0.12, 0.95, 0.14], [-3.55, 0.35, z * 1.9], STEEL, **k); P([2.2, 1.15, 0.05], [-1.75, -1.6, z * 0.98], DBLUE, **k)
        for v in range(4):
            P([2.0, 0.11, 0.07], [-1.75, -1.95 + 0.25 * v, z * 1.12], "#4B8DBF", **k)
    P([1.5, 1.5, 0.05], [-2.0, 1.95, -0.15], "#1C5D86", **k); P([1.5, 1.5, 0], [-2.0, 1.95, -0.26], None, decal=T + "sign_boys.png", letters=True, **k)
    P([1.5, 1.5, 0], [-2.0, 1.95, 0.26], None, decal=T + "sign_boys.png", letters=True, rotY=PI, **k)
    P([1.1, 0.34, 0.34], [-0.75, 3.5, 0.3], STEEL, **k)
    HZ0, HZ1 = -18.0, ZB - 0.5
    for i in range(10):
        for j in range(3):
            P([2.6, 0.4, 2.9], [-11.7 + 2.6 * i, -0.22, HZ1 - 1.45 - 2.9 * j], "#BFAE8E" if (i + j) % 2 else "#A98C66", noShadow=True, noCollide=True)
    P([26, 0.4, 8.6], [0, H - 0.4, -13.8], "#BDB49E", flat=True, noShadow=True); P([26, H, 0.5], [0, H / 2, HZ0 - 0.25], "#C9B68F", noShadow=True)
    for s in (-1, 1):
        P([0.5, H, 8.6], [s * 13.0, H / 2, -13.8], "#C9B68F", noShadow=True)
    for x in (-6, 0, 6):
        P([4.6, 0.16, 1.2], [x, H - 0.68, -13.4], None, glow="#FFF3D8", noShadow=True)
    for i in range(12):
        x = -10.45 + 1.9 * i; c = ("#D77A4A", "#CF7142", "#DE8453")[i % 3]
        if 3 <= i <= 4:
            continue
        P([1.84, 7.2, 1.3], [x, 3.95, HZ0 + 0.65], c); P([1.9, 0.36, 1.36], [x, 0.18, HZ0 + 0.66], "#6D4A3A"); P([1.6, 6.8, 0.07], [x, 3.95, HZ0 + 1.33], "#E8935F" if i % 2 else "#E28A55", noShadow=True)
        for v in range(3):
            P([0.9, 0.09, 0.05], [x, 6.75 - 0.26 * v, HZ0 + 1.39], "#7C452B", noShadow=True)
        P([0.17, 0.7, 0.15], [x + 0.55, 3.9, HZ0 + 1.42], CHROME)
    P([3.5, 2.7, 0.14], [-3.8, 5.3, HZ0 + 0.08], "#A9713F"); P([3.2, 2.4, 0.08], [-3.8, 5.3, HZ0 + 0.15], "#D7B07A")                       # notice board
    for x, y, w, h, c in ((-4.8, 5.6, 0.8, 1.05, "#FFF7DC"), (-3.8, 5.75, 0.75, 0.7, "#BFE0F0"), (-2.85, 5.55, 0.7, 1.0, "#FBD0C4"), (-3.75, 4.8, 1.0, 0.7, "#D9F0C9")):
        P([w, h, 0.04], [x, y, HZ0 + 0.22], c, noShadow=True)
    # ------------------------------------------------------------ back wall: things on it
    deco("poster_bully.png", 2.1, 2.8, [-4.55, 4.55, ZB + 0.06], "+z", rotZ=0.035)
    P([1.5, 1.35, 0.85], [-7.1, 4.75, ZB + 0.44], WHITE); P([1.3, 0.2, 0.7], [-7.1, 4.0, ZB + 0.42], STEEL); P([0.5, 0.3, 0.06], [-7.1, 4.8, ZB + 0.9], CHROME)     # hand dryer
    ball([0.26, 0.26, 0.12], [-6.68, 5.12, ZB + 0.89], "#4AC26B"); cyl(0.12, 5.2, [-7.1, 8.0, ZB + 0.1], CHROME)
    P([0.95, 0.95, 0.22], [4.3, 5.6, ZB + 0.12], "#D22F27"); cyl(0.55, 0.1, [4.3, 5.6, ZB + 0.27], "#F3F3F3", "z"); P([0.13, 0.32, 0.1], [4.3, 5.6, ZB + 0.33], "#1E1E1E")     # alarm
    cyl(0.72, 1.75, [5.7, 1.75, ZB + 0.55], "#CE2B25"); cyl(0.3, 0.3, [5.7, 2.75, ZB + 0.55], "#22262A"); P([0.62, 0.12, 0.16], [5.85, 2.96, ZB + 0.55], "#22262A"); P([0.55, 0.62, 0.05], [5.7, 1.8, ZB + 0.93], "#F4F1E4"); P([0.95, 0.12, 0.3], [5.7, 1.3, ZB + 0.16], STEEL)     # extinguisher
    deco("poster_wash.png", 1.9, 2.53, [7.3, 4.7, ZB + 0.06], "+z", rotZ=-0.03)
    # ------------------------------------------------------------ left wall: counter, basins, mirrors
    z0, z1 = -6.2, 6.6; cz = (z0 + z1) / 2
    P([2.3, 0.3, z1 - z0], [-X + 1.15, 3.05, cz], "#5C7F86"); P([0.16, 0.7, z1 - z0], [-6.78, 2.7, cz], "#4B6C73"); P([0.2, 0.62, z1 - z0], [-X + 0.2, 3.5, cz], "#5C7F86")
    for z in (z0 + 0.15, cz, z1 - 0.15):
        P([1.9, 2.9, 0.26], [-X + 1.0, 1.45, z], "#DDE6E4")
    for i in range(4):
        z = z0 + 1.65 + 3.17 * i; x = -7.82
        for dx, dz, w, d in ((0, -0.86, 1.62, 0.22), (0, 0.86, 1.62, 0.22), (-0.72, 0, 0.18, 1.54), (0.72, 0, 0.18, 1.54)):              # rim
            P([w, 0.34, d], [x + dx, 3.33, z + dz], WHITE)
        P([1.3, 0.08, 1.52], [x, 3.23, z], "#CBD6D8"); cyl(0.24, 0.05, [x, 3.3, z], STEEL); ball([1.5, 1.3, 1.7], [x, 2.75, z], SHADE)
        cyl(0.3, 0.12, [-8.72, 3.42, z], CHROME); cyl(0.17, 0.75, [-8.72, 3.8, z], CHROME); cyl(0.16, 0.86, [-8.35, 4.14, z], CHROME, "x"); cyl(0.17, 0.26, [-7.98, 4.04, z], CHROME)
        for s in (-1, 1):
            cyl(0.2, 0.24, [-8.72, 3.52, z + 0.42 * s], CHROME); P([0.34, 0.09, 0.12], [-8.64, 3.68, z + 0.42 * s], "#D2453B" if s < 0 else "#3B7FD2")
        cyl(0.2, 1.1, [x, 1.95, z], STEEL); cyl(0.2, 0.9, [x - 0.4, 1.42, z], STEEL, "x"); cyl(0.26, 0.3, [x, 1.42, z], STEEL)
        P([0.14, 3.85, 2.66], [-X + 0.09, 6.18, z], CHROME); P([0.1, 3.6, 2.4], [-X + 0.15, 6.18, z], "#B9CDD2", mirror={"axis": [1, 0, 0], "level": 0.8, "size": 768}, noShadow=True, noCollide=True)
        deco("mirror_smudge.png", 2.36, 3.56, [-X + 0.22, 6.18, z], "+x")
        if i < 3:
            zz = z + 1.585; P([0.42, 0.85, 0.42], [-X + 0.3, 4.75, zz], WHITE); P([0.3, 0.4, 0.3], [-X + 0.36, 4.6, zz], "#E58FB2"); cyl(0.09, 0.2, [-X + 0.42, 4.25, zz], STEEL)       # soap
    P([0.42, 0.3, z1 - z0 - 0.4], [-X + 0.22, 8.42, cz], CHROME); P([0.3, 0.14, z1 - z0 - 0.7], [-X + 0.3, 8.22, cz], None, glow="#F2FAFF")
    P([0.8, 1.7, 1.5], [-X + 0.4, 5.1, 8.3], WHITE); P([0.5, 0.1, 1.1], [-X + 0.5, 4.22, 8.3], "#30383B"); P([0.06, 0.75, 0.95], [-X + 0.62, 3.85, 8.3], "#EFE9DA")        # paper towels
    cyl(1.7, 2.7, [-7.7, 1.35, 8.4], "#5D6A6E"); cyl(1.8, 0.16, [-7.7, 2.76, 8.4], "#7C898C"); cyl(1.45, 0.1, [-7.7, 2.86, 8.4], "#2A3134")
    for k in range(7):                                           # paper balls: on the bin and round it
        a = 2.4 * k; r = 0.35 if k < 3 else 1.35 + 0.22 * (k % 3); d = 0.42 + 0.07 * (k % 2)
        ball([d, d * 0.85, d], [-7.7 + r * math.cos(a) * (1 if k < 3 else 0.85) + (0.35 if k >= 3 else 0), 3.05 if k < 3 else d * 0.4, 8.4 + r * math.sin(a)], ("#F4F0E6", "#E8E3D6")[k % 2], noCollide=True)
    # ------------------------------------------------------------ right wall: urinals, windows, radiator, caretaker's corner
    for i in range(4):
        z = -6.6 + 2.75 * i
        P([0.35, 3.5, 1.7], [X - 0.17, 3.15, z], WHITE); P([0.5, 0.4, 1.5], [X - 0.55, 4.7, z], WHITE)
        for s in (-1, 1):
            P([0.95, 2.6, 0.2], [X - 0.75, 2.95, z + 0.72 * s], WHITE)
        cyl(1.6, 0.75, [X - 1.05, 1.55, z], WHITE); cyl(1.25, 0.1, [X - 1.05, 1.95, z], "#BFCACC"); ball([1.6, 1.0, 1.6], [X - 1.05, 1.2, z], SHADE); ball([0.26, 0.16, 0.26], [X - 1.0, 2.03, z], "#3E86D8")
        cyl(0.17, 1.35, [X - 0.35, 5.5, z], CHROME); cyl(0.42, 0.42, [X - 0.35, 5.35, z], CHROME); P([0.5, 0.12, 0.16], [X - 0.72, 5.42, z], CHROME); cyl(0.17, 1.1, [X - 0.5, 0.6, z], STEEL)
    for i in range(5):
        z = -7.97 + 2.75 * i
        P([1.9, 3.7, 0.13], [X - 0.95, 3.45, z], "#3C9A95"); P([1.96, 0.12, 0.2], [X - 0.98, 5.34, z], CHROME); P([0.14, 1.65, 0.14], [X - 1.85, 0.82, z], CHROME)
    for i in range(3):                                           # high frosted windows, daylight behind
        z = -5.6 + 5.4 * i
        P([0.12, 2.6, 4.3], [X - 0.02, 8.75, z], None, glow="#E3F3FF", noShadow=True)
        for dy, dz, h, w in ((1.38, 0, 0.26, 4.7), (-1.38, 0, 0.26, 4.7), (0, -2.24, 2.6, 0.24), (0, 2.24, 2.6, 0.24), (0, 0, 2.5, 0.16), (0.35, 0, 0.12, 4.3)):
            P([0.26, h, w], [X - 0.1 - (0.02 if w < 1 else 0), 8.75 + dy, z + dz], WHITE, noShadow=True)
        P([0.5, 0.14, 4.9], [X - 0.24, 7.2, z], WHITE, noShadow=True)
    for k in range(9):                                           # radiator
        P([0.5, 2.3, 0.24], [X - 0.42, 1.7, 4.7 + 0.34 * k], "#E9ECE8")
    cyl(0.14, 2.9, [X - 0.42, 0.42, 6.05], STEEL, "z")
    P([1.35, 1.25, 1.8], [7.1, 0.85, 9.2], "#F2C21B"); P([1.15, 0.1, 1.55], [7.1, 1.46, 9.2], "#6E8E95"); P([1.0, 0.75, 0.6], [7.1, 1.85, 9.75], "#D9AC12")                    # mop bucket
    for dx in (-0.5, 0.5):
        for dz in (-0.7, 0.7):
            cyl(0.24, 0.16, [7.1 + dx, 0.12, 9.2 + dz], "#2B2F31", "x")
    P([0.16, 6.6, 0.16], [7.55, 4.3, 9.05], "#B98350", rotZ=-0.13, shape="cylinder")
    for k in range(9):
        P([0.17, 1.05, 0.17], [6.98 + 0.17 * math.cos(k * 0.7), 1.5, 9.0 + 0.24 * math.sin(k * 0.7)], ("#E9E4D6", "#D8D1BF")[k % 2], rotZ=0.12 * math.cos(k), shape="cylinder", noShadow=True)
    for s in (-1, 1):                                            # wet floor sign, an A of two boards
        P([1.45, 2.5, 0.1], [5.6, 1.2, -4.9 + 0.42 * s], "#F5C518", rotX=-0.33 * s); deco("sign_wet.png", 1.4, 2.24, [5.6, 1.23, -4.9 + 0.5 * s], "+z" if s > 0 else "-z", **({"rotX": 0.33} if s > 0 else {"rotX": 0.33}))
    # ------------------------------------------------------------ cubicles
    n, w = 4, 4.5; zc = 11.0; LAM, DOOR = "#D9E4DF", ["#2F8F8B", "#2F8F8B", "#2F8F8B", "#2F8F8B"]
    for i in range(n + 1):
        x = -X + w * i; x = max(-X + 0.12, min(X - 0.12, x))
        P([0.2, 6.6, 5.0], [x, 4.2, zc + 2.5], LAM); P([0.36, 7.3, 0.3], [x, 3.65, zc], "#C2D1CB"); cyl(0.2, 0.9, [x, 0.45, zc + 4.2], CHROME)
    P([2 * X - 0.1, 0.34, 0.36], [0, 7.45, zc], CHROME)
    for i in range(n):
        x = -X + w * (i + 0.5); hx = x - 1.86; a = -1.05 if i == 2 else -0.12 if i == 3 else 0.0; hid = f"wc_stall{i}"
        P([0.14, 6.0, 0.14], [hx, 4.0, zc], CHROME, id=hid, rotY=a, noShadow=True); k = {"parent": hid}
        for s in (-1, 1):
            P([0.36, 6.0, 0.2], [x + 1.98 * s, 4.0, zc + 0.01], "#C2D1CB", noShadow=True)
        P([3.62, 5.9, 0.16], [1.86, 0, 0], DOOR[i], **k); P([0.16, 0.75, 0.12], [3.4, 0.1, -0.15], CHROME, **k); P([0.42, 0.42, 0.06], [3.35, 0.75, -0.1], "#D3473D" if i in (0, 1) else "#58B368", **k)
        for y in (-2.2, 2.2):
            P([0.3, 0.5, 0.3], [0.05, y, 0], STEEL, **k)
        if i in (0, 3):
            P([2.6, 2.2, 0], [1.75, 0.3, -0.21], None, decal=T + f"graffiti{0 if i == 0 else 1}.png", letters=True, **k)
        if i == 1:
            P([1.9, 1.41, 0], [1.8, 1.0, -0.21], None, decal=T + "sign_order.png", letters=True, rotZ=0.06, **k)
        tz = zc + 3.2                                            # the toilet
        cyl(1.0, 1.2, [x, 0.6, tz + 0.1], WHITE); P([1.45, 0.65, 1.7], [x, 1.5, tz + 0.05], WHITE); cyl(1.5, 0.66, [x, 1.5, tz - 0.65], WHITE); cyl(1.62, 0.13, [x, 1.92, tz - 0.62], "#30383B" if i == 1 else "#E3E9E8"); cyl(1.0, 0.15, [x, 1.93, tz - 0.62], "#8FB4C0")
        P([1.5, 0.13, 1.1], [x, 1.93, tz + 0.05], "#E3E9E8"); P([1.55, 1.7, 0.16], [x, 2.75, tz + 0.62], "#E3E9E8", rotX=0.12); P([1.9, 1.7, 0.75], [x, 3.0, tz + 1.35], WHITE); P([2.0, 0.16, 0.85], [x, 3.92, tz + 1.35], WHITE); P([0.4, 0.12, 0.16], [x - 0.6, 3.5, tz + 0.9], CHROME)
        cyl(0.62, 0.5, [x + 1.75, 2.9, tz - 0.6], "#F4F0E6", "x"); P([0.12, 0.7, 0.45], [x + 1.75, 2.45, tz - 0.86], "#F4F0E6")
    # ------------------------------------------------------------ dirt, drain, puddles
    cyl(1.05, 0.05, [3.9, 0.02, 4.4], STEEL, noShadow=True, noCollide=True); cyl(0.9, 0.05, [3.9, 0.035, 4.4], "#3B4447", noShadow=True, noCollide=True)
    for k in range(5):
        P([0.07, 0.05, 0.84 - 0.14 * abs(k - 2)], [3.58 + 0.16 * k, 0.05, 4.4], CHROME, noShadow=True, noCollide=True)
    for x, z, s in ((-6.0, 4.0, 3.6), (5.2, -2.4, 3.2), (-3.9, -6.2, 2.4), (2.9, 7.6, 2.6)):
        deco("puddle.png", s, s * 0.8, [x, 0.03, z], "up", rotY=x)
    for x, z, s in ((-1.8, 5.5, 5.0), (5.8, 0.8, 5.5), (-6.0, -4.5, 4.5), (1.2, -6.2, 4.6), (-4.6, 8.8, 4.0), (0.2, 0.6, 4.2)):
        deco("grime_blot.png", s, s, [x, 0.02 + 0.002 * abs(x), z], "up", rotY=z)
    for z, y in ((-7.4, 8.6), (3.0, 9.4), (9.4, 8.9)):
        deco("grime_streaks.png", 2.4, 3.2, [-X + 0.03, y, z], "+x")
    for z, w_ in ((-2.9, 1.9), (2.5, 1.9), (7.6, 2.6)):
        deco("grime_streaks.png", w_, 2.6, [X - 0.03, 8.9, z], "-x")
    for x, y in ((-7.3, 9.4), (5.6, 9.2), (0.0, 9.6)):
        deco("grime_streaks.png", 2.8, 2.6, [x, y, ZB + 0.03], "+z")
    for x, z, d, c in ((-3.4, 6.4, 0.4, "#F4F0E6"), (4.7, 2.0, 0.44, "#E8E3D6"), (-4.9, -7.6, 0.4, "#F4F0E6")):
        ball([d, d * 0.8, d], [x, d * 0.36, z], c, noCollide=True)
    A = {
        "door": {"x0": -2.1, "x1": 2.1, "h": 7.8, "z": ZB},
        "lights": [{"pos": [ox, 9.6, oz + 1.5], "color": "#EAF6FF", "intensity": 0.55, "range": 26}, {"pos": [ox + 7.4, 8.4, oz - 0.5], "color": "#CFE8FF", "intensity": 0.5, "range": 17},
                   {"pos": [ox - 7.2, 7.8, oz + 0.2], "color": "#F2FAFF", "intensity": 0.35, "range": 13}, {"pos": [ox, 7.5, oz - 13.5], "color": "#FFE3B3", "intensity": 0.3, "range": 13}],
        "light": {"ambient": 0.52, "ambientSky": "#E2EEF2", "ambientGround": "#D6DEDA", "key": 0.95, "keyColor": "#F1F7FF", "keyDir": [-0.42, -1, -0.22], "fill": 0.28, "rim": 0.35, "shadowDarkness": 0.32,
                  "grade": {"globalSaturation": -4, "shadowsHue": 195, "shadowsDensity": 16, "highlightsHue": 50, "highlightsDensity": 5}, "vignette": 1.7, "bloom": {"threshold": 0.88, "weight": 0.22}, "glow": 0.35, "exposure": 1.0, "contrast": 1.2},
        "views": {"back": ([0, 4.5, 9.5], [0, 4, -9]), "left": ([6.5, 5, 2], [-9, 4, 0]), "right": ([-6.3, 5, 0], [9, 4.4, 0]), "front": ([0, 5, -7], [0, 4, 16]), "floor": ([4, 7.5, 7], [-1, 0, 0]), "door_in": ([0, 4.6, -16], [0, 3.5, 4]),
                  "stall": ([1.4, 5, 7.2], [3.0, 2.6, 14]), "sinks": ([-3.4, 5.5, 4.5], [-8.6, 4.4, 0]), "ceiling": ([-5, 1.4, 8], [3, 9.5, -4]), "corner": ([-6, 6, -6], [8, 3, 10])},
    }
    for v in A["views"].values():
        for q in v:
            q[0] += ox; q[2] += oz
    key = hashlib.md5(json.dumps(out).encode()).hexdigest()                # settling takes 10 s: "cache" (a .json path) keeps the settled sizes for the same set
    C = json.load(open(cache)) if cache and os.path.exists(cache) else {}
    if C.get("key") == key:
        for p, z in zip(out, C["sizes"]):
            p["size"] = z
        A["zfight"] = C["left"]
    else:
        A["zfight"] = settle(out)
        if cache:
            json.dump({"key": key, "sizes": [p["size"] for p in out], "left": A["zfight"]}, open(cache, "w"))
    return out, A
