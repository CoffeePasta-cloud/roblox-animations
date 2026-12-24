"""The recurring cast: how each character looks (outfit, body, face, skin, accessories). Positions, scale and timing belong to
the scene, so each function returns only the look; merge it into the scene's character entry:

    from characters import cast
    "dad": {**cast.dad(), "position": [...], "rotationY": 0, "scale": 0.8, "bob": False, "autoWalk": False}

Pass extra accessories (props in hand, a thumbs-up fist shown for a few seconds) with `extra=[...]`.
All the files these use are in assets/ (faces, clothing atlases, accessory GLBs); see .claude/skills/roblox-shorts/SKILL.md.
"""

SKIN = "#EAB892"   # dad's and mom's skin


def skin(color=SKIN):
    """Head, arms, legs and bare skin under an outfit, all one colour."""
    return {"head": color, "arms": color, "legs": color, "skin": color}


def noob(extra=()):
    """The main character: classic yellow/blue/green noob, no outfit, the user's red scarf over its mouth."""
    return {"outfit": False, "accessories": ["scarf", *extra]}


def dad(extra=()):
    """Dad: the user's dad outfit, beard + angry brows face, his hair and sunglasses."""
    return {"outfit": "dad", "face": "dad", "accessories": ["dadHair", "dadGlasses", *extra],
            "colors": {k: v for k, v in skin().items() if k != "skin"}}


def mom(extra=()):
    """Mom: brown cardigan, jeans, white shoes (female torso), brown bun, smiling ^_^ face by default."""
    return {"outfit": "mom", "body": "female", "face": "joy", "accessories": [{"preset": "bunHair", "color": "#7A4E2D"}, *extra],
            "colors": skin()}


def bow_at(x, y, z, yaw, roll, scale=0.72):
    """The red ribbon on a female character's left temple, turned outward (granny wears the same one as when she was young)."""
    from scipy.spatial.transform import Rotation
    q = [round(float(v), 4) for v in Rotation.from_euler("zxy", [roll, -18, yaw], degrees=True).as_quat()]
    return {"file": "/assets/accessories/bow.glb", "joint": "neck", "scale": scale, "at": [x, y, z], "q": q}


def granny(extra=()):
    """Granny: grey bun, round glasses, her red bow, plum dress (female torso), warm wrinkly smile."""
    return {"outfit": "/assets/clothing/granny.png", "body": "female", "face": "granny", "colors": skin(),
            "accessories": ["bunHair", "roundGlasses", bow_at(0.60, 1.30, 0.36, 34, -28), *extra]}


def young_granny(extra=(), hair="#826650"):
    """Granny as a schoolgirl: long side-swept light-brown hair that moves in the wind, the red bow, sailor uniform (female torso)."""
    return {"outfit": "femaleStudent", "body": "female", "face": "pretty", "faceY": 0.06, "colors": skin(),
            "accessories": [{"preset": "blondeHair2", "color": hair, "wind": {"amp": 0.10, "rate": 0.55, "push": [0.05, -0.04]}},
                            bow_at(0.62, 1.22, 0.42, 32, -28), *extra]}


def dad_thumbs_up(show):
    """Dad's thumbs-up fist over his right hand (pair with the peekThumb / thumbsUp actions), visible for show=[t0, t1]."""
    return {"preset": "thumbsUpHand", "color": SKIN, "show": show}


def slipper_in_hand(show):
    """A slipper held by the heel like a hammer, in the right hand (pair with the slipperSmack action)."""
    return {"file": "/assets/accessories/slipper_hand.glb", "joint": "rsh", "top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0, "show": show}
