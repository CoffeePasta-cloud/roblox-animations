"""Mom in her youth: her hair and her tulle skirt out of the user's Roblox export (assets/clothing/src/young_mom.obj).

python3 tools/make_young_mom.py  ->  assets/accessories/young_mom_hair.glb (texture turned grey, as bright as the bun's, so the same "color" gives the same hair)
                                     assets/accessories/young_mom_skirt.glb (three see-through layers)
                                     assets/clothing/young_mom.png (baked by tools/clothing-bake.py, then a black fade down the legs from the hips: her skin does not shine through the skirt)
Dad's tuxedo: the same with young_dad, --front=+x --skin-exact "#EAB892,#0D69AC,#1067AB" --exact-tol 24 --gamma 1.7 (the blue is the bare body under the collar)"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, "assets/clothing/src/young_mom.obj")


def groups(path):
    V, T, N, G, g = [], [], [], {}, None
    for line in open(path):
        s = line.split()
        if not s:
            continue
        if s[0] == "v": V.append([float(x) for x in s[1:4]])
        elif s[0] == "vt": T.append([float(x) for x in s[1:3]])
        elif s[0] == "vn": N.append([float(x) for x in s[1:4]])
        elif s[0] == "g": g = s[1]; G[g] = []
        elif s[0] == "f":
            q = [tuple(int(x) - 1 for x in c.split("/")) for c in s[1:]]
            for k in range(1, len(q) - 1):
                G[g] += [q[0], q[k + 1], q[k]]                    # Roblox winds inward: flipped, like tools/obj-to-glb.py
    V, T, N = np.array(V, np.float32), np.array(T, np.float32), np.array(N, np.float32); out = {}
    for g, c in G.items():
        u, inv = np.unique(np.array(c), axis=0, return_inverse=True); uv = T[u[:, 1]].copy(); uv[:, 1] = 1 - uv[:, 1]
        out[g] = (V[u[:, 0]], N[u[:, 2]], uv, inv.astype(np.uint32).ravel())
    return out


def glb(path, prims):
    """prims: [(P, N, UV, I, png or None, rgba)]"""
    b = bytearray(); views, accs, pr, mats, tex, img = [], [], [], [], [], []

    def view(data):
        while len(b) % 4:
            b.append(0)
        views.append({"buffer": 0, "byteOffset": len(b), "byteLength": len(data)}); b.extend(data); return len(views) - 1

    for P, N, UV, I, png, col in prims:
        a = {}
        for k, A, ty in (("POSITION", P, "VEC3"), ("NORMAL", N, "VEC3"), ("TEXCOORD_0", UV, "VEC2")):
            a[k] = len(accs); accs.append({"bufferView": view(A.astype(np.float32).tobytes()), "componentType": 5126, "count": len(A), "type": ty, **({"min": A.min(0).tolist(), "max": A.max(0).tolist()} if k == "POSITION" else {})})
        ii = len(accs); accs.append({"bufferView": view(I.tobytes()), "componentType": 5125, "count": len(I), "type": "SCALAR"})
        m = {"pbrMetallicRoughness": {"baseColorFactor": list(col), "metallicFactor": 0, "roughnessFactor": 0.8}, "doubleSided": True}
        if png:
            img.append({"bufferView": view(png), "mimeType": "image/png"}); tex.append({"source": len(img) - 1}); m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(tex) - 1}; m["alphaMode"] = "MASK"
        elif col[3] < 1:
            m["alphaMode"] = "BLEND"
        mats.append(m); pr.append({"attributes": a, "indices": ii, "material": len(mats) - 1})
    while len(b) % 4:
        b.append(0)
    js = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": pr}], "materials": mats, "accessors": accs, "bufferViews": views,
                     "buffers": [{"byteLength": len(b)}], **({"images": img, "textures": tex} if img else {})}, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    open(path, "wb").write(struct.pack("<3I", 0x46546C67, 2, 28 + len(js) + len(b)) + struct.pack("<2I", len(js), 0x4E4F534A) + js + struct.pack("<2I", len(b), 0x004E4942) + b)
    print(path, f"{sum(len(p[3]) for p in prims) // 3} triangles")


def bun_grey():
    """How bright the bun's texture is where the hair uses it (its glb's image)."""
    d = open(os.path.join(ROOT, "assets/accessories/bun_hair.glb"), "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); v = j["images"][0] if "images" in j else None
    if not v:
        return j["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"][0] * 255
    v = j["bufferViews"][v["bufferView"]]; o = 28 + n + v.get("byteOffset", 0); im = np.asarray(Image.open(io.BytesIO(d[o:o + v["byteLength"]])).convert("RGB")).astype(float); return float(im.mean())


def main():
    G = groups(SRC); t = (G["torso"][0].min(0) + G["torso"][0].max(0)) / 2; org = np.array([t[0], G["torso"][0].min(0)[1] - 2.0, t[2]], np.float32)      # the rig: feet at y 0, +z front
    im = np.asarray(Image.open(os.path.join(ROOT, "assets/accessories/src/young_mom_hair_diff.png")).convert("RGBA")).astype(np.float64)
    L = im[..., :3] @ [0.299, 0.587, 0.114]; op = im[..., 3] > 128; want = 0.62 * bun_grey(); L = np.clip(L * want / L[op].mean(), 0, 255); print("hair brightness", round(float(want)))
    for _ in range(24):                                           # colour under the see-through texels: the nearest strand's, so the edges do not turn pale
        m = op.copy(); acc = np.zeros_like(L); cnt = np.zeros_like(L)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = np.roll(m, (dy, dx), (0, 1)); acc += np.where(q, np.roll(L, (dy, dx), (0, 1)), 0); cnt += q
        new = ~m & (cnt > 0); L[new] = acc[new] / cnt[new]; op = op | new
    g = np.dstack([L, L, L, im[..., 3]]).astype(np.uint8); buf = io.BytesIO(); Image.fromarray(g).save(buf, "PNG")
    P, N, UV, I = G["handle"]; P = P - org; c = np.array([(P[:, 0].min() + P[:, 0].max()) / 2, 4.5, 0.0]); N = P - c; N[:, 1] = np.maximum(N[:, 1], -0.1) + 0.7; N = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype(np.float32)    # lit like one round head of hair: the strands are flat cards seen from both sides, their backs came out black
    glb(os.path.join(ROOT, "assets/accessories/young_mom_hair.glb"), [(P, N, UV, I, buf.getvalue(), (1, 1, 1, 1))])
    mn, mx = P.min(0), P.max(0); print("  hair: top", round(float(mx[1]), 3), "offset", np.round([(mn[0] + mx[0]) / 2, 0, (mn[2] + mx[2]) / 2], 3))
    sk = [(G[k][0] - org, *G[k][1:3], G[k][3], None, (0.035, 0.035, 0.042, 0.5)) for k in ("skirt2", "skirt2_3", "skirt2_2")]; glb(os.path.join(ROOT, "assets/accessories/young_mom_skirt.glb"), sk)
    A = np.concatenate([s[0] for s in sk]); mn, mx = A.min(0), A.max(0); print("  skirt: top", round(float(mx[1]), 3), "offset", np.round([(mn[0] + mx[0]) / 2, 0, (mn[2] + mx[2]) / 2], 3))


main()

# her clothes: the bake, then the black fade (user's wish): black at the hips and thighs, gone at the shin
import subprocess
out = os.path.join(ROOT, "assets/clothing/young_mom.png")
subprocess.run([sys.executable, os.path.join(ROOT, "tools/clothing-bake.py"), SRC, os.path.join(ROOT, "assets/clothing/src/young_mom_diff.png"), out, "--front=+z", "--skin-exact", "#EAB892", "--exact-tol", "14", "--gamma", "1.7"], check=True)
im = np.asarray(Image.open(out).convert("RGBA")).astype(np.float64) / 255; S = 144
u = 1 - np.clip((np.arange(S) - 8) / 128, 0, 1); a = 0.97 * (1 - np.clip((u - 0.45) / 0.42, 0, 1)); a = a * a * (3 - 2 * a)          # down the leg: 0 = hip, 1 = sole (the atlas has the hip at the bottom / right)
for row in (3, 4):
    for slot, f in ((0, a[None, :]), (1, a[None, :]), (3, np.full((1, 1), 1.0)), (4, a[:, None]), (5, a[:, None])):                # sides (lying), top, front and back
        t = im[row * S:(row + 1) * S, slot * S:(slot + 1) * S]; f = np.broadcast_to(f, (S, S)); oa = f + t[..., 3] * (1 - f)
        rgb = (np.array([0.035, 0.035, 0.042]) * f[..., None] + t[..., :3] * (t[..., 3] * (1 - f))[..., None]) / np.maximum(oa, 1e-6)[..., None]; t[..., :3] = rgb; t[..., 3] = oa
Image.fromarray((im * 255).round().astype(np.uint8)).save(out)
