"""Scene 6, two ways to save a cat; the bin; the pigeon."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from tools.grip import grip
import sets.city.street as street
s = Scene("s06", main="noob", key_dir=(.5, -1, -.42), shadow=34)
G = np.array([0, 0, 1000.]); g = lambda *p: np.array(p, float) + G                # the street, far behind the park
OVER = {"keyDir": [.05, -1, .12]}
CY = PI / 2; GK, NK = 1.8, 1.3                                                    # how the trees are turned, and their sizes
GT, NT = np.array([-46, 0, -9.]), np.array([3, 0, -8.])
br = lambda T, k, ry: T + Rot.from_euler("y", ry).apply(np.array([3.0, 3.86, 1.55]) * k)
L0 = np.array([-7.5, 0, -1.0]); BOW = np.array([11.0, 0, -6.2])
FT = np.array([-26, 0, 12.]); BIN1 = np.array([36, 0, 4.8]); BIN2 = np.array([26.5, PV, -13.6])

s.shot("rescue", 4.3, ((-50.4, 3.0, 7.4), (-47.9, 5.6, -4.5), 52), ((-50.0, 3.2, 6.8), (-47.3, 3.9, -2), 48))
s.shot("aww", 2.0, ((-47.9, 4.2, 5.6), (-45.9, 3.8, -.6), 44), ((-47.7, 4.2, 5.1), (-45.9, 3.9, -.6), 40))
s.shot("land", 2.5, ((.6, 2.2, 4.6), (-7.2, 3.6, -1.0), 50), ((.2, 2.2, 4.2), (-7.2, 3.6, -1.0), 47))
s.shot("back", 1.7, ((-3.6, 3.2, 1.4), (-7.4, 4.3, -1.0), 38), ((-3.9, 3.2, 1.2), (-7.4, 4.4, -1.0), 34))
s.shot("spin", 2.9, ((3.4, 3.0, 11.5), (1.6, 5.2, -5), 56), ((4.6, 3.0, 10.5), (4.0, 4.8, -6), 52))
s.shot("silence", 2.2, ((17.6, 3.4, -4.0), (10.6, 4.0, -6.4), 42), ((17.0, 3.5, -4.1), (10.6, 4.1, -6.4), 38))
s.shot("slide", 2.1, ((9.0, 3.4, 7.5), (3.0, 7.6, -7), 58), ((8.6, 3.4, 7.0), (3.0, 7.8, -7), 55))
s.shot("cat", 2.3, ((13.6, 2.9, -18.0), (5.6, 3.8, -11), 42), ((13.4, 2.6, -17.6), (8.2, 2.4, -11.4), 42))
s.shot("granny", 2.5, ((8.6, 2.7, 2.7), (2.6, 3.9, .2), 44), ((7.8, 2.7, 2.4), (2.6, 4.2, .2), 38), light=OVER)
s.shot("boom", 3.6, ((16.6, 3.9, -3.9), (10.8, 4.0, -6.5), 41), ((16.2, 3.9, -4.0), (10.8, 3.9, -6.5), 38), light={"keyDir": [.5, -1, -.42]})
s.shot("orange", 3.4, ((21.5, 2.4, 3.4), (7, 3.2, -.6), 46), ((20.6, 1.5, 2.9), (9, 2.0, .2), 42))
s.shot("grandson", 2.4, ((10.6, 3.5, 2.6), (16.2, 3.5, .8), 40), ((10.9, 3.5, 2.5), (16.2, 3.6, .8), 36), hide=["noob"])
s.shot("bin1", 2.9, ((40.6, 4.0, 11.2), (35.6, 3.9, 4.4), 46), ((40.1, 4.0, 10.6), (35.6, 3.9, 4.4), 43), hide=["noob"], hideProps=["blox"])
s.shot("bin2", 1.9, (g(31.6, 4.0, -7.0), g(25.4, 3.9, -13.4), 46), (g(31.1, 4.0, -7.6), g(25.4, 3.9, -13.4), 42))
s.shot("glass", 2.2, (g(33, 5.5, 3.0), g(-4, 9.5, -15), 60), (g(32.4, 5.5, 2.8), g(-4, 9.5, -15), 58))
s.shot("whoops", 1.6, (g(29.8, 4.2, -9.0), g(25.2, 4.3, -13.0), 36), (g(29.5, 4.2, -9.3), g(25.2, 4.4, -13.0), 32))
FX = lambda t: 22 - 8.6 * (t - B["wave"][0])
s.shot("wave", 2.7, ((9, 17.6, 21.5), (22.5, 15.2, 12), 46), ((-14.2, 17.6, 21.5), (-.7, 15.2, 12), 46), ease="linear")
s.shot("pigeon", 2.2, ((-9.5, 16.8, 19.0), (-2.8, 16.4, 12), 42), ((-20.0, 16.8, 19.0), (-13.0, 16.2, 12), 42), ease="linear")
s.shot("drop", 1.9, ((-13.5, 3.2, 20.5), (-24.5, 9.5, 12), 54), ((-13.5, 3.2, 20.5), (-25.5, 4.0, 12), 50), ease="in")
s.shot("nobody", 3.6, ((-21.6, 3.7, 18.9), (-26.0, 3.5, 12.6), 43), ((-22.0, 3.7, 18.3), (-26.0, 3.7, 12.6), 38))
s.shot("everybody", 2.5, ((-26.3, 7.6, 21.5), (-25.9, 2.3, 8), 50), ((-26.3, 8.6, 24.5), (-25.9, 2.2, 8), 56))
B = s.beats; END = s.now; t_ = lambda n, u=0: B[n][0] + u

# ---- the park and the two trees
s.model("st_park"); s.model("st_fountain", FT)
GY = -PI / 2
for n in ("st_stump", "st_treetop"): s.model(n, GT, rotY=GY, scale=GK)
s.model("st_stump", NT, rotY=CY, scale=NK)
CUT = t_("spin", 1.95); SL = t_("slide", .35); TT = SL + .9; BOOM = t_("boom", .95); PVT = NT + np.array([0, 4.6 * NK, 1.15 * NK])
def top(t):
    u = ease("quad", (t - SL) / 1.1); sl = np.array([0, -.25, 1.0]) * 1.15 * u; th = 1.66 * (max(0, t - TT) / (BOOM - TT)) ** 3.0 if t < BOOM else 1.66 - .10 * abs(math.sin(9 * (t - BOOM))) * math.exp(-4 * (t - BOOM))
    R = Rot.from_euler("x", th); return (*(PVT + R.apply(NT + sl - PVT)), R * Rot.from_euler("y", CY))
s.bake("st_treetop", 0, [top(0)] * 2, show=[0, SL], scale=NK); s.bake("st_treetop", SL, [top(SL + i / 30) for i in range(int((BOOM + 1.3 - SL) * 30))], 30, show=[SL, END], scale=NK)
LEAF = ("#3F9B3A", "#58B544", "#2F7F33", "#7CC653"); DUST = ("#D9CDB6", "#C7B99E", "#EADFC9")
s.chips(s.burst(20, NT + [0, 10, 2], (0, -1, 1), 2, (.12, .22), SL, 6, jit=4, tj=3.5), LEAF, floor=.05, g=4)
s.chips(s.burst(90, (4, 3.0, -5), (11, 5, 0), 5, (.14, .30), BOOM, 9, jit=3, tj=.5), LEAF, floor=.05, g=9); s.puff(s.burst(34, (3, 1.5, -3), (9, 1.2, -.5), 4, (1.6, 3.2), BOOM, (1.6, 2.8), jit=3, tj=.35), colors=DUST, alpha=.6)
s.puff(s.burst(46, (3, 1.0, 1), (0, 1, 0), 2.6, (2.0, 3.8), t_("orange") - .5, (1.4, 2.6), jit=4, tj=.4), colors=DUST, alpha=.62); s.chips(s.burst(60, (4, 7, 2), (0, 0, 0), 3, (.14, .28), t_("orange") - .3, 9, jit=4, tj=1.2), LEAF, floor=.05, g=5)
s.shake(BOOM, .085, 1.0); s.shake(BOOM + .35, .03, .6)
s.box([5.4, .035, .05], NT + [0, 4.4 * NK, 1.9], "#FFFFFF", glow="#FFFFFF", rotZ=-.25, show=[CUT, CUT + .12]) if 0 else None
o = t_("orange"); OA, OB = np.array([9.2, .3, .6]), np.array([14.6, .3, 1.7])
s.model("st_orange", OA, keys=[{"t": o, "pos": r3(OA), "rotZ": 0}, {"t": o + .8, "pos": r3(OA), "rotZ": 0}, {"t": o + 2.5, "pos": r3(OB), "rotZ": -9.0, "ease": "out"}, {"t": END, "pos": r3(OB), "rotZ": -9.0}], show=[o + .7, t_("bin1")])

# ---- the cats
C1, C2 = br(GT, GK, GY), br(NT, NK, CY); GH = C1 + np.array([0, -3.05, 1.75]); GD = np.array([C1[0], .55, -.6]); GIRL = GD + np.array([3.15, -.55, 0])
r = 0; 0
s.char("guest", guest([(0, .7), (4.3, .4), (t_("bin1"), .5), (END, .5)]), (C1[0] + 1.5, .3, GH[2] + 1.2), PI)
T1, T2, T3 = 1.35, 1.85, 3.1
s.at("guest", 0, GH + [1.0, -3.0, 1.0], PI); s.at("guest", T1, GH, PI, "quad"); s.at("guest", T2, GH, PI, "linear"); s.at("guest", T3, GD, PI / 2, "quad", turn=T3 - T2); s.at("guest", t_("land"), GD, PI / 2, "linear"); s.at("guest", t_("land", .01), (0, -60, 0), 0)
rows = []
for i in range(int((t_("aww", .2) - T2) * 60)):
    t = T2 + i / 60; u = ease("quad", (t - T2) / (T3 - T2)); a = PI - PI / 2 * u; p = GH + (GD - GH) * u; rows.append((*(p + Rot.from_euler("y", a).apply([0, 3.02, 1.62])), Rot.from_euler("y", a + PI * .25)))
s.model("st_cat_sit", C1, rotY=.4, show=[0, T2]); s.bake("st_cat_sit", T2, rows, show=[T2, 3.72])
w = GIRL + np.array([-1.35, 3.0, 0]); s.model("st_cat_sit", w, rotY=-PI / 2 + .9, show=[3.72, t_("land")])
s.track("guest", (0, {**STAND, **FLOAT}), (T1 - .4, {"lArmP": .5, "rArmP": .5}), (T1 + .2, {"lArmP": 1.25, "rArmP": 1.25, "lArmR": -.12, "rArmR": -.12, "headPitch": .12}, "quad"), (3.72, {}), (4.2, {"lArmP": .15, "rArmP": .15, "lArmR": .3, "rArmR": .3}, "quad"), (5.0, {"headRoll": .14}, "quad"), b=t_("land"), breathe=.4)
s.char("girl", person("girl"), GIRL, -PI / 2); s.track("girl", (0, {**STAND, "headPitch": -.35, "lArmP": 1.9, "rArmP": 1.9}), (3.2, {"headPitch": -.05, "lArmP": 1.3, "rArmP": 1.3, "lArmR": -.15, "rArmR": -.15}, "quad"), (5.0, {"headRoll": .16, "headPitch": .18}, "quad"), b=t_("land"))
ring = [("boy", (-42.6, 0, -2.9), -1.3), ("teacher", (-40.8, 0, -.6), -1.5), ("man", (-44.9, 0, -4.6), -1.1), ("littlegirl", (-43.0, 0, .6), -1.6)]
for i, (n, p, y) in enumerate(ring): s.char(n, person(n), p, y); s.track(n, (0, {**STAND, "headPitch": -.35}), (1.8 + .1 * i, {"headPitch": -.35}), (3.3, {"headPitch": 0}, "quad"), (4.6 + .1 * i, {"lArmP": 2.2, "rArmP": 2.2, "lArmR": .45, "rArmR": .45, "headRoll": .14 * (-1) ** i}, "quad"), b=t_("land"))
for n in ("girl", "boy", "teacher", "man", "littlegirl"): s.faces(n, (0, "decal_72"), (4.4, {"girl": "chuckles", "boy": "decal_43", "teacher": "decal_27", "man": "decal_94", "littlegirl": "decal_43"}[n]))
s.say("girl", "aww", t_("aww", .2))
c = t_("cat"); K = [(C2, 0), (C2, .7)]; J0 = c + .75; J1 = J0 + .4; gnd = np.array([7.6, 0, -11.4]); away = np.array([17.5, 0, -12.6])
s.model("st_cat2_sit", C2, rotY=.9, show=[0, J0])
s.bake("st_cat2_w0", J0, [(*(C2 * (1 - u) + gnd * u + [0, 1.3 * math.sin(PI * min(1, u * 1.15)) * (1 - u), 0]), Rot.from_euler("yx", [PI / 2, .6 * (u - .4)])) for u in [i / 24 for i in range(25)]], show=[J0, J1])
for j in (0, 1):
    for k in range(j, 34, 2): s.model(f"st_cat2_w{j}", gnd + (away - gnd) * (k + .5) / 34, rotY=yaw(gnd, away), show=[J1 + k / 8, J1 + (k + 1) / 8])

# ---- the noob
SP = {"rArmP": 1.0, "rArmR": .15}
SW = {"file": jmesh("st_sword"), "joint": "rsh", **grip("rsh", SP, [-1.72, 2.72, 1.42], [-62, 0, 0])}
BK = {"file": jmesh("st_sword"), "joint": "root", **grip("root", {}, [-1.0, 4.9, -.78], [0, 90, -52])}
SH = t_("silence", 1.15)
ck = [(t_("land"), 2.2), (t_("land", 1.3), .6), (t_("spin", .2), .6), (t_("spin", .6), 1.8), (t_("spin", 2.4), .6), (BOOM, .5), (BOOM + .15, 2.0), (BOOM + 1.5, .7), (t_("bin2"), .4), (t_("wave", -.01), .4), (t_("wave"), 2.0), (t_("drop", .2), 2.2), (t_("nobody"), .2), (END, .2)]
s.char("noob", noob(hero=ck, face="decal_73", autoWalk=True, extra=[{**SW, "show": [t_("land"), SH]}, {**BK, "show": [SH, END]}]), (0, -60, 0), PI / 2)
n = t_("land"); LD = n + .55
s.at("noob", n, L0 + [-9, 15, 0], PI / 2); s.at("noob", LD, L0, PI / 2, "in"); s.at("noob", t_("back"), L0, PI / 2, "linear"); s.at("noob", t_("spin", .25), L0, PI / 2, "linear")
b = t_("back"); q = t_("spin"); J = q + .95
s.at("noob", J, (-2.2, 0, -2.6), yaw((-7.5, -1), (3, -5)), "in"); V = [(0, (-2.2, 0, -2.6), 0), (.25, (-.6, 2.6, -3.4), 2 * PI), (.5, (.9, 4.0, -4.0), 4 * PI), (.75, (2.2, 4.3, -4.4), 5 * PI), (1.0, (3.2, 4.0, -4.6), 5 * PI + PI / 2), (1.25, (6.4, 2.3, -5.4), 6 * PI + PI / 2), (1.5, BOW, 6 * PI + PI / 2)]
for u, p, a in V: s.at("noob", J + u, p, a + (0 if u else 0), "linear", turn=.01)
s.at("noob", t_("bin1"), BOW, 6 * PI + PI / 2, "linear")
CR = {**STAND, "lLegP": .9, "rLegP": -.7, "rootY": -.45, "lean": .30, "lArmR": .8, "rArmR": .9, "lArmP": -.3, "rArmP": .6, "headPitch": .1}
bo = t_("boom")
s.track("noob", (n, {**STAND, "rArmP": 2.9, "lArmP": -.2, "lLegP": .7, "rLegP": -.2}), (LD, {**CR, "rootY": -.7}, "linear"), (LD + .7, CR), (LD + 1.3, {**STAND, **SP, "headPitch": -.12, "lArmP": .2, "lArmR": .7}, "outBack"), (b, {}), (b + .3, {"lArmP": 1.35, "lArmR": .25}, "outBack"), (b + 1.3, {"lArmP": 1.3, "headPitch": .05}), (q + .25, {"lean": .3, "lArmP": -.4, "rArmP": -.3}, "quad"),
        (J, {"lean": .2}), (J + .2, {"lArmR": 1.3, "rArmR": 1.4, "lArmP": .2, "rArmP": .2, "lean": 0}, "quad"), (J + .62, {"rArmP": 2.2, "rArmR": 1.0, "twist": .5}, "quad"), (CUT - .03, {"rArmP": 1.9, "twist": .7}), (CUT + .15, {"rArmP": 1.35, "rArmR": -.6, "twist": -.7, "lean": .15}, "out"), (J + 1.5, {**CR, "rArmP": 1.3, "rArmR": 1.2}, "quad"), (q + 2.9, {}),
        (t_("silence"), {**CR, "rArmP": 1.3, "rArmR": 1.0}), (t_("silence", .45), {**STAND, **SP, "headPitch": .1}, "quad"), (SH - .02, {"rArmP": 2.9, "rArmR": .25}, "quad"), (SH + .35, {"rArmP": .2, "rArmR": .9, "lArmP": .2, "lArmR": .9, "headPitch": -.12}, "outBack"),
        (bo, {"rArmP": .2, "rArmR": .9, "lArmP": .2, "lArmR": .9, "headPitch": -.12}), (BOOM, {}), (BOOM + .12, {"lean": .10, "headPitch": .05}, "out"), (BOOM + .5, {"lean": 0, "headPitch": -.10}, "quad"), (BOOM + .95, {"rArmP": 1.2, "rArmR": -.55, "lArmP": .1, "lArmR": .9}, "quad"), (BOOM + 1.35, {"lean": .62, "headPitch": .25}, "quad"), (BOOM + 2.1, {}), (BOOM + 2.6, {"lean": 0, "headPitch": -.1, "rArmP": .2, "rArmR": .9}, "quad"), (t_("orange"), {}), b=t_("bin1"), breathe=.4)
s.say("noob", "stand_back", b + .3); s.say("noob", "welcome", BOOM + 1.05)
s.puff(s.burst(26, L0 + [0, .3, 0], (0, 1, 0), 6, (1.0, 2.0), LD, (.8, 1.6), jit=1), colors=DUST); s.chips(s.burst(50, L0 + [0, .3, 0], (0, 8, 0), 5, (.15, .55), LD, 20, jit=1), ("#C9C3B8", "#A9A296", "#8C867C"), floor=.05); s.shake(LD, .06, .7)
s.props.append({"decal": "/assets/props/wall_crack.png", "size": [10, 10], "pos": r3(L0 + [0, .07, 0]), "rotX": PI / 2, "show": [LD, END], "noContact": True, "noCollide": True})
for i in range(9): a = i * .7 + .2; s.box([1.5, .3, 1.1], L0 + np.array([1.9 * math.cos(a), .10, 1.5 * math.sin(a)]), "#BDB7AB", rotY=round(-a, 3), rotZ=.28 + .1 * (i % 3), show=[LD, END])
bl = [[t_("land"), t_("bin2")], [t_("bin2"), t_("wave")]]
s.blox("noob", t_("land"), t_("bin1"), id="blox", r=2.7, rate=1.2, ph=.3); s.blox("noob", t_("bin2"), t_("wave"), id="bloxb", r=2.6, rate=1.2, ph=2.2)

# ---- Grandma goes by; nobody ever says what happened
gr = t_("granny"); s.char("granny", person("granny", extra=[{"file": jmesh("st_bag2"), "joint": "rsh", **grip("rsh", {"rArmP": .25, "rArmR": .2}, [-1.95, 2.0, .5])}]), (0, -60, 0), PI / 2, autoWalk=True)
s.at("granny", t_("slide"), (-4.0, 0, .2), PI / 2); s.at("granny", gr, (-.1, 0, .2), PI / 2, "linear"); s.at("granny", gr + .95, (2.2, 0, .2), PI / 2, "out"); s.at("granny", bo, (2.2, 0, .2), PI / 2, "linear"); s.at("granny", bo + .01, (0, -60, 0), PI / 2)
s.track("granny", (gr - 3, {"rArmP": .25, "rArmR": .2, "headPitch": .1}), (gr + .9, {"headPitch": .1}), (gr + 1.4, {"headPitch": -.35, "headYaw": .6}, "quad"), (gr + 2.5, {"headPitch": -.5}), b=bo, only=["rArmP", "rArmR", "headPitch", "headYaw"])
s.faces("granny", (0, "granny"), (gr + 1.35, "flabbergasted"))
DIM = [[gr + .2, 0], [gr + 1.5, .85], [bo - .01, .95], [bo, 0]]
s.char("grandson", person("grandson"), (0, -60, 0), -PI / 2, autoWalk=False); gs = t_("grandson"); s.at("grandson", gs, (16.4, 0, .9), -PI / 2); s.at("grandson", t_("bin1"), (0, -60, 0), 0)
s.track("grandson", (gs, {**STAND, "headPitch": .25}), (gs + .5, {"headPitch": .05, "headYaw": .25}, "quad"), (gs + 1.3, {"headYaw": -.25}, "quad"), (gs + 2.2, {"headYaw": 0, "headRoll": .1}, "quad")); s.faces("grandson", (0, "decal_72"), (gs, "decal_85"), (gs + 1.5, "decal_64")); s.say("grandson", "grandma", gs + .4)
s.faces("noob", (n, "decal_84"), (LD + 1.0, "decal_73"), (b + .25, "decal_84"), (b + 1.4, "decal_73"), (J, "decal_84"), (t_("silence"), "decal_40"), (SH + .3, "decal_71"), (bo, "decal_71"), (BOOM + .7, "sideteeth"), (t_("orange"), "sideteeth"), (t_("bin2"), "decal_73"), (t_("bin2", 1.2), "sideteeth"), (t_("whoops"), "caught1"), (t_("whoops", .7), "caught2"), (t_("wave"), "chuckles"), (t_("pigeon", 1.0), "mindblown"), (t_("pigeon", 1.5), "flabbergasted"), (t_("drop"), "nooo"), (t_("nobody"), "decal_85"), (t_("nobody", 1.5), "decal_25"), (t_("nobody", 2.7), "caught1"), (t_("everybody"), "decal_64"))

# ---- two bins on fire
def fire(p, a, z, end):
    L = s.burst(int((end - a) * 46), p + np.array([0, 2.75, 0]), (0, 3.4, 0), .8, (.55, 1.15), a - .5, (.35, .6), jit=.45, tj=end - a + .1); s.puff(L, colors=("#FF8A1F", "#FFC13B", "#FF5A1A"), alpha=.95, grow=.5, rise=2.5)
    s.pic("/assets/fx/glow.png", 5, 5, p + np.array([0, 3.4, 0]), billboard=True, add=True, show=[a - .5, end], fade=[[a, .55]]); s.lights.append({"pos": r3(p + np.array([0, 4, .5])), "color": "#FF9A3C", "intensity": 3, "range": 12, "show": [a - .4, end]})
    s.puff(s.burst(14, p + np.array([0, 2.8, 0]), (0, 2, 0), .7, (.6, 1.3), end, (1, 1.8), jit=.4, tj=.5), colors=("#E8ECEF", "#C9CFD4"), alpha=.5, rise=3)
b1, b2 = t_("bin1"), t_("bin2"); PO = b1 + 1.15; OUTF = PO + .45; fire(BIN1, b1, 0, OUTF)
GB = BIN1 + np.array([-2.9, .9, .3]); s.at("guest", b1, GB, PI / 2); s.at("guest", b1 + 1.4, GB + [0, .15, 0], PI / 2, "quad"); s.at("guest", b2 - .01, GB, PI / 2, "quad"); s.at("guest", b2, (0, -60, 0), 0)
CP = {"rArmP": 1.55, "rArmR": .05}
s.chars["guest"]["accessories"] += [{"file": jmesh("st_glasscup"), "joint": "rsh", **grip("rsh", CP, [-1.45, 3.65, 2.05], [0, 0, 0]), "show": [b1, PO]}, {"file": jmesh("st_glasscup"), "joint": "rsh", **grip("rsh", CP, [-1.45, 3.45, 2.35], [115, 0, 0]), "show": [PO, b2]}]
s.at("guest", b1, GB + [0, 0, -1.45], PI / 2); s.track("guest", (b1, {**STAND, **FLOAT, **CP, "headPitch": .3}), (PO, {}), (b1 + 2.3, {"headPitch": .25}), (b1 + 2.7, {"headPitch": .05, "headRoll": .12}, "quad"), a=b1, b=b2, breathe=.4)
s.chips(s.burst(26, GB + [2.35, 3.9, 0], (.8, -.5, 0), .5, (.08, .16), PO, .55, jit=.1, tj=.4), ("#9FD8F2", "#CBEBFA"), floor=.05, g=26)
b2b = g(*BIN2); CL = b2 + 1.05; fire(b2b, b2, 0, CL); s.at("noob", b2, b2b + [-2.6, 0, .6], PI / 2 - .25); s.at("noob", t_("glass"), b2b + [-2.6, 0, .6], PI / 2 - .25, "linear"); s.at("noob", t_("whoops"), b2b + [-2.6, 0, .6], PI / 2 - .25)
s.track("noob", (b2, {**STAND, "lArmP": .9, "rArmP": .9, "lArmR": .7, "rArmR": .7}), (CL - .35, {"lArmP": 1.45, "rArmP": 1.45, "lArmR": 1.2, "rArmR": 1.2, "lean": -.1}, "quad"), (CL, {"lArmP": 1.1, "rArmP": 1.1, "lArmR": -.64, "rArmR": -.64, "lArmX": -.24, "rArmX": .24, "lean": .12}, "in"), (CL + .5, {}), (t_("glass"), {"lean": 0}), (t_("whoops"), {"headYaw": 0}), (t_("whoops", .4), {"headYaw": .55}, "quad"), (t_("whoops", .9), {"headYaw": -.5, "lArmP": .6, "rArmP": .6, "lArmX": 0, "rArmX": 0}, "quad"), (t_("whoops", 1.3), {"lArmP": .1, "rArmP": .1, "lArmR": .12, "rArmR": .12, "headYaw": -.2}, "quad"), a=b2, b=t_("wave"), breathe=.3)
s.shake(CL, .05, .6)
SWAP = t_("glass", .45)
for p in street.PROPS(): s.props.append(dict(p, noCollide=True, pos=r3(np.array(p["pos"]) + G), show=[b2 - .1, t_("wave")] if not p["model"].split("/")[-1][:-4] in ("street_far", "street_far_ends", "street_near", "street_near_ends") else [b2 - .1, SWAP]))
for n_ in ("far", "near"): s.model(f"st_{n_}_holes", G, show=[SWAP, t_("wave")])
s.model("st_binny", b2b)
L = []
for x in np.arange(-45, 32, 4.6):
    for y in (6.5, 11.5, 17, 22.5): L += s.burst(7, g(x + s.R.uniform(-1, 1), y, -18.3), (0, .5, 8), 3, (.18, .6), SWAP + s.R.random() * .12, 3, jit=(1.2, 1.5, .2))
s.chips(L, ("#CDE8F5", "#9CCBE4", "#F2FBFF"), floor=PV, g=26); s.shake(SWAP, .07, .9)
for x in (28.3, 24.5, 21): s.chips(s.burst(10, g(x, 5, -18.2), (0, .5, 6), 2.5, (.15, .4), SWAP, 3, jit=1.4), ("#CDE8F5", "#9CCBE4"), floor=PV, g=26)

# ---- over the park, and the pigeon
w0, p0, d0, n0, e0 = (t_(k) for k in ("wave", "pigeon", "drop", "nobody", "everybody")); BUMP = p0 + .95; SPL = d0 + 1.05; FS = FT + [.3, .55, 2.9]
fx = lambda t: 22 - 8.2 * (t - w0)
s.at("noob", w0, (fx(w0), 14.6, 12), -PI / 2); s.at("noob", p0 + 1.3, (fx(p0 + 1.3), 14.6, 12), -PI / 2, "linear"); s.at("noob", d0 - .01, (fx(p0 + 1.3) - 4, 12.2, 12), -PI / 2, "in")
s.at("noob", d0, (-21.5, 19.5, 13.5), -PI / 2); s.at("noob", SPL, (FS[0], .6, FS[2]), -PI / 2, "in"); s.at("noob", n0 - .01, (FS[0], -2.5, FS[2]), -PI / 2, "linear"); s.at("noob", n0, FS, .15); s.at("noob", END, FS, .15, "linear")
FL = {**STAND, **FLY, "lArmP": 1.2, "lArmR": .5}
s.track("noob", (w0, FL), *[(w0 + .25 * k, {"lArmP": 1.3 + .1 * (k % 2), "lArmR": .25 + .75 * (k % 2), "headYaw": .55, "headRoll": .1}) for k in range(1, 14)], (BUMP, {"headYaw": .2}), (BUMP + .35, {"headYaw": -.5, "headPitch": -.4, "lArmP": .4, "lArmR": .5, "rArmP": 2.0}, "quad"), (p0 + 1.65, {"headYaw": .1, "headPitch": -.6}, "quad"), (d0 - .02, {"lArmP": 2.4, "rArmP": 2.4, "lArmR": .8, "rArmR": .8, "lean": .7}, "quad"),
        (d0, {**STAND, "lean": 1.3, "lArmP": 2.4, "rArmP": 2.4}), *[(d0 + .14 * k, {"lean": 1.2, "lArmP": 1.9 + 1.0 * (k % 2), "rArmP": 2.9 - 1.0 * (k % 2), "lLegP": .5 * (-1) ** k, "rLegP": -.5 * (-1) ** k}) for k in range(1, 9)],
        (n0, {**STAND, **SIT, "lArmP": .3, "rArmP": .3, "headPitch": .3}), (n0 + .9, {"headPitch": .2, "headYaw": .5}, "quad"), (n0 + 1.5, {"headPitch": 0, "headYaw": 0}, "quad"), (n0 + 2.7, {"headRoll": .06}), (n0 + 3.1, {"headYaw": .5}, "quad"), (e0, {"headYaw": .3, "headRoll": 0}), (e0 + .7, {"headYaw": -.6}, "quad"), (e0 + 1.4, {"headYaw": .6}, "quad"), (e0 + 2.0, {"headYaw": 0, "headPitch": .45, "lean": .1}, "quad"), (END, {}), a=w0, fade=.05, breathe=.3)
s.say("noob", "nobody_saw", n0 + 1.55)
s.blox("noob", w0, BUMP, id="blox1", r=2.5, h=1.8, rate=1.1, ph=-.5 - 1.1 * (BUMP - w0) * 2 * PI / 2.4)
pb = s.where("noob", BUMP) + np.array([2.5 * math.sin(-.5), 1.8 + .35 * math.sin(-.65), 2.5 * math.cos(-.5)]); BACK = n0 + .95; LIT = BACK + .25
rows = [(*(pb + np.array([-2.5 * u, 3.5 * u - 15 * u * u, 4.5 * u])), Rot.from_euler("yxz", [5 * u, 7 * u, 3 * u])) for u in [i / 60 for i in range(80)]]; s.bake("st_blox_off", BUMP, rows, scale=.8, show=[BUMP, d0])
rim = FT + np.array([1.6, 1.85 + .36, 4.95]); ra = rim + [9.5, -1.85, 3.2]
roll = []
for i in range(int((BACK - n0 + 2.3) * 60)):
    t = n0 - .2 + i / 60; u = min(1, max(0, (t - n0 + .2) / (BACK - n0 + .2))); p = ra + (rim - ra) * ease("out", u); p[1] = .36 + 1.85 * (1 if u > .86 else 0) if 0 else .36 + 1.85 * max(0, min(1, (u - .6) / .2)); roll.append((*p, Rot.from_euler("z", 9 * (1 - ease("out", u)))))
s.bake("st_blox_off", n0 - .2, roll, scale=.8, show=[n0 - .2, LIT])
s.blox("noob", LIT, END, id="blox2", r=2.5, h=3.3, rate=.9, ph=.5, path=lambda t, q: rim + (q - rim) * ease("quad", (t - LIT) / 1.0))
# the pigeon: in from the side, bump, out again, cross
def bird(t): u = t - BUMP; return pb + np.array([-5.5 * u - .5, .9 * abs(u) + .1, 6.5 * u if u < 0 else 2.5 * u]) * [1, 1, -1 if u < 0 else 1]
for k in range(int((d0 - p0) * 9)):
    a = p0 + k / 9; N = [bird(a + i / 60) for i in range(8)]; s.bake(f"st_pigeon{k % 2}", a, [(*q_, Rot.from_euler("y", yaw(N[0], N[-1]))) for q_ in N], show=[a, a + 1 / 9], scale=1.05)
s.chips(s.burst(12, pb, (-2, 1, 0), 2, (.12, .22), BUMP, 1.5, jit=.2), ("#B9BEC6", "#8E949E", "#E4E7EB"), floor=0, g=5)
W = ("#BFE6F7", "#E6F7FF", "#8ECDEB"); s.chips(s.burst(120, (FS[0], 1.5, FS[2]), (0, 15, 0), 6, (.15, .45), SPL, 1.8, jit=1.2), W, floor=-3, g=26); s.puff(s.burst(24, (FS[0], 1.6, FS[2]), (0, 7, 0), 4, (.8, 1.8), SPL, (.6, 1.1), jit=1), colors=("#FFFFFF", "#DDF2FB"), alpha=.6); s.shake(SPL, .05, .6)
s.chips(s.burst(30, (FS[0], 5.0, FS[2]), (0, 0, 0), 1, (.07, .14), n0, 1.2, jit=1.1, tj=2.2), W, floor=-3, g=20)
# everybody saw
CRD = [("girl", 15), ("man", 46), ("boy", -18), ("woman", 78), ("grandpa", -48), ("teacher", 108), ("barista", -80), ("littlegirl", 31), ("kid", -33)]
for i, (k, a) in enumerate(CRD):
    if k not in s.chars: s.char(k, person(k), (0, -60, 0), 0)
    a = math.radians(a + 180); R_ = 8.3 + .7 * (i % 2); p = FT + np.array([R_ * math.sin(a), 0, R_ * math.cos(a)]); s.at(k, t_("land", .01), (0, -60, 0), 0) if k in ("girl", "man", "boy", "teacher", "littlegirl") else None
    s.at(k, w0, p, yaw(p, FS)); up = {**STAND, "headPitch": -.55, **({"rArmP": 2.6, "rArmR": .2} if i % 3 == 0 else {})}
    s.track(k, (w0, up), (SPL, {"headPitch": -.1}), (n0 + .4 + .1 * i, {"headPitch": .08, "rArmP": .1}, "quad"), (e0 + .9 + .1 * (i % 4), {"headRoll": 0}), (e0 + 1.3 + .1 * (i % 4), {"headRoll": .16 * (-1) ** i}, "quad"), (END, {}), a=w0)
    s.faces(k, (w0, "decal_72"), (d0, "flabbergasted"), (n0, ("decal_25", "decal_37", "decal_85", "decal_66")[i % 4]))
s.base["pbr"] = {**s.base["pbr"], "dim": DIM}
s.finish()
