"""Outdoor / adventure props, low-poly with vertex colours (no textures): python3 tools/make_adventure_props.py [name ...]
Writes assets/props/adv_*.glb (1 unit = 1 stud, y up, origin on the ground unless noted):
  pine0-1, tree0-1, bush, rock0-2, slab (flat top at y 0), flowers, tuft, reeds, cloud0-2, gull, peak0-1 (1 stud tall: use "scale")
  valley (400 x 400, river, fields, snowy rim), cliff (a wall facing +z, climbed along x 0), meadow (path along x at z -16), riverbank (channel |z| < 11, water top at y 0, path at z -17)
  raft (logs along x, deck top at y 0.36), oar (origin at the grip, blade down -y), fin (a shark's dorsal fin alone, origin on the water line, swims toward +x)
  trail (stony slope along x, y = 0.20 x), boulder (radius 1, origin in the middle)
  glider (origin at the control bar's middle, nose +z), school (front facing +z), bicycle, bell
and assets/accessories/adv_backpack.glb (grey: tint it with "color"; joint root, "at": [0, 0, 0]), adv_straw_hat.glb (joint neck, "at": [0, 1.0, 0]), adv_hair_leaf.glb (leaf and twig in dad's hair; joint neck, "at": [0, 0, 0])."""
import json
import math
import os
import struct
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROPS, ACC = os.path.join(ROOT, "assets", "props"), os.path.join(ROOT, "assets", "accessories")
PI = math.pi
hx = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(c, str) else np.asarray(c, float)
mix = lambda a, b, u: hx(a) + (hx(b) - hx(a)) * np.asarray(u)[..., None]
sstep = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def rot(r):
    (a, b, c) = r; ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]); Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return Y @ X @ Z


def noise(x, y, seed=0):
    """Smooth value noise, about -1..1."""
    x, y = np.asarray(x, float), np.asarray(y, float); xi, yi = np.floor(x), np.floor(y); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def h(i, j):
        n = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453; return (n - np.floor(n)) * 2 - 1
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


fbm = lambda x, y, seed=0, o=4: sum(noise(x * 2 ** k, y * 2 ** k, seed + k) / 2 ** k for k in range(o)) / 1.6


class Mesh:
    def __init__(self, seed=0):
        self.t, self.c, self.R = [], [], np.random.default_rng(seed)

    def add(self, V, F, col, jit=0.04):
        """Vertices, faces (counter-clockwise from outside), one colour or one per face; each face a touch lighter or darker."""
        V, F = np.asarray(V, float), np.asarray(F, int); C = np.asarray([hx(c) for c in col] if isinstance(col, list) else hx(col), float)
        if C.ndim == 1:
            C = np.repeat(C[None], len(F), 0)
        C = np.clip(C * (1 + self.R.uniform(-jit, jit, (len(F), 1))), 0, 1)
        self.t.append(V[F]); self.c.append(C); return self

    def box(self, s, p, col, r=(0, 0, 0), taper=1.0, jit=0.03):
        x, y, z = [v / 2 for v in s]; k = taper
        V = np.array([[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z], [-x * k, y, -z * k], [x * k, y, -z * k], [x * k, y, z * k], [-x * k, y, z * k]])
        F = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (3, 2, 6), (3, 6, 7), (1, 0, 4), (1, 4, 5), (2, 1, 5), (2, 5, 6), (0, 3, 7), (0, 7, 4)]
        return self.add(V @ rot(r).T + np.array(p), F, col, jit)

    def cyl(self, r0, r1, h, p, col, n=8, r=(0, 0, 0), jit=0.05, cap=None):
        """Along +y from its middle: radius r0 at the bottom, r1 at the top."""
        a = np.linspace(0, 2 * PI, n, endpoint=False); ring = np.stack([np.cos(a), 0 * a, -np.sin(a)], 1)
        V = np.concatenate([ring * r0 + [0, -h / 2, 0], ring * r1 + [0, h / 2, 0], [[0, -h / 2, 0], [0, h / 2, 0]]]); F, C = [], []
        for i in range(n):
            j = (i + 1) % n; F += [(i, j, n + j), (i, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j)]; C += [hx(col)] * 2 + [hx(cap or col)] * 2
        return self.add(V @ rot(r).T + np.array(p), F, C, jit)

    def rod(self, a, b, r, col, n=6):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
        up = np.array([0, 1, 0.]); v = np.cross(up, d); c = up @ d; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        Rm = np.eye(3) + K + K @ K / (1 + c) if c > -0.999 else np.diag([1, -1, -1])
        m = Mesh(); m.cyl(r, r, L, (0, 0, 0), col, n); self.t.append(m.t[0] @ Rm.T + (a + b) / 2); self.c.append(m.c[0]); return self

    def blob(self, r, p, col, sub=2, rough=0.18, seed=0, top=None, flat=None, jit=0.05):
        """A lumpy ball (rock, bush, cloud). top: a colour for the faces looking up. flat: cut the top off at this height above p."""
        V, F = ico(sub); d = 1 + rough * noise(V[:, 0] * 1.7 + 5 * seed, V[:, 1] * 1.7 + V[:, 2] * 1.3, seed) + rough * 0.5 * noise(V[:, 2] * 3.1, V[:, 0] * 2.7 + V[:, 1], seed + 9)
        W = V * d[:, None] * np.array(r)
        if flat is not None:
            W[:, 1] = np.minimum(W[:, 1], flat)
        C = np.repeat(hx(col)[None], len(F), 0)
        if top is not None:
            t = W[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; C = mix(col, top, sstep(0.35, 0.75, n[:, 1]))
        return self.add(W + np.array(p), F, list(C), jit)

    def field(self, x, z, y, col, jit=0.03, wall=False):
        """A height field y[j, i] over x[i], z[j]; col[j, i] per cell corner. wall: x across, y up, the height goes toward +z."""
        ny, nx = y.shape; X, Z = np.meshgrid(x, z); V = np.stack([X, y, Z], -1).reshape(-1, 3) if not wall else np.stack([X, Z, y], -1).reshape(-1, 3)
        i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); a, b, c, d = i, i + 1, i + nx + 1, i + nx; alt = ((i // nx + i % nx) % 2 == 0)[:, None]
        F1 = np.where(alt, np.stack([a, d, c], 1), np.stack([a, d, b], 1)); F2 = np.where(alt, np.stack([a, c, b], 1), np.stack([b, d, c], 1)); F = np.concatenate([F1, F2])
        if wall:
            F = F[:, ::-1]
        return self.add(V, F, list(col.reshape(-1, 3)[F].mean(1)), jit)

    def join(self, o, s=1.0, p=(0, 0, 0), ry=0.0):
        for t, c in zip(o.t, o.c):
            self.t.append(t * s @ rot((0, ry, 0)).T + np.array(p)); self.c.append(c)
        return self

    def save(self, name, acc=False):
        T, C = np.concatenate(self.t), np.concatenate(self.c); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-9; T, C, n = T[ok], C[ok], n[ok] / ln[ok][:, None]
        T = T[:, ::-1]                                           # the engine's raw meshes are wound clockwise
        P = T.reshape(-1, 3).astype("<f4"); N = np.repeat(n, 3, 0).astype("<f4"); K = np.repeat(C, 3, 0).astype("<f4")
        blob = P.tobytes() + N.tobytes() + K.tobytes(); L = P.nbytes
        J = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0}}],
             "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "material": 0}]}], "buffers": [{"byteLength": len(blob)}],
             "bufferViews": [{"buffer": 0, "byteOffset": L * k, "byteLength": L} for k in range(3)],
             "accessors": [{"bufferView": k, "componentType": 5126, "count": len(P), "type": "VEC3", **({"min": P.min(0).tolist(), "max": P.max(0).tolist()} if k == 0 else {})} for k in range(3)]}
        j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
        f = os.path.join(ACC if acc else PROPS, f"adv_{name}.glb")
        open(f, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(blob), 0x004E4942) + blob)
        print(f"adv_{name}: {len(T)} triangles, {os.path.getsize(f) // 1024} KB")


_ICO = {}


def ico(sub):
    if sub not in _ICO:
        g = (1 + 5 ** .5) / 2; V = [np.array(v, float) / math.hypot(1, g) for v in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        for _ in range(sub):
            mid, G = {}, []
            def m(a, b):
                k = (min(a, b), max(a, b))
                if k not in mid:
                    v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); mid[k] = len(V) - 1
                return mid[k]
            for a, b, c in F:
                x, y, z = m(a, b), m(b, c), m(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
            F = G
        _ICO[sub] = (np.array(V), np.array(F))
    return _ICO[sub]


# ============================================================ plants, rocks, clouds
ROCK, ROCK2, MOSS = "#8E8A86", "#A9A39B", "#7FA056"
GRASS, GRASS2, GRASS3 = "#7DB84E", "#6AA544", "#95C75E"
PATH, PATH2 = "#E8D3A4", "#DCC491"


def pine(seed):
    m = Mesh(seed); R = m.R; m.cyl(0.5, 0.38, 3.2, (0, 1.6, 0), "#6E4B34", 7)
    for k in range(5):
        r = 3.4 - 0.58 * k; m.cyl(r, 0.12 if k == 4 else r * 0.30, 3.3 - 0.25 * k, (R.uniform(-.1, .1), 3.4 + 1.95 * k, R.uniform(-.1, .1)), ["#2F7A4A", "#35854F", "#3B9056", "#44995C", "#4FA665"][k], 9, (R.uniform(-.04, .04), R.uniform(0, 1), 0), 0.10)
    return m


def tree(seed):
    m = Mesh(seed); R = m.R; m.cyl(0.75, 0.45, 6.4, (0, 3.2, 0), "#7A5238", 8); m.rod((0, 4.4, 0), (2.0, 7.0, 0.5), 0.24, "#7A5238"); m.rod((0, 4.8, 0), (-1.7, 7.2, -0.6), 0.22, "#7A5238")
    G = ["#5FA845", "#6DB64E", "#57A043", "#7BC258"]
    for k, (x, y, z, r) in enumerate([(0, 9.4, 0, 3.3), (2.3, 7.9, 0.7, 2.4), (-2.2, 8.0, -0.6, 2.5), (0.5, 7.7, 2.2, 2.2), (-0.4, 8.0, -2.2, 2.3), (0.8, 11.3, -0.3, 2.1)]):
        m.blob((r, r * 0.86, r), (x + R.uniform(-.3, .3), y, z), G[k % 4], 2, 0.22, seed * 7 + k, top="#9AD36B", jit=0.07)
    return m


def bush():
    m = Mesh(4)
    for k, (x, z, r) in enumerate([(0, 0, 1.3), (1.2, 0.2, 0.95), (-1.1, 0.25, 1.0), (0.2, 0.8, 0.8)]):
        m.blob((r, r * 0.85, r), (x, r * 0.55, z), "#5C9E45", 2, 0.24, k, top="#8CC75F", jit=0.08)
    return m


def flowers():
    m = Mesh(6); R = m.R
    for k in range(13):
        x, z, h = R.uniform(-1.1, 1.1), R.uniform(-1.1, 1.1), R.uniform(0.45, 0.85); c = ["#FFFFFF", "#FFD84F", "#F27FA5", "#B58BEA"][k % 4]
        m.rod((x, 0, z), (x + 0.05, h, z), 0.035, "#5C9E45", 4)
        for a in range(5):
            b = a * 2 * PI / 5; m.blob((0.11, 0.05, 0.11), (x + 0.05 + 0.12 * math.cos(b), h, z + 0.12 * math.sin(b)), c, 0, 0)
        m.blob((0.08, 0.08, 0.08), (x + 0.05, h + 0.03, z), "#F5B52E", 0, 0)
    return tuft(9, m)


def tuft(n=11, m=None):
    m = m or Mesh(7); R = m.R
    for k in range(n):
        a, r, h = R.uniform(0, 2 * PI), R.uniform(0, 0.75), R.uniform(0.35, 0.8); x, z = r * math.cos(a), r * math.sin(a)
        m.cyl(0.075, 0.008, h, (x, h / 2, z), ["#5E9F3F", "#77B54C", "#8DC95C"][k % 3], 4, (R.uniform(-.3, .3), 0, R.uniform(-.3, .3)))
    return m


def reeds():
    m = Mesh(8); R = m.R
    for k in range(15):
        x, z, h = R.uniform(-1.2, 1.2), R.uniform(-.6, .6), R.uniform(2.0, 3.8); t = R.uniform(-.13, .13)
        m.cyl(0.07, 0.03, h, (x, h / 2 - 0.5, z), ["#6F9E48", "#84B254"][k % 2], 4, (0, 0, t))
        if k % 3 == 0:
            m.cyl(0.13, 0.13, 0.6, (x - math.sin(t) * h * 0.46, h * 0.96 - 0.5, z), "#7A4E2F", 6, (0, 0, t))
    return m


def rock(k):
    m = Mesh(20 + k); D = [[(1.6, 1.2, 1.4, 0, 0), (0.8, 0.65, 0.8, 1.5, 0.7)], [(1.2, 1.7, 1.1, 0, 0), (0.9, 0.9, 0.8, -1.1, 0.4)], [(2.6, 1.3, 1.7, 0, 0), (1.2, 1.5, 1.1, 1.4, -0.6), (0.7, 0.5, 0.6, -2.3, 0.9)]][k]
    for i, (a, b, c, x, z) in enumerate(D):
        m.blob((a, b, c), (x, b * 0.45, z), [ROCK, ROCK2, "#9A948C"][i], 2, 0.42, 31 * k + i, top="#BDB6AB" if i else "#B4AEA4", jit=0.07)
    return m


def slab():
    m = Mesh(3); m.blob((6.6, 5.2, 4.6), (0, -2.0, 0), ROCK, 3, 0.30, 5, top="#B9B2A6", flat=2.0, jit=0.08); m.blob((3.6, 3.4, 3.0), (-5.6, -2.0, 1.4), "#99938B", 2, 0.34, 8, top="#B5AFA4", flat=1.1, jit=0.08)
    m.blob((3.2, 3.4, 3.0), (5.8, -2.2, 0.8), "#8A857F", 2, 0.34, 12, top="#AFA99E", flat=1.4, jit=0.08); return m


def cloud(k):
    m = Mesh(40 + k); R = m.R
    for i in range(9):
        x = (i - 4) * 1.15 + R.uniform(-.3, .3); r = 1.9 - 0.27 * abs(i - 4) + R.uniform(-.2, .3); m.blob((r * 1.1, r * 0.8, r), (x, r * 0.35 + R.uniform(-.1, .3), R.uniform(-.7, .7)), "#E9F1FA", 2, 0.14, 10 * k + i, top="#FFFFFF", jit=0.015)
    return m


def gull():
    m = Mesh(1); m.blob((0.28, 0.26, 0.95), (0, 0, 0), "#FFFFFF", 1, 0); m.cyl(0.09, 0.01, 0.34, (0, 0, 1.05), "#F2A83B", 5, (PI / 2, 0, 0)); m.box((0.5, 0.05, 0.5), (0, 0.02, -1.0), "#DDE3EA")
    for s in (-1, 1):
        V = [(s * 0.1, 0.05, 0.4), (s * 0.1, 0.05, -0.35), (s * 1.3, 0.6, 0.25), (s * 1.3, 0.6, -0.3), (s * 2.6, 0.25, -0.35)]; F = [(0, 2, 1), (1, 2, 3), (2, 4, 3)]; F = F + [f[::-1] for f in F]
        m.add(V, F, ["#FFFFFF", "#F2F5F8", "#4C5560"] * 2)
    return m


def peak(k):
    """1 stud tall, about 1.7 wide: a craggy mountain, snow on top."""
    n = 46; g = np.linspace(-1, 1, n); X, Z = np.meshgrid(g, g); r = np.hypot(X, Z * 1.05); a = np.arctan2(Z, X)
    ridge = 0.12 * np.cos(a * (3 + k) + k * 2 + 3 * r) + 0.10 * np.cos(a * (7 - k) + 1.3 - 5 * r); h = np.clip(1 - r * (1.12 + ridge), 0, 1) ** (1.25 - 0.1 * k)
    h = h + sstep(0, 0.35, h) * (0.10 * fbm(X * 4, Z * 4, 60 + k) + 0.05 * fbm(X * 11, Z * 11, 70 + k)); h = h / h.max(); line = 0.60 + 0.10 * fbm(X * 6, Z * 6, 80 + k)
    col = mix("#6F9A5A", "#8C8D92", sstep(0.16, 0.34, h + 0.06 * fbm(X * 7, Z * 7, 5))); col = np.where((h > line)[..., None], hx("#FBFDFF"), col); m = Mesh(k); m.field(g, g, h - 0.02, col, 0.07); return m


# ============================================================ landscapes
def valley():
    n = 132; g = np.linspace(-200, 200, n); X, Z = np.meshgrid(g, g); riv = 26 * np.sin(Z / 46) + 9 * np.sin(Z / 17 + 1); d = np.abs(X - riv); R = np.hypot(X, Z)
    h = 3.5 * fbm(X / 38, Z / 38, 3) + 26 * sstep(70, 165, np.abs(X)) * (0.75 + 0.6 * fbm(X / 30, Z / 30, 9)) + 40 * sstep(140, 200, R) * (0.7 + 0.7 * np.abs(fbm(X / 24, Z / 24, 14))); h = h * sstep(7, 24, d) + 1.0; h = np.where(d < 7, -1.6, h)
    patch = noise(np.floor(X / 17 + 0.25 * Z / 17), np.floor(Z / 14), 33); farm = (np.abs(X) < 80) & (d > 16)
    col = mix(GRASS2, GRASS3, sstep(-0.6, 0.6, fbm(X / 14, Z / 14, 21))); col = np.where((farm & (patch > 0.35))[..., None], hx("#E3CB6A"), col); col = np.where((farm & (patch < -0.5))[..., None], hx("#A8CF62"), col)
    col = np.where(((d >= 7) & (d < 10))[..., None], hx("#EAD8A8"), col); col = np.where((h > 27)[..., None], mix("#8F938E", "#A7A8A6", sstep(-.5, .5, fbm(X / 9, Z / 9, 2))), col); col = np.where((h > 45 + 7 * fbm(X / 12, Z / 12, 4))[..., None], hx("#FFFFFF"), col)
    m = Mesh(2); m.field(g, g, h, col, 0.05); m.add([(-60, 0.2, -200), (60, 0.2, -200), (60, 0.2, 200), (-60, 0.2, 200)], [(0, 2, 1), (0, 3, 2)], "#4FA9DA", 0)
    Rn = m.R; hh = lambda x, z: h[int(round((z + 200) / 400 * (n - 1))), int(round((x + 200) / 400 * (n - 1)))]
    for _ in range(900):                                          # forest
        x, z = Rn.uniform(-170, 170), Rn.uniform(-170, 170)
        if abs(x - (26 * math.sin(z / 46) + 9 * math.sin(z / 17 + 1))) < 14 or noise(x / 22, z / 22, 50) < -0.05 or hh(x, z) > 30:
            continue
        s = Rn.uniform(2.4, 4.4); m.cyl(s * 0.55, 0.05, s * 1.9, (x, hh(x, z) + s * 0.8, z), ["#2F7A4A", "#3B8A50", "#4C9A55"][int(Rn.integers(3))], 5, jit=0.09)
    for _ in range(26):                                           # little houses
        x, z = Rn.uniform(-70, 70), Rn.uniform(-120, 120)
        if abs(x - (26 * math.sin(z / 46) + 9 * math.sin(z / 17 + 1))) < 15:
            continue
        y = hh(x, z); m.box((4, 3, 5), (x, y + 1.2, z), "#F4E9D4"); m.box((4.8, 2.0, 5.8), (x, y + 3.6, z), ["#C9553F", "#B5673F", "#8D5A48"][int(Rn.integers(3))], taper=0.25)
    return m


def cliff():
    """A rock wall facing +z, x -26..26, y -30..34, leaning back a little; smooth enough to climb along x 0 (surface z = -0.10 y there)."""
    x, y = np.linspace(-26, 26, 66), np.linspace(-30, 34, 80); X, Y = np.meshgrid(x, y); w = sstep(1.4, 5.5, np.abs(X))
    z = -0.10 * Y + w * (2.0 * fbm(X / 6.5, Y / 5.5, 11) + 0.9 * np.abs(fbm(X / 2.6, Y / 3.4, 17)) + 0.4) + 0.16 * noise(X / 0.9, Y / 0.9, 5) - 9.0 * sstep(12, 26, np.abs(X)) ** 2
    led = np.maximum(0, np.sin(Y * 0.72 + 1.6 * noise(X / 7, Y / 9, 3))) ** 8; z = z + 0.9 * led * w
    col = mix("#7E7873", "#A69C90", sstep(-0.7, 0.7, fbm(X / 5, Y / 2.2, 23))); col = np.where((led * w > 0.55)[..., None], hx("#86A85A"), col); col = np.where((fbm(X / 3, Y / 3, 29) > 0.55)[..., None], hx("#BDB3A4"), col)
    m = Mesh(5); m.field(x, y, z, col, 0.07, wall=True); return m


CLIFF_Z = lambda y: -0.10 * y


def meadow():
    """Flat path along x at z -16 (y 0), grass rising into hills behind it, falling away in front."""
    x, z = np.linspace(-70, 70, 100), np.linspace(-78, 14, 78); X, Z = np.meshgrid(x, z); d = np.abs(Z + 16)
    y = (0.5 * fbm(X / 9, Z / 9, 2) + 0.35) * sstep(3.0, 7, d) + 16 * sstep(-34, -78, Z) * (0.8 + 0.5 * fbm(X / 26, Z / 26, 6)) - 5 * sstep(-6, 8, Z)
    col = mix(GRASS2, GRASS3, sstep(-0.7, 0.7, fbm(X / 6, Z / 6, 8))); col = np.where((d < 2.7)[..., None], mix(PATH, PATH2, sstep(-.5, .5, fbm(X / 2, Z / 2, 4))), col); m = Mesh(7); m.field(x, z, y, col, 0.035); return m


def summit():
    """A mountain top at the middle (flat, y 12, radius 3.4), its rock falling to a low plain (y 0) with a path along x at z -20 and hills far behind."""
    x, z = np.linspace(-80, 80, 170), np.linspace(-110, 34, 154); X, Z = np.meshgrid(x, z); r = np.hypot(X * 0.94, Z) * (1 + 0.20 * fbm(X / 7, Z / 7, 31)); d = np.abs(Z + 20)
    k = 1 - sstep(4.0, 11.5, r); crag = sstep(3.6, 6.0, r) * (1 - sstep(11, 15, r)); g = (0.5 * fbm(X / 9, Z / 9, 2) + 0.35) * sstep(3.0, 7, d) + 20 * sstep(-58, -110, Z) * (0.8 + 0.5 * fbm(X / 26, Z / 26, 6))
    y = np.where(r < 4.0, 12.0, 12.0 * k ** 0.85 + (1 - k) * g + crag * (1.7 * fbm(X / 3.1, Z / 3.1, 37) + 0.8 * np.abs(fbm(X / 1.5, Z / 1.5, 41))))
    col = mix(GRASS2, GRASS3, sstep(-0.7, 0.7, fbm(X / 6, Z / 6, 8))); col = np.where((d < 2.7)[..., None], mix(PATH, PATH2, sstep(-.5, .5, fbm(X / 2, Z / 2, 4))), col)
    rk = mix("#7E7873", "#B0A698", sstep(-0.7, 0.7, fbm(X / 3, Z / 3, 23))); rk = np.where((r < 4.6)[..., None], mix("#A89F92", "#C6BCAC", sstep(-.6, .6, fbm(X / 1.6, Z / 1.6, 44))), rk); col = np.where((r < 11.8)[..., None], rk, col)
    m = Mesh(9); m.field(x, z, y, col, 0.05); return m


TRAIL_Y = lambda x: 0.20 * x


def trail():
    """A stony mountain trail along x, 9 wide at z 0, going down toward -x (y = 0.20 x); rough grass beside it, the ground falling away behind (z < -9) into the haze."""
    x, z = np.linspace(-90, 90, 160), np.concatenate([np.linspace(-90, -20, 30), np.linspace(-19, 24, 64), np.linspace(26, 60, 14)]); X, Z = np.meshgrid(x, z); d = np.abs(Z + 0.5 * noise(X / 6, 0 * X, 3)); w = sstep(4.4, 7.0, d)
    y = TRAIL_Y(X) + w * (0.55 + 0.9 * np.abs(fbm(X / 6, Z / 6, 12))) + 0.05 * noise(X / 0.8, Z / 0.8, 5) * (d > 2.2) - 34 * sstep(-10, -60, Z) * (0.8 + 0.4 * fbm(X / 22, Z / 22, 6)) + 0.9 * sstep(9, 20, Z)
    col = mix("#8FA653", "#B7B765", sstep(-0.7, 0.7, fbm(X / 6, Z / 6, 8))); col = np.where((d < 4.7)[..., None], mix("#C49A6A", "#D9B483", sstep(-.5, .5, fbm(X / 2.2, Z / 2.2, 4))), col); col = np.where(((w > 0.3) & (fbm(X / 4, Z / 4, 19) > 0.35))[..., None], mix("#8E857B", "#ABA192", sstep(-.5, .5, fbm(X / 2, Z / 2, 7))), col)
    m = Mesh(19); m.field(x, z, y, col, 0.05); return m


def boulder():
    """A big round rock, radius 1, its middle at the origin (turn it as it rolls)."""
    V, F = ico(4); n = 0.045 * fbm(V[:, 0] * 2.2 + 3, V[:, 1] * 2.2 + V[:, 2] * 1.7, 5) + 0.035 * fbm(V[:, 2] * 4.1, V[:, 0] * 3.7 + V[:, 1] * 4.4, 9); flat = np.zeros(len(V)); R = np.random.default_rng(6)
    for _ in range(26):                                           # knocked-off faces
        a = R.normal(size=3); a /= np.linalg.norm(a); flat = np.minimum(flat, np.minimum(0, R.uniform(0.86, 0.95) - V @ a))
    W = V * (1 + n + flat)[:, None]; c = W[F].mean(1); C = mix("#857A70", "#B0A292", sstep(-0.6, 0.6, fbm(c[:, 0] * 2.4 + c[:, 2], c[:, 1] * 2.4, 21))); crack = np.abs(fbm(c[:, 0] * 1.9 + 4, c[:, 1] * 1.9 - c[:, 2] * 1.6, 33)) < 0.035; C[crack] = C[crack] * 0.84
    m = Mesh(20); return m.add(W, F, list(C), 0.05)


def riverbank():
    """A channel along x (|z| < 11, bottom y -3), banks at y 1.0, a flat path along x at z -17 on the far bank, hills behind."""
    x = np.linspace(-90, 90, 120); z = np.concatenate([np.linspace(-90, -26, 34), np.linspace(-25, 25, 50), np.linspace(27, 60, 12)]); X, Z = np.meshgrid(x, z); e = np.abs(Z + 0.9 * noise(X / 7, 0 * X, 3) * (np.abs(Z + 17) > 3))
    y = -3 + 4.0 * sstep(9.6, 13.2, e) + sstep(20.5, 27, e) * (0.6 + 0.8 * fbm(X / 9, Z / 9, 2)) + 20 * sstep(-36, -90, Z) * (0.8 + 0.5 * fbm(X / 28, Z / 28, 6)); d = np.abs(Z + 17)
    col = mix(GRASS2, GRASS3, sstep(-0.7, 0.7, fbm(X / 6, Z / 6, 8))); col = np.where((y < 0.75)[..., None], hx("#D9C28E"), col); col = np.where((d < 2.2)[..., None], mix(PATH, PATH2, sstep(-.5, .5, fbm(X / 2, Z / 2, 4))), col); m = Mesh(8); m.field(x, z, y, col, 0.035); return m


# ============================================================ things
def raft():
    m = Mesh(11); R = m.R
    for i in range(7):
        z = -2.4 + 0.8 * i; L = 9.2 + R.uniform(-.7, .7); m.cyl(0.41, 0.41, L, (R.uniform(-.2, .2), -0.05, z), ["#A9764A", "#9C6B42", "#B58254"][i % 3], 9, (0, 0, PI / 2), 0.07, cap="#E2BC86")
    for x in (-3.3, 0, 3.3):
        m.box((0.42, 0.16, 5.7), (x, 0.40, 0), "#85593A")
        for i in range(7):
            m.box((0.60, 0.10, 0.20), (x, 0.47, -2.4 + 0.8 * i), "#E6D3A2", (0, 0.5 if i % 2 else -0.5, 0))
    return m


def oar():
    m = Mesh(12); m.rod((0, 1.6, 0), (0, -5.2, 0), 0.10, "#B98A55", 8); m.box((0.95, 1.9, 0.13), (0, -5.9, 0), "#D7A768", taper=0.8, r=(PI, 0, 0)); m.box((0.96, 0.3, 0.15), (0, -6.4, 0), "#E2584A"); m.box((0.6, 0.18, 0.18), (0, 1.62, 0), "#85593A"); return m


def extrude(m, pts, w, col, top=None):
    """An outline in the x-y plane (counter-clockwise), thick at the base and thin at the tip."""
    n = len(pts); ymax = max(p[1] for p in pts); th = [w * (1 - 0.85 * max(0, p[1]) / ymax) for p in pts]; c = np.mean(pts, 0)
    V = [(x, y, t / 2) for (x, y), t in zip(pts, th)] + [(x, y, -t / 2) for (x, y), t in zip(pts, th)] + [(c[0], c[1], w * 0.36), (c[0], c[1], -w * 0.36)]; F = []
    for i in range(n):
        j = (i + 1) % n; F += [(2 * n, i, j), (2 * n + 1, n + j, n + i), (i, n + i, n + j), (i, n + j, j)]
    return m.add(V, F, col, 0.05)


def fin():
    m = Mesh(13); return extrude(m, [(1.75, -1.6), (1.5, -0.6), (1.2, 0.1), (0.75, 1.0), (0.1, 1.9), (-0.65, 2.55), (-0.95, 2.5), (-0.8, 1.7), (-0.95, 0.8), (-1.35, 0.1), (-1.4, -0.6), (-1.5, -1.6)], 0.5, "#5F6E7E")


def glider():
    """Old patched hang glider: nose +z; the control bar's middle is the origin."""
    m = Mesh(14); K, H = [0, 3.4, 4.1], 3.4; cols = ["#E2584A", "#F6EBD2", "#F2B93B", "#F6EBD2", "#4C93C9", "#F6EBD2"]
    for s in (-1, 1):
        N = 6; le = lambda u: np.array([s * 7.4 * u, H + 0.15 + 0.65 * math.sin(u * PI) - 0.25 * u, 4.1 - 5.0 * u]); te = lambda u: np.array([s * 7.4 * u, H + 0.1 + 0.55 * math.sin(u * PI) - 0.1 * u, -1.6 - 0.35 * u + 0.5 * math.sin(u * N * PI) ** 2])
        for i in range(N):
            for q in range(2):
                a, b = (i + q / 2) / N, (i + (q + 1) / 2) / N; V = [le(a), le(b), te(b), te(a), (le(a) + te(a)) / 2 + [0, 0.35, 0], (le(b) + te(b)) / 2 + [0, 0.35, 0]]; F = [(0, 4, 1), (1, 4, 5), (4, 3, 5), (5, 3, 2)]; F = F if s < 0 else [f[::-1] for f in F]; F = [f[::-1] for f in F]
                m.add(V, F + [f[::-1] for f in F], cols[i], 0.02)
        m.rod(K, le(1.0), 0.10, "#6B4A33"); m.rod((0, H, 0.6), (s * 3.9, H + 0.35, 1.0), 0.08, "#6B4A33"); m.rod((0, H, 0.9), (s * 1.35, 0, 0), 0.075, "#7A5638"); m.rod((s * 1.35, 0.1, 0), le(0.62), 0.03, "#D8D4C8", 4)
        m.box((1.0, 0.03, 0.9), (s * 2.9, H + 1.12, 0.2), "#8FB36B", (0.12, 0.4, s * -0.05)); m.box((0.8, 0.03, 0.8), (s * 5.0, H + 0.98, -0.6), "#C98BC0", (0.1, -0.3, s * -0.12))
    m.rod((0, H, 4.1), (0, H, -2.2), 0.10, "#6B4A33"); m.rod((-1.35, 0, 0), (1.35, 0, 0), 0.085, "#7A5638"); m.rod((0, H, 0.6), (0, H + 1.6, 0.6), 0.07, "#6B4A33"); return m


def bicycle(col="#D9473B"):
    m = Mesh(15)
    for x in (-1.5, 1.5):
        for a in range(14):
            b0, b1 = a * PI / 7, (a + 1) * PI / 7; m.rod((x + 0.95 * math.cos(b0), 1.0 + 0.95 * math.sin(b0), 0), (x + 0.95 * math.cos(b1), 1.0 + 0.95 * math.sin(b1), 0), 0.08, "#2B2B30", 5)
            if a % 2 == 0:
                m.rod((x, 1.0, 0), (x + 0.9 * math.cos(b0), 1.0 + 0.9 * math.sin(b0), 0), 0.018, "#C9CCD2", 3)
    for a, b in (((-1.5, 1.0), (-0.75, 2.3)), ((-0.75, 2.3), (1.1, 2.4)), ((-0.1, 1.0), (1.1, 2.4)), ((-1.5, 1.0), (-0.1, 1.0)), ((-0.1, 1.0), (-0.85, 2.6)), ((1.5, 1.0), (1.0, 2.9))):
        m.rod((*a, 0), (*b, 0), 0.075, col)
    m.box((0.75, 0.16, 0.36), (-0.9, 2.68, 0), "#3A2A22"); m.rod((0.95, 2.95, -0.65), (0.95, 2.95, 0.65), 0.06, "#C9CCD2"); m.box((0.75, 0.6, 0.85), (1.55, 2.6, 0), "#C79A62"); return m


def school():
    """The school: 60 wide, 16 deep, two floors, a clock tower; front face at z 0."""
    m = Mesh(16); W, W2, TR, RF, GL = "#F1DDB5", "#E7CD9E", "#FFFFFF", "#C8624A", "#8CC3E0"
    m.box((60, 21, 16), (0, 10.5, -8), W, jit=0); m.box((61, 1.4, 17), (0, 1.2, -8), "#B77C5E", jit=0); m.box((60.6, 0.7, 16.6), (0, 11, -8), TR, jit=0); m.box((63, 5.5, 19), (0, 23.6, -8), RF, taper=0.82, jit=0.02)
    for f in range(2):
        for i in range(10):
            x = -26.1 + 5.8 * i
            if abs(x) < 6:
                continue
            y = 6.1 + 9.8 * f; m.box((4.1, 5.5, 0.5), (x, y, 0.1), TR, jit=0); m.box((3.5, 4.9, 0.5), (x, y, 0.2), GL, jit=0.06); m.box((0.2, 4.9, 0.6), (x, y, 0.22), TR, jit=0); m.box((3.5, 0.2, 0.6), (x, y + 0.6, 0.22), TR, jit=0); m.box((4.5, 0.4, 1.0), (x, y - 2.9, 0.25), TR, jit=0)
    m.box((14, 26, 4), (0, 13, 0.5), W2, jit=0); m.box((15, 1.0, 5), (0, 26, 0.5), TR, jit=0); m.box((8, 9, 6), (0, 30.8, -1), W2, jit=0); m.box((10, 7, 8), (0, 38.5, -1), RF, taper=0.05, jit=0.02)
    m.cyl(2.9, 2.9, 0.4, (0, 31, 2.1), "#7A5638", 24, (PI / 2, 0, 0), 0); m.cyl(2.5, 2.5, 0.5, (0, 31, 2.15), "#FFFFFF", 24, (PI / 2, 0, 0), 0); m.box((0.28, 1.9, 0.2), (0, 31.8, 2.45), "#2B2B30", jit=0); m.box((0.25, 1.4, 0.2), (0.55, 31.4, 2.5), "#2B2B30", (0, 0, -1.0), jit=0)
    for x in (-3.6, 3.6):
        m.box((1.2, 9.4, 1.2), (x, 4.7, 4.4), TR, jit=0)
    m.box((10.4, 1.4, 4.4), (0, 10.0, 3.6), TR, jit=0); m.box((6.0, 8.2, 0.5), (0, 4.6, 2.4), "#7A5136", jit=0); m.box((0.16, 8.2, 0.6), (0, 4.6, 2.45), "#4E3322", jit=0)
    for x in (-1.5, 1.5):
        m.box((1.9, 3.4, 0.5), (x, 6.2, 2.5), GL, jit=0)
    for i in range(3):
        m.box((11 + 2 * i, 0.45, 3.4 + 1.2 * i), (0, 1.1 - 0.45 * i, 4.4 + 0.6 * i), "#CFC6B6", jit=0.02)
    for x in (-4.6, 4.6):
        m.box((2.6, 6.0, 0.5), (x, 18.0, 2.5), GL, jit=0)
    m.box((4.4, 6.0, 0.5), (0, 18, 2.5), GL, jit=0); return m


def backpack():
    m = Mesh(17); w, g, d = "#FFFFFF", "#C9C9C9", "#4A4A4E"
    m.box((1.50, 1.55, 0.72), (0, -0.05, -0.90), w, jit=0.0); m.box((1.30, 0.34, 0.60), (0, 0.86, -0.88), w, taper=0.72, jit=0); m.box((1.10, 0.70, 0.26), (0, -0.38, -1.36), g, jit=0); m.box((1.14, 0.14, 0.32), (0, 0.02, -1.36), d, jit=0); m.box((1.56, 0.08, 0.78), (0, 0.52, -0.90), d, jit=0)
    for s in (-1, 1):
        m.box((0.26, 1.35, 0.09), (s * 0.62, 0.36, 0.555), d, jit=0); m.box((0.26, 0.09, 1.2), (s * 0.62, 1.055, 0.0), d, jit=0); m.box((0.30, 0.16, 0.13), (s * 0.62, 0.0, 0.57), "#D8D4C8", jit=0); m.box((0.09, 0.2, 1.1), (s * 1.02, -0.32, -0.05), d, jit=0); m.box((0.34, 0.2, 0.09), (s * 0.85, -0.32, 0.555), d, jit=0)
    m.box((0.5, 0.10, 0.12), (0, 1.12, -0.80), d, jit=0); return m


def hair_leaf():
    """A dry leaf and a small twig caught in dad's hair (joint neck, "at": [0, 0, 0]): each is put on the surface of dad_hair.glb (preset dadHair), on his left."""
    raw = open(os.path.join(ACC, "dad_hair.glb"), "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]; T = []
    def get(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3}[a["type"]]; return np.frombuffer(B, {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for me in J["meshes"]:
        for p in me["primitives"]:
            P = get(p["attributes"]["POSITION"]).astype(float); T.append(P[get(p["indices"]).ravel()].reshape(-1, 3, 3) if "indices" in p else P.reshape(-1, 3, 3))
    T = np.concatenate(T); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); T = (T - [(lo[0] + hi[0]) / 2, hi[1], (lo[2] + hi[2]) / 2]) * [-1, 1, -1] + [0, 1.54, 0.03]
    def top(x, z):                                                # the hair's height over (x, z)
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2]); D = np.where(np.abs(D) < 1e-9, 1e-9, D)
        u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / D; v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / D; ok = (u >= 0) & (v >= 0) & (u + v <= 1); return float((u * a[:, 1] + v * b[:, 1] + (1 - u - v) * c[:, 1])[ok].max())
    m = Mesh(22); x, z = 0.34, 0.22; o = np.array([x, top(x, z) - 0.03, z]); L, N = 0.95, 9; ax, up = np.array([0.30, 0.62, -0.55]), np.array([0.75, 0.45, 0.35]); ax /= np.linalg.norm(ax); sd = np.cross(up, ax); sd /= np.linalg.norm(sd); nr = np.cross(ax, sd); V, F, C = [], [], []
    for i in range(N + 1):                                        # the leaf: a folded, curled blade with a toothed edge
        u = i / N; w = 0.30 * math.sin(PI * u ** 0.75) ** 0.8 * (1 + 0.16 * (-1) ** i) if 0 < i < N else 0.0; mid = o + ax * (0.12 + L * u) + nr * (0.16 * math.sin(PI * u)); V += [mid + sd * w + nr * 0.35 * w, mid, mid - sd * w + nr * 0.35 * w]
    for i in range(N):
        for q in (0, 1):
            a, b, c, d = 3 * i + q, 3 * i + q + 1, 3 * i + q + 4, 3 * i + q + 3; F += [(a, b, c), (a, c, d)]; C += [["#7FA83C", "#93B94A"][q]] * 2
    m.add(V, F + [f[::-1] for f in F], C + C, 0.06); m.rod(o - ax * 0.05, o + ax * 0.16, 0.025, "#7A6A35", 5)
    for i in range(N - 1):
        m.rod(V[3 * i + 1] + nr * 0.012, V[3 * i + 4] + nr * 0.012, 0.014, "#C9D68A", 4)
    x, z = 0.20, -0.28; o = np.array([x, top(x, z) - 0.08, z]); a, b, c = o, o + [0.22, 0.42, -0.10], o + [0.30, 0.86, -0.34]; br = "#6B4527"
    m.rod(a, b, 0.055, br, 6); m.rod(b, c, 0.042, br, 6); m.rod(b, b + np.array([0.26, 0.24, 0.16]), 0.032, br, 5); m.rod((b + c) / 2, (b + c) / 2 + np.array([-0.10, 0.28, 0.06]), 0.026, br, 5); m.blob((0.05, 0.05, 0.05), b, "#5A3A20", 1, 0); return m


def straw_hat():
    m = Mesh(18); n = 22; prof = [(1.62, -0.20), (1.15, 0.02), (0.74, 0.10), (0.66, 0.62), (0.40, 0.80), (0.0, 0.83)]; cs = ["#E4C27A", "#EACB88", "#C5473B", "#E9CA85", "#EFD496"]
    for (r0, y0), (r1, y1), c in zip(prof, prof[1:], cs):
        a = np.linspace(0, 2 * PI, n, endpoint=False); V = np.concatenate([np.stack([r * np.cos(a), 0 * a + y, -r * np.sin(a)], 1) for r, y in ((r0, y0), (r1, y1))]); F = []
        for i in range(n):
            j = (i + 1) % n; F += [(i, j, n + j), (i, n + j, n + i)]
        m.add(V, F, c, 0.05)
        if r0 > 0.8:
            m.add(V - [0, 0.05, 0], [f[::-1] for f in F], "#CFAE66", 0.04)
    return m


ALL = {**{f"pine{k}": (lambda k=k: pine(k + 1)) for k in range(2)}, **{f"tree{k}": (lambda k=k: tree(k + 1)) for k in range(2)}, "bush": bush, "flowers": flowers, "tuft": tuft, "reeds": reeds, **{f"rock{k}": (lambda k=k: rock(k)) for k in range(3)}, "slab": slab,
       **{f"cloud{k}": (lambda k=k: cloud(k)) for k in range(3)}, "gull": gull, **{f"peak{k}": (lambda k=k: peak(k)) for k in range(2)}, "valley": valley, "cliff": cliff, "meadow": meadow, "summit": summit, "trail": trail, "boulder": boulder, "riverbank": riverbank, "raft": raft, "oar": oar, "fin": fin, "glider": glider, "bicycle": bicycle, "school": school}
if __name__ == "__main__":
    want = sys.argv[1:]
    for k, f in ALL.items():
        if not want or k in want:
            f().save(k)
    for k, f in {"backpack": backpack, "straw_hat": straw_hat, "hair_leaf": hair_leaf}.items():
        if not want or k in want:
            f().save(k, acc=True)
