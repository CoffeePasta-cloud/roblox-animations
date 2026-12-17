"""Convert a multi-material Roblox OBJ (+ MTL + textures) to a GLB with one primitive per material.

Usage: python3 tools/obj-to-glb-multi.py in.obj out.glb [--max-tex 1024] [--plain Mat=#RRGGBB ...] [--save-tex Mat=out.png]
--plain drops a material's texture and gives it a flat colour; --save-tex also writes a material's baked texture.
Roblox material maps are greyscale detail tinted by the part colour, so each map_Kd is normalised to mean 1 and
multiplied by the material's Kd (linear -> sRGB) and baked into a PNG. A material without map_Kd is a flat colour.
rbx_doublesided materials are marked doubleSided. Faces are rewound outward (Roblox exports wind inward).
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image


def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    maxt = int(sys.argv[sys.argv.index("--max-tex") + 1]) if "--max-tex" in sys.argv else 1024
    base = os.path.dirname(src)
    plain = dict(a.split("=") for i, a in enumerate(sys.argv) if i and sys.argv[i - 1] == "--plain")
    save = dict(a.split("=") for i, a in enumerate(sys.argv) if i and sys.argv[i - 1] == "--save-tex")
    V, VT, VN, groups, cur, mtl_file = [], [], [], {}, None, None
    for line in open(src, encoding="utf-8", errors="ignore"):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            V.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            VT.append([float(x) for x in p[1:3]])
        elif p[0] == "vn":
            VN.append([float(x) for x in p[1:4]])
        elif p[0] == "mtllib":
            mtl_file = line.split(None, 1)[1].strip()
        elif p[0] == "usemtl":
            cur = p[1]
            groups.setdefault(cur, [])
        elif p[0] == "f":
            idx = [tuple(int(x) - 1 if x else None for x in (c.split("/") + ["", ""])[:3]) for c in p[1:]]
            for i in range(1, len(idx) - 1):
                groups.setdefault(cur, []).extend([idx[0], idx[i + 1], idx[i]])
    mats, m = {}, None
    for line in open(os.path.join(base, mtl_file)):
        p = line.split()
        if not p:
            continue
        if p[0] == "newmtl":
            m = mats.setdefault(p[1], {"kd": [0.6] * 3, "tex": None, "ds": False})
        elif p[0] == "Kd":
            m["kd"] = [float(x) for x in p[1:4]]
        elif p[0] == "map_Kd":
            m["tex"] = os.path.join(base, p[1])
        elif p[0] == "rbx_doublesided":
            m["ds"] = p[1] == "1"

    bin_, views, accs, prims, gmats, images = bytearray(), [], [], [], [], []

    def add_view(data):
        nonlocal bin_
        while len(bin_) % 4:
            bin_ += b"\0"
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data)})
        bin_ += data
        return len(views) - 1

    for name, corners in groups.items():
        if not corners:
            continue
        mt = mats.get(name, {"kd": [0.6] * 3, "tex": None, "ds": False})
        P = np.array([V[c[0]] for c in corners], np.float32)
        N = np.array([VN[c[2]] if c[2] is not None else (0, 1, 0) for c in corners], np.float32)
        T = np.array([(VT[c[1]][0], 1 - VT[c[1]][1]) if c[1] is not None else (0, 0) for c in corners], np.float32)
        a0 = len(accs)
        accs.append({"bufferView": add_view(P.tobytes()), "componentType": 5126, "count": len(P), "type": "VEC3",
                     "min": P.min(0).tolist(), "max": P.max(0).tolist()})
        accs.append({"bufferView": add_view(N.tobytes()), "componentType": 5126, "count": len(P), "type": "VEC3"})
        accs.append({"bufferView": add_view(T.tobytes()), "componentType": 5126, "count": len(P), "type": "VEC2"})
        col = srgb(mt["kd"])
        if name in plain:
            h = plain[name]
            col = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
            mt = {**mt, "tex": None}
        gm = {"pbrMetallicRoughness": {"baseColorFactor": col.tolist() + [1], "metallicFactor": 0, "roughnessFactor": 0.85},
              "doubleSided": mt["ds"]}
        if mt["tex"] and os.path.exists(mt["tex"]):
            im = Image.open(mt["tex"]).convert("RGB")
            if max(im.size) > maxt:
                im = im.resize((min(im.size[0], maxt), min(im.size[1], maxt)), Image.LANCZOS)
            a = np.asarray(im).astype(np.float32) / 255
            a = a / max(a.mean(), 1e-3)
            a = np.clip(a * col, 0, 1)
            if name in save:
                Image.fromarray((a * 255).astype(np.uint8)).save(save[name])
            buf = io.BytesIO()
            Image.fromarray((a * 255).astype(np.uint8)).save(buf, "PNG", optimize=True)
            images.append({"bufferView": add_view(buf.getvalue()), "mimeType": "image/png"})
            gm["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(images) - 1}
            gm["pbrMetallicRoughness"]["baseColorFactor"] = [1, 1, 1, 1]
        gmats.append(gm)
        prims.append({"attributes": {"POSITION": a0, "NORMAL": a0 + 1, "TEXCOORD_0": a0 + 2}, "material": len(gmats) - 1})
        print(f"  {name}: {len(corners) // 3} tris, colour {np.round(col, 2).tolist()}, texture {bool(mt['tex'])}")
    while len(bin_) % 4:
        bin_ += b"\0"
    gl = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": prims}], "accessors": accs, "bufferViews": views, "materials": gmats,
          "buffers": [{"byteLength": len(bin_)}]}
    if images:
        gl["images"] = images
        gl["textures"] = [{"source": i} for i in range(len(images))]
    js = json.dumps(gl).encode()
    while len(js) % 4:
        js += b" "
    out = struct.pack("<3I", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
    out += struct.pack("<2I", len(js), 0x4E4F534A) + js + struct.pack("<2I", len(bin_), 0x004E4942) + bytes(bin_)
    open(dst, "wb").write(out)
    print(f"{dst}: {len(out) // 1024} KB")


if __name__ == "__main__":
    main()
