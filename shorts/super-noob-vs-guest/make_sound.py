"""The sound: street, ball, horn, slow-motion drone and heartbeat, the kick, the crash -> build/voice.wav. .venv/bin/python shorts/super-noob-vs-guest/make_sound.py (times come from build_script.py)"""
import os
import sys

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from build_script import VT, V, T, BALL, BR, PV, GOT, RUN0, BONK, END, PI, ev, BALL2, KN, SAY  # noqa

SR = 44100
N = int((END + .02) * SR)
mixes = {k: np.zeros(N) for k in ("fx", "amb", "mus")}
CACHE = {}
at = lambda n, u=0.0: VT[n][0] + u


def flt(y, f, kind="low", o=2):
    return sosfilt(butter(o, f, kind, fs=SR, output="sos"), y)


def load(name):
    if name not in CACHE:
        p = next(os.path.join(HERE, "sounds", name + e) for e in (".ogg", ".wav", ".mp3") if os.path.exists(os.path.join(HERE, "sounds", name + e)))
        y, _ = librosa.load(p, sr=SR, mono=True)
        k = np.abs(y) > .06 * np.abs(y).max()
        y = y[max(0, np.argmax(k) - 150):]
        CACHE[name] = y / (np.abs(y).max() + 1e-9)
    return CACHE[name]


def put(t, y, db=-12, to="fx"):
    i = int(t * SR)
    if i < 0: y, i = y[-i:], 0
    y = y[:max(0, N - i)]
    mixes[to][i:i + len(y)] += y * 10 ** (db / 20)


def s(t, name, db=-12, rate=1.0, cut=None, low=None, high=None, room=0, off=0, fin=0, to="fx"):
    y = load(name)[int(off * SR):]
    if rate != 1: y = np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y)
    if cut: y = y[:int(cut * SR)]
    n = len(y); k = min(n, int(.05 * SR) if not cut else int(min(.35, cut * .4) * SR)); y = y.copy(); y[n - k:] *= np.linspace(1, 0, k)
    if fin: k = min(n, int(fin * SR)); y[:k] *= np.linspace(0, 1, k)
    if low: y = flt(y, low)
    if high: y = flt(y, high, "high")
    if room:
        m = int(room * SR); ir = flt(np.random.default_rng(1).normal(0, 1, m) * np.exp(-np.linspace(0, 6.5, m)), 2800, o=1)
        L = 2 ** int(np.ceil(np.log2(len(y) + m))); w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L))[:len(y) + m]
        y = np.pad(y, (0, m)) + w / (np.abs(w).max() + 1e-9) * .5
    put(t, y, db, to)


X = lambda d: np.arange(int(d * SR)) / SR
def bell(t, f, db=-18, d=1.4, to="fx"):
    x = X(d); put(t, sum(a * np.sin(2 * PI * f * k * x) * np.exp(-x * q) for k, a, q in ((1, 1, 3), (2.01, .5, 5), (3.02, .25, 8), (5.4, .12, 14))), db, to)
def pluck(t, f, db=-16, d=.5, to="mus"):
    x = X(d); put(t, (np.sin(2 * PI * f * x) + .45 * np.sin(4 * PI * f * x) + .22 * np.sin(6 * PI * f * x)) * np.exp(-x * 9) * np.minimum(1, x / .004), db, to)
def thud(t, db=-8, f=62, d=.45):
    x = X(d); put(t, np.sin(2 * PI * (f * x + 22 * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * 11), db)
def glide(t, f0, f1, d, db=-20, wob=0, to="fx"):
    x = X(d); f = f0 * (f1 / f0) ** (x / d) * (1 + wob * np.sin(2 * PI * 7 * x)); put(t, np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * np.minimum(1, x / d)) ** .5, db, to)
def noise(t, d, f0, f1, db, rise=.5, seed=3, to="fx"):
    """a band of noise sliding from f0 to f1: whooshes, steam, wind"""
    n = int(d * SR); y = np.random.default_rng(seed).normal(0, 1, n); out = np.zeros(n); H = 1024; w = np.hanning(2 * H)
    for a in range(0, n - 2 * H, H):
        f = f0 * (f1 / f0) ** (a / n); F = np.fft.rfft(y[a:a + 2 * H] * w); q = np.fft.rfftfreq(2 * H, 1 / SR); out[a:a + 2 * H] += np.fft.irfft(F * np.exp(-(np.log2((q + 1) / f) / .7) ** 2))
    u = np.linspace(0, 1, n); e = np.where(u < rise, (u / rise) ** 2, ((1 - u) / (1 - rise)) ** 1.4); put(t, out / (np.abs(out).max() + 1e-9) * e, db, to)


SL0, SL1 = at("grab", 1.45), at("dive")                        # the first slow motion
HIT = at("kick", .14)
SL2, FLY = HIT + .10, at("fly")                                # the second

# ---- the street: full in real time, under water in slow motion
st = np.resize(load("street")[int(3 * SR):int(50 * SR)], N); lo = flt(st, 260)
tt = np.arange(N) / SR
ramp = lambda a, d: np.clip((tt - a) / d, 0, 1)
slow = ramp(SL0, .35) - ramp(SL1, .04) + ramp(HIT - .05, .05) - ramp(FLY - .03, .05)
after = ramp(FLY, .2)
mixes["amb"] += st * (1 - slow) * 10 ** (-23 / 20) * (1 - .45 * after) + lo * slow * 10 ** (-17 / 20)

# ---- a small happy tune until the horn
n = lambda k: 261.63 * 2 ** (k / 12)
B8 = .28
tune = [7, None, 12, None, 16, None, 12, 14, 16, None, 14, None, 12, None, 7, None, 9, None, 14, None, 17, None, 14, 16, 17, None, 16, None, 14, None, 11, None]
bass = [0, 0, -3, -3, 2, 2, -5, -5]
i = 0
HORN = at("grab", .92)
while .15 + i * B8 < HORN - .1:
    t = .15 + i * B8; k = tune[i % 32]; v = 0 if t < at("run") else -2
    if k is not None: pluck(t, n(k), -19 + v)
    if i % 2 == 0: pluck(t, n(bass[i // 4 % 8] - 12), -20 + v, .6)
    else:
        for q in (4, 7): pluck(t, n(bass[i // 4 % 8] + q), -27 + v, .25)
    i += 1
bell(.0, n(24), -30)

# ---- the ball
def bounce(t, db, rate=1.0):
    s(t, "ball", db, rate, cut=.30); thud(t, db - 5, 105, .12)
for a, b, c in zip(BALL, BALL[1:], BALL[2:]):                  # the dribble: floor, hand, floor
    if b[0] > T - 5.96: break
    u = b[0] - (T - 12.8)
    if b[2] < a[2] and c[2] >= b[2]: bounce(u, -9 if u > at("play") else -13, 1 + .03 * (int(u * 7) % 3))
    elif b[2] > a[2] + 1e-6 and c[2] <= b[2]: s(u, "ball", -25, 1.5, cut=.08)
last = -9
for a, b, c in zip(BALL, BALL[1:], BALL[2:]):                  # away over the kerb: every time it touches down
    if b[0] > T - 5.95 and b[2] < a[2] - .004 and c[2] >= b[2] and b[0] - last > .08 and b[0] < T - 2.3 and a[2] - b[2] > .02:
        last = b[0]; sp = (a[2] - b[2]) * 60; u = b[0] - (T - 12.8) if b[0] < T - 4.1 else at("run") + b[0] - (T - 4.0)
        bounce(u, -9 + 12 * np.log10(max(.05, sp / 9)), 1.0)
glide(at("lose", .48), 420, 900, .22, -25)
# his feet
for k in range(9): s(at("run") + .06 + .19 * k, "wood_falling_02", -25 + .5 * k, 1.9, cut=.09, low=1600)
s(at("grab") + .10, "ball", -20, 1.3, cut=.12)
bell(at("grab", .62), n(19), -24, .6); bell(at("grab", .70), n(24), -24, .8)

# ---- the lorry comes
s(at("truck") - .25, "truck_engine", -9, 1.25, cut=1.9, off=6, fin=.6, low=3500)
noise(at("truck", .10), 1.5, 250, 900, -11, .5); thud(at("truck", .82), -8, 48, .7); s(at("truck", .80), "metal_sheet_02", -19, .8)
s(at("grab"), "truck_engine", -17, 1.1, cut=1.6, off=9, fin=.9, low=1400)
s(HORN, "truck_horn", -4, 1.0, cut=.62, room=.5)
s(HORN + .02, "screech3", -14, 1.0, cut=.75)

# ---- slow motion: horn and tyres sink, a drone, a heart
glide(SL0 - .05, 300, 55, .9, -14)
s(SL0 + .05, "truck_horn", -10, .42, cut=3.4, low=900, room=1.2); s(SL0 + .4, "screech3", -19, .30, cut=5, low=1500, room=.8)
def drone(a, b, db, f=41):
    x = X(b - a); y = sum(np.sin(2 * PI * f * m * x + p) / q for m, p, q in ((1, 0, 1), (1.006, 1, 1), (2.01, 2, 2), (3.0, 0, 4))) / 3 * (1 + .25 * np.sin(2 * PI * .7 * x)); e = np.minimum(1, x / .5) * np.minimum(1, (b - a - x) / .08); put(a, y * e, db)
drone(SL0, SL1, -11); noise(SL0, SL1 - SL0, 90, 420, -17, .96, 8)
h = SL0 + .55; gap = .98
while h < SL1 - .15:
    thud(h, -5, 50, .30); thud(h + .20, -8, 44, .28); h += gap; gap *= .93
s(at("mom", .40), "truck_horn", -25, .25, cut=1.2, low=500)
noise(at("mom", .35), .9, 200, 500, -19, .4, 4)
s(at("close", .2), "truck_engine", -11, .33, cut=1.8, off=6, fin=1.2, low=700)

# ---- he dives in: real time
noise(at("dive") - .06, .80, 500, 2600, -5, .82, 5); noise(at("dive"), .72, 120, 340, -9, .9, 6)
glide(at("dive"), 1500, 420, .55, -25)
# ---- the kick
thud(HIT, -1, 40, 1.1); thud(HIT + .012, -4, 78, .5)
s(HIT, "boom_chunky", -3, .85, cut=3.2); s(HIT, "crash", -3, .9); s(HIT, "metal_slam_01", -5, .7, room=1.0); s(HIT + .01, "bfh1_metal_hit_05", -7, .6, room=.8)
s(HIT + .05, "metal_sheet_05", -10, .45, cut=2.2, room=1.0)
# and it hangs there
glide(HIT + .10, 240, 46, 1.2, -13); drone(HIT + .15, FLY, -15, 49); noise(HIT + .2, FLY - HIT - .2, 260, 130, -23, .3, 9)
s(HIT + .30, "mirror", -14, .38, cut=3.5, room=1.4); s(HIT + 1.1, "bfh1_glass_falling_01", -17, .45, cut=3, room=1.4)
s(at("dent", .05), "bfh1_metal_falling_03", -13, .36, cut=2.2, low=2600, room=1.0); s(at("dent", .6), "metal_sheet_02", -14, .32, cut=1.9, low=2200, room=1.0)
s(at("awe", .2), "bfh1_glass_falling_03", -21, .5, cut=2.0, room=1.4)
for k in range(5): thud(at("dent", .5) + 1.05 * k, -15, 46, .3)
# he looks up: a warm chord; the wink
for k, q in enumerate((0, 7, 12, 16, 19)):
    x = X(4.3 - .1 * k); put(at("awe", .55) + .1 * k, (np.sin(2 * PI * n(q) * x) + .5 * np.sin(2 * PI * n(q) * 1.004 * x) + .2 * np.sin(4 * PI * n(q) * x)) * np.minimum(1, x / .9) * np.minimum(1, (x[-1] - x) / .8), -29, "mus")
glide(at("wink", .50), 300, 430, .25, -27)
bell(at("wink", 1.60), n(36), -15, 1.3); bell(at("wink", 1.67), n(43), -17, 1.2); bell(at("wink", 1.74), n(48), -21, 1.0)

# ---- real time again: it flies, it goes in
noise(FLY - .10, .55, 300, 1500, -6, .35, 7); s(FLY, "metal_slam_01", -9, .8); s(FLY, "screech3", -18, 1.3, cut=.3)
def smash(t, db, low=None):
    thud(t, db - 1, 42, 1.0)
    s(t, "boom_chunky", db - 2, 1.0, cut=2.6, low=low); s(t, "crash", db - 2, .8, low=low); s(t + .01, "glass_breaking", db - 4, 1.0, low=low); s(t + .05, "glass_burst", db - 5, .9, low=low)
    s(t + .03, "bfh1_rock_breaking_01", db - 2, .8, low=low); s(t + .14, "bfh1_rock_breaking_02", db - 3, .8, low=low); s(t + .08, "bfh1_wood_breaking_01", db - 6, .8, low=low); s(t + .25, "bfh1_wood_breaking_03", db - 6, .85, low=low)
    s(t + .20, "cave_in", db - 4, .95, low=low); s(t + .10, "metal_slam_01", db - 6, .6, low=low, room=.8)
c = ev["contact"]
smash(V(c, "fly"), 0)
smash(V(c, "smash") + .01, -4)
s(at("smash", .5), "bfh1_rock_falling_01", -9, .9); s(at("smash", .8), "bfh1_glass_falling_01", -12)
smash(V(c, "inside") + .01, -5, 5200)
s(at("inside", .5), "bfh1_wood_breaking_03", -9, .7)
# ---- after: bits come down, steam, a far car alarm, and the cup
A = at("after")
for u, k, db, r in ((.05, "bfh1_rock_falling_03", -13, .9), (.5, "bfh1_glass_falling_03", -18, 1), (.9, "bfh1_rock_falling_06", -18, 1), (1.3, "bfh1_metal_falling_05", -20, .9), (1.9, "bfh1_glass_falling_01", -25, 1.1)): s(A + u, k, db, r, cut=1.6)
s(A + .15, "bfh1_metal_falling_01", -14, .8)
noise(A - .2, END - A, 3800, 3000, -30, .15, 11)
for k in range(14):                                            # the alarm of a parked car down the street
    t = A + .35 + .40 * k
    if t > END - .3: break
    glide(t, 950 if k % 2 else 760, 980 if k % 2 else 740, .36, -37)
CUP = V(BONK, "after")
s(CUP - 1.55, "wood_squeak_01", -13, .6, cut=.8, room=.5); glide(CUP - .82, 1500, 420, .78, -22, .012)
thud(CUP, -4, 88, .5); s(CUP, "metal_hit_03", -5, .7, room=.5); s(CUP + .01, "metal_slam_01", -9, 1.1); bell(CUP, 392, -13, 1.2); s(CUP + .2, "metal_sheet_05", -18, .9, cut=.9)
# ---- the ball he let go of: slow, deep bounces
for a, b, c in zip(BALL2, BALL2[1:], BALL2[2:]):
    if b[2] < a[2] and c[2] > b[2] and b[0] < T + .158:
        name = "awe" if b[0] < T + .112 else "wink"; u = V(b[0], name); q = (a[2] - b[2]) * 60 / 2.5
        s(u, "ball", -9 + 10 * np.log10(max(.05, min(1, q))), .5, cut=.6, room=.7); thud(u, -12 + 8 * np.log10(max(.05, min(1, q))), 70, .35)
noise(at("awe", 1.35), 1.0, 700, 250, -24, .2, 12)

# ---- proud: one, two, the dust comes off his hands
def clap(t, db, r=1.0, seed=1):
    x = X(.11); y = np.random.default_rng(seed).normal(0, 1, len(x)) * (np.exp(-x * 90) + .25 * np.exp(-x * 32)); y = flt(flt(y, 2600 * r), 420 * r, "high"); put(t, y / np.abs(y).max(), db); noise(t + .01, .16, 1900, 2800, db - 9, .15, seed + 30)
for k in range(6): clap(V(T + 5.55 + .27 * k, "proud"), -9 - (k % 2) * 1.5, 1 + .06 * (k % 3), k)
for k, q in enumerate((7, 12, 16, 19, 24)): pluck(at("proud", 2.05) + .09 * k, n(q), -15, .9)
# ---- the other one: wind up there, a cool chime, a slap on the face, no no no, gone
noise(at("float") - .1, 1.9, 300, 700, -16, .4, 13); noise(at("shame") - .2, 3.9, 420, 520, -14, .5, 14); noise(at("float"), .7, 2200, 700, -18, .25, 15)
for k, q in enumerate((0, 7, 14, 19)):
    x = X(2.6); put(at("float", .25) + .07 * k, np.sin(2 * PI * n(q) * x + .6 * np.sin(2 * PI * n(q) * 2 * x) * np.exp(-3 * x)) * np.exp(-1.5 * x) * np.minimum(1, x / .01), -24, "mus")
clap(V(T + 10.85, "shame") - .03, -7, .62, 9); thud(V(T + 10.85, "shame") - .03, -13, 110, .15)
for k in range(8):
    t = V(T + 10.95 + .30 * k, "shame"); noise(t, .30, 500, 900, -15, .5, 40 + k)
    if k in (1, 3, 5):                                         # tsk, tsk, tsk
        x = X(.05); y = flt(np.random.default_rng(k).normal(0, 1, len(x)) * np.exp(-x * 120), 3200, "high"); put(t + .1, y / np.abs(y).max(), -13)
L = V(T + 14.2, "leave")
noise(L - .15, 1.2, 260, 2400, -4, .22, 16); noise(L - .05, 1.5, 1600, 300, -12, .12, 17); thud(L, -7, 52, .6); s(L, "boom_chunky", -15, 1.3, cut=1.2, low=900, room=.8)
# ---- he does not like that
def growl(a, d, f, db):
    x = X(d); y = sum(np.sign(np.sin(2 * PI * f * m * x)) * v for m, v in ((1, 1), (1.008, .8), (2.005, .4))) * np.minimum(1, x / (d * .6)) * np.minimum(1, (d - x) / .12) * (1 + .3 * np.sin(2 * PI * 9 * x)); put(a, flt(y / 2.5, 420), db)
growl(at("glare", .1), 3.35, 49, -9); noise(at("glare", .2), 1.6, 300, 420, -16, .5, 18)
AN = V(T + 17.55, "anger")
thud(AN, -3, 44, .9); s(AN, "metal_slam_01", -15, .6, low=1500, room=1.0)
for q in (-24, -18, -12, -6): x = X(1.25); put(AN, flt(np.sign(np.sin(2 * PI * n(q) * x)) * np.exp(-2.2 * x) * np.minimum(1, x / .006), 1500), -20, "mus")
# ---- mother and son are still not over it
for q in (12, 13, 18): x = X(1.9); put(at("shock", .1), np.sin(2 * PI * n(q) * x) * (.6 + .4 * np.sin(2 * PI * 11 * x)) * np.minimum(1, x / .25) * np.minimum(1, (x[-1] - x) / .5), -21, "mus")
bell(at("shock", .08), n(25), -17, .8)
# ---- the owner runs up, stops, and goes down
for k in range(9): u = V(T + 20.98 + .17 * k, "owner"); s(u, "wood_falling_02", -8 + .5 * k, 1.35, cut=.11, low=1500); thud(u, -12 + .5 * k, 95, .1)
noise(V(T + 22.35, "owner"), .32, 900, 400, -17, .2, 19); s(V(T + 22.4, "owner"), "bfh1_rock_falling_06", -12, 1.1, cut=.7)
K = V(KN, "myshop")
thud(K, -4, 66, .5); thud(K + .03, -8, 92, .25); s(K, "bfh1_rock_falling_03", -16, 1.1, cut=.8); s(K, "wood_falling_02", -11, .7, cut=.3, low=900)
y = load("my_shop"); put(SAY, flt(y, 110, "high"), -1.5)
m = int(.9 * SR); ir = flt(np.random.default_rng(2).normal(0, 1, m) * np.exp(-np.linspace(0, 6.5, m)), 2400, o=1); z = np.convolve(y, ir)[:len(y) + m] if len(y) < 5000 else np.fft.irfft(np.fft.rfft(y, 2 ** 18) * np.fft.rfft(ir, 2 ** 18))[:len(y) + m]; put(SAY, z / np.abs(z).max(), -16)
for a, ks in ((.15, (-5, 0, 3, 7)), (1.75, (-9, -1, 3, 8)), (3.05, (-12, 0, 3, 7))):          # a slow sad chord under it
    for q in ks: x = X(2.6); put(K + a, (np.sin(2 * PI * n(q) * x) + .5 * np.sin(2 * PI * n(q) * 1.005 * x)) * np.minimum(1, x / .5) * np.minimum(1, (x[-1] - x) / 1.0), -30, "mus")
for a, q in ((2.15, 15), (2.5, 14), (2.85, 12)): pluck(K + a, n(q), -19, 1.0)

mix = mixes["fx"] + mixes["amb"] * 1.5 + mixes["mus"] * 1.75
mix = flt(mix, 28, "high"); mix = mix / .95
mix = np.tanh(mix * 1.05) * .93                                 # soft ceiling
k = int(.25 * SR); mix[-k:] *= np.linspace(1, 0, k)
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
sf.write(os.path.join(HERE, "build", "voice.wav"), mix, SR)
