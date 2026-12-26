"""Backdrops and pictures of the daily-life short: .venv/bin/python tools/make_daily_props.py   (its things come from make_daily_food.py, make_daily_things.py and make_daily_street.py)
assets/props/daily/  sky_day, sky_sunset, sky_night (120 x 70 studs, facing +z; give them "glow": true)
                     pictures for "decal" props with rotY PI (saved mirrored): poster, poster_leg (gym), poster_game, poster_face, poster_space (bedroom), poster_read, poster_kind, poster_atoms (school), family, landscape,
                     wall_clock, calendar, map, school_sign; worksheet.png (for "image"); plaid.png (the blanket), mat.png
                     paper_ball.glb: the one in the repo is the user's favourite, it is only made anew when named: tools/make_daily_props.py paper_ball"""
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


def paper_ball():
    R = random.Random(7); m = Model(); P = Part(); N = 14
    rad = [[0.24 * (1 + R.uniform(-.24, .16)) for _ in range(N)] for _ in range(9)]
    def f(u, v):
        i, j = int(round(u * N)) % N, int(round(v * 8)); r = rad[j if 0 < j < 8 else 0][i if 0 < j < 8 else 0]; b = PI * (v - .5)
        return (r * math.cos(b) * math.sin(TAU * u), r * math.sin(b), r * math.cos(b) * math.cos(TAU * u))
    for j in range(8):                                                 # flat, crumpled facets
        for i in range(N):
            a, b, c, d = f(i / N, j / 8), f((i + 1) / N, j / 8), f((i + 1) / N, (j + 1) / 8), f(i / N, (j + 1) / 8); face4(m["#F6F4EC"], [a, b, c, d])
    m.save("paper_ball")


def sky(name, stops, cl=None, extra=None):
    """A gradient with soft lit clouds. cl: (light, shade, cover 0..1, seed, lowest, highest) in parts of the height."""
    w, h = 1600, 934; ys = np.linspace(0, 1, h); C = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], float); X = [s for s, _ in stops]; P = np.repeat(np.stack([np.interp(ys, X, C[:, k]) for k in range(3)], 1)[:, None], w, 1)
    if extra:
        P = np.asarray(extra(Image.fromarray(P.round().astype(np.uint8)).convert("RGBA")).convert("RGB"), float)
    if cl:
        lit, shade, cover, seed, y0, y1 = cl; g = np.random.default_rng(seed); n = np.zeros((h, w))
        for o in range(6):
            a, b = 3 * 2 ** o + 1, 4 * 2 ** o + 1; n += np.asarray(Image.fromarray(g.standard_normal((a, b)).astype(np.float32)).resize((w, h), Image.BICUBIC)) / 1.75 ** o
        n = (n - n.mean()) / n.std(); Y = np.linspace(0, 1, h)[:, None]; band = np.clip((Y - y0) / .1, 0, 1) * np.clip((y1 - Y) / .16, 0, 1); d = np.clip((n + (cover * 2 - 1) * 2 - 2.6 * (1 - band)) / .55, 0, 1); d = d * d * (3 - 2 * d)
        under = np.clip(.5 + (n - np.roll(n, 26, 0)) * .55, 0, 1)[..., None]; col = np.array([int(lit[i:i + 2], 16) for i in (1, 3, 5)]) * under + np.array([int(shade[i:i + 2], 16) for i in (1, 3, 5)]) * (1 - under); P = P * (1 - d[..., None] * .95) + col * d[..., None] * .95
    m = Model(); face4(m[png(Image.fromarray(P.clip(0, 255).round().astype(np.uint8)))], [(-60, -35, 0), (60, -35, 0), (60, 35, 0), (-60, 35, 0)], both=True); m.save(name)


def glow(im, x, y, r, col, a, blur):
    g = Image.new("RGBA", im.size, col + "00"); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + f"{a:02x}"); return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(blur)))


def skies():
    sun = lambda im: glow(glow(im, 1010, 560, 260, "#FFD27A", 150, 100), 1010, 560, 88, "#FFF1C2", 255, 5)

    def night(im):
        R = random.Random(9); d = ImageDraw.Draw(im)
        for _ in range(420):
            x, y, r = R.uniform(0, 1600), R.uniform(0, 720), R.choice((1, 1.4, 1.8, 2.8)); d.ellipse([x - r, y - r, x + r, y + r], fill="#E8EEFF")
        return glow(glow(im, 800, 392, 100, "#9DB8FF", 120, 56), 800, 392, 42, "#FFFBE8", 255, 1.6)
    sky("sky_sunset", [(0, "#4B4590"), (.28, "#A9508A"), (.48, "#EE7350"), (.64, "#FFB057"), (1, "#FFD98C")], ("#FFC58E", "#A84A74", .56, 5, .02, .66), sun)
    sky("sky_night", [(0, "#060A1E"), (.6, "#132048"), (1, "#24386B")], ("#2E417A", "#131C40", .40, 8, .05, .8), night)
    sky("sky_day", [(0, "#2F86DC"), (.45, "#7FC0F0"), (.72, "#D6ECF8"), (1, "#FFF3DC")], ("#FFFFFF", "#B9CFE6", .54, 11, .02, .74))


# ------------------------------------------------------------------ pictures on the walls
B = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)


def pic(name, w, h, bg, draw, frame=None):
    """draw(d, im) on a w x h sheet; saved mirrored for a decal turned to face +z."""
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); r = draw(d, im); im = r if isinstance(r, Image.Image) else im; d = ImageDraw.Draw(im)
    if frame:
        d.rectangle([0, 0, w - 1, h - 1], outline=frame, width=max(8, w // 24))
    im.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(OUT, name + ".png"), optimize=True)


def noob(d, x, y, s, arms="#F5CD30"):
    """A little noob, feet at y, s high."""
    u = s / 5.2; q = lambda a, b, c, e, f: d.rounded_rectangle([x + a * u, y - e * u, x + b * u, y - c * u], radius=u * .18, fill=f); q(-1, 0, 0, 2, "#A4BD47"); q(0, 1, 0, 2, "#94AD3B"); q(-1, 1, 2, 4, "#0D69AC"); q(-2, -1.04, 2, 4, arms); q(1.04, 2, 2, 4, arms); q(-.62, .62, 4.05, 5.2, "#F5CD30")
    for sx in (-.3, .3):
        d.line([x + (sx - .17) * u, y - 4.72 * u, x + (sx + .17) * u, y - 4.72 * u], fill="#17171A", width=max(2, int(u * .1)))
    d.line([x - .24 * u, y - 4.32 * u, x + .24 * u, y - 4.35 * u], fill="#17171A", width=max(2, int(u * .09)))


def pictures():
    T_ = lambda d, xy, t, s, c: d.text(xy, t, font=B(s), fill=c, anchor="mm")

    def bell(d, y, c="#FFFFFF"):
        d.rectangle([170, y - 7, 430, y + 7], fill=c)
        for s in (-1, 1):
            d.rectangle([300 + s * 130 - 14, y - 42, 300 + s * 130 + 14, y + 42], fill=c); d.rectangle([300 + s * 165 - 10, y - 27, 300 + s * 165 + 10, y + 27], fill=c)
    pic("poster", 600, 800, "#14161B", lambda d, im: [d.rectangle([20, 20, 580, 780], outline="#F2C230", width=10)] and [T_(d, (300, y), t, 120, c) for t, y, c in (("NO", 150, "#FFFFFF"), ("PAIN", 280, "#E23B32"), ("NO", 450, "#FFFFFF"), ("GAIN", 580, "#F2C230"))] and bell(d, 697))
    pic("poster_leg", 600, 800, "#D8342B", lambda d, im: (T_(d, (300, 120), "LEG DAY?", 96, "#FFFFFF"), d.ellipse([100, 200, 500, 600], fill="#F7E7C8"), noob(d, 300, 580, 350), T_(d, (300, 700), "MAYBE TMRW", 72, "#1B1B1E"))[0])

    def game(d, im):
        for k in range(400):
            t = k / 400; d.line([0, 2 * k, 600, 2 * k], fill=tuple(int(a + (b - a) * t) for a, b in zip((70, 40, 160), (250, 120, 90))), width=2)
        d.ellipse([130, 230, 470, 570], fill="#FFD66B"); [d.rectangle([x, 800 - h, x + 88, 800], fill=c) for x, h, c in ((0, 220, "#2B2350"), (88, 150, "#3A2E66"), (420, 180, "#2B2350"), (508, 260, "#3A2E66"))]; noob(d, 300, 690, 400); d.rectangle([0, 690, 600, 800], fill="#1C1738"); T_(d, (300, 105), "NOOB", 150, "#FFFFFF"); T_(d, (300, 745), "LEVEL 1 FOREVER", 52, "#FFD66B")
    pic("poster_game", 600, 800, "#000000", game)
    pic("poster_face", 600, 600, "#F5CD30", lambda d, im: ([d.line([a, 250, b, 250], fill="#17171A", width=30) for a, b in ((110, 250), (350, 490))], d.line([200, 420, 400, 412], fill="#17171A", width=26))[1], "#FFFFFF")

    def space(d, im):
        R = random.Random(4)
        for _ in range(170):
            x, y, r = R.uniform(0, 600), R.uniform(0, 800), R.choice((1, 2, 3)); d.ellipse([x - r, y - r, x + r, y + r], fill="#DDE6FF")
        for k in range(150):
            r = 150 - k; c = tuple(int(a + (b - a) * k / 150) for a, b in zip((180, 70, 60), (255, 170, 110))); d.ellipse([250 + k * .35 - r, 330 - k * .3 - r, 250 + k * .35 + r, 330 - k * .3 + r], fill=c)
        d.ellipse([20, 285, 480, 375], outline="#FFE2A8", width=12); d.pieslice([100, 180, 400, 480], 180, 360, fill="#EE8E63"); d.ellipse([410, 560, 520, 670], fill="#7FD0E8"); T_(d, (300, 742), "OUT OF OFFICE", 58, "#FFFFFF")
    pic("poster_space", 600, 800, "#141A44", space)
    pic("poster_read", 600, 800, "#2F8F83", lambda d, im: (T_(d, (300, 110), "READING", 104, "#FFFFFF"), T_(d, (300, 215), "IS OK", 104, "#FFD66B"), d.polygon([(300, 380), (80, 320), (80, 620), (300, 690)], fill="#FFF7E2"), d.polygon([(300, 380), (520, 320), (520, 620), (300, 690)], fill="#F1E3C0"), [d.line([110, 380 + 40 * k, 270, 424 + 40 * k], fill="#B9A67A", width=8) for k in range(5)], [d.line([330, 424 + 40 * k, 490, 380 + 40 * k], fill="#B9A67A", width=8) for k in range(5)])[0])
    pic("poster_kind", 600, 800, "#F4A83A", lambda d, im: (T_(d, (300, 130), "BE KIND", 116, "#FFFFFF"), d.pieslice([110, 260, 310, 460], 150, 360, fill="#E2433A"), d.ellipse([110, 270, 310, 470], fill="#E2433A"), d.ellipse([290, 270, 490, 470], fill="#E2433A"), d.polygon([(124, 415), (476, 415), (300, 640)], fill="#E2433A"), T_(d, (300, 725), "OR AT LEAST QUIET", 46, "#7A3B12"))[0])
    pic("poster_atoms", 800, 600, "#1F3C72", lambda d, im: (T_(d, (400, 75), "ELEMENTS OF NOOB", 58, "#FFFFFF"), [(d.rounded_rectangle([40 + 122 * i, 150 + 138 * j, 150 + 122 * i, 276 + 138 * j], 12, fill=("#F25F5C", "#FFE066", "#70C1B3", "#F4F1DE", "#8FB8ED")[(i * 2 + j * 3) % 5]), T_(d, (95 + 122 * i, 213 + 138 * j), ("Na", "Zz", "Oo", "Bk", "He", "Pi", "Ug", "Hm", "Ok", "No", "Ob", "Um", "Lv", "Xp", "Gg", "Af", "Eh", "Br")[i + 6 * j], 50, "#1B2333")) for i in range(6) for j in range(3)])[0])

    def fam(d, im):
        d.rectangle([0, 0, 800, 380], fill="#A9D6EE"); d.rectangle([0, 380, 800, 600], fill="#8DBB62"); d.ellipse([560, 40, 700, 180], fill="#FFE07A")
        for x, s, t, a, l in ((230, 430, "#8A5BB0", "#CC8E69", "#3F4C78"), (570, 450, "#3D6FA8", "#CC8E69", "#33353C")):
            u = s / 5.2; q = lambda a0, b, c, e, f: d.rounded_rectangle([x + a0 * u, 560 - e * u, x + b * u, 560 - c * u], radius=u * .18, fill=f); q(-1, 1, 0, 2, l); q(-1, 1, 2, 4, t); q(-2, -1.04, 2, 4, a); q(1.04, 2, 2, 4, a); q(-.62, .62, 4.05, 5.2, a); q(-.75, .75, 4.85, 5.5, "#5B2F1D" if x < 400 else "#1D1613"); [d.ellipse([x + sx * u - 6, 560 - 4.65 * u - 9, x + sx * u + 6, 560 - 4.65 * u + 9], fill="#17171A") for sx in (-.28, .28)]; d.arc([x - .3 * u, 560 - 4.6 * u, x + .3 * u, 560 - 4.2 * u], 20, 160, fill="#17171A", width=6)
        noob(d, 400, 575, 300)
    pic("family", 800, 600, "#A9D6EE", fam, "#6E4526")

    def land(d, im):
        for k in range(300):
            d.line([0, k, 800, k], fill=tuple(int(a + (b - a) * k / 300) for a, b in zip((250, 170, 110), (255, 226, 170))), width=1)
        d.ellipse([500, 120, 610, 230], fill="#FFF3CF"); d.polygon([(0, 330), (170, 130), (330, 330)], fill="#7E6B9C"); d.polygon([(200, 340), (430, 90), (680, 340)], fill="#67588A"); d.polygon([(385, 140), (430, 90), (476, 140), (440, 160), (415, 146)], fill="#FFF3E2"); d.rectangle([0, 325, 800, 600], fill="#5C8F86"); [d.line([80 + 70 * k, 360 + 22 * (k % 7), 190 + 70 * k, 360 + 22 * (k % 7)], fill="#A9D0BE", width=5) for k in range(9)]; d.polygon([(0, 600), (0, 450), (260, 520), (420, 600)], fill="#39604A"); [d.polygon([(x, y), (x - 46, y + 150), (x + 46, y + 150)], fill="#2A4A3A") for x, y in ((70, 330), (150, 390), (230, 430))]
    pic("landscape", 800, 600, "#FFE2AA", land, "#8A5A30")

    def clock(d, im):
        d.ellipse([10, 10, 502, 502], fill="#2B2B30"); d.ellipse([40, 40, 472, 472], fill="#FFFDF6"); [T_(d, (256 + 172 * math.sin(k * TAU / 12), 256 - 172 * math.cos(k * TAU / 12)), str(k or 12), 44, "#2B2B30") for k in range(12)]; d.line([256, 256, 256 + 84, 256 + 60], fill="#2B2B30", width=18); d.line([256, 256, 256 + 20, 256 - 150], fill="#2B2B30", width=11); d.line([256, 256, 256 - 90, 256 + 118], fill="#E2392F", width=5); d.ellipse([240, 240, 272, 272], fill="#E2392F")
    im = Image.new("RGBA", (512, 512), "#2B2B3000"); clock(ImageDraw.Draw(im), im); im.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(OUT, "wall_clock.png"), optimize=True)
    pic("school_sign", 860, 150, "#2E5E57", lambda d, im: T_(d, (430, 75), "NOOB HIGH SCHOOL", 70, "#FFF3D6"))
    pic("calendar", 480, 600, "#FFFDF6", lambda d, im: (d.rectangle([0, 0, 480, 130], fill="#E2543A"), T_(d, (240, 68), "OCTOBER", 74, "#FFFFFF"), [T_(d, (48 + 64 * (k % 7), 185 + 78 * (k // 7)), str(k + 1), 34, "#E2543A" if k % 7 > 4 else "#3A3A40") for k in range(31)], [d.line([30 + 64 * (k % 7), 167 + 78 * (k // 7), 66 + 64 * (k % 7), 203 + 78 * (k // 7)], fill="#8A8A92", width=6) for k in range(17)])[0])

    def world(d, im):
        g = np.random.default_rng(21); n = sum(np.asarray(Image.fromarray(g.standard_normal((3 * 2 ** o + 1, 5 * 2 ** o + 1)).astype(np.float32)).resize((1000, 600), Image.BICUBIC)) / 1.8 ** o for o in range(6)); a = np.asarray(im).copy(); a[n > .25] = (126, 178, 98); a[n > .9] = (214, 190, 120); a[(n > .19) & (n <= .25)] = (240, 226, 180); im = Image.fromarray(a); d = ImageDraw.Draw(im); [d.line([x, 0, x, 600], fill="#8FC0DC", width=1) for x in range(0, 1000, 100)]; [d.line([0, y, 1000, y], fill="#8FC0DC", width=1) for y in range(0, 600, 100)]; return im
    pic("map", 1000, 600, "#6FB1D8", world, "#F2E6C8")
    im = Image.new("RGB", (640, 480), "#FBFAF4"); d = ImageDraw.Draw(im); f = B(30)
    for k in range(9):
        d.line([20, 70 + k * 46, 620, 70 + k * 46], fill="#B9CBE4", width=2)
    d.line([80, 0, 80, 480], fill="#E58A8A", width=2); d.text((100, 26), "MATH TEST", fill="#22242A", font=f); d.text((560, 30), "F", fill="#D92D2D", font=B(48))
    for k, s in enumerate(("1) 2 + 2 = 5", "2) 7 x 8 = idk", "3) x = -_-", "4) y = why")):
        d.text((100, 74 + k * 92), s, fill="#3B4A78", font=f)
    lift(im.rotate(-90, expand=True)).save(os.path.join(OUT, "worksheet.png"))
    # woven checks for the blanket, threads and all
    n = 720; u = np.arange(n) / n; band = lambda t: np.select([(t * 6) % 1 < .40, (t * 6) % 1 < .46, (t * 6) % 1 < .86], [0, 2, 1], 2); pal = np.array([[34, 74, 140], [60, 112, 184], [240, 214, 140]], float); a = pal[band(u)]; thread = ((np.arange(n)[:, None] + np.arange(n)) // 3 % 2)[..., None]; im = np.where(thread, a[:, None], a[None]) * (.93 + .07 * np.random.default_rng(1).random((n, n, 1))); Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, "plaid.png"), optimize=True)
    pic("mat", 800, 520, "#B8562F", lambda d, im: ([d.rounded_rectangle([20 + 26 * k, 20 + 26 * k, 780 - 26 * k, 500 - 26 * k], 60, fill=c) for k, c in enumerate(("#F2DDB0", "#B8562F", "#35606B", "#F2DDB0", "#B8562F"))], [d.polygon([(400 + x, 190), (400 + x + 60, 260), (400 + x, 330), (400 + x - 60, 260)], fill="#F2DDB0") for x in (-180, 0, 180)])[1])


if __name__ == "__main__":
    for k in sys.argv[1:] or ("skies", "pictures"):
        globals()[k]()
