"""Mom and dad backstory, part 1: two people, one sofa, one TV remote. They steal it from each other, smooth-criminal style, on the sofa and then on the rug,
until both hands land on it.

Music-led, no voice. 123 BPM: beat n is at 0.0425 + 0.4875 n; bars start on 1, 5, 9 ... Hard cuts, on the beats.
  b0   both stare at the TV             b13.6 mom points past his face to his right; he looks               b23.4 she grabs it too; pull, pull
  b4   the remote, two hands creeping   b16.2 she plucks it, b16.4 slides back, click                        b25   he yanks: she comes along, her feet go from under her
  b6   mom's face / b7.5 dad's          b17.5 dad clicks an empty hand                                       b27   he catches her (dip.py), b28 the remote falls into his other hand
  b9.5 mom takes it / b11.5 dad pops it out of her hand, catches it over his head (b13)                      b28.2 she smiles up at him, eyes closed, blushing
  b19.5 dad gets up, a travelling spin, a long side slide, takes it behind his back (b21.25), spins, toe stand, click (b22.5)
  b29.2 they stay like that; the camera slides behind the clock (frame covered at b31 = 15.16 s, where part 2 starts in the same pose)
In the code B(n) is n up to 14 and n + 2 after that.

Run: .venv/bin/python shorts/mom-dad-backstory/build_script.py && scripts/render-parallel.sh shorts/mom-dad-backstory"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "tools")]
import dip  # noqa: E402
import home_set  # noqa: E402
from orbit_camera import damped, keyed  # noqa: E402
from animator import Actor, Prop, Track, ang, body, free, planted, under, world  # noqa: E402
from characters import cast  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
BG = lambda n: 0.0425 + 0.4875 * n                               # the beats of the song
B = lambda n: BG(n if n < 14.05 else n + 2)                      # the beats of the story: the pointing and the button that is not there (b13-19) got two beats more than they were written for, everything after them comes two later
FPS = 60
END = BG(31) + 0.05                                              # the frame is black behind the clock from b31 on

PROPS = list(home_set.PROPS); HA = home_set.HA; SZ = 6.0         # the room, the small sofa, the carpet


def box(size, pos, color=None, **kw):
    p = {"size": list(size), "pos": list(pos), **({"color": color} if color else {}), **kw}; PROPS.append(p); return p


# ============================================================ the two of them
SX = 2.3; SY, SZC, FY = 1.0, 6.15, 0.12                         # seats; FY: the top of the rug they dance on
dad = Actor(SX, SY, SZC, PI, **dip.BREATH["dad"])
mom = Actor(-SX, SY, SZC, PI, **dip.BREATH["mom"])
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
dad.reach("l", B(10.6), B(11.1), world(F2[0] + 1.00, 1.90, F2[2] + 0.10)); dad.reach("l", B(11.15), K2 + 0.02, world(F2[0] + 0.62, F2[1] - 0.42, F2[2] - 0.48), "in")
dad.go(B(10.6), B(11.1), twist=-0.20, tilt=-0.05, lean=0.32, hy=0.10)
dad.reach("l", K2 + 0.02, K2 + 0.18, world(F2[0] + 0.95, F2[1] + 0.35, F2[2] - 0.35), "out"); dad.reach("l", K2 + 0.18, B(12.7), ang(2.60, 0.06))
dad.go(K2 + 0.10, B(12.4), twist=0.0, tilt=0.03, hy=0.0, lean=-0.10); dad.scoot(B(11.85), B(12.75), SX, steps=1)
mom.reach("r", K2, K2 + 0.14, ang(2.0, 0.10), "out"); mom.reach("r", K2 + 0.14, B(12.5), ang(1.50, 0.05)); mom.reach("l", K2 + 0.05, K2 + 0.32, ang(1.5, 0.25))
rem.fly(K2 + 0.02, 3.4, [1, 0.12, 0.25], 2)
rem.held(C2T, dad, "l", local=(0, -0.2, 0.05), blend=0, spin=lambda t: 2 * PI * float(np.interp(t, [C2T + 0.10, B(13.65)], [0, -1])) if t < B(15) else 0.0)
mom.c["hy"].cut(K2); mom.c["hp"].cut(K2)
for k in range(9):                                              # her head follows it up and over to him
    t = K2 + 0.06 + k * 0.085; mom.look_at(t, rem.at(t)[0], "sine", 0.9)
mom.go(K2, K2 + 0.22, lean=-0.14, tilt=0.02); mom.go(B(12.3), B(13), lean=-0.05, twist=-0.20)
dad.reach("l", C2T, C2T + 0.08, ang(2.48, 0.06), "out");
HOLD = world(1.22, 2.42, 4.46); dad.reach("l", C2T + 0.08, BG(13.62), HOLD)

# ---------- STEAL 3 (b16.2): mom, the moment he has it. "What is THAT?!" - points past his face to his right (her arm in front of him, clear of his: tools/touch.py); he looks; she picks it out of his fist
PT, PT2 = aim(0.72, 0.40, -0.66), aim(0.68, 0.56, -0.66)
mom.scoot(BG(12.95), BG(13.5), -2.12, steps=1, out=0.25); mom.go(BG(12.9), BG(13.2), hy=-0.80, hp=0.04, hr=0.0); mom.reach("r", BG(12.95), BG(13.5), ang(1.5, -0.25)); mom.reach("r", BG(13.55), BG(13.88), PT, "outBack"); mom.reach("l", BG(13.2), BG(13.6), ang(2.0, -0.62))      # the arm shoots out and stays, the other hand to her mouth
mom.go(BG(13.4), BG(13.8), lean=0.20, twist=0.26, tilt=0.10, hy=-0.95, hp=-0.06)
for n in (14.25, 14.85):                                           # there! there!
    mom.reach("r", BG(n), BG(n + 0.2), PT2); mom.reach("r", BG(n + 0.2), BG(n + 0.42), PT, "in")
dad.go(BG(14.25), BG(14.75), hy=-1.15, hp=-0.06, twist=-0.03, lean=-0.07, tilt=0.0)
G3 = BG(16.2); HIGH = world(1.42, 2.95, 4.40); dad.reach("l", BG(15.0), BG(15.8), HIGH)      # turned away, his hand drifts up
mom.go(BG(15.45), BG(15.75), hy=-0.50, hp=0.20)
tip = rem.at(G3); grab3 = tip[0] + tip[1].apply([0, 0, 0.66])
mom.reach("r", BG(15.6), G3 - 0.10, world(grab3[0] - 0.50, grab3[1] + 0.95, grab3[2] - 0.45)); mom.reach("r", G3 - 0.10, G3, world(grab3[0] - 0.30, grab3[1] + 0.12, grab3[2] - 0.22))
mom.scoot(BG(15.5), BG(16.0), -1.62, steps=1, out=0.15); mom.go(BG(15.5), G3, lean=0.50, twist=0.30, tilt=0.12, hy=-0.45, hp=0.16)
rem.held(G3, mom, "r", local=(0, -0.2, 0.05), blend=0.22)
mom.reach("r", G3, G3 + 0.16, world(grab3[0] - 0.75, grab3[1] + 0.95, grab3[2] - 0.35)); mom.reach("l", BG(15.5), BG(16.0), ang(0.85, -0.05))

# ---------- b16.4: she slides back to her place with it: click (b17.05)
mom.scoot(BG(16.4), BG(16.9), -SX, steps=1); mom.reach("r", G3 + 0.16, BG(16.85), ang(1.40, 0.0)); mom.go(BG(16.35), BG(16.85), lean=-0.05, twist=0.0, tilt=0.0, hy=0.05, hp=0.02, hr=0.10)
tap(mom, "r", 15.05, 1.40, 0.0)                                  # B(15.05) = b17.05

# ---------- b17: dad presses a button that is not there. Again. Again
dad.reach("l", G3, G3 + 0.16, world(1.46, 2.83, 4.42)); dad.reach("l", G3 + 0.16, G3 + 0.36, HIGH)                                        # his hand never noticed
dad.go(BG(16.7), BG(17.2), hy=0.0, hp=0.0, twist=0.0); dad.reach("l", BG(16.85), BG(17.25), ang(1.38, 0.0))
for n in (17.55, 17.9, 18.25):
    dad.reach("l", BG(n) - 0.10, BG(n), ang(1.22, 0.0)); dad.reach("l", BG(n), BG(n) + 0.12, ang(1.38, 0.0))
y, x = dad.look(BG(18.9), dad.hand_frame("l", BG(18.9))[0]); dad.go(BG(18.6), BG(18.85), hy=y, hp=x)


def rise(a, t0, t1, x, z, yaw=None):
    """Off the seat and onto the rug: the body tips forward, the feet come down, up."""
    m, q = (t0 + t1) / 2, t0 + 0.30 * (t1 - t0); a.go(t0, t1, px=x, lo=0.1, ro=0.1, ll=0.0, rl=0.0); a.go(t0, t0 + 0.85 * (t1 - t0), pz=z); a.go(q, t1, sit=0.0); a.go(t0, m, py=1.28); a.go(m, t1, py=FY)      # forward first, the legs come down once they are past the seat
    a.go(t0, m, lean=0.34); a.go(m, t1 + 0.08, lean=0.0)
    for s in "lr":
        a.f[s].k = [(-1e9, under(0.12), "step")]
    if yaw is not None:
        a.go(t0 + 0.06, t1, yaw=yaw)


# ---------- STEAL 4 (b19.25): dad gets up, one travelling spin, drops into a long side slide up to her and takes it behind his back without a look
G4 = B(19.25)
mom.go(BG(18.5), BG(19.2), hr=0.0, hy=0.0, hp=0.03); g4 = rem.at(G4)[0] + np.array([0.05, 0.05, -0.42])
DX4, DZ4 = 1.80, g4[2] - 0.95
rise(dad, B(17.4), B(18.05), 4.15, DZ4, PI); dad.go(B(17.3), B(17.7), hy=0.0, hp=0.0); dad.reach("l", B(17.4), B(18.0), ang(-0.25, 0.15)); dad.reach("r", B(17.3), B(17.55), ang(1.15, -0.25)); dad.reach("r", B(17.75), B(18.1), ang(0.25, 0.20))
dad.go(B(18.05), B(18.62), px=3.05); dad.spin(B(18.05), B(18.62), yaw=PI + 2 * PI, cross="r")                                             # round once, arms in
dad.reach("l", B(18.0), B(18.2), ang(1.0, -0.62)); dad.reach("r", B(18.0), B(18.2), ang(1.0, -0.62))
dad.step("l", B(18.55), B(19.0), planted(DX4 - 1.45, DZ4 - 0.15), 0.0, "out"); dad.step("r", B(18.72), B(19.1), planted(DX4 + 1.15, DZ4 + 0.10), 0.0)      # the slide: one leg long, the other bent under him, the carpet does the rest
dad.go(B(18.58), G4 - 0.02, px=DX4); dad.go(B(18.58), B(19.05), tilt=0.16, lean=0.06); dad.reach("r", B(18.55), B(19.0), ang(0.55, 1.35))
dad.go(B(18.7), B(19.1), hy=0.55, hp=0.05)                                                                                                     # he looks the other way
dad.reach("l", B(18.62), G4, world(*g4)); rem.held(G4, dad, "l", local=(0, -0.2, 0.05), blend=0.18)
dad.reach("l", G4 + 0.05, G4 + 0.20, world(g4[0] + 0.55, g4[1] + 0.05, g4[2] - 0.15))
y, x = mom.look(B(19.8), mom.hand_frame("r", B(19.0))[0]); mom.go(B(19.35), B(19.65), hy=y, hp=x * 0.8)                                       # nothing in her hand

# ---------- b19.5: he spins to the front, the remote close to his chest, up on his toes: click (b20.5)
DX, DZ = 1.45, 1.75
dad.go(B(19.5), B(20.3), px=DX, pz=DZ, lean=0.0, hp=0.0, tilt=0.0); dad.spin(B(19.5), B(20.3), yaw=PI + 4 * PI, cross="r")
dad.reach("r", B(19.42), B(19.72), ang(1.0, -0.62)); dad.reach("l", B(19.5), B(19.80), ang(1.05, -0.45))
for s in "lr":
    dad.step(s, B(20.12), B(20.38), under(-0.12, -0.78), 0.0)                                                                              # toe stand
dad.go(B(20.1), B(20.4), lean=-0.16, hp=0.10); dad.reach("l", B(20.02), B(20.32), ang(1.45, 0.0)); dad.reach("r", B(20.0), B(20.42), ang(-0.30, 0.95)); tap(dad, "l", 20.5, 1.46, 0.0)

# ---------- TUG 1 (b21.4): she is up and has the other end. He pulls, she pulls; b23: he yanks
# rc: the middle of the remote while both hold it. Each hand stays on its end; bodies are dragged along
FARL, CH = 0.60, 0.50                                              # the hands meet a little to the far side; both are turned a little to the lens
YD, YM = 5 * PI + PI / 2 - CH, PI - PI / 2 + CH                    # face to face
E = 0.50
ZT = 1.6; G5, Y5 = B(21.4), B(23.0)
rc = {"x": Track(0.0), "y": Track(3.42), "z": Track(ZT + FARL)}


def pull(t0, t1, ease="quad", **kw):
    for c, v in kw.items():
        q = rc[c]; v0 = q.at(t0); q.cut(t0); q.add(t0, v0); q.add(t1, v, ease)


END_OF = lambda s: (lambda actor, t, side: np.array([rc["x"].at(t) + s * E, rc["y"].at(t), rc["z"].at(t)]))
rise(mom, B(20.0), B(20.75), -1.95, ZT + 0.5, YM); mom.go(B(20.0), B(20.7), twist=0.0, tilt=0.0, hr=0.0, hp=0.05); mom.reach("l", B(20.0), B(20.7), ang(0.2, 0.3)); mom.reach("r", B(20.0), B(20.7), ang(0.25, -0.05))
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
CZM = dip.MOM["pz"]; HX = dip.MOM["px"]                                          # where she falls
mom.go(Y5, OFF, "in", px=HX - 0.55); mom.go(Y5, OFF, pz=CZM + 0.2); mom.go(OFF, B(24.0), "out", px=HX + 0.10, pz=CZM)
mom.step("l", Y5, B(23.32), under(0.10, 0.55), 0.18); mom.step("r", B(23.25), B(23.6), under(0.10, 0.60), 0.18)
S0, C6 = B(23.65), B(25)                                         # her feet shoot out from under her; he has her
mom.step("l", S0, B(24.45), under(0.05, 1.50), 0.45, "out"); mom.step("r", S0 + 0.06, B(24.55), under(0.16, 1.42), 0.28, "out"); mom.go(B(24.0), C6, px=HX)
mom.go(S0, C6 - 0.02, "in", lean=dip.MOM_BODY["lean"] - 0.07); mom.go(C6 - 0.02, C6 + 0.16, lean=dip.MOM_BODY["lean"] + 0.05); mom.go(C6 + 0.16, C6 + 0.42, lean=dip.MOM_BODY["lean"]); mom.go(B(24.0), C6, yaw=dip.MOM["yaw"])
dad.reach("l", OFF, OFF + 0.14, ang(2.5, 0.2), "out"); rem.fly(OFF, 4.6, [1, 0.15, 0.1], 5)
mom.reach("r", OFF, B(23.95), ang(0.30, -0.10)); mom.reach("l", OFF, B(24.0), ang(1.2, 0.9)); mom.reach("l", B(24.0), B(24.45), ang(1.5, 1.1))                  # arms going round
mom.go(OFF, B(24.2), hy=0.0, hp=-0.25)
# he is there in one glide: behind her, a knee bent, his left arm under her back
PXD, PZD, YC = dip.DAD["px"], dip.DAD["pz"], 4 * PI + dip.DAD["yaw"]; POSE = dip.arms(dad, mom)
dad.go(B(23.75), B(24.85), px=PXD, pz=PZD, yaw=YC); dad.go(B(23.75), B(24.2), lean=0.12); dad.go(B(24.2), B(24.95), lean=dip.DAD_BODY["lean"])
dad.step("l", B(23.75), B(24.35), planted(0.6, PZD - 0.1), 0.0); dad.step("r", B(23.95), B(24.6), dip.DAD_FEET["r"], 0.0); dad.step("l", B(24.4), B(24.9), dip.DAD_FEET["l"], 0.0)
dad.reach("l", B(23.80), B(24.40), ang(0.5, 0.95)); dad.reach("l", B(24.45), C6 - 0.02, POSE[dad, "l"]); dad.reach("r", B(23.8), B(24.5), ang(0.2, 0.6))
mom.reach("r", B(24.0), B(24.8), POSE[mom, "r"]); mom.reach("l", B(24.5), B(24.85), ang(0.4, 1.2)); mom.reach("l", B(24.85), C6 + 0.25, POSE[mom, "l"])      # the far arm down behind her, the near one hangs
y, x = dad.look(C6, mom.head(C6)); dad.go(B(24.2), B(24.8), hy=y * 0.7, hp=x * 0.7)
D, M = dip.DAD_BODY, dip.MOM_BODY; mom.go(B(24.6), B(25.4), hy=M["hy"], hp=M["hp"], hr=M["hr"], tilt=0.0, twist=0.0)
# b26: the remote comes down into his other hand. He does not look. Then nothing moves any more but their breath: this pose goes through the clock into the past
C7 = B(26); dad.go(B(25.4), B(25.8), hy=0.0, hp=0.0); dad.reach("r", B(25.35), C7 - 0.04, ang(2.62, 0.30)); rem.held(C7, dad, "r", local=(0, -0.2, 0.05), blend=0); dad.reach("r", C7, C7 + 0.12, POSE[dad, "r"], "out")
dad.go(B(26.25), B(26.8), hy=D["hy"], hp=D["hp"], hr=D["hr"]); dad.go(B(24.2), B(24.95), tilt=D["tilt"], twist=D["twist"])
print('  heads', np.round(dad.head(B(27)),2), np.round(mom.head(B(27)),2)); print("  look: dad at mom", np.round(dad.look(B(27), mom.head(B(27))), 2), " mom at dad", np.round(mom.look(B(27), dad.head(B(27))), 2))

# ---------- faces: dad has one
face("mom", "neutral", -1, B(6.5)); face("mom", "smug", B(6.5), B(10.3)); face("mom", "joy", B(10.3), K2 + 0.03); face("mom", "ooh", K2 + 0.03, B(13.2)); face("mom", "shocked", B(13.2), BG(15.45))
face("mom", "evil", BG(15.45), BG(16.85)); face("mom", "joy", BG(16.85), G4 + 0.14); face("mom", "ooh", G4 + 0.14, B(20.1)); face("mom", "angry", B(20.1), Y5 + 0.05); face("mom", "shocked", Y5 + 0.05, C6 + 0.10)
face("mom", "happy_pink", C6 + 0.10, 99)                       # caught: she smiles up at him, eyes closed, blushing
for t, a_ in ((G1, 0.010), (K2, 0.016), (C2T, 0.012), (G3, 0.008), (G4, 0.008), (B(20.5), 0.012), (G5, 0.010), (Y5 + 0.1, 0.016), (C6, 0.024), (C7, 0.010)):
    shakes.append({"t": round(t, 3), "amp": a_, "len": 0.34, "freq": 15})

# ============================================================ the clock the camera slides behind (only in the last shot), a dark bookcase beside it
CX, CZ, CSHOW = -3.95, -2.75, [round(BG(29.4), 3), 999]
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
    v = []; t0 = BG(27.5)
    for i in range(int((END + 0.2 - t0) * 60)):
        a = 0.9 + rate * (i / 60) * (0.4 + 0.6 * min(1, i / 60)); q = R.from_euler("z", a).as_quat(); c = [CX - ln / 2 * math.sin(a) * 0.8, 4.35 + ln / 2 * math.cos(a) * 0.8, CZ + z]; v += [round(float(k), 4) for k in (*c, *q)]
    box([w, ln, 0.02], v[:3], "#2B1A10", show=CSHOW, noCollide=True, noContact=True, noShadow=True, bake={"t0": round(t0, 4), "fps": 60, "v": v})

solid = [p for p in PROPS if "model" not in p and "bake" not in p and "decal" not in p]
bad = zfight_check(solid)
for a_, b_, d, _ in bad[:10]:
    print(f"[z-fight] {solid[a_]['size']}@{solid[a_]['pos']} vs {solid[b_]['size']}@{solid[b_]['pos']} gap {d}")
print(f"[z-fight] {len(bad)} pairs, {len(PROPS)} props")

rb = rem.bake(END + 0.1, FPS)
PROPS.append(home_set.remote(rb))

# ============================================================ camera: hard cuts, held by hand
R2 = ["dad", "mom"]; CAM0 = dip.cam((0, 0, 0))                    # CAM0: the match-cut camera, part 2 has the same one
cam = lambda n, pos, target, fov, ease="quad": {"t": round(B(n), 3), "pos": pos, "target": target, "fov": fov, "ease": ease}
S = lambda n, *keys, **kw: {"start": B(n) if n else 0, "camKeys": [cam(*k) for k in keys], "pos": keys[0][1], "target": keys[0][2], "fov": keys[0][3], **kw}
SB = lambda n, *keys, **kw: {"start": BG(n), "camKeys": [{**cam(0, *k[1:]), "t": BG(k[0])} for k in keys], "pos": keys[0][1], "target": keys[0][2], "fov": keys[0][3], **kw}      # song beats
shots = [
    S(0, (0, [0.5, 3.9, -9.0], [0.0, 3.7, 6.0], 62), (4, [0.0, 3.7, -7.6], [0, 3.55, 6.0], 60)),
    S(4, (4, [0.55, 3.5, 1.0], [0.05, 1.95, 5.05], 46), (6, [0.15, 3.2, 1.4], [0, 1.92, 5.05], 42), focus="remote"),
    S(6, (6, [-1.6, 4.5, 1.0], [-2.2, 4.55, 6.1], 42), (7.5, [-1.75, 4.6, 1.4], [-2.23, 4.62, 6.1], 41)),
    S(7.5, (7.5, [1.6, 4.45, 1.4], [2.3, 4.48, 6.1], 42), (9, [1.6, 4.5, 1.9], [2.05, 4.52, 6.1], 40)),
    S(9, (9, [-0.5, 3.4, -6.4], [-0.2, 3.6, 6.1], 60), (11.4, [-0.2, 3.3, -5.8], [-0.1, 3.7, 6.1], 59), (12.4, [0.0, 2.9, -6.4], [0.0, 4.6, 6.1], 63), (13, [0.1, 3.1, -6.1], [0.0, 4.2, 6.1], 62)),
    SB(13, (13, [-1.4, 4.0, -6.4], [0.35, 3.75, 5.6], 57), (15.5, [-0.5, 3.9, -5.8], [0.60, 3.75, 5.6], 55)),
    SB(15.5, (15.5, [-4.4, 4.7, -4.4], [-0.35, 3.45, 5.6], 57), (17.3, [-3.8, 4.5, -3.8], [-0.45, 3.45, 5.4], 57)),
    SB(17.3, (17.3, [0.45, 4.0, 0.2], [1.75, 3.95, 6.0], 52), (19.4, [0.6, 4.1, 0.7], [1.8, 4.0, 6.0], 49)),
    S(17.4, (17.4, [1.35, 2.7, -8.6], [1.3, 3.05, 3.4], 73), (18.2, [1.35, 2.7, -8.6], [1.3, 3.05, 3.4], 73), (19.4, [0.1, 2.5, -8.4], [-0.15, 3.05, 3.4], 62), (20.3, [0.0, 2.3, -8.2], [-0.1, 3.1, 2.0], 62), (20.95, [0.0, 2.2, -8.0], [-0.1, 3.1, 2.0], 62)),
    S(20.95, (20.95, [0.5, 3.4, -8.5], [-0.05, 3.5, 1.6], 58), (22.9, [0.2, 3.4, -8.2], [0.0, 3.5, 1.6], 58)),
    S(22.9, (22.9, [0.2, 2.5, -8.6], [0.1, 3.4, 1.3], 60), (23.6, [0.35, 2.5, -8.8], [0.45, 3.4, 1.3], 61), (24.9, [-0.7, 2.6, -8.5], [-0.75, 2.9, 1.5], 58), (26.2, [-0.8, 2.8, -8.0], [-0.85, 3.05, 1.5], 57)),
    S(26.2, (26.2, [0.75, 4.2, -4.7], [-1.20, 4.0, 2.3], 47), (27.2, [0.55, 4.3, -4.3], [-1.25, 3.95, 2.3], 46)),
    {**S(27.2, (27.2, *CAM0), (28.0, *CAM0), (29 + 0.02 / 0.4875, [-6.3, 3.3, -5.0], [-3.45, 3.3, 3.0], 46, "in"), (29.8, [-7.55, 3.3, -4.95], [-4.65, 3.3, 3.0], 46, "linear")), "handheld": 0.3, "sway": 0.03},
]
HAND = 0.85                                                     # how much the hand-held camera moves (studs, roughly)
shots = [{"type": "medium", "move": "static", "handheld": HAND, "sway": 0.10, "follow": False, "focus": "mom", "require": R2, "moveEase": "quad", "in": "cut", **s, "start": round(s["start"], 4)} for s in shots]
for s, k in zip(shots, damped([(s["start"], e["start"] if e else END, keyed(s["camKeys"]), False) for s, e in zip(shots, [*shots[1:], None])], damping=0.13)):      # three.js OrbitControls, enableDamping
    s["camKeys"] = k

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
    "propSpecular": 0.03, "title": "", "lighting": "skit", "mainCharacter": "mom",
    "characters": chars, "moves": moves, "actions": faces, "shots": shots, "shakes": shakes,
    "blurs": [{"start": round(BG(30.0), 3), "end": round(BG(30.5), 3), "samples": 8, "shutter": 0.012}, {"start": round(BG(30.5), 3), "end": 99, "samples": 24, "shutter": 0.012}],
    "environment": home_set.ENV,
    "lightingOverrides": {**home_set.EVE, **home_set.LOOK},
    "lights": HA["lights"] + [tv], "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": script["duration"], "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "song.mp3"), "-vn", "-t", str(END), "-af", f"afade=t=out:st={END - 0.12}:d=0.12", "-ar", "48000", os.path.join(HERE, "build", "voice.wav")], check=True)

# ---------- does every hand get where it should? (distance from the grip to its target at the steals)
for n, a, s, t in (("mom takes", mom, "r", G1), ("dad knocks", dad, "l", K2 + 0.02), ("mom plucks", mom, "r", G3), ("dad takes", dad, "l", G4), ("mom grabs", mom, "r", G5), ("dad's end", dad, "l", G5), ("yank mom", mom, "r", B(23.4)), ("yank dad", dad, "l", B(23.4)), ("he has her", dad, "l", C6)):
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
