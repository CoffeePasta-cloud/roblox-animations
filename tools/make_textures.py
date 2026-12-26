"""Tiling textures for boxes ("texture": "<name>", tinted by "color"): .venv/bin/python tools/make_textures.py -> assets/textures/<name>.png + <name>_n.png (relief)"""
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures"); os.makedirs(OUT, exist_ok=True)
S = 512; Y, X = np.mgrid[0:S, 0:S] / S; RNG = np.random.default_rng(3)
blur = lambda a, *s: gf(a, s if len(s) > 1 else s[0], mode="wrap")


def fuzz(*s, seed=None):
    a = blur((np.random.default_rng(seed) if seed is not None else RNG).standard_normal((S, S)), *s); a -= a.mean(); return a / a.std()


def save(name, lum, hgt, k=2.0, tint=None):
    """lum: brightness 0..1 as it should look (1 = the box's own colour)."""
    c = np.clip(lum, 0, 1); im = c if tint is None else np.clip(np.asarray(lum)[..., None] * tint, 0, 1)
    Image.fromarray((im * 255).round().astype(np.uint8)).convert("RGB" if tint is not None else "L").save(os.path.join(OUT, name + ".png"), optimize=True)
    gx, gy = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * k, (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * k; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).round().astype(np.uint8)).quantize(128).save(os.path.join(OUT, name + "_n.png"), optimize=True)


def bricks(nx, ny, gap, shift=.5, soft=2.5, seed=1):
    """(mortar mask 0..1 smooth, id per brick)"""
    v = Y * ny; r = np.floor(v).astype(int); u = X * nx + (r % 2) * shift; c = np.floor(u).astype(int) % nx; fu, fv = u % 1, v % 1
    d = np.minimum(np.minimum(fu, 1 - fu) * S / nx, np.minimum(fv, 1 - fv) * S / ny); m = np.clip((d - gap) / soft, 0, 1); return m, np.random.default_rng(seed).random((ny, nx))[r % ny, c], d


def wood_grain(seed):
    w = fuzz(2, 90, seed=seed) * .5 + fuzz(1, 40, seed=seed + 1) * .35 + fuzz(6, 120, seed=seed + 2) * .5; return w


def main():
    g = wood_grain(10); ring = np.sin((Y * 14 + fuzz(18, 130, seed=5) * .55) * 2 * np.pi); save("wood", .90 + .035 * g + .045 * ring, .15 * g + .1 * ring, 1.2)
    m, i, d = bricks(1, 8, 1.2, 0, 2); g = np.zeros((S, S))                                        # floorboards along x, butt joints staggered
    for r in range(8):
        k = slice(r * 64, r * 64 + 64); g[k] = np.roll(wood_grain(20), 91 * r, 1)[k]
    u = (X + np.array([.0, .37, .71, .22, .55, .9, .13, .46])[np.minimum(7, (Y * 8).astype(int))]) % 1; j = np.clip((np.minimum(u, 1 - u) * S - 1) / 2, 0, 1); m = m * j
    tone = np.random.default_rng(8).random(16)[(Y * 8).astype(int) * 2 + (u > .5)] ; save("floorboards", (.80 + .16 * tone + .035 * g) * (.42 + .58 * m), m * 1.2 + .1 * g, 1.6)
    m, i, d = bricks(4, 4, 3.5, 0, 5); save("tile", (.93 + .06 * i + .012 * fuzz(20, seed=2)) * m + .62 * (1 - m), np.clip((d - 3.5) / 10, 0, 1) ** .5 * 3 + .05 * fuzz(26, seed=4), 1.2)
    m, i, d = bricks(4, 8, 2.5, .5, 4); save("subway", (.92 + .07 * i) * m + .60 * (1 - m), np.clip((d - 2.5) / 9, 0, 1) ** .5 * 3 + .05 * fuzz(26, seed=4), 1.2)
    m, i, d = bricks(4, 10, 4, .5, 4, 7); n = fuzz(1.2, seed=9); save("brick", (.72 + .26 * i + .035 * n) * m + (.98 + .02 * n) * (1 - m) * .85, m * 3 + .25 * n, 1.0)
    n = fuzz(2.5, seed=11) * .6 + fuzz(9, seed=12) * .6; save("plaster", .965 + .012 * n, .35 * n, .8)
    n = fuzz(1.1, seed=13); w = np.sin(X * 2 * np.pi * 64) * np.sin(Y * 2 * np.pi * 64); save("fabric", .88 + .07 * w + .03 * n, .4 * w + .15 * n, 1.2)
    n = fuzz(1.6, seed=15) * .6 + fuzz(4, seed=16) * .5; save("carpet", .82 + .085 * n, .8 * n, .9)
    n = fuzz(1, seed=17); s_ = fuzz(40, seed=18); save("asphalt", .78 + .08 * n + .035 * s_, .4 * n, 1.0)
    n = fuzz(2, seed=19) * .5 + fuzz(12, seed=20) * .5; save("concrete", .92 + .03 * n, .25 * n, .9)
    n = fuzz(3.2, 1.0, seed=21) * .6 + fuzz(30, seed=22) * .5; save("grass", .78 + .10 * n, .9 * n, 1.0)
    m, i, d = bricks(2, 2, 3, .5, 4, 3); n = fuzz(1.5, seed=23); save("paving", (.86 + .10 * i + .025 * n) * m + .50 * (1 - m), m * 2.5 + .2 * n, 1.0)
    r = Y * 8; fr = r % 1; u = X * 8 + (np.floor(r) % 2) * .5; fu = u % 1; e = np.clip(np.minimum(fu, 1 - fu) * 64 / 2.2, 0, 1); i = np.random.default_rng(4).random((8, 8))[np.floor(r).astype(int) % 8, np.floor(u).astype(int) % 8]
    save("shingle", (.70 + .25 * i) * (.55 + .45 * np.clip(fr * 6, 0, 1)) * (.6 + .4 * e), fr * 5 + e, .8)
    st = (np.floor(X * 8) % 2); d = np.abs((X * 8) % 1 - .5); dot = np.exp(-(((X * 8 % 2 - 1.5) / .16) ** 2 + (((Y * 8 + .5) % 1 - .5) / .16) ** 2)); save("wallpaper", .97 - .055 * st - .13 * dot * (1 - 0 * d), -.6 * dot + .15 * fuzz(1.5, seed=25), .7)
    k = np.clip(np.minimum((X * 16) % 1, 1 - (X * 16) % 1) * 32 / 3, 0, 1); save("panel", .80 + .18 * k, k * 2, 1.0)                                      # beadboard, lockers
    r = np.hypot((X * 8) % 1 - .5, (Y * 8) % 1 - .5); c = np.clip((.17 - r) * 30, 0, 1); n = fuzz(1.2, seed=27); save("rubber", .80 + .05 * n + .12 * (n > 2.1), .3 * n, 1.0)
    save("acoustic", (.96 + .01 * fuzz(2, seed=29)) * (1 - .55 * c), -c, 1.0)


main()
