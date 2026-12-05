"""Colour check: does any character change colour during the video?
Usage: python3 tools/color-check.py shorts/<name>/<name>.mp4 shorts/<name>/build/view-check.json shorts/<name>/script.json
Samples each visible character's torso and head pixels (screen positions from --check-view) and lists hue outliers per shot.
"""
import json, subprocess, sys, colorsys, collections
import numpy as np
vid, js = sys.argv[1], sys.argv[2]
R = json.load(open(js)); S = json.load(open(sys.argv[3]))
W, H = 270, 480
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', vid, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
NOOB = {'head': '#F5CD30', 'torso': '#0D69AC'}
def exp(cid, part):
    c = S['characters'][cid].get('colors', {}); return c.get(part, NOOB.get(part, '#F5CD30'))
def hue(rgb):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in rgb]); return h * 360, s, l
samples = collections.defaultdict(list)
for r in R:
    buf = p.stdout.read(W * H * 3)
    if not buf: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    for cid, v in r.get('vis', {}).items():
        for k, part in enumerate(('torso', 'head')):
            if not v[k] or not v[k][2].endswith(part): continue
            x, y = int(v[k][0] * W), int(v[k][1] * H)
            if not (3 <= x < W - 3 and 3 <= y < H - 3): continue
            if part == 'torso' and 0.6 < v[k][1] < 0.74: continue  # caption band
            px = img[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0)
            samples[(cid, part)].append((r['f'], r['shot'], hue(px), px))
bad = []
for (cid, part), L in samples.items():
    eh, es, el = hue(tuple(int(exp(cid, part)[i:i + 2], 16) for i in (1, 3, 5)))
    hs = [h for _, _, (h, s, l), _ in L if s > 0.15]
    med = float(np.median(hs)) if hs else None
    outl = []
    for f, sh, (h, s, l), px in L:
        if med is None or s < 0.15 or l < 0.08: continue
        d = min(abs(h - med), 360 - abs(h - med))
        if d > 30: outl.append((f, sh, round(h), round(s, 2), [int(c) for c in px]))
    print(f"{cid:11} {part:5} expected hue {eh:5.0f}  video median {str(None if med is None else round(med)):>5}  n={len(L):5}  outliers={len(outl)}")
    byshot = collections.defaultdict(list)
    for o in outl: byshot[o[1]].append(o)
    for sh, os_ in byshot.items():
        if len(os_) >= 4: print(f"      shot {sh}: {len(os_)} frames, e.g. frame {os_[len(os_)//2]}")
