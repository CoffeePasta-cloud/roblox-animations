"""Sets for the daily-life short: a dim bathroom, a street that runs along z, a small home gym. Each returns a list of props in local coordinates
(floor top at y 0); a character stands at the origin facing +z and the camera is in front of him, so the front wall is left out."""
import math
import random

PI = math.pi
D = "/assets/props/daily/"


class Set(list):
    def P(self, size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color:
            p["color"] = color
        p.update(kw); self.append(p); return p

    def box(self, x0, x1, y0, y1, z0, z1, color=None, **kw):
        return self.P([x1 - x0, y1 - y0, z1 - z0], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], color, **kw)

    def model(self, name, pos, **kw):
        p = {"model": D + name + ".glb", "pos": [round(v, 4) for v in pos], **kw}; self.append(p); return p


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


def bathroom():
    S = Set(); P, box = S.P, S.box
    X, Z, H = 6.0, -5.0, 9.0
    TILE, GROUT, LOW = "#C9DCCB", "#93AD98", "#6F9C86"
    box(-X, X, -0.4, 0, Z, 5, "#7E9088", floor=True, noShadow=True)
    for k in range(-5, 6):
        box(k * 1.1 - .03, k * 1.1 + .03, 0, .02, Z, 5, "#5E7068", noShadow=True)
    for k in range(9):
        box(-X, X, 0, .035, Z + k * 1.1 - .03, Z + k * 1.1 + .03, "#5E7068", noShadow=True)
    box(-X - .5, X + .5, H, H + .5, Z - .5, 5, "#AFC2B2")
    # tiled walls: green below, pale above, a dark border between
    box(-X, X, 0, 3.6, Z - .5, Z, LOW); box(-X, X, 3.9, H, Z - .5, Z, TILE); box(-X, X, 3.6, 3.9, Z - .5, Z + .06, "#3F6B58")
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .5))); box(a, b, 0, 3.6, Z - .5, 5, LOW); box(a, b, 3.9, H, Z - .5, 5, TILE)
        a, b = sorted((s * (X - .06), s * (X + .5))); box(a, b, 3.6, 3.9, Z, 5, "#3F6B58")
    for k in range(1, 12):
        x = -X + k; box(x - .025, x + .025, 0, 3.6, Z, Z + .03, "#578070", noShadow=True); box(x - .025, x + .025, 3.9, H, Z, Z + .03, GROUT, noShadow=True)
    for k in range(1, 9):
        if k != 4:
            y = k if k < 4 else k + .0; box(-X, X, y - .025, y + .025, Z, Z + .045, "#578070" if k < 4 else GROUT, noShadow=True)
    # bath behind a shower curtain (his right, screen left)
    box(-X, -1.7, 0, 1.9, Z + .05, Z + 2.4, "#E9F0EA"); box(-X, -1.5, 1.9, 2.1, Z + .05, Z + 2.6, "#F6FAF6")
    P([.12, 4.7, .12], [-X + 2.3, 7.7, Z + 2.5], "#AEB8B4", shape="cylinder", rotZ=PI / 2)
    for k in range(15):
        P([.42, 6.0, .42], [-X + .2 + k * .235, 4.65, Z + 2.5 + (.09 if k % 2 else -.09)], "#E8F2E6" if k % 2 else "#BFD9C8", shape="cylinder"); P([.2, .06, .2], [-X + .2 + k * .235, 7.72, Z + 2.5], "#8E9894", shape="cylinder", rotZ=PI / 2)
    P([.1, 2.2, .1], [-1.9, 6.4, Z + .5], "#C5CEC9", shape="cylinder"); P([.8, .12, .8], [-1.9, 7.45, Z + 1.0], "#C5CEC9", shape="cylinder")
    # toilet, paper, a little window with night-blue glass, towels
    P([1.5, .9, 1.7], [3.3, 1.25, Z + 1.5], "#F2F6F2", shape="sphere"); box(2.9, 3.7, 0, 1.1, Z + .9, Z + 1.9, "#E9EFEA"); P([1.55, .14, 1.55], [3.3, 1.6, Z + 1.5], "#FBFDFB", shape="cylinder")
    box(2.5, 4.1, 1.5, 3.3, Z + .06, Z + .8, "#F2F6F2"); box(2.4, 4.2, 3.3, 3.45, Z + .06, Z + .86, "#FBFDFB")
    box(2.3, 4.3, 5.2, 7.2, Z, Z + .12, "#EEF4EE"); box(2.5, 4.1, 5.4, 7.0, Z + .1, Z + .16, None, glow="#7FA894"); box(3.25, 3.35, 5.4, 7.0, Z + .14, Z + .2, "#EEF4EE"); box(2.5, 4.1, 6.15, 6.25, Z + .14, Z + .2, "#EEF4EE")
    P([.1, 2.2, .1], [.55, 6.3, Z + .35], "#AEB8B4", shape="cylinder", rotZ=PI / 2); box(-.35, 1.45, 4.0, 6.35, Z + .27, Z + .43, "#4E8F73"); box(-.35, 1.45, 4.3, 4.6, Z + .25, Z + .45, "#D9EBDD")
    P([1.0, .5, 1.0], [5.2, .25, -1.8], "#507A68", shape="cylinder"); P([.9, 1.7, .9], [5.2, 1.0, -1.8], "#C8B68A", shape="cylinder")
    # the light: a tired tube on the ceiling
    box(-1.6, 1.6, H - .25, H, -2.2, -1.6, "#DDE8DE"); P([.26, 2.9, .26], [0, H - .35, -1.9], None, shape="cylinder", rotZ=PI / 2, glow="#D6FFD9")
    # wash counter between him and the mirror (the camera): a round basin, its tap on the mirror side, brushes, soap
    W = Set(); P, box = W.P, W.box
    box(-4.4, 4.4, 2.3, 2.5, 1.15, 3.4, "#DCE8DE"); box(-4.2, 4.2, 0.5, 2.3, 1.35, 3.3, "#5B7F70")
    P([1.75, .16, 1.75], [0, 2.56, 1.98], "#F6FBF7", shape="cylinder"); P([1.5, .14, 1.5], [0, 2.60, 1.98], "#9DB8A8", shape="cylinder"); P([1.1, .14, 1.1], [0, 2.615, 1.98], "#86A593", shape="cylinder"); P([.2, .14, .2], [0, 2.63, 1.98], "#2F4038", shape="cylinder")
    P([.24, .5, .24], [0, 2.72, 2.98], "#D5DEDA", shape="cylinder"); P([.17, .75, .17], [0, 2.96, 2.68], "#D5DEDA", shape="cylinder", rotX=PI / 2); P([.15, .2, .15], [0, 2.86, 2.36], "#D5DEDA", shape="cylinder")
    P([.46, .62, .46], [1.22, 2.81, 1.5], "#5FB6D9", shape="cylinder"); P([.07, 1.1, .07], [1.16, 3.25, 1.5], "#F28DB2", shape="cylinder", rotZ=.2); P([.07, 1.1, .07], [1.3, 3.25, 1.54], "#F2C230", shape="cylinder", rotZ=-.18); P([.09, .3, .13], [1.05, 3.72, 1.5], "#FFFFFF", rotZ=.2); P([.09, .3, .13], [1.4, 3.72, 1.54], "#FFFFFF", rotZ=-.18)
    P([.42, .75, .42], [-1.3, 2.88, 1.45], "#79C39A", shape="cylinder"); P([.16, .25, .16], [-1.3, 3.36, 1.45], "#F4F6F4", shape="cylinder"); P([.3, .1, .14], [-1.22, 3.5, 1.45], "#F4F6F4")
    S += place(W, 0, -.45, 0)
    return S


def house(S, x, zf, body, roof, w=20, d=14, wall=11, door="#6B4226", lit=None):
    """Front towards +z at z = zf."""
    P = S.P; W = "#F2F2F2"; zc = zf - d / 2
    P([w + 1.2, 1, d + 1.2], [x, .5, zc], "#9A9A9A"); P([w, wall, d], [x, 1 + wall / 2, zc], body); P([w + .6, .8, d + .6], [x, 1 + wall + .4, zc], W)
    for cx in (-1, 1):
        P([.8, wall, .8], [x + cx * w / 2, 1 + wall / 2, zf], W)
    rh, half = d * .42, d / 2 + 1.2; ry = 1 + wall + .8 + rh / 2
    P([w + 2.4, rh, half], [x, ry, zc + half / 2], roof, shape="wedge"); P([w + 2.4, rh, half], [x, ry, zc - half / 2], roof, shape="wedge", rotY=PI)
    P([5.2, 8.4, .3], [x, 5.2, zf + .1], W); P([4, 7.5, .5], [x, 4.75, zf + .2], door); P([.5, .5, .5], [x + 1.4, 4.6, zf + .55], "#E0B840", shape="sphere"); P([7, .6, 3], [x, .3, zf + 1.5], "#9A9A9A")
    for wx in (x - w / 3, x + w / 3):
        P([4.6, 5, .3], [wx, 7, zf + .1], W); P([3.8, 4.2, .4], [wx, 7, zf + .15], None if lit else "#8FC9EA", **({"glow": lit} if lit else {})); P([.3, 4.2, .5], [wx, 7, zf + .2], W); P([3.8, .3, .5], [wx, 7, zf + .2], W)
    P([2.4, rh + 2.5, 2.4], [x + w / 4, 1 + wall + 2 + rh / 2, zc - d / 6], "#8E4B36")


def school(S):
    """A school front facing +z at z = 0, its clock gable in the middle."""
    P = S.P
    P([46, 15, 10], [0, 7.5, -5], "#C98B62"); P([48, 1.2, 11], [0, 15.4, -5], "#8A4B3A"); P([11, 20, 11.4], [0, 10, -5], "#D69A6E"); P([12.5, 5.5, 6.6], [0, 22.7, -1.9], "#8A4B3A", shape="wedge"); P([12.5, 5.5, 6.6], [0, 22.7, -8.4], "#8A4B3A", shape="wedge", rotY=PI)
    P([4.4, .3, 4.4], [0, 16.0, .85], "#FFF6E0", shape="cylinder", rotX=PI / 2); P([.25, 1.7, .1], [0, 16.6, 1.06], "#2B2B2B"); P([1.3, .25, .1], [.5, 16.0, 1.06], "#2B2B2B")
    P([5, 7.5, .4], [0, 3.75, .8], "#5A3426"); P([.2, 7.4, .3], [0, 3.75, 1.0], "#E0B26A"); P([9.4, 1.8, .3], [0, 9.6, .85], "#FFF6E0"); P([6, .9, .2], [0, 9.6, 1.0], "#8A4B3A")
    for f in range(2):
        for i in range(8):
            x = (i - 3.5) * 5.4
            if abs(x) > 6.4:
                P([4.0, 4.6, .3], [x, 4.4 + 6.9 * f, .1], "#FFF6E0"); P([3.4, 4.0, .4], [x, 4.4 + 6.9 * f, .12], None, glow="#FFCF7A"); P([.2, 4, .5], [x, 4.4 + 6.9 * f, .15], "#FFF6E0")
    P([.25, 18, .25], [-14, 9, 6], "#C9CDD2", shape="cylinder"); P([4.4, 2.6, .1], [-11.7, 16.4, 6], "#D8342B")


def street(kind="day"):
    """The pavement runs along z at x -2.6..2.6; houses at his right (x < 0) and across the road (x > 0). kind: day | sunset (a school closes the street)."""
    S, day = Set(), kind == "day"; P, box = S.P, S.box; R = random.Random(4 if day else 11)
    G, G2 = ("#7DBB5A", "#6DAA4C") if day else ("#8A9A4C", "#7A8A42")
    A, B = -100.0, 14.0
    box(-70, 70, -.7, -.22, A - 20, B, G, noShadow=True)
    box(-2.6, 2.6, -.4, 0, A, B, "#D8D2C6", noShadow=True)
    for k in range(int((B - A) / 3.2)):
        box(-2.6, 2.6, 0, .02, A + k * 3.2 - .05, A + k * 3.2 + .05, "#B5AEA1", noShadow=True)
    box(2.6, 3.1, -.4, .06, A, B, "#C6C0B4"); box(3.1, 17.1, -.4, -.15, A, B, "#4A4B52", noShadow=True); box(17.1, 17.6, -.4, .06, A, B, "#C6C0B4"); box(17.6, 22, -.4, 0, A, B, "#D8D2C6", noShadow=True)
    for k in range(15):
        box(9.9, 10.3, -.15, -.12, A + 3 + k * 7.6, A + 7 + k * 7.6, "#F2C94C", noShadow=True)
    cols = [("#E8D9B5", "#9E3B2E"), ("#BFD8E8", "#3B5A8C"), ("#F2C4C4", "#7A3B3B"), ("#D8E8BF", "#4C6B2E"), ("#F0E2C0", "#6A4C93"), ("#C9DDEA", "#9E5A2E")]
    lit = None if day else "#FFD98A"
    for i in range(4):
        z = -6 - i * 24
        if not day and i == 3:
            break
        for side in (-1, 1):
            H = Set(); house(H, 0, 0, *cols[(2 * i + (side > 0) + (0 if day else 3)) % 6], lit=lit)
            S += place(H, -12.5 if side < 0 else 27, 0, z, yaw=-side * PI / 2 * 1.0)
    for i in range(7):                                                  # trees and lamp posts along the pavement
        z = 2 - i * 14 + R.uniform(-1, 1)
        for x, sc in ((-6.6, .62), (24.5, .7)):
            c = ("#4E9E45", "#63B355", "#418A3A") if day else ("#C77B34", "#D9973E", "#A85F2C"); q = sc * R.uniform(.9, 1.15)
            P([1.5 * q, 9 * q, 1.5 * q], [x, 4.5 * q, z], "#6B4A33", shape="cylinder")
            for dx, dy, dz, r in ((0, 11, 0, 8), (2.3, 9.4, 1, 5.5), (-2.3, 9.8, -1, 5.6), (.6, 13.6, .5, 5)):
                P([r * q, r * q * .88, r * q], [x + dx * q, dy * q, z + dz * q], c[(i + int(r)) % 3], shape="sphere")
        z2 = z - 7
        P([.3, 9, .3], [3.9 - 1.0, 4.5, z2], "#3E4248", shape="cylinder"); P([1.5, .2, .2], [3.5, 9, z2], "#3E4248"); P([.9, .5, .6], [4.2, 8.8, z2], *(["#E8E4D4"] if day else [None]), **({} if day else {"glow": "#FFE3A0"}))
    for k in range(34):                                                 # picket fence between garden and pavement
        z = -1.0 - k * 1.3
        if k % 18 in (4, 5, 6):
            continue
        box(-4.2, -4.05, -.2, 1.9, z - .28, z + .28, "#FBFAF6")
    if day:
        S.model("sky_day", [0, 50, -118], scale=3.2, glow=True, noShadow=True)
        for x, r, c in ((-30, 44, "#7FB37A"), (22, 52, "#8FBF86"), (62, 40, "#76AB73")):
            P([r * 1.5, r * .5, r], [x, 0, -104], c, shape="sphere", noShadow=True)
    else:
        S.model("sky_sunset", [-6, 62, -112], scale=3.3, glow=True, noShadow=True)
        z, Q = -50, Set()                                              # the school he comes from (beside his head in the picture), gate posts, flag
        school(Q); S += place(Q, 11, 0, z)
        for x in (-3.6, 3.6):
            P([1.3, 6, 1.3], [x, 3, -38], "#A9684B"); P([1.6, .5, 1.6], [x, 6.2, -38], "#F2E3C8")
        for i in range(14):                                             # leaves drifting down
            S.append({"size": [.3, .05, .22], "pos": [R.choice((-1, 1)) * R.uniform(1.5, 4.2), R.uniform(3, 9), R.uniform(-9, 3)], "color": R.choice(["#E08A2E", "#C9562B", "#F2B544"]), "leaf": R.uniform(0, 6), "noShadow": True, "noCollide": True})
    return S


def bus():
    """A school bus, front toward +z, its wheels on y -0.15; every part hangs on the body, id "bus"."""
    S = Set(); P = S.P
    P([7.6, 7.4, 22], [0, 5.0, 0], "#F2B705", id="bus")
    c = lambda s, p, col=None, **k: P(s, p, col, parent="bus", **k)
    c([7.7, .5, 22.1], [0, -1.3, 0], "#1E1E20"); c([7.7, .35, 22.1], [0, -2.4, 0], "#1E1E20"); c([7.2, .5, 21], [0, 3.9, 0], "#FFF3D0")
    c([6.6, 2.5, .2], [0, 1.5, 11.0], "#2A3440"); c([6.9, 2.2, 2.4], [0, -1.6, 12.0], "#F2B705"); c([4.4, 1.2, .2], [0, -1.7, 13.2], "#2B2B2E"); c([7.2, .7, .5], [0, -3.0, 13.2], "#2B2B2E")
    c([5.4, .9, .2], [0, 3.15, 11.05], "#1E1E20"); c([4.6, .45, .1], [0, 3.15, 11.2], "#FFF3D0")
    for s in (-1, 1):
        c([.9, .9, .2], [s * 2.8, -1.4, 13.2], None, glow="#FFF6D0"); c([.6, .6, .2], [s * 3.1, 3.15, 11.1], None, glow="#FF7A3A")
        for i in range(6):
            c([.1, 2.0, 2.4], [s * 3.83, 1.4, -8.6 + i * 3.2], "#2A3440")
        for z in (-7, 8):
            c([2.8, .9, 2.8], [s * 3.4, -3.75, z], "#151517", shape="cylinder", rotZ=PI / 2); c([1.4, .95, 1.4], [s * 3.4, -3.75, z], "#C9CDD2", shape="cylinder", rotZ=PI / 2)
    return S


def gym():
    S = Set(); P, box = S.P, S.box; X, Z, H = 7.5, -7.0, 10.0
    W, DK = "#5A5F6B", "#3B3F48"
    box(-X, X, -.4, 0, Z, 6, "#2E3036", floor=True, noShadow=True)
    for k in range(1, 5):
        box(-X + k * 3 - .03, -X + k * 3 + .03, 0, .02, Z, 6, "#1F2025", noShadow=True); box(-X, X, 0, .035, Z + k * 2.6 - .03, Z + k * 2.6 + .03, "#1F2025", noShadow=True)
    box(-X, X, 0, H, Z - .5, Z, W); box(-X, X, 0, 3.0, Z, Z + .08, DK); box(-X, X, H, H + .5, Z - .5, 6, "#2A2C33")
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .5))); box(a, b, 0, H, Z - .5, 6, W); a, b = sorted((s * (X - .08), s * X)); box(a, b, 0, 3.0, Z, 6, DK)
    # LED strips along the ceiling edge and round the mirror
    box(-X + .1, X - .1, H - .45, H - .3, Z + .1, Z + .22, None, glow="#FF3D6E")
    for s in (-1, 1):
        a, b = sorted((s * (X - .22), s * (X - .1))); box(a, b, H - .45, H - .3, Z + .3, 5, None, glow="#3D7BFF")
    # poster, mirror, clock
    P([2.7, 3.6, .1], [-2.75, 6.4, Z + .06], "#14161B"); S.append({"size": [2.55, 3.4, 1], "pos": [-2.75, 6.4, Z + .14], "decal": D + "poster.png", "rotY": PI})
    box(1.5, 5.9, 3.5, 8.5, Z + .02, Z + .14, "#1F2025"); box(1.7, 5.7, 3.7, 8.3, Z + .1, Z + .18, "#8FA3B8")
    for q in (0, .9):
        P([.3, 5.2, .03], [3.0 + q, 6.0, Z + .2], "#B9C8D8", rotZ=-.6, noShadow=True)
    # rack with dumbbells
    for y in (1.0, 2.3):
        box(-6.6, 0.4, y, y + .15, Z + .5, Z + 1.7, "#1D1E22")
        for i in range(4):
            S.model("dumbbell", [-5.7 + i * 1.75, y + .15 + (.42 if y > 2 else .5), Z + 1.1], scale=.62 if y > 2 else .74, rotY=PI / 2)
    for x in (-6.6, .3):
        box(x - .1, x + .1, 0, 2.6, Z + .45, Z + 1.75, "#C9382E")
    # kettlebells, plates against the wall, bench
    for i, (x, r, c) in enumerate(((2.0, .95, "#2B6CB0"), (3.2, .8, "#D8A32B"))):
        P([r, r, r], [x, r / 2, Z + 1.3], c, shape="sphere"); P([r * .6, .12, r * .6], [x, r * 1.12, Z + 1.3], "#1D1E22", shape="cylinder", rotX=PI / 2)
    for i, r in enumerate((2.6, 2.1)):
        P([r, .3, r], [5.6 - .2 * i, r / 2, Z + .5 + .4 * i], "#1D1E22" if i == 0 else "#C9382E", shape="cylinder", rotX=PI / 2 - .12)
    P([2.6, .2, 2.6], [0, H - .1, -1.5], None, shape="cylinder", glow="#FFF0DA")
    return S
