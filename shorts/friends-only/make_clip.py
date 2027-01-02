"""Cuts the user's screen recording (Roblox Studio, the old safe chat) down to safe_chat.mp4, 1080x1920 at 60 fps:
the cursor goes to the blue bubble, clicks it, and clicks "Friend". Only the game screen is ever shown, without the avatar in the middle; anything outside it would be black. It ends as the list disappears.
Run:  .venv/bin/python shorts/friends-only/make_clip.py "<Screen Recording ....mp4>"    (the recording itself is not in the repo: 49 MB)"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, FPS, SRC_FPS, W, H = os.path.join(HERE, "safe_chat.mp4"), 60, 30, 1080, 1920
GAME = (574, 393, 2296, 1631)                                      # the game screen inside the recording, without Studio's blue border
# the parts kept, in frames of the recording [first, last): waiting and the cursor wandering off to "Questions" are cut; where two parts meet the cursor is in the same place
PARTS = [(60, 150), (221, 236), (249, 260)]
LENGTH = sum(b - a for a, b in PARTS) / SRC_FPS
CLICKS = [(107 - 60) / SRC_FPS, (90 + 15 + 256 - 249) / SRC_FPS]   # the menu opens; "Friend" is clicked and the menu goes
# the view (left, top, width in recording pixels; the height follows from 9:16): the left of the game screen, the bubble and its menu, "Friend".
# The avatar in the middle of the game (x 1365 and up) must never be in it, nor Roblox's own buttons in the top left corner (y 500 and less)
FULL = (574, 510, 630); MENU = (574, 600, 500); FRIEND = (600, 590, 410)
VIEWS = [(0, FULL), (0.20, FULL), (1.20, MENU), (2.45, MENU), (3.15, FRIEND), (99, FRIEND)]


def view(u):
    for (t0, a), (t1, b) in zip(VIEWS, VIEWS[1:]):
        if u < t1:
            x = (u - t0) / (t1 - t0); x = 2 * x * x if x < 0.5 else 1 - 2 * (1 - x) ** 2           # quad in-out
            w = a[2] * (b[2] / a[2]) ** x; s = 0 if a == b else (w - a[2]) / (b[2] - a[2])            # an even zoom towards one point
            return a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, w


if __name__ == "__main__":
    import numpy as np
    from PIL import Image
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", sys.argv[1]], capture_output=True, text=True, check=True).stdout.strip().split("x"))
    first, last = PARTS[0][0], PARTS[-1][1]
    x0, y0, x1, y1 = GAME; gw, gh = x1 - x0, y1 - y0; pad = 950     # black above and below the game screen
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{first / SRC_FPS:.4f}", "-t", f"{(last - first + 3) / SRC_FPS:.4f}", "-i", sys.argv[1], "-vf", f"fps={SRC_FPS},crop={gw}:{gh}:{x0}:{y0}:exact=1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0
    for f in range(first, last):
        raw = dec.stdout.read(gw * gh * 3)
        if len(raw) < gw * gh * 3:
            sys.exit(f"the recording ends at frame {f}")
        if not any(a <= f < b for a, b in PARTS):
            continue
        im = Image.new("RGB", (gw, gh + 2 * pad)); im.paste(Image.fromarray(np.frombuffer(raw, np.uint8).reshape(gh, gw, 3)), (0, pad))
        for _ in range(FPS // SRC_FPS):
            l, t, w = view(n / FPS); h = w * H / W; l -= x0; t += pad - y0
            box = (max(0, l), max(0, t), min(gw, l + w), min(gh + 2 * pad, t + h))
            enc.stdin.write(im.resize((W, H), Image.LANCZOS, box=box).tobytes()); n += 1
    dec.kill(); enc.stdin.close(); enc.wait(); print(f"{OUT}: {n} frames, {n / FPS:.2f} s, clicks at {CLICKS}")
