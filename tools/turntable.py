"""Look at characters or models from every side: renders a contact sheet.
python3 tools/turntable.py out.jpg char:<name> [prop:<glb>] [--angles 0,45,...] [--dist D] [--y TARGET_Y] [--h CAMERA_Y] [--fov F] [--head] [--anim pose] [--face f]"""
import json, math, os, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
def opt(k, d):
    return type(d)(a[a.index(k) + 1]) if k in a else d
out, what = a[0], [x for x in a[1:] if x.startswith(("char:", "prop:"))]
angles = [float(x) for x in opt("--angles", "0,45,90,135,180,225,270,315").split(",")]
head = "--head" in a
dist, ty, h, fov = opt("--dist", 3.4 if head else 9.0), opt("--y", 4.5 if head else 2.9), opt("--h", 4.9 if head else 4.2), opt("--fov", 40.0)
chars, props = {}, []
for w in what:
    k, n = w.split(":", 1)
    if k == "char":
        c = json.load(open(f"{ROOT}/assets/medieval/chars/{n}/char.json"))
        ex = [v for kk, v in c.pop("extra").items() if not kk.startswith("_")]
        c["accessories"] += ex
        chars[n] = {**c, "position": [0, 0, 0], "bob": False, **({"face": opt("--face", "")} if "--face" in a else {})}
    else:
        props.append({"model": n if n.startswith("/") else "/assets/medieval/" + n, "pos": [0, 0, 0]})
if not chars:
    chars = {"x": {"position": [0, -100, 0], "outfit": False, "accessories": []}}
d = f"{ROOT}/shorts/_turn{os.getpid()}"
os.makedirs(d + "/build")
shots = [{"start": i, "pos": [dist * math.sin(math.radians(t)), h, dist * math.cos(math.radians(t))], "target": [0, ty, 0], "fov": fov, "follow": False, "focus": list(chars)[0]} for i, t in enumerate(angles)]
s = {"size": [opt("--w", 640), opt("--hh", 800)], "characters": chars, "props": props, "shots": shots, "handheld": 0, "autoFrame": False, "transitions": False, "captions": False, "dialogue": [],
     "environment": {"ground": "#8FA08A", "groundY": opt("--ground", 0.0)}, "ease": "quad", "lightingOverrides": {"dof": None, "grain": 0, "vignette": 0.5},
     "actions": [{"char": list(chars)[0], "anim": opt("--anim", "idle"), "start": -1, "end": 99, "fade": .01}]}
json.dump(s, open(d + "/script.json", "w"))
json.dump({"duration": len(angles), "lines": []}, open(d + "/build/timeline.json", "w"))
subprocess.run(["node", "scripts/render.mjs", d, "--still", ",".join(str(i + .5) for i in range(len(angles)))] + (["--draft"] if "--draft" in a else []), cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
ims = [Image.open(f"{d}/build/still_{i + .5}.jpg") for i in range(len(angles))]
n = opt("--cols", 4)
W, H = ims[0].size
sh = Image.new("RGB", (W * min(n, len(ims)), H * ((len(ims) + n - 1) // n)))
for i, im in enumerate(ims):
    sh.paste(im, (i % n * W, i // n * H))
sh.save(out, quality=90)
subprocess.run(["rm", "-rf", d])
