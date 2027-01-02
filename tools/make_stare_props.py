"""Small props for shorts/dont-laugh: python3 tools/make_stare_props.py
assets/accessories/bubble_tea.glb  a takeaway cup of milk tea with pearls, origin = middle of the cup, its straw running from the cup to STRAW (the mouth of the one holding it)
assets/accessories/nose_tissue.glb a folded tissue held under a sore nose, origin = where it touches the face, sticking out along +z
assets/accessories/bump.glb        a round red bump, origin = its centre"""
import io
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_slipper import Part, write_glb  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "accessories")
STRAW = (0.62, 1.32, -0.98)                                        # cup centre -> mouth, in the cup's own axes


def png(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


flat = lambda c: png(Image.new("RGB", (8, 8), c))


def lathe(prof, n=28):
    """prof: [(radius, y)] from bottom to top, outside facing out."""
    p = Part(); rows = []
    for j, (r, y) in enumerate(prof):
        rows.append([p.add([r * math.sin(2 * math.pi * i / n), y, r * math.cos(2 * math.pi * i / n)], (i / n, 1 - j / (len(prof) - 1))) for i in range(n + 1)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            p.quad(a[i], b[i], b[i + 1], a[i + 1])
    return p


def tube(a, b, r, n=14):
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
    u = np.cross(d, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); p = Part()
    rows = [[p.add(list(c + r * (math.cos(2 * math.pi * i / n) * u - math.sin(2 * math.pi * i / n) * v)), (i / n, k)) for i in range(n + 1)] for k, c in enumerate((a, b))]
    for i in range(n):
        p.quad(rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i])
    return p


def out(path, parts):
    write_glb(os.path.join(OUT, path), [(p, t, p.P, p.normals()) for p, t in parts]); print(path)


def tea():
    w, h = 512, 256; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); rng = np.random.default_rng(4)
    for y in range(h):
        k = y / h; d.line([0, y, w, y], fill=tuple(int(a + (b - a) * k) for a, b in zip((238, 214, 184), (196, 142, 96))))
    for _ in range(95):                                            # the pearls lie at the bottom
        x, y = rng.uniform(0, w), h - abs(rng.normal(0, 0.16)) * h - 12; d.ellipse([x - 12, y - 12, x + 12, y + 12], fill="#3A2116"); d.ellipse([x - 7, y - 8, x - 2, y - 3], fill="#8A6550")
    return png(im)


if __name__ == "__main__":
    body = lathe([(0.0, -0.62), (0.36, -0.62), (0.39, -0.58), (0.52, 0.52)]); body.UV = [(u, 1.0 if k < 87 else v) for k, (u, v) in enumerate(body.UV)]
    lid = lathe([(0.52, 0.50), (0.58, 0.52), (0.58, 0.60), (0.52, 0.64), (0.0, 0.66)])
    out("bubble_tea.glb", [(body, tea()), (lid, flat("#F3F1EC")), (tube((0.05, 0.2, -0.05), STRAW, 0.075), flat("#FF7FA8"))])
    t = Part()                                                     # three crumpled folds fanning down and out
    for x0, x1, dx, dy, dz in ((-0.17, 0.05, -0.17, -0.34, 0.20), (-0.06, 0.08, 0.0, -0.42, 0.30), (-0.03, 0.17, 0.18, -0.33, 0.20)):
        a, b = [x0, 0.05, 0.0], [x1, 0.05, 0.0]; m = [(x0 + x1) / 2, 0.0, 0.16]; c, e, f = [x0 + dx, dy, dz * 0.6], [x1 + dx, dy + 0.05, dz * 0.6], [(x0 + x1) / 2 + dx, dy + 0.1, dz + 0.1]
        for q in ((a, c, f, m), (m, f, e, b)):
            i = [t.add(list(v), (0, 0)) for v in q]; t.quad(*i); i = [t.add(list(v), (0, 0)) for v in q]; t.quad(*i[::-1])
    out("nose_tissue.glb", [(t, flat("#FFFFFF"))])
    out("bump.glb", [(lathe([(0.21 * math.sin(a), -0.21 * math.cos(a)) for a in np.linspace(0, math.pi, 12)]), flat("#F09A88"))])
