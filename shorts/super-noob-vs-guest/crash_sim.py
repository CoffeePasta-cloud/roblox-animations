"""Physics of the kick (pybullet): the lorry is thrown off the road, its torn parts fly, it goes through the front of the cafe, and the giant cup falls off the roof.
run() -> dict saved in build/crash.json: {"truck": bake, "parts": {name: bake}, "cafe": {file: bake}, "cup": bake, "events": {...}}; a bake is {"t0", "fps", "v"} in scene time.
Everything is in world studs (street axes, see sets/city/street.py). .venv/bin/python shorts/super-noob-vs-guest/crash_sim.py"""
import json
import math
import os
import sys

import numpy as np
import pybullet as pb
from scipy.spatial.transform import Rotation as R

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT); os.chdir(ROOT)
from sets.city.street import CAFE, PV  # noqa

FPS, SUB = 60, 6
T_HIT = 20.0                       # scene time of the kick
V0 = 46.0                          # lorry speed along +x
XH, ZT = -11.0, 5.5                # lorry's middle at the kick; its lane
COM = np.array([0, 4.3, -.6])
VEL, SPIN = (-11.0, 13.5, -38.0), (-.30, 2.95, .55)
G = 35.0
T_CUP = T_HIT + 3.05               # the big cup starts to fall
T_END = T_HIT + 11.0
# parts torn off: velocity, spin (world), box half size from truck.json
TORN = {"wing": ((-3, 21, -24), (4, 3, -7)), "lamp": ((-4, 24, -19), (6, -5, 8)), "hood": ((-5, 31, -16), (-2, 1.5, 7)), "grille": ((-4, 19, -27), (5, 7, 2)),
        "bumper": ((-9, 10, -31), (1.5, 5, 3)), "mirror": ((-9, 25, -9), (8, 5, -6)), "door": ((-14, 19, -13), (2, -6, 4)), "wheel": ((-5, 15, -20), (-16, 2, 0))}
WHEEL_AT = np.array([-2.9, 1.38, 7.3])


def run():
    rng = np.random.default_rng(4)
    pb.connect(pb.DIRECT); pb.setGravity(0, -G, 0); dt = 1 / (FPS * SUB); pb.setTimeStep(dt); pb.setPhysicsEngineParameter(numSolverIterations=60)

    def static(x0, x1, y0, y1, z0, z1, fr=.7, at=(0, 0, 0)):
        c = [(x0 + x1) / 2 + at[0], (y0 + y1) / 2 + at[1], (z0 + z1) / 2 + at[2]]
        b = pb.createMultiBody(0, pb.createCollisionShape(pb.GEOM_BOX, halfExtents=[(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2]), -1, c); pb.changeDynamics(b, -1, lateralFriction=fr, restitution=.05); return b

    static(-200, 200, -5, 0, -11, 11); static(-200, 200, -5, PV, -80, -11); static(-200, 200, -5, PV, 11, 60)
    C = CAFE
    static(-13.2, 13.2, -1, .08, -21.2, -.1, at=C)                                             # cafe floor, sides, back, upper floor, roof, standing ends of the front
    for s in (-1, 1):
        static(*sorted((s * 14, s * 13.2)), 0, 20, -22, -.8, at=C); static(*sorted((s * 14, s * 12.65)), 0, 20, -.8, .2, at=C); static(*sorted((s * 14, s * 13.3)), 20, 21.85, -22, .2, at=C)
    static(-14, 14, 0, 20, -22, -21.2, at=C); floor2 = static(-13.4, 13.4, 9.6, 10.35, -21.3, -10.0, at=C); static(-13.5, 13.5, 19.4, 20.1, -21.5, -.5, at=C); static(-14, 14, 18.65, 21.85, -.8, .3, at=C)
    static(-9.5, 4.5, 0, 3.25, -16.6, -14.8, at=C)                                             # counter
    for h, c in (((3.35, .17, 3.35), (0, 22.75, -3.6)),):
        cupstand = pb.createMultiBody(0, pb.createCollisionShape(pb.GEOM_BOX, halfExtents=h), -1, [a + b for a, b in zip(c, C)])

    # the lorry
    boxes = [((3.7, 3.95, 6.35), (0, 5.9, -3.7)), ((3.2, 3.0, 2.0), (0, 5.3, 4.9)), ((2.3, 1.45, 1.4), (0, 3.1, 8.2)), ((1.9, .6, 9.4), (0, 1.9, -.4)), ((3.4, 1.3, 1.35), (0, 1.35, -6.3))]
    sh = pb.createCollisionShapeArray([pb.GEOM_BOX] * 5, halfExtents=[b[0] for b in boxes], collisionFramePositions=[list(np.subtract(b[1], COM)) for b in boxes])
    q0 = R.from_euler("y", 90, degrees=True)
    truck = pb.createMultiBody(90, sh, -1, list(np.array([XH, 0, ZT]) + q0.apply(COM)), q0.as_quat().tolist())
    pb.changeDynamics(truck, -1, lateralFriction=.55, restitution=.05, linearDamping=0, angularDamping=.05)

    # loose pieces of the cafe
    L = json.load(open("sets/city/cafe.json")); P = []
    for p in L:
        c = [a + b for a, b in zip(p["c"], C)]; k = p["k"]; f = .96
        if "hull" in p:
            H = np.array(p["hull"]); H = H * (.97 if k == "wall" else 1)
            s = pb.createCollisionShape(pb.GEOM_MESH, vertices=H.tolist())
        elif k == "umbrella":
            s = pb.createCollisionShapeArray([pb.GEOM_BOX] * 3, halfExtents=[[.12, 3.5, .12], [.8, .15, .8], [1.9, .7, 1.9]], collisionFramePositions=[[0, 0, 0], [0, -3.5, 0], [0, 2.4, 0]])
        elif k in ("table", "outtable"):
            s = pb.createCollisionShapeArray([pb.GEOM_BOX] * 2, halfExtents=[[.95, .1, .95], [.5, 1.05, .5]], collisionFramePositions=[[0, .87, 0], [0, -.3, 0]])
        else:
            s = pb.createCollisionShape(pb.GEOM_BOX, halfExtents=[max(.06, v * f) for v in p["h"]])
        m = {"wall": .55, "upwin": 1}.get(k, 1) * p["m"]
        b = pb.createMultiBody(max(.25, m * (.5 if k != "bigcup" else 1)), s, -1, c)
        pb.changeDynamics(b, -1, lateralFriction=.75, restitution=.06, rollingFriction=.02, spinningFriction=.02, linearDamping=.06, angularDamping=.25)
        P.append(dict(p, b=b, c=c, held=True, rows=[], t=None, due=None))
    front = {"wall", "frame", "sill", "glass", "awning", "door", "card", "fan", "sign", "letter", "cup", "lamp", "upwin"}
    W = [p for p in P if p["k"] in front]
    for p in P:                                                                                # nothing of the front pushes its neighbours while it stands
        pb.setCollisionFilterPair(p["b"], floor2, -1, -1, 0) if p["k"] in front else None
    FL = [p for p in P if p['k'] in ('floor', 'pendant')]
    for p in FL:
        pb.setCollisionFilterPair(p['b'], floor2, -1, -1, 0)
        for q in P:
            if q is not p and (q['k'] in front or q['k'] in ('floor', 'pendant')): pb.setCollisionFilterPair(p['b'], q['b'], -1, -1, 0)
        if p['k'] == 'floor': p['on'] = [q for q in P if q['k'] == 'wall' and abs(q['c'][0] - p['c'][0]) < 2.4 and 7.5 < q['c'][1] - C[1] < 11.5]
        else: p['on'] = [q for q in P if q['k'] == 'floor' and abs(q['c'][0] - p['c'][0]) < 1.5]
    for i, p in enumerate(W):
        for q in W[i + 1:]:
            if {p["k"], q["k"]} != {"wall"}:
                pb.setCollisionFilterPair(p["b"], q["b"], -1, -1, 0)
    wall = [p for p in P if p["k"] == "wall"]
    lo = lambda p: np.subtract(p["c"], p["h"]); hi = lambda p: np.add(p["c"], p["h"])
    touch = lambda p, q, g=.1: bool(np.all(lo(p)[:2] - g < hi(q)[:2]) and np.all(lo(q)[:2] - g < hi(p)[:2]))
    for p in wall:
        p["nb"] = [q for q in wall if q is not p and touch(p, q, .05)]
        p["anchor"] = hi(p)[1] > C[1] + 18.2 or abs(p["c"][0] - C[0]) + p["h"][0] > 12.3
    for p in W:                                                                                # what hangs on which stones
        if p["k"] != "wall":
            p["on"] = [q for q in wall if touch(p, q, .15)] or [min(wall, key=lambda q: math.dist(q["c"], p["c"]))]

    def let_go(p, t, v=None, w=None):
        if p["held"]:
            p["held"] = False; p["t"] = t
            v = v if v is not None else rng.uniform(-1, 1, 3) * [1.5, .5, 1.5]
            pb.resetBaseVelocity(p["b"], list(map(float, v)), list(map(float, w if w is not None else rng.uniform(-1.2, 1.2, 3))))

    parts, T, ev = {}, [], {"glass": [], "wall": [], "contact": None, "cup": None}
    TJ = json.load(open("sets/city/truck.json"))
    def truck_pose(t):
        if t <= T_HIT:
            return np.array([XH + V0 * (t - T_HIT), 0, ZT]), q0
        p, q = pb.getBasePositionAndOrientation(truck); q = R.from_quat(q); return np.array(p) - q.apply(COM), q
    n = int(round((T_END - T_HIT) * FPS)) + 1
    pb.resetBaseVelocity(truck, VEL, SPIN)
    for name, (v, w) in TORN.items():
        c = WHEEL_AT if name == "wheel" else np.array(TJ[name]["c"]); h = [max(.1, x) for x in TJ[name]["h"]]
        s = pb.createCollisionShape(pb.GEOM_CYLINDER, radius=1.38, height=.95, collisionFrameOrientation=R.from_euler("y", 90, degrees=True).as_quat().tolist()) if name == "wheel" else pb.createCollisionShape(pb.GEOM_BOX, halfExtents=h)
        b = pb.createMultiBody(1.5, s, -1, list(np.array([XH, 0, ZT]) + q0.apply(c)), q0.as_quat().tolist())
        pb.changeDynamics(b, -1, lateralFriction=.6, restitution=.25, angularDamping=.2, rollingFriction=.01)
        pb.setCollisionFilterPair(b, truck, -1, -1, 0); pb.resetBaseVelocity(b, v, w); parts[name] = dict(b=b, rows=[])
    zero = [0, 0, 0]; ident = [0, 0, 0, 1]
    for f in range(n):
        t = T_HIT + f / FPS
        x, q = truck_pose(t + 1e-9); T.append([*x, *q.as_quat()])
        for p in parts.values():
            a, b = pb.getBasePositionAndOrientation(p["b"]); p["rows"].append([*a, *b])
        for p in P:
            a, b = pb.getBasePositionAndOrientation(p["b"]); p["rows"].append([*a, *b])
        if f == n - 1:
            break
        for s in range(SUB):
            ts = t + s * dt
            for p in P:
                if p["held"]:
                    pb.resetBasePositionAndOrientation(p["b"], p["c"], ident); pb.resetBaseVelocity(p["b"], zero, zero)
            pb.stepSimulation()
            by = {p["b"]: p for p in P}
            tv = np.array(pb.getBaseVelocity(truck)[0]); tp = np.array(pb.getBasePositionAndOrientation(truck)[0])
            near = [p for p in P if p["held"] and p["k"] != "bigcup" and math.dist(p["c"], tp) < 17]
            for p in near:                                                                      # let go just before it is touched, so the lorry keeps its speed
                if np.linalg.norm(tv) > 3 and pb.getClosestPoints(truck, p["b"], .45):
                    if ev["contact"] is None and p["k"] in front: ev["contact"] = ts
                    d = np.subtract(p["c"], tp); d[2] = 0; d /= np.linalg.norm(d) + 1e-6
                    let_go(p, ts, tv * rng.uniform(.45, .95) + d * rng.uniform(4, 13) + [0, rng.uniform(0, 7), 0], rng.uniform(-9, 9, 3))
            for p in P:                                                                         # anything loose that is hit hard by something loose
                if p["held"] and p["k"] not in ("bigcup", "wall"):
                    if "on" in p:
                        if sum(not q["held"] for q in p["on"]) >= max(1, len(p["on"]) * (.45 if p["k"] in ("upwin", "sign") else .8 if p["k"] == "floor" else .3)) and p["due"] is None:
                            p["due"] = ts + rng.uniform(.02, .12)
                    elif any(c[1 if c[2] == p["b"] else 2] in by and not by[c[1 if c[2] == p["b"] else 2]]["held"] for c in pb.getContactPoints(p["b"])):
                        let_go(p, ts)
                if p["held"] and p["due"] is not None and ts >= p["due"]:
                    let_go(p, ts, [rng.uniform(-3, 3), rng.uniform(-1, 2), rng.uniform(1, 7)], rng.uniform(-3, 3, 3))
            if s == 0:                                                                          # stones without a way to a standing part fall
                ok, st = set(), [p for p in wall if p["held"] and p["anchor"]]
                ok.update(id(p) for p in st)
                while st:
                    for q in st.pop()["nb"]:
                        if q["held"] and id(q) not in ok:
                            ok.add(id(q)); st.append(q)
                for p in wall:
                    if p["held"] and p["due"] is None:
                        free = sum(not q["held"] for q in p["nb"]); below = [q for q in p["nb"] if q["c"][1] < p["c"][1] - .6]
                        if id(p) not in ok: p["due"] = ts + rng.uniform(.05, .3)
                        elif below and all(not q["held"] for q in below) and p["c"][1] - C[1] < 14.5 and abs(p["c"][0] - tp[0]) < 8: p["due"] = ts + rng.uniform(.06, .5)
                if tp[2] < C[2] + .5:                                                            # everything inside the shop holds it back
                    pb.changeDynamics(truck, -1, linearDamping=.55, angularDamping=.8)
                if ts < T_HIT + .05: pb.resetBaseVelocity(truck, VEL, SPIN)
            cup = next(p for p in P if p["k"] == "bigcup")
            if ts >= T_CUP and cup["held"]:
                let_go(cup, ts, [1.0, 7.5, 9.5], [2.3, .2, -.5]); ev["cup"] = ts; pb.setCollisionFilterPair(cup["b"], cupstand, -1, -1, 0)
            if ev.get("cup") and not ev.get("bonk"):
                if len(pb.getContactPoints(cup["b"])): ev["bonk"] = ts
    rd = lambda rows: [round(float(v), 3 if i % 7 < 3 else 4) for i, v in enumerate(x for r in rows for x in r)]

    def bake(rows, t0):
        k = len(rows)                                                                           # cut the tail where it lies still
        while k > 2 and np.abs(np.subtract(rows[k - 2], rows[-1])).max() < .004: k -= 1
        return {"t0": round(t0, 5), "fps": FPS, "v": rd(rows[:k])}
    pre = [[XH + V0 * (k / FPS - 9), 0, ZT, *q0.as_quat()] for k in range(0, 9 * FPS)]
    out = {"truck": bake(pre + T, T_HIT - 9), "parts": {}, "cafe": {}, "events": ev}
    for name, p in parts.items():
        c = WHEEL_AT if name == "wheel" else np.array(TJ[name]["c"])
        out["parts"][name] = bake([[*(np.array(r[:3]) + q0.apply(c)), *r[3:]] for r in pre] + p["rows"], T_HIT - 9)
    for p in P:
        if p["t"] is None: continue
        i = max(0, int((p["t"] - T_HIT) * FPS)); b = bake(p["rows"][i:], T_HIT + i / FPS)
        if p["k"] == "glass":
            ev["glass"].append([round(p["t"], 4), *[round(v, 2) for v in p["c"]], *p["h"]]); b["gone"] = round(p["t"], 4)
        elif p["k"] in ("wall", "upwin", "sign"):
            ev["wall"].append([round(p["t"], 4), *[round(v, 2) for v in p["c"]], p["k"]])
        out["cafe"][p["f"]] = b
    # the truck where it stopped, and when each stone first reaches the ground
    ev["rest"] = [round(float(v), 3) for v in T[-1]]
    json.dump(out, open(os.path.join(HERE, "build", "crash.json"), "w"), separators=(",", ":"))
    from collections import Counter
    print("contact", ev["contact"], "bonk", ev.get("bonk"), "rest", ev["rest"], "| let go:", dict(Counter(p["k"] for p in P if p["t"] is not None)), "| held:", dict(Counter(p["k"] for p in P if p["t"] is None)))
    for k in (0, 6, 12, 18, 24, 30, 36, 45, 60, 90, 120, 180, n - 1):
        x = T[k]; e = R.from_quat(x[3:]); print(f"  +{k / FPS:.2f}s pos {x[0]:.1f} {x[1]:.1f} {x[2]:.1f}  nose {e.apply([0, 0, 1]).round(2)} up {e.apply([0, 1, 0]).round(2)}")
    for name, p in parts.items(): print("  ", name, [round(v, 1) for v in p["rows"][-1][:3]], end="")
    print()
    return out


if __name__ == "__main__":
    run()
