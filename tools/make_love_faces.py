"""Faces for love-story shorts, drawn over the user's own faces where one exists: python3 tools/make_love_faces.py
pretty        big open eyes with lashes, blush, soft smile (line style of the user's cool / smile faces)
pretty_wow    the same eyes wide open, small open mouth (surprised)
pretty_smile  the user's "smile" + blush
love          heart eyes, open smile (boys staring at her)
shy           the user's "laugh" eyes (><), wobbly mouth, blush (a nervous confession)
granny        the user's "happy" closed eyes and smile + blush and laugh lines"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "faces")
N, K = 1024, 3                       # final size, supersampling
S = N * K


def new():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)


def pt(*a):
    return [(x * S, y * S) for x, y in a]


def bez(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def stroke(d, pts, w0, w1, col=(20, 14, 16, 255)):
    """A brush line: width goes w0 -> max in the middle -> w1 (fractions of the face)."""
    n = len(pts) - 1
    for i, (x, y) in enumerate(pts):
        u = i / n; w = (w0 * (1 - u) + w1 * u + (max(w0, w1) * 0.6) * math.sin(math.pi * u)) * S / 2
        d.ellipse([x * S - w, y * S - w, x * S + w, y * S + w], fill=col)


def blush(im, y=0.60, dx=0.265, a=120, col=(240, 92, 110)):
    b = Image.new("RGBA", (S, S), col + (0,)); d = ImageDraw.Draw(b)
    for s in (-1, 1):
        cx = 0.5 + s * dx; d.ellipse([(cx - 0.075) * S, (y - 0.036) * S, (cx + 0.075) * S, (y + 0.036) * S], fill=col + (a,))
    b = b.filter(ImageFilter.GaussianBlur(0.018 * S)); d = ImageDraw.Draw(b)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            x = 0.5 + s * dx + 0.034 * k; d.line(pt((x + 0.009, y - 0.019), (x - 0.009, y + 0.019)), fill=(222, 66, 88, 200), width=int(0.0055 * S))
    return Image.alpha_composite(b, im)


def eye(d, s, wide=0.0):
    """One open eye; s = -1 left of the picture, 1 right."""
    cx, cy = 0.5 + s * 0.185, 0.43
    X = lambda x: cx + s * x                                   # x > 0 = toward the temple
    h = 0.078 + wide
    out = bez((X(-0.080), cy + 0.012), (X(-0.030), cy - h * 1.75), (X(0.092), cy - 0.018)) + bez((X(0.092), cy - 0.018), (X(0.055), cy + 0.105), (X(-0.080), cy + 0.012))[1:]
    d.polygon([(x * S, y * S) for x, y in out], fill=(255, 255, 255, 255))
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in out], fill=255)
    iris = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(iris)
    ix, iy, r = X(0.0), cy - 0.010, 0.054 + wide * 0.3
    E = lambda x, y, a, b, c: g.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=c)
    E(ix, iy, r, r * 1.25, (58, 32, 20, 255)); E(ix, iy + 0.012, r * 0.84, r * 1.0, (128, 78, 44, 255)); E(ix, iy + 0.030, r * 0.62, r * 0.6, (190, 128, 74, 255))
    E(ix, iy - 0.002, r * 0.42, r * 0.62, (26, 14, 12, 255))
    E(ix - 0.018, iy - 0.030, 0.017, 0.020, (255, 255, 255, 255)); E(ix + 0.020, iy + 0.028, 0.008, 0.010, (255, 255, 255, 235))
    clip = Image.new("RGBA", (S, S), (0, 0, 0, 0)); clip.paste(iris, (0, 0), m); d._image.alpha_composite(clip)
    stroke(d, bez((X(-0.082), cy + 0.012), (X(-0.030), cy - h * 1.80), (X(0.100), cy - 0.024)), 0.009, 0.020)       # upper lid
    for x0, y0, x1, y1 in ((0.060, -0.060, 0.098, -0.092), (0.080, -0.044, 0.126, -0.066), (0.096, -0.026, 0.144, -0.036)):   # lashes
        stroke(d, bez((X(x0), cy + y0), (X((x0 + x1) / 2), cy + (y0 + y1) / 2 + 0.008), (X(x1), cy + y1)), 0.012, 0.003)
    stroke(d, bez((X(0.074), cy + 0.038), (X(0.040), cy + 0.060), (X(-0.010), cy + 0.058)), 0.005, 0.002)           # lower lid
    stroke(d, bez((X(-0.072), cy - 0.128 - wide), (X(0.010), cy - 0.176 - wide), (X(0.105), cy - 0.122 - wide)), 0.006, 0.004, (92, 62, 42, 255))   # brow


def user(name):
    return Image.open(os.path.join(F, name + ".png")).convert("RGBA").resize((S, S), Image.LANCZOS)


def save(im, name):
    im.resize((N, N), Image.LANCZOS).save(os.path.join(F, name + ".png")); print("wrote", name)


im, d = new(); d._image = im
eye(d, -1); eye(d, 1); stroke(d, bez((0.445, 0.690), (0.500, 0.728), (0.555, 0.690)), 0.004, 0.004, (150, 48, 52, 255)); stroke(d, bez((0.475, 0.725), (0.5, 0.735), (0.525, 0.725)), 0.002, 0.002, (214, 120, 118, 255))
save(blush(im), "pretty")
im, d = new(); d._image = im
eye(d, -1, 0.014); eye(d, 1, 0.014); d.ellipse([0.472 * S, 0.672 * S, 0.528 * S, 0.742 * S], fill=(120, 34, 40, 255)); d.ellipse([0.482 * S, 0.712 * S, 0.518 * S, 0.740 * S], fill=(226, 112, 112, 255))
save(blush(im), "pretty_wow")
save(blush(user("smile"), y=0.62), "pretty_smile")

im, d = new()
for s in (-1, 1):
    cx, cy, w = 0.5 + s * 0.17, 0.40, 0.20
    H = [(16 * math.sin(a) ** 3 / 32, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.5) / 32) for a in [2 * math.pi * i / 90 for i in range(90)]]
    for k, c in ((1.16, (20, 14, 16, 255)), (1.0, (236, 40, 74, 255))):
        d.polygon([((cx + x * w * k) * S, (cy - y * w * k) * S) for x, y in H], fill=c)
    d.ellipse([(cx - 0.062) * S, (cy - 0.066) * S, (cx - 0.030) * S, (cy - 0.034) * S], fill=(255, 220, 228, 255))
d.pieslice([0.395 * S, 0.54 * S, 0.605 * S, 0.80 * S], 0, 180, fill=(20, 14, 16, 255)); d.pieslice([0.44 * S, 0.68 * S, 0.56 * S, 0.785 * S], 0, 180, fill=(232, 96, 110, 255))
save(im, "love")

u = user("laugh"); keep = u.copy(); keep.paste((0, 0, 0, 0), [0, int(0.52 * S), S, S])       # its >< eyes and brows only
d = ImageDraw.Draw(keep); wob = [(0.41 + 0.18 * i / 60, 0.665 + 0.016 * math.sin(i / 60 * 4 * math.pi)) for i in range(61)]; stroke(d, wob, 0.013, 0.013, (0, 0, 0, 255))
save(blush(keep, y=0.575, dx=0.25, a=150), "shy")

g = user("happy"); d = ImageDraw.Draw(g)
for s in (-1, 1):
    X = lambda x: 0.5 + s * x
    for k in (0, 1):                                                                            # crow's feet
        stroke(d, bez((X(0.300), 0.40 + 0.035 * k), (X(0.325), 0.398 + 0.045 * k), (X(0.352), 0.385 + 0.060 * k)), 0.006, 0.003, (120, 78, 58, 230))
    stroke(d, bez((X(0.075), 0.455), (X(0.135), 0.490), (X(0.205), 0.462)), 0.004, 0.004, (150, 100, 76, 200))  # under the eyes
    stroke(d, bez((X(0.205), 0.60), (X(0.250), 0.665), (X(0.232), 0.745)), 0.004, 0.006, (120, 78, 58, 220))     # smile lines
for k in (0, 1):
    stroke(d, bez((0.40 + 0.02 * k, 0.215 + 0.04 * k), (0.5, 0.200 + 0.04 * k), (0.60 - 0.02 * k, 0.215 + 0.04 * k)), 0.003, 0.003, (150, 100, 76, 190))   # forehead
save(blush(g, y=0.585, dx=0.255, a=95), "granny")
