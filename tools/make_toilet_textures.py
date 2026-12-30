"""Textures of the school toilet (sets/school_toilet.py): glazed wall tiles, floor tiles, their normal maps, grime, signs, posters, the floor crack
in growing stages and soft dust. Procedural, so a rerun gives the same pictures.

Run: .venv/bin/python tools/make_toilet_textures.py      -> assets/props/toilet/*.png
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets/props/toilet"); os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(7)


def save(name, im):
    im.save(os.path.join(OUT, name), optimize=True)


def soft_noise(n, cell, seed):
    """Tileable value noise 0..1."""
    r = np.random.default_rng(seed); k = max(2, n // cell); g = r.random((k, k)); g = np.pad(g, ((2, 2), (2, 2)), mode="wrap")
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((n * (k + 4) // k,) * 2, Image.BICUBIC); o = 2 * n // k
    return np.asarray(im, np.float32)[o:o + n, o:o + n] / 255


def tiles(name, count, n, colors, grout, gw, tone, dirt, seed, bevel):
    """count x count tiles on an n px square: a colour per tile, dirt in the grout, and a normal map with bevelled edges."""
    r = np.random.default_rng(seed); s = n // count; img = np.zeros((n, n, 3), np.float32); h = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n]; dx = np.minimum(xx % s, s - 1 - xx % s); dy = np.minimum(yy % s, s - 1 - yy % s); d = np.minimum(dx, dy).astype(np.float32)
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in colors], np.float32)
    tx, ty = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for i in range(count):
        for k in range(count):
            c = cols[r.integers(len(cols))] * (1 + r.uniform(-tone, tone)); img[i * s:(i + 1) * s, k * s:(k + 1) * s] = c
            tx[i * s:(i + 1) * s, k * s:(k + 1) * s] = r.normal(0, 0.018); ty[i * s:(i + 1) * s, k * s:(k + 1) * s] = r.normal(0, 0.018)
    g = np.array([int(grout[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    m = np.clip((d - gw) / 1.6, 0, 1)[..., None]
    big, small = soft_noise(n, n // 6, seed + 1), soft_noise(n, 9, seed + 2)
    img *= (1 - dirt * np.clip(big - 0.45, 0, 1)[..., None] * 1.3) * (0.975 + 0.05 * small[..., None])
    near = np.clip(1 - (d - gw) / (s * 0.13), 0, 1)[..., None]; img *= 1 - 0.10 * near * (0.4 + big[..., None])      # dirt gathers by the grout
    img = img * m + g * (0.72 + 0.4 * small[..., None]) * (1 - m)
    save(name + ".png", Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)))
    h = np.clip((d - gw + 1) / bevel, 0, 1); h = h * h * (3 - 2 * h)
    h = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.6 + tx; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.6 + ty
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nm = np.stack([-gx * nz, -gy * nz, nz], -1)
    save(name + "_n.png", Image.fromarray(((nm * 0.5 + 0.5) * 255).astype(np.uint8)))


def rgba(a, rgb):
    a = np.clip(a, 0, 1); im = np.zeros((*a.shape, 4), np.uint8); im[..., :3] = rgb; im[..., 3] = (a * 255).astype(np.uint8); return Image.fromarray(im)


def grime():
    n = 512; yy, xx = np.mgrid[0:n, 0:n] / n
    streak = np.zeros((n, n), np.float32)
    for _ in range(26):                                          # rusty streaks running down the wall
        x, w, l, y0 = R.uniform(0.05, 0.95), R.uniform(0.004, 0.02), R.uniform(0.25, 0.9), R.uniform(0, 0.12)
        streak += np.exp(-((xx - x - 0.006 * np.sin(yy * 30 + x * 50)) / w) ** 2) * np.clip(1 - (yy - y0) / l, 0, 1) * (yy > y0) * R.uniform(0.15, 0.5)
    save("grime_streaks.png", rgba(streak * 0.5 * np.clip((0.5 - np.abs(xx - 0.5)) * 8, 0, 1), (92, 74, 48)))
    b = soft_noise(n, 40, 3) * 0.6 + soft_noise(n, 14, 4) * 0.4; r = np.hypot(xx - 0.5, yy - 0.5) * 2
    save("grime_blot.png", rgba(np.clip(1 - r, 0, 1) ** 0.8 * np.clip(b * 1.8 - 0.55, 0, 1) * 0.55, (84, 78, 58)))
    # a puddle: smooth wet blob, a lighter rim
    a = np.arctan2(yy - 0.5, xx - 0.5); edge = 0.72 + 0.10 * np.sin(3 * a + 1) + 0.07 * np.sin(5 * a + 2.2) + 0.04 * np.sin(9 * a)
    w = np.clip((edge - r) * 22, 0, 1); rim = np.exp(-((edge - r - 0.02) / 0.025) ** 2)
    im = np.zeros((n, n, 4), np.uint8); c = np.array([96, 122, 130])[None, None] * (1 - rim[..., None]) + np.array([225, 238, 240])[None, None] * rim[..., None]
    im[..., :3] = c; im[..., 3] = (np.clip(w * 0.42 + rim * 0.35, 0, 1) * 255); save("puddle.png", Image.fromarray(im))
    save("mirror_smudge.png", rgba(np.clip((soft_noise(n, 60, 8) - 0.55) * 1.2, 0, 1) * 0.35 + 0.14 * np.clip(np.sin((xx + yy) * 9 + 1) - 0.75, 0, 1) * 4 * 0.5, (240, 248, 250)))
    ys = np.exp(-(r / 0.42) ** 2) * np.clip(1.25 - r * 1.2, 0, 1) * (0.55 + 0.75 * soft_noise(n, 70, 21)); save("dust.png", rgba(ys, (226, 220, 208)))
    ring = np.exp(-((r - 0.78) / 0.09) ** 2) * (0.6 + 0.6 * soft_noise(n, 30, 22)); save("dust_ring.png", rgba(ring * 0.9, (236, 232, 224)))


def font(sz, f="Caveat-Bold.ttf"):
    return ImageFont.truetype(os.path.join(ROOT, "assets/fonts", f), sz)


def bold(sz):
    import glob
    f = glob.glob("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") or glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True)
    return ImageFont.truetype(f[0], sz)


def centre(d, xy, s, f, fill):
    d.text(xy, s, font=f, fill=fill, anchor="mm", align="center")


def drop(d, x, y, r, fill):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill); d.polygon([(x - r * 0.88, y - r * 0.45), (x + r * 0.88, y - r * 0.45), (x, y - r * 2.3)], fill=fill)


def signs():
    im = Image.new("RGBA", (600, 800), "#F6FAFA"); d = ImageDraw.Draw(im)                                     # wash your hands
    d.rectangle([0, 0, 600, 150], fill="#1F7FA8"); centre(d, (300, 78), "WASH YOUR\nHANDS", bold(54), "white")
    for i, (x, y) in enumerate(((160, 270), (440, 270), (160, 500), (440, 500))):
        d.rounded_rectangle([x - 115, y - 95, x + 115, y + 100], 22, fill="#DDF0F5"); d.ellipse([x - 108, y - 90, x - 62, y - 44], fill="#1F7FA8"); centre(d, (x - 85, y - 67), str(i + 1), bold(32), "white")
        d.rounded_rectangle([x - 52, y - 8, x + 46, y + 40], 20, fill="#F0B98F"); d.rounded_rectangle([x - 34, y + 18, x + 64, y + 64], 20, fill="#E5A677")
        if i in (0, 2):
            drop(d, x + 10, y - 38, 13, "#48A7D2"); drop(d, x + 45, y - 45, 9, "#48A7D2")
        elif i == 1:
            for bx, by, br in ((0, -30, 15), (28, -45, 11), (-24, -42, 9), (50, -22, 9)):
                d.ellipse([x + bx - br, y + by - br, x + bx + br, y + by + br], fill="white", outline="#7FC3DD", width=3)
        else:
            d.polygon([(x - 40, y - 60), (x + 60, y - 60), (x + 50, y - 15), (x - 30, y - 15)], fill="white", outline="#9BBAC4")
    d.rectangle([0, 640, 600, 800], fill="#F2C230"); centre(d, (300, 720), "20 SECONDS!", bold(58), "#22313A"); save("poster_wash.png", im)
    im = Image.new("RGBA", (600, 800), "#F4D9D2"); d = ImageDraw.Draw(im)                                      # stop bullying (the irony)
    d.rectangle([24, 24, 576, 776], outline="#C8372D", width=14); centre(d, (300, 130), "STOP", bold(120), "#C8372D"); centre(d, (300, 235), "BULLYING", bold(80), "#2B2B33")
    d.ellipse([140, 300, 460, 620], outline="#C8372D", width=30); d.rounded_rectangle([225, 420, 375, 540], 26, fill="#2B2B33")
    for k in range(4):
        d.rounded_rectangle([226 + k * 38, 392, 260 + k * 38, 470], 14, fill="#2B2B33")
    d.line([(190, 350), (410, 570)], fill="#C8372D", width=30); centre(d, (300, 700), "Tell a teacher.", bold(46), "#2B2B33"); save("poster_bully.png", im)
    im = Image.new("RGBA", (512, 512), "#1C5D86"); d = ImageDraw.Draw(im); d.rounded_rectangle([14, 14, 498, 498], 30, outline="white", width=10)     # boys
    d.ellipse([214, 60, 298, 144], fill="white"); d.rounded_rectangle([186, 156, 326, 300], 26, fill="white"); d.rectangle([206, 280, 250, 420], fill="white"); d.rectangle([262, 280, 306, 420], fill="white")
    centre(d, (256, 458), "BOYS", bold(56), "white"); save("sign_boys.png", im)
    im = Image.new("RGBA", (400, 640), "#F5C518"); d = ImageDraw.Draw(im); centre(d, (200, 90), "CAUTION", bold(66), "#1B1B1B"); d.polygon([(200, 150), (350, 410), (50, 410)], fill="#1B1B1B")
    d.polygon([(200, 185), (320, 393), (80, 393)], fill="#F5C518"); d.ellipse([196, 220, 230, 254], fill="#1B1B1B"); d.line([(210, 255), (180, 320), (230, 345), (250, 385)], fill="#1B1B1B", width=16); d.line([(195, 285), (245, 275)], fill="#1B1B1B", width=12); d.line([(180, 320), (140, 350)], fill="#1B1B1B", width=16)
    centre(d, (200, 500), "WET\nFLOOR", bold(76), "#1B1B1B"); save("sign_wet.png", im)
    im = Image.new("RGBA", (512, 380), "#FBF8EC"); d = ImageDraw.Draw(im); centre(d, (256, 130), "OUT OF", font(150, "PatrickHand.ttf"), "#B3261E"); centre(d, (256, 262), "ORDER", font(150, "PatrickHand.ttf"), "#B3261E")
    for x in (26, 440):
        d.rectangle([x, 4, x + 50, 34], fill="#D9D3A8")
    save("sign_order.png", im)
    for k, items in enumerate(((("Mr. T smells", 60, 40, 60, "#1F2E5C", 5), ("LOL", 330, 170, 100, "#8E1F2B", -12), ("GG", 80, 250, 120, "#22262B", 14), ("call 555-NOOB", 180, 420, 56, "#1F2E5C", -4)),
                               (("KAI WAS HERE", 40, 60, 78, "#22262B", -6), ("E = mc hammer", 100, 230, 60, "#1D5B3A", 6), ("skibidi", 230, 350, 84, "#6B2A7A", -10)))):
        im = Image.new("RGBA", (640, 540), (0, 0, 0, 0))
        for s, x, y, z, c, a in items:
            f = font(z); l = Image.new("RGBA", (640, 540), (0, 0, 0, 0)); ImageDraw.Draw(l).text((x, y), s, font=f, fill=c); im.alpha_composite(l.rotate(a, center=(x + 90, y + 40), resample=Image.BICUBIC))
        d = ImageDraw.Draw(im)
        if k == 0:                                               # a doodle: a noob with x_x eyes
            d.ellipse([470, 330, 590, 440], outline="#22262B", width=6)
            for ex in (500, 545):
                d.line([(ex, 365), (ex + 20, 385)], fill="#22262B", width=5); d.line([(ex + 20, 365), (ex, 385)], fill="#22262B", width=5)
            d.arc([505, 400, 555, 435], 190, 350, fill="#22262B", width=5)
        im.putalpha(im.getchannel("A").point(lambda v: int(v * 0.72))); save(f"graffiti{k}.png", im)


def crack():
    """The floor crack: radial breaks with branches and rings, a crushed middle; written as STAGES pictures that grow outward (same crack, further out)."""
    n, ss, stages = 1024, 2, 12; N = n * ss; r = np.random.default_rng(23)
    L = Image.new("L", (N, N), 0); d = ImageDraw.Draw(L); hi = Image.new("L", (N, N), 0); dh = ImageDraw.Draw(hi); C = N / 2; rad = []

    def walk(x, y, a, base, length, w, depth):
        seg, pts, k = 15 * ss, [(x, y)], 0; m = max(3, int(length / seg))
        for k in range(m):
            a = 0.72 * (a + r.normal(0, 0.42)) + 0.28 * base; q = seg * r.uniform(0.5, 1.5); x2, y2 = x + q * math.cos(a), y + q * math.sin(a); ww = max(1.2, w * (1 - k / m) ** 0.9)
            d.line([(x, y), (x2, y2)], fill=255, width=int(ww)); d.ellipse([x2 - ww / 2, y2 - ww / 2, x2 + ww / 2, y2 + ww / 2], fill=255); dh.line([(x + ww * 0.55, y + ww * 0.6), (x2 + ww * 0.55, y2 + ww * 0.6)], fill=255, width=max(2, int(ww * 0.4)))
            if depth < 2 and r.random() < 0.20:
                b = a + r.choice([-1, 1]) * r.uniform(0.45, 1.1); walk(x2, y2, b, b, length * (1 - k / m) * r.uniform(0.3, 0.6), ww * 0.6, depth + 1)
            x, y = x2, y2; pts.append((x, y))
        return pts
    for k in range(13):
        a = 2 * math.pi * k / 13 + r.uniform(-0.17, 0.17); rad.append((a, walk(C + 60 * ss * math.cos(a), C + 60 * ss * math.sin(a), a, a, r.uniform(260, 455) * ss, r.uniform(8, 14) * ss, 0)))
    for rr in (105, 170, 250):                                    # broken rings between neighbouring breaks
        for k in range(13):
            if r.random() < (0.12 if rr < 150 else 0.42):
                continue
            a0, a1 = rad[k][0], rad[(k + 1) % 13][0]; a1 += 2 * math.pi if a1 < a0 else 0; p = None; bend = r.uniform(-14, 14) * ss
            for q in np.linspace(a0, a1, 6):
                g = rr * ss * r.uniform(0.93, 1.07) + bend * math.sin((q - a0) / (a1 - a0) * math.pi); c = (C + g * math.cos(q), C + g * math.sin(q))
                if p:
                    d.line([p, c], fill=255, width=int(r.uniform(3, 6.5) * ss)); dh.line([(p[0] + 5, p[1] + 5), (c[0] + 5, c[1] + 5)], fill=255, width=3)
                p = c
    dark = np.asarray(L.resize((n, n), Image.LANCZOS), np.float32) / 255; lite = np.asarray(hi.resize((n, n), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n]; dist = np.hypot(xx - n / 2, yy - n / 2); ang = np.arctan2(yy - n / 2, xx - n / 2)
    edge = 78 + 13 * np.sin(4 * ang + 1) + 9 * np.sin(7 * ang) + 6 * np.sin(13 * ang + 2); hole = np.clip((edge - dist) / 5, 0, 1); rough = soft_noise(n, 11, 5) * 0.6 + soft_noise(n, 34, 6) * 0.4   # crushed middle, down to the screed
    chalk = np.clip(1 - dist / 330, 0, 1) ** 1.5 * np.clip(rough * 1.7 - 0.45, 0, 1) * 0.55                    # powdered glaze round it
    spray = r.random((n, n)) < 0.012 * np.clip(1 - dist / 430, 0, 1); spray = np.asarray(Image.fromarray((spray * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    for s in range(stages):
        lim = 70 + (n / 2 - 70) * ((s + 1) / stages) ** 0.8; wob = 26 * np.sin(5 * ang + 2) + 18 * np.sin(11 * ang); m = np.clip((lim + wob * (s < stages - 1) - dist) / 14, 0, 1)
        col = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32)
        for a, c in ((np.clip(chalk + spray * 0.8, 0, 1) * m, (238, 234, 224)), (np.clip(lite * 0.75, 0, 1) * m, (246, 244, 238)), (hole * min(1, 0.5 + s / 4), None), (np.clip(dark * 1.15, 0, 1) * m, (24, 21, 20))):
            c3 = np.array(c, np.float32)[None, None] if c else (np.stack([rough] * 3, -1) * 78 + np.array([62, 56, 50])) * (0.55 + 0.45 * np.clip(dist / np.maximum(edge, 1), 0, 1))[..., None]
            a = a[..., None]; o = a + al[..., None] * (1 - a); col = np.where(o > 1e-4, (c3 * a + col * al[..., None] * (1 - a)) / np.maximum(o, 1e-4), 0); al = o[..., 0]
        im = np.zeros((n, n, 4), np.uint8); im[..., :3] = np.clip(col, 0, 255); im[..., 3] = al * 255; save(f"floor_crack{s:02d}.png", Image.fromarray(im))


def smoke():
    """The dust puff, cool white and thicker (the ninja vanish)."""
    d = np.array(Image.open(os.path.join(OUT, "dust.png")).convert("RGBA")).astype(float); l = d[..., :3].mean(-1, keepdims=True); d[..., :3] = (l - l[d[..., 3] > 8].mean()) * 1.6 + np.array([210, 214, 222]); d[..., 3] *= 1.9
    Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "smoke.png"), optimize=True)


def sparks(n=512, variants=3):
    """Anime hit marks: short bright dashes shooting out from a blow, open in the middle."""
    for k in range(variants):
        r = random.Random(40 + k); L = Image.new("L", (n * 2, n * 2), 0); d = ImageDraw.Draw(L); a0 = r.uniform(0, 6.28)
        for i in range(30):
            a = a0 + 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / 30
            if math.sin(a * 2 + k) < -0.72:
                continue
            r0 = n * r.uniform(0.40, 0.52); l = n * r.choice([0.14, 0.20, 0.30, 0.42]); w = r.uniform(5, 11); c, q = math.cos(a), math.sin(a)
            d.polygon([(n + r0 * c - w * q, n + r0 * q + w * c), (n + r0 * c + w * q, n + r0 * q - w * c), (n + (r0 + l) * c, n + (r0 + l) * q)], fill=255)
        L = L.resize((n, n), Image.LANCZOS); g = np.asarray(L.filter(ImageFilter.GaussianBlur(5)), float) * 0.9; a = np.asarray(L, float); im = np.zeros((n, n, 4), np.uint8)
        im[..., :3] = np.where(a[..., None] > 90, [255, 246, 250], [255, 150, 200]); im[..., 3] = np.clip(np.maximum(a, g), 0, 255); save(f"spark{k}.png", Image.fromarray(im))


def neon(n=1024):
    """Out-of-focus neon night behind the last scene: violet and blue, pink signs at the left, a teal light, red seats."""
    yy, xx = np.mgrid[0:n, 0:n] / n; im = np.zeros((n, n, 3)); mix = lambda im, c, a: im * (1 - a[..., None]) + np.array(c) * a[..., None]
    im = mix(im, (70, 34, 150), np.ones((n, n))); im = mix(im, (26, 20, 120), np.clip((yy - 0.42 + 0.10 * xx) / 0.10, 0, 1)); im = mix(im, (10, 8, 58), np.clip((xx - 0.55) / 0.5, 0, 1) * 0.8); im = mix(im, (150, 60, 200), np.exp(-((xx - 0.30) / 0.16) ** 2 - ((yy - 0.25) / 0.30) ** 2) * 0.7)
    im = mix(im, (60, 150, 200), np.exp(-((xx - 0.50) / 0.055) ** 2) * np.clip(1 - yy / 0.62, 0, 1) ** 0.5 * 0.8)
    for x, y, w, h, c in ((0.05, 0.16, 0.10, 0.10, (255, 70, 140)), (0.17, 0.20, 0.09, 0.08, (255, 110, 170)), (0.08, 0.32, 0.08, 0.07, (255, 60, 110)), (0.21, 0.34, 0.06, 0.05, (235, 80, 190)), (0.30, 0.13, 0.05, 0.10, (90, 200, 220)), (0.00, 0.60, 0.30, 0.40, (190, 18, 48)), (0.72, 0.18, 0.05, 0.04, (150, 90, 240))):
        im = mix(im, c, ((np.abs(xx - x - w / 2) < w / 2) & (np.abs(yy - y - h / 2 + 0.25 * (xx - x)) < h / 2)) * 0.95)
    Image.fromarray(np.clip(im * 1.5 + 14, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 46)).save(os.path.join(OUT, "neon_blur.png"))


if __name__ == "__main__":
    tiles("wall_tile", 4, 1024, ["#EFF4F1", "#E9F0EC", "#F3F6F3", "#E4ECE8"], "#A9B0A8", 6, 0.025, 0.10, 1, 22)
    tiles("floor_tile", 8, 2048, ["#9FB3B5", "#94AAAD", "#A9BBBB", "#8DA2A6", "#B2C1BF"], "#5E6766", 7, 0.05, 0.22, 2, 20)
    tiles("ceiling_tile", 2, 1024, ["#E6E4DA", "#DEDCD1"], "#A8A69C", 9, 0.02, 0.16, 3, 14)
    grime(); signs(); crack(); smoke(); sparks(); neon(); print(sorted(os.listdir(OUT)))
