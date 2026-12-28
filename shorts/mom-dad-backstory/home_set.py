"""The living room of the present, for part 1 and part 3: sets/living_room.py with a small low sofa, a carpet, warm lights. PROPS, HA (its lights), EVE (the light of the shots), CARPET_Y."""
import math
import os

from sets.living_room import living_room

PI = math.pi
CARPET = "/assets/props/carpet.png"; CARPET_Y = 0.12             # its top: where they dance


def carpet_image(path, W=2048, H=1366):
    """A woven carpet, 15 x 10 studs: deep red, navy and gold borders, a medallion, small flowers."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (W, H), "#7E2430"); d = ImageDraw.Draw(im); k = W / 15
    RED, WINE, NAVY, GOLD, CREAM, TEAL = "#A5323A", "#7E2430", "#22304F", "#D9A84E", "#EFDDB8", "#3F7F80"
    rect = lambda m, c: d.rectangle((m * k, m * k, W - m * k, H - m * k), fill=c)
    rect(0.30, GOLD); rect(0.38, NAVY); rect(1.28, GOLD); rect(1.36, CREAM); rect(1.52, WINE); rect(1.60, RED)
    dia = lambda x, y, a, b, c: d.polygon([(x - a * k, y), (x, y - b * k), (x + a * k, y), (x, y + b * k)], fill=c)

    def flower(x, y, r, c, m):
        for i in range(8):
            t = i * PI / 4; d.ellipse([x + math.cos(t) * r * k * 0.62 - r * k * 0.36, y + math.sin(t) * r * k * 0.62 - r * k * 0.36, x + math.cos(t) * r * k * 0.62 + r * k * 0.36, y + math.sin(t) * r * k * 0.62 + r * k * 0.36], fill=c)
        d.ellipse([x - r * k * 0.34, y - r * k * 0.34, x + r * k * 0.34, y + r * k * 0.34], fill=m)

    nx, ny = 16, 10                                             # the border: flowers and diamonds in turn
    for i in range(nx + 1):
        for y in (0.83 * k, H - 0.83 * k):
            x = 0.83 * k + (W - 1.66 * k) * i / nx; flower(x, y, 0.27, CREAM if i % 2 else GOLD, RED) if i % 2 == 0 else dia(x, y, 0.22, 0.30, TEAL)
    for i in range(1, ny):
        for x in (0.83 * k, W - 0.83 * k):
            y = 0.83 * k + (H - 1.66 * k) * i / ny; flower(x, y, 0.27, GOLD, RED) if i % 2 == 0 else dia(x, y, 0.30, 0.22, TEAL)
    for i in range(9):                                          # the field
        for j in range(5):
            x, y = W / 2 + (i - 4) * 1.32 * k, H / 2 + (j - 2) * 1.36 * k
            if (i + j) % 2 == 0:
                flower(x, y, 0.20, GOLD, NAVY)
            else:
                dia(x, y, 0.16, 0.24, WINE)
    for a, b, c in ((4.1, 2.75, GOLD), (3.95, 2.62, NAVY), (3.3, 2.15, GOLD), (3.18, 2.05, CREAM), (2.5, 1.60, WINE), (2.38, 1.50, RED)):      # the medallion
        dia(W / 2, H / 2, a, b, c)
    for i in range(12):
        t = i * PI / 6; flower(W / 2 + 1.05 * k * math.cos(t), H / 2 + 0.72 * k * math.sin(t), 0.15, GOLD, NAVY)
    flower(W / 2, H / 2, 0.55, CREAM, NAVY)
    for s in (-1, 1):
        flower(W / 2 + s * 2.75 * k, H / 2, 0.22, TEAL, GOLD)
        for v in (-1, 1):
            dia(W / 2 + s * (W / 2 - 2.35 * k), H / 2 + v * (H / 2 - 2.35 * k), 0.62, 0.62, GOLD); dia(W / 2 + s * (W / 2 - 2.35 * k), H / 2 + v * (H / 2 - 2.35 * k), 0.50, 0.50, NAVY); flower(W / 2 + s * (W / 2 - 2.35 * k), H / 2 + v * (H / 2 - 2.35 * k), 0.22, CREAM, RED)
    q = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))).astype(float); yy, xx = np.mgrid[0:H, 0:W]; r = np.random.default_rng(3)          # the weave: fine ribs and a little wear
    q *= (0.94 + 0.06 * np.sin(yy * 2 * PI / 6) * np.sin(xx * 2 * PI / 6 + (yy // 6) * PI))[..., None] * (1 + 0.05 * r.standard_normal((H, W)))[..., None]
    Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).save(path)


_f = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + CARPET
if not os.path.exists(_f):
    carpet_image(_f)

home, HA = living_room(0.0, sofa=False, table=False)
PROPS = [p for p in home if not (p["pos"][0] > 3.5 and -9.8 < p["pos"][2] < -3 and p["pos"][1] < 2.2) and p["size"] not in ([15, 0.06, 10], [13.6, 0.06, 8.6])]      # no tree or presents: it is any evening of the year


def box(size, pos, color=None, **kw):
    p = {"size": list(size), "pos": list(pos), **({"color": color} if color else {}), **kw}; PROPS.append(p); return p


SZ = 6.0                                                        # a small low sofa: seat top y 1.5, front edge z 4.5
C1, C2, C3 = "#3F6B73", "#4F838C", "#355B62"
box([9.0, 0.95, 3.3], [0, 0.62, SZ + 0.35], C1, noCollide=True)
for sx in (-1, 1):
    box([4.34, 0.5, 3.05], [sx * 2.19, 1.25, SZ + 0.03], C2, noCollide=True)
    box([4.2, 1.6, 0.7], [sx * 2.17, 2.22, SZ + 1.78], C2, rotX=0.10, noCollide=True)
    box([0.85, 2.05, 3.7], [sx * 4.82, 1.12, SZ + 0.42], C3, noCollide=True)
    box([0.3, 0.14, 0.3], [sx * 4.5, 0.075, SZ - 0.9], "#5E412A", noCollide=True)
box([8.9, 2.75, 0.8], [0, 1.6, SZ + 2.5], C1, noCollide=True)

# behind them: a string of warm lights, a floor lamp, a plant
for i in range(23):
    box([0.22, 0.22, 0.22], [-9.9 + 0.9 * i, 10.35 - 0.55 * math.sin(PI * ((i % 6) / 5)), 10.72], None, shape="sphere", glow=("#FFD48A", "#FFB27A", "#FFE7B0")[i % 3], noShadow=True, noCollide=True)
box([1.2, 0.12, 1.2], [6.1, 0.14, 9.9], "#5B4636", shape="cylinder"); box([0.16, 6.0, 0.16], [6.1, 3.2, 9.9], "#5B4636", shape="cylinder"); box([1.9, 1.5, 1.9], [6.1, 6.7, 9.9], None, shape="cylinder", glow="#E8B772")
box([1.5, 1.5, 1.5], [-6.3, 0.80, 9.6], "#C9785A", shape="cylinder"); box([1.36, 0.1, 1.36], [-6.3, 1.56, 9.6], "#4A3426", shape="cylinder")
for i in range(11):
    a = i * 2.4; ln = 3.0 + 0.55 * (i % 4); box([0.42, ln, 0.06], [-6.3 + 0.62 * math.cos(a), 1.5 + ln / 2, 9.6 + 0.45 * math.sin(a)], ("#4E8B57", "#3F7A4B", "#5E9C63")[i % 3], rotX=0.17 * math.sin(a), rotZ=-0.20 * math.cos(a), rotY=a * 0.13, noContact=True)

# the carpet, with fringes at its two ends
box([15.1, 0.16, 10.2], [0, 0.03, 0.4], "#7E2430", floor=True, noShadow=True)
PROPS.append({"size": [15.0, 10.0, 0], "pos": [0, CARPET_Y - 0.004, 0.4], "decal": CARPET, "rotX": PI / 2, "noShadow": True, "noCollide": True, "noContact": True, "zOffset": -1})
for sx in (-1, 1):
    for i in range(40):
        box([0.42, 0.05, 0.09], [sx * 7.68, 0.03, -4.46 + 0.249 * i], "#EFDDB8", rotY=0.10 * math.sin(i * 2.7), noShadow=True, noCollide=True, noContact=True)

EVE = {"keyDir": [0.45, -0.70, 0.35], "key": 0.62, "keyColor": "#FFCB94", "ambient": 0.34, "ambientSky": "#E6CDB4", "ambientGround": "#7A6256", "fill": 0.30, "fillColor": "#FFE6CF", "rimDir": [0.4, -0.35, -0.9], "rim": 0.30, "exposure": 0.98}
LOOK = {"shadowDarkness": 0.25, "vignette": 1.9, "bloom": {"threshold": 0.85, "weight": 0.28, "kernel": 64}, "glow": 0.5, "grade": {"globalSaturation": 6, "shadowsHue": 235, "shadowsDensity": 12, "highlightsHue": 36, "highlightsDensity": 12}}
ENV = {"sky": ["#26345E", "#3A4675"], "ground": "#5A3E28", "groundY": -0.6}
remote = lambda rb: {"size": [0.52, 0.2, 1.5], "pos": rb["v"][:3], "model": "/assets/props/remote.glb", "id": "remote", "noContact": True, "noCollide": True, "specular": 0.3, "bake": rb}      # the TV remote, moved by a baked Prop
