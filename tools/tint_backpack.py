"""The user's school backpack (assets/props/daily/backpack.glb: accessory, joint "root", "at": [0, 0, 0]) in other colours: python3 tools/tint_backpack.py
Turns the hue of its red cloth (vertex colours and strap pictures) and writes assets/props/daily/backpack_<name>.glb."""
import io
import json
import os
import struct

import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "props", "daily")
RED = 11 / 360                                                    # the hue of the cloth


def shift(c, h, s, v):
    """RGB 0..1: colourful pixels take the hue h, saturation x s, value x v; greys stay."""
    mx, mn = c.max(-1), c.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6); w = np.clip((sat - 0.25) / 0.25, 0, 1)[..., None]
    S, V = np.clip(sat * s, 0, 1), np.clip(mx * v, 0, 1); k = (np.array([5, 3, 1]) + h * 6) % 6; f = V[..., None] - V[..., None] * S[..., None] * np.clip(np.minimum(k, 4 - k), 0, 1)
    r, g, b = np.moveaxis(c, -1, 0); yellow = ((g > 0.62 * r) & (r > b))[..., None]                 # the smiley badge keeps its yellow
    return np.where(yellow, c, c * (1 - w) + f * w)


raw = open(os.path.join(D, "backpack.glb"), "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B0 = raw[28 + n:]
for name, h, s, v in (("blue", 208 / 360, 0.85, 1.0), ("yellow", 43 / 360, 0.95, 1.12), ("green", 145 / 360, 0.75, 0.80)):
    j = json.loads(json.dumps(J)); parts = [bytearray(B0[b.get("byteOffset", 0):b.get("byteOffset", 0) + b["byteLength"]]) for b in j["bufferViews"]]
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = j["accessors"][p["attributes"]["COLOR_0"]]; dt = {5126: "<f4", 5121: "u1", 5123: "<u2"}[a["componentType"]]; k = int(a["type"][-1]); top = {"<f4": 1, "u1": 255, "<u2": 65535}[dt]; o = a.get("byteOffset", 0); bv = parts[a["bufferView"]]
            st = j["bufferViews"][a["bufferView"]].get("byteStride"); sz = np.dtype(dt).itemsize * k; assert st in (None, sz)
            c = np.frombuffer(bytes(bv[o:o + sz * a["count"]]), dt).reshape(-1, k).astype(float) / top; c[:, :3] = shift(c[:, :3], h, s, v); bv[o:o + sz * a["count"]] = (c * top).round(0 if top > 1 else 6).astype(dt).tobytes()
    for im in j.get("images", []):
        q = Image.open(io.BytesIO(bytes(parts[im["bufferView"]]))).convert("RGB"); q = Image.fromarray((shift(np.asarray(q) / 255, h, s, v) * 255).round().astype("u1")); f = io.BytesIO(); q.save(f, "PNG"); parts[im["bufferView"]] = bytearray(f.getvalue()); im["mimeType"] = "image/png"
    blob = b""
    for bv, p in zip(j["bufferViews"], parts):
        bv["byteOffset"], bv["byteLength"] = len(blob), len(p); blob += bytes(p) + b"\0" * (-len(p) % 4)
    j["buffers"] = [{"byteLength": len(blob)}]; js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    open(os.path.join(D, f"backpack_{name}.glb"), "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + blob); print("backpack_" + name)
