"""Welcome cardboard standee art: composes the four cartoon characters onto a western false-front board.
python make_welcome_sign.py  (needs Godot for SVG->PNG; see render step in the chat). Outputs welcome_front.png / welcome_back.png."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GODOT = "C:/Users/antho/Desktop/Godot_v4.7.2-stable_win64.exe"
os.chdir(HERE)
sys.path.insert(0, os.path.join(ROOT, "art", "cast_hb"))
import make_hb_cast as hb               # the Yogi Bear / Hanna-Barbera cast (replaces the v3 glossy mascots)
hb.SHADOW = False                        # the big board gets one cardboard foot in 3D

names = ["barnaby", "sally", "hank", "ricky"]
CS = 1.4                                 # render scale of the 500x720 character canvas
pairs = []
for n in names:
    open(f"_char_{n}.svg", "w", encoding="utf-8").write(hb.svg_char(n))
    pairs += [f"{HERE}/_char_{n}.svg", f"{HERE}/_char_{n}.png"]
open("_multi.gd", "w").write('''extends SceneTree
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(0, a.size(), 2):
		var img := Image.new()
		img.load_svg_from_string(FileAccess.get_file_as_string(a[i]), %s)
		img.save_png(a[i + 1])
	quit()
''' % CS)
subprocess.run([GODOT, "--headless", "--path", ROOT, "--script", "res://art/cutouts/_multi.gd", "--"] + pairs, check=True, capture_output=True)

W, H, SS = 2600, 2100, 2
FONT = os.path.join(ROOT, "assets/fonts/Rye-Regular.ttf")

def S(v): return int(v * SS)
board = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(board)
INK = (43, 26, 47, 255)
RED = (184, 62, 52, 255); DRED = (140, 40, 36, 255); CREAM = (250, 236, 200, 255); WOOD = (196, 140, 80, 255); DWOOD = (120, 76, 40, 255)

# false-front facade with stepped, scalloped top
top = [(120, 1000), (120, 470), (420, 470), (420, 380), (760, 380), (760, 260), (900, 260), (900, 150), (1700, 150), (1700, 260), (1840, 260),
       (1840, 380), (2180, 380), (2180, 470), (2480, 470), (2480, 1000)]
poly = [(S(x), S(y)) for x, y in top] + [(S(2480), S(2000)), (S(120), S(2000))]
d.polygon(poly, fill=RED)
d.line(poly + [poly[0]], fill=INK, width=S(10), joint="curve")
for y in range(560, 2000, 90):                                   # plank seams
    d.line([(S(130), S(y)), (S(2470), S(y))], fill=DRED, width=S(5))
for (x0, y0, x1) in ((420, 470, 760), (1840, 470, 2180)):        # cream cornice trims
    d.rectangle([S(x0 - 30), S(y0 - 14), S(x1 + 30), S(y0 + 26)], fill=CREAM, outline=INK, width=S(6))
d.rectangle([S(100), S(1000), S(2500), S(1040)], fill=CREAM, outline=INK, width=S(6))

# sign banner
bx0, by0, bx1, by1 = 260, 420, 2340, 940
d.rounded_rectangle([S(bx0 + 14), S(by0 + 18), S(bx1 + 14), S(by1 + 18)], radius=S(46), fill=(0, 0, 0, 70))
d.rounded_rectangle([S(bx0), S(by0), S(bx1), S(by1)], radius=S(46), fill=(74, 34, 24, 255), outline=INK, width=S(10))
d.rounded_rectangle([S(bx0 + 26), S(by0 + 26), S(bx1 - 26), S(by1 - 26)], radius=S(30), outline=CREAM, width=S(10))
for k in range(0, 26):                                            # marquee bulbs round the banner
    x = bx0 + 70 + k * ((bx1 - bx0 - 140) / 25)
    for y in (by0 + 6, by1 - 6):
        d.ellipse([S(x - 13), S(y - 13), S(x + 13), S(y + 13)], fill=(255, 226, 120, 255), outline=INK, width=S(4))

# WELCOME in Rye, fitted to the banner
text = "WELCOME"
size = 360
while True:
    f = ImageFont.truetype(FONT, S(size))
    box = d.textbbox((0, 0), text, font=f, stroke_width=S(14))
    if box[2] - box[0] <= S(1780) or size < 100: break
    size -= 10
tw, th = box[2] - box[0], box[3] - box[1]
cx, cy = S(1300), S((by0 + by1) / 2 + 4)
tx, ty = cx - tw // 2 - box[0], cy - th // 2 - box[1]
d.text((tx + S(12), ty + S(14)), text, font=f, fill=(150, 30, 28, 255), stroke_width=S(14), stroke_fill=(150, 30, 28, 255))
d.text((tx, ty), text, font=f, fill=(247, 210, 96, 255), stroke_width=S(14), stroke_fill=INK)
d.text((tx, ty - S(6)), text, font=f, fill=(255, 232, 140, 255))
def star(x, y, r, fill=(247, 210, 96, 255)):
    import math
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((S(x + rr * math.cos(a)), S(y + rr * math.sin(a))))
    d.polygon(pts, fill=fill, outline=INK)
for x, y, r in ((330, 700, 40), (2270, 700, 40), (1300, 330, 50)):
    star(x, y, r)

# boardwalk
d.rounded_rectangle([S(60), S(1930), S(2540), S(2070)], radius=S(26), fill=WOOD, outline=INK, width=S(10))
for x in range(150, 2540, 190):
    d.line([(S(x), S(1936)), (S(x), S(2064))], fill=DWOOD, width=S(5))
board = board.resize((W, H), Image.LANCZOS)

# characters: the canvas is 500 wide with the feet on y=690, so centre x=250
slots = {"barnaby": 400, "sally": 985, "hank": 1610, "ricky": 2200}
for n in names:
    im = Image.open(f"_char_{n}.png").convert("RGBA")
    board.alpha_composite(im, (slots[n] - int(250 * CS), 1985 - int(690 * CS)))

# die-cut: cream border around everything
alpha = board.split()[3]
pad = Image.new("L", alpha.size, 0)
pad.paste(alpha, (0, 0))
dil = pad.filter(ImageFilter.MaxFilter(3))
big = pad.filter(ImageFilter.GaussianBlur(26)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(2))
edge = Image.new("RGBA", board.size, (216, 196, 160, 255)); edge.putalpha(big)
edge_in = pad.filter(ImageFilter.GaussianBlur(20)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(2))
cut = Image.new("RGBA", board.size, (255, 250, 240, 255)); cut.putalpha(edge_in)
out = Image.new("RGBA", board.size, (0, 0, 0, 0))
out.alpha_composite(edge); out.alpha_composite(cut); out.alpha_composite(board)
out.save("welcome_front.png")

# cardboard back: kraft with corrugation stripes, same silhouette
back = Image.new("RGBA", board.size, (186, 140, 90, 255))
bd = ImageDraw.Draw(back)
for x in range(0, W, 14):
    bd.line([(x, 0), (x, H)], fill=(170, 124, 78, 255), width=5)
for k in range(0, 40):
    bd.ellipse([(k * 137) % W, (k * 211) % H, (k * 137) % W + 60, (k * 211) % H + 40], outline=(160, 116, 72, 255))
back.putalpha(big)
back.save("welcome_back.png")
for n in names:
    os.remove(f"_char_{n}.svg"); os.remove(f"_char_{n}.png")
os.remove("_multi.gd")
print("done", out.size)
