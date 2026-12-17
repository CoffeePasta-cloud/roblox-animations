"""Night wake: the noob sleeps in his bedroom (the bedroom set), wakes with a start, sits up, sees the wall clock says
2:00 AM and flops back onto the bed in slow motion, bouncing as he lands.
Run: python3 shorts/night-wake/build_script.py  -> script.json, clock.png, build/timeline.json, build/voice.wav"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
from sets import bedroom as bd            # noqa: E402
from tools.zfight import zfight_check      # noqa: E402

PI = math.pi
FPS = 30

# ------------------------------------------------------------------ night version of the set
def dark(hexc, k):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k * 1.05), int(min(255, b * k * 1.35)))

props = []
for p in bd.PROPS:
    q = dict(p)
    n = q.get("name", "")
    if n == "sky glow": q["glow"] = "#1A2452"                      # night sky
    elif n == "diffuser": q.pop("glow"); q["color"] = "#CFC6B2"   # ceiling light off
    elif n == "hall light": q.pop("glow"); q["color"] = "#8A857C"  # hall light off
    elif q.get("flat"):                                           # garden outside: moonlit, dim blue
        if q.get("color"): q["color"] = dark(q["color"], 0.32)
    if any(w in n for w in ("blanket", "sheet", "fold", "mattress", "pillow")): q["noCollide"] = True   # bedding he lies on
    props.append(q)

# the desk lamp is left on, very low (a warm night light)
LX, LZ, TOP = bd.LX, bd.LZ, bd.TOP
for q in props:
    if q.get("name") == "lamp shade": q.pop("color", None); q["glow"] = "#E9A65A"

# digital wall clock on the window wall, right of the window: reads 2:00 AM
CLK = [3.6, 6.3, bd.Z0 + 0.13]
props += [
    {"id": "clock", "size": [2.6, 0.22, 1.3], "pos": CLK, "rotX": PI / 2, "color": "#1C1C22", "name": "clock body"},
    {"id": "clockFace", "size": [2.3, 0.04, 1.05], "pos": [CLK[0], CLK[1], CLK[2] + 0.13], "rotX": PI / 2,
     "image": "/shorts/night-wake/clock.png", "imageGlow": True, "noShadow": True, "name": "clock screen"},
]

# clock face image: red digits "2:00" + "AM" on black
from PIL import Image, ImageDraw, ImageFont   # noqa: E402
W_, H_ = 920, 420
im = Image.new("RGB", (W_, H_), (8, 6, 10)); g = ImageDraw.Draw(im)
font = None
for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
    if os.path.exists(fp): font = ImageFont.truetype(fp, 250); small = ImageFont.truetype(fp, 90); break
if font is None:
    font = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/PatrickHand.ttf"), 330); small = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/PatrickHand.ttf"), 110)
g.text((45, H_ / 2), "2:00", font=font, fill=(255, 52, 40), anchor="lm")
g.text((W_ - 35, H_ * 0.70), "AM", font=small, fill=(255, 52, 40), anchor="rm")
im = {"": im, "r90": im.transpose(Image.ROTATE_90), "r90s": im.resize((H_, W_)).transpose(Image.ROTATE_90), "r270": im.transpose(Image.ROTATE_270), "r90f": im.transpose(Image.ROTATE_90).transpose(Image.FLIP_LEFT_RIGHT), "r270f": im.transpose(Image.ROTATE_270).transpose(Image.FLIP_LEFT_RIGHT)}[os.environ.get("CLKV", "r90s")]
im.save(os.path.join(HERE, "clock.png"))

# ------------------------------------------------------------------ timing (scene seconds; slow motion stretches the fall)
T_WAKE = 3.0          # 3 s of sleep, then he bolts upright
T_LOOK = 4.0          # turns to the clock
T_CLOCK = 4.45        # cut: the clock
T_BACK = 5.85         # cut: back to him, staring
T_FALL = 6.5          # flops back
FALL = 0.55           # tips back in 0.55 s, then bounces
SLOW = {"from": T_FALL - 0.1, "to": T_FALL + 1.75, "rate": 0.33}
END = T_FALL + 2.35
DUR = END + (SLOW["to"] - SLOW["from"]) * (1 / SLOW["rate"] - 1)

def out_t(t):  # scene -> output time
    if t <= SLOW["from"]: return t
    if t <= SLOW["to"]: return SLOW["from"] + (t - SLOW["from"]) / SLOW["rate"]
    return t + (SLOW["to"] - SLOW["from"]) * (1 / SLOW["rate"] - 1)

SURF = bd.MT + 0.16                       # blanket top
NOOB = [-2.4, round(SURF + 0.06 - 0.5, 3), bd.BZC]
CLOOK = {"look": 0.42, "up": 0.28}        # head turn to the clock

script = {
    "fps": FPS, "duration": round(DUR, 3), "captions": False, "lighting": "skit",
    "slowmo": [SLOW],
    "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018},
    "handheld": 0.8,
    "lightingOverrides": {   # 2 AM: cool moonlight through the window, a low warm lamp, readable not black
        "sky": ["#0B1030", "#1A2452"], "ground": "#1A1F33", "fog": [60, 160],
        "ambient": 0.42, "ambientSky": "#6D7DB8", "ambientGround": "#2C2A40",
        "key": 1.0, "keyColor": "#9FB4FF", "keyDir": [0.25, -0.55, 1.0],
        "fill": 0.18, "fillColor": "#7C8CD0", "rim": 0.35, "rimColor": "#8FA2FF",
        "shadowDarkness": 0.35, "exposure": 0.95, "contrast": 1.2, "vignette": 2.6,
        "bloom": {"threshold": 0.7, "weight": 0.35}, "glow": 0.7,
        "grade": {"globalSaturation": -8, "shadowsHue": 235, "shadowsDensity": 30, "shadowsSaturation": 12, "highlightsHue": 220, "highlightsDensity": 10},
    },
    "lights": [
        {"pos": [-1.0, 6.2, -7.0], "color": "#7F97FF", "intensity": 0.55, "range": 14},     # moonlight spilling in at the window
        {"pos": [LX, TOP + 1.5, LZ], "color": "#FFB46A", "intensity": 0.55, "range": 9},     # desk lamp, low
        {"pos": [CLK[0], CLK[1], CLK[2] + 0.8], "color": "#FF4030", "intensity": 0.25, "range": 3.5},  # clock glow on the wall
    ],
    "characters": {"noob": {"position": NOOB, "rotationY": PI / 2, "outfit": False, "accessories": [], "bob": False, "autoWalk": False}},
    "dialogue": [],
    "actions": [
        {"char": "noob", "anim": "sleepLie", "start": -1, "end": T_WAKE, "fadeIn": 0.01, "fade": 0.01},
        {"char": "noob", "anim": "sitUp", "start": T_WAKE, "end": T_LOOK + 0.05, "fade": 0.01},
        {"char": "noob", "anim": "sitLookAt", "start": T_LOOK, "end": T_FALL, "fade": 0.05, **CLOOK},
        {"char": "noob", "anim": "fallBack", "start": T_FALL, "end": END + 1, "fade": 0.04, "fall": FALL, "look": CLOOK["look"]},
        {"char": "noob", "face": "sleepy", "start": -1, "end": T_WAKE},
        {"char": "noob", "face": "shocked", "start": T_WAKE, "end": T_BACK + 0.25},
        {"char": "noob", "face": "unamused", "start": T_BACK + 0.25, "end": T_FALL + FALL},
        {"char": "noob", "face": "sleepy", "start": T_FALL + FALL, "end": END + 1},
    ],
    "props": props,
    "autoFrame": False,
    "shots": [
        # 1: asleep, slow linear zoom in from the foot of the bed
        {"start": 0, "type": "medium", "focus": "noob", "move": "static", "follow": False,
         "pos": [3.6, 6.6, -1.0], "target": [-3.0, 2.9, -5.6], "fov": 56,
         "endPos": [0.2, 5.0, -3.2], "endTarget": [-3.6, 3.0, -5.65], "endFov": 46, "moveEase": "linear", "handheld": 0.5},
        # 2: hard cut as he bolts upright (from the foot of the bed, facing him)
        {"start": T_WAKE, "in": "cut", "type": "medium", "focus": "noob", "move": "static", "follow": False,
         "pos": [4.6, 5.1, -4.5], "target": [-2.3, 4.5, -5.75], "fov": 52},
        # 3: the clock, tilting up onto it
        {"start": T_CLOCK, "in": "up", "type": "close", "focus": "clock", "move": "static", "follow": False,
         "pos": [2.3, 5.3, -2.0], "target": [3.6, 6.25, -7.8], "fov": 52, "endPos": [2.5, 5.35, -2.6], "endTarget": [3.6, 6.25, -7.8], "endFov": 48, "moveEase": "linear"},
        # 4: back to him, side-on, staring; he flops back in slow motion and bounces
        {"start": T_BACK, "in": "down", "type": "medium", "focus": "noob", "move": "static", "follow": False,
         "pos": [3.7, 5.0, -1.4], "target": [-2.7, 3.8, -5.8], "fov": 50,
         "endPos": [2.8, 5.0, -2.0], "endTarget": [-3.1, 3.3, -5.8], "endFov": 48, "moveEase": "linear"},
    ],
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)

# ------------------------------------------------------------------ silent scene: timeline + room tone, clock ticks, a soft thump at the landing
b = os.path.join(HERE, "build"); os.makedirs(b, exist_ok=True)
json.dump({"duration": round(DUR, 3), "lines": [], "beats": []}, open(os.path.join(b, "timeline.json"), "w"))
land = out_t(T_FALL + FALL)
expr = ("0.003*(random(0)-0.5)"
        "+0.05*sin(2*PI*2600*t)*exp(-90*mod(t,1))"                                  # clock tick each second
        f"+0.35*sin(2*PI*70*(t-{land:.3f}))*exp(-9*(t-{land:.3f}))*gte(t,{land:.3f})"    # thump as he lands (slow, deep)
        f"+0.12*sin(2*PI*180*(t-{out_t(T_WAKE):.3f}))*exp(-14*(t-{out_t(T_WAKE):.3f}))*gte(t,{out_t(T_WAKE):.3f})")  # jolt at the wake-up
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={DUR:.3f}",
                "-af", "lowpass=f=7000", os.path.join(b, "voice.wav")], check=True)
n = len(zfight_check(props))
print("ok", len(props), "props, duration", round(DUR, 2), "s, zfight:", n)
