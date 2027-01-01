"""Tileable colour + normal maps for the medieval world, written to assets/textures/medieval/. All made here with numpy, nothing downloaded.
python3 tools/make_medieval_textures.py [name ...]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures/medieval")
os.makedirs(OUT, exist_ok=True)
N = 512
R = np.random.default_rng(5)


def noise(n=N, beta=2.0, lo=1, hi=None, sx=1, sy=1, seed=None):
    """tileable noise, 0-mean, unit range-ish; beta: smoothness; sx / sy: stretch"""
    r = np.random.default_rng(seed) if seed is not None else R
    f = np.fft.fft2(r.standard_normal((n, n)))
    kx, ky = np.meshgrid(np.fft.fftfreq(n) * n * sx, np.fft.fftfreq(n) * n * sy)
    k = np.hypot(kx, ky)
    k[0, 0] = 1
    a = k ** (-beta / 2)
    a[k < lo] = 0
    if hi:
        a[k > hi] = 0
    a[0, 0] = 0
    z = np.fft.ifft2(f * a).real
    return z / (np.abs(z).max() + 1e-9)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(z, cols):
    z = np.clip(z, 0, 1) * (len(cols) - 1)
    i = np.minimum(z.astype(int), len(cols) - 2)
    C = np.array([hexc(c) for c in cols])
    return C[i] + (C[i + 1] - C[i]) * (z - i)[..., None]


def normal(h, s=2.0):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * .5 + .5) * 255


def blur(a, r):
    k = np.fft.fft2(a)
    n = a.shape[0]
    fx, fy = np.meshgrid(np.fft.fftfreq(a.shape[1]), np.fft.fftfreq(n))
    return np.fft.ifft2(k * np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2))).real


def save(name, c, h=None, s=2.0, size=None, q=90):
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    im.save(f"{OUT}/{name}.jpg", quality=q)
    if h is not None:
        Image.fromarray(normal(h, s).astype(np.uint8)).save(f"{OUT}/{name}_n.jpg", quality=92)


def sdf_blocks(rects, n=N, gap=3, round_=6):
    """height map of rounded blocks: rects [(x0, y0, x1, y1)] in px, tiling; returns height 0..1, block id"""
    h, idm = np.zeros((n, n)), -np.ones((n, n), int)
    yy, xx = np.mgrid[0:n, 0:n] + .5
    for i, (x0, y0, x1, y1) in enumerate(rects):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - gap, (y1 - y0) / 2 - gap
        dx = np.abs((xx - cx + n / 2) % n - n / 2) - (hx - round_)
        dy = np.abs((yy - cy + n / 2) % n - n / 2) - (hy - round_)
        d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - round_
        m = d < 0
        h = np.where(m, np.clip(-d / 7, 0, 1), h)
        idm[m] = i
    return h, idm


def courses(rows, rng, lo=.7, hi=1.35, per=4):
    out, y = [], 0
    H = N / rows
    for r in range(rows):
        w = rng.uniform(lo, hi, per)
        w = w / w.sum() * N
        x = rng.uniform(0, N)
        for k in w:
            out.append((x, r * H, x + k, (r + 1) * H))
            x += k
    return out


def stone(name, cols, mortar, rows=6, per=3, seed=1, s=3.0, rough=.35):
    rng = np.random.default_rng(seed)
    h, idm = sdf_blocks(courses(rows, rng, per=per), gap=3, round_=7)
    g = noise(beta=1.6, seed=seed + 1)
    g2 = noise(beta=2.6, lo=2, seed=seed + 2)
    v = rng.uniform(-.16, .16, idm.max() + 2)[idm]
    z = .5 + v + .25 * g2 + .18 * g
    c = ramp(z, cols)
    m = h <= .02
    edge = np.clip(h * 1.6, 0, 1) ** .5
    c = c * (.72 + .28 * edge)[..., None]
    mm = hexc(mortar) * (1 + .25 * g)[..., None]
    k = np.clip(h / .12, 0, 1)[..., None]
    save(name, c * k + mm * (1 - k), blur(h, 1) + rough * .35 * g * h + .1 * g, s)


def wood(name, cols, planks=4, seed=3, s=2.2, knots=5, gapc="#2A1A10"):
    """grain runs along y (v); planks side by side in x"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N] / N
    P = N // planks if planks else N
    warp = noise(beta=3, lo=1, hi=14, sx=.9, sy=2, seed=seed) * .05
    grain = noise(beta=1.1, lo=5, seed=seed + 1, sx=.35, sy=5)
    fine = noise(beta=.7, lo=24, seed=seed + 2, sx=.35, sy=8)
    z = .5 + .42 * grain + .22 * fine
    rings = .5 + .5 * np.sin((xx + warp) * 2 * np.pi * 14)
    z = z * .8 + .2 * rings
    for _ in range(knots):
        kx, ky, r = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.012, .022)
        d = np.hypot(((xx - kx + .5) % 1 - .5), ((yy - ky + .5) % 1 - .5) / 1.7)
        z = z - .45 * np.exp(-(d / r) ** 2) + .1 * np.sin(d * 420) * np.exp(-(d / (r * 3)) ** 2)
    h = z * .35
    k = np.ones((N, N))
    if planks:
        i = (xx * N / P).astype(int)
        z = z + rng.uniform(-.13, .13, planks + 1)[i]
        e = np.minimum((xx * N) % P, P - (xx * N) % P)
        k = np.clip(e / 3.5, 0, 1)
        h = h + np.clip(e / 6, 0, 1)
    c = ramp(z, cols)
    save(name, c * k[..., None] + hexc(gapc) * (1 - k[..., None]), blur(h, .7), s)


def fabric(name, base="#FFFFFF", thread=4, var=.10, seed=7, s=1.6):
    """plain weave, near white: tinted by the material's colour"""
    yy, xx = np.mgrid[0:N, 0:N]
    a = .5 + .5 * np.sin(xx * 2 * np.pi / thread / 2) * np.sin(yy * 2 * np.pi / thread / 2)
    a = blur(a, .4)
    g, g2 = noise(beta=.8, seed=seed, sy=3), noise(beta=2.4, seed=seed + 1)
    z = .86 + var * (a - .5) + .05 * g + .06 * g2
    save(name, hexc(base) * np.clip(z, 0, 1)[..., None], a * .5 + .2 * g, s)


def knit(name="knit", cols=16, rows=20, seed=9):
    """stocking stitch: columns of V-shaped loops; white, tinted by the material"""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    cw, rh = N / cols, N / rows
    u = (xx % cw) / cw                       # 0..1 across one column
    s = np.where(u < .5, 1, -1)              # left and right leg of the V
    x = np.abs(u - .5) * 2                   # 0 at the centre, 1 at the gap between columns
    v = (yy / rh + x * .95) % 1              # legs slant up and outward
    across = 1 - np.abs(x - .5) / .5         # each leg is a round yarn
    leg = np.sqrt(np.clip(across * 1.25, 0, 1))
    loop = np.sin(np.pi * np.clip(v, 0, 1)) ** .55
    h = leg * loop
    fib = np.sin((yy / rh + x * .95) * 2 * np.pi * 1 + (x * s) * 9) * .5 + .5      # twisted strands of the yarn
    g = noise(beta=.9, lo=8, seed=seed)
    z = .46 + .5 * h + .07 * (fib - .5) * h + .05 * g
    save(name, np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, h + .10 * fib * h + .06 * g, 5.0)


def leather(name="leather", seed=12):
    g, g2 = noise(beta=1.5, lo=14, seed=seed), noise(beta=2.5, seed=seed + 1)
    cell = np.abs(noise(beta=1.2, lo=22, hi=70, seed=seed + 2))
    z = .84 + .1 * g2 + .05 * g - .12 * np.exp(-(cell / .05) ** 2)
    save(name, np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, -np.exp(-(cell / .06) ** 2) * .5 + .2 * g, 2.0)


def chain(name="chainmail", n=20):
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    cw = N / n
    h = np.zeros((N, N))
    for ox, oy in ((0, 0), (.5, .5)):
        for k, (dx, dy) in enumerate(((0, 0),)):
            X, Y = ((xx / cw + ox) % 1) - .5, ((yy / cw + oy) % 1) - .5
            d = np.hypot(X, Y * 1.15)
            h = np.maximum(h, np.exp(-((d - .36) / .10) ** 2) * (.8 + .2 * np.sign(Y)))
    g = noise(beta=2, seed=3)
    z = .22 + .7 * h + .05 * g
    save(name, np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * np.array([250, 252, 255]), h, 3.5)


def metal(name="metal", seed=21):
    a, b, c = noise(beta=1.0, lo=6, seed=seed, sx=.3, sy=6), noise(beta=2.6, seed=seed + 1), noise(beta=1.4, lo=10, seed=seed + 2)
    sc = np.zeros((N, N))
    im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(40):
        x, y, t, l = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 3.1), r.uniform(15, 70)
        d.line([(x, y), (x + l * np.cos(t), y + l * np.sin(t))], fill=int(r.uniform(60, 160)), width=1)
    sc = np.asarray(im) / 255
    z = .85 + .06 * a + .09 * b + .04 * c - .15 * sc
    save(name, np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, .25 * a + .5 * b + .2 * c - .3 * sc, 1.0)


def tiles(name, cols, rows=8, per=8, seed=30, s=3.0):
    """roof shingles, rows overlapping downward (v up in the texture = up the roof)"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    yy = N - 1 - yy
    H, Wt = N / rows, N / per
    h, c, done = np.zeros((N, N)), np.zeros((N, N, 3)), np.zeros((N, N), bool)
    g = noise(beta=1.6, seed=seed)
    gs = noise(beta=1, lo=6, sx=.5, sy=3, seed=seed + 1)
    for r in range(rows):                      # each row covers the top of the one below it
        for off in (0,):
            Y = (yy - r * H) % N
            X = (xx + (r % 2) * Wt / 2) % N
            i = (X // Wt).astype(int)
            u = (X % Wt) / Wt - .5
            low = .16 * H * (1 - np.sqrt(np.clip(1 - (2 * u) ** 2, 0, 1)))       # rounded lower edge
            m = (Y >= low) & (Y < H + low * 0 + 1) & (np.abs(u) < .485)
            v = rng.uniform(-.2, .2, per)[i]
            t = np.clip((Y - low) / H, 0, 1)
            z = .55 + v + .15 * g + .15 * gs - .28 * t
            cc = ramp(z, cols) * (.55 + .45 * np.clip((Y - low) / 4, 0, 1))[..., None]
            c[m] = cc[m]
            h[m] = (1 - .75 * t)[m] + .1 * gs[m]
            done |= m
    c[~done] = hexc(cols[0]) * .35
    save(name, c, blur(h, .8), s)


def plaster(name="plaster", seed=40):
    g, g2 = noise(beta=2.3, seed=seed), noise(beta=1.3, lo=6, seed=seed + 1)
    z = .88 + .09 * g + .05 * g2
    save(name, np.stack([z * 255, z * 250, z * 240], -1), .8 * g + .4 * g2, 2.0)


def grass(name="grass", seed=50):
    n = N
    g = noise(beta=2.4, seed=seed)
    im = np.zeros((n, n)); r = np.random.default_rng(seed)
    pil = Image.new("RGB", (n, n), (78, 128, 52)); d = ImageDraw.Draw(pil)
    C = [(70, 120, 46), (88, 142, 56), (104, 160, 66), (62, 108, 44), (122, 172, 78)]
    for _ in range(9000):
        x, y, a, l = r.uniform(0, n), r.uniform(0, n), r.normal(0, .5), r.uniform(7, 18)
        c = C[r.integers(5)]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -20 < x + ox < n + 20 and -20 < y + oy < n + 20:
                    d.line([(x + ox, y + oy), (x + ox + l * np.sin(a), y + oy - l * np.cos(a))], fill=c, width=2)
    c = np.asarray(pil).astype(float) * (1 + .22 * g)[..., None]
    save(name, c, c.mean(-1) / 255 * 2, 2.0)


def dirt(name="dirt", cols=("#7A5D3E", "#A3825A", "#C2A276"), seed=60):
    g, g2 = noise(beta=2.0, seed=seed), noise(beta=1.0, lo=10, seed=seed + 1)
    z = .5 + .35 * g + .2 * g2
    save(name, ramp(z, cols), .7 * g + .5 * g2, 2.5)


def cobble(name="cobble", seed=70, n=64, cols=("#6F6A64", "#97918A", "#B9B2A8")):
    rng = np.random.default_rng(seed)
    k = 8
    pts = np.array([((i + .5 * (j % 2) + .5 + rng.uniform(-.2, .2)) / k, (j + .5 + rng.uniform(-.2, .2)) / k) for i in range(k) for j in range(k)]) % 1
    yy, xx = np.mgrid[0:N, 0:N] / N
    D = np.stack([np.hypot((xx - x + .5) % 1 - .5, (yy - y + .5) % 1 - .5) for x, y in pts])
    i = D.argmin(0)
    S = np.sort(D, 0)
    e = (S[1] - S[0]) * N
    h = np.clip((e - 3) / 22, 0, 1) ** .5
    g, g2 = noise(beta=1.7, seed=seed), noise(beta=2.4, seed=seed + 1)
    z = .5 + rng.uniform(-.25, .25, len(pts))[i] + .15 * g
    c = ramp(z, cols) * (.6 + .4 * h)[..., None]
    k2 = np.clip(h / .25, 0, 1)[..., None]
    save(name, c * k2 + (hexc("#57493A") * (1 + .2 * g)[..., None]) * (1 - k2), h + .08 * g, 5.0)


def straw(name="straw", seed=80, cols=((196, 158, 82), (222, 186, 108), (172, 134, 64), (238, 208, 136))):
    r = np.random.default_rng(seed)
    pil = Image.new("RGB", (N, N), (120, 90, 42)); d = ImageDraw.Draw(pil)
    for _ in range(2600):
        x, y, a, l = r.uniform(0, N), r.uniform(0, N), r.normal(0, .28), r.uniform(40, 130)
        c = cols[r.integers(4)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d.line([(x + ox, y + oy), (x + ox + l * np.sin(a), y + oy + l * np.cos(a))], fill=c, width=int(r.integers(2, 4)))
    c = np.asarray(pil.filter(ImageFilter.GaussianBlur(.5))).astype(float)
    save(name, c, c.mean(-1) / 255 * 2, 2.5)


def bark(name="bark", seed=90):
    g = noise(beta=1.5, lo=3, sx=.5, sy=4, seed=seed); g2 = noise(beta=1, lo=10, seed=seed + 1)
    z = np.clip(.5 + .6 * g + .15 * g2, 0, 1)
    save(name, ramp(z, ["#3E2A1B", "#6B4A30", "#8D6A48"]), z, 5)


def marble(name="marble", base=("#B9B4AA", "#DAD5CA", "#EFEBE2"), seed=100):
    g = noise(beta=2.6, seed=seed); v = noise(beta=2.2, lo=2, seed=seed + 1)
    vein = np.exp(-(np.abs(v) / .03) ** 1.2)
    z = .62 + .35 * g - .4 * vein
    save(name, ramp(z, base))


def ermine(name="ermine", seed=110):
    r = np.random.default_rng(seed)
    f = noise(beta=.9, lo=12, sx=.6, sy=3, seed=seed); g = noise(beta=2, lo=3, seed=seed + 1)
    c = np.repeat((.93 + .07 * f + .05 * g)[..., None], 3, 2) * np.array([252, 248, 240])
    pil = Image.new("L", (N, N), 0); d = ImageDraw.Draw(pil)
    for j in range(4):
        for i in range(4):
            x, y = (i + .5 * (j % 2) + .25) * N / 4 % N, (j + .5) * N / 4
            d.polygon([(x - 7, y - 22), (x + 7, y - 22), (x + 11, y + 12), (x + 3, y + 26), (x, y + 18), (x - 4, y + 28), (x - 11, y + 10)], fill=255)
    k = (np.asarray(pil.filter(ImageFilter.GaussianBlur(1.6))) / 255)[..., None]
    save(name, c * (1 - k) + np.array([30, 26, 28]) * k, .8 * f + .5 * g, 2.5)


def hair(name="hair", seed=120):
    """strands along v, near white (tinted)"""
    a, b = noise(beta=.9, lo=4, sx=.3, sy=12, seed=seed), noise(beta=1.6, lo=2, sx=.4, sy=9, seed=seed + 1)
    z = .80 + .22 * a + .18 * b
    save(name, np.repeat(np.clip(z, 0, 1)[..., None], 3, 2) * 255, a + b, 1.6)


def carpet(name="carpet_edge"):
    pass


ALL = {
    "castle": lambda: stone("castle", ["#8E8678", "#B3AA98", "#CFC6B3", "#DED6C5"], "#857C6C", rows=6, per=3, seed=1),
    "wall": lambda: stone("wall", ["#77736D", "#96918A", "#B1ABA2"], "#5E5A54", rows=7, per=4, seed=8, s=3.6, rough=.6),
    "dungeon": lambda: stone("dungeon", ["#3D4147", "#565A60", "#6E7074"], "#26282C", rows=6, per=3, seed=15, s=4.2, rough=.8),
    "planks": lambda: wood("planks", ["#4E3220", "#7A5233", "#9C6E46", "#B48657"], planks=4, seed=3),
    "oak": lambda: wood("oak", ["#553722", "#7F5636", "#A07449", "#B98D5E"], planks=0, seed=33),
    "darkwood": lambda: wood("darkwood", ["#24170F", "#3B2617", "#553822", "#6A4A2F"], planks=0, seed=43),
    "fabric": lambda: fabric("fabric"), "linen": lambda: fabric("linen", thread=7, var=.22, seed=17, s=2.4),
    "velvet": lambda: save("velvet", np.repeat((.85 + .1 * noise(beta=2.2, seed=18) + .06 * noise(beta=.7, lo=10, seed=19))[..., None], 3, 2) * 255, noise(beta=1.2, lo=8, seed=20), 1.0),
    "knit": knit, "leather": leather, "chainmail": chain, "metal": metal,
    "roof_blue": lambda: tiles("roof_blue", ["#22344F", "#33507A", "#4D72A3", "#6F93BE"], seed=30),
    "roof_red": lambda: tiles("roof_red", ["#6A2B1E", "#964332", "#B9604A", "#D08268"], seed=36),
    "roof_brown": lambda: tiles("roof_brown", ["#4A3526", "#6B4E39", "#8A6A4F", "#A58567"], seed=39),
    "plaster": plaster, "grass": grass, "dirt": dirt, "sand": lambda: dirt("sand", ("#B79A6C", "#D2B888", "#E6D2A6"), 66), "cobble": cobble, "straw": straw, "bark": bark,
    "marble": marble, "marble_dark": lambda: marble("marble_dark", ("#56647C", "#3F4D66", "#2D3950"), 104), "ermine": ermine, "hair": hair,
}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL:
        ALL[k]()
    ks = list(ALL)
    sheet = Image.new("RGB", (256 * 7, 256 * ((len(ks) + 6) // 7)))
    for i, k in enumerate(ks):
        sheet.paste(Image.open(f"{OUT}/{k}.jpg").resize((256, 256)), (i % 7 * 256, i // 7 * 256))
    sheet.save(sys.argv[0].replace("tools/make_medieval_textures.py", "") + "shorts/scarf-tamer/build/textures.png" if False else "/tmp/claude-0/s/847024902404/scratchpad/textures.png")
