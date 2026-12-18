"""Make the skin baked into a clothing atlas transparent, so the character's own skin colour (the head colour) shows there.
python3 tools/clear_skin.py assets/clothing/dad.png "#EAB892" [--cos 0.9985] [--lo 0.82] [--hi 1.04]
A pixel is skin when its colour points the same way as the reference (cosine >= --cos) and its brightness is between
--lo and --hi times the reference: the flat fill and its painted shading (folds) go, clothing of other colours stays."""
import argparse

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("atlas"); ap.add_argument("skin")
ap.add_argument("--cos", type=float, default=0.9985); ap.add_argument("--lo", type=float, default=0.82); ap.add_argument("--hi", type=float, default=1.04)
a = ap.parse_args()
im = np.array(Image.open(a.atlas).convert("RGBA")).astype(np.float64)
ref = np.array([int(a.skin[i:i + 2], 16) for i in (1, 3, 5)], np.float64)
rgb = im[:, :, :3]; n = np.linalg.norm(rgb, axis=2) + 1e-6
cos = (rgb @ ref) / (n * np.linalg.norm(ref)); k = n / np.linalg.norm(ref)
m = (im[:, :, 3] > 0) & (cos >= a.cos) & (k >= a.lo) & (k <= a.hi)
im[m, 3] = 0
Image.fromarray(im.astype(np.uint8)).save(a.atlas)
print(f"{a.atlas}: {int(m.sum())} skin pixels made transparent")
