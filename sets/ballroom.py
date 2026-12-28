"""A dark, empty, circular ballroom at night: polished floor with a star, tall blue windows all round, columns, a ring of gold. `from sets.ballroom import ballroom`

ballroom() -> (props, A). Centre 0, 0; the floor's top is y 0; walls at radius 25, columns at radius 21.5. A holds "light" (dim blue, for the shots), "lights" (the spotlight
on the middle + two cold fills; key the spotlight's "intensity" to switch it on), "beam" (the visible shaft of light: give it "show"), "environment", "envMap" (the hall mirrored in gilt, glasses, hair and
satin). Behind the windows lies a big city at night. The pictures are made by floor_image() and city_images()."""
import math
import os

PI = math.pi
FLOOR = "/assets/props/ballroom_floor.png"


def floor_image(path):
    from PIL import Image, ImageDraw
    N = 2048 * 2; im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = N / 2; S = N / 50      # px per stud: 50 studs across
    ring = lambda r, col: d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), fill=col)
    pt = lambda r, a: (c + r * S * math.sin(a), c - r * S * math.cos(a))
    A, B_, G, L = (52, 58, 82, 255), (34, 39, 60, 255), (150, 122, 70, 255), (96, 106, 138, 255)
    ring(24.9, B_)
    for k, r in enumerate((24.2, 20.6, 17.0, 13.4)):              # rings of slabs, joints between them
        ring(r, A if k % 2 else B_); n = 32 if r > 15 else 24
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            if i % 2:
                d.polygon([pt(r, a0), pt(r, (a0 + a1) / 2), pt(r, a1), pt(r - 3.6, a1), pt(r - 3.6, a0)], fill=(44, 50, 73, 255))
            d.line([pt(r - 3.6, a0), pt(r, a0)], fill=(20, 23, 38, 255), width=6)
    for r in (21.0, 10.9, 4.0):
        ring(r + 0.14, G); ring(r, B_)
        if r == 21.0:
            for k, q in enumerate((20.6, 17.0, 13.4)):
                ring(q, A if k % 2 else B_); n = 32 if q > 15 else 24
                for i in range(n):
                    a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
                    if i % 2:
                        d.polygon([pt(q, a0), pt(q, (a0 + a1) / 2), pt(q, a1), pt(q - 3.6, a1), pt(q - 3.6, a0)], fill=(44, 50, 73, 255))
                    d.line([pt(q - 3.6, a0), pt(q, a0)], fill=(20, 23, 38, 255), width=6)
        if r == 10.9:                                             # the star, each point half light, half dark
            for m, R, r0, off in ((8, 9.6, 3.6, PI / 8), (8, 10.6, 4.4, 0)):
                for i in range(m):
                    a = 2 * PI * i / m + off; w = PI / m
                    d.polygon([pt(0, 0), pt(r0, a - w), pt(R, a)], fill=L if off == 0 else (66, 74, 104, 255)); d.polygon([pt(0, 0), pt(r0, a + w), pt(R, a)], fill=(58, 66, 96, 255) if off == 0 else (44, 50, 74, 255))
    ring(3.86, (196, 194, 200, 255)); ring(3.3, (150, 152, 170, 255)); ring(3.2, (178, 178, 190, 255))      # pale marble in the middle: it takes the spotlight
    for i in range(8):
        a = PI * i / 4; d.polygon([pt(0, 0), pt(0.9, a - 0.39), pt(2.9, a)], fill=(176, 140, 74, 255)); d.polygon([pt(0, 0), pt(0.9, a + 0.39), pt(2.9, a)], fill=(120, 92, 48, 255))
    im.resize((2048, 2048), Image.LANCZOS).save(path)


CITY = "/assets/props/night_city_{}.jpg"; NC = 8                 # the panorama, in 8 pictures that go round twice


def city_images(root):
    """A skyline at night, out of focus: glow on the horizon, a moon, soft dark towers, and every light a bokeh disc (user's wish: city lights in bokeh, not clear)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 1024, 2048; T = W * NC; r = np.random.default_rng(11); hor = int(H * 0.70)            # hor: the height of the eye (y 3)
    y = np.linspace(0, 1, H)[:, None]; stops = [(0.0, (16, 26, 78)), (0.30, (30, 46, 116)), (0.48, (66, 72, 150)), (0.60, (138, 96, 160)), (0.70, (236, 142, 130)), (0.745, (96, 62, 100)), (1.0, (38, 30, 60))]
    sky = np.concatenate([np.interp(y, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], 1); im = Image.fromarray(np.repeat(sky[:, None], T, 1).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(1500):
        x, q = r.uniform(0, T), r.uniform(0, hor * 0.72); a = r.uniform(60, 235) * (1 - q / hor) + 20; s = r.choice([0.8, 1.2, 2.0], p=[.6, .3, .1]); d.ellipse([x - s, q - s, x + s, q + s], fill=(int(a), int(a), min(255, int(a * 1.15))))
    halo = Image.new("RGB", im.size); h = ImageDraw.Draw(halo); mx, my = int(W * 1.45), int(H * 0.20); h.ellipse([mx - 150, my - 150, mx + 150, my + 150], fill=(70, 78, 104)); halo = halo.filter(ImageFilter.GaussianBlur(60))
    im = Image.fromarray(np.clip(np.asarray(im).astype(int) + np.asarray(halo), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.ellipse([mx - 62, my - 62, mx + 62, my + 62], fill=(250, 244, 222))
    for cx, cy, s in ((-22, -14, 13), (18, 8, 17), (-6, 26, 9), (26, -26, 7)):
        d.ellipse([mx + cx - s, my + cy - s, mx + cx + s, my + cy + s], fill=(228, 220, 198))
    lights = Image.new("RGB", im.size); ld = ImageDraw.Draw(lights); spots = []      # spots: x, y, colour, radius, strength of the discs
    WARM = [(255, 206, 128), (255, 226, 170), (255, 182, 98), (255, 240, 212), (176, 212, 255), (255, 150, 120)]
    for row, (base, lo, hi, w0, w1, cell, lit, dim) in enumerate((((104, 84, 146), 240, 620, 60, 130, 13, 0.42, 0.8), ((46, 46, 98), 300, 860, 90, 180, 17, 0.50, 1.0), ((18, 20, 50), 40, 520, 130, 260, 24, 0.48, 1.0))):
        x = 0 if row != 2 else -40
        while x < T:
            w = int(r.uniform(w0, w1)); hgt = int(lo + (hi - lo) * r.beta(1.6, 2.6)); bot = hor + (30, 90, 520)[row]; top = hor - hgt + (0, 0, 180)[row]
            if x + w > T:
                w = T - x
            if w < 30:
                break
            tone = 0.85 + 0.3 * r.random(); c = tuple(int(v * tone) for v in base); d.rectangle([x, top, x + w - 1, bot], fill=c); d.rectangle([x + w - w // 6, top, x + w - 1, bot], fill=tuple(int(v * 0.72) for v in c))
            kind = r.integers(0, 6)
            if kind == 0:                                       # steps and a needle
                for k in (1, 2):
                    d.rectangle([x + w * k // 6, top - 34 * k, x + w - w * k // 6, top], fill=c)
                d.rectangle([x + w // 2 - 2, top - 190, x + w // 2 + 2, top - 60], fill=c); ld.ellipse([x + w // 2 - 5, top - 196, x + w // 2 + 5, top - 186], fill=(255, 60, 50))
            elif kind == 1:                                     # a lit crown
                col = WARM[r.integers(0, 4)] if r.random() < .7 else (120, 190, 255); ld.rectangle([x + 4, top + 3, x + w - 5, top + 9], fill=col); ld.rectangle([x + 4, top + 16, x + w - 5, top + 19], fill=tuple(v // 2 for v in col))
            elif kind == 2:
                d.polygon([(x, top), (x + w, top), (x + w // 2, top - w // 2)], fill=c); ld.ellipse([x + w // 2 - 4, top - w // 2 - 6, x + w // 2 + 4, top - w // 2 + 2], fill=(255, 70, 60))
            cw = cell * 0.52; ch = cell * 0.60; hue = WARM[r.integers(0, 3)]; strip = r.random() < 0.2; q = top + cell
            while q < bot - cell:
                on = r.random() < 0.65
                for g in range(int((w - cell * 0.8) // cell)):
                    u = x + cell * 0.6 + g * cell
                    if (strip and on) or (not strip and r.random() < lit):
                        col = hue if r.random() < 0.7 else WARM[r.integers(0, len(WARM))]; f = dim * r.uniform(0.45, 1.0); ld.rectangle([u, q, u + cw, q + ch], fill=tuple(int(v * f) for v in col)); r.random() < (0.05, 0.10, 0.10)[row] and spots.append((u, q, col, (24, 34, 46)[row] * r.uniform(0.7, 1.25), r.uniform(0.45, 1.25)))
                q += cell * 1.25
            if row == 1 and r.random() < 0.18:                  # a sign
                col = [(255, 70, 130), (70, 220, 255), (255, 200, 60)][r.integers(0, 3)]; ld.rectangle([x + w * .3, top + 60, x + w * .3 + 14, top + 60 + min(200, hgt * .4)], fill=col)
            x += w + int(r.uniform(-2, (30, 90, 150)[row]))
    for _ in range(900):                                        # the streets: lamps, cars
        q = hor + 330 + 380 * r.random() ** 0.8; x = r.uniform(0, T); col = [(255, 200, 120), (255, 236, 200), (255, 70, 50)][r.choice(3, p=[.6, .25, .15])]; r.random() < 0.6 and spots.append((x, q, col, r.uniform(32, 56), r.uniform(0.4, 1.0)))
    soft = lambda a, n: np.asarray(a.resize((T // 4, H // 4)).filter(ImageFilter.GaussianBlur(n)).resize((T, H))).astype(float)
    out = soft(im, 5) + 0.9 * soft(lights, 7) + 0.5 * soft(lights, 22)
    for x in (0.14, 0.33, 0.52, 0.71, 0.90):                    # signs, beacons: a few big coloured discs
        for _ in range(4):
            spots.append((T * x + r.uniform(-420, 420), hor - r.uniform(80, 620), [(255, 70, 130), (80, 210, 255), (190, 120, 255), (255, 60, 50)][r.integers(0, 4)], r.uniform(44, 66), r.uniform(0.6, 1.0)))
    for x, q, col, R_, f in spots:                              # a disc: nearly even, its rim a little brighter, a soft edge
        x0, y0, n = int(x), int(q), int(R_ + 3); xs = np.arange(x0 - n, x0 + n + 1); ys = np.arange(max(0, y0 - n), min(H, y0 + n + 1)); ds = np.hypot(xs[None] - x, ys[:, None] - q) / R_
        a = np.clip((1.0 - ds) * R_ / 2.5, 0, 1) * (0.62 + 0.38 * np.clip(ds, 0, 1) ** 4); out[np.ix_(ys, xs % T)] += (a * f * 0.85)[..., None] * np.array(col)
    out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    for i in range(NC):
        out.crop((i * W, 0, i * W + W, H)).save(root + CITY.format(i), quality=88)


def ballroom():
    out = []

    def L(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos], **({"color": color} if color else {}), "noCollide": True, "noContact": True, **kw}; out.append(p); return p

    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); f = root + FLOOR
    if not os.path.exists(f):
        floor_image(f)
    if not os.path.exists(root + CITY.format(0)):
        city_images(root)
    RC = 46.0; cw = 2 * RC * math.tan(PI / 16)                  # the city: a ring of pictures far behind the windows
    for i in range(16):
        a = 2 * PI * (i + 0.5) / 16; L([cw + 0.1, 2 * cw, 0], [RC * math.sin(a), 7.5 + 0.40 * cw, RC * math.cos(a)], decal=CITY.format(i % NC), unlit=True, noFog=True, rotY=a, noShadow=True, reflect=True, zOffset=0)
    L([51, 0.4, 51], [0, -0.26, 0], "#0E1220", shape="cylinder", tess=96, noShadow=True)
    L([50, 50, 0], [0, 0, 0], decal=FLOOR, rotX=PI / 2, noShadow=True, mirror=0.42, zOffset=0, specular=0.5)
    N, RW, WALL, TRIM, GOLD = 32, 25.0, "#0E1326", "#161D38", "#6A5430"
    w = 2 * RW * math.tan(PI / N)
    for i in range(N):
        a = 2 * PI * (i + 0.5) / N; s, c = math.sin(a), math.cos(a)
        at = lambda r, x=0.0: [r * s + x * c, r * c - x * s]                      # x: along the wall
        put = lambda size, y, r, col=None, x=0.0, **kw: L(size, [at(r, x)[0], y, at(r, x)[1]], col, rotY=a, **kw)
        if i % 4:                                                # a tall window on the night
            put([w + 0.1, 2.0, 0.8], 1.0, RW + 0.4, WALL); put([w + 0.1, 5.0, 0.8], 18.5, RW + 0.4, WALL)
            for x in (-1, 1):
                put([0.7, 14.0, 0.9], 9.0, RW + 0.4, WALL, x * (w / 2 - 0.30))
                put([0.75, 14.6, 0.5], 9.0, RW - 0.35, "#1A2247" if x < 0 else "#1D264E", x * (w / 2 - 0.55))        # drapes
            put([0.16, 14.0, 0.2], 9.0, RW + 0.5, TRIM)
            for y in (5.5, 9.0, 12.5):
                put([w - 1.1, 0.16, 0.2], y, RW + 0.5, TRIM)
            put([w - 0.2, 0.3, 0.6], 2.1, RW - 0.02, TRIM); put([w - 0.1, 0.5, 0.7], 16.4, RW - 0.42, "#1A2247")
        else:
            put([w + 0.1, 21.0, 0.8], 10.5, RW + 0.4, WALL); put([w - 1.4, 11.5, 0.16], 9.2, RW - 0.06, TRIM); put([w - 1.8, 11.1, 0.16], 9.2, RW - 0.12, "#10162C")
            put([w - 1.4, 1.5, 0.16], 1.6, RW - 0.06, TRIM)
        put([w + 0.12, 0.7, 0.3], 0.35, RW - 0.13, "#1C2440"); put([w + 0.12, 0.5, 0.5], 17.6, RW - 0.2, GOLD, shiny=0.5)
    for i in range(16):
        a = 2 * PI * i / 16 + PI / 32 * 0; x, z = 21.5 * math.sin(a), 21.5 * math.cos(a)
        L([1.5, 14.6, 1.5], [x, 8.0, z], "#1A2140", shape="cylinder", shiny=0.12); L([2.1, 0.7, 2.1], [x, 0.35, z], "#141A32", shape="cylinder"); L([1.8, 0.3, 1.8], [x, 0.85, z], GOLD, shape="cylinder", shiny=0.6); L([2.0, 0.7, 2.0], [x, 15.4, z], GOLD, shape="cylinder", shiny=0.6)
        a1 = a + PI / 16; L([8.7, 1.4, 1.7], [21.3 * math.sin(a1), 16.4, 21.3 * math.cos(a1)], "#141A32", rotY=a1); L([8.5, 0.25, 1.9], [21.3 * math.sin(a1), 15.8, 21.3 * math.cos(a1)], GOLD, rotY=a1)
    L([52, 0.4, 52], [0, 21.2, 0], "#141A30", shape="cylinder", tess=64, noShadow=True)
    for r, y in ((30, 20.8), (18, 20.6)):
        L([r, 0.3, r], [0, y, 0], "#1B2340" if r == 30 else "#111730", shape="cylinder", tess=64, noShadow=True)
    # dark everywhere but in the disc of the one spotlight: that is what tells inside from outside
    SPOT = [1.5, 20.0, -8.0]; HALF = 0.185; dist = math.dist(SPOT, (0, 0, 0)); tilt = (math.atan2(SPOT[2], math.hypot(SPOT[0], SPOT[1])), -math.atan2(SPOT[0], SPOT[1]))      # the shaft lies along the lamp's axis; its lower end is under the floor
    A = {"light": {"keyDir": [0.3, -0.75, 0.55], "key": 0.05, "keyColor": "#7FA2FF", "ambient": 0.34, "ambientSky": "#3458E0", "ambientGround": "#2038A8", "fill": 0.10, "fillColor": "#4A70FF", "rimDir": [-0.35, -0.35, -0.85], "rim": 0.16, "rimColor": "#86A8FF", "exposure": 1.15},
         "lights": [{"pos": SPOT, "color": "#FFF4E6", "intensity": 2.7, "range": 80, "spot": {"to": [0, 0, 0], "angle": 2 * HALF, "exponent": 1, "soft": 0.05}, "shadow": True, "shadowDarkness": 0.30},
                    {"pos": [-13, 7, -12], "color": "#3560F0", "intensity": 0.30, "range": 34}, {"pos": [13, 7, 12], "color": "#3560F0", "intensity": 0.30, "range": 34}],
         "beam": {"shape": "beam", "size": [2 * 1.12 * dist * math.tan(HALF * 0.97), 1.12 * dist, 0.5], "pos": [v * 0.44 for v in SPOT], "rotX": tilt[0], "rotZ": tilt[1], "color": "#DCE4FF", "edge": 0.4, "alpha": 0.25, "far": True, "noFog": True, "noCollide": True, "noContact": True, "noShadow": True, "noEnv": True},
         "environment": {"sky": ["#05070F", "#070A16"], "ground": "#05070F", "groundY": -1.5, "fogColor": "#1B2550", "fogDensity": 0.017},
         "envMap": {"pos": [0, 5, 0], "chars": {"momacc0": 0.06, "dadacc1": 0.5, "acc": 0.12}, "char": 0.05}}
    return out, A
