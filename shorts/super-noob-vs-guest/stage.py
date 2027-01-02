"""Shared stage for scenes 2-7 of Super Noob vs Super Guest (scene 1 has its own build_script.py). One Scene = one folder in scenes/ with its own script.json,
timeline and sound; make_episode.py joins them. Every time is in seconds from the start of the scene.
    from stage import *
    s = Scene("s02_cereal", env={...}); s.shot(2.0, (pos, target, fov), ...); s.act(...); s.finish()"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as Rot

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
os.chdir(ROOT); sys.path[:0] = [ROOT, HERE]
from characters import cast  # noqa
from sets.city.cape import BACK, LEN, TOP  # noqa
from sets.city.mats import jmesh  # noqa
from sets.city.pbr import MATS  # noqa

PI, PV, F12 = math.pi, .4, 1 / 12
SR = 44100
r3 = lambda v: [round(float(x), 3) for x in v]
yaw = lambda a, b: math.atan2(b[0] - a[0], b[-1] - a[-1])
skin = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
WORDS = json.load(open(f"{HERE}/sounds/raw/words.json"))
# the spoken lines: file, from, to (s in the file), the words as they are written on screen
VOICE = {k: v for k, v in {
    "too_good": ("noob", 0, 2.3, "He thinks he's too good to talk to us."), "laughing": ("noob", 3.2, 5.0, "Is he... laughing at me?"), "only_one": ("noob", 6.05, 7.2, "You're the only one."),
    "look_at_me": ("noob", 8.1, 11.75, "Did you see how he looked at me? From up there? Like I'm a bug."), "hate": ("noob", 12.45, 14.05, "Yeah. I hate him."), "what_for": ("noob", 14.85, 15.9, "What do you want for it?"),
    "stand_back": ("noob", 16.82, 17.9, "Stand back!"), "welcome": ("noob", 18.5, 19.4, "You're welcome!"), "nobody_saw": ("noob", 20.1, 21.35, "Nobody saw that."), "tablecloth": ("noob", 22.07, 23.27, "A tablecloth?!"),
    "only_him": ("noob", 24.0, 28.6, "They only see him. As long as he's up there, nobody will ever see me."),
    "ran_first": ("hood", .08, 2.5, "You ran in first. I saw that."), "hate_him": ("hood", 3.63, 5.3, "You hate him, don't you?"), "so_do_i": ("hood", 6.22, 7.45, "So do I."),
    "blox": ("hood", 8.23, 12.95, "It's called a blox. Whoever it circles gets strong."), "nothing": ("hood", 13.82, 17.7, "Nothing. Go be a hero too. Be a better one."),
    "beaten": ("news", .15, 4.3, "Nobody has ever beaten Super Guest. That's why he's our hero!"), "never_says": ("news", 5.2, 8.35, "He never says a word. So cool."),
    "cat_news": ("news", 9.36, 15.5, "Super Guest saved a cat today! In other news, a man with a tablecloth destroyed a park."), "missing": ("news", 16.42, 18.2, "One grandma is missing."),
    "picture": ("girl", 0, 1.5, "Can you take our picture?"), "aww": ("girl", 2.57, 4.0, "Awww!"), "grandma": ("grandson", 1.36, 2.4, "...Grandma?")}.items()}
WH = {k: "#FFFFFF" for k in ("head", "arms", "torso", "legs", "skin")}


def ease(k, x):
    x = min(1, max(0, x))
    if k in ("linear",): return x
    if k == "in": return x * x
    if k == "out": return 1 - (1 - x) ** 2
    if k == "step": return 1.0 if x >= 1 else 0.0
    if k == "outBack": return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2
    return 2 * x * x if x < .5 else 1 - 2 * (1 - x) ** 2


def cape(keys, blue=False):
    """keys: [(t, how far it blows back: .2 hangs, .6 breeze, 2 flying)]"""
    n = "cape_blue" if blue else "cape"
    return [{"file": f"/assets/city/{n}_clasp.glb", "joint": "root", "at": [0, 0, 0]},
            {"file": f"/assets/city/{n}.glb", "joint": "root", "at": [0, 0, 0], "wind": {"top": TOP, "len": LEN, "back": BACK, "rate": 1.3, "cape": [[t, a, .30 if a > .5 else .16, .12] for t, a in keys]}}]


def noob(hero=None, **k):
    """the noob; hero = the cape's keys once he wears it"""
    return {"outfit": False, "face": "decal_9", "faceY": .06, "bob": False, "accessories": [*(cape(hero) if hero else []), *k.pop("extra", [])], **k}


def guest(keys=((0, .5),), **k):
    """Super Guest: never talks, always the same smile"""
    return {"outfit": "/assets/clothing/guest_male.png", "body": "male", "colors": WH, "face": "old_smile", "bob": False, "autoWalk": False,
            "accessories": [{"file": "/assets/accessories/guest_cap.glb", "joint": "neck", "top": 5.38, "offset": [0, 0, .165], "rotY": PI / 2}, *cape(keys, True), *k.pop("extra", [])], **k}


def person(kind, **k):
    """passers-by: name -> look"""
    x = k.pop("extra", [])
    L = {"girl": lambda: {"outfit": "femaleStudent", "body": "female", "face": "tongue", "colors": skin("#EAB892"), "accessories": ["blondeHair"]},
         "boy": lambda: {"outfit": "maleStudent", "face": "decal_72", "colors": skin("#D9A077"), "accessories": ["coolHair"]},
         "man": lambda: {"outfit": "/assets/clothing/city_seller.png", "face": "decal_94", "colors": skin("#CC8E69"), "accessories": [{"preset": "shortHair", "color": "#2B2320"}]},
         "dad": lambda: {**cast.dad(), "face": "decal_43"}, "teacher": lambda: {"outfit": "teacher", "body": "female", "face": "chuckles", "colors": skin("#EAB892"), "accessories": ["longHair"]},
         "news": lambda: {"outfit": "teacher", "body": "female", "face": "chuckles", "colors": skin("#D9A077"), "accessories": ["blackHair"]}, "woman": lambda: {"outfit": "femaleStudent", "body": "female", "face": "decal_94", "colors": skin("#C68863"), "accessories": ["blackHair"]},
         "grandpa": lambda: {**cast.grandpa(), "face": "decal_72"}, "granny": lambda: cast.granny(), "barista": lambda: {"outfit": "/assets/clothing/city_barista.png", "face": "decal_72", "colors": skin("#CC8E69"), "accessories": [{"preset": "shortHair", "color": "#6E4A2C"}]},
         "kid": lambda: {"outfit": "/assets/clothing/city_kid.png", "face": "decal_72", "scale": .66, "headScale": 1.3, "colors": skin("#D9A077"), "accessories": [{"preset": "shortHair", "color": "#5B3A24"}]},
         "littlegirl": lambda: {"outfit": "femaleStudent", "body": "female", "scale": .66, "headScale": 1.3, "face": "decal_72", "colors": skin("#EAB892"), "accessories": ["blondeHair"]},
         "grandson": lambda: {"outfit": "/assets/clothing/jersey.png", "face": "decal_72", "scale": .8, "headScale": 1.15, "colors": skin("#EAB892"), "accessories": [{"preset": "shortHair", "color": "#B98A4E"}]}}[kind]()
    L["accessories"] = [*L["accessories"], *x]; return {**L, "bob": False, **k}


STAND = {"lean": 0, "plant": 0, "tilt": 0, "twist": 0, "headPitch": 0, "headYaw": 0, "headRoll": 0, "lArmR": .12, "rArmR": .12, "lArmP": .05, "rArmP": .05, "rLegR": .04, "lLegR": .04, "lLegP": 0, "rLegP": 0, "lArmX": 0, "rArmX": 0, "lArmY": 0, "rArmY": 0, "lArmZ": 0, "rArmZ": 0, "rootY": 0, "lLegY": 0, "rLegY": 0, "lLegZ": 0, "rLegZ": 0}
SIT = {"rootY": -1, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": .6, "rArmP": .6}
FLOAT = {"lArmP": .12, "rArmP": .12, "lArmR": .30, "rArmR": .30, "lLegP": .14, "rLegP": -.18, "lLegR": .05, "rLegR": .05, "headPitch": .14, "lean": .06}
FLY = {"lean": 1.05, "rArmP": 3.05, "rArmR": -.05, "lArmP": -.1, "lArmR": .15, "lLegP": .04, "rLegP": -.06, "headPitch": -.80, "headYaw": 0}
OK1 = {"rArmP": 1.25, "rArmR": .05, "headRoll": 0}                                                             # Super Guest's OK sign: points at you, tips his head, thumb up
OK2 = {"rArmP": 1.35, "rArmR": .22, "headRoll": .26}


class Scene:
    def __init__(s, name, sky="day", key=3.6, key_dir=(.62, -1, .5), key_color=None, env_i=1.3, exposure=1.1, fog=(150, 460), ground="#9AA08C", main="noob", shadow=40, glow=.22, size=(1920, 1080), **light):
        s.name, s.now, s.main = name, 0.0, main
        s.shots, s.actions, s.moves, s.props, s.chars, s.bits, s.shakes, s.blurs, s.lights, s.lines, s.snd, s.beats = [], [], [], [], {}, [], [], [], [], [], [], {}
        s.R = random.Random(sum(map(ord, name)))
        sk = {"day": ("/assets/backgrounds/sky_day.jpg", ["#4E93E0", "#DCEBF7"]), "gold": ("/assets/backgrounds/sky_gold.jpg", ["#E8A25C", "#F7D9A8"])}.get(sky, (None, [sky, sky]))
        L = {"fog": list(fog), "key": 2.05, "keyDir": list(key_dir), "ambient": .72, "vignette": 1.0, "bloom": {"threshold": .82, "weight": .28}, "glow": glow, "shadowDarkness": .26, "grain": 2, "dof": None, **({"keyColor": key_color} if key_color else {}), **light}
        s.base = {"size": list(size), "fps": 60, "captions": True, "captionStyle": "wide", "lighting": "skit", "mainCharacter": main, "autoFrame": False, "transitions": False, "ease": "quad", "propSpecular": 0, "talkFace": False, "charFps": 12, "faces": {"old_smile": "/assets/face.png"}, "shadowBox": shadow,
                  "environment": {"ground": ground, "groundY": -1.5, **({"skyImage": sk[0]} if sk[0] else {}), "sky": sk[1]}, "lightingOverrides": L,
                  "pbr": {"env": "/assets/env/city_day.env", "envIntensity": env_i, "toneMapping": "aces", "exposure": exposure, "contrast": 1.12, "key": key, "hemi": 0, "fill": 0, "rim": 0, "shadow": {"type": "pcf", "normalBias": .06, "bias": .002, "darkness": 0}, "mats": MATS}}

    # ---- camera: a = (pos, target, fov[, roll]); more than one = keys spread evenly, or (u, pos, target, fov[, roll]) with u in seconds
    def shot(s, name, dur, *a, focus=None, ease="quad", hh=.25, **k):
        t0 = round(s.now, 4); s.now = round(s.now + dur, 4); s.beats[name] = (t0, s.now)
        ks = [q if isinstance(q[0], (int, float)) else (dur * i / max(1, len(a) - 1), *q) for i, q in enumerate(a)]
        s.shots.append({"start": t0, "type": "medium", "focus": focus or [0, 3, 0], "move": "static", "follow": False, "noHide": True, "handheld": hh, "pos": r3(ks[0][1]), "target": r3(ks[0][2]), "fov": ks[0][3],
                        "keys": [{"t": round(t0 + q[0], 4), "pos": r3(q[1]), "target": r3(q[2]), "fov": q[3], "roll": round(math.radians(q[4]), 4) if len(q) > 4 else 0, "ease": ease} for q in ks], **k})
        return t0

    def act(s, c, a, b, anim=None, **k):
        s.actions.append({"char": c, "start": round(a, 4), "end": round(b, 4), **({"anim": anim} if anim else {}), **k})

    def track(s, c, *ks, a=None, b=999, fade=.15, **k):
        """ks: (t, {pose values}, ease?); values carry over from key to key"""
        a = ks[0][0] if a is None else a
        s.act(c, a, b, "keys", keys=[{"t": round(q[0] - a, 4), **q[1], **({"ease": q[2]} if len(q) > 2 else {})} for q in ks], fadeIn=fade, fadeOut=.01, breathe=k.pop("breathe", .5), **k)

    def faces(s, c, *fs):
        for (a, f), n in zip(fs, [*fs[1:], (999, None)]):
            s.act(c, a, n[0], face=f)

    def at(s, c, t, pos, yaw=None, ease="step", **k):
        if yaw is None: yaw = next((m["yaw"] for m in reversed(s.moves) if m["char"] == c), 0)
        s.moves.append({"char": c, "t": round(t, 4), "pos": r3(s.off(c, pos)), "yaw": round(yaw, 4), "ease": ease, "faceDir": False, **k})

    def off(s, c, pos):
        """everybody waits under the street in a place of their own"""
        return (12 * list(s.chars).index(c), -60, 0) if tuple(pos) == (0, -60, 0) else pos

    def where(s, c, t):
        """a character's place (feet) at t"""
        M = [m for m in s.moves if m["char"] == c]
        if not M or t <= M[0]["t"]: return np.array(M[0]["pos"] if M else s.chars[c]["position"], float)
        for a, b in zip(M, M[1:]):
            if t <= b["t"]: return np.array(a["pos"]) + (np.array(b["pos"]) - a["pos"]) * ease(b["ease"], (t - a["t"]) / max(1e-6, b["t"] - a["t"]))
        return np.array(M[-1]["pos"], float)

    def char(s, id, look, pos=(0, -60, 0), yaw=0.0, **k):
        s.chars[id] = {}; s.chars[id] = {"position": r3(s.off(id, pos)), "rotationY": round(yaw, 4), **look, **k}; return id

    # ---- things
    def model(s, f, pos=(0, 0, 0), **k):
        p = {"model": f if f.startswith("/") else jmesh(f), "size": [1, 1, 1], "pos": r3(pos), "noContact": True, "noCollide": True, **k}; s.props.append(p); return p

    def pic(s, img, w, h, pos, rotY=0, unlit=True, **k):
        """a picture (png / jpg) standing in the scene, facing +z turned by rotY"""
        p = {"decal": img, "size": [w, h], "pos": r3(pos), "rotY": round(rotY + (0 if k.get("billboard") else PI), 4), "noContact": True, "noCollide": True, "zOffset": 0, **({"unlit": True} if unlit else {}), **k}; s.props.append(p); return p

    def overlay(s, img, shot, name=None, d=1.0):
        """a picture over the whole frame of a shot whose camera stands still (the news lettering)"""
        a, b = s.beats[shot]; sh = next(q for q in s.shots if q["start"] == a); k = sh["keys"][0]; c, t = np.array(k["pos"]), np.array(k["target"]); f = (t - c) / np.linalg.norm(t - c); r_ = np.cross(f, [0, 1, 0]); r_ /= np.linalg.norm(r_); u = np.cross(r_, f)
        h = 2 * d * math.tan(math.radians(k["fov"]) / 2); W, H = s.base["size"]; q = Rot.from_matrix(np.column_stack([-r_, u, f]))
        s.pic(img, h * W / H, h, c + f * d, show=[a, b], bake=s.bake(None, a, [(*(c + f * d), q)] * 2), noShadow=True)

    def beam(s, a, b, ks, **k):
        """Super Guest's laser from a to b; ks: [(t, radius)]"""
        d = np.subtract(b, a); L = float(np.linalg.norm(d)); d = d / L
        s.model("st_beam", a, keys=[{"t": t, "pos": r3(a), "rotY": math.atan2(d[0], d[2]), "rotX": -math.asin(d[1]), "rotZ": 0, "scl": [r, r, L], "ease": "linear"} for t, r in ks], show=[ks[0][0], ks[-1][0]], noShadow=True, **k)
        s.pic("/assets/fx/glow_blue.png", 1, 1, np.array(a) + d * .6, billboard=True, add=True, show=[ks[0][0], ks[-1][0]], grow=[[t, r * 9] for t, r in ks]); s.lights.append({"pos": r3(a), "range": 60, "color": "#4FB8FF", "intensity": 9, "show": [ks[0][0], ks[-1][0]]})

    def box(s, size, pos, color, **k):
        p = {"size": list(size), "pos": r3(pos), "color": color, "noContact": True, "noCollide": True, **k}; s.props.append(p); return p

    def bake(s, f, t0, rows, fps=60, **k):
        """rows: [(x, y, z, Rotation)]; a model that follows them"""
        v = []
        for x, y, z, q in rows: v += [round(float(c), 3) for c in (x, y, z)] + [round(float(c), 4) for c in q.as_quat()]
        b = {"t0": round(t0, 4), "fps": fps, "v": v}
        return s.model(f, rows[0][:3], bake=b, **k) if f else b

    def blox(s, c, t0, t1, id="blox", r=2.6, h=3.2, rate=1.5, ph=0.0, path=None, light=True, k=1.0):
        """the blue cube in orbit round character c from t0 to t1; path(t, orbit place) may move it elsewhere"""
        rows, n = [], int((t1 - t0) * 60) + 2
        for i in range(n):
            t = t0 + i / 60; a = ph + rate * (t - t0) * 2 * PI / 2.4; p = (s.where(c, t) if c else np.zeros(3)) + [r * math.sin(a), h + .35 * math.sin(1.3 * a), r * math.cos(a)]
            if path: p = np.array(path(t, p), float)
            rows.append((*p, Rot.from_euler("yxz", [1.9 * t, 1.1 * t, .6 * t])))
        s.props.append({"id": id, "model": jmesh("st_blox"), "size": [1, 1, 1], "scale": .8 * k, "pos": r3(rows[0][:3]), "noShadow": True, "noContact": True, "noCollide": True, "show": [round(t0, 4), round(t1, 4)], "bake": s.bake(None, t0, rows)})
        s.props.append({"decal": "/assets/fx/glow_blue.png", "unlit": True, "add": True, "billboard": True, "zOffset": 0, "size": [3.0 * k, 3.0 * k], "pos": r3(rows[0][:3]), "show": [round(t0, 4), round(t1, 4)], "bake": s.bake(None, t0, [(*q[:3], Rot.identity()) for q in rows]), "fade": [[0, .55]], "noContact": True, "noCollide": True})
        if light: s.lights.append({"pos": [0, 0, 0], "parent": id, "range": 16, "color": "#3FB4FF", "intensity": 5 * k, "show": [round(t0, 4), round(t1, 4)]})
        return rows

    def burst(s, n, c, v, spread, size, t0, life=99, up=0, sp=14, jit=.3, tj=.0):
        out, R = [], s.R
        for i in range(n):
            d = np.array([R.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d)
            vel = np.array(v, float) * R.uniform(.25, 1.25) + d * spread * R.uniform(.3, 1); vel[1] += up * R.random()
            out.append([round(t0 + R.random() * tj, 4), *r3(np.array(c) + d * np.array(jit) * R.random()), *[round(float(x), 2) for x in vel], round(R.uniform(*size), 3), round(R.uniform(-sp, sp), 2), life if isinstance(life, (int, float)) else round(R.uniform(*life), 3), i * 1.37 % 9])
        return out

    def puff(s, list, colors=("#D8CCBC", "#C9BCAA", "#E6DCCD"), alpha=.55, grow=2.6, drag=2.4, rise=.5, **k):
        s.bits.append({"kind": "puff", "colors": [*colors], "alpha": alpha, "grow": grow, "drag": drag, "rise": rise, "inRate": 12, "list": list, **k})

    def chips(s, list, colors, floor=.02, g=34, kind="box", **k):
        s.bits.append({"kind": kind, "colors": [*colors], "list": list, "floor": floor, "g": g, **({"bounce": .3} if kind == "box" else {}), **k})

    def shake(s, t, amp=.03, len=.5, freq=11):
        s.shakes.append({"t": round(t, 3), "amp": amp, "len": len, "freq": freq})

    def say(s, c, line, t, db=-1.5, tv=False, show=True):
        """a spoken line at t; returns when it ends"""
        f, a, b, text = VOICE[line]; W = [w for w in WORDS[f] if w[2] > a and w[1] < b]; T = text.split(" ")
        if len(T) != len(W): W = [(x, a + (b - a) * i / len(T), a + (b - a) * (i + 1) / len(T)) for i, x in enumerate(T)]
        w = [{"w": x, "start": round(t + max(0, q[1] - a), 3), "end": round(t + min(b, q[2]) - a, 3)} for x, q in zip(T, W)]
        if show: s.lines.append({"char": c, "text": text, "start": round(t, 3), "end": round(t + b - a, 3), "words": w})
        s.snd.append((f, a, b, t, db, tv)); return t + b - a

    def finish(s, **extra):
        D = f"{HERE}/scenes/{s.name}"; os.makedirs(f"{D}/build", exist_ok=True)
        s.moves.sort(key=lambda m: m["t"])
        js = {**s.base, "duration": s.now, "characters": s.chars, "dialogue": [], "actions": s.actions, "moves": s.moves, "shots": s.shots, "props": s.props, "lights": s.lights, "bits": [b for b in s.bits if b["list"]], "shakes": s.shakes, "blurs": s.blurs, **extra}
        json.dump(js, open(f"{D}/script.json", "w"), separators=(",", ":"), default=float)
        json.dump({"duration": s.now, "lines": sorted(s.lines, key=lambda l: l["start"])}, open(f"{D}/build/timeline.json", "w"))
        mix(s.snd, s.now, f"{D}/build/voice.wav")
        print(f"{s.name}: {len(s.shots)} shots, {s.now:.2f} s, {len(s.props)} props |", " ".join(f"{n}@{a:.2f}" for n, (a, b) in s.beats.items()))


RAW = {}
def mix(snd, dur, out):
    """the voices, each at the same loudness; tv: heard through the television"""
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    n = int((dur + .02) * SR); m = np.zeros(n)
    for f, a, b, t, db, tv in snd:
        if f not in RAW:
            RAW[f] = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/sounds/raw/{f}.mp3", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
        y = RAW[f][int(a * SR):int(b * SR)].copy(); k = int(.02 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
        loud = np.sqrt(np.mean(y[np.abs(y) > .08 * np.abs(y).max()] ** 2)); y *= .16 / loud
        if tv: y = sosfilt(butter(2, [320, 3600], "band", fs=SR, output="sos"), y) * 1.15
        y *= 10 ** ((db + 1.5) / 20); i = int(t * SR); y = y[:max(0, n - i)]; m[i:i + len(y)] += y
    p = np.abs(m).max()
    if p > .93: m = np.tanh(m / .93) * .93
    sf.write(out, m, SR)
