"""Pictures for this short: the exam paper (blank / graded), the TV movie, hearts, sparkles, "?", the basketball jersey atlas.
Run: python3 make_images.py   (grandpa's old photo is made from the scene itself: build_script.py --photo, then make_photo.py)"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
hand = lambda s: ImageFont.truetype(os.path.join(ROOT, "assets/fonts/PatrickHand.ttf"), s)
bold = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
HEART = lambda cx, cy, r: [(cx + r * math.sin(a) ** 3, cy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [i * math.pi / 60 for i in range(120)]]


pen = lambda s: ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Caveat-Bold.ttf"), s)                    # his handwriting
marker = lambda s: ImageFont.truetype(os.path.join(ROOT, "assets/fonts/CoveredByYourGrace.ttf"), s)        # the teacher's
printed = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", s)


def write(im, x, y, text, font, fill, rnd, stroke=0, gap=1.0):
    """Handwriting: every letter a little off in height, size and tilt; y = the line it sits on."""
    for ch in text:
        f = font(int(rnd.uniform(0.94, 1.07) * write.size)); w = f.getlength(ch); n = int(write.size * 2)
        if ch != " ":
            g = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0)); ImageDraw.Draw(g).text((n, n), ch, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=fill)
            g = g.rotate(rnd.uniform(-6, 6), center=(n, n), resample=Image.BICUBIC); im.paste(g, (int(x - n), int(y - n + rnd.uniform(-0.05, 0.05) * write.size)), g)
        x += w * gap * rnd.uniform(0.96, 1.06)
    return x


def tick(im, x, y, rnd, fill):
    """A check mark from a quick felt pen: pressed hard in the elbow, thinning out in a long flick; no two alike. (x, y) = the elbow."""
    d = ImageDraw.Draw(im); u = rnd.uniform; s = u(0.88, 1.15); lean = u(-9, 9)
    a, e, f = (x - u(30, 44) * s, y - u(26, 44) * s), (x, y), (x + u(74, 104) * s, y - u(84, 122) * s + lean)
    c1, c2 = (x - u(20, 26) * s, y - u(16, 24) * s), (x + u(16, 30) * s, y - u(48, 66) * s)
    q = lambda p0, p1, p2, t: [(1 - t) ** 2 * p0[i] + 2 * t * (1 - t) * p1[i] + t * t * p2[i] for i in (0, 1)]
    for k in range(260):
        t = k / 130; (px, py), w = (q(a, c1, e, t), 3.6 + 4.6 * t ** 0.7) if t < 1 else (q(e, c2, f, t - 1), 8.2 - 6.2 * (t - 1) ** 1.3)
        w += 0.5 * math.sin(k * 0.31 + x); d.ellipse([px - w, py - w, px + w, py + w], fill=fill)


GRAIN = np.random.default_rng(4).normal(0, 1.6, (1200, 900, 1)) + np.asarray(Image.fromarray((np.random.default_rng(5).random((30, 22)) * 255).astype(np.uint8)).resize((900, 1200), Image.BICUBIC), float)[..., None] / 255 * 7 - 5   # paper fibres


def exam(graded):
    """Only the questions are printed; the title, the name, the answers and the marks are written by hand."""
    im = Image.new("RGB", (900, 1200), "#FBF7EA"); im = Image.fromarray(np.clip(np.asarray(im, float) + GRAIN, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r, rt = random.Random(8), random.Random(3); INK, RED = "#1F3FA8", "#D81E2C"
    write.size = 118; write(im, 60, 128, "Math Exam", pen, "#23232C", r, 1); d.line([(58, 146), (300, 141), (560, 147), (842, 142)], fill="#23232C", width=5, joint="curve")
    write.size = 76; write(im, 62, 222, "Name: Grandpa, age 17", pen, INK, r)
    rows = [("1)  12 × 12 =", "144"), ("2)  x² = 81", "x = 9"), ("3)  √196 =", "14"), ("4)  7! =", "5040"), ("5)  3x + 5 = 20", "x = 5"), ("6)  2¹⁰ =", "1024")]
    for i, (q, a) in enumerate(rows):
        y = 452 + 117 * i
        d.line([60, y + 92, 840, y + 92], fill="#C9D3E6", width=3); d.text((66, y + 74), q, font=printed(46), fill="#2A2A33", anchor="ls")
        write.size = 104; write(im, 66 + printed(46).getlength(q) + 30, y + 76, a, pen, INK, r, 1)
        if graded:
            r.randrange(-8, 9); tick(im, 728 + rt.uniform(-16, 16), y + 80 + rt.uniform(-10, 8), rt, RED)
    if graded:
        lay = Image.new("RGBA", (700, 330), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        write.size = 200; write(lay, 92, 200, "100", marker, RED, r, 5, 1.32); write.size = 150; write(lay, 455, 190, "A+", marker, RED, r, 3, 1.1)
        ring = [(218 + (182 + 7 * math.sin(2.3 * a)) * math.cos(a) + 3 * a, 140 + (98 + 5 * math.sin(1.7 * a)) * math.sin(a) - 2 * a) for a in [-2.2 + 6.9 * k / 90 for k in range(91)]]   # one quick loop, its ends overlapping
        q.line(ring, fill=RED, width=11, joint="curve")
        lay = lay.rotate(5, expand=True, resample=Image.BICUBIC); im.paste(lay, (230, 188), lay)
    return im


exam(False).save(os.path.join(HERE, "exam_blank.png")); exam(True).save(os.path.join(HERE, "exam_100.png"))

im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.polygon(HEART(256, 236, 225), fill="#B3123F"); d.polygon(HEART(256, 234, 200), fill="#FF4F81"); d.ellipse([120, 110, 200, 180], fill="#FFC2D4"); im.save(os.path.join(HERE, "heart.png"))
im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
star = lambda R, r: [(256 + (R if k % 2 == 0 else r) * math.cos(k * math.pi / 4), 256 + (R if k % 2 == 0 else r) * math.sin(k * math.pi / 4)) for k in range(8)]
d.polygon(star(230, 34), fill=(255, 236, 150, 255)); im = im.filter(ImageFilter.GaussianBlur(9)); ImageDraw.Draw(im).polygon(star(215, 26), fill="#FFFFFF"); im.save(os.path.join(HERE, "sparkle.png"))
for ch, f in (("?", "question"), ("Z", "z")):
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(im).text((256, 256), ch, font=bold(440), fill="#FFFFFF", anchor="mm", stroke_width=26, stroke_fill="#20222B"); im.save(os.path.join(HERE, f + ".png"))

# jersey: 864 x 720 clothing atlas (see tools/clothing-bake.py): rows torso, larm, rarm, lleg, rleg; columns -x +x -y +y -z +z; v grows upward
A = Image.new("RGBA", (864, 720), (0, 0, 0, 0)); RED, WHT, BLK = (196, 34, 42, 255), (245, 245, 245, 255), (24, 24, 28, 255)
def tile(row, col, wu, hv, fn, swap=False, mirror=False):
    t = Image.new("RGBA", (wu, hv), (0, 0, 0, 0)) if not swap else Image.new("RGBA", (hv, wu), (0, 0, 0, 0))
    fn(ImageDraw.Draw(t), t.size)
    if mirror: t = t.transpose(Image.FLIP_LEFT_RIGHT)            # the back is seen from behind: +x is on the left
    t = t.transpose(Image.FLIP_TOP_BOTTOM)                       # upright picture -> v up
    if swap: t = t.transpose(Image.TRANSPOSE)                    # x faces: u is y (up), v is z
    for g in range(8, -1, -1): A.paste(t, (col * 144 + 8 - g, row * 144 + 8 - g)); A.paste(t, (col * 144 + 8 + g, row * 144 + 8 + g))
    A.paste(t, (col * 144 + 8, row * 144 + 8))
def front(n):
    def f(d, s):
        d.rectangle([0, 0, *s], fill=RED); d.rectangle([0, 0, 7, s[1]], fill=WHT); d.rectangle([s[0] - 8, 0, *s], fill=WHT)
        d.text((s[0] / 2, s[1] * 0.55), n, font=bold(66), fill=WHT, anchor="mm"); d.pieslice([s[0] / 2 - 24, -20, s[0] / 2 + 24, 18], 0, 180, fill=(0, 0, 0, 0), outline=WHT, width=4)
    return f
fill = lambda c: (lambda d, s: d.rectangle([0, 0, *s], fill=c))
def leg(d, s): d.rectangle([0, 0, s[0], s[1] * 0.5], fill=RED); d.rectangle([0, s[1] * 0.45, s[0], s[1] * 0.5], fill=WHT); d.rectangle([0, s[1] * 0.74, *s], fill=WHT); d.rectangle([0, s[1] * 0.82, *s], fill=BLK)
for c in (4, 5): tile(0, c, 128, 128, front("17"), mirror=c == 4)
for c in (0, 1): tile(0, c, 128, 64, fill(RED), swap=True)
for c in (2, 3): tile(0, c, 64, 128, fill(RED))
for r in (3, 4):
    for c in (4, 5): tile(r, c, 64, 128, leg)
    for c in (0, 1): tile(r, c, 128, 64, leg, swap=True)
    tile(r, 2, 64, 64, fill(BLK)); tile(r, 3, 64, 64, fill(RED))
A.save(os.path.join(ROOT, "assets/clothing/jersey.png"))

# the girls' faces: heart eyes over the mouths of the user's own faces
K = 2048; im = Image.new("RGBA", (K, K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for x in (680, 1368): d.polygon(HEART(x, 860, 232), fill=(150, 10, 45, 255)); d.polygon(HEART(x, 860, 208), fill=(240, 50, 90, 255))
eyes = im.resize((1024, 1024), Image.LANCZOS)
for name, k in (("laugh", 1.05), ("cat", 1.0), ("joy", 1.25)):
    src = Image.open(os.path.join(ROOT, "assets/faces", name + ".png")).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
    mouth = src.crop((0, 555, 1024, 1024)); mouth.putalpha(mouth.getchannel("A").point(lambda v: v if v > 24 else 0)); mouth = mouth.crop(mouth.getbbox())
    mouth = mouth.resize((round(mouth.width * k), round(mouth.height * k)), Image.LANCZOS); f = eyes.copy()
    f.alpha_composite(mouth, (512 - mouth.width // 2, 700 - mouth.height // 2 + (25 if name == "laugh" else 0))); f.save(os.path.join(ROOT, "assets/faces", f"heart_{name}.png"))

# the basketball: orange pebbled leather, black seams (longitude x latitude, for the "image" of a sphere prop)
W, H = 2048, 1024
lon, lat = np.meshgrid((np.arange(W) + 0.5) / W * 2 * np.pi, (0.5 - (np.arange(H) + 0.5) / H) * np.pi)
X, Y, Z = np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)
n = 9000; k = np.arange(n) + 0.5; ph = np.arccos(1 - 2 * k / n); th = np.pi * (1 + 5 ** 0.5) * k                          # evenly spread pebbles
dist = cKDTree(np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]).query(np.c_[X.ravel(), Y.ravel(), Z.ravel()], workers=-1)[0].reshape(H, W)
peb = np.clip(1.1 - dist / 0.021, 0, 1)
col = np.array([150, 62, 18.]) + peb[..., None] * np.array([84, 52, 22.])
arc = np.abs(X) - (0.46 + 0.36 * Y * Y / np.maximum(Y * Y + Z * Z, 1e-6))                                                 # the two curved seams, bulging to the middle
seam = np.minimum(np.minimum(np.abs(np.arcsin(np.clip(X, -1, 1))), np.abs(np.arcsin(np.clip(Y, -1, 1)))), np.abs(arc) / np.sqrt(np.maximum(1 - X * X, 0.05)))
a = np.clip((0.046 - seam) / 0.006, 0, 1)[..., None]
Image.fromarray((col * (1 - a) + np.array([24, 17, 15.]) * a).astype(np.uint8)).save(os.path.join(ROOT, "assets/props/basketball.jpg"), quality=92)
print("images done")
