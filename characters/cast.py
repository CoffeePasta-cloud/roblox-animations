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


def grandpa(extra=()):
    """Grandpa today: the user's grandpa model (plaid shirt, dark trousers, white hair round a bald head). Loves pulling weird faces."""
    return {"outfit": "grandpa", "face": "grandpa_sleep", "accessories": ["grandpaHair", *extra], "colors": skin()}


def young_grandpa(outfit="maleStudent", extra=()):
    """Grandpa in his school days: the user's black hair (youngHair), calm handsome face, school uniform (or outfit="jersey" on the court)."""
    if outfit == "jersey":
        outfit = "/assets/clothing/jersey.png"
    return {"outfit": outfit, "face": "cool", "faceY": 0.08, "accessories": ["youngHair", *extra], "colors": skin()}


def dad_thumbs_up(show):
    """Dad's thumbs-up fist over his right hand (pair with the peekThumb / thumbsUp actions), visible for show=[t0, t1]."""
    return {"preset": "thumbsUpHand", "color": SKIN, "show": show}


def slipper_in_hand(show):
    """A slipper held by the heel like a hammer, in the right hand (pair with the slipperSmack action)."""
    return {"file": "/assets/accessories/slipper_hand.glb", "joint": "rsh", "top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0, "show": show}
