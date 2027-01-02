"""Outfits for the city street: the ball kid (striped tee, blue shorts, sneakers) and the fruit seller (shirt, green apron) -> assets/clothing/city_{kid,seller}.png.
Atlas layout (see OUTFIT_ROW / roundedBox in src/engine.js): 864x720, one row per part (torso, left arm, right arm, left leg, right leg),
one 144 px tile per face (-x, +x, -y, +y, -z, +z), 64 px per stud from an 8 px margin. Transparent = the character's own skin."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "clothing")
rng = np.random.default_rng(3)
ROW = {"torso": 0, "larm": 1, "rarm": 2, "lleg": 3, "rleg": 4}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Atlas:
    def __init__(self):
        self.im = Image.new("RGBA", (864, 720), (0, 0, 0, 0))

    def face(self, part, slot, paint):
        """paint(draw, w, h, im) on an upright tile (top = top of the part); K = 4x supersampled"""
        w, h = {"torso": [(64, 128), (128, 64), (128, 128)], }.get(part, [(64, 128), (64, 64), (64, 128)])[slot // 2]
        K = 4; t = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); paint(ImageDraw.Draw(t), w * K, h * K, t)
        t = t.resize((w, h), Image.LANCZOS)
        x0, y0 = slot * 144 + 8, ROW[part] * 144 + 8
        if slot < 2:                       # side tiles: across = y (bottom -> top), down = z
            t = t.transpose(Image.ROTATE_270); w, h = h, w
        elif slot >= 4:
            t = t.transpose(Image.FLIP_TOP_BOTTOM)
        big = t.resize((w + 16, h + 16), Image.NEAREST); self.im.paste(big, (x0 - 8, y0 - 8)); self.im.paste(t, (x0, y0))

    def bands(self, part, bands, cap=None, bottom=None):
        """bands = [(from, to, colour)] in fractions from the top, painted round the part"""
        def p(d, w, h, im):
            for a, b, c in bands:
                if c: d.rectangle([0, a * h, w, b * h], fill=rgb(c) + (255,))
        for s in (0, 1, 4, 5): self.face(part, s, p)
        fill = lambda c: (lambda d, w, h, im: d.rectangle([0, 0, w, h], fill=rgb(c) + (255,)) if c else None)
        self.face(part, 3, fill(cap or bands[0][2])); self.face(part, 2, fill(bottom if bottom else bands[-1][2]))

    def save(self, name, grain=2.2):
        a = np.asarray(self.im).astype(float); n = rng.normal(0, 1, a.shape[:2])
        n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 1.7
        a[..., :3] = np.clip(a[..., :3] + n[..., None] * grain, 0, 255); a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
        Image.fromarray(a.round().astype(np.uint8)).save(os.path.join(OUT, name)); print("wrote", name)


def red():          # red hoodie, blue jeans, white trainers
    A = Atlas(); R, RD, J, JD, W = "#B3262B", "#7E171C", "#34547E", "#26405F", "#E4E2DC"
def kid():
    A = Atlas(); W, O, OD, B, BD = "#F6F1E4", "#3F9BD8", "#2B78B0", "#4A5A78", "#36435C"
    st = [(i / 9, (i + 1) / 9, (O, W)[i % 2]) for i in range(8)]
    A.bands("torso", [*st, (8 / 9, 1, B)], cap=O, bottom=B)

    def front(d, w, h, im):
        for a, b, c in [*st, (8 / 9, 1, B)]: d.rectangle([0, a * h, w, b * h], fill=rgb(c) + (255,))
        d.pieslice([.3 * w, -.17 * h, .7 * w, .13 * h], 0, 180, fill=rgb(OD) + (255,)); d.pieslice([.34 * w, -.15 * h, .66 * w, .09 * h], 0, 180, fill=(0, 0, 0, 0))
        im.paste((0, 0, 0, 0), [0, 0, 0, 0])
        d.line([(.5 * w, .89 * h), (.5 * w, h)], fill=rgb(BD) + (255,), width=int(.02 * w))
        # a yellow star on the chest
        import math
        P = [(.5 * w + (.17 if i % 2 == 0 else .075) * w * math.sin(i * math.pi / 5), .44 * h - (.17 if i % 2 == 0 else .075) * h * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(P, fill=rgb("#F8C93A") + (255,), outline=rgb("#C98F17") + (255,), width=int(.012 * w))
    A.face("torso", 5, front)
    for p in ("larm", "rarm"): A.bands(p, [(0, .12, O), (.12, .24, W), (.24, .36, O), (.36, .41, OD), (.41, 1, None)], cap=O)
    for p in ("lleg", "rleg"): A.bands(p, [(0, .42, B), (.42, .48, BD), (.48, .74, None), (.74, .84, W), (.84, .94, "#D8362E"), (.94, 1, W)], bottom="#D9D6CE")
    A.save("city_kid.png")


def date_girl():     # cream knit jumper with a pink heart, denim skirt in pleats, bare legs, white socks, pink trainers (shorts/dont-laugh)
    import math
    A = Atlas(); C, CD, CR, J, JD, JL, W, P, PD = "#F3E8D6", "#DCCDB4", "#C9B899", "#4B678F", "#34496B", "#6F8DB6", "#F5F2EC", "#E58AA4", "#B9607C"

    def knit(d, w, h, a, b, n=16):                                  # upright ribs, each with a soft dark side
        for k in range(n): x = w * k / n; d.rectangle([x, a * h, x + w / n * .22, b * h], fill=rgb(CD) + (255,))

    def skirt(d, w, h, a, b, n):
        d.rectangle([0, a * h, w, b * h], fill=rgb(J) + (255,))
        for k in range(n): x = w * k / n; d.rectangle([x, a * h, x + w / n * .24, b * h], fill=rgb(JD) + (255,)); d.rectangle([x + w / n * .24, a * h, x + w / n * .36, b * h], fill=rgb(JL) + (255,))

    def torso(front):
        def p(d, w, h, im):
            d.rectangle([0, 0, w, .68 * h], fill=rgb(C) + (255,)); knit(d, w, h, 0, .6, max(8, int(w / 32)))
            d.rectangle([0, .60 * h, w, .68 * h], fill=rgb(CR) + (255,)); [d.rectangle([w * k / 24, .61 * h, w * k / 24 + w * .012, .68 * h], fill=rgb(CD) + (255,)) for k in range(24)]
            skirt(d, w, h, .68, 1, max(4, int(w / 64))); d.rectangle([0, .68 * h, w, .725 * h], fill=rgb(JD) + (255,))
            if front is not None:
                q = .17 if front else .07; d.pieslice([.27 * w, -q * h, .73 * w, q * h], 0, 180, fill=rgb(CR) + (255,)); q -= .035; d.pieslice([.31 * w, -q * h, .69 * w, q * h], 0, 180, fill=(0, 0, 0, 0))
            if front:
                cx, cy, s = .5 * w, .36 * h, .0085 * w
                d.polygon([(cx + s * 16 * math.sin(t) ** 3, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [2 * math.pi * k / 60 for k in range(60)]], fill=rgb(P) + (255,))
        return p
    for s, f in ((0, None), (1, None), (4, False), (5, True)): A.face("torso", s, torso(f))
    full = lambda c: (lambda d, w, h, im: d.rectangle([0, 0, w, h], fill=rgb(c) + (255,)))
    A.face("torso", 3, full(C)); A.face("torso", 2, full(JD))
    def sleeve(d, w, h, im):
        d.rectangle([0, 0, w, .86 * h], fill=rgb(C) + (255,)); knit(d, w, h, 0, .78, 8); d.rectangle([0, .78 * h, w, .86 * h], fill=rgb(CR) + (255,)); [d.rectangle([w * k / 12, .79 * h, w * k / 12 + w * .03, .86 * h], fill=rgb(CD) + (255,)) for k in range(12)]
    def leg(d, w, h, im):
        skirt(d, w, h, 0, .30, 4); d.rectangle([0, .285 * h, w, .30 * h], fill=rgb(JD) + (255,)); d.rectangle([0, .68 * h, w, .84 * h], fill=rgb(W) + (255,)); d.rectangle([0, .70 * h, w, .715 * h], fill=rgb(P) + (255,))
        d.rectangle([0, .84 * h, w, .955 * h], fill=rgb(P) + (255,)); d.rectangle([0, .955 * h, w, h], fill=rgb(W) + (255,))
    def toe(d, w, h, im):
        leg(d, w, h, im); d.rectangle([.28 * w, .84 * h, .72 * w, .90 * h], fill=rgb(W) + (255,)); [d.line([(.30 * w, y * h), (.70 * w, y * h)], fill=rgb(PD) + (255,), width=int(.03 * w)) for y in (.855, .885)]; d.pieslice([.1 * w, .90 * h, .9 * w, 1.02 * h], 180, 360, fill=rgb(W) + (255,))
    for a, l in (("larm", "lleg"), ("rarm", "rleg")):
        for s in (0, 1, 4, 5): A.face(a, s, sleeve); A.face(l, s, toe if s == 5 else leg)
        A.face(a, 3, full(C)); A.face(l, 3, full(JD)); A.face(l, 2, full(W))
    A.save("date_girl.png", grain=3)


def seller():
    A = Atlas(); S, SD, G, GD, K = "#E9E2D0", "#C9BFA6", "#3D7F55", "#2C5F3F", "#5A4433"
    A.bands("torso", [(0, .9, S), (.9, 1, K)], cap=S)

    def front(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(S) + (255,)); d.rectangle([0, .9 * h, w, h], fill=rgb(K) + (255,))
        d.polygon([(.3 * w, 0), (.5 * w, .12 * h), (.7 * w, 0)], fill=rgb(SD) + (255,))
        d.polygon([(.22 * w, .2 * h), (.78 * w, .2 * h), (.94 * w, .52 * h), (.94 * w, h), (.06 * w, h), (.06 * w, .52 * h)], fill=rgb(G) + (255,))
        for s in (-1, 1): d.line([(.5 * w + s * .27 * w, .21 * h), (.5 * w + s * .2 * w, 0)], fill=rgb(GD) + (255,), width=int(.05 * w))
        d.rectangle([.3 * w, .62 * h, .7 * w, .88 * h], outline=rgb(GD) + (255,), width=int(.016 * w))
        d.ellipse([.42 * w, .3 * h, .58 * w, .46 * h], fill=rgb("#E0473A") + (255,)); d.line([(.5 * w, .31 * h), (.53 * w, .26 * h)], fill=rgb(K) + (255,), width=int(.02 * w))
    A.face("torso", 5, front)
    def back(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(S) + (255,)); d.rectangle([0, .9 * h, w, h], fill=rgb(K) + (255,)); d.rectangle([0, .5 * h, w, .56 * h], fill=rgb(GD) + (255,))
    A.face("torso", 4, back)
    for p in ("larm", "rarm"): A.bands(p, [(0, .46, S), (.46, .56, SD), (.56, 1, None)])
    for p in ("lleg", "rleg"): A.bands(p, [(0, .14, G), (.14, .82, K), (.82, 1, "#2E2622")], bottom="#201A17")
    A.save("city_seller.png")



def barista():
    """the cafe owner: white shirt with rolled sleeves, black bow tie, long dark-brown apron with a cup on it"""
    A = Atlas(); W, WD, AP, AD, K = "#F2EEE6", "#D5CFC3", "#5B3626", "#43271B", "#2B2D35"
    A.bands("torso", [(0, .9, W), (.9, 1, K)], cap=W)

    def front(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(W) + (255,))
        d.polygon([(.30 * w, 0), (.5 * w, .13 * h), (.7 * w, 0)], fill=rgb(WD) + (255,))
        for s in (-1, 1):
            d.polygon([(.5 * w, .085 * h), (.5 * w + s * .14 * w, .035 * h), (.5 * w + s * .14 * w, .135 * h)], fill=(28, 26, 30, 255))
            d.line([(.5 * w + s * .27 * w, .25 * h), (.5 * w + s * .33 * w, 0)], fill=rgb(AD) + (255,), width=int(.055 * w))
        d.ellipse([.465 * w, .055 * h, .535 * w, .115 * h], fill=(28, 26, 30, 255))
        d.polygon([(.2 * w, .24 * h), (.8 * w, .24 * h), (.96 * w, .54 * h), (.96 * w, h), (.04 * w, h), (.04 * w, .54 * h)], fill=rgb(AP) + (255,))
        d.line([(.2 * w, .25 * h), (.8 * w, .25 * h)], fill=rgb(AD) + (255,), width=int(.03 * w))
        C = (247, 238, 220, 255)                                     # the cup, its handle, saucer and steam
        d.arc([.60 * w, .55 * h, .74 * w, .68 * h], -95, 95, fill=C, width=int(.03 * w))
        d.chord([.33 * w, .40 * h, .67 * w, .74 * h], 0, 180, fill=C); d.rectangle([.33 * w, .52 * h, .67 * w, .58 * h], fill=C)
        d.rounded_rectangle([.27 * w, .765 * h, .73 * w, .795 * h], radius=int(.015 * h), fill=C)
        for x in (.42, .5, .58): d.line([(x * w + .018 * w * (1 if j % 2 else -1), (.48 - .03 * j) * h) for j in range(5)], fill=C, width=int(.018 * w), joint="curve")
    A.face("torso", 5, front)

    def back(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(W) + (255,)); d.rectangle([0, .9 * h, w, h], fill=rgb(K) + (255,)); d.rectangle([0, .54 * h, w, .60 * h], fill=rgb(AD) + (255,))
        for s in (-1, 1): d.polygon([(.5 * w, .57 * h), (.5 * w + s * .16 * w, .5 * h), (.5 * w + s * .16 * w, .64 * h)], fill=rgb(AP) + (255,))
    A.face("torso", 4, back)
    for p in ("larm", "rarm"): A.bands(p, [(0, .46, W), (.46, .57, WD), (.57, 1, None)], cap=W)
    for p in ("lleg", "rleg"): A.bands(p, [(0, .30, AP), (.30, .82, K), (.82, 1, "#1E1A1A")], bottom="#151212")
    A.save("city_barista.png")


if __name__ == "__main__":
    for f in sys.argv[1:] or ["kid", "seller", "barista", "date_girl"]: globals()[f]()
