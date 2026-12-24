"""The old photo of young grandpa, from the scene itself (after build_script.py --photo): sepia, faded, white border with a crease."""
import os
import random
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "build", "photo")
t = open(os.path.join(D, "build", "t.txt")).read()
subprocess.run(["node", os.path.join(HERE, "..", "..", "scripts", "render.mjs"), D, "--draft", "--still", t], check=True)
im = Image.open(os.path.join(D, "build", f"still_{t}.jpg")).convert("RGB")
w = 1080; h = int(w * 1.24); cy = 900
im = im.crop((0, cy - h // 2, w, cy + h // 2)).resize((880, 1091), Image.LANCZOS)
g = ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(1.12)
s = ImageOps.colorize(g, "#2E1C10", "#FBEBCB", mid="#A9825A").filter(ImageFilter.GaussianBlur(0.8))
v = Image.new("L", s.size, 0); ImageDraw.Draw(v).ellipse([-160, -160, s.width + 160, s.height + 160], fill=255); v = v.filter(ImageFilter.GaussianBlur(120))
s = Image.composite(s, ImageEnhance.Brightness(s).enhance(0.62), v)
card = Image.new("RGB", (1000, 1240), "#F3E9D2"); card.paste(s, (60, 60)); d = ImageDraw.Draw(card, "RGBA")
random.seed(4)
for _ in range(60):
    x, y = random.randrange(1000), random.randrange(1240); r = random.randrange(1, 5); d.ellipse([x, y, x + r, y + r], fill=(255, 246, 224, 130))
d.line([(1000, 960), (905, 1070), (830, 1240)], fill=(255, 250, 235, 170), width=4); d.line([(1000, 966), (909, 1076), (836, 1240)], fill=(90, 60, 35, 90), width=3)
card.save(os.path.join(HERE, "photo.png")); print("photo.png")
