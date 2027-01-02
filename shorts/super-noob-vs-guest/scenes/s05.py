"""Scene 5, a hero is born: the tablecloth, the wooden sword, the mirror."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from tools.grip import grip
s = Scene("s05", main="noob", key_dir=(.45, -1, -.55))
F = np.array([0, 0, 400.]); f = lambda *p: np.array(p, float) + F; ART = "/shorts/super-noob-vs-guest/art/"
P0 = f(-4.75, 0, .3); P1 = f(-1.0, 0, -3.6); P2 = f(-1.2, 0, 4.35); P3 = f(4.7, 0, 2.2); MZ, MX = 1.2, 8.0

s.shot("pull", 3.0, (f(2.9, 5.0, -5.9), f(-1.5, 2.9, .4), 54), (f(2.5, 4.9, -5.5), f(-1.7, 2.9, .4), 50))
s.shot("cape", 2.5, (f(2.0, 3.5, 1.2), f(-1.0, 3.7, -3.6), 46), (f(1.5, 3.5, .7), f(-1.0, 3.8, -3.6), 42))
s.shot("sword", 2.3, (f(-5.4, 4.6, 1.3), f(-1.6, 4.7, 5.4), 48), (f(-5.0, 4.6, 1.7), f(-1.5, 4.7, 5.2), 44))
s.shot("mirror", 5.0, (f(1.0, 5.1, -1.0), f(8, 4.1, 2.25), 47), (f(1.5, 5.0, -.8), f(8, 4.2, 2.25), 43))
s.shot("crack", 2.9, (f(2.5, 4.8, -1.7), f(7.5, 4.1, 1.45), 48), (f(2.8, 4.8, -1.5), f(7.5, 4.15, 1.4), 43))
s.shot("oops", 2.3, (f(7.5, 4.3, .4), f(4.8, 4.35, 2.2), 40), (f(7.4, 4.35, .6), f(4.8, 4.45, 2.2), 36))
B = s.beats; END = s.now; t_ = lambda n, u=0: B[n][0] + u

# ---- the flat
s.model("st_flat", F); s.pic(ART + "windowsky.jpg", 4.2, 4.4, f(-4.3, 5.9, -6.87), 0); s.model("st_tv", f(0, 4.75, 5.95)); s.model("st_table2", f(0, 0, .3)); s.model("st_armchair", f(-6.1, 0, -4.9), rotY=.7)
s.lights += [{"pos": r3(f(0, 7.4, -.5)), "color": "#FFD9A0", "intensity": 3.8, "range": 30}, {"pos": r3(f(5, 6.9, -2.0)), "color": "#FFE7C4", "intensity": 1.6, "range": 20, "show": [t_("mirror"), END]}]
TUG = 1.35; GR = 30
s.model("st_cloth", f(0, 2.75, .3), id="cloth", keys=[{"t": 0, "pos": r3(f(0, 2.75, .3))}, {"t": TUG - .45, "pos": r3(f(0, 2.75, .3))}, {"t": TUG, "pos": r3(f(-.25, 2.75, .3)), "ease": "quad"}, {"t": TUG + .15, "pos": r3(f(-4.2, 2.9, .3)), "ease": "in"}], show=[0, TUG + .15])
def toss(name, p, v, w, floor=.1, smash=True, seed=0, yaw0=0.0):
    """what stood on the cloth: dragged off, falls, breaks"""
    p = np.array(p, float); v = np.array(v, float); rows = [(*p, Rot.from_euler("y", yaw0))] * 2; t = 0; q = p.copy(); r = Rot.from_euler("y", yaw0); dt = 1 / 60; vv = v.copy(); fl = F[1] + floor; end = None
    while t < 2.2:
        t += dt; vv[1] -= GR * dt
        if q[1] <= 2.85 and abs(q[0]) < 2.9 and vv[1] < 0: vv[1] = 0                                   # still on the table
        q = q + vv * dt; r = Rot.from_rotvec(np.array(w) * dt) * r
        if q[1] < fl:
            q[1] = fl
            if smash: end = t; break
            vv *= [.35, -.25, .35]; w = np.array(w) * .3
            if abs(vv[1]) < 1.2: vv[1] = 0; r = Rot.from_euler("xyz", [PI / 2, 0, .5]); w = np.zeros(3)
        rows.append((*q, r))
    s.model(name, p, show=[0, TUG + .03], rotY=yaw0); s.bake(name, TUG + .03, rows, show=[TUG + .03, TUG + .03 + end if end else END])
    if end: s.chips(s.burst(22, q + [0, .15, 0], (vv[0] * .3, 3.2, vv[2] * .3), 3.2, (.08, .26), TUG + .03 + end, 9, jit=.3), ("#F4F2EC", "#DEDAD0", "#C9D6E2"), floor=F[1] + .05); s.shake(TUG + .03 + end, .012, .25)
toss("st_bowl", f(-.1, 2.8, -.75), (-9, 3.0, -2.6), (2, 0, 6)); toss("st_plate", f(-1.9, 2.8, .9), (-8, 3.6, 2.4), (3, 0, 9)); toss("st_plate", f(2.1, 2.8, 1.0), (-6.5, 4.6, -3.2), (-4, 0, 7)); toss("st_cereal", f(1.55, 2.78, -.35), (-7.5, 3.6, -3.4), (-5, 2, 4), floor=.38, smash=False, yaw0=PI + .22)
s.chips(s.burst(60, f(-1.2, 3.4, -1.4), (-4, 3, -3), 3.5, (.08, .16), TUG + .1, 9, jit=.5), ("#F28A1E", "#FFB347"), floor=F[1] + .05)

# ---- the wooden sword (a placeholder): off the wall, into the hand
GRAB = t_("sword", 1.05)
s.model("st_sword", f(-2.0, 6.0, 6.85), rotY=PI / 2, show=[0, GRAB])

# ---- the noob, and the one in the mirror
GP = {"rArmP": 1.0, "rArmR": .15}
def sw(side, show):
    j = "rsh" if side < 0 else "lsh"; p = {"rArmP": 1.0, "rArmR": .15, "lArmP": 1.0, "lArmR": .15}
    return {"file": jmesh("st_sword"), "joint": j, **grip(j, p, [side * 1.72, 2.72, 1.42], [-62, 0, 0]), "show": show}
ck = [(0, .5), (t_("cape", .9), .5), (t_("cape", 1.05), 2.0), (t_("cape", 1.9), .7), (t_("mirror"), .6), (t_("mirror", 1.1), 1.2), (t_("mirror", 2.0), .5), (END, .4)]
CP = [{**a, "show": [t_("cape", .98), END]} for a in cape(ck)]
s.char("noob", noob(face="decal_37", extra=[*CP, {"file": jmesh("st_cloth_ball"), "joint": "rsh", **grip("rsh", {"rArmP": 1.2}, [-1.5, 3.05, 1.7]), "show": [TUG + .12, t_("cape", .98)]}, sw(-1, [GRAB, END])]), P0, PI / 2, autoWalk=False)
s.char("twin", noob(face="decal_37", extra=[*cape(ck), sw(1, [t_("mirror"), END])]), (0, -60, 0), -PI / 2, autoWalk=False)
s.at("noob", 0, P0, PI / 2); s.at("noob", TUG - .1, P0, PI / 2, "linear"); s.at("noob", TUG + .18, P0 - [1.0, 0, 0], PI / 2, "out"); s.at("noob", t_("cape", -.01), P0 - [1.0, 0, 0], PI / 2, "linear")
s.at("noob", t_("cape"), P1, .45); s.at("noob", t_("sword", -.01), P1, .45, "linear"); s.at("noob", t_("sword"), P2, 0); s.at("noob", GRAB + .2, P2, 0, "linear"); s.at("noob", GRAB + .75, P2, -2.15, "quad"); s.at("noob", t_("mirror", -.01), P2, -2.15, "linear")
s.at("noob", t_("mirror"), P3, PI / 2); s.at("noob", t_("crack", .5), P3, PI / 2, "linear"); s.at("noob", t_("crack", 1.0), P3 + [1.15, 0, 0], PI / 2, "quad"); s.at("noob", t_("crack", 2.0), P3 + [1.15, 0, 0], PI / 2, "linear"); s.at("noob", t_("crack", 2.35), P3 + [.1, 0, 0], PI / 2, "out"); s.at("noob", t_("oops"), P3 + [.1, 0, 0], PI / 2, "linear"); s.at("noob", t_("oops", .9), P3 + [.1, 0, 0], PI / 2 + .55, "quad")
c, w, m, k, o = t_("cape"), t_("sword"), t_("mirror"), t_("crack"), t_("oops"); TAP = k + 1.3
HIP = {"lArmP": .25, "lArmR": .95, "rArmP": .25, "rArmR": .95}
K = [(0, {**STAND, "lArmP": 1.15, "rArmP": 1.15, "lArmR": -.05, "rArmR": -.05, "headPitch": .20}), (TUG - .5, {"headPitch": .12}), (TUG - .05, {"lean": .18, "lArmP": 1.35, "rArmP": 1.35}, "quad"), (TUG + .15, {"lean": -.28, "lArmP": .9, "rArmP": 1.3, "headPitch": .05}, "out"), (TUG + .75, {"lean": 0, "lArmP": .1, "lArmR": .12, "rArmP": 1.2, "rArmR": 0}, "quad"), (TUG + 1.1, {"headYaw": -.4}, "quad"),
     (c, {**STAND, "rArmP": 1.2}), (c + .55, {"rArmP": .7, "rArmR": .6, "twist": -.3}, "quad"), (c + .98, {"rArmP": 2.9, "rArmR": .4, "lArmP": 2.3, "lArmR": .3, "twist": .15, "headPitch": -.08}, "quad"), (c + 1.35, {"rArmP": 1.35, "lArmP": 1.35, "rArmR": -.55, "lArmR": -.55, "twist": 0, "headPitch": .1}, "quad"), (c + 1.85, {**HIP, "headPitch": -.18}, "outBack"),
     (w, {**STAND, "headPitch": -.35}), (GRAB - .5, {}), (GRAB - .05, {"rArmP": 2.55, "rArmR": .05}, "quad"), (GRAB, {"rArmP": 2.5}), (GRAB + .7, {"rArmP": 1.15, "rArmR": .15, "headPitch": -.05}, "quad"),
     (m, {**STAND, **HIP, "lArmR": .5, "rArmP": 1.0, "rArmR": .15, "headPitch": -.05}), (m + .9, {}), (m + 1.25, {"rArmP": 2.75, "rArmR": .25, "headPitch": -.25, "lean": -.06}, "outBack"), (m + 2.5, {"headPitch": -.22}), (m + 2.85, {"rArmP": 1.0, "rArmR": .15, "lArmP": 1.25, "lArmR": .30, "headPitch": .05, "headRoll": -.20, "lean": 0}, "outBack"), (m + 4.0, {"headRoll": -.24}), (m + 4.4, {**HIP, "rArmP": .5, "rArmR": .15, "headRoll": 0, "headPitch": -.10}, "quad"),
     (k, {**STAND, "rArmP": .5}), (k + .9, {"lArmP": .9, "headPitch": 0}, "quad"), (TAP, {"lArmP": 1.50, "lArmR": .02, "headRoll": .12}, "out"), (TAP + .25, {"lArmP": 1.35}, "quad"), (TAP + .7, {"headRoll": 0}), (TAP + .95, {"lArmP": .7, "lArmR": .5, "lean": -.12, "headPitch": .05}, "outBack"),
     (o, {**STAND, "rArmP": .5, "headYaw": -.1}), (o + .5, {"headYaw": -.50}, "quad"), (o + 1.0, {"headYaw": .25}, "quad"), (o + 1.5, {"headYaw": 0, "headRoll": .10, "lArmP": .9, "lArmR": .55, "rArmP": .9, "rArmR": .55}, "quad"), (END, {"headRoll": .14})]
def flip(p):
    q = {}
    for n, v in p.items():
        g = n if n[0] not in "lr" or n in ("lean", "rootY") else ("r" if n[0] == "l" else "l") + n[1:]
        q[g] = -v if n in ("headYaw", "headRoll", "twist", "tilt") or n.endswith(("ArmX", "LegX")) else v
    return q
s.track("noob", *K, breathe=.5); s.track("twin", *[(q[0], flip(q[1]), *q[2:]) for q in K if q[0] >= m], breathe=.5)
for t in [m + i / 12 for i in range(int((END - m) * 12) + 1)]:
    p = s.where("noob", t); s.at("twin", t, (2 * MX - p[0], 0, p[2]), -PI / 2, "step")
Fc = ((0, "decal_37"), (TUG, "flabbergasted"), (TUG + .8, "caught2"), (c, "decal_71"), (c + 1.5, "decal_73"), (w, "decal_73"), (GRAB + .6, "sideteeth"), (m, "decal_73"), (m + 1.2, "bigbusiness"), (m + 2.8, "sideteeth"), (m + 4.3, "decal_71"), (k, "decal_71"), (TAP + .7, "flabbergasted"), (o, "caught1"), (o + 1.0, "caught2"), (o + 1.5, "chuckles"))
s.faces("noob", *Fc); s.faces("twin", *[q for q in Fc if q[0] >= m])
s.pic(ART + "mirror_crack.png", 4.6, 4.6, f(MX - .12, 4.2, 1.0), -PI / 2, unlit=False, show=[TAP, END])
s.chips(s.burst(16, f(MX - .2, 4.0, 1.0), (-2.5, 1.5, 0), 1.6, (.05, .14), TAP + .02, 9, jit=.3), ("#DDEBF5", "#FFFFFF", "#9FC3DA"), floor=F[1] + .05); s.shake(TAP, .02, .35)

# ---- the blox goes round him, and round the one in the mirror
rows = s.blox("noob", 0, END, r=2.35, rate=1.05, ph=.6, light=True)
mr = [(2 * MX - q[0], q[1], q[2], q[3]) for q in rows[int(m * 60):]]
s.props.append({"id": "blox2", "model": jmesh("st_blox"), "size": [1, 1, 1], "scale": .8, "pos": r3(mr[0][:3]), "noShadow": True, "noContact": True, "noCollide": True, "show": [m, END], "bake": s.bake(None, m, mr)})
s.finish()
