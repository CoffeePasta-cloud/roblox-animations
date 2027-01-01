"""The corner cafe: two floors, every side built (front with shopfront and awnings, brick sides with windows, pipes and a painted cup, yard side with a door, bins and pipes,
roof with a giant coffee cup), furnished inside. Its front is made of loose pieces, so a lorry can go through it.
Local axes: front wall's outer face at z = 0 looking +z, x -14..14, ground y 0, back wall at z -22. `python -m sets.city.cafe` writes assets/city/cafe*.glb and sets/city/cafe.json
(pieces: [{f: file, c: centre, h: half size, hull: [[x, y, z], ...], m: mass, k: kind}])."""
import json

from shapely.geometry import MultiPoint, Point, Polygon, box as rect
from shapely.ops import unary_union, voronoi_diagram

from sets.city.parts import *

W, D, H1, H = 28.0, 22.0, 10.2, 20.0
GW = [(-12.4, -4.0, 1.9, 8.3), (4.0, 12.4, 1.9, 8.3)]       # shop windows
DOOR = (-2.7, 2.7, 0, 8.2)
UPX = (-9.9, -3.3, 3.3, 9.9)
UW = [(x - 1.65, x + 1.65, 12.9, 17.7) for x in UPX]
LOOSE = []


def piece(m, kind, mass=1.0, hull=None):
    lo, hi = m.bounds(); c = (lo + hi) / 2
    f = f"cafe_bits/{kind}_{sum(1 for p in LOOSE if p['k'] == kind):02d}"
    m.save(f"assets/city/{f}.glb", pivot=c)
    LOOSE.append(dict(f=f, c=[round(float(v), 4) for v in c], h=[round(float(v), 4) for v in (hi - lo) / 2], m=mass, k=kind,
                      **({"hull": [[round(float(a - b), 3) for a, b in zip(p, c)] for p in hull]} if hull is not None else {})))


def slab(P, t, face, back="plasterboard", side="rubble", z=0):
    """a wall piece: outline P in x, y, outer face at z; painted in front, plaster behind, rubble on the broken edges"""
    q = extrude(list(P.exterior.coords)[:-1], t, 0).move(0, 0, z - t / 2)
    n = fnormals(q.V[q.F]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    m = Model()
    for k, mt in ((n[:, 2] > .9, face), (n[:, 2] < -.9, back), (np.abs(n[:, 2]) <= .9, side)):
        if k.any():
            m.add(Mesh(q.V, q.F[k], None, 20), mt)
    return m


def polys(g):
    return [p for p in getattr(g, "geoms", [g]) if isinstance(p, Polygon) and p.area > .05]


def front(st):
    """the front wall: whole ends go to the static model, the rest breaks into pieces"""
    R = np.random.default_rng(7)
    holes = unary_union([rect(a, c, b, d) for a, b, c, d in GW + UW] + [rect(DOOR[0], -1, DOOR[1], DOOR[3])])
    pts = [(x + R.uniform(-.95, .95), y + R.uniform(-.7, .7)) for i, y in enumerate(np.arange(.6, H + 1, 1.85)) for x in np.arange(-15, 15.1, 2.5) + (i % 2) * 1.25]
    cells = voronoi_diagram(MultiPoint(pts), envelope=rect(-16, -2, 16, H + 2))
    for band, mt in ((rect(-14, 0, 14, 9.3), "p_green"), (rect(-14, 9.3, 14, H), "brick_red")):
        keep = []
        for c in cells.geoms:
            for p in polys(c.intersection(band).difference(holes)):
                p = p.simplify(.001)
                if len(p.interiors) or abs(p.centroid.x) > 12.6 or p.centroid.y > 18.6:
                    keep.append(p); continue
                m = slab(p, .8, mt)
                xy = list(p.convex_hull.exterior.coords)[:-1]
                piece(m, "wall", round(p.area * .8, 2), [(x, y, z) for x, y in xy for z in (0, -.8)])
        for p in polys(unary_union(keep)):
            q = Polygon(p.exterior, p.interiors) if not p.interiors else None
            if q is not None:
                st.merge(slab(q, .8, mt, side=mt))
            else:
                for c in polys(p.difference(rect(-13.0, -1, 13.0, 17))) + polys(p.intersection(rect(-13.0, -1, 13.0, 17))):
                    st.merge(slab(Polygon(c.exterior), .8, mt, side=mt))


def shopfront(st):
    for s, (a, b, c, d) in zip((-1, 1), GW):
        x, w, h, y = (a + b) / 2, b - a, d - c, (c + d) / 2
        # frames: four bars and two mullions, each a piece
        for X0, X1, Y0, Y1 in ((a, a + .34, c, d), (b - .34, b, c, d), (a + .34, b - .34, d - .34, d), (a + .34, b - .34, c, c + .34), (x - 1.5, x - 1.26, c + .34, d - .34), (x + 1.26, x + 1.5, c + .34, d - .34)):
            m = Model(); block(m, "p_cream", X0, X1, Y0, Y1, -.55, -.12); piece(m, "frame", .5)
        m = Model(); block(m, "p_cream", a - .25, b + .25, c - .3, c + .02, -.3, .45, .06); piece(m, "sill", 1.2)
        m = Model(); m.add(box([w - .5, h - .5, .06]).move(x, y, -.33), "glass"); piece(m, "glass", .3)
        # awning in four lengths
        A = awning(w + 1.0, n=12)
        for k in range(4):
            q = Model(); ww = (w + 1.0) / 4
            q.merge(awning(ww, n=3, a=("cloth_red", "cloth_white")[k % 2], b=("cloth_white", "cloth_red")[k % 2]), (x - (w + 1) / 2 + ww * (k + .5), 9.15, .03))
            q.add(tube([(x - (w + 1) / 2 + ww * k + .05, 9.1, .05), (x - (w + 1) / 2 + ww * k + .05, 7.5, 2.55)], .05, 6), "iron")
            piece(q, "awning", .5)
        # goods in the window: cakes on stands
        for k, mt in enumerate(("f_flower", "f_lemon", "f_plum")):
            q = Model(); px = x - 2.6 + 2.6 * k
            q.add(lathe([(0, 0), (.45, 0), (.4, .08), (.1, .16), (.1, .7), (.75, .78), (.75, .86), (0, .86)], 22), "china"); q.add(cyl(.58, h=.55, seg=22, bevel=.1, y0=.86), mt); q.add(sphere(.12, None, None, 8, 6).move(0, 1.48, 0), "f_apple")
            z = Model(); z.merge(q, (px, 2.35, -1.5)); piece(z, "cake", .4)
        m = Model(); block(m, "oak", a + .1, b - .1, 2.1, 2.34, -2.3, -.85); block(m, "p_green", a + .3, b - .3, 0, 2.1, -2.1, -1.0); piece(m, "shelf", 2)
    # door: two leaves with glass, a step, fanlight bar
    for s in (-1, 1):
        m = Model(); x0, x1 = (-2.45, -.04) if s < 0 else (.04, 2.45)
        m.add(extrude([(x0, .1), (x1, .1), (x1, 7.0), (x0, 7.0)], .26, .04, holes=[[(x0 + .42, 1.7), (x1 - .42, 1.7), (x1 - .42, 6.5), (x0 + .42, 6.5)]]).move(0, 0, -.35), "p_red")
        m.add(box([x1 - x0 - .9, .9, .1], .05).move((x0 + x1) / 2, .95, -.2), "p_red"); m.add(tube([(-.22 if s < 0 else .22, 2.9, -.12), (-.22 if s < 0 else .22, 2.9, .05), (-.22 if s < 0 else .22, 4.4, .05), (-.22 if s < 0 else .22, 4.4, -.12)], .05, 7), "gold")
        piece(m, "door", 2)
        m = Model(); m.add(box([x1 - x0 - .84, 4.8, .05]).move((x0 + x1) / 2, 4.1, -.35), "glass"); piece(m, "glass", .2)
    m = Model(); m.add(img(1.3, .65, "s_closed").move(-1.25, 5.1, -.28), "s_closed"); m.add(box([1.3, .65, .05]).move(-1.25, 5.1, -.315), "p_white"); piece(m, "card", .1)
    for x in (-2.58, 2.58):
        m = Model(); block(m, "p_cream", x - .14, x + .14, 0, 8.2, -.6, -.1); piece(m, "frame", .5)
    m = Model(); block(m, "p_cream", -2.44, 2.44, 7.05, 7.3, -.6, -.1); block(m, "p_cream", -2.44, 2.44, 7.95, 8.2, -.6, -.1); m.add(box([4.8, .7, .05]).move(0, 7.62, -.35), "win_warm"); piece(m, "fan", .6)
    # sign: dark board in three lengths with a gold edge, lamps over it, four solid letters
    for k in range(3):
        a = -9 + 6 * k
        m = Model(); block(m, "darkwood", a, a + 6, 9.45, 12.2, .02, .34, .03); block(m, "gold", a, a + 6, 9.38, 9.56, .0, .46, .03); block(m, "gold", a, a + 6, 12.08, 12.26, .0, .46, .03)
        if k != 1:
            e = a if k == 0 else a + 6
            block(m, "gold", e - .09, e + .09, 9.38, 12.26, .0, .47, .03)
        piece(m, "sign", 2.5)
    ws = [glyph(c, 1.9, .42, .05) for c in "CAFE"]
    tot = sum(a for _, a in ws) * 1.14; p = -tot / 2
    for (g, a) in ws:
        m = Model(); m.add(g.move(p + a * .57, 9.88, .58), "gold"); piece(m, "letter", .5); p += a * 1.14
    for x in (-7.6, 7.6):
        m = Model(); m.merge(mug(.85), (x - .25, 10.05, .36)); m.V = None; piece(m, "cup", .6)
    for x in (-8, -4, 0, 4, 8):
        m = Model(); m.add(tube([(x, 12.5, 0), (x, 12.95, .5), (x, 12.9, 1.0)], .06, 7), "iron"); m.add(lathe([(.08, .35), (.18, .3), (.42, 0)], 16).rot(20, 0, 0).move(x, 12.55, 1.05), "p_dark"); m.add(sphere(.2, None, None, 10, 6).move(x, 12.56, 1.06), "bulb")
        piece(m, "lamp", .2)
    # upstairs windows
    for i, (a, b, c, d) in enumerate(UW):
        m = Model(); m.merge(window(b - a, d - c, glass="win_warm" if i == 2 else "win_sky", bars=(1, 1), sill="curb", lintel="curb", box_="oak", seed=i), ((a + b) / 2, (c + d) / 2, 0)); piece(m, "upwin", 1.6)


def sides(st):
    for s in (-1, 1):                                                 # +x side and -x side
        q = Model()
        wins = [(-8.5, -5.0, 2.6, 7.6), (1.0, 4.5, 2.6, 7.6)]; ups = [(x - 1.5, x + 1.5, 12.9, 17.5) for x in (-7.6, 0, 7.6)]
        q.add(wall(D - 1.6, H, wins + ups), "brick_red")
        for i, (a, b, c, d) in enumerate(wins):
            q.merge(window(b - a, d - c, glass="glass", bars=(1, 1), lintel="curb"), ((a + b) / 2, (c + d) / 2, 0))
            q.merge(awning(b - a + .8, n=5, d=1.5, h=1.0), ((a + b) / 2, d + .9, .02))
        for i, (a, b, c, d) in enumerate(ups):
            q.merge(window(b - a, d - c, glass=("win_sky", "win_warm", "win_dark")[(i + (s > 0)) % 3], lintel="curb", box_="oak" if i == 1 else None, seed=i + 9), ((a + b) / 2, (c + d) / 2, 0))
        q.add(box([D - 1.7, 1.2, .3], .05).move(0, .6, .1), "curb"); q.add(box([D - 1.7, .5, .36], .05).move(0, 10.1, .1), "curb")
        # rain pipe, wall lamps, vent, meter, cables
        q.add(tube([(9.2, 20.0, .5), (9.2, 19.2, .35), (9.2, .6, .35), (9.2, .3, .75)], .19, 10), "p_cream")
        for y in (3, 8, 13.4, 17.8):
            q.add(torus(.22, .05, 12, 6).move(9.2, y, .35), "iron")
        for x in (-2.4, 7.0):
            q.add(tube([(x, 7.9, 0), (x, 8.3, .6)], .06, 7), "iron"); q.add(lathe([(.1, .5), (.25, .42), (.45, 0)], 14).move(x, 7.7, .7), "p_dark"); q.add(sphere(.24, None, None, 10, 6).move(x, 7.68, .7), "bulb")
        if s > 0:                                                     # a big cup painted on the brick, steam above it
            q.add(lathe([(0, 0), (1, 0)], 4) if False else extrude([(-3.2, 3.3), (-1.2, 3.3), (-.75, 5.9), (-3.65, 5.9)], .05, 0).move(0, 0, .035), "p_white")
            q.add(extrude([(-3.65, 5.9), (-.75, 5.9), (-.8, 5.55), (-3.6, 5.55)], .03, 0).move(0, 0, .075), "coffee")
            q.add(tube([(-.9, 5.3, .03), (-.1, 5.2, .03), (-.1, 4.3, .03), (-1.02, 4.1, .03)], .11, 6), "p_white")
            for k in range(3):
                q.add(tube([(-3.1 + .9 * k + .16 * math.sin(y * 3.2), 6.35 + y, .03) for y in np.linspace(0, 1.5, 9)], .07, 6), "p_white")
        else:                                                         # cooling unit and its pipe
            q.add(box([2.4, 1.9, 1.3], .1).move(-2.1, 4.6, .8), "p_white"); q.add(torus(.7, .05, 20, 6).rot(90, 0, 0).move(-2.1, 4.6, 1.47), "p_grey")
            for k in range(3):
                q.add(box([1.3, .05, .05]).rot(0, 0, 60 * k).move(-2.1, 4.6, 1.48), "p_grey")
            for x in (-3, -1.2):
                q.add(box([.12, .12, 1.2]).move(x, 3.58, .6), "iron")
            q.add(tube([(-3.4, 4.6, .3), (-4.0, 4.6, .25), (-4.0, 10.0, .25)], .08, 7), "p_white")
        R_ = Model(); R_.merge(q, (0, 0, 0)); st.merge(R_, (s * W / 2, 0, -D / 2), 90 * s)
        # corner stones
        for z in (-.0, -D):
            for k in range(10):
                w = .95 if k % 2 else .7
                st.add(box([w, 1.02, w], .06).move(s * (W / 2 - w / 2 + .1), 9.95 + k * 1.02 if z == 0 else .55 + k * 2.0, (-w / 2 + .1) if z == 0 else (-D + w / 2 - .1)), "curb")


def back(st):
    q = Model()
    ups = [(x - 1.5, x + 1.5, 12.9, 17.5) for x in (-9.5, -3.2, 3.2, 9.5)]; low = [(5.5, 9.5, 4.0, 7.2)]; dr = (-7.0, -3.2, .001, 7.4)
    q.add(wall(W, H, low + ups + [dr]), "brick_red")
    for i, (a, b, c, d) in enumerate(ups):
        q.merge(window(b - a, d - c, glass=("win_sky", "win_dark", "win_sky", "win_warm")[i], lintel="curb"), ((a + b) / 2, (c + d) / 2, 0))
    a, b, c, d = low[0]; q.merge(window(b - a, d - c, glass="win_dark", bars=(3, 0), lintel="curb"), ((a + b) / 2, (c + d) / 2, 0))
    q.add(box([3.9, 7.5, .3], .05).move(-5.1, 3.7, -.35), "p_teal"); q.add(box([2.8, 2.6, .1], .04).move(-5.1, 5.4, -.17), "p_dark"); q.add(box([2.8, 2.2, .1], .04).move(-5.1, 1.9, -.17), "p_teal"); q.add(sphere(.16, None, None, 10, 6).move(-3.6, 3.6, -.1), "gold")
    for s in (-1, 1):
        q.add(box([.34, 7.62, .34], .04).move(-5.1 + s * 2.03, 3.79, .02), "curb")
    q.add(box([4.6, .4, .4], .05).move(-5.1, 7.7, .02), "curb"); q.add(box([5.6, .35, 2.2], .05).move(-5.1, .17, 1.05), "curb")
    q.merge(awning(5, a="cloth_green", b="cloth_white", d=1.8, h=.9, n=6), (-5.1, 9.2, .02))
    q.add(box([W, 1.2, .3], .05).move(0, .6, .1), "curb") if False else None
    for x0, x1 in ((-14, -8), (-2.2, 14)):
        q.add(box([x1 - x0 - .1, 1.2, .3], .05).move((x0 + x1) / 2, .6, .1), "curb")
    q.add(box([W - .2, .5, .36], .05).move(0, 10.1, .1), "curb")
    q.add(tube([(12.6, 20, .5), (12.6, 19.2, .35), (12.6, .6, .35), (12.6, .3, .8)], .19, 10), "p_cream")
    q.add(tube([(1.2, .4, .3), (1.2, 8.9, .3), (11.4, 8.9, .3), (11.4, 11.6, .3)], .13, 8), "steel"); q.add(tube([(1.7, .4, .3), (1.7, 8.4, .3), (10.9, 8.4, .3), (10.9, 11.6, .3)], .13, 8), "p_red")
    q.add(box([1.5, 2.0, .6], .06).move(2.9, 4.2, .3), "p_grey"); q.add(cyl(.4, h=.1, seg=18).rot(90, 0, 0).move(2.9, 4.5, .6), "china")
    q.add(box([2.2, 1.6, 1.0], .2).move(-10.8, 7.6, .5), "steel"); q.add(tube([(-10.8, 8.3, .7), (-10.8, 20.6, .7), (-10.8, 21.6, .7)], .5, 14), "steel"); q.add(lathe([(.75, 0), (.1, .5), (0, .5)], 16).move(-10.8, 21.75, .7), "steel")
    # bins, crates, milk cans in the yard
    for x, c in ((5.2, "p_green"), (9.0, "p_blue")):
        q.add(loft([[(x + a * 1.55 * s, y, 2.2 + b * 1.05 * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, s in ((.35, .9), (2.9, 1))]), c)
        q.add(box([3.3, .22, 2.3], .06).rot(-7, 0, 0).move(x, 3.1, 2.2), "p_dark")
        for a in (-1.1, 1.1):
            q.add(cyl(.2, h=.2, seg=12).rot(0, 0, 90).move(x + a, .2, 2.9), "rubber"); q.add(cyl(.2, h=.2, seg=12).rot(0, 0, 90).move(x + a, .2, 1.5), "rubber")
    for x, y, r in ((-9.9, .75, 4), (-9.8, 2.2, -8), (-11.8, .75, 12)):
        for k in range(4):
            for z in (1.0, 2.5):
                q.add(box([1.7, .28, .1], .02).rot(0, r, 0).move(x, y - .55 + .37 * k, z), "planks")
        for a in (-.8, .8):
            q.add(box([.12, 1.4, 1.6], .02).move(x + a, y, 1.75), "planks")
    st.merge(q, (0, 0, -D), 180)


def roof(st):
    block(st, "roofing", -W / 2 + .5, W / 2 - .5, H - .6, H + .1, -D + .5, -.5)
    for s in (-1, 1):
        block(st, "brick_red", s * (W / 2 - .35) - .35, s * (W / 2 - .35) + .35, H, H + 1.5, -D, 0, 0); block(st, "curb", s * (W / 2 - .3) - .55, s * (W / 2 - .3) + .55, H + 1.5, H + 1.85, -D - .25, .25)
    for z0, z1 in ((-.7, 0), (-D, -D + .7)):
        block(st, "brick_red", -W / 2 + .7, W / 2 - .7, H, H + 1.49, z0, z1, 0); block(st, "curb", -W / 2 + .85, W / 2 - .85, H + 1.49, H + 1.84, z0 - .25, z1 + .25)
    block(st, "curb", -W / 2 - .3, W / 2 + .3, H - .55, H + .0, -.3, .45, .08)                  # front cornice with little brackets
    for x in np.linspace(-13.2, 13.2, 17):
        block(st, "curb", x - .2, x + .2, H - 1.15, H - .5, -.1, .34, .05)
    st.add(box([4.2, 2.4, 3.2], .1).move(-7.5, H + 1.3, -14), "p_grey"); st.add(torus(.95, .08, 24, 6).move(-7.5, H + 2.55, -14), "p_dark")
    for k in range(4):
        st.add(box([1.8, .05, .14]).rot(0, 45 * k, 0).move(-7.5, H + 2.56, -14), "p_dark")
    st.add(tube([(-5.4, H + .8, -14), (-3, H + .5, -14), (-3, H + .3, -19)], .18, 8), "steel")
    st.add(loft([[(6 + a * 2.2 * s, H + y, -15 + b * 1.6 * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, s in ((0, 1), (.7, 1))]), "p_cream")                # skylight
    st.add(loft([[(6 + a * 2.0 * s, H + y, -15 + b * 1.4 * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, s in ((.7, 1), (1.7, .35))]), "win_sky")
    for x, z in ((1, -18), (10.6, -9)):
        st.add(lathe([(.55, 0), (.1, .4), (0, .4)], 14).move(x, H + 1.35, z), "steel"); st.add(cyl(.3, h=1.3, seg=14, y0=H).move(x, 0, z), "steel")
    # stand of the big cup
    block(st, "steel_dark", -2.6, 2.6, H + .1, H + .5, -5.9, -1.3)
    for x in (-2.1, 2.1):
        for z in (-5.3, -1.9):
            st.add(box([.3, 2.4, .3], .03).move(x, H + 1.5, z), "steel_dark")
    st.add(box([5.0, .35, 4.6], .05).move(0, H + 2.7, -3.6), "steel_dark")
    c = Model(); c.merge(saucer_cup(), (0, H + 2.9, -3.6)); piece(c, "bigcup", 14, [(3.3 * math.cos(a) * k, H + 2.9 + y, -3.6 + 3.3 * math.sin(a) * k) for y, k in ((0, .5), (.5, 1), (4.6, .85)) for a in np.linspace(0, 2 * PI, 12, endpoint=False)])


def saucer_cup():
    """the giant cup on the roof: white china with a red band, on a saucer"""
    m = Model(); r = 2.55
    m.add(lathe([(0, 0), (1.5, 0), (1.7, .12), (3.3, .5), (3.35, .6), (3.2, .62), (1.7, .32), (0, .3)], 40), "china")
    m.add(lathe([(0, .3), (1.35, .3), (1.75, .7), (2.3, 1.8), (r, 3.2), (r, 4.5), (r - .14, 4.62), (r - .28, 4.5), (r - .28, 3.9)], 44), "china")
    m.add(lathe([(2.47, 2.55), (2.56, 2.6), (2.62, 3.25), (2.615, 3.5), (2.5, 3.5)], 44), "p_red"); m.add(cyl(r - .25, h=.05, seg=40, y0=4.05), "coffee")
    m.add(tube([(2.4, 4.0, 0), (3.3, 4.1, 0), (3.95, 3.5, 0), (3.9, 2.5, 0), (3.1, 1.7, 0), (2.25, 1.7, 0)], .27, 12), "china")
    return m


def inside(st):
    X, Z = W / 2 - .8, D - .8
    block(st, "checker", -X - .3, X + .3, -.3, .08, -Z - .3, -.1, 0)
    block(st, "oak", -X - .2, X + .2, H1 - .3, H1 + .15, -Z - .2, -10.0, 0); block(st, "plasterboard", -X - .2, X + .2, H1 - .55, H1 - .31, -Z - .2, -10.05, 0)
    R9 = random.Random(9); xs = list(np.linspace(-X - .1, X + .1, 12))                        # the front half of the floor above: loose lengths of floor, ceiling and beam
    for i in range(11):
        a, b = xs[i] + .01, xs[i + 1] - .01; z0 = -10 if i % 2 else -10 + .0
        for za, zb in ((z0, -5.4 + R9.uniform(-.6, .6)),):
            for c, d in ((za, zb), (zb + .02, -1.0)):
                m = Model(); block(m, "oak", a, b, H1 - .3, H1 + .15, c, d, 0); block(m, "plasterboard", a, b, H1 - .55, H1 - .31, c + .03, d - .03, 0)
                if i % 2:
                    block(m, "darkwood", (a + b) / 2 - .2, (a + b) / 2 + .2, H1 - .93, H1 - .54, c, d, .03)
                piece(m, "floor", 2.2)
    for s in (-1, 1):                                                 # lining with a wooden dado, holes where the side windows are (local x of the side wall = -s * z)
        for z0, z1, y0, y1 in ((-Z, -16, .1, H1 - .5), (-12.5, -10, .1, H1 - .5) if False else (-Z, -19.6, .1, H1 - .5), (-Z, -.9, 0.08, 2.4), (-Z, -.9, 7.9, H1 - .5)):
            pass
    for x in np.linspace(-X + .6, X - .6, 7):
        block(st, "darkwood", x - .22, x + .22, H1 - .95, H1 - .54, -Z, -10.0, .03)
    # back wall inside: cream plaster, boards below, menu, shelves with cups and bottles, clock
    block(st, "stucco_cream", -X, X, .08, H1 - .54, -Z - .05, -Z + .12, 0); block(st, "oak", -X, X, .08, 2.5, -Z + .1, -Z + .24, .02)
    st.add(box([8.4, 3.3, .2], .05).move(-2.5, 7.0, -Z + .25), "darkwood"); st.add(img(8.1, 3.1, "s_menu").move(-2.5, 7.0, -Z + .37), "s_menu")
    R = random.Random(4)
    for y in (4.6, 6.5, 8.2):
        block(st, "darkwood", 4.0, 11.4, y - .1, y + .08, -Z + .12, -Z + 1.1, .02)
        for k in range(11):
            x = 4.4 + .64 * k
            if R.random() < .5:
                st.merge(mug(.24, R.choice(("china", "p_red", "p_yellow", "p_teal"))), (x, y + .08, -Z + .62), R.randrange(360))
            else:
                c = R.choice(("f_apple", "f_orange", "p_teal", "coffee", "p_cream")); st.add(lathe([(0, 0), (.2, 0), (.2, .7), (.08, .95), (.08, 1.2), (0, 1.2)], 12).move(x, y + .08, -Z + .62), c)
    # counter with a pastry case, till and espresso machine
    block(st, "p_green", -9.5, 4.5, .08, 3.0, -16.6, -14.8); block(st, "oak", -9.8, 4.8, 3.0, 3.25, -16.9, -14.5, .05)
    for k in range(7):
        block(st, "p_cream", -9.1 + 1.95 * k, -7.6 + 1.95 * k, .5, 2.6, -14.82, -14.72, .03)
    block(st, "steel", -2.2, 1.4, 3.25, 5.0, -16.5, -15.1, .12); block(st, "p_red", -2.25, 1.45, 4.6, 5.3, -16.55, -15.0, .12)
    for x in (-1.5, -.4, .7):
        st.add(cyl(.18, h=.5, seg=12).move(x, 4.0, -14.95), "chrome"); st.merge(mug(.2), (x, 3.3, -14.85))
    block(st, "oak", -8.9, -4.0, 3.25, 3.4, -16.4, -14.9); st.add(box([4.8, 1.9, 1.4], .05).move(-6.45, 4.35, -15.65), "glass")
    for k in range(8):
        st.add(R.choice((cyl(.28, h=.3, seg=14, bevel=.08), torus(.2, .11, 14, 8).move(0, .12, 0))).move(-8.4 + .56 * k, 3.45, -15.3 - .5 * (k % 2)), R.choice(("f_flower", "coffee", "f_lemon", "p_cream")))
    block(st, "p_dark", 2.5, 3.9, 3.25, 4.4, -16.2, -15.2, .1)
    for x in (-8, -3, 2, 7):                                          # hanging lamps
        m = Model(); m.add(cyl(.03, h=2.3, seg=6, y0=H1 - 2.9).move(x, 0, -7), "p_black"); m.add(lathe([(.1, .6), (.3, .5), (.85, 0), (.8, 0), (.26, .42)], 20).move(x, H1 - 3.2, -7), "p_teal"); m.add(sphere(.28, None, None, 12, 8).move(x, H1 - 3.15, -7), "bulb"); piece(m, "pendant", .4)
    for z, c in ((-5.2, "p_red"), (-10.6, "p_yellow")):                # pictures on the walls
        for s in (-1, 1):
            st.add(box([.12, 1.9, 1.5], .03).move(s * (X + .0) - s * .05, 5.6, z - 3.1), "darkwood"); st.add(box([.12, 1.6, 1.2], .01).move(s * X - s * .1, 5.6, z - 3.1), c)
    # upstairs: a storeroom with shelves and boxes, a warm bulb
    block(st, "stucco_yellow", -X, X, H1 + .15, H - .7, -Z - .05, -Z + .12, 0)
    for x in (-9.5, -3.5, 2.5, 8.5):
        for y in (12.0, 14.5, 17.0):
            block(st, "oak", x - 2.4, x + 2.4, y - .1, y + .08, -Z + .12, -Z + 2.2, .02)
            for k in range(3):
                s = R.uniform(1.0, 1.5); st.add(box([s, s * .95, s], .05).rot(0, R.uniform(-12, 12), 0).move(x - 1.5 + 1.5 * k, y + .08 + s * .475, -Z + 1.2), R.choice(("planks", "p_brown", "p_cream")))
    st.add(cyl(.03, h=1.6, seg=6, y0=H - 2.3).move(0, 0, -12), "p_black"); st.add(sphere(.3, None, None, 12, 8).move(0, H - 2.4, -12), "bulb")
    # loose furniture
    for i, (x, z) in enumerate(((-8.6, -5.4), (-3.2, -6.2), (2.6, -5.0), (8.4, -6.0), (5.4, -11.0), (-5.8, -11.2))):
        m = Model(); m.merge(table(1.3), (x, .1, z)); piece(m, "table", 1.5)
        for k, a in enumerate((90 + 20 * (i % 3), 270 + 14 * (i % 2))):
            m = Model(); m.merge(chair(("p_red", "p_yellow", "p_teal")[(i + k) % 3]), (x + 2.15 * math.sin(math.radians(a)), .1, z + 2.15 * math.cos(math.radians(a))), a + 180); piece(m, "chair", .6)


def outside():
    """on the pavement in front (y 0 = pavement)"""
    for i, x in enumerate((-9.2, 8.6)):
        m = Model(); m.merge(table(1.25), (x, 0, 3.9)); piece(m, "outtable", 1.5)
        m = Model(); m.merge(umbrella(), (x + 1.9, 0, 4.2)); piece(m, "umbrella", 1.2)
        for a in (-90, 20 if i else -20):
            m = Model(); m.merge(chair("p_teal"), (x + 2.0 * math.sin(math.radians(a)), 0, 3.9 + 2.0 * math.cos(math.radians(a))), a + 180); piece(m, "outchair", .6)
    for x in (-3.9, 3.9):
        m = Model(); m.merge(planter(1.5, int(x)), (x, 0, 1.0)); piece(m, "planter", 4)
    m = Model()
    for s in (-1, 1):
        q = Model(); q.add(box([2.0, 3.0, .1], .03), "darkwood"); q.add(img(1.9, 2.85, "s_aboard").move(0, 0, .07), "s_aboard")
        z = Model()
        for k, L in q.parts.items():
            pass
        M_ = rotm(-12, 0, 0)
        for k, L in q.parts.items():
            for T, N, uv, C in L:
                z.parts.setdefault(k, []).append((T @ M_.T + [0, 1.5, .33], N @ M_.T, uv, C))
        m.merge(z, (4.9, 0, 5.4), 90 - 90 * s + 20)
    piece(m, "aboard", .6)


def build():
    import glob, os
    for f in glob.glob("assets/city/cafe_bits/*.glb"):
        os.remove(f)
    LOOSE.clear()
    st = Model()
    front(st); shopfront(st); sides(st); back(st); roof(st); inside(st); outside()
    # ends of the shopfront that stand
    for s in (-1, 1):
        block(st, "p_green", s * 13.45 - .5, s * 13.45 + .5, 0, 9.26, -.06, .25, .05); block(st, "gold", s * 13.45 - .3, s * 13.45 + .3, 1.6, 8.6, .2, .3, .03); block(st, "curb", s * 13.45 - .65, s * 13.45 + .65, 0, 1.1, -.1, .4, .05)
    block(st, "curb", -14.1, 14.1, 9.25, 9.4, -.1, .2, .02) if False else None
    st.save("assets/city/cafe.glb")
    json.dump(LOOSE, open("sets/city/cafe.json", "w"))
    from collections import Counter
    print(len(LOOSE), "pieces", dict(Counter(p["k"] for p in LOOSE)), st.tris(), "triangles in the standing part")
    return st


if __name__ == "__main__":
    build()
