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
    ("A shark swims at you? Press. It turns around like it forgot something.", "swimmer", ["wide", "wide", "side"]),
    ("So people guard their buttons like gold.", "c3", ["medium", "close"]),
    ("My grandma brags that she's kept hers for ninety years.", "grandma", ["low", "wrist"]),
    ("Job interviews ask if you're pressed or unpressed.", "interviewer", ["two", "close"]),
    ("At school we have button safety class, where they tell you to never press it for a test. Or a spider.", "teacher", ["wide", "medium", "close", "close"]),
    ("Mom has one more rule, and she says it every morning.", "mom", ["two", "close"]),
    ("Never hold hands with someone when they press. The trouble doesn't disappear. It jumps to whoever you're touching.", "mom", ["face", "close", "medium"]),
    ("That's how our neighbor lost his house. His brother grabbed his hand and pressed.", "neighbor", ["wide", "two", "wrist"]),
    ("Me? My button is still bright red.", "me", ["close", "wrist"]),
    ("My best friend Leo's button is grey.", "leo", ["medium", "wrist"]),
    ("He pressed it when he was six, the night his house caught fire.", "leoKid", ["wide", "wrist"]),
    ("So he's got nothing left.", "leo", ["face"]),
    ("That's why I made him a promise. If you're ever in trouble, I've got you.", "me", ["two", "close"]),
    ("And for six years, Leo never left my side. At lunch, on the bus, he was always right next to me.", "me", ["two", "medium", "two"]),
    ("I thought that was just friendship.", "leo", ["close", "face"]),
    ("Until the field trip to the Sky Bridge.", [270, 40, 0], ["establish"]),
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
    ("Leo slipped off the edge and hit the river with a huge splash. He's fine. He's just really wet.", "leo", ["wide", "high", "high"]),
    ("Now his button really is grey, and nobody holds Leo's hand anymore.", "leo", ["wrist", "wide"]),
    ("Mine's grey too. Best press I ever made.", "me", ["wrist", "close"]),
]

# ---------------------------------------------------------------- world layout (studs; R6 character = 5 studs tall)
# Sets sit 110 studs apart so big buildings don't show up in each other's shots.
TOWN, CAR, SEA, GRAN, OFFICE = (0, 0), (-110, 0), (-110, -120), (0, -120), (110, 0)
SCHOOL, KITCHEN, NEIGH, FIRE, LUNCH = (110, -120), (-110, 120), (0, 120), (110, 120), (220, 120)
BX, BH = 270, 40.0           # bridge centre x, deck height
WEST_EDGE, EAST_EDGE = BX - 18, BX + 18
FACE_X = PI / 2              # yaw that faces +x

props, lights = [], []
def P(size, pos, color, **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

WHITE, CONCRETE, GLASS = "#F2F2F2", "#9A9A9A", "#8FC9EA"

def window(x, y, z, w=5, h=5):
    """Framed window on a wall facing +z; z = wall face."""
    P([w + 0.8, h + 0.8, 0.3], [x, y, z + 0.1], WHITE)
    P([w, h, 0.4], [x, y, z + 0.15], GLASS)
    P([0.3, h, 0.5], [x, y, z + 0.2], WHITE)
    P([w, 0.3, 0.5], [x, y, z + 0.2], WHITE)
    P([w + 1.4, 0.4, 1.0], [x, y - h / 2 - 0.5, z + 0.4], WHITE)

def house(x, zf, body, roof, w=24, d=18, wall=12, door="#6B4226", chimney=True):
    """Roblox-style house: front faces +z, front wall at z = zf. Door 4x7.5 (character is 5 tall)."""
    zc = zf - d / 2
    P([w + 1.2, 1, d + 1.2], [x, 0.5, zc], CONCRETE)                      # foundation
    P([w, wall, d], [x, 1 + wall / 2, zc], body)                             # walls
    P([w + 0.6, 0.8, d + 0.6], [x, 1 + wall + 0.4, zc], WHITE)              # trim
    for cx in (x - w / 2, x + w / 2):                                        # corner posts
        for cz in (zf, zf - d):
            P([0.8, wall, 0.8], [cx, 1 + wall / 2, cz], WHITE)
    rh, half = d * 0.38, d / 2 + 1.2                                         # gable roof from two wedges
    ry = 1 + wall + 0.8 + rh / 2
    P([w + 2.4, rh, half], [x, ry, zc + half / 2], roof, shape="wedge")
    P([w + 2.4, rh, half], [x, ry, zc - half / 2], roof, shape="wedge", rotY=PI)
    P([w + 2.6, 0.5, 0.9], [x, ry + rh / 2, zc], roof)                       # ridge cap
    P([5.2, 8.4, 0.3], [x, 1 + 4.2, zf + 0.1], WHITE)                       # door frame
    P([4, 7.5, 0.5], [x, 1 + 3.75, zf + 0.2], door)                          # door
    P([0.5, 0.5, 0.5], [x + 1.4, 1 + 3.6, zf + 0.55], "#E0B840", shape="sphere")
    P([7, 0.6, 3], [x, 0.3, zf + 1.5], CONCRETE)                             # step
    for wx in (x - w / 4 - 1, x + w / 4 + 1):
        window(wx, 1 + 6.5, zf)
    if chimney:
        P([2.6, rh + 3, 2.6], [x + w / 4, 1 + wall + 0.8 + (rh + 3) / 2 + 1.5, zc - d / 6], "#8E4B36")
    return 1 + wall + 0.8 + rh                                               # roof ridge height

def tree(x, z, s=1.0):
    P([1.6 * s, 9 * s, 1.6 * s], [x, 4.5 * s, z], "#6B4423", shape="cylinder")
    P([9 * s, 8 * s, 9 * s], [x, 11 * s, z], "#3E8E3A", shape="sphere")
    P([6 * s, 5 * s, 6 * s], [x + 2 * s, 14 * s, z - 1 * s], "#4AA046", shape="sphere")

def street(cx, cz, length, along_x=True):
    """Road 14 wide with a dashed yellow centre line and sidewalks."""
    sz = (lambda a, b: [a, 0.1, b]) if along_x else (lambda a, b: [b, 0.1, a])
    pz = (lambda o: [cx, 0.05, cz + o]) if along_x else (lambda o: [cx + o, 0.05, cz])
    P(sz(length, 14), pz(0), "#3A3A40", noShadow=True, floor=True)
    for o in (-9.5, 9.5):
        P(sz(length, 5)[:1] + [0.4] + sz(length, 5)[2:], [*pz(o)[:1], 0.2, *pz(o)[2:]], "#BDBDBD", floor=True)
    for k in range(int(length // 8)):
        off = -length / 2 + 4 + k * 8
        P([4, 0.12, 0.4] if along_x else [0.4, 0.12, 4], [cx + off, 0.1, cz] if along_x else [cx, 0.1, cz + off], "#F2C94C", noShadow=True)

# town: houses behind the group, a street in front of them
for i, (bc, rc) in enumerate([("#E8D9B5", "#9E3B2E"), ("#BFD8E8", "#3B5A8C"), ("#F2C4C4", "#7A3B3B"), ("#D8E8BF", "#4C6B2E")]):
    house(-45 + i * 30, -9, bc, rc)
street(0, 21, 160)
for x in (-60, -30, 0, 30, 60):
    tree(x + 15, -2, 0.8)

# car gag: a road through a neighbourhood, the walker crossing, a car that stops just short
street(CAR[0], CAR[1], 160)
house(CAR[0] - 30, CAR[1] - 13, "#F0E2C0", "#7A3B3B")
house(CAR[0] + 15, CAR[1] - 13, "#C9DDEA", "#3B5A8C")
tree(CAR[0] - 8, CAR[1] - 16, 0.9)
CY = 2.0
P([11, 2.4, 5.4], [CAR[0] - 50, CY, CAR[1]], "#D93030", id="car",
  keys=[{"t": "L4-0.2", "pos": [CAR[0] - 50, CY, CAR[1]]},
        {"t": "L4@Press", "pos": [CAR[0] - 7.4, CY, CAR[1]], "ease": "linear"},
        {"t": "L4@Press+0.25", "pos": [CAR[0] - 6.8, CY, CAR[1]], "ease": "out"}])
P([6, 2.2, 5.0], [-0.6, 2.3, 0], "#2B2F3A", parent="car")                    # cabin (dark glass)
P([6.2, 0.4, 5.1], [-0.6, 3.4, 0], "#D93030", parent="car")                   # roof
for dx in (-3.6, 3.6):
    for dz in (-2.6, 2.6):
        P([2.4, 1.0, 2.4], [dx, -0.8, dz], "#151515", shape="cylinder", parent="car", rotX=PI / 2)
for dz in (-1.8, 1.8):
    P([0.4, 0.7, 1.0], [5.55, 0.2, dz], "#000", glow="#FFF4C2", parent="car")
P([0.4, 0.5, 4.6], [5.55, -0.8, 0], "#BDBDBD", parent="car")                  # bumper

# sea and shark (water surface at y 0.3; the swimmer floats there)
P([120, 0.25, 80], [SEA[0], 0.175, SEA[1]], "#2C8FC8", alpha=0.88, noShadow=True, water=True)
P([40, 0.6, 20], [SEA[0], 0.3, SEA[1] + 48], "#E8D39A")                        # beach
# the shark: half under water, dark back, white belly, tall dorsal fin, tail, side fins, eyes. Faces +x.
SHARK_Y, K = 0.6, 1.5          # K: shark scale (1.5 = 8 studs long, bigger than the swimmer)
def SP(size, pos, color, **kw):  # a shark part, sized and placed relative to the body
    P([v * K for v in size], [v * K for v in pos], color, parent="shark", **kw)
P([5.4 * K, 1.5 * K, 1.8 * K], [SEA[0] - 20, SHARK_Y, SEA[1]], "#3A4A5C", id="shark", shape="sphere", wake=True,
  keys=[{"t": "L5-0.2", "pos": [SEA[0] - 20, SHARK_Y, SEA[1]], "rotY": 0},
        {"t": "L5@Press", "pos": [SEA[0] - 6.0, SHARK_Y, SEA[1]], "ease": "linear", "rotY": 0},
        {"t": "L5@turns", "pos": [SEA[0] - 6.4, SHARK_Y, SEA[1] + 0.6], "rotY": 1.2},
        {"t": "L5.end+0.4", "pos": [SEA[0] - 16, SHARK_Y, SEA[1] + 10], "rotY": 2.4, "ease": "in"}])
SP([4.6, 0.9, 1.5], [0.2, -0.32, 0], "#E9EEF2", shape="sphere")                 # belly
SP([0.3, 2.0, 2.0], [-0.3, 1.45, 0], "#3A4A5C", shape="wedge", rotY=PI / 2)      # dorsal fin
SP([0.25, 1.5, 1.1], [-3.0, 0.75, 0], "#3A4A5C", shape="wedge", rotY=PI / 2)     # tail, upper lobe
SP([0.25, 0.8, 0.8], [-2.95, -0.2, 0], "#3A4A5C", shape="wedge", rotY=PI / 2, rotX=PI)   # tail, lower lobe
for dz in (-1, 1):
    SP([1.1, 0.12, 0.8], [0.5, -0.3, 0.95 * dz], "#3A4A5C", rotY=-0.5 * dz)      # side fins
    SP([0.22, 0.22, 0.22], [1.95, 0.3, 0.66 * dz], "#0B0B0B", shape="sphere")    # eyes

# grandma's porch
house(GRAN[0], GRAN[1] - 5, "#E9D8F2", "#6A4C93")
P([26, 0.2, 6], [GRAN[0], 0.1, GRAN[1] - 2], "#A47148", floor=True)                      # porch deck
P([3, 2.4, 3], [GRAN[0] + 5, 1.2, GRAN[1] - 2], "#8B5A2B")                    # rocking chair seat
tree(GRAN[0] - 20, GRAN[1] + 4, 0.9)

def room(cx, cz, wall_color, floor_color, w=40, d=24, h=14):
    """Interior set: floor, back wall and two side walls, open to the camera (+z)."""
    P([w, 0.2, d], [cx, 0.1, cz], floor_color, noShadow=True, floor=True)
    P([w, h, 1], [cx, h / 2, cz - d / 2], wall_color)
    for sx in (-1, 1):
        P([1, h - 0.05, d - 1.02], [cx + sx * w / 2, (h - 0.05) / 2, cz + 0.51], wall_color)
    P([w, 0.6, 1.2], [cx, 0.3, cz - d / 2 + 0.6], WHITE)                       # skirting

# office: interviewer behind a desk, applicant facing them
room(OFFICE[0], OFFICE[1] - 2, "#D5D8DD", "#6E7B8B")
P([9, 0.5, 4], [OFFICE[0], 3.1, OFFICE[1]], "#5A4632")                         # desk top
for sx in (-1, 1):
    P([0.6, 2.9, 3.6], [OFFICE[0] + sx * 4.1, 1.45, OFFICE[1]], "#4A3828")
P([1.8, 0.15, 1.3], [OFFICE[0] + 3, 3.45, OFFICE[1] - 0.4], "#222222")          # laptop (closed)
P([6, 4, 0.3], [OFFICE[0] + 6, 8, OFFICE[1] - 13.3], "#2B2B2B")                 # framed picture
P([5.4, 3.4, 0.2], [OFFICE[0] + 6, 8, OFFICE[1] - 13.1], "#5C8FB8")
window(OFFICE[0] - 8, 8, OFFICE[1] - 13.5, 8, 5)
P([1.6, 2.4, 1.6], [OFFICE[0] - 14, 1.2, OFFICE[1] - 10], "#8B5A2B", shape="cylinder")
P([3.4, 3.4, 3.4], [OFFICE[0] - 14, 4, OFFICE[1] - 10], "#3E8E3A", shape="sphere")

# school: classroom with a chalkboard and desks
room(SCHOOL[0], SCHOOL[1], "#E8DCC0", "#B98B5A")
P([16, 6.4, 0.3], [SCHOOL[0], 7.4, SCHOOL[1] - 11.4], "#5A3A22")                 # board frame
P([15, 5.6, 0.4], [SCHOOL[0], 7.4, SCHOOL[1] - 11.3], "#24452F")                # chalkboard
P([7, 3, 3], [SCHOOL[0] + 10, 1.5, SCHOOL[1] - 6], "#8B5A2B")                   # teacher desk
for x in (-9, -4.5, 0, 4.5, 9):
    P([3.6, 0.4, 2.6], [SCHOOL[0] + x, 2.8, SCHOOL[1] + 4], "#C98F52")          # desk tops
    P([3.2, 2.6, 0.3], [SCHOOL[0] + x, 1.3, SCHOOL[1] + 2.9], "#7A5230")
window(SCHOOL[0] - 13, 8, SCHOOL[1] - 11.5, 6, 5)
P([0.5, 0.35, 0.5], [SCHOOL[0] + 4.5, 3.2, SCHOOL[1] + 4], "#111111", shape="sphere", id="spider",
  show=["L9@spider-0.1", "L10"])

# kitchen
room(KITCHEN[0], KITCHEN[1], "#F3E6C8", "#E5E5E5")
P([12, 3.2, 3], [KITCHEN[0] - 4, 1.6, KITCHEN[1] - 10], WHITE)                  # counter
P([12.2, 0.4, 3.2], [KITCHEN[0] - 4, 3.4, KITCHEN[1] - 10], "#3A3A40")          # worktop
P([12, 3, 1.8], [KITCHEN[0] - 4, 9, KITCHEN[1] - 11], WHITE)                     # wall cabinets
P([4, 8, 3.2], [KITCHEN[0] + 6, 4, KITCHEN[1] - 10], "#C9D3DC")                  # fridge
P([0.3, 2.5, 0.3], [KITCHEN[0] + 4.6, 5.5, KITCHEN[1] - 8.3], "#888888")
window(KITCHEN[0] - 4, 8.5, KITCHEN[1] - 11.5, 5, 3)
P([5, 2.6, 3], [KITCHEN[0] + 9, 1.3, KITCHEN[1] + 4], "#9C6B3C")                 # table

# neighbour's house on fire, Leo's old house on fire (glowing fire blocks + warm lights)
top = house(NEIGH[0], NEIGH[1] - 4, "#CFC2A8", "#4A3B30")
for dx, dz, h in ((-6, -6, 5), (2, -9, 7), (7, -5, 4), (-1, -3, 3.5), (-9, -10, 4)):
    P([3, h, 3], [NEIGH[0] + dx, top - 3 + h / 2, NEIGH[1] - 4 + dz], "#000", glow="#FF7A1A", show=["L12-0.5", "L13"],
      **({"id": "neighFire"} if h == 7 else {}))
lights.append({"pos": [NEIGH[0], top, NEIGH[1] + 6], "color": "#FF8A2A", "intensity": 1.4, "range": 34})
top = house(FIRE[0], FIRE[1] - 4, "#D7C9E8", "#3C2F52")
for dx, dz, h in ((-5, -6, 6), (3, -9, 8), (8, -5, 4.5), (0, -3, 4)):
    P([3.2, h, 3.2], [FIRE[0] + dx, top - 3 + h / 2, FIRE[1] - 4 + dz], "#000", glow="#FF6A10", **({"id": "fire"} if h == 8 else {}))
lights.append({"pos": [FIRE[0], top, FIRE[1] + 6], "color": "#FF7A1A", "intensity": 1.6, "range": 34})

# lunch: table and bench outside, a full-size school bus behind
P([9, 0.5, 4], [LUNCH[0], 3, LUNCH[1] + 3.6], "#9C6B3C")
for sx in (-1, 1):
    P([0.6, 2.8, 3.4], [LUNCH[0] + sx * 4, 1.4, LUNCH[1] + 3.6], "#7A5230")
P([9, 0.5, 1.6], [LUNCH[0], 0.25, LUNCH[1] + 1.0], "#7A5230", noCollide=True)                     # bench under the seated hips
P([36, 9, 9], [LUNCH[0] + 6, 5.5, LUNCH[1] + 22], "#F2B705", id="bus")
P([36.2, 0.7, 9.2], [LUNCH[0] + 6, 4.2, LUNCH[1] + 22], "#1A1A1A")
for i in range(7):
    P([3.4, 2.8, 0.2], [LUNCH[0] - 9 + i * 4.6, 7.6, LUNCH[1] + 17.45], "#9FD3FF")
for dx in (-11, 11):
    P([3.2, 1.4, 3.2], [LUNCH[0] + 6 + dx, 1.6, LUNCH[1] + 17.5], "#151515", shape="cylinder", rotX=PI / 2)
tree(LUNCH[0] - 18, LUNCH[1] - 6, 0.9)

# the Sky Bridge: two cliffs, glass deck panels, river far below
P([26, BH, 34], [WEST_EDGE - 13, BH / 2, 0], "#6E6A64")
P([26, BH, 34], [EAST_EDGE + 13, BH / 2, 0], "#6E6A64")
P([26, 0.8, 34], [WEST_EDGE - 13, BH + 0.4, 0], "#5E8F3A")
P([26, 0.8, 34], [EAST_EDGE + 13, BH + 0.4, 0], "#5E8F3A")
for x, z in ((WEST_EDGE - 18, -10), (WEST_EDGE - 8, 12), (EAST_EDGE + 10, -9), (EAST_EDGE + 19, 10)):
    P([1.6, 9, 1.6], [x, BH + 5.3, z], "#6B4423", shape="cylinder")
    P([9, 8, 9], [x, BH + 11.5, z], "#3E8E3A", shape="sphere")
P([36, 0.55, 60], [BX, 0.325, 0], "#2E86C1", alpha=0.9, noShadow=True, water=True, id="river")       # river
DECK = BH + 0.6
panels = [(x, f"panel{i}") for i, x in enumerate(range(WEST_EDGE + 3, EAST_EDGE, 6))]
for i, (x, pid) in enumerate(panels):
    fall_t = "L32@hanging-0.4" if i in (0, 1) else ("L26@floor+0.25" if i == 3 else "L31-0.6")
    P([5.9, 0.4, 6], [x, BH + 0.4, 0], "#BFEFFF", alpha=0.35, id=pid,
      fall={"t": fall_t, "spin": 0.8 + 0.2 * i, "g": 22})
P([36, 0.3, 0.3], [BX, BH + 1.6, 3.1], "#000", glow="#7FE6FF", fall={"t": "L32@hanging-0.3", "spin": 0.4, "g": 22})
P([36, 0.3, 0.3], [BX, BH + 1.6, -3.1], "#000", glow="#7FE6FF", fall={"t": "L32@hanging-0.3", "spin": 0.4, "g": 22})
P([34, 0.06, 0.12], [BX, BH + 0.62, 0], "#000", glow="#FFFFFF", show=["L23", "L26@floor+0.25"], id="crack")   # crack line
P([7, 3, 7], [BX + 1, 0.8, 0], "#000", glow="#DFF6FF", shape="sphere", show=["L36@hit", "L36@hit+0.9"], id="splash")  # splash

# ---------------------------------------------------------------- characters
def C(colors=None, pos=(0, 0, 0), yaw=0.0, button=True, **kw):
    d = {"position": list(pos), "rotationY": yaw}
    if colors:
        d["colors"] = colors
    if button is not True:
        d["button"] = button
    d.update(kw)
    return d

SKIN = "#CC8E69"   # Roblox "Nougat": everyone except the noob narrator has a skin-tone head and arms
T = lambda c, l=None: {"torso": c, "head": SKIN, "arms": SKIN, **({"legs": l} if l else {})}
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
    "swimmer": C(T("#FF8C1A", "#1F3A5F"), pos=(SEA[0], 0.7, SEA[1]), yaw=-FACE_X,
                 button={"color": RED, "changes": [{"t": "L5@Press", "color": GREY}]}),
    "grandma": C({"torso": "#7B5EA7", "legs": "#5B5B5B", "arms": SKIN, "head": SKIN},
                 pos=(GRAN[0], 0, GRAN[1]), scale=0.95),
    "interviewer": C(T("#333B48", "#222222"), pos=(OFFICE[0], 0, OFFICE[1] - 3.0)),
    "applicant": C(T("#ECECEC", "#2A3E6B"), pos=(OFFICE[0] + 1, 0, OFFICE[1] + 3.2), yaw=PI),
    "teacher": C(T("#6B8E23", "#3B2F2F"), pos=(SCHOOL[0] + 6.5, 0, SCHOOL[1] - 3), yaw=-0.5),
    "kid1": C(T("#1ABC9C", "#2C3E50"), pos=(SCHOOL[0] - 4.5, 0, SCHOOL[1] + 6.2), yaw=PI),
    "kid2": C(T("#F1C40F", "#7F8C8D"), pos=(SCHOOL[0] + 4.5, 0, SCHOOL[1] + 6.2), yaw=PI),
    "kid3": C(T("#E84393", "#2D3436"), pos=(SCHOOL[0] - 9, 0, SCHOOL[1] + 6.2), yaw=PI),
    "mom": C({"torso": "#B85CA8", "legs": "#3B3B6D", "head": SKIN, "arms": SKIN}, pos=(KITCHEN[0] - 2, 0, KITCHEN[1]), yaw=0.5),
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

# accessories (user's Roblox hats/hair; presets in ACCESSORIES in src/engine.js). "me" wears the scarf by default.
for k, acc in {"leo": ["redCap"], "leoKid": ["redCap"], "grandma": ["bunHair", "roundGlasses"], "mom": ["longHair"],
               "teacher": ["shortHair", "glasses"], "interviewer": ["topHat"]}.items():
    chars[k]["accessories"] = acc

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
M("me", "L30@Click+0.05", (WEST_EDGE + 1.6, BH - 5.6, 0.3), FACE_X)  # hang facing out, so the face can be filmed
# I press: I land on the mountain, Leo is the one hanging, then falls into the river
M("me", "L34@Click+0.05", (WEST_EDGE - 4, BH + 3.5, 1.8), FACE_X)
M("me", "L35+0.45", (WEST_EDGE - 4, BH + 0.8, 1.8), FACE_X, "out")
M("leo", "L34@Click+0.05", (WEST_EDGE + 1.6, BH - 5.6, 0.3), FACE_X)
M("leo", "L36@slipped", (WEST_EDGE + 1.6, BH - 5.6, 0.3), FACE_X)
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

A("me", "press", "L1@press-0.1", "L1@trouble+0.3", 0.12)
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
    A(k, "press", f"L24@Click{0.45 * i - 0.3:+.2f}", f"L24@Click+{0.45 * i + 0.05:.2f}", 0.08)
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


# ---------------------------------------------------------------- expressions (assets/faces/<name>.png; default smile if missing)
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})

F("walker", "scared", "L4", "L4@Press")
F("walker", "shocked", "L4@Press", "L4.end+0.3")
F("swimmer", "scared", "L5", "L5@turns")
F("grandma", "smug", "L7", "L7.end+0.2")
F("kid2", "scared", "L9@spider", "L10")
F("kid1", "laugh", "L9@spider+0.2", "L10")
F("mom", "angry", "L11@Never", "L11@touching+0.3")
F("neighbor", "shocked", "L12@pressed", "L13")
F("brother", "evil", "L12@brother", "L13")
F("leoKid", "scared", "L15", "L15@pressed")
F("leo", "sad", "L16", "L16.end+0.3")
F("me", "determined", "L17@promise", "L17.end+0.2")
F("leo", "evil", "L19", "L19.end")
for k in ("me", "leo", "kid1", "kid2", "kid3", "teacher"):
    F(k, "shocked", "L22@Crack", "L24")
F("leo", "scared", "L24", "L26@grabbed")
F("me", "determined", "L25@ran", "L26")
F("me", "shocked", "L27@flakes", "L29.end")
F("leo", "evil", "L29", "L31.end")
F("me", "scared", "L31", "L33@forgot")
F("leo", "evil", "L33", "L34@pressed")
F("me", "angry", "L33@forgot", "L34@Click")
F("me", "happy", "L35@landed", "L35@trouble")
F("leo", "shocked", "L34@Click+0.05", "L36@hit")
F("leo", "sad", "L36@fine", "L38.end+1")
F("me", "smug", "L38@Best", "L38.end+1")

# ---------------------------------------------------------------- script.json
dialogue = []
for i, (text, focus, shots) in enumerate(L):
    d = {"char": "me", "text": text, "focus": focus, "shot": shots, "cut": True}
    SHOW = {4: ["car", "walker"], 5: ["shark", "swimmer"], 7: ["grandma"], 8: ["interviewer", "applicant"], 9: ["teacher", "spider"],
            11: ["mom"], 12: ["neighbor", "brother", "neighFire"], 15: ["leoKid", "fire"], 18: ["bus"], 21: ["river"], 23: ["crack"],
            26: ["leo"], 31: ["leo"], 36: ["leo", "splash"], 37: ["leo"]}
    if i in SHOW:
        d["show"] = SHOW[i]   # things the line mentions: --check-view reports how long each is clearly on screen
    if i == 5:  # swimmer's head is at the waterline: aim the shots low so the face shows
        d["shotOpts"] = {"tweak": {"ty": 1.4, "h": 2.4}}
        d["focusList"] = [[SEA[0] - 5, 0, SEA[1], PI / 2 - 0.45], [SEA[0] - 3, 0, SEA[1] + 1, -2.2], "shark"]   # behind the swimmer as the shark comes; then from the front: swimmer face + shark turning away
    # hand-placed cameras where the thing mentioned is far from the speaker: low in front, looking up past them to the roof fire / bus / river
    if i == 12:
        d["shotOpts"] = [{"pos": [NEIGH[0], 3, NEIGH[1] + 21], "endPos": [NEIGH[0], 3, NEIGH[1] + 19.5], "target": [NEIGH[0], 8.2, NEIGH[1] - 2], "fov": 50}]
    if i == 15:
        d["shotOpts"] = [{"pos": [FIRE[0], 2.5, FIRE[1] + 18], "endPos": [FIRE[0], 2.5, FIRE[1] + 17], "target": [FIRE[0], 7.5, FIRE[1] - 6], "fov": 56}]
    if i == 18:
        d["shotOpts"] = [{"pos": [LUNCH[0] + 3, 4.5, LUNCH[1] - 30], "endPos": [LUNCH[0] + 3, 4.5, LUNCH[1] - 28], "target": [LUNCH[0] + 3, 5, LUNCH[1] + 10], "fov": 46}]
    if i == 21:
        d["focusList"] = [[BX, BH, 0, 0], "teacher"]
        d["shotOpts"] = [{"pos": [BX - 40, 28, 40], "endPos": [BX - 37, 28, 37], "target": [BX, 16, 0], "fov": 50}]
    dialogue.append(d)

script = {
    "title": "The Button 🔴",
    "faces": {"sad": "/assets/faces/nervous.png", "determined": "/assets/faces/angry.png"},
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
