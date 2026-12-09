"""Generates script.json for "The Stars Above Your Head". Run: python3 shorts/the-stars/build_script.py

Times use dialogue anchors ("L12", "L12.end", "L12@word", with +/- offsets), so the staging follows
the voice. Ratings float above heads ("rating" keys per character, drawn by the engine).
"""
import json
import math
import os

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = open(os.path.join(HERE, "lines.txt")).read().strip().split("\n")

# word k of line i, as an anchor time (falls back to a guess before the voice exists)
_tl = os.path.join(HERE, "build", "timeline.json")
TL = json.load(open(_tl)) if os.path.exists(_tl) else None
import re
def AT(v):
    """An anchor ("L12@word+0.3") as seconds, read from the voice timeline (for sums of offsets)."""
    if not isinstance(v, str):
        return v
    m = re.match(r"^L(\d+)(?:\.(end)|@([\w']+))?([+-][\d.]+)?$", v)
    ln = TL["lines"][int(m.group(1))]
    t = ln["end"] if m.group(2) else ln["start"]
    if m.group(3):
        t = next(w["start"] for w in ln["words"] if re.sub(r"[^\w']", "", w["w"].lower()).startswith(m.group(3).lower()))
    return t + (float(m.group(4)) if m.group(4) else 0.0)

def WK(i, k, off=0.0):
    if TL and i < len(TL["lines"]) and k < len(TL["lines"][i]["words"]):
        return round(TL["lines"][i]["words"][k]["start"] + off, 3)
    return f"L{i}+{0.45 * k + off:.2f}"

# ---------------------------------------------------------------- world layout (sets 110 studs apart)
TOWN, FOOD, VEND = (0, 0), (110, 0), (-110, 0)
DOOR, BUS, SCHOOL, MAXH = (0, -120), (110, -120), (-110, -120), (0, 130)
FX = PI / 2                     # yaw that faces +x

props, lights = [], []
def P(size, pos, color, **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

WHITE, CONCRETE, GLASS = "#F2F2F2", "#9A9A9A", "#8FC9EA"

def window(x, y, z, w=5, h=5, glow=None):
    P([w + 0.8, h + 0.8, 0.3], [x, y, z + 0.1], WHITE)
    P([w, h, 0.4], [x, y, z + 0.15], "#000" if glow else GLASS, **({"glow": glow} if glow else {}))
    P([0.3, h, 0.5], [x, y, z + 0.2], WHITE)
    P([w, 0.3, 0.5], [x, y, z + 0.2], WHITE)
    P([w + 1.4, 0.4, 1.0], [x, y - h / 2 - 0.5, z + 0.4], WHITE)

def house(x, zf, body, roof, w=24, d=18, wall=12, door="#6B4226", glow=None, door_id=None):
    zc = zf - d / 2
    P([w + 1.2, 1, d + 1.2], [x, 0.5, zc], CONCRETE)
    P([w, wall, d], [x, 1 + wall / 2, zc], body)
    P([w + 0.6, 0.8, d + 0.6], [x, 1 + wall + 0.4, zc], WHITE)
    for cx in (x - w / 2, x + w / 2):
        for cz in (zf, zf - d):
            P([0.8, wall, 0.8], [cx, 1 + wall / 2, cz], WHITE)
    rh, half = d * 0.38, d / 2 + 1.2
    ry = 1 + wall + 0.8 + rh / 2
    P([w + 2.4, rh, half], [x, ry, zc + half / 2], roof, shape="wedge")
    P([w + 2.4, rh, half], [x, ry, zc - half / 2], roof, shape="wedge", rotY=PI)
    P([w + 2.6, 0.5, 0.9], [x, ry + rh / 2, zc], roof)
    P([5.2, 8.4, 0.3], [x, 1 + 4.2, zf + 0.1], WHITE)
    P([4, 7.5, 0.5], [x, 1 + 3.75, zf + 0.2], door, **({"id": door_id} if door_id else {}))
    P([7, 0.6, 3], [x, 0.3, zf + 1.5], CONCRETE, floor=True)
    for wx in (x - w / 4 - 1, x + w / 4 + 1):
        window(wx, 1 + 6.5, zf, glow=glow)

def tree(x, z, s=1.0):
    P([1.6 * s, 9 * s, 1.6 * s], [x, 4.5 * s, z], "#6B4423", shape="cylinder")
    P([9 * s, 8 * s, 9 * s], [x, 11 * s, z], "#3E8E3A", shape="sphere")
    P([6 * s, 5 * s, 6 * s], [x + 2 * s, 14 * s, z - 1 * s], "#4AA046", shape="sphere")

def street(cx, cz, length):
    P([length, 0.1, 14], [cx, 0.05, cz], "#3A3A40", noShadow=True, floor=True)
    for o in (-9.5, 9.5):
        P([length, 0.4, 5], [cx, 0.2, cz + o], "#BDBDBD", floor=True)
    for k in range(int(length // 8)):
        P([4, 0.12, 0.4], [cx - length / 2 + 4 + k * 8, 0.1, cz], "#F2C94C", noShadow=True)

def room(cx, cz, wall_color, floor_color, w=40, d=24, h=14):
    P([w, 0.2, d], [cx, 0.1, cz], floor_color, noShadow=True, floor=True)
    P([w, h, 1], [cx, h / 2, cz - d / 2], wall_color)
    for sx in (-1, 1):
        P([1, h - 0.05, d - 1.02], [cx + sx * w / 2, (h - 0.05) / 2, cz + 0.51], wall_color)
    P([w, 0.6, 1.2], [cx, 0.3, cz - d / 2 + 0.6], WHITE)

def van(vid, keys, x, z):
    """The Raters' van: black, tinted windows, red star lights, headlights; faces +x."""
    VY = 3.2
    P([14, 5.6, 6.4], [x, VY, z], "#141418", id=vid, keys=keys)
    P([4.2, 2.2, 6.5], [4.6, 1.3, 0], "#2A2F3A", parent=vid)                       # windshield
    for dx in (-4.5, 0):
        P([3.4, 1.8, 0.2], [dx, 1.2, 3.25], "#2A2F3A", parent=vid)                  # side windows
    P([1.2, 1.2, 0.2], [-2, -0.3, 3.3], "#000", glow="#FF2E3A", parent=vid, shape="sphere")   # red star badge
    for dz in (-2.2, 2.2):
        P([0.4, 0.8, 1.2], [7.05, -1.2, dz], "#000", glow="#FFF4C2", parent=vid)     # headlights
    for dx in (-4.6, 4.6):
        for dz in (-3.2, 3.2):
            P([2.6, 1.0, 2.6], [dx, -2.6, dz], "#0B0B0B", shape="cylinder", parent=vid, rotX=PI / 2)
    P([0.8, 0.5, 6.6], [7.2, -2.5, 0], "#2B2B2B", parent=vid)                        # bumper
    P([4.6, 4.2, 0.25], [-1.5, -0.4, 3.35], "#0F0F12", parent=vid, id=vid + "Door",
      keys=[{"t": -1e8, "pos": [-1.5, -0.4, 3.35]}])

# town street: houses behind, crowd on the sidewalk
for i, (bc, rc) in enumerate([("#E8D9B5", "#9E3B2E"), ("#BFD8E8", "#3B5A8C"), ("#F2C4C4", "#7A3B3B"), ("#D8E8BF", "#4C6B2E")]):
    house(-45 + i * 30, -9, bc, rc)
street(0, 21, 160)
for x in (-60, -30, 30, 60):
    tree(x + 15, -2, 0.8)

# food cart with a line of kids
P([8, 3.2, 4], [FOOD[0] + 6, 1.6, FOOD[1] - 2], "#D9534F")
P([8.6, 0.4, 4.4], [FOOD[0] + 6, 3.4, FOOD[1] - 2], WHITE)
for dx in (-3.6, 3.6):
    P([0.3, 4.5, 0.3], [FOOD[0] + 6 + dx, 5.6, FOOD[1] - 3.8], "#BDBDBD")
P([9, 0.4, 5], [FOOD[0] + 6, 8, FOOD[1] - 2], "#F2C94C")                             # awning
P([2.2, 0.8, 0.8], [FOOD[0] + 4, 3.9, FOOD[1] - 1], "#C98F52", id="burger", noCollide=True,
  keys=[{"t": -1e8, "pos": [FOOD[0] + 4, 3.9, FOOD[1] - 1]}])
house(FOOD[0], FOOD[1] - 14, "#F0E2C0", "#7A3B3B")
P([60, 0.4, 16], [FOOD[0], 0.2, FOOD[1] + 3], "#BDBDBD", floor=True)
tree(FOOD[0] - 20, FOOD[1] - 6, 0.9)

# vending machine on a sidewalk, street in front (the Raters' van comes along it)
P([4.6, 8, 3.2], [VEND[0] + 3, 4, VEND[1] - 2], "#2C6FB5", id="vending")
P([3.2, 4.6, 0.2], [VEND[0] + 2.6, 5.2, VEND[1] - 0.35], "#000", glow="#B8E6FF", show=[-1e8, "L5@ignores"])   # screen goes dark on the one-star kid
P([3.2, 4.6, 0.2], [VEND[0] + 2.6, 5.2, VEND[1] - 0.34], "#1A1A22", show=["L5@ignores", "L6"])
P([1.2, 0.5, 0.1], [VEND[0] + 2.6, 6.6, VEND[1] - 0.2], "#000", glow="#FF3B3B", show=["L5@ignores+0.1", "L6"], id="noSign")
P([0.8, 1.6, 0.2], [VEND[0] + 4.7, 4.6, VEND[1] - 0.35], "#222")
house(VEND[0], VEND[1] - 16, "#C9DDEA", "#3B5A8C")
P([60, 0.4, 10], [VEND[0], 0.2, VEND[1] + 1], "#BDBDBD", floor=True)
street(VEND[0], VEND[1] + 13, 160)

# door house + mailbox (doors held open, mom and the mailman)
house(DOOR[0], DOOR[1] - 4, "#F2C4C4", "#7A3B3B", door_id="door1")
DZF = DOOR[1] - 4                 # front wall of the door house
for p in props:   # the door swings open on its left hinge and stays open (rotY -90°: centre moves 2 out from the hinge)
    if p.get("id") == "door1":
        p["keys"] = [{"t": -1e8, "pos": [DOOR[0], 4.75, DZF + 0.2], "rotY": 0},
                     {"t": "L9-0.6", "pos": [DOOR[0], 4.75, DZF + 0.2], "rotY": 0},
                     {"t": "L9-0.1", "pos": [DOOR[0] - 2, 4.75, DZF + 2.2], "rotY": -PI / 2}]
# the mom's tip: a green bill passed from her hand to the mailman's
P([1.3, 0.7, 0.06], [DOOR[0] + 7.4, 3.0, DOOR[1] + 4.6], "#3FAF4A", id="bill", noShadow=True, noCollide=True,
  keys=[{"t": -1e8, "pos": [DOOR[0] + 7.4, 3.0, DOOR[1] + 4.6]},
        {"t": "L11@tips", "pos": [DOOR[0] + 7.4, 3.0, DOOR[1] + 4.6]},
        {"t": "L11@tips+0.5", "pos": [DOOR[0] + 8.2, 3.1, DOOR[1] + 4.6]}], show=["L11-0.1", "L12"])
P([0.5, 0.3, 0.07], [0, 0, 0], "#000", glow="#BFFFC4", parent="bill", noShadow=True)
P([0.4, 3.6, 0.4], [DOOR[0] + 14, 1.8, DOOR[1] + 7], "#6B4423")
P([1.6, 1.2, 2.4], [DOOR[0] + 14, 4.2, DOOR[1] + 7], "#3B5A8C")
P([60, 0.4, 16], [DOOR[0], 0.2, DOOR[1] + 4], "#BDBDBD", floor=True)

# bus with driver
P([36, 9, 9], [BUS[0] + 6, 5.5, BUS[1] - 4], "#F2B705", id="bus")
P([36.2, 0.7, 9.2], [BUS[0] + 6, 4.2, BUS[1] - 4], "#1A1A1A")
for i in range(6):
    P([3.4, 2.8, 0.2], [BUS[0] + 2 + i * 4.6, 7.6, BUS[1] + 0.55], "#9FD3FF")
P([4, 7, 0.2], [BUS[0] - 9, 4.5, BUS[1] + 0.56], "#2A2F3A")                          # open door
for dx in (-11, 11):
    P([3.2, 1.4, 3.2], [BUS[0] + 6 + dx, 1.6, BUS[1] + 0.5], "#151515", shape="cylinder", rotX=PI / 2)
P([40, 0.4, 10], [BUS[0], 0.2, BUS[1] + 6], "#BDBDBD", floor=True)
# a heart pops over the driver for every passenger he says "I love you" to
def heart(hid, x, y, z, t0, t1):
    P([0.9, 0.9, 0.5], [x, y, z], "#000", glow="#FF4D8D", shape="sphere", id=hid, show=[t0, t1], noShadow=True)
    P([0.9, 0.9, 0.5], [0.55, 0, 0], "#000", glow="#FF4D8D", shape="sphere", parent=hid, noShadow=True)
    P([0.95, 0.95, 0.5], [0.27, -0.45, 0], "#000", glow="#FF4D8D", parent=hid, rotZ=PI / 4, noShadow=True)

# stars flying from a giver's head to a receiver's head (the hug rule), timed with the dialogue
def star_stream(sid, a, b, t0, n=5, dur=1.0, gap=0.18):
    t0 = AT(t0)
    for i in range(n):
        ts, te = round(t0 + i * gap, 3), round(t0 + i * gap + dur, 3)
        mid = [(a[0] + b[0]) / 2, max(a[1], b[1]) + 1.6, (a[2] + b[2]) / 2]
        P([0.45, 0.45, 0.45], a, "#000", glow="#FFD23F", shape="sphere", id=f"{sid}{i}", noShadow=True, show=[ts, te],
          keys=[{"t": -1e8, "pos": a}, {"t": ts, "pos": a}, {"t": round(ts + dur / 2, 3), "pos": mid, "ease": "out"},
                {"t": te, "pos": b, "ease": "in"}])

# school hallway: lockers on the back wall
room(SCHOOL[0], SCHOOL[1], "#E8DCC0", "#B98B5A")
for k in range(12):
    P([2.6, 8, 1.4], [SCHOOL[0] - 15 + k * 2.75, 4, SCHOOL[1] - 10.8], ["#3B5A8C", "#2E86C1"][k % 2])
window(SCHOOL[0] + 15, 8, SCHOOL[1] - 11.5, 4, 4)

# Max's house at night: glowing windows, porch lamp, bench on the porch, street in front
house(MAXH[0], MAXH[1] - 6, "#BFB2A0", "#3C2F52", glow="#FFD58A")
P([24, 0.4, 7], [MAXH[0], 0.2, MAXH[1] - 2.3], "#8B5A2B", floor=True)                  # porch deck
P([6, 0.5, 1.6], [MAXH[0], 0.65, MAXH[1] - 1.6], "#6B4423", noCollide=True)          # porch bench (under the seated hips)
P([0.6, 0.6, 0.6], [MAXH[0] - 4, 8.4, MAXH[1] - 5.6], "#000", glow="#FFC870", shape="sphere")
lights.append({"pos": [MAXH[0] - 3, 8, MAXH[1] - 2], "color": "#FFB36B", "intensity": 1.3, "range": 22})
street(MAXH[0], MAXH[1] + 14, 200)
tree(MAXH[0] + 22, MAXH[1] - 1, 0.9)
tree(MAXH[0] - 24, MAXH[1] + 2, 0.9)
P([7, 7, 7], [MAXH[0] - 26, 48, MAXH[1] - 70], "#000", glow="#FFF6D8", shape="sphere", noShadow=True)   # the moon: it's night here

# the Raters' vans
VZ = VEND[1] + 13
van("van1", [{"t": "L6-0.2", "pos": [VEND[0] - 60, 3.2, VZ]},
             {"t": "L6@Raters", "pos": [VEND[0] + 2, 3.2, VZ], "ease": "out"},
             {"t": "L7@sees", "pos": [VEND[0] + 2, 3.2, VZ]},
             {"t": "L7.end+0.4", "pos": [VEND[0] + 50, 3.2, VZ], "ease": "in"}], VEND[0] - 60, VZ)
MZ = MAXH[1] + 17
van("van2", [{"t": "L34-0.3", "pos": [MAXH[0] - 90, 3.2, MZ]},
             {"t": "L36", "pos": [MAXH[0] - 45, 3.2, MZ], "ease": "linear"},
             {"t": "L43@stops", "pos": [MAXH[0] + 1, 3.2, MZ], "ease": "out"},
             {"t": "L46", "pos": [MAXH[0] + 1, 3.2, MZ]},
             {"t": "L46.end+0.6", "pos": [MAXH[0] + 70, 3.2, MZ], "ease": "in"}], MAXH[0] - 90, MZ)
for p in props:   # slide the van2 door open
    if p.get("id") == "van2Door":
        p["keys"] = [{"t": -1e8, "pos": [-1.5, -0.4, 3.35]},
                     {"t": "L43@doors", "pos": [-1.5, -0.4, 3.35]},
                     {"t": "L43@doors+0.6", "pos": [-5.6, -0.4, 3.35]}]
lights.append({"pos": [MAXH[0] - 20, 3, MAXH[1] + 22], "color": "#FFF0C8", "intensity": 0.0, "range": 1})

# ---------------------------------------------------------------- characters
SKIN = "#F2C9A1"
def C(colors=None, pos=(0, 0, 0), yaw=0.0, rating=None, **kw):
    d = {"position": list(pos), "rotationY": yaw}
    if colors:
        d["colors"] = colors
    if rating is not None:
        d["rating"] = [{"t": -1e9, "v": rating}] if not isinstance(rating, list) else rating
    d.update(kw)
    return d
T = lambda c, l="#2B2B2B": {"torso": c, "head": SKIN, "arms": SKIN, "legs": l}
FAR_IDS = ["me", "max", "jace", "oneKid", "r1", "r2", "fiveKid", "rider", "rider2", "rider3", "doorKid2"]
def far(k):   # off-set parking spot, one per character, for characters not in a scene
    return (400 + 6 * FAR_IDS.index(k), 0, 400)

KID = 0.8        # kids are 20% smaller than grown-ups
chars = {
    "me": C(pos=(TOWN[0] - 16, 0, TOWN[1] + 2), bob=False, scale=KID, voice={"exaggeration": 0.5, "cfg_weight": 0.5},
            rating=[{"t": -1e9, "v": 4.9}, {"t": "L27@Ding", "v": 4.5}, {"t": WK(28, 0), "v": 4.9},
                    {"t": WK(28, 1), "v": 4.1}, {"t": WK(28, 2), "v": 3.6}, {"t": "L40@Ding", "v": None}]),
    "max": C(T("#2E86C1", "#2C3E50"), pos=(TOWN[0] + 4, 0, TOWN[1] + 4), scale=KID, accessories=["redCap"],
             rating=[{"t": -1e9, "v": 1.4}, {"t": "L20@Ding", "v": 1.3}, {"t": "L21@Ding", "v": 1.2},
                     {"t": "L22@another", "v": 1.15}, {"t": "L29@Max", "v": 1.05}, {"t": "L31@Ding", "v": 1.0},
                     {"t": "L33@Ding", "v": 0.99}, {"t": "L40@Ding", "v": 5.0}]),
    "jace": C(T("#F1C40F", "#FFFFFF"), pos=far("jace"), scale=KID, outfit="hoodie", accessories=["shortHair", "glasses"], rating=5.0),
    "k1": C(T("#E67E22", "#34495E"), pos=(TOWN[0] - 2, 0, TOWN[1] + 9), yaw=PI / 2, scale=KID,
            rating=[{"t": -1e9, "v": 4.2}, {"t": "L48@less", "v": 5.0}]),
    "k2": C(T("#8E44AD", "#2C3E50"), pos=(TOWN[0] + 2, 0, TOWN[1] + 9), yaw=-PI / 2, scale=KID, outfit="school", body="female", accessories=["longHair"],
            rating=[{"t": -1e9, "v": 3.0}, {"t": "L0@rate", "v": 4.0}, {"t": "L1@ding", "v": 4.2}]),
    "k3": C(T("#1ABC9C", "#2C3E50"), pos=(TOWN[0] + 9, 0, TOWN[1] + 3), yaw=-0.4, scale=KID, rating=3.8),
    "k4": C(T("#E84393", "#2D3436"), pos=(TOWN[0] - 11, 0, TOWN[1] + 3), yaw=0.4, scale=KID, outfit="pinkHoodie", body="female", accessories=["pinkHair"],
            rating=[{"t": -1e9, "v": 4.6}, {"t": "L0@other", "v": 4.7}]),
    "fiveKid": C(T("#FFFFFF", "#1F3A5F"), pos=(FOOD[0] - 14, 0, FOOD[1] + 5), yaw=FX, scale=KID, rating=5.0, accessories=["topHat"]),
    "vendor": C(T("#FFFFFF", "#333333"), pos=(FOOD[0] + 6, 0, FOOD[1] - 5.2), body="female", accessories=["bunHair"], rating=4.4),
    "lk1": C(T("#7F8C8D"), pos=(FOOD[0] - 0.5, 0, FOOD[1] + 2), yaw=FX, scale=KID, rating=3.2),
    "lk2": C(T("#C0392B"), pos=(FOOD[0] - 3.5, 0, FOOD[1] + 2), yaw=FX, scale=KID, rating=2.7),
    "lk3": C(T("#16A085"), pos=(FOOD[0] - 6.5, 0, FOOD[1] + 2), yaw=FX, scale=KID, outfit="hoodie", rating=3.5),
    "oneKid": C(T("#95A5A6", "#4A4A4A"), pos=(VEND[0] + 0.6, 0, VEND[1] + 1.8), yaw=2.6, scale=KID,
                rating=[{"t": -1e9, "v": 1.1}, {"t": "L6@below", "v": 0.9}]),
    "r1": C({"torso": "#141418", "legs": "#0B0B0B", "head": SKIN, "arms": "#141418"}, pos=far("r1"), accessories=["glasses"]),
    "r2": C({"torso": "#141418", "legs": "#0B0B0B", "head": SKIN, "arms": "#141418"}, pos=far("r2"), accessories=["glasses"]),
    "doorKid": C(T("#27AE60"), pos=(DOOR[0] - 3.4, 0, DZF + 4.6), yaw=1.0, scale=KID, rating=4.8),
    "doorKid2": C(T("#D35400"), pos=(DOOR[0] - 26, 0, DOOR[1] + 7), yaw=PI / 2, scale=KID, outfit="school", body="female", accessories=["longBlackHair"], rating=4.7),
    "mom": C({"torso": "#B85CA8", "legs": "#3B3B6D", "head": SKIN, "arms": SKIN}, pos=(DOOR[0] + 6, 0, DOOR[1] + 4.6),
             yaw=PI / 2, body="female", accessories=["longHair"], rating=4.9),
    "mailman": C(T("#3B5A8C", "#2C3E50"), pos=(DOOR[0] + 9.6, 0, DOOR[1] + 4.6), yaw=-PI / 2, accessories=["redCap"], rating=5.0),
    "driver": C(T("#2C3E50", "#2C3E50"), pos=(BUS[0] - 5.5, 0, BUS[1] + 3), yaw=-PI / 2, accessories=["topHat"], rating=5.0),
    "rider": C(T("#E74C3C"), pos=(BUS[0] - 16, 0, BUS[1] + 4.5), yaw=PI / 2, scale=KID, rating=4.3),
    "rider2": C(T("#2980B9"), pos=(BUS[0] - 19, 0, BUS[1] + 4.5), yaw=PI / 2, scale=KID, outfit="pinkHoodie", body="female", accessories=["pinkHair"], rating=4.5),
    "rider3": C(T("#8E44AD"), pos=(BUS[0] - 22, 0, BUS[1] + 4.5), yaw=PI / 2, rating=4.1, accessories=["shortHair"]),
    "hugA": C(T("#9B59B6"), pos=(TOWN[0] + 20, 0, TOWN[1] + 4), yaw=PI / 2, rating=[{"t": -1e9, "v": 4.0}, {"t": "L14@Forever", "v": None}]),
    "hugB": C(T("#F39C12"), pos=(TOWN[0] + 22.2, 0, TOWN[1] + 4), yaw=-PI / 2, body="female", accessories=["bunHair"],
              rating=[{"t": -1e9, "v": 1.2}, {"t": "L14@Forever", "v": 5.0}]),
}
chars["me"]["ratingName"] = [{"t": -1e9, "name": ""}]
chars["max"]["subtitleColor"] = "#FFFFFF"

# ---------------------------------------------------------------- moves
moves = []
def M(char, t, pos, yaw=None, ease="step"):
    m = {"char": char, "t": t, "pos": list(pos), "ease": ease}
    if yaw is not None:
        m["yaw"] = yaw
    moves.append(m)

SX, SZ = SCHOOL
MX, MZh = MAXH
W = lambda i, k, off=0.0: WK(i, k, off)          # word k of line i

# L0-L1 rating each other on the street: k1 rates k2, k3 rates k4
M("k3", "L0-0.05", (TOWN[0] + 9, 0, TOWN[1] + 3), -1.9)
# L4 the five-star kid walks past the line to the cart and gets the burger
M("fiveKid", "L4", (FOOD[0] - 14, 0, FOOD[1] + 5), FX)
M("fiveKid", "L4@free+0.2", (FOOD[0] + 1.5, 0, FOOD[1] + 5), FX, "linear")
M("fiveKid", "L4@never", (FOOD[0] + 3, 0, FOOD[1] + 2.4), FX, "io")
M("fiveKid", "L4@never+0.2", (FOOD[0] + 3, 0, FOOD[1] + 2.4), PI, "io")
# L5 the vending machine ignores the one-star kid: he presses it, the screen dies, he turns round fuming
M("oneKid", "L5@ignores+0.2", (VEND[0] + 0.6, 0, VEND[1] + 1.8), 2.6)
M("oneKid", "L5@ignores+0.6", (VEND[0] + 0.6, 0, VEND[1] + 1.8), 0.3, "io")
# L6 the Raters step out of the van and grab him; L7 they drag him in and he's gone
M("r1", "L6@Raters", (VEND[0] - 2.5, 0, VEND[1] + 6), PI * 0.85)
M("r2", "L6@Raters", (VEND[0] + 3.6, 0, VEND[1] + 6), -PI * 0.85)
M("r1", "L6@take", (VEND[0] - 1.2, 0, VEND[1] + 3.2), PI * 0.8, "io")
M("r2", "L6@take", (VEND[0] + 2.6, 0, VEND[1] + 3.4), -PI * 0.8, "io")
for k, dx in (("oneKid", 0.6), ("r1", -1.2), ("r2", 2.6)):
    M(k, "L7", (VEND[0] + dx, 0, {"oneKid": VEND[1] + 1.8, "r1": VEND[1] + 3.2, "r2": VEND[1] + 3.4}[k]), 0.0 if k != "oneKid" else 0.3)
    M(k, "L7@sees-0.1", (VEND[0] + {"oneKid": 0.5, "r1": -2.2, "r2": 3.2}[k], 0, VZ - 4.4), 0.0, "linear")
    M(k, "L7@sees", far(k))
# L9 the door is held open; the kid it's held for is still far down the sidewalk, strolling
M("doorKid2", "L9-0.05", (DOOR[0] - 26, 0, DOOR[1] + 7), FX)
M("doorKid2", "L9.end+0.3", (DOOR[0] - 15, 0, DOOR[1] + 7), FX, "linear")
# L10 passengers climb on one by one; the driver loves every one of them
for k, x0, t_in in (("rider", -16, 0.55), ("rider2", -19, 1.35), ("rider3", -22, 2.15)):
    M(k, "L10-0.05", (BUS[0] + x0, 0, BUS[1] + 4.5), FX)
    M(k, f"L10+{t_in:.2f}", (BUS[0] - 9.2, 0, BUS[1] + 2.4), PI, "linear")
    M(k, f"L10+{t_in + 0.12:.2f}", far(k))
    heart(f"heart_{k}", BUS[0] - 8.2, 8.6, BUS[1] + 3.6, f"L10+{t_in - 0.1:.2f}", f"L10+{t_in + 0.6:.2f}")
# L13-L14 the hug rule: stars stream from the giver's head into the receiver's
star_stream("hugStar", [TOWN[0] + 20, 5.7, TOWN[1] + 4], [TOWN[0] + 22.2, 5.7, TOWN[1] + 4], "L14@Forever-1.2", n=6, dur=0.8, gap=0.07)
# L16-L17 Max picks up the books a girl dropped and hands them back, but can't smile while doing it
M("k4", "L16-0.05", (TOWN[0] + 7.2, 0, TOWN[1] + 4), -FX)
M("max", "L16-0.05", (TOWN[0] + 4, 0, TOWN[1] + 4), 0.0)
M("max", W(17, 0), (TOWN[0] + 4, 0, TOWN[1] + 4), FX, "io")
P([1.4, 0.6, 1.0], [TOWN[0] + 6.4, 2.6, TOWN[1] + 4.4], "#C0392B", id="books", noCollide=True, show=["L16-0.05", "L18"],
  keys=[{"t": -1e8, "pos": [TOWN[0] + 6.4, 2.6, TOWN[1] + 4.4]},
        {"t": W(17, 0), "pos": [TOWN[0] + 6.4, 2.6, TOWN[1] + 4.4]},
        {"t": W(17, 1, 0.1), "pos": [TOWN[0] + 5.6, 0.75, TOWN[1] + 4.3], "ease": "in"},
        {"t": W(17, 5), "pos": [TOWN[0] + 5.6, 0.75, TOWN[1] + 4.3]},
        {"t": W(17, 7), "pos": [TOWN[0] + 5.3, 2.4, TOWN[1] + 4.2]},
        {"t": W(17, 9), "pos": [TOWN[0] + 6.4, 2.6, TOWN[1] + 4.4]}])
P([1.3, 0.25, 0.9], [0, 0.42, 0], "#2E86C1", parent="books")
# L18 the other kids laugh at him
M("k1", "L18-0.05", (TOWN[0] + 1, 0, TOWN[1] + 9), 2.6)
M("k2", "L18-0.05", (TOWN[0] + 7.5, 0, TOWN[1] + 9.5), -2.8)
# L19-L21 school: Max shuffles down the hallway, then flinches at every ding
M("max", "L19-0.05", (SX + 12, 0, SZ - 4), -FX)
M("max", "L19.end", (SX + 3, 0, SZ - 4), -FX, "linear")
M("max", "L20@Ding", (SX + 3, 0, SZ - 4), 0.0, "io")
M("me", "L19-0.05", far("me"))
for i, k in enumerate(("k1", "k2", "k3")):
    M(k, "L19-0.05", (SX - 11 + 3.0 * i, 0, SZ + 1 + (i % 2)), 1.2)
# L22 midnight on the porch, alone; L23 I peek out from behind a tree; L24 Jace points at Max's window
M("max", "L22-0.05", (MX + 1.2, 0.4, MZh - 1.3), 0)
M("max", "L23-0.05", far("max"))
M("me", "L23-0.05", (MX - 24.2, 0, MZh - 0.4), 0.9)
M("me", "L23@catch", (MX - 22.4, 0, MZh - 0.2), 1.1, "io")
M("jace", "L24-0.05", (MX + 7, 0, MZh + 9), PI)
M("jace", "L26-0.05", far("jace"))
# L26-L28 back at school: I stick up for Max, and everyone turns on me
M("me", "L26-0.05", (SX + 3, 0, SZ + 3.5), -1.1)
M("max", "L26-0.05", (SX + 8, 0, SZ - 5), 0)
# L29 Friday: Max trudges home; L30 the two of us on his porch bench
M("me", "L29-0.05", far("me"))
M("max", "L29-0.05", (MX + 10, 0.4, MZh + 6), -2.3)
M("max", "L29.end", (MX + 4, 0.4, MZh + 1), -2.3, "linear")
M("max", "L30-0.05", (MX + 1.2, 0.4, MZh - 1.3), 0)
M("me", "L30-0.05", (MX - 1.2, 0.4, MZh - 1.3), 0)
M("max", "L32", (MX + 1.2, 0.4, MZh - 1.3), -0.8, "io")
M("max", "L32.end", (MX + 1.2, 0.4, MZh - 1.3), 0, "io")
# L36 I stand up and hug him; L40 my stars stream into him
M("me", "L36@hug-0.4", (MX - 1.2, 0.4, MZh - 1.3), 0)
M("max", "L36@hug-0.4", (MX + 1.2, 0.4, MZh - 1.3), 0)
M("me", "L36@hug+0.1", (MX - 0.9, 0.4, MZh + 0.6), FX, "io")
M("max", "L36@hug+0.1", (MX + 0.9, 0.4, MZh + 0.6), -FX, "io")
star_stream("myStar", [MX - 0.9, 4.3, MZh + 0.6], [MX + 0.9, 4.3, MZh + 0.6], "L40@Ding-1.1", n=6, dur=0.8, gap=0.05)
# L41 Max steps back, staring at his new rating; L43-L45 the Raters walk right past him and grab me
M("max", "L41", (MX + 0.9, 0.4, MZh + 0.6), -FX)
M("max", "L41+0.4", (MX + 2.6, 0.4, MZh + 0.9), -0.6, "io")
M("r1", "L43@doors+0.5", (MX - 1, 0.4, MZh + 12.6), PI)
M("r2", "L43@doors+0.5", (MX - 4, 0.4, MZh + 12.6), PI)
M("r1", "L45@grab", (MX + 0.4, 0.4, MZh + 2.6), PI, "linear")
M("r2", "L45@grab", (MX - 3.2, 0.4, MZh + 0.8), FX, "linear")
M("me", "L45-0.2", (MX - 0.9, 0.4, MZh + 0.6), 0)
for k, dx in (("me", -0.9), ("r1", 0.4), ("r2", -3.2)):
    M(k, "L45@grab+0.25", (MX + dx, 0.4, MZh + {"me": 0.6, "r1": 2.6, "r2": 0.8}[k]), {"me": 0, "r1": PI, "r2": FX}[k])
    M(k, "L46-0.1", (MX + {"me": -0.9, "r1": 2.4, "r2": -3.8}[k], 0.4, MZ - 4.6), 0, "linear")
    M(k, "L46-0.05", far(k))
M("max", "L46-0.05", (MX - 1, 0.4, MZh + 2.2), 0.15)
# L47 Max walks straight to the front of the food line; L48 he rates a kid five stars
M("max", "L47-0.05", (FOOD[0] - 10, 0, FOOD[1] + 5), FX)
M("max", "L47@free+0.2", (FOOD[0] + 1.5, 0, FOOD[1] + 5), FX, "linear")
M("max", "L47@never", (FOOD[0] + 3, 0, FOOD[1] + 2.4), FX, "io")
M("lk1", "L47-0.05", (FOOD[0] - 0.5, 0, FOOD[1] + 2), FX)
M("k1", "L48-0.05", (FOOD[0] + 0, 0, FOOD[1] + 6.4), PI * 0.8)
M("max", "L48-0.05", (FOOD[0] + 3, 0, FOOD[1] + 2.4), -0.5)
M("fiveKid", "L47-0.05", far("fiveKid"))
# L49 back on the porch under the moon
M("max", "L49-0.05", (MX - 1, 0.4, MZh + 2.2), 0.15)

# burger handed to the five-star kid, and later to Max
for p in props:
    if p.get("id") == "burger":
        p["keys"] = [{"t": -1e8, "pos": [FOOD[0] + 4, 3.9, FOOD[1] - 1]},
                     {"t": "L4@line-0.3", "pos": [FOOD[0] + 4, 3.9, FOOD[1] - 1]},
                     {"t": "L4@line+0.3", "pos": [FOOD[0] + 3.3, 2.9, FOOD[1] + 1.4]},
                     {"t": "L5-0.1", "pos": [FOOD[0] + 4, 3.9, FOOD[1] - 1], "ease": "step"},
                     {"t": "L47@line", "pos": [FOOD[0] + 4, 3.9, FOOD[1] - 1]},
                     {"t": "L47@line+0.5", "pos": [FOOD[0] + 3.3, 2.9, FOOD[1] + 1.4]}]

# ---------------------------------------------------------------- actions and faces: every line acted out
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})

# L0 rate each other: k1 points at k2 (her stars go up), k3 points at k4
A("k1", "point", "L0@rate-0.3", "L0.end")
F("k2", "happy", "L0@rate", "L2")
A("k3", "point", "L0@other-0.3", "L1")
F("k4", "happy", "L0@other", "L2")
# L1 look, think a number, ding
A("k1", "think", "L1@think", "L1@ding")
A("k1", "point", "L1@ding", "L2")
A("k2", "cheer", "L1@ding", "L2+0.3")
# L2-L3 ratings float over everyone; the number decides your worth
A("k4", "showWrist", "L2", "L2.end")
A("k3", "brag", "L3", "L3.end+0.2")
F("k3", "smug", "L3", "L3.end+0.2")
# L4 five stars: straight to the front, free burger
A("fiveKid", "walk", "L4", "L4@never")
A("fiveKid", "holdR", "L4@line-0.2", "L5")
F("fiveKid", "smug", "L4", "L5")
for k in ("lk1", "lk2", "lk3"):
    A(k, "angry", "L4@never", "L5")
    F(k, "angry", "L4@never", "L5")
A("vendor", "holdR", "L4@line-0.4", "L4@line+0.4")
F("vendor", "happy", "L4@free", "L5")
# L5 one star: the machine ignores him
A("oneKid", "press", "L5", "L5@ignores+0.2")
A("oneKid", "angry", "L5@ignores+0.4", "L6")
F("oneKid", "angry", "L5@ignores", "L6")
# L6-L7 the Raters take him
A("oneKid", "scared", "L6@Raters", "L6@take")
A("oneKid", "flail", "L6@take", "L7@sees", 0.1)
F("oneKid", "scared", "L6", "L7@sees")
A("r1", "holdR", "L6@take", "L7@sees")
A("r2", "holdL", "L6@take", "L7@sees")
for k in ("r1", "r2"):
    A(k, "walk", "L7", "L7@sees")
# L8 everyone is way too nice
for k in ("k1", "k2", "k3", "k4", "max"):
    A(k, "wave", "L8", "L8.end+0.2")
    F(k, "happy", "L8", "L8.end+0.2")
# L9 holding the door open... for a kid twenty seconds away. He checks the time, still smiling.
A("doorKid", "holdR", "L9-0.6", "L9@twenty")
A("doorKid", "showWrist", "L9@twenty", "L9.end+0.3")
F("doorKid", "happy", "L9", "L9.end+0.3")
A("doorKid2", "walk", "L9", "L9.end+0.3")
F("doorKid2", "happy", "L9", "L9.end+0.3")
# L10 "I love you" to every single passenger
for k, t_in in (("rider", 0.55), ("rider2", 1.35), ("rider3", 2.15)):
    A(k, "walk", "L10", f"L10+{t_in:.2f}")
A("driver", "wave", "L10", "L10.end+0.2")
F("driver", "happy", "L10", "L10.end+0.2")
# L11 mom tips the mailman fifty bucks
A("mom", "holdR", "L11-0.2", "L11@tips+0.5")
F("mom", "happy", "L11", "L11.end+0.3")
A("mailman", "holdR", "L11@tips+0.2", "L11@fifty")
A("mailman", "cheer", "L11@fifty", "L11.end+0.3")
F("mailman", "happy", "L11@tips", "L11.end+0.3")
# L12 the rule nobody uses
A("me", "think", "L12", "L12.end")
# L13-L14 the hug, and the stars flowing over
A("hugA", "hug", "L13@Hug", "L14.end+0.3")
A("hugB", "hug", "L13@Hug", "L14.end+0.3")
F("hugA", "nervous", "L14@Forever", "L15")
F("hugB", "shocked", "L14@Forever", "L15")
# L15-L16 me and Max
A("me", "brag", "L15", "L15.end+0.2")
F("me", "happy", "L15", "L15.end+0.2")
A("max", "wave", "L16", "L16.end")
# L17 the nicest kid, but no smile
A("k4", "scared", W(17, 0), W(17, 1, 0.3))
A("max", "reachDown", W(17, 1), W(17, 6))
A("max", "holdR", W(17, 6), W(17, 9))
A("k4", "holdL", W(17, 8), W(17, 10))
F("k4", "happy", W(17, 9), "L18")
F("max", "nervous", W(17, 8), "L18.end")
# L18 people think he's rude
for k in ("k1", "k2"):
    A(k, "point", "L18", "L18.end+0.2")
    F(k, "laugh", "L18", "L18.end+0.2")
A("max", "sad", "L18", "L18.end+0.2")
# L19-L21 falling: walks with his head down, flinches at each ding
A("max", "walk", "L19", "L19.end")
F("max", "nervous", "L19", "L22")
A("max", "shocked", "L20@Ding", "L20@Ding+0.6", 0.08)
A("max", "sad", "L20@Ding+0.6", "L21@Ding", 0.2)
A("max", "shocked", "L21@Ding", "L21@Ding+0.6", 0.08)
A("max", "sad", "L21@Ding+0.6", "L22", 0.2)
for k in ("k1", "k2", "k3"):
    A(k, "point", "L20@Ding-0.2", "L20@Ding+0.4")
    A(k, "point", "L21@Ding-0.2", "L21@Ding+0.4")
    F(k, "smug", "L20", "L22")
# L22 every night at midnight, another one star
A("max", "sit", "L22-0.05", "L23-0.05", 0.01)
F("max", "sad", "L22", "L23")
# L23-L25 I catch Jace pointing at Max's window
A("me", "scared", "L23", "L23@catch")
A("me", "shocked", "L23@catch", "L24")
F("me", "shocked", "L23@catch", "L24")
A("jace", "point", "L24@staring", "L25")
F("jace", "evil", "L24", "L26")
A("jace", "laugh", "L25@laughs-0.2", "L25.end+0.3")
# L26-L28 I stick up for Max; they one-star me
A("me", "point", "L26", "L26@nicest")
A("me", "brag", "L26@nicest", "L26.end+0.2")
for k in ("k1", "k2", "k3"):
    A(k, "think", "L26", "L26.end")
    A(k, "point", "L27@Ding-0.2", "L28.end")
    F(k, "angry", "L27@Ding", "L28.end")
A("me", "shocked", "L27@Ding", "L27.end")
A("me", "sad", "L28", "L28.end+0.2")
F("me", "shocked", "L27@Ding", "L28.end")
# L29-L33 Friday, 11:58 PM, the porch
A("max", "walk", "L29", "L29.end")
A("max", "sad", "L29.end", "L30")
F("max", "sad", "L29", "L36")
for k in ("me", "max"):
    A(k, "sit", "L30-0.05", "L36@hug-0.4", 0.01)
A("max", "shocked", "L31@Ding", "L31@Ding+0.5", 0.08)
F("max", "happy", "L32@okay", "L32.end")
A("me", "shocked", "L33@Ding", "L33@Ding+0.5", 0.08)
F("me", "shocked", "L33@Ding", "L34")
# L34-L35 headlights; then I remember
A("max", "scared", "L34@Headlights", "L36@hug-0.4")
F("me", "scared", "L34", "L35")
A("me", "think", "L35@remember", "L35.end")
F("me", "determined", "L35", "L40")
# L36-L40 the hug: Max tries to push me off, then hugs back; my stars flow into him
A("me", "hug", "L36@hug", "L40.end+0.1")
A("max", "shocked", "L36@hug", "L38")
A("max", "push", "L38", "L38.end")
F("max", "shocked", "L38", "L41")
A("max", "hug", "L38.end", "L40.end")
# L41-L42 his 5.0, my nothing
A("max", "shocked", "L41", "L41.end+0.3")
F("max", "shocked", "L41", "L43")
A("me", "cheer", "L42", "L42.end+0.2")
F("me", "happy", "L42", "L45")
# L43-L45 the Raters walk right past Max and grab me
A("r1", "walk", "L44", "L45@grab")
A("r2", "walk", "L44", "L45@grab")
A("max", "scared", "L44", "L45@grab")
F("max", "scared", "L44", "L46")
A("r1", "holdR", "L45@grab", "L46")
A("r2", "holdL", "L45@grab", "L46")
A("me", "flail", "L45@grab", "L46", 0.05)
F("me", "scared", "L45@grab", "L46")
# L46 the last time I saw him: Max reaches after the van
A("max", "point", "L46", "L46.end+0.2")
F("max", "sad", "L46", "L47")
# L47-L48 Max: free food, never waits; five stars for everyone
A("max", "walk", "L47", "L47@never")
A("max", "holdR", "L47@line-0.2", "L48")
A("vendor", "holdR", "L47@line-0.4", "L47@line+0.4")
for k in ("lk1", "lk2", "lk3"):
    A(k, "sad", "L47@never", "L48")
F("max", "happy", "L47@line", "L49")
A("max", "point", "L48@gives", "L48.end+0.2")
A("k1", "cheer", "L48@less", "L49")
F("k1", "happy", "L48@less", "L49")
# L49 he looks up at the stars
A("max", "lookUp", "L49", "L49.end+1.2")
F("max", "happy", "L49", "L49.end+1.2")

# ---------------------------------------------------------------- dialogue: focus and shot types per line
FOC = {
    0: ("k2", ["close", "two"]), 1: ("k2", ["two", "close"]), 2: ("k3", ["wide", "medium"]), 3: ("k3", ["close"]),
    4: ("fiveKid", ["wide", "medium", "close"]), 5: ("oneKid", ["medium", "close"]),
    6: ("oneKid", ["wide", "medium"]), 7: ("van1", ["wide"]),
    8: ("k1", ["wide", "medium"]), 9: ("doorKid", ["medium", "wide"]), 10: ("driver", ["wide", "medium"]),
    11: ("mom", ["two", "close"]), 12: ("me", ["close"]), 13: ("hugA", ["two", "medium"]), 14: ("hugB", ["close", "medium"]),
    15: ("me", ["close"]), 16: ("max", ["close"]), 17: ("max", ["two", "medium", "face"]), 18: ("max", ["wide"]),
    19: ("max", ["medium"]), 20: ("max", ["close"]), 21: ("max", ["face"]), 22: ("max", ["medium"]),
    23: ("me", ["medium"]), 24: ("jace", ["medium", "close"]), 25: ("jace", ["face", "close"]),
    26: ("me", ["medium", "wide"]), 27: ("me", ["wide", "medium"]), 28: ("me", ["face"]),
    29: ("max", ["medium"]), 30: ("me", ["two", "wide"]), 31: ("max", ["close"]), 32: ("max", ["face", "close"]),
    33: ("max", ["close"]), 34: ("van2", ["wide"]), 35: ("me", ["face"]), 36: ("me", ["two", "close"]),
    37: ("me", ["two"]), 38: ("max", ["face", "close"]), 39: ("me", ["two"]), 40: ("max", ["close"]),
    41: ("max", ["close"]), 42: ("me", ["close"]), 43: ("van2", ["wide"]), 44: ("max", ["wide", "medium"]),
    45: ("me", ["medium"]), 46: ("max", ["face"]), 47: ("max", ["wide", "medium"]), 48: ("k1", ["two", "close"]),
    49: ("max", ["close", "face"]),
}
SHOW = {0: ["k2"], 4: ["fiveKid", "lk1"], 5: ["oneKid", "vending"], 6: ["oneKid", "van1"], 9: ["doorKid", "doorKid2"],
        10: ["driver"], 11: ["mom", "mailman"], 13: ["hugA", "hugB"], 17: ["max", "k4"], 18: ["k1", "max"],
        24: ["jace"], 26: ["me"], 34: ["van2"], 43: ["van2"], 44: ["max", "r1"], 45: ["me", "r1"]}
dialogue = []
for i, text in enumerate(TEXT):
    focus, shots = FOC[i]
    d = {"char": "me", "text": text, "focus": focus, "shot": shots, "cut": True}
    if i in SHOW:
        d["show"] = SHOW[i]
    dialogue.append(d)
# van shots: low in front of the house, looking down the street past the porch
dialogue[34]["shotOpts"] = [{"pos": [MX + 14, 4, MZ + 12], "endPos": [MX + 13, 4, MZ + 11], "target": [MX - 30, 3, MZ], "fov": 50}]
dialogue[43]["shotOpts"] = [{"pos": [MX + 16, 5, MZ + 14], "endPos": [MX + 15, 5, MZ + 13], "target": [MX - 1, 3, MZ - 6], "fov": 52}]
dialogue[9]["focusList"] = ["doorKid", "doorKid2"]   # the kid holding the door, then the kid it is held for, still far away
dialogue[7]["shotOpts"] = [{"pos": [VEND[0] + 20, 5, VZ + 16], "endPos": [VEND[0] + 19, 5, VZ + 15], "target": [VEND[0] + 8, 3, VZ], "fov": 50}]

script = {
    "title": "The Stars Above Your Head ⭐",
    "faces": {"sad": "/assets/faces/nervous.png", "determined": "/assets/faces/angry.png"},
    "fps": 30,
    "lighting": "cinematic",
    "captionStyle": "gneef",
    "pause": 0.2,
    "tail": 1.2,
    "mainCharacter": "me",
    "characters": chars,
    "dialogue": dialogue,
    "actions": acts,
    "moves": moves,
    "props": props,
    "lights": [l for l in lights if l["intensity"] > 0],
}
out = os.path.join(HERE, "script.json")
json.dump(script, open(out, "w"), indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(dialogue)} lines, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves")
