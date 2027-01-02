"""Scene 2, cereal: the noob's flat, the news about Super Guest."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from tools.grip import grip
s = Scene("s02", main="noob", key_dir=(.45, -1, -.55))
F = np.array([0, 0, 400.]); f = lambda *p: np.array(p, float) + F; ART = "/shorts/super-noob-vs-guest/art/"
TVP = f(0, 4.75, 5.95); SEAT = f(0, .85, -2.6)

s.shot("room", 2.9, (f(-5.6, 6.3, -5.5), f(.7, 3.3, 1.6), 58), (f(-5.0, 5.9, -5.3), f(.7, 3.3, 1.6), 55))
s.shot("rock", 2.6, ((9, 2.0, 24), (-6, 27, -30), 54), hh=0)
G0, D_IN = np.array([0, 17.0, 0.]), np.array([.34, -.50, .80]); D_IN /= np.linalg.norm(D_IN)          # where he meets the rock; the way it falls
D_UP = np.array([.22, .82, -.53]); D_UP /= np.linalg.norm(D_UP)                                          # the way he throws it back
G1 = G0 + D_IN * 8; G2 = G1 + [0, 5.0, 0]
s.shot("catch", 21 * F12, ((31, 9.5, 9), (2, 19.0, -4), 50), (.5, (31, 9.5, 9), (2, 18.5, -4), 50), (21 * F12, (27, 10, 10.5), G1 + [0, 3, -4], 46), hh=.5)
_f = -np.array([D_IN[0], 0, D_IN[2]]); _f /= np.linalg.norm(_f); _r = np.array([-_f[2], 0, _f[0]])           # his front, his side: his smile from the side, the rock in front of his nose
s.shot("hold", 12 * F12, (G1 + _r * 7.0 + _f * 2.2 + [0, 4.9, 0], G1 + _f * .9 + [0, 4.2, 0], 44), (G1 + _r * 6.4 + _f * 2.2 + [0, 4.9, 0], G1 + _f * .7 + [0, 4.4, 0], 40), hh=.6)
s.shot("spin", 33 * F12, (G1 + [27, -6.5, 27], G1 + [0, 4, 0], 50), (G1 + [24, -7.5, 30], G1 + [0, 7.5, 0], 56), hh=.8)
s.shot("throw", 15 * F12, (G2 + [-4.5, -4.0, 14], G2 + [1, 6.0, -3], 54), (.34, (G2 + [-4.5, -4.0, 14]), G2 + [1, 7.0, -3], 54), (15 * F12, G2 + [-3.5, -5.0, 15], G2 + [3, 15.0, -7], 62), hh=.8)
s.shot("blink", 22 * F12, (G2 + [-2.2, 2.6, 8.5], G2 + [-2.2, 2.6, 8.5] + D_UP * 30 + [0, -4.5, 0], 50), (G2 + [-2.0, 2.6, 8.0], G2 + [-2.0, 2.6, 8.0] + D_UP * 30 + [0, -4.0, 0], 47), hh=.4)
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
s.model("st_flat", F); s.pic(ART + "windowsky.jpg", 4.2, 4.4, f(-4.3, 5.9, -6.87), 0); s.model("st_tv", TVP); s.model("st_table2", f(0, 0, .3)); s.model("st_cloth", f(0, 2.75, .3)); s.model("st_armchair", f(0, 0, -2.3))
s.model("st_bowl", f(-.5, 2.8, -1.02)); s.model("st_sword", f(-2.0, 6.0, 6.85), rotY=PI / 2, rotX=0); s.model("mug", f(-1.6, 2.8, -.3)) if 0 else None
for x, z in ((-1.9, .9), (2.1, 1.0)): s.model("st_plate", f(x, 2.8, z))
s.model("st_cereal", f(1.55, 2.78, -.35), id="cereal", keys=[{"t": 0, "pos": r3(f(1.55, 2.78, -.35)), "rotY": PI + .22}, {"t": B["turn"][0] + .5, "pos": r3(f(1.55, 2.78, -.35)), "rotY": PI + .22}, {"t": B["turn"][0] + 2.2, "pos": r3(f(1.55, 2.78, -.35)), "rotY": 2 * PI + .22, "ease": "quad"}])
off = B["off"][0] + .55
for i, (a, b) in enumerate(((0, B["rock"][0]), (B["rock"][0], B["beaten"][0]), (B["beaten"][0], off))): s.pic(f"{ART}tv{i}.jpg", 5.8, 3.3, TVP - [0, 0, .05], PI, show=[a, b])
s.pic("/assets/fx/glow.png", 1.4, 1.4, TVP - [0, 0, .12], PI, add=True, show=[off, off + .18], grow=[[off, 1.2], [off + .18, .05]])
s.lights += [{"pos": r3(f(0, 7.4, -.5)), "color": "#FFD9A0", "intensity": 4.5, "range": 30}, {"pos": r3(TVP - [0, 0, 2.5]), "color": "#9CC8FF", "intensity": 2, "range": 14, "show": [0, off]}]
# the spoon: one grip that puts its tip in the bowl (LOW) and at his mouth (HIGH), always above the table
LOW, HIGH = {"rArmP": 1.509, "rArmR": .028, "rArmX": -.10}, {"rArmP": 2.243, "rArmR": .20, "rArmX": .088}
SPOON = {"at": [.029, -1.301, .329], "q": [round(float(v), 5) for v in Rot.from_euler("xyz", [1.879, -.317, 1.292]).as_quat()]}
s.char("noob", noob(face="decal_37", extra=[{"file": jmesh("st_spoon"), "joint": "rsh", **SPOON}]), SEAT, 0, autoWalk=False)
K = [(0, {**STAND, **SIT, "lArmP": 1.05, "lArmR": -.15, **LOW, "headPitch": -.08})]
def bites(a, b, hp=-.08):
    t = a
    while t + 1.3 < b:
        K.extend([(t, {**LOW, "headPitch": hp + .16}), (t + 2 * F12, {"rArmP": 1.47, "rArmR": -.02}, "quad"), (t + 4 * F12, {**LOW}, "quad"), (t + 8 * F12, {**HIGH, "headPitch": hp + .10}, "quad"), (t + 11 * F12, {"headPitch": hp + .02}), (t + 15 * F12, {**LOW, "headPitch": hp + .16}, "quad")]); t += 17 * F12
bites(.2, B["rock"][0]); bites(B["chew"][0] + .1, B["chew"][1])
t = B["toogood"][0]; K += [(t, {**LOW, "rArmP": 1.62, "headPitch": 0, "headYaw": 0}), (t + .4, {"headRoll": .10, "headYaw": .12}, "quad"), (t + 1.2, {"headRoll": -.06, "headYaw": -.10}, "quad"), (t + 2.3, {"headRoll": .05, "headYaw": 0, "headPitch": -.05}, "quad")]
t = B["off"][0]; K += [(t, {**LOW}), (t + .35, {"rArmP": 1.85, "headPitch": -.08}, "quad"), (t + .55, {"rArmP": 1.78}), (t + 1.2, {**LOW}, "quad")]
t = B["look"][0]; K += [(t, {"headPitch": -.05, "headYaw": 0}), (t + .5, {}), (t + 1.0, {"headPitch": .22, "headYaw": .50}, "quad")]
t = B["front"][0]; K += [(t, {"lArmP": .9, "lArmR": .1}), (B["turn"][0], {"lArmP": .9, "lArmR": .5}), (B["turn"][0] + .4, {"lArmP": 1.28, "lArmR": .24}, "quad"), (B["turn"][0] + 2.2, {"lArmR": -.06}, "quad"), (B["turn"][0] + 2.7, {"lArmP": .8, "lArmR": .2}, "quad")]
t = B["flat"][0]; K += [(t, {"headPitch": .20, "headYaw": .45, "headRoll": 0}), (t + .7, {"headPitch": .0, "headYaw": .10, "headRoll": .06}, "quad"), (END, {"headPitch": .05, "headRoll": .10})]
s.track("noob", *K, breathe=.6); s.at("noob", 0, SEAT, 0)
e = s.say("noob", "too_good", B["toogood"][0] + .35)
s.faces("noob", (0, "decal_37"), (B["toogood"][0], "decal_25"), (B["toogood"][0] + .3, "decal_67"), (e, "decal_37"), (B["look"][0] + .7, "decal_71"), (B["flat"][0] + .9, "decal_40"))

# ---- on the television: the park, the rock, the laser
s.model("st_park")
# The rock: it falls, he stops it with both hands, turns round with it, faster and faster, and throws it back where it came from. Its place follows from his
# (the hands stay on it): body at P looking along `ya`, arms pitched to `p`.
RAD = 8.0
def held(P, ya, p): return np.array(P) + Rot.from_euler("y", ya).apply(np.array([0, 3.65, 0]) + np.array([0, -math.cos(p), math.sin(p)]) * (1.45 + RAD * .93))
a, c, w0, z0, n0 = (s.beats[q][0] for q in ("rock", "catch", "spin", "throw", "blink")); n1 = s.beats["blink"][1]
tc = c + 6 * F12; rel = z0 + 4 * F12                                # the catch; he lets go
YI = yaw(D_IN, (0, 0, 0)); YT = math.atan2(D_UP[0], D_UP[2])
P0 = 1.72                                                           # arms while he holds it
TS = z0 - w0; al, wm = 5.4, 12.0                                    # the spin: how fast it quickens, its top speed (rad/s; one drawing = at most 57 degrees)
th = lambda u: al * u * u / 2 if u < wm / al else wm * wm / al / 2 + wm * (u - wm / al)
turn = th(TS); full = turn + (YT - .9 - YI - turn) % (2 * PI); kf = full / turn                  # it ends a little short of the throw
def guest_at(t):
    """(place, yaw, arm pitch)"""
    if t < tc: u = max(0, min(1, (t - c - F12) / (tc - c - F12))); return G0 + (np.array([-15, -16, 20.]) * (1 - u)), YI, P0
    if t < w0: return G0 + (G1 - G0) * (1 - math.exp(-5.2 * (t - tc))) + np.array([.10, .07, .05]) * math.sin(t * 61) * math.exp(-1.2 * (t - tc)), YI, P0 - .10 * math.exp(-6 * (t - tc))
    if t < z0: u = t - w0; k = ease("quad", u / TS); return G1 + (G2 - G1) * k, YI + kf * th(u), P0 + (.16 + .10 * k) * math.sin(kf * th(u))
    u = min(1, (t - z0) / (rel - z0)); return G2 + [0, -1.6 * math.sin(PI * u) + .0, 0], YI + full + .9 * u, [P0, 1.35, 1.15, 1.9, 2.75][min(4, int(round(u * 4)))]
def rock_at(t):
    if t < tc: return held(G0, YI, P0) - D_IN * 78 * (tc - t)
    if t <= rel: return held(*guest_at(t))
    d = t - rel; return held(*guest_at(rel)) + D_UP * (300 * d + 120 * d * d)
def rock_rot(t):
    q = Rot.from_euler("xyz", [1.6 * min(t, tc), .8 * min(t, tc), .5]); y_ = Rot.from_euler("y", (guest_at(min(t, rel))[1] - YI) if t > tc else 0)
    return Rot.from_euler("x", -6 * max(0, t - rel)) * y_ * q
T60 = np.arange(a, n1, 1 / 60)
s.bake("st_meteor", a, [(*rock_at(t), rock_rot(t)) for t in T60], scale=RAD, show=[a, n0 + 6 * F12])
s.pic("/assets/fx/glow.png", 24, 24, G0, billboard=True, add=True, bake=s.bake(None, a, [(*rock_at(t), Rot.identity()) for t in T60]), show=[a, n0 + 6 * F12], fade=[[a, .75], [tc, .7], [tc + .5, .35], [w0 + 1.2, .35], [z0, .7], [n1, .9]])
FIRE = ("#FF9A3C", "#FFC25A", "#FF7A2B", "#6B5A52", "#8A7468")
L = []
for t in np.arange(a - .7, tc, .028): q = rock_at(t); L.append([round(t, 3), *r3(q - D_IN * 5 + [s.R.uniform(-4, 4) for _ in range(3)]), *r3(D_IN * 12), s.R.uniform(6, 10), .4, 1.5, len(L)])            # the tail as it falls
for t in np.arange(w0 + .55, rel, .020): q = rock_at(t); v_ = (rock_at(t + .01) - rock_at(t - .01)) / .02; L.append([round(t, 3), *r3(q - v_ / (np.linalg.norm(v_) + 1) * 5 + [s.R.uniform(-3, 3) for _ in range(3)]), *r3(v_ * .10), s.R.uniform(3.5, 6), .4, .5, len(L)])   # a ring of fire as he turns
for t in np.arange(rel, n0 + .35, .012): q = rock_at(t); L.append([round(t, 3), *r3(q + [s.R.uniform(-2, 2) for _ in range(3)]), *r3(D_UP * 20), s.R.uniform(4, 7) * (1 + 1.2 * (t - rel)), .4, round(min(1.3, n0 + .70 - t), 3), len(L)])                                          # and the trail into the sky
s.puff(L, colors=FIRE, alpha=.8, grow=1.9, rise=2.0)
# the catch: a flash, a ring, crumbs; the ground under him blows away
HP = held(G0, YI, P0) + D_IN * RAD * .9
s.bits.append({"kind": "puff", "image": "/assets/fx/ring.png", "color": "#FFFFFF", "add": True, "alpha": .8, "grow": 7, "inRate": 60, "list": [[tc, *r3(HP), 0, 0, 0, 7, 0, .55, 0], [tc + F12, *r3(HP), 0, 0, 0, 4, 0, .5, 0], [rel, *r3(held(*guest_at(rel))), 0, 0, 0, 7, 0, .6, 0], *[[rel + .10 + .07 * i, *r3(rock_at(rel + .10 + .07 * i)), 0, 0, 0, 7 + 4 * i, 0, .6, 0] for i in range(4)]]})
s.bits.append({"kind": "puff", "image": "/assets/fx/glint.png", "color": "#FFF2C4", "add": True, "alpha": 1, "grow": 1.3, "inRate": 60, "list": [[tc, *r3(HP), 0, 0, 0, 34, 0, .25, 0], [rel, *r3(held(*guest_at(rel))), 0, 0, 0, 40, 0, .25, 0]]})
s.chips(s.burst(90, HP, D_IN * 14, 30, (.2, .8), tc, 3, jit=5), ("#4A4640", "#6B5A52", "#FF8A2B", "#3A3632"), g=26)
s.bits.append({"kind": "box", "color": "#FFC25A", "glow": True, "stretch": 9, "list": s.burst(70, HP, (0, 4, 0), 70, (.10, .22), tc, life=(.1, .5), sp=0, jit=2), "g": 30, "floor": .02})
ring = lambda t, n, r0, v, sz: [[round(t, 3), *r3((G1[0] + r0 * math.cos(q), .5, G1[2] + r0 * math.sin(q))), round(v * math.cos(q), 2), 1.2, round(v * math.sin(q), 2), s.R.uniform(*sz), .4, s.R.uniform(.7, 1.2), i] for i, q in enumerate(2 * PI * k / n + s.R.uniform(0, 1) for k in range(n))]
s.puff([q for t, v in ((tc, 26), *[(w0 + .5 + .22 * i, 10 + 2.2 * i) for i in range(10)], (rel, 40)) for q in ring(t, 14, 7, v, (2.0, 3.6))], alpha=.5, grow=2.4)
s.chips([[round(w0 + .8 + 1.9 * s.R.random(), 3), *r3((G1[0] + 11 * math.cos(q), .3, G1[2] + 11 * math.sin(q))), round(-20 * math.sin(q) + 4 * math.cos(q), 2), s.R.uniform(12, 26), round(20 * math.cos(q) + 4 * math.sin(q), 2), s.R.uniform(.25, .5), s.R.uniform(-9, 9), 3, i] for i, q in enumerate(s.R.uniform(0, 2 * PI) for _ in range(150))], ("#5FA544", "#7BBF55", "#4A8A3A", "#F2C14A"), kind="shard", g=16)   # leaves and grass pulled up by the wind
s.shake(tc, .05, .6)
for i in range(6): s.shake(w0 + .8 + .33 * i, .006 + .003 * i, .33, 9)
s.shake(rel, .05, .6)
# high in the sky a little light: once, and once more, bigger
BL = n0 + 9 * F12; SKY = G2 + [-2.1, 2.6, 8.2] + D_UP * 120
s.pic("/assets/fx/glint.png", 1, 1, SKY, billboard=True, add=True, show=[BL, n1], grow=[[BL, 12], [BL + F12, 36], [BL + 2 * F12, 10], [BL + 3 * F12, .01], [BL + 4 * F12, 50], [BL + 5 * F12, 90], [BL + 6 * F12, 50], [BL + 8 * F12, 16], [BL + 10 * F12, .01]])
s.pic("/assets/fx/glow.png", 1, 1, SKY, billboard=True, add=True, show=[BL + 4 * F12, BL + 8 * F12], grow=[[BL + 4 * F12, 24], [BL + 5 * F12, 42], [BL + 6 * F12, 24], [BL + 8 * F12, .01]])
s.char("guest", guest([(0, .7), (c, 2.0), (tc, 1.9), (tc + .8, .8), (w0 + .4, .6), (w0 + 1.4, 1.5), (z0, 1.8), (rel, 1.2), (rel + .2, 2.0), (n0, .9), (n1, .6), (s.beats["beaten"][0], .5), (END, .5)]), (0, -60, 0), PI)
s.at("guest", a, G0 + [-15, -40, 20], YI)
for i in range(int(round((n1 - c) * 12))):
    t = c + i * F12; q = guest_at(t); s.at("guest", t, q[0] + ([0, .25 * math.sin((t - rel) * 2.2), 0] if t > rel else [0, 0, 0]), q[1], "linear")
s.at("guest", s.beats["beaten"][0] - .01, G2, guest_at(rel)[1], "linear")
HOLDP = {**STAND, "lArmR": -.02, "rArmR": -.02, "headPitch": -.12, "lLegP": -.25, "rLegP": -.45, "lLegR": .06, "rLegR": .06}
Q = [(c, {**STAND, **FLY, "rArmP": 2.6, "lArmP": 2.6, "headPitch": -.6}), (tc - F12, {**HOLDP, "lArmP": 1.4, "rArmP": 1.4}), (tc, {**HOLDP, "lArmP": P0, "rArmP": P0}, "linear")]
for i in range(1, int(round((rel - tc) * 12)) + 1):
    t = tc + i * F12; p = guest_at(t)[2]; k = max(0, min(1, (t - w0) / TS)); Q.append((t, {"lArmP": round(p, 3), "rArmP": round(p, 3), "lLegP": -.25 - .45 * k + .12 * math.sin(t * 9) * (t < w0), "rLegP": -.45 - .45 * k - .12 * math.sin(t * 9) * (t < w0), "headPitch": -.12}, "linear"))
# one second with a mountain in his hands: he turns his head to the camera and smiles
for q in Q:
    if s.beats["hold"][0] + 3 * F12 - .01 <= q[0] <= w0 + F12: u = q[0] - s.beats["hold"][0]; q[1].update(headYaw=-.95 * (1 if u > 4.5 * F12 and q[0] < w0 - .01 else .5 if q[0] < w0 - .01 else 0), headRoll=.10 if u > 5.5 * F12 and q[0] < w0 - .01 else 0)
Q += [(rel + F12, {"lArmP": 3.0, "rArmP": 3.0, "lArmR": .1, "rArmR": .1, "lean": .18, "headPitch": -.55, "lLegP": -.7, "rLegP": -.5}, "linear"), (rel + .4, {"lArmP": 2.7, "rArmP": 2.5, "lArmR": .35, "rArmR": .35}, "out"), (n0, {**FLOAT, "lArmP": .3, "rArmP": .3, "lArmR": .45, "rArmR": .45, "lean": -.05, "headPitch": -.65}), (BL + 6 * F12, {}), (BL + 9 * F12, {"headPitch": -.5, "headRoll": .12}, "quad")]
s.track("guest", *Q, a=c, b=s.beats["beaten"][0], fade=.01, breathe=0)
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
for sh, im in (("rock", "lt_rock"), ("catch", "lt_rock"), ("hold", "lt_hero"), ("spin", "lt_hero"), ("throw", "lt_hero"), ("blink", "lt_hero"), ("beaten", "lt_hero"), ("mic", "lt_hero"), ("cool", "lt_hero")): s.overlay(f"{ART}{im}.png", sh)
s.finish()
