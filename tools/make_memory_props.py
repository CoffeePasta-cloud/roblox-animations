"""Props for "old photo / love story" shorts: python3 tools/make_memory_props.py [photo.png]
assets/props/   envelope_{white,pink,cream}.glb  love letter lying flat (1.15 x 0.05 x 0.78, flap + heart seal on +y, address on -y)
                rose.glb   a red rose, stem along +y, origin at the grip (bloom top y ~1.35, stem end y -0.55)
                heart.glb  a puffy pink heart facing +z (1 stud wide), petal.glb  a cherry-blossom petal lying flat, blossom0/1.glb  puffs of cherry blossom
                photo.glb  an old portrait in a carved wooden frame, facing +z (2.36 x 3.04), origin at its centre; only when photo.png is given
assets/accessories/bow.glb  a red hair ribbon bow facing +z, origin at the knot
Use them on a character with the socket form of an accessory: {"file", "joint", "at": [x, y, z], "q": [x, y, z, w]} (see tools/grip.py)."""
import io
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_slipper import Part, write_glb  # noqa: E402

ROOT = os.path.join(HERE, "..")
PROPS, ACC = os.path.join(ROOT, "assets", "props"), os.path.join(ROOT, "assets", "accessories")


def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()


def flat(c):
    return png(Image.new("RGB", (8, 8), c))


def grad(top, bot, h=64):
    a, b = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in (top, bot)]
    g = np.linspace(0, 1, h)[:, None, None]
    return png(Image.fromarray(np.repeat((a + (b - a) * g), 8, axis=1).round().astype(np.uint8)))


def face4(p, pts, uvs=((0, 1), (1, 1), (1, 0), (0, 0)), both=False):
    """A flat quad, points counter-clockwise seen from outside."""
    v = [p.add(list(map(float, q)), uv) for q, uv in zip(pts, uvs)]
    p.quad(v[0], v[3], v[2], v[1])
    if both:
        v = [p.add(list(map(float, q)), uv) for q, uv in zip(pts, uvs)]
        p.quad(v[0], v[1], v[2], v[3])


def grid(p, fn, nu, nv, both=True):
    """A smooth surface fn(u, v) -> point, u, v in 0..1 (outside = the side where u goes right and v goes up)."""
    for flip in ((False, True) if both else (False,)):
        ids = [[p.add(list(map(float, fn(i / nu, j / nv))), (i / nu, 1 - j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                q = (ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])
                p.quad(*(q if flip else (q[0], q[3], q[2], q[1])))


def finish(path, parts):
    write_glb(path, [(p, t, p.P, p.normals()) for p, t in parts])


# ------------------------------------------------------------------ love letters
def heart_xy(n, w):
    """Heart outline, w wide, centred, counter-clockwise (y up)."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(a) ** 3; y = 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)
    x, y = x / 32 * w, (y + 2.5) / 32 * w
    return list(zip(x[::-1], y[::-1]))


def envelope(name, paper, shade, seal):
    W, H, D = 1.15, 0.78, 0.05
    k = 480; w, h = int(W * k), int(H * k)
    back = Image.new("RGB", (w, h), paper); d = ImageDraw.Draw(back)
    d.polygon([(0, h), (w, h), (w // 2, int(h * 0.42))], fill=paper, outline=shade)
    d.line([(0, 0), (int(w * 0.42), int(h * 0.52))], fill=shade, width=5); d.line([(w, 0), (int(w * 0.58), int(h * 0.52))], fill=shade, width=5)
    fl = Image.new("L", (w, h), 0); ImageDraw.Draw(fl).polygon([(0, 0), (w, 0), (w // 2, int(h * 0.62))], fill=255)
    sh = fl.filter(ImageFilter.GaussianBlur(9)); back.paste(Image.new("RGB", (w, h), shade), (0, 8), sh.point(lambda v: v * 0.8))
    back.paste(Image.new("RGB", (w, h), paper), (0, 0), fl)
    d = ImageDraw.Draw(back); d.line([(0, 0), (w // 2, int(h * 0.62)), (w, 0)], fill=shade, width=5, joint="curve")
    d.rectangle([0, 0, w - 1, h - 1], outline=shade, width=6)
    cx, cy, hw = w / 2, h * 0.56, w * 0.27
    d.polygon([(cx + x + 4, cy - y + 6) for x, y in heart_xy(80, hw)], fill=shade)
    d.polygon([(cx + x, cy - y) for x, y in heart_xy(80, hw)], fill=seal)
    d.ellipse([cx - hw * 0.3, cy - hw * 0.32, cx - hw * 0.12, cy - hw * 0.16], fill="#FFD6DE")
    front = Image.new("RGB", (w, h), paper); d = ImageDraw.Draw(front)
    d.rectangle([0, 0, w - 1, h - 1], outline=shade, width=6)
    d.rectangle([w - 120, 30, w - 36, 130], fill=seal); d.polygon([(w - 78 + x, 82 - y) for x, y in heart_xy(40, 46)], fill="#FFFFFF")
    for i, l in enumerate((0.42, 0.5, 0.34)):
        d.line([(w * 0.24, h * (0.5 + 0.13 * i)), (w * (0.24 + l), h * (0.5 + 0.13 * i))], fill="#7C6F78", width=8)
    x, y, z = W / 2, D / 2, H / 2
    atlas = Image.new("RGB", (w, 2 * h + 16), shade); atlas.paste(back, (0, 0)); atlas.paste(front, (0, h)); T = 2 * h + 16   # one texture, one draw call: hundreds of them stay cheap
    uv = lambda v0, v1: ((0, v1), (1, v1), (1, v0), (0, v0))
    a = Part(); hb, hf, he = uv(0.5 / T, (h - 1) / T), uv((h + 1) / T, (2 * h - 1) / T), uv((2 * h + 6) / T, (2 * h + 10) / T)
    face4(a, [(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)], hb)
    face4(a, [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)], hf)
    for q in ([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(x, -y, -z), (-x, -y, -z), (-x, y, -z), (x, y, -z)],
              [(x, -y, z), (x, -y, -z), (x, y, -z), (x, y, z)], [(-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)]):
        face4(a, q, he)
    finish(os.path.join(PROPS, name + ".glb"), [(a, png(atlas.resize((w // 2, T // 2), Image.LANCZOS)))])


# ------------------------------------------------------------------ rose
def rose():
    petals, stem, leaf, sepal = Part(), Part(), Part(), Part()
    Y0 = 0.72                                                  # base of the bloom
    rings = [(3, 0.05, 0.10, 0.46, 0.02, 1.25), (4, 0.08, 0.19, 0.47, 0.03, 1.0), (5, 0.10, 0.29, 0.43, 0.08, 0.85), (6, 0.11, 0.40, 0.33, 0.14, 0.75)]
    for k, (n, r0, r1, ht, curl, wide) in enumerate(rings):    # count, base/top radius, height, outward curl of the lip, angular width
        for i in range(n):
            a0 = 2 * math.pi * i / n + k * 0.55

            def f(u, v, a0=a0, n=n):
                s = 2 * u - 1
                a = a0 + s * wide * math.pi / n * (0.55 + 0.45 * math.sin(math.pi * min(1, v * 0.75 + 0.25)))
                r = r0 + (r1 - r0) * math.sin(v * math.pi / 2) + curl * max(0, v - 0.7) / 0.3 + 0.02 * s
                y = ht * v * (1 - 0.18 * s * s * v) - curl * 0.5 * max(0, v - 0.75) / 0.25
                return (r * math.sin(a), Y0 + 0.02 * k + y, r * math.cos(a))
            grid(petals, f, 8, 7)
    core = lambda u, v: (0.07 * math.sin(u * 2 * math.pi) * (1 - v * v * 0.8), Y0 + 0.44 * v, 0.07 * math.cos(u * 2 * math.pi) * (1 - v * v * 0.8))
    grid(petals, core, 10, 4)
    for i in range(5):                                          # green sepals under the bloom
        a = 2 * math.pi * i / 5
        grid(sepal, lambda u, v, a=a: ((0.05 + 0.24 * v) * math.sin(a + (2 * u - 1) * 0.4 * (1 - v)), Y0 + 0.03 - 0.10 * v * v + 0.03 * v, (0.05 + 0.24 * v) * math.cos(a + (2 * u - 1) * 0.4 * (1 - v))), 3, 4)
    y0, y1, r = -0.55, Y0 + 0.05, 0.038
    grid(stem, lambda u, v: (r * math.sin(2 * math.pi * u), y0 + (y1 - y0) * v, r * math.cos(2 * math.pi * u)), 10, 1, both=True)
    for sgn, y in ((1, 0.32), (-1, 0.12)):                      # two leaves
        grid(leaf, lambda u, v, s=sgn, y=y: (s * (0.03 + 0.42 * v), y + 0.2 * v - 0.16 * v * v + 0.03 * abs(2 * u - 1), (2 * u - 1) * 0.14 * math.sin(math.pi * min(1, v * 0.92 + 0.06))), 4, 8)
    finish(os.path.join(PROPS, "rose.glb"), [(petals, grad("#F0263C", "#8E0A1C")), (stem, flat("#2F7A34")), (leaf, grad("#4FA54A", "#2F7A34")), (sepal, flat("#3C8A3C"))])


# ------------------------------------------------------------------ heart, petal, bow
def heart():
    p = Part(); n = 48; H = heart_xy(n, 1.0)
    for sgn in (1, -1):                                         # two puffed halves from the outline to the middle
        rings = [(1.0, 0.0), (0.93, 0.09), (0.78, 0.15), (0.5, 0.19), (0.0, 0.205)]
        ids = [[p.add([x * s, y * s, sgn * z], (0.5 + x * s, 0.5 - y * s)) for x, y in H] for s, z in rings]
        for a, b in zip(ids, ids[1:]):
            for i in range(n):
                j = (i + 1) % n; q = (a[i], a[j], b[j], b[i])
                p.quad(*((q[0], q[3], q[2], q[1]) if sgn > 0 else q))
    finish(os.path.join(PROPS, "heart.glb"), [(p, grad("#FF7FA6", "#F0386E"))])


def petal():
    p = Part()
    def f(u, v):
        s = 2 * u - 1; w = 0.13 * math.sin(math.pi * min(1, 0.08 + 0.86 * v)) ** 0.7
        return (s * w, 0.035 * (s * s + (v - 0.5) ** 2 * 1.5), 0.17 - 0.34 * v - (0.05 * (1 - abs(s)) if v > 0.97 else 0) * -1)
    grid(p, f, 4, 6)
    finish(os.path.join(PROPS, "petal.glb"), [(p, grad("#F7A9C4", "#FFE3EC"))])


def bow():
    cloth, knot = Part(), Part()
    for s in (1, -1):                                           # loops: a flat ribbon folded back on itself, pinched at the knot
        for lay, (ln, ht) in enumerate(((0.46, 0.19), (0.34, 0.13))):
            def loop(u, v, s=s, ln=ln, ht=ht, lay=lay):          # u: across the ribbon, v: out along the front, round the end and back
                w = 2 * v if v < 0.5 else 2 - 2 * v; w = math.sin(w * math.pi / 2); side = 1 if v < 0.5 else -1
                h = 0.045 + ht * w ** 0.8; q = 2 * u - 1
                return (s * (0.04 + ln * w), q * h * (1 + 0.10 * w) + 0.07 * w, side * 0.075 * math.sin(math.pi * min(1, w * 1.0)) + 0.045 * lay + 0.018 * math.cos(q * 7) * (1 - w) + 0.02)
            grid(cloth, loop, 8, 18)
        def tail(u, v, s=s):
            w = 0.045 + 0.055 * v
            return (s * (0.03 + 0.15 * v) + (2 * u - 1) * w, -0.03 - 0.34 * v - (0.05 * abs(2 * u - 1) if v > 0.99 else 0), 0.015 + 0.02 * math.sin(v * 5))
        grid(cloth, tail, 4, 8)
    grid(knot, lambda u, v: (0.07 * math.cos(math.pi * (v - 0.5)) * math.sin(2 * math.pi * u), 0.085 * math.sin(math.pi * (v - 0.5)), 0.05 + 0.085 * math.cos(math.pi * (v - 0.5)) * math.cos(2 * math.pi * u)), 12, 8)
    for p in (cloth, knot):                                     # bent backwards round the head, so the loops and tails lie on the hair instead of sticking out
        p.P = [[x, y, z - 0.50 * (x * x + y * y)] for x, y, z in p.P]
    finish(os.path.join(ACC, "bow.glb"), [(cloth, grad("#E3233A", "#B3122A")), (knot, flat("#9E0F24"))])


def blossom():
    """Two puffs of cherry blossom, about 1 stud across: hundreds of small bent petals over a lumpy core."""
    for n_, seed in enumerate((3, 8)):
        rng = np.random.default_rng(seed); core = Part(); P_ = [Part() for _ in range(3)]
        lumps = [(np.array([0.0, 0.0, 0.0]), 0.36)] + [(rng.normal(0, 1, 3) * np.array([0.22, 0.13, 0.22]), rng.uniform(0.17, 0.26)) for _ in range(7)]
        for c, r in lumps:
            grid(core, lambda u, v, c=c, r=r: tuple(c + r * 0.93 * np.array([math.cos(math.pi * (v - 0.5)) * math.sin(2 * math.pi * u), 0.85 * math.sin(math.pi * (v - 0.5)), math.cos(math.pi * (v - 0.5)) * math.cos(2 * math.pi * u)])), 9, 6, both=False)
            for k in range(int(620 * r * r / 0.13)):
                d = rng.normal(0, 1, 3); d /= np.linalg.norm(d); o = c + r * d * np.array([1, 0.85, 1]) * rng.uniform(0.92, 1.10)
                t = np.cross(d, rng.normal(0, 1, 3)); t /= np.linalg.norm(t); b_ = np.cross(d, t); d2 = d + 0.55 * rng.normal(0, 0.5, 3); s_ = rng.uniform(0.034, 0.058)
                pts = [o - t * s_, o - b_ * s_ * 0.8 + d2 * s_ * 0.5, o + t * s_ + d2 * s_ * 0.9, o + b_ * s_ * 0.8 + d2 * s_ * 0.5]
                face4(P_[int(rng.choice(3, p=[0.5, 0.32, 0.18]))], pts, both=False)
        finish(os.path.join(PROPS, f"blossom{n_}.glb"), [(core, flat("#F7B4CB"))] + [(p, flat(c)) for p, c in zip(P_, ("#FFC6D9", "#FFE6EE", "#F7A3C0"))])


# ------------------------------------------------------------------ the old photo
def age(img, seed=4):
    """A colour render -> a 1960s print: sepia, faded blacks, soft vignette, dust, scratches, a creased corner."""
    rng = np.random.default_rng(seed); im = img.convert("RGB").filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(im).astype(float) / 255; g = a @ np.array([0.30, 0.59, 0.11]); g = np.clip((g - g.min()) / (np.percentile(g, 99.5) - g.min()), 0, 1) ** 0.92
    g = 0.10 + 0.86 * g
    dark, light = np.array([64, 40, 24]) / 255, np.array([250, 232, 198]) / 255
    s = dark + (light - dark) * g[..., None]; s = 0.86 * s + 0.14 * a          # keep a breath of the colours (hand-tinted print)
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx / w - 0.5) * 1.25, (yy / h - 0.5) * 1.1)
    s *= (1 - 0.45 * np.clip(r - 0.42, 0, 1) ** 1.2 * 2)[..., None]
    s += rng.normal(0, 0.018, (h, w, 1))
    o = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(o, "RGBA")
    for _ in range(26):
        x, y, q = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(1, 3); d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 245, 220, 130))
    for _ in range(6):
        x, y, L = rng.uniform(0, w), rng.uniform(0, h * 0.8), rng.uniform(60, 220); d.line([(x, y), (x + rng.uniform(-9, 9), y + L)], fill=(255, 245, 220, 70), width=2)
    return o


def photo(src):
    """The aged portrait behind glass, in a cream mat and a walnut frame with a gilt inner lip."""
    W, H, B_ = 2.36, 3.04, 0.24; k = 360; w, h = int((W - 2 * B_) * k), int((H - 2 * B_) * k); m, mb = int(0.10 * k), int(0.30 * k)
    im = Image.open(src).convert("RGB"); iw, ih = w - 2 * m, h - m - mb; s = max(iw / im.width, ih / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x0, y0 = (im.width - iw) // 2, (im.height - ih) // 2
    im = age(im.crop((x0, y0, x0 + iw, y0 + ih)))
    card = Image.new("RGB", (w, h), "#EFE3C8"); n = np.random.default_rng(1).normal(0, 3, (h, w, 1)); card = Image.fromarray(np.clip(np.asarray(card) + n, 0, 255).astype(np.uint8))
    card.paste(im, (m, m)); d = ImageDraw.Draw(card, "RGBA"); d.rectangle([m - 3, m - 3, m + iw + 2, m + ih + 2], outline=(150, 118, 76, 255), width=4)
    d.text((w / 2, h - mb / 2), "1965", font=ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "PatrickHand.ttf"), 84), fill=(96, 66, 44, 235), anchor="mm")
    for q in range(22):                                                             # the frame's shadow on the mat
        d.rectangle([q, q, w - 1 - q, h - 1 - q], outline=(70, 44, 24, int(110 * (1 - q / 22) ** 2)))
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(sheen)     # two streaks of light on the glass
    g.polygon([(w * 0.70, 0), (w * 0.86, 0), (w * 0.44, h), (w * 0.28, h)], fill=(255, 255, 255, 26)); g.polygon([(w * 0.90, 0), (w * 0.94, 0), (w * 0.52, h), (w * 0.48, h)], fill=(255, 255, 255, 26))
    card = Image.alpha_composite(card.convert("RGBA"), sheen.filter(ImageFilter.GaussianBlur(5))).convert("RGB")
    wood, dark, gilt, pic, back = Part(), Part(), Part(), Part(), Part(); z0 = -0.09
    prof = [(0.0, z0, wood), (0.0, 0.05, wood), (0.035, 0.095, dark), (0.055, 0.080, wood), (0.12, 0.115, wood), (0.175, 0.075, gilt), (0.200, 0.090, gilt), (0.215, 0.060, gilt), (B_, 0.012, None)]   # (in from the outer edge, z, what the strip after it is made of)
    ring = lambda i, z: [(-W / 2 + i, -H / 2 + i, z), (W / 2 - i, -H / 2 + i, z), (W / 2 - i, H / 2 - i, z), (-W / 2 + i, H / 2 - i, z)]
    for (i0, a0, mt), (i1, a1, _) in zip(prof, prof[1:]):
        A_, C_ = ring(i0, a0), ring(i1, a1)
        for q in range(4):
            r = (q + 1) % 4; L = (W if q % 2 == 0 else H) / 0.9; face4(mt, [A_[q], A_[r], C_[r], C_[q]], ((0, 0.05), (L, 0.05), (L, 0.95), (0, 0.95)))
    q = ring(B_, 0.012); face4(pic, q); q = ring(0, z0); face4(back, [q[1], q[0], q[3], q[2]])
    rng = np.random.default_rng(6); g = np.array(Image.new("RGB", (512, 64), "#7A4B2C")).astype(float)     # wood grain along the strips
    g *= (1 + 0.10 * np.sin(np.linspace(0, 40, 64) + rng.normal(0, 0.5, 64)) + rng.normal(0, 0.05, 64))[:, None, None] * (1 + 0.05 * np.sin(np.linspace(0, 4 * math.pi, 512)))[None, :, None]
    finish(os.path.join(PROPS, "photo.glb"), [(pic, png(card)), (wood, png(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)))), (dark, flat("#4A2A17")), (gilt, grad("#E9C46E", "#B98A35")), (back, flat("#8E6B46"))])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        photo(sys.argv[1])
    else:
        envelope("envelope_white", "#FFFDF8", "#D9CFC4", "#E8304F"); envelope("envelope_pink", "#FFC9D8", "#E08FAA", "#E8304F"); envelope("envelope_cream", "#F6E3BE", "#CDAF7C", "#D42A48")
        rose(); heart(); petal(); bow(); blossom()
