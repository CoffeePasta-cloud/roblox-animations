"""Smartphone accessory: python3 tools/make_phone.py -> assets/accessories/phone.glb and phone_hand.glb
A rounded-looking slab 0.55 x 1.0 x 0.07 studs (x, y, z): a pink case, a black bezel and a lit screen (a chat/feed app) on +z,
camera bump on -z. Also writes phone_black.glb / phone_black_hand.glb: black case with black camera lenses. Held in the right hand (joint rsh), it extends past the fist; with the arm pitched forward the screen faces up.
phone_hand.glb is the same phone laid in the hand's rest frame so that, with the arm pitched forward ~1.3 rad, it stands up
in front of the chest leaning away ~20 degrees, screen toward the holder's face (the "phoneHand" preset, pose sitPhone)."""
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_slipper import Part, write_glb  # noqa: E402

W, H, D = 0.55, 1.0, 0.07


def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()


def flat(color):
    return png(Image.new("RGB", (8, 8), color))


def screen_tex():
    w, h = 220, 400
    im = Image.new("RGB", (w, h), "#101014"); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w - 10, h - 10], 18, fill="#F4F6FA")            # app
    d.rectangle([10, 10, w - 10, 58], fill="#E1306C")                              # header bar
    d.ellipse([22, 20, 50, 48], fill="#FFFFFF")
    d.rectangle([60, 28, 150, 40], fill="#FFFFFF")
    y = 70
    for k, c in enumerate(("#7FB2F0", "#F5B971", "#9AD3A0")):                     # feed posts
        d.ellipse([22, y, 44, y + 22], fill="#C9CED6"); d.rectangle([52, y + 6, 140, y + 14], fill="#C9CED6")
        d.rounded_rectangle([22, y + 30, w - 22, y + 92], 8, fill=c)
        for j in range(3):
            d.ellipse([28 + 22 * j, y + 98, 42 + 22 * j, y + 112], fill="#E1306C" if j == 0 else "#AEB4BE")
        y += 122
    return png(im)


def box(p, x0, x1, y0, y1, z0, z1):
    """Six quads (UVs per face 0..1), wound outward."""
    c = [[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    idx = lambda x, y, z: c[(x << 2) | (y << 1) | z]
    faces = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)),
             ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
             ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))]
    for f in faces:
        v = [p.add(idx(*q), uv) for q, uv in zip(f, ((0, 1), (1, 1), (1, 0), (0, 0)))]
        p.quad(v[0], v[3], v[2], v[1])


def build(sign, case_col="#F28DB2", lens_col=None):
    """sign +1: screen on +z (phone.glb); -1: screen on -z, texture mirrored so it reads right from that side.
    lens_col: a camera lens on the bump, in its own colour (the black phone)."""
    case, bezel, scr, lens = Part(), Part(), Part(), Part()
    z0, z1 = (-D / 2, D / 2 - 0.01) if sign > 0 else (-D / 2 + 0.01, D / 2)
    box(case, -W / 2, W / 2, -H / 2, H / 2, z0, z1)
    bz = (-D / 2 - 0.03, -D / 2) if sign > 0 else (D / 2, D / 2 + 0.03)
    box(case, -W / 2 + 0.06, -W / 2 + 0.2, H / 2 - 0.2, H / 2 - 0.06, *bz)                         # camera bump
    lz = (bz[0] - 0.02, bz[0]) if sign > 0 else (bz[1], bz[1] + 0.02)
    for cy in (H / 2 - 0.1, H / 2 - 0.16):                                                        # two lenses on the bump
        box(lens, -W / 2 + 0.1, -W / 2 + 0.16, cy - 0.025, cy + 0.025, *lz)
    f = D / 2 * sign
    box(bezel, -W / 2 + 0.01, W / 2 - 0.01, -H / 2 + 0.01, H / 2 - 0.01, *sorted((f - 0.01 * sign, f)))
    box(scr, -W / 2 + 0.04, W / 2 - 0.04, -H / 2 + 0.05, H / 2 - 0.05, *sorted((f, f + 0.004 * sign)))
    st = screen_tex() if sign > 0 else png(Image.open(io.BytesIO(screen_tex())).transpose(Image.FLIP_LEFT_RIGHT))
    out = [(case, flat(case_col)), (bezel, flat("#121214")), (scr, st)]
    return out + [(lens, flat(lens_col))] if lens_col else out


def main(case_col="#F28DB2", lens_col=None, suffix=""):
    here = os.path.join(os.path.dirname(__file__), "..", "assets", "accessories")
    parts = [(p, t, p.P, p.normals()) for p, t in build(1, case_col, lens_col)]
    write_glb(os.path.join(here, f"phone{suffix}.glb"), parts); print(f"wrote phone{suffix}.glb")
    th = np.radians(94.3); c, s_ = np.cos(th), np.sin(th)
    R = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])          # long axis y -> (0, -0.075, 0.997), screen -z -> (0, 0.997, 0.075)
    parts = []
    for p, t in build(-1, case_col, lens_col):
        P = np.array(p.P) @ R.T
        p.P = P.tolist()
        parts.append((p, t, P, p.normals()))
    write_glb(os.path.join(here, f"phone{suffix}_hand.glb"), parts); print(f"wrote phone{suffix}_hand.glb")


if __name__ == "__main__":
    main()
    main("#1B1B1F", "#000000", "_black")   # black case, black camera lenses (phone_black.glb, phone_black_hand.glb)
