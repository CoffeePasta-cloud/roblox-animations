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


# ---- the "No Treat" cast (shorts/no-treat; picture: characters/no-treat-cast.png). Simon is noob(). The outfits, hair and hats are
# the user's own avatar exports (assets/avatar_src), mixed and matched. Eyes: dots only; mouth: a flat "_" when silent (the default).
def orange_friend(extra=()):
    """Friend 1: orange tee, black trousers, dark side-swept hair, black headphones."""
    return {"outfit": "guyOrange", "accessories": ["guyHair1", "guy2Headphones", *extra], "colors": skin("#EAB892")}


def suit_friend(extra=()):
    """Friend 2: black suit and tie, golden spiky hair, dark shades (give him faces without eyes)."""
    return {"outfit": "guySuit", "accessories": ["guyHair3", "guy2Shades", *extra], "colors": skin("#CC8E69")}


def newcomer(extra=()):
    """The newcomer: red teddy-bear hoodie, checked trousers (female torso), brown space buns with long strands."""
    return {"outfit": "girlOutfit1", "body": "female", "accessories": ["girlHair3", *extra], "colors": skin("#FFCC99")}


def dad_thumbs_up(show):
    """Dad's thumbs-up fist over his right hand (pair with the peekThumb / thumbsUp actions), visible for show=[t0, t1]."""
    return {"preset": "thumbsUpHand", "color": SKIN, "show": show}


def slipper_in_hand(show):
    """A slipper held by the heel like a hammer, in the right hand (pair with the slipperSmack action)."""
    return {"file": "/assets/accessories/slipper_hand.glb", "joint": "rsh", "top": 2.45, "offset": [-0.76, 0, 0.67], "rotY": 1.0, "show": show}
