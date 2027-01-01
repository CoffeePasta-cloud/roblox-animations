"""The throne hall of Aldermoor. Nave x -12..12, aisles to x +-20, z -40 (crystal) .. 40 (doors), floor at y 0, king's dais at z -18.
.venv/bin/python sets/medieval/hall.py"""
from sets.medieval.parts import *

Z0, Z1, BAY, NX, AX, H1, H2 = -40, 40, 10, 12.5, 20.5, 17, 30     # bays of 10 from z -30
BAYS = [(-30 + 10 * i, -20 + 10 * i) for i in range(-1, 7)]


def wall_bay(m):
    """nave arcade: pointed arch between two pillars and a window above, for one bay centred at the origin, facing +z, 10 wide"""
    a = arch(7.0, 15.6, 10)
    P = [(-5, 0), (-5, H2 - 2)] + [(5, H2 - 2), (5, 0)] + a[::-1]
    P = [(-5, 11.0), (-3.5, 11.0)] + [p for p in a if p[1] > 11.0] + [(3.5, 11.0), (5, 11.0), (5, H2 - 1), (-5, H2 - 1)]
    win = [(x, y + 19) for x, y in arch(3.6, 7.6, 8)]
    m.add(extrude(P, 1.3, 0, holes=[win]), "castle")
    m.add(moulding(7.0, 15.6, .42, 1.75, 11.0), "castle_trim")
    fr = frame_arch(3.6, 7.6, .32, 1.62, n=8)
    m.add(fr.move(0, 19, 0), "castle_trim")
    m.add(box([4.6, .35, 1.9], .08).move(0, 18.85, 0), "castle_trim")
    m.add(uvplane(3.6, 7.6, 0, arch(3.6, 7.6, 8)).move(0, 19, .05), "glass_a")
    m.add(box([.14, 7.3, .3], .03).move(0, 22.6, .05), "castle_trim")
    m.add(box([10, .5, 1.9], .12).move(0, 17.1, 0), "castle_trim")       # string course
    m.add(box([10, .28, 1.6], .08).move(0, 16.75, 0), "castle_dark")


def moulding(w, h, t, d, ymin):
    """the part of an arch moulding above ymin"""
    o, i = arch(w + 2 * t, h + t, 10), arch(w - .14, h - .07, 10)
    o, i = [p for p in o if p[1] > ymin], [p for p in i if p[1] > ymin]
    return extrude([(-w / 2 - t, ymin)] + o + [(w / 2 + t, ymin), (w / 2 - .07, ymin)] + i[::-1] + [(-w / 2 + .07, ymin)], d, .07)


def aisle_bay(m, glass):
    """outer wall: tall lancet window, panelling below; facing +z"""
    win = [(x, y + 4.6) for x, y in arch(4.4, 10.4, 8)]
    m.add(extrude([(-5, 0), (5, 0), (5, 17.5), (-5, 17.5)], 1.2, 0, holes=[win]), "castle")
    m.add(frame_arch(4.4, 10.4, .38, 1.55, n=8).move(0, 4.6, 0), "castle_trim")
    m.add(box([5.6, .45, 1.9], .1).move(0, 4.4, 0), "castle_trim")
    m.add(uvplane(4.4, 10.4, 0, arch(4.4, 10.4, 8)).move(0, 4.6, 0), glass)
    m.add(box([.16, 9.9, .34], .03).move(0, 9.5, .02), "castle_trim")
    for y in (7.6, 10.6):
        m.add(box([4.4, .14, .28], .03).move(0, y, .02), "castle_trim")
    m.add(box([10, .7, .5], .1).move(0, .35, .75), "castle_dark")       # plinth and panels
    for x in (-3.4, 0, 3.4):
        m.add(extrude([(-1.45, 0), (1.45, 0), (1.45, 2.8), (-1.45, 2.8)], .22, .05, holes=[[(-1.1, .35), (1.1, .35), (1.1, 2.45), (-1.1, 2.45)]]).move(x, .85, .62), "oak")
        m.add(box([2.2, 2.1, .08]).uvbox().move(x, 2.25, .62), "darkwood")
    m.add(box([10, .22, .42], .06).move(0, 3.78, .66), "oak")


def vault_bay(m):
    """pointed barrel vault over the nave with ribs; spans x, runs 10 along z"""
    R = 16.5
    c = R - NX
    top = math.sqrt(R * R - c * c)
    def f(u, v):        # u across, v along
        s = -1 if u < .5 else 1
        t = abs(u - .5) * 2
        a = math.acos(c / R) * (1 - t)
        return (s * (R * math.cos(a) - c), H2 - 2.0 + R * math.sin(a), -5 + 10 * v)
    for s in (0, 1):
        g = grid(f, 12, 2, u=(0, .5) if s == 0 else (.5, 1))
        T = g.V[g.F]
        n = fnormals(T)
        if n[:, 1].sum() > 0:
            g.flip()
        m.add(g, "vault")
    A = [math.acos(c / R) * k / 14 for k in range(15)]
    P = [(-(R * math.cos(a) - c), H2 - 2 + R * math.sin(a), 0) for a in A]
    rib = [(x, y - .0, 0) for x, y, _ in P] + [(-x, y, 0) for x, y, _ in P[-2::-1]]
    sec = [(-.38, -.45), (.38, -.45), (.5, .2), (.5, .5), (-.5, .5), (-.5, .2)]
    m.add(sweep(sec, [(x * .985, y * .997, z) for x, y, z in rib], up=(0, 0, 1), crease=25), "castle_trim")
    for dz in (-5,):
        for s in (1, -1):           # diagonal ribs, rising from the corners to the boss
            Q_ = []
            for k in range(25):
                t = k / 24
                x = -NX + 2 * NX * t
                a = math.acos(min(1, (abs(x) + c) / R))
                Q_.append((x * .99, H2 - 2 + R * math.sin(a) - .08, s * 5 * (2 * t - 1) * .999))
            m.add(tube(Q_, .22, 8), "castle_trim")
    m.add(sphere(.75, .45, .75, 16, 10).move(0, H2 - 2 + top - .25, 0), "gold")


def throne():
    """front +z, seat top at y 2.5"""
    m = Model()
    m.add(box([5.4, .5, 4.6], .1).move(0, .25, 0), "marble_dark")
    m.add(box([4.6, 1.5, 3.6], .1).move(0, 1.25, -.1), "gold_dark")
    for x in (-1.4, 0, 1.4):
        m.add(box([1.05, .95, .1], .03).move(x, 1.25, 1.72), "velvet_blue")
        m.add(gem_(.2, .14).move(x, 1.25, 1.77), "gem_red")
    m.add(box([3.3, .55, 3.2], .2).move(0, 2.2, .1), "velvet_crimson")
    for s in (1, -1):
        m.add(box([.75, 2.1, 3.3], .12).move(s * 2.05, 2.85, -.1), "gold")
        m.add(box([.6, .22, 2.8], .08).move(s * 2.05, 3.98, 0), "velvet_crimson")
        m.add(sphere(.42, seg=18, rings=12).move(s * 2.05, 4.02, 1.55), "gold")
        m.add(lathe([(0, 0), (.42, 0), (.42, .2), (.26, .4), (.26, 2.4), (.38, 2.6), (.38, 2.8), (0, 2.8)], 18).move(s * 2.05, .47, 1.62), "gold")
        m.add(lathe([(0, 0), (.38, 0), (.38, .25), (.27, .5), (.25, 6.4), (.4, 6.7), (.4, 6.9), (.16, 7.2), (.12, 7.5), (0, 7.5)], 18).move(s * 2.25, 2.0, -1.65), "gold")
        m.add(sphere(.4, seg=18, rings=12).move(s * 2.25, 9.75, -1.65), "gem_blue")
    back = [(-1.95, 0), (1.95, 0), (1.95, 5.2), (1.4, 6.6), (.7, 7.1), (0, 8.1), (-.7, 7.1), (-1.4, 6.6), (-1.95, 5.2)]
    m.add(extrude(back, .5, .1).move(0, 2.1, -1.65), "gold")
    m.add(extrude([(x * .76, .6 + y * .78) for x, y in back], .2, .08).move(0, 2.0, -1.36), "velvet_crimson")
    for i in range(4):
        for j in range(3):
            m.add(sphere(.09, seg=10, rings=6).move(-.9 + j * .9, 3.5 + i * 1.05, -1.25), "gold")
    from characters.medieval import crest
    for q, mt in crest(1.7):
        m.add(q.move(0, 8.1, -1.2), mt)
    for i in range(9):
        a = math.radians(-80 + 20 * i)
        m.add(extrude([(-.16, 0), (.16, 0), (0, 1.5 if i % 2 else 1.1)], .14, .05).rot(0, 0, -math.degrees(a)).move(1.55 * math.sin(a), 8.4 + 1.3 * math.cos(a), -1.75), "gold")
    return m


def hall():
    m = Model()
    rng = random.Random(1)
    # floor: marble slabs with real gaps
    m.add(box([2 * AX + 2, .5, Z1 - Z0 + 2]).move(0, -.33, (Z0 + Z1) / 2), "grout")
    s = 2.5
    nx, nz = int(2 * 20 / s), int((Z1 - Z0) / s)
    for i in range(nx):
        for j in range(nz):
            x, z = -20 + s * (i + .5), Z0 + s * (j + .5)
            m.add(box([s - .06, .2, s - .06], .03).uvbox().move(x, -.1, z).tint(lo=.93, hi=1.04), "marble" if (i + j) % 2 else "marble_dark")
    for side in (1, -1):
        for k, (za, zb) in enumerate(BAYS):
            w = Model()
            wall_bay(w)
            m.merge(w, (side * NX, 0, (za + zb) / 2), -90 * side)
            w = Model()
            aisle_bay(w, ("glass_a", "glass_b", "glass_c")[(k + (side > 0)) % 3])
            m.merge(w, (side * AX, 0, (za + zb) / 2), -90 * side)
        for i in range(-1, 8):
            z = -30 + 10 * i
            pillar(m, side * NX, z, 12.0, 1.05)
            m.add(box([.9, 17.4, 1.3], .1).move(side * (AX - .95), 8.7, z + (.35 if i == -1 else -.35 if i == 7 else 0)), "castle_trim")     # wall shafts
            m.add(box([8.2, .9, .8], .08).move(side * (NX + AX) / 2, 17.0, z + (.5 if i == -1 else -.5 if i == 7 else 0)), "darkwood")
            m.add(lathe([(0, 0), (.1, .1), (.55, 1.0), (.75, 1.3), (.75, 1.5), (0, 1.5)], 16).move(side * (NX - .75), 16.0 + 10.2, z), "castle_trim")    # corbel
            m.add(cyl(.34, h=9.2, seg=14, y0=17.3, caps=False).move(side * (NX - .72), 0, z), "castle_trim")
        m.add(box([8.3, .5, 81.5]).uvbox().move(side * (NX + AX) / 2, 17.72, 0), "planks")
    for za, zb in BAYS:
        v = Model()
        vault_bay(v)
        m.merge(v, (0, 0, (za + zb) / 2))
    # entrance wall (+z): doors, rose window
    def gable(z, ry, holes, mt="castle"):
        P = [(-AX - .6, 0), (AX + .6, 0), (AX + .6, 46), (-AX - .6, 46)]
        return extrude(P, 1.5, 0, holes=holes).rot(0, ry, 0).move(0, 0, z)
    rw = [(6.2 * math.cos(2 * PI * i / 40), 23.5 + 6.2 * math.sin(2 * PI * i / 40)) for i in range(40)]
    m.add(gable(Z1 + .6, 180, [[(x, y) for x, y in arch(8, 12.5, 10, y0=.001)], rw]), "castle")
    e = Model()
    e.add(uvplane(12.4, 12.4, 0, [(x, y - 17.3) for x, y in rw]).move(0, 17.3, 0), "glass_rose")
    e.add(torus(6.3, .42, 56, 10).rot(90, 0, 0).move(0, 23.5, .7), "castle_trim")
    e.add(torus(6.95, .2, 56, 8).rot(90, 0, 0).move(0, 23.5, .78), "gold")
    for i in range(12):
        e.add(box([.2, 3.6, .3], .05).move(0, 4.2, .15).rot(0, 0, 30 * i).move(0, 23.5, 0), "castle_trim")
    e.add(torus(2.0, .2, 36, 8).rot(90, 0, 0).move(0, 23.5, .2), "castle_trim")
    e.add(frame_arch(8, 12.5, .8, 2.3, bevel=.12), "castle_trim")
    e.add(frame_arch(9.6, 13.3, .4, 1.9, bevel=.1), "castle_dark")
    door(e, 8, 12.5)
    m.merge(e, (0, 0, Z1 + .6), 180)
    # crystal wall (-z): three lancets
    hl = [[(x + dx, y + 7) for x, y in arch(4.6, h, 8)] for dx, h in ((-7, 15), (0, 20), (7, 15))]
    m.add(gable(Z0 - .6, 0, hl), "castle")
    for (dx, h), g in zip(((-7, 15), (0, 20), (7, 15)), ("glass_b", "glass_a", "glass_c")):
        m.add(uvplane(4.6, h, 0, arch(4.6, h, 8)).move(dx, 7, Z0 - .6), g)
        m.add(frame_arch(4.6, h, .45, 2.0, n=8).move(dx, 7, Z0 - .6), "castle_trim")
        m.add(box([.18, h - .6, .3], .03).move(dx, 7 + h / 2 - .3, Z0 - .5), "castle_trim")
        for y in np.arange(4, h - 3, 4):
            m.add(box([4.6, .16, .26], .03).move(dx, 7 + y, Z0 - .5), "castle_trim")
        m.add(box([5.9, .5, 2.4], .12).move(dx, 6.8, Z0 - .6), "castle_trim")
    m.add(box([2 * AX, .8, .6], .1).move(0, .4, Z0 + .1), "castle_dark")
    # carpet
    L = 50.0
    m.add(ribbon(5.0, Z1 - 1.6, -11.5, .05, .10), "carpet")
    # dais: three steps
    for i, (w, d) in enumerate(((20, 11.5), (17.5, 10), (15, 8.5))):
        m.add(box([w, .62, d], .05).move(0, .30 + i * .6, -17.5 - (11.5 - d) * .25), "marble")
        m.add(box([w + .08, .12, d + .08], .03).move(0, .50 + i * .6, -17.5 - (11.5 - d) * .25), "gold")
    zf = [-17.5 - (11.5 - d) * .25 + d / 2 for d in (11.5, 10, 8.5)]
    # carpet up the steps
    pts = [(-11.5, .10), (zf[0] + .12, .10), (zf[0] + .12, .71), (zf[1] + .12, .71), (zf[1] + .12, 1.31), (zf[2] + .12, 1.31), (zf[2] + .12, 1.91), (-16.6, 1.91)]
    V, F, uv, l = [], [], [], 0
    for (za, ya), (zb, yb) in zip(pts, pts[1:]):
        o, d = len(V), math.hypot(zb - za, yb - ya)
        V += [(-2.5, ya, za), (2.5, ya, za), (2.5, yb, zb), (-2.5, yb, zb)]
        F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        uv += [[(0, l), (1, l), (1, l + d / 5)], [(0, l), (1, l + d / 5), (0, l + d / 5)]]
        l += d / 5
    m.add(Mesh(V, F, np.array(uv), 20), "carpet")
    m.merge(throne(), (0, 1.8, -18.6))
    for x in (-5.6, 5.6):
        m.merge(candelabra(), (x, 1.8, -17.6))
    # canopy of cloth behind the throne
    for s_ in (1, -1):
        m.add(sheet(lambda u, v: (s_ * (5.0 + 2.2 * u - .9 * math.sin(PI * min(1, v * 1.45)) * (1 - u) * 0 + (2.1 * (1 - v) ** 2) * (u - 1)), 24 - 22 * v, -22.3 + .28 * math.sin(u * 22) * (.4 + .6 * v)), 40, 10, .12), "velvet_blue")
        m.add(sheet(lambda u, v: (s_ * (5.0 - (2.1 * (1 - v) ** 2) + .32 * (u - .5)), 24 - 22 * v, -22.3 + .28 * math.sin((.07 * (u - .5)) * 22) * (.4 + .6 * v)), 3, 10, .2), "gold")
    m.add(tube([(-7.2, 24.1, -22.3), (7.2, 24.1, -22.3)], .18, 10), "gold")
    for x in (-7.3, 7.3):
        m.add(sphere(.4, seg=16, rings=10).move(x, 24.1, -22.3), "gold")
        m.add(tube([(x * .96, 24.1, -22.3), (x * .96, 42, -22.3)], .07, 6), "iron")
    # banners on the pillars
    for side in (1, -1):
        for i in range(1, 8):
            b = banner(2.3, 6.6, "velvet_blue" if i % 2 else "velvet_crimson", seed=i + side)
            m.merge(b, (side * (NX - 1.95), 25.4, -30 + 10 * i - 0), -90 * side)
        for i in (2, 3, 4, 5, 6):
            m.merge(candelabra(5.0), (side * 8.9, 0, -30 + 10 * i - 5 + 0))
    return m


def ribbon(w, z0, z1, y0, y1):
    """carpet slab from z0 to z1 (going -z) with the picture running along it"""
    L = abs(z1 - z0)
    V = [(-w / 2, y1, z0), (w / 2, y1, z0), (w / 2, y1, z1), (-w / 2, y1, z1)]
    top = Mesh(V, [(0, 1, 2), (0, 2, 3)], np.array([[(0, 0), (1, 0), (1, L / w)], [(0, 0), (1, L / w), (0, L / w)]]), 10)
    return top


def door(e, w, h):
    """two oak leaves with iron straps and ring handles in an arched opening; front +z"""
    A = arch(w, h, 10)
    for s in (1, -1):
        half = [p for p in A if p[0] * s > .001]
        half = ([(s * .04, .05), (s * w / 2, .05)] + (half if s > 0 else half)[::1][::(1 if s < 0 else -1)][1:] + [(s * .04, h - .05)])
        half = [(x * .995, min(y, h)) for x, y in half]
        e.add(extrude(half, .5, .04).uvbox(), "planks")
        for y in (1.6, 4.9, 8.2):
            e.add(box([w / 2 - .5, .42, .12], .04).move(s * (w / 4 + .12), y, .31), "iron")
            for k in range(5):
                e.add(sphere(.11, .11, .07, 10, 6).move(s * (.7 + k * .7), y, .38), "steel_dark")
            e.add(extrude([(0, -.5), (.55, 0), (0, .5), (-.3, 0)], .11, .03).scale(-s, 1, 1).move(s * .55, y, .33), "iron")
        e.add(torus(.42, .07, 24, 8).rot(90, 0, 0).move(s * .75, 3.4, .42), "iron")
        e.add(sphere(.16, seg=12, rings=8).move(s * .75, 3.84, .36), "iron")


def light_beams():
    """soft shafts of light falling from the windows on the +x side: additive, fading to black at every edge"""
    m = Model()
    for i, (za, zb) in enumerate(BAYS):
        z = (za + zb) / 2
        for k, tw in enumerate((-.35, .35)):
            g = grid(lambda u, v: (NX - .8 - 20.0 * u - (v - .5) * (2.6 + 1.6 * u), 23.8 - 23.6 * u + (v - .5) * (2.4 + .0 * u), z + tw * 2.2 + 3.0 * u), 12, 10)
            P = g.V
            n = 11
            U, W = np.repeat(np.linspace(0, 1, 13), n), np.tile(np.linspace(0, 1, n), 13)
            b = np.sin(PI * W) ** 1.6 * (1 - U) ** .8 * np.minimum(1, U * 12 + .4) * (.5 + .2 * math.sin(i * 2.1))
            g.col = np.repeat(b[g.F][..., None], 3, 2)
            m.add(g, "beam")
    return m


if __name__ == "__main__":
    import time
    t = time.time()
    m = hall()
    print("triangles", m.tris(), round(time.time() - t, 1), "s")
    m.save(OUT + "sets/hall.glb")
    light_beams().save(OUT + "sets/hall_beams.glb")
    throne().save(OUT + "props/throne.glb")
    if "--z" in sys.argv:
        zfight(m, name="hall", area=.01, limit=30)
    print(round(time.time() - t, 1), "s", os.path.getsize("assets/medieval/sets/hall.glb") / 1e6, "MB")
