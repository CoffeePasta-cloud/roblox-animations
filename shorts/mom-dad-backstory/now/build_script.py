"""Mom and dad backstory, part 3: today again. Fades in over the last two beats of the ballroom: the same pose, the same place, the same camera (dip.py), only the clothes and the room are today's.
They notice the camera, her mouth open (he has his one face): it is the noob (red scarf) and his little brother (red cap), in front of the doorway next to the TV, clapping.
  song b65-67 the fade (join.sh)   b67.5 both heads turn to the lens   b69 what they see: the doorway   b73 closer on the two boys   b77 end

Run: .venv/bin/python shorts/mom-dad-backstory/now/build_script.py && scripts/render-parallel.sh shorts/mom-dad-backstory/now; then ../join.sh"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, ".."), ROOT, os.path.join(ROOT, "tools")]
import dip  # noqa: E402
import home_set  # noqa: E402
from animator import Actor, Prop, ang, under  # noqa: E402
from characters import cast  # noqa: E402
from orbit_camera import damped, keyed  # noqa: E402

PI, FPS = math.pi, 60
T0 = round((0.0425 + 0.4875 * 65) * 60) / 60                    # the song's time at this part's first frame
BG = lambda n: 0.0425 + 0.4875 * n - T0
END = round(BG(77) * 60) / 60
PROPS = list(home_set.PROPS)

# ============================================================ mom and dad: the dip, breathing
dad, mom = (Actor(0, 0, 0, 0, sit=False, **dip.BREATH[k]) for k in ("dad", "mom")); dad.clock = mom.clock = T0; dip.stand_in(dad, mom)
rem = Prop(); rem.held(-1, dad, "r", local=(0, -0.2, 0.05), blend=0)
LENS = [-0.9, 4.0, -7.0]                                          # caught: the heads snap to the lens, nothing else moves
for a, n in ((dad, 67.45), (mom, 67.6)):
    y, x = a.look(BG(68), LENS); a.go(BG(n), BG(n + 0.42), "softBack", hy=y, hp=x, hr=0.0)
dad.reach("r", BG(67.5), BG(67.95), ang(2.55, -0.55))      # his arm out of the way of his face

# ============================================================ the doorway: an ordinary door, open, next to the TV, a lit hall behind it
DX0, DX1, DH, Z = 5.7, 9.5, 7.2, -11.0; WALL, TRIM, HALLW = "#D8B99C", "#F6F5F0", "#E9CDA6"
PROPS = [p for p in PROPS if not (p["pos"][2] < -10.7 and (p["size"][0] > 27 or 4.6 < p["pos"][0] < 6.5 and p["pos"][1] < 9.5))]


def box(size, pos, color=None, **kw):
    PROPS.append({"size": list(size), "pos": list(pos), **({"color": color} if color else {}), "noCollide": True, "noContact": True, **kw})


box([DX0 + 14, 12, 0.6], [(DX0 - 14) / 2, 6, Z - 0.3], WALL); box([14 - DX1, 12, 0.6], [(DX1 + 14) / 2, 6, Z - 0.3], WALL); box([DX1 - DX0, 12 - DH, 0.6], [(DX0 + DX1) / 2, (12 + DH) / 2, Z - 0.3], WALL)
box([DX0 + 13.6, 0.5, 0.14], [(DX0 - 14.4) / 2, 0.35, Z + 0.07], "#CDBFAA"); box([13.8 - DX1, 0.5, 0.14], [(DX1 + 14.4) / 2, 0.35, Z + 0.07], "#CDBFAA")
for x in (DX0, DX1):
    box([0.5, DH + 0.25, 0.9], [x, (DH + 0.25) / 2, Z - 0.28], TRIM)
box([DX1 - DX0 + 0.9, 0.5, 0.94], [(DX0 + DX1) / 2, DH + 0.2, Z - 0.28], TRIM)
box([15, 0.4, 7.4], [7.7, -0.21, Z - 3.72], "#9F6E43", floor=True); box([15, 12, 0.4], [7.7, 6, Z - 7.4], HALLW); box([15, 0.4, 7.4], [7.7, 8.3, Z - 4.2], "#F6F0E4", flat=True, noShadow=True)
for x in (0.6, 14.8):
    box([0.4, 12, 7.4], [x, 6, Z - 4.1], HALLW)
box([1.7, 2.1, 0.12], [7.6, 5.9, Z - 7.14], "#6B4A33"); box([1.3, 1.7, 0.08], [7.6, 5.9, Z - 7.05], "#7FA7C9")
box([0.2, DH - 0.1, 3.5], [DX1 - 0.12, DH / 2, Z - 2.45], TRIM); box([0.3, 0.3, 0.3], [DX1 - 0.36, 3.5, Z - 3.8], "#D9B36A", shape="sphere")      # the door leaf, swung open into the hall

# ============================================================ the boys, each in a place of his own (feet, turn, size); they clap
SK = "#CC8E69"
WHO = {"noob": dict(at=[5.45, 0.0, -8.7], yaw=-0.24, scale=1.0, period=0.300, seed=3, first=0.05),
       "bro": dict(at=[9.65, 0.0, -8.8], yaw=-0.42, scale=0.80, period=0.292, seed=8, first=0.19)}
kids = {}; HIT, OPEN = 0.235, 0.90                                 # the hand's place left / right of the middle: together (the palms touch) and apart, always in front of the chest


def clap(k, w):
    """Claps of his own: no two take the same time (each up to 6 % longer than k["period"]), nobody keeps to the beat or to his brother."""
    s = 1 if w == "l" else -1; r = np.random.default_rng(k["seed"]); T = [k["first"] - k["period"]]; A = [1.0]
    while T[-1] < END + 1:
        T.append(T[-1] + k["period"] * (1 + r.uniform(0, 0.06))); A.append(r.uniform(0.82, 1.0))
    k["hits"] = T

    def f(actor, t, side):
        i = max(0, int(np.searchsorted(T, t, side="right")) - 1); u = min(1.0, max(0.0, (t - T[i]) / (T[i + 1] - T[i]))) if i + 1 < len(T) else 0.0
        v = min(1.0, max(0.0, (u - 0.10) / 0.82)); q = math.sin(PI * v ** 0.85) ** 0.9 if 0 < v < 1 else 0.0; return actor.torso_point(np.array([s * (HIT + (OPEN - HIT) * A[i] * q), 3.30, 1.62 - 0.10 * q]), t)
    return f


for n, k in WHO.items():
    a = kids[n] = Actor(0, 0, 0, 0, sit=False, breathe=0.0, r6=0.0)       # the body stands still; only the arms move
    for s in "lr":
        a.h[s].k = [(-1e9, clap(k, s), "step")]; a.f[s].k = [(-1e9, under(0.08), "step")]
nb, br = kids["noob"], kids["bro"]; nb.keys(-1, "step", hp=-0.04); br.keys(-1, "step", hp=-0.12)


def placed(rig, k):
    """The boys are animated full size round 0: brought to their place, turn and size."""
    v = np.array(rig["v"]).reshape(-1, 41); c, s = math.cos(k["yaw"]), math.sin(k["yaw"]); x, y, z = (v[:, i].copy() * k["scale"] for i in range(3))
    v[:, 0] = k["at"][0] + c * x + s * z; v[:, 1] = k["at"][1] + y; v[:, 2] = k["at"][2] - s * x + c * z; v[:, 3] += k["yaw"]; return {**rig, "v": [round(float(q), 4) for q in v.ravel()]}


# ============================================================ camera: rests on the match-cut place through the fade, then OrbitControls swings it round
CAM0 = dip.cam((0, 0, 0)); cam = lambda n, pos, target, fov, ease="quad": {"t": BG(n), "pos": list(pos), "target": list(target), "fov": fov, "ease": ease}
shots = [
    {"start": 0.0, "keys": [cam(60, *CAM0), cam(66.9, *CAM0), cam(68.3, [-0.95, 3.9, -6.3], [-1.15, 3.85, 2.0], 45), cam(70, [-0.97, 3.92, -5.9], [-1.17, 3.88, 2.0], 45, "sine")], "handheld": 0, "sway": 0, "require": ["dad", "mom"]},
    {"start": BG(69), "keys": [cam(69, [3.4, 4.8, 5.3], [6.0, 4.1, -10.0], 69), cam(73.4, [3.8, 4.7, 4.6], [6.3, 4.0, -10.0], 68, "sine")], "focus": "noob", "require": ["noob", "bro"]},
    {"start": BG(73), "keys": [cam(73, [5.6, 3.9, 3.8], [7.35, 3.6, -8.8], 62), cam(77.4, [6.2, 3.8, 3.0], [7.35, 3.45, -8.8], 61, "sine")], "focus": "noob", "require": ["noob", "bro"]},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.6, "sway": 0.08, "follow": False, "focus": "mom", "require": ["dad", "mom", "noob", "bro"], "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]
for s, k in zip(shots, damped([(s["start"], e["start"] if e else END, keyed(s.pop("keys")), s["start"] > 0) for s, e in zip(shots, [*shots[1:], None])], damping=0.08)):
    s.update(camKeys=k, pos=k[0]["pos"], target=k[0]["target"], fov=k[0]["fov"])

RIG = {n: a.bake(END + 0.1, FPS) for n, a in (("dad", dad), ("mom", mom), ("noob", nb), ("bro", br))}
for n, k in WHO.items():
    RIG[n] = placed(RIG[n], k)
PROPS.append({**home_set.remote(rem.bake(END + 0.1, FPS)), "show": [-1, round(BG(69), 3)]})      # from b69 on the camera stands where he does
base = {"bob": False, "autoWalk": False}
chars = {"dad": {**cast.dad(), "position": [-0.35, dip.FY, 2.9], "rotationY": PI, **base, "rig": RIG["dad"]}, "mom": {**cast.mom(), "face": "happy_pink", "position": [-0.55, dip.FY, 0.95], "rotationY": PI, **base, "rig": RIG["mom"]},
         "noob": {**cast.noob(), "face": "cat", "position": WHO["noob"]["at"], "rotationY": WHO["noob"]["yaw"], "scale": 1.0, "faceY": 0.12, **base, "rig": RIG["noob"]},
         "bro": {"outfit": False, "face": "happy", "colors": {"head": SK, "arms": SK, "torso": "#FFFFFF", "legs": "#3F5E8C"}, "accessories": ["redCap"], "position": WHO["bro"]["at"], "rotationY": WHO["bro"]["yaw"], "scale": 0.80, **base, "rig": RIG["bro"]}}
rnd = np.random.default_rng(9); tk, t = [], -0.2
while t < END:
    tk.append({"t": round(t, 3), "intensity": round(0.95 + 0.2 * float(rnd.uniform(-1, 1)), 3), "color": "#FFD27A"}); t += float(rnd.uniform(0.16, 0.34))
script = {
    "fps": FPS, "duration": END, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "title": "", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": [], "actions": [{"char": "mom", "face": "shocked", "start": round(BG(67.72), 3), "end": 99}], "shots": shots, "environment": home_set.ENV, "lightingOverrides": {**home_set.EVE, **home_set.LOOK},
    "lights": home_set.HA["lights"] + [{"pos": [7.7, 7.4, -13.6], "color": "#FFD9A0", "intensity": 0.45, "range": 14}, {"pos": [0.0, 5.2, -5.5], "color": "#FFD27A", "intensity": 0.9, "range": 22, "keys": tk}], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": END, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T0), "-i", os.path.join(HERE, "..", "song.mp3"), "-vn", "-t", str(END), "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
for n, k in WHO.items():
    d = np.diff(k["hits"]); print(f"  {n}: a clap takes {d.min():.3f} .. {d.max():.3f} s, {len(d)} of them")
print("cuts:", [round(s["start"], 2) for s in shots], "starts at", T0, "ends", END)
