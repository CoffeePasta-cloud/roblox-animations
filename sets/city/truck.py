"""The delivery lorry, in pieces that can come off: assets/city/truck_<part>.glb. All parts share one origin (middle of the lorry, on the road), front = +z.
python -m sets.city.truck writes them. PARTS: name -> centre of the piece (studs, lorry axes), so a simulation can turn it about its own middle."""
from sets.city.mats import *

PARTS = {}


def save(name, m, loose=False):
    lo, hi = m.bounds()
    c = (lo + hi) / 2 if loose else np.zeros(3)
    m.save(f"assets/city/truck_{name}.glb", pivot=c)
    PARTS[name] = dict(c=[round(float(v), 4) for v in c], h=[round(float(v), 4) for v in (hi - lo) / 2])
    return m


def prism(P, w, b=.06, L=.55):
    """side outline [(z, y), ...] pushed out over the width w (x), finely cut so it dents"""
    return fine(extrude(P, w, b).uvbox(), L).basis([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]) if False else fine(Mesh(*(lambda m: (np.stack([m.V[:, 2], m.V[:, 1], m.V[:, 0]], 1), m.F[:, ::-1]))(extrude(P, w, b)), None, 30), L)


def wheel(r=1.38, w=.95):
    """a tyre with a rim, turning round x, centred on the origin"""
    m = Model()
    tyre = lathe([(r * .62, -w / 2), (r * .9, -w / 2), (r, -w / 2 + .14), (r, w / 2 - .14), (r * .9, w / 2), (r * .62, w / 2)], 28)
    m.add(tyre.copy().rot(0, 0, 90), "rubber")
    for k in range(28):
        a = 2 * PI * k / 28
        m.add(box([w * .96, .09, .16], .02).move(0, r + .015, 0).rot(math.degrees(a)), "rubber")
    for s in (-1, 1):
        rim = lathe([(0, .10), (r * .18, .10), (r * .24, .02), (r * .5, -.05), (r * .6, .06), (r * .66, .05), (r * .66, -.2)], 28)
        rim = rim.move(0, w / 2 - .02, 0).rot(0, 0, -90 * s)
        m.add(rim, "chrome")
        for k in range(8):
            a = 2 * PI * k / 8
            m.add(cyl(.06, h=.09, seg=8).move(0, w / 2 + .0, r * .36).rot(0, math.degrees(a), 0).rot(0, 0, -90 * s), "steel_dark")
    return m


def body():
    m = Model()
    # frame and running gear
    for x in (-1.5, 1.5):
        m.add(box([.4, .55, 19], .05).move(x, 1.75, -.4), "iron")
    for z in (7.1, 2.0, -3, -6.3, -9):
        m.add(box([3.2, .35, .4], .04).move(0, 1.72, z), "iron")
    for z in (7.3, -6.3):
        m.add(cyl(.2, h=6, seg=12).move(0, -3, 0).rot(0, 0, 90).move(0, 1.38, z), "iron")
    m.add(cyl(.62, h=2.8, seg=20, bevel=.08).rot(90, 0, 0).move(2.55, 1.75, -1.6), "steel")            # tank
    for z in (-1.1, .6):
        m.add(torus(.64, .06, 20, 6).rot(90, 0, 0).move(2.55, 1.75, z), "iron")
    m.add(box([1.1, 1.0, 1.7], .08).move(-2.5, 1.7, .2), "steel_dark")                                  # battery box
    m.add(box([2.2, 1.9, 2.4], .15).move(0, 3.0, 7.6), "engine")                                        # engine (seen when the bonnet goes)
    m.add(cyl(.34, h=1.2, seg=14, bevel=.04).rot(90, 0, 0).move(.4, 4.05, 7.0), "steel")
    for x in (-.7, 0, .7):
        m.add(tube([(x, 3.9, 8.6), (x, 4.25, 8.2), (x * .6, 4.2, 7.2), (x * .5, 3.9, 6.5)], .1, 8), "p_red" if x else "iron")
    m.add(box([4.2, 2.0, .3], .05).move(0, 3.0, 9.1), "iron")                                          # radiator
    # cab: sides with a door hole on the kicked side, glass all round
    roof = [(2.95, 8.05), (5.35, 8.05), (5.6, 7.9), (5.35, 8.35), (4.9, 8.55), (3.3, 8.55), (2.95, 8.35)]
    m.add(prism(roof, 6.5), "truck_blue")
    m.add(fine(box([6.5, 5.3, .28], .04), .6).move(0, 5.5, 3.02), "truck_blue")                          # back wall
    side = [(2.95, 2.35), (7.0, 2.35), (7.0, 4.95), (6.55, 5.05), (5.55, 8.1), (2.95, 8.1)]
    win = [(3.7, 5.2), (6.0, 5.2), (5.25, 7.6), (3.7, 7.6)]
    door = [(3.45, 2.75), (6.45, 2.75), (6.45, 5.0), (5.45, 7.85), (3.45, 7.85)]
    def sidepanel(hole, x, mt):
        q = fine(extrude(side, .22, .04, holes=[hole]), .55)
        m.add(Mesh(np.stack([q.V[:, 2], q.V[:, 1], q.V[:, 0]], 1), q.F[:, ::-1], None, 30).move(x), mt)
    sidepanel(win, 3.14, "truck_blue")
    sidepanel(door, -3.14, "truck_blue")
    m.add(prism([(3.75, 5.25), (5.95, 5.25), (5.22, 7.55), (3.75, 7.55)], .06, 0, 1.2).move(3.12), "screen")
    for x in (3.27,):                                                                                   # door lines and handle
        for a, b in (((3.45, 2.75), (3.45, 7.85)), ((6.45, 2.75), (6.45, 5.0)), ((3.45, 2.75), (6.45, 2.75))):
            m.add(tube([(x, a[1], a[0]), (x, b[1], b[0])], .035, 6), "truck_blue_dark")
        m.add(box([.12, .14, .6], .04).move(x + .05, 4.7, 3.95), "chrome")
    m.add(box([6.2, .3, 4.1], .05).move(0, 2.5, 5.0), "iron")                                            # floor
    m.add(box([5.4, 1.5, 1.2], .2).move(0, 3.5, 3.9), "cloth_blue")                                      # seat
    m.add(box([5.4, 2.0, .5], .15).move(0, 5.1, 3.45), "cloth_blue")
    m.add(box([5.9, 1.2, .9], .15).move(0, 4.6, 6.5), "p_dark")                                          # dashboard
    m.add(torus(.55, .07, 24, 8).rot(70, 0, 0).move(1.5, 5.35, 5.85), "p_black")
    # windscreen frame
    for x in (-3.05, 3.05):
        m.add(fine(tube([(x, 5.0, 6.72), (x * .985, 8.15, 5.66)], .13, 8), .6), "truck_blue")
    m.add(fine(box([6.3, .3, .5], .05), .6).move(0, 5.02, 6.72), "truck_blue")
    for x in (-1.2, 1.5):
        m.add(tube([(x, 5.25, 6.86), (x + .5, 5.6, 6.74), (x + 1.1, 6.6, 6.38)], .035, 6), "p_black")
    # left wing (stays on), sun visor and roof lamps
    m.add(fender(), "truck_blue")
    m.add(fine(extrude([(5.35, 8.0), (6.25, 7.72), (6.28, 7.84), (5.4, 8.18)], 6.2, .02), .7).basis(ZY), "truck_blue_dark")
    for x in (-2, -1, 0, 1, 2):
        m.add(box([.42, .2, .3], .06).move(x, 8.66, 4.8), "lamp_amber")
    m.add(tube([(2.75, 2.3, 2.66), (2.75, 8.4, 2.66), (2.75, 9.4, 2.5)], .17, 12), "chrome")
    # the box: ribbed white walls, blue edges, a picture on each side, roll door at the back
    X, Y0, Y1, Z0, Z1 = 3.6, 2.35, 9.9, -10.0, 2.35
    m.add(fine(box([2 * X, Y1 - Y0, Z1 - Z0], .05), 1.3).move(0, (Y0 + Y1) / 2, (Z0 + Z1) / 2), "box_white")
    for x in (-X, X):
        for y in (Y0, Y1):
            m.add(box([.3, .34, Z1 - Z0 + .2], .05).move(x, y, (Z0 + Z1) / 2), "truck_blue")
        for z in (Z0, Z1):
            m.add(box([.32, Y1 - Y0 + .3, .3], .05).move(x, (Y0 + Y1) / 2, z), "truck_blue")
        m.add(img(10.9, 4.26, "truck_side").rot(0, 90 if x > 0 else -90, 0).move(x + (.06 if x > 0 else -.06), 6.3, -3.8), "truck_side")
        for z in np.linspace(Z0 + .8, Z1 - .8, 5):
            m.add(box([.08, .16, .5], .02).move(x + math.copysign(.19, x), Y0, z), "lamp_amber")
    for z in (Z0, Z1):
        for y in (Y0, Y1):
            m.add(box([2 * X + .2, .34, .32], .05).move(0, y, z), "truck_blue")
    for k in range(9):
        m.add(box([6.3, .72, .12], .03).move(0, 2.95 + .8 * k, Z0 - .04), "p_white")
    m.add(box([1.2, .18, .18], .04).move(0, 3.0, Z0 - .18), "chrome")
    m.add(box([7, .5, .5], .08).move(0, 1.55, Z0 - .05), "steel_dark")
    for x in (-3, 3):
        m.add(box([.7, .3, .12], .04).move(x, 1.58, Z0 - .34), "lamp_red")
        m.add(box([1.1, 1.1, .08], .02).move(x * .87, .95, -7.9), "rubber")                               # mud flaps
    m.add(img(1.5, .375, "plate").rot(0, 180, 0).move(0, 1.6, Z0 - .33), "plate")
    for x in (-2.75, 2.75):                                                                            # rear arches
        m.add(extrude([(1.75 * math.cos(t), 1.75 * math.sin(t)) for t in np.linspace(0, PI, 15)] + [(1.6 * math.cos(t), 1.6 * math.sin(t)) for t in np.linspace(PI, 0, 15)], 1.5, .02).basis(ZY).move(x, 1.38, -6.3), "iron")
    for x in (-2.95, 2.95):
        m.merge(wheel(), (x, 1.38, -6.3))
    m.merge(wheel(), (2.9, 1.38, 7.3))
    # left headlamp
    lamp(m, 1)
    return m


ZY = [[0, 0, 1], [0, 1, 0], [1, 0, 0]]      # x, y outline -> z, y; the thickness runs along x (mirrored: basis() turns the faces back)


def fender():
    """the left front wing, arched over the wheel"""
    o = [(5.3, 2.4), (5.5, 2.7)] + [(7.3 + 1.72 * math.cos(t), 1.38 + 1.72 * math.sin(t)) for t in np.linspace(PI * .78, PI * .06, 12)] + [(9.35, 1.5), (9.75, 2.2), (9.6, 3.6), (9.0, 4.25), (5.3, 4.6)]
    return fine(extrude(o, 1.25, .1), .5).basis(ZY).move(2.75)


def lamp(m, s):
    m.add(cyl(.56, h=.35, seg=24, bevel=.06).rot(90, 0, 0).move(2.55 * s, 3.1, 9.5), "chrome")
    m.add(sphere(.44, .44, .16, 20, 10).move(2.55 * s, 3.1, 9.84), "lamp_on")
    m.add(box([.5, .22, .2], .05).move(2.95 * s, 2.3, 9.72), "lamp_amber")


def loose():
    """what the kick tears off (the lorry's right side, -x)"""
    m = Model(); m.add(fender().mirror(0), "truck_blue"); save("wing", m, True)
    m = Model(); lamp(m, -1); save("lamp", m, True)
    m = Model()
    hood = fine(loft([[(x, y, z) for x, y in ((-w, 2.9), (-w, h * .9), (-w * .82, h), (w * .82, h), (w, h * .9), (w, 2.9), (w - .12, 2.9), (w - .12, h * .9 - .1), (w * .82, h - .14), (-w * .82, h - .14), (-w + .12, h * .9 - .1), (-w + .12, 2.9))]
                       for z, w, h in ((6.75, 2.3, 5.0), (8.2, 2.2, 4.75), (9.2, 2.05, 4.45), (9.45, 1.95, 4.2))], crease=35), .5)
    m.add(hood, "truck_blue")
    m.add(fine(box([.5, .1, 2.6], .04), .5).move(0, 4.93, 8.0).rot(0, 0, 0), "truck_blue_dark")
    m.add(box([.8, .16, .1], .04).move(0, 4.55, 9.4), "chrome")
    save("hood", m, True)
    m = Model()
    m.add(box([3.9, .16, .16], .04).move(0, 4.3, 9.46), "chrome"); m.add(box([3.9, .16, .16], .04).move(0, 2.2, 9.46), "chrome")
    for x in np.linspace(-1.85, 1.85, 9):
        m.add(box([.12, 2.1, .14], .03).move(x, 3.25, 9.46), "chrome")
    for y in (2.75, 3.25, 3.75):
        m.add(box([3.8, .09, .1], .02).move(0, y, 9.42), "steel_dark")
    save("grille", m, True)
    m = Model()
    m.add(fine(box([7.1, .8, .5], .12), .5).move(0, 1.45, 9.95), "chrome")
    for x in (-2.0, 2.0):
        m.add(box([.3, 1.3, .26], .06).move(x, 1.6, 10.28), "steel_dark")
    m.add(img(1.5, .375, "plate").move(0, 1.45, 10.23), "plate")
    save("bumper", m, True)
    m = Model()
    m.add(tube([(-3.2, 5.6, 6.3), (-3.8, 5.9, 6.5), (-3.85, 6.9, 6.5), (-3.2, 7.1, 6.0)], .06, 8), "p_black")
    m.add(box([.62, 1.35, .22], .08).move(-4.0, 6.35, 6.5), "p_black"); m.add(box([.5, 1.2, .04], .01).move(-4.0, 6.35, 6.37), "win_sky2")
    save("mirror", m, True)
    m = Model()
    P = [(3.5, 2.8), (6.4, 2.8), (6.4, 4.98), (5.42, 7.8), (3.5, 7.8)]
    q = fine(extrude(P, .2, .04, holes=[[(3.8, 5.25), (5.95, 5.25), (5.2, 7.5), (3.8, 7.5)]]), .5)
    m.add(q.basis(ZY).move(-3.16), "truck_blue")
    m.add(box([.12, .14, .6], .04).move(-3.32, 4.7, 3.95), "chrome")
    m.add(fine(box([.08, .25, 2.7], .03), .6).move(-3.28, 3.7, 4.95), "truck_blue_dark")
    m.add(box([.1, 2.0, 2.5], .05).move(-3.03, 3.9, 4.95), "p_dark")
    save("door", m, True)
    save("doorglass", Model().add(extrude([(3.78, 5.2), (6.0, 5.2), (5.24, 7.55), (3.78, 7.55)], .05, 0).basis(ZY).move(-3.16), "screen"), False)
    m = Model()
    g = grid(lambda u, v: ((u - .5) * 6.05, 5.12 + 3.0 * v, 6.74 - 1.0 * v + .18 * (1 - (2 * u - 1) ** 2)), 12, 6)
    save("windscreen", m.add(g, "screen"), False)
    save("wheel", wheel().merge(Model(), (0, 0, 0)), False)


if __name__ == "__main__":
    import json
    b = body(); save("body", b); loose()
    json.dump(PARTS, open("sets/city/truck.json", "w"), indent=1)
    print({k: v["c"] for k, v in PARTS.items()}, b.tris())
