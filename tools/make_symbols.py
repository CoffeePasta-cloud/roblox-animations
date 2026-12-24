"""Solid 3D symbols that live in the scene (hearts, Z, ?, sparkle) and an open book, as GLB props.

Run: python3 tools/make_symbols.py  ->  assets/props/{heart,z,question,sparkle,book_open}.glb
Symbols: about 1 stud high, centred on the origin, facing +z; a prop's "scale" is its height. Each has a dark outline (a slightly
bigger shell drawn inside out). book_open: spine up (+y), 1 stud per half, pages facing -z (the reader), covers facing +z.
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

    def grid(self, rows):
        """rows of points (closed rings), triangulated; the winding is fixed afterwards."""
        b, n = len(self.p), len(rows[0])
        for r in rows:
            self.p += [tuple(q) for q in r]
        for a in range(len(rows) - 1):
            for k in range(n):
                q, w = b + a * n + k, b + a * n + (k + 1) % n
                self.i += [(q, w, w + n), (q, w + n, q + n)]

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


def smooth_prim(m, flip=False):
    P, I = np.array(m.p, np.float32), np.array(m.i, np.uint32)
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(c - a, b - a)      # clockwise from outside
    I = I[np.linalg.norm(n, axis=1) > 1e-9]; a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(c - a, b - a)
    N = np.zeros_like(P)
    key = {}; ids = np.array([key.setdefault(tuple(np.round(p, 4)), len(key)) for p in P]); acc = np.zeros((len(key), 3))
    for k in range(3):
        np.add.at(acc, ids[I[:, k]], n)
    N = acc[ids]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return P, (-N if flip else N).astype(np.float32), I[:, ::-1] if flip else I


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


def puffy(outline, depth, grow=0.0):
    """A pillow over a star-shaped outline (counter-clockwise): rings shrink to the middle as they rise, front and back."""
    o = np.array(outline); t = np.roll(o, -1, 0) - np.roll(o, 1, 0); n = np.stack([t[:, 1], -t[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
    o = o + n * grow; m = Mesh(); K = 14; rows = []
    for k in range(-K, K + 1):
        a = k / K * math.pi / 2; s, z = max(math.cos(a), 1e-4) ** 0.8, (depth + grow) * math.sin(a)
        rows.append([(x * s, y * s, z) for x, y in o])
    m.grid(rows)
    return m


def tube(paths, r, flat=0.8):
    """Round tubes with ball ends along polylines in the xy plane."""
    m = Mesh(); n = 20
    for path in paths:
        q = [np.array(p, float) for p in path]
        for a, b in zip(q[:-1], q[1:]) if len(q) > 1 else [(q[0], q[0])]:
            d = b - a; L = np.linalg.norm(d); d = d / L if L else np.array([0.0, 1.0]); s = np.array([-d[1], d[0]]); rows = []
            for c, lo, hi in ((a, -90, 0), (b, 0, 90)):
                for g in np.linspace(math.radians(lo), math.radians(hi), 7):
                    rr, h = max(r * math.cos(g), 1e-4), r * math.sin(g)
                    rows.append([(*(c + d * h + s * rr * math.cos(f)), rr * math.sin(f) * flat) for f in np.linspace(0, 2 * math.pi, n, endpoint=False)])
            m.grid(rows)
    return m


def outward(m):
    """Make every triangle clockwise from outside (parts are convex or star-shaped rings, all built the same way round)."""
    P, I = np.array(m.p), np.array(m.i); a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
    vol = np.einsum("ij,ij->i", a, np.cross(c, b)).sum()
    if vol < 0:
        m.i = [t[::-1] for t in m.i]
    return m


def symbol(name, make, color, edge="#1B1B22", w=0.045):
    write(name, [(*smooth_prim(outward(make(0.0))), color), (*smooth_prim(outward(make(w)), flip=True), edge)])


T = np.linspace(0, 2 * math.pi, 96, endpoint=False)
hx, hy = 16 * np.sin(T) ** 3, 13 * np.cos(T) - 5 * np.cos(2 * T) - 2 * np.cos(3 * T) - np.cos(4 * T)
heart = np.stack([hx / 31, (hy + 2.4) / 31], 1)[::-1]
star = [(0.4 * (abs(math.cos(a)) ** 3.2) * math.copysign(1, math.cos(a)), 0.5 * (abs(math.sin(a)) ** 3.2) * math.copysign(1, math.sin(a))) for a in T]
if __name__ == "__main__":
    symbol("heart", lambda g: puffy(heart, 0.2, g), "#F0304E", "#7A0F22", 0.03)
    write("sparkle", [(*smooth_prim(outward(puffy(star, 0.1))), "#FFE98A")])
    symbol("z", lambda g: tube([[(-0.3, 0.38), (0.3, 0.38), (-0.3, -0.38), (0.3, -0.38)]], 0.115 + g), "#FFFFFF", "#23324F", 0.045)
    arc = [(0.27 * math.cos(a), 0.2 + 0.25 * math.sin(a)) for a in np.linspace(math.radians(170), math.radians(-50), 14)]
    symbol("question", lambda g: tube([arc + [(0.0, -0.1), (0.0, -0.17)], [(0.0, -0.41)]], 0.1 + g), "#FFFFFF", "#1B1B22", 0.045)
    cover, pages, gold = Mesh(), Mesh(), Mesh()
    for s in (-1, 1):                       # two halves, opened to a wide V towards the reader
        a = s * 0.32; mid = lambda d, off: (s * d * math.cos(a), 0, -d * abs(math.sin(a)) + off)
        cover.box((1.06, 1.5, 0.06), mid(0.53, 0.0), a); pages.box((0.98, 1.38, 0.1), mid(0.5, -0.09), a)
        gold.box((0.6, 0.07, 0.03), (mid(0.55, 0.035)[0], 0.32, mid(0.55, 0.035)[2]), a); gold.box((0.6, 0.07, 0.03), (mid(0.55, 0.035)[0], -0.42, mid(0.55, 0.035)[2]), a)
    cover.box((0.14, 1.5, 0.08), (0, 0, 0.02))
    write("book_open", [(*flat_prim(cover), "#2F5D9E"), (*flat_prim(pages), "#F6EFDD"), (*flat_prim(gold), "#E8C15A")])
