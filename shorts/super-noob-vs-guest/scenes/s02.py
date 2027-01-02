"""Scene 2, cereal: the noob's flat, the news about Super Guest."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from tools.grip import grip
s = Scene("s02", main="noob", key_dir=(.45, -1, -.55))
F = np.array([0, 0, 400.]); f = lambda *p: np.array(p, float) + F; ART = "/shorts/super-noob-vs-guest/art/"
TVP = f(0, 4.75, 5.95); SEAT = f(0, .85, -3.15)

s.shot("room", 2.9, (f(-6.9, 6.4, -6.3), f(.6, 3.5, 1.6), 56), (f(-6.3, 6.0, -6.2), f(.6, 3.5, 1.6), 52))
s.shot("rock", 2.6, ((9, 2.0, 24), (-6, 27, -30), 54), hh=0)
s.shot("laser", 4.0, ((15, 14.0, 11), (-15, 29.5, -28), 58), hh=0)
s.shot("chew", 1.8, (f(-1.2, 4.7, 1.9), f(.1, 4.1, -3), 38), (f(-1.0, 4.7, 1.4), f(.1, 4.1, -3), 36))
s.shot("beaten", 4.9, ((0, 4.0, 10.2), (0, 4.3, 0), 42), hh=0)
s.shot("mic", 2.9, ((1.4, 4.9, 6.9), (1.2, 5.6, 0), 42), hh=0)
s.shot("cool", 3.5, ((-.9, 4.0, 6.6), (-.5, 4.2, 0), 42), hh=0)
s.shot("toogood", 3.1, (f(-1.7, 4.5, .9), f(0, 4.35, -3), 40), (f(-1.4, 4.5, .4), f(0, 4.4, -3), 36))
s.shot("off", 1.5, (f(.9, 5.6, -5.6), f(0, 4.5, 5), 40), (f(.8, 5.6, -5.4), f(0, 4.5, 5), 38))
s.shot("look", 1.9, (f(-1.6, 4.8, 1.6), f(.5, 3.9, -3), 42), (f(-1.5, 4.8, 1.3), f(.5, 3.9, -3), 40))
s.shot("front", 1.9, (f(.55, 5.3, -3.6), f(1.45, 4.25, -.4), 46), (f(.7, 5.2, -3.2), f(1.45, 4.25, -.4), 42))
s.shot("turn", 3.4, (f(.7, 5.2, -3.2), f(1.45, 4.25, -.4), 42), (f(.85, 5.1, -2.9), f(1.45, 4.25, -.4), 39))
s.shot("flat", 2.4, (f(-1.3, 4.7, 1.2), f(.35, 4.2, -3), 38), (f(-1.0, 4.7, .6), f(.1, 4.3, -3), 34))
B = s.beats; END = s.now

# ---- the flat
s.model("st_flat", F); s.pic(ART + "windowsky.jpg", 4.2, 4.4, f(-4.3, 5.9, -6.87), 0); s.model("st_tv", TVP); s.model("st_table2", f(0, 0, .3)); s.model("st_cloth", f(0, 2.75, .3)); s.model("st_armchair", f(0, 0, -2.6))
s.model("st_bowl", f(-.1, 2.8, -.75)); s.model("st_sword", f(-2.0, 6.0, 6.85), rotY=PI / 2, rotX=0); s.model("mug", f(-1.6, 2.8, -.3)) if 0 else None
for x, z in ((-1.9, .9), (2.1, 1.0)): s.model("st_plate", f(x, 2.8, z))
s.model("st_cereal", f(1.55, 2.78, -.35), id="cereal", keys=[{"t": 0, "pos": r3(f(1.55, 2.78, -.35)), "rotY": PI + .22}, {"t": B["turn"][0] + .5, "pos": r3(f(1.55, 2.78, -.35)), "rotY": PI + .22}, {"t": B["turn"][0] + 2.2, "pos": r3(f(1.55, 2.78, -.35)), "rotY": 2 * PI + .22, "ease": "quad"}])
off = B["off"][0] + .55
for i, (a, b) in enumerate(((0, B["rock"][0]), (B["rock"][0], B["beaten"][0]), (B["beaten"][0], off))): s.pic(f"{ART}tv{i}.jpg", 5.8, 3.3, TVP - [0, 0, .05], PI, show=[a, b])
s.pic("/assets/fx/glow.png", 1.4, 1.4, TVP - [0, 0, .12], PI, add=True, show=[off, off + .18], grow=[[off, 1.2], [off + .18, .05]])
s.lights += [{"pos": r3(f(0, 7.4, -.5)), "color": "#FFD9A0", "intensity": 4.5, "range": 30}, {"pos": r3(TVP - [0, 0, 2.5]), "color": "#9CC8FF", "intensity": 2, "range": 14, "show": [0, off]}]
SP = {"rArmP": 1.15, "rArmR": -.10}
s.char("noob", noob(face="decal_37", extra=[{"file": jmesh("st_spoon"), "joint": "rsh", **grip("rsh", SP, [-1.25, 2.9, 2.05], [-20, 35, 0])}]), SEAT, 0, autoWalk=False)
K = [(0, {**STAND, **SIT, "lArmP": 1.05, "lArmR": -.15, "rArmP": .95, "rArmR": -.30, "headPitch": -.08})]
def bites(a, b, hp=-.08):
    t = a
    while t + 1.3 < b:
        K.extend([(t, {"rArmP": .95, "rArmR": -.30, "rArmX": 0, "headPitch": hp + .1}), (t + .45, {"rArmP": 1.72, "rArmR": -.62, "rArmX": .35, "headPitch": hp + .04}, "quad"), (t + .7, {}), (t + 1.1, {"rArmP": .95, "rArmR": -.30, "rArmX": 0, "headPitch": hp}, "quad")]); t += 1.45
bites(.2, B["rock"][0]); bites(B["chew"][0] + .1, B["chew"][1])
t = B["toogood"][0]; K += [(t, {"rArmP": .95, "rArmR": -.1, "headPitch": 0, "headYaw": 0}), (t + .4, {"headRoll": .10, "headYaw": .12}, "quad"), (t + 1.2, {"headRoll": -.06, "headYaw": -.10}, "quad"), (t + 2.3, {"headRoll": .05, "headYaw": 0, "headPitch": -.05}, "quad")]
t = B["off"][0]; K += [(t, {"rArmP": 1.2, "rArmR": 0}), (t + .35, {"rArmP": 1.75, "headPitch": -.08}, "quad"), (t + .55, {"rArmP": 1.68}), (t + 1.2, {"rArmP": 1.0}, "quad")]
t = B["look"][0]; K += [(t, {"headPitch": -.05, "headYaw": 0}), (t + .5, {}), (t + 1.0, {"headPitch": .22, "headYaw": .50}, "quad")]
t = B["front"][0]; K += [(t, {"lArmP": .9, "lArmR": .1}), (B["turn"][0], {"lArmP": .9, "lArmR": .5}), (B["turn"][0] + .4, {"lArmP": 1.28, "lArmR": .24}, "quad"), (B["turn"][0] + 2.2, {"lArmR": -.06}, "quad"), (B["turn"][0] + 2.7, {"lArmP": .8, "lArmR": .2}, "quad")]
t = B["flat"][0]; K += [(t, {"headPitch": .20, "headYaw": .45, "headRoll": 0}), (t + .7, {"headPitch": .0, "headYaw": .10, "headRoll": .06}, "quad"), (END, {"headPitch": .05, "headRoll": .10})]
s.track("noob", *K, breathe=.6); s.at("noob", 0, SEAT, 0)
e = s.say("noob", "too_good", B["toogood"][0] + .35)
s.faces("noob", (0, "decal_37"), (B["toogood"][0], "decal_25"), (B["toogood"][0] + .3, "decal_67"), (e, "decal_37"), (B["look"][0] + .7, "decal_71"), (B["flat"][0] + .9, "decal_40"))

# ---- on the television: the park, the rock, the laser
s.model("st_park")
G, M0, M1 = np.array([0, 19.0, 0.]), np.array([-62, 118, -170.]), np.array([-40, 62, -112.])
a, b = B["rock"]; c, d = B["laser"]; hit = c + 2.75
RK = lambda t: M0 + (M1 - M0) * (t - a) / (d - a)
s.model("st_meteor", M0, scale=30, keys=[{"t": a, "pos": r3(RK(a)), "rotX": 0, "rotY": 0, "rotZ": 0}, {"t": d, "pos": r3(RK(d)), "rotX": 1.6, "rotY": .8, "rotZ": .5, "ease": "linear"}], show=[a, hit])
v = (M1 - M0) / (d - a); s.puff([[a - 1 + i * .035, *r3(RK(a - 1 + i * .035) - v / np.linalg.norm(v) * 24 + [s.R.uniform(-14, 14) for _ in range(3)]), *r3(-v * .15), s.R.uniform(14, 26), .4, 2.2, i] for i in range(int((hit - a + 1) / .035))], colors=("#FF9A3C", "#FFC25A", "#6B5A52", "#8A7468"), alpha=.8, grow=2.2, rise=3)
s.pic("/assets/fx/glow.png", 60, 60, M0, billboard=True, add=True, bake=s.bake(None, a, [(*RK(a + i / 30), Rot.identity()) for i in range(int((d - a) * 30))], 30), show=[a, hit], fade=[[0, .6]])
s.char("guest", guest([(0, .7), (c, 1.6), (c + 1, .9), (B["beaten"][0], .5), (END, .5)]), (0, -30, 0), PI)
yg = yaw(G, M1); s.at("guest", c, G - [0, 14, 0], yg); s.at("guest", c + .95, G, yg, "out"); s.at("guest", B["beaten"][0] - .01, G, yg, "linear")
A2 = {"lArmP": 2.02, "rArmP": 2.02, "lArmR": -.16, "rArmR": -.16, "headPitch": -.35, "lean": -.10}
s.track("guest", (c, {**STAND, **FLOAT, "headPitch": -.3}), (c + .95, {"headPitch": -.35}), (c + 1.25, A2, "outBack"), (d, {**A2, "lean": -.14}, "linear"), b=B["beaten"][0])
hands = G + Rot.from_euler("y", yg).apply([0, 4.7, 2.1]); tb = c + 1.45
s.beam(hands, RK(hit) * .96 + hands * .04, [(tb, .15), (tb + .12, 2.9), (tb + .3, 2.3), (tb + .6, 2.7), (hit, 2.5), (hit + .25, 2.8), (hit + .5, .05)])
P1 = RK(hit); s.chips(s.burst(140, P1, (4, 8, 10), 55, (1.0, 6.5), hit, 3, jit=10), ("#4A4640", "#6B5A52", "#FF8A2B", "#3A3632"), floor=-50, g=14)
s.puff(s.burst(70, P1, (0, 2, 0), 48, (10, 24), hit, (1.2, 2.4), jit=8, sp=.5), colors=("#FFD9A0", "#FFB45A", "#B59C86", "#D8CCBC"), alpha=.85, grow=2.6)
s.pic("/assets/fx/glow_blue.png", 1, 1, P1 * .9, billboard=True, add=True, show=[hit, hit + .6], grow=[[hit, 40], [hit + .1, 170], [hit + .6, 20]]); s.shake(hit, .03, .6)
# the news lady
t = B["beaten"][0]; NL, GP = (-1.7, 0, 0), np.array([2.0, 1.5, -.5])
s.char("news", person("news", extra=[{"file": jmesh("st_mic"), "joint": "rsh", **grip("rsh", {"rArmP": 1.5, "rArmR": -.55}, [-.42, 3.75, 1.75], [12, 0, 0])}]), NL, .1, autoWalk=False, show=[B["beaten"][0], 99])
s.at("guest", t, GP, -.15); s.at("guest", t + 1.4, GP + [0, .35, 0], -.15, "quad"); s.at("guest", t + 2.9, GP, -.15, "quad"); s.at("guest", t + 4.3, GP + [0, .35, 0], -.15, "quad"); s.at("guest", B["mic"][0] + .5, GP + [0, 0, 0], -.15, "quad"); s.at("guest", B["mic"][0] + 1.9, GP + [0, .3, 0], -.15, "quad"); s.at("guest", B["cool"][0] + 1, GP, -.15, "quad"); s.at("guest", B["cool"][1], GP + [0, .3, 0], -.15, "quad")
MC = {"rArmP": 1.5, "rArmR": -.55}
w = B["mic"][0]; n2 = B["cool"][0]
s.track("news", (t, {**STAND, **MC, "headYaw": 0}), (t + .8, {"headRoll": .07, "lArmP": .5, "lArmR": .3}, "quad"), (t + 1.7, {"headRoll": -.05, "headPitch": .06}, "quad"), (t + 2.6, {"headRoll": .06, "headPitch": -.04, "lArmP": .9, "headYaw": .25}, "quad"), (t + 4.0, {"headRoll": 0, "lArmP": .2, "headYaw": 0}, "quad"),
        (w, {**MC, "headYaw": .7, "twist": .35}), (w + .45, {"rArmP": 1.95, "rArmR": -1.05, "rArmX": .5, "twist": .62, "headYaw": .55, "headPitch": -.2}, "quad"), (w + 2.9, {}), (n2, {**MC, "rArmX": 0, "twist": 0, "headYaw": 0, "headPitch": 0}), (n2 + .6, {"headRoll": .08}, "quad"), (n2 + 1.9, {"headRoll": -.06, "headYaw": .3, "lArmP": .6}, "quad"), (n2 + 2.6, {"headRoll": .14, "headYaw": .05, "lArmP": 1.2, "lArmR": -.3}, "quad"))
W = [(t, {**STAND, **FLOAT, "headPitch": .08}), (w + .9, {}), (w + 1.3, {"lArmP": .2, "lArmR": 2.5, "headRoll": .10}, "quad")]
for i in range(4): W += [(w + 1.3 + .2 * (i * 2 + 1), {"lArmR": 2.95}, "quad"), (w + 1.3 + .2 * (i * 2 + 2), {"lArmR": 2.45}, "quad")]
s.track("guest", *W, a=t)
s.say("news", "beaten", t + .3); e2 = s.say("news", "never_says", n2 + .1); s.faces("news", (0, "decal_72"), (t + 4.3, "chuckles"), (w, "decal_43"), (n2, "decal_72"), (e2, "decal_43"))
for sh, im in (("rock", "lt_rock"), ("laser", "lt_hero"), ("beaten", "lt_hero"), ("mic", "lt_hero"), ("cool", "lt_hero")): s.overlay(f"{ART}{im}.png", sh)
s.finish()
