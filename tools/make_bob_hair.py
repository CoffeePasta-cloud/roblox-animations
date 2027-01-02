"""assets/accessories/bob_hair.glb: the user's long hair (black_hair.glb) cut to a chin-length bob. Everything below the ears is drawn up, the ends turn in, the back is rounded.
python3 tools/make_bob_hair.py"""
import json
import os
import struct

import numpy as np

A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/accessories")
TOP, EAR, TIP = 5.55, 4.62, 3.98                                      # character heights: crown, where the cut starts, the ends
b = open(f"{A}/black_hair.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); d = bytearray(b[20 + n + 8:]); c = j["accessors"][0]["count"]; WISP = .7
P = np.frombuffer(d, "<f4", c * 3, 0).reshape(-1, 3).astype(float); uv = bytes(d[j["bufferViews"][2]["byteOffset"]:][:c * 8])
key = np.unique(np.round(P, 3), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3)                                      # loose wisps go: pieces of few, thin triangles
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
E = np.concatenate([key[:, :2], key[:, 1:]]); lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(key.max() + 1,) * 2), directed=False)[1][key[:, 0]]
T0 = P.reshape(-1, 3, 3); area = np.linalg.norm(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]), axis=1) / 2; A_ = np.bincount(lab, area); mid = (P.min(0) + P.max(0)) / 2; top = P[:, 1].max()
print("pieces", [(round(float(a), 2), int(n)) for a, n in zip(A_, np.bincount(lab))]); keep = np.repeat(A_[lab] > WISP, 3); uv = b"".join(uv[i * 8:i * 8 + 8] for i in np.flatnonzero(keep)); P = P[keep]
# character space: x to the left, y up, z forward; head 4 .. 5.13, its sides at 0.6
x, y, z = -(P[:, 0] - mid[0]), P[:, 1] - top + TOP, -(P[:, 2] - mid[2]) - .2; lo = y.min(); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
v = 1 - (1 - np.clip((EAR - y) / (EAR - lo), 0, 1)) ** 1.25; y = np.where(v > 0, EAR - (EAR - TIP) * v, y)
f = ss(5.12, 4.66, y); z = np.where(z > -.1, -.1 + (z + .1) * (1 - .56 * f), z)                                            # the front edge is drawn back to beside the cheeks
q = ss(4.75, 3.95, y); z = np.where(z < -.1, np.maximum(-.1 + (z + .1) * (1 - .22 * q), -.92 + .22 * q), z)                 # the nape lies close
x = np.sign(x) * np.minimum(np.abs(x) * (1 + .05 * np.sin(np.pi * np.clip(q, 0, 1))), .86 - .12 * ss(4.3, 3.9, y)); y = y + .10 * ss(-.5, .3, z) * q * 0
Q = np.column_stack([mid[0] - x, y - TOP + top, mid[2] - (z + .2)]); c = len(Q)
T = Q.reshape(-1, 3, 3); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N0 = np.frombuffer(d, "<f4", len(keep) * 3, len(keep) * 12).reshape(-1, 3)[keep]
if (fn * N0.reshape(-1, 3, 3).mean(1)).sum() < 0: fn = -fn
key = np.unique(np.round(Q, 3), axis=0, return_inverse=True)[1].ravel(); F = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9); N = np.zeros_like(Q)   # smooth normals, kept sharp over 50 degrees
by = {}
for i, q in enumerate(key): by.setdefault(q, []).append(i)
for L in by.values():
    f = np.array(L) // 3; G = F[f] @ F[f].T > .64; w = fn[f]
    N[L] = G.astype(float) @ w
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
mid2 = (Q.min(0) + Q.max(0)) / 2; print("offset z for the engine:", round(-.2 - float(mid2[2] - mid[2]), 3), "x", round(-float(mid2[0] - mid[0]), 3), "| top", round(float(Q[:, 1].max() - top + TOP), 3), "height", np.ptp(Q[:, 1]).round(3))
j["accessors"][0].update(min=Q.min(0).tolist(), max=Q.max(0).tolist()); j["materials"][0]["pbrMetallicRoughness"] = {"baseColorFactor": [.030, .027, .034, 1], "metallicFactor": 0, "roughnessFactor": .5}
for a in j["accessors"]: a["count"] = c
for i, (o, l) in enumerate(((0, c * 12), (c * 12, c * 12), (c * 24, c * 8))): j["bufferViews"][i].update(byteOffset=o, byteLength=l)
j["buffers"][0]["byteLength"] = c * 32
out = Q.astype("<f4").tobytes() + N.astype("<f4").tobytes() + uv; js = json.dumps(j).encode(); js += b" " * (-len(js) % 4)
open(f"{A}/bob_hair.glb", "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(out), 0x004E4942) + out)
