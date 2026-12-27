"""Mom and dad backstory, part 1: two people, one sofa, one TV remote. They steal it from each other, smoother every time, until both hands land on it.

Music-led, no voice. 123 BPM: beat n is at 0.0425 + 0.4875 n; bars start on 1, 5, 9 ... Cuts and steals sit on the beats.
  b0  both stare at the TV          b9   mom takes it / dad pops it out of her hand without looking      b19.5 dad slides in, arm round her, picks it, slides out
  b4  the remote, two hands creeping b14  mom: "look over there!" and plucks it out of his fist          b23.5 mom smacks it away: it flies
  b6  mom's face / b7.5 dad's        b18  dad clicks an empty hand                                        b25   the stiff lean, both catch it (b26.5)
  b27.5 they come up out of the lean face to face; the camera slides behind the clock (frame covered at b31 = 15.16 s, where part 2 starts)

Run: .venv/bin/python shorts/mom-dad-backstory/build_script.py && scripts/render-parallel.sh shorts/mom-dad-backstory"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from animator import Actor, Prop, ang, body, world  # noqa: E402
from characters import cast  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
B = lambda n: 0.0425 + 0.4875 * n
FPS = 60
T2, T3, T3B, T4, T5, T6, T7, T8, T9, T10, T11 = (B(n) for n in (4, 6, 7.5, 9, 14, 18, 19.5, 23.5, 25, 26.5, 27.5))
END = B(31) + 0.05                                              # the frame is black behind the clock from b31 on

# ============================================================ set
home, HA = living_room(0.0, sofa=False, table=False)
PROPS = [p for p in home if not (p["pos"][0] > 3.5 and -9.8 < p["pos"][2] < -3 and p["pos"][1] < 2.2)]      # no tree or presents: it is any evening of the year


def box(size, pos, color=None, **kw):
    p = {"size": list(size), "pos": list(pos), **({"color": color} if color else {}), **kw}; PROPS.append(p); return p


SZ = 6.0                                                        # the sofa: seat top y 2.0, front edge z 4.3, back cushions from z 7.15
C1, C2, C3 = "#3F6B73", "#4F838C", "#355B62"
box([11.2, 1.3, 3.8], [0, 0.75, SZ + 0.40], C1, noCollide=True)
for sx in (-1, 1):
    box([5.0, 0.62, 3.3], [sx * 2.53, 1.69, SZ - 0.03], C2, noCollide=True)
    box([4.86, 2.0, 0.8], [sx * 2.53, 2.90, SZ + 1.98], C2, rotX=0.10, noCollide=True)
    box([1.0, 2.8, 4.2], [sx * 5.62, 1.42, SZ + 0.45], C3, noCollide=True)
    box([0.34, 0.12, 0.34], [sx * 5.2, 0.17, SZ - 1.2], "#5E412A", noCollide=True)
box([11.0, 3.6, 0.9], [0, 2.0, SZ + 2.78], C1, noCollide=True)
box([1.5, 1.4, 0.45], [4.72, 2.85, SZ + 0.78], "#E3B04B", rotX=-0.25, rotY=-0.35, noCollide=True, noContact=True)
box([1.5, 1.4, 0.45], [-4.72, 2.85, SZ + 0.78], "#D9705A", rotX=-0.25, rotY=0.35, noCollide=True, noContact=True)

# behind them: a string of warm lights, a floor lamp, a plant
for i in range(23):
    box([0.22, 0.22, 0.22], [-9.9 + 0.9 * i, 10.35 - 0.55 * math.sin(PI * ((i % 6) / 5)), 10.72], None, shape="sphere", glow=("#FFD48A", "#FFB27A", "#FFE7B0")[i % 3], noShadow=True, noCollide=True)
box([1.2, 0.12, 1.2], [6.1, 0.14, 9.7], "#5B4636", shape="cylinder"); box([0.16, 6.0, 0.16], [6.1, 3.2, 9.7], "#5B4636", shape="cylinder"); box([1.9, 1.5, 1.9], [6.1, 6.7, 9.7], None, shape="cylinder", glow="#E8B772")
box([1.5, 1.5, 1.5], [-6.3, 0.80, 9.6], "#C9785A", shape="cylinder"); box([1.36, 0.1, 1.36], [-6.3, 1.56, 9.6], "#4A3426", shape="cylinder")
for i in range(11):
    a = i * 2.4; ln = 3.0 + 0.55 * (i % 4); box([0.42, ln, 0.06], [-6.3 + 0.62 * math.cos(a), 1.5 + ln / 2, 9.6 + 0.45 * math.sin(a)], ("#4E8B57", "#3F7A4B", "#5E9C63")[i % 3], rotX=0.17 * math.sin(a), rotZ=-0.20 * math.cos(a), rotY=a * 0.13, noContact=True)

# ============================================================ the two of them
SX = 2.45; SY, SZC = 1.5, 6.15
dad = Actor(SX, SY, SZC, PI, breathe=0.45, phase=0.7)
mom = Actor(-SX, SY, SZC, PI, breathe=1.0, phase=2.1)
rem = Prop()
REST = np.array([0.0, 2.12, 5.0]); LIE = R.from_euler("y", PI + 0.12)
TVP = [0.0, 4.6, -10.5]                                         # what they watch
faces = []
face = lambda c, f, s, e: faces.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
clicks, shakes, emotes = [], [], []


def tap(a, side, t, P, Rr, d=0.17):
    """A press of the button: the whole arm jabs at the TV and springs back."""
    a.hand(side, t - 0.09, ang(P + 0.07, Rr), "out"); a.hand(side, t, ang(P - d, Rr), "in"); a.hand(side, t + 0.20, ang(P, Rr), "outBack"); clicks.append(t)


# ---------- b0: watching TV
REST_D = {"l": ang(0.72, -0.05), "r": ang(0.70, 0.02)}; REST_M = {"l": ang(0.80, -0.30), "r": ang(0.80, -0.30)}
for s in "lr":
    dad.h[s].k = [(-1e9, REST_D[s], "step")]; mom.h[s].k = [(-1e9, REST_M[s], "step")]
dad.keys(0, lean=-0.07, hp=0.03); mom.keys(0, lean=-0.03, hp=0.03, hy=0.05, hr=0.05)
for n in range(1, 3):                                           # mom nods along to the music, dad does not
    mom.key("hr", B(n) - 0.24, 0.05 * (-1) ** n, "sine"); mom.key("hp", B(n) - 0.12, 0.0, "sine"); mom.key("hp", B(n), 0.10, "in"); mom.key("hr", B(n), 0.07 * (-1) ** (n + 1), "sine")
mom.key("hp", B(2) + 0.2, 0.02)
for a, d in ((mom, 0.0), (dad, 0.05)):                          # b3: both look down at the remote, together
    hy, hp = a.look(B(3), REST); a.keys(B(3) - 0.10 + d, hy=0.0 if a is dad else 0.03, hp=0.02); a.keys(B(3) + 0.14 + d, "outBack", hy=hy * 0.62, hp=hp * 0.75, twist=0.10 if a is dad else -0.12)
rem.rest(-1, REST, LIE)

# ---------- b4: the remote. Two hands creep nearer, one beat each, like a stand-off
MH = lambda x, y=0.0, z=0.0: world(-x, 2.42 + y, 5.02 + z)
DH = lambda x, y=0.0, z=0.0: world(x, 2.42 + y, 5.10 + z)
mom.hand("r", B(4) - 0.1, MH(1.35)); dad.hand("l", B(4) - 0.1, DH(1.38))
for a, side, H, ts in ((mom, "r", MH, ((4.5, 1.12), (5.5, 0.92))), (dad, "l", DH, ((5.0, 1.14), (5.75, 0.96)))):
    x0 = 1.35
    for n, x in ts:
        a.hand(side, B(n) - 0.05, H(x0)); a.hand(side, B(n) + 0.02, H((x0 + x) / 2, 0.10), "out"); a.hand(side, B(n) + 0.10, H(x), "in"); x0 = x
mom.keys(B(5), tilt=0.05); dad.keys(B(5.2), tilt=-0.05)

# ---------- b6: her face, then his
hy, hp = mom.look(B(6), dad.head(B(6))); mom.keys(B(6) + 0.18, hy=-0.35, hp=0.22); mom.keys(B(6.5) + 0.10, "outBack", hy=-0.30, hp=-0.02, hr=0.14); mom.keys(B(7.5), hy=-0.36, hp=0.05, hr=0.20)
hy, hp = dad.look(B(7.5), mom.head(B(7.5))); dad.keys(B(7.5) + 0.12, hy=0.10, hp=0.02, hr=0.0); dad.keys(B(8.5) + 0.05, "sine", hy=hy * 0.60, hp=0.0); dad.keys(B(9), hy=hy * 0.60)

# ---------- STEAL 1 (b9): mom. Snatch, swoop up, twirl, point, click
G1 = B(9.55)
mom.hand("r", B(9.2), world(-1.05, 2.95, 5.05), "quad"); mom.hand("r", G1, world(-0.10, 2.36, 5.10), "in")
mom.keys(B(9.2), "quad", tilt=-0.03, lean=-0.06); mom.keys(G1, "in", tilt=0.20, lean=0.14, twist=0.05, hy=mom.look(G1, REST)[0], hp=0.42)
rem.held(G1, mom, "r", local=(0, -0.2, 0.05), blend=0.14, spin=lambda t: 2 * PI * float(np.interp(t, [G1 + 0.22, B(10.65)], [0, 1])) if t < B(13) else 0.0)
mom.hand("r", G1 + 0.17, ang(1.9, 0.55), "out"); mom.hand("r", B(10.3), ang(2.05, 0.15), "sine"); mom.hand("r", B(11) - 0.16, ang(1.42, -0.02), "quad")
mom.keys(B(10.3), "softBack", tilt=-0.05, lean=-0.05, twist=0.0, hy=0.05, hp=-0.10, hr=-0.10)
tap(mom, "r", B(11), 1.40, -0.02)
mom.keys(B(10.9), hy=0.05, hp=0.02, hr=0.05); mom.keys(B(11.4), hr=0.14)
mom.hand("l", B(10), ang(0.95, -0.40)); mom.hand("l", B(10.7), ang(0.72, -0.18), "outBack")
dad.keys(B(9.7), hy=0.75, hp=0.12); dad.keys(B(10.4), "sine", hy=0.70, hp=-0.02); dad.hand("l", B(9.6), DH(1.1)); dad.hand("l", B(10.3), ang(0.75, -0.1))
dad.keys(B(10.9), "sine", hy=0.0, hp=0.0, tilt=0.0, twist=0.0)          # back to the TV as if nothing happened

# ---------- STEAL 2 (b11.5): dad. Knocks it out of her fist from below, eyes on the TV, catches it over his head
K2, C2T = B(11.5), B(13)
fist = lambda t: mom.hand_frame("r", t)[0]
F2 = fist(K2)
dad.hand("l", B(11) - 0.05, world(F2[0] + 0.55, 2.45, F2[2] + 0.75), "quad"); dad.hand("l", K2 - 0.10, world(F2[0] + 0.45, 2.55, F2[2] + 0.55), "sine"); dad.hand("l", K2 + 0.02, world(F2[0] + 0.35, F2[1] - 0.62, F2[2] + 0.35), "in")
dad.keys(B(11) - 0.05, twist=-0.28, tilt=-0.17, hy=0.10); dad.keys(K2, twist=-0.32, tilt=-0.19)
dad.hand("l", K2 + 0.16, world(F2[0] + 0.5, F2[1] + 0.05, F2[2] + 0.4), "out"); dad.hand("l", B(12.4), ang(2.55, 0.10), "quad"); dad.hand("l", C2T, ang(2.62, 0.06), "sine")
dad.keys(B(12.3), "quad", twist=0.0, tilt=0.03, hy=0.0, lean=-0.10)
mom.hand("r", K2 + 0.10, ang(2.0, 0.10), "out3"); mom.hand("r", K2 + 0.42, ang(1.55, 0.05), "sine"); mom.hand("r", B(13.2), ang(1.35, 0.12), "sine"); mom.hand("r", B(14), ang(0.95, -0.05), "quad")
mom.hand("l", K2 + 0.25, ang(1.5, 0.25), "outBack"); mom.hand("l", B(13.6), ang(0.85, -0.2))
rem.fly(K2 + 0.02, 3.5, [1, 0.12, 0.25], 2)
rem.held(C2T, dad, "l", local=(0, -0.2, 0.05), blend=0, spin=lambda t: 2 * PI * float(np.interp(t, [C2T + 0.16, B(13.75)], [0, -1])) if t < B(15) else 0.0)
for k in range(9):                                              # her head follows it up and over to him
    t = K2 + 0.06 + k * 0.085; mom.look_at(t, rem.at(t)[0], "sine", 0.9)
mom.keys(K2 + 0.15, lean=-0.14, tilt=0.02); mom.keys(B(13), lean=-0.05, twist=-0.22)
dad.hand("l", C2T + 0.07, ang(2.50, 0.06), "out"); dad.hand("l", B(13.45), ang(2.0, 0.55), "in"); dad.hand("l", B(14) - 0.12, ang(1.42, 0.0), "out")
dad.keys(B(13.5), lean=-0.07, tilt=-0.02)
tap(dad, "l", B(14), 1.40, 0.0)
mom.keys(B(13.9), "quad", hy=-0.75, hp=0.10, hr=0.0, twist=-0.18)

# ---------- STEAL 3 (b15.5): mom. "What is THAT?!" - points past him; he looks; she picks it out of his fist
mom.keys(B(14.7), hy=-0.55, hp=0.12, hr=0.12); mom.keys(B(15.2), "sine", hy=-0.10, hp=0.08, hr=-0.10)
mom.hand("r", B(15) , ang(0.7, 0.0)); mom.hand("r", B(15.5) + 0.03, ang(1.62, 0.72), "outBack"); mom.hand("l", B(15.5) + 0.05, ang(1.95, -0.62), "outBack")   # arm shot out to point, other hand to her mouth
mom.keys(B(15.5) + 0.05, "outBack", lean=0.10, twist=-0.30, tilt=0.06, hy=-0.95, hp=-0.12, hr=0.0)
for k in range(3):
    mom.hand("r", B(15.9 + 0.22 * k), ang(1.62 + (0.10 if k % 2 else -0.04), 0.74), "sine")
dad.hand("l", B(14.6), ang(1.40, 0.0)); dad.hand("l", B(15.8), ang(1.38, -0.75)); dad.keys(B(15.9), hy=0.0, hp=0.0, twist=0.0); dad.keys(B(16.6), "sine", hy=-1.05, hp=-0.06, twist=-0.16)      # he turns. slowly.
dad.keys(B(17.9), hy=-1.10, hp=-0.04, twist=-0.18)
G3 = B(17)
mom.key("px", B(16.15), -SX); mom.key("px", G3 - 0.02, -SX + 1.0, "quad"); mom.key("px", B(17.1), -SX + 1.0); mom.key("px", B(17.8), -SX, "quad")     # she scoots over to reach it, and back
mom.keys(B(16.5), "quad", lean=0.10, twist=-0.05, tilt=0.05, hy=-0.60, hp=0.10, hr=0.12)
tip = rem.at(G3)
grab3 = tip[0] + tip[1].apply([0, 0, 0.42])
mom.hand("r", B(16.45), world(-0.6, 3.3, 4.2), "quad"); mom.hand("r", G3 - 0.12, world(grab3[0] - 0.40, grab3[1] - 0.05, grab3[2] + 0.12), "sine"); mom.hand("r", G3, world(*grab3), "in")
mom.keys(G3, "sine", lean=0.36, twist=0.42, tilt=0.20, hy=-0.45, hp=0.14, hr=0.05)
rem.held(G3, mom, "r", local=(0, -0.2, 0.05), blend=0.26, spin=lambda t: 2 * PI * float(np.interp(t, [G3 + 0.24, B(17.9)], [0, 2])) if t < B(19) else 0.0)
mom.hand("l", B(16.5), ang(0.9, -0.1)); mom.hand("l", B(17.6), ang(0.75, -0.2))
mom.hand("r", G3 + 0.14, world(grab3[0] - 0.7, grab3[1] + 0.35, grab3[2] + 0.05), "out"); mom.hand("r", B(17.55), ang(1.75, 0.35), "quad"); mom.hand("r", B(18) - 0.11, ang(1.45, 0.0), "quad")
mom.keys(B(17.65), "softBack", lean=-0.10, twist=0.0, tilt=-0.03, hy=0.02, hp=-0.06, hr=-0.08)
tap(mom, "r", B(18), 1.42, 0.0)
dad.hand("l", G3, ang(1.38, -0.75)); dad.hand("l", G3 + 0.05, ang(1.33, -0.70), "out"); dad.hand("l", G3 + 0.25, ang(1.38, -0.72), "outBack"); dad.hand("l", B(18.3), ang(1.40, 0.0))                 # his hand never noticed

# ---------- b18: dad presses a button that is not there
dad.keys(B(18.35), "sine", hy=0.0, hp=0.0, twist=0.0)
for n in (18.5, 18.85):
    dad.hand("l", B(n) - 0.07, ang(1.44, 0.0), "out"); dad.hand("l", B(n), ang(1.26, 0.0), "in"); dad.hand("l", B(n) + 0.12, ang(1.40, 0.0), "outBack")
hy, hp = dad.look(B(19), dad.hand_frame("l", B(19))[0]); dad.keys(B(18.95), hy=0.0, hp=0.0); dad.keys(B(19.15), "outBack", hy=hy, hp=hp * 1.1)
dad.hand("l", B(19.1), ang(1.40, 0.0)); dad.keys(B(19.4), hy=hy, hp=hp); dad.keys(B(19.75), "outBack", hy=0.80, hp=0.02)

# ---------- STEAL 4 (b19.5): dad slides over, arm round her; she melts; he picks it and slides out again
L0, L1 = B(19.6), B(20.75)
for n in range(5):                                              # mom enjoying her show
    mom.key("hr", B(18.5 + 0.5 * n), 0.09 * (-1) ** n, "sine")
mom.hand("r", B(19.5), ang(1.30, 0.0), "sine"); mom.hand("r", B(20.6), ang(1.32, -0.05), "sine")
dad.key("px", L0, SX); dad.key("px", L1, 1.22, "io"); dad.keys(L0, tilt=0.0); dad.keys(B(20.1), "quad", tilt=0.13); dad.keys(L1 + 0.08, "outBack", tilt=-0.04)
dad.keys(L0, twist=0.0, lean=-0.05); dad.keys(L1, "quad", twist=0.62, lean=-0.10)
dad.hand("l", L0, ang(1.15, 0.1)); dad.hand("l", B(20.2), body(1.9, 5.6, 0.9), "quad"); dad.hand("l", L1 + 0.05, world(-2.05, 5.02, 7.02), "quad")
ARM = lambda t: world(-2.05, 5.02, 7.02)
dad.keys(B(20.4), "sine", hy=0.15, hp=0.0); dad.keys(B(21), hy=0.10)
dad.hand("r", B(20.5), ang(0.72, 0.0))
mom.keys(L1 - 0.05, hy=0.05, hp=0.02, tilt=0.0, lean=-0.08, twist=0.0); mom.keys(L1 + 0.12, "outBack", tilt=0.05, rooty=0.10, hy=-0.30, hp=-0.05, hr=0.0); mom.keys(L1 + 0.35, rooty=0.0)
mom.keys(B(21.4), "quad", hy=-0.32, hp=0.10, hr=0.34, tilt=0.12)
LOW = np.array([0.02, 3.42, 4.62])
mom.hand("r", L1 + 0.12, ang(1.50, 0.0), "out"); mom.hand("r", B(21.7), world(*LOW), "sine"); mom.hand("l", B(20.8), ang(0.75, -0.2)); mom.hand("l", B(21.4), ang(2.18, -0.50), "softBack")
G4 = B(22)
tip4 = rem.at(G4); g4 = tip4[0] + tip4[1].apply([0, 0, 0.55])
dad.hand("r", B(21.35), ang(1.0, 0.1)); dad.hand("r", B(21.8), world(g4[0] + 0.55, g4[1] + 0.05, g4[2] - 0.1), "sine"); dad.hand("r", G4, world(*g4), "in")
dad.keys(B(21.3), twist=0.62); dad.keys(G4, "sine", twist=0.86, lean=0.06, hy=0.02)
rem.held(G4, dad, "r", local=(0, -0.2, 0.05), blend=0.20)
mom.hand("r", G4 + 0.05, world(*(LOW + [0, 0.04, 0])), "sine"); mom.hand("r", B(23), world(-0.15, 3.3, 4.4), "sine")
dad.hand("r", G4 + 0.22, world(g4[0] + 0.9, g4[1] + 0.35, g4[2] - 0.05), "out")
S0, S1 = B(22.3), B(23.25)
dad.key("px", S0, 1.22); dad.key("px", S1, SX, "io"); dad.keys(S0, tilt=-0.03); dad.keys(B(22.75), tilt=-0.13); dad.keys(S1 + 0.08, "outBack", tilt=0.02); dad.keys(S1, twist=0.0, lean=-0.07)
dad.hand("l", S0, ARM(0)); dad.hand("l", B(22.75), world(-0.3, 5.9, 5.9), "quad"); dad.hand("l", B(23.4), ang(1.25, 0.0), "quad")
TH, CT = B(22.95), B(23.5)
dad.hand("r", TH - 0.10, ang(1.05, 0.05), "quad"); dad.hand("r", TH, ang(1.45, -0.05), "in"); dad.hand("r", TH + 0.15, ang(1.62, -0.05), "out"); dad.hand("r", B(23.9), ang(0.70, 0.02), "quad")
rem.fly(TH, 1.35, [0.2, 0, 1], -1)                             # tossed from hand to hand on the way back
rem.held(CT, dad, "l", local=(0, -0.2, 0.05), blend=0)
dad.hand("l", CT, ang(1.30, 0.0), "quad"); dad.hand("l", CT + 0.09, ang(1.16, 0.0), "out"); dad.hand("l", B(24) - 0.1, ang(1.42, 0.0), "quad"); tap(dad, "l", B(24), 1.40, 0.0)
mom.keys(B(22.6), tilt=0.14, hr=0.34); mom.keys(B(23.3), "in", tilt=0.50, hr=0.42, hp=0.12); mom.keys(CT + 0.02, "out", tilt=0.54)                 # nothing left to lean on
mom.hand("l", B(23.3), ang(2.18, -0.50))

# ---------- b23.5: she has had enough. Smack! It flies out over the rug
mom.keys(CT + 0.05, "quad", tilt=0.52, hr=0.30, hy=-0.40); mom.keys(CT + 0.26, "outBack", tilt=0.0, hr=0.0, hy=-0.70, hp=0.06, lean=0.02, twist=-0.10)
mom.hand("l", CT + 0.25, ang(0.9, 0.0), "quad"); mom.hand("r", CT + 0.02, world(-0.35, 3.3, 4.5), "sine"); mom.hand("r", CT + 0.24, ang(0.75, 0.0), "quad")
K5 = B(24.45); F5 = dad.hand_frame("l", K5)[0]
mom.hand("r", K5 - 0.13, world(F5[0] - 1.35, 2.5, F5[2] + 0.95), "quad"); mom.hand("r", K5, world(F5[0] - 0.42, F5[1] - 0.55, F5[2] + 0.25), "in"); mom.hand("r", K5 + 0.14, world(F5[0] - 0.75, F5[1] + 0.75, F5[2] + 0.2), "out")
mom.keys(K5 - 0.13, "quad", lean=0.02, twist=-0.05, tilt=0.03); mom.keys(K5, "in", lean=0.26, twist=0.36, tilt=0.24); mom.keys(K5 + 0.24, "quad", lean=0.10, twist=0.1, tilt=0.05)
dad.hand("l", K5, ang(1.40, 0.0)); dad.hand("l", K5 + 0.09, ang(1.95, 0.05), "out3"); dad.hand("l", B(25), ang(1.6, 0.0), "sine")
C6 = B(26.5)
for a in (mom, dad):
    a.key("rooty", K5 + 0.08, 0.0); a.key("rooty", T9 - 0.001, 0.75, "in")

# ---------- b25: up on their feet, one stiff lean, side by side (the Smooth Criminal), both reach it at b26.5
FX, FZ, LEAN = 1.98, 3.35, 0.78
for a, x in ((dad, FX), (mom, -FX)):
    for ch, v in (("px", x), ("py", 0.12), ("pz", FZ), ("sit", 0.0), ("rooty", 0.0), ("lean", 0.0), ("tilt", 0.0), ("twist", 0.0), ("hr", 0.0)):
        a.key(ch, T9, v, "step")
    a.key("mj", T9, 0.03, "step"); a.key("mj", B(25.35), 0.0, "sine"); a.key("mj", C6 - 0.02, LEAN, "io"); a.key("mj", C6 + 0.12, LEAN + 0.03, "out"); a.key("mj", C6 + 0.35, LEAN, "sine"); a.key("mj", B(28), LEAN)
P6 = np.array([0.0, 3.02, -1.02]); E = 0.50                      # where they catch it, and how far each fist is from its middle


def tug(t):
    """Where the remote is while both hold it: two little tugs, then it rises with them to chest height."""
    p = P6.copy(); u = max(0.0, t - C6)
    p[0] += 0.13 * math.sin(2 * PI * u / 0.4875) * max(0, 1 - u / 0.62) * min(1, u / 0.1); p[1] += -0.05 * math.exp(-u * 9) * math.sin(u * 30)
    k = min(1, max(0, (t - B(28)) / (B(29.1) - B(28)))); k = k * k * (3 - 2 * k)
    q = np.array([0.0, 3.62, 1.85]); return p + (q - p) * k + np.array([0, 0.18 * math.sin(PI * k), 0])


BOTH = lambda s: (lambda actor, t, side: tug(t) + np.array([s * E, 0.0, 0.0]))
for a, side, s, o in ((dad, "l", 1, "r"), (mom, "r", -1, "l")):
    a.hand(side, T9, ang(0.9, 0.25), "step"); a.hand(side, B(25.4), ang(0.25, 0.12), "sine"); a.hand(side, B(25.9), ang(0.75, 0.05), "sine"); a.hand(side, C6 - 0.10, ang(1.72, 0.10), "quad"); a.hand(side, C6, BOTH(s), "in")
    a.hand(o, T9, ang(0.3, 0.3), "step"); a.hand(o, B(25.4), ang(0.0, 0.10), "sine"); a.hand(o, C6, ang(-0.35, 0.16), "sine"); a.hand(o, B(28), ang(-0.35, 0.16)); a.hand(o, B(29.1), ang(0.10, 0.10), "quad")
rem.fly(K5, 3.7, [1, 0.15, 0.1], 3)


def shared(t):
    a, b = dad.hand_frame("l", t)[0], mom.hand_frame("r", t)[0]; x = (a - b) / np.linalg.norm(a - b); y = np.array([0, 1.0, -0.45]); y -= x * (x @ y); y /= np.linalg.norm(y)
    return (a + b) / 2 + 0.06 * y, R.from_matrix(np.column_stack([np.cross(y, x), y, x]))


rem.custom(C6, shared)
for a in (dad, mom):                                            # eyes on it all the way, then on each other
    for k in range(9):
        t = K5 + 0.05 + k * 0.06
        if t < T9 - 0.02:
            a.look_at(t, rem.at(t)[0], "sine", 0.85)
    for k in range(13):
        t = T9 + k * (C6 - T9) / 12; y, x = a.look(t, rem.at(t)[0]); a.keys(t, "step" if k == 0 else "linear", hy=y * 0.8, hp=max(-0.95, min(0.6, x)))
    y, x = a.look(B(27.3), tug(B(27.3))); a.keys(B(27.4), hy=y * 0.8, hp=x)

# ---------- b27.5: they notice whose hand that is; up out of the lean, face to face
YD, YM = PI + 0.86, PI - 0.86; XF, ZF = 1.62, 3.0
for a, x, y in ((dad, XF, YD), (mom, -XF, YM)):
    a.key("px", B(28), FX * (1 if a is dad else -1)); a.key("px", B(29.1), x, "sine"); a.key("pz", B(28), FZ); a.key("pz", B(29.1), ZF, "sine"); a.key("yaw", B(28), PI); a.key("yaw", B(29.1), y, "sine"); a.key("mj", B(29.1), 0.0, "softBack")
y, x = mom.look(B(27.9), dad.head(B(27.9))); mom.keys(B(27.6), hy=mom.c["hy"].at(B(27.4)), hp=mom.c["hp"].at(B(27.4))); mom.keys(B(28) + 0.02, "outBack", hy=y * 0.80, hp=x)
y, x = dad.look(B(28.2), mom.head(B(28.2))); dad.keys(B(27.8), hy=dad.c["hy"].at(B(27.4)), hp=dad.c["hp"].at(B(27.4))); dad.keys(B(28.35), "sine", hy=y * 0.80, hp=x)
mom.keys(B(29.1), "quad", hy=-0.10, hp=0.02, hr=0.10); dad.keys(B(29.1), "quad", hy=0.10, hp=0.05, hr=0.0); mom.keys(B(30.5), "sine", hr=0.17, hp=0.0); dad.keys(B(30.5), "sine", hr=-0.05)
mom.keys(B(29.6), lean=0.0); mom.keys(B(31), "sine", lean=0.05); dad.keys(B(29.6), lean=0.0); dad.keys(B(31), "sine", lean=0.04)

# ---------- faces: dad has one
face("mom", "flat", -1, B(3)); face("mom", "neutral", B(3), B(6.5) + 0.02); face("mom", "smug", B(6.5) + 0.02, B(10.3)); face("mom", "joy", B(10.3), K2 + 0.03); face("mom", "ooh", K2 + 0.03, B(13.4)); face("mom", "angry", B(13.4), B(14.9))
face("mom", "evil", B(14.9), B(15.5)); face("mom", "shocked", B(15.5), B(16.3)); face("mom", "evil", B(16.3), B(17.6)); face("mom", "laugh", B(17.6), L1 + 0.06)
face("mom", "ooh_pink", L1 + 0.06, B(21.1)); face("mom", "shy", B(21.1), B(23.4)); face("mom", "ooh", B(23.4), CT + 0.16); face("mom", "angry", CT + 0.16, K5 + 0.12); face("mom", "ooh", K5 + 0.12, T9)
face("mom", "stunned", T9, C6 + 0.30); face("mom", "angry", C6 + 0.30, B(28) - 0.02); face("mom", "ooh_pink", B(28) - 0.02, B(29.3)); face("mom", "happy_pink", B(29.3), 99)
for i, (dx, dt, sz) in enumerate(((-1.05, 0.10, 140), (-0.55, 0.32, 95))):
    emotes.append({"char": "mom", "icon": "heart", "start": round(B(21.1) + dt, 3), "end": round(B(23.2), 3), "at": [dx, 1.25 + 0.55 * i], "size": sz, "rot": 0.2, "rise": 0.35})
for t, a_ in ((G1, 0.010), (K2, 0.016), (C2T, 0.012), (G3, 0.006), (G4, 0.005), (CT, 0.008), (K5, 0.022), (C6, 0.030)):
    shakes.append({"t": round(t, 3), "amp": a_, "len": 0.34, "freq": 15})

# ============================================================ the clock the camera slides behind (only in the last shot), a dark bookcase beside it
CX, CZ, CSHOW = -2.45, -2.75, [round(B(29.25), 3), 999]
W1, W2, W3 = "#3A2216", "#4A2C1C", "#2A1810"
ck = lambda size, pos, color=None, **kw: box(size, [CX + pos[0], pos[1], CZ + pos[2]], color, show=CSHOW, noCollide=True, noContact=True, noShadow=True, **kw)
ck([1.9, 8.6, 1.2], [0, 4.4, 0.62], W1); ck([2.1, 0.5, 1.4], [0, 8.6, 0.62], W2); ck([2.05, 2.05, 0.10], [0, 4.35, -0.01], W2)
ck([1.62, 0.10, 1.62], [0, 4.35, -0.08], "#C9A052", shape="cylinder", rotX=PI / 2); ck([1.46, 0.10, 1.46], [0, 4.35, -0.13], "#F3E9CF", shape="cylinder", rotX=PI / 2)
for i in range(12):
    a = i * PI / 6; big = i % 3 == 0; r = 0.60 if big else 0.62
    ck([0.07 if big else 0.04, 0.17 if big else 0.10, 0.02], [r * math.sin(a), 4.35 + r * math.cos(a), -0.205], "#2B1A10", rotZ=-a)
ck([0.13, 0.05, 0.13], [0, 4.35, -0.285], "#2B1A10", shape="cylinder", rotX=PI / 2)
ck([2.6, 9.0, 1.6], [-2.35, 4.5, 0.62], W3)                     # the bookcase's side: what covers the frame at the end
for ln, w, rate, z in ((0.40, 0.075, -1.9, -0.232), (0.56, 0.05, -11.0, -0.255)):      # the hands run backwards
    v = []; t0 = T11
    for i in range(int((END + 0.2 - t0) * 60)):
        a = 0.9 + rate * (i / 60) * (0.4 + 0.6 * min(1, i / 60)); q = R.from_euler("z", a).as_quat(); c = [CX - ln / 2 * math.sin(a) * 0.8, 4.35 + ln / 2 * math.cos(a) * 0.8, CZ + z]; v += [round(float(k), 4) for k in (*c, *q)]
    box([w, ln, 0.02], v[:3], "#2B1A10", show=CSHOW, noCollide=True, noContact=True, noShadow=True, bake={"t0": round(t0, 4), "fps": 60, "v": v})

solid = [p for p in PROPS if "model" not in p and "bake" not in p]
bad = zfight_check(solid)
for a_, b_, d, _ in bad[:10]:
    print(f"[z-fight] {solid[a_]['size']}@{solid[a_]['pos']} vs {solid[b_]['size']}@{solid[b_]['pos']} gap {d}")
print(f"[z-fight] {len(bad)} pairs, {len(PROPS)} props")

rb = rem.bake(END + 0.1, FPS)
box([0.52, 0.2, 1.5], rb["v"][:3], None, model="/assets/props/remote.glb", id="remote", noContact=True, noCollide=True, specular=0.3, bake=rb)

# ============================================================ camera
W = lambda d: {"in": "whip", "whipLen": 0.20, "whipEase": "inOutBack", "whipDir": d}
R2 = ["dad", "mom"]
cam = lambda t, pos, target, fov, ease="quad": {"t": round(t, 3), "pos": pos, "target": target, "fov": fov, "ease": ease}
STAGE = {"keyDir": [0.25, -0.9, 0.45], "key": 1.0, "keyColor": "#8FB4FF", "ambient": 0.10, "ambientSky": "#8FA4DA", "ambientGround": "#4A3A44", "fill": 0.42, "fillColor": "#FFE8D2", "rimDir": [-0.5, -0.45, -0.75], "rim": 0.40, "rimColor": "#BFD6FF", "exposure": 0.86}
EVE = {"keyDir": [0.45, -0.70, 0.35], "key": 0.62, "keyColor": "#FFCB94", "ambient": 0.34, "ambientSky": "#E6CDB4", "ambientGround": "#7A6256", "fill": 0.30, "fillColor": "#FFE6CF", "rimDir": [0.4, -0.35, -0.9], "rim": 0.30, "exposure": 0.98}
shots = [
    {"start": 0, "pos": [0.5, 4.3, -9.0], "target": [0.0, 4.75, 6.0], "endPos": [0.0, 4.2, -7.4], "endTarget": [0, 4.45, 6.0], "fov": 64, "endFov": 62, "light": EVE},
    {"start": T2, "focus": "remote", "pos": [0.55, 4.0, 1.1], "target": [0.05, 2.45, 5.1], "endPos": [0.15, 3.7, 1.5], "endTarget": [0, 2.42, 5.1], "fov": 46, "endFov": 42, **W("down")},
    {"start": T3, "pos": [-1.75, 5.0, 1.4], "target": [-2.35, 4.95, 6.1], "endPos": [-1.9, 5.05, 2.0], "endTarget": [-2.38, 4.98, 6.1], "fov": 42, "endFov": 39, **W("right")},
    {"start": T3B, "pos": [1.75, 4.95, 1.6], "target": [2.40, 5.0, 6.1], "endPos": [1.95, 5.0, 2.4], "endTarget": [2.42, 5.05, 6.1], "fov": 42, "endFov": 38, **W("left")},
    {"start": T4, "camKeys": [cam(T4, [-0.5, 3.9, -6.4], [-0.25, 4.2, 6.1], 62), cam(K2 - 0.1, [-0.2, 3.8, -5.8], [-0.1, 4.2, 6.1], 61), cam(B(12.3), [0.0, 3.4, -6.2], [0.0, 5.1, 6.1], 64), cam(B(14), [0.4, 3.8, -5.6], [0.1, 4.3, 6.1], 60)], "pos": [0, 4, -5], "target": [0, 4, 6], "fov": 60, **W("up")},
    {"start": T5, "pos": [-6.0, 5.0, -3.6], "target": [-0.75, 4.1, 5.5], "endPos": [-5.5, 4.8, -3.2], "endTarget": [-0.8, 4.05, 5.3], "fov": 56, "endFov": 54, **W("right")},
    {"start": T6, "pos": [0.35, 4.5, 0.2], "target": [1.85, 4.45, 6.0], "endPos": [0.55, 4.6, 0.7], "endTarget": [1.9, 4.5, 6.0], "fov": 52, "endFov": 49, **W("left")},
    {"start": T7, "camKeys": [cam(T7, [-0.4, 4.4, -5.6], [-0.2, 4.3, 6], 60), cam(L1, [-0.8, 4.4, -4.2], [-0.5, 4.4, 6], 57), cam(B(22.2), [-0.8, 4.45, -3.6], [-0.42, 4.4, 6], 56), cam(CT, [0.2, 4.4, -5.8], [0.15, 4.3, 6], 60)], "pos": [0, 4, -4], "target": [0, 4, 6], "fov": 58, **W("right")},
    {"start": T8, "camKeys": [cam(T8, [0.2, 3.5, -5.6], [0.05, 4.3, 6], 60), cam(K5, [0.1, 3.2, -5.4], [0.0, 4.2, 6], 60), cam(T9, [0.0, 2.6, -5.6], [0, 5.4, 5.0], 65, "quad")], "pos": [0, 4, -4], "target": [0, 4, 6], "fov": 58, **W("left")},
    {"start": T9, "pos": [11.8, 2.4, -6.2], "target": [0.0, 3.45, 1.9], "endPos": [11.1, 2.1, -5.4], "endTarget": [0.0, 3.05, 1.2], "fov": 53, "endFov": 49, "light": STAGE, **W("right")},
    {"start": T10, "focus": "remote", "pos": [0.9, 3.5, -4.9], "target": [0, 3.1, -0.9], "endPos": [0.6, 3.6, -4.6], "endTarget": [0, 3.1, -0.9], "fov": 48, "endFov": 44, "in": "cut", "light": EVE},
    {"start": T11, "camKeys": [cam(T11, [0.7, 3.9, -9.0], [0, 3.4, 0.6], 54), cam(B(28), [0.6, 3.9, -8.7], [0, 3.45, 0.7], 52), cam(B(29.2), [0.55, 4.1, -6.2], [0, 4.1, 3.0], 46, "sine"), cam(B(29.8), [0.35, 4.12, -5.6], [0, 4.2, 3.0], 45, "sine"), cam(B(31) + 0.02, [-5.1, 4.25, -4.9], [-2.2, 4.25, 3.0], 45, "in"), cam(END + 0.3, [-6.4, 4.25, -4.85], [-3.5, 4.25, 3.0], 45, "linear")], "pos": [0, 4, -5], "target": [0, 4, 3], "fov": 45, **W("up")},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.22, "follow": False, "focus": "mom", "require": R2, "moveEase": "quad", **s, "start": round(s["start"], 4)} for s in shots]

# ---------- the TV lights the room: it flickers, and every click changes the channel's colour
CHAN = ["#7FB0FF", "#FF9CC8", "#8CE8C0", "#FFD27A", "#A9A0FF", "#7FB0FF"]
tk, clicks = [], sorted(clicks)
rnd = np.random.default_rng(4); t = 0.0
while t < END:
    ch = CHAN[min(len(CHAN) - 1, sum(c <= t for c in clicks))]; tk.append((t, 0.85 + 0.22 * float(rnd.uniform(-1, 1)), ch)); t += float(rnd.uniform(0.16, 0.34))
tk = [k for k in tk if not T9 - 0.02 < k[0] < T10 + 0.01] + [(T9 - 0.001, 0.9, CHAN[4]), (T9, 1.5, "#5F8CFF"), (T10 - 0.001, 1.5, "#5F8CFF"), (T10, 0.95, CHAN[4])]   # the lean: cold blue light, like a stage
for i, c in enumerate(clicks):
    tk = [k for k in tk if not c - 0.03 < k[0] < c + 0.14]; tk += [(c - 0.02, 0.8, CHAN[i]), (c, 1.9, CHAN[i + 1]), (c + 0.13, 0.95, CHAN[i + 1])]
tv = {"pos": [0.0, 4.6, -3.5], "color": CHAN[0], "intensity": 0.9, "range": 17, "keys": [{"t": round(a, 3), "intensity": round(b, 3), "color": c} for a, b, c in sorted(tk)]}

chars = {"dad": {**cast.dad(), "position": [SX, SY, SZC], "rotationY": PI, "bob": False, "autoWalk": False, "rig": dad.bake(END + 0.1, FPS)},
         "mom": {**cast.mom(), "position": [-SX, SY, SZC], "rotationY": PI, "bob": False, "autoWalk": False, "rig": mom.bake(END + 0.1, FPS)}}
moves = [{"char": c, "t": round(T9, 3), "pos": [s * FX, 0.12, 1.5], "yaw": PI, "ease": "step", "faceDir": False} for c, s in (("dad", 1), ("mom", -1))]     # only tells the engine roughly where they are

script = {
    "fps": FPS, "duration": round(END, 3), "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0.035, "music": "song.mp3",
    "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0.03, "title": "Mom and dad backstory", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": moves, "actions": faces, "shots": shots, "emotes": emotes, "shakes": shakes,
    "blurs": [{"start": round(B(30.0), 3), "end": round(B(30.5), 3), "samples": 8, "shutter": 0.012}, {"start": round(B(30.5), 3), "end": 99, "samples": 24, "shutter": 0.012}],
    "environment": {"sky": ["#26345E", "#3A4675"], "ground": "#5A3E28", "groundY": -0.6},
    "lightingOverrides": {**EVE, "shadowDarkness": 0.25, "vignette": 1.9, "bloom": {"threshold": 0.85, "weight": 0.28, "kernel": 64}, "glow": 0.5,
                          "grade": {"globalSaturation": 6, "shadowsHue": 235, "shadowsDensity": 12, "highlightsHue": 36, "highlightsDensity": 12}},
    "lights": [{**l, "keys": [{"t": 0, "intensity": l["intensity"]}, {"t": round(T9 - 0.001, 3), "intensity": l["intensity"]}, {"t": round(T9, 3), "intensity": 0.22 * l["intensity"]}, {"t": round(T10 - 0.001, 3), "intensity": 0.22 * l["intensity"]}, {"t": round(T10, 3), "intensity": l["intensity"]}]} for l in HA["lights"]] + [tv], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": script["duration"], "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(END), "-af", f"afade=t=out:st={END - 0.12}:d=0.12", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)

# ---------- does every hand get where it should? (distance from the grip to its target at the steals)
for n, a, s, t in (("mom takes", mom, "r", G1), ("dad knocks", dad, "l", K2), ("mom plucks", mom, "r", G3), ("dad picks", dad, "r", G4), ("mom smacks", mom, "r", K5), ("dad catches", dad, "l", C6), ("mom catches", mom, "r", C6), ("dad end", dad, "l", B(30)), ("mom end", mom, "r", B(30)), ("dad arm round", dad, "l", B(21)), ("mom low", mom, "r", B(21.7))):
    g = a.hand_frame(s, t)[0]; w_ = a.hand_target(s, t); print(f"  {t:6.2f} {n:14s} misses by {np.linalg.norm(g - w_):.2f}   remote {np.linalg.norm(g - rem.at(t)[0]):.2f} away")
for n, a in (("dad", dad), ("mom", mom)):                       # joints that jump: a turn of more than 28 degrees or a hand moving more than 0.75 studs in one frame, away from a cut
    v = np.array(a.bake(END, FPS)["v"]).reshape(-1, 41)
    for nm, o in (("body", 4), ("neck", 9), ("l arm", 16), ("r arm", 23)):
        dg = np.degrees(2 * np.arccos(np.clip(np.abs((v[1:, o:o + 4] * v[:-1, o:o + 4]).sum(1)), 0, 1))); hit = [f"{(i + 1) / FPS:.2f}s {dg[i]:.0f}deg" for i in np.nonzero(dg > 28)[0] if abs((i + 1) / FPS - T9) > 0.03]
        if hit:
            print("  jump:", n, nm, hit[:6])
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {END:.2f}s | clicks", [round(c, 2) for c in clicks])
if bad:
    sys.exit(1)
