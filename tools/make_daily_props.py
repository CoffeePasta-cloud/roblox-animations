"""Everyday props for the daily-life short: .venv/bin/python tools/make_daily_props.py
assets/props/daily/  in the hand:   toothbrush (along +x, origin at the grip), foam (round the mouth), fork (along +y, a bite of pancake on it),
                                    spoon (rice on it), mug, newspaper, dumbbell (handle along x)
                     on the body:   backpack ("root" joint, "at": [0, 0, 0]), headband ("neck" joint, "at": [0, 0, 0])
                     on a table:    pancakes, eggs, juice, chicken, rice, soup, laptop (keyboard half, front edge toward +z), paper_ball
                     backdrops:     sky_sunset, sky_night, sky_day (120 x 70 studs, facing +z; give them "glow": true)
                     pictures:      code.png (mirrored code, for an overlay), poster.png, worksheet.png"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_home_props import ball, tube  # noqa: E402
from make_memory_props import PROPS, face4, finish, grid  # noqa: E402
from make_memory_props import flat as flat0, png as png0  # noqa: E402
from make_slipper import Part  # noqa: E402

PI, TAU = math.pi, 2 * math.pi
OUT = os.path.join(PROPS, "daily")
os.makedirs(OUT, exist_ok=True)


def lift(im, g=2.2):
    """The engine linearises pictures once more than plain colours: brighten them first, so they come out as drawn."""
    return im.convert("RGB").point([round(255 * (i / 255) ** (1 / g)) for i in range(256)] * 3)


def flat(c):
    return flat0("#" + "".join(f"{round(255 * (int(c[i:i + 2], 16) / 255) ** (1 / 2.0)):02x}" for i in (1, 3, 5)))


def png(im):
    return png0(lift(im, 1.9))


class Model:
    """Parts by colour (or picture); every shape goes into the part of its colour."""

    def __init__(self):
        self.p = {}

    def __getitem__(self, c):
        return self.p.setdefault(c, Part())

    def box(self, c, x0, x1, y0, y1, z0, z1):
        v = lambda a, b, d: (x1 if a else x0, y1 if b else y0, z1 if d else z0)
        for q in (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)), ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)),
                  ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))):
            face4(self[c], [v(*k) for k in q])

    def rbox(self, c, ctr, half, r, n=5):
        """A soft (super-ellipsoid) box."""
        e = r
        sg = lambda w, m: math.copysign(abs(w) ** m, w)
        grid(self[c], lambda u, v: (ctr[0] + half[0] * sg(math.cos(PI * (v - .5)), e) * sg(math.sin(TAU * u), e), ctr[1] + half[1] * sg(math.sin(PI * (v - .5)), e),
                                    ctr[2] + half[2] * sg(math.cos(PI * (v - .5)), e) * sg(math.cos(TAU * u), e)), 8 * n, 4 * n, both=False)

    def turned(self, c, prof, ctr=(0, 0, 0), n=28):
        """A lathe shape about y: prof = [(radius, y), ...] from the bottom up (outside)."""
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            grid(self[c], lambda u, v: (ctr[0] + (r0 + (r1 - r0) * v) * math.sin(TAU * u), ctr[1] + y0 + (y1 - y0) * v, ctr[2] + (r0 + (r1 - r0) * v) * math.cos(TAU * u)), n, 1, both=False)

    def ball(self, c, ctr, r, sy=1.0, **k):
        ball(self[c], ctr, r, sy=sy, **k)

    def tube(self, c, path, r, nu=10):
        tube(self[c], path, r, nu)

    def save(self, name):
        finish(os.path.join(OUT, name + ".glb"), [(p, flat(c) if isinstance(c, str) else c, ) for c, p in self.p.items()])


def toothbrush():
    m = Model()
    m.tube("#2FA9E0", [[-0.75, 0, 0], [-0.2, 0.02, 0], [0.3, 0, 0], [0.7, 0.02, 0], [1.05, 0.0, 0]], [0.07, 0.085, 0.07, 0.045, 0.05])
    m.tube("#FFFFFF", [[-0.45, 0.01, 0], [-0.3, 0.015, 0], [-0.1, 0.02, 0]], [0.09, 0.098, 0.09])
    m.box("#2FA9E0", 0.98, 1.42, -0.05, 0.05, -0.09, 0.09)
    for i in range(6):
        for j in range(3):
            x, z = 1.0 + i * 0.07, -0.06 + j * 0.06
            m.box("#F7FBFF" if (i + j) % 2 else "#7FD4F5", x - 0.026, x + 0.026, z - 0.024, z + 0.024, -0.30, -0.09)
    m.save("toothbrush")
    f, R = Model(), random.Random(4)
    for k in range(26):                                                               # thick along the lower lip and up the corners, the mouth itself free
        a = PI + PI * k / 25; q = abs(math.cos(a))
        f.ball("#FFFFFF", [0.33 * math.cos(a) + R.uniform(-.02, .02), 0.03 + 0.13 * math.sin(a) + R.uniform(-.03, .03), R.uniform(-0.05, 0.0)], R.uniform(0.065, 0.085) - .025 * q, nu=12, nv=8)
    for x, y, r in ((0.10, -0.2, 0.08), (0.12, -0.29, 0.06), (0.125, -0.36, 0.045), (-0.16, -0.17, 0.07)):
        f.ball("#FFFFFF", [x, y, 0.02], r, nu=10, nv=7)
    f.save("foam")


def cutlery():
    m = Model(); S = "#D6D9DE"
    m.tube(S, [[0, -0.75, 0], [0, -0.3, 0.01], [0, 0.2, 0], [0, 0.55, 0.03]], [0.055, 0.05, 0.035, 0.045])
    m.box(S, -0.13, 0.13, 0.53, 0.66, 0.0, 0.05)
    for i in range(4):
        x = -0.11 + i * 0.0733; m.box(S, x - 0.018, x + 0.018, 0.64, 0.98, 0.0, 0.05)
    for k, c in enumerate(("#E3A85A", "#F2CE8C", "#E3A85A")):
        m.box(c, -0.17, 0.17, 0.76, 1.02, -0.09 + k * 0.08, -0.02 + k * 0.08)
    m.box("#7A3E12", -0.13, 0.13, 0.80, 0.98, 0.14, 0.165)
    m.save("fork"); b = Model()                                                       # the same fork, eaten clean
    b.p[S] = m.p[S]; b.save("fork_clean")
    s = Model()
    s.tube(S, [[0, -0.75, 0], [0, -0.3, 0.01], [0, 0.2, 0], [0, 0.6, 0.03]], [0.055, 0.05, 0.035, 0.045])
    grid(s[S], lambda u, v: (0.19 * v * math.sin(TAU * u), 0.78 + 0.26 * v * math.cos(TAU * u), -0.02 + 0.09 * v * v), 20, 5)
    b = Model(); b.p[S] = s.p[S]; b.save("spoon_clean")
    R = random.Random(2)
    for _ in range(26):
        a, r = R.uniform(0, TAU), 0.13 * math.sqrt(R.random())
        s.ball("#FFFDF6", [r * math.sin(a), 0.78 + 1.3 * r * math.cos(a), 0.05 + R.uniform(0, 0.08)], 0.045, nu=7, nv=5)
    s.save("spoon")


def cup(name, body, drink):
    m = Model()
    m.turned(body, [(0, 0), (0.26, 0), (0.31, 0.06), (0.31, 0.62), (0.28, 0.62), (0.28, 0.5)]); m.turned(drink, [(0.28, 0.52), (0, 0.52)])
    a = np.linspace(-1.35, 1.35, 12); m.tube(body, [[0.3 + 0.2 * math.cos(q), 0.32 + 0.19 * math.sin(q), 0] for q in a], 0.045)
    m.save(name)


def newspaper():
    w, h = 460, 620; im = Image.new("RGB", (w, h), "#ECE8DC"); d = ImageDraw.Draw(im); R = random.Random(5)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 54) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") else ImageFont.load_default(54)
    d.text((w / 2, 48), "DAILY NOOB", fill="#1E1C1A", font=F, anchor="mm"); d.line([20, 86, w - 20, 86], fill="#1E1C1A", width=4)
    d.rectangle([26, 104, 270, 280], fill="#8E8A80"); d.ellipse([110, 130, 190, 210], fill="#3A3835"); d.rectangle([90, 215, 210, 280], fill="#3A3835")
    for cx in (26, 170, 314):
        y = 300 if cx < 280 else 104
        while y < h - 20:
            d.rectangle([cx, y, cx + R.choice((118, 118, 112, 80)), y + 5], fill="#77736A"); y += 13
    front = png(im.transpose(Image.FLIP_LEFT_RIGHT))                                  # the page away from the reader
    m = Model()
    for s in (-1, 1):
        for back in (False, True):                                                    # two leaves, opened a little
            pts = [(0, -1.0, 0), (s * 1.45, -1.0, -0.35), (s * 1.45, 1.0, -0.35), (0, 1.0, 0)]
            if (s < 0) != back:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            uv = ((0, 1), (1, 1), (1, 0), (0, 0))
            pts = [(x, y, z + (-0.012 if back else 0.012)) for x, y, z in pts]
            face4(m[png(im)], pts, uv)
    m.save("newspaper")


def dumbbell():
    m = Model()
    def cyl(c, x0, x1, r, n=24):
        ring = lambda x: [(x, r * math.cos(TAU * k / n), r * math.sin(TAU * k / n)) for k in range(n)]
        A, B = ring(x0), ring(x1)
        grid(m[c], lambda u, v: (x0 + (x1 - x0) * v, r * math.cos(TAU * u), r * math.sin(TAU * u)), n, 1)
        grid(m[c], lambda u, v: (x0, v * r * math.cos(TAU * u), v * r * math.sin(TAU * u)), n, 1); grid(m[c], lambda u, v: (x1, v * r * math.cos(TAU * u), v * r * math.sin(TAU * u)), n, 1)
    cyl("#C9CDD2", -0.95, 0.95, 0.09)
    for s in (-1, 1):
        for a, b, r, c in ((0.62, 0.74, 0.66, "#2B2D31"), (0.77, 0.89, 0.56, "#D8342B"), (0.92, 1.0, 0.36, "#2B2D31")):
            cyl(c, *sorted((s * a, s * b)), r)
        cyl("#8F949B", *sorted((s * 1.0, s * 1.1)), 0.14)
    m.save("dumbbell")


def backpack():                                                        # root joint: the chest centre is the origin, back plane z = -0.5
    m = Model(); C, D = "#D9432F", "#A92F20"
    m.rbox(C, (0, 0.05, -0.98), (0.98, 1.1, 0.5), 0.45); m.rbox(D, (0, -0.4, -1.42), (0.72, 0.5, 0.24), 0.45)
    m.box("#F2C230", -0.6, 0.6, -0.12, -0.06, -1.68, -1.6)
    a = np.linspace(0, PI, 9); m.tube("#333333", [[0.25 * math.cos(q), 1.1 + 0.22 * math.sin(q), -0.85] for q in a], 0.05)
    for s in (-1, 1):                                                  # straps over the shoulders, down the chest and back under the arms
        x0, x1 = sorted((s * 0.52, s * 0.86))
        m.box(D, x0, x1, 1.0, 1.09, -0.62, 0.6); m.box(D, x0, x1, -0.55, 1.05, 0.5, 0.6)
        m.box("#333333", x0 - 0.02, x1 + 0.02, -0.1, 0.06, 0.59, 0.64); m.box(D, x0, x1, -0.62, -0.52, 0.42, 0.6)
    m.save("backpack")
    h = Model()
    grid(h["#E23B32"], lambda u, v: (0.655 * math.sin(TAU * u), 0.86 + 0.2 * v, 0.655 * math.cos(TAU * u)), 40, 2)
    grid(h["#FFFFFF"], lambda u, v: (0.662 * math.sin(TAU * u), 0.93 + 0.055 * v, 0.662 * math.cos(TAU * u)), 40, 1)
    h.save("headband")


def food():
    R = random.Random(8)
    m = Model(); m.turned("#F4F4F1", [(0, 0), (0.6, 0), (0.98, 0.12), (0.95, 0.14), (0.62, 0.05), (0, 0.05)])
    for k in range(4):
        y, r, x = 0.05 + 0.13 * k, 0.62 - 0.02 * k, R.uniform(-.04, .04); c = "#D8964A" if k % 2 == 0 else "#E2A65C"
        m.turned(c, [(0, y), (r - 0.05, y), (r, y + 0.06), (r - 0.05, y + 0.12), (0, y + 0.13)], (x, 0, 0))
    m.turned("#7A3E12", [(0, 0.575), (0.4, 0.575), (0.42, 0.59), (0.38, 0.6), (0, 0.6)], n=24)
    for a in (0.4, 1.7, 3.0, 4.6):
        m.tube("#7A3E12", [[0.38 * math.sin(a), 0.59, 0.38 * math.cos(a)], [0.6 * math.sin(a), 0.55, 0.6 * math.cos(a)], [0.65 * math.sin(a), 0.3, 0.65 * math.cos(a)]], 0.05)
    m.box("#FFE27A", -0.15, 0.13, 0.6, 0.74, -0.13, 0.13); m.save("pancakes")
    m = Model(); m.turned("#F4F4F1", [(0, 0), (0.6, 0), (0.98, 0.12), (0.95, 0.14), (0.62, 0.05), (0, 0.05)])
    for x, z in ((-0.28, 0.12), (0.22, 0.25)):
        m.turned("#FFFFFF", [(0, 0.05), (0.3, 0.05), (0.31, 0.08), (0, 0.1)], (x, 0, z)); m.ball("#FFB81C", (x, 0.1, z), 0.13, 0.6)
    for k in range(3):
        m.box("#C2452F", -0.5, 0.5, 0.06 + k * 0.03, 0.1 + k * 0.03, -0.5 + k * 0.13, -0.4 + k * 0.13); m.box("#F0B9A0", -0.5, 0.5, 0.065 + k * 0.03, 0.105 + k * 0.03, -0.46 + k * 0.13, -0.435 + k * 0.13)
    m.save("eggs")
    m = Model(); m.turned("#FF9F1C", [(0.215, 0.05), (0.25, 0.6), (0, 0.6)]); m.turned("#EAF6FA", [(0, 0), (0.22, 0), (0.225, 0.05), (0.215, 0.05)]); m.turned("#EAF6FA", [(0.25, 0.6), (0.262, 0.8), (0.245, 0.8), (0.236, 0.6)]); m.save("juice")
    m = Model(); m.turned("#EFE9DD", [(0, 0), (1.1, 0), (1.5, 0.14), (1.45, 0.17), (1.1, 0.06), (0, 0.06)])
    m.rbox("#B9682A", (0, 0.52, 0), (0.88, 0.5, 0.66), 0.8)
    for s in (-1, 1):
        m.rbox("#A85A22", (0.42, 0.5, s * 0.6), (0.46, 0.3, 0.25), 0.8); m.tube("#A85A22", [[0.7, 0.62, s * 0.55], [0.95, 0.78, s * 0.42], [1.15, 0.86, s * 0.36]], [0.16, 0.1, 0.07])
        m.ball("#FFF6E4", (1.2, 0.93, s * 0.36), 0.09); m.ball("#FFF6E4", (1.24, 0.82, s * 0.36), 0.08); m.rbox("#A85A22", (-0.25, 0.62, s * 0.62), (0.32, 0.13, 0.13), 0.8)
    for k in range(16):
        a = TAU * k / 16; m.ball(("#5C9A3B", "#79B34E", "#E8562E")[k % 3], (1.15 * math.cos(a), 0.17, 0.95 * math.sin(a)), 0.16, 0.7)
    m.save("chicken")
    m = Model(); m.turned("#3D6FA8", [(0, 0), (0.25, 0), (0.27, 0.08), (0.52, 0.42), (0.48, 0.42), (0.3, 0.2)])
    for _ in range(150):
        a, r = R.uniform(0, TAU), 0.44 * math.sqrt(R.random()); m.ball("#FFFDF6", (r * math.sin(a), 0.4 + 0.22 * math.sqrt(max(0, 1 - (r / 0.47) ** 2)), r * math.cos(a)), 0.055, nu=6, nv=5)
    m.save("rice")
    m = Model(); m.turned("#B5482F", [(0, 0), (0.35, 0), (0.38, 0.1), (0.72, 0.5), (0.67, 0.5), (0.6, 0.4)]); m.turned("#E08A2E", [(0.63, 0.42), (0, 0.43)])
    for _ in range(12):
        a, r = R.uniform(0, TAU), 0.5 * math.sqrt(R.random()); m.ball(R.choice(("#5C9A3B", "#F2E3B6", "#D94A2B")), (r * math.sin(a), 0.43, r * math.cos(a)), 0.09, 0.5, nu=8, nv=6)
    m.save("soup")
    m = Model(); P = Part(); N = 14
    rad = [[0.24 * (1 + R.uniform(-.24, .16)) for _ in range(N)] for _ in range(9)]
    def f(u, v):
        i, j = int(round(u * N)) % N, int(round(v * 8)); r = rad[j if 0 < j < 8 else 0][i if 0 < j < 8 else 0]; b = PI * (v - .5)
        return (r * math.cos(b) * math.sin(TAU * u), r * math.sin(b), r * math.cos(b) * math.cos(TAU * u))
    for j in range(8):                                                 # flat, crumpled facets
        for i in range(N):
            a, b, c, d = f(i / N, j / 8), f((i + 1) / N, j / 8), f((i + 1) / N, (j + 1) / 8), f(i / N, (j + 1) / 8); face4(m["#F6F4EC"], [a, b, c, d])
    m.save("paper_ball")


def laptop():                                                          # the keyboard half, 2.7 wide x 1.75 deep, hinge at z = 0, front edge at z = 1.75
    m = Model(); m.box("#9AA0A8", -1.35, 1.35, 0, 0.1, 0, 1.75); m.box("#2A2D33", -1.2, 1.2, 0.1, 0.105, 0.14, 1.06)
    for r in range(5):
        z = 0.17 + r * 0.175; n = (13, 13, 12, 11, 7)[r]; x = -1.17
        ws = [2.34 / n] * n if r < 4 else [0.2, 0.2, 0.2, 1.1, 0.2, 0.22, 0.22]
        for w in ws:
            m.box("#4C515B", x + 0.015, x + w - 0.015, 0.105, 0.135, z, z + 0.15); x += w
    m.box("#838991", -0.42, 0.42, 0.1, 0.106, 1.16, 1.66); m.save("laptop")


def sky(name, stops, extra=None):
    w, h = 960, 560; ys = np.linspace(0, 1, h); C = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], float); X = [s for s, _ in stops]
    im = Image.fromarray(np.repeat(np.stack([np.interp(ys, X, C[:, k]) for k in range(3)], 1)[:, None], w, 1).round().astype(np.uint8)).convert("RGBA")
    if extra:
        im = extra(im)
    m = Model(); face4(m[png(im.convert("RGB"))], [(-60, -35, 0), (60, -35, 0), (60, 35, 0), (-60, 35, 0)], both=True); m.save(name)


def glow(im, x, y, r, col, a, blur):
    g = Image.new("RGBA", im.size, col + "00"); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + f"{a:02x}"); return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(blur)))


def clouds(im, cols, seed, y0, y1, n, a=200):
    R = random.Random(seed)
    for _ in range(n):
        x, y, L = R.uniform(0, im.width), R.uniform(y0, y1), R.uniform(60, 190); g = Image.new("RGBA", im.size, cols[0] + "00"); d = ImageDraw.Draw(g); c = R.choice(cols)
        for k in range(9):
            q = R.uniform(-1, 1); r = 16 * (1 - q * q) + 6; d.ellipse([x + q * L / 1.6 - r * 1.8, y - r + R.uniform(-4, 2), x + q * L / 1.6 + r * 1.8, y + r * 0.6], fill=c + f"{a:02x}")
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(3)))
    return im


def skies():
    def sunset(im):
        im = glow(im, 610, 330, 150, "#FFD27A", 150, 60); im = glow(im, 610, 330, 58, "#FFF1C2", 255, 4); return clouds(im, ["#F7936B", "#E46B6A", "#FFC08A"], 3, 60, 300, 13)
    def night(im):
        R = random.Random(9); d = ImageDraw.Draw(im)
        for _ in range(230):
            x, y, r = R.uniform(0, 960), R.uniform(0, 430), R.choice((0.8, 1, 1.4, 2)); d.ellipse([x - r, y - r, x + r, y + r], fill="#E8EEFF")
        im = glow(im, 480, 235, 60, "#9DB8FF", 120, 34); return glow(im, 480, 235, 25, "#FFFBE8", 255, 1.2)
    sky("sky_sunset", [(0, "#5B4A8C"), (0.3, "#B4577F"), (0.5, "#F07A52"), (0.64, "#FFB057"), (1, "#FFD98C")], sunset)
    sky("sky_night", [(0, "#060A1E"), (0.6, "#132048"), (1, "#24386B")], night)
    sky("sky_day", [(0, "#4E9BE0"), (0.5, "#9FD0F2"), (0.75, "#E4F2F8"), (1, "#FFF3DC")], lambda im: clouds(im, ["#FFFFFF", "#F4F8FC"], 6, 90, 330, 9, 230))


def pictures():
    F = lambda s, b=True: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSansMono{'-Bold' if b else ''}.ttf", s)
    code = """import life
from noob import Brain, Snack

class DailyLife(Loop):
    def __init__(self):
        self.energy = 3
        self.face = "-_-"

    def wake_up(self):
        while self.sleepy:
            self.alarm.snooze()
        return self.face

    def school(self, hours=8):
        for h in range(hours):
            self.write(h)
            self.energy -= 0.3

    def code(self):
        bugs = 99
        while bugs > 0:
            bugs = fix(bugs) + 1
            print("why", self.face)

    def lift(self, kg=100):
        reps = 0
        while reps < 12:
            reps += 1

if __name__ == "__main__":
    noob = DailyLife()
    while True:
        noob.wake_up()
        noob.school()
        noob.code()
        noob.lift()
        noob.sleep()

# TODO: smile
def smile(self):
    raise NotImplementedError
""".split("\n")
    kw = {"import", "from", "class", "def", "while", "for", "return", "if", "in", "raise", "print", "True"}
    im = Image.new("RGB", (1080, 2500), "#000000"); d = ImageDraw.Draw(im); f = F(34)
    for i, ln in enumerate(code + code[:6]):
        x, y = 100, 30 + i * 52; d.text((30, y), f"{i + 1:>2}", fill="#2E4A6E", font=f)
        for tok in __import__("re").findall(r"\s+|\w+|[^\w\s]+", ln):
            c = "#FF7AC6" if tok in kw else "#8BE9FD" if tok[:1].isupper() else "#FFD479" if tok.isdigit() else "#6CFF9B" if '"' in ln and tok in ("why", "_", "-", '"-', '-"', "__main__") else "#BFD9FF"
            d.text((x, y), tok, fill=c, font=f); x += d.textlength(tok, font=f)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(OUT, "code.png"))
    im = Image.new("RGB", (600, 800), "#14161B"); d = ImageDraw.Draw(im); d.rectangle([20, 20, 580, 780], outline="#F2C230", width=10)
    Fz = lambda s: ImageFont.truetype(os.path.join(os.path.dirname(OUT), "..", "..", "none"), s)
    g = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120)
    d.text((300, 150), "NO", font=g, fill="#FFFFFF", anchor="mm"); d.text((300, 280), "PAIN", font=g, fill="#E23B32", anchor="mm"); d.text((300, 450), "NO", font=g, fill="#FFFFFF", anchor="mm"); d.text((300, 580), "GAIN", font=g, fill="#F2C230", anchor="mm")
    d.rectangle([170, 690, 430, 704], fill="#FFFFFF")
    for s in (-1, 1):
        d.rectangle([300 + s * 130 - 14, 655, 300 + s * 130 + 14, 739], fill="#FFFFFF"); d.rectangle([300 + s * 165 - 10, 670, 300 + s * 165 + 10, 724], fill="#FFFFFF")
    lift(im.transpose(Image.FLIP_LEFT_RIGHT)).save(os.path.join(OUT, "poster.png"))
    im = Image.new("RGB", (640, 480), "#FBFAF4"); d = ImageDraw.Draw(im); f = F(30)
    for k in range(9):
        d.line([20, 70 + k * 46, 620, 70 + k * 46], fill="#B9CBE4", width=2)
    d.line([80, 0, 80, 480], fill="#E58A8A", width=2); d.text((100, 26), "MATH TEST", fill="#22242A", font=f); d.text((560, 30), "F", fill="#D92D2D", font=F(48))
    for k, s in enumerate(("1) 2 + 2 = 5", "2) 7 x 8 = idk", "3) x = -_-", "4) y = why")):
        d.text((100, 74 + k * 92), s, fill="#3B4A78", font=f)
    lift(im.rotate(-90, expand=True)).save(os.path.join(OUT, "worksheet.png"))


if __name__ == "__main__":
    toothbrush(); cutlery(); cup("mug", "#F5F5F2", "#4A2A18"); newspaper(); dumbbell(); backpack(); food(); laptop(); skies(); pictures()
