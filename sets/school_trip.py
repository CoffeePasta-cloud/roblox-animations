"""The way to school, the hard way: outdoor sets made with the models of tools/make_adventure_props.py.

climb(ox)  a rock wall high above a valley, climbed along x = ox (surface z = -0.10 y)      trail(ox)  a stony mountain trail down toward -x (y = 0.20 x)      summit(ox)  a mountain top (y 12) with the easy path far below behind it (z -20, y 0)
river(ox)  a wide river along x (water top y 0, flows toward +x), path on the far bank (z -17, y 1.0)      sky(ox)  the valley far below, clouds round y 0
school_gate(ox)  the gate seen from the street: sidewalk z -3.4..2.4 (y 0.3), gate line z -5, school behind
Each returns (props, A); A["light"] goes on the first shot there."""
import math
import random

PI = math.pi
M = lambda n: f"/assets/props/adv_{n}.glb"
SUN = {"key": 2.7, "keyColor": "#FFB27C", "ambient": 0.36, "ambientSky": "#AEBEF2", "ambientGround": "#C09468", "fill": 0.42, "fillColor": "#FFE2C4", "rim": 1.15, "rimColor": "#FFDDA6", "exposure": 1.0, "contrast": 1.28, "shadowDarkness": 0.24, "vignette": 2.0, "fog": [70, 420], "fogColor": "#FFDDB4"}   # golden hour: a low warm sun behind the scene, cool sky light, bright edges


def _kit(ox, seed):
    out, R = [], random.Random(seed)

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + (0 if kw.get("parent") else ox), 4), round(pos[1], 4), round(pos[2], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    def G(name, pos, s=1.0, yaw=None, **kw):                        # a model
        return P([1, 1, 1], pos, model=M(name), scale=round(s, 3), rotY=round(R.uniform(0, 6.28) if yaw is None else yaw, 3), noContact=True, **kw)
    return out, R, P, G


def _far(G, R, spots, **kw):
    for i, (x, y, z, s) in enumerate(spots):
        G(f"peak{i % 2}", [x, y, z], s, emissive=0.25, noShadow=True, **kw)


def _clouds(G, R, n, box, s=(2.5, 5), **kw):
    for i in range(n):
        G(f"cloud{i % 3}", [R.uniform(*box[0]), R.uniform(*box[1]), R.uniform(*box[2])], R.uniform(*s), R.uniform(-0.5, 0.5), emissive=0.55, noShadow=True, **kw)


def _fence(P, x0, x1, z, y, step=3.0, color="#F4EBD8"):
    n = int((x1 - x0) / step)
    for i in range(n + 1):
        P([0.32, 2.2, 0.32], [x0 + i * step, y + 1.0, z], color); P([0.42, 0.14, 0.42], [x0 + i * step, y + 2.16, z], "#FFFFFF", noShadow=True)
    for h in (0.8, 1.6):
        P([x1 - x0, 0.22, 0.16], [(x0 + x1) / 2, y + h, z], color)


def climb(ox=0.0):
    out, R, P, G = _kit(ox, 5)
    G("cliff", [0, 0, 0], 1, 0.0)
    G("valley", [60, -82, 70], 1, -0.6, emissive=0.15, noShadow=True)
    _far(G, R, [(175, -84, 28, 100), (230, -84, 62, 128), (165, -86, 96, 88), (250, -84, 0, 120), (140, -86, 150, 84), (235, -84, 125, 122)])
    _clouds(G, R, 6, ((45, 95), (-26, -10), (6, 70)), (2.6, 4.6)); _clouds(G, R, 5, ((130, 190), (34, 66), (0, 110)), (5, 9))
    for x, y, d, s in ((-3.6, -1.6, 0.7, 0.55), (-4.6, 5.0, 0.9, 0.7), (4.2, 1.0, 1.0, 0.6), (-3.2, 8.4, 0.6, 0.45), (3.4, -5.2, 0.6, 0.6)):
        G(f"rock{R.randrange(2)}", [x, y, -0.1 * y + d], s)
    for x, y, d in ((-3.3, 2.6, 0.9), (-5.4, 0.2, 1.4), (3.6, 4.2, 0.9), (-4.2, 7.0, 1.2), (3.1, -1.6, 0.8)):
        G("tuft", [x, y, -0.1 * y + d], 0.9)
    for y in range(-6, 12):                                          # little holds up the way he goes
        for s in (-1, 1):
            yy = y + (0.5 if s > 0 else 0); P([0.75, 0.3, 0.5], [s * 0.95 + 0.12 * math.sin(yy * 5), yy, -0.1 * yy + 0.24], ["#B5AB9D", "#9D948A"][y % 2], rotZ=0.2 * math.sin(yy * 3), rotY=0.2 * math.cos(yy * 7), noContact=True)
    for i, (x, y, z) in enumerate(((24, 5, 14), (30, 7.5, 18), (19, 9, 22))):
        G("gull", [x, y, z], 0.9, -1.2, rotZ=0.2 * (i - 1))
    return out, {"light": {**SUN, "keyDir": [-0.80, -0.50, -0.42], "rimDir": [-1.0, -0.35, -0.1]}, "surf": lambda y: -0.10 * y}


def summit(ox=0.0):
    """A mountain top (y 12, flat within 3.4 of the middle), and far below it the easy path everyone else takes (along x, z -20, y 0)."""
    out, R, P, G = _kit(ox, 8)
    G("summit", [0, 0, 0], 1, 0.0)
    _fence(P, -60, 60, -23.6, 0.05); _fence(P, -60, 60, -16.4, 0.05)
    for x in (-26, -9, 8, 25):                                       # lamp posts, a bench, a sign along the path
        P([0.3, 7.2, 0.3], [x, 3.6, -24.6], "#3E4A52"); P([0.9, 0.9, 0.9], [x, 7.5, -24.6], "#FFF6DA", shape="sphere"); P([0.8, 0.3, 0.8], [x, 0.2, -24.6], "#3E4A52", shape="cylinder")
    P([3.6, 0.24, 1.2], [-3.6, 1.5, -25.4], "#A8754A"); P([3.6, 0.9, 0.18], [-3.6, 2.5, -26.0], "#A8754A"); P([0.24, 1.6, 1.0], [-5.1, 0.8, -25.4], "#4A4A4E"); P([0.24, 1.6, 1.0], [-2.1, 0.8, -25.4], "#4A4A4E")
    P([0.35, 4.6, 0.35], [13.6, 2.3, -25.0], "#7A5638"); P([3.4, 0.9, 0.2], [13.9, 4.0, -24.75], "#E9D3A6", rotZ=0.04); P([3.0, 0.9, 0.2], [13.3, 2.9, -24.75], "#E9D3A6", rotZ=-0.05)
    for i in range(46):
        x, z = -62 + 2.75 * i + R.uniform(-1, 1), R.uniform(-76, -31); G(R.choice(["tree0", "tree1", "pine0", "pine1", "tree0"]), [x, -0.3 + max(0, -z - 58) * 0.3, z], R.uniform(0.7, 1.1))
    for i in range(34):
        G("bush", [R.uniform(-40, 40), 0.2, R.uniform(-30, -26.5)], R.uniform(0.7, 1.2))
    for i in range(26):
        x = R.uniform(-30, 30); G("flowers", [x, 0.05, R.uniform(-15.4, -13.5)], R.uniform(0.9, 1.4)); G("flowers", [R.uniform(-30, 30), 0.2, R.uniform(-32, -26)], R.uniform(0.9, 1.4)); G("tuft", [x + 1.6, 0, R.uniform(-15.6, -13.0)], R.uniform(1.0, 1.5))
    for x, y, z, s, k in ((-4.6, 10.8, -1.6, 0.75, 1), (4.4, 10.6, -1.0, 0.7, 0), (-3.6, 11.0, 3.2, 0.5, 2), (5.0, 10.6, 2.4, 0.6, 1)):
        G(f"rock{k}", [x, y, z], s)
    for x, z in ((-3.1, -1.5), (2.9, -1.9), (-2.6, 2.2), (3.2, 1.4)):
        G("tuft", [x, 11.95, z], 0.8)
    P([0.16, 4.4, 0.16], [3.5, 14.0, -1.6], "#7A5638"); P([1.9, 1.15, 0.06], [4.5, 15.5, -1.6], "#E2584A", rotY=0.25, noContact=True)       # a little flag on the top
    _far(G, R, [(-60, -6, -210, 95), (10, -8, -235, 125), (75, -6, -215, 90)])
    return out, {"light": {**SUN, "keyDir": [-0.80, -0.46, 0.22], "rimDir": [-0.5, -0.5, 0.8], "fog": [30, 200]}, "top": 12.0}


def trail(ox=0.0):
    """A trail down a mountain side (toward -x, y = 0.20 x), open sky and far peaks behind it: somewhere to be chased by a boulder."""
    out, R, P, G = _kit(ox, 14); g = lambda x: 0.20 * x
    G("trail", [0, 0, 0], 1, 0.0)
    for i in range(30):
        x, s = R.uniform(-45, 60), R.choice((-1, 1)); z = s * R.uniform(5.6, 8.6); G(R.choice(("tuft", "tuft", "flowers")), [x, g(x) + 0.45, z], R.uniform(0.9, 1.5))
    for i in range(18):
        x = -40 + 5.6 * i + R.uniform(-1.5, 1.5); G(f"rock{i % 3}", [x, g(x) + 0.1, -7.6 + R.uniform(-1.2, .6)], R.uniform(0.6, 1.25))
    for x, z, s in ((-24, 7.5, 0.8), (22, 8.2, 1.1), (34, 7.6, 0.9)):
        G("rock1", [x, g(x) + 0.2, z], s)
    for i in range(15):
        x = -50 + 8.0 * i + R.uniform(-2, 2); z = R.uniform(-17, -11); G(f"pine{i % 2}", [x, g(x) - 0.6 - max(0, -z - 11) * 0.35, z], R.uniform(0.7, 1.15))
    _far(G, R, [(-60, -45, -190, 105), (20, -40, -230, 130), (95, -35, -200, 115), (165, -30, -170, 125), (-130, -45, -150, 100)])
    _clouds(G, R, 9, ((-120, 160), (28, 70), (-190, -120)), (5, 9))
    return out, {"light": {**SUN, "keyDir": [-0.70, -0.44, 0.45], "rimDir": [-0.5, -0.4, 0.8], "fog": [60, 330]}, "ground": g}


def river(ox=0.0, flow=6.0):
    out, R, P, G = _kit(ox, 9)
    G("riverbank", [0, 0, 0], 1, 0.0)
    P([176, 2.4, 27], [0, -1.22, 0], "#2E8FC4", water=True, rings=False, flow=flow, chop=1.5, alpha=0.93)
    _fence(P, -72, 72, -14.2, 1.0)
    for i in range(34):
        x, z = -70 + 4.2 * i + R.uniform(-1, 1), R.uniform(-42, -24.5); G(R.choice(["tree0", "tree1", "pine0", "pine1", "tree0"]), [x, 0.8 + max(0, -z - 34) * 0.2, z], R.uniform(0.85, 1.2), noShadow=z < -34)
    for i in range(20):
        G("bush", [R.uniform(-50, 50), 1.1, R.uniform(-24, -21)], R.uniform(0.8, 1.3)); G("reeds", [R.uniform(-50, 50), 0.2, -11.2 + R.uniform(-.4, .4)], R.uniform(0.8, 1.2))
    for i in range(11):
        G(f"rock{i % 3}", [-48 + 9.2 * i + R.uniform(-2, 2), -0.2, -10.4 + R.uniform(-.6, .5)], R.uniform(0.6, 1.0)); G("flowers", [-46 + 9.2 * i, 1.0, -19.8], 1.1)
    for x in (-26, -6, 14, 34):
        P([0.3, 7.2, 0.3], [x, 4.6, -21.8], "#3E4A52"); P([0.9, 0.9, 0.9], [x, 8.5, -21.8], "#FFF6DA", shape="sphere")
    _far(G, R, [(-150, -6, -140, 110), (-95, -8, -185, 130), (-20, -6, -200, 105), (50, -8, -190, 125), (-200, -8, -80, 120)])
    _clouds(G, R, 9, ((-170, 60), (50, 90), (-190, -110)), (5, 9))
    return out, {"light": {**SUN, "keyDir": [-0.80, -0.46, 0.20], "rimDir": [-0.5, -0.4, 0.8]}}


def sky(ox=0.0, y0=-88.0):
    out, R, P, G = _kit(ox, 12)
    G("valley", [0, y0, 40], 1, 0.0, emissive=0.15, noShadow=True); G("school", [38, y0 + 2.5, 128], 0.62, PI, noShadow=True)
    _far(G, R, [(-120, y0, 215, 105), (-50, y0 - 6, 250, 135), (35, y0 - 6, 255, 110), (110, y0, 225, 125), (-190, y0, 140, 120), (185, y0, 130, 120), (-200, y0, 20, 125), (200, y0, 10, 110), (-170, y0, -90, 130), (-90, y0, -190, 115), (0, y0 - 4, -215, 135), (90, y0, -195, 120), (170, y0, -110, 125)])
    for x, y, z, s in ((-15, -7, 6, 1.5), (13, -10, 22, 1.7), (-24, 5, 34, 2.6), (24, 7, 44, 3.0), (-11, -16, 40, 2.0), (17, 2, -12, 1.8), (-22, 3, -22, 2.4), (9, -13, -26, 2.2), (-34, 12, -48, 3.6), (30, 14, -56, 4.0), (-6, -20, -60, 3.0)):
        G(f"cloud{R.randrange(3)}", [x, y, z], s, R.uniform(-.4, .4), emissive=0.55, noShadow=True)
    _clouds(G, R, 12, ((-130, 130), (10, 46), (-170, -70)), (5, 9)); _clouds(G, R, 7, ((-120, 120), (10, 40), (90, 180)), (5, 9))
    return out, {"light": {**SUN, "keyDir": [0.75, -0.45, 0.10], "rimDir": [0.5, -0.4, 0.8], "fog": [120, 520]}}


def school_gate(ox=0.0):
    out, R, P, G = _kit(ox, 21)
    P([200, 0.4, 130], [0, -0.23, -50], "#84BE55", floor=True, noShadow=True)
    P([198, 0.4, 14.6], [0, -0.17, 9.7], "#5B6067", floor=True, noShadow=True); P([200, 0.4, 26], [0, -0.20, 30], "#84BE55", floor=True, noShadow=True)
    P([196, 0.6, 5.8], [0, 0.0, -0.5], "#C2BAAB", floor=True, noShadow=True); P([194, 0.52, 0.5], [0, 0.0, 2.62], "#B8B1A4", noShadow=True)
    for i in range(48):
        P([0.07, 0.06, 5.7], [-70 + 3 * i, 0.305, -0.5], "#A79F90", noShadow=True, noCollide=True)
    for i in range(20):
        P([3.0, 0.05, 0.28], [-60 + 6.4 * i, 0.055, 9.7], "#F3EFE4", noShadow=True, noCollide=True)
    P([8.4, 0.62, 36], [0, 0.0, -22.4], "#E3D2B4", floor=True, noShadow=True)
    for i in range(11):
        P([8.3, 0.05, 0.08], [0, 0.325, -6 - 3.2 * i], "#CDB995", noShadow=True, noCollide=True)
    Z = -5.0; BR, BR2, CAP = "#C97B5E", "#BC6E53", "#F3E7D0"
    for s in (-1, 1):                                                # wall, pillars, hedge behind, flower beds in front
        P([42, 3.8, 0.9], [s * 27.4, 1.7, Z], BR); P([42.2, 0.4, 1.3], [s * 27.4, 3.8, Z], CAP); P([42.1, 1.0, 1.1], [s * 27.4, 0.35, Z], BR2)
        for i in range(5):
            x = s * (6.0 + 9.6 * i); big = i == 0; w, h = (1.9, 8.6) if big else (1.4, 4.8)
            P([w, h + 0.3, w], [x, h / 2 - 0.15, Z], BR2); P([w + 0.5, 0.5, w + 0.5], [x, h + 0.25, Z], CAP); P([w + 0.3, 1.15, w + 0.3], [x, 0.325, Z], CAP); P([1.2 if big else 0.9] * 3, [x, h + (1.05 if big else 0.9), Z], "#FFF2CC" if big else CAP, shape="sphere")
            if i < 4:
                P([7.0, 0.7, 1.1], [x + s * 4.8, 0.55, Z + 1.15], "#8A5E3C")
                for k in range(3):
                    G("flowers", [x + s * (2.7 + 2.1 * k), 0.85, Z + 1.2], 0.9, noShadow=True)
        for i in range(13):
            G("bush", [s * (8.5 + 3.1 * i), 1.8, Z - 2.4], 1.45)
        P([1.3, 4.7, 2.7], [s * 6.0, 2.2, -2.95], BR); P([1.62, 0.36, 2.74], [s * 6.0, 4.7, -2.94], CAP); P([1.5, 0.95, 2.85], [s * 6.0, 0.30, -2.95], BR2)       # wing wall, out to z -1.6: somewhere to lean on
        # iron gate, swung open inward
        gx = s * 5.0; a = s * 1.2
        for k in range(8):
            d = 0.35 + 0.55 * k; P([0.14, 6.2, 0.14], [gx - s * d * math.cos(a * s), 3.5, Z - d * math.sin(a * s)], "#2F3A40", rotY=a)
            P([0.26, 0.5, 0.26], [gx - s * d * math.cos(a * s), 6.8, Z - d * math.sin(a * s)], "#C9A24E", rotY=a, noShadow=True)
        for y in (1.0, 5.6):
            P([4.5, 0.24, 0.2], [gx - s * 2.25 * math.cos(a * s), y, Z - 2.25 * math.sin(a * s)], "#2F3A40", rotY=a)
        for i, (x, z) in enumerate(((13, -13), (23, -16), (33, -13), (44, -17), (17, -27), (30, -29))):
            G(f"tree{i % 2}", [s * x, 0, z], R.uniform(1.05, 1.3))
        lx = 21.0 if s < 0 else 24.6
        P([0.34, 9.4, 0.34], [s * lx, 4.8, 2.1], "#3E4A52"); P([0.24, 0.24, 1.9], [s * lx, 9.3, 1.3], "#3E4A52"); P([0.7, 0.35, 1.2], [s * lx, 9.2, 0.5], "#FFF6DA"); P([0.8, 0.8, 0.8], [s * lx, 0.6, 2.1], "#3E4A52", shape="cylinder")
    # the arch with the name
    P([13.9, 2.4, 0.7], [0, 10.4, Z], "#2F5D7C"); P([14.5, 0.36, 1.0], [0, 11.75, Z], CAP); P([14.3, 0.3, 0.9], [0, 9.1, Z], CAP); P([12.6, 0.1, 1.9], [0, 10.42, Z + 0.33], "#2F5D7C", image="/shorts/dad-school/sign.png", rotX=PI / 2, noShadow=True)
    G("school", [0, 0, -44], 1, 0.0)
    P([0.36, 26, 0.36], [-13, 13, -30], "#D8D4C8", shape="cylinder"); P([0.7, 0.7, 0.7], [-13, 26.2, -30], "#C9A24E", shape="sphere")
    for k in range(4):
        P([1.5, 3.4, 0.10], [-12.0 + 1.45 * k, 24 - 0.12 * k, -30 + 0.28 * math.sin(k * 1.4)], ["#E2584A", "#F6EBD2"][k % 2], rotY=0.4 * math.cos(k * 1.4), noShadow=True)
    # street things on the right: bicycles, a notice board; on the left: a letter box, a bench, a hydrant, a bus stop
    for i, x in enumerate((13.2, 16.0)):
        G("bicycle", [x, 0.3, -3.35], 0.95, 0.12)
    P([4.4, 3.0, 0.24], [24.0, 4.0, -3.2], "#7A5638"); P([4.0, 2.6, 0.1], [24.0, 4.0, -3.02], "#D9B98A"); P([0.28, 5.4, 0.28], [21.7, 2.7, -3.3], "#5E4029"); P([0.28, 5.4, 0.28], [26.3, 2.7, -3.3], "#5E4029")
    for i, c in enumerate(("#FFFFFF", "#F2C46A", "#8DB7D9", "#EE8E86")):
        P([0.8, 1.05, 0.06], [22.7 + 0.88 * i, 4.1 + 0.25 * (i % 2), -2.93], c, rotZ=0.06 * (i - 1.5), noShadow=True)
    P([1.3, 2.6, 1.1], [-13.4, 1.9, -2.9], "#C8402F"); P([1.5, 0.3, 1.3], [-13.4, 3.35, -2.9], "#A83324"); P([0.9, 0.12, 0.1], [-13.4, 2.8, -2.32], "#1F1A18"); P([0.4, 0.6, 0.4], [-13.4, 0.5, -2.9], "#2F3A40")
    P([4.6, 0.24, 1.3], [-19.6, 1.8, -2.7], "#A8754A"); P([4.6, 1.0, 0.18], [-19.6, 2.8, -3.35], "#A8754A")
    for s in (-1, 1):
        P([0.24, 3.0, 0.24], [-19.6 + s * 2.0, 1.8, -3.5], "#3E4A52"); P([0.24, 1.6, 0.24], [-19.6 + s * 2.0, 1.0, -2.3], "#3E4A52")
    P([0.8, 1.6, 0.8], [-9.6, 1.1, 1.6], "#E0A52F", shape="cylinder"); P([0.7, 0.6, 0.7], [-9.6, 1.95, 1.6], "#E0A52F", shape="sphere"); P([1.3, 0.36, 0.36], [-9.6, 1.35, 1.6], "#C98F22")
    _far(G, R, [(-150, -8, -185, 105), (-80, -8, -210, 120), (90, -8, -205, 110), (155, -8, -180, 120)])
    _clouds(G, R, 9, ((-110, 110), (44, 84), (-190, -110)), (5, 9))
    return out, {"light": {**SUN, "keyDir": [-0.75, -0.50, 0.10], "rimDir": [-0.6, -0.4, 0.8], "fog": [90, 460]}, "walk_y": 0.3}
