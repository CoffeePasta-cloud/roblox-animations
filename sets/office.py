"""Interview office: a big desk in the middle, the boss side (-z) in front of a wide window over the city, the candidate side (+z)
in front of a wall with a door, a poster and a clock. Studs; the room is x -10..14, z -11..11, y 0..11.5.

    from sets.office import PROPS, SEAT_Y, BOSS, CAND, DESK_TOP, IMG
Characters sit at BOSS / CAND with y = SEAT_Y (seat top - 0.5). The poster, name plate, resume and clock pictures are drawn by
make_images() into sets/office/ (served at /sets/office/...).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = "/sets/office_img/"
PROPS = []
X0, X1, Z0, Z1, H, T = -10.0, 14.0, -11.0, 11.0, 11.5, 0.6
DESK_TOP, SEAT, SEAT_Y = 3.3, 1.9, 1.4
BOSS, CAND = [0, SEAT_Y, -2.95], [0, SEAT_Y, 2.95]


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


def font(sz, path="assets/fonts/PatrickHand.ttf"):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", os.path.join(HERE, "..", path)):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)


def make_images():
    out = os.path.join(HERE, "office_img")
    os.makedirs(out, exist_ok=True)
    flip = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)   # decal planes show their picture mirrored
    def text(d, xy, s, sz, fill):
        d.text(xy, s, font=font(sz), fill=fill, anchor="mm")
    # poster: a mountain and "WE ARE A FAMILY"
    im = Image.new("RGBA", (600, 800), "#1D2430"); d = ImageDraw.Draw(im)
    d.rectangle((40, 40, 560, 560), fill="#F2A65A"); d.ellipse((330, 120, 470, 260), fill="#FFE3A8")
    d.polygon([(40, 560), (230, 220), (400, 560)], fill="#4A5B78"); d.polygon([(230, 220), (190, 292), (232, 320), (268, 296)], fill="#FFFFFF")
    d.polygon([(250, 560), (430, 330), (560, 520), (560, 560)], fill="#34425A")
    text(d, (300, 640), "WE ARE A", 58, "#FFFFFF"); text(d, (300, 712), "FAMILY", 84, "#FFFFFF"); flip(im).save(os.path.join(out, "poster.png"))
    # name plate
    im = Image.new("RGBA", (640, 160), "#C9A24B"); d = ImageDraw.Draw(im); d.rectangle((10, 10, 630, 150), fill="#17181C")
    text(d, (320, 80), "HR MANAGER", 76, "#F0D48A"); flip(im).save(os.path.join(out, "plate.png"))
    # resume
    im = Image.new("RGB", (480, 640), "#FBFAF6"); d = ImageDraw.Draw(im); text(d, (300, 60), "RESUME", 54, "#222222")
    d.rectangle((36, 30, 150, 150), fill="#8FB7DE"); d.rectangle((62, 50, 124, 104), fill="#F5CD30"); d.rectangle((50, 104, 136, 150), fill="#0D69AC")
    d.rectangle((78, 68, 84, 82), fill="#111111"); d.rectangle((102, 68, 108, 82), fill="#111111")
    for i in range(13):
        d.rectangle((36, 190 + 32 * i, 36 + (400 if i % 4 else 220), 200 + 32 * i), fill="#9A9A9A" if i % 4 else "#333333")
    im.rotate(-90, expand=True).save(os.path.join(out, "resume.png"))
    # clock face and a second hand
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 396, 396), fill="#23252B"); d.ellipse((24, 24, 376, 376), fill="#FAFAF7")
    for k in range(12):
        a = k * PI / 6; d.line([(200 + r * math.sin(a), 200 - r * math.cos(a)) for r in (135, 162)], fill="#23252B", width=12)
    d.line((200, 200, 130, 150), fill="#23252B", width=16); d.line((200, 200, 270, 90), fill="#23252B", width=11); flip(im).save(os.path.join(out, "clock.png"))
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.line((200, 235, 200, 60), fill="#D5342B", width=7); d.ellipse((188, 188, 212, 212), fill="#D5342B")
    im.save(os.path.join(out, "second.png"))


def build(duration=60):
    # ---- shell
    for i in range(8):                                                            # carpet strips
        P([2.96, 0.4, Z1 - Z0], [X0 + 1.5 + 3 * i, -0.2, 0], "#6E7A86" if i % 2 else "#67737F", floor=True, noShadow=True)
    P([X1 - X0, 0.3, Z1 - Z0], [2, -0.6, 0], "#3C444C", floor=True, noShadow=True)
    P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [2, H + 0.25, 0], "#E9EAE8", flat=True, noShadow=True)
    for x in range(-8, 14, 4):
        P([0.07, 0.05, Z1 - Z0], [x, H - 0.03, 0], "#CDD0CF", flat=True, noShadow=True)
    for z in range(-8, 11, 4):
        P([X1 - X0, 0.04, 0.07], [2, H - 0.08, z], "#CDD0CF", flat=True, noShadow=True)
    for x in (-2, 6):
        for z in (-6, 2, 6):
            P([3.4, 0.12, 1.6], [x, H - 0.12, z], None, glow="#FFF8EA")
    P([T, H, Z1 - Z0], [X0 - T / 2, H / 2, 0], "#D9D3C8")
    P([T, H, Z1 - Z0], [X1 + T / 2, H / 2, 0], "#D9D3C8")
    # ---- boss side: window x -8..8, y 2.2..10
    a, b, y0, y1 = -8.0, 8.0, 2.2, 10.0
    WB = "#3E4A57"
    P([a - X0 + T, H, T], [(X0 - T + a) / 2, H / 2, Z0 - T / 2], WB)
    P([X1 + T - b, H, T], [(b + X1 + T) / 2, H / 2, Z0 - T / 2], WB)
    P([b - a, y0, T], [0, y0 / 2, Z0 - T / 2], WB)
    P([b - a, H - y1, T], [0, (H + y1) / 2, Z0 - T / 2], WB)
    FR = "#22262C"
    P([b - a + 0.3, 0.3, 1.0], [0, y0, Z0 - 0.15], FR); P([b - a + 0.3, 0.3, 0.8], [0, y1, Z0 - 0.17], FR)
    for x in (-7.9, -2.7, 2.7, 7.9):
        P([0.24, y1 - y0 - 0.25, 0.5], [x, (y0 + y1) / 2, Z0 - 0.3], FR)
    P([b - a - 0.4, 0.16, 0.36], [0, 7.7, Z0 - 0.3], FR)
    # city: rows of towers with window bands, paler with distance
    rs = __import__("random").Random(4)
    for zc, col, win, n, hmin, hmax in ((-62, "#B4CBE0", "#C6D8E8", 13, 14, 30), (-44, "#8FAECB", "#B5CCE0", 10, 6, 19)):
        for i in range(n):
            x = (i - (n - 1) / 2) * (5.6 if zc < -50 else 5.4) + rs.uniform(-.8, .8); h = rs.uniform(hmin, hmax); w = rs.uniform(3.4, 4.6)
            P([w, h + 14, 3], [x, h / 2 - 7, zc], col, flat=True, noShadow=True)
            for y in range(int(h) // 2):
                if h - 1.4 - 2 * y > -6:
                    P([w - 0.9, 0.7, 0.1], [x, h - 1.4 - 2 * y, zc + 1.6], win, flat=True, noShadow=True)
    # credenza under the window, plant, award, books
    P([7.0, 1.9, 1.5], [-3.6, 0.95, Z0 + 0.85], "#5B3D28"); P([7.2, 0.14, 1.65], [-3.6, 1.99, Z0 + 0.88], "#6E4B31")
    for i, (c, h) in enumerate((("#B5413A", 1.0), ("#E0B04A", 0.85), ("#3D6FA5", 1.1), ("#3F8A63", 0.92))):
        P([0.26, h, 0.8], [-6.2 + 0.31 * i, 2.06 + h / 2, Z0 + 0.8], c)
    P([0.5, 0.2, 0.5], [-1.1, 2.17, Z0 + 0.8], "#2A2A2E"); P([0.16, 0.6, 0.16], [-1.1, 2.55, Z0 + 0.8], "#D8B04C"); P([0.6, 0.6, 0.6], [-1.1, 3.05, Z0 + 0.8], "#E8C25A", shape="sphere")
    plant(5.6, Z0 + 1.6, 1.0)
    # ---- candidate side: wall with a door, poster, clock
    P([X1 - X0 + 2 * T, H, T], [2, H / 2, Z1 + T / 2], "#C9D2CF")
    P([X1 - X0, 2.9, 0.12], [2, 1.55, Z1 - 0.06], "#9FB0AC")                                # wainscot
    P([X1 - X0, 0.18, 0.24], [2, 3.08, Z1 - 0.12], "#F1F1EC"); P([X1 - X0, 0.5, 0.2], [2, 0.42, Z1 - 0.1], "#F1F1EC")
    dx = -5.4
    P([4.7, 8.1, 0.36], [dx, 4.09, Z1 - 0.18], "#F1F1EC"); P([4.0, 7.6, 0.5], [dx, 3.87, Z1 - 0.21], "#8A5B3A")   # door
    P([1.1, 4.4, 0.56], [dx - 0.9, 4.9, Z1 - 0.23], "#BFD6E2"); P([0.2, 0.9, 0.7], [dx + 1.55, 3.7, Z1 - 0.25], "#D9DADC")
    P([3.0, 4.0, 0.16], [3.2, 7.1, Z1 - 0.08], "#15171B"); P([2.76, 3.7, 0.02], [3.2, 7.1, Z1 - 0.2], None, decal=IMG + "poster.png")
    P([1.9, 1.9, 0.02], [-0.6, 9.0, Z1 - 0.06], None, decal=IMG + "clock.png")
    P([1.9, 1.9, 0.02], [-0.6, 9.0, Z1 - 0.1], None, decal=IMG + "second.png",
      keys=[{"t": k, "rotZ": round(k * PI / 30, 4), "ease": "step"} for k in range(1, int(duration) + 1)])
    plant(7.6, Z1 - 1.7, 1.15)
    # left wall: a bookcase; right wall: framed certificates (side views)
    P([1.3, 8.2, 6.0], [X0 + 0.65, 4.1, 0], "#5B3D28")
    cols = ["#B5413A", "#3D6FA5", "#E0B04A", "#3F8A63", "#8D5BA6", "#D9D4C6"]
    for s in range(4):
        y = 0.6 + 1.95 * s
        P([0.1, 1.65, 5.6], [X0 + 1.33, y + 0.83, 0], "#3B271A")
        z = -2.6
        while z < 2.3:
            w, h = rs.uniform(.22, .42), rs.uniform(1.0, 1.45)
            P([0.5, h, w], [X0 + 1.5, y + h / 2 + 0.02, z + w / 2], rs.choice(cols)); z += w + (0.04 if rs.random() < .85 else .7)
        P([0.62, 0.12, 5.7], [X0 + 1.58, y - 0.05, 0], "#6E4B31")
    # ---- desk
    WD, WD2 = "#7A4C2E", "#5E3921"
    P([9.0, 0.25, 3.8], [0, DESK_TOP - 0.125, 0], WD)
    for x in (-4.1, 4.1):
        P([0.4, DESK_TOP - 0.25, 3.3], [x, (DESK_TOP - 0.25) / 2, 0], WD2)
    P([7.8, 2.2, 0.2], [0, 1.95, 0], WD2)
    def D(size, pos, color=None, **kw):
        return P(size, [pos[0], DESK_TOP + pos[1], pos[2]], color, noCollide=True, **kw)
    D([0.95, 0.03, 1.27], [0.12, 0.02, -0.62], None, image=IMG + "resume.png", rotY=PI + 0.06)
    # laptop, turned to the boss (screen's back to the candidate)
    lr, lx, lz = 0.35, -2.75, -0.55
    D([1.9, 0.09, 1.25], [lx, 0.05, lz], "#B9BDC3", rotY=lr); D([1.82, 1.25, 0.08], [lx + 0.75 * math.sin(lr), 0.72, lz + 0.68 * math.cos(lr)], "#A9AEB5", rotY=lr, rotX=0.25)
    # name plate facing the candidate
    D([2.0, 0.5, 0.3], [2.3, 0.25, 0.1], "#C9A24B"); P([1.9, 0.46, 0.02], [2.3, DESK_TOP + 0.26, 0.29], None, decal=IMG + "plate.png", rotY=PI)
    D([0.46, 0.55, 0.46], [2.75, 0.28, -1.05], "#F4F4F2", shape="cylinder"); D([0.38, 0.04, 0.38], [2.75, 0.58, -1.05], "#4A2C1A", shape="cylinder"); D([0.1, 0.32, 0.3], [3.02, 0.28, -1.05], "#F4F4F2")   # mug
    D([0.42, 0.6, 0.42], [3.5, 0.3, -0.9], "#2B2F36", shape="cylinder")                    # pen cup
    for i, c in enumerate(("#D5342B", "#2457C5", "#F2C230")):
        D([0.07, 0.95, 0.07], [3.42 + 0.09 * i, 0.72, -0.94 + 0.05 * i], c, shape="cylinder", rotZ=0.12 * (1 - i))
    D([0.4, 0.75, 0.4], [-1.75, 0.38, 1.0], "#CFE6F2", shape="cylinder", alpha=0.35); D([0.34, 0.45, 0.34], [-1.75, 0.24, 1.0], "#A9D3EA", shape="cylinder", alpha=0.55)   # water
    # ---- chairs
    LE, LE2 = "#6B4230", "#57341F"
    P([2.3, 0.45, 2.4], [0, SEAT - 0.225, BOSS[2] - 0.2], LE, noCollide=True)
    P([2.2, 3.0, 0.45], [0, 3.4, BOSS[2] - 1.25], LE, noCollide=True)
    for y in (2.7, 3.45, 4.2):
        P([2.05, 0.06, 0.08], [0, y, BOSS[2] - 1.02], LE2, noCollide=True)
    P([0.35, 1.1, 0.35], [0, 0.9, BOSS[2]], "#2B2D31", shape="cylinder", noCollide=True)
    for k in range(3):
        P([2.3, 0.22, 0.26], [0, 0.24 + 0.035 * k, BOSS[2]], "#2B2D31", rotY=k * PI / 3, noCollide=True)
    G, G2 = "#4C6E8C", "#2B2D31"
    P([2.2, 0.3, 2.2], [0, SEAT - 0.15, CAND[2] + 0.15], G, noCollide=True)
    P([2.1, 2.0, 0.3], [0, 3.1, CAND[2] + 1.27], G, noCollide=True)
    for sx in (-0.95, 0.95):
        P([0.16, 1.6, 0.16], [sx, 0.8, CAND[2] - 0.75], G2, noCollide=True); P([0.16, 2.6, 0.16], [sx, 1.3, CAND[2] + 1.52], G2, noCollide=True)
    return PROPS


def plant(x, z, s):
    P([1.4 * s, 1.5 * s, 1.4 * s], [x, 0.75 * s, z], "#E8E6E0", shape="cylinder"); P([1.2 * s, 0.1, 1.2 * s], [x, 1.5 * s, z], "#4A3323", shape="cylinder")
    P([0.16, 2.0 * s, 0.16], [x, 2.4 * s, z], "#5F4A2E", shape="cylinder")
    for k in range(9):
        a, r, y = k * 2.4, 0.55 * s, (2.5 + 0.28 * k) * s
        P([0.75 * s, 0.09, 1.7 * s], [x + r * math.sin(a), y, z + r * math.cos(a)], ["#3E7D45", "#4D9354", "#35703D"][k % 3], rotY=a, rotX=-0.45, noCollide=True)
