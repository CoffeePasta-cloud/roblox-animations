"""The first minute: every spoken line, who says it, its voice and the silence before it."""
V = {
    "narr":   {"ref": "voices/rook.wav", "exaggeration": 0.6, "cfg_weight": 0.45, "seed": 11},
    "rook":   {"ref": "voices/rook.wav", "exaggeration": 0.5, "cfg_weight": 0.5, "seed": 5},
    "king":   {"ref": "voices/king.wav", "exaggeration": 0.9, "cfg_weight": 0.35, "seed": 3},
    "guard":  {"ref": "voices/guard.wav", "exaggeration": 0.45, "cfg_weight": 0.5, "seed": 9},
    "slime":  {"ref": "voices/slime.wav", "exaggeration": 1.0, "cfg_weight": 0.35, "seed": 4},
    "golem":  {"ref": "voices/golem.wav", "exaggeration": 0.3, "cfg_weight": 0.5, "seed": 2},
}
L = [  # (who, text, pause before)
    ("narr", "In this kingdom, if you bring a monster inside the walls, they lock you up forever.", 0),
    ("narr", "Any monster. Any size.", .2),
    ("narr", "One guy got ten years for a suspicious potato.", .2),
    ("narr", "This is me, getting searched in front of the king.", .35),
    ("narr", "And I'm carrying forty-one.", .2),
    ("king", "Check his boots!", .3),
    ("guard", "Nothing, Your Majesty.", .25),
    ("king", "Check his bag!", .2),
    ("guard", "Just a burger, Your Majesty.", .3),
    ("narr", "They checked my pockets. They checked my sleeves. They checked my ears.", .25),
    ("narr", "There was only one place they didn't check.", .2),
    ("slime", "Achoo!", 1.9),
    ("king", "Did your scarf just sneeze?", 1.35),
    ("rook", "No.", .45),
    ("golem", "Bless you.", .5),
    ("narr", "Okay. I should probably explain.", 1.3),
    ("narr", "My name is Rook, and this is the kingdom of Aldermoor.", 2.9),
    ("narr", "Here, when you turn sixteen, you walk into the castle and put your hand on the Crystal.", .25),
    ("narr", "The Crystal gives you a class, and your class decides your whole life.", .25),
    ("narr", "Warriors get a sword that's taller than they are.", .3),
    ("narr", "Mages get fire, and lose their eyebrows.", .3),
    ("narr", "Healers get to fix the warriors and the mages.", .4),
    ("narr", "Summoners call spirits from another world.", .3),
    ("narr", "And we have three Assassins. We think. Nobody has ever seen them.", .35),
]
def dialogue():
    return [{"char": c, "text": t, "pause": p, "voice": V[c]} for c, t, p in L]
