"""Bearded versions of expression faces for dad: python3 tools/beard_faces.py scared laugh ...
"shocked" is drawn by itself (shocked()). Writes assets/faces/dad_<name>.png: the expression's eyes and mouth over dad's beard (from assets/faces/dad.png, rows
below BEARD_TOP), the whole beard kept; the mouth is simply drawn over it."""
import sys
import numpy as np
from PIL import Image, ImageDraw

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


def shocked():
    """dad_shocked: his jaw drops. His own eyes, the brows up, a wide open mouth in the beard with a skin-coloured lip line round it (black on black would not read)."""
    d = Image.open(FACES + "dad.png").convert("RGBA").resize((1024, 1024), Image.LANCZOS); out = d.copy(); out.paste((0, 0, 0, 0), (0, 0, 1024, 480))
    out.alpha_composite(d.crop((280, 285, 740, 480)), (280, 290)); out.alpha_composite(d.crop((280, 150, 740, 285)), (280, 95)); q = ImageDraw.Draw(out)
    q.ellipse((396, 560, 628, 842), fill="#EAB892"); q.ellipse((414, 578, 610, 824), fill="#3A0C10"); q.ellipse((450, 712, 574, 820), fill="#B8474B"); out.save(FACES + "dad_shocked.png"); print("wrote", FACES + "dad_shocked.png")


if __name__ == "__main__":
    main(sys.argv[1:] or ["scared", "laugh"]) if sys.argv[1:] != ["shocked"] else shocked()
