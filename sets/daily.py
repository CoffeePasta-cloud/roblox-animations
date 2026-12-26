"""Sets for the daily-life short: a dim bathroom, an autumn street that runs along z, a small home gym, and dressing for the borrowed rooms (bedroom, dining room,
classroom): dress() gives their boxes textures, extras() hangs pictures, plants and lights in them. Each returns a list of props in local coordinates (floor top at
y 0); a character stands at the origin facing +z and the camera is in front of him, so the front wall is left out."""
import math
import random

PI = math.pi
D = "/assets/props/daily/"
FACE = {"+z": (PI, 0, 0, 1), "-z": (0, 0, 0, -1), "-x": (PI / 2, 0, -1, 0), "+x": (-PI / 2, 0, 1, 0)}      # rotY of a picture, and where its front looks


class Set(list):
    def P(self, size, pos, color=None, tx=None, **kw):
        """tx: (texture, studs a repeat) or (texture, studs, "grain")."""
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color:
            p["color"] = color
        if tx:
            p.update({"texture": tx[0], "tile": tx[1]}); p.update({"grain": True} if len(tx) > 2 else {})
        p.update(kw); self.append(p); return p

    def box(self, x0, x1, y0, y1, z0, z1, color=None, tx=None, **kw):
        return self.P([x1 - x0, y1 - y0, z1 - z0], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], color, tx, **kw)

    def model(self, name, pos, **kw):
        p = {"model": D + name + ".glb", "pos": [round(v, 4) for v in pos], **kw}; self.append(p); return p

    def pic(self, name, w, h, pos, face="+z", frame=None):
        """A picture hung at pos (the wall behind it), in a thin frame."""
        ry, _, nx, nz = FACE[face]; x, y, z = pos
        if frame:
            b = .12; self.P([w + 2 * b, h + 2 * b, .1] if nz else [.1, h + 2 * b, w + 2 * b], [x + nx * .05, y, z + nz * .05], frame, ("wood", 2, "g"))
        self.append({"size": [w, h, 1], "pos": [round(x + nx * .14, 4), y, round(z + nz * .14, 4)], "decal": D + name + ".png", "rotY": ry})


def place(props, ox=0.0, oy=0.0, oz=0.0, yaw=0.0, show=None, idp=""):
    """Move and turn a whole set, give it a time window and its own ids."""
    out, c, s = [], math.cos(yaw), math.sin(yaw)
    for p in props:
        p = dict(p)
        for k in ("id", "parent"):
            if k in p:
                p[k] = idp + p[k]
        if show and "show" not in p:
            p["show"] = list(show)
        if "parent" not in p and "bake" not in p and "cloth" not in p:
            f = lambda q: [round(ox + c * q[0] + s * q[2], 4), round(oy + q[1], 4), round(oz - s * q[0] + c * q[2], 4)]
            p["pos"] = f(p["pos"])
            if yaw:
                p["rotY"] = round(p.get("rotY", 0) + yaw, 5)
            if "keys" in p:
                p["keys"] = [{**k, **({"pos": f(k["pos"])} if "pos" in k else {}), **({"rotY": round(k["rotY"] + yaw, 5)} if "rotY" in k else {})} for k in p["keys"]]
        out.append(p)
    return out


def dress(props, rules):
    """rules: [(test(p, name, colour), (texture, tile[, "grain"]) or None to leave it out, {changes})]: the first that fits is used."""
    out = []
    for p in props:
        p = dict(p)
        for r in rules:
            if "model" not in p and "decal" not in p and "glow" not in p and "alpha" not in p and "image" not in p and r[0](p, p.get("name", ""), p.get("color", "")):
                if r[1] is None:
                    p = None
                else:
                    p.update({"texture": r[1][0], "tile": r[1][1], **({"grain": True} if len(r[1]) > 2 else {}), **(r[2] if len(r) > 2 else {})})
                break
        if p:
            out.append(p)
    return out


def bathroom():
    S = Set(); P, box = S.P, S.box
    X, Z, H = 6.0, -5.0, 9.0
    LOW, UP, WOOD = "#5E9C84", "#DCEBDC", "#A9784A"
    box(-X, X, -.4, 0, Z, 5, "#C7D6CB", ("tile", 5.6), floor=True, noShadow=True, gloss=.25)
    box(-X - .5, X + .5, H, H + .5, Z - .5, 5, "#C9D8CB", ("plaster", 5))
    box(-X, X, H - .3, H, Z, Z + .3, "#EEF5EC"); box(-X, X, 0, .4, Z, Z + .14, "#EEF5EC")                    # coving and skirting
    # glazed tiles: big green ones below, white bricks above, a wooden-toned border between
    G = dict(gloss=.35)
    box(-X, X, 0, 3.6, Z - .5, Z, LOW, ("tile", 4.8), **G); box(-X, X, 3.9, H, Z - .5, Z, UP, ("subway", 4.4), **G); box(-X, X, 3.6, 3.9, Z - .5, Z + .08, "#F0F6EE", **G)
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .5))); box(a, b, 0, 3.6, Z - .5, 5, LOW, ("tile", 4.8), **G); box(a, b, 3.9, H, Z - .5, 5, UP, ("subway", 4.4), **G)
        a, b = sorted((s * (X - .08), s * (X + .5))); box(a, b, 3.6, 3.9, Z + .1, 5, "#F0F6EE", **G)
    # the bath, its shower on the wall over it, the curtain pushed aside
    S.model("tub", [-3.75, 0, Z + 1.36], scale=1.0); S.model("shower", [-2.35, .15, Z], scale=1.0); S.model("curtain", [-5.05, 8.0, Z + 2.75], scale=1.0)
    # toilet, window over it, plant on the sill, paper, towel, shelf with bottles
    S.model("toilet", [3.35, 0, Z], scale=1.0)
    box(2.2, 4.5, 5.0, 7.4, Z - .02, Z + .1, "#F4F8F2"); box(2.42, 4.28, 5.22, 7.18, Z + .06, Z + .13, None, glow="#8FBFA2"); box(3.29, 3.41, 5.18, 7.22, Z + .1, Z + .23, "#F4F8F2"); box(2.38, 4.32, 6.14, 6.26, Z + .1, Z + .19, "#F4F8F2"); box(2.0, 4.7, 4.84, 5.0, Z, Z + .55, "#F4F8F2")
    S.model("plant_a", [3.9, 5.0, Z + .32], scale=.42); P([.36, .5, .36], [2.55, 5.25, Z + .3], "#E8A03C", shape="cylinder")
    P([.36, .42, .36], [4.95, 2.7, Z + .32], "#FBFDF8", shape="cylinder", rotZ=PI / 2); P([.09, .7, .09], [4.95, 2.7, Z + .32], "#8C949B", shape="cylinder", rotZ=PI / 2, gloss=.6)
    S.model("towel", [.55, 6.35, Z + .44], scale=1.0)
    box(-.75, 1.85, 7.25, 7.4, Z, Z + .75, WOOD, ("wood", 2, "g")); S.model("bottles", [.55, 7.4, Z + .38], scale=.95)
    for x in (-.45, 1.55):
        box(x - .06, x + .06, 6.95, 7.25, Z, Z + .55, "#2E3A36")
    box(-1.9, 1.9, 0, .09, -2.6, 0.6, "#E4B45C", ("carpet", 1.6), noShadow=True)
    S.model("plant_b", [5.15, 0, -2.2], scale=1.15); S.model("bin", [5.2, 0, -3.9], scale=.72)
    # the light: a tired tube on the ceiling
    box(-1.7, 1.7, H - .25, H, -2.25, -1.55, "#DDE8DE"); P([.26, 3.0, .26], [0, H - .36, -1.9], None, shape="cylinder", rotZ=PI / 2, glow="#D6FFD9")
    # wash counter between him and the mirror (the camera): a real basin let into it, taps on the mirror side
    W = Set(); box = W.box; TOP = 2.5
    for x0, x1, z0, z1 in ((-4.4, -1.16, 1.15, 3.6), (1.16, 4.4, 1.15, 3.6), (-1.16, 1.16, 1.15, 1.45), (-1.16, 1.16, 3.06, 3.6)):
        box(x0, x1, TOP - .22, TOP, z0, z1, "#B98553", ("wood", 3.2, "g"), gloss=.3)
    box(-4.3, 4.3, .3, TOP - .62, 1.35, 3.5, "#7E5A3A", ("wood", 3, "g")); box(-4.3, 4.3, TOP - .62, TOP - .22, 1.32, 1.44, "#7E5A3A", ("wood", 3, "g"))
    W.model("sink", [0, TOP, 2.22], scale=1.0); W.model("toiletries", [0, TOP, 1.72], scale=.92)
    S += place(W, 0, -.45, 0)
    return S


# ================================================================== the street, in autumn all day long
def window(S, x, y, zf, w=3.8, h=4.2, lit=None, shut=None):
    P = S.P; W = "#F7F4EC"; P([w + .7, h + .7, .3], [x, y, zf + .1], W); P([w, h, .4], [x, y, zf + .12], None if lit else "#8FC3E4", **({"glow": lit} if lit else {"gloss": .8})); P([.2, h - .1, .5], [x, y, zf + .15], W); P([w - .1, .2, .46], [x, y + h * .08, zf + .15], W); P([w + 1.1, .28, .9], [x, y - h / 2 - .4, zf + .35], W)
    for s in (-1, 1) if shut else ():
        P([1.25, h + .6, .22], [x + s * (w / 2 + 1.05), y, zf + .14], shut, ("panel", 2.4))


def house(S, x, zf, body, roof, w=20, d=14, wall=11, door="#8A4B2A", lit=None, tx=("panel", 5), shut="#3F5B6B"):
    """Front towards +z at z = zf."""
    P = S.P; W = "#F7F4EC"; zc = zf - d / 2
    P([w + 1, 1.2, d + 1], [x, .5, zc], "#A39A8E", ("brick", 4)); P([w, wall, d], [x, 1 + wall / 2, zc], body, tx); P([w + 1.0, .7, d + 1.0], [x, 1 + wall + .35, zc], W)
    for cx in (-1, 1):
        P([.8, wall, .8], [x + cx * w / 2, 1 + wall / 2, zf], W)
    rh, half = d * .46, d / 2 + 1.4; ry = 1 + wall + .7 + rh / 2
    P([w + 2.6, rh, half], [x, ry, zc + half / 2], roof, ("shingle", 6), shape="wedge"); P([w + 2.6, rh, half], [x, ry, zc - half / 2], roof, ("shingle", 6), shape="wedge", rotY=PI); P([w + 2.8, .4, .6], [x, 1 + wall + .7 + rh, zc], roof); P([w + 2.7, .55, .3], [x, 1 + wall + .55, zf + 1.45], W)
    P([5.4, 8.3, .3], [x, 5.1, zf + .1], W); P([4, 7.4, .5], [x, 4.7, zf + .2], door, ("wood", 4, "g")); P([2.6, 1.5, .1], [x, 7.0, zf + .45], None if lit else "#A9CFE4", **({"glow": lit} if lit else {})); P([.4, .4, .4], [x + 1.4, 4.4, zf + .6], "#E0B840", shape="sphere"); P([1.7, 1.7, .3], [x, 5.6, zf + .55], "#B5542A", shape="sphere"); P([1.0, 1.0, .34], [x, 5.6, zf + .57], door, shape="sphere")
    P([8, .55, 4], [x, .27, zf + 2.0], "#C9C2B6", ("concrete", 4)); P([8, 1.05, 2.6], [x, .52, zf + 1.3], "#C9C2B6", ("concrete", 4)); P([9, .4, 4.2], [x, 10.0, zf + 2.0], roof, ("shingle", 5))                # steps and a porch
    for s in (-1, 1):
        P([.5, 9.0, .5], [x + s * 3.9, 5.4, zf + 3.5], W)
    for wx in (x - w / 3 - .3, x + w / 3 + .3):
        window(S, wx, 6.6, zf, w=3.4, lit=lit, shut=shut)
    S.model("bush", [x - w / 3, 0, zf + 2.0], scale=1.15); S.model("bush", [x + w / 3, 0, zf + 2.0], scale=1.05, rotY=2)
    P([2.4, rh + 3, 2.4], [x + w / 4, 1 + wall + 2 + rh / 2, zc - d / 6], "#A2523A", ("brick", 3)); P([2.9, .5, 2.9], [x + w / 4, 1 + wall + 3.6 + rh, zc - d / 6], "#C9C2B6")


def school(S):
    """A school front facing +z at z = 0, its clock gable in the middle."""
    P = S.P; BR, T = "#B5613E", ("brick", 5)
    P([46, 15, 10], [0, 7.5, -5], BR, T); P([48, 1.2, 11.4], [0, 15.4, -5], "#F2E6CE"); P([47, 5, 6], [0, 18.5, -2.4], "#5C4A52", ("shingle", 6), shape="wedge"); P([47, 5, 6], [0, 18.5, -8.4], "#5C4A52", ("shingle", 6), shape="wedge", rotY=PI)
    P([11, 20, 11.4], [0, 10, -5], "#C46C46", T); P([12.5, .9, 12.4], [0, 20.3, -5], "#F2E6CE"); P([12.5, 6.5, 6.6], [0, 24.0, -1.9], "#5C4A52", ("shingle", 6), shape="wedge"); P([12.5, 6.5, 6.6], [0, 24.0, -8.4], "#5C4A52", ("shingle", 6), shape="wedge", rotY=PI)
    P([5.0, .3, 5.0], [0, 16.0, .85], "#F2E6CE", shape="cylinder", rotX=PI / 2); S.append({"size": [4.4, 4.4, 1], "pos": [0, 16.0, 1.12], "decal": D + "wall_clock.png", "rotY": PI})
    P([6.4, 8.4, .4], [0, 4.2, .75], "#F2E6CE"); P([5, 7.5, .4], [0, 3.75, .9], "#7A4326", ("wood", 4, "g")); P([.2, 7.4, .3], [0, 3.75, 1.1], "#3A2418"); P([9.4, 1.8, .4], [0, 9.8, .85], "#2E5E57"); S.append({"size": [8.6, 1.5, 1], "pos": [0, 9.8, 1.14], "decal": D + "school_sign.png", "rotY": PI}); P([12, .5, 5], [0, .25, 3], "#C9C2B6", ("concrete", 4))
    for f in range(2):
        for i in range(8):
            x = (i - 3.5) * 5.4
            if abs(x) > 6.4:
                window(S, x, 4.6 + 6.9 * f, 0, 3.2, 3.8, lit="#FFCF7A")
    P([.25, 18, .25], [-21, 9, 6], "#C9CDD2", shape="cylinder"); P([4.4, 2.6, .1], [-18.7, 16.4, 6], "#D8342B", ("fabric", 2))


def street(kind="day"):
    """The pavement runs along z at x -2.6..2.6; gardens at his right (x < 0) with the street lamps on that side, well away from the road; the road and more houses at x > 0. kind: day | sunset (a school closes the street)."""
    S, day = Set(), kind == "day"; P, box = S.P, S.box; R = random.Random(4 if day else 11)
    A, B = -100.0, 14.0; GR = "#8FA044" if day else "#97883C"
    for x0, x1 in ((-70, -2.6), (22, 70)):
        box(x0, x1, -.7, -.12, A - 20, B, GR, ("grass", 7), noShadow=True)
    box(-2.6, 2.6, -.4, 0, A, B, "#D9CFC0", ("paving", 5.2), noShadow=True); box(17.6, 22, -.4, 0, A, B, "#D9CFC0", ("paving", 5.2), noShadow=True)
    for x in (2.6, 17.1):
        box(x, x + .5, -.4, .07, A, B, "#C9C4BA", ("concrete", 3))
    box(3.1, 17.1, -.4, -.2, A, B, "#5E6068", ("asphalt", 6), noShadow=True)
    for k in range(15):
        box(9.95, 10.25, -.21, -.155, A + 3 + k * 7.6, A + 7 + k * 7.6, "#F2C94C", noShadow=True)
    for x in (3.5, 16.6):
        box(x, x + .16, -.21, -.155, A, B, "#E9E6DD", noShadow=True)
    cols = [("#F0E3C4", "#9E3B2E", ("panel", 5), "#3F6B62"), ("#A9C9DE", "#46526B", ("panel", 5), "#F7F4EC"), ("#C2694A", "#5B4A48", ("brick", 4.5), "#EFE3C8"), ("#DCE3BE", "#6B4A32", ("panel", 5), "#5B7A46"), ("#EDC88F", "#7A3B3B", ("panel", 5), "#7A3B3B"), ("#B9604A", "#3F4652", ("brick", 4.5), "#F7F4EC")]
    lit = None if day else "#FFD98A"
    for i in range(4):
        z = -8 - i * 24
        if not day and i == 3:
            break
        for side in (-1, 1):
            b, r, tx, sh = cols[(2 * i + (side > 0) + (0 if day else 3)) % 6]; H = Set(); house(H, 0, 0, b, r, lit=lit, tx=tx, shut=sh, door=("#8A4B2A", "#2F5D73", "#7A2E2E", "#3F6B45")[(i + (side > 0)) % 4]); S += place(H, -13 if side < 0 else 27.5, -.12, z, yaw=-side * PI / 2)
    for i in range(7):                                                  # trees along the gardens; between them the lamps, on the garden side of the pavement
        z = 3 - i * 14 + R.uniform(-1, 1); q = R.uniform(.92, 1.12)
        S.model("tree_a" if i % 2 else "tree_b", [-7.2 + R.uniform(-.4, .4), -.15, z], scale=round(q, 3), rotY=round(R.uniform(0, 6), 3)); S.model("tree_b" if i % 2 else "tree_a", [25.2, -.1, z - 5], scale=round(q * 1.05, 3), rotY=round(R.uniform(0, 6), 3))
        if i < 5:
            S.model("leaf_pile", [-3.6, -.05, z - 1.5], scale=round(R.uniform(.45, .65), 3), rotY=round(R.uniform(0, 6), 3)); S.model("leaf_pile", [2.95 + R.uniform(0, .3), -.12, z - 6], scale=round(R.uniform(.38, .5), 3), rotY=round(R.uniform(0, 6), 3))
        S.model("lamp", [-3.35, 0, z - 7], scale=.95); S.model("lamp_day" if day else "lamp_glow", [-3.35, 0, z - 7], scale=.95, **({} if day else {"noShadow": True}))
    for k in range(9):                                                  # picket fences; a gate and a letter box at every house
        z = 6 - k * 6
        if k % 4 != 2:
            S.model("fence", [-4.3, -.1, z], scale=1.0)
        else:
            S.model("mailbox", [-3.9, -.1, z + 2.4], scale=1.0, rotY=PI / 2); box(-12, -2.6, -.16, -.06, z - 1.6, z + 1.6, "#C9BBA6", ("paving", 3.2), noShadow=True)
    S.model("hydrant", [2.05, 0, -13], scale=.95, rotY=PI / 2); S.model("bench", [-1.75, 0, -24], scale=.95); S.model("bin", [-1.9, 0, -20.2], scale=.9)
    S.model("car_teal", [15.0, -.2, -14], scale=1.05, rotY=PI); S.model("car_cream", [15.0, -.2, -38], scale=1.05, rotY=PI)
    for i in range(46):                                                 # leaves on the ground
        x = R.uniform(-2.5, 2.5) if i % 3 else R.uniform(3.2, 5); S.model("leaf_" + "abcd"[i % 4], [x, (.04 if abs(x) < 2.6 else -.15) + R.uniform(0, .02), R.uniform(-26, 3)], scale=round(R.uniform(.34, .5), 3), rotX=-PI / 2 + R.uniform(-.12, .12), rotY=round(R.uniform(0, 6.28), 3), noShadow=True, noCollide=True)
    for i in range(9):                                                  # woods where the street ends
        S.model("tree_a" if i % 2 else "tree_b", [-44 + i * 13 + (0 if day or abs(-44 + i * 13 - 11) > 14 else 200), -1, -98 - 5 * (i % 3)], scale=round(R.uniform(1.7, 2.3), 3), rotY=i, noShadow=True)
    if day:
        S.model("sky_day", [0, 50, -128], scale=3.4, glow=True, noShadow=True)
    else:
        S.model("sky_sunset", [-6, 60, -118], scale=3.4, glow=True, noShadow=True)
        Q = Set(); school(Q); S += place(Q, 11, 0, -50)                   # the school he comes from (beside his head in the picture), its gate posts
        for x in (-3.6, 3.6):
            P([1.3, 6, 1.3], [x, 3, -38], "#A9583B", ("brick", 3)); P([1.7, .5, 1.7], [x, 6.2, -38], "#F2E3C8"); P([.9, .9, .9], [x, 6.9, -38], None, shape="sphere", glow="#FFE3A0")
    return S


FLY = [(i, "leaf_" + "abcd"[i % 4]) for i in range(60)]


def leaf_flight(dur, near=(-1, 6), far=(-20, 0), wind=(.35, .6), seed=3):
    """Leaves coming down the way real ones do: they rock from side to side, tip into each swing, turn slowly and drift with the wind; none crosses his face.
    -> [(model, scale, [x, y, z, qx, qy, qz, qw, ...] at 60 fps)]"""
    from scipy.spatial.transform import Rotation
    q, out = random.Random(seed), []
    for i, name in FLY:
        side = -1 if i % 2 else 1; close = i % 3 == 0; z = q.uniform(*(near if close else far)); x0 = side * q.uniform(*((1.7, 3.2) if close else (1.6, 6.5))); y0 = q.uniform(3.2, 6.5) if close else q.uniform(3.0, 10); fall = q.uniform(1.0, 1.7); w = q.uniform(2.6, 4.0); a = q.uniform(.30, .55); f, f2, yaw, spin = q.uniform(0, 6.28), q.uniform(0, 6.28), q.uniform(0, 6.28), q.uniform(-1.8, 1.8); v = []
        for k in range(int(dur * 60) + 2):
            t = k / 60; s = math.sin(w * t + f); c = math.cos(w * t + f); y = y0 - fall * t + .16 * math.cos(2 * (w * t + f)); x = x0 + a * s + wind[0] * t; zz = z + wind[1] * t + .16 * math.sin(w * .7 * t + f2); y = max(.06, y)
            r = Rotation.from_euler("YXZ", [yaw + spin * t, -PI / 2 + .45 * math.sin(w * .8 * t + f2), .85 * c]); v += [round(float(m), 4) for m in (x, y, zz, *r.as_quat())]
        out.append((name, round(q.uniform(.30, .44) if close else q.uniform(.50, .80), 3), v))
    return out


def gym():
    S = Set(); P, box = S.P, S.box; X, Z, H = 7.5, -7.0, 10.0
    box(-X, X, -.4, 0, Z, 6, "#4A4D56", ("rubber", 3), floor=True, noShadow=True); box(-2.3, 2.3, 0, .08, -2.4, 2.6, "#3A63B8", ("rubber", 2.2), noShadow=True, floor=True); box(-2.1, 2.1, .06, .12, -2.2, 2.4, "#2F529C", ("rubber", 2.2), noShadow=True)
    BR = "#8B5A4A"; box(-X, X, 0, H, Z - .5, Z, BR, ("brick", 3.8)); box(-X, X, 0, 1.0, Z, Z + .12, "#23252B", ("rubber", 3)); box(-X, X, H, H + .5, Z - .5, 6, "#3A3D45", ("concrete", 5))
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .5))); box(a, b, 0, H, Z - .5, 6, "#6B7080", ("concrete", 5)); a, b = sorted((s * (X - .12), s * X)); box(a, b, 0, 1.0, Z + .12, 6, "#23252B", ("rubber", 3))
    for z in (-5.2, -1.8, 1.6):
        box(-X, X, H - .55, H, z - .2, z + .2, "#25272D", ("concrete", 4))
    P([.42, 14.3, .42], [0, H - .85, -4.0], "#8C6A50", shape="cylinder", rotZ=PI / 2, gloss=.4)                         # a copper pipe
    # LED strips along the ceiling edge
    box(-X + .1, X - .1, H - .75, H - .62, Z + .1, Z + .22, None, glow="#FF3D6E")
    for s in (-1, 1):
        a, b = sorted((s * (X - .22), s * (X - .1))); box(a, b, H - .75, H - .62, Z + .3, 5, None, glow="#3D7BFF")
    S.pic("poster", 2.5, 3.33, [-2.9, 6.35, Z], frame="#17181C"); S.pic("poster_leg", 1.8, 2.4, [-5.7, 6.7, Z], frame="#F2F0EA"); S.append({"size": [1.5, 1.5, 1], "pos": [0, 8.0, Z + .12], "decal": D + "wall_clock.png", "rotY": PI})
    # mirror, with the light it catches
    box(1.35, 6.15, 3.3, 8.6, Z + .02, Z + .16, "#17181C"); box(1.55, 5.95, 3.5, 8.4, Z + .1, Z + .2, "#6E8399", gloss=.9)
    for x, w in ((2.7, .55), (3.5, .2), (5.0, .35)):
        P([w, 5.2, .03], [x, 5.95, Z + .22], "#90A5BA", rotZ=-.42, noShadow=True)
    # rack with dumbbells
    for y in (1.0, 2.35):
        box(-6.8, .45, y, y + .14, Z + .45, Z + 1.75, "#2A2C33", gloss=.4)
        for i in range(5):
            S.model("dumbbell", [-6.05 + i * 1.42, y + .14 + (.44 if y > 2 else .52), Z + 1.1], scale=.74 if y > 2 else .86, rotY=PI / 2)
    for x in (-6.85, .5):
        box(x - .11, x + .11, 0, 2.75, Z + .4, Z + 1.8, "#C9382E", gloss=.4)
    # weights leaning on the wall, kettlebells, ball, bottle, a plant that also trains
    for i, (x, sc) in enumerate(((5.75, 1.35), (5.45, 1.05), (5.25, .8))):
        S.model("weight", [x, sc * .98, Z + .45 + .34 * i], scale=sc, rotX=-.12)
    S.model("kettlebell", [1.7, 0, Z + 1.3], scale=.85, rotY=.3); S.model("kettlebell", [2.9, 0, Z + 1.2], scale=.68, rotY=-.4); S.model("kettlebell", [3.8, 0, Z + 1.35], scale=.55, rotY=.1); S.model("ball", [-5.6, 0, -3.3], scale=.95); S.model("bottle", [2.4, 0, -1.6], scale=1.0); S.model("plant_b", [6.5, 0, -5.4], scale=1.2)
    for x in (-3.4, 3.4):                                               # hanging lamps
        P([.05, 1.2, .05], [x, H - 1.1, -3.0], "#17181C", shape="cylinder"); P([1.5, .5, 1.5], [x, H - 1.8, -3.0], "#23252B", shape="cylinder", gloss=.4); P([1.25, .1, 1.25], [x, H - 2.07, -3.0], None, shape="cylinder", glow="#FFE6C0")
    return S


# ================================================================== the borrowed rooms
WOODS = ("bed post", "post cap", "head ", "foot ", "side rail", "desk", "apron", "drawer", "chair", "back top", "back low", "back slat", "stretcher", "shelf", "chest", "wardrobe", "door", "frame ", "sash", "window board", "sill", "fence", "shed", "threshold", "transom", "pole", "bracket")


def bedroom_rules(night):
    g = ("wood", 3, "g"); k = lambda *a: (lambda p, n, c: any(n.startswith(x) for x in a))
    return [(k("pleat", "ring", "tie-back", "tree", "shed", "pillow", "mug", "coffee", "coaster", "pen", "nb", "print", "mount", "frame bar", "planter", "succulent", "frond", "slipper"), None),
            (lambda p, n, c: str(p.get("id", p.get("parent", ""))).startswith(("bk", "nb", "pf")), None),
            (k("floor"), ("floorboards", 5), {"color": "#C08A56"}), (k("rug border"), ("carpet", 1.5), {"color": "#8C3B2E"}), (k("rug"), ("carpet", 2.2), {"color": "#D9B98A"}), (k("ceiling"), ("plaster", 5)),
            (k("back wall", "left wall", "front wall"), ("wallpaper", 3.2), {"color": "#F0DFBE"}), (k("right wall"), ("wallpaper", 3.2), {"color": "#8FA47E"}), (k("lawn"), ("grass", 5), {} if night else {"color": "#94963F"}),
            (k("mattress", "sheet", "cushion", "basket"), ("fabric", 1.6)), (k(*WOODS), g)]


def dining_rules(night):
    g = ("wood", 3.4, "g"); c_ = lambda *a: (lambda p, n, c: c.upper() in a)
    return [(lambda p, n, c: p["pos"][2] < -13.75, None), (c_("#B9663F", "#C2714A", "#AE5D3A", "#B66A47"), ("concrete", 2.6)), (c_("#E3DACB", "#D6CCBC"), ("plaster", 5)), (c_("#4A3526", "#5C4635", "#64503F", "#4A3829", "#4B3324", "#6B4A33", "#B98E5C", "#C9A26C", "#B48E5B"), g),
            (c_("#F2EEE6"), ("panel", 5)), (c_("#D8CDBE", "#CBBFAF"), ("fabric", 1.5)), (c_("#F4F2EC"), ("wood", 5, "g"), {"bump": .3})]


def class_rules():
    g = ("wood", 3, "g"); c_ = lambda *a: (lambda p, n, c: c.upper() in a)
    return [(lambda p, n, c: p["pos"][2] > 17.4 and p["size"][2] < .05, None), (c_("#C99A5E", "#BE8E53"), ("wood", 4, "g")), (lambda p, n, c: p["size"][1] < .06 and p["pos"][1] > 12.8 and c.upper() == "#625C54", ("concrete", 4)), (c_("#7E766A"), ("acoustic", 5), {"color": "#A39A8C"}), (c_("#EEE7DA"), ("plaster", 5)),
            (c_("#E7DDCC"), ("plaster", 5), {"color": "#CFE0D2"}), (c_("#C9A27A"), ("carpet", 1.4), {"color": "#D0A06A"}), (c_("#A9774A", "#C8803F", "#B78A5A", "#D9A06A"), g), (lambda p, n, c: p["size"][0] > 2 and p["size"][1] < .2 and 1.4 < p["pos"][1] < 3, g)]
