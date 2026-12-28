"""The pose that joins the three parts: he has caught her, his left arm under her back, his right one up, hers round his neck. The present (part 1) falls into it, the past starts in it and ends in it,
and the present again (part 3) stands in it: same places, same camera. All in living-room coordinates; the ballroom is the same moved by HALL."""
import math

import numpy as np

from animator import ang, under

PI = math.pi
FY = 0.12                                                       # the top of the living-room carpet
C = np.array([-0.45, FY, 1.90])                                 # the middle of the pair
HALL = -C                                                       # living room -> ballroom (its middle, its floor)
DAD = dict(px=-0.35, pz=2.90, yaw=PI + 0.30)
MOM = dict(px=-0.55, pz=0.95, yaw=PI / 2 + 0.50)
DAD_BODY = dict(lean=0.60, twist=0.0, tilt=0.0, rooty=0.0, hy=0.74, hp=0.44, hr=0.0)
MOM_BODY = dict(lean=-0.95, twist=0.0, tilt=0.0, rooty=0.0, hy=-0.78, hp=-0.20, hr=0.0)
DAD_FEET = dict(l=under(0.55, 0.45), r=under(0.45, -0.55))
MOM_FEET = dict(l=under(0.05, 1.50), r=under(0.16, 1.42))
CAM = ([-0.62, 2.95, -10.0], [-0.72, 3.10, 0.0], 50)            # the camera of the match cuts, from C's place on the floor


BREATH = dict(dad=dict(breathe=0.45, phase=0.7), mom=dict(breathe=1.0, phase=2.1))      # the same breath in every part (with Actor.clock = the song's time at the part's start)


def cam(off):
    """The match-cut camera with the pair's middle at `off` + C: (pos, target, fov)."""
    c = np.array(off) + C; return [float(v) for v in c + CAM[0]], [float(v) for v in c + CAM[1]], CAM[2]


def arms(dad, mom):
    """Hand targets in the pose: {(actor, side): target}."""
    return {(dad, "l"): lambda actor, t, side: mom.torso_point(np.array([-0.15, 2.75, -0.72]), t), (dad, "r"): ang(3.15, 0.55),
            (mom, "r"): lambda actor, t, side: dad.torso_point(np.array([1.15, 4.05, 0.62]), t),
            (mom, "l"): lambda actor, t, side: mom.torso_point(np.array([1.5, 3.65, 0]), t) + np.array([-1.08, -1.60 + 0.08 * math.sin(4 * (t + actor.clock)), -0.17])}


def stand_in(dad, mom, off=(0, 0, 0)):
    """Both in the pose from the first frame on (only sets the first keys)."""
    for a, P, Bd, F in ((dad, DAD, DAD_BODY, DAD_FEET), (mom, MOM, MOM_BODY, MOM_FEET)):
        for ch, v in {**P, "px": P["px"] + off[0], "pz": P["pz"] + off[2], "py": FY + off[1], "sit": 0.0, **Bd}.items():
            if hasattr(a.c[ch], "k"):
                a.c[ch].k = [(-1e9, v, "step")]
        for s in "lr":
            a.f[s].k = [(-1e9, F[s], "step")]
    for (a, s), h in arms(dad, mom).items():
        a.h[s].k = [(-1e9, h, "step")]
