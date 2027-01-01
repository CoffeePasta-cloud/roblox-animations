"""Materials shared by the medieval sets, props and clothes (textures: tools/make_medieval_textures.py)."""
from tools.meshkit import mat

def T(n):
    return dict(tex=n + ".jpg", normal=n + "_n.jpg")

# building
mat("castle", "#FFFFFF", **T("castle"), tile=7, bump=.9)
mat("castle_trim", "#E6DDC9", **T("plaster"), tile=5, bump=.5)
mat("castle_dark", "#A79E8D", **T("plaster"), tile=5, bump=.6)
mat("wall", "#FFFFFF", **T("wall"), tile=7, bump=1)
mat("dungeon", "#FFFFFF", **T("dungeon"), tile=6, bump=1.1)
mat("dungeon_trim", "#6B6E73", **T("plaster"), tile=4, bump=.8)
mat("planks", "#FFFFFF", **T("planks"), tile=3.2, bump=.9)
mat("oak", "#FFFFFF", **T("oak"), tile=3.2, bump=.7)
mat("oak_light", "#F4DDBB", **T("oak"), tile=3.2, bump=.7)
mat("darkwood", "#FFFFFF", **T("darkwood"), tile=3.2, bump=.7)
mat("timber", "#8A6044", **T("darkwood"), tile=3.2, bump=.8)
mat("plaster", "#F3E7D0", **T("plaster"), tile=6, bump=.6)
mat("plaster_warm", "#EBCFA4", **T("plaster"), tile=6, bump=.6)
mat("plaster_pink", "#E3BFA8", **T("plaster"), tile=6, bump=.6)
mat("plaster_blue", "#C4D2D6", **T("plaster"), tile=6, bump=.6)
mat("roof_blue", "#FFFFFF", **T("roof_blue"), tile=5, bump=1)
mat("roof_red", "#FFFFFF", **T("roof_red"), tile=5, bump=1)
mat("roof_brown", "#FFFFFF", **T("roof_brown"), tile=5, bump=1)
mat("thatch", "#E8D6AA", **T("straw"), tile=4, bump=1.2)
mat("grass", "#FFFFFF", **T("grass"), tile=9, bump=.5)
mat("dirt", "#FFFFFF", **T("dirt"), tile=10, bump=.8)
mat("sand", "#FFFFFF", **T("sand"), tile=10, bump=.8)
mat("cobble", "#FFFFFF", **T("cobble"), tile=8, bump=1)
mat("straw", "#FFFFFF", **T("straw"), tile=2.6, bump=1.2)
mat("bark", "#FFFFFF", **T("bark"), tile=3, bump=1.2)
mat("marble", "#F4EEE2", **{"tex": "marble.jpg"}, tile=8, spec=.35, power=70)
mat("marble_dark", "#FFFFFF", **{"tex": "marble_dark.jpg"}, tile=8, spec=.35, power=70)
# metal
mat("gold", "#F2BC4A", **T("metal"), tile=2.5, bump=.4, spec=.75, power=36, flat=.28)
mat("gold_dark", "#B57F26", **T("metal"), tile=2.5, bump=.4, spec=.5, power=30, flat=.2)
mat("steel", "#C3CBD6", **T("metal"), tile=2, bump=.5, spec=.7, power=42, flat=.15)
mat("steel_dark", "#77808E", **T("metal"), tile=2, bump=.5, spec=.5, power=36, flat=.12)
mat("iron", "#4B4E55", **T("metal"), tile=2, bump=.9, spec=.3, power=26)
mat("bronze", "#B8793F", **T("metal"), tile=2, bump=.5, spec=.5, power=32, flat=.15)
mat("chainmail", "#AEB6C2", **T("chainmail"), tile=1.5, bump=1, spec=.35, power=30)
# cloth, leather, hair, body
def cloth(name, c, tex="fabric", tile=1.6, **k):
    mat(name, c, **T(tex), tile=tile, bump=k.pop("bump", .6), spec=k.pop("spec", .02), **k)
for n, c in {"blue": "#2C4FA3", "blue_dark": "#1D3270", "red": "#B3242B", "crimson": "#8E1B2A", "green": "#5E8048", "green_dark": "#3F5A33", "cream": "#F0E4CB", "white": "#F7F4EC",
             "violet": "#5B3A9A", "violet_dark": "#3A2468", "teal": "#1F8C8A", "teal_dark": "#135A5E", "mustard": "#D9A23A", "brown": "#7A5638", "brown_dark": "#4F3624", "black": "#26242B",
             "grey": "#8C8A88", "rose": "#C76B78", "orange": "#D9782F", "sky": "#7FB2D9", "leaf": "#58A05C", "sack": "#A38A63"}.items():
    cloth("cloth_" + n, c)
    cloth("linen_" + n, c, "linen", 1.8, bump=.8)
    cloth("knit_" + n, c, "knit", 1.15, bump=1.3)
    cloth("velvet_" + n, c, "velvet", 2.5, spec=.08)
cloth("scarf_red", "#D8232B", "knit", 1.05, bump=1.5)
cloth("scarf_dark", "#8F1219", "knit", 1.05, bump=1.5)
cloth("scarf_cream", "#F6E7C8", "knit", .8, bump=1.4)
cloth("ermine", "#FFFFFF", "ermine", 2.0, bump=1)
for n, c in {"brown": "#7B4C2B", "dark": "#4A2E1E", "tan": "#B57F4B", "black": "#2B2523", "red": "#7A2A22", "green": "#4A5A34"}.items():
    mat("leather_" + n, c, **T("leather"), tile=1.5, bump=.9, spec=.16, power=20)
for n, c in {"sandy": "#C98F4B", "copper": "#D0602A", "grey": "#B9B6B2", "white": "#EFEBE4", "brown": "#6B4429", "black": "#33292B", "plum": "#6E4A8E", "moss": "#6F8A55", "lilac": "#C9B7E8", "blond": "#E9C978", "red": "#A83A25", "dark": "#4A3125"}.items():
    mat("hair_" + n, c, **T("hair"), tile=.8, bump=.8, spec=.12, power=18)
for n, c in {"light": "#F0C49A", "fair": "#F4D0AE", "tan": "#D9A074", "deep": "#9C6644", "rosy": "#EDB592"}.items():
    mat("skin_" + n, c, spec=.06)
# gems, light, glass
mat("gem_red", "#E0243C", spec=.9, power=80, flat=.6)
mat("gem_blue", "#2E7BFF", spec=.9, power=80, flat=.6)
mat("gem_green", "#25B66A", spec=.9, power=80, flat=.6)
mat("gem_cyan", "#57E3FF", spec=.9, power=80, flat=.8)
mat("flame", "#FFB13B", unlit=True, glow=True, noShadow=True)
mat("flame_core", "#FFF0B0", unlit=True, glow=True, noShadow=True)
mat("wax", "#F6ECD2", spec=.1, flat=.25)
mat("window_warm", "#FFC766", unlit=True, glow=True, noShadow=True)
mat("window_dark", "#2B3A52", spec=.6, power=60)
mat("glass", "#CFEAF2", blend=True, alpha=.35, spec=.9, power=80)
mat("white_flat", "#FFFFFF", unlit=True)
mat("black_flat", "#0C0A0E", unlit=True)
mat("white_plain", "#F6F2E8", spec=.1)
mat("black_plain", "#1B181C", spec=.15)
mat("leafA", "#5E9A3E", spec=.02, flat=.15)
mat("leafB", "#7DB54C", spec=.02, flat=.15)
mat("leafC", "#477F38", spec=.02, flat=.15)
mat("rock", "#9A948A", **T("plaster"), tile=4, bump=1.4)
mat("parchment", "#EAD7AC", **T("plaster"), tile=3, bump=.4)
