"""Scene 4, the deal in the alley: the hood, the blox, one finger on a wall."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
s = Scene("s04", sky="gold", main="noob", key=3.0, key_dir=(.22, -.42, -1), key_color="#FFB36B", shadow=34)
H0 = np.array([.5, 0, -5.6]); N0 = np.array([-.3, 0, .8]); N1 = np.array([.9, 0, -13.75]); WZ = -16.0
NC = ((1.7, 3.9, -4.0), (-.25, 4.2, .8)); HC = ((-1.9, 3.7, -.2), (.45, 4.1, -5.6))                      # the camera on the noob, on the hood

s.shot("can", 3.4, ((.9, .75, -1.4), (-.1, 2.6, 9), 48), ((.8, .7, -1.9), (0, 2.4, 9), 46))
s.shot("shoe", 2.7, (0, (2.6, .9, -2.4), (.3, .5, -4.8), 44), (1.5, (2.5, .9, -2.3), (.3, .6, -4.8), 42), (2.5, (2.4, 1.6, -.9), (.4, 3.5, -5.6), 46))
s.shot("ran", 2.9, (*HC, 40), ((-1.7, 3.8, -.8), HC[1], 37))
s.shot("only", 1.8, (*NC, 40), ((1.6, 3.9, -3.7), NC[1], 38))
s.shot("hate", 2.2, ((2.4, 3.3, -1.4), (.5, 4.2, -5.6), 36), ((2.2, 3.3, -1.9), (.5, 4.2, -5.6), 33))
s.shot("look", 4.2, ((1.5, 3.7, -3.6), (-.3, 4.3, .8), 40), ((1.1, 3.7, -2.7), (-.3, 4.4, .8), 34))
s.shot("poster", 2.2, ((3.7, 2.1, 2.9), (-3.9, 9.6, -1.0), 58), ((3.5, 2.1, 2.7), (-3.9, 10.2, -1.0), 54))
s.shot("yeah", 2.1, ((.9, 4.0, -2.6), (-.3, 4.5, .8), 31), ((.8, 4.0, -2.3), (-.3, 4.5, .8), 28))
s.shot("sodo", 1.8, ((-.9, 3.9, -1.9), (.5, 4.5, -5.6), 30), ((-.8, 3.9, -2.2), (.5, 4.5, -5.6), 27))
s.shot("hand", 2.5, ((1.7, 4.4, .4), (-.2, 4.0, -4.8), 42), ((1.5, 4.5, -.2), (-.3, 4.2, -4.7), 36))
s.shot("orbit", 3.3, ((3.0, 3.6, -5.4), (-.2, 3.7, .8), 47), ((2.6, 3.7, -4.8), (-.2, 3.8, .8), 44))
s.shot("what", 1.7, ((1.2, 3.9, -3.2), (-.25, 4.3, .8), 38), ((1.1, 3.9, -3.0), (-.25, 4.3, .8), 36))
s.shot("nothing", 4.3, (*HC, 37), ((-1.2, 3.8, -1.7), (.45, 4.3, -5.6), 31))
s.shot("finger", 2.6, ((5.0, 4.0, -12.0), (1.0, 3.5, -14.8), 46), ((4.6, 3.9, -12.3), (.8, 3.5, -15.0), 42))
s.shot("fall", 3.6, ((-3.4, 4.4, -4.6), (.9, 4.3, -16), 46), ((-3.1, 4.3, -5.6), (.9, 3.9, -16), 44))
s.shot("grin", 3.6, ((.2, 4.3, -19.4), (.9, 4.1, -13.7), 36), ((.5, 4.3, -18.2), (.9, 4.4, -13.7), 29))
B = s.beats; END = s.now; t_ = lambda n, u=0: B[n][0] + u
s.model("st_alley")

# ---- the wall: real bricks that fall (pybullet), one second after the finger
def wall(hit, T=3.4, fps=60):
    f = f"{HERE}/scenes/s04/build/wall.npz"; os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f): z = np.load(f); return z["p"], z["q"]
    import pybullet as p
    p.connect(p.DIRECT); p.setGravity(0, -30, 0); p.setPhysicsEngineParameter(numSolverIterations=40, fixedTimeStep=1 / 240)
    fl = p.createMultiBody(0, p.createCollisionShape(p.GEOM_BOX, halfExtents=[40, 1, 40]), basePosition=[0, -1, WZ]); p.changeDynamics(fl, -1, lateralFriction=.8, restitution=.1)
    sh = p.createCollisionShape(p.GEOM_BOX, halfExtents=[.745, .372, .35]); ids = []
    for r in range(13):
        for i in range(9 if r % 2 else 8):
            b = p.createMultiBody(1, sh, basePosition=[-5.25 + 1.5 * i - .75 * (r % 2), .375 + .75 * r, WZ]); p.changeDynamics(b, -1, lateralFriction=.6, restitution=.12, angularDamping=.15); ids.append(b)
    R = random.Random(4); at = {}
    for b in ids:
        c = np.array(p.getBasePositionAndOrientation(b)[0]); d = np.linalg.norm(c[:2] - hit[:2]); at[b] = (d / 26, 15 * math.exp(-d / 3.6) + 3.2 + c[1] * .35, c)
    P, Q, done = [], [], set()
    for k in range(int(T * 240)):
        t = k / 240
        for b, (ta, v, c) in at.items():
            if b in done or t < ta: continue
            done.add(b); o = c[:2] - hit[:2]; p.resetBaseVelocity(b, [o[0] * R.uniform(.1, .5), o[1] * .25 + R.uniform(0, 2), -v * R.uniform(.8, 1.15)], [R.uniform(-5, 5) for _ in range(3)])
        if k % 4 == 0: X = [p.getBasePositionAndOrientation(b) for b in ids]; P.append([x[0] for x in X]); Q.append([x[1] for x in X])
        p.stepSimulation()
    p.disconnect(); P, Q = np.array(P), np.array(Q); np.savez_compressed(f, p=P, q=Q); return P, Q
TAP = t_("finger", 1.35); FALL = t_("fall", .95); HIT = np.array([N1[0] + 1.5, 3.55, WZ + .35])
WP, WQ = wall(HIT)
for i in range(WP.shape[1]): s.bake("st_brick_b" if (i * 7) % 5 else "st_brick", FALL, [(*WP[k, i], Rot.from_quat(WQ[k, i])) for k in range(len(WP))], show=[t_("finger"), 999])
for i in range(WP.shape[1]): s.model("st_brick_b" if (i * 7) % 5 else "st_brick", WP[0, i], show=[0, t_("finger")])
s.puff(s.burst(26, (HIT[0], 3.4, WZ), (0, .5, -4), 5, (1.2, 2.6), FALL, (1.4, 2.6), jit=2.5) + s.burst(34, (0, .6, WZ - 2), (0, 1, 1.5), 6, (1.5, 3), FALL + .55, (1.8, 3.2), jit=4, tj=.5), colors=("#C99A7C", "#B98468", "#E0C3A8"), alpha=.5)
s.puff(s.burst(5, HIT, (0, .2, .6), .6, (.12, .3), TAP, (.4, .7), jit=.1), colors=("#C99A7C", "#E0C3A8"), alpha=.5)
s.shake(FALL, .03, .5); s.shake(FALL + .55, .045, .9)

# ---- the can
k0 = 1.55; C0 = np.array([.15, .3, 7.1]); C1 = np.array([H0[0] - .5, .3, H0[2] + 1.0]); stop = t_("shoe", 1.0)
K = [(k0, C0, 0), (k0 + .30, (.3, 1.6, 4.2), 9), (k0 + .62, (.45, .3, 1.4), 16), (k0 + .86, (.3, .95, -.4), 21), (k0 + 1.1, (.15, .3, -1.9), 26)]
ks = [{"t": 0, "pos": r3(C0), "rotZ": PI / 2, "rotX": .5}] + [{"t": t, "pos": r3(p), "rotZ": PI / 2, "rotX": .5 - a, "ease": "linear"} for t, p, a in K]
ks += [{"t": t_("shoe"), "pos": r3([.05, .3, -2.1]), "rotZ": PI / 2, "rotX": -26, "ease": "linear"}, {"t": stop, "pos": r3(C1), "rotZ": PI / 2, "rotX": -33, "ease": "out"}, {"t": END, "pos": r3(C1), "rotZ": PI / 2, "rotX": -33}]
s.model("st_can", C0, id="can", keys=ks)

# ---- the noob
s.char("noob", noob(face="decal_64", autoWalk=True), (0, 0, 15.4), PI)
s.at("noob", -.6, (0, 0, 15.6), PI); s.at("noob", k0 - .05, (0, 0, 8.2), PI, "linear"); s.at("noob", k0 + .35, (0, 0, 7.8), PI, "out"); s.at("noob", t_("can", 3.38), (-.1, 0, 4.4), PI, "quad")
s.at("noob", t_("shoe"), (-.2, 0, 3.0), PI); s.at("noob", t_("shoe", 1.0), N0, PI, "out"); s.at("noob", t_("finger", -.01), N0, PI, "linear")
s.at("noob", t_("finger"), N1, PI)
n = t_("look"); P = t_("poster"); o = t_("orbit"); g = t_("grin")
s.track("noob", (0, {**STAND, "headPitch": .42, "lArmR": .05, "rArmR": .05}), (k0 - .28, {"rLegP": -.6, "lean": .06}, "quad"), (k0, {"rLegP": .95, "lean": -.10}, "out"), (k0 + .22, {"rLegP": .9}), (k0 + .5, {"rLegP": 0, "lean": .04}, "quad"), b=k0 + .5, only=["headPitch", "rLegP", "lean", "headRoll"], breathe=0)
s.track("noob", (k0 + .5, {**STAND, "headPitch": .42}), (t_("only"), {"headPitch": .22, "headRoll": .05}), (t_("only", .5), {"headPitch": .05, "headRoll": -.08}, "quad"), (t_("only", 1.3), {"headPitch": .16}, "quad"),
        (n, {"headPitch": .05, "headRoll": 0}), (n + .5, {"lArmP": .8, "rArmP": .8, "lArmR": .5, "rArmR": .5, "headRoll": .06}, "quad"), (n + 1.5, {"lArmP": .1, "rArmP": .1, "lArmR": .12, "rArmR": .12}, "quad"), (n + 2.0, {"headYaw": .75, "headPitch": -.45, "rArmP": .1, "lArmP": 1.9, "lArmR": .45}, "quad"), (n + 2.9, {"lArmP": .15, "lArmR": .12, "headYaw": .1, "headPitch": .15}, "quad"), (n + 3.6, {"headPitch": .22, "headRoll": -.06}, "quad"),
        (P, {"headYaw": .95, "headPitch": -.62, "headRoll": 0, "lArmP": .12}), (t_("yeah"), {"headYaw": .55, "headPitch": -.25}), (t_("yeah", .55), {"headYaw": 0, "headPitch": .10}, "quad"), (t_("yeah", 1.3), {"headPitch": .18, "headRoll": .05}, "quad"),
        (o, {"headPitch": -.05, "headRoll": 0, "headYaw": -.2}), (o + .8, {"lArmP": .55, "rArmP": .55, "lArmR": .45, "rArmR": .45}, "quad"), (o + 1.4, {"headYaw": .7, "headPitch": -.10}, "quad"), (o + 2.2, {"headYaw": -.7}, "quad"), (o + 3.0, {"headYaw": .2, "headPitch": .25, "lArmP": .9, "rArmP": .9, "lArmR": .15, "rArmR": .15}, "quad"),
        (t_("what"), {"headYaw": 0, "headPitch": .05, "lArmP": .5, "rArmP": .5}), (t_("what", .5), {"headRoll": .10}, "quad"), (t_("what", 1.5), {"lArmP": .2, "rArmP": .2}, "quad"),
        (t_("finger"), {**STAND, "headPitch": .25, "headYaw": -.35, "rArmP": .7}), (t_("finger", .6), {"headYaw": -.25, "headPitch": .10}, "quad"), (TAP, {"rArmP": 1.50, "rArmR": .0}, "quad"), (TAP + .35, {}), (TAP + .7, {"rArmP": 1.30}, "quad"), (t_("fall"), {"rArmP": 1.20, "headYaw": 0, "headPitch": 0}), (FALL, {}), (FALL + .15, {"lean": -.12, "headPitch": -.08, "lArmP": .7, "rArmP": 1.3, "lArmR": .5, "rArmR": .5}, "outBack"), (FALL + 1.6, {"lean": 0, "lArmP": .1, "lArmR": .12, "rArmR": .15}, "quad"),
        (g, {**STAND, "rArmP": 1.35, "rArmR": -.30, "headPitch": .05, "headYaw": -.10}), (g + 1.0, {"headPitch": .18, "headYaw": -.30, "headRoll": .05}, "quad"), (g + 1.9, {"headPitch": .05, "headYaw": -.05}, "quad"), (g + 2.6, {"headPitch": .12, "headYaw": 0, "headRoll": -.10, "rArmP": .2, "rArmR": .12}, "quad"), (END, {"headPitch": .16}), a=k0 + .5, breathe=.5)
s.faces("noob", (0, "decal_64"), (t_("shoe"), "decal_85"), (t_("only"), "decal_64"), (n, "decal_67"), (n + 2.9, "decal_84"), (P, "decal_84"), (t_("sodo"), "decal_85"), (o, "mindblown"), (t_("what"), "decal_85"), (t_("nothing"), "decal_25"), (t_("finger"), "decal_25"), (TAP + .3, "decal_37"), (t_("fall"), "decal_25"), (FALL, "flabbergasted"), (g, "flabbergasted"), (g + 1.0, "decal_25"), (g + 1.9, "decal_71"), (g + 2.6, "sideteeth"))
s.say("noob", "only_one", t_("only", .35)); s.say("noob", "look_at_me", n + .25); s.say("noob", "hate", t_("yeah", .25)); s.say("noob", "what_for", t_("what", .3))

# ---- the hood
DK = {"head": "#0A0A0E", "skin": "#0A0A0E", "arms": "#2A2733", "torso": "#2A2733", "legs": "#1B1A22"}
s.char("hood", {"outfit": False, "face": "blank", "bob": False, "colors": DK, "autoWalk": False, "accessories": [{"file": jmesh("st_hood"), "joint": "neck", "at": [0, 0, 0], "q": [0, 0, 0, 1]}]}, H0, 0)
SH = {**STAND, "rLegP": .42, "rootY": 0, "headPitch": .20}                                                 # a foot on the can
h, bl = t_("hand"), t_("nothing")
s.track("hood", (0, SH), (t_("ran"), {"headPitch": .10}), (t_("ran", .5), {"headRoll": .10}, "quad"), (t_("ran", 1.5), {"rLegP": 0, "headRoll": 0, "headPitch": .16}, "quad"), (t_("ran", 2.3), {"headPitch": .06}, "quad"),
        (t_("hate"), {"rLegP": 0}), (t_("hate", .6), {"headRoll": -.14, "lArmP": .35}, "quad"), (t_("hate", 2.0), {"headRoll": -.06, "lArmP": .05}, "quad"), (t_("sodo"), {"headPitch": .14, "headRoll": 0}), (t_("sodo", .7), {"headPitch": .24}, "quad"), (t_("sodo", 1.3), {"headPitch": .10}, "quad"),
        (h, {"rArmP": .5, "rArmR": .05, "headPitch": .12}), (h + .7, {"rArmP": 1.32}, "outBack"), (o + .4, {"rArmP": 1.32}), (o + 1.2, {"rArmP": .1}, "quad"), (bl, {}), (bl + .35, {"headYaw": .30}, "quad"), (bl + .75, {"headYaw": -.30}, "quad"), (bl + 1.1, {"headYaw": 0}, "quad"), (bl + 1.6, {"rArmP": 1.25, "rArmR": .05, "headPitch": .05}, "quad"), (bl + 2.6, {"rArmP": .25}, "quad"), (bl + 3.2, {"headRoll": .12, "headPitch": .18}, "quad"), (END, {}), breathe=.5)
s.say("hood", "ran_first", t_("ran", .25)); s.say("hood", "hate_him", t_("hate", .25)); s.say("hood", "so_do_i", t_("sodo", .3)); s.say("hood", "blox", h + .75); s.say("hood", "nothing", bl + .2)
s.at("hood", t_("finger"), (0, -60, 0), 0)

# ---- the blox: out of the hand, then round the noob for good
PALM = H0 + [-1.5, 4.55, 1.75]
def path(t, orb):
    u = ease("quad", min(1, max(0, (t - o - .15) / 1.1))); a = PALM + [0, .12 * math.sin(3 * t) - 1.2 * max(0, 1 - (t - h - .35) / .5) ** 2, 0]
    return a * (1 - u) + np.array(orb) * u + [0, 1.0 * math.sin(PI * u), 0]
s.blox("noob", h + .35, END, path=path, rate=1.15, ph=PI * .2)
s.finish()
