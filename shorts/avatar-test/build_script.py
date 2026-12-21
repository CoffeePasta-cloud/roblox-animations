"""Fit check for the avatar parts in assets/avatar_src (hair, hats, outfits): one shot per second, a row of
characters per item. Run: python3 shorts/avatar-test/build_script.py [mode]; node scripts/render.mjs shorts/avatar-test --draft --still 0.5,1.5,...
mode "rot": each hair at rotY 0, PI/2, PI, -PI/2 (find its front). mode "final" (default): the presets in src/engine.js, front + side + back."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1] if len(sys.argv) > 1 else "final"
SK = "#EAB892"
chars, shots = {}, []
ROT = os.environ.get("ROT", "blonde_hair_1,girl_hair_2,girl_hair_3,guy_hair_1,guy_hair_2").split(",")
TOPS = {"blonde_hair_1": 5.6, "girl_hair_2": 5.4, "girl_hair_3": 5.77, "guy_hair_1": 5.383, "guy_hair_2": 5.389}
if mode == "rot":
    rows = [[(f"/assets/accessories/{h}.glb", r) for r in (0, math.pi / 2, math.pi, -math.pi / 2)] for h in ROT]
    for i, row in enumerate(rows):
        for k, (f, r) in enumerate(row):
            chars[f"c{i}_{k}"] = {"position": [k * 2.2, 0, i * 30.0], "rotationY": 0, "outfit": "maleStudent",
                                 "accessories": [{"file": f, "joint": "neck", "top": TOPS[ROT[i]], "rotY": r}], "colors": {"head": SK, "arms": SK, "legs": SK, "skin": SK}}
        shots.append({"start": i, "type": "wide", "focus": f"c{i}_0", "pos": [3.3, 4.8, i * 30.0 + 9], "target": [3.3, 4.7, i * 30.0], "fov": 70, "move": "static", "follow": False})
else:
    LOOKS = json.load(open(os.path.join(HERE, "looks.json")))
    for i, lk in enumerate(LOOKS):
        for k, yaw in enumerate((0, math.pi / 2, math.pi)):
            chars[f"c{i}_{k}"] = {**lk, "position": [k * 3.2, 0, i * 30.0], "rotationY": yaw}
        shots.append({"start": i, "type": "wide", "focus": f"c{i}_0", "pos": [0, 4.8, i * 30.0 + 7], "target": [0, 4.6, i * 30.0], "fov": 50, "move": "static", "follow": False})
n = len(shots)
s = {"fps": 30, "duration": n, "captions": False, "transitions": False, "autoFrame": False, "handheld": 0, "lighting": "skit",
     "mainCharacter": "none", "characters": chars, "shots": shots,
     "props": [{"size": [400, 0.4, 400], "pos": [0, -0.2, 100], "color": "#8FA88F", "floor": True}]}
json.dump(s, open(os.path.join(HERE, "script.json"), "w"), indent=1)
json.dump({"duration": n, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
os.system(f"ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=48000:cl=mono -t {n} {os.path.join(HERE, 'build', 'voice.wav')}")
print(n, "shots")
