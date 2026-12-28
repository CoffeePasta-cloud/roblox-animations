"""Cosy family living room (evening, Christmas tree). `from sets.living_room import living_room`

living_room(ox=0) -> (props, A). Room x -14..14, z -11 (TV wall) .. 11, floor y 0, ceiling 12; A holds the anchors:
"armchair" (seat position for a sitting character: pos + yaw), "lights" (point lights), "light" (the key light for shots here).
Sofa at z 4.8 facing the TV, granny's armchair with a side table (vase) and her wool on the left, Christmas tree in the right corner by the TV."""
import math

PI = math.pi


def living_room(ox=0.0, hall=None):
    """hall=(x0, x1): a doorway there in the TV wall, with a hallway behind it (z -11.6..-27); the TV moves over to the left. A["lights"] gets a lamp for it."""
    out = []

    def L(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + ox, 4), round(pos[1], 4), round(pos[2], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    X0, X1, Z0, Z1, H, T = -14.0, 14.0, -11.0, 11.0, 12.0, 0.6
    WALL, WALL2, CEIL, WHITE, SK = "#E2C6AE", "#D8B99C", "#F6F0E4", "#F6F5F0", "#CDBFAA"
    PLANK = ["#A9764A", "#9F6E43", "#A57249"]
    pw = 1.6
    for i in range(int(round((Z1 - Z0) / pw)) + 1):
        z0 = Z0 + pw * i
        if z0 >= Z1:
            break
        w = min(pw, Z1 - z0); L([X1 - X0, 0.4, w - 0.05], [0, -0.2, z0 + w / 2], PLANK[i % 3], floor=True, noShadow=True)
    L([X1 - X0, 0.3, Z1 - Z0], [0, -0.55, 0], "#5A3E28", floor=True, noShadow=True)
    L([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True)
    L([3.0, 0.2, 3.0], [0, H - 0.1, 0], None, shape="cylinder", glow="#FFF4DE")
    L([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], WALL)
    if hall:
        D0, D1, DH = hall[0], hall[1], 8.4
        L([D0 - X0, H, T], [(X0 + D0) / 2, H / 2, Z0 - T / 2], WALL2); L([X1 - D1, H, T], [(X1 + D1) / 2, H / 2, Z0 - T / 2], WALL2); L([D1 - D0, H - DH, T - 0.04], [(D0 + D1) / 2, (H + DH) / 2, Z0 - T / 2], WALL2)
        for x, s in ((D0, 1), (D1, -1)):
            L([0.5, DH + 0.02, T + 0.26], [x - s * 0.15, (DH + 0.02) / 2 + 0.01, Z0 - T / 2], "#8A5A40")
        L([D1 - D0 + 1.0, 0.55, T + 0.34], [(D0 + D1) / 2, DH + 0.2, Z0 - T / 2], "#8A5A40")
        HA0, HA1, HZ, HH = D0 - 0.6, D1 + 0.6, Z0 - T - 15.4, 10.0; W, LL, xm, zm = HA1 - HA0, 15.4, (HA0 + HA1) / 2, Z0 - T - 7.7       # the hallway: boards, walls, ceiling, a door at the far end
        L([W + 1, 0.4, LL + T - 0.1], [xm, -0.31, zm + T / 2 - 0.05], "#7A5236", floor=True, noShadow=True)
        for i in range(6):
            L([W / 6 - 0.06, 0.1, LL + T], [HA0 + (i + 0.5) * W / 6, -0.05, zm + T / 2], ("#A9764A", "#B07E52", "#A26F45")[i % 3], floor=True, noShadow=True)
        deco = dict(noShadow=True, noCollide=True)
        for x, s in ((HA0, -1), (HA1, 1)):
            L([0.5, HH, LL], [x + s * 0.25, HH / 2, zm], "#DDB48F"); L([0.12, 0.6, LL - 0.1], [x - s * 0.06, 0.34, zm], "#8A5A40", **deco); L([0.1, 0.2, LL - 0.1], [x - s * 0.05, 3.6, zm], "#8A5A40", **deco)
        L([W + 1, 0.4, LL], [xm, HH + 0.2, zm], "#D6BC9F", flat=True, noShadow=True); L([W + 1.04, HH + 0.2, 0.5], [xm, HH / 2, HZ - 0.25], "#CFA27E")
        L([4.7, 7.8, 0.2], [xm, 4.0, HZ + 0.1], "#8A5A40", **deco); L([4.0, 7.5, 0.2], [xm, 3.78, HZ + 0.2], "#F3ECDD", **deco); L([0.34, 0.34, 0.34], [xm + 1.5, 3.7, HZ + 0.45], "#D9B36A", shape="sphere", **deco)
        for y, h in ((5.6, 2.9), (2.0, 2.7)):
            L([3.0, h, 0.1], [xm, y, HZ + 0.29], "#E2D8C4", **deco)
        for x, s, items in ((HA0, 1, ((-15.0, 2.0, 1.6, "#6FA3B8", "#F2D28B"), (-19.0, 1.7, 2.2, "#D98B5F", "#7C4B3A"))), (HA1, -1, ((-14.6, 1.7, 2.2, "#E3B15B", "#8A4B58"), (-18.2, 2.0, 1.6, "#8FB07A", "#F4E7C6")))):
            for z, w, h, c1, c2 in items:
                L([0.14, h + 0.3, w + 0.3], [x + s * 0.07, 6.0, z], "#5B4030", **deco); L([0.1, h, w], [x + s * 0.13, 6.0, z], c1, **deco); L([0.1, h * 0.42, w * 0.96], [x + s * 0.18, 6.0 - h * 0.27, z], c2, **deco)
        L([1.6, 0.2, 1.6], [xm, HH - 0.1, zm], None, shape="cylinder", glow="#FFDDA6", **deco)
    else:
        L([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], WALL2)
    L([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], WALL2)
    # left wall with a window z -7..-1.5, y 3.5..9 (dusk outside)
    WZ0, WZ1, WY0, WY1 = -7.0, -1.5, 3.5, 9.0
    L([T, H, WZ0 - Z0 + T], [X0 - T / 2, H / 2, (Z0 - T + WZ0) / 2], WALL)
    L([T, H, Z1 + T - WZ1], [X0 - T / 2, H / 2, (WZ1 + Z1 + T) / 2], WALL)
    L([T, WY0, WZ1 - WZ0], [X0 - T / 2, WY0 / 2, (WZ0 + WZ1) / 2], WALL)
    L([T, H - WY1, WZ1 - WZ0], [X0 - T / 2, (H + WY1) / 2, (WZ0 + WZ1) / 2], WALL)
    WCZ, WCY = (WZ0 + WZ1) / 2, (WY0 + WY1) / 2
    L([0.8, 0.36, WZ1 - WZ0 + 0.5], [X0 + 0.1, WY0 - 0.1, WCZ], WHITE)
    L([0.16, 0.18, WZ1 - WZ0 - 0.4], [X0 - 0.27, WCY, WCZ], WHITE); L([0.28, WY1 - WY0 - 0.2, 0.18], [X0 - 0.27, WCY, WCZ], WHITE)
    L([0.06, WY1 - WY0 - 0.3, WZ1 - WZ0 - 0.3], [X0 - 0.5, WCY, WCZ], "#DDEEF7", alpha=0.15)
    L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#3A4675", flat=True, noShadow=True)
    for k in range(4):
        for z0 in (WZ0 - 1.4, WZ1 + 0.1):
            L([0.06, WY1 - WY0 + 3.0, 0.42], [X0 + (0.45 if k % 2 else 0.6), WCY - 0.5, z0 + 0.33 * k], "#A33B45", rotY=0.3 if k % 2 else -0.3)
    L([0.14, 0.14, WZ1 - WZ0 + 3.2], [X0 + 0.7, WY1 + 0.7, WCZ], "#6B4A33")
    for a, b in (((X0 + 0.02, hall[0] - 0.4), (hall[1] + 0.4, X1 - 0.02)) if hall else ((X0 + 0.02, X1 - 0.02),)):
        L([b - a, 0.5, 0.14], [(a + b) / 2, 0.35, Z0 + 0.07], SK)
    L([0.14, 0.5, Z1 - Z0 - 0.3], [X1 - 0.07, 0.36, 0], SK)
    L([X1 - X0 - 0.36, 0.5, 0.14], [0, 0.37, Z1 - 0.07], SK); L([0.14, 0.5, Z1 - Z0 - 0.4], [X0 + 0.07, 0.38, 0], SK)

    def frame(x, y, w, h, col, z=None, side=None, inner="#F4EFE3"):   # a picture on the back/front wall (z) or the left/right wall (side)
        if z is not None:
            s = 1 if z < 0 else -1
            L([w, h, 0.14], [x, y, z + s * 0.07], "#6B4A33"); L([w - 0.3, h - 0.3, 0.08], [x, y, z + s * 0.16], inner); L([w - 0.7, h - 0.7, 0.06], [x, y, z + s * 0.23], col)
        else:
            s = 1 if side < 0 else -1; X = X0 if side < 0 else X1
            L([0.14, h, w], [X + s * 0.07, y, x], "#6B4A33"); L([0.08, h - 0.3, w - 0.3], [X + s * 0.16, y, x], inner); L([0.06, h - 0.7, w - 0.7], [X + s * 0.23, y, x], col)

    # TV wall
    TV = hall[0] - 4.6 if hall else -2.6; k = 0.9 if hall else 1.0
    L([9.0 * k, 2.0, 2.2], [TV, 1.0, Z0 + 1.1], "#6E4A30")
    for i in range(3):
        L([2.6 * k, 1.4, 0.06], [TV + 2.9 * k * (i - 1), 1.0, Z0 + 2.23], "#7E5838"); L([0.5, 0.12, 0.1], [TV + 2.9 * k * (i - 1), 1.4, Z0 + 2.3], "#D9B36A")
    L([7.4, 4.2, 0.35], [TV, 5.0, Z0 + 0.2], "#151517"); L([6.9, 3.75, 0.06], [TV, 5.0, Z0 + 0.41], None, glow="#4E7FB8", id="tv")
    frame(3.4, 7.0, 2.2, 2.6, "#B98B6A", z=Z0); frame(5.7, 7.9, 1.7, 1.7, "#7FA7C9", z=Z0)
    # front wall behind the sofa: pictures and a shelf
    frame(-2.2, 8.0, 3.2, 2.4, "#C98A5A", z=Z1); frame(1.4, 7.7, 2.0, 2.6, "#7E9C78", z=Z1); frame(9.6, 7.6, 2.4, 2.8, "#C27A6A", z=Z1)
    # right wall: bookcase and door
    L([0.5, 7.8, 4.6], [X1 - 0.25, 3.9, 6.6], WHITE); L([0.56, 7.3, 4.0], [X1 - 0.3, 3.75, 6.6], "#B98E5C"); L([0.2, 0.3, 0.3], [X1 - 0.68, 3.7, 5.0], "#D9B36A")
    BZ = -2.4
    L([1.7, 8.4, 0.2], [X1 - 0.95, 4.2, BZ - 2.4], "#7A5636"); L([1.7, 8.4, 0.2], [X1 - 0.95, 4.2, BZ + 2.4], "#7A5636"); L([0.12, 8.2, 4.6], [X1 - 0.12, 4.15, BZ], "#66472D")
    cols = ["#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A", "#8E5CC2", "#F08A3C", "#F1EDE2"]
    for s in range(5):
        y = 0.25 + 2.0 * s; L([1.6, 0.18, 4.6], [X1 - 0.98, y, BZ], "#86603E")
        z, k = BZ - 2.1, 0
        while s < 4 and z < BZ + (1.8 if s % 2 else 0.9):
            w = 0.26 + ((k * 37 + s * 11) % 5) * 0.05; h = 1.15 + ((k * 13 + s) % 4) * 0.12
            L([1.1, h, w], [X1 - 1.0, y + 0.1 + h / 2, z + w / 2], cols[(k * 2 + s * 3) % 7]); z += w + 0.04; k += 1
    # sofa (faces -z): seat top y 2.0
    SZ = 6.0
    L([9.0, 1.4, 3.2], [0, 0.7, SZ], "#7C5B52", noCollide=True)
    for sx in (-1, 1):
        L([4.05, 0.6, 3.0], [sx * 2.06, 1.7, SZ - 0.05], "#9A7468", noCollide=True); L([3.96, 2.3, 0.7], [sx * 2.06, 3.1, SZ + 1.3], "#93705F", rotX=-0.12, noCollide=True)
        L([0.9, 2.7, 3.7], [sx * 4.95, 1.35, SZ + 0.25], "#6E5048", noCollide=True)
        L([1.6, 1.5, 0.5], [sx * 3.2, 2.85, SZ + 0.6], "#E3B04B" if sx < 0 else "#C55A4A", rotX=-0.25, noCollide=True)
    L([9.0, 4.0, 0.9], [0, 2.0, SZ + 2.15], "#7C5B52", noCollide=True)
    # coffee table, rug
    L([4.6, 0.3, 2.4], [-1.6, 1.55, 1.2], "#7A5636")
    for sx in (-1, 1):
        for sz in (-1, 1):
            L([0.3, 1.4, 0.3], [-1.6 + sx * 2.0, 0.76, 1.2 + sz * 0.9], "#5E412A")
    L([0.7, 0.6, 0.7], [-2.6, 2.0, 1.3], "#F1F1EC", shape="cylinder"); L([1.6, 0.12, 1.1], [-0.9, 1.76, 1.0], "#3B7DD8", rotY=0.25)
    L([15, 0.06, 10], [0, 0.03, 0.4], "#9E3F38", floor=True, noShadow=True); L([13.6, 0.06, 8.6], [0, 0.09, 0.4], "#DDBB90", floor=True, noShadow=True)
    # granny's armchair (faces +x), a knitted throw on its back; seat top y 2.1
    AX, AZ = -8.6, 2.6
    G1, G2, G3 = "#6F8A6A", "#83A07C", "#617A5C"
    L([3.2, 1.6, 3.0], [AX, 0.8, AZ], G1, noCollide=True); L([2.6, 0.5, 2.6], [AX + 0.25, 1.85, AZ], G2, noCollide=True)
    L([0.9, 5.4, 3.4], [AX - 2.0, 2.7, AZ], G1, noCollide=True); L([0.4, 2.8, 2.6], [AX - 1.45, 3.6, AZ], G2, noCollide=True)
    for sz in (-1, 1):
        L([3.0, 2.7, 0.7], [AX + 0.1, 1.35, AZ + sz * 1.85], G3, noCollide=True); L([0.8, 1.7, 0.6], [AX - 1.5, 4.4, AZ + sz * 1.6], G3, noCollide=True)
    for k, c in enumerate(("#E8D9B8", "#C8553D", "#E8D9B8", "#D9A441", "#E8D9B8")):
        L([1.15, 0.12, 0.62], [AX - 2.0, 5.46, AZ - 1.24 + 0.62 * k], c, noCollide=True)
    # side table beside her: vase for the rose, framed photo, lamp behind
    TX, TZ = AX + 0.1, AZ - 3.7
    L([1.9, 0.2, 1.9], [TX, 2.6, TZ], "#7A5636", shape="cylinder", noCollide=True); L([0.4, 2.3, 0.4], [TX, 1.35, TZ], "#66472D", shape="cylinder", noCollide=True); L([1.3, 0.14, 1.3], [TX, 0.19, TZ], "#66472D", shape="cylinder", noCollide=True)
    L([0.42, 0.95, 0.42], [TX + 0.15, 3.18, TZ + 0.3], "#CFE3E8", shape="cylinder", noCollide=True)
    LX_, LZ_ = AX - 3.4, AZ + 5.0
    L([1.2, 0.12, 1.2], [LX_, 0.08, LZ_], "#5B4636", shape="cylinder"); L([0.16, 6.4, 0.16], [LX_, 3.3, LZ_], "#5B4636", shape="cylinder")
    L([2.0, 1.6, 2.0], [LX_, 7.0, LZ_], None, shape="cylinder", glow="#E8B772")
    frame(2.4, 8.4, 2.0, 1.9, "#A9825E", side=-1); frame(8.6, 6.4, 1.8, 2.3, "#8FA7B8", side=-1); frame(8.7, 9.3, 1.7, 1.7, "#C9A06A", side=-1)
    # a string of warm lights along the left wall and the TV wall
    for i in range(15):
        z = Z0 + 1.0 + i * 1.42; L([0.24, 0.24, 0.24], [X0 + 0.3, 10.7 - 0.45 * math.sin(math.pi * ((i % 5) / 4)), z], None, shape="sphere", glow=["#FFD48A", "#FF9A7A", "#FFE7B0"][i % 3])
    for i in range(18):
        x = X0 + 1.4 + i * 1.5; L([0.24, 0.24, 0.24], [x, 10.7 - 0.45 * math.sin(math.pi * ((i % 5) / 4)), Z0 + 0.3], None, shape="sphere", glow=["#FFD48A", "#FF9A7A", "#FFE7B0"][i % 3])
    # Christmas tree in the right corner by the TV (tools/make_home_props.py), gifts under it
    TX_, TZ_ = 8.4, -7.5
    for f, kw in (("tree", {}), ("balls", {"specular": 0.6}), ("lights", {"glow": True, "noShadow": True})):
        L([4.6, 9.4, 4.6], [TX_, 0.0, TZ_], model=f"/assets/props/xmas_{f}.glb", noContact=True, **kw)
    for x, z, w, h, c, r, yaw in ((-2.2, 2.3, 1.7, 1.2, "#C93A3F", "#F5E6B8", 0.15), (-0.1, 3.2, 1.4, 0.95, "#3B7DD8", "#FFFFFF", -0.2), (-3.4, 0.5, 1.15, 1.45, "#4C9A5B", "#F2C94C", 0.3), (1.9, 2.4, 1.2, 0.8, "#E9D3A6", "#C93A3F", 0.35)):
        X, Z, q = TX_ + x, TZ_ + z, dict(rotY=yaw)
        for a, y0, y1, b, col in ((w, 0.13, h + 0.13, w * 0.8, c), (w + 0.07, h - 0.05, h + 0.19, w * 0.8 + 0.07, c), (0.22, 0.20, h + 0.24, w * 0.8 + 0.14, r), (w + 0.14, 0.27, h + 0.29, 0.22, r)):   # box, lid, two ribbons
            L([a, y1 - y0, b], [X, (y0 + y1) / 2, Z], col, **q)
        L([1, 0.3, 1], [X, h + 0.27, Z], model="/assets/props/gift_bow.glb", noContact=True, rotY=yaw + 0.5)
    # granny's wool: a ball on the armrest by her left hand, a basket of more on the floor
    L([0.84, 0.84, 0.84], [AX + 1.0, 3.12, AZ - 1.85], model="/assets/props/yarn_ball.glb", scale=0.84, noContact=True)
    BX, BZ_ = AX + 3.0, AZ - 2.6
    L([1.7, 0.9, 1.7], [BX, 0.58, BZ_], "#B98A55", shape="cylinder"); L([1.84, 0.16, 1.84], [BX, 1.05, BZ_], "#A47742", shape="cylinder"); L([1.5, 0.1, 1.5], [BX, 1.14, BZ_], "#6E4E2C", shape="cylinder")
    for i, (x, z, d) in enumerate(((-0.32, 0.18, 0.80), (0.36, 0.22, 0.74), (0.02, -0.36, 0.78))):
        L([d, d, d], [BX + x, 1.32, BZ_ + z], model="/assets/props/yarn_ball.glb", scale=d, rotY=i * 2.0, noContact=True)
    A = {"armchair": {"pos": [ox + AX + 0.35, 1.6, AZ], "yaw": PI / 2}, "vase": [ox + TX + 0.15, 3.66, TZ + 0.3], "sofa_z": SZ,
         "lights": [{"pos": [ox + LX_ + 0.6, 6.0, LZ_ - 0.4], "color": "#FFC27A", "intensity": 0.9, "range": 11},
                    {"pos": [ox + 1.5, 8.5, 2.5], "color": "#FFDDB0", "intensity": 0.5, "range": 18},
                    {"pos": [ox + TX_ - 2.5, 4.5, TZ_ + 2.5], "color": "#FFB58A", "intensity": 0.5, "range": 9}],
         "light": {"keyDir": [0.55, -0.62, -0.45], "key": 1.0, "keyColor": "#FFCF9C", "ambient": 0.50, "ambientSky": "#F0DEC4", "ambientGround": "#8E735A",
                   "fill": 0.28, "fillColor": "#FFE9D2", "rimDir": [0.4, -0.3, -1.0], "rim": 0.25, "exposure": 0.95}}
    if hall:
        A["lights"].append({"pos": [ox + (hall[0] + hall[1]) / 2, 7.6, -19.0], "color": "#FFCF94", "intensity": 0.4, "range": 14})
    return out, A
