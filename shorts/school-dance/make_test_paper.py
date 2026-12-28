"""The failed test on the noob's bedroom floor: python3 shorts/school-dance/make_test_paper.py -> test_f.png
Printed questions, his own silly answers in blue, and the teacher's red pen: an X on every answer and a big F in a ring. No two marks alike."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, "..", "..", "assets", "fonts")
font = lambda name, s: ImageFont.truetype(os.path.join(FONTS, name), s)
W, H, RED, INK, BLACK = 900, 1273, "#D3161C", "#1F3FA8", "#26262E"
R = random.Random(11)
im = Image.fromarray(np.clip(np.full((H, W, 3), (251, 247, 234), float) + np.random.default_rng(4).normal(0, 1.8, (H, W, 1)), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)


def write(x, y, text, name, size, fill, bold=0):
    """Handwriting: every letter a little off in height, size and tilt; y = the line it sits on."""
    for ch in text:
        f = font(name, int(size * R.uniform(0.92, 1.08))); n = size * 2
        if ch != " ":
            g = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0)); ImageDraw.Draw(g).text((n, n), ch, font=f, fill=fill, anchor="ls", stroke_width=bold, stroke_fill=fill)
            g = g.rotate(R.uniform(-8, 8), center=(n, n), resample=Image.BICUBIC); im.paste(g, (int(x - n), int(y - n + R.uniform(-0.05, 0.05) * size)), g)
        x += f.getlength(ch) * R.uniform(0.97, 1.08)
    return x


def pen(pts, w0, w1):
    """One quick red stroke through the points (smooth), pressed w0 at its start and w1 at its end, a little shaky."""
    P = [np.array(p, float) for p in [pts[0], *pts, pts[-1]]]; ph = R.uniform(0, 6)
    for i in range(1, len(P) - 2):
        a, b, c, e = P[i - 1:i + 3]; n = max(8, int(np.linalg.norm(c - b)))
        for k in range(n):
            t = k / n; q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
            u = (i - 1 + t) / (len(P) - 3); w = w0 + (w1 - w0) * u + 0.6 * math.sin(9 * u + ph); d.ellipse([q[0] - w, q[1] - w, q[0] + w, q[1] + w], fill=RED)


def cross(x, y, s):
    j = lambda k=0.13: R.uniform(-k, k) * s
    pen([(x - s + j(), y - s + j()), (x + j(0.1), y + j(0.1)), (x + s + j(), y + s * 0.95 + j())], 14, 9)
    pen([(x + s * 0.95 + j(), y - s * 1.05 + j()), (x + j(0.1), y + j(0.1)), (x - s * 0.9 + j(), y + s * 1.05 + j())], 14.5, 8)


write(44, 150, "Math Test", "Caveat-Bold.ttf", 122, BLACK, 2); d.line([(46, 178), (230, 172), (470, 180)], fill=BLACK, width=6, joint="curve")
write(46, 292, "Name: Noob", "Caveat-Bold.ttf", 92, INK, 2)
rows = [("1)  2 + 2 =", "22"), ("2)  5 × 3 =", "idk"), ("3)  10 − 7 =", "17"), ("4)  9 ÷ 3 =", "93"), ("5)  1 + 1 =", "11"), ("6)  8 × 0 =", "80")]
for i, (q, a) in enumerate(rows):
    y = 538 + 134 * i
    d.line([50, y + 24, W - 50, y + 24], fill="#C9D3E6", width=3); d.text((60, y), q, font=font("PatrickHand.ttf", 82), fill="#2A2A33", anchor="ls")
    write(415, y + 2, a, "Caveat-Bold.ttf", 116, INK, 2)
    cross(730 + R.uniform(-40, 50), y - 28 + R.uniform(-8, 8), R.uniform(56, 66))
    if i in (1, 3, 4):
        cross(462 + R.uniform(-14, 14), y - 26, R.uniform(50, 58))                                # and some right across his answer
# the grade: three strokes and a quick ring whose ends overlap
pen([(638, 88), (626, 200), (604, 352)], 22, 16); pen([(622, 98), (720, 84), (806, 62)], 21, 13); pen([(626, 212), (692, 204), (758, 190)], 20, 12)
pen([(694 + (182 + 8 * math.sin(2.3 * a)) * math.cos(a) + 3 * a, 214 + (186 + 6 * math.sin(1.7 * a)) * math.sin(a) - 2 * a) for a in [-2.0 + 6.9 * k / 24 for k in range(25)]], 11, 7)
im.rotate(180).save(os.path.join(HERE, "test_f.png"))              # upside down: the paper prop curls up at its -x end, and that is to be the top of the page
