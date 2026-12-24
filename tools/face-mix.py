"""Face decals: clean up a drawn face and mix eyes and mouths from different faces.

python3 tools/face-mix.py clean <in.png> <out.png>
    White background -> transparent (flood fill from the edges, so white inside the eyes stays), 512x512.
python3 tools/face-mix.py mix <out.png> <eyes face|none> <mouth face|none> [--eyes-dy N] [--mouth-dy N] [--mouth-scale S]
    Eyes = the part of the first face above its eye/mouth gap, mouth = the part of the second below its gap
    (the widest empty horizontal band in the middle of the face). Faces are names in assets/faces (or paths), "none" leaves it out.
python3 tools/face-mix.py wink <out.png> <open face> <closed face> [--right]
    A wink: the closed eye (and half of the face) on the picture's left, or right with --right; the rest from the open face. Full size.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = 512


def load(name):
    p = name if os.path.exists(name) else os.path.join(ROOT, "assets", "faces", name + ".png")
    if name == "face":
        p = os.path.join(ROOT, "assets", "face.png")
    return Image.open(p).convert("RGBA").resize((S, S), Image.LANCZOS)


def clean(src, dst):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    if im.getextrema()[3][0] > 200:   # opaque: flood the white background from every edge pixel
        rgb = im.convert("RGB")
        mark = (255, 0, 255)
        for x, y in [(x, 0) for x in range(0, w, 8)] + [(x, h - 1) for x in range(0, w, 8)] + [(0, y) for y in range(0, h, 8)] + [(w - 1, y) for y in range(0, h, 8)]:
            if rgb.getpixel((x, y)) != mark and sum(rgb.getpixel((x, y))) > 600:
                ImageDraw.floodfill(rgb, (x, y), mark, thresh=90)
        a = np.array(rgb)
        bg = (a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255)
        out = np.dstack([np.array(im.convert("RGB")), np.where(bg, 0, 255).astype(np.uint8)])
        # soften the edge: grey anti-aliasing next to the background becomes dark with partial alpha
        lum = out[:, :, :3].mean(2)
        edge = (~bg) & (lum > 60) & (np.roll(bg, 1, 0) | np.roll(bg, -1, 0) | np.roll(bg, 1, 1) | np.roll(bg, -1, 1))
        out[edge, 3] = (255 - lum[edge]).astype(np.uint8)
        out[edge, :3] = 0
        im = Image.fromarray(out, "RGBA")
    im.resize((S, S), Image.LANCZOS).save(dst)


def wink(dst, open_face, closed, right=False):
    path = lambda n: n if os.path.exists(n) else os.path.join(ROOT, "assets", "faces", n + ".png")
    a, b = Image.open(path(open_face)).convert("RGBA"), Image.open(path(closed)).convert("RGBA")
    b = b.resize(a.size, Image.LANCZOS) if b.size != a.size else b
    w, h = a.size
    box = (w // 2, 0, w, h) if right else (0, 0, w // 2, h)
    a.paste(b.crop(box), box[:2])
    a.save(dst)


def gap(im):
    a = np.array(im)[:, :, 3] > 20
    rows = a.any(1)
    best, cur, bs = (0, 0), 0, 0
    for y in range(int(S * 0.38), int(S * 0.72)):
        if not rows[y]:
            cur += 1
            if cur > best[0]:
                best = (cur, y - cur + 1)
        else:
            cur = 0
    return best[1] + best[0] // 2 if best[0] else int(S * 0.55)


def mix(dst, eyes, mouth, eyes_dy=0, mouth_dy=0, mouth_scale=1.0):
    out = Image.new("RGBA", (S, S))
    if eyes != "none":
        e = load(eyes)
        g = gap(e)
        part = e.crop((0, 0, S, g))
        out.alpha_composite(part, (0, eyes_dy))
    if mouth != "none":
        m = load(mouth)
        g = gap(m)
        part = m.crop((0, g, S, S))
        if mouth_scale != 1:
            bb = part.getbbox()
            if bb:
                c = part.crop(bb)
                c = c.resize((max(1, int(c.width * mouth_scale)), max(1, int(c.height * mouth_scale))), Image.LANCZOS)
                part = Image.new("RGBA", (S, S - g))
                part.alpha_composite(c, ((S - c.width) // 2, max(0, bb[1] + (bb[3] - bb[1] - c.height) // 2)))
        out.alpha_composite(part, (0, g + mouth_dy))
    out.save(dst)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "clean":
        clean(a[1], a[2])
    elif a[0] == "wink":
        wink(a[1], a[2], a[3], "--right" in a)
    else:
        kw = {}
        for k in ("--eyes-dy", "--mouth-dy", "--mouth-scale"):
            if k in a:
                v = a[a.index(k) + 1]
                kw[k[2:].replace("-", "_")] = float(v) if "scale" in k else int(v)
        mix(a[1], a[2], a[3], **kw)
