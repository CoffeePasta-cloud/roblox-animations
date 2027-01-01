"""Stills of a set from given cameras, 4 pages at once. views.json: {"size", "props", "characters", "lights", "environment", "lightingOverrides", "views": [[pos, target, fov, {shot extras}], ...]}
python3 tools/viewset.py views.json out.jpg [--cols N] [--draft]"""
import json, os, subprocess, sys, time
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = json.load(open(sys.argv[1]))
views = v.pop("views")
W, H = v.pop("size", [960, 540])
n = min(4, len(views))
base = {"size": [W, H], "characters": {"x": {"position": [0, -200, 0], "outfit": False, "accessories": []}}, "dialogue": [], "handheld": 0, "autoFrame": False, "transitions": False, "captions": False,
        "lightingOverrides": {"dof": None, "grain": 0}, **v}
ps, dirs = [], []
for k in range(n):
    d = f"{ROOT}/shorts/_view{os.getpid()}_{k}"
    os.makedirs(d + "/build")
    mine = list(range(k, len(views), n))
    s = {**base, "shots": [{"start": i, "pos": views[i][0], "target": views[i][1], "fov": views[i][2], "follow": False, "noHide": True, "focus": list(base["characters"])[0], **(views[i][3] if len(views[i]) > 3 else {})} for i in range(len(views))]}
    json.dump(s, open(d + "/script.json", "w"))
    json.dump({"duration": len(views), "lines": []}, open(d + "/build/timeline.json", "w"))
    ps.append(subprocess.Popen(["node", "scripts/render.mjs", d, "--still", ",".join(str(i + .5) for i in mine)] + (["--draft"] if "--draft" in sys.argv else []), cwd=ROOT, stdout=subprocess.DEVNULL))
    dirs.append((d, mine))
bad = [p.wait() for p in ps]
c = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else 2
sh = Image.new("RGB", (W * min(c, len(views)), H * ((len(views) + c - 1) // c)))
for d, mine in dirs:
    for i in mine:
        sh.paste(Image.open(f"{d}/build/still_{i + .5}.jpg"), (i % c * W, i // c * H))
    subprocess.run(["rm", "-rf", d])
sh.save(sys.argv[2], quality=88)
sys.exit(max(bad))
