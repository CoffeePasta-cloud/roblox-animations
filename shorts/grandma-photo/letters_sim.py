"""Rigid-body simulation (pybullet) of the love letters bursting out of the locker.
simulate(...) -> list of {"model", "t0", "v": [x, y, z, qx, qy, qz, qw per 60 fps frame]}. Needs: pip install pybullet."""
import math

import numpy as np
import pybullet as pb

FPS, SUB = 60, 8
HX, HY, HZ = 0.575, 0.03, 0.39


def simulate(locker, girl, t_open, t_end, door_angle, n_burst=66, n_flow=140, flow=1.95, seed=5):
    """locker: anchors from sets.school_hallway; girl: [x, z] where she stands (facing the locker, +x); door_angle(t) -> rotY of the door."""
    rng = np.random.default_rng(seed)
    pb.connect(pb.DIRECT); pb.setGravity(0, -25, 0); dt = 1 / (FPS * SUB); pb.setTimeStep(dt); pb.setPhysicsEngineParameter(numSolverIterations=40)

    def static(h, c, q=(0, 0, 0, 1), fr=0.6):
        b = pb.createMultiBody(0, pb.createCollisionShape(pb.GEOM_BOX, halfExtents=h), -1, c, q); pb.changeDynamics(b, -1, lateralFriction=fr, restitution=0.05); return b

    xf, zc, z0, z1, y0, y1, xb = (locker[k] for k in ("x", "zc", "z0", "z1", "y0", "y1", "back"))
    static([40, 1, 40], [xf - 5, -1, zc])                                                      # floor
    static([1, 6, 1.0 + 20], [xb + 0.95, 6, zc])                                              # locker back / wall
    static([(xb - xf) / 2, y0 / 2 + 0.06, 1], [(xb + xf) / 2, y0 / 2, zc])                       # plinth
    static([(xb - xf) / 2, 0.6, 1], [(xb + xf) / 2, y1 + 0.5, zc])                                # top
    for zz, s in ((z0, -1), (z1, 1)):                                                          # neighbours on both sides
        static([(xb - xf) / 2, 6, 10], [(xb + xf) / 2, 6, zz + s * 9.95])
    door_h = [0.06, (y1 - y0) / 2, (z1 - z0) / 2 - 0.05]
    door = pb.createMultiBody(0, pb.createCollisionShape(pb.GEOM_BOX, halfExtents=door_h), -1, [0, -50, 0])
    gx, gz = girl                                                                              # her body: legs + torso, arms, head
    static([0.5, 2.0, 1.0], [gx, 2.0, gz], fr=0.4); static([0.55, 0.62, 0.62], [gx, 4.62, gz], fr=0.4)
    for s in (-1, 1):
        static([1.0, 0.5, 0.5], [gx + 0.55, 3.6, gz + s * 1.5], fr=0.4)
    shape = pb.createCollisionShape(pb.GEOM_BOX, halfExtents=[HX, HY, HZ])
    models = ["envelope_white", "envelope_pink", "envelope_cream"]
    out, live = [], []

    def spawn(frame, pos, eul, vel, spin):
        b = pb.createMultiBody(0.02, shape, -1, pos, pb.getQuaternionFromEuler(eul)); pb.resetBaseVelocity(b, vel, spin)
        pb.changeDynamics(b, -1, lateralFriction=0.55, rollingFriction=0.002, spinningFriction=0.002, restitution=0.05, linearDamping=0.55, angularDamping=0.6, ccdSweptSphereRadius=0.02)
        rec = {"model": models[int(rng.choice(3, p=[0.42, 0.36, 0.22]))], "t0": t_open + frame / FPS, "v": []}; out.append(rec); live.append((b, rec))

    xm = (xf + xb) / 2 - 0.1
    for i in range(n_burst):                                                                   # the packed locker: a leaning stack, faster toward the middle
        y = y0 + 0.2 + (y1 - y0 - 0.45) * (i + 0.5) / n_burst; u = (y - y0) / (y1 - y0)
        spawn(0, [xm + rng.uniform(-0.15, 0.1), y, zc + rng.uniform(-0.18, 0.18)], [rng.uniform(-.05, .05), math.pi / 2 * 0 + rng.uniform(-0.25, 0.25), rng.uniform(-.05, .05)],
              [-(7.5 + 8.5 * math.sin(math.pi * min(1, u + 0.15))) * rng.uniform(0.75, 1.15), rng.uniform(-0.5, 3.8), rng.uniform(-2.2, 2.2)], rng.uniform(-7, 7, 3).tolist())
    times = np.sort(rng.beta(1.15, 1.6, n_flow)) * flow + 0.10
    n = int(round((t_end - t_open) * FPS)) + 1; k = 0; next_y = 0
    for f in range(n):
        while k < n_flow and times[k] * FPS <= f:                                             # ... and it keeps coming
            next_y = (next_y + 0.37) % 1.0; y = y0 + 1.0 + (y1 - y0 - 1.9) * next_y; w = 1 - 0.5 * times[k] / flow
            spawn(f, [xb - 0.62, y, zc + rng.uniform(-0.2, 0.2)], [rng.uniform(-.3, .3), rng.uniform(-0.3, 0.3), rng.uniform(-.3, .3)],
                  [-rng.uniform(8, 13) * w, rng.uniform(-0.5, 3.0) * w, rng.uniform(-1.6, 1.6)], rng.uniform(-6, 6, 3).tolist()); k += 1
        for b, rec in live:
            p, q = pb.getBasePositionAndOrientation(b); rec["v"].append([*p, *q])
        for s in range(SUB):
            a = door_angle(t_open + (f + s / SUB) / FPS); hx, hz = xf - 0.05, z0 + 0.04; L = door_h[2]
            pb.resetBasePositionAndOrientation(door, [hx + math.sin(a) * L, (y0 + y1) / 2, hz + math.cos(a) * L], pb.getQuaternionFromEuler([0, a, 0]))
            for b, _ in live:                                                                  # paper: air pushes on the flat side, so they flutter
                v, w = pb.getBaseVelocity(b)
                if abs(v[0]) + abs(v[1]) + abs(v[2]) < 0.6:
                    continue
                q = pb.getBasePositionAndOrientation(b)[1]; m = pb.getMatrixFromQuaternion(q); nrm = np.array([m[1], m[4], m[7]]); vn = float(np.dot(nrm, v))
                F = -nrm * vn * abs(vn) * 0.0030 - nrm * vn * 0.006; r = np.array([m[0], m[3], m[6]]) * 0.10 * math.copysign(1, vn)
                pb.applyExternalForce(b, -1, F.tolist(), (np.array(pb.getBasePositionAndOrientation(b)[0]) + r).tolist(), pb.WORLD_FRAME)
            pb.stepSimulation()
    pb.disconnect()
    return compact(out)


def compact(out):
    """rounded; a letter that has come to rest keeps one last row"""
    for rec in out:
        v = np.array(rec["v"]); m = np.where(np.abs(np.diff(v, axis=0)).max(1) > 4e-4)[0]; v = v[: (m[-1] + 2 if len(m) else 1)]
        rec["v"] = [round(float(x), 3) for x in v.ravel()]
    return out


MOUND = {"r": 3.1, "h": 1.75, "dx": 0.15}                                                       # the hidden core of the heap: a spherical cap


def mound(girl):
    R = (MOUND["r"] ** 2 + MOUND["h"] ** 2) / (2 * MOUND["h"]); return R, [girl[0] + MOUND["dx"], MOUND["h"] - R, girl[1]]


def heap(locker, girl, t0, t_end, door_yaw, n=370, late=26, seed=9):
    """The heap she stands in up to her waist at t0: letters rained over a hidden mound and settled; a few more slide out of the locker after t0."""
    rng = np.random.default_rng(seed)
    pb.connect(pb.DIRECT); pb.setGravity(0, -25, 0); dt = 1 / 240; pb.setTimeStep(dt); pb.setPhysicsEngineParameter(numSolverIterations=25)

    def static(shape, c, q=(0, 0, 0, 1), fr=0.9):
        b = pb.createMultiBody(0, shape, -1, c, q); pb.changeDynamics(b, -1, lateralFriction=fr, restitution=0.0)

    box = lambda *h: pb.createCollisionShape(pb.GEOM_BOX, halfExtents=list(h))
    xf, zc, z0, z1, y0, y1, xb = (locker[k] for k in ("x", "zc", "z0", "z1", "y0", "y1", "back")); gx, gz = girl
    static(box(40, 1, 40), [xf - 5, -1, zc]); static(box(1, 6, 21), [xb + 0.95, 6, zc]); static(box((xb - xf) / 2, y0 / 2 + 0.06, 1), [(xb + xf) / 2, y0 / 2, zc])
    for zz, s in ((z0, -1), (z1, 1)):
        static(box((xb - xf) / 2, 6, 10), [(xb + xf) / 2, 6, zz + s * 9.95])
    L = (z1 - z0) / 2 - 0.05; static(box(0.06, (y1 - y0) / 2, L), [xf - 0.05 + math.sin(door_yaw) * L, (y0 + y1) / 2, z0 + 0.04 + math.cos(door_yaw) * L], pb.getQuaternionFromEuler([0, door_yaw, 0]))
    R, c = mound(girl); static(pb.createCollisionShape(pb.GEOM_SPHERE, radius=R), c)
    static(box(0.56, 2.6, 1.06), [gx, 2.6, gz], fr=0.3)
    shape = box(HX, HY, HZ); models = ["envelope_white", "envelope_pink", "envelope_cream"]; out, bodies = [], []

    def spawn(pos, vel, spin, t):
        b = pb.createMultiBody(0.02, shape, -1, pos, pb.getQuaternionFromEuler([rng.uniform(-.6, .6), rng.uniform(-3, 3), rng.uniform(-.6, .6)])); pb.resetBaseVelocity(b, vel, spin)
        pb.changeDynamics(b, -1, lateralFriction=0.8, rollingFriction=0.004, spinningFriction=0.004, restitution=0.0, linearDamping=0.5, angularDamping=0.7)
        out.append({"model": models[int(rng.choice(3, p=[0.42, 0.36, 0.22]))], "t0": t, "v": []}); bodies.append(b)

    pre = 3.0; order = 0; n_pre = int(pre * 240)
    for f in range(n_pre):                                                                     # rain them down, inner ring first
        while order < n and order / n * 1.5 * 240 <= f:
            a, r = rng.uniform(0, 2 * math.pi), (0.9 + 2.9 * math.sqrt(rng.random()) if order % 5 else rng.uniform(1.0, 1.7)); x, z = c[0] + r * math.cos(a), c[2] + r * math.sin(a); order += 1
            if x < xf - 0.7:
                spawn([x, 4.2 + rng.uniform(0, 2.5), z], [0, -6, 0], rng.uniform(-3, 3, 3).tolist(), t0)
        pb.stepSimulation()
    times = np.sort(rng.uniform(0.0, max(0.4, t_end - t0 - 0.7), late)); k = 0
    for f in range(int(round((t_end - t0) * FPS)) + 1):
        while k < late and times[k] * FPS <= f:
            spawn([xb - 0.7, rng.uniform(y0 + 2.2, y1 - 0.8), zc + rng.uniform(-0.2, 0.2)], [-rng.uniform(3.5, 6.5), rng.uniform(0, 2), rng.uniform(-1.2, 1.2)], rng.uniform(-4, 4, 3).tolist(), t0 + f / FPS); k += 1
        for b, rec in zip(bodies, out):
            p, q = pb.getBasePositionAndOrientation(b); rec["v"].append([*p, *q])
        for _ in range(4):
            pb.stepSimulation()
    pb.disconnect()
    return compact(out)
