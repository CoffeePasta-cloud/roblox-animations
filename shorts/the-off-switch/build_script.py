"""Generates script.json for "The Off Switch". Run: python3 shorts/the-off-switch/build_script.py

Times use dialogue anchors ("L12", "L12.end", "L12@word", with +/- offsets), so the
staging follows the voice whatever length each TTS line comes out at.
"""
import json
import math
import os

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- story, one TTS line per beat
# (speaker, text, focus, shot types for the line's cuts, things it mentions)
L = [
    ("me", "In this world, everyone gets a superpower on their thirteenth birthday.", "bday", ["low", "medium"], ["bday", "cake"]),
    ("me", "You see, my bus driver teleports the whole bus.", "driver", ["wide", "wide"], ["bus", "driver"]),
    ("me", "The lunch lady has six arms.", "lunch", ["medium", "close"], ["lunch"]),
    ("me", "And my grandma reheats soup just by staring at it.", "grandma", ["medium", "medium"], ["grandma", "bowl"]),
    ("me", "Me? I just turned thirteen.", "me", ["close"], None),
    ("me", "And my power is turning things off and on again.", "me", ["medium", "medium"], ["vending"]),
    ("me", "That's it.", "me", ["face"], None),
    ("me", "Like tech support, but sadder.", "me", ["close"], None),
    ("me", "The whole school laughed so hard, a kid flew through the ceiling.", "k3", ["wide", "wide"], ["k3"]),
    ("me", "I tried it on a bully's fire punch.", "bully", ["side", "medium"], ["bully", "fist"]),
    ("me", "Click. Off. Click. On.", "me", ["close", "medium"], None),
    ("me", "It came back fully charged.", "bully", ["medium"], ["bully", "fist2"]),
    ("me", "Only my best friend Kai didn't laugh.", "kai", ["medium", "close"], ["kai"]),
    ("me", "Kai can copy any power, just by shaking your hand.", "kai", ["medium", "close"], ["kai"]),
    ("me", "He shook hands with every kid in school.", "kai", ["wide", "wide"], ["kai"]),
    ("me", "Every kid, except me.", "me", ["medium", "face"], None),
    ("me", "Then one Monday, every power in town went out.", "school", ["establish"], None),
    ("me", "Flying kids dropped out of the sky.", "fk1", ["wide"], None),
    ("me", "The lunch lady was down to two arms.", "lunch", ["medium"], ["lunch"]),
    ("me", "Someone was stealing them.", "me", ["close"], None),
    ("me", "A guy in a black hood floated over the school, glowing with every power at once.", "hood", ["low", "wide", "close"], ["hood"]),
    ("me", "Fire. Ice. Lightning.", "hood", ["medium", "low"], ["hood"]),
    ("me", "The teachers attacked him.", "t1", ["wide", "medium"], None),
    ("me", "Boom! Gone.", "hood", ["wide"], None),
    ("me", "Then he landed right in front of me and pulled off the hood.", "hood", ["medium", "close"], None),
    ("me", "Kai.", "kai", ["face"], None),
    ("kai", "Who do you think shook every hand in this school?", "kai", ["close", "low"], None),
    ("kai", "Now give me yours.", "kai", ["medium"], None),
    ("me", "He reached for my hand, so I touched him first.", "me", ["side", "close"], None),
    ("me", "Click. Off.", "kai", ["face"], None),
    ("me", "Kai froze like a laptop with forty tabs open.", "kai", ["medium", "medium"], ["kai"]),
    ("me", "Click. On.", "kai", ["face"], None),
    ("kai", "Wait, why can't I fly?", "kai", ["wide"], ["kai"]),
    ("me", "Turns out, when you restart something, it goes back to factory settings.", "me", ["close", "medium", "close"], None),
    ("me", "Every stolen power flew back to its owner.", "fk1", ["wide"], None),
    ("me", "And Kai has to wait for his thirteenth birthday all over again.", "kai", ["medium", "medium"], ["kai", "cake"]),
]

# timings from an earlier TTS run (used only to size the loading spinner)
TL = None
tlp = os.path.join(HERE, "build", "timeline.json")
if os.path.exists(tlp):
    TL = json.load(open(tlp))

# ---------------------------------------------------------------- world layout (studs; R6 character = 5 studs tall)
BDAY, BUS, CAF = (0, 0), (-110, 0), (110, 0)
GRAN, HALL, SCH = (0, -120), (110, -120), (0, 120)
FACE_X = PI / 2
FAR = (300, 0, 300)          # parking spot for characters not in a scene

props, lights = [], []
def P(size, pos, color, **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

WHITE, CONCRETE, GLASS = "#F2F2F2", "#9A9A9A", "#8FC9EA"
SKIN = "#CC8E69"

def window(x, y, z, w=5, h=5, lit=None):
    """Framed window on a wall facing +z; z = wall face. lit: [t0, t1] glowing warm while lit."""
    P([w + 0.8, h + 0.8, 0.3], [x, y, z + 0.1], WHITE)
    P([w, h, 0.4], [x, y, z + 0.15], GLASS)
    if lit:
        P([w - 0.1, h - 0.1, 0.42], [x, y, z + 0.16], "#000", glow="#FFE3A0", show=lit)
    P([0.3, h, 0.5], [x, y, z + 0.2], WHITE)
    P([w, 0.3, 0.5], [x, y, z + 0.2], WHITE)

def room(cx, cz, wall_color, floor_color, w=40, d=24, h=14):
    """Interior set: floor, back wall and two side walls, open to the camera (+z)."""
    P([w, 0.2, d], [cx, 0.1, cz], floor_color, noShadow=True, floor=True)
    P([w, h, 1], [cx, h / 2, cz - d / 2], wall_color)
    for sx in (-1, 1):
        P([1, h - 0.05, d - 1.02], [cx + sx * w / 2, (h - 0.05) / 2, cz + 0.51], wall_color)
    P([w, 0.6, 1.2], [cx, 0.3, cz - d / 2 + 0.6], WHITE)

def tree(x, z, s=1.0):
    P([1.6 * s, 9 * s, 1.6 * s], [x, 4.5 * s, z], "#6B4423", shape="cylinder")
    P([9 * s, 8 * s, 9 * s], [x, 11 * s, z], "#3E8E3A", shape="sphere")
    P([6 * s, 5 * s, 6 * s], [x + 2 * s, 14 * s, z - 1 * s], "#4AA046", shape="sphere")

def cake(x, y, z, cid):
    P([3.2, 1.4, 3.2], [x, y + 0.7, z], "#F7E1EA", shape="cylinder", id=cid)
    P([3.3, 0.3, 3.3], [x, y + 1.45, z], "#E85D9B", shape="cylinder")
    for dx in (-0.5, 0.5):                                   # two candles: 1 and 3
        P([0.22, 1.0, 0.22], [x + dx, y + 2.1, z], "#5DA9E9", shape="cylinder")
        P([0.25, 0.4, 0.25], [x + dx, y + 2.8, z], "#000", glow="#FFB347", shape="sphere")

# --- birthday room (the hook, and the ending)
room(BDAY[0], BDAY[1], "#BFD8E8", "#D9C3A5")
P([8, 2.8, 4], [BDAY[0], 1.4, BDAY[1] + 3.2], "#9C6B3C")                   # table
cake(BDAY[0] + 2.4, 2.8, BDAY[1] + 3.2, "cake")
for i, c in enumerate(["#E3171B", "#F2B705", "#3A7BD5", "#2E8B57", "#B85CA8"]):   # bunting
    P([1.6, 1.6, 0.2], [BDAY[0] - 12 + i * 6, 11, BDAY[1] - 11.4], c, shape="wedge", rotX=PI / 2)
for x, c in ((-9, "#E3171B"), (9, "#3A7BD5"), (-12, "#F2B705")):           # balloons
    P([2.2, 2.6, 2.2], [BDAY[0] + x, 8.5, BDAY[1] - 8], c, shape="sphere")
    P([0.08, 5, 0.08], [BDAY[0] + x, 4.6, BDAY[1] - 8], "#DDDDDD", noShadow=True)
for k in range(10):                                                         # sparkles when the power arrives
    a = k * 2 * PI / 10
    P([0.35, 0.35, 0.35], [BDAY[0] + 2.6 * math.cos(a), 4 + 1.3 * math.sin(2 * a), BDAY[1] + 2.6 * math.sin(a) - 0.5], "#000",
      glow="#FFE680", shape="sphere", show=["L0+0.1", "L1-0.1"],
      keys=[{"t": "L0+0.1", "pos": [BDAY[0] + 2.6 * math.cos(a), 4, BDAY[1] + 2.6 * math.sin(a) - 0.5]},
            {"t": "L0.end", "pos": [BDAY[0] + 2.6 * math.cos(a + 1.2), 11, BDAY[1] + 2.6 * math.sin(a + 1.2) - 0.5], "ease": "out"}])

# --- bus street: the bus teleports across the road
P([90, 0.1, 180], [BUS[0], 0.05, BUS[1] + 35], "#3A3A40", noShadow=True, floor=True)
for x in (-23, 23):
    P([5, 0.4, 180], [BUS[0] + x, 0.2, BUS[1] + 35], "#BDBDBD", floor=True)
for k in range(18):
    P([0.4, 0.12, 4], [BUS[0], 0.12, BUS[1] - 34 + k * 9], "#F2C94C", noShadow=True)
BA, BB = BUS[0] - 6, BUS[0] + 6          # the bus's x before and after the teleport
BZ = BUS[1] - 14                         # bus centre z (front at BZ + 18)
P([9, 9, 36], [BA, 5.5, BZ], "#F2B705", id="bus",
  keys=[{"t": "L1@teleports+0.25", "pos": [BB, 5.5, BZ], "ease": "step"}])
P([9.2, 0.7, 36.2], [0, -1.3, 0], "#1A1A1A", parent="bus")
P([7, 3.4, 0.3], [0, 1.8, 18.05], "#2B3A4A", parent="bus")                    # windshield
P([8.6, 1.2, 0.4], [0, -3.6, 18.1], "#1A1A1A", parent="bus")                  # bumper
for dx in (-3.2, 3.2):
    P([1.2, 0.8, 0.3], [dx, -2.2, 18.1], "#000", glow="#FFF4C2", parent="bus")
for dz in (-11, 11):
    for dx in (-4.6, 4.6):
        P([3.2, 1.4, 3.2], [dx, -3.9, dz], "#151515", shape="cylinder", rotZ=PI / 2, parent="bus")
for i in range(6):
    P([0.2, 2.8, 3.6], [4.55, 2.0, -12 + i * 4.6], "#9FD3FF", parent="bus")
    P([0.2, 2.8, 3.6], [-4.55, 2.0, -12 + i * 4.6], "#9FD3FF", parent="bus")
for x in (BA, BB):   # teleport flashes at both ends
    P([11, 11, 11], [x, 5, BZ + 8], "#000", glow="#BFEFFF", shape="sphere", alpha=0.55, show=["L1@teleports+0.15", "L1@teleports+0.45"])
tree(BUS[0] - 32, BUS[1] - 30, 1.0)
tree(BUS[0] + 32, BUS[1] - 26, 1.0)

# --- cafeteria: lunch lady (six arms), vending machine, the first bully
room(CAF[0], CAF[1], "#EDE3C8", "#C9D1D9", w=48, d=28)
P([14, 3.2, 2.4], [CAF[0] + 8, 1.6, CAF[1] - 8.5], "#BFC6CC")                 # serving counter
P([14.2, 0.3, 2.6], [CAF[0] + 8, 3.35, CAF[1] - 8.5], "#8E979F")
for dx in (-4, 0, 4):                                                       # food trays
    P([2.6, 0.3, 1.6], [CAF[0] + 8 + dx, 3.65, CAF[1] - 8.5], ["#E8A33D", "#7CB342", "#D9534F"][int(dx / 4) + 1])
LL = (CAF[0] + 8, 0, CAF[1] - 5.2)                                           # lunch lady, behind the counter
# her four extra arms (two each side), which fall off when the powers go out
for side in (-1, 1):
    for k, rz in enumerate((2.3, 1.45)):
        P([1, 2, 1], [LL[0] + side * (1.5 + math.sin(rz)), 3.65 - math.cos(rz), LL[2] - 0.3], SKIN, rotZ=side * rz, id=f"arm{side}{k}",
          fall={"t": "L18@two-0.2", "g": 30, "spin": 2.2})
P([4, 8, 3], [CAF[0] - 18, 4, CAF[1] - 11.5], "#C62828", id="vending")       # vending machine
P([3, 5, 0.2], [CAF[0] - 18, 4.8, CAF[1] - 9.95], "#1C2833")                  # front, unlit
for t0, t1 in ((0, "L5@off"), ("L5@on", "L9")):
    P([2.8, 4.8, 0.25], [CAF[0] - 18, 4.8, CAF[1] - 9.9], "#000", glow="#8FE3FF", show=[t0, t1])
for x in (-14, 14):                                                         # lunch tables
    P([7, 0.4, 4], [CAF[0] + x, 2.6, CAF[1] + 7], "#B07A47")
    for dx in (-3, 3):
        P([0.5, 2.4, 3.4], [CAF[0] + x + dx, 1.2, CAF[1] + 7], "#7A5230")
for k in range(5):   # ceiling bits falling after the kid flies through
    P([1.4 + 0.3 * k, 0.5, 1.2], [CAF[0] - 12 + 0.8 * k, 15 + 0.4 * k, CAF[1] + 0.5 * (k % 3)], "#D5CCB4",
      show=["L8@ceiling+0.3", "L9"], fall={"t": "L8@ceiling+0.3", "g": 26, "spin": 1.5 + 0.3 * k})
# bully's fire fist: small, off, then back bigger
FIST = (CAF[0] - 6.3, 3.9, CAF[1] + 1.4 - 1.8)
P([1.5, 1.5, 1.5], list(FIST), "#000", glow="#FF7A1A", shape="sphere", id="fist", show=["L9", "L10@Off"])
P([2.2, 2.2, 2.2], list(FIST), "#000", glow="#FF6A10", shape="sphere", id="fist2", show=["L10@On", "L12"])
P([3.0, 3.0, 3.0], list(FIST), "#000", glow="#FFB060", shape="sphere", alpha=0.35, show=["L10@On+0.2", "L12"])
lights.append({"pos": [FIST[0], 4.5, FIST[2] + 2], "color": "#FF8A2A", "intensity": 1.2, "range": 18})

# --- hallway with lockers: Kai's handshakes
room(HALL[0], HALL[1], "#D8D2C4", "#A9A9A9", w=48, d=24)
for k in range(18):
    P([3, 8, 2], [HALL[0] - 20 + k * 3.1, 4, HALL[1] - 10.8], "#3B6EA8")
    P([0.4, 0.8, 0.2], [HALL[0] - 19 + k * 3.1, 4.5, HALL[1] - 9.75], "#C0C0C0")

# --- grandma's kitchen
room(GRAN[0], GRAN[1], "#F3E6C8", "#E5E5E5")
P([12, 3.2, 3], [GRAN[0] - 10, 1.6, GRAN[1] - 10], WHITE)
P([12.2, 0.4, 3.2], [GRAN[0] - 10, 3.4, GRAN[1] - 10], "#3A3A40")
window(GRAN[0] + 8, 8.5, GRAN[1] - 11.5, 6, 4)
P([7, 2.8, 4], [GRAN[0], 1.4, GRAN[1] + 2.5], "#9C6B3C")                       # table
P([2.4, 1.0, 2.4], [GRAN[0] - 2.2, 3.3, GRAN[1] + 2.5], "#E8E8E8", shape="cylinder", id="bowl")
P([2.0, 0.2, 2.0], [GRAN[0] - 2.2, 3.75, GRAN[1] + 2.5], "#B5651D", shape="cylinder")
P([2.0, 0.22, 2.0], [GRAN[0] - 2.2, 3.76, GRAN[1] + 2.5], "#000", glow="#FF9A3C", shape="cylinder", show=["L3@staring", "L4"])
for k in range(4):   # steam puffs
    P([0.7, 0.7, 0.7], [GRAN[0] - 2.2 + 0.4 * (k - 1.5), 4.2, GRAN[1] + 2.5], "#000", glow="#FFFFFF", shape="sphere", alpha=0.5,
      show=[f"L3@staring+{0.15 * k:.2f}", "L4"],
      keys=[{"t": f"L3@staring+{0.15 * k:.2f}", "pos": [GRAN[0] - 2.2 + 0.4 * (k - 1.5), 4.2, GRAN[1] + 2.5]},
            {"t": "L3.end+0.3", "pos": [GRAN[0] - 2.2 + 0.6 * (k - 1.5), 8.5, GRAN[1] + 2.3], "ease": "out"}])
lights.append({"pos": [GRAN[0], 6, GRAN[1] + 5], "color": "#FFB060", "intensity": 0.7, "range": 12})

# --- school, outside
P([90, 0.2, 60], [SCH[0], 0.1, SCH[1] + 20], "#8A8A8A", noShadow=True, floor=True)    # schoolyard
SCH_FRONT = SCH[1] - 12
P([64, 26, 20], [SCH[0], 13, SCH_FRONT - 10], "#B5553C", id="school")
P([65, 1.2, 21], [SCH[0], 26.4, SCH_FRONT - 10], WHITE)
for x in range(-26, 27, 10):
    if abs(x) < 4:
        continue
    for y in (7.5, 18):
        window(SCH[0] + x, y, SCH_FRONT, 5, 5, lit=[0, "L16@out"])
P([9, 9, 0.3], [SCH[0], 4.5, SCH_FRONT + 0.1], WHITE)
P([8, 8.4, 0.5], [SCH[0], 4.2, SCH_FRONT + 0.2], "#5A3A22")
P([6, 1.6, 0.4], [SCH[0], 21.5, SCH_FRONT + 0.2], "#1F3A5F")                   # school sign
for x in (-40, 40):
    tree(SCH[0] + x, SCH_FRONT + 6, 1.1)
HY = 12                                   # hood floating height
HZ = SCH[1] + 3                           # where the hood floats, and lands
ME_S = (SCH[0], 0, SCH[1] + 12)           # me in the schoolyard
# purple aura while floating, then fire / ice / lightning one by one
P([7.5, 8, 7.5], [SCH[0], HY + 2.6, HZ], "#000", glow="#9B59FF", shape="sphere", alpha=0.25, show=["L20@glowing", "L24@landed"])
ORBS = (("fire", "#FF6A10", -3.0, 4.0), ("ice", "#7FE6FF", 3.0, 4.0), ("bolt", "#FFF34D", 0, 7.6))
for name, col, dx, dy in ORBS:
    word = {"fire": "Fire", "ice": "Ice", "bolt": "Lightning"}[name]
    P([1.6, 1.6, 1.6], [SCH[0] + dx, HY + dy, HZ], "#000", glow=col, shape="sphere", id=name,
      show=[f"L21@{word}", "L24@landed"])
    P([1.6, 1.6, 1.6], [SCH[0] + dx, dy, HZ], "#000", glow=col, shape="sphere",
      show=["L24@landed", "L29@Off"],
      keys=[{"t": "L27-0.05", "pos": [SCH[0] + dx, dy, HZ]}, {"t": "L27.end", "pos": [SCH[0] + dx, dy, HZ + 4]}])
# teachers' blasts fly at the hood
for sx, col in ((-1, "#4DA3FF"), (1, "#7CFF6B")):
    P([1.2, 1.2, 1.2], [SCH[0] + sx * 7, 4, SCH[1] + 8], "#000", glow=col, shape="sphere", show=["L22@attacked", "L23@Boom"],
      keys=[{"t": "L22@attacked", "pos": [SCH[0] + sx * 7, 4, SCH[1] + 8]},
            {"t": "L23@Boom", "pos": [SCH[0] + sx * 1.5, HY + 3, HZ + 0.5], "ease": "in"}])
P([12, 12, 12], [SCH[0], HY + 3, HZ], "#000", glow="#FFD27F", shape="sphere", alpha=0.7, show=["L23@Boom", "L23@Boom+0.35"])
P([1.3, 0.8, 1.3], [SCH[0], 5.6, HZ], "#16161A", show=["L24@pulled", "L25+0.4"], noCollide=True,
  keys=[{"t": "L24@pulled", "pos": [SCH[0], 5.6, HZ]}, {"t": "L24@pulled+0.5", "pos": [SCH[0] + 5, 7.5, HZ - 2], "ease": "out"},
        {"t": "L24@pulled+0.9", "pos": [SCH[0] + 7, 0.4, HZ - 3], "ease": "in"}])   # the hood, tossed
# loading spinner over Kai's head while he's frozen (a bright dot chasing round a dim ring)
KZ = HZ + 4                                # Kai's z after he steps forward
SPIN_C = (SCH[0], 7.3, KZ + 0.3)
for k in range(8):
    a = k * 2 * PI / 8
    P([0.34, 0.34, 0.34], [SPIN_C[0] + 0.8 * math.sin(a), SPIN_C[1] + 0.8 * math.cos(a), SPIN_C[2]], "#000", glow="#8C8C8C",
      shape="sphere", show=["L29@Off+0.1", "L31@On"], noShadow=True)
gap = 4.0
if TL:
    w29 = next((w for w in TL["lines"][29]["words"] if w["w"].lower().startswith("off")), None)
    w31 = next((w for w in TL["lines"][31]["words"] if w["w"].lower().startswith("on")), None)
    if w29 and w31:
        gap = w31["start"] - w29["start"]
for s in range(int(gap / 0.1)):
    a = s * 2 * PI / 8
    P([0.4, 0.4, 0.4], [SPIN_C[0] + 0.8 * math.sin(a), SPIN_C[1] + 0.8 * math.cos(a), SPIN_C[2] + 0.02], "#000", glow="#FFFFFF",
      shape="sphere", show=[f"L29@Off+{0.1 + 0.1 * s:.2f}", f"L29@Off+{0.2 + 0.1 * s:.2f}"], noShadow=True)
# stolen powers fly back out (L34): many coloured orbs leaving Kai
for k in range(9):
    a = k * 2 * PI / 9
    col = ["#FF6A10", "#7FE6FF", "#FFF34D", "#9B59FF", "#7CFF6B", "#4DA3FF", "#FF5DA2", "#FFFFFF", "#FFB347"][k]
    P([1.1, 1.1, 1.1], [SCH[0], 3.5, KZ], "#000", glow=col, shape="sphere", show=["L34", "L35-0.1"],
      keys=[{"t": "L34", "pos": [SCH[0], 3.5, KZ]},
            {"t": "L34.end", "pos": [SCH[0] + 30 * math.cos(a), 10 + 8 * math.sin(a) + 6, KZ - 10 + 12 * math.sin(a)], "ease": "out"}])
lights.append({"pos": [SCH[0], HY + 4, HZ + 6], "color": "#B07CFF", "intensity": 0.8, "range": 24})

# ---------------------------------------------------------------- characters
def C(colors=None, pos=FAR, yaw=0.0, **kw):
    d = {"position": list(pos), "rotationY": yaw}
    if colors:
        d["colors"] = colors
    d.update(kw)
    return d

T = lambda c, l=None: {"torso": c, "head": SKIN, "arms": SKIN, **({"legs": l} if l else {})}
BLACK = "#18181C"
park = [0]
def far():
    park[0] += 1
    return (300 + 8 * park[0], 0, 300)

chars = {
    "me": C(pos=(CAF[0] - 4, 0, CAF[1] - 3), yaw=0.3, bob=False, voice={"exaggeration": 0.5, "cfg_weight": 0.5}),
    "kai": C(T("#2E8B57", "#2B2B2B"), pos=(CAF[0] + 1.5, 0, CAF[1] + 4.5), yaw=-0.3,
             voice={"exaggeration": 0.7, "cfg_weight": 0.4, "seed": 21}),
    "hood": C({"head": BLACK, "arms": BLACK, "torso": BLACK, "legs": BLACK}, pos=far(), bob=False),
    "bday": C(T("#E67E22", "#34495E"), pos=(BDAY[0], 0, BDAY[1] - 0.2)),
    "driver": C(T("#1F3A5F", "#2B2B2B"), pos=(BA, 0, BZ + 21.5)),
    "lunch": C({"torso": "#FFFFFF", "legs": "#3B3B6D", "head": SKIN, "arms": SKIN}, pos=LL),
    "grandma": C({"torso": "#7B5EA7", "legs": "#5B5B5B", "arms": SKIN, "head": SKIN}, pos=(GRAN[0] - 5.4, 0, GRAN[1] + 2.5), yaw=FACE_X - 0.45, scale=0.95),
    "bully": C(T("#8B1A1A", "#222222"), pos=far(), scale=1.12),
    "k1": C(T("#3A7BD5", "#2B2B2B"), pos=(CAF[0] + 0, 0, CAF[1] - 0.5), yaw=-0.4),
    "k2": C(T("#F1C40F", "#7F8C8D"), pos=(CAF[0] + 5.5, 0, CAF[1] + 1.5), yaw=-0.5),
    "k3": C(T("#E84393", "#2D3436"), pos=(CAF[0] - 9, 0, CAF[1] + 1), yaw=0.5),
    "k4": C(T("#1ABC9C", "#2C3E50"), pos=(CAF[0] + 11.5, 0, CAF[1] + 0.5), yaw=-0.6),
    "fk1": C(T("#FF8C1A", "#1F3A5F"), pos=far()),
    "fk2": C(T("#8E44AD", "#2C3E50"), pos=far()),
    "t1": C(T("#6B8E23", "#3B2F2F"), pos=far()),
    "t2": C(T("#333B48", "#222222"), pos=far()),
}
for k, acc in {"kai": ["shortHair"], "bday": ["redCap"], "driver": ["topHat"], "lunch": ["bunHair"],
               "grandma": ["bunHair", "roundGlasses"], "t1": ["shortHair", "glasses"], "t2": ["longHair"],
               "k2": ["longHair"], "fk2": ["redCap"]}.items():
    chars[k]["accessories"] = acc

# ---------------------------------------------------------------- moves (scene changes use ease "step")
moves = []
def M(char, t, pos, yaw=None, ease="step"):
    m = {"char": char, "t": t, "pos": list(pos), "ease": ease}
    if yaw is not None:
        m["yaw"] = yaw
    moves.append(m)

# L0: the birthday kid floats up
M("bday", "L0+0.1", (BDAY[0], 0, BDAY[1] - 0.2), 0)
M("bday", "L0.end", (BDAY[0], 4.5, BDAY[1] - 0.2), 0, "io")
M("bday", "L1+0.1", far(), 0)
# L1: the driver teleports with the bus
M("driver", "L1@teleports+0.25", (BB, 0, BZ + 21.5), 0)
# L8: a kid laughs so hard he flies up through the ceiling
M("k3", "L8@laughed", (CAF[0] - 9, 0, CAF[1] + 1), 0.5)
M("k3", "L8@ceiling+0.3", (CAF[0] - 9, 18, CAF[1] + 1), 0.5, "in")
M("k3", "L9-0.05", far(), 0)
# L9-L11: the bully, facing me
M("me", "L9-0.05", (CAF[0] - 11, 0, CAF[1] + 1.4), FACE_X)
M("bully", "L9-0.05", (CAF[0] - 4.2, 0, CAF[1] + 1.4), -FACE_X)
M("bully", "L12-0.05", far(), 0)
M("me", "L12-0.05", (CAF[0] - 4, 0, CAF[1] - 3), 0.3)
# L13-L15: hallway, Kai shaking hands down a line of kids; me at the end
line = ["k1", "k2", "k3", "k4"]
LX = [HALL[0] - 16 + 6 * i for i in range(4)]
LZ = HALL[1] - 5
for i, k in enumerate(line):
    M(k, "L13-0.05", (LX[i], 0, LZ), FACE_X - 0.5)
M("me", "L13-0.05", (HALL[0] + 11, 0, LZ + 3.0), -0.6)
M("kai", "L13-0.05", (LX[0] + 3, 0, LZ), -FACE_X + 0.5)
for i in range(1, 4):
    M("kai", f"L14+{0.55 * i:.2f}", (LX[i] + 3, 0, LZ), -FACE_X + 0.5)
M("kai", "L15", (LX[3] + 3, 0, LZ), FACE_X)
M("kai", "L15.end", (HALL[0] + 22, 0, LZ), FACE_X, "linear")
# L16-L34: the schoolyard
M("me", "L16-0.05", ME_S, PI)
M("fk1", "L16-0.05", (SCH[0] - 6, 17, SCH[1] + 6), 0.3)
M("fk2", "L16-0.05", (SCH[0] + 6, 21, SCH[1] + 2), -0.3)
M("fk1", "L17@dropped", (SCH[0] - 6, 17, SCH[1] + 6), 0.3)
M("fk1", "L17@dropped+0.7", (SCH[0] - 6, 0, SCH[1] + 6), 0.3, "in")
M("fk2", "L17@dropped+0.15", (SCH[0] + 6, 21, SCH[1] + 2), -0.3)
M("fk2", "L17@dropped+0.9", (SCH[0] + 6, 0, SCH[1] + 2), -0.3, "in")
M("hood", "L20-0.05", (SCH[0], HY, HZ), 0)
for k in range(6):   # gentle float bob
    M("hood", f"L20+{0.7 * k + 0.35:.2f}", (SCH[0], HY + (0.5 if k % 2 == 0 else 0), HZ), 0, "io")
M("hood", "L24", (SCH[0], HY, HZ), 0)
M("hood", "L24@landed+0.1", (SCH[0], 0, HZ), 0, "in")
M("t1", "L22-0.05", (SCH[0] - 7, 0, SCH[1] + 10), PI - 0.45)
M("t2", "L22-0.05", (SCH[0] + 7, 0, SCH[1] + 10), PI + 0.45)
M("t1", "L23@Boom", (SCH[0] - 7, 0, SCH[1] + 10), PI - 0.45)
M("t1", "L23@Boom+0.5", (SCH[0] - 16, 0, SCH[1] + 18), PI - 0.45, "out")
M("t2", "L23@Boom", (SCH[0] + 7, 0, SCH[1] + 10), PI + 0.45)
M("t2", "L23@Boom+0.5", (SCH[0] + 16, 0, SCH[1] + 18), PI + 0.45, "out")
M("hood", "L24@pulled", far(), 0)
M("kai", "L24@pulled", (SCH[0], 0, HZ), 0)
M("kai", "L27", (SCH[0], 0, HZ), 0)
M("kai", "L27.end", (SCH[0], 0, KZ), 0, "io")
# L34: the flying kids get their power back and float up again
M("fk1", "L34+0.4", (SCH[0] - 6, 0, SCH[1] + 6), 0.3)
M("fk1", "L34.end+0.3", (SCH[0] - 6, 9, SCH[1] + 6), 0.3, "out")
M("fk2", "L34+0.6", (SCH[0] + 6, 0, SCH[1] + 2), -0.3)
M("fk2", "L34.end+0.4", (SCH[0] + 6, 11, SCH[1] + 2), -0.3, "out")
# L35: Kai alone at a birthday table
M("kai", "L35-0.05", (BDAY[0], 0, BDAY[1] - 0.2), 0)
M("me", "L35-0.05", far(), 0)

# ---------------------------------------------------------------- actions
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})

A("bday", "cheer", "L0+0.1", "L1")
F("bday", "happy", "L0", "L1")
A("driver", "wave", "L1", "L1@teleports")
F("driver", "smug", "L1@teleports", "L2")
F("lunch", "happy", "L2", "L3")
A("grandma", "sad", "L3", "L4")                  # looking down at the bowl
F("grandma", "angry", "L3@staring", "L4")
A("me", "wave", "L4", "L4.end")
F("me", "happy", "L4", "L5")
A("me", "point", "L5@off-0.2", "L5.end+0.1")
A("me", "shrug", "L6", "L6.end+0.3")
F("me", "nervous", "L6", "L8")
A("me", "sad", "L7", "L8")
for k in ("k1", "k2", "k4"):
    A(k, "laugh", "L8", "L9")
    F(k, "laugh", "L8", "L9")
A("k3", "laugh", "L8", "L8@ceiling")
A("k3", "cheer", "L8@ceiling", "L9")
F("k3", "laugh", "L8", "L9")
A("kai", "think", "L8", "L9")
A("bully", "point", "L9@bully", "L12")
F("bully", "evil", "L9", "L12")
A("me", "point", "L10", "L10.end+0.2")
F("me", "happy", "L10@Off", "L10@On")
F("me", "scared", "L10@On+0.1", "L12")
A("me", "scared", "L11", "L12")
for k in ("k1", "k2", "k4"):
    A(k, "laugh", "L12", "L12.end+0.3")
    F(k, "laugh", "L12", "L13")
A("kai", "shrug", "L12", "L12.end+0.2")
F("kai", "happy", "L12", "L13")
# handshakes in the hall: Kai's right hand meets each kid's left
A("kai", "holdR", "L13", "L15")
A("k1", "holdL", "L13", "L14+0.55")
F("kai", "smug", "L13", "L15.end")
for i in range(1, 4):
    A(line[i], "holdL", f"L14+{0.55 * i:.2f}", f"L14+{0.55 * (i + 1):.2f}")
A("kai", "walk", "L15", "L15.end")
A("me", "holdR", "L15", "L15@except")
A("me", "sad", "L15@except", "L16")
F("me", "nervous", "L15@except", "L16")
# Monday
A("fk1", "cheer", "L16", "L17@dropped")
A("fk2", "cheer", "L16", "L17@dropped")
A("fk1", "flail", "L17@dropped", "L17@dropped+0.7", 0.05)
A("fk2", "flail", "L17@dropped+0.15", "L17@dropped+0.9", 0.05)
A("fk1", "fall", "L17@dropped+0.7", "L34+0.4", 0.05)
A("fk2", "fall", "L17@dropped+0.9", "L34+0.6", 0.05)
F("fk1", "scared", "L17", "L34")
F("fk2", "scared", "L17", "L34")
A("lunch", "shocked", "L18", "L19")
F("lunch", "shocked", "L18", "L19")
A("me", "scared", "L19", "L20")
F("me", "scared", "L19", "L20.end")
A("hood", "brag", "L20", "L21")
A("hood", "cheer", "L21", "L22")
F("hood", "evil", "L20", "L24@pulled")
A("t1", "point", "L22", "L23@Boom")
A("t2", "point", "L22", "L23@Boom")
F("t1", "angry", "L22", "L23@Boom")
F("t2", "angry", "L22", "L23@Boom")
A("t1", "fall", "L23@Boom+0.1", "L34+0.6", 0.05)
A("t2", "fall", "L23@Boom+0.1", "L34+0.6", 0.05)
F("t1", "shocked", "L23@Boom", "L34")
F("t2", "shocked", "L23@Boom", "L34")
A("me", "shocked", "L23", "L24.end")
F("me", "shocked", "L24", "L26")
F("kai", "smug", "L24@pulled", "L26")
A("kai", "brag", "L26", "L26.end+0.2")
F("kai", "evil", "L26", "L29@Off")
A("kai", "holdR", "L27", "L32", 0.1)        # reaching for my hand; frozen in place while off
A("kai", "walk", "L27", "L27.end")
A("me", "guard", "L27", "L28@touched")
F("me", "nervous", "L27", "L28@touched")
A("me", "point", "L28@touched-0.15", "L29.end", 0.08)
F("me", "angry", "L28@touched", "L30")
F("kai", "shocked", "L29@Off", "L32")
F("me", "smug", "L30", "L31")
A("kai", "jump", "L32", "L32@fly+0.4", 0.05)
A("kai", "flail", "L32@fly+0.4", "L33")
F("kai", "nervous", "L32", "L34")
F("me", "smug", "L33", "L35")
A("me", "shrug", "L33@factory", "L33.end+0.2")
A("fk1", "cheer", "L34+0.5", "L35")
A("fk2", "cheer", "L34+0.7", "L35")
A("kai", "sad", "L34", "L35.end+1")
F("kai", "nervous", "L35", "L35.end+1")

# ---------------------------------------------------------------- script.json
dialogue = []
for i, (who, text, focus, shots, show) in enumerate(L):
    d = {"char": who, "text": text, "focus": focus, "shot": shots, "cut": True}
    if show:
        d["show"] = show
    dialogue.append(d)

def opts(i, o):
    dialogue[i]["shotOpts"] = o

# hand-placed cameras where the thing mentioned is big or far from the subject
opts(1, [{"pos": [BUS[0] + 1, 9, BZ + 50], "endPos": [BUS[0] + 1, 9, BZ + 47], "target": [BUS[0] + 1, 4.5, BZ + 12], "fov": 72}])
opts(16, [{"pos": [SCH[0], 8, SCH[1] + 52], "endPos": [SCH[0], 9, SCH[1] + 48], "target": [SCH[0], 13, SCH_FRONT], "fov": 52}])
opts(17, [{"pos": [SCH[0] - 2, 3, SCH[1] + 34], "endPos": [SCH[0] - 2, 3, SCH[1] + 32], "target": [SCH[0] - 1, 9, SCH[1] + 4], "fov": 55}])
opts(20, [{"pos": [SCH[0], 2.5, SCH[1] + 30], "endPos": [SCH[0], 3, SCH[1] + 27], "target": [SCH[0], HY + 2, HZ], "fov": 52}, {}, {}])
opts(22, [{"pos": [SCH[0], 4, SCH[1] + 44], "endPos": [SCH[0], 4.5, SCH[1] + 42], "target": [SCH[0], 7.5, SCH[1] + 6], "fov": 55}, {}])
opts(23, [{"pos": [SCH[0], 5, SCH[1] + 40], "endPos": [SCH[0], 5, SCH[1] + 38], "target": [SCH[0], 8, SCH[1] + 6], "fov": 55}])
opts(34, [{"pos": [SCH[0], 4, SCH[1] + 40], "endPos": [SCH[0], 5, SCH[1] + 36], "target": [SCH[0], 8, SCH[1] + 4], "fov": 56}])
opts(13, [{"pos": [LX[0] + 1.5, 4.6, LZ + 13], "endPos": [LX[0] + 1.5, 4.6, LZ + 11.5], "target": [LX[0] + 1.5, 3.2, LZ], "fov": 42}, {}])
opts(14, [{"pos": [LX[0] + 7.5, 4.5, LZ + 27], "endPos": [LX[0] + 7.5, 4.5, LZ + 25], "target": [LX[0] + 7.5, 3, LZ], "fov": 60},
          {"pos": [LX[2] + 4.5, 4.5, LZ + 21], "endPos": [LX[2] + 4.5, 4.5, LZ + 19], "target": [LX[2] + 4.5, 3, LZ], "fov": 50}])
dialogue[16]["focus"] = [SCH[0], 10, SCH_FRONT, 0]
dialogue[16]["shot"] = ["wide"]

script = {
    "title": "The Off Switch 🔌",
    "mainCharacter": "me",
    "focus": "bday",
    "faces": {"sad": "/assets/faces/nervous.png"},
    "fps": 30,
    "lighting": "cinematic",
    "captionStyle": "gneef",
    "pause": 0.2,
    "tail": 1.2,
    "characters": chars,
    "dialogue": dialogue,
    "actions": acts,
    "moves": moves,
    "props": props,
    "lights": lights,
}
out = os.path.join(HERE, "script.json")
json.dump(script, open(out, "w"), indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(dialogue)} lines, {len(chars)} characters, {len(props)} props, {len(acts)} actions, {len(moves)} moves")
