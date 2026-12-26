"""Sculpting for props: signed distance functions melted together, meshed with marching cubes and painted per vertex, so nothing looks like boxes.

    from sculpt import *
    body = su(ell([0, 1, 0], [1, .8, .7]), cap([.5, 1, 0], [1, 1.4, 0], .2), .15)       # shapes are functions of points; su = smooth union
    save("x.glb", mesh(body, 40, "#C0392B"), mesh(cap(...), 40, "#DDDDDD", metal=1))     # each mesh is a part with its own look
Colour: "#hex", or fn(P, N) -> (n, 3) rgb 0..1 (paint helpers: rgb, blend, noise, fbm). Soft contact shade (ao) is baked in from the distance field itself.
Look: gloss 0..1 (wet highlight), metal 0..1 (chrome, reflects a studio), alpha (glass). uv=fn(P, N) with img=PIL picture puts a real texture on it."""
import math
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from skimage.measure import marching_cubes

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_memory_props import png as _png  # noqa: E402
from make_slipper import Part, write_glb  # noqa: E402

PI, TAU = math.pi, 2 * math.pi
FINE = .72                                  # one knob for how fine every mesh is
A = lambda v: np.asarray(v, float)


# ------------------------------------------------------------------ shapes
def ell(c, r):
    c, r = A(c), A(r) * np.ones(3)
    def f(P):
        q = P - c; k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r ** 2, axis=1); return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())
    return f


def box(c, h, r=.05):
    """Rounded box: h half extents (the rounding inside them), r the edge radius."""
    c, h = A(c), A(h) - r
    def f(P):
        q = np.abs(P - c) - h; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f


def cap(a, b, r, r1=None):
    """Capsule from a to b, radius r (to r1 at b)."""
    a, b = A(a), A(b); d = b - a; L = max(d @ d, 1e-12); r1 = r if r1 is None else r1
    def f(P):
        t = np.clip((P - a) @ d / L, 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - (r + (r1 - r) * t)
    return f


def cord(pts, r, k=0):
    """A smooth cord through points; r a number or one per point."""
    r = np.ones(len(pts)) * r; pts = A(pts)
    if 2 < len(pts) < 9:                                                                  # rounded through the points, no kinks
        t = np.arange(len(pts)); u = np.linspace(0, len(pts) - 1, 4 * (len(pts) - 1) + 1); pts, r = CubicSpline(t, pts, bc_type="natural")(u), PchipInterpolator(t, r)(u)
    return su(*[cap(p, q, u, v) for p, q, u, v in zip(pts, pts[1:], r, r[1:])], k=k)


def cyl(c, r, h, e=.03, axis=1, r1=None):
    """Rounded cylinder along an axis: radius r (r1 at the + end), half height h, edge radius e."""
    c = A(c)
    def f(P):
        q = P - c; y = q[:, axis]; x = np.linalg.norm(np.delete(q, axis, 1), axis=1); R = r if r1 is None else r + (r1 - r) * np.clip((y / h + 1) / 2, 0, 1)
        d = np.stack([x - R + e, np.abs(y) - h + e], 1); return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - e
    return f


def torus(c, R, r, axis=1):
    c = A(c)
    def f(P):
        q = P - c; return np.hypot(np.linalg.norm(np.delete(q, axis, 1), axis=1) - R, q[:, axis]) - r
    return f


def lathe(prof, c=(0, 0, 0), r=.02):
    """Turned shape about y: the closed outline prof [(radius, y), ...], edges rounded by r."""
    c = A(c); V = A(prof)
    def f(P):
        q = P - c; p = np.stack([np.linalg.norm(q[:, [0, 2]], axis=1), q[:, 1]], 1); d = np.full(len(p), 1e9); s = np.ones(len(p))
        for i in range(len(V)):
            a, b = V[i], V[i - 1]; e = b - a; w = p - a; t = np.clip(w @ e / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1))
            c1, c2, c3 = p[:, 1] >= a[1], p[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d) - r
    return f


def prism(poly, z0, z1, r=.03, axis=2):
    """A flat outline (counter-clockwise or not) pulled along an axis, edges rounded."""
    V = A(poly); ax = [i for i in range(3) if i != axis]
    def f(P):
        p = P[:, ax]; d = np.full(len(p), 1e9); s = np.ones(len(p))
        for i in range(len(V)):
            a, b = V[i], V[i - 1]; e = b - a; w = p - a; t = np.clip(w @ e / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1))
            c1, c2, c3 = p[:, 1] >= a[1], p[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        q = np.stack([s * np.sqrt(d) + r, np.abs(P[:, axis] - (z0 + z1) / 2) - (z1 - z0) / 2 + r], 1)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f


# ------------------------------------------------------------------ putting them together
def su(*fs, k=.05):
    if not callable(fs[-1]):
        fs, k = fs[:-1], fs[-1]
    def f(P):
        d = fs[0](P)
        for g in fs[1:]:
            e = g(P)
            if k:
                h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k / 4
            else:
                d = np.minimum(d, e)
        return d
    return f


def cut(a, *bs, k=.03):
    def f(P):
        d = a(P)
        for b in bs:
            e = -b(P); h = np.maximum(k - np.abs(d - e), 0) / k if k else 0; d = np.maximum(d, e) + h * h * k / 4
        return d
    return f


def both(a, b, k=.03):
    def f(P):
        d, e = a(P), b(P); h = np.maximum(k - np.abs(d - e), 0) / k if k else 0; return np.maximum(d, e) + h * h * k / 4
    return f


def shell(a, t):
    return lambda P: np.abs(a(P)) - t


def below(y):
    return lambda P: P[:, 1] - y


def move(a, t=(0, 0, 0), rot=None, s=1.0):
    """The shape turned (scipy Rotation), scaled, then moved."""
    t = A(t); return lambda P: a((rot.inv().apply(P - t) if rot is not None else P - t) / s) * s


def bump(a, amp, freq, seed=0, oct=3):
    return lambda P: a(P) - amp * fbm(P * freq, seed, oct)


# ------------------------------------------------------------------ paint
def rgb(c):
    return A([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(c, str) else A(c)


def _hash(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xFFFFFFFF; h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(P, seed=0):
    I = np.floor(P).astype(np.int64); F = P - I; F = F * F * (3 - 2 * F); s = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                s = s + _hash(I[:, 0] + a, I[:, 1] + b, I[:, 2] + c, seed) * np.where(a, F[:, 0], 1 - F[:, 0]) * np.where(b, F[:, 1], 1 - F[:, 1]) * np.where(c, F[:, 2], 1 - F[:, 2])
    return s * 2 - 1


def fbm(P, seed=0, oct=3):
    return sum(noise(P * 2 ** o + 17.3 * o, seed + o) / 2 ** o for o in range(oct)) / 1.75


def blend(a, b, w):
    a, b = (rgb(v) if isinstance(v, str) or np.ndim(v) == 1 else v for v in (a, b)); w = np.clip(w, 0, 1)[:, None]; return a * (1 - w) + b * w


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ mesh
def bounds(f, R=8.0, n=40):
    while R < 60:                                                            # big things (a bus): widen until nothing is cut off
        g = np.linspace(-R, R, 56); P = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3); m = np.abs(P[f(P) < R * .06]).max(initial=0)
        if 0 < m < R * .97:
            break
        R *= 2
    lo, hi = -A([R] * 3), A([R] * 3)
    for _ in range(4):
        g = [np.linspace(a, b, n) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3); st = (hi - lo) / (n - 1); d = f(P); m = P[d < np.linalg.norm(st) * .87]
        lo, hi = np.maximum(lo, m.min(0) - st), np.minimum(hi, m.max(0) + st)
    return lo, hi


def mesh(f, res, col="#CCCCCC", ao=.45, reach=.18, img=None, uv=None, b=None, **look):
    """res: cells along the longest side."""
    res *= FINE; lo, hi = b or bounds(f); h = min((hi - lo).max() / res, max((hi - lo).min() / 4.5, 1e-3)); lo, hi = lo - 1.5 * h, hi + 1.5 * h; n = np.ceil((hi - lo) / h).astype(int) + 1
    P = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); d = f(P.reshape(-1, 3)).reshape(n)
    V, F, _, _ = marching_cubes(d, 0.0); V = V * h + lo
    def grad(V, e=h * .35):
        G = np.stack([f(V + e * np.eye(3)[i]) - f(V - e * np.eye(3)[i]) for i in range(3)], 1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
    N = grad(V)
    for _ in range(2):
        V = V - np.clip(f(V), -h / 2, h / 2)[:, None] * N
    N = grad(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); flip = (fn * N[F[:, 0]]).sum(1).sum() < 0; F = F[:, ::-1] if flip else F
    p = Part(); p.P, p.I = V, F.ravel(); p.N = N; p.UV = uv(V, N) if uv else np.zeros((len(V), 2))
    C = col(V, N) if callable(col) else np.tile(rgb(col), (len(V), 1))
    if ao:
        s = sum(np.clip(f(V + N * q * reach) / (q * reach), 0, 1) * w for q, w in ((.33, .3), (.66, .35), (1, .35))); C = C * (1 - ao * (1 - s))[:, None]
    p.C = C; p.look = look; p.img = _png(img) if img is not None and not isinstance(img, bytes) else img; return p


def surf(P, N, UV, I, col="#FFFFFF", img=None, **look):
    """A mesh given directly (arrays; triangles counter-clockwise from outside)."""
    p = Part(); p.P, p.N, p.UV, p.I = A(P), A(N), A(UV), np.asarray(I).ravel(); p.C = col if not isinstance(col, str) else np.tile(rgb(col), (len(P), 1)); p.look = look; p.img = _png(img) if img is not None and not isinstance(img, bytes) else img; return p


def sheet(fn, nu, nv, col="#FFFFFF", img=None, two=True, vs=(0, 0, 1, 1), **look):
    """A smooth surface fn(u, v) -> (n, 3), u to the right and v up as seen from its front; both sides with two=True. vs: the part of the picture it takes (u0, v0, u1, v1)."""
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); u, v = U.ravel(), V.ravel(); e = 1e-3; P = fn(u, v); N = np.cross(fn(np.minimum(u + e, 1), v) - fn(np.maximum(u - e, 0), v), fn(u, np.minimum(v + e, 1)) - fn(u, np.maximum(v - e, 0)))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); k = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1); a, b_, c, d = (k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel())
    I = np.concatenate([np.stack([a, b_, c], 1), np.stack([a, c, d], 1)]); UV = np.stack([vs[0] + (vs[2] - vs[0]) * u, 1 - (vs[1] + (vs[3] - vs[1]) * v)], 1); C = col(P, N) if callable(col) else np.tile(rgb(col), (len(P), 1))
    if two:
        n = len(P); P, N, UV, C, I = np.r_[P, P - N * 2e-3], np.r_[N, -N], np.r_[UV, UV], np.r_[C, C], np.r_[I, I[:, ::-1] + n]
    return surf(P, N, UV, I, C, img, **look)


def ribbon(path, out, w, t, col="#CC3333", n=10, flat=.45, close=False, img=None, **look):
    """A strap: a rounded flat cross-section (w wide, t thick, numbers or one per point) swept along a path; out: the way its outer side faces (one per point)."""
    P, O = A(path), A(out); W, H = np.ones(len(P)) * w, np.ones(len(P)) * t
    if not close:
        s = np.arange(len(P)); u = np.linspace(0, len(P) - 1, 5 * (len(P) - 1) + 1); P, O, W, H = CubicSpline(s, P)(u), CubicSpline(s, O)(u), PchipInterpolator(s, W)(u), PchipInterpolator(s, H)(u)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if close else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(O, T); S /= np.linalg.norm(S, axis=1)[:, None]; O = np.cross(T, S); m = 4 * n
    a = np.arange(m) / m * TAU; pw = lambda x, e: np.sign(x) * np.abs(x) ** e; cx, cy = pw(np.cos(a), flat), pw(np.sin(a), flat + .25); V = P[:, None] + S[:, None] * (cx[None, :, None] * W[:, None, None] / 2) + O[:, None] * (cy[None, :, None] * H[:, None, None] / 2); L = len(P)
    nx, ny = np.cos(a), np.sin(a); N = S[:, None] * (nx[None, :, None] * np.abs(nx)[None, :, None] ** 2) + O[:, None] * ny[None, :, None]; N /= np.linalg.norm(N, axis=2, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    UV = np.stack([np.tile((cx + 1) / 2, (L, 1)), np.tile(l[:, None], (1, m))], 2); I = []; r = np.arange(L if close else L - 1)
    for j in range(m):
        k = (j + 1) % m; a_, b_, c_, d_ = r * m + j, r * m + k, (r + 1) % L * m + k, (r + 1) % L * m + j; I += [np.stack([a_, c_, b_], 1), np.stack([a_, d_, c_], 1)]
    I = np.concatenate(I); V, N, UV = V.reshape(-1, 3), N.reshape(-1, 3), UV.reshape(-1, 2)
    if not close:
        for e, sg in ((0, 1), (L - 1, -1)):
            V = np.r_[V, P[e:e + 1]]; N = np.r_[N, -sg * T[e:e + 1]]; UV = np.r_[UV, [[.5, l[e]]]]; j = np.arange(m); f = np.stack([np.full(m, len(V) - 1), e * m + j, e * m + (j + 1) % m], 1); I = np.r_[I, f if sg > 0 else f[:, ::-1]]
    fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = I[:, ::-1] if (fn * N[I[:, 0]]).sum() < 0 else I
    C = col(V, N, UV) if callable(col) else np.tile(rgb(col), (len(V), 1)); return surf(V, N, UV, I, C, img, **look)


def many(items, nu=8, nv=5, **look):
    """Lots of little ellipsoids in one part: items = [(centre, radii, Rotation or None, colour), ...]"""
    v = np.linspace(-PI / 2, PI / 2, nv + 1); u = np.arange(nu + 1) / nu * TAU; U, V_ = np.meshgrid(u, v); D = np.stack([np.cos(V_) * np.sin(U), np.sin(V_), np.cos(V_) * np.cos(U)], -1).reshape(-1, 3); k = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1)
    a, b, c, d = (x.ravel() for x in (k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1])); F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); P, N, C, I = [], [], [], []
    for ctr, r, q, col in items:
        r = A(r) * np.ones(3); p, n = D * r, D / r; n /= np.linalg.norm(n, axis=1)[:, None]
        if q is not None:
            p, n = q.apply(p), q.apply(n)
        I.append(F + sum(map(len, P))); P.append(p + A(ctr)); N.append(n); C.append(np.tile(rgb(col) if isinstance(col, str) else A(col), (len(p), 1)))
    P = np.concatenate(P); return surf(P, np.concatenate(N), np.zeros((len(P), 2)), np.concatenate(I), np.concatenate(C), **look)


def merge(*ps, **look):
    """Several painted parts as one (one draw call)."""
    P, N, C, I, n = [], [], [], [], 0
    for p in ps:
        P.append(p.P); N.append(p.N); C.append(p.C); I.append(np.asarray(p.I).reshape(-1, 3) + n); n += len(p.P)
    P = np.concatenate(P); return surf(P, np.concatenate(N), np.zeros((len(P), 2)), np.concatenate(I), np.concatenate(C), **look)


def turn(p, q=None, t=(0, 0, 0), s=1.0):
    """A finished part, scaled, turned and moved (a copy)."""
    n = Part(); n.P = (q.apply(A(p.P) * s) if q is not None else A(p.P) * s) + A(t); n.N = q.apply(p.N) if q is not None else p.N; n.UV, n.I, n.C, n.look, n.img = p.UV, p.I, p.C, p.look, p.img; return n


def save(path, *parts):
    write_glb(path, [(p, p.img, p.P, p.N) for p in parts]); print(os.path.basename(path), "·", sum(len(p.P) for p in parts), "verts", os.path.getsize(path) // 1024, "KB")
