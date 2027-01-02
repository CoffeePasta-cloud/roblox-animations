"""Cuts the user's second screen recording (the guest's view) down to kick.mp4, 1080x1920 at 60 fps, the end of the short:
the guest stands in front of the noob, zoom on the noob's head as "/kick Guest 1337" pops up over it, then the "Disconnected" box.
Left out: joining and walking up, the wait before the box, closing it and the empty map after it. The box fills the screen, then it fades to black.
"Studio" is painted out of the title of the box.
Run:  .venv/bin/python shorts/friends-only/make_kick_clip.py "<Screen_Recording ....mp4>"    (the recording itself is not in the repo)"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, FPS, SRC_FPS, W, H = os.path.join(HERE, "kick.mp4"), 60, 30, 1080, 1920
PARTS = [(232, 294), (318, 426)]                                   # frames of the recording [first, last)
LENGTH = sum(b - a for a, b in PARTS) / SRC_FPS
BUBBLE = (250 - 232) / SRC_FPS                                     # the chat bubble pops up
BOX = (294 - 232) / SRC_FPS                                        # the "Disconnected" box is there
# the view (left, top, width in recording pixels; the height follows from 9:16). Roblox's buttons in the top left corner (x < 320, y < 100) stay out
BOTH = (660, 110, 600); HEAD = (787, 200, 400); BOX0 = (440.5, 0.2, 686); BOX1 = BOX0     # the box fills the screen: no black above or below
FADE = 0.9                                                         # fades to black at the very end (s)
VIEWS = [(0, BOTH), (0.08, BOTH), (0.62, HEAD), (BOX, HEAD), (BOX, BOX0), (LENGTH, BOX1), (99, BOX1)]


def view(u):
    for (t0, a), (t1, b) in zip(VIEWS, VIEWS[1:]):
        if u < t1 - 1e-6:
            x = (u - t0) / (t1 - t0); x = 2 * x * x if x < 0.5 else 1 - 2 * (1 - x) ** 2           # quad in-out
            w = a[2] * (b[2] / a[2]) ** x; s = 0 if a[2] == b[2] else (w - a[2]) / (b[2] - a[2])
            return a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, w


if __name__ == "__main__":
    import numpy as np
    from PIL import Image
    gw, gh, pad = 1696, 1220, 200
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-vf", f"fps={SRC_FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0
    for f in range(PARTS[-1][1]):
        raw = dec.stdout.read(gw * gh * 3)
        if len(raw) < gw * gh * 3:
            sys.exit(f"the recording ends at frame {f}")
        if not any(a <= f < b for a, b in PARTS):
            continue
        im = Image.new("RGB", (gw, gh + 2 * pad)); im.paste(Image.fromarray(np.frombuffer(raw, np.uint8).reshape(gh, gw, 3)), (0, pad))
        if f >= PARTS[1][0]:                                       # the box's title reads "Roblox", not "RobloxStudio" (the user's wish): the bar's own colour over the rest
            im.paste((241, 242, 247), (562 if f < 320 else 561, pad + 336, 634, pad + 367))
        for _ in range(FPS // SRC_FPS):
            l, t, w = view(n / FPS); t += pad
            out = im.resize((W, H), Image.LANCZOS, box=(l, t, l + w, t + w * H / W)); k = min(1, max(0, (LENGTH - 0.1 - n / FPS) / (FADE - 0.1)))
            enc.stdin.write((out if k == 1 else out.point(lambda p: round(p * k))).tobytes()); n += 1
    dec.kill(); enc.stdin.close(); enc.wait(); print(f"{OUT}: {n} frames, {n / FPS:.2f} s, bubble {BUBBLE:.2f}, box {BOX:.2f}")
