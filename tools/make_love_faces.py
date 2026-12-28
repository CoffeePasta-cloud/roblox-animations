"""Faces for love-story shorts, drawn over the user's own faces where one exists: python3 tools/make_love_faces.py
lashes_pink, lashes_joy_pink   the user's "lashes" and "lashes_joy" with the black cheek scratches taken off and the pink blush on (young granny)
lashes_wow    the open eyes of "lashes" + the open mouth of "lashes_joy", same pink blush (surprised)
love          heart eyes + the mouth of the user's "laugh" (boys staring at her)
shy           the user's "laugh" eyes (><), wobbly mouth, blush (a nervous confession)
happy_pink, ooh_pink   the user's "happy" and "ooh" with the pink blush (mom, looking at dad)
granny        the user's "happy" closed eyes and smile + blush and laugh lines"""
import math
import os

import numpy as np
from scipy import ndimage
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


def user(name):
    return Image.open(os.path.join(F, name + ".png")).convert("RGBA").resize((S, S), Image.LANCZOS)


def save(im, name):
    im.resize((N, N), Image.LANCZOS).save(os.path.join(F, name + ".png")); print("wrote", name)


def part(im, y0, y1):
    """Only the rows y0..y1 (fractions) of a face: its eyes or its mouth."""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); box = (0, int(y0 * S), S, int(y1 * S)); o.paste(im.crop(box), box); return o


def no_scratches(name):
    """The user's face without its black blush lines: the separate little strokes low on the outer cheeks."""
    a = np.array(Image.open(os.path.join(F, name + ".png")).convert("RGBA")); n = a.shape[0]
    lab, _ = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    for i, (y, x) in enumerate(ndimage.find_objects(lab), 1):
        if y.start > 0.55 * n and y.stop < 0.67 * n and (x.stop < 0.14 * n or x.start > 0.82 * n):
            a[lab == i] = 0
    return Image.fromarray(a).resize((S, S), Image.LANCZOS)


PINK = dict(y=0.632, dx=0.285)
eyes, joy = no_scratches("lashes"), no_scratches("lashes_joy")
save(blush(eyes, **PINK), "lashes_pink"); save(blush(joy, **PINK), "lashes_joy_pink")
save(blush(Image.alpha_composite(part(eyes, 0, 0.66), part(joy, 0.68, 1)), **PINK), "lashes_wow")

im, d = new()
for s in (-1, 1):
    cx, cy, w = 0.5 + s * 0.17, 0.40, 0.20
    H = [(16 * math.sin(a) ** 3 / 32, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.5) / 32) for a in [2 * math.pi * i / 90 for i in range(90)]]
    for k, c in ((1.16, (20, 14, 16, 255)), (1.0, (236, 40, 74, 255))):
        d.polygon([((cx + x * w * k) * S, (cy - y * w * k) * S) for x, y in H], fill=c)
    d.ellipse([(cx - 0.062) * S, (cy - 0.066) * S, (cx - 0.030) * S, (cy - 0.034) * S], fill=(255, 220, 228, 255))
save(Image.alpha_composite(im, part(user("laugh"), 0.52, 1)), "love")

keep = part(user("laugh"), 0, 0.52)                                                            # its >< eyes and brows only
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
save(blush(user("young_mom"), **PINK), "young_mom_pink")          # young mom: the user's face, blushing
save(blush(user("happy"), y=0.585, dx=0.255), "happy_pink"); save(blush(user("ooh"), y=0.575, dx=0.255), "ooh_pink")

# dad's smug mouth (user's wish): the mouth of the user's own "smug" face. In his youth it takes the place of the flat line; today it sits in the gap of the beard, the beard kept clear of it
sm = part(user("smug"), 0.57, 0.76); sm = sm.crop(sm.getbbox())


def smug(base, x, y, k, margin=0.0):
    """The smug mouth, k times its size, its middle at x, y (fractions of the face); hair closer than margin is taken away."""
    m = sm.resize((int(sm.width * k), int(sm.height * k)), Image.LANCZOS); o = Image.new("RGBA", base.size, (0, 0, 0, 0)); o.paste(m, (int(x * S - m.width / 2), int(y * S - m.height / 2)))
    if margin:
        near = ndimage.distance_transform_edt(np.asarray(o)[::4, ::4, 3] < 90) * 4 / S; b = np.asarray(base).copy(); keep = np.clip((near - margin) / 0.006, 0, 1); keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).resize(base.size, Image.BILINEAR)) / 255.0
        low = np.arange(S)[:, None] > 0.50 * S; b[..., 3] = np.where(low, b[..., 3] * keep, b[..., 3]).astype(np.uint8); base = Image.fromarray(b)
    return Image.alpha_composite(base, o)


yd = user("dad_young"); a = np.asarray(yd).copy(); a[int(0.68 * S):int(0.80 * S), :, 3] = 0; save(smug(Image.fromarray(a), 0.465, 0.70, 1.0), "dad_young_smug")
save(smug(user("dad"), 0.500, 0.668, 0.84, 0.024), "dad_smug")
