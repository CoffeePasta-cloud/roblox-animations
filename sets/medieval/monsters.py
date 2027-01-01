"""The monsters. Every one is modelled from scratch: real fur (thousands of bent, tapering locks with a dark root and a light tip), wet eyes with lids.
.venv/bin/python sets/medieval/monsters.py [name ...]"""
from sets.medieval.places import *

mat("vc", "#FFFFFF", flat=.35)                     # colour comes from the vertices
mat("vc_wet", "#FFFFFF", flat=.45, spec=.55, power=60)
mat("fur_vc", "#FFFFFF", flat=.34, spec=.05)
mat("spirit_vc", "#FFFFFF", flat=.62, spec=.05)
mat("shine", "#FFFFFF", unlit=True, noShadow=True)
mat("ink", "#1B1730", flat=.3, spec=.25)
mat("gel", "#FFFFFF", flat=.42, spec=.9, power=90, blend=True, alpha=.66, prepass=True)
mat("gel_in", "#FFFFFF", flat=.55, spec=.1)
mat("bubble", "#D9F4FF", flat=.7, spec=.4)
mat("horn_vc", "#FFFFFF", flat=.25, spec=.3, power=40)
mat("wisp", "#8FF0FF", unlit=True, glow=True, noShadow=True)
mat("rune", "#5CFFE0", unlit=True, glow=True, noShadow=True)
RGB = lambda h: hexrgb(h)


def smooth(P, n=40):
    """a smooth curve through points (Catmull-Rom)"""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    o = []
    for t in np.linspace(0, len(P) - 1, n):
        i = min(int(t), len(P) - 2)
        u = t - i
        a, b, c, d = Q[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)


def paint(mesh, f):
    """f(points (n, 3)) -> rgb"""
    T = mesh.V[mesh.F]
    mesh.col = np.asarray(f(T.reshape(-1, 3)), float).reshape(-1, 3, 3)
    return mesh


def ramp(v, *stops):
    """colours along v: (value, '#hex') stops"""
    s = [a for a, _ in stops]
    c = np.array([RGB(h) for _, h in stops])
    return np.stack([np.interp(v, s, c[:, k]) for k in range(3)], -1)


def fur(m, base, n, L, W, colors, flow, keep=None, lift=.45, seed=1, mt="fur_vc", curl=.25, soft=.68, sink=.12, size=None):
    """n locks over a mesh. colors(p) -> (root, tip) rgb; flow(p) -> the way the hair lies; keep(p) -> bool; size(p) -> length factor"""
    rng = np.random.default_rng(seed)
    T = base.V[base.F]
    fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ar = np.linalg.norm(fn, axis=1)
    vn = np.zeros_like(base.V)
    for k in range(3):
        np.add.at(vn, base.F[:, k], fn)
    # the same point can be there twice (seams): add their normals together
    key = np.unique(np.round(base.V, 4), axis=0, return_inverse=True)[1].reshape(-1)
    s = np.zeros((key.max() + 1, 3))
    np.add.at(s, key, vn)
    vn = s[key]
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9
    f = rng.choice(len(T), n, p=ar / ar.sum())
    u, v = rng.random(n), rng.random(n)
    k = u + v > 1
    u[k], v[k] = 1 - u[k], 1 - v[k]
    w = np.stack([1 - u - v, u, v], 1)[..., None]
    P = (T[f] * w).sum(1)
    N = (vn[base.F[f]] * w).sum(1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if keep is not None:
        q = keep(P)
        P, N = P[q], N[q]
    n = len(P)
    D = np.asarray(flow(P), float) + rng.normal(0, .28, (n, 3))
    D -= (D * N).sum(1, keepdims=True) * N
    D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    S = np.cross(N, D)
    le = L * rng.uniform(.7, 1.25, n) * (size(P) if size is not None else 1)
    wi = W * rng.uniform(.8, 1.25, n) * np.sqrt(le / L)
    cu = rng.normal(0, curl, n)
    root, tip = colors(P)
    root, tip = np.broadcast_to(root, (n, 3)) * rng.uniform(.9, 1.08, (n, 1)), np.broadcast_to(tip, (n, 3)) * rng.uniform(.93, 1.05, (n, 1))
    ts, ws = (0, .3, .65, 1), (.85, 1.1, .78, 0)
    R, C = [], []
    for t, q in zip(ts, ws):
        c = P + N * (le * (lift * (t - .35 * t * t) - sink * (1 - t)))[:, None] + D * (le * t ** 1.25)[:, None] + S * (le * cu * t * t)[:, None]
        ring = [c + S * (wi * q)[:, None], c + N * (wi * q * .5)[:, None] - D * (wi * q * .2)[:, None], c - S * (wi * q)[:, None], c - N * (wi * q * .4)[:, None]]
        R.append(np.stack(ring, 1))
        C.append(root + (tip - root) * (t ** .8))
    R = np.stack(R, 1)                       # n, rings, 4, 3
    tr, tn, tc = [], [], []
    ax = np.stack([S, N, -S, -N], 1)         # outward of the 4 corners
    for i in range(3):
        for a in range(4):
            b = (a + 1) % 4
            quad = ((i, a), (i + 1, a), (i + 1, b), (i, b))
            for tri in ((0, 1, 2), (0, 2, 3)):
                if i == 2 and tri == (0, 1, 2):
                    continue
                tr.append(np.stack([R[:, quad[j][0], quad[j][1]] for j in tri], 1))
                tn.append(np.stack([ax[:, quad[j][1]] * (1 - soft) + N * soft for j in tri], 1))
                tc.append(np.stack([C[quad[j][0]] for j in tri], 1))
    tr, tn, tc = np.concatenate(tr), np.concatenate(tn), np.concatenate(tc)
    g = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])
    flip = (g * tn.mean(1)).sum(1) < 0
    for A in (tr, tn, tc):
        A[flip] = A[flip][:, ::-1]
    tn /= np.linalg.norm(tn, axis=2, keepdims=True) + 1e-9
    m.parts.setdefault(mt, []).append((tr, tn, np.zeros((len(tr), 3, 2)), tc))


def cap(r, b0, b1, nu=28, nv=8):
    """part of a sphere round +z, angles b0..b1 from the axis"""
    g = grid(lambda u, v: (r * math.sin(b0 + (b1 - b0) * v) * math.cos(2 * PI * u), r * math.sin(b0 + (b1 - b0) * v) * math.sin(2 * PI * u), r * math.cos(b0 + (b1 - b0) * v)), nu, nv)
    n = fnormals(g.V[g.F])
    if (n * g.V[g.F].mean(1)).sum() < 0:
        g.flip()
    return g


def eye(m, pos, r, yaw=0, pitch=0, roll=0, iris=("#3A1E0A", "#C26A12", "#FFC23A"), pupil="round", look=(0, 0), lid=None, lidcol="#5E4C93", white="#FFFDF6", iris_b=.78, lower=None, flat=1.0):
    """a wet eye looking along +z (then turned). lid: how far down the upper lid comes, in degrees from straight up (90 = half shut); roll tips it"""
    q = Model()
    q.add(paint(sphere(r, seg=28, rings=18), lambda P: ramp(P[:, 1] / r, (-1, white), (.4, white), (1, "#B9B2C8"))), "vc_wet")
    I = cap(r * 1.018, 0, iris_b, 32, 12)
    paint(I, lambda P: ramp(np.arccos(np.clip(P[:, 2] / (r * 1.018), -1, 1)) + .10 * np.clip(P[:, 1] / r, -1, 1), (0, iris[1]), (iris_b * .55, iris[2]), (iris_b * .82, iris[1]), (iris_b, iris[0])))
    lx, ly = look
    q.add(I.rot(-ly, lx, 0), "vc_wet")
    p = cap(r * 1.036, 0, iris_b * .56, 24, 5)
    if pupil == "slit":
        p.scale(.34, 1.25, 1)
        p.V[:, 2] = np.sqrt(np.maximum(0, (r * 1.036) ** 2 - p.V[:, 0] ** 2 - p.V[:, 1] ** 2))
    q.add(p.rot(-ly, lx, 0), "ink")
    for a, b, s in ((20, 24, .17), (-20, -16, .08)):
        q.add(sphere(r * s, r * s, r * .05, 14, 8).move(0, 0, r * 1.055).rot(-a - ly * .6, b * .8 + lx * .6, 0), "shine")
    if lid:
        q.add(paint(cap(r * 1.10, 0, math.radians(lid), 30, 9).rot(-90, 0, 0), lambda P: np.tile(RGB(lidcol), (len(P), 1)) * (.86 + .2 * np.clip(P[:, 1:2] / r, 0, 1))), "vc")
        b = math.radians(lid)
        q.add(paint(torus(r * 1.09 * math.sin(b), r * .065, 30, 8).move(0, r * 1.09 * math.cos(b), 0), lambda P: np.tile(RGB(lidcol) * .55, (len(P), 1))), "vc")
    if lower:
        q.add(paint(cap(r * 1.09, 0, math.radians(lower), 30, 7).rot(90, 0, 0), lambda P: np.tile(RGB(lidcol) * .92, (len(P), 1))), "vc")
    R = rotm(0, yaw, 0) @ rotm(-pitch, 0, 0) @ rotm(0, 0, roll) @ np.diag([1, 1, flat])
    Rn = rotm(0, yaw, 0) @ rotm(-pitch, 0, 0) @ rotm(0, 0, roll)
    for k, L in q.parts.items():
        for T, N, uv, C in L:
            m.parts.setdefault(k, []).append((T @ R.T + pos, N @ Rn.T, uv, C))


def horn(path, r, ridges=9, cols=("#5A4636", "#C9B48C", "#F4E8CC"), n=34, tip=.06):
    """a ridged horn along a smooth path"""
    P = smooth(path, n)
    t = np.linspace(0, 1, n)
    tp = (1 - t) ** .75 * (1 + .07 * np.sin(t * ridges * 2 * PI) * (1 - t)) + tip * t
    h = tube([tuple(p) for p in P], r, 14, taper=list(tp))
    def c(Q):
        i = np.argmin(((Q[:, None] - P[None]) ** 2).sum(-1), 1)
        return ramp(t[i], (0, cols[0]), (.35, cols[1]), (1, cols[2])) * (1 - .16 * (np.sin(t[i] * ridges * 2 * PI) < -.2))[:, None]
    return paint(h, c)


# ---------------------------------------------------------------- Pudding, the blue slime
def slime_r(y):
    P = smooth([(.86, 0), (1.03, .05), (1.01, .16), (1.0, .34), (.955, .55), (.83, .76), (.62, .94), (.36, 1.08), (.17, 1.19), (.085, 1.31), (.05, 1.42), (.0, 1.47)], 60)
    return P


def pudding(eyes=True):
    """a blue slime with a curl on top; his eyes are always shut, calm as a pond. About 2 wide, 1.45 tall, front +z"""
    m = Model()
    prof = slime_r(0)
    def bend(V):
        k = np.clip((V[:, 1] - .98) / .5, 0, 1)
        V[:, 0] += .26 * k ** 1.7
        V[:, 1] -= .10 * k ** 2.5
        th = np.arctan2(V[:, 0], V[:, 2])
        low = np.clip(1 - V[:, 1] / .22, 0, 1)             # the edge on the floor is a little wavy
        s = 1 + low * (.045 * np.sin(th * 5 + .6) + .03 * np.sin(th * 8))
        V[:, 0] *= s
        V[:, 2] *= s * .94
        return V
    body = lathe([(0, 0)] + [tuple(p) for p in prof[:-1]] + [(0, prof[-1][1])], 48, crease=180).warp(bend)
    paint(body, lambda P: ramp(P[:, 1], (0, "#0F5FD6"), (.25, "#1E82F2"), (.7, "#38A4FF"), (1.1, "#6CC6FF"), (1.45, "#BFEBFF")))
    m.add(body, "gel")
    core = lathe([(0, .05)] + [(p[0] * .93, .05 + p[1] * .93) for p in prof[:-1]] + [(0, .05 + prof[-1][1] * .93)], 40, crease=180).warp(bend)
    m.add(paint(core, lambda P: ramp(P[:, 1], (0, "#0B49B4"), (.35, "#1C74E2"), (.8, "#3DA2FA"), (1.15, "#8AD6FF"))), "gel_in")
    for x, y, z, r in ((.52, .62, .50, .075), (.66, .44, .42, .045), (.60, .78, .30, .05), (-.70, .30, .42, .06), (-.34, .86, .42, .045), (.30, .22, .78, .04), (-.55, .66, -.45, .07), (.1, .95, -.3, .06), (.3, 1.0, .18, .04)):
        q = np.array([x, y, z * .94]); k = (np.interp(y, prof[:50, 1], prof[:50, 0]) * .935) / math.hypot(x, z)
        m.add(sphere(r * .75, seg=14, rings=10).move(x * k, y, z * k * .94), "bubble")
    def on(x, y, o=.0):
        """a point on the front of the skin"""
        r = np.interp(y, prof[:50, 1], prof[:50, 0]) + o
        return (x, y, .94 * math.sqrt(max(0, r * r - x * x)))
    if eyes:
        for s in (1, -1):
            A = [on(s * .36 + .165 * math.cos(a), .605 + .115 * math.sin(a), .014) for a in np.linspace(PI * 1.04, PI * 1.96, 17)]      # lids resting: a soft bowl
            m.add(tube(A, .036, 10, taper=[.45 + .6 * math.sin(PI * (i + .6) / 17.2) for i in range(17)]), "ink")
            m.add(grid_patch(on, s * .60, .425, .105, .058), "blush")
        A = [on(.075 * math.cos(a), .455 + .05 * math.sin(a), .012) for a in np.linspace(PI * 1.05, PI * 1.95, 11)]
        m.add(tube(A, .022, 8, taper=[.5 + .5 * math.sin(PI * (i + .6) / 11.2) for i in range(11)]), "ink")
    m.add(grid_patch(on, -.40, .865, .15, .055, 24), "shine")
    m.add(grid_patch(on, -.605, .735, .045, .032, 30), "shine")
    return m


def grid_patch(on, x, y, a, b, tip=0, o=.016):
    """an oval lying on the skin"""
    t = math.radians(tip)
    def f(u, v):
        p, q = a * v * math.cos(2 * PI * u), b * v * math.sin(2 * PI * u)
        return on(x + p * math.cos(t) - q * math.sin(t), y + p * math.sin(t) + q * math.cos(t), o)
    g = grid(f, 24, 4)
    if fnormals(g.V[g.F])[:, 2].sum() < 0:
        g.flip()
    return g


mat("blush", "#FF9FC6", flat=.7)


# ---------------------------------------------------------------- Puff, the smallest prisoner
def puffball(ball=True):
    m = Model()
    R, cy = .60, .74
    b = sphere(R, seg=36, rings=24).move(0, cy, 0)
    paint(b, lambda P: ramp(P[:, 1], (.2, "#F58FB6"), (1.3, "#FFC6DA")))
    m.add(b, "vc")
    c = np.array([0, cy, 0])
    def face(P):
        x, y, z = (P - c).T
        return ~((z > .18) & ((x / .47) ** 2 + ((y - .0) / .30) ** 2 < 1))
    def col(P):
        y = (P[:, 1] - cy) / R
        side = np.abs(P[:, 0]) / R
        return ramp(y, (-1, "#C64C86"), (0, "#E8689E"), (1, "#F07FB0")), ramp(y + .25 * np.sin(P[:, 0] * 9) * .6 - .2 * side, (-1, "#FF9CC6"), (-.1, "#FFC3DC"), (.55, "#FFE3EC"), (1, "#FFF6E8"))
    def flow(P):
        d = (P - c) * [.9, .0, .9]
        out = np.stack([P[:, 0] * 1.2, -.55 - .2 * (P[:, 1] - cy), np.where(P[:, 2] > .1, .15, -.5)], 1)
        ring = np.exp(-(((P[:, 0]) / .5) ** 2 + ((P[:, 1] - cy) / .36) ** 2 - 1) ** 2 * 2)[:, None] * (P[:, 2:3] > .1)     # round the face the fur lies outward
        return out * (1 - ring) + ring * np.stack([P[:, 0] * 2.2, (P[:, 1] - cy) * 2.2, P[:, 2] * 0], 1)
    fur(m, b, 3000, .30, .040, col, flow, face, lift=.55, seed=3, size=lambda P: .75 + .45 * np.clip((P[:, 1] - cy) / R, -.6, 1))
    # tuft on the crown
    top = sphere(.16, .07, .14, 14, 8).move(0, cy + R - .03, .04)
    fur(m, top, 130, .33, .045, lambda P: (RGB("#F07FB0"), RGB("#FFF3DC")), lambda P: np.stack([P[:, 0] * 6, P[:, 0] * 0 + .2, P[:, 0] * 0 - .6], 1), None, lift=.85, seed=5, curl=.5)
    for s in (1, -1):
        eye(m, (s * .215, cy + .07, .44), .20, s * 15, 4, -s * 16, iris=("#3A1650", "#8A3FC0", "#E08CFF"), look=(-s * 9, 2), lid=34, lidcol="#F490B8", iris_b=.92, flat=.72)
        m.add(horn([(s * .22, cy + .48, .10), (s * .36, cy + .66, .10), (s * .44, cy + .84, .04), (s * .36, cy + .98, -.02)], .085, 6, ("#8A5A78", "#F3D9C2", "#FFF9EE")), "horn_vc")
        # ears: soft leaves, hanging
        def ear(u, v, s=s):
            w = .135 * math.sin(PI * min(1, v * .93 + .07)) ** .7
            return (s * (.50 + .42 * v - .05 * v * v), cy + .30 - .10 * v - .38 * v * v, -.02 + (u - .5) * 2 * w + .07 * math.cos((u - .5) * PI) * (1 - v * .5) * 0)
        e = sheet(ear, 10, 12, .045)
        m.add(paint(e, lambda P: ramp(np.abs(P[:, 0]), (.5, "#F07FB0"), (.95, "#FFD0DF"))), "vc")
        fur(m, e, 150, .15, .028, lambda P: (RGB("#F07FB0"), RGB("#FFE6EE")), lambda P, s=s: np.tile([s * .6, -.8, 0], (len(P), 1)), None, lift=.25, seed=7 + s)
        # paws with little toes
        m.add(paint(sphere(.155, .10, .20, 18, 10).move(s * .22, .10, .22), lambda P: ramp(P[:, 2], (0, "#F07FB0"), (.4, "#FFD3E0"))), "vc")
        for k in (-1, 0, 1):
            m.add(sphere(.052, .045, .05, 10, 7).move(s * .22 + k * .078, .065, .40 - abs(k) * .025), "fluff_light")
        m.add(paint(sphere(.085, .13, .085, 14, 10).rot(-35, 0, s * 18).move(s * .34, cy - .33, .50), lambda P: ramp(P[:, 1], (.25, "#FFD3E0"), (.5, "#F07FB0"))), "vc")
        m.add(grid_patch(lambda x, y, o=0: (x, y, math.sqrt(max(0, (R + o) ** 2 - x * x - (y - cy) ** 2))), s * .385, cy - .10, .065, .036), "blush_red")
    m.add(paint(sphere(.045, .032, .03, 12, 8).move(0, cy - .045, .603), lambda P: np.tile(RGB("#8E2F5E"), (len(P), 1))), "vc_wet")
    m.add(tube([(0, cy - .07, .606), (0, cy - .10, .606)], .010, 6), "ink")
    m.add(tube(smooth([(-.10, cy - .10, .594), (-.055, cy - .135, .594), (0, cy - .10, .602), (.055, cy - .135, .594), (.10, cy - .10, .594)], 17).tolist(), .013, 7), "ink")
    m.add(extrude([(-.026, 0), (.026, 0), (0, -.075)], .03, .006).move(.058, cy - .135, .602), "white_plain")
    # a fluffy tail
    t = sphere(.15, seg=14, rings=10).move(0, .55, -.66)
    fur(m, t, 220, .20, .036, lambda P: (RGB("#F07FB0"), RGB("#FFF3E6")), lambda P: np.tile([0, .5, -.8], (len(P), 1)), None, lift=.9, seed=9)
    if ball:
        m.add(torus(.215, .05, 24, 8).move(.22, .25, .17), "iron")
        m.add(sphere(.42, seg=30, rings=20).move(1.5, .42, .25), "iron")
        m.add(torus(.421, .02, 36, 6).move(1.5, .42, .25), "steel_dark")
        m.add(torus(.13, .04, 16, 8).rot(0, 0, 90).move(1.24, .78, .2), "steel_dark")
        chain_run(m, [(.5, .22, .18), (.72, .05, .24), (.98, .05, .32), (1.18, .35, .3), (1.24, .66, .22)], .085, "steel_dark")
    return m


mat("blush_red", "#FF6E8E", flat=.7)


# ---------------------------------------------------------------- the big one
PU = dict(root="#3A2A6E", mid="#6A4FB6", tip="#A98BE8", belly="#CDB6F2", mane="#2C2054", manetip="#7E62CC")


def bcol(P, lo=0, hi=8):
    a = ramp(P[:, 1], (lo, PU["root"]), (hi, "#4A3690"))
    b = ramp(P[:, 1] + .5 * np.sin(P[:, 0] * 2.1 + P[:, 2] * 1.3), (lo, PU["mid"]), (hi * .6, "#8468D0"), (hi, PU["tip"]))
    return a, b


def pawprint(m, x, z, yaw, seed):
    """a front leg lying forward, shackled at the wrist. Origin: under the wrist"""
    q = Model()
    rings = [[(r * 1.06 * math.cos(t), cy + r * .88 * math.sin(t), zz) for t in [2 * PI * i / 30 for i in range(30)]] for zz, r, cy in ((-5.5, 1.75, 2.3), (-3.5, 1.65, 1.85), (-1.5, 1.45, 1.45), (0, 1.38, 1.30), (1.2, 1.62, 1.42), (2.4, 1.80, 1.45), (3.3, 1.62, 1.20), (3.9, 1.0, .95))]
    leg = fix_out(loft(rings, crease=180))
    q.add(paint(leg, lambda P: np.tile(RGB("#54409A"), (len(P), 1))), "vc")
    toes = []
    for i, tx in enumerate((-1.35, -.47, .47, 1.35)):
        tz = 3.35 - .16 * tx * tx
        t = sphere(.62, .62, .95, 20, 14).move(tx, .64, tz)
        toes.append(t)
        q.add(paint(t.copy(), lambda P: np.tile(RGB("#5E48A6"), (len(P), 1))), "vc")
        q.add(horn([(tx, .78, tz + .70), (tx, .92, tz + 1.10), (tx, .62, tz + 1.55), (tx, .06, tz + 1.72)], .235, 4, ("#2A2238", "#6B5C74", "#E9DCC4"), 24), "horn_vc")
    near = lambda P: np.all([((P - t.V.mean(0)) ** 2 / (np.array([.60, .60, .92]) ** 2)).sum(1) > 1 for t in toes], 0)
    fur(q, leg, 2100, .95, .105, lambda P: bcol(P, 0, 3.4), lambda P: np.stack([P[:, 0] * .25, -.35 + 0 * P[:, 0], 1 + 0 * P[:, 0]], 1), lambda P: near(P) & (P[:, 1] > .12) & ~((P[:, 2] > -1.05) & (P[:, 2] < .55)), lift=.36, seed=seed)
    for k, t in enumerate(toes):
        fur(q, t, 300, .42, .075, lambda P: bcol(P, 0, 1.6), lambda P: np.stack([P[:, 0] * 0, -.3 + 0 * P[:, 0], 1 + 0 * P[:, 0]], 1), lambda P, k=k, t=t: (P[:, 1] > .1) & (P[:, 2] < t.V[:, 2].max() - .28) & np.all([((P - o.V.mean(0)) ** 2 / (np.array([.60, .60, .92]) ** 2)).sum(1) > 1 for j, o in enumerate(toes) if j != k], 0), lift=.30, seed=seed + 3 + k)
    q.add(lathe([(1.45, -.72), (1.74, -.72), (1.82, -.62), (1.82, .62), (1.74, .72), (1.45, .72)], 40).rot(90, 0, 0).scale(1.06, .90, 1).move(0, 1.36, -.25), "iron")
    for zz in (-.72, .22):
        q.add(torus(1.82, .07, 44, 8).rot(90, 0, 0).scale(1.06, .90, 1).move(0, 1.36, zz), "steel_dark")
    for i in range(12):
        q.add(sphere(.12, seg=10, rings=6).move(0, 1.80, 0).rot(0, 0, 30 * i).scale(1.06, .90, 1).move(0, 1.36, -.25), "steel_dark")
    m.merge(q, (x, 0, z), yaw)


HC, HR = np.array([0, 3.95, 0]), np.array([2.75, 2.35, 2.5])       # skull
SC, SR = np.array([0, 3.05, 2.15]), np.array([1.55, 1.12, 1.45])   # muzzle
JC, JR = np.array([0, 2.35, 1.55]), np.array([1.55, .80, 1.65])    # jaw


def beast_head(shut=False):
    """the big monster's head; its chin rests on its paws. Sad eyes, ram's horns, tusks. Origin: on the floor under the skull, front +z"""
    m = Model()
    out = lambda P, c, r, k=1.0: ((P - c) ** 2 / (r * k) ** 2).sum(1) > 1
    skull = sphere(*HR, 44, 30).move(*HC)
    muz = sphere(*SR, 36, 24).move(*SC)
    jaw = sphere(*JR, 36, 20).move(*JC)
    m.add(paint(skull.copy(), lambda P: np.tile(RGB("#54409A"), (len(P), 1))), "vc")
    m.add(paint(muz.copy(), lambda P: ramp(P[:, 2], (1.2, "#7A62BE"), (3.3, "#CDB6F2"))), "vc")
    m.add(paint(jaw.copy(), lambda P: np.tile(RGB("#A58FDC"), (len(P), 1))), "vc")
    EY = [np.array([s * 1.22, 4.42, 1.93]) for s in (1, -1)]
    eyes = lambda P: np.all([((P - e) ** 2).sum(1) > .72 ** 2 for e in EY], 0)
    def flow(P):
        f = np.stack([P[:, 0] * .55, (P[:, 1] - 3.9) * .25 - .15, np.where(P[:, 2] > .4, -.55, -.9)], 1)
        return f
    def col(P):
        a, b = bcol(P, 1, 7)
        str_ = (np.abs(P[:, 0]) < .34 + .05 * np.sin(P[:, 1] * 9)) & (P[:, 1] > 4.4) & (P[:, 2] > -.5)              # a pale blaze up the forehead
        b = np.where(str_[:, None], RGB("#EADCFF"), b)
        a = np.where(str_[:, None], RGB("#A98BE8"), a)
        return a, b
    fur(m, skull, 4200, .80, .085, col, flow, lambda P: out(P, SC, SR, .96) & out(P, JC, JR, .96) & eyes(P), lift=.34, seed=11, size=lambda P: np.where(P[:, 2] > 1.0, .55, 1.0))
    fur(m, muz, 1500, .36, .060, lambda P: (ramp(P[:, 2], (1.2, "#5A459E"), (3.2, "#A58FDC")), ramp(P[:, 2], (1.2, "#9C82DE"), (2.6, "#DCCBFA"), (3.4, "#F1E8FF"))), lambda P: np.stack([P[:, 0] * .8, -.15 + 0 * P[:, 0], -1 + 0 * P[:, 0]], 1),
        lambda P: out(P, HC, HR, .97) & (P[:, 1] > 2.45) & ~((P[:, 1] > 3.25) & (np.abs(P[:, 0]) < .62) & (P[:, 2] > 3.1)) & eyes(P), lift=.22, seed=12)
    fur(m, jaw, 1000, .55, .075, lambda P: (RGB("#8A72CC"), RGB("#E6DAFC")), lambda P: np.stack([P[:, 0] * .4, -.8 + 0 * P[:, 0], -.3 + 0 * P[:, 0]], 1), lambda P: out(P, HC, HR, .97) & out(P, SC, SR, 1.0), lift=.28, seed=13)
    # mane all round the face
    ring = torus(2.45, .42, 56, 10).rot(90, 0, 0).scale(1.05, .92, 1).move(0, 3.9, -.55)
    fur(m, ring, 2000, 1.30, .14, lambda P: (RGB(PU["mane"]), ramp(P[:, 1], (1, "#5B45A8"), (6.5, PU["manetip"]))), lambda P: np.stack([P[:, 0] * .5, (P[:, 1] - 3.9) * .5, -1.0 + 0 * P[:, 0]], 1), lambda P: P[:, 1] > 1.2, lift=.62, seed=14, curl=.3)
    fur(m, ring.copy(), 800, 1.05, .12, lambda P: (RGB("#4A3690"), ramp(P[:, 1], (1, "#8468D0"), (6.5, "#C4AAF6"))), lambda P: np.stack([P[:, 0] * .7, (P[:, 1] - 3.9) * .7, -.2 + 0 * P[:, 0]], 1), lambda P: P[:, 1] > 1.2, lift=.75, seed=15, curl=.35)
    # nose, mouth, tusks
    def nz(V):
        k = np.clip(-V[:, 1] / .34, 0, 1)
        V[:, 0] *= 1 - .45 * k
        return V
    m.add(paint(sphere(.56, .36, .30, 26, 18).warp(nz).rot(-14, 0, 0).move(0, 3.62, 3.40), lambda P: ramp(P[:, 1], (3.3, "#1C1530"), (3.9, "#4A3D66"))), "vc_wet")
    for s in (1, -1):
        m.add(sphere(.12, .085, .06, 12, 8).rot(0, s * 20, s * 24).move(s * .24, 3.56, 3.675), "black_flat")
        m.add(sphere(.13, .05, .03, 12, 8).rot(-40, 0, s * 8).move(s * .17, 3.855, 3.58), "shine") if s < 0 else None
        mouth = []
        for i in range(15):                # a droopy, unhappy mouth
            t = i / 14
            x = s * 1.18 * t
            y = 2.93 - .17 * math.sin(PI * min(1, t * 1.15)) - .34 * t ** 3
            r2 = 1 - (x / SR[0]) ** 2 - ((y - SC[1]) / SR[1]) ** 2
            mouth.append((x, y, SC[2] + SR[2] * math.sqrt(max(.01, r2)) + .02))
        m.add(tube(mouth, .055, 8, taper=[1 - .5 * (i / 14) for i in range(15)]), "ink")
        m.add(horn([(s * .86, 2.50, 2.95), (s * 1.00, 2.72, 3.16), (s * 1.06, 3.10, 3.20), (s * .98, 3.46, 3.10)], .17, 3, ("#C9B48C", "#F0E4C8", "#FFFBF0"), 22), "horn_vc")
        m.add(horn([(s * 1.35, 5.55, .35), (s * 2.35, 6.75, .30), (s * 3.55, 6.85, .0), (s * 4.25, 5.80, .0), (s * 4.05, 4.65, .55), (s * 3.45, 4.25, 1.25), (s * 3.35, 4.75, 1.85)], .74, 17, ("#3B2E3E", "#A48D72", "#F2E6CB"), 72, .04), "horn_vc")
        # long soft ears hanging down
        def ear(u, v, s=s):
            w = .62 * math.sin(PI * min(1, v * .90 + .10)) ** .65
            return (s * (2.45 + 1.0 * v - .45 * v * v), 4.15 - .35 * v - 1.55 * v * v, .25 + (u - .5) * 2 * w * .95 + .3 * v)
        e = sheet(ear, 12, 16, .14)
        m.add(paint(e, lambda P: np.tile(RGB("#5E48A6"), (len(P), 1))), "vc")
        fur(m, e, 520, .60, .09, lambda P: (RGB("#3A2A6E"), ramp(P[:, 1], (2.6, "#C4AAF6"), (4.8, "#7E62CC"))), lambda P, s=s: np.tile([s * .35, -1, .1], (len(P), 1)), None, lift=.25, seed=21 + s)
        # sad wet eyes: the inner ends of the brows go up
        eye(m, EY[(1 - s) // 2], .66, s * 17, 6, -s * 15, iris=("#4A2206", "#D9811A", "#FFD25A"), look=(-s * 5 + 15, -15), lid=150 if shut else 72, lidcol="#7359C0", iris_b=.86, lower=34)
        br = smooth([(s * .52, 5.44, 2.02), (s * .98, 5.38, 2.08), (s * 1.48, 5.16, 1.92), (s * 1.92, 4.84, 1.60)], 14)
        b = tube([tuple(p) for p in br], .15, 10, taper=[.6 + .5 * math.sin(PI * (i + 1) / 15) for i in range(14)])
        fur(m, b, 260, .46, .07, lambda P: (RGB("#2C2054"), RGB("#4A3690")), lambda P, s=s: np.tile([s * .9, -.25, .1], (len(P), 1)), None, lift=.5, seed=31 + s)
    # one fat tear
    m.add(paint(sphere(.11, .17, .09, 14, 10).move(.86, 3.62, 3.02), lambda P: ramp(P[:, 1], (3.45, "#BFE9FF"), (3.8, "#7CC9FF"))), "vc_wet") if False else None
    return m


def beast_body():
    """the rest of it: a hill of fur filling the back of the cell, two shackled front legs. Same origin as the head"""
    m = Model()
    hill = sphere(5.2, 4.3, 3.6, 48, 30).move(0, 3.0, -4.3)
    m.add(paint(hill.copy(), lambda P: np.tile(RGB("#4A3690"), (len(P), 1))), "vc")
    fur(m, hill, 5200, 1.25, .15, lambda P: bcol(P, 0, 8), lambda P: np.stack([P[:, 0] * .22, -.55 + 0 * P[:, 0], -.25 + 0 * P[:, 0]], 1), lambda P: (P[:, 1] > .1) & ((P[:, 2] > -4.5)) & (((P - HC) ** 2 / (HR * .85) ** 2).sum(1) > 1), lift=.40, seed=41)
    for i, (x, y) in enumerate(((0, 6.95), (0, 6.75), (0, 6.2))):       # a few blunt spines down the back
        pass
    pawprint(m, 2.45, 1.0, 9, 51)
    pawprint(m, -2.45, 1.0, -9, 61)
    chain_run(m, [(4.45, 1.7, .8), (5.3, .35, .7), (6.2, .25, -.2), (7.2, 2.0, -1.5)], .30)
    chain_run(m, [(-4.45, 1.7, .8), (-5.0, .35, .8), (-5.6, .3, .0), (-6.2, 2.0, -1.5)], .30)
    return m


# ---------------------------------------------------------------- spirit fox
def fox2():
    """spirit fox, sitting, front +z; about 3.6 tall with the ears; four flame tails"""
    m = Model()
    SP = lambda P: (RGB("#1E7FC8"), ramp(P[:, 1], (0, "#D8FBFF"), (.7, "#6FD6FF"), (2.0, "#58C8FF"), (3.4, "#B9F2FF")))
    rings = smooth([(.05, .50, -.16, .50), (.35, .86, -.20, .84), (.85, .84, -.14, .80), (1.35, .64, .04, .60), (1.8, .47, .20, .44), (2.1, .36, .28, .34)], 16)
    body = fix_out(loft([[(r * .95 * math.cos(t), y, z + d * math.sin(t)) for t in [2 * PI * i / 28 for i in range(28)]] for y, r, z, d in rings], crease=180))
    sk = lambda P: ramp(P[:, 1], (0, "#3FB4F0"), (3.4, "#62CCFF"))
    m.add(paint(body.copy(), sk), "spirit_vc")
    chest = lambda P: (np.abs(P[:, 0]) < .30 + .10 * P[:, 1] * 0) & (P[:, 2] > .25) & (P[:, 1] > .75)
    def bc(P):
        a, b = SP(P)
        q = chest(P)[:, None]
        return np.where(q, RGB("#9FE6FF"), a), np.where(q, RGB("#FFFFFF"), b)
    fur(m, body, 2300, .30, .042, bc, lambda P: np.stack([P[:, 0] * .3, -1 + 0 * P[:, 0], -.1 + 0 * P[:, 0]], 1), None, lift=.30, seed=3, mt="spirit_vc", size=lambda P: np.where(chest(P), 1.6, 1.0))
    # head: a wide skull running into a fine snout
    hc = np.array([0, 2.52, .42])
    head = sphere(.62, .50, .52, 40, 28)
    V = head.V
    f = np.clip(V[:, 2] / .52, 0, 1)
    V[:, 2] += .62 * f ** 2.6 * np.exp(-((V[:, 1] + .10) / .24) ** 2) * np.exp(-(V[:, 0] / .24) ** 2)
    V[:, 0] *= 1 + .16 * np.exp(-((V[:, 1] + .12) / .2) ** 2) * (1 - f)
    V[:, 1] -= .05 * f
    head.move(*hc)
    m.add(paint(head.copy(), lambda P: ramp(P[:, 1], (2.1, "#F4FEFF"), (2.45, "#BFF0FF"), (2.62, "#62CCFF"))), "spirit_vc")
    EY = [np.array([s * .285, 2.60, .825]) for s in (1, -1)]
    def hcol(P):
        low = (P[:, 1] < 2.47 + .22 * np.abs(P[:, 0]))[:, None]
        return np.where(low, RGB("#A8E6FF"), RGB("#1E8FD8")), np.where(low, RGB("#FFFFFF"), ramp(P[:, 1], (2.4, "#74D8FF"), (3.0, "#A6ECFF")))
    fur(m, head, 2300, .19, .028, hcol, lambda P: np.stack([P[:, 0] * 1.0, (P[:, 1] - 2.5) * .5 - .1, -1 + 0 * P[:, 0]], 1),
        lambda P: np.all([((P - e) ** 2 / np.array([.17, .125, .2]) ** 2).sum(1) > 1 for e in EY], 0) & (P[:, 2] < 1.38), lift=.24, seed=4, mt="spirit_vc", size=lambda P: np.where(P[:, 2] > .85, .6, 1.0))
    nose = V[np.argmax(V[:, 2])] + 0
    m.add(paint(sphere(.075, .058, .06, 14, 10).move(0, head.V[np.argmax(head.V[:, 2]), 1] + .035, head.V[:, 2].max() - .01), lambda P: np.tile(RGB("#17365E"), (len(P), 1))), "vc_wet")
    zf = head.V[:, 2].max()
    for s in (1, -1):
        m.add(tube(smooth([(0, 2.315, zf - .07), (s * .06, 2.285, zf - .10), (s * .13, 2.285, zf - .22), (s * .22, 2.325, zf - .40)], 10).tolist(), .014, 6), "ink")
        # slanted open eyes with a dark rim
        eye(m, (s * .285, 2.60, .755), .165, s * 24, 2, s * 14, iris=("#0B3C7A", "#1F8FE0", "#A8FFF4"), look=(-s * 8, 0), lid=58, lidcol="#1E6FB8", iris_b=.95, lower=40, pupil="slit")
        m.add(tube(smooth([(s * .13, 2.555, .955), (s * .25, 2.675, .945), (s * .42, 2.70, .83), (s * .53, 2.735, .70)], 12).tolist(), .024, 7, taper=[.3 + .8 * math.sin(PI * (i + 1) / 13) for i in range(12)]), "ink")
        # ears
        E = lathe([(0, 0), (.27, .03), (.255, .22), (.17, .50), (.07, .80), (0, .96)], 20, crease=180).scale(1, 1, .42)
        place = lambda q: q.rot(-10, s * 12, -s * 17).move(s * .36, 2.84, .30)
        m.add(paint(place(E.copy()), lambda P: ramp(P[:, 1], (2.8, "#58C8FF"), (3.5, "#1E6FB8"))), "spirit_vc")
        m.add(paint(place(lathe([(0, 0), (.17, .03), (.155, .20), (.09, .45), (0, .70)], 16, crease=180).scale(1, 1, .30).move(0, .07, .095)), lambda P: np.tile(RGB("#E9FDFF"), (len(P), 1))), "spirit_vc")
        fur(m, place(E.copy()), 360, .17, .026, lambda P: (RGB("#1E7FC8"), ramp(P[:, 1], (2.8, "#9FE8FF"), (3.6, "#2A7FC8"))), lambda P, s=s: np.tile([s * .25, 1, -.2], (len(P), 1)), lambda P: P[:, 2] < .36, lift=.2, seed=40 + s, mt="spirit_vc")
        # cheek ruffs
        ck = sphere(.20, .24, .20, 14, 10).move(s * .58, 2.38, .36)
        fur(m, ck, 190, .36, .045, lambda P: (RGB("#A8E6FF"), RGB("#FFFFFF")), lambda P, s=s: np.tile([s * .9, -.55, -.25], (len(P), 1)), None, lift=.35, seed=50 + s, mt="spirit_vc")
        # front legs and hips
        leg = tube(smooth([(s * .31, 1.55, .36), (s * .33, .95, .60), (s * .32, .45, .68), (s * .32, .14, .70)], 14).tolist(), .20, 16, taper=list(np.linspace(1.15, .82, 14)))
        m.add(paint(leg.copy(), lambda P: ramp(P[:, 1], (.1, "#FFFFFF"), (.45, "#C8F4FF"), (.7, "#4CBEF6"))), "spirit_vc")
        fur(m, leg, 420, .17, .030, lambda P: (ramp(P[:, 1], (.3, "#BFEFFF"), (.7, "#1E8FD8")), ramp(P[:, 1], (.35, "#FFFFFF"), (.8, "#74D8FF"))), lambda P: np.tile([0, -1, .1], (len(P), 1)), lambda P: P[:, 1] > .2, lift=.2, seed=60 + s, mt="spirit_vc")
        m.add(paint(sphere(.20, .13, .27, 18, 10).move(s * .32, .13, .80), lambda P: ramp(P[:, 2], (.6, "#E4FBFF"), (1, "#FFFFFF"))), "spirit_vc")
        for k in (-1, 0, 1):
            m.add(sphere(.068, .065, .08, 10, 8).move(s * .32 + k * .10, .085, 1.03 - .03 * abs(k)), "white_plain")
        hip = sphere(.46, .62, .66, 24, 16).move(s * .52, .62, -.14)
        m.add(paint(hip.copy(), sk), "spirit_vc")
        fur(m, hip, 700, .28, .042, SP, lambda P: np.tile([0, -1, -.35], (len(P), 1)), lambda P: (((P - [0, .85, -.14]) ** 2 / np.array([.78, 1.2, .76]) ** 2).sum(1) > 1), lift=.28, seed=70 + s, mt="spirit_vc")
        m.add(paint(sphere(.20, .12, .32, 16, 10).move(s * .66, .12, .46), lambda P: np.tile(RGB("#E4FBFF"), (len(P), 1))), "spirit_vc")
    # a mark on the forehead: a glowing flame
    fl = smooth([(0, -.13), (.075, -.07), (.085, .02), (.035, .10), (0, .22), (-.035, .10), (-.085, .02), (-.075, -.07)], 30)
    m.add(extrude([tuple(p) for p in fl[:-1]], .05, .01).rot(-34, 0, 0).move(0, 2.86, .86), "wisp")
    # four tails, each a flame
    for k, a in enumerate((-58, -20, 20, 58)):
        sg = 1 if a > 0 else -1
        t = np.linspace(0, 1, 26)
        H = 3.5 if abs(a) < 30 else 2.9
        P = smooth([(0, .30, -.55), (0, .55, -1.25), (.10, 1.5, -1.75), (.05, 2.5, -1.65), (-.22, H * .97, -1.35), (-.02, H * 1.12, -1.15)], 26)
        P[:, 0] *= sg
        R = rotm(0, 0, -a * .62) if True else np.eye(3)
        P = (P - [0, .3, 0]) @ R.T + [0, .3, 0]
        P[:, 2] -= .12 * (k % 2)
        th = .42 * np.sin(PI * np.clip(t * .78 + .06, 0, 1)) ** .8 * np.where(t > .72, ((1 - t) / .28).clip(0) ** .75, 1) + .012
        tl = tube([tuple(p) for p in P], 1.0, 18, taper=list(th))
        idx = lambda Q, P=P: np.argmin(((Q[:, None] - P[None]) ** 2).sum(-1), 1) / 25
        m.add(paint(tl.copy(), lambda Q: ramp(idx(Q), (0, "#3FB4F0"), (.55, "#74D8FF"), (.8, "#E9FDFF"))), "spirit_vc")
        tan = np.gradient(P, axis=0)
        fur(m, tl, 1300, .36, .050, lambda Q: (ramp(idx(Q), (0, "#1E7FC8"), (.6, "#39A8EC"), (.85, "#BFF0FF")), ramp(idx(Q), (0, "#4CBEF6"), (.60, "#7ED9FF"), (.80, "#FFFFFF"))), lambda Q, tan=tan, P=P: tan[np.argmin(((Q[:, None] - P[None]) ** 2).sum(-1), 1)], None, lift=.20, seed=80 + k, curl=.12, mt="spirit_vc")
    for x, y, z, s in ((-1.9, 2.6, .5, 1.1), (1.8, 3.3, .1, .9), (1.6, 1.2, .9, .7), (-1.5, .9, 1.0, .6), (.2, 4.35, .2, .8)):       # will-o'-wisps
        m.add(lathe([(0, -.12), (.09, -.08), (.11, .0), (.07, .12), (.02, .26), (0, .32)], 14, crease=180).scale(s).rot(0, 0, 8 * s).move(x, y, z), "wisp")
    return m


# ---------------------------------------------------------------- Gary, a very polite stone golem (only his hand)
def golem_hand():
    """a little stone hand with a clean handkerchief, coming out along +z; origin at the wrist's far end. About .55 wide"""
    m = Model()
    rng = np.random.default_rng(5)
    def stone(size, seed, pos, rot=(0, 0, 0), c="#9A948C"):
        b = sphere(.5, seg=14, rings=10)
        V = b.V
        V = np.sign(V) * (np.abs(V) * 2) ** .48 * .5                              # a boulder: a rounded box
        r = np.random.default_rng(seed)
        K = r.normal(0, 1, (4, 3)) * 4
        V = V * (1 + .05 * np.sin(V @ K.T + r.uniform(0, 6, 4)).sum(1, keepdims=True) / 1.6)
        b.V = V * size
        b.crease = 34
        b.rot(*rot).move(*pos)
        k = r.uniform(.88, 1.1)
        m.add(paint(b, lambda P: np.tile(RGB(c) * k, (len(P), 1)) * (.9 + .12 * np.sin(P[:, :1] * 31 + P[:, 1:2] * 23 + seed))), "stone_vc")
    stone((.34, .32, .42), 1, (0, 0, .12))
    stone((.40, .36, .20), 2, (0, .01, .40), c="#8B857D")
    stone((.50, .26, .36), 3, (0, .03, .66), (-6, 0, 0))
    for i, x in enumerate((-.19, -.06, .07, .20)):                                    # fingers bent down over the cloth
        stone((.115, .13, .20), 10 + i, (x, .05, .90), (18, 0, 0), "#A7A198")
        stone((.11, .19, .12), 20 + i, (x, -.055, 1.0), (10, 0, 0), "#9A948C")
    stone((.12, .13, .24), 30, (.26, -.10, .78), (14, -24, 0), "#A7A198")
    stone((.11, .11, .17), 31, (.19, -.15, .93), (0, -40, 0))
    for x, z, s in ((-.12, .60, .10), (.05, .70, .07), (-.02, .34, .09), (.16, .38, .06)):       # moss
        b = blob(s, int(x * 100) + 7, .5, 12, 8)
        m.add(b.scale(1, .45, 1).move(x, .165 if z > .5 else .18, z), "moss_soft")
    m.add(tube([(-.06, .172, .52), (.06, .186, .60), (-.03, .186, .68), (.09, .18, .77)], .012, 6), "rune")
    # handkerchief: pinched at the top, hanging in folds, blue stitched edge
    def cl(u, v):
        x = (u - .5) * (.20 + .62 * v ** .7)
        return (x, -.13 - .74 * v - .05 * math.sin(u * PI * 2) * v, .955 + .055 * math.sin(u * PI * 5 + .5) * (.35 + .65 * v) + .05 * v)
    m.add(sheet(cl, 40, 16, .018), "hanky")
    for k in (.90, .95):
        for o in (.022, -.022):
            m.add(tube([tuple(np.array(cl(u, k)) + [0, 0, o]) for u in np.linspace(.03, .97, 40)], .007, 5), "cloth_sky")
    return m


mat("stone_vc", "#FFFFFF", flat=.2, spec=.05)
mat("moss_soft", "#7FA24A", flat=.3)
mat("hanky", "#FFFFFF", flat=.45, double=True)


# ---------------------------------------------------------------- a Steve
def steve():
    """one of the Steves: a mushroom with a mild opinion about everything. 1.35 tall, front +z"""
    m = Model()
    st = lathe([tuple(p) for p in smooth([(.0, .05), (.20, .05), (.30, .16), (.31, .34), (.27, .56), (.24, .78), (.26, .90)], 26)], 32, crease=180)
    m.add(paint(st, lambda P: ramp(P[:, 1], (.05, "#E9CFA6"), (.5, "#FFF0D6"), (.85, "#E6C79A"))), "vc")
    prof = smooth([(.20, .80), (.46, .74), (.66, .73), (.72, .80), (.68, .95), (.54, 1.13), (.32, 1.27), (.12, 1.34), (0, 1.35)], 40)
    def lop(V):
        V[:, 1] += .05 * V[:, 0] - .03 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 3) * np.clip(np.hypot(V[:, 0], V[:, 2]) - .4, 0, 1)
        return V
    cp = lathe([tuple(p) for p in prof[7:]], 44, crease=180).warp(lop)
    m.add(paint(cp, lambda P: ramp(P[:, 1], (.72, "#8E2A1E"), (.86, "#C8402A"), (1.3, "#F0704A"))), "vc_soft")
    gl = lathe([tuple(p) for p in prof[:8]], 72, crease=10).warp(lop)
    m.add(paint(gl, lambda P: np.tile(RGB("#F3DDB8"), (len(P), 1)) * (.86 + .14 * np.sign(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 36)))[:, None]), "vc")
    top = prof[12:]
    for a, v, r in ((.35, .55, .12), (1.5, .35, .09), (2.6, .6, .13), (3.8, .4, .10), (4.9, .62, .11), (5.75, .30, .085), (.9, .93, .08), (3.2, .9, .07)):
        q = np.array([np.interp(v, np.linspace(0, 1, len(top)), top[:, k]) for k in range(2)])
        q2 = np.array([np.interp(v + .03, np.linspace(0, 1, len(top)), top[:, k]) for k in range(2)])
        sl = math.degrees(math.atan2(q[0] - q2[0], q2[1] - q[1]))
        d = sphere(r, r, .035, 18, 10).rot(-sl, 0, 0).move(0, q[1], q[0]).rot(0, math.degrees(a), 0)
        m.add(d.warp(lop), "spot")
    for s in (1, -1):
        m.add(sphere(.042, .055, .025, 14, 10).rot(0, s * 18, 0).move(s * .105, .52, .262), "ink")
        m.add(sphere(.014, seg=8, rings=6).move(s * .105 + .012, .54, .288), "shine")
        m.add(tube(smooth([(s * .05, .635, .262), (s * .11, .642, .25), (s * .165, .625, .225)], 8).tolist(), .012, 6), "ink")
        m.add(grid_patch(lambda x, y, o=0: (x, y, math.sqrt(max(0, (.30 + o) ** 2 - x * x))), s * .17, .44, .034, .02), "blush")
        m.add(paint(sphere(.10, .065, .13, 14, 8).move(s * .13, .065, .10), lambda P: np.tile(RGB("#D9B98C"), (len(P), 1))), "vc")
        m.add(paint(tube(smooth([(s * .27, .50, .02), (s * .38, .44, .06), (s * .43, .34, .12)], 9).tolist(), .05, 10, taper=list(np.linspace(.8, 1.1, 9))), lambda P: np.tile(RGB("#FFF0D6"), (len(P), 1))), "vc")
        m.add(sphere(.058, seg=12, rings=8).move(s * .43, .325, .125), "steve_hand")
    m.add(tube(smooth([(-.045, .415, .298), (0, .40, .303), (.045, .415, .298)], 8).tolist(), .011, 6), "ink")
    return m


mat("vc_soft", "#FFFFFF", flat=.25, spec=.22, power=30)
mat("spot", "#FFF3DC", flat=.4)
mat("steve_hand", "#FFF0D6", flat=.35)
mat("slime", "#48AEFF", flat=.45, spec=.7)          # Pudding's own colour: sneezes, drips

PARTS = {"pudding": pudding, "critter": puffball, "critter_free": lambda: puffball(False), "beast_head": beast_head, "beast_shut": lambda: beast_head(True), "beast_body": beast_body, "fox": fox2, "golem_hand": golem_hand, "steve": steve, "puff": puff, "drips": drips}

if __name__ == "__main__":
    for k in sys.argv[1:] or PARTS:
        m = PARTS[k]()
        zfight(m, name=k, limit=8, area=.003)
        for q in ("vc", "vc_wet", "fur_vc", "vc_soft", "spirit_vc", "horn_vc", "stone_vc", "gel", "gel_in"):         # vertex colours are multiplied in linear light: deepen them so they look as painted
            g = 1.15 if q in ("fur_vc", "spirit_vc") else 1.2
            m.parts.update({q: [(T, N, uv, np.clip(C, 0, 2) ** g) for T, N, uv, C in m.parts[q]]} if q in m.parts else {})
        m.save(OUT + "props/" + k + ".glb")
        print(k, m.tris(), "triangles")
