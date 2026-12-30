"""Stand-in faces until the user sends the real ones. Run: .venv/bin/python shorts/toilet-bully/make_faces.py
noob_bruised (start), noob_hurt (after the slap), noob_dark (the eyes in the bully's view), noob_smile (in the hallway),
noob_closed and noob_closed_open (eyes shut, the last scene), bully_hurt (the bully being punched). To use the user's faces, put them in faces/ under the same names
(noob_bruised.png, noob_hurt.png, noob_dark.png); build_script.py takes those first. Eyes and mouths come from the user's own face files."""
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "../../assets/faces"); O = os.path.join(H, "stand_in"); os.makedirs(O, exist_ok=True); N = 1024
load = lambda n: Image.open(os.path.join(F, n + ".png")).convert("RGBA").resize((N, N), Image.LANCZOS)


def blot(im, x, y, rx, ry, rgb, a, blur, rot=0):
    l = Image.new("L", (N, N), 0); ImageDraw.Draw(l).ellipse([x - rx, y - ry, x + rx, y + ry], fill=int(255 * a)); l = l.rotate(rot, center=(x, y)).filter(ImageFilter.GaussianBlur(blur))
    c = Image.new("RGBA", (N, N), rgb + (0,)); c.putalpha(l); im.alpha_composite(c)


def bruises(more=False):
    """Only for the start, till his face goes dark (no plaster)."""
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    blot(im, 640, 400, 125, 105, (96, 40, 120), 0.62, 26); blot(im, 655, 440, 90, 48, (52, 28, 92), 0.55, 16)          # black eye
    blot(im, 292, 610, 92, 64, (196, 62, 52), 0.60, 24); blot(im, 300, 612, 52, 34, (128, 40, 92), 0.45, 14)            # cheek
    blot(im, 610, 735, 48, 30, (150, 50, 84), 0.50, 13); blot(im, 392, 225, 66, 36, (138, 60, 124), 0.42, 17, 12)
    d = ImageDraw.Draw(im)
    for x, y, l in ((262, 578, 62), (280, 602, 74), (268, 628, 56)):                                                     # scrapes
        d.line([(x, y), (x + l, y - 14)], fill=(140, 30, 34, 215), width=7)
    if more:
        blot(im, 300, 590, 130, 105, (214, 52, 44), 0.62, 26)                                                            # the slapped cheek
    return im


cut = lambda f, a, b: Image.fromarray(np.where((np.arange(N) / N >= a)[:, None, None] & (np.arange(N) / N < b)[:, None, None], np.array(f), 0).astype("uint8"))
up = lambda im: ImageChops.offset(im, 0, -85)                      # on the noob the mouth sits higher, clear of the scarf
b = bruises(); b.alpha_composite(cut(load("scared"), 0, 0.55)); b.alpha_composite(up(load("squiggle_mouth"))); b.save(os.path.join(O, "noob_bruised.png"))
a = np.array(load("shy")); a[..., 3] = np.where(a[..., :3].max(-1) > 90, 0, a[..., 3]); e = cut(Image.fromarray(a), 0, 0.60); h = e.copy(); h.alpha_composite(load("squiggle_mouth"))        # squeezed eyes without the blush, the user's squiggle mouth
h.save(os.path.join(O, "bully_hurt.png")); b = bruises(True); b.alpha_composite(e); b.alpha_composite(up(load("squiggle_mouth"))); b.save(os.path.join(O, "noob_hurt.png"))           # the bully who gets hit has no bruises
load("flat_frown").save(os.path.join(O, "noob_closed.png"))
# cheerful, when he has the other one by the collar: the user's happy eyes and laughing mouth, high enough to clear the scarf
m = cut(load("laugh"), 0.58, 1).transform((N, N), Image.AFFINE, (1.12, 0, -0.06 * N, 0, 1.12, 0.01 * N)); f = cut(load("happy"), 0, 0.58).transform((N, N), Image.AFFINE, (1, 0, 0, 0, 1, 40)); f.alpha_composite(m); f.save(os.path.join(O, "noob_smile.png"))
b = cut(load("flat_frown"), 0, 0.62); b.alpha_composite(cut(load("cool_ooh"), 0.62, 1)); b.save(os.path.join(O, "noob_closed_open.png"))        # eyes shut, lips apart
# dark: only the eyes, glowing; the black itself is on the head (headGradient in build_script.py: black at the top, fading down to his own yellow)
im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); e = np.array(load("evil")); e[N // 2 + 40:, :, 3] = 0; e[..., :3] = 245; e = Image.fromarray(e); g = Image.new("RGBA", (N, N), (255, 60, 50, 0)); g.putalpha(e.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
im.alpha_composite(g); im.alpha_composite(e); im.save(os.path.join(O, "noob_dark.png")); print("ok")
