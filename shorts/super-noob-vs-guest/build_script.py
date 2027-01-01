"""Super Noob vs Super Guest, part 1: the ball, the lorry, the kick (16:9, 60 fps). Writes script.json, build/timeline.json and a silent build/voice.wav.
Needs build/crash.json (crash_sim.py). Then make_sound.py and scripts/render-parallel.sh.

Two clocks: video time and scene time. Each shot says which stretch of scene time it shows (SHOT(..., scene=[(s into the shot, scene t), ...])), so slow motion and replays from another angle
are only a matter of that list. Everything that moves in the scene is timed in scene time, T = the kick."""
import json
import math
import os
import random
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "tools")]
os.chdir(ROOT)
import numpy as np  # noqa
from scipy.spatial.transform import Rotation as Rot  # noqa
from grip import grip  # noqa
from characters import cast  # noqa
import sets.city.street as street  # noqa
from sets.city.street import CAFE, PV, jmesh  # noqa
from sets.city.cape import TOP, LEN, BACK  # noqa

PI = math.pi
SIM = json.load(open(os.path.join(HERE, "build", "crash.json")))
TJ = json.load(open("sets/city/truck.json"))
T, V0, XH, ZT = 20.0, 46.0, -11.0, 5.5
R = random.Random(12)
SHOTS, MAP, ACTIONS, MOVES, PROPS, CHARS, BITS, SHAKES, BLURS = [], [], [], [], [], {}, [], [], []
VT = {}                                                       # shot name -> (video start, video end, [(video t, scene t)])
NOW = 0.0
r3 = lambda v: [round(float(x), 3) for x in v]


def SHOT(name, dur, scene, keys, focus=None, **k):
    """keys: [(s into the shot, pos, target, fov, roll?)]"""
    global NOW
    a = round(NOW, 4); NOW = round(NOW + dur, 4)
    rows = [(a + u, s) for u, s in scene]
    VT[name] = (a, NOW, rows)
    for v, s in rows:
        MAP.append([round(v, 4), round(s, 5), round(MAP_W(v, s, rows), 4)])
    sh = {"start": a, "type": "medium", "focus": focus or [0, 3, 0], "move": "static", "follow": False, "noHide": True, "handheld": k.pop("hh", .25), "pos": r3(keys[0][1]), "target": r3(keys[0][2]), "fov": keys[0][3], **k}
    ease = sh.pop("ease", None)
    sh["keys"] = [{"t": round(a + q[0], 4), "pos": r3(q[1]), "target": r3(q[2]), "fov": q[3], "roll": round(math.radians(q[4]), 4) if len(q) > 4 else 0, **({"ease": ease} if ease else {})} for q in keys]
    SHOTS.append(sh)


W0 = [0.0, None]
def MAP_W(v, s, rows):
    """the wind's clock: video time, slowed in slow motion but never stopped"""
    if W0[1] is None: W0[1] = (v, s); return 0.0
    v0, s0 = W0[1]; dv = v - v0; rate = 1 if dv <= 0 else min(1, max(.30, (s - s0) / dv)); W0[0] += dv * rate; W0[1] = (v, s); return W0[0]


def S(name, u):
    """scene time u video seconds into a shot"""
    a, b, rows = VT[name]; return float(np.interp(a + u, [r[0] for r in rows], [r[1] for r in rows]))


def V(s, name):
    """video time of scene time s in a shot"""
    a, b, rows = VT[name]; return float(np.interp(s, [r[1] for r in rows], [r[0] for r in rows]))


def act(c, a, b, anim=None, **k):
    ACTIONS.append({"char": c, "start": round(a, 5), "end": round(b, 5), **({"anim": anim} if anim else {}), **k})


def track(c, *ks, a=None, b=999, fade=.15, **k):
    """ks: (scene t, {pose values}, ease?)"""
    a = ks[0][0] if a is None else a
    act(c, a, b, "keys", keys=[{"t": round(q[0] - a, 5), **q[1], **({"ease": q[2]} if len(q) > 2 else {})} for q in ks], fadeIn=fade, fadeOut=.01, **k)


def faces(c, *fs):
    """(scene t, face) ... each until the next"""
    for (a, f), n in zip(fs, [*fs[1:], (999, None)]):
        act(c, a, n[0], face=f)


def at(c, t, pos, yaw=0.0, ease="step", **k):
    MOVES.append({"char": c, "t": round(t, 5), "pos": r3(pos), "yaw": round(yaw, 4), "ease": ease, "faceDir": False, **k})


def model(f, pos=(0, 0, 0), **k):
    PROPS.append({"model": f if f.startswith("/") else jmesh(f), "size": [1, 1, 1], "pos": r3(pos), "noContact": True, "noCollide": True, **k})


# ------------------------------------------------------------------ shots
KID = (1.0, 0, 5.0)
KID0 = (-.6, PV, 14.2)
STALL = street.STALL
MOM = (STALL[0] - 3.6, PV, STALL[2] + .1)
SHOT("open", 3.8, [(0, T - 12.8), (3.8, T - 9.0)], [(0, (13.6, 7.4, -3.4), (.6, 3.4, 13.0), 42), (.3, (13.2, 7.2, -3.0), (.6, 3.4, 13.0), 42), (3.8, (2.4, 3.3, 5.2), (1.5, 2.7, 15.0), 40)], ease="quad")
SHOT("play", 2.6, [(0, T - 9.0), (2.6, T - 6.4)], [(0, (-3.5, 2.3, 7.8), (.75, 2.35, 14.4), 42), (2.6, (-2.9, 2.2, 8.4), (.55, 2.25, 14.4), 40)])
SHOT("lose", 2.3, [(0, T - 6.4), (2.3, T - 4.1)], [(0, (-4.6, 1.8, 8.9), (-.5, 2.25, 14.0), 43), (.60, (-4.6, 1.8, 8.9), (-.4, 2.1, 13.2), 43), (1.5, (-4.2, 1.6, 9.6), (.6, .9, 8.4), 44), (2.3, (-4.0, 1.5, 9.9), (.9, .7, 6.0), 42)])
SHOT("run", 1.75, [(0, T - 4.0), (1.75, T - 2.25)], [(0, (2.4, .95, .6), (.2, 1.9, 12.0), 46), (1.75, (2.1, .9, 1.3), (.6, 1.7, 9.0), 46)])
SHOT("truck", 1.5, [(0, T - 2.75), (1.5, T - 1.25)], [(0, (-98, 1.25, 10.3), (-122, 4.2, 5.5), 50), (.50, (-98, 1.25, 10.3), (-116, 4.4, 5.5), 50), (.95, (-98, 1.3, 10.3), (-93, 4.8, 4.5), 54), (1.5, (-97.6, 1.4, 10.0), (-74, 4.4, 5.3), 50)], ease="quad", hh=.6)
SHOT("grab", 2.3, [(0, T - 1.75), (1.35, T - .55), (1.75, T - .38), (2.3, T - .345)], [(0, (11.6, 2.5, 4.3), (0, 2.15, 5.2), 21), (1.1, (11.4, 2.5, 4.3), (0, 2.3, 5.25), 21), (2.3, (10.6, 2.3, 4.4), (0, 2.7, 5.35), 24)], hide=["hero"])
SHOT("loom", 2.7, [(0, T - .345), (2.7, T - .150)], [(0, (-7.0, 1.7, -4.4), (-7.0, 3.5, 6), 53, 0), (2.7, (-3.2, 1.4, -2.3), (-3.6, 3.3, 6), 53, -4)], ease="linear", hide=["hero"])
SHOT("mom", 1.6, [(0, T - .150), (1.6, T - .125)], [(0, (1.6, 3.6, 8.6), (2.9, 4.0, 15.2), 32, 0), (1.6, (1.8, 3.7, 9.6), (2.9, 4.1, 15.2), 30, 3)], ease="linear", hide=["hero"])
SHOT("close", 2.0, [(0, T - .125), (2.0, T - .030)], [(0, (-1.5, 2.1, 10.9), (.0, 2.5, 5.2), 46, 0), (2.0, (-1.3, 2.0, 10.1), (.1, 2.45, 5.2), 43, 5)], ease="linear", hide=["hero"])
SHOT("dive", .6, [(0, T - .74), (.6, T - .14)], [(0, (-4.2, 2.5, 7.2), (21.5, 29.5, 15.2), 27), (.30, (-4.2, 2.5, 7.2), (11.8, 17.0, 13.6), 34), (.6, (-4.2, 2.5, 7.2), (2.6, 7.2, 11.8), 50)], ease="linear", hh=.8)
SHOT("kick", 2.15, [(0, T - .14), (.15, T + .008), (.9, T + .020), (2.15, T + .058)], [(0, (9.4, 2.5, 9.6), (-3.2, 4.3, 7.6), 44, 0), (.18, (9.2, 2.5, 9.6), (-3.2, 4.3, 7.6), 44, 0), (2.15, (7.6, 2.1, 11.2), (-3.0, 4.4, 7.4), 40, -3)], ease="out")
SHOT("dent", 1.9, [(0, T + .030), (1.9, T + .088)], [(0, (4.2, 7.0, 5.6), (-3.2, 3.6, 8.0), 42, 4), (1.9, (3.3, 6.5, 5.2), (-4.0, 3.5, 6.8), 42, -3)], ease="linear")
SHOT("awe", 1.8, [(0, T + .088), (1.8, T + .122)], [(0, (.4, 4.2, 11.4), (-1.2, 2.9, 3.6), 48, 0), (1.8, (.5, 3.6, 9.7), (-.3, 2.75, 4.2), 42, 2)], ease="linear", hide=["hero"])
SHOT("wink", 2.6, [(0, T + .122), (2.6, T + .158)], [(0, (2.2, 5.0, 4.4), (-.8, 6.9, 12.2), 36, 0), (1.2, (1.7, 6.2, 6.0), (-.85, 7.75, 12.2), 30, 0), (2.6, (1.3, 6.6, 6.8), (-.85, 7.95, 12.2), 28, 0)], ease="quad")
SHOT("fly", 1.15, [(0, T + .158), (1.15, T + 1.308)], [(0, (-4.4, 4.1, 20.1), (-7.0, 5.2, -8), 56), (.35, (-4.5, 4.1, 20.1), (-9.0, 5.8, -12), 54), (1.15, (-4.7, 4.2, 19.6), (-11, 7.0, -17), 50)], ease="quad", hh=.9, hide=["mom"])
SHOT("smash", 1.35, [(0, T + .24), (1.35, T + 1.59)], [(0, (-33, 2.4, -7.0), (-15, 8.0, -14), 58), (.5, (-33.3, 2.4, -6.6), (-16.6, 7.4, -19), 58), (1.35, (-34.0, 2.6, -5.8), (-17, 7.6, -20), 56)], ease="quad", hh=1.2)
SHOT("inside", 1.05, [(0, T + .27), (1.05, T + 1.32)], [(0, (-27.6, 5.0, -32.6), (-14.0, 5.6, -19), 62), (1.05, (-28.4, 5.2, -33.0), (-15.5, 5.4, -21), 62)], ease="quad", hh=1.2)
SHOT("after", 3.9, [(0, T + 2.0), (3.9, T + 5.9)], [(0, (-1.5, 4.6, 19.4), (-15.6, 8.4, -14), 46), (3.9, (-2.0, 4.6, 18.4), (-15.6, 8.6, -14), 42)], ease="quad", hide=["mom"])
SHOT("oops", 2.3, [(0, T + 5.9), (2.3, T + 8.2)], [(0, (-3.6, 3.5, 1.6), (-1.4, 3.7, 12.5), 42), (2.3, (-3.4, 3.5, 2.8), (-1.6, 3.8, 12.5), 39)], ease="quad")
END = NOW

# ------------------------------------------------------------------ the set
PROPS += [dict(p, noCollide=True) for p in street.PROPS()]
cafe_static, cafe_loose = street.CAFE_PROPS()
PROPS += [dict(p, noCollide=True) for p in cafe_static]
for p in cafe_loose:
    b = SIM["cafe"].get(p["f"]); f = jmesh(p["f"])
    if not b:
        model(f, p["c"])
    elif "gone" in b:
        model(f, p["c"], show=[-99, b["gone"]])
    else:
        model(f, p["c"], bake={k: b[k] for k in ("t0", "fps", "v")})

# ------------------------------------------------------------------ the lorry
RY = PI / 2
drive = [{"t": T - 9, "pos": [XH - 9 * V0, 0, ZT], "rotY": RY, "ease": "linear"}, {"t": T, "pos": [XH, 0, ZT], "rotY": RY, "ease": "linear"}]
model("truck_body", (XH, 0, ZT), id="lorry", rotY=RY, keys=drive, show=[-99, T])
DENT = [{"c": [-3.3, 3.7, 8.4], "r": 6.2, "dir": [.8, -.1, -.55], "amp": 2.6, "crumple": .5, "t0": T, "t1": T + .050}]
post = SIM["truck"]; k0 = 9 * 60; tb = {"t0": T, "fps": 60, "v": post["v"][k0 * 7:]}
model("truck_body", (XH, 0, ZT), id="lorry2", bake=tb, show=[T, 999], dent=DENT)
for n in ("wing", "lamp", "hood", "grille", "bumper", "mirror", "door", "doorglass", "windscreen", "wheel"):
    c = (-2.9, 1.38, 7.3) if n == "wheel" else TJ[n]["c"]
    model("truck_" + n, c, parent="lorry", show=[-99, T])
    if n in SIM["parts"]:
        b = SIM["parts"][n]
        if n in ("hood", "wing", "grille", "bumper", "door"):     # the sheet metal is bent as it comes off
            d = [{"c": [-.6 if n != "door" else 0, 0, .2], "r": 1.9 if n != "bumper" else 2.6, "dir": [.5, .5, -.7], "amp": .55, "crumple": .35, "t0": T, "t1": T + .03}]
        else:
            d = None
        model("truck_" + n, c, bake={"t0": T, "fps": 60, "v": b["v"][k0 * 7:]}, show=[T, 999], **({"dent": d} if d else {}))
LIGHTS = []

# ------------------------------------------------------------------ the ball
BR = .42
DROP, P = T - 11.35, .56                                       # he lets go of it; one bounce = P seconds: hand -> ground -> hand
FALL = (2 * (2.10 - PV - BR) / 30) ** .5
def ball_path():
    """held, dropped, dribbled by the kid, then it gets away: rows (t, x, y, z)"""
    rows, t = [], DROP - 1 / 60
    hx, hz = KID0[0] - .36, KID0[2] - 1.05; top = 1.55; td = DROP + FALL - P / 2
    while t < T - 5.95:
        if t < DROP + FALL:
            d = max(0, t - DROP); k = d / FALL; rows.append((t, KID0[0] + (hx - KID0[0]) * k, 2.10 - 15 * d * d, KID0[2] - 1.02 + (hz - KID0[2] + 1.02) * k))
        else:
            u = ((t - td) % P) / P; rows.append((t, hx, PV + BR + (top - PV - BR) * abs(2 * u - 1) ** 1.5, hz))
        t += 1 / 60
    t0, y, vy, x, z = t, rows[-1][2], 7.6, hx, hz; vx, vz = .62, -3.6                   # a push too hard: up and away over the kerb
    goal = (KID[0] + .95, KID[2] + .15)
    while t < T - 1.40:
        d = t - t0
        y += vy / 60; vy -= 30 / 60; fl = (PV if z > 11 else 0) + BR
        if y < fl and vy < 0: y = fl; vy = -vy * .70 if abs(vy) > 1.2 else 0
        k = min(1, d / 3.3); s = 1 - (1 - k) ** 2.1
        x = hx + (goal[0] - hx) * s; z = hz + (goal[1] - hz) * s
        rows.append((t, x, y, z)); t += 1 / 60
    return rows
BALL = ball_path()
bv, q = [], Rot.identity()
for a, b in zip(BALL, BALL[1:] + BALL[-1:]):
    bv += [round(v, 3) for v in a[1:]] + [round(float(v), 4) for v in q.as_quat()]
    d = np.subtract(b[1:], a[1:]); q = Rot.from_rotvec([d[2] / BR + .02, 0, -d[0] / BR]) * q
GOT = T - 1.42                                                 # the kid has it in both hands
model("ball", BALL[0][1:], scale=BR / .62, bake={"t0": BALL[0][0], "fps": 60, "v": bv}, show=[-99, GOT], id="ball")

# ------------------------------------------------------------------ people
KS = .66
HOLD = {"lArmP": .95, "rArmP": .95, "lArmR": -.10, "rArmR": -.10, "lArmX": -.18, "rArmX": .18}
skin = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
CHARS["hero"] = {"position": [0, -40, 0], "outfit": False, "face": "chuckles", "faceY": .17, "bob": False, "autoWalk": False, "accessories": [
    "scarf", {"file": "/assets/city/cape_clasp.glb", "joint": "root", "at": [0, 0, 0]},
    {"file": "/assets/city/cape.glb", "joint": "root", "at": [0, 0, 0], "wind": {"top": TOP, "len": LEN, "back": BACK, "rate": 1.5, "cape": [
        [T - .8, .25, .30, .1], [T - .14, .30, .30, .0], [T - .03, 2.2, .24, 0], [T + .03, 1.9, .26, .15], [T + .12, 1.35, .30, .35], [T + .16, 1.25, .30, .35], [T + .30, 2.0, .30, .1], [T + .62, 2.5, .2, 0], [T + .95, .5, .2, .1], [T + 1.5, .30, .14, .12], [T + 3.0, .26, .10, .12], [T + 9, .24, .10, .12]]}}]}
CHARS["kid"] = {"position": list(KID0), "rotationY": PI, "scale": KS, "headScale": 1.3, "outfit": "/assets/clothing/city_kid.png", "face": "decal_72", "colors": skin("#D9A077"), "bob": False, "accessories": [
    {"preset": "shortHair", "color": "#5B3A24"}, {"file": "/assets/city/ball.glb", "joint": "root", "scale": BR / .62 / KS, "at": [0, -.42, 1.55], "show": [[-99, DROP], [GOT, 999]]}]}
CHARS["mom"] = {**cast.mom(extra=[{"file": "/assets/city/bag.glb", "joint": "lsh", "at": [0, -2.02, .1], "show": [-99, T - .19]}]), "face": "chuckles", "position": list(MOM), "rotationY": PI / 2, "bob": False}
CHARS["seller"] = {"position": [STALL[0] + 3.0, PV, STALL[2]], "rotationY": -PI / 2, "outfit": "/assets/clothing/city_seller.png", "face": "decal_43", "colors": skin("#CC8E69"), "accessories": [{"preset": "shortHair", "color": "#2B2320"}], "bob": False}

# kid: dribbles, the ball gets away, he runs after it, picks it up with his back to the lorry
dr = [(T - 12.9, {**HOLD, "headPitch": -.10, "headYaw": -.35, "headRoll": .1}), (T - 12.3, {"headYaw": -.30, "headRoll": -.08}), (T - 11.8, {"headPitch": .30, "headYaw": 0, "headRoll": 0}, "quad"), (DROP, {"headPitch": .34}), (DROP + .1, {"lArmR": .10, "rArmR": .10, "lArmX": 0, "rArmX": 0}, "out")]
t = DROP + FALL + P / 2
while t < T - 6.0:                                             # the right hand follows the ball down and comes up again
    dr += [(t, {"rArmP": 1.05, "rArmR": .0, "lArmP": .1, "lArmR": .25, "headPitch": .28, "headYaw": -.16, "lean": .06}, "out"), (t + .14, {"rArmP": .62}, "quad"), (t + .28, {"rArmP": .55, "headPitch": .36}, "quad"), (t + .46, {"rArmP": 1.0, "headPitch": .26}, "quad")]; t += .56
# a proud look up at mom in between
dr += [(T - 5.98, {"rArmP": 1.5, "headPitch": .1}, "out"), (T - 5.6, {"rArmP": 1.3, "headPitch": -.2, "lArmP": .6}, "out"), (T - 5.2, {"rArmP": 1.15, "lArmP": 1.0, "headPitch": .15, "headYaw": 0, "lean": .12}, "quad"), (T - 4.6, {"rArmP": 1.2, "lArmP": 1.15, "headPitch": .3, "lean": .16}), (T - 4.35, {"rArmP": .9, "lArmP": .9, "headPitch": .25})]
track("kid", *dr, a=T - 12.9, b=T - 4.15, fade=.01)
at("kid", T - 12.7, KID0, PI)
at("kid", T - 4.3, KID0, PI)
RUN0, RUN1 = T - 4.2, T - 2.15
at("kid", T - 4.2, KID0, PI - .1, "quad")
at("kid", RUN1, (KID[0] - .1, 0, KID[2] + .6), PI - .25, "linear")
act("kid", T - 4.15, RUN1 + .1, "keys", keys=[{"t": 0, "lArmP": 1.15, "rArmP": 1.15, "lArmR": .1, "rArmR": .1, "headPitch": .18}, {"t": .5, "lArmP": 1.3, "rArmP": 1.05}, {"t": 1.0, "lArmP": 1.05, "rArmP": 1.3}, {"t": 1.5, "lArmP": 1.3, "rArmP": 1.15}, {"t": 2.1, "lArmP": 1.2, "rArmP": 1.2}], only=["lArmP", "rArmP", "lArmR", "rArmR", "headPitch"], fadeIn=.2, fadeOut=.1)
at("kid", T - 2.0, KID, PI / 2, "out")
GR = {"lean": .95, "plant": 1, "lArmP": 1.0, "rArmP": 1.0, "lArmR": -.02, "rArmR": -.02, "headPitch": .1}
UP = {"lean": -.08, "plant": .6, **HOLD, "headPitch": .22, "headYaw": 0, "headRoll": 0}
COWER = {**HOLD, "lArmP": 1.15, "rArmP": 1.15, "lean": .34, "plant": .8, "headPitch": -.02, "headRoll": .10, "headYaw": .62}
yK = lambda a, b: math.atan2(b[0] - a[0], b[2] - a[2])
s_ = lambda n, u: S(n, u)
track("kid", (T - 2.05, {"lean": .1, "lArmP": .6, "rArmP": .6}), (T - 1.62, GR, "quad"), (T - 1.45, {"lean": 1.0}), (T - 1.12, UP, "outBack"), (T - 1.0, {"headRoll": .12}), (T - .80, {"headRoll": .1, "headPitch": .16}),
      (T - .64, {"headRoll": 0, "headPitch": -.05, "lean": -.12, "rootY": .12}, "out"), (T - .55, {"rootY": 0, "headYaw": .55}, "quad"), (s_("grab", 1.72), {"headYaw": .95, "headPitch": -.12}, "quad"),
      (s_("loom", .5), {"headYaw": .2, "headPitch": -.22, "lean": -.16}, "quad"), (s_("loom", 2.6), {"headPitch": -.30, "lean": -.24, "headYaw": 0}, "linear"),
      (s_("close", .25), {"lean": -.20, "headPitch": -.26}), (s_("close", 1.05), {**COWER, "lean": .12}, "quad"), (s_("close", 1.9), {"lean": .30, "headPitch": .22, "headRoll": .14}, "quad"),
      (T + .012, {"lean": .34, "headPitch": .28, "headYaw": .2}, "linear"), (s_("awe", .35), {"lean": .30, "headPitch": .22, "headRoll": .1}, "linear"), (s_("awe", 1.0), {"lean": -.02, "headPitch": -.34, "headRoll": 0, "headYaw": 0}, "outBack"), (s_("awe", 1.75), {"headPitch": -.40, "headRoll": -.08}, "quad"),
      (T + .30, {"headPitch": -.30, "headYaw": 0}), (T + .9, {"headPitch": -.06}), (T + 2.0, {"headPitch": -.10, "headYaw": 0, "lean": -.03}), (T + 3.3, {"headPitch": -.30}, "quad"), (T + 4.0, {"headPitch": -.34}), (T + 4.50, {"headPitch": -.12, "lean": -.16, "rootY": .12}, "out"), (T + 4.75, {"rootY": 0, "lean": -.02}, "in"), (T + 5.9, {"headPitch": .02}),
      (T + 6.5, {"headYaw": -.62, "headPitch": -.28}, "quad"), (T + 9, {"headYaw": -.62, "headPitch": -.28}), fade=.15)
at("kid", T - .80, KID, PI / 2)
at("kid", s_("grab", 1.55), KID, PI / 2 - .1, "quad")
at("kid", s_("loom", .7), KID, -PI / 2 + 2 * PI - .18 - 2 * PI + 0, "quad", turn=.01)
at("kid", s_("close", 1.9), KID, -PI / 2 + .10, "linear")
at("kid", s_("awe", .5), KID, -PI / 2 + .10, "linear")
NB = (-.9, 3.9, 12.1)                                          # where he floats in the wink
at("kid", s_("awe", 1.1), KID, yK(KID, NB) - 0, "quad")
at("kid", T + .6, KID, yK(KID, NB), "linear")
STAND_K, STAND_H = (-3.3, PV, 12.3), (-.6, PV, 12.8)
LOOK = yK((0, 0, 12), (-15, 0, -15))
at("kid", T + 1.35, KID, yK(KID, NB), "linear"); at("kid", T + 1.95, STAND_K, LOOK + 2 * PI, "step"); at("kid", T + 5.85, STAND_K, LOOK + 2 * PI, "linear"); at("kid", T + 5.9, STAND_K, PI + .1, "step")
faces("kid", (-99, "decal_72"), (T - 7.6, "tongue"), (T - 5.75, "mindblown"), (T - 4.55, "decal_72"), (T - .72, "mindblown"), (s_("grab", 1.55), "flabbergasted"), (s_("close", .95), "decal_40"), (s_("awe", .62), "mindblown"), (s_("awe", 1.25), "decal_27"), (T + .30, "flabbergasted"), (T + 3.2, "mindblown"), (T + 6.75, "nerve1"))

# mom and the seller
track("mom", (T - 13, {"rArmP": 1.15, "rArmR": -.1, "lArmP": .12, "headPitch": .15}), (T - 11.9, {"rArmP": .95, "headPitch": .22, "headYaw": .12}), (T - 11.0, {"rArmP": 1.25, "headYaw": -.1}), (T - 10.1, {"rArmP": .9, "headPitch": .05}), (T - 9.3, {"rArmP": 1.2, "headPitch": .2}), (T - 8.3, {"rArmP": 1.0, "headPitch": .0, "headYaw": .05}), (T - 7.4, {"rArmP": 1.3, "headPitch": .2}), (T - 6.2, {"rArmP": 1.0}), (T - 4, {"rArmP": 1.2, "headPitch": .1}), (T - 2, {"rArmP": .9}),
      (T - .55, {"rArmP": .8, "headYaw": 0}), (s_("grab", 2.25), {"rArmP": .7, "headPitch": 0, "lean": 0}), (s_("mom", .28), {"rArmP": .7, "lArmP": .2, "lean": -.10, "headPitch": -.05}, "quad"), (s_("mom", .95), {"rArmP": 1.72, "rArmR": .12, "lArmP": 1.35, "lArmR": .3, "lean": .22, "headPitch": -.18, "headRoll": .06}, "quad"), (s_("mom", 1.6), {"rArmP": 1.85, "lArmP": 1.5, "lean": .28, "headPitch": -.22, "headRoll": .1}, "linear"),
      (T + .3, {"rArmP": 1.6, "lArmP": 1.3, "lean": .1, "headPitch": 0, "headRoll": 0}), (T + 1.2, {"rArmP": 2.75, "lArmP": 2.75, "rArmR": .5, "lArmR": .5, "lean": -.05, "headPitch": -.08}), (T + 9, {"headPitch": -.06}), fade=.05)
at("mom", T - 13, MOM, PI / 2); at("mom", T - .6, MOM, PI / 2); at("mom", s_("loom", 1.2), MOM, yK(MOM, KID), "quad"); at("mom", T + 1.9, MOM, yK(MOM, KID), "linear"); at("mom", T + 2, (MOM[0] + .15, PV, MOM[2] + .1), PI + .4, "step")
faces("mom", (-99, "chuckles"), (s_("loom", .8), "flabbergasted"), (s_("mom", .42), "nooo"), (T + .5, "flabbergasted"))
track("seller", (T - 13, {"lArmP": .5, "rArmP": .9, "headPitch": .05}), (T - 12, {"rArmP": 1.3, "headRoll": .1}), (T - 11, {"rArmP": .8, "headRoll": 0}), (T - 10, {"rArmP": 1.2, "headPitch": .2}), (T - 8.5, {"rArmP": .7}), (T - 7, {"rArmP": 1.2, "headRoll": -.08}), (T - 1, {"rArmP": .6}), (T - .3, {"headYaw": .8, "rArmP": .5}), (T + .3, {"lArmP": 2.6, "rArmP": 2.6, "lArmR": .5, "rArmR": .5}), (T + 9, {}), fade=.05)
faces("seller", (-99, "decal_43"), (T - .4, "flabbergasted"))

# the bag falls, the apples hang in the air (slow motion)
hand = (MOM[0] + .2, PV + 1.9, MOM[2] - 1.2)
b0 = s_("mom", .0)
model("bag", hand, show=[b0 - .01, 999], keys=[{"t": b0, "pos": r3(hand), "rotZ": 0, "rotX": 0}, {"t": s_("mom", 1.6), "pos": r3((hand[0] + .1, hand[1] - .9, hand[2] - .5)), "rotZ": .5, "rotX": -.9, "ease": "linear"}, {"t": T + .35, "pos": r3((hand[0] + .2, PV + .32, hand[2] - .9)), "rotZ": .2, "rotX": -1.55, "ease": "in"}])
BITS.append({"kind": "box", "color": "#D8342E", "g": 0, "list": []})

# super noob
def body_root(pose, yaw, foot):
    """where the character must stand so that the sole of its right foot touches `foot` in this pose"""
    g = lambda k: pose.get(k, 0.0)
    Rr = Rot.from_euler("x", g("lean")) * Rot.from_euler("y", g("twist")) * Rot.from_euler("z", g("tilt"))
    Rl = Rot.from_euler("z", -g("rLegR")) * Rot.from_euler("x", -g("rLegP"))
    p = np.array([0, 3 + g("rootY"), 0]) + Rr.apply(np.array([-.5, -1, 0]) + Rl.apply([0, -1.95, 0]))
    return np.array(foot) - Rot.from_euler("y", yaw).apply(p)
KICK = {"lean": -.98, "twist": .25, "tilt": .10, "rLegP": .68, "rLegR": .05, "lLegP": 1.25, "lLegR": .1, "lArmP": .5, "lArmR": .75, "rArmP": -.55, "rArmR": .55, "headPitch": .62, "headYaw": -.15}
YH = math.atan2(-.55, -.8)
KP = np.array([-2.35, 3.85, 9.05])
H0 = body_root(KICK, YH, KP); FAR = H0 + np.array([24, 28.5, 4.2])
YD = math.atan2(-24, -4.2); DIVE = {"lean": PI / 2 + math.atan2(28.5, 24.4), "twist": 0, "tilt": 0, "rLegP": .06, "lLegP": -.10, "rLegR": .04, "lLegR": .05, "rArmP": 3.02, "rArmR": -.06, "lArmP": -.10, "lArmR": .22, "headPitch": -.95, "headYaw": 0, "headRoll": .1}
at("hero", T - .78, FAR, YD); at("hero", T - .15, FAR + (H0 - FAR) * (.63 / .78) + [0, .9, .2], YD, "linear"); at("hero", T, H0, YH, "linear")
at("hero", T + .030, H0 + np.array([-.55, -.05, -.95]), YH, "out")
at("hero", s_("dent", 1.9), H0 + np.array([-.45, .25, -.55]), YH, "quad")
H1 = np.array([-.9, 3.6, 12.3])
YF = PI + .02
at("hero", s_("wink", 0), H1, YF, "quad"); at("hero", s_("wink", 2.6), H1 + [0, .25, .05], YF - .06, "linear")
at("hero", T + .62, STAND_H, YF + .2, "in"); at("hero", T + 1.9, STAND_H, LOOK + 2 * PI - 0, "quad"); at("hero", T + 5.85, STAND_H, LOOK + 2 * PI, "linear"); at("hero", T + 5.9, STAND_H, PI - .05, "step")
FLOAT = {"lean": .02, "twist": -.10, "tilt": 0, "rLegP": .55, "rLegR": .05, "lLegP": -.25, "lLegR": .05, "lArmP": .35, "lArmR": .55, "rArmP": .15, "rArmR": .60, "headPitch": .16, "headYaw": 0, "headRoll": 0}
track("hero", (T - .8, DIVE), (T - .15, {**DIVE, "headRoll": -.05}), (T - .07, {**KICK, "lean": -.3, "rLegP": .1, "lLegP": 1.0}, "linear"), (T - .008, KICK, "out"), (T + .03, {"rLegP": .60, "lean": -.90, "lArmR": .95, "rArmR": .75}), (s_("dent", 1.9), {"rLegP": .74, "lean": -.80, "lLegP": 1.0, "lArmR": .7}, "quad"),
      (s_("wink", 0), FLOAT, "quad"), (s_("wink", .25), {}), (s_("wink", .75), {"headYaw": -.50, "headPitch": .14, "twist": -.22}, "outBack"), (s_("wink", 1.35), {}), (s_("wink", 1.62), {"headRoll": -.56, "rArmP": .2}, "outBack"), (s_("wink", 2.6), {"headRoll": -.52, "headPitch": .10}, "linear"),
      (T + .34, {"headRoll": 0, "headYaw": 0, "headPitch": .1, "rLegP": .15, "lLegP": -.1, "lArmR": .9, "rArmR": .9, "twist": 0}), (T + .62, {"rLegP": 0, "lLegP": 0, "rLegR": .12, "lLegR": .12}, "in"), (T + .74, {"lean": .42, "plant": .8, "lArmR": .5, "rArmR": .5, "headPitch": -.2}, "out"), (T + 1.3, {"lean": 0, "plant": 0, "headPitch": 0, "lArmR": .16, "rArmR": .16, "lArmP": .06, "rArmP": .06, "rLegR": .1, "lLegR": .1}, "quad"),
      (T + 3.3, {"headPitch": -.20}, "quad"), (T + 4.38, {"headPitch": -.10}), (T + 4.54, {"headPitch": .02, "lean": -.08, "lArmR": .4, "rArmR": .4}, "out"), (T + 5.0, {"lean": 0, "lArmR": .16, "rArmR": .16}, "quad"), (T + 5.9, {"headPitch": .02}), (T + 6.35, {"headYaw": -.0}), (T + 6.75, {"headYaw": .62, "headPitch": .30}, "quad"), (T + 9, {"headYaw": .62, "headPitch": .30}), fade=.001, a=T - .8)
faces("hero", (-99, "chuckles"), (s_("wink", 1.50), "hero_wink"), (s_("wink", 2.45), "chuckles"), (T + 3.25, "mindblown"), (T + 6.9, "nerve1"))

# ------------------------------------------------------------------ bits: sparks, glass, paint flakes, bricks, dust
def burst(n, c, v, spread, size, t0, life=99, up=0, rnd=R, sp=14, jit=.3, tj=.0):
    out = []
    for i in range(n):
        d = np.array([rnd.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d)
        vel = np.array(v) * rnd.uniform(.25, 1.25) + d * spread * rnd.uniform(.3, 1); vel[1] += up * rnd.random()
        out.append([round(t0 + rnd.random() * tj, 4), *r3(np.array(c) + d * jit * rnd.random()), *[round(float(x), 2) for x in vel], round(rnd.uniform(*size), 3), round(rnd.uniform(-sp, sp), 2), life if isinstance(life, (int, float)) else round(rnd.uniform(*life), 3), i * 1.37 % 9])
    return out
HIT = (-2.7, 3.9, 8.9)
OUTW = (14, 16, 10)                                            # away from the dent, toward the camera
BITS += [{"kind": "shard", "colors": ["#2F6FC4", "#3E80D6", "#1E4C8E", "#C9CED6", "#8D949E"], "list": burst(90, HIT, OUTW, 34, (.10, .42), T, jit=.9), "floor": .03, "g": 32},
         {"kind": "shard", "colors": ["#E8F6FF", "#CFEAF5", "#FFFFFF"], "glass": True, "list": burst(70, (-1.3, 3.1, 8.2), (10, 14, 8), 30, (.08, .3), T, jit=.5) + burst(150, (-4.0, 6.4, 6.6), (12, 15, 7), 30, (.10, .36), T + .004, jit=1.9), "floor": .03, "g": 32},
         {"kind": "box", "color": "#FFD36B", "glow": True, "stretch": 9, "list": burst(90, HIT, (22, 20, 14), 70, (.022, .05), T, life=(.05, .34), sp=0, jit=.2), "g": 30, "floor": .02},
         {"kind": "puff", "image": "/assets/fx/ring.png", "color": "#FFFFFF", "add": True, "alpha": .6, "grow": 9, "inRate": 60, "list": [[T, *HIT, 0, 0, 0, 1.4, 0, .060, 0], [T + .006, *HIT, 0, 0, 0, .9, 0, .075, 0]]},
         {"kind": "puff", "image": "/assets/fx/glint.png", "color": "#FFF2C4", "add": True, "alpha": 1, "grow": 1.25, "inRate": 60, "list": [[T - .002, HIT[0] + .3, HIT[1], HIT[2] + .4, 0, 0, 0, 9, 0, .022, 0]]},
         {"kind": "puff", "colors": ["#D9D4CB", "#C6C0B6", "#EDE8DF"], "alpha": .20, "grow": 3.0, "drag": 6, "list": burst(14, HIT, (-14, 10, -4), 16, (.8, 1.6), T, life=(.04, .085), sp=1, jit=.8)}]
# the cafe: every stone that lets go gives crumbs and dust, every pane a shower of glass
ev = SIM["events"]; crumbs, dust, glass = [], [], []
for t0, x, y, z, k in ev["wall"]:
    crumbs += burst(9 if k == "wall" else 5, (x, y, z + .5), (-3, 4, 9), 9, (.10, .42), t0, jit=1.0, tj=.04)
    dust += burst(2, (x, y, z + .6), (-1, 2, 12), 7, (2.2, 4.2), t0, life=(1.5, 3.2), sp=.35, jit=1.2, tj=.1)
for t0, x, y, z, hx, hy, hz in ev["glass"]:
    for _ in range(95 if hx > 2 else 35):
        glass.append([round(t0 + R.random() * .02, 4), *r3((x + R.uniform(-hx, hx), y + R.uniform(-hy, hy), z)), *[round(v, 2) for v in (R.uniform(-9, 7), R.uniform(-2, 9), R.uniform(-22, 20))], round(R.uniform(.12, .5), 3), round(R.uniform(-12, 12), 2), 99, R.randrange(99)])
c0 = ev["contact"]
dust += burst(26, (-16, 1.5, -17), (-1, 3, 11), 13, (3.0, 5.5), c0 + .02, life=(1.8, 4.2), sp=.3, jit=5, tj=.35)
BITS += [{"kind": "box", "colors": ["#9C4636", "#B5563F", "#7F382C", "#B9AFA0", "#CFC6B6"], "list": crumbs, "floor": PV + .02, "g": 34, "bounce": .3},
         {"kind": "shard", "colors": ["#E8F6FF", "#CFEAF5", "#FFFFFF"], "glass": True, "list": glass, "floor": PV + .02, "g": 34},
         {"kind": "puff", "colors": ["#D8CCBC", "#C9BCAA", "#E6DCCD", "#BFB2A2"], "alpha": .62, "grow": 2.6, "drag": 2.2, "rise": .5, "inRate": 14, "list": dust}]
BONK = T + 4.42                                                 # the giant cup lands on the lorry
# the lorry steams where it lies; tyre smoke and road dust as it is thrown
BITS.append({"kind": "puff", "colors": ["#F4F4F2", "#E4E6E8"], "alpha": .42, "grow": 3.4, "rise": 3.2, "drag": .6, "inRate": 6, "list": [[round(T + 1.6 + .16 * i, 3), *r3((-18.5 + R.uniform(-1, 1), 5.5, -27 + R.uniform(-1, 1))), .4, .6, 1.6, round(R.uniform(1.2, 1.9), 2), .2, 2.6, i] for i in range(40)]})
BITS.append({"kind": "puff", "colors": ["#CFCAC0", "#DAD5CC"], "alpha": .5, "grow": 3, "drag": 3, "list": [[round(T + .15 + .01 * (i % 6), 3), *r3((XH + R.uniform(-9, 8), .5, ZT + R.uniform(-3, 3))), round(R.uniform(-6, 6), 1), 2, round(R.uniform(-9, 9), 1), round(R.uniform(1, 2), 2), .4, round(R.uniform(.5, 1.0), 2), i] for i in range(26)]})
BITS.append({"kind": "puff", "image": "/assets/fx/glint.png", "color": "#FFFFFF", "add": True, "alpha": 1, "grow": 1.3, "inRate": 5, "list": [[round(s_("wink", 1.62), 5), -1.42, 8.35, 11.25, 0, 0, 0, 1.3, 2, round(s_("wink", 2.35) - s_("wink", 1.62), 5), .3]]})   # the wink's glint: placed below
BITS = [b for b in BITS if b["list"]]
# no piece hangs between the lens and a face while the camera looks at the kid, then at the hero
LOOKS = []
for n in ("awe", "wink"):
    ks = next(sh for sh in SHOTS if sh["start"] == VT[n][0])["keys"]
    for u in np.linspace(0, VT[n][1] - VT[n][0], 12):
        g = lambda k: np.array([np.interp(VT[n][0] + u, [q["t"] for q in ks], [q[k][i] for q in ks]) for i in range(3)])
        LOOKS.append((S(n, u), g("pos"), g("target")))
def clear(q):
    for t0, c, a in LOOKS:
        d = t0 - q[0]; p = np.array(q[1:4]) + np.array(q[4:7]) * d - np.array([0, 16 * d * d, 0]) - c
        f = a - c; D = np.linalg.norm(f); f = f / D; dep = p @ f
        if -.5 < dep < D + 1 and np.linalg.norm(p - f * dep) < max(1.2, dep * .62): return False
    return True
for b in BITS:
    if b["kind"] == "shard" and b["list"][0][0] < T + .1:
        b["list"] = [q for q in b["list"] if clear(q)]

SHAKES += [{"t": VT["kick"][0] + .13, "amp": .05, "len": .55, "freq": 13}, {"t": V(c0, "fly"), "amp": .035, "len": .6, "freq": 11}, {"t": V(c0, "smash") + .02, "amp": .055, "len": .8, "freq": 12}, {"t": V(c0, "inside") + .02, "amp": .06, "len": .8, "freq": 13}, {"t": V(BONK, "after"), "amp": .03, "len": .35, "freq": 10},
           {"t": VT["truck"][0] + .80, "amp": .02, "len": .5, "freq": 12}]
for n, a, b, sm, sh in (("truck", .45, 1.15, 18, .010), ("dive", 0, .58, 10, .011), ("kick", 0, .13, 10, .010), ("fly", 0, 1.15, 7, .009), ("smash", 0, .9, 7, .009), ("inside", 0, .8, 7, .009)):
    BLURS.append({"start": round(VT[n][0] + a, 4), "end": round(VT[n][0] + b, 4), "samples": sm, "shutter": sh})

MOVES.sort(key=lambda m: m["t"])
script = {
    "size": [1920, 1080], "fps": 60, "duration": END, "captions": False, "lighting": "skit", "mainCharacter": "hero", "autoFrame": False, "transitions": False, "ease": "quad", "propSpecular": 0, "talkFace": False, "charFlat": .52, "shadowBox": 46,
    "environment": {"ground": "#9AA08C", "groundY": -1.5, "skyImage": "/assets/backgrounds/sky_day.jpg", "sky": ["#4E93E0", "#DCEBF7"]},
    "lightingOverrides": {"fog": [150, 460], "key": 2.05, "keyDir": [-.45, -1, -.6], "ambient": .72, "vignette": 1.0, "bloom": {"threshold": .82, "weight": .28}, "glow": .22, "shadowDarkness": .26, "grain": 2, "dof": None},
    "timeMap": MAP, "characters": CHARS, "dialogue": [], "actions": ACTIONS, "moves": MOVES, "shots": SHOTS, "props": PROPS, "lights": LIGHTS, "bits": BITS, "shakes": SHAKES, "blurs": BLURS,
}
if __name__ == "__main__":
    json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
    json.dump({"duration": END, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
    if not os.path.exists(os.path.join(HERE, "build", "voice.wav")):
        w = wave.open(os.path.join(HERE, "build", "voice.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b"\0\0" * int(44100 * END)); w.close()
    print(f"{len(SHOTS)} shots, {END:.2f} s, {len(PROPS)} props, bits {sum(len(b['list']) for b in BITS)}; hero root at the kick {H0.round(2)}")
    print(" ".join(f"{n}@{a:.2f}" for n, (a, b, _) in VT.items()))
