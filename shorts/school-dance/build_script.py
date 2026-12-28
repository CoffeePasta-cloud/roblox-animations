"""School's out: everybody walks home, the noob hop-dances all the way from the school doors to the gate.

Music-led, no voice. The song is 112 BPM (beat 0.5357 s). The dance is a 4-beat loop (2.14 s in the reference clip); every shot holds two loops,
8 beats = 4.29 s, and cuts hard on the bar. 8 shots = 34.3 s, the same stretch of the song as the reference clip.

Run (from the repo root; needs numpy, scipy):
  python3 tools/make_school_props.py <bold font.ttf>            # once: trees, backpack, signs
  python3 shorts/school-dance/build_script.py && scripts/render-parallel.sh shorts/school-dance"""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters.dance import hop_dance, hop_moves  # noqa: E402
from sets.school_yard import school_yard  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
SONG_AT, BEAT0, BEAT = 0.117, 0.051, 0.5357                     # where the clip starts in the song, the first beat after that, one beat
BAR2 = 8 * BEAT                                                 # one shot: two dance loops
N = 8
CUT = [round(i * BAR2, 4) for i in range(N + 1)]                # just ahead of the beat, like the loop point of the clip
DUR = round(N * BAR2, 3)

PROPS, Y = school_yard(); G = Y["gate"]
bad = zfight_check([p for p in PROPS if not p.get("model")])
print(f"z-fighting pairs: {len(bad)}")
for ia, ib, d, w in bad[:12]:
    print("  ", PROPS[ia]["size"], PROPS[ia]["pos"], "|", PROPS[ib]["size"], PROPS[ib]["pos"], d, w)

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
chars = {"noob": {"outfit": "maleStudent", "accessories": ["scarf"], "position": [0, 0, 0], "autoWalk": False, "bob": False}}
for k, v in CAST.items():
    chars[k] = {**v, "position": [60, 0, -40], "bob": False}

# ============================================================ where everybody is in each shot: the noob's start z, then {student: (x, z ahead of him)}
STEP = 2.45                                                     # studs per hop
RUN = 8 * STEP                                                  # 19.6 studs a shot
WALK = 2.7                                                      # the others: a calm walk, studs/s
L1, L2, R1, R2 = 5.4, 7.2, -5.4, -7.2                           # lanes (+ = screen left when we look at the gate)
STAGE = [
    dict(z=-1.5, x=0.0, who={"s0": (L1, 1.5), "s1": (R1, 4.0), "s2": (L1, 10.0), "s3": (R1, 12.0), "s4": (R1, -1.5), "s5": (L2, 5.8)}),
    dict(z=17, x=0.0, who={"s0": (L1, 5.5), "s1": (R1, 8.0), "s2": (L1, 13.0), "s3": (R1, 16.5), "s6": (L2, 9.0), "s7": (R2, 12.0), "s4": (L1, 22), "s9": (R1, 25)}),
    dict(z=35, x=0.4, who={"s4": (R1, 2.0), "s5": (R2, 6.0), "s2": (R1, 9.5), "s8": (R2, 13.5), "s3": (R1, 17), "s0": (L2, -6)}),
    dict(z=50, x=0.0, who={"s6": (L1, 9.0), "s7": (R1, 12.0), "s8": (L1, 16.0), "s9": (R1, 20.0), "s1": (L2, 13.0), "s0": (R2, 16.0), "s3": (L1, 24), "s5": (R1, 28)}),
    dict(z=66, x=0.6, who={"s1": (L1, -4.0), "s0": (R1, -1.0), "s2": (R1, 5.0), "s9": (L1, 3.0), "s4": (R2, 1.5), "s7": (L2, 0.5)}),
    dict(z=84, x=0.0, who={"s0": (L1, 0.5), "s1": (R1, 3.5), "s2": (L1, 6.5), "s3": (R1, 9.0), "s4": (L2, 3.8), "s5": (R2, 6.6), "s6": (L1, 12.5), "s7": (R1, 15.0), "s8": (L2, 10.0), "s9": (R2, 12.5)}),
    dict(z=G - 19, x=0.0, who={"s6": (L1, 3.0), "s7": (R1, 5.5), "s8": (L1, 9.5), "s9": (R1, 12.0), "s0": (R1, -1.0), "s1": (L1, -3.5), "s2": (L1, 14.0)}),
    dict(z=G - 17, x=-0.2, who={"s2": (L1, 4.0), "s3": (R1, 6.5), "s4": (L1, 11.0), "s5": (R1, 13.5), "s6": (L1, 18.0), "s9": (R1, 20.5)}),
]
moves, A = [], []
for i, st in enumerate(STAGE):
    t, end = CUT[i], CUT[i + 1]
    a, b = [st["x"], st["z"]], [st["x"], st["z"] + RUN]
    moves.append({"char": "noob", "t": round(t - 0.004, 4), "pos": a, "yaw": 0, "ease": "step"})
    moves += [m for m in hop_moves(t + BEAT0, BEAT, 8, a, b) if m["t"] < end - 0.006]
    for sid in CAST:                                            # everyone on stage walks straight on at one steady speed
        x, dz = st["who"].get(sid, (60 + 4 * int(sid[1]), -60 - st["z"]))
        z = st["z"] + dz; v = WALK * (1 + 0.03 * ((int(sid[1]) * 7) % 3 - 1) * 0.5)
        moves += [{"char": sid, "t": round(t - 0.004, 4), "pos": [x, round(z, 3)], "yaw": 0, "ease": "step"},
                  {"char": sid, "t": round(end - 0.006, 4), "pos": [x, round(z + (v * BAR2 if sid in st["who"] else 0), 3)], "yaw": 0, "faceDir": False, "ease": "linear"}]
A.append(hop_dance(BEAT0, BEAT, 8 * N))
for k in range(8 * N):                                          # the wide-eyed look every time he throws his head to the side
    if k % 4 in (1, 2):
        A.append({"char": "noob", "face": "shocked", "start": round(BEAT0 + k * BEAT + 0.08, 4), "end": round(BEAT0 + (k + 1) * BEAT - 0.08, 4)})

# ============================================================ petals coming down round him, a fresh handful for every shot
from scipy.spatial.transform import Rotation as Rot  # noqa: E402

RP = random.Random(4)
for i, st in enumerate(STAGE):
    for _ in range(34):
        x, zz, y0 = RP.uniform(-9, 9), st["z"] + RP.uniform(-6, RUN + 12), RP.uniform(3, 15)
        vy, f, amp, ph, w = RP.uniform(0.9, 1.7), RP.uniform(0.35, 0.7), RP.uniform(0.25, 0.6), RP.uniform(0, 6.3), [RP.uniform(-2.5, 2.5) for _ in range(3)]
        v = []
        for k in range(int(BAR2 * 20) + 3):
            t = k / 20; g = 2 * PI * f * t + ph
            v += [round(float(c), 3) for c in (x + amp * math.sin(g) - 0.7 * t, max(0.09, y0 - vy * t), zz + 0.5 * amp * math.cos(g), *Rot.from_euler("xyz", [w[0] * t + ph, w[1] * t, 0.6 * math.sin(g)]).as_quat())]
        PROPS.append({"size": [0.34, 0.05, 0.26], "pos": v[:3], "model": "/assets/props/petal.glb", "scale": round(RP.uniform(0.8, 1.3), 2), "noContact": True, "noShadow": True,
                      "show": [round(CUT[i] - 0.002, 4), round(CUT[i + 1] - 0.002, 4)], "bake": {"t0": CUT[i], "fps": 20, "v": v}})

# ============================================================ shots
def shot(i, **kw):
    return {"start": CUT[i], "focus": "noob", "require": list(STAGE[i]["who"]), "in": "cut", "type": "medium", "move": "static", "moveEase": "linear", "follow": False, "handheld": 0.22, **kw}


z = [s["z"] for s in STAGE]
SUNWARD = {"light": Y["into_sun"]}; LIT = {"light": Y["light"]}     # looking at the gate / looking back at the school
shots = [
    # 1 out of the school doors, straight at us; the camera backs away
    shot(0, pos=[2.8, 2.9, z[0] + 15.0], target=[0.1, 6.6, z[0]], endPos=[2.2, 2.9, z[0] + RUN + 13.5], endTarget=[0.1, 6.6, z[0] + RUN], fov=58, **LIT),
    # 2 the reference framing: from behind, he hops away from us
    shot(1, pos=[-0.3, 4.2, z[1] - 9.6], target=[-0.1, 4.8, z[1] + 12], endPos=[-0.3, 4.2, z[1] - 8.2], endTarget=[0.0, 4.6, z[1] + 14], fov=58, **SUNWARD),
    # 3 three-quarter front, running along with him
    shot(2, pos=[7.4, 3.2, z[2] + 11.0], target=[0.2, 4.3, z[2] + 0.2], endPos=[6.4, 3.2, z[2] + RUN + 11.0], endTarget=[0.2, 4.3, z[2] + RUN + 0.2], fov=54, **LIT),
    # 4 behind him, low, keeping up
    shot(3, pos=[-1.8, 1.7, z[3] - 10.6], target=[0.0, 5.0, z[3] + 3], endPos=[-1.2, 1.7, z[3] + RUN - 10.6], endTarget=[0.0, 5.0, z[3] + RUN + 3], fov=58, **SUNWARD),
    # 5 low on the ground, he comes to us
    shot(4, pos=[-1.5, 1.2, z[4] + RUN + 8.6], target=[0.4, 4.4, z[4] + 8], endPos=[-1.5, 1.2, z[4] + RUN + 9.6], endTarget=[0.4, 4.7, z[4] + 8], fov=56, **LIT),
    # 6 from above: the whole crowd going home
    shot(5, pos=[3.4, 13.5, z[5] - 11.5], target=[0, 2.6, z[5] + 9.5], endPos=[2.6, 13.0, z[5] - 2.5], endTarget=[0, 2.6, z[5] + 19], fov=58, **LIT),
    # 7 from the street, through the gate
    shot(6, pos=[1.2, 3.0, G + 28.0], target=[0, 7.4, G - 6], endPos=[0.8, 3.0, G + 20.0], endTarget=[0, 6.2, G - 6], fov=60, **LIT),
    # 8 out through the gate, into the sun
    shot(7, pos=[0.7, 3.2, z[7] - 9.4], target=[0, 6.9, z[7] + 16], endPos=[0.6, 3.2, z[7] - 8.4], endTarget=[0, 6.9, z[7] + 17], fov=62, **SUNWARD),
]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "charFlat": 0.5, "outfitFloor": "#3B4970",
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots,
    "environment": Y["env"], "lightingOverrides": Y["light"], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": [], "beats": [round(BEAT0 + k * BEAT, 3) for k in range(8 * N)]}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(SONG_AT), "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.5}:d=0.5", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
print("cuts:", ", ".join(f"{c:.2f}" for c in CUT), "|", len(PROPS), "props")
if bad:
    sys.exit(1)
