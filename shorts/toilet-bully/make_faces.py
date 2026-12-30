"""Stand-in faces until the user sends the real ones. Run: .venv/bin/python shorts/toilet-bully/make_faces.py
noob_bruised (start), noob_hurt (after the slap), noob_dark (from 4.06 s). To use the user's faces, put them in faces/ under the same names
(noob_bruised.png, noob_hurt.png, noob_dark.png); build_script.py takes those first. Eyes and mouths come from the user's own face files."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "../../assets/faces"); O = os.path.join(H, "stand_in"); os.makedirs(O, exist_ok=True); N = 1024
load = lambda n: Image.open(os.path.join(F, n + ".png")).convert("RGBA").resize((N, N), Image.LANCZOS)


def blot(im, x, y, rx, ry, rgb, a, blur, rot=0):
    l = Image.new("L", (N, N), 0); ImageDraw.Draw(l).ellipse([x - rx, y - ry, x + rx, y + ry], fill=int(255 * a)); l = l.rotate(rot, center=(x, y)).filter(ImageFilter.GaussianBlur(blur))
    c = Image.new("RGBA", (N, N), rgb + (0,)); c.putalpha(l); im.alpha_composite(c)


def bruises(more=False):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    blot(im, 640, 400, 125, 105, (96, 40, 120), 0.62, 26); blot(im, 655, 440, 90, 48, (52, 28, 92), 0.55, 16)          # black eye
    blot(im, 292, 610, 92, 64, (196, 62, 52), 0.60, 24); blot(im, 300, 612, 52, 34, (128, 40, 92), 0.45, 14)            # cheek
    blot(im, 610, 735, 48, 30, (150, 50, 84), 0.50, 13); blot(im, 392, 225, 66, 36, (138, 60, 124), 0.42, 17, 12)
    d = ImageDraw.Draw(im)
    for x, y, l in ((262, 578, 62), (280, 602, 74), (268, 628, 56)):                                                     # scrapes
        d.line([(x, y), (x + l, y - 14)], fill=(140, 30, 34, 215), width=7)
    p = Image.new("RGBA", (300, 110), (0, 0, 0, 0)); q = ImageDraw.Draw(p); q.rounded_rectangle([4, 20, 296, 90], 34, fill=(236, 190, 146, 255), outline=(176, 128, 88, 255), width=5); q.rounded_rectangle([104, 22, 196, 88], 6, fill=(248, 218, 184, 255))
    for i in range(3):
        for k in range(2):
            q.ellipse([120 + 24 * i, 38 + 24 * k, 128 + 24 * i, 46 + 24 * k], fill=(190, 145, 105, 255))
    p = p.rotate(-24, expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (610, 170))                            # plaster on the brow
    if more:
        blot(im, 300, 590, 130, 105, (214, 52, 44), 0.62, 26)                                                            # the slapped cheek
    return im


for name, face, more in (("noob_bruised", "scared", False), ("noob_hurt", "shy", True)):
    b = bruises(more); f = load(face)
    if face == "shy":                                            # without the pink blush of that face
        a = np.array(f); a[..., 3] = np.where(a[..., :3].max(-1) > 90, 0, a[..., 3]); f = Image.fromarray(a)
    b.alpha_composite(f); b.save(os.path.join(O, name + ".png"))
yy, xx = np.mgrid[0:N, 0:N] / N                                   # blacked out: the whole face in shadow, only the eyes cut through it
r = np.sqrt(((xx - 0.5) / 0.60) ** 2 + ((yy - 0.40) / 0.66) ** 2); a = np.clip((1.02 - r) / 0.24, 0, 1); a = a * a * (3 - 2 * a) * 0.97
im = np.zeros((N, N, 4), np.uint8); im[..., :3] = (8, 6, 10); im[..., 3] = a * 255; im = Image.fromarray(im)
e = np.array(load("evil")); e[N // 2 + 40:, :, 3] = 0; e[..., :3] = 245; e = Image.fromarray(e); g = Image.new("RGBA", (N, N), (255, 60, 50, 0)); g.putalpha(e.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
im.alpha_composite(g); im.alpha_composite(e); im.save(os.path.join(O, "noob_dark.png")); print("ok")
