"""Generates script.json for "The Notebook" (goldfish world). Run: python3 shorts/goldfish/build_script.py

Times use dialogue anchors ("L12", "L12.end", "L12@word", with +/- offsets), so staging follows the voice.
"""
import json
import math
import os

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = [l.strip() for l in open(os.path.join(HERE, "story.txt")) if l.strip()]

# ---------------------------------------------------------------- sets (110 studs apart)
TOWN, DINER, SCHOOL, GRAN, NURSERY, BED, JAIL, PAGES = (0, 0), (110, 0), (-110, 0), (0, -120), (110, -120), (-110, -120), (220, 0), (0, 130)
FACE_X = PI / 2

props, lights = [], []
def P(size, pos, color="#A3A2A5", **kw):
    props.append({"size": size, "pos": pos, "color": color, **kw})

WHITE, CONCRETE, GLASS, DARK = "#F2F2F2", "#9A9A9A", "#8FC9EA", "#2B2B30"

def sign(text, x, y, z, w, h, bg="#1F3A5F", ink="#FFFFFF", rotY=0, **kw):
    P([w, h, 0.1], [x, y, z], bg, text={"lines": text if isinstance(text, list) else [text], "bg": bg, "ink": ink}, rotY=rotY, noShadow=True, **kw)

def window(x, y, z, w=5, h=5, frame=WHITE, glass=GLASS, sill=True):
    P([w + 0.8, h + 0.8, 0.3], [x, y, z + 0.1], frame)
    P([w, h, 0.4], [x, y, z + 0.15], glass)
    P([0.3, h, 0.5], [x, y, z + 0.2], frame)
    P([w, 0.3, 0.5], [x, y, z + 0.2], frame)
    if sill:
        P([w + 1.4, 0.4, 1.0], [x, y - h / 2 - 0.5, z + 0.4], frame)

def awning(x, y, z, w, c1, c2):
    for k in range(int(w // 2)):
        P([2, 0.3, 3.2], [x - w / 2 + 1 + 2 * k, y, z + 1.6], c1 if k % 2 == 0 else c2, rotX=-0.35)

def shop(x, zf, w, body, name, sign_bg, aw=("#C62828", "#F2F2F2"), floors=2, door="#5A3B22", d=16):
    """Two-storey shop: storefront with big windows, awning, name sign, upper windows, cornice, roof parapet."""
    H = 12 * floors
    zc = zf - d / 2
    P([w, H, d], [x, H / 2 + 0.4, zc], body)
    P([w + 0.6, 1.0, d + 0.6], [x, H + 0.9, zc], WHITE)                           # cornice
    P([w + 0.2, 1.6, 0.6], [x, H + 2.0, zf - 0.3], body)                           # parapet
    P([w + 0.4, 0.8, 0.8], [x, 12.4, zf + 0.2], WHITE)                             # floor band
    for cx in (x - w / 2, x + w / 2):
        P([1.0, H, 1.0], [cx, H / 2 + 0.4, zf], WHITE)                             # pilasters
    P([4.4, 8, 0.4], [x, 4.4, zf + 0.1], WHITE)                                     # door frame
    P([3.6, 7.4, 0.5], [x, 4.1, zf + 0.2], door)
    P([2.8, 3, 0.55], [x, 5.4, zf + 0.25], GLASS)
    for sx in (-1, 1):
        window(x + sx * (w / 4 + 1), 5.0, zf, w / 2 - 6.5, 5.5, frame="#3A3A40", sill=False)   # shop windows
    awning(x, 9.6, zf, w - 2, *aw)
    sign(name, x, 11.3, zf + 0.35, min(w - 3, 14), 1.8, bg=sign_bg)
    for f in range(1, floors):
        for k in (-1, 0, 1):
            window(x + k * w / 3.2, 12 * f + 6.5, zf, 3.6, 4.6)

def house(x, zf, body, roof, w=22, d=16, wall=12, door="#6B4226"):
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
    P([4, 7.5, 0.5], [x, 1 + 3.75, zf + 0.2], door)
    P([0.5, 0.5, 0.5], [x + 1.4, 1 + 3.6, zf + 0.55], "#E0B840", shape="sphere")
    P([7, 0.6, 3], [x, 0.3, zf + 1.5], CONCRETE)
    for wx in (x - w / 4 - 1, x + w / 4 + 1):
        window(wx, 1 + 6.5, zf)
        P([4.6, 1.2, 1.2], [wx, 3.2, zf + 0.9], "#7A5230")                           # flower box
        for k in (-1.4, 0, 1.4):
            P([0.9, 0.9, 0.9], [wx + k, 4.1, zf + 0.9], ("#E84393", "#F1C40F", "#E74C3C")[int(k + 1.4) % 3], shape="sphere")
    P([2.6, rh + 3, 2.6], [x + w / 4, 1 + wall + 0.8 + (rh + 3) / 2 + 1.5, zc - d / 6], "#8E4B36")
    P([0.15, 3, 8], [x - w / 2 - 6, 1.5, zf + 6], WHITE)                            # picket fence bits
    for k in range(5):
        P([0.5, 3.4, 0.5], [x - w / 2 - 6, 1.7, zf + 2.5 + k * 1.8], WHITE)

def tree(x, z, s=1.0):
    P([1.6 * s, 9 * s, 1.6 * s], [x, 4.5 * s, z], "#6B4423", shape="cylinder")
    P([9 * s, 8 * s, 9 * s], [x, 11 * s, z], "#3E8E3A", shape="sphere")
    P([6 * s, 5 * s, 6 * s], [x + 2 * s, 14 * s, z - 1 * s], "#4AA046", shape="sphere")

def lamp(x, z):
    P([0.6, 12, 0.6], [x, 6, z], "#2E2E33", shape="cylinder")
    P([1.6, 1.0, 1.6], [x, 12.3, z], "#000", glow="#FFE7A8")
    P([2.2, 0.4, 2.2], [x, 12.9, z], "#2E2E33")

def street(cx, cz, length):
    P([length, 0.1, 14], [cx, 0.05, cz], "#3A3A40", noShadow=True, floor=True)
    for o in (-9.5, 9.5):
        P([length, 0.4, 5], [cx, 0.2, cz + o], "#BDBDBD", floor=True)
        P([length, 0.42, 0.3], [cx, 0.21, cz + o + (2.35 if o < 0 else -2.35)], "#8F8F8F", noShadow=True, noCollide=True)   # curb
    for k in range(int(length // 8)):
        P([4, 0.12, 0.4], [cx - length / 2 + 4 + k * 8, 0.1, cz], "#F2C94C", noShadow=True)
    for k in range(6):                                                                  # crosswalk
        P([1.2, 0.12, 12], [cx + 30 + k * 2, 0.11, cz], WHITE, noShadow=True)

def room(cx, cz, wall_color, floor_color, w=40, d=24, h=14):
    P([w, 0.2, d], [cx, 0.1, cz], floor_color, noShadow=True, floor=True)
    P([w, h, 1], [cx, h / 2, cz - d / 2], wall_color)
    for sx in (-1, 1):
        P([1, h - 0.05, d - 1.02], [cx + sx * w / 2, (h - 0.05) / 2, cz + 0.51], wall_color)
    P([w, 0.6, 1.2], [cx, 0.3, cz - d / 2 + 0.6], WHITE)
    P([w, 0.6, 1.2], [cx, h - 0.3, cz - d / 2 + 0.6], WHITE)                        # crown moulding
    lights.append({"pos": [cx, h - 2, cz + 2], "color": "#FFE2B8", "intensity": 0.6, "range": 30})

# ---- main street: shops behind, road in front, the bank at the end (also the crash scene)
TX, TZ = TOWN
for x, w, body, name, sbg, aw in ((-44, 22, "#C98A5A", "PET SHOP", "#2E7D32", ("#2E7D32", "#F2F2F2")),
                                  (-20, 22, "#E8D9B5", "DINER", "#C62828", ("#C62828", "#F2F2F2")),
                                  (4, 22, "#BFD8E8", "BOOKS", "#283593", ("#283593", "#F2F2F2")),
                                  (28, 22, "#D8C3E8", "NOTEBOOKS 4 U", "#6A1B9A", ("#F9A825", "#F2F2F2"))):
    shop(TX + x, TZ - 13, w, body, name, sbg, aw)
# the bank: stone front with columns and steps
BKX = TX + 56
P([26, 22, 18], [BKX, 11.4, TZ - 22], "#E6E0D0")
P([28, 3, 20], [BKX, 23.9, TZ - 22], "#D2CBB8")
P([28, 5, 1], [BKX, 21, TZ - 12.8], "#D2CBB8", shape="wedge", rotY=PI)
for k in range(5):
    P([1.6, 14, 1.6], [BKX - 10 + k * 5, 8.4, TZ - 11.5], WHITE, shape="cylinder")
for k in range(3):
    P([26 - k * 2, 0.6, 3 - k * 0.8], [BKX, 0.3 + k * 0.6, TZ - 10 - k * 0.8], "#CFC9B8", floor=True)
sign("BANK", BKX, 17.6, TZ - 12.4, 10, 2.4, bg="#1B2A41", ink="#F2C94C")
P([4.4, 8, 0.4], [BKX, 5.4, TZ - 12.9], "#3A3A40")
street(TX + 5, TZ + 6.5, 150)
for x in (-50, -26, 0, 24, 48):
    lamp(TX + x, TZ - 0.6)
for x in (-58, 62):
    tree(TX + x, TZ - 4, 0.8)
P([3, 1.4, 1.2], [TX - 32, 1.1, TZ - 2], "#7A5230")                               # bench
P([3, 1.6, 0.3], [TX - 32, 2.2, TZ - 2.6], "#7A5230")
P([1.2, 2.2, 1.2], [TX - 8, 1.5, TZ - 1.2], "#C62828", shape="cylinder")              # fire hydrant
P([1.4, 3, 1.4], [TX + 16, 1.9, TZ - 1.2], "#1E4E9C")                              # mailbox
# goldfish bowl in the pet shop window
P([3.2, 3.2, 3.2], [TX - 49.5, 4.6, TZ - 11.2], "#BFEFFF", shape="sphere", alpha=0.45, id="bowl", noShadow=True)
P([0.9, 0.55, 0.4], [TX - 49.5, 4.6, TZ - 11.2], "#F28C1A", shape="sphere", id="fish",
  keys=[{"t": "L1", "pos": [TX - 50.2, 4.6, TZ - 11.2]}, {"t": "L1.end", "pos": [TX - 48.8, 4.7, TZ - 11.2]}])
P([3.6, 1.0, 3.6], [TX - 49.5, 3.0, TZ - 11.2], "#5A3B22", shape="cylinder")

# the crash: armoured truck rolls in from the left, hits the lamp post by the bank, money flies
TRK = "truck"
P([13, 6, 6], [TX - 14, 4.0, TZ + 6.5], "#5F6F64", id=TRK,
  keys=[{"t": "L12-0.1", "pos": [TX - 14, 4.0, TZ + 6.5], "rotY": 0},
        {"t": "L13", "pos": [TX + 38, 4.0, TZ + 6.5], "rotY": 0, "ease": "linear"},
        {"t": "L13+0.3", "pos": [TX + 41, 4.0, TZ + 5.0], "rotY": 0.35, "ease": "out"}])
P([4, 4.4, 5.8], [8.4, -0.8, 0], "#4E5A52", parent=TRK)                           # cab
P([0.3, 2.2, 5], [10.45, 0.2, 0], "#26313A", parent=TRK)                           # windscreen
P([0.3, 1.4, 4.5], [6.6, 1.0, 3.05], "#000", glow="#F2C94C", parent=TRK, rotY=PI / 2)
sign("BANK", 0, 1.2, 3.06, 5, 1.4, bg="#1B2A41", ink="#F2C94C", parent=TRK)
for dx in (-4.5, 4.5, 8.4):
    for dz in (-3, 3):
        P([2.8, 1.2, 2.8], [dx, -2.6, dz], "#151515", shape="cylinder", parent=TRK, rotX=PI / 2)
P([9, 7, 9], [TX + 46, 4, TZ + 4], "#000", glow="#FF8A2A", shape="sphere", show=["L13", "L13.end+0.35"], id="boom")
lights.append({"pos": [TX + 46, 6, TZ + 8], "color": "#FF9A3A", "intensity": 0.8, "range": 30})
# money: bills burst up at Boom and rain down over the street
import random
random.seed(4)
for k in range(26):
    x, z = TX + 20 + random.uniform(-14, 18), TZ + random.uniform(-2, 12)
    P([1.4, 0.06, 0.7], [x, 14 + random.uniform(0, 8), z], "#3E9B4F", id=f"bill{k}", show=["L13@Boom", "L31"] if False else ["L13", "L30"],
      fall={"t": "L13+0.15", "g": 3.5 + random.uniform(0, 2), "spin": random.uniform(0.5, 2)}, noShadow=True)
for k in range(14):                                                                  # bills already on the ground
    x, z = TX + 14 + random.uniform(-10, 22), TZ + random.uniform(-2, 12)
    P([1.4, 0.05, 0.7], [x, 0.45, z], "#3E9B4F", rotY=random.uniform(0, 3), show=["L14", "L30"], noShadow=True, noCollide=True)
# police car
POL = (TX + 20, TZ + 9.5)
P([11, 2.4, 5.4], [POL[0], 2.0, POL[1]], WHITE, id="police", show=["L15", "L30"])
P([6, 2.2, 5.0], [-0.6, 2.3, 0], "#1B1B22", parent="police")
P([6.2, 0.4, 5.1], [-0.6, 3.4, 0], WHITE, parent="police")
P([11.05, 1.0, 5.45], [0, -0.2, 0], "#1B2A6B", parent="police")
P([1.2, 0.5, 1.4], [-0.6, 3.85, -0.9], "#000", glow="#FF3030", parent="police")
P([1.2, 0.5, 1.4], [-0.6, 3.85, 0.9], "#000", glow="#3050FF", parent="police")
for dx in (-3.6, 3.6):
    for dz in (-2.6, 2.6):
        P([2.4, 1.0, 2.4], [dx, -0.8, dz], "#151515", shape="cylinder", parent="police", rotX=PI / 2)
# my backpack (stands by my feet; opens at L17)
ME_CRASH = (TX + 10, TZ + 1.5)
P([1.8, 2.2, 1.0], [ME_CRASH[0] - 0.6, 1.5, ME_CRASH[1] + 1.9], "#E67E22", id="backpack")
for k in range(3):
    P([1.2, 0.5, 0.6], [ME_CRASH[0] - 0.6, 2.7 + k * 0.4, ME_CRASH[1] + 1.9], "#3E9B4F", show=["L17@opened", "L30"], id="cash" if k == 2 else None)
props[:] = [{k: v for k, v in p.items() if v is not None} for p in props]

# ---- diner (pay first)
DX, DZ = DINER
room(DX, DZ, "#F6E3C6", "#E8E8E8")
for k in range(10):                                                                  # checker floor stripe
    P([4, 0.22, 4], [DX - 18 + k * 4, 0.11, DZ - 4], "#1B1B1B" if k % 2 else WHITE, noShadow=True, floor=True)
P([18, 3.4, 3], [DX - 4, 1.7, DZ - 5], "#C62828")                                 # counter
P([18.4, 0.4, 3.4], [DX - 4, 3.6, DZ - 5], "#ECECEC")
for k in range(4):
    P([1.6, 0.4, 1.6], [DX - 10 + k * 4, 2.6, DZ - 1.8], "#C62828", shape="cylinder", noCollide=True)
    P([0.4, 2.4, 0.4], [DX - 10 + k * 4, 1.2, DZ - 1.8], "#9A9A9A", shape="cylinder", noCollide=True)
P([2.4, 1.6, 1.6], [DX + 2, 4.6, DZ - 5.5], "#3A3A40", id="register")
P([2.0, 0.8, 0.3], [DX + 2, 5.4, DZ - 4.7], "#000", glow="#7CFF8A")
sign(["PAY FIRST!", "(you WILL forget)"], DX - 4, 10, DZ - 11.4, 14, 4.4, bg="#FFF4D6", ink="#C62828", id="paysign")
sign("MENU", DX + 12, 9.5, DZ - 11.4, 6, 2, bg="#1B1B1B", ink="#F2C94C")
P([1.6, 0.4, 1.6], [DX - 6, 3.9, DZ - 5.2], WHITE, shape="cylinder")              # plates, burger
P([1.0, 0.7, 1.0], [DX - 6, 4.4, DZ - 5.2], "#A0522D", shape="sphere")
window(DX + 12, 6.5, DZ - 11.5, 6, 4)

# ---- school (one word a day)
SX, SZ = SCHOOL
room(SX, SZ, "#E8DCC0", "#B98B5A")
P([16, 6.4, 0.3], [SX, 7.4, SZ - 11.4], "#5A3A22")
sign(["THE"], SX, 7.4, SZ - 11.2, 15, 5.6, bg="#24452F", ink="#F2F2F2", id="board")
sign("WORD OF THE DAY:", SX, 11.4, SZ - 11.3, 10, 1.3, bg="#E8DCC0", ink="#3A2A1A")
P([7, 3, 3], [SX + 11, 1.5, SZ - 6], "#8B5A2B")
P([0.9, 1.0, 0.9], [SX + 12.5, 3.5, SZ - 6], "#C62828", shape="sphere")              # apple
for x in (-9, -4.5, 0, 4.5, 9):
    P([3.6, 0.4, 2.6], [SX + x, 2.8, SZ + 4], "#C98F52")
    P([3.2, 2.6, 0.3], [SX + x, 1.3, SZ + 2.9], "#7A5230")
window(SX - 14, 8, SZ - 11.5, 5, 5)
window(SX + 14, 8, SZ - 11.5, 5, 5)
P([0.3, 3, 3], [SX - 19.4, 8, SZ - 2], "#F2F2F2")                                  # clock
P([1.2, 1.2, 0.3], [SX + 8.5, 11, SZ - 11.3], WHITE, shape="cylinder", rotX=PI / 2)

# ---- grandparents' living room (proposal #9,001)
GX, GZ = GRAN
room(GX, GZ, "#E9D8F2", "#8A5A3C")
P([12, 2.6, 4], [GX - 9, 1.3, GZ - 8], "#6A4C93")                                 # sofa
P([12, 3, 1.2], [GX - 9, 3.2, GZ - 9.6], "#6A4C93")
P([7, 0.2, 9], [GX + 2, 0.22, GZ - 1], "#C0392B", noShadow=True, floor=True)                    # rug
sign(["PROPOSAL", "#9,001"], GX + 4, 9, GZ - 11.4, 8, 4, bg="#FFF4D6", ink="#6A1B9A", id="tally")
for k in range(6):
    P([0.3, 1.6, 0.2], [GX - 14 + k * 0.6, 9, GZ - 11.4], "#3A3A40")                # tally marks
P([0.6, 0.6, 0.6], [GX + 1.8, 2.9, GZ + 1.2], "#C62828", id="ringbox", show=["L6", "L7"])
P([0.35, 0.35, 0.35], [GX + 1.8, 3.35, GZ + 1.2], "#FFE680", shape="sphere", glow="#FFE680", show=["L6", "L7"])
window(GX + 13, 8, GZ - 11.5, 5, 5)
P([3, 5, 3], [GX + 15, 2.5, GZ - 8], "#5A3B22")                                    # grandfather clock
P([2, 2, 0.2], [GX + 15, 4, GZ - 6.4], WHITE, shape="cylinder", rotX=PI / 2)

# ---- nursery (rule #1)
NX, NZ = NURSERY
room(NX, NZ, "#CFE8F5", "#E8D9B5")
P([7, 3.2, 4], [NX, 1.6, NZ - 2], WHITE)                                           # crib
for k in range(8):
    P([0.25, 3, 0.25], [NX - 3.3 + k * 0.94, 4.6, NZ - 4], WHITE)
P([7, 0.3, 0.3], [NX, 6.1, NZ - 4], WHITE)
sign(["RULE #1:", "ALWAYS TRUST", "YOUR NOTEBOOK"], NX, 9, NZ - 11.4, 12, 5.6, bg="#FFFDF2", ink="#283593", id="rule")
P([1.2, 1.2, 1.2], [NX + 9, 0.8, NZ - 4], "#F1C40F")
P([1.2, 1.2, 1.2], [NX + 10.4, 0.8, NZ - 4], "#E74C3C")
P([1.2, 1.2, 1.2], [NX + 9.7, 2.0, NZ - 4], "#3498DB")

# ---- my bedroom
BX_, BZ = BED
room(BX_, BZ, "#D7E6C8", "#9C6B3C")
P([7, 1.8, 11], [BX_ - 12, 0.9, BZ - 5], "#2E6FD8")                                # bed
P([6, 0.8, 2.4], [BX_ - 12, 2.2, BZ - 9.4], WHITE)
P([6, 1.2, 0.3], [BX_ + 10, 3.4, BZ - 11.2], "#7A5230")                              # shelf
for k in range(5):
    P([0.6, 1.6, 1.2], [BX_ + 7.8 + k * 1.0, 4.8, BZ - 10.8], ("#C62828", "#2E7D32", "#283593", "#F9A825", "#6A1B9A")[k])
sign(["MY SECRET:", "I remember", "everything"], BX_ + 1, 8.6, BZ - 11.4, 7, 4.2, bg="#FFFDF2", ink="#1B1B1F", text_lined=None) if False else None
window(BX_ - 2, 8, BZ - 11.5, 6, 5)
P([3.2, 3.2, 3.2], [BX_ + 10, 5.2, BZ - 9.8], "#BFEFFF", shape="sphere", alpha=0.45, noShadow=True)   # my own goldfish
P([0.9, 0.55, 0.4], [BX_ + 10, 5.2, BZ - 9.8], "#F28C1A", shape="sphere")

# ---- jail
JX, JZ = JAIL
room(JX, JZ, "#8E8E8E", "#6E6E6E", w=30)
for k in range(13):
    P([0.35, 13.6, 0.35], [JX - 12 + k * 2, 7, JZ + 4], "#3A3A40", shape="cylinder")
P([26, 0.6, 0.6], [JX, 13.4, JZ + 4], "#3A3A40")
P([26, 0.6, 0.6], [JX, 6.6, JZ + 4], "#3A3A40")
P([8, 2.2, 3.4], [JX - 6, 1.1, JZ - 6], "#5A5A5A", noCollide=True)                 # bunk
window(JX + 4, 10, JZ - 11.5, 3, 3, frame="#3A3A40")
for k in range(4):
    P([0.2, 3, 0.4], [JX + 3.1 + k * 0.6, 10, JZ - 11.2], "#2B2B30")
lights.append({"pos": [JX, 11, JZ - 2], "color": "#BFD8FF", "intensity": 0.7, "range": 26})

# ---- notebook pages (inserts): big page in an open notebook, held by a hand
PAGE_W, PAGE_H = 3.4, 4.6
PAGE_LIST = {}
def page(pid, lines, k, fish=False, cover="#2E6FD8", hand="#F5CD30", cross=False):
    x, z = PAGES[0] + k * 14, PAGES[1]
    P([PAGE_W * 2 + 0.6, PAGE_H + 0.6, 0.2], [x - PAGE_W / 2, 4, z - 0.2], cover)              # open cover
    P([PAGE_W, PAGE_H, 0.1], [x - PAGE_W, 4, z - 0.05], "#FFFDF2", text={"lines": [], "lined": True})   # left page (blank, lined)
    P([PAGE_W, PAGE_H, 0.1], [x, 4, z], "#FFFDF2", id=pid,
      text={"lines": lines, "lined": True, "fish": fish, "ink": "#1B1B6B", "cross": cross, "font": "'Comic Sans MS', Montserrat, sans-serif"})
    PAGE_LIST[pid] = (x, z)

page("pgLife", ["Your name: Max", "You live at", "#3 Elm St", "Pink lady", "= MOM"], 0)
page("pgFish", ["Math test", "today!", "Lunch: $2", "Smile :)"], 1, fish=True)
page("pgFake", ["I stole", "the money.", "It's in my", "backpack."], 2)
page("pgTruth", ["I stole", "the money.", "Check my", "pockets."], 3, cover="#C62828", hand="#CC8E69")
page("pgJail", ["Your best", "friend", "remembers."], 4, cover="#C62828", hand="#CC8E69")
page("pgRule", ["RULE #1:", "Always trust", "your", "notebook."], 5, cover="#F28CB1", hand="#CC8E69")
P([60, 0.2, 30], [PAGES[0] + 34, 0.1, PAGES[1]], "#3A3F55", noShadow=True)                    # dark desk under the pages

def page_shot(pid):
    x, z = PAGE_LIST[pid]
    return {"pos": [x - 0.2, 4.3, z + 10.4], "endPos": [x - 0.1, 4.2, z + 9.6], "target": [x - 0.25, 4.0, z], "fov": 40}

# ---------------------------------------------------------------- characters
SKIN = "#CC8E69"
def T(torso, legs, head=SKIN):
    return {"torso": torso, "head": head, "arms": SKIN, "legs": legs}
MYBOOK, KAIBOOK = "#2E6FD8", "#C62828"
chars = {
    "me": {"position": [BED[0] - 3, 0, BED[1] + 1], "rotationY": 0.3, "bob": False,
           "notebook": {"color": MYBOOK, "show": [[-1, "L15@grabbed"], ["L23@grabbed", 999]],
                        "changes": [{"t": "L23@grabbed", "color": KAIBOOK}]},
           "voice": {"exaggeration": 0.5, "cfg_weight": 0.5}},
    "kai": {"position": [BED[0] + 4, 0, BED[1] + 1], "rotationY": -0.4, "colors": T("#2B2D42", "#8D99AE"),
            "notebook": {"color": KAIBOOK, "show": [[-1, "L23@grabbed"], ["L29", 999]]}, "pen": True,
            "accessories": ["shortHair", "roundGlasses"]},
    "p1": {"position": [TX - 26, 0, TZ + 1], "rotationY": 0.2, "colors": T("#2E8B57", "#333333"), "notebook": {"color": "#F9A825"}, "accessories": ["shortHair"]},
    "p2": {"position": [TX - 40, 0, TZ + 0.5], "rotationY": 0.5, "colors": T("#8E44AD", "#2C3E50"), "notebook": {"color": "#2E7D32"}, "accessories": ["longHair"]},
    "p3": {"position": [TX - 14, 0, TZ + 1.5], "rotationY": -0.4, "colors": T("#3A7BD5", "#2B2B2B"), "notebook": {"color": "#6A1B9A"}},
    "mom": {"position": [TX - 20, 0, TZ + 1.2], "rotationY": -0.6, "colors": T("#E84393", "#3B3B6D"), "accessories": ["longHair"], "notebook": {"color": "#F28CB1"}},
    "cashier": {"position": [DX + 2, 0, DZ - 8.6], "rotationY": 0, "colors": T("#F2F2F2", "#C62828"), "accessories": ["redCap"], "notebook": {"color": "#C62828"}},
    "customer": {"position": [DX + 2, 0, DZ - 1.2], "rotationY": PI, "colors": T("#1ABC9C", "#2C3E50"), "notebook": {"color": "#1ABC9C"}},
    "teacher": {"position": [SX + 6, 0, SZ - 5], "rotationY": -0.3, "colors": T("#6B8E23", "#3B2F2F"), "accessories": ["shortHair", "glasses"], "notebook": {"color": "#5A3A22"}},
    "kid1": {"position": [SX - 4.5, 0, SZ + 6.2], "rotationY": PI, "colors": T("#E67E22", "#34495E"), "notebook": {"color": "#E67E22"}},
    "kid2": {"position": [SX + 4.5, 0, SZ + 6.2], "rotationY": PI, "colors": T("#F1C40F", "#7F8C8D"), "notebook": {"color": "#F1C40F"}},
    "grandpa": {"position": [GX + 1.8, 0, GZ + 3], "rotationY": PI, "colors": T("#5D6D7E", "#2C3E50"), "accessories": ["topHat", "roundGlasses"]},
    "grandma": {"position": [GX + 1.8, 0, GZ - 1.5], "rotationY": 0, "colors": T("#7B5EA7", "#5B5B5B"), "accessories": ["bunHair", "roundGlasses"], "scale": 0.95, "notebook": {"color": "#7B5EA7"}},
    "baby": {"position": [NX, 3.2, NZ - 2], "rotationY": 0, "colors": T("#F5F5F5", "#F5F5F5"), "scale": 0.5, "notebook": {"color": "#F28CB1"}, "accessories": []},
    "cop1": {"position": [POL[0] - 3, 0, ME_CRASH[1] + 4.5], "rotationY": PI - 0.3, "colors": T("#1B2A6B", "#141A33"), "accessories": ["redCap"],
             "notebook": {"color": MYBOOK, "show": [["L15@grabbed", 999]]}},
    "cop2": {"position": [POL[0] + 2, 0, ME_CRASH[1] + 4.5], "rotationY": PI + 0.3, "colors": T("#1B2A6B", "#141A33")},
}
chars["cop1"]["accessories"] = []
MAIN = "me"

# ---------------------------------------------------------------- moves
moves = []
def M(char, t, pos, yaw=None, ease="step"):
    m = {"char": char, "t": t, "pos": list(pos), "ease": ease}
    if yaw is not None:
        m["yaw"] = yaw
    moves.append(m)

# me: off in the bedroom at first (not seen until L8), then the street
M("me", 0, (BED[0] - 3, 0, BED[1] + 1), 0.3)
M("kai", 0, (BED[0] + 4, 0, BED[1] + 1), -0.4)
M("me", "L12-0.05", (ME_CRASH[0], 0, ME_CRASH[1]), 0.0)
M("kai", "L12-0.05", (TX - 60, 0, TZ - 20), 0.0)                                   # out of sight until L19
M("kai", "L19-0.05", (ME_CRASH[0] + 4.5, 0, ME_CRASH[1] - 2.0), -0.5)
M("cop1", 0, (TX - 80, 0, TZ - 60))
M("cop2", 0, (TX - 90, 0, TZ - 60))
M("cop1", "L15-0.05", (ME_CRASH[0] - 3.2, 0, ME_CRASH[1] - 2.6), 0.6)
M("cop2", "L15-0.05", (ME_CRASH[0] - 6.2, 0, ME_CRASH[1] - 1.4), 0.5)
# me grabs Kai's notebook: step toward him
M("me", "L23", (ME_CRASH[0], 0, ME_CRASH[1]), 0.0)
M("me", "L23@grabbed", (ME_CRASH[0] + 2.2, 0, ME_CRASH[1] - 0.6), -2.4, "io")
# cops go to Kai
M("cop1", "L26", (ME_CRASH[0] - 3.2, 0, ME_CRASH[1] - 2.6), 0.6)
M("cop1", "L26+0.01", (ME_CRASH[0] + 6.6, 0, ME_CRASH[1] + 0.2), -1.6)
M("cop2", "L26", (ME_CRASH[0] - 6.2, 0, ME_CRASH[1] - 1.4), 0.5)
M("cop2", "L26+0.01", (ME_CRASH[0] + 4.6, 0, ME_CRASH[1] + 2.4), PI)
# jail
M("kai", "L29-0.05", (JX - 6, 0, JZ - 5.5), 0.0)
M("me", "L29-0.05", (JX + 6, 0, JZ + 9), PI + 0.4)
M("cop1", "L29-0.05", (TX - 80, 0, TZ - 60))
M("cop2", "L29-0.05", (TX - 90, 0, TZ - 60))

# pockets stuffed with cash (Kai stands still from L19 to L28)
KX, KZ = ME_CRASH[0] + 4.5, ME_CRASH[1] - 2.0
for i, (dx, dz) in enumerate(((0.75, 0.55), (-0.75, 0.55))):   # rotated by Kai's yaw at placement time below
    pass
ky = -0.5
for i, lx in enumerate((1.05, -1.05)):
    wx, wz = KX + lx * math.cos(ky) + 0.62 * math.sin(ky), KZ - lx * math.sin(ky) + 0.62 * math.cos(ky)
    P([0.75, 0.3, 0.5], [wx, 2.25, wz], "#3E9B4F", rotY=ky + 0.25, show=["L19", "L29-0.05"], id=f"pocket{i}", noCollide=True, rotZ=0.5 * (1 if i else -1))
    P([0.75, 0.3, 0.5], [wx, 2.5, wz + 0.05], "#4FB360", rotY=ky - 0.3, show=["L26@stuffed", "L29-0.05"], noCollide=True, rotZ=-0.6 * (1 if i else -1))

# ---------------------------------------------------------------- actions and faces
acts = []
def A(char, anim, start, end, fade=0.2):
    acts.append({"char": char, "anim": anim, "start": start, "end": end, "fade": fade})
def F(char, face, start, end):
    acts.append({"char": char, "face": face, "start": start, "end": end})

# L0-2 street: people forget, read, remember
for k in ("p1", "p2", "p3", "mom"):
    A(k, "confused", "L0@forgets", "L0.end+0.2")
    F(k, "nervous", "L0@forgets", "L0.end+0.2")
    A(k, "read", "L1", "L3.end")
A("p1", "walk", "L2", "L2.end")
A("mom", "wave", "L3@mom", "L3.end+0.4")
F("mom", "happy", "L3@mom", "L3.end+0.4")
# L4 diner
A("customer", "showBook", "L4", "L4@because")
A("cashier", "point", "L4@pay", "L4@because")
A("customer", "confused", "L4@because", "L4.end+0.3")
F("customer", "nervous", "L4@because", "L4.end+0.3")
A("cashier", "laugh", "L4@forget", "L4.end+0.3")
# L5 school
A("teacher", "point", "L5", "L5.end+0.2")
for k in ("kid1", "kid2"):
    A(k, "sit", 0, "L6", 0.01)
    A(k, "write", "L5@Today", "L5.end+0.2")
F("teacher", "smug", "L5@Today", "L5.end+0.2")
# L6 proposal
A("grandpa", "sit", "L6-0.1", "L7", 0.05)
A("grandpa", "showBook", "L6@proposed", "L6@She")
A("grandma", "shocked", "L6@proposed", "L6@She")
F("grandma", "shocked", "L6@proposed", "L6@She")
A("grandma", "cheer", "L6@She", "L6.end+0.4")
F("grandma", "happy", "L6@She", "L6.end+0.4")
F("grandpa", "happy", "L6@yes", "L6.end+0.4")
# L7 baby
A("baby", "read", "L7", "L7.end+0.2")
# L8-11 bedroom
A("me", "read", "L8", "L8@remember")
F("me", "smug", "L8@remember", "L9")
A("kai", "wave", "L9@Kai", "L9.end+0.2")
F("kai", "happy", "L9@Kai", "L11.end")
A("kai", "write", "L10", "L10.end+0.1")
A("me", "write", "L11", "L11.end+0.1")
# L12-14 crash
A("me", "read", "L12", "L12@crashed")
A("me", "shocked", "L12@crashed", "L14.end")
F("me", "shocked", "L12@crashed", "L14@Ten")
for k in ("p1", "p3", "mom"):
    A(k, "scared", "L13", "L14@Ten")
    A(k, "confused", "L14@Ten", "L14.end+0.3")
M("p1", "L12-0.05", (TX + 2, 0, TZ - 1.5), 0.3)
M("p3", "L12-0.05", (TX + 18, 0, TZ - 2.0), -0.5)
M("mom", "L12-0.05", (TX - 4, 0, TZ - 2), 0.4)
M("p2", "L12-0.05", (TX - 80, 0, TZ - 30))
for k in ("p1", "p3", "mom"):
    M(k, "L15-0.05", (TX - 60 - 8 * ("p1", "p3", "mom").index(k), 0, TZ - 80))
# L15-18 police read my notebook
A("me", "showBook", "L15@grabbed-0.4", "L15@grabbed")
A("cop1", "read", "L15@grabbed", "L17")
A("cop1", "point", "L17", "L17@backpack+0.4")
F("me", "scared", "L16", "L18")
A("me", "reachDown", "L17@opened", "L17.end+0.2")
F("me", "shocked", "L17@Stacks", "L18")
for c in ("cop1", "cop2"):
    A(c, "shocked", "L18@gasped", "L18@Then")
    F(c, "shocked", "L18@gasped", "L18@Then")
    A(c, "confused", "L18@Then", "L18@read")
    A(c, "shocked", "L18@gasped+0.6" if False else "L18.end-0.6", "L19")
    F(c, "shocked", "L18.end-0.6", "L19")
A("cop1", "read", "L18@read", "L18.end-0.6")
# L19-22 Kai
A("kai", "brag", "L19", "L19.end")
F("kai", "evil", "L19", "L22.end+0.3")
A("kai", "point", "L21", "L21.end") if False else None
F("me", "angry", "L21@no", "L25.end")
A("me", "angry", "L22", "L22.end")
# L23-25 grab Kai's notebook, write the truth
A("kai", "shocked", "L23@grabbed", "L24.end")
F("kai", "shocked", "L23@grabbed", "L26")
A("me", "write", "L24", "L25.end")
for c in ("cop1", "cop2"):
    A(c, "confused", "L23", "L25.end")
# L26-28
A("cop1", "reachDown", "L26@checked+0.3", "L26.end")
A("cop2", "shocked", "L26@stuffed", "L27")
F("cop2", "shocked", "L26@stuffed", "L27")
A("kai", "angry", "L27", "L27@remembers")
A("kai", "point", "L27@him", "L27.end")
F("kai", "angry", "L27", "L28@passed")
A("kai", "confused", "L28@forgot", "L28.end+0.3")
F("kai", "nervous", "L28@forgot", "L28.end+0.3")
F("me", "smug", "L28", "L29")
# L29-30 jail
A("kai", "sit", "L29-0.05", "L31", 0.01) if False else A("kai", "read", "L29", "L29.end")
F("kai", "sad", "L29", "L29.end")
A("kai", "confused", "L30@ten", "L30.end+1.2")
F("kai", "nervous", "L30@ten", "L30.end+1.2")
F("me", "smug", "L29", "L30.end+1.2")
acts = [a for a in acts if a]

# ---------------------------------------------------------------- per-line shots
# (focus, shot types, show list, extra)
S = {
    0: ("p1", ["medium", "wide"], ["p1"]),
    1: ("bowl", ["establish"], ["bowl"]),
    2: ("p2", ["wide", "close"], ["p2"]),
    3: ("pgLife", ["page", "medium"], ["pgLife"]),
    4: ("customer", ["wide", "two", "close"], ["paysign", "customer"]),
    5: ("teacher", ["wide", "close"], ["board", "teacher"]),
    6: ("grandpa", ["wide", "two", "close"], ["grandpa", "grandma"]),
    7: ("baby", ["medium", "page"], ["baby", "pgRule"]),
    8: ("me", ["medium", "close"], ["me"]),
    9: ("kai", ["two", "close"], ["kai"]),
    10: ("kai", ["medium", "two"], ["kai"]),
    11: ("pgFish", ["page", "close"], ["pgFish"]),
    12: ("truck", ["establish", "wide"], ["truck"]),
    13: ("boom", ["wide"], ["boom"]),
    14: ("p1", ["wide", "medium"], ["p1"]),
    15: ("cop1", ["wide", "two", "close"], ["cop1", "police"]),
    16: ("pgFake", ["page"], ["pgFake"]),
    17: ("me", ["medium", "close"], ["me", "cash"]),
    18: ("cop1", ["two", "close", "close"], ["cop1", "cop2"]),
    19: ("kai", ["wide", "medium"], ["kai"]),
    20: ("kai", ["close", "close"], ["kai"]),
    21: ("pgFake", ["close", "page"], ["pgFake"]),
    22: ("kai", ["two", "close"], ["kai"]),
    23: ("me", ["medium", "two"], ["me", "kai"]),
    24: ("me", ["close"], ["me"]),
    25: ("pgTruth", ["page"], ["pgTruth"]),
    26: ("kai", ["wide", "medium"], ["kai"]),
    27: ("kai", ["close", "medium"], ["kai"]),
    28: ("kai", ["medium", "close"], ["kai"]),
    29: ("kai", ["wide", "page"], ["kai", "pgJail"]),
    30: ("kai", ["close", "wide"], ["kai"]),
}
focus_lists = {3: ["pgLife", "mom"], 7: ["baby", "pgRule"], 11: ["pgFish", "me"], 21: ["me", "pgFake"], 29: ["kai", "pgJail"]}

dialogue = []
for i, text in enumerate(TEXT):
    focus, shots, show = S[i]
    d = {"char": "me", "text": text, "focus": focus, "cut": True, "show": show}
    shot_types = [("medium" if s == "page" else s) for s in shots]
    d["shot"] = shot_types
    fl = focus_lists.get(i, [focus] * len(shots))
    if i in focus_lists:
        d["focusList"] = fl
    opts = []
    has_page = any(s == "page" for s in shots)
    for s, f in zip(shots, fl):
        opts.append(page_shot(f) if s == "page" else {})
    if has_page:
        d["shotOpts"] = opts + [opts[-1]] * 3      # long lines get split into extra cuts: keep them on the page
    dialogue.append(d)

# hand-placed: the truck rolling down the street with the bank behind; the boom
dialogue[12]["shotOpts"] = [{"pos": [TX + 14, 6, TZ + 44], "endPos": [TX + 18, 6, TZ + 42], "target": [TX + 18, 5, TZ + 4], "fov": 62}, {}]
dialogue[13]["shotOpts"] = [{"pos": [TX + 30, 4, TZ + 30], "endPos": [TX + 30, 4.5, TZ + 28], "target": [TX + 44, 6, TZ + 3], "fov": 56}]
dialogue[1]["shotOpts"] = [{"pos": [TX - 49.5, 4.8, TZ - 2], "endPos": [TX - 49.5, 4.7, TZ - 4], "target": [TX - 49.5, 4.6, TZ - 11.2], "fov": 40}]
CREW = [{"pos": [ME_CRASH[0] - 1.5, 4.6, ME_CRASH[1] + 17], "endPos": [ME_CRASH[0] - 1.5, 4.5, ME_CRASH[1] + 15.5], "target": [ME_CRASH[0] - 1.8, 3.0, ME_CRASH[1] + 1.5], "fov": 44},
        {"pos": [ME_CRASH[0] - 1.5, 4.4, ME_CRASH[1] + 10], "endPos": [ME_CRASH[0] - 1.7, 4.3, ME_CRASH[1] + 9], "target": [ME_CRASH[0] - 3.4, 3.2, ME_CRASH[1] - 2.4], "fov": 40},
        {"pos": [ME_CRASH[0] - 5.5, 4.3, ME_CRASH[1] + 9], "endPos": [ME_CRASH[0] - 5.6, 4.2, ME_CRASH[1] + 8.2], "target": [ME_CRASH[0] - 5.4, 3.1, ME_CRASH[1] - 1.6], "fov": 40}]
dialogue[18]["shotOpts"] = CREW
dialogue[15]["shotOpts"] = [{}, CREW[0], CREW[1]]
dialogue[1]["focus"] = [TX - 49.5, 4.6, TZ - 11.2]

script = {
    "title": "The Notebook 🐟",
    "mainCharacter": MAIN,
    "focus": "p1",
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
