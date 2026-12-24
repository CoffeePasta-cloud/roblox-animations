"""Pictures for this short: the exam paper (blank / graded), the TV movie, hearts, sparkles, "?", the basketball jersey atlas.
Run: python3 make_images.py   (grandpa's old photo is made from the scene itself: build_script.py --photo, then make_photo.py)"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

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


def exam(graded):
    """Only the questions are printed; the title, the name, the answers and the marks are written by hand."""
    im = Image.new("RGB", (900, 1200), "#FBF7EA"); d = ImageDraw.Draw(im); r = random.Random(8); INK, RED = "#1F3FA8", "#D81E2C"
    write.size = 118; write(im, 60, 128, "Math Exam", pen, "#23232C", r, 1); d.line([(58, 146), (300, 141), (560, 147), (842, 142)], fill="#23232C", width=5, joint="curve")
    write.size = 76; write(im, 62, 222, "Name: Grandpa, age 17", pen, INK, r)
    rows = [("1)  12 × 12 =", "144"), ("2)  x² = 81", "x = 9"), ("3)  √196 =", "14"), ("4)  7! =", "5040"), ("5)  3x + 5 = 20", "x = 5"), ("6)  2¹⁰ =", "1024")]
    for i, (q, a) in enumerate(rows):
        y = 452 + 117 * i
        d.line([60, y + 92, 840, y + 92], fill="#C9D3E6", width=3); d.text((66, y + 74), q, font=printed(46), fill="#2A2A33", anchor="ls")
        write.size = 104; write(im, 66 + printed(46).getlength(q) + 30, y + 76, a, pen, INK, r, 1)
        if graded:
            k = r.randrange(-8, 9); d.line([(700, y + 50 + k), (726, y + 84 + k), (752, y + 44), (806, y - 4 + k)], fill=RED, width=12, joint="curve")
    if graded:
        lay = Image.new("RGBA", (700, 330), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        write.size = 200; write(lay, 92, 200, "100", marker, RED, r, 5, 1.32); write.size = 150; write(lay, 455, 190, "A+", marker, RED, r, 3, 1.1)
        ring = [(218 + (182 + 7 * math.sin(2.3 * a)) * math.cos(a) + 3 * a, 140 + (98 + 5 * math.sin(1.7 * a)) * math.sin(a) - 2 * a) for a in [-2.2 + 6.9 * k / 90 for k in range(91)]]   # one quick loop, its ends overlapping
        q.line(ring, fill=RED, width=11, joint="curve")
        lay = lay.rotate(5, expand=True, resample=Image.BICUBIC); im.paste(lay, (230, 188), lay)
    return im


exam(False).save(os.path.join(HERE, "exam_blank.png")); exam(True).save(os.path.join(HERE, "exam_100.png"))

tv = Image.new("RGB", (760, 400), "#C9C9C9"); d = ImageDraw.Draw(tv)               # an old black-and-white western
for y in range(260): d.line([0, y, 760, y], fill=(150 + y // 4,) * 3)
d.ellipse([500, 50, 620, 170], fill="#F4F4F4"); d.polygon([(0, 270), (130, 130), (260, 270)], fill="#6E6E6E"); d.polygon([(180, 270), (340, 90), (500, 270)], fill="#5A5A5A")
d.rectangle([0, 260, 760, 400], fill="#8C8C8C")
for x in (250, 520):                                                                  # two cowboys
    d.rectangle([x - 26, 210, x + 26, 300], fill="#1C1C1C"); d.ellipse([x - 22, 165, x + 22, 212], fill="#2A2A2A"); d.rectangle([x - 48, 172, x + 48, 184], fill="#101010"); d.rectangle([x - 24, 142, x + 24, 176], fill="#101010")
    d.rectangle([x - 24, 300, x - 5, 360], fill="#1C1C1C"); d.rectangle([x + 5, 300, x + 24, 360], fill="#1C1C1C")
d.line([276, 235, 330, 232], fill="#1C1C1C", width=14); d.line([494, 235, 440, 232], fill="#1C1C1C", width=14)
random.seed(3)
for _ in range(14): x = random.randrange(760); d.line([x, 0, x + 1, 400], fill="#DDDDDD", width=1)
tv.save(os.path.join(HERE, "tv.png"))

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
print("images done")

# the girls' face: heart eyes, open smile
K = 2048; im = Image.new("RGBA", (K, K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for x in (680, 1368): d.polygon(HEART(x, 860, 232), fill=(150, 10, 45, 255)); d.polygon(HEART(x, 860, 208), fill=(240, 50, 90, 255))
m = [(780, 1260), (1268, 1260), (1200, 1460), (1024, 1544), (848, 1460)]
d.polygon(m, fill=(120, 30, 40, 255)); d.line(m + m[:2], fill=(12, 12, 12, 255), width=28, joint="curve"); d.ellipse([928, 1422, 1120, 1518], fill=(240, 120, 140, 255))
im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(ROOT, "assets/faces/heart_eyes.png"))
