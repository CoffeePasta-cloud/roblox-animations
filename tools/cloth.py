"""A blanket over moving boxes: position-based cloth in numpy. simulate(body, dur, ...) -> frames of nx * nz points for a "cloth" prop.
body(u): [(Rotation, centre, half extents), ...] in world studs at time u; the sheet first settles on body(0) for `settle` s."""
import numpy as np


def simulate(body, dur, x0, x1, z0, z1, drop, top, bed, nx=30, nz=44, fps=30, settle=1.6, sub=10, it=5, margin=0.07, zmin=None, grip=None):
    """top: bed surface height; bed: (x0, x1, z0, z1) extents of the bed: outside it the sheet hangs.
    grip(u): where a fist that holds the hem (the x0 side) is, or None once it lets go; it takes the nearest point of the hem, and the sheet round that point follows less and less with the distance."""
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz), indexing="ij")
    P = np.stack([X, np.full_like(X, drop), Z], -1); V = np.zeros_like(P)
    idx = np.arange(nx * nz).reshape(nx, nz); C = []
    def con(a, b, k):
        a, b = a.ravel(), b.ravel(); r = np.linalg.norm(P.reshape(-1, 3)[a] - P.reshape(-1, 3)[b], axis=1); C.append((a, b, r, k))
    for o in (0, 1):
        con(idx[o:-1:2, :], idx[o + 1::2, :], 1.0); con(idx[:, o:-1:2], idx[:, o + 1::2], 1.0)
        con(idx[o:-1:2, :-1], idx[o + 1::2, 1:], 0.5); con(idx[o:-1:2, 1:], idx[o + 1::2, :-1], 0.5)
    for o in (0, 1, 2, 3):
        con(idx[o:-2:4, :], idx[o + 2::4, :], 0.25); con(idx[:, o:-2:4], idx[:, o + 2::4], 0.25)
    P = P.reshape(-1, 3).copy(); V = np.zeros_like(P); h = 1 / 60 / sub; frames = []; n0 = int(settle * 60); n = int(round(dur * 60))
    pin = off = None
    for f in range(n0 + n + 1):
        u = max(0.0, (f - n0) / 60)
        if f >= n0 and (f - n0) % (60 // fps) == 0:
            frames.append(P.copy())
        for s in range(sub):
            B = body(min(dur, max(0.0, (f - n0 + s / sub) / 60)))
            tu = min(dur, max(0.0, (f - n0 + s / sub) / 60)); fist = grip(tu) if grip and f >= n0 * .55 else None
            if fist is not None and pin is None:
                j = int(np.argmin(np.linalg.norm(P[:nz] - fist, axis=1))); pin = np.arange(4 * nz); d = np.linalg.norm(P[pin] - P[j], axis=1); at = P[j].copy(); off = P[pin] - at; hold = np.exp(-(d / .85) ** 2)[:, None]; pin = pin[hold[:, 0] > .02]; off = off[hold[:, 0] > .02]; hold = hold[hold[:, 0] > .02]
            if fist is not None:
                at = at + (np.asarray(fist) - at) * (.03 if f < n0 else 1.0)
            V[:, 1] -= 60 * h; V *= 0.994; Q = P.copy(); P = P + V * h
            for _ in range(it):
                for a, b, r, k in C:
                    d = P[b] - P[a]; L = np.linalg.norm(d, axis=1); g = (k * 0.5 * (L - r) / np.maximum(L, 1e-6))[:, None] * d; P[a] += g; P[b] -= g
                fric = np.zeros(len(P), bool)
                for bi, (q, c, e) in enumerate(B):
                    l = q.inv().apply(P - c); ee = e + margin; inn = np.all(np.abs(l) < ee, axis=1)
                    if inn.any():
                        w = l[inn]; pen = ee - np.abs(w); ax = np.argmin(pen, axis=1); r_ = np.arange(len(w)); w[r_, ax] = np.where(w[r_, ax] >= 0, 1, -1) * ee[ax]; l[inn] = w; P[inn] = c + q.apply(l[inn]); fric |= inn
                on = (P[:, 0] > bed[0]) & (P[:, 0] < bed[1]) & (P[:, 2] > bed[2]) & (P[:, 2] < bed[3]) & (P[:, 1] < top + 0.03) & (P[:, 1] > top - 0.6)
                near = np.minimum.reduce([bed[3] - P[:, 2], bed[1] - P[:, 0]]); dep = top + 0.03 - P[:, 1]; edge = on & (near < dep)
                P[on & ~edge, 1] = top + 0.03; k = edge & (bed[3] - P[:, 2] <= bed[1] - P[:, 0]); P[k, 2] = bed[3] + 0.02; k = edge & ~k; P[k, 0] = bed[1] + 0.02; fric |= on
                if zmin is not None:
                    P[:, 2] = np.maximum(P[:, 2], zmin)
                P[:, 1] = np.maximum(P[:, 1], 0.2)
                if fist is not None:
                    P[pin] += (at + off - P[pin]) * hold
            V = (P - Q) / h; V[fric] *= 0.86
            sp = np.linalg.norm(V, axis=1); V *= np.minimum(1, 14 / np.maximum(sp, 1e-6))[:, None]
    return [[round(float(v), 3) for v in F.ravel()] for F in frames]
