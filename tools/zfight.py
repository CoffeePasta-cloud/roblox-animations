"""Z-fighting check for a list of props (from shorts/classroom/build_script.py).
zfight_check(props) -> [(ia, ib, gap, where)]: two faces pointing the same way, closer than MIN_GAP and overlapping."""
import math

MIN_GAP = 0.03
_S = {}


def rot_y(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]]


def rot_x(v, a):
    c, s = math.cos(a), math.sin(a)
    return [v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]]


def rot_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


def world(p, v):
    """Local vector of prop p -> world vector (rotation only), following Babylon's X, Y, Z order and parent."""
    v = rot_x(v, p.get("rotX", 0)) if p.get("rotX") else v
    v = rot_y(v, p.get("rotY", 0)) if p.get("rotY") else v
    v = rot_z(v, p.get("rotZ", 0)) if p.get("rotZ") else v
    return v




def frame(p):
    """World centre and 3 world axes of prop p."""
    axes = [world(p, a) for a in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
    c = p["pos"]
    if "parent" in p:
        q = _S["byid"][p["parent"]]
        axes = [world(q, a) for a in axes]
        c = [q["pos"][k] + world(q, c)[k] for k in range(3)]
    return c, axes


def faces(p):
    sh = p.get("shape", "box")
    if sh == "sphere":
        return []
    c, ax = frame(p)
    s = p["size"]
    out = []
    for k in range(3):
        if sh == "cylinder" and k != 1:
            continue                      # curved side: never flat-coplanar
        u, w = [j for j in range(3) if j != k]
        for sg in (-1, 1):
            n = [sg * ax[k][j] for j in range(3)]
            fc = [c[j] + n[j] * s[k] / 2 for j in range(3)]
            out.append((n, fc, ax[u], s[u] / 2, ax[w], s[w] / 2))
    return out


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def quad2d(f, e1, e2, origin, inset):
    n, c, a1, h1, a2, h2 = f
    h1, h2 = max(h1 - inset, 0), max(h2 - inset, 0)
    pts = []
    for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = [c[j] + s1 * h1 * a1[j] + s2 * h2 * a2[j] - origin[j] for j in range(3)]
        pts.append((dot(q, e1), dot(q, e2)))
    return pts


def sat(A, B):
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


def visible(p):
    return p.get("alpha") is None or True




def inside(p, q, tol=0.0):
    c, ax = frame(p)
    d = [q[j] - c[j] for j in range(3)]
    loc = [dot(d, a) for a in ax]
    s = p["size"]
    if p.get("shape") == "cylinder":
        return abs(loc[1]) < s[1] / 2 - tol and (loc[0] / (s[0] / 2)) ** 2 + (loc[2] / (s[2] / 2)) ** 2 < 1
    return all(abs(loc[k]) < s[k] / 2 - tol for k in range(3))


def hidden(ia, ib, fa, fb):
    """True when every sample point of the overlap of faces fa and fb has something solid right in front of it."""
    n, c, a1, h1, a2, h2 = fa
    Bq = quad2d(fb, a1, a2, c, 0.0)
    pts = 0
    for u in range(9):
        for v in range(9):
            s1, s2 = (u / 8 * 2 - 1) * (h1 - 0.004), (v / 8 * 2 - 1) * (h2 - 0.004)
            if not sat([(s1 - 1e-4, s2 - 1e-4), (s1 + 1e-4, s2 - 1e-4), (s1 + 1e-4, s2 + 1e-4), (s1 - 1e-4, s2 + 1e-4)], Bq):
                continue
            pts += 1
            q = [c[j] + s1 * a1[j] + s2 * a2[j] + n[j] * 0.02 for j in range(3)]
            if not any(inside(p, q, -0.002) for p in _S["solids"] if p is not _S["props"][ia] and p is not _S["props"][ib]):
                return False
    return True


def zfight_check(PROPS):
    _S["props"] = PROPS
    _S["byid"] = {p["id"]: p for p in PROPS if "id" in p}
    _S["solids"] = [p for p in PROPS if p.get("alpha") is None and p.get("shape", "box") in ("box", "cylinder")]
    F = []
    for i, p in enumerate(PROPS):
        for f in faces(p):
            F.append((i, f))
    bad = []
    # bucket by rounded normal for speed
    from collections import defaultdict
    buckets = defaultdict(list)
    for i, f in F:
        key = tuple(round(v, 2) for v in f[0])
        buckets[key].append((i, f))
    for key, L in buckets.items():
        for a in range(len(L)):
            ia, fa = L[a]
            na, ca = fa[0], fa[1]
            for b in range(a + 1, len(L)):
                ib, fb = L[b]
                if ia == ib:
                    continue
                if dot(na, fb[0]) < 0.999:
                    continue
                d = dot([fb[1][j] - ca[j] for j in range(3)], na)
                if abs(d) >= MIN_GAP:
                    continue
                e1 = fa[2]
                e2 = fa[4]
                A = quad2d(fa, e1, e2, ca, 0.005)
                B = quad2d(fb, e1, e2, ca, 0.005)
                if sat(A, B) and not hidden(ia, ib, fa, fb):
                    bad.append((ia, ib, round(d, 4), [round(v, 2) for v in ca] + [tuple(round(v, 2) for v in na)]))
    return bad

