"""The sound of dad's way to school, made from nothing but noise and sines (no files, no downloads). mix(T) writes build/voice.wav; T holds the times of build_script.py."""
import math
import os

import numpy as np
import soundfile as sf

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
R = np.random.default_rng(7)
ar = lambda d: np.arange(int(d * SR)) / SR


def noise(d, lo, hi, tilt=0.0):
    """Noise between lo and hi Hz with soft edges; tilt in dB per octave."""
    n = int(d * SR); f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    g = 1 / np.sqrt(1 + (lo / f) ** 6) / np.sqrt(1 + (f / hi) ** 6) * (f / 1000) ** (tilt / 6.02)
    x = np.fft.irfft(np.fft.rfft(R.standard_normal(n)) * g, n); return x / (np.sqrt(np.mean(x * x)) + 1e-9)


def env(n, a, r, p=1.0):
    """Attack a s, release r s, over n samples."""
    t = np.arange(n) / SR; d = n / SR; return (np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)) ** p


def hit(d, lo, hi, dec, tilt=0.0):
    x = noise(d, lo, hi, tilt); return x * np.exp(-ar(d) / dec)[:len(x)] * env(len(x), 0.002, 0.01)


def voice(d, f0, f1, vowels, breath=0.03, vib=0.0):
    """A cartoon voice: a buzzy tone gliding f0 -> f1 through formants (vowels: a list it moves along)."""
    F = {"a": (780, 1250, 2600), "o": (480, 850, 2500), "u": (330, 760, 2300), "e": (500, 1800, 2550), "i": (300, 2200, 2950), "m": (250, 1000, 2200), "h": (650, 1400, 2700)}
    t = ar(d); n = len(t); u = t / d; f = f0 + (f1 - f0) * u + vib * np.sin(2 * math.pi * 5.5 * t); ph = 2 * math.pi * np.cumsum(f) / SR
    k = np.linspace(0, len(vowels) - 1, n) if len(vowels) > 1 else np.zeros(n); a = np.floor(k).astype(int); b = np.minimum(a + 1, len(vowels) - 1); w = k - a
    out = np.zeros(n); V = np.array([F[v] for v in vowels], float); C = V[a] * (1 - w)[:, None] + V[b] * w[:, None]; s = 1.0 if f0 < 220 else 1.22
    for h in range(1, int(5000 / min(f0, f1))):
        fh = f * h; amp = sum(g / (1 + ((fh - C[:, i] * s) / bw) ** 2) for i, (g, bw) in enumerate(((1.0, 90), (0.55, 120), (0.22, 180)))) * h ** -0.35; out += amp * np.sin(h * ph)
    return (out / (np.abs(out).max() + 1e-9) + breath * noise(d, 800, 5000)) * env(n, 0.025, 0.05)


def babble(d, f, rate=5.4, seed=0):
    """Talk without words."""
    q = np.random.default_rng(seed); out = np.zeros(int(d * SR)); t = 0.0
    while t < d - 0.12:
        l = q.uniform(0.75, 1.15) / rate
        if q.random() > 0.13:
            p = f * q.uniform(0.86, 1.22); x = voice(min(l * 1.05, d - t), p, p * q.uniform(0.85, 1.1), list(q.choice(list("aoeiuma"), 2)))[: len(out) - int(t * SR)]; out[int(t * SR):int(t * SR) + len(x)] += x * q.uniform(0.7, 1)
        t += l
    return out


def breath(d, inn):
    x = noise(d, 500 if not inn else 1100, 2600 if not inn else 4600) ; return x * np.sin(math.pi * ar(d)[:len(x)] / d) ** 1.4


def chirps(d, n, seed):
    q = np.random.default_rng(seed); out = np.zeros(int(d * SR))
    for _ in range(n):
        t0 = q.uniform(0, max(0.05, d - 0.6)); f = q.uniform(2600, 4600); g = q.uniform(0.3, 1)
        for k in range(q.integers(2, 6)):
            l = q.uniform(0.05, 0.11); t = ar(l); x = np.sin(2 * math.pi * (f * t + q.uniform(-1, 1) * f * 2.2 * t * t)) * np.sin(math.pi * t / l) ** 2; i = int((t0 + k * 0.12) * SR); x = x[: max(0, len(out) - i)]; out[i:i + len(x)] += g * x
    return out


def step(kind):
    if kind == "wood":
        d = 0.2; t = ar(d); return hit(d, 120, 1400, 0.030) * 0.5 + np.sin(2 * math.pi * 105 * t) * np.exp(-t / 0.035) * 0.9
    return hit(0.14, 250, 3600, 0.028, -2) * 0.7 + hit(0.14, 70, 260, 0.03) * 0.5        # pavement


def splash(d=0.7):
    x = noise(d, 500, 6500, -3) * np.clip(ar(d) / 0.04, 0, 1) * np.exp(-ar(d) / (d * 0.28))
    for _ in range(14):
        t0 = R.uniform(0.05, d * 0.7); l = 0.05; t = ar(l); f = R.uniform(500, 1500); b = np.sin(2 * math.pi * (f * t + 6000 * t * t)) * np.sin(math.pi * t / l) * 0.7; i = int(t0 * SR); x[i:i + len(b)] += b[: len(x) - i]
    return x


def mix(T):
    N = int(T["DUR"] * SR); M = np.zeros((N, 2))

    def put(t, x, g=1.0, pan=0.0, room=0.0, end=None):
        """pan: -1..1, a number or (from, to). end: cut hard there (the picture's cut)."""
        if room:
            ir = R.standard_normal(int(room * SR)) * np.exp(-ar(room) / (room / 5)); ir /= np.sqrt((ir ** 2).sum()); n = len(x) + len(ir); x = np.concatenate([x, np.zeros(len(ir))]) + 0.35 * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
        i = int(t * SR); j = min(N, i + len(x), int(end * SR) if end else N)
        if j <= i or i < 0:
            return
        x = x[: j - i].copy(); f = min(len(x), 220); x[-f:] *= np.linspace(1, 0, f); p = np.linspace(*pan, len(x)) if isinstance(pan, tuple) else pan
        M[i:j, 0] += g * x * np.sqrt((1 - p) / 2) * 1.41; M[i:j, 1] += g * x * np.sqrt((1 + p) / 2) * 1.41

    def bed(a, b, x, g, w=0.5):                                      # a stereo background from cut to cut
        for p in (-w, w):
            q = x(); put(a, q * env(len(q), 0.03, 0.03), g, p, end=b)
    slow = lambda d, r, k: 1 + k * np.interp(ar(d), np.arange(0, d + 1, 1 / r), R.uniform(-1, 1, len(np.arange(0, d + 1, 1 / r))))
    D = lambda a, b: int((b - a) * SR) / SR
    K, MI, DO, CL, SW, RI, GL, GA, END = (T[k] for k in ("KIDS", "MIR", "DOOR", "CLIMB", "SWEAT", "RIVER", "GLIDE", "GATE", "DUR"))

    # now: the room, dad's story, two amazed kids
    d = D(0, MI); bed(0, MI, lambda: noise(d, 80, 700, -4), 0.006); put(0.05, babble(MI - 0.25, 112, 5.6, 3), 0.17, 0.05, 0.25, MI)
    put(1.42, voice(0.5, 330, 420, ["u", "o"]), 0.07, 0.35, 0.2); put(K + 0.55, voice(0.75, 360, 470, ["o", "u"], vib=6), 0.13, 0.3, 0.2, MI); put(K + 0.95, voice(0.55, 430, 560, ["u", "a"], vib=6), 0.12, -0.3, 0.2, MI)

    # the mirror: cloth, a button, birds behind the window
    d = D(MI, DO); bed(MI, DO, lambda: noise(d, 80, 600, -4), 0.005); put(MI, chirps(d, 6, 4), 0.030, -0.6, 0.2, DO)
    for i, t in enumerate((0.05, 0.35, 0.62, 0.92, 1.22, 1.52, 1.80)):
        l = 0.22; put(MI + t, noise(l, 900, 6000, -3) * np.sin(math.pi * ar(l) / l) ** 2 * (1 + 0.5 * np.sin(2 * math.pi * 31 * ar(l))), 0.030 + 0.008 * (i % 2), 0.15, 0.15, DO)
    put(MI + 2.03, hit(0.09, 1800, 7000, 0.010) + 0.6 * np.sin(2 * math.pi * 2100 * ar(0.09)) * np.exp(-ar(0.09) / 0.012), 0.16, 0.1, 0.15, DO); put(MI + 2.30, voice(0.42, 165, 130, ["m", "m"]), 0.12, 0.0, 0.15, DO)

    # the hall: steps, the latch, a long creak, and the light
    d = D(DO, CL); bed(DO, CL, lambda: noise(d, 60, 400, -4), 0.006)
    for t in (0.12, 0.52, 0.90):
        put(DO + t, step("wood"), 0.26, 0.0, 0.4, CL)
    O = T["OPEN"]; put(O - 0.12, hit(0.08, 900, 5000, 0.012), 0.16, 0.0, 0.3, CL); put(O - 0.03, hit(0.16, 90, 900, 0.03), 0.22, 0.0, 0.3, CL)
    l = 1.15; t = ar(l); f = 210 + 240 * np.sin(math.pi * t / l) + 40 * np.sin(2 * math.pi * 3.1 * t); ph = np.cumsum(f) / SR; cr = ((ph % 1) < 0.12).astype(float); cr = np.convolve(cr - cr.mean(), hit(0.02, 700, 3200, 0.004), "same"); put(O, cr / np.abs(cr).max() * env(len(cr), 0.08, 0.3), 0.10, -0.2, 0.4, CL)
    l = CL - O - 0.15; t = ar(l); sw = np.clip(t / l, 0, 1) ** 1.6; pad = sum(np.sin(2 * math.pi * f * t + p) * g for f, p, g in ((523.3, 0, .5), (659.3, 1, .4), (784, 2, .4), (1046.5, 3, .3), (1568, 4, .15), (2093, 5, .1)))
    put(O + 0.15, pad * sw, 0.085, -0.3, 0.6, CL); put(O + 0.15, pad * sw * (1 + 0.3 * np.sin(2 * math.pi * 4 * t)), 0.07, 0.3, 0.6, CL); put(O + 0.15, noise(l, 1200, 9000, -3)[:len(sw)] * sw, 0.07, 0, end=CL); put(O + 0.4, chirps(l - 0.3, 9, 9), 0.05, 0.2, 0.3, CL)
    for t in (0.98, 1.42, 1.80):
        put(O + t, step("wood"), 0.22, 0.0, 0.3, CL)

    # the wall: wind, scuffs, pebbles, grunts
    d = D(CL, SW); bed(CL, SW, lambda: noise(d, 180, 900, -5) * slow(d, 1.6, 0.5), 0.058, 0.7); bed(CL, SW, lambda: noise(d, 900, 2200, -4) * slow(d, 2.2, 0.8), 0.020, 0.7)
    for k in range(6):
        t = CL + 0.11 + T["STEP"] * k
        if t > SW - 0.1:
            break
        put(t, hit(0.22, 700, 5200, 0.05, -2), 0.13, 0.2 if k % 2 else -0.2, 0.25, SW); put(t, hit(0.12, 100, 420, 0.03), 0.20, end=SW); put(t + 0.12, voice(0.22, 175 + 12 * (k % 3), 140, ["h", "u"], 0.12), 0.11 if k % 2 else 0.15, 0.0, 0.2, SW)
        for q in range(4):
            put(t + 0.12 + R.uniform(0, 0.35), hit(0.05, 1500, 6500, 0.006), R.uniform(0.04, 0.10), R.uniform(-.5, .5), 0.3, SW)

    # the ledge: he pants, they chat
    d = D(SW, RI); bed(SW, RI, lambda: noise(d, 200, 1100, -5) * slow(d, 1, 0.4), 0.018); put(SW, chirps(d, 9, 21), 0.035, 0.5, 0.2, RI); t = 0.05
    for k in range(5):
        put(SW + 0.70 * k, breath(0.30, True), 0.075, 0, 0.1, RI); put(SW + 0.70 * k + 0.33, breath(0.34, False), 0.13, 0, 0.1, RI); put(SW + 0.70 * k + 0.35, voice(0.24, 150, 115, ["h", "o"], 0.2), 0.05, 0, 0.1, RI)
    for i, (f, p) in enumerate(((235, 0.6), (330, 0.4), (215, 0.7), (350, 0.5))):
        put(SW + 0.02, babble(d - 0.05, f, 4.6 + 0.3 * i, 30 + i), 0.017, p, 0.35, RI)
    put(SW + 0.62, noise(0.5, 1500, 6000, -3) * np.sin(math.pi * ar(0.5) / 0.5) ** 2, 0.035, -0.1, end=RI)
    for t in (0.35, 0.95, 1.55, 2.10):
        x = ar(0.09); put(SW + t, np.sin(2 * math.pi * (900 * x + 7000 * x * x)) * np.sin(math.pi * x / 0.09), 0.06, 0.2, 0.15, RI)

    # the raft: rushing water, the oar, something low and close
    d = D(RI, GL); bed(RI, GL, lambda: noise(d, 250, 3200, -4) * slow(d, 5, 0.25), 0.050, 0.8); bed(RI, GL, lambda: noise(d, 70, 260, -2) * slow(d, 3, 0.4), 0.026, 0.6)
    for k in range(4):
        put(RI + 0.18 + 1.05 * k, splash(0.75), 0.14, -0.4, 0.1, GL); put(RI + 0.10 + 1.05 * k, voice(0.26, 105, 88, ["h", "o"], 0.15), 0.08, -0.4, 0.1, GL)
    t, g = RI + 0.55, 0.15
    while t < GL - 0.1:
        x = ar(0.26); put(t, (np.sin(2 * math.pi * 65.4 * x) + 0.6 * np.sin(2 * math.pi * 130.8 * x) + 0.35 * np.sin(2 * math.pi * 196.2 * x) + 0.2 * np.sin(2 * math.pi * 261.6 * x)) * env(len(x), 0.012, 0.16), g, 0, 0.3, GL); t += max(0.20, 0.52 - 0.11 * (t - RI - 0.55)); g = min(0.26, g + 0.012)
    put(RI + 0.85, voice(0.5, 210, 320, ["u", "a"], 0.05, 12), 0.12, 0.2, 0.15, GL)
    for i, f in enumerate((235, 330, 215)):
        put(RI + 0.02, babble(d - 0.05, f, 4.7, 50 + i), 0.010, 0.4, 0.4, GL)

    # gliding: the wind roars, he whoops
    d = D(GL, GA); bed(GL, GA, lambda: noise(d, 300, 1500, -4) * slow(d, 1.4, 0.45), 0.058, 0.8); bed(GL, GA, lambda: noise(d, 1500, 6000, -4) * slow(d, 2.4, 0.6), 0.024, 0.8)
    put(GL + 0.40, voice(0.35, 190, 230, ["u", "a"], 0.05), 0.15, 0, 0.5, GA); put(GL + 0.76, voice(1.0, 330, 250, ["o", "u", "u"], 0.05, 9), 0.17, 0, 0.7, GA)
    for t0 in (0.3, 1.0, 1.55, 2.2):                                  # the cloth flaps
        l = 0.30; put(GL + t0, noise(l, 120, 1100, -3) * np.sin(math.pi * ar(l) / l) * (0.5 + 0.5 * np.sign(np.sin(2 * math.pi * 17 * ar(l)))), 0.06, 0.1, end=GA)

    # the gate: chimes, birds, a chatty group passing, then him
    d = D(GA, END); bed(GA, END, lambda: noise(d, 150, 1200, -5) * slow(d, 0.7, 0.3), 0.014); put(GA, chirps(d, 20, 77), 0.030, -0.4, 0.2)
    for i, f in enumerate((659.3, 523.3, 587.3, 392.0)):
        x = ar(1.6); put(GA + 0.12 + 0.46 * i, sum(np.sin(2 * math.pi * f * h * x) * a * np.exp(-x / q) for h, a, q in ((1, 1, .55), (2, .5, .35), (3.01, .28, .2), (4.2, .12, .1))) * env(len(x), 0.004, 0.2), 0.10, 0.0, 0.8)
    l = 3.7; near = np.interp(ar(l), [0, 0.8, 1.8, 2.8, 3.7], [0.3, 0.6, 1.0, 0.8, 0.25])
    for i, f in enumerate((235, 330, 215, 350)):
        put(GA + 0.3, babble(l, f, 4.6 + 0.3 * i, 80 + i)[:len(near)] * near, 0.062, (0.8, 0.1 * i), 0.15)
    for k in range(17):
        put(GA + 0.7 + 0.19 * k, step("road"), 0.05 * float(np.interp(0.19 * k, [0, 1, 2.2, 3.2], [0.4, 1, 0.9, 0.3])), 0.4 - 0.03 * k)
    s = T["STOP"]
    for k in range(11):
        put(s - 0.36 - 0.17 * k, step("road"), 0.34 * 0.80 ** k, -0.1 - 0.08 * k, 0.1)
    l = 0.36; put(s - 0.30, noise(l, 700, 5200, -3) * env(int(l * SR), 0.02, 0.22), 0.20, -0.1, 0.1); put(s + 0.08, step("road"), 0.24)
    p = 1 / 2.1; t = s + 0.22; k = 0
    while t < END - 0.05:
        g = 1.0 if k < 9 else 0.85; put(t, breath(p * 0.46, True), 0.09 * g, 0, 0.08); put(t + p * 0.48, breath(p * 0.5, False), 0.17 * g, 0, 0.08); put(t + p * 0.49, voice(p * 0.42, 168, 122, ["h", "a"], 0.25), 0.085 * g, 0, 0.08); t += p; k += 1
    for i in range(3):
        x = ar(0.09); put(s + 0.55 + 0.66 * i, np.sin(2 * math.pi * (900 * x + 7000 * x * x)) * np.sin(math.pi * x / 0.09), 0.05, 0.2 - 0.3 * i, 0.1)

    M = np.tanh(M * 1.6) / 1.6; M *= 0.84 / np.abs(M).max(); f = int(0.05 * SR); M[-f:] *= np.linspace(1, 0, f)[:, None]
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True); sf.write(os.path.join(HERE, "build", "voice.wav"), M, SR); return M

