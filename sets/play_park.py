"""An original sunny park for blocky characters: paths, seesaw, trampoline, picnic table, trees and hills all round.
`from sets.play_park import park`

park() -> (props, A). The origin is an open meadow where the paths meet. A: positions of the toys, and the two lights with their painted skies
(tools/make_sky.py): A["day"], A["gold"] (for a shot's "light"; the golden sun stands low behind the park, at -z)."""
import math
import random

PI = math.pi


def park(tilt=0.32, seed=8):
    out, R = [], random.Random(seed)

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    deco = dict(noCollide=True, noContact=True)
    # ---- stepping-stone paths
    for ang, r0, n in ((0.36, 6.2, 9), (-1.6, 6.2, 6), (1.75, 6.2, 6), (3.14, 6.2, 5)):
        for i in range(n):
            r = r0 + 2.5 * i; a = ang + 0.05 * math.sin(i * 1.7)
            P([1.9 + 0.3 * (i % 2), 0.12, 1.5], [r * math.sin(a), 0.05, r * math.cos(a)], ("#D9CDB4", "#CFC1A4")[i % 2], rotY=round(a + 0.2 * math.sin(i * 2.3), 3), noShadow=True, **deco)
    # ---- seesaw along x at A["seesaw"], its +x end up
    SX, SZ = -21.0, -3.0; PY = 1.75
    P([1.4, PY - 0.1, 1.0], [SX, (PY - 0.1) / 2, SZ], "#F2A33A", noContact=True); P([0.55, 1.9, 0.55], [SX, PY - 0.2, SZ], "#7A5C3E", shape="cylinder", rotX=PI / 2, **deco)
    P([9.4, 0.26, 1.3], [SX, PY + 0.12, SZ], "#E4574C", rotZ=tilt, **deco)
    c, s = math.cos(tilt), math.sin(tilt)
    on = lambda u, h: [round(SX + u * c - h * s, 4), round(PY + 0.12 + u * s + h * c, 4), SZ]   # u along the plank, h above it
    for e in (-1, 1):
        P([1.7, 0.12, 1.42], on(e * 3.75, 0.18), "#FFD75E", rotZ=tilt, **deco)
        P([0.2, 1.1, 0.2], on(e * 2.35, 0.62), "#5C6470", rotZ=tilt, **deco); P([0.3, 0.24, 1.5], on(e * 2.35, 1.15), "#5C6470", rotZ=tilt, **deco)
    # ---- trampoline
    TX, TZ = 21.0, -4.0
    P([9.4, 0.36, 9.4], [TX, 1.42, TZ], "#4C8DF0", shape="cylinder", **deco); P([7.6, 0.10, 7.6], [TX, 1.585, TZ], "#2C2F3A", shape="cylinder", **deco)
    for i in range(6):
        a = i * PI / 3 + 0.3
        P([0.34, 1.4, 0.34], [TX + 4.2 * math.cos(a), 0.7, TZ + 4.2 * math.sin(a)], "#C9CED6", shape="cylinder", **deco)
    # ---- picnic table, bench on its far side (sitters face +z)
    GX, GZ = 0.0, -21.0
    P([7.6, 0.28, 2.5], [GX, 1.84, GZ + 2.35], "#C98B55", noContact=True); P([7.6, 0.28, 1.3], [GX, 1.36, GZ], "#C98B55", **deco)
    for e in (-1, 1):
        P([0.4, 1.70, 1.7], [GX + e * 3.0, 0.85, GZ + 2.35], "#9C6A3E", **deco); P([0.4, 1.22, 0.9], [GX + e * 3.0, 0.61, GZ], "#9C6A3E", **deco)
    for i in range(9):                                             # a chequered runner
        P([0.42, 0.05, 2.6], [GX - 3.36 + 0.84 * i, 2.005, GZ + 2.35], "#F4F1E8", noShadow=True, **deco)
    # ---- trees in a ring, leaving the views to the toys free
    G1, G2 = ["#5DB04B", "#6CC057", "#4F9F45", "#7BCB62"], ["#8A5A3B", "#7C4F33"]

    def tree(x, z, k):
        h = 5.2 * k
        P([1.1 * k, h, 1.1 * k], [x, h / 2, z], G2[R.randrange(2)], shape="cylinder", noContact=True)
        g = R.randrange(4)
        for dx, dy, dz, d in ((0, 2.0, 0, 6.6), (2.1, 0.7, 0.6, 4.6), (-2.0, 0.9, 0.9, 4.8), (0.4, 0.8, -2.0, 4.6), (0.2, 4.3, 0.1, 4.4)):
            P([d * k, d * 0.86 * k, d * k], [x + dx * k, h + dy * k, z + dz * k], G1[(g + (d < 5)) % 4], shape="sphere", **deco)
    for x, z, k in ((-13, -17, 1.05), (12.5, -18, 1.1), (-30, -15, 1.2), (31, -16, 1.15), (-9, -34, 1.2), (9.5, -35, 1.1), (-20, -31, 1.25), (21, -32, 1.2), (-34, 3, 1.1), (34, 4, 1.2), (-31, 19, 1.2), (30, 20, 1.2),
                    (-14, 26, 1.1), (-3, 33, 1.25), (13, 30, 1.15), (21, 27, 1.1), (-22, 32, 1.2), (4, 40, 1.3), (33, -30, 1.3), (-33, -30, 1.2)):
        tree(x, z, k)
    # ---- flowers and grass
    for i in range(150):
        x, z = R.uniform(-28, 28), R.uniform(-30, 26)
        if math.hypot(x, z) < 3.6 or math.hypot(x - SX, z - SZ) < 2 or math.hypot(x - TX, z - TZ) < 5.4 or (abs(x) < 4.5 and abs(z - GZ - 1) < 3.2):
            continue
        if i % 3:
            P([0.14, 0.6, 0.14], [x, 0.26, z], "#4E9C3E", rotZ=round(R.uniform(-.3, .3), 2), noShadow=True, **deco); P([0.14, 0.45, 0.14], [x + 0.2, 0.2, z + 0.1], "#5FB04C", rotZ=round(R.uniform(-.4, .4), 2), noShadow=True, **deco)
        else:
            P([0.1, 0.6, 0.1], [x, 0.28, z], "#4E9C3E", noShadow=True, **deco); P([0.42, 0.24, 0.42], [x, 0.62, z], ["#FFFFFF", "#FFD84D", "#FF8FB0", "#B79BFF"][R.randrange(4)], shape="sphere", noShadow=True, **deco)
    # ---- hills all round
    for i in range(16):
        a = i * PI / 8 + 0.15; r = 78 + 10 * (i % 3)
        P([54, 26 + 7 * (i % 4), 54], [r * math.sin(a), -3, r * math.cos(a)], ("#79BF62", "#8CCB74", "#6DB359")[i % 3], shape="sphere", noShadow=True, **deco)
    A = {"seesaw": on, "tilt": tilt, "tramp": [TX, 1.64, TZ], "bench": [GX, 1.50, GZ], "table": [GX, 2.03, GZ + 2.35],
         "day": {"sky": ["#2F8AE0", "#CBEAFB"], "skyImage": "/assets/backgrounds/sky_day.jpg", "keyDir": [-0.5, -1.0, -0.55], "key": 1.25, "keyColor": "#FFF3DA", "ambient": 0.62, "ambientSky": "#EAF3FF", "ambientGround": "#B9CFA4", "fill": 0.32, "fillColor": "#F2F5FF",
                 "rimDir": [0.4, -0.4, 1], "rim": 0.3, "exposure": 1.05},
         "gold": {"sky": ["#E77474", "#FFCF8C"], "skyImage": "/assets/backgrounds/sky_gold.jpg", "keyDir": [0.16, -0.30, 1.0], "key": 2.3, "keyColor": "#FF9E45", "ambient": 0.46, "ambientSky": "#FFC08A", "ambientGround": "#8A5A48", "fill": 0.30, "fillColor": "#FFC79C",
                  "rimDir": [0.3, -0.3, 1], "rim": 1.0, "exposure": 1.15, "bloom": {"threshold": 0.8, "weight": 0.35}}}
    return out, A
