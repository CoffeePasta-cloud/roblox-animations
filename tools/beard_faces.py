"""Bearded versions of expression faces for dad: python3 tools/beard_faces.py scared laugh ...
Writes assets/faces/dad_<name>.png: the expression's eyes and mouth over dad's beard (from assets/faces/dad.png, rows
below BEARD_TOP), the whole beard kept; the mouth is simply drawn over it.
python3 tools/beard_faces.py --young neutral talk ... writes assets/faces/young_<name>.png: dad in his school days, no beard:
his own angry brows and eyes with the other face's mouth."""
import sys
import numpy as np
from PIL import Image

FACES = "assets/faces/"
BEARD_TOP = 240   # dad.png (512 px): brows + eyes above this row, beard below


def main(names):
    dad = Image.open(FACES + "dad.png").convert("RGBA")
    beard = np.array(dad)
    beard[:BEARD_TOP, :, 3] = 0
    for n in names:
        ex = Image.open(FACES + n + ".png").convert("RGBA").resize(dad.size)
        e = np.array(ex)
        out = Image.alpha_composite(Image.fromarray(beard), ex)
        out.save(FACES + "dad_" + n + ".png")
        print("wrote", FACES + "dad_" + n + ".png")


def young(names):
    dad = np.array(Image.open(FACES + "dad.png").convert("RGBA")); dad[BEARD_TOP:, :, 3] = 0
    for n in names:
        m = np.array(Image.open(FACES + n + ".png").convert("RGBA").resize((dad.shape[1], dad.shape[0]))); m[:262, :, 3] = 0
        Image.alpha_composite(Image.fromarray(dad), Image.fromarray(m)).save(FACES + "young_" + n + ".png"); print("wrote", FACES + "young_" + n + ".png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--young"]:
        sys.exit(young(sys.argv[2:]))
    main(sys.argv[1:] or ["scared", "laugh"])
