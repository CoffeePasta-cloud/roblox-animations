"""TV remote: python3 tools/make_remote.py -> assets/props/remote.glb. 0.52 x 0.2 x 1.5 studs, origin in the middle, front (the end that points at the TV)
+z, buttons on +y: rounded black body, silver rim, red power button, number pad, four coloured keys."""
import io
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_slipper import Part, write_glb  # noqa: E402

W, H, L = 0.52, 0.20, 1.5


def png(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


def top():
    s = 400; w, h = int(W * s), int(L * s); k = 4; im = Image.new("RGB", (w * k, h * k), "#1D1E24"); d = ImageDraw.Draw(im)
    c = lambda x, y, r, col: d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=col)
    d.rounded_rectangle([12 * k, 12 * k, (w - 12) * k, (h - 12) * k], 36 * k, outline="#3A3C46", width=5 * k)
    c(48, 62, 25, "#7A0E12"); c(48, 62, 21, "#FF2B2B")                        # power
    c(160, 62, 17, "#8D93A3")
    c(w / 2, 180, 66, "#565B6B"); c(w / 2, 180, 60, "#2F323D"); c(w / 2, 180, 27, "#D7DBE6")     # ring + OK
    for a in range(4):
        x, y = w / 2 + 43 * math.cos(a * math.pi / 2), 180 + 43 * math.sin(a * math.pi / 2); c(x, y, 5, "#D7DBE6")
    for r in range(4):
        for q in range(3):
            d.rounded_rectangle([(27 + q * 54) * k, (276 + r * 48) * k, (27 + q * 54 + 44) * k, (276 + r * 48 + 32) * k], 9 * k, fill="#E4E7EF")
    for i, col in enumerate(("#FF4141", "#38C96B", "#FFD23C", "#3E8BFF")):
        d.rounded_rectangle([(20 + i * 43) * k, 482 * k, (20 + i * 43 + 34) * k, 508 * k], 8 * k, fill=col)
    d.rounded_rectangle([70 * k, 540 * k, (w - 70) * k, 552 * k], 5 * k, fill="#5E6373")
    return im.resize((w, h), Image.LANCZOS)


def outline(inset, r=0.13, n=6):
    x, z = W / 2 - inset, L / 2 - inset; r = max(0.02, r - inset); P = []
    for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
        for i in range(n + 1):
            a = (a0 + i / n) * math.pi / 2; P.append((sx * (x - r) + r * math.cos(a), sz * (z - r) + r * math.sin(a)))
    return P


def main():
    side, face, rim = Part(), Part(), Part()
    rings = [(-H / 2, 0.05), (-H / 2 + 0.05, 0.0), (H / 2 - 0.06, 0.0)]; n = len(outline(0))

    def wall(part, a, b):
        A, Bq = outline(a[1]), outline(b[1])
        for i in range(n):
            j = (i + 1) % n; q = [part.add([x, y, z], [0.5, 0.5]) for x, y, z in ((A[i][0], a[0], A[i][1]), (Bq[i][0], b[0], Bq[i][1]), (Bq[j][0], b[0], Bq[j][1]), (A[j][0], a[0], A[j][1]))]
            part.quad(q[0], q[3], q[2], q[1])
    for a, b in zip(rings, rings[1:]):
        wall(side, a, b)
    wall(rim, (H / 2 - 0.06, 0.0), (H / 2 - 0.01, 0.015)); wall(rim, (H / 2 - 0.01, 0.015), (H / 2, 0.035))

    def cap(part, y, inset, up):
        P = outline(inset); uv = lambda x, z: [0.5 - x / W, 0.5 - z / L]
        c = part.add([0, y, 0], [0.5, 0.5]); v = [part.add([x, y, z], uv(x, z)) for x, z in P]
        for i in range(n):
            j = (i + 1) % n; part.I += [c, v[j], v[i]] if up else [c, v[i], v[j]]
    cap(face, H / 2, 0.035, True); cap(side, -H / 2, 0.05, False)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "props", "remote.glb")
    tex = (png(Image.new("RGB", (8, 8), "#26272E")), png(Image.new("RGB", (8, 8), "#A9AFBD")), png(top()))
    write_glb(out, [(q, t, q.P, q.normals()) for q, t in zip((side, rim, face), tex)]); print("wrote", out)


main()
