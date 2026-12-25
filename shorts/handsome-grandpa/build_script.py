"""Who's the handsome boy in the old photo? Grandpa!

Now: the noob shows mom an old photo of a handsome boy ("?"); mom points at grandpa, who sleeps in front of the TV, his head tipped over.
On "home" in the song (~5.45 s) the picture ripples into his younger days: black hair, girls everywhere, a slow-motion dunk, 100 in the exam,
reading on the window ledge under the cherry trees, a look at the camera, and a flash back to the photo:
the noob is shocked, grandpa smirks, and the noob has no words.
Music only, no voice. The video is as long as the song (17.18 s; a beat is 0.625 s).

Run: python3 make_images.py ; python3 build_script.py --photo && python3 make_photo.py ; python3 build_script.py
then node scripts/render.mjs shorts/handsome-grandpa (or scripts/render-parallel.sh)
Sets: living room at (0, 0), classroom at z -120, gym at x 120, school yard at x -160. Each set is only shown during its own shots.
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI, W3 = math.pi, "/shorts/handsome-grandpa/"
PHOTO = "--photo" in sys.argv
B = lambda n: round(0.05 + 0.625 * n, 4)          # beat n of the song
rnd = random.Random(5)

# ============================================================ timing
T_IN, T_MOM, T_TV, T_GP = B(2), B(3.5), B(5), B(6)               # photo insert, mom points, TV from behind, grandpa's face
T_FB = 5.45                                                      # "home": the flashback
T_FACE, T_GYM, T_AIR, T_EXAM, T_CLASS, T_SILL = B(10.5), B(12), B(13), B(16.5), B(18), B(19.5)
T_SNAP, T_GP2, T_END, DUR = B(23), B(24.5), B(25.75), 17.1833    # back to the photo, grandpa smirks, the noob's face; DUR: the song's own length
PRES = [[-1, T_FB], [T_SNAP, 99]]
FY, FZ, LOOK = 0.05, 1.3, 0.0
HOLD = {"p": 1.15, "r": -0.3, "x": -0.36}                          # both hands in on the small frame's sides

PROPS = []


def P(size, pos, color=None, **kw):
    p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
    if color:
        p["color"] = color
    p.update(kw); PROPS.append(p)
    return p


def add_set(props, windows):
    """A set is drawn only during its own shots (windows: [[t0, t1], ...]); two windows = a second copy with other ids."""
    for k, w in enumerate(windows):
        for p in props:
            q = dict(p); q["show"] = [max(w[0], q["show"][0]), min(w[1], q["show"][1])] if "show" in q else w
            if q["show"][0] >= q["show"][1]:
                continue
            for f in ("id", "parent"):
                if f in q and k:
                    q[f] += f"_{k}"
            PROPS.append(q)


# ============================================================ living room (x 0)
LR = living_room(lamp=(12.4, -9.3))
for p in LR:
    if p.get("id") == "tv":                                      # a plain white screen
        del p["glow"]; p.update(color="#FFFFFF", flat=True)
for x, c in ((8.3, "#C98B6B"), (10.6, "#7FA7C9")):               # two small pictures by the sofa wall
    LR.append({"size": [1.7, 2.1, 0.12], "pos": [x, 7.4, 10.94], "color": "#6B4A33"}); LR.append({"size": [1.35, 1.75, 0.06], "pos": [x, 7.4, 10.85], "color": c})
# ============================================================ classroom (z -120)
CX, CZ = 0.0, -120.0
KX, KZ = -2.2, 1.4                                               # his desk
cls = json.load(open(os.path.join(ROOT, "shorts/classroom/script.json")))["props"]
near = lambda p: "parent" not in p and p["pos"][1] < 3.7 and -0.6 < p["pos"][2] < 12.8 and KX - 8.5 < p["pos"][0] < KX + 8.5 and max(p["size"]) < 5
gone = {p["id"] for p in cls if near(p) and "id" in p}
CLS = []
for p in cls:
    if near(p) or p.get("parent") in gone:
        continue
    q = dict(p)
    if "parent" not in q:
        q["pos"] = [q["pos"][0] + CX, q["pos"][1], q["pos"][2] + CZ]
    CLS.append(q)


def C(size, pos, color=None, **kw):
    CLS.append({"size": size, "pos": [round(pos[0] + CX, 4), round(pos[1], 4), round(pos[2] + CZ, 4)], **({"color": color} if color else {}), **kw})


# the window he reads in: the same classroom without the desks there, its middle window wide open, with a deep ledge (z -8 to 0) and cherry trees outside
WZ, LT = -4.0, 3.75                                              # window centre z, ledge top y
SILL = []
for p in CLS:
    x, y, z = p["pos"][0] - CX, p["pos"][1], p["pos"][2] - CZ
    if "parent" not in p and ((x < -17.9 and -8.05 < z < 0.05 and 3.0 < y < 12.4 and max(p["size"]) < 8.3 and p["size"][0] < 1) or (x < -8 and -11.5 < z < 3.6 and y < 3.3 and max(p["size"]) < 5) or p.get("glow") == "#FFD9A8"):
        if "id" in p:
            gone.add("w_" + p["id"])
        continue
    q = dict(p)
    for f in ("id", "parent"):
        if f in q:
            q[f] = "w_" + q[f]
    SILL.append(q)
SILL = [p for p in SILL if p.get("parent") not in gone]


def S_(size, pos, color=None, **kw):
    SILL.append({"size": [round(v, 4) for v in size], "pos": [round(pos[0] + CX, 4), round(pos[1], 4), round(pos[2] + CZ + WZ, 4)], **({"color": color} if color else {}), **kw})


S_([2.9, 0.3, 8.3], [-17.75, LT - 0.15, 0], "#C08F5C", noCollide=True); S_([2.5, 3.35, 7.9], [-17.7, 1.72, 0], "#A9713F", noCollide=True)                    # the ledge on a low cupboard
for z in (-2.95, -1.0, 1.0, 2.95):
    S_([0.1, 2.7, 1.75], [-16.42, 1.75, z], "#B98350"); S_([0.12, 0.5, 0.12], [-16.33, 2.1, z + 0.6], "#8C6A45")
S_([0.4, 0.3, 8.0], [-19.0, 11.25, 0], "#FFFFFF")
for z in (-3.86, 3.86):
    S_([0.45, 7.35, 0.24], [-19.0, 7.43, z], "#FFFFFF")
for k in range(4):                                               # curtain, drawn to the far side
    S_([0.5, 8.3 - 0.07 * k, 0.5], [-18.35 + 0.12 * (k % 2), 8.05 + 0.1 * k, -4.5 + 0.38 * k], "#F6EFE2", shape="cylinder")
S_([3.5, 8.0, 0], [-18.45, 12.3, 5.9], "#FFFDF8", shape="curtain", along=[0, -1], out=[-1, 0], folds=6, fold=0.17, sway=1.5, wave=0.34, rate=0.4, hang=1.0, alpha=0.93,
   shade="#C9BDB6", push={"by": 1.35, "a": [0.58, 0.76], "v": [0.12, 0.42]})      # the other curtain, behind him: a slow breeze carries it out through the open window
S_([0.12, 0.12, 9.4], [-18.35, 12.42, 0], "#C9C6BF")
S_([1, 90, 150], [-62, 20, 0], "#FFFFFF", flat=True, noShadow=True)                                    # the sky out there is white with light
S_([60, 1, 90], [-51, -1.5, 0], "#93BE6C", noShadow=True)
for i, (x, z, h) in enumerate(((-27.5, -8.0, 7.5), (-29.5, 1.5, 9.0), (-34, -17, 8.5), (-36, -6, 10.0), (-38, 9, 9.0), (-30.5, 11.5, 8.0), (-44, -26, 10))):   # cherry trees
    S_([1.0, h + 1, 1.0], [x, h / 2 - 1, z], "#6E4B3A", shape="cylinder")
    for k in range(34):                                          # the crown: many small tufts over an egg shape
        u, a = 1 - 1.75 * (k + 0.5) / 34, k * 2.39996; q = math.sqrt(max(0, 1 - u * u)); d = 2.0 + 1.1 * rnd.random()
        S_([d, d * 0.85, d], [x + 3.3 * q * math.cos(a), h + 1.6 + 2.6 * u, z + 3.9 * q * math.sin(a)], (("#FFC3D5", "#FFD0DE", "#FFBBD0") if u > 0.25 else ("#FFB0C9", "#FFA6C2", "#FFBACF") if u > -0.35 else ("#F796B5", "#F28DAE", "#FBA0BD"))[(i + 2 * k) % 3], shape="sphere", noShadow=True, flat=True)
    S_([5.4, 4.2, 6.4], [x, h + 1.4, z], "#F28DAE", shape="sphere", noShadow=True, flat=True)
S_([0.22, 0.22, 5.4], [-21.6, 10.6, -2.6], "#6E4B3A", rotX=0.22)                                                              # a branch right outside
for k in range(9):
    S_([1.1 + 0.25 * (k % 3), 0.95 + 0.2 * (k % 2), 1.1], [-21.6 + 0.35 * math.sin(k * 2.1), 10.55 - 0.3 * (k % 3) + 0.11 * (4 - k), -5.1 + 0.62 * k], ("#FFC3D5", "#FFB0C9", "#FFD0DE")[k % 3], shape="sphere", noShadow=True, flat=True)
for i in range(46):                                              # petals drift past, some into the room
    x, z = rnd.uniform(-24, -21.2) if i % 4 else rnd.uniform(-15.2, -13.0), rnd.uniform(-8.5, 3.0); y0, v = rnd.uniform(5, 13.5), rnd.uniform(1.3, 2.4)
    ks = [{"t": round(T_SILL - 0.3 + k * 0.5, 2), "pos": [round(CX + x + 0.12 * k + 0.3 * math.sin(k * 0.9 + i), 3), round(y0 - v * 0.5 * k, 3), round(CZ + z + 0.4 * math.cos(k + i), 3)], "rotY": round(1.3 * k + i, 2), "ease": "linear"} for k in range(6)]
    SILL.append({"size": [0.2, 0.03, 0.15], "pos": ks[0]["pos"], "color": "#FFB3CB", "flat": True, "rotX": 0.5, "rotZ": 0.4, "keys": ks, "noCollide": True, "noShadow": True})

DT = 3.0                                                         # his desk's top
C([3.8, 0.16, 2.5], [KX, DT - 0.08, KZ], "#C8783A"); C([3.6, 0.1, 2.3], [KX, DT - 0.2, KZ], "#8E5A30")
for sx in (-1, 1):
    for sz in (-1, 1):
        C([0.16, DT - 0.25, 0.16], [KX + sx * 1.7, (DT - 0.25) / 2, KZ + sz * 1.05], "#A9A79F")
C([2.2, 0.16, 2.0], [KX, 1.54, KZ + 2.3], "#C8803F", noCollide=True); C([2.0, 0.8, 0.12], [KX, 3.0, KZ + 3.5], "#C8803F", noCollide=True)
for sx in (-1, 1):
    C([0.14, 1.44, 0.14], [KX + sx * 0.9, 0.72, KZ + 1.45], "#A9A79F", noCollide=True); C([0.14, 3.3, 0.14], [KX + sx * 0.9, 1.65, KZ + 3.36], "#A9A79F", noCollide=True)
T_MARK = T_EXAM + 0.4                                           # the grade lands on the paper
PX, PZ = CX + KX, CZ + KZ
C([2.0, 0.05, 1.5], [KX, DT + 0.035, KZ - 0.1], None, shape="paper", curl=[0.045, 0.0, 0.14], image=W3 + "exam_blank.png", rotY=PI / 2 + 0.06, show=[T_EXAM - 1, T_MARK], noCollide=True)
C([2.0, 0.05, 1.5], [KX, DT + 0.035, KZ - 0.1], None, shape="paper", curl=[0.045, 0.0, 0.14], image=W3 + "exam_100.png", rotY=PI / 2 + 0.06, show=[T_MARK, T_CLASS], noCollide=True)
# ============================================================ gym (x 120): court along x, hoop at +x, bleachers on the -z side
GX = 120.0
GYM = []


def G(size, pos, color=None, **kw):
    GYM.append({"size": [round(v, 4) for v in size], "pos": [round(pos[0] + GX, 4), round(pos[1], 4), round(pos[2], 4)], **({"color": color} if color else {}), **kw})


for i in range(16):
    G([34, 0.4, 1.95], [0, -0.2, -15 + 2 * i], ("#D9A561", "#D29C57")[i % 2], floor=True, noShadow=True)
G([36, 0.3, 34], [0, -0.55, 0], "#7A5530", floor=True, noShadow=True)
for z in (-8.0, 13.0):
    G([32, 0.04, 0.25], [0, 0.03, z], "#FFFFFF", noShadow=True, noCollide=True)
G([0.25, 0.04, 20.7], [13.6, 0.03, 2.5], "#FFFFFF", noShadow=True, noCollide=True)
G([8.6, 0.05, 7.0], [9.0, 0.035, 2.5], "#B8323A", noShadow=True, noCollide=True)        # the key
G([35, 15.9, 0.6], [0, 8, -16.3], "#D8DEE6"); G([35, 16, 0.6], [0, 8, 16.3], "#D8DEE6"); G([0.6, 16, 32], [17.2, 8, 0], "#C9D2DC"); G([0.6, 16, 32], [-17.2, 8, 0], "#C9D2DC")
G([33.6, 3.2, 0.12], [0, 1.6, -15.9], "#2F4E8C"); G([0.12, 3.2, 31.4], [16.8, 1.6, 0], "#2F4E8C")
G([36, 0.5, 34], [0, 16.25, 0], "#B9BEC6", flat=True, noShadow=True)
for x in (-9, 0, 9):
    for z in (-7, 5):
        G([4.6, 0.2, 1.4], [x, 15.85, z], None, glow="#FFF6E2")
for i in range(4):                                                                     # bleachers
    G([26, 1.0 + 1.2 * i, 1.9], [2, (1.0 + 1.2 * i) / 2, -9.6 - 1.9 * i], ("#C9803F", "#BB7436")[i % 2], id=f"step{i}")
for i, c in enumerate(("#E8463C", "#F2B93B", "#3B7DD8", "#4CAF6A", "#E8463C", "#F2B93B", "#3B7DD8")):   # pennants
    G([2.6, 1.6, 0.08], [-12 + 4 * i, 12.6, -15.95], c)
HX, HY, HZ = 9.2, 9.0, 2.5                                       # rim centre
G([0.25, 4.4, 6.6], [HX + 1.45, HY + 1.7, HZ], "#F7F9FC"); G([0.06, 1.7, 2.3], [HX + 1.27, HY + 1.1, HZ], "#D8362E"); G([0.06, 1.4, 2.0], [HX + 1.21, HY + 1.1, HZ], "#F7F9FC")
G([5.6, 0.5, 0.5], [HX + 4.6, HY + 1.7, HZ], "#4A5058"); G([0.62, 0.36, 0.6], [HX + 1.0, HY, HZ], "#E4572E")
RR = 0.78
for k in range(14):
    a = 2 * PI * k / 14
    G([0.11, 0.11 + 0.07 * (k % 2), 0.38], [HX + RR * math.cos(a), HY, HZ + RR * math.sin(a)], "#E4572E", rotY=-a, noCollide=True)
    G([0.045, 1.25, 0.045], [HX + 0.66 * math.cos(a), HY - 0.68, HZ + 0.66 * math.sin(a)], "#FFFFFF", rotX=0.12 * math.sin(a), rotZ=-0.12 * math.cos(a), noCollide=True)
for k in range(2):
    for q in range(14):
        a = 2 * PI * (q + 0.5) / 14; r = (0.7, 0.6)[k]
        G([0.04, 0.04, 2 * r * math.sin(PI / 14)], [HX + r * math.cos(a), HY - (0.35, 0.85)[k], HZ + r * math.sin(a)], "#FFFFFF", rotY=-a, noCollide=True)
T_JUMP, T_SLAM = T_GYM + 0.62, T_GYM + 1.12
T_DROP = T_SLAM + 0.36
# slow motion in the air: the run-up at full speed, the jump (its own shot, from T_AIR) slowed right down, back to speed for the slam
V_SLAM = B(15.5)                                                 # the slam in video time
def slow_rates():
    f = lambda r: (T_AIR - T_GYM) + 0.1 * (1 + r) / 2 + (V_SLAM - T_AIR - 0.1 - 0.12) * r + 0.12 * (r + 1) / 2
    lo, hi = 0.05, 1.0
    for _ in range(40):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < T_SLAM - T_GYM else (lo, m)
    r = round(lo, 4); print("slow motion:", r)
    return [[T_GYM, 1.0], [T_AIR, 1.0], [T_AIR + 0.1, r], [V_SLAM - 0.12, r], [V_SLAM, 1.0], [V_SLAM + 0.12, 0.8], [V_SLAM + 0.3, 0.35]]


SX, SY = 7.7, 4.35                                              # his feet (x, y) at the slam
G([1.0, 1.0, 1.0], [0, 0, 0], None, image="/assets/props/basketball.jpg", shape="sphere", id="ball", noCollide=True, show=[T_GYM - 0.5, T_SLAM + 0.05],
  carry={"char": "youngB", "joint": "rsh", "grip": [0, -2.2, 0.12], "phases": [{"from": 0, "at": [0, 0, 0]}]})
G([1.0, 1.0, 1.0], [HX - 0.1, HY - 0.1, HZ], None, image="/assets/props/basketball.jpg", shape="sphere", id="ball2", noCollide=True, show=[T_SLAM + 0.05, T_EXAM],
  keys=[{"t": T_SLAM + 0.05, "pos": [GX + HX - 0.1, HY - 0.1, HZ]}, {"t": T_SLAM + 0.55, "pos": [GX + HX, 0.5, HZ], "rotX": 2.2, "rotZ": 1.0, "ease": "in"},
        {"t": T_SLAM + 0.75, "pos": [GX + HX + 0.4, 2.2, HZ + 0.3], "rotX": 3.6, "rotZ": 1.6, "ease": "out"}, {"t": T_SLAM + 0.95, "pos": [GX + HX + 0.8, 0.5, HZ + 0.6], "rotX": 5.0, "rotZ": 2.2, "ease": "in"}])
# ============================================================ school yard with cherry trees (x -160)
YX = -160.0
YARD = []


def Y(size, pos, color=None, **kw):
    YARD.append({"size": [round(v, 4) for v in size], "pos": [round(pos[0] + YX, 4), round(pos[1], 4), round(pos[2], 4)], **({"color": color} if color else {}), **kw})


Y([240, 1.0, 240], [0, -0.5, 0], "#93BE6C", noShadow=True, floor=True)                    # grass (the world's own ground is lowered: indoors it showed through the floors)
Y([9.2, 0.2, 44], [0, 0.0, -8], "#D9CDB8", noShadow=True, floor=True)                    # path
for sx in (-1, 1):
    Y([0.4, 0.3, 44], [sx * 4.8, 0.15, -8], "#EDE6D8", noShadow=True)
Y([46, 18, 6], [0, 9, -34], "#EFE3CC"); Y([47, 0.8, 7], [0, 18.4, -34], "#B4574A")        # the school
Y([10, 22.2, 7.0], [0, 10.9, -33.8], "#F4EBDA"); Y([10.8, 0.8, 7.8], [0, 22.4, -33.8], "#B4574A")
Y([3.4, 3.4, 0.2], [0, 18.4, -30.2], "#6B4A33"); Y([2.9, 2.9, 0.12], [0, 18.4, -30.0], "#FFFFFF"); Y([0.18, 1.1, 0.1], [0, 18.9, -29.85], "#222222"); Y([0.8, 0.18, 0.18], [0.36, 18.4, -29.85], "#222222")
Y([6.0, 7.6, 0.3], [0, 3.8, -30.1], "#7A4A33"); Y([2.4, 5.6, 0.2], [-1.35, 3.2, -29.85], "#BFE0EF"); Y([2.4, 5.6, 0.2], [1.35, 3.2, -29.85], "#BFE0EF")
for x in (-20, -15.5, -11, 11, 15.5, 20):
    for y in (5, 12):
        Y([3.2, 4.0, 0.2], [x, y, -30.9], "#FFFFFF"); Y([2.7, 3.5, 0.16], [x, y, -30.75], "#9CCBE4")
for sx in (-1, 1):
    for i, z in enumerate((-24, -15, -6, 3)):                                               # cherry trees
        x = sx * (9.4 + 0.8 * (i % 2)); Y([0.9, 7, 0.9], [x, 3.5, z], "#6E4B3A", shape="cylinder")
        for dx, y, dz, d in ((0, 9.5, 0, 6.4), (-2.2, 8.2, 1.4, 4.6), (2.1, 8.4, -1.2, 4.8), (0.6, 11.6, 0.5, 4.4), (-0.6 * sx - sx * 1.6, 9.2, -1.6, 4.2)):
            Y([d, d * 0.82, d], [x + dx, y, z + dz], ("#FF9FBE", "#FFB4CC", "#FF8FB2")[(i + int(d * 10)) % 3], shape="sphere")
        Y([3.6, 0.5, 1.2], [sx * 7.0, 1.6, z + 4.5], "#A9713F"); Y([0.3, 1.35, 1.0], [sx * 7.0 - 1.4, 0.675, z + 4.5], "#55585E"); Y([0.3, 1.35, 1.0], [sx * 7.0 + 1.4, 0.675, z + 4.5], "#55585E")
YWIN = [[T_FB, T_GYM]]
for w0, w1 in YWIN:                                                                        # falling petals
    for i in range(70):
        x, z = ((rnd.choice((-1, 1)) * rnd.uniform(5.2, 8), rnd.uniform(-14, -1)) if i % 2 else (rnd.uniform(-8, 8), rnd.uniform(-27, -17.5)))   # beside the path or behind everyone
        y0, v = rnd.uniform(1.5, 13), rnd.uniform(1.6, 2.8)
        ks = [{"t": round(w0 + k * 0.5, 2), "pos": [round(YX + x + 0.8 * math.sin(k * 0.9 + i) + 0.5 * k * 0.5, 3), round(y0 + 2 - v * 0.5 * k, 3), round(z + 0.4 * math.cos(k + i), 3)], "rotY": round(1.3 * k + i, 2), "ease": "linear"}
              for k in range(int((w1 - w0) * 2) + 2)]
        YARD.append({"size": [0.22, 0.03, 0.17], "pos": ks[0]["pos"], "color": "#FFB3CB", "flat": True, "rotX": 0.5, "rotZ": 0.4, "keys": ks, "show": [w0, w1], "noCollide": True, "noShadow": True})

add_set(LR, PRES); add_set(CLS, [[T_EXAM, T_SILL]]); add_set(SILL, [[T_SILL, T_SNAP]]); add_set(GYM, [[T_GYM, T_EXAM]]); add_set(YARD, YWIN)


def symbol(kind, pos, t0, t1, size=0.75, rise=2.0, yaw=0.0, sway=0.3, spin=0.45):
    """A flat picture (heart / z / question / sparkle .png) standing in the scene itself, like a paper cut-out: it has its own place and direction
    (yaw: the way it faces, 0 = +z), drifts up, rocks and turns, and passes behind heads. Not a billboard and not a 3D model."""
    n = 5; ph = pos[0] * 1.7 + pos[2]
    P([size, size], pos, None, decal=W3 + kind + ".png", unlit=True, zOffset=0, pop=0.16, show=[round(t0, 3), round(t1, 3)], noCollide=True,
      keys=[{"t": round(t0 + (t1 - t0) * k / n, 3), "pos": [round(pos[0] + sway * math.sin(k * 1.4 + ph), 3), round(pos[1] + rise * k / n, 3), pos[2]],
             "rotY": round(PI + yaw + spin * math.sin(k * 1.1 + ph), 3), "rotZ": round(0.16 * math.sin(k * 1.3 + ph + 1), 3), "ease": "linear"} for k in range(n + 1)])


heart = lambda pos, t0, t1, size=0.75, rise=2.0, **kw: symbol("heart", pos, t0, t1, size, rise, **kw)
# ============================================================ characters
KS = 0.76                                                        # the noob is a kid
NX, MX = 10.1, 6.9                                               # noob and mom in the living room (z 0)
SKINS = ["#F1C9A5", "#EAB892", "#CC8E69", "#F6D5B8", "#B97A56"]
HAIR = ["blondeHair", "blackHair", "longHair", "blondeHair2", {"preset": "bunHair", "color": "#5A3423"}]
OFF = lambda i: [200.0 + 6 * i, 0, 200.0]
girl = lambda i: {"outfit": "femaleStudent", "body": "female", "face": ("heart_laugh", "heart_cat", "heart_joy")[i % 3], "accessories": [HAIR[i]], "position": OFF(i), "rotationY": 0,
                  "colors": {k: SKINS[i] for k in ("head", "arms", "legs", "skin")}}
SOFA = [0.0, 1.5, 5.05]
TIP = -0.42                                                      # how far his sleeping head is tipped
chars = {
    "noob": {**cast.noob(), "scale": KS, "headScale": 1.22, "faceY": 0.12, "position": [NX, 0, 0], "rotationY": -PI / 2},
    "mom": {**cast.mom(), "position": [MX, 0.12, 0], "rotationY": PI / 2},
    "grandpa": {**cast.grandpa(), "position": SOFA, "rotationY": PI},
    "young": {**cast.young_grandpa(), "position": OFF(10), "rotationY": 0},
    "youngB": {**cast.young_grandpa("jersey"), "position": OFF(11), "rotationY": 0},
    **{f"g{i}": girl(i) for i in range(5)},
    "b0": {"outfit": "maleStudent", "accessories": ["shortHair"], "face": "ooh", "position": OFF(12), "rotationY": 0, "colors": {k: "#EAB892" for k in ("head", "arms", "legs", "skin")}},
}
moves, A = [], []
step = lambda c, t, pos, yaw: moves.append({"char": c, "t": round(t, 3), "pos": pos, "yaw": yaw, "ease": "step", "faceDir": False})
go = lambda c, t, pos, yaw=None, **kw: moves.append({"char": c, "t": round(t, 3), "pos": pos, **({"yaw": yaw} if yaw is not None else {}), "ease": "linear", **kw})
act = lambda c, anim, s, e, fade=0.2, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
yaw_to = lambda a, b: round(math.atan2(b[0] - a[0], b[2] - a[2]), 4)
yd, gm, cl = (lambda x, z, y=0.0: [YX + x, y, z]), (lambda x, z, y=0.0: [GX + x, y, z]), (lambda x, z, y=0.0: [CX + x, y, CZ + z])

# --- now: the noob holds the photo up to mom
act("noob", "holdFrame", -5, 99, 0.01, **HOLD)
face("noob", "cat", -1, T_FB)
FW, FH, GRIP = 1.0, 1.2, [0, FY, FZ]                           # the frame's outer size; its centre from the noob's torso joint (his own studs): between his hands


def framed(size, off, color=None, **kw):
    """A part of the framed photo, fixed to the noob; off = (up, to his left, toward the viewer) from the frame's centre."""
    P([size[0], size[2], size[1]], [0, 0, 0], color, carryLocal=[off[0], off[2], off[1]], noCollide=True, show=[-1, 99],
      carry={"char": "noob", "joint": "root", "grip": GRIP, "phases": [{"from": 0, "at": [0, 0, 0], "pitch": -0.16, "yaw": PI / 2, "roll": PI / 2}]}, **kw)


BAR = 0.105
framed([FH - 0.06, FW - 0.06, 0.08], (0, 0, -0.05), "#3A2416")                              # back board
framed([FH - 2 * BAR + 0.04, FW - 2 * BAR + 0.04, 0.05], (0, 0, 0.03), None, image=W3 + "photo.png")
for s in (-1, 1):
    framed([BAR, FW, 0.16], (s * (FH - BAR) / 2, 0, 0.03), "#7A4A22"); framed([FH - 2 * BAR, BAR - 0.01, 0.13], (0, s * (FW - BAR) / 2, 0.03), "#7A4A22")
    framed([0.036, FW - 2 * BAR - 0.01, 0.11], (s * (FH / 2 - BAR - 0.02), 0, 0.05), "#E2B65A"); framed([FH - 2 * BAR, 0.036, 0.09], (0, s * (FW / 2 - BAR - 0.02), 0.05), "#E2B65A")   # gold inner edge
symbol("question", [NX - 0.66, 4.3, -0.4], 0.2, T_IN + 0.05, 0.95, 0.12, yaw=-0.6, sway=0.05, spin=0.35)
# mom looks, then turns and points at grandpa
face("mom", "ooh", 0.45, T_MOM + 0.1); face("mom", "joy", T_MOM + 0.1, 99)
POINT = yaw_to([MX, 0.12, 0], SOFA) + 0.25
moves.append({"char": "mom", "t": T_MOM + 0.02, "pos": [MX, 0.12, 0], "yaw": PI / 2, "faceDir": False})
moves.append({"char": "mom", "t": T_MOM + 0.36, "pos": [MX, 0.12, 0], "yaw": POINT, "faceDir": False, "ease": "outBack"})
act("mom", "point", T_MOM + 0.12, T_FB + 0.5, 0.16)
# grandpa sleeps in front of the TV: his head has tipped over to one side and stays there
act("grandpa", "sit", -5, 99, 0.01); act("grandpa", "sitAsleep", -5, T_SNAP, 0.01, tilt=TIP)
for k in range(4):                                               # solid Zs drifting up from his head
    symbol("z", [-0.66, 5.6, 5.5], T_GP + 0.5 * k, T_GP + 1.1 + 0.5 * k, 0.46, 0.9, yaw=PI, sway=0.1, spin=0.4)
    symbol("z", [-0.3, 5.6, 4.35], T_TV - 0.85 + 0.42 * k, min(T_GP, T_TV + 0.35 + 0.42 * k), 0.66, 1.3 * (min(T_GP, T_TV + 0.35 + 0.42 * k) - (T_TV - 0.85 + 0.42 * k)), yaw=0.0, sway=0.1, spin=0.4)
# --- then (1): he walks up the school path, girls on both sides
step("young", T_FB - 0.6, yd(0, -11.6), 0); go("young", T_FACE - 0.02, yd(0, -4.2), 0)
for i, (x, z) in enumerate(((-3.1, -8.0), (3.1, -8.6), (-3.1, -12.0), (3.1, -12.8), (-3.2, -15.8))):
    step(f"g{i}", T_FB - 0.6, yd(x, z), yaw_to([x, 0, z], [0, 0, z + 2.5]))
    act(f"g{i}", ("cheer", "hug", "waveBig", "cheer", "waveBig")[i], T_FB - 0.6 + 0.04 * i, T_FACE + 0.1, 0.1, speed=0.9 + 0.07 * i)
    for k in range(3):
        heart([round(YX + x * 0.86, 2), 6.15, z], T_FB + 0.1 + 0.6 * k + 0.13 * i, T_FB + 1.1 + 0.6 * k + 0.13 * i, 0.8)
face("young", "cool", T_FB - 1, T_GYM)
# (2) close-up: he tilts his head and winks at the camera
step("young", T_FACE, yd(0, -4.2), 0)
T_WINK = T_FACE + 0.32
act("young", "winkTilt", T_FACE - 0.02, T_GYM + 0.2, 0.12, at=T_WINK - T_FACE - 0.08)
face("young", "young_wink", T_WINK, T_GYM)
heart([YX + 0.72, 3.95, -3.3], T_WINK + 0.04, T_WINK + 0.75, 0.4, 0.75, sway=0.06); symbol("sparkle", [YX + 1.15, 5.45, -3.6], T_WINK + 0.06, T_WINK + 0.6, 0.55, 0.05, sway=0, spin=0.5)
# (3) the dunk
step("youngB", T_GYM - 0.4, gm(-4.4, HZ - 1.9), PI / 2)
go("youngB", T_JUMP, gm(4.2, HZ - 1.9), PI / 2, faceDir=False)
for k in range(1, 7):                                            # up in an arc to the rim
    u = k / 6; go("youngB", T_JUMP + (T_SLAM - T_JUMP) * u, gm(4.2 + (SX - 4.2) * u, HZ - 1.9, round(SY * (1 - (1 - u) ** 2), 3)), PI / 2, faceDir=False)
go("youngB", T_DROP, gm(SX + 0.1, HZ - 1.9, SY - 0.15), PI / 2, faceDir=False)
moves.append({"char": "youngB", "t": round(T_DROP + 0.36, 3), "pos": gm(SX, HZ - 1.9), "yaw": PI / 2, "ease": "in", "faceDir": False})
act("youngB", "dunk", T_JUMP - 0.06, T_DROP + 0.1, 0.1, slam=T_SLAM - T_JUMP + 0.06, head=0.0, look=0.05, roll=0.2)
face("youngB", "cool", 0, T_JUMP + 0.05); face("youngB", "cool_ooh", T_JUMP + 0.05, 99)
SEATS = ((-6.6, 1), (-4.0, 0), (-1.4, 1), (1.2, 0), (3.8, 1))       # girls on the bleachers
for i, (x, r) in enumerate(SEATS):
    step(f"g{i}", T_GYM - 0.3, gm(x, -9.6 - 1.9 * r, 1.0 + 1.2 * r), 0.05)
    act(f"g{i}", "cheerTilt", T_GYM - 0.3, T_AIR, 0.1, side=(1, -1, -1, 1, -1)[i], speed=1.0 + 0.09 * i)
    for k in range(3):                                           # (scene time: they float up in slow motion too)
        heart([GX + x, 6.8 + 1.2 * r, -8.6 - 1.9 * r], T_GYM + 0.1 + 0.2 * k + 0.05 * i, T_GYM + 0.9 + 0.2 * k + 0.05 * i, 0.9)
for i, (x, z, sd, yw) in enumerate(((-3.6, 0.2, 1, 0.3), (-5.4, 3.0, -1, -0.2), (-3.4, 5.4, -1, -0.35), (-7.6, 0.8, 1, 0.15), (-7.2, 5.2, -1, 0.2))):   # behind him in the dunk shot
    step(f"g{i}", T_AIR, gm(x, z), PI / 2 + yw); act(f"g{i}", "cheerTilt", T_AIR, T_EXAM + 0.1, 0.01, side=sd, speed=1.6 + 0.1 * i)
# (4) 100 in the exam
step("young", T_EXAM - 0.05, cl(KX, KZ + 2.35, 1.12), PI)
act("young", "sitShowPaper", T_EXAM - 0.1, T_SILL, 0.01)
face("young", "cool", T_EXAM - 0.1, T_CLASS + 0.5); face("young", "smile", T_CLASS + 0.5, T_SILL)
P([1.8, 0.04, 1.35], [0, 0, 0], None, shape="paper", curl=[0.16, 0.12, 0.16], image=W3 + "exam_100.png", id="paper", noCollide=True, show=[T_CLASS, T_SILL],
  carry={"char": "young", "joint": "rsh", "grip": [0, -1.95, 0.2], "phases": [{"from": 0, "at": [0, 0, 0], "pitch": 1.75, "yaw": PI / 2, "roll": PI / 2, "off": [-0.22, 0.75, 0.1]}]})
for i, (c, x, z, an) in enumerate((("g1", -2.75, 6.1, "hug"), ("g0", 2.9, 6.3, "cheer"), ("b0", 0.15, 7.4, "shocked"), ("g4", -5.6, 7.8, "waveBig"), ("g2", 5.6, 8.0, "hug"))):
    step(c, T_EXAM - 0.05, cl(KX + x, KZ + z), yaw_to([x, 0, z], [0, 0, 2.4])); act(c, an, T_EXAM - 0.05, T_SILL, 0.05, speed=1 + 0.08 * i)
    if c != "b0":
        for k in range(1):
            heart([CX + KX + x * 0.95, 6.1, CZ + KZ + z - 0.7], T_CLASS + 0.1 + 0.7 * k + 0.12 * i, T_CLASS + 1.1 + 0.7 * k + 0.12 * i, 0.75, yaw=PI)
for c in ("g3",):
    step(c, T_EXAM - 0.05, OFF(3), 0)
# (5) reading on the window ledge, cherry trees outside; he looks up from the book, over at the camera, FLASH
T_FLASH, T_LOOK = T_SNAP - 0.06, T_SILL + 0.7
T_SMILE = T_LOOK + 0.62                                         # he has seen the camera: both eyes shut in a happy smile
SEAT = [CX - 17.55, LT - 2.0, CZ + WZ + 2.95]                    # his back to the window post, legs along the ledge
step("young", T_SILL, SEAT, PI)
act("young", "sillRead", T_SILL - 0.02, T_SNAP + 0.1, 0.01, at=T_LOOK - T_SILL, look=-0.95, tilt=0.12, smile=T_SMILE - T_SILL, restP=-0.22, restR=0.1)
face("young", "cool", T_SILL, T_SMILE); face("young", "smile", T_SMILE, 99)
P([2.0, 1.5, 0.3], [0, 0, 0], None, model="/assets/props/book_open.glb", id="book", noCollide=True, show=[T_SILL, T_SNAP],
  carry={"char": "young", "joint": "lsh", "grip": [0, -1.95, 0], "phases": [{"from": 0, "at": [0, 0, 0], "pitch": 1.62 + 0.25, "off": [-0.55, 0.7, 0.14]}]})
for i in range(5):
    step(f"g{i}", T_SILL, OFF(i), 0)
step("b0", T_SILL, OFF(12), 0)

# --- back to now: the noob looks from the photo to grandpa
step("young", T_SNAP + 0.2, OFF(10), 0); step("youngB", T_EXAM + 0.2, OFF(11), 0)
T_SEE = T_SNAP + 0.42                                            # it sinks in
face("noob", "ooh", T_SNAP - 0.1, T_SEE); face("noob", "shocked", T_SEE, T_GP2); face("noob", "flat_sweat", T_GP2, 99)
act("noob", "holdFrame", T_SEE, T_GP2, 0.12, look=LOOK, head=0.0, **HOLD)
act("mom", "idle", T_SNAP - 0.2, 99, 0.1)
step("mom", T_GP2 - 0.03, OFF(14), 0)                             # out of the way: the camera swings round right where she stood
# grandpa is awake, and smirks at the noob, who stands to his right (screen left to right: +x)
act("grandpa", "sitSmug", T_SNAP, 99, 0.01, tilt=-0.1, look=-0.86, twist=-0.2); face("grandpa", "smirk", T_SNAP, 99)

# ============================================================ shots
LIV = {}
YL = {"light": {"keyDir": [-0.45, -0.75, -0.62], "key": 1.15, "keyColor": "#FFE6BE", "ambient": 0.55, "ambientSky": "#FFF3E2", "ambientGround": "#D9B79A", "fill": 0.14, "fillColor": "#FFE9D8", "rimDir": [0.3, -0.4, 0.9], "rim": 0.2, "exposure": 0.92}}
GL = {"light": {"keyDir": [0.35, -1, -0.55], "key": 0.95, "keyColor": "#FFF0DA", "ambient": 0.52, "ambientSky": "#FFF6EA", "ambientGround": "#C49A6A", "fill": 0.18, "fillColor": "#FFF0E0", "rim": 0.2, "rimDir": [0.4, -0.4, 0.9], "exposure": 0.92}}
KL = {"light": {"keyDir": [1, -0.32, 0.3], "key": 1.7, "keyColor": "#FFB770", "ambient": 0.6, "ambientSky": "#D9C6AC", "ambientGround": "#8A735C", "fill": 0.32, "fillColor": "#FFE4C8", "rim": 0.15, "rimDir": [1, -0.3, 0.4], "exposure": 1.0}}
CL = {"light": {"keyDir": [-0.55, -1.0, 0.55], "key": 1.75, "keyColor": "#FFC988", "ambient": 0.24, "ambientSky": "#8FA6D8", "ambientGround": "#5A4636", "fill": 0.65, "fillColor": "#FFE0BC", "rim": 1.5, "rimColor": "#BFD8FF", "rimDir": [0.9, -0.35, 0.35], "exposure": 0.98}}   # the dunk: warm spotlight on the face, cool rim light from behind, dark gym
WL = {"light": {"keyDir": [0.3, -1.0, 0.45], "key": 0.6, "keyColor": "#FFE9D2", "ambient": 0.25, "ambientSky": "#E9E4F2", "ambientGround": "#9A8478", "fill": 0.42, "fillColor": "#FFEBDC", "rim": 1.9, "rimColor": "#FFE6EA", "rimDir": [0.9, -0.3, -0.1], "exposure": 1.42,
                "bloom": {"threshold": 0.76, "weight": 0.4}, "glow": 0.6}}   # on the ledge: dazzling spring light outside, the classroom a little dark, more bloom
HL = {"light": {}}
BL = {"light": {"fill": 0.8, "fillColor": "#EAEEFA", "ambientGround": "#C9C6C4"}}   # grandpa from behind: his grey hair must not turn brown
SL = {"light": {"ambient": 0.72, "ambientGround": "#A08A72", "fill": 0.26, "fillColor": "#FFE6CC"}}   # grandpa on the sofa, all of him: the dark sofa and clothes must read
WH = lambda d: {"in": "whip", "whipLen": 0.22, "whipEase": "inOutBack", "whipDir": d}
ALLG = [f"g{i}" for i in range(5)] + ["b0"]
sh = lambda t, focus, pos, target, fov, **kw: {"start": t, "type": "medium", "focus": focus, "pos": pos, "target": target, "fov": fov, "move": "static", "handheld": 1, "sway": 0.04, **kw}
YP = yd(0, -4.2)
ASKP, ASKT = [MX - 0.75, 4.2, 0.0], [NX - 0.6, 2.95, 0.0]            # from where mom looks: his face above, the framed photo below
PHC, PHT = [NX - 2.28, 2.7, 0.0], [NX - 0.98, 2.33, 0.0]              # the photo alone fills the picture
shots = [
    sh(0, "noob", [6.0, 4.5, 4.3], [9.45, 3.25, 0.1], 47, endPos=[6.2, 4.4, 4.05], require=["mom"], follow=False, intro={"back": 1.0, "up": 0.3, "dur": 1.0}),   # over mom's shoulder: his face over the framed photo
    sh(T_IN, "noob", ASKP, ASKT, 58, endPos=[ASKP[0] + 0.45, ASKP[1] - 0.05, 0], follow=False, **WH("right")),
    sh(T_MOM, "mom", [7.7, 4.7, 6.4], [6.0, 4.15, 0.3], 50, endPos=[7.4, 4.65, 5.9], follow=False, **WH("left")),
    sh(T_TV, "grandpa", [0.55, 7.1, 10.4], [-0.55, 4.7, -4], 52, endPos=[0.4, 6.9, 9.9], follow=False, **WH("left"), **BL),
    sh(T_GP, "grandpa", [0.7, 4.7, 0.2], [0, 4.95, 5], 42, endPos=[0.15, 4.85, 1.2], endFov=31, moveT=[T_GP + 0.75, T_FB], moveEase="in", follow=False, **WH("up"), **HL),
    # then
    sh(T_FB, "young", yd(0.8, 3.4, 1.7), yd(0, -8, 4.4), 56, endPos=yd(0.4, 3.0, 2.3), endTarget=yd(0, -4.5, 4.0), require=ALLG, follow=False, moveEase="linear", **YL),
    sh(T_FACE, "young", yd(0.9, 0.9, 4.5), yd(-0.18, -4.2, 4.65), 43, endPos=yd(-0.4, 0.5, 4.6), endFov=38, moveEase="linear", follow=False, **WH("right")),
    sh(T_GYM, "youngB", gm(5.6, 10.4, 1.7), gm(-1.6, 1.0, 3.7), 50, endPos=gm(8.4, 9.6, 1.5), endTarget=gm(4.2, 1.0, 3.8), moveEase="linear", require=ALLG, follow=False, **WH("left"), **GL),
    # the jump in slow motion: low by the hoop, he flies at the camera, his face in the light, everything behind him soft
    sh(T_AIR, "youngB", gm(10.9, -0.9, 4.1), gm(5.2, 0.85, 5.0), 48, endPos=gm(12.7, -0.9, 7.4), endTarget=gm(7.7, 1.3, 8.6), endFov=55, moveT=[T_AIR, V_SLAM], moveEase="linear", require=ALLG, follow=False,
       dof={"fStop": 1.2, "focalLength": 120, "focus": 6.0}, **WH("right"), **CL),
    sh(T_EXAM, [PX, DT, PZ], [PX + 0.1, DT + 3.7, PZ + 0.62], [PX, DT, PZ - 0.56], 46, endPos=[PX + 0.05, DT + 3.4, PZ + 0.47], moveEase="linear", **WH("down"), **KL),
    sh(T_CLASS, "young", cl(KX + 0.1, KZ - 4.9, 4.9), cl(KX + 0.72, KZ + 2.4, 4.45), 58, endPos=cl(KX + 0.3, KZ - 4.2, 4.8), require=ALLG, follow=False, **WH("up")),
    sh(T_SILL, "young", cl(-8.9, -4.6, 6.4), cl(-17.6, -1.95, 5.75), 50, endPos=cl(-9.8, -4.5, 6.3), endTarget=cl(-17.6, -1.75, 5.85), moveEase="linear", follow=False, **WH("left"), **WL),
    # now
    sh(T_SNAP, "noob", PHC, PHT, 34, endPos=ASKP, endTarget=ASKT, endFov=58, moveT=[T_SNAP + 0.12, T_SEE], moveEase="quad", follow=False, **HL),
    # through the noob's eyes: grandpa on the sofa turns his head and smirks right at him
    sh(T_GP2, "grandpa", [NX - 0.9, 3.95, 0.35], [0.1, 3.85, 5.45], 40, endPos=[NX - 1.35, 3.95, 0.55], moveEase="linear", follow=False, **WH("left"), **SL),
    sh(T_END, "noob", [NX - 3.0, 3.8, 0.25], [NX, 3.5, 0.0], 42, endPos=[NX - 2.75, 3.75, 0.1], endFov=36, moveEase="linear", follow=False, **WH("right"), **HL),
]
if PHOTO:                                                        # only the picture for the old photo: him in the flash pose
    ts = 1
    shots = [sh(0, "young", yd(0.1, 0.9, 4.6), yd(0, -4.2, 4.35), 44, handheld=0, sway=0, follow=False, **YL)]
    YARD_ = [dict(p, show=[-1, 99]) for p in YARD if "show" not in p or p["show"][0] == YWIN[0][0]]; PROPS = YARD_
    moves, A = [{"char": "young", "t": 0, "pos": yd(0, -4.2), "yaw": 0, "ease": "step", "faceDir": False}], []
    act("young", "chinPose", -1, 9, 0.01); face("young", "cool", -1, 9)

static = lambda L: [p for p in L if "keys" not in p and "carry" not in p and "decal" not in p and p.get("shape") != "curtain"]
bad = [b for L in (LR, SILL, [p for p in CLS if p.get("image") is None], GYM, YARD) for b in zfight_check(static(L))]   # each set on its own (they are never on screen together)
for b in bad[:12]:
    print("[z-fight]", *b)
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

MEM = "sepia(0.22) saturate(1.12) brightness(1.03)"              # the look of the memory
script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0,
    "motionBlur": 1, "motionBlurOn": "in", "mainCharacter": "noob", "lighting": "skit",
    "title": "" if PHOTO else "grandpa during his highschool:",
    "labels": [],
    "characters": chars, "moves": moves, "actions": A, "shots": shots, "props": PROPS,
    "slowmo": [] if PHOTO else [{"start": T_GYM, "end": T_EXAM, "rates": slow_rates()}],
    "environment": {"groundY": -1.5, "ground": "#93BE6C", "sky": ["#7DB9EC", "#FDEBDD"], "fog": True},
    "ripples": [] if PHOTO else [{"t": T_FB, "len": 0.55, "amp": 55}],
    "flashes": [] if PHOTO else [{"t": T_FB, "in": 0.32, "out": 0.4, "color": "#FFF6E6"}, {"t": T_FLASH, "in": 0.05, "out": 0.4, "color": "#FFFFFF"}],
    "filters": [] if PHOTO else [{"start": a, "end": b, "css": c, "haze": h} for a, b, c, h in ((T_FB, T_AIR, MEM, 0.42), (T_AIR, T_EXAM, "contrast(1.14) saturate(1.18)", 0), (T_EXAM, T_SILL, MEM, 0.42), (T_SILL, T_SNAP, "sepia(0.1) saturate(1.1)", 0.12))],
    "shakes": [{"t": V_SLAM, "amp": 0.03, "len": 0.45}, {"t": T_MARK, "amp": 0.02, "len": 0.3}],
    "lightingOverrides": {"ambient": 0.5, "ambientSky": "#C9B59A", "ambientGround": "#7A6550", "key": 1.15, "keyColor": "#FFBE80", "keyDir": [0.55, -0.6, -0.6],
                          "fill": 0.2, "fillColor": "#FFE2C6", "fillDir": [0.7, -0.3, 0.6], "rim": 0.12, "rimColor": "#FFC890", "rimDir": [0.4, -0.3, 1.0],
                          "shadowDarkness": 0.2, "exposure": 0.95, "vignette": 1.5, "bloom": {"threshold": 0.85, "weight": 0.22, "kernel": 64}, "glow": 0.45, "dof": None,
                          "grade": {"globalSaturation": 0, "shadowsHue": 25, "shadowsDensity": 5, "highlightsHue": 28, "highlightsDensity": 4}},
    "lights": [{"pos": [0, 5.0, -8.0], "color": "#CFE0FF", "intensity": 0.7, "range": 16}, {"pos": [11.4, 6.2, -8.2], "color": "#FFC98A", "intensity": 0.7, "range": 12},
               {"pos": [2, 10.4, 1], "color": "#FFE6C4", "intensity": 0.35, "range": 18}, {"pos": [CX - 15, 5, CZ + 2], "color": "#FFB873", "intensity": 0.5, "range": 16}],
}
out = os.path.join(HERE, "build", "photo") if PHOTO else HERE
build = os.path.join(out, "build"); os.makedirs(build, exist_ok=True)
json.dump(script, open(os.path.join(out, "script.json"), "w"), indent=1)
json.dump({"duration": DUR, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
if PHOTO:
    print(f"photo still at {ts}"); open(os.path.join(build, "t.txt"), "w").write(str(ts)); sys.exit(0)

# ============================================================ music: the song as it is
SR = 48000
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-map", "0:a", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
y = np.frombuffer(raw, np.float32).reshape(-1, 2)
n = int(DUR * SR); mix = np.zeros((n, 2), np.float32); mix[:min(n, len(y))] = y[:n]
mix *= min(1.0, 0.98 / float(np.abs(mix).max()))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(build, "voice.wav")], input=mix.tobytes(), check=True)
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| {DUR:.2f} s")
if bad:
    sys.exit(1)
