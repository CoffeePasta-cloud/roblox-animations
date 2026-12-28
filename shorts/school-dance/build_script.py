"""School's out: everybody walks home, the noob hop-dances away from us toward the school gate, two boys chat there.

Music-led, no voice, one handheld camera in the school doorway, behind him. The song is 112 BPM (beat 0.5357 s). The dance is a 4-beat loop
(2.14 s in the reference clip); the video is one shot of two loops, 8 beats = 4.29 s, from the same place in the song as the reference clip.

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
N = 1                                                           # shots; more = the same camera again after a hard cut, with other students
CUT = [round(i * BAR2, 4) for i in range(N + 1)]                # just ahead of the beat, like the loop point of the clip
DUR = round(N * BAR2, 3)

PROPS, Y = school_yard(gate=19.0, sun=(-0.17, -0.215, -0.96)); G = Y["gate"]
# the camera stands inside the school doors: the front wall goes, a doorway seen from the hall takes its place
PROPS = [p for p in PROPS if not (p["pos"][2] < -4.4 and p["pos"][1] > 0.2)]
DZ, DX0, DX1, DH = -5.9, -4.6, -0.05, 8.2                        # door line, its two sides, its height
for x0, x1 in ((DX0 - 6, DX0), (DX1, DX1 + 9)):
    PROPS.append({"size": [x1 - x0, 14, 0.5], "pos": [(x0 + x1) / 2, 7, DZ - 0.6], "color": "#4A3230"})
PROPS += [{"size": [DX1 - DX0 + 0.1, 5.8, 0.44], "pos": [(DX0 + DX1) / 2, DH + 3.2, DZ - 0.6], "color": "#4A3230"},
          {"size": [DX1 - DX0 + 0.2, 0.36, 0.8], "pos": [(DX0 + DX1) / 2, DH + 0.12, DZ - 0.6], "color": "#1B3F49"},
          *[{"size": [0.24, DH, 0.7], "pos": [x, DH / 2, DZ - 0.6], "color": "#1B3F49"} for x in (DX0 + 0.1, DX1 - 0.1)]]
SOLID = [p for p in PROPS if not p.get("model")]
bad = zfight_check(SOLID)
print(f"z-fighting pairs: {len(bad)}")
for ia, ib, d, w in bad[:12]:
    print("  ", SOLID[ia]["size"], SOLID[ia]["pos"], "|", SOLID[ib]["size"], SOLID[ib]["pos"], d, w)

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
STEP = 1.7                                                      # studs per hop
RUN = 8 * STEP                                                  # studs a shot
Z0 = 1.0                                                        # just out of the doors
# the others, scattered: (x, z ahead of him, speed, sideways drift). + x = screen left. The right side is left open for the two who chat at the gate
STAGE = [dict(z=Z0, x=0.7, who={
    "s0": (5.3, -2.4, 2.4, 0.3), "s7": (7.0, 3.0, 2.5, -0.5), "s2": (6.3, 9.4, 2.7, 0.3), "s6": (1.6, 10.2, 2.7, 0.7), "s4": (4.2, 14.6, 2.4, 0.8),
    "s8": (8.6, 28.0, 2.4, 2.0), "s9": (6.0, 22.0, 2.6, 3.0), "s5": (-0.4, 25.5, 2.5, 1.0)})]
# two boys stopped at the gate for a chat, half turned to us: (x, z, yaw)
CHAT = {"s1": (-3.2, G - 2.6, math.atan2(-1, -0.45)), "s3": (-6.1, G - 2.9, math.atan2(1, -0.45))}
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
A += [{"char": "s1", "anim": "talk", "start": -0.5, "end": 2.2, "fade": 0.3}, {"char": "s3", "anim": "crossArms", "start": -0.5, "end": 1.9, "fade": 0.3}, {"char": "s3", "anim": "nod", "start": 0.5, "end": 1.3, "fade": 0.2, "only": ["headPitch"]},
      {"char": "s3", "anim": "talk", "start": 1.9, "end": 9, "fade": 0.3}, {"char": "s1", "anim": "laugh", "start": 2.5, "end": 3.7, "fade": 0.25, "only": ["lean", "headPitch", "lArmP", "rArmP"]}, {"char": "s1", "anim": "hips", "start": 3.5, "end": 9, "fade": 0.3},
      {"char": "s1", "face": "cool_ooh", "start": 0.0, "end": 2.1}, {"char": "s1", "face": "laugh", "start": 2.5, "end": 3.7}, {"char": "s3", "face": "talk", "start": 1.95, "end": 9}]
A.append(hop_dance(BEAT0, BEAT, 8 * N))
for k in range(8 * N):                                          # the wide-eyed look every time he throws his head to the side
    if k % 4 in (1, 2):
        A.append({"char": "noob", "face": "shocked", "start": round(BEAT0 + k * BEAT + 0.08, 4), "end": round(BEAT0 + (k + 1) * BEAT - 0.08, 4)})

# ============================================================ petals coming down round him, a fresh handful for every shot
from scipy.spatial.transform import Rotation as Rot  # noqa: E402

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
# the one camera: held by hand in the school doorway, looking out at the gate, a little to one side of him; it turns a touch with him
CAM = {"pos": [-3.2, 4.5, DZ - 5.6], "target": [1.9, 6.4, G], "endTarget": [0.1, 6.4, G], "fov": 66, "moveEase": "quad"}
BLOOM = {"bloom": {"threshold": 0.7, "weight": 0.55}, "glow": 0.45}      # soft golden-hour bloom
Y["light"].update(BLOOM)
shots = [{"start": CUT[i], "focus": "noob", "require": list(STAGE[i]["who"]), "in": "cut", "type": "medium", "move": "static", "follow": False, "handheld": 1, **CAM,
          "light": {**Y["light"], **Y["into_sun"], **BLOOM}} for i in range(N)]
PROPS = [p for p in PROPS if p["pos"][2] + max(p["size"]) / 2 > CAM["pos"][2] - 4]      # nothing behind the camera is ever seen, and the sun is in front

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "charFlat": 0.5, "outfitFloor": "#3B4970",
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots,
    "environment": Y["env"], "lightingOverrides": Y["light"], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": [], "beats": [round(BEAT0 + k * BEAT, 3) for k in range(8 * N)]}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(SONG_AT), "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.03}:d=0.03", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
print("cuts:", ", ".join(f"{c:.2f}" for c in CUT), "|", len(PROPS), "props")
if bad:
    sys.exit(1)
