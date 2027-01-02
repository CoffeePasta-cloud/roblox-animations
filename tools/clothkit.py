"""Clothing and hair for the R6 body (rest pose, character studs: feet y 0, torso y 2-4, head y 4-5.13, front +z, the character's left +x).

Wardrobe() collects 3D pieces per joint and a painted atlas, and .save(name) writes assets/medieval/chars/<name>/<joint>.glb + outfit.png and returns the
engine character entry (outfit, accessories, colours)."""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from tools.meshkit import *
import tools.medieval_mats  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIV = {"root": (0, 3, 0), "neck": (0, 4, 0), "lsh": (1.5, 3.65, 0), "rsh": (-1.5, 3.65, 0), "lhip": (.5, 2, 0), "rhip": (-.5, 2, 0)}
HEADR = [(4.01, .511), (4.11, .576), (4.22, .599), (4.82, .599), (4.94, .576), (5.04, .511), (5.10, .414), (5.13, .299), (5.14, 0)]


def headr(y):
    return float(np.interp(y, [a for a, _ in HEADR], [b for _, b in HEADR]))


# ---------- shells round the blocky body ----------
def rrect(hx, hz, r, n=5):
    """rounded rectangle ring, starting at the front middle, going toward +x (counter-clockwise seen from below... consistent outward faces)"""
    r = min(r, hx * .999, hz * .999)
    P = []
    for cx, cz, a0 in ((hx - r, hz - r, 90), (hx - r, -(hz - r), 0), (-(hx - r), -(hz - r), -90), (-(hx - r), hz - r, -180)):
        for k in range(n + 1):
            a = math.radians(a0 - 90 * k / n)
            P.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    # extra points along the straight sides so folds have something to bend
    out = []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]
        out.append(p)
        d = math.dist(p, q)
        k = int(d / .14)
        out += [(p[0] + (q[0] - p[0]) * j / (k + 1), p[1] + (q[1] - p[1]) * j / (k + 1)) for j in range(1, k + 1)]
    return out


def rlathe(hx, hz, r, prof, c=(0, 0), fold=None, crease=40, open_=False, shape=None, n=5):
    """profile [(offset from the body side, y), ...] run round a rounded rectangle. fold(a, i, n_prof) adds to the offset (a: angle round the body);
    shape(x, z, y) -> (x, z) bends the result. Goes outside first (bottom to top), then may come back down the inside."""
    base = rrect(hx, hz, r, n)
    R = []
    for i, (o, y) in enumerate(prof):
        ring = []
        for x, z in rrect_off(base, max(o, -.1)):
            if o < -.1:       # a cap: shrink toward the middle instead of crossing over at the corners
                x, z = x * max(0, hx + o) / (hx - .1), z * max(0, hz + o * hz / hx) / (hz - .1)
            a = math.atan2(x, z)
            k = 1.0
            if fold:
                f = fold(a, i, len(prof))
                l = math.hypot(x, z) or 1
                x, z = x + x / l * f, z + z / l * f
            yy = y(a) if callable(y) else y
            if shape:
                x, z = shape(x, z, yy)
            ring.append((x + c[0], yy, z + c[1]))
        R.append(ring)
    m = loft(R, caps=False, crease=crease)
    # outward? the first face should point away from the axis
    T = m.V[m.F]
    nrm = fnormals(T)
    ctr = T.mean(1) - [c[0], 0, c[1]]
    if prof[1][1] != prof[0][1] and not callable(prof[0][1]) and not callable(prof[1][1]):
        k = len(base) * 2
        s = (nrm[:k, 0] * ctr[:k, 0] + nrm[:k, 2] * ctr[:k, 2]).sum() * (1 if prof[1][1] > prof[0][1] else -1)
        up = prof[1][1] > prof[0][1]
        if ((nrm[:k, 0] * ctr[:k, 0] + nrm[:k, 2] * ctr[:k, 2]).sum() < 0) == up:
            m._flip()
    else:
        if (nrm[:, 0] * ctr[:, 0] + nrm[:, 2] * ctr[:, 2]).sum() < 0:
            m._flip()
    return m


def rrect_off(P, o):
    """push a ring outward by o along its normals"""
    Q = np.array(P)
    t = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    if (n * Q).sum() < 0:
        n = -n
    return [tuple(p) for p in Q + n * o]


TORSO = dict(hx=1.0, hz=.5, r=.13)
LIMB = dict(hx=.5, hz=.5, r=.13)
ARMX, LEGX = 1.5, .5


def band(y0, y1, t=.08, part="torso", side=1, off=.0, bevel=.03, **k):
    """a solid belt / cuff lying on the body: from y0 to y1, t thick, its inner face 'off' away from the body"""
    D, c = (TORSO, (0, 0)) if part == "torso" else (LIMB, ((ARMX if part == "arm" else LEGX) * side, 0))
    o = off + t
    p = [(off - .04, y0), (o - bevel, y0), (o, y0 + bevel), (o, y1 - bevel), (o - bevel, y1), (off - .04, y1)]
    return rlathe(**D, prof=p, c=c, **k)


def sleeve(part, side, prof, **k):
    c = ((ARMX if part == "arm" else LEGX) * side, 0)
    return rlathe(**LIMB, prof=prof, c=c, **k)


def skirt(y_top, y_bot, flare=.35, t=.05, folds=14, depth=.07, off=.05, ragged=0, seed=1, rows=8, hx=1.0, hz=.5, wob=.0, pw=.8, u0=0, u1=1, grow=0):
    """cloth hanging from the waist, flaring out with soft folds; a thin inside surface follows the outside.
    u0..u1 (0 = waist, 1 = hem) cuts a strip out of the same cloth and grow lifts it off: trims that follow every fold"""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    U = [u0 + (u1 - u0) * i / rows for i in range(rows + 1)]
    U2 = U + U[::-1]
    def fld(a, i, n):
        k = U2[i]
        return k * depth * (.7 * math.sin(a * folds + ph[0]) + .3 * math.sin(a * (folds // 2 + 1) + ph[1])) + wob * k * math.sin(a * 2 + ph[2])
    hemy = lambda a: y_bot + (ragged * (.5 * math.sin(a * 11 + ph[3]) + .5 * math.sin(a * 23 + ph[1])) if ragged else 0)
    prof = []
    for u in U:
        prof.append((off + flare * u ** pw + grow, (lambda a, u=u: y_top + (hemy(a) - y_top) * u) if ragged else y_top + (y_bot - y_top) * u))
    inner = [(o - t - 2 * grow, y) for o, y in prof[::-1]]
    P = prof + inner
    if u0 > 0:      # a closed strip
        P = P + [P[0]]
        U2.append(U2[0])
    m = rlathe(hx, hz, .13, P, fold=fld, crease=70)
    T = m.V[m.F]
    nr = fnormals(T)
    k = int(len(nr) * rows / (len(P) - 1))
    if (nr[:k, 0] * T[:k, :, 0].mean(1) + nr[:k, 2] * T[:k, :, 2].mean(1)).sum() < 0:
        m._flip()
    return m


def cape(y_top=3.95, y_bot=.25, w0=1.9, w1=2.6, z0=-.56, z1=-1.0, folds=7, depth=.09, t=.05, nu=36, nv=16, seed=0, hem=0, v=(0, 1)):
    ph = random.Random(seed).uniform(0, 6)
    def f(u, v):
        w = w0 + (w1 - w0) * v ** .8
        x = (u - .5) * w
        d = depth * (.25 + .75 * v) * math.sin(u * 2 * PI * folds / 2 + ph) + depth * .5 * v * math.sin(u * 2 * PI * folds + 1)
        edge = (2 * abs(u - .5)) ** 4
        return (x, y_top + (y_bot - y_top) * v - hem * math.sin(PI * u) * v, z0 + (z1 - z0) * v ** 1.3 + d + .22 * edge * (1 - v))
    return sheet(f, nu, nv, t, v=v)


def boot(side, h=1.05, toe=.16, t=.07, sole=.14, cuff=.0, cufft=.07, x=LEGX):
    """returns [(mesh, role)]: boot body, sole, cuff"""
    def sh(xx, z, y):
        k = max(0, 1 - y / .5)
        k = k * k * (3 - 2 * k)
        return xx, z + (toe * k * max(0, (z + .1) / .6) if z > -.1 else 0)
    c = (x * side, 0)
    body = rlathe(**LIMB, prof=[(t, sole - .02), (t, .3), (t * .95, .5), (t * .8, h * .8), (t * .9, h), (-.03, h)], c=c, shape=lambda a, b, y: sh(a, b, y))
    # a sole: closed underneath
    s = rlathe(**LIMB, prof=[(-.499, -.012), (-.25, -.012), (t + .02, -.012), (t + .05, .02), (t + .05, sole - .03), (t + .02, sole), (-.05, sole)], c=c, shape=lambda a, b, y: sh(a, b, 0)).uvbox()
    out = [(body, "body"), (s, "sole")]
    if cuff:
        cf = rlathe(**LIMB, prof=[(t * .9 + .01, h - cuff), (t + cufft, h - cuff + .03), (t + cufft + .02, h - .03), (t + cufft, h + .02), (-.03, h + .035)], c=c)
        out.append((cf, "cuff"))
    return out


def glove(side, h=.55, t=.055, cuff=.2, flare=.06):
    c = (ARMX * side, 0)
    g = rlathe(**LIMB, prof=[(-.499, 2 - t), (-.25, 2 - t), (-.02, 2 - t), (t, 2 + .05), (t, 2 + h), (-.03, 2 + h)], c=c).uvbox()     # closed underneath, no stretched leather
    out = [(g, "body")]
    if cuff:
        out.append((rlathe(**LIMB, prof=[(t - .02, 2 + h - .06), (t + .045, 2 + h - .04), (t + .05 + flare, 2 + h + cuff), (t + flare, 2 + h + cuff + .02), (-.03, 2 + h + cuff - .02)], c=c), "cuff"))
    return out


def buckle(w=.34, h=.30, t=.05, d=.06):
    """a belt buckle in the xy plane"""
    o = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    i = [(x * (1 - 2 * t / w), y * (1 - 2 * t / h)) for x, y in o]
    m = extrude(o, d, .012, holes=[i])
    return m + box([w * .55, t * .8, d * .7], .01).move(-w * .12, 0, .012)


FEMY = [2, 2.06, 2.4, 2.75, 3.1, 3.49, 4]


def fem(m):
    """squeeze a torso shell to the female torso (full hips and chest, narrow waist at y 2.75)"""
    def f(V):
        y = V[:, 1]
        V[:, 0] *= np.interp(y, FEMY, [1, 1, .84, .72, .84, 1, 1])
        V[:, 2] *= np.interp(y, FEMY, [1, 1, .85, .74, .85, 1, 1])
        return V
    return m.warp(f)


# ---------- armour ----------
def pauldron(s, out=.13, low=3.34, lames=2):
    """a domed shoulder plate with overlapping plates below it"""
    L = [sleeve("arm", s, [(-.02, low + .02), (out - .02, low), (out, low + .03), (out + .02, 3.62), (out, 3.88), (out - .07, 4.03), (-.06, 4.13), (-.25, 4.17), (-.499, 4.18)], crease=60)]
    for i in range(lames):
        y = low - .17 * (i + 1)
        L.append(sleeve("arm", s, [(-.02, y + .01), (out - .045 - i * .02, y), (out - .025 - i * .02, y + .02), (out - .05 - i * .02, y + .21), (-.02, y + .22)]))
    return L


def knee(s, off=.10):
    return extrude([(-.27, -.16), (0, -.27), (.27, -.16), (.30, .06), (.19, .22), (0, .29), (-.19, .22), (-.30, .06)], .09, .035).move(LEGX * s, 1.28, .5 + off)


def gorget(r=.66, y0=3.94, y1=4.13, t=.05):
    return lathe([(r - .03, y0), (r + t + .02, y0), (r + t, y0 + .04), (r + t * .6, y1 - .03), (r + t + .01, y1), (r, y1 + .01), (r - .03, y0)], 40)


def breastplate(y0=2.36, off=.085, ridge=.07, female=False):
    def sh(x, z, y):
        k = max(0, math.sin(PI * min(1, max(0, (y - y0) / (3.95 - y0))) ** .8))
        return x, z + (ridge * k * (1 - min(1, abs(x) / .9)) if z > 0 else 0)
    m = rlathe(**TORSO, prof=[(-.03, y0), (off + .01, y0), (off + .02, y0 + .05), (off, y0 + .12), (off, 2.9), (off + .01, 3.4), (off, 3.75), (off - .05, 3.97), (-.06, 4.035), (-.28, 4.045)], shape=sh, crease=50)
    return fem(m) if female else m


# ---------- hair ----------
def hairline(front, side, back):
    def yb(a):
        c = math.cos(a)
        if c > 0:
            return 4 + side + (front - side) * (c ** .8 if c > .35 else c * 1.233)
        return 4 + side + (back - side) * (-c) ** .8
    return yb


def rim(front, side, back, off, r=.035, n=64, dy=0, grow=0):
    """a tube along the edge of a cap with the same numbers (helmet rim, hat trim, hair band)"""
    yb = hairline(front, side, back)
    P = []
    for i in range(n):
        a = 2 * PI * i / n
        y = yb(a) + dy
        q = headr(max(y, 4.05)) + off + grow
        P.append((q * math.sin(a), y, q * math.cos(a)))
    return tube(P, r, 8, closed=True)


def braid(path, r=.13, n=12, tip=.5):
    """a plait: fat strands crossing left and right along points"""
    P = np.array(path, float)
    U = np.linspace(0, 1, len(P))
    L = []
    for i in range(n):
        u = (i + .5) / n
        p = np.array([np.interp(u, U, P[:, k]) for k in range(3)])
        q = np.array([np.interp(min(1, u + .05), U, P[:, k]) for k in range(3)]) - np.array([np.interp(max(0, u - .05), U, P[:, k]) for k in range(3)])
        q /= np.linalg.norm(q)
        rr = r * (1 - (1 - tip) * u ** 2)
        side = np.cross(q, p * [1, 0, 1] + 1e-6)
        side /= max(np.linalg.norm(side), 1e-6)
        h = np.linalg.norm(P[-1] - P[0]) / n
        for s in (1, -1):
            d = q * .8 - side * s * .6
            d /= np.linalg.norm(d)
            b = np.cross(d, side)
            b /= np.linalg.norm(b)
            m = sphere(rr * .62, max(h * 1.0, rr * .9), rr * .62, 10, 8).basis(np.stack([np.cross(d, b), d, b], 1))
            L.append(fix_out(m.move(*(p + side * s * rr * .42 + q * h * .25 * s))))
    return join(L)


def beard(n=9, spread=82, y0=4.22, y1=3.45, out=.16, w=.17, t=.10, seed=1, sides=.55, off=.05, point=.5):
    """locks hanging from the jaw: longest in the middle (y1), shorter toward the ears"""
    rng = random.Random(seed)
    L = []
    for layer in range(2):
        m = n - layer
        for i in range(m):
            a = -spread + 2 * spread * (i + .0) / (m - 1)
            k = 1 - (abs(a) / spread) ** 2
            yt = y0 + (.34 * (abs(a) / spread) ** 1.6) - layer * .05
            yb = y0 - (y0 - y1) * (sides * (1 - point) + (1 - sides * (1 - point)) * k) + rng.uniform(-.04, .04) + layer * .10
            q, q2 = math.radians(a), math.radians(a * (.75 - .25 * point))
            r0, r1 = headr(4.3) + off - .03 + layer * .05, headr(4.2) + off + out * k + layer * .05
            L.append(lock([(r0 * math.sin(q), yt, r0 * math.cos(q)), (r1 * 1.03 * math.sin(q), yt - (yt - yb) * .35, r1 * 1.03 * math.cos(q)), (r1 * math.sin(q2), yt - (yt - yb) * .7, r1 * math.cos(q2) + .01), (r1 * .96 * math.sin(q2 * .8), yb, r1 * .98 * math.cos(q2 * .8))], w, t, (.5, 1, 1, .9, .6, .06)).tint(lo=.9, hi=1.07))
    return L


def moustache(y=4.36, w=.34, drop=.10, t=.07, curl=0, fat=.085):
    L = []
    for s in SIDES2:
        P = []
        for k in range(5):
            u = k / 4
            a = s * (0.02 + w / .62 * u)
            P.append(((headr(y) + .05 + .02 * math.sin(PI * u)) * math.sin(a), y + .03 * math.sin(PI * u) - drop * u ** 1.5 + curl * u ** 4, (headr(y) + .05 + .02 * math.sin(PI * u)) * math.cos(a)))
        L.append(lock(P, fat, t, (.8, 1.1, 1.1, .9, .5, .06)))
    return L


SIDES2 = (1, -1)


def brows(y=4.80, a0=10, a1=34, w=.085, t=.07, tilt=.05, arch=.03, seed=1, tufts=0):
    """bushy eyebrows standing out from the head; tilt > 0: outer ends up (angry), < 0: worried"""
    L = []
    rng = random.Random(seed)
    for s in SIDES2:
        P = []
        for k in range(5):
            u = k / 4
            a = math.radians(a0 + (a1 - a0) * u) * s
            r = headr(y) + .03
            P.append((r * math.sin(a), y + tilt * (u - .3) + arch * math.sin(PI * u), r * math.cos(a)))
        L.append(lock(P, w, t, (.75, 1.1, 1.1, .9, .6, .1)))
        for i in range(tufts):
            u = (i + .5) / tufts
            a = math.radians(a0 + (a1 - a0) * u) * s
            r = headr(y) + .05
            yy = y + tilt * (u - .3) + arch * math.sin(PI * u)
            L.append(lock([(r * math.sin(a), yy - .02, r * math.cos(a)), ((r + .07) * math.sin(a * 1.1), yy + .06, (r + .07) * math.cos(a * 1.1)), ((r + .12) * math.sin(a * 1.3), yy + .11 + rng.uniform(0, .05), (r + .10) * math.cos(a * 1.3))], .05, .035))
    return L


def scalp(front=.90, side=.45, back=.25, off=.045, seg=40, rows=10, part=None, hole=None):
    """a cap that follows the head; front / side / back: height of the hairline above y 4 (head is 1.13 tall)"""
    yb = hairline(front, side, back)
    V, F = [], []
    ang = [2 * PI * i / seg for i in range(seg)]
    lay = [(0, -.02), (0, off)] + [((k + 1) / rows, off) for k in range(rows - 2)]
    for u, o in lay:
        for a in ang:
            y0 = yb(a)
            y = y0 + (5.10 - y0) * u
            r = headr(y) + o * (1 if y < 5 else 1 - .0 * (y - 5))
            V.append((r * math.sin(a), y + (o * .9 if u > .75 else 0), r * math.cos(a)))
    for r, y in ((.50, 5.09), (.40, 5.125), (.20, 5.14)):       # over the rounded top of the head
        V += [((r + off * .6) * math.sin(a), y + off, (r + off * .6) * math.cos(a)) for a in ang]
    lay += [0, 0, 0]
    V.append((0, 5.145 + off, 0))
    n = seg
    for i in range(len(lay) - 1):
        for j in range(n):
            k = (j + 1) % n
            F += [(i * n + j, i * n + k, (i + 1) * n + k), (i * n + j, (i + 1) * n + k, (i + 1) * n + j)]
    o = (len(lay) - 1) * n
    F += [(o + j, o + (j + 1) % n, len(V) - 1) for j in range(n)]
    m = Mesh(V, F, crease=70)
    uv = []
    P = m.V[m.F]
    for t in P:
        uv.append([(math.atan2(p[0], p[2]) * .6, p[1]) for p in t])
    uv = np.array(uv)
    sp = uv[:, :, 0].max(1) - uv[:, :, 0].min(1) > 1.5
    uv[sp, :, 0] = np.where(uv[sp, :, 0] < 0, uv[sp, :, 0] + 2 * PI * .6, uv[sp, :, 0])
    m.uv = uv
    return m


SEC = [(1, 0), (.7, .62), (0, .9), (-.7, .62), (-1, 0), (-.6, -.5), (0, -.6), (.6, -.5)]


def lock(path, w=.16, t=.075, taper=(.55, 1, 1, .85, .6, .05), sub=14, up=None):
    """one chunky lock of hair along control points (Catmull-Rom), flat side toward the head centre"""
    P = np.array(path, float)
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    pts = []
    seg = len(P) - 1
    for i in range(sub + 1):
        s = i / sub * seg
        k = min(int(s), seg - 1)
        u = s - k
        a, b, c, d = Q[k:k + 4]
        pts.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    pts = np.array(pts)
    tp = np.interp(np.linspace(0, 1, sub + 1), np.linspace(0, 1, len(taper)), taper)
    # section frame: "up" of the section points away from the head's axis
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    V, F, uv = [], [], []
    n = len(SEC)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    for i, (p, tg) in enumerate(zip(pts, T)):
        o = np.array([p[0], (p[1] - 4.55) * .9, p[2]]) if up is None else np.asarray(up, float)
        o = o - tg * (o @ tg)
        o /= max(np.linalg.norm(o), 1e-6)
        s = np.cross(o, tg)
        for a, b in SEC:
            V.append(p + s * a * w * tp[i] + o * b * t * min(1, tp[i] * 1.2))
    for i in range(sub):
        for j in range(n):
            k = (j + 1) % n
            F += [(i * n + j, i * n + k, (i + 1) * n + k), (i * n + j, (i + 1) * n + k, (i + 1) * n + j)]
            uv += [[(j / n * w * 3, L[i]), ((j + 1) / n * w * 3, L[i]), ((j + 1) / n * w * 3, L[i + 1])], [(j / n * w * 3, L[i]), ((j + 1) / n * w * 3, L[i + 1]), (j / n * w * 3, L[i + 1])]]
    for o_, fl in ((0, 1), (sub * n, 0)):
        for j in range(1, n - 1):
            f = (o_, o_ + j, o_ + j + 1)
            F.append(f[::-1] if fl else f)
            uv.append([(0, 0), (.1, 0), (.1, .1)])
    m = fix_out(Mesh(V, F, np.array(uv), 75))
    return m


_JIT = iter(range(10 ** 9))


def flow(a, y1, a0=None, y0=5.05, flick=.1, curl=0, w=.17, t=.08, off=.07, lift=0, **k):
    """a lock that runs over the head from near the crown down to height y1 at angle a (degrees, 0 = front, + = the character's left), its tip flicking out"""
    a0 = a if a0 is None else a0
    off += next(_JIT) % 7 * .012       # neighbours never lie in the same plane
    P = []
    for i in range(5):
        u = i / 4
        an = math.radians(a0 + (a - a0) * u + curl * u * u)
        y = y0 + (y1 - y0) * u ** 1.15
        r = (.16 if i == 0 else headr(max(4.3, y)) + off) + flick * u ** 3
        P.append((r * math.sin(an), (5.16 + off if i == 0 else y + off * (1 - u)) + lift * math.sin(PI * u), r * math.cos(an)))
    return lock(P, w, t, **k)


# ---------- painted clothes ----------
PXS = 128            # pixels per stud in the saved atlas (the engine's layout at 2x)
SS = 2               # drawn this many times bigger
Q = PXS * SS
FABRIC = {}


def texmap(name, w, h, tile):
    if name not in FABRIC:
        im = Image.open(f"{ROOT}/assets/textures/medieval/{name}.jpg").convert("L")
        FABRIC[name] = im
    im = FABRIC[name].resize((max(8, int(tile * Q)),) * 2, Image.LANCZOS)
    out = Image.new("L", (w, h))
    for x in range(0, w, im.width):
        for y in range(0, h, im.height):
            out.paste(im, (x, y))
    return out


PART_W = {"torso": (2, 1), "arm": (1, 1), "leg": (1, 1)}
ROWS = ["torso", "larm", "rarm", "lleg", "rleg"]
SIDES = ["left", "right", "front", "back", "top", "bottom"]     # left = the character's left (+x)


class Paint:
    def __init__(self):
        self.c = {}
        for p in ROWS:
            w = 2 if p == "torso" else 1
            for s in SIDES:
                sz = {"front": (w, 2), "back": (w, 2), "left": (1, 2), "right": (1, 2), "top": (w, 1), "bottom": (w, 1)}[s]
                self.c[p, s] = Image.new("RGBA", (int(sz[0] * Q), int(sz[1] * Q)), (0, 0, 0, 0))

    def px(self, c, x, y):
        return (c.width / 2 + x * Q, c.height - y * Q)

    def parts(self, p):
        return {"arms": ["larm", "rarm"], "legs": ["lleg", "rleg"], "all": ROWS}.get(p, [p])

    def sides(self, s):
        return list(s) if not isinstance(s, str) else {"round": ["front", "left", "back", "right"], "all": SIDES}.get(s, [s])

    def fill(self, part, color, y0=0, y1=2, sides="all", tex="fabric", tile=1.2, k=1.0):
        """cloth from y0 to y1 (studs up from the bottom of the part) with its weave"""
        for p in self.parts(part):
            for s in self.sides(sides):
                c = self.c[p, s]
                a, b = (0, 2) if s in ("top", "bottom") else (y0, y1)
                if s == "top" and y1 < 1.99 or s == "bottom" and y0 > .01:
                    continue
                w, h = c.width, c.height if s in ("top", "bottom") else int(round((b - a) * Q))
                t = np.asarray(texmap(tex, w, h, tile)).astype(float) / 235
                t = 1 + (t - 1) * k
                col = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float)
                im = np.dstack([np.clip(col * t[..., None], 0, 255), np.full((h, w), 255.)]).astype(np.uint8)
                c.paste(Image.fromarray(im, "RGBA"), (0, 0 if s in ("top", "bottom") else c.height - int(round(b * Q))))
        return self

    def shape(self, part, side, pts, color, tex="fabric", tile=1.2, edge=None, ew=.02, alpha=255):
        """a polygon in studs (x from the middle of the face, y from its bottom), cut from cloth"""
        for p in self.parts(part):
            for s in self.sides(side):
                c = self.c[p, s]
                m = Image.new("L", c.size, 0)
                P = [self.px(c, x, y) for x, y in pts]
                ImageDraw.Draw(m).polygon(P, fill=alpha)
                t = np.asarray(texmap(tex, c.width, c.height, tile)).astype(float) / 235
                col = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float)
                im = Image.fromarray(np.dstack([np.clip(col * t[..., None], 0, 255), np.full(t.shape, 255.)]).astype(np.uint8), "RGBA")
                c.paste(im, (0, 0), m)
                if edge:
                    ImageDraw.Draw(c).line(P + [P[0]], fill=edge, width=int(ew * Q), joint="curve")
        return self

    def line(self, part, side, pts, color, w=.03, dash=None, closed=False):
        for p in self.parts(part):
            for s in self.sides(side):
                c = self.c[p, s]
                d = ImageDraw.Draw(c)
                P = [self.px(c, x, y) for x, y in pts]
                if closed:
                    P.append(P[0])
                if not dash:
                    d.line(P, fill=color, width=max(1, int(w * Q)), joint="curve")
                else:
                    for a, b in zip(P, P[1:]):
                        L = math.dist(a, b)
                        n = max(1, int(L / (dash * Q)))
                        for i in range(n):
                            u0, u1 = i / n + .12 / n, i / n + .62 / n
                            d.line([(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0), (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)], fill=color, width=max(1, int(w * Q)))
        return self

    def ring(self, part, y, color, w=.05, dash=None, sides="round"):
        return self.line(part, sides, [(-1.2, y), (1.2, y)], color, w, dash)

    def dot(self, part, side, x, y, r, color, rim=None):
        for p in self.parts(part):
            for s in self.sides(side):
                c = self.c[p, s]
                X, Y = self.px(c, x, y)
                r_ = r * Q
                ImageDraw.Draw(c).ellipse([X - r_, Y - r_, X + r_, Y + r_], fill=color, outline=rim, width=max(1, int(.012 * Q)) if rim else 0)
        return self

    def folds(self, part, n=5, depth=.16, y0=0, y1=2, sides="round", seed=1, slant=.2, wide=.10):
        """soft painted creases: dark streaks with a light edge"""
        rng = random.Random(seed)
        for p in self.parts(part):
            for s in self.sides(sides):
                c = self.c[p, s]
                dk, lt = Image.new("L", c.size, 0), Image.new("L", c.size, 0)
                d, l = ImageDraw.Draw(dk), ImageDraw.Draw(lt)
                W_ = c.width / Q
                for _ in range(max(1, int(n * W_))):
                    x, yy = rng.uniform(-W_ / 2, W_ / 2), rng.uniform(y0, y1)
                    L = rng.uniform(.3, .9) * (y1 - y0) * .6
                    sl = rng.uniform(-slant, slant)
                    pts = [self.px(c, x + sl * u + .04 * math.sin(u * 4 + x * 9), min(y1, max(y0, yy + (u - .5) * L))) for u in np.linspace(0, 1, 9)]
                    wd = rng.uniform(.5, 1) * wide * Q
                    d.line(pts, fill=int(255 * depth * rng.uniform(.6, 1)), width=int(wd), joint="curve")
                    l.line([(a + wd * .9, b) for a, b in pts], fill=int(255 * depth * .7), width=int(wd * .6), joint="curve")
                dk, lt = dk.filter(ImageFilter.GaussianBlur(Q * .028)), lt.filter(ImageFilter.GaussianBlur(Q * .024))
                self._mul(c, dk, lt)
        return self

    def _mul(self, c, dk, lt=None):
        a = np.asarray(c).astype(float)
        k = 1 - np.asarray(dk).astype(float) / 255
        if lt is not None:
            k = k + np.asarray(lt).astype(float) / 255 * .7
        a[..., :3] = np.clip(a[..., :3] * k[..., None], 0, 255)
        c.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))

    def shade(self, part="all", edge=.16, low=.14):
        """darker toward the edges and the bottom of each face, so the blocks read as rounded cloth"""
        for p in self.parts(part):
            for s in self.sides("round"):
                c = self.c[p, s]
                yy, xx = np.mgrid[0:c.height, 0:c.width].astype(float)
                u = np.abs(xx / c.width - .5) * 2
                k = edge * np.clip((u - .6) / .4, 0, 1) ** 2 + low * np.clip((yy / c.height - .55) / .45, 0, 1) ** 1.6
                self._mul(c, Image.fromarray((k * 255).astype(np.uint8)))
        return self

    def grime(self, part, k=.25, y0=0, y1=.8, color=(80, 58, 38), seed=3):
        r = np.random.default_rng(seed)
        for p in self.parts(part):
            for s in self.sides("round"):
                c = self.c[p, s]
                n = Image.fromarray((r.random((int(c.height / Q * 9), int(c.width / Q * 9))) * 255).astype(np.uint8)).resize(c.size, Image.BICUBIC)
                yy = 2 - np.mgrid[0:c.height, 0:c.width][0] / Q
                m = np.clip((np.asarray(n) / 255 - .35) * 2, 0, 1) * np.clip((y1 - yy) / (y1 - y0 + 1e-6), 0, 1) * k
                a = np.asarray(c).astype(float)
                a[..., :3] = a[..., :3] * (1 - m[..., None]) + np.array(color) * m[..., None]
                c.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))
        return self

    def atlas(self):
        G, SL = 8 * PXS // 64, 144 * PXS // 64
        A = np.zeros((SL * 5, SL * 6, 4), np.uint8)
        for ri, p in enumerate(ROWS):
            for s in SIDES:
                c = np.asarray(self.c[p, s].resize((self.c[p, s].width // SS, self.c[p, s].height // SS), Image.LANCZOS))
                if s == "front":
                    col, t = 5, c[::-1]
                elif s == "back":
                    col, t = 4, c[::-1, ::-1]
                elif s == "left":
                    col, t = 1, c[::-1, ::-1].transpose(1, 0, 2)
                elif s == "right":
                    col, t = 0, c[::-1].transpose(1, 0, 2)
                elif s == "top":
                    col, t = 3, c.transpose(1, 0, 2)
                else:
                    col, t = 2, c.transpose(1, 0, 2)
                t = np.pad(t, ((G, G), (G, G), (0, 0)), mode="edge")
                A[ri * SL:ri * SL + t.shape[0], col * SL:col * SL + t.shape[1]] = t
        A[..., :3] = np.round(255 * (A[..., :3] / 255.0) ** .68)       # the engine darkens textures more than plain colours: this makes painted cloth match the same colour on a mesh
        return Image.fromarray(A, "RGBA")


class Wardrobe:
    def __init__(self, name, skin="#F0C49A", female=False):
        self.name, self.skin, self.female = name, skin, female
        self.m = {j: Model() for j in PIV}
        self.p = Paint()
        self.extra = {}      # accessory name -> (joint, Model, options)

    def add(self, joint, mesh, material):
        self.m[joint].add(mesh, material)
        return self

    def both(self, kind, f, material):
        """f(side) for the left (+1) and right (-1) arm or leg"""
        for s, j in ((1, "lsh" if kind == "arm" else "lhip"), (-1, "rsh" if kind == "arm" else "rhip")):
            self.add(j, f(s), material)
        return self

    def part(self, key, joint):
        """a separate accessory (own show times or wind)"""
        if key not in self.extra:
            self.extra[key] = (joint, Model(), {})
        return self.extra[key][1]

    def save(self, check=True):
        d = f"/assets/medieval/chars/{self.name}"
        os.makedirs(ROOT + d, exist_ok=True)
        self.p.atlas().save(f"{ROOT}{d}/outfit.png")
        acc = []
        for j, m in self.m.items():
            if m.parts:
                if check:
                    zfight(m, name=f"{self.name}.{j}", limit=6)
                m.save(f"{d}/{j}.glb", PIV[j])
                acc.append({"file": f"{d}/{j}.glb", "joint": j, "at": [0, 0, 0]})
        ex = {}
        for k, (j, m, o) in self.extra.items():
            if check:
                zfight(m, name=f"{self.name}.{k}", limit=6)
            m.save(f"{d}/{k}.glb", PIV[j])
            ex[k] = {"file": f"{d}/{k}.glb", "joint": j, "at": [0, 0, 0], **o}
        tot = sum(m.tris() for m in self.m.values()) + sum(m.tris() for _, m, _ in self.extra.values())
        entry = {"outfit": f"{d}/outfit.png", "body": "female" if self.female else "male", "colors": {k: self.skin for k in ("head", "arms", "torso", "legs", "skin")},
                 "accessories": acc, "extra": ex}
        json.dump(entry, open(f"{ROOT}{d}/char.json", "w"), indent=1)
        print(f"[{self.name}] {tot} triangles")
        return entry
