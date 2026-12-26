"""The autumn street of the daily-life short, sculpted (tools/sculpt.py): .venv/bin/python tools/make_daily_street.py [name ...] -> assets/props/daily/
tree_a, tree_b (12 high, orange and red-gold, leaves as cards), bush, leaf_a..d (fallen leaves, 1 across, lying in the x-y plane), leaf_pile, lamp + lamp_glow (9 high, a lantern on a post, nothing sticks out),
bus (front +z, origin 5 above its wheels' ground - see sets/daily.py), car_teal / car_cream (front +z, y 0 = ground), mailbox, hydrant, bench, fence (6 long, along z), bin"""
import random

from daily_common import foliage, lifted, run, scatter, slab, sv
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as R
from sculpt import *

CHROME = dict(col="#6E747E", metal=.75, gloss=.8, ao=.25); FONT = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)


# ------------------------------------------------------------------ trees and leaves
def tree(name, seed, blobs, cols, base, n=2700):
    q = random.Random(seed); tr = [cord([[0, -.3, 0], [.05, 1.6, .03], [-.08, 3.4, -.05], [.04, 5.6, 0]], [.62, .42, .34, .2], .05)]
    for k in range(5):
        a = k * 2.4 + seed; r = q.uniform(1.4, 2.1); tr.append(cord([[0, 3.1 + .35 * k, 0], [r * .5 * math.cos(a), 4.3 + .4 * k, r * .5 * math.sin(a)], [r * math.cos(a), 5.4 + .4 * k, r * math.sin(a)]], [.24, .16, .08], .04))
    for k in range(5):
        a = k * TAU / 5 + .4; tr.append(cap([.15 * math.cos(a), .5, .15 * math.sin(a)], [.95 * math.cos(a), -.18, .95 * math.sin(a)], .24, .10))
    t = su(*tr, k=.28); bark = lambda P: t(P) - .055 * np.abs(fbm(P * [5, .9, 5], 3, 2)); crown = su(*[ell(c, r) for c, r in blobs], k=.7); B = A([c for c, _ in blobs]); lo, hi = B.min(0) - 3.4, B.max(0) + 3.4
    P = np.concatenate([scatter(q, crown, int(n * .72), lo, hi, .20), scatter(q, lambda P: crown(P) + .42, int(n * .28), lo, hi, .25)]); inner = lambda P: crown(P) + .55
    sv(name, mesh(bark, 74, lambda P, N: np.clip(blend("#6A4830", "#8E6646", fbm(P * [6, 1.2, 6], 4, 3) + .45), 0, 1), ao=.4, reach=.4), mesh(lambda P: inner(P) - .25 * fbm(P * 1.6, 2, 3), 34, lambda P, N: blend(base, cols[0], smooth(N[:, 1] + fbm(P * 1.5, 3, 2), -.4, 1.3)), ao=.3, reach=.8), foliage(q, crown, P, .50, cols))


def trees():
    tree("tree_a", 3, [((0, 8.4, 0), (2.7, 2.3, 2.6)), ((1.9, 7.2, .7), (1.8, 1.5, 1.7)), ((-1.9, 7.4, -.6), (1.9, 1.6, 1.8)), ((.3, 7.0, -1.8), (1.7, 1.4, 1.6)), ((-.4, 6.9, 1.9), (1.7, 1.4, 1.6)), ((.4, 10.3, .2), (1.7, 1.5, 1.6))], ("#C9621C", "#E5852A", "#F2A23A", "#D9701F", "#B94F1A"), "#7E3A12")
    tree("tree_b", 8, [((0, 8.0, 0), (2.4, 2.7, 2.4)), ((1.6, 6.9, -.8), (1.6, 1.4, 1.6)), ((-1.5, 6.8, .8), (1.7, 1.4, 1.6)), ((.2, 10.2, 0), (1.5, 1.7, 1.5)), ((-.3, 6.6, -1.6), (1.5, 1.2, 1.4))], ("#D9A21F", "#F0C03A", "#E8AC2A", "#C98A1C", "#D9771F"), "#8A5A12")


def bush():
    q = random.Random(5); f = su(ell([0, .85, 0], [1.3, .95, 1.1]), ell([1.0, .65, .2], [.9, .75, .85]), ell([-1.0, .7, -.1], [.95, .8, .9]), k=.4); P = scatter(q, f, 1100, [-2.4, 0, -1.6], [2.4, 2.2, 1.6], .10); P = P[P[:, 1] > .02]
    sv("bush", mesh(both(lambda P: f(P) + .14, lambda P: -P[:, 1], .02), 30, "#4F6B2A", ao=.3, reach=.4), foliage(q, f, P, .30, ("#6E8A34", "#89A23F", "#A8A23C", "#C0913A", "#5B7A2E")))


def leaf(name, prof, cols, seed, curl):
    """prof: outline [(angle from the tip, radius), ...] of one half; veins and a curl; a stem."""
    a = [x for x, _ in prof]; r = [y for _, y in prof]; ang = np.concatenate([a, TAU - A(a[-2:0:-1])]); rad = np.concatenate([r, r[-2:0:-1]]); n = len(ang); rings = (0, .35, .7, 1.0); P, C = [[0, 0, 0]], [rgb(cols[0])]; q = np.random.default_rng(seed)
    for k in rings[1:]:
        for x, y in zip(ang, rad):
            P.append([y * k * math.sin(x), y * k * math.cos(x), 0]); C.append(blend(cols[0], cols[1], A([k ** 1.5 + .15 * q.normal()]))[0] * (1.0 if y > .3 else .90))
    P, C = A(P), A(C); vein = np.exp(-(np.abs(P[:, 0]) / .03) ** 2); C = blend(C, cols[2], vein * .5); I = [i for k in range(n) for i in (0, 1 + (k + 1) % n, 1 + k)]
    for g in range(2):
        o, m = 1 + g * n, 1 + (g + 1) * n; I += [i for k in range(n) for i in (o + k, o + (k + 1) % n, m + (k + 1) % n, o + k, m + (k + 1) % n, m + k)]
    P[:, 2] = curl * (P[:, 0] ** 2 * 1.3 + (P[:, 1] - .1) ** 2 * .9) + .05 * np.sin(P[:, 0] * 9 + seed) * np.hypot(P[:, 0], P[:, 1]); tri = np.array(I).reshape(-1, 3); f = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]); N = np.zeros_like(P); [np.add.at(N, tri[:, k], f) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-9); m = len(P)
    if N[:, 2].sum() < 0:
        N, tri = -N, tri[:, ::-1]
    leaf_ = surf(np.r_[P, P - N * .004], np.r_[N, -N], np.zeros((2 * m, 2)), np.r_[tri, tri[:, ::-1] + m], np.clip(np.r_[C, C * .86], 0, 1)); st = P[1 + 2 * n + int(np.argmin(np.abs(ang - PI)))]; sv(name, leaf_, ribbon([[0, st[1] + .1, st[2]], [.02, st[1] - .12, st[2] + .02], [.06, st[1] - .30, st[2] + .08]], [[0, 0, 1]] * 3, .028, .022, cols[2], n=2))


def leaf_shapes():
    maple = [(0, .52), (.13, .33), (.22, .36), (.30, .26), (.42, .24), (.62, .40), (.80, .53), (.90, .36), (1.02, .38), (1.12, .24), (1.38, .30), (1.62, .44), (1.80, .30), (2.0, .27), (2.35, .27), (2.8, .16), (PI, .12)]; oval = [(0, .55), (.12, .46), (.3, .36), (.6, .28), (1.0, .235), (1.5, .22), (2.1, .25), (2.6, .33), (PI, .42)]
    leaf("leaf_a", maple, ("#F2A23A", "#D9571A", "#8E3A12"), 1, .55); leaf("leaf_b", maple, ("#E2542A", "#B12B1C", "#6E1A12"), 2, -.45); leaf("leaf_c", oval, ("#F7CB45", "#E39A22", "#9A6416"), 3, .75); leaf("leaf_d", maple, ("#F6D050", "#EBA22A", "#A5701A"), 4, .35)


def leaf_pile():
    q = random.Random(6); r = np.random.default_rng(3); n = 620; a, d = r.uniform(0, TAU, n), 1.7 * np.sqrt(r.random(n)); h = .42 * np.exp(-(d / .85) ** 2) + .02; P = np.stack([d * np.cos(a) * 1.15, h * r.uniform(.5, 1.1, n) + .02, d * np.sin(a)], 1); f = lambda P: P[:, 1] - .42 * np.exp(-((P[:, 0] / 1.15) ** 2 + P[:, 2] ** 2) / .72)
    m = foliage(q, f, P, .34, ("#D9701F", "#E99A2E", "#C24A1E", "#F0B93A", "#A8431A"), droop=.0); sv("leaf_pile", m)


# ------------------------------------------------------------------ along the pavement
def lamp():
    p = lathe([(0, 0), (.42, 0), (.42, .16), (.30, .26), (.26, .75), (.17, .95), (.12, 1.3), (.09, 4.2), (.13, 4.3), (.13, 4.45), (.085, 4.55), (.07, 7.0), (.16, 7.15), (.10, 7.25), (.30, 7.42), (0, 7.42)], r=.02); iron = "#2B3036"
    cage = su(*[cap([.27 * math.cos(a), 7.45, .27 * math.sin(a)], [.40 * math.cos(a), 8.35, .40 * math.sin(a)], .028) for a in np.arange(6) * TAU / 6], torus([0, 7.46, 0], .28, .035), torus([0, 8.36, 0], .41, .045), k=.02); roof = lathe([(0, 8.36), (.52, 8.36), (.50, 8.44), (.30, 8.68), (.14, 8.76), (.07, 8.95), (.09, 9.03), (0, 9.12)], r=.012)
    sv("lamp", mesh(p, 150, iron, gloss=.35), mesh(su(cage, roof, k=.01), 80, iron, gloss=.35)); g = lathe([(0, 7.48), (.245, 7.48), (.37, 8.33), (0, 8.33)], r=.005); sv("lamp_glow", mesh(g, 40, "#FFFFFF", ao=0, glow="#FFDE9C")); sv("lamp_day", mesh(g, 40, "#F4F1E2", ao=0, gloss=.7))


def fence():                                                                 # 6 long along z, pickets facing +x
    P = [prism([(-.27, 0), (.27, 0), (.27, 1.75), (0, 2.12), (-.27, 1.75)], -.05, .05, .035)]; one = mesh(P[0], 26, "#FBF9F2", ao=0); L = [turn(one, R.from_euler("y", PI / 2), (.06, 0, -3 + .375 + .75 * k)) for k in range(8)]
    L += [slab([-.09, y, -3], [.02, y + .22, 3], np.tile(rgb("#EDE9DE"), (24, 1))) for y in (.5, 1.25)]; sv("fence", merge(*L))


def mailbox():
    b = both(su(cyl([0, 3.05, 0], .42, .72, .05, axis=2), box([0, 2.80, 0], [.42, .26, .72], .05), k=.03), lambda P: 2.55 - P[:, 1], .03); im, d = Image.new("RGB", (160, 160), "#2F6DB5"), None
    sv("mailbox", mesh(b, 60, lambda P, N: blend("#2F6DB5", "#235489", (np.abs(P[:, 2] - .66) < .02) * 1.0), gloss=.5), mesh(su(box([0, 1.28, 0], [.12, 1.28, .12], .03), box([0, 2.50, 0], [.30, .07, .55], .03), k=.03), 60, lambda P, N: np.clip(blend("#8A6242", "#6E4A30", fbm(P * [8, 1.5, 8], 3, 2) + .4), 0, 1)), mesh(su(box([.46, 3.35, .2], [.03, .34, .05], .02), box([.46, 3.60, .32], [.03, .11, .17], .02), k=.01), 34, "#E2392F", gloss=.4), mesh(cap([0, 3.32, .76], [0, 3.20, .79], .035), 16, **CHROME))


def hydrant():
    f = su(lathe([(0, 0), (.46, 0), (.46, .12), (.34, .18), (.32, 1.35), (.42, 1.40), (.42, 1.52), (.34, 1.56), (.26, 1.78), (.10, 1.90), (.10, 2.02), (0, 2.02)], r=.015), *[cyl([s * .38, 1.0, 0], .15, .15, .02, axis=0) for s in (-1, 1)], *[cyl([s * .54, 1.0, 0], .19, .05, .02, axis=0) for s in (-1, 1)], cyl([0, .92, .38], .19, .13, .02, axis=2), cyl([0, .92, .52], .24, .05, .02, axis=2), k=.03); sv("hydrant", mesh(f, 74, lambda P, N: blend("#D8372B", "#F2F2EC", (P[:, 1] > 1.37) & (P[:, 1] < 1.55)), gloss=.5))


def bench():                                                                 # 4.4 long along z, facing +x
    w = lambda P, N: np.clip(blend("#A8703F", "#8A5730", fbm(P * [6, 6, .8], 3, 3) + .4), 0, 1); S = [slab([-.62 + .36 * k, 1.42, -2.2], [-.62 + .36 * k + .29, 1.54, 2.2]) for k in range(4)] + [turn(slab([-.05, 0, -2.2], [.05, .30, 2.2]), R.from_euler("z", .22), (-.74 - .09 * k, 1.80 + .40 * k, 0)) for k in range(3)]
    for s in S:
        s.C = np.tile(rgb("#A36C3E"), (24, 1)) * np.array([1.0, .8, .9, .9, 1.08, .7]).repeat(4)[:, None]
    leg = su(*[su(cord([[.68, 0, z], [.62, 1.36, z], [-.66, 1.36, z], [-.98, 2.85, z]], .075, .02), cap([-.60, 1.36, z], [-.80, 0, z], .075), cord([[.62, 1.4, z], [.66, 1.95, z], [.0, 2.05, z], [-.80, 2.0, z]], .06, .02), k=.05) for z in (-1.85, 1.85)], k=0); sv("bench", merge(*S), mesh(leg, 90, "#2B3036", gloss=.35))


def wheel(r, w):
    return [mesh(cut(cyl([0, 0, 0], r, w / 2, .10 * r, axis=0), k=0), 40, "#1B1C1F", ao=.2), mesh(su(cyl([0, 0, 0], r * .60, w / 2 + .02, .03, axis=0), k=0), 34, "#B9BEC6", metal=.35, gloss=.5), many([((sd * (w / 2 + .03), r * .38 * math.cos(a), r * .38 * math.sin(a)), r * .07, None, "#3A3D44") for sd in (-1, 1) for a in np.arange(6) * TAU / 6], 6, 4)]


def bus():                                                                   # body 7.6 x 7.4 x 22 about the origin, hood in front (+z)
    Y, K = "#F5B50A", "#1E1F23"; body = su(box([0, .15, 0], [3.8, 3.5, 11], .75), box([0, -1.6, 12.0], [3.35, 1.55, 1.5], .55), k=.45); arch = [cyl([s * 3.8, -3.75, z], 1.62, .9, .05, axis=0) for s in (-1, 1) for z in (-7, 8)]
    def paint(P, N):
        c = blend(Y, "#FFF3D0", smooth(P[:, 1], 3.15, 3.25)); side = np.abs(N[:, 0]) > .5; return blend(c, K, (side & ((np.abs(P[:, 1] + 1.35) < .13) | (np.abs(P[:, 1] + 2.35) < .11) | (np.abs(P[:, 1] - .10) < .09))) * 1.0)
    G = dict(gloss=.95, ao=0); win = "#1F2A36"; parts = [mesh(cut(body, *arch, k=.05), 150, paint, gloss=.55, ao=.3, reach=.5), mesh(su(*[box([s * 3.70, 1.30, -8.9 + 2.95 * i], [.17, 1.0, 1.18], .10) for s in (-1, 1) for i in range(7)], box([0, 1.55, 11.0], [3.05, 1.15, .08], .07), k=0), 190, lambda P, N: blend(win, "#5E7488", smooth(P[:, 1] + .35 * P[:, 2] % 1.7, 1.75, 2.0) * .6), **G)]
    parts.append(mesh(su(box([0, 1.55, 11.10], [.07, 1.15, .05], .03), box([0, -3.05, 13.45], [3.5, .34, .25], .12), box([0, -1.75, 13.45], [2.1, .72, .08], .05), box([0, 3.98, 0], [3.0, .10, 9.5], .08), k=0), 130, K, gloss=.4)); parts.append(merge(*[slab([-1.95, -2.36 + .26 * i, 13.52], [1.95, -2.26 + .26 * i, 13.58], np.tile(rgb("#9AA0A8"), (24, 1))) for i in range(5)], gloss=.6))
    im = Image.new("RGB", (1024, 160), "#1E1F23"); ImageDraw.Draw(im).text((512, 80), "SCHOOL BUS", font=FONT(118), fill="#FFD23F", anchor="mm"); parts.append(slab([-2.6, 2.92, 11.0], [2.6, 3.62, 11.10], img=lifted(im)))
    for s in (-1, 1):
        parts += [mesh(cyl([s * 2.72, -1.65, 13.45], .46, .10, .05, axis=2), 24, "#FFFFFF", ao=0, glow="#FFF3CC"), mesh(cyl([s * 2.72, -.95, 13.42], .20, .08, .04, axis=2), 16, "#FFFFFF", ao=0, glow="#FFA53A"), mesh(ell([s * 3.15, 3.28, 11.0], [.30, .26, .16]), 20, "#FFFFFF", ao=0, glow="#FF5A3A"), mesh(su(cord([[s * 3.7, 1.6, 10.9], [s * 4.05, 1.9, 11.7], [s * 4.02, 1.2, 11.9]], .05, .02), box([s * 4.02, .95, 11.9], [.22, .42, .08], .07), k=.03), 46, K, gloss=.6)]
        parts += [turn(p, t=(s * 3.45, -3.75, z)) for z in (-7, 8) for p in wheel(1.38, .85)]
    sv("bus", *parts)


def car(name, col, dark):                                                    # 4.6 wide x 3.9 high x 10 long
    low = su(box([0, 1.35, 0], [2.25, .78, 5.0], .55), box([0, 1.75, 2.9], [2.05, .55, 1.9], .45), k=.4); cab = su(box([0, 2.85, -.6], [1.80, .95, 2.25], .60), k=0); f = cut(su(low, cab, k=.35), *[cyl([s * 2.3, .85, z], 1.08, .8, .05, axis=0) for s in (-1, 1) for z in (-3.0, 3.0)], k=.06); glass = both(lambda P: cab(P) - .035, su(box([0, 3.02, -.6], [3, .52, 1.75], .12), box([0, 3.02, -.6], [1.45, .52, 4], .12), k=0), .03)
    parts = [mesh(f, 110, lambda P, N: blend(col, dark, (P[:, 1] < .80) * 1.0), gloss=.85, ao=.3, reach=.5), mesh(glass, 90, lambda P, N: blend("#1E2833", "#4E6275", smooth(P[:, 1], 2.9, 3.6) * .7), gloss=.95, ao=0), mesh(su(box([0, .92, 5.02], [2.15, .26, .16], .12), box([0, .92, -5.02], [2.15, .26, .16], .12), box([0, 1.45, 5.0], [1.0, .20, .08], .05), k=0), 80, "#8A9099", metal=.4, gloss=.7)]
    for s in (-1, 1):
        parts += [mesh(ell([s * 1.62, 1.62, 4.84], [.40, .26, .16]), 24, "#FFFFFF", ao=0, glow="#FFF6DC"), mesh(box([s * 1.68, 1.62, -4.94], [.38, .20, .08], .06), 20, "#C4261E", gloss=.7), mesh(ell([s * 2.35, 2.30, 1.15], [.26, .18, .14]), 18, col, gloss=.7)] + [turn(p, t=(s * 1.95, .85, z)) for z in (-3.0, 3.0) for p in wheel(.86, .55)]
    sv(name, *parts)


def cars():
    car("car_teal", "#2F9C95", "#1D5F5B"); car("car_cream", "#E9DDC3", "#A8977A")


def bin():
    f = lathe([(0, 0), (.55, 0), (.68, 1.9), (.74, 1.9), (.74, 2.0), (.62, 2.0), (.52, .1), (0, .1)], r=.015); g = lambda P: f(P) - .02 * np.cos(np.arctan2(P[:, 0], P[:, 2]) * 18) * (np.hypot(P[:, 0], P[:, 2]) > .5) * (P[:, 1] < 1.8); sv("bin", mesh(g, 70, "#4C6B52", gloss=.3), mesh(both(ell([0, 1.98, 0], [.76, .42, .76]), lambda P: 1.98 - P[:, 1], .03), 50, "#3A5340", gloss=.35))


if __name__ == "__main__":
    run(trees, bush, leaf_shapes, leaf_pile, lamp, fence, mailbox, hydrant, bench, bus, cars, bin)
