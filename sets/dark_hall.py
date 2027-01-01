"""A long dark corridor at night (PBR textures, moonlight through tall windows). `from sets.dark_hall import dark_hall`

dark_hall(z0=-24, z1=60, lit_to=24) -> (props, shafts, A). Runs along z, 11 wide (x -5.5 .. 5.5), 13 high, floor top at y 0. Bays of 12 studs between
pilasters: a window in every bay on the +x wall up to z = lit_to (past that only darkness), a wooden door in every bay on the -x wall.
Use with "pbr": true, "lighting": "darkhall" (its key light is the moon behind the +x wall), "environment": {"groundY": -1.5}."""
X, H, BAY = 5.5, 13.0, 12.0
WIN = (4.1, 7.9, 4.6, 10.7)        # window: z from, z to (inside its bay), sill, head


def dark_hall(z0=-24.0, z1=60.0, lit_to=24.0):
    out, shafts = [], []

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color: p["color"] = color
        p.update(kw); out.append(p); return p

    def wall(x0, x1, y0, y1, a, b, tex="plaster", tile=8, **kw): return P([x1 - x0, y1 - y0, b - a], [(x0 + x1) / 2, (y0 + y1) / 2, (a + b) / 2], "#FFFFFF", tex=tex, tile=tile, **kw)
    L, zc = z1 - z0, (z0 + z1) / 2
    P([2 * X + 1.5, 0.5, L - 0.2], [0, -0.25, zc], "#FFFFFF", tex="floor", tile=4.4, floor=True, noShadow=True)
    P([2 * X + 3.0, 0.5, L + 2], [0, H + 0.25, zc], "#FFFFFF", tex="plaster", tile=9)
    for a, b in ((z0 - 0.8, z0), (z1, z1 + 0.8)): P([2 * X, H, b - a], [0, H / 2, (a + b) / 2], "#FFFFFF", tex="plaster", tile=8, noShadow=True)
    WT, WOOD, TRIM = 3.5, "wood", dict(color="#3A2519", rough=0.45, noShadow=True)
    # -x wall: plaster, panelling, doors
    wall(-X - 0.8, -X, 0, H, z0, z1, noShadow=True)
    n = int(round(L / BAY))
    for i in range(n):
        a = z0 + i * BAY; b = a + BAY; c = a + 6
        for sx in (-1, 1):                                  # pilasters and the beam between them
            P([0.7, H - 0.9, 1.3], [sx * (X - 0.35), (H - 0.9) / 2, a], "#FFFFFF", tex="plaster", tile=6, noShadow=True)
            P([0.9, 0.64, 1.52], [sx * (X - 0.45), 0.32, a], "#241811", rough=0.5, noShadow=True); P([0.95, 0.35, 1.7], [sx * (X - 0.475), H - 1.0, a], "#4A4F49", rough=0.8, noShadow=True)
        P([2 * X - 0.02, 0.92, 1.1], [0, H - 0.47, a], "#FFFFFF", tex="plaster", tile=6, noShadow=True)
        lit = b <= lit_to + 1e-6
        # panelling: -x side leaves room for the door, +x side runs through
        for q0, q1 in ((a + 0.65, c - 2.45), (c + 2.45, b - 0.65)): _panel(P, -1, q0, q1, WT, TRIM)
        _panel(P, 1, a + 0.65, b - 0.65, WT, TRIM)
        _door(P, -1, c, i)
        if lit:
            w0, w1, s, h = a + WIN[0], a + WIN[1], WIN[2], WIN[3]; kw = dict(shadowWall=True)
            wall(X, X + 0.8, 0, s, a, b, **kw); wall(X, X + 0.8, h, H, a, b, **kw); wall(X, X + 0.8, s, h, a, w0, **kw); wall(X, X + 0.8, s, h, w1, b, **kw)
            P([1.35, 0.22, w1 - w0 + 0.7], [X + 0.05, s - 0.08, (w0 + w1) / 2], "#3A2519", rough=0.45)
            for z in (w0 - 0.14, w1 + 0.14): P([0.26, h - s + 0.5, 0.34], [X - 0.05, (s + h) / 2 + 0.05, z], "#3A2519", rough=0.45, noShadow=True)
            P([0.34, 0.4, w1 - w0 + 0.9], [X - 0.06, h + 0.16, (w0 + w1) / 2], "#3A2519", rough=0.45, noShadow=True)
            P([0.16, h - s, 0.16], [X + 0.45, (s + h) / 2, (w0 + w1) / 2], "#2A1B12", rough=0.5)
            for y in (s + 2.05, s + 4.1): P([0.08, 0.13, w1 - w0], [X + 0.45, y, (w0 + w1) / 2], "#2A1B12", rough=0.5)
            P([0.1, 9, 8], [X + 3.4, 7.5, (w0 + w1) / 2], "#233659", flat=True, noShadow=True)
            shafts.append({"o": [X + 0.3, s, w0], "a": [0, 0, w1 - w0], "b": [0, h - s, 0], "len": 17, "k": 0.028})
        else:
            wall(X, X + 0.8, 0, H, a, b); _door(P, 1, c, i + 3)
        # dead pendant lamp, one of them hanging crooked
        t = 0.22 if i == 2 else 0.0
        P([0.07, 1.5, 0.07], [0, H - 0.75, c], "#15161A", noShadow=True, noCollide=True); P([1.7, 0.5, 1.7], [0.16 if t else 0, H - 1.7, c], "#20262B", shape="cylinder", rotZ=t, rough=0.35, metal=0.6, noShadow=True, noCollide=True)
    # parts fixed to a wall, the floor or the ceiling run a little way into it, each by its own amount, so no two hidden faces share a plane
    for i, p in enumerate(out):
        if p.get("shape") or (p["size"][0] > 2 * X and p["size"][2] > 20): continue
        e = 0.06 + 0.035 * (i % 9); (sx, sy, sz), (px, py, pz) = p["size"], p["pos"]
        for s in (-1, 1):
            if sx < 2 and abs(s * px + sx / 2 - X) < 0.02: p["size"][0] = round(sx + e, 4); p["pos"][0] = round(px + s * e / 2, 4)
        if sz > 0.9 and sx > 10 and sz < 1.05: continue
        if abs(py - sy / 2) < 0.015: p["size"][1] = round(sy + e, 4); p["pos"][1] = round(py - e / 2, 4); sy, py = p["size"][1], p["pos"][1]
        if abs(py + sy / 2 - H) < 0.015: p["size"][1] = round(sy + e, 4); p["pos"][1] = round(py + e / 2, 4)
        p.pop("shadowWall", None)
    return out, shafts, {"x": X, "h": H, "min": [-X, 0, z0], "max": [X, H, z1]}


def _panel(P, sx, a, b, top, TRIM):
    if b - a < 0.3: return
    P([0.16, top - 0.5, b - a + 0.08], [sx * (X - 0.08), (top + 0.5) / 2, (a + b) / 2], "#FFFFFF", tex="wood", tile=4, noShadow=True)
    P([0.3, 0.5, b - a], [sx * (X - 0.15), 0.25, (a + b) / 2], **TRIM); P([0.36, 0.22, b - a], [sx * (X - 0.18), top + 0.08, (a + b) / 2], **TRIM)


def _door(P, sx, z, i):
    w, h, D = 3.9, 8.0, "#FFFFFF"
    P([0.3, h, w], [sx * (X - 0.1), h / 2, z], D, tex="wood", tile=3.9, noShadow=True, noCollide=True)
    for s in (-1, 1): P([0.46, h + 0.45, 0.42], [sx * (X - 0.23), (h + 0.45) / 2, z + s * (w / 2 + 0.21)], "#2E1D13", rough=0.45, noShadow=True, noCollide=True)
    P([0.5, 0.5, w + 1.1], [sx * (X - 0.25), h + 0.3, z], "#2E1D13", rough=0.45, noShadow=True, noCollide=True)
    for y, hh in ((2.1, 2.5), (5.6, 3.3)):
        for s in (-1, 1): P([0.1, hh, 1.25], [sx * (X - 0.27), y, z + s * 0.85], "#4A2F1F", rough=0.4, noShadow=True, noCollide=True)
    P([0.3, 0.3, 0.3], [sx * (X - 0.42), 3.7, z + (1.55 if i % 2 else -1.55)], "#B08A4A", shape="sphere", metal=1, rough=0.25, noShadow=True, noCollide=True)
    P([0.1, 0.5, 1.0], [sx * (X - 0.30), 7.58, z], "#8C8468", rough=0.5, noShadow=True, noCollide=True)
