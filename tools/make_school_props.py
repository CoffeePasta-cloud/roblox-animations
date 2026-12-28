"""Props for the school yard set: python3 tools/make_school_props.py [font.ttf]
assets/props/        sakura0/1/2.glb  a whole cherry canopy in one mesh (about 1 unit across, origin at its middle; "scale" = its width in studs)
                     school_sign.png, gate_sign.png (when a font is given)
assets/accessories/  backpack.glb  a school bag for joint "root" (textured grey-white, so "color" tints it), worn on the back, straps over the front
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_memory_props import ACC, PROPS, flat, grad  # noqa: E402
from make_slipper import Part, write_glb  # noqa: E402


def icosphere(n=2):
    g = (1 + 5 ** .5) / 2
    V = [np.array(v, float) / math.hypot(1, g) for v in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, G = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            x, y, z = m(a, b), m(b, c), m(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), F


def canopy(path, seed):
    """Lumpy blossom clouds plus loose flower sprigs round them; lit from the top by its gradient (v = height)."""
    R = np.random.default_rng(seed); V, F = icosphere(2)
    P, N, UV, I = [], [], [], []
    blobs = []
    for i in range(17):
        a, r = R.uniform(0, 2 * math.pi), 0.33 * math.sqrt(R.random()); y = 0.13 * (1 - (r / 0.33) ** 2) + R.uniform(-0.09, 0.07)
        blobs.append((np.array([r * math.cos(a), y, r * math.sin(a)]), R.uniform(0.115, 0.175)))
    for c, s in blobs:
        f, ph = R.uniform(4, 7, (3, 3)), R.uniform(0, 6.3, 3)
        lump = 1 + 0.10 * np.sin(V @ f[0] + ph[0]) + 0.07 * np.sin(2.1 * (V @ f[1]) + ph[1]) + 0.05 * np.sin(3.3 * (V @ f[2]) + ph[2])
        Q = V * lump[:, None] * s * np.array([1.08, 0.86, 1.08]) + c; b = len(P)
        n = V + 0.35 * R.normal(size=V.shape) * 0.5; n /= np.linalg.norm(n, axis=1)[:, None]            # ruffled normals: petals, not plastic
        P += Q.tolist(); N += n.tolist(); UV += [(0.5, float(np.clip(0.55 - q[1] * 1.5 - 0.10 * v[1] + R.uniform(-.07, .07), 0.02, 0.98))) for q, v in zip(Q, V)]
        I += [b + k for t in F for k in t]
        for _ in range(26):                                              # sprigs: little crossed petals standing off the cloud
            d = R.normal(size=3); d /= np.linalg.norm(d); q0 = c + d * s * np.array([1.08, 0.86, 1.08]) * R.uniform(0.98, 1.13); w = R.uniform(0.010, 0.019)
            u = np.cross(d, R.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u); tv = float(np.clip(0.42 - q0[1] * 1.5 + R.uniform(-.2, .1), 0.02, 0.98))
            for ax in (u, v):
                b = len(P); o = np.cross(ax, d)
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    P.append((q0 + ax * w * sx + (d * 0.7 + o * 0.5) * w * sy).tolist()); N.append(((d + np.array([0, .4, 0])) / np.linalg.norm(d + np.array([0, .4, 0]))).tolist()); UV.append((0.5, tv))
                I += [b, b + 1, b + 2, b, b + 2, b + 3, b, b + 2, b + 1, b, b + 3, b + 2]
    p = Part(); p.P, p.UV, p.I = P, UV, I
    write_glb(path, [(p, grad("#FFE9F0", "#E98FB2"), P, np.array(N))])


def rbox(p, c, h, r=0.12, n=4, taper=0.0):
    """A rounded box, centre c, half sizes h; taper pulls the top in along z."""
    c, h = np.array(c, float), np.array(h, float); r = min(r, *(h * 0.98))
    for ax in range(3):
        for sg in (-1, 1):
            u, v = (ax + 1) % 3, (ax + 2) % 3; ids = []
            for j in range(n + 1):
                row = []
                for i in range(n + 1):
                    q = np.zeros(3); q[ax] = sg
                    g = lambda t: math.copysign(1 - (1 - abs(t)) ** 1.0, t)
                    q[u], q[v] = g(2 * i / n - 1), g(2 * j / n - 1)
                    w = q * h; core = np.clip(w, -(h - r), h - r); d = w - core; L = np.linalg.norm(d); w = core + d / L * r if L > 1e-6 else w
                    if taper:
                        w[2] *= 1 - taper * (w[1] / h[1] + 1) / 2
                    row.append(p.add((w + c).tolist(), (i / n, j / n)))
                ids.append(row)
            for j in range(n):
                for i in range(n):
                    a, b, cc, d = ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i]
                    p.quad(*((a, d, cc, b) if sg > 0 else (a, b, cc, d)))


def backpack(path):
    """Torso is x -1..1, y 2..4, z -0.5..0.5 (character studs); the origin here is the torso joint (0, 3, 0)."""
    body, dark, metal = Part(), Part(), Part()
    rbox(body, (0, -0.10, -0.89), (0.78, 0.92, 0.36), 0.26, 6)                       # main bag
    rbox(body, (0, -0.46, -1.27), (0.56, 0.44, 0.16), 0.13, 5)                       # front pocket
    rbox(dark, (0, -0.02, -1.42), (0.50, 0.035, 0.03), 0.02, 2)                      # pocket zip
    rbox(dark, (0, 0.44, -1.235), (0.58, 0.035, 0.03), 0.02, 2)                      # main zip
    rbox(dark, (0, 0.90, -0.80), (0.20, 0.06, 0.06), 0.05, 3)                        # handle
    for s in (-1, 1):                                                                 # straps: over the shoulders, down the chest
        rbox(dark, (s * 0.62, 1.045, -0.02), (0.13, 0.05, 0.60), 0.04, 3); rbox(dark, (s * 0.62, 0.40, 0.55), (0.13, 0.68, 0.045), 0.04, 3)
        rbox(metal, (s * 0.62, -0.02, 0.605), (0.15, 0.05, 0.02), 0.015, 2)
    write_glb(path, [(body, grad("#FFFFFF", "#D8D8DC"), body.P, body.normals()), (dark, flat("#8C8C94"), dark.P, dark.normals()), (metal, flat("#F2F2F2"), metal.P, metal.normals())])


def sign(path, text, size, bg, fg, font, px, border=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", size, bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, px)
    if border:
        d.rounded_rectangle([10, 10, size[0] - 11, size[1] - 11], 26, outline=border, width=9)
    d.text((size[0] / 2, size[1] / 2 - px * 0.04), text, font=f, fill=fg, anchor="mm"); im.save(path)


if __name__ == "__main__":
    for i in range(3):
        canopy(os.path.join(PROPS, f"sakura{i}.glb"), 11 + i)
    backpack(os.path.join(ACC, "backpack.glb"))
    if len(sys.argv) > 1:
        sign(os.path.join(PROPS, "school_sign.png"), "NOOBVILLE HIGH SCHOOL", (1800, 200), (0, 0, 0, 0), "#FFF3D6", sys.argv[1], 124)
        sign(os.path.join(PROPS, "gate_sign.png"), "NOOBVILLE HIGH", (1600, 260), "#23486E", "#FFF3D6", sys.argv[1], 150, "#E9C46A")
