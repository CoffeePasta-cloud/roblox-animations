"""Sky bed (loop): the noob sleeps on a bed high in the sky, its legs dropping into a dark blue fog (the colour of
the skybox's bottom). One shot pulls slowly out from his drooling face to the whole bed over the void; hard cut: he
slowly rolls off (dragged by his hanging arm and leg) and falls into the fog; hard cut: he jolts awake in the middle of
his bed at home and sits up, then lies back down, rolls back to the edge, and the camera pushes in to the exact opening
close-up, so the video loops.

Run: python3 shorts/sky-bed/build_script.py   (writes script.json, build/timeline.json + silent build/voice.wav)
Both beds are the user's bed model (assets/props/bed.glb, from assets/props/src/bed), scale 0.75, rotated so the
pillows are at -z. Sky bed at (0, BY, 0); bedroom bed at (RX, 0, 0), far away and hidden in the fog.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zfight import zfight_check  # noqa: E402

PI = math.pi
BY = 400.0                 # sky bed bottom
RX = 600.0                 # bedroom bed x
FOG = "#3F559E"            # bottom colour of the skybox
WOOD = "#5E4330"
SC = 0.75                  # bed model scale: 5.3 wide, 9.3 long, 3.2 high
HALF_W, HALF_L = 2.66, 4.65
REL = [-1.15, 2.0, -1.45]     # noob relative to a bed: near its right edge (-x), head on the pillow
MID = [0.0, 2.0, -1.45]       # the middle of the bed (where he wakes up)

# timeline
T_B = 7.5                  # hard cut: rolling off and falling
TIP = 1.8                  # the slow roll to the edge (dragged by the hanging limbs), then free fall
T_C = 12.6                 # hard cut: bedroom
TW = T_C + 0.06            # jolts awake straight away and sits up
TL = 15.4                  # lies back down
TR = TL + 1.4              # rolls over to the edge again, arm and leg flopping off
T_C2 = 16.5                # push in to the opening close-up
DUR = 20.0
G = 27.0                   # gravity in studs/s^2 (9.8 m/s^2 at Roblox scale)

PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


def rel(base, d):
    return [base[0] + d[0], base[1] + d[1], base[2] + d[2]]


SKY = [0.0, BY, 0.0]
ROOM = [RX, 0.0, 0.0]

# ---------------------------------------------------------------- sky bed: legs run all the way down into the fog
for sx in (-1, 1):                       # under the bed model's own feet (x +-2.2, z -4.5 / 4.12)
    for fz in (-4.5, 4.12):
        P([0.34, BY + 0.4, 0.34], [sx * 2.2, (BY + 0.4) / 2 - 0.2, fz], "#FFFFFF", texture="/assets/props/wood_v.png",
          texScale=[0.12, (BY + 0.4) / 3])

# ---------------------------------------------------------------- bedroom (walls cast no shadows, so the light on
# the bed matches the sky shots: the last frame has to match the first)
X0, X1, Z0, Z1, H, T = RX - 11, RX + 11, -8.0, 9.0, 11.0, 0.6
WALL, WALL2, CEIL = "#B9D2E6", "#AECBE2", "#F2F1EC"
PLANK = ["#C99C6B", "#BF915F", "#C4976A"]
for i in range(int((Z1 - Z0) / 1.7)):
    P([X1 - X0, 0.4, 1.65], [RX, -0.2, Z0 + 1.7 * (i + 0.5)], PLANK[i % 3], floor=True, noShadow=True)
P([X1 - X0, 0.3, Z1 - Z0], [RX, -0.6, (Z0 + Z1) / 2], "#6E5038", noShadow=True)
P([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [RX, H + 0.25, (Z0 + Z1) / 2], CEIL, flat=True, noShadow=True)
P([2.6, 0.2, 2.6], [RX, H - 0.1, 0.5], None, shape="cylinder", glow="#FFF4DE")          # ceiling light
P([X1 - X0, H, T], [RX, H / 2, Z0 - T / 2], WALL2, noShadow=True)                        # back wall (behind the headboard)
P([X1 - X0, H, T], [RX, H / 2, Z1 + T / 2], WALL2, noShadow=True)                        # front wall
P([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, (Z0 + Z1) / 2], WALL, noShadow=True)      # right wall
# left wall with a window (z -3..3, y 3.5..9): the sunset sky shows through it
WZ0, WZ1, WY0, WY1 = -3.0, 3.0, 3.5, 9.0
xL = X0 - T / 2
P([T, H, WZ0 - Z0 + T], [xL, H / 2, (Z0 - T + WZ0) / 2], WALL, noShadow=True)
P([T, H, Z1 + T - WZ1], [xL, H / 2, (WZ1 + Z1 + T) / 2], WALL, noShadow=True)
P([T, WY0, WZ1 - WZ0], [xL, WY0 / 2, 0], WALL, noShadow=True)
P([T, H - WY1, WZ1 - WZ0], [xL, (H + WY1) / 2, 0], WALL, noShadow=True)
for z in (WZ0 + 0.15, WZ1 - 0.15):
    P([0.7, WY1 - WY0, 0.3], [xL + 0.1, (WY0 + WY1) / 2, z], "#F6F5F0", noShadow=True)
P([0.7, 0.3, WZ1 - WZ0 - 0.6], [xL + 0.1, WY1 - 0.15, 0], "#F6F5F0", noShadow=True)
P([1.1, 0.3, WZ1 - WZ0 + 0.4], [xL + 0.35, WY0 - 0.12, 0], "#F6F5F0", noShadow=True)     # sill
P([0.4, WY1 - WY0 - 0.3, 0.18], [xL + 0.15, (WY0 + WY1) / 2, 0], "#F6F5F0", noShadow=True)
P([0.4, 0.18, WZ1 - WZ0 - 0.3], [xL + 0.15, (WY0 + WY1) / 2 + 0.4, 0], "#F6F5F0", noShadow=True)
for zc in (WZ0 - 0.9, WZ1 + 0.9):                                                          # curtains
    P([0.3, WY1 - WY0 + 2.2, 1.5], [X0 + 0.4, (WY0 + WY1) / 2 - 0.2, zc], "#3F6FB8", noShadow=True)
P([0.15, 0.15, WZ1 - WZ0 + 4.4], [X0 + 0.45, WY1 + 0.9, 0], "#8E7A62", noShadow=True)
for x in (X0 + 0.15, X1 - 0.15):
    P([0.12, 0.45, Z1 - Z0 - 0.3], [x, 0.3, (Z0 + Z1) / 2], "#F6F5F0", noShadow=True)       # skirting
P([X1 - X0 - 0.3, 0.45, 0.12], [RX, 0.3, Z0 + 0.06], "#F6F5F0", noShadow=True)
# nightstand + lamp on the bed's left (+x) side
NX = RX + HALF_W + 1.4
P([2.0, 2.4, 2.0], [NX, 1.2, -3.6], "#E9E1D2", noShadow=True)
P([1.7, 0.06, 0.06], [NX, 1.6, -2.57], "#B5835A", noShadow=True)
P([0.5, 0.8, 0.5], [NX, 2.8, -3.8], "#E6B640", shape="cylinder", noShadow=True)
P([1.2, 0.9, 1.2], [NX, 3.65, -3.8], "#FFF1D0", shape="cylinder", glow="#FFE2A8", noShadow=True)
# a blue rug along the bed's right side
P([4.6, 0.08, 7.5], [RX - HALF_W - 2.0, 0.04, -2.6], "#3F5FA8", noShadow=True)
# rug, wardrobe, desk and chair, a poster
P([7.0, 0.08, 5.0], [RX + 1.0, 0.04, 6.2], "#C65A4A", noShadow=True)
P([4.5, 8.5, 2.2], [X1 - 2.4, 4.25, Z0 + 1.2], "#D9C2A0", noShadow=True)
P([0.08, 7.8, 0.06], [X1 - 2.4, 4.3, Z0 + 2.31], "#8A6B4A", noShadow=True)
P([2.2, 0.3, 5.0], [X1 - 1.2, 3.0, 4.0], "#B5835A", noShadow=True)                        # desk top
for dz in (-2.2, 2.2):
    P([1.8, 2.85, 0.3], [X1 - 1.2, 1.425, 4.0 + dz], "#9C6E48", noShadow=True)
P([0.1, 1.6, 2.4], [X1 - 0.04, 5.6, 4.0], "#2C2C3A", noShadow=True)                      # monitor-ish poster frame
P([0.06, 3.2, 2.4], [X1 - 0.06, 6.5, -1.6], "#F2C230", noShadow=True)                    # poster
P([0.07, 2.6, 1.8], [X1 - 0.1, 6.5, -1.6], "#3B7DD8", noShadow=True)

print("z-fight issues:", len(zfight_check(PROPS)))

# ---------------------------------------------------------------- camera
# the opening close-up: above and behind his head, looking down along his body (only the bed and him in frame)
CU_POS, CU_TGT, CU_FOV = [-1.15, 8.0, -2.3], [-1.15, 2.6, -2.75], 31
CU_BACK = [-1.15, 10.8, -2.05]     # the same view pulled back (start of the final push in)
sky_cu = (rel(SKY, CU_POS), rel(SKY, CU_TGT))
room_cu = (rel(ROOM, CU_POS), rel(ROOM, CU_TGT))

shots = [
    # 1: one shot: close on the face, then a slow crane out to the bed over the void, the legs lost in the fog
    {"start": 0, "type": "close", "focus": "noob", "pos": sky_cu[0], "target": sky_cu[1], "fov": CU_FOV,
     "endPos": [-24.0, BY + 12.0, 26.0], "endTarget": [0.0, BY - 10.0, 0.0], "endFov": 60, "moveEase": "quad",
     "handheld": 0, "follow": False},
    # 2: hard cut: from beside the bed, looking down as he rolls off and drops away into the fog
    {"start": T_B, "type": "wide", "focus": "noob", "pos": [-9.0, BY + 9.0, 6.5], "target": rel(SKY, [-3.0, 1.5, -0.5]),
     "fov": 56, "in": "cut", "aim": [0, -0.6, 0], "followAmt": 0, "follow": False},
    # 3: hard cut: the bedroom, he jolts awake and sits up
    {"start": T_C, "type": "wide", "focus": "noob", "pos": rel(ROOM, [6.5, 5.4, 9.0]), "target": rel(ROOM, [-0.3, 3.0, -1.6]),
     "fov": 52, "in": "cut", "follow": False},
    # 4: he's asleep again: slow push in to the opening close-up (the loop point)
    {"start": T_C2, "type": "close", "focus": "noob", "pos": rel(ROOM, CU_BACK), "target": room_cu[1], "fov": 42,
     "endPos": room_cu[0], "endTarget": room_cu[1], "endFov": CU_FOV, "moveEase": "quad", "in": "zoomIn",
     "handheld": 0, "follow": False},
]

# ---------------------------------------------------------------- the fall: a slow roll to his right (-x), then gravity
start = rel(SKY, REL)
moves = [{"char": "noob", "t": 0, "pos": start, "faceDir": False}, {"char": "noob", "t": T_B, "pos": start, "faceDir": False}]
SHIFT, RISE = 1.45, 0.35
n = 1
while True:                      # sampled every 0.05 s, linear between samples
    tt = 0.05 * n
    if T_B + tt >= T_C - 0.01:
        break
    if tt <= TIP:                # rolling over the edge: accelerating sideways, the body rising a little as it rolls
        x = start[0] - SHIFT * (tt / TIP) ** 2
        y = start[1] + RISE * math.sin(math.pi * tt / TIP)
    else:                        # free fall, carrying the roll's speed
        u = tt - TIP
        vx, vy = -2 * SHIFT / TIP, -RISE * math.pi / TIP
        x = start[0] - SHIFT + vx * u
        y = start[1] + vy * u - 0.5 * G * u * u
    moves.append({"char": "noob", "t": round(T_B + tt, 3), "pos": [round(x, 3), round(y, 3), start[2]], "faceDir": False, "ease": "linear"})
    n += 1
moves.append({"char": "noob", "t": T_C, "pos": rel(ROOM, MID), "faceDir": False, "ease": "step"})
moves.append({"char": "noob", "t": TR + 0.1, "pos": rel(ROOM, MID), "faceDir": False})
moves.append({"char": "noob", "t": TR + 1.2, "pos": rel(ROOM, REL), "faceDir": False})          # rolls back over to the edge

flat = {"side": "r", "dangle": 0}
hang = {"side": "r"}
script = {
    "fps": 30, "duration": DUR, "captions": False, "autoFrame": False, "title": "",
    "transitionBlur": {"win": 0.15, "samples": 8, "shutter": 0.018},
    "lighting": "day",
    "environment": {"skyImage": "/assets/backgrounds/sky_129.jpg", "fog": True, "fogColor": FOG, "fogRange": [45, 135],
                    "ground": FOG},
    "lightingOverrides": {"keyDir": [0.74, -0.3, -0.6], "key": 1.7, "keyColor": "#FFC896", "ambient": 0.7,
                          "ambientSky": "#C9C2E8", "ambientGround": "#4A5A9E", "fill": 0.35, "fillColor": "#9FB2FF",
                          "rim": 0.4, "rimColor": "#FFB27A",
                          "bloom": {"threshold": 0.88, "weight": 0.12}, "glow": 0.35},
    "characters": {
        # normal noob: no outfit, no scarf (it would hide the drooling mouth)
        "noob": {"position": start, "rotationY": 0, "outfit": False, "accessories": [], "autoWalk": False},
    },
    "models": [{"file": "/assets/props/bed.glb", "pos": SKY, "scale": SC, "rotY": PI},
               {"file": "/assets/props/bed.glb", "pos": ROOM, "scale": SC, "rotY": PI}],
    "moves": moves,
    "actions": [
        {"char": "noob", "anim": "sleepDangle", "start": -1, "end": T_B + 0.2, "fade": 0.001, **hang},
        {"char": "noob", "anim": "fallOff", "start": T_B, "end": T_C + 1, "fade": 0.001, "side": "r", "tip": TIP},
        {"char": "noob", "anim": "sleepDangle", "start": T_C - 1, "end": TW + 0.5, "fade": 0.001, **flat},
        # jolts, then sits up: torso first, each limb a little later, the head dragged back then catching up (back-out ease)
        {"char": "noob", "anim": "trans", "start": TW, "end": TL + 0.05, "fade": 0.001, "from": "sleepDangle", "fromArgs": flat,
         "fromOff": TW - (T_C - 1), "to": "sitBed", "toArgs": {"sit": 1.35}, "legsLevel": True, "jolt": 1, "dur": 0.75, "headDrag": 0.9, "headLag": 0.16,
         "delays": {"torso": 0.12, "rArm": 0.17, "lArm": 0.22, "rLeg": 0.2, "lLeg": 0.26, "head": 0.3}},
        # lies back down (gentler), the head lagging forward
        {"char": "noob", "anim": "trans", "start": TL, "end": TR + 0.05, "fade": 0.001, "from": "sitBed", "fromArgs": {"sit": 1.35}, "fromOff": TL - TW, "legsLevel": True,
         "to": "sleepDangle", "toArgs": flat, "ease": "quad", "dur": 1.0, "headDrag": 0.5, "headLag": 0.18,
         "delays": {"torso": 0.0, "rArm": 0.06, "lArm": 0.1, "rLeg": 0.08, "lLeg": 0.12, "head": 0.18}},
        # rolls back to the edge, arm and leg flopping over; phased so the last frame matches the first (loop)
        {"char": "noob", "anim": "trans", "start": TR, "end": DUR + 2, "fade": 0.001, "from": "sleepDangle", "fromArgs": flat,
         "fromOff": TR - TL, "to": "sleepDangle", "toArgs": hang, "toOff": 1 - (DUR - TR), "ease": "quad", "dur": 1.1, "roll": -0.3,
         "delays": {"torso": 0.1, "rArm": 0.25, "lArm": 0.3, "rLeg": 0.4, "lLeg": 0.35, "head": 0.2}},
        {"char": "noob", "face": "drool", "start": -1, "end": T_B + 1.1},
        {"char": "noob", "face": "shocked", "start": T_B + 1.1, "end": T_C},
        {"char": "noob", "face": "drool", "start": T_C, "end": TW},
        {"char": "noob", "face": "startled", "start": TW, "end": TL + 0.7},
        {"char": "noob", "face": "drool", "start": TL + 0.7, "end": DUR + 2},
    ],
    "shots": shots,
    "props": PROPS,
}

json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
build = os.path.join(HERE, "build")
os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
os.system(f"ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=24000:cl=mono -t {DUR} {build}/voice.wav")
print("ok")
