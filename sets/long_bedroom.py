"""The noob's bedroom (sets/bedroom.py) made longer, so there is a good walk from the door to the bed. `from sets.long_bedroom import long_bedroom`

long_bedroom(ox, ext, oy) -> (props, A). The floor is at y oy. The bed stays under the window (z -7.85..-3.45, top y 2.48, x ox -5.85..0.75); the room runs on to z 8 + ext.
The door wall and the hall are left out: the camera stands in the doorway. Lit evenly from above: no patches of light or sun on the floor."""
import copy
import math

PI = math.pi


def even_light(props):
    """Walls, ceilings, beams and lamps cast no shadow, so a light from right above falls evenly on the floor; furniture keeps its soft shadow."""
    for p in props:
        s = p["size"]
        if p.get("parent") is None and (p["pos"][1] + s[1] / 2 > 6.0 or max(s) > 12):
            p["noShadow"] = True
    return props


def long_bedroom(ox=0.0, ext=8.0, oy=0.5):
    from sets import bedroom as b
    out, tilt = [], 0.0
    for p in copy.deepcopy(b.PROPS):
        n = p.pop("name", ""); par = p.get("parent")
        if n.startswith(("front wall", "hall", "architrave", "door", "threshold", "board seam", "switch", "hook", "tote", "scarf", "skirting front", "coving front")) or p.get("id") == "door" or par == "door":
            continue
        if not par:
            if p["size"][2] > 14 and p["pos"][2] > -5:                                  # floor, side walls, ceiling, skirting, coving
                p["size"][2] += ext; p["pos"][2] += ext / 2
            if p["pos"][0] < -4.4 and p["pos"][2] > 4.4 and max(p["size"]) < 12:
                continue                                              # no wardrobe: it would fill the picture beside the door
            if n in ("ceiling rose", "flex", "drum shade", "diffuser"):
                p["pos"][0] += 3.6                                    # the lamp hangs clear of the way to the bed
            p["pos"][0] += ox; p["pos"][1] += oy                      # lifted clear of the world's ground
        if n == "floor":
            p["color"] = "#66705F"
        if n == "ceiling":
            p["color"] = "#BFAC90"; p["flat"] = True
        if n.startswith(("blanket", "mattress", "sheet", "pillow", "fold")):
            p["noCollide"] = True
        if n == "basket weave":                                    # keep faces that nearly meet apart
            p["size"][0] += 0.02; p["size"][2] += 0.02
        if n == "frond":
            tilt += 0.035; p["rotZ"] += tilt
        for k in ("id", "parent"):
            if p.get(k):
                p[k] = "bed_" + p[k]
        out.append(p)
    A = {"light": {"keyDir": [0.10, -1.0, -0.22], "key": 0.85, "keyColor": "#FFD9AE", "ambient": 0.62, "ambientSky": "#E6CFB4", "ambientGround": "#A08468", "fill": 0.26, "fillColor": "#FFE6CF",
                   "rimDir": [0.3, -0.5, 0.8], "rim": 0.22, "exposure": 0.92, "shadowDarkness": 0.35},
         "lights": [{"pos": [ox, 6.6 + oy, -0.5], "color": "#FFD29A", "intensity": 0.30, "range": 14}]}
    return even_light(out), A
