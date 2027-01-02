"""Scene 3, the billboard: posters everywhere, the noob runs toward the falling billboard, Super Guest stops it with one finger."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from tools.grip import grip
import sets.city.street as street
s = Scene("s03", main="noob", key_dir=(.62, -1, -.5))
ART = "/shorts/super-noob-vs-guest/art/"
OVER = {"keyDir": [.06, -1, -.10]}                               # the sun straight above: the shadow of the billboard falls on the two under it
GX, GZ = 64.5, -14.9
G0 = (GX, PV + 1.05, GZ + .12); CV = (GX - .1, PV, GZ + 2.15)    # Grandma on the bench, the noob over her
BM = np.array([GX + .3, 36.0, -17.6])                            # the billboard on the roof
HV = np.array([GX - 1.5, PV + 14.75, -11.2]); UP = np.array([GX, PV + 8.6, -9.6])   # the billboard on his finger, Super Guest under it
DOWN = np.array([GX + .1, 1.9, -4.0])                            # where he poses with everybody

s.shot("posters", 4.0, ((24.5, 3.3, -5.2), (27.2, 3.7, -15), 46), ((32.0, 3.3, -5.2), (34.6, 3.7, -15), 46), ease="linear")
s.shot("proud", 3.2, ((42.4, 3.9, -9.4), (40.4, 3.7, -15.6), 48), ((42.2, 3.9, -9.9), (40.4, 3.8, -15.6), 44))
s.shot("granny", 3.0, ((60.6, 3.2, -6.6), (63.6, 3.5, -15), 46), ((61.3, 3.2, -7.6), (63.9, 3.5, -15), 42))
s.shot("crack", 2.3, ((54.5, 2.6, 8), (64.5, 31.5, -18), 36), ((55.0, 2.6, 7), (64.5, 33.0, -18), 30))
s.shot("crowd", 2.2, ((53.0, 5.4, -6.6), (61.0, 2.9, -13.2), 50), ((52.4, 5.2, -6.6), (60.6, 2.9, -13.2), 52))
s.shot("run", 2.6, ((62.0, 3.4, -9.6), (50, 3.4, -12.0), 48), ((63.0, 3.2, -9.2), (54, 3.4, -12.0), 50))
s.shot("cover", 2.3, ((56.0, 4.6, -8.6), (64.3, 3.8, -13.8), 48), ((57.4, 4.3, -9.0), (64.3, 3.4, -13.8), 44), light=OVER)
s.shot("dark", 2.9, ((64.9, 2.3, -16.9), (64.35, 4.5, -13.4), 42), ((64.7, 2.5, -16.4), (64.35, 4.75, -13.4), 36), light=OVER, hide=["granny", "guest"], hideProps=["bench"])
s.shot("lookup", 3.6, ((63.2, 2.9, -17.8), (64.9, 8.9, -10.6), 60), ((63.3, 2.9, -17.4), (64.9, 10.2, -10.6), 56), hide=["granny"], hideProps=["bench"])
s.shot("sign", 4.8, ((64.1, 5.6, -15.6), (64.6, 12.3, -9.6), 46), ((64.2, 6.4, -15.0), (64.5, 12.7, -9.6), 39), hide=["granny", "noob"])
s.shot("laugh", 3.0, ((64.7, 6.6, -9.8), (64.3, 3.9, -12.6), 46), ((64.7, 5.8, -10.0), (64.3, 4.1, -12.6), 41), hide=["granny"])
s.shot("push", 3.6, ((64.0, 3.6, -5.6), (64.3, 3.5, -13), 50), ((64.1, 3.5, -6.0), (64.3, 3.5, -13), 47))
s.shot("phone", 4.4, ((63.5, 4.3, -6.6), (63.2, 3.8, -12.4), 42), ((63.6, 4.3, -7.2), (63.3, 3.9, -12.4), 38))
s.shot("photo", 3.2, ((64.3, 4.0, -12.5), (64.4, 4.3, -4.4), 50), hh=.12)
s.shot("picture", 3.4, ((64.30, 4.30, -12.75), (64.34, 4.00, -11.0), 50), ((64.33, 4.22, -12.60), (64.35, 4.03, -11.0), 44), hide=["noob", "girl"])
s.shot("him", 2.8, ((64.33, 4.16, -12.50), (64.37, 4.16, -11.0), 30), ((64.34, 4.20, -12.30), (64.38, 4.30, -11.0), 17), hide=["noob", "girl"])
s.shot("hurt", 2.4, ((64.9, 4.2, -7.6), (64.35, 4.65, -12.9), 40), ((64.8, 4.3, -8.4), (64.35, 4.75, -12.9), 35))
B = s.beats; END = s.now; t_ = lambda n, u=0: B[n][0] + u

# ---- the street
s.props += [dict(p, noCollide=True, model=p["model"].replace("street_far_things", "st_far_things").replace("street_near_things", "st_near_things")) for p in street.PROPS()]
cafe_static, cafe_loose = street.CAFE_PROPS(); s.props += [dict(p, noCollide=True) for p in cafe_static]
for p in cafe_loose: s.model(p["f"], p["c"])
for n, x in ((1, 28.6), (3, 34.9), (2, 41.2)): s.model(f"st_ad{n}", (x, PV, -17.3))
s.model("st_bench2", (GX, PV, GZ - .1), id="bench"); s.model("st_busstop", (68.6, PV, -13.0)); s.model("st_board_legs", BM)
CR, FA = t_("crack", .55), t_("cover", .15); HIT = FA + 1.35
q = lambda t, p, rx, e="quad", ry=0: {"t": t, "pos": r3(p), "rotX": rx, "rotY": ry, "rotZ": 0, "ease": e}
s.model("st_board_big", BM, id="board", keys=[q(0, BM, 0), q(CR, BM, 0), q(CR + .10, BM + [0, -.25, .5], .13, "out"), q(CR + .95, BM + [0, -.25, .5], .14), q(CR + 1.08, BM + [0, -.9, 1.2], .30, "out"), q(t_("crowd"), BM + [0, -.9, 1.3], .32), q(FA, BM + [0, -1.2, 1.9], .42), q(HIT, HV, PI / 2, "in", PI), q(HIT + .01, HV, PI / 2, "linear", PI)], show=[0, t_("push")])
for i in (0, 1): s.puff(s.burst(16, BM + [(-5, 5)[i], -4, 0], (0, 1, 3), 4, (1.2, 2.4), CR + .95 * i, (.8, 1.6), jit=1.5), rise=1)
s.chips(s.burst(26, BM + [-5, -4, .4], (0, 2, 6), 5, (.15, .5), CR, 3, jit=1) + s.burst(26, BM + [5, -4, .4], (0, 2, 6), 5, (.15, .5), CR + .95, 3, jit=1), ("#8E8A84", "#5B4636", "#C7C2B8"), floor=PV)
s.shake(CR, .02, .4); s.shake(CR + .95, .03, .5)

s.lights.append({"pos": [64.2, 7.5, -14.2], "range": 22, "color": "#FFF2DD", "intensity": 2.2, "show": [t_("lookup"), t_("laugh")]})

# ---- the noob
s.char("noob", noob(face="decal_37", autoWalk=True), (23, PV, -14.2), PI / 2)
s.at("noob", -.5, (24.0, PV, -13.9), PI / 2); s.at("noob", t_("proud"), (34.6, PV, -13.9), PI / 2, "linear")
s.at("noob", t_("proud", .01), (36.3, PV, -14.0), PI / 2); s.at("noob", t_("proud", 1.35), (39.5, PV, -14.0), PI / 2, "linear"); s.at("noob", t_("proud", 2.9), (39.5, PV, -14.0), PI / 2, "linear")
s.track("noob", (0, {"headYaw": .2, "headPitch": 0}), (.9, {"headYaw": .75, "headPitch": -.05}, "quad"), (1.9, {"headYaw": .2}, "quad"), (2.7, {"headYaw": .85}, "quad"), (4, {"headYaw": .5}), (t_("proud", 1.3), {"headYaw": .4}), (t_("proud", 1.9), {"headYaw": 1.05, "headPitch": -.12, "headRoll": -.10}, "quad"), (t_("proud", 2.2), {}), (t_("proud", 2.6), {"headYaw": -.55, "headPitch": .05, "headRoll": .06}, "quad"), (t_("proud", 3.2), {}), b=t_("granny"), only=["headYaw", "headPitch", "headRoll"], breathe=0)
s.at("noob", t_("granny", -.02), (50, PV, -13.9), PI / 2); s.at("noob", t_("granny", 3), (57, PV, -13.9), PI / 2, "linear")
s.at("noob", t_("crowd"), (38, PV, -15.5), PI / 2); s.at("noob", t_("run", -.02), (49.0, PV, -11.8), PI / 2); s.at("noob", t_("run"), (49.0, PV, -11.8), PI / 2, "linear")
s.at("noob", t_("run", .95), (49.1, PV, -11.8), PI / 2, "linear"); s.at("noob", t_("run", 2.6), (61.0, PV, -11.9), PI / 2, "in")
s.at("noob", t_("cover", .01), (57.4, PV, -12.1), PI / 2); s.at("noob", t_("cover", .55), (GX - .9, PV, -12.5), PI / 2, "linear"); s.at("noob", t_("cover", .85), CV, PI, "out")
s.track("noob", (t_("run"), {**STAND, "headPitch": -.35, "headRoll": .05}), (t_("run", .45), {"headPitch": -.40, "lean": -.10}, "quad"), (t_("run", .8), {"headPitch": .05, "headYaw": .1, "lean": .05}, "quad"), (t_("run", 1.1), {"headPitch": 0, "lean": .22}), b=t_("cover", .5), only=["headPitch", "headRoll", "headYaw", "lean"])
RF = {"lean": .62, "plant": .9, "lArmP": 1.15, "rArmP": 1.15, "lArmR": .30, "rArmR": .30, "headPitch": .30, "headYaw": 0, "headRoll": 0, "lLegR": .16, "rLegR": .16, "lLegP": .5, "rLegP": -.1}
FLOOR = {"rootY": -1.5, "lLegP": 1.45, "rLegP": 1.35, "lLegR": .18, "rLegR": .14, "lean": -.24, "lArmP": -.75, "rArmP": -.70, "lArmR": .32, "rArmR": .32, "headPitch": -.55}
d = t_("dark")
s.track("noob", (t_("cover", .5), {**STAND, "lArmP": 1.2, "rArmP": 1.2}), (t_("cover", .95), RF, "outBack"), (d + 1.0, {"headPitch": .40}), (d + 1.5, {"headPitch": .22, "headYaw": .25}, "quad"), (d + 2.0, {}), (d + 2.5, {"headPitch": -.10, "headYaw": .75, "headRoll": .1}, "quad"),
        (t_("lookup"), {**STAND, **FLOOR}), (t_("sign", 4.8), {"headPitch": -.62}), (t_("laugh"), {"headRoll": 0}), (t_("laugh", .9), {"headRoll": .12, "headPitch": -.48}, "quad"), (t_("laugh", 2.9), {"headRoll": -.08}, "quad"),
        (t_("push"), {**STAND, "lArmP": .9, "rArmP": .9, "lArmR": .45, "rArmR": .45, "headPitch": -.10}), (t_("push", 1.0), {"lArmP": 1.15, "rArmP": 1.15, "lArmR": .30, "rArmR": .30, "headRoll": .06}, "quad"),
        (t_("push", 1.35), {"twist": .8, "lean": .10, "lArmP": .2, "rArmP": 1.2, "lArmR": .9, "headYaw": -.3}, "outBack"), (t_("push", 1.75), {"twist": -.7, "rArmR": 1.0, "lArmP": 1.0, "lArmR": .3, "headYaw": .5}, "outBack"), (t_("push", 2.3), {"twist": .35, "headYaw": .1}, "quad"), (t_("push", 2.9), {**STAND, "headPitch": .18, "headRoll": .08}, "quad"),
        (t_("phone"), {**STAND, "headPitch": .05}), (t_("phone", .7), {"headYaw": .25, "headPitch": -.05}, "quad"), (t_("phone", 1.1), {"lArmP": .9, "rArmP": .9, "lArmR": .1, "rArmR": .1}, "quad"), (t_("phone", 2.3), {}), (t_("phone", 2.9), {"lArmP": .6, "rArmP": 1.05, "headPitch": .10, "headRoll": 0}, "quad"), (t_("phone", 4.3), {"headPitch": .22, "headYaw": .1}),
        (t_("photo"), {**STAND, "lArmP": 1.35, "rArmP": 1.35, "lArmR": -.30, "rArmR": -.30, "headPitch": .22}), (t_("him"), {}), (t_("hurt"), {"lArmP": .50, "rArmP": .50, "lArmR": .10, "rArmR": .10, "headPitch": .30}), (t_("hurt", .6), {}), (t_("hurt", 1.3), {"headPitch": -.10, "headRoll": .05}, "quad"), (END, {}), a=t_("cover", .5), fade=.1, breathe=.4)
s.at("noob", t_("lookup"), (GX - .2, PV, -12.7), 0); s.at("noob", t_("push", -.01), (GX - .2, PV, -12.7), 0, "linear"); N2 = (64.35, PV, -12.9)
s.at("noob", t_("push"), N2, 0); s.at("noob", t_("push", 1.25), N2, 0, "linear"); s.at("noob", t_("push", 1.55), np.add(N2, [-.5, 0, .2]), 0, "quad", turn=.01); s.at("noob", t_("push", 2.0), np.add(N2, [.3, 0, 0]), 0, "quad", turn=.01); s.at("noob", t_("phone", -.01), N2, 0, "linear")
s.at("noob", t_("phone", .6), N2, -.55, "quad"); s.at("noob", t_("photo"), N2, 0)
e = s.say("noob", "laughing", t_("laugh", .7))
s.faces("noob", (0, "decal_37"), (t_("proud", 1.8), "decal_71"), (t_("crack"), "mindblown"), (t_("run", .8), "decal_84"), (t_("cover", 1.0), "decal_40"), (d + 1.9, "decal_67"), (d + 2.4, "mindblown"), (t_("sign"), "mindblown"), (t_("laugh"), "decal_31"), (t_("laugh", .65), "decal_67"), (e + .1, "decal_84"),
        (t_("push"), "chuckles"), (t_("push", 1.25), "flabbergasted"), (t_("push", 2.7), "decal_64"), (t_("phone", .6), "decal_43"), (t_("phone", 2.75), "decal_25"), (t_("photo"), "decal_37"), (t_("hurt"), "decal_61"), (t_("hurt", 1.2), "decal_84"))

# ---- Grandma
s.char("granny", person("granny", extra=[{"file": jmesh("st_bag2"), "joint": "rsh", **grip("rsh", {"rArmP": .55, "rArmR": .30}, [-2.35, 2.05, 1.0]), "show": [0, t_("crowd")]}]), G0, 0, autoWalk=False)
SG = {**STAND, **SIT, "rArmP": .55, "rArmR": .30, "lArmP": .75, "lArmR": -.2}
g = t_("granny")
s.track("granny", (0, SG), (g, {"headRoll": .08}), (g + .9, {"headRoll": -.10, "headYaw": .15}, "quad"), (g + 1.8, {"headRoll": .10, "headYaw": -.1}, "quad"), (g + 2.7, {"headRoll": -.06}, "quad"), (t_("crowd"), {"headPitch": -.5, "headRoll": 0, "headYaw": 0}), (t_("cover"), {"headPitch": -.45, "lArmP": .9, "rArmP": .9}), (t_("cover", .7), {"headPitch": .45, "lean": .12, "lArmP": .75, "rArmP": .75, "lArmR": -.2, "rArmR": -.2}, "quad"), (d + 1.8, {}), (d + 2.5, {"headPitch": .10, "headYaw": .3}, "quad"), (t_("lookup"), {"headPitch": -.5, "lArmP": 1.2, "rArmP": 1.2}), (t_("push"), {**STAND, "lArmP": 2.6, "rArmP": 2.6, "headPitch": -.2}), (t_("photo"), {**STAND, "rArmP": 1.3, "headYaw": -.75, "headPitch": -.25}), fade=.05)
s.at("granny", t_("push", -.01), G0, 0, "linear"); s.at("granny", t_("push"), (0, -60, 0), 0); s.at("granny", t_("photo"), (67.0, 0, -4.9), PI + .10)
s.faces("granny", (0, "granny"), (t_("crowd"), "flabbergasted"), (t_("lookup"), "mindblown"), (t_("push"), "granny"))

# ---- Super Guest
s.char("guest", guest([(0, .5), (END, .5)]), (0, -40, 0), PI)
H1 = {**STAND, **FLOAT, "lArmP": PI - .02, "lArmR": .0, "headPitch": .55}
s.at("guest", t_("cover"), (0, -40, 0), PI); s.at("guest", HIT, UP, PI); l = t_("lookup"); s.at("guest", l, UP, PI, "linear")
for i in range(1, 8): s.at("guest", l + i * 1.2, UP + [0, .12 * (i % 2), 0], PI, "quad")
g = t_("sign")
L1 = {"rArmP": 1.05, "rArmR": .02, "headRoll": 0}; L2 = {"rArmP": 1.20, "rArmR": .30, "headRoll": .28}                        # the sign with his right hand: the left one holds the billboard
s.track("guest", (HIT, H1), (g + .9, {"rArmP": .12, "rArmR": .30}), (g + 1.25, L1, "outBack"), (g + 2.1, {}), (g + 2.6, L2, "quad"), (t_("laugh"), {}), (t_("photo"), {**STAND, **FLOAT, "headPitch": -.02, "lArmP": .3, "lArmR": .5, "rArmP": .3, "rArmR": .5}), (END, {}), breathe=.4)
s.chars["guest"]["accessories"].append({"preset": "thumbsUpHand", "color": "#17171A", "show": [g + 2.45, t_("laugh")]})
s.at("guest", t_("push", -.01), UP, PI, "linear"); s.at("guest", t_("push"), DOWN, PI); s.at("guest", t_("photo", 1.5), DOWN + [0, .15, 0], PI, "quad"); s.at("guest", END, DOWN, PI, "quad")

# ---- the crowd
who = ["girl", "man", "boy", "teacher", "dad", "woman", "barista"]
# start of the run, lane (z), when they run past the noob, where they stand for the picture
RUNS = [(61.5, -12.9), (59.8, -10.3), (64.4, -10.9), (66.6, -13.0), (57.6, -11.6), (69.0, -11.2), (71.6, -12.8)]
PUSH = [(-2.9, .25), (2.9, .45), (-5.6, .0), (5.6, .2), (-2.9, 1.05), (2.9, 1.25), (-8.2, .6)]
PIC = [(61.6, -3.9), (69.4, -3.0), (59.5, -2.6), (62.6, -1.4), (66.3, -1.2), (69.3, -.3), (57.3, -1.6)]
RN = {"lArmP": 2.7, "rArmP": 2.7, "lArmR": .25, "rArmR": .25}
c, p, f = t_("crowd"), t_("push"), t_("photo")
for i, w in enumerate(who):
    s.char(w, person(w), (0, -60, 0), autoWalk=True); x, z = RUNS[i]
    s.at(w, c - .6, (x + 1, PV, z), -PI / 2); s.at(w, c + 2.18, (x - 23, PV, z), -PI / 2, "linear"); s.at(w, c + 2.19, (0, -60, 0), 0)
    s.track(w, (c, {"lArmP": 2.5, "rArmP": 2.5, "lArmR": .4, "rArmR": .4, "headPitch": -.1}), *[(c + .18 * k, {"lArmR": .2 + .35 * (k % 2), "rArmR": .55 - .35 * (k % 2)}) for k in range(1, 13)], b=c + 2.3, only=["lArmP", "rArmP", "lArmR", "rArmR", "headPitch"])
    dx, dl = PUSH[i]; X = N2[0] + dx; s.at(w, p + dl - .01, (X * 1.0 + dx * .35, PV, -18.0), 0); s.at(w, p + dl + 1.35, (N2[0] + dx * .9, PV, -12.2), 0, "linear"); s.at(w, p + dl + 2.5, (N2[0] + dx * 1.3, .05, -2.5), 0, "linear"); s.at(w, p + dl + 2.51, (0, -60, 0), 0)
    s.track(w, (p, {**RN, "headPitch": -.15}), *[(p + .2 * k, {"lArmP": 2.4 + .4 * (k % 2), "rArmP": 2.8 - .4 * (k % 2)}) for k in range(1, 19)], b=p + 3.59, only=["lArmP", "rArmP", "lArmR", "rArmR", "headPitch"])
    px, pz = PIC[i]; yy = PI + (px - 64.4) * .05; s.at(w, f - .3, (px, 0, pz), yy); gd = yaw((px, pz), (DOWN[0], DOWN[2])); hy = (gd - yy + PI) % (2 * PI) - PI
    s.track(w, (f - .2, {**STAND, "headYaw": max(-1.1, min(1.1, hy * .8)), "headPitch": -.28, "lArmP": [.1, 2.7, .1, 2.8, .1, 2.7, 2.7][i], "rArmP": [.1, .1, 2.7, 2.8, 2.7, 2.7, 2.7][i], "lArmR": .2, "rArmR": .2}), *[(f + .35 * k, {"headRoll": .07 * (-1) ** (k + i)}) for k in range(1, 9)], a=f - .2)
    s.at(w, t_("picture"), (0, -60, 0), 0)
    s.faces(w, (c, ("flabbergasted", "nooo", "mindblown", "decal_65")[i % 4]), (p, ("decal_72", "decal_27", "decal_94", "decal_43")[i % 4]))
# the girl with the phone
h = t_("phone"); GP = (61.5, PV, -11.6)
PH = {"file": "/assets/accessories/phone.glb", "joint": "rsh"}
s.at("girl", h, (55.5, PV, -11.6), PI / 2); s.at("girl", h + .65, GP, yaw(GP, N2), "linear"); s.at("girl", h + 4.39, GP, yaw(GP, N2), "linear")
s.track("girl", (h, {**STAND, "rArmP": 1.0}), (h + .55, {"rArmP": 1.0}), (h + .9, {"rArmP": 1.35, "rArmR": -.12, "headRoll": .1}, "quad"), (h + 2.2, {"headRoll": -.08}, "quad"), (h + 3.0, {"rArmP": 1.28}, "quad"), (h + 4.3, {}), a=h, b=h + 4.39)
e = s.say("girl", "picture", h + 1.0); s.faces("girl", (h, "decal_43"), (h + .95, "decal_72"), (e, "chuckles"))
s.chars["girl"]["accessories"].append({"file": jmesh("st_phone"), "joint": "rsh", "scale": .42, **grip("rsh", {"rArmP": 1.35, "rArmR": -.12}, [-1.25, 3.55, 2.25], [-10, 0, 0]), "show": [h, h + 4.4]})
# the picture on the phone
fl = f + 1.35; z = t_("picture"); PX = np.array([64.35, 4.05, -11.0]); PW, PHH = 1.72, .97
s.model("st_phone", PX + [0, 0, .07], rotZ=PI / 2, scale=.54, show=[z, t_("hurt")]); s.pic(ART + "photo.jpg", PW, PHH, PX - [0, 0, .02], PI, show=[z, t_("hurt")])
s.base["pbr"] = {**s.base["pbr"], "dim": [[t_("cover", .6), 0], [HIT, .75], [t_("dark", 2.0), .75], [t_("dark", 2.5), 0]]}   # the shadow of the billboard
s.finish(flashes=[{"t": round(fl, 3), "in": .04, "hold": .05, "out": .35}])
