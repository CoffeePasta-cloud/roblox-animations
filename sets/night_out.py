"""Four small places for a couple's evening (shorts/dont-laugh): each function returns (props, A), A["light"] goes on the first shot there, A["lights"] into the script.

street(ox)   a pavement at night, road, trees and lit buildings behind (camera looks along -z); hedge with fairy lights from ox+40 on. The caller adds the pole.
lift(ox)     a wood-panelled elevator without its front wall, back wall at z -3
bathroom(ox) a white tiled bathroom seen through its doorway: door frame at z -1.6, opening x -2.2..2.9
bedroom(ox)  a double bed (mattress top y BED_Y, headboard at -x) in a warm dim room, back wall at z -5.2"""
import math
import os
import random

PI = math.pi
BED_Y = 2.0
SKYLINE = "/assets/backgrounds/night_city.png"


def _maker(ox):
    out = []

    def box(x0, x1, y0, y1, z0, z1, color=None, **kw):
        out.append({"size": [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)], "pos": [round(ox + (x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), round((z0 + z1) / 2, 4)], **({"color": color} if color else {}), **kw})

    def P(size, pos, color=None, **kw):
        out.append({"size": size, "pos": [round(ox + pos[0], 4), round(pos[1], 4), round(pos[2], 4)], **({"color": color} if color else {}), **kw})
    return out, box, P


def make_skyline(path):
    """Dark blocks with warm windows, transparent sky."""
    from PIL import Image, ImageDraw, ImageFilter
    rng = random.Random(8); W, H = 2048, 640; im = Image.new("RGBA", (W, H), (22, 26, 58, 0)); d = ImageDraw.Draw(im)
    for lay, (c, lo, hi) in enumerate((((58, 64, 118), 260, 560), ((38, 42, 86), 140, 420))):
        x = -30
        while x < W:
            w, h = rng.randint(110, 210), rng.randint(lo, hi); d.rectangle([x, H - h, x + w, H], fill=c + (255,))
            for yy in range(H - h + 18, H - 10, 30):
                for xx in range(x + 14, x + w - 18, 26):
                    if rng.random() < (0.30 if lay else 0.20):
                        d.rectangle([xx, yy, xx + 11, yy + 15], fill=rng.choice(((255, 214, 140, 255), (255, 190, 104, 255), (190, 214, 255, 255), (255, 232, 180, 255))))
            x += w + rng.randint(-10, 26)
    im.filter(ImageFilter.GaussianBlur(1.6)).save(path)


NIGHT = {"keyDir": [-0.45, -1.0, -0.75], "key": 0.82, "keyColor": "#FFD7A0", "ambient": 0.74, "ambientSky": "#A4AAE0", "ambientGround": "#5E5470", "fill": 0.42, "fillColor": "#FFE3C4", "rimDir": [0.5, -0.4, 1], "rim": 0.5, "rimColor": "#8FA2FF",
         "exposure": 1.08, "sky": ["#0B0E2A", "#2A2D5E"], "bloom": {"threshold": 0.96, "weight": 0.22}, "glow": 0.25}


def street(ox=0.0):
    out, box, P = _maker(ox); rng = random.Random(3); deco = dict(noCollide=True, noShadow=True, noContact=True)
    box(-34, 76, -0.5, 0.04, -5.0, 16, "#A59A8C", floor=True)                              # pavement
    for x in range(-32, 76, 3):
        box(x, x + 0.07, 0.04, 0.10, -4.5, 16, "#877D72", **deco)
    for z in (-2, 1, 4, 7):
        box(-34, 76, 0.04, 0.07, z, z + 0.07, "#877D72", **deco)
    box(-34, 76, -0.5, 0.12, -5.5, -5.0, "#C4BBAC")
    box(-70, 110, -0.6, -0.12, -21, -5.5, "#34353F", floor=True)                           # road
    for x in range(-60, 105, 6):
        if 0 < x < 10:
            continue                                                                   # the crossing is here
        box(x, x + 3.2, -0.12, -0.08, -13.4, -13.05, "#D9D6CC", **deco)
    for k in range(7):
        box(4, 9.5, -0.12, -0.08, -7.4 - 2 * k, -6.3 - 2 * k, "#D9D6CC", **deco)
    box(-70, 110, -0.5, 0.1, -28, -21, "#6F6A70")
    for k, x in enumerate(range(-34, 76, 8)):                                              # trees, lamps
        h = 4.2 + 1.1 * (k % 3); P([0.5, h, 0.5], [x, h / 2, -24], "#2E2622", shape="cylinder")
        for j in range(3):
            s = rng.uniform(3.6, 5.2); P([s, s * 0.85, s], [x + rng.uniform(-1.3, 1.3), h + 1 + rng.uniform(0, 1.8), -24 + rng.uniform(-0.8, 0.8)], rng.choice(("#26402F", "#2F4C34", "#1F3629")), shape="sphere", noShadow=True)
        if k % 2:
            P([0.22, 9.5, 0.22], [x + 4, 4.75, -22], "#4B4E58", shape="cylinder"); box(x + 2.6, x + 4.1, 9.4, 9.6, -22.1, -21.9, "#4B4E58"); P([1.1, 0.22, 0.5], [x + 2.9, 9.3, -22], None, glow="#FFE2A8", noShadow=True)
    P([150, 47, 0.1], [20, 21, -52], None, decal=SKYLINE, unlit=True, rotY=PI, noShadow=True)
    for x, c in ((-15, "#9FA7B8"), (19, "#7C2F35"), (34, "#D8D4CC"), (58, "#3F5A86")):     # cars parked on the other side
        box(x, x + 7.5, 0.45, 1.9, -20.4, -17.2, c); box(x + 1.5, x + 6.0, 1.9, 3.1, -20.1, -17.5, "#20242E")
        for w in (1.4, 6.0):
            P([1.3, 0.5, 1.3], [x + w, 0.55, -17.3], "#15151A", shape="cylinder", rotX=PI / 2)
        for z in (-19.9, -17.9):
            P([0.12, 0.35, 0.6], [x + 7.52, 1.35, z], None, glow="#FFF0C8", noShadow=True); P([0.12, 0.3, 0.6], [x - 0.02, 1.35, z], None, glow="#FF3B30", noShadow=True)
    P([0.3, 9, 0.3], [11.5, 4.5, -6.4], "#3A3D46", shape="cylinder"); box(11.05, 11.95, 6.8, 9.2, -6.8, -6.0, "#1B1C22")     # traffic light
    for y, c in ((8.75, "#FF4338"), (8.0, "#3A2F18"), (7.25, "#173322")):
        P([0.52, 0.52, 0.1], [11.5, y, -5.98], c, shape="sphere", **deco, **({"glow": c} if y > 8.5 else {}))
    box(32, 53, 0.04, 6.6, -4.4, -3.3, "#243A1E", noContact=True)                          # a hedge with fairy lights: leaves on a dark core
    for k in range(230):
        s = rng.uniform(0.7, 1.35); P([round(s, 2), round(s * 0.8, 2), round(s, 2)], [rng.uniform(34, 51), rng.uniform(0.3, 6.9), -3.15 + rng.uniform(-0.25, 0.25)], rng.choice(("#35502A", "#426030", "#2C4524", "#4D6C36", "#3A5A2B")), shape="sphere", noShadow=True, noContact=True)
    for k in range(120):
        P([0.11, 0.11, 0.11], [rng.uniform(34, 51), 0.5 + 6.3 * ((k * 0.618) % 1), -2.42 + rng.uniform(-0.1, 0.1)], None, glow=rng.choice(("#FFC65C", "#FFD98A", "#FFB84A")), shape="sphere", **deco)
    A = {"light": NIGHT, "lights": [{"pos": [ox + 2.0, 9.5, 5.5], "color": "#FFCF8F", "intensity": 0.55, "range": 16}, {"pos": [ox + 42, 7, 1.0], "color": "#FFBE62", "intensity": 0.55, "range": 13}]}
    return out, A


def lift(ox):
    out, box, P = _maker(ox); deco = dict(noCollide=True, noContact=True)
    box(-4.2, 4.2, -0.4, 0.05, -3, 13, "#5A4A3C", floor=True)
    box(-4.5, 4.5, 0, 9.4, -3.4, -3, "#B08E66"); box(-4.5, -4.2, 0, 9.4, -3, 13, "#A58460"); box(4.2, 4.5, 0, 9.4, -3, 13, "#A58460"); box(-4.5, 4.5, 9.4, 9.7, -3.4, 13, "#E8E2D6", flat=True)
    for k in range(4):                                                                     # wood panels with dark gaps, a little grain
        a = -4.15 + 2.08 * k; box(a, a + 2.02, 0.5, 9.3, -3, -2.93, ("#BC9A70", "#B69269")[k % 2], **deco)
        for j, g in enumerate((0.55, 1.35)):
            box(a + g + 0.05 * ((k + j) % 3), a + g + 0.05 * ((k + j) % 3) + 0.035, 0.5, 9.3, -2.93, -2.895, "#B38E66", **deco)
    box(-4.1, 4.1, 3.0, 3.18, -2.62, -2.46, "#D0D4D8", **deco)
    for x in (-3.2, 0, 3.2):
        box(x - 0.08, x + 0.08, 3.03, 3.14, -2.93, -2.62, "#AEB3B8", **deco)
    box(4.12, 4.2, 2.6, 5.6, -1.6, -0.4, "#C9CED3", **deco)
    for j in range(5):
        for z in (-1.3, -0.72):
            P([0.3, 0.06, 0.3], [4.09, 3.0 + 0.5 * j, z], None if (j, z) == (3, -1.3) else "#F2F4F6", shape="cylinder", rotZ=PI / 2, **deco, **({"glow": "#FFB347"} if (j, z) == (3, -1.3) else {}))
    for x in (-2.1, 2.1):
        box(x - 1.2, x + 1.2, 9.3, 9.4, -1.9, 2.5, None, glow="#FFF6E2", noShadow=True)
    return out, {"light": {"keyDir": [-0.35, -1.0, -0.6], "key": 0.95, "keyColor": "#FFF1DC", "ambient": 0.62, "ambientSky": "#FFF6EA", "ambientGround": "#B09A80", "fill": 0.32, "fillColor": "#FFF4E6", "rim": 0.25, "rimColor": "#FFFFFF", "exposure": 1.0, "bloom": {"threshold": 0.92, "weight": 0.2}, "glow": 0.35}, "lights": []}


def bathroom(ox):
    out, box, P = _maker(ox); deco = dict(noCollide=True, noContact=True)
    box(-9, 9, -0.4, 0.04, -1.5, 14, "#8C6B4C", floor=True); box(-4.9, 5.4, -0.35, 0.05, -9, -1.5, "#D7DBDD", floor=True)
    box(-5, 5.5, 0, 11, -9.4, -9, "#F1F3F3"); box(-5.4, -5, 0, 11, -9.4, -1.9, "#EDEFF0"); box(5.5, 5.9, 0, 11, -9.4, -1.9, "#EDEFF0"); box(-9, 9, 11, 11.3, -9.4, 14, "#F4F2EE", flat=True)
    for k in range(1, 6):
        box(-5, 5.5, 1.75 * k, 1.75 * k + 0.05, -9, -8.965, "#CBD1D3", **deco)
    for k in range(6):
        box(-4.4 + 1.75 * k, -4.35 + 1.75 * k, 0.05, 11, -9, -8.93, "#CBD1D3", **deco)
    box(-9, -2.6, 0, 11, -1.9, -1.5, "#E6D9C4"); box(3.3, 9, 0, 11, -1.9, -1.5, "#E6D9C4"); box(-2.6, 3.3, 8.6, 11, -1.9, -1.5, "#E6D9C4")      # the wall with the doorway
    for a, b in ((-2.6, -2.2), (2.9, 3.3)):
        box(a - 0.05, b + 0.05, 0, 8.2, -2.0, -1.38, "#6B4028")
    box(-2.65, 3.35, 8.2, 8.65, -2.02, -1.36, "#6B4028")
    box(-4.6, -1.7, 2.7, 3.0, -8.95, -6.8, "#FFFFFF"); box(-4.4, -1.9, 0, 2.7, -8.9, -7.1, "#C9B79E"); box(-4.5, -1.6, 4.4, 8.2, -8.96, -8.84, "#BFD6DF", **deco)                # basin, mirror
    P([0.55, 0.5, 0.95], [-0.55, 5.1, -8.35], "#3A3D44", shape="cylinder", rotX=PI / 2, **deco); box(-0.68, -0.42, 4.1, 5.0, -8.75, -8.4, "#3A3D44", **deco); box(-0.8, -0.3, 3.9, 4.15, -8.9, -8.3, "#D0D4D8", **deco)   # hair dryer
    box(-1.5, 2.2, 10.9, 11, -7, -4, None, glow="#FFFFFF", noShadow=True)
    return out, {"light": {"keyDir": [-0.3, -1.0, -0.7], "key": 0.9, "keyColor": "#FFEFE2", "ambient": 0.66, "ambientSky": "#F6F4FF", "ambientGround": "#C4ADA0", "fill": 0.34, "fillColor": "#FFF0E6", "rim": 0.25, "rimColor": "#FFFFFF", "exposure": 0.98, "bloom": {"threshold": 0.94, "weight": 0.18}, "glow": 0.3}, "lights": [{"pos": [ox + 0.5, 9, -5], "color": "#FFFFFF", "intensity": 0.4, "range": 12}]}


def bedroom(ox):
    out, box, P = _maker(ox); deco = dict(noCollide=True, noContact=True)
    box(-9, 9, -0.4, 0.04, -5.2, 10, "#7A5B41", floor=True); box(-9, 9, 0, 10.5, -5.6, -5.2, "#E3D2B0"); box(-9.4, -9, 0, 10.5, -5.6, 10, "#D9C6A4"); box(9, 9.4, 0, 10.5, -5.6, 10, "#D9C6A4"); box(-9, 9, 10.5, 10.8, -5.6, 10, "#F0E6D2", flat=True)
    box(-9, 9, 0.04, 0.6, -5.2, -5.05, "#F1E7D3", **deco)
    box(-4.9, 4.9, 0.25, 0.95, -4.6, 3.8, "#8A5A38"); box(-5.3, -4.9, 0, 5.3, -4.8, 4.0, "#8A5A38"); box(-5.36, -4.84, 5.3, 5.5, -4.9, 4.1, "#734828")                         # bed frame, headboard
    box(-4.85, 4.8, 0.95, BED_Y, -4.5, 3.7, "#F4EFE4", noCollide=True)
    for z in (-2.5, 1.25):
        P([2.0, 0.8, 3.0], [-3.3, BED_Y + 0.12, z], "#FBF8F0", shape="sphere", **deco)                                                                                        # pillows
    box(-7.9, -5.7, 0, 2.5, -4.9, -2.7, "#8A5A38"); P([0.35, 1.1, 0.35], [-6.8, 3.05, -3.8], "#C9A45C", shape="cylinder"); P([1.5, 1.2, 1.5], [-6.8, 4.1, -3.8], None, glow="#FFD894", shape="cylinder")   # nightstand + lamp
    box(2.2, 6.2, 4.7, 8.0, -5.2, -5.08, "#6B4028", **deco); box(2.45, 5.95, 4.95, 7.75, -5.08, -5.0, "#9DB7B0", **deco); P([1.2, 1.2, 0.1], [4.9, 6.9, -4.99], "#F3DFA0", shape="sphere", **deco)              # a picture
    return out, {"light": {"keyDir": [0.45, -1.0, -0.55], "key": 0.85, "keyColor": "#FFDFB0", "ambient": 0.56, "ambientSky": "#FFEBD0", "ambientGround": "#A07F62", "fill": 0.3, "fillColor": "#FFE7CC", "rim": 0.3, "rimColor": "#FFD9A0", "exposure": 0.98, "bloom": {"threshold": 0.9, "weight": 0.25}, "glow": 0.45}, "lights": [{"pos": [ox - 6.4, 5, -3.0], "color": "#FFC880", "intensity": 0.7, "range": 14}]}


if __name__ == "__main__":
    make_skyline(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", SKYLINE.lstrip("/")))
