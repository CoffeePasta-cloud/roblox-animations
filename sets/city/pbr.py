"""How each material of the city set answers light (src/pbr.js "mats"): metallic, roughness, clearCoat, envIntensity. A material that isn't listed gets metallic 0 and a roughness from its old shine."""
MATS = {
    # road and walls: matt (the _orm maps vary it)
    "asphalt": {"roughness": .92}, "paving": {"roughness": .86, "albedo": .72}, "curb": {"roughness": .9, "albedo": .82}, "brick_red": {"roughness": .88}, "brick_cream": {"roughness": .88}, "roofing": {"roughness": .95}, "checker": {"roughness": .28}, "plasterboard": {"roughness": .95}, "rubble": {"roughness": .95},
    **{f"stucco_{n}": {"roughness": .92} for n in ("cream", "blue", "pink", "mint", "yellow", "white", "grey", "teal", "terracotta", "lilac")},
    "oak": {"roughness": .62}, "planks": {"roughness": .78}, "darkwood": {"roughness": .55}, "bark": {"roughness": .95}, "grass": {"roughness": .95},
    **{f"cloth_{n}": {"roughness": .9} for n in ("red", "white", "green", "blue", "yellow", "teal")}, "cape_red": {"roughness": .62}, "cape_in": {"roughness": .7}, "cape_blue": {"roughness": .62}, "cape_blue_in": {"roughness": .7},
    # metal
    "steel": {"metallic": 1, "roughness": .38}, "steel_dark": {"metallic": 1, "roughness": .48}, "iron": {"metallic": .85, "roughness": .6}, "gold": {"metallic": 1, "roughness": .32}, "chrome": {"metallic": 1, "roughness": .12}, "engine": {"metallic": .8, "roughness": .5},
    # paint: car lacquer, satin shop paint, sheet metal
    "truck_blue": {"roughness": .36, "clearCoat": .8}, "truck_blue_dark": {"roughness": .42, "clearCoat": .4}, "box_white": {"roughness": .5}, "truck_side": {"roughness": .5}, "plate": {"roughness": .45}, "rubber": {"roughness": .88},
    **{f"p_{n}": {"roughness": .5} for n in ("white", "black", "dark", "green", "red", "yellow", "blue", "cream", "grey", "brown", "orange", "teal", "pink")}, "line": {"roughness": .8}, "line_y": {"roughness": .8},
    # glass, glaze, drink
    "glass": {"roughness": .05}, "screen": {"roughness": .07}, "win_sky": {"roughness": .07}, "win_sky2": {"roughness": .07}, "win_dark": {"roughness": .06}, "win_warm": {"roughness": .15}, "china": {"roughness": .18}, "coffee": {"roughness": .15}, "lamp_red": {"roughness": .2},
    **{f"s_{n}": {"roughness": .6} for n in ("menu", "aboard", "closed", "price", "mabel", "paperfox", "pete", "suds", "hank", "daisy", "pixelpit", "crumb", "happyfeet", "groove", "rosie", "bubble", "token", "toy", "bigbun", "sharp", "paws", "fone", "leafcup", "wheels")},
    **{f"leaf{n}": {"roughness": .8} for n in "ABC"}, **{f"f_{n}": {"roughness": .38} for n in ("apple", "orange", "lemon", "green", "melon", "plum", "tomato", "banana", "flower")},
}
