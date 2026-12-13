"""Sound for the bedroom scene, synthesised (no samples): knocks, latch, door creak, footsteps, door shut, bed rustle.
Run: python3 shorts/bedroom/make_sfx.py  ->  shorts/bedroom/build/voice.wav (the renderer muxes it as the audio track).
Times match build_script.py.
"""
import os
import wave

import numpy as np

SR = 48000
DUR = 14.5
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
out = np.zeros(int(SR * DUR) + SR)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s
        y[i] = s
    return y


def add(t, x, gain=1.0):
    i = int(t * SR)
    out[i:i + len(x)] += gain * x


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def knock(force=1.0):
    """Knuckle on a hollow wooden door: a short click and a few decaying body modes."""
    t = tt(0.25)
    body = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t / d)
               for a, f, d, p in ((1.0, 172, 0.045, 0.3), (0.6, 318, 0.03, 1.1), (0.35, 547, 0.02, 2.0), (0.2, 905, 0.012, 0.7)))
    click = lowpass(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.004) * 2.5
    return force * (body + click)


def latch():
    t = tt(0.12)
    x = lowpass(rng.standard_normal(len(t)), 5000) * np.exp(-t / 0.006)
    x[int(0.035 * SR):] += 0.8 * lowpass(rng.standard_normal(len(t) - int(0.035 * SR)), 4000) * np.exp(-t[:len(t) - int(0.035 * SR)] / 0.005)
    return x + 0.3 * np.sin(2 * np.pi * 1450 * t) * np.exp(-t / 0.02)


def creak(sec):
    """Hinge creak: a buzzy tone whose pitch wanders, bursts of stick-slip."""
    t = tt(sec)
    f = 420 + 90 * np.sin(2 * np.pi * 0.9 * t) + 40 * np.sin(2 * np.pi * 2.7 * t + 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph) * 0.2
    grit = 0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2
    env = np.minimum(1, t / 0.15) * np.minimum(1, (sec - t) / 0.3)
    return lowpass(tone * grit * env, 1800) * 0.5


def step(force=1.0):
    t = tt(0.18)
    thud = np.sin(2 * np.pi * 95 * t) * np.exp(-t / 0.035)
    scuff = lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.03) * 0.8
    return force * (thud + scuff)


def shut():
    t = tt(0.5)
    thud = (np.sin(2 * np.pi * 78 * t) * np.exp(-t / 0.09) + 0.5 * np.sin(2 * np.pi * 141 * t) * np.exp(-t / 0.05))
    slam = lowpass(rng.standard_normal(len(t)), 1200) * np.exp(-t / 0.015) * 1.5
    return thud + slam


def rustle(sec):
    t = tt(sec)
    env = np.minimum(1, t / 0.2) * np.minimum(1, (sec - t) / 0.35) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) ** 2)
    return lowpass(lowpass(rng.standard_normal(len(t)), 2200), 2200) * env


# room tone: a faint, warm hiss so the silence between sounds is not dead
out[:] += lowpass(rng.standard_normal(len(out)), 400) * 0.004
for k, at in enumerate((0.8, 1.06, 1.32)):
    add(at, knock(1.0 - 0.08 * k), 0.55)
add(2.12, latch(), 0.35)
add(2.2, creak(1.0), 0.09)
add(2.85, step(0.8), 0.25)
add(3.25, step(0.6), 0.2)
add(7.3, step(0.6), 0.2)
add(7.7, step(0.8), 0.25)
add(8.2, creak(0.5), 0.06)
add(8.74, shut(), 0.5)
add(8.77, latch(), 0.3)
add(8.85, rustle(1.6), 0.05)        # turning on the bed and lying back

x = out[:int(SR * DUR)]
x = x / max(1e-9, np.abs(x).max()) * 0.8
pcm = (np.repeat(x[:, None], 2, axis=1) * 32767).astype(np.int16)
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
with wave.open(os.path.join(HERE, "build", "voice.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote build/voice.wav", DUR, "s")
