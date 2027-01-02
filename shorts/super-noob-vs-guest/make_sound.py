"""The sound: only the ball, the lorry's horn and the cafe owner's line (the music and the rest are added by hand) -> build/voice.wav.
.venv/bin/python shorts/super-noob-vs-guest/make_sound.py (times come from build_script.py)"""
import os
import sys

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from build_script import V, VT, T, BALL, BALL2, TL, GOT, END, SAY, THINK  # noqa

SR = 44100
N = int((END + .02) * SR)
mix, CACHE = np.zeros(N), {}
at = lambda n, u=0.0: VT[n][0] + u


def load(name):
    if name not in CACHE:
        y, _ = librosa.load(os.path.join(HERE, "sounds", name + ".ogg"), sr=SR, mono=True)
        k = np.abs(y) > .06 * np.abs(y).max(); y = y[max(0, np.argmax(k) - 150):]
        CACHE[name] = y / (np.abs(y).max() + 1e-9)
    return CACHE[name]


def s(t, name, db=-12, rate=1.0, cut=None, low=None, room=0):
    """rate: speed and pitch, cut: seconds kept, low: low pass (Hz), room: seconds of echo"""
    y = load(name)
    if rate != 1: y = np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y)
    if cut: y = y[:int(cut * SR)]
    n = len(y); k = min(n, int(min(.35, cut * .4 if cut else .05) * SR)); y = y.copy(); y[n - k:] *= np.linspace(1, 0, k)
    if low: y = sosfilt(butter(2, low, "low", fs=SR, output="sos"), y)
    if room:
        m = int(room * SR); ir = sosfilt(butter(1, 2800, "low", fs=SR, output="sos"), np.random.default_rng(1).normal(0, 1, m) * np.exp(-np.linspace(0, 6.5, m)))
        L = 2 ** int(np.ceil(np.log2(len(y) + m))); w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L))[:len(y) + m]
        y = np.pad(y, (0, m)) + w / (np.abs(w).max() + 1e-9) * .5
    i = int(t * SR); y = y[:max(0, N - i)]; mix[i:i + len(y)] += y * 10 ** (db / 20)


def video(t):
    """video time of a scene time before the slow motion"""
    return next(V(t, n) for n in ("open", "play", "lose", "run", "truck", "grab") if VT[n][2][0][1] <= t <= VT[n][2][-1][1])


last, log = -9, []
for a, b, c in zip(BALL, BALL[1:], BALL[2:]):                  # every time the ball touches the ground: the dribble, then away over the kerb
    if b[0] < GOT and b[2] < a[2] - .004 and c[2] >= b[2] and b[0] - last > .08:
        fall = (a[2] - b[2]) * 60; last = b[0]
        if b[0] > TL and fall < 1.2: continue
        db = (-5 if video(b[0]) > at("play") else -8) if b[0] < TL else -5 + 12 * np.log10(min(1, fall / 9)); u = video(b[0]); log.append(round(u, 2)); s(u, "ball", db, 1 + .03 * (len(log) % 3), cut=.32)
HORN = at("grab", .92)
s(HORN, "truck_horn", -4, 1.0, cut=.62, room=.5)
s(at("grab", 1.50), "truck_horn", -9, .42, cut=3.4, low=1400, room=1.2)          # time slows: the same horn, slow and deep
for a, b, c in zip(BALL2, BALL2[1:], BALL2[2:]):               # the ball falls out of his hands when the cafe is hit
    if b[2] < a[2] and c[2] > b[2] + .004 and b[0] < VT["drop"][2][-1][1]:
        u = V(b[0], "drop"); log.append(round(u, 2)); s(u, "ball", -5 + 10 * np.log10(max(.05, min(1, (a[2] - b[2]) * 60 / 9))), 1.02, cut=.32)
s(SAY, "my_shop", -1.5)
s(THINK, "down_on_me", -3.5, room=.45)                        # in his head: with an echo
print("ball", log, "horn", round(HORN, 2), "voice", round(SAY, 2), "peak", round(float(np.abs(mix).max()), 2))
mix = np.tanh(mix) / np.tanh(1) * .9 if np.abs(mix).max() > .95 else mix
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
sf.write(os.path.join(HERE, "build", "voice.wav"), mix, SR)
