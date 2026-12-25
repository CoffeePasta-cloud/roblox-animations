"""A noob's daily life: ten shots of the same length over the user's song, the camera bolted to his head ("headLock"), so the head never moves
in the picture and the world swings round it. His face is -_- (assets/faces/meh.png, the user's) from start to end.

  0 wakes up  1 brushes his teeth  2 breakfast  3 walks to school  4 schoolwork  5 walks home  6 codes (seen from the laptop)  7 dumbbells  8 dinner  9 sleeps
123 BPM: a shot is three beats, and the beats fall 0.36, 0.85 and 1.34 s into every shot (B1, B2, B3). Shot 9 is shot 0 backwards, so the video loops.

Run (repo root): .venv/bin/python shorts/daily-life/build_script.py && scripts/render-parallel.sh shorts/daily-life"""
import hashlib
import json
import math
import os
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
from sets.daily import Set, bathroom, bus, gym, place, street  # noqa: E402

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
NOOB = {"outfit": False, "accessories": [], "face": "meh"}
UNIFORM = {"outfit": "maleStudent", "face": "meh", "colors": {"head": SKIN, "arms": SKIN, "legs": SKIN, "skin": SKIN},
           "accessories": [{"file": D + "backpack.glb", "joint": "root", "at": [0, 0, 0]}]}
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
    drop = ("blanket", "fold shadow line")
    L = []
    for p in BR.PROPS:
        p, n = dict(p), p.get("name", "")
        if any(n.startswith(d) for d in drop) or n in ("rug rib", "pillow green"):
            continue
        if n == "sky glow":
            p = {"model": D + ("sky_night" if night else "sky_day") + ".glb", "pos": [5.5, 9.0, -25.8], "scale": .62, "glow": True, "noShadow": True}
        elif night and p.get("flat"):
            c = p["color"]; p["color"] = "#" + "".join(f"{int(int(c[i:i + 2], 16) * f):02x}" for i, f in ((1, .16), (3, .22), (5, .42)))
        elif n == "diffuser" and not code:
            p = {**p, "color": "#CFC6B2"}; p.pop("glow")
        elif n == "sheet":
            p["size"][0] = 5.4; p["pos"][0] = BR.MX0 + 2.75
        elif n == "pillow white":
            p["pos"] = [BR.MX0 + 0.98, BR.MT + 0.25, -5.35]; p["size"] = [1.7, .72, 2.7]
        L.append(p)
    return L


BED_TOP, HIP_X, BED_Z = BR.MT + 0.08, -2.35, -5.45


def rise(u):                               # 0 asleep on his side .. 1 sitting up
    return seg(u, 0.38, 0.82, lambda x: out_back(quad(x), 1.1))


def wake_pose(u):
    r = rise(u); q = clamp(r)
    asleep = {"tilt": PI / 2 + 0.012 * S(u * 6), "lLegP": .34, "rLegP": .12, "lArmP": 1.35, "lArmR": -.42, "lArmZ": .25, "rArmP": 1.62, "rArmR": -.1, "rArmX": .62, "rArmZ": .35, "headRoll": .05}
    up = {"tilt": 0, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": .75, "lArmR": .12, "rArmP": .75, "rArmR": .12, "headRoll": 0}
    p = mix(asleep, up, q); p["tilt"] = asleep["tilt"] * (1 - r)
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


def wake_pos(u):
    p = wake_pose(u); return [HIP_X - SC * S(p["tilt"]) * 1.0, BED_TOP - low_point(p) + .01, BED_Z], 0.0


def ironed(F):
    """Takes the zigzag of the grid out of the sheet's folds and hem."""
    P = np.array(F).reshape(CLOTH["nx"], CLOTH["nz"], 3)
    for _ in range(2):
        for ax in (0, 1):
            Q_ = np.moveaxis(P, ax, 0); Q_[1:-1] = (Q_[:-2] + 2 * Q_[1:-1] + Q_[2:]) / 4
    y = P[..., 1]; P[..., 1] = np.where(y > 4.2, 4.2 + .3 * np.tanh((y - 4.2) / .3), y)     # it flies up to his chin, never over his face
    return P.ravel().tolist()


def bed_scene(k, night):
    rev = (lambda u: clamp(T - u, 0, T)) if night else (lambda u: u)
    a = actor(k, f"noob{k}", NOOB, lambda u: wake_pose(rev(u)), lambda u: wake_pos(rev(u)))
    add(k, bedroom(night))
    key = hashlib.md5((open(os.path.join(ROOT, "tools", "cloth.py")).read() + repr([(round(u, 3), wake_pose(u), wake_pos(u)) for u in np.linspace(0, T, 24)]) + repr(CLOTH)).encode()).hexdigest()[:12]
    f = os.path.join(HERE, "build", f"cloth_{key}.json")
    if not os.path.exists(f):
        b = Actor("x", 0, T, wake_pose, wake_pos, SC); json.dump(simulate(lambda u: b.boxes(u), T, **CLOTH), open(f, "w"))
    V = [ironed(F) for F in json.load(open(f))]; V = V[::-1] if night else V
    props.append({"cloth": {"nx": CLOTH["nx"], "nz": CLOTH["nz"], "t0": round(k * T + (T - (len(V) - 1) / 30 if night else 0), 4), "fps": 30,
                            "v": [[round(v + (OX[k] if i % 3 == 0 else 0), 3) for i, v in enumerate(F)] for F in V]}, "color": "#4A6FB5", "show": list(WIN[k])})
    return a


CLOTH = {"x0": -3.05, "x1": 0.25, "z0": -7.7, "z1": -2.1, "drop": 4.4, "top": BR.MT + .02, "bed": (-6.0, BR.MX1 + .1, -8.2, -3.5), "nx": 27, "nz": 44, "zmin": -7.78}

bed_scene(0, False)
shot(0, light(.60, "#F2DDBB", "#94785A", 1.9, "#FFC27A", (.42, -.52, 1.0), .22, "#D9D2C6", .3, exp=1.0))
lamp(0, [-1.0, 5.4, -6.4], "#FFD9A0", .55, 12)


# ================================================================== 1: teeth, a tired green tube light
def brush_x(u):
    return .17 * S(TAU * (u - B1) / .2438 + PI / 2)                          # two strokes a beat


def brush_pose(u):
    x = brush_x(u); y = .05 * S(TAU * u / .9756)
    return {**arm_to("r", [-.86 + x, 4.13 + y, 1.12]), "lArmP": .62 + .03 * S(u * 5), "lArmR": .04, "lean": .05, "headYaw": -.045 * x / .17, "headRoll": .035 * x / .17 + .03 * S(u * 4.3), "headPitch": -.03 + .02 * S(u * 6.4),
            "twist": .05 * x / .17, "tilt": -.02 * x / .17, "rootY": .025 * abs(S(TAU * u / .4877))}


a = actor(1, "noob1", {**NOOB, "accessories": [{"file": D + "foam.glb", "joint": "neck", "at": [0, .25, .63], "scale": .95}]}, brush_pose, lambda u: ([0, 0, 0], 0))
M = np.array([-.04, 4.27, .96])                                             # the brush head at his mouth (torso frame)


def brush_turn(u):
    h = fist(brush_pose(u)); d = M + [brush_x(u) * .75, 0, 0] - h; d /= np.linalg.norm(d); y = np.cross([0, 0, 1.0], d); y /= np.linalg.norm(y); z = np.cross(d, y)   # bristles to his teeth
    return R.from_matrix(np.stack([d, y, z], 1))


held(1, a, "toothbrush", turn=brush_turn, scale=SC * 1.12, off=(.40, 0, 0))
add(1, bathroom())
shot(1, light(.30, "#A6E0A6", "#4A6A50", .34, "#C8FFC8", (-.25, -1, .25), .34, "#D2F2C4", .35, exp=.74))
lamp(1, [0, 7.6, -1.6], "#B4FFB0", .75, 15); lamp(1, [0, 4.6, 4.4], "#A6F0AE", .28, 7)


# ================================================================== 2 and 8: the table
NX, NZ, SEAT, FX, FZ = -1.0, -2.2, 1.77, 2.08, 1.8
MOUTH = [0, 4.27, .62]


def table(k, food, night):
    L, keep = [], set()
    for p in dining_room():
        if p.get("id", "").startswith("dr_c") or p.get("parent", "").startswith("dr_c"):
            continue
        x, y, z = p["pos"]
        if 3.24 < y < 4.9 and abs(x + 1) < 6 and abs(z - .5) < 2.4 and max(p["size"]) < 3:     # toys and mats
            continue
        p = dict(p)
        if night and z < -13.4:
            c = p.get("color", "#888888"); p["color"] = "#" + "".join(f"{int(int(c[i:i + 2], 16) * f):02x}" for i, f in ((1, .14), (3, .18), (5, .34)))
        L.append(p)
    st = Set()
    for x, z, yaw in ((NX, NZ, 0), (NX - FX, NZ - FZ, .30), (NX + FX, NZ - FZ, -.30)):   # chairs under everyone
        c, w_ = Set(), 1.5 if x == NX else 1.96; c.P([w_ + .06, .4, 1.9], [0, 1.95, 0], "#D8CDBE", noCollide=True); c.P([w_, 2.5 if x != NX else 1.6, .35], [0, 3.3 if x != NX else 2.85, -.82], "#CBBFAF", rotX=-.08); [c.P([.2, 1.8, .2], [sx * .8, .9, sz * .75], "#5C4635") for sx in (-1, 1) for sz in (-1, 1)]
        st += place(c, x, 0, z, yaw)
    for n, x, z, kw in food:
        st.model(n, [x, 3.27, z], **kw)
    if night:
        st.model("sky_night", [-2, 12, -34], scale=.9, glow=True, noShadow=True)
    add(k, L + list(st))


def eat_pose(u, side="r", up=(B1, B3), plate=(-.34, 3.22, 1.36), hold=(-.72, 3.98, 1.17)):
    """Food to the mouth on beats 1 and 3, down to the plate on beat 2; he chews in between."""
    w = path(u, [(-.13, 0.0), (up[0] - .03, 1.0), (up[0] + .12, 1.0), (B2, 0.0), (up[1] - .03, 1.0), (up[1] + .2, 1.0)])
    tgt = np.array(plate) + (np.array(hold) - plate) * w + [0, .22 * S(PI * w), 0]
    chew = seg(u, up[0] + .05, up[0] + .15) * S(TAU * (u - up[0]) / .2438)
    return w, {**SIT, **arm_to(side, tgt), "lean": .03 + .07 * (1 - w), "headPitch": .10 * (1 - w) + .022 * chew, "headRoll": .02 * S(u * 5), "twist": .05 * (1 - w), "rootY": -1 + .018 * chew, "lArmP": 1.40 + .02 * chew, "lArmR": -.26}


def utensil_turn(pose, w, joint="rsh", rest=(.55, -.62, .35), mouth=(0, 4.27, .62)):
    """The fork points at his mouth when it is up, down at the plate when it is not."""
    def f(u):
        h = fist(pose(u), joint); k = w(u)
        a_ = np.array(mouth) + [0, 0, .06] - h; a_ /= np.linalg.norm(a_); b_ = np.array(rest); b_ /= np.linalg.norm(b_)
        d = a_ * k + b_ * (1 - k) + np.array([0, .25, 0]) * S(PI * k); d /= np.linalg.norm(d); x = np.cross(d, [0, .2, 1.0]); x /= np.linalg.norm(x); return R.from_matrix(np.stack([x, d, np.cross(x, d)], 1))
    return f


def eater(k, tool, look=NOOB):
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
p = a.held({"model": D + "newspaper.glb", "scale": .92, "show": list(WIN[2])}, "rsh", grip=(0, -1.5, 0), turn=lambda u: Q(-.25, PI, 0), off=(1.1, 0, -.18)); props.append(p)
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
b = bus(); b[0]["keys"] = [{"t": round(3 * T, 4), "pos": [7.4, 5.0, -52], "ease": "linear"}, {"t": round(4 * T, 4), "pos": [7.4, 5.0, 14], "ease": "linear"}]; b[0]["pos"] = [7.4, 5.0, -52]
add(3, b)
shot(3, light(.72, "#E4EEF8", "#A9B08A", 1.7, "#FFE9C0", (.55, -.75, .55), .28, "#FFFFFF", .4, exp=1.05))

a = actor(5, "noob5", UNIFORM, walk(3.0, .4877, .38, .30, .20, .085, .10), lambda u: ([.35 * S(u * 2.2), 0, -5 + 3.0 * u], .06 * S(u * 2.2 + 1)))
st = street("sunset"); Rn = np.random.default_rng(5)
for p in st:
    if "leaf" in p:                                                        # leaves tumbling down
        f = p.pop("leaf"); x, y, z = p["pos"]; v = []
        for i in range(int(T * 60) + 2):
            t = i / 60; q = R.from_euler("xyz", [f + 5 * t, 2 * f + 3 * t, 4 * t]).as_quat(); v += [round(float(w), 4) for w in (x + OX[5] + .5 * S(3 * t + f), max(.1, y - 2.2 * t), z + 1.2 * t, *q)]
        p["bake"] = {"t0": round(5 * T, 4), "fps": 60, "v": v}; p["pos"] = [x + OX[5], y, z]
add(5, st)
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
cls += [{"size": [1.0, .16, .8], "pos": [CX - 1.12, 2.79, 1.35], "color": "#3E6FB0", "rotY": .2, "noCollide": True}, {"size": [.95, .14, .75], "pos": [CX - 1.1, 2.94, 1.35], "color": "#D8A32B", "rotY": -.1, "noCollide": True},
        {"size": [.42, .16, .9], "pos": [CX + 1.2, 2.79, 1.6], "color": "#D9432F", "rotY": .15, "noCollide": True}]
add(4, cls)
a = actor(4, "noob4", {**UNIFORM, "accessories": [], "pencil": {"hand": "r", "length": .95, "surface": 2.75, "lean": -.3}}, write_pose, lambda u: ([CX, 1.47, CZ], PI))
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
def type_pose(u):
    k = lambda f, p: max(0, S(TAU * u * f + p)); lh, rh = .10 * k(4.1, 0), .10 * k(4.1, 2.6); e = seg(u, B3 - .12, B3) * (1 - seg(u, B3 + .03, B3 + .1))   # enter!
    return {**SIT, **arm_to("l", [.42 + .13 * S(u * 9), 2.86 + lh, 1.45]), **arm_to("r", [-.42 + .13 * S(u * 7 + 1) - .1 * e, 2.86 + rh + .55 * e, 1.45]), "lean": .12 + .03 * S(u * 2.2), "headPitch": .02 + .018 * S(TAU * u / .4877), "headYaw": .055 * S(u * 3.4), "headRoll": .02 * S(u * 2.6),
            "rootY": -1 + .012 * S(TAU * u / .4877)}


L = []
for p in bedroom(True, True):
    n, (x, y, z) = p.get("name", ""), p["pos"]
    if "parent" not in p and (n in ("left wall", "coving L", "skirting L", "shelf cord", "lamp cord", "mug", "coaster", "coffee", "mug handle", "pen", "socket") or (x < -5.6 and y > 4.8 and z < 2) or p.get("id") == "nb") or p.get("parent") == "nb" or p.get("parent") == "pf":
        continue
    if p.get("id") == "chair":
        p["pos"] = [-4.05, y, -1.0]; p["rotY"] = PI / 2
    if n == "diffuser":
        p["color"] = "#5C5A66"; p.pop("glow", None)
    L.append(p)
ex = Set(); ex.model("laptop", [-6.42, 2.6, -1.0], scale=.92, rotY=PI / 2)
for i, (x, z, c) in enumerate(((-5.55, .55, "#3BD16F"), (-5.95, .95, "#3BD16F"), (-5.3, -2.55, "#E23B6E"))):
    ex.P([.4, .85, .4], [x, 3.03, z], c, shape="cylinder"); ex.P([.41, .2, .41], [x, 3.05, z], "#14161B", shape="cylinder"); ex.P([.34, .05, .34], [x, 3.47, z], "#D5D9DE", shape="cylinder")
ex.box(6.8, 6.92, 8.7, 8.85, -7.6, 7.6, None, glow="#5B4BFF"); ex.P([1.0, 1.0, 1.0], [6.0, 5.5, 4.2], None, shape="sphere", glow="#FF9F5A"); ex.box(5.9, 6.1, 4.86, 5.05, 4.1, 4.3, "#3A2C20")
add(6, L + list(ex))
actor(6, "noob6", NOOB, type_pose, lambda u: ([-4.15, 1.52, -1.0], -PI / 2))
shot(6, light(.44, "#8FA8F0", "#33406A", .35, "#8FB0FF", (.55, -.55, 1.0), .74, "#ACC9FF", .30, (-1, -.3, .1), exp=1.12))
lamp(6, [-7.6, 4.0, -1.0], "#6FA8FF", 1.35, 9); lamp(6, [5.4, 5.6, 4.0], "#FF9A55", .7, 8); lamp(6, [6.0, 8.0, -2.0], "#6A55FF", .55, 12)
OVER = [{"start": round(6 * T, 4), "end": round(7 * T, 4), "image": D + "code.png", "alpha": .34, "clear": [540, 830, 330, 330, .06], "y": [0, -520], "mode": "screen"}]


# ================================================================== 7: dumbbells
def curl(u, c):
    d = abs((u - c + .4877 * 40) / .9754 % 1 - .5) * 2; return quad(d)      # 1 at beat c, 0 one beat later


def curl_pose(u):
    r, l = curl(u, B1), curl(u, B2); sh = .012 * S(u * 55)
    return {"rArmP": .12 + 1.95 * r, "rArmR": .24 - .10 * r + sh * r, "lArmP": .12 + 1.95 * l, "lArmR": .24 - .10 * l + sh * l, "lLegR": .13, "rLegR": .13, "rootY": -.03 - .05 * (r * l * 4), "lean": .05 - .11 * max(r, l),
            "tilt": .07 * (r - l), "twist": .08 * (l - r), "headRoll": .05 * (l - r) + sh, "headPitch": .02 + .05 * max(r, l) + sh * .6, "headYaw": .03 * (r - l)}


a = actor(7, "noob7", {**NOOB, "accessories": [{"file": D + "headband.glb", "joint": "neck", "at": [0, 0, 0]}]}, curl_pose, lambda u: ([0, 0, 0], 0))
for j in ("rsh", "lsh"):
    held(7, a, "dumbbell", joint=j, turn=lambda u: R.from_euler("y", PI / 2), local=True, scale=SC * 1.0)
add(7, gym())
v1, v2 = [], []
for i in range(int(T * 60) + 2):                                           # the punch bag still swinging
    u = i / 60; q = R.from_euler("zx", [.13 * S(TAU * u / 1.95 + .6), .05 * S(TAU * u / 1.95)]); pv = np.array([4.1 + OX[7], 10.0, -3.0])
    for v, dy in ((v1, -5.0), (v2, -1.6)):
        v += [round(float(x), 4) for x in (*(pv + q.apply([0, dy, 0])), *q.as_quat())]
for v, size, c in ((v1, [1.7, 4.0, 1.7], "#B8332B"), (v2, [.12, 3.0, .12], "#8F949B")):
    props.append({"size": size, "shape": "cylinder", "color": c, "pos": v[:3], "bake": {"t0": round(7 * T, 4), "fps": 60, "v": v}, "show": list(WIN[7]), "noCollide": True})
for i in range(7):                                                         # sweat
    t0 = (B1, B2, B3)[i % 3] - .05 + .02 * i; sd = (-1, 1)[i % 2]; v = []
    for f in range(int(T * 60) + 2):
        d = f / 60 - t0; d = max(0, d); p0 = np.array([sd * .5, 4.0, .15]); q = p0 + [sd * (1.0 + .2 * i) * d, 2.6 * d - 9 * d * d, .4 * d]; v += [round(float(x), 4) for x in (q[0] + OX[7], q[1], q[2], 0, 0, 0, 1)]
    props.append({"size": [.09, .13, .09], "shape": "sphere", "color": "#CFEBFF", "pos": v[:3], "bake": {"t0": round(7 * T, 4), "fps": 60, "v": v}, "show": [round(7 * T + t0, 4), round(min(8 * T, 7 * T + t0 + .6), 4)], "noCollide": True, "noShadow": True})
shot(7, light(.72, "#D5DBF2", "#6A6472", 1.35, "#FFE3C4", (-.35, -1, -.35), .32, "#FFD9C9", .8, (.3, -.4, 1.0), exp=1.0))
lamp(7, [0, 8.6, -.5], "#FFE8CC", .6, 14); lamp(7, [-5, 8, -5], "#FF3D6E", .8, 13); lamp(7, [6, 8, -1], "#3D7BFF", .8, 13)

bed_scene(9, True)
shot(9, light(.42, "#8FA6F0", "#2B3358", .95, "#A9C0FF", (.42, -.52, 1.0), .20, "#8FA8F0", .35, exp=.92))
lamp(9, [-1.0, 5.4, -6.4], "#9DB8FF", .5, 12)

ids = {p.get("id") for p in props}; props = [p for p in props if "parent" not in p or p["parent"] in ids]     # children of things taken away
shots.sort(key=lambda s: s["start"])
script = {"fps": 60, "duration": round(DUR, 4), "mainCharacter": "noob0", "cullWindows": True, "captions": False, "autoFrame": False, "transitions": False, "handheld": 0, "sway": 0, "ease": "linear", "propSpecular": 0.03,
          "environment": {"ground": "#4A4F48", "groundY": -.9, "sky": ["#4E9BE0", "#CFE6F2"]}, "lighting": "skit",
          "lightingOverrides": {"fog": [140, 700], "specular": 0, "shadowDarkness": .22, "vignette": 1.5, "contrast": 1.06, "bloom": {"threshold": .85, "weight": .25}, "glow": .45, "glowChars": False, "dof": {"fStop": 5.6, "focalLength": 50},
                                "grade": {"globalSaturation": 6, "shadowsHue": 30, "shadowsDensity": 6, "highlightsHue": 40, "highlightsDensity": 8}},
          "characters": chars, "actions": actions, "moves": moves, "shots": shots, "lights": lights, "overlays": OVER, "props": props}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": round(DUR, 4), "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", SONG, "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)     # the song as it is, start to end
print(f"{DUR:.3f} s, {N} shots of {T:.4f} s, {len(props)} props, {len(chars)} characters, {os.path.getsize(os.path.join(HERE, 'script.json')) // 1024} KB")
