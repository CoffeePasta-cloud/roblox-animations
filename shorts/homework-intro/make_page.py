"""Draws the kid's math homework notebook page (lined paper, handwriting) -> homework.png (portrait, 900x1200)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "PatrickHand.ttf")
W, H = 900, 1200
img = Image.new("RGB", (W, H), "#FBF8EE")
d = ImageDraw.Draw(img)
for y in range(190, H - 30, 62):                       # blue ruled lines
    d.line([(0, y), (W, y)], fill="#9EC3E6", width=3)
d.line([(110, 0), (110, H)], fill="#E58A8A", width=4)  # red margin
for y in range(60, H, 150):                            # punched holes
    d.ellipse([22, y, 62, y + 40], fill="#D9D3C4")

head = ImageFont.truetype(FONT, 78)
f = ImageFont.truetype(FONT, 72)
small = ImageFont.truetype(FONT, 44)
ink, pencil = "#22306B", "#4A4A4A"
d.text((140, 62), "Math Homework", font=head, fill=ink)
d.text((640, 90), "Page 12", font=small, fill=ink)
d.line([(140, 150), (585, 150)], fill=ink, width=4)

# answers he knew; the ones he got stuck on have a scribbled-out try and a "?"
rows = [("1)", "6 × 7 =", "42"), ("2)", "8 × 4 =", "32"), ("3)", "63 ÷ 9 =", "?"), ("4)", "9 × 3 =", "27"),
        ("5)", "72 ÷ 8 =", "?"), ("6)", "7 × 8 =", "?"), ("7)", "36 ÷ 6 =", ""), ("8)", "12 × 12 =", "")]
y = 230
for n, q, a in rows:
    d.text((135, y), n, font=f, fill=pencil)
    d.text((215, y), q, font=f, fill=pencil)
    x = 240 + d.textlength(q, font=f)
    if a == "?":
        for k in range(6):                                  # scribbled-out attempt
            d.line([(x + k * 18, y + 66), (x + 30 + k * 18, y + 12)], fill=pencil, width=5)
        d.line([(x - 4, y + 40), (x + 130, y + 36)], fill=pencil, width=5)
        d.text((x + 150, y - 4), "?", font=head, fill=pencil)
    elif a:
        d.text((x - 5, y), a, font=f, fill=pencil)
    else:
        d.line([(x, y + 66), (x + 110, y + 66)], fill=pencil, width=4)
    y += 124
img = img.rotate(180)   # the desk mapping shows the top face turned half round
img.save(os.path.join(HERE, "homework.png"))
print("homework.png")
