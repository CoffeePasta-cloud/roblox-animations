"""Generates script.json for "The Button". Run: python3 shorts/the-button/build_script.py

Times use dialogue anchors ("L12", "L12.end", "L12@word", with +/- offsets), so the
staging follows the voice whatever length each TTS line comes out at.
"""
import json
import math
import os

PI = math.pi
RED, GREY, PAINT = "#E3171B", "#6E6E73", "#8C8C90"

# ---------------------------------------------------------------- story, one TTS line per beat
# (text, focus, shot types used for the line's cuts in order, extra)
L = [
    ("In this world, everyone is born with a small red button on their wrist.", "me", ["wrist", "establish"]),
    ("If you're in big trouble, you press it, and the trouble goes away.", "me", ["medium", "wrist"]),
    ("But you only get one press, your whole life.", "c1", ["wide", "close"]),
    ("You see, nobody knows how it works. It just does.", "c2", ["medium", "two"]),
    ("A car is about to hit you? Press. It stops an inch from your nose.", "walker", ["side", "wrist", "face"]),
    ("A shark swims at you? Press. It turns around like it forgot something.", "swimmer", ["high", "wrist", "wide"]),
    ("So people guard their buttons like gold.", "c3", ["medium", "close"]),
    ("My grandma brags that she's kept hers for ninety years.", "grandma", ["low", "wrist"]),
    ("Job interviews ask if you're pressed or unpressed.", "interviewer", ["two", "close"]),
    ("At school we have button safety class, where they tell you to never press it for a test. Or a spider.", "teacher", ["wide", "medium", "close", "close"]),
    ("Mom has one more rule, and she says it every morning.", "mom", ["two", "close"]),
    ("Never hold hands with someone when they press. The trouble doesn't disappear. It jumps to whoever you're touching.", "mom", ["face", "close", "medium"]),
    ("That's how our neighbor lost his house. His brother grabbed his hand and pressed.", "neighbor", ["wide", "two", "wrist"]),
    ("Me? I'm twelve, and my button is still bright red.", "me", ["close", "wrist"]),
    ("My best friend Leo's button is grey.", "leo", ["medium", "wrist"]),
    ("He pressed it when he was six, the night his house caught fire.", "leoKid", ["wide", "wrist"]),
    ("So he's got nothing left.", "leo", ["face"]),
    ("That's why I made him a promise. If you're ever in trouble, I've got you.", "me", ["two", "close"]),
    ("And for six years, Leo never left my side. At lunch, on the bus, he was always right next to me.", "me", ["two", "medium", "two"]),
    ("I thought that was just friendship.", "leo", ["close", "face"]),
    ("Until the field trip to the Sky Bridge.", [210, 40, 0], ["establish"]),
    ("It's a glass bridge between two mountains, a thousand feet above a river.", "teacher", ["top", "low"]),
    ("Halfway across, we heard it. Crack. Then again. Crack, crack, crack.", "me", ["medium", "close", "wide", "close"]),
    ("The glass split right down the middle.", "kid2", ["high"]),
    ("Everyone screamed, and buttons started clicking all over the bridge. Click. Click. Kids vanished to safety one by one.", "kid1", ["wide", "wrist", "wrist", "wide"]),
    ("Leo didn't have a press, so I ran to him.", "me", ["side", "medium"]),
    ("The floor dropped. Leo grabbed my hand, really tight.", "leo", ["wide", "two"]),
    ("That's when I saw his wrist. The grey was coming off in flakes.", "leo", ["face", "wrist"]),
    ("It was paint, and under it his button was bright red.", "leo", ["wrist"]),
    ("Leo looked at me and said, sorry. You were always the closest.", "leo", ["face", "close"]),
    ("Then he pressed it. Click.", "leo", ["wrist", "wide"]),
    ("Leo was suddenly safe on the edge of the mountain. But he was still holding my hand.", "leo", ["wide", "close"]),
    ("And I was hanging over a thousand feet of nothing. All his trouble had jumped onto me.", "me", ["top", "low"]),
    ("Leo started opening his fingers, one at a time. He forgot Mom's rule.", "leo", ["face", "close"]),
    ("I squeezed his hand as hard as I could, and I pressed mine. Click.", "me", ["close", "wrist"]),
    ("I landed on the mountain, soft as a pillow. And the trouble jumped right back to the only person touching me.", "me", ["medium", "close", "face"]),
    ("Leo slipped off the edge and hit the river with a huge splash. He's fine. He's just really wet.", "leo", ["wide", "high", "close"]),
    ("Now his button really is grey, and nobody holds Leo's hand anymore.", "leo", ["wrist", "wide"]),
    ("Mine's grey too. Best press I ever made.", "me", ["wrist", "close"]),
]

# ---------------------------------------------------------------- world layout (studs)
TOWN, CAR, SEA, GRAN, OFFICE = (0, 0), (-45, 10), (-45, -45), (35, -25), (70, 0)
SCHOOL, KITCHEN, NEIGH, FIRE, LUNCH = (0, -70), (-70, -75), (40, 40), (80, 45), (110, -35)
BX, BH = 210, 40.0           # bridge centre x, deck height
WEST_EDGE, EAST_EDGE = 192, 228
FACE_X = PI / 2              # yaw that faces +x

props, lights = [], []
def P(size, pos, color, **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

def house(x, z, body, roof, w=8, d=7, h=6, door="#5B3A21"):
    P([w, h, d], [x, h / 2, z], body)
    P([w + 1, 1, d + 1], [x, h + 0.5, z], roof)
    P([w * 0.6, 1, d * 0.6], [x, h + 1.5, z], roof)
    P([1.6, 3, 0.2], [x, 1.5, z + d / 2 + 0.05], door)
    P([1.4, 1.4, 0.2], [x - 2.4, 3.8, z + d / 2 + 0.05], "#9FD3FF")
    P([1.4, 1.4, 0.2], [x + 2.4, 3.8, z + d / 2 + 0.05], "#9FD3FF")

def tree(x, z, s=1.0):
    P([0.9 * s, 4 * s, 0.9 * s], [x, 2 * s, z], "#6B4423", shape="cylinder")
    P([4 * s, 4 * s, 4 * s], [x, 5 * s, z], "#3E8E3A", shape="sphere")

# town: street and houses
P([90, 0.1, 7], [0, 0.05, 9], "#3A3A40", noShadow=True)
for i, (bc, rc) in enumerate([("#E8D9B5", "#9E3B2E"), ("#BFD8E8", "#3B5A8C"), ("#F2C4C4", "#7A3B3B"), ("#D8E8BF", "#4C6B2E")]):
    house(-21 + i * 14, -9, bc, rc)
for x in (-28, -12, 6, 22, 30):
    tree(x, 16, 1.0 + 0.15 * (x % 3))

# car gag: road, walker, car (body + cabin + wheels move together)
P([60, 0.1, 7], [CAR[0], 0.05, CAR[1]], "#3A3A40", noShadow=True)
P([4.4, 1.3, 2.2], [CAR[0] - 30, 1.15, CAR[1]], "#D93030", id="car",
  keys=[{"t": "L4-0.2", "pos": [CAR[0] - 30, 1.15, CAR[1]]},
        {"t": "L4@Press", "pos": [CAR[0] - 3.6, 1.15, CAR[1]], "ease": "linear"},
        {"t": "L4@Press+0.25", "pos": [CAR[0] - 3.1, 1.15, CAR[1]], "ease": "out"}])
P([2.6, 1.1, 2.0], [-0.3, 1.2, 0], "#2B2F3A", parent="car")
for dx in (-1.4, 1.4):
    for dz in (-1.15, 1.15):
        P([1.1, 0.4, 1.1], [dx, -0.6, dz], "#151515", shape="cylinder", parent="car", rotX=PI / 2)
P([0.3, 0.3, 0.3], [2.25, 0.1, 0.7], "#000", glow="#FFF4C2", parent="car")
P([0.3, 0.3, 0.3], [2.25, 0.1, -0.7], "#000", glow="#FFF4C2", parent="car")

# sea and shark
P([50, 0.3, 30], [SEA[0], 0.15, SEA[1]], "#2C7FB8", alpha=0.85, noShadow=True)
P([3.6, 1.0, 1.2], [SEA[0] - 16, 0.6, SEA[1]], "#7D8B99", id="shark", shape="sphere",
  keys=[{"t": "L5-0.2", "pos": [SEA[0] - 16, 0.6, SEA[1]], "rotY": 0},
        {"t": "L5@Press", "pos": [SEA[0] - 3.2, 0.6, SEA[1]], "ease": "linear", "rotY": 0},
        {"t": "L5@turns", "pos": [SEA[0] - 3.6, 0.6, SEA[1] + 0.5], "rotY": 1.2},
        {"t": "L5.end+0.4", "pos": [SEA[0] - 12, 0.6, SEA[1] + 8], "rotY": 2.4, "ease": "in"}])
P([0.6, 1.4, 0.2], [-0.2, 0.9, 0], "#7D8B99", parent="shark", rotZ=-0.4)
P([0.8, 0.7, 0.2], [-1.9, 0.2, 0], "#7D8B99", parent="shark", rotZ=0.5)

# grandma's porch, office, school, kitchen
house(GRAN[0], GRAN[1] - 7, "#E9D8F2", "#6A4C93")
P([2.2, 1.0, 2.0], [GRAN[0] + 3, 0.5, GRAN[1] - 1.5], "#8B5A2B")
P([6, 2.6, 3], [OFFICE[0], 1.3, OFFICE[1]], "#5A4632")                   # desk
P([14, 9, 0.6], [OFFICE[0], 4.5, OFFICE[1] - 6], "#D5D8DD")             # back wall
P([3, 2, 0.2], [OFFICE[0] + 3, 5, OFFICE[1] - 5.6], "#2B2B2B")          # framed picture
P([18, 10, 0.6], [SCHOOL[0], 5, SCHOOL[1] - 8], "#E8DCC0")              # classroom wall
P([9, 3.8, 0.2], [SCHOOL[0], 5.2, SCHOOL[1] - 7.6], "#24452F")           # chalkboard
for i, x in enumerate((-4.5, 0, 4.5)):
    P([3, 2.2, 2], [SCHOOL[0] + x, 1.1, SCHOOL[1] + 4], "#B07A45")          # desks
P([0.5, 0.35, 0.5], [SCHOOL[0] + 4.5, 2.4, SCHOOL[1] + 4], "#111111", shape="sphere", id="spider",
  show=["L9@spider-0.1", "L10"])
P([16, 10, 0.6], [KITCHEN[0], 5, KITCHEN[1] - 6], "#F3E6C8")            # kitchen wall
P([8, 3.2, 2.4], [KITCHEN[0] - 3, 1.6, KITCHEN[1] - 4.5], "#FFFFFF")      # counter
P([2.6, 7, 2.4], [KITCHEN[0] + 5, 3.5, KITCHEN[1] - 4.5], "#C9D3DC")      # fridge

# neighbour's house on fire, Leo's old house on fire (warm glow blocks + light)
house(NEIGH[0], NEIGH[1] - 6, "#CFC2A8", "#4A3B30")
for dx, dy, h in ((-2.5, 7.5, 2.2), (1.5, 8, 3), (3.5, 7.2, 1.6), (-1, 6.8, 1.4)):
    P([1.4, h, 1.4], [NEIGH[0] + dx, dy, NEIGH[1] - 4], "#000", glow="#FF7A1A", show=["L12-0.5", "L13"])
lights.append({"pos": [NEIGH[0], 9, NEIGH[1] - 1], "color": "#FF8A2A", "intensity": 1.4, "range": 18})
house(FIRE[0], FIRE[1] - 6, "#D7C9E8", "#3C2F52")
for dx, dy, h in ((-2, 7.5, 2.6), (2, 7.8, 2.2), (0, 8.5, 3.4)):
    P([1.5, h, 1.5], [FIRE[0] + dx, dy, FIRE[1] - 4], "#000", glow="#FF6A10")
lights.append({"pos": [FIRE[0], 9, FIRE[1] - 1], "color": "#FF7A1A", "intensity": 1.6, "range": 18})

# lunch: tables + bench, school bus
P([7, 1.8, 3], [LUNCH[0], 0.9, LUNCH[1] - 2.5], "#9C6B3C")
P([7, 1.0, 1.2], [LUNCH[0], 0.5, LUNCH[1]], "#7A5230")
P([16, 6, 5.5], [LUNCH[0] + 4, 3.4, LUNCH[1] - 12], "#F2B705")
for i in range(5):
    P([2, 1.6, 0.2], [LUNCH[0] - 1 + i * 2.6, 4.6, LUNCH[1] - 9.2], "#9FD3FF")

# the Sky Bridge: two cliffs, glass deck panels, river far below
P([26, BH, 34], [WEST_EDGE - 13, BH / 2, 0], "#6E6A64")
P([26, BH, 34], [EAST_EDGE + 13, BH / 2, 0], "#6E6A64")
P([26, 0.8, 34], [WEST_EDGE - 13, BH + 0.4, 0], "#5E8F3A")
P([26, 0.8, 34], [EAST_EDGE + 13, BH + 0.4, 0], "#5E8F3A")
for x, z in ((WEST_EDGE - 18, -10), (WEST_EDGE - 8, 12), (EAST_EDGE + 10, -9), (EAST_EDGE + 19, 10)):
    P([1.2, 5, 1.2], [x, BH + 3.3, z], "#6B4423", shape="cylinder")
    P([5, 5, 5], [x, BH + 7, z], "#3E8E3A", shape="sphere")
P([36, 0.6, 60], [BX, 0.3, 0], "#2E86C1", alpha=0.9, noShadow=True)       # river
DECK = BH + 0.6
panels = [(x, f"panel{i}") for i, x in enumerate(range(WEST_EDGE + 3, EAST_EDGE, 6))]
for i, (x, pid) in enumerate(panels):
    fall_t = "L32@hanging-0.4" if i in (0, 1) else ("L26@floor+0.2" if i == 3 else "L31-0.6")
    if i == 3:
        fall_t = "L26@floor+0.25"
    P([5.9, 0.4, 6], [x, BH + 0.4, 0], "#BFEFFF", alpha=0.35, id=pid,
      fall={"t": fall_t, "spin": 0.8 + 0.2 * i, "g": 22})
P([36, 0.3, 0.3], [BX, BH + 1.6, 3.1], "#000", glow="#7FE6FF", fall={"t": "L32@hanging-0.3", "spin": 0.4, "g": 22})
P([36, 0.3, 0.3], [BX, BH + 1.6, -3.1], "#000", glow="#7FE6FF", fall={"t": "L32@hanging-0.3", "spin": 0.4, "g": 22})
P([34, 0.06, 0.12], [BX, BH + 0.62, 0], "#000", glow="#FFFFFF", show=["L23", "L26@floor+0.25"])   # crack line
P([7, 3, 7], [BX + 1, 0.8, 0], "#000", glow="#DFF6FF", shape="sphere", show=["L36@hit", "L36@hit+0.9"])  # splash

# ---------------------------------------------------------------- characters
def C(colors=None, pos=(0, 0, 0), yaw=0.0, button=True, **kw):
    d = {"position": list(pos), "rotationY": yaw}
    if colors:
        d["colors"] = colors
    if button is not True:
        d["button"] = button
    d.update(kw)
    return d

T = lambda c, l=None: {"torso": c, **({"legs": l} if l else {})}
chars = {
    "me": C(pos=(TOWN[0], 0, TOWN[1]), bob=False,
            button={"color": RED, "changes": [{"t": "L34@mine+0.1", "color": GREY}]},
            voice={"exaggeration": 0.5, "cfg_weight": 0.5}),
    "leo": C(T("#C4281C", "#27313B"), pos=(TOWN[0] + 3.2, 0, TOWN[1] + 0.4), yaw=-0.25,
             button={"color": PAINT, "changes": [{"t": "L27@flakes", "color": "#A86B6B"},
                                                  {"t": "L28@red-0.3", "color": RED},
                                                  {"t": "L30@Click", "color": GREY}]}),
    "c1": C(T("#3A7BD5", "#2B2B2B"), pos=(-4, 0, 3), yaw=0.3),
    "c2": C(T("#E67E22", "#34495E"), pos=(4.5, 0, 2.5), yaw=-0.4),
    "c3": C(T("#8E44AD", "#2C3E50"), pos=(-1.5, 0, 5.5), yaw=0.1),
    "walker": C(T("#2E8B57", "#333333"), pos=(CAR[0], 0, CAR[1]), yaw=-FACE_X,
                button={"color": RED, "changes": [{"t": "L4@Press", "color": GREY}]}),
    "swimmer": C(T("#FF8C1A", "#1F3A5F"), pos=(SEA[0], 0, SEA[1]), yaw=-FACE_X,
                 button={"color": RED, "changes": [{"t": "L5@Press", "color": GREY}]}),
    "grandma": C({"torso": "#7B5EA7", "legs": "#5B5B5B", "arms": "#F0C85A", "head": "#F0C85A"},
                 pos=(GRAN[0], 0, GRAN[1]), scale=0.95),
    "interviewer": C(T("#333B48", "#222222"), pos=(OFFICE[0], 0, OFFICE[1] - 2.5)),
    "applicant": C(T("#ECECEC", "#2A3E6B"), pos=(OFFICE[0] + 1, 0, OFFICE[1] + 3.2), yaw=PI),
    "teacher": C(T("#6B8E23", "#3B2F2F"), pos=(SCHOOL[0] + 6.5, 0, SCHOOL[1] - 3), yaw=-0.5),
    "kid1": C(T("#1ABC9C", "#2C3E50"), pos=(SCHOOL[0] - 4.5, 0, SCHOOL[1] + 6.2), yaw=PI),
    "kid2": C(T("#F1C40F", "#7F8C8D"), pos=(SCHOOL[0] + 4.5, 0, SCHOOL[1] + 6.2), yaw=PI),
    "kid3": C(T("#E84393", "#2D3436"), pos=(SCHOOL[0] - 9, 0, SCHOOL[1] + 6.2), yaw=PI),
    "mom": C({"torso": "#B85CA8", "legs": "#3B3B6D"}, pos=(KITCHEN[0] - 2, 0, KITCHEN[1]), yaw=0.5),
    "neighbor": C(T("#8B4513", "#2F2F2F"), pos=(NEIGH[0] - 1.8, 0, NEIGH[1] + 3), yaw=0.2),
    "brother": C(T("#A0522D", "#3A3A3A"), pos=(NEIGH[0] + 1.6, 0, NEIGH[1] + 3), yaw=-0.2,
                 button={"color": RED, "changes": [{"t": "L12@pressed", "color": GREY}]}),
    "leoKid": C(T("#C4281C", "#27313B"), pos=(FIRE[0], 0, FIRE[1] + 4), scale=0.72,
                button={"color": RED, "changes": [{"t": "L15@pressed", "color": GREY}]}),
}
for k in ("kid1", "kid2", "kid3", "teacher"):
    cb = chars[k].setdefault("button", {"color": RED, "changes": []})
    if k != "teacher":
        cb["changes"] = [{"t": f"L24@Click+{0.45 * i:.2f}", "color": GREY}
                         for i in [("kid1", "kid2", "kid3").index(k)]]
    else:
        cb["changes"] = [{"t": "L24@Kids", "color": GREY}]

# ---------------------------------------------------------------- moves (teleports between scenes use ease "step")
moves = []
def M(char, t, pos, yaw=None, ease="step"):
    m = {"char": char, "t": t, "pos": list(pos), "ease": ease}
    if yaw is not None:
        m["yaw"] = yaw
    moves.append(m)

# school: me + leo sit in class
M("me", "L9-0.05", (SCHOOL[0], 0, SCHOOL[1] + 6.2), PI)
M("leo", "L9-0.05", (SCHOOL[0] + 9, 0, SCHOOL[1] + 6.2), PI)
# kitchen with mom
M("me", "L10-0.05", (KITCHEN[0] + 2, 0, KITCHEN[1] + 1), -0.5)
# back in town for the intro of Leo
M("me", "L13-0.05", (TOWN[0], 0, TOWN[1]), 0.0)
M("leo", "L13-0.05", (TOWN[0] + 3.2, 0, TOWN[1] + 0.4), -0.25)
# lunch bench
M("me", "L18-0.05", (LUNCH[0] - 1.5, 0, LUNCH[1] + 0.6), PI)
M("leo", "L18-0.05", (LUNCH[0] + 1.5, 0, LUNCH[1] + 0.6), PI)
# the bridge: everyone walks along +x
y = DECK
M("teacher", "L20-0.05", (BX - 4, y, 1.5), FACE_X)
M("kid1", "L20-0.05", (BX - 8, y, -1.5), FACE_X)
M("kid2", "L20-0.05", (BX - 1, y, -1.8), FACE_X)
M("kid3", "L20-0.05", (BX + 3, y, 1.8), FACE_X)
M("me", "L20-0.05", (BX - 12, y, 0.5), FACE_X)
M("leo", "L20-0.05", (BX + 1, y, 0.4), FACE_X)
M("teacher", "L22", (BX + 2, y, 1.5), FACE_X, "linear")
M("kid1", "L22", (BX - 2, y, -1.5), FACE_X, "linear")
M("kid2", "L22", (BX + 5, y, -1.8), FACE_X, "linear")
M("kid3", "L22", (BX + 9, y, 1.8), FACE_X, "linear")
M("me", "L22", (BX - 6, y, 0.5), FACE_X, "linear")
M("leo", "L22", (BX + 7, y, 0.4), FACE_X, "linear")
# clicks: kids vanish to the east cliff
for i, k in enumerate(("kid1", "kid2", "kid3")):
    M(k, f"L24@Click+{0.45 * i + 0.05:.2f}", (EAST_EDGE + 6 + 2.5 * i, BH + 0.8, -4 + 3 * i), -FACE_X)
M("teacher", "L24@Kids", (EAST_EDGE + 14, BH + 0.8, 2), -FACE_X)
# I run to Leo
M("me", "L25@ran", (BX - 6, y, 0.5), FACE_X)
M("me", "L25.end", (BX + 4.6, y, 0.4), FACE_X, "io")
M("leo", "L25.end", (BX + 7, y, 0.4), -FACE_X, "step")
# floor drops a bit under us
M("me", "L26@floor+0.25", (BX + 4.6, y, 0.4), FACE_X)
M("me", "L26@floor+0.55", (BX + 4.6, y - 0.6, 0.4), FACE_X, "in")
M("leo", "L26@floor+0.25", (BX + 7, y, 0.4), -FACE_X)
M("leo", "L26@floor+0.55", (BX + 7, y - 0.6, 0.4), -FACE_X, "in")
# Leo presses: he is safe on the west edge, still holding me; I hang below the edge
M("leo", "L30@Click+0.05", (WEST_EDGE - 1.2, BH + 0.8, 0.3), FACE_X)
M("me", "L30@Click+0.05", (WEST_EDGE + 1.6, BH - 5.6, 0.3), -FACE_X)
# I press: I land on the mountain, Leo is the one hanging, then falls into the river
M("me", "L34@Click+0.05", (WEST_EDGE - 4, BH + 3.5, 1.8), FACE_X)
M("me", "L35+0.45", (WEST_EDGE - 4, BH + 0.8, 1.8), FACE_X, "out")
M("leo", "L34@Click+0.05", (WEST_EDGE + 1.6, BH - 5.6, 0.3), -FACE_X)
M("leo", "L36@slipped", (WEST_EDGE + 1.6, BH - 5.6, 0.3), -FACE_X)
M("leo", "L36@hit", (BX + 1, 0.2, 0.3), -FACE_X, "in")
# aftermath: Leo alone in the river; the class holds hands on the cliff
M("leo", "L37-0.05", (BX + 1, 0.0, 0.3), 0.0)
M("me", "L37-0.05", (WEST_EDGE - 6, BH + 0.8, -2), 0.0)
for i, k in enumerate(("kid1", "kid2", "kid3")):
    M(k, "L37-0.05", (WEST_EDGE - 6 + 2.6 * (i + 1), BH + 0.8, -2), 0.0)
M("teacher", "L37-0.05", (WEST_EDGE - 6 + 2.6 * 4, BH + 0.8, -2), 0.0)

# ---------------------------------------------------------------- actions
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})

A("me", "showWrist", "L0", "L1@press")
A("me", "press", "L1@press-0.1", "L1@trouble+0.3", 0.12)
A("me", "showWrist", "L2", "L2.end")
A("c1", "showWrist", "L2", "L3.end")
A("c2", "shrug", "L3@nobody", "L3.end")
A("c3", "think", "L3", "L3.end")
A("walker", "scared", "L4", "L4@Press")
A("walker", "press", "L4@Press-0.1", "L4@stops")
A("walker", "shocked", "L4@stops", "L4.end+0.3")
A("swimmer", "swim", "L5-0.3", "L5.end+0.3", 0.05)
A("c1", "guard", "L6", "L6.end+0.2")
A("c2", "guard", "L6", "L6.end+0.2")
A("c3", "guard", "L6", "L6.end+0.2")
A("grandma", "brag", "L7", "L7.end+0.2")
A("interviewer", "think", "L8", "L8.end+0.2")
A("applicant", "guard", "L8@pressed", "L8.end+0.2")
A("teacher", "point", "L9@button", "L9@spider")
A("kid2", "scared", "L9@spider", "L10")
A("kid1", "laugh", "L9@spider+0.2", "L10")
for k in ("me", "leo", "kid1", "kid2", "kid3"):
    A(k, "sit", "L9-0.05", "L9@spider" if k in ("kid1", "kid2") else "L10-0.05", 0.01)
A("mom", "point", "L11@Never", "L11@touching+0.3")
A("me", "sad", "L11@trouble", "L11.end")
A("brother", "holdR", "L12@brother", "L12.end+0.3")
A("neighbor", "holdL", "L12@brother", "L12@pressed")
A("brother", "press", "L12@pressed-0.1", "L12.end+0.3", 0.1)
A("neighbor", "shocked", "L12@pressed", "L12.end+0.4")
A("me", "showWrist", "L13@button", "L13.end+0.2")
A("leo", "wave", "L14", "L14@button")
A("leo", "showWrist", "L14@button", "L14.end+0.2")
A("leoKid", "scared", "L15", "L15@pressed")
A("leoKid", "press", "L15@pressed-0.1", "L15.end")
A("leo", "sad", "L16", "L16.end+0.3")
A("me", "point", "L17@promise", "L17@ever")
A("me", "holdR", "L17@ever", "L17.end+0.2")
for k in ("me", "leo"):
    A(k, "sit", "L18-0.05", "L19.end", 0.01)
A("leo", "think", "L19", "L19.end")
A("kid1", "walk", "L20", "L22")
A("kid2", "walk", "L20", "L22")
A("kid3", "walk", "L20", "L22")
A("teacher", "walk", "L20", "L22")
A("me", "walk", "L20", "L22")
A("leo", "walk", "L20", "L22")
for k in ("me", "leo", "kid1", "kid2", "kid3", "teacher"):
    A(k, "shocked", "L22@Crack", "L24")
for i, k in enumerate(("kid1", "kid2", "kid3")):
    A(k, "press", f"L24@Click+{0.45 * i - 0.3:.2f}", f"L24@Click+{0.45 * i + 0.05:.2f}", 0.08)
A("teacher", "press", "L24@Kids-0.3", "L24@Kids", 0.08)
A("leo", "scared", "L24", "L25.end")
A("me", "run", "L25@ran", "L25.end")
A("me", "holdL", "L26@grabbed", "L30@Click")
A("leo", "holdL", "L26@grabbed", "L30@Click")
A("me", "shocked", "L29", "L29.end")
A("leo", "press", "L30@pressed-0.1", "L30@Click", 0.1)
# hanging: Leo reaches down from the edge, I hang with my arm up
A("leo", "reachDown", "L30@Click+0.05", "L34@Click+0.05", 0.05)
A("me", "flail", "L30@Click+0.05", "L34@squeezed", 0.05)
A("me", "press", "L34@pressed-0.1", "L34@Click+0.05", 0.1)
A("leo", "flail", "L34@Click+0.05", "L36@hit", 0.05)
A("me", "cheer", "L35@landed+0.4", "L35@trouble")
A("leo", "swim", "L36@hit+0.2", "L36.end+0.3", 0.1)
A("leo", "sad", "L37", "L38.end+1")
for k in ("me", "kid1", "kid2", "kid3"):
    A(k, "holdL", "L37@nobody", "L38.end+1")
for k in ("kid1", "kid2", "kid3", "teacher"):
    A(k, "holdR", "L37@nobody", "L38.end+1")
A("me", "showWrist", "L38", "L38@Best")

# ---------------------------------------------------------------- script.json
dialogue = []
for i, (text, focus, shots) in enumerate(L):
    d = {"char": "me", "text": text, "focus": focus, "shot": shots, "cut": True}
    dialogue.append(d)

script = {
    "title": "The Button 🔴",
    "fps": 30,
    "lighting": "cinematic",
    "captionStyle": "gneef",
    "buttons": True,
    "pause": 0.2,
    "tail": 1.2,
    "characters": chars,
    "dialogue": dialogue,
    "actions": acts,
    "moves": moves,
    "props": props,
    "lights": lights,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")
json.dump(script, open(out, "w"), indent=1)
print(f"wrote {out}: {len(dialogue)} lines, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves")
