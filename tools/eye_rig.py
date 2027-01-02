"""Cut the black pupils out of a face picture so they can move: python3 tools/eye_rig.py <face name> ...
The picture needs white eyes and a flat upper lid. Writes assets/faces/rig/<name>_{base,pupil,open}.png (the face with empty white eyes, the whole
pupils, the eye openings) and lists the face in assets/faces/rig/rig.json. In the engine: pose values pupilX (+ = the character's left) and pupilY (up), 1 = half an eye wide."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/faces"); os.makedirs(D + "/rig", exist_ok=True)
J = D + "/rig/rig.json"; rig = json.load(open(J)) if os.path.exists(J) else {}
for name in sys.argv[1:]:
    a = np.array(Image.open(f"{D}/{name}.png").convert("RGBA")); h, w = a.shape[:2]; lum = a[..., :3].mean(2); al = a[..., 3]
    white = (al > 128) & (lum > 170); dark = (al > 60) & ~white
    lab, n = nd.label(white); keep = [i for i in range(1, n + 1) if (lab == i).sum() > 150]; white = np.isin(lab, keep)
    lid = int(np.where(white.sum(1) > 20)[0].min())                  # the first white row: the lower edge of the lid
    below = dark.copy(); below[:lid + 1] = False; below[int(h * .68):] = False
    lab, n = nd.label(below); pupil = np.zeros((h, w), bool); opening = nd.binary_dilation(white, iterations=2); spans = []
    for i in range(1, n + 1):                                        # a pupil hangs from the lid, is wide, and has white beside it; lashes are at the outer side
        m = lab == i; ys, xs = np.where(m)
        if len(xs) > 1500 and m[lid + 1:lid + 4].any() and m.sum() / ((np.ptp(xs) + 1) * (np.ptp(ys) + 1)) > .6: pupil |= m; spans.append((xs.min(), xs.max(), ys.max()))
    assert len(spans) == 2, (name, spans)
    open_ = nd.binary_closing(np.pad(pupil | white, 9), iterations=4)[9:-9, 9:-9]; open_[:lid] = False
    whole = pupil.copy(); k = min(lid, h - lid - 2); whole[lid - k + 1:lid + 1] |= pupil[lid + 1:lid + 1 + k][::-1]; whole[lid] |= pupil[lid + 1]   # the half behind the lid: a mirror image
    soft = lambda m, r=.8: Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))
    base = a.copy(); fill = nd.binary_dilation(pupil, iterations=3) & open_; fill[:lid + 1] = False; base[fill] = [255, 255, 255, 255]
    Image.fromarray(base).save(f"{D}/rig/{name}_base.png")
    p = np.zeros_like(a); p[..., 3] = np.array(soft(whole)); Image.fromarray(p).save(f"{D}/rig/{name}_pupil.png")
    o = np.zeros_like(a); o[..., 3] = np.array(soft(open_)); o[:lid - 1, :, 3] = 0; o[lid - 1:lid + 2, :, 3] = np.maximum(o[lid - 1:lid + 2, :, 3], (open_[lid + 3] * 255)[None]); Image.fromarray(o).save(f"{D}/rig/{name}_open.png")
    ys, xs = np.where(open_[:, :w // 2]); rig[name] = {"half": int(np.ptp(xs) // 2)}; print(name, "lid", lid, "pupils", spans, rig[name])
json.dump(rig, open(J, "w"), indent=1)
