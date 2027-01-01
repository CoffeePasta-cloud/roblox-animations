"""Outfits for the noob's three friends (not family, not guests): assets/clothing/friend_{red,mia,max}.png. Painted from scratch.
Atlas layout (see OUTFIT_ROW / roundedBox in src/engine.js): 864x720, one row per part (torso, left arm, right arm, left leg, right leg),
one 144 px tile per face (-x, +x, -y, +y, -z, +z), 64 px per stud from an 8 px margin. Transparent = the character's own skin."""
import os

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
    A.bands("torso", [(0, .86, R), (.86, 1, RD)])

    def front(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(R) + (255,)); d.rectangle([0, .87 * h, w, h], fill=rgb(RD) + (255,))
        d.polygon([(.3 * w, 0), (.7 * w, 0), (.5 * w, .15 * h)], fill=rgb(RD) + (255,))
        for x in (.43, .57): d.line([(x * w, .07 * h), (x * w, .3 * h)], fill=rgb(W) + (255,), width=int(.018 * w))
        d.polygon([(.24 * w, .86 * h), (.31 * w, .6 * h), (.69 * w, .6 * h), (.76 * w, .86 * h)], outline=rgb(RD) + (255,), width=int(.022 * w))
    A.face("torso", 5, front)
    for p in ("larm", "rarm"): A.bands(p, [(0, .70, R), (.70, .78, RD), (.78, 1, None)])
    for p in ("lleg", "rleg"): A.bands(p, [(0, .78, J), (.78, .82, JD), (.82, .94, W), (.94, 1, "#9A3034")], bottom="#8A8A88")
    A.save("friend_red.png")


def mia():          # lilac sweater with a white heart, dark skirt, tights, boots
    A = Atlas(); L, LD, K, T, B = "#9C86C9", "#7B66A8", "#2E2A3D", "#3A3550", "#6B4A3A"
    A.bands("torso", [(0, .05, "#F0EAF5"), (.05, .76, L), (.76, .84, LD), (.84, 1, K)])

    def front(d, w, h, im):
        for a, b, c in [(0, .05, "#F0EAF5"), (.05, .76, L), (.76, .84, LD), (.84, 1, K)]: d.rectangle([0, a * h, w, b * h], fill=rgb(c) + (255,))
        pts = [(w * .5 + .15 * w * np.sin(t) ** 3, h * .36 - .0095 * h * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))) for t in np.linspace(0, 2 * np.pi, 60)]
        d.polygon(pts, fill=rgb("#F6F1FA") + (255,))
    A.face("torso", 5, front)
    for p in ("larm", "rarm"): A.bands(p, [(0, .74, L), (.74, .82, LD), (.82, 1, None)])
    for p in ("lleg", "rleg"): A.bands(p, [(0, .16, K), (.16, .68, T), (.68, .94, B), (.94, 1, "#3A2820")], bottom="#3A2820")
    A.save("friend_mia.png")


def mx():           # white shirt, mustard waistcoat, teal bow tie, dark trousers
    A = Atlas(); W, M, MD, K = "#DDD9CF", "#C08A2B", "#8E6319", "#2B2D33"
    A.bands("torso", [(0, .9, M), (.9, 1, K)], cap=W)

    def front(d, w, h, im):
        d.rectangle([0, 0, w, h], fill=rgb(W) + (255,)); d.rectangle([0, .9 * h, w, h], fill=rgb(K) + (255,))
        d.polygon([(0, 0), (.24 * w, 0), (.5 * w, .48 * h), (.5 * w, .93 * h), (0, .88 * h)], fill=rgb(M) + (255,))
        d.polygon([(w, 0), (.76 * w, 0), (.5 * w, .48 * h), (.5 * w, .93 * h), (w, .88 * h)], fill=rgb(M) + (255,))
        d.line([(.5 * w, .48 * h), (.5 * w, .92 * h)], fill=rgb(MD) + (255,), width=int(.014 * w))
        for y in (.56, .67, .78): d.ellipse([.53 * w, y * h, .565 * w, y * h + .035 * w], fill=rgb("#F3E3B0") + (255,))
        for s in (-1, 1): d.polygon([(.5 * w, .09 * h), (.5 * w + s * .13 * w, .035 * h), (.5 * w + s * .13 * w, .155 * h)], fill=rgb("#1F7F7A") + (255,))
        d.ellipse([.465 * w, .065 * h, .535 * w, .125 * h], fill=rgb("#155E5A") + (255,))
    A.face("torso", 5, front)
    for p in ("larm", "rarm"): A.bands(p, [(0, .72, W), (.72, .8, "#B9B4A6"), (.8, 1, None)])
    for p in ("lleg", "rleg"): A.bands(p, [(0, .84, K), (.84, 1, "#4A2E1E")], bottom="#2A1A12")
    A.save("friend_max.png")


red(); mia(); mx()
