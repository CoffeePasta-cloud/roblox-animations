"""A fan of banknotes held in the right hand: python3 tools/make_money.py -> assets/accessories/money_hand.glb
In the hand's rest frame (joint rsh: the arm hangs along -y, the fist ends at y -1.65): the notes start inside the fist and fan out past it, both
faces printed, so with the arm out to the side they stand upright facing front and back. Use {"file", "joint": "rsh", "at": [0, 0, 0]}."""
import io
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_phone import flat  # noqa: E402
from make_slipper import Part, write_glb  # noqa: E402

W, L, N = 0.64, 1.40, 5


def note():
    im = Image.new("RGB", (512, 1024), "#6FBF73"); d = ImageDraw.Draw(im)                  # play money: a plain green note with a big $
    d.rectangle([26, 26, 486, 998], outline="#E9F7DF", width=16); d.rectangle([58, 58, 454, 966], outline="#2F7D45", width=7)
    d.ellipse([106, 362, 406, 662], fill="#E9F7DF", outline="#2F7D45", width=9)
    f = ImageFont.truetype(os.path.join(HERE, "..", "assets", "fonts", FONT), 250); g = ImageFont.truetype(os.path.join(HERE, "..", "assets", "fonts", FONT), 110)
    d.text((256, 512), "$", font=f, fill="#2F7D45", anchor="mm")
    for y in (160, 864):
        d.text((256, y), "100", font=g, fill="#E9F7DF", anchor="mm")
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


FONT = "PatrickHand.ttf"
faces, edges = Part(), Part()
for i in range(N):
    a = math.radians(-26 + 13 * i); z = (i - 2) * 0.05; c, s = math.cos(a), math.sin(a)
    p = lambda x, y, dz: [x * c - y * s, -1.05 + x * s + y * c, z + dz + 0.05 * (y / L) ** 2]
    q = [(-W / 2, 0), (W / 2, 0), (W / 2, -L), (-W / 2, -L)]
    for dz, order in ((0.012, (0, 1, 2, 3)), (-0.012, (1, 0, 3, 2))):
        v = [faces.add(p(*q[k], dz), (u, w)) for k, (u, w) in zip(order, ((0, 0), (1, 0), (1, 1), (0, 1)))]
        faces.quad(*v)
    for k in range(4):
        A, B = q[k], q[(k + 1) % 4]; v = [edges.add(p(*A, 0.012), (0, 0)), edges.add(p(*B, 0.012), (0, 0)), edges.add(p(*B, -0.012), (0, 0)), edges.add(p(*A, -0.012), (0, 0))]
        edges.quad(*v[::-1])
write_glb(os.path.join(HERE, "..", "assets", "accessories", "money_hand.glb"), [(faces, note(), np.array(faces.P), faces.normals()), (edges, flat("#DDEFD2"), np.array(edges.P), edges.normals())])
print("wrote money_hand.glb")
