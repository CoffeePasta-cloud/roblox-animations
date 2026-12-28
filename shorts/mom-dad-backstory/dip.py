"""The pose that joins the three parts: he has caught her, his left arm under her back, his right one up, her far arm down behind her (no part of one is inside the other: tools/touch.py), the near one hanging. The present (part 1) falls into it, the past starts in it and ends in it,
and the present again (part 3) stands in it: same places, same camera. All in living-room coordinates; the ballroom is the same moved by HALL."""
import math

import numpy as np

from animator import ang, under

PI = math.pi
FY = 0.12                                                       # the top of the living-room carpet
C = np.array([-0.45, FY, 1.90])                                 # the middle of the pair
HALL = -C                                                       # living room -> ballroom (its middle, its floor)
DAD = dict(px=0.39, pz=3.56, yaw=3.70)
MOM = dict(px=-0.55, pz=0.60, yaw=PI / 2 + 0.68)
DAD_BODY = dict(lean=0.40, twist=0.07, tilt=-0.09, rooty=0.0, hy=0.64, hp=0.50, hr=0.0)
MOM_BODY = dict(lean=-0.92, twist=0.0, tilt=0.0, rooty=0.0, hy=-0.80, hp=-0.23, hr=0.0)
DAD_FEET = dict(l=under(0.50, 0.50), r=under(0.45, -0.32))
MOM_FEET = dict(l=under(0.05, 1.50), r=under(0.16, 1.42))
CAM = ([-0.62, 2.95, -10.0], [-0.72, 3.10, 0.0], 50)            # the camera of the match cuts, from C's place on the floor


BREATH = dict(dad=dict(breathe=0.45, phase=0.7), mom=dict(breathe=1.0, phase=2.1))      # the same breath in every part (with Actor.clock = the song's time at the part's start)


def cam(off):
    """The match-cut camera with the pair's middle at `off` + C: (pos, target, fov)."""
    c = np.array(off) + C; return [float(v) for v in c + CAM[0]], [float(v) for v in c + CAM[1]], CAM[2]


def arms(dad, mom):
    """Hand targets in the pose: {(actor, side): target}."""
    return {(dad, "l"): lambda actor, t, side: mom.torso_point(np.array([0.0, 3.54, -1.24]), t), (dad, "r"): ang(3.15, 0.55),
            (mom, "r"): ang(-0.70, -0.03), (mom, "l"): ang(-0.51, 0.20)}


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

TITLE = "When mom and dad\nboth want the remote"             # the one line of text, on screen through all three parts
