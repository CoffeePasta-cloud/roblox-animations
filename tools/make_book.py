"""An open book as a GLB prop (held by one hand, see sillRead). Run: python3 tools/make_book.py -> assets/props/book_open.glb
Spine up (+y), 1 stud per half, pages facing -z (the reader), covers facing +z.
"""
import json
import math
import os
import struct

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "props")


class Mesh:
    def __init__(self):
        self.p, self.i = [], []

    def box(self, size, at, rot=0.0):
        x, y, z = (v / 2 for v in size); c, s = math.cos(rot), math.sin(rot)
        V = lambda a, b, d: (at[0] + a * x * c + d * z * s, at[1] + b * y, at[2] - a * x * s + d * z * c)
        for ax in range(3):
            for sg in (-1, 1):
                u, w = (ax + 1) % 3, (ax + 2) % 3; q = []
                for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    t = [0, 0, 0]; t[ax], t[u], t[w] = sg, e, f; q.append(V(*t))
                b = len(self.p); self.p += q
                self.i += [(b, b + 2, b + 1), (b, b + 3, b + 2)] if sg > 0 else [(b, b + 1, b + 2), (b, b + 2, b + 3)]


def flat_prim(m):
    P, I = np.array(m.p, np.float32), np.array(m.i, np.uint32); N = np.zeros_like(P)
    for t in I:
        n = np.cross(P[t[2]] - P[t[0]], P[t[1]] - P[t[0]]); N[t] = n / max(np.linalg.norm(n), 1e-9)
    return P, N, I


def write(name, prims):
    """prims: [(P, N, I, "#RRGGBB")]"""
    bin_, views, accs, pr, mats = b"", [], [], [], []
    def add(arr, target, comp, typ, **kw):
        nonlocal bin_
        d = arr.tobytes(); views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(d), "target": target}); bin_ += d + b"\0" * (-len(d) % 4)
        accs.append({"bufferView": len(views) - 1, "componentType": comp, "count": arr.size if typ == "SCALAR" else len(arr), "type": typ, **kw}); return len(accs) - 1
    for P, N, I, col in prims:
        a = {"POSITION": add(P, 34962, 5126, "VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), "NORMAL": add(N, 34962, 5126, "VEC3")}
        mats.append({"pbrMetallicRoughness": {"baseColorFactor": [int(col[k:k + 2], 16) / 255 for k in (1, 3, 5)] + [1]}})
        pr.append({"attributes": a, "indices": add(I.astype(np.uint32).ravel().copy(), 34963, 5125, "SCALAR"), "material": len(mats) - 1})
    js = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": pr}], "materials": mats,
                     "buffers": [{"byteLength": len(bin_)}], "bufferViews": views, "accessors": accs}).encode(); js += b" " * (-len(js) % 4)
    with open(os.path.join(OUT, name + ".glb"), "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    print(name, sum(len(p[2]) for p in prims), "triangles")


if __name__ == "__main__":
    cover, pages, gold = Mesh(), Mesh(), Mesh()
    for s in (-1, 1):                       # two halves, opened to a wide V towards the reader
        a = s * 0.32; mid = lambda d, off: (s * d * math.cos(a), 0, -d * abs(math.sin(a)) + off)
        cover.box((1.06, 1.5, 0.06), mid(0.53, 0.0), a); pages.box((0.98, 1.38, 0.1), mid(0.5, -0.09), a)
        gold.box((0.6, 0.07, 0.03), (mid(0.55, 0.035)[0], 0.32, mid(0.55, 0.035)[2]), a); gold.box((0.6, 0.07, 0.03), (mid(0.55, 0.035)[0], -0.42, mid(0.55, 0.035)[2]), a)
    cover.box((0.14, 1.5, 0.08), (0, 0, 0.02))
    write("book_open", [(*flat_prim(cover), "#2F5D9E"), (*flat_prim(pages), "#F6EFDD"), (*flat_prim(gold), "#E8C15A")])
