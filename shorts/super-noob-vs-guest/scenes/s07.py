"""Scene 7, the news again: a man with a tablecloth."""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from stage import *
from tools.grip import grip
s = Scene("s07", main="noob", key_dir=(.45, -1, -.55))
F = np.array([0, 0, 400.]); f = lambda *p: np.array(p, float) + F; ART = "/shorts/super-noob-vs-guest/art/"
TVP = f(0, 4.75, 5.95); SEAT = f(0, .85, -3.15); WIN = f(-4.3, 5.9, -6.75); AT = f(-3.5, 0, -3.3)

s.shot("cat", 3.0, (f(1.5, 5.6, -6.0), f(.1, 4.7, 5), 42), (f(1.3, 5.5, -5.6), f(.1, 4.7, 5), 36), hideProps=["cereal"])
s.shot("park", 3.9, ((15.3, 3.9, 6.2), (9.4, 4.0, -1.6), 46), hh=0)
s.shot("cloth", 2.3, (f(-1.3, 4.7, 1.9), f(.1, 4.3, -3), 44), (f(-1.0, 4.7, 1.2), f(.1, 4.4, -3), 39), hideProps=["cereal"])
s.shot("miss", 2.9, (f(.5, 4.9, -.4), f(0, 4.7, 5.9), 42), (f(.4, 4.9, .5), f(0, 4.7, 5.9), 42), hideProps=["cereal"])
s.shot("blank", 2.0, (f(-1.3, 4.6, .9), f(.1, 4.4, -3), 36), (f(-1.1, 4.6, .5), f(.1, 4.45, -3), 33))
s.shot("window", 2.7, (f(-1.2, 4.6, 1.6), f(-4.2, 5.3, -6.7), 44), (f(-1.5, 4.7, 1.0), f(-4.3, 5.5, -6.7), 39))
s.shot("nobody", 5.4, (f(-5.3, 4.0, -6.0), f(-3.5, 4.55, -3.3), 48), (f(-4.9, 4.2, -5.7), f(-3.5, 4.6, -3.3), 42))
B = s.beats; END = s.now; t_ = lambda n, u=0: B[n][0] + u

# ---- the flat
s.model("st_flat", F); s.model("st_tv", TVP); s.model("st_table2", f(0, 0, .3)); s.model("st_armchair", f(0, 0, -2.6))
s.model("st_bowl", f(-.1, 2.75, -.75)); s.model("st_cereal", f(1.55, 2.75, -.35), rotY=PI + .22, id="cereal")
for i, (a, b) in zip((3, 4, 5), ((0, t_("park")), (t_("park"), t_("miss")), (t_("miss"), END))): s.pic(f"{ART}tv{i}.jpg", 5.8, 3.3, TVP - [0, 0, .05], PI, show=[a, b])
s.lights += [{"pos": r3(f(0, 7.4, -.5)), "color": "#FFD9A0", "intensity": 4.5, "range": 30}, {"pos": r3(TVP - [0, 0, 2.5]), "color": "#9CC8FF", "intensity": 2, "range": 14, "show": [0, END]}, {"pos": r3(f(-4.3, 6.2, -5.6)), "color": "#CFE6FF", "intensity": 3, "range": 9, "show": [t_("window"), END]}]
ck = [(0, .15), (t_("cloth"), 1.2), (t_("miss"), .15), (END, .25)]
s.char("noob", noob(hero=ck, face="decal_71"), SEAT, 0, autoWalk=False)
s.at("noob", 0, SEAT, 0); s.at("noob", t_("cloth"), SEAT, 0, "linear"); s.at("noob", t_("cloth", .15), SEAT, 0, "linear"); s.at("noob", t_("cloth", .45), f(0, .85, -2.7), 0, "out"); s.at("noob", t_("blank"), SEAT, 0); s.at("noob", t_("window", -.01), SEAT, 0, "linear"); s.at("noob", t_("window"), AT, PI + .25); s.at("noob", END, AT, PI + .25, "linear")
c, b, w, n = (t_(k) for k in ("cloth", "blank", "window", "nobody")); S0 = {**STAND, **SIT}
s.track("noob", (0, {**S0, "headPitch": -.05}), (1.2, {"headRoll": .08}, "quad"), (2.4, {"headRoll": -.05}, "quad"),
        (c, {**S0}), (c + .12, {"headPitch": .05}), (c + .4, {"lArmP": 1.5, "rArmP": 1.5, "lArmR": .9, "rArmR": .9, "headPitch": -.15, "lean": .18}, "outBack"), (c + 1.0, {"lArmP": 1.35, "rArmP": 1.35, "headRoll": .1}, "quad"), (c + 1.5, {"lArmP": 1.6, "rArmP": 1.6, "headRoll": -.1}, "quad"), (c + 2.3, {"lArmP": 1.5, "rArmP": 1.5}),
        (b, {**S0, "lArmP": .7, "rArmP": .7}), (b + .5, {"headYaw": .35}, "quad"), (b + 1.05, {"headYaw": -.35}, "quad"), (b + 1.6, {"headYaw": 0, "headPitch": .22}, "quad"),
        (w, {**STAND, "headPitch": -.25, "headYaw": .1}), (w + 2, {"headPitch": -.3}), (n, {**STAND, "headPitch": -.22, "headYaw": .12}), (n + 1.5, {"headPitch": -.15}, "quad"), (n + 2.2, {"headPitch": .12, "headYaw": 0}, "quad"), (n + 3.0, {"headPitch": .20, "lArmP": .9, "rArmP": .2, "lArmR": -.1}, "quad"), (n + 3.9, {"headPitch": -.18, "lArmP": .2, "lArmR": .1, "lean": .03}, "quad"), breathe=.6)
s.say("news", "cat_news", .3, show=True) if 0 else s.say("news", "cat_news", .3)
e = s.say("noob", "tablecloth", c + .3); s.say("news", "missing", t_("miss", .45)); e2 = s.say("noob", "only_him", w + .55)
s.faces("noob", (0, "decal_71"), (c, "flabbergasted"), (c + .28, "decal_67"), (e, "decal_84"), (b, "decal_25"), (b + .5, "caught1"), (b + 1.05, "caught2"), (b + 1.6, "decal_85"), (w, "decal_37"), (n, "decal_67"), (e2, "decal_84"))
s.blox("noob", w, n, r=2.0, rate=.7, ph=1.9, h=3.4)
s.pic(ART + "windowsky.jpg", 4.2, 4.4, WIN - [0, 0, .12], 0)
# Super Guest over the town, far away behind the glass
GP = f(-4.55, 6.15, -6.56); s.char("guest", guest([(0, .8), (END, .8)]), (0, -60, 0), 0, scale=.20, autoWalk=False, noCollide=True)
s.at("guest", w, GP, .5); s.at("guest", w + 1.4, GP + [.12, .10, 0], .5, "quad"); s.at("guest", n - .01, GP + [.3, 0, 0], .5, "quad"); s.at("guest", n, (0, -60, 0), 0); s.track("guest", (w, {**STAND, **FLOAT, "headPitch": .3}), (n, {}), a=w)

# ---- the lady in the broken park
s.model("st_park"); NT = np.array([3, 0, -8.]); s.model("st_stump", NT, rotY=PI / 2, scale=1.3)
q = [p for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s06/script.json")))["props"] if "treetop" in str(p.get("model")) and "bake" in p][-1]["bake"]["v"][-7:]
s.bake("st_treetop", 0, [(*q[:3], Rot.from_quat(q[3:]))] * 2, scale=1.3)
p = t_("park"); MC = {"rArmP": 1.5, "rArmR": -.55}; NL = np.array([10.6, 0, .4])
s.char("news", person("news", extra=[{"file": jmesh("st_mic"), "joint": "rsh", **grip("rsh", MC, [-.42, 3.75, 1.75], [12, 0, 0])}]), NL, .65, autoWalk=False)
s.track("news", (p, {**STAND, **MC}), (p + .6, {"headRoll": .07}, "quad"), (p + 1.3, {"lArmP": 1.3, "lArmR": .9, "headYaw": .5, "twist": .15}, "outBack"), (p + 2.2, {"headYaw": .1}, "quad"), (p + 2.9, {"lArmP": .3, "lArmR": .2, "headYaw": 0, "twist": 0, "headRoll": -.08}, "quad"), (p + 3.9, {"headRoll": .05}))
s.faces("news", (0, "decal_72"), (p + 3.5, "decal_85"))
s.char("grandson", person("grandson"), (3.2, 0, 2.0), 0, autoWalk=False); s.track("grandson", (p, {**STAND, "headPitch": .3}), (p + 1, {"headYaw": .6}, "quad"), (p + 2, {"headYaw": -.6}, "quad"), (p + 3, {"headYaw": .4}, "quad")); s.faces("grandson", (0, "decal_85")); s.at("grandson", 0, (3.4, 0, 2.4), .9)
LF = s.burst(60, (6, .1, 1), (0, 0, 0), 1, (.14, .28), 0, 90, jit=6); s.chips([[x[0], x[1], .15, *x[3:]] for x in LF], ("#3F9B3A", "#58B544", "#2F7F33", "#7CC653"), floor=.05)
s.overlay(f"{ART}lt_park.png", "park")
s.finish()
