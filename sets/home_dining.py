"""Home at golden hour: a small hallway that opens into the dining room, dinner on the table. `from sets.home_dining import home_dining`

home_dining(ox) -> (props, A). The room is shorts/dining-room's (x -16..16, z -13..13, table round (-1, 0.5), lit evenly, no sun on the floor);
the hallway runs along z 13.6..HZ (x HX0..HX1) and opens into it through a wide doorway. Someone coming home walks along -z.
A["light"] = the shot light, A["lights"] = lamps, A["seat"] = (x, y, z, yaw) for whoever sits at the near end of the table."""
import importlib.util
import math
import os

PI = math.pi
HX0, HX1, HZ, HH = -8.9, -0.9, 31.0, 10.6                 # hallway: sides, far end, ceiling
DX0, DX1, DH = -8.7, -1.1, 9.0                            # doorway into the dining room

_s = importlib.util.spec_from_file_location("dining_room_set", os.path.join(os.path.dirname(__file__), "..", "shorts", "dining-room", "build_script.py"))
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)

T = 3.27                                                 # table top
PLATE = (-4.7, -0.55)                                    # where the plate of chicken stands


def home_dining(ox=400.0):
    from sets.long_bedroom import even_light
    out = [p for p in _m.dining_room(ox=ox, idp="home_", toys=False, front=False)
           if not {p.get("id"), p.get("parent")} & {"home_c1", "home_c4", "home_c5"}]            # no chairs on the near side (they hide the food) nor where mom stands
    for p in out:
        if p.get("id") == "home_c6":
            p["pos"][0] -= 0.8                                    # the end chair a bit back, so her knees clear the table
        if p.get("id") == "home_c2":
            p["pos"][2] = -3.97                                    # dad's too

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + ox, 4), round(pos[1], 4), round(pos[2], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p
    deco = dict(noShadow=True, noCollide=True)
    WALL, WALL2, TRIM = "#CFA27E", "#DDB48F", "#8A5A40"
    # ---------------------------------------------------------------- the wall between, with the doorway
    zc = 13.3
    P([DX0 + 16, 13, 0.6], [(-16 + DX0) / 2, 6.5, zc], WALL); P([16 - DX1, 13, 0.6], [(16 + DX1) / 2, 6.5, zc], WALL); P([DX1 - DX0, 13 - DH, 0.58], [(DX0 + DX1) / 2, (13 + DH) / 2, zc], WALL)
    for x, s in ((DX0, 1), (DX1, -1)):
        P([0.5, DH + 0.02, 0.84], [x - s * 0.15, (DH + 0.02) / 2, zc], TRIM)
    P([DX1 - DX0 + 1.0, 0.55, 0.92], [(DX0 + DX1) / 2, DH + 0.2, zc], TRIM)
    # ---------------------------------------------------------------- hallway: boards, walls, ceiling
    W, L, xm = HX1 - HX0, HZ - 13.6, (HX0 + HX1) / 2; zm = 13.6 + L / 2
    P([W + 1, 0.4, L + 0.6], [xm, -0.2, zm - 0.3], "#7A5236", floor=True, noShadow=True)
    for i in range(8):
        P([W / 8 - 0.06, 0.1, L], [HX0 + (i + 0.5) * W / 8, 0.05, zm], ("#A9764A", "#B07E52", "#A26F45")[i % 3], floor=True, noShadow=True)
    for x, c, s in ((HX0, WALL2, -1), (HX1, WALL2, 1)):
        P([0.5, HH, L], [x + s * 0.25, HH / 2, zm], c)
        P([0.12, 0.6, L - 0.1], [x - s * 0.06, 0.39, zm], TRIM, **deco); P([0.1, 0.2, L - 0.1], [x - s * 0.05, 3.6, zm], TRIM, **deco)
    P([W + 1, 0.4, L], [xm, HH + 0.2, zm], "#D6BC9F", flat=True, noShadow=True)
    P([1.9, 0.22, 1.9], [xm, HH - 0.11, 24.5], None, shape="cylinder", glow="#FFDDA6", **deco)
    # pictures on both walls, coat hooks with a school bag, shoes by the wall
    for x, s, items in ((HX0, 1, ((16.4, 2.2, 1.7, "#6FA3B8", "#F2D28B"), (19.4, 1.7, 2.2, "#D98B5F", "#7C4B3A"), (22.2, 2.0, 1.6, "#8FB07A", "#F4E7C6"))), (HX1, -1, ((15.9, 1.7, 2.2, "#E3B15B", "#8A4B58"),))):
        for z, w, h, c1, c2 in items:
            P([0.14, h + 0.3, w + 0.3], [x + s * 0.07, 6.2, z], "#5B4030", **deco); P([0.1, h, w], [x + s * 0.13, 6.2, z], c1, **deco); P([0.1, h * 0.42, w * 0.96], [x + s * 0.18, 6.2 - h * 0.27, z], c2, **deco)
    P([0.16, 0.5, 4.2], [HX1 - 0.08, 6.4, 20.4], "#6B4A33", **deco)
    for i, (c, h) in enumerate((("#23345E", 2.6), ("#C9A15B", 2.2), (None, 0), ("#7C6BB0", 1.8))):
        z = 18.9 + i
        P([0.36, 0.12, 0.12], [HX1 - 0.3, 6.35, z], "#C9A24E", **deco)
        if c:
            P([0.34, h, 0.86], [HX1 - 0.28, 6.25 - h / 2, z], c, noCollide=True)
    for i, c in enumerate(("#E9E4DA", "#C4453A", "#3C4A63")):
        for k in (0, 1):
            P([1.0, 0.34, 0.4], [HX0 + 0.75, 0.26, 21.4 + i * 1.25 + k * 0.5], c, noCollide=True)
    # ---------------------------------------------------------------- dinner: a heap of fried chicken, spaghetti with meatballs, rice, juice
    fx, fz = PLATE; n0 = len(out)
    P([2.4, 0.12, 2.0], [fx, T + 0.06, fz], "#F7F3EA", shape="cylinder", noCollide=True)
    R = __import__("random").Random(3)
    for lvl, (n, r) in enumerate(((7, 0.78), (4, 0.42))):
        for k in range(n):
            a = 2 * PI * k / n + lvl * 0.5; x, z, y = fx + 1.05 * r * math.cos(a), fz + 0.85 * r * math.sin(a), T + 0.32 + lvl * 0.36
            P([0.72, 0.52, 0.56], [x, y, z], ("#B4621F", "#C27428", "#A5561B")[(k + lvl) % 3], shape="sphere", rotY=round(R.uniform(0, 3), 2), noCollide=True)
            if (k + lvl) % 2 == 0:
                P([0.13, 0.62, 0.13], [x + 0.36 * math.cos(a), y + 0.2, z + 0.36 * math.sin(a)], "#F6EBD6", shape="cylinder", rotZ=round(-0.9 * math.cos(a), 3), rotX=round(0.9 * math.sin(a), 3), noCollide=True)
                P([0.24, 0.2, 0.24], [x + 0.60 * math.cos(a), y + 0.4, z + 0.60 * math.sin(a)], "#F6EBD6", shape="sphere", noCollide=True)
    for p in out[n0:]:
        p["plate"] = p["noContact"] = True                                         # the plate mom puts down: the scene moves these with her hands
    sx, sz = -1.3, 0.75
    P([2.1, 0.4, 2.1], [sx, T + 0.2, sz], "#5C86A6", shape="cylinder", noCollide=True); P([1.8, 0.95, 1.8], [sx, T + 0.42, sz], "#EBC163", shape="sphere", noCollide=True); P([1.2, 0.5, 1.2], [sx, T + 0.74, sz], "#B8321F", shape="sphere", noCollide=True)
    for a in range(5):
        P([0.36, 0.36, 0.36], [sx + 0.42 * math.cos(a * 1.256), T + 0.95, sz + 0.42 * math.sin(a * 1.256)], "#6E3820", shape="sphere", noCollide=True)
    for x, z in ((-5.6, 1.35), (-3.2, 1.5)):                                                                 # rice bowls
        P([0.95, 0.45, 0.95], [x, T + 0.26, z], "#C4453A", shape="cylinder", noCollide=True); P([0.85, 0.6, 0.85], [x, T + 0.5, z], "#FFFDF6", shape="sphere", noCollide=True)
    for x, z in ((-4.3, 1.5), (0.4, -0.2)):
        P([0.4, 0.8, 0.4], [x, T + 0.42, z], "#F39A2B", shape="cylinder", noCollide=True)
    # steam: soft wisps going up from the chicken and the pasta
    for i in range(12):
        bx, bz = ((fx, fz), (sx, sz))[i % 2]; x0, per, ph, v = bx + R.uniform(-.6, .6), 1.8, R.uniform(0, 1.8), []
        for k in range(int(12 * 20)):
            u = ((k / 20 + ph) % per) / per; v += [round(x0 + ox + 0.18 * math.sin(6 * u + ph * 3), 3), round(T + 1.2 + 2.6 * u, 3), round(bz + 0.12 * math.cos(5 * u), 3), 0, 0, 0, 1]
        out.append({"size": [0.32, 0.75, 0.32], "pos": v[:3], "shape": "sphere", "color": "#FFFFFF", "alpha": 0.13, "noContact": True, **deco, "bake": {"t0": 0, "fps": 20, "v": v}})
    A = {"seat": (ox - 8.28, 1.675, 0.5, PI / 2), "x": ox, "dad": (ox - 1.0, 1.675, -3.88, 0.0), "mom": (ox + PLATE[0], 0.19, -2.95, 0.0),
         "light": {"keyDir": [0.10, -1.0, -0.22], "key": 0.80, "keyColor": "#FFD2A0", "ambient": 0.62, "ambientSky": "#E6CDB2", "ambientGround": "#A07F62", "fill": 0.24, "fillColor": "#FFE3CB",
                   "rimDir": [0.2, -0.4, 0.9], "rim": 0.22, "exposure": 0.90, "shadowDarkness": 0.35},
         "lights": [{"pos": [ox + xm, 8.8, 18.5], "color": "#FFCF94", "intensity": 0.22, "range": 15}, {"pos": [ox - 1, 8.2, 0], "color": "#FFC98A", "intensity": 0.28, "range": 16}]}
    return even_light(out), A
