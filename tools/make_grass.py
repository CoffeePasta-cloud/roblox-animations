"""A patch of stylised grass blades as one GLB (assets/props/grass_field.glb): python3 tools/make_grass.py
Thick near the origin, sparser and taller further out, so an empty field looks full from a low camera. Use it as a prop:
{"model": "/assets/props/grass_field.glb", "pos": [0, 0, 0], "noShadow": true, "noCollide": true, "noContact": true}"""
import io
import json
import struct

import numpy as np
from PIL import Image

R = np.random.default_rng(5)


def scatter(n, r0, r1):
    r = np.sqrt(R.uniform(r0 * r0, r1 * r1, n)); a = R.uniform(0, 2 * np.pi, n)
    return r * np.sin(a), r * np.cos(a)


pos, uv = [], []
# (blades, from radius, to radius, height range, width)
for n, r0, r1, h0, h1, w in ((15000, 0, 24, .22, .52, .10), (9000, 24, 46, .35, .75, .17), (7000, 46, 90, .55, 1.1, .34)):
    k = n // 5; cx, cz = scatter(k, r0, r1)                          # tufts of five
    x = np.repeat(cx, 5) + R.normal(0, .16 + w, k * 5); z = np.repeat(cz, 5) + R.normal(0, .16 + w, k * 5); m = len(x)
    h = R.uniform(h0, h1, m) * np.repeat(R.uniform(.75, 1.25, k), 5); yaw = R.uniform(0, 2 * np.pi, m); lean = R.uniform(.05, .45, m) * h
    sx, sz = np.cos(yaw) * w / 2, np.sin(yaw) * w / 2; lx, lz = -np.sin(yaw) * lean, np.cos(yaw) * lean
    P = lambda s, f, y: np.stack([x + s * sx + f * lx, y * h - .03, z + s * sz + f * lz], 1)
    a, b, c, d, e = P(-1, 0, 0), P(1, 0, 0), P(.72, .35, .55), P(-.72, .35, .55), P(0, 1, 1)
    pos.append(np.stack([a, b, c, a, c, d, d, c, e], 1).reshape(-1, 3))
    u = np.repeat(R.uniform(.02, .98, k), 5); q = lambda v: np.stack([u, np.full(m, v)], 1)
    uv.append(np.stack([q(.97), q(.97), q(.45), q(.97), q(.45), q(.45), q(.45), q(.45), q(.03)], 1).reshape(-1, 2))
pos, uv = np.concatenate(pos).astype("<f4"), np.concatenate(uv).astype("<f4"); nrm = np.tile(np.array([0, 1, 0], "<f4"), (len(pos), 1))

# palette: across = a few greens, down = light tip to the ground's own green
tips = [(168, 224, 108), (142, 212, 96), (190, 230, 120), (126, 200, 92), (154, 216, 104)]; base = np.array((104, 178, 80), float)
im = np.zeros((32, 40, 3), np.uint8)
for i in range(40):
    for j in range(32):
        k = j / 31; im[j, i] = np.array(tips[i // 8]) * (1 - k) + base * k
buf = io.BytesIO(); Image.fromarray(im).save(buf, "PNG"); img = buf.getvalue()
chunks = [pos.tobytes(), nrm.tobytes(), uv.tobytes(), img]; views, off = [], 0
for c in chunks:
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(c)}); off += len(c)
data = b"".join(chunks); data += b"\0" * (-len(data) % 4); n = len(pos)
g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "buffers": [{"byteLength": len(data)}], "bufferViews": views,
     "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "material": 0}]}],
     "accessors": [{"bufferView": i, "componentType": 5126, "count": n, "type": t, **({"min": pos.min(0).tolist(), "max": pos.max(0).tolist()} if i == 0 else {})} for i, t in enumerate(("VEC3", "VEC3", "VEC2"))],
     "images": [{"bufferView": 3, "mimeType": "image/png"}], "textures": [{"source": 0}],
     "materials": [{"doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}}]}
js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
open("assets/props/grass_field.glb", "wb").write(struct.pack("<3I", 0x46546C67, 2, 28 + len(js) + len(data)) + struct.pack("<2I", len(js), 0x4E4F534A) + js + struct.pack("<2I", len(data), 0x004E4942) + data)
print(n // 3, "triangles")
