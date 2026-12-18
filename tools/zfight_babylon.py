"""Z-fighting check for prop lists (script.json "props").

zfight_check(props) returns pairs of prop faces that point the same way, lie closer than MIN_GAP studs
and overlap in area, unless something solid sits right in front of every overlapping sample point.
Rotations follow Babylon's order (roll Z, then pitch X, then yaw Y) and one level of `parent`.
Cylinders are checked on their flat caps only; spheres are skipped (never flat-coplanar).
"""
import math
from collections import defaultdict

MIN_GAP = 0.03


def _rx(v, a):
    c, s = math.cos(a), math.sin(a)
    return [v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]]


def _ry(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]]


def _rz(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


def _rot(p, v):
    if p.get("rotZ"):
        v = _rz(v, p["rotZ"])
    if p.get("rotX"):
        v = _rx(v, p["rotX"])
    if p.get("rotY"):
        v = _ry(v, p["rotY"])
    return v


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


class _Ctx:
    def __init__(self, props):
        self.props = props
        self.byid = {p["id"]: p for p in props if "id" in p}
        self.solids = [p for p in props if p.get("alpha") is None and not p.get("glow")
                       and p.get("shape", "box") in ("box", "cylinder")]
        self.frames = {id(p): self._frame(p) for p in props}

    def _frame(self, p):
        axes = [_rot(p, a) for a in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
        c = list(p["pos"])
        if "parent" in p:
            q = self.byid[p["parent"]]
            axes = [_rot(q, a) for a in axes]
            rc = _rot(q, c)
            c = [q["pos"][k] + rc[k] for k in range(3)]
        return c, axes

    def faces(self, p):
        sh = p.get("shape", "box")
        if sh == "sphere":
            return []
        c, ax = self.frames[id(p)]
        s = p["size"]
        out = []
        for k in range(3):
            if sh == "cylinder" and k != 1:
                continue
            u, w = [j for j in range(3) if j != k]
            for sg in (-1, 1):
                n = [sg * ax[k][j] for j in range(3)]
                fc = [c[j] + n[j] * s[k] / 2 for j in range(3)]
                out.append((n, fc, ax[u], s[u] / 2, ax[w], s[w] / 2))
        return out

    def inside(self, p, q, tol):
        c, ax = self.frames[id(p)]
        d = [q[j] - c[j] for j in range(3)]
        loc = [_dot(d, a) for a in ax]
        s = p["size"]
        if p.get("shape") == "cylinder":
            return abs(loc[1]) < s[1] / 2 - tol and (loc[0] / (s[0] / 2)) ** 2 + (loc[2] / (s[2] / 2)) ** 2 < 1
        return all(abs(loc[k]) < s[k] / 2 - tol for k in range(3))


def _quad2d(f, e1, e2, origin, inset):
    n, c, a1, h1, a2, h2 = f
    h1, h2 = max(h1 - inset, 0), max(h2 - inset, 0)
    pts = []
    for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = [c[j] + s1 * h1 * a1[j] + s2 * h2 * a2[j] - origin[j] for j in range(3)]
        pts.append((_dot(q, e1), _dot(q, e2)))
    return pts


def _sat(A, B):
    for poly in (A, B):
        for i in range(4):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % 4]
            nx, ny = y2 - y1, x1 - x2
            if abs(nx) + abs(ny) < 1e-9:
                continue
            pa = [nx * x + ny * y for x, y in A]
            pb = [nx * x + ny * y for x, y in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return False
    return True


def _hidden(ctx, pa, pb, fa, fb):
    n, c, a1, h1, a2, h2 = fa
    Bq = _quad2d(fb, a1, a2, c, 0.0)
    for u in range(9):
        for v in range(9):
            s1, s2 = (u / 8 * 2 - 1) * (h1 - 0.004), (v / 8 * 2 - 1) * (h2 - 0.004)
            e = 1e-4
            if not _sat([(s1 - e, s2 - e), (s1 + e, s2 - e), (s1 + e, s2 + e), (s1 - e, s2 + e)], Bq):
                continue
            q = [c[j] + s1 * a1[j] + s2 * a2[j] + n[j] * 0.02 for j in range(3)]
            if not any(ctx.inside(p, q, -0.002) for p in ctx.solids if p is not pa and p is not pb):
                return False
    return True


def zfight_check(props, min_gap=MIN_GAP):
    """Return [(index_a, index_b, gap, where)] for every z-fighting face pair."""
    ctx = _Ctx(props)
    buckets = defaultdict(list)
    for i, p in enumerate(props):
        for f in ctx.faces(p):
            buckets[tuple(round(v, 2) for v in f[0])].append((i, f))
    bad = []
    for L in buckets.values():
        for a in range(len(L)):
            ia, fa = L[a]
            for b in range(a + 1, len(L)):
                ib, fb = L[b]
                if ia == ib or _dot(fa[0], fb[0]) < 0.999:
                    continue
                d = _dot([fb[1][j] - fa[1][j] for j in range(3)], fa[0])
                if abs(d) >= min_gap:
                    continue
                A = _quad2d(fa, fa[2], fa[4], fa[1], 0.005)
                B = _quad2d(fb, fa[2], fa[4], fa[1], 0.005)
                if _sat(A, B) and not _hidden(ctx, props[ia], props[ib], fa, fb):
                    bad.append((ia, ib, round(d, 4), [round(v, 2) for v in fa[1]]))
    return bad


def report(props, label="z-fight"):
    bad = zfight_check(props)
    for ia, ib, d, where in bad:
        a, b = props[ia], props[ib]
        print(f"[{label}] {ia} {a.get('name', '')} {a['size']}@{a['pos']} vs {ib} {b.get('name', '')} {b['size']}@{b['pos']} gap {d} near {where}")
    print(f"[{label}] {len(bad)} coplanar face pairs, {len(props)} props")
    return bad
