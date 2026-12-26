"""Procedural house slipper (open-toe slide with a plush strap) as textured GLB files.

Run: python3 tools/make_slipper.py
Writes:
  assets/props/slipper.glb            right-foot slipper; the toe tip at the origin, the heel along -z, the sole bottom at y = 0
                                      (length 1.0, so a prop's "scale" is its length in studs)
  assets/accessories/slipper_hand.glb left-foot slipper held by the heel like a hammer (toe along +z, footbed up), for a hand,
                                      length 1.75 (character studs)

Three textured parts: a rubber outsole (tread underneath), a foam midsole and a terry-cloth footbed (worn where the foot
presses), and a padded plush strap with stitched edges. Textures are drawn with PIL; the GLB is written by hand.
"""
import io
import json
import math
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RNG = np.random.default_rng(7)

# ------------------------------------------------------------------ outline (length 1, heel s = 0 .. toe s = 1)
OUT = [(0.0, 0.150), (0.15, 0.152), (0.35, 0.150), (0.55, 0.178), (0.72, 0.190), (0.86, 0.182), (1.0, 0.16)]   # little-toe side (+x)
INN = [(0.0, 0.150), (0.15, 0.148), (0.40, 0.118), (0.58, 0.168), (0.74, 0.185), (0.86, 0.184), (1.0, 0.17)]   # arch side (-x)
HEEL_R, TOE_R = 0.13, 0.17


def interp(tab, s):
    """Smooth (Catmull-Rom) through the control points."""
    xs, ys = zip(*tab)
    i = max(0, min(len(xs) - 2, int(np.searchsorted(xs, s, side="right")) - 1))
    u = (s - xs[i]) / (xs[i + 1] - xs[i])
    p0, p1, p2, p3 = ys[max(0, i - 1)], ys[i], ys[i + 1], ys[min(len(ys) - 1, i + 2)]
    return float(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))


def half_widths(s, inset=0.0):
    """(-x side, +x side) of the outline at s, rounded at the heel and the toe, moved in by inset."""
    r = 1.0
    if s < HEEL_R:
        r = math.sqrt(max(0.0, 1 - ((HEEL_R - s) / HEEL_R) ** 2))
    elif s > 1 - TOE_R:
        r = math.sqrt(max(0.0, 1 - ((s - (1 - TOE_R)) / TOE_R) ** 2))
    shift = 0.025 * max(0.0, (s - 0.6) / 0.4)          # toe box leans toward the big toe
    a, b = interp(INN, s) * r, interp(OUT, s) * r
    return -max(0.0, a - inset) - shift, max(0.0, b - inset) - shift


def thick(s):
    return 0.088 - 0.03 * s            # a gentle wedge: thicker at the heel


def stations(n=72, inset=0.0):
    u = np.linspace(0, 1, n)
    s = (1 - np.cos(np.pi * u)) / 2     # dense at the rounded ends
    lo, hi = inset * 0.9, 1 - inset * 0.9
    return lo + (hi - lo) * s


# ------------------------------------------------------------------ mesh helpers
class Part:
    def __init__(self):
        self.P, self.UV, self.I = [], [], []

    def add(self, p, uv):
        self.P.append(p); self.UV.append(uv)
        return len(self.P) - 1

    def quad(self, a, b, c, d):        # a-b-c-d clockwise seen from outside (the winding the normals are taken from)
        self.I += [a, c, b, a, d, c]

    def normals(self):
        P = np.array(self.P, dtype=np.float64); N = np.zeros_like(P)
        I = np.array(self.I).reshape(-1, 3)
        f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        for k in range(3):
            np.add.at(N, I[:, k], f)
        n = np.linalg.norm(N, axis=1, keepdims=True); n[n == 0] = 1
        return N / n


def z_of(s):          # toe tip at z = 0, heel at z = -1
    return s - 1.0


# ------------------------------------------------------------------ sole: a ring stack around the outline, capped top and bottom
def build_sole():
    S = stations()
    M = 14                                              # samples across for the caps
    # profile rings: (height as a fraction 0..1 of the local thickness, or absolute y if negative-coded) and inset
    rings_out = [(0.000, 0.016), (0.004, 0.007), (0.012, 0.002), (0.022, 0.000), (0.030, 0.000)]           # rubber outsole
    rings_mid = [(0.030, 0.000), (0.033, 0.005), (0.037, 0.000), ("T-0.012", 0.000), ("T-0.004", 0.005), ("T", 0.013)]
    outsole, midsole, bed = Part(), Part(), Part()

    def ring_y(h, s):
        if isinstance(h, str):
            return thick(s) + (float(h[1:]) if len(h) > 1 else 0.0)
        return h

    def side(part, rings, v0, v1):
        # around the outline: the +x side from heel to toe, then the -x side from toe back to heel (a closed loop)
        loop = [(s, 1) for s in S] + [(s, -1) for s in S[::-1][1:-1]]
        per = []
        for (s, sd) in loop:
            per.append((s, sd))
        L = len(per)
        ids = []
        for r, (h, ins) in enumerate(rings):
            row = []
            for k, (s, sd) in enumerate(per):
                a, b = half_widths(s, ins)
                x = b if sd > 0 else a
                y = ring_y(h, s)
                ss = min(max(s, ins * 0.9), 1 - ins * 0.9)
                row.append(part.add((x, y, z_of(ss)), (k / L * 6.0, v0 + (v1 - v0) * r / (len(rings) - 1))))
            ids.append(row)
        for r in range(len(rings) - 1):
            for k in range(L):
                k2 = (k + 1) % L
                part.quad(ids[r][k], ids[r][k2], ids[r + 1][k2], ids[r + 1][k])

    side(outsole, rings_out, 0.0, 1.0)
    side(midsole, rings_mid, 0.0, 1.0)

    # bottom cap (outsole tread), inset like the lowest ring, facing down
    ins = rings_out[0][1]
    grid = []
    for s in S:
        a, b = half_widths(s, ins)
        ss = min(max(s, ins * 0.9), 1 - ins * 0.9)
        grid.append([outsole.add((a + (b - a) * j / (M - 1), 0.0, z_of(ss)), ((a + (b - a) * j / (M - 1) + 0.25) / 0.5, ss)) for j in range(M)])
    for i in range(len(S) - 1):
        for j in range(M - 1):
            outsole.quad(grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])

    # footbed: inside the top ring, dished where the heel and the ball of the foot sit, a raised toe ridge
    ins = rings_mid[-1][1]
    grid = []
    for s in S:
        a, b = half_widths(s, ins)
        ss = min(max(s, ins * 0.9), 1 - ins * 0.9)
        row = []
        for j in range(M):
            f = j / (M - 1); x = a + (b - a) * f
            edge = 4 * f * (1 - f)                       # 0 at the rim, 1 in the middle
            dish = 0.010 * edge * (math.exp(-((ss - 0.18) / 0.12) ** 2) + 0.8 * math.exp(-((ss - 0.68) / 0.1) ** 2))
            ridge = 0.006 * math.exp(-((ss - 0.86) / 0.03) ** 2) * edge
            arch = 0.008 * math.exp(-((ss - 0.42) / 0.1) ** 2) * max(0.0, 1 - f * 2.2)   # arch support on the -x side
            y = thick(ss) - 0.003 * edge - dish + ridge + arch
            row.append(bed.add((x, y, z_of(ss)), ((x + 0.25) / 0.5, ss)))
        grid.append(row)
    for i in range(len(S) - 1):
        for j in range(M - 1):
            bed.quad(grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
    return outsole, midsole, bed


# ------------------------------------------------------------------ strap: a padded band arching over the forefoot
def build_strap():
    part = Part()
    S0, S1 = 0.53, 0.77                 # band across these stations
    N, K = 40, 28                       # samples along the arch, around the band's cross-section
    TH = 0.05                           # padding thickness
    sm = (S0 + S1) / 2

    def arch(theta, s):                 # centre line of the band: from the -x rim over the top to the +x rim
        a, b = half_widths(s, -0.004)
        cx, hw = (a + b) / 2, (b - a) / 2
        base = thick(s) - 0.016
        h = 0.20 - 0.07 * abs(s - sm) / (S1 - S0)    # taller in the middle of the band (padded, rounded)
        x = cx - hw * math.cos(theta)
        y = base + h * math.sin(theta) ** 0.85
        return x, y

    rows = []
    for i in range(N + 1):
        th = math.pi * i / N
        row = []
        for k in range(K):
            ph = 2 * math.pi * k / K
            c, sn = math.cos(ph), math.sin(ph)
            os_ = (abs(c) ** 0.35) * (1 if c >= 0 else -1)                # superellipse: a padded, rounded slab
            on = (abs(sn) ** 0.5) * (1 if sn >= 0 else -1)
            s = sm + os_ * (S1 - S0) / 2
            x, y = arch(th, s)
            # arch normal (outward), from the tangent
            x1, y1 = arch(min(math.pi, th + 1e-3), s); x0, y0 = arch(max(0, th - 1e-3), s)
            tx, ty = x1 - x0, y1 - y0; L = math.hypot(tx, ty) or 1
            nx, ny = ty / L, -tx / L
            if ny < 0 or (abs(ny) < 1e-6 and nx * (x - 0) < 0):
                nx, ny = -nx, -ny
            puff = 1 + 0.25 * math.sin(th) ** 2                             # fuller over the top
            x += nx * on * TH / 2 * puff; y += ny * on * TH / 2 * puff
            row.append(part.add((x, y, z_of(s)), (i / N, k / K)))
        rows.append(row)
    for i in range(N):
        for k in range(K):
            k2 = (k + 1) % K
            part.quad(rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k])
    return part


# ------------------------------------------------------------------ textures
def noise(w, h, scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((max(2, h // scale), max(2, w // scale)))
    return np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255


def img_bytes(arr):
    b = io.BytesIO(); Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(b, "PNG", optimize=True); return b.getvalue()


def tex_outsole():
    W, H = 512, 1024        # u across, v along (heel at v = 0)
    base = np.array([62, 58, 56], np.float32)
    n = noise(W, H, 4, 1)[..., None] * 18 + noise(W, H, 40, 2)[..., None] * 14
    img = np.ones((H, W, 3), np.float32) * base + n - 16
    hm = Image.new("L", (W, H), 0); d = ImageDraw.Draw(hm)
    for k in range(-4, 60):                     # chevron tread across the forefoot and heel
        y = k * 22
        d.line([(0, y + 40), (W / 2, y), (W, y + 40)], fill=255, width=7)
    for x in (W * 0.1, W * 0.9):                # perimeter groove
        d.line([(x, 0), (x, H)], fill=255, width=5)
    d.rectangle([W * 0.3, H * 0.33, W * 0.7, H * 0.5], fill=0)                  # smooth arch pad (no tread)
    d.ellipse([W * 0.33, H * 0.36, W * 0.67, H * 0.47], outline=160, width=4)   # a moulded oval logo ring
    g = np.array(hm.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
    img = img * (1 - 0.55 * g)
    dirt = noise(W, H, 60, 3)[..., None]
    img = img * (0.85 + 0.25 * dirt)
    return img_bytes(img)


def tex_midsole():
    W, H = 1024, 64        # u around the outline (6 repeats), v up
    v = np.linspace(0, 1, H)[:, None, None]
    base = np.array([236, 228, 218], np.float32)
    img = np.ones((H, W, 3), np.float32) * base
    img += (noise(W, H, 2, 4)[..., None] - 0.5) * 10                       # foam grain
    img *= 1 - 0.10 * np.exp(-((v - 0.06) / 0.05) ** 2)                    # shadowed groove above the rubber
    img *= 1 - 0.06 * np.exp(-((v - 0.95) / 0.05) ** 2)
    scuff = noise(W, H, 30, 5)[..., None]
    img *= 1 - 0.12 * np.clip((scuff - 0.6) * 4, 0, 1) * (1 - v)
    return img_bytes(img)


def tex_rubber_side():
    W, H = 1024, 64
    img = np.ones((H, W, 3), np.float32) * np.array([66, 62, 60], np.float32)
    img += (noise(W, H, 3, 6)[..., None] - 0.5) * 16
    x = np.arange(W)[None, :, None]
    img *= 1 - 0.18 * (np.sin(x / W * 2 * np.pi * 6 * 18) > 0.85)          # moulded ribs on the side wall
    return img_bytes(img)


def tex_footbed():
    W, H = 512, 1024
    base = np.array([238, 196, 200], np.float32)                           # pale pink terry
    img = np.ones((H, W, 3), np.float32) * base
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    loops = (np.sin(x * 1.9) * np.sin(y * 1.9) + 1) / 2                    # terry loops
    img *= (0.9 + 0.1 * loops[..., None])
    img += (noise(W, H, 2, 8)[..., None] - 0.5) * 22
    # worn footprint: heel and ball of the foot darker, toes as five smudges
    u, v = x / W, y / H
    wear = 0.55 * np.exp(-(((u - 0.5) / 0.2) ** 2 + ((v - 0.18) / 0.1) ** 2)) + 0.45 * np.exp(-(((u - 0.47) / 0.24) ** 2 + ((v - 0.68) / 0.08) ** 2))
    for k, (tu, tv) in enumerate(((0.34, 0.88), (0.46, 0.9), (0.56, 0.89), (0.65, 0.87), (0.73, 0.84))):
        wear += (0.5 if k == 0 else 0.3) * np.exp(-(((u - tu) / 0.045) ** 2 + ((v - tv) / 0.03) ** 2))
    wear *= 0.6 + 0.6 * noise(W, H, 16, 9)
    img *= (1 - 0.22 * np.clip(wear, 0, 1))[..., None]
    img -= np.array([0, 8, 10], np.float32) * np.clip(wear, 0, 1)[..., None]   # slightly greyer where worn
    # stitched piping round the rim: a darker band with a dashed stitch line
    a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a)
    d.rounded_rectangle([14, 10, W - 14, H - 10], radius=200, outline=255, width=10)
    band = np.array(a.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    img = img * (1 - 0.25 * band) + np.array([200, 110, 130], np.float32) * 0.25 * band
    st = Image.new("L", (W, H), 0); d = ImageDraw.Draw(st)
    d.rounded_rectangle([34, 30, W - 34, H - 30], radius=190, outline=255, width=3)
    stm = np.array(st, np.float32) / 255
    dash = ((np.floor((x + y) / 9) % 2) == 0).astype(np.float32)
    img = img * (1 - 0.35 * (stm * dash)[..., None])
    return img_bytes(img)


def tex_strap():
    W, H = 1024, 512          # u along the arch, v around the band (v 0..0.5 the outer face)
    base = np.array([214, 112, 140], np.float32)                           # dusty rose plush
    img = np.ones((H, W, 3), np.float32) * base
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    fur = noise(W, H, 1, 10) * 0.6 + noise(W, H, 3, 11) * 0.4
    img *= (0.82 + 0.3 * fur)[..., None]
    streak = noise(W, H // 8, 1, 12)
    streak = np.array(Image.fromarray((streak * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
    img *= (0.94 + 0.1 * streak)[..., None]                                # pile direction
    v = y / H
    # inner face (v 0.5..1, against the foot) smoother and lighter lining
    inner = (v > 0.5).astype(np.float32)[..., None]
    img = img * (1 - inner) + inner * (np.array([236, 190, 198], np.float32) * (0.95 + 0.05 * fur[..., None]))
    # piping at both edges (v 0 and v 0.5) and dashed stitching just inside them
    edge = np.exp(-(np.minimum(np.abs(v - 0.0), np.abs(v - 1.0)) / 0.02) ** 2) + np.exp(-((v - 0.5) / 0.02) ** 2)
    img = img * (1 - 0.35 * edge[..., None]) + np.array([150, 60, 85], np.float32) * 0.35 * edge[..., None]
    dash = ((np.floor(x / 10) % 2) == 0).astype(np.float32)
    for sv in (0.07, 0.43):
        line = np.exp(-((v - sv) / 0.006) ** 2) * dash
        img = img * (1 - 0.45 * line[..., None]) + np.array([250, 225, 230], np.float32) * 0.45 * line[..., None]
    # soft shading in the folds near the rims of the arch (u near 0 and 1)
    u = x / W
    img *= (0.8 + 0.2 * np.clip(np.minimum(u, 1 - u) * 10, 0, 1))[..., None]
    return img_bytes(img)


# ------------------------------------------------------------------ GLB writer
def write_glb(path, parts):
    """parts: [(Part, png bytes)]. One mesh, one primitive per part."""
    bin_ = bytearray(); views, accs, prims, mats, texs, imgs = [], [], [], [], [], []

    def view(data, target=None):
        while len(bin_) % 4:
            bin_.append(0)
        off = len(bin_); bin_.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        views.append(v); return len(views) - 1

    for part, png, P, N in parts:
        P = np.asarray(P, np.float32); N = np.asarray(N, np.float32); UV = np.asarray(part.UV, np.float32); I = np.asarray(part.I, np.uint32).reshape(-1, 3)[:, ::-1].ravel().copy()   # Babylon's front-face winding (the reverse of the one the normals are built from)
        a = {}
        a["POSITION"] = len(accs); accs.append({"bufferView": view(P.tobytes(), 34962), "componentType": 5126, "count": len(P), "type": "VEC3",
                                                 "min": P.min(0).tolist(), "max": P.max(0).tolist()})
        a["NORMAL"] = len(accs); accs.append({"bufferView": view(N.tobytes(), 34962), "componentType": 5126, "count": len(N), "type": "VEC3"})
        if png is not None:
            a["TEXCOORD_0"] = len(accs); accs.append({"bufferView": view(UV.tobytes(), 34962), "componentType": 5126, "count": len(UV), "type": "VEC2"})
        look = getattr(part, "look", None)                              # tools/sculpt.py: colours painted per vertex, {gloss, metal, alpha}
        if look is not None:
            c = np.round(np.clip(np.asarray(part.C, np.float32), 0, 1) * 255).astype(np.uint8); c = np.concatenate([c, np.full((len(c), 1), 255, np.uint8)], 1)
            a["COLOR_0"] = len(accs); accs.append({"bufferView": view(c.tobytes(), 34962), "componentType": 5121, "normalized": True, "count": len(c), "type": "VEC4"})
        ii = len(accs); accs.append({"bufferView": view(I.tobytes(), 34963), "componentType": 5125, "count": len(I), "type": "SCALAR"})
        pbr = {"metallicFactor": 0, "roughnessFactor": 0.9}
        if png is None:
            pbr["baseColorFactor"] = [1, 1, 1, 1]
        else:
            imgs.append({"bufferView": view(png), "mimeType": "image/png"}); texs.append({"source": len(imgs) - 1}); pbr["baseColorTexture"] = {"index": len(texs) - 1}
        mats.append({"pbrMetallicRoughness": pbr, **({"extras": {"paint": True, **look}} if look is not None else {})})
        prims.append({"attributes": a, "indices": ii, "material": len(mats) - 1})
    js = {"asset": {"version": "2.0", "generator": "make_slipper.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": prims}], "materials": mats, **({"textures": texs, "images": imgs} if imgs else {}), "accessors": accs, "bufferViews": views,
          "buffers": [{"byteLength": len(bin_)}]}
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * (-len(jb) % 4)
    while len(bin_) % 4:
        bin_.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(bin_)) + struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(out)
    print(path, len(out) // 1024, "KB")


def main():
    outsole, midsole, bed = build_sole()
    strap = build_strap()
    tx = {"outsole": tex_outsole(), "rubber": tex_rubber_side(), "mid": tex_midsole(), "bed": tex_footbed(), "strap": tex_strap()}
    # the outsole part holds its side wall and the tread underneath: split by normal direction so each gets its texture
    def split_bottom(part):
        Nn = part.normals(); side, bot = Part(), Part(); ms, mb = {}, {}
        I = np.array(part.I).reshape(-1, 3)
        P = np.array(part.P)
        for tri in I:
            f = np.cross(P[tri[1]] - P[tri[0]], P[tri[2]] - P[tri[0]])
            dst, mp = (bot, mb) if f[1] < -0.9 * np.linalg.norm(f) and P[tri][:, 1].max() < 1e-6 else (side, ms)
            for v in tri:
                if v not in mp:
                    mp[v] = dst.add(part.P[v], part.UV[v])
                dst.I.append(mp[v])
        return side, bot
    oside, obot = split_bottom(outsole)
    parts = [(oside, tx["rubber"]), (obot, tx["outsole"]), (midsole, tx["mid"]), (bed, tx["bed"]), (strap, tx["strap"])]

    def emit(path, xf, nxf, scale, mirror=False):
        out = []
        for part, png in parts:
            P = np.array(part.P, np.float64); N = part.normals()
            if mirror:
                P[:, 0] *= -1; N[:, 0] *= -1
                q = Part(); q.P, q.UV = part.P, part.UV
                q.I = list(np.array(part.I).reshape(-1, 3)[:, ::-1].ravel())
                part2 = q
            else:
                part2 = part
            out.append((part2, png, xf(P) * scale, nxf(N)))
        write_glb(path, out)

    ident = lambda a: a
    emit(os.path.join(ROOT, "assets/props/slipper.glb"), ident, ident, 1.0)
    # held by the heel: the heel at z = 0, the toe at z = +1 (the accessory fit centres it anyway)
    held = lambda a: a + np.array([0, 0, 1.0])
    emit(os.path.join(ROOT, "assets/accessories/slipper_hand.glb"), held, ident, 1.75, mirror=True)


if __name__ == "__main__":
    main()
