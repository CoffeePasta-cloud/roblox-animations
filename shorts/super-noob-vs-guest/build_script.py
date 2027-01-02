"""Super Noob vs Super Guest, part 1: the ball, the lorry, the falcon kick, the guest who shakes his head, the cafe owner (16:9, 60 fps). Writes script.json, build/timeline.json and a silent build/voice.wav.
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
from sets.city.pbr import MATS  # noqa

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
MOM = (STALL[0] - .1, PV, STALL[2] - 1.85)                       # she stands in front of the crates, her back to the road
F12 = 1 / 12                                                   # the characters move in steps of this (charFps): shots that carry a beat on a step are a whole number of steps long
SHOT("open", 3.75, [(0, T - 12.75), (3.75, T - 9.0)], [(0, (13.6, 7.4, -3.4), (.6, 3.4, 13.0), 42), (.3, (13.2, 7.2, -3.0), (.6, 3.4, 13.0), 42), (3.75, (2.4, 3.3, 5.2), (1.5, 2.7, 15.0), 40)], ease="quad")
SHOT("play", 31 * F12, [(0, T - 9.0), (31 * F12, T - 77 * F12)], [(0, (-3.5, 2.3, 7.8), (.75, 2.35, 14.4), 42), (31 * F12, (-2.9, 2.2, 8.4), (.55, 2.25, 14.4), 40)])
SHOT("lose", 2.3, [(0, T - 77 * F12), (2.3, T - 77 * F12 + 2.3)], [(0, (-4.6, 1.8, 8.9), (-.5, 2.25, 14.0), 43), (.60, (-4.6, 1.8, 8.9), (-.4, 2.1, 13.2), 43), (1.5, (-4.2, 1.6, 9.6), (.6, .9, 8.4), 44), (2.3, (-4.0, 1.5, 9.9), (.9, .7, 6.0), 42)])
SHOT("run", 1.75, [(0, T - 4.0), (1.75, T - 2.25)], [(0, (2.4, .95, .6), (.2, 1.9, 12.0), 46), (1.75, (2.1, .9, 1.3), (.6, 1.7, 9.0), 46)])
SHOT("truck", 1.5, [(0, T - 2.75), (1.5, T - 1.25)], [(0, (-63, 1.3, 11.2), (-110, 5.2, 5.5), 44), (1.5, (-63, 1.25, 11.0), (-104, 5.4, 5.3), 50)], ease="quad", hh=.6)   # the camera stands at the kerb, the lorry comes at it and roars past
SHOT("grab", 2.3, [(0, T - 1.75), (1.35, T - .55), (1.75, T - .38), (2.3, T - .345)], [(0, (11.6, 2.5, 4.3), (0, 2.15, 5.2), 21), (1.1, (11.4, 2.5, 4.3), (0, 2.3, 5.25), 21), (2.3, (10.6, 2.3, 4.4), (0, 2.7, 5.35), 24)], hide=["hero"])
SHOT("loom", 2.7, [(0, T - .345), (2.7, T - .150)], [(0, (-7.0, 1.7, -4.4), (-7.0, 3.5, 6), 53, 0), (2.7, (-3.2, 1.4, -2.3), (-3.6, 3.3, 6), 53, -4)], ease="linear", hide=["hero"])
SHOT("mom", 1.6, [(0, T - .150), (1.6, T - .125)], [(0, (2.3, 3.7, 10.6), (MOM[0], 4.1, MOM[2]), 33, 0), (1.6, (2.5, 3.8, 11.6), (MOM[0], 4.2, MOM[2]), 31, 3)], ease="linear", hide=["hero"])
SHOT("close", 2.0, [(0, T - .125), (2.0, T - .030)], [(0, (-1.5, 2.1, 10.9), (.0, 2.5, 5.2), 46, 0), (2.0, (-1.3, 2.0, 10.1), (.1, 2.45, 5.2), 43, 5)], ease="linear", hide=["hero"])
FAR_SUN = {"keyDir": [.62, -1, -.5]}; NEAR_SUN = {"keyDir": [.62, -1, .5]}   # the sun comes over the camera's shoulder on either side of the road
LEAD = 16 * F12                                                # one shot from behind the kid: first only him and the lorry,
KI = LEAD + 3 * F12                                            # he shoots in: three drawings along one straight line, then the boot lands
SHOT("kick", KI + 2.0, [(0, T - .034), (LEAD, T - .026), (KI - .003, T), (KI + .07, T + .008), (KI + .8, T + .018), (KI + 2.0, T + .034)], [(0, (9.4, 3.7, 10.2), (-4.0, 3.5, 7.4), 50, 0), (LEAD, (9.0, 3.6, 10.5), (-4.0, 3.6, 7.8), 50, 0), (KI, (8.7, 3.5, 10.5), (-6.0, 4.0, 8.5), 48, 0), (KI + 2.0, (8.0, 3.3, 10.6), (-6.6, 3.9, 8.5), 46, -3)], ease="quad", hide=["mom", "seller"])
SHOT("dent", 1.5, [(0, T + .024), (1.5, T + .050)], [(0, (-1.2, 6.9, 12.6), (-9.4, 5.1, 9.0), 46, 4), (1.5, (-1.9, 6.7, 12.0), (-9.6, 5.2, 8.2), 43, -3)], ease="linear")
TW0, TW1 = T + .078, T + .100                                 # the scene time of the wink: his leg is still in the side of the lorry
SHOT("awe", 2.3, [(0, T + .030), (2.3, TW0)], [(0, (-1.9, 3.5, 9.6), (.95, 2.65, 5.1), 32, 0), (2.3, (-1.45, 3.2, 8.9), (.95, 2.6, 5.1), 29, 2)], ease="quad", hide=["hero"], hideProps=["bumper", "door", "mirror", "lamp"])
SHOT("wink", 3.0, [(0, TW0), (3.0, TW1)], [(0, (0, 0, 0), (1, 0, 0), 40)], ease="linear", hide=["kid", "mom", "seller"], hideProps=["wheel", "door", "mirror", "bumper", "lamp", "hood", "wing", "grille"])   # its camera follows from his head, see WINKCAM
SHOT("fly", 1.15, [(0, TW1), (1.15, TW1 + 1.15)], [(0, (-4.4, 4.1, 20.1), (-7.0, 5.2, -8), 56), (.35, (-4.5, 4.1, 20.1), (-9.0, 5.8, -12), 54), (1.15, (-4.7, 4.2, 19.6), (-11, 7.0, -17), 50)], ease="quad", hh=.9, hide=["mom", "seller"], light=FAR_SUN)
SHOT("smash", 1.35, [(0, T + .24), (1.35, T + 1.59)], [(0, (-33, 2.4, -7.0), (-15, 8.0, -14), 58), (.5, (-33.3, 2.4, -6.6), (-16.6, 7.4, -19), 58), (1.35, (-34.0, 2.6, -5.8), (-17, 7.6, -20), 56)], ease="quad", hh=1.2)
SHOT("inside", 1.05, [(0, T + .27), (1.05, T + 1.32)], [(0, (-27.6, 5.0, -32.6), (-14.0, 5.6, -19), 62), (1.05, (-28.4, 5.2, -33.0), (-15.5, 5.4, -21), 62)], ease="quad", hh=1.2)
SHOT("after", 2.2, [(0, T + 2.0), (2.2, T + 4.2)], [(0, (-1.5, 4.6, 19.4), (-15.6, 8.4, -14), 46), (2.2, (-2.0, 4.6, 18.4), (-15.6, 8.6, -14), 42)], ease="quad", hide=["mom"])
TD = T + 30.0                                                  # a piece of scene time of its own, after everything else: he has seen the cafe, his hands open and the ball falls
SHOT("drop", 2.5, [(0, TD), (2.5, TD + 2.5)], [(0, (-6.2, 2.7, 6.9), (-3.25, 2.75, 12.3), 34), (.95, (-6.1, 2.6, 7.1), (-3.3, 2.6, 12.3), 34), (1.5, (-6.3, 2.0, 6.5), (-3.5, 1.75, 12.0), 42), (2.5, (-6.3, 1.9, 6.4), (-3.5, 1.7, 11.9), 42)], ease="quad", hide=["mom", "hero", "seller", "guest", "owner"], light=NEAR_SUN)
SHOT("proud", 3.3, [(0, T + 5.2), (3.3, T + 8.5)], [(0, (1.3, 3.1, 5.2), (-1.0, 3.9, 12.8), 44), (3.3, (.7, 3.3, 6.4), (-.95, 4.1, 12.8), 40)], ease="quad", light=NEAR_SUN)
SHOT("float", 1.7, [(0, T + 8.5), (1.7, T + 10.2)], [(0, (-2.5, 4.6, 17.6), (3.4, 13.0, 1.0), 50), (1.7, (-2.3, 4.5, 17.0), (3.7, 13.6, .6), 45)], ease="quad", hide=["mom", "kid"], light=FAR_SUN)
SHOT("shame", 3.5, [(0, T + 10.2), (3.5, T + 13.7)], [(0, (2.2, 15.8, 8.4), (5.0, 17.5, -1.6), 42), (3.5, (2.7, 16.1, 6.3), (5.0, 18.0, -1.6), 37)], ease="quad", hide=["hero", "kid", "mom"])
GP, AWAY = np.array([5.0, 14.4, -1.6]), np.array([78, 47, 1.5])   # where the guest hangs, and the way he leaves: up along the street, over the roofs, through nothing
away = lambda t: GP + AWAY * max(0, min(1, (t - T - 14.2) / 1.1)) ** 2.2
SHOT("leave", 1.6, [(0, T + 13.7), (1.6, T + 15.3)], [(0, (-3.5, 11.5, 11.0), GP + [0, 2.2, 0], 44), (.5, (-3.5, 11.5, 11.0), GP + [0, 2.0, 0], 43), (.85, (-3.5, 11.5, 11.0), GP + [11, 8.5, 0], 46), (1.6, (-3.5, 11.5, 11.0), GP + [17, 11.5, 0], 42)], ease="quad", hh=.6, hide=["hero", "kid", "mom"])
SHOT("glare", 1.9, [(0, T + 15.3), (1.9, T + 17.2)], [(0, (17, 20.5, -6.5), (-.4, 4.0, 13.2), 23), (1.9, (15.6, 19.2, -5.2), (-.5, 4.0, 13.0), 19)], ease="linear", light=NEAR_SUN, hide=["guest", "kid", "mom", "seller"], hideProps=["ball3"])
SHOT("anger", 2.75, [(0, T + 17.2), (2.75, T + 19.95)], [(0, (1.6, 4.9, 8.0), (-.6, 5.12, 12.8), 34), (2.75, (.9, 4.9, 9.1), (-.6, 4.95, 12.8), 30)], ease="quad", hide=["guest", "kid", "mom", "seller"])
THINK = VT["anger"][0] + .30                                   # in his head: "Is he looking down on me?!"
SHOT("owner", 2.0, [(0, T + 21.0), (2.0, T + 23.0)], [(0, (-3.2, 5.6, 14.6), (-11.6, 4.0, -4), 47), (2.0, (-3.6, 5.1, 13.6), (-11.8, 3.8, -4), 44)], ease="quad", hide=["guest", "hero", "kid", "mom", "seller"], light=FAR_SUN)
SHOT("myshop", 4.6, [(0, T + 23.0), (4.6, T + 27.6)], [(0, (-12.0, 2.4, -3.2), (-9.6, 3.0, 3.5), 42), (4.6, (-11.5, 2.3, -2.0), (-9.6, 2.8, 3.5), 37)], ease="quad", hide=["guest", "hero", "kid", "mom", "seller"], light=NEAR_SUN)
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
DENT = [{"c": [-3.6, 4.9, .6], "r": 5.6, "dir": [1, -.05, -.25], "amp": 2.4, "crumple": .5, "t0": T, "t1": T + .050}]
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
        model("truck_" + n, c, id=n, bake={"t0": T, "fps": 60, "v": b["v"][k0 * 7:]}, show=[T, 999], **({"dent": d} if d else {}))
DK = [(S("grab", 1.25), 0), (S("grab", 2.2), .55), (S("loom", .9), 1), (T - .002, 1), (T + .004, 0)]          # how dark, in scene time: as time slows, until the boot lands
LIGHTS = [{"pos": [x, 3.1, 10.4], "dir": [-x * .012, -.07, 1], "angle": 1.0, "exponent": 9, "range": 60, "color": "#FFF0CF", "intensity": 0, "keys": [[a, round(.15 + 15 * k, 2)] for a, k in DK[:-1]] + [[T, 0]], "parent": "lorry"} for x in (-2.55, 2.55)]
for x in (-2.55, 2.55):
    for img, size, k1, a0 in (("glow", 9.0, .85, .10), ("glint", 7.0, 1.0, .12)):
        PROPS.append({"decal": f"/assets/fx/{img}.png", "unlit": True, "add": True, "billboard": True, "zOffset": 0, "size": [size, size], "pos": [XH + 10.2, 3.1, ZT - x], "keys": [{**q, "pos": [round(q["pos"][0] + 10.2, 3), 3.1, ZT - x], "rotY": 0} for q in drive], "show": [T - 3.2, T], "noContact": True, "noCollide": True,
                      "fade": [[a, round(a0 + k1 * k, 3)] for a, k in DK[:-1]], "grow": [[a, round(.45 + .75 * k, 3)] for a, k in DK[:-1]]})

# ------------------------------------------------------------------ the ball
BR, KS = .42, .66                                              # ball and kid size
BL = BR / KS                                                   # the ball's radius in the kid's own studs
G = 30.0
BY, BZ = -.05, 1.23                                            # the held ball's centre, from the middle of his chest


def body(pose):
    """(rotation, place) of the torso in the character's own studs, as Character.apply does it"""
    g = lambda k: pose.get(k, 0.0)
    Rr = Rot.from_euler("x", g("lean")) * Rot.from_euler("y", g("twist")) * Rot.from_euler("z", g("tilt")); p = np.array([0, 3 + g("rootY"), 0.])
    if g("plant"): w = np.array([0, -1., 0]); p = p + w - Rot.from_rotvec(Rr.as_rotvec() * g("plant")).apply(w)
    return Rr, p


def arm(pose, side):
    g = lambda k: pose.get(("lArm" if side > 0 else "rArm") + k, 0.0)
    return Rot.from_euler("z", side * g("R")) * Rot.from_euler("x", -g("P")), np.array([1.5 * side + g("X"), .65 + g("Y"), g("Z")])


def gap(pose, side, c):
    """from a point (torso frame) to the surface of an arm"""
    A, o = arm(pose, side); q = A.inv().apply(np.array(c) - o); d = np.maximum(np.maximum(np.array([-.5, -1.65, -.5]) - q, q - np.array([.5, .35, .5])), 0)
    return float(np.linalg.norm(d))


def world(pose, pos, yaw, c, k=KS):
    """a point of the torso frame in the world"""
    Rr, p = body(pose); return np.array(pos) + k * Rot.from_euler("y", yaw).apply(Rr.apply(c) + p)


def solve(f, a, b, n=50):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2; fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return (a + b) / 2


HOLD = {"lArmP": 1.05, "rArmP": 1.05, "lArmX": -.20, "rArmX": .20}
rr = solve(lambda r: gap({**HOLD, "lArmR": r}, 1, (0, BY, BZ)) - BL + .012, .1, -.6)      # the palms just press on the ball
HOLD.update(lArmR=round(rr, 4), rArmR=round(rr, 4))
OPEN = {"lArmP": 1.05, "rArmP": 1.05, "lArmX": 0, "rArmX": 0, "lArmR": .12, "rArmR": .12}

# dribbling: one turn = P seconds; u 0 = the hand at the top with the ball under it, .5 = the ball on the ground. The hand rides the ball for |u| < UC, in between the ball flies on its own
P, UC = 7 * F12, .20                                          # seven steps a bounce, so the ball is seen on the ground each time
DRIB = {"lean": .10, "plant": 1, "rArmX": .30, "rArmR": -.06}
PM, PA = 1.12, .27
hand = lambda u: PM + PA * math.cos(2 * PI * u)
DX, DZ = -1.17, 1.42                                            # where the ball bounces, in his own studs (under his right hand)
_w = world(DRIB, KID0, PI, (0, 0, 0)); HX, HZ = KID0[0] - KS * DX, KID0[2] - KS * DZ


def under(p):
    """the height of the ball's centre when it touches the hand from below (arm pitch p)"""
    pz = {**DRIB, "rArmP": p}; Rr, o = body(pz)
    def d(y): c = np.array([DX, (y - KID0[1]) / KS, DZ]); return gap(pz, -1, Rr.inv().apply(c - o)) - BL + .008
    return solve(d, KID0[1] + .2, KID0[1] + 3.4 * KS) if d(KID0[1] + 3.4 * KS) < 0 else None
GY = PV + BR
YR = under(hand(UC)); TF = (.5 - UC) * P; VR = (YR - GY) / TF - G * TF / 2


def bounce_y(u):
    u = min(u % 1, 1 - u % 1)
    if u < UC: return under(hand(u))
    d = (u - UC) * P; return YR - VR * d - G * d * d / 2
b0 = world({**HOLD}, KID0, PI, (0, BY, BZ)); TG = T - 11.0; DROP = TG - (2 * (b0[1] - GY) / G) ** .5            # first touch of the ground, let go
N = math.floor((T - 5.95 - TG) / P - .5)
TL = TG + (N + .5 + UC) * P                                      # the last push, too hard
GR = {"lean": 1.0, "plant": 1, **HOLD, "headPitch": .1}
ry = solve(lambda y: world({**GR, "rootY": y}, (0, 0, 0), 0, (0, BY, BZ))[1] - BR, -1.6, .2)
GR.update(rootY=round(ry, 4), lLegY=round(-ry, 4), rLegY=round(-ry, 4))                                  # down to the ball: he squats as far as his arms need
GOT = T - 1.75 + 4 * F12 - .002                                                 # he has it in both hands
GOAL = world(GR, KID, PI / 2, (0, BY, BZ))
def ball_path():
    """rows (t, x, y, z): held, dropped, dribbled, then it gets away and rolls to where he will pick it up"""
    rows, t = [], DROP - 1 / 60
    while t < TL:
        if t < TG:
            d = max(0, t - DROP); k = min(1, d / (TG - DROP)); rows.append((t, b0[0] + (HX - b0[0]) * k, b0[1] - G * d * d / 2, b0[2] + (HZ - b0[2]) * k))
        else: rows.append((t, HX, bounce_y((t - TG) / P + .5), HZ))
        t += 1 / 60
    t0, x, y, z, vy, n = t, HX, rows[-1][2], HZ, -VR - 4, 0
    while t < GOT + .02:
        d = t - t0; y += vy / 60; vy -= G / 60; fl = (PV if z > 11 else 0) + BR
        if y < fl and vy < 0: y = fl; vy = (8.3 if n == 0 else -vy * .70) if abs(vy) > 1.2 else 0; n += 1
        k = min(1, d / 3.3); q = 1 - (1 - k) ** 2.1
        x = HX + (GOAL[0] - HX) * q; z = HZ + (GOAL[2] - HZ) * q
        rows.append((t, x, y, z)); t += 1 / 60
    return rows
BALL = ball_path()
def rolling(rows):
    v, q = [], Rot.identity()
    for a, b in zip(rows, rows[1:] + rows[-1:]):
        v += [round(float(x), 3) for x in a[1:]] + [round(float(x), 4) for x in q.as_quat()]
        d = np.subtract(b[1:], a[1:]); q = Rot.from_rotvec([d[2] / BR + .01, 0, -d[0] / BR]) * q
    return v
model("ball", BALL[0][1:], scale=BR / .62, bake={"t0": BALL[0][0], "fps": 60, "v": rolling(BALL)}, show=[DROP, GOT], id="ball")

# ------------------------------------------------------------------ people
skin = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
LETGO = TD + 13 * F12 - .003                                        # his hands open
CHARS["hero"] = {"position": [0, -40, 0], "outfit": False, "face": "bigbusiness", "faceY": .10, "show": [VT["kick"][0] + LEAD, 999], "bob": False, "autoWalk": False, "accessories": [
    {"file": "/assets/city/cape_clasp.glb", "joint": "root", "at": [0, 0, 0]},
    {"file": "/assets/city/cape.glb", "joint": "root", "at": [0, 0, 0], "wind": {"top": TOP, "len": LEN, "back": BACK, "rate": 1.5, "cape": [
        [T - .03, 2.2, .24, 0], [T + .03, 1.9, .26, .15], [T + .12, 1.35, .30, .35], [T + .16, 1.25, .30, .35], [T + .30, 2.0, .30, .1], [T + .62, 2.5, .2, 0], [T + .95, .5, .2, .1], [T + 1.5, .30, .14, .12], [T + 3.0, .26, .10, .12], [T + 9, .24, .10, .12]]}}]}
CHARS["kid"] = {"position": list(KID0), "rotationY": PI, "scale": KS, "headScale": 1.3, "outfit": "/assets/clothing/city_kid.png", "face": "decal_72", "colors": skin("#D9A077"), "bob": False, "accessories": [
    {"preset": "shortHair", "color": "#5B3A24"}, {"file": "/assets/city/ball.glb", "joint": "root", "scale": BR / .62 / KS, "at": [0, BY, BZ], "show": [[-99, DROP], [GOT, T + 5.18], [TD - .1, LETGO]]}]}
CHARS["mom"] = {**cast.mom(extra=[{"file": "/assets/city/bag.glb", "joint": "lsh", "at": [0, -2.02, .1], "show": [-99, T - .19]}]), "face": "chuckles", "position": list(MOM), "rotationY": 0, "bob": False}
CHARS["seller"] = {"position": [STALL[0] + 4.4, PV, STALL[2] - .2], "rotationY": -PI / 2 - .25, "outfit": "/assets/clothing/city_seller.png", "face": "decal_43", "colors": skin("#CC8E69"), "accessories": [{"preset": "shortHair", "color": "#2B2320"}], "bob": False}

# kid: dribbles, the ball gets away, he runs after it, picks it up with his back to the lorry
dr = [(T - 12.9, {**HOLD, "headPitch": -.10, "headYaw": -.35, "headRoll": .1}), (T - 12.3, {"headYaw": -.30, "headRoll": -.08}), (T - 11.8, {"headPitch": .30, "headYaw": 0, "headRoll": 0}, "quad"), (DROP, {"headPitch": .34, "lean": 0, "plant": 1}), (DROP + .12, {"lArmR": .22, "lArmX": 0, "lArmP": .6, **{k: v for k, v in DRIB.items()}, "rArmR": .16, "rArmP": 1.35}, "out")]
u = -UC - .02                                                 # from the first catch on the hand is where the ball is
while TG + (u + .5) * P < TL + .12:
    for j in range(20):
        t = TG + (u + .5) * P
        if t > TL + .12: break
        dr.append((t, {"rArmP": round(hand(u), 4), "rArmR": DRIB["rArmR"], "lArmP": .25, "lArmR": .25, "headPitch": round(.30 - .06 * math.cos(2 * PI * u), 3), "headYaw": -.20}, "linear")); u += .05
# a proud look up at mom in between
dr += [(TL + .22, {"rArmP": 1.35, "headPitch": .1, "headYaw": 0}, "out"), (T - 5.55, {"rArmP": 1.3, "rArmX": 0, "rArmR": 0, "plant": .5, "headPitch": -.2, "lArmP": .6}, "out"), (T - 5.2, {"rArmP": 1.15, "lArmP": 1.0, "headPitch": .15, "headYaw": 0, "lean": .12}, "quad"), (T - 4.6, {"rArmP": 1.2, "lArmP": 1.15, "headPitch": .3, "lean": .16}), (T - 4.35, {"rArmP": .9, "lArmP": .9, "headPitch": .25})]
track("kid", *dr, a=T - 12.9, b=T - 4.15, fade=.01, breathe=0)
at("kid", T - 12.7, KID0, PI)
at("kid", T - 4.3, KID0, PI)
RUN0, RUN1 = T - 4.2, T - 2.15
at("kid", T - 4.2, KID0, PI - .1, "quad")
at("kid", RUN1, (KID[0] - .1, 0, KID[2] + .6), PI - .25, "linear")
act("kid", T - 4.15, RUN1 + .1, "keys", keys=[{"t": 0, "lArmP": 1.15, "rArmP": 1.15, "lArmR": .1, "rArmR": .1, "headPitch": .18}, {"t": .5, "lArmP": 1.3, "rArmP": 1.05}, {"t": 1.0, "lArmP": 1.05, "rArmP": 1.3}, {"t": 1.5, "lArmP": 1.3, "rArmP": 1.15}, {"t": 2.1, "lArmP": 1.2, "rArmP": 1.2}], only=["lArmP", "rArmP", "lArmR", "rArmR", "headPitch"], fadeIn=.2, fadeOut=.1)
at("kid", T - 2.0, KID, PI / 2, "out")
CROUCH = {k: GR[k] for k in ("rootY", "lLegY", "rLegY", "lean", "plant")}
STANDUP = {"rootY": 0, "lLegY": 0, "rLegY": 0}
UP = {**STANDUP, "lean": -.08, "plant": .6, **HOLD, "headPitch": .22, "headYaw": 0, "headRoll": 0}
COWER = {**HOLD, "lean": .34, "plant": .8, "headPitch": -.02, "headRoll": .10, "headYaw": .62}
yK = lambda a, b: math.atan2(b[0] - a[0], b[2] - a[2])
s_ = lambda n, u: S(n, u)
STUN = {**HOLD, "lean": -.04, "plant": .8, "headPitch": -.22, "headYaw": 0, "headRoll": 0}                     # frozen, staring up at him
DROPP = {**HOLD, "lean": -.03, "plant": .8, "headPitch": -.10, "headYaw": 0, "headRoll": 0, "twist": 0}
NB = (-7.5, 6.4, 9.4)                                         # where the hero hangs in the air
YB = yK(KID, NB)
track("kid", (T - 2.05, {"lean": .1, "plant": 1, "lArmP": .7, "rArmP": .7}), (T - 1.64, {**CROUCH, "lArmP": 1.05, "rArmP": 1.05, "lArmR": .15, "rArmR": .15, "headPitch": .1}, "quad"), (GOT, GR, "quad"), (GOT + .05, {}), (T - 1.06, UP, "outBack"), (T - 1.0, {"headRoll": .12}), (T - .80, {"headRoll": .1, "headPitch": .16}),
      (T - .64, {"headRoll": 0, "headPitch": -.05, "lean": -.12, "rootY": .12}, "out"), (T - .55, {"rootY": 0, "headYaw": .55}, "quad"), (s_("grab", 1.72), {"headYaw": .95, "headPitch": -.12}, "quad"),
      (s_("loom", .5), {"headYaw": .2, "headPitch": -.22, "lean": -.16}, "quad"), (s_("loom", 2.6), {"headPitch": -.30, "lean": -.24, "headYaw": 0}, "linear"),
      (s_("close", .25), {"lean": -.20, "headPitch": -.26}), (s_("close", 1.05), {**COWER, "lean": .12}, "quad"), (s_("close", 1.9), {"lean": .30, "headPitch": .22, "headRoll": .14}, "quad"),
      (T + .004, {"lean": .30, "headPitch": .22, "headYaw": .2}, "linear"), (T + .022, STUN, "outBack"), (s_("awe", 2.2), {"lean": -.10, "headPitch": -.32, "headRoll": -.06}, "linear"),
      (T + .30, {"headPitch": -.30, "headYaw": 0}), (T + .9, {"headPitch": -.06}), (T + 2.0, {"headPitch": -.10, "headYaw": 0, "lean": -.03}), (T + 5.1, {"headPitch": -.14, "lean": -.02}),
      (T + 5.2, {"lArmP": .35, "rArmP": .35, "lArmR": .2, "rArmR": .2, "headPitch": -.18, "headYaw": 0}), (T + 18.8, {"headPitch": -.18}), (T + 18.95, {"headPitch": -.08, "headYaw": .0, "lArmP": 2.72, "rArmP": 2.72, "lArmR": .5, "rArmR": .5, "lean": -.05, "twist": 0}), (T + 19.7, {"headYaw": .10}), (T + 20.2, {"headYaw": -.12, "lean": .0}, "quad"), (T + 21, {"headYaw": -.10}), (TD - .1, {**DROPP}, "linear"), (LETGO, {"headPitch": -.12, "lean": -.05}, "linear"), (LETGO + .25, {**OPEN, "lArmR": .34, "rArmR": .34, "lArmP": .95, "rArmP": .95, "lean": -.10, "headPitch": -.16}, "out"), (TD + 2.5, {"lArmP": .55, "rArmP": .55, "headPitch": -.12, "headRoll": .05}, "quad"), fade=.15, breathe=0)
# the ball falls out of his hands, bounces and rolls off the kerb
STAND_K, STAND_H = (-3.3, PV, 12.3), (-.6, PV, 12.8)
LOOK = yK((0, 0, 12), (-15, 0, -15))
c0 = world({**DROPP, "headPitch": 0, "lean": -.05}, STAND_K, LOOK, (0, BY, BZ)); fw = np.array([math.sin(LOOK), 0, math.cos(LOOK)]); rows, y, vy, d = [], c0[1], 0.0, 0.0
for i in range(int(3.2 * 60)):
    d += .95 * math.exp(-.55 * i / 60) / 60; x, z = c0[0] + fw[0] * d, c0[2] + fw[2] * d; rows.append((LETGO + i / 60, x, y, z)); vy -= G / 60; y += vy / 60; fl = (PV if z > 11 else 0) + BR
    if y < fl and vy < 0: y = fl; vy = -vy * .62 if vy < -1.6 else 0
BALL2 = rows
model("ball", rows[0][1:], scale=BR / .62, bake={"t0": LETGO, "fps": 60, "v": rolling(rows)}, show=[LETGO, 999], id="ball2")
model("ball", rows[-1][1:], scale=BR / .62, show=[T + 5.19, TD - .1], id="ball3")
at("kid", T - .80, KID, PI / 2)
at("kid", s_("grab", 1.55), KID, PI / 2 - .1, "quad")
at("kid", s_("loom", .7), KID, -PI / 2 - .18, "quad", turn=.01)
at("kid", s_("close", 1.9), KID, -PI / 2 + .10, "linear")
at("kid", T + .004, KID, -PI / 2 + .10, "linear")
at("kid", T + .024, KID, YB, "quad")
at("kid", T + .6, KID, YB, "linear")
at("kid", T + 1.35, KID, YB, "linear"); at("kid", T + 1.95, STAND_K, LOOK + 2 * PI, "step"); at("kid", T + 5.15, STAND_K, LOOK + 2 * PI, "linear"); at("kid", T + 5.2, (-3.5, PV, 13.4), yK((-3.5, 0, 13.4), STAND_H), "step")
at("kid", T + 29, STAND_K, LOOK, "step")
faces("kid", (-99, "decal_72"), (T - 7.6, "tongue"), (T - 5.75, "mindblown"), (T - 4.55, "decal_72"), (T - .72, "mindblown"), (s_("grab", 1.55), "flabbergasted"), (s_("close", .95), "decal_40"), (T + .004, "flabbergasted"), (s_("awe", .55), "decal_70"), (T + .30, "flabbergasted"), (T + 5.2, "mindblown"), (T + 18.85, "flabbergasted"), (TD - .1, "flabbergasted"), (LETGO - .25, "nooo"))

# mom and the seller
track("mom", (T - 13, {"rArmP": 1.15, "rArmR": -.1, "lArmP": .12, "headPitch": .15}), (T - 11.9, {"rArmP": .95, "headPitch": .22, "headYaw": .12}), (T - 11.0, {"rArmP": 1.25, "headYaw": -.1}), (T - 10.1, {"rArmP": .9, "headPitch": .05}), (T - 9.3, {"rArmP": 1.2, "headPitch": .2}), (T - 8.3, {"rArmP": 1.0, "headPitch": .0, "headYaw": .05}), (T - 7.4, {"rArmP": 1.3, "headPitch": .2}), (T - 6.2, {"rArmP": 1.0}), (T - 4, {"rArmP": 1.2, "headPitch": .1}), (T - 2, {"rArmP": .9}),
      (T - .55, {"rArmP": .8, "headYaw": 0}), (s_("grab", 2.25), {"rArmP": .7, "headPitch": 0, "lean": 0}), (s_("mom", .28), {"rArmP": .7, "lArmP": .2, "lean": -.10, "headPitch": -.05}, "quad"), (s_("mom", .95), {"rArmP": 1.72, "rArmR": .12, "lArmP": 1.35, "lArmR": .3, "lean": .22, "headPitch": -.18, "headRoll": .06}, "quad"), (s_("mom", 1.6), {"rArmP": 1.85, "lArmP": 1.5, "lean": .28, "headPitch": -.22, "headRoll": .1}, "linear"),
      (T + .3, {"rArmP": 1.6, "lArmP": 1.3, "lean": .1, "headPitch": 0, "headRoll": 0}), (T + 1.2, {"rArmP": 2.75, "lArmP": 2.75, "rArmR": .5, "lArmR": .5, "lean": -.05, "headPitch": -.08}), (T + 9, {"headPitch": -.06}), (T + 19.4, {"headYaw": .12}), (T + 20.3, {"headYaw": .22, "headPitch": .05}, "quad"), (T + 21, {"headYaw": .2}), fade=.05)
YM = yK(MOM, KID) % (2 * PI)
at("mom", T - 13, MOM, .18); at("mom", T - .9, MOM, .18); at("mom", s_("grab", 2.2), MOM, YM, "quad"); at("mom", T + 1.9, MOM, YM, "linear"); at("mom", T + 2, (2.9, PV, 16.2), PI + .4, "step")
faces("mom", (-99, "chuckles"), (s_("loom", .8), "flabbergasted"), (s_("mom", .42), "nooo"), (T + .5, "flabbergasted"))
track("seller", (T - 13, {"lArmP": .5, "rArmP": .9, "headPitch": .05}), (T - 12, {"rArmP": 1.3, "headRoll": .1}), (T - 11, {"rArmP": .8, "headRoll": 0}), (T - 10, {"rArmP": 1.2, "headPitch": .2}), (T - 8.5, {"rArmP": .7}), (T - 7, {"rArmP": 1.2, "headRoll": -.08}), (T - 1, {"rArmP": .6}), (T - .3, {"headYaw": .8, "rArmP": .5}), (T + .3, {"lArmP": 2.6, "rArmP": 2.6, "lArmR": .5, "rArmR": .5}), (T + 9, {}), fade=.05)
faces("seller", (-99, "decal_43"), (T - .4, "flabbergasted"))

# the bag falls, the apples hang in the air (slow motion)
hand = (MOM[0] - 1.45, PV + 1.7, MOM[2] - .3)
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
def leg(pose, yaw, d, side=1):
    """pitch and roll that point a leg along the world direction d in this pose"""
    g = lambda k: pose.get(k, 0.0)
    Rr = Rot.from_euler("x", g("lean")) * Rot.from_euler("y", g("twist")) * Rot.from_euler("z", g("tilt")); d = np.array(d, float); d /= np.linalg.norm(d)
    l = (Rot.from_euler("y", yaw) * Rr).inv().apply(d); return math.asin(l[2]), side * math.atan2(l[0], -l[1])
def left_foot(pose, yaw, foot, reach=1.9):
    """where he must stand for the sole of his left foot to be at `foot`"""
    g = lambda k: pose.get(k, 0.0)
    Rr = Rot.from_euler("x", g("lean")) * Rot.from_euler("y", g("twist")) * Rot.from_euler("z", g("tilt")); Rl = Rot.from_euler("z", g("lLegR")) * Rot.from_euler("x", -g("lLegP"))
    return np.array(foot) - Rot.from_euler("y", yaw).apply(np.array([0, 3 + g("rootY"), 0]) + Rr.apply(np.array([.5, -1, 0]) + Rl.apply([0, -reach, 0])))
# the falcon kick: chest to the kid, the left leg straight out into the side of the lorry's box, just behind the cab, the right knee pulled up against the chest
KP = np.array([-10.4, 4.9, 9.22])
KD = np.array([-.60, -.28, -.75]); KD /= np.linalg.norm(KD)      # the way he kicks: his whole body lies in the air along this line, head last
def lying(axis, look):
    """(yaw, lean, tilt) of a body whose legs point along `axis` and whose chest is turned to `look` as far as that allows"""
    u = -np.array(axis, float); f = np.array(look, float); f -= u * (f @ u); f /= np.linalg.norm(f)
    return [float(v) for v in Rot.from_matrix(np.column_stack([np.cross(u, f), u, f])).as_euler("YXZ")]
CHEST = np.array([KID[0], 3.0, KID[2]])                         # the kid's face
YH, le_, ti_ = lying(KD, CHEST - (KP - KD * 3))
KICK = {"lean": round(le_, 4), "twist": 0, "tilt": round(ti_, 4), "lLegP": 0, "lLegR": .02, "rLegY": 1.0, "rLegZ": .98, "rLegP": -.10, "rLegR": .02, "lArmP": -.25, "lArmR": .95, "rArmP": .75, "rArmR": .50}
def head_to(look, amt):
    """neck angles that turn his face to `look`, upright in the world, amt 0..1 of the way"""
    z = np.array(look, float) / np.linalg.norm(look); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); b = Rot.from_euler("y", YH) * Rot.from_euler("x", le_) * Rot.from_euler("z", ti_)
    y, x_, z_ = (Rot.from_rotvec((b.inv() * Rot.from_matrix(np.column_stack([x, np.cross(z, x), z]))).as_rotvec() * amt)).as_euler("YXZ"); return {"headYaw": round(float(y), 4), "headPitch": round(float(x_), 4), "headRoll": round(float(z_), 4)}
HL = head_to(KD, .80); KICK.update(HL)                          # his eyes are on the lorry: in the air, and as the boot goes in
H0 = left_foot(KICK, YH, KP)
YH2 = YH
# in the slow motion his boot stays in the hole it made: he goes with the side of the lorry (crash_sim's motion), a little deeper as the metal gives way
LQ = np.array(SIM["truck"]["v"]).reshape(-1, 7)[9 * 60:]; Lq0 = Rot.from_quat(LQ[0][3:]); Lc = Lq0.inv().apply(KP - LQ[0][:3])
def lorry_side(t):
    f = max(0, (t - T) * 60); i = int(f); g = lambda k: LQ[k][:3] + Rot.from_quat(LQ[k][3:]).apply(Lc) - KP
    return g(i) + (g(i + 1) - g(i)) * (f - i)
sink = lambda t: KD * 2.5 * (1 - (1 - min(1, max(0, (t - T) / .050))) ** 2.4)
hero_at = lambda t: H0 + lorry_side(t) + sink(t)
def hero_head(t, up=1.62):
    """the middle of his head in the kick"""
    return hero_at(t) + Rot.from_euler("y", YH).apply(np.array([0, 3, 0]) + (Rot.from_euler("x", le_) * Rot.from_euler("z", ti_)).apply([0, up, 0]))
at("hero", T - .026, H0 - KD * 17, YH); at("hero", T, H0, YH, "linear")            # one straight line, from over the street into the side of the lorry
for i in range(1, 41): at("hero", T + (TW1 - T) * i / 40, hero_at(T + (TW1 - T) * i / 40), YH, "linear")
# the wink's camera: the kid's eyes, his head in the middle of the picture, the leg running off into the lorry
CD = np.array([KID[0], 3.6, KID[2]]) - hero_head((TW0 + TW1) / 2); CD /= np.linalg.norm(CD)
HK = {**head_to(CD, .9), "headRoll": -.62}
wk = next(q for q in SHOTS if q["start"] == VT["wink"][0]); wk["keys"] = []
for u in np.linspace(0, 3, 13):
    h = hero_head(S("wink", u)) + np.array([0, .05, 0]); k = u / 3; wk["keys"].append({"t": round(wk["start"] + u, 4), "pos": r3(h + CD * (8.3 - 1.3 * k)), "target": r3(h), "fov": 44 - 3 * k, "roll": round(math.radians(-5 * k), 4), "ease": "linear"})
wk.update(pos=wk["keys"][0]["pos"], target=wk["keys"][0]["target"], fov=44)
YL = PI if abs(YH2 - PI) < PI else -PI
at("hero", T + .62, STAND_H, YL + .2, "in")
lk = min((LOOK + 2 * PI * n for n in (-1, 0, 1)), key=lambda a: abs(a - YL)); at("hero", T + 1.9, STAND_H, lk, "quad"); at("hero", T + 5.15, STAND_H, lk, "linear"); at("hero", T + 5.2, STAND_H, YL - .10, "step")
yg = yK(STAND_H, GP); yg = min((yg + 2 * PI * n for n in (-1, 0, 1)), key=lambda a: abs(a - YL))
at("hero", T + 8.45, STAND_H, YL - .10, "linear"); at("hero", T + 8.5, STAND_H, yg, "step"); at("hero", T + 13.0, STAND_H, yg, "linear"); at("hero", T + 15.3, STAND_H, yg - .05, "linear")
STAND = {"lean": 0, "plant": 0, "tilt": 0, "twist": 0, "headPitch": 0, "headYaw": 0, "headRoll": 0, "lArmR": .16, "rArmR": .16, "lArmP": .06, "rArmP": .06, "rLegR": .1, "lLegR": .1, "lArmX": 0, "rArmX": 0, "lArmZ": 0, "rArmZ": 0}
# dusting his hands off: the arms meet in front of the chest and brush past each other, left over right, right over left
DUST, t0, DU = [], T + 5.2 + 4 * F12, 3 * F12
def meet(p, x=.66):
    """the roll that brings the hand to the middle of the chest at arm pitch p"""
    f = lambda r: min(arm({"lArmP": p, "lArmR": r, "lArmX": -x}, 1)[0].apply([a, -1.65, b])[0] for a in (-.5, .5) for b in (-.5, .5)) + 1.5 - x + .09
    return round(solve(f, 0, -1.5), 4)
for i in range(7):                                            # only the arms move, the rest of him stands still
    q = 1 if i % 2 else -1
    DUST += [(t0 + DU * i, {"lArmP": 1.0 + .17 * q, "rArmP": 1.0 - .17 * q, "lArmR": meet(1.0 + .17 * q), "rArmR": meet(1.0 - .17 * q), "lArmX": -.66, "rArmX": .66}, "quad")]
t1 = t0 + DU * 6
FLYIN = {**KICK, "lArmP": -.5, "lArmR": .5, "rArmP": -.2, "rArmR": .7}
track("hero", (T - .026, FLYIN), (T - .009, FLYIN), (T, KICK, "linear"), (T + .034, {"lArmR": 1.05, "rArmR": .58}, "linear"), (s_("dent", 1.5), {"lArmR": 1.12, "rArmR": .64}, "linear"),
      (s_("wink", .25), {"lArmR": 1.20}, "linear"), (s_("wink", .58), HK, "quad"), (s_("wink", 1.33), {}), (s_("wink", 1.66), {"headRoll": HK["headRoll"] + .34}, "outBack"), (s_("wink", 2.60), {"headRoll": HK["headRoll"] + .30, "lArmR": 1.28, "rArmR": .72}, "linear"), (s_("wink", 3.0), HK, "quad"),
      (T + .34, {"headRoll": 0, "headYaw": 0, "headPitch": .1, "lLegP": .15, "lLegR": .1, "rLegY": 0, "rLegZ": 0, "rLegP": -.1, "rLegR": .1, "lArmR": .9, "rArmR": .9, "lArmP": .2, "rArmP": .2, "twist": 0, "tilt": 0, "lean": 0}), (T + .62, {"rLegP": 0, "lLegP": 0, "rLegR": .12, "lLegR": .12}, "in"), (T + .74, {"lean": .42, "plant": .8, "lArmR": .5, "rArmR": .5, "headPitch": -.2}, "out"), (T + 1.3, STAND, "quad"),
      (T + 5.19, {"headPitch": .26}), (T + 5.2, {"headPitch": .26, "headYaw": 0, "headRoll": 0}),
      *DUST, (t1 + .30, {"lArmP": .9, "rArmP": .9, "lArmR": -.1, "rArmR": -.1}, "quad"), (t1 + .62, {"lArmP": -.30, "rArmP": -.30, "lArmR": .62, "rArmR": .62, "lArmX": 0, "rArmX": 0, "lean": -.12, "plant": .8, "headPitch": -.20, "headRoll": 0, "tilt": 0}, "outBack"), (T + 7.9, {"headYaw": .14, "headPitch": -.22}, "quad"), (T + 8.45, {"headYaw": .18}),
      (T + 8.5, {**STAND, "headPitch": -.10}), (T + 9.1, {"headPitch": -.42, "lArmR": .3, "rArmR": .3}, "outBack"), (T + 10.2, {"headPitch": -.44}), (T + 15.3, {**STAND, "headPitch": -.34, "lArmP": .1, "rArmP": .1, "lArmR": .34, "rArmR": .34, "lean": .05, "plant": 1}), (T + 16.3, {"lean": .09}, "quad"), (T + 17.2, {"headPitch": -.30, "lean": .05}), (T + 17.9, {"headPitch": .02, "headYaw": .10, "lean": .12}, "quad"), (T + 18.9, {"headPitch": .05, "headRoll": .05}, "linear"), fade=.001, a=T - .03, breathe=0)
faces("hero", (-99, "bigbusiness"), (s_("wink", 1.50), "bigbusiness_wink"), (s_("wink", 2.60), "bigbusiness"), (T + 8.5, "mindblown"), (T + 15.2, "decal_84"))

# ------------------------------------------------------------------ super guest: hangs in the sky, face in his hand, shakes his head, leaves. One face only: the smile
WH = {k: "#FFFFFF" for k in ("head", "arms", "torso", "legs", "skin")}
CHARS["guest"] = {"position": [0, -60, 0], "outfit": "/assets/clothing/guest_male.png", "body": "male", "colors": WH, "face": "old_smile", "bob": False, "autoWalk": False, "accessories": [
    {"file": "/assets/accessories/guest_cap.glb", "joint": "neck", "top": 5.38, "offset": [0, 0, .165], "rotY": PI / 2}, {"file": "/assets/city/cape_blue_clasp.glb", "joint": "root", "at": [0, 0, 0]},
    {"file": "/assets/city/cape_blue.glb", "joint": "root", "at": [0, 0, 0], "wind": {"top": TOP, "len": LEN, "back": BACK, "rate": 1.2, "cape": [[T + 8, .75, .30, .35], [T + 11, .62, .32, .30], [T + 13.9, .80, .30, .2], [T + 14.2, .55, .30, .1], [T + 14.5, .42, .30, 0], [T + 16, .42, .30, 0]]}}]}
YG = yK(GP, STAND_H)
at("guest", T + 8.3, GP + [0, 1.2, 0], YG)
for i in range(1, 12): at("guest", T + 8.3 + .5 * i, GP + [0, 1.2 * max(0, 1 - i / 4) ** 2 + .22 * math.sin(i * .5 * 2.2), 0], YG, "linear")
YA = math.atan2(AWAY[0], AWAY[2]); YA = min((YA + 2 * PI * n for n in (-1, 0, 1)), key=lambda a: abs(a - YG))
at("guest", T + 14.0, GP + [-.5, -1.1, 0], YA, "quad"); at("guest", T + 14.2, GP + [-.7, -1.3, 0], YA, "linear")
for i in range(1, 11): at("guest", T + 14.2 + .11 * i, away(T + 14.2 + .11 * i), YA, "linear")
PALM = {"rArmP": 2.81, "rArmR": 1.12, "rArmX": .35, "rArmZ": .75, "rArmY": .70, "lArmP": .10, "lArmR": .26, "lLegP": .12, "rLegP": -.18, "lLegR": .05, "rLegR": .05, "headPitch": .16, "lean": .06}
sh = [(T + 10.2 + 9 * F12 + 4 * F12 * i, {"headYaw": .30 * (1 if i % 2 else -1) * (.9 if i < 7 else .5), "twist": .05 * (1 if i % 2 else -1)}, "quad") for i in range(7)]
track("guest", (T + 8, {"lArmP": .12, "rArmP": .12, "lArmR": .30, "rArmR": .30, "lLegP": .12, "rLegP": -.18, "lLegR": .05, "rLegR": .05, "headPitch": .14, "lean": .06}), (T + 10.35, {}), (T + 10.85, PALM, "quad"), *sh, (T + 13.45, {"headYaw": 0, "twist": 0}, "quad"), (T + 13.75, {"rArmP": .3, "rArmR": .3, "rArmX": 0, "rArmY": 0, "rArmZ": 0, "headPitch": .05}, "quad"), (T + 14.0, {"lean": .55, "lArmP": -.9, "rArmP": -.7, "headPitch": -.35, "lLegP": 1.0, "rLegP": .6}, "quad"), (T + 14.2, {"lean": .62, "lArmP": -1.0, "rArmP": -.8}, "linear"),
      (T + 14.28, {"lean": 1.02, "rArmP": 3.05, "rArmR": -.05, "lArmP": -.1, "lArmR": .15, "lLegP": .04, "rLegP": -.06, "headPitch": -.75}, "out"), (T + 16, {}), fade=.01, a=T + 8)
CHARS["guest"]["show"] = [VT["float"][0], VT["glare"][0]]     # (video time)

# ------------------------------------------------------------------ the cafe owner: runs up, sees it, goes down on his knees
CHARS["owner"] = {"position": [0, -80, 0], "outfit": "/assets/clothing/city_barista.png", "face": "flabbergasted", "faceY": .04, "colors": skin("#CC8E69"), "bob": False, "accessories": [{"preset": "shortHair", "color": "#6E4A2C"}], "show": [VT["owner"][0], 999]}
OW = (-9.5, 0, 3.5); YO = yK(OW, (-16.5, 0, -18)) + 2 * PI                 # in the road, well clear of the wreckage
at("owner", T + 20.9, OW, YO)
KN = T + 21 + 9 * F12                                          # his knees hit the road
KNEEL = {"rootY": -1, "lLegP": -PI / 2, "rLegP": -PI / 2, "lLegY": -.5, "rLegY": -.5, "lLegZ": .78, "rLegZ": .78, "lLegR": 0, "rLegR": 0}
track("owner", (T + 20.9, {"lean": -.06, "lArmP": .25, "rArmP": .25, "lArmR": .25, "rArmR": .25, "headPitch": -.12}), (T + 21 + 4 * F12, {"lean": -.08}), (T + 21 + 6 * F12, {"lean": .06, "lArmP": .5, "rArmP": .5, "lArmR": .4, "rArmR": .4}, "quad"),
      (KN, {**KNEEL, "lean": .16, "lArmP": .7, "rArmP": .7, "lArmR": .42, "rArmR": .42, "headPitch": .16}, "in"), (KN + 2 * F12, {"rootY": -1, "lean": .24, "headPitch": .24, "lArmP": .35, "rArmP": .35}, "out"), (KN + .6, {"lean": .12, "headPitch": .02}, "quad"), (T + 23, {"headPitch": -.05}), (T + 23.5, {"headPitch": -.14, "lArmP": 1.15, "rArmP": 1.15, "lArmR": .22, "rArmR": .22}, "quad"), (T + 25.2, {"headPitch": -.16, "lArmP": 1.1, "rArmP": 1.1}), (T + 26.2, {"headPitch": .36, "lean": .28, "lArmP": .45, "rArmP": .45, "lArmR": .12, "rArmR": .12}, "quad"), (T + 27.6, {"lean": .32}), fade=.12)
faces("owner", (-99, "flabbergasted"), (T + 23.0, "mememe"))

# ------------------------------------------------------------------ bits: sparks, glass, paint flakes, bricks, dust
def burst(n, c, v, spread, size, t0, life=99, up=0, rnd=R, sp=14, jit=.3, tj=.0):
    out = []
    for i in range(n):
        d = np.array([rnd.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d)
        vel = np.array(v) * rnd.uniform(.25, 1.25) + d * spread * rnd.uniform(.3, 1); vel[1] += up * rnd.random()
        out.append([round(t0 + rnd.random() * tj, 4), *r3(np.array(c) + d * jit * rnd.random()), *[round(float(x), 2) for x in vel], round(rnd.uniform(*size), 3), round(rnd.uniform(-sp, sp), 2), life if isinstance(life, (int, float)) else round(rnd.uniform(*life), 3), i * 1.37 % 9])
    return out
HIT = (-10.5, 4.9, 9.3)
OUTW = (10, 14, 18)                                            # away from the dent, toward the camera
BITS += [{"kind": "shard", "colors": ["#F2F3F5", "#DDE1E6", "#2F6FC4", "#C9CED6", "#8D949E"], "list": burst(90, HIT, OUTW, 34, (.10, .42), T, jit=.9), "floor": .03, "g": 32},
         {"kind": "shard", "colors": ["#E8F6FF", "#CFEAF5", "#FFFFFF"], "glass": True, "list": burst(190, (-6.0, 6.4, 8.6), (12, 15, 12), 30, (.10, .36), T + .004, jit=1.9), "floor": .03, "g": 32},
         {"kind": "box", "color": "#FFD36B", "glow": True, "stretch": 9, "list": burst(90, HIT, (16, 20, 24), 70, (.022, .05), T, life=(.05, .34), sp=0, jit=.2), "g": 30, "floor": .02},
         {"kind": "puff", "image": "/assets/fx/ring.png", "color": "#FFFFFF", "add": True, "alpha": .6, "grow": 9, "inRate": 60, "list": [[T, *HIT, 0, 0, 0, 1.4, 0, .030, 0], [T + .006, *HIT, 0, 0, 0, .9, 0, .028, 0]]},
         {"kind": "puff", "image": "/assets/fx/glint.png", "color": "#FFF2C4", "add": True, "alpha": 1, "grow": 1.25, "inRate": 60, "list": [[T - .002, HIT[0] + .3, HIT[1], HIT[2] + .5, 0, 0, 0, 9, 0, .022, 0]]},
         {"kind": "puff", "colors": ["#D9D4CB", "#C6C0B6", "#EDE8DF"], "alpha": .11, "grow": 3.0, "drag": 6, "list": burst(14, HIT, (-12, 10, 8), 16, (.8, 1.6), T, life=(.018, .034), sp=1, jit=.8)}]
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
GLINT = r3(hero_head(s_("wink", 1.95)) + CD * .95 + [0, .35, -.25])
# the lorry steams where it lies; tyre smoke and road dust as it is thrown
BITS.append({"kind": "puff", "colors": ["#F4F4F2", "#E4E6E8"], "alpha": .42, "grow": 3.4, "rise": 3.2, "drag": .6, "inRate": 6, "list": [[round(T + 1.6 + .16 * i, 3), *r3((-18.5 + R.uniform(-1, 1), 5.5, -27 + R.uniform(-1, 1))), .4, .6, 1.6, round(R.uniform(1.2, 1.9), 2), .2, 2.6, i] for i in range(40)]})
BITS.append({"kind": "puff", "colors": ["#CFCAC0", "#DAD5CC"], "alpha": .5, "grow": 3, "drag": 3, "list": [[round(T + .15 + .01 * (i % 6), 3), *r3((XH + R.uniform(-9, 8), .5, ZT + R.uniform(-3, 3))), round(R.uniform(-6, 6), 1), 2, round(R.uniform(-9, 9), 1), round(R.uniform(1, 2), 2), .4, round(R.uniform(.5, 1.0), 2), i] for i in range(26)]})
BITS.append({"kind": "puff", "image": "/assets/fx/glint.png", "color": "#FFFFFF", "add": True, "alpha": 1, "grow": 1.3, "inRate": 5, "list": [[round(s_("wink", 1.62), 5), *GLINT, 0, 0, 0, 1.3, 2, round(s_("wink", 2.35) - s_("wink", 1.62), 5), .3]]})   # the wink's glint
BITS.append({"kind": "puff", "colors": ["#E6DFD2", "#D6CEBF"], "alpha": .34, "grow": 2.4, "drag": 3, "rise": .3, "inRate": 12, "list": [[round(t0 + DU * i + DU / 2, 3), STAND_H[0] + R.uniform(-.2, .2), PV + 3.35, STAND_H[2] - 1.95, round(R.uniform(-1.6, 1.6), 2), round(R.uniform(-.2, 1.0), 2), round(R.uniform(-1.4, -.2), 2), round(R.uniform(.22, .42), 2), .5, round(R.uniform(.4, .7), 2), i * 3 + j] for i in range(6) for j in range(4)]})   # dust off his hands
BITS.append({"kind": "puff", "colors": ["#CFCAC0", "#DAD5CC"], "alpha": .5, "grow": 2.6, "drag": 3.5, "inRate": 12, "list": [[round(KN, 3), OW[0] + R.uniform(-.8, .8), .15, OW[2] + R.uniform(-.8, .8), round(R.uniform(-4, 4), 2), .7, round(R.uniform(-4, 4), 2), round(R.uniform(.4, .8), 2), .4, round(R.uniform(.5, .9), 2), j] for j in range(16)]})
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
    if (b["kind"] == "shard" or b.get("glow")) and b["list"][0][0] < T + .1:
        b["list"] = [q for q in b["list"] if clear(q)]

SHAKES += [{"t": VT["kick"][0] + KI, "amp": .05, "len": .55, "freq": 13}, {"t": V(c0, "fly"), "amp": .035, "len": .6, "freq": 11}, {"t": V(c0, "smash") + .02, "amp": .055, "len": .8, "freq": 12}, {"t": V(c0, "inside") + .02, "amp": .06, "len": .8, "freq": 13}, {"t": V(KN, "owner"), "amp": .018, "len": .3, "freq": 10},
           {"t": VT["truck"][0] + .80, "amp": .02, "len": .5, "freq": 12}]

DIMK = [[round(v, 3), k] for v, k in ((VT["grab"][0] + 1.25, 0), (VT["grab"][1] - .1, .55), (VT["loom"][0] + .9, 1), (VT["kick"][0], 1), (VT["kick"][0] + LEAD - .02, 1), (VT["kick"][0] + LEAD + .05, .5), (VT["kick"][0] + KI - .005, .42), (VT["kick"][0] + KI + .03, 0))]                      # the world goes dark round the headlamps
# what he says (sounds/my_shop.ogg, placed by make_sound.py)
SAY = V(T + 23.75, "myshop"); WORDS = [("My...", .04, .80), ("my", 1.12, 1.40), ("shop...", 1.42, 2.2)]
LINES = [{"char": "owner", "text": "My... my shop...", "start": round(SAY, 3), "end": round(SAY + 2.3, 3), "words": [{"w": w, "start": round(SAY + a, 3), "end": round(SAY + b, 3)} for w, a, b in WORDS]},
         {"char": "hero", "text": "Is he looking down on me?!", "start": round(THINK, 3), "end": round(THINK + 1.95, 3), "words": [{"w": w, "start": round(THINK + a, 3), "end": round(THINK + b, 3)} for w, a, b in (("Is", .09, .25), ("he", .37, .49), ("looking", .69, .89), ("down", .97, 1.21), ("on", 1.29, 1.45), ("me?!", 1.53, 1.93))]}]
LINES.sort(key=lambda l: l["start"])
MOVES.sort(key=lambda m: m["t"])
script = {
    "size": [1920, 1080], "fps": 60, "duration": END, "captions": True, "captionStyle": "wide", "lighting": "skit", "mainCharacter": "hero", "autoFrame": False, "transitions": False, "ease": "quad", "propSpecular": 0, "talkFace": False, "charFps": 12, "stepAll": True, "faces": {"old_smile": "/assets/face.png"}, "shadowBox": 46,
    "environment": {"ground": "#9AA08C", "groundY": -1.5, "skyImage": "/assets/backgrounds/sky_day.jpg", "sky": ["#4E93E0", "#DCEBF7"]},
    "lightingOverrides": {"fog": [150, 460], "key": 2.05, "keyDir": [.62, -1, .5], "ambient": .72, "vignette": 1.0, "bloom": {"threshold": .82, "weight": .28}, "glow": .22, "shadowDarkness": .26, "grain": 2, "dof": None},
    "pbr": {"env": "/assets/env/city_day.env", "envIntensity": 1.3, "toneMapping": "aces", "exposure": 1.1, "contrast": 1.12, "key": 3.6, "hemi": 0, "fill": 0, "rim": 0, "shadow": {"type": "pcf", "normalBias": .06, "bias": .002, "darkness": 0}, "mats": MATS, "dim": DIMK},
    "timeMap": MAP, "characters": CHARS, "dialogue": [], "actions": ACTIONS, "moves": MOVES, "shots": SHOTS, "props": PROPS, "lights": LIGHTS, "bits": BITS, "shakes": SHAKES, "blurs": BLURS,
}
if __name__ == "__main__":
    json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
    json.dump({"duration": END, "lines": LINES}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
    if not os.path.exists(os.path.join(HERE, "build", "voice.wav")):
        w = wave.open(os.path.join(HERE, "build", "voice.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b"\0\0" * int(44100 * END)); w.close()
    print(f"{len(SHOTS)} shots, {END:.2f} s, {len(PROPS)} props, bits {sum(len(b['list']) for b in BITS)}; hero root at the kick {H0.round(2)}")
    print(" ".join(f"{n}@{a:.2f}" for n, (a, b, _) in VT.items()))
