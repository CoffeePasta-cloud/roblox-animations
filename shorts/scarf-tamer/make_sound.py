"""Music and sound effects under the voices: build/voice.wav (from scripts/tts.py) -> build/voice_dry.wav (kept) -> build/voice.wav (the mix).
.venv/bin/python shorts/scarf-tamer/make_sound.py   (after build_script.py and tts.py; times come from build_script.py)"""
import hashlib
import os
import shutil
import sys

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from build_script import *  # noqa  (all the beat times)

B = os.path.join(HERE, "build")
mark = os.path.join(B, "mix.md5")
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
if not (os.path.exists(mark) and open(mark).read() == md5(f"{B}/voice.wav")):      # a fresh one from the TTS step
    shutil.copy(f"{B}/voice.wav", f"{B}/voice_dry.wav")
SR = 44100
v, _ = librosa.load(f"{B}/voice_dry.wav", sr=SR, mono=True)
N = int((END + .02) * SR)
v = np.pad(v, (0, max(0, N - len(v))))[:N]
fx, mus = np.zeros(N), np.zeros(N)
CACHE = {}


def load(name):
    if name not in CACHE:
        p = next(os.path.join(HERE, "sounds", name + e) for e in (".ogg", ".wav", ".mp3") if os.path.exists(os.path.join(HERE, "sounds", name + e)))
        y, _ = librosa.load(p, sr=SR, mono=True)
        k = np.abs(y) > .02 * np.abs(y).max()
        y = y[max(0, np.argmax(k) - 200):]
        CACHE[name] = y / (np.abs(y).max() + 1e-9)
    return CACHE[name]


def put(t, y, db=-12, to=None):
    to = fx if to is None else to
    i = int(t * SR)
    if i < 0:
        y, i = y[-i:], 0
    y = y[:max(0, N - i)]
    to[i:i + len(y)] += y * 10 ** (db / 20)


def s(t, name, db=-12, rate=1.0, cut=None, low=None, room=0):
    """a file at t; rate < 1 = lower and slower"""
    y = load(name)
    if rate != 1:
        y = np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y)
    if cut:
        y = y[:int(cut * SR)] * np.minimum(1, np.linspace(cut / .04, 0, int(cut * SR)))[:len(y)]
    if low:
        y = sosfilt(butter(2, low, "low", fs=SR, output="sos"), y)
    if room:
        r = np.random.default_rng(1)
        n = int(room * SR)
        ir = r.normal(0, 1, n) * np.exp(-np.linspace(0, 6.5, n))
        ir = sosfilt(butter(1, 3200, "low", fs=SR, output="sos"), ir)
        w = np.fft.irfft(np.fft.rfft(y, 2 ** 18) * np.fft.rfft(ir, 2 ** 18))[:len(y) + n]
        y = np.pad(y, (0, n)) + w / (np.abs(w).max() + 1e-9) * .45
    put(t, y, db)


T = lambda d: np.arange(int(d * SR)) / SR


def bell(t, f, db=-18, d=1.4):
    x = T(d)
    put(t, sum(a * np.sin(2 * PI * f * k * x) * np.exp(-x * q) for k, a, q in ((1, 1, 3), (2.01, .5, 5), (3.02, .25, 8), (5.4, .12, 14))), db)


def pluck(t, f, db=-16, d=.35):
    x = T(d)
    put(t, (np.sin(2 * PI * f * x) + .45 * np.sin(4 * PI * f * x) + .2 * np.sin(6 * PI * f * x)) * np.exp(-x * 16) * np.minimum(1, x / .003), db)


def thud(t, db=-8, f=62, d=.45):
    x = T(d)
    put(t, np.sin(2 * PI * (f * x + 22 * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * 11), db)


def glide(t, f0, f1, d, db=-20, wob=0):
    x = T(d)
    f = f0 * (f1 / f0) ** (x / d) * (1 + wob * np.sin(2 * PI * 9 * x))
    put(t, np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * np.minimum(1, x / d)) ** .6, db)


def whoosh(t, db=-17, k=1):
    s(t - .16, f"swish-{k}", db, .8)


# ---- the street, the cell
for i in range(4):
    s(-.11 + .40 * i, "creature_misc_02", -25, 1.5 + .12 * (i % 2))
    thud(.05 + .40 * i, -26, 120, .15)
whoosh(1.34, -14, 3)
s(1.40, "metal_02", -12, 1.0, room=.5)
s(T_CELL + .02, "creak1", -17, 1.1, cut=.62)
s(T_SLAM - .02, "doorClose_4", -6, .72, room=1.2)
s(T_SLAM, "metal_03", -10, .7, room=1.2)
thud(T_SLAM, -7, 55, .6)
s(T_SLAM + .30, "lock_03", -16)
s(T_ANY + .05, "chain_02", -19)
s(T_ANY + .22, "creature_misc_01", -19, 1.6)
s(T_SIZE + .05, "ogre3", -17, .62, low=900, room=.9)
thud(4.38, -11, 48, .5)
s(4.40, "chain_03", -19, .7)
s(T_GUY + .1, "chain_01", -21)
glide(T_POT + .42, 320, 520, .16, -24)
glide(T_POT + 1.02, 520, 300, .14, -25)
# ---- the search
whoosh(T_HALL, -14, 1)
for i in range(12):
    s(T_HALL + .12 + .35 * i, f"cloth{i % 4 + 1}", -24, 1.0 + .07 * (i % 3))
s(10.70, "creature_slime_02", -25, 1.35)
thud(T_BOOTS + .1, -16, 80, .25)
s(T_BOOT + .22, "handleSmallLeather", -16)
s(T_BOOT + .42, "handleSmallLeather", -18, 1.15)
thud(T_BAG + .36, -11, 70, .35)
s(T_BAG + .36, "wood_04", -17, .8)
s(T_BURG, "dropLeather", -17)
for i, t in enumerate((T_POCK, T_SLEEV, T_EAR)):
    whoosh(t + .05, -19, 5 + 2 * i)
    s(t + .12, f"cloth{i + 1}", -15)
s(20.42, "creature_slime_02", -20, 1.3)
s(20.95, "cloth4", -19, 1.2)
# ---- the sneeze, and then nothing at all
s(T_TICKLE + .02, "creature_slime_01", -14, 1.25)
glide(T_TICKLE + .40, 420, 900, .30, -27)
s(T_ACHOO + .02, "creature_slime_03", -7, 1.0)
s(T_ACHOO + .02, "swish-9", -11, .8)
thud(T_ACHOO + .03, -10, 75, .35)
s(T_ACHOO + .46, "creature_slime_02", -17, 1.4)
pluck(25.02, 900, -24, .18)                       # a drop falls off a moustache
put(25.02, np.sin(2 * PI * np.cumsum(700 + 900 * T(.07) / .07) / SR) * np.hanning(len(T(.07))), -22)
s(T_BLESS + .30, "stones_03", -19, .9, cut=.55)
for c in (T_BLESS + .16, T_BLESS + .74):
    pluck(c, 240, -19, .25)
whoosh(T_POINT + .14, -13, 3)
for i, n in enumerate(("blade_01", "blade_02", "blade_03", "metal_01")):
    s(T_POINT + .14 + .045 * i, n, -13, .95 + .05 * i, room=.6)
# ---- title, kingdom, Crystal
s(T_CARD - .02, "swish-7", -10, .55)
s(T_CARD + .05, "cloth2", -11, .8)
thud(T_CARD + .36, -9, 58, .6)
for k, f in enumerate((392, 494, 587, 784)):
    bell(T_CARD + .36 + .05 * k, f, -23)
whoosh(T_CARD1 - .1, -12, 1)
glide(T_CARD1 + .22, 500, 720, .10, -27)          # Pudding on his head
x = T(1.8)
put(T_FLY - .1, sosfilt(butter(2, [200, 900], "band", fs=SR, output="sos"), np.random.default_rng(3).normal(0, 1, len(x))) * np.hanning(len(x)), -19)
whoosh(T_WALK, -15, 5)
x = T(T_CLASS - T_HAND + .1)
u = x / x[-1]
put(T_HAND, sum(np.sin(2 * PI * f * x + k) * (1 + .3 * np.sin(2 * PI * (3 + k) * x)) for k, f in enumerate((220, 277.2, 330, 440))) * u ** 1.6 * np.minimum(1, (1 - u) * 30), -31)
thud(T_CLASS, -9, 60, .7)
s(T_CLASS - .02, "spell_01", -12, .9, room=1.0)
for k, f in enumerate((523, 659, 784, 1047, 1319)):
    bell(T_CLASS + .06 * k, f, -22)
bell(T_TURN + .55, 1047, -19)
bell(T_TURN + .63, 1568, -21)
# ---- classes
whoosh(T_WAR, -14, 1)
s(T_WAR + .10, "sword-unsheathe", -15)
glide(T_TIP, 700, 240, .46, -25)
s(T_TIP + .44, "metalPot1", -10, .8)
s(T_TIP + .52, "metalPot2", -13, .9)
thud(T_TIP + .46, -6, 52, .6)
whoosh(T_MAGE, -15, 3)
s(T_MAGE + .28, "spell_fire_01", -11)
s(T_MAGE + .50, "spell_fire_03", -9, .9)
thud(T_MAGE + .52, -10, 60, .5)
pluck(T_BROW + .02, 620, -15)
pluck(T_BROW + .10, 740, -16)
glide(T_BROW + .2, 900, 420, 1.0, -28, .05)
whoosh(T_HEAL, -15, 5)
whoosh(T_SUM, -15, 1)
s(T_SUM + .46, "stones_01", -17, .8)
s(T_SUM + .48, "spell_02", -12, .9, room=1.0)
s(T_SUM + .82, "magic1", -15)
for k, f in enumerate((880, 1109, 1319, 1760)):
    bell(T_SUM + .86 + .07 * k, f, -25)
thud(T_SUM + 1.38, -18, 90, .25)
whoosh(T_ASS, -15, 3)
for t, f in ((57.20, 196), (57.72, 233), (58.18, 277), (58.95, 185)):        # the eyes
    pluck(t, f, -13, .5)
    pluck(t, f * 2, -20, .5)

# ---- music: the jaunty one until the tickle; silence for the sneeze; the other from the title card on
def music(name, t0, t1, db, src=0, fin=.02, fout=.1):
    y, _ = librosa.load(os.path.join(HERE, "sounds", name + ".mp3"), sr=SR, mono=True, offset=src, duration=t1 - t0)
    y = y / np.sqrt((y ** 2).mean())
    n = len(y)
    y *= np.minimum(1, np.minimum(np.arange(n) / (fin * SR), (n - np.arange(n)) / (fout * SR)))
    put(t0, y, db, mus)


music("The_Bards_Tale", 0, T_TICKLE, -31, 0, .02, .12)
music("The_Old_Tower_Inn", T_CARD + .30, END, -30, 0, .02, 1.2)
# the music steps back while somebody talks
w = int(.03 * SR)
e = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, "same"))
talk = (e > .02).astype(float)
k = np.ones(int(.28 * SR)) / int(.28 * SR)
duck = 1 - .42 * np.clip(np.convolve(talk, k, "same") * 1.6, 0, 1)
out = v + fx * .9 + mus * duck * 1.25
pk = np.abs(out).max()
out = np.tanh(out / max(1, pk) * 1.15) / np.tanh(1.15) * .95 if pk > .95 else out
sf.write(f"{B}/voice.wav", np.stack([out, out], 1).astype(np.float32), SR, subtype="PCM_16")
open(mark, "w").write(md5(f"{B}/voice.wav"))
db = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
sp = e > .02
print("voice", db(v[sp]), "music under voice", db((mus * duck * 1.25)[sp]), "fx under voice", db(fx[sp] * .9), "peak before limiting", round(float(pk), 2))
