"""The waiter and his cheese tools: python3 tools/make_waiter.py   (needs numpy + Pillow)
  assets/clothing/waiter.png                     outfit atlas (white shirt, black waistcoat, bow tie, black trousers and shoes), skin left transparent
  assets/faces/waiter*.png                       the plain faces with a curled moustache (shut, talking, eyes closed)
  assets/props/cheese_grater.glb                 flat hand grater, the fist at the origin, blade along +z
  assets/props/cheese_wedge.glb                  a long wedge of holey cheese, the fist at the origin, cheese along +z
  assets/props/cheese_pipe.glb                   big metal nozzle (mouth at the origin, facing -x) with a ribbed hose curving down behind it
  assets/accessories/party_hat.glb               striped party cone with a pompom"""
import io
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_slipper import Part, write_glb  # noqa: E402
from make_phone import box, flat, png  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


# ------------------------------------------------------------------ outfit atlas: rows torso, larm, rarm, lleg, rleg; slots -x +x -y +y -z +z
def outfit():
    S = 4                                   # supersampling
    im = Image.new("RGBA", (864 * S, 720 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    WHITE, SHADE, VEST, EDGE, TROUSER, SHOE = "#F4F3EF", "#D9D8D3", "#1E1E24", "#34343D", "#17171C", "#0A0A0C"
    # width x height (px) of each face: torso 2x2x1 studs, limbs 1x2x1
    dims = lambda row: [(64, 128), (64, 128), (128, 64), (128, 64), (128, 128), (128, 128)] if row == 0 else [(64, 128), (64, 128), (64, 64), (64, 64), (64, 128), (64, 128)]
    # AX in the engine: slots 0/1 (u = y, v = z), 2/3 (u = z, v = x), 4/5 (u = x, v = y)
    axes = [(1, 2), (1, 2), (2, 0), (2, 0), (0, 1), (0, 1)]

    def face(row, slot, fn):
        """fn(draw, w, h) paints an upright picture of the face (h down from the top); it is turned into the atlas' u, v here."""
        sx, sy, sz = (2, 2, 1) if row == 0 else (1, 2, 1)
        sz3 = (sx, sy, sz); u, v = axes[slot]; wu, hv = int(sz3[u] * 64 * S), int(sz3[v] * 64 * S)
        if slot in (0, 1):                  # upright: horizontal z, vertical y
            pic = Image.new("RGBA", (hv, wu), (0, 0, 0, 0)); fn(ImageDraw.Draw(pic), hv, wu)
            a = np.array(pic)[::-1].transpose(1, 0, 2)                 # row = z, column = y (up)
        elif slot in (4, 5):
            pic = Image.new("RGBA", (wu, hv), (0, 0, 0, 0)); fn(ImageDraw.Draw(pic), wu, hv)
            a = np.array(pic)[::-1]                                     # row = y (up)
        else:
            pic = Image.new("RGBA", (wu, hv), (0, 0, 0, 0)); fn(ImageDraw.Draw(pic), wu, hv); a = np.array(pic)
        g = 8 * S
        a = np.pad(a, ((g, g), (g, g), (0, 0)), mode="edge")            # gutter: edges repeated
        a = a[:144 * S, :144 * S]
        im.paste(Image.fromarray(a), (slot * 144 * S, row * 144 * S))

    fill = lambda c: (lambda q, w, h: q.rectangle([0, 0, w, h], fill=c))

    def front(q, w, h):
        q.rectangle([0, 0, w, h], fill=VEST)
        q.polygon([(w * .27, 0), (w * .73, 0), (w * .5, h * .56)], fill=WHITE)            # shirt V
        q.line([(w * .27, 0), (w * .5, h * .56), (w * .73, 0)], fill=EDGE, width=int(w * .022))
        for y in (.28, .4):
            q.ellipse([w * .488, h * y, w * .512, h * (y + .024)], fill=SHADE)
        q.line([(w * .5, h * .56), (w * .5, h * .97)], fill=EDGE, width=int(w * .012))
        for y in (.62, .73, .84):                                                        # brass buttons
            q.ellipse([w * .535, h * y, w * .57, h * (y + .035)], fill="#D8B04A")
        q.polygon([(w * .5, h * .085), (w * .36, h * .02), (w * .36, h * .16)], fill="#A3172A")   # bow tie
        q.polygon([(w * .5, h * .085), (w * .64, h * .02), (w * .64, h * .16)], fill="#A3172A")
        q.rectangle([w * .47, h * .05, w * .53, h * .125], fill="#7C0F1E")
        q.line([(w * .16, h * .55), (w * .32, h * .55)], fill=EDGE, width=int(h * .018))   # pocket
        q.polygon([(w * .18, h * .55), (w * .24, h * .47), (w * .3, h * .55)], fill=WHITE)  # pocket square

    def back(q, w, h):
        q.rectangle([0, 0, w, h], fill=VEST)
        q.rectangle([w * .3, 0, w * .7, h * .05], fill=WHITE)
        q.rectangle([w * .25, h * .66, w * .75, h * .71], fill=EDGE)

    for s in range(6):
        face(0, s, front if s == 5 else back if s == 4 else fill(VEST))

    def sleeve(q, w, h):                    # shirt sleeve, cuff, bare hand
        q.rectangle([0, 0, w, h * .76], fill=WHITE)
        q.rectangle([0, h * .69, w, h * .7], fill=SHADE); q.rectangle([0, h * .755, w, h * .775], fill=SHADE)

    def leg(q, w, h):
        q.rectangle([0, 0, w, h * .84], fill=TROUSER); q.rectangle([0, h * .84, w, h], fill=SHOE)
        q.rectangle([0, h * .95, w, h], fill="#2A2320")

    for row in (1, 2):
        for s in (0, 1, 4, 5):
            face(row, s, sleeve)
        face(row, 3, fill(WHITE)); face(row, 2, lambda q, w, h: None)
    for row in (3, 4):
        for s in (0, 1, 4, 5):
            face(row, s, leg)
        face(row, 3, fill(TROUSER)); face(row, 2, fill(SHOE))
    im.resize((864, 720), Image.LANCZOS).save(os.path.join(ROOT, "clothing", "waiter.png"))


# ------------------------------------------------------------------ faces: a curled moustache over the plain faces
def faces():
    for src, out in (("neutral", "waiter"), ("talk", "waiter_talk"), ("flat", "waiter_flat")):
        im = Image.open(os.path.join(ROOT, "faces", src + ".png")).convert("RGBA"); K = 4
        ov = Image.new("RGBA", (im.width * K, im.height * K), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        s = im.width * K; cx, cy = .5, .575
        for sg in (-1, 1):                  # each half: a fat drop by the nose thinning into an upward curl
            n = 60
            for i in range(n + 1):
                u = i / n; x = cx + sg * (.012 + .2 * u); y = cy + .03 * math.sin(u * math.pi * 1.15) - .055 * max(0, u - .55) ** 1.4 * 3
                r = .03 * (1 - u) ** .7 + .006
                d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(0, 0, 0, 255))
        im.alpha_composite(ov.resize(im.size, Image.LANCZOS)); im.save(os.path.join(ROOT, "faces", out + ".png"))


# ------------------------------------------------------------------ GLB helpers
def tube(part, pts, rads, n=24, caps=(True, True)):
    """A tube of circular rings through pts (with radii), wound outward."""
    pts = [np.array(p, float) for p in pts]; rings = []
    up = np.array([0, 0, 1.0])
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t)
        a = np.cross(up, t); a /= np.linalg.norm(a); b = np.cross(t, a)
        rings.append([p + rads[i] * (math.cos(k * 2 * math.pi / n) * a + math.sin(k * 2 * math.pi / n) * b) for k in range(n)])
    idx = [[part.add(list(v), (k / n, i / max(1, len(rings) - 1))) for k, v in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(len(rings) - 1):
        for k in range(n):
            q = (k + 1) % n; part.quad(idx[i][k], idx[i + 1][k], idx[i + 1][q], idx[i][q])
    for end, on in ((0, caps[0]), (-1, caps[1])):
        if not on:
            continue
        c = part.add(list(pts[end]), (.5, .5)); r = [part.add(list(v), (.5, .5)) for v in rings[end]]
        for k in range(n):
            q = (k + 1) % n; part.I += [c, r[q], r[k]] if end == 0 else [c, r[k], r[q]]


def save(name, parts, sub="props"):
    write_glb(os.path.join(ROOT, sub, name + ".glb"), [(p, t, p.P, p.normals()) for p, t in parts])


def grater():
    tex = Image.new("RGB", (240, 560), "#C9CDD3"); d = ImageDraw.Draw(tex)
    for r in range(17):
        for c in range(7):
            x, y = 24 + c * 32 + (16 if r % 2 else 0), 22 + r * 32
            if x < 226:
                d.ellipse([x - 9, y - 7, x + 9, y + 9], fill="#4A4E55"); d.arc([x - 10, y - 10, x + 10, y + 8], 180, 360, fill="#FFFFFF", width=4)
    handle, blade, rim = Part(), Part(), Part()
    box(handle, -.11, .11, -.1, .1, -.35, .42)
    box(blade, -.3, .3, -.02, .02, .4, 1.75)
    for x in (-.32, .27):
        box(rim, x, x + .05, -.05, .05, .38, 1.8)
    box(rim, -.32, .32, -.05, .05, 1.75, 1.82); box(rim, -.32, .32, -.05, .05, .36, .42)
    save("cheese_grater", [(handle, flat("#1D1D20")), (blade, png(tex)), (rim, flat("#8F949C"))])


def cheese_tex(seed=3, base="#FFC93A", hole="#E09A18"):
    R = random.Random(seed); im = Image.new("RGB", (256, 256), base); d = ImageDraw.Draw(im)
    for _ in range(13):
        x, y, r = R.uniform(0, 256), R.uniform(0, 256), R.uniform(8, 26)
        d.ellipse([x - r, y - r, x + r, y + r], fill=hole); d.ellipse([x - r * .8, y - r * .62, x + r * .92, y + r], fill="#EFAC26")
    return png(im)


def wedge():
    body, rind = Part(), Part()
    w0, w1, h, z0, z1 = .16, .36, .42, -.2, 1.35      # thin at the top, thicker at the grating end
    P = lambda x, y, z: [x, y, z]
    v = {(sx, sy, sz): P(sx * (w0 if sz < 0 else w1), -h if sy < 0 else .24, z0 if sz < 0 else z1) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)}
    fs = [((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)),
          ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1))]
    for i, f in enumerate(fs):
        p = rind if i == 0 else body
        q = [p.add(v[k], uv) for k, uv in zip(f, ((0, 1), (1, 1), (1, 0), (0, 0)))]
        p.quad(q[0], q[3], q[2], q[1])
    save("cheese_wedge", [(body, cheese_tex()), (rind, flat("#D9531E"))])


def pipe():
    metal, dark, hose, cheese = Part(), Part(), Part(), Part()
    tube(metal, [(0, 0, 0), (.12, 0, 0), (.5, 0, 0), (2.0, 0, 0)], [.62, .62, .46, .46], caps=(False, True))   # flared nozzle, mouth at x 0
    tube(metal, [(.05, 0, 0), (.0, 0, 0)], [.54, .62], caps=(False, False))
    tube(dark, [(1.95, 0, 0), (2.25, 0, 0)], [.54, .54])
    tube(dark, [(.95, 0, 0), (1.1, 0, 0)], [.51, .51])
    tube(cheese, [(.06, 0, 0), (.3, 0, 0)], [.54, .5])
    pts, rads = [], []
    for i in range(121):                    # ribbed hose: back, then a bend down to the floor
        u = i / 120; a = min(1, u * 1.6) * math.pi / 2
        x = 2.2 + 1.9 * math.sin(a); y = -1.9 * (1 - math.cos(a)) - max(0, u - .625) * 6.4
        pts.append((x, y, .0)); rads.append(.4 + (.05 if (i // 2) % 2 else 0))
    tube(hose, pts, rads)
    save("cheese_pipe", [(metal, flat("#B9BEC6")), (dark, flat("#C23B2E")), (hose, flat("#4B4F57")), (cheese, flat("#FFC22E"))])


def hat():
    im = Image.new("RGB", (512, 256), "#E8364F"); d = ImageDraw.Draw(im)
    for k in range(-6, 14):                 # slanted stripes
        d.polygon([(k * 64, 0), (k * 64 + 32, 0), (k * 64 + 160, 256), (k * 64 + 128, 256)], fill="#FFFFFF" if k % 2 else "#35A7E8")
    cone, pom = Part(), Part()
    tube(cone, [(0, i * .15, 0) for i in range(10)], [.62 * (1 - i / 9.3) for i in range(10)], n=32)
    tube(pom, [(0, 1.32 + .2 * (1 - math.cos(i * math.pi / 8)), 0) for i in range(9)], [max(.004, .2 * math.sin(i * math.pi / 8)) for i in range(9)])
    save("party_hat", [(cone, png(im)), (pom, flat("#FFD93B"))], "accessories")


if __name__ == "__main__":
    outfit(); faces(); grater(); wedge(); pipe(); hat()
