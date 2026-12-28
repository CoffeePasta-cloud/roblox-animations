"""Two scenes, one dance: the last school day before the holiday (across the yard to the gate), then home, where dinner is ready (from the small
hallway to the table; his sister looks up at him after a while).

Music-led, no voice. The song is 112 BPM (beat 0.5357 s), the dance a 4-beat loop (2.14 s in the reference clip). Each scene is one shot of two
loops, 8 beats = 4.29 s, with a hard cut on the bar, from the same place in the song as the clip. One handheld camera behind him, on his left.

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
from sets.home_dining import home_dining  # noqa: E402
from sets.school_yard import school_yard  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
SONG_AT, BEAT0, BEAT = 0.117, 0.051, 0.5357                     # where the clip starts in the song, the first beat after that, one beat
BAR2 = 8 * BEAT                                                 # one shot: two dance loops
N = 2                                                           # scenes: school, home
CUT = [round(i * BAR2, 4) for i in range(N + 1)]                # just ahead of the beat, like the loop point of the clip
DUR = round(N * BAR2, 3)

PROPS, Y = school_yard(gate=44.0, sun=(0.05, -0.215, -0.97), sun_at=(-4.5, 45, 428), sign=False); G = Y["gate"]
# the camera stands inside the school doors: the front wall goes, a doorway seen from the hall takes its place
PROPS = [p for p in PROPS if not (p["pos"][2] < -4.4 and p["pos"][1] > 0.2)]
DZ, DX0, DX1, DH = -5.9, 0.05, 4.6, 8.2                         # door line, its two sides, its height
for x0, x1 in ((DX0 - 9, DX0), (DX1, DX1 + 6)):
    PROPS.append({"size": [x1 - x0, 14, 0.5], "pos": [(x0 + x1) / 2, 7, DZ - 0.6], "color": "#4A3230"})
PROPS += [{"size": [DX1 - DX0 + 0.1, 5.8, 0.44], "pos": [(DX0 + DX1) / 2, DH + 3.2, DZ - 0.6], "color": "#4A3230"},
          {"size": [DX1 - DX0 + 0.2, 0.36, 0.8], "pos": [(DX0 + DX1) / 2, DH + 0.12, DZ - 0.6], "color": "#1B3F49"},
          *[{"size": [0.24, DH, 0.7], "pos": [x, DH / 2, DZ - 0.6], "color": "#1B3F49"} for x in (DX0 + 0.1, DX1 - 0.1)]]
HOX = 400.0; HOME, HA = home_dining(HOX)
bad = 0
for name, ps in (("school", PROPS), ("home", HOME)):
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
chars = {"noob": {"outfit": "maleStudent", "accessories": ["scarf"], "position": [0, 0, 0], "autoWalk": False, "bob": False}}
for k, v in CAST.items():
    chars[k] = {**v, "position": [60, 0, -40], "bob": False}
SIS = "#CC8E69"
chars["kid"] = {"outfit": False, "accessories": ["scarf"], "position": [HOX, 0, 20], "autoWalk": False, "bob": False}      # the noob at home: no uniform, only the scarf
chars["sister"] = {"outfit": "femaleStudent", "body": "female", "face": "cool", "faceY": 0.1, "colors": {"head": SIS, "arms": SIS, "skin": SIS, "torso": "#C2477A", "legs": "#2B2B30"},
                   "accessories": ["blackHair"], "position": list(HA["seat"][:3]), "rotationY": HA["seat"][3], "bob": False}

# ============================================================ where everybody is in each shot: the noob's start z, then {student: (x, z ahead of him)}
STEP = 1.7                                                      # studs per hop
RUN = 8 * STEP                                                  # studs a shot
Z0 = 1.0                                                        # just out of the doors
# the others, scattered: (x, z ahead of him, speed, sideways drift). + x = screen left. The left side is left open for the two who chat at the gate
STAGE = [dict(z=Z0, x=-0.7, who={
    "s0": (6.5, -1.6, 2.5, 0.0), "s7": (7.3, 6.2, 2.4, 0.0), "s2": (-5.6, 2.8, 2.7, 0.3), "s6": (-2.9, 10.5, 2.7, -0.5), "s4": (1.0, 14.6, 2.5, 0.4),
    "s9": (-5.2, 19.5, 2.6, 0.6), "s5": (2.0, 27.0, 2.4, 0.0), "s8": (-1.8, 32.0, 2.5, -1.0)})]
# two boys stopped at the gate for a chat, half turned to us: (x, z, yaw)
CHAT = {"s3": (4.0, G - 2.6, math.atan2(1, -0.45)), "s1": (6.8, G - 2.9, math.atan2(-1, -0.45))}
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
A += hop_dance(BEAT0, BEAT, 8)
# ============================================================ home: down the hallway to the table; the sister looks up after a while
KX, KZ, KSTEP, KY = HOX - 4.0, 18.9, 1.4, 0.1                     # KY = the floor boards' height
moves.append({"char": "kid", "t": -1, "pos": [KX, KY, KZ], "yaw": round(PI, 4), "ease": "step"})
moves += [{**m, "pos": [m["pos"][0], KY, m["pos"][1]]} for m in hop_moves(CUT[1] + BEAT0, BEAT, 8, [KX, KZ], [KX, KZ - 8 * KSTEP], char="kid", yaw=round(PI, 4))]
A += hop_dance(CUT[1] + BEAT0, BEAT, 8, char="kid")
SIT = dict(rootY=-1.0, lLegP=PI / 2, rLegP=PI / 2, lArmP=0.95, rArmP=0.95, lArmR=0.06, rArmR=0.06)
LOOK = CUT[1] + 2.15                                            # she keeps to her plate first, then turns her head to him and keeps looking
A.append({"char": "sister", "anim": "keys", "start": 0, "end": 99, "fade": 0.01, "breathe": 0.6, "keys": [
    {"t": 0, **SIT, "headPitch": 0.20, "headYaw": 0.05}, {"t": round(CUT[1] + 0.9, 3), "ease": "quad", "headPitch": 0.24, "headYaw": -0.05, "rArmP": 1.05}, {"t": round(LOOK, 3), "ease": "quad", "headPitch": 0.18, "headYaw": 0.0, "rArmP": 0.95},
    {"t": round(LOOK + 0.38, 3), "ease": "quad", "headPitch": -0.04, "headYaw": -1.12, "headRoll": 0.04}, {"t": round(LOOK + 1.4, 3), "ease": "quad", "headPitch": -0.03, "headYaw": -1.05, "headRoll": 0.07}, {"t": round(DUR + 0.2, 3), "ease": "quad", "headYaw": -0.98, "headRoll": 0.05}]})
for k in range(8 * N):                                          # the wide-eyed look every time he throws his head to the side
    if k % 4 in (1, 2):
        A.append({"char": "noob" if k < 8 else "kid", "face": "shocked", "start": round(BEAT0 + k * BEAT + 0.08, 4), "end": round(BEAT0 + (k + 1) * BEAT - 0.08, 4)})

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
# one handheld camera per scene, on his left, turning a touch with him: in the school doorway, and at the end of the hallway
CAMS = [{"pos": [3.2, 4.5, DZ - 5.6], "target": [-3.4, 6.2, 19.0], "endTarget": [0.2, 6.2, 19.0], "fov": 66, "moveEase": "quad"},
        {"pos": [HOX - 8.0, 4.8, 28.4], "target": [HOX - 2.2, 5.0, 0.0], "endTarget": [HOX - 5.2, 5.0, 0.0], "fov": 61, "moveEase": "quad"}]
BLOOM = {"bloom": {"threshold": 0.7, "weight": 0.55}, "glow": 0.45}      # soft golden-hour bloom
Y["light"].update(BLOOM)
LIGHTS = [{**Y["light"], **Y["into_sun"], **BLOOM}, {**Y["light"], **HA["light"], **BLOOM}]
shots = [{"start": CUT[i], "focus": ("noob", "kid")[i], "require": [[*STAGE[0]["who"], *CHAT], ["sister"]][i], "in": "cut", "type": "medium", "move": "static", "follow": False, "handheld": 1,
          **CAMS[i], "light": LIGHTS[i]} for i in range(N)]
PROPS = [p for p in PROPS if p["pos"][2] + max(p["size"]) / 2 > CAMS[0]["pos"][2] - 4]      # nothing behind the camera is ever seen, and the sun is in front
for ps, span in ((PROPS, [-1, round(CUT[1] - 0.002, 4)]), (HOME, [round(CUT[1] - 0.002, 4), 99])):      # each place only exists in its own scene
    for p in ps:
        p.setdefault("show", span)
PROPS = PROPS + HOME
TITLES = [{"start": CUT[i], "end": CUT[i + 1] + (0.1 if i == N - 1 else -0.002), "text": x, "y": 0.215, "size": 58} for i, x in enumerate(("last day school\nbefore holiday", "when your mom cook\nyour favorite food"))]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "propSpecular": 0.03, "charFlat": 0.5, "outfitFloor": "#3B4970",
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": moves, "actions": A, "shots": shots, "titles": TITLES, "lights": HA["lights"],
    "environment": Y["env"], "lightingOverrides": Y["light"], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": [], "beats": [round(BEAT0 + k * BEAT, 3) for k in range(8 * N)]}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(SONG_AT), "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(DUR), "-af", f"afade=t=out:st={DUR - 0.03}:d=0.03", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)
print("cuts:", ", ".join(f"{c:.2f}" for c in CUT), "|", len(PROPS), "props")
if bad:
    sys.exit(1)
