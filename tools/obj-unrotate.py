"""Straighten a Roblox OBJ export whose character was turned about the vertical axis (body parts not axis-aligned),
so tools/clothing-bake.py (axis-aligned rays) can bake it. Finds the yaw that minimises the legs' footprint.

python3 tools/obj-unrotate.py in.obj out.obj      (normals are rotated too; the MTL line is kept)
"""
import math
import sys

import numpy as np

src, dst = sys.argv[1], sys.argv[2]
lines = open(src, errors="ignore").read().splitlines()
V, G, g = [], {}, None
for ln in lines:
    s = ln.split()
    if not s:
        continue
    if s[0] == "v":
        V.append([float(x) for x in s[1:4]])
    elif s[0] == "g":
        g = s[1]
    elif s[0] == "f" and g:
        G.setdefault(g, set()).update(int(t.split("/")[0]) - 1 for t in s[1:])
V = np.array(V)
P = V[sorted(G["left_leg"] | G["right_leg"])][:, [0, 2]]
c = P.mean(0)


def area(a):
    ca, sa = math.cos(a), math.sin(a)
    q = (P - c) @ np.array([[ca, -sa], [sa, ca]])
    return np.prod(q.max(0) - q.min(0))


best = min((area(math.radians(d / 10)), d / 10) for d in range(0, 900))[1]
a = math.radians(best)
ca, sa = math.cos(a), math.sin(a)
print(f"yaw correction {best:.1f} deg")
out = []
for ln in lines:
    s = ln.split()
    if s and s[0] in ("v", "vn"):
        x, y, z = (float(t) for t in s[1:4])
        if s[0] == "v":
            x, z = x - c[0], z - c[1]
        x, z = x * ca + z * sa, -x * sa + z * ca
        ln = f"{s[0]} {x:.6f} {y:.6f} {z:.6f}"
    out.append(ln)
open(dst, "w").write("\n".join(out) + "\n")
