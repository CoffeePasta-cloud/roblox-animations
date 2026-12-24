"""Granny's clothes: the user's mom outfit recoloured (plum cardigan, dark wool skirt-trousers, brown shoes) -> assets/clothing/granny.png"""
import os

import numpy as np
from PIL import Image

C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "clothing")
a = np.asarray(Image.open(os.path.join(C, "mom.png")).convert("RGBA")).astype(float); rgb = a[..., :3]
lum = rgb @ np.array([0.30, 0.59, 0.11]) / 255
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
tan = (r - b > 25); blue = (b - r > 8); white = ~tan & ~blue & (lum > 0.8)
lace = tan & (lum > 0.82)                                   # the pale trim at the neck stays cream


def tint(mask, col, k):
    c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], float); m = lum[mask] / np.median(lum[mask])
    rgb[mask] = np.clip(c * (m[:, None] ** k), 0, 255)


tint(tan & ~lace, "#8E5E86", 1.0); tint(blue, "#5A4E63", 0.9); tint(white, "#6B4636", 1.0)
Image.fromarray(np.dstack([rgb, a[..., 3]]).round().astype(np.uint8)).save(os.path.join(C, "granny.png")); print("wrote granny.png")
