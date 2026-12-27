"""Mom and dad backstory, part 2: their youth. A dark round ballroom, one dim spotlight, the two of them dancing.

Picks up where part 1 ends (b31, the frame black behind the bookcase, the camera still sliding the same way: out from behind a column). Times are beats of the song, as in part 1.
  b31  the pose of the tug of war, hand in hand             b45  her face / b47 his                        b57  the dip, held
  b33  bass drop: the spotlight; he pulls her in, waltz     b49  from above: the star and the skirt         b61  up again, close; b64.5 the light goes out
  b41  he lets go, she turns, gives him her hand again      b53  apart: both spin, both kick (as they will one day), back into his arms

Run: .venv/bin/python shorts/mom-dad-backstory/ballroom/build_script.py && scripts/render-parallel.sh shorts/mom-dad-backstory/ballroom; then ../join.sh"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from animator import Actor, Fn, Track, ang, hang, planted, skirt, under  # noqa: E402
from characters import cast  # noqa: E402
from sets.ballroom import ballroom  # noqa: E402

PI, FPS = math.pi, 60
T0 = 909 / 60                                                   # the song's time at this part's first frame (part 1 gives frames 0-908)
B = lambda n: 0.0425 + 0.4875 * n - T0
END = round((B(65)) * 60) / 60
PROPS, H = ballroom()

# ============================================================ the pair: a middle that travels, a direction (dad -> mom), a distance; each with a turn of their own
K = {k: Track(v) for k, v in dict(x=0.0, z=0.0, th=-PI / 2, d=3.5, turn=0.5, dturn=-0.5, lat=0.0).items()}


def go(ch, n0, n1, v, ease="quad"):
    c = K[ch]; v0 = c.at(B(n0)); c.cut(B(n0)); c.add(B(n0), v0); c.add(B(n1), v, ease)


fwd = lambda t: np.array([math.sin(K["th"].at(t)), 0.0, math.cos(K["th"].at(t))])
lft = lambda t: np.array([math.cos(K["th"].at(t)), 0.0, -math.sin(K["th"].at(t))])         # dad's left (mom's right)
mid = lambda t: np.array([K["x"].at(t), 0.0, K["z"].at(t)])
P = lambda t, f=0.0, l=0.0, y=0.0: mid(t) + f * fwd(t) + l * lft(t) + np.array([0, y, 0])
dad = Actor(0, 0, 0, 0, sit=False, breathe=0.4, phase=0.7); mom = Actor(0, 0, 0, 0, sit=False, breathe=0.7, phase=2.1)
dad.c["px"] = Fn(lambda t: P(t, -K["d"].at(t) / 2, K["lat"].at(t))[0]); dad.c["pz"] = Fn(lambda t: P(t, -K["d"].at(t) / 2, K["lat"].at(t))[2]); dad.c["yaw"] = Fn(lambda t: K["th"].at(t) + K["dturn"].at(t))
mom.c["px"] = Fn(lambda t: P(t, K["d"].at(t) / 2)[0]); mom.c["pz"] = Fn(lambda t: P(t, K["d"].at(t) / 2)[2]); mom.c["yaw"] = Fn(lambda t: K["th"].at(t) + PI + K["turn"].at(t))

# b31: as they stood at the end of part 1 (see TUG there), leaning back, hand in hand; a last little pull each way, then on the drop he draws her in
go("x", 31.2, 31.9, 0.14); go("x", 31.9, 32.8, 0.0); go("d", 33.0, 34.4, 2.45); go("turn", 33.0, 34.4, 0.0); go("dturn", 33.0, 34.4, 0.0)
go("th", 33.6, 37.0, -PI / 2 + 1.0 * PI, "sine"); go("th", 37.0, 41.0, -PI / 2 + 2.08 * PI, "sine")                       # the waltz: half a turn a bar
go("d", 41.0, 42.0, 2.95); go("turn", 41.8, 44.2, -2 * PI, "sine"); go("th", 41.0, 44.5, -PI / 2 + 2.0 * PI); go("d", 44.2, 45.0, 2.45)
go("th", 45.0, 49.0, -PI / 2 + 2.35 * PI, "sine"); go("th", 49.0, 53.0, -PI / 2 + 4.0 * PI, "sine")
go("x", 49.0, 51.0, 0.5, "sine"); go("z", 49.0, 50.0, 0.9, "sine"); go("z", 50.0, 52.0, -0.9, "sine"); go("x", 51.0, 53.0, 0.0, "sine"); go("z", 52.0, 53.0, 0.0, "sine")
go("d", 53.0, 54.4, 4.3); go("turn", 53.05, 54.5, K["turn"].at(B(53)) + 2 * PI + PI / 2 - 0.25); go("dturn", 53.05, 54.5, -2 * PI - PI / 2 + 0.25)                                       # both spin away and open to the front
go("d", 55.4, 56.6, 2.3); go("turn", 55.3, 56.6, K["turn"].at(B(55)) + 2 * PI - PI / 2 + 0.25); go("dturn", 55.4, 56.5, -2 * PI)
go("th", 56.2, 57.4, -PI / 2 + 4.0 * PI + 0.25); go("d", 56.6, 57.6, 1.55); go("lat", 56.8, 57.6, -0.7); go("d", 60.6, 61.8, 2.3); go("lat", 60.8, 61.8, 0.0)
go("th", 61.0, 65.0, -PI / 2 + 4.16 * PI, "sine")

# ============================================================ feet: a step a beat, each foot goes where the body will be
def walk(a, n0, n1, first, out=0.10, lift=0.10, every=1.0):
    k = 0; n = n0
    while n < n1 - 0.01:
        s = first if k % 2 == 0 else ("r" if first == "l" else "l"); t = B(n + every * 0.55); land = min(B(n + 1.35 * every), B(n1)); w = under(out)(a, land, s)
        a.step(s, t - 0.62 * every * 0.4875, t, planted(w[0], w[2]), lift); k += 1; n += every


for a, f in ((dad, "l"), (mom, "r")):
    for s in "lr":
        a.f[s].k = [(-1e9, under(0.15, 0.75) if s == f else under(0.12, 0.10), "step")]                 # braced: the far foot in front
    walk(a, 33.0, 41.5, f)
walk(dad, 41.5, 53.0, "l"); walk(mom, 44.5, 53.0, "r")
for n in (41.8, 43.0):                                          # turning on her toes
    mom.step("l", B(n), B(n + 0.4), under(-0.24, 0.10), 0.06); mom.step("r", B(n + 0.1), B(n + 0.5), under(-0.20, -0.10), 0.06)
for a, k, o in ((dad, "r", "l"), (mom, "l", "r")):               # apart: spin, land, kick the outer leg, spin back
    a.step(k, B(53.0), B(53.45), under(-0.26, 0.14), 0.10); a.step(o, B(53.0), B(53.45), under(-0.20, -0.14), 0.05); a.step(k, B(54.2), B(54.5), under(0.18), 0.10); a.step(o, B(54.25), B(54.6), under(0.14), 0.08)
    a.step(k, B(54.6), B(55.0), under(0.95, 1.30, 1.10), 0.0); a.step(k, B(55.02), B(55.4), under(-0.2, 0.05), 0.0); a.step(o, B(55.35), B(55.6), under(-0.22, -0.10), 0.05)
    a.step("l", B(56.25), B(56.6), under(0.10), 0.08); a.step("r", B(56.3), B(56.7), under(0.10), 0.08)
dad.step("l", B(56.8), B(57.35), under(0.35, 0.75), 0.12); dad.step("r", B(56.9), B(57.4), under(0.35, -0.55), 0.06)              # a lunge to hold her
dad.step("l", B(60.7), B(61.3), under(0.10), 0.12); dad.step("r", B(61.1), B(61.7), under(0.10), 0.10)
walk(dad, 62.0, 65.0, "l"); walk(mom, 62.0, 65.0, "r")

# ============================================================ arms
hold = lambda f, l, y: (lambda actor, t, side: P(t, f, l, y))
half = lambda s: K["d"].at(s) / 2
J = lambda s: (lambda actor, t, side: P(t, s * 0.27, 2.75 + 0.06 * math.sin(t * 2.6), 3.85 + 0.10 * math.sin(t * 6.44)))                    # the joined hands, out to the side
WAIST = lambda actor, t, side: P(t, half(t) - 0.42, -1.30, 2.95)
SHOULD = lambda actor, t, side: P(t, -half(t) + 0.42, -1.12, 4.42)
for a, l, r_ in ((dad, ang(0.05, 0.10), ang(0.05, 0.10)), (mom, ang(0.15, 0.22), ang(0.15, 0.22))):
    a.h["l"].k = [(-1e9, l, "step")]; a.h["r"].k = [(-1e9, r_, "step")]
MEET = lambda s: (lambda actor, t, side: P(t, s * 0.03, 0.60, 3.32))
dad.h["l"].k = [(-1e9, MEET(-1), "step")]; mom.h["r"].k = [(-1e9, MEET(1), "step")]; dad.h["r"].k = [(-1e9, ang(-0.35, 0.45), "step")]; mom.h["l"].k = [(-1e9, ang(-0.35, 0.45), "step")]
dad.reach("l", B(33.8), B(35.0), J(-1)); mom.reach("r", B(33.8), B(35.0), J(1)); dad.reach("r", B(33.9), B(35.0), WAIST); mom.reach("l", B(34.0), B(35.1), SHOULD)
dad.reach("l", B(41.1), B(41.8), ang(0.75, 0.45)); mom.reach("r", B(41.1), B(41.7), ang(0.10, 0.62)); dad.reach("r", B(41.0), B(41.7), ang(0.10, 0.25)); mom.reach("l", B(41.1), B(41.7), ang(0.10, 0.62))      # she turns with her hands on her skirt, not on his hand
dad.reach("l", B(44.2), B(45.0), J(-1)); mom.reach("r", B(44.2), B(45.0), J(1)); dad.reach("r", B(44.1), B(45.0), WAIST); mom.reach("l", B(44.3), B(45.1), SHOULD)
for a in (dad, mom):
    for s in "lr":
        a.reach(s, B(53.0), B(53.5), ang(1.0, -0.5)); a.reach(s, B(54.1), B(54.6), ang(0.35, 0.75)); a.reach(s, B(55.3), B(55.7), ang(1.0, -0.5))
for a, k in ((dad, "l"), (mom, "r")):
    a.reach(k, B(54.6), B(55.0), ang(1.4, 0.1))
dad.reach("l", B(56.3), B(57.1), J(-1)); mom.reach("r", B(56.3), B(57.1), J(1)); dad.reach("r", B(56.3), B(56.9), WAIST); mom.reach("l", B(56.3), B(57.0), SHOULD)
# the dip: his right arm under her back, her right hand in his left, her left arm falls back
back = lambda actor, t, side: mom.torso_point(np.array([0.7, 2.6, -0.62]), t)
dad.reach("r", B(56.9), B(57.5), back); DJ = lambda s: (lambda actor, t, side: (mom.torso_point(np.array([-2.2, 4.4, 1.2]), t) + dad.torso_point(np.array([2.0, 3.2, 1.3]), t)) / 2 + s * 0.2 * fwd(t))
dad.reach("l", B(57.1), B(57.8), DJ(-1)); mom.reach("r", B(57.1), B(57.8), DJ(1)); mom.reach("l", B(57.0), B(57.6), ang(0.5, 1.2)); mom.reach("l", B(57.6), B(59.2), lambda actor, t, side: mom.torso_point(np.array([1.6, 3.8, 0.0]), t) + 0.25 * fwd(t) + np.array([0, -1.85 + 0.08 * math.sin(3 * t), 0]))
dad.reach("l", B(60.6), B(61.6), J(-1)); mom.reach("r", B(60.6), B(61.6), J(1)); dad.reach("r", B(60.7), B(61.6), WAIST); mom.reach("l", B(59.8), B(60.9), ang(0.5, 1.2)); mom.reach("l", B(60.9), B(61.6), SHOULD)

# ============================================================ bodies and heads
for n in np.arange(35, 53, 1.0):                                # the sway: up on the beat, down between, leaning into the turn
    if 41 <= n < 45:
        continue
    k = 1 if int(n) % 2 else -1
    for a, g in ((dad, 0.035), (mom, 0.05)):
        a.go(B(n - 0.45), B(n), tilt=g * k * (1 if a is dad else -1), rooty=0.0); a.go(B(n), B(n + 0.45), rooty=-0.05)
for a in (dad, mom):
    a.keys(-1, "step", lean=-0.30); a.go(B(33.0), B(34.3), lean=0.0)
dad.go(B(41.0), B(41.7), twist=-0.30, lean=0.08); dad.go(B(44.2), B(45.0), twist=0.0, lean=0.0)
mom.go(B(41.6), B(42.4), lean=-0.08); mom.go(B(44.0), B(44.6), lean=0.0)


def gaze(a, b, n0, n1, amt=0.8, ease="quad", up=0.0, roll=None):
    y, x = a.look(B(n1), b.head(B(n1))); a.go(B(n0), B(n1), ease, hy=y * amt, hp=x * amt - up, **({} if roll is None else {"hr": roll}))


gaze(mom, dad, 30.85, 30.9, 0.4); gaze(dad, mom, 30.85, 30.9, 0.4); gaze(mom, dad, 33.0, 34.0, 1.0, roll=0.08); gaze(dad, mom, 33.0, 34.2, 1.0); gaze(mom, dad, 38.0, 39.0, 1.0, roll=-0.10)
mom.go(B(41.6), B(42.2), hp=-0.10, hr=0.0); gaze(mom, dad, 44.0, 44.8, 1.0, roll=0.10); mom.go(B(45.8), B(46.6), hy=-0.22, hp=0.14, hr=0.10); gaze(mom, dad, 47.6, 48.6, 1.0, roll=0.0)       # she looks down and away, and back
dad.go(B(47.5), B(48.3), hr=0.06)
for a in (dad, mom):
    a.go(B(53.0), B(53.4), hy=0.0, hp=0.0, hr=0.0); a.go(B(54.6), B(55.0), lean=-0.18, hp=0.08); a.go(B(55.1), B(55.5), lean=0.0, hp=0.0)
gaze(mom, dad, 56.3, 56.9, 1.0); gaze(dad, mom, 57.0, 58.0, 0.9); DY = mom.look(B(58.2), [-0.6, 4.6, -10.0])[0]; mom.go(B(57.2), B(58.2), hy=0.62 * DY, hp=0.02, hr=0.0); mom.go(B(58.8), B(59.8), hy=0.80 * DY, hp=0.10, hr=0.06); gaze(dad, mom, 60.6, 61.8, 1.0); gaze(mom, dad, 60.6, 61.8, 1.0)
# (keys of a channel go in in order of time: a new one cuts off what comes after it)
mom.go(B(57.0), B(58.0), "quad", lean=-0.95, rooty=-0.30); mom.go(B(60.4), B(61.6), lean=0.0, rooty=0.0); dad.go(B(57.0), B(58.0), lean=0.46, twist=-0.20); dad.go(B(60.4), B(61.6), lean=0.0, twist=0.0)
mom.go(B(62.0), B(63.5), hr=0.14, lean=0.10); dad.go(B(62.0), B(63.5), lean=0.10, hr=-0.05)

faces = []                                                      # each has one face from start to end

# ============================================================ light: off, on at the drop, out at the end
spot, cold1, cold2 = H["lights"]
spot = {**spot, "keys": [{"t": -1, "intensity": 0.0}, {"t": round(B(33) - 0.02, 3), "intensity": 0.0}, {"t": round(B(33), 3), "intensity": 1.15 * spot["intensity"]}, {"t": round(B(33.6), 3), "intensity": spot["intensity"]}, {"t": round(B(64.0), 3), "intensity": spot["intensity"]}, {"t": round(B(64.12), 3), "intensity": 0.0}]}
cold = [{**c, "keys": [{"t": -1, "intensity": c["intensity"]}, {"t": round(B(64.0), 3), "intensity": c["intensity"]}, {"t": round(B(64.9), 3), "intensity": 0.0}]} for c in (cold1, cold2)]
PROPS.append({**H["beam"], "show": [round(B(33), 3), round(B(64.05), 3)]})
# what the camera comes out from behind: a column right by the lens
PROPS.append({"size": [2.6, 16, 2.6], "pos": [4.3, 7.0, -9.1], "color": "#0A0E1C", "shape": "cylinder", "tess": 48, "show": [-1, round(B(33.4), 3)], "noShadow": True, "noCollide": True, "noContact": True})

# ============================================================ camera
cam = lambda n, pos, target, fov, ease="quad": {"t": round(B(n), 3), "pos": pos, "target": target, "fov": fov, "ease": ease}
S = lambda n, *keys, **kw: {"start": max(0, B(n)), "camKeys": [cam(*k) for k in keys], "pos": keys[0][1], "target": keys[0][2], "fov": keys[0][3], **kw}


def orbit(n0, n1, a0, a1, r0, r1, y0, y1, ty, fov, m=6):
    """The camera round the pair (angle 0: seen from -z; + goes towards screen right)."""
    out = []
    for i in range(m + 1):
        u = i / m; n = n0 + (n1 - n0) * u; a = a0 + (a1 - a0) * u; r = r0 + (r1 - r0) * u; c = mid(B(n)); out.append((n, [float(c[0] - r * math.sin(a)), y0 + (y1 - y0) * u, float(c[2] - r * math.cos(a))], [float(c[0]), ty, float(c[2])], fov, "linear"))
    return out


def ride(n0, n1, who, a, b, fov, y=4.75, m=6):
    """Over the shoulder, turning with the pair: the camera stays put in their frame (a, b: forward, left, height) while the hall sweeps past."""
    out = []
    for i in range(m + 1):
        u = i / m; n = n0 + (n1 - n0) * u; t = B(n); f, l, h = [p + (q - p) * u for p, q in zip(a, b)]
        out.append((n, [float(v) for v in P(t, f, l, h)], [float(v) for v in P(t, who * (half(t) - 0.3), 0.0, y)], fov, "linear"))
    return out


shots = [
    S(31, (30.9, [4.6, 4.0, -11.9], [4.0, 4.0, 0.0], 55), (31.3, [3.6, 4.0, -11.9], [2.6, 4.0, 0.0], 55, "linear"), (32.4, [0.25, 4.0, -11.6], [-0.15, 4.0, 0.0], 55, "out"), (33.2, [0.2, 3.9, -11.6], [-0.15, 4.0, 0.0], 55, "sine"), (37, [-0.8, 3.0, -12.2], [0.0, 3.8, 0.0], 46, "sine")),
    S(37, *orbit(37, 41, 0.35, -0.55, 9.2, 8.2, 6.6, 6.2, 3.7, 46)),
    S(41, (41, [0.4, 1.3, -11.0], [0.0, 3.4, 0.0], 48), (45, [-0.6, 1.5, -9.6], [0.0, 3.6, 0.0], 48, "sine")),
    S(45, *ride(45, 47, 1, (-3.7, 2.1, 5.3), (-3.3, 1.9, 5.2), 40), require=["mom"]),           # his head would fill the frame: he is left out of this one
    S(47, *ride(47, 49, -1, (3.6, 3.3, 5.4), (3.2, 3.0, 5.3), 40)),
    S(49, (49, [0.0, 19.4, -2.6], [0.1, 0.0, 0.0], 50), (53, [0.0, 16.5, -1.6], [0.1, 0.0, 0.0], 50, "sine")),
    S(53, (53, [0.0, 1.6, -11.6], [0.0, 3.3, 0.0], 54), (57, [0.2, 1.8, -10.4], [0.0, 3.4, 0.0], 53, "sine")),
    S(57, (57, [0.2, 5.8, -11.2], [-0.6, 3.1, 0.0], 47), (61, [-1.6, 6.6, -8.6], [-1.0, 3.1, 0.0], 45, "sine")),
    S(61, *orbit(61, 63, PI + 0.25, PI, 7.6, 8.4, 6.5, 6.2, 4.0, 46, 3), (65, [0.0, 5.4, 16.5], [0.0, 3.8, 0.0], 46, "sine")),
]
shots = [{"type": "medium", "move": "static", "handheld": 0.55, "sway": 0.06, "follow": False, "focus": "mom", "require": ["dad", "mom"], "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]

RIG = {"dad": dad.bake(END + 0.1, FPS), "mom": mom.bake(END + 0.1, FPS)}
ym = cast.young_mom(hang=hang(mom, END + 0.1, FPS)); ym["accessories"] = [{"preset": "youngMomSkirt", "cloth": skirt(mom, END + 0.1, FPS)} if a == "youngMomSkirt" else a for a in ym["accessories"]]
chars = {"dad": {**cast.young_dad(), "position": [2, 0, 0], "rotationY": 0, "bob": False, "autoWalk": False, "rig": RIG["dad"]}, "mom": {**ym, "position": [-2, 0, 0], "rotationY": 0, "bob": False, "autoWalk": False, "rig": RIG["mom"]}}
L = H["light"]
script = {
    "fps": FPS, "duration": END, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.05, "title": "Mom and dad backstory", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": [], "actions": faces, "shots": shots, "environment": H["environment"], "lights": [spot, *cold], "props": PROPS,
    "blurs": [{"start": -1, "end": round(B(31.45), 3), "samples": 12, "shutter": 0.012}],
    "lightingOverrides": {**L, "shadowDarkness": 0.3, "vignette": 2.4, "bloom": {"threshold": 0.7, "weight": 0.35, "kernel": 64}, "glow": 0.5, "particles": {"count": 60, "size": 0.025, "color": "#BFD0FF", "area": [11, 12, 11], "alpha": 0.5},
                          "grade": {"globalSaturation": 4, "shadowsHue": 228, "shadowsDensity": 30, "highlightsHue": 222, "highlightsDensity": 8}},
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": END, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T0), "-i", os.path.join(HERE, "..", "song.mp3"), "-vn", "-t", str(END), "-af", f"afade=t=out:st={END - 0.35}:d=0.35", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)

bt = lambda i: round((i / FPS + T0 - 0.0425) / 0.4875, 2)
for n, a, s, m in (("dad waist", dad, "r", 38), ("mom shoulder", mom, "l", 38), ("dad joined", dad, "l", 38), ("mom joined", mom, "r", 38), ("dad under her back", dad, "r", 59), ("dad dip hand", dad, "l", 59), ("mom dip hand", mom, "r", 59), ("meet dad", dad, "l", 32), ("meet mom", mom, "r", 32)):
    t = B(m); print(f"  b{m} {n:18s} misses by {np.linalg.norm(a.hand_frame(s, t)[0] - a.hand_target(s, t)):.2f}")
for n in ("dad", "mom"):
    v = np.array(RIG[n]["v"]).reshape(-1, 41)
    for nm, o in (("body", 4), ("neck", 9), ("l arm", 16), ("r arm", 23), ("l leg", 30), ("r leg", 37)):
        dg = np.degrees(2 * np.arccos(np.clip(np.abs((v[1:, o:o + 4] * v[:-1, o:o + 4]).sum(1)), 0, 1))); hit = [f"b{bt(i + 1)} {dg[i]:.0f}deg" for i in np.nonzero(dg > 20)[0]]
        if hit:
            print("  jump:", n, nm, hit[:8])
    for nm, o in (("l hip", 27), ("r hip", 34)):
        g = np.linalg.norm(v[:, o:o + 3], axis=1); hit = np.nonzero(g > 0.45)[0]
        if len(hit):
            print("  hip gap:", n, nm, "max", round(float(g.max()), 2), sorted({round(bt(i), 1) for i in hit})[:20])
hold = [(34.9, 41), (45.2, 53), (58.0, 60.2), (61.8, 65)]          # her hand in his must not turn round: how far it rolls against the two of them while he holds it
for a_, b_ in hold:
    q = [R.from_euler("y", -K["th"].at(t)) * mom.hand_frame("r", t)[1] for t in np.arange(B(a_), B(b_), 1 / 30)]; print(f"  b{a_}-{b_}: her held hand turns at most {np.degrees(max((q[0].inv() * k).magnitude() for k in q)):.0f} deg")
print("cuts:", [round(s["start"], 2) for s in shots], "ends", END)
