"""The Boy With 41 Monsters In His Scarf: the first minute (16:9). Writes script.json.
.venv/bin/python shorts/scarf-tamer/build_script.py   then scripts/tts.py (cached) and scripts/render-parallel.sh"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "tools")]
from grip import grip, PIVOT  # noqa
from scipy.spatial.transform import Rotation as Rot  # noqa
from lines import dialogue  # noqa
from characters.medieval import look  # noqa
from sets.medieval.kingdom import ground, town  # noqa

PI = math.pi
M = "/assets/medieval/"
PROPS, ACTIONS, MOVES, SHOTS, CHARS, LIGHTS = [], [], [], [], {}, []


def yaw(a, b):
    return round(math.atan2(b[0] - a[0], b[-1] - a[-1]), 4)


def model(path, pos=(0, 0, 0), **k):
    PROPS.append({"model": M + path + ".glb", "size": [1, 1, 1], "pos": [round(float(v), 3) for v in pos], "noContact": True, "noCollide": True, **k})


def act(c, a, b, anim=None, **k):
    d = {"char": c, "start": round(a, 3), "end": round(b, 3), **k}
    if anim:
        d["anim"] = anim
    ACTIONS.append(d)


def hold(c, a, b, fade=.15, **pose):
    """one pose held from a to b"""
    act(c, a, b, "keys", keys=[{"t": 0, **pose}], fadeIn=pose.pop("fi", fade), fadeOut=fade)


def keys(c, a, b, *ks, fade=.12, **k):
    """ks: (time, {pose}) in video time"""
    act(c, a, b, "keys", keys=[{"t": round(t - a, 3), **p} for t, p in ks], fadeIn=fade, fadeOut=fade, **k)


def at(c, t, pos, y=0.0, ease="step"):
    MOVES.append({"char": c, "t": round(t, 3), "pos": [round(float(v), 3) for v in pos], "yaw": round(y, 4), "ease": ease, "faceDir": False})


OFF = (0, -60, 0)


def char(name, as_=None, extras=(), skip=(), **kw):
    """put a character of characters/medieval.py on stage, parked out of sight"""
    L = look(name)
    ex = L.pop("extra", {})
    acc = L["accessories"] + [{**ex[e]} for e in ex if e not in skip] + list(extras)
    CHARS[as_ or name] = {**L, "position": list(OFF), "rotationY": 0, "accessories": acc, **kw}
    return CHARS[as_ or name]


def hand(joint, pose, along=1.42):
    """where the fist is (character studs) in a pose"""
    s, k = (1, "lArm") if joint == "lsh" else (-1, "rArm")
    J = Rot.from_euler("z", s * pose.get(k + "R", 0)) * Rot.from_euler("x", -pose.get(k + "P", 0)) * Rot.from_euler("y", -s * pose.get(k + "T", 0))
    o = [pose.get(k + a, 0) for a in "XYZ"]
    return [PIVOT[joint][i] + o[i] + float(v) for i, v in enumerate(J.apply([0, -along, 0]))]


def held(path, joint, pose, off=(0, 0, 0), rot=(0, 0, 0), show=None, **k):
    h = hand(joint, pose)
    d = {"file": M + path + ".glb", "joint": joint, **grip(joint, pose, [h[i] + off[i] for i in range(3)], rot), **k}
    if show:
        d["show"] = show
    return d


def shot(t, pos, target, fov, light, focus="rook", to=None, aim=None, tofov=None, how=None, **k):
    s = {"start": round(t, 3), "type": "medium", "move": "static", "focus": focus, "pos": list(pos), "target": list(target), "fov": fov, "follow": False, "noHide": True, "light": LT[light], "handheld": .22}
    if to:
        s["endPos"] = list(to)
    if aim:
        s["endTarget"] = list(aim)
    if tofov:
        s["endFov"] = tofov
    if how:
        s.update({"in": "whip", "whipLen": .2, "whipEase": "inOutBack", "whipDir": how})
    s.update(k)
    SHOTS.append(s)


# ------------------------------------------------------------ light of every place
COOL = {"ambientSky": "#A9B4DA", "ambientGround": "#7A6450"}
LT = {
    "yard": {"ambient": .72, "ambientSky": "#CFE2FF", "ambientGround": "#8A8060", "keyDir": [-.45, -.72, -.5], "key": 2.1, "keyColor": "#FFE6BC", "fill": .35, "fillColor": "#FFFFFF", "rimDir": [.4, -.3, .8], "rim": .35, "exposure": 1.04, "glow": .22},
    "day": {"ambient": .75, "ambientSky": "#CFE2FF", "ambientGround": "#8A8060", "keyDir": [-.45, -.72, -.5], "key": 2.3, "keyColor": "#FFE6BC", "fill": .35, "fillColor": "#FFFFFF", "rimDir": [.4, -.3, .8], "rim": .35, "exposure": 1.06, "glow": .5},
    "hall": {"ambient": .50, **COOL, "keyDir": [-.62, -.72, .16], "key": 2.1, "keyColor": "#FFD9A0", "fill": .32, "fillColor": "#FFE9CC", "rimDir": [.5, -.4, -.7], "rim": .5, "exposure": 1.2, "glow": .5},
    "crystal": {"ambient": .42, "ambientSky": "#9CB8F0", "ambientGround": "#5A5A78", "keyDir": [-.62, -.72, .16], "key": 1.3, "keyColor": "#FFD9A0", "fill": .22, "fillColor": "#CFE4FF", "rimDir": [0, -.3, 1], "rim": .9, "exposure": 1.2, "glow": .7},
    "dungeon": {"ambient": .55, "ambientSky": "#8E9BD0", "ambientGround": "#5A4A44", "keyDir": [.1, -.6, .8], "key": 1.3, "keyColor": "#9DB8FF", "fill": .28, "fillColor": "#FFD2A0", "rimDir": [.3, -.4, .8], "rim": .5, "exposure": 1.08, "glow": .5},
    "sick": {"ambient": .62, "ambientSky": "#E0D6C4", "ambientGround": "#80664C", "keyDir": [.3, -.6, .75], "key": 2.0, "keyColor": "#FFE0B0", "fill": .42, "fillColor": "#FFF0DA", "rimDir": [-.3, -.4, .8], "rim": .5, "exposure": 1.1, "glow": .5},
    "night": {"ambient": .55, "ambientSky": "#6C88E0", "ambientGround": "#2B2F5A", "keyDir": [-.3, -.7, .5], "key": .8, "keyColor": "#9FC0FF", "fill": .25, "fillColor": "#BFD4FF", "rimDir": [.2, -.4, .8], "rim": .9, "exposure": 1.1, "glow": .4},
    "dusk": {"ambient": .74, "ambientSky": "#B08AC8", "ambientGround": "#6A4A4A", "keyDir": [-.7, -.35, -.45], "key": 1.7, "keyColor": "#FF9A5A", "fill": .25, "fillColor": "#FFC9A0", "rimDir": [.5, -.3, .8], "rim": .7, "exposure": 1.25, "glow": .5},
}

# ------------------------------------------------------------ the beats (s)
T_CELL = 1.98          # the cell door
T_SLAM = 2.62
T_ANY, T_SIZE = 3.50, 4.05
T_GUY, T_POT = 4.90, 6.02
T_HALL = 7.45
T_ROOK = 9.95
T_BOOTS, T_BOOT = 11.78, 12.84
T_BAG, T_BURG = 14.06, 15.10
T_POCK, T_SLEEV, T_EAR = 16.70, 17.82, 18.82
T_ONE = 19.93
T_SWEAT, T_TICKLE = 21.68, 22.62
T_ACHOO, T_STARE = 23.36, 24.62
T_JUST, T_NO = 25.68, 27.38
T_BLESS, T_POINT = 28.34, 29.52
T_OK = 30.58
T_CARD, T_CARD1 = 32.14, 34.96
T_FLY = 36.12
T_WALK, T_HAND = 37.95, 39.98
T_CLASS, T_TURN = 41.84, 43.24
T_WAR, T_TIP = 44.94, 46.42
T_MAGE, T_BROW = 47.52, 48.46
T_HEAL = 49.72
T_SUM = 52.34
T_ASS, T_NOB = 54.40, 56.18
END = 59.63

# ------------------------------------------------------------ sets
OUTSIDE = [[-1, T_CELL], [T_CARD1 - .25, T_WALK + .25], [T_ASS - .25, 99]]
HALL = [[T_HALL - .25, T_CARD1 + .25], [T_WALK - .25, T_WAR + .25]]
DUNG = [[T_CELL - .05, T_HALL + .25]]
YARD = [[T_WAR - .25, T_HEAL + .25]]
SICK = [[T_HEAL - .25, T_SUM + .25]]
NIGHT = [[T_SUM - .25, T_ASS + .25]]
CASTLE = (0, 19.4, -70)
model("town/terrain", show=OUTSIDE)
model("town/castle", CASTLE, show=OUTSIDE)
for k, v in town().items():
    if v:
        model("town/" + k, show=OUTSIDE, instances=v)
model("town/cloud", show=OUTSIDE[1:2], instances=[[x, y, z, r, s] for x, y, z, r, s in ((-190, 150, -330, .2, 1.5), (60, 190, -420, 2.1, 1.9), (230, 130, -300, .7, 1.4), (-330, 175, -260, 1.4, 1.7), (-60, 215, -480, 0, 2.2), (150, 165, -200, 2.6, 1.0))])
model("sets/hall", show=HALL)
model("sets/hall_beams", show=HALL)
CZ = -31
model("props/crystal_altar", (0, 0, CZ), scale=1.5, show=HALL)
model("props/crystal_egg", (0, 9.6, CZ), scale=1.5, show=HALL, keys=[{"t": T_HALL, "pos": [0, 9.6, CZ], "rotY": 0}, {"t": T_WAR, "pos": [0, 9.6, CZ], "rotY": 9, "ease": "linear"}])
for z in (-5, 15):
    model("props/chandelier", (0, 19, z), show=HALL)
model("sets/dungeon", show=DUNG)
model("props/torch", (8.72, 6.6, 11), rotY=-PI / 2, show=DUNG)
model("sets/yard", show=YARD)
model("sets/infirmary", show=SICK)
model("sets/circle", show=NIGHT)

# lamps
LIGHTS += [
    {"pos": [0, 11, -24.5], "color": "#4FB4FF", "intensity": 1.5, "range": 26, "show": HALL, "keys": [[T_HALL, 1.5], [T_CLASS - .7, 1.5], [T_CLASS, 3.6], [T_CLASS + .7, 1.9], [T_WAR, 1.9]]},
    {"pos": [0, 16, -5], "color": "#FFC27A", "intensity": .8, "range": 40, "show": HALL},
    {"pos": [0, 16, 15], "color": "#FFC27A", "intensity": .8, "range": 40, "show": HALL},
    {"pos": [7.2, 8.4, 11], "color": "#FFB27A", "intensity": 1.3, "range": 30, "flicker": .16, "show": DUNG},
    {"pos": [-4, 7, 9.5], "color": "#FFC090", "intensity": .6, "range": 22, "show": DUNG},
    {"pos": [4, 4, -4.5], "color": "#FF8A2A", "intensity": 0, "range": 22, "flicker": .2, "show": YARD, "keys": [[T_WAR, 0], [T_MAGE + .46, 0], [T_MAGE + .54, 4], [T_BROW + .2, 2.6], [T_HEAL, 1.8]]},
    {"pos": [0, 2.5, 0], "color": "#4FDCFF", "intensity": 1.8, "range": 20, "show": NIGHT, "keys": [[T_SUM, .5], [T_SUM + .35, .6], [T_SUM + .7, 2.2], [T_ASS, 1.8]]},
    {"pos": [0, 7, 3], "color": "#FFD9A0", "intensity": .7, "range": 24, "show": SICK},
]

# ------------------------------------------------------------ the cast
HP = {"rArmP": .78, "rArmR": .10}                                      # halberd at rest: butt on the floor
HQ = {"rArmP": 1.18, "rArmR": -.10, "lArmP": 1.30, "lArmR": -.42}      # halberd levelled
def halberd(rest, level):
    h = hand("rsh", HP)
    return [held("props/halberd", "rsh", HP, off=(0, 3.50 - h[1], .0), rot=(0, -90, 0), show=rest),
            held("props/halberd", "rsh", HQ, off=(.0, .0, -.35), rot=(90, 0, -90), show=level)]


POINTING = [[T_POINT - .02, T_CARD1 + .3]]
RESTING = [[-1, T_POINT - .02], [T_CARD1 + .3, 99]]
SNEEZE = {"about": [0, .85, 0], "keys": [[T_TICKLE, 1, 1, 1], [T_TICKLE + .35, 1.05, 1.06, 1.06], [T_TICKLE + .45, 1.03, 1.02, 1.03], [T_ACHOO - .03, 1.13, 1.14, 1.16], [T_ACHOO + .08, .93, .90, .97], [T_ACHOO + .24, 1.05, 1.05, 1.07], [T_ACHOO + .42, 1, 1, 1]]}
rook = char("rook", skip=("scarf",))
scarf = look("rook")["extra"]["scarf"]
rook["accessories"] += [
    {**scarf, "pulse": SNEEZE, "wind": {"amp": .035, "rate": .6, "from": -.1, "len": 1.7, "bulge": [
        {"t": [10.62, 11.72], "a": [-2.4, .9], "y": [.75, .9], "r": .30, "amp": .20},
        {"t": [20.35, 21.66], "a": [1.5, -1.2], "y": [.7, .95], "r": .32, "amp": .24},
        {"t": [T_TICKLE, T_ACHOO], "a": [.25, .1], "y": [.8, .9], "r": .34, "amp": .16}]}},
    {"file": M + "props/eye_slit.glb", "joint": "root", "at": [0, .90, .93], "scale": .95, "show": [[T_BLESS + .16, T_BLESS + .62], [T_BLESS + .74, T_POINT + .52]]},
    # out on the hill nobody looks: Pudding on his head, a Steve on his shoulder
    {"file": M + "props/pudding.glb", "joint": "neck", "at": [0, 1.12, .02], "scale": .60, "show": [[T_CARD1 - .2, T_FLY + .3]], "pulse": {"about": [0, 1.12, 0], "keys": [[T_CARD1 - .2 + .22 * i, 1 + .045 * (-1) ** i, 1 - .07 * (-1) ** i, 1 + .045 * (-1) ** i] for i in range(9)]}},
    {"file": M + "props/steve.glb", "joint": "root", "at": [1.42, .98, .02], "scale": .62, "show": [[T_CARD1 - .2, T_FLY + .3]], "pulse": {"about": [1.42, .98, 0], "keys": [[T_CARD1 - .1 + .22 * i, 1 - .03 * (-1) ** i, 1 + .06 * (-1) ** i, 1 - .03 * (-1) ** i] for i in range(9)]}},
]
char("king")
g1 = char("guard", extras=halberd([[99, 100]], POINTING))
char("guard2", extras=halberd([[99, 100]], POINTING))
char("guard3", extras=halberd([[T_HALL - .3, T_SLEEV], [T_ONE, T_POINT - .02]], POINTING))
char("guard4", extras=halberd([[T_HALL - .3, T_EAR], [T_ONE, T_POINT - .02]], POINTING))
GB = {"rArmP": 1.75, "rArmR": .62}                # the boot, held up by its heel
g1["accessories"].append(held("props/boot", "rsh", GB, off=(0, .55, .22), rot=(180, 0, 0), show=[T_BOOT - .05, T_BAG]))
BG = {"rArmP": 1.45, "rArmR": .10}
BC = (20.975, -14.6, 21.2)
g1["accessories"].append(held("props/burger", "rsh", BG, off=(-BC[0] * 1.05, .30 - BC[1] * 1.05, .18 - BC[2] * 1.05), show=[T_BURG - .05, T_POCK], scale=1.05))
g1["accessories"].append({"file": M + "props/drips.glb", "joint": "neck", "at": [0, 0, 0], "show": [T_ACHOO + .10, T_OK]})
char("farmer")
char("prisoner")
char("girl")
char("priest")
SW = {"rArmP": 1.22, "rArmR": -.50, "lArmP": 1.22, "lArmR": -.50}
war = char("warrior", extras=[held("props/greatsword", "rsh", SW, off=(.55, .12, .22), show=[T_WAR - .3, T_MAGE]), {"file": M + "props/bandage.glb", "joint": "neck", "at": [0, 0, 0], "show": [T_HEAL - .25, T_SUM + .3]},
                              {"file": M + "props/armband.glb", "joint": "lsh", "at": [0, 0, 0], "show": [T_HEAL - .25, T_SUM + .3]}])
mg = char("mage", skip=("brows", "hat"))
mx = look("mage")["extra"]
mg["accessories"] += [{**mx["brows"], "show": [-1, T_BROW]}, {**mx["hat"], "show": [-1, T_HEAL - .22]}, {"file": M + "props/bandage.glb", "joint": "neck", "at": [0, 0, 0], "show": [T_HEAL - .25, T_SUM + .3]},
                      {"file": M + "props/armband.glb", "joint": "rsh", "at": [0, 0, 0], "show": [T_HEAL - .25, T_SUM + .3]}]
char("healer")
ST = {"rArmP": 1.0, "rArmR": .30}
char("summoner", extras=[held("props/staff", "rsh", ST, off=(0, 3.45 - hand("rsh", ST)[1], .05), show=[T_SUM - .3, T_ASS + .3])])
char("woman")
char("baker")

# ------------------------------------------------------------ 1. the rule: a tiny monster on the street, then the cell
GY = .24                                 # top of the cobbles
model("town/notice", (-3.9, GY - .1, 96.5), rotY=.28, show=OUTSIDE[:1])
model("town/stall_red", (7.4, GY - .1, 88), rotY=-PI / 2, show=OUTSIDE[:1])
model("town/lantern_post", (7.3, GY - .1, 97), rotY=PI, show=OUTSIDE[:1])
hop, k = [], [(-.6, 92.0), (-.1, 93.3), (.3, 94.6), (.55, 95.9), (.7, 97.1)]
for i in range(4):
    a, b, t0 = k[i], k[i + 1], -.28 + .40 * i
    y_ = yaw(a, b)
    hop += [{"t": t0, "pos": [a[0], GY, a[1]], "rotY": y_, "ease": "linear"}, {"t": t0 + .17, "pos": [(a[0] + b[0]) / 2, GY + .85, (a[1] + b[1]) / 2], "rotY": y_, "ease": "out"}, {"t": t0 + .33, "pos": [b[0], GY, b[1]], "rotY": y_, "ease": "in"}]
hop += [{"t": 1.36, "pos": [.7, GY, 97.1], "rotY": .0, "ease": "quad"}]
PROPS_CR = len(PROPS)
model("props/critter_free", (-.6, GY, 92), show=[[-1, T_CELL]], keys=hop)
for c, x, yw in (("guard", -2.1, .95), ("guard2", 3.5, -.95)):        # halberds come down in front of it
    at(c, -1, (x, GY, 93.4), yw)
hold("guard", -1, T_CELL, 0, **HP)
hold("guard2", -1, T_CELL, 0, **HP)
for s, x, a0, a1 in ((1, -2.6, .05, -1.22), (-1, 4.0, -.05, 1.22)):
    model("props/halberd", (x, GY + 3.25, 98.4 + .25 * s), rotZ=a0, rotY=0, show=[[1.18, T_CELL]], keys=[{"t": 1.18, "pos": [x, GY + 6.3, 98.4 + .25 * s], "rotZ": a0}, {"t": 1.42, "pos": [x + .9 * s, GY + 1.9 + .28 * (s < 0), 98.4 + .25 * s], "rotZ": a1, "ease": "in"}])
shot(0, (1.9, 1.15, 102.6), (.0, 3.1, 95.5), 52, "day", focus=[0, 2, 96], to=(1.5, 1.05, 101.7), aim=(.1, 2.75, 95.5))
# the cell
at("farmer", T_CELL - .02, (.1, 0, 1.2), 0)
keys("farmer", T_CELL - .02, T_ANY, (T_CELL, {"lArmP": 1.15, "rArmP": 1.15, "lArmR": -.42, "rArmR": -.42, "headPitch": .1}), (T_SLAM, {"headPitch": .05}), (T_SLAM + .12, {"lean": -.12, "headPitch": -.12, "lArmP": 1.35, "rArmP": 1.35}), (T_ANY, {"lean": .05, "headPitch": .05}), fade=.01)
act("farmer", T_CELL - .02, T_SLAM, face="nervous")
act("farmer", T_SLAM, T_ANY, face="panic")
h0 = hand("rsh", {"rArmP": 1.15, "rArmR": -.42})
model("props/critter_free", (.1, h0[1] - .42, 1.2 + h0[2] + .22), show=[[T_CELL - .02, T_ANY]], scale=.9, keys=[{"t": T_SLAM, "pos": [.1, h0[1] - .42, 1.2 + h0[2] + .22]}, {"t": T_SLAM + .12, "pos": [.1, h0[1] - .05, 1.2 + h0[2] - .1], "ease": "out"}, {"t": T_ANY, "pos": [.1, h0[1] - .25, 1.2 + h0[2] + .1]}])
model("props/cell_door", (-1.95, 0, 6), rotY=-1.75, show=DUNG, keys=[{"t": T_CELL + .05, "pos": [-1.95, 0, 6], "rotY": -1.75}, {"t": T_SLAM, "rotY": .0, "ease": "in"}, {"t": T_SLAM + .07, "rotY": -.055, "ease": "out"}, {"t": T_SLAM + .15, "rotY": 0, "ease": "in"}])
shot(T_CELL, (.9, 5.7, 12.6), (.0, 3.5, 2), 46, "dungeon", focus="farmer", to=(.5, 5.6, 11.2), aim=(.05, 3.6, 2))

# ------------------------------------------------------------ 2. any monster, any size; the potato
model("props/critter", (3.2, 0, .6), rotY=.15, show=[[T_ANY - .01, T_GUY]], keys=[{"t": 4.30, "pos": [3.2, 0, .6], "rotY": .15}, {"t": 4.42, "pos": [3.2, .35, .6], "ease": "out"}, {"t": 4.54, "pos": [3.2, 0, .6], "ease": "in"}])
BP, BS = (-3.1, 0, -3.1), .80                      # the whole animal, chin on its paws
model("props/beast_body", BP, rotY=.20, scale=BS, show=[[T_ANY - .01, T_GUY]])
BK = [{"t": T_ANY, "pos": list(BP), "rotY": .20, "rotX": 0}, {"t": 4.02, "pos": [BP[0], .05, BP[2]], "rotY": .20, "rotX": 0}, {"t": 4.34, "pos": [BP[0], .42, BP[2]], "rotY": .34, "rotX": -.05, "ease": "quad"}, {"t": 4.62, "pos": [BP[0], .30, BP[2]], "rotY": .34, "rotX": .02, "ease": "quad"}, {"t": 5.0, "pos": [BP[0], .24, BP[2]], "rotY": .32, "rotX": .03}]
model("props/beast_head", BP, scale=BS, show=[[T_ANY - .01, 4.40], [4.50, T_GUY]], keys=BK)
model("props/beast_shut", BP, scale=BS, show=[[4.40, 4.50]], keys=BK)
shot(T_ANY, (3.9, 1.15, 4.6), (3.45, .78, .6), 36, "dungeon", focus=[3.2, 1, .6], to=(3.6, 2.5, 5.6), aim=(-.45, 2.35, -1.6), tofov=57, moveT=[T_SIZE - .16, T_SIZE + .30], moveEase="inOutBack")
PRZ = (-1.9, 0, -5.2)
at("prisoner", T_GUY - .01, PRZ, .25)
hold("prisoner", T_GUY - .01, T_HALL + .3, .01, rootY=-1, lLegP=PI / 2, rLegP=PI / 2, lArmP=.55, rArmP=.55, lArmR=.1, rArmR=.1, headPitch=.06)
keys("prisoner", T_GUY + .55, T_HALL + .3, (T_GUY + .55, {"rootY": -1, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": .55, "rArmP": .55, "headYaw": 0}), (T_GUY + .95, {"headYaw": .95, "headPitch": .22, "headRoll": .06}), fade=.05)
act("prisoner", T_GUY - .01, T_HALL + .3, face="unamused")
model("props/potato", (1.15, 0, -4.1), rotY=-.35, show=[[T_GUY - .01, T_HALL + .25]], keys=[{"t": T_POT + .42, "pos": [1.15, 0, -4.1], "rotY": -.35}, {"t": T_POT + .62, "rotY": .32, "ease": "quad"}, {"t": T_POT + 1.0, "rotY": .32}, {"t": T_POT + 1.16, "rotY": .05, "ease": "quad"}])
shot(T_GUY, (.9, 2.7, 2.2), (-.5, 1.75, -4.9), 46, "dungeon", focus="prisoner", to=(.8, 2.5, 1.5), aim=(-.35, 1.65, -4.9))
shot(T_POT, (1.5, 1.05, -.9), (1.15, .88, -4.1), 30, "dungeon", focus=[1.15, 1, -4], to=(1.35, .98, -1.7), aim=(1.15, .9, -4.1))

# ------------------------------------------------------------ 3. searched in front of the king
RK = (0, .1, -3)
DAIS = 1.83
KG = (0, DAIS, -14.9)
at("rook", T_HALL - .25, RK, PI)
at("king", T_HALL - .25, KG, 0)
SP = {"guard": (2.25, 0, -1.75), "guard2": (-2.25, 0, -1.75), "guard3": (6.2, 0, -5.2), "guard4": (-6.2, 0, -5.2)}
for c in SP:
    at(c, T_HALL - .25, SP[c], yaw(SP[c], RK) if c in ("guard", "guard2") else (-PI / 2 if SP[c][0] > 0 else PI / 2))
    act(c, -1, 99, face="flat_frown") if c != "guard" else None
CHARS["guard"].update(face="flat", talkFace="/assets/faces/talk.png")
for c in ("guard3", "guard4"):
    hold(c, T_HALL - .3, T_POINT, .05, **HP)
TPOSE = {"lArmR": 1.42, "rArmR": 1.42}
hold("rook", T_HALL - .25, T_BOOTS + .1, .01, **TPOSE)
hold("rook", T_POCK - .1, T_EAR, .01, **TPOSE)
def pat(c, a, b, s=1, hi=1.35, lo=.75):
    """hands go up and down the coat"""
    ks, t, i = [], a, 0
    while t < b:
        u = i % 2
        ks.append((t, {"lArmP": hi if u else lo, "rArmP": lo if u else hi, "lArmR": -.15, "rArmR": -.15, "headPitch": .12 + .1 * u, "lean": .07, "twist": .12 * (1 if u else -1)}))
        t += .24
        i += 1
    keys(c, a, b, *ks, fade=.1)
pat("guard", T_HALL - .2, T_BOOTS)
pat("guard2", T_HALL - .1, T_BOOTS + .2)
pat("guard", T_POCK - .1, T_SLEEV + .1, hi=1.0, lo=.5)
pat("guard2", T_POCK, T_SLEEV + .2, hi=1.0, lo=.5)
shot(T_HALL, (3.4, 6.4, 10.6), (-.3, 5.0, -14), 50, "hall", focus="king", to=(2.5, 5.7, 8.0), aim=(-.2, 5.0, -14), how="left")
shot(T_ROOK, (-1.1, 4.45, -9.2), (0, 3.75, -3), 46, "hall", to=(-.75, 4.3, -7.9), aim=(0, 3.85, -3))
act("rook", T_ROOK, 10.9, face="neutral")
act("rook", 10.9, T_BOOTS + .2, face="flat_sweat")
keys("rook", 10.62, T_BOOTS + .1, (10.62, TPOSE), (10.95, {"headYaw": .28, "headPitch": .16}), (11.25, {"headYaw": -.05, "headPitch": .0}), (11.5, {"headYaw": .0}), fade=.08)
# the king shouts
keys("king", T_BOOTS - .1, T_BOOT + .1, (T_BOOTS - .1, {"rArmP": .6}), (T_BOOTS + .18, {"rArmP": 1.28, "rArmR": -.08, "lean": .10, "headPitch": .05, "lArmP": .2, "lArmR": .5}), (T_BOOTS + .45, {"rArmP": 1.16}), (T_BOOTS + .7, {"rArmP": 1.28}), fade=.08)
act("king", T_HALL, T_JUST, face="angry")
shot(T_BOOTS, (1.5, 3.9, -9.0), (.1, 5.35, -14.9), 42, "hall", focus="king", to=(1.15, 4.1, -9.7), aim=(.05, 5.5, -14.9))
keys("guard", T_BOOT - .05, T_BAG + .05, (T_BOOT - .05, GB), (T_BOOT + .2, {"rArmP": 1.85}), (T_BOOT + .30, {"rArmP": 1.66}), (T_BOOT + .40, {"rArmP": 1.85}), (T_BOOT + .5, {"rArmP": 1.66}), (T_BOOT + .62, {**GB, "headYaw": -.35, "headPitch": .1}), (T_BOOT + .9, {"headYaw": .2, "headPitch": 0}), fade=.01)
at("guard", T_BOOT - .06, (1.9, 0, -3.0), PI - .15)
at("guard2", T_BOOT - .06, (-3.4, 0, -2.0), PI - .5)
at("rook", T_BOOT - .06, (-1.0, .1, -1.4), PI)
GH = [1.9 + 1.5, 0, 0]
shot(T_BOOT, (1.3, 4.3, -9.6), (2.75, 3.95, -3.0), 42, "hall", focus="guard", to=(1.5, 4.3, -9.0), aim=(2.75, 4.0, -3.0))
# straw (and one small bone) falls out of the boot
hb = hand("rsh", GB)
cs, sn = math.cos(PI - .15), math.sin(PI - .15)
BX, BZ = 1.9 + cs * hb[0] + sn * (hb[2] + .2), -3.0 - sn * hb[0] + cs * (hb[2] + .2)
rng = random.Random(3)
for i in range(13):
    t = T_BOOT + .24 + rng.uniform(0, .5)
    PROPS.append({"size": [rng.uniform(.25, .5), .03, .05], "pos": [round(BX + rng.uniform(-.22, .22), 3), round(hb[1] - 1.25, 3), round(BZ + rng.uniform(-.22, .22), 3)], "color": "#E2BE55", "rotY": rng.uniform(0, 3), "show": [t, T_BAG], "fall": {"t": t, "g": 14, "spin": rng.uniform(-6, 6)}, "noContact": True, "noCollide": True})
keys("king", T_BAG - .1, T_BURG + .1, (T_BAG - .1, {"lArmP": .3}), (T_BAG + .16, {"lArmP": 2.5, "lArmR": .1, "rArmP": 2.5, "rArmR": .1, "lean": -.05}), (T_BAG + .36, {"lArmP": 1.3, "rArmP": 1.3, "lArmR": .15, "rArmR": .15, "lean": .16, "headPitch": .1}), (T_BAG + .56, {"lArmP": 1.5, "rArmP": 1.5}), fade=.06)
shot(T_BAG, (-.9, 5.4, -10.4), (0, 6.25, -14.9), 36, "hall", focus="king", to=(-.65, 5.5, -11.0), aim=(0, 6.3, -14.9))
keys("guard", T_BURG - .05, T_POCK + .02, (T_BURG - .05, BG), (T_BURG + .25, {**BG, "headPitch": .30, "headYaw": -.10}), (T_BURG + .62, {"headPitch": -.02, "headYaw": .05}), (T_BURG + .95, {"headPitch": .32, "headYaw": -.12, "lean": .06}), (T_BURG + 1.25, {"headPitch": .36, "lean": .10}), fade=.01)
act("guard", T_BURG + 1.20, T_POCK, face="cat")
shot(T_BURG, (1.5, 4.5, -8.6), (2.45, 3.95, -3.0), 38, "hall", focus="guard", to=(1.7, 4.45, -7.9), aim=(2.45, 3.95, -3.0))
# pockets, sleeves, ears
at("rook", T_POCK - .05, RK, PI)
for c in ("guard", "guard2"):
    at(c, T_POCK - .04, SP[c], yaw(SP[c], RK))
shot(T_POCK, (.9, 3.0, -8.2), (0, 2.75, -3), 38, "hall", to=(.65, 2.95, -7.6), aim=(0, 2.75, -3))
at("guard", T_SLEEV - .01, (-4.4, 0, 3), PI)
at("guard2", T_SLEEV - .01, (-9, 0, 6), PI)
at("guard3", T_SLEEV - .01, (4.75, 0, -3.1), -PI / 2)
keys("guard3", T_SLEEV - .05, T_EAR, (T_SLEEV - .05, {"lean": .28, "headPitch": -.05, "lArmP": .9, "rArmP": .9, "rootY": -.25, "lArmR": -.2, "rArmR": -.2}), (T_SLEEV + .35, {"lean": .40, "headRoll": .25, "rootY": -.30}), (T_SLEEV + .7, {"lean": .42, "headRoll": -.22}), (T_EAR, {"headRoll": 0}), fade=.01)
act("guard3", T_SLEEV - .05, T_EAR, face="confused")
act("rook", T_SLEEV, T_EAR, face="unamused")
shot(T_SLEEV, (2.1, 4.0, -8.3), (2.35, 3.85, -3), 36, "hall", to=(2.3, 4.0, -7.7), aim=(2.5, 3.85, -3))
at("guard3", T_EAR - .01, SP["guard3"], -PI / 2)
at("guard4", T_EAR - .01, (-2.62, .05, -3.2), PI / 2)
keys("guard4", T_EAR - .05, T_ONE, (T_EAR - .05, {"lean": .12, "headYaw": 0, "rArmP": -.3, "lArmP": -.3}), (T_EAR + .28, {"lean": .30, "headRoll": .15}), (T_EAR + .6, {"lean": .33, "headRoll": -.18}), (T_ONE, {"headRoll": 0}), fade=.01)
act("guard4", T_EAR - .05, T_ONE, face="ooh")
act("rook", T_EAR, T_ONE, face="flat_sweat")
shot(T_EAR, (-.35, 4.9, -7.9), (-.75, 4.6, -3.1), 32, "hall", to=(-.5, 4.85, -7.3), aim=(-.75, 4.6, -3.1))

# ------------------------------------------------------------ 4. the scarf
WATCH = {"guard": (3.1, 0, -2.2), "guard2": (-3.1, 0, -2.2), "guard3": SP["guard3"], "guard4": SP["guard4"]}
for c, p in WATCH.items():
    at(c, T_ONE - .01, p, yaw(p, KG) if c in ("guard", "guard2") else (-PI / 2 if p[0] > 0 else PI / 2))
shot(T_ONE, (-.5, 4.4, -8.0), (0, 4.0, -3), 40, "hall", to=(-.15, 4.05, -5.75), aim=(0, 3.85, -3), tofov=30)
act("rook", T_ONE, T_SWEAT, face="flat_sweat")
keys("rook", 20.9, T_TICKLE, (20.9, {"headPitch": 0}), (21.2, {"headPitch": .22}), (21.5, {"headPitch": .0}), (21.95, {"headYaw": .32}), (22.35, {"headYaw": -.3}), (T_TICKLE, {"headYaw": 0}), fade=.1)
act("rook", T_SWEAT, T_TICKLE, face="nervous")
shot(T_SWEAT, (.55, 4.75, -6.3), (0, 4.5, -3), 30, "hall", to=(.35, 4.7, -5.8), aim=(0, 4.5, -3))
act("rook", T_TICKLE, T_ACHOO, face="panic")
keys("rook", T_TICKLE, T_ACHOO + .6, (T_TICKLE, {"lArmP": .2, "rArmP": .2}), (T_TICKLE + .3, {"lArmP": 1.6, "rArmP": 1.6, "lArmR": -.55, "rArmR": -.55, "headPitch": -.1}), (T_ACHOO - .02, {"headPitch": -.28, "lean": -.10, "lArmP": 1.25, "rArmP": 1.25, "lArmR": .5, "rArmR": .5}), (T_ACHOO + .07, {"headPitch": .22, "lean": .22, "lArmP": .1, "rArmP": .1, "lArmR": .7, "rArmR": .7}), (T_ACHOO + .5, {"headPitch": 0, "lean": 0, "lArmR": .12, "rArmR": .12}), fade=.06)
shot(T_TICKLE, (-.35, 4.25, -7.6), (-.2, 4.15, -3), 32, "hall", to=(-.3, 4.2, -7.0), aim=(-.2, 4.2, -3))
PX, PZ = -.60, -3.80
PQ = {"rotY": PI + .18, "rotZ": -.10}
def pk(t, y, sx, sy, dx=0, dz=0, ease="quad", **k):
    return {"t": t, "pos": [PX + dx, y, PZ + dz], "scl": [sx, sy, sx], **PQ, "ease": ease, **k}
model("props/pudding", (PX, 3.55, PZ), rotY=PI + .18, rotZ=-.10, scale=.46, show=[T_TICKLE, T_ACHOO + .62], keys=[
    pk(T_TICKLE, 3.45, .8, .8), pk(T_TICKLE + .24, 4.02, .96, 1.10, ease="out"), pk(T_TICKLE + .36, 3.94, 1.06, .94), pk(T_TICKLE + .46, 3.96, 1, 1),
    pk(T_ACHOO - .06, 4.06, 1.04, 1.34, dz=.10), pk(T_ACHOO + .05, 3.92, 1.26, .62, dz=-.24, ease="in"), pk(T_ACHOO + .20, 3.96, .95, 1.10, dz=-.06, ease="out"), pk(T_ACHOO + .34, 3.95, 1, 1), pk(T_ACHOO + .46, 4.0, .96, 1.06), pk(T_ACHOO + .62, 3.35, .7, .8, ease="in")])
# ACHOO: the puff, all over the guard
at("guard", T_ACHOO - .01, (1.7, 0, -6.1), yaw((1.7, -6.1), (0, -3)) - .0)
at("guard2", T_ACHOO - .01, (-3.3, 0, -3.4), yaw((-3.3, -3.4), (0, -3)))
model("props/puff", (-.40, 3.98, -4.15), rotY=PI - .80, scale=1.0, pop=.13, show=[T_ACHOO, T_ACHOO + .34])
model("props/puff", (.15, 3.95, -4.7), rotY=PI - .80, scale=1.25, pop=.2, show=[T_ACHOO + .07, T_ACHOO + .52])
act("rook", T_ACHOO, T_NO, face="stunned")
act("guard", T_ACHOO - .02, T_ACHOO + .12, face="flat")
act("guard", T_ACHOO + .12, T_OK, face="stunned")
keys("guard", T_ACHOO, T_STARE, (T_ACHOO, {"lean": 0}), (T_ACHOO + .14, {"lean": -.22, "headPitch": -.2, "lArmR": .5, "rArmR": .5}), (T_ACHOO + .5, {"lean": -.03, "headPitch": 0, "lArmR": .15, "rArmR": .15}), fade=.03)
shot(T_ACHOO, (-3.6, 4.6, -8.9), (.6, 3.95, -4.3), 44, "hall", focus=[0, 4, -4], to=(-3.3, 4.55, -8.4), aim=(.6, 4.0, -4.3))
for c in ("guard2", "guard3", "guard4", "king"):
    act(c, T_ACHOO + .1, T_JUST, face="shocked")
for c in ("guard3", "guard4"):
    act(c, T_JUST, T_POINT, face="shocked")
act("guard2", T_JUST, T_POINT, face="shocked")
at("guard", T_STARE, WATCH["guard"], yaw(WATCH["guard"], RK))
at("guard2", T_STARE, WATCH["guard2"], yaw(WATCH["guard2"], RK))
shot(T_STARE, (6.8, 7.8, 5.2), (0, 3.4, -7.4), 50, "hall", focus="rook", to=(6.4, 7.5, 4.6), aim=(0, 3.4, -7.4))
keys("king", T_JUST - .05, T_NO + .05, (T_JUST - .05, {"lean": .0}), (T_JUST + .5, {"lean": .20, "headPitch": -.05, "headRoll": .14, "rArmP": .9, "rArmR": -.3}), (T_JUST + 1.3, {"lean": .24, "headRoll": .2, "rArmP": 1.1}), fade=.05)
act("king", T_JUST, T_POINT, face="confused")
shot(T_JUST, (.9, 5.0, -10.5), (0, 6.05, -14.9), 38, "hall", focus="king", to=(.6, 5.3, -11.4), aim=(0, 6.1, -14.7))
keys("rook", T_NO - .1, T_BLESS + .1, (T_NO - .1, {"headYaw": 0}), (T_NO + .22, {"headYaw": 0}), (T_NO + .34, {"headYaw": .18}), (T_NO + .46, {"headYaw": -.18}), (T_NO + .58, {"headYaw": 0}), fade=.03)
shot(T_NO, (0, 4.5, -7.4), (0, 4.35, -3), 32, "hall", to=(0, 4.5, -7.1), aim=(0, 4.35, -3))
act("rook", T_BLESS, T_POINT, face="neutral")
keys("rook", T_BLESS, T_POINT + .1, (T_BLESS, {"headPitch": 0}), (T_BLESS + .75, {"headPitch": 0}), (T_BLESS + 1.0, {"headPitch": .25}), fade=.05)
shot(T_BLESS, (.3, 4.1, -7.2), (.08, 3.85, -3), 32, "hall", to=(.2, 4.05, -6.7), aim=(.08, 3.72, -3))
# Gary's hand, with a clean handkerchief
HD = lambda z, y=3.42: [.44, y, z]
model("props/golem_hand", HD(-3.0), rotY=PI - .12, scale=.78, show=[T_BLESS + .30, T_POINT + .46], keys=[{"t": T_BLESS + .30, "pos": HD(-2.75, 3.5), "rotY": PI - .12, "rotX": .2}, {"t": T_BLESS + .62, "pos": HD(-3.62), "rotX": 0, "ease": "outBack"}, {"t": T_BLESS + .78, "pos": HD(-3.62, 3.50), "rotX": -.05}, {"t": T_BLESS + .92, "pos": HD(-3.62, 3.40), "rotX": .04}, {"t": T_BLESS + 1.08, "pos": HD(-3.62, 3.46), "rotX": 0}, {"t": T_POINT + .30, "pos": HD(-3.62, 3.46)}, {"t": T_POINT + .44, "pos": HD(-2.7, 3.5), "ease": "inBack"}])
# every halberd in the room
RING = {"guard": (3.0, 0, -6.6), "guard2": (-3.0, 0, -6.6), "guard3": (5.3, 0, -3.2), "guard4": (-5.3, 0, -3.2)}
for c, p in RING.items():
    at(c, T_POINT - .02, p, yaw(p, RK))
    keys(c, T_POINT - .02, T_CARD1 + .3, (T_POINT - .02, {**HQ, "lean": -.05}), (T_POINT + .10, {**HQ, "lean": -.05}), (T_POINT + .26, {**HQ, "lean": .16}), (T_POINT + .5, {**HQ, "lean": .10}), fade=.01)
    act(c, T_POINT, T_CARD1 + .3, face="angry") if c != "guard" else act(c, T_OK, T_CARD1 + .3, face="angry")
keys("rook", T_POINT, T_CARD1 + .3, (T_POINT, {"lArmR": .1, "rArmR": .1}), (T_POINT + .3, {"lArmR": 2.55, "rArmR": 2.55, "lArmP": .1, "rArmP": .1, "headPitch": 0}), (T_OK + .1, {"headYaw": 0}), (T_OK + .55, {"headYaw": .22, "headPitch": .02, "headRoll": .05}), fade=.05)
act("rook", T_POINT, T_OK + .45, face="panic")
act("rook", T_OK + .45, T_CARD1 + .3, face="nervous")
act("king", T_POINT, T_CARD1 + .3, face="angry")
shot(T_POINT, (1.6, 6.6, -14.2), (0, 3.2, -3.6), 52, "hall", to=(1.3, 6.3, -13.5), aim=(0, 3.2, -3.6))
shot(T_OK, (-1.15, 4.35, -8.2), (0, 4.05, -3), 38, "hall", to=(-.95, 4.4, -7.0), aim=(0, 4.15, -3), moveT=[T_OK, T_CARD + .3])

# ------------------------------------------------------------ 5. Rook and the kingdom
KN = (-57.5, float(ground(-57.5, 160)) + .05, 160)
CAM = (-60.9, KN[1] + 4.2, 166.9)
at("rook", T_CARD1 - .2, KN, yaw(KN, CAM))
keys("rook", T_CARD1 - .2, T_FLY + .3, (T_CARD1 - .2, {"rArmR": 2.4}), (T_CARD1 + .2, {"rArmR": 2.75, "headRoll": .05}), (T_CARD1 + .5, {"rArmR": 2.25}), (T_CARD1 + .8, {"rArmR": 2.75, "headRoll": -.04}), (T_CARD1 + 1.1, {"rArmR": 2.25}), (T_FLY + .3, {"rArmR": 2.7}), fade=.01)
act("rook", T_CARD1 - .2, T_FLY + .3, face="cat")
shot(T_CARD1, CAM, (-54.5, KN[1] + 4.6, 150), 44, "day", to=(-60.5, KN[1] + 4.3, 166.2), aim=(-54.0, KN[1] + 4.8, 150), how="up", shadowBox=45)
shot(T_FLY, (-34, 56, 148), (-2, 33, -62), 46, "day", focus=[0, 35, -60], to=(-10, 41, 74), aim=(0, 37, -66), moveEase="quad", shadowBox=150)

# ------------------------------------------------------------ 6. the Crystal
GW = (0, .1, 31.5)
at("girl", T_WALK, GW, PI)
at("girl", T_HAND - .02, (0, .1, 24.2), PI, "linear")
keys("girl", T_WALK - .2, T_HAND, (T_WALK, {"headPitch": -.05}), (T_WALK + .7, {"headPitch": -.28, "headYaw": .2}), (T_WALK + 1.5, {"headPitch": -.25, "headYaw": -.2}), fade=.1, only=["headPitch", "headYaw"])
act("girl", T_WALK - .2, T_HAND, face="ooh")
shot(T_WALK, (.9, 3.2, 18.2), (0, 5.2, 31), 46, "hall", focus="girl", to=(.6, 3.3, 17.2), aim=(0, 4.5, 29), how="right")
GS, GT = (0, 2.25, CZ + 3.12), (0, 2.25, CZ + 3.12)
at("girl", T_HAND - .01, GS, PI)
at("priest", T_HAND - .01, (-4.6, 0, CZ + 4.9), yaw((-4.6, CZ + 4.9), (0, CZ + 1)))
HU = {"rArmP": 2.02, "rArmR": -.12}
keys("girl", T_HAND - .01, T_TURN, (T_HAND, {"rArmP": .1, "headPitch": -.15}), (T_HAND + .5, {"rArmP": .3, "headPitch": -.18}), (41.12, {**HU, "headPitch": -.2}), (T_CLASS, HU), (T_CLASS + .12, {**HU, "lean": -.10, "headPitch": -.35, "lArmR": .5}), (T_TURN, {**HU, "headPitch": -.35}), fade=.01)
act("girl", T_HAND, T_CLASS, face="nervous")
hold("priest", T_HAND - .05, T_WAR + .3, .01, lArmP=1.25, rArmP=1.25, lArmR=.1, rArmR=.1, headPitch=-.12)
act("priest", T_HAND - .05, T_WAR + .3, face="smile")
shot(T_HAND, (6.6, 5.2, CZ + 8.6), (-.3, 6.2, CZ + 1.6), 46, "crystal", focus="girl", to=(5.8, 5.4, CZ + 7.4), aim=(-.1, 6.9, CZ + 1.4))
ICON = ("sword", "flame", "cross", "paw")
for i, n in enumerate(ICON):
    ks = []
    for j in range(24):
        t = T_CLASS + .02 + (T_WAR + .25 - T_CLASS) * j / 23
        u = min(1, (t - T_CLASS) / .5)
        a = 2 * PI * i / 4 + .5 + 1.55 * (t - T_CLASS)
        r = 1.2 + 3.9 * (1 - (1 - u) ** 3)
        ks.append({"t": t, "pos": [round(r * math.sin(a), 3), round(9.9 + .35 * math.sin(a * 2 + i), 3), round(CZ + r * math.cos(a) * .92, 3)], "rotY": round(.35 * math.sin(a), 3), "ease": "linear"})
    if n == "sword":          # hers: it comes down over her head
        ks = [q for q in ks if q["t"] < T_TURN + .05] + [{"t": T_TURN + .55, "pos": [0, 9.35, CZ + 4.0], "rotY": 0, "ease": "outBack"}, {"t": T_TURN + 1.05, "pos": [0, 9.25, CZ + 4.0], "rotY": 2 * PI, "ease": "quad"}]
    model("props/icon_" + n, ks[0]["pos"], show=[T_CLASS + .02, T_WAR + .25], keys=ks, scale=1.15, pop=.3)
act("girl", T_CLASS, T_TURN + .2, face="shocked")
shot(T_CLASS, (.7, 3.9, CZ + 10.0), (0, 8.1, CZ + 1), 58, "crystal", focus="girl", to=(.3, 4.1, CZ + 9.2), aim=(0, 8.2, CZ + 1))
at("girl", T_TURN + .02, GS, PI)
at("girl", T_TURN + .34, GS, 2 * PI, "quad")
keys("girl", T_TURN + .1, T_WAR + .3, (T_TURN + .1, {"lArmP": .3, "rArmP": .3}), (T_TURN + .5, {"lArmP": 1.9, "rArmP": 1.9, "lArmR": -.5, "rArmR": -.5, "headPitch": -.22}), (T_TURN + .95, {"lArmP": 2.3, "rArmP": 2.3, "lArmR": .5, "rArmR": .5, "rootY": .0}), (T_TURN + 1.15, {"rootY": .35}), (T_TURN + 1.32, {"rootY": 0}), fade=.1)
act("girl", T_TURN + .2, T_WAR + .3, face="joy")
shot(T_TURN, (.9, 6.0, CZ + 11.2), (0, 7.35, CZ + 3), 44, "crystal", focus="girl", to=(.6, 6.1, CZ + 10.3), aim=(0, 7.45, CZ + 3))

# ------------------------------------------------------------ 7. the classes
WP = (0, .03, -4)
at("warrior", T_WAR - .25, WP, .0)
TP = {"lean": -PI / 2 + .04, "rootY": -2.42, "lLegP": .25, "rLegP": .55}
keys("warrior", T_WAR - .25, T_MAGE + .25, (T_WAR - .25, {**SW, "lean": .0}), (T_WAR + .25, {**SW, "rootY": -.05}), (T_WAR + .9, {**SW, "lean": -.05, "tilt": .03}), (T_WAR + 1.15, {**SW, "lean": .07, "tilt": -.04}), (T_TIP, {**SW, "lean": -.10}), (T_TIP + .2, {**SW, "lean": -.2, "lLegP": .5}), (T_TIP + .46, {**SW, **TP, "ease": "in"}), (T_TIP + .56, {**SW, **TP, "rootY": -2.34, "ease": "out"}), (T_TIP + .64, {**SW, **TP, "ease": "in"}), fade=.01, breathe=.3)
act("warrior", T_WAR - .25, T_WAR + .85, face="smug")
act("warrior", T_WAR + .85, T_TIP, face="nervous")
act("warrior", T_TIP, T_MAGE + .25, face="panic")
for i in range(7):
    a = 2 * PI * i / 7
    model("props/smoke", (2.6 * math.sin(a), .1, -6.5 + 2.9 * math.cos(a)), show=[T_TIP + .46, T_MAGE + .25], pop=.35, scale=.9, keys=[{"t": T_TIP + .46, "pos": [1.2 * math.sin(a), .1, -6.5 + 2 * math.cos(a)]}, {"t": T_TIP + 1.1, "pos": [3.2 * math.sin(a), .7, -6.5 + 3.6 * math.cos(a)], "rotY": 1.2, "ease": "out"}])
shot(T_WAR, (2.6, 2.6, 7.4), (0, 5.3, -4), 56, "yard", focus="warrior", to=(2.2, 2.6, 6.4), aim=(0, 4.9, -4.3), how="left", shadowBox=34)
MP, DP = (-3.4, .03, -4.8), (4.4, .03, -6.0)
at("mage", T_MAGE - .25, MP, yaw(MP, DP) - .25)
model("props/dummy", DP, rotY=-.9, show=[T_MAGE - .25, T_HEAL + .25])
AR = {"rArmP": 1.5, "rArmR": -.05}
keys("mage", T_MAGE - .25, T_BROW, (T_MAGE - .25, {"rArmP": 2.4, "rArmR": .4, "lArmR": .6, "lean": -.08}), (T_MAGE + .18, {"rArmP": 2.5}), (T_MAGE + .34, {**AR, "lean": .14, "lArmP": -.4}), (T_MAGE + .5, {"rArmP": 1.62, "lean": .02}), (T_BROW, {"lean": -.10}), fade=.01)
act("mage", T_MAGE - .25, T_BROW, face="evil")
hm = (MP[0] + 1.9, 3.85, MP[2] - .2)
model("props/fireball", hm, rotY=.15, show=[[T_MAGE + .28, T_MAGE + .52]], keys=[{"t": T_MAGE + .28, "pos": list(hm), "rotY": .15}, {"t": T_MAGE + .52, "pos": [DP[0] - .4, 3.7, DP[2]], "ease": "linear"}])
model("props/blaze", (DP[0], .2, DP[2]), show=[T_MAGE + .50, T_HEAL + .25], pop=.22, scale=1.1, keys=[{"t": T_MAGE + .5 + .09 * i, "pos": [DP[0], .2 - .25 * (i % 2), DP[2]], "rotY": .9 * i, "ease": "step"} for i in range(22)])
shot(T_MAGE, (.9, 3.6, 4.6), (.7, 3.5, -5.6), 50, "yard", focus="mage", to=(.7, 3.6, 3.9), aim=(.9, 3.5, -5.6), how="right")
at("mage", T_BROW - .005, MP, .15)
keys("mage", T_BROW, T_HEAL + .2, (T_BROW, {"lArmR": .25, "rArmR": .25, "lean": -.05}), (T_BROW + .5, {"headPitch": .0}), (T_BROW + .72, {"headPitch": .25}), (T_HEAL, {"headPitch": .12}), fade=.01)
act("mage", T_BROW, T_BROW + .78, face="shocked")
act("mage", T_BROW + .78, T_HEAL + .2, face="flat_frown")
MH = (MP[0], 4.55, MP[2])
for s in (1, -1):
    bx = MH[0] + s * .24
    ks = [{"t": T_BROW, "pos": [bx, 4.93, MH[2] + .64]}]
    for j in range(1, 7):
        ks.append({"t": T_BROW + .12 + .19 * j, "pos": [round(bx + s * (.10 + .15 * j) + .16 * s * (-1) ** j, 3), round(4.93 - .32 * j, 3), round(MH[2] + .7 + .05 * j, 3)], "rotZ": .45 * (-1) ** j, "ease": "quad"})
    model("props/brow", ks[0]["pos"], show=[T_BROW, T_HEAL + .2], keys=ks, scale=1.25)
for i, (x, z) in enumerate(((.55, -.3), (-.5, -.35), (.1, -.5))):
    model("props/smoke", (MH[0] + x, 5.5, MH[2] + z), show=[T_BROW, T_HEAL + .2], scale=.55, pop=.25, keys=[{"t": T_BROW, "pos": [MH[0] + x, 5.3, MH[2] + z]}, {"t": T_HEAL + .2, "pos": [MH[0] + x * 1.5, 7.2, MH[2] + z], "rotY": 1, "ease": "linear"}])
shot(T_BROW, (-2.7, 4.55, .4), (-3.35, 4.35, -4.8), 36, "yard", focus="mage", to=(-2.85, 4.55, -.2), aim=(-3.35, 4.3, -4.8))
# infirmary
LIE = {"lArmR": .12, "rArmR": .12}
for c, x in (("warrior", -9), ("mage", 0)):
    at(c, T_HEAL - .02 if c == "warrior" else T_HEAL - .001, (x, 2.02, -6.75), 0)
    act(c, T_HEAL - .05, T_SUM + .3, "lie", fadeIn=.01, fadeOut=.01)
act("warrior", T_HEAL - .02, T_SUM + .3, face="sick")
act("mage", T_HEAL + .2, T_SUM + .3, face="sick")
HE = (-4.6, 0, -3.6)
at("healer", T_HEAL - .25, HE, .1)
keys("healer", T_HEAL - .25, T_SUM + .3, (T_HEAL - .25, {"lArmP": .5, "rArmP": .5, "lArmR": .2, "rArmR": .2}), (T_HEAL + .3, {"headYaw": -.75, "lArmP": .9, "lArmR": .6, "rArmP": .9, "rArmR": .6}), (T_HEAL + .9, {"headYaw": -.75}), (T_HEAL + 1.2, {"headYaw": .75}), (T_HEAL + 1.65, {"headYaw": .75}), (T_HEAL + 1.95, {"headYaw": 0, "headPitch": .05, "lArmP": .1, "rArmP": .1, "lArmR": .1, "rArmR": .1}), (T_HEAL + 2.4, {"headPitch": .32, "rootY": -.04}), fade=.01)
act("healer", T_HEAL - .25, T_SUM + .3, face="unamused")
shot(T_HEAL, (-4.3, 8.6, 5.0), (-4.55, 2.9, -5.2), 52, "sick", focus="healer", to=(-4.45, 8.2, 4.2), aim=(-4.55, 2.9, -5.2), how="left")
# the summoner
SU = (-2.9, .0, -1.6)
at("summoner", T_SUM - .25, SU, .55)
SUP = {"rArmP": 1.0, "rArmR": .30}
keys("summoner", T_SUM - .25, T_ASS + .3, (T_SUM - .25, {**SUP, "lArmP": .3}), (T_SUM + .25, {"rArmP": 1.35, "rArmY": .5, "lArmP": 1.5, "lArmR": .5}), (T_SUM + .48, {**SUP, "rArmY": 0, "lArmP": 1.2, "lArmR": .3, "ease": "in"}), (T_SUM + 1.1, {"lArmP": 1.45, "lArmR": .45, "headPitch": .05}), fade=.01)
act("summoner", T_SUM - .25, T_SUM + .9, face="cool")
act("summoner", T_SUM + .9, T_ASS + .3, face="joy")
model("props/magic_circle", (0, .03, 0), show=[T_SUM + .48, T_ASS + .3], pop=.3, keys=[{"t": T_SUM + .48, "pos": [0, .03, 0], "rotY": 0}, {"t": T_ASS + .3, "pos": [0, .03, 0], "rotY": 1.4, "ease": "linear"}])
model("props/fox", (1.1, .05, .2), rotY=-.15, scale=1.08, show=[T_SUM + .82, T_ASS + .3], pop=.3, keys=[{"t": T_SUM + .82, "pos": [1.1, .2, .2], "rotY": -2.2}, {"t": T_SUM + 1.15, "pos": [1.1, 1.0, .2], "rotY": -.15, "ease": "out"}, {"t": T_SUM + 1.38, "pos": [1.1, .05, .2], "ease": "in"}])
shot(T_SUM, (1.3, 2.7, 9.4), (-.6, 3.5, -.6), 58, "night", focus="summoner", to=(1.0, 2.7, 8.7), aim=(-.5, 3.4, -.6), how="right")
# three Assassins. We think.
D = [[T_ASS - .25, 99]]
model("props/dusk_dome", (0, -8, 62), show=D)
ZB = 58.0
model("props/barrel", (6.0, GY - .03, ZB - 2.9), show=D)
model("props/barrel_eyes", (4.2, GY - .03, ZB), rotY=-.35, show=D)
model("props/crate", (7.2, GY - .03, ZB + .1), rotY=-.5, show=D)
model("town/bush", (1.4, GY - .05, ZB - 2.4), scale=1.35, show=D)
model("town/stall_blue", (7.9, GY - .1, ZB - 9), rotY=-PI / 2, show=D)
model("town/lantern_post", (-6.4, GY - .1, ZB - 5), show=D)
model("town/well", (-5.2, GY - .1, ZB - 15), show=D)
LIGHTS.append({"pos": [-4.9, 6.3, ZB - 4.4], "color": "#FFB45E", "intensity": 1.3, "range": 20, "flicker": .08, "show": D})
for c, a, b in (("farmer", (-7.5, GY, ZB - 7.9), (1.8, GY, ZB - 7.7)), ("woman", (7.5, GY, ZB - 11), (-1.0, GY, ZB - 11.3))):
    at(c, T_ASS, a, yaw(a, b))
    at(c, T_ASS + 3.2, b, yaw(a, b), "linear")
    act(c, T_ASS - .3, 99, face="neutral")
hold("baker", 0, 1, 0)
at("baker", T_ASS, (-.5, GY, ZB - 4.4), .15)
keys("baker", T_ASS - .3, 99, (T_ASS, {"headYaw": -.5}), (T_ASS + .5, {"headYaw": .55}), (T_ASS + 1.05, {"headYaw": .1}), (T_ASS + 1.5, {"lArmP": .55, "rArmP": .55, "lArmR": .75, "rArmR": .75, "headRoll": .2, "headYaw": 0}), (T_ASS + 2.2, {"lArmP": .5, "rArmP": .5, "lArmR": .7, "rArmR": .7}), fade=.05)
act("baker", T_ASS - .3, 99, face="confused")
def eyes(pos, ry, t0, blinks, s=1.0):
    sh, a = [], t0
    for b in blinks:
        sh.append([round(a, 3), round(b, 3)])
        a = b + .11
    sh.append([round(a, 3), 99])
    model("props/eyes_dark", pos, rotY=ry, scale=s, show=sh)
eyes((4.2 - math.sin(.35) * .98, GY + 2.30, ZB + math.cos(.35) * .98), -.35, 57.20, (57.62, 58.50, 58.72))
eyes((1.42, GY + 1.18, ZB + .10), .0, 57.72, (58.30, 58.95), .92)
model("props/barrel_eyes", (-3.3, GY - .03, ZB - .6), rotY=.25, show=D)
eyes((-3.3 + math.sin(.25) * .98, GY + 2.30, ZB - .6 + math.cos(.25) * .98), .25, 58.18, (58.72, 59.2))
shot(T_ASS, (1.0, 3.3, 71.5), (.1, 6.6, 50), 52, "dusk", focus="baker", to=(1.0, 3.3, 70.0), aim=(.1, 6.2, 50), how="left")
shot(T_NOB, (.9, 3.2, 69.6), (.6, 2.9, ZB), 42, "dusk", focus=[.6, 2, ZB], to=(.8, 2.9, 67.6), aim=(.6, 2.4, ZB))

# ------------------------------------------------------------ the title card: the scarf unrolls over the frame
OVER = [{"image": "/shorts/scarf-tamer/title.png", "start": T_CARD, "end": T_CARD1 + .12, "keys": [
    {"t": T_CARD, "x": -.62, "y": .5, "w": .98, "rot": -.10}, {"t": T_CARD + .42, "x": .5, "y": .5, "w": .98, "rot": .012, "ease": "outBack"}, {"t": T_CARD1 - .28, "x": .5, "y": .5, "w": 1.01, "rot": -.008, "ease": "linear"}, {"t": T_CARD1 + .1, "x": 1.65, "y": .5, "w": 1.01, "rot": .10, "ease": "inBack"}]}]

# a place, its people and its props appear and go exactly on the cut
SCENE = (T_CELL, T_HALL, T_CARD1, T_WALK, T_WAR, T_MAGE, T_HEAL, T_SUM, T_ASS)
CUTS = sorted({s["start"] for s in SHOTS})
def snap(w, cuts):
    a, b = w
    a = next((c for c in cuts if 0 < c - a <= .31), a)
    return [a, next((c for c in cuts if 0 < b - c <= .31), b)]
def snaps(w):
    return [snap(q, SCENE) for q in w] if isinstance(w[0], (list, tuple)) else snap(w, SCENE)
for p in PROPS + LIGHTS + [a for c in CHARS.values() for a in c["accessories"] if isinstance(a, dict)]:
    if p.get("show"):
        p["show"] = snaps(p["show"])
for m in MOVES:
    if m["ease"] == "step":
        m["t"] = snap([m["t"], 0], CUTS)[0]
CAST_AT = [(-9, {"guard", "guard2"}), (T_CELL, {"farmer"}), (T_ANY, set()), (T_GUY, {"prisoner"}), (T_HALL, {"rook", "king", "guard", "guard2", "guard3", "guard4"}), (T_CARD1, {"rook"}), (T_WALK, {"girl"}), (T_HAND, {"girl", "priest"}),
           (T_WAR, {"warrior"}), (T_MAGE, {"mage"}), (T_HEAL, {"warrior", "mage", "healer"}), (T_SUM, {"summoner"}), (T_ASS, {"baker", "farmer", "woman"})]
for i, (t, who) in enumerate(CAST_AT[1:], 1):
    for c in CAST_AT[i - 1][1] - who:
        at(c, t, (40 + 8 * sorted(CHARS).index(c), -60, 0))
MOVES.sort(key=lambda m: m["t"])

script = {
    "size": [1920, 1080], "fps": 60, "duration": END, "startDelay": .15, "tail": 2.0, "pause": .2, "pace": {"wps": 4.1, "maxTempo": 1.15},
    "captionStyle": "wide", "captions": True, "lighting": "skit", "mainCharacter": "rook", "autoFrame": False, "transitions": False, "ease": "quad", "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0,
    "environment": {"groundY": -60, "sky": ["#4E93E0", "#DCEBF7"]},
    "lightingOverrides": {"fog": [200, 1500], "vignette": 1.5, "bloom": {"threshold": .78, "weight": .32}, "glow": .5, "shadowDarkness": .12, "grain": 3, "dof": None},
    "characters": {**CHARS, "narr": {"position": list(OFF), "outfit": False, "accessories": []}, "slime": {"position": [0, -70, 0], "outfit": False, "accessories": []}, "golem": {"position": [0, -75, 0], "outfit": False, "accessories": []}},
    "dialogue": dialogue(), "actions": ACTIONS, "moves": MOVES, "shots": SHOTS, "props": PROPS, "lights": LIGHTS, "overlays": OVER,
    "flashes": [{"t": T_CLASS}],
    "shakes": [{"t": T_SLAM, "amp": .035, "len": .35, "freq": 11}, {"t": 4.42, "amp": .03, "len": .35, "freq": 9}, {"t": T_ACHOO + .03, "amp": .04, "len": .4, "freq": 12}, {"t": T_POINT + .24, "amp": .02, "len": .25, "freq": 12}, {"t": T_TIP + .46, "amp": .05, "len": .4, "freq": 10}, {"t": T_MAGE + .52, "amp": .035, "len": .35, "freq": 11}],
}
for i, c in enumerate(script["characters"].values()):          # everybody starts parked in a place of their own, far below
    if c["position"] == list(OFF):
        c["position"] = [30 * (i % 5) - 60, -60, 30 * (i // 5)]
if __name__ == "__main__":
    json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
    print(len(SHOTS), "shots,", len(PROPS), "props,", len(ACTIONS), "actions")
