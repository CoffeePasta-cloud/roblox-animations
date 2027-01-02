"""Pictures of Super Guest and Grandma on a green card, for the posters, the cereal box and the news (make_art.py cuts them out)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
s = Scene("s00_pics", size=(1200, 1200), main="guest", vignette=0, grain=0, glow=0, shadow=20, key_dir=(-.5, -.8, -.75))
s.char("guest", guest([(0, .9), (20, .9)], extra=[{"preset": "thumbsUpHand", "color": "#17171A", "show": [2, 3]}]), (0, 0, 0)); s.char("granny", person("granny"), (40, 0, 0))
for q in (((400, 160, .2), (0, 10, -40)), ((400, .2, 160), (0, -.2, 0)), ((.2, 160, 160), (-110, 10, 0))): s.box(*q, "#00FF00", flat=True, noShadow=True)
HIPS = {"lArmP": -.30, "rArmP": -.30, "lArmR": .62, "rArmR": .62, "lean": -.06, "plant": .8}
POSES = [({**HIPS, "headPitch": .02}, (1.6, 2.3, 8.2), (0, 3.6, 0), 44), ({**HIPS, "headPitch": .10}, (0, 4.6, 5.6), (0, 4.35, 0), 34), ({**STAND, **OK2, "headPitch": .1}, (-.6, 3.2, 7.6), (0, 3.7, 0), 44), ({**FLY, "headPitch": -.95, "lean": 1.2}, (4.5, 2.6, 7.0), (0, 4.4, 1.2), 56), ({**STAND, "rArmP": 1.5, "lArmP": 1.5, "headPitch": .08}, (3.4, 3.4, 6.5), (0, 3.7, 0), 46)]
for i, (p, pos, tg, f) in enumerate(POSES):
    t = s.shot(f"g{i}", 1, (pos, tg, f), hh=0); s.track("guest", (t, {**STAND, **p}), (t + 1, {}), a=t, b=t + 1, fade=.001, breathe=0)
s.shot("granny", 1, ((40.5, 4.2, 6.2), (40, 4.1, 0), 38), hh=0)
s.finish()
