"""Last guest: the noob spawns in a sunny park, meets a guest, they play (three frozen snapshots out of white), then golden hour: he hugs him
goodbye, the guest vanishes, and the noob's arms close on himself.

Run from the repo root:  python3 shorts/last-guest/build_script.py && scripts/render-parallel.sh shorts/last-guest
(models: python3 shorts/last-guest/make_models.py)"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from characters import cast  # noqa: E402
from grip import grip  # noqa: E402
from sets.play_park import park  # noqa: E402
from zfight import zfight_check  # noqa: E402

PI = math.pi
PAD = 0.04                                                         # the lawn: feet just clear of it when a leg is turned out
# ============================================================ timing (s)
T_POP = 0.55                                                       # the empty park, then he is just there, in the air
T_LOOK = 1.75                                                      # he looks around ...
T_SPOT = T_LOOK + 2.0                                              # ... and spots someone
T_SEE = T_SPOT + 0.55                                              # the guest, waving
T_WAVE = T_SEE + 1.9                                               # the noob waves back
T_P1 = T_WAVE + 2.0; T_P2 = T_P1 + 2.35; T_P3 = T_P2 + 2.1          # white -> seesaw, white -> trampoline, white -> burgers
T_GOLD = T_P3 + 2.6                                                # hard cut: golden hour
T_SAD = T_GOLD + 1.7; T_SMILE = T_SAD + 1.5; T_HUG = T_SMILE + 2.35  # his face, the guest waves goodbye, the hug
T_STEP = T_HUG + 0.25; T_IN = T_STEP + 0.55                        # he walks into the hug
T_BACK = T_IN + 0.65                                               # the guest hugs back
T_GONE = T_BACK + 1.55                                             # and is gone
DUR = round(T_GONE + 3.2, 2)

PROPS, A_ = park()
bad = zfight_check([p for p in PROPS if "model" not in p])
print(f"[z-fight] {len(bad)} pairs, {len(PROPS)} props")
for a, b, d, _ in bad[:10]:
    print("  ", PROPS[a]["size"], PROPS[a]["pos"], "|", PROPS[b]["size"], PROPS[b]["pos"], d)

deco = dict(noCollide=True, noContact=True, noShadow=True)
DROP = 1.8                                                         # 0.5 m in studs (0.28 m each): where he pops up, above the lawn

# ============================================================ cast
OFF = [300.0, 0, 300.0]
CHEER = {"rArmP": 2.35, "rArmR": 0.10}                             # raising the can
SIP = {"rArmP": 1.05, "rArmR": -0.42, "rArmX": 0.2}
EAT = {"lArmP": 1.46, "rArmP": 1.66, "lArmR": -0.52, "rArmR": -0.40, "lArmX": -0.36, "rArmX": 0.44, "lArmY": 0.06}
eatS = [T_P3, T_GOLD]
BURGER = {"file": "/assets/props/burger.glb", "joint": "rsh", "scale": 0.95, **grip("rsh", EAT, [0, 3.70, 1.92], [12, 0, 0]), "show": eatS}
COLA = {"file": "/assets/props/cola.glb", "joint": "rsh", "scale": 0.95, **grip("rsh", CHEER, [-1.62, 5.45, 1.72], [0, 180, 0]), "show": eatS}
CAP = {"file": "/assets/accessories/guest_cap.glb", "joint": "neck", "top": 5.38, "offset": [0, 0, 0.165], "rotY": PI / 2}
WHITE = "#F7F7F7"
GP = [5.2, 0, 14.0]; YN = round(math.atan2(GP[0], GP[2]), 4); YG = round(YN - PI, 4)     # where the guest stands; the noob's and the guest's yaw to each other
chars = {
    "noob": {"outfit": False, "accessories": [BURGER], "position": OFF, "rotationY": 0, "bob": False, "autoWalk": False},
    "guest": {"outfit": "/assets/clothing/guest_male.png", "body": "male", "accessories": [CAP, COLA], "colors": {k: WHITE for k in ("head", "arms", "torso", "legs", "skin")},
              "position": GP, "rotationY": YG, "bob": False, "autoWalk": False},
}
moves, A = [], []
step = lambda c, t, pos, yaw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 4) for v in pos], "yaw": round(yaw, 4), "ease": "step", "faceDir": False})
move = lambda c, t, pos, yaw, ease="quad": moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 4) for v in pos], "yaw": round(yaw, 4), "ease": ease, "faceDir": False})
act = lambda c, anim, s, e, fade=0.25, **kw: A.append({"char": c, "anim": anim, "start": round(s, 3), "end": round(e, 3), "fade": fade, **kw})
keys = lambda c, s, e, ks, fade=0.01, br=1.0, **kw: act(c, "keys", s, e, fade, breathe=br, keys=[{**k, "t": round(k["t"] - s, 3)} for k in ks], **kw)
face = lambda c, f, s, e: A.append({"char": c, "face": f, "start": round(s, 3), "end": round(e, 3)})
UP = [0, PAD, 0]

# ---------- spawn: he pops up out of thin air half a metre up (no effect), hangs for a moment, drops, bends into the landing
step("noob", -1, OFF, 0); step("noob", T_POP, [0, PAD + DROP, 0], 0); move("noob", T_POP + 0.16, [0, PAD + DROP, 0], 0, "linear"); move("noob", T_POP + 0.42, UP, 0)
TL = T_POP + 0.42
REST_N = {"lArmR": 0.05, "rArmR": 0.10, "lArmP": 0.10, "rArmP": -0.07, "lLegP": 0.07, "rLegP": -0.05, "rLegR": 0.06, "tilt": 0.02}   # never a mirror image: each arm and leg has its own angle
REST_G = {"lArmR": 0.12, "rArmR": 0.05, "lArmP": -0.10, "rArmP": 0.13, "lLegP": -0.05, "rLegP": 0.08, "lLegR": 0.07, "tilt": -0.025}
keys("noob", T_POP, T_LOOK + 0.1, [{"t": T_POP, "lArmR": 0.55, "rArmR": 1.15, "lArmP": 0.35, "rArmP": -0.15, "lLegP": 0.42, "rLegP": -0.30, "rLegR": 0.12, "tilt": 0.10, "headPitch": -0.08, "headRoll": 0.10},
     {"t": TL, "lArmR": 1.35, "rArmR": 0.90, "lArmP": 0.10, "rArmP": 0.45, "lLegP": 0.16, "rLegP": -0.10, "tilt": -0.05, "headPitch": 0.05}, {"t": TL + 0.14, "lArmR": 0.62, "rArmR": 0.34, "lArmP": -0.20, "rArmP": 0.50, "headPitch": 0.32, "headRoll": -0.06, "lean": 0.12, "tilt": 0.05, "twist": 0.10},
     {"t": TL + 0.55, **REST_N, "headPitch": 0, "headRoll": 0.03, "lean": 0, "twist": 0}], fadeOut=0.1)
# ---------- looks around: left, right, up a little, then sees the guest
L0 = T_LOOK
keys("noob", L0 - 0.05, T_WAVE + 0.45, [{"t": L0 - 0.05, **REST_N, "headRoll": 0.03}, {"t": L0 + 0.15, "headYaw": 0.05}, {"t": L0 + 0.55, "headYaw": 0.72, "twist": 0.16, "headPitch": -0.05, "headRoll": 0.05, "lArmP": -0.12, "rArmP": 0.24, "rArmR": 0.14}, {"t": L0 + 0.8, "headYaw": 0.76, "twist": 0.18, "headRoll": 0.08},
     {"t": L0 + 1.28, "headYaw": -0.70, "twist": -0.13, "headPitch": -0.15, "headRoll": -0.10, "lArmP": 0.30, "rArmP": -0.10, "lArmR": 0.16, "rArmR": 0.07}, {"t": T_SPOT - 0.1, "headYaw": -0.74, "twist": -0.15},
     {"t": T_SPOT + 0.20, "headYaw": 0.30, "twist": 0.1, "headPitch": -0.06, "headRoll": 0.10, "lArmR": 0.45, "rArmR": 0.22, "lArmP": 0.30, "rArmP": -0.12, "lLegP": 0.22, "rLegP": -0.10, "rootY": 0.24}, {"t": T_SPOT + 0.42, "headYaw": 0.24, "rootY": 0, **REST_N},
     {"t": T_SEE, "headYaw": 0.05, "twist": 0, "headRoll": 0.04}])
move("noob", T_SPOT + 0.3, UP, 0); move("noob", T_SEE, UP, YN)
# ---------- they wave
def wave(c, s, e, rest, up, swing, per, other, **kw):
    """A big wave of the right arm: up, then swings that ease quad in-out into every turn; the other arm, head and body do something else."""
    ks = [{"t": s, **rest}, {"t": s + 0.32, **rest, **other, "rArmP": 0.15, "rArmR": up + swing, "headRoll": 0.10}]; t, k = s + 0.32, -1
    while t + per < e:
        t += per; ks.append({"t": t, "rArmR": up + k * swing, "headRoll": 0.10 + 0.045 * k, "tilt": 0.03 + 0.025 * k, "rootY": 0.05 if k > 0 else 0.0, "lArmR": other["lArmR"] + 0.05 * k}); k = -k
    keys(c, s, e, ks, br=0.5, **kw)


keys("guest", -1, T_P1, [{"t": -1, **REST_G}])
wave("guest", T_SEE - 0.75, T_WAVE + 0.4, REST_G, 2.55, 0.42, 0.29, {"lArmR": 0.20, "lArmP": -0.18, "twist": 0.06}, fade=0.01)
wave("noob", T_WAVE + 0.10, T_P1, REST_N, 2.45, 0.38, 0.26, {"lArmR": 0.26, "lArmP": 0.22, "twist": -0.05, "lLegP": 0.10}, fade=0.01)
step("noob", T_P1 - 0.02, UP, YN); step("guest", T_P1 - 0.02, GP, YG)

# ---------- three snapshots: nobody moves, only the camera (frozen poses: breathe 0)
frozen = lambda c, s, e, p: keys(c, s, e, [{"t": s, **p}], br=0)
SIT = {"rootY": -1.0, "lLegP": PI / 2, "rLegP": PI / 2}
on, TILT = A_["seesaw"], A_["tilt"]                                # 1: the seesaw. noob up on the +x end, facing -x; guest low, facing +x
seat = lambda u: [on(u, 0.24)[0], on(u, 0.24)[1] - 1.5, on(u, 0.24)[2]]
step("noob", T_P1, [seat(3.75)[0], seat(3.75)[1] + 0.10, seat(3.75)[2]], -PI / 2); step("guest", T_P1, [seat(-3.75)[0], seat(-3.75)[1] + 0.10, seat(-3.75)[2]], PI / 2)
frozen("noob", T_P1, T_P2, {**SIT, "lean": 0.10, "lArmP": 0.72, "rArmP": 2.75, "lArmR": -0.2, "rArmR": 0.35, "tilt": 0.05, "lLegP": PI / 2 + 0.02, "rLegP": PI / 2 + 0.30, "headYaw": 0.95, "headRoll": 0.12, "headPitch": -0.05})
frozen("guest", T_P1, T_P2, {**SIT, "lean": -0.16, "lArmP": 2.45, "rArmP": 1.18, "lArmR": 0.45, "rArmR": -0.25, "tilt": -0.04, "lLegP": PI / 2 + 0.34, "rLegP": PI / 2 + 0.14, "headYaw": -0.95, "headRoll": -0.10, "headPitch": -0.10})
X, Y, Z = A_["tramp"]                                              # 2: a high five in mid-air over the trampoline
step("noob", T_P2, [X - 2.0, Y + 2.7, Z], 0.42); step("guest", T_P2, [X + 1.95, Y + 2.1, Z], -0.42)
frozen("noob", T_P2, T_P3, {"lArmP": 0.35, "lArmR": 2.42, "rArmP": 0.3, "rArmR": 0.95, "lLegP": 0.95, "lLegR": 0.1, "lLegY": 0.12, "lLegZ": 0.15, "rLegP": -0.55, "rLegR": 0.22, "tilt": 0.12, "headYaw": 0.28, "headRoll": 0.16, "headPitch": -0.08})
frozen("guest", T_P2, T_P3, {"rArmP": 0.35, "rArmR": 2.62, "lArmP": -0.35, "lArmR": 0.75, "rLegP": 0.35, "rLegR": 0.45, "lLegP": -0.75, "lLegR": 0.15, "tilt": -0.16, "headYaw": -0.25, "headRoll": -0.16, "headPitch": -0.10})
X, Y, Z = A_["bench"]                                              # 3: burgers and cola on the bench
step("noob", T_P3, [X - 1.65, Y - 1.5, Z], 0.10); step("guest", T_P3, [X + 1.75, Y - 1.5, Z], -0.10)
frozen("noob", T_P3, T_GOLD, {**SIT, **EAT, "lLegP": PI / 2 - 0.05, "rLegP": PI / 2 - 0.22, "headYaw": 0.20, "headRoll": 0.13, "headPitch": 0.05, "lean": 0.05, "tilt": -0.05})
frozen("guest", T_P3, T_GOLD, {**SIT, **CHEER, "lLegP": PI / 2 - 0.24, "rLegP": PI / 2 - 0.06, "tilt": 0.06, "lArmP": 0.95, "lArmR": 0.12, "headYaw": -0.30, "headRoll": -0.12, "headPitch": -0.06})
TB = A_["table"]
for m, x, z, ry, s, h in (("cola", -3.05, 0.35, 0.5, 0.95, 1.23), ("burger", 1.95, 0.25, 0.6, 0.95, 0.80), ("burger", -0.2, 0.55, 1.4, 0.95, 0.80)):
    PROPS.append({"size": [1, 1, 1], "pos": [TB[0] + x, round(TB[1] + h * s / 2, 3), TB[2] + z], "rotY": ry, "model": f"/assets/props/{m}.glb", "scale": s, "show": eatS, **deco})
    PROPS[-1].pop("noShadow")

# ---------- golden hour, back at the spawn pad
NX, HX, HZ = 2.35, -0.52, -0.28                                    # noob (right) before the hug; half the hugging distance, half the side offset (the guest, left, is nearer the camera)
OPEN = 0.5
step("noob", T_GOLD, [NX, PAD, HZ], -PI / 2 + OPEN); step("guest", T_GOLD, [HX, PAD, -HZ], PI / 2 - OPEN)
step("noob", T_HUG, [NX, PAD, HZ], -PI / 2 + 0.25); step("guest", T_HUG, [HX, PAD, -HZ], PI / 2 - 0.25)
move("noob", T_STEP, [NX, PAD, HZ], -PI / 2 + 0.25); move("noob", T_IN, [-HX, PAD, HZ], -PI / 2, "quad"); move("guest", T_IN - 0.2, [HX, PAD, -HZ], PI / 2 - 0.25); move("guest", T_BACK + 0.2, [HX, PAD, -HZ], PI / 2)
face("noob", "sad", T_GOLD, DUR + 1)
face("noob", "cat", T_WAVE + 1.0, T_P1); face("noob", "cat", T_P3, T_GOLD)       # :3 half way through his wave, and with the burger
down = {**REST_N, "lArmR": 0.03, "headPitch": 0.12, "headRoll": 0.04}
keys("noob", T_GOLD, T_HUG, [{"t": T_GOLD, **down}, {"t": T_GOLD + 0.5, **down}, {"t": T_GOLD + 1.2, "headPitch": 0.36, "headRoll": -0.06, "lean": 0.05, "lArmP": 0.16, "rArmP": 0.04}, {"t": T_SAD + 0.45, "headPitch": 0.30}, {"t": T_SAD + 1.0, "headPitch": 0.0, "headRoll": 0.10}], br=0.7)
keys("guest", T_GOLD, T_HUG + 0.5, [{"t": T_GOLD, **REST_G}, {"t": T_HUG + 0.5, **REST_G}], br=0.8)
wave("guest", T_SMILE + 0.10, T_HUG + 0.30, REST_G, 2.50, 0.36, 0.30, {"lArmR": 0.18, "lArmP": 0.14, "twist": 0.08}, fade=0.01, fadeOut=0.3)     # goodbye
keys("guest", T_HUG + 0.29, T_BACK, [{"t": T_HUG + 0.29, **REST_G}, {"t": T_IN - 0.12, "headRoll": 0.10}, {"t": T_IN + 0.12, "lean": -0.05, "headRoll": 0.12, "lArmP": 0.18, "rArmP": -0.08}, {"t": T_IN + 0.4, "lean": 0.0}], br=0.8, fade=0.3, fadeOut=0.01)
# the guest's near (right) arm and the noob's far (right) arm go over, their left arms under, so the arms pass each other;
# the guest looks away from the noob, over to his own right (which is also where the camera is); then the noob's arms, one across the other
HOLD_G = {"rArmP": 1.30, "rArmR": -0.10, "rArmY": -0.10, "rArmX": 0.12, "lArmP": 1.05, "lArmR": -0.22, "lArmX": -0.10, "lLegP": -0.08, "rLegP": 0.10, "lean": 0.05, "tilt": 0.03, "headRoll": 0.10, "headPitch": 0.02, "headYaw": -1.25}
HOLD_N = {"rArmP": 1.72, "rArmR": -0.10, "rArmY": 0.28, "rArmX": 0.16, "lArmP": 1.00, "lArmR": -0.20, "lArmX": -0.10, "lArmY": -0.1, "lean": 0.05, "tilt": -0.03, "headRoll": -0.12, "headPitch": 0.12, "headYaw": 0.60}
SELF = {"rArmP": 0.20, "rArmR": -1.98, "rArmX": 0.36, "rArmY": -0.80, "rArmZ": 0.30, "lArmP": 0.16, "lArmR": -1.80, "lArmX": -0.34, "lArmY": -0.72, "lArmZ": 0.70}
# his legs take two small steps in; then the arms squeeze; when the guest is gone they fall shut on himself (quad out) and he tips forward into nothing
trem = [{"t": T_GONE + 1.25 + 0.16 * i, "lean": 0.18 + 0.012 * (-1) ** i, "headPitch": 0.38 + 0.015 * (-1) ** i} for i in range(13)]
keys("noob", T_HUG - 0.01, DUR + 1, [{"t": T_HUG - 0.01, **REST_N, "headRoll": 0.10}, {"t": T_STEP, **REST_N}, {"t": T_STEP + 0.18, "lLegP": 0.44, "rLegP": -0.32, "lArmP": 0.30, "rArmP": 0.75, "rArmR": 0.16}, {"t": T_STEP + 0.38, "lLegP": -0.26, "rLegP": 0.36, "lArmP": 0.75, "rArmP": 1.35, "lArmR": 0.10, "rArmR": 0.12},
     {"t": T_IN + 0.05, "lLegP": 0.10, "rLegP": -0.10, **HOLD_N}, {"t": T_BACK + 0.2, **HOLD_N}, {"t": T_BACK + 0.8, **HOLD_N, "rootY": 0.03, "headRoll": -0.16}, {"t": T_GONE, **HOLD_N, "rootY": 0, "headRoll": -0.14},
     {"t": T_GONE + 0.42, **SELF, "lean": 0.24, "tilt": -0.05, "headRoll": -0.10, "headYaw": 0.12, "headPitch": 0.30, "ease": "out"}, {"t": T_GONE + 1.1, "lean": 0.18, "headPitch": 0.38, "headRoll": -0.14}, *trem], br=0.35)
moves.append({"char": "noob", "t": round(T_GONE, 3), "pos": [-HX, PAD, HZ], "yaw": round(-PI / 2, 4), "ease": "linear", "faceDir": False}); move("noob", T_GONE + 0.42, [-HX - 0.42, PAD, HZ], -PI / 2, "out")
keys("noob", T_GONE, DUR + 1, [{"t": T_GONE, "rLegP": -0.10, "lLegP": 0.10}, {"t": T_GONE + 0.22, "rLegP": 0.45, "lLegP": -0.12}, {"t": T_GONE + 0.5, "rLegP": 0.14, "lLegP": -0.12}], only=["rLegP", "lLegP"], br=0)
keys("guest", T_BACK, DUR + 1, [{"t": T_BACK, **REST_G, "headRoll": 0.12}, {"t": T_BACK + 0.45, **HOLD_G}, {"t": T_BACK + 1.0, **HOLD_G, "headRoll": 0.14}], br=0.35, fadeIn=0.1)
moves.append({"char": "guest", "t": round(T_GONE - 0.001, 3), "pos": [HX, PAD, -HZ], "yaw": round(PI / 2, 4), "ease": "linear", "faceDir": False}); step("guest", T_GONE, OFF, 0)

# ============================================================ shots
W = lambda d: {"in": "whip", "whipLen": 0.22, "whipEase": "quad", "whipDir": d}
CUT = {"in": "cut"}; FREEZE = {"handheld": 0, "sway": 0}
sx, sz = on(0, 0)[0], on(0, 0)[2]; tx, ty, tz = A_["tramp"]; bx, by, bz = A_["bench"]
fN = [math.sin(YN), math.cos(YN)]
shots = [
    {"start": 0, "focus": "noob", "pos": [3.4, 2.3, 12.4], "target": [0, 3.4, 0], "endPos": [2.2, 2.6, 10.2], "endTarget": [0, 3.2, 0], "fov": 52, "light": A_["day"]},
    {"start": T_LOOK, "focus": "noob", "pos": [-1.3, 4.3, 8.4], "target": [0, 4.35, 0], "endPos": [0.9, 4.4, 7.6], "endTarget": [0, 4.45, 0], "fov": 46, **W("up")},
    {"start": T_SEE, "focus": "guest", "require": ["noob"], "pos": [1.15, 5.6, -9.4], "target": [2.15, 3.9, 6.0], "endPos": [1.15, 5.5, -8.6], "endTarget": [2.2, 3.9, 7.0], "fov": 44, "endFov": 43, **W("left")},
    {"start": T_WAVE, "focus": "noob", "pos": [9.0 * fN[0] + 1.0, 3.9, 9.0 * fN[1] - 0.4], "target": [-0.35, 4.3, 0], "endPos": [8.2 * fN[0] + 0.7, 4.0, 8.2 * fN[1] - 0.3], "endTarget": [-0.35, 4.4, 0], "fov": 52, **W("right")},
    # the snapshots: only the camera moves
    {"start": T_P1, "focus": "noob", "require": ["guest"], "pos": [sx - 3.6, 2.8, sz + 17.0], "target": [sx, 4.0, sz], "endPos": [sx + 3.0, 3.8, sz + 15.8], "endTarget": [sx, 4.1, sz], "fov": 54, "moveEase": "quad", **CUT, **FREEZE},
    {"start": T_P2, "focus": "noob", "require": ["guest"], "pos": [tx + 5.0, 2.6, tz + 15.8], "target": [tx, 5.9, tz], "endPos": [tx - 2.8, 3.6, tz + 15.2], "endTarget": [tx, 6.1, tz], "fov": 54, "moveEase": "quad", **CUT, **FREEZE},
    {"start": T_P3, "focus": "noob", "require": ["guest"], "pos": [bx - 3.2, 6.2, bz + 12.4], "target": [bx - 0.15, 3.6, bz], "endPos": [bx + 2.0, 5.4, bz + 11.0], "endTarget": [bx - 0.05, 3.6, bz], "fov": 50, "moveEase": "quad", **CUT, **FREEZE},
    # golden hour
    {"start": T_GOLD, "focus": "noob", "require": ["guest"], "pos": [0.5, 2.9, 11.4], "target": [0.85, 4.1, 0], "endPos": [0.9, 3.0, 10.4], "endTarget": [0.85, 4.1, 0], "fov": 50, "light": A_["gold"], **CUT},
    {"start": T_SAD, "focus": "noob", "pos": [-0.9, 4.3, 4.4], "target": [NX - 0.1, 4.7, 0], "endPos": [-0.5, 4.3, 4.0], "endTarget": [NX - 0.1, 4.75, 0], "fov": 40, **CUT},
    {"start": T_SMILE, "focus": "guest", "pos": [2.8, 4.3, 8.2], "target": [HX - 0.55, 4.6, 0], "endPos": [2.2, 4.3, 7.4], "endTarget": [HX - 0.6, 4.65, 0], "fov": 44, **CUT},
    {"start": T_HUG, "focus": "noob", "require": ["guest"], "pos": [-1.2, 3.8, 8.8], "target": [0.4, 3.9, 0], "endPos": [-6.9, 4.3, 4.3], "endTarget": [-0.05, 3.9, 0.25], "fov": 48, "endFov": 42, "moveT": [T_GONE - 0.7, T_GONE + 2.3], "moveEase": "quad", **CUT},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.25, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0.045, "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0.03,
    "face": "/assets/face.png", "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": sorted(moves, key=lambda m: m["t"]), "actions": A, "shots": shots,
    "flashes": [{"t": round(T_P1, 3), "in": 0, "hold": 0.22, "out": 0.75, "color": "#FFFFFF"}, {"t": round(T_P2, 3), "in": 0, "hold": 0.10, "out": 0.55, "color": "#FFFFFF"}, {"t": round(T_P3, 3), "in": 0, "hold": 0.10, "out": 0.55, "color": "#FFFFFF"}],
    "titleSize": 58, "title": "how it feels to play\nwith a guest",
    "environment": {"sky": A_["day"]["sky"], "skyImage": A_["day"]["skyImage"], "ground": "#74C15A", "groundY": 0},
    "lightingOverrides": {**{k: v for k, v in A_["day"].items() if not k.startswith("sky")}, "fog": [70, 260], "dof": {"fStop": 40, "focalLength": 50}, "shadowDarkness": 0.35, "vignette": 1.0, "glow": 0.5, "bloom": {"threshold": 0.92, "weight": 0.2, "kernel": 64},
                          "grade": {"globalSaturation": 8, "shadowsHue": 25, "shadowsDensity": 6, "highlightsHue": 40, "highlightsDensity": 6}},
    "props": PROPS,
}
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
json.dump(script, open(os.path.join(HERE, "script.json"), "w"), separators=(",", ":"))
json.dump({"duration": DUR, "lines": []}, open(os.path.join(HERE, "build", "timeline.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(DUR), os.path.join(HERE, "build", "voice.wav")], check=True)
print("cuts:", ", ".join(f"{s['start']:.2f}" for s in shots), f"| spot {T_SPOT:.2f} in {T_IN:.2f} back {T_BACK:.2f} gone {T_GONE:.2f} | ends {DUR}s")
