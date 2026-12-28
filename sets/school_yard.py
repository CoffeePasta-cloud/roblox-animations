"""The walk from the school doors to the school gate, at golden hour. `from sets.school_yard import school_yard`

school_yard(gate=128, sun=...) -> (props, A): `gate` = how far the gate is from the doors (z; 19 = a small front yard), `sun` = the way the light travels, `sun_at` = where the sun
itself hangs (else opposite the light), sign=False = no name board over the gate. A paved avenue along z (x -9..9): the school front at z -6 (doors at x 0), cherry trees, lamps, benches and
hedges down both sides, the wall and the open gate at A["gate"] (z), a street and houses behind it. The sun hangs low beyond the gate.
A["light"] = lightingOverrides, A["env"] = environment. Everyone going home walks along +z."""
import math
import random

PI = math.pi
HW = 9.0                                   # half width of the avenue


def school_yard(seed=5, gate=128.0, sun=(-0.50, -0.235, -0.86), sun_at=None, sign=True):
    GATE, SUN = gate, sun
    out, R = [], random.Random(seed)

    def P(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(v, 4) for v in pos]}
        if color:
            p["color"] = color
        p.update(kw); out.append(p); return p
    deco = dict(noShadow=True, noCollide=True)
    flat_ = dict(noShadow=True, noCollide=True, noContact=True)       # paving and petals: feet stand on them

    # ---------------------------------------------------------------- ground
    for s in (-1, 1):
        P([60, 0.5, GATE + 12], [s * (HW + 30), -0.25, (GATE - 12) / 2], "#86B25A", floor=True, noShadow=True)
        P([0.5, 0.55, GATE + 5], [s * (HW + 0.05), -0.1, (GATE - 7) / 2], "#D8C6A4", noShadow=True, noCollide=True)          # kerb
    P([2 * HW, 0.5, GATE + 10], [0, -0.25, (GATE - 10) / 2], "#CBA88C", floor=True, noShadow=True)
    for i in range(int(GATE / 4) + 1):                                                                                       # paving: long slabs, two tones
        z = -4 + i * 4
        P([2 * HW - 0.6, 0.05, 0.10], [0, 0.015, z], "#A98770", **flat_)
        for k in range(3):
            if (i + k) % 2:
                P([5.7, 0.05, 3.8], [-5.85 + 5.85 * k, 0.012, z + 2], "#C09C82", **flat_)
    # ---------------------------------------------------------------- school front
    Z = -8.0
    P([88, 27, 8], [0, 13.5, Z - 4], "#B87E5E"); P([90, 1.4, 9], [0, 27.7, Z - 4], "#B8694C"); P([88.4, 1.8, 0.5], [0, 0.9, Z + 0.1], "#A9745A"); P([88.2, 0.7, 0.5], [0, 13.6, Z + 0.1], "#D5B383")
    P([24, 33, 3], [0, 16.5, Z + 0.6], "#C48B6A"); P([25.4, 1.4, 4.4], [0, 33.6, Z + 0.6], "#B8694C")                          # the middle block
    FZ = Z + 2.1
    for x in (-10.8, 10.8):
        P([1.6, 32, 0.5], [x, 16, FZ + 0.15], "#D79C74", noShadow=True)
    for f in range(2):
        for i in range(6):
            for s in (-1, 1):
                x, y = s * (15.4 + i * 5.2), 7.0 + f * 13.0
                P([4.2, 6.6, 0.4], [x, y, Z + 0.15], "#FFF7E6", noShadow=True); P([3.5, 5.9, 0.2], [x, y, Z + 0.32], "#5C86A6" if (i * 3 + f + s) % 4 else "#F6C27A", noShadow=True)
                P([0.22, 5.8, 0.2], [x, y, Z + 0.42], "#FFF7E6", **deco); P([3.4, 0.22, 0.16], [x, y + 0.7, Z + 0.40], "#FFF7E6", **deco); P([4.8, 0.35, 0.8], [x, y - 3.5, Z + 0.3], "#D5B383", noShadow=True)
    for i in range(3):                                                                                                        # tall windows over the door
        x = -6 + 6 * i
        P([4.4, 7.4, 0.4], [x, 19.6, FZ + 0.12], "#FFF7E6", noShadow=True); P([3.7, 6.7, 0.2], [x, 19.6, FZ + 0.30], "#5C86A6", noShadow=True)
        P([0.22, 6.6, 0.2], [x, 19.6, FZ + 0.40], "#FFF7E6", **deco); P([3.6, 0.22, 0.16], [x, 20.6, FZ + 0.38], "#FFF7E6", **deco)
    P([5.0, 0.5, 5.0], [0, 28.0, FZ + 0.2], "#8A4B36", shape="cylinder", rotX=PI / 2, noShadow=True); P([4.3, 0.5, 4.3], [0, 28.0, FZ + 0.34], "#FFF9EC", shape="cylinder", rotX=PI / 2, noShadow=True)
    P([0.26, 1.5, 0.1], [0.42, 27.55, FZ + 0.66], "#3A3440", rotZ=0.75, **deco); P([0.18, 1.9, 0.1], [0, 27.1, FZ + 0.72], "#3A3440", **deco)      # half past four or so
    # doors: a wide porch, two pairs, the middle one open on a dark hall
    P([17, 9.6, 0.5], [0, 4.8, FZ + 0.08], "#C98F68", noShadow=True); P([4.6, 7.8, 0.3], [0, 3.9, FZ + 0.30], "#3B2D31", noShadow=True)
    for x in (-5.4, 5.4):
        P([5.0, 7.8, 0.3], [x, 3.9, FZ + 0.30], "#2F6A78", noShadow=True)
        for s in (-1, 1):
            P([1.7, 4.4, 0.2], [x + s * 1.2, 4.9, FZ + 0.42], "#A9D3DE", noShadow=True); P([0.16, 1.4, 0.3], [x + s * 0.22, 3.4, FZ + 0.52], "#E9C46A", **deco)
        P([0.14, 7.7, 0.2], [x, 3.9, FZ + 0.40], "#1F4B57", **deco)
    for s in (-1, 1):
        P([2.3, 7.7, 0.26], [s * 2.55, 3.9, FZ + 1.45], "#2F6A78", rotY=s * 1.45, noShadow=True)
    P([20, 0.9, 5.6], [0, 10.6, FZ + 2.6], "#B8694C"); P([15.4, 2.0, 0.4], [0, 12.1, FZ + 4.9], "#23486E", id="school_sign")
    P([14.8, 1.64, 0], [0, 12.1, FZ + 5.16], decal="/assets/props/school_sign.png", flipU=True, rotY=PI, noContact=True)
    for x in (-9.0, 9.0):
        P([1.0, 10.2, 1.0], [x, 5.1, FZ + 4.6], "#FFF1D2")
    # ---------------------------------------------------------------- avenue: cherry trees, hedge, lamps, benches
    BARK = "#6A4637"
    for i in range(9):
        for s in (-1, 1):
            z = 8 + i * 13.6 + (3.0 if s > 0 else 0); x = s * (15.6 + R.uniform(-.4, .6)); h = R.uniform(9.0, 10.2); w = R.uniform(14.5, 17.0)
            if z > GATE - 7:
                continue
            P([1.5, h, 1.5], [x, h / 2, z], BARK, shape="cylinder"); P([2.1, 1.0, 2.1], [x, 0.45, z], "#5B3B2E", shape="cylinder", noShadow=True)
            for a in (0.6, 2.7, 4.6):
                P([0.65, 5.2, 0.65], [x + 1.5 * math.cos(a), h + 0.9, z + 1.5 * math.sin(a)], BARK, shape="cylinder", rotZ=-0.75 * math.cos(a), rotX=0.75 * math.sin(a), noCollide=True)
            out.append({"size": [w * 0.7, w * 0.4, w * 0.7], "pos": [round(x, 3), round(h + 4.6, 3), round(z, 3)], "model": f"/assets/props/sakura{(i + (s > 0)) % 3}.glb", "scale": round(w, 2), "rotY": round(R.uniform(0, 6), 2), "noCollide": True, "noContact": True})
    for s in (-1, 1):
        for i in range(14):
            z = 3.5 + i * 8.8
            if z > GATE - 5:
                continue
            P([1.7, 2.0 + 0.12 * (i % 2), 7.6], [s * 11.6, 1.0, z], "#5E9648" if i % 2 else "#679F4F")
        for i in range(5):                                                                                                    # lamps
            z = 17.5 + i * 24 if GATE > 40 else 7.5 + i * 24
            if z > GATE - 8:
                continue
            P([0.34, 11, 0.34], [s * 9.75, 5.5, z], "#3E4450", shape="cylinder"); P([0.9, 0.5, 0.9], [s * 9.75, 0.25, z], "#3E4450", shape="cylinder", noShadow=True)
            P([1.1, 1.3, 1.1], [s * 9.75, 11.5, z], glow="#FFD48A", noCollide=True); P([1.5, 0.3, 1.5], [s * 9.75, 12.35, z], "#3E4450", noCollide=True)
    lying = []
    for i in range(int(90 + 2.4 * GATE)):                                                                                                      # fallen petals
        x, z = R.choice((-1, 1)) * HW * R.random() ** 0.55, R.uniform(4, GATE + 30)
        if any(abs(x - u) + abs(z - v) < 0.4 for u, v in lying):
            continue
        lying.append((x, z)); P([R.uniform(.2, .32), 0.03, R.uniform(.14, .22)], [x, 0.055, z], ("#F4A9C4", "#FFC9DB", "#F7B7CD")[i % 3], rotY=round(R.uniform(0, 3), 2), **flat_)
    for i in range(120):                                                                                                      # flowers in the grass
        x, z = R.choice((-1, 1)) * R.uniform(13.2, 30), R.uniform(0, GATE - 2)
        P([0.42, 0.26, 0.42], [x, 0.28 + 0.1 * R.random(), z], ("#FFFFFF", "#FFD85E", "#FF9DB9")[i % 3], shape="sphere", **deco)
    # ---------------------------------------------------------------- wall and gate
    for s in (-1, 1):
        P([44, 5.6, 1.2], [s * 33.2, 2.8, GATE], "#D9A583"); P([44.4, 0.6, 1.8], [s * 33.2, 5.9, GATE], "#F4E2C2")
        for i in range(5):
            P([1.7, 6.6, 1.7], [s * (18.5 + 8.6 * i), 3.3, GATE], "#C98F68", noShadow=True)
        P([2.6, 11.4, 2.6], [s * 10.6, 5.7, GATE], "#C98F68"); P([3.2, 0.9, 3.2], [s * 10.6, 11.7, GATE], "#F4E2C2"); P([3.0, 1.2, 3.0], [s * 10.6, 0.6, GATE], "#F4E2C2")
        P([1.5, 1.5, 1.5], [s * 10.6, 12.9, GATE], glow="#FFD48A", shape="sphere", noCollide=True)
        # iron gates, swung open against the yard side
        gx = s * 9.15
        for k in range(9):
            P([0.18, 7.2, 0.18], [gx, 3.9, GATE - 1.9 - 0.85 * k], "#2E3A46")
            P([0.34, 0.5, 0.34], [gx, 7.7, GATE - 1.9 - 0.85 * k], "#E9C46A", shape="sphere", **deco)
        for y in (0.7, 3.9, 7.1):
            P([0.10, 0.24, 7.2], [gx, y, GATE - 5.3], "#2E3A46")
    if sign:
        P([21.4, 0.5, 0.5], [0, 12.2, GATE], "#2E3A46"); P([21.4, 0.5, 0.5], [0, 15.6, GATE], "#2E3A46")                           # arch with the name
        P([16.6, 2.9, 0.5], [0, 13.9, GATE], "#23486E", id="gate_sign")
    for s, r in ((-1, 0), (1, PI)) if sign else ():
        P([16.4, 2.66, 0], [0, 13.9, GATE + s * 0.29], decal="/assets/props/gate_sign.png", flipU=True, rotY=r, noContact=True)
    for x, z, h, w, k in ((15.5, GATE + 21, 9.0, 13.0, 1), (-14.5, GATE + 24, 9.6, 14.0, 2), (29, GATE + 26, 9.4, 14.0, 0), (-29, GATE + 22, 9.0, 13.5, 1)):      # cherry trees along the street
        P([1.4, h, 1.4], [x, h / 2, z], BARK, shape="cylinder")
        for a in (0.6, 2.7, 4.6):
            P([0.6, 4.6, 0.6], [x + 1.4 * math.cos(a), h + 0.8, z + 1.4 * math.sin(a)], BARK, shape="cylinder", rotZ=-0.75 * math.cos(a), rotX=0.75 * math.sin(a), noCollide=True)
        out.append({"size": [w * 0.7, w * 0.4, w * 0.7], "pos": [x, round(h + 3.8, 3), z], "model": f"/assets/props/sakura{k}.glb", "scale": w, "rotY": 1.3 * k, "noCollide": True, "noContact": True})
    # ---------------------------------------------------------------- outside: pavement, street, houses, hills
    P([150, 0.5, 32], [0, -0.25, GATE + 16.02], "#C2A08A", floor=True, noShadow=True); P([148, 0.3, 17], [0, -0.32, GATE + 40.4], "#6B6470", noShadow=True)
    for i in range(8):                                                                                                        # paving outside the gate
        z = GATE + 3.2 + 4 * i
        P([70, 0.05, 0.10], [0, 0.015, z], "#A98770", **flat_)
        for k in range(-3, 4):
            if (i + k) % 2:
                P([7.6, 0.05, 3.7], [k * 7.8, 0.012, z + 1.95], "#B69580", **flat_)
    for i in range(16):
        P([4.4, 0.05, 0.4], [-66 + i * 8.8, -0.14, GATE + 40.4], "#F3E2B8", **deco)
    P([150, 0.5, 40], [0, -0.25, GATE + 68.9], "#86B25A", noShadow=True)
    for i, (x, c, r, w, h) in enumerate([(-62, "#C9A07C", "#A7543F", 17, 11), (-41, "#BF8F78", "#6E5A78", 15, 14), (-21, "#C7A182", "#B8694C", 14, 10), (28, "#BE9070", "#8A4B58", 15, 12), (47, "#C9A68A", "#A7543F", 16, 10), (67, "#BC8C76", "#6E5A78", 16, 14)]):
        z = GATE + 62 + 3 * (i % 2); P([w, h, 12], [x, h / 2, z], c, noShadow=True)
        for s, ry in ((-1, PI), (1, 0)):
            P([w + 1.6, 5, 6.8], [x, h + 2.5, z + s * 3.4], r, shape="wedge", rotY=ry, noShadow=True)
        for k in (-1, 1):
            P([3.0, 3.4, 0.3], [x + k * w * 0.25, h * 0.55, z - 6.08], "#FFD48A", noShadow=True); P([0.2, 3.3, 0.2], [x + k * w * 0.25, h * 0.55, z - 6.2], "#FFF7E6", **deco)
    for i, (x, s) in enumerate([(-120, 90), (-55, 70), (20, 84), (90, 76), (150, 90)]):
        P([s * 1.5, s * 0.55, 40], [x, -4, GATE + 150 + 9 * (i % 2)], ("#C98F7C", "#BF8478")[i % 2], shape="sphere", **deco)

    # the sun and a few long clouds round it
    L = math.sqrt(sum(v * v for v in SUN)); D = 330
    P([34, 34, 34], list(sun_at) if sun_at else [-SUN[k] / L * D + (100 if k == 2 else 0) for k in range(3)], glow="#FFF0B8", shape="sphere", noFog=True, id="sun", **deco)
    for x, y, z, w, h, c in ((-70, 118, 372, 120, 7, "#FFD0A0"), (-20, 92, 380, 90, 5, "#FFDDAE"), (62, 150, 368, 130, 8, "#FBB9A0"), (120, 84, 370, 100, 6, "#FFD9A6"), (-140, 160, 350, 130, 9, "#F3A9A2"), (10, 190, 340, 150, 8, "#E9A3AE"),
                             (-90, 130, -300, 140, 10, "#F6B7A0"), (70, 165, -300, 160, 10, "#EBA9AE"), (20, 105, -310, 110, 6, "#FFCFA4")):
        P([w, h, 12], [x, y, z], c, shape="sphere", flat=True, noFog=True, **deco); P([w * 0.6, h * 0.9, 12], [x + w * 0.22, y + h * 0.55, z + 4], c, shape="sphere", flat=True, noFog=True, **deco)

    A = {"gate": GATE,
         "env": {"sky": ["#6C8FD0", "#FFD08A", "#F7A98C"], "ground": "#86B25A", "groundY": -0.6},
         "light": {"keyDir": list(SUN), "key": 1.45, "keyColor": "#FFAE78", "ambient": 0.68, "ambientSky": "#DCC3D2", "ambientGround": "#C29A7C", "fill": 0.24, "fillColor": "#FFDCC4",
                   "rimDir": [-0.25, -0.30, -0.92], "rim": 0.18, "rimColor": "#FFB765", "shadowDarkness": 0.12, "exposure": 1.0, "contrast": 1.08, "vignette": 1.3, "charFlat": 0.45,
                   "bloom": {"threshold": 0.94, "weight": 0.22}, "glow": 0.18, "fog": [80, 460], "grain": 2, "dof": {"fStop": 11, "focalLength": 50},
                   "grade": {"globalSaturation": 0, "shadowsHue": 290, "shadowsDensity": 12, "highlightsHue": 22, "highlightsDensity": 24}}}
    # shots that look into the sun need more light on the backs we see
    A["into_sun"] = {"ambient": 1.12, "ambientSky": "#E8C6CC", "fill": 0.42, "fillColor": "#FFE0C8", "exposure": 1.02, "rim": 0.45}
    return out, A
