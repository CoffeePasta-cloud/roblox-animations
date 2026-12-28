"""Four scenes, one dance: the last school day before the holiday (across the yard to the gate); dinner is ready (down the hallway, mom puts the
plate on the table); dad just gave him money (away from the sofa, notes in hand); and mom, dancing just like him, comes for him with a slipper.

Music-led, no voice. The song is 112 BPM (beat 0.5357 s), the dance a 4-beat loop (2.14 s in the reference clip). Each scene is one shot of two
loops, 8 beats = 4.29 s, with a hard cut on the bar and a quick elastic jolt of the camera, from the same place in the song as the clip.

Run (from the repo root; needs numpy, scipy):
  python3 tools/make_school_props.py <bold font.ttf>            # once: trees, backpack, signs
  python3 shorts/school-dance/make_test_paper.py                # once: the failed test
  python3 tools/make_money.py                                   # once: the fan of notes
  python3 shorts/school-dance/build_script.py && scripts/render-parallel.sh shorts/school-dance"""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from characters.dance import hop_dance, hop_moves  # noqa: E402
from sets.home_dining import PLATE, T as TABLE, home_dining  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from sets.long_bedroom import even_light, long_bedroom  # noqa: E402
from sets.school_yard import school_yard  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
SONG_AT, BEAT0, BEAT = 0.117, 0.051, 0.5357                     # where the clip starts in the song, the first beat after that, one beat
BAR2 = 8 * BEAT                                                 # one shot: two dance loops
N = 4                                                           # scenes: school, dinner, money, slipper
CUT = [round(i * BAR2, 4) for i in range(N + 1)]                # just ahead of the beat, like the loop point of the clip
DUR = round(N * BAR2, 3)

PROPS, Y = school_yard(gate=44.0, sun=(0.05, -0.215, -0.97), sun_at=(-4.5, 45, 428), sign=False); G = Y["gate"]
PROPS = [p for p in PROPS if not (p["pos"][2] < -0.8 and p["pos"][1] > 0.2)]                    # the camera stands in the school doorway: front wall, porch and doors go
CAM_Z = -11.5
HOX, LOX, BOX = 400.0, 800.0, 1200.0
HOME, HA = home_dining(HOX)
LIVING, LA = living_room(LOX, hall=(-4.3, 1.1))                 # a hallway straight ahead of him
SOFA_X, SOFA_Z = -2.2, 1.6                                      # where the sofa goes in the money scene
LIVING = [p for p in LIVING if p["pos"][2] < 10 and not (abs(p["pos"][0] - LOX + 1.6) < 2.6 and 0 < p["pos"][2] < 2.5 and 0.2 < p["pos"][1] < 3 and p["size"][0] < 6)]      # no front wall (the camera stands there), no coffee table
for p in LIVING:
    if p["pos"][2] > 4.3 and abs(p["pos"][0] - LOX) < 5.5 and 0.2 < p["pos"][1] < 6 and max(p["size"]) < 12:       # the sofa turns a quarter: it stands along his way, facing -x
        p["pos"][0], p["pos"][2] = round(LOX + p["pos"][2] + SOFA_X, 4), round(SOFA_Z - (p["pos"][0] - LOX), 4); p["rotY"] = p.get("rotY", 0) + PI / 2; p["pos"][1] += 0.12 if p["pos"][1] - p["size"][1] / 2 < 0.05 else 0      # it stands on the rug
for p in LIVING:
    if p.get("glow") and p["size"][0] == 3.0:
        p["pos"][0], p["pos"][2] = LOX + 7, 9.0                                                                       # ceiling lamp out of the picture, not behind the caption
even_light(LIVING)
OY = 0.5; ROOM, BA = long_bedroom(BOX, oy=OY)
bad = 0
for name, ps in (("school", PROPS), ("home", HOME), ("living room", LIVING), ("bedroom", ROOM)):
    ps = [p for p in ps if not p.get("model") and not p.get("bake")]; pairs = zfight_check(ps); bad += len(pairs)
    print(f"z-fighting pairs, {name}: {len(pairs)}")
    for ia, ib, d, w in pairs[:12]:
        print("  ", ps[ia]["size"], ps[ia]["pos"], "|", ps[ib]["size"], ps[ib]["pos"], d, w)

# ============================================================ who
SKIN, SKIN2 = "#EAB892", "#C98A62"
BAG = lambda c: {"file": "/assets/accessories/backpack.glb", "joint": "root", "at": [0, 0, 0], "color": c}
sk = lambda c: {"head": c, "arms": c, "legs": c, "skin": c}
girl = lambda hair, face, bag, c=SKIN: {"outfit": "femaleStudent", "body": "female", "face": face, "colors": sk(c), "accessories": [hair, BAG(bag)]}
boy = lambda hair, face, bag, c=SKIN: {"outfit": "maleStudent", "face": face, "colors": sk(c), "accessories": [hair, BAG(bag)]}
CAST = {
    "s0": girl("blondeHair", "lashes_pink", "#E58BA6"), "s1": boy("coolHair", "cool", "#3C4A63"), "s2": girl("blackHair", "smile", "#7C6BB0"),
    "s3": boy("shortHair", "neutral", "#3E7F6B", SKIN2), "s4": girl({"preset": "longHair", "color": "#A0522D"}, "lashes_pink", "#D9A441"), "s5": boy("youngHair", "unamused", "#A8433A"),
    "s6": girl({"preset": "blondeHair2", "color": "#8A5A3C"}, "smile", "#4F86B8", SKIN2), "s7": boy("redCap", "neutral", "#454B54"), "s8": girl("blackHair", "lashes_pink", "#C95F5F", SKIN2),
    "s9": boy({"preset": "shortHair", "color": "#5B3A24"}, "smile", "#5C7A3A"),
}
chars = {"noob": {"outfit": "maleStudent", "accessories": ["scarf"], "face": "cat", "faceY": 0.2, "position": [0, 0, 0], "autoWalk": False, "bob": False}}
for k, v in CAST.items():
    chars[k] = {**v, "position": [60, 0, -40], "bob": False}
SIS = "#E8B48E"
chars["kid"] = {"outfit": False, "face": "cat", "faceY": 0.2, "accessories": ["scarf", {"file": "/assets/accessories/money_hand.glb", "joint": "rsh", "at": [0, 0, 0], "show": [round(CUT[2] - 0.002, 4), round(CUT[3] - 0.002, 4)]}], "position": [HOX, 0, 20], "autoWalk": False, "bob": False}      # the noob at home: no uniform, only the scarf
chars["sister"] = {"outfit": "femaleStudent", "body": "female", "face": "cool", "faceY": 0.1, "colors": {"head": SIS, "arms": SIS, "skin": SIS, "torso": "#C2477A", "legs": "#2B2B30"},
                   "accessories": ["blackHair"], "position": list(HA["seat"][:3]), "rotationY": HA["seat"][3], "bob": False}

chars["dad"] = {**cast.dad(), "position": list(HA["dad"][:3]), "rotationY": HA["dad"][3], "autoWalk": False, "bob": False}
chars["mom"] = {**cast.mom(extra=[cast.slipper_in_hand([round(CUT[3] - 0.002, 4), 99], upright=True)]), "position": list(HA["mom"][:3]), "rotationY": HA["mom"][3], "autoWalk": False, "bob": False}

# ============================================================ where everybody is in each shot: the noob's start z, then {student: (x, z ahead of him)}
STEP = 1.7                                                      # studs per hop
RUN = 8 * STEP                                                  # studs a shot
Z0 = 1.0                                                        # just out of the doors
# the others, scattered: (x, z ahead of him, speed, sideways drift). + x = screen left. The left side is left open for the two who chat at the gate
STAGE = [dict(z=Z0, x=-0.7, who={
    "s0": (7.9, -1.6, 2.5, 0.0), "s7": (7.3, 6.2, 2.4, 0.0), "s2": (-5.6, 2.8, 2.7, 0.3), "s6": (-2.9, 10.5, 2.7, -0.5), "s4": (1.0, 14.6, 2.5, 0.4),
    "s9": (-5.2, 19.5, 2.6, 0.6), "s5": (0.9, 27.0, 2.4, -0.6), "s8": (-1.8, 32.0, 2.5, -1.0)})]
# two boys stopped at the gate, laughing, half turned to us: (x, z, yaw)
CHAT = {"s3": (4.0, G - 7.0, math.atan2(1, -1.5)), "s1": (7.0, G - 7.3, math.atan2(-1, -1.5))}
moves, A = [], []
for i, st in enumerate(STAGE):
    t, end = CUT[i], CUT[i + 1]
    a, b = [st["x"], st["z"]], [st["x"], st["z"] + RUN]
    moves.append({"char": "noob", "t": round(t - 0.004, 4), "pos": a, "yaw": 0, "ease": "step"})
    moves += [m for m in hop_moves(t + BEAT0, BEAT, 8, a, b) if m["t"] < end - 0.006]
    for sid in [c for c in CAST if c not in CHAT]:                                            # everyone on stage walks straight on at one steady speed
        on = sid in st["who"]
        x, dz, v, dx = st["who"].get(sid, (60 + 4 * int(sid[1]), -60 - st["z"], 0, 0))
        z = st["z"] + dz; yaw = round(math.atan2(dx, v * BAR2), 4) if on else 0
        moves += [{"char": sid, "t": round(t - 0.004, 4), "pos": [x, round(z, 3)], "yaw": yaw, "ease": "step"},
                  {"char": sid, "t": round(end - 0.006, 4), "pos": [round(x + dx, 3), round(z + v * BAR2, 3)], "yaw": yaw, "faceDir": False, "ease": "linear"}]
for sid, (x, z, yaw) in CHAT.items():
    moves.append({"char": sid, "t": -1, "pos": [x, z], "yaw": round(yaw, 4), "ease": "step"})
def still_legs(p):
    """The same pose with the legs standing still on the ground, whatever the torso does (lean, rootY)."""
    L, r = p.get("lean", 0), p.get("rootY", 0); c, sn = math.cos(L), math.sin(L)
    return {**p, **{a + k: v for a in "lr" for k, v in (("LegP", L), ("LegY", 1 - c * (1 + r)), ("LegZ", sn * (1 + r)))}}


def dense(char, t0, t1, f, fps=30, **kw):
    """An action sampled from f(t, seconds into it) -> pose."""
    n = round((t1 - t0) * fps)
    return {"char": char, "anim": "keys", "start": round(t0, 4), "end": round(t1, 4), "fade": 0.01, "breathe": 0, "keys": [{"t": round(k / fps, 4), "ease": "linear", **{a: round(b, 4) for a, b in f(k / fps).items()}} for k in range(n + 1)], **kw}


def laugh(ph, belly, look):
    """Laughing out loud on planted legs: the torso bends back and forth and shakes, the head bobs, one arm (or both) on the belly."""
    def f(t):
        q = 0.5 + 0.5 * math.sin(t * 2.6 + ph); sh = math.sin(t * 2 * PI * 5.2 + ph)            # slow bend, quick "ha ha ha"
        p = dict(lean=-0.16 + 0.34 * q + 0.022 * sh, rootY=-0.03 + 0.03 * sh, headPitch=-0.30 + 0.34 * q + 0.09 * sh, headYaw=look, headRoll=0.07 * math.sin(t * 2.6 + ph), lArmP=0.95 + 0.07 * sh, lArmR=-0.62)
        p.update(dict(rArmP=0.95 + 0.07 * sh, rArmR=-0.62) if belly == 2 else dict(rArmP=1.35 + 0.10 * sh, rArmR=0.10 + 0.12 * q))
        return still_legs(p)
    return f


A += [dense("s1", -0.2, CUT[1], laugh(0.0, 1, 0.1)), dense("s3", -0.2, CUT[1], laugh(2.2, 2, -0.1)), {"char": "s1", "face": "laugh", "start": -1, "end": 99}, {"char": "s3", "face": "laugh", "start": -1, "end": 99}]
HIGH = 1.35                                                     # everybody jumps this much higher than in the clip
A += hop_dance(BEAT0, BEAT, 8, high=HIGH)


def dance_in(i, char, a, b, y, n=8, yaw=PI, **kw):
    """`char` hops from a to b (x, z) at floor height y in scene i."""
    out = [{"char": char, "t": round(CUT[i] - 0.004, 4), "pos": [a[0], y, a[1]], "yaw": round(yaw, 4), "ease": "step"}]
    kw = {"lead": BEAT0 + 0.004, "high": HIGH, **kw}                    # the dance starts at the cut: any earlier and it cuts off his last hop in the scene before
    return out + [{**m, "pos": [m["pos"][0], y, m["pos"][1]]} for m in hop_moves(CUT[i] + BEAT0, BEAT, n, a, b, char=char, yaw=round(yaw, 4)) if m["t"] < CUT[i + 1] - 0.006], hop_dance(CUT[i] + BEAT0, BEAT, n, char=char, **kw)


def put(char, i, x, y, z, yaw):
    return {"char": char, "t": round(CUT[i] - 0.004, 4), "pos": [x, y, z], "yaw": round(yaw, 4), "ease": "step"}


# ============================================================ dinner: down the hallway to the table; mom sets the plate down, dad waits, the sister looks up after a while
SIT = dict(rootY=-1.0, lLegP=PI / 2, rLegP=PI / 2, lArmP=0.95, rArmP=0.95, lArmR=0.06, rArmR=0.06)
m, a = dance_in(1, "kid", [HOX - 4.9, 18.9], [HOX - 4.9, 18.9 - 8 * 1.38], 0.1); moves += m; A += a
LOOK = CUT[1] + 2.15                                            # she keeps to her plate first, then turns her head to him and keeps looking
A.append({"char": "sister", "anim": "keys", "start": 0, "end": 99, "fade": 0.01, "breathe": 0.6, "keys": [
    {"t": 0, **SIT, "headPitch": 0.20, "headYaw": 0.05}, {"t": round(CUT[1] + 0.9, 3), "ease": "quad", "headPitch": 0.24, "headYaw": -0.05, "rArmP": 1.05}, {"t": round(LOOK, 3), "ease": "quad", "headPitch": 0.18, "headYaw": 0.0, "rArmP": 0.95},
    {"t": round(LOOK + 0.38, 3), "ease": "quad", "headPitch": -0.04, "headYaw": -1.12, "headRoll": 0.04}, {"t": round(LOOK + 1.4, 3), "ease": "quad", "headPitch": -0.03, "headYaw": -1.05, "headRoll": 0.07}, {"t": round(CUT[2] + 0.2, 3), "ease": "quad", "headYaw": -0.98, "headRoll": 0.05}]})
SITD = {**SIT, "lArmP": 0.90, "rArmP": 0.90, "lArmR": -0.20, "rArmR": -0.20}                     # dad: eyes on the plate, then on the noob, a nod
A.append({"char": "dad", "anim": "keys", "start": round(CUT[1] - 0.05, 4), "end": round(CUT[2], 4), "fade": 0.001, "breathe": 0.6, "keys": [
    {"t": 0, **SITD, "headYaw": -0.95, "headPitch": 0.10}, {"t": 1.1, "ease": "quad", "headYaw": -0.95, "headPitch": 0.20}, {"t": 1.65, "ease": "quad", "headYaw": -0.16, "headPitch": 0.02, "headRoll": 0.05},
    {"t": 2.3, "ease": "quad", "headPitch": -0.02}, {"t": 2.55, "ease": "quad", "headPitch": 0.20}, {"t": 2.85, "ease": "quad", "headPitch": -0.04, "headRoll": -0.04}, {"t": 4.4, "ease": "quad", "headPitch": 0.02, "headRoll": 0.06}]})
moves += [put("dad", 1, *HA["dad"]), put("mom", 1, *HA["mom"])]
T_PUT = 1.05                                                    # s into the scene: the plate touches the table
mix = lambda p, q, u: {k: p.get(k, 0) + (q.get(k, 0) - p.get(k, 0)) * u for k in {**p, **q}}
qio = lambda u: (lambda x: 2 * x * x if x < 0.5 else 1 - (2 - 2 * x) ** 2 / 2)(min(1, max(0, u)))
HOLD = dict(lean=0.05, lArmP=2.05, rArmP=2.05, lArmR=0.10, rArmR=0.10, headPitch=0.10)           # plate held up in front of her
DOWN = dict(lean=0.30, lArmP=2.00, rArmP=2.00, lArmR=0.10, rArmR=0.10, headPitch=0.22)           # bent over the table, hands either side of it
LET = {**DOWN, "lArmR": 0.42, "rArmR": 0.42}                                                      # hands open
UP = dict(lean=-0.05, lArmP=1.72, rArmP=1.72, lArmR=-0.62, rArmR=-0.62, headPitch=-0.02, headYaw=-0.02, headRoll=0.12)      # done: hands together, a smile at the noob


def mom_pose(t):
    p = mix(HOLD, DOWN, qio((t - 0.15) / (T_PUT - 0.15)))
    p = mix(p, LET, qio((t - T_PUT - 0.03) / 0.18)); p = mix(p, UP, qio((t - T_PUT - 0.18) / 0.55))
    if t > T_PUT + 0.7:
        p = {**p, "headRoll": p["headRoll"] + 0.05 * math.sin((t - T_PUT - 0.7) * 5), "lean": p["lean"] + 0.02 * math.sin((t - T_PUT - 0.7) * 2.5)}
    return still_legs(p)


A.append(dense("mom", CUT[1] - 1 / 30, CUT[2], lambda t: mom_pose(t - 1 / 30)))
import numpy as np  # noqa: E402
from scipy.spatial.transform import Rotation as Rot, Slerp  # noqa: E402


def hands(p):
    """The middle between her two fists, in character studs (she faces +z)."""
    body = Rot.from_euler("x", p.get("lean", 0)); o = []
    for sd, k in ((1, "lArm"), (-1, "rArm")):
        J = Rot.from_euler("z", sd * p[k + "R"]) * Rot.from_euler("x", -p[k + "P"])
        o.append(body.apply([sd * 1.5, 0.65, 0] + J.apply([0, -1.45, 0])))
    return (o[0] + o[1]) / 2 + [0, 3 + p.get("rootY", 0), 0]


H1 = hands(mom_pose(T_PUT)); print("mom's hands at the table: y", round(H1[1] + HA["mom"][1], 2), "z", round(H1[2] + HA["mom"][2], 2), "| table top", TABLE, "plate z", PLATE[1])
for p in HOME:
    if p.pop("plate", None):
        q = [round(float(c), 4) for c in Rot.from_euler("YXZ", [p.get("rotY", 0), p.get("rotX", 0), p.get("rotZ", 0)]).as_quat()]; v = []
        for k in range(round(T_PUT * 60) + 2):
            d = hands(mom_pose(min(k / 60, T_PUT))) - H1; v += [round(p["pos"][j] + float(d[j]), 4) for j in range(3)] + q
        p["bake"] = {"t0": CUT[1], "fps": 60, "v": v}

# ============================================================ money: he dances off with it, dad on the sofa behind him
m, a = dance_in(2, "kid", [LOX - 2.2, 3.4], [LOX - 1.8, 3.4 - 8 * 1.45], 0.12, look={2: 1.8, 6: 1.8}); moves += m; A += a
moves.append(put("dad", 2, LOX + 5.45 + SOFA_X, 1.5, SOFA_Z - 2.1, -PI / 2))
SOFA = dict(rootY=-1.0, lLegP=PI / 2, rLegP=PI / 2)
A.append({"char": "dad", "anim": "keys", "start": round(CUT[2], 4), "end": round(CUT[3], 4), "fade": 0.001, "breathe": 0.8, "keys": [                 # the hand that gave the money goes down; he watches him go and shakes his head
    {"t": 0, **SOFA, "lean": 0.02, "lArmP": 1.45, "lArmR": 0.15, "rArmP": 0.70, "rArmR": 0.05, "headYaw": 0.45, "headPitch": 0.02}, {"t": 0.35, "ease": "quad", "lArmP": 1.40}, {"t": 0.95, "ease": "quad", "lArmP": 0.70, "lArmR": 0.05, "lean": -0.05},
    {"t": 1.7, "ease": "quad", "headYaw": -0.10, "headRoll": 0.08, "headPitch": -0.03}, {"t": 1.95, "ease": "quad", "headYaw": 0.12}, {"t": 2.2, "ease": "quad", "headYaw": -0.40}, {"t": 2.45, "ease": "quad", "headYaw": 0.08}, {"t": 2.7, "ease": "quad", "headYaw": -0.35},
    {"t": 3.0, "ease": "quad", "headYaw": -0.20, "headRoll": -0.04}, {"t": 4.3, "ease": "quad", "headRoll": 0.05, "headPitch": 0.03}]})

# ============================================================ slipper: mom does his dance all the way to his bed, then leaps at him; cut before she lands
NX, NZ, MX, MZ, MSTEP = BOX - 2.55, -5.75, BOX - 0.05, 9.0, 1.4
MX0 = BOX - 1.6                                                 # she starts nearer the middle of the picture, slipper hand in view
m, a = dance_in(3, "mom", [MX0, MZ], [MX, MZ - 6 * MSTEP], OY + 0.14, n=6, look={0: 1.7, 2: 2.0, 4: 1.9}); moves += m; A += a
for ac in a:                                                    # the slipper hand stays up: the same swing, but between level and high
    for k in ac["keys"]:
        if "rArmR" in k:
            k["rArmR"] = round(1.28 + 0.34 * (k["rArmR"] - 0.5), 4)
# look: her head comes right round, the happy face over her shoulder


# his failed test (make_test_paper.py), A4: in her left hand at the cut, dropped on the first beat, it swings down like a sheet of paper and lands face up in front of the camera
def sample(keys, t):
    """Pose of a "keys" action t s into it."""
    E = {"in": lambda u: u * u, "out": lambda u: 1 - (1 - u) ** 2, "quad": qio, "linear": lambda u: u, "outBack": lambda u: 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2}
    for p, q in zip(keys, keys[1:]):
        if t <= q["t"]:
            u = E[q.get("ease", "quad")]((t - p["t"]) / max(1e-6, q["t"] - p["t"])); return {k: p[k] + (q.get(k, p[k]) - p[k]) * u for k in p if k not in ("t", "ease")}
    return keys[-1]


def left_fist(t):
    """Where her left fist is, t s into the scene (world studs)."""
    p = {**sample(a[0]["keys"], t + 0.004), **sample(a[1]["keys"], t + 0.004)}
    B = Rot.from_euler("x", p["lean"]) * Rot.from_euler("y", p["twist"]) * Rot.from_euler("z", p["tilt"]); J = Rot.from_euler("z", p["lArmR"]) * Rot.from_euler("x", -p["lArmP"])
    v = B.apply([1.5, 0.65 + p["lArmY"], 0] + J.apply([0, -1.5, 0])) + [0, 3 + p["rootY"], 0]
    i, r = divmod(t - BEAT0, BEAT); w = max(0, i) + (qio((r - 0.05) / 0.35) if i >= 0 else 0)
    return np.array([MX0 + (MX - MX0) * w / 6 - v[0], OY + 0.14 + v[1], MZ - MSTEP * w - v[2]])


T_REL, T_FALL, PW, PL = 0.36, 1.20, 1.5, 2.12                   # s into the scene: she lets go; s it takes to come down; width, length (A4)
LAND = np.array([BOX - 2.65, OY + 0.055, 7.45])
face_cam = Rot.from_euler("xyz", [0.30, 0.10, 0.0]) * Rot.from_matrix(np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], float))      # page upright, printed side to the camera (page top = local -x, print = +y)
flat_ = Rot.from_euler("y", -PI / 2 + 0.10)
CORN = [np.array([x * PL / 2, 0, z * PW / 2]) for x in (-1, 1) for z in (-1, 1)]
grip = lambda R: R.apply([PL / 2 - 0.25, 0, 0]) + [0.15, 0.32, 0.88]      # she pinches it by its top edge, on the camera's side of her hand
v = []
for k in range(int(BAR2 * 60) + 3):
    t = k / 60
    if t < T_REL:
        q = Rot.from_euler("z", 0.10 * math.sin(9 * t)) * face_cam; pos = left_fist(t) + grip(q)
    else:
        u = min(1, (t - T_REL) / T_FALL); p0 = left_fist(T_REL) + grip(face_cam); amp = (1 - u) ** 0.8 * min(1, u * 5); w = 2 * PI * 1.35 * u
        q = Rot.from_euler("zx", [-0.42 * amp * math.sin(w), 0.30 * amp * math.sin(w * 1.5 + 0.6)]) * Slerp([0, 1], Rot.concatenate([Rot.from_euler("z", 0.10 * math.sin(9 * T_REL)) * face_cam, flat_]))(1 - (1 - min(1, u * 1.15)) ** 1.7)
        g = 1 - (1 - u) ** 2; pos = p0 + (LAND - p0) * np.array([g, g, qio(u)]); pos[0] += 0.55 * amp * math.sin(w); pos[2] += 1.0 * math.sin(PI * min(1, u * 1.2)) ** 2 if u < 0.833 else 0; pos[1] = p0[1] + (LAND[1] - p0[1]) * (0.55 * u + 0.45 * u * u) + 0.12 * amp * abs(math.sin(w))
        pos[1] = max(pos[1], LAND[1] - min(q.apply(c)[1] for c in CORN))                            # never through the floor
    v += [round(float(c), 4) for c in (*pos, *q.as_quat())]
ROOM.append({"size": [PL, 0.05, PW], "pos": v[:3], "shape": "paper", "curl": [0.05, 0.42, 0.10], "image": "/shorts/school-dance/test_f.png", "noCollide": True, "noContact": True, "bake": {"t0": CUT[3], "fps": 60, "v": v}})
T_J = 6 * BEAT + BEAT0                                          # the last beat but one: she drops into a crouch and jumps
Z1 = MZ - 6 * MSTEP; TO = (BOX + 0.25, -1.3); L0 = 0.20         # L0: crouch
yaw1 = PI + 0.42
moves += [{"char": "mom", "t": round(CUT[3] + T_J + L0 - 0.02, 4), "pos": [MX, OY + 0.14, Z1], "yaw": round(yaw1, 4), "faceDir": False, "ease": "quad"}]
for k in range(1, 13):                                          # up fast, floating at the top: she is still in the air at the cut
    u = k / 12; w = 1 - (1 - u) ** 2
    moves.append({"char": "mom", "t": round(CUT[3] + T_J + L0 + u * (BAR2 - T_J - L0), 4), "pos": [round(MX + (TO[0] - MX) * u, 3), round(OY + 0.14 + 2.95 * w, 3), round(Z1 + (TO[1] - Z1) * (0.25 * u + 0.75 * w), 3)], "yaw": round(yaw1, 4), "faceDir": False, "ease": "linear"})
CR = still_legs(dict(lean=0.0)); CR.update(rootY=-0.55, lean=0.34, lLegP=0.60, rLegP=0.25, lLegY=0.55, rLegY=0.55, lArmP=-0.7, rArmP=-0.2, lArmR=0.35, rArmR=1.35, headPitch=-0.15, headYaw=0.25)
A.append({"char": "mom", "anim": "keys", "start": round(CUT[3] + T_J - 0.09, 4), "end": round(DUR + 0.2, 4), "fadeIn": 0.10, "fadeOut": 0.001, "breathe": 0, "keys": [
    {"t": 0, **CR}, {"t": 0.09 + L0, "ease": "quad", **CR, "rootY": -0.68, "lLegY": 0.68, "rLegY": 0.68},                                                       # then the torso goes first, legs, arms and head after it
    {"t": 0.09 + L0 + 0.14, "ease": "out", "rootY": 0.0, "lean": 0.18, "tilt": 0.08, "twist": -0.10, "lLegP": 0.0, "rLegP": -0.3, "lLegY": -0.30, "rLegY": -0.30, "lArmP": 0.4, "rArmP": 1.0, "headYaw": 0.45},
    {"t": 0.09 + L0 + 0.46, "ease": "out", "lean": 0.24, "lLegP": 0.95, "lLegR": 0.25, "lLegY": 0.05, "rLegP": -0.75, "rLegR": 0.30, "rLegY": 0.0, "lArmP": 1.10, "lArmR": 0.95, "rArmP": 2.55, "rArmR": -0.45, "headYaw": 0.55, "headPitch": 0.12, "headRoll": 0.10},
    {"t": round(BAR2 - T_J + 0.2, 4), "ease": "linear", "lean": 0.30, "rArmP": 2.60, "headYaw": 0.60}]})


def scared(t):
    """Sitting on the bed, hugging himself, shaking harder and harder; leans back as she jumps."""
    k = 0.6 + 0.6 * t / BAR2 + (0.6 if t > T_J else 0); a, b, c = (math.sin(2 * PI * f * t + o) for f, o in ((11.3, 0), (13.1, 1.2), (9.2, 2.1))); u = qio((t - T_J - 0.15) / 0.3)
    return dict(rootY=-1.0 + 0.012 * k * a, lean=-0.06 - 0.14 * u + 0.012 * k * b, tilt=0.02 * k * c, twist=0.035 * k * a, headYaw=0.05 * k * b, headRoll=0.035 * k * a, headPitch=-0.02 - 0.10 * u, headY=0.02 * k * b,
                lArmP=1.02 + 0.75 * u + 0.05 * k * c, rArmP=1.02 + 0.75 * u + 0.05 * k * b, lArmR=-0.58 + 0.45 * u, rArmR=-0.58 + 0.45 * u, lLegP=PI / 2 + 0.02 * k * abs(c), rLegP=PI / 2 + 0.02 * k * abs(b), lLegR=0.02 * k * a, rLegR=0.02 * k * c)


moves.append(put("kid", 3, NX, OY + 2.12, NZ, math.atan2(MX - NX, MZ - NZ) * 0.5))
A += [dense("kid", CUT[3], DUR + 0.1, scared, fps=60), {"char": "kid", "face": "shocked", "faceY": 0.08, "start": round(CUT[3], 4), "end": 99}, {"char": "mom", "face": "joy", "start": -1, "end": 99}]

# ============================================================ petals coming down round him

RP = random.Random(4)
for i, st in enumerate(STAGE):
    for _ in range(34):
        x, zz, y0 = RP.choice((-1, 1)) * RP.uniform(2.6, 9.5), st["z"] + RP.uniform(-6, RUN + 12), RP.uniform(3, 15)
        vy, f, amp, ph, w = RP.uniform(0.9, 1.7), RP.uniform(0.35, 0.7), RP.uniform(0.25, 0.6), RP.uniform(0, 6.3), [RP.uniform(-2.5, 2.5) for _ in range(3)]
        v = []
        for k in range(int(BAR2 * 20) + 3):
            t = k / 20; g = 2 * PI * f * t + ph
            v += [round(float(c), 3) for c in (x + amp * math.sin(g) - 0.25 * t, max(0.09, y0 - vy * t), zz + 0.5 * amp * math.cos(g), *Rot.from_euler("xyz", [w[0] * t + ph, w[1] * t, 0.6 * math.sin(g)]).as_quat())]
        PROPS.append({"size": [0.34, 0.05, 0.26], "pos": v[:3], "model": "/assets/props/petal.glb", "scale": round(RP.uniform(0.8, 1.3), 2), "noContact": True, "noShadow": True,
                      "show": [round(CUT[i] - 0.002, 4), round(CUT[i + 1] - 0.002, 4)], "bake": {"t0": CUT[i], "fps": 20, "v": v}})

# ============================================================ shots
# one handheld camera per scene, always from the same angle: behind the dancer, on the left, looking over
CAMS = [{"pos": [3.2, 4.5, CAM_Z], "target": [-3.4, 6.2, 19.0], "endTarget": [0.2, 6.2, 19.0], "fov": 66},
        {"pos": [HOX - 7.9, 7.0, 28.4], "target": [HOX - 2.2, 4.9, 0.0], "endTarget": [HOX - 4.6, 4.9, 0.0], "fov": 61},
        {"pos": [LOX - 5.0, 7.0, 13.6], "target": [LOX + 3.3, 4.9, -9.0], "endTarget": [LOX + 1.9, 4.9, -9.0], "fov": 63},
        {"pos": [BOX - 4.2, OY + 6.8, 19.6], "target": [BOX + 1.5, OY + 2.3, -5.0], "endTarget": [BOX - 1.2, OY + 3.1, -5.0], "fov": 52}]
BLOOM = {"bloom": {"threshold": 0.7, "weight": 0.55}, "glow": 0.45}      # soft golden-hour bloom
BLOOM_IN = {"bloom": {"threshold": 0.8, "weight": 0.34}, "glow": 0.30}   # a little less of it at home
Y["light"].update(BLOOM)
LAMP = {**Y["light"], **HA["light"], **BLOOM_IN}
LIGHTS = [{**Y["light"], **Y["into_sun"], **BLOOM}, LAMP, {**LAMP, "keyDir": [0.10, -1.0, 0.22], "rimDir": [0.2, -0.4, -0.9]}, {**LAMP, **BA["light"]}]
JOLT = {"back": 1.1, "side": 0.55, "up": 0.25, "roll": 3.0, "dur": 0.75}       # every scene opens with a quick springy shake (elastic out)
WHO = [("noob", [*STAGE[0]["who"], *CHAT]), ("kid", ["sister", "mom", "dad"]), ("kid", ["dad"]), ("mom", ["kid"])]
shots = [{"start": CUT[i], "focus": WHO[i][0], "require": WHO[i][1], "in": "cut", "type": "medium", "move": "static", "follow": False, "handheld": 1, "moveEase": "quad",
          "intro": JOLT, **CAMS[i], "light": LIGHTS[i]} for i in range(N)]
PROPS = [p for p in PROPS if p["pos"][2] + max(p["size"]) / 2 > CAMS[0]["pos"][2] - 4]      # nothing behind the camera is ever seen, and the sun is in front
SPANS = [[-1 if i == 0 else round(CUT[i] - 0.002, 4), 99 if i == N - 1 else round(CUT[i + 1] - 0.002, 4)] for i in range(N)]
for ps, span in zip((PROPS, HOME, LIVING, ROOM), SPANS):      # each place only exists in its own scene
    for p in ps:
        p.setdefault("show", span)
PROPS = PROPS + HOME + LIVING + ROOM
LAMPS = [{**l, "show": SPANS[i]} for i, X in ((1, HA), (2, LA), (3, BA)) for l in X["lights"]]
for l in LAMPS[2:6]:
    l["intensity"] *= 0.6
TITLES = [{"start": CUT[i], "end": CUT[i + 1] - 0.002, "text": x, "y": 0.175, "size": 58} for i, x in enumerate(("last day school\nbefore holiday", "when your mom cook\nyour favorite food", "when dad just\ngave you money", "when mom gonna\nbeat you up"))]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "charFlat": 0.5, "outfitFloor": "#3B4970",
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "titles": TITLES, "lights": LAMPS, "rumble": {"start": round(DUR - 1.4, 3), "end": DUR + 0.1, "amp": [0.006, 0.042], "freq": 8, "samples": 12, "shutter": 0.016},
    "environment": Y["env"], "lightingOverrides": Y["light"], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": [], "beats": [round(BEAT0 + k * BEAT, 3) for k in range(8 * N)]}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(SONG_AT), "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.03}:d=0.03", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
print("cuts:", ", ".join(f"{c:.2f}" for c in CUT), "|", len(PROPS), "props")
if bad:
    sys.exit(1)
