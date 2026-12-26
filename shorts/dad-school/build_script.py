"""Dad's way to school: dad on the couch tells the kids how he got to school back then. Hard cuts only, handheld all the way.

   0.0  living room, now: dad tells his story, noob and little brother on the carpet hugging their knees     2.8  the kids' faces
   4.5  back then (no beard): he does up his top button in the mirror, camera from his shoes up to his face
   7.4  the dark hall: he opens the front door, blinding light outside                                       11.0  climbing the mountain
  13.6  wiping his sweat; behind him the other students stroll along the easy path                           16.4  on a raft, upstream, a shark's fin beside him
  19.6  gliding                                                                                               22.4  the school gate, one shot: gate, students from the right, dad from the left

Run (from the repo root):
  .venv/bin/python shorts/dad-school/build_script.py && scripts/render-parallel.sh shorts/dad-school
Needs the models of tools/make_adventure_props.py; the sounds are made by shorts/dad-school/sound.py."""
import hashlib
import json
import math
import os
import random
import sys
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
T_SWEAT = T_CLIMB + 2.6
T_RIVER = T_SWEAT + 2.8
T_GLIDE = T_RIVER + 3.2
T_GATE = T_GLIDE + 2.8
DUR = round(T_GATE + 7.0, 3)
T_OPEN = T_DOOR + 1.45                                            # the front door starts to swing
T_STOP = T_GATE + 4.55                                            # dad stops at the gate
CUTS = [0, T_KIDS, T_MIR, T_DOOR, T_CLIMB, T_SWEAT, T_RIVER, T_GLIDE, T_GATE, DUR]

# ============================================================ the school's sign
def sign():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1260, 190), "#2F5D7C"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "PatrickHand.ttf"), 168)
    w = d.textbbox((0, 0), "S C H O O L", font=f); d.text(((1260 - w[2] - w[0]) / 2, 95 - (w[3] + w[1]) / 2), "S C H O O L", font=f, fill="#FFF3D6", stroke_width=5, stroke_fill="#FFF3D6"); im.rotate(90, expand=True).save(os.path.join(HERE, "sign.png"))


sign()
# ============================================================ sets, each shown only during its own shots
OX = {"home": 0, "mirror": 700, "hall": 1000, "climb": 1600, "path": 2300, "river": 3000, "sky": 3700, "gate": 4400}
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
SETS = {"home": (home, HA), "mirror": mirror_room(OX["mirror"]), "hall": front_hall(OX["hall"], DOOR_KEYS), "climb": trip.climb(OX["climb"]), "path": trip.path_view(OX["path"]), "river": trip.river(OX["river"]),
        "sky": trip.sky(OX["sky"]), "gate": trip.school_gate(OX["gate"])}
WHEN = {"home": (0, 2), "mirror": (2, 3), "hall": (3, 4), "climb": (4, 5), "path": (5, 6), "river": (6, 7), "sky": (7, 8), "gate": (8, 9)}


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
    t0, t1 = CUTS[WHEN[k][0]], CUTS[WHEN[k][1]]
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
ROW = {"lArmP": 1.12, "rArmP": 1.12, "lArmR": -0.60, "rArmR": -0.10, "lArmX": -0.45, "rArmX": 0.0, "lArmY": 0.1}
OAR = {"file": "/assets/props/adv_oar.glb", "joint": "rsh", **grip("rsh", ROW, [-1.35, 3.1, 1.55], [0, 0, -33])}
student = lambda acc, b, face, skin=SK, girl=False: {"outfit": "femaleStudent" if girl else "maleStudent", "face": face, "colors": {"head": skin, "arms": skin, "legs": skin, "skin": skin}, "accessories": [*acc, bag(b)], "bob": False, "rotationY": 0}
chars = {
    "noob": {**cast.noob(), "position": [1.55, 0.16, -1.2], "rotationY": -0.18, "scale": 0.80, "headScale": 1.1, "faceY": 0.12, "bob": False, "autoWalk": False},
    "bro": {"outfit": False, "face": "neutral", "colors": {"head": SK, "arms": SK, "torso": "#FFFFFF", "legs": "#3F5E8C"}, "accessories": ["redCap"], "position": [-1.45, 0.13, -1.1], "rotationY": 0.17, "scale": 0.68, "headScale": 1.18, "bob": False, "autoWalk": False},
    "dad": {**cast.dad(), "position": [0.0, 1.5, 5.75], "rotationY": PI, "bob": False, "autoWalk": False},
    "young": {"outfit": "maleStudent", "face": "young_neutral", "colors": cast.skin(), "accessories": ["dadHair", "dadGlasses", bag("#8A5A34", show=[T_DOOR, 999]), GLIDER], "position": OFF(0), "rotationY": 0, "bob": False},
    "rower": {"outfit": False, "face": "flat", "colors": {"head": "#B97F58", "arms": "#B97F58", "torso": "#EDE3CC", "legs": "#5B6B4A"}, "accessories": [{"file": "/assets/accessories/adv_straw_hat.glb", "joint": "neck", "at": [0, 1.0, 0]}, OAR], "position": OFF(1), "rotationY": PI / 2, "bob": False, "autoWalk": False},
    "s1": {**student([{"preset": "coolHair", "color": "#6B4226"}], "#D9473B", "happy"), "position": OFF(2)},
    "s2": {**student(["blondeHair"], "#F08FB4", "joy", girl=True), "position": OFF(3)},
    "s3": {**student(["shortHair"], "#4C93C9", "neutral", "#EAB892"), "position": OFF(4)},
    "s4": {**student(["longHair"], "#F2B93B", "happy", "#EAB892", girl=True), "position": OFF(5)},
}
STUD = ["s1", "s2", "s3", "s4"]
moves, A, emotes, shakes = [], [], [], []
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
act("dad", -0.5, T_MIR, [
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


act("noob", -1, T_MIR, [{"t": 0, **hug(), "headPitch": -0.16}, {"t": 1.9, "headPitch": -0.20, "headRoll": 0.08}, {"t": 2.5, "headPitch": -0.14, "headRoll": 0.0}, {"t": 3.6, "headPitch": -0.18, "headRoll": -0.07}, {"t": 4.05, "headPitch": -0.14}, {"t": 4.45, "headPitch": -0.20, "headRoll": 0.14, "lean": 0.02, "ease": "outBack"}, {"t": 5.4, "headRoll": 0.10}], breathe=0.7)
act("bro", -1, T_MIR, [{"t": 0, **hug(), "headPitch": -0.20}, {"t": 1.6, "headPitch": -0.16, "headRoll": -0.10}, {"t": 2.7, "headPitch": -0.24, "headRoll": 0.05}, {"t": 4.1, "headPitch": -0.20, "headRoll": 0.0}, {"t": 4.7, "headPitch": -0.15, "headYaw": 0.0}, {"t": 5.0, "headYaw": 0.42, "headPitch": -0.10, "ease": "quad"}, {"t": 5.6, "headYaw": 0.38}], breathe=0.7)
face("noob", "neutral", -1, T_KIDS + 0.55); face("noob", "ooh", T_KIDS + 0.55, T_MIR); face("bro", "neutral", -1, 1.4); face("bro", "ooh", 1.4, T_KIDS + 0.9); face("bro", "happy", T_KIDS + 0.9, T_MIR)

# ---------- back then: the mirror, the top button
MS = A_["mirror"]["stand"]; step("young", T_MIR - E, MS, PI)
BTN = {"rArmP": 0.62, "rArmR": -1.42, "rArmZ": 0.72, "rArmY": -0.02, "rArmX": 0.10}
act("young", T_MIR - E, T_DOOR, [
    {"t": 0, **BTN, "lArmR": 0.05, "headPitch": 0.16}, {"t": 0.35, "rArmP": 0.70, "rArmY": 0.06}, {"t": 0.6, "rArmP": 0.60, "rArmY": -0.02}, {"t": 0.9, "rArmP": 0.72, "rArmY": 0.08, "rArmR": -1.36}, {"t": 1.2, "rArmP": 0.60, "rArmY": 0.0, "rArmR": -1.46},
    {"t": 1.5, "rArmP": 0.72, "rArmY": 0.08, "rArmR": -1.38, "headPitch": 0.10}, {"t": 1.8, "rArmP": 0.62, "rArmY": 0.0}, {"t": 2.05, "rArmP": 0.70, "rArmY": 0.08, "headPitch": -0.04}, {"t": 2.35, "headPitch": -0.10, "headRoll": 0.10, "rArmP": 0.62, "rArmY": 0.0, "ease": "outBack"}, {"t": 2.9, "headRoll": 0.08}], breathe=0.8)
face("young", "young_happy", T_MIR + 1.95, T_DOOR)

# ---------- the hall: up to the door, a push, out into the light
HX = OX["hall"]; V = 3.0; T0 = T_DOOR + 1.12; ZD = -10.9
step("young", T_DOOR - 0.4, [HX + 0.1, 0.12, ZD + V * (T0 - T_DOOR + 0.4)], PI); move("young", T0 - 0.15, [HX + 0.1, 0.12, ZD + V * 0.15], PI); move("young", T0 + 0.05, [HX + 0.1, 0.12, ZD], PI, "out")
move("young", T_OPEN + 0.85, [HX + 0.1, 0.12, ZD], PI); move("young", T_CLIMB - E - 0.01, [HX + 0.1, 0.12, ZD - 2.7 * (T_CLIMB - T_OPEN - 0.85)], PI, "in")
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
for i in range(1, int((T_SWEAT - T_CLIMB) / 0.04)):
    y = climb_y(0.04 * i); move("young", T_CLIMB + 0.04 * i, [CX, y, CZ_(y)], PI)
act("young", T_CLIMB - E, T_SWEAT, dense(0, T_SWEAT - T_CLIMB, climb_pose, 0.04), breathe=0)
face("young", "young_nervous", T_CLIMB - E, T_SWEAT)
RS = random.Random(3)
for i in range(16):                                              # pebbles come loose under his feet
    t0 = T_CLIMB + 0.15 + 0.15 * i; y = climb_y(t0 - T_CLIMB) + RS.uniform(-0.2, 0.5); d = RS.uniform(0.12, 0.34); p0 = [round(CX + RS.uniform(-1.2, 1.2), 3), round(y, 3), round(-0.1 * y + 0.55, 3)]
    PROPS.append({"size": [d, d * 0.8, d * 1.1], "pos": p0, "color": ["#9D948A", "#B5AB9D", "#857E77"][i % 3], "shape": "sphere", "noContact": True, "show": [round(t0, 3), T_SWEAT - 0.001], "fall": {"t": round(t0, 3), "g": 20, "spin": 6, "dx": round(RS.uniform(-0.8, 0.8), 2), "dz": round(RS.uniform(1.2, 2.6), 2)}})

# ---------- the ledge: he wipes his forehead, they stroll past
PX = OX["path"]; step("young", T_SWEAT - E, [PX - 1.0, 0.6, 0.2], 0.16)
def wipe(t):
    br = S(t * 9.0); w = min(1, max(0, (t - 0.15) / 0.40)); w = w * w * (3 - 2 * w); dn = min(1, max(0, (t - 1.95) / 0.35)); dn = dn * dn * (3 - 2 * dn); k = w * (1 - dn); s = 0.5 - 0.5 * math.cos(2 * PI * max(0, t - 0.55) / 0.72)
    return {"rArmP": 0.1 + k * 2.62 + 0.05 * br * (1 - k), "rArmR": 0.05 + k * (0.62 + 0.62 * s), "rArmY": 0.62 * k, "rArmZ": 0.20 * k, "rArmX": 0.10 * k, "lArmP": 0.25 + 0.05 * br, "lArmR": 0.10, "headYaw": k * (0.16 - 0.30 * s), "headPitch": 0.05 + 0.05 * br + 0.05 * k, "headRoll": 0.05 * k, "lean": 0.05 + 0.035 * br, "rootY": 0.03 * br}
act("young", T_SWEAT - E, T_RIVER, dense(0, T_RIVER - T_SWEAT, wipe), breathe=0)
face("young", "young_talk", T_SWEAT - E, T_RIVER)
for i, (dt, x, y, r) in enumerate(((0.35, 0.95, 1.0, 0.5), (0.95, 1.1, 0.75, 0.6), (1.55, 0.9, 1.1, 0.4), (2.1, 1.05, 0.8, 0.5))):
    emotes.append({"char": "young", "icon": "drop", "start": round(T_SWEAT + dt, 3), "end": round(T_SWEAT + dt + 0.62, 3), "at": [x, y], "size": [104, 84, 96, 84][i], "rot": -r, "rise": -1.5})


def stroll(t0, t1, x0, v, y, zs, dxs, yaw, seed=0):
    """The other students, walking along x at an easy pace, chatting."""
    for i, c in enumerate(STUD):
        step(c, t0 - E, [x0 + dxs[i], y, zs[i]], yaw); move(c, t1 - 2 * E, [x0 + dxs[i] + v * (t1 - t0), y, zs[i]], yaw)
        s = 1.1 * (1 if v < 0 else -1); act(c, t0 - E, t1, [{"t": 0, "headYaw": 0.5 * s}, {"t": 0.8 + 0.2 * i, "headYaw": 0.55 * s, "headPitch": 0.06}, {"t": 1.3 + 0.2 * i, "headYaw": 0.15 * s, "headRoll": 0.05}, {"t": 2.4 + 0.1 * i, "headYaw": 0.45 * s, "headRoll": -0.06}, {"t": 9}], only=["headYaw", "headPitch", "headRoll"])


stroll(T_SWEAT, T_RIVER, PX + 3.2, -2.5, 0.06, [-15.2, -17.0, -15.4, -16.9], [0, 1.7, 3.7, 5.3], -PI / 2)

# ---------- the raft: upstream, the rower digs in, a fin keeps them company
RX, RV = OX["river"] - 4.0, 2.3
rx = lambda t: RX + RV * t
rock_ = lambda t: (0.14 + 0.10 * S(t * 2.3), 0.040 * S(t * 1.9 + 1), 0.045 * S(t * 2.6))     # height, roll about x, pitch about z
def deck(t, lx, lz):
    y, a, b = rock_(t); return [rx(t) + lx, y + 0.42 + lx * S(b) - lz * S(a), lz]
n = int((T_GLIDE - T_RIVER) / 0.06) + 2
PROPS.append({"size": [9, 0.8, 5.6], "pos": [RX, 0.14, 0], "id": "raft", "model": trip.M("raft"), "noContact": True, "wake": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001],
              "keys": [{"t": round(T_RIVER + 0.06 * i, 3), "pos": [round(rx(0.06 * i), 3), round(rock_(0.06 * i)[0], 4), 0], "rotX": round(rock_(0.06 * i)[1], 4), "rotZ": round(rock_(0.06 * i)[2], 4), "rotY": 0, "ease": "linear"} for i in range(n)]})
fz = lambda t: 4.6 + 0.7 * S(t * 1.5); fx = lambda t: rx(t) + 0.6 + 1.3 * S(t * 1.05 - 0.9)
PROPS.append({"size": [6, 2.6, 0.6], "pos": [RX, 0, 5], "id": "fin", "model": trip.M("fin"), "noContact": True, "wake": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001],
              "keys": [{"t": round(T_RIVER + 0.06 * i, 3), "pos": [round(fx(0.06 * i), 3), round(0.10 + 0.10 * S(0.06 * i * 2.7), 3), round(fz(0.06 * i), 3)], "rotX": 0.06 * S(0.06 * i * 3), "rotZ": 0, "rotY": round(-0.30 * math.cos(0.06 * i * 1.5) + 0.10 * S(0.06 * i * 9), 3), "ease": "linear"} for i in range(n)]})
for c, lx, lz, yaw in (("young", 2.3, 0.35, PI / 2 - 0.25), ("rower", -2.5, 0.35, PI / 2)):
    step(c, T_RIVER - E, deck(0, lx, lz), yaw)
    for i in range(1, n - 1):
        move(c, min(T_RIVER + 0.06 * i, T_GLIDE - 2 * E), deck(0.06 * i, lx, lz), yaw)
chars["young"]["autoWalk"] = True
# (his legs stay still on the raft: the leg values are driven below)
act("young", T_RIVER - E, T_GLIDE, dense(0, T_GLIDE - T_RIVER, lambda t: {"lArmR": 0.62 + 0.20 * S(t * 4.2), "rArmR": 0.62 - 0.20 * S(t * 4.2), "lArmP": 0.15, "rArmP": 0.15, "tilt": 0.07 * S(t * 2.1), "lLegR": 0.10, "rLegR": 0.10, "rootY": 0.0,
    "headYaw": (lambda q: -0.95 * q)(min(1, max(0, (t - 0.55) / 0.25)) * (1 - min(1, max(0, (t - 1.75) / 0.25))) + 0.8 * min(1, max(0, (t - 2.35) / 0.2))), "headPitch": 0.16 * min(1, max(0, (t - 0.55) / 0.25)), "lean": -0.03}), breathe=0.5)
face("young", "young_neutral", T_RIVER - E, T_RIVER + 0.7); face("young", "young_scared", T_RIVER + 0.7, T_GLIDE)
def row(t):
    p = 2 * PI * t / 1.05; s, c = S(p), math.cos(p)
    return {**ROW, "rArmP": ROW["rArmP"] + 0.34 * s, "lArmP": ROW["lArmP"] + 0.30 * s, "rArmR": ROW["rArmR"] - 0.10 * max(0, c), "lean": 0.12 + 0.16 * s, "twist": 0.10 * s, "headPitch": -0.10 - 0.10 * s, "lLegP": 0.12 + 0.16 * s, "rLegP": 0.12 + 0.16 * s, "rArmY": 0.22 * max(0, c)}
act("rower", T_RIVER - E, T_GLIDE, dense(0, T_GLIDE - T_RIVER, row), breathe=0)
stroll(T_RIVER, T_GLIDE, OX["river"] - 12.8, 2.5, 1.02, [-16.8, -18.5, -17.0, -18.4], [6.6, 4.9, 2.6, 0.9], PI / 2)
RW = random.Random(8)
for i in range(26):                                              # white water at the bow and round the oar
    side = i % 3 == 2; per, ph, z0, h = RW.uniform(0.40, 0.62), RW.random(), RW.uniform(-2.6, 2.8), RW.uniform(0.5, 1.5); d = RW.uniform(0.16, 0.42); ks = []
    for k in range(n):
        t = 0.06 * k; u = (t / per + ph) % 1; x = rx(t) + (4.6 + 0.5 * u - 1.6 * u * u if not side else -1.9 - 1.8 * u); z = z0 * (1 + 0.25 * u) if not side else 3.6 + 0.3 * z0 * u
        ks.append({"t": round(T_RIVER + t, 3), "pos": [round(x, 3), round(-0.1 + h * 4 * u * (1 - u) * (0.6 if side else 1), 3), round(z, 3)], "ease": "linear" if u > 0.06 / per else "step"})
    PROPS.append({"size": [d, d, d], "pos": ks[0]["pos"], "color": "#F4FBFF", "shape": "sphere", "noShadow": True, "noContact": True, "keys": ks, "show": [T_RIVER - 0.001, T_GLIDE - 0.001]})

# ---------- gliding
GX, GV, GZ = OX["sky"], 15.0, 0.0
gp = lambda t: [GX + 0.9 * S(t * 1.3), 0.5 * S(t * 1.8), GZ + GV * t]
step("young", T_GLIDE - E, gp(0), 0.0)
for i in range(1, int((T_GATE - T_GLIDE) / 0.05)):
    move("young", T_GLIDE + 0.05 * i, gp(0.05 * i), 0.0)
act("young", T_GLIDE - E, T_GATE, dense(0, T_GATE - T_GLIDE, lambda t: {"lean": G_LEAN + 0.05 * S(t * 1.8), "tilt": 0.13 * S(t * 1.3 + 1.2), "lArmP": G_P, "rArmP": G_P, "lArmR": G_R, "rArmR": G_R, "headPitch": -0.80 + 0.06 * S(t * 2.2), "headRoll": -0.10 * S(t * 1.3 + 1.2), "headYaw": 0.12,
    "lLegP": -0.22 + 0.20 * S(t * 7.0), "rLegP": -0.22 - 0.20 * S(t * 7.0), "lLegR": 0.08, "rLegR": 0.08}), breathe=0)
face("young", "young_laugh", T_GLIDE - E, T_GATE)

# ---------- the gate, one shot
QX = OX["gate"]; GD = [0, 1.9, 3.8, 5.7]; tg = lambda t: round(T_GATE + t, 3)
stroll(T_GATE, T_GATE + 3.9, QX + 7.4 + 2.6 * 1.95, -2.6, 0.335, [-1.7, 0.4, -1.5, 0.6], GD, -PI / 2)
for i, c in enumerate(STUD):                                     # ... and in through the gate
    x = QX + 7.4 + 2.6 * 1.95 + GD[i] - 2.6 * 3.9; z = [-1.7, 0.4, -1.5, 0.6][i]; gx = QX + (1.6 if i % 2 else -1.5); d = abs(x - gx)
    move(c, tg(3.9) + d / 2.6, [gx, 0.335, z], -PI / 2); moves.append({"char": c, "t": round(tg(3.9) + d / 2.6 + 5, 3), "pos": [gx, 0.335, round(z - 13, 3)], "yaw": PI, "ease": "linear"})
XS, ZS = QX - 6.6, -0.2; RVEL = 10.5
step("young", T_GATE - E, [XS - 34, 0.335, 12], PI / 2); step("young", T_STOP - 2.3, [XS - 1.3 - RVEL * 2.0, 0.335, ZS], PI / 2); move("young", T_STOP - 0.3, [XS - 1.3, 0.335, ZS], PI / 2); move("young", T_STOP, [XS, 0.335, ZS], PI / 2, "out")
move("young", T_STOP + 0.15, [XS, 0.335, ZS], PI / 2); move("young", T_STOP + 0.60, [XS, 0.335, ZS], 0.62, "quad")
def pant(t):                                                      # bent over, hands on his knees, heaving
    q = min(1, max(0, (t - 0.15) / 0.40)); q = q * q * (3 - 2 * q); br = S(t * 2 * PI * 2.1); ln = -0.16 * S(PI * min(1, t / 0.3)) * (t < 0.3) + q * (0.62 + 0.075 * br)
    return {"lean": ln, "rootY": math.cos(ln) - 1 + 0.02 * br * q, "lLegP": ln, "rLegP": ln, "lLegR": 0.06, "rLegR": 0.06, "lArmP": ln + 0.40 * q, "rArmP": ln + 0.40 * q, "lArmR": -0.14 * q + 0.08 * (1 - q), "rArmR": -0.14 * q + 0.08 * (1 - q), "headPitch": -0.50 * q + 0.09 * br * q, "headRoll": 0.05 * S(t * 1.7) * q}
act("young", T_STOP - 0.05, DUR + 1, dense(0, DUR + 1 - T_STOP, pant, 0.04), breathe=0, fade=0.12)
face("young", "young_scared", T_GATE - E, T_STOP)
t, i = T_STOP, 0
while t < DUR:
    face("young", "young_ooh" if i % 2 else "young_talk", t, t + 0.238); t += 0.238; i += 1
for i in range(7):
    dt = 0.55 + 0.33 * i; s = 1 if i % 2 else -1; emotes.append({"char": "young", "icon": "drop", "start": round(T_STOP + dt, 3), "end": round(T_STOP + dt + 0.5, 3), "at": [s * (1.0 + 0.1 * (i % 3)), 0.9], "size": 92 - 8 * (i % 3), "rot": 0.55 * s, "rise": -1.3})
for i in range(9):                                               # dust from the skid
    a = i * 0.7; r = 0.05 + 0.03 * (i % 3); t0 = T_STOP - 0.26 + 0.03 * i; x, z = XS - 0.6 + 0.12 * i, ZS + 0.5 * S(a * 2.1)
    PROPS.append({"size": [1, 1, 1], "pos": [x, 0.5, z], "model": trip.M(f"cloud{i % 3}"), "scale": round(r, 3), "emissive": 0.4, "color": "#E9DFCB", "noShadow": True, "noContact": True, "show": [round(t0, 3), round(t0 + 0.42, 3)],
                  "keys": [{"t": round(t0, 3), "pos": [round(x, 3), 0.45, round(z, 3)]}, {"t": round(t0 + 0.42, 3), "pos": [round(x + 1.3 + 0.2 * (i % 4), 3), round(1.0 + 0.16 * (i % 3), 3), round(z + 0.7 * S(a), 3)], "rotY": 1.2, "ease": "out"}]})
for i in range(4):
    shakes.append({"t": round(T_STOP - 0.28 + 0.07 * i, 3), "amp": 0.004, "len": 0.2, "freq": 16})

# ============================================================ shots: hard cuts, handheld
HM, HO = OX["mirror"], OX["hall"]
C = lambda *k: [{"t": round(a, 3), "pos": [round(v, 3) for v in p], "target": [round(v, 3) for v in q], "fov": f, "ease": e} for a, p, q, f, e in k]
o = lambda ox, v: [ox + v[0], v[1], v[2]]
yc = lambda t: climb_y(t)
ry = lambda t: rx(t)
shots = [
    {"start": 0, "focus": "dad", "require": ["noob", "bro"], "pos": [-1.7, 5.4, -10.6], "target": [0.35, 2.75, 1.2], "endPos": [-1.0, 5.1, -9.9], "endTarget": [0.3, 2.85, 1.2], "fov": 58, "light": HA["light"]},
    {"start": T_KIDS, "focus": "noob", "require": ["bro"], "pos": [0.9, 5.2, 6.4], "target": [0.0, 2.35, -1.1], "endPos": [0.5, 4.9, 6.1], "endTarget": [0.0, 2.35, -1.1], "fov": 60},
    {"start": T_MIR, "focus": "young", "pos": o(HM, [3.7, 1.3, 1.2]), "target": o(HM, [-0.95, 0.7, -8.5]), "endPos": o(HM, [3.6, 4.8, 1.1]), "endTarget": o(HM, [-0.95, 4.0, -8.5]), "fov": 54, "endFov": 47, "moveT": [T_MIR + 0.15, T_MIR + 1.95], "moveEase": "quad", "light": A_["mirror"]["light"]},
    {"start": T_DOOR, "focus": "young", "pos": o(HO, [1.2, 4.7, 5.0]), "target": o(HO, [0.1, 4.0, -14]), "endPos": o(HO, [0.35, 4.3, -3.6]), "endTarget": o(HO, [0.0, 4.0, -14]), "fov": 50, "endFov": 46, "moveT": [T_DOOR, T_CLIMB], "moveEase": "quad", "rollTo": 6, "light": A_["hall"]["light"]},
    {"start": T_CLIMB, "focus": "young", "camKeys": C(*[(T_CLIMB + a, [CX + 9.0 - 0.4 * a, yc(a) * 0.8 + 5.6 - 0.2 * a, 3.4 - 0.1 * a], [CX - 0.3, yc(a) * 0.8 + 3.5, 0.75], 56, "linear") for a in [0.1 * i for i in range(28)]]), "light": A_["climb"]["light"]},
    {"start": T_SWEAT, "focus": "young", "require": STUD, "pos": o(PX, [1.5, 6.6, 12.2]), "target": o(PX, [0.2, 3.9, 0]), "endPos": o(PX, [1.2, 6.4, 11.6]), "endTarget": o(PX, [0.2, 4.0, 0]), "fov": 46, "light": A_["path"]["light"]},
    {"start": T_RIVER, "focus": "young", "require": ["rower", *STUD], "camKeys": C(*[(T_RIVER + a, [ry(a) + 5.7 - 0.3 * a, 8.4, 14.0 - 0.2 * a], [ry(a) + 0.4, 4.3, 0], 54, "linear") for a in (0, 3.2)]), "light": A_["river"]["light"]},
    {"start": T_GLIDE, "focus": "young", "camKeys": C(*[(T_GLIDE + a, [GX + 6.4 - 1.1 * a, 1.0 + 0.7 * a, GZ + GV * a + 13.6], [GX - 0.1, 3.4, GZ + GV * a + 0.8], 58, "linear") for a in (0, 2.8)]), "light": A_["sky"]["light"]},
    {"start": T_GATE, "focus": "young", "require": STUD, "camKeys": C((T_GATE, [QX + 1.2, 4.9, 15.6], [QX + 0.2, 7.0, -5], 58, "quad"), (tg(0.85), [QX + 1.4, 4.85, 15.3], [QX + 0.4, 6.9, -5], 58, "linear"),
        (tg(2.0), [QX + 9.4, 4.9, 12.6], [QX + 9.0, 3.7, -0.6], 52, "quad"), (tg(3.05), [QX + 7.0, 4.9, 12.4], [QX + 6.6, 3.7, -0.6], 52, "quad"), (tg(4.25), [XS + 1.5, 4.3, 10.6], [XS + 0.1, 3.3, -0.4], 50, "quad"),
        (T_STOP + 0.35, [XS + 1.5, 4.3, 10.6], [XS + 0.1, 3.3, -0.4], 50, "quad"), (DUR, [XS + 1.5, 3.9, 8.3], [XS + 0.2, 3.1, -0.3], 48, "quad")), "light": {**A_["gate"]["light"], "exposure": 0.93}},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.62, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]
glares = [{"at": [HO, 4.2, -15.5], "color": "#FFF7E4", "keys": [{"t": T_OPEN, "a": 0, "r": 260}, {"t": T_OPEN + 0.35, "a": 0.40, "r": 620}, {"t": T_OPEN + 1.1, "a": 0.85, "r": 1050, "haze": 0.08}, {"t": T_CLIMB, "a": 1.0, "r": 1750, "haze": 0.34}]}]
ML, HL = A_["mirror"]["lights"], A_["hall"]["lights"]; OUT = {"t": T_CLIMB, "intensity": 0, "cut": True}
lights = [{**HA["lights"][0], "keys": [{"t": -1, "intensity": 0.9}, {"t": T_MIR, "intensity": 0.75, "pos": ML["lamp"], "color": "#FFB867", "range": 12, "cut": True}, {"t": T_DOOR, "intensity": 0.95, "pos": HL["lamp"], "color": "#FFB45E", "range": 13, "cut": True}, OUT]},
          {**HA["lights"][1], "keys": [{"t": -1, "intensity": 0.5}, {"t": T_MIR, "intensity": 0.8, "pos": ML["window"], "color": "#FFDDA8", "range": 15, "cut": True}, {"t": T_DOOR, "intensity": 0.0, "pos": HL["door"], "color": "#FFF3D8", "range": 24, "cut": True},
                                          {"t": T_OPEN, "intensity": 0.0, "pos": HL["door"], "color": "#FFF3D8", "range": 24}, {"t": T_OPEN + 1.0, "intensity": 2.6, "pos": HL["door"], "color": "#FFF3D8", "range": 24}, OUT]},
          {**HA["lights"][2], "keys": [{"t": -1, "intensity": 0.5}, {"t": T_MIR, "intensity": 0, "cut": True}]}]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0.05, "propSpecular": 0.03,
    "title": "how dad went to school\nback then:", "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "emotes": emotes, "shakes": shakes, "glares": glares,
    "environment": {"sky": ["#5FAEEA", "#DDF0FB"], "ground": "#8FBF66", "groundY": -0.9},
    "lightingOverrides": {**HA["light"], "fog": [120, 560], "shadowDarkness": 0.28, "vignette": 1.4, "bloom": {"threshold": 0.88, "weight": 0.25, "kernel": 64}, "glow": 0.5, "grade": {"globalSaturation": 6, "shadowsHue": 25, "shadowsDensity": 8, "highlightsHue": 38, "highlightsDensity": 8}},
    "lights": lights, "props": PROPS,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
from sound import mix  # noqa: E402
mix({"KIDS": T_KIDS, "MIR": T_MIR, "DOOR": T_DOOR, "CLIMB": T_CLIMB, "SWEAT": T_SWEAT, "RIVER": T_RIVER, "GLIDE": T_GLIDE, "GATE": T_GATE, "DUR": DUR, "OPEN": T_OPEN, "STOP": T_STOP, "STEP": STEP})
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {DUR:.2f}s | {len(PROPS)} props")
if bad:
    sys.exit(1)
