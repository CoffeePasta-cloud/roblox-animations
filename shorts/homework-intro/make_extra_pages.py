"""Extra sheets on the dining table: a page of worked middle-school problems (extra_page.png) and a lined page with a few
lines started (lined_page.png). The brother's own homework is the user's photo (bro_homework.png)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "PatrickHand.ttf")
W, H, STEP, TOP = 900, 1200, 64, 70
img = Image.new("RGB", (W, H), "#FBF8EE")
d = ImageDraw.Draw(img)
for y in range(TOP + STEP - 8, H, STEP):               # blue ruled lines
    d.line([(0, y), (W, y)], fill="#9EC3E6", width=3)
d.line([(96, 0), (96, H)], fill="#E58A8A", width=4)    # red margin
f = ImageFont.truetype(FONT, 47)
ink = "#2A2A3A"
rows = [
    "1)  3x + 7 = 22,  3x = 15,  x = 5",
    "2)  2(x − 4) = 10,  x − 4 = 5,  x = 9",
    "3)  5x − 3 = 2x + 9,  3x = 12,  x = 4",
    "4)  3/4 + 2/3 = 9/12 + 8/12 = 17/12",
    "5)  25% of 80 = 0.25 × 80 = 20",
    "6)  (−6) × 4 + 15 = −24 + 15 = −9",
    "7)  2³ + 4² = 8 + 16 = 24",
    "8)  √49 + √36 = 7 + 6 = 13",
    "9)  A = ½ × b × h = ½ × 8 × 6 = 24 cm²",
    "10) C = 2πr = 2 × 3.14 × 5 = 31.4 cm",
    "11) 3 : 5, total 40,  15 : 25",
    "12) x/3 = 7,  x = 21",
    "13) y = 2x + 1:  (0, 1) (1, 3) (2, 5)",
    "14) 0.75 = 3/4 = 75%",
    "15) 4(2a + 3) − 5a = 3a + 12",
    "16) 1.2 × 0.5 = 0.6     7/8 − 1/4 = 5/8",
    "17) 120 km in 2 h,  60 km/h",
    "18) 15% off $40:  40 − 6 = $34",
]
for i, r in enumerate(rows):
    d.text((112, TOP + i * STEP - 60), r, font=f, fill=ink)
img = img.rotate(180)   # same mapping as the kid's page
img.save(os.path.join(HERE, "extra_page.png"))
# a lined sheet with only a few lines written
img2 = Image.new("RGB", (W, H), "#FBF8EE"); d2 = ImageDraw.Draw(img2)
for y in range(TOP + STEP - 8, H, STEP):
    d2.line([(0, y), (W, y)], fill="#9EC3E6", width=3)
d2.line([(96, 0), (96, H)], fill="#E58A8A", width=4)
for i, r in enumerate(["Ex. 4B", "1)  7x − 2 = 3x + 10,  4x = 12,  x = 3", "2)  (x − 3)(x + 5) = x² + 2x − 15", "3)  2/5 of 45 = 18"]):
    d2.text((112, TOP + i * STEP - 60), r, font=f, fill="#2A2A3A")
img2.rotate(180).save(os.path.join(HERE, "lined_page.png"))
print("extra_page.png lined_page.png")
