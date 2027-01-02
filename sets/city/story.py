"""Sets and things for Super Noob vs Super Guest, scenes 2-7: the noob's flat, the alley, the park, the billboard, and what people hold. python -m sets.city.story [name ...] -> assets/city/st_*.glb"""
import sys

from sets.city.parts import *   # noqa
from sets.city.street import building

OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def sign(m, w, h, mt, x, y, z, ry=0): m.add(img(w, h, "s_" + mt).rot(0, ry, 0).move(x, y, z), "s_" + mt)


def mirrored(m, X):
    """a model seen in a mirror standing at x = X"""
    o = Model()
    for k, L in m.parts.items():
        for T, N, uv, C in L: o.parts.setdefault(k, []).append(((T * [-1, 1, 1] + [2 * X, 0, 0])[:, ::-1], (N * [-1, 1, 1])[:, ::-1], uv[:, ::-1], C[:, ::-1]))
    return o


# ------------------------------------------------------------------ the flat: x -8..8, z -7..7, mirror in the wall at x = 8 (an opening with the whole room mirrored behind it)
MIR = dict(x=8.0, z0=-.6, z1=3.0, y0=.7, y1=8.2)
def room():
    m = Model(); H = 10.2
    block(m, "planks", -8, 8, -.3, 0, -7, 7, 0)
    block(m, "stucco_teal", -8, 8, 0, H, -7.4, -7, 0); block(m, "stucco_teal", -8, 8, 0, H, 7, 7.4, 0); block(m, "stucco_teal", -8.4, -8, 0, H, -7, 7, 0)
    block(m, "stucco_white", -8, 8, H, H + .3, -7, 7, 0)
    for z in (-6.9, 6.9): block(m, "p_cream", -8, 8, 0, .7, z - .08, z + .08, .03)
    block(m, "p_cream", -8, -7.85, 0, .7, -7, 7, .03)
    q = MIR; x = q["x"]
    for a in ((-7, q["z0"], 0, H), (q["z1"], 7, 0, H), (q["z0"], q["z1"], 0, q["y0"]), (q["z0"], q["z1"], q["y1"], H)):
        w, h = a[1] - a[0], a[3] - a[2]; f = Mesh([(x, a[2], a[0]), (x, a[2], a[1]), (x, a[3], a[1]), (x, a[3], a[0])], [(0, 1, 2), (0, 2, 3)]); f.uv = np.array([[(0, 0), (w, 0), (w, h)], [(0, 0), (w, h), (0, h)]], float); m.add(f, "stucco_teal")
    # window in the back wall, curtains, pictures, shelf
    m.merge(window(4.2, 4.4, glass="win_sky", sill="p_cream", lintel=None, t=.3), (-4.3, 5.9, -6.75))
    for s in (-1, 1): m.add(sheet(lambda u, v: (-4.3 + s * (1.5 + 1.3 * u), 8.6 - 5.6 * v, -6.35 + .16 * math.sin(u * 16)), 24, 2, .05), "cloth_yellow")
    m.add(cyl(.08, h=6.4, seg=10).rot(0, 0, 90).move(-1.1, 8.65, -6.4), "iron")
    block(m, "oak", 4.9, 7.6, 3.6, 3.85, -6.95, -5.9, .04)
    for i, c in enumerate(("p_red", "p_blue", "p_yellow", "p_green", "p_orange")): block(m, c, 5.1 + .34 * i, 5.38 + .34 * i, 3.85, 5.0 + .12 * (i % 3), -6.8, -6.1, .02)
    m.merge(mug(.3), (7.2, 3.85, -6.4), 40)
    # mess: laundry, boxes, socks, a tower of pizza boxes
    R = random.Random(5)
    for k in range(7): m.add(sphere(R.uniform(.5, .85), R.uniform(.25, .4), R.uniform(.5, .8), 12, 7).move(-6.4 + R.uniform(-1, 1), .25 + .16 * k, 4.6 + R.uniform(-1, 1)), R.choice(("cloth_blue", "cloth_white", "cloth_green", "cloth_yellow")))
    for k in range(5): m.add(box([2.1, .24, 2.1], .03).rot(0, R.uniform(-14, 14), 0).move(6.3, .13 + .25 * k, 5.4), ("box_white", "p_cream")[k % 2])
    for x0, z0, a, c in ((-3.2, 3.6, 30, "p_white"), (2.9, -3.6, 80, "p_red"), (-5.6, -3.6, 10, "cloth_blue")): m.add(sphere(.55, .1, .26, 12, 6).rot(0, a, 0).move(x0, .09, z0), c)
    m.add(box([3.4, .05, 2.2], 0).rot(0, 0, 0).move(0, .03, 0), "cloth_green") if False else m.add(cyl(4.3, h=.06, seg=40), "cloth_green", pos=(0, 0, .3))
    # cabinet under the television, lamp on the ceiling, door
    block(m, "oak", -3.1, 3.1, 0, 2.3, 5.3, 6.9, .06)
    for s in (-1, 1): block(m, "darkwood", s * 1.5 - 1.35, s * 1.5 + 1.35, .25, 2.05, 5.22, 5.34, .03); m.add(sphere(.1, None, None, 8, 6).move(s * .35, 1.2, 5.15), "gold")
    m.add(cyl(.04, h=1.6, seg=6, y0=H - 1.6), "iron"); m.add(lathe([(.2, .7), (1.1, 0), (1.05, 0), (.16, .66)], 24).move(0, H - 2.2, 0), "p_yellow"); m.add(sphere(.32, None, None, 12, 8).move(0, H - 2.1, 0), "bulb")
    block(m, "p_brown", -8, -7.8, 0, 7.4, -1.9, 1.9, .03); m.add(sphere(.16, None, None, 8, 6).move(-7.7, 3.5, 1.4), "gold")
    return m


@piece
def flat():
    a = room(); m = Model(); m.merge(a); m.merge(mirrored(a, MIR["x"])); q = MIR
    for z in (q["z0"], q["z1"]): block(m, "gold", 7.8, 8.2, q["y0"] - .25, q["y1"] + .25, z - .2, z + .2, .05)
    for y in (q["y0"], q["y1"]): block(m, "gold", 7.82, 8.18, y - .2, y + .2, q["z0"], q["z1"], .05)
    return m


@piece
def tv():
    """screen centre at the origin, facing -z"""
    m = Model(); block(m, "p_black", -3.0, 3.0, -1.75, 1.75, .02, .35, .06); block(m, "p_dark", -.5, .5, -2.3, -1.7, .05, .4, .03); block(m, "p_dark", -1.3, 1.3, -2.42, -2.28, -.4, .7, .03); return m


TB = (2.9, 1.7, 2.75)                                                # half width, half depth, height of the table
@piece
def table2():
    m = Model(); a, b, h = TB; block(m, "oak", -a, a, h - .22, h, -b, b, .05)
    for x in (-a + .3, a - .3):
        for z in (-b + .3, b - .3): block(m, "oak", x - .14, x + .14, 0, h - .2, z - .14, z + .14, .03)
    return m


@piece
def cloth():
    """the red tablecloth on that table: the middle of its top at the origin"""
    m = Model(); a, b = TB[0] + .1, TB[1] + .1
    def f(u, v):
        x, z = (u * 2 - 1) * (a + .9), (v * 2 - 1) * (b + .9); dx, dz = max(0, abs(x) - a), max(0, abs(z) - b); w = .07 * math.sin(x * 4 + z * 3)
        return (math.copysign(min(abs(x), a + .1 + w * (dx > 0)), x), .03 - max(dx, dz), math.copysign(min(abs(z), b + .1 + w * (dz > 0)), z))
    m.add(sheet(f, 48, 36, .04), "cape_red"); return m


@piece
def cloth_ball():
    """the cloth gathered in a hand"""
    m = Model(); m.add(sheet(lambda u, v: ((u - .5) * (1.1 + 2.6 * v), -.2 - 3.4 * v, .35 * math.sin(u * 15) * (.3 + v) + .3 * v), 40, 10, .04), "cape_red"); return m


@piece
def cereal():
    """a box 2 wide 2.8 high, front +z"""
    m = Model(); m.add(box([2.0, 2.8, .7], .02).move(0, 1.4, 0), "p_orange"); sign(m, 1.96, 2.74, "cereal_front", 0, 1.4, .36); sign(m, 1.96, 2.74, "cereal_back", 0, 1.4, -.36, 180); return m


@piece
def bowl():
    m = Model(); m.add(lathe([(0, 0), (.35, 0), (.62, .3), (.72, .6), (.66, .6), (.56, .32), (0, .12)], 26), "china"); m.add(cyl(.62, h=.04, seg=24, y0=.46), "p_white"); R = random.Random(1)
    for _ in range(26): a, r = R.uniform(0, 6.3), .55 * math.sqrt(R.random()); m.add(torus(.07, .032, 10, 5).move(r * math.cos(a), .53, r * math.sin(a)), "f_orange")
    return m


@piece
def plate():
    m = Model(); m.add(lathe([(0, 0), (.4, 0), (.75, .12), (.74, .16), (.4, .05), (0, .05)], 26), "china"); return m


@piece
def spoon():
    m = Model(); m.add(tube([(0, 0, 0), (0, .05, .6), (0, .12, 1.0)], .05, 7), "chrome"); m.add(sphere(.15, .06, .2, 10, 6).move(0, .1, 1.15), "chrome"); return m


@piece
def sword():
    """toy sword, a placeholder until the real model comes: the hand holds the origin, the blade along +z"""
    m = Model(); m.add(cyl(.13, h=1.0, seg=10).move(0, -.5, 0).rot(90, 0, 0), "cloth_blue"); m.add(sphere(.2, None, None, 10, 7).move(0, 0, -.55), "p_yellow"); m.add(box([1.3, .2, .24], .04).move(0, 0, .56), "darkwood")
    m.add(extrude([(-.27, 0), (.27, 0), (.27, 3.5), (0, 4.1), (-.27, 3.5)], .16, .04).rot(90, 0, 0).move(0, 0, .6), "oak"); return m


@piece
def can():
    m = Model(); m.add(lathe([(0, -.5), (.24, -.5), (.3, -.42), (.3, .42), (.24, .5), (0, .46)], 20), "tin"); m.add(cyl(.305, h=.62, seg=20, y0=-.31, caps=False), "p_red"); return m


@piece
def mic():
    m = Model(); m.add(cyl(.1, h=.9, seg=10, y0=-.45), "p_black"); m.add(sphere(.2, .24, .2, 12, 8).move(0, .6, 0), "steel_dark"); m.add(box([.42, .42, .42], .04).move(0, .25, 0), "p_red"); return m


@piece
def meteor():
    R = random.Random(3); q = sphere(1, None, None, 26, 18); n = q.V.copy()
    for _ in range(26): d = np.array([R.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d); q.V = q.V - n * (np.clip(n @ d - .78, 0, 1) * R.uniform(-.6, 1.3))[:, None]
    m = Model(); m.add(Mesh(q.V, q.F, None, 20), "rubble" if 0 else "steel_dark")
    for _ in range(16): d = np.array([R.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d); m.add(sphere(R.uniform(.1, .24), None, None, 8, 6).move(*(d * .9)), "lava")
    return m


@piece
def blox():
    """the blox: a blue neon cube, 0.9 wide, with bright edges"""
    m = Model(); m.add(box([.84, .84, .84], .02), "blox_in"); h = .42
    for a in (-h, h):
        for b in (-h, h):
            m.add(box([.94, .1, .1], .02).move(0, a, b), "blox_edge"); m.add(box([.1, .94, .1], .02).move(a, 0, b), "blox_edge"); m.add(box([.1, .1, .94], .02).move(a, b, 0), "blox_edge")
    return m


@piece
def blox_off():
    m = blox(); m.parts = {{"blox_in": "blox_offi", "blox_edge": "blox_offe"}[k]: v for k, v in m.parts.items()}; return m


def holes(side):
    """that side of the street after the clap: no glass left in any window"""
    import sets.city.street as st
    A = Model()
    for x, k in st.SIDES[side]: A.merge(st.building(**k), (x, st.PV, -19 if side == "far" else 21), 0 if side == "far" else 180)
    for k in [k for k in A.parts if k.startswith("win_") and k != "win_hole" or k == "glass"]: A.parts.setdefault("win_hole", []).extend(A.parts.pop(k))
    return A


@piece
def far_holes(): return holes("far")


@piece
def near_holes(): return holes("near")


@piece
def beam():
    """one long, one thick, from the origin along +z"""
    m = Model(); m.add(cyl(.55, h=.97, seg=20, caps=True).rot(90, 0, 0).move(0, 0, .015), "beam_core"); m.add(cyl(1, h=1, seg=24, caps=True).rot(90, 0, 0), "beam_out"); return m


# ------------------------------------------------------------------ the billboard and the bus stop
BW, BH = 15.0, 7.5
@piece
def board_big():
    """origin: middle of the board, picture on +z"""
    m = Model(); block(m, "darkwood", -BW / 2, BW / 2, -BH / 2, BH / 2, -.3, 0, .03); sign(m, BW - .5, BH - .5, "billboard", 0, 0, .03)
    for s in (-1, 1): block(m, "steel", s * BW / 2 - .2, s * BW / 2 + .2, -BH / 2 - .2, BH / 2 + .2, -.4, .16, .05); block(m, "steel", -BW / 2, BW / 2, s * BH / 2 - .2, s * BH / 2 + .2, -.38, .14, .05)
    for x in (-5, 0, 5): block(m, "iron", x - .15, x + .15, -BH / 2, BH / 2, -.6, -.3, .03)
    for y in (-2, 2): block(m, "iron", -7, 7, y - .12, y + .12, -.75, -.5, .03)
    return m


@piece
def board_legs():
    m = Model()
    for x in (-5, 0, 5): m.add(tube([(x, -BH / 2 - 2.2, -.5), (x, -BH / 2 + .1, -.5)], .18, 8), "iron"); m.add(tube([(x, -BH / 2 - 2.2, -4), (x, 1.5, -.9)], .14, 8), "iron")
    return m


@piece
def busstop():
    m = Model(); m.add(cyl(.14, h=8, seg=12), "steel"); m.add(cyl(.5, h=.12, seg=16), "iron"); block(m, "p_blue", -.95, .95, 6.1, 8.0, -.08, .08, .04); m.add(cyl(.7, h=.06, seg=24).rot(90, 0, 0).move(0, 7.1, .08), "p_white"); w = letters(m, "BUS", .62, "p_blue", 0, 6.8, .17, .05)
    block(m, "p_white", -.5, .5, 3.6, 5.2, -.05, .17, .02); return m


@piece
def far_things():
    from sets.city.street import furniture
    return furniture(False)[0]                                        # no parked cars where the billboard falls


@piece
def near_things():
    from sets.city.street import furniture
    return furniture(False)[1]


@piece
def binny():
    from sets.city.parts import bin_
    return bin_()


@piece
def bench2(): return bench()


def adstand(n):
    m = Model(); block(m, "p_dark", -1.75, 1.75, .5, 5.9, -.22, .22, .06)
    for s in (-1, 1): block(m, "iron", s * 1.3 - .12, s * 1.3 + .12, 0, .6, -.5, .5, .03)
    sign(m, 3.2, 4.8, n, 0, 3.2, .235); sign(m, 3.2, 4.8, n, 0, 3.2, -.235, 180); return m
for _k in (1, 2, 3): OUT[f"ad{_k}"] = (lambda k: lambda: adstand(f"poster{k}"))(_k)


# ------------------------------------------------------------------ the alley: between two houses, along z; open to the street at z > 14; the wall at its end is made of loose bricks (alley_sim.py)
AW, AZ0, AZ1 = 6.0, -16.0, 14.0
@piece
def alley():
    m = Model(); R = random.Random(2)
    block(m, "asphalt", -AW, AW, -.4, 0, AZ0, AZ1, 0); block(m, "paving", -60, 60, -.4, .05, AZ1, 24, 0); block(m, "curb", -60, 60, -.4, .1, 24, 24.6, .05); block(m, "asphalt", -60, 60, -.5, -.3, 24.6, 46, 0); block(m, "paving", -60, 60, -.5, .05, 46, 56, 0)
    for s, mt in ((-1, "brick_red"), (1, "brick_cream")):
        x0, x1 = sorted((s * AW, s * (AW + 18))); block(m, mt, x0, x1, 0, 30, AZ0 - 6, AZ1, 0); block(m, "curb", x0 - .2, x1 + .2, 0, .9, AZ0 - 6.05, AZ1 + .2, .04)
        for z in (-9.5, -1.5, 7.5):
            for y in (13.5, 22):
                if s < 0 and y < 20 and z == -1.5: continue
                m.merge(window(3.0, 4.4, glass=R.choice(("win_dark", "win_warm", "win_dark")), sill="curb", lintel="curb", seed=R.randrange(9)), (s * (AW - .3), y, z), -90 * s)
        m.add(tube([(s * (AW - .35), 0, AZ1 - 3 if s > 0 else -12), (s * (AW - .35), 30, AZ1 - 3 if s > 0 else -12)], .22, 9), "steel_dark")
    # the door with a lamp, a skip, crates, bags, puddles
    block(m, "p_green", 5.75, 6.1, 0, 7.2, -5.2, -1.6, .05); block(m, "curb", 5.5, 6.1, 7.2, 7.6, -5.6, -1.2, .04); m.add(tube([(5.9, 9.0, -3.4), (5.0, 9.4, -3.4), (4.7, 9.0, -3.4)], .07, 7), "iron"); m.add(lathe([(.08, .45), (.6, 0)], 16).move(4.7, 8.6, -3.4), "p_dark"); m.add(sphere(.24, None, None, 10, 7).move(4.7, 8.6, -3.4), "bulb")
    q = Model(); block(q, "p_green", -2.6, 2.6, .5, 3.6, -1.4, 1.4, .08); block(q, "p_dark", -2.7, 2.7, 3.6, 3.85, -1.5, 1.5, .05)
    for x in (-2, 2): q.add(cyl(.3, h=.3, seg=12).rot(0, 0, 90).move(x, .3, 1), "rubber")
    for x in (-1.7, 0, 1.7): block(q, "p_dark", x - .1, x + .1, .6, 3.5, 1.36, 1.5, .02)
    m.merge(q, (-4.2, 0, 3.6), 90)
    for x, y, z, s_ in ((4.4, 0, 3.0, 2.2), (4.5, 0, 5.4, 1.9), (4.3, 2.2, 3.2, 1.6)):
        block(m, "planks", x - s_ / 2, x + s_ / 2, y, y + s_, z - s_ / 2, z + s_ / 2, .05)
        for a in (-1, 1): block(m, "oak", x - s_ / 2 - .04, x + s_ / 2 + .04, y + s_ / 2 + a * s_ * .42 - .12, y + s_ / 2 + a * s_ * .42 + .12, z - s_ / 2 - .05, z + s_ / 2 + .05, .02)
    for x, z, r in ((-4.9, -6.5, 1.0), (-4.3, -8.2, .85), (-5.0, 7.6, .9)): m.add(sphere(r, r * .8, r, 14, 9).move(x, r * .7, z), "p_black"); m.add(cyl(.12, .25, h=.35, seg=8, y0=r * 1.42).move(x, 0, z), "p_black")
    for x, z, a, b in ((1.5, 6, 1.9, 1.1), (-1.2, -5, 1.4, 1.9)): m.add(cyl(1, h=.03, seg=26).scale(a, 1, b).move(x, 0, z), "win_dark")
    sign(m, 4.6, 6.9, "poster2", -AW + .1, 15.0, -1.5, 90); block(m, "p_dark", -AW - .1, -AW + .07, 11.4, 18.6, -3.95, .95, .03)
    # the far side of the street, and the yard behind the end wall
    for i, (x, w, h, mt, sg) in enumerate(((-9, 18, 27, "stucco_yellow", "crumb"), (10, 19, 31, "stucco_pink", "fone"), (30, 19, 25, "brick_cream", "sharp"), (-29, 20, 30, "stucco_mint", "paws"))): m.merge(building(w, h, 14, mt, "p_teal" if i % 2 else "p_brown", sg, ("cloth_teal", "cloth_white") if i % 2 else ("cloth_yellow", "cloth_white"), seed=40 + i), (x, .05, 56), 180)
    block(m, "grass", -40, 40, -.4, -.02, AZ0 - 40, AZ0, 0); block(m, "planks", -30, 30, 0, 6.5, AZ0 - 26, AZ0 - 25.5, .02)
    for x, z, sd in ((-14, -34, 4), (13, -36, 5), (2, -40, 6)): m.merge(tree(sd, h=9, r=5, grate=False), (x, 0, z))
    return m


@piece
def brick():
    m = Model(); m.add(box([1.5, .75, .7], .03), "brick_red" if 0 else "stucco_terracotta"); return m


@piece
def brick_b():
    m = Model(); m.add(box([1.5, .75, .7], .03), "stucco_pink" if 0 else "brick_red"); return m


@piece
def hood():
    """a deep hood and a shoulder cloth; joint neck: origin = the neck, the head from y 0 to 1.2"""
    m = Model(); P = []
    def ring(y, r, z, op):                                              # open in front by op (radians each side of +z)
        return [(r * math.sin(a), y, z + r * 1.05 * math.cos(a)) for a in np.linspace(op, 2 * PI - op, 25)]
    rows = [ring(-.55, 1.45, -.02, .30), ring(-.1, 1.02, -.02, .42), ring(.35, .96, 0, .62), ring(.9, .98, .02, .66), ring(1.25, .88, 0, .55), ring(1.52, .55, -.06, .3), ring(1.62, .1, -.15, .05)]
    V = [p for r in rows for p in r]; n = 25; F = []
    for i in range(len(rows) - 1):
        for j in range(n - 1): a = i * n + j; F += [(a, a + 1, a + n), (a + 1, a + n + 1, a + n)]
    for s, mt, k in ((1, "hoodie", 1.0), (-1, "hood_in", .95)):
        W = [(x * k, y * (1 if s > 0 else .985), z * k) for x, y, z in V]; q = Mesh(np.array(W, float), F if s > 0 else [f[::-1] for f in F], None, 60); c = fnormals(q.V[q.F]); mid = q.V[q.F].mean(1)
        if ((c * (mid - [0, .5, 0])).sum(1).mean() > 0) != (s > 0): q = Mesh(q.V, q.F[:, ::-1], None, 60)
        m.add(q, mt)
    edge = [r[0] for r in rows] + [r[-1] for r in rows[::-1]]; m.add(tube(edge, .09, 8), "hoodie"); return m


# ------------------------------------------------------------------ the park: path along x (z -3..3)
@piece
def park():
    m = Model(); R = random.Random(9)
    block(m, "grass", -130, 130, -.6, 0, -130, 130, 0); m.add(grid(lambda u, v: (-130 + 260 * v, .03, -3 + 6 * u), 1, 1), "paving"); m.add(cyl(11, h=.035, seg=48).move(-26, 0, 12), "paving")
    for s in (-1, 1): block(m, "curb", -130, 130, -.2, .14, s * 3.2 - .2, s * 3.2 + .2, .04)
    keep = lambda x, z: abs(z) > 7 and math.hypot(x + 26, z - 12) > 15 and math.hypot(x - 3, z + 8) > 12 and math.hypot(x + 46, z + 9) > 8 and not (z > 0 and abs(x) < 24 and z < 22)
    n = 0
    while n < 30:
        x, z = R.uniform(-85, 85), R.uniform(-60, 62)
        if keep(x, z): m.merge(tree(n + 20, h=R.uniform(8, 12), r=R.uniform(3.6, 5.2), grate=False), (x, 0, z), R.uniform(0, 360)); n += 1
    for x, z, a in ((-12, -4.9, 0), (18, 4.9, 180), (32, -4.9, 0), (-36, 20, 130)): m.merge(bench(), (x, 0, z), a)
    for x, z, a in ((-20, -4.6, 0), (12, 5, 180), (40, -4.6, 0), (-52, 5, 180)): m.merge(lamp_post(11), (x, 0, z), a)
    for x, z in ((-9, -4.8), (36, 4.8)): m.merge(bin_(), (x, 0, z))
    for k in range(70):
        x, z = R.uniform(-60, 60), R.choice((-1, 1)) * R.uniform(4.2, 30)
        for _ in range(3): m.add(sphere(.16, .12, .16, 7, 5).move(x + R.uniform(-.5, .5), .25, z + R.uniform(-.5, .5)), R.choice(("f_flower", "f_lemon", "p_white", "f_apple")))
    for k in range(30):                                                 # the city behind the trees
        a = k * 2 * PI / 30; r = R.uniform(95, 118); w, h = R.uniform(18, 26), R.uniform(34, 62); q = Model(); block(q, R.choice(("stucco_lilac", "stucco_grey", "stucco_cream", "stucco_blue", "stucco_white")), -w / 2, w / 2, 0, h, -6, 6, 0); block(q, "curb", -w / 2 - .4, w / 2 + .4, h, h + 1, -6.4, 6.4, 0)
        for i in range(4):
            for j in range(int(h // 7)): q.add(box([2.6, 4, .3]).move(-w / 2 + w * (i + .5) / 4, 5 + 7 * j, 6), R.choice(("win_sky", "win_dark", "win_sky2")))
        m.merge(q, (r * math.sin(a), 0, r * math.cos(a)), math.degrees(a) + 180)
    return m


CUT = 4.4                                                              # where the slash goes through the big tree
def bigtree(part):
    m = Model(); R = random.Random(31); T = tube([(0, -.2, 0), (.1, 4, .05), (-.05, 8, .1), (.05, 12, 0)], 1.15, 16, taper=[1.25, 1.0, .9, .7]); s = .25           # the cut is not level
    lo = part == "stump"; y = lambda p: p[1] - (CUT + s * p[0]); V, F = T.V, T.F; ring = []
    from tools.meshkit import Mesh as Me
    f = []
    Vs = [tuple(v) for v in V]
    for a, b, c in F:                                                   # clip every triangle at the cut
        P = [Vs[a], Vs[b], Vs[c]]; d = [y(p) * (1 if lo else -1) for p in P]; Q = []
        for i in range(3):
            p, q, dp, dq = P[i], P[(i + 1) % 3], d[i], d[(i + 1) % 3]
            if dp <= 0: Q.append(p)
            if (dp <= 0) != (dq <= 0):
                k = dp / (dp - dq); w = tuple(p[j] + (q[j] - p[j]) * k for j in range(3)); Q.append(w); ring.append(w)
        for i in range(1, len(Q) - 1): f.append((Q[0], Q[i], Q[i + 1]))
    A = np.array(f, float); m.add(Me(A.reshape(-1, 3), np.arange(len(A) * 3).reshape(-1, 3), None, 60), "bark")
    c = np.mean(ring, 0); ring = sorted({tuple(np.round(p, 4)) for p in ring}, key=lambda p: math.atan2(p[2] - c[2], p[0] - c[0])); cap = [(tuple(c), ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
    q = np.array(cap, float); nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]).mean(0)[1]
    if (nn > 0) != lo: q = q[:, ::-1]
    m.add(Me(q.reshape(-1, 3), np.arange(len(q) * 3).reshape(-1, 3), None, 20), "planks")
    if lo:
        for k in range(6): a = k * 1.05; m.add(tube([(0, .6, 0), (1.3 * math.sin(a), .25, 1.3 * math.cos(a)), (2.3 * math.sin(a), -.1, 2.3 * math.cos(a))], .4, 8, taper=[1, .8, .3]), "bark")
        m.add(tube([(.6, 3.2, .3), (2.0, 3.5, 1.0), (3.1, 3.5, 1.6)], .33, 8, taper=[1.2, 1, .6]), "bark")          # the branch the cat sits on: it stays on the stump
        return m
    for k in range(5): a = k * 1.3; m.add(tube([(0, 8, 0), (math.sin(a) * 2, 10.5, math.cos(a) * 2), (math.sin(a) * 3.6, 12.5, math.cos(a) * 3.6)], .45, 8, taper=[1, .8, .5]), "bark")
    for k in range(17):
        a, e = k * 2.4 + R.random(), R.uniform(-.3, 1); r = R.uniform(2.3, 3.2); q = sphere(r, r * .8, None, 14, 9); q.V = q.V * (1 + .05 * np.sin(q.V[:, :1] * 3.1 + k)); d = 3.5 * math.sqrt(max(0, 1 - max(0, e) ** 2)); m.add(q.move(math.sin(a) * d, 13.2 + e * 3.2, math.cos(a) * d), ("leafA", "leafB", "leafC")[k % 3])
    return m
OUT["stump"] = lambda: bigtree("stump"); OUT["treetop"] = lambda: bigtree("top")


@piece
def fountain():
    m = Model(); m.add(lathe([(0, 0), (5.2, 0), (5.2, 1.5), (5.45, 1.55), (5.45, 1.85), (4.7, 1.85), (4.7, .5), (0, .5)], 44), "curb"); m.add(cyl(4.72, h=.04, seg=40, y0=1.35), "water"); m.add(lathe([(.9, .4), (.55, 1.0), (.4, 2.8), (.5, 3.2), (1.9, 3.7), (2.05, 4.0), (1.8, 4.0), (.4, 3.6), (0, 3.6)], 30), "curb"); m.add(cyl(1.8, h=.04, seg=30, y0=3.85), "water")
    for k in range(10):
        a = k * 2 * PI / 10; m.add(tube([(1.9 * math.sin(a), 3.95, 1.9 * math.cos(a)), (2.5 * math.sin(a), 3.6, 2.5 * math.cos(a)), (2.9 * math.sin(a), 2.4, 2.9 * math.cos(a)), (3.0 * math.sin(a), 1.3, 3.0 * math.cos(a))], .09, 7), "water")
    m.add(lathe([(0, 3.7), (.16, 3.7), (.12, 5.2), (0, 5.3)], 10), "water"); return m


def cat_(c, walk=0, sit=False):
    m = Model(); W = "p_white"
    if sit:
        m.add(lathe([(0, 0), (.5, 0), (.56, .3), (.42, .8), (.28, 1.1), (0, 1.2)], 18, sz=1.05), c); hy, hz = 1.35, .18; m.add(sphere(.26, .4, .2, 10, 7).move(0, .55, .38), W)
        for s in (-1, 1): m.add(tube([(s * .2, .75, .36), (s * .2, .08, .48)], .11, 8), c); m.add(sphere(.14, .09, .2, 8, 6).move(s * .2, .08, .56), W)
        m.add(tube([(.2, .12, -.4), (.75, .1, -.3), (.85, .12, .25), (.55, .14, .6)], .1, 8), c)
    else:
        m.add(sphere(.42, .4, .85, 16, 10).move(0, .82, 0), c); hy, hz = 1.3, .95
        for s in (-1, 1):
            for z, p in ((.5, 1), (-.5, -1)): d = walk * s * p * .28; m.add(tube([(s * .22, .75, z), (s * .22, .06, z + d)], .11, 8), c); m.add(sphere(.13, .09, .18, 8, 6).move(s * .22, .08, z + d + .06), W)
        m.add(tube([(0, .95, -.75), (0, 1.3, -1.1), (.05, 1.8, -1.2), (.1, 2.05, -1.0)], .1, 8), c)
    m.add(sphere(.46, .4, .4, 18, 12).move(0, hy, hz), c); m.add(sphere(.18, .13, .1, 10, 7).move(0, hy - .12, hz + .36), W); m.add(sphere(.06, .05, .05, 8, 5).move(0, hy - .04, hz + .45), "f_flower")
    for s in (-1, 1):
        m.add(loft([[(s * .28 + .15 * math.cos(a) * k, hy + .25 + h, hz + .1 * math.sin(a) * k) for a in np.linspace(0, 2 * PI, 8, endpoint=False)] for h, k in ((0, 1), (.38, .08))]), c)
        m.add(sphere(.085, .1, .05, 10, 7).move(s * .17, hy + .06, hz + .36), "p_black"); m.add(sphere(.03, .03, .03, 6, 4).move(s * .15, hy + .1, hz + .41), "p_white")
    return m
for _n, _a in (("cat_sit", dict(c="cat", sit=True)), ("cat_w0", dict(c="cat", walk=1)), ("cat_w1", dict(c="cat", walk=-1)), ("cat2_sit", dict(c="cat2", sit=True)), ("cat2_w0", dict(c="cat2", walk=1)), ("cat2_w1", dict(c="cat2", walk=-1))): OUT[_n] = (lambda a: lambda: cat_(**a))(_a)


def pigeon(up):
    m = Model(); m.add(sphere(.3, .28, .55, 14, 9), "p_grey"); m.add(sphere(.2, .2, .2, 12, 8).move(0, .28, .5), "stucco_teal"); m.add(lathe([(.06, 0), (0, .2)], 8).rot(90, 0, 0).move(0, .27, .68), "p_yellow"); m.add(extrude([(-.1, 0), (.1, 0), (.28, .55), (-.28, .55)], .06, 0).rot(-90, 0, 0).move(0, 0, -.45), "p_dark")
    for s in (-1, 1): m.add(sphere(.035, None, None, 6, 4).move(s * .17, .34, .58), "p_black"); m.add(box([1.1, .06, .55], .02).rot(0, 0, s * (38 if up else -28)).move(s * .68, .1 + (.38 if up else -.2), -.05), "stucco_grey")
    return m
OUT["pigeon0"] = lambda: pigeon(True); OUT["pigeon1"] = lambda: pigeon(False)


@piece
def orange():
    m = Model(); m.add(sphere(.3, None, None, 18, 12), "f_orange"); m.add(cyl(.05, h=.06, seg=6, y0=.28), "f_green"); return m


@piece
def bag2():
    """Grandma's shopping net, top of the handles at the origin"""
    m = Model(); m.add(lathe([(0, -1.9), (.45, -1.85), (.62, -1.4), (.5, -.9), (.36, -.7)], 16), "cloth_green")
    for k in range(6): a = k * 1.05; m.add(sphere(.27, None, None, 12, 8).move(.26 * math.sin(a), -.75, .26 * math.cos(a)), "f_orange")
    m.add(sphere(.27, None, None, 12, 8).move(0, -.55, 0), "f_orange")
    for s in (-1, 1): m.add(tube([(-.4, -.85, s * .15), (-.15, -.1, s * .06), (.15, -.1, s * .06), (.4, -.85, s * .15)], .04, 6), "cloth_green")
    return m


@piece
def glasscup():
    m = Model(); m.add(lathe([(0, 0), (.24, 0), (.32, .8), (.29, .8), (.22, .06), (0, .06)], 20), "p_white"); return m


@piece
def phone():
    """a phone 1.9 x 3.3 (big, for the lens), screen +z"""
    m = Model(); m.add(box([1.95, 3.5, .2], .08), "p_black"); return m


@piece
def armchair():
    m = Model(); block(m, "cloth_green", -1.5, 1.5, .5, 1.6, -1.3, 1.3, .15); block(m, "cloth_green", -1.5, 1.5, 1.2, 4.2, -1.9, -1.2, .2)
    for s in (-1, 1): block(m, "cloth_green", s * 1.75 - .35, s * 1.75 + .35, .4, 2.6, -1.7, 1.3, .15)
    for x in (-1.5, 1.5):
        for z in (-1.4, 1.0): block(m, "oak", x - .12, x + .12, 0, .5, z - .12, z + .12, .02)
    return m


if __name__ == "__main__":
    for n in sys.argv[1:] or OUT:
        m = OUT[n](); m.save(f"assets/city/st_{n}.glb"); lo, hi = m.bounds(); print(n, m.tris(), lo.round(2), hi.round(2))
