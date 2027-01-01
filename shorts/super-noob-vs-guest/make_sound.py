"""The sound: street, ball, horn, slow-motion drone and heartbeat, the kick, the crash -> build/voice.wav. .venv/bin/python shorts/super-noob-vs-guest/make_sound.py (times come from build_script.py)"""
import os
import sys

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from build_script import VT, V, T, DROP, FALL, P, BALL, BR, PV, GOT, RUN0, BONK, END, PI, ev  # noqa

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
for k in range(99):
    b = DROP + FALL + k * P
    if b > T - 5.96: break
    u = b - (T - 12.8); bounce(u, -9 if u > at("play") else -13, 1 + .03 * (k % 3))
    s(u + P / 2, "ball", -27, 1.5, cut=.08)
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
# ---- oops
O = at("oops")
glide(O + .70, 380, 250, .24, -23, .02); glide(O + .98, 300, 190, .36, -22, .03)
s(O + 1.45, "bfh1_rock_falling_01", -24, 1.2, cut=.5); bell(O + 1.75, 1318, -27, .5)

mix = mixes["fx"] + mixes["amb"] * 1.5 + mixes["mus"] * 1.75
mix = flt(mix, 28, "high"); mix = mix / .95
mix = np.tanh(mix * 1.05) * .93                                 # soft ceiling
k = int(.25 * SR); mix[-k:] *= np.linspace(1, 0, k)
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
sf.write(os.path.join(HERE, "build", "voice.wav"), mix, SR)
