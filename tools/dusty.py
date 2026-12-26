"""Clothes after a hard way to school: python3 tools/dusty.py
Dust smudges over the male student's uniform and the user's backpack: assets/clothing/male_student_dusty.png, assets/props/daily/backpack_dusty.glb."""
import json
import os
import struct

import numpy as np
from PIL import Image

from make_adventure_props import fbm, noise, sstep

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); TAN = np.array([0.72, 0.60, 0.44])


def smudge(x, y, seed):
    """0..1: a thin film, broad cloudy patches, scuffs and specks."""
    f = fbm(x, y, seed); return np.clip(0.12 + 0.62 * sstep(0.05, 0.60, f + 0.25 * fbm(x * 5, y * 5, seed + 9)) + 0.30 * sstep(0.45, 0.75, noise(x * 1.3 + 0.8 * y, y * 7, seed + 3)) * sstep(-0.1, 0.4, f) + 0.35 * (noise(x * 14, y * 14, seed + 5) > 0.80), 0, 0.72)


im = np.asarray(Image.open(os.path.join(A, "clothing", "male_student.png")).convert("RGBA")) / 255; Y, X = np.mgrid[0:im.shape[0], 0:im.shape[1]]; w = smudge(X / 34, Y / 34, 61)[..., None]
out = im.copy(); out[..., :3] = im[..., :3] * (1 - w) + TAN * w; Image.fromarray((out * 255).round().astype("u1"), "RGBA").save(os.path.join(A, "clothing", "male_student_dusty.png"))

D = os.path.join(A, "props", "daily"); raw = open(os.path.join(D, "backpack.glb"), "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = bytearray(raw[28 + n:])
for m in J["meshes"]:
    for p in m["primitives"]:
        v, c = (J["accessors"][p["attributes"][k]] for k in ("POSITION", "COLOR_0")); o = [J["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0) for a in (v, c)]
        P = np.frombuffer(bytes(B[o[0]:o[0] + 12 * v["count"]]), "<f4").reshape(-1, 3); C = np.frombuffer(bytes(B[o[1]:o[1] + 4 * c["count"]]), "u1").reshape(-1, 4).astype(float); w = smudge(P[:, 0] * 2 + P[:, 2], P[:, 1] * 2 + 0.7 * P[:, 2], 71)[:, None] * 0.8
        C[:, :3] = C[:, :3] * (1 - w) + 255 * TAN * w; B[o[1]:o[1] + 4 * c["count"]] = C.round().astype("u1").tobytes()
open(os.path.join(D, "backpack_dusty.glb"), "wb").write(raw[:28 + n] + bytes(B)); print("dusty")
