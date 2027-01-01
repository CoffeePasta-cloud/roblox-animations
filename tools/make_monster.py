"""The dark-hall monster: a giant grinning face that fills the corridor and one long hand, sculpted from signed distance fields and skinned.
Writes assets/creatures/{face,hand}.{json,bin}; src/pbr.js (Creature) loads them.
  face  front +z, centred on x 0 / y 0, about 10.8 wide, 12.6 tall. channels: jaw (0 shut .. 1 wide open), smile
  hand  forearm along +z, fingers along -z from the wrist at the origin, palm facing -x. channels: curl (0 flat .. 1 fist), spread, thumb"""
import json
import os

import sys
import numpy as np
from scipy import ndimage as nd
from skimage import measure

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "creatures"); rng = np.random.default_rng(5)
smin = lambda a, b, k: (lambda h: b * (1 - h) + a * h - k * h * (1 - h))(np.clip(.5 + .5 * (b - a) / k, 0, 1))
smax = lambda a, b, k: -smin(-a, -b, k)
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2   # linear


def ell(P, c, r):
    q = [(P[i] - c[i]) / r[i] for i in range(3)]; k0 = np.sqrt(sum(v * v for v in q)); k1 = np.sqrt(sum((v / r[i]) ** 2 for i, v in enumerate(q))) + 1e-9
    return k0 * (k0 - 1) / k1


def seg(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; L = ab @ ab
    t = np.clip(sum((P[i] - a[i]) * ab[i] for i in range(3)) / L, 0, 1)
    return np.sqrt(sum((P[i] - a[i] - t * ab[i]) ** 2 for i in range(3))) - (ra + (rb - ra) * t)


def grid(lo, hi, h):
    ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]; return ax, np.meshgrid(*ax, indexing="ij")


def fbm(shape, s):
    out = np.zeros(shape)
    for k, a in ((1, 1), (.5, .5), (.25, .25)):
        n = nd.gaussian_filter(rng.normal(size=shape), s * k); out += a * n / n.std()
    return out / 1.3


def mesh(D, ax, h):
    v, f, n, _ = measure.marching_cubes(D, 0, spacing=(h, h, h), gradient_direction="ascent")
    G = [nd.map_coordinates(g, (v / h).T, order=1) for g in np.gradient(D, h)]
    nn = np.stack(G, 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (fn * nn[f[:, 0]]).sum(1).mean() < 0: f = f[:, ::-1]
    return v + [a[0] for a in ax], nn, f


def write(name, parts, bones, channels):
    P, N, C, J, W, I, sub, o = [], [], [], [], [], [], [], 0
    for p in parts:
        sub.append({"name": p["name"], "start": sum(map(len, I)) * 3, "count": len(p["f"]) * 3, "rough": p.get("rough", .6), "emissive": p.get("emissive")})
        P.append(p["v"]); N.append(p["n"]); C.append(p["c"]); I.append(p["f"] + o); o += len(p["v"])
        w = p["w"]; k = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, k, 1)
        if k.shape[1] < 4: z = 4 - k.shape[1]; k = np.pad(k, ((0, 0), (0, z))); ww = np.pad(ww, ((0, 0), (0, z)))
        J.append(k); W.append(ww / ww.sum(1, keepdims=True))
    arr = {"pos": np.concatenate(P).astype("<f4"), "nor": np.concatenate(N).astype("<f4"), "col": np.concatenate(C).astype("<f4"), "joint": np.concatenate(J).astype("<f4"),
           "weight": np.concatenate(W).astype("<f4"), "index": np.concatenate(I).astype("<u4")}
    blob, acc = b"", {}
    for k, a in arr.items(): acc[k] = [len(blob), int(a.size)]; blob += a.tobytes()
    open(os.path.join(OUT, name + ".bin"), "wb").write(blob)
    json.dump({"bin": name + ".bin", "acc": acc, "sub": sub, "bones": bones, "channels": channels}, open(os.path.join(OUT, name + ".json"), "w"))
    print(name, o, "verts", len(arr["index"]), "tris", f"{len(blob) / 1e6:.1f} MB")


# ---------------------------------------------------------------- face
MY = lambda x: -2.55 + .105 * x ** 2 - .0012 * x ** 4               # the grin's centre line
OPEN = lambda x: .58 * np.sqrt(np.clip(1 - (x / 4.15) ** 2, 0, 1)) + .02


def face():
    h = .105; ax, P = grid((-5.7, -6.7, -3.2), (5.7, 6.7, 4.3), h); x, y, z = P; X = np.abs(x); S = (X, y, z)
    d = ell(P, (0, .7, -.9), (5.15, 5.7, 4.2))
    d = smin(d, ell(P, (0, -3.3, -.2), (3.7, 2.9, 3.1)), 1.3)             # jaw and chin
    d = smin(d, ell(P, (0, -5.0, 1.5), (1.5, 1.0, 1.1)), .9)
    d = smin(d, ell(S, (3.15, -.35, 1.55), (1.35, .8, 1.2)), .8)          # cheekbones
    d = smin(d, seg(S, (.55, 2.35, 3.05), (3.7, 2.75, 1.5), .5, .4), .7)   # brow ridge
    d = smax(d, -ell(S, (3.9, -2.2, 2.3), (1.1, 1.7, 1.0)), .8)            # hollow cheeks
    d = smax(d, -ell(S, (4.5, 3.0, 1.6), (.8, 1.5, 1.2)), .8)              # temples
    d = smin(d, seg(P, (0, 1.9, 3.0), (0, -.35, 3.95), .34, .52), .55)     # nose
    for c in (.36,): d = smax(d, -ell(S, (c, -.72, 3.95), (.2, .34, .7)), .12)
    a = .28; ex, ey = X - 1.95, y - 1.05; u, v = ex * np.cos(a) + ey * np.sin(a), -ex * np.sin(a) + ey * np.cos(a)
    sock = ell((u, v, z), (0, 0, 3.1), (1.32, 1.0, 1.9)); d = smax(d, -sock, .28)      # deep eye sockets
    fb = fbm(P[0].shape, 6); r = np.hypot(x * .8, y - 1.05 + .15 * X)
    wr = np.sin(y * 7.5 + .5 * X + 1.2 * fb) * np.exp(-((y - 4.1) / 1.0) ** 2) * (X < 4) * .045      # forehead lines
    rm = np.hypot(X - 4.1, y - MY(4.1)); wr += .06 * np.sin(rm * 9 + fb) * np.exp(-(rm / 1.1) ** 2)   # folds round the mouth corners
    d = d + .05 * fb + wr
    shell = d.copy(); mo = np.abs(y - MY(x)) - OPEN(x); mo = np.maximum(mo * .8, X - 4.2)
    lip = np.exp(-(np.clip(mo, -1, 9) / .28) ** 2) * .10 * (X < 4.4); d = d - lip
    cav = smax(mo, -(z - (-.6)), .3); d = smax(d, -cav, .16)
    d = np.maximum(d, -(z + 2.6))                                         # open at the back (never seen)
    V, N, F = mesh(d, ax, h)
    s = lambda A: nd.map_coordinates(A, ((V - [a[0] for a in ax]) / h).T, order=1)
    vx, vy, vz = V.T; n = s(fb); inm = np.clip(-s(mo) / .12, 0, 1) * np.clip((s(shell) * -1 - .0) / .25, 0, 1); so = np.clip(-s(sock) / .35 + .55, 0, 1)
    nos = np.clip(1 - np.abs(s(ell(S, (.36, -.72, 3.95), (.2, .34, .7)))) / .2, 0, 1)
    c = hexc("#A7A196")[None] * (1 + .10 * n[:, None]); c = c * (1 - .35 * np.clip(s(wr) * -14, 0, 1)[:, None])
    dark = np.exp(-(np.clip(s(sock), 0, 9) / .55) ** 2) * .8; c = c * (1 - dark[:, None]) + hexc("#2A1F24") * dark[:, None]
    lipc = np.exp(-(np.clip(s(mo), 0, 9) / .22) ** 2); c = c * (1 - .75 * lipc[:, None]) + hexc("#3B1518") * .75 * lipc[:, None]
    c = c * (1 - so[:, None]) + hexc("#0B0709") * so[:, None]; c = c * (1 - inm[:, None]) + hexc("#1A0506") * inm[:, None]; c = c * (1 - .9 * nos[:, None])
    # jaw weight: below the grin line, blended at the corners
    low = np.clip((MY(np.clip(vx, -4.15, 4.15)) - vy) / .5 + .5, 0, 1) * np.clip((4.9 - np.abs(vx)) / 1.4, 0, 1) * np.clip((vz + 2.2) / 1.5, 0, 1)
    cheek = np.clip(1 - np.hypot(np.abs(vx) - 4.0, vy + .9) / 1.5, 0, 1) * .25; low = np.maximum(low, cheek * 0 + low)
    parts = [{"name": "skin", "v": V, "n": N, "f": F, "c": np.clip(c, 0, 1), "w": np.stack([1 - low, low], 1), "rough": .5}]
    # teeth: long uneven pegs following the grin, upper on the head, lower on the jaw
    for up in (1, 0):
        TV, TN, TF, TC, o = [], [], [], [], 0
        m = 15 if up else 13
        for i in range(m):
            tx = (i - (m - 1) / 2) * (7.5 / m) + rng.normal(0, .035); k = 1 - (abs(tx) / 4.6) ** 2
            L = (1.0 * k + .28) * rng.uniform(.82, 1.18); w = 3.75 / m * rng.uniform(.86, 1.04)
            zf = 3.05 * np.sqrt(max(.05, 1 - (tx / 5.2) ** 2)) - .15; yr = MY(tx) + (1 if up else -1) * (OPEN(tx) + .24); hh = .05
            ax2, Q = grid((-w - .15, -L - .15, -.45), (w + .15, .35, .45), hh); qy = np.clip(-Q[1] / L, 0, 1)
            t = ell((Q[0] / (1 - .42 * qy ** 1.6), Q[1], Q[2] / (1 - .5 * qy)), (0, -L * .42, 0), (w, L * .62, .3)) + .02 * np.sin(Q[1] * 14 + i)
            v, nn, f = mesh(t, ax2, hh); g = np.clip(-v[:, 1] / L, 0, 1)
            if not up: v, nn, f = v * [1, -1, 1], nn * [1, -1, 1], f[:, ::-1]
            an = -np.arctan2(tx, 5.5) * -1; R = np.array([[np.cos(an), 0, np.sin(an)], [0, 1, 0], [-np.sin(an), 0, np.cos(an)]]); ro = rng.normal(0, .07); R = R @ np.array([[np.cos(ro), -np.sin(ro), 0], [np.sin(ro), np.cos(ro), 0], [0, 0, 1]])
            TV.append(v @ R.T + [tx, yr, zf]); TN.append(nn @ R.T); TF.append(f + o); o += len(v)
            TC.append(hexc("#C9BC93")[None] * (.28 + .72 * g[:, None] ** .7) * rng.uniform(.7, 1))
        v = np.concatenate(TV); w = np.zeros((len(v), 2)); w[:, 0 if up else 1] = 1
        parts.append({"name": "teeth" + "LU"[up], "v": v, "n": np.concatenate(TN), "f": np.concatenate(TF), "c": np.concatenate(TC), "w": w, "rough": .28})
    # eyes: wet black balls with a small burning pupil
    for s_ in (-1, 1):
        for nm, r, c0, off, em in (("ball", .62, "#050405", 0, None), ("pupil", .17, "#FFF3D0", .52, [1.0, .88, .62])):
            a2, Q = grid((-r - .1,) * 3, (r + .1,) * 3, r / 12); v, nn, f = mesh(np.sqrt(sum(q * q for q in Q)) - r, a2, r / 12)
            w = np.zeros((len(v), 2)); w[:, 0] = 1
            parts.append({"name": f"{nm}{'LR'[s_ > 0]}", "v": v + [s_ * 1.92, 1.05, 2.0 + off], "n": nn, "f": f, "c": np.repeat(hexc(c0)[None], len(v), 0), "w": w, "rough": .12, "emissive": em})
    write("face", parts, [{"name": "head", "parent": -1, "pos": [0, 0, 0]}, {"name": "jaw", "parent": 0, "pos": [0, -.9, -1.6]}],
          {"jaw": [[1, "x", .42]]})


# ---------------------------------------------------------------- hand
def hand():
    h = .08; ax, P = grid((-5.9, -2.5, -8.6), (1.5, 2.5, 7.6), h); x, y, z = P
    bones = [{"name": "root", "parent": -1, "pos": [0, 0, 0]}]; world = [[0, 0, 0]]; segs = [(0, (0.15, 0, 9), (0, 0, -2.6))]; fing = [0]
    def bone(nm, par, p): bones.append({"name": nm, "parent": par, "pos": [round(p[i] - world[par][i], 4) for i in range(3)]}); world.append(list(p)); return len(bones) - 1
    d = seg(P, (.1, 0, 9), (.05, 0, .6), 1.05, .72)                       # bony forearm
    for yy in (.34, -.36): d = smin(d, seg(P, (-.25, yy * 1.3, 9), (-.2, yy, .3), .42, .32), .35)     # tendons
    d = smin(d, ell(P, (.1, .45, .25), (.62, .62, .6)), .4)               # wrist knob
    palm = ell(P, (.08, 0, -1.75), (.62, 1.72, 2.0)); d = smin(d, palm, .7)
    d = smin(d, ell(P, (-.35, 1.05, -.9), (.55, .7, 1.1)), .5)             # thumb pad
    nails, NV, NN, NF, NC, NW, no = [], [], [], [], [], [], 0
    chan = {"curl": [], "spread": [], "thumb": []}
    def chain(pts, r, fid, d):
        for k in range(len(pts) - 1):
            d = smin(d, seg(P, pts[k], pts[k + 1], r[k], r[k + 1]), .22)
            d = smin(d, ell(P, pts[k], (r[k] * 1.22,) * 3), .18)           # knuckle
        return d
    F = [((.05, 1.28, -3.15), (2.05, 1.6, 1.35)), ((.05, .44, -3.4), (2.3, 1.8, 1.5)), ((.05, -.42, -3.3), (2.15, 1.7, 1.4)), ((.05, -1.25, -2.95), (1.75, 1.35, 1.2))]
    tips = []
    for i, (b, L) in enumerate(F):
        dy = (1.5 - i) * .05; pts = [b]
        for l in L: pts.append((pts[-1][0], pts[-1][1] + dy * l, pts[-1][2] - l))
        d = smin(d, seg(P, (.1, b[1] * .55, -.7), b, .3, .34), .3)          # metacarpal ridge
        d = chain(pts, (.37, .31, .27, .17), i + 1, d); par = 0
        for k in range(3): par = bone(f"f{i}{k}", par, pts[k]); segs.append((par, pts[k], pts[k + 1])); fing.append(i + 1); chan["curl"].append([par, "y", (1.25, 1.35, .95)[k]]); 
        chan["spread"].append([par - 2, "x", -(1.5 - i) * .22]); tips.append((par, pts[3], np.array([0, dy, -1.0])))
    T = [(-.35, 1.15, -.75), (-2.0, 1.45, -1.45), (-3.65, 1.4, -1.75), (-5.0, 1.25, -1.85)]
    d = chain(T, (.46, .37, .31, .18), 5, d); par = 0
    for k in range(3): par = bone(f"t{k}", par, T[k]); segs.append((par, T[k], T[k + 1])); fing.append(5); chan["thumb"].append([par, "y", -(.15, .75, .75)[k]])
    tips.append((par, T[3], np.array([-1.0, -.1, -.1])))
    fb = fbm(x.shape, 5); d = d + .03 * fb + .018 * np.sin(z * 11 + 1.5 * fb) * (z < .5)
    V, N, Fc = mesh(d, ax, h); n = nd.map_coordinates(fb, ((V - [a[0] for a in ax]) / h).T, order=1)
    def dist(v, a, b): a, b = np.array(a), np.array(b); ab = b - a; t = np.clip((v - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(v - a - t[:, None] * ab, axis=1)
    D = np.stack([dist(V, a, b) for _, a, b in segs], 1); f = np.array(fing); near = np.stack([D[:, f == k].min(1) for k in range(1, 6)], 1).argmin(1) + 1
    W = np.exp(-(D / .42) ** 2 * 1.6) + 1e-9
    W[:, 1:] *= (f[None, 1:] == near[:, None]); pal = np.clip(.5 - (palm_d := np.maximum(np.abs(V[:, 1]) - 1.9, np.abs(V[:, 2] + 1.3) - 1.55)) / .5, 0, 1); W[:, 0] += pal * 2 * (near != 5) + pal * .25 * (near == 5)
    WB = np.zeros((len(V), len(bones)));
    for k, (b, _, _) in enumerate(segs): WB[:, b] += W[:, k]
    arm = bone("arm", 0, (0, 0, .3)); WB = np.pad(WB, ((0, 0), (0, 1))); s = np.clip((V[:, 2] + .5) / 2.2, 0, 1); s = s * s * (3 - 2 * s); WB[:, arm] = WB[:, 0] * s; WB[:, 0] *= 1 - s; chan["wrist"] = [[arm, "x", 1]]   # the forearm bends at the wrist
    tip = np.min([np.linalg.norm(V - np.array(t[1]), axis=1) for t in tips], 0); dk = np.exp(-(tip / 1.3) ** 2)[:, None] * .75
    c = hexc("#9A948A")[None] * (1 + .12 * n[:, None]); c = c * (1 - dk) + hexc("#1C1718") * dk; c = c * np.clip(1.1 - .05 * np.clip(V[:, 2], 0, 9), .5, 1.1)[:, None]
    parts = [{"name": "skin", "v": V, "n": N, "f": Fc, "c": np.clip(c, 0, 1), "w": WB, "rough": .52}]
    for b, p, di in tips:                                                # claws
        di = di / np.linalg.norm(di); L = 1.05; p = np.array(p); q = p - di * .12; e = p + di * L + np.array([-.28, 0, 0] if di[2] < -.5 else [0, 0, -.28]); hh = .035
        a2, Q = grid(np.minimum(q, e) - .3, np.maximum(q, e) + .3, hh); m = (q + e) / 2 - (np.array([-.1, 0, 0]) if di[2] < -.5 else np.array([0, 0, -.1])) * 1.0
        t = smin(seg(Q, q, m, .17, .12), seg(Q, m, e, .12, .012), .05); v, nn, ff = mesh(t, a2, hh); w = np.zeros((len(v), len(bones))); w[:, b] = 1
        NV.append(v); NN.append(nn); NF.append(ff + no); NW.append(w); NC.append(np.repeat(hexc("#15110F")[None], len(v), 0)); no += len(v)
    parts.append({"name": "claws", "v": np.concatenate(NV), "n": np.concatenate(NN), "f": np.concatenate(NF), "c": np.concatenate(NC), "w": np.concatenate(NW), "rough": .22})
    write("hand", parts, bones, chan)


if "hand" not in sys.argv[1:]: face()
if "face" not in sys.argv[1:]: hand()
