"""The noob sleeps in a bed high in the sky; its legs run all the way down into a dark blue fog (same colour as the
bottom of the skybox), so you never see where they end.

Run: python3 shorts/sky-bed/build_script.py   (writes script.json, build/timeline.json + build/voice.wav)
Bed: centred at x 0, z 0, mattress top at y BY + 2.2. Head end at -z. Ground (never seen) at y 0.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zfight import zfight_check  # noqa: E402

PI = math.pi
BY = 400.0                       # bed frame bottom height
BW, BL = 5.2, 8.4                # bed width (x), length (z)
FOG = "#3F559E"
WOOD, WOOD2 = "#8A5A36", "#6E452A"
MT = BY + 1.0                    # frame rail top
MAT_TOP = MT + 1.0               # mattress top
DUR = 12.0
LIFT = 0.2

PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw)
    PROPS.append(p)
    return p


# legs: run from the ground all the way up under the frame
for sx in (-1, 1):
    for sz in (-1, 1):
        P([0.6, BY + 0.5, 0.6], [sx * (BW / 2 - 0.3), (BY + 0.5) / 2, sz * (BL / 2 - 0.3)], WOOD2)
P([BW, 1.0, BL], [0, BY + 0.5 + 0.02, 0], WOOD)                                       # frame
P([BW - 0.4, 1.0, BL - 0.4], [0, MT + 0.5, 0.0], "#F4F1EA")                           # mattress
P([BW + 0.04, 4.2, 0.5], [0, BY + 2.1, -BL / 2 - 0.25], WOOD)                          # headboard
P([BW + 0.3, 0.35, 0.8], [0, BY + 4.3, -BL / 2 - 0.25], WOOD2)                          # headboard cap
P([BW + 0.04, 2.2, 0.45], [0, BY + 1.1, BL / 2 + 0.22], WOOD)                          # footboard
P([BW + 0.3, 0.3, 0.7], [0, BY + 2.3, BL / 2 + 0.22], WOOD2)
P([3.2, 0.26, 1.8], [0, MAT_TOP + 0.13, -BL / 2 + 1.25], "#FFFFFF")                      # pillow
# duvet: one solid block over the body from the chest down, hanging a little over the sides and foot
P([BW + 0.1, 1.95, 5.3], [0, MAT_TOP + 0.82, 1.2], "#3B6FD0")
P([BW + 0.16, 0.3, 0.6], [0, MAT_TOP + 1.7, -1.4], "#F4F1EA")                           # folded sheet edge
print("z-fight issues:", len(zfight_check(PROPS)))

head = [0, MAT_TOP + 1.0, -2.75]      # rough head position, for aiming
mid = [0, BY + 1.5, 0]

shots = [
    # 1: close on the sleeping face, slow orbit, elastic settle
    {"start": 0, "type": "close", "focus": "noob", "pos": [3.0, MAT_TOP + 4.2, 0.6], "target": head, "fov": 46,
     "orbit": 14, "orbitEase": "linear", "intro": {"back": 1.6, "up": 0.3, "dur": 1.1}, "follow": False},
    # 2: the whole bed, sky behind
    {"start": 2.4, "type": "medium", "focus": "noob", "pos": [8.0, BY + 8.5, 8.5], "target": [0, MAT_TOP + 0.4, -1.4], "fov": 54,
     "in": "zoomOut", "follow": False},
    # 3: reveal: far out, the legs drop away into the fog
    {"start": 4.6, "type": "establish", "focus": "noob", "pos": [-30, BY + 16, 42], "target": [0, BY - 22, 0], "fov": 60,
     "endPos": [-35, BY + 19, 49], "move": "pull", "in": "down", "follow": False},
    # 4: straight down past the bed's foot along a leg into the fog
    {"start": 7.6, "type": "top", "focus": "noob", "pos": [BW / 2 + 5.5, BY + 11, BL / 2 + 4.5], "target": [0.5, BY - 30, 1.0],
     "fov": 60, "in": "down", "follow": False},
    # 5: back to his face, still asleep
    {"start": 9.8, "type": "face", "focus": "noob", "pos": [2.0, MAT_TOP + 2.6, -BL / 2 + 3.6], "target": head, "fov": 40,
     "move": "push", "in": "zoomIn", "follow": False},
]

script = {
    "fps": 30, "duration": DUR, "captions": False, "autoFrame": False,
    "title": "When you finally get the top bunk",
    "transitionBlur": {"win": 0.15, "samples": 8, "shutter": 0.018},
    "lighting": "day",
    "environment": {"skyImage": "/assets/backgrounds/sky_129.jpg", "fog": True, "fogColor": FOG, "fogRange": [45, 135],
                    "ground": FOG},
    # sun direction matches the sun in the panorama (about 25 degrees up)
    "lightingOverrides": {"keyDir": [0.74, -0.3, -0.6], "key": 1.7, "keyColor": "#FFC896", "ambient": 0.7,
                          "ambientSky": "#C9C2E8", "ambientGround": "#4A5A9E", "fill": 0.35, "fillColor": "#9FB2FF", "rim": 0.4, "rimColor": "#FFB27A"},
    "characters": {
        "noob": {"position": [0, MAT_TOP + LIFT, -1.1], "rotationY": 0},
    },
    "actions": [
        {"char": "noob", "anim": "sleep", "start": -1, "end": DUR + 1, "fade": 0},
        {"char": "noob", "face": "smile", "start": -1, "end": DUR + 1},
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
