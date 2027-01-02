"""Textures of the night street and the rooms of sets/night_out.py (assets/textures/night/): python3 tools/make_night_textures.py && python3 tools/make_orm.py night
rooms       4 x 2 lit rooms behind windows (curtains, lamps, shelves, a TV, a plant)
blade_*     signs that stick out from the walls, seen from down the street; sign_* boards over the shops
tile, floortile, quilt, wallpaper, parquet   with normal maps
cup, liftad, liftbtn, labels, painting   small printed things"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import tools.make_medieval_textures as M
from tools.make_city_textures import shop
from tools.make_medieval_textures import N, hexc, noise, ramp, save, sdf_blocks

M.OUT = os.path.join(ROOT, "assets/textures/night"); os.makedirs(M.OUT, exist_ok=True)
put = lambda im, n: im.convert("RGB").save(f"{M.OUT}/{n}.jpg", quality=92)
mix = lambda a, b, k: tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def rooms():
    S = 512; im = Image.new("RGB", (4 * S, 2 * S)); R = random.Random(5)
    for i in range(8):
        wall = ((255, 205, 132), (255, 190, 110), (250, 214, 160), (160, 190, 255), (255, 200, 124), (255, 180, 104), (238, 205, 160), (255, 214, 150))[i]
        t = Image.new("RGB", (S, S)); px = np.zeros((S, S, 3)); yy, xx = np.mgrid[0:S, 0:S] / S
        lx, ly = ((.5, .2), (.3, .3), (.7, .2), (.5, .6), (.5, .15), (.72, .32), (.4, .2), (.5, .2))[i]
        g = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / .22)[..., None]; px = np.array(wall) * (.36 + .70 * g); t = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(t)
        dk = lambda k: mix((0, 0, 0), wall, k)
        d.rectangle([0, .86 * S, S, S], fill=dk(.25))
        if i in (0, 4):                                            # bookshelf
            d.rectangle([.10 * S, .36 * S, .5 * S, .9 * S], fill=dk(.22))
            for r in range(3):
                x = .13 * S
                while x < .46 * S:
                    w = R.uniform(8, 20); d.rectangle([x, (.40 + .17 * r + R.uniform(0, .03)) * S, x + w, (.52 + .17 * r) * S], fill=R.choice(((150, 60, 50), (70, 100, 130), (190, 150, 80), (90, 120, 80), (200, 190, 170)))); x += w + 2
        if i in (1, 5):                                            # a standing lamp and a picture
            d.line([(lx * S, ly * S), (lx * S, .88 * S)], fill=dk(.2), width=8); d.polygon([((lx - .08) * S, (ly + .06) * S), ((lx + .08) * S, (ly + .06) * S), ((lx + .05) * S, (ly - .07) * S), ((lx - .05) * S, (ly - .07) * S)], fill=(255, 250, 225)); q = .62 if i == 1 else .16; d.rectangle([q * S, .28 * S, (q + .24) * S, .5 * S], fill=dk(.25)); d.rectangle([(q + .02) * S, .3 * S, (q + .22) * S, .48 * S], fill=(120, 150, 150))
        if i in (2, 6):                                            # kitchen: cupboards, pendant
            d.rectangle([0, .30 * S, S, .46 * S], fill=dk(.5)); [d.line([(k * S / 5, .30 * S), (k * S / 5, .46 * S)], fill=dk(.3), width=5) for k in range(1, 5)]; d.rectangle([0, .68 * S, S, .9 * S], fill=dk(.42)); d.line([(lx * S, 0), (lx * S, .14 * S)], fill=dk(.2), width=5); d.pieslice([(lx - .1) * S, .1 * S, (lx + .1) * S, .3 * S], 180, 360, fill=(255, 246, 215))
        if i == 3:                                                 # a TV in the dark
            d.rectangle([.24 * S, .5 * S, .76 * S, .8 * S], fill=(20, 24, 34)); d.rectangle([.26 * S, .52 * S, .74 * S, .78 * S], fill=(190, 220, 255)); d.rectangle([.26 * S, .68 * S, .74 * S, .78 * S], fill=(120, 180, 150))
        if i in (0, 3, 7):                                         # a plant
            x = .78 * S; d.polygon([(x - 34, .74 * S), (x + 34, .74 * S), (x + 26, .88 * S), (x - 26, .88 * S)], fill=dk(.45))
            for k in range(9):
                a = -1.2 + .3 * k; d.line([(x, .74 * S), (x + 110 * math.sin(a), .74 * S - 130 * math.cos(a))], fill=(60, 90, 50), width=13)
        t = t.filter(ImageFilter.GaussianBlur(3.2)); d = ImageDraw.Draw(t)
        if i != 2:                                                 # curtains
            c = ((214, 96, 70), (236, 220, 190), (236, 220, 190), (70, 84, 130), (120, 140, 96), (232, 214, 180), (196, 120, 90), (240, 226, 200))[i]; w = (.20, .28, 0, .22, .18, .24, .3, .22)[i]
            for s in (0, 1):
                for k in range(int(w * S)):
                    q = .62 + .30 * math.sin(k * .17) + .1 * math.sin(k * .41); x = k if s == 0 else S - 1 - k; d.line([(x, 0), (x, S)], fill=tuple(int(v * q) for v in c))
        d.rectangle([0, 0, S, .035 * S], fill=dk(.3)); im.paste(t, ((i % 4) * S, (i // 4) * S))
    put(im, "rooms")


def blade(name, lines, bg, fg, font, px, icon=None, rim=None, w=400):
    W, H = 320, 960; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); d.rounded_rectangle([14, 14, W - 15, H - 15], 40, outline=rim or fg, width=12); f = shop(font, px, w)
    y = 330 if icon else 60; step = (H - y - 60) / len(lines)
    for k, s in enumerate(lines):
        d.text((W / 2, y + step * (k + .5)), s, font=f, fill=fg, anchor="mm")
    if icon: icon(d, W / 2, 180)
    put(im, "blade_" + name)


def cup(d, x, y):
    d.polygon([(x - 62, y - 62), (x + 62, y - 62), (x + 46, y + 100), (x - 46, y + 100)], fill="#E8C49A", outline="#FFFFFF", width=8); d.pieslice([x - 66, y - 116, x + 66, y - 10], 180, 360, fill="#FFFFFF"); d.line([(x + 6, y - 60), (x + 34, y - 140)], fill="#FF6F91", width=16)
    for a, b in ((-26, 74), (4, 82), (30, 70), (-12, 52), (18, 48)): d.ellipse([x + a - 11, y + b - 11, x + a + 11, y + b + 11], fill="#3A2116")


def bowl(d, x, y):
    d.pieslice([x - 100, y - 90, x + 100, y + 110], 0, 180, fill="#FFF3DA"); d.ellipse([x - 100, y - 10, x + 100, y + 30], fill="#F2B04A")
    for k in range(3): d.arc([x - 50 + 36 * k, y - 120, x - 20 + 36 * k, y - 20], 90, 270, fill="#FFF3DA", width=9)
    d.line([(x - 20, y), (x + 110, y - 90)], fill="#7A3B22", width=11); d.line([(x + 6, y), (x + 128, y - 74)], fill="#7A3B22", width=11)


def note(d, x, y):
    d.line([(x - 40, y + 60), (x - 40, y - 80), (x + 60, y - 100), (x + 60, y + 40)], fill="#FFFFFF", width=16, joint="curve"); d.ellipse([x - 92, y + 36, x - 30, y + 84], fill="#FFFFFF"); d.ellipse([x + 8, y + 16, x + 70, y + 64], fill="#FFFFFF")


def signs():
    blade("boba", list("BOBA"), "#3A1F5C", "#FFD9EC", "fredoka", 170, cup, "#FF9CC4", 700); blade("ramen", list("RAMEN"), "#B3201C", "#FFF3DA", "luckiest-guy", 130, bowl, "#FFD25E")
    blade("sing", list("SING"), "#122B6B", "#7FE6FF", "righteous", 160, note, "#7FE6FF"); blade("open", ["24", "H"], "#0F3B30", "#8DFFC2", "oswald", 250, None, "#8DFFC2", 700); blade("hotel", list("HOTEL"), "#1B1B22", "#FFCF70", "playfair-display", 170, None, "#FFCF70", 700)
    for n, s, bg, fg, f, px, w in (("boba", "moon boba", "#4A2A72", "#FFE3F1", "fredoka", 190, 700), ("ramen", "RAMEN HOUSE", "#C22A22", "#FFF1CF", "luckiest-guy", 165, 400), ("mart", "NIGHT MART 24", "#0E6B4F", "#FFFFFF", "righteous", 165, 400)):
        im = Image.new("RGB", (1600, 256), bg); d = ImageDraw.Draw(im); d.text((800 if n != "boba" else 860, 128), s, font=shop(f, px, w), fill=fg, anchor="mm")
        if n == "boba": d.ellipse([190, 40, 366, 216], fill="#FFE9A8"); d.ellipse([236, 22, 400, 186], fill=bg)
        put(im, "sign_" + n)


def tiles():
    k = N // 4; h, i = sdf_blocks([(x * k, y * k, (x + 1) * k, (y + 1) * k) for x in range(4) for y in range(4)], gap=2, round_=5); rng = np.random.default_rng(2)
    z = .8 + rng.uniform(-.06, .06, 18)[i] + .03 * noise(beta=2, seed=3); c = ramp(z, ["#DDE3E4", "#EEF2F2", "#FAFCFC"]); m = np.clip(h / .25, 0, 1)[..., None]
    save("tile", c * m + hexc("#A9B2B4") * (1 - m), np.clip(h * 1.6, 0, 1), 1.6)
    k = N // 2; h, i = sdf_blocks([(x * k, y * k, (x + 1) * k, (y + 1) * k) for x in range(2) for y in range(2)], gap=2, round_=4); z = .5 + .3 * noise(beta=1.9, seed=8) + rng.uniform(-.1, .1, 6)[i]; m = np.clip(h / .25, 0, 1)[..., None]
    save("floortile", ramp(z, ["#8E9AA0", "#A9B3B7", "#C2CACC"]) * m + hexc("#6F787B") * (1 - m), np.clip(h * 1.6, 0, 1), 1.4)


def quilt():                                                       # a quilted cover: diamonds, each a small cushion, little stars printed on it
    yy, xx = np.mgrid[0:N, 0:N] / N; a, b = (xx + yy) * 2, (xx - yy) * 2; h = np.sqrt(np.abs(np.sin(np.pi * a) * np.sin(np.pi * b)))
    c = np.ones((N, N, 3)) * hexc("#FFFFFF") * (.86 + .14 * h)[..., None] + 3 * noise(beta=.5, lo=30, seed=5)[..., None]
    save("quilt", c, .9 * h + .05 * noise(beta=.7, lo=18, seed=6), 2.4)


def wallpaper():                                                   # faint stripes and leaves
    im = Image.new("RGB", (N, N), "#E9D9B8"); d = ImageDraw.Draw(im)
    for k in range(4): d.rectangle([k * 128, 0, k * 128 + 63, N], fill="#E3D1AC")
    for k in range(4):
        for j in range(4):
            x, y = k * 128 + 96, j * 128 + (64 if k % 2 else 0) + 30
            for s in (-1, 1): d.ellipse([x + s * 11 - 9, y - 16, x + s * 11 + 9, y + 12], fill="#CDB98C")
            d.line([(x, y - 22), (x, y + 30)], fill="#CDB98C", width=3)
    save("wallpaper", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), float) + 3 * noise(beta=.8, lo=20, seed=9)[..., None], noise(beta=.9, lo=20, seed=10), .5)


def small():
    im = Image.new("RGB", (1024, 512), "#F7E9F2"); d = ImageDraw.Draw(im)   # the cup's printed sleeve, once round
    for k in range(2): cx = 256 + 512 * k; d.ellipse([cx - 120, 90, cx + 120, 330], fill="#4A2A72"); d.ellipse([cx - 60, 120, cx + 60, 240], fill="#FFE9A8"); d.ellipse([cx - 30, 108, cx + 84, 222], fill="#4A2A72"); d.text((cx, 285), "moon", font=shop("fredoka", 52, 700), fill="#FFE3F1", anchor="mm"); d.text((cx, 400), "boba", font=shop("fredoka", 78, 700), fill="#4A2A72", anchor="mm")
    put(im, "cup")
    im = Image.new("RGB", (512, 720), "#15345F"); d = ImageDraw.Draw(im)    # a poster in the lift
    for k in range(40): d.line([(256, 400), (256 + 900 * math.cos(k * .157), 400 + 900 * math.sin(k * .157))], fill="#1B4378", width=30)
    d.ellipse([126, 250, 386, 510], fill="#FFD25E"); [d.ellipse([x - 15, 340, x + 15, 385], fill="#2A1C10") for x in (210, 302)]; d.arc([190, 360, 322, 460], 15, 165, fill="#2A1C10", width=13)
    d.text((256, 130), "SMILE!", font=shop("luckiest-guy", 130), fill="#FFFFFF", anchor="mm"); d.text((256, 612), "you are on camera", font=shop("fredoka", 46, 700), fill="#FFD25E", anchor="mm"); d.rectangle([10, 10, 501, 709], outline="#FFFFFF", width=8); put(im, "liftad")
    im = Image.new("RGB", (256, 128), "#0A0A0C"); d = ImageDraw.Draw(im); d.polygon([(40, 80), (90, 80), (65, 36)], fill="#FF6A2B"); d.text((165, 66), "7", font=shop("oswald", 100, 700), fill="#FF6A2B", anchor="mm"); put(im, "liftdisp")
    im = Image.new("RGB", (768, 512), "#BFD8D2"); d = ImageDraw.Draw(im)    # the picture over the bed: hills, a moon, a small house
    for y in range(512): d.line([(0, y), (768, y)], fill=mix((54, 74, 120), (240, 190, 150), min(1, y / 330)))
    d.ellipse([520, 60, 620, 160], fill="#FFF3CE")
    for c, y0, a, p in (("#5E7F8E", 280, 50, .9), ("#45685F", 340, 46, 2.1), ("#2F4E40", 410, 34, .3)): d.polygon([(0, 512)] + [(x, y0 + a * math.sin(x / 120 + p)) for x in range(0, 769, 8)] + [(768, 512)], fill=c)
    d.rectangle([180, 330, 250, 390], fill="#E9DCC0"); d.polygon([(168, 332), (262, 332), (215, 288)], fill="#A8452F"); d.rectangle([206, 352, 224, 374], fill="#FFD25E"); put(im.filter(ImageFilter.GaussianBlur(1)), "painting")


if __name__ == "__main__":
    for f in (rooms, signs, tiles, quilt, wallpaper, small): f(); print(f.__name__)
