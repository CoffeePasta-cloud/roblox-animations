"""Bake a Roblox character OBJ export (R6, textured) into a clothing atlas for the engine.

python3 tools/clothing-bake.py <character.obj> <texture.png> <out.png> [--front +z|-z|+x|-x] [--skin "#EAB892"] [--tol 30]

For each body part (torso, larm, rarm, lleg, rleg) and each of its 6 faces, rays are cast from just outside
the face into the OBJ part and the texture is sampled where they hit, so any UV layout works.
Atlas: 864 x 720, one row of 144 px per part (torso, larm, rarm, lleg, rleg), one 144 px slot per face (8 px gutter) in the
order -x, +x, -y, +y, -z, +z (engine frame: +y up, +z front, +x = the character's left). Inside a slot the face
fills (2*h[u]*64) x (2*h[v]*64) px starting 8 px in from the slot's top-left, u = the first in-plane axis of roundedBox (x face: y, z;
y face: z, x; z face: x, y), pixel x along u, pixel y along v.
Skin-coloured pixels become transparent: the character's own part colours show through (skin is not changed).
The head is not baked (the engine keeps its own head and face).
"""
import argparse
import numpy as np
from PIL import Image

PX = 64            # pixels per stud
INSET = 0.06       # studs kept clear of each face edge when sampling
SLOT = 144          # tile slot; the face sits GUT px in, and the gutter repeats its edge so filtering never mixes tiles
GUT = 8
PARTS = ["torso", "larm", "rarm", "lleg", "rleg"]
AXES = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]   # (normal axis, u, v), as in roundedBox


def load_obj(path):
    V, VT, G, g = [], [], {}, None
    for line in open(path):
        s = line.split()
        if not s:
            continue
        if s[0] == "v":
            V.append([float(x) for x in s[1:4]])
        elif s[0] == "vt":
            VT.append([float(x) for x in s[1:3]])
        elif s[0] == "g":
            g = s[1]
            G[g] = []
        elif s[0] == "f":
            idx = [tuple(int(x) - 1 for x in t.split("/")[:2]) for t in s[1:]]
            for k in range(1, len(idx) - 1):
                G[g].append((idx[0], idx[k], idx[k + 1]))
    return np.array(V), np.array(VT), G


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("obj")
    ap.add_argument("tex")
    ap.add_argument("out")
    ap.add_argument("--front", default=None, help="the character's front in OBJ axes, e.g. -z")
    ap.add_argument("--skin", default="#EAB892")
    ap.add_argument("--tol", type=float, default=34)
    ap.add_argument("--skin-exact", default="", help='comma-separated flat skin fills ("#EAB892,#FFCC99"): only pixels within '
                    '--exact-tol (RGB distance) of one of them become transparent (for textures whose cloth shares the skin hue)')
    ap.add_argument("--exact-tol", type=float, default=12)
    ap.add_argument("--gamma", type=float, default=1.0, help="lift dark cloth (black suits): 1.7 keeps the folds of near-black fabric visible in the engine, which reads the atlas darker than it is")
    a = ap.parse_args()

    V, VT, G = load_obj(a.obj)
    tex = np.asarray(Image.open(a.tex).convert("RGBA")).astype(np.float32)
    TH, TW = tex.shape[:2]

    # body parts = the five groups of ~1x2x1 / 2x2x1 boxes; the head (many vertices, ~1.2 cube) is skipped
    parts = {}
    for g, tris in G.items():
        vi = sorted({i for t in tris for i, _ in t})
        P = V[vi]
        size = P.max(0) - P.min(0)
        if abs(size[1] - 2) > 0.1 or max(size[0], size[2]) > 2.2:       # not a head, hair or skirt
            continue
        parts[g] = (tris, P.min(0), P.max(0))
    torso = max(parts, key=lambda g: sorted(parts[g][2] - parts[g][1])[1])   # the one 2 studs wide
    tmin, tmax = parts[torso][1], parts[torso][2]
    tc = (tmin + tmax) / 2
    depth_ax = 0 if (tmax - tmin)[0] < (tmax - tmin)[2] else 2
    if a.front:
        sgn = 1 if a.front[0] == "+" else -1
        f = np.zeros(3)
        f["xyz".index(a.front[1])] = sgn
    else:
        f = np.zeros(3)
        f[depth_ax] = -1          # Roblox characters face -Z
    up = np.array([0.0, 1, 0])
    left = np.cross(up, f)
    R = np.array([left, up, f])   # rows: engine x, y, z in OBJ coords

    names = {}
    for g, (tris, mn, mx) in parts.items():
        if g == torso:
            names["torso"] = g
            continue
        c = R @ (((mn + mx) / 2) - tc)
        names[("l" if c[0] > 0 else "r") + ("leg" if c[1] < -1 else "arm")] = g
    missing = [p for p in PARTS if p not in names]
    if missing:
        raise SystemExit(f"could not find parts {missing} (groups: {list(parts)})")

    skin = np.array([int(a.skin[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    exact = [np.array([int(h.strip()[i:i + 2], 16) for i in (1, 3, 5)], np.float32) for h in a.skin_exact.split(",") if h.strip()]
    atlas = np.zeros((SLOT * 5, SLOT * 6, 4), np.uint8)
    for row, pname in enumerate(PARTS):
        tris, mn, mx = parts[names[pname]]
        c = (mn + mx) / 2
        T = np.array([[V[i] for i, _ in t] for t in tris])          # (n, 3, 3) OBJ coords
        TU = np.array([[VT[j] for _, j in t] for t in tris])        # (n, 3, 2)
        T = (T - c) @ R.T                                           # engine frame, centred
        h = np.abs(R @ ((mx - mn) / 2))
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        for ai, (ax, u, v) in enumerate(AXES):
            for si, sg in enumerate((-1, 1)):
                col = ai * 2 + si
                wu, hv = int(round(2 * h[u] * PX)), int(round(2 * h[v] * PX))
                iu, iv = np.meshgrid((np.arange(wu) + 0.5) / wu, (np.arange(hv) + 0.5) / hv)
                O = np.zeros((hv, wu, 3))
                O[..., ax] = sg * (h[ax] + 0.5)
                # sample a little inside the face: a texture island's outermost texels are often the template's
                # background or skin, which showed as a bare line along every edge
                O[..., u] = -(h[u] - INSET) + iu * 2 * (h[u] - INSET)
                O[..., v] = -(h[v] - INSET) + iv * 2 * (h[v] - INSET)
                O = O.reshape(-1, 3)
                D = np.zeros(3)
                D[ax] = -sg
                # Moller-Trumbore for every ray against every triangle
                pvec = np.cross(D, e2)                                # (n,3)
                det = (e1 * pvec).sum(1)
                ok = np.abs(det) > 1e-9
                inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
                tvec = O[:, None, :] - T[None, :, 0]                  # (r,n,3)
                bu = (tvec * pvec[None]).sum(2) * inv[None]
                qvec = np.cross(tvec, e1[None])
                bv = (qvec * D).sum(2) * inv[None]
                dist = (qvec * e2[None]).sum(2) * inv[None]
                hit = ok[None] & (bu >= -1e-6) & (bv >= -1e-6) & (bu + bv <= 1 + 1e-6) & (dist > 0)
                dist = np.where(hit, dist, np.inf)
                k = dist.argmin(1)
                good = np.isfinite(dist[np.arange(len(k)), k])
                b1, b2 = bu[np.arange(len(k)), k], bv[np.arange(len(k)), k]
                uv = TU[k, 0] * (1 - b1 - b2)[:, None] + TU[k, 1] * b1[:, None] + TU[k, 2] * b2[:, None]
                px = np.clip((uv[:, 0] * TW).astype(int), 0, TW - 1)
                py = np.clip(((1 - uv[:, 1]) * TH).astype(int), 0, TH - 1)
                rgba = tex[py, px].copy()
                # skin = the same warm hue as the skin colour (r-b, g-b close to it), bright enough; shading of the skin
                # keeps the hue, while cream fabric, grey lines, buttons and brown cloth have a different one
                c3 = rgba[:, :3]
                chroma = np.stack([c3[:, 0] - c3[:, 2], c3[:, 1] - c3[:, 2]], 1)
                if exact:
                    isskin = good & np.any([np.linalg.norm(c3 - e, axis=1) < a.exact_tol for e in exact], axis=0)
                else:
                    isskin = good & (np.linalg.norm(chroma - [skin[0] - skin[2], skin[1] - skin[2]], axis=1) < a.tol) & (c3.mean(1) > 110)
                rgba, good, isskin = rgba.reshape(hv, wu, 4), good.reshape(hv, wu), isskin.reshape(hv, wu)
                if pname == "torso" and ax == 1 and not exact:   # top/bottom of the torso: cloth all the way, no bare edge around the neck
                    good, isskin = good & ~isskin, np.zeros_like(isskin)
                # rays that miss (a tapered torso, gaps between OBJ pieces): copy the nearest hit, so no bare patch appears
                for _ in range(max(wu, hv)):
                    if good.all():
                        break
                    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        src_ok = np.roll(good, (dy, dx), (0, 1))
                        if dy == 1: src_ok[0] = False
                        if dy == -1: src_ok[-1] = False
                        if dx == 1: src_ok[:, 0] = False
                        if dx == -1: src_ok[:, -1] = False
                        take = ~good & src_ok
                        rgba[take] = np.roll(rgba, (dy, dx), (0, 1))[take]
                        isskin[take] = np.roll(isskin, (dy, dx), (0, 1))[take]
                        good = good | take
                rgba[isskin, 3] = 0
                rgba[~good, 3] = 0
                tile = np.pad(rgba.astype(np.uint8), ((GUT, GUT), (GUT, GUT), (0, 0)), mode="edge")
                atlas[row * SLOT: row * SLOT + hv + 2 * GUT, col * SLOT: col * SLOT + wu + 2 * GUT] = tile
    if a.gamma != 1:
        atlas[..., :3] = np.round(255 * (atlas[..., :3] / 255.0) ** (1 / a.gamma)).astype(np.uint8)
    Image.fromarray(atlas).save(a.out)
    print(f"[clothing] {a.out}: parts {names}, front {f.tolist()}")


main()
