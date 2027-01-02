"""The places of a couple's evening (shorts/dont-laugh), all real models under PBR light. `python3 -m sets.night_out [name ...]` writes assets/night/*.glb; PROPS(...) gives the prop list.

street    along x: pavement z -3.6..8.4 (top y 0), shops with lit rooms on its +z side (fronts at z 8.4), road z -4.3..-21, a second row at z -27, the end of the street at x -112. No trees.
          lamp posts stand on the kerb at LAMPS_X (z LAMP_Z); their lantern hangs over the pavement at (x, LAMP_Y, LAMP_Z + 1.75)
boba      a bubble tea shop seen from the front (front at z -3.3)
lift      an elevator, back wall at z -2.6, inside width 7.6
bath      a hallway wall at z -1.35 with an open door (x 1.15 .. 4.75) and the tiled bathroom behind it
bed       a bedroom: double bed, headboard at x -5, mattress top BED_Y, two pillows (PILLOW: middle of the nearer one), one cover over both sleepers"""
import math
import random
import sys

from sets.city.parts import *
from sets.city.pbr import MATS as CITY

T = "/assets/textures/night/"
BED_Y, LAMP_Y, LAMP_Z, LAMPS_X = 2.2, 10.35, -2.1, (0, -19, -38, -57, -76, -95, 19)
FRONT, FAR, RZ0, RZ1 = 8.4, -27.0, -4.3, -21.0


def X(name, color="#FFFFFF", tex=None, tile=1, n=False, **k):
    mat(name, color, tex=T + tex + ".jpg" if tex else None, normal="../night/" + tex + "_n.jpg" if tex and n else None, tile=tile, **k)


X("rooms", tex="rooms", unlit=True, level=.95, glow=.12)
for s in ("boba", "ramen", "mart"): X("n_" + s, tex="sign_" + s, unlit=True, level=.82, glow=.10)
for s in ("boba", "ramen", "sing", "open", "hotel"): X("bl_" + s, tex="blade_" + s, unlit=True, level=.85, glow=.14)
for s in ("paperfox", "pete", "daisy", "crumb", "groove", "token", "pixelpit", "suds"): mat("n_" + s, "#FFFFFF", tex=C + s + ".jpg", tile=1, unlit=True, level=.75, glow=.08)
mat("n_menu", "#FFFFFF", tex=C + "menu.jpg", tile=1, unlit=True, level=.95)
for k, (c, l) in {"wall": ("#FFCF92", .62), "ceil": ("#FFE9C4", .9), "floor": ("#8A6242", .5), "dark": ("#4A3020", .5), "a": ("#D8574A", .7), "b": ("#5D93B5", .7), "c": ("#F1C453", .8), "d": ("#7FA868", .7), "e": ("#F3E9D6", .8), "f": ("#B184C8", .7), "g": ("#E58FA6", .75), "shelf": ("#A8743F", .62)}.items():
    mat("in_" + k, c, unlit=True, level=l)                          # inside the lit shops: seen through glass, so they carry their own light
mat("nglass", "#BFD6E6", blend=True, alpha=.13, spec=1, power=90, noShadow=True)
mat("warmglass", "#FFE3B0", unlit=True, glow=.9, level=1.3, noShadow=True)
mat("nbulb", "#FFDFA0", unlit=True, glow=.9, level=1.5, noShadow=True)
mat("nlight", "#FFF7EA", unlit=True, glow=.35, level=1.05, noShadow=True)
mat("farwin", "#FFC877", unlit=True, level=.8, glow=.1); mat("farwin2", "#BFD3FF", unlit=True, level=.55, glow=.05); mat("farblock", "#2C3152", spec=0)
mat("tail", "#B3261E", spec=.5); mat("green_l", "#49E58C", unlit=True, glow=.6, level=1.1); mat("red_l", "#FF3B2F", unlit=True, glow=.8, level=1.2); mat("vend", "#DDF3FF", unlit=True, level=1.0, glow=.3)
O("polegreen", "#274238", "metal", 2, bump=.5, spec=.3); O("brass", "#C9A25C", "metal", 2, bump=.3, spec=.7, power=36)
X("tile", "#FFFFFF", "tile", 3.2, True, bump=.8, spec=.5); X("floortile", "#FFFFFF", "floortile", 3.4, True, bump=.7, spec=.3); X("wallp", "#F4ECDD", "wallpaper", 5, True, bump=.3); X("quilt", "#5E7FB8", "quilt", 2.6, True, bump=.9)
X("quilt_in", "#EFE7D8", "quilt", 9, True, bump=.15); O("linen_w", "#FBF7EE", "linen", 2.4, bump=.5); O("linen_p", "#F3E4D2", "linen", 2.2, bump=.5); O("piping", "#C98F6C", "linen", 1.2, bump=.3); O("towel", "#E59A8E", "knit", 1.3, bump=.8); O("curtain", "#8C3F46", "velvet", 2.5, bump=.5); O("rug", "#B98A5E", "knit", 1.6, bump=.9)
O("walnut", "#C79A74", "darkwood", 3.4, bump=.5); O("parq", "#E2C39B", "planks", 3.6, bump=.5); O("steel_b", "#D5DAE0", "metal", 3, bump=.18, spec=.6); mat("mirror", "#C6D6DE", spec=1); mat("porc", "#FBFCFC", spec=.6); mat("plast", "#EDE3D2", tex=C + "stucco.jpg", normal="../city/stucco_n.jpg", tile=6, bump=.35)
X("liftad", tex="liftad"); X("liftdisp", tex="liftdisp", unlit=True, level=1.0, glow=.12); X("painting", tex="painting"); mat("btn_on", "#FFB347", unlit=True, glow=.8); mat("paint_w", "#F3EDE2", spec=.15); mat("paint_c", "#F3EDE2", spec=.15, noShadow=True); O("steel_c", "#D5DAE0", "metal", 3, bump=.18, spec=.6, noShadow=True)   # _c: ceilings, which let the light from above through
NMATS = {**CITY, "asphalt": {"roughness": .58, "albedo": .8}, "paving": {"roughness": .7, "albedo": .72}, "polegreen": {"metallic": .7, "roughness": .5}, "brass": {"metallic": 1, "roughness": .34}, "tile": {"roughness": .22}, "floortile": {"roughness": .34}, "wallp": {"roughness": .9}, "quilt": {"roughness": .86}, "quilt_in": {"roughness": .9},
         **{k: {"roughness": .92} for k in ("linen_w", "linen_p", "piping", "towel", "curtain", "rug", "plast")}, "walnut": {"roughness": .46}, "parq": {"roughness": .5}, "steel_b": {"metallic": .9, "roughness": .36}, "steel_c": {"metallic": .9, "roughness": .36}, "paint_c": {"roughness": .8}, "mirror": {"metallic": 1, "roughness": .05}, "porc": {"roughness": .14, "clearCoat": .5}, "nglass": {"roughness": .05}, "farblock": {"roughness": .95}, "paint_w": {"roughness": .5}, "liftad": {"roughness": .4}, "painting": {"roughness": .7},
         **{f"bt_{k}": v for k, v in {"cup": {"roughness": .1}, "tea": {"roughness": .25}, "lid": {"roughness": .16}, "straw": {"roughness": .35}, "sleeve": {"roughness": .7}, "pearl": {"roughness": .2}}.items()}}


def quad(w, h, u=(0, 1), v=(0, 1)):
    q = img(w, h, None); q.uv = np.array([[(u[0], v[0]), (u[1], v[0]), (u[1], v[1])], [(u[0], v[0]), (u[1], v[1]), (u[0], v[1])]], float); return q


def room_pic(w, h, i):
    """one of the 8 painted rooms"""
    e = .004; return quad(w, h, (i % 4 / 4 + e, (i % 4 + 1) / 4 - e), (-(i // 4) / 2 - .5 + e, -(i // 4) / 2 - e))


def railing(m, x0, x1, y, z, h=1.5):
    for a in (y + .1, y + h): m.add(tube([(x0, a, z), (x1, a, z)], .06, 7), "iron")
    for k in range(int((x1 - x0) / .32) + 1): m.add(tube([(x0 + .32 * k, y + .1, z), (x0 + .32 * k, y + h, z)], .028, 5), "iron")


def goods(m, R, x0, x1, y, z, hmax=.9):
    """a shelf board with things on it"""
    block(m, "in_shelf", x0, x1, y - .1, y, z - .45, z + .45, 0); x = x0 + .25
    while x < x1 - .3:
        w, h, c = R.uniform(.22, .5), R.uniform(.4, hmax), "in_" + R.choice("abcdefg")
        m.add(cyl(w / 2, h=h, seg=10), c, pos=(x + w / 2, y, z)) if R.random() < .5 else block(m, c, x, x + w, y, y + h, z - .25, z + .25, 0); x += w + R.uniform(.03, .2)


def house(w, h, d, wallm, shop="p_teal", sign=None, blade=None, aw=("cloth_teal", "cloth_white"), trim="curb", seed=0, door=0, n=None, lit=.55, balcony=False, inside=True, blade_x=None, sides=99):
    """a shop with flats above at night; front at z 0 looking +z, closed on every side: lit room behind the glass, a light box over it, curtained windows, pipes, air conditioners"""
    R = random.Random(seed); m = Model(); G, D = 9.6, 5.2
    block(m, wallm, -w / 2, w / 2, G, h - .2, -d, 0, 0); block(m, wallm, -w / 2 + .02, w / 2 - .02, 0, G, -d, -D, 0)
    for s in (-1, 1): block(m, wallm, *sorted((s * (w / 2 - .02), s * (w / 2 - .6))), 0, G - .02, -D - .01, -.9, 0)
    dx = door * (w / 2 - 3.6)
    for x in (-w / 2 + .5, w / 2 - .5):
        block(m, shop, x - .5, x + .5, 0, G - .01, -1.0, .12, .05); block(m, trim, x - .62, x + .62, 0, .9, -.95, .26, .05); block(m, trim, x - .58, x + .58, 6.9, 7.2, -.9, .2, .03)
    block(m, shop, -w / 2 + .9, w / 2 - .9, 7.3, G, -1.22, 0, .03)
    a, b = -w / 2 + .62, w / 2 - .62                                  # the room behind the glass
    block(m, "in_wall", a, b, .02, 7.6, -D + .02, -D + .12, 0); block(m, "in_ceil", a, b, 7.56, 7.66, -D, -.9, 0); block(m, "in_floor", a, b, -.02, .1, -D, -.9, 0)
    for s in (-1, 1): block(m, "in_wall", *sorted((s * (w / 2 - .6), s * (w / 2 - .7))), .02, 7.6, -D, -.95, 0)
    if inside:
        for y in (2.3, 3.7, 5.1): goods(m, R, a + .5, b - .5, y, -D + .75)
        x = a + 1.6
        while x < b - 2.6:
            if abs(x + 1.1 - dx) > 2.6:
                block(m, "in_shelf", x, x + 2.2, .1, 2.0, -2.6, -1.7, 0); goods(m, R, x, x + 2.2, 2.12, -2.15, .7)
            x += 3.1
    for k in range(max(2, int(w // 4))):                              # pendant lamps
        x = a + (b - a) * (k + .5) / max(2, int(w // 4)); m.add(tube([(x, 7.5, -2.6), (x, 6.5, -2.6)], .03, 5), "in_dark"); m.add(lathe([(.1, .42), (.44, 0), (.4, 0)], 14).move(x, 6.1, -2.6), "in_dark"); m.add(sphere(.24, None, None, 10, 7).move(x, 6.08, -2.6), "nbulb")
    def bay(x0, x1):
        if x1 - x0 < 1.5: return
        block(m, shop, x0, x1, 0, 1.9, -.95, -.12, .04); block(m, "p_cream", x0 - .05, x1 + .05, 1.88, 2.1, -.97, .1, .04)
        for k in range(max(1, int((x1 - x0) // 2.4))):               # panels on the riser
            q = (x1 - x0) / max(1, int((x1 - x0) // 2.4)); m.add(frame_arch(q - .5, 1.1, .1, .06, pointed=False, bevel=.02).move(x0 + q * (k + .5), .45, -.1), "p_cream") if False else block(m, trim, x0 + q * k + .25, x0 + q * (k + 1) - .25, .45, 1.5, -.16, -.07, .03)
        m.add(box([x1 - x0, 5.3, .06]).move((x0 + x1) / 2, 4.65, -.6), "nglass"); k = max(1, round((x1 - x0) / 3.2))
        for i in range(k + 1): x = x0 + .12 + (x1 - x0 - .24) * i / k; block(m, "p_cream", x - .12, x + .12, 2.05, 7.35, -.72, -.3, .03)
        block(m, "p_cream", x0, x1, 5.9, 6.06, -.7, -.34, .03)
    bay(-w / 2 + 1.0, dx - 2.1); bay(dx + 2.1, w / 2 - 1.0)
    for s in (-1, 1): block(m, "p_cream", dx + s * 2.0 - .2, dx + s * 2.0 + .2, 0, 7.34, -1.2, -.2, .04)
    dc = R.choice(("p_red", "p_yellow", "p_blue", "p_green")); m.add(extrude([(-1.8, .1), (1.8, .1), (1.8, 6.4), (-1.8, 6.4)], .22, .03, holes=[[(-1.25, 2.2), (1.25, 2.2), (1.25, 5.9), (-1.25, 5.9)]]).move(dx, 0, -.75), dc)
    m.add(box([2.6, 3.8, .05]).move(dx, 4.05, -.78), "nglass"); m.add(box([3.6, .8, .05]).move(dx, 6.9, -.75), "nglass"); block(m, "p_cream", dx - 1.85, dx + 1.85, 6.38, 6.56, -.9, -.5, .02); m.add(tube([(dx + 1.45, 2.7, -.56), (dx + 1.45, 2.75, -.42), (dx + 1.45, 3.9, -.42), (dx + 1.45, 3.95, -.56)], .06, 8), "brass"); block(m, "curb", dx - 2.1, dx + 2.1, 0, .12, -1.2, .45, .03)
    if sign:
        sw = min(w - 2.2, 13.0); sh = sw / 6.25; block(m, "p_dark", -sw / 2 - .18, sw / 2 + .18, 8.55 - sh / 2 - .15, 8.55 + sh / 2 + .15, -.02, .38, .05); m.add(img(sw, sh, None).move(0, 8.55, .395), "n_" + sign)
    if aw: m.merge(awning(w - 2.0, *aw, d=2.3, h=1.1, n=max(5, int((w - 2) / 1.25))), (0, 6.75 if sign and min(w - 2.2, 13) / 6.25 > 1.9 else 7.1, .05))
    for s in (-1, 1):                                                 # wall lamps on the pillars
        x = s * (w / 2 - .5); m.add(tube([(x, 6.35, .1), (x, 6.5, .42), (x, 6.3, .5)], .05, 7), "iron"); m.add(lathe([(.08, .5), (.24, .36), (.26, .3)], 12).move(x, 5.85, .5), "iron"); m.add(lathe([(.1, -.28), (.2, .3)], 12).move(x, 5.87, .5), "warmglass"); m.add(cyl(.13, h=.06, seg=12).move(x, 5.54, .5), "iron")
    block(m, trim, -w / 2 - .12, w / 2 + .12, G - .05, G + .4, -.2, .32, .05)
    nf = max(1, int((h - G - 1) // 7.0)); fh = (h - G - 1.2) / nf; n = n or max(2, int(w // 5.0))
    for f in range(nf):
        y = G + .6 + fh * (f + .5)
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n; on = R.random() < lit; q = window(3.0, 4.5, glass="win_dark", bars=(1, 1) if seed % 2 else (1, 0), sill=trim, lintel=trim)
            if on: q.add(room_pic(2.82, 4.32, R.randrange(8)).move(0, 0, -.285), "rooms")
            m.merge(q, (x, y, .42))
            if R.random() < .28 and not (balcony and f == 0):         # an air conditioner under the sill
                block(m, "p_cream", x - .9, x + .9, y - 3.55, y - 2.55, .05, 1.0, .06); m.add(lathe([(0, 0), (.38, 0), (.38, .04), (0, .04)], 16).rot(90, 0, 0).move(x - .3, y - 3.05, 1.0), "p_dark"); m.add(torus(.4, .035, 18, 5).rot(90, 0, 0).move(x - .3, y - 3.05, 1.05), "p_grey"); [block(m, "p_grey", x + .28, x + .78, y - 3.4 + .16 * k, y - 3.33 + .16 * k, .98, 1.03, 0) for k in range(5)]; m.add(tube([(x + .9, y - 3.2, .3), (x + 1.3, y - 3.3, .2), (x + 1.35, y - 5.0, .15)], .05, 6), "p_grey")
        if f: block(m, trim, -w / 2 - .06, w / 2 + .06, G + .6 + fh * f - .2, G + .6 + fh * f + .1, -.2, .2, .05)
        if balcony and f == 0:
            block(m, trim, -w / 2 + 1, w / 2 - 1, y - 2.95, y - 2.65, .1, 2.0, .05); railing(m, -w / 2 + 1.1, w / 2 - 1.1, y - 2.65, 1.9)
            for s in (-1, 1): m.add(tube([(s * (w / 2 - 1.1), y - 1.15, .1), (s * (w / 2 - 1.1), y - 1.15, 1.9)], .06, 7), "iron"); m.add(extrude([(0, 0), (1.5, 0), (0, -1.2)], .2, .02).rot(0, -90, 0).move(s * (w / 2 - 2), y - 2.95, .1), trim)
    for s in (-1, 1):                                                 # windows on the sides, a rain pipe on the corner
        for f in range(nf):
            if G + .6 + fh * (f + .5) - 3 < sides: continue            # only over the neighbours' roofs
            for z in (-d * .3, -d * .7):
                q = window(2.6, 4.2, glass="win_dark", sill=trim, lintel=trim)
                if R.random() < lit * .6: q.add(room_pic(2.42, 4.02, R.randrange(8)).move(0, 0, -.285), "rooms")
                m.merge(q, (s * (w / 2 + .42), G + .6 + fh * (f + .5), z), 90 * s)
    px = -w / 2 + .35; m.add(tube([(px, h - 1, .5), (px, h - 2, .25), (px, .5, .25), (px, .2, .5)], .13, 9), "p_grey")
    for y in range(3, int(h) - 2, 5): m.add(torus(.16, .04, 12, 5).move(px, y, .25), "iron"); block(m, "iron", px - .05, px + .05, y - .05, y + .05, .0, .2, 0)
    if blade:                                                         # a sign sticking out, readable from down the street
        x, y = blade_x if blade_x is not None else w / 2 - 1.1, 13.6; block(m, "p_dark", x - .2, x + .2, y - 3.1, y + 3.1, .6, 2.8, .06)
        for s in (-1, 1): m.add(img(2.0, 6.0, None).rot(0, 90 * s, 0).move(x + s * .215, y, 1.7), "bl_" + blade)
        for q in (y - 2.2, y + 2.2): m.add(tube([(x, q, 0), (x, q, .65)], .08, 7), "iron")
        m.add(tube([(x, y + 4.6, .05), (x, y + 3.05, 2.3)], .035, 5), "iron")
    block(m, trim, -w / 2 - .4, w / 2 + .4, h - .7, h, -d - .2, .5, .1); block(m, wallm, -w / 2 + .05, w / 2 - .05, h - .05, h + 1.3, -.9, 0, 0); block(m, trim, -w / 2 - .15, w / 2 + .15, h + 1.28, h + 1.65, -1.05, .2, .06)
    for i in range(int(w / 1.5)): block(m, trim, -w / 2 + 1.5 * i + .5, -w / 2 + 1.5 * i + .95, h - 1.3, h - .65, -.05, .4, .04)
    m.add(cyl(.05, h=5, seg=6, y0=h + 1.5).move(w * .3, 0, -2), "iron"); [m.add(tube([(w * .3 - q, h + 5.9 - .5 * k, -2), (w * .3 + q, h + 5.9 - .5 * k, -2)], .03, 5), "iron") for k, q in enumerate((.5, .8, 1.1))]
    if seed % 3 == 1: [block(m, "iron", s * 1.3 - .1 - w * .1, s * 1.3 + .1 - w * .1, h, h + 2.2, z - .1, z + .1, 0) for s in (-1, 1) for z in (-4.3, -6.9)]; m.add(lathe([(0, 2.1), (1.9, 2.1), (1.9, 5.4), (0, 6.6)], 20).move(-w * .1, h, -5.6), "planks"); [m.add(torus(1.92, .05, 24, 5).move(-w * .1, h + y, -5.6), "iron") for y in (2.7, 3.8, 4.9)]
    return m


def street_lamp(number="42"):
    """a cast-iron street lamp, base round (0, 0), 12.6 high, its lantern hanging at (0, LAMP_Y, 1.75); slim enough below y 5 to walk into with the face"""
    m = Model(); P = "polegreen"
    m.add(lathe([(0, 0), (.40, 0), (.40, .10), (.36, .16), (.36, .55), (.33, .62), (.33, .70), (.30, .78), (.27, 1.55), (.30, 1.62), (.30, 1.74), (.235, 1.86), (.215, 5.8), (.27, 5.86), (.27, 6.02), (.205, 6.1), (.18, 10.4), (.24, 10.48), (.24, 10.7), (.15, 10.8), (.13, 11.9)], 28), P)
    for k in range(10):                                               # flutes: ribs up the shaft
        a = 2 * PI * k / 10; s, c = math.sin(a), math.cos(a); m.add(tube([(.222 * s, 1.95, .222 * c), (.206 * s, 5.75, .206 * c)], .024, 5), P); m.add(tube([(.197 * s, 6.15, .197 * c), (.176 * s, 10.35, .176 * c)], .02, 5), P)
    for k in range(4): a = PI / 4 + PI / 2 * k; m.add(cyl(.05, h=.07, seg=6).move(.33 * math.sin(a), .1, .33 * math.cos(a)), "steel_dark")
    m.add(extrude([(-.13, -.33), (.13, -.33), (.13, .33), (-.13, .33)], .05, .015).move(0, 1.2, .285), "iron"); m.add(sphere(.03, None, None, 7, 5).move(.08, 1.2, .32), "brass")   # the small door for the wires
    m.add(sphere(.19, .24, .19, 14, 9).move(0, 12.05, 0), P); m.add(lathe([(.05, 0), (.03, .35), (0, .5)], 10).move(0, 12.25, 0), P)
    m.add(tube([(0, 11.0, .1), (0, 11.5, .35), (0, 11.95, .95), (0, 11.85, 1.5), (0, 11.5, 1.75)], .075, 10), P)            # the arm, a scroll under it
    m.add(tube([(0, 10.75, .16), (0, 10.95, .55), (0, 11.35, .85), (0, 11.6, .7), (0, 11.5, .48), (0, 11.36, .58)], .045, 8), P)
    L = Model(); L.add(tube([(0, 1.15, 0), (0, .85, 0)], .05, 7), P); L.add(torus(.07, .025, 12, 6).rot(90, 0, 0).move(0, 1.02, 0), P)     # the lantern: cap, glass, ribs, bulb
    L.add(lathe([(.05, .95), (.12, .86), (.20, .74), (.52, .50), (.56, .46), (.56, .40), (.46, .40)], 24), P); L.add(lathe([(.22, -.52), (.44, .40)], 24), "warmglass")
    for k in range(6): a = PI / 3 * k; L.add(tube([(.235 * math.sin(a), -.54, .235 * math.cos(a)), (.455 * math.sin(a), .40, .455 * math.cos(a))], .026, 6), P)
    L.add(lathe([(0, -.66), (.08, -.64), (.25, -.56), (.25, -.50), (0, -.50)], 20), P); L.add(sphere(.05, None, None, 8, 6).move(0, -.69, 0), "brass"); m.merge(L, (0, LAMP_Y, 1.75))
    m.add(torus(.24, .03, 20, 6).move(0, 8.6, 0), "iron"); m.add(box([2.3, .6, .07], .02).move(1.35, 8.75, 0), "p_blue"); m.add(box([2.14, .44, .09], .01).move(1.35, 8.75, 0), "p_white"); m.add(box([2.06, .36, .1], .01).move(1.35, 8.75, 0), "p_blue")
    for s, r in (("NIGHT ST", 0), ("NIGHT ST", 180)):
        q = Model(); letters(q, s, .24, "p_white", 0, -.12, .05, d=.03); lo, hi = q.bounds(); w = Model(); w.merge(q, (-(lo[0] + hi[0]) / 2, 0, 0)); m.merge(w, (1.35, 8.75, 0), r)
    return m


def ground():
    m = Model(); g = lambda x0, x1, z0, z1, y, mt: m.add(grid(lambda u, v: (x0 + (x1 - x0) * v, y, z0 + (z1 - z0) * u), max(1, int(abs(z1 - z0) / 8)), max(1, int(abs(x1 - x0) / 12))), mt)
    g(-120, 40, RZ1, RZ0, -.4, "asphalt"); g(-120, 40, RZ0 + .7, 9.6, 0, "paving"); g(-120, 40, FAR - 1, RZ1 - .7, 0, "paving")
    for k in range(17):
        for z0, z1 in ((RZ0, RZ0 + .7), (RZ1 - .7, RZ1)): block(m, "curb", -120 + 9.5 * k + .02, -120 + 9.5 * k + 9.46, -.7, .03, z0, z1, .07)
    flat = lambda x0, x1, z0, z1, mt: m.add(grid(lambda u, v: (x0 + (x1 - x0) * v, -.375, z0 + (z1 - z0) * u), 1, 1), mt); mid = (RZ0 + RZ1) / 2
    for k in range(17):
        x = -118 + 9 * k
        if not -36 < x < -24: flat(x, x + 5, mid - .2, mid + .2, "line")
    for k in range(7): flat(-31, -24.5, RZ0 - .9 - 2.3 * k - 1.2, RZ0 - .9 - 2.3 * k, "line")
    for x, z in ((-7, -6.6), (-44, -9)): m.add(cyl(1.15, h=.035, seg=28).move(x, -.4, z), "iron"); [m.add(torus(r, .035, 26, 5).scale(1, .6, 1).move(x, -.365, z), "steel_dark") for r in (.95, .5)]
    for x in (-13, -52):
        for k in range(6): block(m, "iron", x + .3 * k, x + .3 * k + .16, -.5, -.36, RZ0 - 1.1, RZ0 - .05, .01)
    return m


NEAR = [(13.5, dict(w=14, h=27, d=14, wallm="stucco_cream", shop="p_green", sign="daisy", seed=11)),
        (-1.2, dict(w=15, h=31, d=14, wallm="brick_red", shop="p_dark", sign="mart", blade="open", aw=("cloth_green", "cloth_white"), seed=21, door=1)),
        (-16.5, dict(w=15.2, h=26, d=14, wallm="stucco_teal", shop="p_brown", sign="ramen", blade="ramen", aw=("cloth_red", "cloth_white"), seed=22, door=-1, balcony=True)),
        (-32, dict(w=15.4, h=34, d=14, wallm="brick_cream", shop="p_blue", sign="paperfox", blade="boba", aw=("cloth_blue", "cloth_white"), seed=23)),
        (-48, dict(w=16, h=28, d=14, wallm="stucco_lilac", shop="p_red", sign="pixelpit", blade="sing", aw=("cloth_yellow", "cloth_red"), seed=24, balcony=True, door=1)),
        (-65, dict(w=17, h=36, d=14, wallm="brick_red", shop="p_teal", sign="crumb", blade="hotel", seed=25)), (-83, dict(w=18, h=29, d=14, wallm="stucco_yellow", shop="p_green", sign="groove", seed=26, aw=("cloth_teal", "cloth_white"))), (-102, dict(w=19, h=33, d=14, wallm="stucco_grey", shop="p_dark", sign="token", seed=27))]
FARS = [(12, dict(w=17, h=30, d=14, wallm="brick_cream", shop="p_red", sign="pete", aw=("cloth_red", "cloth_white"), seed=31)), (-6, dict(w=18, h=36, d=14, wallm="stucco_blue", shop="p_dark", sign="token", blade="sing", seed=32, blade_x=-7.5)), (-24.5, dict(w=18, h=28, d=14, wallm="brick_red", shop="p_green", sign="crumb", blade="hotel", seed=33, blade_x=-7.5, balcony=True)),
        (-43, dict(w=18, h=39, d=14, wallm="stucco_terracotta", shop="p_blue", sign="suds", blade="boba", aw=("cloth_blue", "cloth_white"), seed=34, blade_x=-7)), (-62, dict(w=19, h=31, d=14, wallm="stucco_mint", shop="p_brown", sign="groove", blade="ramen", seed=35, blade_x=-7)), (-82, dict(w=20, h=42, d=14, wallm="brick_cream", shop="p_teal", sign="daisy", seed=36)), (-102, dict(w=19, h=30, d=14, wallm="stucco_pink", shop="p_red", sign="paperfox", seed=37))]


def vending():
    m = Model(); block(m, "p_red", -1.25, 1.25, .15, 6.3, -1, 1, .12); block(m, "p_dark", -1.15, 1.15, 0, .2, -.9, .9, 0); block(m, "p_dark", -1.08, .72, 1.9, 5.3, .98, 1.02, 0); m.add(box([1.66, 3.2, .03]).move(-.18, 3.6, 1.03), "vend"); m.add(box([2.2, .6, .04], .01).move(0, 5.72, 1.01), "vend"); R = random.Random(2)
    for r in range(4):
        block(m, "steel", -1.0, .64, 2.1 + .8 * r, 2.15 + .8 * r, 1.03, 1.2, 0)
        for k in range(5): m.add(cyl(.12, h=.5, seg=10).move(-.85 + .335 * k, 2.15 + .8 * r, 1.16), "in_" + R.choice("abcdefg"))
    block(m, "steel", .85, 1.13, 3.2, 4.4, .99, 1.08, .02); m.add(cyl(.07, h=.06, seg=10).rot(90, 0, 0).move(.99, 3.9, 1.1), "green_l"); block(m, "p_black", .86, 1.1, 2.6, 2.9, .99, 1.06, .02); block(m, "p_black", -.9, .6, .7, 1.35, .98, 1.05, .03); block(m, "p_dark", -.8, .5, .78, 1.22, 1.04, 1.1, .02)
    return m


def things():
    m = Model()
    for x in LAMPS_X: m.merge(street_lamp(), (x, 0, LAMP_Z))
    for x in (-10, -29, -48, -67, -86, 9): m.merge(street_lamp(), (x, 0, RZ1 - 2.2), 180)
    m.merge(vending(), (-10.0, 0, FRONT - 1.35), 180); m.merge(bin_(), (-9.4, 0, -2.5)); m.merge(bench(), (-25, 0, -2.3), 0); m.merge(hydrant(), (-14.5, 0, -2.5), 30); m.merge(postbox(), (-33.5, 0, -2.3), 180); m.merge(traffic_light(), (-22.6, 0, -2.3), 90); m.merge(traffic_light(), (-33, 0, RZ1 - 2.0), 90)
    for k, x in enumerate((-12, -10, -7.4)): pass
    for x, c, r, z in ((-14, "p_teal", 90, RZ0 - 3.1), (-45, "p_yellow", 91, RZ0 - 3.1), (-62, "p_white", 89, RZ0 - 3.1), (2, "p_red", -90, RZ1 + 3.1), (-16, "p_white", -91, RZ1 + 3.1), (-39, "p_blue", -89, RZ1 + 3.1), (-56, "p_orange", -90, RZ1 + 3.1)): m.merge(car(c), (x, -.4, z), r)
    for x, y0, y1 in ((-8.9, 15, 15.5), (-24.3, 16, 15), (-40.2, 15, 17)):                        # strings of bulbs over the street
        P = [(x + 1.2 * math.sin(PI * u), y0 + (y1 - y0) * u - 3.4 * math.sin(PI * u), FRONT + (FAR - FRONT) * u) for u in np.linspace(0, 1, 29)]; m.add(tube(P, .035, 5), "p_black")
        for q in P[1:-1]: m.add(cyl(.06, h=.16, seg=7).move(q[0], q[1] - .2, q[2]), "p_black"); m.add(sphere(.15, .19, .15, 9, 7).move(q[0], q[1] - .36, q[2]), "nbulb")
    return m


def end():
    """where the street ends: a row across it, tall blocks with lit windows behind everything, and the blocks over the roofs"""
    m = Model(); R = random.Random(9)
    for z, k in ((-3, dict(w=17, h=38, d=14, wallm="brick_cream", shop="p_dark", sign="mart", seed=41)), (-21.7, dict(w=18, h=30, d=14, wallm="stucco_blue", shop="p_red", sign="pete", seed=42)), (14.9, dict(w=17, h=33, d=14, wallm="stucco_pink", shop="p_teal", sign="suds", seed=43)), (32.4, dict(w=17, h=40, d=14, wallm="brick_red", shop="p_blue", sign="daisy", seed=44))): m.merge(house(**k, inside=False), (-122, 0, z), 90)
    def tower(x, z, w, h, d, ry):
        q = Model(); block(q, "farblock", -w / 2, w / 2, 0, h, -d, 0, 0); block(q, "farblock", -w / 4, w / 4, h, h + 4, -d * .7, -d * .3, 0)
        for i in range(int(w // 2.6)):
            for j in range(4, int(h // 3.4)):
                if R.random() < .34: q.add(quad(1.3, 1.7).move(-w / 2 + w * (i + .5) / int(w // 2.6), 3.4 * j + 1, .03), "farwin" if R.random() < .75 else "farwin2")
        if h > 62: q.add(sphere(.5, None, None, 8, 6).move(0, h + 8, -d / 2), "red_l"); q.add(cyl(.2, h=4, seg=6, y0=h + 4).move(0, 0, -d / 2), "farblock")
        m.merge(q, (x, 0, z), ry)
    for k, (z, w, h) in enumerate(((-52, 22, 66), (-30, 18, 84), (-9, 20, 60), (10, 16, 92), (30, 22, 70))): tower(-150 - 12 * (k % 2), z, w, h, 16, 90)
    for k in range(6): tower(-108 + 24 * k, -56 - 6 * (k % 2), R.uniform(15, 20), R.uniform(52, 82), 14, 0)
    return m


def boba():
    m = Model(); k = dict(w=17, h=20, d=10, wallm="stucco_lilac", shop="p_dark", sign="boba", aw=None, seed=51, door=1); m.merge(house(**k, inside=False), (1.5, 0, -3.3)); I = Model(); R = random.Random(4); z = -3.3 - 5.2
    for y in (4.9, 6.1): goods(I, R, -6, -2.6, y, z + .75, .8); goods(I, R, 2.9, 6.5, y, z + .75, .8)
    block(I, "in_dark", -2.1, 2.6, 4.3, 6.55, z + .12, z + .22, 0); I.add(img(4.4, 1.95, None).move(.25, 5.42, z + .24), "n_menu")                    # the menu board
    block(I, "in_shelf", -6.2, 5.0, .1, 2.9, z + 1.9, z + 2.9, 0); block(I, "in_e", -6.3, 5.1, 2.9, 3.06, z + 1.8, z + 3.0, 0)                            # counter: cups, jars of pearls, a dispenser
    for i in range(4): I.add(lathe([(.2, 0), (.28, .8), (.3, .84), (.3, .9), (0, .9)], 14).move(-5.4 + .75 * i, 3.06, z + 2.4), "in_" + "gcfd"[i])
    for i in range(3): I.add(lathe([(0, 0), (.42, 0), (.42, .9), (.34, 1.0), (.34, 1.1), (0, 1.1)], 16).move(2.4 + 1.0 * i, 3.06, z + 2.35), "in_" + "abe"[i]); I.add(cyl(.38, h=.1, seg=16).move(2.4 + 1.0 * i, 4.16, z + 2.35), "in_dark")
    m.merge(I); m.merge(house(w=14, h=24, d=10, wallm="brick_red", shop="p_green", sign="paperfox", seed=52), (-14.2, 0, -3.3)); m.merge(house(w=14, h=22, d=10, wallm="stucco_teal", shop="p_brown", sign="ramen", seed=53, aw=("cloth_red", "cloth_white")), (17.2, 0, -3.3))
    m.add(grid(lambda u, v: (-22 + 46 * v, 0, -4.4 + 26 * u), 3, 5), "paving"); m.merge(street_lamp(), (6.2, 0, 2.4), 180)
    P = [(-8 + 16 * u, 9.2 - 1.5 * abs(math.sin(2 * PI * u)), -2.7) for u in np.linspace(0, 1, 27)]; m.add(tube(P, .03, 5), "p_black")
    for q in P[1:-1]: m.add(cyl(.05, h=.13, seg=7).move(q[0], q[1] - .16, q[2]), "p_black"); m.add(sphere(.13, .17, .13, 9, 7).move(q[0], q[1] - .3, q[2]), "nbulb")
    return m


def lift():
    m = Model(); W, H, Z0, Z1 = 3.8, 9.2, -2.6, 7.5
    m.add(grid(lambda u, v: (-W + 2 * W * v, 0, Z0 + (Z1 - Z0) * u), 3, 3), "floortile"); block(m, "walnut", -W - .1, W + .1, 0, H - .02, Z0 - .47, Z0 - .12, 0)
    for s in (-1, 1): block(m, "walnut", *sorted((s * (W + .12), s * (W + .5))), 0, H, Z0 - .5, Z1, 0)
    block(m, "walnut", -W - .5, W + .5, 0, H, Z1, Z1 + .3, 0); block(m, "paint_c", -W - .5, W + .5, H + .25, H + .5, Z0 - .5, Z1 + .3, 0)
    def panels(a, b, place):                                         # wood panels with a bevel, steel strips between them
        n = max(1, round((b - a) / 2.5)); q = (b - a) / n
        for k in range(n):
            x0, x1 = a + q * k + .07, a + q * (k + 1) - .07; P = Model(); block(P, "walnut", x0, x1, .62, 3.0, -.14, .0, .05); block(P, "walnut", x0, x1, 3.55, H - .35, -.14, .0, .05); block(P, "steel_b", x0, x1, 3.05, 3.5, -.12, -.03, .02); place(P)
            S = Model(); block(S, "steel_b", x1 + .02, x1 + .12, .6, H - .3, -.13, -.02, 0); place(S) if k < n - 1 else None
        S = Model(); block(S, "steel_b", a, b, 0, .55, -.1, .04, .03); block(S, "steel_b", a, b, H - .3, H, -.1, .04, .03); place(S)
    panels(-W, W, lambda P: m.merge(P, (0, 0, Z0))); panels(-Z1, -Z0, lambda P: m.merge(P, (-W, 0, 0), 90)); panels(Z0, Z1, lambda P: m.merge(P, (W, 0, 0), -90))
    for y, pts in ((3.28, [(-W + .32, 3.28, Z1 - 1), (-W + .32, 3.28, Z0 + .5), (-W + .5, 3.28, Z0 + .32), (W - .5, 3.28, Z0 + .32), (W - .32, 3.28, Z0 + .5), (W - .32, 3.28, Z1 - 1)]),): m.add(tube(pts, .1, 12), "steel_b")
    for x in (-2.5, 0, 2.5): m.add(tube([(x, 3.28, Z0), (x, 3.28, Z0 + .32)], .05, 8), "steel_b"); m.add(cyl(.14, h=.05, seg=14).rot(90, 0, 0).move(x, 3.28, Z0), "steel_b")
    for x in (-W, W):
        for z in (0, 2.6, 5.2): m.add(tube([(x, 3.28, z), (x - math.copysign(.32, x), 3.28, z)], .05, 8), "steel_b")
    block(m, "steel_b", 1.05, 3.05, 5.15, 7.95, Z0 + .0, Z0 + .07, .02); m.add(img(1.84, 2.6, None).move(2.05, 6.55, Z0 + .08), "liftad"); block(m, "steel_b", -2.95, -1.35, 6.9, 7.8, Z0, Z0 + .1, .03); m.add(img(1.4, .7, None).move(-2.15, 7.35, Z0 + .11), "liftdisp")   # poster, floor display
    Q = Model(); block(Q, "steel_b", -.75, .75, 3.9, 7.0, 0, .08, .03)                                    # button panel on the left wall
    for j in range(5):
        for i in (-.32, .32): on = (i, j) == (.32, 3); Q.add(cyl(.2, h=.06, seg=18).rot(90, 0, 0).move(i, 4.5 + .48 * j, .08), "steel_dark"); Q.add(cyl(.15, h=.09, seg=18, bevel=.02).rot(90, 0, 0).move(i, 4.5 + .48 * j, .08), "btn_on" if on else "p_white")
    m.merge(Q, (-W, 0, .2), 90)
    for x in (-1.9, 1.9):                                                                              # ceiling: steel frame, two light panels, a vent, a dome camera
        for z in (.2, 4.6): block(m, "nlight", x - 1.35, x + 1.35, H + .05, H + .16, z - 1.7, z + 1.7, 0); [block(m, "steel_c", *q, .03) for q in ((x - 1.5, x - 1.35, H - .02, H + .2, z - 1.85, z + 1.85), (x + 1.35, x + 1.5, H - .02, H + .2, z - 1.85, z + 1.85), (x - 1.35, x + 1.35, H - .015, H + .2, z - 1.85, z - 1.7), (x - 1.35, x + 1.35, H - .015, H + .2, z + 1.7, z + 1.85))]
    block(m, "paint_c", -W - .3, W + .3, H + .17, H + .26, Z0 - .4, Z1, 0); m.add(sphere(.3, .24, .3, 16, 8).move(0, H + .12, Z0 + .5), "screen"); m.add(torus(.3, .05, 22, 6).move(0, H + .14, Z0 + .5), "p_white")
    return m


def door_leaf(w=3.3, h=7.3):
    """a panelled door, hinge at x 0, its face +z"""
    m = Model(); block(m, "paint_w", 0, w, .06, h, -.14, .14, .03)
    for s in (-1, 1):
        for a, b, c, d in ((.4, w - .4, .7, 3.0), (.4, w / 2 - .18, 3.7, h - .55), (w / 2 + .18, w - .4, 3.7, h - .55)):
            block(m, "p_cream", a, b, c, d, *sorted((s * .10, s * .165)), .0); block(m, "paint_w", a + .16, b - .16, c + .16, d - .16, *sorted((s * .05, s * .21)), .04)
        m.add(cyl(.17, h=.05, seg=16).rot(90 * s, 0, 0).move(w - .3, 3.35, s * .14), "brass"); m.add(lathe([(.05, 0), (.05, .15), (.15, .2), (.17, .3), (.1, .4), (0, .41)], 16).rot(90 * s, 0, 0).move(w - .3, 3.35, s * .18), "brass")
    return m


def bath():
    m = Model(); A, B, H, Z = 1.15, 4.75, 7.6, -1.35
    m.add(grid(lambda u, v: (-9 + 18 * v, 0, Z - .2 + 16 * u), 3, 4), "parq"); m.add(grid(lambda u, v: (-3 + 12 * v, .01, -11 + (11 + Z) * u), 3, 3), "floortile")
    for x0, x1, y0, y1 in ((-9, A - .1, 0, 11), (B + .1, 9, 0, 11), (A - .1, B + .1, H, 11)): block(m, "plast", x0, x1, y0, y1, Z - .5, Z, 0)
    for x0, x1 in ((-9, A - .5), (B + .5, 9)): block(m, "paint_w", x0, x1, 0, .75, Z, Z + .12, .04); block(m, "paint_w", x0, x1, 3.2, 3.42, Z, Z + .14, .05)
    for z, s in ((Z, 1), (Z - .5, -1)):                                # frame on both sides of the wall, lining inside
        for x0, x1 in ((A - .5, A + .02), (B - .02, B + .5)): block(m, "paint_w", x0, x1, 0, H + .5, *sorted((z, z + s * .16)), .05)
        block(m, "paint_w", A - .5, B + .5, H - .02, H + .52, *sorted((z, z + s * .175)), .05)
    for x0, x1 in ((A - .11, A + .04), (B - .04, B + .11)): block(m, "paint_w", x0, x1, 0, H, Z - .51, Z + .01, .02)
    block(m, "paint_w", A, B, H - .05, H + .05, Z - .5, Z, .02); m.merge(door_leaf(3.5, 7.4), (B - .08, 0, Z - .62), 97)
    for a, b, c, d in ((-3.2, 9, -11.3, -11), (-3.5, -3.2, -11.3, Z - .5), (8.2, 8.5, -11.3, Z - .5)): block(m, "tile", a, b, 0, 11 - .03 * (c > -11.31 and b < 0 or a > 8), c + .04 * (a < -3.3 or a > 8), d, 0)
    block(m, "tile", -3.2, A - .5, 0, 11, Z - .6, Z - .5, 0); block(m, "paint_c", -9, 9, 11, 11.3, -11.3, 14, 0)
    for a, b in ((-3.2, 8.2),): block(m, "p_teal", a, b, 4.15, 4.45, -11, -10.93, .01)
    V = Model(); block(V, "walnut", -1.9, 1.9, .5, 2.9, -.9, .9, .05); [block(V, "walnut", x - .88, x + .88, .7, 2.7, .88, .97, .03) for x in (-.93, .93)]; [V.add(tube([(x, 1.5, .97), (x, 1.5, 1.07), (x, 2.0, 1.07), (x, 2.0, .97)], .035, 7), "brass") for x in (-.16, .16)]   # basin on a cabinet, tap, mirror, lamp
    block(V, "porc", -2.05, 2.05, 2.9, 3.12, -.95, 1.05, .05); V.add(lathe([(0, .06), (.7, .1), (.92, .5), (.98, .52), (.98, .44), (.6, 0)], 30, sx=1, sz=.75).move(0, 3.1, .1), "porc"); V.add(tube([(0, 3.1, -.72), (0, 4.0, -.72), (0, 4.2, -.5), (0, 4.1, -.1)], .07, 10), "chrome"); [V.add(cyl(.09, h=.3, seg=12).move(x, 3.1, -.72), "chrome") for x in (-.4, .4)]
    V.add(cyl(.16, h=.5, seg=14).move(1.5, 3.12, -.4), "p_pink"); V.add(cyl(.05, h=.14, seg=8).move(1.5, 3.62, -.4), "p_white"); V.add(lathe([(.14, 0), (.17, .5)], 14).move(-1.45, 3.12, -.5), "china"); [V.add(tube([(-1.45 + d, 3.2, -.5), (-1.45 + 2.4 * d, 4.05, -.5 + e)], .03, 6), c) for d, e, c in ((.05, .05, "p_blue"), (-.05, -.05, "p_orange"))]
    block(V, "paint_w", -1.75, 1.75, 4.7, 8.5, -.98, -.86, .04); V.add(box([3.2, 3.5, .04]).move(0, 6.6, -.84), "mirror"); block(V, "brass", -1.1, 1.1, 8.75, 8.95, -.96, -.6, .03); [V.add(sphere(.24, None, None, 14, 9).move(x, 8.6, -.66), "nlight") for x in (-.75, 0, .75)]
    m.merge(V, (2.6, 0, -10.0)); R = Model(); R.add(tube([(-1.1, 0, 0), (-1.1, 0, .3), (1.1, 0, .3), (1.1, 0, 0)], .06, 8), "chrome"); R.add(sheet(lambda u, v: (-.8 + 1.6 * u, .1 - 2.6 * v, .3 + .1 * (1 if v else 0) + .03 * math.sin(9 * u)), 10, 8, .09), "towel"); m.merge(R, (6.0, 6.0, -11))
    m.add(box([2.6, .12, 1.7], .05).move(2.7, .07, -7.6), "towel"); block(m, "nlight", 1.2, 4.6, 10.9, 11.0, -7.5, -5.0, 0)
    F = Model(); block(F, "walnut", -1.15, 1.15, -1.4, 1.4, 0, .12, .04); F.add(img(1.9, 2.4, None).move(0, 0, .125), "painting"); m.merge(F, (-3.2, 6.2, Z)); block(m, "p_white", .1, .42, 3.9, 4.5, Z, Z + .06, .02); block(m, "p_cream", .2, .32, 4.05, 4.35, Z + .05, Z + .1, .01)   # a picture, a light switch
    return m


def pillow(w=1.75, d=2.55, t=.95, dent=.34, seed=0):
    """a soft pillow: fat in the middle, pinched corners, a hollow where a head lies, piping round the seam"""
    def f(u, v, s):
        x, z = 2 * u - 1, 2 * v - 1; e = (1 - abs(x) ** 2.6) * (1 - abs(z) ** 2.6); k = max(0, e) ** .42; c = 1 - .07 * (1 - z * z) * abs(x) ** 3 - .0; px, pz = x * w / 2 * (1 - .09 * (1 - z * z) * x * x), z * d / 2 * (1 - .07 * (1 - x * x) * z * z)
        y = s * t / 2 * k - (dent * math.exp(-((x * w / 2) ** 2 + (z * d / 2) ** 2) / .42) if s > 0 else 0) + .018 * math.sin(7 * x + seed) * math.sin(6 * z + 2 * seed) * k; return px, max(y, -t * .34) if s < 0 else y, pz
    m = Model()
    for s in (1, -1):
        g = grid(lambda u, v: f(u, v, s), 26, 30); c = g.V[g.F].mean(1); n = fnormals(g.V[g.F]); g._flip() if (n[:, 1] * s).sum() < 0 else None; m.add(g, "linen_p")
    E = [f(u, v, 1) for u, v in [(k / 24, 0) for k in range(24)] + [(1, k / 24) for k in range(24)] + [(1 - k / 24, 1) for k in range(24)] + [(0, 1 - k / 24) for k in range(24)]]; m.add(tube([(a, 0, c) for a, b, c in E], .035, 6, closed=True), "piping")
    return m


PILLOW = (-3.72, BED_Y + .36, 1.15); PILLOW2 = (-3.72, BED_Y + .36, -1.55)
COVER = [(-2.75, 1.15, 1.70), (-1.75, -1.55, 1.95)]                   # where the cover starts (x), the sleeper's middle (z), how high it lies over them


def cover():
    """the quilt over both: a hump over each, hanging over the near side, its top edge folded back"""
    Z0, Z1, X1 = -3.5, 4.15, 3.1
    def top(z): return -2.62 + .25 * math.sin(z * 1.1 + .4) + (.42 * math.exp(-((z + 1.55) / 1.1) ** 2))
    def y(x, z):
        h = .16
        for (xs, zc, H), L in zip(COVER, (3.8, 3.1)):
            k = math.exp(-abs((z - zc) / (1.5 if H < 1.5 else 1.15)) ** 3.2); fall = 1 - .30 * max(0, min(1, (x - xs) / L)) - .55 * max(0, min(1, (x - xs - L + .6) / 1.0)); h = max(h, .16 + (H - .16) * k * fall) if k > .02 else h
        h += .035 * math.sin(2.2 * x + 1.3 * z) + .03 * math.sin(3.7 * z - 1.1 * x + 1); return BED_Y + h
    def f(u, v, off=0):
        z = Z0 + (Z1 - Z0) * v; a = top(z); x = a + (X1 - a) * u; yy = y(x, min(z, 3.35)); over = max(0, z - 3.45)
        if over: yy = BED_Y + .2 - over * 2.1 + .06 * math.sin(3 * x); z = 3.62 + .16 * math.sin(2.4 * x) * over + .12 * over
        if x > 2.75: yy = min(yy, BED_Y + .25 - (x - 2.75) * 3)
        return x, yy + off, z
    m = Model(); g = grid(lambda u, v: f(u, v, .1), 54, 76); n = fnormals(g.V[g.F]); g._flip() if n[:, 1].sum() < 0 else None; m.add(g, "quilt"); b = g.copy(); b.V = b.V - [0, .1, 0]; b._flip(); m.add(b, "quilt_in")
    def fold(u, v):                                                  # the turned-down edge: rolls up and lies back on the cover
        z = Z0 + (3.4 - Z0) * v; a = top(z); q = u * 1.0; r = .13
        if q < .3: t = PI * q / .3; return a - r * math.sin(t), y(a, z) + .1 + r - r * math.cos(t) - r * 0, z
        x = a + (q - .3) * 1.05; return x, y(x, z) + .1 + 2 * r * (1 - .45 * (q - .3) / .7) + .015 * math.sin(5 * z), z
    for o, mt in ((.0, "linen_w"),):
        g = grid(fold, 18, 64); n = fnormals(g.V[g.F]); g._flip() if n[len(n) // 2:, 1].sum() < 0 else None; m.add(g, mt); b = g.copy(); b._flip(); b.V = b.V - [0, .03, 0]; m.add(b, mt)
    return m


def bed():
    m = Model(); X0, X1, Z0, Z1 = -5.0, 3.0, -3.4, 3.5
    m.add(grid(lambda u, v: (-12 + 24 * v, 0, -7 + 22 * u), 4, 4), "parq"); block(m, "wallp", -12, 12, 0, 12, -7.4, -7, 0); block(m, "wallp", -12.4, -12, 0, 12, -7.4, 15, 0); block(m, "wallp", 12, 12.4, 0, 12, -7.4, 15, 0); block(m, "paint_c", -12, 12, 12, 12.3, -7.4, 15, 0); block(m, "paint_w", -12, 12, 0, .8, -7, -6.86, .04); block(m, "paint_w", -12, 12, .78, .92, -7, -6.8, .03); m.add(box([13, .09, 11], .04).move(0, .045, 1.5), "rug")
    for z in (Z0, Z1): block(m, "walnut", X0 + .2, X1 + .2, .75, 1.45, z - .12, z + .12, .05)               # rails, legs, headboard with posts and panels, foot end
    block(m, "walnut", X1 + .05, X1 + .35, .6, 2.0, Z0 - .1, Z1 + .1, .06); block(m, "walnut", X1 - .0, X1 + .4, 1.95, 2.12, Z0 - .2, Z1 + .2, .05)
    for z in (Z0 - .05, Z1 + .05):
        m.add(lathe([(0, 0), (.16, 0), (.22, .1), (.22, 5.0), (.28, 5.08), (.28, 5.22), (.16, 5.3), (.24, 5.5), (.2, 5.72), (0, 5.8)], 18).move(X0, 0, z), "walnut"); m.add(lathe([(0, 0), (.15, 0), (.2, .1), (.2, 2.15), (.26, 2.2), (.18, 2.36), (0, 2.42)], 18).move(X1 + .2, 0, z), "walnut")
    block(m, "walnut", X0 - .12, X0 + .12, .8, 4.6, Z0, Z1, .03); block(m, "walnut", X0 - .18, X0 + .2, 4.55, 4.9, Z0, Z1, .07)
    for k in range(4): a = Z0 + .25 + 1.62 * k; block(m, "walnut", X0 + .1, X0 + .2, 2.3, 4.35, a, a + 1.45, .05)
    m.add(box([X1 - X0 - .25, 1.05, Z1 - Z0 - .3], .22).move((X0 + X1) / 2 + .1, BED_Y - .525, (Z0 + Z1) / 2), "linen_w"); m.add(tube([(X0 + .3, BED_Y - .9, Z1 - .14), (X1 - .1, BED_Y - .9, Z1 - .14)], .035, 6), "piping")
    m.merge(pillow(), PILLOW); m.merge(pillow(t=1.05, dent=.2, seed=2), PILLOW2); m.merge(cover())
    N = Model(); block(N, "walnut", -1.15, 1.15, .5, 2.75, -1, 1, .05); block(N, "walnut", -1.28, 1.28, 2.75, 2.92, -1.12, 1.12, .05)                 # nightstand: drawers, lamp, clock, a glass, a book
    for y in (.65, 1.72): block(N, "walnut", -1.02, 1.02, y, y + .95, .97, 1.06, .04); N.add(sphere(.09, None, None, 10, 7).move(0, y + .48, 1.13), "brass")
    for a in (-1, 1):
        for b in (-.82, .82): N.add(lathe([(0, 0), (.08, 0), (.12, .55), (0, .55)], 10).move(a, 0, b), "walnut")
    N.add(lathe([(0, 0), (.42, 0), (.42, .08), (.2, .2), (.3, .55), (.34, .85), (.2, 1.2), (.08, 1.35), (.06, 1.75), (0, 1.75)], 24).move(-.3, 2.92, -.2), "porc"); N.add(lathe([(.9, 0), (.55, 1.15), (.53, 1.15), (.87, 0)], 28).move(-.3, 4.2, -.2), "warmglass"); [N.add(torus(r, .03, 28, 6).move(-.3, y, -.2), "piping") for r, y in ((.9, 4.2), (.55, 5.35))]
    block(N, "p_dark", .35, 1.0, 2.92, 3.4, .1, .5, .06); N.add(img(.5, .3, None).move(.67, 3.17, .505), "liftdisp"); N.add(box([.9, .14, .65], .02).rot(0, 20, 0).move(.3, 2.99, .72), "p_red") if False else None
    m.merge(N, (-6.9, 0, -2.6), 0)
    F = Model(); block(F, "walnut", -2.2, 2.2, -1.55, 1.55, 0, .14, .05); block(F, "paint_w", -2.0, 2.0, -1.35, 1.35, .1, .16, .01); F.add(img(3.4, 2.27, None).move(0, 0, .17), "painting"); m.merge(F, (-2.4, 7.2, -7))
    Wn = Model(); Wn.merge(window(4.2, 5.2, frame="paint_w", glass="win_dark", sill="paint_w", lintel=None), (0, 0, .3)); Wn.add(room_pic(.01, .01, 3), "rooms") if False else None; Wn.add(tube([(-3.6, 3.3, .5), (3.6, 3.3, .5)], .08, 9), "brass"); [Wn.add(sphere(.16, None, None, 10, 7).move(x, 3.3, .5), "brass") for x in (-3.65, 3.65)]
    for s in (-1, 1): g = grid(lambda u, v: (s * (3.4 - 1.5 * u), 3.25 - 7.6 * v, .5 + .14 * math.sin(26 * u) * (.5 + .5 * v)), 48, 10); q = g.copy(); q._flip(); q.V = q.V - [0, 0, .03]; n = fnormals(g.V[g.F]); (g._flip(), q._flip()) if n[:, 2].sum() < 0 else None; Wn.add(g, "curtain"); Wn.add(q, "curtain")
    m.merge(Wn, (5.6, 5.9, -7))
    return m


STRAW = (0.48, 1.20, -0.62)                                          # where the cup's straw ends, from the cup's middle
mat("bt_cup", "#F4FAFF", blend=True, alpha=.20, spec=1, power=90, noShadow=True); mat("bt_tea", "#D9A877", spec=.4); mat("bt_foam", "#F6E7D2"); mat("bt_lid", "#F7FAFC", blend=True, alpha=.34, spec=1, power=90, noShadow=True); mat("bt_rim", "#FFFFFF", spec=.6)
mat("bt_pearl", "#2B1710", spec=.9); mat("bt_straw", "#FF6F9C", spec=.4); mat("bt_sleeve", "#FFFFFF", tex=T + "cup.jpg", tile=1); mat("tissue", "#FFFFFF", spec=0, normal="linen_n.jpg", tile=.5, bump=.25)


def cup():
    """a takeaway cup of milk tea: clear cup, tea with a foam top, pearls at the bottom, printed sleeve, dome lid, fat straw"""
    m = Model(); R = random.Random(3); r = lambda y: .355 + .135 * (y + .62) / 1.14
    m.add(lathe([(0, -.62), (.335, -.62), (.355, -.60), (r(.5), .5)], 36), "bt_cup"); m.add(lathe([(0, -.59), (r(-.58) - .03, -.58), (r(.24) - .03, .24), (0, .24)], 32), "bt_tea"); m.add(lathe([(r(.24) - .028, .235), (r(.36) - .028, .36), (0, .37)], 32), "bt_foam")
    for k in range(46): a, y = R.uniform(0, 2 * PI), -.53 + abs(R.gauss(0, .11)); q = r(y) - .055; m.add(sphere(.052, None, None, 9, 7).move(q * math.sin(a), y, q * math.cos(a)), "bt_pearl")
    def sleeve(u, v):
        a = 2 * PI * u; y = -.34 + .46 * v; return (r(y) + .012) * math.sin(a), y, (r(y) + .012) * math.cos(a)
    g = grid(sleeve, 48, 2); g.uv = np.array([[[u % 1.0001, v] for u, v in t] for t in np.stack([np.arctan2(g.V[g.F][..., 0], g.V[g.F][..., 2]) / (2 * PI) % 1, (g.V[g.F][..., 1] + .34) / .46], -1)]); d = g.uv[..., 0]; g.uv[..., 0] = np.where((d.max(1) - d.min(1) > .5)[:, None] & (d < .5), d + 1, d); n = fnormals(g.V[g.F]); c = g.V[g.F].mean(1); g._flip() if (n * (c * [1, 0, 1])).sum() < 0 else None; m.add(g, "bt_sleeve")
    m.add(torus(r(.5) + .01, .032, 36, 8).move(0, .50, 0), "bt_rim"); m.add(lathe([(r(.5) + .02, .52), (.47, .60), (.41, .72), (.29, .82), (.15, .86)], 32), "bt_lid"); m.add(torus(.15, .018, 20, 6).move(0, .86, 0), "bt_rim")
    x, y, z = STRAW; m.add(tube([(-.03, -.50, .04), (.03, .55, 0), (.06, .92, -.03), (.16, 1.04, -.18), (x, y, z)], .068, 14), "bt_straw"); [m.add(torus(.072, .012, 14, 5).rot(8, 0, 0).move(.055 + .004 * k, .86 + .03 * k, -.024 - .004 * k), "bt_straw") for k in range(4)]
    return m


def tissue():
    """a crumpled tissue pressed under the nose: pinched at the top, fanning out in soft folds"""
    m = Model()
    for s, l, q in ((0, .52, 0), (1, .40, 1.4), (-1, .44, 2.6)):
        def f(u, v):
            w = .10 + .30 * v ** .8; x = (u - .5) * 2 * w + .13 * s * v; return x, .05 - l * v + .03 * math.sin(7 * u + q) * v, .05 + .045 * math.sin(11 * u + q) * (.3 + v) + .16 * v - .05 * abs(s)
        m.add(sheet(f, 22, 12, .018), "tissue")
    m.add(sphere(.11, .07, .07, 12, 8).move(0, .05, .05), "tissue"); return m


BUILD = {"ground": ground, "near": lambda: rowof(NEAR[:4]), "near2": lambda: rowof(NEAR[4:]), "far": lambda: rowof(FARS[:4], True), "far2": lambda: rowof(FARS[4:], True), "things": things, "end": end, "boba": boba, "lift": lift, "bath": bath, "bed": bed, "cup": cup, "tissue": tissue}


def rowof(L, far=False):
    m = Model()
    for i, (x, k) in enumerate(L): m.merge(house(**k, sides=max([q[1]['h'] for q in L[max(0, i - 1):i + 2] if q[1] is not k] + [0]) + 2), (x, 0, FAR if far else FRONT), 0 if far else 180)
    return m


def PROPS(name, ox=0.0):
    P = lambda f, **k: {"model": f"/assets/night/{f}.glb", "size": [1, 1, 1], "pos": [ox, 0, 0], "noContact": True, **k}
    if name == "street": return [P(f, **({"noShadow": True} if f in ("end", "far2", "near2", "ground") else {})) for f in ("ground", "near", "near2", "far", "far2", "things", "end")]
    return [P(name)]


if __name__ == "__main__":
    from multiprocessing import Pool
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or list(BUILD)
    def one(n): m = BUILD[n](); m.save(f"assets/night/{n}.glb"); print(n, m.tris(), [round(float(v), 1) for v in np.concatenate(m.bounds())], flush=True); zfight(m, name=n, limit=6, area=.05) if "--zf" in sys.argv else None
    with Pool(4) as p:
        import builtins; builtins._one = one
        import multiprocessing as mp; ps = [mp.Process(target=one, args=(n,)) for n in names]; [q.start() for q in ps]; [q.join() for q in ps]
