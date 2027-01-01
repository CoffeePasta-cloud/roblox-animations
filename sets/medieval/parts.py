"""Shared pieces for the medieval sets and the small props (barrel, crate, torch, candle, halberd, sword, staff ...)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.meshkit import *  # noqa
import tools.medieval_mats  # noqa

OUT = "/assets/medieval/"


def uvplane(w, h, z=0, outline=None, tile=(1, 1)):
    """a flat picture facing +z, bottom middle at the origin; outline: cut to this polygon (same coordinates)"""
    P = outline or [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    P = [tuple(p) for p in P]
    if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) < 0:
        P = P[::-1]
    T = tri2d(P)
    V = [(x, y, z) for x, y in P]
    uv = np.array([[((P[i][0] + w / 2) / w * tile[0], P[i][1] / h * tile[1]) for i in t] for t in T], float)
    return Mesh(V, T, uv, 0)


def scatter(rng, a, b):
    return rng.uniform(a, b)


# ---------- architecture ----------
def pillar(m, x, z, h=18, r=1.0, mt="castle_trim"):
    """a bundled Gothic pier: octagonal plinth, moulded base, round core with four shafts, leafy capital"""
    oct_ = lathe([(0, 0), (r * 1.75, 0), (r * 1.75, .9), (r * 1.6, 1.1), (0, 1.1)], 8, crease=20).rot(0, 22.5, 0)
    m.add(oct_.move(x, 0, z), "castle_dark")
    m.add(lathe([(r * 1.5, 1.05), (r * 1.5, 1.25), (r * 1.35, 1.35), (r * 1.25, 1.5), (r * 1.32, 1.65), (r * 1.18, 1.85), (r * 1.0, 1.95)], 28).move(x, 0, z), mt)
    m.add(cyl(r * .88, h=h - 4, seg=24, y0=1.8, caps=False).move(x, 0, z), mt)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        m.add(cyl(r * .30, h=h - 4, seg=12, y0=1.8, caps=False).move(x + r * .92 * math.sin(a), 0, z + r * .92 * math.cos(a)), mt)
    m.add(lathe([(r * 1.02, h - 2.45), (r * 1.34, h - 2.35), (r * 1.34, h - 2.2), (r * 1.05, h - 2.05), (r * 1.12, h - 1.5), (r * 1.5, h - .95), (r * 1.55, h - .8)], 28).move(x, 0, z), mt)
    for i in range(12):        # leaves
        a = 30 * i
        leaf = grid(lambda u, v: ((u - .5) * .52 * (1 - v ** 3 * .8), v * 1.05, .10 * math.sin(PI * u) + .36 * v ** 3), 4, 6)
        leaf = leaf + leaf.copy().flip().move(0, 0, -.04)
        m.add(leaf.move(0, h - 2.05, r * 1.16).rot(0, a, 0).move(x, 0, z), "gold" if i % 2 else mt)
    m.add(lathe([(0, h - .85), (r * 1.75, h - .85), (r * 1.9, h - .65), (r * 1.9, h - .2), (r * 1.8, h), (0, h)], 8, crease=20).rot(0, 22.5, 0).move(x, 0, z), "castle_dark")


def banner(w=3.2, h=8, main="velvet_blue", trim="gold", emblem=True, seed=1, tail="swallow"):
    """cloth banner hanging from y 0 down, front +z, on a gold rod"""
    m = Model()
    def f(u, v, k=1.0, o=0):
        x = (u - .5) * w * k
        b = -h * v - (.9 * (1 - abs(2 * u - 1)) * v ** 6 if tail == "point" else -.9 * (1 - abs(2 * u - 1)) * v ** 6)
        return (x, b, .10 * math.sin(u * 9 + seed) * (.25 + v) + .05 * math.sin(v * 7 + seed * 2) + o)
    m.add(sheet(f, 18, 22, .07), main)
    for s in (0, 1):
        m.add(sheet(lambda u, v: f(-.02 + .095 * u if s == 0 else .925 + .095 * u, v, 1.0, 0), 2, 22, .12), trim)
    m.add(sheet(lambda u, v: f(.075 + .85 * u, .955 + .055 * v), 14, 2, .12), trim)
    m.add(tube([(-w / 2 - .35, .10, 0), (w / 2 + .35, .10, 0)], .09, 10), "gold_dark")
    for s in (1, -1):
        m.add(sphere(.19, seg=14, rings=10).move(s * (w / 2 + .42), .10, 0), "gold")
    for i in range(4):
        m.add(torus(.13, .035, 14, 6).rot(0, 0, 90).move(-w / 2 + .3 + i * (w - .6) / 3, .07, 0), "gold")
    if emblem:
        from characters.medieval import crest
        for q, mt in crest(2.5 * w / 3.2):
            q.V[:, 2] = q.V[:, 2] * 1.3
            m.add(q.move(0, -h * .42, .24), mt)
    return m


def flame(m, x, y, z, s=1.0, seed=0):
    def fl(r, h, mt, tw):
        p = lathe([(0, 0), (r * .62, h * .06), (r, h * .24), (r * .82, h * .48), (r * .42, h * .74), (0, h)], 12)
        p.warp(lambda V: V + np.stack([.10 * s * np.sin(V[:, 1] / s * 5 + seed) * (V[:, 1] / h), 0 * V[:, 0], .08 * s * np.cos(V[:, 1] / s * 4 + seed) * (V[:, 1] / h)], 1))
        m.add(p.move(x, y, z), mt)
    fl(.17 * s, .72 * s, "flame", 1)
    fl(.10 * s, .42 * s, "flame_core", 1)


def candle(m, x, y, z, h=.8, r=.13, seed=0):
    m.add(lathe([(0, 0), (r, 0), (r * .97, h - .06), (r * .8, h), (0, h - .05)], 14).move(x, y, z), "wax")
    rng = random.Random(seed)
    for i in range(3):
        a = rng.uniform(0, 6.28)
        l = rng.uniform(.15, .45) * h
        m.add(sphere(.035, l / 2, .035, 8, 6).move(x + r * math.sin(a), y + h - l / 2 - .03, z + r * math.cos(a)), "wax")
    m.add(cyl(.015, h=.1, seg=6).move(x, y + h - .05, z), "black_plain")
    flame(m, x, y + h + .02, z, .55, seed)


def candelabra(h=5.2):
    """floor candle stand with five arms"""
    m = Model()
    m.add(lathe([(0, 0), (1.0, 0), (1.02, .12), (.7, .25), (.35, .35), (.16, .7), (.12, 1.4), (.22, 1.6), (.22, 1.7), (.11, 1.9), (.10, h - 1.2), (.24, h - 1.0), (.24, h - .9), (.10, h - .75), (.10, h - .1), (0, h - .1)], 20), "gold_dark")
    for i in range(3):
        a = 120 * i + 30
        m.add(sphere(.2, .14, .28, 12, 8).move(0, .12, .95).rot(0, a, 0), "gold")
    for i in range(5):
        if i < 4:
            a = math.radians(90 * i + 45)
            P = [(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.08, h - 1.0), (.45, h - 1.25), (.85, h - 1.05), (.95, h - .65), (.95, h - .45))]
            m.add(tube(P, .05, 8), "gold")
            x, y, z = P[-1]
        else:
            x, y, z = 0, h - .12, 0
        m.add(lathe([(0, 0), (.10, 0), (.24, .08), (.26, .14), (.18, .12), (0, .10)], 16).move(x, y, z), "gold")
        candle(m, x, y + .1, z, .75, .12, i)
    return m


def chandelier(R=3.2, n=12):
    """iron-and-gold wheel on chains; origin at the ring's height, chains go up to y +9"""
    m = Model()
    for r, y, t in ((R, 0, .14), (R, .55, .09), (R * .45, 1.9, .09)):
        m.add(torus(r, t, 48, 10).move(0, y, 0), "gold_dark" if t > .1 else "gold")
    for i in range(n):
        a = 2 * PI * i / n
        s, c = math.sin(a), math.cos(a)
        m.add(cyl(.05, h=.6, seg=8).move(R * s, -.02, R * c), "gold")
        m.add(lathe([(0, 0), (.12, 0), (.27, .1), (.29, .17), (.2, .14), (0, .12)], 16).move(R * s, .58, R * c), "gold")
        candle(m, R * s, .68, R * c, .7, .12, i)
        m.add(sphere(.11, .18, .11, 10, 8).move(R * s, -.25, R * c), "gem_cyan")
    for i in range(6):
        a = 2 * PI * (i + .5) / 6
        m.add(tube([(R * math.sin(a), .1, R * math.cos(a)), (R * .8 * math.sin(a), 1.2, R * .8 * math.cos(a)), (R * .45 * math.sin(a), 1.9, R * .45 * math.cos(a))], .05, 8), "gold")
        m.add(tube([(R * .45 * math.sin(a), 1.9, R * .45 * math.cos(a)), (.1 * math.sin(a), 4.2, .1 * math.cos(a))], .03, 6), "gold_dark")
    m.add(sphere(.3, seg=14, rings=10).move(0, 4.25, 0), "gold")
    m.add(cyl(.05, h=4.9, seg=8, y0=4.3), "iron")
    return m


def torch():
    """wall torch: plate at z 0, flame in front"""
    m = Model()
    m.add(box([.5, 1.1, .1], .04).move(0, 0, .05), "iron")
    m.add(tube([(0, -.2, .1), (0, -.25, .4), (0, .0, .62)], .06, 8), "iron")
    m.add(lathe([(0, 0), (.08, 0), (.12, .7), (.2, 1.0), (.17, 1.0), (0, .9)], 14).rot(12, 0, 0).move(0, -.35, .5), "oak")
    m.add(torus(.17, .035, 18, 8).rot(12, 0, 0).move(0, .35, .66), "iron")
    m.add(sphere(.19, .12, .19, 12, 8).move(0, .66, .72), "black_plain")
    flame(m, 0, .66, .72, 1.25, 2)
    return m


def crystal_altar():
    """the Crystal: a huge egg-shaped blue stone held by four gold claws on a marble pedestal; stone centre at y 6.4"""
    m = Model()
    for r, y, h in ((4.2, 0, .5), (3.5, .5, .5), (2.8, 1.0, .5)):
        m.add(lathe([(0, y), (r, y), (r, y + h - .08), (r - .08, y + h), (0, y + h)], 8, crease=20).rot(0, 22.5, 0), "marble")
        m.add(lathe([(r - .02, y + .16), (r + .04, y + .18), (r + .04, y + .27), (r - .02, y + .29)], 8, crease=20).rot(0, 22.5, 0), "gold")
    m.add(lathe([(1.5, 1.45), (1.5, 1.75), (1.25, 1.95), (1.0, 2.3), (.95, 2.9), (1.15, 3.2), (1.5, 3.4), (1.55, 3.65), (1.3, 3.75), (0, 3.75)], 32), "marble_dark")
    for y, r in ((1.85, 1.38), (3.32, 1.36)):
        m.add(torus(r, .09, 36, 8).move(0, y, 0), "gold")
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        m.add(tube([(1.18 * math.sin(a), 2.0, 1.18 * math.cos(a)), (.99 * math.sin(a), 2.6, .99 * math.cos(a)), (1.22 * math.sin(a), 3.2, 1.22 * math.cos(a))], .06, 8), "gold")
    for i in range(4):
        a = 90 * i + 45
        P = [(0, 3.7, .9), (0, 3.85, 1.55), (0, 4.6, 2.05), (0, 5.5, 2.2), (0, 6.2, 2.03), (0, 6.6, 1.72)]
        m.add(tube(P, .2, 10, taper=[1, 1.25, 1, .85, .6, .15]).rot(0, a, 0), "gold")
        m.add(sphere(.3, seg=14, rings=10).move(0, 3.95, 1.5).rot(0, a, 0), "gold")
        m.add(sphere(.16, seg=12, rings=8).move(0, 3.97, 1.76).rot(0, a, 0), "gem_red")
    return m


def crystal_egg():
    """the stone by itself, origin at its centre: cut facets, egg-shaped, lighter toward the top"""
    m = Model()
    prof = [(0, -2.6), (.72, -2.35), (1.35, -1.6), (1.72, -.6), (1.70, .45), (1.38, 1.5), (.85, 2.4), (.35, 2.95), (0, 3.1)]
    n = 10
    R = []
    for k, (r, y) in enumerate(prof):
        R.append([(r * math.sin(2 * PI * (i + .5 * (k % 2)) / n), y, r * math.cos(2 * PI * (i + .5 * (k % 2)) / n)) for i in range(n)])
    V = np.concatenate(R[1:-1] + [[(0, prof[0][1], 0), (0, prof[-1][1], 0)]])
    F, L = [], len(prof) - 2
    for k in range(L - 1):
        for i in range(n):
            j = (i + 1) % n
            a, b, c, d = k * n + i, k * n + j, (k + 1) * n + i, (k + 1) * n + j
            F += ([(a, b, c), (b, d, c)] if k % 2 else [(a, b, d), (a, d, c)])
    for i in range(n):
        j = (i + 1) % n
        F += [(L * n, j, i), ((L - 1) * n + i, (L - 1) * n + j, L * n + 1)]
    q = Mesh(V, F, crease=0)
    rng = random.Random(3)
    g = fnormals(q.V[q.F])
    g /= np.linalg.norm(g, axis=1)[:, None]
    li = .42 + .5 * np.clip(g @ np.array([.45, .75, .48]), 0, 1) + np.array([rng.uniform(-.13, .13) for _ in F])
    col = np.ones((len(F), 3, 3)) * li[:, None, None]
    col[..., 0] *= .8 + .5 * np.clip(g @ np.array([-.5, .6, .6]), 0, 1)[:, None]
    q.col = col
    m.add(q, "crystal")
    return m


# ---------- things ----------
def barrel(h=3.4, r=1.25, lid=True, eyes=False):
    """staves, iron hoops, a lid; eyes: a gap under the lid (for somebody to look out of)"""
    m = Model()
    rng = random.Random(7)
    n = 16
    gap = (h * .60, h * .76) if eyes else None
    for i in range(n):
        a = 360 * i / n
        prof = [(r * (.82 + .18 * math.sin(PI * (.12 + .76 * k / 8))), h * k / 8) for k in range(9)]
        w = 2 * math.sin(PI / n) * .985
        def stave(y0, y1):
            P = [(np.interp(y, [q[1] for q in prof], [q[0] for q in prof]), y) for y in np.linspace(y0, y1, 9)]
            rings = [[(-q * w / 2, y, q * .997), (0, y, q * 1.012), (q * w / 2, y, q * .997), (q * w / 2 * .88, y, q * .88), (-q * w / 2 * .88, y, q * .88)] for q, y in P]
            return fix_out(loft(rings, crease=30))
        face = gap and (a < 50 or a > 310)
        for y0, y1 in (((0, gap[0]), (gap[1], h)) if face else ((0, h),)):
            m.add(stave(y0, y1).uvbox().rot(0, a, 0).tint(lo=.82, hi=1.08), "oak")
    for y, t in ((.10, .2), (.24, .2), (.80 if eyes else .76, .2), (.90, .2)):
        rr = np.interp(y * h, [q[1] for q in prof], [q[0] for q in prof])
        m.add(lathe([(rr + .0, y * h - .11), (rr + .055, y * h - .11), (rr + .055, y * h + .11), (rr + .0, y * h + .11)], 40), "iron")
        for i in range(4):
            a = math.radians(90 * i + 11)
            m.add(sphere(.05, seg=8, rings=6).move((rr + .06) * math.sin(a), y * h, (rr + .06) * math.cos(a)), "steel_dark")
    for y in ((h - .16, .12) if lid else (.12,)):
        m.add(cyl(r * .84, h=.1, seg=32).uvbox().move(0, y, 0), "planks")
    if eyes:
        m.add(cyl(r * .80, h=h * .3, seg=24, caps=False).flip().move(0, h * .53, 0), "black_flat")
    return m


def crate(s=2.4):
    m = Model()
    rng = random.Random(3)
    m.add(box([s - .24, s - .24, s - .24]).move(0, s / 2, 0), "planks")
    for ax in range(3):
        for a in (-1, 1):
            for b in (-1, 1):
                sz = [.3, .3, .3]
                sz[ax] = s - (.61 if ax != 1 else 0)
                o = [(s / 2 - .15) * a] * 3
                u, v = [k for k in range(3) if k != ax]
                p = [0, 0, 0]
                p[u], p[v] = a * (s / 2 - .15), b * (s / 2 - .15)
                m.add(box(sz, .03).uvbox(turn=ax != 1).move(p[0], p[1] + s / 2, p[2]).tint(lo=.85, hi=1.05), "oak")
    for r in range(4):
        q = box([.26, s * 1.16, .10], .02).uvbox().rot(0, 0, 45).move(0, s / 2, s / 2 - .09)
        q.V[:, 0] = np.clip(q.V[:, 0], -s / 2 + .31, s / 2 - .31)
        q.V[:, 1] = np.clip(q.V[:, 1], .31, s - .31)
        m.add(q.rot(0, 90 * r, 0), "oak")
    return m


def halberd(L=8.2):
    """origin at the grip, 3.2 studs above the butt; blade toward +x"""
    m = Model()
    y0, y1 = -3.2, L - 3.2
    m.add(cyl(.085, h=L, seg=12, y0=y0), "darkwood")
    m.add(lathe([(0, y0 - .28), (.05, y0 - .2), (.11, y0), (.11, y0 + .3), (.085, y0 + .32)], 12), "steel_dark")
    m.add(lathe([(.09, y1 - 1.0), (.14, y1 - .98), (.15, y1 + .05), (.10, y1 + .2), (.0, y1 + .2)], 12), "steel_dark")
    blade = [(.08, -.55), (.55, -.85), (1.05, -.62), (1.22, 0), (1.05, .62), (.55, .85), (.35, .42), (.08, .35)]
    m.add(extrude(blade, .09, .035).move(0, y1 - .45, 0), "steel")
    m.add(extrude([(-.08, .25), (-.5, .12), (-1.0, -.35), (-.55, -.12), (-.08, -.2)], .09, .03).move(0, y1 - .4, 0), "steel")
    m.add(extrude([(-.13, 0), (-.16, .4), (0, 1.5), (.16, .4), (.13, 0)], .10, .045).move(0, y1 + .1, 0), "steel")
    for y in (-1.3, -.4, .5):
        m.add(torus(.095, .025, 14, 6).move(0, y, 0), "gold")
    for s in (1, -1):        # blue tassel
        m.add(tube([(0, y1 - 1.05, .1 * s), (.05, y1 - 1.5, .2 * s), (.02, y1 - 1.95, .17 * s)], .07, 8, taper=[.6, 1, 1.5]), "cloth_blue")
    return m


def greatsword(L=7.4):
    """taller than its owner: origin at the grip's middle, blade up +y, flat side +z"""
    m = Model()
    b0 = .95
    outline = [(-.42, 0), (-.46, .5), (-.36, 1.1), (-.38, L * .55), (-.34, L - 1.9), (0, L - 1.1), (.34, L - 1.9), (.38, L * .55), (.36, 1.1), (.46, .5), (.42, 0)]
    m.add(extrude(outline, .17, .08).move(0, b0, 0), "steel")
    for s in (1, -1):
        m.add(box([.13, L - 2.8, .03], .012).move(0, b0 + (L - 2.8) / 2 + .2, s * .088), "steel_dark")
        m.add(extrude([(0, -.3), (.2, 0), (0, .3), (-.2, 0)], .05, .015).move(0, b0 + .45, s * .10), "gold")
    m.add(extrude([(-1.25, .10), (-1.35, .42), (-1.05, .30), (-.3, .2), (.3, .2), (1.05, .30), (1.35, .42), (1.25, .10), (.4, -.14), (-.4, -.14)], .30, .07).move(0, b0 - .12, 0), "gold")
    for s in (1, -1):
        m.add(gem_(.16, .1).rot(0, 0 if s > 0 else 180, 0).move(0, b0 - .07, s * .13), "gem_red")
    m.add(cyl(.12, h=1.75, seg=14, y0=-.9), "leather_dark")
    for i in range(9):
        m.add(torus(.122, .022, 14, 6).rot(12, 0, 0).move(0, -.75 + i * .18, 0), "leather_red")
    m.add(sphere(.24, seg=16, rings=10).move(0, -1.05, 0), "gold")
    m.add(gem_(.12, .08).move(0, -1.05, .2), "gem_red")
    return m


def gem_(r, d):
    from characters.medieval import gem
    return gem(r, d)


def staff():
    """the summoner's: pale twisted wood, a silver crescent holding a cyan stone; origin at the grip"""
    m = Model()
    P = [(.05 * math.sin(t * 9), -3.4 + 6.4 * t, .05 * math.cos(t * 7)) for t in np.linspace(0, 1, 22)]
    m.add(tube(P, .10, 10), "oak_light")
    m.add(tube([(p[0] + .10 * math.cos(i * 1.1), p[1], p[2] + .10 * math.sin(i * 1.1)) for i, p in enumerate(P)], .035, 6), "steel")
    mo = [(.95 * math.cos(t), .95 * math.sin(t)) for t in np.linspace(-PI / 2 - 1.95, -PI / 2 + 1.95, 30)]
    mi = [(.80 * math.cos(t), .26 + .84 * math.sin(t)) for t in np.linspace(-PI / 2 + 1.80, -PI / 2 - 1.80, 30)]
    m.add(extrude(mo + mi, .16, .05).move(0, 3.95, 0), "steel")
    m.add(sphere(.16, seg=12, rings=8).move(0, 3.0, 0), "steel")
    m.add(sphere(.34, .44, .34, 8, 6).move(0, 4.15, 0), "crystal_light")
    return m


def potato(shackle=True):
    """suspicious"""
    m = Model()
    rng = random.Random(2)
    p = sphere(.62, .78, .55, 28, 20)
    V = p.V
    V[:, 0] += .07 * np.sin(V[:, 1] * 3 + 1) + .03 * np.sin(V[:, 2] * 9 + V[:, 1] * 5)
    V[:, 2] += .04 * np.sin(V[:, 1] * 6) + .025 * np.sin(V[:, 0] * 11)
    m.add(p.move(0, .78, 0).tint(f=lambda T: .86 + .14 * np.sin(T[..., 0] * 7 + T[..., 1] * 5) * np.sin(T[..., 2] * 6 + 1)), "potato")
    for i in range(16):
        a, y = rng.uniform(.9, 5.4), rng.uniform(.25, 1.35)
        k = math.sqrt(max(.05, 1 - ((y - .78) / .78) ** 2))
        m.add(sphere(.05, .03, .03, 8, 6).rot(0, math.degrees(a), 0).move(.60 * k * math.sin(a), y, .535 * k * math.cos(a)), "potato_spot")
    for s in (1, -1):         # a very guilty face
        m.add(sphere(.125, .15, .05, 16, 10).move(s * .20, .98, .485), "white_plain")
        m.add(sphere(.055, .07, .03, 12, 8).move(s * .20 + .045, .96, .535), "black_plain")
        m.add(tube([(s * .08, 1.20, .50), (s * .20, 1.235, .49), (s * .33, 1.19, .44)], .024, 6), "potato_spot")
    m.add(tube([(-.13, .66, .555), (-.05, .635, .57), (.05, .665, .57), (.14, .64, .55)], .022, 6), "black_plain")
    if shackle:
        from characters.medieval import chain_links
        m.add(lathe([(.50, .24), (.60, .24), (.60, .42), (.50, .42)], 28, sz=.9), "iron")
        m.add(chain_links([(.58, .33, 0), (.8, .12, .1), (1.2, .05, .15), (1.9, .045, -.1)], .065, .021), "iron")
    return m


mat("potato", "#B8875A", normal="dirt_n.jpg", tile=3, bump=.5, flat=.2)
mat("potato_spot", "#8A6236", spec=.02)


def check(m, name, **k):
    return zfight(m, name=name, limit=10, **k)


PROPS = {"barrel": barrel, "barrel_eyes": lambda: barrel(eyes=True), "crate": crate, "halberd": halberd, "greatsword": greatsword, "staff": staff, "potato": potato, "torch": torch, "candelabra": candelabra,
         "chandelier": chandelier, "crystal_altar": crystal_altar, "crystal_egg": crystal_egg, "banner_blue": banner, "banner_red": lambda: banner(main="velvet_crimson", seed=4)}

if __name__ == "__main__":
    for k in sys.argv[1:] or PROPS:
        m = PROPS[k]()
        check(m, k)
        m.save(OUT + "props/" + k + ".glb")
        print(k, m.tris(), "triangles")
