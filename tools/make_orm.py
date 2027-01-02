"""Packed maps for the PBR materials: <name>_orm.jpg next to each texture that has a normal map. R = ambient occlusion, G = roughness, B = metalness (glTF order).
The height is rebuilt from the normal map; hollows (joints, cracks) get the occlusion and are rougher, raised worn parts a little smoother. Roughness is stored round 0.8 and multiplied by the
material's own "roughness" in src/pbr.js. .venv/bin/python tools/make_orm.py [folder]"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METAL = {"metal": 1.0}
SOFT = {"stucco": .2, "asphalt": .35, "fabric": .5, "paving": .5, "metal": .4}   # speckled ones: only a hint


def height(n):
    """the height field whose slopes best fit the normal map (Fourier, the texture tiles)"""
    gx, gy = -n[..., 0] / np.maximum(n[..., 2], .2), n[..., 1] / np.maximum(n[..., 2], .2)
    h, w = gx.shape; u, v = np.meshgrid(np.fft.fftfreq(w) * 2j * np.pi, np.fft.fftfreq(h) * 2j * np.pi)
    d = np.abs(u) ** 2 + np.abs(v) ** 2; d[0, 0] = 1
    z = np.fft.ifft2((np.conj(u) * np.fft.fft2(gx) + np.conj(v) * np.fft.fft2(gy)) / d).real
    return z - z.mean()


for f in sorted(glob.glob(f"{ROOT}/assets/textures/{sys.argv[1] if len(sys.argv) > 1 else '*'}/*_n.jpg")):
    name = os.path.basename(f)[:-6]; im = Image.open(f).convert("RGB").resize((512, 512), Image.LANCZOS)
    n = np.asarray(im, float) / 127.5 - 1; z = height(n)
    ao = np.ones_like(z)
    k0 = SOFT.get(name, .8)
    for r, k in ((3, .55), (9, .7), (24, .4)):                     # lower than its surroundings = less sky
        d = z - gaussian_filter(z, r, mode="wrap"); ao -= k0 * k * np.clip(-d / (3 * d.std() + 1e-6), 0, 1) * .45
    ao = np.clip(ao, .25, 1); hi = np.clip(z / (3 * z.std() + 1e-6), -1, 1)
    ro = np.clip(.80 - .10 * hi + .16 * (1 - ao), .3, 1)
    Image.fromarray((np.dstack([ao, ro, np.full_like(z, METAL.get(name, 0))]) * 255).round().astype(np.uint8)).save(f[:-6] + "_orm.jpg", quality=90, subsampling=0)
    print(name, f"ao {ao.mean():.2f} rough {ro.mean():.2f}")
