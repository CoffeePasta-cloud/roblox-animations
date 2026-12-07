"""Generates script.json + silent/song audio for "Homework" (no narration).
Run: python3 shorts/homework/build_script.py

Story: in class the noob opens his textbook -> every answer is empty. The teacher walks
over to check it, her phone rings, she has to leave early. The noob is safe -> song starts.
"""
import json
import math
import os

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- beats (seconds)
T_NERVOUS, T_BOOK, T_OPEN, T_EMPTY_FACE = 2.4, 3.6, 4.0, 5.2
T_WALK, T_SCARED, T_RING, T_LEAVE, T_GONE = 6.4, 8.0, 9.2, 11.6, 14.0
T_REALIZE, T_SONG, T_END = 14.0, 15.0, 23.0

# ---------------------------------------------------------------- set (room centre 0,0; open to the camera at +z)
props, lights = [], []
def P(size, pos, color, **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

W, D, H = 44, 30, 14
BZ = -D / 2                      # back wall face z
WALL, TRIM, FLOOR, WOOD, DARKWOOD = "#EADFC4", "#F2F2F2", "#C9B79A", "#B9783F", "#5E3A20"
LIGHTWOOD = "#C99A62"
DOOR_X = 15.5

# floor: light tiles in a checker of two tones
P([W, 0.2, D], [0, 0.1, 0], FLOOR, noShadow=True, floor=True)
for ix in range(-5, 6):
    for iz in range(-3, 4):
        if (ix + iz) % 2 == 0:
            P([4, 0.02, 4], [ix * 4, 0.21, iz * 4], "#B9A685", noShadow=True)

# back wall with a doorway on the right
L_END = DOOR_X - 2.2
WIN_X, WIN_W, WIN_Y0, WIN_Y1 = -16, 8, 4.8, 11.2                                # window opening in the back wall
P([WIN_X - WIN_W / 2 + W / 2, H, 1], [(-W / 2 + WIN_X - WIN_W / 2) / 2, H / 2, BZ - 0.5], WALL)
P([L_END - (WIN_X + WIN_W / 2), H, 1], [(WIN_X + WIN_W / 2 + L_END) / 2, H / 2, BZ - 0.5], WALL)
P([WIN_W, WIN_Y0, 1], [WIN_X, WIN_Y0 / 2, BZ - 0.5], WALL)
P([WIN_W, H - WIN_Y1, 1], [WIN_X, (WIN_Y1 + H) / 2, BZ - 0.5], WALL)
P([W / 2 - (DOOR_X + 2.2), H, 1], [(DOOR_X + 2.2 + W / 2) / 2, H / 2, BZ - 0.5], WALL)
P([4.4, H - 7.8, 1], [DOOR_X, 7.8 + (H - 7.8) / 2, BZ - 0.5], WALL)
P([5.2, 0.4, 1.3], [DOOR_X, 8.0, BZ - 0.4], TRIM)                               # door frame
for sx in (-1, 1):
    P([0.4, 7.8, 1.3], [DOOR_X + sx * 2.4, 3.9, BZ - 0.4], TRIM)
P([4.0, 7.5, 0.3], [DOOR_X + 4.6, 3.75, BZ + 0.3], DARKWOOD)                   # door, swung open flat against the wall
P([0.3, 0.3, 0.3], [DOOR_X + 6.0, 3.6, BZ + 0.55], "#D4AF37", shape="sphere", noCollide=True)
P([8, 8, 1], [DOOR_X, 4, BZ - 5.5], "#3A3530")                                  # dim hallway behind
P([8, 0.2, 5], [DOOR_X, 0.1, BZ - 3], "#8E8E8E", floor=True)
# side walls + skirting
for sx in (-1, 1):
    P([1, H, D], [sx * (W / 2 + 0.5), H / 2, 0], WALL)
P([L_END + W / 2, 0.7, 0.3], [(-W / 2 + L_END) / 2, 0.35, BZ + 0.15], TRIM)

# front wall (behind the students) + ceiling, so reverse shots stay inside the room; neither casts shadows
P([W, H, 1], [0, H / 2, D / 2 + 0.5], WALL, noShadow=True)
P([W + 2, 0.6, D + 2], [0, H + 0.3, 0], "#F4F1EA", noShadow=True)
for x in (-12, 0, 12):                                                          # back-of-class notice board
    P([7, 4, 0.2], [x, 7, D / 2 - 0.1], "#B5835A", noShadow=True)
    for k, c in enumerate(["#FFFFFF", "#F5CD30", "#9EC6E8"]):
        P([1.6, 2.0, 0.05], [x - 2 + k * 2, 7.2, D / 2 - 0.25], c, noShadow=True, rotZ=0.1 * (k - 1))

# chalkboard with chalk scribbles
P([20, 7.2, 0.3], [-1, 7.6, BZ + 0.15], DARKWOOD)
P([19, 6.4, 0.3], [-1, 7.6, BZ + 0.3], "#24452F")
P([19, 0.3, 0.8], [-1, 4.2, BZ + 0.6], DARKWOOD)                                # chalk tray
for i, (x, y, w) in enumerate([(-7, 9.8, 5), (-6, 8.8, 7), (-7.5, 7.8, 4), (-6.5, 6.8, 6), (3, 9.8, 6), (4, 8.6, 4), (2.5, 7.4, 5)]):
    P([w, 0.18, 0.05], [x, y, BZ + 0.47], "#E8E8E8", noShadow=True)
P([1.2, 1.2, 0.05], [5.5, 6.6, BZ + 0.47], "#E8E8E8", noShadow=True, shape="cylinder", rotX=PI / 2)
# clock
P([2.2, 0.3, 2.2], [11, 11.2, BZ + 0.2], "#222222", shape="cylinder", rotX=PI / 2)
P([1.9, 0.3, 1.9], [11, 11.2, BZ + 0.3], "#FAFAFA", shape="cylinder", rotX=PI / 2)
P([0.12, 0.7, 0.05], [11, 11.45, BZ + 0.5], "#111111", noShadow=True)
P([0.5, 0.12, 0.05], [11.25, 11.2, BZ + 0.5], "#111111", noShadow=True)
# window: wooden frame + mullions (they cast the striped shadows), faint warm glass, golden sky behind
WY = (WIN_Y0 + WIN_Y1) / 2
for sx in (-1, 1):
    P([0.4, WIN_Y1 - WIN_Y0 + 0.8, 1.3], [WIN_X + sx * (WIN_W / 2 + 0.2), WY, BZ - 0.5], WOOD)
for y in (WIN_Y0 - 0.2, WIN_Y1 + 0.2):
    P([WIN_W + 1.2, 0.4, 1.3], [WIN_X, y, BZ - 0.5], WOOD)
P([WIN_W + 1.6, 0.3, 1.0], [WIN_X, WIN_Y0 - 0.25, BZ + 0.3], WOOD)                 # sill
for x in (WIN_X - WIN_W / 4, WIN_X, WIN_X + WIN_W / 4):
    P([0.22, WIN_Y1 - WIN_Y0, 0.25], [x, WY, BZ - 0.5], WOOD)
P([WIN_W, 0.22, 0.25], [WIN_X, WY + 0.6, BZ - 0.5], WOOD)
P([WIN_W, WIN_Y1 - WIN_Y0, 0.05], [WIN_X, WY, BZ - 0.8], "#FFD9A0", alpha=0.08)
P([60, 30, 1], [WIN_X, 10, BZ - 40], "#FFB766", glow="#FFB766", noShadow=True)   # bright evening sky through the window
# sun shafts: low golden sun through the window panes, along the key light
SUN = [0.62, -0.30, 0.72]
n = math.sqrt(sum(v * v for v in SUN)); SUN = [v / n for v in SUN]
RX, RY = math.asin(-SUN[1]), math.atan2(SUN[0], SUN[2])
for k, (ox, oy, w, h, a) in enumerate([(-2.5, 1.5, 2.6, 2.6, 0.09), (2.5, 1.5, 2.6, 2.6, 0.07), (-1.5, -1.5, 2.8, 2.4, 0.08),
                                       (2.0, -1.6, 2.6, 2.4, 0.06), (0, 0, 7.5, 5.5, 0.025)]):
    P([w, h, 34], [WIN_X + ox, WY + oy, BZ - 0.6], "#FFC27A", shape="beam", alpha=a, rotX=RX, rotY=RY)
# posters
for x, y, c in [(-12.5, 9, "#E3171B"), (8.5, 8, "#2F7DE1"), (-12.5, 5.6, "#F5CD30")]:
    P([2.6, 3.2, 0.1], [x, y, BZ + 0.1], c)
    P([2.0, 0.25, 0.05], [x, y + 0.6, BZ + 0.18], TRIM, noShadow=True)
    P([1.6, 0.2, 0.05], [x, y - 0.2, BZ + 0.18], TRIM, noShadow=True)
# bookshelf on the left wall
P([1.6, 6, 8], [-W / 2 + 0.8, 3, -6], DARKWOOD)
for y in (1.6, 3.4, 5.2):
    for k, c in enumerate(["#C4281C", "#0D69AC", "#4B974B", "#F5CD30", "#6B327C", "#DA8541"]):
        P([1.0, 1.4, 0.8], [-W / 2 + 1.0, y + 0.1, -9 + k * 1.1], c, noCollide=True)
# lockers on the right wall
for k in range(5):
    P([1.2, 7, 2.4], [W / 2 - 0.6, 3.5, 2 + k * 2.5], "#5B7FA8")
    P([0.1, 0.6, 0.3], [W / 2 - 1.25, 4, 2.6 + k * 2.5], "#C0C0C0", noShadow=True)
# ceiling lamps (glowing panels hung high)
for x in (-10, 0, 10):
    P([6, 0.3, 1.4], [x, 13, -4], "#BDB7A8", noShadow=True)                    # lamps off
lights.append({"pos": [-3, 1.5, 2], "color": "#FF9E55", "intensity": 0.45, "range": 22})   # bounce off the sunlit floor
lights.append({"pos": [WIN_X + 2, 8, BZ + 4], "color": "#FFB46A", "intensity": 0.35, "range": 16})

# teacher's desk (with apple, mug, papers)
TD = (8, -10.5)
P([7, 0.4, 3], [TD[0], 3.0, TD[1]], WOOD)
for sx in (-1, 1):
    P([0.4, 2.8, 2.8], [TD[0] + sx * 3.2, 1.4, TD[1]], DARKWOOD)
P([6.4, 2.4, 0.3], [TD[0], 1.6, TD[1] + 1.3], DARKWOOD)
P([0.8, 0.8, 0.8], [TD[0] + 2.4, 3.6, TD[1] - 0.4], "#C4281C", shape="sphere", noCollide=True)
P([0.6, 0.8, 0.6], [TD[0] - 2.2, 3.6, TD[1] - 0.3], "#F2F2F2", shape="cylinder", noCollide=True)
P([2.0, 0.2, 1.4], [TD[0], 3.3, TD[1] - 0.2], "#FAFAFA", rotY=0.15, noCollide=True)

# student desks + chairs: students face the board (-z)
SEATS = {"kid1": (-8, -2), "noob": (0, -2), "kid2": (8, -2), "kid3": (-8, 6), "kid4": (0, 6), "kid5": (8, 6)}
for name, (x, z) in SEATS.items():
    dz = z - 2.3                                                                    # desk in front of the student
    P([4.2, 0.26, 2.6], [x, 2.57, dz], WOOD, noCollide=True)                        # desktop
    P([4.26, 0.08, 2.66], [x, 2.42, dz], DARKWOOD, noCollide=True, noShadow=True)   # edge band
    P([3.5, 0.1, 2.1], [x, 1.95, dz], LIGHTWOOD, noCollide=True)                   # book shelf under the top
    P([3.5, 0.5, 0.1], [x, 2.2, dz - 1.05], LIGHTWOOD, noCollide=True)             # shelf back (far side)
    for sx in (-1, 1):
        P([0.1, 0.5, 2.1], [x + sx * 1.75, 2.2, dz], LIGHTWOOD, noCollide=True)    # shelf sides
        for sz in (-1, 1):
            P([0.28, 2.44, 0.28], [x + sx * 1.9, 1.22, dz + sz * 1.1], DARKWOOD, noCollide=True)   # legs
    P([3.5, 0.18, 0.18], [x, 0.45, dz - 1.1], DARKWOOD, noCollide=True)            # foot bar (far side)
    # chair: wooden seat, four legs, two back posts with two slats
    P([2.2, 0.22, 2.0], [x, 0.86, z + 0.1], WOOD, noCollide=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            P([0.2, 0.76, 0.2], [x + sx * 0.95, 0.38, z + 0.1 + sz * 0.85], DARKWOOD, noCollide=True)
        P([0.24, 2.7, 0.24], [x + sx * 0.95, 2.1, z + 1.0], DARKWOOD, noCollide=True)
    for y in (2.1, 3.0):
        P([2.1, 0.5, 0.14], [x, y, z + 1.0], WOOD, noCollide=True)
    P([1.9, 0.14, 0.14], [x, 0.3, z + 0.1 - 0.85], DARKWOOD, noCollide=True)      # leg rung
    if name != "noob":
        P([1.4, 0.25, 1.8], [x + 0.4, 2.85, dz + 0.2], ["#C4281C", "#4B974B", "#DA8541", "#6B327C", "#0D69AC"][len(props) % 5], noCollide=True, rotY=0.2)

# the noob's textbook: closed until T_OPEN, then open with empty answer blanks
NX, NZ = SEATS["noob"]
BKZ = NZ - 2.6
P([1.8, 0.35, 2.2], [NX, 2.88, BKZ], "#C4281C", id="bookClosed", show=[0, T_OPEN], noCollide=True)
P([1.5, 0.02, 0.5], [NX, 3.06, BKZ], "#F2F2F2", show=[0, T_OPEN], noCollide=True, noShadow=True)   # title label
P([3.8, 0.12, 2.3], [NX, 2.76, BKZ], "#C4281C", id="book", show=[T_OPEN, 99], noCollide=True)
for sx in (-1, 1):
    P([1.75, 0.1, 2.15], [NX + sx * 0.92, 2.86, BKZ], "#FBFAF4", show=[T_OPEN, 99], noCollide=True)
P([0.06, 0.12, 2.15], [NX, 2.88, BKZ], "#BBBBBB", show=[T_OPEN, 99], noCollide=True, noShadow=True)
for sx in (-1, 1):
    for k in range(4):
        zz = BKZ + 0.75 - k * 0.5                                                   # rows go away from the student
        P([0.14, 0.02, 0.14], [NX + sx * 0.92 - 0.65, 2.92, zz], "#333333", show=[T_OPEN, 99], noCollide=True, noShadow=True)  # question number
        P([0.55, 0.02, 0.06], [NX + sx * 0.92 - 0.2, 2.92, zz], "#555555", show=[T_OPEN, 99], noCollide=True, noShadow=True)   # question text
        P([0.6, 0.02, 0.2], [NX + sx * 0.92 + 0.42, 2.92, zz], "#9EC6E8", show=[T_OPEN, 99], noCollide=True, noShadow=True)   # EMPTY answer box
        P([0.5, 0.025, 0.12], [NX + sx * 0.92 + 0.42, 2.925, zz], "#FFFFFF", show=[T_OPEN, 99], noCollide=True, noShadow=True)

# teacher's phone: in the hand from the ring until she leaves
P([0.14, 0.75, 0.4], [0.58, -2.0, 0.15], "#1C1C1E", id="phone", attach={"char": "teacher", "joint": "rsh"}, show=[T_RING, T_GONE], noShadow=True)
P([0.02, 0.2, 0.2], [0.5, -1.8, 0.15], "#5CC8FF", attach={"char": "teacher", "joint": "rsh"}, show=[T_RING, T_GONE], glow="#5CC8FF", noShadow=True)

# ---------------------------------------------------------------- characters
NOUGAT = "#CC8E69"
def kid(x, z, torso, legs, skin=NOUGAT, **kw):
    return {"position": [x, 0, z], "rotationY": PI, "colors": {"head": skin, "arms": skin, "torso": torso, "legs": legs}, "scale": 1, **kw}

# a range of skin tones, light to deep
SKIN = {"teacher": "#F6D2B0", "kid1": "#F1C9A5", "kid2": "#FCE3CC", "kid3": "#8D5A3B", "kid4": "#F4CFAE", "kid5": "#E8B48A"}

chars = {
    "noob": {"position": [NX, 0, NZ], "rotationY": PI},
    "teacher": {"position": [3, 0, -11], "rotationY": 0, "outfit": "school",
                "colors": {"head": SKIN["teacher"], "arms": SKIN["teacher"], "torso": "#6B327C", "legs": "#27313B"},
                "accessories": ["bunHair", "roundGlasses"]},
    "kid1": kid(*SEATS["kid1"], "#C4281C", "#27313B", skin=SKIN["kid1"], outfit="hoodie", accessories=["redCap"]),
    "kid2": kid(*SEATS["kid2"], "#E8A6C8", "#27313B", skin=SKIN["kid2"], outfit="pinkHoodie", accessories=["pinkHair"]),
    "kid3": kid(*SEATS["kid3"], "#4B974B", "#5A4632", skin=SKIN["kid3"], accessories=["shortHair"]),
    "kid4": kid(*SEATS["kid4"], "#F2F2F2", "#0D69AC", skin=SKIN["kid4"], outfit="maid", accessories=["longHair"]),
    "kid5": kid(*SEATS["kid5"], "#DA8541", "#27313B", skin=SKIN["kid5"]),
}

acts, moves = [], []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})
def M(char, t, pos, yaw=None, ease="io"):
    m = {"char": char, "t": t, "pos": pos, "ease": ease}
    if yaw is not None:
        m["yaw"] = yaw
    moves.append(m)

# everyone seated until the song; then the noob jumps up
for k in SEATS:
    A(k, "sit", 0, T_SONG if k == "noob" else T_END, 0.01)

# teacher: points at the board, walks to the noob's desk, phone rings, leaves through the door
A("teacher", "point", 0.3, 2.2)
F("teacher", "smug", 0, T_RING)
M("teacher", 0, [3, -11], 0)
M("teacher", T_WALK, [3, -11], 0)
M("teacher", T_WALK + 1.6, [NX + 1.2, NZ - 6.2], -0.2)
A("teacher", "walk", T_WALK, T_WALK + 1.6)
A("teacher", "point", T_WALK + 1.7, T_RING - 0.1)
A("teacher", "phone", T_RING + 0.3, T_GONE - 0.6, 0.3)
F("teacher", "shocked", T_RING, T_RING + 1.0)
F("teacher", "nervous", T_RING + 1.0, T_GONE)
M("teacher", T_LEAVE, [NX + 1.2, NZ - 6.2], -0.2)
M("teacher", T_LEAVE + 0.3, [NX + 1.2, NZ - 6.2], 2.4)
M("teacher", T_LEAVE + 1.1, [DOOR_X, NZ - 6.0], 2.0)
M("teacher", T_LEAVE + 1.8, [DOOR_X, BZ + 2.0], PI)
M("teacher", T_GONE - 0.1, [DOOR_X, BZ - 2.5], PI)
M("teacher", T_GONE, [80, -80], PI, ease="step")
A("teacher", "walk", T_LEAVE + 0.3, T_GONE)

# noob: nervous -> opens the book -> shocked at the empty answers -> scared -> relieved -> party
F("noob", "nervous", T_NERVOUS, T_EMPTY_FACE)
A("noob", "reachDown", T_BOOK, T_OPEN + 0.4, 0.2)
F("noob", "shocked", T_EMPTY_FACE, T_SCARED)
A("noob", "shocked", T_EMPTY_FACE, T_SCARED)
F("noob", "scared", T_SCARED, T_REALIZE)
A("noob", "scared", T_SCARED, T_RING + 0.6)
F("noob", "shocked", T_REALIZE, T_REALIZE + 0.6)
F("noob", "happy", T_REALIZE + 0.6, T_SONG)
F("noob", "laugh", T_SONG, T_END)
A("noob", "cheer", T_SONG, T_SONG + 2.0, 0.15)
A("noob", "dance", T_SONG + 2.0, T_END, 0.2)
M("noob", T_SONG - 0.01, [NX, NZ], PI)
M("noob", T_SONG + 0.6, [NX, NZ + 2.6], 0)                                       # hops out of his seat, turns to the class/camera
for k in ("kid1", "kid2", "kid3", "kid4", "kid5"):
    F(k, "shocked", T_RING, T_RING + 1.2)
    F(k, "happy", T_REALIZE + 0.4, T_END)
    A(k, "cheer", T_SONG + 0.2, T_END, 0.3) if k in ("kid1", "kid2") else None

# ---------------------------------------------------------------- shots (hard cuts)
def S(start, type_, focus, **kw):
    return {"start": start, "type": type_, "focus": focus, **kw}

shots = [
    S(0, "establish", "noob", pos=[11, 10.5, 13.5], endPos=[9.5, 10, 12.5], target=[-1, 3.2, -6], fov=56),           # whole classroom
    S(T_NERVOUS, "close", "noob", pos=[NX - 1.6, 5.0, NZ - 6.4], endPos=[NX - 1.2, 4.8, NZ - 5.8], target=[NX, 3.6, NZ], fov=38),  # noob nervous
    S(T_BOOK, "close", "book", pos=[NX + 0.4, 8.2, BKZ - 3.4], endPos=[NX + 0.3, 7.6, BKZ - 3.0], target=[NX, 3.2, BKZ + 0.6], fov=46),   # opens book
    S(T_EMPTY_FACE, "face", "noob", pos=[NX + 1.0, 4.4, NZ - 5.5], endPos=[NX + 0.8, 4.3, NZ - 4.9], target=[NX, 3.9, NZ], fov=34),  # shocked
    S(T_WALK, "medium", "teacher", pos=[NX - 6.0, 4.6, NZ + 2.5], endPos=[NX - 5.4, 4.4, NZ + 1.2], target=[NX + 1, 3.2, NZ - 6], fov=50),  # teacher walks over (over noob's shoulder)
    S(T_SCARED, "face", "noob", pos=[NX - 1.0, 4.3, NZ - 5.5], endPos=[NX - 0.8, 4.2, NZ - 4.8], target=[NX, 3.8, NZ], fov=34),
    S(T_RING, "medium", "teacher", pos=[NX - 5.0, 5.0, NZ - 0.6], endPos=[NX - 4.6, 4.9, NZ - 1.4], target=[NX + 1.0, 3.6, NZ - 6.2], fov=46),  # phone call
    S(T_LEAVE, "wide", "teacher", pos=[-6, 8.5, 13.5], endPos=[-4, 8, 12.5], target=[8, 4, -8], fov=52),          # leaves through the door
    S(T_REALIZE, "face", "noob", pos=[NX + 0.6, 4.3, NZ - 5.2], endPos=[NX + 0.4, 4.2, NZ - 4.6], target=[NX, 3.8, NZ], fov=34),   # realizes he's safe
    S(T_SONG, "medium", "noob", pos=[NX + 2, 4.5, NZ + 12], endPos=[NX + 1, 4.2, NZ + 10.5], target=[NX, 3, NZ + 2.6], fov=46),       # party
    S(T_SONG + 2.5, "wide", "noob", pos=[-9, 9, 13.5], endPos=[-6, 8, 12.5], target=[0, 3, 0], fov=56),
    S(T_SONG + 5.0, "low", "noob", pos=[NX - 2, 1.6, NZ + 9], endPos=[NX - 1, 1.8, NZ + 8], target=[NX, 3.6, NZ + 2.6], fov=48),
]

script = {
    "title": "Homework 📓",
    "fps": 30,
    "duration": T_END,
    "lighting": "cinematic",
    "lightingOverrides": {
        "sky": ["#FF9F55", "#FFD9A0"], "fog": [60, 200],
        "ambient": 0.14, "ambientSky": "#6C6A9C", "ambientGround": "#3A2618",
        "key": 2.8, "keyColor": "#FFB45E", "keyDir": SUN,
        "fill": 0.22, "fillColor": "#7884C0",
        "rim": 0.45, "rimColor": "#FF9A50", "rimDir": [SUN[0], -0.2, SUN[2]],
        "shadowDarkness": 0.85, "ao": 0.6,
        "exposure": 0.95, "contrast": 1.4,
        "grade": {"globalSaturation": 5, "globalHue": 30, "globalDensity": 15, "shadowsHue": 235, "shadowsDensity": 35,
                  "shadowsSaturation": 15, "highlightsHue": 35, "highlightsDensity": 35, "highlightsSaturation": 10},
        "vignette": 3.2, "bloom": {"threshold": 0.6, "weight": 0.4}, "grain": 7, "glow": 0.5,
        "particles": {"count": 160, "color": "#C9935A", "area": [40, 10, 28], "size": 0.035},
    },
    "autoFrame": False,
    "mainCharacter": "noob",
    "characters": chars,
    "dialogue": [],
    "actions": acts,
    "moves": moves,
    "shots": shots,
    "props": props,
    "lights": lights,
    "song": {"file": "song.mp3", "start": T_SONG, "fadeOut": 1.5},
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)

# ---------------------------------------------------------------- audio: silence, then the song from T_SONG (no narration)
build = os.path.join(HERE, "build")
os.makedirs(build, exist_ok=True)
json.dump({"duration": T_END, "lines": []}, open(os.path.join(build, "timeline.json"), "w"))
song = os.path.join(HERE, "song.mp3")
dur = T_END - T_SONG
os.system(f'ffmpeg -loglevel error -y -f lavfi -t {T_END} -i anullsrc=r=48000:cl=stereo -i "{song}" '
          f'-filter_complex "[1:a]atrim=0:{dur},afade=t=out:st={dur - 1.5}:d=1.5,adelay={int(T_SONG * 1000)}|{int(T_SONG * 1000)},aresample=48000[s];[0:a][s]amix=inputs=2:duration=first:normalize=0[a]" '
          f'-map "[a]" -t {T_END} "{os.path.join(build, "voice.wav")}"')
print(f"wrote script.json: {len(props)} props, {len(acts)} actions, {len(shots)} shots; audio {T_END}s, song from {T_SONG}s")
