"""Plate of spaghetti: assets/props/spaghetti.glb (python3 tools/make_spaghetti.py)
Origin on the table under the middle of the plate, y up, plate 2.2 studs wide. Long swirled noodles (stained by the sauce near the middle),
a lumpy tomato sauce, three meatballs and basil."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_slipper import Part, write_glb  # noqa: E402
from make_phone import flat, png  # noqa: E402
from make_waiter import tube  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "props", "spaghetti.glb")
R = random.Random(11)
RN, HN, Y0 = .86, .5, .11                                # the nest: radius, height, where it sits


def dome(r):
    return Y0 + HN * max(0.0, 1 - (r / RN) ** 2.3) ** .8


def lathe(part, prof, n=56):
    """prof: (radius, y) from the bottom middle, round the outside, to the top middle."""
    idx = [[part.add([r * math.cos(2 * math.pi * k / n), y, r * math.sin(2 * math.pi * k / n)], (k / n, i / (len(prof) - 1))) for k in range(n)] for i, (r, y) in enumerate(prof)]
    for i in range(len(prof) - 1):
        for k in range(n):
            q = (k + 1) % n; part.quad(idx[i][k], idx[i][q], idx[i + 1][q], idx[i + 1][k])


def blob(part, c, rad, fn, n=26, m=16, uv=1.0):
    """A lumpy ball: fn(direction) scales the radius."""
    idx = []
    for i in range(m + 1):
        a = math.pi * i / m; row = []
        for k in range(n + 1):
            b = 2 * math.pi * (k % n) / n; d = np.array([math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)])
            row.append(part.add(list(np.array(c) + np.array(rad) * d * fn(d)), (uv * k / n, uv * i / m)))
        idx.append(row)
    for i in range(m):
        for k in range(n):
            part.quad(idx[i][k], idx[i][k + 1], idx[i + 1][k + 1], idx[i + 1][k])


def lumps(seed, amp, f=5.0):
    q = random.Random(seed); w = [(np.array([q.uniform(-f, f) for _ in range(3)]), q.uniform(0, 6.3)) for _ in range(7)]
    return lambda d: 1 + amp * sum(math.sin(float(v @ d) + p) for v, p in w) / 2.6


def speckle(base, spots, n=900, size=(1, 4), seed=1):
    q = random.Random(seed); im = Image.new("RGB", (256, 256), base); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, r = q.uniform(0, 256), q.uniform(0, 256), q.uniform(*size); d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=q.choice(spots))
    return png(im.filter(ImageFilter.GaussianBlur(.7)))


# plate: a foot, a wide rim, a shallow well
plate = Part()
lathe(plate, [(0, .012), (.6, .012), (.64, .03), (1.0, .125), (1.09, .15), (1.1, .165), (1.085, .178), (.86, .12), (.78, .085), (0, .08)])
line = Part(); lathe(line, [(1.0, .152), (1.0, .1605), (1.035, .1695), (1.035, .16)])   # the red line on the rim

# noodles: long arcs of circles set off the middle, lying on the dome and weaving over each other
noodle = Part(); core = Part()
blob(core, [0, Y0, 0], [RN * .8, HN * .84, RN * .8], lambda d: 1)


def strand(pts, rad):
    k = len(noodle.P); tube(noodle, pts, [rad] * len(pts), n=7)
    for j in range(k, len(noodle.P)):                    # u: how far from the sauce (stained orange next to it)
        p = noodle.P[j]; noodle.UV[j] = (min(.99, max(.01, (math.hypot(p[0], p[2]) - .1) / .62 + STAIN)), .5)


for i in range(165):
    STAIN = R.uniform(-.18, .22); rad = R.uniform(.024, .031)
    off = RN * .62 * math.sqrt(R.random()); a0 = R.uniform(0, 6.283); cx, cz = off * math.cos(a0), off * math.sin(a0)
    ro = R.uniform(.16, max(.2, RN * .97 - off)); s0 = R.uniform(0, 6.283); sweep = R.uniform(2.0, 5.2) * R.choice((-1, 1)); n = int(10 + abs(sweep) * ro * 16)
    ph, wf, lift = R.uniform(0, 6.283), R.uniform(3, 6), R.uniform(-.035, .045); drift = R.uniform(-.12, .12); pts = []
    for k in range(n + 1):
        u = k / n; a = s0 + sweep * u; q = ro * (1 + drift * u) + .02 * math.sin(wf * a + ph)
        x, z = cx + q * math.cos(a), cz + q * math.sin(a); r = math.hypot(x, z)
        if r > RN * 1.02:
            x, z = x * RN * 1.02 / r, z * RN * 1.02 / r; r = RN * 1.02
        pts.append([x, max(.115, dome(r) + lift + .022 * math.sin(wf * 1.7 * a + ph)), z])
    strand(pts, rad)
for i in range(12):                                      # a few ends hanging out onto the rim
    STAIN = .3; a = i * 6.283 / 12 + R.uniform(-.2, .2); b = R.uniform(.5, 1.0) * R.choice((-1, 1)); far = R.uniform(.92, 1.02); pts = []
    for k in range(13):
        u = k / 12; r = .5 + (far - .5) * math.sin(u * math.pi / 2); t = a + b * u * u
        pts.append([r * math.cos(t), max(dome(r) + .03, .1 + max(0, r - .78) * .27 + .032), r * math.sin(t)])
    strand(pts, .027)
gr = Image.new("RGB", (256, 8)); c0, c1, c2 = (np.array(c, float) for c in ((212, 88, 30), (242, 172, 66), (250, 206, 100)))
for x in range(256):
    u = x / 255; c = c0 + (c1 - c0) * min(1, u / .4) if u < .4 else c1 + (c2 - c1) * min(1, (u - .4) / .35)
    for y in range(8):
        gr.putpixel((x, y), tuple(int(v) for v in c))

# sauce: a sheet over the top of the nest with an uneven edge, thick in the middle, tucked in at the rim
sauce = Part(); NA, NR = 72, 14
edge = [.44 + .06 * math.sin(3 * a + .6) + .05 * math.sin(5 * a + 2) + .035 * math.sin(9 * a + 1) for a in (2 * math.pi * k / NA for k in range(NA))]
idx = []
for i in range(NR + 1):
    u = i / NR; row = []
    for k in range(NA):
        a = 2 * math.pi * k / NA; r = edge[k] * u; x, z = r * math.cos(a), r * math.sin(a)
        h = .085 * (1 - u ** 5) - .05 * u ** 8 + .014 * math.sin(17 * x + 3 * math.sin(9 * z)) * math.sin(19 * z + 1) * (1 - u ** 3)
        row.append(sauce.add([x, dome(r) + h, z], (.5 + x, .5 + z)))
    idx.append(row)
for i in range(NR):
    for k in range(NA):
        q = (k + 1) % NA; sauce.quad(idx[i + 1][k], idx[i + 1][q], idx[i][q], idx[i][k])
for i in range(26):                                      # tomato chunks
    a, r = R.uniform(0, 6.283), .4 * math.sqrt(R.random()); blob(sauce, [r * math.cos(a), dome(r) + .075, r * math.sin(a)], [R.uniform(.03, .06), .03, R.uniform(.03, .06)], lumps(i, .18), 9, 6, .2)

balls, glaze, leaf = Part(), Part(), Part()
for i, (x, z, r, y) in enumerate(((-.23, .16, .205, .76), (.23, .14, .2, .75), (.0, -.21, .21, .78))):
    f = lumps(40 + i, .055, 7); blob(balls, [x, y, z], [r] * 3, f, 30, 20)
    g = lumps(60 + i, .5, 3)                             # sauce running down from the top of each ball
    blob(glaze, [x, y, z], [r] * 3, lambda d, f=f, g=g: f(d) * (1.035 if d[1] > .42 + .3 * (g(d) - 1) else .93), 40, 30)
for x, y, z, a, s, tilt in ((.02, .99, .03, .5, .17, .25), (-.1, .985, -.03, 2.7, .15, .2), (.07, .985, -.1, 4.6, .14, .3)):
    M = 8; rows = []                                     # basil: a pointed oval, folded along its middle
    for i in range(M + 1):
        u = i / M; w = .52 * math.sin(math.pi * u ** .8) * (1 - .25 * u); row = []
        for j in (-1, -.5, 0, .5, 1):
            lx, lz, ly = j * w * s, u * s * 1.7, tilt * s * math.sin(u * 2.2) + .22 * s * abs(j) * w * 2
            row.append(leaf.add([x + lx * math.cos(a) + lz * math.sin(a), y + ly, z - lx * math.sin(a) + lz * math.cos(a)], (.5 + j / 2, u)))
        rows.append(row)
    for i in range(M):
        for j in range(4):
            p, q, r_, t = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
            leaf.quad(p, q, r_, t)
lt = Image.new("RGB", (64, 64), "#3F8A2E"); d = ImageDraw.Draw(lt); d.line([32, 0, 32, 64], fill="#7DBB55", width=4)
for y in range(6, 64, 10):
    d.line([32, y, 4, y + 12], fill="#5BA043", width=2); d.line([32, y, 60, y + 12], fill="#5BA043", width=2)
parts = [(plate, flat("#FFFFFF")), (line, flat("#B5352A")), (core, flat("#D9A84E")), (noodle, png(gr)), (sauce, speckle("#C22A14", ["#D63A1C", "#A81F0F", "#E0502A", "#8F1A0D"])),
         (balls, speckle("#7A4526", ["#5E321A", "#8F5733", "#4C2814", "#A0683F"], 1500)), (glaze, speckle("#C42C15", ["#D63A1C", "#A81F0F"], 400)), (leaf, png(lt))]

if __name__ == "__main__":
    write_glb(OUT, [(p, t, p.P, p.normals()) for p, t in parts])
    print("triangles", sum(len(p.I) // 3 for p, _ in parts))
