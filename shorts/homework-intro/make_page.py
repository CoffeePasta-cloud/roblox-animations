"""The kid's homework page: the user's drawing (homework_src.png), cropped in on the written part and turned half
round for the desk mapping. Writes homework.png (900x1200)."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
img = Image.open(os.path.join(HERE, "homework_src.png")).convert("RGB")
img = img.crop((0, 0, 600, 800)).resize((900, 1200), Image.LANCZOS)   # zoomed in: the three problems fill the page
img = img.rotate(180)   # the desk mapping shows the top face turned half round
img.save(os.path.join(HERE, "homework.png"))
