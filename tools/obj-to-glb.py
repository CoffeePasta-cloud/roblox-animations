"""Convert a Roblox accessory OBJ (+ its MTL, + texture PNG if present) to a GLB the engine can load.

Usage: python3 tools/obj-to-glb.py in.obj out.glb [--color "#RRGGBB"] [--tex-dir DIR]
Each usemtl material becomes its own primitive. Its Kd is the base colour unless --color is given.
map_Kd textures are embedded when the PNG sits next to the MTL (or in --tex-dir); otherwise flat colour.
"""
import json
import os
import struct
import sys


def main():
    src, dst = sys.argv[1], sys.argv[2]
    color = sys.argv[sys.argv.index("--color") + 1] if "--color" in sys.argv else None
    V, VT, VN, groups, order = [], [], [], {}, []
    mtl_file, cur = None, None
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
        elif p[0] == "f":
            if cur not in groups:
                groups[cur] = []
                order.append(cur)
            idx = []
            for c in p[1:]:
                k = (c.split("/") + ["", ""])[:3]
                idx.append(tuple(int(x) - 1 if x else None for x in k))
            for i in range(1, len(idx) - 1):  # fan triangulation
                groups[cur] += [idx[0], idx[i + 1], idx[i]]  # Roblox OBJ exports wind inward; flip so outer faces face out

    mtl_path = os.path.join(os.path.dirname(src), mtl_file) if mtl_file else None
    tex_dirs = ([sys.argv[sys.argv.index("--tex-dir") + 1]] if "--tex-dir" in sys.argv else []) + ([os.path.dirname(mtl_path)] if mtl_path else [])
    mats, name = {}, None
    if mtl_path and os.path.exists(mtl_path):
        for line in open(mtl_path):
            p = line.split()
            if p and p[0] == "newmtl":
                name = p[1]
                mats[name] = {"kd": [0.6, 0.6, 0.6], "tex": None}
            elif p and p[0] == "Kd" and name:
                mats[name]["kd"] = [float(x) for x in p[1:4]]
            elif p and p[0] == "map_Kd" and name:
                mats[name]["tex"] = next((os.path.join(d, p[1]) for d in tex_dirs if os.path.exists(os.path.join(d, p[1]))), None)
    ckd = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)] if color else None

    bin_, views, accessors, prims, materials, images, img_index = bytearray(), [], [], [], [], [], {}

    def add_view(data):
        nonlocal bin_
        while len(bin_) % 4:
            bin_ += b"\0"
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data)})
        bin_ += data
        return len(views) - 1

    total, missing = 0, []
    for m in order:
        corners = groups[m]
        info = mats.get(m, {"kd": [0.6, 0.6, 0.6], "tex": None})
        pos, nrm, uv = bytearray(), bytearray(), bytearray()
        for v, t, n in corners:
            pos += struct.pack("<3f", *V[v])
            nrm += struct.pack("<3f", *(VN[n] if n is not None and VN else (0, 1, 0)))
            tt = VT[t] if t is not None and VT else (0, 0)
            uv += struct.pack("<2f", tt[0], 1 - tt[1])  # OBJ v points up, glTF v points down
        n = len(corners)
        mn = [min(V[c[0]][k] for c in corners) for k in range(3)]
        mx = [max(V[c[0]][k] for c in corners) for k in range(3)]
        a0 = len(accessors)
        accessors += [{"bufferView": add_view(pos), "componentType": 5126, "count": n, "type": "VEC3", "min": mn, "max": mx},
                      {"bufferView": add_view(nrm), "componentType": 5126, "count": n, "type": "VEC3"},
                      {"bufferView": add_view(uv), "componentType": 5126, "count": n, "type": "VEC2"}]
        mat = {"pbrMetallicRoughness": {"baseColorFactor": (ckd or info["kd"]) + [1], "metallicFactor": 0, "roughnessFactor": 0.8}}
        if info["tex"]:
            if info["tex"] not in img_index:
                img_index[info["tex"]] = len(images)
                images.append({"bufferView": add_view(open(info["tex"], "rb").read()), "mimeType": "image/png"})
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": img_index[info["tex"]]}
            mat["pbrMetallicRoughness"]["baseColorFactor"] = [1, 1, 1, 1]
        else:
            missing.append(m)
        materials.append(mat)
        prims.append({"attributes": {"POSITION": a0, "NORMAL": a0 + 1, "TEXCOORD_0": a0 + 2}, "material": len(materials) - 1})
        total += n // 3
    while len(bin_) % 4:
        bin_ += b"\0"
    gl = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": prims}], "accessors": accessors, "bufferViews": views,
          "materials": materials, "buffers": [{"byteLength": len(bin_)}]}
    if images:
        gl["images"] = images
        gl["textures"] = [{"source": i} for i in range(len(images))]
    js = json.dumps(gl).encode()
    while len(js) % 4:
        js += b" "
    out = struct.pack("<3I", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
    out += struct.pack("<2I", len(js), 0x4E4F534A) + js + struct.pack("<2I", len(bin_), 0x004E4942) + bin_
    open(dst, "wb").write(out)
    print(f"{dst}: {total} triangles, {len(prims)} parts, {len(images)} textures" + (f", untextured: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
