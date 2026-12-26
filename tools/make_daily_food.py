"""Food and tableware of the daily-life short, sculpted (tools/sculpt.py): .venv/bin/python tools/make_daily_food.py [name ...]
assets/props/daily/: fork, spoon (with a bite: "_clean" without), mug, juice, pancakes, eggs, chicken, rice, soup. Table props stand on y = 0; cutlery runs along +y, origin at the grip."""
import random

from daily_common import flatten, leaves, lifted, run, sv
from sculpt import *
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial.transform import Rotation as R

STEEL = dict(col="#7E848E", metal=.55, gloss=.7, ao=.3)
CHINA = dict(gloss=.55, ao=.35, reach=.12)


def honey_picture(n=512):
    """Amber with depth: darker where it is thick, light swirls and tiny bubbles."""
    g = np.stack(np.meshgrid(np.arange(n) / n, np.arange(n) / n, [0.0]), -1).reshape(-1, 3); a = fbm(g * [5, 5, 1], 3, 4).reshape(n, n); b = np.abs(fbm(g * [7, 3, 1] + a.reshape(-1, 1) * .5, 9, 3)).reshape(n, n)
    w = np.clip(.45 + .5 * a, 0, 1)[..., None]; c = rgb("#8E3A02") * (1 - w) + rgb("#E07F0C") * w; c = c + np.exp(-(b / .045) ** 2)[..., None] * rgb("#FFC04A") * .22
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); q = random.Random(4)
    for _ in range(70):
        x, y, r = q.uniform(0, n), q.uniform(0, n), q.uniform(1.5, 6); d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 226, 150, 150), width=2); d.ellipse([x - r * .5, y - r * .6, x - r * .1, y - r * .2], fill=(255, 246, 214, 200))
    return im


def handle(s=1):
    return cord([[0, -.8, .0], [0, -.55, .015], [0, -.2, .01], [0, .2, -.005], [0, .45, .0]], [.075, .085, .06, .035, .04], .06)


def crumb(P, N):
    """The soft inside of a pancake: pale, with little air holes."""
    n = fbm(P * 26, 5, 2); return blend(blend("#FFE9B8", "#F6D48E", n * .8 + .35), "#E9BC72", smooth(noise(P * 34, 2), .55, .8) * .7)


def fork():
    h = flatten(handle(), .55); neck = cord([[0, .4, 0], [0, .52, .01], [0, .62, .03]], [.04, .055, .07], .05); t = []
    for i in range(4):
        x = -.118 + i * .0787; t.append(cord([[x * .75, .62, .035], [x, .72, .045], [x, .88, .035], [x * .97, 1.04, .0]], [.028, .024, .022, .013], .02))
    f = su(h, flatten(su(neck, cap([-.09, .64, .055], [.09, .64, .055], .05), .06), .62), *[flatten(q, .8) for q in t], k=.05); m = mesh(f, 120, **STEEL); sv("fork_clean", m)
    V = [(-.20, .70), (.0, .67), (.21, .73), (.18, .92), (.03, 1.05), (-.15, .97)]; b = su(*[prism(V, z - .056, z + .056, .056) for z in (-.055, .048, .15)], k=.035)
    sv("fork", m, mesh(bump(b, .012, 14, 3), 46, crumb, ao=.35, reach=.06))


def spoon():
    bowl = lambda k, dz: ell([0, .80, .055 + dz], [.20 * k, .285 * k, .125 * k]); b = both(cut(bowl(1, 0), bowl(.90, .022), k=.01), lambda P: P[:, 2] - .062 + .25 * (P[:, 1] - .80) ** 2, .012)
    f = su(flatten(handle(), .55), flatten(cord([[0, .4, 0], [0, .5, .02], [0, .58, .06]], [.04, .045, .04], .04), .7), b, k=.04); m = mesh(f, 110, **STEEL); sv("spoon_clean", m)
    q = random.Random(2); sv("spoon", m, grains(q, 46, lambda r, a: ([r * .15 * math.sin(a), .80 + r * .21 * math.cos(a), .06 + (1 - r * r) * .10], .026), 58))


GR = lambda P, N: blend("#FFFFFA", "#EFE8D4", fbm(P * 9, 4, 2) * .5 + .4 - N[:, 1] * .3)


def grains(q, n, at, res=0):
    L = []
    for _ in range(n):
        c, s = at(math.sqrt(q.random()), q.uniform(0, TAU)); L.append((c, [s * .82, s * .82, s * 2.0], R.from_euler("yxz", [q.uniform(0, TAU), q.gauss(0, .45), 0]), rgb("#FFFFF8") * q.uniform(.90, 1.0)))
    return many(L, 7, 5, gloss=.15)


def plate(r=1.0, col="#F7F7F4", rim=None):
    f = lathe([(0, .0), (.52 * r, .0), (.58 * r, .035), (.80 * r, .085), (.985 * r, .15), (.965 * r, .172), (.78 * r, .118), (.56 * r, .066), (0, .062)], r=.012)
    c = lambda P, N: blend(blend(col, "#E3E5E8", 0 * P[:, 0]), rim or col, smooth(np.hypot(P[:, 0], P[:, 2]), .87 * r, .875 * r) * (1 - smooth(np.hypot(P[:, 0], P[:, 2]), .94 * r, .945 * r)) * (N[:, 1] > 0)); return mesh(f, 110, c, **CHINA)


def pancakes():
    q = random.Random(8); parts = [plate(1.0, rim="#6C93C7")]; L = []; notch = lambda P: np.maximum(np.maximum(.10 - P[:, 2], np.abs(P[:, 0] + .02) - (P[:, 2] - .10) * .62), -9)   # a wedge already eaten, on his side... of the camera
    for k in range(5):
        y = .125 + .118 * k; r = .66 - .012 * k + q.uniform(-.015, .015); c = A([q.uniform(-.035, .035), y, q.uniform(-.03, .03)]); w = [q.uniform(0, TAU) for _ in range(3)]
        def disc(P, c=c, r=r, w=w):
            d = P - c; a = np.arctan2(d[:, 2], d[:, 0]); R_ = r * (1 + .018 * np.sin(2 * a + w[0]) + .012 * np.sin(3 * a + w[1]) + .008 * np.sin(5 * a + w[2])); x = np.hypot(d[:, 0], d[:, 2]) - R_ + .058; y_ = np.abs(d[:, 1] + .012 * (d[:, 0] ** 2 + d[:, 2] ** 2)) - .002
            z = np.stack([x, y_], 1); return np.linalg.norm(np.maximum(z, 0), axis=1) + np.minimum(z.max(1), 0) - .058
        L.append((disc, c, r))
    def paint(P, N):
        rr = np.hypot(P[:, 0], P[:, 2]); n = fbm(P * 5, 7, 4); fine = fbm(P * 22, 8, 2); top = blend(blend("#B96A26", "#DB9243", n * 1.2 + .5), "#8E4A17", smooth(-n, .15, .6) * .7); top = blend(top, "#EDBE72", smooth(rr, .53, .635)); side = blend("#F6D798", "#E8B768", n + .45 + .3 * fine)
        c = blend(side, top, smooth(np.abs(N[:, 1]), .35, .8)); inside = notch(P) < .02; return np.where(inside[:, None], crumb(P, N), c)
    cakes = cut(su(*[a for a, _, _ in L], k=.01), notch, k=.012); parts.append(mesh(cakes, 118, paint, ao=.55, reach=.10, b=(A([-.75, .04, -.75]), A([.75, .75, .75]))))
    # honey: a puddle on top, spilling over the edge in drips; a wall thickness above the cakes themselves
    top = .125 + .118 * 4 + .055; drips = []; th = [(.55, .30), (1.25, .50), (2.1, .22), (2.75, .44), (3.6, .34), (4.25, .52), (5.0, .27), (5.75, .47)]
    for a, dep in th:
        s, c_ = math.sin(a), math.cos(a); g = lambda r, y: [r * s, y, r * c_]; drips.append(cord([g(.36, top + .0), g(.55, top - .005), g(.655, top - .05), g(.69, top - .10 - dep * .5), g(.70, top - .10 - dep)], [.10, .085, .06, .05, .066], .05))
    puddle = lambda P: np.maximum(np.hypot(P[:, 0], P[:, 2]) - .47 - .05 * np.sin(5 * np.arctan2(P[:, 2], P[:, 0]) + 1), np.abs(P[:, 1] - top) - .034) * .8
    honey = cut(su(puddle, *drips, k=.10), notch, k=.03); uv = lambda P, N: np.stack([np.arctan2(P[:, 0], P[:, 2]) / TAU * 2 + P[:, 0] * .3, np.hypot(P[:, 0], P[:, 2]) * .7 - P[:, 1] * .9], 1)
    parts.append(mesh(honey, 120, "#FFFFFF", ao=.15, img=lifted(honey_picture(), 1.45), uv=lambda P, N: np.stack([P[:, 0] * .8 + .5, P[:, 2] * .8 - P[:, 1] * .8 + .5], 1), gloss=1.0))
    parts.append(mesh(su(box([-.03, top + .075, -.10], [.15, .075, .14], .045), ell([-.03, top + .02, -.10], [.22, .035, .21]), k=.05), 40, lambda P, N: blend("#FFE98F", "#FFF6C8", N[:, 1] * .6), gloss=.5))
    berry = []
    for x, z, s in ((.27, -.02, .085), (.20, -.20, .078), (-.27, .02, .08)):
        berry.append(cut(ell([x, top + .09, z], [s, s * .92, s]), cyl([x, top + .09 + s, z], .035, .035), k=.02))
    parts.append(mesh(su(*berry, k=0), 60, lambda P, N: blend("#31407E", "#6B7FC0", fbm(P * 8, 3, 2) * .8 + .35), gloss=.25)); sv("pancakes", *parts)


def eggs():
    parts = [plate(1.0, rim="#6C93C7")]; W, Y = [], []
    for x, z, s in ((-.34, .22, 1), (.26, .34, 5)):
        def white(P, x=x, z=z, s=s):
            d = P - A([x, .10, z]); a = np.arctan2(d[:, 2], d[:, 0]); r = .34 + .045 * np.sin(3 * a + s) + .03 * np.sin(5 * a + 2 * s) + .015 * np.sin(9 * a); return np.maximum(np.hypot(d[:, 0], d[:, 2]) - r, np.abs(d[:, 1]) - .028 - .012 * np.cos(np.hypot(d[:, 0], d[:, 2]) * 9)) * .75
        W.append(white); Y.append(ell([x + .02, .125, z], [.145, .095, .145]))
    parts.append(mesh(su(*W, k=.05), 80, lambda P, N: blend("#FFFFFF", "#E9A85A", smooth(-N[:, 1] + .55 * (1 - N[:, 1]), .55, 1.2) * .7), ao=.3, gloss=.5)); parts.append(mesh(su(*Y, k=0), 60, lambda P, N: blend("#FFA412", "#FFC93C", N[:, 1]), gloss=1.0, ao=.2))
    def strip(k):
        c = -.42 + k * .19
        return lambda u, v: np.stack([(u - .5) * 1.12 + .02 * np.sin(9 * v), .10 + .035 * k * .5 + .045 * np.sin(u * 17 + k * 2) + .012 * np.sin(v * 5), c - (v - .5) * .20 + .02 * np.sin(u * 8 + k)], 1)
    for k in range(3):
        g = strip(k); col = lambda P, N, k=k, g=g: blend(blend("#A8321F", "#C9523A", fbm(P * [3, 1, 18], 4 + k, 3) + .5), "#F6CDB0", smooth(np.sin((P[:, 2] + .02 * np.sin(P[:, 0] * 7)) * 62 + k), .15, .55)); parts.append(sheet(g, 70, 12, col, gloss=.45))
    sv("eggs", *parts)


def mug():
    body = lathe([(0, 0), (.25, 0), (.29, .04), (.31, .3), (.315, .62), (.275, .62), (.27, .3), (.245, .07), (0, .06)], r=.014); a = np.linspace(-1.5, 1.5, 14); h = cord([[.285 + .2 * math.cos(q), .33 + .18 * math.sin(q), 0] for q in a], .042, .02)
    def paint(P, N):
        an = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); out = (r > .285) & (r < .345); c = blend("#F4F0E6", "#D9503C", (np.abs(P[:, 1] - .13) < .035) * out); x, y = (np.abs(an) - PI / 2) * .30, P[:, 1] - .36; heart = (np.abs(x) / .11) ** 2 + ((y - .055 * np.sqrt(np.abs(x) / .11 + 1e-9)) / .10) ** 2 < 1
        return blend(c, "#D9503C", heart * out)
    sv("mug", mesh(su(body, h, k=.035), 88, paint, **CHINA), mesh(cyl([0, .50, 0], .272, .02, .01), 40, lambda P, N: blend("#3A1E10", "#7A4A2A", smooth(np.hypot(P[:, 0], P[:, 2]), .2, .27)), gloss=.8, ao=0))


def juice():
    glass = lathe([(0, 0), (.215, 0), (.228, .06), (.262, .82), (.243, .82), (.212, .08), (0, .07)], r=.006); j = lathe([(0, .085), (.205, .085), (.236, .62), (0, .62)], r=.004)
    sl = lambda P: cyl([0, 0, 0], .19, .022, .012, axis=2)(R.from_euler("y", .5).inv().apply(P - [.20, .84, .02])); st = cap([-.07, .12, .03], [-.16, 1.2, -.09], .022)
    def orange(P, N):
        d = R.from_euler("y", .5).inv().apply(P - [.20, .84, .02]); r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0]); seg_ = np.abs((a / TAU * 8) % 1 - .5) * r; c = blend("#FFA62B", "#FFF0C9", ((r > .145) & (r < .168)) | ((seg_ > .5 * r - .012) & (r < .15))); return blend(c, "#FF8A12", r > .172)
    sv("juice", mesh(j, 60, lambda P, N: blend("#FF8E12", "#FFBE3A", P[:, 1] / .62), gloss=.4, ao=0), mesh(sl, 70, orange, gloss=.3), mesh(st, 70, lambda P, N: blend("#FFFFFF", "#E5484D", np.sin(P[:, 1] * 42) > 0), ao=.1), mesh(glass, 76, "#DDF1F8", ao=0, alpha=.30))


def chicken():
    q = random.Random(3); parts = []
    oval = lambda k: (lambda f: (lambda P: f(P / [1.42 * k, 1, 1.08 * k]) * 1.0))
    parts.append(mesh(oval(1)(lathe([(0, 0), (.6, 0), (.7, .04), (.98, .14), (1.0, .175), (.965, .19), (.70, .095), (0, .075)], r=.012)), 120, lambda P, N: blend("#FAF6EC", "#C9973F", (np.hypot(P[:, 0] / 1.42, P[:, 2] / 1.08) > .955) * 1.0), **CHINA))
    body = su(ell([0, .60, 0], [.84, .50, .60]), ell([-.42, .66, 0], [.46, .44, .50]), ell([.30, .72, -.20], [.42, .34, .27]), ell([.30, .72, .20], [.42, .34, .27]), k=.16); L = [body]
    for s in (-1, 1):
        L += [ell([.40, .50, s * .60], [.44, .29, .24]), cord([[.62, .56, s * .60], [.88, .74, s * .47], [1.08, .88, s * .36]], [.20, .115, .075], .08), cord([[-.42, .66, s * .50], [-.15, .52, s * .70], [-.50, .46, s * .72]], [.13, .11, .07], .06)]
    sk = bump(su(*L, k=.09), .012, 9, 2)
    def skin(P, N):
        n = fbm(P * 2.6, 6, 4); f = fbm(P * 18, 3, 2); c = blend("#D98A32", "#A9551B", n * 1.1 + .45); c = blend(c, "#7A3410", smooth(N[:, 1] * .4 + n, .45, .95) * .65); c = blend(c, "#EDB560", smooth(-N[:, 1], .0, .8) * .6); return np.clip(c * (1 + .10 * f)[:, None], 0, 1)
    parts.append(mesh(sk, 118, skin, gloss=.7, ao=.5)); parts.append(mesh(su(*[su(cap([1.05, .87, s * .37], [1.22, 1.0, s * .30], .05), ell([1.25, 1.06, s * .31], .066), ell([1.29, .98, s * .27], .062), k=.03) for s in (-1, 1)], k=0), 70, "#FFF3DA"))
    pot, car, lem = [], [], []
    for k in range(15):
        a = TAU * k / 15 + .1; c = A([1.13 * math.cos(a), .19, .84 * math.sin(a)]); t = R.from_euler("xyz", [q.uniform(-1, 1), q.uniform(0, 6), q.uniform(-.6, .6)])
        if k % 3 == 0:
            pot.append(move(ell([0, 0, 0], [.17, .125, .13]), c, t))
        elif k % 3 == 1:
            car.append(move(cap([-.13, 0, 0], [.13, 0, 0], .085, .05), c, t))
        else:
            lem.append(move(both(ell([0, 0, 0], .155), lambda P: np.abs(P[:, 1]) - .035, .02), c + [0, .04, 0], R.from_euler("xyz", [.5 * q.uniform(-1, 1), 0, .5 * q.uniform(-1, 1)])))
    parts += [mesh(su(*pot, k=.02), 100, lambda P, N: blend("#E9B65A", "#B8772B", fbm(P * 7, 2, 3) + .4), gloss=.35), mesh(su(*car, k=.02), 100, lambda P, N: blend("#F07C22", "#D9591A", fbm(P * 9, 5, 2) + .3), gloss=.35), mesh(su(*lem, k=0), 100, lambda P, N: blend("#F9D94A", "#FFF6C4", smooth(N[:, 1], .5, .9) * .6), gloss=.3)]
    parts.append(leaves(q, 90, lambda: (lambda a, r: [1.13 * r * math.cos(a), .14 + q.uniform(0, .10), .85 * r * math.sin(a)])(q.uniform(0, TAU), q.uniform(.92, 1.08)), .085, ("#3F7F35", "#5FA046", "#2E6530"))); sv("chicken", *parts)


def bowl(c0, c1, r=.5, h=.42):
    f = lathe([(0, 0), (.44 * r, 0), (.48 * r, .06), (.80 * r, .20 * h / .42), (1.0 * r, h), (.94 * r, h), (.72 * r, .21 * h / .42), (.42 * r, .10), (0, .09)], r=.01)
    def paint(P, N):
        a = np.arctan2(P[:, 0], P[:, 2]); y = P[:, 1] / h; out = (N[:, 0] * P[:, 0] + N[:, 2] * P[:, 2]) > 0; w = ((np.abs(y - .82 - .05 * np.sin(a * 14)) < .035) | (np.abs(y - .62) < .02)) & out; return blend(blend(c0, "#F7F3EA", ~out * 1.0), c1, w)
    return mesh(f, 96, paint, **CHINA)


def rice():
    q = random.Random(5); hill = mesh(ell([0, .36, 0], [.455, .235, .455]), 34, "#F1EBDB", ao=.3)
    sv("rice", bowl("#2F5D94", "#F4F0E4"), hill, grains(q, 420, lambda r, a: ([.455 * r * math.sin(a), .37 + .235 * math.sqrt(max(0, 1 - r * r)), .455 * r * math.cos(a)], .024), 118), leaves(q, 14, lambda: [q.uniform(-.1, .1), .605, q.uniform(-.1, .1)], .07, ("#4E9440", "#6DB552")))


def soup():
    q = random.Random(6); parts = [bowl("#A93F2A", "#F2D9A8", .74, .5)]
    parts.append(mesh(cyl([0, .40, 0], .675, .03, .01), 70, lambda P, N: blend(blend("#E4892B", "#F3B04A", fbm(P * 4, 3, 4) + .5), "#FFE3A4", smooth(fbm(P * 11, 8, 2), .28, .45) * .7), gloss=.95, ao=0)); V = {"car": [], "pea": [], "pot": []}
    for k in range(21):
        a, r = q.uniform(0, TAU), .55 * math.sqrt(q.random()); c = A([r * math.sin(a), .44, r * math.cos(a)]); t = R.from_euler("xyz", [q.uniform(-.4, .4), q.uniform(0, 6), q.uniform(-.4, .4)]); n = ("car", "pea", "pot")[k % 3]
        V[n].append(move({"car": cyl([0, 0, 0], .095, .03, .02), "pea": ell([0, .01, 0], .055), "pot": box([0, 0, 0], [.08, .055, .07], .03)}[n], c, t))
    parts += [mesh(su(*V["car"], k=0), 90, lambda P, N: blend("#F07A20", "#FFB04D", N[:, 1] * .5), gloss=.6), mesh(su(*V["pea"], k=0), 90, "#6FB544", gloss=.6), mesh(su(*V["pot"], k=0), 90, "#F6DE9C", gloss=.5)]
    b = move(cut(ell([0, 0, 0], [.20, .15, .15]), lambda P: -P[:, 1] + .02, k=.01), [.22, .43, -.18]); parts += [mesh(ell([.24, .44, .22], [.20, .10, .15]), 40, "#FFFDF6", gloss=.6), mesh(ell([.24, .505, .22], [.095, .055, .095]), 30, "#F7A21B", gloss=.8), leaves(q, 34, lambda: [q.uniform(-.42, .42), .455, q.uniform(-.42, .42)], .075, ("#3F8038", "#69AE4C"))]; sv("soup", *parts)


if __name__ == "__main__":
    run(fork, spoon, pancakes, eggs, mug, juice, chicken, rice, soup)
