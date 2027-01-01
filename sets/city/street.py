"""The street in front of the cafe. Road along x (kerbs at z -11 and 11, top y 0), pavements 0.4 high; the cafe stands on the far side at CAFE facing +z, free on every side.
`python -m sets.city.street` writes assets/city/street_*.glb. Import PROPS(...) for a script's prop list."""
import json
import random

from sets.city.parts import *

CAFE = (-17.0, .4, -19.0)
RZ, PV = 11.0, .4
LX = 190.0


def ground():
    m = Model()
    g = lambda x0, x1, z0, z1, y, mt, L=24: m.add(grid(lambda u, v: (x0 + (x1 - x0) * v, y, z0 + (z1 - z0) * u), max(1, int(abs(z1 - z0) / L)), max(1, int(abs(x1 - x0) / L))), mt)
    g(-LX, LX, -RZ, RZ, 0, "asphalt")
    for s in (-1, 1):
        a, b = (RZ + .7, 60) if s > 0 else (-60, -RZ - .7)
        g(-LX, LX, a, b, PV, "paving")
        for k in range(int(2 * LX / 9.5)):                                   # kerb stones
            x = -LX + 9.5 * k
            block(m, "curb", x + .02, x + 9.46, -.3, PV + .03, *((RZ, RZ + .72) if s > 0 else (-RZ - .72, -RZ)), .07)
    flat = lambda x0, x1, z0, z1, mt, y=.025: m.add(grid(lambda u, v: (x0 + (x1 - x0) * v, y, z0 + (z1 - z0) * u), 1, 1), mt)
    for k in range(int(2 * LX / 9)):                                          # dashes, edge lines
        x = -LX + 9 * k
        if not (18 < x + 2.5 < 34):
            flat(x, x + 5, -.22, .22, "line")
    for s in (-1, 1):
        for x0, x1 in ((-LX, 19), (33, LX)):
            flat(x0, x1, s * 10.1 - .13, s * 10.1 + .13, "line_y")
    for k in range(9):                                                         # zebra crossing at x 26
        flat(22.5, 29.5, -10.2 + 2.35 * k, -10.2 + 2.35 * k + 1.3, "line")
    for s, x in ((1, 20.4), (-1, 31.6)):
        flat(x - .3, x + .3, *((.5, 10) if s > 0 else (-10, -.5)), "line")
    for x, z in ((-9, 3.0), (14, -5.5), (-46, 4.5), (52, 3.5)):                 # manholes, gullies, a patch
        m.add(cyl(1.15, h=.035, seg=28), "iron", pos=(x, 0, z)); m.add(torus(.95, .035, 26, 5).scale(1, .6, 1).move(x, .035, z), "steel_dark"); m.add(torus(.5, .035, 20, 5).scale(1, .6, 1).move(x, .035, z), "steel_dark")
    for x in (-30, 9.5, 44):
        for s in (-1, 1):
            for k in range(6):
                block(m, "iron", x + .3 * k, x + .3 * k + .16, -.1, .04, *sorted((s * 10.85, s * 9.7)), .01)
    return m


def building(w, h, d, wallm, shop="p_teal", sign=None, aw=("cloth_teal", "cloth_white"), trim="curb", seed=0, floors=None, roof="flat", door=0, n=None):
    """a shop with flats above; front at z 0 looking +z, closed on every side"""
    R = random.Random(seed); m = Model(); G = 9.6
    block(m, wallm, -w / 2, w / 2, G, h - .2, -d, 0, 0)
    block(m, wallm, -w / 2 + .02, w / 2 - .02, 0, G + .01, -d, -1.2, 0)
    # shopfront: pillars, stall riser, big window, door, lit room behind
    dx = door * (w / 2 - 3.6)
    for x in (-w / 2 + .5, w / 2 - .5):
        block(m, shop, x - .5, x + .5, 0, G, -1.25, .12, .05); block(m, trim, x - .62, x + .62, 0, .9, -1.2, .26, .05)
    block(m, shop, -w / 2 + .9, w / 2 - .9, 7.3, G, -1.22, .0, .03)
    def bay(x0, x1):
        if x1 - x0 < 1.5: return
        block(m, shop, x0, x1, 0, 1.9, -.95, -.12, .04); block(m, "p_cream", x0 - .05, x1 + .05, 1.88, 2.1, -.97, .1, .04)
        m.add(box([x1 - x0, 5.3, .06]).move((x0 + x1) / 2, 4.65, -.6), "win_sky")
        k = max(1, round((x1 - x0) / 3.2))
        for i in range(k + 1):
            x = x0 + .12 + (x1 - x0 - .24) * i / k; block(m, "p_cream", x - .12, x + .12, 2.05, 7.35, -.72, -.25, .03)
        for i in range(k):
            a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k; c = (a + b) / 2; q = (b - a)
            m.add(extrude([(c - q * .3, 2.3), (c - q * .08, 2.3), (c + q * .22, 7.0), (c, 7.0)], .02, 0).move(0, 0, -.555), "win_sky2")
            for j in range(3):                                                 # something in the window
                m.add(R.choice((sphere(.33, None, None, 10, 7), box([.5, .66, .4], .06), cyl(.28, h=.6, seg=12).move(0, -.3, 0))).move(c - q * .28 + q * .28 * j, 2.48, -.42), R.choice(("f_apple", "f_lemon", "p_teal", "f_flower", "p_cream", "f_orange")))
    bay(-w / 2 + 1.0, dx - 2.1); bay(dx + 2.1, w / 2 - 1.0)
    for s in (-1, 1):
        block(m, "p_cream", dx + s * 2.0 - .2, dx + s * 2.0 + .2, 0, 7.34, -1.2, -.2, .04)
    m.add(extrude([(-1.8, .1), (1.8, .1), (1.8, 6.4), (-1.8, 6.4)], .22, .03, holes=[[(-1.25, 2.2), (1.25, 2.2), (1.25, 5.9), (-1.25, 5.9)]]).move(dx, 0, -.75), R.choice(("p_red", "p_yellow", "p_cream", "p_blue")))
    m.add(box([2.6, 3.8, .05]).move(dx, 4.05, -.78), "win_dark"); m.add(box([3.6, .8, .05]).move(dx, 6.9, -.75), "win_warm"); block(m, "p_cream", dx - 1.85, dx + 1.85, 6.38, 6.56, -.9, -.5, .02); m.add(sphere(.14, None, None, 8, 6).move(dx + 1.45, 3.3, -.58), "gold")
    block(m, "curb", dx - 2.1, dx + 2.1, 0, .12, -1.2, .45, .03)
    if sign:
        sw = min(w - 2.2, 13.0); sh = sw / 6.25
        block(m, "darkwood", -sw / 2 - .2, sw / 2 + .2, 8.55 - sh / 2 - .15, 8.55 + sh / 2 + .15, -.02, .28, .04); m.add(img(sw, sh, "s_" + sign).move(0, 8.55, .3), "s_" + sign)
    if aw:
        m.merge(awning(w - 2.0, *aw, d=2.5, h=1.3, n=max(5, int((w - 2) / 1.25))), (0, 7.45, .05))
    block(m, trim, -w / 2 - .12, w / 2 + .12, G - .05, G + .4, -.2, .32, .05)
    # floors above
    nf = floors or max(1, int((h - G - 1) // 7.2)); fh = (h - G - 1.2) / nf; n = n or max(2, int(w // 5.2))
    for f in range(nf):
        y = G + .6 + fh * (f + .5)
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n
            m.merge(window(3.0, 4.5, glass=R.choice(("win_sky", "win_sky", "win_dark", "win_warm")), bars=R.choice(((1, 1), (1, 1), (1, 0))) if seed % 2 else (1, 1), sill=trim, lintel=trim, box_="oak" if R.random() < .22 else None, seed=R.randrange(99)), (x, y, .3))
        if f:
            block(m, trim, -w / 2 - .06, w / 2 + .06, G + .6 + fh * f - .2, G + .6 + fh * f + .1, -.2, .2, .05)
    # plain windows on the sides and the back
    for s in (-1, 1):
        for f in range(nf):
            for z in (-d * .3, -d * .7):
                m.merge(window(2.6, 4.2, glass=R.choice(("win_sky", "win_dark")), sill=trim, lintel=trim), (s * (w / 2 + .3), G + .6 + fh * (f + .5), z), 90 * s)
    for i in range(n):
        m.merge(window(2.6, 4.2, sill=trim), (-w / 2 + w * (i + .5) / n, G + .6 + fh * .5, -d - .3), 180)
    # cornice and roof
    if roof == "gable":
        P = [(-w / 2 - .7, h - .3), (w / 2 + .7, h - .3), (0, h + w * .36)]
        m.add(extrude([(-w / 2, h - .02), (w / 2, h - .02), (0, h + w * .36 - .75)], d, 0).move(0, 0, -d / 2), wallm)
        a = math.degrees(math.atan2(w * .36 + .3, w / 2 + .7)); L = math.hypot(w * .36 + .3, w / 2 + .7)
        for s in (-1, 1):
            m.add(box([L + .1, .45, d + 1.4], .06).rot(0, 0, -s * a).move(s * (w / 4 + .35), h + w * .18 - .1, -d / 2), "stucco_terracotta")
        m.add(cyl(1.0, h=.3, seg=20).rot(90, 0, 0).move(0, h + w * .12, .1), trim); m.add(cyl(.75, h=.1, seg=20).rot(90, 0, 0).move(0, h + w * .12, .36), "win_sky")
    else:
        block(m, trim, -w / 2 - .4, w / 2 + .4, h - .7, h, -d - .2, .5, .1); block(m, wallm, -w / 2 + .05, w / 2 - .05, h - .05, h + 1.3, -.9, .0, 0); block(m, trim, -w / 2 - .15, w / 2 + .15, h + 1.28, h + 1.65, -1.05, .2, .06)
        for i in range(int(w / 1.5)):
            block(m, trim, -w / 2 + 1.5 * i + .5, -w / 2 + 1.5 * i + .95, h - 1.3, h - .65, -.05, .4, .04)
        m.add(box([2.6, 2.6, 2.2], .1).move(w * .2, h + 1.3, -d * .6), "p_grey"); m.add(cyl(.35, h=2.4, seg=10, y0=h).move(-w * .28, 0, -d * .4), "steel")
        m.add(lathe([(0, 0), (1.5, 0), (1.5, 2.6), (0, 3.6)], 18).move(-w * .05, h + 1.6, -d * .7), "planks") if seed % 3 == 1 else None
    return m


def stall():
    """the fruit stall on the near pavement: open to -x and +z... customers stand on -x; counter along z, 6 long, origin = its middle on the ground, 4 wide in x"""
    m = Model(); R = random.Random(3)
    for x in (-1.9, 1.9):
        for z in (-3.1, 3.1):
            block(m, "oak", x - .13, x + .13, 0, 7.6 if x > 0 else 6.9, z - .13, z + .13, .03)
    for z in (-3.1, 3.1):
        m.add(tube([(-1.9, 6.85, z), (1.9, 7.55, z)], .1, 7), "oak")
    for x, y in ((-1.9, 6.8), (1.9, 7.5)):
        block(m, "oak", x - .1, x + .1, y - .1, y + .1, -3.3, 3.3, .02)
    n = 8
    for i in range(n):                                                         # striped cloth roof with scalloped hems
        z0, z1 = -3.7 + 7.4 * i / n, -3.7 + 7.4 * (i + 1) / n; mt = ("cloth_green", "cloth_white")[i % 2]
        m.add(sheet(lambda u, v: (2.5 - 5.3 * u, 7.85 - 1.0 * u - .22 * math.sin(PI * u), z0 + (z1 - z0) * v), 8, 2, .06), mt)
        e = [(z0, 0), (z1, 0)] + [((z0 + z1) / 2 + (z1 - z0) / 2 * math.cos(t), -.35 - .35 * math.sin(t)) for t in np.linspace(0, PI, 8)]
        m.add(extrude(e, .06, 0).rot(0, -90, 0).move(-2.83, 6.9, 0), mt)
    block(m, "planks", -1.75, 1.75, 0, 2.05, -3.0, 3.0, .03); block(m, "oak", -1.95, 1.95, 2.03, 2.22, -3.2, 3.2, .04)
    # sloping trays of fruit toward the customer
    kinds = (("f_apple", .2), ("f_orange", .21), ("f_lemon", .18), ("f_green", .2), ("f_tomato", .19))
    for i, (c, r) in enumerate(kinds):
        z = -2.56 + 1.28 * i
        t = Model(); W, L = 1.18, 2.5
        t.add(box([L, .08, W], .01), "planks")
        for s in (-1, 1):
            t.add(box([L, .42, .07], .01).move(0, .2, s * (W / 2 - .03)), "planks"); t.add(box([.07, .42, W - .1], .01).move(s * (L / 2 - .03), .2, 0), "planks")
        for a in range(6):
            for b in range(3):
                t.add(sphere(r, None, None, 10, 7).move(-1.0 + .4 * a, .24 + R.uniform(0, .05), -.36 + .36 * b), c)
        for a in range(5):
            for b in range(2):
                t.add(sphere(r, None, None, 10, 7).move(-.8 + .4 * a, .5 + R.uniform(0, .05), -.18 + .36 * b), c)
        q = Model(); M_ = rotm(0, 0, 14)
        for k, LL in t.parts.items():
            for T, N, uv, C in LL:
                q.parts.setdefault(k, []).append((T @ M_.T + [-.3, 2.62, z], N @ M_.T, uv, C))
        m.merge(q)
        m.add(box([.05, .5, .62], .01).rot(0, 0, 8).move(-1.72, 2.72, z), "p_white"); m.add(img(.5, .45, "s_price").rot(0, -90, 0).rot(0, 0, 8).move(-1.76, 2.72, z), "s_price")
    for z, c in ((-2.3, "p_teal"), (0, "p_yellow"), (2.3, "p_red")):           # crates under the front, melons at the end
        pass
    for k in range(5):
        m.add(sphere(.5, .46, .5, 16, 10).move(-.9 + .95 * (k % 3), .45 + .72 * (k // 3), 3.75 - .1 * (k // 3)), "f_melon")
    m.add(box([1.2, .9, 1.0], .04).move(1.0, 2.7, -2.55), "p_dark") if False else None
    sg = Model(); sg.add(box([.16, 1.15, 5.0], .03), "darkwood"); sg.add(img(4.8, .768, "s_market").rot(0, -90, 0).move(-.1, 0, 0), "s_market"); sg.add(img(4.8, .768, "s_market").rot(0, 90, 0).move(.1, 0, 0), "s_market"); m.merge(sg, (-2.95, 7.55, 0))
    for z in (-2.2, 2.2):
        m.add(box([.08, .9, .08]).move(-2.85, 7.2, z), "iron")
    m.add(tube([(0, 7.2, 0), (0, 6.3, 0)], .02, 5), "iron"); m.add(lathe([(.08, .4), (.45, 0)], 14).move(0, 5.95, 0), "p_yellow"); m.add(sphere(.18, None, None, 9, 6).move(0, 5.98, 0), "bulb")
    # bananas hanging at the front corner
    for k in range(6):
        m.add(tube([(-2.05, 6.0, -2.7 + .12 * k), (-2.25 - .03 * k, 5.6, -2.72 + .14 * k), (-2.15, 5.2, -2.7 + .13 * k)], .1, 7, taper=[.5, 1, .5]), "f_banana")
    return m


def bag():
    """a paper bag with groceries, for mom's hand: top of the handles at the origin"""
    m = Model()
    m.add(loft([[(x * a, y, z * b) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, a, b in ((-1.75, .46, .28), (-.5, .5, .32), (-.5, .46, .28), (-.7, .46, .28))]), "p_brown")
    m.add(sphere(.2, None, None, 10, 7).move(-.2, -.48, .03), "f_apple"); m.add(sphere(.2, None, None, 10, 7).move(.2, -.5, -.03), "f_orange"); m.add(tube([(.05, -.6, -.1), (.12, -.15, -.12), (.25, .05, -.1)], .09, 7), "f_green")
    for s in (-1, 1):
        m.add(tube([(-.25, -.55, s * .3), (-.16, -.08, s * .12), (0, .0, s * .03), (.16, -.08, s * .12), (.25, -.55, s * .3)], .035, 6), "oak")
    return m


SIDES = {
    # name: list of (x centre, kwargs) ; far row front at z -19, near row front at z 21 turned round
    "far": [(4.5 + 8, dict(w=16, h=26, d=20, wallm="stucco_yellow", shop="p_teal", sign="books", aw=("cloth_teal", "cloth_white"), seed=1, door=-1)),
            (29.5, dict(w=17, h=32, d=20, wallm="brick_cream", shop="p_red", sign="pizza", aw=("cloth_red", "cloth_white"), seed=2, door=1)),
            (46.5, dict(w=16, h=23, d=20, wallm="stucco_blue", shop="p_blue", sign="laundry", aw=("cloth_blue", "cloth_white"), seed=3, roof="gable")),
            (64, dict(w=18, h=30, d=20, wallm="brick_red", shop="p_dark", sign=None, aw=("cloth_yellow", "cloth_white"), seed=4, door=-1)),
            (-46, dict(w=16, h=30, d=20, wallm="stucco_pink", shop="p_blue", sign="flowers", aw=("cloth_green", "cloth_white"), seed=5, door=1)),
            (-64, dict(w=19, h=24, d=20, wallm="stucco_mint", shop="p_brown", sign="arcade", aw=("cloth_yellow", "cloth_red"), seed=6, door=-1)),
            (-83, dict(w=18, h=34, d=20, wallm="brick_cream", shop="p_green", sign=None, aw=("cloth_red", "cloth_white"), seed=7)),
            (-102, dict(w=19, h=26, d=20, wallm="stucco_terracotta", shop="p_teal", sign=None, aw=("cloth_blue", "cloth_white"), seed=8, roof="gable")),
            (84, dict(w=20, h=27, d=20, wallm="stucco_lilac", shop="p_green", sign=None, aw=("cloth_green", "cloth_white"), seed=9))],
    "near": [(1, dict(w=18, h=27, d=18, wallm="stucco_cream", shop="p_green", sign="flowers", aw=("cloth_green", "cloth_white"), seed=11, door=1)),
             (20, dict(w=19, h=33, d=18, wallm="brick_red", shop="p_blue", sign="laundry", aw=("cloth_blue", "cloth_white"), seed=12, door=-1)),
             (38, dict(w=16, h=25, d=18, wallm="stucco_mint", shop="p_red", sign="arcade", aw=("cloth_red", "cloth_white"), seed=13, roof="gable")),
             (-18, dict(w=19, h=30, d=18, wallm="stucco_terracotta", shop="p_teal", sign="books", aw=("cloth_teal", "cloth_white"), seed=14, door=-1)),
             (-36.5, dict(w=17, h=24, d=18, wallm="brick_cream", shop="p_brown", sign="pizza", aw=("cloth_yellow", "cloth_white"), seed=15, roof="gable", door=1)),
             (-54.5, dict(w=18, h=33, d=18, wallm="stucco_blue", shop="p_red", sign=None, aw=("cloth_red", "cloth_white"), seed=16)),
             (-73, dict(w=18, h=26, d=18, wallm="stucco_yellow", shop="p_green", sign=None, aw=("cloth_green", "cloth_white"), seed=17)),
             (-92, dict(w=19, h=31, d=18, wallm="brick_red", shop="p_dark", sign=None, aw=("cloth_blue", "cloth_white"), seed=18)),
             (57, dict(w=20, h=31, d=18, wallm="stucco_pink", shop="p_teal", sign=None, aw=("cloth_teal", "cloth_white"), seed=19)),
             (78, dict(w=20, h=25, d=18, wallm="stucco_white", shop="p_blue", sign=None, aw=("cloth_yellow", "cloth_white"), seed=20, roof="gable"))],
}
TREES = [("far", x, s) for x, s in ((6, 1), (24, 2), (54, 3), (-41, 4), (-58, 5), (-76, 6), (-96, 7), (74, 8))] + [("near", x, s) for x, s in ((-13, 11), (-31, 12), (-49, 13), (-67, 14), (-88, 15), (33, 16), (50, 17), (70, 18))]
LAMPS = [("far", x) for x in (16, 44, -37, -68)] + [("near", x) for x in (16, -22, -58, 62)]


def furniture():
    F, N = Model(), Model()
    for side, x, s in TREES:
        (F if side == "far" else N).merge(tree(s, h=7.5 + (s % 3) * .7, r=3.1 + (s % 2) * .4), (x, PV, -13.8 if side == "far" else 14.0), s * 47)
    for side, x in LAMPS:
        (F if side == "far" else N).merge(lamp_post(), (x, PV, -12.6 if side == "far" else 12.6), 0 if side == "far" else 180)
    F.merge(traffic_light(), (31.5, PV, -12.5), 90); N.merge(traffic_light(), (20.5, PV, 12.5), -90)
    N.merge(hydrant(), (-5.6, PV, 12.9), 200); F.merge(hydrant(), (38, PV, -12.9), 0)
    N.merge(bench(), (-7.2, PV, 18.6), 180); F.merge(bench(), (11.0, PV, -13.6), 0); N.merge(bin_(), (-10.8, PV, 18.4)); F.merge(bin_(), (14.3, PV, -13.4)); F.merge(postbox(), (20, PV, -13.3), 0); N.merge(postbox(), (12.6, PV, 13.0), 180)
    for i, x in enumerate((26, 29, -36.5)):
        N.merge(planter(2.4, i), (x, PV, 19.3))
    for i, x in enumerate((34, 50.5, -50, -60)):
        F.merge(planter(2.2, i + 7), (x, PV, -17.2))
    for x, c, r, side in ((50, "p_yellow", 92, F), (66, "p_white", 90, F), (-62, "p_teal", 88, F), (-80, "p_red", 91, F), (47, "p_blue", -90, N), (64, "p_orange", -91, N)):      # parked cars, clear of the lorry's lane
        side.merge(car(c), (x, 0, -8.0 if side is F else 8.0), r)
    # alley beside the cafe: a low wall with a gate, crates, a path; the yard behind
    for x0, x1 in ((-37.9, -31.6), (-2.6, 4.4)):
        block(F, "brick_cream", x0, x1, PV, 5.2, -24.6, -23.9, 0); block(F, "curb", x0 - .1, x1 + .1, 5.18, 5.5, -24.8, -23.7, .05)
    for x0, x1, z in ((-38, 4.5, -56),):
        block(F, "brick_cream", x0, x1, PV, 7.5, z, z + .8, 0); block(F, "curb", x0, x1, 7.48, 7.8, z - .2, z + 1, .05)
    for s, x in ((21, -33), (22, -14), (23, 0)):
        F.merge(tree(s, h=10, r=4.6, grate=False), (x, PV, -51.5))
    return F, N


def backdrop():
    """the ends of the street: tall blocks and trees, far away"""
    m = Model(); R = random.Random(8)
    for s in (-1, 1):
        for k, (z, w, h) in enumerate(((-44, 24, 46), (-19, 22, 60), (5, 24, 42), (29, 22, 54), (52, 24, 40))):
            x = s * (LX - 6 + 8 * (k % 2)); mt = R.choice(("stucco_lilac", "stucco_grey", "stucco_cream", "stucco_blue"))
            block(m, mt, x - 8, x + 8, 0, h, z - w / 2, z + w / 2, 0)
            for i in range(5):
                for j in range(int(h // 7)):
                    m.add(box([.3, 4, 2.6]).move(x - s * 8.0, 5 + 7 * j, z - w / 2 + w * (i + .5) / 5), R.choice(("win_sky", "win_dark", "win_sky2")))
        for z in (-16, -7, 16, 24):
            m.merge(tree(int(z) + 50, h=9, r=5, grate=False), (s * (LX - 22), 0, z))
    for side, z in ((-1, -44), (1, 42)):                                        # taller blocks behind the rows
        for k in range(9):
            x = -150 + 37 * k + R.uniform(-5, 5); w, h = R.uniform(20, 28), R.uniform(36, 58)
            if side < 0 and -50 < x < 15:
                z_, h = -86, h + 8
            else:
                z_ = z + side * 14
            mt = R.choice(("stucco_lilac", "stucco_grey", "stucco_cream", "stucco_blue", "stucco_white"))
            block(m, mt, x - w / 2, x + w / 2, 0, h, z_ - 9, z_ + 9, 0); block(m, "curb", x - w / 2 - .4, x + w / 2 + .4, h, h + 1, z_ - 9.4, z_ + 9.4, 0)
            for i in range(5):
                for j in range(int(h // 7)):
                    m.add(box([2.6, 4, .3]).move(x - w / 2 + w * (i + .5) / 5, 5 + 7 * j, z_ - side * 9), R.choice(("win_sky", "win_dark", "win_sky2")))
    for x0, x1 in ((110, LX), (-LX, -112)):                                     # rows beyond the detailed houses
        for side, z in ((-1, -19), (1, 21)):
            x = x0
            while x < x1 - 8:
                w, h = R.uniform(15, 20), R.uniform(22, 34); c = R.choice(("stucco_pink", "stucco_yellow", "brick_cream", "stucco_mint", "stucco_blue", "stucco_cream"))
                block(m, c, x, x + w, 0, h, *sorted((z, z + side * 18)), 0); block(m, "curb", x - .2, x + w + .2, h, h + .8, *sorted((z - side * .5, z + side * 18)), 0)
                block(m, R.choice(("cloth_red", "cloth_green", "cloth_blue")), x + 1, x + w - 1, 6.6, 7.6, *sorted((z, z - side * 2.4)), 0)
                for i in range(4):
                    m.add(box([2.6, 4.6, .2]).move(x + w * (i + .5) / 4, 3.6, z), "win_dark")
                    for j in range(int((h - 10) // 7)):
                        m.add(box([2.6, 4, .2]).move(x + w * (i + .5) / 4, 13.5 + 7 * j, z), R.choice(("win_sky", "win_dark", "win_warm")))
                x += w + .2
    return m


def build():
    out = {}
    def sv(m, n):
        m.save(f"assets/city/{n}.glb"); out[n] = m; print(n, m.tris())
    sv(ground(), "street_ground")
    for side, L in SIDES.items():
        A, B = Model(), Model()
        for x, k in L:
            m = building(**k)
            (A if abs(x + 6) < 42 else B).merge(m, (x, PV, -19 if side == "far" else 21), 0 if side == "far" else 180)
        sv(A, f"street_{side}"); sv(B, f"street_{side}_ends")
    F, N = furniture(); sv(F, "street_far_things"); sv(N, "street_near_things")
    sv(stall(), "stall"); sv(backdrop(), "street_backdrop"); sv(bag(), "bag"); sv(ball(), "ball")
    return out


FILES = ["street_ground", "street_far", "street_far_ends", "street_near", "street_near_ends", "street_far_things", "street_near_things", "street_backdrop"]
STALL = (6.6, PV, 15.6)


def PROPS():
    P = [{"model": jmesh(f), "size": [1, 1, 1], "pos": [0, 0, 0], "noContact": True} for f in FILES]
    return P + [{"model": jmesh("stall"), "size": [1, 1, 1], "pos": list(STALL), "id": "stall"}]


def CAFE_PROPS():
    L = json.load(open("sets/city/cafe.json"))
    return [{"model": jmesh("cafe"), "size": [1, 1, 1], "pos": list(CAFE), "noContact": True}], [dict(p, c=[a + b for a, b in zip(p["c"], CAFE)]) for p in L]


if __name__ == "__main__":
    import sys
    o = build()
    if "--zf" in sys.argv:
        for n, m in o.items():
            zfight(m, name=n, limit=6, area=.02)
