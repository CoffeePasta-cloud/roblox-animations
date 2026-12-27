"""A dark, empty, circular ballroom at night: polished floor with a star, tall blue windows all round, columns, a ring of gold. `from sets.ballroom import ballroom`

ballroom() -> (props, A). Centre 0, 0; the floor's top is y 0; walls at radius 25, columns at radius 21.5. A holds "light" (dim blue, for the shots), "lights" (the spotlight
on the middle + two cold fills; key the spotlight's "intensity" to switch it on), "beam" (the visible shaft of light: give it "show"), "environment". The floor picture is made by floor_image()."""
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
    ring(3.7, (88, 98, 130, 255)); ring(3.1, B_)
    for i in range(8):
        a = PI * i / 4; d.polygon([pt(0, 0), pt(0.9, a - 0.39), pt(2.9, a)], fill=G); d.polygon([pt(0, 0), pt(0.9, a + 0.39), pt(2.9, a)], fill=(112, 90, 52, 255))
    im.resize((2048, 2048), Image.LANCZOS).save(path)


def ballroom():
    out = []

    def L(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos], **({"color": color} if color else {}), "noCollide": True, "noContact": True, **kw}; out.append(p); return p

    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); f = root + FLOOR
    if not os.path.exists(f):
        floor_image(f)
    L([51, 0.4, 51], [0, -0.26, 0], "#0E1220", shape="cylinder", tess=96, noShadow=True)
    L([50, 50, 0], [0, 0, 0], decal=FLOOR, rotX=PI / 2, noShadow=True, mirror=0.34, zOffset=0, specular=0.35)
    N, RW, WALL, TRIM, GOLD = 32, 25.0, "#26304F", "#34406A", "#7A6236"
    w = 2 * RW * math.tan(PI / N)
    for i in range(N):
        a = 2 * PI * (i + 0.5) / N; s, c = math.sin(a), math.cos(a)
        at = lambda r, x=0.0: [r * s + x * c, r * c - x * s]                      # x: along the wall
        put = lambda size, y, r, col=None, x=0.0, **kw: L(size, [at(r, x)[0], y, at(r, x)[1]], col, rotY=a, **kw)
        if i % 2:                                                # a tall window on the night
            put([w + 0.1, 2.0, 0.8], 1.0, RW + 0.4, WALL); put([w + 0.1, 5.0, 0.8], 18.5, RW + 0.4, WALL)
            put([w - 1.1, 14.0, 0.1], 9.0, RW + 0.75, glow="#13244F", noShadow=True)
            for x in (-1, 1):
                put([0.7, 14.0, 0.9], 9.0, RW + 0.4, WALL, x * (w / 2 - 0.30))
                put([0.75, 14.6, 0.5], 9.0, RW - 0.35, "#1A2247" if x < 0 else "#1D264E", x * (w / 2 - 0.55))        # drapes
            put([0.16, 14.0, 0.2], 9.0, RW + 0.5, TRIM)
            for y in (5.5, 9.0, 12.5):
                put([w - 1.1, 0.16, 0.2], y, RW + 0.5, TRIM)
            put([w - 0.2, 0.3, 0.6], 2.1, RW - 0.02, TRIM); put([w - 0.1, 0.5, 0.7], 16.4, RW - 0.42, "#1A2247")
        else:
            put([w + 0.1, 21.0, 0.8], 10.5, RW + 0.4, WALL); put([w - 1.4, 11.5, 0.16], 9.2, RW - 0.06, TRIM); put([w - 1.8, 11.1, 0.16], 9.2, RW - 0.12, "#2B3558")
            put([w - 1.4, 1.5, 0.16], 1.6, RW - 0.06, TRIM)
        put([w + 0.12, 0.7, 0.3], 0.35, RW - 0.13, "#1C2440"); put([w + 0.12, 0.5, 0.5], 17.6, RW - 0.2, GOLD)
    for i in range(16):
        a = 2 * PI * i / 16 + PI / 32 * 0; x, z = 21.5 * math.sin(a), 21.5 * math.cos(a)
        L([1.5, 14.6, 1.5], [x, 8.0, z], "#3A4670", shape="cylinder"); L([2.1, 0.7, 2.1], [x, 0.35, z], "#2C365A", shape="cylinder"); L([1.8, 0.3, 1.8], [x, 0.85, z], GOLD, shape="cylinder"); L([2.0, 0.7, 2.0], [x, 15.4, z], GOLD, shape="cylinder")
        a1 = a + PI / 16; L([8.7, 1.4, 1.7], [21.3 * math.sin(a1), 16.4, 21.3 * math.cos(a1)], "#2F3A60", rotY=a1); L([8.5, 0.25, 1.9], [21.3 * math.sin(a1), 15.8, 21.3 * math.cos(a1)], GOLD, rotY=a1)
    L([52, 0.4, 52], [0, 21.2, 0], "#141A30", shape="cylinder", tess=64, noShadow=True)
    for r, y in ((30, 20.8), (18, 20.6)):
        L([r, 0.3, r], [0, y, 0], "#1B2340" if r == 30 else "#111730", shape="cylinder", tess=64, noShadow=True)
    A = {"light": {"keyDir": [0.3, -0.75, 0.55], "key": 0.42, "keyColor": "#7FA2FF", "ambient": 0.55, "ambientSky": "#5F7FD6", "ambientGround": "#2A3566", "fill": 0.30, "fillColor": "#7C98F0", "rimDir": [-0.35, -0.35, -0.85], "rim": 0.9, "rimColor": "#86A8FF", "exposure": 1.15},
         "lights": [{"pos": [1.5, 19.5, -5.5], "color": "#DCE6FF", "intensity": 3.2, "range": 60, "spot": {"to": [0, 0, 0], "angle": 0.62, "exponent": 6}, "shadow": True},
                    {"pos": [-13, 7, -12], "color": "#3F63D8", "intensity": 0.55, "range": 34}, {"pos": [13, 7, 12], "color": "#3F63D8", "intensity": 0.55, "range": 34}],
         "beam": {"shape": "beam", "size": [12.4, 20.5, 1.2], "pos": [0, 10.25, 0], "color": "#A9C2FF", "alpha": 0.10, "noCollide": True, "noContact": True, "noShadow": True},
         "environment": {"sky": ["#05070F", "#070A16"], "ground": "#05070F", "groundY": -1.5}}
    return out, A
