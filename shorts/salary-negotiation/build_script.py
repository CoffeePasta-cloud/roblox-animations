"""Salary negotiations be like: the noob (candidate) and a man in a black suit (interviewer) across a desk.

The sound is the user's own clip (sounds/original.m4a: voices + music, untouched). Hard cuts only, on the song's beat (0.5454 s).
The first shot is locked off; from the cut where the music starts, every shot creeps in and slowly rolls.

Run: .venv/bin/python shorts/salary-negotiation/build_script.py   then   scripts/render-parallel.sh shorts/salary-negotiation
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from zfight import zfight_check  # noqa: E402
from characters import cast  # noqa: E402
from sets import office  # noqa: E402
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location("fm", os.path.join(ROOT, "tools", "face-mix.py")); fm = importlib.util.module_from_spec(_s); _s.loader.exec_module(fm)

PI, DUR = math.pi, 45.6
B = lambda k: round(2.92 + 0.5454 * k, 3)     # beat k of the song (kick)
I, N = "boss", "noob"

# ---------------------------------------------------------------- lines (word times measured on the clip)
LINES = [
    (I, "What's@0.18 your@0.42 salary@0.56 expectation?@0.86-1.45"),
    (N, "What's@5.14 your@5.32 budget?@5.42-5.78"),
    (I, "We@6.98 don't@7.14 have@7.3 a@7.44 budget.@7.5-7.92"),
    (N, "What's@10.56 the@10.72 market@10.84 rate?@11.1-11.48"),
    (I, "A@13.14 little@13.22 down@13.42 at@13.74 the@13.88 moment.@14.02-14.45"),
    (N, "I@17.92 believe@18.08 I@18.38 bring@18.5 a@18.72 lot@18.86 to@19.04 the@19.18 table.@19.3-19.82"),
    (I, "Possibly.@21.92-22.4 But@22.98 it's@23.1 a@23.24 pretty@23.3 standard@23.48 role.@23.86-24.25"),
    (N, "I@27.1 want@27.22 to@27.36 get@27.48 back@27.64 to@27.84 you@27.96 on@28.14 this.@28.28-28.68"),
    (I, "Well,@29.74-30.0 we'd@30.36 much@30.62 rather@30.78 have@31.04 an@31.24 initial@31.38 number.@31.7-32.16"),
    (I, "What's@36.6 your@36.74 current@36.84 salary?@37.04-37.5"),
    (N, "Can't@39.3 say.@39.58-39.85 Signed@40.4 an@40.62 NDA.@40.76-41.28"),
]
lines = []
for c, s in LINES:
    ws = []
    for tok in s.split():
        w, t = tok.split("@"); a, _, e = t.partition("-"); ws.append({"w": w, "start": float(a), "end": float(e) if e else None})
    for a, b in zip(ws, ws[1:]):
        a["end"] = a["end"] or b["start"]
    lines.append({"char": c, "text": " ".join(w["w"] for w in ws), "start": ws[0]["start"], "end": ws[-1]["end"], "words": ws})

# ---------------------------------------------------------------- faces: each mood shut and open (eyes of one face, mouth of another)
FD = os.path.join(HERE, "faces"); os.makedirs(FD, exist_ok=True)
M = os.path.join(ROOT, "assets/faces/mouths/")
MIX = {"smug_shut": ("smug", "neutral", {}), "smug_talk": ("smug", "talk", {}), "smug_grin": ("smug", M + "grin_open.png", {"mouth_scale": .9}),
       "angry_shut": ("angry", "neutral", {}), "angry_talk": ("angry", M + "dome_open.png", {}),
       "nerv_shut": ("nervous", M + "wavy.png", {}), "nerv_talk": ("nervous", "talk", {}),
       "grin": ("neutral", M + "grin_open.png", {}), "curve": ("neutral", "smug", {}), "blink_smug": ("flat", "neutral", {}),
       "scared_shut": ("scared", "neutral", {}), "scared_talk": ("scared", "talk", {})}
for k, (e, m, kw) in MIX.items():
    fm.mix(os.path.join(FD, k + ".png"), e, m, **kw)
FACES = {k: f"/shorts/salary-negotiation/faces/{k}.png" for k in MIX}

A = []


def face(c, name, a, b):
    A.append({"char": c, "face": name, "start": round(a, 3), "end": round(b, 3)})


def blink(c, *ts):
    for t in ts:
        face(c, "flat", t, t + 0.13)


def seat(c, a, b, fi=0.3, fo=0.3, osc=None, **p):
    ln = p.get("lean", 0)
    p = {**p, "lLegP": round(PI / 2 + ln, 4), "rLegP": round(PI / 2 + ln, 4)}      # legs stay flat on the seat when he leans
    for k in ("lArmP", "rArmP"):
        if p.get(k) == DESK:
            p[k] = round(DESK + 1.7 * ln, 4)                                        # hands stay on the desk
    A.append({"char": c, "anim": "seat", "start": round(a, 3), "end": round(b, 3), "fadeIn": fi, "fadeOut": fo, "p": p, **({"osc": osc} if osc else {})})


# ---------------------------------------------------------------- base poses: boss's hands joined on the desk, noob's arms down by his lap
DESK = 1.53   # arm pitch with the hand resting on the desk
BP = dict(lArmP=DESK, rArmP=DESK, lArmX=-0.45, rArmX=0.45, lArmZ=0.12, rArmZ=0.12, lean=0.03)
NP = dict(lArmP=0.42, rArmP=0.42, lArmR=0.03, rArmR=0.03, lean=0.0)
b = lambda **k: {**BP, **k}
n = lambda **k: {**NP, **k}
seat(I, -1, 99, .01, .01, **BP)
seat(N, -1, 99, .01, .01, **NP)
ND = {**NP, "lArmP": DESK, "rArmP": DESK}          # noob with his hands on the desk: swapped in on a cut (arms never pass through the desk)
nd = lambda **k: {**ND, **k}

# cuts (hard, on the beat). None = the first shot ends where the music starts
C = [0, 2.43, B(6), B(10), B(17), B(23), B(26), B(32), B(40), B(48), B(54), B(58), B(64), B(71), B(75)]

for q in ((3, 5), (8, 9)):
    seat(N, C[q[0]], C[q[1]], .001, .001, **ND)
# 1 boss asks
seat(I, 0.05, 2.6, .15, .3, **b(headRoll=0.07, lean=0.1, headPitch=-0.02))
blink(I, 1.8)
# 2 noob stares... narrows his eyes, leans in: "What's your budget?"
blink(N, 3.3, 4.2)
face(N, "smug_shut", 4.45, 5.12); face(N, "smug_talk", 5.12, 5.8); face(N, "smug_shut", 5.8, C[3] + 1.0)
seat(N, 4.4, C[3], .5, .001, **n(lean=0.13, headRoll=-0.08, headPitch=0.03))
# 3 boss: "We don't have a budget."
blink(I, 6.55)
seat(I, 6.95, 8.6, .15, .3, **b(headPitch=-0.05, headRoll=-0.05), osc=[["headYaw", 0.13, 9.5, 0]])
# 4 noob thinks, looks up and away, then "What's the market rate?"
seat(N, 9.0, 10.5, .35, .25, **nd(headYaw=0.38, headPitch=-0.16, headRoll=0.08), osc=[["rArmP", 0.05, 11.5, 0]])
blink(N, 9.1, 10.35)
face(N, "smug_talk", 10.54, 11.52); face(N, "smug_shut", 11.52, 15.6)
seat(N, 10.4, 12.1, .2, .2, **nd(lean=0.1, headRoll=0.1, rArmP=1.8, rArmR=0.2))
# 5 boss looks away, nervous: "A little down at the moment."
face(I, "nerv_shut", 12.0, 13.1); face(I, "nerv_talk", 13.1, 14.5); face(I, "nerv_shut", 14.5, 15.6)
seat(I, 12.35, 13.2, .3, .2, **b(headYaw=-0.42, headPitch=0.03, lean=0.06))
seat(I, 13.05, 15.2, .2, .3, **b(headYaw=0.05, headRoll=0.1, lArmP=1.95, lArmX=0, lArmR=0.3, lArmZ=0), osc=[["lArmP", 0.1, 9, 0]])
# 6 over the noob's shoulder: both stare. 7 noob: "I believe I bring a lot to the table."
blink(I, 16.3)
face(N, "curve", 16.9, 17.9); face(N, "grin", 17.9, 19.9); face(N, "curve", 19.9, 20.6)
seat(N, 17.75, 19.35, .25, .001, **n(lArmP=0.3, rArmP=0.3, lArmZ=-0.48, rArmZ=-0.48, lArmR=1.35, rArmR=1.35, headPitch=-0.06, lean=0.03), osc=[["headRoll", 0.05, 6, 0]])
seat(N, 18.75, 19.35, .22, .001, **n(lArmP=2.3, rArmP=2.3, lArmZ=-0.48, rArmZ=-0.48, lArmR=0.35, rArmR=0.35, lean=-0.02, headPitch=-0.05))
seat(N, 19.2, C[7], .14, .001, **nd(lean=0.1, headPitch=0.05))          # both hands down on "table"
# 8 boss: "Possibly. ... But it's a pretty standard role."
face(I, "smug_shut", 20.9, 21.9); face(I, "smug_talk", 21.9, 22.45); face(I, "smug_shut", 22.45, 22.96); face(I, "smug_talk", 22.96, 24.3); face(I, "smug_shut", 24.3, 24.9)
seat(I, 20.9, 22.8, .4, .3, **b(headRoll=-0.16, headPitch=-0.05, lean=-0.03))
seat(I, 22.7, 24.9, .3, .3, **b(headRoll=0.1, rArmP=1.75, rArmX=0, rArmR=0.4, rArmZ=0, headPitch=0.02), osc=[["rArmP", 0.08, 7, 0], ["headYaw", 0.05, 5, 0]])
# 9 noob sweats: "I want to get back to you on this."
face(N, "nerv_shut", 24.6, 27.08); face(N, "nerv_talk", 27.08, 28.72); face(N, "nerv_shut", 28.72, 29.4)
seat(N, 25.1, 25.95, .3, .25, **nd(headYaw=0.4, headPitch=0.02)); seat(N, 25.8, 26.8, .25, .25, **nd(headYaw=-0.4, headPitch=0.02))
seat(N, 26.8, C[9], .25, .001, **nd(rArmP=1.95, rArmR=0.3, lean=-0.03, headRoll=0.08), osc=[["rArmP", 0.07, 8, 0]])
# 10 boss: "Well, we'd much rather have an initial number." taps the desk
face(I, "angry_talk", 30.3, 32.2)
seat(I, 29.6, 30.4, .15, .2, **b(headRoll=0.12, headPitch=-0.05))
seat(I, 30.25, 32.6, .2, .3, **b(lean=0.13, headPitch=-0.02, rArmP=1.95, rArmX=0.15), osc=[["rArmP", 0.17, 11.5, 0]])
# 11 noob, extreme close-up, frozen. 12 boss leans in slowly: "What's your current salary?"
face(N, "scared_shut", 32.2, 39.28); blink(N, 33.4, 33.75)
face(I, "angry_shut", 34.4, 36.58); face(I, "angry_talk", 36.58, 37.55); face(I, "angry_shut", 37.55, 41.7)
seat(I, 34.6, 41.5, 1.9, .2, **b(lean=0.2, headPitch=-0.12, lArmP=DESK, rArmP=DESK))
# 13 noob: looks aside, straightens up: "Can't say." ... "Signed an NDA."
seat(N, 38.1, 39.0, .25, .25, **n(headYaw=-0.4)); 
face(N, "smug_talk", 39.28, 39.9); face(N, "smug_shut", 39.9, 40.38); face(N, "smug_talk", 40.38, 41.32); face(N, "smug_grin", 41.32, 46)
seat(N, 39.0, 40.25, .2, .25, **n(headPitch=-0.05, lean=-0.03), osc=[["headYaw", 0.2, 10, 0]])
seat(N, 40.15, 46, .25, .3, **n(lArmP=0.3, rArmP=0.3, lArmR=0.95, rArmR=0.95, headRoll=0.1, lean=-0.04, headPitch=-0.06))
# 14 boss's face: nothing. blink. blink. 15 over his shoulder: the noob, very pleased
blink(I, 42.5, 42.85)

# ---------------------------------------------------------------- camera: every shot placed; from the 2nd on a steady creep in + slow roll
HEAD_Y = 5.0
RATE, ROLL = 0.27, 0.75      # studs/s toward the face, degrees/s of roll


def shot(i, who, ang=0, d=5.4, h=0.0, aim=-0.55, fov=56, sgn=1, **kw):
    """Camera in front of `who`, `ang` degrees off his axis; `aim`: studs below the head it looks at."""
    z, s = (office.BOSS[2], 1) if who == I else (office.CAND[2], -1)
    L = (C + [DUR])[i + 1] - C[i]
    a = math.radians(ang)
    at = lambda q: [round(q * math.sin(a), 3), round(HEAD_Y + h * q / d, 3), round(z + s * q * math.cos(a), 3)]
    d1 = d - (RATE * L if i else 0)
    q = {"start": C[i], "type": "medium", "focus": who, "pos": at(d), "endPos": at(d1), "target": [0, HEAD_Y + aim, z], "endTarget": [0, round(HEAD_Y + aim * (d1 / d) ** 1.4, 3), z], "fov": fov}
    if i:
        q["rollTo"] = round(sgn * ROLL * L, 2)
    return {**q, "hide": [N if who == I else I], **kw}


def free(i, focus, pos, target, k, fov, sgn=1, require=()):
    """A placed wide shot that creeps `k` studs toward its target."""
    L = (C + [DUR])[i + 1] - C[i]
    v = [t - p for t, p in zip(target, pos)]; l = math.hypot(*v)
    return {"start": C[i], "type": "medium", "focus": focus, "pos": pos, "endPos": [round(p + x / l * k, 3) for p, x in zip(pos, v)], "target": target, "fov": fov,
            "rollTo": round(sgn * ROLL * L, 2), "require": list(require)}


shots = [
    shot(0, I, 5, 5.5, 0.1),
    shot(1, N, -5, 5.5, 0.0, sgn=1),
    shot(2, I, -9, 5.2, -0.2, sgn=-1),
    shot(3, N, 10, 5.2, 0.2, sgn=-1),
    shot(4, I, 11, 5.2, 0.1, sgn=1),
    free(5, I, [2.3, 6.6, 8.6], [0.1, 4.4, -1.6], 0.6, 50, 1, (N,)),
    shot(6, N, -10, 5.3, -0.3, sgn=1),
    shot(7, I, -6, 5.2, -0.1, sgn=-1),
    shot(8, N, 6, 5.2, 0.1, sgn=1),
    shot(9, I, 9, 5.2, -0.3, sgn=1),
    shot(10, N, 0, 3.1, 0.0, aim=-0.12, fov=46, sgn=-1),
    shot(11, I, -4, 5.0, -0.2, sgn=1),
    shot(12, N, 7, 5.4, 0.0, sgn=-1),
    shot(13, I, 0, 3.0, 0.0, aim=-0.1, fov=48, sgn=1),
    free(14, N, [2.3, 6.7, -8.4], [0.0, 4.4, 1.6], 0.6, 46, -1, (I,)),
]
base = {"move": "static", "handheld": 0, "follow": False, "moveEase": "linear", "in": "cut"}

office.make_images()
PROPS = office.build(DUR)
SOLID = [p for p in PROPS if not p.get("decal")]
bad = zfight_check(SOLID)
print("z-fighting pairs:", len(bad))
for ia, ib, g, w in bad[:20]:
    print("  ", ia, ib, g, w, SOLID[ia]["size"], SOLID[ib]["size"])

script = {
    "fps": 60, "duration": DUR, "transitions": False, "autoFrame": False, "motionBlur": False, "handheld": 0, "ease": "quad",
    "captionStyle": "gneef", "mainCharacter": N, "faces": FACES, "propSpecular": 0.03,
    "lighting": "skit",
    "lightingOverrides": {"grade": {"globalSaturation": 5, "shadowsHue": 25, "shadowsDensity": 6, "highlightsHue": 40, "highlightsDensity": 8}, "ambient": 0.45, "ambientSky": "#F3EEE6", "ambientGround": "#B7A999", "key": 1.25, "keyColor": "#FFE9CC", "keyDir": [0.42, -0.5, 0.75],
                          "fill": 0.42, "fillColor": "#EEF1FA", "rim": 0.35, "shadowDarkness": 0.3, "exposure": 1.05, "vignette": 1.7, "grain": 2},
    "characters": {
        N: {**cast.noob(), "position": office.CAND, "rotationY": round(PI, 5), "autoWalk": False, "faceY": 0.1},
        I: {**cast.interviewer(), "position": office.BOSS, "rotationY": 0, "autoWalk": False},
    },
    "dialogue": [{"char": l["char"], "text": l["text"], "silent": True} for l in lines],
    "actions": A, "shots": [{**base, **s} for s in shots],
    "lights": [{"pos": [0, 9.5, 0], "color": "#FFF1DC", "intensity": 0.3, "range": 16}, {"pos": [0, 7, -9.5], "color": "#CFE2FF", "intensity": 0.35, "range": 14}],
    "props": PROPS,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
build = os.path.join(HERE, "build"); os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": lines}, open(os.path.join(build, "timeline.json"), "w"), indent=1)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(HERE, "sounds/original.m4a"), "-ar", "48000", "-t", str(DUR), os.path.join(build, "voice.wav")], check=True)
ts = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x * 1000) % 1000)
open(os.path.join(HERE, "salary-negotiation.srt"), "w").write("".join(f"{k}\n{ts(l['start'])} --> {ts(l['end'])}\n{l['text']}\n\n" for k, l in enumerate(lines, 1)))
print("cuts:", C, "| props:", len(PROPS))
