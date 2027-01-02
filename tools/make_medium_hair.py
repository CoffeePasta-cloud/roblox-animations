"""assets/accessories/medium_hair.glb: the user's long brown hair (long_brown_hair.glb) in black, shortened to the shoulder blades; the front, which frames the face, stays as it is.
python3 tools/make_medium_hair.py [bed]   (bed: medium_hair_bed.glb, without the lock over her left shoulder, for leaning on that arm)"""
import json
import os
import struct
import sys

import numpy as np

BED = "bed" in sys.argv[1:]
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/accessories")
TOP, CUT, TIP, DZ = 5.55, 4.05, 3.0, -.25                            # character heights: crown, where the shortening starts, the ends; DZ: the long hair's own offset in the engine
b = open(f"{A}/long_brown_hair.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); d = bytearray(b[20 + n + 8:]); c = j["accessors"][0]["count"]; WISP = .7
P = np.frombuffer(d, "<f4", c * 3, 0).reshape(-1, 3).astype(float); uv = bytes(d[j["bufferViews"][2]["byteOffset"]:][:c * 8])
key = np.unique(np.round(P, 3), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3)                                      # loose wisps go: pieces of few, thin triangles
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
E = np.concatenate([key[:, :2], key[:, 1:]]); lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(key.max() + 1,) * 2), directed=False)[1][key[:, 0]]
T0 = P.reshape(-1, 3, 3); area = np.linalg.norm(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]), axis=1) / 2; A_ = np.bincount(lab, area); mid = (P.min(0) + P.max(0)) / 2; top = P[:, 1].max()
C0 = (T0.mean(1) - mid) * [1, 1, 1]; from scipy.spatial import cKDTree
lone = cKDTree(C0).query(C0 * [-1, 1, 1])[0] > .035; lone &= C0[:, 1] + mid[1] - top + TOP > 4.1                          # the one strand that hangs over her left eye has no twin on the other side
e = np.linalg.norm(T0 - np.roll(T0, 1, axis=1), axis=2); thin = (2 * area / e.max(1) < .055) & (e.max(1) < .30)               # the little curls at the ends: tubes of thin triangles
nb = cKDTree(C0); loc = np.array([thin[q].mean() for q in nb.query_ball_point(C0, .09)]); curl = thin & (loc > .8) & (C0[:, 1] + mid[1] - top + TOP < 3.6) & (np.abs(C0[:, 0]) > .75)
print("lone strand", lone.sum(), "curls", curl.sum()); gone = lone | curl
print("pieces", [(round(float(a), 2), int(n)) for a, n in zip(A_, np.bincount(lab))]); keep = np.repeat((A_[lab] > WISP) & ~gone, 3); uv = b"".join(uv[i * 8:i * 8 + 8] for i in np.flatnonzero(keep)); P = P[keep]
# character space: x to the left, y up, z forward; head 4 .. 5.13, its sides at 0.6
x, y, z = -(P[:, 0] - mid[0]), P[:, 1] - top + TOP, -(P[:, 2] - mid[2]) + DZ; lo = y.min(); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
v = 1 - (1 - np.clip((CUT - y) / (CUT - lo), 0, 1)) ** 1.15; y = np.where(v > 0, CUT - (CUT - TIP) * v, y)
q = ss(4.0, 3.0, y); x = np.sign(x) * np.minimum(np.abs(x) * (1 - .10 * q), 1.0); z = np.where(z < -.5, z + .06 * np.sin(np.pi * q), z)                                                 # the ends a little narrower


def lock(pts, w, t, n=14, m=10):
    """a strand: an almond-shaped tube along a smooth curve through pts, pointed at the end; w, t = half width, half thickness"""
    from scipy.interpolate import CubicSpline
    p = np.array(pts, float); u = np.linspace(0, 1, n); c_ = CubicSpline(np.linspace(0, 1, len(p)), p)(u); d_ = np.gradient(c_, axis=0); d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
    o = c_ * [1, 0, 1]; o /= np.linalg.norm(o, axis=1, keepdims=True); sd = np.cross(d_, o); sd /= np.linalg.norm(sd, axis=1, keepdims=True); o = np.cross(sd, d_)
    k = (.55 + .45 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** .7) * (1 - ss(.55, 1, u) * .97); g = np.arange(m) / m * 2 * np.pi; R = c_[:, None] + sd[:, None] * (np.cos(g)[None, :, None] * (w * k)[:, None, None]) + o[:, None] * (np.sin(g)[None, :, None] * (t * k)[:, None, None])
    F = [];
    for i in range(n - 1):
        for h in range(m): q0, q1, q2, q3 = R[i, h], R[i, (h + 1) % m], R[i + 1, (h + 1) % m], R[i + 1, h]; F += [q0, q1, q2, q0, q2, q3]
    F = np.array(F); T_ = F.reshape(-1, 3, 3); mm = np.repeat(c_[:-1], m * 2, 0); nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])
    return F if (nn * (T_.mean(1) - mm)).sum() > 0 else F.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)


# the length has to show from the front as well: locks that come out from under the side hair and fall over the front of each shoulder
L = []
for e_ in ((-1,) if BED else (1, -1)):
    for pts, w, t in (([[.56, 4.72, -.04], [.67, 4.42, .28], [.70, 4.12, .64], [.69, 3.72, .77], [.68, 3.35, .78], [.60, 2.98, .74]], .23, .12),
                      ([[.58, 4.66, -.16], [.71, 4.40, .18], [.81, 4.15, .60], [.84, 3.78, .75], [.82, 3.45, .76], [.78, 3.16, .74]], .19, .11),
                      ([[.54, 4.62, .08], [.64, 4.38, .36], [.62, 4.10, .67], [.60, 3.78, .78], [.55, 3.50, .78], [.47, 3.22, .76]], .14, .09)):
        L.append(lock([[a_ * e_, b_ + (.05 if e_ < 0 else 0), c__] for a_, b_, c__ in pts], w, t))
L = np.concatenate(L); x, y, z = (np.concatenate([a_, L[:, i]]) for i, a_ in enumerate((x, y, z))); n_old = len(keep.nonzero()[0]); uv += bytes(8 * len(L))
Q = np.column_stack([mid[0] - x, y - TOP + top, mid[2] - (z - DZ)]); c = len(Q)
T = Q.reshape(-1, 3, 3); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N0 = np.frombuffer(d, "<f4", len(keep) * 3, len(keep) * 12).reshape(-1, 3)[keep]
k0 = n_old // 3; sg = np.sign((fn[:k0] * N0.reshape(-1, 3, 3).mean(1)).sum()); print('winding', sg); fn[:k0] *= sg
key = np.unique(np.round(Q, 3), axis=0, return_inverse=True)[1].ravel(); F = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9); N = np.zeros_like(Q)   # smooth normals, kept sharp over 50 degrees
by = {}
for i, q in enumerate(key): by.setdefault(q, []).append(i)
for L in by.values():
    f = np.array(L) // 3; G = F[f] @ F[f].T > .64; w = fn[f]
    N[L] = G.astype(float) @ w
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
mid2 = (Q.min(0) + Q.max(0)) / 2; print("offset z for the engine:", round(DZ - float(mid2[2] - mid[2]), 3), "x", round(-float(mid2[0] - mid[0]), 3), "| top", round(float(Q[:, 1].max() - top + TOP), 3), "height", np.ptp(Q[:, 1]).round(3))
j["accessors"][0].update(min=Q.min(0).tolist(), max=Q.max(0).tolist()); j["materials"][0]["pbrMetallicRoughness"] = {"baseColorFactor": [.042, .038, .048, 1], "metallicFactor": 0, "roughnessFactor": .5}
for a in j["accessors"]: a["count"] = c
for i, (o, l) in enumerate(((0, c * 12), (c * 12, c * 12), (c * 24, c * 8))): j["bufferViews"][i].update(byteOffset=o, byteLength=l)
j["buffers"][0]["byteLength"] = c * 32
out = Q.astype("<f4").tobytes() + N.astype("<f4").tobytes() + uv; js = json.dumps(j).encode(); js += b" " * (-len(js) % 4)
open(f"{A}/medium_hair{'_bed' if BED else ''}.glb", "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(out), 0x004E4942) + out)
