"""The user's Ao Oni (a Roblox R6 export, assets/creatures/src/ao_oni.obj + assets/creatures/ao_oni.png) -> a jointed creature for script "creatures".
    python3 tools/make_ao_oni.py      writes assets/creatures/ao_oni.{json,bin}
Feet at y 0, facing +z, 6.7 studs tall at scale 1. Channels (radians): lArmP/R/T, rArmP/R/T (forward pitch, outward roll, twist), lLegP, rLegP, headP/Y/R, lean, twist, roll."""
import json, os
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "creatures")
V, T, N, G, g = [], [], [], {}, None
for l in open(os.path.join(D, "src", "ao_oni.obj")):
    p = l.split()
    if not p: continue
    if p[0] == "v": V.append([float(x) for x in p[1:4]])
    elif p[0] == "vt": T.append([float(x) for x in p[1:3]])
    elif p[0] == "vn": N.append([float(x) for x in p[1:4]])
    elif p[0] == "g": g = p[1]
    elif p[0] == "f":
        q = [[int(x) - 1 for x in c.split("/")] for c in p[1:]]
        for k in range(1, len(q) - 1): G.setdefault(g, []).append([q[0], q[k], q[k + 1]])
V, T, N = np.array(V), np.array(T), np.array(N)
hf = np.array([c for t in G["head"] for c in t]); uv = T[hf[:, 1]]; on = (uv[:, 0] > .90) & (uv[:, 1] > .78)          # the drawn face: top right of the picture
ids = lambda k: np.unique(np.array(G[k])[:, :, 0]); tor = V[ids("torso")]; c = (tor.min(0) + tor.max(0)) / 2; y0 = V[ids("left_leg")][:, 1].min()
front = np.sign(N[hf[on, 2]][:, 2].mean()); print("drawn face points to z", N[hf[on, 2]].mean(0).round(2))
V = (V - [c[0], y0, c[2]]) * [front, 1, front]; N = N * [front, 1, front]                                              # turn it to face +z
cx = {k: V[ids(k)].mean(0)[0] for k in G}; L = lambda a, b: a if cx[a] > cx[b] else b                                 # facing +z its left is +x
la = L("left_arm", "right_arm"); ra = "right_arm" if la == "left_arm" else "left_arm"; ll = L("left_leg", "right_leg"); rl = "right_leg" if ll == "left_leg" else "left_leg"
hb = V[ids("head")][:, 1].min()
J = [("root", -1, (0, 2, 0)), ("torso", 0, (0, 2, 0)), ("head", 1, (0, hb + .15, 0)), ("larm", 1, (1.5, 3.65, 0)), ("rarm", 1, (-1.5, 3.65, 0)), ("lleg", 0, (.5, 2, 0)), ("rleg", 0, (-.5, 2, 0))]
pos = {n: np.array(p, float) for n, _, p in J}; pos["root"] = np.zeros(3); names = [n for n, _, _ in J]
bones = [{"name": n, "parent": p, "pos": (pos[n] - (pos[names[p]] if p >= 0 else 0)).round(4).tolist()} for n, p, _ in J]
P, Nn, UV, Jt, I = [], [], [], [], []
for part, b in (("torso", "torso"), ("head", "head"), (la, "larm"), (ra, "rarm"), (ll, "lleg"), (rl, "rleg")):
    for t in G[part]:
        a = V[[x[0] for x in t]]; n = N[[x[2] for x in t]]; gn = np.cross(a[1] - a[0], a[2] - a[0])
        if gn @ n.sum(0) < 0: t = [t[0], t[2], t[1]]                                                                # one winding: counter-clockwise seen from outside
        for x in t: I.append(len(P)); P.append(V[x[0]]); Nn.append(N[x[2]]); UV.append(T[x[1]]); Jt.append([names.index(b), 0, 0, 0])
A = {"pos": np.float32(P), "nor": np.float32(Nn), "col": np.ones((len(P), 3), np.float32), "uv": np.float32(UV), "joint": np.float32(Jt), "weight": np.float32([[1, 0, 0, 0]] * len(P)), "index": np.uint32(I)}
out, acc = b"", {}
for k, a in A.items(): acc[k] = [len(out), int(a.size)]; out += a.tobytes()
ch = {"lArmP": [[3, "x", -1]], "rArmP": [[4, "x", -1]], "lArmR": [[3, "z", 1]], "rArmR": [[4, "z", -1]], "lArmT": [[3, "y", 1]], "rArmT": [[4, "y", -1]], "lLegP": [[5, "x", -1]], "rLegP": [[6, "x", -1]], "headP": [[2, "x", 1]], "headY": [[2, "y", 1]], "headR": [[2, "z", 1]], "lean": [[1, "x", 1]], "twist": [[1, "y", 1]], "roll": [[1, "z", 1]]}
open(os.path.join(D, "ao_oni.bin"), "wb").write(out)
json.dump({"bin": "ao_oni.bin", "tex": "ao_oni.png", "acc": acc, "sub": [{"name": "body", "start": 0, "count": len(I), "rough": .55, "emissive": None}], "bones": bones, "channels": ch}, open(os.path.join(D, "ao_oni.json"), "w"))
print(len(I) // 3, "tris, height", np.array(P)[:, 1].max().round(2), {k: round(float(v), 2) for k, v in cx.items()})
