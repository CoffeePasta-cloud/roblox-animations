"""Procedural impact crack in a painted plaster wall, as a decal texture and a matching normal map.

Run: python3 tools/make_crack.py
Writes assets/props/wall_crack.png (RGBA, transparent where the wall is untouched) and assets/props/wall_crack_n.png
(tangent-space normal map). The impact is in the centre: a crushed hole, a ring where the paint has spalled off the plaster,
radial cracks that taper and branch, spider-web arcs between them, hairlines, a few missing flakes and a fine plaster dust.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N = 1024            # output size
SS = 2              # supersampling for the line work
R = np.random.default_rng(11)


def noise(scale, seed, n=N):
    r = np.random.default_rng(seed)
    small = r.random((max(2, n // scale), max(2, n // scale)))
    return np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255


def blob(cx, cy, r0, r1, k, seed, n=N):
    """Irregular closed polygon (a chipped outline)."""
    r = np.random.default_rng(seed); pts = []
    rad = r.uniform(r0, r1, k)
    rad = (rad + np.roll(rad, 1) + np.roll(rad, -1)) / 3 * r.uniform(0.85, 1.15, k)
    for i in range(k):
        a = 2 * math.pi * i / k + r.uniform(-0.12, 0.12)
        pts.append((cx + rad[i] * math.cos(a), cy + rad[i] * math.sin(a)))
    return pts


def main():
    C = N * SS / 2
    crack = Image.new("L", (N * SS, N * SS), 0); dc = ImageDraw.Draw(crack)
    hair = Image.new("L", (N * SS, N * SS), 0); dh = ImageDraw.Draw(hair)
    flakes = Image.new("L", (N * SS, N * SS), 0); df = ImageDraw.Draw(flakes)
    ends = []

    def walk(x, y, ang, length, w0, depth, draw, seed_ang=0.2):
        """A jagged crack: short straight segments with angle jitter, tapering; may branch."""
        seg = 9 * SS; n = max(2, int(length / seg)); pts = [(x, y)]
        for i in range(n):
            ang += R.normal(0, seed_ang)
            ang = ang * 0.85 + base * 0.15 if depth == 0 else ang
            x += seg * math.cos(ang) * R.uniform(0.6, 1.4); y += seg * math.sin(ang) * R.uniform(0.6, 1.4)
            pts.append((x, y))
        for i in range(len(pts) - 1):
            f = i / (len(pts) - 1)
            w = max(1, int(round(w0 * (1 - f) ** 1.3 + SS * 0.6)))
            draw.line([pts[i], pts[i + 1]], fill=255, width=w)
            if w > 3:
                draw.ellipse([pts[i + 1][0] - w / 2, pts[i + 1][1] - w / 2, pts[i + 1][0] + w / 2, pts[i + 1][1] + w / 2], fill=255)
            if depth < 2 and R.random() < (0.07 if depth == 0 else 0.03) and f < 0.7:
                b = ang + R.choice([-1, 1]) * R.uniform(0.4, 1.0)
                walk(pts[i + 1][0], pts[i + 1][1], b, length * (1 - f) * R.uniform(0.35, 0.7), w0 * (1 - f) * 0.55, depth + 1, draw)
        ends.append(pts)
        return pts

    # main radial cracks
    radials = []
    k = 10
    for i in range(k):
        global base
        base = 2 * math.pi * i / k + R.uniform(-0.25, 0.25)
        r0 = R.uniform(70, 90) * SS
        L = R.uniform(240, 470) * SS * (0.75 if math.sin(base) > 0.6 else 1)       # shorter downward
        pts = walk(C + r0 * math.cos(base), C + r0 * math.sin(base), base, L, R.uniform(5.5, 8.5) * SS, 0, dc)
        radials.append((base, pts))
    # spider-web arcs between neighbouring radials at a few radii
    radials.sort(key=lambda q: q[0])
    for rr in (175, 235):
        for i in range(len(radials)):
            if R.random() < 0.5:
                continue
            a0, p0 = radials[i]; a1, p1 = radials[(i + 1) % len(radials)]
            def at(pts, r):
                for q in pts:
                    if math.hypot(q[0] - C, q[1] - C) >= r * SS:
                        return q
                return None
            q0, q1 = at(p0, rr * R.uniform(0.9, 1.1)), at(p1, rr * R.uniform(0.9, 1.1))
            if not q0 or not q1 or math.hypot(q0[0] - q1[0], q0[1] - q1[1]) > 260 * SS:
                continue
            m = 6; pts = [q0]
            for j in range(1, m):
                f = j / m
                x = q0[0] + (q1[0] - q0[0]) * f; y = q0[1] + (q1[1] - q0[1]) * f
                d = math.hypot(x - C, y - C); bow = rr * SS * (1 + 0.05 * math.sin(f * math.pi)) / max(d, 1)
                pts.append((C + (x - C) * bow + R.normal(0, 5 * SS), C + (y - C) * bow + R.normal(0, 5 * SS)))
            pts.append(q1)
            dc.line(pts, fill=255, width=max(1, int((3.2 - rr / 160) * SS)))
    # hairlines off the main cracks
    for pts in list(ends):
        for q in pts[2::5]:
            if R.random() < 0.15:
                a = R.uniform(0, 2 * math.pi); x, y = q; hp = [(x, y)]
                for _ in range(R.integers(2, 5)):
                    a += R.normal(0, 0.5); x += 7 * SS * math.cos(a); y += 7 * SS * math.sin(a); hp.append((x, y))
                dh.line(hp, fill=200, width=SS)
    # flakes of paint missing along the cracks near the impact
    for pts in ends:
        for q in pts[:6]:
            if math.hypot(q[0] - C, q[1] - C) < 260 * SS and R.random() < 0.3:
                df.polygon(blob(q[0], q[1], 5 * SS, 16 * SS, 7, int(R.integers(1e6))), fill=255)

    down = lambda im: np.array(im.resize((N, N), Image.LANCZOS), np.float32) / 255
    crack, hair, flakes = down(crack), down(hair), down(flakes)

    # crushed hole and spalled ring
    hole = Image.new("L", (N, N), 0); ImageDraw.Draw(hole).polygon(blob(N / 2, N / 2, 78, 112, 26, 3), fill=255)
    hole = np.array(hole.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    spall = Image.new("L", (N, N), 0); ImageDraw.Draw(spall).polygon(blob(N / 2, N / 2, 115, 200, 40, 4), fill=255)
    spall = np.array(spall.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255
    spall = np.maximum(spall, flakes)

    y, x = np.mgrid[0:N, 0:N].astype(np.float32); r = np.hypot(x - N / 2, y - N / 2) / (N / 2)

    # height: 0 = painted surface; spalled plaster is lower, the hole deep (bowl shaped), cracks are grooves
    rough = noise(3, 21) * 0.6 + noise(9, 22) * 0.4
    H = -0.25 * spall * (0.7 + 0.6 * rough)
    bowl = np.clip(1 - r / 0.2, 0, 1) ** 0.6
    H = H * (1 - hole) + hole * (-0.6 - 0.9 * bowl + 0.25 * (rough - 0.5))
    H -= 0.7 * crack + 0.25 * hair
    H += 0.06 * (noise(2, 23) - 0.5) * spall     # gritty plaster

    # colour
    paint = np.array([234, 220, 186], np.float32)         # matches the wall's cream (CREAM #EADCBA)
    plaster = np.array([214, 206, 192], np.float32)       # exposed gypsum, greyer and rougher
    deep = np.array([92, 82, 70], np.float32)
    col = np.ones((N, N, 3), np.float32) * paint
    pl = plaster * (0.86 + 0.22 * rough[..., None])
    col = col * (1 - spall[..., None]) + pl * spall[..., None]
    dark = np.clip((-H - 0.5) / 1.0, 0, 1)
    hole_col = deep * (0.7 + 0.5 * noise(2, 24)[..., None]) + 60 * (noise(1, 25)[..., None] > 0.8)   # crumbs in the hole
    col = col * (1 - hole[..., None]) + hole_col * hole[..., None] * (1.25 - 0.75 * dark[..., None])
    crack_col = np.array([58, 48, 40], np.float32)
    cm = np.clip(crack * 1.15, 0, 1)[..., None]
    col = col * (1 - cm) + crack_col * cm
    col = col * (1 - 0.35 * hair[..., None]) + crack_col * 0.35 * hair[..., None]
    # paint lifting along the cracks: a thin lighter rim beside each groove
    rim = np.array(Image.fromarray((crack * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255 - crack
    col += 18 * np.clip(rim, 0, 1)[..., None]
    # plaster dust: a pale haze round the impact, heavier below it (it fell)
    dust = np.clip(1 - np.hypot(x - N / 2, (y - N / 2) * np.where(y > N / 2, 0.6, 1.2)) / 330, 0, 1) ** 1.6 * (0.6 + 0.4 * noise(12, 26))
    col = col * (1 - 0.3 * dust[..., None]) + np.array([245, 241, 232], np.float32) * 0.3 * dust[..., None]

    # ambient occlusion from the height (darker in grooves and the bowl)
    Hb = np.array(Image.fromarray(((H - H.min()) / (np.ptp(H) + 1e-6) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255 * np.ptp(H) + H.min()
    ao = np.clip(1 + 0.5 * (H - Hb), 0.6, 1.1)
    col *= ao[..., None]

    alpha = np.clip(np.maximum.reduce([spall, hole, cm[..., 0] * 1.2, hair * 0.8, dust * 0.75, np.clip(rim, 0, 1) * 0.6]), 0, 1)
    alpha *= np.clip((1 - r) * 8, 0, 1)            # nothing reaches the plane's edge
    rgba = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
    os.makedirs(os.path.join(ROOT, "assets/props"), exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(os.path.join(ROOT, "assets/props/wall_crack.png"), optimize=True)

    # normal map from the height field (tangent space, +y up in the image)
    s = 6.0
    gx = np.zeros_like(H); gy = np.zeros_like(H)
    gx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) / 2; gy[1:-1, :] = (H[2:, :] - H[:-2, :]) / 2
    n = np.dstack([-gx * s, gy * s, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8), "RGB").save(os.path.join(ROOT, "assets/props/wall_crack_n.png"), optimize=True)
    print("wrote assets/props/wall_crack.png, wall_crack_n.png")


base = 0.0
if __name__ == "__main__":
    main()
