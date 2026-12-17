"""Night wake: the noob sleeps in his bedroom (the bedroom set), wakes with a start, sits up, sees the wall clock says
2:00 AM, smiles calmly, lies back down (seen from above his pillow) and - cut - he is lying on a bed of flowers in a
grassy field at dawn, the camera slowly rising away from him.
Run: python3 shorts/night-wake/build_script.py [--field-views]  -> script.json, clock.png, build/timeline.json, build/voice.wav"""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
from sets import bedroom as bd            # noqa: E402
from tools.zfight import zfight_check     # noqa: E402

PI = math.pi
FPS = 30
FIELD_VIEWS = "--field-views" in sys.argv   # stills of the field alone

# ------------------------------------------------------------------ timing (seconds)
T_WAKE = 3.0          # 3 s of sleep, then he bolts upright (startled face)
T_LOOK = 4.0          # turns his head to the clock
T_CLOCK = 4.45        # cut: the clock, 2:00 AM
T_FRONT = 5.85        # cut: from his front, head back to the front, calm happy smile
T_TOP = 7.45          # cut: top view above his pillow; he is still sitting (out of frame)
T_FALL = 7.75         # lies back: his head comes into view onto the pillow
FALL = 0.6
T_FIELD = T_FALL + FALL + 0.3   # lands, a small bounce, cut: the flower field
END = T_FIELD + 5.5
DUR = END
if FIELD_VIEWS: T_FIELD = -1     # the field from the start (for checking it)

# ------------------------------------------------------------------ night version of the bedroom set, shown until the cut
def dark(hexc, k):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k * 1.05), int(min(255, b * k * 1.35)))

ROOM = [-1, T_FIELD]
props = []
for p in bd.PROPS:
    q = dict(p)
    n = q.get("name", "")
    if n == "sky glow": q["glow"] = "#1A2452"                      # night sky
    elif n == "diffuser": q.pop("glow"); q["color"] = "#CFC6B2"   # ceiling light off
    elif n == "hall light": q.pop("glow"); q["color"] = "#8A857C"  # hall light off
    elif n == "lamp shade": q.pop("color", None); q["glow"] = "#E9A65A"   # desk lamp left on, low
    elif q.get("flat"):                                           # garden outside: moonlit, dim blue
        if q.get("color"): q["color"] = dark(q["color"], 0.32)
    if any(w in n for w in ("blanket", "sheet", "fold", "mattress", "pillow")): q["noCollide"] = True   # bedding he lies on
    if q.get("floor"): q.pop("floor")        # the noob is placed by hand; no lifting onto floors
    q["show"] = ROOM
    props.append(q)

# digital wall clock on the window wall, right of the window: glowing red 7-segment "2:00 AM"
CLK = [3.6, 6.3, bd.Z0 + 0.13]
props += [
    {"id": "clock", "size": [2.6, 0.22, 1.3], "pos": CLK, "rotX": PI / 2, "color": "#1C1C22", "name": "clock body", "show": ROOM},
    {"id": "clockFace", "size": [2.3, 0.04, 1.05], "pos": [CLK[0], CLK[1], CLK[2] + 0.13], "rotX": PI / 2,
     "image": "/shorts/night-wake/clock.png", "imageGlow": True, "noShadow": True, "name": "clock screen", "show": ROOM},
]

from PIL import Image, ImageDraw, ImageFilter   # noqa: E402
SEG = {"A": "abcefg", "M": "abcef", "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def seg_digit(g, x, y, w, h, t, ch, col):
    """A seven-segment digit (slanted a little, like an LED clock): top-left (x, y), size w x h, segment thickness t."""
    sl = 0.12 * w
    def P(px, py): return (x + px + sl * (1 - py / h), y + py)   # slant: top leans right
    def hseg(py):
        return [P(t * 0.6, py), P(t * 1.1, py - t / 2), P(w - t * 1.1, py - t / 2), P(w - t * 0.6, py), P(w - t * 1.1, py + t / 2), P(t * 1.1, py + t / 2)]
    def vseg(px, y0, y1):
        return [P(px, y0 + t * 0.6), P(px + t / 2, y0 + t * 1.1), P(px + t / 2, y1 - t * 1.1), P(px, y1 - t * 0.6), P(px - t / 2, y1 - t * 1.1), P(px - t / 2, y0 + t * 1.1)]
    m = h / 2
    shapes = {"a": hseg(t / 2), "g": hseg(m), "d": hseg(h - t / 2), "f": vseg(t / 2, 0, m), "b": vseg(w - t / 2, 0, m),
              "e": vseg(t / 2, m, h), "c": vseg(w - t / 2, m, h)}
    for k in "abcdefg":   # unlit segments show faintly, like a real LED display
        g.polygon(shapes[k], fill=col if k in SEG[ch] else (46, 8, 8))

W_, H_ = 920, 420
lay = Image.new("RGB", (W_, H_), (0, 0, 0)); g = ImageDraw.Draw(lay)
RED = (255, 40, 30)
DW, DH, TH, Y0 = 150, 270, 30, 70
xs = [30, 0, 290, 480]
seg_digit(g, xs[0], Y0, DW, DH, TH, "2", RED)
for cy in (Y0 + DH * 0.3, Y0 + DH * 0.7):    # the colon
    g.ellipse([xs[0] + DW + 48, cy - 18, xs[0] + DW + 84, cy + 18], fill=RED)
seg_digit(g, xs[2], Y0, DW, DH, TH, "0", RED)
seg_digit(g, xs[3], Y0, DW, DH, TH, "0", RED)
def seg_letters(g, x, y, s, col):   # "AM" in segment style
    t = s * 0.22
    A = [(x, y + s), (x, y + t), (x + t, y), (x + s * 0.7, y), (x + s * 0.7 + t, y + t), (x + s * 0.7 + t, y + s)]
    g.line(A, fill=col, width=int(t), joint="curve"); g.line([(x, y + s * 0.55), (x + s * 0.7 + t, y + s * 0.55)], fill=col, width=int(t))
    mx = x + s * 1.05
    g.line([(mx, y + s), (mx, y), (mx + s * 0.45, y + s * 0.5), (mx + s * 0.9, y), (mx + s * 0.9, y + s)], fill=col, width=int(t), joint="curve")
seg_digit(g, 665, Y0 + DH - 125, 70, 125, 16, "A", RED)
seg_digit(g, 760, Y0 + DH - 125, 95, 125, 16, "M", RED)
g.polygon([(760 + 47 + 0.12 * 95 * 0.9 - 8, Y0 + DH - 120), (760 + 47 + 0.12 * 95 * 0.9 + 8, Y0 + DH - 120), (760 + 47 + 0.12 * 95 * 0.5 + 8, Y0 + DH - 62), (760 + 47 + 0.12 * 95 * 0.5 - 8, Y0 + DH - 62)], fill=RED)   # M's middle stroke
glow = lay.filter(ImageFilter.GaussianBlur(22)); glow2 = lay.filter(ImageFilter.GaussianBlur(6))
im = Image.new("RGB", (W_, H_), (6, 2, 3))
from PIL import ImageChops   # noqa: E402
im = ImageChops.add(im, glow.point(lambda v: min(255, int(v * 2.0))))
im = ImageChops.add(im, glow2)
im = ImageChops.lighter(im, lay.point(lambda v: min(255, int(v * 1.0))))
im = ImageChops.add(im, lay.filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: int(v * 0.25)))   # hot core
im = im.resize((H_, W_)).transpose(Image.ROTATE_90)    # the box's top face maps the image turned and squeezed (checked in a still)
im.save(os.path.join(HERE, "clock.png"))

# ------------------------------------------------------------------ the dawn field: grass, a bed of flowers where the bed was, flowers all round
FIELD = [T_FIELD, 999]
BX0, BX1, BZ0, BZ1 = bd.BX0, bd.BX1, bd.BZ0, bd.BZ1     # the bed's footprint = the flower bed
SURF = bd.MT + 0.16                                     # the top he lies on (same as the blanket top)
rnd = random.Random(7)
GRASS = ["#5F9C3D", "#64A141", "#5A963A", "#68A445"]
PETALS = ["#F7F2F4", "#FFD84A", "#FF8FB8", "#E84D6B", "#B07CF2", "#FFFFFF", "#FFA34D", "#8EC8FF"]
props.append({"size": [260, 0.6, 260], "pos": [0, -0.3, 0], "color": "#5C9A3A", "noShadow": True, "name": "field", "show": FIELD})
for k in range(70):   # patches of lighter / darker grass, so the ground isn't one flat colour from above
    x, z = rnd.uniform(-45, 45), rnd.uniform(-45, 45)
    if BX0 - 2 < x < BX1 + 2 and BZ0 - 2 < z < BZ1 + 2: continue
    props.append({"shape": "cylinder", "size": [rnd.uniform(3, 9), 0.02 + 0.004 * (k % 5), rnd.uniform(3, 9)], "pos": [x, 0.01 + 0.004 * (k % 5), z],
                  "color": rnd.choice(GRASS), "noShadow": True, "noCollide": True, "show": FIELD})
for k in range(220):  # grass clumps: soft low mounds in a few greens (read as tufts from above)
    x, z = rnd.uniform(-24, 24), rnd.uniform(-24, 20)
    if BX0 - 0.6 < x < BX1 + 0.6 and BZ0 - 0.6 < z < BZ1 + 0.6: continue
    r = rnd.uniform(0.5, 1.1)
    props.append({"shape": "sphere", "size": [r, 0.18, r * rnd.uniform(0.8, 1.3)], "pos": [x, 0.05, z], "color": rnd.choice(["#6BAA45", "#4F8A33", "#79B552", "#5B9A3B"]),
                  "noShadow": True, "noCollide": True, "show": FIELD})

def flower(x, y, z, s, col, stem=True):
    out = []
    if stem: out.append({"shape": "cylinder", "size": [0.07 * s, y, 0.07 * s], "pos": [x, y / 2, z], "color": "#3E7A2C", "noShadow": True, "noCollide": True})
    for a in range(5):      # five petals round a centre
        ang = a * 2 * PI / 5 + x * 3.1
        out.append({"shape": "sphere", "size": [0.32 * s, 0.1 * s, 0.32 * s], "pos": [x + 0.2 * s * math.cos(ang), y, z + 0.2 * s * math.sin(ang)],
                    "color": col, "noShadow": True, "noCollide": True})
    out.append({"shape": "sphere", "size": [0.2 * s, 0.14 * s, 0.2 * s], "pos": [x, y + 0.03 * s, z], "color": "#F2B32A" if col != "#FFD84A" else "#B8651E",
                "noShadow": True, "noCollide": True})
    return out

# the flower bed: a soft green mound the size of the bed, its top just under him, thick with flowers
cx, cz = (BX0 + BX1) / 2, (BZ0 + BZ1) / 2
IN = 0.55   # the core sits inside a ring of leafy bushes, so no hard box edge shows
props.append({"size": [BX1 - BX0 - 2 * IN, SURF - 0.25, BZ1 - BZ0 - 2 * IN], "pos": [cx, (SURF - 0.25) / 2, cz], "color": "#4E8A33", "name": "flower bed", "noCollide": True, "show": FIELD})
props.append({"shape": "sphere", "size": [BX1 - BX0 + 0.6, 0.9, BZ1 - BZ0 + 0.6], "pos": [cx, SURF - 0.55, cz], "color": "#548F38", "noCollide": True, "show": FIELD})
ring = []
per = 2 * ((BX1 - BX0) + (BZ1 - BZ0))
for k in range(34):   # bushes round the edge, low at the bottom, rounded at the top
    d = k / 34 * per
    if d < BX1 - BX0: x, z = BX0 + d, BZ0
    elif d < (BX1 - BX0) + (BZ1 - BZ0): x, z = BX1, BZ0 + d - (BX1 - BX0)
    elif d < 2 * (BX1 - BX0) + (BZ1 - BZ0): x, z = BX1 - (d - (BX1 - BX0) - (BZ1 - BZ0)), BZ1
    else: x, z = BX0, BZ1 - (d - 2 * (BX1 - BX0) - (BZ1 - BZ0))
    for (yy, r) in ((0.75, rnd.uniform(1.5, 1.9)), (1.75, rnd.uniform(1.2, 1.5))):
        props.append({"shape": "sphere", "size": [r, r * 0.95, r], "pos": [x + rnd.uniform(-0.15, 0.15), yy, z + rnd.uniform(-0.15, 0.15)],
                      "color": rnd.choice(["#4C8A31", "#579639", "#4A812F", "#5F9E3F"]), "noCollide": True, "show": FIELD})
        ring.append((x, yy, z, r))
for (x, yy, z, r) in ring:   # flowers dotted over the bushes' outer side
    for j in range(2):
        ox, oz = x - cx, z - cz; L = math.hypot(ox, oz) or 1
        a = math.atan2(oz, ox) + rnd.uniform(-0.6, 0.6); h = yy + rnd.uniform(-0.2, 0.35)
        px, pz = x + math.cos(a) * r * 0.45, z + math.sin(a) * r * 0.45
        for q in flower(px, h, pz, rnd.uniform(0.8, 1.1), rnd.choice(PETALS), stem=False):
            q["show"] = FIELD; props.append(q)
for k in range(150):
    x, z = rnd.uniform(BX0 - 0.2, BX1 + 0.2), rnd.uniform(BZ0 - 0.2, BZ1 + 0.2)
    under = -5.5 < x < 0.1 and abs(z - cz) < 1.9          # under his body: hidden, skip
    if under and rnd.random() < 0.85: continue
    edge = min(x - BX0, BX1 - x, z - BZ0, BZ1 - z)
    y = SURF - 0.05 + 0.18 * rnd.random() - (0.35 if edge < 0.2 else 0)
    for q in flower(x, y, z, rnd.uniform(0.9, 1.3), rnd.choice(PETALS), stem=False):
        q["show"] = FIELD; props.append(q)
for k in range(170):  # scattered over the field
    x, z = rnd.uniform(-20, 20), rnd.uniform(-20, 16)
    if BX0 - 0.8 < x < BX1 + 0.8 and BZ0 - 0.8 < z < BZ1 + 0.8: continue
    for q in flower(x, rnd.uniform(0.35, 0.8), z, rnd.uniform(0.8, 1.3), rnd.choice(PETALS)):
        q["show"] = FIELD; props.append(q)

# ------------------------------------------------------------------ the noob
NOOB = [-3.2, round(SURF + 0.06 - 0.5, 3), bd.BZC]
CLOOK = {"look": 0.42, "up": 0.28}        # head turn to the clock
FD = 0.12                                 # action cross-fade: each action holds until the next has fully faded in

def seq(char, items):
    """items: (anim, start, extra); each ends once the next is fully in, so the pose never dips to standing between them."""
    out = []
    for i, (anim, st, ex) in enumerate(items):
        end = items[i + 1][1] + FD + 0.05 if i + 1 < len(items) else 999
        out.append({"char": char, "anim": anim, "start": st, "end": end, "fade": FD, **ex})
    out[0]["start"] = -1
    return out

actions = seq("noob", [
    ("sleepLie", -1, {}),
    ("sitUp", T_WAKE, {"fade": 0.03}),
    ("sitLookAt", T_LOOK, CLOOK),
    ("sitLookAt", T_FRONT - 0.1, {"look": 0.0, "up": -0.05, "fade": 0.3}),   # head back to the front
    ("fallBack", T_FALL, {"fall": FALL, "look": 0.0, "bounce": 0.12, "fade": 0.05}),
]) if not FIELD_VIEWS else [{"char": "noob", "anim": "sleepLie", "start": -1, "end": 999, "fade": 0.01}]
actions += [
    {"char": "noob", "face": "drool", "start": -1, "end": T_WAKE},
    {"char": "noob", "face": "startled", "start": T_WAKE, "end": T_FRONT},
    {"char": "noob", "face": "smile", "start": T_FRONT, "end": 999},
]

# ------------------------------------------------------------------ camera
HEAD_LIE = [-5.0, 3.0, bd.BZC]            # where his head lands on the pillow
TOP_POS = [HEAD_LIE[0] + 0.25, 8.9, HEAD_LIE[2]]   # above the pillow, just under the ceiling; screen-up = toward the headboard
TOP_TGT = [HEAD_LIE[0] - 0.35, 2.4, HEAD_LIE[2]]
shots = [
    # 1: asleep, slow linear zoom in from the foot of the bed
    {"start": 0, "type": "medium", "focus": "noob", "move": "static", "follow": False,
     "pos": [3.6, 6.6, -1.0], "target": [-3.0, 2.9, -5.6], "fov": 56,
     "endPos": [0.2, 5.0, -3.2], "endTarget": [-3.6, 3.0, -5.65], "endFov": 46, "moveEase": "linear", "handheld": 0.5},
    # 2: hard cut as he bolts upright (from the foot of the bed, facing him)
    {"start": T_WAKE, "in": "cut", "type": "medium", "focus": "noob", "move": "static", "follow": False,
     "pos": [4.4, 5.2, -4.5], "target": [-3.1, 4.6, -5.75], "fov": 52},
    # 3: the clock, tilting up onto it
    {"start": T_CLOCK, "in": "up", "type": "close", "focus": "clock", "move": "static", "follow": False,
     "pos": [2.3, 5.3, -2.0], "target": [3.6, 6.25, -7.8], "fov": 52, "endPos": [2.4, 5.35, -2.5], "endTarget": [3.6, 6.25, -7.8], "endFov": 48, "moveEase": "linear"},
    # 4: from his front, close: he turns back and smiles, calm
    {"start": T_FRONT, "in": "down", "type": "close", "focus": "noob", "move": "static", "follow": False,
     "pos": [1.4, 5.7, -5.7], "target": [-3.2, 5.35, -5.7], "fov": 46, "endPos": [1.0, 5.7, -5.7], "endFov": 44, "moveEase": "linear"},
    # 5: top view above the pillow; he lies back into frame
    {"start": T_TOP, "in": "cut", "type": "top", "focus": "noob", "move": "static", "follow": False,
     "pos": TOP_POS, "target": TOP_TGT, "fov": 52, "handheld": 0.35},
    # 6: the field, same camera, slowly rising away from him (zoom out)
    {"start": T_FIELD, "in": "cut", "type": "top", "focus": "noob", "move": "static", "follow": False,
     "pos": TOP_POS, "target": TOP_TGT, "fov": 52, "endPos": [-1.6, 30, bd.BZC], "endTarget": [-2.2, 2.4, bd.BZC], "endFov": 56,
     "moveEase": "linear", "handheld": 0.35,
     "light": {"ambient": 0.52, "ambientSky": "#A9A2D8", "ambientGround": "#55603F",   # dawn: soft lilac sky light, low warm sun
               "key": 1.05, "keyColor": "#FFA978", "keyDir": [0.8, -0.38, 0.3],
               "fill": 0.15, "fillColor": "#9AA8E8", "rim": 0.35, "exposure": 0.92}},
]
if FIELD_VIEWS:
    shots = [{"start": 0, "type": "top", "focus": "noob", "move": "static", "follow": False, "pos": TOP_POS, "target": TOP_TGT, "fov": 52,
              "endPos": [-1.6, 30, bd.BZC], "endTarget": [-2.2, 2.4, bd.BZC], "endFov": 56, "moveEase": "linear", "handheld": 0, "light": shots[-1]["light"]}]

script = {
    "fps": FPS, "duration": round(DUR, 3), "captions": False, "lighting": "skit",
    "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018},
    "handheld": 0.8,
    "lightingOverrides": {   # 2 AM: cool moonlight through the window, a low warm lamp, readable not black
        "sky": ["#2B2F6A", "#E89A7C"], "ground": "#1A1F33", "fog": [70, 220],
        "ambient": 0.42, "ambientSky": "#6D7DB8", "ambientGround": "#2C2A40",
        "key": 1.0, "keyColor": "#9FB4FF", "keyDir": [0.25, -0.55, 1.0],
        "fill": 0.18, "fillColor": "#7C8CD0", "rim": 0.35, "rimColor": "#8FA2FF",
        "shadowDarkness": 0.35, "exposure": 0.95, "contrast": 1.2, "vignette": 2.6,
        "bloom": {"threshold": 0.6, "weight": 0.45}, "glow": 0.9,
        "grade": {"globalSaturation": -8, "shadowsHue": 235, "shadowsDensity": 30, "shadowsSaturation": 12, "highlightsHue": 220, "highlightsDensity": 10},
    },
    "lights": [
        {"pos": [-1.0, 6.2, -7.0], "color": "#7F97FF", "intensity": 0.55, "range": 14},     # moonlight spilling in at the window
        {"pos": [bd.LX, bd.TOP + 1.5, bd.LZ], "color": "#FFB46A", "intensity": 0.55, "range": 9},   # desk lamp, low
        {"pos": [CLK[0], CLK[1], CLK[2] + 0.8], "color": "#FF4030", "intensity": 0.3, "range": 3.5},  # clock glow on the wall
    ],
    "characters": {"noob": {"position": NOOB, "rotationY": PI / 2, "outfit": False, "accessories": ["scarf"], "faceY": 0.1,
                            "bob": False, "autoWalk": False}},
    "dialogue": [],
    "actions": actions,
    "props": props,
    "autoFrame": False, "charFlat": 0.35,
    "shots": shots,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"))

# ------------------------------------------------------------------ silent scene: timeline + room tone, clock ticks, a jolt, a soft thump, birds at dawn
b = os.path.join(HERE, "build"); os.makedirs(b, exist_ok=True)
json.dump({"duration": round(DUR, 3), "lines": [], "beats": []}, open(os.path.join(b, "timeline.json"), "w"))
land = T_FALL + FALL
birds = "+".join(f"0.05*sin(2*PI*(3200+900*sin(2*PI*14*(t-{s0:.2f})))*t)*exp(-12*(t-{s0:.2f}))*gte(t,{s0:.2f})"
                 for s0 in (T_FIELD + 0.4, T_FIELD + 0.55, T_FIELD + 1.9, T_FIELD + 2.05, T_FIELD + 3.4, T_FIELD + 4.3, T_FIELD + 4.45))
expr = ("0.003*(random(0)-0.5)"
        f"+0.05*sin(2*PI*2600*t)*exp(-90*mod(t,1))*lt(t,{T_FIELD:.3f})"                       # clock tick each second (room only)
        f"+0.25*sin(2*PI*80*(t-{land:.3f}))*exp(-14*(t-{land:.3f}))*gte(t,{land:.3f})*lt(t,{T_FIELD:.3f})"   # soft thump as he lands
        f"+0.12*sin(2*PI*180*(t-{T_WAKE:.3f}))*exp(-14*(t-{T_WAKE:.3f}))*gte(t,{T_WAKE:.3f})"   # jolt at the wake-up
        f"+{birds}")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={DUR:.3f}",
                "-af", "lowpass=f=7000", os.path.join(b, "voice.wav")], check=True)
print("ok", len(props), "props, duration", round(DUR, 2), "s, zfight:", len(zfight_check(props)))
