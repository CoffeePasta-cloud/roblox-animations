"""The cast of the scarf-tamer world. Everything here (clothes, armour, hair, hats, the scarf) is built from scratch with tools/clothkit.py.

    .venv/bin/python characters/medieval.py [name ...]     # (re)build into assets/medieval/chars/<name>/
    from characters import medieval; medieval.look("rook") # the engine character entry
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.clothkit import *  # noqa

SIDE = (1, -1)


# ---------- the red scarf ----------
def scarf_wrap(R=.70, y=4.0, tilt=(0, 0), h=.17, w=.17, seed=1, bump=.018, n=72, squash=1.0, drop=None):
    """one turn of the scarf round the neck: a thick, soft tube with folds"""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    V, F, uv = [], [], []
    m = 18
    for i in range(n):
        a = 2 * PI * i / n
        rr = R * (1 + .025 * math.sin(3 * a + ph[0]))
        cy = y + math.sin(a) * tilt[0] + math.cos(a) * tilt[1] + .02 * math.sin(5 * a + ph[1]) + (drop(a) if drop else 0)
        for j in range(m):
            b = 2 * PI * j / m
            fold = 1 + .10 * math.sin(3 * b + 2 * a + ph[2]) * .6 + bump * 5 * math.sin(7 * a + 2 * b + ph[3]) * .5
            c, s = math.cos(b), math.sin(b)
            c, s = abs(c) ** .82 * (1 if c > 0 else -1), abs(s) ** .82 * (1 if s > 0 else -1)
            V.append(((rr + w * fold * c) * math.sin(a), cy + h * fold * s, (rr + w * fold * c) * math.cos(a) * squash))
    Lr, Lb = 2 * PI * (R + w), 2 * PI * (w + h) / 2
    for i in range(n):
        for j in range(m):
            i2, j2 = (i + 1) % n, (j + 1) % m
            a_, b_, c_, d_ = i * m + j, i2 * m + j, i2 * m + j2, i * m + j2
            F += [(a_, b_, c_), (a_, c_, d_)]
            u0, u1, v0, v1 = i / n * Lr, (i + 1) / n * Lr, j / m * Lb, (j + 1) / m * Lb
            uv += [[(v0, u0), (v0, u1), (v1, u1)], [(v0, u0), (v1, u1), (v1, u0)]]
    return fix_out(Mesh(V, F, np.array(uv), 180))


def scarf_tail(path, w=.34, t=.09, seed=1, curl=.03, n=26):
    """a hanging end: a thick knitted strip along points (x, y, z, turn degrees about y)"""
    P = np.array(path, float)
    U = np.linspace(0, 1, len(P))
    def at(u):
        q = [np.interp(u, U, P[:, k]) for k in range(4)]
        return q
    sec = []
    m = 14
    for j in range(m):      # rounded strip with a faint rib at both edges
        b = 2 * PI * j / m
        c, s = math.cos(b), math.sin(b)
        sec.append((abs(c) ** .5 * (1 if c > 0 else -1), abs(s) ** .6 * (1 if s > 0 else -1)))
    V, F, uv = [], [], []
    L = np.r_[0, np.cumsum([math.dist(at(i / n)[:3], at((i + 1) / n)[:3]) for i in range(n)])]
    for i in range(n + 1):
        u = i / n
        x, y, z, tr = at(u)
        a = math.radians(tr)
        # smooth the polyline
        if 0 < i < n:
            q0, q1 = at(u - .5 / n), at(u + .5 / n)
            x, y, z = ((q0[k] + q1[k]) / 2 for k in range(3))
        sw = 1 + .03 * math.sin(u * 9 + seed)
        for c, s in sec:
            dx, dz = c * w * sw, s * t + curl * math.sin(c * 2.2 + u * 5 + seed)
            V.append((x + dx * math.cos(a) + dz * math.sin(a), y, z - dx * math.sin(a) + dz * math.cos(a)))
    for i in range(n):
        for j in range(m):
            k = (j + 1) % m
            a_, b_, c_, d_ = i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j
            F += [(a_, b_, c_), (a_, c_, d_)]
            xa, xb = sec[j][0] * w, sec[k][0] * w
            uv += [[(xa, -L[i]), (xb, -L[i]), (xb, -L[i + 1])], [(xa, -L[i]), (xb, -L[i + 1]), (xa, -L[i + 1])]]
    for o, fl in ((0, 0), (n * m, 1)):
        for j in range(1, m - 1):
            f = (o, o + j, o + j + 1)
            F.append(f[::-1] if fl else f); uv.append([(sec[q - o][0] * w, sec[q - o][1] * t) for q in (f[::-1] if fl else f)])
    return fix_out(Mesh(V, F, np.array(uv), 65)), at


def fringe(at, w, seed=1, n=8, L=.26, r=.028):
    rng = random.Random(seed)
    x, y, z, tr = at(1)
    a = math.radians(tr)
    out = []
    for i in range(n):
        c = (i + .5) / n * 2 - 1
        X, Z = x + c * w * .9 * math.cos(a), z - c * w * .9 * math.sin(a)
        dx, dz, l = rng.uniform(-.05, .05), rng.uniform(-.03, .04), L * rng.uniform(.85, 1.15)
        p = [(X, y + .04, Z), (X + dx * .3, y - l * .35, Z + dz), (X + dx, y - l, Z + dz * .5)]
        out.append(tube(p, r, 6, taper=[1, 1.15, .75]))
        out.append(sphere(r * 1.5, seg=8, rings=6).move(X + dx * .1, y - .035, Z))
    return join(out)


def scarf(m):
    """two turns round the neck, a front end on his left, coming out from under the wrap, and a longer back end; m: a Model"""
    m.add(scarf_wrap(.70, 3.98, (.035, .0), .165, .19, 1, squash=.97), "scarf_red")
    m.add(scarf_wrap(.84, 3.80, (-.045, .04), .165, .19, 5, drop=lambda a: -.06 * max(0, math.cos(a)) - .03 * max(0, -math.cos(a)), squash=.84), "scarf_red")
    for path, sd in (([(.42, 3.86, .70, 10), (.47, 3.62, .765, 9), (.52, 3.35, .745, 6), (.55, 2.95, .735, 4), (.56, 2.45, .73, 2), (.57, 1.95, .755, 0)], 2),
                             ([(-.40, 3.84, -.70, 190), (-.45, 3.60, -.765, 188), (-.50, 3.3, -.745, 184), (-.52, 2.85, -.735, 180), (-.50, 2.2, -.745, 178), (-.47, 1.5, -.82, 176)], 7)):
        f, at = scarf_tail(path, .32, .075, sd)
        m.add(f, "scarf_red")
        for u0, u1 in ((.86, .885), (.915, .94)):     # two dark stripes near the end
            x, y, z, tr = at(u0)
            _, y2, z2, _ = at(u1)
            m.add(box([.665, y - y2, .20], .03).rot(0, tr, 0).move(x, (y + y2) / 2, (z + z2) / 2), "scarf_dark")
        m.add(fringe(at, .32, sd + 1), "scarf_red")
    return m


# ---------- people ----------
def rook():
    """Rook, 16, royal stable boy: patched moss tunic over a cream shirt, rope belt, worn boots, satchel, straw in his sandy hair, and the scarf"""
    w = Wardrobe("rook", "#EDBB90")
    p = w.p
    cream, moss, mossd, trou = "#EADFC6", "#6C8A50", "#4C6638", "#7A5C42"
    p.fill("torso", moss, tex="linen").fill("torso", mossd, 0, .12, "round", tex="linen")
    p.folds("torso", 4, .2, 0, 1.9, seed=3)
    p.shape("torso", "front", [(-.30, 2), (.30, 2), (0, 1.05)], cream, "linen", edge="#3F5530", ew=.045)        # open neck, laced
    for i in range(3):
        y = 1.72 - i * .2
        q = .20 - i * .06
        p.line("torso", "front", [(-q - .04, y + .04), (q + .04, y - .10)], "#5B3A22", .03).line("torso", "front", [(q + .04, y + .04), (-q - .04, y - .10)], "#5B3A22", .03)
    p.line("torso", ["front", "back"], [(-.93, 0), (-.93, 2)], "#3F5530", .018, .07).line("torso", ["front", "back"], [(.93, 0), (.93, 2)], "#3F5530", .018, .07)
    p.shape("torso", "front", [(-.78, .62), (-.34, .58), (-.30, .98), (-.74, 1.02)], "#A5793F", "linen").line("torso", "front", [(-.75, .65), (-.37, .61), (-.33, .95), (-.71, .99)], "#F0DDB0", .022, .08, True)
    p.fill("arms", cream, .95, 2, tex="linen").folds("arms", 6, .17, 1.0, 1.95, seed=5)
    p.fill("legs", trou, tex="linen").folds("legs", 5, .2, .9, 1.9, seed=8)
    p.shape("lleg", "front", [(-.3, .98), (.26, 1.02), (.28, 1.45), (-.27, 1.42)], "#587098", "linen").line("lleg", "front", [(-.27, 1.01), (.23, 1.05), (.25, 1.42), (-.24, 1.39)], "#E9DDBE", .022, .08, True)
    p.grime("legs", .35, .7, 1.5).grime("torso", .18, 0, .5)
    p.shade()
    # sleeves rolled above the elbow: two soft rolls
    w.both("arm", lambda s: sleeve("arm", s, [(-.03, 2.84), (.05, 2.80), (.105, 2.87), (.10, 2.98), (.05, 3.03), (.09, 3.07), (.095, 3.15), (.04, 3.21), (-.03, 3.22)], fold=lambda a, i, n: .012 * math.sin(a * 9 + i)), "linen_cream")
    w.both("arm", lambda s: band(2.30, 2.52, .055, "arm", s), "leather_brown")            # leather wristbands
    w.both("arm", lambda s: band(2.385, 2.435, .075, "arm", s, bevel=.015), "leather_tan")
    # tunic skirt, rope belt with a knot, pouch
    w.add("root", skirt(2.22, 1.28, .20, .05, 11, .055, ragged=.035, seed=4), "linen_green")
    def rope(y, ph):
        base = rrect_off(rrect(1.0, .5, .13), .10)
        n = len(base)
        return join([tube([(x + .035 * math.cos(i * 1.3 + k * PI) * (x / 1.1), y + .035 * math.sin(i * 1.3 + k * PI), z + .035 * math.cos(i * 1.3 + k * PI) * (z / .6)) for i, (x, z) in enumerate(base)], .038, 7, closed=True) for k in (0, 1)])
    w.add("root", rope(2.24, 0), "linen_sack")
    w.add("root", sphere(.10, .09, .08, 12, 8).move(-.30, 2.24, .66), "linen_sack")
    for dx, l in ((-.06, .55), (.07, .42)):
        w.add("root", tube([(-.30 + dx * .5, 2.20, .68), (-.30 + dx, 2.0, .72), (-.30 + dx * 1.3, 2.20 - l, .74)], .034, 7), "linen_sack")
        w.add("root", sphere(.052, .06, .052, 10, 6).move(-.30 + dx * 1.3, 2.20 - l, .74), "linen_sack")
    # satchel on his right hip, strap across the chest
    sx = -1.0
    w.add("root", box([.34, .74, .92], .07).move(sx - .30, 1.72, .05), "leather_brown")
    w.add("root", extrude([(-.49, .30), (-.49, -.12), (-.36, -.30), (.36, -.30), (.49, -.12), (.49, .30)], .05, .015).rot(0, -90, 0).move(sx - .505, 1.84, .05), "leather_tan")
    w.add("root", box([.05, .06, .98], .015).move(sx - .48, 2.13, .05), "leather_tan")
    w.add("root", box([.05, .34, .12], .015).move(sx - .55, 1.58, .05), "leather_brown")
    w.add("root", extrude([(-.09, -.09), (.09, -.09), (.09, .09), (-.09, .09)], .04, .01, holes=[[(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)]]).rot(0, -90, 0).move(sx - .585, 1.54, .05), "gold_dark")
    st = [(-1.16, 2.06, .30), (-1.10, 2.32, .50), (-.98, 2.55, .595), (-.5, 3.02, .605), (.2, 3.68, .605), (.52, 3.97, .55), (.62, 4.07, .25), (.62, 4.07, -.25), (.52, 3.97, -.55), (.2, 3.68, -.605), (-.5, 3.02, -.605), (-.98, 2.55, -.595), (-1.10, 2.32, -.44), (-1.16, 2.06, -.2)]
    w.add("root", strap(st, .17, .05), "leather_brown")
    # boots with a turned-down cuff and straps
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, 1.0, cuff=.26):
            w.add(j, mesh, {"body": "leather_brown", "sole": "leather_dark", "cuff": "leather_tan"}[role])
        w.add(j, sleeve("leg", s, [(.05, .42), (.115, .43), (.115, .53), (.05, .54)]), "leather_dark")
        w.add(j, buckle(.17, .15, .03, .04).move(.5 * s + .12 * s, .48, .635), "gold_dark")
    hair_messy(w, "hair_sandy", 11)
    # straw in the hair
    for a, y, l, r in ((38, 5.14, .42, 20), (-62, 5.06, .36, -35), (150, 5.08, .4, 40)):
        q = math.radians(a)
        w.add("neck", tube([(.45 * math.sin(q), y, .45 * math.cos(q)), (.6 * math.sin(q), y + .1, .6 * math.cos(q)), (.78 * math.sin(q + .2), y + .12 - l * .2, .78 * math.cos(q + .2))], .018, 5), "straw")
    scarf(w.part("scarf", "root"))
    return w.save()


def strap(path, wd=.17, t=.05):
    """a flat strap lying on the body along points; its flat side faces away from the body axis"""
    P = np.array(path, float)
    Q_ = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    pts = []
    for k in range(len(P) - 1):
        a, b, c, d = Q_[k:k + 4]
        for u in np.linspace(0, 1, 5)[:-1]:
            pts.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    pts.append(P[-1])
    pts = np.array(pts)
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    rings = []
    for p, tg in zip(pts, T):
        o = np.array([p[0] * .15 * (abs(p[2]) < .45) , max(0, p[1] - 3.9) * 8, p[2] * (1 if p[1] < 3.95 else .3)])
        o = o - tg * (o @ tg)
        if np.linalg.norm(o) < 1e-3:
            o = np.array([0, 1., 0])
        o /= np.linalg.norm(o)
        s = np.cross(tg, o)
        rings.append([p + s * a * wd / 2 + o * b * t / 2 for a, b in ((1, -1), (1, .4), (.85, 1), (-.85, 1), (-1, .4), (-1, -1))])
    return loft(rings, crease=35)


def hair_messy(w, mt, seed, front=.93):
    rng = random.Random(seed)
    w.add("neck", scalp(.95, .42, .12), mt)
    L = []
    for a in range(70, 300, 23):                                        # sides and back, lower layer
        L.append(flow(a + rng.uniform(-6, 6), rng.uniform(4.05, 4.30) if 110 < a < 250 else rng.uniform(4.32, 4.5), flick=rng.uniform(.06, .17), curl=rng.uniform(-14, 14), w=.19, t=.085, off=.06))
    for a in range(0, 360, 30):                                          # crown layer
        L.append(flow(a + rng.uniform(-9, 9), rng.uniform(4.68, 4.85), a + rng.uniform(-25, 25), flick=rng.uniform(.10, .24), curl=rng.uniform(-20, 20), w=.20, t=.09, off=.115) if not (a < 50 or a > 310) else None)
    for a, y, fl, cu, wd in ((-52, 4.55, .10, -8, .16), (-34, 4.72, .12, -14, .17), (-15, 4.80, .13, -16, .17), (4, 4.86, .14, -12, .16), (21, 4.80, .12, 12, .17), (38, 4.70, .12, 12, .16), (55, 4.52, .10, 8, .16)):   # fringe, parted to his left
        L.append(flow(a, y, a * .55 + 14, flick=fl, curl=cu, w=wd, t=.08, off=.085))
    for a, e, l in ((20, .30, .34), (-40, .25, .30), (120, .3, .32), (200, .28, .34), (-100, .25, .3)):    # cowlicks standing up
        q = math.radians(a)
        L.append(lock([(.10 * math.sin(q), 5.14, .10 * math.cos(q)), (.16 * math.sin(q), 5.30, .16 * math.cos(q)), ((.16 + e * .6) * math.sin(q + .3), 5.24 + l * .55, (.16 + e * .6) * math.cos(q + .3)), ((.2 + e) * math.sin(q + .5), 5.22 + l * .5, (.2 + e) * math.cos(q + .5))], .13, .07))
    for q in L:
        if q is not None:
            w.add("neck", q.tint(lo=.86, hi=1.10), mt)


# ---------- shared pieces ----------
def robe_legs(w, mt="leather_dark", h=.8):
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, h):
            w.add(j, mesh, mt if role == "body" else "leather_black")


def wide_sleeves(w, mt, trim=None, y0=2.42, flare=.22, y1=3.25):
    f = lambda a, i, n: .012 * math.sin(a * 7) * (1 if 0 < i < n - 1 else 0)
    w.both("arm", lambda s: sleeve("arm", s, [(-.03, y1), (.03, y1 - .01), (.06, (y1 + y0) / 2 + .1), (flare * .7, y0 + .22), (flare, y0), (flare - .05, y0 - .005), (flare * .55, y0 + .22), (-.03, y0 + .45)][::-1], fold=f, crease=70), mt)
    if trim:
        w.both("arm", lambda s: sleeve("arm", s, [(flare - .07, y0 - .035), (flare + .03, y0 - .035), (flare + .035, y0 + .05), (flare * .9 + .005, y0 + .10), (flare * .7, y0 + .10)]), trim)


def hem(y_bot, flare, mt, w, h=.16, folds=14, depth=.07, seed=1, y_top=2.3, grow=.022):
    """a trim following the bottom edge of a skirt() with the same numbers"""
    w.add("root", skirt(y_top, y_bot, flare, folds=folds, depth=depth, seed=seed, rows=3, u0=1 - h / (y_top - y_bot), u1=1.012, grow=grow), mt)


def front_band(x0, x1, y0, y1, z0, z1, t=.07, n=10):
    """a flat trim running down the front of a robe; z0 at the top, z1 at the bottom"""
    return sheet(lambda u, v: (x0 + (x1 - x0) * u, y1 + (y0 - y1) * v, z0 + (z1 - z0) * v ** .8), 2, n, t)


def crown(R=.66, y=4.92, h=.16, tall=.26, n=8, t=.055, lean=.05):
    """gold ring with n pointed fleurons"""
    N = n * 14
    rings = [[], [], [], [], []]
    for i in range(N):
        a = 2 * PI * i / N
        c = math.cos(n * a)
        k = max(0, c) ** 2.2 + .16 * max(0, -c) ** 6
        top = y + h + tall * k
        s, q = math.sin(a), math.cos(a)
        ro = R + lean * (top - y) / (h + tall)
        for r, yy, L in ((R - t, y, rings[0]), (R, y, rings[1]), (ro + .0, top - .02, rings[2]), (ro - t * .5, top, rings[3]), (ro - t, top - .02, rings[4])):
            L.append((r * s, yy, r * q))
    return fix_out(loft(rings + [rings[0]], caps=False, crease=35))


def star(r=.1, t=.04, k=.45, n=5):
    return extrude([((r if i % 2 == 0 else r * k) * math.sin(PI * i / n), (r if i % 2 == 0 else r * k) * math.cos(PI * i / n)) for i in range(2 * n)], t, .008)


def gem(r=.07, d=.06, n=8):
    """a cut stone facing +z"""
    rr = [[(r * k * math.cos(2 * PI * i / n), r * k * math.sin(2 * PI * i / n), z) for i in range(n)] for k, z in ((1, 0), (1, d * .4), (.62, d))]
    return fix_out(loft(rr, crease=5))


def on_head(mesh, a, y, off=.0, pitch=0):
    """turn a piece that faces +z to angle a (degrees) on the head at height y"""
    q = math.radians(a)
    r = headr(y) + off
    return mesh.rot(pitch, a, 0).move(r * math.sin(q), y, r * math.cos(q))


def crest(s=1.0):
    """Aldermoor's arms: a crown above an egg-shaped stone; returns [(mesh, material)] in the xy plane, front +z"""
    c = [(-.26, .10), (-.30, .36), (-.15, .24), (0, .42), (.15, .24), (.30, .36), (.26, .10)]
    L = [(extrude(c, .05, .012).scale(s, s, 1), "gold")]
    L += [(sphere(.035 * s, seg=10, rings=6).move(x * s, y * s, .01), "gold") for x, y in ((-.30, .385), (0, .445), (.30, .385))]
    egg = [(.19 * math.cos(t) * (1 - .16 * math.sin(t)), -.20 + .25 * math.sin(t)) for t in np.linspace(0, 2 * PI, 28, endpoint=False)]
    L.append((extrude([(x * 1.18 * s, (-.20 + (y + .20) * 1.16) * s) for x, y in egg], .045, .012), "gold"))
    L.append((sphere(.165 * s, .225 * s, .06, 20, 12).move(0, -.20 * s, .012), "gem_cyan"))
    return L


def tidy_hair(w, mt, seed=1, front=.90, side=.42, back=.10, low=4.15, fl=.05):
    """short combed hair: smooth locks swept to one side"""
    rng = random.Random(seed)
    w.add("neck", scalp(front, side, back), mt)
    for a in range(60, 301, 20):
        w.add("neck", flow(a, 4.5 if a < 100 or a > 260 else low, flick=rng.uniform(.01, fl), curl=rng.uniform(-6, 6), w=.17, t=.06, off=.045).tint(lo=.9, hi=1.08), mt)
    for a, y in ((-58, 4.66), (-40, 4.82), (-20, 4.9), (2, 4.93), (24, 4.9), (44, 4.80), (60, 4.62)):
        w.add("neck", flow(a, y, a * .4 - 40, flick=.07, curl=14, w=.17, t=.08, off=.06).tint(lo=.9, hi=1.08), mt)


# ---------- the throne room ----------
def king():
    """King Osric: ermine and blue velvet, a crown a size too big, a beard you could lose a cat in"""
    w = Wardrobe("king", "#E8AE8A")
    p = w.p
    blue, gold = "#2B4A9C", "#D9A441"
    p.fill("torso", blue, tex="velvet").fill("arms", blue, tex="velvet").fill("legs", "#E9E0CE").folds("torso", 4, .18).folds("arms", 5, .2).shade()
    p.shape("torso", "front", [(-.34, 0), (.34, 0), (.34, 2), (-.34, 2)], "#8E1B2A", "velvet")
    for y in np.arange(.35, 1.9, .3):
        p.line("torso", "front", [(-.34, y - .15), (.34, y + .15)], gold, .018).line("torso", "front", [(-.34, y + .15), (.34, y - .15)], gold, .018)
    p.fill("arms", "#F0E4CB", 0, .32, "round").ring("arms", .62, gold, .04)
    R = dict(y_top=2.3, y_bot=.16, flare=.34, folds=14, depth=.06, seed=3)
    w.add("root", skirt(**R), "velvet_blue")
    hem(.16, .34, "ermine", w, .22, 14, .06, 3, grow=.05)
    for s in SIDE:
        w.add("root", front_band(s * .46 - .11, s * .46 + .11, .38, 2.28, .60, .96, .10), "ermine")
        w.add("root", extrude([(-.11, 2.2), (.11, 2.2), (.11, 3.9), (-.11, 3.9)], .07, .025).move(s * .46, 0, .545), "ermine")
    w.add("root", front_band(-.33, .33, .38, 2.28, .57, .93, .05), "velvet_crimson")
    for i in range(4):
        w.add("root", sphere(.06, .06, .04, 12, 8).move(0, 3.05 - i * .22, .53), "gold")
    w.add("root", band(2.22, 2.46, .12), "leather_red")
    w.add("root", band(2.30, 2.38, .145, bevel=.02), "gold")
    w.add("root", extrude(circle(.20, 20), .09, .025).move(0, 2.34, .67), "gold")
    w.add("root", gem(.12, .08).move(0, 2.34, .71), "gem_blue")
    w.add("root", cape(3.86, .10, 1.95, 2.9, -.62, -1.15, folds=7, seed=2), "velvet_crimson")
    w.add("root", cape(3.86, .10, 1.95, 2.9, -.62, -1.15, folds=7, seed=2, t=.15, nv=3, v=(.93, 1.012)), "ermine")
    # ermine mantle and gold chain with a medallion
    w.add("root", scarf_wrap(.80, 3.93, (0, .0), .15, .24, 4, bump=.008, squash=.80, drop=lambda a: -.10 * max(0, math.cos(a)) ** 2), "ermine")
    ch = [(math.sin(a) * (.74 if abs(math.cos(a)) < .5 else .7), 3.90 - .62 * max(0, math.cos(a)) ** 1.5, .0) for a in np.linspace(-1.35, 1.35, 23)]
    for i, (x, y, _) in enumerate(ch):
        z = .66 + .22 * max(0, min(1, (y - 3.35) / .35))
        w.add("root", torus(.05, .018, 10, 6).rot(90 if i % 2 else 20, 0, 0).move(x, y, z), "gold")
    for m, mt in crest(.62):
        w.add("root", m.move(0, 3.12, .66), mt)
    wide_sleeves(w, "velvet_blue", "ermine", flare=.20)
    for s, j, x, g in ((1, "lsh", .16, "gem_red"), (1, "lsh", -.18, "gem_green"), (-1, "rsh", .05, "gem_blue")):    # rings on the fists
        w.add(j, band(2.13 + x * .1, 2.20 + x * .1, .03, "arm", s, bevel=.01), "gold")
        w.add(j, gem(.085, .07).move(ARMX * s + x, 2.165 + x * .1, .535), g)
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, .7, toe=.24):
            w.add(j, mesh, "velvet_crimson" if role == "body" else "gold_dark")
    # hair, beard, moustache, brows
    w.add("neck", scalp(1.02, .40, .05), "hair_grey")
    for a in range(75, 290, 18):
        w.add("neck", flow(a, 4.02 if 100 < a < 260 else 4.25, flick=.13, curl=-8 if a > 180 else 8, w=.2, t=.09, off=.05).tint(lo=.9, hi=1.05), "hair_grey")
    for q in beard(11, 84, 4.17, 3.18, .20, .19, .11, 5):
        w.add("neck", q, "hair_grey")
    for q in moustache(4.335, .44, .05, .09, .14, .10):
        w.add("neck", q.tint(1.08), "hair_grey")
    for q in brows(4.86, 9, 38, .085, .08, .07, .02, tufts=3):
        w.add("neck", q.tint(1.05), "hair_grey")
    w.add("neck", crown(.655, 4.90, .15, .30), "gold")
    w.add("neck", torus(.66, .035, 48, 8).move(0, 4.92, 0), "gold_dark")
    w.add("neck", torus(.668, .025, 48, 8).move(0, 5.05, 0), "gold_dark")
    w.add("neck", sphere(.56, .22, .56, 24, 10).move(0, 5.10, 0), "velvet_crimson")
    for i in range(8):
        a = math.radians(i * 45)
        w.add("neck", sphere(.05, seg=12, rings=8).move(.705 * math.sin(a), 5.37, .705 * math.cos(a)), "gold")
        w.add("neck", gem(.055, .05).rot(0, i * 45, 0).move(.658 * math.sin(a), 4.985, .658 * math.cos(a)), ("gem_red", "gem_blue")[i % 2])
    return w.save()


def guard(name="guard", skin="#D79C72", hair="hair_brown", plume="cloth_blue", look="moustache", female=False, seed=1):
    """castle guard: steel over mail, a blue tabard with the crown and egg"""
    w = Wardrobe(name, skin, female)
    p = w.p
    p.fill("torso", "#8A93A0", tex="chainmail", tile=.5, k=1.1).fill("arms", "#8A93A0", tex="chainmail", tile=.5, k=1.1).fill("legs", "#8A93A0", tex="chainmail", tile=.5, k=1.1).shade()
    fm = (lambda m: fem(m)) if female else (lambda m: m)
    w.add("root", breastplate(female=female), "steel")
    w.add("root", scarf_wrap(.66, 3.99, (0, 0), .12, .12, 3, bump=.004), "chainmail")
    w.add("root", fm(band(2.28, 2.52, .15)), "leather_brown")
    w.add("root", buckle(.36, .30, .05, .07).move(0, 2.40, .70 if not female else .66), "gold")
    # mail skirt, tabard in front and behind
    w.add("root", skirt(2.34, 1.42, .16, .05, 10, .03, seed=seed), "chainmail")
    zt = .70 if not female else .68
    for s in SIDE:
        def f(u, v, s=s):
            x = (u - .5) * 1.24
            return (x * s, 3.55 - 2.35 * v, s * (zt - .02 + (.12 * v) + .022 * math.sin(u * 14 + seed) * v - .10 * (2 * abs(u - .5)) ** 4))
        w.add("root", sheet(f, 16, 12, .05), "cloth_blue")
        def g(u, v, s=s):
            x = (u - .5) * 1.30
            return (x * s, 1.30 - .14 * v, s * (zt + .09 + .022 * math.sin(u * 14 + seed)))
        w.add("root", sheet(g, 16, 2, .085), "gold_dark")
        for x in SIDE:
            w.add("root", box([.10, .62, .05], .015).rot(-s * 9, 0, 0).move(x * .50, 3.78, s * (zt - .07)), "leather_brown")
            w.add("root", sphere(.05, .05, .035, 10, 6).move(x * .50, 3.47, s * (zt + .02)), "gold")
    for m, mt in crest(1.0):
        w.add("root", m.move(0, 2.98, zt + .06), mt)
    for s, j in ((1, "lsh"), (-1, "rsh")):
        for i, m in enumerate(pauldron(s)):
            w.add(j, m, "steel")
        w.add(j, sleeve("arm", s, [(.12, 3.335), (.17, 3.345), (.17, 3.395), (.12, 3.41)]), "gold")
        w.add(j, sleeve("arm", s, [(.04, 2.52), (.085, 2.53), (.075, 2.72), (.06, 2.86), (-.02, 2.87)]), "steel")
        for m, r in glove(s, .42, .06, .16):
            w.add(j, m, "leather_dark" if r == "body" else "steel_dark")
        w.add(j, box([.74, .16, .05], .02).move(ARMX * s, 2.24, .585), "steel_dark")
        for k in range(4):
            w.add(j, sphere(.055, .05, .035, 8, 6).move(ARMX * s - .27 + k * .18, 2.25, .615), "steel")
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, .46):
            w.add(j, mesh, "steel_dark" if role == "body" else "leather_black")
        w.add(j, sleeve("leg", s, [(-.02, .40), (.10, .41), (.09, .70), (.075, 1.08), (-.02, 1.09)]), "steel")
        w.add(j, box([.07, .62, .05], .02).move(LEGX * s, .76, .595), "steel")
        w.add(j, knee(s), "steel_dark")
    # helmet: open face, riveted band, ridge and plume
    H = (.90, .16, .03)
    w.add("neck", scalp(*H, off=.10), "steel")
    w.add("neck", rim(*H, .10, .04), "gold")
    w.add("neck", tube([(0, 4.86 + .0, .70), (0, 5.06, .64), (0, 5.24, .40), (0, 5.30, 0), (0, 5.24, -.40), (0, 5.0, -.66), (0, 4.6, -.72), (0, 4.2, -.71)], .05, 8), "steel_dark")
    for a in (-50, 50, 95, -95, 140, -140):
        w.add("neck", on_head(sphere(.035, seg=8, rings=6), a, 4.88 if abs(a) < 60 else 4.62, .105), "gold")
    for s in SIDE:
        w.add("neck", extrude(circle(.13, 16), .05, .015).rot(0, 90, 0).move(s * .715, 4.52, .05), "gold")
    w.add("neck", cyl(.07, .05, .18, 12).move(0, 5.24, -.05), "gold")
    rng = random.Random(seed)
    for i in range(9):
        a = (i - 4) * .07
        w.add("neck", lock([(a * .2, 5.38 + i % 3 * .02, -.05), (a * .8, 5.72 + i % 3 * .035 + rng.uniform(-.03, .05), -.16), (a * 1.5, 5.70 + rng.uniform(-.05, .05), -.52 - .03 * i % 3), (a * 2.0, 5.30 + rng.uniform(-.08, .08), -.86), (a * 2.2, 4.92 + rng.uniform(-.1, .1), -.90)], .13, .06, (.4, 1, 1.1, .9, .6, .1), up=(a * 2, 1, -.6)).tint(lo=.85, hi=1.15), plume)
    if look in ("moustache", "walrus"):
        for q in moustache(4.345, .40, .10 if look == "moustache" else .24, .10, .12 if look == "moustache" else 0, .10 if look == "moustache" else .13):
            w.add("neck", q, hair)
        for q in brows(4.76, 10, 32, .055, .05, .02):
            w.add("neck", q, hair)
    if look == "beard":
        for q in beard(9, 80, 4.18, 3.75, .10, .17, .10, 2):
            w.add("neck", q, hair)
        for q in moustache(4.335, .34, .12, .08, 0, .085):
            w.add("neck", q, hair)
    if look == "braid":
        w.add("neck", braid([(.42, 4.10, -.60), (.52, 3.8, -.82), (.56, 3.4, -.84), (.58, 2.9, -.82)], .12, 11), hair)
    return w.save()


def guard2():
    return guard("guard2", "#F0C6A0", "hair_copper", "cloth_red", "beard", seed=5)


def guard3():
    return guard("guard3", "#8C5A3A", "hair_dark", "cloth_blue", "walrus", seed=8)


def guard4():
    return guard("guard4", "#EDBB90", "hair_blond", "cloth_red", "braid", True, seed=11)


def chain_links(pts, r=.06, t=.02):
    L = []
    P = np.array(pts, float)
    U = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(U[-1] / (r * 1.45))
    for i in range(n + 1):
        u = U[-1] * i / n
        p = [np.interp(u, U, P[:, k]) for k in range(3)]
        q = [np.interp(min(U[-1], u + .05), U, P[:, k]) - np.interp(max(0, u - .05), U, P[:, k]) for k in range(3)]
        yaw, pit = math.degrees(math.atan2(q[0], q[2])), math.degrees(math.atan2(q[1], math.hypot(q[0], q[2])))
        L.append(torus(r, t, 12, 6).scale(.68, 1, 1).rot(0, 0, 90 if i % 2 else 0).rot(-pit, yaw, 0).move(*p))
    return join(L)


def prisoner():
    """in the dungeon since the potato incident: sackcloth, one sandal strap, a beard with years in it"""
    w = Wardrobe("prisoner", "#DDA983")
    p = w.p
    p.fill("torso", "#A88E66", tex="linen", tile=1.6, k=1.4).fill("arms", "#A88E66", 1.35, 2, tex="linen", tile=1.6, k=1.4).fill("legs", "#7D6A50", .75, 2, tex="linen", tile=1.6, k=1.4)
    p.folds("torso", 6, .22, seed=2).folds("legs", 5, .22, .8, 1.9, seed=4).grime("torso", .5, 0, 2).grime("legs", .55, .7, 1.8).grime("arms", .3, .2, 1.9)
    for x, y, r in ((-.5, .7, -.2), (.45, 1.25, .2)):
        p.shape("torso", "front", [(x - .2, y - .2), (x + .2, y - .17), (x + .17, y + .2), (x - .22, y + .16)], "#7C6343", "linen").line("torso", "front", [(x - .17, y - .17), (x + .17, y - .14), (x + .14, y + .17), (x - .19, y + .13)], "#DCC79B", .02, .07, True)
    p.shape("torso", "front", [(-.34, 2), (.34, 2), (.05, 1.5), (-.08, 1.35)], "#DDA983")
    p.shade()
    w.both("arm", lambda s: sleeve("arm", s, [(-.03, (lambda a: 3.28 + .05 * math.sin(a * 9 + s))), (.06, (lambda a: 3.25 + .05 * math.sin(a * 9 + s))), (.05, 3.5), (-.03, 3.52)]), "linen_sack")
    w.add("root", skirt(2.2, 1.30, .16, .05, 9, .05, ragged=.09, seed=7), "linen_sack")
    w.add("root", tube([(x, 2.2, z) for x, z in rrect_off(rrect(1, .5, .13), .09)], .05, 8, closed=True), "leather_dark")
    w.both("leg", lambda s: sleeve("leg", s, [(-.03, (lambda a: .80 + .07 * math.sin(a * 8 + s))), (.05, (lambda a: .78 + .07 * math.sin(a * 8 + s))), (.05, 1.1), (-.03, 1.12)]), "linen_brown")
    for s, j in ((1, "lsh"), (-1, "rsh")):           # shackles
        w.add(j, band(2.385, 2.575, .11, "arm", s), "iron")
        w.add(j, band(2.36, 2.41, .135, "arm", s, bevel=.015), "iron")
        w.add(j, band(2.55, 2.60, .135, "arm", s, bevel=.015), "iron")
        w.add(j, torus(.08, .025, 14, 8).rot(0, 0, 90).move(ARMX * s, 2.48, .68), "iron")
        w.add(j, chain_links([(ARMX * s, 2.44, .74), (ARMX * s - .15 * s, 2.1, .78), (ARMX * s - .25 * s, 1.8, .74)], .065, .021), "iron")
    w.add("lhip", band(.28, .50, .10, "leg", 1), "iron")
    w.add("lhip", chain_links([(1.14, .36, 0), (1.35, .14, .05), (1.75, .05, .1), (2.2, .045, -.2)], .07, .022), "iron")
    hair_messy(w, "hair_dark", 23)
    for a in range(100, 265, 20):
        w.add("neck", flow(a, 3.72 + .1 * math.sin(a), flick=.16, curl=8 * math.sin(a * 3), w=.18, t=.08, off=.09), "hair_dark")
    for q in beard(11, 86, 4.17, 3.05, .17, .17, .11, 9, point=.2):
        w.add("neck", q, "hair_dark")
    for q in moustache(4.33, .36, .2, .08, 0, .08):
        w.add("neck", q.tint(1.1), "hair_dark")
    return w.save()


# ---------- the classes ----------
def warrior():
    """crimson and steel, a braid like a rope, a sword taller than she is"""
    w = Wardrobe("warrior", "#E9B088", True)
    p = w.p
    p.fill("torso", "#3A2A2C", tex="leather").fill("arms", "#8E1B2A", .5, 2, tex="linen").fill("legs", "#4A3530", .9, 2, tex="leather").folds("arms", 5, .2, 1, 2).folds("legs", 4, .2, 1, 2).shade()
    w.add("root", breastplate(2.45, .075, .06, True), "steel")
    w.add("root", fem(extrude([(-.60, 3.86), (-.72, 3.30), (-.45, 2.95), (0, 2.66), (.45, 2.95), (.72, 3.30), (.60, 3.86), (.30, 3.95), (-.30, 3.95)], .06, .02)).warp(lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], .625 + .07 * (1 - np.minimum(1, np.abs(V[:, 0]) / .9)) * np.sin(PI * np.clip((V[:, 1] - 2.45) / 1.5, 0, 1)) - 0 * V[:, 0]], 1)), "cloth_crimson")
    w.add("root", extrude([(0, -.26), (.15, .0), (.24, .20), (.07, .12), (0, .30), (-.07, .12), (-.24, .20), (-.15, 0)], .05, .015).move(0, 3.36, .745), "gold")
    w.add("root", gorget(.64), "steel_dark")
    w.add("root", fem(band(2.24, 2.50, .14)), "leather_brown")
    w.add("root", fem(band(2.56, 2.66, .15, bevel=.02)), "leather_dark")
    w.add("root", extrude(circle(.17, 18), .07, .02).move(0, 2.38, .625), "gold")
    w.add("root", gem(.09, .06).move(0, 2.38, .66), "gem_red")
    # split skirt of crimson cloth with steel tassets
    w.add("root", skirt(2.34, 1.18, .30, .05, 11, .07, seed=5), "cloth_crimson")
    hem(1.18, .30, "gold_dark", w, .08, 11, .07, 5, y_top=2.34)
    for a, s in ((-.62, 1), (.62, 1)):
        w.add("root", extrude([(-.24, .30), (.24, .30), (.27, -.22), (0, -.42), (-.27, -.22)], .06, .02).rot(-13, 0, 0).move(a, 1.98, .735), "steel")
    for s in SIDE:
        w.add("root", extrude([(-.24, .30), (.24, .30), (.27, -.22), (0, -.42), (-.27, -.22)], .06, .02).rot(-13, 0, 0).rot(0, 90 * s, 0).move(s * 1.24, 1.98, 0), "steel")
    w.add("root", cape(3.88, .75, 1.7, 2.3, -.63, -1.28, folds=6, seed=4), "cloth_red")
    for s, j in ((1, "lsh"), (-1, "rsh")):
        for m in pauldron(s, .16, 3.38, 2):
            w.add(j, m, "steel")
        w.add(j, sleeve("arm", s, [(.15, 3.37), (.20, 3.38), (.20, 3.43), (.15, 3.45)]), "gold")
        w.add(j, lathe([(0, .0), (.10, .0), (.07, .12), (0, .36)][1:], 10).rot(0, 0, -s * 58).move(s * 2.10, 3.92, 0), "steel_dark")
        w.add(j, sleeve("arm", s, [(.04, 2.46), (.10, 2.47), (.08, 2.75), (.065, 2.95), (-.02, 2.96)]), "steel")
        w.add(j, band(2.66, 2.72, .115, "arm", s, bevel=.015), "gold")
        for m, r in glove(s, .40, .055, .14):
            w.add(j, m, "leather_brown" if r == "body" else "leather_dark")
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, .95, cuff=.0):
            w.add(j, mesh, "leather_dark" if role == "body" else "leather_black")
        w.add(j, sleeve("leg", s, [(.06, .34), (.125, .35), (.115, .8), (.10, 1.12), (-.02, 1.13)]), "steel")
        w.add(j, knee(s, .11), "gold")
    # red hair pulled back into one thick braid over the shoulder, a steel headband
    rng = random.Random(3)
    w.add("neck", scalp(.95, .48, .14), "hair_red")
    for a in range(55, 306, 19):
        w.add("neck", flow(a, 4.45 if a < 100 or a > 260 else 4.12, a, flick=-.02, curl=(26 if a < 180 else -26) * (90 < a < 270), w=.18, t=.07, off=.05).tint(lo=.9, hi=1.1), "hair_red")
    for a, y, c in ((-44, 4.50, -16), (-26, 4.76, -14), (-6, 4.90, -14), (16, 4.88, 14), (34, 4.72, 14), (50, 4.44, 16)):
        w.add("neck", flow(a, y, a * .3 + 8, flick=.06, curl=c, w=.16, t=.075, off=.075).tint(lo=.9, hi=1.1), "hair_red")
    w.add("neck", braid([(.20, 4.35, -.62), (.52, 4.12, -.70), (.70, 3.90, -.55), (.74, 3.94, .0), (.70, 3.82, .62), (.62, 3.45, .82), (.60, 3.0, .80), (.58, 2.62, .76)], .15, 20, .6), "hair_red")
    w.add("neck", torus(.09, .035, 14, 8).move(.58, 2.60, .76), "gold")
    w.add("neck", lock([(.58, 2.60, .76), (.58, 2.48, .80), (.56, 2.34, .78)], .09, .07), "hair_red")
    return w.save()


def mage():
    """two-hundred-page beard of theory, one page of practice; eyebrows like hedges"""
    w = Wardrobe("mage", "#EBB994")
    p = w.p
    vio, dk, gold = "#5B3A9A", "#3A2468", "#E2B04A"
    p.fill("torso", vio, tex="velvet").fill("arms", vio, tex="velvet").fill("legs", dk).folds("torso", 4, .2).folds("arms", 5, .2).shade()
    rng = random.Random(4)
    for side, n in (("front", 7), ("back", 9)):
        for _ in range(n):
            x, y, r = rng.uniform(-.8, .8), rng.uniform(.6, 1.6), rng.uniform(.05, .09)
            p.shape("torso", side, [(x + (r if i % 2 == 0 else r * .42) * math.sin(PI * i / 5), y + (r if i % 2 == 0 else r * .42) * math.cos(PI * i / 5)) for i in range(10)], gold)
    w.add("root", skirt(2.3, .14, .42, .05, 13, .09, seed=6), "velvet_violet")
    hem(.14, .42, "gold_dark", w, .12, 13, .09, 6)
    w.add("root", front_band(-.26, .26, .30, 2.28, .58, 1.03, .05), "velvet_violet_dark")
    for i, y in enumerate((1.9, 1.5, 1.1, .7)):
        w.add("root", star(.11, .045).rot(-11, 0, 0).move(0, y, .63 + .36 * ((2.28 - y) / 1.98) ** .8 + .055), "gold")
    w.add("root", band(2.22, 2.46, .11), "leather_dark")
    w.add("root", buckle(.34, .30, .05, .06).move(0, 2.34, .635), "gold")
    for x, g in ((-.62, "gem_green"), (.55, "gem_red"), (.80, "gem_cyan")):       # potions on the belt
        w.add("root", lathe([(0, 0), (.09, .01), (.12, .09), (.10, .19), (.045, .25), (.045, .32), (0, .32)], 14).move(x, 1.96, .78), g)
        w.add("root", cyl(.05, .045, .07, 10).move(x, 2.275, .78), "oak_light")
    w.add("root", sheet(lambda u, v: (math.sin((u - .5) * 5.2) * (1.0 - .12 * v) , 4.06 - .40 * v ** .9 + .0 * u, math.cos((u - .5) * 5.2) * (.70 + .10 * v)) if False else (math.sin((u - .5) * 6.0) * (.68 + .36 * v), 4.10 - .34 * v, math.cos((u - .5) * 6.0) * (.66 + .10 * v)), 40, 6, .05), "velvet_violet_dark")   # shoulder cape
    w.add("root", extrude(circle(.13, 18), .06, .015).move(0, 3.72, .80), "gold")
    w.add("root", gem(.085, .06).move(0, 3.72, .83), "gem_cyan")
    wide_sleeves(w, "velvet_violet", "gold_dark", flare=.28)
    robe_legs(w)
    # hair: long, straight, grey-black at the back; pointed goatee
    w.add("neck", scalp(.96, .42, .04), "hair_copper")
    for a in range(66, 300, 17):
        w.add("neck", flow(a, 3.80 if 100 < a < 260 else 4.20, flick=.10, curl=4, w=.17, t=.07, off=.05).tint(lo=.88, hi=1.1), "hair_copper")
    for q in beard(5, 34, 4.16, 3.35, .10, .13, .09, 3, point=.9):
        w.add("neck", q, "hair_copper")
    for q in moustache(4.335, .42, .06, .055, .16, .06):
        w.add("neck", q, "hair_copper")
    b = w.part("brows", "neck")
    for q in brows(4.74, 6, 40, .11, .15, .04, .04, 2, tufts=6):
        b.add(q, "hair_copper")
    hat(w.part("hat", "neck"), lift=.07)
    return w.save()


def hat(out, mt="velvet_violet", lift=0):
    """a wizard's hat with a floppy brim and a tip that gave up"""
    class M:          # every piece lifted and tipped back a little
        def add(self, q, k):
            out.add(q.rot(-5, 0, 0, about=(0, 5, 0)).move(0, lift, 0), k)
    m = M()
    br = []
    n = 56
    for r, dy in ((.56, .0), (.80, -.03), (1.05, -.03), (1.22, .02), (1.24, .05), (1.05, .03), (.80, .03), (.56, .06)):
        br.append([((r) * math.sin(2 * PI * i / n), 4.96 + dy + .07 * ((r - .56) / .68) ** 2 * math.sin(2 * 2 * PI * i / n + .6) + .05 * ((r - .56) / .68) ** 2 * math.sin(3 * 2 * PI * i / n), (r) * math.cos(2 * PI * i / n)) for i in range(n)])
    m.add(fix_out(loft(br + [br[0]], caps=False, crease=60)), mt)
    path = [(0, 4.95, 0), (0, 5.15, 0), (0, 5.4, -.02), (.02, 5.7, -.06), (.05, 5.98, -.14), (.10, 6.22, -.28), (.17, 6.36, -.46), (.25, 6.36, -.64), (.31, 6.26, -.78)]
    rr = [.66, .60, .50, .395, .30, .215, .15, .095, .03]
    P = np.array(path)
    U = np.linspace(0, 1, 9)
    u = np.linspace(0, 1, 34)
    pts = np.stack([np.interp(u, U, P[:, k]) for k in range(3)], 1)
    for _ in range(3):
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    sc = [float(np.interp(t, U, rr)) * (1 + .035 * math.sin(t * 46) * (t < .9)) for t in u]
    m.add(sweep(circle(1, 28), pts, scale=sc, up=(1, 0, 0), crease=80), mt)
    m.add(lathe([(.63, 5.00), (.70, 5.00), (.655, 5.20), (.58, 5.20)], 44), "leather_dark")
    m.add(buckle(.30, .24, .045, .06).rot(-12, 0, 0).move(0, 5.14, .735), "gold")
    m.add(sphere(.07, seg=12, rings=8).move(.325, 6.22, -.80), "gold")
    for a, y, r in ((35, 5.42, .12), (-60, 5.55, .10), (110, 5.45, .11), (-130, 5.38, .12), (180, 5.62, .09)):
        q = math.radians(a)
        R_ = float(np.interp(y, [4.95, 5.15, 5.4, 5.7], [.66, .60, .50, .395])) + .015
        m.add(star(r, .04).rot(-20, a, 0).move(R_ * math.sin(q), y, R_ * math.cos(q) - (.03 if y > 5.4 else 0)), "gold")


def healer():
    """white linen, leaf-green stole, the patience of a man who has bandaged everyone twice"""
    w = Wardrobe("healer", "#9A6647")
    p = w.p
    p.fill("torso", "#F3EEE2", tex="linen").fill("arms", "#F3EEE2", tex="linen").fill("legs", "#D8CDB8", tex="linen").folds("torso", 5, .16).folds("arms", 5, .16).shade(low=.1)
    w.add("root", skirt(2.3, .18, .30, .05, 12, .07, seed=8), "linen_white")
    hem(.18, .30, "cloth_leaf", w, .16, 12, .07, 8)
    for s in SIDE:          # stole with a gold cross of leaves at each end
        w.add("root", front_band(s * .42 - .17, s * .42 + .17, .85, 2.3, .61, .87, .06), "cloth_leaf")
        w.add("root", extrude([(-.17, 2.2), (.17, 2.2), (.17, 3.92), (-.17, 3.92)], .05, .015).move(s * .42, 0, .55), "cloth_leaf")
        w.add("root", front_band(s * .42 - .19, s * .42 + .19, .82, .92, .875, .90, .085, 2), "gold")
        for i in range(4):
            a = PI / 2 * i
            w.add("root", sphere(.045, .09, .03, 10, 8).rot(0, 0, 90 * i).move(s * .42 - .075 * math.sin(a), 1.18 + .075 * math.cos(a), .865), "gold")
    w.add("root", scarf_wrap(.72, 3.96, (0, 0), .11, .14, 6, bump=.01, squash=.86), "linen_white")
    w.add("root", tube([(x, 2.28, z) for x, z in rrect_off(rrect(1, .5, .13), .10)], .055, 8, closed=True), "gold_dark")
    w.add("root", box([.52, .46, .26], .05).move(.0, 1.80, .78), "leather_tan")     # herb pouch
    w.add("root", box([.56, .20, .30], .05).move(.0, 1.97, .79), "leather_brown")
    for i in range(5):
        w.add("root", lock([(-.18 + i * .09, 2.03, .78), (-.20 + i * .10, 2.20, .80), (-.24 + i * .12, 2.34, .83 + .02 * (i % 2))], .05, .02), "leafB" if i % 2 else "leafA")
    wide_sleeves(w, "linen_white", "cloth_leaf", flare=.16)
    robe_legs(w, "leather_tan", .6)
    w.add("neck", scalp(.90, .46, .16, off=.05), "hair_black")
    rng = random.Random(6)           # short curls
    for i in range(150):
        a, y = rng.uniform(0, 360), rng.uniform(4.2, 5.16)
        q = math.radians(a)
        if y < hairline(.94, .50, .20)(q) + .0:
            continue
        r = (headr(y) + .06) if y < 5.05 else rng.uniform(.0, .5)
        yy = y if y < 5.05 else 5.18
        w.add("neck", sphere(rng.uniform(.085, .12), seg=8, rings=6).move(r * math.sin(q), yy, r * math.cos(q)), "hair_black")
    for q in beard(9, 78, 4.15, 3.98, .04, .13, .06, 4):
        w.add("neck", q, "hair_black")
    g = w.part("glasses", "neck")
    for s in SIDE:
        g.add(torus(.135, .018, 24, 8).rot(90, 0, 0).rot(0, s * 20, 0).move(s * .22, 4.53, .635), "gold")
        g.add(tube([(s * .34, 4.55, .58), (s * .55, 4.56, .36), (s * .64, 4.55, .05)], .014, 6), "gold")
    g.add(tube([(-.085, 4.56, .665), (0, 4.59, .675), (.085, 4.56, .665)], .014, 6), "gold")
    return w.save()


def summoner():
    """calls spirits for a living: teal and silver, moon-white hair, never raises her voice"""
    w = Wardrobe("summoner", "#F1CBB0", True)
    p = w.p
    teal, dk = "#1F8C8A", "#135A5E"
    p.fill("torso", teal, tex="velvet").fill("arms", "#DDEFEA", tex="linen").fill("legs", dk).folds("torso", 4, .18).folds("arms", 5, .16)
    p.shape("torso", "front", [(-.5, 2), (.5, 2), (0, .9)], "#E9F4F0", "linen", edge="#C9D3DC", ew=.05)
    p.shade()
    w.add("root", skirt(2.3, .14, .40, .05, 12, .09, seed=9), "velvet_teal")
    hem(.14, .40, "steel", w, .08, 12, .09, 9)
    w.add("root", front_band(-.30, .30, .26, 2.28, .58, 1.02, .05), "linen_white")
    w.add("root", fem(band(2.24, 2.60, .09)), "velvet_teal_dark")
    w.add("root", fem(band(2.56, 2.62, .115, bevel=.015)), "steel")
    w.add("root", extrude([(.19 * math.cos(t), .19 * math.sin(t)) for t in np.linspace(.6, 2 * PI - .6, 18)] + [(.10 + .13 * math.cos(t), .13 * math.sin(t)) for t in np.linspace(2 * PI - 1.0, 1.0, 14)], .05, .012).rot(0, 0, 90).move(0, 2.42, .56), "steel")
    w.add("root", tube([(.10, 2.34, .58), (.16, 1.9, .84), (.18, 1.3, .96)], .035, 8), "steel")
    w.add("root", gem(.08, .09).move(.18, 1.24, .97), "gem_cyan")
    # short hooded cloak, silver edge, crescent clasp
    w.add("root", cape(3.92, .30, 1.9, 2.5, -.60, -1.1, folds=7, seed=6), "velvet_teal_dark")
    w.add("root", scarf_wrap(.76, 3.92, (0, .06), .15, .18, 7, bump=.012, squash=.9), "velvet_teal_dark")
    w.add("root", gem(.11, .09).move(0, 3.74, .87), "gem_cyan")
    wide_sleeves(w, "velvet_teal", "steel", flare=.30, y1=3.3)
    robe_legs(w, "velvet_teal_dark", .6)
    # long straight white hair with a fringe; silver circlet with a stone
    rng = random.Random(8)
    w.add("neck", scalp(.92, .30, .03), "hair_lilac")
    for a in range(58, 304, 15):
        q = 100 < a < 260
        P = math.radians(a)
        r = headr(4.4) + .07
        end = 2.35 if q else 2.9
        zc = -.95 if q else .15
        if q:
            w.add("neck", lock([(.1 * math.sin(P), 5.20, .1 * math.cos(P)), (r * .9 * math.sin(P), 5.05, r * .9 * math.cos(P)), (r * math.sin(P), 4.45, r * math.cos(P)), (.72 * math.sin(P) * 1.15, 3.9, min(-.72, -.8 + .1 * math.cos(P))), (.72 * math.sin(P) * 1.2, 3.1, -.98), (.62 * math.sin(P) * 1.2, end + rng.uniform(-.15, .15), -1.06)], .17, .07, (.5, 1, 1.05, 1, .9, .1), sub=22).tint(lo=.92, hi=1.05), "hair_lilac")
    for s in SIDE:           # two long locks in front
        for k in (0, 1):
            w.add("neck", lock([(s * .2, 5.18, .05), (s * (.60 - k * .05), 4.85, .22 + k * .10), (s * (.66 - k * .03), 4.35, .22 + k * .14), (s * (.70 - k * .1), 3.95, .62 + k * .08), (s * (.62 - k * .06), 3.4, .84 - k * .05), (s * .56, 2.85 + k * .2, .80)], .13, .06, (.5, 1, 1, .9, .8, .08), sub=20).tint(lo=.92, hi=1.05), "hair_lilac")
    for a, y in ((-46, 4.62), (-30, 4.72), (-14, 4.75), (2, 4.77), (18, 4.75), (34, 4.72), (48, 4.60)):
        w.add("neck", flow(a, y, a * .6, flick=.02, curl=3, w=.14, t=.06, off=.06).tint(lo=.93, hi=1.05), "hair_lilac")
    w.add("neck", tube([(.70 * math.sin(a), 4.93 + .02 * math.cos(a), .72 * math.cos(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], .028, 8, closed=True), "steel")
    w.add("neck", gem(.075, .07).move(0, 4.95, .74), "gem_cyan")
    return w.save()


def villager_girl():
    """sixteen today: two braids, her best dress, standing in front of the Crystal"""
    w = Wardrobe("girl", "#F0C39C", True)
    p = w.p
    p.fill("torso", "#F0E6D2", tex="linen").fill("arms", "#F0E6D2", .9, 2, tex="linen").fill("legs", "#EFE8DA", tex="linen").folds("arms", 5, .15, 1, 2).shade()
    p.shape("torso", ["front", "back"], [(-1, 0), (1, 0), (1, 1.45), (.45, 1.70), (.3, 1.25), (-.3, 1.25), (-.45, 1.70), (-1, 1.45)], "#B9566A", "linen")
    p.fill("torso", "#B9566A", 0, 1.45, ["left", "right"], tex="linen")
    for i in range(4):
        p.line("torso", "front", [(-.14, .45 + i * .2), (.14, .6 + i * .2)], "#F6E7C8", .03).line("torso", "front", [(.14, .45 + i * .2), (-.14, .6 + i * .2)], "#F6E7C8", .03)
    w.add("root", skirt(2.25, .62, .46, .05, 14, .09, seed=10), "linen_rose")
    hem(.62, .46, "cloth_cream", w, .10, 14, .09, 10, y_top=2.25)
    w.add("root", sheet(lambda u, v: ((u - .5) * (1.0 + .42 * v), 2.26 - 1.32 * v, .62 + .42 * v ** .8 + .03 * math.sin(u * 15) * v), 16, 10, .05), "linen_white")
    w.add("root", fem(band(2.18, 2.34, .10)), "cloth_cream")
    for s in SIDE:
        w.add("root", lock([(s * .05, 2.28, -.60), (s * .35, 2.5, -.72), (s * .42, 2.28, -.74), (s * .08, 2.24, -.66)], .11, .04), "cloth_cream")
        w.add("root", lock([(s * .04, 2.25, -.62), (s * .14, 1.9, -.86), (s * .22, 1.45, -1.0)], .12, .035, (.6, 1, 1, 1, 1, .7)), "cloth_cream")
    w.both("arm", lambda s: sleeve("arm", s, [(-.03, 2.86), (.05, 2.84), (.06, 2.92), (.14, 3.05), (.16, 3.25), (.10, 3.5), (.02, 3.7), (-.03, 3.72)], fold=lambda a, i, n: .02 * math.sin(a * 10) * (1 if 2 < i < 6 else 0)), "linen_cream")
    w.both("arm", lambda s: band(2.84, 2.92, .075, "arm", s, bevel=.015), "cloth_rose")
    robe_legs(w, "leather_brown", .7)
    rng = random.Random(4)
    w.add("neck", scalp(.94, .44, .10), "hair_brown")
    for a in range(60, 301, 17):
        w.add("neck", flow(a, 4.38 if a < 105 or a > 255 else 4.15, a, flick=-.01, curl=0, w=.17, t=.06, off=.045).tint(lo=.9, hi=1.1), "hair_brown")
    for a, y, c in ((-48, 4.55, -8), (-28, 4.78, -12), (-9, 4.88, -10), (9, 4.88, 10), (28, 4.78, 12), (48, 4.55, 8)):
        w.add("neck", flow(a, y, a * .25, flick=.05, curl=c, w=.16, t=.07, off=.065).tint(lo=.9, hi=1.1), "hair_brown")
    for s in SIDE:
        w.add("neck", braid([(s * .58, 4.32, -.18), (s * .74, 4.06, .05), (s * .76, 3.94, .45), (s * .66, 3.72, .72), (s * .62, 3.3, .74), (s * .60, 2.95, .68)], .115, 14, .6), "hair_brown")
        w.add("neck", torus(.075, .035, 12, 8).move(s * .60, 2.94, .68), "cloth_rose")
        w.add("neck", lock([(s * .60, 2.94, .68), (s * .60, 2.82, .71), (s * .59, 2.70, .69)], .075, .06), "hair_brown")
    for i, a in enumerate(range(-70, 71, 20)):            # a flower crown
        q = math.radians(a)
        c = (.66 * math.sin(q), 5.06 - .04 * abs(a) / 70, .66 * math.cos(q) - .04)
        for k in range(5):
            t = 2 * PI * k / 5
            w.add("neck", on_ring(sphere(.045, .045, .02, 8, 6).move(.055 * math.cos(t), .055 * math.sin(t), 0), a, c), "white_plain" if i % 2 else "cloth_rose")
        w.add("neck", on_ring(sphere(.032, seg=8, rings=6).move(0, 0, .015), a, c), "gold")
    return w.save()


def on_ring(m, a, c):
    return m.rot(-15, a, 0).move(*c)


def priest():
    """keeper of the Crystal: old, slow, has said the same sentence four thousand times"""
    w = Wardrobe("priest", "#EBC0A0")
    p = w.p
    p.fill("torso", "#F2EBDA").fill("arms", "#F2EBDA").fill("legs", "#DCD3BF").folds("torso", 5, .15).folds("arms", 5, .15).shade(low=.1)
    w.add("root", skirt(2.3, .14, .32, .05, 12, .07, seed=12), "cloth_white")
    hem(.14, .32, "gold", w, .12, 12, .07, 12)
    w.add("root", front_band(-.30, .30, .30, 2.3, .58, .92, .06), "velvet_blue")
    w.add("root", extrude([(-.30, 2.2), (.30, 2.2), (.30, 3.92), (-.30, 3.92)], .05, .015).move(0, 0, .55), "velvet_blue")
    for m, mt in crest(.8):
        w.add("root", m.move(0, 3.1, .60), mt)
    for i in range(3):
        w.add("root", star(.10, .04, n=4).rot(-9, 0, 0).move(0, 1.9 - i * .48, .66 + .31 * ((.4 + i * .48) / 2.0) ** .8), "gold")
    w.add("root", tube([(x, 2.28, z) for x, z in rrect_off(rrect(1, .5, .13), .12)], .05, 8, closed=True), "gold")
    w.add("root", scarf_wrap(.78, 3.94, (0, 0), .12, .18, 9, bump=.006, squash=.84), "cloth_white")
    wide_sleeves(w, "cloth_white", "gold", flare=.26)
    robe_legs(w, "leather_brown", .6)
    w.add("neck", scalp(.98, .40, .10), "hair_white")
    for a in range(80, 285, 20):
        w.add("neck", flow(a, 4.12, flick=.08, curl=4, w=.17, t=.07, off=.05), "hair_white")
    for q in beard(9, 78, 4.16, 2.75, .14, .17, .10, 7, point=.8):
        w.add("neck", q, "hair_white")
    for q in moustache(4.33, .34, .22, .07, 0, .075):
        w.add("neck", q, "hair_white")
    for q in brows(4.78, 9, 34, .07, .08, -.05, .03, tufts=3):
        w.add("neck", q, "hair_white")
    hh = lathe([(.66, 4.90), (.70, 4.90), (.72, 5.02), (.78, 5.5), (.74, 5.74), (.50, 5.92), (0, 5.98)], 40, sz=.94)
    w.add("neck", hh, "cloth_white")
    w.add("neck", lathe([(.68, 4.88), (.745, 4.88), (.755, 5.06), (.69, 5.06)], 40, sz=.94), "gold")
    w.add("neck", box([.20, .80, .05], .015).rot(4, 0, 0).move(0, 5.42, .74), "gold")
    w.add("neck", gem(.10, .08).rot(4, 0, 0).move(0, 5.44, .765), "gem_cyan")
    return w.save()


def baker():
    w = Wardrobe("baker", "#EDB48D")
    p = w.p
    p.fill("torso", "#E9DCC2", tex="linen").fill("arms", "#E9DCC2", .9, 2, tex="linen").fill("legs", "#6B5138", tex="linen").folds("torso", 5, .16).folds("arms", 5, .16, 1, 2).folds("legs", 5, .2).shade()
    w.both("arm", lambda s: sleeve("arm", s, [(-.03, 2.84), (.05, 2.80), (.105, 2.87), (.10, 2.98), (.05, 3.03), (-.03, 3.05)]), "linen_cream")
    w.add("root", skirt(2.3, 1.55, .12, .05, 8, .04, seed=3), "linen_mustard")
    w.add("root", rlathe(1.0, .5, .13, [(-.03, 2.35), (.06, 2.33), (.09, 2.6), (.08, 3.1), (.05, 3.5), (-.03, 3.52)], shape=lambda x, z, y: (x, z + (.16 * math.sin(PI * (y - 2.3) / 1.25) if z > 0 else 0))), "linen_mustard")
    w.add("root", sheet(lambda u, v: ((u - .5) * 1.5, 3.55 - 2.75 * v, .64 + .15 * math.sin(PI * min(1, v * 1.9)) + .13 * v + .02 * math.sin(u * 12) * v), 14, 14, .05), "linen_white")
    w.add("root", band(2.24, 2.34, .10), "cloth_white")
    robe_legs(w, "leather_brown", .8)
    w.add("neck", scalp(.98, .42, .16), "hair_copper")
    for a in range(70, 295, 20):
        w.add("neck", flow(a, 4.3, flick=.04, curl=3, w=.16, t=.06, off=.045), "hair_copper")
    for q in moustache(4.34, .46, .08, .10, .20, .11):
        w.add("neck", q, "hair_copper")
    for q in brows(4.78, 10, 34, .06, .05, -.03, .03):
        w.add("neck", q, "hair_copper")
    w.add("neck", lathe([(.64, 4.92), (.69, 4.92), (.69, 5.12), (.64, 5.14)], 36), "cloth_white")
    w.add("neck", sphere(.80, .30, .80, 28, 12).warp(lambda V: V + np.stack([0 * V[:, 0], .05 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 7) * np.hypot(V[:, 0], V[:, 2]), 0 * V[:, 0]], 1)).move(.05, 5.28, -.04), "cloth_white")
    return w.save()


def woman():
    w = Wardrobe("woman", "#C98F68", True)
    p = w.p
    p.fill("torso", "#3E6E8E", tex="linen").fill("arms", "#3E6E8E", .7, 2, tex="linen").fill("legs", "#5C4636").folds("torso", 5, .18).folds("arms", 5, .18).shade()
    p.shape("torso", "front", [(-.42, 2), (.42, 2), (.25, 1.55), (-.25, 1.55)], "#F0E6D2", "linen")
    w.add("root", skirt(2.28, .22, .40, .05, 13, .08, seed=14), "linen_teal_dark")
    w.add("root", sheet(lambda u, v: ((u - .5) * (1.1 + .3 * v), 2.3 - 1.7 * v, .62 + .38 * v ** .8 + .03 * math.sin(u * 13) * v), 16, 10, .05), "linen_mustard")
    w.add("root", fem(band(2.2, 2.4, .16)), "leather_brown")
    w.both("arm", lambda s: band(2.66, 2.80, .055, "arm", s), "cloth_cream")
    sh = sheet(lambda u, v: (math.sin((u - .5) * 5.6) * (.72 + .46 * v), 4.08 - .42 * v - .25 * v * max(0, -math.cos((u - .5) * 5.6)), math.cos((u - .5) * 5.6) * (.68 + .14 * v)), 40, 6, .05)
    w.add("root", sh, "knit_orange")
    robe_legs(w, "leather_dark", .6)
    w.add("neck", scalp(.94, .44, .10), "hair_black")
    for a, y, c in ((-44, 4.6, -8), (-24, 4.8, -12), (24, 4.8, 12), (44, 4.6, 8)):
        w.add("neck", flow(a, y, a * .2, flick=.04, curl=c, w=.16, t=.07, off=.05), "hair_black")
    w.add("neck", scalp(1.02, .40, .06, off=.085), "linen_red")          # headscarf with a knot behind
    w.add("neck", rim(1.02, .40, .06, .085, .03), "linen_red")
    w.add("neck", sphere(.12, .10, .09, 12, 8).move(0, 4.20, -.74), "linen_red")
    for s in SIDE:
        w.add("neck", lock([(0, 4.2, -.76), (s * .14, 4.0, -.90), (s * .22, 3.7, -.94)], .12, .035, (.6, 1, 1, 1, .9, .3)), "linen_red")
    return w.save()


def farmer():
    w = Wardrobe("farmer", "#C58A5E")
    p = w.p
    p.fill("torso", "#B9773B", tex="linen").fill("arms", "#DCCBA6", .7, 2, tex="linen").fill("legs", "#4F5B3C", .6, 2, tex="linen").folds("torso", 5, .2).folds("arms", 5, .18).folds("legs", 5, .2).grime("legs", .4, .6, 1.5).shade()
    w.add("root", skirt(2.3, 1.45, .14, .05, 9, .05, seed=15), "linen_orange")
    w.add("root", band(2.20, 2.40, .09), "leather_dark")
    w.add("root", buckle(.3, .26, .05, .05).move(0, 2.30, .615), "iron")
    for s in SIDE:
        w.add("root", extrude([(-.10, 2.35), (.10, 2.35), (.10, 3.95), (-.10, 3.95)], .05, .015).move(s * .55, 0, .545), "leather_brown")
        w.add("root", extrude([(-.10, 2.35), (.10, 2.35), (.10, 3.95), (-.10, 3.95)], .05, .015).move(s * .55, 0, -.545), "leather_brown")
    for s, j in ((1, "lhip"), (-1, "rhip")):
        for mesh, role in boot(s, .9, cuff=.15):
            w.add(j, mesh, {"body": "leather_dark", "sole": "leather_black", "cuff": "leather_brown"}[role])
    w.add("neck", scalp(.95, .42, .16), "hair_grey")
    for a in range(70, 295, 20):
        w.add("neck", flow(a, 4.25, flick=.07, curl=3, w=.16, t=.06, off=.045), "hair_grey")
    for q in beard(9, 84, 4.20, 3.95, .05, .14, .07, 11):
        w.add("neck", q, "hair_grey")
    n = 60
    br = [[(r * math.sin(2 * PI * i / n), 4.94 + dy + .05 * ((r - .6) / .7) * math.sin(4 * PI * i / n), r * math.cos(2 * PI * i / n)) for i in range(n)] for r, dy in ((.58, 0), (.9, -.05), (1.28, -.10), (1.29, -.06), (.9, .0), (.62, .06))]
    w.add("neck", fix_out(loft(br + [br[0]], caps=False, crease=50)), "thatch")
    w.add("neck", lathe([(.66, 4.94), (.64, 5.2), (.52, 5.42), (.25, 5.50), (0, 5.51)], 36), "thatch")
    w.add("neck", lathe([(.64, 5.0), (.685, 5.0), (.67, 5.14), (.62, 5.14)], 36), "cloth_red")
    return w.save()


CAST = {"rook": rook, "king": king, "guard": guard, "guard2": guard2, "guard3": guard3, "guard4": guard4, "prisoner": prisoner, "warrior": warrior, "mage": mage, "healer": healer, "summoner": summoner,
        "girl": villager_girl, "priest": priest, "baker": baker, "woman": woman, "farmer": farmer}


def look(name):
    return json.load(open(f"{ROOT}/assets/medieval/chars/{name}/char.json"))


if __name__ == "__main__":
    for k in sys.argv[1:] or CAST:
        CAST[k]()
