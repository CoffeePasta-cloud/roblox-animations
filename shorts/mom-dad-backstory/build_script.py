"""Mom and dad backstory, part 1: two people, one sofa, one TV remote. They steal it from each other, smooth-criminal style, on the sofa and then on the rug,
until both hands land on it.

Music-led, no voice. 123 BPM: beat n is at 0.0425 + 0.4875 n; bars start on 1, 5, 9 ... Hard cuts, on the beats.
  b0   both stare at the TV             b13.5 mom points to his right; he looks; she scoots, plucks it     b21.4 she grabs it too; pull, pull
  b4   the remote, two hands creeping   b15.3 she slides back, click                                       b23   he yanks: she comes along, her feet go from under her
  b6   mom's face / b7.5 dad's          b16   dad clicks an empty hand                                     b25   he catches her (the dip of part 2), b26 the remote falls into his other hand
  b9.5 mom takes it / b11.5 dad pops it out of her hand, catches it over his head (b13)                    b26.2 she blushes
  b17.5 dad gets up, moonwalks past her, takes it behind his back (b19.25), spins, toe stand, click (b20.5)
  b27.2 tug of war, face to face; the camera slides behind the clock (frame covered at b31 = 15.16 s, where part 2 starts in the same pose)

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
from animator import Actor, Prop, Track, ang, body, free, planted, under, world  # noqa: E402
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
    t = B(n); clicks.append(t); t -= 0.045; a.reach(side, t - 0.20, t - 0.09, ang(P + 0.10, Rr)); a.reach(side, t - 0.09, t, ang(P - 1.6 * d, Rr), "in"); a.reach(side, t, t + 0.20, ang(P, Rr))      # keyed early and big: the arm is on a spring


def aim(x, y, z):
    """An arm stretched out in a world direction."""
    d = np.array([x, y, z], float); d /= np.linalg.norm(d)
    return free(lambda actor, t, side: actor.torso_point(np.array([1.5 if side == "l" else -1.5, 3.65, 0.0]), t) + 1.92 * d)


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

# ---------- STEAL 1 (b9.5): mom. Snatch, swoop up, twirl it, point, click
G1 = B(9.5)
mom.reach("r", B(8.85), B(9.2), world(-1.05, 2.45, 5.0)); mom.reach("r", B(9.2), G1, world(-0.10, 1.86, 5.05), "in")
y, x = mom.look(G1, REST); mom.go(B(8.8), B(9.2), tilt=-0.03, lean=-0.06, hr=0.0); mom.go(B(9.2), G1, tilt=0.20, lean=0.14, twist=0.05, hy=y, hp=0.42)
rem.held(G1, mom, "r", local=(0, -0.2, 0.05), blend=0.14, spin=lambda t: 2 * PI * float(np.interp(t, [G1 + 0.22, B(10.65)], [0, 1])) if t < B(13) else 0.0)
mom.reach("r", G1, G1 + 0.20, ang(1.9, 0.55)); mom.reach("r", G1 + 0.20, B(10.3), ang(2.05, 0.15)); mom.reach("r", B(10.3), B(10.6), ang(1.42, -0.02))
mom.go(G1 + 0.03, B(10.2), tilt=-0.07, lean=-0.10, twist=0.0, hy=0.05, hp=-0.10, hr=-0.10); mom.go(B(10.4), B(10.95), tilt=0.0, lean=-0.04, hy=0.05, hp=0.02, hr=0.08)
mom.reach("l", B(9.45), B(9.8), ang(1.70, 0.30)); mom.reach("l", B(9.8), B(10.2), ang(1.70, 0.65)); mom.reach("l", B(10.3), B(10.8), ang(0.78, -0.10))
tap(mom, "r", 11, 1.40, -0.02)
dad.go(B(9.5), B(9.9), hy=0.72, hp=0.12); dad.go(B(10.0), B(10.4), hp=-0.02); dad.reach("l", B(9.8), B(10.3), ang(0.75, -0.02)); dad.go(B(10.4), B(10.9), hy=0.0, hp=0.0, tilt=0.0, twist=0.0)

# ---------- STEAL 2 (b11.5): dad. Knocks it out of her fist from below, eyes on the TV, catches it over his head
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
dad.reach("l", C2T, C2T + 0.08, ang(2.48, 0.06), "out");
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

# ---------- b15.3: she slides back to her place with it: click
mom.scoot(B(15.25), B(15.85), -SX, steps=2); mom.reach("r", G3 + 0.16, B(15.7), ang(1.40, 0.0)); mom.go(B(15.2), B(15.7), lean=-0.05, twist=0.0, tilt=0.0, hy=0.05, hp=0.02, hr=0.10)
tap(mom, "r", 15.92, 1.40, 0.0)

# ---------- b16: dad presses a button that is not there
dad.reach("l", G3, G3 + 0.16, world(0.62, 2.18, 4.44)); dad.reach("l", G3 + 0.16, G3 + 0.36, HOLD)                                        # his hand never noticed
dad.go(B(15.4), B(16), hy=0.0, hp=0.0, twist=0.0); dad.reach("l", B(15.55), B(16.1), ang(1.38, 0.0))
for n in (16.35, 16.7):
    dad.reach("l", B(n) - 0.10, B(n), ang(1.22, 0.0)); dad.reach("l", B(n), B(n) + 0.12, ang(1.38, 0.0))
y, x = dad.look(B(17), dad.hand_frame("l", B(17))[0]); dad.go(B(16.8), B(17.05), hy=y, hp=x)


def rise(a, t0, t1, x, z, yaw=None):
    """Off the seat and onto the rug: the body tips forward, the feet come down, up."""
    m, q = (t0 + t1) / 2, t0 + 0.30 * (t1 - t0); a.go(t0, t1, px=x, lo=0.1, ro=0.1, ll=0.0, rl=0.0); a.go(t0, t0 + 0.85 * (t1 - t0), pz=z); a.go(q, t1, sit=0.0); a.go(t0, m, py=1.28); a.go(m, t1, py=FY)      # forward first, the legs come down once they are past the seat
    a.go(t0, m, lean=0.34); a.go(m, t1 + 0.08, lean=0.0)
    for s in "lr":
        a.f[s].k = [(-1e9, under(0.12), "step")]
    if yaw is not None:
        a.go(t0 + 0.06, t1, yaw=yaw)


# ---------- STEAL 4 (b19.25): dad gets up, turns his back, moonwalks past her and takes it from behind without a look
G4 = B(19.25)
mom.go(B(16.5), B(17.2), hr=0.0, hy=0.0, hp=0.03); g4 = rem.at(G4)[0] + np.array([0.05, 0.05, -0.42])
DX4, DZ4 = g4[0] + 1.62, g4[2] - 1.50
rise(dad, B(17.4), B(18.15), 3.95, DZ4, PI / 2); dad.go(B(17.3), B(17.7), hy=0.0, hp=0.0); dad.reach("l", B(17.4), B(18.1), ang(-0.25, 0.10)); dad.reach("r", B(17.3), B(17.55), ang(1.15, -0.25)); dad.reach("r", B(17.75), B(18.2), ang(0.25, 0.10))
dad.moonwalk(B(18.15), G4 - 0.02, DX4, n=4); dad.go(B(18.0), B(18.4), lean=0.13, hp=0.10); dad.go(B(18.6), B(19.2), lean=0.04, hp=0.16)
dad.reach("l", B(18.1), B(18.5), ang(2.3, -0.42)); dad.reach("l", B(19.0), B(19.4), ang(0.2, 0.15))                                       # fingers to the brim of a hat he does not have
dad.reach("r", B(18.7), G4, world(*g4)); rem.held(G4, dad, "r", local=(0, -0.2, 0.05), blend=0.18)
dad.reach("r", G4 + 0.05, G4 + 0.20, world(g4[0] + 0.45, g4[1] + 0.05, g4[2] - 0.10))
y, x = mom.look(B(19.8), mom.hand_frame("r", B(19.0))[0]); mom.go(B(19.35), B(19.65), hy=y, hp=x * 0.8)                                       # nothing in her hand

# ---------- b19.5: he spins to the front, the remote goes from hand to hand, up on his toes: click (b20.5)
DX, DZ = 1.45, 1.75
dad.go(B(19.5), B(20.3), px=DX, pz=DZ, lean=0.0, hp=0.0); dad.spin(B(19.5), B(20.3), yaw=PI + 2 * PI, cross="r")
dad.reach("r", B(19.42), B(19.72), body(-0.5, 3.1, 1.75)); dad.reach("l", B(19.5), B(19.80), body(0.45, 3.0, 1.75)); rem.held(B(19.86), dad, "l", local=(0, -0.2, 0.05), blend=0.10)
for s in "lr":
    dad.step(s, B(20.12), B(20.38), under(-0.12, -0.78), 0.0)                                                                              # toe stand
dad.go(B(20.1), B(20.4), lean=-0.16, hp=0.10); dad.reach("l", B(20.02), B(20.32), ang(1.45, 0.0)); dad.reach("r", B(20.0), B(20.42), ang(-0.30, 0.95)); tap(dad, "l", 20.5, 1.46, 0.0)

# ---------- TUG 1 (b21.4): she is up and has the other end. He pulls, she pulls; b23: he yanks
# rc: the middle of the remote while both hold it. Each hand stays on its end; bodies are dragged along
FARL, CH = 0.60, 0.50                                              # the hands meet a little to the far side; both are turned a little to the lens
YD, YM = 3 * PI + PI / 2 - CH, PI - PI / 2 + CH                    # face to face
E = 0.50
ZT = 1.6; G5, Y5 = B(21.4), B(23.0)
rc = {"x": Track(0.0), "y": Track(3.42), "z": Track(ZT + FARL)}


def pull(t0, t1, ease="quad", **kw):
    for c, v in kw.items():
        q = rc[c]; v0 = q.at(t0); q.cut(t0); q.add(t0, v0); q.add(t1, v, ease)


END_OF = lambda s: (lambda actor, t, side: np.array([rc["x"].at(t) + s * E, rc["y"].at(t), rc["z"].at(t)]))
rise(mom, B(20.0), B(20.75), -1.95, ZT + 0.5, YM); mom.go(B(20.0), B(20.7), twist=0.0, tilt=0.0, hr=0.0, hp=0.05); mom.reach("l", B(20.0), B(20.7), ang(0.2, 0.3)); mom.reach("r", B(20.0), B(20.8), ang(0.7, 0.2))
mom.go(B(20.75), B(21.3), px=-1.70, pz=ZT); dad.go(B(20.7), B(21.3), px=1.75, pz=ZT, yaw=YD, lean=-0.10, hp=0.0)
for a, s, far in ((dad, 1, "l"), (mom, -1, "r")):
    near = "r" if far == "l" else "l"
    a.step(near, B(20.72), B(21.05), under(0.12, 0.10), 0.12); a.step(far, B(20.95), B(21.3), under(0.15, 0.75), 0.12)                    # braced, the far foot in front
    a.reach(near, B(20.8), B(21.4), ang(-0.35, 0.45))
y, x = mom.look(B(21.4), dad.head(B(21.4))); mom.go(B(20.9), B(21.4), hy=y * 0.4, hp=x); y, x = dad.look(B(21.6), mom.head(B(21.6))); dad.go(B(21.35), B(21.75), hy=y * 0.4, hp=x)
dad.reach("l", B(20.7), B(21.2), END_OF(1)); mom.reach("r", B(20.95), G5, END_OF(-1), "in")


def shared(t0, t1):
    """Held by both: the remote lies between the two fists (t0-t1: it turns in dad's hand until it lies across)."""
    def f(t):
        a, b = dad.hand_frame("l", t)[0], mom.hand_frame("r", t)[0]; u = 1.0 if t >= t1 else (t - t0) / (t1 - t0)
        if u >= 1:
            x = a - b + np.array([1.5, 0, 0]); x /= np.linalg.norm(x); y = np.array([0, 1.0, -0.45]); y -= x * (x @ y); y /= np.linalg.norm(y); return (a + b) / 2 + 0.06 * y, R.from_matrix(np.column_stack([np.cross(y, x), y, x]))
        u = u * u * (3 - 2 * u); h, q = dad.hand_frame("l", t); r0 = q * R.from_euler("x", PI / 2); p0 = h + q.apply([0, -0.2, 0.05]); y = np.array([0, 0.912, -0.41]); x = np.array([1.0, 0, 0])
        p1, r1 = a - E * x + 0.06 * y, R.from_matrix(np.column_stack([np.cross(y, x), y, x])); return p0 + (p1 - p0) * u, r0 * R.from_rotvec((r0.inv() * r1).as_rotvec() * u)
    return f


rem.custom(B(20.95), shared(B(20.95), G5))
strain = lambda n0, n1, dl, ml: (dad.go(B(n0), B(n1), lean=dl), mom.go(B(n0), B(n1), lean=ml))
strain(21.35, 21.65, -0.22, -0.22)
pull(B(21.8), B(22.1), x=0.42); strain(21.8, 22.1, -0.40, -0.02); mom.go(B(21.82), B(22.12), px=-1.32); dad.go(B(21.8), B(22.1), px=1.95)                                          # him
pull(B(22.35), B(22.65), x=-0.36); strain(22.35, 22.65, -0.02, -0.40); mom.go(B(22.35), B(22.65), px=-1.90); dad.go(B(22.37), B(22.67), px=1.38)                                  # her
# b23: one arm, no effort. She flies towards him, two steps to keep up, the remote slips out of her hand and goes up in the air
OFF = B(23.55)
pull(Y5 - 0.02, OFF, "in", x=1.30, y=4.05); dad.go(Y5 - 0.02, OFF, lean=-0.34, px=2.70); mom.go(Y5, B(23.35), lean=0.14)
CZM = 0.95; HX = -0.55                                          # where she falls
mom.go(Y5, OFF, "in", px=HX - 0.55); mom.go(Y5, OFF, pz=CZM + 0.2); mom.go(OFF, B(24.0), "out", px=HX + 0.10, pz=CZM)
mom.step("l", Y5, B(23.32), under(0.10, 0.55), 0.18); mom.step("r", B(23.25), B(23.6), under(0.10, 0.60), 0.18)
S0, C6 = B(23.65), B(25)                                         # her feet shoot out from under her; he has her
mom.step("l", S0, B(24.45), under(0.05, 1.50), 0.45, "out"); mom.step("r", S0 + 0.06, B(24.55), under(0.16, 1.42), 0.28, "out"); mom.go(B(24.0), C6, px=HX)
mom.go(S0, C6 - 0.02, "in", lean=-1.02); mom.go(C6 - 0.02, C6 + 0.16, lean=-0.90); mom.go(C6 + 0.16, C6 + 0.42, lean=-0.95)
dad.reach("l", OFF, OFF + 0.14, ang(2.5, 0.2), "out"); rem.fly(OFF, 4.6, [1, 0.15, 0.1], 5)
mom.reach("r", OFF, B(24.1), ang(2.2, 0.35)); mom.reach("r", B(24.1), B(24.5), ang(1.3, 0.8)); mom.reach("l", OFF, B(24.0), ang(1.2, 0.9)); mom.reach("l", B(24.0), B(24.45), ang(1.5, 1.1))                  # arms going round
mom.go(OFF, B(24.2), hy=0.0, hp=-0.25)
# he is there in one glide: behind her, a knee bent, his left arm under her back
PXD, PZD = -0.35, CZM + 1.95; YC = 3 * PI + 0.30
dad.go(B(23.75), B(24.85), px=PXD, pz=PZD, yaw=YC); dad.go(B(24.2), B(24.95), lean=0.60); dad.go(B(23.75), B(24.2), lean=0.12)
dad.step("l", B(23.75), B(24.35), planted(0.6, PZD - 0.1), 0.0); dad.step("r", B(23.95), B(24.6), under(0.45, -0.55), 0.0); dad.step("l", B(24.4), B(24.9), under(0.55, 0.45), 0.0)
BACK = lambda actor, t, side: mom.torso_point(np.array([-0.15, 2.75, -0.72]), t)
dad.reach("l", B(23.95), B(24.45), ang(0.7, 0.35)); dad.reach("l", B(24.45), C6 - 0.02, BACK); dad.reach("r", B(23.8), B(24.5), ang(0.2, 0.6))
mom.reach("r", B(24.6), C6 + 0.10, lambda actor, t, side: dad.torso_point(np.array([1.15, 4.05, 0.62]), t)); mom.reach("l", B(24.5), B(24.85), ang(0.4, 1.2)); mom.reach("l", B(24.85), C6 + 0.25, lambda actor, t, side: mom.torso_point(np.array([1.5, 3.65, 0]), t) + np.array([-0.75, -1.72 + 0.10 * math.sin(4 * t), -0.35]))      # one arm round his neck, the other hangs
y, x = dad.look(C6, mom.head(C6)); dad.go(B(24.2), B(24.8), hy=y * 0.7, hp=x * 0.7)
y, x = mom.look(B(25.5), dad.head(B(25.5))); mom.go(B(24.6), B(25.3), hy=y * 0.15, hp=x * 0.4)
# b26: the remote comes down into his other hand. He does not look
C7 = B(26); dad.go(B(25.5), B(25.85), hy=0.0, hp=0.0); dad.reach("r", B(25.35), C7 - 0.04, ang(2.75, 0.25)); rem.held(C7, dad, "r", local=(0, -0.2, 0.05), blend=0); dad.reach("r", C7, C7 + 0.09, ang(2.55, 0.25), "out")

# ---------- b26.2: her face, his face
y, x = dad.look(B(27), mom.head(B(27))); dad.go(B(26.4), B(26.8), hy=y * 0.75, hp=x * 0.75); mom.go(B(26.35), B(26.8), hy=0.10, hp=0.0, hr=0.12)

# ---------- TUG 2 (b27.2, a hard cut): on their feet, both ends taken, a tug of war; the last pull holds: this is the pose part 2 starts in
T2 = B(27.2); J2 = T2 - 0.002; ZF = 3.0
dad.hard_cut(T2); mom.hard_cut(T2)
for ch, v in (("x", 0.0), ("y", 3.42), ("z", ZF + FARL)):
    pull(J2, T2, "step", **{ch: v})
for a, s, far, yw in ((dad, 1, "l", YD), (mom, -1, "r", YM)):
    near = "r" if far == "l" else "l"
    a.go(J2, T2, "step", px=s * 1.75, pz=ZF, yaw=yw, lean=-0.25, twist=0.0, tilt=0.0, hy=0.0, hp=0.0, hr=0.0, rooty=0.0)
    a.step(far, J2, T2, under(0.15, 0.75), 0.0, "step"); a.step(near, J2, T2, under(0.12, 0.10), 0.0, "step"); a.reach(far, J2, T2, END_OF(s), "step"); a.reach(near, J2, T2, ang(-0.35, 0.45), "step")
    b = mom if a is dad else dad
    y, x = a.look(T2 + 0.01, b.head(T2 + 0.01)); a.go(J2, T2, "step", hy=y * 0.4, hp=x * 0.9)
rem.custom(T2, shared(T2 - 1, T2))
for n0, n1, x_, dl, ml, pd, pm in ((27.35, 27.75, 0.48, -0.46, -0.02, 1.98, -1.28), (27.95, 28.35, -0.48, -0.02, -0.46, 1.28, -1.98), (28.55, 28.95, 0.36, -0.42, -0.08, 1.92, -1.42), (29.1, 29.45, -0.30, -0.10, -0.42, 1.45, -1.90), (29.6, 30.1, 0.0, -0.30, -0.30, 1.75, -1.75)):
    pull(B(n0), B(n1), x=x_); strain(n0, n1, dl, ml); dad.go(B(n0) + 0.01, B(n1) + 0.01, px=pd); mom.go(B(n0) + 0.01, B(n1) + 0.01, px=pm)
    mom.go(B(n0), B(n1), tilt=0.05 if x_ > 0 else -0.05 if x_ < 0 else 0.0); mom.reach("l", B(n0), B(n1), ang(-0.35 - 0.25 * (x_ < 0), 0.45 + 0.25 * (x_ > 0)))

# ---------- faces: dad has one
face("mom", "neutral", -1, B(6.5)); face("mom", "smug", B(6.5), B(10.3)); face("mom", "joy", B(10.3), K2 + 0.03); face("mom", "ooh", K2 + 0.03, B(13.2)); face("mom", "evil", B(13.2), B(13.6)); face("mom", "shocked", B(13.6), B(14.35))
face("mom", "evil", B(14.35), B(15.6)); face("mom", "joy", B(15.6), G4 + 0.14); face("mom", "ooh", G4 + 0.14, B(20.1)); face("mom", "angry", B(20.1), Y5 + 0.05); face("mom", "shocked", Y5 + 0.05, C6 + 0.10)
face("mom", "ooh_pink", C6 + 0.10, B(26.6)); face("mom", "shy", B(26.6), T2); face("mom", "angry", T2, B(29.6)); face("mom", "happy_pink", B(29.6), 99)
for t, a_ in ((G1, 0.010), (K2, 0.016), (C2T, 0.012), (G3, 0.008), (G4, 0.008), (B(20.5), 0.012), (G5, 0.010), (Y5 + 0.1, 0.016), (C6, 0.024), (C7, 0.010), (B(27.6), 0.012), (B(28.2), 0.012), (B(28.8), 0.012)):
    shakes.append({"t": round(t, 3), "amp": a_, "len": 0.34, "freq": 15})

# ============================================================ the clock the camera slides behind (only in the last shot), a dark bookcase beside it
CX, CZ, CSHOW = -3.3, -2.75, [round(B(29.4), 3), 999]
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
    S(16, (16, [0.45, 4.0, 0.2], [1.75, 3.95, 6.0], 52), (17.4, [0.6, 4.1, 0.7], [1.8, 4.0, 6.0], 49)),
    S(17.4, (17.4, [1.35, 2.7, -8.6], [1.3, 3.05, 3.4], 73), (18.2, [1.35, 2.7, -8.6], [1.3, 3.05, 3.4], 73), (19.4, [0.1, 2.5, -8.4], [-0.15, 3.05, 3.4], 62), (20.3, [0.0, 2.3, -8.2], [-0.1, 3.1, 2.0], 62), (20.95, [0.0, 2.2, -8.0], [-0.1, 3.1, 2.0], 62)),
    S(20.95, (20.95, [0.5, 3.4, -8.5], [-0.05, 3.5, 1.6], 58), (22.9, [0.2, 3.4, -8.2], [0.0, 3.5, 1.6], 58)),
    S(22.9, (22.9, [0.2, 2.5, -8.6], [0.1, 3.4, 1.3], 60), (23.6, [0.2, 2.5, -8.6], [0.2, 3.4, 1.3], 60), (24.9, [-0.9, 2.6, -8.3], [-1.05, 2.8, 1.5], 57), (26.2, [-1.0, 2.8, -7.6], [-1.15, 2.95, 1.5], 56)),
    S(26.2, (26.2, [0.3, 5.0, -3.6], [-2.0, 3.45, 1.6], 48), (27.2, [0.0, 4.9, -3.1], [-2.05, 3.5, 1.6], 45)),
    S(27.2, (27.2, [0.05, 3.9, -8.6], [-0.15, 3.9, 3.0], 56), (29.5, [0.0, 4.0, -8.5], [-0.15, 4.0, 3.0], 55), (31 + 0.02 / 0.4875, [-5.65, 4.12, -5.0], [-2.8, 4.12, 3.0], 46, "in"), (31.8, [-6.9, 4.12, -4.95], [-4.0, 4.12, 3.0], 46, "linear")),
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
moves = [{"char": c, "t": round(B(n), 3), "pos": [x, FY, z], "yaw": PI, "ease": "step", "faceDir": False} for c, n, x, z in (("mom", 20.2, -1.9, 1.6), ("dad", 17.5, 2.0, 2.4))]     # only tells the engine roughly where they are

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
for n, a, s, t in (("mom takes", mom, "r", G1), ("dad knocks", dad, "l", K2 + 0.02), ("mom plucks", mom, "r", G3), ("dad takes", dad, "r", G4), ("mom grabs", mom, "r", G5), ("dad's end", dad, "l", G5), ("yank mom", mom, "r", B(23.4)), ("yank dad", dad, "l", B(23.4)), ("he has her", dad, "l", C6), ("tug mom", mom, "r", B(28)), ("tug dad", dad, "l", B(28)), ("dad end", dad, "l", B(30.5)), ("mom end", mom, "r", B(30.5))):
    g = a.hand_frame(s, t)[0]; w_ = a.hand_target(s, t); print(f"  {t:6.2f} {n:14s} misses by {np.linalg.norm(g - w_):.2f}   remote {np.linalg.norm(g - rem.at(t)[0]):.2f} away")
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
