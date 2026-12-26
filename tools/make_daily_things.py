"""Things of the daily-life short, sculpted (tools/sculpt.py): .venv/bin/python tools/make_daily_things.py [name ...] -> assets/props/daily/
in the hand: toothbrush (along +x, bristles -z), newspaper, dumbbell (along x)    on the body ("at": [0, 0, 0]): foam, headband (neck), backpack (root)
bathroom: sink (counter top at y 0, tap on the +z side), shower (its wall is z 0), toilet, tub, towel, curtain, toiletries, bottles
desk: laptop (hinge z 0, front edge z 1.75), book_*, can_*, clock, teddy    gym: kettlebell, weight, punchbag (hangs from y 0), ball, bottle
rooms: pillow, drape_l / drape_r, fairy (a string of lights 6 long), plant_a, plant_b, flowers, globe"""
import random

from daily_common import flatten, foliage, leaves, lifted, run, scatter, slab, sv
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as R
from sculpt import *

CHROME = dict(col="#6E747E", metal=.75, gloss=.8, ao=.25); CHINA = dict(gloss=.6, ao=.4, reach=.25)
FONT = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)


def canvas(w, h, c):
    im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)


# ------------------------------------------------------------------ on him
def toothbrush():
    h = su(flatten(cord([[-.78, 0, 0], [-.45, .01, 0], [-.05, .025, 0], [.35, .0, 0], [.75, .015, 0], [1.0, .0, 0]], [.085, .105, .10, .062, .045, .06], .03), 1.0), box([1.2, 0, 0], [.25, .05, .10], .05), k=.06)
    def paint(P, N):
        g = (np.abs(P[:, 0] + .2) < .34) & (N[:, 1] > .1 + .25 * np.sin(P[:, 0] * 40)); return blend("#1E9BDB", "#FFFFFF", (g | (P[:, 0] > .92)) * 1.0)
    T = []
    for i in range(7):
        for j in range(3):
            T.append(((1.0 + i * .066, 0, -.05 - .10 - (.02 if i in (0, 6) else 0)), (.030, .030, .145 + (.03 if i in (0, 6) else .012 * (i % 2))), None, "#F6FBFF" if (i + j) % 2 else "#58C6F0"))
    T = [((x, -.055 + .055 * (k % 3), z), r, q, c) for k, ((x, _, z), r, q, c) in enumerate(T)]
    sv("toothbrush", mesh(h, 110, paint, gloss=.5), many(T, 7, 6), mesh(ell([1.2, .0, -.33], [.17, .05, .045]), 40, lambda P, N: blend("#FFFFFF", "#6FD3F2", np.sin(P[:, 0] * 45 + P[:, 1] * 30) > .2), gloss=.6))


def foam():
    q = random.Random(4); B = []
    for k in range(30):                                                      # thick on the lower lip and up the corners, the mouth itself free
        a = PI + PI * k / 29; e = abs(math.cos(a)); B.append(ell([.33 * math.cos(a) + q.uniform(-.02, .02), .03 + .14 * math.sin(a) + q.uniform(-.03, .03), q.uniform(-.05, 0)], q.uniform(.068, .095) - .025 * e))
    for x, y, r in ((.10, -.2, .085), (.12, -.29, .062), (.125, -.36, .045), (-.16, -.17, .075), (-.17, -.24, .05)):
        B.append(ell([x, y, .02], r))
    f = su(*B, k=.035); P = scatter(q, f, 120, [-.45, -.45, -.1], [.45, .15, .15]); bub = many([(p, q.uniform(.008, .022), None, "#FFFFFF") for p in P if p[2] > -.02], 7, 5, gloss=.8); sv("foam", mesh(f, 70, lambda P, N: blend("#FFFFFF", "#DDF1F6", smooth(-N[:, 1], .1, 1)), gloss=.35, ao=.35, reach=.06), bub)


def backpack():                                                              # root joint: the chest centre is the origin, his back z = -0.5
    red, dk, blk = "#D94A2B", "#A8321C", "#2A2C32"; body = su(box([0, .0, -.98], [.90, 1.06, .44], .32), ell([0, .62, -1.0], [.84, .56, .43]), k=.12); pocket = box([0, -.42, -1.42], [.68, .46, .20], .17); side = [box([s * .92, -.45, -.98], [.13, .42, .30], .11) for s in (-1, 1)]
    cloth = lambda c: (lambda P, N: np.clip(blend(c, c, 0 * P[:, 0]) * (1 + .05 * noise(P * 30, 3) + .06 * fbm(P * 4, 5, 2))[:, None], 0, 1)); f = su(body, k=0)
    parts = [mesh(f, 74, lambda P, N: blend(cloth(red)(P, N), "#3A3D45", smooth(-P[:, 1], .72, .80)), ao=.4), mesh(su(pocket, *side, k=.03), 74, cloth(dk), ao=.4)]
    a = np.linspace(-.05, PI + .05, 13); zip_ = lambda pts, out_, w=.07: ribbon(pts, out_, w, .04, blk, n=5); parts.append(zip_([[.885 * math.cos(t), .18 + .93 * math.sin(t), -1.13] for t in a], [[math.cos(t), math.sin(t), -.35] for t in a]))
    parts.append(zip_([[x, -.12 + .03 * math.cos(x * 2), -1.625 + .06 * x * x] for x in np.linspace(-.56, .56, 7)], [[0, .2, -1]] * 7)); parts.append(ribbon([[.26 * math.cos(t), 1.06 + .24 * math.sin(t), -.80] for t in np.linspace(0, PI, 9)], [[math.cos(t), math.sin(t), 0] for t in np.linspace(0, PI, 9)], .15, .07, blk, n=6))
    parts.append(mesh(su(cap([.5, -.15, -1.62], [.52, -.32, -1.63], .028), torus([.5, -.13, -1.64], .035, .013, 2), cap([.86, .18, -1.18], [.9, .02, -1.2], .028), k=.01), 60, "#D9DCE2", metal=.5)); parts.append(mesh(su(ell([-.42, -.62, -1.66], [.15, .15, .035]), k=0), 40, lambda P, N: blend("#FFD23F", "#2A2C32", (np.hypot(np.abs(P[:, 0] + .42) - .05, P[:, 1] + .58) < .022) | ((np.abs(P[:, 1] + .67) < .012) & (np.abs(P[:, 0] + .42) < .07))), gloss=.4))
    im, d = canvas(128, 512, red); [d.line([(x, y), (x, y + 20)], fill="#FFC9A8", width=5) for x in (17, 110) for y in range(4, 512, 34)]; d.rectangle([0, 0, 5, 512], fill=dk); d.rectangle([122, 0, 128, 512], fill=dk); [d.line([(28, y), (100, y)], fill="#C93F22", width=2) for y in range(0, 512, 12)]; strap = lifted(im)
    web, d = canvas(64, 64, "#34373F"); [d.line([(0, y), (64, y)], fill="#454953", width=3) for y in range(0, 64, 9)]; web = lifted(web)
    for s in (-1, 1):                                                        # padded straps, over the shoulders, tapering to webbing that runs back under the arms
        p = [(.44, .88, -.62), (.50, 1.05, -.42), (.55, 1.105, 0), (.58, 1.06, .38), (.62, .84, .575), (.655, .35, .585), (.71, -.18, .58)]; o = [(0, .5, -1), (0, 1, -.4), (0, 1, 0), (0, .8, .6), (0, .12, 1), (0, 0, 1), (.05, 0, 1)]; fl = lambda L: [[s * x, y, z] for x, y, z in L]
        q = ribbon(fl(p), fl(o), [.36, .38, .40, .40, .38, .35, .24], [.09, .12, .13, .13, .13, .12, .08], "#FFFFFF", n=7, img=strap); q.UV = A(q.UV) * [1, .55]; parts.append(q)
        p2 = [(.70, -.10, .60), (.77, -.36, .575), (.92, -.62, .50), (1.035, -.78, .25), (1.03, -.86, -.2), (.90, -.88, -.62), (.80, -.86, -.80)]; o2 = [(0, 0, 1), (.1, 0, 1), (.4, -.1, 1), (1, -.2, .5), (1, -.2, -.1), (.8, 0, -.6), (.5, 0, -.8)]; q = ribbon(fl(p2), fl(o2), .15, .035, "#FFFFFF", n=5, img=web); q.UV = A(q.UV) * [1, 3]; parts.append(q)
        parts.append(mesh(move(cut(box([0, 0, 0], [.16, .10, .045], .03), box([0, .035, 0], [.10, .018, .1], .01), box([0, -.04, 0], [.10, .018, .1], .01), k=.01), [s * .73, -.24, .60], R.from_euler("z", s * .22)), 40, blk, gloss=.5))
    sv("backpack", *parts)


def headband():
    f = lathe([(.625, .85), (.69, .86), (.715, .90), (.722, .965), (.715, 1.03), (.69, 1.07), (.625, 1.08)], r=.012); t = lambda P: f(P) - .008 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 60) * np.abs(np.cos(P[:, 1] * 40))
    sv("headband", mesh(t, 120, lambda P, N: blend(blend("#E0352C", "#FFFFFF", np.abs(P[:, 1] - .965) < .034), "#8E1D18", (np.abs(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 60)) < .16) * .22), ao=.2))


def newspaper():                                                             # held open: the front page looks along -z, two halves bowed round the fold (x = 0), 2.9 x 2
    F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", s); q = random.Random(5)
    def page(front):
        im, d = canvas(460, 640, "#EFEBDF")
        if front:
            d.text((230, 50), "DAILY NOOB", fill="#1E1C1A", font=F(58), anchor="mm"); d.line([20, 90, 440, 90], fill="#1E1C1A", width=4); d.text((230, 116), "LOCAL BOY STILL TIRED", fill="#1E1C1A", font=F(27), anchor="mm"); d.rectangle([26, 140, 290, 330], fill="#A9A498"); d.rounded_rectangle([110, 176, 206, 268], 12, fill="#5A564E"); d.rectangle([88, 272, 228, 330], fill="#3A3835"); d.line([126, 214, 150, 214], fill="#EFEBDF", width=5); d.line([166, 214, 190, 214], fill="#EFEBDF", width=5); d.line([140, 246, 176, 244], fill="#EFEBDF", width=5)
        for cx in (26, 170, 314):
            y = 350 if front and cx < 300 else 140 if front else 26
            while y < 616:
                d.rectangle([cx, y, cx + q.choice((118, 118, 112, 80)), y + 4], fill="#8B867B"); y += 12
        return im
    parts = []
    for s in (-1, 1):
        for k in range(3):                                                   # three sheets a side, each a little shorter and looser
            def f(u, v, s=s, k=k):
                r = (u if s > 0 else 1 - u); w = 1.45 - .03 * k; return np.stack([s * r * w, -1 + .012 * k + v * (2 - .03 * k), -.42 * r ** 1.5 + .10 * np.sin(r * PI) + .022 * k * (.3 + r) + .02 * np.sin(v * 5 + 2 * k) * r], 1)
            m = sheet(f, 10, 8, two=False, img=page(False)); parts.append(m); b = surf(m.P - m.N * .004, -m.N, np.stack([1 - A(m.UV)[:, 0], A(m.UV)[:, 1]], 1), np.asarray(m.I).reshape(-1, 3)[:, ::-1], img=page(k == 0 and s < 0)); parts.append(b)
    sv("newspaper", *parts)


# ------------------------------------------------------------------ bathroom
def sink():
    bowl = lambda g: ell([0, .13, -.10], [.99 + g, .56 + g, .66 + g]); rim = box([0, .075, .02], [1.28, .10, .98], .09)
    f = cut(su(rim, cut(bowl(.075), lambda P: .10 - P[:, 1], k=.02), k=.06), bowl(0), cyl([0, .02, .50], .045, .30, .01, axis=2), k=.07); dr = [0, -.425, -.10]
    body = mesh(f, 118, lambda P, N: blend("#FCFEFD", "#DDE8E6", smooth(-P[:, 1], .05, .45) * .55), **CHINA)
    metal = [su(cyl([0, -.41, -.10], .15, .02, .012), k=0), torus([0, .02, .535], .055, .014, 2)]
    tap = su(cyl([0, .20, .80], .19, .035, .025), cyl([0, .36, .80], .115, .18, .03), cord([[0, .5, .80], [0, .92, .78], [0, 1.10, .58], [0, 1.06, .34], [0, .90, .24]], [.10, .088, .08, .078, .082], .03), cyl([0, .84, .235], .092, .05, .02), k=.05); H = []
    for s in (-1, 1):
        x = s * .52; H += [cyl([x, .20, .80], .15, .035, .025), cyl([x, .31, .80], .075, .12, .02), cap([x - .15, .45, .80], [x + .15, .45, .80], .042), cap([x, .45, .65], [x, .45, .95], .042), ell([x, .47, .80], [.075, .06, .075])]
    m = dict(CHROME); parts = [body, mesh(su(tap, *metal, k=0), 100, **m), mesh(su(*H, k=.03), 90, **m), mesh(su(*[cyl([.085 * math.cos(a), -.392, -.10 + .085 * math.sin(a)], .021, .012, .004) for a in np.linspace(0, TAU, 7)[:-1]], cyl([0, -.392, -.10], .021, .012, .004), cyl([0, .02, .545], .034, .02, .005, axis=2), k=0), 60, "#15181B")]
    parts.append(mesh(su(ell([-.52, .53, .80], [.035, .014, .035]), k=0), 14, "#E23B32", gloss=.5)); parts.append(mesh(ell([.52, .53, .80], [.035, .014, .035]), 14, "#2F7FE0", gloss=.5)); sv("sink", *parts)


def shower():                                                                # everything hangs on the wall z = 0
    f = su(cyl([0, 7.62, .06], .24, .05, .03, axis=2), cord([[0, 7.62, .02], [0, 7.70, .45], [0, 7.62, .92], [0, 7.40, 1.18]], .068, .02), ell([0, 7.36, 1.20], .12), k=.05); t = R.from_euler("x", .35)
    head = move(su(cyl([0, 0, 0], .50, .055, .04), cyl([0, .10, 0], .14, .09, .04, r1=.09), k=.08), [0, 7.25, 1.25], t); pipe = su(cap([0, 4.15, .16], [0, 7.62, .16], .055), *[su(cyl([0, y, .09], .06, .10, .02, axis=2), cyl([0, y, .02], .13, .03, .01, axis=2), k=.03) for y in (5.2, 6.6)], k=.03)
    valve = su(cap([-.45, 4.1, .24], [.45, 4.1, .24], .11), *[su(cyl([x, 4.1, .06], .17, .05, .02, axis=2), cyl([x * 1.35, 4.1, .24], .13, .12, .03, axis=0), k=.03) for x in (-.4, .4)], k=.05); noz = many([(t.apply([r * math.cos(a), -.06, r * math.sin(a)]) + [0, 7.25, 1.25], .022, None, "#30353B") for r, n in ((.12, 6), (.25, 12), (.38, 18)) for a in np.arange(n) / n * TAU], 6, 4)
    sv("shower", mesh(su(f, head, k=.03), 90, **CHROME), mesh(su(pipe, valve, k=.02), 110, **CHROME), noz)


def toilet():                                                                # its wall is z = 0
    bowl = su(both(ell([0, 1.05, 1.62], [.78, .85, 1.02]), below(1.42), .06), cyl([0, .40, 1.45], .52, .42, .1, r1=.42), box([0, .10, 1.40], [.56, .11, .72], .10), k=.25); bowl = cut(bowl, ell([0, 1.42, 1.68], [.52, .62, .70]), k=.05)
    seat = lambda P: np.maximum(np.abs(np.hypot(P[:, 0] / .80, (P[:, 2] - 1.62) / 1.02) - .82) * .8 - .135, np.abs(P[:, 1] - 1.49) - .045) - .01; tank = su(box([0, 2.45, .48], [.88, .82, .36], .12), k=0)
    lid = move(lambda P: np.maximum((np.hypot(P[:, 0] / .80, P[:, 1] / 1.0) - .98) * .78, np.abs(P[:, 2]) - .035) - .02, [0, 2.48, .92], R.from_euler("x", -.10)); sv("toilet", mesh(bowl, 74, "#F6FAF7", **CHINA), mesh(su(seat, k=0), 74, "#FFFFFF", **CHINA), mesh(tank, 50, "#F6FAF7", **CHINA), mesh(box([0, 3.33, .48], [.95, .08, .42], .06), 50, "#FFFFFF", **CHINA), mesh(lid, 56, "#FFFFFF", **CHINA), mesh(cyl([0, 3.43, .48], .14, .03, .02), 20, **CHROME))


def tub():
    f = cut(su(box([0, 1.0, 0], [2.2, 1.0, 1.18], .28), box([0, 2.0, 0], [2.3, .09, 1.28], .08), k=.10), box([0, 1.5, 0], [1.98, 1.25, .98], .45), k=.08); sv("tub", mesh(f, 90, "#F6FAF7", **CHINA))


def towel():
    def hang(u, v):                                                          # over the bar: front drop, over, back drop
        L = v * 4.1; y = np.where(L < 2.35, -2.35 + L, np.where(L < 2.75, 0, -(L - 2.75))); a = np.clip((L - 2.35) / .4, 0, 1) * PI; w = 1 + .02 * np.sin(y * 3)
        return np.stack([(u - .5) * 1.75 * w, y + .13 * np.sin(a), .15 * np.cos(a) + np.where(y < 0, .045 * np.sin(u * 13 + 1) * np.minimum(1, -y), 0)], 1)
    im, d = canvas(256, 512, "#3F8F70"); [d.rectangle([0, y, 256, y + h], fill=c) for y, h, c in ((430, 22, "#F3F7F1"), (458, 8, "#F3F7F1"), (408, 8, "#F3F7F1"), (150, 14, "#F3F7F1"))]; q = random.Random(1)
    for _ in range(9000):
        x, y = q.randrange(256), q.randrange(512); c = im.getpixel((x, y)); k = q.uniform(.86, 1.12); im.putpixel((x, y), tuple(min(255, int(v * k)) for v in c))
    bar = su(cap([-1.25, 0, 0], [1.25, 0, 0], .06), *[su(cap([s * 1.2, 0, 0], [s * 1.2, 0, -.42], .055), cyl([s * 1.2, 0, -.42], .15, .04, .02, axis=2), k=.03) for s in (-1, 1)], k=.03); sv("towel", sheet(hang, 40, 60, img=lifted(im)), mesh(bar, 90, **CHROME))


def curtain():                                                               # shower curtain, 3.7 wide x 6 high, rail at y 0
    fold = lambda u, v: np.stack([(u - .5) * 3.7 + .05 * np.sin(u * 60), -6.0 * (1 - v) - .10, (.13 + .10 * (1 - v)) * np.sin(u * TAU * 9 + .5 * np.sin(v * 3)) + .04 * np.sin(u * 23)], 1); im, d = canvas(740, 1200, "#EAF4EA"); q = random.Random(2)
    for i in range(10):
        for j in range(16):
            x, y, r = i * 74 + (j % 2) * 37 + 18, j * 75 + 30, 17; d.ellipse([x - r, y - r, x + r, y + r], fill=("#7CC4A4", "#F2C84B", "#5FA3C9")[(i + j) % 3])
    d.rectangle([0, 1150, 740, 1200], fill="#7CC4A4"); rings = su(*[torus([(k / 8 - .5) * 3.6, 0, 0], .13, .022, 0) for k in range(9)], k=0); sv("curtain", sheet(fold, 170, 8, img=lifted(im)), mesh(rings, 150, **CHROME), mesh(cap([-2.0, .10, 0], [2.0, .10, 0], .065), 60, **CHROME))


def bottle_part(c, r, h, neck, col, capcol, label=None, sq=0.0):
    g = lathe([(0, 0), (r, 0), (r, h * .72), (r * .8, h * .84), (neck, h * .9), (neck, h), (0, h)], r=.02); parts = [turn(mesh(g, 40, col, gloss=.6), t=c), turn(mesh(cyl([0, h + .07, 0], neck * 1.25, .08, .02), 20, capcol, gloss=.4), t=c)]
    if label:
        parts.append(turn(mesh(lathe([(r + .012, h * .18), (r + .02, h * .18), (r + .02, h * .58), (r + .012, h * .58)], r=.004), 40, lambda P, N: blend(label, "#FFFFFF", (np.abs(P[:, 1] - h * .38) < h * .045) * 1.0), ao=0), t=c))
    return parts


def toiletries():                                                            # on the counter, his left (+x): a cup of brushes, a soap pump; the tube and the soap dish at the other end
    cup = lathe([(0, 0), (.20, 0), (.235, .56), (.205, .56), (.175, .06), (0, .06)], (1.62, 0, 0), .014); parts = [mesh(cup, 46, lambda P, N: blend("#5FB6D9", "#FFFFFF", (np.abs(P[:, 1] - .30) < .05) * 1.0), gloss=.6)]
    for (dx, dz, tx, tz), c in zip(((-.07, .04, -.22, .05), (.08, -.03, .20, -.06)), ("#F0609A", "#F2B92E")):
        a, b = [1.62 + dx, .10, dz], [1.62 + dx + tx, 1.18, dz + tz]; parts.append(mesh(cap(a, b, .042, .034), 60, c, gloss=.5)); d = (A(b) - A(a)); d /= np.linalg.norm(d); e = A(b) + d * .14; parts.append(mesh(cap(A(b) - d * .02, e, .05), 30, c, gloss=.5)); parts.append(many([(A(b) + d * k * .055 + [0, 0, -.085], (.022, .022, .065), None, "#FFFFFF" if k % 2 else "#9ADcF4".upper()) for k in range(-1, 4)], 6, 4))
    pump = su(cyl([2.18, .87, .02], .10, .05, .02), cap([2.18, .86, .02], [2.18, 1.10, .02], .038), cord([[2.18, 1.10, .02], [2.10, 1.13, .02], [1.94, 1.07, .02]], [.05, .042, .032], .02), k=.02); parts += bottle_part([2.18, 0, .02], .23, .84, .09, "#79C39A", "#F4F6F4", "#3F8F70") + [mesh(pump, 40, "#F4F6F4", gloss=.5)]
    tube = lambda P: np.maximum(flatten(cap([0, 0, 0], [.62, 0, 0], .13, .10), 1)(P), -9); f = lambda P: (lambda x: np.hypot(P[:, 1] / (1 - .82 * np.clip(x / .66, 0, 1)), P[:, 2] / (1 + .35 * np.clip(x / .66, 0, 1))) * .8 - .115)(P[:, 0]); g = lambda P: np.maximum(f(P) * .6, np.maximum(-P[:, 0], P[:, 0] - .66)) - .01
    parts += [turn(p, R.from_euler("y", .5), (-1.95, .13, .15)) for p in (mesh(g, 44, lambda P, N: blend("#FFFFFF", "#E5394A", (np.abs(P[:, 2]) < .06) | (P[:, 0] > .56)), gloss=.6), mesh(cyl([-.07, 0, 0], .085, .075, .02, axis=0), 20, "#E5394A", gloss=.5))]
    parts += [mesh(su(box([-1.6, .05, -.50], [.36, .05, .24], .045), k=0), 40, "#CFE6DA", **CHINA), mesh(box([-1.6, .15, -.50], [.24, .075, .15], .07), 40, "#F7B8C8", gloss=.5), many([([-1.6 + q.uniform(-.2, .2), .23, -.5 + q.uniform(-.12, .12)], q.uniform(.015, .035), None, "#FFFFFF") for q in [random.Random(3)] for _ in range(14)], 7, 5, gloss=.8)]; sv("toiletries", *parts)


def bottles():                                                               # a shelf row, 2.4 long
    P = []
    for x, r, h, n, c, k, l in ((-.95, .17, .8, .08, "#F2A33A", "#FFFFFF", "#FFF1D0"), (-.52, .14, 1.02, .07, "#5B8FD9", "#2B3F66", "#DCE9FF"), (-.12, .19, .62, .1, "#E86A7C", "#FFFFFF", "#FFE1E6"), (.34, .15, .92, .07, "#F6F6F0", "#3F8F70", "#7CC4A4")):
        P += bottle_part([x, 0, 0], r, h, n, c, k, l)
    P.append(mesh(su(*[torus([.86, .12 + .15 * i, 0], .13, .085) for i in range(3)], k=.02), 50, lambda P, N: blend("#FFFFFF", "#E2ECE6", noise(P * 14, 2) * .5 + .3))); sv("bottles", *P)


# ------------------------------------------------------------------ plants
def pot(r, h, col, band=None):
    f = lathe([(0, 0), (r * .72, 0), (r * .96, h * .82), (r * 1.06, h * .82), (r * 1.08, h), (r * .92, h), (r * .88, h * .86), (0, h * .86)], r=.02); return [mesh(f, 50, lambda P, N: blend(col, band or col, (np.abs(P[:, 1] - h * .45) < h * .10) * 1.0), gloss=.3), mesh(cyl([0, h * .87, 0], r * .88, .02, .01), 24, "#4A3423", ao=0)]


def blade(p0, d, L, w, col, droop=1.2, n=10, fold=.25, tip=2.0):
    """One arching leaf."""
    d = A(d) / np.linalg.norm(d); s = np.cross(d, [0, 1, 0]); s /= max(np.linalg.norm(s), 1e-6); up = np.cross(s, d)
    def f(u, v):
        t = v; c = A(p0) + d * (t * L)[:, None] + A([0, -1, 0]) * (droop * .28 * L * t ** 2.2)[:, None]; q = (u - .5) * 2; W = w * np.sin(PI * np.clip(t, 0, 1) ** .72) ** (1 / tip * 1.6) * (1 - .12 * t); return c + s * (q * W)[:, None] + up * (np.abs(q) * W * fold)[:, None]
    m = sheet(f, 4, n, two=False, two_=1) if False else sheet(f, 4, n, two=False); t = np.repeat(np.linspace(0, 1, n + 1), 5); u = np.tile(np.linspace(-1, 1, 5), n + 1); c = rgb(col); m.C = np.clip(np.outer((.72 + .38 * t) * (1 + .16 * (np.abs(u) < .1)), c), 0, 1); return m


def plant_a():
    q = random.Random(4); B = [blade([q.uniform(-.1, .1), .85, q.uniform(-.1, .1)], [math.cos(a), q.uniform(.7, 1.9), math.sin(a)], q.uniform(1.1, 1.9), q.uniform(.17, .26), q.choice(("#3E8E41", "#55A84B", "#2F7638")), q.uniform(.8, 1.6)) for a in np.arange(26) * 2.4]; sv("plant_a", *pot(.52, 1.0, "#E8E3DA", "#D97B4F"), merge(*B, two=True, gloss=.2))


def plant_b():
    q = random.Random(9); B = [blade([.18 * math.cos(a) * r, .9, .18 * math.sin(a) * r], [math.cos(a) * .16 * r, 1, math.sin(a) * .16 * r], q.uniform(1.6, 3.0), q.uniform(.12, .17), q.choice(("#4F8F4A", "#6FA857", "#3C7741")), .1, tip=3) for a, r in ((k * 2.4, .4 + 1.4 * k / 15) for k in range(15))]; sv("plant_b", *pot(.5, 1.05, "#C96F45"), merge(*B, two=True, gloss=.2))


def flowers():
    q = random.Random(2); v = lathe([(0, 0), (.17, 0), (.24, .25), (.13, .62), (.17, .74), (.135, .74), (.10, .62), (.20, .25), (0, .06)], r=.012); parts = [mesh(v, 56, lambda P, N: blend("#6FA8C9", "#F4F8FA", (np.abs(P[:, 1] - .28 - .03 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 8)) < .035) * 1.0), gloss=.7)]; stems, pet = [], []
    for k in range(9):
        a = k * 2.4; r = .12 + .045 * k; h = A([r * math.cos(a), 1.28 - .03 * k + q.uniform(-.06, .06), r * math.sin(a)]); stems.append(cap([0, .55, 0], h, .014)); n = h - [0, .55, 0]; n /= np.linalg.norm(n); x = np.cross(n, [0, .1, 1]); x /= np.linalg.norm(x); y = np.cross(n, x); c = ("#F58CA8", "#FFFFFF", "#F7C548")[k % 3]
        for j in range(8):
            b = j / 8 * TAU; d = x * math.cos(b) + y * math.sin(b); M = np.stack([d, n, np.cross(d, n)], 1); pet.append((h + d * .085 + n * .015, (.075, .014, .040), R.from_matrix(M), rgb(c) * q.uniform(.92, 1.0)))
        pet.append((h + n * .02, (.042, .03, .042), None, "#F2A51E" if c != "#F7C548" else "#8A5A1E"))
    parts += [mesh(su(*stems, k=0), 90, "#4E8F43"), many(pet, 8, 5), leaves(q, 26, lambda: [q.uniform(-.24, .24), q.uniform(.75, 1.1), q.uniform(-.24, .24)], .22, ("#4E8F43", "#67AB55"))]; sv("flowers", *parts)


# ------------------------------------------------------------------ desk
def book(name, cov, title, thick=.20):
    W, D, h = .98, 1.30, thick; e = .035; pth = [(W / 2, h, 0), (.0, h, 0), (-W / 2 + .05, h, 0), (-W / 2 - .02, h * .80, 0), (-W / 2 - .035, h * .5, 0), (-W / 2 - .02, h * .20, 0), (-W / 2 + .05, 0, 0), (0, 0, 0), (W / 2, 0, 0)]; o = [(0, 1, 0), (0, 1, 0), (-.25, 1, 0), (-1, .6, 0), (-1, 0, 0), (-1, -.6, 0), (-.25, -1, 0), (0, -1, 0), (0, -1, 0)]
    c = ribbon([[x, y + e / 2, z] for x, y, z in pth], o, D, e, cov, n=4, flat=.12, gloss=.35); im, d = canvas(128, 128, "#F3ECD8"); [d.line([(0, y), (128, y)], fill=("#DCD2B8", "#E8DFC8")[y % 2], width=1) for y in range(0, 128, 5)]; pg = slab([-W / 2 + .02, e * .9, -D / 2 + .045], [W / 2 - .045, h + e * .2, D / 2 - .045], img=lifted(im))
    im, d = canvas(294, 390, cov); lt = "#F7E7B8"; d.rectangle([22, 22, 272, 368], outline=lt, width=5); f = FONT(38); [d.text((147, 110 + 48 * i), t, font=f, fill=lt, anchor="mm") for i, t in enumerate(title.split())]; d.ellipse([117, 250, 177, 310], outline=lt, width=6); d.line([(132, 280), (142, 280)], fill=lt, width=6); d.line([(152, 280), (162, 280)], fill=lt, width=6)
    x0, x1, z0, z1, y = -W / 2 + .09, W / 2 - .02, -D / 2 + .02, D / 2 - .02, h + e * 1.02 + .002; t = surf([[x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0]], [[0, 1, 0]] * 4, [[0, 1], [1, 1], [1, 0], [0, 0]], [0, 1, 2, 0, 2, 3], img=lifted(im), gloss=.3); sv(name, c, pg, t)


def books():
    book("book_red", "#B8372B", "MATH IS PAIN", .22); book("book_blue", "#2C5AA0", "HISTORY OF NOOBS", .26); book("book_green", "#3B7D4F", "PYTHON 101", .18); book("book_yellow", "#C98A1B", "ART", .16)


def can(name, base, dark, word):
    im, d = canvas(768, 420, base); d.rectangle([0, 0, 768, 40], fill=dark); d.rectangle([0, 380, 768, 420], fill=dark); f = FONT(92)
    for k in (0, 1):
        x = 192 + 384 * k; d.polygon([(x - 150, 330), (x - 60, 90), (x + 150, 90), (x + 60, 330)], fill=dark); d.text((x, 210), word, font=f, fill="#FFFFFF", anchor="mm"); d.line([(x - 90, 275), (x + 90, 275)], fill="#FFD23F", width=9)
    a = np.linspace(0, 1, 41); prof = [(.165, 0), (.215, .06), (.215, .80), (.175, .88)]; L = [sheet(lambda u, v, p=p, q=q: np.stack([(p[0] + (q[0] - p[0]) * v) * np.sin(TAU * u), p[1] + (q[1] - p[1]) * v, (p[0] + (q[0] - p[0]) * v) * np.cos(TAU * u)], 1), 40, 1, img=lifted(im), two=False, vs=(0, i / 1.0 * 0 + (0, .06, .94)[i], 1, (.06, .94, 1)[i]), gloss=.7) for i, (p, q) in enumerate(zip(prof, prof[1:]))]
    top = cut(lathe([(0, .85), (.155, .85), (.17, .895), (.182, .895), (.182, .87), (0, .83)], r=.004), k=0); sv(name, *L, mesh(su(top, flatten(ell([0, .872, .03], [.05, .012, .07]), 1), k=0), 60, **CHROME))


def cans():
    can("can_green", "#24C35F", "#0E3B22", "NOOB"); can("can_pink", "#F0427C", "#4A1028", "ZOOM")


def key(P, N, C, I, x0, x1, z0, z1, y0, y1, b, col):
    """A chamfered keycap."""
    k = len(P); q = [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0), (x0 + b, y1, z1 - b), (x1 - b, y1, z1 - b), (x1 - b, y1, z0 + b), (x0 + b, y1, z0 + b)]; F = [((0, 1, 5, 4), (0, .5, .87)), ((1, 2, 6, 5), (.87, .5, 0)), ((2, 3, 7, 6), (0, .5, -.87)), ((3, 0, 4, 7), (-.87, .5, 0)), ((4, 5, 6, 7), (0, 1, 0))]
    for f, n in F:
        m = len(P); P += [q[i] for i in f]; N += [n] * 4; C += [rgb(col) * (.72 if n[1] < 1 else 1)] * 4; I += [m, m + 1, m + 2, m, m + 2, m + 3]


KEYS = []


def layout():
    """[(label, x0, x1, z0, z1)] of the keyboard, as seen by the one who types (his left hand on the low x... the hinge at z 0)."""
    rows = [("ESC F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 DEL".split(), .10), ("` 1 2 3 4 5 6 7 8 9 0 - = <-".split(), .16), ("TAB Q W E R T Y U I O P [ ] \\".split(), .16), ("CAPS A S D F G H J K L ; ' ENTER".split(), .16), ("SHIFT Z X C V B N M , . / SHIFT".split(), .16), ("CTRL FN WIN ALT _ ALT < v ^ >".split(), .16)]; wide = {"<-": 1.5, "TAB": 1.4, "CAPS": 1.7, "ENTER": 1.9, "SHIFT": 2.2, "_": 5.2, "CTRL": 1.3, "\\": 1.2}; z, L = .15, []
    for r, h in rows:
        w = [wide.get(k, 1.0) for k in r]; u = 2.36 / sum(w); x = -1.18
        for k, v in zip(r, w):
            L.append((k, x + .012, x + v * u - .012, z + .010, z + h - .010)); x += v * u
        z += h + .008
    return L


def laptop():                                                                # the keyboard half: 2.7 wide x 1.75 deep; he sits on the +z side
    L = layout(); deck = cut(box([0, .055, .875], [1.36, .055, .885], .05), box([0, .115, .62], [1.20, .02, .495], .012), box([0, .115, 1.43], [.44, .009, .25], .008), k=.006); parts = [mesh(deck, 120, "#A7ADB6", ao=.15, gloss=.35), slab([-1.2, .085, .13], [1.2, .094, 1.11], "#15171C"), mesh(box([0, .106, 1.43], [.425, .004, .235], .003), 60, "#959BA5", ao=0, gloss=.4)]
    P, N, C, I = [], [], [], []; [key(P, N, C, I, a, b, c, d, .094, .130, .012, "#3A3E48" if len(k) < 2 or k == "_" else "#30343D") for k, a, b, c, d in L]; parts.append(surf(P, N, np.zeros((len(P), 2)), I, A(C), gloss=.15))
    im = Image.new("RGB", (1200, 512), "#000000"); d = ImageDraw.Draw(im); X = lambda x: (x + 1.2) / 2.4 * 1200; Z = lambda z: (z - .13) / .98 * 490; P, N, UV, I = [], [], [], []
    for k, a, b, c, e in L:                                                  # the letters, lit from below, each on its own cap
        d.text((X((a + b) / 2), Z((c + e) / 2)), k if k != "_" else "", font=FONT(44 if len(k) == 1 else 17 if len(k) < 4 else 19), fill="#FFFFFF", anchor="mm")
    parts.append(mesh(cyl([0, .085, -.02], .05, 1.05, .02, axis=0), 60, "#4A4F58"))
    glyph = np.array(im.convert("L")) > 110; q = [];                         # letters as little lit dots would be coarse: cut them from the picture instead
    im2 = Image.new("RGB", im.size, "#3A3E48"); d2 = ImageDraw.Draw(im2)
    for k, a, b, c, e in L:
        d2.rectangle([X(a), Z(c), X(b), Z(e)], fill="#3A3E48" if len(k) < 2 else "#30343D"); d2.text((X((a + b) / 2), Z((c + e) / 2)), k if k != "_" else "", font=FONT(44 if len(k) == 1 else 17 if len(k) < 4 else 19), fill="#BFE3FF", anchor="mm"); m = len(P); y = .1306; g = .013
        P += [(a + g, y, e - g), (b - g, y, e - g), (b - g, y, c + g), (a + g, y, c + g)]; N += [(0, 1, 0)] * 4; UV += [(X(x) / 1200, Z(z) / 512) for x, z in ((a + g, e - g), (b - g, e - g), (b - g, c + g), (a + g, c + g))]; I += [m, m + 1, m + 2, m, m + 2, m + 3]
    parts.append(surf(P, N, UV, I, img=lifted(im2), gloss=.1)); st, d = canvas(128, 128, "#FFD23F"); d.line([(30, 52), (54, 52)], fill="#222222", width=9); d.line([(76, 52), (100, 52)], fill="#222222", width=9); d.line([(44, 86), (84, 84)], fill="#222222", width=8); s = lambda x, z, r, im: surf([[x - r, .1125, z + r], [x + r, .1125, z + r], [x + r, .1125, z - r], [x - r, .1125, z - r]], [[0, 1, 0]] * 4, [[0, 1], [1, 1], [1, 0], [0, 0]], [0, 1, 2, 0, 2, 3], img=lifted(im), gloss=.4); parts.append(s(.95, 1.46, .13, st)); sv("laptop", *parts)


def clock():                                                                 # a twin-bell alarm clock, 1.2 high, facing +z
    body = cyl([0, .55, 0], .46, .17, .05, axis=2); im, d = canvas(256, 256, "#FFFDF4"); d.ellipse([4, 4, 252, 252], outline="#22252B", width=5); f = FONT(30)
    for k in range(12):
        a = k * TAU / 12; d.text((128 + 96 * math.sin(a), 128 - 96 * math.cos(a)), str(k or 12), font=f, fill="#22252B", anchor="mm")
    d.line([(128, 128), (128, 128 + 56)], fill="#22252B", width=11); d.line([(128, 128), (128 - 22, 128 + 0)], fill="#22252B", width=11); d.line([(128, 128), (190, 70)], fill="#E2392F", width=5); r = .40; t = np.linspace(0, TAU, 37)[:-1]; P = [[0, .55, .178]] + [[r * math.sin(a), .55 + r * math.cos(a), .178] for a in t]; UV = [[.5, .5]] + [[.5 + .5 * math.sin(a), .5 - .5 * math.cos(a)] for a in t]; I = [i for k in range(36) for i in (0, 1 + (k + 1) % 36, 1 + k)]
    f_ = su(*[su(cap([s * .22, .20, 0], [s * .34, .02, 0], .05), k=0) for s in (-1, 1)], cap([0, .98, 0], [0, 1.10, 0], .03), cord([[-.2, 1.12, 0], [0, 1.30, 0], [.2, 1.12, 0]], .028, .01), k=.02); bell = su(*[move(both(ell([0, 0, 0], [.20, .19, .20]), lambda P: -P[:, 1], .02), [s * .24, 1.02, 0], R.from_euler("z", -s * .42)) for s in (-1, 1)], k=0); sv("clock", mesh(body, 60, "#E2483C", gloss=.6), surf(P, [[0, 0, 1]] * 37, UV, I, img=lifted(im), gloss=.3), mesh(f_, 56, **CHROME), mesh(bell, 50, "#8A6A22", metal=.6, gloss=.7))


def teddy():                                                                 # sits on y 0, facing +z, 2 high
    F, L = "#B07A45", "#E3BE8A"; b = su(ell([0, .62, 0], [.52, .56, .44]), ell([0, 1.42, .04], [.46, .42, .40]), *[ell([s * .36, 1.78, 0], [.17, .17, .10]) for s in (-1, 1)], *[cap([s * .42, .92, .08], [s * .62, .48, .30], .16, .15) for s in (-1, 1)], *[cap([s * .28, .22, .15], [s * .46, .20, .66], .20, .19) for s in (-1, 1)], ell([0, 1.30, .38], [.20, .16, .14]), k=.06); fur = lambda P: b(P) - .012 * noise(P * 16, 2)
    def paint(P, N):
        l = (np.linalg.norm((P - [0, .62, .42]) / [.32, .36, .2], axis=1) < 1) | (np.linalg.norm((P - [0, 1.30, .46]) / [.20, .16, .2], axis=1) < 1) | (np.minimum(*[np.linalg.norm(P - A([s * .36, 1.78, .1]), axis=1) for s in (-1, 1)]) < .11) | ((P[:, 2] > .76) & (P[:, 1] < .5)); return np.clip(blend(F, L, l * 1.0) * (1 + .12 * noise(P * 18, 4))[:, None], 0, 1)
    bow = su(*[ell([s * .15, 1.04, .42], [.14, .09, .05]) for s in (-1, 1)], ell([0, 1.04, .45], .055), k=.03); sv("teddy", mesh(fur, 78, paint), many([([s * .16, 1.50, .405], .047, None, "#1A1512") for s in (-1, 1)] + [([0, 1.38, .52], (.065, .045, .04), None, "#2A1C14")], 12, 8, gloss=.9), mesh(bow, 40, "#D8342B"))


# ------------------------------------------------------------------ gym
def hexa(r, x0, x1, e=.05):
    return prism([(r * math.cos(a), r * math.sin(a)) for a in (np.arange(6) + .5) * TAU / 6], x0, x1, e, axis=0)


def dumbbell():                                                              # rubber hex heads, a knurled steel grip
    H = lambda s: su(hexa(.60, *sorted((s * .58, s * 1.10)), .09), hexa(.46, *sorted((s * 1.02, s * 1.15)), .04), k=.03); g = lambda P: np.hypot(P[:, 1], P[:, 2]) - (.095 + .022 * np.cos(np.clip(P[:, 0] / .55, -1, 1) * PI / 2)) - .004 * np.sin(P[:, 0] * 110) * np.sin(np.arctan2(P[:, 1], P[:, 2]) * 22) * (np.abs(P[:, 0]) < .42); grip = lambda P: np.maximum(g(P), np.abs(P[:, 0]) - .62)
    im, d = canvas(256, 256, "#D8342B"); d.ellipse([10, 10, 246, 246], outline="#FFFFFF", width=9); d.text((128, 112), "100", font=FONT(84), fill="#FFFFFF", anchor="mm"); d.text((128, 184), "KG", font=FONT(46), fill="#FFFFFF", anchor="mm"); parts = [mesh(su(H(1), H(-1), k=0), 96, lambda P, N: np.clip(blend("#2B2D33", "#3A3D45", noise(P * 26, 2) * .5 + .3), 0, 1), gloss=.25, ao=.35), mesh(grip, 110, **CHROME)]; t = np.linspace(0, TAU, 33)[:-1]
    for s in (-1, 1):
        r, x = .33, s * 1.156; P = [[x, 0, 0]] + [[x, r * math.cos(a), -s * r * math.sin(a)] for a in t]; UV = [[.5, .5]] + [[.5 + .5 * math.sin(a), .5 - .5 * math.cos(a)] for a in t]; parts.append(surf(P, [[s, 0, 0]] * 33, UV, [i for k in range(32) for i in (0, 1 + (k + 1) % 32, 1 + k)], img=lifted(im), gloss=.4))
    sv("dumbbell", *parts)


def kettlebell():
    f = su(both(ell([0, .52, 0], .55), lambda P: -P[:, 1] + .02, .05), cord([[-.24, .92, 0], [-.36, 1.22, 0], [-.22, 1.42, 0], [.22, 1.42, 0], [.36, 1.22, 0], [.24, .92, 0]], [.11, .095, .09, .09, .095, .11], .02), k=.06); sv("kettlebell", mesh(f, 66, lambda P, N: blend(blend("#2A2C32", "#2F78C4", (P[:, 1] < .92) & (np.abs(P[:, 1] - .52) < .17)), "#FFFFFF", (np.abs(P[:, 1] - .52) < .19) & (np.abs(P[:, 1] - .52) > .165)), gloss=.35))


def weight():                                                                # a plate standing up, facing +z, radius 1, y 0 at its centre
    f = cut(su(torus([0, 0, 0], .90, .10, 2), cyl([0, 0, 0], .92, .055, .02, axis=2), cyl([0, 0, 0], .24, .12, .03, axis=2), k=.05), cyl([0, 0, 0], .10, 1, .01, axis=2), *[move(box([.56, 0, 0], [.16, .10, 1], .08), rot=R.from_euler("z", a)) for a in np.arange(3) * TAU / 3 + .5], k=.02); sv("weight", mesh(f, 84, lambda P, N: blend("#26282D", "#D8342B", (np.abs(np.hypot(P[:, 0], P[:, 1]) - .90) < .045) * 1.0), gloss=.3))


def punchbag():                                                              # hangs from y 0; the bag from -3 to -7.2
    bag = cyl([0, -5.1, 0], .88, 2.1, .22); f = lambda P: bag(P) - .035 * np.exp(-((np.abs(P[:, 1] + 5.1) - .72) / .035) ** 2) - .02 * fbm(P * 1.6, 3, 2); c = lambda P, N: blend(blend("#A92C22", "#C43D30", fbm(P * 2.4, 5, 3) + .4), "#F1EDE4", ((np.abs(P[:, 1] + 5.1) < .52) & (np.abs(P[:, 1] + 5.1) > .44)) * 1.0); S = []
    for k in range(4):
        a = k * TAU / 4 + .4; x, z = math.cos(a), math.sin(a); S.append(ribbon([[.90 * x, -3.45, .90 * z], [.86 * x, -3.0, .86 * z], [.10 * x, -2.1, .10 * z]], [[x, 0, z], [x, .4, z], [x, .8, z]], .16, .05, "#1E1F24", n=4))
    links = su(*[torus([0, -.12 - .21 * i, 0], .085, .028, 0 if i % 2 else 2) for i in range(10)], k=0); sv("punchbag", mesh(f, 90, c, gloss=.45), merge(*S), mesh(links, 90, **CHROME))


def ball():
    f = lambda P: np.linalg.norm(P - [0, 1.3, 0], axis=1) - 1.3 - .018 * np.cos(np.clip((P[:, 1] - 1.3) / 1.3, -1, 1) * 38) * (np.abs(P[:, 1] - 1.3) < 1.05); sv("ball", mesh(f, 78, lambda P, N: blend("#6C5BD6", "#8576EA", N[:, 1] * .5 + .4), gloss=.6))


def bottle():
    P = bottle_part([0, 0, 0], .2, .95, .10, "#39A9E8", "#20242B", "#EAF6FF"); sv("bottle", *P)


# ------------------------------------------------------------------ rooms
def pillow():                                                                # 1.7 x .5 x 2.7 with the dent of a head, lying on y 0
    f = lambda P: (np.abs(P[:, 1] - .24 + .13 * np.exp(-(P[:, 0] / .5) ** 2 - ((P[:, 2] - .3) / .7) ** 2)) - .25 * np.clip(1 - np.abs(P[:, 0] / .88) ** 3.2, 0, 1) ** .55 * np.clip(1 - np.abs(P[:, 2] / 1.38) ** 4, 0, 1) ** .55) * .55; g = lambda P: np.maximum(f(P), np.maximum(np.abs(P[:, 0]) - .87, np.abs(P[:, 2]) - 1.37)) - .02 - .012 * fbm(P * [2.2, 1, 2.2], 4, 2); im = None
    sv("pillow", mesh(g, 84, lambda P, N: blend("#FFFEFA", "#CFDDEE", (np.abs((P[:, 2] * 3.2) % 1 - .5) < .12) * .8), ao=.35))


def drapes():
    for n, s in (("drape_l", 1), ("drape_r", -1)):                           # hangs from y 0 to -4.6; gathered by a tie toward its outer side (x = 0), 2.1 wide at the top
        def f(u, v, s=s):
            y = 1 - v; tie = np.exp(-((y - .62) / .17) ** 2); w = 2.1 * (1 - .60 * tie * (1 if True else 0) - .10 * y); w = np.where(y > .62, np.maximum(w, 2.1 * (.40 + .42 * np.clip((y - .62) / .38, 0, 1))), w); return np.stack([s * u * w, -4.6 * y, (.13 + .05 * np.sin(u * 9)) * np.sin(u * TAU * 7.5 + 1.2 * np.sin(y * 3)) * (1 - .35 * tie)], 1)
        m = sheet(f, 130, 34, two=True); t = m.P[:, 2]; m.C = np.clip(blend("#EADFC4", "#F8F1DF", smooth(t, -.15, .15)) if s > 0 else blend("#EADFC4", "#F8F1DF", smooth(t, -.15, .15)), 0, 1)
        if s < 0:
            m.N = -m.N if (np.sum(np.cross(m.P[m.I[1]] - m.P[m.I[0]], m.P[m.I[2]] - m.P[m.I[0]]) * m.N[m.I[0]]) < 0) else m.N
        m.look = {"two": True}; band = ribbon([[s * x, -2.86 - .12 * math.sin(x * 3), z] for x, z in ((-.05, -.05), (.1, .22), (.45, .25), (.82, .20), (.92, -.05))], [[-.8 * s, 0, .4], [-.3 * s, 0, 1], [0, 0, 1], [.4 * s, 0, 1], [s, 0, 0]], .22, .05, "#C9A86B", n=5); rings = su(*[torus([s * (.12 + .3 * k), .10, 0], .12, .025, 0) for k in range(7)], k=0); sv(n, m, band, mesh(rings, 90, "#8A6A3A", gloss=.5))


def fairy():                                                                 # a sagging string of warm bulbs, 6 long, y 0 at its ends
    p = [[-3 + 6 * k / 48, -.32 * abs(math.sin(k / 48 * PI * 3)) - .02, 0] for k in range(49)]; B = [(A(p[k]) + [0, -.13, .02], (.065, .10, .065), None, "#FFFFFF") for k in range(1, 49, 3)]; C = [(A(p[k]) + [0, -.03, .01], (.035, .05, .035), None, "#3B3A36") for k in range(1, 49, 3)]; sv("fairy", many(B, 10, 7, glow="#FFD27A"), many(C, 7, 4), ribbon(p, [[0, 0, 1]] * 49, .025, .025, "#3B3A36", n=2))


def globe():
    q = lambda P: fbm(P * 1.9 + 3, 12, 4); s = ell([0, 1.0, 0], .62); arc = cord([[.70 * math.sin(a) * .98, 1.0 + .70 * math.cos(a), 0] for a in np.linspace(.35, PI + .35, 8)], .035, .01); sv("globe", mesh(s, 70, lambda P, N: blend(blend("#2F7FC4", "#4FA0DA", q(P * 2) + .4), blend("#5BA34A", "#C9B26A", fbm(P * 4, 3, 2) + .4), smooth(q(P), .04, .09)), gloss=.4, ao=.1), mesh(su(arc, cyl([0, .10, 0], .42, .05, .04), cap([0, .1, 0], [0, .33, 0], .05), k=.05), 60, "#8A5A2E", gloss=.4))


if __name__ == "__main__":
    run(toothbrush, foam, newspaper, backpack, headband, sink, shower, toilet, tub, towel, curtain, toiletries, bottles, plant_a, plant_b, flowers, books, cans, laptop, clock, teddy, dumbbell, kettlebell, weight, punchbag, ball, bottle, pillow, drapes, fairy, globe)
