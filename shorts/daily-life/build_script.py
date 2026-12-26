"""A noob's daily life: ten shots of the same length over the user's song, the camera bolted to his head ("headLock"), so the head never moves
in the picture and the world swings round it. His face is -_- (assets/faces/meh.png, the user's) from start to end; only a bite of food opens his mouth.

  0 wakes up  1 brushes his teeth  2 breakfast  3 walks to school  4 schoolwork  5 walks home  6 codes (seen from the laptop)  7 dumbbells  8 dinner  9 sleeps
123 BPM: a shot is three beats, and the beats fall 0.36, 0.85 and 1.34 s into every shot (B1, B2, B3). Shot 9 ends the way shot 0 starts, so the video loops. Both streets are
autumn; the blanket of shot 9 is simulated backwards from that sleeping pose, his hand dragging it off, and played the right way round.

Run (repo root): .venv/bin/python shorts/daily-life/build_script.py && scripts/render-parallel.sh shorts/daily-life"""
import hashlib
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools"), os.path.join(ROOT, "shorts", "dining-room")]
from actor import Actor, arm_to, clamp, fist, mix, out, out_back, path, quad, seg  # noqa: E402
from build_script import dining_room  # noqa: E402
from characters import cast  # noqa: E402
from cloth import simulate  # noqa: E402
from sets import bedroom as BR  # noqa: E402
from make_daily_things import layout  # noqa: E402
from sets.daily import Set, bathroom, bedroom_rules, class_rules, dining_rules, dress, gym, leaf_flight, place, street  # noqa: E402

PI, TAU, S, C = math.pi, 2 * math.pi, math.sin, math.cos
SONG = os.path.join(HERE, "song.mp3")
DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SONG]))
N = 10; T = DUR / N; B1, B2, B3 = 0.36, 0.85, 1.34
SC = 0.8                                   # the noob's scale (everyone young); grown-ups 1.0
LOCK = {"pos": [0, 1.0, 5.2], "look": [0, 0.12, 0], "fov": 80}
OX = [320 * k for k in range(N)]           # each set far from the others
WIN = [(round(k * T, 4) if k else -1, round((k + 1) * T, 4) if k < N - 1 else 99) for k in range(N)]
D = "/assets/props/daily/"

props, chars, actions, moves, lights, shots = [], {}, [], [], [], []
SKIN = "#F5CD30"
SCARF = {"preset": "scarf", "top": 4.40}; FY = .13                          # the scarf sits a bit low and the face a bit high: the mouth shows
NOOB = {"outfit": False, "accessories": [SCARF], "face": "meh", "faceY": FY}
UNIFORM = {"outfit": "maleStudent", "face": "meh", "faceY": FY, "colors": {"head": SKIN, "arms": SKIN, "legs": SKIN, "skin": SKIN},
           "accessories": [SCARF, {"file": D + "backpack.glb", "joint": "root", "at": [0, 0, 0]}]}
bump = lambda u, c, w: math.exp(-((u - c) / w) ** 2)
SIT = {"rootY": -1.0, "lLegP": PI / 2, "rLegP": PI / 2}


def add(k, plist, **kw):
    props.extend(place(plist, OX[k], show=WIN[k], idp=f"s{k}_", **kw))


def actor(k, cid, look, pose, pos, scale=SC, dur=T):
    """pose(u) and pos(u) -> ([x, y, z], yaw) in the set's own coordinates."""
    f = lambda u: (lambda p, y: ([p[0] + OX[k], p[1], p[2]], y))(*pos(u))
    a = Actor(cid, k * T, dur, pose, f, scale); p, y = f(0)
    chars[cid] = {**look, "position": [round(float(v), 4) for v in p], "rotationY": round(float(y), 4), "scale": scale, "bob": False, "autoWalk": False, "button": False, "show": list(WIN[k])}
    actions.extend(a.actions()); moves.extend(a.moves()); return a


def shot(k, light, **lock):
    shots.append({"start": round(k * T, 4), "type": "medium", "focus": f"noob{k}", "in": "cut", "handheld": 0, "headLock": {"char": f"noob{k}", **LOCK, **lock}, "light": light})


def lamp(k, pos, color, intensity, rng):
    lights.append({"pos": [round(pos[0] + OX[k], 3), pos[1], pos[2]], "color": color, "intensity": intensity, "range": rng})


def held(k, a, name, **kw):
    scale = kw.pop("scale", SC); p = a.held({"model": D + name + ".glb", "scale": scale, "show": list(WIN[k])}, **kw); props.append(p); return p


def light(amb, sky, gnd, key, kcol, kdir, fill=.2, fcol="#FFFFFF", rim=.2, rdir=(0.3, -0.4, 1.0), exp=1.0):
    return {"ambient": amb, "ambientSky": sky, "ambientGround": gnd, "key": key, "keyColor": kcol, "keyDir": list(kdir), "fill": fill, "fillColor": fcol, "rim": rim, "rimDir": list(rdir), "exposure": exp}


# ================================================================== 0 and 9: the bed
def bedroom(night, code=False):
    L = []
    for p in BR.PROPS:
        p, n = dict(p), p.get("name", "")
        if n.startswith(("blanket", "fold shadow line")) or n in ("rug rib", "sky glow"):
            continue
        if night and p.get("flat"):
            c = p["color"]; p["color"] = "#" + "".join(f"{int(int(c[i:i + 2], 16) * f):02x}" for i, f in ((1, .16), (3, .22), (5, .42)))
        elif n == "diffuser" and not code:
            p = {**p, "color": "#CFC6B2"}; p.pop("glow")
        elif n == "sheet":
            p["size"][0] = 5.4; p["pos"][0] = BR.MX0 + 2.75
        L.append(p)
    E = Set(dress(L, bedroom_rules(night)))
    E.model("sky_night" if night else "sky_day", [5.5, 9.0, -29], scale=.70, glow=True, noShadow=True)
    for x, z, q in ((-7.5, -20, .82), (-2.2, -21.5, .92), (3.2, -19.5, .78), (8.6, -21.5, .95), (13.5, -20, .8)):
        E.model("tree_b" if round(x) % 2 else "tree_a", [x, 0, z], scale=q, rotY=x, noShadow=True)
    E.model("drape_l", [BR.PX0 + .2, BR.POLE_Y - .12, BR.POLE_Z], scale=.80); E.model("drape_r", [BR.PX1 - .2, BR.POLE_Y - .12, BR.POLE_Z], scale=.80)
    E.model("pillow", [BR.MX0 + .98, BR.MT + .05, -5.75], scale=1.0); E.model("teddy", [BR.MX0 + .62, BR.MT + .08, -7.15], scale=.72, rotY=.5)
    E.model("fairy", [WXC_, 8.55, BR.Z0 + .32], scale=1.35, noShadow=True)
    E.pic("poster_game", 1.7, 2.27, [3.95, 6.0, BR.Z0], frame="#2B2B30"); E.pic("poster_face", 1.25, 1.25, [5.75, 6.7, BR.Z0], frame="#F4F0E6"); E.pic("calendar", 1.15, 1.44, [5.75, 5.0, BR.Z0])
    E.pic("poster_space", 1.7, 2.27, [BR.X1, 7.0, 3.5], "-x", "#2B2B30"); E.pic("poster_face", 1.35, 1.35, [BR.X1, 7.35, 1.2], "-x", "#F4F0E6"); E.pic("poster_game", 1.6, 2.13, [BR.X1, 6.9, -1.1], "-x", "#2B2B30"); E.pic("landscape", 2.0, 1.5, [BR.X1, 7.1, -3.7], "-x", "#7A5230")
    E.model("plant_b", [5.9, 0, -6.6], scale=1.25); E.model("plant_a", [BR.CX0 + .9, BR.CH + .18, BR.CZ0 + .7], scale=.62); E.model("globe", [BR.CX0 + 1.0, BR.CH + .18, BR.CZ1 - .7], scale=.75, rotY=-1.2)
    y = BR.TOP
    if not code:
        E.model("clock", [-5.8, y, .1], scale=.75, rotY=PI / 2)
    return list(E)


WXC_ = BR.WXC
BED_TOP, HIP_X, BED_Z = BR.MT + 0.08, -2.35, -5.45


def rise(u):                               # 0 asleep on his side .. 1 sitting up
    return seg(u, 0.38, 0.82, lambda x: out_back(quad(x), 1.1))


def wake_pose(u):
    r = rise(u); q = clamp(r)
    asleep = {"tilt": PI / 2 + 0.012 * S(u * 6), "lLegP": .34, "rLegP": .12, "lArmP": 1.72, "lArmR": -.40, "lArmZ": .22, "rArmP": 1.62, "rArmR": -.1, "rArmX": .62, "rArmZ": .35, "headRoll": .05}
    up = {"tilt": 0, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": .75, "lArmR": .12, "rArmP": .75, "rArmR": .12, "headRoll": 0}
    p = mix(asleep, up, q); p["tilt"] = asleep["tilt"] * (1 - r)
    d = seg(u, .04, .46); L_ = lambda a, b, w: {k: a.get(k, 0) + (b[k] - a.get(k, 0)) * w for k in b}      # his left fist throws the blanket off on the way up
    p.update(L_(L_(asleep, {"lArmP": 1.15, "lArmR": .35, "lArmZ": .30}, d), {"lArmP": .62, "lArmR": .52, "lArmZ": .1}, q)); p["lArmP"] += .30 * S(PI * q)
    p["tilt"] += .07 * bump(u, .31, .06)                                    # sinks into the pillow before he goes
    p["headPitch"] = .16 * S(PI * q); p["lean"] = .10 * S(PI * q)
    s = seg(u, .86, 1.2)                                                    # a long stretch, both fists up
    st = {"lArmP": 2.62, "rArmP": 2.75, "lArmR": -.38, "rArmR": -.30, "lean": -.13, "headPitch": -.10, "tilt": -.11, "twist": .07}
    p = {**p, **{k: p.get(k, 0) + (v - (p.get(k, 0) if k != "tilt" else 0)) * s for k, v in st.items()}}
    p["lArmR"] += .03 * S(u * 40) * s; p["rArmR"] += .03 * S(u * 40 + 1) * s
    p["lLegP"] += p["lean"]; p["rLegP"] += p["lean"]                        # the legs stay on the mattress
    return p


def low_point(pose):
    a = Actor("x", 0, 0, lambda u: pose, lambda u: ([0, 0, 0], 0), SC); m = 9
    for q, c, h in a.boxes(0):
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    m = min(m, (c + q.apply(h * [sx, sy, sz]))[1])
    return m


def bed_pos(pose):
    return lambda u: (lambda p: ([HIP_X - SC * S(p["tilt"]) * 1.0, BED_TOP - low_point(p) + .01, BED_Z], 0.0))(pose(u))


wake_pos = bed_pos(wake_pose)


def unsleep(r):
    """Shot 9 run backwards, r = 0 fast asleep (the first frame of shot 0): his hand drags the blanket off his shoulder down to his lap, he sits up. Forwards: he sits with the blanket
    in his fist, drops on his side and pulls it up over himself."""
    q = seg(r, .46, .98, lambda x: quad(x)); d = seg(r, .10, .60); a = wake_pose(0)
    p = mix(a, {"tilt": 0, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": .80, "lArmR": .02, "rArmP": .62, "rArmR": .10, "headRoll": 0}, q); p["tilt"] = a["tilt"] * (1 - q)
    grab = mix({"lArmP": a["lArmP"], "lArmR": a["lArmR"], "lArmZ": a["lArmZ"]}, {"lArmP": 1.15, "lArmR": .35, "lArmZ": .30}, d); up = {"lArmP": .80 - .30 * seg(r, .95, T), "lArmR": .40 + .16 * seg(r, .85, T), "lArmZ": .1}
    p.update(mix(grab, up, q)); p["lArmP"] += .30 * S(PI * q)                 # lifts it over the hip on the way
    p["tilt"] += .06 * bump(r, .40, .07); p["headPitch"] = .10 * S(PI * q) + .04 * seg(r, 1.0, T); p["headYaw"] = .22 * seg(r, .95, 1.3); p["lean"] = .08 * S(PI * q) + .06 * seg(r, 1.1, T); p["headRoll"] += .04 * S(r * 4) * q
    p["lLegP"] += p["lean"]; p["rLegP"] += p["lean"]; return p


def ironed(F):
    """Takes the zigzag of the grid out of the sheet's folds and hem."""
    P = np.array(F).reshape(CLOTH["nx"], CLOTH["nz"], 3)
    for _ in range(2):
        for ax in (0, 1):
            Q_ = np.moveaxis(P, ax, 0); Q_[1:-1] = (Q_[:-2] + 2 * Q_[1:-1] + Q_[2:]) / 4
    y = P[..., 1]; P[..., 1] = np.where(y > 4.2, 4.2 + .3 * np.tanh((y - 4.2) / .3), y)     # it flies up to his chin, never over his face
    return P.ravel().tolist()


def bed_scene(k, night):
    pose = unsleep if night else wake_pose; pos = bed_pos(pose); rev = (lambda u: clamp(T - u, 0, T)) if night else (lambda u: u)
    a = actor(k, f"noob{k}", NOOB, lambda u: pose(rev(u)), lambda u: pos(rev(u)))
    add(k, bedroom(night)); b = Actor("x", 0, T, pose, pos, SC); hold = 9 if night else .84                # how long his left fist keeps the hem
    grip = lambda u: b.point(u, "lsh", [0, -1.60, .52]) if u <= hold else None
    key = hashlib.md5((open(os.path.join(ROOT, "tools", "cloth.py")).read() + repr([(round(u, 3), pose(u), pos(u)) for u in np.linspace(0, T, 24)]) + repr((CLOTH, hold, [list(b.point(0, "lsh", [0, -1.60, .52]))]))).encode()).hexdigest()[:12]
    f = os.path.join(HERE, "build", f"cloth_{key}.json")
    if not os.path.exists(f):
        json.dump(simulate(lambda u: b.boxes(u), T, grip=grip, **CLOTH), open(f, "w"))
    V = [ironed(F) for F in json.load(open(f))]; V = V[::-1] if night else V
    props.append({"cloth": {"nx": CLOTH["nx"], "nz": CLOTH["nz"], "t0": round(k * T + (T - (len(V) - 1) / 30 if night else 0), 4), "fps": 30,
                            "v": [[round(v + (OX[k] if i % 3 == 0 else 0), 3) for i, v in enumerate(F)] for F in V]}, "texture": D + "plaid.png", "tile": [.62, 1.05], "show": list(WIN[k])})
    return a


CLOTH = {"x0": -3.05, "x1": 0.25, "z0": -7.7, "z1": -2.1, "drop": 4.4, "top": BR.MT + .02, "bed": (-6.0, BR.MX1 + .1, -8.2, -3.5), "nx": 27, "nz": 44, "zmin": -7.78}

bed_scene(0, False)
shot(0, light(.60, "#F2DDBB", "#94785A", 1.9, "#FFC27A", (.42, -.52, 1.0), .22, "#D9D2C6", .3, exp=1.0))
lamp(0, [-1.0, 5.4, -6.4], "#FFD9A0", .55, 12)


# ================================================================== 1: teeth, a tired green tube light
UP = 1.2 * FY                                                               # how much higher his mouth sits


def brush_x(u):
    return .17 * S(TAU * (u - B1) / .2438 + PI / 2)                          # two strokes a beat


def brush_pose(u):
    x = brush_x(u); y = .05 * S(TAU * u / .9756)
    return {**arm_to("r", [-.86 + x, 4.13 + .7 * UP + y, 1.12]), "lArmP": .62 + .03 * S(u * 5), "lArmR": .04, "lean": .05, "headYaw": -.045 * x / .17, "headRoll": .035 * x / .17 + .03 * S(u * 4.3), "headPitch": -.03 + .02 * S(u * 6.4),
            "twist": .05 * x / .17, "tilt": -.02 * x / .17, "rootY": .025 * abs(S(TAU * u / .4877))}


a = actor(1, "noob1", {**NOOB, "accessories": [SCARF, {"file": D + "foam.glb", "joint": "neck", "at": [0, .25 + UP, .63], "scale": .95}]}, brush_pose, lambda u: ([0, 0, 0], 0))
M = np.array([-.04, 4.27 + UP, .96])                                             # the brush head at his mouth (torso frame)


def brush_turn(u):
    h = fist(brush_pose(u)); d = M + [brush_x(u) * .75, 0, 0] - h; d /= np.linalg.norm(d); y = np.cross([0, 0, 1.0], d); y /= np.linalg.norm(y); z = np.cross(d, y)   # bristles to his teeth
    return R.from_matrix(np.stack([d, y, z], 1))


held(1, a, "toothbrush", turn=brush_turn, scale=SC * 1.12, off=(.40, 0, 0))
add(1, bathroom())
shot(1, light(.30, "#A6E0A6", "#4A6A50", .34, "#C8FFC8", (-.25, -1, .25), .34, "#D2F2C4", .35, exp=.74))
lamp(1, [0, 7.6, -1.6], "#B4FFB0", .75, 15); lamp(1, [0, 4.6, 4.4], "#A6F0AE", .28, 7)


# ================================================================== 2 and 8: the table
NX, NZ, SEAT, FX, FZ = -1.0, -2.2, 1.77, 2.08, 1.8
MOUTH = (-.10, 4.20 + UP, .60)


def table(k, food, night):
    L = []
    for p in dining_room():
        if p.get("id", "").startswith("dr_c") or p.get("parent", "").startswith("dr_c"):
            continue
        x, y, z = p["pos"]
        if 3.24 < y < 4.9 and abs(x + 1) < 6 and abs(z - .5) < 2.4 and max(p["size"]) < 3:     # toys and mats
            continue
        L.append(p)
    st = Set(dress(L, dining_rules(night)))
    for x, z, yaw in ((NX, NZ, 0), (NX - FX, NZ - FZ, .30), (NX + FX, NZ - FZ, -.30)):   # chairs under everyone
        c, w_ = Set(), 1.5 if x == NX else 1.96; wd = ("wood", 3, "g"); c.P([w_ + .06, .4, 1.9], [0, 1.95, 0], "#C96B4A", ("fabric", 1.4), noCollide=True); h = 2.5 if x != NX else 1.6
        for i in range(4):
            c.P([w_ / 5, h, .16], [(i - 1.5) * w_ / 4, 2.1 + h / 2, -.82 - .02 * i], "#8A5F3A", wd, rotX=-.08)
        c.P([w_ + .1, .4, .3], [0, 2.1 + h, -.92], "#7A5030", wd, rotX=-.08); [c.P([.2, 1.8, .2], [sx * .8, .9, sz * .75], "#7A5030", wd) for sx in (-1, 1) for sz in (-1, 1)]
        st += place(c, x, 0, z, yaw)
    for x, z, ry in ((-1.0, -.98, 0), (-3.02, -1.0, 0), (1.02, -1.0, 0)):                     # a mat, a napkin, spare cutlery at every place
        st.P([1.95, .03, 1.2], [x, 3.285, z], "#FFFFFF", image=D + "mat.png", rotY=ry, noCollide=True)
        st.P([.34, .03, .9], [x + 1.01, 3.318, z], "#F4EBDD", ("fabric", 1), rotY=.05, noCollide=True); st.model("spoon_clean", [x + 1.01, 3.36, z + .30], scale=.62, rotX=-PI / 2)
    for n, x, z, kw in food:
        st.model(n, [x, 3.29, z], **kw)
    # outside the glass door: the garden in autumn, a fence, the sky; inside: a string of lights, a lamp over the table, pictures
    B = lambda c, f=(.14, .18, .34): "#" + "".join(f"{int(int(c[i:i + 2], 16) * (g if night else 1)):02x}" for i, g in zip((1, 3, 5), f))
    st.box(-40, 40, -.6, -.1, -60, -13.7, B("#94963F"), ("grass", 6), noShadow=True); st.box(-10, 8, -.3, .02, -22, -13.65, B("#D9CFC0"), ("paving", 5), noShadow=True)
    for i in range(-14, 15):
        st.P([1.42, 5.2 + .16 * (i % 2), .2], [i * 1.5 - 1, 2.6, -32], B("#A9764A"), ("wood", 4, "g"), noShadow=True)
    for y in (1.2, 4.2):
        st.box(-22, 20, y, y + .4, -31.9, -31.6, B("#8A5C38"), ("wood", 4, "g"), noShadow=True)
    dark = {"noShadow": True}
    for i, (x, z, q) in enumerate(((-9.5, -24, 1.0), (-4.2, -38, 1.35), (6.5, -25, .95), (3.0, -40, 1.45), (-14, -38, 1.4), (12, -37, 1.4))):
        st.model("tree_b" if i % 2 else "tree_a", [x, -.1, z], scale=q, rotY=i * 1.3, **dark)
    for x, z, q in ((-6.5, -29.5, 1.5), (-1.5, -30.2, 1.25), (4.4, -29.8, 1.55), (9.5, -29.5, 1.4)):
        st.model("bush", [x, -.1, z], scale=q, rotY=x, **dark)
    st.model("leaf_pile", [-3.0, 0, -20], scale=1.1, **dark); st.model("bench", [1.6, 0, -27.5], scale=1.1, rotY=-PI / 2, **dark)
    st.model("sky_night" if night else "sky_day", [-2, 24, -72], scale=1.55, glow=True, noShadow=True)
    for x in (-5.05, 2.05):
        st.model("fairy", [x, 10.35, -12.55], scale=1.18, noShadow=True)
    st.P([.05, 2.7, .05], [-1, 11.6, -5.2], "#2B2420", shape="cylinder"); st.P([2.5, .9, 2.5], [-1, 9.9, -5.2], "#B5492E", shape="cylinder", gloss=.3); st.P([2.2, .1, 2.2], [-1, 9.43, -5.2], None, shape="cylinder", glow="#FFD9A0" if night else "#FFF0D6")
    st.pic("family", 2.9, 2.17, [-8.6, 7.6, -13.0], frame="#4A3020"); st.pic("wall_clock", 1.6, 1.6, [4.75, 8.4, -13.0]); st.pic("landscape", 1.9, 1.42, [4.75, 6.0, -13.0], frame="#4A3020")
    st.model("plant_b", [4.7, 0, -11.7], scale=1.45)
    add(k, list(st))


def eat_pose(u, side="r", up=(B1, B3), plate=(-.34, 3.56, 1.36), hold=(-.74, 4.02 + .8 * UP, 1.17)):
    """Food to the mouth on beats 1 and 3, down to the plate on beat 2; he chews in between."""
    w = path(u, [(-.20, 0.0), (up[0] - .17, 1.0), (up[0] + .14, 1.0), (B2, 0.0), (up[1] - .17, 1.0), (up[1] + .2, 1.0)]); near = sum(path(u, [(b - .15, 0.0), (b, 1.0), (b + .07, 1.0), (b + .20, 0.0)]) for b in up)   # stops before the open mouth, then in
    hold = np.array(MOUTH) + (np.array(hold) - MOUTH) * (1.36 - .74 * near)
    tgt = np.array(plate) + (np.array(hold) - plate) * w + [0, .22 * S(PI * w), 0]
    chew = seg(u, up[0] + .05, up[0] + .15) * S(TAU * (u - up[0]) / .2438)
    return w, {**SIT, **arm_to(side, tgt), "lean": .03 + .07 * (1 - w), "headPitch": .10 * (1 - w) + .022 * chew, "headRoll": .02 * S(u * 5), "twist": .05 * (1 - w), "rootY": -1 + .018 * chew, "lArmP": 1.40 + .02 * chew, "lArmR": -.26}


def utensil_turn(pose, w, joint="rsh", rest=(.55, -.62, .35), mouth=MOUTH):
    """The fork points at his mouth when it is up, down at the plate when it is not."""
    def f(u):
        h = fist(pose(u), joint); k = w(u)
        a_ = np.array(mouth) + [0, 0, .06] - h; a_ /= np.linalg.norm(a_); b_ = np.array(rest); b_ /= np.linalg.norm(b_)
        d = a_ * k + b_ * (1 - k) + np.array([0, .25, 0]) * S(PI * k); d /= np.linalg.norm(d); x = np.cross(d, [0, .2, 1.0]); x /= np.linalg.norm(x); return R.from_matrix(np.stack([x, d, np.cross(x, d)], 1))
    return f


def bites(k, cid, ts, face="meh_open", lead=.27, tail=.07):
    """His mouth opens just before the food gets there and shuts on it."""
    for b in ts:
        actions.append({"char": cid, "face": face, "start": round(k * T + b - lead, 3), "end": round(k * T + b + tail, 3)})


def eater(k, tool, look=NOOB):
    bites(k, f"noob{k}", (B1, B3))
    pose = lambda u: eat_pose(u)[1]; a = actor(k, f"noob{k}", look, pose, lambda u: ([NX, SEAT, NZ], 0)); t = utensil_turn(pose, lambda u: eat_pose(u)[0])
    for n, x0, x1 in ((tool, 0, B1 + .1), (tool + "_clean", B1 + .1, B2), (tool, B2, B3 + .06), (tool + "_clean", B3 + .06, T)):   # the bite goes into his mouth, a new one comes from the plate
        held(k, a, n, turn=t, scale=SC * 1.0)["show"] = [round(k * T + x0, 4), round(k * T + x1, 4)]
    return a


DADC, MOMC = cast.dad(), cast.mom()
eater(2, "fork")
# dad reads the paper and turns to look at him; mom sips her coffee
Q = lambda x, y, z: R.from_euler("yxz", [y, x, z])


def dad_read(u):
    v = seg(u, B2 - .12, B2 + .12); r = S(u * 5) * .02
    return {**SIT, **arm_to("l", [1.0, 3.35 - .35 * v + r, 1.35]), **{q: w for q, w in arm_to("r", [-.8, 3.35 - .35 * v + r, 1.35]).items()}, "headYaw": -.42 * v, "headPitch": .20 - .16 * v + .03 * S(u * 3), "lean": .04, "rootY": -1 + .015 * S(u * 4)}


def mom_sip(u):
    w = path(u, [(-.2, 1.0), (.18, 1.0), (.62, 0.0), (.95, 0.0), (1.38, 1.0)]); t = np.array([-.35, 2.95, 1.45]) * (1 - w) + np.array([-.42, 3.98, 1.30]) * w
    return {**SIT, **arm_to("r", t), "lArmP": .35, "lArmR": .1, "headPitch": -.14 * w + .05, "headYaw": .38 * (1 - w), "headRoll": .10 * (1 - w), "lean": .05 - .08 * w}


a = actor(2, "dad2", DADC, dad_read, lambda u: ([NX + FX, 1.67, NZ - FZ], -.30), 1.0)
p = a.held({"model": D + "newspaper.glb", "scale": .92, "show": list(WIN[2])}, "rsh", grip=(0, -1.5, 0), turn=lambda u: Q(-.25, PI, 0), off=(1.1, 0, -.12)); props.append(p)
a = actor(2, "mom2", MOMC, mom_sip, lambda u: ([NX - FX, 1.67, NZ - FZ], .30), 1.0)
props.append(a.held({"model": D + "mug.glb", "scale": 1.0, "show": list(WIN[2])}, "rsh", grip=(.1, -1.62, .1), off=(.42, .32, 0),
                    turn=lambda u: Q(-.75 * clamp((mom_sip(u)["headPitch"] - .05) / -.14), 2.6, 0)))
table(2, [("pancakes", -1.1, -1.05, {"scale": .62}), ("eggs", 1.0, -1.1, {"scale": .75}), ("eggs", -2.6, -1.1, {"scale": .75, "rotY": 2}), ("juice", -1.95, -.75, {"scale": .85})], False)
shot(2, light(.70, "#E8D6BA", "#8A6A50", 2.1, "#FFDFA8", (.35, -.55, .85), .25, "#CBD2DE", .35, exp=1.02))
lamp(2, [-1, 6.5, -9], "#FFF0DA", .6, 18)

eater(8, "spoon")


def pat(u):                                                                 # mom pats his head, a pat on each beat
    return max(0.0, S(TAU * (u - B1) / .4877 + PI / 2))


def mom_pat(u):
    y = 3.62 - .34 * pat(u) + .30
    return {**SIT, "rootY": -.92, **arm_to("l", [1.36, y + 1.0, 2.5], (0, .2, .95)), "rArmP": 1.0, "rArmR": -.2, "tilt": -.17, "headYaw": .55, "headRoll": .10 + .03 * S(u * 6), "headPitch": .10, "lean": .06}


def dad_dine(u):
    w = path(u, [(-.1, 0.0), (B1 + .05, 0.0), (B2, 1.0), (B2 + .15, 1.0), (B3 + .1, 0.0)]); t = np.array([.3, 2.85, 1.5]) * (1 - w) + np.array([.55, 4.0, 1.25]) * w; ch = .03 * S(TAU * u / .2438)
    return {**SIT, **arm_to("l", t), "rArmP": 1.0, "rArmR": -.25, "headPitch": .16 - .14 * w + ch, "headYaw": -.30 * (1 - w), "lean": .10 - .06 * w, "rootY": -1 + .4 * ch * .3}


a = actor(8, "dad8", {**DADC, "face": "dad_laugh"}, dad_dine, lambda u: ([NX + FX, 1.67, NZ - FZ], -.30), 1.0)
t8 = utensil_turn(dad_dine, lambda u: clamp((.10 - dad_dine(u)["lean"]) / .06), "lsh", (-.55, -.62, .35), (0, 4.22, .62))
for n, x0, x1 in (("spoon", 0, B2 + .1), ("spoon_clean", B2 + .1, T)):
    props.append(a.held({"model": D + n + ".glb", "scale": 1.0, "show": [round(8 * T + x0, 4), round(8 * T + x1, 4)]}, "lsh", turn=t8))
actor(8, "mom8", MOMC, mom_pat, lambda u: ([NX - FX, 1.67, NZ - FZ], .30), 1.0)
table(8, [("chicken", -.3, -.45, {"scale": .52, "rotY": .5}), ("rice", -1.25, -1.2, {"scale": .85}), ("soup", -1.75, -.6, {"scale": .62}), ("rice", .75, -1.2, {"scale": .8}), ("rice", -2.75, -1.1, {"scale": .8}), ("juice", -2.05, -1.2, {"scale": .8})], True)
shot(8, light(.42, "#FFCB90", "#6B432C", .55, "#FFC488", (.15, -1, -.25), .24, "#FFDDB4", .22, exp=1.08))
lamp(8, [0, 7.9, 0.2], "#FFC27C", 1.15, 17); lamp(8, [-1, 6, 3.4], "#FFB870", .3, 9)


# ================================================================== 3 and 5: the walk
def walk(speed, beat, amp, arm, droop, sway, hop):
    """A step on every `beat` s, feet planted: the legs swing as far as the ground goes by."""
    def pose(u):
        ph = PI * (u - B1) / beat; s, c = S(ph), C(ph); l, r = max(0, c), max(0, -c)
        return {"lLegP": amp * s, "rLegP": -amp * s, "lLegY": .3 * l, "lLegZ": .18 * l, "rLegY": .3 * r, "rLegZ": .18 * r, "lArmP": -arm * s + droop * .6, "rArmP": arm * s + droop * .6, "lArmR": .07, "rArmR": .07,
                "rootY": hop * (abs(c) - .5), "lean": .03 + droop * .55, "headPitch": droop * .7 + .02 * C(2 * ph), "twist": .10 * s, "headYaw": -.07 * s, "tilt": sway * s, "headRoll": -.35 * sway * s}
    return pose


a = actor(3, "noob3", UNIFORM, walk(4.9, .4877, .62, .72, 0, .045, .17), lambda u: ([0, 0, -4 + 4.9 * u], 0))
add(3, street("day"))
props.append({"model": D + "bus.glb", "pos": [7.9 + OX[3], 4.93, -56], "keys": [{"t": round(3 * T, 4), "pos": [7.9 + OX[3], 4.93, -56], "ease": "linear"}, {"t": round(4 * T, 4), "pos": [7.9 + OX[3], 4.93, 12], "ease": "linear"}], "show": list(WIN[3])})


def leaves(k, **kw):
    for n, sc, v in leaf_flight(T, **kw):
        v = [round(x + OX[k], 4) if i % 7 == 0 else x for i, x in enumerate(v)]; props.append({"model": D + n + ".glb", "scale": sc, "pos": v[:3], "bake": {"t0": round(k * T, 4), "fps": 60, "v": v}, "show": list(WIN[k]), "noCollide": True, "noContact": True, "noShadow": True, "lit": .62})


leaves(3, near=(-1.5, 6.5), far=(-22, 0), seed=3)
shot(3, light(.72, "#E4EEF8", "#A9B08A", 1.7, "#FFE9C0", (.55, -.75, .55), .28, "#FFFFFF", .4, exp=1.05))

a = actor(5, "noob5", UNIFORM, walk(3.0, .4877, .38, .30, .20, .085, .10), lambda u: ([.35 * S(u * 2.2), 0, -5 + 3.0 * u], .06 * S(u * 2.2 + 1)))
add(5, street("sunset")); leaves(5, near=(-3, 4), far=(-20, -1), seed=8)
shot(5, light(.50, "#F7B58E", "#8A5A5C", 1.9, "#FF9A52", (-.42, -.34, .84), .30, "#FFC9A0", 1.0, (-.35, -.25, .9), exp=1.0))


# ================================================================== 4: schoolwork; a paper ball hits the back of his head
CX, CZ = -2.2, 3.3
HIT = B2


def jolt(u):
    d = u - HIT; return 0 if d < 0 else math.exp(-d * 7) * S(min(1, d / .04) * PI / 2) * C(d * 13)


def write_pose(u):
    w = 1 - seg(u, HIT - .02, HIT + .05) * (1 - seg(u, B3 - .08, B3)); x = -.52 + .16 * S(u * 7) * w + .05 * S(u * 38) * w; z = 1.36 + .05 * S(u * 31) * w; j = jolt(u)
    return {**SIT, **arm_to("r", [x, 2.95, z]), **arm_to("l", [.66, 2.95, 1.35]), "lean": .05 + .10 * j, "headPitch": .05 + .15 * j + .02 * S(u * 3), "headYaw": .05 * S(u * 2.4) * w, "headRoll": .05 * S(u * 3.1) + .06 * j, "twist": .03 * S(u * 7) * w}


cls = [dict(p) for p in json.load(open(os.path.join(ROOT, "shorts", "classroom", "script.json")))["props"]]
cls = [p for p in cls if "chair8" not in (p.get("id"), p.get("parent")) and not ("parent" not in p and max(p["size"]) < 5 and abs(p["pos"][0] - CX) < 2.4 and -5.6 < p["pos"][2] < -1.6)]   # the seat in front of him makes room for the camera
for p in cls:
    if p.get("id") == "chair14":
        p["pos"] = [CX, p["pos"][1], CZ + .05]; p["rotY"] = 0
cls.append({"size": [1.35, .02, 1.0], "pos": [CX - .02, 2.735, 1.95], "image": D + "worksheet.png", "rotY": PI, "noCollide": True})
cls = Set(dress(cls, class_rules()))
for n, w, h, x, y in (("poster_read", 1.95, 2.6, -9.6, 8.6), ("poster_atoms", 3.5, 2.62, -6.3, 8.6), ("map", 4.3, 2.58, -1.9, 8.6), ("poster_kind", 1.95, 2.6, 1.8, 8.6), ("poster_space", 1.95, 2.6, 4.4, 8.6)):
    cls.pic(n, w, h, [x, y, 17.6], "-z")
cls.append({"size": [1.7, 1.7, 1], "pos": [-2.0, 11.7, 17.9], "decal": D + "wall_clock.png"}); cls.model("globe", [-9.6, 5.63, 16.8], scale=1.0); cls.model("plant_a", [-5.2, 5.63, 16.8], scale=1.0); cls.model("plant_b", [2.6, 5.63, 16.8], scale=.7); cls.model("flowers", [5.4, 5.63, 16.8], scale=1.1)
for i in range(22):                                                        # paper flags under the ceiling
    x = -13 + i * 1.05; cls.P([.62, .62, .04], [x, 10.75 - .45 * abs(S(i * PI / 7)), 15.6], ("#E8543F", "#F2C230", "#3FA98C", "#4A7BD0")[i % 4], rotZ=PI / 4, noShadow=True)
for i, (n, dy, ry) in enumerate((("book_blue", 0, .2), ("book_yellow", .25, -.12))):
    cls.model(n, [CX - 1.16, 2.72 + dy, 1.42], scale=.86, rotY=PI + ry)
cls.model("bottle", [CX + 1.22, 2.72, 1.05], scale=.72)
add(4, cls)
a = actor(4, "noob4", {**UNIFORM, "accessories": [SCARF], "pencil": {"hand": "r", "length": .95, "surface": 2.75, "lean": -.3}}, write_pose, lambda u: ([CX, 1.47, CZ], PI))
kid = lambda skin, face, acc, out_: {"outfit": out_, "face": face, "accessories": acc, "colors": {"head": skin, "arms": skin, "legs": skin, "skin": skin}, **({"body": "female"} if out_ == "femaleStudent" else {})}


def thrower(u):                                                            # winds up, throws, then laughs
    w = path(u, [(0, 0.0), (.26, 1.0), (.40, 2.0), (.7, 2.4)]); la = seg(u, HIT, HIT + .15)
    arm = mix({"rArmP": 1.9, "rArmR": .5}, {"rArmP": 3.0, "rArmR": .35}, min(1, w)) if w <= 1 else mix({"rArmP": 3.0, "rArmR": .35}, {"rArmP": 1.15, "rArmR": -.1}, min(1, w - 1))
    return {**arm, "lArmP": .3 + 1.0 * la, "lArmR": .1 - .5 * la, "lean": -.12 * min(1, w) + .25 * clamp(w - 1) - .2 * la + .05 * la * S(u * 30), "twist": -.25 * min(1, w) + .4 * clamp(w - 1), "rootY": .05 * la * S(u * 30), "headPitch": -.15 * la}


TH = ([CX + 2.35, 0, 8.7], PI + .25)
th = actor(4, "kidA", kid("#CC8E69", "smug", ["coolHair"], "maleStudent"), thrower, lambda u: TH)
actions.append({"char": "kidA", "face": "laugh", "start": round(4 * T + HIT, 3), "end": round(5 * T, 3)})
sitk = lambda f, **e: (lambda u: {**SIT, "lArmP": 1.36, "rArmP": 1.36, "lArmR": -.2, "rArmR": -.2, "lean": .1, "headPitch": .1 + .03 * S(u * 4 + f), "headYaw": .1 * S(u * 2 + f), **{k: (v(u) if callable(v) else v) for k, v in e.items()}})
actor(4, "kidB", kid("#CC8E69", "smile", ["blondeHair"], "femaleStudent"), sitk(1, headYaw=lambda u: .5 * seg(u, .7, 1.0)), lambda u: ([-7.6, 1.22, 13.9], PI))
actor(4, "kidC", kid("#E0AC84", "sleepy", ["shortHair"], "maleStudent"), sitk(2, headPitch=lambda u: .35 + .1 * S(u * 3)), lambda u: ([-2.2, 1.22, 13.9], PI))
actor(4, "kidD", kid("#CC8E69", "happy", ["blackHair"], "femaleStudent"), sitk(3), lambda u: ([-7.6, 1.22, 8.7], PI))
actor(4, "kidE", kid("#E0AC84", "bored", ["shortHair"], "maleStudent"), sitk(4), lambda u: ([3.2, 1.22, 13.9], PI))
nb = Actor("x", 0, T, write_pose, lambda u: ([CX, 1.47, CZ], PI), SC); hit = nb.point(HIT, "neck", [.12, .95, -.72]); v = []
for i in range(int(T * 60) + 2):
    u = i / 60; rel = .385
    if u < rel:
        q = th.point(u, "rsh", [0, -1.75, .1]) - [OX[4], 0, 0]
    elif u < HIT:
        k = (u - rel) / (HIT - rel); s_ = th.point(rel, "rsh", [0, -1.75, .1]) - [OX[4], 0, 0]; q = s_ + (hit - s_) * k + [0, 2.0 * 4 * k * (1 - k) * .5, 0]
    else:
        d = u - HIT; q = hit + np.array([1.9 * d, 3.6 * d - 10 * d * d, 2.6 * d]); q[1] = max(q[1], .25)
    v += [round(float(x), 4) for x in (*(q + [OX[4], 0, 0]), *R.from_euler("xyz", [u * 14, u * 9, 0]).as_quat())]
props.append({"model": D + "paper_ball.glb", "scale": 1.15, "pos": v[:3], "bake": {"t0": round(4 * T, 4), "fps": 60, "v": v}, "show": list(WIN[4]), "noCollide": True})
shot(4, light(.68, "#E9D8BC", "#8E7256", 1.9, "#FFC884", (.85, -.5, -.25), .22, "#E6DCCB", .3, (.4, -.4, -.9), exp=1.0))
lamp(4, [-13, 8, 3], "#FFD9A0", .5, 18)


# ================================================================== 6: code, seen from the laptop
LAP, LS = [-6.24, 2.6, -1.0], .92; KEY_Y = LAP[1] + .130 * LS; TAP = .2438    # each hand hits a key on every half beat, one after the other
_r = random.Random(7); SPOT = {j: [(sd * _r.uniform(.26, .74), _r.uniform(1.66, 1.96)) for _ in range(12)] for j, sd in (("l", 1), ("r", -1))}
seat6 = lambda u: ([-4.22, 1.84, -1.0], -PI / 2)


def hand(side, u):
    """-> (x, z of the aim, height over the keys 0..1): down on its key at every tap, up and over to the next one in between."""
    k = (u - B1 - (0 if side == "r" else TAP / 2)) / TAP + 4; i = int(math.floor(k)); f = k - i; a, b = SPOT[side][i % 12], SPOT[side][(i + 1) % 12]; w = quad(clamp((f - .15) / .7)); return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, clamp(S(PI * f)) ** .8


def type_pose(u):
    p = {**SIT, "lLegP": 1.22, "rLegP": 1.22, "lean": .32 + .03 * S(u * 2.2), "headPitch": -.20 + .018 * S(TAU * u / .4877), "headYaw": .055 * S(u * 3.4), "headRoll": .02 * S(u * 2.6), "rootY": -1 + .012 * S(TAU * u / .4877)}
    for side in "lr":
        x, z, h = hand(side, u); want = KEY_Y - .08 + .36 * h; lo, hi = 1.6, 4.2                          # the fist's lowest corner goes exactly to the key
        for _ in range(16):
            y = (lo + hi) / 2; q = {**p, **arm_to(side, [x, y, z], (0, 0, .24))}; b = Actor("x", 0, 0, lambda _: q, seat6, SC); m = min(b.point(0, side + "sh", [i * .5, -1.65, j * .5])[1] for i in (-1, 1) for j in (-1, 1)); lo, hi = (y, hi) if m < want else (lo, y)
        p.update(arm_to(side, [x, y, z], (0, 0, .24)))
    return p


L = []
for p in bedroom(True, True):
    n, (x, y, z) = p.get("name", ""), p["pos"]
    if "parent" not in p and (n in ("left wall", "coving L", "skirting L", "shelf cord", "lamp cord", "socket") or (x < -5.6 and y > 4.8 and z < 2)):
        continue
    if p.get("id") == "chair":
        p["pos"] = [-4.05, y, -1.0]; p["rotY"] = PI / 2
    if n == "diffuser":
        p["color"] = "#5C5A66"; p.pop("glow", None)
    L.append(p)
ex = Set(); ex.model("laptop", LAP, scale=LS, rotY=PI / 2)
for i, (n, sc, ry) in enumerate((("book_blue", .92, .10), ("book_red", .86, -.14), ("book_green", .80, .22))):                   # the books: a pile of their own, a hand's width from the laptop
    ex.model(n, [-5.45, 2.6 + (0, .275, .50)[i], -2.93], scale=sc, rotY=PI / 2 + ry)
ex.model("can_green", [-5.35, 2.6, .72], scale=.95, rotY=2.2); ex.model("can_pink", [-5.8, 2.6, 1.1], scale=.95, rotY=1.4); ex.model("mug", [-5.0, 2.6, 1.15], scale=.9, rotY=2.4)
ex.box(6.78, 6.92, 8.95, 9.1, -7.6, 7.6, None, glow="#6B4BFF"); ex.P([1.15, 1.15, 1.15], [6.05, 5.62, 3.55], None, shape="sphere", glow="#FF9F5A"); ex.box(5.9, 6.2, 4.86, 5.1, 3.4, 3.7, "#3A2C20"); ex.model("ball", [5.6, .04, .2], scale=.8); ex.model("teddy", [4.6, .1, -3.2], scale=1.2, rotY=-1.2)
add(6, L + list(ex))
a = actor(6, "noob6", NOOB, type_pose, seat6)
for side in "lr":                                                          # the keys he hits light up
    for i in range(-3, 8):
        t = B1 + i * TAP + (0 if side == "r" else TAP / 2)
        if not 0 <= t < T - .02:
            continue
        c = np.mean([a.point(t, side + "sh", [i_ * .5, -1.65, j_ * .5]) for i_ in (-1, 1) for j_ in (-1, 1)], 0) - [OX[6], 0, 0]; low = sorted((a.point(t, side + "sh", [i_ * .5, -1.65, j_ * .5]) - [OX[6], 0, 0] for i_ in (-1, 1) for j_ in (-1, 1)), key=lambda q: q[1])[:2]; c = np.mean(low, 0)
        K = [(math.hypot(LAP[0] + LS * (z0 + z1) / 2 - .10 - c[0], LAP[2] - LS * (x0 + x1) / 2 - c[2]), n, x0, x1, z0, z1) for n, x0, x1, z0, z1 in layout()]
        for dist, n, x0, x1, z0, z1 in sorted(K)[:3]:
            props.append({"size": [round(LS * (z1 - z0) - .02, 4), .012, round(LS * (x1 - x0) - .02, 4)], "pos": [round(OX[6] + LAP[0] + LS * (z0 + z1) / 2, 4), round(KEY_Y + .008, 4), round(LAP[2] - LS * (x0 + x1) / 2, 4)], "glow": "#58C8FF", "show": [round(6 * T + t - .01, 4), round(6 * T + min(t + .11, T), 4)], "noShadow": True, "noCollide": True, "noContact": True})
shot(6, light(.44, "#8FA8F0", "#33406A", .35, "#8FB0FF", (.55, -.55, 1.0), .74, "#ACC9FF", .30, (-1, -.3, .1), exp=1.12))
lamp(6, [-7.6, 4.0, -1.0], "#6FA8FF", 1.35, 9); lamp(6, [5.4, 5.6, 4.0], "#FF9A55", .7, 8); lamp(6, [6.0, 8.0, -2.0], "#6A55FF", .55, 12)


# ================================================================== 7: dumbbells
def curl(u, c):
    d = abs((u - c + .4877 * 40) / .9754 % 1 - .5) * 2; return quad(d)      # 1 at beat c, 0 one beat later


def curl_pose(u):
    r, l = curl(u, B1), curl(u, B2); sh = .012 * S(u * 55)
    return {"rArmP": .12 + 1.95 * r, "rArmR": .24 - .10 * r + sh * r, "lArmP": .12 + 1.95 * l, "lArmR": .24 - .10 * l + sh * l, "lLegR": .13, "rLegR": .13, "rootY": -.03 - .05 * (r * l * 4), "lean": .05 - .11 * max(r, l),
            "tilt": .07 * (r - l), "twist": .08 * (l - r), "headRoll": .05 * (l - r) + sh, "headPitch": .02 + .05 * max(r, l) + sh * .6, "headYaw": .03 * (r - l)}


a = actor(7, "noob7", {**NOOB, "accessories": [SCARF, {"file": D + "headband.glb", "joint": "neck", "at": [0, 0, 0]}]}, curl_pose, lambda u: ([0, 0, 0], 0))
for j in ("rsh", "lsh"):
    held(7, a, "dumbbell", joint=j, turn=lambda u: R.from_euler("y", PI / 2), local=True, scale=SC * 1.0)
add(7, gym())
v = []
for i in range(int(T * 60) + 2):                                           # the punch bag still swinging on its chain
    u = i / 60; v += [round(float(x), 4) for x in (4.3 + OX[7], 9.9, -3.6, *R.from_euler("zx", [.13 * S(TAU * u / 1.95 + .6), .05 * S(TAU * u / 1.95)]).as_quat())]
props.append({"model": D + "punchbag.glb", "scale": 1.0, "pos": v[:3], "bake": {"t0": round(7 * T, 4), "fps": 60, "v": v}, "show": list(WIN[7]), "noCollide": True})
for i in range(7):                                                         # sweat
    t0 = (B1, B2, B3)[i % 3] - .05 + .02 * i; sd = (-1, 1)[i % 2]; v = []
    for f in range(int(T * 60) + 2):
        d = f / 60 - t0; d = max(0, d); p0 = np.array([sd * .5, 4.0, .15]); q = p0 + [sd * (1.0 + .2 * i) * d, 2.6 * d - 9 * d * d, .4 * d]; v += [round(float(x), 4) for x in (q[0] + OX[7], q[1], q[2], 0, 0, 0, 1)]
    props.append({"size": [.09, .13, .09], "shape": "sphere", "color": "#CFEBFF", "pos": v[:3], "bake": {"t0": round(7 * T, 4), "fps": 60, "v": v}, "show": [round(7 * T + t0, 4), round(min(8 * T, 7 * T + t0 + .6), 4)], "noCollide": True, "noShadow": True})
shot(7, light(.72, "#D5DBF2", "#6A6472", 1.35, "#FFE3C4", (-.35, -1, -.35), .32, "#FFD9C9", .8, (.3, -.4, 1.0), exp=1.0))
lamp(7, [0, 8.6, -.5], "#FFE8CC", .6, 14); lamp(7, [-5, 8, -5], "#FF3D6E", .8, 13); lamp(7, [6, 8, -1], "#3D7BFF", .8, 13)

bed_scene(9, True)
shot(9, light(.42, "#8FA6F0", "#2B3358", .95, "#A9C0FF", (.42, -.52, 1.0), .30, "#A9BBF4", .35, exp=1.06))
lamp(9, [-1.0, 5.4, -6.4], "#9DB8FF", .5, 12)

ids = {p.get("id") for p in props}; props = [p for p in props if "parent" not in p or p["parent"] in ids]     # children of things taken away
shots.sort(key=lambda s: s["start"])
script = {"fps": 60, "duration": round(DUR, 4), "mainCharacter": "noob0", "cullWindows": True, "captions": False, "autoFrame": False, "transitions": False, "handheld": 0, "sway": 0, "ease": "linear", "propSpecular": 0.03,
          "environment": {"ground": "#4A4F48", "groundY": -.9, "sky": ["#4E9BE0", "#CFE6F2"]}, "lighting": "skit",
          "lightingOverrides": {"fog": [140, 700], "specular": 0, "shadowDarkness": .22, "vignette": 1.5, "contrast": 1.06, "bloom": {"threshold": .72, "weight": .42}, "glow": .55, "glowChars": False, "dof": {"fStop": 5.6, "focalLength": 50},
                                "grade": {"globalSaturation": 6, "shadowsHue": 30, "shadowsDensity": 6, "highlightsHue": 40, "highlightsDensity": 8}},
          "characters": chars, "actions": actions, "moves": moves, "shots": shots, "lights": lights, "props": props}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": round(DUR, 4), "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", SONG, "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)     # the song as it is, start to end
print(f"{DUR:.3f} s, {N} shots of {T:.4f} s, {len(props)} props, {len(chars)} characters, {os.path.getsize(os.path.join(HERE, 'script.json')) // 1024} KB")
