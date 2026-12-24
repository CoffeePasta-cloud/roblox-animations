"""School corridor lined with lockers. `from sets.school_hallway import hallway`

hallway(ox=0, open_t=None) -> (props, A). Corridor along z: walls x -7 / 7, z -34 (bright windows) .. 20, ceiling 11.5. Lockers stand
along both walls (front faces x -5.3 / 5.3). One locker on the right wall is a real, hollow one with a hinged door (prop id "ldoor",
key its rotY; + opens toward -z... see A): A["locker"] = {x (front), z0, z1, y0, y1, zc, back, hinge}."""
import math

PI = math.pi
W, D, Y0, HT = 1.8, 1.7, 0.4, 7.0            # locker width, depth, plinth height, locker height


def hallway(ox=0.0, open_keys=None, lz=4.0):
    out = []

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + ox, 4), round(pos[1], 4), round(pos[2], 4)]}
        if kw.get("parent"):
            p["pos"] = [round(v, 4) for v in pos]
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    X, ZA, ZB, H = 7.0, -34.0, 20.0, 11.5
    CREAM, BAND, TRIM = "#F3E6CB", "#D9A78A", "#B97F62"
    TEAL = ["#6FB3AA", "#67AAA1", "#78BBB1"]; DARK = "#4C857E"; METAL = "#D8D4C8"
    # floor: big checker tiles
    s = 2.8
    nz = int(round((ZB - ZA) / s))
    for i in range(5):
        for k in range(nz):
            P([s, 0.4, s], [-X + s * (i + 0.5), -0.2, ZA + s * (k + 0.5)], "#EAD9BC" if (i + k) % 2 else "#D9B690", floor=True, noShadow=True)
    P([2 * X + 1.2, 0.5, ZB - ZA + 1.2], [0, H + 0.25, (ZA + ZB) / 2], "#F2EADA", flat=True, noShadow=True)
    for k in range(6):
        z = ZA + 5 + k * 8.6
        P([6.0, 0.22, 1.5], [0, H - 0.11, z], "#D9D2C2"); P([5.6, 0.1, 1.1], [0, H - 0.27, z], None, glow="#FFF1D2")
    for sx in (-1, 1):
        P([0.6, H, ZB - ZA], [sx * (X + 0.3), H / 2, (ZA + ZB) / 2], CREAM)
        P([0.12, 0.7, ZB - ZA - 0.1], [sx * (X - 0.06), 8.2, (ZA + ZB) / 2], BAND); P([0.16, 0.16, ZB - ZA - 0.14], [sx * (X - 0.08), 8.66, (ZA + ZB) / 2], TRIM)
    P([2 * X, H, 0.6], [0, H / 2, ZB + 0.3], CREAM)
    # far end: tall windows, blown-out afternoon light
    P([2 * X, 2.6, 0.6], [0, 1.3, ZA - 0.3], CREAM); P([2 * X, 1.0, 0.6], [0, H - 0.5, ZA - 0.3], CREAM)
    for i in range(4):
        P([0.6, H - 3.6, 0.6], [-X + 0.3 + i * (2 * X - 0.6) / 3, 2.6 + (H - 3.6) / 2, ZA - 0.29], CREAM)
    P([2 * X - 1.2, 0.2, 0.3], [0, 6.6, ZA - 0.2], "#F8F2E4")
    P([26, 16, 0.3], [0, 6, ZA - 3.5], None, glow="#F3D9A6", noShadow=True)
    # lockers
    xf = X - D                                                     # front plane (|x|)
    A = {"locker": None}

    def door_detail(sx, z, parent=None, xo=0.0, zo=0.0):
        """vents, number plate and handle on a door whose outer face is at |x| = xf (or local, for the hinged door)"""
        kw = {"parent": parent} if parent else {}
        base = (lambda dx, y, dz: [xo - dx, y, zo + dz]) if parent else (lambda dx, y, dz: [sx * (xf - dx), y, z + dz])
        for v in range(3):
            P([0.06, 0.09, W * 0.5], base(0.05, Y0 + HT - 0.95 - 0.26 * v - (Y0 + HT / 2 if parent else 0), 0), DARK, noShadow=True, noCollide=True, **kw)
        P([0.06, 0.34, 0.5], base(0.05, Y0 + HT - 2.05 - (Y0 + HT / 2 if parent else 0), 0), METAL, noShadow=True, noCollide=True, **kw)
        P([0.16, 0.75, 0.2], base(0.10, 3.7 - (Y0 + HT / 2 if parent else 0), W * 0.31), METAL, noCollide=True, **kw)

    for sx in (-1, 1):
        z = ZA + 3.0; k = 0
        while z + W <= ZB - 1.0:
            zc = z + W / 2
            if (k % 11) == 10:                                       # a gap: poster on the wall, bench-high planter
                P([0.1, 3.2, 1.5], [sx * (X - 0.05), 4.9, zc], ["#F2C46A", "#EE8E86", "#8DB7D9"][(k // 11) % 3], noCollide=True)
                P([1.1, 1.3, 1.1], [sx * (X - 0.8), 0.65, zc], "#C46F52", shape="cylinder"); P([1.5, 1.6, 1.5], [sx * (X - 0.8), 2.0, zc], "#5E9A58", shape="sphere", noCollide=True)
                z += W; k += 1; continue
            if sx > 0 and A["locker"] is None and zc >= lz:           # the hollow one
                A["locker"] = {"x": ox + xf, "zc": zc, "z0": z, "z1": z + W, "y0": Y0, "y1": Y0 + HT, "back": ox + X}
                P([D - 0.02, Y0, W - 0.02], [X - D / 2, Y0 / 2, zc], DARK)
                P([D, 0.12, W], [X - D / 2, Y0 + 0.06, zc], TEAL[0]); P([D, 0.14, W], [X - D / 2, Y0 + HT - 0.07, zc], TEAL[0])
                P([D, HT - 0.26, 0.1], [X - D / 2, Y0 + HT / 2 - 0.01, z + 0.05], TEAL[1]); P([D, HT - 0.26, 0.1], [X - D / 2, Y0 + HT / 2 - 0.01, z + W - 0.05], TEAL[1])
                P([0.1, HT - 0.26, W - 0.2], [X - 0.06, Y0 + HT / 2 - 0.01, zc], "#3F6F69")
                hx, hz = xf - 0.05, z + 0.04                         # hinge on the -z side: opens toward -z
                P([0.05, HT - 0.02, 0.05], [hx, Y0 + HT / 2, hz], DARK, id="ldoor", noCollide=True, **({"keys": open_keys} if open_keys else {}))
                P([0.1, HT - 0.06, W - 0.1], [-0.02, 0, W / 2 - 0.02], TEAL[2], parent="ldoor", noCollide=True)
                P([0.05, HT - 0.4, W - 0.4], [0.055, 0, W / 2 - 0.02], "#D8E9E2", parent="ldoor", noCollide=True)
                door_detail(1, zc, parent="ldoor", xo=-0.06, zo=W / 2 - 0.02)
                z += W; k += 1; continue
            c = TEAL[(k * 2 + (sx > 0)) % 3]
            P([D - 0.1, Y0, W], [sx * (X - D / 2 + 0.05), Y0 / 2, zc], DARK); P([D - 0.1, HT, W - 0.02], [sx * (X - D / 2 + 0.05), Y0 + HT / 2, zc], DARK)
            P([0.1, HT - 0.14, W - 0.16], [sx * (xf + 0.05), Y0 + HT / 2, zc], c); door_detail(sx, zc)
            z += W; k += 1
        P([D + 0.1, 0.16, ZB - ZA - 4.0], [sx * (X - D / 2 - 0.05), Y0 + HT + 0.1, (ZA + ZB) / 2], TRIM)
    # paper garlands between the lamps
    for g in range(3):
        z = ZA + 9.3 + g * 17.2
        for i in range(9):
            u = i / 8; P([0.75, 0.9, 0.05], [-5.6 + 11.2 * u, 10.4 - 1.3 * 4 * u * (1 - u), z], ["#EE8E86", "#F2C46A", "#8DB7D9", "#F7F1E2"][i % 4], noShadow=True, noCollide=True, rotZ=0.5 * (0.5 - u))
    A.update({"front": xf, "lights": [{"pos": [ox, 6.0, -26.0], "color": "#FFDFA8", "intensity": 0.9, "range": 22}, {"pos": [ox - 1.0, 8.5, lz + 2.0], "color": "#FFE7C4", "intensity": 0.55, "range": 16}],
              "light": {"keyDir": [0.18, -0.36, 1.0], "key": 1.15, "keyColor": "#FFD09A", "ambient": 0.52, "ambientSky": "#FFF1D8", "ambientGround": "#C9A98A",
                        "fill": 0.26, "fillColor": "#FFE9D4", "rimDir": [0.1, -0.35, 1.0], "rim": 0.5, "exposure": 0.92}})
    return out, A
