"""Smaller sets: dungeon cell, training yard, infirmary, night stone circle. Each has its floor top at y 0 and is open only where the story needs it.
.venv/bin/python sets/medieval/places.py [name ...]"""
from sets.medieval.parts import *
from sets.medieval.kingdom import gable_roof, round_tower, curtain, merlons, tree, bush, blob, house, HOUSES, moved


def slabs(m, x0, x1, z0, z1, s, mt, seed=1, gap=.07, bed="grout", tint=(.86, 1.06)):
    """uneven stone floor with real joints, top about y 0"""
    rng = random.Random(seed)
    m.add(box([x1 - x0 + .5, .4, z1 - z0 + .5]).move((x0 + x1) / 2, -.34, (z0 + z1) / 2), bed)
    z = z0
    r = 0
    while z < z1 - .01:
        d = min(s, z1 - z)
        x = x0 - (s * .5 if r % 2 else 0)
        while x < x1 - .01:
            a, b = max(x, x0), min(x + s * rng.choice((1, 1.3)), x1)
            x = b if b > x else x + s
            if b - a > .25:
                m.add(box([b - a - gap, .24, d - gap], .035).uvbox().move((a + b) / 2, -.12 - rng.uniform(0, .02), z + d / 2).tint(lo=tint[0], hi=tint[1]).tint(rng.uniform(.92, 1.06)), mt)
        z += d
        r += 1


def chain_run(m, P, s=.17, mt="iron"):
    from characters.medieval import chain_links
    m.add(chain_links(P, s, s * .24), mt)


def straw_pile(m, x, z, r, n, seed=1, y=.0):
    rng = random.Random(seed)
    m.add(sphere(r, .16, r * .8, 20, 8).move(x, y + .02, z), "straw")
    for i in range(n):
        a, d = rng.uniform(0, 6.28), r * math.sqrt(rng.random())
        L = rng.uniform(.5, 1.0)
        yw = rng.uniform(0, 180)
        h = .19 * math.sqrt(max(0, 1 - (d / r) ** 2)) + .03
        m.add(box([L, .035, .05]).rot(rng.uniform(-8, 8), 0, rng.uniform(-9, 9)).rot(0, yw, 0).move(x + d * math.sin(a), y + h + rng.uniform(0, .05), z + d * .8 * math.cos(a)), "straw")


def dungeon():
    """vaulted cell x -9..9, z -10..10 (bars at z 6), corridor beyond; open toward nothing: four walls and a ceiling"""
    m = Model()
    X, Z0, Z1, H = 9, -10, 14, 12
    slabs(m, -X, X, Z0, Z1, 2.0, "dungeon_trim", 3)
    win = [[(x, y + 7.2) for x, y in arch(2.2, 2.8, 6, False)]]
    m.add(extrude([(-X - 1, 0), (X + 1, 0), (X + 1, H + 1), (-X - 1, H + 1)], 1.2, 0, holes=win).move(0, 0, Z0 - .6), "dungeon")
    m.add(frame_arch(2.2, 2.8, .35, 1.5, False, 6).move(0, 7.2, Z0 - .6), "dungeon_trim")
    for x in (-.55, 0, .55):
        m.add(cyl(.09, h=2.9, seg=10).move(x, 7.15, Z0 - .5), "iron")
    m.add(uvplane(2.4, 3.0, 0).move(0, 7.1, Z0 - 1.1), "moonlight")
    m.add(box([2 * X + 2, H + 1, 1.2]).move(0, H / 2 + .5, Z1 + .6), "dungeon")
    for s in (1, -1):
        m.add(box([1.2, H + 1.1, Z1 - Z0 + 1.9]).move(s * (X + .6), H / 2 + .5, (Z0 + Z1) / 2), "dungeon")
        m.add(box([.5, .8, Z1 - Z0], .08).move(s * (X - .2), .4, (Z0 + Z1) / 2), "dungeon_trim")
    m.add(box([2 * X, .8, .5], .08).move(0, .41, Z0 + .22), "dungeon_trim")
    # low barrel vault with ribs
    def f(u, v):
        a = PI * u
        return (-X * math.cos(a) * 1.005, 6.5 + 5.4 * math.sin(a), Z0 - .2 + (Z1 - Z0 + .4) * v)
    g = grid(f, 20, 4)
    if fnormals(g.V[g.F])[:, 1].sum() > 0:
        g.flip()
    m.add(g, "dungeon")
    for z in (-9.3, -3.5, 2.2, 9.9):
        m.add(sweep([(-.45, -.4), (.45, -.4), (.45, .35), (-.45, .35)], [(-X * .965 * math.cos(PI * k / 20), 6.35 + 5.25 * math.sin(PI * k / 20), z) for k in range(21)], up=(0, 0, 1), crease=25), "dungeon_trim")
        for s in (1, -1):
            m.add(box([.8, 6.0, 1.0], .08).move(s * (X - .4), 3.3, z), "dungeon_trim")
            m.add(box([1.1, .45, 1.3], .1).move(s * (X - .45), 6.25, z), "dungeon_trim")
    bars(m, 6, X)
    # straw bed, bucket, bowl, chains on the wall, scratched days
    straw_pile(m, 5.6, -7.2, 2.6, 90, 1)
    straw_pile(m, -5.2, -7.0, 2.2, 60, 2)
    m.add(lathe([(0, .0), (.55, 0), (.72, 1.1), (.64, 1.1), (.5, .12), (0, .12)], 20).move(-7.3, .01, -1.5), "oak")
    for y, r in ((.28, .60), (.85, .69)):
        m.add(torus(r + .01, .035, 24, 6).move(-7.3, y, -1.5), "iron")
    for x, y in ((-3.6, 6.4), (3.6, 6.4)):
        m.add(torus(.32, .07, 20, 8).rot(90, 0, 0).move(x, y, Z0 + .1), "iron")
        chain_run(m, [(x, y - .3, Z0 + .22), (x + .1, y - 1.2, Z0 + .25), (x, y - 2.3, Z0 + .22)])
        m.add(torus(.34, .08, 20, 8).rot(90, 0, 0).move(x, y - 2.65, Z0 + .22), "iron")
    for g_ in range(4):
        for k in range(4):
            m.add(box([.05, .55, .04]).rot(0, 0, 4 * (k % 3 - 1)).move(-6.9 + g_ * .95 + k * .17, 3.7 + .1 * (g_ % 2), Z0 + .01), "parchment")
        m.add(box([.78, .05, .05]).rot(0, 0, 24).move(-6.65 + g_ * .95, 3.7 + .1 * (g_ % 2), Z0 + .02), "parchment")
    return m


def bars(m, z, X, door=True):
    """iron bars across the cell; gap of 4 for the door at x -2..2 (the door itself is a separate model)"""
    def top(x):
        return 6.3 + 5.25 * math.sqrt(max(0, 1 - (x / X) ** 2))
    xs = [x for x in np.arange(-X + 1.35, X - .9, .85) if not (door and abs(x) < 2.2)]
    for x in xs:
        m.add(cyl(.11, h=top(x) + .15, seg=10, y0=-.02).move(x, 0, z), "iron")
    for s in (1, -1):
        m.add(box([.34, 11.4 - .6, .34], .05).move(s * 2.15, 5.3, z), "iron")
        for y in (1.1, 4.4, 7.7):
            m.add(box([X - 2.6, .26, .40], .04).move(s * (X + 1.9) / 2, y, z), "iron")
    m.add(box([4.1, .36, .44], .05).move(0, 7.9, z), "iron")
    for x in (-1.3, -.45, .45, 1.3):
        m.add(cyl(.11, h=top(x) - 7.9 + .1, seg=10, y0=7.95).move(x, 0, z), "iron")


def cell_door():
    """hinge at x 0; the leaf runs to x +3.9, 7.5 tall"""
    m = Model()
    for x in np.linspace(.3, 3.6, 5):
        m.add(cyl(.10, h=7.3, seg=10, y0=.12).move(x, 0, 0), "iron")
    for y in (.3, 3.7, 7.4):
        m.add(box([3.86, .3, .36], .05).move(1.96, y, 0), "iron")
    m.add(box([.9, 1.3, .5], .06).move(3.3, 3.7, 0), "steel_dark")
    for s in (1, -1):
        m.add(cyl(.11, h=.06, seg=12).rot(90, 0, 0).move(3.3, 3.8, s * .25 - .03), "black_plain")
        m.add(torus(.3, .05, 18, 8).rot(90, 0, 0).move(3.3, 3.1, s * .30), "iron")
    return m


def paw():
    """a huge furry paw, shackled: wrist at the origin going back (-z), toes toward +z; about 9 wide"""
    m = Model()
    rng = random.Random(21)
    arm = [[(r * math.cos(t) * 1.08, 3.0 + r * .92 * math.sin(t) + dy, z) for t in [2 * PI * i / 28 for i in range(28)]] for z, r, dy in ((-9, 3.1, 1.0), (-6, 3.05, .5), (-3, 2.95, .1), (-1, 3.1, 0), (1.5, 3.5, -.15), (3.5, 3.5, -.35), (5, 2.7, -.7), (5.8, 1.0, -1.1))]
    m.add(fix_out(loft(arm, crease=180)), "fur")
    for i, x in enumerate((-3.0, -1.05, 1.05, 3.0)):
        z = 5.3 - .35 * abs(x) ** 1.4 / 2
        m.add(sphere(1.35, 1.35, 1.9, 20, 14).move(x, 1.4, z), "fur")
        m.add(tube([(x, 1.5, z + 1.5), (x, 1.35, z + 2.6), (x, .55, z + 3.35), (x, .03, z + 3.5)], .48, 12, taper=[1, .9, .5, .08]), "claw")
        m.add(torus(.50, .12, 16, 8).rot(90, 0, 0).move(x, 1.5, z + 1.72), "fur_dark")
    for i in range(300):        # tufts
        z = rng.uniform(-7.5, 4.2)
        r = float(np.interp(z, [-9, -6, -3, -1, 1.5, 3.5, 5], [3.1, 3.05, 2.95, 3.1, 3.5, 3.5, 2.7]))
        dy = float(np.interp(z, [-9, -6, -3, -1, 1.5, 3.5, 5], [1, .5, .1, 0, -.15, -.35, -.7]))
        t = rng.uniform(-.35, PI + .35)
        if -3.6 < z < -.7:
            continue
        c = lathe([(0, 0), (.24, .05), (.14, .5), (0, .95)], 5, crease=180)
        c.rot(62, 0, 0).rot(rng.uniform(-14, 14), rng.uniform(-16, 16), 0)
        a = math.degrees(t) - 90
        m.add(c.move(0, r * .97, 0).rot(0, 0, a).scale(1.08, .92, 1).move(0, 3.0 + dy, z), "fur" if rng.random() < .7 else "fur_dark")
    m.add(lathe([(3.05, -3.1), (3.42, -3.1), (3.52, -2.95), (3.52, -1.75), (3.42, -1.6), (3.05, -1.6)], 40).rot(90, 0, 0).scale(1.08, .96, 1).move(0, 3.1, 0), "iron")
    for i in range(10):
        a = 36 * i
        m.add(sphere(.2, .2, .2, 10, 6).move(0, 3.5, -2.35).rot(0, 0, a).scale(1.08, .96, 1).move(0, 3.1, 0), "steel_dark")
    chain_run(m, [(3.8, 3.2, -2.3), (5.2, 2.2, -2.3), (6.6, 1.9, -2.6), (8.6, 3.6, -3.2)], .46)
    return m


mat("fur", "#7C62B8", normal="bark_n.jpg", tile=3, bump=.8, flat=.3)
mat("fur_dark", "#5E4C93", flat=.25)
mat("claw", "#EFE3C8", spec=.25)
mat("moonlight", "#9FC4FF", unlit=True, noShadow=True)
mat("fluff", "#FF9EC4", flat=.35)
mat("fluff_dark", "#F06AA0", flat=.3)
mat("fluff_light", "#FFD3E4", flat=.35)


def critter(ball=True):
    """the smallest monster: a fluffy pink ball with horns, big eyes and one tooth"""
    m = Model()
    rng = random.Random(8)
    R, cy = .62, .74
    m.add(sphere(R, seg=26, rings=18).move(0, cy, 0), "fluff")
    n = 330
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        t = i * 2.39996
        d = np.array([math.sqrt(1 - y * y) * math.cos(t), y, math.sqrt(1 - y * y) * math.sin(t)])
        if d[2] > .80 - .25 * (d[1] < .3) and -.35 < d[1] < .5:
            continue
        c = lathe([(0, -.03), (.085, .0), (.05, .13), (0, .25)], 5, crease=180)
        c.rot(0, 0, rng.uniform(-22, 22)).rot(rng.uniform(-22, 22) + 12, 0, 0)
        el = math.degrees(math.acos(max(-1, min(1, d[1]))))
        m.add(c.move(0, R * .97, 0).rot(el, 0, 0).rot(0, math.degrees(math.atan2(d[0], d[2])), 0).move(0, cy, 0), ("fluff", "fluff", "fluff_dark", "fluff_light")[i % 4])
    for s in (1, -1):
        m.add(sphere(.185, .21, .09, 20, 14).rot(-4, s * 20, 0).move(s * .225, cy + .10, .545), "white_plain")
        m.add(sphere(.10, .125, .05, 16, 12).rot(-4, s * 16, 0).move(s * .215, cy + .09, .62), "black_plain")
        m.add(sphere(.034, seg=10, rings=8).move(s * .215 + .035, cy + .14, .665), "white_plain")
        m.add(tube([(s * .22, cy + .56, .1), (s * .32, cy + .72, .1), (s * .30, cy + .88, .14)], .085, 10, taper=[1, .7, .12]), "claw")
        m.add(sphere(.17, .12, .22, 14, 8).move(s * .24, .13, .16), "fluff_dark")
        m.add(sphere(.11, .17, .10, 10, 8).rot(0, 0, s * 25).move(s * .64, cy - .12, .16), "fluff_dark")
        m.add(sphere(.075, .04, .02, 10, 6).move(s * .40, cy - .09, .525), "cloth_red")
    m.add(tube([(-.10, cy - .145, .62), (-.05, cy - .18, .625), (0, cy - .16, .63), (.05, cy - .18, .625), (.10, cy - .145, .62)], .016, 6), "black_plain")
    m.add(extrude([(-.03, 0), (.03, 0), (0, -.09)], .03, .006).move(.055, cy - .175, .635), "white_plain")
    if ball:
        m.add(torus(.24, .055, 20, 8).move(.24, .22, .10), "iron")
        m.add(sphere(.42, seg=26, rings=18).move(1.5, .42, .25), "iron")
        m.add(torus(.13, .04, 16, 8).rot(0, 0, 90).move(1.24, .78, .2), "steel_dark")
        chain_run(m, [(.5, .2, .12), (.72, .05, .2), (.98, .05, .32), (1.18, .35, .3), (1.24, .66, .22)], .085, "steel_dark")
    return m


# ---------- training yard ----------
def dummy():
    """training dummy on a post: straw body, sack head, shield and stick arms; stands at the origin, faces +z"""
    m = Model()
    m.add(box([.38, 5.4, .38], .05).uvbox().move(0, 2.7, 0), "oak")
    for a in (0, 90):
        m.add(box([2.8, .3, .34], .05).uvbox(turn=True).rot(0, a, 0).move(0, .16 + .02 * (a > 0), 0), "oak")
    m.add(box([4.0, .26, .26], .05).uvbox(turn=True).move(0, 3.9, 0), "oak")
    m.add(lathe([(0, 2.0), (.6, 2.0), (.86, 2.5), (.92, 3.3), (.80, 4.1), (.35, 4.5), (0, 4.55)], 18).warp(lambda V: V * [1, 1, .8]), "burlap")
    for y in (2.45, 3.2, 3.95):
        m.add(torus(.90 if y < 3.5 else .86, .05, 24, 6).scale(1, 1, .8).move(0, y, 0), "leather_dark")
    m.add(sphere(.58, .66, .55, 20, 14).move(0, 5.15, 0), "burlap")
    m.add(torus(.33, .05, 16, 6).move(0, 4.60, 0), "leather_dark")
    for s in (1, -1):
        for a in (45, -45):
            m.add(box([.24, .05, .05]).rot(0, 0, a).move(s * .2, 5.25, .53 + .003 * a / 45), "black_plain")
        rng = random.Random(3 + s)
        for i in range(16):
            m.add(box([.6, .03, .05]).rot(0, rng.uniform(-35, 35), rng.uniform(-30, 30)).move(s * (2.0 + rng.uniform(-.05, .1)), 3.9 + rng.uniform(-.08, .08), rng.uniform(-.08, .08)), "straw")
    m.add(tube([(-.2, 4.92, .51), (0, 4.87, .53), (.2, 4.93, .51)], .025, 6), "black_plain")
    sh = [(-.8, 1.0), (.8, 1.0), (.8, .1), (.5, -.65), (0, -1.1), (-.5, -.65), (-.8, .1)]
    m.add(extrude(sh, .14, .05).move(1.35, 3.6, .32), "oak")
    m.add(extrude([(x * .8, y * .8) for x, y in sh], .08, .02).move(1.35, 3.6, .41), "cloth_red")
    m.add(sphere(.2, .2, .14, 14, 8).move(1.35, 3.65, .46), "steel_dark")
    return m


mat("burlap", "#D9B98A", tex="fabric.jpg", normal="fabric_n.jpg", tile=1.4, bump=1.1)


def target():
    m = Model()
    for s in (1, -1):
        m.add(box([.28, 5.2, .28], .04).uvbox().rot(-12, 0, s * 9).move(s * 1.1, 2.5, -.25), "oak")
    m.add(box([.26, 5.0, .26], .04).uvbox().rot(20, 0, 0).move(0, 2.3, -1.3), "oak")
    def disc(r, t):
        return cyl(r, h=t, seg=40).rot(90, 0, 0)
    m.add(disc(1.9, .6).move(0, 3.3, 0), "straw")
    for i, (r, c) in enumerate(((1.8, "white_plain"), (1.4, "cloth_blue"), (1.0, "white_plain"), (.6, "cloth_red"), (.25, "gold"))):
        m.add(disc(r, .05 + .035 * i).move(0, 3.3, .59), c)
    for x, y, a in ((.3, .4, 4), (-.5, -.2, -5), (.1, -.9, 3)):
        m.add(cyl(.035, h=1.5, seg=8).rot(90, 0, 0).rot(a, a, 0).move(x, 3.3 + y, .6), "oak_light")
        for k in range(3):
            m.add(box([.02, .18, .4]).move(0, .11, 0).rot(0, 0, 120 * k).move(0, 0, 1.3).rot(a, a, 0).move(x, 3.3 + y, .6), "cloth_red")
    return m


def rack():
    """weapon rack with swords, axes and shields, front +z"""
    m = Model()
    for s in (1, -1):
        m.add(box([.3, 4.4, .3], .04).uvbox().move(s * 2.8, 2.2, 0), "oak")
        m.add(box([.34, .3, 2.0], .04).uvbox().move(s * 2.8, .16, 0), "oak")
    for y in (1.0, 3.6):
        m.add(box([5.4, .28, .34], .04).uvbox(turn=True).move(0, y, 0), "oak")
    for i in range(5):
        x = -2.1 + 1.05 * i
        q = Model()
        q.add(extrude([(-.13, 0), (-.12, 2.6), (0, 3.0), (.12, 2.6), (.13, 0)], .07, .03).move(0, .75, 0), "steel")
        q.add(box([.9, .14, .18], .04).move(0, .72, 0), "gold" if i % 2 else "iron")
        q.add(cyl(.07, h=.7, seg=10).move(0, 0, 0), "leather_brown" if i % 2 else "leather_dark")
        q.add(sphere(.12, seg=12, rings=8).move(0, -.02, 0), "gold" if i % 2 else "iron")
        m.merge(q, (x, .9, .33), 0)
    return m


def yard():
    """sand yard x -22..22, z -18..18 under the castle walls; the camera side (+z) has a low rail"""
    m = Model()
    m.add(grid(lambda u, v: (-30 + 60 * u, .05 * math.sin(u * 31) * math.sin(v * 23), 30 - 56 * v), 60, 56).tint(f=lambda T: .93 + .09 * np.sin(T[..., 0] * .7) * np.sin(T[..., 2] * .9)), "sand")
    m.merge(curtain(50, 15), (0, 0, -20))
    for s in (1, -1):
        m.merge(round_tower(5, 24, rh=12, seed=5 + s), (s * 27, 0, -21))
        m.merge(curtain(48, 13), (s * 27, 0, 6), -90 * s)
        m.merge(banner(3, 8, "velvet_blue" if s > 0 else "velvet_crimson", seed=s), (s * 9, 13, -17.9))
        m.merge(banner(3, 8, "velvet_crimson" if s > 0 else "velvet_blue", seed=3 * s), (s * 18, 13, -17.9))
    m.merge(round_tower(6, 34, rh=17, seed=8), (-12, 0, -34))
    m.merge(round_tower(5, 28, rh=15, seed=9), (14, 0, -32))
    q = Model()
    q.add(box([16, 22, 10]).move(0, 11, 0), "castle")
    q.add(extrude([(-8, 0), (8, 0), (0, 10)], 9.9, 0).move(0, 21.99, 0), "castle")
    for k, mt in gable_roof(16, 10, 10.1, "roof_blue"):
        q.add(k.move(0, 22.1, 0), mt)
    m.merge(q, (1, 0, -38))
    m.merge(rack(), (-9, 0, -15.5))
    m.merge(rack(), (9.5, 0, -15.5))
    m.merge(target(), (17, 0, -12), -25)
    m.merge(target(), (21, 0, -7), -50)
    for x in np.arange(-20, 21, 5):
        for z in (17,):
            m.add(box([.4, 3.0, .4], .05).uvbox().move(x, 1.5, z), "oak")
    for y in (1.4, 2.6):
        m.add(box([40.46, .28, .26], .04).uvbox(turn=True).move(0, y, 17), "oak")
    hay = [(-19, 0, -14, 10), (-16.4, 0, -14.5, -8), (-17.8, 2.02, -14.2, 30), (21, 0, 4, 80)]
    for x, y, z, a in hay:
        m.add(box([2.6, 2.0, 2.0], .18).rot(0, a, 0).move(x, y + 1.0, z), "straw")
        for d in (-.6, .6):
            m.add(box([.09, 2.05, 2.05], .02).move(d, 0, 0).rot(0, a, 0).move(x, y + 1.0, z), "leather_dark")
    m.merge(crate(2.2), (-21, 0, 2), 12)
    m.merge(barrel(), (-20.5, 0, 6))
    return m


# ---------- infirmary ----------
def bed(blanket="cloth_sky", seed=1):
    """head at -z, foot at +z; mattress top at y 2.35; 3.4 x 7.4"""
    m = Model()
    for s in (1, -1):
        for z, h in ((-3.7, 4.6), (3.7, 3.1)):
            m.add(box([.34, h, .34], .05).uvbox().move(s * 1.75, h / 2, z), "oak")
            m.add(sphere(.24, seg=14, rings=10).move(s * 1.75, h + .15, z), "oak")
        m.add(box([.22, .5, 7.1], .05).uvbox().move(s * 1.75, 1.5, 0), "oak")
    for z, h, y in ((-3.7, 2.2, 3.1), (3.7, 1.1, 2.1)):
        m.add(box([3.2, h, .18], .05).uvbox(turn=True).move(0, y, z), "planks")
        m.add(box([3.3, .28, .3], .06).uvbox(turn=True).move(0, y + h / 2 + .08, z), "oak")
    m.add(box([3.24, .75, 7.1], .25).move(0, 1.98, 0), "linen_white")
    p = sphere(1, 1, 1, 32, 20)          # a plump pillow
    V = p.V
    k = (np.abs(V[:, 0]) ** 5 + np.abs(V[:, 2]) ** 5 + 1e-9) ** (-1 / 5) * np.clip(np.hypot(V[:, 0], V[:, 2]), 0, 1)
    p.V = np.stack([V[:, 0] * k * 1.4, np.sign(V[:, 1]) * np.abs(V[:, 1]) ** .8 * .36, V[:, 2] * k * .78], 1)
    m.add(p.rot(7, 0, 0).move(0, 2.66, -2.75), "linen_white")
    def f(u, v):
        x = (u - .5) * 2
        e = max(0, abs(x) - .78) / .22
        return (x * 1.76 if e == 0 else math.copysign(1.37 + .55 * min(1, e * 1.3), x), 2.44 - 1.15 * e ** 1.6 + .04 * math.sin(u * 21 + v * 9 + seed), -.5 + 4.1 * v)
    m.add(sheet(f, 26, 14, .10), blanket)
    m.add(sheet(lambda u, v: tuple(np.array(f(u, .0 + .14 * v)) * [1.06, 1, 1] + [0, .10, -.25]), 26, 3, .07), "linen_white")
    return m


def infirmary():
    """long room x -15..15, z -10..12, three beds with their heads at the back wall, arched windows"""
    m = Model()
    X, Z0, Z1, H = 15, -10, 13, 13
    rng = random.Random(2)
    for i in range(20):
        m.add(box([1.47, .22, Z1 - Z0 + 1], .03).uvbox(turn=False).move(-X + 1.5 * (i + .5), -.11 - .012 * (i % 2), (Z0 + Z1) / 2).tint(rng.uniform(.85, 1.05)), "planks")
    m.add(box([2 * X + 1, .3, Z1 - Z0 + 1.5]).move(0, -.45, (Z0 + Z1) / 2), "grout")
    wins = [[(x + cx, y + 5.2) for x, y in arch(3.0, 5.6, 8)] for cx in (-10, 0, 10)]
    m.add(extrude([(-X - 1, -.2), (X + 1, -.2), (X + 1, H + 4), (-X - 1, H + 4)], 1.2, 0, holes=wins).move(0, 0, Z0 - .6), "plaster_warm")
    for cx in (-10, 0, 10):
        m.add(frame_arch(3.0, 5.6, .4, 1.5, n=8).move(cx, 5.2, Z0 - .6), "castle_trim")
        m.add(box([4.2, .35, 1.9], .1).move(cx, 5.0, Z0 - .4), "castle_trim")
        m.add(uvplane(3.0, 5.6, 0, arch(3.0, 5.6, 8)).move(cx, 5.2, Z0 - .9), "daylight")
        m.add(box([.14, 5.3, .2], .03).move(cx, 7.8, Z0 - .75), "oak")
        for y in (6.9, 8.6):
            m.add(box([3.0, .12, .17], .03).move(cx, y, Z0 - .75), "oak")
    for s in (1, -1):
        m.add(box([1.25, H + 4.3, Z1 - Z0 + 1]).move(s * (X + .6), H / 2 + 1.9, (Z0 + Z1) / 2), "plaster_warm")
        m.add(box([.3, 3.2, Z1 - Z0], .04).uvbox().move(s * (X - .1), 1.6, (Z0 + Z1) / 2), "planks")
        m.add(box([.5, .3, Z1 - Z0], .06).uvbox().move(s * (X - .15), 3.3, (Z0 + Z1) / 2), "oak")
    m.add(box([2 * X, 3.2, .3], .04).uvbox().move(0, 1.58, Z0 + .1), "planks")
    m.add(box([2 * X, .3, .5], .06).uvbox(turn=True).move(0, 3.28, Z0 + .15), "oak")
    m.add(box([2 * X + 2, H + 4, 1.2]).move(0, H / 2 + 2, Z1 + 1.1), "plaster_warm")
    m.add(box([2 * X + .4, .4, Z1 - Z0 + .8]).uvbox().move(0, H + .75, (Z0 + Z1) / 2), "planks")
    for x in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
        m.add(box([.8, 1.0, Z1 - Z0 + .6], .08).uvbox().move(x, H + .1, (Z0 + Z1) / 2), "timber")
        m.add(box([.7, H - .3, .5], .06).uvbox().move(x, H / 2, Z0 + .02), "timber")
        m.add(tube([(x, H - 3.2, Z0 + .3), (x, H - .4, Z0 + 2.6)], .26, 6), "timber")
    for i, (x, c) in enumerate(((-9, "cloth_sky"), (0, "cloth_green"), (9, "cloth_sky"))):
        m.merge(bed(c, i), (x, 0, -5.6))
        t = Model()                 # side table with a candle and bottles
        t.add(lathe([(0, 2.45), (.95, 2.45), (1.0, 2.53), (.95, 2.62), (0, 2.62)], 24), "oak")
        t.add(lathe([(.0, 0), (.6, 0), (.6, .15), (.14, .4), (.12, 2.0), (.3, 2.47), (0, 2.47)], 18), "oak")
        candle(t, .35, 2.63, -.35, .6, .12, i)
        for k, (bx, bz, c2) in enumerate(((-.4, -.1, "gem_red"), (.0, .35, "gem_green"), (-.1, -.55, "gem_blue"))):
            t.add(lathe([(0, 0), (.17, 0), (.2, .1), (.2, .3), (.07, .45), (.07, .6), (0, .6)], 14).move(bx, 2.63, bz), c2)
            t.add(cyl(.06, h=.12, seg=10).move(bx, 3.2, bz), "oak_light")
        m.merge(t, (x + 3.3, 0, -8.0))
    # shelf with jars, drying herbs, cross banner
    for y in (5.6, 7.6):
        m.add(box([.9, .18, 8], .04).uvbox().move(X - .45, y, 1), "oak")
        for z in (-2.5, 1, 4.5):
            m.add(box([.8, .5, .2], .04).uvbox().move(X - .42, y - .33, z), "oak")
        for k in range(8):
            c = ("gem_red", "gem_green", "gem_blue", "cloth_mustard", "linen_white")[(k + int(y)) % 5]
            m.add(lathe([(0, 0), (.28, 0), (.33, .1), (.33, .6), (.2, .72), (.2, .8), (0, .8)], 16).move(X - .5, y + .1, -2.6 + k * 1.0), c)
            m.add(cyl(.22, h=.14, seg=14).move(X - .5, y + .88, -2.6 + k * 1.0), "oak_light")
    m.add(tube([(-5, 11.9, 3), (5, 11.9, 3)], .05, 6), "straw")
    for i in range(7):
        for k in range(7):
            a = k * .9
            m.add(tube([(-4.4 + 1.45 * i, 11.85, 3), (-4.4 + 1.45 * i + .22 * math.sin(a), 11.2, 3 + .22 * math.cos(a)), (-4.4 + 1.45 * i + .4 * math.sin(a), 10.6, 3 + .4 * math.cos(a))], .07, 6, taper=[.4, 1, .3]), ("leafA", "leafC", "straw")[i % 3])
    for s, c in ((1, "velvet_crimson"), (-1, "velvet_crimson")):
        b = banner(2.4, 5, "linen_white", "gold", False, s)
        b.add(box([.45, 1.7, .1], .03).move(0, -2.3, .2), "cloth_red")
        b.add(box([1.7, .45, .12], .03).move(0, -2.3, .2), "cloth_red")
        m.merge(b, (s * 5, 10.9, Z0 + .45))
    return m


mat("daylight", "#FFF3D6", unlit=True, noShadow=True)


# ---------- stone circle ----------
def circle():
    """night: a ring of standing stones round a paved disc on a grassy hilltop, in a starry dome"""
    m = Model()
    rng = random.Random(6)
    def hgt(x, z):
        d = np.hypot(x, z)
        return -.35 - .0035 * np.maximum(0, d - 12) ** 2 * .9 + .25 * np.sin(x * .3) * np.sin(z * .27) * np.clip((d - 9) / 6, 0, 1)
    V = [(0, float(hgt(0, 0)), 0)]
    rr = [3, 6, 9, 11, 13, 16, 20, 25, 31, 38, 46, 56]
    n = 48
    for r in rr:
        for i in range(n):
            a = 2 * PI * i / n
            V.append((r * math.sin(a), float(hgt(r * math.sin(a), r * math.cos(a))), r * math.cos(a)))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rr) - 1):
        for i in range(n):
            a, b, c, d = 1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n
            F += [(a, c, d), (a, d, b)]
    g = Mesh(V, F, crease=180)
    if fnormals(g.V[g.F])[:, 1].sum() < 0:
        g.flip()
    m.add(g, "grass")
    for ring, (ri, ro, k) in enumerate(((0, 2.4, 1), (2.5, 4.8, 10), (4.9, 7.4, 16))):
        for i in range(k):
            if k == 1:
                m.add(cyl(ro, h=.5, seg=32, y0=-.5).tint(.95), "castle_trim")
                continue
            a0, a1 = 2 * PI * i / k + .012, 2 * PI * (i + 1) / k - .012
            P = [(r * math.sin(a), r * math.cos(a)) for r, A in ((ri, np.linspace(a0, a1, 5)), (ro, np.linspace(a1, a0, 5))) for a in A]
            m.add(extrude(P, .5, .04).rot(90, 0, 0).move(0, -.25 - rng.uniform(0, .025), 0).tint(rng.uniform(.82, 1.05)), "castle_trim" if ring != 1 else "castle_dark")
    for i in range(9):        # standing stones; two pairs carry a lintel
        a = 2 * PI * (i + .5) / 9
        h = rng.uniform(7, 9.5)
        q = hull_box([2.3, h, 1.3], .25) if False else box([2.3, h, 1.3], .28)
        ph = rng.uniform(0, 6)
        q.warp(lambda V, ph=ph, h=h: np.stack([V[:, 0] * (1 - .16 * (V[:, 1] / h + .5)) + .12 * np.sin(V[:, 1] * 1.3 + ph), V[:, 1], V[:, 2] * (1 - .1 * (V[:, 1] / h + .5)) + .09 * np.sin(V[:, 1] * 1.7 + ph + V[:, 0])], 1))
        m.add(q.move(0, h / 2 - .9, 10.2).rot(0, math.degrees(a), 0), "rock")
        m.add(torus(.42, .07, 20, 8).rot(90, 0, 0).scale(1, 1.25, 1).move(0, 4.3, -.64).rot(0, 0, 0).move(0, 0, 10.2).rot(0, math.degrees(a), 0), "rune")
        m.add(box([.1, 1.9, .1], .02).move(0, 4.3, 10.2 - .67).rot(0, math.degrees(a), 0), "rune")
    for i in range(26):
        a, d = rng.uniform(0, 6.28), rng.uniform(13, 34)
        m.add(blob(rng.uniform(.3, .9), i, .6, 10, 7).move(d * math.sin(a), float(hgt(d * math.sin(a), d * math.cos(a))), d * math.cos(a)), "rock")
    for i in range(34):
        a, d = 2 * PI * i / 34 + rng.uniform(-.08, .08), rng.uniform(29, 46)
        t = tree(i % 5, rng.uniform(15, 24), "pine")
        m.merge(t, (d * math.sin(a), float(hgt(d * math.sin(a), d * math.cos(a))) - .4, d * math.cos(a)), math.degrees(a))
    dome = sphere(70, seg=48, rings=24).flip()
    dome.tint(f=lambda T: .35 + .9 * np.clip(1 - T[..., 1] / 55, 0, 1))
    m.add(dome, "night")
    for i in range(420):
        y = rng.uniform(.04, .98)
        a = rng.uniform(0, 6.28)
        r = math.sqrt(1 - y * y)
        s = rng.choice((.10, .13, .13, .2, .28))
        m.add(sphere(s, seg=4, rings=2).move(68 * r * math.sin(a), 68 * y, 68 * r * math.cos(a)), "star")
    m.add(sphere(5, 5, .6, 32, 16).move(0, 0, -66).rot(28, 28, 0), "moon")
    return m


mat("night", "#2A3C86", unlit=True, noShadow=True)
mat("star", "#FFFFFF", unlit=True, noShadow=True)
mat("moon", "#FFF6D8", unlit=True, glow=True, noShadow=True)
mat("rune", "#59E0FF", unlit=True, glow=True, noShadow=True)
mat("spirit", "#2FA8E8", flat=.55, noShadow=True)
mat("spirit_light", "#A8EBFF", flat=.5, noShadow=True)


def magic_circle(R=5.6):
    """flat glowing circle lying on the floor at y 0 (rings, a seven-pointed star, runes)"""
    m = Model()
    def ring(r, w, y):
        m.add(lathe([(r - w, y), (r + w, y), (r + w, y + .03), (r - w, y + .03)], 72), "rune")
    for r, w in ((R, .10), (R - .9, .05), (R * .42, .06)):
        ring(r, w, .04)
    P = [(math.sin(2 * PI * i * 3 / 7) * (R - .95), math.cos(2 * PI * i * 3 / 7) * (R - .95)) for i in range(8)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        m.add(box([.07, .024, L]).rot(0, math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])), 0).move((p[0] + q[0]) / 2, .085 + .026 * i, (p[1] + q[1]) / 2), "rune")
    rng = random.Random(5)
    for i in range(21):
        a = 360 * i / 21
        g = Model()
        for k in range(3):
            g.add(box([.06, .03, rng.uniform(.25, .5)]).rot(0, rng.choice((0, 45, 90, -45)), 0).move(rng.uniform(-.12, .12), .055 + .032 * k, rng.uniform(-.14, .14)), "rune")
        m.merge(moved(g, 0, 0, R - .47), ry=a)
    return m


def fox():
    """spirit fox, sitting, front +z; about 3.4 tall with the ears"""
    m = Model()
    body = [[(r * math.cos(t) * .92, y + .0, z + r * math.sin(t)) for t in [2 * PI * i / 20 for i in range(20)]] for y, r, z in ((.05, .55, -.10), (.3, .85, -.12), (.8, .82, -.08), (1.3, .62, .05), (1.75, .45, .18), (2.05, .32, .24))]
    m.add(fix_out(loft(body, crease=180)), "spirit")
    head = sphere(.56, .46, .50, 22, 16)
    head.V[:, 2] += np.where(head.V[:, 2] > 0, .55 * np.clip(head.V[:, 2] / .5, 0, 1) ** 2.2 * np.exp(-(head.V[:, 1] / .3) ** 2) * np.exp(-(head.V[:, 0] / .28) ** 2), 0)
    m.add(head.move(0, 2.3, .34), "spirit")
    m.add(sphere(.075, .06, .06, 12, 8).move(0, 2.33, 1.35), "black_plain")
    for s in (1, -1):
        m.add(lathe([(0, 0), (.24, .02), (.15, .42), (0, .78)], 12).scale(1, 1, .5).rot(-8, 0, -s * 16).move(s * .33, 2.60, .28), "spirit")
        m.add(lathe([(0, 0), (.13, .02), (.08, .3), (0, .55)], 10).scale(1, 1, .4).rot(-8, 0, -s * 16).move(s * .325, 2.66, .385), "spirit_light")
        m.add(tube([(s * .15, 2.44, .85), (s * .25, 2.48, .79), (s * .36, 2.43, .68)], .03, 6), "black_plain")     # happy shut eyes
        m.add(tube([(s * .30, 1.5, .35), (s * .30, .8, .62), (s * .30, .15, .68)], .19, 12, taper=[1, .85, .8]), "spirit")
        m.add(sphere(.21, .13, .30, 14, 8).move(s * .30, .13, .78), "spirit_light")
        m.add(sphere(.42, .55, .55, 16, 12).move(s * .48, .55, -.12), "spirit")
    m.add(sphere(.34, .55, .22, 16, 12).move(0, 1.55, .46), "spirit_light")
    for k, a in enumerate((-46, -15, 16, 47)):          # four tails
        P = [(0, .35, -.6), (0, .9, -1.35), (0, 1.9, -1.75), (0, 2.9, -1.55), (0, 3.6, -1.15)]
        t_ = np.linspace(0, 1, 17)
        P = [tuple(np.interp(t, np.linspace(0, 1, 5), [p[c] for p in P]) for c in range(3)) for t in t_]
        for _ in range(3):
            P = [P[0]] + [tuple((P[i - 1][c] + 2 * P[i][c] + P[i + 1][c]) / 4 for c in range(3)) for i in range(1, 16)] + [P[16]]
        m.add(tube(P, .34, 16, taper=[.35 + .85 * math.sin(PI * min(1, t * .80 + .05)) if t < .8 else 1.05 * ((1 - t) / .2) ** .6 + .02 for t in t_]).move(0, -.35, .5).rot(0, 0, 0).rot(0, 0, a * .55).rot(0, a * .5, 0).move(0, .35, -.5), "spirit" if k % 2 else "spirit_light")
    return m


# ---------- small props ----------
def icons():
    """the four classes in gold: sword (warrior), flame (mage), cross (healer), paw (summoner)"""
    o = {}
    def coin(f):
        m = Model()
        m.add(torus(1.0, .09, 48, 10).rot(90, 0, 0), "gold")
        m.add(cyl(.98, h=.10, seg=48).rot(90, 0, 0).move(0, 0, -.05), "velvet_blue")
        for s in (1, -1):
            q = Model()
            f(q)
            m.merge(moved(q, 0, 0, .09), ry=0 if s > 0 else 180)
        return m
    def sword(m):
        for q in (extrude([(-.09, -.15), (-.09, .62), (0, .78), (.09, .62), (.09, -.15)], .09, .03), extrude([(-.3, -.26), (.3, -.26), (.3, -.14), (-.3, -.14)], .12, .03),
                  extrude([(-.05, -.6), (.05, -.6), (.05, -.25), (-.05, -.25)], .08, .02), sphere(.09, .09, .06, 12, 8).move(0, -.66, 0)):
            m.add(q.rot(0, 0, -35), "gold")
    def flame_(m):
        P = [(0, -.68), (.36, -.5), (.48, -.12), (.34, .2), (.24, .02), (.16, .42), (-.06, .78), (-.1, .36), (-.3, .1), (-.34, .3), (-.48, -.12), (-.36, -.5)]
        m.add(extrude(P, .1, .035), "gold")
        m.add(extrude([(0, -.58), (.2, -.42), (.18, -.15), (0, .18), (-.16, -.12), (-.2, -.42)], .1, .02).move(0, 0, .04), "flame")
    def cross(m):
        m.add(extrude([(-.18, -.62), (.18, -.62), (.18, -.18), (.62, -.18), (.62, .18), (.18, .18), (.18, .62), (-.18, .62), (-.18, .18), (-.62, .18), (-.62, -.18), (-.18, -.18)], .1, .035), "gold")
    def paw_(m):
        m.add(sphere(.36, .28, .07, 20, 12).move(0, -.24, 0), "gold")
        for x, y in ((-.46, .06), (-.17, .33), (.17, .33), (.46, .06)):
            m.add(sphere(.14, .19, .06, 14, 10).move(x, y, 0), "gold")
    for n, f in (("sword", sword), ("flame", flame_), ("cross", cross), ("paw", paw_)):
        o["icon_" + n] = coin(f)
    return o


def boot_prop():
    """one leather boot, upside down in a fist: origin where it is held (the heel), sole up"""
    from tools.clothkit import boot
    m = Model()
    for q, mt in boot_parts():
        m.add(q, mt)
    return m


def boot_parts():
    sole = [(-.42, -.45), (.42, -.45), (.46, .0), (.44, .62), (.25, .95), (-.25, .95), (-.44, .62), (-.46, .0)]
    yield extrude(sole, .18, .04).rot(90, 0, 0).move(0, .09, 0), "leather_dark"
    R = [[(x * math.cos(t), y + (.06 * math.sin(t)), z + d * math.sin(t)) for t in [2 * PI * i / 24 for i in range(24)]] for y, x, d, z in ((.18, .44, .70, .24), (.45, .44, .66, .2), (.72, .41, .5, .04), (1.0, .40, .42, -.04), (1.7, .43, .44, -.04), (1.95, .46, .47, -.04))]
    yield fix_out(loft(R, crease=60, caps=False)), "leather_brown"
    yield lathe([(.47, 1.80), (.54, 1.82), (.54, 2.08), (.38, 2.08), (.38, 1.2)], 24).move(0, 0, -.04), "leather_dark"
    yield torus(.44, .05, 24, 6).move(0, 1.1, -.04), "leather_dark"


def eye_slit():
    """two glowing amber eyes peeping out of a dark fold of cloth, for Rook's scarf: origin between the eyes, front +z"""
    m = Model()
    m.add(sphere(.46, .15, .05, 28, 12), "black_flat")
    for s in (1, -1):
        m.add(sphere(.125, .10, .05, 18, 12).move(s * .19, 0, .035), "amber")
        m.add(sphere(.028, .085, .03, 10, 8).move(s * .19, 0, .075), "black_flat")
    return m


mat("amber", "#FFB321", unlit=True, noShadow=True)


def droplet():
    m = Model()
    m.add(lathe([(0, -.16), (.13, -.1), (.16, .02), (.09, .16), (0, .34)], 14), "slime")
    return m


mat("slime", "#62E06A", flat=.4, spec=.6)


def brow():
    m = Model()
    m.add(tube([(-.16, 0, 0), (0, .05, .02), (.16, 0, 0)], .05, 8, taper=[.5, 1, .4]), "hair_copper")
    return m


def bandage():
    """a bandage round the head (neck joint: head centre at y .6), crossed over the brow, with a knot and a plaster"""
    m = Model()
    for a, y, t in ((9, .93, .0), (-8, .96, .012), (3, 1.03, .024)):
        R = .615 + t
        k = lathe([(R - .03, -.085), (R + .035, -.085), (R + .035, .085), (R - .03, .085)], 36)
        m.add(k.rot(a * .5, 0, a).scale(1.0, 1, 1.0).move(0, y - .0, 0), "linen_white")
    for s in (1, -1):
        m.add(sphere(.10, .05, .14, 10, 8).rot(0, 40 * s, 25 * s).move(.64, .95, -.12 * s), "linen_white")
    return m


def armband():
    """bandage round an arm (shoulder joint: arm hangs down -y)"""
    m = Model()
    for i in range(5):
        y = -.55 - .17 * i
        q = box([1.16 + .02 * (i % 2), .20, 1.16 + .02 * (i % 2)], .06).rot(3 * (-1) ** i, 0, 4 * (-1) ** i)
        m.add(q.move(0, y, 0), "linen_white")
    return m


def puff():
    """a slimy sneeze: a burst of green drops, centre at the origin, mostly toward +z"""
    m = Model()
    rng = random.Random(4)
    for i in range(46):
        d = np.array([rng.gauss(0, .55), rng.gauss(.12, .4), abs(rng.gauss(.7, .4))])
        d = d / np.linalg.norm(d) * rng.uniform(.6, 2.3)
        r = rng.uniform(.035, .11)
        m.add(sphere(r, r, r * 1.5, 10, 8).rot(math.degrees(-math.asin(d[1] / np.linalg.norm(d))), math.degrees(math.atan2(d[0], d[2])), 0).move(*d), "slime")
    return m


def drips():
    """slime on a face (neck joint)"""
    m = Model()
    for x, y, r in ((-.22, .82, .09), (.20, .62, .11), (.02, .98, .07), (-.06, .40, .08), (.33, .88, .06)):
        z = math.sqrt(max(.01, .60 ** 2 - x * x))
        m.add(sphere(r, r * .9, .05, 12, 8).rot(0, math.degrees(math.asin(x / .62)), 0).move(x, y, z), "slime")
        m.add(tube([(x, y, z), (x, y - r * 1.5, z + .015), (x, y - r * 2.6, z + .01)], r * .45, 8, taper=[1, .7, .95]), "slime")
    return m


def blaze(h=5.5):
    """a big fire, base at y 0"""
    m = Model()
    rng = random.Random(3)
    for i in range(15):
        a, d = rng.uniform(0, 6.28), rng.uniform(0, 1.15)
        k = rng.uniform(.5, 1) * (1.25 - d * .5)
        flame(m, d * math.sin(a), rng.uniform(0, .25), d * math.cos(a) * .8, h * k * 1.1, i)
    return m


def fireball():
    """flies toward +x: a round hot head with tongues of fire streaming back"""
    m = Model()
    m.add(sphere(.50, seg=22, rings=16), "flame")
    m.add(sphere(.34, seg=18, rings=12).move(.26, 0, 0), "flame_core")
    rng = random.Random(6)
    for i in range(14):
        q = Model()
        h = rng.uniform(1.0, 2.1)
        flame(q, 0, 0, 0, h, i)
        R = rotm(0, 0, 90 + rng.uniform(-16, 16))          # up -> back
        a = rng.uniform(0, 6.28)
        r = rng.uniform(.05, .34)
        for k, L in q.parts.items():
            for T, N, uv, C in L:
                m.parts.setdefault(k, []).append((T @ R.T + [.15, r * math.sin(a), r * math.cos(a)], N @ R.T, uv, C))
    return m


def smoke(seed=1):
    m = Model()
    for i in range(6):
        a = i * 1.1
        m.add(blob(.34 + .12 * (i % 3), seed + i, .9, 12, 8).move(.42 * math.sin(a), .25 * (i % 3), .42 * math.cos(a)), "smoke")
    return m


def eyes_dark(slot=True):
    """an Assassin: nothing but two white eyes"""
    m = Model()
    for s in (1, -1):
        m.add(sphere(.15, .17, .05, 18, 12).move(s * .24, 0, 0), "eye_lit")
        m.add(sphere(.07, .09, .03, 12, 8).move(s * .24, -.01, .04), "black_flat")
        m.add(box([.36, .13, .07], .02).rot(0, 0, s * 14).move(s * .25, .17, .03), "black_flat")
    return m


def dusk_dome():
    m = Model()
    d = sphere(165, seg=48, rings=32).flip()
    def c(T):
        h = np.clip(T[..., 1] / 165, 0, 1)
        stops = ((0, (1.0, .62, .32)), (.12, (1.0, .46, .38)), (.35, (.52, .30, .55)), (1, (.13, .14, .38)))
        return np.stack([np.interp(h, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    d.col = c(d.V[d.F])
    m.add(d, "white_flat")
    return m


mat("eye_lit", "#FFFFFF", unlit=True, noShadow=True)
mat("smoke", "#8C8682", flat=.3, noShadow=True)
PARTS = {"critter_free": lambda: critter(False), "bandage": bandage, "armband": armband, "puff": puff, "drips": drips, "blaze": blaze, "fireball": fireball, "smoke": smoke, "eyes_dark": eyes_dark, "dusk_dome": dusk_dome, "dungeon": dungeon, "cell_door": cell_door, "paw": paw, "critter": critter, "dummy": dummy, "yard": yard, "infirmary": infirmary, "circle": circle, "magic_circle": magic_circle, "fox": fox,
         "boot": boot_prop, "eye_slit": eye_slit, "droplet": droplet, "brow": brow, **{"icon_" + k: (lambda k=k: icons()["icon_" + k]) for k in ("sword", "flame", "cross", "paw")}}
BIG = ("dungeon", "yard", "infirmary", "circle")

if __name__ == "__main__":
    for k in sys.argv[1:] or PARTS:
        m = PARTS[k]()
        zfight(m, name=k, limit=8, area=.01 if k in BIG else .003)
        m.save(OUT + ("sets/" if k in BIG else "props/") + k + ".glb")
        print(k, m.tris(), "triangles")
