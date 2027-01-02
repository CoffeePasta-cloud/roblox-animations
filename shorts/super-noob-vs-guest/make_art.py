"""Posters, billboard, cereal box, news graphics and phone pictures (PIL, from the green-card stills of scenes/s00_pics.py and stills of the scenes). .venv/bin/python make_art.py -> art/"""
import os, sys, io, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); A = f"{HERE}/art"; os.makedirs(A, exist_ok=True)


def font(name, px, w=400):
    from fontTools.ttLib import TTFont
    f = TTFont(f"{ROOT}/node_modules/@fontsource/{name}/files/{name}-latin-{w}-normal.woff2"); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b, px)


def cut(t):
    """a still without its green card"""
    im = np.asarray(Image.open(f"{HERE}/scenes/s00_pics/build/still_{t}.jpg").convert("RGB")).astype(float); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    k = np.clip((g - np.maximum(r, b) - 18) / 50, 0, 1); im[..., 1] = np.minimum(g, np.maximum(r, b) + 6)
    from scipy.ndimage import label
    L, n = label(k < .6); big = 1 + np.argmax([(L == i + 1).sum() for i in range(n)]); k[(L > 0) & (L != big)] = 1          # only the figure itself
    o = Image.fromarray(np.dstack([im, 255 * (1 - k)]).astype("uint8"), "RGBA"); ys, xs = np.nonzero(L == big)          # cropped to the figure, not to specks of the card
    return o.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def rays(w, h, a, b, c=(.5, .55), n=18):
    y, x = np.mgrid[0:h, 0:w]; t = np.arctan2(y - h * c[1], x - w * c[0]); k = ((t / math.pi * n / 2) % 1 < .5)[..., None]
    f = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)])
    return Image.fromarray(np.where(k, f(a), f(b)).astype("uint8"), "RGB").convert("RGBA")


def fit(im, w=None, h=None):
    k = w / im.width if w else h / im.height; return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def text(im, xy, s, f, fill, stroke=0, sf="#000", anchor="mm", rot=0):
    l = Image.new("RGBA", im.size); ImageDraw.Draw(l).text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor, align="center")
    if rot: l = l.rotate(rot, Image.BICUBIC, center=xy)
    im.alpha_composite(l)


def paste(im, q, cx, y, bottom=False):
    l = Image.new("RGBA", im.size); l.paste(q, (int(cx - q.width / 2), int(y - q.height if bottom else y)), q); im.alpha_composite(l)


def flat():
    hero, face, ok, fly, beam, gran = (cut(t) for t in (.5, 1.5, 2.5, 3.5, 4.5, 5.5))
    for n, q in (("cut_hero", hero), ("cut_face", face), ("cut_ok", ok), ("cut_fly", fly), ("cut_granny", gran)): q.save(f"{A}/{n}.png")
    # three posters, 2:3
    P = rays(800, 1200, "#2C6BE0", "#3F82F2"); paste(P, fit(hero, h=930), 400, 1210, True); ImageDraw.Draw(P).rectangle([0, 1010, 800, 1200], fill="#F5BE3A"); text(P, (400, 120), "SUPER GUEST", font("luckiest-guy", 118), "#FFF", 12, "#14234A"); text(P, (400, 1108), "OUR HERO", font("luckiest-guy", 130), "#14234A"); P.convert("RGB").save(f"{A}/poster1.jpg", quality=92)
    P = rays(800, 1200, "#D8372E", "#E5564A"); paste(P, fit(face, w=880), 400, 1020, True); ImageDraw.Draw(P).rectangle([0, 1000, 800, 1200], fill="#FFF6E0"); text(P, (400, 105), "HE SEES YOU", font("bangers", 150), "#FFF", 10, "#5B120E"); text(P, (400, 1100), "and he's proud of you!", font("lobster", 78), "#D8372E"); P.convert("RGB").save(f"{A}/poster2.jpg", quality=92)
    P = rays(800, 1200, "#F5BE3A", "#F8CF62"); f_ = fit(fly.rotate(-14, Image.BICUBIC, expand=True), w=900); paste(P, f_, 420, 610 - f_.height / 2); text(P, (400, 170), "THANK YOU,", font("titan-one", 104), "#14234A"); text(P, (400, 1040), "SUPER GUEST!", font("titan-one", 96), "#D8372E", 6, "#FFF"); P.convert("RGB").save(f"{A}/poster3.jpg", quality=92)
    # billboard 2:1
    P = rays(2000, 1000, "#2C6BE0", "#3F82F2", (.3, .6), 26); paste(P, fit(face, w=980), 560, 1010, True); text(P, (1440, 330), "SUPER\nGUEST", font("luckiest-guy", 250), "#FFF", 18, "#14234A"); text(P, (1440, 770), "Always looking\nout for you", font("pacifico", 112), "#FFE08A", 6, "#14234A"); P.convert("RGB").save(f"{A}/billboard.jpg", quality=92)
    # cereal box 5:7, front and back
    bowl = lambda im, y: (ImageDraw.Draw(im).ellipse([60, y, 740, y + 330], fill="#FFFFFF"), ImageDraw.Draw(im).ellipse([90, y + 14, 710, y + 200], fill="#F4E9CF"), [ImageDraw.Draw(im).ellipse([x - 24, yy - 17, x + 24, yy + 17], fill="#F0A03C", outline="#B9691E", width=6) for x, yy in [(140 + 46 * i + 20 * (j % 2), y + 58 + 30 * j) for j in range(4) for i in range(12)]])
    P = rays(800, 1120, "#F5A623", "#F8BC4C"); paste(P, fit(hero, h=600), 400, 810, True); bowl(P, 800); text(P, (400, 130), "GUEST-O's", font("luckiest-guy", 150), "#FFF", 14, "#B5281F", rot=5); text(P, (400, 1052), "HERO CRUNCH", font("bangers", 84), "#14234A"); P.convert("RGB").save(f"{A}/cereal_front.jpg", quality=92)
    P = rays(800, 1120, "#2C6BE0", "#3F82F2"); paste(P, fit(face, w=820), 400, 1125, True); text(P, (400, 105), "STILL ME!", font("luckiest-guy", 130), "#FFF", 12, "#14234A", rot=-4); text(P, (400, 215), "(hi from the back)", font("patrick-hand", 50) if 0 else ImageFont.truetype(f"{ROOT}/assets/fonts/PatrickHand.ttf", 56), "#FFE08A"); P.convert("RGB").save(f"{A}/cereal_back.jpg", quality=92)
    # news: lower thirds (transparent) and the studio's picture of the missing grandma
    def lower(name, tag, line, c="#C8222B"):
        im = Image.new("RGBA", (1920, 1080)); d = ImageDraw.Draw(im)
        d.rectangle([90, 752, 420, 807], fill=c); d.text((255, 780), tag, font=font("montserrat", 34, 900), fill="#FFF", anchor="mm"); d.rectangle([90, 807, 1830, 902], fill=(250, 250, 250, 245)); d.text((120, 854), line, font=font("montserrat", 50, 900), fill="#1B2130", anchor="lm")
        d.rectangle([90, 902, 1830, 912], fill=c); d.rounded_rectangle([1560, 60, 1840, 135], 10, fill=c); d.text((1700, 98), "CITY 6 NEWS", font=font("montserrat", 32, 900), fill="#FFF", anchor="mm"); d.ellipse([104, 78, 128, 102], fill="#E8242E"); d.text((140, 90), "LIVE", font=font("montserrat", 34, 900), fill="#FFF", anchor="lm", stroke_width=2, stroke_fill="#222")
        im.save(f"{A}/{name}.png")
    lower("lt_rock", "BREAKING", "GIANT ROCK FALLS ON THE CITY"); lower("lt_hero", "OUR HERO", "SUPER GUEST SAVES EVERYBODY. AGAIN.", "#2C6BE0"); lower("lt_cat", "GOOD NEWS", "SUPER GUEST SAVES CAT", "#2C6BE0"); lower("lt_park", "BAD NEWS", "MAN WITH TABLECLOTH DESTROYS PARK"); lower("lt_miss", "MISSING", "ONE GRANDMA")
    P = Image.new("RGBA", (1600, 900), "#F3EFE4"); paste(P, fit(gran, h=640), 800, 900, True); ImageDraw.Draw(P).rectangle([0, 0, 1600, 170], fill="#C8222B"); text(P, (800, 90), "HAVE YOU SEEN HER?", font("montserrat", 96, 900), "#FFF"); P.convert("RGB").save(f"{A}/miss.jpg", quality=92)
    # the ones that are part of a model go to the city's textures
    for n in ("poster1", "poster2", "poster3", "billboard", "cereal_front", "cereal_back"):
        q = Image.open(f"{A}/{n}.jpg"); q.thumbnail((1400, 1400)); q.save(f"{ROOT}/assets/textures/city/{n}.jpg", quality=90)
    # cracks in a mirror
    R = random.Random(4); P = Image.new("RGBA", (700, 1400)); d = ImageDraw.Draw(P); c = (360, 560)
    for i in range(15):
        a, x, y = i * 2 * math.pi / 15 + R.uniform(-.15, .15), *c; pts = [(x, y)]
        for j in range(R.randint(5, 9)): a += R.uniform(-.28, .28); x += math.cos(a) * R.uniform(50, 120); y += math.sin(a) * R.uniform(50, 120); pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 235), width=5); d.line([(u + 4, v + 4) for u, v in pts], fill=(70, 90, 110, 170), width=3)
    for r in (70, 150, 260):
        pts = [(c[0] + r * R.uniform(.8, 1.2) * math.cos(t), c[1] + r * R.uniform(.8, 1.2) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16)]
        for a, b in zip(pts, pts[1:]):
            if R.random() < .7: d.line([a, b], fill=(255, 255, 255, 220), width=4)
    P.save(f"{A}/mirror_crack.png")
    # title cards
    def card(name, lines, bg="#000"):
        im = Image.new("RGBA", (1920, 1080), bg)
        for xy, s, f, c, st, sc, rot in lines: text(im, xy, s, f, c, st, sc, rot=rot)
        im.convert("RGB").save(f"{A}/{name}.png")
    card("title", [((960, 330), "SUPER NOOB", font("luckiest-guy", 230), "#F5CD30", 14, "#B5281F", 3), ((960, 545), "VS", font("luckiest-guy", 130), "#FFF", 0, "#000", 0), ((960, 760), "SUPER GUEST", font("luckiest-guy", 230), "#FFF", 14, "#1F5FE0", -3)])
    card("week", [((960, 540), "ONE WEEK EARLIER", font("luckiest-guy", 120), "#FFF", 0, "#000", 0)]); card("nextday", [((960, 540), "THE NEXT DAY", font("luckiest-guy", 120), "#FFF", 0, "#000", 0)])


if __name__ == "__main__":
    flat()
