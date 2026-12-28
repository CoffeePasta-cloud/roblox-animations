"""Mom and dad backstory, part 2: their youth. A dark round ballroom, one dim spotlight, the two of them dancing.

Picks up where part 1 ends (b31 of the song, the frame black behind the clock, the camera still sliding the same way: out from behind a column) in the same pose (dip.py), dances, and
ends in it again on the same spot; part 3 fades in over the last two beats. The dance was written for beats 33-57 and runs 15 % slower than that: B(n) stretches it, BG(n) is the song itself.
  song b31   the dip, a last look; b33 bass drop: the spotlight goes up, he lifts her into a waltz          b51.6 from above: the star and the skirt
       b42.2 he lets go, she turns, gives him her hand again                                                 b56.3 they open out, hands joined high, a long side lunge; she turns back into his arms
       b46.9 her face / b49.3 his                                                                           b61   the dip, held to the end

Run: .venv/bin/python shorts/mom-dad-backstory/ballroom/build_script.py && scripts/render-parallel.sh shorts/mom-dad-backstory/ballroom; then ../join.sh"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, ".."), ROOT, os.path.join(ROOT, "tools")]
import dip  # noqa: E402
from animator import Actor, Fn, Track, ang, hang, planted, skirt, under  # noqa: E402
from characters import cast  # noqa: E402
from orbit_camera import damped, keyed  # noqa: E402
from orbit_camera import orbit as orbiting  # noqa: E402
from sets.ballroom import ballroom  # noqa: E402

PI, FPS = math.pi, 60
T0 = 909 / 60                                                   # the song's time at this part's first frame (part 1 gives frames 0-908)
BG = lambda n: 0.0425 + 0.4875 * n - T0                         # a beat of the song
SLOW = 0.85; B = lambda n: BG(61 + (n - 57) / SLOW)              # a beat of the dance, 15 % slower than the song; its dip (57) falls on the bar at b61
END = round((BG(67) + T0) * 60) / 60 - T0
PROPS, H = ballroom()

# ============================================================ the pair: a middle that travels, a direction (dad -> mom), a distance; each with a turn of their own
K = {k: Track(v) for k, v in dict(x=0.0, z=0.0, th=-PI / 2, d=3.5, turn=0.5, dturn=-0.5, lat=0.0, dip=1.0).items()}


def go(ch, n0, n1, v, ease="quad"):
    c = K[ch]; v0 = c.at(B(n0)); c.cut(B(n0)); c.add(B(n0), v0); c.add(B(n1), v, ease)


fwd = lambda t: np.array([math.sin(K["th"].at(t)), 0.0, math.cos(K["th"].at(t))])
lft = lambda t: np.array([math.cos(K["th"].at(t)), 0.0, -math.sin(K["th"].at(t))])         # dad's left (mom's right)
mid = lambda t: np.array([K["x"].at(t), 0.0, K["z"].at(t)])
P = lambda t, f=0.0, l=0.0, y=0.0: mid(t) + f * fwd(t) + l * lft(t) + np.array([0, y, 0])
dad = Actor(0, 0, 0, 0, sit=False, r6=0.65, **dip.BREATH["dad"]); mom = Actor(0, 0, 0, 0, sit=False, r6=0.65, **dip.BREATH["mom"]); dad.clock = mom.clock = T0; dip.stand_in(dad, mom, dip.HALL)      # r6: softer than at home


def into(f, v, turn=False):
    """The dance's place or direction f(t), and the dip's v while K["dip"] is 1."""
    ends = [v + 2 * PI * round((f(t) - v) / (2 * PI)) if turn else v for t in (B(35), B(56.7))]
    return Fn(lambda t: f(t) + (ends[1 if t > B(45) else 0] - f(t)) * K["dip"].at(t))


def places():
    X = {"px": dip.HALL[0], "pz": dip.HALL[2]}
    for a, D, s in ((dad, dip.DAD, -1), (mom, dip.MOM, 1)):
        lat = (lambda t: K["lat"].at(t)) if a is dad else (lambda t: 0.0)
        a.c["px"] = into(lambda t, s=s, lat=lat: P(t, s * K["d"].at(t) / 2, lat(t))[0], D["px"] + X["px"]); a.c["pz"] = into(lambda t, s=s, lat=lat: P(t, s * K["d"].at(t) / 2, lat(t))[2], D["pz"] + X["pz"])
    dad.c["yaw"] = into(lambda t: K["th"].at(t) + K["dturn"].at(t), dip.DAD["yaw"], True); mom.c["yaw"] = into(lambda t: K["th"].at(t) + PI + K["turn"].at(t), dip.MOM["yaw"], True)


# b31: the dip, as in part 1; on the drop he lifts her up into the dance
go("dip", 33.05, 34.7, 0.0, "sine"); go("d", 33.0, 34.4, 2.45); go("turn", 33.0, 34.4, 0.0); go("dturn", 33.0, 34.4, 0.0)
go("th", 33.6, 37.0, -PI / 2 + 1.0 * PI, "sine"); go("th", 37.0, 41.0, -PI / 2 + 2.08 * PI, "sine")                       # the waltz: half a turn a bar
go("d", 41.0, 41.9, 3.65); go("turn", 41.8, 44.2, -2 * PI, "sine"); go("th", 41.0, 44.5, -PI / 2 + 2.0 * PI); go("d", 44.0, 45.2, 2.45)
go("th", 44.6, 49.2, -PI / 2 + 2.24 * PI, "sine"); go("th", 49.2, 53.4, -PI / 2 + 2.0 * PI, "sine")                 # close on their faces: barely turning (about 20 degrees a second at most); seen from above they drift back
go("x", 49.0, 51.0, 0.5, "sine"); go("z", 49.0, 50.0, 0.9, "sine"); go("z", 50.0, 52.0, -0.9, "sine"); go("x", 51.0, 53.0, 0.0, "sine"); go("z", 52.0, 53.0, 0.0, "sine")
go("d", 53.0, 54.6, 3.9, "sine"); go("turn", 53.0, 54.6, K["turn"].at(B(53)) + PI / 2 - 0.25, "sine"); go("dturn", 53.0, 54.6, -PI / 2 + 0.25, "sine")                    # they open to the front like a book
go("d", 55.95, 57.1, 2.3, "sine"); go("turn", 55.2, 57.0, K["turn"].at(B(55)) + 2 * PI - PI / 2 + 0.25, "sine"); go("dturn", 55.5, 56.9, 0.0, "sine")                          # she turns back to him
go("dip", 56.6, 57.8, 1.0, "sine"); places()                     # down into the dip, on the very spot of the first one

# ============================================================ feet: a step a beat, each foot goes where the body will be
def walk(a, n0, n1, first, out=0.10, lift=0.10, every=1.0):
    k = 0; n = n0
    while n < n1 - 0.01:
        s = first if k % 2 == 0 else ("r" if first == "l" else "l"); t = B(n + every * 0.55); land = min(B(n + 1.35 * every), B(n1)); w = under(out)(a, land, s)
        a.step(s, t - 0.62 * every * 0.4875 / SLOW, t, planted(w[0], w[2]), lift); k += 1; n += every


for a, f in ((dad, "l"), (mom, "r")):
    walk(a, 33.5, 41.5, f)
walk(dad, 41.5, 45.5, "l"); walk(mom, 44.5, 46.5, "r")
walk(dad, 45.5, 48.9, "l", lift=0.05, every=1.7); walk(mom, 46.5, 48.9, "r", lift=0.05, every=1.2); walk(dad, 48.9, 53.0, "l"); walk(mom, 48.9, 53.0, "r")      # the close shots: long slow steps
for n in (41.8, 43.0):                                          # turning on her toes
    mom.step("l", B(n), B(n + 0.4), under(-0.24, 0.10), 0.06); mom.step("r", B(n + 0.1), B(n + 0.5), under(-0.20, -0.10), 0.06)
for a, k, o in ((dad, "r", "l"), (mom, "l", "r")):               # open: the outer foot slides far out to the side, and back
    a.step(o, B(53.1), B(53.8), under(0.10), 0.06); a.step(k, B(53.5), B(54.3), under(0.20), 0.06); a.step(k, B(54.35), B(55.05), under(1.15, 0.10), 0.0, "sine"); a.step(k, B(55.35), B(55.95), under(0.05), 0.0, "sine")
mom.step("r", B(55.6), B(56.2), under(-0.12, 0.14), 0.06); mom.step("l", B(56.0), B(56.6), under(0.10), 0.06); dad.step("l", B(55.7), B(56.3), under(0.12), 0.06); dad.step("r", B(56.1), B(56.7), under(0.12), 0.06)
for a, F in ((dad, dip.DAD_FEET), (mom, dip.MOM_FEET)):          # a lunge to hold her; her feet slide out in front of her
    a.step("l", B(56.8), B(57.4), F["l"], 0.10); a.step("r", B(56.95), B(57.5), F["r"], 0.06)

# ============================================================ arms
hold = lambda f, l, y: (lambda actor, t, side: P(t, f, l, y))
half = lambda s: K["d"].at(s) / 2
J = lambda s: (lambda actor, t, side: P(t, s * 0.27, 2.75 + 0.06 * math.sin(t * 2.6), 3.85 + 0.10 * math.sin(t * 6.44)))                    # the joined hands, out to the side
WAIST = lambda actor, t, side: P(t, half(t) - 0.42, -1.30, 2.95)
SHOULD = lambda actor, t, side: P(t, -half(t) + 0.42, -1.12, 4.42)
dad.reach("r", B(33.2), B(34.7), WAIST); mom.reach("l", B(33.2), B(33.9), ang(0.3, 0.7)); mom.reach("l", B(33.9), B(34.4), ang(1.9, 0.55)); mom.reach("l", B(34.4), B(35.1), SHOULD); dad.reach("l", B(33.55), B(34.2), ang(1.1, 1.25)); dad.reach("l", B(34.2), B(35.0), J(-1)); mom.reach("r", B(34.2), B(35.1), J(1))
dad.reach("l", B(41.1), B(41.8), ang(0.75, 0.45)); mom.reach("r", B(41.1), B(41.7), ang(0.10, 0.62)); dad.reach("r", B(41.0), B(41.7), ang(0.10, 0.25)); mom.reach("l", B(41.1), B(41.7), ang(0.10, 0.62))      # she turns with her hands on her skirt, not on his hand
dad.reach("l", B(44.2), B(45.0), J(-1)); mom.reach("r", B(44.2), B(45.0), J(1)); dad.reach("r", B(44.1), B(45.0), WAIST); mom.reach("l", B(44.1), B(44.6), ang(1.9, 0.45)); mom.reach("l", B(44.6), B(45.3), SHOULD)
UPJ = lambda s: (lambda actor, t, side: P(t, s * 0.62, -0.45, 5.50 + 0.04 * math.sin(t * 3.2)))                     # joined high between them
for a, k, g in ((dad, "l", -1), (mom, "r", 1)):
    a.reach(k, B(53.0), B(53.7), (lambda g: lambda actor, t, side: P(t, g * 0.80, 1.3, 4.75))(g), "in"); a.reach(k, B(53.7), B(54.5), UPJ(g), "out")
for a, k in ((dad, "r"), (mom, "l")):                            # the free arm floats down, out and up as they lunge
    a.reach(k, B(53.0), B(53.9), ang(0.30, 0.45), "sine"); a.reach(k, B(54.1), B(55.1), ang(1.0, 1.35), "sine"); a.reach(k, B(55.35), B(56.1), ang(0.35, 0.45), "sine")
dad.reach("l", B(55.25), B(56.2), ang(0.5, 0.95), "sine"); mom.reach("r", B(55.25), B(55.9), ang(0.3, 0.45), "sine")
POSE = dip.arms(dad, mom)                                       # straight from the spin into the dip: his left arm under her back, her far arm behind her, then his right one sweeps up
dad.reach("l", B(56.6), B(57.5), POSE[dad, "l"]); mom.reach("r", B(55.95), B(56.7), POSE[mom, "r"]); dad.reach("r", B(56.2), B(56.8), ang(0.2, 0.5)); dad.reach("r", B(56.9), B(58.0), POSE[dad, "r"])
mom.reach("l", B(56.2), B(56.8), ang(0.4, 0.8)); mom.reach("l", B(56.9), B(57.9), POSE[mom, "l"])

# ============================================================ bodies and heads
for n in np.arange(35, 41, 1.0):                                # the sway: up on the beat, down between, leaning into the turn
    k = 1 if int(n) % 2 else -1
    for a, g in ((dad, 0.035), (mom, 0.05)):
        a.go(B(n - 0.5), B(n + 0.5), "sine", tilt=g * k * (1 if a is dad else -1)); a.go(B(n - 0.5), B(n), "sine", rooty=0.0); a.go(B(n), B(n + 0.5), "sine", rooty=-0.04)
for i, n in enumerate(np.arange(45.5, 52.5, 1.75)):              # close on their faces: one long breath to a side, no beat in it
    for a, g in ((dad, 0.05), (mom, 0.06)):
        a.go(B(n), B(n + 1.75), "sine", tilt=g * (1 if i % 2 else -1) * (1 if a is dad else -1), rooty=-0.02)
for a, g in ((dad, 1), (mom, -1)):                               # the lunge: the body goes over the long leg
    a.go(B(53.0), B(54.0), "sine", tilt=0.0, rooty=0.0); a.go(B(54.25), B(55.05), "sine", tilt=0.20 * g); a.go(B(55.3), B(56.0), "sine", tilt=0.0)
for a in (dad, mom):
    a.go(B(33.0), B(34.6), lean=0.0)
dad.go(B(41.0), B(41.7), twist=-0.30, lean=0.08); dad.go(B(44.2), B(45.0), twist=0.0, lean=0.0)
mom.go(B(41.6), B(42.4), lean=-0.08); mom.go(B(44.0), B(44.6), lean=0.0)


def gaze(a, b, n0, n1, amt=0.8, ease="quad", up=0.0, roll=None):
    y, x = a.look(B(n1), b.head(B(n1))); a.go(B(n0), B(n1), ease, hy=y * amt, hp=x * amt - up, **({} if roll is None else {"hr": roll}))


gaze(mom, dad, 33.2, 34.6, 1.0, roll=0.08); gaze(dad, mom, 33.2, 34.6, 1.0); gaze(mom, dad, 38.0, 39.0, 1.0, roll=-0.10)
mom.go(B(41.6), B(42.2), hp=-0.10, hr=0.0); gaze(mom, dad, 44.0, 44.8, 1.0, roll=0.10); mom.go(B(45.6), B(47.0), "sine", hy=-0.18, hp=0.12, hr=0.08); gaze(mom, dad, 47.2, 49.2, 1.0, "sine", roll=0.0)       # she looks down and away, and back
dad.go(B(47.0), B(49.0), "sine", hr=0.05)
for a in (dad, mom):
    a.go(B(53.0), B(54.2), "sine", hy=0.0, hp=0.0, hr=0.0)
for a, b in ((dad, mom), (mom, dad)):                            # over the joined hands they look at each other
    y, x = a.look(B(55.05), b.head(B(55.05))); a.go(B(54.1), B(54.9), "sine", hy=0.75 * y, hp=x); a.go(B(55.3), B(56.0), "sine", hy=0.0, hp=0.0)
mom.go(B(56.4), B(57.6), hy=dip.MOM_BODY["hy"], hp=dip.MOM_BODY["hp"], hr=0.0); dad.go(B(56.4), B(57.6), hy=dip.DAD_BODY["hy"], hp=dip.DAD_BODY["hp"], hr=0.0)
for a, D in ((mom, dip.MOM_BODY), (dad, dip.DAD_BODY)):
    a.go(B(56.8), B(57.9), "quad", **{k: v for k, v in D.items() if k[0] != "h"})

faces = []                                                      # each has one face from start to end

# ============================================================ light: off, on at the drop, out at the end
spot, cold1, cold2 = H["lights"]
I0 = spot["intensity"]; UP = BG(33)                             # half up from the start, full on the drop
spot = {**spot, "keys": [{"t": -1, "intensity": 0.42 * I0}, {"t": round(UP - 0.03, 3), "intensity": 0.42 * I0}, {"t": round(UP, 3), "intensity": 1.2 * I0}, {"t": round(BG(33.7), 3), "intensity": I0}]}
cold = [cold1, cold2]
for k, t in ((0.45, [-1, round(UP, 3)]), (1.0, [round(UP, 3), round(BG(51.6), 3)]), (1.0, [round(BG(56.3), 3), 999])):  # the shaft: its far wall glows behind them, the near one only a breath in front
    PROPS += [{**H["beam"], "alpha": k * H["beam"]["alpha"], "show": t}, {**H["beam"], "far": False, "edge": 0.8, "alpha": 0.12 * k * H["beam"]["alpha"], "show": t}]
# what the camera comes out from behind: a column right by the lens
PROPS.append({"size": [2.6, 16, 2.6], "pos": [3.7, 7.0, -7.4], "color": "#0A0E1C", "shape": "cylinder", "tess": 48, "show": [-1, round(BG(33.2), 3)], "noShadow": True, "noCollide": True, "noContact": True})

# ============================================================ camera: three.js OrbitControls with damping, always circling them; hard cuts
CAM0 = dip.cam(dip.HALL); C0 = lambda t: mid(t) * (1 - K["dip"].at(t))      # the pair's middle (0, 0 in the dip)


def circle(n0, *keys, ty=3.6, dx=0.0, **kw):
    """A shot from song beat n0; keys: (song beat, angle, height, radius, fov): angle 0 = from the front (-z), + = the camera goes to world +x (screen left). ty: the height it looks at, a number or (beat, height) pairs."""
    h = Track(ty[0][1] if isinstance(ty, list) else ty)
    for n, v in (ty[1:] if isinstance(ty, list) else []):
        h.add(BG(n), v, "sine")
    if isinstance(ty, list):
        h.k[0] = (BG(ty[0][0]), ty[0][1], "step")
    return {"start": max(0.0, BG(n0)), "want": orbiting(lambda t: C0(t) + np.array([dx, h.at(t), 0]), [(BG(k[0]), *k[1:]) for k in keys]), "going": True, **kw}


def ride(n0, n1, who, a, b, fov, y=4.75):
    """Over the shoulder, turning with the pair: the camera stays put in their frame (a, b: forward, left, height) while the hall sweeps past."""
    def f(t):
        u = (t - BG(n0)) / (BG(n1) - BG(n0)); q, l, h = [p + (z - p) * u for p, z in zip(a, b)]; return P(t, q, l, h), P(t, who * (half(t) - 0.3), 0.0, y), fov
    return {"start": BG(n0), "want": f, "going": True}


cam = lambda n, pos, target, fov, ease="quad": {"t": BG(n), "pos": list(pos), "target": list(target), "fov": fov, "ease": ease}
x0 = CAM0[0][0]; WIPE = keyed([cam(30.6, [x0 + 5.6, 2.95, -10.0], [x0 + 5.0, 3.1, 0.0], 50), cam(31.3, [x0 + 3.3, 2.95, -10.0], [x0 + 2.6, 3.1, 0.0], 50, "linear"), cam(32.5, *CAM0, "out")])
ROUND = orbiting(lambda t: C0(t) + np.array([0, 3.35, 0]), [(BG(32.2), 0.0, 2.95, 10.0, 50), (BG(33.2), 0.10, 3.0, 10.0, 50), (BG(37.0), 1.75, 4.2, 12.0, 50)])


def opening(t):
    """Out from behind the column to the match-cut place, then round them as he lifts her."""
    u = min(1.0, max(0.0, (t - BG(32.2)) / (BG(33.2) - BG(32.2)))); u = u * u * (3 - 2 * u); p, q = WIPE(t), ROUND(t); m = lambda a, b: [i + (j - i) * u for i, j in zip(a, b)]; return m(p[0], q[0]), m(p[1], q[1]), p[2] + (q[2] - p[2]) * u


def closing(t):
    """The last orbit comes to rest exactly at the match-cut camera."""
    return LAST(t)


a_ = math.atan2(CAM0[0][0] - CAM0[1][0], CAM0[1][2] - CAM0[0][2])
LAST = orbiting(lambda t: np.array([CAM0[1][0], CAM0[1][1], 0.0]), [(BG(62.6), a_ + 1.35, 6.2, 8.8, 50), (BG(64.3), a_ + 0.42, 4.2, 9.6, 50), (BG(65.3), a_, CAM0[0][1], math.hypot(CAM0[0][0] - CAM0[1][0], CAM0[0][2]), 50), (BG(70), a_, CAM0[0][1], math.hypot(CAM0[0][0] - CAM0[1][0], CAM0[0][2]), 50)])
DOF = lambda stop, focus=None: {"dof": {"fStop": stop, "focalLength": 85, **({"focus": focus} if focus else {})}}
shots = [
    {"start": 0.0, "want": opening, "going": True, **DOF(2.4)},
    circle(37, (37, -0.75, 8.6, 16.0, 48), (42.2, 1.05, 4.6, 11.6, 48), ty=3.6, **DOF(2.4)),
    circle(42.2, (42.2, 0.70, 1.0, 13.0, 52), (46.9, -1.15, 1.9, 11.4, 52), ty=3.75, **DOF(2.4)),
    {**ride(46.9, 49.3, 1, (-3.6, 2.15, 4.55), (-3.4, 1.95, 4.5), 31, 4.62), "require": ["mom"], **DOF(1.4)},           # his head would fill the frame: he is left out of this one
    {**ride(49.3, 51.6, -1, (3.4, 3.1, 4.6), (3.1, 2.8, 4.55), 34, 4.68), **DOF(1.4)},
    circle(51.6, (51.6, 0.0, 19.2, 2.6, 50), (56.3, 1.9, 15.6, 3.6, 50), ty=0.6),
    circle(56.3, (56.3, 0.62, 1.6, 12.8, 54), (61.0, -0.55, 2.2, 12.0, 54), ty=3.45, **DOF(2.4)),
    circle(61.0, (61.0, -0.55, 2.4, 10.4, 48), (62.6, 0.50, 3.2, 9.2, 46), (62.8, 0.60, 3.3, 9.2, 46), ty=3.3, dx=-0.7, **DOF(2.0)),
    {"start": BG(62.6), "want": closing, "going": True, "handheld": 0, "sway": 0, **DOF(2.4)},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.55, "sway": 0.06, "follow": False, "focus": "mom", "require": ["dad", "mom"], "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]
for s, k in zip(shots, damped([(s["start"], e["start"] if e else END, s.pop("want"), s.pop("going")) for s, e in zip(shots, [*shots[1:], None])], damping=0.08)):
    s.update(camKeys=k, pos=k[0]["pos"], target=k[0]["target"], fov=k[0]["fov"])

RIG = {"dad": dad.bake(END + 0.1, FPS), "mom": mom.bake(END + 0.1, FPS)}
ym = cast.young_mom(hang={**hang(mom, END + 0.1, FPS), "front": 0.3}); ym["accessories"] = [{"preset": "youngMomSkirt", "cloth": skirt(mom, END + 0.1, FPS)} if a == "youngMomSkirt" else a for a in ym["accessories"]]
chars = {"dad": {**cast.young_dad(), "position": [2, 0, 0], "rotationY": 0, "bob": False, "autoWalk": False, "rig": RIG["dad"]}, "mom": {**ym, "position": [-2, 0, 0], "rotationY": 0, "bob": False, "autoWalk": False, "rig": RIG["mom"]}}
L = H["light"]
script = {
    "fps": FPS, "duration": END, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.05, "charFlat": 0.32, "envMap": H["envMap"], "title": dip.TITLE, "titleOutline": 5, "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": [], "actions": faces, "shots": shots, "environment": H["environment"], "lights": [spot, *cold], "props": PROPS,
    "blurs": [{"start": -1, "end": round(BG(31.45), 3), "samples": 12, "shutter": 0.012}],
    "lightingOverrides": {**L, "shadowDarkness": 0.3, "vignette": 2.2, "bloom": {"threshold": 0.72, "weight": 0.32, "kernel": 64}, "glow": 0.5, "particles": {"count": 90, "size": 0.025, "color": "#FFEBCF", "area": [9, 13, 9], "alpha": 0.6},
                          "grade": {"globalSaturation": 4, "shadowsHue": 226, "shadowsDensity": 55, "highlightsHue": 222, "highlightsDensity": 8}},
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": END, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T0), "-i", os.path.join(HERE, "..", "song.mp3"), "-vn", "-t", str(END), "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)

bt = lambda i: round((i / FPS + T0 - 0.0425) / 0.4875, 2)          # song beats
for n, a, s, m in (("dad waist", dad, "r", 38), ("mom shoulder", mom, "l", 38), ("dad joined", dad, "l", 38), ("mom joined", mom, "r", 38), ("dad under her back", dad, "l", 59), ("round his neck", mom, "r", 59)):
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
hold = [(35.3, 41), (45.2, 53)]          # her hand in his must not turn round: how far it rolls against the two of them while he holds it
for a_, b_ in hold:
    q = [R.from_euler("y", -K["th"].at(t)) * mom.hand_frame("r", t)[1] for t in np.arange(B(a_), B(b_), 1 / 30)]; print(f"  b{a_}-{b_}: her held hand turns at most {np.degrees(max((q[0].inv() * k).magnitude() for k in q)):.0f} deg")
print("cuts:", [round(s["start"], 2) for s in shots], "ends", END)
