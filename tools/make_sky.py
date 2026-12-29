"""Painted 2D anime-style sky panoramas (flat tones, crisp puffy clouds), for the engine's "skyImage" (script "environment" or a shot's "light").

python3 tools/make_sky.py            -> assets/backgrounds/sky_day.jpg, assets/backgrounds/sky_gold.jpg

8192 x 2048: u = once round (left to right as seen from inside; looking at -z is the middle), v = elevation 80 deg (top) to -10 deg (bottom).
Every cloud is a heap of round puffs with a crisp outline; the light on the heap's surface is cut into four flat tones, like cel paint."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

W, H = 8192, 2048
TOP, BOT = 80.0, -10.0
PX = W / 360.0                                                    # pixels per degree (the same both ways: 2048 / 90)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "backgrounds")
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
row = lambda el: (TOP - el) * PX
LOOKS = {
    "day": dict(stops=[(-10, "#D6EFFB"), (0, "#CBEAFB"), (8, "#A6DAF8"), (22, "#63B4F0"), (45, "#2F8AE0"), (80, "#1C66C4")], light=(0.35, 0.80, 0.50), tones=("#86B4E8", "#B5D6F6", "#E2F1FE", "#FFFFFF"), sun=None, far="#E6F4FC", seed=5),
    "gold": dict(stops=[(-10, "#FFD79A"), (0, "#FFCF8C"), (7, "#FFB56B"), (17, "#FF9560"), (32, "#E77474"), (52, "#A8629A"), (80, "#5C4C98")], light=None, tones=("#B66C9E", "#EE8E86", "#FFBE92", "#FFF0C2"), sun=(7.0, 14.5), far="#FFD9A4", seed=11),
}


def fbm(shape, base, rng, octaves=5):
    """Smooth fractal noise, about -1..1; base = size of the largest blobs in pixels."""
    out, amp = np.zeros(shape, np.float32), 1.0
    for o in range(octaves):
        s = max(2.0, base / 2 ** o); g = rng.standard_normal((int(shape[0] / s) + 4, int(shape[1] / s) + 4)).astype(np.float32)
        out += amp * zoom(g, (shape[0] / (g.shape[0] - 3), shape[1] / (g.shape[1] - 3)), order=3)[:shape[0], :shape[1]]; amp *= 0.52
    return out / 1.6


def cloud(args):
    """One cumulus, w x h px: rgba, its light from `L` (x right, y up, z to the viewer)."""
    w, h, seed, L, tones, rim = args
    rng = np.random.default_rng(seed); m = int(0.16 * w); SH = (h + 2 * m, w + 2 * m); Y, X = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32)
    n1, n2 = fbm(SH, w * 0.13, rng), fbm(SH, w * 0.13, rng); X += n1 * w * 0.006; Y += n2 * w * 0.006
    base = m + h * 0.90; Z = np.full(SH, -1.0, np.float32)
    towers = [(rng.uniform(0.2, 0.8), rng.uniform(0.6, 1.0)) for _ in range(3)] + [(0.5 + rng.uniform(-.12, .12), 1.0)]
    for i in range(190):
        u = rng.uniform(0.03, 0.97); top = max(t * np.exp(-((u - c) / 0.17) ** 2) for c, t in towers); top = max(top, 0.30 * np.sin(np.pi * u) ** 0.6)
        v = rng.uniform(0, 1) ** 0.8 * top; r = h * (0.22 - 0.10 * v) * rng.uniform(0.65, 1.2) * (0.5 + 0.5 * np.sin(np.pi * u) ** 0.5)
        cx, cy = m + u * w, base - r * 0.55 - v * (h * 0.90 - r); cz = rng.uniform(-0.5, 0.6) * h * 0.25
        a, b, c, d = int(max(0, cy - 1.4 * r)), int(cy + 1.4 * r), int(max(0, cx - 1.4 * r)), int(cx + 1.4 * r)
        dd = r * r - (X[a:b, c:d] - cx) ** 2 - (1.1 * (Y[a:b, c:d] - cy)) ** 2
        z = np.where(dd > 0, np.sqrt(np.maximum(dd, 0)) + cz + h, -1.0); Z[a:b, c:d] = np.maximum(Z[a:b, c:d], z)
    inside = Z > 0; al = gaussian_filter(inside.astype(np.float32), 1.3)
    low = 1 - np.clip((Y - (base - h * 0.10)) / (h * 0.13), 0, 1); al *= np.clip(low * 3, 0, 1)                           # a flat underside
    zf = np.where(inside, Z, h * 0.75); zs = 0.45 * gaussian_filter(zf, w * (0.013 if rim else 0.009)) + 0.55 * gaussian_filter(zf, w * (0.034 if rim else 0.024))
    gy, gx = np.gradient(zs); nl = np.sqrt(gx * gx + gy * gy + 0.55); d = (-gx * L[0] + gy * L[1] + 0.74 * L[2]) / nl
    height = np.clip((base - Y) / (h * 0.9), 0, 1); s = gaussian_filter(0.32 + 0.50 * d + 0.42 * (height - 0.32), w * 0.006) + n1 * 0.012   # smooth, so each tone is one clean shape
    col = np.broadcast_to(hexc(tones[0]), (*SH, 3)).copy()
    for th, c in zip((0.30, 0.47, 0.64), tones[1:]):
        k = np.clip((s - th) / 0.018 + 0.5, 0, 1)[..., None]; col = col * (1 - k) + hexc(c) * k
    if rim:                                                        # a thin bright line where the light comes through the edge
        e = np.clip((0.62 - gaussian_filter(inside.astype(np.float32), w * 0.006)) * 14, 0, 1)[..., None] * (d > -0.1)[..., None]; col = col * (1 - e) + hexc(tones[3]) * e
    return np.dstack([col, al]).astype(np.float32)


def sky(name):
    K = LOOKS[name]; rng = np.random.default_rng(K["seed"])
    el = TOP - (np.arange(H) + 0.5) / PX; st = K["stops"]
    img = np.stack([np.interp(el, [e for e, _ in st], [hexc(c)[k] for _, c in st]) for k in range(3)], -1).astype(np.float32)[:, None, :].repeat(W, 1)
    far, lit = hexc(K["far"]), hexc(K["tones"][3])
    u = np.arange(W) / PX - 180                                    # degrees to the right of the middle (looking at -z)
    if K["sun"]:
        dist = np.hypot((u[None, :] - K["sun"][0]), el[:, None] - K["sun"][1])
        for amp, sig in ((0.55, 24), (0.55, 9), (0.8, 4.2)):
            img += (hexc("#FFD890") * amp * 0.62 * np.exp(-(dist / sig) ** 2)[..., None]) * (1.02 - np.clip(img, 0, 1))
        disc = np.clip((3.1 - dist) * 5, 0, 1)[..., None]; img = img * (1 - disc) + hexc("#FFFBE6") * disc
    # high, thin cirrus: bundles of long brush strokes, tapered at both ends
    veil = np.zeros((H, W + 2400), np.float32)
    for _ in range(9):
        x0, y0, slope = rng.uniform(0, W), row(rng.uniform(30, 68)), rng.uniform(-0.10, 0.10)
        for _ in range(7):
            n = int(rng.uniform(500, 1500)); xs = int(x0 + rng.uniform(-300, 300)) % W; t = np.linspace(-1, 1, n); yc = y0 + rng.uniform(-70, 70) + slope * n * t / 2 + 22 * np.sin(2.2 * t + rng.uniform(0, 6)); hw = rng.uniform(4, 13) * (1 - t * t) ** 0.8 + 0.4
            y1, y2 = max(0, int(yc.min() - 20)), min(H, int(yc.max() + 20)); yy = np.arange(y1, y2)[:, None]
            veil[y1:y2, xs:xs + n] = np.maximum(veil[y1:y2, xs:xs + n], np.clip(hw - np.abs(yy - yc) + 0.5, 0, 1) * 0.55)
    veil[:, :2400] = np.maximum(veil[:, :2400], veil[:, W:]); img += (lit - img) * veil[:, :W, None]
    jobs, place = [], []
    def add(az, e, wd, asp, haze):                                 # az, e: the middle of its underside, degrees; wd: width, degrees
        if K["sun"]:
            d = np.array([K["sun"][0] - ((az + 180) % 360 - 180), K["sun"][1] - e - wd * asp * 0.4]); d = d / (np.hypot(*d) + 1e-6); L = np.array([0.72 * d[0], 0.72 * d[1] + 0.25, 0.42])
        else:
            L = np.array(K["light"])
        L = L / np.linalg.norm(L); jobs.append((int(wd * PX), int(wd * asp * PX), int(rng.integers(1e9)), L, K["tones"], bool(K["sun"]))); place.append((az, e, haze))
    for i in range(22):                                            # a low, hazy bank far away
        az = i * 360 / 22 - 180 + rng.uniform(-3, 3)
        add(az, rng.uniform(2, 8) if not K["sun"] or abs(az - K["sun"][0]) > 24 else 0.5, rng.uniform(20, 30), rng.uniform(0.28, 0.40), 0.50)
    for i in range(11):                                            # the big ones
        az = i * 360 / 11 - 180 + rng.uniform(-4, 4); e = (13, 24, 17)[i % 3] + rng.uniform(-1.5, 2.5)
        if K["sun"] and abs(az - K["sun"][0]) < 22:                # none across the sun
            az += 22 * np.sign(az - K["sun"][0] + 0.01); e += 4
        add(az, e, rng.uniform(25, 36), rng.uniform(0.44, 0.56), 0.05)
    for i in range(12):                                            # small ones, higher up
        add(i * 30 - 170 + rng.uniform(-8, 8), rng.uniform(38, 56), rng.uniform(10, 18), rng.uniform(0.32, 0.42), 0.0)
    for (az, e, haze), c in zip(place, map(cloud, jobs)):
        h, w = c.shape[:2]; y0 = int(row(e) - h * 0.80); x0 = int((az + 180) * PX - w / 2); xs = np.arange(x0, x0 + w) % W; ys = np.arange(y0, y0 + h); ok = (ys >= 0) & (ys < H); c = c[ok]; ys = ys[ok]
        a = c[..., 3:] * (1 - 0.35 * haze); col = c[..., :3] * (1 - haze) + far * haze; ix = np.ix_(ys, xs); img[ix] = img[ix] * (1 - a) + col * a
    img = np.clip(img, 0, 1) ** 1.55; g = img.mean(2, keepdims=True); img = g + (img - g) * 1.12       # deeper and stronger: the engine's tone mapping lifts and greys it again
    img = np.clip(img, 0, 1) + rng.uniform(-0.5, 0.5, (H, W, 1)).astype(np.float32) / 255
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, f"sky_{name}.jpg"), quality=93, subsampling=0)
    print(f"[sky] {name}")


if __name__ == "__main__":
    names = sys.argv[1:] or list(LOOKS)
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(sky, names))
