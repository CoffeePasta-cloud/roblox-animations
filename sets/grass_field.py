"""An empty grassy field under a blue sky: smooth green ground (no blades sticking out: the user's choice), low hills on the horizon, nothing else.
`from sets.grass_field import field`   field() -> (props, A); A: "environment" and "lighting" (for "lightingOverrides") of the script."""
import math


def field():
    out = []
    deco = dict(noCollide=True, noContact=True, noShadow=True)
    for i in range(18):                                            # low hills all round
        a = i * math.pi / 9 + 0.15; r = 128 + 14 * (i % 3)
        out.append({"size": [96, 20 + 7 * (i * 5 % 4), 70], "pos": [round(r * math.sin(a), 2), -3.5, round(r * math.cos(a), 2)], "rotY": round(a, 3), "color": ("#79BF62", "#8CCB74", "#6DB359")[i % 3], "shape": "sphere", **deco})
    A = {"environment": {"sky": ["#2F8AE0", "#CBEAFB"], "skyImage": "/assets/backgrounds/sky_day.jpg", "ground": "#68B250", "groundY": 0},
         "lighting": {"keyDir": [-0.75, -1.0, -0.15], "key": 1.25, "keyColor": "#FFF3DA", "ambient": 0.62, "ambientSky": "#EAF3FF", "ambientGround": "#B9CFA4", "fill": 0.32, "fillColor": "#F2F5FF", "rimDir": [0.4, -0.4, 1], "rim": 0.3,
                      "exposure": 1.05, "fog": [80, 300], "dof": {"fStop": 40, "focalLength": 50}, "shadowDarkness": 0.35, "vignette": 1.0, "glow": 0.5, "bloom": {"threshold": 0.92, "weight": 0.2, "kernel": 64},
                      "grade": {"globalSaturation": 8, "shadowsHue": 25, "shadowsDensity": 6, "highlightsHue": 40, "highlightsDensity": 6}}}
    return out, A
