"""Small modelling kit: build detailed props, buildings and clothing in code and write GLBs the engine draws with its own materials.

    from tools.meshkit import *
    m = Model()
    m.add(box([2, 1, 1], bevel=.05).move(0, .5, 0), "wood")     # a Mesh and the name of a material in MATS
    m.save("assets/medieval/props/crate.glb")

Units are studs, y up, +z = front. Every Mesh function returns a Mesh; its methods (move, rot, scale, tint, ...) return it again, so they chain.
UVs come from a box projection in studs (taken in the mesh's own axes if .uvbox() was called before turning it, else where it ends up),
divided by the material's "tile". tint() multiplies the colour (vertex colours), so stones, planks and tiles can each differ a little.
zfight(model) lists pairs of faces that lie on (nearly) the same plane, face the same way and overlap where both can be seen.
"""
import json
import math
import os
import random
import struct

import numpy as np

PI = math.pi
TEX = "/assets/textures/medieval/"
MATS = {}


def mat(name, color="#FFFFFF", tex=None, normal=None, tile=4.0, spec=.04, power=24, double=False, bump=1.0, emissive=None, unlit=False, glow=False,
        blend=False, alpha=1.0, flat=None, add=False, noShadow=False, prepass=False, level=None):
    MATS[name] = dict(color=color, tex=tex, normal=normal, tile=tile, spec=spec, power=power, double=double, bump=bump, emissive=emissive, unlit=unlit,
                      glow=glow, blend=blend, alpha=alpha, flat=flat, add=add, noShadow=noShadow, prepass=prepass, level=level)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


# ---------- transforms ----------
def rotm(rx=0, ry=0, rz=0):
    """degrees; applied x, then y, then z"""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


class Mesh:
    """V (n, 3), F (m, 3) counter-clockwise from outside; uv (m, 3, 2) in studs or None; crease: edges sharper than this stay hard"""

    def __init__(self, V, F, uv=None, crease=40, col=None):
        self.V = np.asarray(V, float).reshape(-1, 3)
        self.F = np.asarray(F, int).reshape(-1, 3)
        self.uv, self.crease = uv, crease
        self.col = col   # (m, 3, 3) or None

    def copy(self):
        return Mesh(self.V.copy(), self.F.copy(), None if self.uv is None else self.uv.copy(), self.crease, None if self.col is None else self.col.copy())

    def move(self, x=0, y=0, z=0):
        self.V = self.V + [x, y, z]
        return self

    def rot(self, rx=0, ry=0, rz=0, about=(0, 0, 0)):
        self.V = (self.V - about) @ rotm(rx, ry, rz).T + about
        return self

    def basis(self, M):
        """multiply by a 3x3 matrix (columns = where x, y, z go)"""
        self.V = self.V @ np.asarray(M, float).T
        if np.linalg.det(M) < 0:
            self._flip()
        return self

    def scale(self, x=1, y=None, z=None, about=(0, 0, 0)):
        s = np.array([x, x if y is None else y, x if z is None else z], float)
        self.V = (self.V - about) * s + about
        if np.prod(s) < 0:
            self._flip()
        return self

    def _flip(self):
        self.F = self.F[:, ::-1]
        if self.uv is not None:
            self.uv = self.uv[:, ::-1]
        if self.col is not None:
            self.col = self.col[:, ::-1]

    def flip(self):
        self._flip()
        return self

    def warp(self, f):
        """f(V) -> V for the whole (n, 3) array"""
        self.V = np.asarray(f(self.V.copy()), float)
        return self

    def uvbox(self, turn=False):
        """fix the texture to the mesh as it is now (turn: grain along the other axis)"""
        self.uv = boxuv(self.V[self.F])
        if turn:
            self.uv = self.uv[..., ::-1]
        o = np.array([random.random() * 17, random.random() * 17])
        self.uv = self.uv + o
        return self

    def tint(self, c=None, lo=1, hi=1, f=None):
        """c: grey factor or rgb; lo..hi: random grey; f(V[F]) -> (m, 3) factor per corner (gradients)"""
        g = np.ones((len(self.F), 3, 3)) if self.col is None else self.col
        k = (np.array(c, float) if c is not None else 1) * (random.uniform(lo, hi))
        g = g * k
        if f is not None:
            g = g * np.asarray(f(self.V[self.F]))[..., None]
        self.col = g
        return self

    def __add__(self, o):
        n = len(self.V)
        def both(a, b, shape, fill):
            if a is None and b is None:
                return None
            A = a if a is not None else np.full((len(self.F),) + shape, fill, float)
            B_ = b if b is not None else np.full((len(o.F),) + shape, fill, float)
            return np.concatenate([A, B_])
        uva = self.uv if self.uv is not None else (boxuv(self.V[self.F]) if o.uv is not None else None)
        uvb = o.uv if o.uv is not None else (boxuv(o.V[o.F]) if self.uv is not None else None)
        uv = None if uva is None else np.concatenate([uva, uvb])
        return Mesh(np.concatenate([self.V, o.V]), np.concatenate([self.F, o.F + n]), uv, min(self.crease, o.crease), both(self.col, o.col, (3, 3), 1.0))

    def mirror(self, axis=0):
        s = [1, 1, 1]
        s[axis] = -1
        return self.scale(*s)

    def size(self):
        return self.V.max(0) - self.V.min(0)


def join(L):
    L = list(L)
    out = L[0]
    for q in L[1:]:
        out = out + q
    return out


def fnormals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    return n


def boxuv(T):
    n = np.abs(fnormals(T))
    ax = n.argmax(1)
    uv = np.empty((len(T), 3, 2))
    for a, (u, v) in enumerate([(2, 1), (0, 2), (0, 1)]):
        k = ax == a
        uv[k] = T[k][:, :, [u, v]]
    return uv


def corner_normals(T, crease):
    """smooth across faces that meet at less than crease degrees"""
    n = fnormals(T)
    l = np.linalg.norm(n, axis=1)
    unit = n / np.maximum(l, 1e-12)[:, None]
    m = len(T)
    if crease <= 0:
        return np.repeat(unit[:, None], 3, 1)
    key = np.round(T.reshape(-1, 3) * 2000).astype(np.int64)
    _, g = np.unique(key, axis=0, return_inverse=True)
    g = g.reshape(-1)
    order = np.argsort(g, kind="stable")
    gs = g[order]
    st = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1]])
    cnt = np.diff(np.r_[st, len(gs)])
    face = np.repeat(np.arange(m), 3)
    out = np.zeros((3 * m, 3))
    cos = math.cos(math.radians(crease))
    reps = np.repeat(cnt, cnt)                      # for every corner (sorted): size of its group
    a = np.repeat(np.arange(len(gs)), reps)
    base = np.repeat(np.repeat(st, cnt), reps)
    off = np.arange(len(a)) - np.repeat(np.r_[0, np.cumsum(reps)[:-1]], reps)
    b = base + off
    fa, fb = face[order[a]], face[order[b]]
    ok = (unit[fa] * unit[fb]).sum(1) >= cos
    np.add.at(out, order[a[ok]], n[fb[ok]])
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]
    return out.reshape(m, 3, 3)


# ---------- primitives ----------
def box(size, bevel=0.0, pos=(0, 0, 0)):
    """centred box; bevel: chamfered edges"""
    hx, hy, hz = (v / 2 for v in size)
    b = min(bevel, .98 * min(hx, hy, hz))
    if b <= 0:
        V = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
        F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        return Mesh(V, F, crease=30).move(*pos)
    return hull_box(hx, hy, hz, b).move(*pos)


def hull_box(hx, hy, hz, b):
    V, idx = [], {}
    def vid(s, ax):   # corner s (signs), vertex on face ax
        k = (s, ax)
        if k not in idx:
            h = [hx, hy, hz]
            p = [s[i] * (h[i] if i == ax else h[i] - b) for i in range(3)]
            idx[k] = len(V)
            V.append(p)
        return idx[k]
    F = []
    def poly(ids):
        P = np.array([V[i] for i in ids])
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.dot(n, P.mean(0)) < 0:
            ids = ids[::-1]
        for k in range(1, len(ids) - 1):
            F.append((ids[0], ids[k], ids[k + 1]))
    sg = (-1, 1)
    for ax in range(3):
        u, v = [i for i in range(3) if i != ax]
        for s in sg:
            ring = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                t = [0, 0, 0]
                t[ax], t[u], t[v] = s, a, c
                ring.append(vid(tuple(t), ax))
            poly(ring)
        for a in sg:      # edges along ax
            for c in sg:
                t0, t1 = [0, 0, 0], [0, 0, 0]
                t0[ax], t0[u], t0[v] = -1, a, c
                t1[ax], t1[u], t1[v] = 1, a, c
                poly([vid(tuple(t0), u), vid(tuple(t1), u), vid(tuple(t1), v), vid(tuple(t0), v)])
    for x in sg:
        for y in sg:
            for z in sg:
                poly([vid((x, y, z), k) for k in range(3)])
    return Mesh(V, F, crease=30)


def lathe(profile, seg=24, a0=0, a1=360, cap=False, crease=40, sx=1, sz=1):
    """profile [(r, y), ...] from bottom to top on the outside (then down the inside for a hollow thing), turned round y"""
    full = abs(a1 - a0) >= 360
    n = seg if full else seg + 1
    A = np.radians(a0 + (a1 - a0) * np.arange(n) / seg)
    V, F, uv = [], [], []
    rm = max(r for r, _ in profile) or 1
    L = np.r_[0, np.cumsum([math.hypot(profile[i + 1][0] - profile[i][0], profile[i + 1][1] - profile[i][1]) for i in range(len(profile) - 1)])]
    for r, y in profile:
        for a in A:
            V.append((r * math.sin(a) * sx, y, r * math.cos(a) * sz))
    for i in range(len(profile) - 1):
        for j in range(seg):
            k = (j + 1) % n if full else j + 1
            a, b, c, d = i * n + j, i * n + k, (i + 1) * n + j, (i + 1) * n + k
            u0, u1 = rm * math.radians((a1 - a0) * j / seg), rm * math.radians((a1 - a0) * (j + 1) / seg)
            if profile[i][0] > 1e-6:
                F.append((a, b, d)); uv.append([(u0, L[i]), (u1, L[i]), (u1, L[i + 1])])
            if profile[i + 1][0] > 1e-6:
                F.append((a, d, c)); uv.append([(u0, L[i]), (u1, L[i + 1]), (u0, L[i + 1])])
    m = Mesh(V, F, np.array(uv, float), crease)
    return m


def cyl(r0, r1=None, h=1, seg=20, bevel=0.0, y0=0, caps=True):
    r1 = r0 if r1 is None else r1
    p = []
    if caps:
        p.append((0, y0))
    if bevel:
        p += [(r0 - bevel, y0), (r0, y0 + bevel), (r1, y0 + h - bevel), (r1 - bevel, y0 + h)]
    else:
        p += [(r0, y0), (r1, y0 + h)]
    if caps:
        p.append((0, y0 + h))
    return lathe(p, seg)


def sphere(rx, ry=None, rz=None, seg=20, rings=12):
    ry = rx if ry is None else ry
    rz = rx if rz is None else rz
    p = [(math.sin(PI * i / rings), -math.cos(PI * i / rings)) for i in range(rings + 1)]
    p[0], p[-1] = (0, -1), (0, 1)
    m = lathe(p, seg, crease=180)
    m.V = m.V * [rx, ry, rz]
    m.uv = None
    return m


def torus(R, r, seg=28, rs=10, a0=0, a1=360):
    """ring lying in the xz plane"""
    p = [(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(-PI, PI, rs + 1)]
    m = lathe(p, seg, a0, a1, crease=180)
    return m


def tri2d(P):
    """ear clipping of a simple 2D polygon (counter-clockwise), returns index triples"""
    P = [tuple(p) for p in P]
    idx = list(range(len(P)))
    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) < 0:
        idx = idx[::-1]
    out, guard = [], 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        best = None
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if area(P[a], P[b], P[c]) <= 1e-12:
                continue
            if any(area(P[a], P[b], P[q]) >= -1e-12 and area(P[b], P[c], P[q]) >= -1e-12 and area(P[c], P[a], P[q]) >= -1e-12 and P[q] not in (P[a], P[b], P[c])
                   for q in idx if q not in (a, b, c)):
                continue
            best = i
            break
        if best is None:      # only slivers left
            best = min(range(len(idx)), key=lambda i: abs(area(P[idx[i - 1]], P[idx[i]], P[idx[(i + 1) % len(idx)]])))
        out.append((idx[best - 1], idx[best], idx[(best + 1) % len(idx)]))
        idx.pop(best)
    out.append(tuple(idx))
    return out


def extrude(P, d, bevel=0.0, holes=()):
    """2D outline in x, y pushed to thickness d in z (centred). holes: outlines cut out (each is joined to the outline by a slit)"""
    def ccw(Q):
        s = sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[(i + 1) % len(Q)][0] * Q[i][1] for i in range(len(Q)))
        return list(Q) if s > 0 else list(Q)[::-1]
    P = ccw([tuple(map(float, p)) for p in P])
    rings = [P] + [ccw([tuple(map(float, p)) for p in h])[::-1] for h in holes]
    poly = list(P)
    for h in sorted(rings[1:], key=lambda h: -max(x for x, _ in h)):
        k = max(range(len(h)), key=lambda i: h[i][0])
        cand = sorted(range(len(poly)), key=lambda i: math.dist(poly[i], h[k]))
        def crosses(a, b):
            def o(p, q, r):
                return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            for R in [poly] + rings[1:]:
                for i in range(len(R)):
                    c, e = R[i], R[(i + 1) % len(R)]
                    if {c, e} & {a, b}:
                        continue
                    if o(a, b, c) * o(a, b, e) < 0 and o(c, e, a) * o(c, e, b) < 0:
                        return True
            return False
        j = next((i for i in cand if not crosses(poly[i], h[k])), cand[0])
        poly = poly[:j + 1] + h[k:] + h[:k + 1] + poly[j:]
    T = tri2d(poly)
    V, F = [], []
    def inset(R, b):
        n = len(R)
        out = []
        for i in range(n):
            a, p, c = np.array(R[i - 1]), np.array(R[i]), np.array(R[(i + 1) % n])
            e1, e2 = p - a, c - p
            n1, n2 = np.array([-e1[1], e1[0]]) / (np.linalg.norm(e1) + 1e-12), np.array([-e2[1], e2[0]]) / (np.linalg.norm(e2) + 1e-12)
            m = n1 + n2
            q = m / max(.35, 1 + np.dot(n1, n2))
            out.append(tuple(p + b * q))
        return out
    z = d / 2
    b = min(bevel, d * .49)
    if b > 0:       # the flat faces shrink by b, a slanted ring joins them
        rin = [inset(R, b) for R in rings]
        mp = {p: q for R, Q in zip(rings, rin) for p, q in zip(R, Q)}
        face = [mp[p] for p in poly]
    else:
        face = poly
    o = len(V)
    V += [(x, y, z) for x, y in face] + [(x, y, -z) for x, y in face]
    n = len(face)
    F += [(a + o, b_ + o, c + o) for a, b_, c in T] + [(c + o + n, b_ + o + n, a + o + n) for a, b_, c in T]
    for ri, R in enumerate(rings):
        m = len(R)
        lay = [(R, z - b), (R, -z + b)] if b <= 0 else [(rin[ri], z), (R, z - b), (R, -z + b), (rin[ri], -z)]
        for (A, za), (B_, zb) in zip(lay, lay[1:]):
            o = len(V)
            V += [(x, y, za) for x, y in A] + [(x, y, zb) for x, y in B_]
            for i in range(m):
                j = (i + 1) % m
                F += [(o + i, o + m + i, o + m + j), (o + i, o + m + j, o + j)]
    return Mesh(V, F, crease=30)


def frames(path, up=(0, 1, 0)):
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    N = np.cross(np.asarray(up, float), T[0])
    if np.linalg.norm(N) < 1e-3:
        N = np.cross((1, 0, 0), T[0])
    N /= np.linalg.norm(N)
    out = []
    for i, t in enumerate(T):
        N = N - t * np.dot(N, t)
        N /= max(np.linalg.norm(N), 1e-9)
        out.append((P[i], N, np.cross(t, N), t))   # point, side, up, tangent
    return out


def sweep(section, path, scale=None, closed=False, caps=True, up=(0, 1, 0), twist=None, crease=50):
    """2D section [(side, up), ...] counter-clockwise, run along a path; scale: per point factor or (side, up) factors"""
    S = np.asarray(section, float)
    fr = frames(path, up)
    n, m = len(S), len(fr)
    V = []
    for i, (p, N, U, t) in enumerate(fr):
        s = np.array([1., 1.]) if scale is None else np.ones(2) * np.asarray(scale[i], float)
        q = S * s
        if twist is not None:
            a = math.radians(twist[i])
            q = np.stack([q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)], 1)
        V.append(p + q[:, :1] * N + q[:, 1:] * U)
    V = np.concatenate(V)
    per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(S, -1, 0) - S, axis=1))]
    Lp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([f[0] for f in fr]), axis=0), axis=1))]
    F, uv = [], []
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        l0, l1 = Lp[i], Lp[i2] if i2 else Lp[-1] + np.linalg.norm(fr[0][0] - fr[-1][0])
        for j in range(n):
            k = (j + 1) % n
            a, b, c, d = i * n + j, i * n + k, i2 * n + j, i2 * n + k
            F += [(a, b, d), (a, d, c)]
            uv += [[(per[j], l0), (per[j + 1], l0), (per[j + 1], l1)], [(per[j], l0), (per[j + 1], l1), (per[j], l1)]]
    if caps and not closed:
        T = tri2d([tuple(s) for s in S])
        for a, b, c in T:
            F.append((c, b, a)); uv.append([tuple(S[q]) for q in (c, b, a)])
            o = (m - 1) * n
            F.append((o + a, o + b, o + c)); uv.append([tuple(S[q]) for q in (a, b, c)])
    M = Mesh(V, F, np.array(uv, float), crease)
    return fix_out(M)


def fix_out(M):
    """make a closed mesh face outward (signed volume > 0)"""
    T = M.V[M.F]
    if np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0:
        M._flip()
    return M


def circle(r, n=10, sx=1, sy=1, ph=0):
    return [(r * sx * math.cos(2 * PI * i / n + ph), r * sy * math.sin(2 * PI * i / n + ph)) for i in range(n)]


def tube(path, r, n=10, closed=False, taper=None, up=(0, 1, 0)):
    return sweep(circle(r, n), path, scale=taper, closed=closed, up=up, crease=70)


def loft(rings, closed_ring=True, caps=True, crease=40):
    """rings: list of (k, 3) point lists of the same length, joined in order"""
    R = [np.asarray(r, float) for r in rings]
    n, V = len(R[0]), np.concatenate(R)
    F, uv = [], []
    for i in range(len(R) - 1):
        per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[R[i], R[i][:1]], axis=0), axis=1))]
        h = np.linalg.norm(R[i + 1].mean(0) - R[i].mean(0)) or np.linalg.norm(R[i + 1][0] - R[i][0])
        for j in range(n if closed_ring else n - 1):
            k = (j + 1) % n
            a, b, c, d = i * n + j, i * n + k, (i + 1) * n + j, (i + 1) * n + k
            F += [(a, b, d), (a, d, c)]
            uv += [[(per[j], i * h), (per[j + 1], i * h), (per[j + 1], i * h + h)], [(per[j], i * h), (per[j + 1], i * h + h), (per[j], i * h + h)]]
    nside = len(F)
    if caps and closed_ring:
        for i, fl in ((0, True), (len(R) - 1, False)):
            c = len(V)
            V = np.r_[V, [R[i].mean(0)]]
            for j in range(n):
                k = (j + 1) % n
                t = (i * n + j, i * n + k, c)
                F.append(t[::-1] if fl else t)
                uv.append([(0, 0), (.3, 0), (.15, .3)])
    M = Mesh(V, F, np.array(uv, float), crease)
    return fix_out(M) if caps and closed_ring else M


def grid(f, nu, nv, u=(0, 1), v=(0, 1), crease=180):
    """surface f(u, v) -> (x, y, z); faces toward du x dv"""
    U, Vv = np.linspace(*u, nu + 1), np.linspace(*v, nv + 1)
    P = np.array([[f(a, b) for b in Vv] for a in U], float)
    n = nv + 1
    F = []
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
            F += [(a, b, c), (a, c, d)]
    return Mesh(P.reshape(-1, 3), F, crease=crease)


def sheet(f, nu, nv, thick, **k):
    """a cloth: grid surface with both sides and a rim, thick studs apart"""
    a = grid(f, nu, nv, **k)
    T = a.V[a.F]
    N = np.zeros_like(a.V)
    n = fnormals(T)
    for c in range(3):
        np.add.at(N, a.F[:, c], n)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    V = np.r_[a.V + N * thick / 2, a.V - N * thick / 2]
    o, w = len(a.V), nv + 1
    F = [tuple(t) for t in a.F] + [tuple(o + t[::-1]) for t in a.F]
    edge = [i * w for i in range(nu + 1)] + [nu * w + j for j in range(1, nv + 1)] + [i * w + nv for i in range(nu - 1, -1, -1)] + [j for j in range(nv - 1, 0, -1)]
    for p, q in zip(edge, edge[1:] + edge[:1]):
        F += [(p, o + p, o + q), (p, o + q, q)]
    m = Mesh(V, F, crease=60)
    return fix_out(m)


def arch(w, h, n=10, pointed=True, y0=0):
    """outline points of a door / window opening: width w, total height h, from bottom left over the top to bottom right"""
    hw = w / 2
    if pointed:
        R = w * 1.02
        top = math.sqrt(R * R - (R - hw) ** 2)
        s = h - top
        L = [(-hw, y0), (-hw, y0 + s)]
        a1 = math.atan2(top, R - hw)
        L += [(-hw + R - R * math.cos(a1 * i / n), y0 + s + R * math.sin(a1 * i / n)) for i in range(1, n + 1)]
        return L + [(-x, y) for x, y in L[-2::-1]]
    s = h - hw
    return [(-hw, y0)] + [(-hw * math.cos(PI * i / (2 * n)), y0 + s + hw * math.sin(PI * i / (2 * n))) for i in range(2 * n + 1)] + [(hw, y0)]


def frame_arch(w, h, t, d, pointed=True, n=10, bevel=.06):
    """a moulding round an arched opening: t wide, d deep"""
    o = [(x * (w + 2 * t) / w if y == 0 else x, y) for x, y in arch(w, h, n, pointed)]
    outer = arch(w + 2 * t, h + t, n, pointed)
    inner = arch(w - .14, h - .07, n, pointed)      # a little inside the opening, never flush with it
    return extrude(outer + inner[::-1], d, bevel)


# ---------- model ----------
class Model:
    def __init__(self):
        self.parts = {}        # material -> list of (T, N, UV, C)
        self.src = []          # (T, material, tag) for the z-fight check
        self.tag = 0

    def add(self, mesh, material, pos=None, rot=None, scale=None):
        if mesh is None or len(mesh.F) == 0:
            return self
        if scale is not None:
            mesh = mesh.copy().scale(*(scale if isinstance(scale, (list, tuple)) else [scale]))
        if rot is not None:
            mesh = mesh.copy().rot(*rot)
        if pos is not None:
            mesh = mesh.copy().move(*pos)
        M = MATS[material]
        T = mesh.V[mesh.F]
        ok = np.linalg.norm(fnormals(T), axis=1) > 1e-9
        T = T[ok]
        uv = (mesh.uv[ok] if mesh.uv is not None else boxuv(T)) / M["tile"] * [1, -1]   # image rows run downward
        C = mesh.col[ok] if mesh.col is not None else np.ones((len(T), 3, 3))
        self.parts.setdefault(material, []).append((T, corner_normals(T, mesh.crease), uv, C))
        self.tag += 1
        self.src.append((T, material, self.tag))
        return self

    def merge(self, other, pos=(0, 0, 0), ry=0, s=1):
        """another model placed in this one"""
        R = rotm(0, ry, 0)
        for k, L in other.parts.items():
            for T, N, uv, C in L:
                self.parts.setdefault(k, []).append((T * s @ R.T + pos, N @ R.T, uv, C))
        base = self.tag
        for T, mt, tg in other.src:
            self.src.append((T * s @ R.T + pos, mt, base + tg))
        self.tag += other.tag
        return self

    def tris(self):
        return sum(len(T) for L in self.parts.values() for T, *_ in L)

    def bounds(self):
        A = np.concatenate([T.reshape(-1, 3) for L in self.parts.values() for T, *_ in L])
        return A.min(0), A.max(0)

    def save(self, path, pivot=(0, 0, 0)):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        full = os.path.join(root, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        J = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": []}],
             "materials": [], "textures": [], "images": [], "accessors": [], "bufferViews": [], "buffers": []}
        buf = bytearray()
        def acc(a, typ, ct, target):
            b = a.tobytes()
            while len(buf) % 4:
                buf.append(0)
            J["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(b), "target": target})
            buf.extend(b)
            e = {"bufferView": len(J["bufferViews"]) - 1, "componentType": ct, "count": len(a) if typ != "SCALAR" else a.size, "type": typ}
            if target == 34962 and typ == "VEC3":
                e["min"], e["max"] = a.min(0).tolist(), a.max(0).tolist()
            J["accessors"].append(e)
            return len(J["accessors"]) - 1
        def texture(url):
            for i, im in enumerate(J["images"]):
                if im["uri"] == url:
                    return i
            J["images"].append({"uri": url})
            J["textures"].append({"source": len(J["images"]) - 1})
            return len(J["images"]) - 1
        for k, L in self.parts.items():
            M = MATS[k]
            T = np.concatenate([q[0] for q in L]).reshape(-1, 3) - np.asarray(pivot)
            N = np.concatenate([q[1] for q in L]).reshape(-1, 3)
            UV = np.concatenate([q[2] for q in L]).reshape(-1, 2)
            C = np.concatenate([q[3] for q in L]).reshape(-1, 3)
            tinted = np.abs(C - 1).max() > 1e-4
            A = np.concatenate([T, N, UV, C], 1).astype(np.float32)
            U, inv = np.unique(np.round(A, 4), axis=0, return_inverse=True)
            U = U.astype(np.float32)
            at = {"POSITION": acc(U[:, 0:3].copy(), "VEC3", 5126, 34962), "NORMAL": acc(U[:, 3:6].copy(), "VEC3", 5126, 34962), "TEXCOORD_0": acc(U[:, 6:8].copy(), "VEC2", 5126, 34962)}
            if tinted:
                at["COLOR_0"] = acc(np.concatenate([U[:, 8:11], np.ones((len(U), 1), np.float32)], 1).astype(np.float32), "VEC4", 5126, 34962)
            pr = {"attributes": at, "indices": acc(inv.reshape(-1).astype(np.uint32), "SCALAR", 5125, 34963), "material": len(J["materials"])}
            J["meshes"][0]["primitives"].append(pr)
            m = {"name": k, "pbrMetallicRoughness": {"baseColorFactor": [*hexrgb(M["color"]).tolist(), M["alpha"]]}, "doubleSided": M["double"],
                 "extras": {kk: v for kk, v in dict(name=k, spec=M["spec"], power=M["power"], flat=M["flat"], unlit=M["unlit"] or None, glow=M["glow"] or None, add=M["add"] or None,
                                                    noShadow=M["noShadow"] or None, level=M["level"], prepass=M["prepass"] or None).items() if v is not None}}
            if M["tex"]:
                m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": texture(TEX + M["tex"] if not M["tex"].startswith("/") else M["tex"])}
            if M["normal"]:
                m["normalTexture"] = {"index": texture(TEX + M["normal"]), "scale": M["bump"]}
            if M["emissive"]:
                m["emissiveFactor"] = hexrgb(M["emissive"]).tolist()
            if M["blend"]:
                m["alphaMode"] = "BLEND"
            J["materials"].append(m)
        while len(buf) % 4:
            buf.append(0)
        J["buffers"] = [{"byteLength": len(buf)}]
        js = json.dumps(J, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        with open(full, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(buf), 0x004E4942) + buf)
        return path


# ---------- z-fighting ----------
def _clip(P, Q):
    """area of the overlap of two convex 2D polygons (ccw) and its centre"""
    out = P
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        inp, out = out, []
        if not inp:
            return 0, None
        def side(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    if len(out) < 3:
        return 0, None
    A = .5 * sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    return abs(A), np.mean(out, 0)


def zfight(model, gap=.012, area=.002, limit=12, hidden=True, verbose=True, name="", floor=0.05):
    """Faces of different pieces closer than gap, facing the same way, overlapping by more than area (studs^2), and not both buried in other pieces."""
    T = np.concatenate([t for t, *_ in model.src])
    tag = np.concatenate([np.full(len(t), g) for t, _, g in model.src])
    mt = np.concatenate([np.full(len(t), m, dtype=object) for t, m, _ in model.src])
    n = fnormals(T)
    l = np.linalg.norm(n, axis=1)
    ok = (l > 2 * area) & ~((n[:, 1] < -.99 * l) & (T[:, :, 1].max(1) < floor))      # undersides resting on the floor are never seen
    T, tag, mt, n = T[ok], tag[ok], mt[ok], n[ok] / l[ok][:, None]
    d = (n * T[:, 0]).sum(1)
    cells = {}
    q = .02
    kn = np.round(n / q).astype(int)
    kd = np.floor(d / .05).astype(int)
    for i in range(len(T)):
        cells.setdefault((*kn[i], kd[i]), []).append(i)
    found, cand = [], {}
    mn, mx = T.min(1), T.max(1)
    nb = [(a, b, c, e) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for e in (-1, 0, 1) if (a, b, c, e) >= (0, 0, 0, 0)]
    cells = {k: np.array(v) for k, v in cells.items()}
    ctr_ = T.mean(1)
    for key, I0 in cells.items():
        for o in nb:
            J = cells.get((key[0] + o[0], key[1] + o[1], key[2] + o[2], key[3] + o[3]))
            if J is None:
                continue
            for s0 in range(0, len(I0), 400):
                I = I0[s0:s0 + 400]
                ok = tag[I][:, None] != tag[J][None]
                if o == (0, 0, 0, 0):
                    ok &= I[:, None] < J[None]
                if not ok.any():
                    continue
                for ax in range(3):
                    ok &= (mn[J][None, :, ax] <= mx[I][:, None, ax] + 1e-3) & (mx[J][None, :, ax] >= mn[I][:, None, ax] - 1e-3)
                ii, jj = np.nonzero(ok)
                if not len(ii):
                    continue
                ii, jj = I[ii], J[jj]
                k = ((n[ii] * n[jj]).sum(1) > .9995) & (np.abs(((ctr_[jj] - ctr_[ii]) * n[ii]).sum(1)) < gap)
                for i, j in zip(ii[k], jj[k]):
                    u = np.cross(n[i], (0, 1, 0) if abs(n[i][1]) < .9 else (1, 0, 0))
                    u /= np.linalg.norm(u)
                    v = np.cross(n[i], u)
                    P = [(float(p @ u), float(p @ v)) for p in T[i]]
                    Q = [(float(p @ u), float(p @ v)) for p in T[j]]
                    A, ctr = _clip(P, Q)
                    if A > area:
                        w = ctr[0] * u + ctr[1] * v + n[i] * (T[i][0] @ n[i])
                        cand.setdefault((min(tag[i], tag[j]), max(tag[i], tag[j]), *np.round(n[i], 1)), []).append((A, w, n[i]))
                        found.append((A, mt[i], mt[j], [round(float(x), 2) for x in w], [round(float(x), 2) for x in n[i]], int(tag[i]), int(tag[j]), n[i]))
    if hidden:       # drop overlaps buried inside other solids (test the biggest few of every pair of pieces)
        show = {}
        for k, L in cand.items():
            L.sort(key=lambda c: -c[0])
            show[k] = any(not inside_any(T, n, w + d * .02, d) for _, w, d in L[:3])
        found = [f for f in found if show[(min(f[5], f[6]), max(f[5], f[6]), *np.round(f[7], 1))]]
    found = [f[:7] for f in found]
    found.sort(key=lambda x: -x[0])
    if verbose:
        print(f"[zfight] {name}: {len(found)} overlapping pair(s), {len(T)} faces")
        for f in found[:limit]:
            print("   area %.3f  %s / %s  at %s facing %s  pieces %d/%d" % f)
    return found


def inside_any(T, n, p, d):
    """is p buried: does a ray from p along d leave through a back face first (so p sits inside a solid)?"""
    d = d + np.array([.0131, .0077, .0093])
    d /= np.linalg.norm(d)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = p - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * (e2 * q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
    if not hit.any():
        return False
    k = np.where(hit)[0][t[hit].argmin()]
    return bool(n[k] @ d > 0)
