"""Dad's way to school: dad on the couch tells the kids how he got to school back then. Silent; golden light; everyone always goes from right to left.

   0.0  living room, now: dad tells his story, noob and little brother on the carpet hugging their knees     2.8  the kids' faces
   4.5  (flashback, zooming in) back then, no beard: he does up his top button, close on the mirror, from his shoes up to his face
   7.4  the dark hall: he opens the front door, blinding light, the picture goes white                       11.0  (out of the white) climbing, seen from his left
  14.0  out of breath on the top, seen from above; far below the others stroll along the path, looking up     17.2  alone on a raft, rowing upstream, a shark's fin beside him
  20.6  gliding                                                                                               23.4  the school gate, one shot: gate, students, then dad, one hand on the wall

Run (from the repo root):
  .venv/bin/python shorts/dad-school/build_script.py && scripts/render-parallel.sh shorts/dad-school
Needs the models of tools/make_adventure_props.py."""
import hashlib
import json
import math
import os
import random
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools"), HERE]
from scipy.spatial.transform import Rotation as Rot  # noqa: E402
from characters import cast  # noqa: E402
from grip import PIVOT, grip  # noqa: E402
from sets import school_trip as trip  # noqa: E402
from sets.family_house import front_hall, mirror_room  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
S = math.sin
# ============================================================ timing
T_KIDS = 2.8
T_MIR = T_KIDS + 1.7
T_DOOR = T_MIR + 2.9
T_CLIMB = T_DOOR + 3.6
T_TOP = T_CLIMB + 3.0
T_RIVER = T_TOP + 3.2
T_GLIDE = T_RIVER + 3.4
T_GATE = T_GLIDE + 2.8
DUR = round(T_GATE + 8.8, 3)
T_OPEN = T_DOOR + 1.45                                            # the front door starts to swing
T_STOP = T_GATE + 5.10                                            # dad stops at the gate
CUTS = [0, T_KIDS, T_MIR, T_DOOR, T_CLIMB, T_TOP, T_RIVER, T_GLIDE, T_GATE, DUR]
FLASH = 1.1                                                       # length of the flashback dissolve, centred on T_MIR

# ============================================================ the school's sign
def sign():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1260, 190), "#2F5D7C"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "PatrickHand.ttf"), 168)
    w = d.textbbox((0, 0), "S C H O O L", font=f); d.text(((1260 - w[2] - w[0]) / 2, 95 - (w[3] + w[1]) / 2), "S C H O O L", font=f, fill="#FFF3D6", stroke_width=5, stroke_fill="#FFF3D6"); im.rotate(90, expand=True).save(os.path.join(HERE, "sign.png"))


sign()
# ============================================================ sets, each shown only during its own shots
OX = {"home": 0, "mirror": 700, "hall": 1000, "climb": 1600, "top": 2300, "river": 3000, "sky": 3700, "gate": 4400}
home, HA = living_room(0.0)
home = [p for p in home if not (abs(p["pos"][0] + 1.6) < 2.6 and -0.2 < p["pos"][2] < 2.6 and 0.4 < p["pos"][1] < 2.4 and p["size"][0] < 5)]   # no coffee table: the kids sit there
def toy(size, pos, color, **kw): home.append({"size": size, "pos": pos, "color": color, **kw})
toy([1.5, 0.5, 1.5], [3.35, 0.37, 0.4], "#4C93C9", shape="cylinder"); toy([1.7, 0.14, 1.7], [3.35, 0.62, 0.4], "#6FB1DE", shape="cylinder")      # popcorn
_r = random.Random(4)
for i in range(26):
    a, q = _r.uniform(0, 6.28), 0.55 * math.sqrt(_r.random()); toy([0.3, 0.26, 0.3], [round(3.35 + q * math.cos(a), 3), round(0.72 + 0.28 * (1 - q) + _r.uniform(0, .05), 3), round(0.4 + q * math.sin(a), 3)], ["#FFF6DC", "#FBE6A6"][i % 2], shape="sphere", noShadow=True)
for x, y, z, c, r in ((-3.9, 0.45, 0.9, "#D9473B", 0.3), (-4.9, 0.45, 0.5, "#F2B93B", -0.2), (-4.4, 1.12, 0.75, "#4CAF6A", 0.6), (-4.1, 0.45, 2.1, "#8E5CC2", 0.9)):
    toy([0.66, 0.66, 0.66], [x, y, z], c, rotY=r)
deg = lambda u: 2.0 * (2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2)
DOOR_KEYS = [{"t": round(T_OPEN + 1.25 * i / 20, 3), "rotY": round(deg(i / 20), 4), "ease": "linear"} for i in range(21)]
SETS = {"home": (home, HA), "mirror": mirror_room(OX["mirror"]), "hall": front_hall(OX["hall"], DOOR_KEYS), "climb": trip.climb(OX["climb"]), "top": trip.summit(OX["top"]), "river": trip.river(OX["river"]),
        "sky": trip.sky(OX["sky"]), "gate": trip.school_gate(OX["gate"])}
WHEN = {"home": (0, 2), "mirror": (2, 3), "hall": (3, 4), "climb": (4, 5), "top": (5, 6), "river": (6, 7), "sky": (7, 8), "gate": (8, 9)}


def zcheck(props):
    h = hashlib.md5(json.dumps(props).encode()).hexdigest(); f = os.path.join(HERE, "build", f"zfight_{h}.json"); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        json.dump([(props[a], props[b], d) for a, b, d, _ in zfight_check(props)], open(f, "w"))
    return json.load(open(f))


with ProcessPoolExecutor(4) as ex:
    bad = sum(ex.map(zcheck, [[p for p in v[0] if "model" not in p and "drift" not in p] for v in SETS.values()]), [])
for a, b, d in bad[:40]:
    print(f"[z-fight] {a['size']}@{a['pos']} vs {b['size']}@{b['pos']} gap {d}")
PROPS = []
for k, (props, _) in SETS.items():
    t0, t1 = CUTS[WHEN[k][0]] - (FLASH / 2 if k == "mirror" else 0), CUTS[WHEN[k][1]] + (FLASH / 2 if k == "home" else 0)      # (both rooms are there during the dissolve)
    PROPS += [{**p, "show": [round(t0 - 1e-3, 4) if t0 else -1, round(t1 - 1e-3, 4) if t1 < DUR else 999]} for p in props]
A_ = {k: v[1] for k, v in SETS.items()}
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

# ============================================================ cast
SK = "#CC8E69"
bag = lambda c, **kw: {"file": "/assets/accessories/adv_backpack.glb", "joint": "root", "at": [0, 0, 0], "color": c, **kw}
CL = {"lArmX": -0.26, "rArmX": 0.26}
OFF = lambda i: [900.0 + 12 * i, 0, 900.0]
# the glider hangs on his torso, turned back upright, its bar in his hands
G_LEAN, G_P, G_R = 0.98, 2.30, -0.06
hand = [0, 0.65 - 1.62 * math.cos(G_P), 1.62 * math.sin(G_P)]     # (torso frame, from the root joint)
GLIDER = {"file": "/assets/props/adv_glider.glb", "joint": "root", "at": [round(v, 3) for v in hand], "q": [round(float(v), 5) for v in Rot.from_euler("x", -G_LEAN).as_quat()], "show": [T_GLIDE, T_GATE]}
ROW = {"rArmP": 1.12, "lArmP": 1.12, "rArmR": -0.60, "lArmR": -0.10, "rArmX": 0.45, "lArmX": 0.0, "rArmY": 0.1}
OAR = {"file": "/assets/props/adv_oar.glb", "joint": "lsh", **grip("lsh", ROW, [1.35, 3.1, 1.55], [0, 0, 33]), "show": [T_RIVER, T_GLIDE]}
student = lambda acc, b, face, skin=SK, girl=False: {"outfit": "femaleStudent" if girl else "maleStudent", "face": face, "colors": {"head": skin, "arms": skin, "legs": skin, "skin": skin}, "accessories": [*acc, bag(b)], "bob": False, "rotationY": 0}
chars = {
    "noob": {**cast.noob(), "position": [1.55, 0.16, -1.2], "rotationY": -0.18, "scale": 0.80, "headScale": 1.1, "faceY": 0.12, "bob": False, "autoWalk": False},
    "bro": {"outfit": False, "face": "neutral", "colors": {"head": SK, "arms": SK, "torso": "#FFFFFF", "legs": "#3F5E8C"}, "accessories": ["redCap"], "position": [-1.45, 0.13, -1.1], "rotationY": 0.17, "scale": 0.68, "headScale": 1.18, "bob": False, "autoWalk": False},
    "dad": {**cast.dad(), "position": [0.0, 1.5, 5.75], "rotationY": PI, "bob": False, "autoWalk": False},
    "young": {"outfit": "maleStudent", "face": "young_neutral", "colors": cast.skin(), "accessories": ["dadHair", "dadGlasses", bag("#8A5A34", show=[T_DOOR, 999]), GLIDER, OAR], "position": OFF(0), "rotationY": 0, "bob": False},
    "s1": {**student([{"preset": "coolHair", "color": "#6B4226"}], "#D9473B", "happy"), "position": OFF(2), "gait": {"off": 0.0, "arm": 1.35, "bob": 0.09, "lean": 0.05}},
    "s2": {**student(["blondeHair"], "#F08FB4", "joy", girl=True), "position": OFF(3), "gait": {"off": 1.9, "arm": 0.75, "twist": 2.2, "sway": 0.035}},
    "s3": {**student(["shortHair"], "#4C93C9", "neutral", "#EAB892"), "position": OFF(4), "gait": {"off": 3.7, "arm": 0.5, "wide": 0.10, "lean": -0.04}},
    "s4": {**student(["longHair"], "#F2B93B", "happy", "#EAB892", girl=True), "position": OFF(5), "gait": {"off": 5.0, "arm": 1.0, "wide": 0.05, "bob": 0.06, "sway": 0.02}},
}
STUD = ["s1", "s2", "s3", "s4"]
moves, A = [], []
step = lambda c, t, pos, yaw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 3) for v in pos], "yaw": yaw, "ease": "step", "faceDir": False})
move = lambda c, t, pos, yaw, ease="linear", **kw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 3) for v in pos], "yaw": yaw, "ease": ease, "faceDir": False, **kw})
act = lambda c, s, e, keys, fade=0.01, **kw: A.append({"char": c, "anim": "keys", "start": round(s - (0.010 if fade == 0.01 else 0), 3), "end": round(e, 3), "fade": fade, "keys": keys, **kw})
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
E = 0.002                                                        # everyone is in place a hair before the cut


def dense(t0, t1, fn, dt=0.05):
    """Keys of a pose given as a function of the time since t0."""
    n = int(math.ceil((t1 - t0) / dt)); return [{"t": round(i * dt, 3), "ease": "linear", **{k: round(v, 4) for k, v in fn(i * dt).items()}} for i in range(n + 1)]


# ---------- now: dad on the couch, the kids on the carpet, knees up, arms round them
A.append({"char": "dad", "anim": "sit", "start": -1, "end": T_MIR + 1, "fade": 0.01})
SIT = {"rootY": -1.0, "lLegP": PI / 2, "rLegP": PI / 2}
act("dad", -0.5, T_MIR + 1, [
    {"t": 0, **SIT, "lArmP": 0.9, "rArmP": 1.0, "headPitch": 0.12}, {"t": 0.6, **SIT, "lArmP": 0.8, "rArmP": 1.5, "rArmR": 0.2, "headPitch": 0.12, "lean": 0.05, "lLegP": round(PI / 2 + 0.05, 3), "rLegP": round(PI / 2 + 0.05, 3)},
    {"t": 0.95, "rArmP": 2.5, "rArmR": 0.25, "lArmP": 0.8, "headPitch": 0.0, "headRoll": 0.08, "lean": 0.02, "lLegP": round(PI / 2 + 0.02, 3), "rLegP": round(PI / 2 + 0.02, 3), "ease": "outBack"}, {"t": 1.3, "rArmP": 2.35, "rArmR": 0.3, "headPitch": 0.05},      # "the mountain was THIS high"
    {"t": 1.65, "rArmP": 1.35, "lArmP": 1.35, "rArmR": 0.95, "lArmR": 0.95, "headPitch": 0.14, "headRoll": -0.06, "lean": 0.08, "lLegP": round(PI / 2 + 0.08, 3), "rLegP": round(PI / 2 + 0.08, 3), "ease": "outBack"}, {"t": 2.05, "rArmR": 0.75, "lArmR": 0.75, "headYaw": 0.18},   # "and the river THIS wide"
    {"t": 2.4, "rArmR": 1.05, "lArmR": 1.05, "headYaw": -0.16, "ease": "outBack"}, {"t": 2.8, "rArmP": 1.5, "rArmR": -0.1, "lArmR": 0.25, "lArmP": 0.8, "headYaw": 0, "headPitch": 0.16}, {"t": 3.3, "rArmP": 1.7, "rArmR": 0.0}], breathe=1.2)
t, i = 0.0, 0
while t < T_KIDS + 0.2:                                          # he talks: beard, mouth open and shut
    d = [0.16, 0.10, 0.20, 0.12, 0.14, 0.24][i % 6]; face("dad", "dad_talk" if i % 2 == 0 else "dad", t, t + d); t += d; i += 1


def hug(a=0.30, lean=0.05):
    """Sitting on the floor, knees up: each leg stands in front of the chest, foot flat ahead; the arms close round the knees."""
    h = 2 * math.cos(a) + 0.5 * math.sin(a); return {"rootY": -2.0, "lean": lean, "lLegP": a, "rLegP": a, "lLegY": h, "rLegY": h, "lLegZ": 0.99, "rLegZ": 0.99, "lArmP": 1.18, "rArmP": 1.18, "lArmR": -0.74, "rArmR": -0.74, "lArmX": -0.22, "rArmX": 0.22, "lArmZ": 0.42, "rArmZ": 0.42}


act("noob", -1, T_MIR + 1, [{"t": 0, **hug(), "headPitch": -0.16}, {"t": 1.9, "headPitch": -0.20, "headRoll": 0.08}, {"t": 2.5, "headPitch": -0.14, "headRoll": 0.0}, {"t": 3.6, "headPitch": -0.18, "headRoll": -0.07}, {"t": 4.05, "headPitch": -0.14}, {"t": 4.45, "headPitch": -0.20, "headRoll": 0.14, "lean": 0.02, "ease": "outBack"}, {"t": 5.4, "headRoll": 0.10}], breathe=0.7)
act("bro", -1, T_MIR + 1, [{"t": 0, **hug(), "headPitch": -0.20}, {"t": 1.6, "headPitch": -0.16, "headRoll": -0.10}, {"t": 2.7, "headPitch": -0.24, "headRoll": 0.05}, {"t": 4.1, "headPitch": -0.20, "headRoll": 0.0}, {"t": 4.7, "headPitch": -0.15, "headYaw": 0.0}, {"t": 5.0, "headYaw": 0.42, "headPitch": -0.10, "ease": "quad"}, {"t": 5.6, "headYaw": 0.38}], breathe=0.7)
face("noob", "neutral", -1, T_KIDS + 0.55); face("noob", "ooh", T_KIDS + 0.55, T_MIR + 1); face("bro", "neutral", -1, 1.4); face("bro", "ooh", 1.4, T_KIDS + 0.9); face("bro", "happy", T_KIDS + 0.9, T_MIR + 1)

# ---------- back then: the mirror, the top button
MS = A_["mirror"]["stand"]; step("young", T_MIR - FLASH, MS, PI)
BTN = {"rArmP": 0.62, "rArmR": -1.42, "rArmZ": 0.72, "rArmY": -0.02, "rArmX": 0.10}
act("young", T_MIR - FLASH, T_DOOR, [
    {"t": 0, **BTN, "lArmR": 0.05, "headPitch": 0.16}, {"t": 0.4, "rArmP": 0.70, "rArmY": 0.06}, {"t": 0.75, "rArmP": 0.60, "rArmY": -0.02}, {"t": 1.1, "rArmP": 0.70, "rArmY": 0.05}, {"t": 1.45, "rArmP": 0.70, "rArmY": 0.06}, {"t": 1.7, "rArmP": 0.60, "rArmY": -0.02}, {"t": 2, "rArmP": 0.72, "rArmY": 0.08, "rArmR": -1.36}, {"t": 2.3, "rArmP": 0.60, "rArmY": 0.0, "rArmR": -1.46},
    {"t": 2.6, "rArmP": 0.72, "rArmY": 0.08, "rArmR": -1.38, "headPitch": 0.10}, {"t": 2.9, "rArmP": 0.62, "rArmY": 0.0}, {"t": 3.15, "rArmP": 0.70, "rArmY": 0.08, "headPitch": -0.04}, {"t": 3.45, "headPitch": -0.10, "headRoll": 0.10, "rArmP": 0.62, "rArmY": 0.0, "ease": "outBack"}, {"t": 4, "headRoll": 0.08}], breathe=0.8)
face("young", "young_happy", T_MIR + 1.95, T_DOOR)

# ---------- the hall: up to the door, a push, out into the light
HX = OX["hall"]; V = 3.0; T0 = T_DOOR + 1.12; ZD = -10.9
step("young", T_DOOR - E, [HX + 1.35, 0.12, ZD + V * (T0 - T_DOOR + E)], PI + 0.36); move("young", T0 - 0.15, [HX + 0.27, 0.12, ZD + V * 0.15], PI + 0.36); move("young", T0 + 0.05, [HX + 0.1, 0.12, ZD], PI, "out")     # from the right to the door
move("young", T_OPEN + 0.85, [HX + 0.1, 0.12, ZD], PI); move("young", T_CLIMB - E - 0.01, [HX + 0.05, 0.12, ZD - 2.7 * (T_CLIMB - T_OPEN - 0.85)], PI, "in")
act("young", T0 - 0.05, T_OPEN + 1.25, [{"t": 0}, {"t": 0.30, "rArmP": 1.42, "rArmR": 0.05, "lean": 0.03, "ease": "quad"}, {"t": T_OPEN - T0 + 0.1, "rArmP": 1.45, "rArmR": 0.05}, {"t": T_OPEN - T0 + 0.6, "rArmP": 1.62, "rArmR": 0.30, "lean": 0.12},
    {"t": T_OPEN - T0 + 0.95, "rArmP": 1.0, "rArmR": 0.2, "lean": 0.02}, {"t": T_OPEN - T0 + 1.3}], fade=0.2, only=["rArmP", "rArmR", "lean", "headPitch"])

# ---------- climbing: a hand up, pull, the other hand
CX, STEP, RISE = OX["climb"], 0.52, 0.72
def climb_y(t):                                                   # (since the cut) he rises in the second half of each reach
    k = math.floor(t / STEP + 0.4); u = t / STEP + 0.4 - k; q = min(1, max(0, (u - 0.35) / 0.65)); return -1.2 + RISE * (k + q * q * (3 - 2 * q))
def climb_pose(t):
    k = math.floor(t / STEP + 0.4); u = t / STEP + 0.4 - k; up = min(1, u / 0.45); up = up * up * (3 - 2 * up); pull = min(1, max(0, (u - 0.35) / 0.65)); pull = pull * pull * (3 - 2 * pull)
    hi, lo = 2.82, 2.22; reach = {"P": lo + (hi - lo) * up + 0.25 * S(PI * up), "Y": 0.10 * up}; hold = {"P": hi - (hi - lo) * pull, "Y": 0.10 * (1 - pull)}
    a, b = ("l", "r") if k % 2 else ("r", "l"); o = {f"{a}ArmP": reach["P"], f"{a}ArmY": reach["Y"], f"{b}ArmP": hold["P"], f"{b}ArmY": hold["Y"], "lArmR": -0.10, "rArmR": -0.10}
    o.update({f"{b}LegP": 0.42 + 0.42 * up * (1 - pull), f"{b}LegY": 0.10 + 0.52 * up * (1 - pull), f"{a}LegP": 0.42, f"{a}LegY": 0.10 * (1 - pull)})
    s = 1 if a == "l" else -1; o.update({"tilt": -0.07 * s * math.sin(PI * u), "twist": 0.10 * s * math.sin(PI * u), "lean": 0.10, "headPitch": -0.30 + 0.05 * S(t * 5), "headYaw": 0.34}); return o
CZ_ = lambda y: -0.10 * (y + 5.2) + 1.25
step("young", T_CLIMB - E, [CX, climb_y(0), CZ_(climb_y(0))], PI)
for i in range(1, int((T_TOP - T_CLIMB) / 0.04)):
    y = climb_y(0.04 * i); move("young", T_CLIMB + 0.04 * i, [CX, y, CZ_(y)], PI)
act("young", T_CLIMB - E, T_TOP, dense(0, T_TOP - T_CLIMB, climb_pose, 0.04), breathe=0)
face("young", "young_nervous", T_CLIMB - E, T_TOP)

# ---------- the others: each with a pace, a rhythm and a way of holding the arms, all of them watching dad
EYE = 4.6
def look(c, t0, t1, pos, yaw, target, seed, delay=0.0, limit=1.12, end=None):
    """Turn the head (and the chest a little) toward a point that moves: pos(t), yaw(t), target(t) in seconds since t0."""
    def f(t):
        p, q, w = pos(t), target(t), yaw(t); a = (math.atan2(q[0] - p[0], q[2] - p[2]) - w + PI) % (2 * PI) - PI
        if abs(a) > 2.4:
            a = 2.4                                                  # (behind them: over the left shoulder, the camera's side)
        k = min(1, max(0, (t - delay) / 0.45)); k = k * k * (3 - 2 * k); h = math.hypot(q[0] - p[0], q[2] - p[2]); tw = max(-0.28, min(0.28, 0.30 * a)); y = max(-limit, min(limit, a - tw))
        return {"headYaw": k * y + 0.05 * S(t * 1.9 + seed), "twist": k * tw + 0.04 * S(t * 3.1 + 2 * seed), "headPitch": max(-0.62, min(0.4, -k * math.atan2(q[1] - p[1], h))) + 0.03 * S(t * 2.7 + 3 * seed), "headRoll": 0.05 * S(t * 1.3 + 1.7 * seed)}
    act(c, t0 - E, t1, dense(0, t1 - t0, f, 0.08), only=["headYaw", "headPitch", "headRoll", "twist"], breathe=0)


ARMS = {"back": lambda t, s: {"lArmP": -0.55 + 0.03 * S(t * 3 + s), "rArmP": -0.55 + 0.03 * S(t * 3 + s), "lArmR": -0.12, "rArmR": -0.12},
        "wave": lambda t, s: {"lArmP": 2.75, "lArmR": 0.18 + 0.34 * S(t * 8.4 + s)},
        "point": lambda t, s: {"lArmP": 0.35 + 0.06 * S(t * 5 + s), "lArmR": 1.42 + 0.05 * S(t * 7)},
        "head": lambda t, s: {"lArmP": 2.78, "rArmP": 2.78, "lArmR": 0.42 + 0.03 * S(t * 2 + s), "rArmR": 0.42 + 0.03 * S(t * 2 + s), "lArmZ": -0.1, "rArmZ": -0.1},
        "hip": lambda t, s: {"rArmP": 0.10, "rArmR": 0.42 + 0.03 * S(t * 2 + s)},
        "shade": lambda t, s: {"lArmP": 2.35 + 0.03 * S(t * 2 + s), "lArmR": -0.42, "lArmX": -0.15, "lArmZ": 0.25},
        "mouth": lambda t, s: {"rArmP": 2.30 + 0.04 * S(t * 15), "rArmR": -0.55, "rArmX": 0.20, "rArmZ": 0.2}}
def arms(c, t0, t1, how, seed=0.0, fade=0.25):
    k = [dict(zip(("t", "ease"), (round(0.06 * i, 3), "linear")), **{a: round(b, 4) for a, b in ARMS[how](0.06 * i, seed).items()}) for i in range(int((t1 - t0) / 0.06) + 2)]
    act(c, t0 - E, t1, k, fade=fade, only=[a for a in k[0] if a not in ("t", "ease")], breathe=0)


def stroll(t0, t1, x0, y, who, target):
    """Along the path from right to left. who: [(name, start offset, z, speed, arms or None, look delay)]"""
    for n, (c, dx, z, v, how, dl) in enumerate(who):
        p = lambda t, dx=dx, z=z, v=v: (x0 + dx - v * t, y + EYE, z)
        step(c, t0 - E, [x0 + dx, y, z], -PI / 2); move(c, t1 - 2 * E, [x0 + dx - v * (t1 - t0), y, z], -PI / 2)
        look(c, t0, t1, p, lambda t: -PI / 2, target, 1.7 * n, dl)
        if how:
            arms(c, t0 + (0 if how in ("back", "head") else 0.5), t1, how, n, 0.01 if how in ("back", "head") else 0.25)


# ---------- on the top: two more steps, then hands on his knees; far below the others stroll by, looking up
PX, PY = OX["top"], 12.0
T_BEND = T_TOP + 0.75
step("young", T_TOP - E, [PX + 1.9, PY, 0.5], -PI / 2); move("young", T_BEND - 0.12, [PX + 0.15, PY, 0.5], -PI / 2); move("young", T_BEND + 0.08, [PX, PY, 0.5], -PI / 2, "out"); move("young", T_BEND + 0.55, [PX, PY, 0.5], -1.08, "quad")
def pant(t, lean=0.62, up=0.50):                                  # bent over, hands on his knees, heaving
    q = min(1, max(0, (t - 0.10) / 0.45)); q = q * q * (3 - 2 * q); br = S(t * 2 * PI * 1.75); ln = q * (lean + 0.085 * br)
    return {"lean": ln, "rootY": math.cos(ln) - 1 + 0.02 * br * q, "lLegP": ln, "rLegP": ln, "lLegR": 0.07, "rLegR": 0.07, "lArmP": ln + 0.40 * q, "rArmP": ln + 0.40 * q, "lArmR": -0.14 * q + 0.08 * (1 - q), "rArmR": -0.14 * q + 0.08 * (1 - q), "headPitch": -up * q + 0.12 * br * q, "headRoll": 0.07 * S(t * 1.7) * q}
act("young", T_BEND - 0.05, T_RIVER, dense(0, T_RIVER - T_BEND + 0.05, lambda t: {**pant(t, 0.50, 0.60), "headYaw": 0.45 * min(1, max(0, (t - 0.4) / 0.4))}, 0.04), breathe=0, fade=0.12)
A[-1]["fadeOut"] = 0.001
def puff(t0, t1):                                                 # breathing hard, mouth open and shut
    t, i = t0, 0
    while t < t1 - 0.01:
        face("young", "young_ooh" if i % 2 else "young_talk", t, min(t1, t + 0.286)); t += 0.286; i += 1
puff(T_TOP - E, T_RIVER)
stroll(T_TOP, T_RIVER, PX + 0.6, 0.06, [("s1", -4.3, -19.2, 2.35, "wave", 0.0), ("s2", 0.5, -20.9, 2.2, None, 0.25), ("s3", 5.6, -19.1, 2.3, "head", 0.1), ("s4", 11.2, -20.5, 2.6, "point", 0.35)], lambda t: (PX, PY + 4, 0.5))

# ---------- the raft: alone, upstream, digging in with the oar; a fin keeps him company
RX, RV = OX["river"] + 5.0, 2.3
rx = lambda t: RX - RV * t
rock_ = lambda t: (0.14 + 0.10 * S(t * 2.3), 0.040 * S(t * 1.9 + 1), 0.045 * S(t * 2.6))     # height, roll about x, pitch about z
def deck(t, lx, lz):
    y, a, b = rock_(t); return [rx(t) + lx, y + 0.42 + lx * S(b) - lz * S(a), lz]
n = int((T_GLIDE - T_RIVER) / 0.06) + 2
PROPS.append({"size": [9, 0.8, 5.6], "pos": [RX, 0.14, 0], "id": "raft", "model": trip.M("raft"), "noContact": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001], "rotY": PI,
              "keys": [{"t": round(T_RIVER + 0.06 * i, 3), "pos": [round(rx(0.06 * i), 3), round(rock_(0.06 * i)[0], 4), 0], "rotX": round(-rock_(0.06 * i)[1], 4), "rotZ": round(-rock_(0.06 * i)[2], 4), "rotY": PI, "ease": "linear"} for i in range(n)]})
fz = lambda t: 4.9 + 0.5 * S(t * 1.5); fx = lambda t: rx(t) + 1.7 - 0.8 * S(t * 1.05 - 0.9)
PROPS.append({"size": [6, 2.6, 0.6], "pos": [RX, 0, 5], "id": "fin", "model": trip.M("fin"), "noContact": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001], "rotY": PI,
              "keys": [{"t": round(T_RIVER + 0.06 * i, 3), "pos": [round(fx(0.06 * i), 3), round(0.10 + 0.10 * S(0.06 * i * 2.7), 3), round(fz(0.06 * i), 3)], "rotX": 0.06 * S(0.06 * i * 3), "rotZ": 0, "rotY": round(PI + 0.30 * math.cos(0.06 * i * 1.5) + 0.10 * S(0.06 * i * 9), 3), "ease": "linear"} for i in range(n)]})
DX, DZ = -0.9, 0.35
step("young", T_RIVER - E, deck(0, DX, DZ), -PI / 2)
for i in range(1, n - 1):
    move("young", min(T_RIVER + 0.06 * i, T_GLIDE - 2 * E), deck(0.06 * i, DX, DZ), -PI / 2)
def row(t):
    p = 2 * PI * t / 1.05; s, c = S(p), math.cos(p); g = min(1, max(0, (t - 0.75) / 0.25)) * (1 - min(1, max(0, (t - 1.95) / 0.25))); ln = 0.12 + 0.16 * s
    return {**ROW, "lArmP": ROW["lArmP"] + 0.34 * s, "rArmP": ROW["rArmP"] + 0.30 * s, "lArmR": ROW["lArmR"] - 0.10 * max(0, c), "lean": ln, "rootY": math.cos(ln) - 1, "twist": -0.10 * s, "headPitch": -0.10 - 0.10 * s + 0.30 * g, "headYaw": 0.30 + 1.0 * g, "lLegP": ln + 0.16, "rLegP": ln - 0.16, "lLegR": 0.06, "rLegR": 0.06, "lArmY": 0.22 * max(0, c)}
act("young", T_RIVER - E, T_GLIDE, dense(0, T_GLIDE - T_RIVER, row), breathe=0)
face("young", "young_nervous", T_RIVER - E, T_RIVER + 0.95); face("young", "young_scared", T_RIVER + 0.95, T_GLIDE)
stroll(T_RIVER, T_GLIDE, OX["river"] + 3.2, 1.02, [("s2", -5.2, -16.9, 2.2, None, 0.1), ("s4", -0.6, -18.3, 2.55, "wave", 0.4), ("s1", 3.7, -16.6, 2.3, "point", 0.0), ("s3", 8.4, -18.1, 2.0, None, 0.25)], lambda t: (rx(t) + DX, 4.8, 0.35))

# ---------- gliding
GX, GV, GYAW = OX["sky"] + 18, 15.0, -PI / 2 + 0.16
gp = lambda t: [GX - GV * t, 0.5 * S(t * 1.8), 0.9 * S(t * 1.3)]
step("young", T_GLIDE - E, gp(0), GYAW)
for i in range(1, int((T_GATE - T_GLIDE) / 0.05)):
    move("young", T_GLIDE + 0.05 * i, gp(0.05 * i), GYAW)
act("young", T_GLIDE - E, T_GATE, dense(0, T_GATE - T_GLIDE, lambda t: {"lean": G_LEAN + 0.05 * S(t * 1.8), "tilt": 0.13 * S(t * 1.3 + 1.2), "lArmP": G_P, "rArmP": G_P, "lArmR": G_R, "rArmR": G_R, "headPitch": -0.80 + 0.06 * S(t * 2.2), "headRoll": -0.10 * S(t * 1.3 + 1.2), "headYaw": 0.20,
    "lLegP": -0.22 + 0.20 * S(t * 7.0), "rLegP": -0.22 - 0.20 * S(t * 7.0), "lLegR": 0.08, "rLegR": 0.08}), breathe=0)
face("young", "young_laugh", T_GLIDE - E, T_GATE)

# ---------- the gate, one shot
QX = OX["gate"]; tg = lambda t: round(T_GATE + t, 3)
XS, ZS, RVEL = QX + 8.56, -0.75, 10.5                              # dad ends up at the right wing wall
dadx = lambda t: XS if t > T_STOP - T_GATE else XS + 1.3 + RVEL * max(0, T_STOP - 0.3 - T_GATE - t)
KIDS = [("s1", 8.0, 1.5, 3.55, 1.0, -13.5, "head", "hip"), ("s2", 12.1, 0.75, 3.45, -1.2, -11.6, None, "mouth"), ("s3", 16.4, 1.75, 3.6, 1.0, -9.4, "back", "shade"), ("s4", 20.6, 0.9, 3.7, -1.0, -6.5, None, "point")]
for n_, (c, x0, z, v, gx, gz, how, end) in enumerate(KIDS):        # along the pavement, in through the gate, and round to look
    ta = (x0 - gx - 0.9) / v; tb = ta + 1.35 / v; tc = tb + (z - 0.9 - gz) / v; q = lambda t, T=(0, ta, tb, tc), X=(x0, gx + 0.9, gx, gx), Z=(z, z, z - 0.9, gz): next(((X[i] + (X[i + 1] - X[i]) * (t - T[i]) / (T[i + 1] - T[i]), Z[i] + (Z[i + 1] - Z[i]) * (t - T[i]) / (T[i + 1] - T[i])) for i in range(3) if t < T[i + 1]), (X[3], Z[3]))
    fin_ = math.atan2(XS - 1 - QX - gx, ZS - gz)
    step(c, T_GATE - E, [QX + x0, 0.335, z], -PI / 2); move(c, tg(ta), [QX + gx + 0.9, 0.335, z], -PI / 2); move(c, tg(tb), [QX + gx, 0.335, z - 0.9], -PI); move(c, tg(tc), [QX + gx, 0.335, gz], -PI); move(c, tg(tc + 0.55), [QX + gx, 0.335, gz], round(fin_ - 2 * PI, 4), "quad")
    yw = lambda t, ta=ta, tb=tb, tc=tc, e=fin_ - 2 * PI: -PI / 2 if t < ta else -PI / 2 * (1 + (t - ta) / (tb - ta)) if t < tb else -PI if t < tc else -PI + (e + PI) * min(1, (t - tc) / 0.55)
    look(c, T_GATE, DUR + 0.5, lambda t, q=q: (QX + q(t)[0], EYE + 0.3, q(t)[1]), yw, lambda t: (dadx(t), 4.0, ZS), 1.3 * n_, 0.15 * n_)
    if how:
        arms(c, T_GATE, tg(tc), how, n_, 0.01); A[-1]["fadeOut"] = 0.3
    if end:
        arms(c, tg(max(tc + 0.4, 5.3 + 0.3 * n_)), DUR + 0.5, end, n_)
face("s2", "laugh", tg(5.6), DUR + 1); face("s1", "ooh", tg(4.6), DUR + 1); face("s3", "ooh", tg(5.2), DUR + 1)
step("young", T_GATE - E, [XS + 60, 0.335, 30], -PI / 2); step("young", T_STOP - 2.6, [XS + 1.3 + RVEL * 2.3, 0.335, -0.4], -PI / 2); move("young", T_STOP - 0.9, [XS + 1.3 + RVEL * 0.6, 0.335, -0.4], -PI / 2); move("young", T_STOP - 0.3, [XS + 1.3, 0.335, ZS], -PI / 2); move("young", T_STOP, [XS, 0.335, ZS], -PI / 2, "out")
def wall(t):                                                      # right hand on the wall, the left one dangling, head hanging, heaving
    q = min(1, max(0, (t - 0.02) / 0.42)); q = q * q * (3 - 2 * q); br = S(t * 2 * PI * 1.7); u = min(1, t / 0.22); u = u * u * (3 - 2 * u); ln = -0.10 * S(PI * min(1, t / 0.3)) * (t < 0.3) + q * (0.36 + 0.06 * br); sw = 0.10 * S(t * 2.6) + 0.16 * S(max(0, t - 0.3) * 5.2) * math.exp(-1.3 * max(0, t - 0.3))
    return {"lean": ln, "rootY": math.cos(ln) - 1 + 0.03 * q + 0.015 * br * q, "lLegP": ln - 0.16 * q, "rLegP": ln + 0.18 * q, "lLegR": 0.06, "rLegR": 0.05, "rArmP": (1.50 + 0.02 * br) * u + ln, "rArmR": -0.05 * q, "lArmP": ln + 0.06 + sw * q, "lArmR": 0.06 + 0.03 * S(t * 2.1), "headPitch": 0.58 * q + 0.10 * br * q, "headRoll": 0.05 * S(t * 1.7) * q}
act("young", T_STOP - 0.05, DUR + 1, dense(0, DUR + 1 - T_STOP, wall, 0.04), breathe=0, fade=0.12)
face("young", "young_scared", T_GATE - E, T_STOP); puff(T_STOP, DUR + 0.3)

# ============================================================ shots: hard cuts, handheld
HM, HO = OX["mirror"], OX["hall"]
C = lambda *k: [{"t": round(a, 3), "pos": [round(v, 3) for v in p], "target": [round(v, 3) for v in q], "fov": f, "ease": e} for a, p, q, f, e in k]
o = lambda ox, v: [ox + v[0], v[1], v[2]]
yc = lambda t: climb_y(t)
ry = lambda t: rx(t)
past = {"memory": {"sepia": 0.04, "glow": 0.15, "haze": 0.05, "grain": 0, "dust": 0}}      # a soft glow on everything that is long ago
HOME = {**HA["light"], "key": 0.80, "keyColor": "#FFC890", "ambient": 0.36, "ambientSky": "#E8D2BC", "fill": 0.26, "rim": 0.45, "rimColor": "#FFC68C", "rimDir": [0.35, -0.30, -1.0], "exposure": 0.95, "contrast": 1.3, "vignette": 2.4}
MIRL = {**A_["mirror"]["light"], "key": 2.7, "keyColor": "#FFC583", "ambient": 0.42, "fill": 0.36, "rim": 0.9, "rimColor": "#FFD9A2", "exposure": 1.0, "contrast": 1.3, "vignette": 2.2}
HALL = {**A_["hall"]["light"], "ambient": 0.17, "rim": 0.25, "vignette": 2.6, "contrast": 1.3}
shots = [
    {"start": 0, "focus": "dad", "require": ["noob", "bro"], "pos": [-1.7, 5.4, -10.6], "target": [0.35, 2.75, 1.2], "endPos": [-1.0, 5.0, -9.4], "endTarget": [0.3, 2.85, 1.2], "fov": 57, "light": HOME, "dof": {"fStop": 2.8, "focalLength": 60}},
    {"start": T_KIDS, "focus": "noob", "require": ["bro"], "pos": [0.9, 5.2, 6.4], "target": [0.0, 2.35, -1.1], "endPos": [0.4, 4.7, 5.6], "endTarget": [0.0, 2.4, -1.1], "fov": 58, "light": {**HOME, "rimDir": [-0.35, -0.25, 1.0], "key": 0.65}, "dof": {"fStop": 2.8, "focalLength": 60}},
    {"start": T_MIR, "focus": "young", "in": "memory", "inLen": FLASH, "memZoom": 1.6, "ripple": 20, "pos": o(HM, [2.9, 1.9, 0.2]), "target": o(HM, [-0.95, 1.0, -8.5]), "endPos": o(HM, [2.7, 4.6, -0.1]), "endTarget": o(HM, [-0.95, 4.15, -8.5]), "fov": 33, "endFov": 24, "moveT": [T_MIR + 0.25, T_MIR + 2.1], "moveEase": "quad", "light": MIRL, **past},
    {"start": T_DOOR, "focus": "young", "pos": o(HO, [-2.3, 4.7, 4.6]), "target": o(HO, [0.9, 4.0, -14]), "endPos": o(HO, [-1.3, 4.3, -3.8]), "endTarget": o(HO, [0.1, 4.0, -14]), "fov": 52, "endFov": 46, "moveT": [T_DOOR, T_CLIMB], "moveEase": "quad", "rollTo": 6, "light": HALL, **past},
    {"start": T_CLIMB, "focus": "young", "in": "white", "whiteLen": [0.55, 1.0], "camKeys": C(*[(T_CLIMB + a, [CX - 10.2 + 0.4 * a, yc(a) * 0.86 + 3.2 + 0.35 * a, 4.6 - 0.1 * a], [CX + 0.3, yc(a) * 0.86 + 3.8, 0.95], 54, "linear") for a in [0.1 * i for i in range(32)]]), "light": A_["climb"]["light"], "dof": {"fStop": 2.8, "focalLength": 60}, **past},
    {"start": T_TOP, "focus": "young", "require": STUD, "pos": o(PX, [1.0, PY + 15.6, 9.0]), "target": o(PX, [-0.2, PY + 1.2, -3.2]), "endPos": o(PX, [0.2, PY + 14.2, 8.0]), "endTarget": o(PX, [-0.4, PY + 1.2, -3.2]), "fov": 54, "light": A_["top"]["light"], **past},
    {"start": T_RIVER, "focus": "young", "require": STUD, "camKeys": C(*[(T_RIVER + a, [ry(a) - 3.6 + 0.3 * a, 8.0, 15.2 - 0.3 * a], [ry(a) + 0.5, 3.9, 0], 54, "linear") for a in (0, 3.4)]), "light": A_["river"]["light"], **past},
    {"start": T_GLIDE, "focus": "young", "camKeys": C(*[(T_GLIDE + a, [GX - GV * a - 7.6 + 1.1 * a, 0.6 + 0.7 * a, 16.0], [GX - GV * a - 1.7, 4.6, 0.4], 60, "linear") for a in (0, 2.8)]), "light": A_["sky"]["light"], **past},
    {"start": T_GATE, "focus": "young", "require": STUD, "camKeys": C((T_GATE, [QX + 1.2, 4.9, 15.6], [QX + 0.2, 7.0, -5], 58, "quad"), (tg(0.55), [QX + 1.3, 4.85, 15.4], [QX + 0.3, 6.9, -5], 58, "linear"),
        (tg(1.6), [QX + 8.6, 4.7, 14.6], [QX + 8.0, 3.7, -0.4], 55, "quad"), (tg(3.1), [QX + 5.4, 4.7, 14.2], [QX + 4.6, 3.8, -0.6], 55, "quad"), (tg(4.35), [XS + 5.4, 4.5, 12.6], [XS + 4.4, 3.4, -0.4], 53, "quad"),
        (T_STOP + 0.45, [XS - 1.0, 4.4, 13.8], [XS - 2.4, 3.8, -1], 56, "quad"), (DUR, [XS - 1.4, 3.9, 11.7], [XS - 2.3, 3.4, -1], 55, "quad")), "light": {**A_["gate"]["light"], "key": 2.0, "ambient": 0.52, "fill": 0.55, "exposure": 1.0}, **past},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.62, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]
def sky_at(k, sx, sy):
    """A point far off that stands at (sx, sy) of the picture (-1..1, right and up) as shot k begins."""
    s = shots[k]; K = s["camKeys"][0] if "camKeys" in s else s; p, q = K["pos"], K["target"]; f = [b - a for a, b in zip(p, q)]; m = math.hypot(*f); f = [v / m for v in f]; h = math.hypot(f[0], f[2]); r = [-f[2] / h, 0, f[0] / h]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; T = math.tan(math.radians(K["fov"] / 2)); return [p[i] + 150 * (f[i] + r[i] * T * 9 / 16 * sx + u[i] * T * sy) for i in range(3)]
def sun(t0, t1, at, a=0.62, r=640, **kw):                            # the low sun just out of (or in) the picture, with soft shafts
    return {"at": [round(v, 2) for v in at], "color": "#FFD79A", "rays": 13, "rayA": 0.26, "rayR": 1700, "keys": [{"t": round(t0, 3), "a": a, "r": r, "haze": 0.05}, {"t": round(t1, 3), "a": a, "r": r, "haze": 0.05}], **kw}
glares = [{"at": [HO, 4.2, -15.5], "color": "#FFF3DA", "rays": 15, "rayA": 0.35, "rayR": 1900, "keys": [{"t": T_OPEN, "a": 0, "r": 260}, {"t": T_OPEN + 0.35, "a": 0.40, "r": 620}, {"t": T_OPEN + 1.1, "a": 0.85, "r": 1050, "haze": 0.08}, {"t": T_CLIMB, "a": 1.0, "r": 1750, "haze": 0.34}]},
          sun(T_CLIMB, T_TOP, sky_at(4, 0.95, 0.80)), sun(T_TOP, T_RIVER, sky_at(5, 1.1, 1.05), 0.5, 800), sun(T_RIVER, T_GLIDE, sky_at(6, 0.95, 0.98)), sun(T_GLIDE, T_GATE, sky_at(7, -0.95, 0.95)), sun(T_GATE, DUR + 1, sky_at(8, 1.0, 0.92), 0.5)]
def beam(x0, y0, z0, dx, dy, dz, w, h, **kw):                         # one shaft through a window pane: its near edge, carried along the light
    return {"quad": [[x0, y0 + h, z0], [x0, y0, z0], [x0 + dx, y0 + dy, z0 + dz], [x0 + dx * 1.12, y0 + h + dy, z0 + dz + w]], **kw}
R_ = 2 * -4.9                                                         # the mirror shows the room the other way round
beams = [{"quad": [[HM - 7.8, 8.6 - 0.2 * i, R_ + 4.2 - 1.6 * i], [HM - 7.8, 5.2 - 0.2 * i, R_ + 4.2 - 1.6 * i], [HM + 3.4, -0.6, R_ + 3.0 - 1.6 * i], [HM + 6.2, 1.6, R_ + 3.0 - 1.6 * i]], "color": "#FFD08C", "a": 0.09, "blur": 18, "start": T_MIR - FLASH, "end": T_DOOR} for i in range(2)]
ML, HL = A_["mirror"]["lights"], A_["hall"]["lights"]; OUT = {"t": T_CLIMB, "intensity": 0, "cut": True}
lights = [{**HA["lights"][0], "keys": [{"t": -1, "intensity": 1.5}, {"t": T_MIR, "intensity": 0.9, "pos": ML["lamp"], "color": "#FFB867", "range": 12, "cut": True}, {"t": T_DOOR, "intensity": 1.1, "pos": HL["lamp"], "color": "#FFB45E", "range": 13, "cut": True}, OUT]},
          {**HA["lights"][1], "keys": [{"t": -1, "intensity": 0.45}, {"t": T_MIR, "intensity": 1.1, "pos": ML["window"], "color": "#FFD598", "range": 15, "cut": True}, {"t": T_DOOR, "intensity": 0.0, "pos": HL["door"], "color": "#FFF3D8", "range": 24, "cut": True},
                                          {"t": T_OPEN, "intensity": 0.0, "pos": HL["door"], "color": "#FFF3D8", "range": 24}, {"t": T_OPEN + 1.0, "intensity": 2.6, "pos": HL["door"], "color": "#FFF3D8", "range": 24}, OUT]},
          {**HA["lights"][2], "keys": [{"t": -1, "intensity": 0.9}, {"t": T_MIR, "intensity": 0, "cut": True}]}]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0.05, "propSpecular": 0.03,
    "title": "how dad went to school\nback then:", "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "glares": glares, "beams": beams,
    "environment": {"sky": ["#4C86D2", "#FFDDB4"], "ground": "#8FBF66", "groundY": -0.9},
    "lightingOverrides": {**HOME, "fog": [120, 560], "shadowDarkness": 0.24, "bloom": {"threshold": 0.86, "weight": 0.28, "kernel": 64}, "glow": 0.55, "grain": 0, "dof": {"fStop": 5.6, "focalLength": 50},
                          "grade": {"globalSaturation": 14, "shadowsHue": 235, "shadowsDensity": 14, "shadowsSaturation": 4, "highlightsHue": 26, "highlightsDensity": 22}},
    "lights": lights, "props": PROPS,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
with wave.open(os.path.join(HERE, "build", "voice.wav"), "wb") as w:   # no sound at all
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(bytes(4 * int(48000 * DUR)))
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {DUR:.2f}s | {len(PROPS)} props")
if bad:
    sys.exit(1)
