"""The title card: letters knitted into the scarf, with eyes looking out of the folds. Writes title.png (RGBA, a wide red knitted band)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = os.path.join(ROOT, "node_modules/@fontsource/montserrat/files")


def font(px):
    import glob
    for p in glob.glob("/usr/share/fonts/**/*Serif*Bold.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/*Sans*Bold.ttf", recursive=True) + glob.glob(ROOT + "/assets/fonts/*Bold.ttf"):
        return ImageFont.truetype(p, px)


CW, CH = 9, 8                     # one stitch in pixels
NX, NY = 236, 84                  # the band in stitches
mask = Image.new("L", (NX, NY), 0)
d = ImageDraw.Draw(mask)
d.fontmode = "1"
for txt, px, y in (("THE BOY WITH", 15, 9), ("41 MONSTERS", 30, 24), ("IN HIS SCARF", 20, 55)):
    f = font(px)
    b = d.textbbox((0, 0), txt, font=f)
    d.text(((NX - b[2] - b[0]) / 2, y - b[1]), txt, font=f, fill=255)
M = np.array(mask) > 100
col = np.zeros((NY, NX, 3)) + (196, 26, 38)
yy, xx = np.mgrid[0:NY, 0:NX]
band = (yy < 4) | (yy >= NY - 4)
col[band] = (150, 14, 28)
col[((yy == 5) | (yy == NY - 6)) & (xx % 4 < 2)] = (244, 206, 120)
col[M] = (255, 240, 212)
rng = np.random.default_rng(2)
col *= rng.uniform(.93, 1.05, (NY, NX, 1))
H, W = NY * CH, NX * CW
img = np.zeros((H, W, 3))
Y, X = np.mgrid[0:H, 0:W]
u = (X % CW + .5) / CW - .5                     # two slanting strands a stitch: a V
side = np.abs(u) * 2
Yv = Y + side * CH * .95 - CH * .5
r, c = np.clip((Yv // CH).astype(int), 0, NY - 1), X // CW
v = (Yv % CH) / CH
shade = .42 + .66 * np.clip(1 - ((side - .5) / .52) ** 2, 0, 1) ** .6 * np.clip(1 - ((v - .5) / .62) ** 2, 0, 1) ** .5
shade *= .94 + .08 * np.sin((side * 3 + v * 2) * 9)
img = col[r, c] * shade[..., None]
fold = 1 + .10 * np.sin(X / W * 19 + np.sin(Y / H * 3)) + .05 * np.sin(X / W * 47)
img *= fold[..., None]
im = Image.fromarray(np.clip(img, 0, 255).astype("uint8"))
# soft wavy outline + fringe at both ends
FR = 90
out = Image.new("RGBA", (W + 2 * FR, H + 40), (0, 0, 0, 0))
al = Image.new("L", (W, H), 255)
out.paste(im, (FR, 20), al)
dr = ImageDraw.Draw(out)
for s in (0, 1):
    for i in range(38):
        y = 20 + (i + .5) * H / 38
        x0 = FR if s == 0 else FR + W
        L = rng.uniform(55, 84) * (-1 if s == 0 else 1)
        y1 = y + rng.uniform(-9, 9)
        for w, k in ((15, .62), (10, .95), (4, 1.2)):
            dr.line([(x0, y), (x0 + L * .5, (y + y1) / 2 + 2), (x0 + L, y1)], fill=tuple(int(min(255, q * k)) for q in (196, 26, 38)) + (255,), width=w, joint="curve")
# eyes peeking from little dark folds
def eyes(x, y, s, c, slit):
    g = ImageDraw.Draw(out)
    g.ellipse([x - 62 * s, y - 24 * s, x + 62 * s, y + 24 * s], fill=(26, 4, 10, 255))
    for k in (-1, 1):
        ex = x + k * 27 * s
        g.ellipse([ex - 17 * s, y - 15 * s, ex + 17 * s, y + 15 * s], fill=c + (255,))
        if slit:
            g.ellipse([ex - 4 * s, y - 13 * s, ex + 4 * s, y + 13 * s], fill=(20, 8, 10, 255))
        else:
            g.ellipse([ex - 8 * s, y - 9 * s, ex + 8 * s, y + 9 * s], fill=(20, 8, 10, 255))
            g.ellipse([ex - 1 * s, y - 7 * s, ex + 5 * s, y - 1 * s], fill=(255, 255, 255, 255))
for a in ((215, 150, 1.25, (255, 190, 50), True), (1990, 175, 1.0, (130, 235, 120), False), (2050, 560, 1.3, (120, 210, 255), True), (300, 585, .9, (255, 150, 200), False), (1180, 628, .7, (255, 240, 120), False)):
    eyes(*a)
sh = Image.new("RGBA", (out.width + 80, out.height + 90), (0, 0, 0, 0))
a = Image.new("L", sh.size, 0)
a.paste(out.split()[3].point(lambda q: int(q * .6)), (40, 60))
sh.putalpha(a.filter(ImageFilter.GaussianBlur(20)))
sh.alpha_composite(out, (40, 30))
sh.save(os.path.join(HERE, "title.png"))
print(sh.size)
