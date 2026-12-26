"""Shared by the daily-life prop makers: where the files go, and running the makers side by side."""
import math
import os
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *  # noqa: E402,F403

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "props", "daily"); os.makedirs(OUT, exist_ok=True)


def sv(name, *parts):
    save(os.path.join(OUT, name + ".glb"), *parts)


def lifted(im, g=1.0):
    """A picture for a painted part: its colours come out like the painted ones (g > 1 brightens)."""
    return im.convert("RGB").point([round(255 * (i / 255) ** (1 / g)) for i in range(256)] * 3)


def flatten(f, kz):
    return lambda P: f(P * [1, 1, 1 / kz]) * min(1, kz)


def leaves(q, n, at, s, cols, up=.6):
    """n little pointed leaves at places at(): herbs, plants."""
    P, N, C, I = [], [], [], []
    for _ in range(n):
        c = A(at()); d = A([q.gauss(0, 1), q.gauss(0, .5) + up * .5, q.gauss(0, 1)]); d /= np.linalg.norm(d); w = np.cross(d, [0, 1, .2]); w /= np.linalg.norm(w); m = np.cross(w, d); L = s * q.uniform(.7, 1.3); b = len(P); k = rgb(q.choice(cols)) * q.uniform(.85, 1.1); pts = [c, c + d * L * .5 + w * L * .32 + m * L * .10, c + d * L, c + d * L * .5 - w * L * .32 + m * L * .10]; m = m if m[1] > 0 else -m
        for t, sg in ((1, 1), (2, -1)):
            P += [p - m * 1e-3 * (sg < 0) for p in pts]; N += [m * sg] * 4; C += [k, k * 1.08, k * .92, k * 1.08]
        up_ = np.dot(np.cross(pts[1] - pts[0], pts[2] - pts[0]), m) > 0; T1, T2 = [0, 1, 2, 0, 2, 3], [0, 2, 1, 0, 3, 2]; I += [b + i for i in (T1 if up_ else T2)] + [b + 4 + i for i in (T2 if up_ else T1)]
    return surf(P, N, np.zeros((len(P), 2)), I, np.clip(A(C), 0, 1))


def slab(lo, hi, col="#FFFFFF", img=None, **look):
    """A plain box from lo to hi, flat faces (pages, panels)."""
    (a, b, c), (d, e, f) = lo, hi; Q = [((a, b, f), (d, b, f), (d, e, f), (a, e, f)), ((d, b, c), (a, b, c), (a, e, c), (d, e, c)), ((d, b, f), (d, b, c), (d, e, c), (d, e, f)), ((a, b, c), (a, b, f), (a, e, f), (a, e, c)), ((a, e, f), (d, e, f), (d, e, c), (a, e, c)), ((a, b, c), (d, b, c), (d, b, f), (a, b, f))]
    P, N, UV, I = [], [], [], []
    for q in Q:
        n = np.cross(A(q[1]) - A(q[0]), A(q[2]) - A(q[0])); k = len(P); P += q; N += [n / np.linalg.norm(n)] * 4; UV += [(0, 1), (1, 1), (1, 0), (0, 0)]; I += [k, k + 1, k + 2, k, k + 2, k + 3]
    return surf(P, N, UV, I, col, img, **look)


def foliage(q, blob, pts, s, cols, shade="#5A2A12", droop=0.0, **look):
    """Leaf cards at pts on a crown (its distance function gives the normals, so it shades softly as one mass)."""
    e = .05; G = np.stack([blob(pts + e * np.eye(3)[i]) - blob(pts - e * np.eye(3)[i]) for i in range(3)], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); n = len(pts)
    r = np.random.default_rng(q.randrange(9999)); d = r.normal(size=(n, 3)) + G * .8 - [0, droop, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; w = np.cross(d, r.normal(size=(n, 3)) * .6 + G); w /= np.linalg.norm(w, axis=1)[:, None]; L = (s * r.uniform(.7, 1.3, n))[:, None]
    P = np.stack([pts - d * L * .5, pts + w * L * .36, pts + d * L * .5, pts - w * L * .36], 1).reshape(-1, 3); pal = A([rgb(c) for c in cols]); y = pts[:, 1]; h = (y - y.min()) / np.ptp(y); c = pal[r.integers(0, len(pal), n)] * r.uniform(.86, 1.10, n)[:, None] * (.70 + .36 * h)[:, None]
    C = np.repeat(np.clip(c, 0, 1), 4, 0) * np.tile([.86, 1.0, 1.08, 1.0], n)[:, None]; b = np.arange(n) * 4; return surf(P, np.repeat(G, 4, 0), np.zeros((4 * n, 2)), np.concatenate([np.stack([b, b + 1, b + 2], 1), np.stack([b, b + 2, b + 3], 1)]), np.clip(C, 0, 1), two=True, **look)


def scatter(q, f, n, lo, hi, off=0.0):
    """n points on the surface of f (moved out by off)."""
    r = np.random.default_rng(q.randrange(9999)); lo, hi = A(lo), A(hi); P = r.uniform(lo, hi, (n * 30, 3)); P = P[np.abs(f(P)) < .6]
    for _ in range(6):
        e = .02; G = np.stack([f(P + e * np.eye(3)[i]) - f(P - e * np.eye(3)[i]) for i in range(3)], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); P = P - (f(P) - off * r.uniform(-1, 1, len(P)))[:, None] * G * .8
    return P[:n]


def run(*fns):
    want = sys.argv[1:]; fns = [f for f in fns if not want or f.__name__ in want]
    with ProcessPoolExecutor(4) as ex:
        for f, j in [(f, ex.submit(f)) for f in fns]:
            if j.exception():
                print("FAILED", f.__name__, repr(j.exception())); traceback.print_exception(j.exception(), limit=-3)
