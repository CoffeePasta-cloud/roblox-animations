"""Shared pieces of the city: windows, lamps, letters, trees, street furniture."""
import functools
import random

from sets.city.mats import *


def V(x, y, z):
    return (x, y, z)


def block(m, mt, x0, x1, y0, y1, z0, z1, b=.04):
    m.add(box([x1 - x0, y1 - y0, z1 - z0], b).move((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mt)


def wall(w, h, holes=(), t=.8):
    """upright wall, outer face at z = 0 looking +z, from x -w/2..w/2, y 0..h; holes [(x0, x1, y0, y1)]"""
    return extrude([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], t, 0, holes=[[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in holes]).move(0, 0, -t / 2)


def window(w, h, frame="p_cream", glass="win_sky", bars=(1, 1), sill="curb", lintel=None, t=.3, curtain=None, box_=None, seed=0):
    """a window unit for a hole w x h, its middle at the origin, the wall's outer face at z = 0"""
    m = Model()
    for s in (-1, 1):
        m.add(box([t, h + .04, .34], .04).move(s * (w / 2 - t / 2 + .05), 0, -.2), frame)
        m.add(box([w + .04, t, .33], .04).move(0, s * (h / 2 - t / 2 + .05), -.2), frame)
    for i in range(1, bars[0] + 1):
        m.add(box([.14, h - .3, .2], .02).move(-w / 2 + w * i / (bars[0] + 1), 0, -.22), frame)
    for i in range(1, bars[1] + 1):
        m.add(box([w - .3, .14, .19], .02).move(0, -h / 2 + h * i / (bars[1] + 1), -.22), frame)
    m.add(box([w - .2, h - .2, .05]).move(0, 0, -.33), glass)
    if glass.startswith("win_sky"):                       # a soft streak of light across the pane
        for a, k in ((-.18, .22), (.12, .10)):
            m.add(extrude([(a * w, -h * .38), ((a + k) * w, -h * .38), ((a + k) * w + h * .22, h * .38), (a * w + h * .22, h * .38)], .02, 0).move(-.06 * w, 0, -.295), "win_sky2")
    if sill:
        m.add(box([w + .7, .28, .62], .05).move(0, -h / 2 - .1, .1), sill)
    if lintel:
        m.add(box([w + .8, .5, .28], .05).move(0, h / 2 + .29, .05), lintel)
    if box_:
        m.add(box([w + .1, .62, .7], .06).move(0, -h / 2 + .2, .48), box_)
        R = random.Random(seed)
        for k in range(int(w * 3.2)):
            x = -w / 2 + .15 + (w - .3) * k / (w * 3.2 - 1)
            m.add(sphere(R.uniform(.2, .3), None, None, 8, 6).move(x, -h / 2 + .62 + R.uniform(0, .12), .48 + R.uniform(-.15, .15)), R.choice(("leafA", "leafB", "leafC")))
            if R.random() < .75:
                m.add(sphere(.12, .1, .12, 8, 5).move(x + R.uniform(-.1, .1), -h / 2 + .88 + R.uniform(0, .12), .55 + R.uniform(-.1, .2)), R.choice(("f_flower", "f_lemon", "f_apple", "p_white")))
    return m


def awning(w, a="cloth_red", b="cloth_white", d=2.6, h=1.6, n=None, drop=.55):
    """striped awning: its top edge on the wall at the origin, reaching out +z and down"""
    m = Model()
    n = n or max(4, int(w / .9))
    for i in range(n):
        x0 = -w / 2 + w * i / n
        mt = (a, b)[i % 2]
        s = w / n
        m.add(sheet(lambda u, v: (x0 + s * u, -h * v ** .92, d * v), 2, 6, .06), mt)
        pts = [(x0, -h + .03), (x0 + s, -h + .03)] + [(x0 + s / 2 + s / 2 * math.cos(t), -h - drop * .45 - drop * .55 * math.sin(t)) for t in np.linspace(0, PI, 9)]
        m.add(extrude(pts, .06, 0).move(0, 0, d), mt)
    return m


@functools.lru_cache(None)
def _font(name="montserrat", w=900):
    from fontTools.ttLib import TTFont
    import os
    r = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return TTFont(f"{r}/node_modules/@fontsource/{name}/files/{name}-latin-{w}-normal.woff2")


def glyph(ch, h=1.0, d=.3, bevel=.03, font=("montserrat", 900)):
    """a solid letter, h = height of a capital, standing at y 0, x centred; returns (Mesh, advance)"""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = _font(*font); gs = f.getGlyphSet(); g = gs[f.getBestCmap()[ord(ch)]]
    pen = DecomposingRecordingPen(gs); g.draw(pen)
    k = h / f["OS/2"].sCapHeight
    C, cur = [], []
    for op, a in pen.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op == "qCurveTo":
            if a[-1] is None:                    # a round contour with no point on the curve: start half way between two handles
                a = a[:-1]; cur = [((a[-1][0] + a[0][0]) / 2, (a[-1][1] + a[0][1]) / 2)]; a = (*a, cur[0])
            P = [cur[-1], *a]
            on = []
            for i in range(1, len(P) - 1):        # implied on-curve points
                e = P[i + 1] if i == len(P) - 2 else ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)
                on.append((P[i], e))
            s = cur[-1]
            for c, e in on:
                cur += [((1 - t) ** 2 * s[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]) for t in (.34, .67, 1)]
                s = e
        elif op == "curveTo":
            s = cur[-1]; c1, c2, e = a
            cur += [tuple((1 - t) ** 3 * s[i] + 3 * t * (1 - t) ** 2 * c1[i] + 3 * t * t * (1 - t) * c2[i] + t ** 3 * e[i] for i in (0, 1)) for t in (.25, .5, .75, 1)]
        elif op in ("closePath", "endPath"):
            if math.dist(cur[0], cur[-1]) < 1:
                cur = cur[:-1]
            C.append([(x * k - g.width * k / 2, y * k) for x, y in cur])
    # contours of one glyph may overlap (the bars of A, E, F): join those that turn the same way, cut out the others
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    area = lambda P: sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2
    sg = area(max(C, key=lambda p: abs(area(p)))) > 0
    S = unary_union([Polygon(c).buffer(0) for c in C if (area(c) > 0) == sg])
    for c in C:
        if (area(c) > 0) != sg:
            S = S.difference(Polygon(c).buffer(0))
    m = None
    for p in getattr(S, "geoms", [S]):
        p = p.simplify(h * .004)
        q = extrude(list(p.exterior.coords)[:-1], d, bevel, holes=[list(i.coords)[:-1] for i in p.interiors])
        m = q if m is None else join([m, q])
    return m, g.width * k


def letters(m, s, h, mt, x=0, y=0, z=0, d=.3, sp=1.0):
    G = [glyph(c, h, d) if c != " " else (None, h * .35) for c in s]
    w = sum(a for _, a in G) * sp
    p = -w / 2
    for g, a in G:
        if g is not None:
            m.add(g.move(x + p + a * sp / 2, y, z), mt)
        p += a * sp
    return w


def tree(seed=0, h=7.5, r=3.4, grate=True):
    m = Model(); R = random.Random(seed)
    pts = [(0, 0, 0), (.08, h * .3, .05), (-.06, h * .62, .1), (.05, h, 0)]
    m.add(tube(pts, .42, 10, taper=[1.25, .85, .7, .5]), "bark")
    for k in range(4):
        a = k * 1.7 + R.random()
        m.add(tube([(0, h * .62, 0), (math.sin(a) * .9, h * .8, math.cos(a) * .9), (math.sin(a) * 1.7, h * .98, math.cos(a) * 1.7)], .18, 7, taper=[1, .8, .5]), "bark")
    for k in range(11):
        a, e = k * 2.4 + R.random(), R.uniform(-.25, 1)
        q = sphere(R.uniform(.5, .66) * r, R.uniform(.42, .54) * r, None, 14, 9)
        q.V = q.V * (1 + .05 * np.sin(q.V[:, :1] * 3.1 + k) * np.cos(q.V[:, 2:] * 2.7))
        d = r * .58 * math.sqrt(max(0, 1 - max(0, e) ** 2))
        m.add(q.move(math.sin(a) * d, h + r * .2 + e * r * .72, math.cos(a) * d), ("leafA", "leafB", "leafC")[k % 3])
    if grate:
        m.add(lathe([(.7, 0), (.7, .06), (1.5, .06), (1.5, 0)], 24), "iron")
        m.add(cyl(.72, h=.03, seg=20), "p_brown")
    return m


def lamp_post(h=14):
    m = Model()
    m.add(lathe([(0, 0), (.55, 0), (.55, .25), (.38, .4), (.34, 1.4), (.24, 1.7), (.16, 2), (.13, h - 1)], 16), "p_green")
    m.add(tube([(0, h - 1.1, 0), (0, h - .2, .1), (0, h + .3, .7), (0, h + .35, 1.5), (0, h + .1, 2.1)], .12, 10), "p_green")
    m.add(lathe([(.12, .55), (.3, .42), (.62, .05), (.66, 0)], 18).move(0, h - .35, 2.1), "p_green")
    m.add(sphere(.42, .3, .42, 14, 8).move(0, h - .38, 2.1), "lamp_on")
    return m


def traffic_light(h=11):
    m = Model()
    m.add(lathe([(0, 0), (.5, 0), (.5, .3), (.22, .5), (.18, h)], 14), "p_dark")
    m.add(box([1.3, 3.4, .9], .12).move(0, h - 1.2, .55), "p_black")
    for k, c in enumerate(("lamp_red", "p_yellow", "f_green")):
        m.add(cyl(.36, h=.16, seg=18).rot(90, 0, 0).move(0, h - .2 - k, 1.0), c)
        m.add(lathe([(.42, 0), (.42, .5)], 14, 90, 270).rot(90, 0, 0).move(0, h - .2 - k, .98), "p_black")
    return m


def hydrant():
    m = Model()
    m.add(lathe([(0, 0), (.5, 0), (.5, .15), (.34, .2), (.34, 1.35), (.42, 1.4), (.42, 1.5), (.3, 1.75), (.1, 1.92), (.1, 2.05), (0, 2.05)], 18), "p_red")
    for a in (90, -90, 0):
        m.add(cyl(.18, h=.5, seg=12, bevel=.03).rot(90, 0, 0).move(0, 1.05, 0).rot(0, a, 0), "p_yellow")
    return m


def bench():
    m = Model()
    for x in (-1.9, 1.9):
        m.add(tube([(x, 0, .65), (x, 1.3, .6), (x, 1.35, -.45), (x, 2.9, -.85)], .09, 8), "iron"); m.add(tube([(x, 0, -.7), (x, 1.35, -.45)], .09, 8), "iron")
    for k in range(4):
        m.add(box([4.8, .14, .26], .03).move(0, 1.48, .55 - .32 * k), "oak")
    for k in range(3):
        m.add(box([4.8, .3, .12], .03).rot(-14, 0, 0).move(0, 1.9 + .42 * k, -.55 - .11 * k), "oak")
    return m


def bin_():
    m = Model()
    m.add(lathe([(0, 0), (.62, 0), (.72, 2.1), (.78, 2.15), (.78, 2.3), (.55, 2.3), (.5, 1.9)], 20), "p_green")
    for k in range(16):
        a = 2 * PI * k / 16
        m.add(box([.12, 1.8, .06], .02).move(0, 1.05, .71).rot(0, math.degrees(a), 0), "oak")
    return m


def postbox():
    m = Model()
    for x in (-.5, .5):
        for z in (-.4, .4):
            m.add(box([.16, .6, .16]).move(x, .3, z), "p_dark")
    P = [(-.6, .5), (.6, .5), (.6, 2.3)] + [(.6 * math.cos(t), 2.3 + .6 * math.sin(t)) for t in np.linspace(.2, PI - .2, 9)] + [(-.6, 2.3)]
    m.add(extrude(P, 1.3, .05).rot(0, 90, 0), "p_blue")
    m.add(box([.9, .1, .1], .02).move(0, 2.35, .62), "p_white")
    return m


def planter(w=2.4, seed=0):
    m = Model(); R = random.Random(seed)
    m.add(loft([[(x * w / 2 * s, y, z * .7 * s) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, s in ((0, .86), (1.4, 1), (1.4, .9), (1.15, .88))]), "p_cream")
    for k in range(int(9 * w)):
        m.add(sphere(R.uniform(.25, .42), None, None, 9, 6).move(R.uniform(-.42, .42) * w, 1.45 + R.uniform(0, .45), R.uniform(-.4, .4)), R.choice(("leafA", "leafB", "leafC")))
    for k in range(int(6 * w)):
        m.add(sphere(.15, .12, .15, 8, 5).move(R.uniform(-.42, .42) * w, 1.95 + R.uniform(0, .25), R.uniform(-.4, .45)), R.choice(("f_flower", "f_lemon", "p_white", "f_apple")))
    return m


def table(r=1.25, h=2.35, cloth=None, cup=True):
    m = Model()
    m.add(cyl(r, h=.16, seg=28, bevel=.04, y0=h - .16), cloth or "oak")
    m.add(cyl(.11, h=h - .2, seg=10), "iron"); m.add(lathe([(0, 0), (.7, 0), (.66, .1), (.12, .2)], 20), "iron")
    if cup:
        m.add(mug(.26, "china"), "china") if False else m.merge(mug(.24), (.4, h, .3)); m.merge(mug(.24), (-.45, h, -.2), 140)
        m.add(cyl(.13, h=.42, seg=12).move(0, h, -.5), "p_red"); m.add(cyl(.13, h=.36, seg=12).move(.05, h, -.1), "p_yellow")
    return m


def chair(c="p_red"):
    m = Model()
    for x in (-.55, .55):
        m.add(tube([(x, 0, .55), (x * .95, 1.35, .5)], .07, 7), "iron"); m.add(tube([(x, 0, -.62), (x * .95, 1.35, -.5), (x * .95, 2.9, -.68)], .07, 7), "iron")
    m.add(box([1.3, .14, 1.25], .06).move(0, 1.42, 0), c); m.add(box([1.25, .75, .1], .05).rot(-6, 0, 0).move(0, 2.5, -.63), c)
    return m


def mug(r=.25, mt="china"):
    """a cup of coffee with an ear"""
    m = Model()
    m.add(lathe([(0, 0), (r * .62, 0), (r * .8, r * .25), (r, r * 1.1), (r, r * 1.75), (r * .88, r * 1.75), (r * .86, r * 1.35)], 26), mt)
    m.add(cyl(r * .87, h=.02 * r, seg=26, y0=r * 1.48), "coffee")
    m.add(tube([(r * .9, r * 1.5, 0), (r * 1.4, r * 1.45, 0), (r * 1.5, r * .95, 0), (r * 1.2, r * .55, 0), (r * .82, r * .5, 0)], r * .13, 8), mt)
    return m


def umbrella(h=7.2, r=2.7, a="cloth_red", b="cloth_white"):
    m = Model()
    m.add(cyl(.09, h=h, seg=10), "oak"); m.add(lathe([(0, 0), (.8, 0), (.8, .2), (.2, .35), (0, .35)], 20), "steel_dark")
    for k in range(8):
        a0, a1 = k * PI / 4, (k + 1) * PI / 4
        m.add(sheet(lambda u, v: ((lambda a_, q: (q * math.sin(a_), h - 1.5 * v ** 1.25 - .0, q * math.cos(a_)))(a0 + (a1 - a0) * u, r * v * (1 - .05 * math.sin(PI * u) * v) + .01)), 3, 5, .05), (a, b)[k % 2])
        m.add(sheet(lambda u, v: ((lambda a_, q: (q * math.sin(a_), h - 1.5 - .42 * v, q * math.cos(a_)))(a0 + (a1 - a0) * u, r * (1 - .05 * math.sin(PI * u)) + .01)), 3, 1, .04), (a, b)[k % 2])
    m.add(sphere(.14, None, None, 10, 6).move(0, h + .05, 0), "gold")
    return m


def car(c="p_red", seed=0):
    """a small parked car, front +z, 12 long"""
    m = Model()
    lo = [(-5.8, 1.0), (5.7, 1.0), (5.9, 1.6), (5.8, 2.6), (5.2, 3.0), (2.6, 3.35), (-3.9, 3.4), (-5.7, 3.1), (-5.95, 2.0)]
    for s in (1,):
        m.add(extrude(lo, 5.4, .28).basis(ZY_), c)
    up = [(-4.1, 3.3), (2.8, 3.3), (1.0, 5.3), (-2.7, 5.35)]
    m.add(extrude(up, 4.7, .3).basis(ZY_), c)
    gl = [(-3.45, 3.5), (2.0, 3.5), (.75, 4.95), (-2.45, 5.0)]
    m.add(extrude(gl, 4.78, 0).basis(ZY_), "screen")
    for x in (-2.4, 2.4):
        m.add(box([.05, 1.7, .22], .01).move(x, 4.2, -.7), c)
    fr = [(-2.05, 3.55), (2.05, 3.55), (1.8, 4.95), (-1.8, 4.95)]
    m.add(extrude(fr, .06, 0).rot(-41.5, 0, 0, about=(0, 4.25, 0)).move(0, .0, 1.93), "screen"); m.add(extrude(fr, .06, 0).rot(33.5, 0, 0, about=(0, 4.25, 0)).move(0, 0, -3.52), "screen")
    for x in (-1, 1):
        for z in (3.55, -3.6):
            w = Model()
            w.add(lathe([(.0, -.42), (.95, -.42), (1.08, -.3), (1.08, .3), (.95, .42), (.0, .42)], 24).rot(0, 0, 90), "rubber")
            w.add(lathe([(0, .08), (.3, .06), (.55, -.03), (.66, .03), (.68, 0), (.68, -.1)], 20).move(0, .43, 0).rot(0, 0, -90 * x), "chrome")
            m.merge(w, (x * 2.45, 1.08, z))
        m.add(sphere(.46, .36, .16, 14, 8).move(x * 1.9, 2.35, 5.78), "china"); m.add(box([.9, .4, .12], .05).move(x * 1.95, 2.45, -5.86), "lamp_red")
        m.add(box([.12, .14, .5], .04).move(x * 2.72, 2.9, -.5), "chrome"); m.add(box([.5, .36, .22], .08).move(x * 2.85, 3.75, 1.9), c)
    for z in (5.85, -5.95):
        m.add(box([5.3, .5, .3], .1).move(0, 1.35, z), "chrome")
    return m


ZY_ = [[0, 0, 1], [0, 1, 0], [1, 0, 0]]


def ball(r=.62, name="ball"):
    m = Model()
    s = sphere(r, None, None, 36, 24)
    a = np.degrees(np.arctan2(s.V[s.F].mean(1)[:, 0], s.V[s.F].mean(1)[:, 2])) % 360
    y = s.V[s.F].mean(1)[:, 1] / r
    k = (a // 60).astype(int) % 6
    col = np.where(np.abs(y) > .93, 9, k)
    for v, mt in ((0, "f_apple"), (1, "p_white"), (2, "p_blue"), (3, "p_white"), (4, "p_yellow"), (5, "p_white"), (9, "p_white")):
        F = s.F[col == v]
        if len(F):
            m.add(Mesh(s.V, F, None, 180), mt)
    return m
