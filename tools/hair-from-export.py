"""Cut one accessory (hair, hat) out of a Roblox avatar OBJ export and fit it to the engine's head.

python3 tools/hair-from-export.py <export.obj> <group> <texture.png> <out.glb> [--rot DEG]
The export's own "head" group (when present) gives the fit: the accessory keeps its place relative to that head,
and the script prints the ACCESSORIES preset (top, offset) for src/engine.js. --rot turns it about the vertical axis
first (degrees, applied before the engine's own rotY) for exports whose head does not face -z.
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

src, group, tex, out = sys.argv[1:5]
rot = math.radians(float(sys.argv[sys.argv.index("--rot") + 1])) if "--rot" in sys.argv else 0.0
lines = open(src, errors="ignore").read().splitlines()
V, cur, keep, heads = [], None, [], set()
for ln in lines:
    s = ln.split()
    if not s:
        continue
    if s[0] == "v":
        V.append([float(x) for x in s[1:4]])
    elif s[0] == "g":
        cur = " ".join(s[1:])
    elif s[0] == "f":
        if cur == group:
            keep.append(ln)
        if cur == "head":
            heads.update(int(t.split("/")[0]) - 1 for t in s[1:])
V = np.array(V)
idx = sorted({int(t.split("/")[0]) - 1 for f in keep for t in f.split()[1:]})
H = V[sorted(heads)] if heads else None
c = (H.min(0) + H.max(0)) / 2 if H is not None else (V[idx].min(0) + V[idx].max(0)) / 2
ca, sa = math.cos(rot), math.sin(rot)
body = []
for ln in lines:
    s = ln.split()
    if s and s[0] in ("v", "vn"):
        x, y, z = (float(t) for t in s[1:4])
        if s[0] == "v":
            x, y, z = x - c[0], y - c[1], z - c[2]
        x, z = x * ca + z * sa, -x * sa + z * ca
        body.append(f"{s[0]} {x:.6f} {y:.6f} {z:.6f}")
    elif s and s[0] in ("vt",):
        body.append(ln)
tmp = tempfile.mkdtemp()
open(os.path.join(tmp, "a.mtl"), "w").write(f"newmtl m\nKd 1 1 1\nmap_Kd {os.path.basename(tex)}\n")
os.symlink(os.path.abspath(tex), os.path.join(tmp, os.path.basename(tex)))
open(os.path.join(tmp, "a.obj"), "w").write("mtllib a.mtl\n" + "\n".join(body) + "\ng part\nusemtl m\n" + "\n".join(keep) + "\n")
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "obj-to-glb.py"), os.path.join(tmp, "a.obj"), out], check=True)
# fit: engine head centre (0, 4.5, 0), top 5.1; the engine centres the model's x/z box on the joint and puts its top at "top".
P = V[idx] - c
P[:, 0], P[:, 2] = P[:, 0] * ca + P[:, 2] * sa, -P[:, 0] * sa + P[:, 2] * ca
mn, mx = P.min(0), P.max(0)
cx, cz = (mn[0] + mx[0]) / 2, (mn[2] + mx[2]) / 2
# preset uses rotY: PI (Roblox faces -z, the engine +z): x and z flip
print(f"preset: top {4.5 + mx[1]:.3f}, offset [{-cx:.3f}, 0, {-cz:.3f}], rotY: Math.PI   (size {np.round(mx - mn, 3).tolist()})")
