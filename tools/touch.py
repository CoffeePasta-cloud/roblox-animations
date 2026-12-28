"""Body part against body part: python tools/touch.py shorts/<name> [--from S] [--to S] [--min 0.12] [--a dad --b mom] [--self]
Reads the baked rigs in script.json and prints when a part of one character is inside a part of another (box against box, depth in studs). --self: also a character's own arms against its head and torso."""
import argparse
import itertools
import json
import os

import numpy as np
from scipy.spatial.transform import Rotation as R

SH, HIP, ROOT, NECK = {"l": [1.5, 3.65, 0], "r": [-1.5, 3.65, 0]}, {"l": [0.5, 2.0, 0], "r": [-0.5, 2.0, 0]}, np.array([0, 3.0, 0]), np.array([0, 4.0, 0])


def boxes(rig, scale=1.0):
    """{part: (centre Nx3, axes Nx3x3, half sizes)} in the world, for every baked frame."""
    v = np.array(rig["v"]).reshape(-1, 41); o = v[:, :3]; B = R.from_euler("y", v[:, 3:4]); Q = B * R.from_quat(v[:, 4:8]); T = o + B.apply(np.outer(v[:, 8] + 3.0, [0, 1.0, 0])); out = {}
    put = lambda n, piv, sh, q, c, h: out.__setitem__(n, (T + Q.apply(np.array(piv) - ROOT + sh) + (Q * q).apply(np.tile(np.array(c, float), (len(v), 1))), (Q * q).as_matrix(), np.array(h)))
    I = R.identity(len(v)); z = np.zeros((len(v), 3)); put("torso", ROOT, z, I, [0, 0, 0], [0.95, 0.98, 0.48]); put("head", NECK, z, R.from_quat(v[:, 9:13]), [0, 0.6, 0], [0.55, 0.55, 0.55])
    for s, a, l in (("l", 13, 27), ("r", 20, 34)):
        put(s + " arm", SH[s], v[:, a:a + 3], R.from_quat(v[:, a + 3:a + 7]), [0, -0.65, 0], [0.48, 0.98, 0.48]); put(s + " leg", HIP[s], v[:, l:l + 3], R.from_quat(v[:, l + 3:l + 7]), [0, -1.0, 0], [0.48, 0.98, 0.48])
    return out


def depth(A, B):
    """How far two boxes are inside each other, per frame (separating axes; <= 0: apart)."""
    (ca, ra, ha), (cb, rb, hb) = A, B; d = cb - ca; ax = [ra[:, :, i] for i in range(3)] + [rb[:, :, i] for i in range(3)]
    ax += [np.cross(ra[:, :, i], rb[:, :, j]) for i in range(3) for j in range(3)]; best = np.full(len(d), 9.0)
    for n in ax:
        L = np.linalg.norm(n, axis=1); ok = L > 1e-3; n = n / np.maximum(L, 1e-3)[:, None]
        s = np.abs(np.einsum("ni,nij->nj", n, ra)) @ ha + np.abs(np.einsum("ni,nij->nj", n, rb)) @ hb - np.abs((n * d).sum(1)); best = np.where(ok, np.minimum(best, s), best)
    return best


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--from", dest="t0", type=float, default=0); ap.add_argument("--to", type=float, default=1e9); ap.add_argument("--min", type=float, default=0.12); ap.add_argument("--self", dest="own", action="store_true")
    g = ap.parse_args(); S = json.load(open(os.path.join(g.dir, "script.json"))); W = {}
    for k, c in S["characters"].items():
        if "rig" in c:
            W[k] = (boxes(c["rig"]), c["rig"]["fps"], c["rig"]["t0"])
    pairs = [(a, p, b, q) for a, b in itertools.combinations(W, 2) for p in W[a][0] for q in W[b][0]]
    if g.own:
        pairs += [(a, s + " arm", a, q) for a in W for s in "lr" for q in ("head", "torso", "l leg", "r leg")] + [(a, "l arm", a, "r arm") for a in W]
    n = 0
    for a, p, b, q in pairs:
        fps, t0 = W[a][1:]; e = depth(W[a][0][p], W[b][0][q]); t = t0 + np.arange(len(e)) / fps; hit = (e > g.min) & (t >= g.t0) & (t < g.to); i = 0
        while i < len(hit):
            if hit[i]:
                j = i
                while j < len(hit) and hit[j]:
                    j += 1
                m = i + int(e[i:j].argmax()); print(f"{t[i]:6.2f}-{t[j - 1]:5.2f}s  max {e[m]:.2f} @{t[m]:.2f}  {a} {p} in {b} {q}"); n += 1; i = j
            else:
                i += 1
    print(f"[touch] {n} overlap(s) deeper than {g.min}")
