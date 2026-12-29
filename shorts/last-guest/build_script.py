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
SHOT = 3.0                                                         # every shot lasts 3 s, seven of them; the last holds 1 s longer (22 s)
T_POP = 0.35                                                       # 1: the empty park, then he is just there, in the air; he looks around ...
T_LOOK = 0.90; T_SPOT = 2.35                                       #    ... and spots someone
T_SEE = SHOT; T_WAVE = T_SEE + 0.95                                # 2: the guest is waving, the noob waves back
T_P1, T_P2, T_P3 = 2 * SHOT, 3 * SHOT, 4 * SHOT                    # 3-5: white -> seesaw, white -> trampoline, white -> burgers
T_GOLD = 5 * SHOT                                                  # 6: hard cut, golden hour: the noob is sad, the guest waves goodbye
T_HUG = 6 * SHOT; T_OPEN = T_HUG + 0.12; T_STEP = T_HUG + 0.66     # 7: he throws his arms open wide, walks into the hug,
T_IN = T_STEP + 0.56; T_BACK = T_IN + 0.10; T_GONE = T_HUG + 2.30  #    the guest shuts his eyes and hugs back, and is gone
DUR = 7 * SHOT + 1.0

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
NP, GP = [-3.75, PAD, 0.0], [3.75, PAD, 0.0]; YN, YG = PI / 2, -PI / 2     # shot 2: a bit far apart, facing each other exactly
chars = {
    "noob": {"outfit": False, "accessories": ["scarf", BURGER], "faceY": 0.12, "position": OFF, "rotationY": 0, "bob": False, "autoWalk": False},
    "guest": {"face": "../face", "outfit": "/assets/clothing/guest_male.png", "body": "male", "accessories": [CAP, COLA], "colors": {k: WHITE for k in ("head", "arms", "torso", "legs", "skin")},
              "position": OFF, "rotationY": YG, "bob": False, "autoWalk": False},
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
REST_N = {"lArmR": 0.05, "rArmR": 0.10, "lArmP": 0.10, "rArmP": -0.07, "lLegP": 0.07, "rLegP": -0.05, "rLegR": 0.06, "tilt": 0.02, "plant": 1}   # never a mirror image: each arm and leg has its own angle; "plant": he stands, only the body above the waist moves
REST_G = {"lArmR": 0.12, "rArmR": 0.05, "lArmP": -0.10, "rArmP": 0.13, "lLegP": -0.05, "rLegP": 0.08, "lLegR": 0.07, "tilt": -0.025, "plant": 1}
keys("noob", T_POP, T_LOOK + 0.02, [{"t": T_POP, "lArmR": 0.55, "rArmR": 1.15, "lArmP": 0.35, "rArmP": -0.15, "lLegP": 0.42, "rLegP": -0.30, "rLegR": 0.12, "tilt": 0.10, "headPitch": -0.08, "headRoll": 0.10},
     {"t": TL, "lArmR": 1.35, "rArmR": 0.90, "lArmP": 0.10, "rArmP": 0.45, "lLegP": REST_N["lLegP"], "rLegP": REST_N["rLegP"], "rLegR": REST_N["rLegR"], "plant": 1, "tilt": -0.05, "headPitch": 0.05}, {"t": TL + 0.14, "lArmR": 0.62, "rArmR": 0.34, "lArmP": -0.20, "rArmP": 0.50, "headPitch": 0.32, "headRoll": -0.06, "lean": 0.12, "tilt": 0.05, "twist": 0.10},
     {"t": TL + 0.55, **REST_N, "headPitch": 0, "headRoll": 0.03, "lean": 0, "twist": 0}], fadeOut=0.01)
# ---------- looks around: left, right, up a little, then sees the guest
L0 = T_LOOK
keys("noob", L0 - 0.05, T_SEE, [{"t": L0 - 0.05, **REST_N, "headRoll": 0.03}, {"t": L0 + 0.15, "headYaw": 0.05}, {"t": L0 + 0.55, "headYaw": 0.72, "twist": 0.16, "headPitch": -0.05, "headRoll": 0.05, "lArmP": -0.12, "rArmP": 0.24, "rArmR": 0.14}, {"t": L0 + 0.8, "headYaw": 0.76, "twist": 0.18, "headRoll": 0.08},
     {"t": L0 + 1.28, "headYaw": -0.70, "twist": -0.13, "headPitch": -0.15, "headRoll": -0.10, "lArmP": 0.30, "rArmP": -0.10, "lArmR": 0.16, "rArmR": 0.07}, {"t": T_SPOT - 0.1, "headYaw": -0.74, "twist": -0.15},
     {"t": T_SPOT + 0.24, "headYaw": 0.78, "twist": 0.24, "headPitch": -0.10, "headRoll": 0.08, "lArmR": 0.34, "rArmR": 0.16, "lArmP": 0.26, "rArmP": -0.14}, {"t": T_SEE, "headYaw": 0.70, "headRoll": 0.02}])
step("noob", T_SEE, NP, YN); step("guest", T_SEE, GP, YG)
# ---------- they wave
def wave(c, s, e, rest, up, swing, per, other, arm="r", fwd=0.12, **kw):
    """A big wave of one arm: up, then swings straight left and right (never front and back: the pitch stays "fwd") that ease quad in-out into every turn. The torso turns and tips to the side after the hand, always a little late
    (it is still catching up when the hand turns back); the feet stay where they are (rest has "plant")."""
    lag = 0.45 * per; t, k = s + 0.32, 1; P, R, OR, d = arm + "ArmP", arm + "ArmR", {"r": "l", "l": "r"}[arm] + "ArmR", {"r": 0.07, "l": -0.07}[arm]; t0, tl = rest["tilt"], {"r": -0.07, "l": 0.07}[arm]
    ks = [{"t": s, **rest}, {"t": t, **rest, **other, P: fwd, R: up + swing, "headRoll": 0.08}]; tw = [{"t": s, "twist": rest.get("twist", 0), "tilt": t0}, {"t": t + lag, "twist": d, "tilt": t0 + tl}]
    while t < e:
        t += per; k = -k; ks.append({"t": t, P: fwd, R: up + k * swing, "headRoll": 0.05 + 0.04 * k, OR: other[OR] + 0.04 * k}); tw.append({"t": t + lag, "twist": d * k, "tilt": t0 + tl * k})
    keys(c, s, e, ks, br=0.5, **kw); keys(c, s, e, tw, br=0, only=["twist", "tilt"], **kw)


# side on, each waves with the arm away from the camera and tips his head a little toward it, so the faces show
wave("guest", T_SEE - 0.60, T_P1, REST_G, 2.45, 0.66, 0.37, {"lArmR": 0.20, "lArmP": -0.18, "headYaw": 0.32}, fwd=0.30, fade=0.01)
keys("noob", T_SEE - 0.01, T_WAVE + 0.01, [{"t": T_SEE - 0.01, **REST_N, "headYaw": -0.45}, {"t": T_SEE + 0.5, "headRoll": -0.10, "headPitch": -0.04}, {"t": T_WAVE, "headRoll": 0.0, "headPitch": 0.0}])
wave("noob", T_WAVE, T_P1, {**REST_N, "headYaw": -0.45}, 2.45, 0.68, 0.35, {"rArmR": 0.24, "rArmP": 0.20}, arm="l", fwd=0.34, fade=0.01)
step("noob", T_P1 - 0.02, NP, YN); step("guest", T_P1 - 0.02, GP, YG)

# ---------- three snapshots of them playing, in very slow motion: one long quad in-out ease that starts before the shot and ends after it, so it never stops
def slow(c, s, e, p, d):
    """p: the pose half way; d: how far each value drifts either side of it."""
    keys(c, s, e, [{"t": s - 1, **p, **{k: p.get(k, 0) - v for k, v in d.items()}}, {"t": e + 1, **{k: p.get(k, 0) + v for k, v in d.items()}}], br=0)
SIT = {"rootY": -1.0, "lLegP": PI / 2, "rLegP": PI / 2}
on, TILT = A_["seesaw"], A_["tilt"]                                # 1: the seesaw. noob up on the +x end, facing -x; guest low, facing +x
seat = lambda u: [on(u, 0.24)[0], on(u, 0.24)[1] - 1.5, on(u, 0.24)[2]]
step("noob", T_P1, [seat(3.75)[0], seat(3.75)[1] + 0.10, seat(3.75)[2]], -PI / 2); step("guest", T_P1, [seat(-3.75)[0], seat(-3.75)[1] + 0.10, seat(-3.75)[2]], PI / 2)
slow("noob", T_P1, T_P2, {**SIT, "lean": 0.10, "lArmP": 0.72, "rArmP": 2.75, "lArmR": -0.2, "rArmR": 0.35, "tilt": 0.05, "lLegP": PI / 2 + 0.02, "rLegP": PI / 2 + 0.30, "headYaw": 0.95, "headRoll": 0.12, "headPitch": -0.05},
     {"rootY": 0.07, "rArmP": 0.16, "rArmR": -0.07, "lArmP": 0.03, "rLegP": 0.10, "lLegP": -0.05, "headRoll": 0.05, "headPitch": -0.04, "lean": -0.03})
slow("guest", T_P1, T_P2, {**SIT, "lean": -0.16, "lArmP": 2.45, "rArmP": 1.18, "lArmR": 0.45, "rArmR": -0.25, "tilt": -0.04, "lLegP": PI / 2 + 0.34, "rLegP": PI / 2 + 0.14, "headYaw": -0.95, "headRoll": -0.10, "headPitch": -0.10},
     {"lArmP": -0.14, "lArmR": 0.08, "rArmP": -0.03, "lLegP": -0.08, "rLegP": 0.05, "headRoll": -0.06, "headPitch": 0.04, "lean": 0.04})
X, Y, Z = A_["tramp"]                                              # 2: a high five in mid-air over the trampoline
for c, x, y, yaw in (("noob", -2.0, 2.7, 0.42), ("guest", 1.95, 2.1, -0.42)):    # still floating up, very slowly
    step(c, T_P2, [X + x, Y + y - 0.12, Z], yaw); move(c, T_P3 - 0.02, [X + x, Y + y + 0.12, Z], yaw)
slow("noob", T_P2, T_P3, {"lArmP": 0.35, "lArmR": 2.42, "rArmP": 0.3, "rArmR": 0.95, "lLegP": 0.95, "lLegR": 0.1, "lLegY": 0.12, "lLegZ": 0.15, "rLegP": -0.55, "rLegR": 0.22, "tilt": 0.12, "headYaw": 0.28, "headRoll": 0.16, "headPitch": -0.08},
     {"lArmR": -0.05, "rArmR": 0.13, "rArmP": -0.08, "lLegP": 0.12, "rLegP": -0.10, "rLegR": 0.05, "tilt": 0.03, "headRoll": 0.05})
slow("guest", T_P2, T_P3, {"rArmP": 0.35, "rArmR": 2.62, "lArmP": -0.35, "lArmR": 0.75, "rLegP": 0.35, "rLegR": 0.45, "lLegP": -0.75, "lLegR": 0.15, "tilt": -0.16, "headYaw": -0.25, "headRoll": -0.16, "headPitch": -0.10},
     {"rArmR": -0.05, "lArmR": 0.15, "lArmP": -0.06, "rLegP": 0.10, "rLegR": 0.05, "lLegP": -0.12, "tilt": -0.02, "headRoll": -0.05})
X, Y, Z = A_["bench"]                                              # 3: burgers and cola on the bench
step("noob", T_P3, [X - 1.65, Y - 1.5, Z], 0.10); step("guest", T_P3, [X + 1.75, Y - 1.5, Z], -0.10)
slow("noob", T_P3, T_GOLD, {**SIT, **EAT, "lLegP": PI / 2 - 0.05, "rLegP": PI / 2 - 0.22, "headYaw": 0.20, "headRoll": 0.13, "headPitch": 0.05, "lean": 0.05, "tilt": -0.05},
     {"lArmP": 0.035, "rArmP": 0.035, "headRoll": -0.05, "headPitch": 0.05, "headYaw": -0.05, "lean": 0.02})
slow("guest", T_P3, T_GOLD, {**SIT, **CHEER, "lLegP": PI / 2 - 0.24, "rLegP": PI / 2 - 0.06, "tilt": 0.06, "lArmP": 0.95, "lArmR": 0.12, "headYaw": -0.30, "headRoll": -0.12, "headPitch": -0.06},
     {"rArmP": 0.09, "rArmR": 0.05, "lArmP": -0.04, "headRoll": -0.06, "headPitch": -0.04, "tilt": 0.02})
TB = A_["table"]
for m, x, z, ry, s, h in (("cola", -3.05, 0.35, 0.5, 0.95, 1.23), ("burger", 1.95, 0.25, 0.6, 0.95, 0.80), ("burger", -0.2, 0.55, 1.4, 0.95, 0.80)):
    PROPS.append({"size": [1, 1, 1], "pos": [TB[0] + x, round(TB[1] + h * s / 2, 3), TB[2] + z], "rotY": ry, "model": f"/assets/props/{m}.glb", "scale": s, "show": eatS, **deco})
    PROPS[-1].pop("noShadow")

# ---------- golden hour, back at the spawn pad
NX, HX, HZ = 2.15, -0.52, -0.28                                    # noob (right) before the hug; half the hugging distance, half the side offset (the guest, left, is nearer the camera)
OPEN = 0.5
step("noob", T_GOLD, [2.15, PAD, HZ], -PI / 2 + OPEN); step("guest", T_GOLD, [-1.75, PAD, -HZ], PI / 2 - OPEN - 0.45)   # turned out more, so the waving arm never hides his smile
YH = -PI / 2; D = 0.60                                             # D: how far the step he didn't mean to take carries him
step("noob", T_HUG, [NX, PAD, HZ], YH); step("guest", T_HUG, [HX, PAD, -HZ], PI / 2)
hold = lambda c, t, pos, yaw: moves.append({"char": c, "t": round(t, 3), "pos": [round(v, 4) for v in pos], "yaw": round(yaw, 4), "ease": "linear", "faceDir": False})
hold("noob", T_STEP, [NX, PAD, HZ], YH); move("noob", T_IN, [-HX, PAD, HZ], YH)
face("noob", "sad_scarf", T_GOLD, T_GONE); face("noob", "crying", T_GONE, DUR + 1)   # tears the moment the guest is gone, eyes open (the user's face); "sad_scarf" = "sad" with the mouth higher, clear of the scarf
face("noob", "cat", T_WAVE + 0.25, T_P2); face("noob", "laugh", T_P2, T_P3); face("noob", "cat", T_P3, T_GOLD)   # "_" until he waves back, then :3; excited (>o<) on the trampoline
face("guest", "smile_shut", T_IN, T_GONE + 1)                      # his eyes close as the noob hugs him
down = {**REST_N, "lArmR": 0.03, "headYaw": 0.25, "headPitch": 0.12, "headRoll": 0.04}
keys("noob", T_GOLD, T_HUG, [{"t": T_GOLD, **down}, {"t": T_GOLD + 0.35, **down}, {"t": T_GOLD + 1.05, "headPitch": 0.26, "headRoll": -0.06, "lean": 0.05, "lArmP": 0.16, "rArmP": 0.04}, {"t": T_GOLD + 1.7, "headPitch": 0.22}, {"t": T_GOLD + 2.35, "headPitch": 0.02, "headRoll": 0.10, "lean": 0.02}], br=0.7)
keys("guest", T_GOLD, T_HUG + 0.5, [{"t": T_GOLD, **REST_G}, {"t": T_HUG + 0.5, **REST_G}], br=0.8)
wave("guest", T_GOLD + 0.55, T_HUG - 0.02, REST_G, 2.42, 0.66, 0.38, {"lArmR": 0.18, "lArmP": 0.14, "headYaw": 0.30}, fade=0.01)     # goodbye
# the guest's near (right) arm and the noob's far (right) arm go over, their left arms under, so the arms pass each other;
# the guest looks away from the noob, over to his own right (which is also where the camera is); then the noob's arms, one across the other
HOLD_G = {"rArmP": 1.30, "rArmR": -0.10, "rArmY": -0.10, "rArmX": 0.12, "lArmP": 1.05, "lArmR": -0.22, "lArmX": -0.10, "lean": 0.05, "tilt": 0.03, "headRoll": 0.10, "headPitch": 0.02, "headYaw": -1.25}
HOLD_N = {"rArmP": 1.72, "rArmR": -0.10, "rArmY": 0.28, "rArmX": 0.16, "lArmP": 1.00, "lArmR": -0.20, "lArmX": -0.10, "lArmY": -0.1, "lean": 0.05, "tilt": -0.03, "headRoll": -0.12, "headPitch": 0.12, "headYaw": 0.60}
SELF = {"rArmP": 0.20, "rArmR": -1.98, "rArmX": 0.36, "rArmY": -0.80, "rArmZ": 0.30, "lArmP": 0.16, "lArmR": -1.80, "lArmX": -0.34, "lArmY": -0.72, "lArmZ": 0.70}
WIDE = {"lArmP": 0.62, "lArmR": 1.20, "rArmP": 0.80, "rArmR": 1.42, "lean": -0.10, "tilt": 0.03, "headRoll": 0.08, "headPitch": -0.10}
LEGS = {k: REST_N[k] for k in ("lLegP", "rLegP", "rLegR", "plant")}
# arms open wide (back out), two small steps in while they close (quad), a squeeze; when the guest is gone they snap shut on himself (back out)
trem = [{"t": T_GONE + 1.1 + 0.16 * i, "lean": 0.20 + 0.012 * (-1) ** i, "headPitch": 0.22 + 0.015 * (-1) ** i} for i in range(13)]
ARMS = [k for k in SELF]
keys("noob", T_HUG - 0.01, DUR + 1, [{"t": T_HUG - 0.01, **REST_N, "headRoll": 0.06}, {"t": T_OPEN, **REST_N}, {"t": T_OPEN + 0.50, **WIDE, "ease": "outBack"}, {"t": T_STEP + 0.05, **WIDE}, {"t": T_STEP + 0.22, "lLegP": 0.40, "rLegP": -0.30}, {"t": T_STEP + 0.42, "lLegP": -0.24, "rLegP": 0.34},
     {"t": T_IN + 0.02, **LEGS}, {"t": DUR + 1}], br=0)
keys("noob", T_STEP + 0.05, DUR + 1, [{"t": T_STEP + 0.05, **WIDE}, {"t": T_STEP + 0.16, **WIDE}, {"t": T_IN + 0.12, **HOLD_N}, {"t": T_BACK + 0.25, **HOLD_N}, {"t": T_BACK + 0.70, **HOLD_N, "headRoll": -0.16, "lean": 0.07}, {"t": T_GONE, **HOLD_N, "headRoll": -0.14},
     {"t": T_GONE + 0.50, **SELF, "lean": 0.26, "tilt": -0.05, "headRoll": -0.10, "headYaw": 0.62, "headPitch": 0.16, "ease": "outBack"}, {"t": T_GONE + 1.0, "lean": 0.20, "headPitch": 0.22, "headRoll": -0.16}, *trem],
     only=[*ARMS, "lean", "tilt", "headRoll", "headYaw", "headPitch"], br=0.35)
# nothing holds him up any more: one step forward he didn't mean to take. The right foot stays where it is, the left lands in front, and there he stays
a0 = REST_N["rLegP"]; a1 = -math.asin((D - 2 * math.sin(a0)) / 2); S0, S1 = T_GONE + 0.05, T_GONE + 0.43
hold("noob", S0, [-HX, PAD, HZ], YH); move("noob", S1, [-HX - D, PAD, HZ], YH)
keys("noob", S0, DUR + 1, [{"t": S0, **LEGS}, {"t": S1, **LEGS, "rLegP": a1, "lLegP": -a1, "rootY": 2 * (math.cos(a1) - math.cos(a0)) + 0.13}], only=["rLegP", "lLegP", "rootY"], br=0)
keys("noob", S0, S1, [{"t": S0}, {"t": (S0 + S1) / 2, "lLegY": 0.22}, {"t": S1, "lLegY": 0}], only=["lLegY"], br=0)
# the guest, being hugged: the bump rocks his body back from the waist (feet planted), arms and head swing late; he rocks forward again into hugging back, then sways a little with the squeeze
keys("guest", T_HUG - 0.01, DUR + 1, [{"t": T_HUG - 0.01, **REST_G}, {"t": T_IN - 0.10, "headRoll": 0.06}, {"t": T_IN + 0.10, "lean": -0.17, "twist": 0.09, "tilt": 0.03, "headPitch": 0.10, "headRoll": 0.10, "lArmP": 0.30, "rArmP": 0.42, "lArmR": 0.30, "rArmR": 0.22},
     {"t": T_BACK + 0.42, **HOLD_G, "twist": 0, "lean": 0.08}, {"t": T_BACK + 0.72, **HOLD_G, "twist": -0.04, "tilt": 0.05, "lean": 0.02, "headRoll": 0.15}, {"t": T_BACK + 1.02, **HOLD_G, "twist": 0.02, "tilt": 0.02, "headRoll": 0.12}], br=0.35)
step("guest", T_GONE, OFF, 0)

# ============================================================ shots
W = lambda d: {"in": "whip", "whipLen": 0.22, "whipEase": "quad", "whipDir": d}
CUT = {"in": "cut"}; STEADY = {"handheld": 0, "sway": 0}           # STEADY: the playing shots, only the slow orbit
sx, sz = on(0, 0)[0], on(0, 0)[2]; tx, ty, tz = A_["tramp"]; bx, by, bz = A_["bench"]
# seven shots of 3 s (the last 4 s); the camera only ever makes one very slow, small orbit round them ("orbit": degrees over the shot, at a constant speed), held by hand ("handheld", "sway") except in the playing shots, a different way each time
shots = [
    {"start": 0, "focus": "noob", "pos": [1.6, 2.9, 10.6], "target": [0, 3.75, 0], "fov": 50, "orbit": 4, "orbitEase": "linear", "light": A_["day"]},
    {"start": T_SEE, "focus": "noob", "require": ["guest"], "pos": [-0.6, 3.6, 16.5], "target": [0, 4.0, 0], "fov": 62, "orbit": -4, "orbitEase": "linear", **W("right")},
    {"start": T_P1, "focus": "noob", "require": ["guest"], "pos": [sx - 1.0, 3.2, sz + 18.0], "target": [sx, 4.05, sz], "fov": 54, "orbit": -4, "orbitEase": "linear", **CUT, **STEADY},
    {"start": T_P2, "focus": "noob", "require": ["guest"], "pos": [tx + 1.6, 3.0, tz + 18.2], "target": [tx, 6.0, tz], "fov": 54, "orbit": 4, "orbitEase": "linear", **CUT, **STEADY},
    {"start": T_P3, "focus": "noob", "require": ["guest"], "pos": [bx - 1.6, 5.9, bz + 13.8], "target": [bx - 0.1, 3.6, bz], "fov": 50, "orbit": -4, "orbitEase": "linear", **CUT, **STEADY},
    {"start": T_GOLD, "focus": "noob", "require": ["guest"], "pos": [0.6, 3.0, 16.0], "target": [-0.2, 4.2, 0], "fov": 50, "orbit": 4, "orbitEase": "linear", "light": A_["gold"], **CUT},
    {"start": T_HUG, "focus": "noob", "require": ["guest"], "pos": [-1.0, 3.9, 11.2], "target": [0.45, 3.8, 0], "fov": 49, "orbit": 4, "orbitEase": "linear", **CUT},
]
shots = [{"type": "medium", "move": "static", "handheld": 0.6, "follow": False, **s, "start": round(s["start"], 3)} for s in shots]

script = {
    "fps": 60, "duration": DUR, "captions": False, "transitions": False, "autoFrame": False, "ease": "quad", "sway": 0.05, "motionBlur": 1, "motionBlurOn": "in", "propSpecular": 0.03,
    "lighting": "skit", "mainCharacter": "noob", "characters": chars, "moves": sorted(moves, key=lambda m: m["t"]), "actions": A, "shots": shots,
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
