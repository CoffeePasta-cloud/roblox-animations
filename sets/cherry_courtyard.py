"""School courtyard with a big cherry tree in bloom. `from sets.cherry_courtyard import courtyard`

courtyard(ox=0) -> (props, A). Grass and a stone path along x at z 0..6; the tree stands at (-4.5, -6), its canopy reaching over the
path; the school building closes the back at z -30. A["lights"], A["light"] (golden afternoon, the sun low behind the tree)."""
import math
import random

PI = math.pi


def courtyard(ox=0.0, seed=3):
    out, R = [], random.Random(seed)

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + ox, 4), round(pos[1], 4), round(pos[2], 4)]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p

    P([110, 0.4, 90], [0, -0.2, -8], "#8FBF66", floor=True, noShadow=True)
    P([110, 0.1, 6.4], [0, 0.05, 3.0], "#E3D2B4", floor=True, noShadow=True)
    for i in range(20):                                               # paving joints and edge stones
        P([0.08, 0.06, 6.3], [-28 + i * 3.0, 0.102, 3.0], "#CDB995", noShadow=True, noCollide=True)
    for s in (-1, 1):
        P([109, 0.3, 0.35], [0, 0.15, 3.0 + s * 3.35], "#CBB48F", noCollide=True)
    # the tree: trunk, limbs, blossom clouds
    TX, TZ = -4.5, -6.0
    BARK, BARK2 = "#6B4638", "#5C3B30"
    P([2.2, 9.0, 2.2], [TX, 4.4, TZ], BARK, shape="cylinder"); P([3.0, 1.4, 3.0], [TX, 0.6, TZ], BARK2, shape="cylinder")
    for ang, tilt, L, y in ((0.2, 0.75, 9, 9.6), (2.2, 0.85, 8, 9.2), (4.0, 0.7, 8, 9.8), (5.4, 0.9, 9, 9.0)):
        dx, dz = math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt)
        P([0.9, L, 0.9], [TX + dx * L * 0.4, y + 0.6 * math.cos(tilt), TZ + dz * L * 0.4], BARK, shape="cylinder", rotZ=-dx * 1.1, rotX=dz * 1.1, noCollide=True)
    PINK = ["#FFC4D8", "#FFB3CC", "#FFD6E4", "#F9A5C2", "#FFE3EC"]

    def cloud(x, y, z, d, **kw):                                      # a puff of blossom (assets/props/blossom.glb, about 1 stud across)
        out.append({"size": [d, d * 0.8, d], "pos": [round(x + ox, 3), round(y, 3), round(z, 3)], "model": f"/assets/props/blossom{R.randrange(2)}.glb", "scale": round(d, 2),
                    "rotY": round(R.uniform(0, 6), 2), "noCollide": True, **kw})
    for i in range(74):
        a, r = R.uniform(0, 2 * PI), 9.5 * math.sqrt(R.random())
        cloud(TX + 1.5 + r * math.cos(a), 12.6 + 3.4 * (1 - (r / 9.5) ** 2) + R.uniform(-1.4, 1.0), TZ + 1.0 + r * 0.9 * math.sin(a), R.uniform(3.6, 5.6))
    for i in range(16):                                                # low sprays at the front edge, hanging into frame
        a = PI * (0.05 + 0.9 * i / 15)
        cloud(TX + 1.5 + 9.8 * math.cos(a), 10.3 + R.uniform(-1.0, 0.7), TZ + 1 + 8.4 * math.sin(a), R.uniform(2.0, 3.2))
    lying = []
    for i in range(110):                                               # petals lying on the ground
        x, z = R.uniform(-14, 12), R.uniform(-11, 9)
        if any(abs(x - u) + abs(z - v) < 0.45 for u, v in lying):      # never two on top of each other
            continue
        lying.append((x, z))
        P([0.24, 0.03, 0.17], [x, 0.125 if -0.2 < z < 6.2 else 0.03, z], PINK[i % 4], rotY=R.uniform(0, 3), noShadow=True, noCollide=True)
    for i in range(46):                                                # grass tufts and little flowers
        x, z = R.uniform(-22, 20), R.uniform(-15.5, -1.2)
        if abs(x - TX) + abs(z - TZ) < 3.5:
            continue
        P([0.12, 0.7, 0.12], [x, 0.3, z], "#6FA64E", noShadow=True, noCollide=True, rotZ=R.uniform(-.3, .3)); P([0.34, 0.2, 0.34], [x, 0.7, z], ["#FFFFFF", "#FFE08A", "#FFB3CC"][i % 3], shape="sphere", noShadow=True, noCollide=True)
    # bench by the path
    P([4.4, 0.2, 1.3], [6.8, 1.6, -2.0], "#A8754A"); P([4.4, 1.1, 0.18], [6.8, 2.7, -2.7], "#A8754A")
    for s in (-1, 1):
        P([0.25, 3.2, 0.25], [6.8 + s * 1.9, 1.6, -2.85], "#4A4A4E"); P([0.25, 1.5, 0.25], [6.8 + s * 1.9, 0.75, -1.5], "#4A4A4E")
    # hedge, school building, far trees
    for i in range(16):
        P([4.2, 3.0, 2.4], [-32 + i * 4.3, 1.5, -18 + 0.4 * (i % 2)], "#5F9A50" if i % 2 else "#6BA85A", noShadow=True)
    BZ = -30.0
    P([64, 22, 6], [2, 11, BZ - 3], "#DDBE92"); P([66, 1.2, 7], [2, 22.5, BZ - 3], "#C97B5E"); P([64, 0.6, 0.5], [2, 11.4, BZ + 0.2], "#D9BE95")
    for f in range(2):
        for i in range(10):
            x = -26 + i * 6.2; y = 6.6 + f * 10
            P([4.0, 5.4, 0.3], [x, y, BZ + 0.1], "#FFFFFF", noShadow=True); P([3.4, 4.8, 0.2], [x, y, BZ + 0.25], "#9CC4DC", noShadow=True); P([0.2, 4.7, 0.2], [x, y, BZ + 0.40], "#FFFFFF", noShadow=True); P([3.3, 0.2, 0.16], [x, y, BZ + 0.36], "#FFFFFF", noShadow=True)
    for i in range(9):
        x = -40 + i * 11; P([1.2, 8, 1.2], [x, 4, -24], BARK, shape="cylinder", noShadow=True)
        for q in range(4):
            cloud(x + R.uniform(-2.4, 2.4), 9.5 + R.uniform(-1, 3), -24 + R.uniform(-1, 1.5), R.uniform(5.5, 7.5), noShadow=True)
    A = {"lights": [{"pos": [ox + 1.0, 7.0, -3.0], "color": "#FFD9C0", "intensity": 0.5, "range": 16}],
         "light": {"keyDir": [-0.62, -0.62, 0.62], "key": 1.05, "keyColor": "#FFD49A", "ambient": 0.72, "ambientSky": "#FFEBD6", "ambientGround": "#B99878",
                   "fill": 0.30, "fillColor": "#FFE6D2", "rimDir": [-0.5, -0.35, 0.9], "rim": 0.6, "exposure": 1.0}}
    return out, A
