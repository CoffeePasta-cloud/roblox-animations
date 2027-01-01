"""Painted images for the medieval sets: stained glass, star vault, carpet, signs. Written to assets/textures/medieval/."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = ROOT + "/assets/textures/medieval/"


def lead(im, d, pts, w=6):
    d.line(pts, fill=(18, 16, 24), width=w, joint="curve")


def window(name, seed, pal, motif):
    """a tall lancet: diamond panes, border, a figure in the middle"""
    W, H = 256, 768
    rng = random.Random(seed)
    im = Image.new("RGB", (W, H), (20, 18, 28))
    d = ImageDraw.Draw(im)
    s = 43
    for j in range(-1, H // s + 2):
        for i in range(-1, W // s + 2):
            x, y = i * s + (j % 2) * s / 2, j * s
            c = pal[rng.randrange(len(pal))]
            k = rng.uniform(.75, 1.15)
            d.polygon([(x, y - s), (x + s / 2, y), (x, y + s), (x - s / 2, y)], fill=tuple(min(255, int(v * k)) for v in c), outline=(18, 16, 24))
    for j in range(-1, H // s + 2):
        for i in range(-8, W // s + 9):
            x, y = i * s, j * s
            lead(im, d, [(x, y), (x + s / 2, y + s)], 4)
            lead(im, d, [(x, y), (x - s / 2, y + s)], 4)
    gold, white = (255, 205, 90), (250, 245, 225)
    for x0, x1 in ((0, 26), (W - 26, W)):          # border
        for k in range(20):
            y = k * H / 20
            d.rectangle([x0, y, x1, y + H / 20], fill=[(200, 40, 50), (40, 90, 210), gold][k % 3], outline=(18, 16, 24), width=4)
    def med(cy, r, inner):
        d.ellipse([W / 2 - r, cy - r, W / 2 + r, cy + r], fill=inner, outline=(18, 16, 24), width=7)
        d.ellipse([W / 2 - r + 10, cy - r + 10, W / 2 + r - 10, cy + r - 10], outline=gold, width=7)
    for cy, m in zip((190, 400, 610), motif):
        med(cy, 84, {"crown": (150, 24, 40), "egg": (22, 40, 110), "sword": (40, 110, 70), "flame": (70, 30, 110), "hand": (20, 110, 110), "paw": (130, 80, 20)}[m])
        x, y = W / 2, cy
        P = lambda q: [(x + a, y + b) for a, b in q]
        if m == "crown":
            d.polygon(P([(-44, 28), (-50, -24), (-24, 0), (0, -38), (24, 0), (50, -24), (44, 28)]), fill=gold, outline=(18, 16, 24), width=5)
        if m == "egg":
            d.polygon([(x + 32 * math.cos(t) * (1 + .18 * math.sin(t)), y + 44 * math.sin(t)) for t in [i * math.pi / 16 for i in range(32)]], fill=(120, 240, 255), outline=(18, 16, 24), width=5)
            d.polygon(P([(-10, -24), (4, -20), (-6, 6)]), fill=white)
        if m == "sword":
            d.polygon(P([(-6, 18), (-6, -40), (0, -52), (6, -40), (6, 18)]), fill=white, outline=(18, 16, 24), width=3)
            d.rectangle([x - 24, y + 16, x + 24, y + 25], fill=gold, outline=(18, 16, 24), width=3)
            d.rectangle([x - 5, y + 25, x + 5, y + 48], fill=(150, 90, 40), outline=(18, 16, 24), width=3)
        if m == "flame":
            d.polygon(P([(0, -50), (14, -22), (30, -4), (26, 26), (0, 42), (-26, 26), (-30, 0), (-12, -8)]), fill=(255, 140, 40), outline=(18, 16, 24), width=4)
            d.polygon(P([(2, -12), (14, 12), (8, 32), (-8, 32), (-13, 12)]), fill=(255, 230, 130))
        if m == "hand":
            d.rectangle([x - 10, y - 38, x + 10, y + 38], fill=white, outline=(18, 16, 24), width=3)
            d.rectangle([x - 38, y - 10, x + 38, y + 10], fill=white, outline=(18, 16, 24), width=3)
            d.rectangle([x - 8, y - 12, x + 8, y + 12], fill=white)
        if m == "paw":
            d.ellipse([x - 24, y - 4, x + 24, y + 36], fill=gold, outline=(18, 16, 24), width=4)
            for a, b in ((-32, -10), (-12, -30), (12, -30), (32, -10)):
                d.ellipse([x + a - 10, y + b - 12, x + a + 10, y + b + 12], fill=gold, outline=(18, 16, 24), width=3)
    im.filter(ImageFilter.GaussianBlur(.6)).save(OUT + name + ".jpg", quality=92)


def rose():
    N = 768
    im = Image.new("RGB", (N, N), (18, 16, 24))
    d = ImageDraw.Draw(im)
    c = N / 2
    cols = [(210, 40, 60), (40, 90, 220), (255, 200, 80), (110, 50, 170), (30, 160, 160)]
    def pet(r0, r1, a, w, col):
        P = [(c + r * math.cos(a + o), c + r * math.sin(a + o)) for r, o in [(r0, 0), ((r0 * .6 + r1 * .4), w), (r1 * .92, w * .9), (r1, 0), (r1 * .92, -w * .9), ((r0 * .6 + r1 * .4), -w)]]
        d.polygon(P, fill=col, outline=(18, 16, 24), width=6)
    for i in range(24):
        pet(262, 378, 2 * math.pi * i / 24, .115, cols[i % 5])
    for i in range(12):
        pet(120, 262, 2 * math.pi * (i + .5) / 12, .21, cols[(i * 2 + 1) % 5])
        a = 2 * math.pi * i / 12
        x, y = c + 215 * math.cos(a), c + 215 * math.sin(a)
        d.ellipse([x - 27, y - 27, x + 27, y + 27], fill=(250, 240, 210), outline=(18, 16, 24), width=6)
    d.ellipse([c - 112, c - 112, c + 112, c + 112], fill=(22, 40, 110), outline=(18, 16, 24), width=8)
    d.ellipse([c - 98, c - 98, c + 98, c + 98], outline=(255, 205, 90), width=9)
    d.polygon([(c + 46 * math.cos(t) * (1 + .18 * math.sin(t)), c + 62 * math.sin(t)) for t in [i * math.pi / 16 for i in range(32)]], fill=(120, 240, 255), outline=(18, 16, 24), width=6)
    im.save(OUT + "glass_rose.jpg", quality=92)


def vault():
    N = 512
    rng = random.Random(3)
    im = Image.new("RGB", (N, N), (30, 50, 104))
    d = ImageDraw.Draw(im)
    for j in range(4):
        for i in range(4):
            x, y = (i + .25 + .5 * (j % 2)) * 128, (j + .5) * 128
            r = 15
            for ox in (0, -N):
                d.polygon([(x + ox + (r if k % 2 == 0 else r * .42) * math.sin(math.pi * k / 5), y - (r if k % 2 == 0 else r * .42) * math.cos(math.pi * k / 5)) for k in range(10)], fill=(232, 186, 86))
    noise = Image.effect_noise((N, N), 18).convert("RGB")
    Image.blend(im, noise, .06).save(OUT + "vault.jpg", quality=92)


def carpet():
    """tiles along its length (v); u across"""
    W, H = 512, 512
    im = Image.new("RGB", (W, H), (38, 66, 150))
    d = ImageDraw.Draw(im)
    gold, deep = (222, 172, 74), (26, 44, 108)
    for x0, x1, c in ((0, 16, gold), (16, 30, deep), (30, 40, gold), (40, 78, (138, 26, 42)), (78, 86, gold)):
        d.rectangle([x0, 0, x1, H], fill=c)
        d.rectangle([W - x1, 0, W - x0, H], fill=c)
    for j in range(8):
        for x in (59, W - 59):
            y = j * 64 + 32
            d.polygon([(x, y - 22), (x + 12, y), (x, y + 22), (x - 12, y)], fill=gold)
    for j in range(2):
        y = j * 256 + 128
        d.polygon([(W / 2, y - 104), (W / 2 + 104, y), (W / 2, y + 104), (W / 2 - 104, y)], outline=gold, width=7)
        d.polygon([(W / 2, y - 86), (W / 2 + 86, y), (W / 2, y + 86), (W / 2 - 86, y)], fill=deep)
        d.polygon([(W / 2 + a, y + b) for a, b in ((-40, 30), (-46, -16), (-22, 4), (0, -32), (22, 4), (46, -16), (40, 30))], fill=gold)
        for x in (W / 2 - 128, W / 2 + 128):
            for q in (y - 128, y + 128):
                for yy in (q, q % 512):
                    d.ellipse([x - 11, yy - 11, x + 11, yy + 11], fill=gold)
    import numpy as np
    a = np.asarray(im).astype(float)
    r = np.random.default_rng(2)
    a *= (1 + .10 * (r.random((H, W)) - .5) + .05 * np.sin(np.arange(H)[:, None] * math.pi))[..., None]
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(OUT + "carpet.jpg", quality=92)


def sign():
    """the law, nailed to a post"""
    W, H = 768, 1024
    rng = random.Random(4)
    im = Image.new("RGB", (W, H), (233, 212, 164))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(224 + rng.randrange(-8, 8), 200 + rng.randrange(-8, 8), 150))
    im = im.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(im)
    d.rectangle([34, 34, W - 34, H - 34], outline=(96, 48, 24), width=8)
    d.rectangle([50, 50, W - 50, H - 50], outline=(96, 48, 24), width=3)
    f = lambda s: ImageFont.truetype(font(), s)
    ink = (62, 28, 18)
    def mid(y, t, s, c=ink):
        b = d.textbbox((0, 0), t, font=f(s))
        d.text(((W - b[2]) / 2, y), t, font=f(s), fill=c)
    mid(72, "BY ORDER OF THE KING", 46)
    mid(770, "NO MONSTERS", 82, (150, 20, 24))
    mid(892, "ANY. SIZE. EVER.", 54)
    cx, cy = W / 2, 455          # a round monster behind a red bar
    d.polygon([(cx - 150, cy - 120), (cx - 190, cy - 245), (cx - 70, cy - 170)], fill=ink)
    d.polygon([(cx + 150, cy - 120), (cx + 190, cy - 245), (cx + 70, cy - 170)], fill=ink)
    d.ellipse([cx - 185, cy - 180, cx + 185, cy + 190], fill=ink)
    for s in (-1, 1):
        d.ellipse([cx + s * 72 - 46, cy - 72, cx + s * 72 + 46, cy + 20], fill=(238, 220, 176))
        d.ellipse([cx + s * 62 - 17, cy - 42, cx + s * 62 + 17, cy - 4], fill=ink)
    d.polygon([(cx - 105, cy + 62), (cx + 105, cy + 62), (cx + 60, cy + 128), (cx - 60, cy + 128)], fill=(238, 220, 176))
    for k in range(5):
        x = cx - 92 + k * 42
        d.polygon([(x, cy + 62), (x + 34, cy + 62), (x + 17, cy + 98)], fill=ink)
    d.ellipse([cx - 255, cy - 265, cx + 255, cy + 245], outline=(176, 24, 28), width=34)
    d.line([(cx - 178, cy - 188), (cx + 178, cy + 168)], fill=(176, 24, 28), width=36)
    im.save(OUT + "sign.jpg", quality=93)


def font():
    import glob
    c = glob.glob(ROOT + "/assets/fonts/*.ttf") + glob.glob("/usr/share/fonts/**/*erif*old*.ttf", recursive=True)
    for k in ("MedievalSharp", "Cinzel", "Serif-Bold", "SerifBold", "Montserrat"):
        for q in c:
            if k in q:
                return q
    return c[0]


if __name__ == "__main__":
    B, R_, G = (40, 84, 200), (190, 40, 60), (232, 190, 84)
    window("glass_a", 1, [(40, 84, 200), (60, 120, 225), (80, 150, 235), (34, 60, 160)], ("crown", "egg", "sword"))
    window("glass_b", 2, [(200, 60, 70), (225, 110, 70), (240, 170, 80), (170, 40, 80)], ("flame", "crown", "paw"))
    window("glass_c", 3, [(40, 150, 140), (70, 180, 160), (110, 200, 190), (30, 110, 130)], ("hand", "egg", "flame"))
    rose(), vault(), carpet(), sign()
