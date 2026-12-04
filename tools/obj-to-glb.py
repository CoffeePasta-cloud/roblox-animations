"""Convert a Roblox accessory OBJ (+ its MTL, + texture PNG if present) to a GLB the engine can load.

Usage: python3 tools/obj-to-glb.py in.obj out.glb [--color "#RRGGBB"]
The MTL's Kd becomes the base colour unless --color is given. map_Kd textures are embedded
when the PNG sits next to the MTL; otherwise the model is a flat colour.
"""
import json
import os
import struct
import sys


def main():
    src, dst = sys.argv[1], sys.argv[2]
    color = sys.argv[sys.argv.index("--color") + 1] if "--color" in sys.argv else None
    V, VT, VN, corners = [], [], [], []
    mtl_file = None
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
        elif p[0] == "f":
            idx = []
            for c in p[1:]:
                k = (c.split("/") + ["", ""])[:3]
                idx.append(tuple(int(x) - 1 if x else None for x in k))
            for i in range(1, len(idx) - 1):  # fan triangulation
                corners += [idx[0], idx[i + 1], idx[i]]  # Roblox OBJ exports wind inward; flip so outer faces face out

    kd, tex = [0.6, 0.6, 0.6], None
    mtl_path = os.path.join(os.path.dirname(src), mtl_file) if mtl_file else None
    if mtl_path and os.path.exists(mtl_path):
        for line in open(mtl_path):
            p = line.split()
            if p and p[0] == "Kd":
                kd = [float(x) for x in p[1:4]]
            if p and p[0] == "map_Kd":
                t = os.path.join(os.path.dirname(mtl_path), p[1])
                tex = t if os.path.exists(t) else None
    if color:
        kd = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]

    pos, nrm, uv = bytearray(), bytearray(), bytearray()
    for v, t, n in corners:
        pos += struct.pack("<3f", *V[v])
        nrm += struct.pack("<3f", *(VN[n] if n is not None and VN else (0, 1, 0)))
        tt = VT[t] if t is not None and VT else (0, 0)
        uv += struct.pack("<2f", tt[0], 1 - tt[1])  # OBJ v points up, glTF v points down
    n = len(corners)
    mn = [min(V[c[0]][k] for c in corners) for k in range(3)]
    mx = [max(V[c[0]][k] for c in corners) for k in range(3)]
    img = open(tex, "rb").read() if tex else b""
    bin_ = pos + nrm + uv + img
    while len(bin_) % 4:
        bin_ += b"\0"
    views = [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)},
             {"buffer": 0, "byteOffset": len(pos), "byteLength": len(nrm)},
             {"buffer": 0, "byteOffset": len(pos) + len(nrm), "byteLength": len(uv)}]
    mat = {"pbrMetallicRoughness": {"baseColorFactor": kd + [1], "metallicFactor": 0, "roughnessFactor": 0.8}}
    gl = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "material": 0}]}],
          "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": mn, "max": mx},
                        {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                        {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC2"}],
          "bufferViews": views, "materials": [mat], "buffers": [{"byteLength": len(bin_)}]}
    if img:
        views.append({"buffer": 0, "byteOffset": len(pos) + len(nrm) + len(uv), "byteLength": len(img)})
        gl["images"] = [{"bufferView": 3, "mimeType": "image/png"}]
        gl["textures"] = [{"source": 0}]
        mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": 0}
        mat["pbrMetallicRoughness"]["baseColorFactor"] = [1, 1, 1, 1]
    js = json.dumps(gl).encode()
    while len(js) % 4:
        js += b" "
    out = struct.pack("<3I", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
    out += struct.pack("<2I", len(js), 0x4E4F534A) + js + struct.pack("<2I", len(bin_), 0x004E4942) + bin_
    open(dst, "wb").write(out)
    print(f"{dst}: {n // 3} triangles, size {[round(b - a, 2) for a, b in zip(mn, mx)]}, texture: {bool(img)}")


if __name__ == "__main__":
    main()
