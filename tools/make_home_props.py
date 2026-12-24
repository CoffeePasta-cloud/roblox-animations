"""Home props: a Christmas tree and granny's knitting: python3 tools/make_home_props.py
assets/props/        xmas_tree.glb    fir tree (9.6 tall, 5.6 wide), trunk and pot, tinsel wound round it; origin on the floor
                     xmas_balls.glb   its baubles (give it "specular": 0.6), xmas_lights.glb  its fairy lights and star ("glow": true); same origin
                     gift_bow.glb     a cream satin bow for the top of a present, 1 stud wide
                     yarn_ball.glb    a ball of red wool, 1 stud across
assets/accessories/  knit_needle_l.glb / knit_needle_r.glb   a needle, its knob at the origin, along +y (1.7 long)
                     knit_scarf.glb   the scarf being knitted, for a sitting character ("root" joint, "at": [0, -3, 0]): from the needles over the knees,
                                      and the wool from her left hand to a ball beside her"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_memory_props import ACC, PROPS, face4, finish, flat, grad, grid, png  # noqa: E402
from make_slipper import Part  # noqa: E402

PI, TAU = math.pi, 2 * math.pi


def ball(p, c, r, nu=14, nv=9, sy=1.0):
    grid(p, lambda u, v: (c[0] + r * math.cos(PI * (v - 0.5)) * math.sin(TAU * u), c[1] + sy * r * math.sin(PI * (v - 0.5)), c[2] + r * math.cos(PI * (v - 0.5)) * math.cos(TAU * u)), nu, nv, both=False)


def tube(p, path, r, nu=8, vs=1.0):
    """A round cord along a list of points."""
    P = np.array(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0]); rows = []
    for i, (c, t) in enumerate(zip(P, T)):
        a = np.cross(t, up); a /= np.linalg.norm(a); b = np.cross(a, t); up = b; rr = r[i] if hasattr(r, "__len__") else r
        rows.append([p.add(list(c + rr * (math.cos(TAU * k / nu) * a + math.sin(TAU * k / nu) * b)), (k / nu, vs * i / (len(P) - 1))) for k in range(nu + 1)])
    for q, s in zip(rows, rows[1:]):
        for k in range(nu):
            p.quad(q[k], s[k], s[k + 1], q[k + 1])


# ------------------------------------------------------------------ Christmas tree
TIERS = [(1.55 + 1.02 * i, 2.80 * (1 - i / 8.0) ** 0.86 + 0.10) for i in range(8)]       # (rim height, rim radius) from the bottom
TOP = 9.35


def tree():
    rng = np.random.default_rng(5); K = 16
    pal = ["#2C6E3A", "#317A41", "#27643A", "#388548", "#2F7440", "#2A6B3B", "#3B8A4A", "#2D7040"]
    im = Image.new("RGB", (K * 8, 64))                                                      # one column per branch: dark by the trunk, light at the tip
    for k in range(K):
        c = np.array([int(pal[k % 8][i:i + 2], 16) for i in (1, 3, 5)], float) * (0.94 + 0.12 * (k // 8))
        for y in range(64):
            v = y / 63; q = c * (0.55 + 0.62 * v ** 1.3) + np.array([40, 52, 20]) * max(0, v - 0.80) / 0.20
            ImageDraw.Draw(im).rectangle([k * 8, y, k * 8 + 7, y], fill=tuple(int(min(255, x)) for x in q))
    needles, trunk, pot, soil, rim, tinsel = (Part() for _ in range(6)); balls = {c: Part() for c in ("#D92B3A", "#E9B23A", "#3F7FD0", "#F3EFE6")}; caps = Part()
    lights = {c: Part() for c in ("#FFE09A", "#FF6A5A", "#7FD0FF", "#FFB0E0")}; star = Part(); nb = 0
    for i, (yr, R) in enumerate(TIERS):
        n = max(7, round(15 - i * 1.05)); yt = min(TOP, yr + 1.95 - 0.06 * i); rot = 0.37 * i; rin = 0.10
        rad = [R * rng.uniform(0.93, 1.06) for _ in range(n)]; dy = [rng.uniform(-0.09, 0.09) for _ in range(n)]
        V = [0.0, 0.3, 0.62, 0.86, 1.0]

        def pt(a, v, tip, k):                                                                # tip: 1 on a branch's ridge, 0 in the valley between two
            r = rin + ((rad[k] if tip else R * 0.74) - rin) * v ** 0.92
            y = yt - (yt - yr) * (v ** 1.12) + (dy[k] if tip else 0.0) * v + (0.0 if tip else -0.05 * math.sin(PI * v) + 0.20 * v * v) - (0.10 * max(0, v - 0.8) / 0.2 if tip else 0)
            return (r * math.sin(a), y, r * math.cos(a))
        for k in range(n):
            a = TAU * k / n + rot; h = PI / n; col = int(rng.integers(K)); u = lambda d: ((col + 0.5 + d) / K)
            for v0, v1 in zip(V, V[1:]):
                for s in (-1, 1):                                                            # the two faces of a branch, folded along its ridge
                    A, B_, C, D = pt(a, v0, 1, k), pt(a, v1, 1, k), pt(a + s * h, v1, 0, k), pt(a + s * h, v0, 0, k)
                    q = (B_, C, D, A) if s > 0 else (C, B_, A, D); w = ((u(0), v1), (u(.2 * s), v1), (u(.2 * s), v0), (u(0), v0)); w = w if s > 0 else (w[1], w[0], w[3], w[2])
                    face4(needles, q, w)
            T, L, M = pt(a, 1, 1, k), pt(a - h, 1, 0, k), pt(a + h, 1, 0, k); c = (0.05 * math.sin(a), yr + 0.42, 0.05 * math.cos(a))   # underside
            face4(needles, (c, M, T, L), ((u(0), 0.05), (u(0), 0.25), (u(0), 0.35), (u(0), 0.25)))
            if i < 7 and (k + i) % 2 == 0:                                                   # a bauble hangs from every other branch
                rb = 0.215 - 0.010 * i; c = (T[0] * 0.97, T[1] - rb - 0.05, T[2] * 0.97); ball(balls[list(balls)[nb % 4]], c, rb); nb += 1
                grid(caps, lambda uu, v, c=c, rb=rb: (c[0] + 0.055 * math.sin(TAU * uu), c[1] + rb - 0.02 + 0.085 * v, c[2] + 0.055 * math.cos(TAU * uu)), 8, 1)
    def surf(y):                                                                             # rough outer radius at a height, for what is wound round the tree
        for (y0, R0), (y1, R1) in zip(TIERS, TIERS[1:]):
            if y0 <= y <= y1:
                f = (y - y0) / (y1 - y0); return (R0 * 0.80) * (1 - f) + (R1 * 0.80 + 0.12) * f
        return TIERS[-1][1] * 0.8 * max(0.1, (TOP - y) / (TOP - TIERS[-1][0]))
    nt = 420; path = []
    for j in range(nt):
        f = j / (nt - 1); y = 1.95 + 6.7 * f; a = TAU * 5.2 * f; r = surf(y) + 0.10 + 0.05 * math.sin(a * 5); path.append((r * math.sin(a), y + 0.10 * math.sin(a * 5), r * math.cos(a)))
    tube(tinsel, path, 0.058, 7)
    nl = 74
    for j in range(nl):
        f = (j + 0.5) / nl; y = 1.75 + 7.0 * f; a = TAU * (6.4 * f + 0.33); r = surf(y) + 0.20; ball(lights[list(lights)[j % 4]], (r * math.sin(a), y, r * math.cos(a)), 0.085, 8, 6)
    R1, R2, D, cy = 0.62, 0.27, 0.17, TOP + 0.42                                              # a faceted five-pointed star
    rim_ = [((R1 if k % 2 == 0 else R2) * math.sin(PI * k / 5), cy + (R1 if k % 2 == 0 else R2) * math.cos(PI * k / 5), 0.0) for k in range(10)]
    for sgn in (1, -1):
        for k in range(10):
            a, b = rim_[k], rim_[(k + 1) % 10]; c = (0, cy, sgn * D); tri = (c, b, a, a) if sgn > 0 else (c, a, b, b)
            face4(star, tri, ((0.5, 0.1 + 0.8 * (k % 2)),) * 4)
    cyl = lambda p, r0, r1, y0, y1, n=20: grid(p, lambda u, v: ((r0 + (r1 - r0) * v) * math.sin(TAU * u), y0 + (y1 - y0) * v, (r0 + (r1 - r0) * v) * math.cos(TAU * u)), n, 1)
    cyl(trunk, 0.34, 0.26, 0.9, 3.2, 10); cyl(pot, 0.72, 0.98, 0.0, 1.05); cyl(rim, 1.06, 1.06, 0.98, 1.20); grid(rim, lambda u, v: ((0.86 + 0.20 * v) * math.sin(TAU * u), 1.20, (0.86 + 0.20 * v) * math.cos(TAU * u)), 20, 1)
    grid(soil, lambda u, v: (0.95 * v * math.sin(TAU * u), 1.12, 0.95 * v * math.cos(TAU * u)), 16, 1)
    finish(os.path.join(PROPS, "xmas_tree.glb"), [(needles, png(im)), (trunk, flat("#6B4A33")), (pot, grad("#B5323C", "#8E222C")), (rim, flat("#C9404A")), (soil, flat("#4A3424")), (tinsel, flat("#F6D77C"))])
    finish(os.path.join(PROPS, "xmas_balls.glb"), [(p, flat(c)) for c, p in balls.items()] + [(caps, flat("#D9B45A"))])
    finish(os.path.join(PROPS, "xmas_lights.glb"), [(p, flat(c)) for c, p in lights.items()] + [(star, grad("#FFF3B8", "#FFC94A"))])


def gift_bow():
    p = Part()
    for lay, (n, R, Hh, ph) in enumerate(((6, 0.50, 0.15, 0.0), (5, 0.34, 0.20, 0.4))):
        for k in range(n):
            a = TAU * k / n + ph
            def loop(u, v, a=a, R=R, Hh=Hh, lay=lay):               # a ribbon loop: out along the top, round its end, back underneath
                w = math.sin(PI * v); t = R * w; y = 0.03 + 0.05 * lay + Hh * math.sin(PI * min(1, v * 1.25)) * (1 if v < 0.8 else 0) ; x = (2 * u - 1) * (0.035 + 0.085 * w)
                return (t * math.sin(a) + x * math.cos(a), y, t * math.cos(a) - x * math.sin(a))
            grid(p, loop, 3, 14)
    ball(p, (0, 0.20, 0), 0.075, 10, 6)
    finish(os.path.join(PROPS, "gift_bow.glb"), [(p, grad("#FFF4D6", "#E2C27C"))])


# ------------------------------------------------------------------ knitting
RED, RED2, CREAM = "#C92A36", "#A81F2B", "#F3E6CE"


def stitches(cols, rows, stripe):
    """Stocking stitch: columns of little Vs, coloured by row."""
    c = 22; im = Image.new("RGB", (cols * c, rows * c)); d = ImageDraw.Draw(im)
    for r in range(-1, rows + 1):
        col, sh = (CREAM, "#D8C6A6") if stripe(r) else (RED, "#8F1722")
        for k in range(cols):
            x, y = k * c, r * c; d.rectangle([x, y, x + c, y + c], fill=sh)
    for r in range(-1, rows + 1):
        col = CREAM if stripe(r) else RED
        for k in range(cols):
            x, y = k * c, r * c
            for s in (-1, 1):
                m = x + c / 2; d.line([(m + s * c * 0.40, y + c * 0.05), (m + s * c * 0.13, y + c * 0.98)], fill=col, width=int(c * 0.36))
                d.ellipse([m + s * c * 0.40 - 4, y - 2, m + s * c * 0.40 + 4, y + 6], fill=col)
    return im


def knitting():
    for side, tip in (("l", 1), ("r", -1)):
        rod, knob = Part(), Part(); L = 1.7; path = [(0, L * v, 0) for v in np.linspace(0, 1, 9)]; tube(rod, path, [0.045] * 7 + [0.030, 0.006], 10); ball(knob, (0, -0.03, 0), 0.10)
        finish(os.path.join(ACC, f"knit_needle_{side}.glb"), [(rod, flat("#E2B878")), (knob, flat("#3F8FA8"))])
    # the scarf, a sheet along a curve in y-z (character studs, seated: thighs at y 1.5..2.5, z 0..2), a rolled edge on both sides
    ctrl = np.array([(3.42, 1.80), (3.18, 1.86), (2.88, 1.84), (2.66, 1.86), (2.585, 1.98), (2.50, 2.10), (2.25, 2.16), (1.85, 2.15), (1.45, 2.17), (1.05, 2.15), (0.75, 2.16)])
    t = np.linspace(0, len(ctrl) - 1, 60); from scipy.interpolate import CubicSpline
    cur = CubicSpline(range(len(ctrl)), ctrl)(t); cur = CubicSpline(np.arange(60), cur)
    cloth, back, wool, W = Part(), Part(), Part(), 0.60
    def f(u, v, off=0.0):
        s = 1 - 2 * u if off else 2 * u - 1; y, z = cur((1 - v) * 59); dy, dz = cur((1 - v) * 59, 1); n = math.hypot(dy, dz); ny, nz = (-dz / n, dy / n) if dy < 0 else (-dz / n, dy / n)
        ny, nz = (ny, nz) if nz > 0 or (abs(nz) < 0.5 and ny > 0) else (-ny, -nz)
        w = W * (0.97 + 0.03 * math.sin(v * 17)); rip = 0.018 * math.sin(s * 5 + v * 9) + 0.06 * abs(s) ** 6
        return (s * w, y + ny * (rip - off), z + nz * (rip - off))
    grid(cloth, lambda u, v: f(u, v), 14, 59, both=False); grid(back, lambda u, v: f(u, v, 0.055), 14, 59, both=False)
    for s in (-1, 1):                                                                       # its two edges
        tube(cloth, [f((1 + s) / 2, v) for v in np.linspace(0, 1, 60)], 0.045, 6)
    tube(cloth, [f(u, 0.0) for u in np.linspace(0, 1, 15)], 0.045, 6)
    for k in range(11):                                                                     # stitches still on the needle
        x = -0.42 + 0.084 * k; tube(wool, [(x + 0.03 * math.cos(q), 3.44 + 0.075 * math.sin(q), 1.80 + 0.07 * math.cos(q)) for q in np.linspace(0, TAU, 10)], 0.026, 6)
    a, b = np.array([0.62, 3.30, 1.62]), np.array([1.86, 2.86, 0.80])                        # the wool: from her left hand to the ball on the armrest
    tube(wool, [tuple(a + (b - a) * q + np.array([0.05 * math.sin(q * 6), -0.32 * math.sin(PI * q) ** 1.2 * 0.6, 0.18 * math.sin(PI * q)])) for q in np.linspace(0, 1, 24)], 0.030, 6)
    img = stitches(14, 44, lambda r: (r // 4) % 3 == 1)
    finish(os.path.join(ACC, "knit_scarf.glb"), [(cloth, png(img)), (back, flat(RED2)), (wool, flat(RED))])
    core, wrap = Part(), Part(); rng = np.random.default_rng(2); ball(core, (0, 0, 0), 0.462, 20, 12)
    for j in range(26):                                                                     # the wool wound round it
        n = rng.normal(0, 1, 3); n /= np.linalg.norm(n); e1 = np.cross(n, [0.3, 1, 0.2]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); o = rng.uniform(-0.24, 0.24); r = math.sqrt(0.472 ** 2 - o * o)
        tube(wrap, [tuple(o * n + r * (math.cos(q) * e1 + math.sin(q) * e2)) for q in np.linspace(0, TAU, 30)], 0.026, 5)
    finish(os.path.join(PROPS, "yarn_ball.glb"), [(core, flat(RED2)), (wrap, grad(RED, "#D9404B"))])


if __name__ == "__main__":
    tree(); gift_bow(); knitting()
