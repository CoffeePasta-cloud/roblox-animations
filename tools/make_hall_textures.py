"""Tileable PBR texture sets for the dark hall: assets/textures/<floor|plaster|wood>_{albedo,normal,orm}.jpg
orm = ambient occlusion (R), roughness (G), metallic (B), the channel packing Babylon's PBRMaterial reads."""
import os

import numpy as np
from PIL import Image
from scipy import ndimage as nd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures"); rng = np.random.default_rng(11); N = 1024
c = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
blur = lambda a, s: nd.gaussian_filter(a, s, mode="wrap")


def noise(beta=1.6, lo=1, ax=1.0, ay=1.0):
    """periodic fractal noise, mean 0, sd 1; ax < 1 stretches it along y, ay < 1 along x"""
    f = np.fft.fftfreq(N) * N; k = np.hypot(f[None] * ax, f[:, None] * ay); k[0, 0] = 1
    s = np.fft.fft2(rng.normal(size=(N, N))) * np.where(k < lo, 0, k ** -beta); s[0, 0] = 0
    a = np.fft.ifft2(s).real; return a / a.std()


def save(name, alb, h, ao, rough, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    w = lambda a, s: Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(os.path.join(OUT, f"{name}_{s}.jpg"), quality=90)
    w(alb, "albedo"); w((n * .5 + .5) * 255, "normal"); w(np.dstack([ao, rough, np.zeros_like(ao)]) * 255, "orm"); print("wrote", name)


def floor():        # 2x2 old waxed vinyl tiles, black-green and cream, dirty joints, scuffs, worn wax
    y, x = np.mgrid[0:N, 0:N]; T = N // 2; tx, ty = (x + .5) % T, (y + .5) % T
    d = np.minimum(np.minimum(tx, T - tx), np.minimum(ty, T - ty)); joint = 1 - np.clip((d - 2) / 3, 0, 1)
    chk = ((x // T + y // T) % 2).astype(float)
    a = np.where(chk[..., None] > 0, c("#9C937C"), c("#2C3733"))
    dirt = np.clip(noise(1.7, 2) * .5 + .15, 0, 1); edge = np.exp(-d / 26) * np.clip(.5 + .5 * noise(1.5, 4), 0, 1)
    marble = noise(1.3, 6, 1, .35)
    a = a * (1 + .05 * marble[..., None]) * (1 - .28 * dirt[..., None]) * (1 - .45 * edge[..., None])
    sc = np.zeros((N, N))           # scuffs: short curved scratches
    for _ in range(170):
        p = rng.uniform(0, N, 2); an = rng.uniform(0, 6.28); L = rng.integers(20, 130); cu = rng.normal(0, .012)
        for i in range(L):
            an += cu; p += (np.cos(an), np.sin(an)); sc[int(p[1]) % N, int(p[0]) % N] = rng.uniform(.4, 1)
    sc = np.clip(blur(sc, .8) * 2.6, 0, 1); a = a * (1 - .25 * sc[..., None]) + 30 * sc[..., None] * (1 - chk[..., None])
    a = a * (1 - .8 * joint[..., None])
    rough = np.clip(.30 + .12 * noise(1.5, 3) * .6 + .22 * dirt + .3 * edge + .2 * sc + .45 * joint, .16, .95)
    h = -joint * 1.0 + .10 * blur(noise(1.2, 5), 1) - .12 * sc; save("floor", a, h, 1 - .55 * joint - .2 * edge, rough, 1.6)


def plaster():      # old painted wall: stains running down, hairline cracks, trowel bumps
    st = np.clip(noise(1.6, 2, .22, 1), 0, 3) / 3; m = noise(1.8, 1)
    a = c("#7C8479") * (1 + .07 * m[..., None]) * (1 - .55 * st[..., None]) + np.array([8, 3, -4]) * st[..., None] * 2
    cr = np.zeros((N, N))
    for _ in range(9):
        p = rng.uniform(0, N, 2); an = rng.uniform(0, 6.28)
        for i in range(rng.integers(150, 500)):
            an += rng.normal(0, .22); p += (np.cos(an), np.sin(an)); cr[int(p[1]) % N, int(p[0]) % N] = 1
    cr = np.clip(blur(cr, .7) * 2.2, 0, 1); a = a * (1 - .6 * cr[..., None])
    h = .8 * blur(noise(1.7, 5), 4) + .03 * noise(.9, 60) - 1.1 * cr
    save("plaster", a, h, 1 - .5 * cr - .15 * st, np.clip(.78 + .06 * m - .18 * st, .4, .97), 1.3)


def wood():         # dark varnished boards, grain along v, four boards across
    y, x = np.mgrid[0:N, 0:N]; P = N // 4; px = x % P; b = x // P; d = np.minimum(px, P - px); groove = 1 - np.clip((d - 2) / 5, 0, 1)
    g, g2 = noise(1.35, 5, .07, 1), noise(1.0, 30, .03, 1)
    tone = np.array([.0, .12, -.1, .05])[b]
    k = np.clip(.5 + .2 * g + .12 * g2 + tone, 0, 1)[..., None]; a = c("#2A1A12") * (1 - k) + c("#6B4630") * k; a = a * (1 - .75 * groove[..., None])
    save("wood", a, -1.2 * groove + .16 * g2 + .1 * g, 1 - .6 * groove, np.clip(.42 + .09 * g + .3 * groove, .25, .95), 1.5)


floor(); plaster(); wood()
