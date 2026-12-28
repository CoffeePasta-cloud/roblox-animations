"""Damped camera moves for a build script, through three.js' real OrbitControls (tools/orbit_camera.mjs).

    want = lambda t: ([px, py, pz], [tx, ty, tz], fov)          # where the drag wants the camera at time t (any function: an orbit, a ride, camera keys)
    keys = damped([(t0, t1, want, True), ...], damping=0.06)     # one list of "camKeys" per shot; True: the move is already going when the shot starts (False: it starts from rest)
"""
import json
import math
import os
import subprocess

import numpy as np

from animator import EASE

HERE = os.path.dirname(os.path.abspath(__file__))


def keyed(keys):
    """camKeys (t, pos, target, fov, ease into the key) as a function of time."""
    def f(t):
        if t <= keys[0]["t"]:
            k = keys[0]; return k["pos"], k["target"], k["fov"]
        for a, b in zip(keys, keys[1:]):
            if t < b["t"]:
                u = EASE[b.get("ease", "quad")]((t - a["t"]) / (b["t"] - a["t"])); m = lambda p, q: [x + (y - x) * u for x, y in zip(p, q)]
                return m(a["pos"], b["pos"]), m(a["target"], b["target"]), a["fov"] + (b["fov"] - a["fov"]) * u
        k = keys[-1]; return k["pos"], k["target"], k["fov"]
    return f


def orbit(center, keys):
    """center(t) -> [x, y, z] or a point; keys: (t, angle, height, radius, fov) with angle 0 = seen from -z, + = the camera goes towards +x (radians, may run on past 2 pi). Smooth through all keys."""
    from scipy.interpolate import PchipInterpolator
    T = [k[0] for k in keys]; F = [PchipInterpolator(T, [k[i] for k in keys]) for i in range(1, 5)]; s0 = [float(f.derivative()(T[0])) for f in F]; s1 = [float(f.derivative()(T[-1])) for f in F]

    def g(t):
        u = min(max(t, T[0]), T[-1]); a, h, r, fov = [float(f(u)) + (d0 * (t - T[0]) if t < T[0] else d1 * (t - T[-1]) if t > T[-1] else 0.0) for f, d0, d1 in zip(F, s0, s1)]
        c = center(t) if callable(center) else center; return [c[0] + r * math.sin(a), h, c[2] - r * math.cos(a)], [float(v) for v in c], fov
    return g


def damped(shots, damping=0.06, fps=60, lead=None):
    pre = 60; lead = (0.7 / damping / fps) if lead is None else lead; job = []
    for t0, t1, want, going in shots:
        n0, n1 = math.floor(t0 * fps), math.ceil(t1 * fps) + 1; fr = []
        for i in range(n0 - pre, n1 + 1):
            t = i / fps + lead; p, q, fov = want(t if going else max(t0, t)); fr.append([round(float(v), 6) for v in (*p, *q, fov)])
        job.append({"damping": damping, "fps": fps, "pre": pre, "frames": fr})
    r = subprocess.run(["node", os.path.join(HERE, "orbit_camera.mjs")], input=json.dumps(job), capture_output=True, text=True, check=True); res = json.loads(r.stdout)
    return [[{"t": round((math.floor(s[0] * fps) + i) / fps, 5), "pos": f[:3], "target": f[3:6], "fov": round(f[6], 3), "ease": "linear"} for i, f in enumerate(fr)] for s, fr in zip(shots, res)]
