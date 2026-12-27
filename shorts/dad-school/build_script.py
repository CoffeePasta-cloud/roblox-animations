"""Dad's way to school: dad on the couch tells the kids how he got to school back then. The user's song, no sound effects, golden light; everyone always goes from right to left; cuts on the song's bars.

   0.0  living room, now: dad tells his story, noob and little brother on the carpet hugging their knees     2.5  the kids' faces
   4.4  (flashback, zooming in) back then, no beard: he does up his top button, close on the mirror, from his shoes up to his face
   7.3  the dark hall: he opens the front door, blinding light, the picture goes white
On the way, every shot is ~2.9 s of very slow motion, the camera slowly circling dad, the sun flaring in the lens:
  11.1  (out of the white) climbing, seen from his left      14.0  running from a big boulder      16.8  rowing like mad upstream on a raft, a shark's fin beside him      19.7  gliding
  22.6  the school, real time, his clothes dusty: he runs up and slides to a stop on his right leg, front to the camera, dust flying; the others walk in      25.4  out of breath, one hand on the wall, a leaf and a twig in his hair

Run (from the repo root):
  .venv/bin/python shorts/dad-school/build_script.py && scripts/render-parallel.sh shorts/dad-school
Needs the models of tools/make_adventure_props.py."""
import hashlib
import json
import math
import os
import random
import subprocess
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
T_KIDS, T_MIR, T_DOOR, T_CLIMB, T_RUN, T_RIVER, T_GLIDE, T_GATE, T_PANT = 2.51, 4.41, 7.29, 11.10, 13.96, 16.83, 19.69, 22.55, 25.43     # bars of the song (every 0.954 s from 1.56)
DUR = 29.23
T_OPEN = T_DOOR + 1.45                                            # the front door starts to swing
T_SLIDE, T_STOP = T_GATE + 0.88, T_GATE + 1.62                    # dad at the gate: heels down, standing
CUTS = [0, T_KIDS, T_MIR, T_DOOR, T_CLIMB, T_RUN, T_RIVER, T_GLIDE, T_GATE, DUR]
FLASH = 1.1                                                       # length of the flashback dissolve, centred on T_MIR

# ============================================================ the school's sign
def sign():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1260, 190), "#2F5D7C"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "PatrickHand.ttf"), 168)
    w = d.textbbox((0, 0), "S C H O O L", font=f); d.text(((1260 - w[2] - w[0]) / 2, 95 - (w[3] + w[1]) / 2), "S C H O O L", font=f, fill="#FFF3D6", stroke_width=5, stroke_fill="#FFF3D6"); im.rotate(90, expand=True).save(os.path.join(HERE, "sign.png"))


sign()
# ============================================================ sets, each shown only during its own shots
OX = {"home": 0, "mirror": 700, "hall": 1000, "climb": 1600, "trail": 2300, "river": 3000, "sky": 3700, "gate": 4400}
home, HA = living_room(0.0)
home = [p for p in home if not (abs(p["pos"][0] + 1.6) < 2.6 and -0.2 < p["pos"][2] < 2.6 and 0.4 < p["pos"][1] < 2.4 and p["size"][0] < 5)]   # no coffee table: the kids sit there
def toy(size, pos, color, **kw): home.append({"size": size, "pos": pos, "color": color, **kw})
for x, y, z, c, r in ((-3.9, 0.45, 0.9, "#D9473B", 0.3), (-4.9, 0.45, 0.5, "#F2B93B", -0.2), (-4.4, 1.12, 0.75, "#4CAF6A", 0.6), (-4.1, 0.45, 2.1, "#8E5CC2", 0.9)):
    toy([0.66, 0.66, 0.66], [x, y, z], c, rotY=r)
deg = lambda u: 2.0 * (2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2)
DOOR_KEYS = [{"t": round(T_OPEN + 1.25 * i / 20, 3), "rotY": round(deg(i / 20), 4), "ease": "linear"} for i in range(21)]
SETS = {"home": (home, HA), "mirror": mirror_room(OX["mirror"]), "hall": front_hall(OX["hall"], DOOR_KEYS), "climb": trip.climb(OX["climb"]), "trail": trip.trail(OX["trail"]), "river": trip.river(OX["river"]),
        "sky": trip.sky(OX["sky"]), "gate": trip.school_gate(OX["gate"])}
WHEN = {"home": (0, 2), "mirror": (2, 3), "hall": (3, 4), "climb": (4, 5), "trail": (5, 6), "river": (6, 7), "sky": (7, 8), "gate": (8, 9)}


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
bag = lambda c="", **kw: {"file": f"/assets/props/daily/backpack{c}.glb", "joint": "root", "at": [0, 0, 0], **kw}      # the backpack of the daily-life short (red), and other colours of it
LEAF = {"file": "/assets/accessories/adv_hair_leaf.glb", "joint": "neck", "at": [0, 0, 0], "show": [T_GATE, 999]}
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
    "young": {"outfit": "maleStudent", "face": "young_neutral", "colors": cast.skin(), "accessories": ["dadHair", "dadGlasses", bag(show=[T_DOOR, 999]), GLIDER, OAR, LEAF], "position": OFF(0), "rotationY": 0, "bob": False},
    "s1": {**student([{"preset": "coolHair", "color": "#6B4226"}], "_green", "happy"), "position": OFF(2), "gait": {"off": 0.0, "arm": 1.35, "bob": 0.09, "lean": 0.05}},
    "s2": {**student(["blondeHair"], "", "joy", girl=True), "position": OFF(3), "gait": {"off": 1.9, "arm": 0.75, "twist": 2.2, "sway": 0.035}},
    "s3": {**student(["shortHair"], "_blue", "neutral", "#EAB892"), "position": OFF(4), "gait": {"off": 3.7, "arm": 0.5, "wide": 0.10, "lean": -0.04}},
    "s4": {**student(["longHair"], "_yellow", "happy", "#EAB892", girl=True), "position": OFF(5), "gait": {"off": 5.0, "arm": 1.0, "wide": 0.05, "bob": 0.06, "sway": 0.02}},
}
STUD = ["s1", "s2", "s3", "s4"]
SLOW = 0.21                                                      # on the way everything, the people in the background too, moves this many times real speed
for c in STUD:
    chars[c]["gait"]["slow"] = SLOW; chars[c]["gait"]["slowUntil"] = T_GATE - 0.01
chars["late"] = {**chars["young"], "outfit": "maleStudentDusty", "accessories": ["dadHair", "dadGlasses", bag("_dusty"), LEAF], "position": OFF(7)}      # dad as he gets there: dusty
moves, A = [], []
PUFFS, _q = [], random.Random(8)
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
ct = lambda t: 0.30 + SLOW * t                                    # one slow reach
step("young", T_CLIMB - E, [CX, climb_y(ct(0)), CZ_(climb_y(ct(0)))], PI)
for i in range(1, int((T_RUN - T_CLIMB) / 0.04)):
    y = climb_y(ct(0.04 * i)); move("young", T_CLIMB + 0.04 * i, [CX, y, CZ_(y)], PI)
act("young", T_CLIMB - E, T_RUN, dense(0, T_RUN - T_CLIMB, lambda t: climb_pose(ct(t)), 0.04), breathe=0)
face("young", "young_nervous", T_CLIMB - E, T_RUN)

# ---------- the others: each with a pace, a rhythm and a way of holding the arms, all of them watching dad
EYE = 4.6
def look(c, t0, t1, pos, yaw, target, seed, delay=0.0, limit=1.12, end=None):
    """Turn the head (and the chest a little) toward a point that moves: pos(t), yaw(t), target(t) in seconds since t0."""
    def f(t):
        p, q, w = pos(t), target(t), yaw(t); a = (math.atan2(q[0] - p[0], q[2] - p[2]) - w + PI) % (2 * PI) - PI
        if abs(a) > 2.4:
            a = 2.4                                                  # (behind them: over the left shoulder, the camera's side)
        k = min(1, max(0, (t - delay) / 1.4)); k = k * k * (3 - 2 * k); h = math.hypot(q[0] - p[0], q[2] - p[2]); tw = max(-0.28, min(0.28, 0.30 * a)); y = max(-limit, min(limit, a - tw))
        return {"headYaw": k * y + 0.05 * S(t * 0.4 + seed), "twist": k * tw + 0.04 * S(t * 0.65 + 2 * seed), "headPitch": max(-0.62, min(0.4, -k * math.atan2(q[1] - p[1], h))) + 0.03 * S(t * 0.57 + 3 * seed), "headRoll": 0.05 * S(t * 0.3 + 1.7 * seed)}
    act(c, t0 - E, t1, dense(0, t1 - t0, f, 0.08), only=["headYaw", "headPitch", "headRoll", "twist"], breathe=0)


ARMS = {"back": lambda t, s: {"lArmP": -0.55 + 0.03 * S(t * 3 + s), "rArmP": -0.55 + 0.03 * S(t * 3 + s), "lArmR": -0.12, "rArmR": -0.12},
        "wave": lambda t, s: {"lArmP": 2.75, "lArmR": 0.18 + 0.34 * S(t * 8.4 + s)},
        "point": lambda t, s: {"lArmP": 0.35 + 0.06 * S(t * 5 + s), "lArmR": 1.42 + 0.05 * S(t * 7)},
        "head": lambda t, s: {"lArmP": 2.78, "rArmP": 2.78, "lArmR": 0.42 + 0.03 * S(t * 2 + s), "rArmR": 0.42 + 0.03 * S(t * 2 + s), "lArmZ": -0.1, "rArmZ": -0.1},
        "hip": lambda t, s: {"rArmP": 0.10, "rArmR": 0.42 + 0.03 * S(t * 2 + s)},
        "shade": lambda t, s: {"lArmP": 2.35 + 0.03 * S(t * 2 + s), "lArmR": -0.42, "lArmX": -0.15, "lArmZ": 0.25},
        "mouth": lambda t, s: {"rArmP": 2.30 + 0.04 * S(t * 15), "rArmR": -0.55, "rArmX": 0.20, "rArmZ": 0.2}}
def arms(c, t0, t1, how, seed=0.0, fade=0.25, sp=SLOW):
    k = [dict(zip(("t", "ease"), (round(0.06 * i, 3), "linear")), **{a: round(b, 4) for a, b in ARMS[how](sp * 0.06 * i, seed).items()}) for i in range(int((t1 - t0) / 0.06) + 2)]
    act(c, t0 - E, t1, k, fade=fade, only=[a for a in k[0] if a not in ("t", "ease")], breathe=0)


def stroll(t0, t1, x0, y, who, target):
    """Along the path from right to left. who: [(name, start offset, z, speed, arms or None, look delay)]"""
    for n, (c, dx, z, v, how, dl) in enumerate(who):
        p = lambda t, dx=dx, z=z, v=v: (x0 + dx - v * t, y + EYE, z)
        step(c, t0 - E, [x0 + dx, y, z], -PI / 2); move(c, t1 - 2 * E, [x0 + dx - v * (t1 - t0), y, z], -PI / 2)
        look(c, t0, t1, p, lambda t: -PI / 2, target, 1.7 * n, dl)
        if how:
            arms(c, t0 + (0 if how in ("back", "head", "shade", "point") else 0.5), t1, how, n, 0.01 if how in ("back", "head", "shade", "point") else 0.25)


# ---------- running down the trail from a boulder: long strides in the air, looking back at it
def sprint(t, rate=0.36, ph=0.0, lean=0.24):
    """A flat-out run in slow motion; the body flies between the steps."""
    p = 2 * PI * (rate * t + ph); s, c = S(p), math.cos(p); ln = lean + 0.03 * math.cos(2 * p); up = 0.34 * abs(s) ** 1.5
    return {"lean": ln, "rootY": math.cos(ln) - 1 + up, "lLegP": ln + 0.98 * s, "rLegP": ln - 0.98 * s, "lLegY": 0.35 * max(0, c) ** 2, "rLegY": 0.35 * max(0, -c) ** 2, "lArmP": 0.35 - 1.25 * s, "rArmP": 0.35 + 1.25 * s, "lArmR": 0.22, "rArmR": 0.22, "twist": 0.16 * s, "headRoll": 0.05 * c, "headPitch": -0.10}
def puff(t0, t1, d=0.62, c="young"):                                         # breathing hard, mouth open and shut
    t, i = t0, 0
    while t < t1 - 0.01:
        face(c, "young_talk" if i % 2 else "young_ooh", t, min(t1, t + d)); t += d; i += 1
BX, BV, BR, SLOPE = OX["trail"] + 3.0, 3.1, 5.4, math.atan(0.20)
gy = lambda x: 0.20 * (x - OX["trail"])
bx = lambda t: BX - BV * t
for i in range(int((T_RIVER - T_RUN) / 0.05) + 1):
    t = 0.05 * i; (step if i == 0 else move)("young", T_RUN + t - (E if i == 0 else 0), [bx(t), gy(bx(t)) + 0.06, 1.2], -PI / 2)
def flee(t):
    q = min(1, max(0, (t - 1.45) / 0.95)); q = q * q * (3 - 2 * q); o_ = sprint(t, 0.36, 0.06, 0.16); return {**o_, "headYaw": 1.12 * (1 - q) + 0.15 * q, "twist": o_["twist"] + 0.20 * (1 - q), "headPitch": -0.16 * (1 - q) - 0.02 * q}
act("young", T_RUN - E, T_RIVER, dense(0, T_RIVER - T_RUN, flee, 0.04), breathe=0)
face("young", "young_scared", T_RUN - E, T_RIVER)
rol = lambda t: BX + 10.2 - (BV + 0.75) * t                       # it gains on him
PROPS.append({"size": [2 * BR] * 3, "pos": [rol(0), 0, 0], "id": "boulder", "model": trip.M("boulder"), "scale": BR, "noContact": True, "show": [T_RUN - 0.001, T_RIVER - 0.001],
              "keys": [{"t": round(T_RUN + 0.06 * i, 3), "pos": [round(rol(0.06 * i), 3), round(gy(rol(0.06 * i)) + BR / math.cos(SLOPE) - 0.12, 3), -0.6], "rotY": 0, "rotX": 0, "rotZ": round((BV + 0.75) * 0.06 * i / BR, 4), "ease": "linear"} for i in range(int((T_RIVER - T_RUN) / 0.06) + 2)]})

for i in range(190):                                              # it grinds up dust where it meets the ground, rolling ahead of it and round its sides
    t = -1.9 + (T_RIVER - T_RUN + 1.9) * i / 189; x = rol(t) + _q.uniform(-4.2, 1.5); z = -0.6 + _q.uniform(-4.5, 5.0)
    PUFFS.append({"t": round(T_RUN + t, 3), "life": round(_q.uniform(1.8, 3.4), 2), "s": 0.45, "pos": [round(x, 3), round(gy(x) + 0.45 + _q.uniform(0, .5), 3), round(z, 3)], "vel": [round(_q.uniform(-6.0, -2.0), 3), round(_q.uniform(0.6, 4.2), 3), round(_q.uniform(0, 1.4) * (1 if z > -0.6 else -1), 3)], "r": [round(_q.uniform(.5, .9), 3), round(_q.uniform(1.4, 2.6), 3)], "a": round(_q.uniform(.40, .70), 2), "rot": round(_q.uniform(0, 6.28), 2), "color": _q.choice(["#C9A97C", "#BC9A6C", "#D6B98F"])})

# ---------- the raft: alone, upstream, digging in with the oar; a fin keeps him company
RX, RV = OX["river"] + 5.0, 2.4
rx = lambda t: RX - RV * t
rock_ = lambda t: (0.34 + 0.09 * S(t * 2.1), 0.030 * S(t * 1.7 + 1), -0.105 + 0.030 * S(t * 2.4))     # the bow rides high     # height, roll about x, pitch about z
def deck(t, lx, lz):
    y, a, b = rock_(t); return [rx(t) + lx, y + 0.42 + lx * S(b) - lz * S(a), lz]
n = int((T_GLIDE - T_RIVER) / 0.06) + 2
PROPS.append({"size": [9, 0.8, 5.6], "pos": [RX, 0.14, 0], "id": "raft", "model": trip.M("raft"), "noContact": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001], "rotY": PI,
              "keys": [{"t": round(T_RIVER + 0.06 * i, 3), "pos": [round(rx(0.06 * i), 3), round(rock_(0.06 * i)[0], 4), 0], "rotX": round(-rock_(0.06 * i)[1], 4), "rotZ": round(-rock_(0.06 * i)[2], 4), "rotY": PI, "ease": "linear"} for i in range(n)]})
FX = -0.4                                                        # the fin: a straight line beside the raft, a little slower than it, never turning
PROPS.append({"size": [3, 2.6, 0.6], "pos": [RX + FX, -0.5, 5.0], "id": "fin", "model": trip.M("fin"), "noContact": True, "show": [T_RIVER - 0.001, T_GLIDE - 0.001], "rotY": PI,
              "keys": [{"t": round(T_RIVER + t, 3), "pos": [round(RX + FX - (RV - 0.45) * t, 3), -0.5, 5.0], "rotY": PI, "ease": "linear"} for t in (0, T_GLIDE - T_RIVER + 0.05)]})
DX, DZ = -0.9, 0.35
step("young", T_RIVER - E, deck(0, DX, DZ), -PI / 2)
for i in range(1, n - 1):
    move("young", min(T_RIVER + 0.06 * i, T_GLIDE - 2 * E), deck(0.06 * i, DX, DZ), -PI / 2)
def row(t):                                                      # he rows like mad, low over the oar, while the world crawls
    p = 2 * PI * (t / 0.62 + 0.12); s, c = S(p), math.cos(p); ln = 0.26 + 0.20 * s
    return {**ROW, "lArmP": ROW["lArmP"] + 0.42 * s, "rArmP": ROW["rArmP"] + 0.38 * s, "lArmR": ROW["lArmR"] - 0.10 * max(0, c), "lean": ln, "rootY": math.cos(ln) - 1, "twist": -0.14 * s, "headPitch": -0.20 - 0.14 * s, "headYaw": 0.34 + 0.10 * S(t), "lLegP": ln + 0.30, "rLegP": ln - 0.28, "lLegR": 0.06, "rLegR": 0.06, "lArmY": 0.22 * max(0, c)}
act("young", T_RIVER - E, T_GLIDE, dense(0, T_GLIDE - T_RIVER, row), breathe=0)
face("young", "young_scared", T_RIVER - E, T_GLIDE)
stroll(T_RIVER, T_GLIDE, RX, 1.02, [("s1", -4.6, -16.6, 0.44, "shade", -1.4), ("s2", 4.4, -16.7, 0.46, None, -1.4), ("s4", 10.6, -18.1, 0.52, "point", -1.4), ("s3", 0.0, -18.2, 0.48, None, -1.4)], lambda t: (rx(t) + DX, 4.8, 0.35))

# ---------- gliding
GX, GV, GYAW = OX["sky"] + 9, 4.2, -PI / 2 + 0.16
gp = lambda t: [GX - GV * t, 0.45 * S(t * 0.8), 0.6 * S(t * 0.6)]
step("young", T_GLIDE - E, gp(0), GYAW)
for i in range(1, int((T_GATE - T_GLIDE) / 0.05)):
    move("young", T_GLIDE + 0.05 * i, gp(0.05 * i), GYAW)
act("young", T_GLIDE - E, T_GATE, dense(0, T_GATE - T_GLIDE, lambda t: {"lean": G_LEAN + 0.04 * S(t * 0.8), "tilt": 0.12 * S(t * 0.75 + 0.4), "lArmP": G_P, "rArmP": G_P, "lArmR": G_R, "rArmR": G_R, "headPitch": -0.80 + 0.05 * S(t * 0.9), "headRoll": -0.09 * S(t * 0.75 + 0.4), "headYaw": 0.20,
    "lLegP": -0.22 + 0.18 * S(t * 1.9), "rLegP": -0.22 - 0.18 * S(t * 1.9), "lLegR": 0.08, "rLegR": 0.08}), breathe=0)
face("young", "young_laugh", T_GLIDE - E, T_GATE)

step("young", T_GATE, OFF(0), 0)
# ---------- the school, in real time: he runs up, turns his front to the camera, slides to a stop on his right leg, one hand on the wall; the others just walk in
QX = OX["gate"]; tg = lambda t: round(T_GATE + t, 3)
XS, ZS, ZRUN = QX + 9.50, -2.0, -0.7                              # dad ends up beside the right wing wall, facing the street
RVEL, ts, te = 12.0, T_SLIDE - T_GATE, T_STOP - T_GATE; SLD = RVEL * (te - ts) / 2.2
def dadx(t):                                                      # (since T_GATE) a steady run, then a slide that dies away
    if t < ts:
        return XS + SLD + RVEL * (ts - t)
    u = min(1, (t - ts) / (te - ts)); return XS + SLD * (1 - u) ** 2.2
KIDS = [("s1", -1.6, -10.5, 2.35, "head"), ("s2", 0.8, -6.0, 2.2, None), ("s3", -0.9, -1.4, 2.4, "back"), ("s4", 4.6, 1.1, 2.45, None)]
for n_, (c, x0, z0, v, how) in enumerate(KIDS):                   # one after the other through the gate and up to the school, no stopping, no looking back
    P_ = [(x0, z0), (x0, z0 - 40)] if z0 < 0 else [(x0 + 0.0, z0), (1.6, z0), (0.6, z0 - 1.0), (0.6, z0 - 40)]; L_ = [math.dist(a, b) for a, b in zip(P_, P_[1:])]; T1 = DUR + 0.3 - T_GATE
    def at(d):
        for (a, b), l in zip(zip(P_, P_[1:]), L_):
            if d <= l:
                return a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l
            d -= l
    def head(d):                                                  # which way he goes, the corner rounded off
        a, b = at(max(0, d - 0.5)), at(d + 0.5); return math.atan2(b[0] - a[0], b[1] - a[1])
    for i in range(int(T1 / 0.1) + 1):
        d = v * 0.1 * i; x, z = at(d); w = head(d); w = w - 2 * PI if w > 0.01 else w; (step if i == 0 else move)(c, T_GATE + 0.1 * i - (E if i == 0 else 0), [QX + x, 0.335, z], round(w, 4))
    act(c, T_GATE - E, DUR + 0.5, dense(0, T1, lambda t, n=n_: {"headYaw": 0.10 * S(t * 1.1 + 2 * n), "headPitch": 0.02 + 0.04 * S(t * 1.5 + n), "headRoll": 0.05 * S(t * 1.0 + 3 * n)}, 0.1), only=["headYaw", "headPitch", "headRoll"], breathe=0)
    if how:
        arms(c, T_GATE, DUR + 0.5, how, n_, 0.01, 1.0)
def turned(t):                                                    # 0 running, 1 his front to the camera: he swings round as the heels go down
    u = min(1, max(0, (t - ts + 0.12) / 0.32)); return u * u * (3 - 2 * u)
def dadz(t):
    u = min(1, max(0, (t - ts) / (te - ts))); return ZRUN + (ZS - ZRUN) * (1 - (1 - u) ** 2.2)
for i in range(int((T_STOP - T_GATE) / 0.04) + 1):
    t = 0.04 * i; (step if i == 0 else move)("late", T_GATE + t - (E if i == 0 else 0), [dadx(t), 0.335, dadz(t)], round(-PI / 2 * (1 - turned(t)), 4))
move("late", T_STOP, [XS, 0.335, ZS], 0)
BRE = 0.75                                                       # breaths a second: slow and heavy
def wall(t):                                                      # front to the camera: right hand out on the wall beside him, the left one dangling, head hanging; the chest, head and arms heave, the legs stand still (d: the breath's lean, taken out of the hips again)
    q = min(1, max(0, (t + 0.05) / 0.55)); q = q * q * (3 - 2 * q); br = S(t * 2 * PI * BRE); d = 0.085 * br * q; l0 = 0.34 * q; ln = l0 + d; sw = 0.10 * S(t * 1.3)
    return {"lean": ln, "tilt": 0, "rootY": math.cos(l0) - 1, "lLegP": ln - 0.05, "rLegP": ln + 0.05, "lLegR": 0.10, "rLegR": 0.14, "lLegY": 1 - math.cos(d), "rLegY": 1 - math.cos(d), "lLegZ": S(d), "rLegZ": S(d), "rArmP": 0.10, "rArmR": 1.50 + 0.02 * br, "rArmX": 0.42, "lArmP": ln + 0.10 + sw * q, "lArmR": 0.08 + 0.03 * S(t * 1.2), "headPitch": 0.52 * q + 0.12 * br * q, "headRoll": 0.05 * S(t * 0.9) * q, "headYaw": 0, "twist": 0}
def brake(t):                                                     # his right leg shot out along the slide, heel dug in, the body thrown back over the left one, arms out
    j = S(t * 24) * math.exp(-4 * t); return {"lean": 0.12, "tilt": TILT + 0.02 * j, "rootY": -0.42, "rLegR": 0.46, "lLegR": 0.10, "rLegP": 0.10, "lLegP": 0.05, "rLegY": 0, "lLegY": 0.53, "rArmP": 0.35, "rArmR": 1.15 + 0.03 * j, "rArmX": 0.30, "lArmP": 0.20, "lArmR": 1.25, "twist": 0, "headPitch": 0.12, "headRoll": 0.02 * j, "headYaw": -0.35}
TILT = -0.20
def arrive(t):
    a, b = sprint(t, 1.75, 0.10), brake(t - ts); u = min(1, max(0, (t - ts + 0.10) / 0.22)); u = u * u * (3 - 2 * u); o_ = {k: a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * u for k in {*a, *b}}
    c = wall(t - te - 0.05); w = min(1, max(0, (t - te + 0.12) / 0.42)); w = w * w * (3 - 2 * w); r = {k: o_.get(k, 0) + (c.get(k, 0) - o_.get(k, 0)) * w for k in {*o_, *c}}
    v = min(1, max(0, (t - te + 0.38) / 0.38)); v = v * v * (3 - 2 * v)                       # the legs are in their last place when the slide ends and never move again
    if v > 0:
        d = c["lLegZ"] * w; lb = r["lean"] - d; to = {"tilt": 0, "rootY": math.cos(lb) - 1, "lLegP": r["lean"] - 0.07, "rLegP": r["lean"] - 0.02, "lLegR": 0.10, "rLegR": 0.14, "lLegY": 1 - math.cos(d), "rLegY": 1 - math.cos(d), "lLegZ": S(d), "rLegZ": S(d)}
        r.update({k: o_.get(k, 0) + (x - o_.get(k, 0)) * v for k, x in to.items()}); r["_lb"] = lb
    return r
def pose_(t): r = arrive(t); r.pop("_lb", None); return r
for i in range(1, 26):                                            # as he bends down his hips stay over his feet: the whole of him comes forward by what the lean takes back
    t = te + 0.04 * i; move("late", T_GATE + t, [XS, 0.335, round(ZS + S(arrive(t)["_lb"]) - S(0.12), 4)], 0)
act("late", T_GATE - E, DUR + 0.5, dense(0, DUR + 0.5 - T_GATE, pose_, 0.04), breathe=0)
face("late", "young_scared", T_GATE - E, T_STOP - 0.1); puff(T_STOP - 0.1, DUR + 0.3, 0.5 / BRE, "late")

# dust kicked up by his right heel along the whole slide, hanging in the air afterwards
for i in range(44):
    u = (i / 43) ** 1.25; t = ts - 0.04 + (te - ts + 0.05) * u; pw = 1 - 0.65 * u; foot = 0.4 + 1.9 * turned(t); r1 = _q.uniform(0.75, 1.45) * (0.6 + 0.4 * pw)
    PUFFS.append({"t": tg(t), "life": round(_q.uniform(1.4, 2.7), 2), "pos": [round(dadx(t) - foot + _q.uniform(-.3, .3), 3), round(0.55 + _q.uniform(0, .2), 3), round(dadz(t) + _q.uniform(-.9, .35), 3)], "vel": [round(_q.uniform(-3.0, 1.6) * pw, 3), round(_q.uniform(0.5, 1.9) * pw, 3), round(_q.uniform(-.8, .5), 3)], "r": [round(_q.uniform(.22, .4), 3), round(r1, 3)], "a": round(_q.uniform(.30, .56), 2), "rot": round(_q.uniform(0, 6.28), 2), "color": _q.choice(["#C9AC82", "#BFA077", "#D3BA94"])})

# ============================================================ shots: hard cuts, handheld
HM, HO = OX["mirror"], OX["hall"]
C = lambda *k: [{"t": round(a, 3), "pos": [round(v, 3) for v in p], "target": [round(v, 3) for v in q], "fov": f, "ease": e} for a, p, q, f, e in k]
o = lambda ox, v: [ox + v[0], v[1], v[2]]
def orbit(t0, t1, mid, R, h, az, aim, fov):
    """Slowly round dad: mid(t) his place, R/h/az/fov (from, to) distance, height over his feet and angle (0 = +z side, minus = his front as he goes left), aim: the point looked at, from his feet."""
    n_ = int(math.ceil((t1 - t0) / 0.1)); l = lambda p, u: p[0] + (p[1] - p[0]) * u; K = []
    for i in range(n_ + 1):
        t, u = 0.1 * i, i / n_; m = mid(t); a = l(az, u); K.append((t0 + t, [m[0] + l(R, u) * S(a), m[1] + l(h, u), m[2] + l(R, u) * math.cos(a)], [m[k] + aim[k] for k in range(3)], l(fov, u), "linear"))
    return C(*K)
CINE = {"contrast": 1.34, "vignette": 2.6, "fill": 0.55, "rim": 1.5}
past = {"memory": {"sepia": 0.04, "glow": 0.15, "haze": 0.05, "grain": 0, "dust": 0}}      # a soft glow on everything that is long ago
HOME = {**HA["light"], "key": 0.80, "keyColor": "#FFC890", "ambient": 0.36, "ambientSky": "#E8D2BC", "fill": 0.26, "rim": 0.45, "rimColor": "#FFC68C", "rimDir": [0.35, -0.30, -1.0], "exposure": 0.95, "contrast": 1.3, "vignette": 2.4}
MIRL = {**A_["mirror"]["light"], "key": 2.7, "keyColor": "#FFC583", "ambient": 0.42, "fill": 0.36, "rim": 0.9, "rimColor": "#FFD9A2", "exposure": 1.0, "contrast": 1.3, "vignette": 2.2}
HALL = {**A_["hall"]["light"], "ambient": 0.17, "rim": 0.25, "vignette": 2.6, "contrast": 1.3}
GATE = {**A_["gate"]["light"], "key": 2.0, "ambient": 0.46, "exposure": 1.0}
SLO = {"handheld": 0.35, "dof": {"fStop": 2.2, "focalLength": 70}, **past}
shots = [
    {"start": 0, "focus": "dad", "require": ["noob", "bro"], "pos": [-1.7, 5.4, -10.6], "target": [0.35, 2.75, 1.2], "endPos": [-1.0, 5.0, -9.4], "endTarget": [0.3, 2.85, 1.2], "fov": 57, "light": HOME, "dof": {"fStop": 2.8, "focalLength": 60}},
    {"start": T_KIDS, "focus": "noob", "require": ["bro"], "pos": [0.9, 5.2, 6.4], "target": [0.0, 2.35, -1.1], "endPos": [0.4, 4.7, 5.6], "endTarget": [0.0, 2.4, -1.1], "fov": 58, "light": {**HOME, "rimDir": [-0.35, -0.25, 1.0], "key": 0.65}, "dof": {"fStop": 2.8, "focalLength": 60}},
    {"start": T_MIR, "focus": "young", "in": "memory", "inLen": FLASH, "memZoom": 1.6, "ripple": 20, "pos": o(HM, [2.9, 1.9, 0.2]), "target": o(HM, [-0.95, 1.0, -8.5]), "endPos": o(HM, [2.7, 4.6, -0.1]), "endTarget": o(HM, [-0.95, 4.15, -8.5]), "fov": 33, "endFov": 24, "moveT": [T_MIR + 0.25, T_MIR + 2.1], "moveEase": "quad", "light": MIRL, **past},
    {"start": T_DOOR, "focus": "young", "pos": o(HO, [-2.3, 4.7, 4.6]), "target": o(HO, [0.9, 4.0, -14]), "endPos": o(HO, [-1.3, 4.3, -3.8]), "endTarget": o(HO, [0.1, 4.0, -14]), "fov": 52, "endFov": 46, "moveT": [T_DOOR, T_CLIMB], "moveEase": "quad", "rollTo": 6, "light": HALL, **past},
    {"start": T_CLIMB, "focus": "young", "in": "white", "whiteLen": [0.55, 1.0], "camKeys": orbit(T_CLIMB, T_RUN, lambda t: (CX, climb_y(ct(t)), 1.2), (10.4, 9.4), (1.6, 2.6), (-1.32, -1.15), (0.2, 3.7, -0.2), (52, 50)), "light": {**A_["climb"]["light"], **CINE}, **SLO},
    {"start": T_RUN, "focus": "young", "camKeys": orbit(T_RUN, T_RIVER, lambda t: (bx(t), gy(bx(t)), 1.2), (10.6, 9.8), (1.9, 2.5), (-0.98, -0.70), (2.3, 4.3, -0.6), (60, 58)), "light": {**A_["trail"]["light"], **CINE}, **SLO},
    {"start": T_RIVER, "focus": "young", "require": STUD, "camKeys": orbit(T_RIVER, T_GLIDE, lambda t: (rx(t), 0, 0), (15.0, 14.0), (3.9, 4.5), (-0.40, -0.14), (0.6, 3.6, 0), (54, 52)), "light": {**A_["river"]["light"], **CINE}, **SLO},
    {"start": T_GLIDE, "focus": "young", "camKeys": orbit(T_GLIDE, T_GATE, lambda t: (gp(t)[0], 0.5 * gp(t)[1], 0), (16.0, 14.6), (0.6, 1.6), (-0.50, -0.22), (-0.6, 4.7, 0.2), (56, 54)), "light": {**A_["sky"]["light"], **CINE}, **SLO},
    {"start": T_GATE, "focus": "late", "require": STUD, "camKeys": orbit(T_GATE, T_PANT, lambda t: (XS + 0.88 * (dadx(t) - XS), 0.335, ZS), (15.6, 14.0), (2.5, 2.9), (0.20, 0.02), (-2.0, 4.1, 0), (56, 54)), "light": {**GATE, **CINE, "fill": 0.6}, **SLO},
    {"start": T_PANT, "focus": "late", "require": STUD, "camKeys": orbit(T_PANT, DUR, lambda t: (XS, 0.335, ZS), (9.4, 8.6), (2.1, 2.4), (0.14, -0.12), (-0.9, 3.9, 0), (54, 52)), "light": {**GATE, **CINE, "fill": 0.6}, **SLO},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.62, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]
def sky_at(k, sx, sy):
    """A point far off that stands at (sx, sy) of the picture (-1..1, right and up) in the middle of shot k."""
    s = shots[k]; K = s["camKeys"][len(s["camKeys"]) // 2] if "camKeys" in s else s; p, q = K["pos"], K["target"]; f = [b - a for a, b in zip(p, q)]; m = math.hypot(*f); f = [v / m for v in f]; h = math.hypot(f[0], f[2]); r = [-f[2] / h, 0, f[0] / h]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; T = math.tan(math.radians(K["fov"] / 2)); return [p[i] + 700 * (f[i] + r[i] * T * 9 / 16 * sx + u[i] * T * sy) for i in range(3)]
def sun(t0, t1, at, a=0.62, r=640, **kw):                            # the low sun just out of (or in) the picture, with soft shafts
    return {"at": [round(v, 2) for v in at], "color": "#FFD79A", "rays": 13, "flare": 0.9, "rayA": 0.24, "rayR": 1700, "keys": [{"t": round(t0, 3), "a": a, "r": r, "haze": 0.05}, {"t": round(t1, 3), "a": a, "r": r, "haze": 0.05}], **kw}
glares = [{"at": [HO, 4.2, -15.5], "color": "#FFF3DA", "rays": 15, "rayA": 0.35, "rayR": 1900, "keys": [{"t": T_OPEN, "a": 0, "r": 260}, {"t": T_OPEN + 0.35, "a": 0.40, "r": 620}, {"t": T_OPEN + 1.1, "a": 0.85, "r": 1050, "haze": 0.08}, {"t": T_CLIMB, "a": 1.0, "r": 1750, "haze": 0.34}]},
          sun(T_CLIMB, T_RUN, sky_at(4, 0.72, 0.50), 0.5, 560), sun(T_RUN, T_RIVER, sky_at(5, -0.52, 0.56), 0.5, 560), sun(T_RIVER, T_GLIDE, sky_at(6, 0.50, 0.66), 0.5, 560), sun(T_GLIDE, T_GATE, sky_at(7, -0.55, 0.60), 0.5, 560), sun(T_GATE, T_PANT, sky_at(8, -0.62, 0.72), 0.45, 520), sun(T_PANT, DUR + 1, sky_at(9, 0.05, 0.62), 0.45, 520)]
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
    "title": "how dad went to school\nback then:", "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "glares": glares, "puffs": PUFFS, "beams": beams,
    "environment": {"sky": ["#4C86D2", "#FFDDB4"], "ground": "#8FBF66", "groundY": -0.9},
    "lightingOverrides": {**HOME, "fog": [120, 560], "shadowDarkness": 0.24, "bloom": {"threshold": 0.86, "weight": 0.28, "kernel": 64}, "glow": 0.55, "grain": 0, "dof": {"fStop": 5.6, "focalLength": 50},
                          "grade": {"globalSaturation": 14, "shadowsHue": 235, "shadowsDensity": 14, "shadowsSaturation": 4, "highlightsHue": 26, "highlightsDensity": 22}},
    "lights": lights, "props": PROPS,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "song.mp3"), "-vn", "-af", f"apad,atrim=0:{DUR},afade=t=out:st={DUR - 0.9}:d=0.9", "-ar", "48000", "-ac", "2", os.path.join(HERE, "build", "voice.wav")], check=True)   # only the song
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {DUR:.2f}s | {len(PROPS)} props")
if bad:
    sys.exit(1)
