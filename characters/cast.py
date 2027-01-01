"""The recurring cast: how each character looks (outfit, body, face, skin, accessories). Positions, scale and timing belong to
the scene, so each function returns only the look; merge it into the scene's character entry:

    from characters import cast
    "dad": {**cast.dad(), "position": [...], "rotationY": 0, "scale": 0.8, "bob": False, "autoWalk": False}

Pass extra accessories (props in hand, a thumbs-up fist shown for a few seconds) with `extra=[...]`.
All the files these use are in assets/ (faces, clothing atlases, accessory GLBs); see .claude/skills/roblox-shorts/SKILL.md.
"""
import math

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


def bow_on(at, q, scale=0.72):
    """The red ribbon tied on a female character's left temple, lying on her hair (granny wears the same one as when she was young).
    at, q: the point of the hair it sits on and the hair's slope there, in neck-joint studs, so they belong to one hair model."""
    return {"file": "/assets/accessories/bow.glb", "joint": "neck", "scale": scale, "at": at, "q": q}


def granny(extra=()):
    """Granny: grey bun, round glasses, her red bow, plum dress (female torso), warm wrinkly smile."""
    return {"outfit": "/assets/clothing/granny.png", "body": "female", "face": "granny", "colors": skin(),
            "accessories": ["bunHair", "roundGlasses", bow_on([0.52, 1.141, 0.339], [-0.3556, 0.4397, 0.0432, 0.8236]), *extra]}


def young_granny(extra=(), hair="#826650"):
    """Granny as a schoolgirl: long side-swept light-brown hair that moves in the wind, the red bow, sailor uniform (female torso)."""
    return {"outfit": "femaleStudent", "body": "female", "face": "lashes_pink", "colors": skin(),
            "accessories": [{"preset": "blondeHair2", "color": hair, "wind": {"amp": 0.10, "rate": 0.55, "push": [0.05, -0.04]}},
                            bow_on([0.576, 1.194, 0.373], [-0.3565, 0.4138, 0.0319, 0.837]), *extra]}


def dad_thumbs_up(show):
    """Dad's thumbs-up fist over his right hand (pair with the peekThumb / thumbsUp actions), visible for show=[t0, t1]."""
    return {"preset": "thumbsUpHand", "color": SKIN, "show": show}


def slipper_in_hand(show):
    """A slipper held by the heel like a hammer, in the right hand (pair with the slipperSmack action)."""
    return {"file": "/assets/accessories/slipper_hand.glb", "joint": "rsh", "top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0, "show": show}


def friend_red(extra=()):
    """The noob's friend Red: backwards red cap, red hoodie, jeans. Not family."""
    c = "#D9A27C"
    return {"outfit": "/assets/clothing/friend_red.png", "face": "happy", "accessories": ["redCap", *extra], "colors": skin(c)}


def friend_mia(extra=()):
    """The noob's friend Mia: long ginger hair, lilac heart sweater, dark skirt and boots (female torso)."""
    c = "#F0C3A0"
    return {"outfit": "/assets/clothing/friend_mia.png", "body": "female", "face": "lashes_joy_pink", "colors": skin(c),
            "accessories": [{"preset": "blondeHair2", "color": "#C4562A", "wind": {"amp": 0.05, "rate": 0.9}}, *extra]}


def friend_max(extra=()):
    """The noob's friend Max: top hat, round glasses, mustard waistcoat and a teal bow tie."""
    c = "#A9714B"
    return {"outfit": "/assets/clothing/friend_max.png", "face": "happy", "accessories": ["topHat", "roundGlasses", *extra], "colors": skin(c)}


GUEST_CAP = {"file": "/assets/accessories/guest_cap.glb", "joint": "neck", "top": 5.38, "offset": [0, 0, 0.165], "rotY": math.pi / 2}


def guest():
    """The classic Roblox guest: white skin, black ROBLOX shirt, the R cap, a blank face."""
    return {"face": "decal_25", "outfit": "/assets/clothing/guest_male.png", "body": "male", "accessories": [GUEST_CAP], "colors": {k: "#F7F7F7" for k in ("head", "arms", "torso", "legs", "skin")}}
