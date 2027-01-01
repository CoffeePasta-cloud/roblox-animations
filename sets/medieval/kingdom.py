"""Aldermoor from outside: castle, half-timbered houses, trees, city wall, market, terrain.  .venv/bin/python sets/medieval/kingdom.py [part ...]"""
from sets.medieval.parts import *


def merlons(m, pts, mt="castle_trim", h=1.3, w=1.2, d=.9, closed=True):
    """battlements standing along points (x, y, z, yaw)"""
    for x, y, z, a in pts:
        m.add(box([w, h, d], .08).move(0, h / 2, 0).rot(0, a, 0).move(x, y, z), mt)
        m.add(box([w + .2, .22, d + .2], .06).move(0, h + .08, 0).rot(0, a, 0).move(x, y, z), "castle_dark")


def small_window(w=1.1, h=2.4, lit=False, pointed=True):
    """window facing +z, sill at y 0, to be set .1 proud of a wall"""
    m = Model()
    m.add(frame_arch(w, h, .22, .36, pointed, 6, .05), "castle_trim")
    m.add(uvplane(w, h, .02, arch(w, h, 6, pointed)), "window_warm" if lit else "window_dark")
    m.add(box([.09, h - .25, .12], .02).move(0, h / 2 - .1, .06), "darkwood")
    m.add(box([w, .09, .12], .02).move(0, h * .45, .065), "darkwood")
    m.add(box([w + .7, .2, .6], .05).move(0, -.1, .08), "castle_trim")
    return m


def flag(h=5, c="cloth_blue", L=4.2):
    m = Model()
    m.add(cyl(.10, .06, h, 10), "gold_dark")
    m.add(sphere(.2, seg=12, rings=8).move(0, h + .1, 0), "gold")
    m.add(sheet(lambda u, v: (.08 + L * u, h - .15 - 2.1 * v * (1 - .55 * u) - .5 * u, .32 * math.sin(u * 7) * u), 16, 6, .07), c)
    return m


def round_tower(r=4, h=26, roof="roof_blue", rh=11, seed=1, top=True, lit=.5, base=True):
    m = Model()
    rng = random.Random(seed)
    n = 32
    prof = ([(r + 1.0, 0), (r + .95, .8), (r + .12, 3.0)] if base else [(r, 0)]) + [(r, 3.2), (r, h)]
    m.add(lathe(prof, n), "castle")
    for y in (3.1, h * .42, h * .72):
        m.add(torus(r + .03, .2, n, 8).move(0, y, 0), "castle_trim")
    k = 14
    for i in range(k):       # corbels
        a = 360 / k * i
        m.add(extrude([(0, 0), (.95, 1.3), (.95, 1.7), (0, 1.7)], .55, .05).rot(0, -90, 0).move(0, h - 1.3, r - .05).rot(0, a, 0), "castle_trim")
    m.add(lathe([(r - .3, h + .3), (r + .95, h + .3), (r + .95, h + 2.6), (r + 1.08, h + 2.7), (r + 1.08, h + 3.0), (r + .2, h + 3.0), (r + .2, h + 1)], n), "castle")
    m.add(torus(r + .98, .14, n, 8).move(0, h + .55, 0), "castle_trim")
    if top:
        merlons(m, [((r + .62) * math.sin(a), h + 2.98, (r + .62) * math.cos(a), math.degrees(a)) for a in [2 * PI * i / 12 for i in range(12)]], w=min(1.2, r * .32))
        m.add(lathe([(r - .7, h + 2.5), (r - .7, h + 5.6)], n), "castle")
        for i in range(6):
            a = 60 * i + 30
            m.merge(moved(small_window(.9, 1.7, rng.random() < lit), 0, h + 3.2, r - .72 + .02), ry=a)
    R = r + (.55 if top else 1.7)
    y0 = h + (5.5 if top else 2.8)
    m.add(lathe([(0, y0 - .1), (R * .96, y0 - .1), (R, y0), (R * .99, y0 + .15), (R * .80, y0 + rh * .17), (R * .55, y0 + rh * .42), (R * .28, y0 + rh * .72), (.10, y0 + rh)], n, crease=50), roof)
    m.add(torus(R - .02, .13, n, 8).move(0, y0 + .02, 0), "gold_dark")
    m.add(lathe([(0, 0), (.3, 0), (.16, .4), (.34, .75), (.34, .95), (.1, 1.3), (.06, 2.0), (0, 2.0)], 14).move(0, y0 + rh - .35, 0), "gold")
    for y, a0 in ((h * .28, 0), (h * .56, 40), (h * .84, 10)):
        for i in range(3):
            m.merge(moved(small_window(1.0, 2.4, rng.random() < lit), 0, y, r + .04), ry=a0 + 120 * i)
    return m


def moved(m, x, y, z):
    o = Model()
    o.merge(m, (x, y, z))
    return o


def curtain(L, h=14, d=3.0, gate=False):
    """a stretch of wall along x, front +z, walkway on top"""
    m = Model()
    if gate:
        m.add(extrude([(-L / 2, 0), (L / 2, 0), (L / 2, h), (-L / 2, h)], d, 0, holes=[[(x, y) for x, y in arch(7, 9.5, 8, False, y0=.01)]]), "castle")
    else:
        m.add(box([L, h, d]).move(0, h / 2, 0), "castle")
    m.add(box([L - .1, .7, d + .7], .12).move(0, .35, 0) if not gate else box([.1, .1, .1]).move(0, 5, 0), "castle_dark")
    m.add(box([L - .05, .4, d + .9], .1).move(0, h - 1.5, 0), "castle_trim")
    m.add(box([L - .1, .5, d + 1.4], .1).move(0, h + .15, 0), "castle_trim")
    n = max(2, int(L / 2.4))
    for s in (1, -1):
        m.add(box([L - .15, 1.1, .6], .06).move(0, h + .9, s * (d / 2 + .3)), "castle")
        merlons(m, [(-L / 2 + L * (i + .5) / n, h + 1.43, s * (d / 2 + .3), 0) for i in range(n)], h=1.1, d=.62)
    for i in range(max(1, int(L / 9))):
        x = -L / 2 + L * (i + .5) / max(1, int(L / 9))
        if gate and abs(x) < 6:
            continue
        m.add(box([.45, 2.6, .1]).move(x, h * .55, d / 2 + .0), "black_plain")
        m.add(extrude([(-.55, -1.6), (.55, -1.6), (.55, 1.6), (-.55, 1.6)], .3, .05, holes=[[(-.24, -1.3), (.24, -1.3), (.24, 1.3), (-.24, 1.3)]]).move(x, h * .55, d / 2), "castle_trim")
    return m


def portcullis(m, w, h, z):
    for i in range(9):
        x = -w / 2 + w * (i + .5) / 9
        y1 = h - .2 - (abs(x) / (w / 2)) ** 2 * w * .42
        m.add(box([.22, y1 - 3.2, .22], .04).move(x, (y1 + 3.2) / 2, z), "iron")
        m.add(lathe([(0, -.6), (.14, 0), (0, .05)], 8).move(x, 3.2, z), "iron")
    for j in range(4):
        m.add(box([w * (1 if j < 2 else .8), .18, .30], .04).move(0, 4 + j * 1.35, z), "iron")


def gable_roof(w, d, h, mt, over=.8, t=.35):
    """roof over a w (x) by d (z) block, ridge along z, eaves at y 0; returns meshes [(mesh, mat)]"""
    hw = w / 2 + over                # the eaves hang below y 0 by the overhang
    k = h / (w / 2)
    L = math.hypot(hw, k * hw)
    out = []
    for s in (1, -1):
        q = box([L + .15, t, d + 2 * over + .07 * (s > 0)], .05).uvbox(turn=False)
        # tiles: v runs up the slope
        T = q.V[q.F]
        q.uv = np.stack([T[..., 2], -T[..., 0] * 1.0], -1)
        out.append((q.move(L / 2 - .15, 0, 0).rot(0, 0, -math.degrees(math.atan(k))).move(0, h, 0).scale(s, 1, 1), mt))
    out.append((cyl(.26, h=d + 2 * over + .2, seg=10).rot(90, 0, 0).move(0, h + .22, -(d + 2 * over + .2) / 2), mt))
    return out


def house(w=9, d=10, h1=5.5, h2=5, rh=6.5, wall="plaster", roof="roof_red", seed=1, lit=.3, sign=False):
    """half-timbered house, front +z (gable toward the street), ground floor of stone, upper floor jutting out"""
    m = Model()
    rng = random.Random(seed)
    j = .7                # how far the upper floor juts out
    m.add(box([w + .5, .9, d + .5], .1).move(0, .45, 0), "castle_dark")
    m.add(box([w, h1, d]).move(0, h1 / 2, 0), "wall")
    for sx in (1, -1):
        for sz in (1, -1):
            for k in range(5):        # corner stones
                l = 1.1 if k % 2 else .75
                m.add(box([l, .8, 1.85 - l], .07).move(sx * (w / 2 - l / 2 + .07), 1.35 + k * .84, sz * (d / 2 - (1.85 - l) / 2 + .07)), "castle_trim")
    W, D = w + 2 * j, d + 2 * j
    y = h1
    for i in range(int(W / 1.3) + 1):       # joist ends
        x = -W / 2 + .3 + i * (W - .6) / int(W / 1.3)
        m.add(box([.38, .42, D + .5], .05).uvbox().move(x, y + .05, 0), "timber")
    m.add(box([W, h2, D]).move(0, y + .25 + h2 / 2, 0), wall)
    Y = y + .25
    def beams(face_w, ry, off, gable):
        b = Model()
        T = .16
        def bar(x0, y0, x1, y1, t=.42, dz=0):
            L = math.hypot(x1 - x0, y1 - y0)
            a = math.degrees(math.atan2(y1 - y0, x1 - x0))
            b.add(box([L, t, T + dz], .04).uvbox(turn=True).rot(0, 0, a).move((x0 + x1) / 2, (y0 + y1) / 2, 0), "timber")
        hw = face_w / 2
        bar(-hw - .06, Y + .22, hw + .06, Y + .22, .46, .12)
        bar(-hw - .06, Y + h2 - .2, hw + .06, Y + h2 - .2, .46, .12)
        for x in (-hw + .18, hw - .18):
            bar(x, Y + .06, x, Y + h2 - .06, .44, .07)
        n = max(2, round(face_w / 3.2))
        for i in range(1, n):
            x = -hw + face_w * i / n
            bar(x, Y, x, Y + h2, .36, .03)
        for i in range(n):
            xa, xb = -hw + face_w * i / n + .2, -hw + face_w * (i + 1) / n - .2
            if i in (0, n - 1):
                if i == 0:
                    bar(xa, Y + .5, xb, Y + h2 - .5, .3)
                else:
                    bar(xa, Y + h2 - .5, xb, Y + .5, .3)
            else:
                bar(xa, Y + 1.3, xb, Y + 1.3, .3)
        if gable:
            e = rh
            bar(0, Y + h2, 0, Y + h2 + e - .8, .36, .03)
            bar(-hw * .5, Y + h2 + e * .46, hw * .5, Y + h2 + e * .46, .36, .09)
        return b, ry, off
    for b, ry, off in (beams(W, 0, D / 2, True), beams(W, 180, D / 2, True), beams(D, 90, W / 2, False), beams(D, -90, W / 2, False)):
        q = Model()
        q.merge(b, (0, 0, off + .03))
        m.merge(q, ry=ry)
    gy = Y + h2
    m.add(extrude([(-W / 2, 0), (W / 2, 0), (0, rh)], D - .02, 0).move(0, gy - .01, 0), wall)
    for q, mt in gable_roof(W, D, rh + .15, roof):
        m.add(q.move(0, gy + .10, 0), mt)
    for s in (1, -1):        # barge boards
        for k in (1, -1):
            L = math.hypot(W / 2 + .8, rh * (W / 2 + .8) / (W / 2))
            m.add(box([L, .5, .16 + .06 * (k > 0)], .04).uvbox(turn=True).move(L / 2, 0, 0).rot(0, 0, -math.degrees(math.atan2(rh, W / 2))).scale(k, 1, 1).move(0, gy + rh - .12, s * (D / 2 + .86)), "timber")
    cx, cz = W * .24, -D * .2         # chimney
    m.add(box([1.5, rh + 1.6, 1.5], .05).move(cx, gy + rh * .5 + 1.0, cz), "wall")
    m.add(box([1.9, .35, 1.9], .08).move(cx, gy + rh + 1.75, cz), "castle_trim")
    m.add(cyl(.38, .32, .7, 12).move(cx, gy + rh + 1.9, cz), "roof_brown")
    # door
    dx = rng.choice((-1, 1)) * w * .22
    m.add(frame_arch(2.5, 4.3, .34, .5, False, 8).move(dx, .1, d / 2 + .08), "castle_trim")
    m.add(extrude(arch(2.5, 4.15, 8, False), .22, .03).uvbox().move(dx, .16, d / 2 + .06), "planks")
    for yy in (1.2, 3.0):
        m.add(box([1.9, .2, .08], .02).move(dx, yy, d / 2 + .20), "iron")
    m.add(torus(.17, .04, 14, 6).rot(90, 0, 0).move(dx + .8, 2.1, d / 2 + .24), "iron")
    m.add(box([3.2, .35, 1.5], .08).move(dx, .17, d / 2 + .95), "castle_trim")
    # windows
    def win(x, yy, z, ww, hh, ry=0, shutters=True, box_=True):
        k = Model()
        lit_ = rng.random() < lit
        k.add(extrude([(-ww / 2 - .2, -.2), (ww / 2 + .2, -.2), (ww / 2 + .2, hh + .2), (-ww / 2 - .2, hh + .2)], .30, .04, holes=[[(-ww / 2, 0), (ww / 2, 0), (ww / 2, hh), (-ww / 2, hh)]]), "timber")
        k.add(uvplane(ww, hh, .02), "window_warm" if lit_ else "window_dark")
        for i in range(1, 3):
            k.add(box([.07, hh, .1]).move(-ww / 2 + ww * i / 3, hh / 2, .05), "oak_light")
        k.add(box([ww, .07, .12]).move(0, hh * .5, .05), "oak_light")
        if shutters:
            c = ("cloth_green", "cloth_blue", "cloth_red", "cloth_teal")[seed % 4]
            for s in (1, -1):
                k.add(box([ww * .46, hh + .2, .12], .03).move(s * (ww / 2 + .2 + ww * .25), hh / 2, .17), c)
                for yy_ in (.25, .75):
                    k.add(box([ww * .40, .14, .07], .02).move(s * (ww / 2 + .2 + ww * .25), hh * yy_, .25), "oak_light")
        if box_:
            k.add(box([ww + .5, .45, .55], .05).move(0, -.55, .36), "oak")
            for i in range(9):
                px = -ww / 2 + ww * i / 8
                k.add(sphere(.19, .17, .17, 8, 6).move(px, -.24, .36 + .07 * (i % 2)), ("leafA", "leafB")[i % 2])
                k.add(sphere(.12, seg=8, rings=6).move(px + .08, -.08, .44 + .09 * ((i * 7) % 3 - 1)), ("cloth_red", "cloth_mustard", "white_plain")[i % 3])
        m.merge(moved(k, x, yy, z), ry=ry)
    win(-dx, 1.9, d / 2 + .05, 2.0, 2.1, 0, True, False)
    for x in (-W * .25, W * .25):
        win(x, Y + 1.6, D / 2 + .12, 1.5, 2.2)
        win(x, Y + 1.6, D / 2 + .12, 1.5, 2.2, 180, True, False)
    win(0, gy + 1.0, D / 2 + .12, 1.2, 1.5, 0, False, False)
    for ry in (90, -90):
        win(0, Y + 1.6, W / 2 + .12, 1.6, 2.1, ry, True, False)
        win(-1, 2.0, w / 2 + .05, 1.5, 1.8, ry, False, False)
    if sign:
        m.add(tube([(-w / 2 + .6, h1 - .3, d / 2), (-w / 2 + .6, h1 - .3, d / 2 + 2.1)], .07, 8), "iron")
        for z in (.7, 1.8):
            m.add(tube([(-w / 2 + .6, h1 - .3, d / 2 + z), (-w / 2 + .6, h1 - .8, d / 2 + z)], .03, 6), "iron")
        m.add(box([.14, 1.2, 1.6], .05).move(-w / 2 + .6, h1 - 1.4, d / 2 + 1.25), "oak")
        m.add(sphere(.16, .42, .42, 14, 10).move(-w / 2 + .6, h1 - 1.4, d / 2 + 1.25), "gold")
    return m


HOUSES = {"house_a": dict(w=9, d=10, wall="plaster", roof="roof_red", seed=1, sign=True), "house_b": dict(w=8, d=9, h1=5, h2=5.5, rh=7, wall="plaster_warm", roof="roof_brown", seed=2),
          "house_c": dict(w=10.5, d=9.5, h1=5.5, h2=4.6, rh=6, wall="plaster_blue", roof="roof_red", seed=3, sign=True), "house_d": dict(w=7.5, d=9, h1=5.2, h2=6, rh=7.5, wall="plaster_pink", roof="roof_blue", seed=4),
          "house_e": dict(w=9.5, d=11, h1=5, h2=5, rh=5.5, wall="plaster_warm", roof="thatch", seed=6)}


def castle():
    """the castle of Aldermoor, front +z, about 90 wide; gate at z +30"""
    m = Model()
    # curtain wall and gatehouse
    R = 30
    m.merge(curtain(18, 15, 3.4, True), (0, 0, R))
    portcullis(m, 7, 9.5, R)
    m.add(frame_arch(7, 9.5, .7, 4.2, False, 8, .1).move(0, 0, R), "castle_trim")
    for s in (1, -1):
        m.merge(round_tower(4.2, 19, rh=10, seed=3 + s), (s * 10.5, 0, R + 1))
        m.merge(curtain(18, 14), (s * 23.5, 0, R))
        m.merge(round_tower(5, 24, rh=13, seed=7 + s), (s * 35, 0, R))
        m.merge(curtain(50, 14), (s * 36, 0, 0), 90 * s)
        m.merge(round_tower(5, 22, rh=12, seed=11 + s), (s * 35, 0, -R))
        b = banner(3, 8, seed=s)
        m.merge(b, (s * 5.9, 14.3, R + 2.45))
    m.merge(curtain(60, 14), (0, 0, -R), 180)
    # great hall: nave with a steep roof, buttresses, the rose window to the front
    H, W, L = 24, 17, 34
    m.add(box([W, H, L]).move(0, H / 2, -4), "castle")
    m.add(extrude([(-W / 2, 0), (W / 2, 0), (0, 13)], L - .1, 0).move(0, H - .01, -4), "castle")
    for q, mt in gable_roof(W, L, 13.2, "roof_blue", over=.7, t=.5):
        m.add(q.move(0, H + .12, -4), mt)
    zf = 13
    rw = [(3.6 * math.cos(2 * PI * i / 32), 17 + 3.6 * math.sin(2 * PI * i / 32)) for i in range(32)]
    m.add(uvplane(7.2, 7.2, 0, [(x, y - 13.4) for x, y in rw]).move(0, 13.4, zf + .12), "glass_rose")
    m.add(torus(3.7, .4, 40, 8).rot(90, 0, 0).move(0, 17, zf + .1), "castle_trim")
    m.add(torus(4.3, .16, 40, 8).rot(90, 0, 0).move(0, 17, zf + .1), "gold")
    m.add(frame_arch(5, 9, .6, 1.2, n=8).move(0, 0, zf + .3), "castle_trim")
    m.add(extrude(arch(5, 9, 8), .3, .03).uvbox().move(0, 0, zf + .1), "planks")
    for y in (10.8, 23.6):
        m.add(box([W + .6, .5, L + .6], .1).move(0, y, -4), "castle_trim")
    for s in (1, -1):
        for i in range(5):
            z = -18 + 7 * i
            m.add(box([2.4, 19, 1.6], .1).move(s * (W / 2 + 1.1), 9.5, z), "castle_trim")
            m.add(lathe([(0, 0), (1.0, 0), (1.0, .4), (.2, 3.4), (0, 3.5)], 8).move(s * (W / 2 + 1.1), 19, z), "roof_blue")
            if i < 4:
                m.merge(moved(small_window(2.2, 8, i % 2 == 0), 0, 12.3, 0), (s * (W / 2 + .06), 0, z + 3.5), 90 * s)
        m.merge(round_tower(2.6, 30, rh=11, seed=20 + s, base=False), (s * (W / 2 + .4), 0, zf - .2))
    m.merge(flag(6), (0, H + 12.6, zf + .2))
    # keep: the tall tower behind, stacked
    kz = -24
    m.add(box([15, 40, 13]).move(0, 20, kz + .0), "castle")
    for y in (12, 28, 39.5):
        m.add(box([15.7, .6, 13.7], .12).move(0, y, kz), "castle_trim")
    for sx in (1, -1):
        for sz in (1, -1):
            m.merge(round_tower(2.3, 41, rh=10, seed=30 + sx + 2 * sz, base=False), (sx * 7.5, 0, kz + sz * 6.5))
    for s in (1, -1):
        for y in (30.5, 34):
            m.merge(moved(small_window(1.6, 3, True), s * 2.6, y - .2, 0), (0, 0, kz + 6.56))
    m.merge(round_tower(5.2, 52, rh=19, seed=40, base=False), (0, 0, kz))
    m.merge(flag(7, "cloth_red", 5.5), (0, 52 + 5.5 + 18.5, kz))
    # side towers of different heights
    for x, z, r, h, rh, sd in ((-17, -14, 4.4, 34, 15, 50), (18, -10, 4.0, 29, 14, 51), (22, -22, 3.4, 38, 13, 52), (-24, 4, 3.6, 24, 11, 53), (25, 8, 3.8, 21, 11, 54)):
        m.merge(round_tower(r, h, rh=rh, seed=sd), (x, 0, z))
        m.merge(flag(4.5, "cloth_blue", 3.4), (x, h + 5.5 + rh + .6, z))
    for x, z, w, d, h, rh, ry in ((-25, -12, 12, 9, 11, 6, 90), (26, -3, 11, 8, 10, 6, 90), (-16, 18, 11, 8, 9, 5.5, 0), (17, 18, 11, 8, 9, 5.5, 0)):
        q = Model()
        q.add(box([w, h, d]).move(0, h / 2, 0), "castle")
        q.add(extrude([(-w / 2, 0), (w / 2, 0), (0, rh)], d - .05, 0).move(0, h - .01, 0), "castle")
        for k, mt in gable_roof(w, d, rh + .1, "roof_blue", .6):
            q.add(k.move(0, h + .1, 0), mt)
        for xx in (-w * .25, w * .25):
            q.merge(moved(small_window(1.3, 3, True), xx, h * .45, d / 2 + .06))
        m.merge(q, (x, 0, z), ry)
    return m


def blob(r, seed, sy=1.0, seg=14, rings=10):
    q = sphere(r, r * sy, r, seg, rings)
    ph = [random.Random(seed).uniform(0, 6.28) for _ in range(6)]
    V = q.V
    d = V / r
    k = 1 + .10 * np.sin(d[:, 0] * 4.1 + ph[0]) * np.sin(d[:, 1] * 4.7 + ph[1]) + .09 * np.sin(d[:, 2] * 5.3 + ph[2]) + .05 * np.sin(d[:, 0] * 9 + d[:, 1] * 8 + ph[3])
    q.V = V * k[:, None]
    return q


def tree(seed=1, h=15, kind="oak"):
    m = Model()
    rng = random.Random(seed)
    if kind == "pine":
        m.add(cyl(.7, .35, h * .4, 10), "bark")
        for i in range(5):
            u = i / 5
            r = 4.0 * (1 - u * .78)
            y = h * (.2 + .68 * u)
            n = 18
            q = lathe([(0, y + .5), (r * .6, y + .1), (r, y - .5), (r * .5, y + h * .13), (0, y + h * .24)], n, crease=180)
            q.V[:, 1] += .25 * np.sin(np.arctan2(q.V[:, 0], q.V[:, 2]) * 7 + i) * np.hypot(q.V[:, 0], q.V[:, 2]) / r
            m.add(q.tint(.75 + .3 * u), "leafC")
        return m
    m.add(tube([(0, -.4, 0), (.1, h * .2, .1), (-.1, h * .42, 0), (.15, h * .6, .1)], .75, 12, taper=[1.5, 1, .8, .5]), "bark")
    for i in range(4):
        a = rng.uniform(0, 6.28)
        m.add(tube([(0, h * .38, 0), (1.5 * math.sin(a), h * .5, 1.5 * math.cos(a)), (2.9 * math.sin(a), h * .62, 2.9 * math.cos(a))], .28, 8, taper=[1, .8, .4]), "bark")
    for i in range(11):
        a = 2.4 * i
        rr = 3.2 * math.sqrt((i % 6) / 6) if i < 7 else 1.5
        y = h * (.60 + .05 * (i % 4)) if i < 7 else h * (.78 + .05 * (i % 3))
        m.add(blob(rng.uniform(2.0, 2.9), seed * 20 + i, .82).move(rr * math.sin(a), y, rr * math.cos(a)).tint(f=lambda T: .74 + .30 * np.clip((T[..., 1] - h * .5) / (h * .45), 0, 1)), ("leafA", "leafB", "leafC")[i % 3])
    return m


def bush(seed=1):
    m = Model()
    for i in range(5):
        a = i * 1.3
        m.add(blob(.9 + .3 * (i % 2), seed * 9 + i, .8, 10, 8).move(.9 * math.sin(a), .6, .9 * math.cos(a)).tint(.85 + .08 * (i % 3)), ("leafA", "leafB")[i % 2])
    return m


def stall(c1="cloth_red", c2="cloth_cream", goods="fruit", seed=1):
    """market stall with a striped awning, front +z"""
    m = Model()
    rng = random.Random(seed)
    for x in (-3.2, 3.2):
        for z, h in ((-1.6, 8.2), (1.6, 7.0)):
            m.add(box([.3, h, .3], .05).uvbox().move(x, h / 2, z), "oak")
    n = 9
    for i in range(n):        # awning, strip by strip, scalloped front edge
        def f(u, v, i=i):
            x = -3.9 + 7.8 * (i + u) / n
            if v < .8:
                k = v / .8
                return (x, 8.5 - 1.75 * k - .25 * math.sin(PI * k), -2.0 + 4.6 * k)
            k = (v - .8) / .2
            return (x, 6.75 - .8 * k * (.55 + .45 * math.sin(PI * u)), 2.6 + .06 * k)
        m.add(sheet(f, 6, 14, .07), c1 if i % 2 == 0 else c2)
    m.add(box([7.2, .22, 3.2], .05).uvbox(turn=True).move(0, 3.0, .2), "planks")
    for x in (-3.3, 3.3):
        for z in (-1.1, 1.5):
            m.add(box([.26, 2.9, .26], .04).move(x, 1.45, z), "oak")
    m.add(sheet(lambda u, v: (-3.66 + 7.32 * u, 3.0 - 1.5 * v, 1.90 + .05 * math.sin(u * 30) * v), 40, 5, .06), c1)
    for k in range(4):        # goods in shallow crates
        x = -2.7 + 1.8 * k
        m.add(extrude([(-.8, -.7), (.8, -.7), (.8, .7), (-.8, .7)], .5, .04, holes=[[(-.68, -.58), (.68, -.58), (.68, .58), (-.68, .58)]]).rot(-90, 0, 0).rot(14, 0, 0).move(x, 3.52, .5), "oak_light")
        m.add(box([1.4, .1, 1.2]).rot(14, 0, 0).move(x, 3.40, .5), "oak")
        for i in range(12 if goods != "bread" else 5):
            px, pz = rng.uniform(-.5, .5), rng.uniform(-.42, .42)
            y = 3.66 - .25 * pz + rng.uniform(0, .16)
            if goods == "bread":
                m.add(sphere(.42, .2, .2, 14, 8).rot(0, rng.uniform(-30, 30), 0).move(x + px * .5, y + .02, .5 - .45 + i * .22), "crust")
            else:
                c = [("cloth_red", .2), ("leafB", .26), ("cloth_orange", .2), ("cloth_mustard", .2)][k]
                m.add(sphere(c[1], c[1] * .92, c[1], 12, 8).move(x + px, y, .5 + pz), c[0])
    return m


mat("crust", "#E0A050", normal="dirt_n.jpg", tile=2, flat=.15)


def lantern_post(h=8):
    m = Model()
    m.add(box([.9, .7, .9], .1).move(0, .35, 0), "castle_trim")
    m.add(box([.34, h, .34], .05).uvbox().move(0, h / 2, 0), "darkwood")
    m.add(tube([(0, h - .6, 0), (.6, h - .1, 0), (1.5, h - .05, 0)], .09, 8), "iron")
    m.add(tube([(1.45, h - .05, 0), (1.45, h - .6, 0)], .04, 6), "iron")
    y = h - 1.8
    m.add(lathe([(0, y + 1.25), (.12, y + 1.2), (.5, y + .95), (.5, y + .88), (0, y + .88)], 4).rot(0, 45, 0).move(1.45, 0, 0), "iron")
    m.add(box([.72, .1, .72], .03).move(1.45, y, 0), "iron")
    for a in (1, -1):
        for b in (1, -1):
            m.add(box([.07, .85, .07]).move(1.45 + a * .3, y + .47, b * .3), "iron")
    m.add(box([.5, .74, .5], .05).move(1.45, y + .45, 0), "window_warm")
    return m


def notice():
    """notice board with the king's order on it, front +z"""
    m = Model()
    for x in (-2.35, 2.35):
        m.add(box([.42, 8.6, .42], .06).uvbox().move(x, 4.3, 0), "darkwood")
        m.add(lathe([(0, 0), (.34, 0), (.34, .15), (0, .6)], 4).rot(0, 45, 0).move(x, 8.6, 0), "iron")
    m.add(box([5.0, 6.2, .25], .04).uvbox().move(0, 5.0, 0), "planks")
    for y in (1.95, 8.05):
        m.add(box([5.6, .4, .46], .05).uvbox(turn=True).move(0, y, 0), "darkwood")
    for q, mt in gable_roof(1.6, 6.0, 1.1, "roof_blue", .45, .2):
        m.add(q.rot(0, 90, 0).move(0, 8.65, 0), mt)
    m.add(sheet(lambda u, v: ((u - .5) * 4.1, 2.35 + 5.45 * (1 - v), .20 + .10 * (2 * abs(u - .5)) ** 6 * (1 - v) + .05 * v ** 4), 14, 14, .03), "parchment")
    g = grid(lambda u, v: ((u - .5) * 4.0, 2.4 + 5.35 * v, .235 + .10 * (2 * abs(u - .5)) ** 6 * v + .05 * (1 - v) ** 4), 14, 14)
    U, V = np.repeat(np.linspace(0, 1, 15), 15), np.tile(np.linspace(0, 1, 15), 15)
    g.uv = np.stack([U, V], 1)[g.F]
    m.add(g, "sign")
    for x, y in ((-1.8, 7.55), (1.8, 7.55)):
        m.add(sphere(.11, .11, .07, 10, 6).move(x, y, .36), "iron")
    return m


def well():
    m = Model()
    for r in range(3):
        for i in range(12):
            a = 30 * i + 15 * (r % 2)
            m.add(box([1.16, .72, .7], .09).move(0, .38 + .74 * r, 2.15).rot(0, a, 0).tint(lo=.85, hi=1.08), "castle_dark")
    m.add(lathe([(1.75, 2.22), (2.65, 2.22), (2.65, 2.5), (1.75, 2.5), (1.75, 2.22)], 24), "castle_trim")
    m.add(cyl(1.8, h=.1, seg=24, y0=1.1), "window_dark")
    for x in (-2.2, 2.2):
        m.add(box([.35, 7, .35], .05).uvbox().move(x, 3.6, 0), "oak")
    for q, mt in gable_roof(3.2, 5.0, 2.0, "roof_red", .5, .25):
        m.add(q.rot(0, 90, 0).move(0, 7.0, 0), mt)
    m.add(cyl(.2, h=4.3, seg=12).rot(0, 0, 90).move(2.15, 5.8, 0), "oak")
    m.add(tube([(0, 5.75, .2), (0, 3.9, .2)], .04, 6), "straw")
    m.add(lathe([(0, 3.1), (.38, 3.1), (.48, 3.9), (.42, 3.9), (.35, 3.2), (0, 3.2)], 16).move(0, 0, .2), "oak")
    return m


# ---------- the land ----------
HILL = (0, -70)


def ground(x, z):
    """height of the land"""
    d = np.hypot(x - HILL[0], z - HILL[1])
    t = np.clip((d - 52) / 62, 0, 1)
    y = 20 * (1 - t * t * (3 - 2 * t))
    far = np.clip((np.hypot(x, z + 10) - 190) / 200, 0, 1)
    y = y + far ** 1.5 * (34 + 16 * np.sin(x * .017 + 1) * np.cos(z * .021) + 9 * np.sin(x * .05) * np.sin(z * .043))
    out = np.clip((np.hypot(x, z + 10) - 120) / 40, 0, 1)
    y = y + out * (1.3 * np.sin(x * .06) * np.cos(z * .07))
    # the knoll Rook stands on
    k = np.exp(-(((x + 62) / 26) ** 2 + ((z - 158) / 22) ** 2))
    return y + 22 * k


def terrain():
    m = Model()
    n = 130
    S = 420
    X = np.sign(np.linspace(-1, 1, n + 1)) * np.abs(np.linspace(-1, 1, n + 1)) ** 1.25 * S
    V = np.array([(x, 0, z) for x in X for z in X])
    V[:, 1] = ground(V[:, 0], V[:, 2])
    F = []
    w = n + 1
    for i in range(n):
        for j in range(n):
            a, b, c, d = i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j
            F += [(a, b, c), (a, c, d)]
    g = Mesh(V, F, crease=180)
    g.tint(f=lambda T: .92 + .10 * np.sin(T[..., 0] * .031) * np.sin(T[..., 2] * .027 + 1) - .05 * np.sin(T[..., 0] * .11 + T[..., 2] * .08))
    m.add(g, "grass")
    # streets lie on the land
    def road(P, wd, mt, lift=.16):
        P = np.array(P, float)
        u = np.linspace(0, 1, 14 * len(P))
        U = np.linspace(0, 1, len(P))
        q = np.stack([np.interp(u, U, P[:, 0]), np.interp(u, U, P[:, 1])], 1)
        for _ in range(8):
            q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        t = np.gradient(q, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        k = 5
        V = []
        for a, b in zip(q, nrm):
            for s in np.linspace(-1, 1, k):
                p = a + b * s * wd / 2
                V.append((p[0], max(ground(p[0], p[1]), 0) + lift - (.3 if abs(s) == 1 else 0), p[1]))
        F = []
        for i in range(len(q) - 1):
            for j in range(k - 1):
                a = i * k + j
                F += [(a, a + 1, a + k + 1), (a, a + k + 1, a + k)]
        g = Mesh(V, F, crease=180)
        if fnormals(g.V[g.F])[:, 1].sum() < 0:
            g.flip()
        m.add(g, mt)
    road([(0, -38), (0, 0), (0, 40), (0, 80), (0, 116)], 19, "cobble", .24)
    road([(0, 114), (0, 130), (6, 165), (22, 210), (40, 260), (30, 330)], 10, "dirt", .2)
    road([(-95, 40), (-50, 34), (0, 40), (50, 34), (95, 40)], 8, "dirt", .12)
    road([(-80, 84), (-40, 78), (0, 80), (40, 78), (80, 84)], 8, "dirt", .12)
    # city wall with towers
    N = 22
    for i in range(N):
        a0, a1 = 2 * PI * (i - .5) / N, 2 * PI * (i + .5) / N
        am = (a0 + a1) / 2
        R = 122
        cx, cz = 0, 6
        if abs(math.sin(am)) > .97 and math.sin(am) < 0:
            pass
        x0, z0, x1, z1 = cx + R * math.sin(a0), cz + R * math.cos(a0), cx + R * math.sin(a1), cz + R * math.cos(a1)
        L = math.hypot(x1 - x0, z1 - z0)
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        gate = i == 0
        m.merge(curtain(L - 2, 13, 2.6, gate), (xm, min(ground(x0, z0), ground(x1, z1)) - 1.0, zm), math.degrees(am))
        if gate:
            m.add(frame_arch(7, 9.5, .7, 3.6, False, 8, .1).move(0, -1, zm), "castle_trim")
        elif i != 1 and i % 2 == 0:
            m.add(lathe([(0, 0), (2.5, 0), (2.5, 1), (2.1, 1.6), (2.1, 13.4), (2.6, 14), (2.6, 15.2), (0, 15.2)], 8, crease=20).rot(0, math.degrees(a0) + 22.5, 0).move(x0, ground(x0, z0) - 1, z0), "castle")
            merlons(m, [(x0 + 2.1 * math.sin(a0 + k * PI / 2), ground(x0, z0) + 14.1, z0 + 2.1 * math.cos(a0 + k * PI / 2), math.degrees(a0) + 90 * k) for k in range(4)], h=1.1, w=1.3, d=.7)
        elif i != 1:
            m.merge(round_tower(3.6, 17, rh=8, seed=60 + i, lit=.2), (x0, ground(x0, z0) - 1, z0))
    for s in (1, -1):       # town gate towers where the main road leaves (z +128)
        m.merge(round_tower(4.4, 21, rh=10, seed=90 + s), (s * 9.4, 0, 129))
        m.merge(round_tower(3.6, 17, rh=8, seed=95 + s, lit=.2), (s * 17.36, 0, 126.76))
    # mountains
    rng = random.Random(9)
    for i in range(26):
        a = 2 * PI * i / 26 + rng.uniform(-.08, .08)
        d, r, h = rng.uniform(520, 600), rng.uniform(70, 120), rng.uniform(90, 190)
        k = 11
        ph = rng.uniform(0, 6)
        rr = [[((r * (1 - u) ** .9 * (1 + .22 * math.sin(3 * q + ph) + .12 * math.sin(7 * q + ph))) * math.sin(q), h * u + 8 * math.sin(5 * q + ph + u * 4) * (u > 0) * (1 - u), (r * (1 - u) ** .9 * (1 + .22 * math.sin(3 * q + ph) + .12 * math.sin(7 * q + ph))) * math.cos(q)) for q in [2 * PI * j / 22 for j in range(22)]] for u in np.linspace(0, .99, k)]
        q = fix_out(loft(rr, crease=25))
        q.tint(f=lambda T: 1 + 0 * T[..., 0])
        y = T_y = q.V[q.F][:, :, 1].mean(1)
        snow = y > h * .62 + 6 * np.sin(np.arange(len(y)))
        lo, hi = Mesh(q.V, q.F[~snow], q.uv[~snow], 25), Mesh(q.V, q.F[snow], q.uv[snow], 25)
        m.add(lo.move(d * math.sin(a), -6, d * math.cos(a)), "mountain")
        m.add(hi.move(d * math.sin(a), -6, d * math.cos(a)), "snow")
    return m


mat("mountain", "#7E8CA6", tex="plaster.jpg", normal="plaster_n.jpg", tile=60, bump=1.5, flat=.35)
mat("snow", "#F4F8FF", flat=.45)


def town():
    """instance lists for the houses and trees: {model: [[x, y, z, yaw, scale], ...]}"""
    rng = random.Random(12)
    I = {k: [] for k in HOUSES}
    I.update({"tree_a": [], "tree_b": [], "pine": [], "bush": []})
    names = list(HOUSES)
    used = []
    def put(k, x, z, yaw, s=1.0, r=7.2):
        if any((x - a) ** 2 + (z - b) ** 2 < (r + c) ** 2 * .82 for a, b, c in used):
            return False
        if k in HOUSES and math.hypot(x, z - 6) > 106:
            return False
        used.append((x, z, r))
        I[k].append([*[round(float(q), 3) for q in (x, ground(x, z) - (.5 if k in HOUSES else .2), z, yaw, s)]])
        return True
    for z in np.arange(-2, 118, 12.2):        # along the main street
        for s in (1, -1):
            put(names[rng.randrange(5)], s * (14.5 + rng.uniform(0, 1)), z, -s * PI / 2, 1, 6.6)
    for zc in (36, 80):
        for x in np.arange(28, 96, 12):
            for s in (1, -1):
                for side in (1, -1):
                    put(names[rng.randrange(5)], s * x, zc + 2 + side * 11.5, PI if side > 0 else 0, 1, 6.6)
    for _ in range(900):
        x, z = rng.uniform(-110, 110), rng.uniform(-40, 118)
        if math.hypot(x, z - 6) < 108 and math.hypot(x, z + 70) > 62 and abs(x) > 24 and abs(z - 38) > 8 and abs(z - 82) > 8:
            if rng.random() < .55:
                put(names[rng.randrange(5)], x, z, rng.choice((0, PI / 2, PI, -PI / 2)) + rng.uniform(-.2, .2), rng.uniform(.9, 1.05), 7.4)
            else:
                put(rng.choice(("tree_a", "tree_b")), x, z, rng.uniform(0, 6), rng.uniform(.5, .8), 3.4)
    for _ in range(1500):
        a, d = rng.uniform(0, 6.28), rng.uniform(136, 330)
        x, z = d * math.sin(a), d * math.cos(a)
        if abs(x - 12) < 26 and z > 0 or math.hypot(x + 62, z - 158) < 26 or (-70 < x < 0 and 100 < z < 250):
            continue
        if math.sin(x * .03) * math.sin(z * .027 + 1) < -.1:
            continue
        put(rng.choice(("pine", "pine", "tree_a", "tree_b")), x, z, rng.uniform(0, 6), rng.uniform(.8, 1.4), 3.6)
    return I


def cloud(seed=1):
    m = Model()
    rng = random.Random(seed)
    for i in range(9):
        x = -26 + 6.5 * i
        r = (5 + 7 * math.sin(PI * (i + .5) / 9)) * rng.uniform(.8, 1.15)
        q = blob(r, seed * 30 + i, .62, 16, 10)
        q.V[:, 1] = np.maximum(q.V[:, 1], -r * .18)
        m.add(q.move(x, 0, rng.uniform(-5, 5)).tint(f=lambda T: .86 + .14 * np.clip((T[..., 1] + 1) / 6, 0, 1)), "cloudy")
    return m


mat("cloudy", "#FFFFFF", unlit=True, noShadow=True)
PARTS = {"cloud": cloud, **{k: (lambda k=k: house(**HOUSES[k])) for k in HOUSES}, "castle": castle, "tree_a": lambda: tree(1), "tree_b": lambda: tree(5, 17), "pine": lambda: tree(2, 18, "pine"), "bush": bush, "stall_red": stall,
         "stall_blue": lambda: stall("cloth_blue", "cloth_cream", "bread", 3), "lantern_post": lantern_post, "notice": notice, "well": well, "terrain": terrain}

if __name__ == "__main__":
    for k in sys.argv[1:] or PARTS:
        m = PARTS[k]()
        if k != "terrain":
            zfight(m, name=k, limit=8, area=.01)
        m.save(OUT + "town/" + k + ".glb")
        print(k, m.tris(), "triangles")
