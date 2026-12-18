"""Paints tex/w_note.png: the sticky note on the workshop endoskeleton's bear head (system Python with Pillow)."""
from PIL import Image, ImageDraw, ImageFont
im = Image.new("RGB", (256, 210), (250, 226, 110)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 255, 34), fill=(238, 208, 86))
try: f = ImageFont.truetype("C:/Windows/Fonts/comicbd.ttf", 30)
except OSError: f = ImageFont.load_default()
for i, t in enumerate(("scrapped for", "copyright", "issues", "- will")): d.text((14, 44 + i * 40), t, font=f, fill=(60, 50, 140))
im.save("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/w_note.png")
