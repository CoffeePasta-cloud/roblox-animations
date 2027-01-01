"""Textures of the city set (assets/textures/city/) and its signs, all made here: asphalt, paving, bricks, stucco, checker floor, corrugated metal, signs, smoke.
.venv/bin/python tools/make_city_textures.py [name ...]"""
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import tools.make_medieval_textures as M
from tools.make_medieval_textures import N, blur, hexc, noise, ramp, save, sdf_blocks

M.OUT = os.path.join(ROOT, "assets/textures/city")
os.makedirs(M.OUT, exist_ok=True)


def asphalt():
    g, f, b = noise(beta=.35, lo=40, seed=1), noise(beta=1.0, lo=12, seed=2), noise(beta=2.4, lo=1, hi=8, seed=3)
    z = .5 + .5 * g + .2 * f + .28 * b
    save("asphalt", ramp(z, ["#33363B", "#44484E", "#555A61", "#6B7077"]), g + .5 * f, 1.3)


def paving():
    rng = np.random.default_rng(4)
    k = N // 4
    h, i = sdf_blocks([(x * k, y * k, (x + 1) * k, (y + 1) * k) for x in range(4) for y in range(4)], gap=2, round_=3)
    z = .55 + rng.uniform(-.13, .13, 18)[i] + .22 * noise(beta=1.8, seed=5) + .14 * noise(beta=.6, lo=20, seed=6)
    c = ramp(z, ["#9C978D", "#B9B3A7", "#CFC9BC", "#DDD8CC"])
    m = np.clip(h / .25, 0, 1)[..., None]
    save("paving", c * m + hexc("#7C776E") * (1 - m), np.clip(h * 1.5, 0, 1) + .12 * noise(beta=.8, lo=10, seed=7), 2.2)


def brick(name, cols, mortar, seed):
    rng = np.random.default_rng(seed)
    R, W, H = [], N // 4, N // 8
    for r in range(8):
        for c in range(4):
            x = c * W + (r % 2) * W / 2
            R.append((x, r * H, x + W, (r + 1) * H))
    h, i = sdf_blocks(R, gap=3, round_=4)
    v = rng.uniform(-.28, .28, len(R) + 1)[i]
    z = .5 + v + .22 * noise(beta=1.5, seed=seed + 1) + .16 * noise(beta=.6, lo=20, seed=seed + 2)
    c = ramp(z, cols)
    m = np.clip(h / .22, 0, 1)[..., None]
    g = noise(beta=.8, lo=14, seed=seed + 3)
    save(name, c * m + hexc(mortar) * (1 + .12 * g)[..., None] * (1 - m), np.clip(h * 1.4, 0, 1) + .22 * g, 2.6)


def stucco():
    g, f = noise(beta=.9, lo=10, seed=31), noise(beta=2.5, lo=1, hi=8, seed=32)
    z = .8 + .1 * f + .07 * g
    save("stucco", np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, g + .2 * f, 1.5)


def checker():
    yy, xx = np.mgrid[0:N, 0:N] * 4 // N
    k = ((xx + yy) % 2)[..., None]
    g = noise(beta=2.2, lo=2, seed=41)[..., None] * 12
    e = np.minimum(np.mgrid[0:N, 0:N] % (N // 4), N // 4 - 1 - np.mgrid[0:N, 0:N] % (N // 4)).min(0)
    c = np.where(k, hexc("#F3EDE0"), hexc("#3E6B66")) + g
    save("checker", np.where((e < 2)[..., None], hexc("#8D8A80"), c))


def corrugated():
    xx = np.mgrid[0:N, 0:N][1] / N
    h = np.clip(np.abs(((xx * 8) % 1) - .5) * 5 - .7, 0, 1)
    g, f = noise(beta=2, lo=1, hi=20, seed=51), noise(beta=.7, lo=20, sx=.3, sy=4, seed=52)
    z = .86 + .05 * g + .04 * f - .05 * (1 - h)
    save("corrugated", np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, h * 1.5, 1.4)


def mont(px, w=900):
    """Montserrat from node_modules as a PIL font"""
    from fontTools.ttLib import TTFont
    f = TTFont(f"{ROOT}/node_modules/@fontsource/montserrat/files/montserrat-latin-{w}-normal.woff2")
    f.flavor = None
    b = io.BytesIO()
    f.save(b)
    b.seek(0)
    return ImageFont.truetype(b, px)


def shop(name, px, w=400):
    """a shop's own lettering, from node_modules/@fontsource (all under the Open Font License)"""
    from fontTools.ttLib import TTFont
    f = TTFont(f"{ROOT}/node_modules/@fontsource/{name}/files/{name}-latin-{w}-normal.woff2")
    f.flavor = None
    b = io.BytesIO()
    f.save(b)
    b.seek(0)
    return ImageFont.truetype(b, px)


def hand(px):
    return ImageFont.truetype(f"{ROOT}/assets/fonts/PatrickHand.ttf", px)


def put(im, name):
    im.convert("RGB").save(f"{M.OUT}/{name}.jpg", quality=92)


def text(d, xy, s, font, fill, anchor="mm", **k):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **k)


def board(w, h, c, frame=None, chalk=False):
    im = Image.new("RGB", (w, h), c)
    d = ImageDraw.Draw(im)
    if frame:
        d.rectangle([0, 0, w - 1, h - 1], outline=frame, width=int(min(w, h) * .05))
    return im, d


# every shop on the street: name, board, letters, its own font (node_modules/@fontsource), size, weight, shift down
SHOPS = {
    "mabel": ("Mabel's Market", "#2F7A4D", "#FFF6DC", "permanent-marker", 176, 400, 0), "paperfox": ("The Paper Fox", "#F3E3B8", "#B4532A", "special-elite", 180, 400, 0),
    "pete": ("Cheesy Pete's", "#F1EFE8", "#C8322F", "lobster", 205, 400, 0), "suds": ("SUDS BROS", "#2D5E86", "#FFFFFF", "righteous", 176, 400, 0),
    "hank": ("Hank's Hardware", "#3A3D42", "#F5BE3A", "alfa-slab-one", 150, 400, 0), "daisy": ("Daisy & Son", "#F7F0DA", "#3F7D4E", "satisfy", 200, 400, 0),
    "pixelpit": ("PIXEL PIT", "#241B38", "#6FE3FF", "monoton", 170, 400, 0), "crumb": ("Golden Crumb", "#6B3F22", "#FFDFA0", "shrikhand", 170, 400, 0),
    "happyfeet": ("Happy Feet", "#F5A33A", "#FFFFFF", "titan-one", 180, 400, 0), "groove": ("GROOVE RECORDS", "#1F6F6B", "#FFD75E", "bungee", 130, 400, 0),
    "rosie": ("Rosie's Petals", "#E98FA0", "#FFFFFF", "pacifico", 138, 400, 0), "bubble": ("bubble & spin", "#BFE3F2", "#1F5C93", "comfortaa", 170, 700, 0),
    "token": ("TOKEN TOWN", "#3C2F55", "#FFD75E", "press-start-2p", 120, 400, 0), "toy": ("Once Upon a Toy", "#D8453A", "#FFF0C0", "chewy", 180, 400, 0),
    "bigbun": ("BIG BUN", "#F6C63B", "#B5281F", "luckiest-guy", 200, 400, 8), "sharp": ("Sharp's Barber", "#F4EEDD", "#1F2F52", "rye", 150, 400, 0),
    "paws": ("PAWS & CLAWS", "#58A55C", "#FFFFFF", "bangers", 200, 400, 0), "fone": ("FONE FIX", "#1E2026", "#58E08A", "oswald", 170, 700, 0),
    "leafcup": ("Leaf & Cup", "#DCE8C8", "#3B5B33", "amatic-sc", 230, 700, 0), "wheels": ("Two Wheels", "#F2F2EE", "#E0592B", "fredoka", 185, 700, 0),
}


def signs():
    # cafe menu on a chalkboard (inside, behind the counter)
    im, d = board(1024, 400, "#2B3330", "#8A5A35")
    text(d, (512, 62), "TODAY'S  MENU", hand(64), "#F5EFE0")
    for i, (a, b) in enumerate([("coffee", "3"), ("big coffee", "4"), ("huge coffee", "5"), ("hot choco", "4"), ("cookie", "2"), ("cake", "6")]):
        x, y = 90 + (i % 2) * 460, 140 + (i // 2) * 76
        text(d, (x, y), a, hand(54), "#F5EFE0", "lm")
        text(d, (x + 380, y), b, hand(54), "#FFD36B", "rm")
    put(im, "menu")
    # A-board on the pavement
    im, d = board(512, 768, "#2B3330", "#8A5A35")
    text(d, (256, 120), "hot", hand(120), "#FFD36B")
    text(d, (256, 230), "coffee", hand(130), "#F5EFE0")
    d.rounded_rectangle([150, 380, 320, 560], 26, outline="#F5EFE0", width=10)
    d.arc([295, 410, 385, 520], -90, 90, fill="#F5EFE0", width=10)
    for k in range(3):
        d.line([(185 + 50 * k + 10 * np.sin(y / 9), 360 - y) for y in range(0, 62, 3)], fill="#F5EFE0", width=7)
    text(d, (256, 660), "(very hot)", hand(70), "#F58F7C")
    put(im, "aboard")
    im, d = board(512, 256, "#C8322F", "#F5EFE0")
    text(d, (256, 128), "CLOSED", mont(92), "#FFFFFF")
    put(im, "closed")
    for n, (t, bg, fg, f, px, w, dy) in SHOPS.items():
        im, d = board(1600, 256, bg)
        ft = shop(f, px, w)
        while d.textlength(t, font=ft) > 1440:                                   # long names a little smaller
            px -= 6; ft = shop(f, px, w)
        l, t0, r, b0 = d.textbbox((0, 0), t, font=ft, anchor="ls")
        d.text((800 - (l + r) / 2, 128 - (t0 + b0) / 2 + dy), t, font=ft, fill=fg, anchor="ls"); put(im, n)
    # the lorry's side
    im, d = board(2048, 800, "#F3F1EA")
    d.polygon([(0, 560), (2048, 380), (2048, 560), (0, 740)], fill="#E0392F")
    d.polygon([(0, 745), (2048, 565), (2048, 610), (0, 790)], fill="#F6B73C")
    text(d, (1024, 250), "FAST  CARGO", mont(250), "#26364F")
    put(im, "truck_side")
    im, d = board(512, 128, "#F4F1E6", "#26364F")
    text(d, (256, 64), "FST 001", mont(84), "#26364F")
    put(im, "plate")
    im, d = board(256, 256, "#FFF3D8")
    for t, y in (("FRUIT", 80), ("2 for 1", 168)):
        text(d, (128, y), t, hand(74), "#C8322F")
    put(im, "price")


def puff():
    """soft round smoke, white with a little shape inside; alpha in the picture"""
    n = 256
    M_ = np.zeros((n, n))
    rng = np.random.default_rng(8)
    yy, xx = np.mgrid[0:n, 0:n] / n - .5
    for _ in range(46):
        a, r, s = rng.uniform(0, 6.28), rng.uniform(0, .25), rng.uniform(.07, .15)
        M_ = np.maximum(M_, np.exp(-((xx - r * np.cos(a)) ** 2 + (yy - r * np.sin(a)) ** 2) / (s * s)))
    sh = blur(M_, 5)
    light = np.clip(.80 + .9 * (np.roll(sh, 12, 0) * 0 + sh - np.roll(np.roll(sh, 10, 0), 8, 1)) + .10, .62, 1)
    a = np.clip((sh - .10) / .62, 0, 1) ** 1.25 * np.clip((.5 - np.hypot(xx, yy)) / .13, 0, 1)
    im = np.dstack([light * 255] * 3 + [a * 235]).clip(0, 255).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(f"{ROOT}/assets/fx/puff.png")
    r = np.hypot(xx, yy)
    ring = np.exp(-((r - .40) / .035) ** 2) + .35 * np.exp(-((r - .34) / .07) ** 2)
    Image.fromarray(np.dstack([np.full((n, n), 255)] * 3 + [np.clip(ring, 0, 1) * 255 * (r < .495)]).astype(np.uint8), "RGBA").save(f"{ROOT}/assets/fx/ring.png")
    star = np.exp(-(r / .05) ** 2) + np.exp(-np.abs(xx) / .012) * np.exp(-(yy / .16) ** 2) + np.exp(-np.abs(yy) / .012) * np.exp(-(xx / .16) ** 2)
    Image.fromarray(np.dstack([np.full((n, n), 255)] * 3 + [np.clip(star, 0, 1) * 255 * np.clip((.5 - r) * 8, 0, 1)]).astype(np.uint8), "RGBA").save(f"{ROOT}/assets/fx/glint.png")


ALL = dict(asphalt=asphalt, paving=paving, brick_red=lambda: brick("brick_red", ["#7C3528", "#9C4735", "#B65C46", "#CB7A60"], "#CDBFAE", 11),
           brick_cream=lambda: brick("brick_cream", ["#C7AE86", "#DAC49E", "#E8D7B6", "#F2E6CC"], "#B5A58B", 21), stucco=stucco, checker=checker, corrugated=corrugated, signs=signs, puff=puff)
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL:
        ALL[k]()
