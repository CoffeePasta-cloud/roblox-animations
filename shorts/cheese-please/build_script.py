"""When the waiter offers cheese on top: a posh noob keeps saying yes. The user's own audio (audio/skit.mp3), word for word.

Run: python3 shorts/cheese-please/build_script.py   then   scripts/render-parallel.sh shorts/cheese-please
Hard cuts only (no transitions), handheld camera all the way. Beats: pasta -> soup -> water -> up on a chair, grating straight into his mouth ->
the shot from above ("it's raining cheese") -> buried. The heaps never grow on screen: they are bigger after each cut.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from sets.restaurant import restaurant, LIGHTS, SEAT, TH, YSEAT, CZ, TX0, TX1, TZ0, TZ1  # noqa: E402
from characters import cast  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
DUR = 41.7
PROPS = restaurant()


def P(size, pos, color=None, **kw):
    p = {"size": size, "pos": [round(v, 4) for v in pos], "noCollide": True, **kw}
    if color:
        p["color"] = color
    PROPS.append(p); return p


# ============================================================ the audio: every word's time (Whisper, gaps filled by ear)
def line(char, *words):
    w = [{"w": a, "start": s, "end": e} for a, s, e in words]
    return {"char": char, "text": " ".join(x["w"] for x in w), "start": w[0]["start"], "end": w[-1]["end"], "words": w}


W, N = "waiter", "noob"
LINES = [
    line(W, ("Would", .02, .22), ("you", .22, .38), ("like", .38, .58), ("some", .58, .84), ("cheese", .84, 1.24), ("on", 1.24, 1.5), ("top,", 1.5, 1.9), ("sir?", 1.95, 2.4)),
    line(N, ("Why,", 2.5, 2.92), ("yes.", 2.98, 3.5), ("Give", 3.62, 3.9), ("me", 3.9, 4.1), ("a", 4.1, 4.3), ("heart", 4.3, 4.66), ("attack", 4.66, 5.06), ("amount.", 5.06, 5.7)),
    line(W, ("Right", 5.8, 6.14), ("away,", 6.14, 6.52), ("sir.", 6.6, 7.05)),
    line(N, ("Excuse", 8.4, 8.84), ("me,", 8.84, 9.06), ("my", 9.06, 9.24), ("good", 9.24, 9.42), ("man,", 9.42, 9.72), ("could", 9.76, 10.04), ("you", 10.04, 10.24), ("put", 10.24, 10.5),
         ("some", 10.5, 10.82), ("into", 10.82, 11.14), ("my", 11.14, 11.44), ("soup?", 11.44, 11.9)),
    line(W, ("Why,", 12.05, 12.36), ("of", 12.38, 12.48), ("course,", 12.48, 12.94), ("sir.", 13.1, 13.55)),
    line(N, ("Mmm,", 13.72, 14.05), ("thank", 14.1, 14.3), ("you,", 14.3, 14.48), ("my", 14.48, 14.62), ("good", 14.62, 14.88), ("man.", 14.88, 15.4)),
    line(W, ("Would", 16.75, 17.0), ("you", 17.0, 17.14), ("also", 17.14, 17.32), ("like", 17.32, 17.6), ("some", 17.6, 17.8), ("in", 17.8, 17.94), ("your", 17.94, 18.08), ("water,", 18.08, 18.6), ("sir?", 18.72, 19.4)),
    line(N, ("Why...", 20.5, 21.1), ("why,", 21.85, 22.12), ("that", 22.14, 22.38), ("sounds", 22.38, 22.74), ("delightful.", 22.74, 23.5)),
    line(N, ("Once", 23.8, 24.14), ("you're", 24.14, 24.36), ("done", 24.36, 24.52), ("with", 24.52, 24.72), ("that,", 24.72, 24.88), ("my", 24.88, 25.08), ("good", 25.08, 25.26), ("man,", 25.26, 25.48),
         ("could", 25.5, 25.66), ("you", 25.66, 25.84), ("just", 25.84, 26.08), ("pipe", 26.08, 26.36), ("it", 26.36, 26.62), ("straight", 27.2, 27.5), ("into", 27.5, 27.86), ("my", 27.86, 28.4), ("mouth?", 28.4, 29.0)),
    line(W, ("Without", 29.3, 29.8), ("hesitation,", 29.8, 30.6), ("sir.", 30.68, 31.1)),
    line(N, ("Oh,", 31.4, 31.8), ("yes.", 31.8, 32.4), ("Excellent.", 33.6, 35.0)),
    line(N, ("Oh,", 35.2, 35.6), ("it's", 35.62, 35.94), ("raining", 35.94, 36.26), ("cheese", 36.26, 36.76), ("and", 36.8, 37.08), ("this", 37.08, 37.22), ("is", 37.22, 37.38), ("my", 37.38, 37.56), ("birthday.", 37.56, 38.04), ("Huh.", 38.1, 38.55)),
    line(W, ("Very", 38.75, 39.2), ("good,", 39.2, 39.56), ("sir.", 39.56, 39.88)),
    line(N, ("Oh,", 39.92, 40.1), ("that", 40.1, 40.3), ("is", 40.3, 40.5)),
]

# ============================================================ cuts (all hard) and food swaps, each on a cut
C_SOUP, C_GLASS, C_CHAIR = 8.25, 16.6, 29.2
C_WHY2, C_TOP, C_BDAY, C_VERY, C_END, C_BURY = 21.8, 35.15, 37.05, 38.65, 39.9, 40.5
T_OPEN = 31.2                                        # the grating into his mouth starts
AX, AZ = 0.5, -0.45                                  # the spot under the grater
HAT = False                                          # a birthday hat on "this is my birthday"
CWX, CWZ = 2.72, CZ - .1                             # the waiter's chair, at the customer's left
CWX2 = CWX + 1.1                                     # ... a bit further out for the shot from above, so the grater leaves his face free
TURN = .7                                            # he and the chair face the camera a bit while he answers
GM = [-.05, 6.2, CWZ - .55]                         # under the grater, over his mouth
MOUTH = [0, 5.38, CZ - .62]
Y = TH + 0.02


def plate(x, z, show):                               # spaghetti with sauce and meatballs
    P([2.1, 0.08, 2.1], [x, Y + 0.04, z], "#FFFFFF", shape="cylinder", show=show); P([1.5, 0.06, 1.5], [x, Y + 0.11, z], "#E9E6E0", shape="cylinder", show=show)
    m = [mound(x, Y + 0.1, z, [(0, .8, .42)], show, n=420, size=[.06, .06, .5], color="#F3DC9A", core="#DDBB6C")]
    if show[0] < 1:
        P([0.9, 0.32, 0.9], [x, Y + 0.5, z], "#C2331F", shape="sphere", show=show)
        for dx, dz in ((-.2, .16), (.22, .1), (0, -.22)):
            P([0.36, 0.36, 0.36], [x + dx, Y + 0.72, z + dz], "#6E3A22", shape="sphere", show=show)
    return m


def soup(x, z, show):
    P([1.3, 0.1, 1.3], [x, Y + 0.05, z], "#FFFFFF", shape="cylinder", show=show)
    for d, y, h in ((1.35, .2, .2), (1.65, .36, .16), (1.85, .5, .14)):
        P([d, h, d], [x, Y + y, z], "#F7F5F0", shape="cylinder", show=show)
    P([1.62, 0.03, 1.62], [x, Y + 0.585, z], "#D8431F", shape="cylinder", show=show)
    for a in range(5):                               # herbs
        P([0.12, 0.02, 0.07], [x + .5 * math.cos(a * 1.3), Y + 0.63, z + .5 * math.sin(a * 1.3)], "#3F7A33", rotY=a, show=show, noShadow=True)
    P([0.1, 0.06, 1.3], [x - .72, Y + .72, z + .55], "#C9CDD3", rotX=.35, rotY=-.5, show=show)


def glass(x, z, show):
    P([0.8, 0.08, 0.8], [x, Y + .04, z], "#E3EEF2", shape="cylinder", show=show, alpha=.6)
    P([0.78, .66, 0.78], [x, Y + .5, z], "#1C86DC", shape="cylinder", show=show, alpha=.85)
    P([0.92, 1.0, 0.92], [x, Y + .62, z], "#D6EEF8", shape="cylinder", show=show, alpha=.3)


def mound(x, y, z, keys, show, **kw):
    return {"pos": [x, y, z], "keys": [{"t": t, "r": r, "h": h} for t, r, h in keys], "show": show, **kw}


M = []
# The heaps only change size on a cut. Pasta: under the grater, then pushed aside with its heap
A, B, C, D = [-1, C_SOUP], [C_SOUP, C_GLASS], [C_GLASS, C_CHAIR], [C_CHAIR, 99]
heap = lambda x, y, z, r, h, show, **kw: M.append(mound(x, y, z, [(0, r, h)], show, **kw))
THIN = dict(n=300, size=[.045, .045, .26])
M += plate(AX, AZ, A); heap(AX, Y + .12, AZ, .88, .65, [6.95, C_SOUP], n=1100)
for s, x, z in ((B, -2.0, -.2), (C, -2.3, -.5), (D, -2.3, -.5)):
    M += plate(x, z, s); heap(x, Y + .12, z, 1.0, 1.7, s, n=800)
# soup
soup(AX, AZ, B); heap(AX, Y + .55, AZ, .6, .35, [13.6, 15.2], n=500); heap(AX, Y + .55, AZ, .92, .95, [15.2, C_GLASS], n=800)
for s in (C, D):
    soup(-1.25, .78, s); heap(-1.25, Y + .55, .78, .95, 1.25, s, n=600)
# water
glass(AX, AZ, C); heap(AX, Y + .8, AZ, .36, .3, [C_WHY2, 23.65], **THIN)
heap(AX, Y + .8, AZ, .44, .8, [23.65, C_CHAIR], **THIN); heap(AX, Y, AZ, .85, .16, [23.65, C_CHAIR], n=300)
glass(.35, 1.0, D); heap(.35, Y + .8, 1.0, .42, .95, D, **THIN); heap(.35, Y, .95, .8, .16, D, n=250)

# grated cheese: particles born under the blade of the grater, falling onto the food / into his mouth
def grated(t0, t1, at, to, show, rate=300, **kw):
    return {"start": t0, "end": t1, "rate": rate, "box": [*at, .95, .04, .4], "v": [0, -.4, 0], "vj": [.2, .3, .2], "g": 8, "to": to, "surfaces": [[-5, 5, -6, 4, to[1]]], "size": [.055, .055, .3],
            "shadow": True, "show": show, **kw}


WX, WZ = 2.95, 0.0                                   # where the waiter stands to grate
GZ = WZ - .56                                        # the blade, in the three rounds at the table
S = [grated(6.95 - .6, C_SOUP, [.2, 4.54, GZ], [AX, TH + .6, AZ, 1.0, .9], [6.95, C_SOUP]), grated(13.6 - .5, C_GLASS, [.2, 4.54, GZ], [AX, TH + .8, AZ, .9, .8], [13.6, C_GLASS]),
     grated(C_WHY2 - .5, 25.5, [.25, 4.64, GZ], [AX, TH + 1.2, AZ, .5, .45], [C_WHY2, 25.5], 240)]
# up on the chair: into his open mouth
S.append(grated(T_OPEN, C_TOP, GM, [*MOUTH, .3, .22], [T_OPEN, C_TOP], 300, lens=.9))
S.append(grated(C_TOP - .8, C_VERY, [GM[0] + 1.1, GM[1], GM[2]], [*MOUTH, .28, .2], [C_TOP, C_VERY], 170, lens=.9))
for x, z, r, h in ((.0, CZ + 1.15, 1.0, .35), (-.2, .2, 1.4, .3)):              # what missed, from the second shot on
    heap(x, TH - .02, z, r, h, [C_TOP, C_BURY], n=500)
# "Oh, that is-": the next cut finds him under all of it
heap(0, 1.4, CZ + 1.1, 2.9, 3.75, [C_BURY, 99], n=2600, size=[.085, .085, .6], lump=.07)
heap(-.7, TH - .02, .1, 2.6, .6, [C_BURY, 99], n=1700)
M.append({"pos": [0, 5.17, 0], "keys": [{"t": 0, "r": .6, "h": .26}], "show": [C_BURY, 99], "n": 170, "attach": {"char": N, "joint": "neck"}})
S.append(grated(C_BURY - .8, 42, [GM[0], GM[1] + .52, GM[2]], [0, 5.95, CZ + .1, .8, .6], [C_BURY, 99], 320))

GR = [(6.95, C_SOUP), (13.6, C_GLASS), (C_WHY2, 25.5)]   # grating rounds: he steps in and out on the cuts
# grater (right fist) and wedge (left fist), kept level
HELD, ON = [0, -.1, .1], [-.42, -.42, .3]               # the wedge: in his fist / rubbing on the grater
RUB = [(-1, HELD)] + [x for a, b in GR for x in ((a, ON), (b, HELD))] + [(T_OPEN, [-.42, .08, .3]), (C_VERY, HELD), (C_END, [-.42, .08, .3])]
for name, joint, at, pitch, sc in (("cheese_grater", "rsh", [(-1, [0, .05, .05])], .1, .9), ("cheese_wedge", "lsh", RUB, .1, .72)):
    P([1, 1, 1], [0, -20, 0], model=f"/assets/props/{name}.glb", scale=sc, show=[-1, 99], id=name, carry={"char": W, "joint": joint, "grip": [0, -1.6, 0], "phases": [{"from": t, "upright": True, "at": a, "pitch": pitch} for t, a in at]})
# the waiter's chair, at the customer's left
ch = lambda size, pos, c: P(size, pos, c, parent="stand", show=[C_CHAIR, 99])
P([2.0, .4, 1.9], [CWX, SEAT - .2, CWZ], "#8E2F3C", id="stand", rotY=-PI / 2 + TURN, show=[C_CHAIR, 99],
  keys=[{"t": t, "pos": [x, SEAT - .2, CWZ], "rotY": -PI / 2 + (TURN if t in (0, C_VERY) else 0), "ease": "step"} for t, x in ((0, CWX), (T_OPEN, CWX), (C_TOP, CWX2), (C_VERY, CWX), (C_END, CWX))])
ch([2.0, 3.0, .34], [0, 1.75, -.92], "#6B432A"); ch([1.56, 2.3, .46], [0, 1.75, -.9], "#8E2F3C")
for sx in (-1, 1):
    for sz in (-1, 1):
        ch([.2, SEAT - .4, .2], [sx * .85, -(SEAT - .4) / 2 - .2, sz * .8], "#54331F")

Q = [p for p in PROPS if "model" not in p]
over = lambda a, b: max(a.get("show", [-9, 999])[0], b.get("show", [-9, 999])[0]) < min(a.get("show", [-9, 999])[1], b.get("show", [-9, 999])[1])   # on screen together
bad = [r for r in zfight_check(Q) if over(Q[r[0]], Q[r[1]])]
print(f"[z-fight] {len(bad)} pairs, {len(PROPS)} props", *[(Q[a]["size"], Q[a]["pos"], Q[b]["size"], Q[b]["pos"], g) for a, b, g, *_ in bad[:30]], sep="\n")

# ============================================================ characters
SK = "#CC8E69"
WY = -PI / 2 + .02                                   # the waiter faces the plate
chars = {
    N: {**cast.noob([{"file": "/assets/accessories/party_hat.glb", "joint": "neck", "top": 6.62, "offset": [0, 0, 0], "show": [C_BDAY, 99]}] if HAT else []),
        "position": [0, YSEAT, CZ], "rotationY": 0, "faceY": .12},
    W: {"position": [3.85, 0, -.7], "rotationY": -PI / 2 + .5, "scale": 1.12, "outfit": "waiter", "face": "waiter", "talkFace": "/assets/faces/waiter_talk.png",
        "accessories": [{"preset": "shortHair", "color": "#5A3A26"}], "colors": {"head": SK, "arms": SK, "skin": SK, "torso": "#1E1E24", "legs": "#17171C"}, "autoWalk": False},
}
step = lambda c, t, pos, yaw: {"char": c, "t": t, "pos": pos, "yaw": yaw, "ease": "step", "faceDir": False}
turn = lambda c, t, yaw, pos: {"char": c, "t": t, "pos": pos, "yaw": yaw, "faceDir": False, "ease": "quad"}
HOME = [WX, 0, WZ]
IDLE, IYAW = [3.85, 0, -.7], -PI / 2 + .5             # between rounds he stands back from the table, half turned to the camera
moves = []
for a, b in GR:
    moves += [step(W, a, HOME, WY), step(W, b, [IDLE[0] + (.75 if b >= C_GLASS else 0), 0, IDLE[2]], IYAW)]
moves += [step(W, C_CHAIR, [CWX, SEAT, CWZ], -PI / 2 + TURN)] + [step(W, t, [x, SEAT, CWZ], -PI / 2 + r) for t, x, r in ((T_OPEN, CWX, 0), (C_TOP, CWX2, 0), (C_VERY, CWX, TURN), (C_END, CWX, 0))]

ACT = []
act = lambda c, anim, s, e, fade=.2, **kw: ACT.append({"char": c, "anim": anim, "start": s - (0 if fade else .005), "end": e, "fade": fade, **kw})
face = lambda c, f, s, e: ACT.append({"char": c, "face": f, "start": s, "end": e})
# waiter: tools held ready, grating in three rounds
act(W, "present", -1, C_CHAIR, 0, look=-.2)                                       # tools held low, looking at the customer (his right)
act(W, "nod", 5.8, 6.4)
for (a, b), t0, r, P1 in zip(GR, (6.95, 13.6, C_WHY2), (3.4, 3.0, 3.2), (2.02, 2.02, 2.12)):
    act(W, "grate", a, b, 0, still=True, armP=P1, down=0, look=.4)
    act(W, "grate", t0, b, .2, fadeOut=0, armP=P1, rate=r, look=.55)
act(W, "present", C_CHAIR, T_OPEN, 0, look=.2, down=.08)                         # up on the chair
act(W, "grate", T_OPEN, C_VERY, 0, armP=1.75, over=.12, down=.3, rate=3.4); act(W, "present", C_VERY, C_END, 0, look=.2, down=.08); act(W, "grate", C_END, C_BURY, 0, armP=1.75, over=.12, down=.3, rate=3.4)
act(W, "grate", C_BURY, 99, 0, armP=2.05, over=.12, down=.3, rate=3.4)                       # grating over his mouth
face(W, "waiter_flat", 7.1, C_SOUP); face(W, "waiter_flat", 14, C_GLASS); face(W, "waiter_flat", 19.5, 20.5); face(W, "waiter_flat", 31.15, 38.7); face(W, "waiter_flat", 39.95, 99)

# customer
act(N, "dine", -1, 99, 0)
act(N, "dine", 0.1, 3.6, .15, look=.75, down=-.14, tilt=.05)                      # looks up at the waiter
act(N, "dine", 3.55, 5.75, .15, look=.5, down=-.1, tilt=.16, point="r", pP=1.6, pR=.05)
act(N, "dine", 5.75, C_SOUP, .2, look=.3, down=.3)
act(N, "dine", C_SOUP, 10.2, .1, look=.8, down=-.12, tilt=.08)
act(N, "dine", 10.2, 12.0, .2, look=.35, down=.05, point="l", pP=1.35, pR=-.35)
act(N, "dine", 13.4, C_GLASS, .2, look=.12, down=.22, bounce=True)
act(N, "dine", C_GLASS, C_WHY2, .1, look=.45, down=-.1, tilt=.1)
act(N, "dine", C_WHY2, 23.65, .1, look=.45, down=-.08, bounce=True)
act(N, "dine", 23.65, 25.5, .15, fadeOut=0, look=.75, down=-.1, tilt=.06)
act(N, "dine", 25.45, 27.2, .02, look=.3, down=-.08, tilt=-.1, point="l", pP=1.5, pR=-.1)
act(N, "dine", 27.1, C_CHAIR, .15, look=.35, down=-.1, mouth="r")
UP = dict(look=0, down=-1.15, back=.35)              # head right back, mouth to the ceiling
act(N, "dine", C_CHAIR, C_END, 0, **{"in": .01}, **UP)
act(N, "dine", C_END, 99, 0, **{"in": .01}, look=0, down=-.1)
face(N, "happy", 0, 2.45); face(N, "smug", 5.75, 7.1); face(N, "shocked", 7.1, 7.7); face(N, "joy", 7.7, C_SOUP)
face(N, "joy", 12.0, 14.05); face(N, "laugh", 14.05, 15.45); face(N, "joy", 15.45, C_GLASS)
face(N, "smug_scared", C_GLASS, C_WHY2); face(N, "laugh", C_WHY2, 23.6)      # cheese in his water?!
face(N, "joy_open", C_CHAIR, C_END); face(N, "shocked", C_BURY, 99)

# ============================================================ shots: hard cuts, placed cameras, handheld
shots = []


def shot(t, focus, pos, target, fov, end=None, **kw):
    shots.append({"start": t, "type": "medium", "focus": focus, "pos": pos, "target": target, "fov": fov, "move": "static", "in": "cut", "follow": False, "require": [N, W], **kw})
    if end:
        shots[-1].update(end)


WHEAD = [WX, 5.15, WZ]; NHEAD = [0, 5.35, CZ]
shot(0.0, W, [-1.6, 5.3, 10.6], [1.85, 4.75, -1.4], 49)                                # two-shot: the offer
shot(1.24, W, [-.7, 4.7, 2.6], [3.4, 5.0, -.7], 46)                               # waiter
shot(2.42, N, [1.5, 5.2, 2.6], [.05, 4.95, CZ], 44)                                # "Why, yes."
shot(3.58, N, [.5, 5.1, .9], [0, 5.1, CZ], 46, {"endFov": 38})                     # "a heart attack amount"
shot(5.75, W, [-.2, 3.9, 2.6], [3.6, 4.9, -.7], 50)                               # "Right away, sir."
shot(6.95, W, [-.9, 5.6, 3.2], [.6, 4.1, -.6], 46)                                 # the heap grows
shot(C_SOUP, N, [-.3, 4.9, 4.6], [.15, 4.6, CZ], 50)                               # noob behind the heap
shot(10.15, N, [-1.5, 5.4, 2.2], [.3, 4.6, -1.7], 48)                              # points at the soup
shot(11.12, None, [.4, 6.6, 2.0], [.45, 3.5, -.5], 40)                             # the soup
shot(11.98, W, [-.4, 4.9, 3.0], [3.5, 5.0, -.7], 44)                              # "Why, of course, sir."
shot(13.6, N, [-1.5, 5.5, 5.4], [.95, 4.75, -1.4], 52)                                # cheese into the soup
shot(15.2, N, [-.4, 5.0, 1.6], [.1, 4.8, CZ], 48)
shot(C_GLASS, W, [.4, 4.1, 2.6], [4.35, 5.0, -.7], 46)                            # "Would you also like some"
shot(17.85, N, [.1, 4.95, 3.0], [.25, 4.7, CZ], 46)                                # "in your water, sir?": his face over the glass
shot(19.5, N, [.5, 5.2, 1.6], [0, 5.15, CZ], 40, {"endFov": 31, "moveEase": "linear"})  # smug eyes, scared mouth: "Why..."
shot(C_WHY2, N, [-.6, 5.5, 2.0], [.2, 5.0, CZ], 48)                                # "that sounds delightful"
shot(23.65, N, [-1.3, 5.9, 4.4], [.5, 4.55, -1.4], 52)                             # grating into the glass
shot(25.5, N, [-.9, 5.0, 1.6], [.1, 4.95, CZ], 48)                                 # "could you just pipe it"
shot(27.15, N, [.1, 5.15, .9], [-.15, 5.0, CZ], 50, {"endFov": 42})                  # "straight into my mouth?"
shot(C_CHAIR, W, [3.9, 7.6, 6.2], [1.35, 5.1, CZ], 60)                             # up on the chair: "Without hesitation, sir."
shot(T_OPEN, N, [-3.5, 8.3, 1.3], [.55, 6.2, CZ], 56)                         # grating into his mouth
shot(33.1, N, [-1.7, 6.6, -.9], [.1, 5.75, CZ - .5], 52)                           # close: it goes in
shot(C_TOP, N, [-.1, 10.4, CZ + .1], [.05, 5.4, CZ - .35], 44)                     # from above: "it's raining cheese"
shot(C_BDAY, N, [-1.1, 8.3, CZ + .9], [.1, 5.4, CZ - .5], 44)
shot(C_VERY, W, [-.6, 7.2, .9], [2.5, 7.3, CWZ], 50)                             # "Very good, sir."
shot(C_END, N, [-.4, 5.3, .7], [0, 5.1, CZ], 50)                                   # "Oh, that is-"
shot(C_BURY, N, [-.9, 6.2, 6.6], [.6, 5.7, CZ], 56)                                # under all of it
for s in shots:
    if s["focus"] is None:
        s["focus"] = [AX, TH, AZ]

script = {
    "fps": 60, "duration": DUR, "title": "When the waiter offers cheese on top", "captions": True, "captionStyle": "gneef",
    "transitions": False, "autoFrame": False, "handheld": 1.3, "ease": "quad", "propSpecular": .05,
    "mainCharacter": N, "lighting": "skit",
    "characters": chars, "moves": moves, "actions": ACT, "shots": shots, "shreds": S, "mounds": M,
    "shakes": [],
    "lightingOverrides": {"ambient": .5, "ambientSky": "#DCC8AC", "ambientGround": "#7A604A", "key": 1.15, "keyColor": "#FFB478", "keyDir": [-.35, -.8, -.75],
                          "fill": .3, "fillColor": "#FFDDB8", "rim": .15, "rimColor": "#FFC890", "shadowDarkness": .3, "exposure": .92, "vignette": 1.6,
                          "bloom": {"threshold": .85, "weight": .25}, "glow": .45,
                          "grade": {"globalSaturation": -10, "shadowsHue": 25, "shadowsDensity": 10, "highlightsHue": 30, "highlightsDensity": 14}},
    "lights": LIGHTS, "props": PROPS,
}
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), indent=1)
build = os.path.join(HERE, "build"); os.makedirs(build, exist_ok=True)
json.dump({"duration": DUR, "lines": LINES}, open(os.path.join(build, "timeline.json"), "w"), indent=1)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(HERE, "audio", "skit.mp3"), "-af", "apad", "-t", str(DUR), "-ar", "48000", os.path.join(build, "voice.wav")], check=True)
print("shots:", len(shots), "| ends", DUR)
sys.exit(1 if bad else 0)
