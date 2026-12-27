"""Mom and dad backstory, part 1: two people, one sofa, one TV remote. They steal it from each other, smooth-criminal style, on the sofa and then on the rug,
until both hands land on it.

Music-led, no voice. 123 BPM: beat n is at 0.0425 + 0.4875 n; bars start on 1, 5, 9 ... Hard cuts, on the beats.
  b0   both stare at the TV             b13.5 mom points to his right; he looks; she scoots, plucks it     b19.5 dad gets up, moonwalks to her, takes it behind his back
  b4   the remote, two hands creeping   b15.5 she gets up, spins, strikes a pose, click (b17)              b21.6 he spins, toe stand, click (b22.5)
  b6   mom's face / b7.5 dad's          b18   dad clicks an empty hand                                     b23.25 mom has had enough / b25 kicks it out of his hand
  b9.5 mom takes it / b11.5 dad pops it out of her hand, catches it over his head (b13)                    b25.3 both spin and kick in step while it is up there; dad catches it (b27)
  b28.25 her hand lands on his; the camera slides behind the clock (frame covered at b31 = 15.16 s, where part 2 starts)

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
from animator import Actor, Prop, ang, planted, under, world  # noqa: E402
from characters import cast  # noqa: E402
from sets.living_room import living_room  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
B = lambda n: 0.0425 + 0.4875 * n
FPS = 60
END = B(31) + 0.05                                              # the frame is black behind the clock from b31 on

# ============================================================ set
home, HA = living_room(0.0, sofa=False, table=False)
PROPS = [p for p in home if not (p["pos"][0] > 3.5 and -9.8 < p["pos"][2] < -3 and p["pos"][1] < 2.2)]      # no tree or presents: it is any evening of the year


def box(size, pos, color=None, **kw):
    p = {"size": list(size), "pos": list(pos), **({"color": color} if color else {}), **kw}; PROPS.append(p); return p


SZ = 6.0                                                        # a small low sofa: seat top y 1.5, front edge z 4.5
C1, C2, C3 = "#3F6B73", "#4F838C", "#355B62"
box([9.0, 0.95, 3.3], [0, 0.62, SZ + 0.35], C1, noCollide=True)
for sx in (-1, 1):
    box([4.34, 0.5, 3.05], [sx * 2.19, 1.25, SZ + 0.03], C2, noCollide=True)
    box([4.2, 1.6, 0.7], [sx * 2.17, 2.22, SZ + 1.78], C2, rotX=0.10, noCollide=True)
    box([0.85, 2.05, 3.7], [sx * 4.82, 1.12, SZ + 0.42], C3, noCollide=True)
    box([0.3, 0.14, 0.3], [sx * 4.5, 0.075, SZ - 0.9], "#5E412A", noCollide=True)
box([8.9, 2.75, 0.8], [0, 1.6, SZ + 2.5], C1, noCollide=True)

# behind them: a string of warm lights, a floor lamp, a plant
for i in range(23):
    box([0.22, 0.22, 0.22], [-9.9 + 0.9 * i, 10.35 - 0.55 * math.sin(PI * ((i % 6) / 5)), 10.72], None, shape="sphere", glow=("#FFD48A", "#FFB27A", "#FFE7B0")[i % 3], noShadow=True, noCollide=True)
box([1.2, 0.12, 1.2], [6.1, 0.14, 9.9], "#5B4636", shape="cylinder"); box([0.16, 6.0, 0.16], [6.1, 3.2, 9.9], "#5B4636", shape="cylinder"); box([1.9, 1.5, 1.9], [6.1, 6.7, 9.9], None, shape="cylinder", glow="#E8B772")
box([1.5, 1.5, 1.5], [-6.3, 0.80, 9.6], "#C9785A", shape="cylinder"); box([1.36, 0.1, 1.36], [-6.3, 1.56, 9.6], "#4A3426", shape="cylinder")
for i in range(11):
    a = i * 2.4; ln = 3.0 + 0.55 * (i % 4); box([0.42, ln, 0.06], [-6.3 + 0.62 * math.cos(a), 1.5 + ln / 2, 9.6 + 0.45 * math.sin(a)], ("#4E8B57", "#3F7A4B", "#5E9C63")[i % 3], rotX=0.17 * math.sin(a), rotZ=-0.20 * math.cos(a), rotY=a * 0.13, noContact=True)

# ============================================================ the two of them
SX = 2.3; SY, SZC, FY = 1.0, 6.15, 0.12                         # seats; FY: the top of the rug they dance on
dad = Actor(SX, SY, SZC, PI, breathe=0.45, phase=0.7)
mom = Actor(-SX, SY, SZC, PI, breathe=1.0, phase=2.1)
for a, o in ((dad, 0.21), (mom, 0.15)):                         # legs a little apart
    for ch in ("lo", "ro"):
        a.c[ch].k = [(-1e9, o, "step")]
rem = Prop()
REST = np.array([0.0, 1.62, 4.95]); LIE = R.from_euler("y", PI + 0.12)
faces = []
face = lambda c, f, s, e: faces.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
clicks, shakes = [], []


def tap(a, side, n, P, Rr, d=0.17):
    """A press of the button on beat n: the whole arm jabs at the TV and springs back."""
    t = B(n); a.reach(side, t - 0.20, t - 0.09, ang(P + 0.07, Rr)); a.reach(side, t - 0.09, t, ang(P - d, Rr), "in"); a.reach(side, t, t + 0.20, ang(P, Rr)); clicks.append(t)


def aim(x, y, z):
    """An arm stretched out in a world direction."""
    d = np.array([x, y, z], float); d /= np.linalg.norm(d)
    return lambda actor, t, side: actor.torso_point(np.array([1.5 if side == "l" else -1.5, 3.65, 0.0]), t) + 1.92 * d


# ---------- b0: watching TV. Nobody moves; b3: both eyes drop to the remote
for a, l, r_ in ((dad, ang(0.72, -0.02), ang(0.70, 0.04)), (mom, ang(0.78, -0.16), ang(0.78, -0.16))):
    a.h["l"].k = [(-1e9, l, "step")]; a.h["r"].k = [(-1e9, r_, "step")]
dad.keys(-1, "step", lean=-0.07, hp=0.03); mom.keys(-1, "step", lean=-0.04, hp=0.02, hy=0.04)
for a, d in ((mom, 0.0), (dad, 0.05)):
    y, x = a.look(B(3), REST); a.go(B(3) - 0.12 + d, B(3) + 0.16 + d, hy=y * 0.62, hp=x * 0.75, twist=0.10 if a is dad else -0.12)
rem.rest(-1, REST, LIE)

# ---------- b4: the remote. Two hands creep nearer, one beat each, like a stand-off
MH = lambda x, y=0.0, z=0.0: world(-x, 1.94 + y, 4.98 + z)
DH = lambda x, y=0.0, z=0.0: world(x, 1.94 + y, 5.06 + z)
mom.reach("r", B(3.3), B(4) - 0.05, MH(1.35)); dad.reach("l", B(3.4), B(4) - 0.05, DH(1.38))
for a, side, H, ts in ((mom, "r", MH, ((4.5, 1.12), (5.5, 0.92))), (dad, "l", DH, ((5.0, 1.14), (5.75, 0.96)))):
    x0 = 1.35
    for n, x in ts:
        a.reach(side, B(n) - 0.09, B(n) + 0.02, H((x0 + x) / 2, 0.10)); a.reach(side, B(n) + 0.02, B(n) + 0.13, H(x)); x0 = x
mom.go(B(4.4), B(5), tilt=0.05); dad.go(B(4.6), B(5.2), tilt=-0.05)

# ---------- b6: her face, then his
mom.go(B(5.6), B(6) + 0.10, hy=-0.35, hp=0.20); mom.go(B(6.35), B(6.9), hy=-0.30, hp=-0.02, hr=0.14)
dad.go(B(7.0), B(7.5), hy=0.10, hp=0.02); y, x = dad.look(B(8.4), mom.head(B(8.4))); dad.go(B(7.9), B(8.6), hy=y * 0.60, hp=0.0)

# ---------- STEAL 1 (b9.5): mom. Snatch, swoop up, twirl, one leg kicked up, point, click
G1 = B(9.5)
mom.reach("r", B(8.85), B(9.2), world(-1.05, 2.45, 5.0)); mom.reach("r", B(9.2), G1, world(-0.10, 1.86, 5.05), "in")
y, x = mom.look(G1, REST); mom.go(B(8.8), B(9.2), tilt=-0.03, lean=-0.06, hr=0.0); mom.go(B(9.2), G1, tilt=0.20, lean=0.14, twist=0.05, hy=y, hp=0.42)
rem.held(G1, mom, "r", local=(0, -0.2, 0.05), blend=0.14, spin=lambda t: 2 * PI * float(np.interp(t, [G1 + 0.22, B(10.65)], [0, 1])) if t < B(13) else 0.0)
mom.reach("r", G1, G1 + 0.20, ang(1.9, 0.55)); mom.reach("r", G1 + 0.20, B(10.3), ang(2.05, 0.15)); mom.reach("r", B(10.3), B(10.6), ang(1.42, -0.02))
mom.go(G1 + 0.03, B(10.2), tilt=-0.07, lean=-0.10, twist=0.0, hy=0.05, hp=-0.10, hr=-0.10); mom.go(B(10.4), B(10.95), tilt=0.0, lean=-0.04, hy=0.05, hp=0.02, hr=0.08)
mom.go(B(9.7), B(10.15), ll=-0.55, lo=0.05); mom.go(B(10.3), B(10.75), ll=0.0, lo=0.15); mom.go(B(10.5), B(10.8), rl=-0.22); mom.go(B(10.8), B(11), rl=0.0)      # kick, and a stamp on the click
mom.reach("l", B(9.6), B(10.1), ang(1.2, 0.9)); mom.reach("l", B(10.3), B(10.8), ang(0.78, -0.10))
tap(mom, "r", 11, 1.40, -0.02)
dad.go(B(9.5), B(9.9), hy=0.72, hp=0.12); dad.go(B(10.0), B(10.4), hp=-0.02); dad.reach("l", B(9.8), B(10.3), ang(0.75, -0.02)); dad.go(B(10.4), B(10.9), hy=0.0, hp=0.0, tilt=0.0, twist=0.0)

# ---------- STEAL 2 (b11.5): dad. Knocks it out of her fist from below, eyes on the TV, catches it over his head, a leg up
K2, C2T = B(11.5), B(13)
F2 = mom.hand_frame("r", K2)[0]
dad.scoot(B(10.45), B(11.2), SX - 0.35, steps=1)
dad.reach("l", B(10.6), B(11.1), world(F2[0] + 0.55, 1.95, F2[2] + 0.75)); dad.reach("l", B(11.15), K2 + 0.02, world(F2[0] + 0.35, F2[1] - 0.62, F2[2] + 0.35), "in")
dad.go(B(10.6), B(11.1), twist=-0.24, tilt=-0.15, hy=0.10)
dad.reach("l", K2 + 0.02, K2 + 0.18, world(F2[0] + 0.5, F2[1] + 0.05, F2[2] + 0.4), "out"); dad.reach("l", K2 + 0.18, B(12.7), ang(2.60, 0.06))
dad.go(K2 + 0.10, B(12.4), twist=0.0, tilt=0.03, hy=0.0, lean=-0.10); dad.scoot(B(11.85), B(12.75), SX, steps=1)
mom.reach("r", K2, K2 + 0.14, ang(2.0, 0.10), "out"); mom.reach("r", K2 + 0.14, B(12.5), ang(1.50, 0.05)); mom.reach("l", K2 + 0.05, K2 + 0.32, ang(1.5, 0.25))
rem.fly(K2 + 0.02, 3.4, [1, 0.12, 0.25], 2)
rem.held(C2T, dad, "l", local=(0, -0.2, 0.05), blend=0, spin=lambda t: 2 * PI * float(np.interp(t, [C2T + 0.10, B(13.65)], [0, -1])) if t < B(15) else 0.0)
mom.c["hy"].cut(K2); mom.c["hp"].cut(K2)
for k in range(9):                                              # her head follows it up and over to him
    t = K2 + 0.06 + k * 0.085; mom.look_at(t, rem.at(t)[0], "sine", 0.9)
mom.go(K2, K2 + 0.22, lean=-0.14, tilt=0.02); mom.go(B(12.3), B(13), lean=-0.05, twist=-0.20)
dad.reach("l", C2T, C2T + 0.08, ang(2.48, 0.06), "out"); dad.go(B(12.5), C2T, rl=-0.42); dad.go(C2T + 0.05, B(13.6), rl=0.0)
HOLD = world(0.55, 2.30, 4.42); dad.reach("l", C2T + 0.10, B(13.9), HOLD)

# ---------- STEAL 3 (b15): mom, the moment he has it. "What is THAT?!" - points to his right; he looks; she scoots over and picks it out of his fist
PT = aim(0.72, 0.52, -0.62)
mom.go(B(13.0), B(13.45), hy=-0.75, hp=0.06, hr=0.0); mom.reach("r", B(13.1), B(13.45), ang(0.9, -0.1)); mom.reach("r", B(13.5), B(13.9), PT); mom.reach("l", B(13.5), B(13.9), ang(2.0, -0.62))      # arm shot out, the other hand to her mouth
mom.go(B(13.5), B(13.9), lean=0.10, twist=-0.18, tilt=0.05, hy=-1.0, hp=-0.14)
for k in range(2):
    mom.reach("r", B(13.92 + 0.36 * k), B(14.10 + 0.36 * k), aim(0.72, 0.62, -0.62)); mom.reach("r", B(14.10 + 0.36 * k), B(14.28 + 0.36 * k), PT)
dad.go(B(13.95), B(14.55), hy=-1.10, hp=-0.08, twist=-0.10, lean=-0.07, tilt=0.0)
G3 = B(15.1)
mom.scoot(B(14.1), B(14.95), -SX + 0.6, steps=2, out=0.20); mom.go(B(14.3), B(14.7), hy=-0.55, hp=0.12)
tip = rem.at(G3); grab3 = tip[0] + tip[1].apply([0, 0, 0.42])
mom.reach("r", B(14.62), G3 - 0.10, world(grab3[0] - 0.45, grab3[1] + 0.35, grab3[2] + 0.10)); mom.reach("r", G3 - 0.10, G3, world(*grab3))
mom.go(B(14.62), G3, lean=0.22, twist=0.22, tilt=0.12, hy=-0.45, hp=0.16)
rem.held(G3, mom, "r", local=(0, -0.2, 0.05), blend=0.22)
mom.reach("r", G3, G3 + 0.16, world(grab3[0] - 0.75, grab3[1] + 0.75, grab3[2] + 0.05)); mom.reach("l", B(14.4), B(14.9), ang(0.85, -0.05))

# ---------- b15.4: she is up, off the sofa, spins, strikes the pose: click (b17)
MX, MZ = -2.1, 1.7
U0, U1 = B(15.35), B(16.05)


def rise(a, t0, t1, x, z, yaw=None):
    """Off the seat and onto the rug: the body tips forward, the feet come down, up."""
    m, q = (t0 + t1) / 2, t0 + 0.30 * (t1 - t0); a.go(t0, t1, px=x, lo=0.1, ro=0.1, ll=0.0, rl=0.0); a.go(t0, t0 + 0.85 * (t1 - t0), pz=z); a.go(q, t1, sit=0.0); a.go(t0, m, py=1.28); a.go(m, t1, py=FY)      # forward first, the legs come down once they are past the seat
    a.go(t0, m, lean=0.34); a.go(m, t1 + 0.08, lean=0.0)
    for s in "lr":
        a.f[s].k = [(-1e9, under(0.12), "step")]
    if yaw is not None:
        a.go(t0 + 0.06, t1, yaw=yaw)


rise(mom, U0, U1, MX, MZ); mom.go(U0, U1, twist=0.0, tilt=0.0, hy=0.0, hp=0.0, hr=0.0)
mom.reach("r", U0, U1, ang(1.5, 0.3)); mom.reach("l", U0, U1, ang(0.3, 0.5))
mom.spin(B(16.0), B(16.85), 1.0, cross="l"); mom.reach("r", B(16.0), B(16.3), ang(0.95, -0.55)); mom.reach("l", B(16.0), B(16.3), ang(1.0, -0.50))
mom.step("l", B(16.62), B(16.92), under(0.55, -0.10), 0.12); mom.step("r", B(16.62), B(16.90), under(0.35, 0.40), 0.10)                    # lands wide, knee out
mom.reach("r", B(16.5), B(16.8), ang(1.42, 0.0)); mom.reach("l", B(16.5), B(16.92), ang(-0.35, 0.75)); mom.go(B(16.55), B(16.95), lean=-0.10, tilt=0.12, twist=0.22, hp=0.12, hr=-0.14)
tap(mom, "r", 17, 1.46, 0.0)

# ---------- b18: dad presses a button that is not there
dad.reach("l", G3, G3 + 0.16, world(0.62, 2.18, 4.44)); dad.reach("l", G3 + 0.16, G3 + 0.36, HOLD)                                        # his hand never noticed
dad.go(B(16.2), B(17), hy=0.0, hp=0.0, twist=0.0); dad.reach("l", B(16.4), B(17.2), ang(1.38, 0.0))
for n in (18.3, 18.65):
    dad.reach("l", B(n) - 0.10, B(n), ang(1.22, 0.0)); dad.reach("l", B(n), B(n) + 0.12, ang(1.38, 0.0))
y, x = dad.look(B(19), dad.hand_frame("l", B(19))[0]); dad.go(B(18.75), B(19.0), hy=y, hp=x)

# ---------- b17.3: mom's own show on the rug: side to side, one step a beat, the free hand snapping
for i, n in enumerate((19.0, 19.5, 20.0, 20.5, 21.0)):
    s, o, k = ("r", "l", 1) if i % 2 == 0 else ("l", "r", -1)
    mom.step(s, B(n - 0.45), B(n), under(0.45, 0.10), 0.22); mom.step(o, B(n - 0.45), B(n), under(0.02, -0.05), 0.10)
    mom.go(B(n - 0.45), B(n), tilt=-0.13 * k, twist=0.18 * k, hr=0.12 * k, hp=0.03, hy=0.0, rooty=-0.05, px=MX + (0.16 * k if n < 20.9 else 0.1)); mom.go(B(n), B(n + 0.05), rooty=-0.02)
    mom.reach("l", B(n - 0.42), B(n - 0.05), ang(0.55, 1.0) if k > 0 else ang(1.1, 0.55))
OUT = aim(0.74, -0.30, -0.60)                                    # the remote, held out to her side like a hat
mom.hand("r", B(19.5), OUT, "step")                                 # on the cut: her arm stays out of his close-up

# ---------- STEAL 4 (b21.25): dad gets up, turns his back, moonwalks to her and takes it from behind without a look
G4 = B(21.25)
rise(dad, B(19.4), B(20.15), 3.95, 2.75, PI / 2); dad.go(B(19.2), B(19.7), hy=0.0, hp=0.0); dad.reach("l", B(19.4), B(20.1), ang(-0.25, 0.10)); dad.reach("r", B(19.4), B(20.05), ang(0.25, 0.10))
SPOT = mom.hand_frame("r", G4); g4 = rem.at(G4)[0] + np.array([0.42, 0.0, 0.05])
DX4, DZ4 = g4[0] + 1.62, g4[2] + 1.62
dad.go(B(19.4), B(20.05), pz=DZ4)
dad.moonwalk(B(20.15), G4 - 0.02, DX4, n=4); dad.go(B(20.0), B(20.4), lean=0.13, hp=0.10); dad.go(B(20.6), B(21.2), lean=0.04, hp=0.16)
dad.reach("r", B(20.1), B(20.5), ang(2.3, -0.42)); dad.reach("r", B(21.0), B(21.4), ang(0.2, 0.15))                                       # fingers to the brim of a hat he does not have
dad.reach("l", B(20.7), G4, world(*g4)); rem.held(G4, dad, "l", local=(0, -0.2, 0.05), blend=0.18)
dad.reach("l", G4 + 0.05, G4 + 0.20, world(g4[0] + 0.45, g4[1] - 0.10, g4[2] + 0.05))

# ---------- b21.6: he spins to the front, up on his toes: click (b22.5)
DX, DZ = 1.95, 2.0
dad.go(B(21.5), B(22.3), px=DX, pz=DZ, lean=0.0, hp=0.0); dad.spin(B(21.5), B(22.3), yaw=PI + 2 * PI, cross="r")
dad.reach("l", B(21.42), B(21.66), ang(-0.15, 0.55)); dad.reach("l", B(21.66), B(21.98), ang(1.0, -0.50)); dad.reach("r", B(21.55), B(21.85), ang(0.95, -0.55))
for s in "lr":
    dad.step(s, B(22.12), B(22.38), under(-0.12, -0.78), 0.0)                                                                              # toe stand
dad.go(B(22.1), B(22.4), lean=-0.16, hp=0.10); dad.reach("l", B(22.05), B(22.32), ang(1.45, 0.0)); dad.reach("r", B(22.05), B(22.42), ang(-0.30, 0.95)); tap(dad, "l", 22.5, 1.46, 0.0)
y, x = mom.look(B(21.9), mom.hand_frame("r", B(21.4))[0]); mom.go(B(21.4), B(21.7), hy=y, hp=x * 0.8, hr=0.0, tilt=0.0, twist=-0.05)       # nothing in her hand
y, x = mom.look(B(22.6), np.array([DX, 4.7, DZ])); mom.go(B(22.2), B(22.6), hy=y * 0.85, hp=x)
mom.reach("r", B(22.0), B(22.7), ang(0.2, 0.15)); mom.reach("l", B(21.6), B(22.2), ang(0.1, 0.15)); mom.step("l", B(21.4), B(21.8), under(0.14), 0.12); mom.step("r", B(21.8), B(22.2), under(0.14), 0.12)

# ---------- b23.25: she has had enough: turns to the lens, one shoulder, the other
mom.go(B(23.1), B(23.5), hy=0.0, hp=0.14, lean=0.06); mom.reach("l", B(23.1), B(23.5), ang(0.0, 0.55)); mom.reach("r", B(23.1), B(23.5), ang(0.0, 0.55)); mom.go(B(23.6), B(23.8), tilt=0.10, rooty=0.03); mom.go(B(23.8), B(24.0), tilt=-0.08, rooty=0.0); mom.go(B(24.0), B(24.3), tilt=0.0, hy=-0.55, hp=0.02)
for s in "lr":
    dad.step(s, B(23.5), B(23.9), under(0.14, 0.0), 0.0)
dad.go(B(23.5), B(23.9), lean=0.0, hp=0.02); dad.reach("r", B(23.4), B(23.9), ang(0.15, 0.12))

# ---------- STEAL 5 (b25): she kicks it out of his hand
K5 = B(25); KX = -2.95
mom.go(B(24.0), B(24.5), px=KX, pz=1.35, lean=0.0); mom.step("l", B(24.0), B(24.45), planted(KX - 0.75, 1.45), 0.2); mom.step("r", B(24.05), B(24.5), planted(KX + 0.60, 1.55), 0.2)
dad.reach("l", B(23.6), B(24.4), aim(-0.36, -0.15, -0.92)); F5 = rem.at(K5)[0]
mom.reach("r", B(24.2), B(24.6), ang(0.7, 0.4)); mom.reach("r", B(24.7), K5, ang(-0.5, 0.7)); mom.reach("l", B(24.7), K5, ang(1.2, 0.6))
mom.step("l", B(24.55), B(24.75), planted(KX - 0.25, 1.40), 0.1)
mom.step("r", B(24.62), K5, world(F5[0] - 0.55, F5[1] - 0.42, F5[2] + 0.35), 0.0, "in"); mom.step("r", K5 + 0.04, B(25.22), under(0.95, 0.05, 0.25), 0.0, "in")
mom.go(B(24.62), K5, tilt=-0.34, lean=-0.06, twist=0.10, hy=-0.5, hp=0.0); mom.go(K5 + 0.05, B(25.45), tilt=0.0, lean=0.0, twist=0.0, px=-1.95, pz=1.7, hy=0.0); mom.step("l", K5 + 0.05, B(25.45), under(0.05), 0.12)
dad.reach("l", K5, K5 + 0.12, ang(2.0, 0.35), "out"); dad.reach("l", K5 + 0.12, B(25.3), ang(1.6, 0.3))
C5 = B(27); rem.fly(K5, 4.4, [1, 0.2, 0.15], 4)

# ---------- b25.4: it is still up there. Both, in step: spin (b26), kick (b26.5), and he puts up a hand
for a, s in ((dad, 1), (mom, -1)):
    a.go(B(25.05), B(25.35), hp=-0.55); a.go(B(25.36), B(25.6), hp=0.0)
    a.spin(B(25.25), B(26.15), 1.0, cross="r"); a.reach("l", B(25.3), B(25.6), ang(1.0, -0.5)); a.reach("r", B(25.3), B(25.6), ang(0.95, -0.55))
    a.step("l", B(25.95), B(26.12), under(0.12), 0.05); a.step("r", B(25.95), B(26.12), under(0.12), 0.05)
    k, o = ("r", "l") if s > 0 else ("l", "r")                     # the outer legs, a mirror image
    a.step(k, B(26.12), B(26.5), under(0.95, 1.35, 1.05), 0.0); a.step(k, B(26.52), B(26.9), under(0.35, 0.10), 0.0); a.step(o, B(26.6), B(26.9), under(0.30, 0.0), 0.08)
    a.go(B(26.15), B(26.5), lean=-0.20, tilt=0.16 * s, hp=0.10); a.go(B(26.52), B(26.9), lean=0.0, tilt=0.0, hp=-0.45, hy=0.0)
    a.reach("l", B(25.95), B(26.5), ang(1.35, 0.15)); a.reach("r", B(25.95), B(26.5), ang(-0.7, 0.30))
dad.reach("l", B(26.52), C5 - 0.02, ang(2.72, 0.05)); dad.reach("r", B(26.55), B(26.95), ang(0.05, 0.12)); mom.reach("r", B(26.52), B(26.72), ang(0.5, 0.25)); mom.reach("r", B(26.72), C5, ang(2.35, 0.25)); mom.reach("l", B(26.55), B(26.95), ang(0.1, 0.15))
rem.held(C5, dad, "l", local=(0, -0.2, 0.05), blend=0)
dad.reach("l", C5, C5 + 0.09, ang(2.60, 0.05), "out"); y, x = mom.look(C5 + 0.1, rem.at(C5 + 0.05)[0]); mom.go(C5 - 0.02, C5 + 0.16, hy=y * 0.8, hp=max(-0.5, x)); dad.go(C5, B(27.4), hp=0.0)

# ---------- b27.5: he brings it down; her hand is there (b28.25). They notice whose hand that is; face to face
C6 = B(28.25); XF, ZF, E = 1.62, 3.0, 0.50; Q6 = np.array([0.0, 3.62, 1.85])


def tug(t):
    """Where the remote is while both hold it: two little tugs, then still."""
    u = max(0.0, t - C6); return Q6 + np.array([0.13 * math.sin(2 * PI * u / 0.4875) * max(0, 1 - u / 0.62) * min(1, u / 0.1), 0, 0])


BOTH = lambda s: (lambda actor, t, side: tug(t) + np.array([s * E, 0.0, 0.0]))
for a, s, y1 in ((dad, 1, dad.c["yaw"].at(B(27)) + 0.86), (mom, -1, mom.c["yaw"].at(B(27)) - 0.86)):
    a.go(B(27.2), B(28.1), px=s * XF, pz=ZF, yaw=y1)
    c, z_ = math.cos(y1), math.sin(y1); k0, k1 = ("l", "r") if s > 0 else ("r", "l")
    for side, t0, t1 in ((k0, 27.2, 27.65), (k1, 27.6, 28.1)):
        g = 1 if side == "l" else -1; a.step(side, B(t0), B(t1), planted(s * XF + 0.62 * g * c, ZF - 0.62 * g * z_), 0.2)
dad.reach("l", B(27.25), B(27.95), BOTH(1)); mom.reach("r", B(27.3), B(27.8), ang(1.1, 0.3)); mom.reach("r", B(27.85), C6, BOTH(-1), "in"); mom.reach("l", B(27.3), B(28), ang(0.05, 0.12)); dad.reach("r", B(27.4), B(28), ang(0.05, 0.12))
y, x = mom.look(B(28.2), Q6); mom.go(B(27.4), B(27.9), hy=y * 0.8, hp=x * 0.8); y, x = dad.look(B(28.2), Q6); dad.go(B(27.9), B(28.45), hy=y * 0.8, hp=x * 0.8)


def shared(t):
    a, b = dad.hand_frame("l", t)[0], mom.hand_frame("r", t)[0]; x = (a - b) / np.linalg.norm(a - b); y = np.array([0, 1.0, -0.45]); y -= x * (x @ y); y /= np.linalg.norm(y)
    p1, r1 = (a + b) / 2 + 0.06 * y, R.from_matrix(np.column_stack([np.cross(y, x), y, x])); u = min(1.0, (t - B(27.7)) / (C6 - B(27.7)))
    if u >= 1:
        return p1, r1
    u = u * u * (3 - 2 * u); h, q = dad.hand_frame("l", t); r0 = q * R.from_euler("x", PI / 2); p0 = h + q.apply([0, -0.2, 0.05])          # turning in his hand until it lies across
    a = dad.hand_target("l", t); p1 = a - np.array([E, 0, 0]) + 0.06 * np.array([0, 0.91, -0.41]); r1 = R.from_matrix(np.column_stack([np.cross([0, 0.912, -0.41], [1.0, 0, 0]), [0, 0.912, -0.41], [1.0, 0, 0]]))
    return p0 + (p1 - p0) * u, r0 * R.from_rotvec((r0.inv() * r1).as_rotvec() * u)


rem.custom(B(27.7), shared)
y, x = mom.look(B(29), dad.head(B(29))); mom.go(B(28.55), B(28.9), hy=y * 0.45, hp=x); mom.go(B(29.2), B(30.2), hr=0.15, lean=0.03)
y, x = dad.look(B(29.1), mom.head(B(29.1))); dad.go(B(28.75), B(29.2), hy=y * 0.50, hp=x)

# ---------- faces: dad has one
face("mom", "neutral", -1, B(6.5)); face("mom", "smug", B(6.5), B(10.3)); face("mom", "joy", B(10.3), K2 + 0.03); face("mom", "ooh", K2 + 0.03, B(13.2)); face("mom", "evil", B(13.2), B(13.6)); face("mom", "shocked", B(13.6), B(14.35))
face("mom", "evil", B(14.35), B(15.9)); face("mom", "smug", B(15.9), B(20)); face("mom", "joy", B(20), G4 + 0.14); face("mom", "ooh", G4 + 0.14, B(23.45)); face("mom", "angry", B(23.45), K5 - 0.05); face("mom", "evil", K5 - 0.05, B(25.7))
face("mom", "smug", B(25.7), B(26.6)); face("mom", "ooh", B(26.6), B(27.55)); face("mom", "angry", B(27.55), B(28.6)); face("mom", "ooh_pink", B(28.6), B(29.6)); face("mom", "happy_pink", B(29.6), 99)
for t, a_ in ((G1, 0.010), (K2, 0.016), (C2T, 0.012), (G3, 0.008), (B(17), 0.012), (G4, 0.008), (B(22.5), 0.012), (K5, 0.024), (C5, 0.014), (C6, 0.016)):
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
    v = []; t0 = B(27.5)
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

# ============================================================ camera: hard cuts, held by hand
R2 = ["dad", "mom"]
cam = lambda n, pos, target, fov, ease="quad": {"t": round(B(n), 3), "pos": pos, "target": target, "fov": fov, "ease": ease}
EVE = {"keyDir": [0.45, -0.70, 0.35], "key": 0.62, "keyColor": "#FFCB94", "ambient": 0.34, "ambientSky": "#E6CDB4", "ambientGround": "#7A6256", "fill": 0.30, "fillColor": "#FFE6CF", "rimDir": [0.4, -0.35, -0.9], "rim": 0.30, "exposure": 0.98}
S = lambda n, *keys, **kw: {"start": B(n) if n else 0, "camKeys": [cam(*k) for k in keys], "pos": keys[0][1], "target": keys[0][2], "fov": keys[0][3], **kw}
shots = [
    S(0, (0, [0.5, 3.9, -9.0], [0.0, 3.7, 6.0], 62), (4, [0.0, 3.7, -7.6], [0, 3.55, 6.0], 60)),
    S(4, (4, [0.55, 3.5, 1.0], [0.05, 1.95, 5.05], 46), (6, [0.15, 3.2, 1.4], [0, 1.92, 5.05], 42), focus="remote"),
    S(6, (6, [-1.6, 4.5, 1.0], [-2.2, 4.55, 6.1], 42), (7.5, [-1.75, 4.6, 1.4], [-2.23, 4.62, 6.1], 41)),
    S(7.5, (7.5, [1.6, 4.45, 1.4], [2.3, 4.48, 6.1], 42), (9, [1.6, 4.5, 1.9], [2.05, 4.52, 6.1], 40)),
    S(9, (9, [-0.5, 3.4, -6.4], [-0.2, 3.6, 6.1], 60), (11.4, [-0.2, 3.3, -5.8], [-0.1, 3.7, 6.1], 59), (12.4, [0.0, 2.9, -6.4], [0.0, 4.6, 6.1], 63), (13.5, [0.3, 3.3, -5.9], [0.1, 3.9, 6.1], 60)),
    S(13.5, (13.5, [-5.2, 4.7, -4.4], [-0.35, 3.45, 5.6], 57), (15.5, [-4.6, 4.5, -3.8], [-0.45, 3.35, 5.4], 55)),
    S(15.5, (15.5, [0.6, 2.7, -8.7], [-0.9, 3.0, 3.5], 58), (16.9, [-0.2, 2.4, -8.0], [-1.6, 3.1, 1.8], 54), (18, [-0.4, 2.4, -7.4], [-1.65, 3.15, 1.8], 53)),
    S(18, (18, [0.45, 4.0, 0.2], [1.75, 3.95, 6.0], 52), (19.5, [0.6, 4.1, 0.7], [1.8, 4.0, 6.0], 49)),
    S(19.5, (19.5, [1.5, 2.5, -8.6], [0.85, 3.05, 2.4], 68), (20.1, [1.4, 2.5, -8.6], [0.85, 3.05, 2.4], 68), (21.4, [0.2, 2.3, -8.5], [-0.05, 3.05, 2.0], 66), (22.3, [0.0, 2.1, -8.3], [-0.15, 3.1, 2.0], 64), (23.25, [0.1, 2.0, -7.9], [-0.1, 3.1, 2.0], 64)),
    S(23.25, (23.25, [-1.5, 4.2, -4.6], [-1.95, 4.3, 1.7], 46), (24.05, [-1.6, 4.3, -3.9], [-1.95, 4.4, 1.7], 45), (24.5, [-1.9, 4.3, -3.6], [-2.4, 4.4, 1.7], 45)),
    S(24.5, (24.5, [0.4, 1.7, -8.5], [-0.65, 3.0, 1.8], 68), (25.2, [0.3, 1.7, -8.6], [-0.4, 3.5, 1.8], 68), (26.3, [0.0, 1.9, -8.6], [-0.1, 3.3, 1.8], 67), (27.5, [-0.2, 2.2, -8.2], [0.0, 3.7, 1.8], 66)),
    S(27.5, (27.5, [0.7, 3.9, -8.2], [0, 3.9, 2.6], 52), (28.3, [0.5, 3.95, -7.7], [0, 3.9, 2.8], 49), (29.2, [0.3, 4.05, -7.2], [0, 4.1, 3.0], 46), (29.8, [0.2, 4.1, -6.9], [0, 4.15, 3.0], 45), (31 + 0.02 / 0.4875, [-5.1, 4.25, -4.9], [-2.2, 4.25, 3.0], 45, "in"), (31.8, [-6.4, 4.25, -4.85], [-3.5, 4.25, 3.0], 45, "linear")),
]
HAND = 0.85                                                     # how much the hand-held camera moves (studs, roughly)
shots = [{"type": "medium", "move": "static", "handheld": HAND, "sway": 0.10, "follow": False, "focus": "mom", "require": R2, "moveEase": "quad", "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]

# ---------- the TV lights the room: it flickers, and every click changes the channel's colour
CHAN = ["#7FB0FF", "#FF9CC8", "#8CE8C0", "#FFD27A"]
tk, clicks = [], sorted(clicks)
rnd = np.random.default_rng(4); t = 0.0
while t < END:
    ch = CHAN[min(len(CHAN) - 1, sum(c <= t for c in clicks))]; tk.append((t, 0.85 + 0.22 * float(rnd.uniform(-1, 1)), ch)); t += float(rnd.uniform(0.16, 0.34))
for i, c in enumerate(clicks):
    tk = [k for k in tk if not c - 0.03 < k[0] < c + 0.14]; tk += [(c - 0.02, 0.8, CHAN[i]), (c, 1.6, CHAN[i + 1]), (c + 0.13, 0.95, CHAN[i + 1])]
tv = {"pos": [0.0, 5.2, -5.5], "color": CHAN[0], "intensity": 0.9, "range": 22, "keys": [{"t": round(a, 3), "intensity": round(b, 3), "color": c} for a, b, c in sorted(tk)]}

RIG = {"dad": dad.bake(END + 0.1, FPS), "mom": mom.bake(END + 0.1, FPS)}
chars = {"dad": {**cast.dad(), "position": [SX, SY, SZC], "rotationY": PI, "bob": False, "autoWalk": False, "rig": RIG["dad"]},
         "mom": {**cast.mom(), "position": [-SX, SY, SZC], "rotationY": PI, "bob": False, "autoWalk": False, "rig": RIG["mom"]}}
moves = [{"char": c, "t": round(B(n), 3), "pos": [x, FY, z], "yaw": PI, "ease": "step", "faceDir": False} for c, n, x, z in (("mom", 15.5, MX, MZ), ("dad", 19.5, 2.6, 2.6))]     # only tells the engine roughly where they are

script = {
    "fps": FPS, "duration": round(END, 3), "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "music": "song.mp3",
    "propSpecular": 0.03, "title": "Mom and dad backstory", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": moves, "actions": faces, "shots": shots, "shakes": shakes,
    "blurs": [{"start": round(B(30.0), 3), "end": round(B(30.5), 3), "samples": 8, "shutter": 0.012}, {"start": round(B(30.5), 3), "end": 99, "samples": 24, "shutter": 0.012}],
    "environment": {"sky": ["#26345E", "#3A4675"], "ground": "#5A3E28", "groundY": -0.6},
    "lightingOverrides": {**EVE, "shadowDarkness": 0.25, "vignette": 1.9, "bloom": {"threshold": 0.85, "weight": 0.28, "kernel": 64}, "glow": 0.5,
                          "grade": {"globalSaturation": 6, "shadowsHue": 235, "shadowsDensity": 12, "highlightsHue": 36, "highlightsDensity": 12}},
    "lights": HA["lights"] + [tv], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": script["duration"], "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(END), "-af", f"afade=t=out:st={END - 0.12}:d=0.12", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)

# ---------- does every hand get where it should? (distance from the grip to its target at the steals)
for n, a, s, t in (("mom takes", mom, "r", G1), ("dad knocks", dad, "l", K2 + 0.02), ("mom plucks", mom, "r", G3), ("dad takes", dad, "l", G4), ("mom lands", mom, "r", C6), ("dad end", dad, "l", B(30)), ("mom end", mom, "r", B(30))):
    g = a.hand_frame(s, t)[0]; w_ = a.hand_target(s, t); print(f"  {t:6.2f} {n:14s} misses by {np.linalg.norm(g - w_):.2f}   remote {np.linalg.norm(g - rem.at(t)[0]):.2f} away")
print("  kick: foot", np.round(mom.foot_at("r", K5) + 0, 2), "hip-foot", round(float(np.linalg.norm(mom.foot_at("r", K5) - [-0.5, 2, 0])), 2), "remote", np.round(F5, 2))
for n in ("dad", "mom"):                                        # joints that jump in one frame; hips that come off the body; feet through the floor
    v = np.array(RIG[n]["v"]).reshape(-1, 41)
    for nm, o in (("body", 4), ("neck", 9), ("l arm", 16), ("r arm", 23), ("l leg", 30), ("r leg", 37)):
        dg = np.degrees(2 * np.arccos(np.clip(np.abs((v[1:, o:o + 4] * v[:-1, o:o + 4]).sum(1)), 0, 1))); hit = [f"b{((i + 1) / FPS - 0.0425) / 0.4875:.2f} {dg[i]:.0f}deg" for i in np.nonzero(dg > 24)[0]]
        if hit:
            print("  jump:", n, nm, hit[:8])
    dp = np.linalg.norm(np.diff(v[:, :3], axis=0), axis=1); print("  ", n, "fastest body move", round(float(dp.max()), 2), "studs/frame at b", round((dp.argmax() / FPS - 0.0425) / 0.4875, 2))
    for nm, o in (("l hip", 27), ("r hip", 34)):
        g = np.linalg.norm(v[:, o:o + 3], axis=1); hit = np.nonzero(g > 0.5)[0]
        if len(hit):
            print("  hip gap:", n, nm, "max", round(float(g.max()), 2), "b", sorted({round((i / FPS - 0.0425) / 0.4875, 1) for i in hit})[:30])
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| ends {END:.2f}s | clicks", [round(c, 2) for c in clicks])
if bad:
    sys.exit(1)
