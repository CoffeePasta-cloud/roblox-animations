"""Doom scrolling: the noob sits on the sofa scrolling his phone from day till night without noticing the time.

  day     - noob (black phone in both hands) and his brother on the sofa; the wall clock says 2:00 PM; the brother glances at him
  lapse   - one close-up on the noob: the light goes day -> sunset -> night with no cut; his brother leaves unseen
  night   - dark room, TV off; he laughs, turns to show his brother the phone (screen toward him): the seat is empty;
            confused, he looks up at the clock: 3:47 AM. He slumps back, head up, facepalms with a sad face and wipes it down,
            while the colour slowly drains to black and white.

Silent skit (no voice, no music): the user can add a song on top.
Run: python3 shorts/doom-scroll/build_script.py   then   scripts/render-parallel.sh shorts/doom-scroll
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zfight import zfight_check  # noqa: E402
sys.path.insert(0, ROOT)
from characters import cast  # noqa: E402

PI = math.pi
PROPS = []

# ============================================================ timeline (each beat from the one before)
T_CLK1 = 2.3              # clock insert 2:00 PM
T_BRO1 = T_CLK1 + 1.2     # brother glances at him
T_LAPSE = T_BRO1 + 1.4    # noob close-up, one held shot: the light goes day -> sunset -> night on him (no cut)
T_DUSK = T_LAPSE + 1.6    # (props swap while the close-up hides them: sky, clock)
T_DARK = T_LAPSE + 3.6    # (TV off, ceiling light off)
T_BGONE = T_LAPSE + 2.5   # the brother leaves, off frame
T_SHOW = T_LAPSE + 5.6    # straight from the close-up: he turns to show his brother the phone - the seat is empty
T_EMPTY = T_SHOW + 0.7    # (he notices: confused face)
T_UP = T_SHOW + 2.0       # confused face, looks up at the clock
T_CLK3 = T_UP + 1.3       # clock 3:47 AM
T_END = T_CLK3 + 1.5      # leans back on the sofa, facepalm (hand over the whole face), wipes it down; the colour drains to black and white
T_34 = T_END + 3.6        # then a 3/4 view from his right
DUR = T_34 + 2.6

# ============================================================ clock faces (seven-segment LED, drawn here)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def clock_png(text, ampm, path, col=(255, 52, 40)):
    W, H = 640, 320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 34, fill=(22, 22, 26, 255))
    d.rounded_rectangle([18, 18, W - 19, H - 19], 22, fill=(8, 8, 10, 255))
    dim = (52, 16, 14)

    def digit(x, y, w, h, ch, t=16):
        on = SEG.get(ch, "")
        segs = {"a": [x + t, y, x + w - t, y + t], "d": [x + t, y + h - t, x + w - t, y + h], "g": [x + t, y + h / 2 - t / 2, x + w - t, y + h / 2 + t / 2],
                "f": [x, y + t, x + t, y + h / 2 - t / 2], "b": [x + w - t, y + t, x + w, y + h / 2 - t / 2],
                "e": [x, y + h / 2 + t / 2, x + t, y + h - t], "c": [x + w - t, y + h / 2 + t / 2, x + w, y + h - t]}
        for k, r in segs.items():
            d.rounded_rectangle(r, 6, fill=col if k in on else dim)
    x, y, w, h = 44, 70, 80, 180
    for ch in text:
        if ch == ":":
            for cy in (y + h * 0.3, y + h * 0.7):
                d.ellipse([x + 4, cy - 11, x + 26, cy + 11], fill=col)
            x += 40
            continue
        if ch != " ":
            digit(x, y, w, h, ch)
        x += w + 22
    for i, lab in enumerate(("AM", "PM")):   # AM / PM lamps on the right
        cy = 110 + 80 * i
        on = lab == ampm
        d.ellipse([x + 4, cy - 12, x + 28, cy + 12], fill=col if on else dim)
        for j, c in enumerate(lab):
            pass
        d.text((x + 30, cy - 22), lab, fill=col if on else dim, font=FONT)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(path)   # the decal plane shows its back to +z: mirror so it reads right


from PIL import ImageFont  # noqa: E402
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
CLOCKS = [("2:00", "PM", 0.0, T_DUSK), ("6:30", "PM", T_DUSK, T_DARK), ("3:47", "AM", T_DARK, 99.0)]
for i, (txt, ap, a, b) in enumerate(CLOCKS):
    clock_png(" " + txt if len(txt) == 4 else txt, ap, os.path.join(HERE, f"clock{i}.png"))


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


# ============================================================ living room (from family-sneeze), at x 0
X0, X1, Z0, Z1, H, T = -14.0, 14.0, -11.0, 11.0, 12.0, 0.6
WALL, WALL2, CEIL = "#DCE6EE", "#CFDCE6", "#F4F1EA"
PLANK = ["#A9764A", "#9F6E43", "#A57249"]
L = P
pw = 1.6
for i in range(int(round((Z1 - Z0) / pw)) + 1):
    z0 = Z0 + pw * i
    if z0 >= Z1:
        break
    w = min(pw, Z1 - z0)
    L([X1 - X0, 0.4, w - 0.05], [0, -0.2, z0 + w / 2], PLANK[i % 3], floor=True, noShadow=True)
L([X1 - X0, 0.3, Z1 - Z0], [0, -0.55, 0], "#5A3E28", floor=True, noShadow=True)
L([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True, show=[-1, T_DARK])
L([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], "#3A3F5A", flat=True, noShadow=True, show=[T_DARK, 99])   # ceiling in the dark
L([3.0, 0.2, 3.0], [0, H - 0.1, 0], None, shape="cylinder", glow="#FFF4DE", show=[-1, T_DARK])          # ceiling light on
L([3.0, 0.2, 3.0], [0, H - 0.1, 0], "#B8B4AC", shape="cylinder", show=[T_DARK, 99])                     # ... off
L([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], WALL)
L([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], WALL2)
L([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], WALL2)
WZ0, WZ1, WY0, WY1 = -5.0, 1.0, 3.5, 9.0
L([T, H, WZ0 - Z0 + T], [X0 - T / 2, H / 2, (Z0 - T + WZ0) / 2], WALL)
L([T, H, Z1 + T - WZ1], [X0 - T / 2, H / 2, (WZ1 + Z1 + T) / 2], WALL)
L([T, WY0, WZ1 - WZ0], [X0 - T / 2, WY0 / 2, (WZ0 + WZ1) / 2], WALL)
L([T, H - WY1, WZ1 - WZ0], [X0 - T / 2, (H + WY1) / 2, (WZ0 + WZ1) / 2], WALL)
WCZ, WCY = (WZ0 + WZ1) / 2, (WY0 + WY1) / 2
L([0.8, 0.36, WZ1 - WZ0 + 0.5], [X0 + 0.1, WY0 - 0.1, WCZ], "#F6F5F0")
L([0.16, 0.18, WZ1 - WZ0 - 0.4], [X0 - 0.27, WCY, WCZ], "#F6F5F0")
L([0.28, WY1 - WY0 - 0.2, 0.18], [X0 - 0.27, WCY, WCZ], "#F6F5F0")
L([0.06, WY1 - WY0 - 0.3, WZ1 - WZ0 - 0.3], [X0 - 0.5, WCY, WCZ], "#DDEEF7", alpha=0.15)
# the sky outside: day blue, sunset orange, night with a moon
L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#8EC9F2", flat=True, noShadow=True, show=[-1, T_DUSK])
L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#F08B4B", flat=True, noShadow=True, show=[T_DUSK, T_DARK])
L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#121940", flat=True, noShadow=True, show=[T_DARK, 99])
L([1.8, 1.8, 1.8], [X0 - 11, 8.0, WCZ + 1.5], None, shape="sphere", glow="#F4F0D8", show=[T_DARK, 99])   # moon
L([1.4, 1.4, 1.4], [X0 - 11, 8.3, WCZ - 1.8], None, shape="sphere", glow="#FFF2A8", show=[-1, T_DUSK])    # sun
for k in range(4):
    for side, z0 in ((-1, WZ0 - 1.4), (1, WZ1 + 0.1)):
        L([0.06, WY1 - WY0 + 3.0, 0.42], [X0 + (0.45 if k % 2 else 0.6), WCY - 0.5, z0 + 0.33 * k], "#8E2F3C", rotY=0.3 if k % 2 else -0.3)
L([0.14, 0.14, WZ1 - WZ0 + 3.2], [X0 + 0.7, WY1 + 0.7, WCZ], "#6B4A33")
SK = "#CDBFAA"
L([X1 - X0 - 0.04, 0.5, 0.14], [0, 0.35, Z0 + 0.07], SK)
L([0.14, 0.5, Z1 - Z0 - 0.3], [X1 - 0.07, 0.36, 0], SK)

# TV wall: stand, TV (on in the day, off at night), speakers, shelves, the digital clock above the TV
L([9.0, 2.0, 2.2], [0, 1.0, Z0 + 1.1], "#3B3B40")
for i in range(3):
    L([2.6, 1.4, 0.06], [-2.9 + 2.9 * i, 1.0, Z0 + 2.23], "#4A4A50")
L([8.0, 4.4, 0.35], [0, 5.2, Z0 + 0.2], "#151517")
L([7.5, 3.95, 0.06], [0, 5.2, Z0 + 0.41], None, glow="#6FA8E8", id="tv", show=[-1, T_DARK])
L([7.5, 3.95, 0.06], [0, 5.2, Z0 + 0.41], "#0B0B0E", show=[T_DARK, 99])
L([1.0, 2.4, 1.0], [-5.6, 3.2, Z0 + 1.1], "#222226")
L([1.0, 2.4, 1.0], [5.6, 3.2, Z0 + 1.1], "#222226")
L([3.2, 0.16, 1.2], [-8.6, 7.2, Z0 + 0.6], "#7A5636")
for i in range(6):
    L([0.3, 1.0 + 0.1 * (i % 3), 0.9], [-9.8 + 0.42 * i, 7.8 + 0.05 * (i % 3), Z0 + 0.6], ["#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A", "#8E5CC2", "#F08A3C"][i])
L([2.6, 1.8, 0.12], [8.6, 7.5, Z0 + 0.06], "#F4EFE3")
L([2.2, 1.4, 0.06], [8.6, 7.5, Z0 + 0.15], "#7FA7C9")
CLK = [0.0, 9.0, Z0]
CW, CH = 2.8, 1.4
L([CW + 0.2, CH + 0.2, 0.3], [CLK[0], CLK[1], Z0 + 0.15], "#1A1A1E", id="clock")
for i, (_, _, a, b) in enumerate(CLOCKS):
    L([CW, CH], [CLK[0], CLK[1], Z0 + 0.33], None, decal=f"/shorts/doom-scroll/clock{i}.png", rotY=PI, emissive=True, show=[a if i else -1, b])

# sofa (faces -z, toward the TV): seat top y 2.0
SZ = 4.8
L([9.0, 1.4, 3.2], [0, 0.7, SZ], "#55606E", noCollide=True)
L([8.2, 0.6, 3.0], [0, 1.7, SZ - 0.05], "#66727F", noCollide=True)
L([0.06, 0.5, 2.9], [0, 1.72, SZ - 0.05], "#55606E", noCollide=True)
L([9.0, 4.2, 1.0], [0, 2.1, SZ + 2.1], "#55606E", noCollide=True)
for sx in (-1, 1):
    L([0.9, 2.7, 3.7], [sx * 4.95, 1.35, SZ + 0.25], "#4C5662", noCollide=True)
    L([1.6, 1.5, 0.5], [sx * 3.2, 2.85, SZ + 1.35], "#E3B04B" if sx < 0 else "#C55A4A", rotX=-0.2, noCollide=True)
L([1.1, 0.1, 0.6], [3.7, 2.06, SZ - 0.6], "#1E1E22", noCollide=True)
L([5.4, 0.3, 2.6], [0, 1.55, 0.3], "#7A5636")
for sx in (-1, 1):
    for sz in (-1, 1):
        L([0.3, 1.4, 0.3], [sx * 2.4, 0.7, 0.3 + sz * 1.0], "#5E412A")
L([1.0, 0.5, 1.0], [-1.2, 1.95, 0.4], "#F1F1EC", shape="cylinder")
L([1.6, 0.12, 1.1], [1.0, 1.76, 0.1], "#3B7DD8")
L([16, 0.06, 10], [0, 0.03, 1.5], "#B5473A", floor=True, noShadow=True)
L([14, 0.06, 8], [0, 0.09, 1.5], "#D8B38A", floor=True, noShadow=True)
AX, AZ = -8.4, 4.0
L([3.2, 1.6, 3.2], [AX, 0.8, AZ], "#7A8C5E", noCollide=True)
L([2.6, 0.5, 2.6], [AX + 0.2, 1.85, AZ], "#8A9C6E", noCollide=True)
L([0.9, 4.2, 3.2], [AX - 2.05, 2.1, AZ], "#7A8C5E", noCollide=True)
for sz in (-1, 1):
    L([3.2, 2.6, 0.7], [AX, 1.3, AZ + sz * 1.95], "#6E8054", noCollide=True)
L([1.0, 0.12, 1.0], [6.6, 0.12, 7.6], "#2F2F33", shape="cylinder")
L([0.16, 6.0, 0.16], [6.6, 3.1, 7.6], "#2F2F33", shape="cylinder")
L([1.8, 1.4, 1.8], [6.6, 6.6, 7.6], "#F4EBDC", shape="cylinder")
L([0.6, 0.5, 0.6], [6.6, 6.2, 7.6], None, shape="sphere", glow="#FFE6B0")
L([1.8, 2.0, 1.8], [-6.2, 1.0, 7.8], "#7A5636")
L([0.6, 0.9, 0.6], [-6.2, 2.45, 7.8], "#2F6FB3", shape="cylinder")
TX_, TZ_ = -11.0, -8.0
L([0.6, 1.2, 0.6], [TX_, 0.6, TZ_], "#6B4A33", shape="cylinder")
for i, (d, h) in enumerate(((4.4, 2.6), (3.6, 2.4), (2.7, 2.2), (1.7, 1.9))):
    L([d, h, d], [TX_, 1.9 + i * 1.6, TZ_], "#2E6B3A" if i % 2 else "#357A42", shape="cylinder")
for i in range(12):
    a = i * 2.4
    r = 2.1 - 0.15 * (i % 4) - 0.35 * (i // 4)
    L([0.36, 0.36, 0.36], [TX_ + r * math.cos(a), 2.2 + 1.3 * (i // 4) + 0.3 * (i % 2), TZ_ + r * math.sin(a)], None,
      shape="sphere", glow=["#FF4D4D", "#FFD447", "#4DA6FF", "#FF7AE0"][i % 4])
L([0.7, 0.7, 0.7], [TX_, 8.6, TZ_], None, shape="sphere", glow="#FFE680")
L([1.6, 1.0, 1.2], [TX_ + 1.6, 0.5, TZ_ + 1.8], "#D9473B")
L([1.2, 0.8, 1.2], [TX_ + 2.6, 0.4, TZ_ + 0.4], "#3B7DD8")
L([0.5, 7.8, 4.6], [X1 - 0.25, 3.9, 5.5], "#F6F5F0")
L([0.56, 7.4, 4.0], [X1 - 0.3, 3.7, 5.5], "#B98E5C")

bad = []   # props swapped by time (sky, lamp, TV, ceiling) never show together: check each time of day on its own
for tt in (1.0, T_DUSK + 1, T_DARK + 1):
    vis = [p for p in PROPS if "decal" not in p and (not p.get("show") or p["show"][0] <= tt < p["show"][1])]
    for ia, ib, d, where in zfight_check(vis):
        bad.append(1)
        print(f"[z-fight] t {tt}: {vis[ia]['pos']} vs {vis[ib]['pos']} gap {d} near {where}")
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

# ============================================================ characters
SKIN = "#CC8E69"
SEATY = 2.0 - 0.4
NX, BX = -2.4, 2.4             # noob on the left half of the sofa (from the TV), brother on his right, a gap between them
OFF = [400.0, 0, 400.0]
PH = {"preset": "phoneBoth"}   # black phone between both fists
chars = {
    "noob": {**cast.noob(extra=[{**PH, "show": [-1, T_SHOW + 0.03]},
                                {"preset": "phoneBlackR", "rotZ": PI, "show": [T_SHOW + 0.03, T_UP + 0.3]},     # in the right fist, screen turned out to his brother
                                {**PH, "show": [T_UP + 0.3, T_END]}]),
             "position": [NX, SEATY, SZ - 0.15], "rotationY": PI, "faceY": 0.12, "autoWalk": False},
    "brother": {"position": [BX, SEATY, SZ - 0.15], "rotationY": PI, "outfit": "maleStudent", "accessories": ["coolHair"], "faceY": 0.1,
                "colors": {"head": SKIN, "arms": SKIN, "skin": SKIN, "torso": "#2B3A55", "legs": "#2B2B30"}},
}
moves = [{"char": "brother", "t": T_BGONE, "pos": OFF, "yaw": 0, "ease": "step", "faceDir": False}]   # gone by night
NP = [NX, SEATY, SZ - 0.15]
TURN = PI - 0.8
moves += [{"char": "noob", "t": T_SHOW, "pos": NP, "yaw": PI, "faceDir": False},                       # turns to his brother's seat...
          {"char": "noob", "t": T_SHOW + 0.4, "pos": NP, "yaw": TURN, "faceDir": False, "ease": "outBack"},
          {"char": "noob", "t": T_UP + 0.15, "pos": NP, "yaw": TURN, "faceDir": False},                 # ...then back to the clock
          {"char": "noob", "t": T_UP + 0.55, "pos": NP, "yaw": PI, "faceDir": False, "ease": "outBack"},
          {"char": "noob", "t": T_END, "pos": [NX, SEATY, SZ + 0.15], "yaw": PI, "ease": "step", "faceDir": False}]   # (at the cut) back on the seat, leaning on the sofa back

A = []
act = lambda c, anim, s, e, fade=0.3, **kw: A.append({"char": c, "anim": anim, "start": s, "end": e, "fade": fade, **kw})
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": s, "end": e})
# noob: phone in both hands all day and night
act("noob", "sitPhone2", -1, T_LAPSE + 4.4, 0.0)
act("noob", "sitPhone2", T_LAPSE + 4.3, T_SHOW + 0.05, 0.15, laugh=1)
act("noob", "sitShowPhone2", T_SHOW, T_UP + 0.25, 0.08, look=-0.25)
act("noob", "sitPhone2", T_UP + 0.25, T_END, 0.15, up=0.32)   # head up to the clock
act("noob", "slumpFacepalm", T_END, DUR + 1, 0.25, back=0.45, up=0.45, palmAt=1.0, palmIn=0.4, wipeAt=2.0, wipeLen=1.3,
    palmArm=[2.34, 0.95], palmHead=[0.3, -0.45, 0.35])   # arm solved so the fist covers the whole face
face("noob", "happy", -1, T_LAPSE + 2.2); face("noob", "smug", T_LAPSE + 2.2, T_LAPSE + 4.3); face("noob", "laugh", T_LAPSE + 4.3, T_EMPTY + 0.35)
face("noob", "confused", T_EMPTY + 0.35, T_END); face("noob", "sad", T_END, DUR + 1)
# brother: watches TV, glances at him, then he's gone
act("brother", "sit", -1, T_BGONE, 0.0)
act("brother", "sitLook", T_BRO1 + 0.2, T_BRO1 + 1.3, 0.2)
face("brother", "cool", -1, T_BRO1 + 0.4); face("brother", "unamused", T_BRO1 + 0.4, T_LAPSE); face("brother", "cool", T_LAPSE, T_BGONE)

# ============================================================ shots
DAY = {"ambient": 0.8, "ambientSky": "#DDE6F0", "ambientGround": "#8A7A66", "key": 2.0, "keyColor": "#FFF1DC", "keyDir": [0.9, -0.45, 0.25],
       "fill": 0.3, "fillColor": "#B8C4DC", "rim": 0.15, "exposure": 1.1}
DUSK = {"ambient": 0.5, "ambientSky": "#C48A70", "ambientGround": "#5A3E30", "key": 2.6, "keyColor": "#FF8236", "keyDir": [0.95, -0.2, 0.2],
        "fill": 0.2, "fillColor": "#9A7AA8", "rim": 0.25, "exposure": 1.0}
NIGHT = {"ambient": 0.45, "ambientSky": "#4A5A9A", "ambientGround": "#1A1A30", "key": 0.6, "keyColor": "#8FA8FF", "keyDir": [0.9, -0.35, 0.25],
         "fill": 0.12, "fillColor": "#5060A0", "rim": 0.2, "exposure": 0.95}
L0 = T_LAPSE
LIGHT_KEYS = [{"t": 0, **DAY}, {"t": L0 + 0.5, **DAY}, {"t": L0 + 2.1, **DUSK}, {"t": L0 + 2.8, **DUSK}, {"t": L0 + 4.5, **NIGHT}, {"t": T_END - 0.01, **NIGHT}, {"t": T_END, **NIGHT, "ambient": 0.62, "exposure": 1.05}]
WIDE_POS, WIDE_TGT = [-5.6, 6.8, -6.8], [0.2, 3.6, SZ]
CLK_POS, CLK_TGT = [0.0, 8.0, -3.6], [0, 8.9, Z0]
base = lambda **s: {"type": "medium", "focus": "noob", "move": "static", **s}
shots = [
    # --- day
    base(start=0.0, type="two", pos=WIDE_POS, target=WIDE_TGT, fov=58, orbit=12, orbitEase="linear", intro={"back": 1.6, "up": 0.3, "dur": 1.1}),
    base(start=T_CLK1, type="close", focus="clock", pos=CLK_POS, target=CLK_TGT, fov=50, endFov=46, **{"in": "up"}),
    base(start=T_BRO1, type="two", focus="brother", pos=[1.8, 5.9, -2.0], target=[0.9, 4.3, SZ], fov=52, **{"in": "left"}),
    # --- one close-up on the noob while the day goes by: only the light changes
    base(start=T_LAPSE, type="close", pos=[NX + 0.5, 5.3, -0.2], target=[NX, 4.2, SZ], endPos=[NX + 0.4, 5.2, 0.4], fov=50, moveEase="linear", **{"in": "down"}),
    # --- night
    base(start=T_SHOW, type="two", pos=[4.4, 7.2, -2.4], target=[0.2, 3.6, SZ], fov=56, **{"in": "right"}),
    base(start=T_UP, type="face", pos=[NX - 0.3, 4.6, 1.2], target=[NX, 4.9, SZ], fov=44, **{"in": "cut"}),
    base(start=T_CLK3, type="close", focus="clock", pos=CLK_POS, target=CLK_TGT, fov=54, endFov=40, moveEase="outBack", moveT=[T_CLK3, T_CLK3 + 0.5], **{"in": "up"}),
    # --- slumped back on the sofa, facepalm and a slow wipe down the face, the colour draining out
    base(start=T_END, type="medium", pos=[NX + 1.4, 6.5, -0.8], target=[NX - 0.1, 5.0, SZ + 0.3], endPos=[NX + 1.3, 6.4, -0.2], fov=48, moveEase="linear", **{"in": "cut"}),
    # --- 3/4 view from his right (front-right), holding on him as the colour finishes draining
    base(start=T_34, type="medium", pos=[NX + 3.9, 6.0, SZ - 3.6], target=[NX + 0.1, 4.6, SZ + 0.3], endPos=[NX + 3.5, 5.9, SZ - 3.1], fov=50, moveEase="linear", **{"in": "cut"}),
]

script = {
    "fps": 30, "duration": round(DUR, 3), "captions": False, "transitions": False, "autoFrame": False, "ease": "quad",
    "transitionBlur": {"win": 0.15, "samples": 10, "shutter": 0.018},
    "title": "Me: \"just 5 more minutes\"",
    "watermark": "",
    "lighting": "skit", "mainCharacter": "noob", "unlitHead": True, "unlitLevel": 0.74,   # faces keep their own colour in every light
    "characters": chars, "moves": moves, "actions": A, "shots": shots,
    "lightKeys": LIGHT_KEYS,
    "satKeys": [[T_END + 0.3, -5], [T_END + 3.6, -100]],   # the colour drains slowly to black and white
    "lightingOverrides": {**DAY, "shadowDarkness": 0.15, "vignette": 1.9, "bloom": {"threshold": 0.8, "weight": 0.3, "kernel": 64}, "glow": 0.55,
                          "grade": {"globalSaturation": -5, "shadowsHue": 25, "shadowsDensity": 10, "highlightsHue": 35, "highlightsDensity": 10}},
    "lights": [{"pos": [-11.5, 6.0, WCZ], "color": "#FFF0D8", "intensity": 0.6, "range": 16, "ikeys": [[L0 + 0.5, 0.6], [L0 + 2.0, 0]]},   # window: day
               {"pos": [-11.5, 6.0, WCZ], "color": "#FF8A40", "intensity": 0, "range": 18, "ikeys": [[L0 + 0.5, 0], [L0 + 2.0, 0.9], [L0 + 2.8, 0.9], [L0 + 4.4, 0]]},  # sunset
               {"pos": [0, 5.0, -8.5], "color": "#8FB8FF", "intensity": 0.6, "range": 14, "ikeys": [[L0 + 2.8, 0.6], [L0 + 3.6, 0]]},   # TV glow
               {"pos": [6.6, 6.0, 7.6], "color": "#FFC98A", "intensity": 0.7, "range": 10},                             # floor lamp
               {"pos": [-11.0, 4.0, -8.0], "color": "#FFB0C8", "intensity": 0.4, "range": 7},                          # tree lights
               {"pos": [0, 10.5, 0], "color": "#FFE6C4", "intensity": 0.3, "range": 16, "ikeys": [[L0 + 2.8, 0.3], [L0 + 3.6, 0]]},   # ceiling light
               {"pos": [NX - 0.2, 5.0, SZ - 1.5], "color": "#BFD8FF", "intensity": 0, "range": 4.5, "ikeys": [[L0 + 2.8, 0], [L0 + 4.5, 0.9]]},  # phone glow on his face
               {"pos": [-8.0, 6.0, 2.0], "color": "#8FA8FF", "intensity": 0, "range": 16, "ikeys": [[L0 + 2.8, 0], [L0 + 4.5, 0.7]]},   # moonlight
               {"pos": [0, 9.0, Z0 + 1.5], "color": "#FF4030", "intensity": 0.5, "range": 4, "show": [T_DARK, 99]}],   # clock glow
    "props": PROPS,
}
with open(os.path.join(HERE, "script.json"), "w") as f:
    json.dump(script, f, indent=1)

# silent scene: timeline + silent voice track
build = os.path.join(HERE, "build")
os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{DUR}",
                os.path.join(build, "voice.wav")], check=True)
print(f"beats: lapse {T_LAPSE:.2f} show {T_SHOW:.2f} clock {T_CLK3:.2f} | video ends {DUR:.2f}s")
if bad:
    sys.exit(1)
