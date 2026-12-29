"""The user's models (assets/models) -> GLBs for the short. Run from the repo root: python3 shorts/last-guest/make_models.py
  guest_male: group "handle" = his cap -> assets/accessories/guest_cap.glb; his clothes are baked by tools/clothing-bake.py:
      python3 tools/clothing-bake.py assets/models/guest_male/guest_male.obj assets/models/guest_male/right_leg_diff.png assets/clothing/guest_male.png --front=-x --skin-exact "#F7F7F7" --exact-tol 3
  burger, cola: centred on the origin -> assets/props/burger.glb, assets/props/cola.glb"""
import os
import shutil
import subprocess
import sys
import tempfile

M = "assets/models"


def convert(name, group, out, centre, tex=None):
    lines = open(f"{M}/{name}/{name}.obj").read().replace("\r", "").split("\n")
    V = [[float(x) for x in l.split()[1:4]] for l in lines if l.startswith("v ")]
    used, keep, on = set(), [], False
    for l in lines:
        if l.startswith("g "):
            on = l.split()[1] == group
        if l.startswith("f "):
            if not on:
                continue
            used |= {int(c.split("/")[0]) - 1 for c in l.split()[1:]}
        keep.append(l)
    mid = [(min(V[i][k] for i in used) + max(V[i][k] for i in used)) / 2 if centre else 0 for k in range(3)]
    res = ["v " + " ".join(f"{float(x) - m:.5f}" for x, m in zip(l.split()[1:4], mid)) if l.startswith("v ") else l for l in keep]
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(f"{M}/{name}", d, dirs_exist_ok=True)
        # obj-to-glb takes the last map_Kd in the MTL: keep only this group's material
        mtl = open(f"{d}/{name}.mtl").read().replace("\r", "").split("newmtl ")
        m = next("newmtl " + b for b in mtl if b.startswith(group + "Mtl"))
        if tex:                                                     # the UVs belong to another picture than the MTL says
            m = "\n".join(f"map_Kd {tex}" if l.startswith("map_Kd") else l for l in m.split("\n"))
        open(f"{d}/{name}.mtl", "w").write(m)
        open(f"{d}/{name}.obj", "w").write("\n".join(res))
        subprocess.run([sys.executable, "tools/obj-to-glb.py", f"{d}/{name}.obj", out], check=True)


convert("guest_male", "handle", "assets/accessories/guest_cap.glb", False, "right_leg_diff.png")   # his cap is mapped on the whole-body picture (bottom right corner)
convert("burger", "meshpart", "assets/props/burger.glb", True)
convert("cola", "handle", "assets/props/cola.glb", True)
