"""Stand-in faces until the user sends the real ones. Run: .venv/bin/python shorts/toilet-bully/make_faces.py
noob_bruised (start; no bruises in it now, the name is only the file's), noob_hurt (after the slap), noob_dark (the eyes in the bully's view), noob_smile (in the hallway),
noob_closed and noob_closed_open (eyes shut, the last scene), bully_hurt (the bully being punched). To use the user's faces, put them in faces/ under the same names
(noob_bruised.png, noob_hurt.png, noob_dark.png); build_script.py takes those first. Eyes and mouths come from the user's own face files."""
import os

import numpy as np
from PIL import Image, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "../../assets/faces"); O = os.path.join(H, "stand_in"); os.makedirs(O, exist_ok=True); N = 1024
load = lambda n: Image.open(os.path.join(F, n + ".png")).convert("RGBA").resize((N, N), Image.LANCZOS)


for name, face in (("noob_bruised", "scared"), ("noob_hurt", "shy")):          # clean faces: no bruises (the user, v4)
    f = load(face)
    if face == "shy":                                            # without the pink blush of that face
        a = np.array(f); a[..., 3] = np.where(a[..., :3].max(-1) > 90, 0, a[..., 3]); f = Image.fromarray(a)
    f.save(os.path.join(O, name + ".png"))
    if face == "shy":
        f.save(os.path.join(O, "bully_hurt.png"))                # the bully who gets hit: no bruises
cut = lambda f, a, b: Image.fromarray(np.where((np.arange(N) / N >= a)[:, None, None] & (np.arange(N) / N < b)[:, None, None], np.array(f), 0).astype("uint8"))
load("flat_frown").save(os.path.join(O, "noob_closed.png"))
# cheerful, when he has the other one by the collar: the user's happy eyes and laughing mouth, high enough to clear the scarf
m = cut(load("laugh"), 0.58, 1).transform((N, N), Image.AFFINE, (1.12, 0, -0.06 * N, 0, 1.12, 0.01 * N)); f = cut(load("happy"), 0, 0.58).transform((N, N), Image.AFFINE, (1, 0, 0, 0, 1, 40)); f.alpha_composite(m); f.save(os.path.join(O, "noob_smile.png"))
b = cut(load("flat_frown"), 0, 0.62); b.alpha_composite(cut(load("cool_ooh"), 0.62, 1)); b.save(os.path.join(O, "noob_closed_open.png"))        # eyes shut, lips apart
# dark: only the eyes, glowing; the black itself is on the head (headGradient in build_script.py: black at the top, fading down to his own yellow)
im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); e = np.array(load("evil")); e[N // 2 + 40:, :, 3] = 0; e[..., :3] = 245; e = Image.fromarray(e); g = Image.new("RGBA", (N, N), (255, 60, 50, 0)); g.putalpha(e.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
im.alpha_composite(g); im.alpha_composite(e); im.save(os.path.join(O, "noob_dark.png")); print("ok")
