"""Mom and dad backstory, part 3: today again. Fades in over the last two beats of the ballroom: the same pose, the same place, the same camera (dip.py), only the clothes and the room are today's.
The camera swings round and there they are: the noob (red scarf) and his little brother (red cap), clapping.
  song b65-67 the fade (join.sh)   b67.3 round to the two boys   b69.9 close on them   b72.6 all four; mom looks over at the boys   b77 end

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
B0 = dip.MOM_BODY; KIDS = [2.6, 2.6, 1.2]                       # she notices them: her head turns, nothing else
y, x = mom.look(BG(73.6), KIDS); mom.go(BG(72.9), BG(73.7), hy=0.85 * y, hp=0.6 * x)

# ============================================================ the boys, each in a place of his own (feet, turn, size); they clap
SK = "#CC8E69"
WHO = {"noob": dict(at=[3.05, dip.FY, 0.95], yaw=PI + 0.42, scale=0.80, phase=0.4, breathe=1.0, beat=0.5, gap=0.62, y=3.05),
       "bro": dict(at=[4.90, dip.FY, 0.60], yaw=PI + 0.50, scale=0.68, phase=3.3, breathe=1.3, beat=0.5, gap=0.80, y=3.30)}
kids = {}


def clap(k, w):
    """Both hands meet on every beat of k["beat"] song beats (hands of 1 stud: they touch at 0.5), quick together, slower apart."""
    s = 1 if w == "l" else -1

    def f(actor, t, side):
        u = (t + T0 - 0.0425) / 0.4875 / k["beat"]; q = abs(math.sin(PI * u)) ** 0.75; amp = k["gap"] * (0.85 + 0.15 * math.sin(1.13 * t + k["phase"]))
        return actor.torso_point(np.array([s * (0.50 + amp * q), k["y"] + 0.10 * q + s * 0.05, 1.42 - 0.10 * q]), t)
    return f


for n, k in WHO.items():
    a = kids[n] = Actor(0, 0, 0, 0, sit=False, breathe=k["breathe"], phase=k["phase"]); a.clock = T0
    for s in "lr":
        a.h[s].k = [(-1e9, clap(k, s), "step")]; a.f[s].k = [(-1e9, under(0.08, 0.05 if s == "l" else -0.05), "step")]
    for i in range(int((END + 1) / 0.4875 / 2) + 2):             # they bounce along, the little one more
        n0 = 65 + 2 * i; g = 0.045 if n == "noob" else 0.075; a.go(BG(n0), BG(n0 + 1), "sine", tilt=g, rooty=-0.02); a.go(BG(n0 + 1), BG(n0 + 2), "sine", tilt=-g, rooty=-0.02)
    a.keys(-1, "step", lean=0.05, hy=0.30, hp=-0.16)
nb, br = kids["noob"], kids["bro"]
nb.go(BG(70.3), BG(70.9), hy=-0.38, hp=0.08); nb.go(BG(71.9), BG(72.5), hy=0.30, hp=-0.16)      # he looks down at his brother, who looks up at him; back to the two
br.go(BG(70.7), BG(71.2), hy=0.55, hp=-0.22); br.go(BG(72.0), BG(72.6), hy=0.32, hp=-0.20)
for i in range(3):                                               # the little one hops
    t = BG(73 + i); br.go(t, t + 0.13, "out", py=0.34); br.go(t + 0.13, t + 0.28, "in", py=0.0)


def placed(rig, k):
    """The boys are animated full size round 0: brought to their place, turn and size."""
    v = np.array(rig["v"]).reshape(-1, 41); c, s = math.cos(k["yaw"]), math.sin(k["yaw"]); x, y, z = (v[:, i].copy() * k["scale"] for i in range(3))
    v[:, 0] = k["at"][0] + c * x + s * z; v[:, 1] = k["at"][1] + y; v[:, 2] = k["at"][2] - s * x + c * z; v[:, 3] += k["yaw"]; return {**rig, "v": [round(float(q), 4) for q in v.ravel()]}


# ============================================================ camera: rests on the match-cut place through the fade, then OrbitControls swings it round
CAM0 = dip.cam((0, 0, 0)); cam = lambda n, pos, target, fov, ease="quad": {"t": BG(n), "pos": list(pos), "target": list(target), "fov": fov, "ease": ease}
shots = [
    {"start": 0.0, "keys": [cam(60, *CAM0), cam(66.9, *CAM0), cam(69.3, [-2.9, 4.3, -10.1], [1.45, 2.75, 1.7], 69), cam(71, [-3.4, 4.4, -10.0], [1.5, 2.75, 1.7], 69)], "handheld": 0, "sway": 0},
    {"start": BG(69.9), "keys": [cam(69.9, [1.6, 3.2, -6.6], [3.75, 2.55, 0.8], 47), cam(72.6, [3.7, 3.0, -6.7], [3.85, 2.55, 0.8], 46, "sine")], "focus": "noob"},
    {"start": BG(72.6), "keys": [cam(72.6, [2.4, 4.0, -10.4], [1.45, 2.9, 1.7], 76), cam(77.4, [-1.2, 3.7, -10.4], [1.40, 2.9, 1.7], 75, "sine")]},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.6, "sway": 0.08, "follow": False, "focus": "mom", "require": ["dad", "mom", "noob", "bro"], "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]
for s, k in zip(shots, damped([(s["start"], e["start"] if e else END, keyed(s.pop("keys")), s["start"] > 0) for s, e in zip(shots, [*shots[1:], None])], damping=0.08)):
    s.update(camKeys=k, pos=k[0]["pos"], target=k[0]["target"], fov=k[0]["fov"])

RIG = {n: a.bake(END + 0.1, FPS) for n, a in (("dad", dad), ("mom", mom), ("noob", nb), ("bro", br))}
for n, k in WHO.items():
    RIG[n] = placed(RIG[n], k)
PROPS.append(home_set.remote(rem.bake(END + 0.1, FPS)))
base = {"bob": False, "autoWalk": False}
chars = {"dad": {**cast.dad(), "face": "dad_smug", "position": [-0.35, dip.FY, 2.9], "rotationY": PI, **base, "rig": RIG["dad"]}, "mom": {**cast.mom(), "face": "happy_pink", "position": [-0.55, dip.FY, 0.95], "rotationY": PI, **base, "rig": RIG["mom"]},
         "noob": {**cast.noob(), "face": "happy", "position": WHO["noob"]["at"], "rotationY": WHO["noob"]["yaw"], "scale": 0.80, "headScale": 1.1, "faceY": 0.12, **base, "rig": RIG["noob"]},
         "bro": {"outfit": False, "face": "happy", "colors": {"head": SK, "arms": SK, "torso": "#FFFFFF", "legs": "#3F5E8C"}, "accessories": ["redCap"], "position": WHO["bro"]["at"], "rotationY": WHO["bro"]["yaw"], "scale": 0.68, "headScale": 1.18, **base, "rig": RIG["bro"]}}
rnd = np.random.default_rng(9); tk, t = [], -0.2
while t < END:
    tk.append({"t": round(t, 3), "intensity": round(0.95 + 0.2 * float(rnd.uniform(-1, 1)), 3), "color": "#FFD27A"}); t += float(rnd.uniform(0.16, 0.34))
script = {
    "fps": FPS, "duration": END, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "title": "Mom and dad backstory", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": [], "actions": [], "shots": shots, "environment": home_set.ENV, "lightingOverrides": {**home_set.EVE, **home_set.LOOK},
    "lights": home_set.HA["lights"] + [{"pos": [0.0, 5.2, -5.5], "color": "#FFD27A", "intensity": 0.9, "range": 22, "keys": tk}], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": END, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T0), "-i", os.path.join(HERE, "..", "song.mp3"), "-vn", "-t", str(END), "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
for n, k in WHO.items():                                        # do the hands meet?
    d = [np.linalg.norm(kids[n].hand_frame("l", t)[0] - kids[n].hand_frame("r", t)[0]) for t in np.arange(0, 2, 1 / 60)]; print(f"  {n}: hands {min(d):.2f} .. {max(d):.2f} apart (they touch at 1)")
print("cuts:", [round(s["start"], 2) for s in shots], "starts at", T0, "ends", END)
