"""Where a prop held in a hand sits: solves the accessory socket ("at", "q") for the pose it is held in.

    from grip import grip
    {"file": "/assets/props/rose.glb", "joint": "rsh", **grip("rsh", {"rArmP": 1.4, "rArmR": 0.1}, pos=[-1.5, 3.9, 2.0], rot=[0, 0, 0])}

pos: where the model's origin should be, in character studs (torso frame: feet y 0, faces +z), while the arm is in that pose;
rot: the model's rotation then, Euler XYZ degrees in the same frame. The prop is rigid on the arm, so it swings with it afterwards."""
from scipy.spatial.transform import Rotation as R

PIVOT = {"root": (0, 3, 0), "neck": (0, 4, 0), "lsh": (1.5, 3.65, 0), "rsh": (-1.5, 3.65, 0)}


def grip(joint, pose, pos, rot=(0, 0, 0)):
    g = lambda k: pose.get(k, 0.0)
    if joint in ("lsh", "rsh"):
        s, k = (1, "lArm") if joint == "lsh" else (-1, "rArm")
        J = R.from_euler("z", s * g(k + "R")) * R.from_euler("x", -g(k + "P")) * R.from_euler("y", -s * g(k + "T"))
        o = [g(k + "X"), g(k + "Y"), g(k + "Z")]
    else:
        J, o = R.identity(), [0, 0, 0]
    p = J.inv().apply([pos[i] - PIVOT[joint][i] - o[i] for i in range(3)])
    q = (J.inv() * R.from_euler("xyz", rot, degrees=True)).as_quat()
    return {"at": [round(float(v), 4) for v in p], "q": [round(float(v), 5) for v in q]}
