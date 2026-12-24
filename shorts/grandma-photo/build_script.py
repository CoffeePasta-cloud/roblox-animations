"""Old photo: the kid finds a photo of a beautiful girl and asks mom who she is; mom points at granny; her younger days.

Music-led, no voice. 96 BPM: beat n is at 0.06 + 0.6255 n, cuts sit on the beats; the flashback starts on beat 8 (5.06 s, "home").
  0.0  the kid runs up to mom with the photo           5.06  the photo comes alive: young granny under the cherry tree
  1.3  the photo, his face above it: "?"               6.3   school corridor, every boy staring
  2.6  mom smiles and points                           7.6   a boy gives her a rose / 8.8 she smells it
  3.8  granny in her armchair, push in                10.1   her locker: walks up / 11.3 it rattles / 12.6 love letters burst out / 13.8 her face / 15.1 waist-deep

Run (from the repo root):
  .venv/bin/python shorts/grandma-photo/build_script.py --portrait && node scripts/render.mjs shorts/grandma-photo/portrait --still 0.5   # 1. the photo's picture
  .venv/bin/python tools/make_memory_props.py <crop of that still>                                                                     # 2. assets/props/photo.glb (see make_photo())
  .venv/bin/python shorts/grandma-photo/build_script.py && scripts/render-parallel.sh shorts/grandma-photo                              # 3. the short
`--photo` does steps 1-2 in one go."""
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
from characters import cast  # noqa: E402
from grip import grip  # noqa: E402
from sets.cherry_courtyard import courtyard  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from sets.school_hallway import hallway  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
PORTRAIT = "--portrait" in sys.argv
B = lambda n: round(0.06 + 0.6255 * n, 3)

# ============================================================ timing (beats)
T_ASK, T_MOM, T_GRAN, T_BACK = B(2), B(4), B(6), B(8)          # the photo close-up, mom, granny, flashback
T_HALL, T_ROSE, T_ROSE2 = B(10), B(12), B(14)                  # corridor, the rose, her close-up
T_LOCK, T_RATTLE, T_BURST, T_FACE, T_PILE = B(16), B(18), B(20), B(22), B(24)  # locker, rattling door, letters, her face, the pile
DUR = B(27.2)
T_OPEN = T_BURST + 0.10                                         # the door flies open just after the cut lands

# ============================================================ sets
HX, CX = 120.0, 260.0                                           # corridor and courtyard origins
home, HA = living_room(0.0)
_, SA = hallway(HX)
LK = SA["locker"]
OPEN = -2.70


def out_back(x):
    x = min(1, max(0, x)); return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


def door_angle(t):
    """The locker door: shut, rattling harder and harder, then thrown open."""
    if t < T_RATTLE + 0.15:
        return 0.0
    if t < T_OPEN:
        u = (t - T_RATTLE - 0.15) / (T_OPEN - T_RATTLE - 0.15); j = abs(math.sin((t - T_RATTLE) * 34)) * (0.5 + 0.5 * math.sin((t - T_RATTLE) * 11))
        return -(0.012 + 0.075 * u * u) * j
    return OPEN * out_back((t - T_OPEN) / 0.26)


door_keys = [{"t": round(T_RATTLE + 0.02 * i, 3), "pos": None, "rotY": round(door_angle(T_RATTLE + 0.02 * i), 4), "ease": "linear"} for i in range(int((T_OPEN + 0.5 - T_RATTLE) / 0.02))]
hall, SA = hallway(HX, open_keys=door_keys)
for p in hall:
    if p.get("id") == "ldoor":
        for k in p["keys"]:
            k["pos"] = p["pos"]
yard, YA = courtyard(CX)
PROPS = home + hall + yard

def zcheck(props):                                               # the full check, once per set and version of the set (they stand 100+ studs apart)
    h = hashlib.md5(json.dumps(props).encode()).hexdigest(); f = os.path.join(HERE, "build", f"zfight_{h}.json"); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        json.dump([(props[a_], props[b_], d) for a_, b_, d, _ in zfight_check(props)], open(f, "w"))
    return json.load(open(f))


with ProcessPoolExecutor(3) as ex:
    bad = sum(ex.map(zcheck, [[p for p in S if "model" not in p] for S in (home, hall, yard)]), [])
for a_, b_, d in bad[:12]:
    print(f"[z-fight] {a_['size']}@{a_['pos']} vs {b_['size']}@{b_['pos']} gap {d}")
print(f"[z-fight] {len(bad)} coplanar face pairs, {len(PROPS)} props")

# ============================================================ cast
SKINB = "#CC8E69"
KID = 0.80
CLASP = {"lArmR": -0.66, "rArmR": -0.66, "lArmX": -0.26, "rArmX": 0.26}   # with the arms ~1 rad forward: both hands together in front
HOLD = {"rArmP": 1.35, "lArmP": 1.35, "rArmR": 0.0, "lArmR": 0.0}
PHOTO = {"file": "/assets/props/photo.glb", "joint": "rsh", **grip("rsh", HOLD, [0, 3.05, 1.52], [-14, 0, 0])}
GIVE = {"rArmP": 1.5, "rArmR": -0.05}
ROSE_G = {"file": "/assets/props/rose.glb", "joint": "rsh", "scale": 1.25, **grip("rsh", GIVE, [-1.5, 3.75, 1.62], [6, 0, 0])}
BACK = {"rArmP": -0.72, "rArmR": -0.42}
ROSE_B = {"file": "/assets/props/rose.glb", "joint": "rsh", "scale": 1.25, **grip("rsh", BACK, [-0.95, 2.45, -1.45], [-14, 0, 6])}   # hidden behind his back
SNIFF = {"rArmP": 1.62, "rArmR": -0.62}
ROSE_H = {"file": "/assets/props/rose.glb", "joint": "rsh", "scale": 1.25, **grip("rsh", SNIFF, [-0.62, 2.95, 1.42], [-14, 0, -6])}
boy = lambda acc, **kw: {"outfit": "maleStudent", "face": "neutral", "colors": {"head": SKINB, "arms": SKINB, "skin": SKINB}, "accessories": acc, "bob": False, **kw}
AC = HA["armchair"]
GX, GZ = CX + 0.6, 1.2                                          # where the girl stands in the courtyard
LGX, LGZ = LK["x"] - 2.95, LK["zc"]                              # ... and at her locker
KIDP, MOMP = [3.3, 0.13, -2.7], [3.5, 0.12, 0.6]                # on the rug
OFF = lambda i: [500.0 + 20 * i, 0, 500.0]
LETTER = lambda m, at, q, **kw: {"file": f"/assets/props/envelope_{m}.glb", "joint": "neck", "at": at, "q": q, **kw}

chars = {
    "noob": {**cast.noob([PHOTO]), "position": [-0.4, 0, -7.2], "rotationY": 0.9, "scale": KID, "headScale": 1.1, "faceY": 0.12, "bob": False},
    "mom": {**cast.mom(), "position": MOMP, "rotationY": -2.75, "bob": False},
    "granny": {**cast.granny(), "position": AC["pos"], "rotationY": AC["yaw"], "bob": False},
    "girl": {**cast.young_granny([{**ROSE_H, "show": [T_ROSE2, T_LOCK]}]), "position": [GX, 0.1, GZ], "rotationY": 0.0, "bob": False},
    "guy": {**boy(["shortHair", {**ROSE_B, "show": [T_ROSE - 0.5, round(T_ROSE + 0.33, 3)]}, {**ROSE_G, "show": [round(T_ROSE + 0.33, 3), T_ROSE2]}]), "position": OFF(1), "rotationY": 0},
    "b1": {**boy(["coolHair"]), "position": OFF(3), "rotationY": 0},
    "b2": {**boy([{"preset": "coolHair", "color": "#6B4226"}]), "position": OFF(4), "rotationY": 0},
    "b3": {**boy(["redCap"]), "position": OFF(5), "rotationY": 0},
}

moves, A, emotes, shakes = [], [], [], []
step = lambda c, t, pos, yaw: moves.append({"char": c, "t": round(t, 3), "pos": pos, "yaw": yaw, "ease": "step", "faceDir": False})
move = lambda c, t, pos, yaw, ease="quad", **kw: moves.append({"char": c, "t": round(t, 3), "pos": pos, "yaw": yaw, "ease": ease, **kw})
act = lambda c, anim, s, e, fade=0.25, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
ARMS = ["lArmP", "lArmR", "rArmP", "rArmR", "lArmX", "rArmX", "lArmT", "rArmT", "rArmY", "rArmZ", "lArmY", "lArmZ"]
aim = lambda a, b: round(math.atan2(b[0] - a[0], b[2] - a[2]), 4)

# ---------- the kid runs up with the photo held out in front of him
YK = aim(KIDP, MOMP)
move("noob", 0.02, [-0.4, 0, -7.2], aim([-0.4, 0, -7.2], KIDP), "linear", faceDir=False)
move("noob", 0.92, KIDP, YK, "out")
act("noob", "keys", -1, DUR, 0.01, only=ARMS, breathe=0.6, keys=[{"t": 0, **HOLD}])
act("noob", "keys", 0.75, DUR, 0.3, only=["headPitch", "headYaw", "headRoll", "lean", "rootY"], breathe=1.0,
    keys=[{"t": 0, "headPitch": -0.10}, {"t": T_ASK - 0.75 + 0.25, "headPitch": -0.14}, {"t": T_ASK - 0.75 + 0.55, "headPitch": -0.10, "headRoll": 0.30, "ease": "outBack"},
          {"t": T_ASK - 0.75 + 0.95, "headPitch": -0.10, "headRoll": 0.30}, {"t": T_ASK - 0.75 + 1.2, "headPitch": -0.10, "headRoll": 0.12}])
face("noob", "happy", -1, T_ASK - 0.05); face("noob", "ooh", T_ASK - 0.05, DUR)
emotes.append({"char": "noob", "text": "?", "start": T_ASK + 0.38, "end": T_MOM + 0.02, "at": [0.86, 1.22], "size": 210, "rot": 0.16})

# ---------- mom: turns to him, looks at the photo, beams, points at granny
move("mom", 0.35, MOMP, -2.75); move("mom", 0.85, MOMP, aim(MOMP, KIDP) - 0.12, "quad", faceDir=False)
step("noob", T_MOM - 0.01, [8.6, 0, 2.2], YK)                   # out of mom's shot
P0 = T_MOM + 0.50                                               # the arm goes up
YG = aim(MOMP, AC["pos"])                                        # toward granny (her left)
act("mom", "keys", 0.3, DUR, 0.4, breathe=1.0, keys=[
    {"t": 0, "headPitch": 0.15, "lArmR": 0.08, "rArmR": 0.08}, {"t": T_MOM - 0.3 + 0.05, "headPitch": 0.24, "lArmR": 0.08, "rArmR": 0.08},
    {"t": P0 - 0.3 - 0.12, "headPitch": 0.02, "headRoll": 0.12, "lArmR": -0.05, "lArmP": -0.10},
    {"t": P0 - 0.3 + 0.16, "headPitch": 0.0, "headRoll": 0.10, "headYaw": 0.45, "twist": 0.30, "lArmR": 1.38, "lArmP": 0.45, "ease": "outBack"},
    {"t": P0 - 0.3 + 0.50, "headYaw": 0.50, "lArmR": 1.44}, {"t": P0 - 0.3 + 0.9, "headYaw": 0.45, "lArmR": 1.38}])
face("mom", "happy", -1, T_ASK); face("mom", "ooh", T_ASK, T_MOM + 0.28); face("mom", "joy", T_MOM + 0.28, DUR)

# ---------- granny: hands in her lap, looks up at us, tilts her head
act("granny", "sit", -1, DUR, 0.01)
act("granny", "keys", -1, DUR, 0.01, breathe=0.6, keys=[
    {"t": 0, "rootY": -1.0, "lLegP": PI / 2, "rLegP": PI / 2, "lArmP": 0.92, "rArmP": 0.92, "lArmR": -0.42, "rArmR": -0.42, "lArmX": -0.12, "rArmX": 0.12, "lArmY": 0.10, "rArmY": 0.10, "headPitch": 0.22, "headYaw": -0.25},
    {"t": T_GRAN + 1.12, "headPitch": 0.22, "headYaw": -0.25}, {"t": T_GRAN + 1.55, "headPitch": -0.03, "headYaw": 0.0, "headRoll": 0.0, "ease": "quad"}, {"t": T_GRAN + 2.2, "headRoll": 0.07}])

# ---------- the photo comes alive: eyes closed like granny's smile, then she opens them and turns to us
if not PORTRAIT:
    act("girl", "keys", T_BACK - 0.6, T_HALL, 0.01, breathe=1.0, keys=[
        {"t": 0, "headPitch": -0.03, "headRoll": 0.07, "lArmR": 0.06, "rArmR": 0.06, "lArmP": 0.35, "rArmP": 0.35},
        {"t": 0.95, "headPitch": -0.03, "headRoll": 0.07}, {"t": 1.45, "headPitch": -0.06, "headRoll": -0.10, "headYaw": 0.10, "lArmP": 0.55, "rArmP": 0.55, "lArmR": -0.25, "rArmR": -0.25}])
    face("girl", "pretty_smile", T_BACK - 0.7, T_BACK + 0.52)

# ---------- corridor: she walks, the boys' heads follow, hearts pop
step("girl", T_HALL - 0.02, [HX - 1.45, 0, -8.8], 0.0)
move("girl", T_ROSE - 0.03, [HX - 1.45, 0, -8.8 + 3.0], 0.0, "linear", faceDir=False)
act("girl", "keys", T_HALL - 0.02, T_ROSE - 0.02, 0.01, only=["headYaw", "headRoll", "headPitch"], keys=[{"t": 0, "headRoll": -0.05, "headPitch": -0.04}, {"t": 0.6, "headYaw": -0.12, "headRoll": 0.08, "headPitch": -0.05}, {"t": 1.2, "headYaw": 0.05, "headRoll": 0.02}])
BOYS = {"b1": (2.6, -7.9, -1), "b2": (2.05, -10.5, -1), "b3": (1.15, -13.1, -1)}
for i, (b, (x, z, s)) in enumerate(BOYS.items()):
    step(b, T_HALL - 0.1, [HX + x, 0, z], s * 0.45)              # turned after her as she passes
    act(b, "keys", T_HALL - 0.1, T_ROSE, 0.01, keys=[{"t": 0, "headYaw": s * 0.25, "lArmR": 0.05, "rArmR": 0.05}, {"t": 0.2 + 0.12 * i, "headYaw": s * 0.25},
        {"t": 0.45 + 0.12 * i, "headYaw": s * 0.45, "lean": -0.10, "lArmP": 1.05, "rArmP": 1.05, **CLASP, "headRoll": s * 0.15, "ease": "outBack"}, {"t": 1.3, "headYaw": s * 0.1}])
    face(b, "ooh", T_HALL - 0.1, T_HALL + 0.32 + 0.12 * i); face(b, "love", T_HALL + 0.32 + 0.12 * i, T_ROSE)
    emotes.append({"char": b, "icon": "heart", "start": T_HALL + 0.36 + 0.12 * i, "end": T_ROSE - 0.02, "at": [0.1 * s, 1.75], "size": 120 - 18 * i, "rot": 0.12 * s, "rise": 0.5})

# ---------- the rose: he brings it out from behind his back and bows; she takes it and smells it
GUYP, GIRLP = [CX - 0.35, 0.12, 4.95], [CX + 0.55, 0.1, 1.1]
YB = aim(GUYP, GIRLP)
step("girl", T_ROSE - 0.02, GIRLP, aim(GIRLP, GUYP)); step("guy", T_ROSE - 0.02, GUYP, YB)
R0 = T_ROSE + 0.30
act("guy", "keys", T_ROSE - 0.02, T_LOCK, 0.01, breathe=0.7, keys=[
    {"t": 0, "rArmP": -0.72, "rArmR": -0.42, "lArmR": 0.03, "headPitch": 0.05}, {"t": R0 - T_ROSE, "rArmP": -0.76, "rArmR": -0.42, "headPitch": 0.02},
    {"t": R0 - T_ROSE + 0.30, "rArmP": 1.40, "rArmR": 0.10, "lean": 0.10, "headPitch": 0.25, "ease": "outBack"},
    {"t": R0 - T_ROSE + 0.55, "rArmP": 1.22, "rArmR": 0.0, "lean": 0.20, "headPitch": 0.42}, {"t": T_ROSE2 - T_ROSE + 0.02, "rArmP": 1.20, "rArmR": 0.0, "lean": 0.20, "headPitch": 0.42},
    {"t": T_ROSE2 - T_ROSE + 0.4, "rArmP": 0.3, "rArmR": 0.03, "lean": 0.0, "headPitch": 0.0}])
face("guy", "shy", T_ROSE - 0.1, T_ROSE2 + 0.3); face("guy", "love", T_ROSE2 + 0.3, T_LOCK)
act("girl", "keys", T_ROSE - 0.02, T_ROSE2, 0.01, keys=[
    {"t": 0, "headPitch": 0.02, "lArmR": 0.05, "rArmR": 0.05}, {"t": R0 - T_ROSE + 0.18, "headPitch": 0.02},
    {"t": R0 - T_ROSE + 0.45, "headPitch": -0.02, "lean": -0.05, "lArmP": 0.85, "rArmP": 0.85, **CLASP, "headRoll": 0.05, "ease": "outBack"}, {"t": 1.3, "headPitch": 0.05, "headRoll": 0.12}])
face("girl", "pretty_wow", R0 + 0.15, T_ROSE2)
S0 = T_ROSE2
act("girl", "keys", S0, T_LOCK, 0.01, breathe=0.8, keys=[
    {"t": 0, **SNIFF, "lArmP": 1.35, "lArmR": -0.55, "headPitch": 0.12, "headRoll": 0.05}, {"t": 0.30, "headPitch": 0.10, "headRoll": 0.06},
    {"t": 0.62, "rArmP": 1.74, "rArmR": -0.60, "headPitch": 0.24, "headRoll": 0.14, "ease": "quad"}, {"t": 1.25, "headPitch": 0.16, "headRoll": 0.20}])
face("girl", "pretty_smile", S0 + 0.36, T_LOCK)
for i, (dx, dt, sz) in enumerate(((1.25, 0.45, 130), (-1.15, 0.62, 100), (1.05, 0.85, 90))):
    emotes.append({"char": "girl", "icon": "heart", "start": S0 + dt, "end": T_LOCK - 0.02, "at": [dx, 0.95 + 0.25 * i], "size": sz, "rot": 0.2 * (1 if dx > 0 else -1), "rise": 0.5})

# ---------- the locker
step("guy", T_LOCK - 0.01, OFF(1), 0)
for i, b in enumerate(BOYS):
    step(b, T_ROSE + 0.1, OFF(3 + i), 0)
step("girl", T_LOCK - 0.02, [LGX - 0.5, 0, LGZ - 3.3], 0.25)
move("girl", T_LOCK + 0.72, [LGX, 0, LGZ], PI / 2, "linear", turn=0.30)
act("girl", "keys", T_LOCK + 0.70, T_BURST - 0.02, 0.25, keys=[{"t": 0}, {"t": 0.5, "rArmP": 1.35, "rArmR": -0.12, "headPitch": 0.05, "ease": "outBack"}, {"t": T_RATTLE - T_LOCK - 0.70 + 0.22, "rArmP": 1.35, "rArmR": -0.12, "headPitch": 0.05},
    {"t": T_RATTLE - T_LOCK - 0.70 + 0.55, "rArmP": 1.15, "rArmR": 0.05, "headRoll": 0.14, "lean": -0.06, "ease": "outBack"}, {"t": 1.9, "rArmP": 1.12, "rArmR": 0.05, "headRoll": 0.16, "lean": -0.06}])
q = T_OPEN - (T_BURST - 0.02)
act("girl", "keys", T_BURST - 0.02, T_FACE, 0.01, keys=[
    {"t": 0, "rArmP": 1.35, "rArmR": 0.1, "headPitch": 0.02}, {"t": q, "rArmP": 1.35, "rArmR": 0.15},
    {"t": q + 0.11, "lArmP": 0.0, "rArmP": 1.6, "lArmR": 0.05, "lean": -0.10}, {"t": q + 0.32, "lArmP": 1.75, "rArmP": 1.75, "lArmR": 0.12, "rArmR": 0.45, "lean": -0.16, "headPitch": -0.18, "ease": "outBack"},
    {"t": q + 0.62, "lArmP": 1.9, "rArmP": 1.8, "lArmR": -0.25, "rArmR": -0.25, "lean": -0.14, "headPitch": 0.10}, {"t": 1.85, "lArmP": 1.5, "rArmP": 1.5, "lArmR": -0.2, "rArmR": -0.2, "lean": -0.05, "headPitch": 0.12}])
act("girl", "keys", T_FACE, T_PILE, 0.01, breathe=0.5, keys=[
    {"t": 0, "rootY": 0.05, "lArmP": 1.5, "lArmR": 0.15, "rArmP": 0.5, "rArmR": 0.16, "lean": -0.14, "headPitch": 0.02, "headYaw": -0.14, "twist": -0.46}, {"t": 0.45, "headPitch": 0.20, "headYaw": -0.20, "headRoll": 0.05, "lArmP": 1.6, "ease": "quad"},
    {"t": 0.95, "headPitch": -0.03, "headYaw": -0.26, "headRoll": -0.08, "lArmP": 1.35, "ease": "quad"}, {"t": 1.3, "headYaw": -0.26}])
face("girl", "pretty_wow", T_OPEN + 0.03, T_PILE)
# the pile: waist-deep, she turns to us, giggles, a last letter lands on her head
step("girl", T_PILE - 0.005, [LGX, 0, LGZ], -PI / 2 + 0.16)
JOY = {"lArmP": 0.62, "rArmP": 0.62, "lArmR": 0.46, "rArmR": 0.46}
T_LAND = T_PILE + 1.00
act("girl", "keys", T_PILE - 0.005, DUR + 1, 0.01, keys=[
    {"t": 0, "lArmP": 0.95, "rArmP": 0.95, "lArmR": 0.42, "rArmR": 0.42, "headPitch": 0.30}, {"t": 0.30, "headPitch": 0.30, "headYaw": 0.12}, {"t": 0.62, "headPitch": 0.02, "headYaw": 0.0, "lArmR": 0.55, "rArmR": 0.55, "lArmP": 1.05, "rArmP": 1.05, "ease": "quad"},
    {"t": 1.02, "headPitch": 0.0}, {"t": 1.10, "headPitch": 0.10, "rootY": -0.04, "ease": "quad"}, {"t": 1.30, **JOY, "rootY": 0.0, "headPitch": -0.02, "headRoll": 0.12, "ease": "outBack"},
    *({"t": 1.42 + 0.12 * i, "rootY": -0.04 if i % 2 == 0 else 0.0, "headRoll": 0.13 + 0.01 * i} for i in range(6))])
face("girl", "pretty_wow", T_PILE - 0.01, T_PILE + 0.60); face("girl", "pretty", T_PILE + 0.60, T_LAND + 0.04); face("girl", "pretty_smile", T_LAND + 0.04, DUR + 1)
for i, (dx, dt, sz) in enumerate(((1.45, 0.22, 150), (-1.45, 0.34, 120), (1.25, 0.5, 90))):
    emotes.append({"char": "girl", "icon": "heart", "start": T_LAND + dt, "end": DUR + 1, "at": [dx, 0.70 + 0.42 * i], "size": sz, "rot": 0.2 * (1 if dx > 0 else -1), "rise": 0.45})
HEADL = {"at": [0.04, 1.56, 0.02], "q": [0.05, 0.28, 0.06, 0.957]}
chars["girl"]["accessories"].append(LETTER("pink", HEADL["at"], HEADL["q"], show=[round(T_LAND, 3), DUR + 9]))

# ============================================================ letters (physics), petals, loose bits
if not PORTRAIT:
    from letters_sim import heap, mound, simulate
    cache = os.path.join(HERE, "build", "letters.json"); os.makedirs(os.path.dirname(cache), exist_ok=True)
    key = json.dumps([LK, LGX, LGZ, T_OPEN, T_PILE, DUR, OPEN, open(os.path.join(HERE, "letters_sim.py")).read()])
    L = json.load(open(cache)) if os.path.exists(cache) else {}
    if L.get("key") != key:
        with ProcessPoolExecutor(2) as ex:
            f1, f2 = ex.submit(simulate, LK, [LGX, LGZ], T_OPEN, T_PILE + 0.05, door_angle), ex.submit(heap, LK, [LGX, LGZ], T_PILE, DUR, OPEN)
            L = {"key": key, "letters": f1.result(), "heap": f2.result()}
        json.dump(L, open(cache, "w"))
    MR, MC = mound([LGX, LGZ]); PROPS.append({"size": [2 * MR - 0.12] * 3, "pos": [round(v, 3) for v in MC], "shape": "sphere", "color": "#EAD3CC", "noContact": True, "noCollide": True, "show": [T_PILE, 999]})
    L["heap"] = [r for r in L["heap"] if not (math.hypot(r["v"][-7] - LGX, r["v"][-5] - LGZ) < 1.45 and r["v"][-6] > 2.05)]   # none sticking up through her hair
    for r, t1 in [(r, T_PILE) for r in L["letters"]] + [(r, 999) for r in L["heap"]]:
        PROPS.append({"size": [1.15, 0.05, 0.78], "pos": r["v"][:3], "model": f"/assets/props/{r['model']}.glb", "noContact": True, "show": [round(r["t0"], 4), t1],
                      "bake": {"t0": round(r["t0"], 5), "fps": 60, "v": r["v"]}})
    # corners poking out round the shut door, squeezed further out as it rattles
    from scipy.spatial.transform import Rotation as Rot
    RS = random.Random(2); nf = int(round((T_OPEN - T_RATTLE) * 60)) + 1
    for i in range(17):
        ph = RS.uniform(0, 6); tilt = RS.uniform(0.25, 0.6) * RS.choice((-1, 1)); dep = RS.uniform(0.26, 0.40)
        if i < 13:                                                  # down both sides of the door: upright, in the slit
            side = i % 2; y, z = 1.1 + 5.9 * (i + RS.uniform(-0.3, 0.3)) / 13, LK["z1"] - 0.05 if side else LK["z0"] - 0.01; base = Rot.from_euler("x", PI / 2); axis = "z"
        else:                                                       # along the top
            y, z = LK["y1"] - 0.03, LK["z0"] + 0.35 + 0.38 * (i - 13); base = Rot.identity(); axis = "y"
        v = []
        for k in range(nf):
            u = k / (nf - 1); j = abs(door_angle(T_RATTLE + k / 60)) * 5
            v += [round(float(c), 4) for c in [LK["x"] + dep - 0.16 * u * u, y, z, *(Rot.from_euler(axis, tilt + 0.5 * j * math.sin(k * 0.9 + ph)) * base).as_quat()]]
        PROPS.append({"size": [1.15, 0.05, 0.78], "pos": v[:3], "model": f"/assets/props/envelope_{('white', 'pink', 'cream')[i % 3]}.glb", "noContact": True, "show": [T_LOCK - 0.3, round(T_OPEN, 3)],
                      "bake": {"t0": round(T_RATTLE, 4), "fps": 60, "v": v}})
    # the last one flutters down onto her head
    s, o = 1.0, []
    hx, hy, hz = LGX, 4.0 + HEADL["at"][1], LGZ
    from scipy.spatial.transform import Rotation as Rot
    rest = Rot.from_euler("y", -PI / 2 + 0.16) * Rot.from_quat(HEADL["q"]); n = 58
    for i in range(n):
        u = i / (n - 1); w = 1 - u; ph = 2 * PI * 1.35 * w
        pos = [hx - 0.35 * math.sin(ph) * w ** 0.6, hy + 4.2 * w, hz + 1.1 * math.sin(ph) * w ** 0.6]
        q_ = (Rot.from_euler("zx", [0.55 * math.cos(ph) * w ** 0.7 * (w > 0), 0.35 * math.sin(ph) * w ** 0.7]) * rest).as_quat(); o += [round(float(v), 4) for v in [*pos, *q_]]
    PROPS.append({"size": [1.15, 0.05, 0.78], "pos": o[:3], "model": "/assets/props/envelope_pink.glb", "noContact": True, "show": [round(T_LAND - (n - 1) / 60, 4), round(T_LAND, 3)], "bake": {"t0": round(T_LAND - (n - 1) / 60, 5), "fps": 60, "v": o}})

RP = random.Random(11)
from scipy.spatial.transform import Rotation as Rot  # noqa: E402
spans = [(-1, 2)] if PORTRAIT else [(T_BACK - 0.6, T_HALL), (T_ROSE - 0.1, T_LOCK)]
for t0, t1 in spans:                                            # falling petals
    for i in range(46):
        x, z = CX + RP.uniform(-5.5, 5.5), RP.uniform(-6, 8.5); y0 = RP.uniform(1.0, 11.0); vy = RP.uniform(0.9, 1.7); a, f, ph = RP.uniform(0.25, 0.6), RP.uniform(0.35, 0.7), RP.uniform(0, 6.3); w = [RP.uniform(-2.5, 2.5) for _ in range(3)]
        v = []; n = int((t1 - t0) * 20) + 2
        for k in range(n):
            t = k / 20; g = 2 * PI * f * t + ph
            q_ = Rot.from_euler("xyz", [w[0] * t + ph, w[1] * t, 0.6 * math.sin(g) + w[2] * t * 0.3]).as_quat()
            v += [round(float(c), 3) for c in [x + a * math.sin(g) + 0.55 * t, y0 - vy * t, z + a * 0.5 * math.cos(g), *q_]]
        PROPS.append({"size": [0.34, 0.05, 0.26], "pos": v[:3], "model": "/assets/props/petal.glb", "scale": round(RP.uniform(0.7, 1.15), 2), "noContact": True, "noShadow": True, "show": [round(t0, 3), round(t1, 3)],
                      "bake": {"t0": round(t0, 3), "fps": 20, "v": v}})
PROPS.append({"size": [0.6, 1.9, 0.6], "pos": HA["vase"], "model": "/assets/props/rose.glb", "rotZ": -0.12, "noContact": True})      # granny still keeps a rose by her chair

# ============================================================ shots
def cam(head, yaw, d, ang=0.0, dy=0.0, ty=0.0):
    """A camera d studs from a head, ang to the side of where it faces, dy above it, aimed ty above its centre."""
    return {"pos": [round(head[0] + d * math.sin(yaw + ang), 3), round(head[1] + dy, 3), round(head[2] + d * math.cos(yaw + ang), 3)], "target": [round(head[0], 3), round(head[1] + ty, 3), round(head[2], 3)]}


end = lambda c: {"endPos": c["pos"], "endTarget": c["target"]}
W = lambda d: {"in": "whip", "whipLen": 0.22, "whipEase": "inOutBack", "whipDir": d}
MEM = {"sepia": 0.20, "glow": 0.32, "haze": 0.50}
GH, NH = [AC["pos"][0], 5.22, AC["pos"][2]], [GX, 4.62, GZ]       # granny's and the girl's heads
MATCH = dict(ang=-0.20, dy=-0.10, ty=0.10)                        # the same framing on both, so one face melts into the other
kh = [KIDP[0], 4.6 * KID, KIDP[2]]
G2 = [GIRLP[0], 4.6, GIRLP[2]]; YG2 = aim(GIRLP, GUYP)
shots = [
    {"start": 0, "focus": "noob", "require": ["mom"], "pos": [-3.3, 4.5, 4.0], "target": [-0.4, 3.1, -3.4], "endPos": [-4.7, 4.5, 1.9], "endTarget": [3.05, 3.15, -0.75], "fov": 60, "endFov": 58, "moveT": [0, 1.05], "moveEase": "quad", "light": HA["light"]},
    {"start": T_ASK, "focus": "noob", **cam([kh[0], 3.02, kh[2]], YK, 3.95, 0.10, 1.05, 0.12), **end(cam([kh[0], 3.02, kh[2]], YK, 3.55, 0.03, 0.95, 0.16)), "fov": 47, **W("down")},
    {"start": T_MOM, "focus": "mom", "pos": [-0.4, 4.7, -6.9], "target": [2.25, 3.85, 0.6], "endPos": [-0.7, 4.6, -6.5], "endTarget": [2.1, 3.95, 0.6], "fov": 52, **W("up")},
    {"start": T_GRAN, "focus": "granny", **cam(GH, AC["yaw"], 7.2, 0.10, 0.10, -0.75), **end(cam(GH, AC["yaw"], 3.35, **MATCH)), "fov": 46, "endFov": 42, "moveT": [T_GRAN + 0.18, T_BACK + 0.35], "moveEase": "quad", **W("right")},
    {"start": T_BACK, "focus": "girl", **cam(NH, 0, 3.35, **MATCH), **end(cam(NH, 0, 5.8, 0.16, -0.35, -0.75)), "fov": 42, "endFov": 45, "moveT": [T_BACK + 0.10, T_HALL + 0.1], "moveEase": "quad", "in": "memory", "inLen": 0.86, "ripple": 24, "memory": MEM, "light": YA["light"]},
    {"start": T_HALL, "focus": "girl", "require": list(BOYS), "pos": [HX + 0.1, 4.6, 2.4], "target": [HX, 3.7, -8.0], "endPos": [HX - 0.1, 4.5, 2.1], "endTarget": [HX - 0.05, 3.7, -8.0], "fov": 56, "endFov": 55, "memory": MEM, "light": SA["light"], **W("left")},
    {"start": T_ROSE, "focus": "girl", "require": ["guy"], "pos": [CX + 6.7, 4.6, 10.6], "target": [CX + 0.05, 3.55, 3.05], "endPos": [CX + 6.4, 4.5, 9.8], "endTarget": [CX + 0.05, 3.6, 2.95], "fov": 57, "memory": MEM, "light": YA["light"], **W("right")},
    {"start": T_ROSE2, "focus": "girl", **cam(G2, YG2, 4.9, 0.26, 0.05, -0.32), **end(cam(G2, YG2, 4.2, 0.32, 0.0, -0.22)), "fov": 44, "memory": MEM, **W("up")},
    {"start": T_LOCK, "focus": "girl", "pos": [LK["x"] - 1.1, 4.9, LGZ + 7.2], "target": [LK["x"] - 1.9, 3.7, LGZ - 2.4], "endPos": [LK["x"] - 2.3, 4.8, LGZ + 8.0], "endTarget": [LK["x"] - 1.5, 3.8, LGZ - 0.4], "fov": 52, "memory": MEM, "light": SA["light"], **W("left")},
    {"start": T_RATTLE, "focus": "ldoor", "require": ["girl"], "pos": [LK["x"] - 4.3, 4.8, LGZ + 4.9], "target": [LK["x"] - 0.35, 4.15, LGZ + 0.05], "endPos": [LK["x"] - 3.6, 4.7, LGZ + 4.1], "endTarget": [LK["x"] - 0.25, 4.2, LGZ + 0.05], "fov": 50, "memory": MEM, "in": "cut"},
    {"start": T_BURST, "focus": "girl", "pos": [LK["x"] - 1.0, 4.7, LGZ + 8.6], "target": [LK["x"] - 2.1, 3.5, LGZ], "endPos": [LK["x"] - 1.4, 5.0, LGZ + 9.4], "endTarget": [LK["x"] - 2.4, 3.1, LGZ], "fov": 50, "memory": MEM, **W("right")},
    {"start": T_FACE, "focus": "girl", "pos": [LK["x"] - 0.45, 4.7, LGZ + 3.9], "target": [LGX + 0.25, 4.3, LGZ - 0.05], "endPos": [LK["x"] - 0.6, 4.65, LGZ + 3.5], "endTarget": [LGX + 0.2, 4.4, LGZ - 0.05], "fov": 50, "memory": MEM, "in": "cut"},
    {"start": T_PILE, "focus": "girl", "pos": [LGX - 7.2, 4.5, LGZ + 1.2], "target": [LGX, 3.45, LGZ + 0.1], "endPos": [LGX - 6.75, 4.45, LGZ + 1.0], "endTarget": [LGX, 3.75, LGZ + 0.05], "fov": 54, "memory": MEM, **W("left")},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.25, "follow": False, **s, "start": s["start"]} for s in shots]
# the locker shakes the camera as it rattles, then the burst
for i in range(9):
    shakes.append({"t": round(T_RATTLE + 0.2 + 0.115 * i, 3), "amp": round(0.002 + 0.0009 * i, 4), "len": 0.22, "freq": 20})
shakes.append({"t": round(T_OPEN, 3), "amp": 0.022, "len": 0.55, "freq": 16}); shakes.append({"t": round(T_OPEN + 0.35, 3), "amp": 0.010, "len": 0.6, "freq": 13})

if PORTRAIT:                                                     # the picture on the old photo: the same girl, tree and bow
    chars["girl"].update(position=[GX, 0, GZ], rotationY=0.0); moves = []; emotes = []; shakes = []
    A = [{"char": "girl", "anim": "keys", "start": -1, "end": 9, "fade": 0.01, "keys": [{"t": 0, "headRoll": 0.08, "headPitch": -0.04, "headYaw": 0.05, "lArmP": 0.5, "rArmP": 0.5, "lArmR": -0.2, "rArmR": -0.2}]}]
    shots = [{"start": 0, "type": "medium", "move": "static", "handheld": 0, "focus": "girl", "follow": False, **cam(NH, 0, 5.4, -0.10, -0.15, -0.30), "fov": 48, "light": YA["light"]}]

script = {
    "fps": 60, "duration": 1.0 if PORTRAIT else DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0 if PORTRAIT else 0.045,
    "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0.03,
    "title": "" if PORTRAIT else "When you ask mom who's\nthe girl in the old photo",
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "emotes": emotes, "shakes": shakes,
    "environment": {"sky": ["#8EC3EE", "#FBE9D2"], "ground": "#8FBF66", "groundY": -0.15},
    "lightingOverrides": {**HA["light"], "shadowDarkness": 0.28, "vignette": 1.4, "bloom": {"threshold": 0.85, "weight": 0.25, "kernel": 64}, "glow": 0.5,
                          "grade": {"globalSaturation": 4, "shadowsHue": 25, "shadowsDensity": 10, "highlightsHue": 38, "highlightsDensity": 10}},
    "lights": HA["lights"] + SA["lights"] + YA["lights"],
    "props": PROPS,
}
out = os.path.join(HERE, "build", "portrait") if PORTRAIT else HERE
os.makedirs(os.path.join(out, "build"), exist_ok=True)
if not PORTRAIT:
    script["music"] = "song.mp3"
json.dump(script, open(os.path.join(out, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": script["duration"], "lines": []}, open(os.path.join(out, "build", "timeline.json"), "w"))
if PORTRAIT:
    print("portrait script ->", out)
else:                                                            # the song, a short fade at the end
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.45}:d=0.45", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
    print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {DUR:.2f}s | {len(PROPS)} props")

if "--photo" in sys.argv:                                        # portrait render -> crop -> aged print
    subprocess.run([sys.executable, __file__, "--portrait"], check=True)
    d = os.path.join(HERE, "build", "portrait"); subprocess.run(["node", "scripts/render.mjs", d, "--still", "0.5"], cwd=ROOT, check=True)
    from PIL import Image
    im = Image.open(os.path.join(d, "build", "still_0.5.jpg")); im.crop((0, 330, 1080, 1630)).save(os.path.join(d, "crop.png"))
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_memory_props.py"), os.path.join(d, "crop.png")], check=True)
if bad:
    sys.exit(1)
