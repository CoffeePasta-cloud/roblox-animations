#!/usr/bin/env python3
"""Split each expression face into an eyes layer and a mouth layer, so they can be mixed and matched.

assets/faces/<name>.png (and assets/face.png as "smile") -> assets/faces/eyes/<name>.png and
assets/faces/mouths/<name>.png. Each layer keeps the full 512x512 canvas and the drawing's own place on it, so
any eyes go with any mouth. The cut is the middle of the widest empty band of rows between the two.
Run again after adding a face: python3 tools/split-faces.py
"""
import glob, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..', 'assets')
srcs = {'smile': os.path.join(ROOT, 'face.png')}
for f in sorted(glob.glob(os.path.join(ROOT, 'faces', '*.png'))):
    srcs[os.path.splitext(os.path.basename(f))[0]] = f
for d in ('eyes', 'mouths'):
    os.makedirs(os.path.join(ROOT, 'faces', d), exist_ok=True)
for name, f in srcs.items():
    im = Image.open(f).convert('RGBA'); a = im.getchannel('A'); w, h = im.size
    x0, y0, x1, y1 = a.getbbox()
    filled = [any(a.getpixel((x, y)) > 16 for x in range(x0, x1)) for y in range(h)]
    best, run, cut = 0, 0, (y0 + y1) // 2
    for y in range(y0 + int((y1 - y0) * 0.2), y0 + int((y1 - y0) * 0.85)):
        run = 0 if filled[y] else run + 1
        if run > best: best, cut = run, y - run // 2
    eyes, mouth = im.copy(), im.copy()
    clear = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    eyes.paste(clear.crop((0, cut, w, h)), (0, cut)); mouth.paste(clear.crop((0, 0, w, cut)), (0, 0))
    eyes.save(os.path.join(ROOT, 'faces', 'eyes', name + '.png')); mouth.save(os.path.join(ROOT, 'faces', 'mouths', name + '.png'))
    print(f'{name}: cut at row {cut} (gap {best})')
