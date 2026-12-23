"""When the waiter offers cheese on top: a posh noob keeps saying yes. The user's own audio (audio/skit.mp3), word for word.

Run: python3 shorts/cheese-please/build_script.py   then   scripts/render-parallel.sh shorts/cheese-please
Hard cuts only (no transitions), handheld camera all the way. Beats: pasta -> soup -> water -> straight into the mouth -> raining cheese.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from sets.restaurant import restaurant, LIGHTS, TH, YSEAT, CZ, TX0, TX1, TZ0, TZ1  # noqa: E402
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
C_SOUP, C_GLASS, C_PIPE, C_RAIN = 8.25, 16.6, 29.2, 35.15
C_WHY2, C_HAT, C_VERY, C_END, T_DUMP = 21.8, 37.05, 38.65, 39.9, 40.38
AX, AZ = 0.5, -0.45                                  # the spot under the grater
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
# pasta: under the grater, then pushed aside with its heap
A, B, C, D, E = [-1, C_SOUP], [C_SOUP, C_GLASS], [C_GLASS, C_PIPE], [C_PIPE, 99], None
M += plate(AX, AZ, A); M.append(mound(AX, Y + .12, AZ, [(6.0, .5, .3), (7.0, .85, .9), (8.25, .98, 1.25)], [6.9, C_SOUP], n=1300))
for s, x, z in ((B, -2.0, -.2), (C, -2.3, -.5), (D, -2.3, -.5)):
    M += plate(x, z, s); M.append(mound(x, Y + .12, z, [(0, 1.0, 1.7)], s, n=800))
# soup
soup(AX, AZ, B); M.append(mound(AX, Y + .55, AZ, [(13.3, .3, .02), (14.8, .8, .5), (16.6, .92, .95)], [13.2, C_GLASS], n=800))
for s in (C, D):
    soup(-1.25, .78, s); M.append(mound(-1.25, Y + .55, .78, [(0, .95, 1.25)], s, n=600))
# water
glass(AX, AZ, C); M.append(mound(AX, Y + .8, AZ, [(22.4, .3, .02), (24.0, .37, .35), (26.5, .44, .8)], [22.5, C_PIPE], n=300, size=[.045, .045, .26]))
M.append(mound(AX, Y, AZ, [(24.6, .5, .02), (28, .85, .16)], [24.6, C_PIPE], n=300))
glass(.35, 1.0, D); M.append(mound(.35, Y + .8, 1.0, [(0, .42, .95)], D, n=300, size=[.045, .045, .26])); M.append(mound(.35, Y, .95, [(0, .8, .16)], D, n=250))

# grated cheese falling from the grater
fall = lambda s, e, r, y, hy=4.1: {"start": s, "end": e, "rate": r, "box": [AX, hy, AZ, .9, .1, .4], "v": [0, -1.5, 0], "vj": [.35, .5, .35], "surfaces": [[-4, 4, -4, 4, y]], "size": [.05, .05, .34], "shadow": True, "show": [s, e]}
S = [fall(6.7, C_SOUP, 260, TH + .7), fall(13.3, C_GLASS, 240, TH + .9), fall(22.3, 25.5, 200, TH + .9, 4.55)]
# the jet from the pipe into his mouth
NZ = [1.75, 4.42, -.75]                             # nozzle mouth
MOUTH = [.42, 4.93, CZ + .78]
jd = [MOUTH[i] - NZ[i] for i in range(3)]; JL = .16
S.append({"start": 31.2, "end": C_RAIN, "rate": 2600, "box": [NZ[0], NZ[1], NZ[2], .1, .55, .55], "v": [jd[0] / JL, jd[1] / JL + .8, jd[2] / JL], "vj": [.8, 1.2, 1.2], "g": 10, "life": JL, "size": [.06, .06, .36], "show": [31.25, C_RAIN]})
S.append({"start": 31.3, "end": C_RAIN, "rate": 260, "box": [*MOUTH, .3, .3, .2], "v": [.6, 1.6, 2.2], "vj": [2.2, 1.4, 1.2], "surfaces": [[TX0, TX1, TZ0, TZ1, TH]], "stay": True, "show": [31.25, C_RAIN]})   # spills off his face
# raining cheese (already falling when the shot starts), and what has settled
floors = [[TX0, TX1, TZ0, TZ1, TH], [-14, 14, -11, 13, .1]]
S.append({"start": C_RAIN - 2, "end": 42, "rate": 700, "box": [0, 12.5, 0, 17, 1, 15], "v": [0, -5, 0], "vj": [.4, 1.5, .4], "g": 5, "surfaces": floors, "stay": True, "size": [.075, .075, .5], "lens": 3.6, "show": [C_RAIN, 99]})
S.append({"start": C_HAT, "end": 39.5, "rate": 90, "box": [0, 8.6, -1.2, 7, .6, 4], "v": [0, -1.2, 0], "vj": [.8, .5, .8], "g": 2.2, "surfaces": floors, "stay": True, "size": [.17, .02, .12],
          "colors": ["#E8364F", "#35A7E8", "#54C45E", "#B45CE0", "#FFFFFF"], "show": [C_HAT, 99]})
R0 = [C_RAIN, 99]
for x, z, r, h in ((-6, -5, 4, 1.4), (6.5, -4.5, 3.6, 1.7), (-7, 4, 3.4, 1.2), (5.5, 2.6, 2.4, .9), (-2.6, -6.5, 3.5, 1.5), (3, -7.5, 3.4, 1.7), (9, 1, 3, 1.3)):
    M.append(mound(x, 0, z, [(C_RAIN, r * .8, h * .6), (41, r, h * 1.3)], R0, n=500, size=[.08, .08, .55]))
M.append(mound(-.7, TH - .02, .1, [(C_RAIN, 2.3, .28), (40, 2.6, .5)], R0, n=1700))
HEAD = lambda who, h: {"pos": [0, 5.17, 0], "keys": [{"t": C_RAIN, "r": .56, "h": h * .6}, {"t": 40, "r": .62, "h": h}], "show": R0, "n": 160, "attach": {"char": who, "joint": "neck"}}
M.append(HEAD(W, .55))
nh = HEAD(N, .3); nh["show"] = [C_RAIN, C_HAT]; M.append(nh)
for sx in (-1, 1):                                   # on the waiter's shoulders
    M.append({"pos": [1.5 * sx, 3.98, 0], "keys": [{"t": 0, "r": .48, "h": .28}], "show": R0, "n": 90, "attach": {"char": W, "joint": "root"}})
# the last helping: a whole load lands on him mid-sentence
S.append({"start": T_DUMP - .25, "end": T_DUMP + .45, "rate": 3600, "box": [0, 9.6, CZ + .5, 3.6, 1.4, 2.6], "v": [0, -14, 0], "vj": [.6, 2, .6], "g": 30, "surfaces": [[-4, 4, -6, 4, TH + .6]], "size": [.09, .09, .6], "lens": 3.4, "show": [T_DUMP - .25, 99]})
M.append(mound(0, 1.4, CZ + .5, [(T_DUMP, 1.6, .3), (T_DUMP + .16, 2.3, 3.4), (T_DUMP + .34, 2.9, 5.0), (T_DUMP + .5, 3.1, 4.75)], [T_DUMP + .02, 99], n=2600, size=[.085, .085, .6], lump=.07))
P([1, 1, 1], [0, 9.5, CZ + .5], model="/assets/accessories/party_hat.glb", scale=1.05, show=[T_DUMP + .3, 99], id="hat_top",
  keys=[{"t": T_DUMP + .3, "pos": [0, 9.5, CZ + .6]}, {"t": T_DUMP + .62, "pos": [.1, 6.0, CZ + .6], "rotZ": -.18, "ease": "in"}, {"t": T_DUMP + .74, "pos": [.1, 6.25, CZ + .6], "rotZ": -.1, "ease": "out"}, {"t": T_DUMP + .86, "pos": [.12, 6.0, CZ + .6], "rotZ": -.24, "ease": "in"}])

# grater (right fist) and wedge (left fist), kept level; the pipe
TOOLS = [[-1, C_PIPE]]
for name, joint, at, pitch, sc in (("cheese_grater", "rsh", [0, .05, .05], .1, .9), ("cheese_wedge", "lsh", [0, -.1, .1], .1, .72)):
    P([1, 1, 1], [0, -20, 0], model=f"/assets/props/{name}.glb", scale=sc, show=[-1, C_PIPE], carry={"char": W, "joint": joint, "grip": [0, -1.6, 0], "phases": [{"from": -1, "upright": True, "at": at, "pitch": pitch}]})
AIM = math.atan2(MOUTH[2] - NZ[2], NZ[0] - MOUTH[0])  # turn of the pipe about y so its mouth (-x) looks at his mouth
P([1, 1, 1], NZ, model="/assets/props/cheese_pipe.glb", rotY=AIM, rotZ=-math.asin(jd[1] / math.dist(NZ, MOUTH)), show=[C_PIPE, C_RAIN])
# the giant wheel of cheese it is plugged into
P([3.8, 2.0, 3.8], [6.6, 1.2, 3.0], "#E8A425", shape="cylinder", show=[C_PIPE, C_RAIN]); P([3.95, .5, 3.95], [6.6, 1.2, 3.0], "#C8391F", shape="cylinder", show=[C_PIPE, C_RAIN])

Q = [p for p in PROPS if "model" not in p]
over = lambda a, b: max(a.get("show", [-9, 999])[0], b.get("show", [-9, 999])[0]) < min(a.get("show", [-9, 999])[1], b.get("show", [-9, 999])[1])   # on screen together
bad = [r for r in zfight_check(Q) if over(Q[r[0]], Q[r[1]])]
print(f"[z-fight] {len(bad)} pairs, {len(PROPS)} props", *[(Q[a]["size"], Q[a]["pos"], Q[b]["size"], Q[b]["pos"], g) for a, b, g, *_ in bad[:30]], sep="\n")

# ============================================================ characters
SK = "#CC8E69"
WX, WZ = 2.95, -.55
WY = -PI / 2 + .02                                   # the waiter faces the plate
chars = {
    N: {**cast.noob([{"file": "/assets/accessories/party_hat.glb", "joint": "neck", "top": 6.62, "offset": [0, 0, 0], "show": [C_HAT, T_DUMP + .3]}]),
        "position": [0, YSEAT, CZ], "rotationY": 0, "faceY": .12},
    W: {"position": [3.85, 0, -.7], "rotationY": -PI / 2 + .5, "scale": 1.12, "outfit": "waiter", "face": "waiter", "talkFace": "/assets/faces/waiter_talk.png",
        "accessories": [{"preset": "shortHair", "color": "#5A3A26"}], "colors": {"head": SK, "arms": SK, "skin": SK, "torso": "#1E1E24", "legs": "#17171C"}, "autoWalk": False},
}
PX, PZ = 3.75, -1.4                                  # with the pipe
PYAW = -.74                                          # behind the pipe, across it from the camera
step = lambda c, t, pos, yaw: {"char": c, "t": t, "pos": pos, "yaw": yaw, "ease": "step", "faceDir": False}
turn = lambda c, t, yaw, pos: {"char": c, "t": t, "pos": pos, "yaw": yaw, "faceDir": False, "ease": "quad"}
HOME = [WX, 0, WZ]
IDLE, IYAW = [3.85, 0, -.7], -PI / 2 + .5             # between rounds he stands back from the table, half turned to the camera
GR = [(6.95, C_SOUP), (13.6, C_GLASS), (C_WHY2, 25.5)]   # grating rounds: he steps in and out on the cuts
moves = []
for a, b in GR:
    moves += [step(W, a, HOME, WY), step(W, b, [IDLE[0] + (.75 if b >= C_GLASS else 0), 0, IDLE[2]], IYAW)]
moves += [step(W, C_PIPE, [PX, 0, PZ], PYAW), step(W, C_RAIN, [3.3, 0, -1.6], -.45)]

ACT = []
act = lambda c, anim, s, e, fade=.2, **kw: ACT.append({"char": c, "anim": anim, "start": s, "end": e, "fade": fade, **kw})
face = lambda c, f, s, e: ACT.append({"char": c, "face": f, "start": s, "end": e})
# waiter: tools held ready, grating in three rounds
act(W, "present", -1, C_PIPE, 0, look=-.2)                                       # tools held low, looking at the customer (his right)
act(W, "nod", 5.8, 6.4)
for (a, b), t0, r, P1 in zip(GR, (6.95, 13.6, 22.2), (3.4, 3.0, 3.2), (1.6, 1.6, 1.88)):
    act(W, "grate", a, b, 0, still=True, armP=P1, down=0, look=.4)
    act(W, "grate", t0, b, .2, fadeOut=0, armP=P1, rate=r, look=.55)
act(W, "hose", C_PIPE, 31.2, 0, power=0, look=-.1); act(W, "hose", 31.2, C_RAIN, .1, power=1)
act(W, "nod", 38.75, 39.6, .15)
face(W, "waiter_flat", 7.1, C_SOUP); face(W, "waiter_flat", 14, C_GLASS); face(W, "waiter_flat", 19.5, 20.5); face(W, "waiter_flat", 31.15, 38.7); face(W, "waiter_flat", 39.95, 99)

# customer
act(N, "dine", -1, 99, 0)
act(N, "dine", 0.1, 3.6, .15, look=.75, down=-.14, tilt=.05)                      # looks up at the waiter
act(N, "dine", 3.55, 5.75, .15, look=.5, down=-.1, tilt=.16, point="r", pP=1.6, pR=.05)
act(N, "dine", 5.75, C_SOUP, .2, look=.3, down=.3)
act(N, "dine", C_SOUP, 10.2, .1, look=.8, down=-.12, tilt=.08)
act(N, "dine", 10.2, 12.0, .2, look=.35, down=.05, point="l", pP=1.35, pR=-.35)
act(N, "dine", 13.4, C_GLASS, .2, look=.12, down=.22, bounce=True)
act(N, "dine", C_GLASS, 19.6, .1, look=.8, down=-.12)
act(N, "dine", 19.6, C_WHY2, .15, look=.1, down=-.2, tilt=.28)                    # thinks about it
act(N, "dine", C_WHY2, 23.65, .1, look=.45, down=-.08, bounce=True)
act(N, "dine", 23.65, 25.5, .15, fadeOut=0, look=.75, down=-.1, tilt=.06)
act(N, "dine", 25.45, 27.2, .02, look=.3, down=-.08, tilt=-.1, point="l", pP=1.5, pR=-.1)
act(N, "dine", 27.1, C_PIPE, .15, look=.35, down=-.1, mouth="r")
act(N, "dine", C_PIPE, 31.2, .1, look=.45, down=-.12); act(N, "dine", 31.2, C_RAIN, .1, look=.42, down=-.12, bounce=True)
act(N, "dine", C_RAIN, C_VERY, .1, down=-.3, up=True, bounce=True)
act(N, "dine", C_VERY, 99, .1, look=.1, down=-.15, up=True)
face(N, "happy", 0, 2.45); face(N, "smug", 5.75, 7.1); face(N, "shocked", 7.1, 7.7); face(N, "joy", 7.7, C_SOUP)
face(N, "joy", 12.0, 14.05); face(N, "laugh", 14.05, 15.45); face(N, "joy", 15.45, C_GLASS)
face(N, "happy", C_GLASS, 19.6); face(N, "flat", 19.6, 20.45); face(N, "flat", 21.15, C_WHY2); face(N, "laugh", C_WHY2, 23.6)
face(N, "happy", C_PIPE, 31.2); face(N, "laugh", 31.2, C_RAIN); face(N, "laugh", C_RAIN, C_HAT); face(N, "laugh", C_HAT, 38.6); face(N, "joy", 38.6, 39.9)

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
shot(17.85, None, [-.1, 5.0, 3.0], [.7, 4.05, -.5], 38)                            # "in your water, sir?"
shot(19.5, N, [0, 5.2, 1.6], [0, 5.15, CZ], 42, {"endFov": 31, "moveEase": "linear"})   # thinks... "Why..."
shot(C_WHY2, N, [-.6, 5.5, 2.0], [.2, 5.0, CZ], 48)                                # "that sounds delightful"
shot(23.65, N, [-1.3, 5.9, 4.4], [.5, 4.55, -1.4], 52)                             # grating into the glass
shot(25.5, N, [-.9, 5.0, 1.6], [.1, 4.95, CZ], 48)                                 # "could you just pipe it"
shot(27.15, N, [.1, 5.15, .9], [-.15, 5.0, CZ], 50, {"endFov": 42})                  # "straight into my mouth?"
shot(C_PIPE, W, [.9, 6.0, 5.0], [2.9, 4.75, -1.2], 54)                               # the pipe
shot(31.2, N, [.9, 5.4, 8.4], [1.9, 4.7, -1.5], 56)                               # full blast
shot(33.1, N, [-.3, 5.0, 1.2], [.35, 5.0, CZ], 50)                                 # mouth full
shot(C_RAIN, N, [.4, 5.0, 11.0], [.6, 5.0, -1.5], 56)                              # raining cheese
shot(C_HAT, N, [.3, 5.0, 2.6], [0, 5.25, CZ], 50)                                  # birthday hat
shot(C_VERY, W, [1.9, 4.7, 3.4], [3.3, 5.0, -1.6], 44)                             # "Very good, sir."
shot(C_END, N, [.2, 5.0, 5.2], [.2, 5.0, CZ], 52)                                  # "Oh, that is-"
for s in shots:
    if s["focus"] is None:
        s["focus"] = [AX, TH, AZ]

script = {
    "fps": 60, "duration": DUR, "title": "When the waiter offers cheese on top", "captions": True, "captionStyle": "gneef",
    "transitions": False, "autoFrame": False, "handheld": 1.3, "ease": "quad", "propSpecular": .05,
    "mainCharacter": N, "lighting": "skit",
    "characters": chars, "moves": moves, "actions": ACT, "shots": shots, "shreds": S, "mounds": M,
    "shakes": [{"t": round(31.2 + .2 * i, 2), "amp": .008, "len": .3} for i in range(19)] + [{"t": T_DUMP + .02, "amp": .05, "len": .6}],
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
