"""Break room posters, notice boards, clock face, vending-machine front and locker name plates (Pillow only).
python art/breakroom/make_breakroom_art.py   -> blender/barn/tex/br_*.png (alley_breakroom.py loads them).
The four mascots are cropped from assets/alley/welcome_front.png (the standee art)."""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "blender", "barn", "tex")
os.makedirs(OUT, exist_ok=True)
RYE = os.path.join(ROOT, "assets", "fonts", "Rye-Regular.ttf")
WIN = "C:/Windows/Fonts/"
rng = random.Random(1983)

def font(path, size): return ImageFont.truetype(path, size)
def rye(s): return font(RYE, s)
def impact(s): return font(WIN + "impact.ttf", s)
def typew(s, bold=False): return font(WIN + ("courbd.ttf" if bold else "cour.ttf"), s)
def hand(s, bold=False): return font(WIN + ("comicbd.ttf" if bold else "comic.ttf"), s)
def sans(s, bold=False): return font(WIN + ("arialbd.ttf" if bold else "arial.ttf"), s)

CREAM, RED, DARK, GOLD, BROWN = (238, 228, 200), (170, 36, 34), (46, 28, 22), (226, 176, 60), (92, 54, 30)

def centered(d, y, text, f, fill, w, shadow=None):
    bb = d.textbbox((0, 0), text, font=f); x = (w - (bb[2] - bb[0])) / 2 - bb[0]
    if shadow: d.text((x + shadow[0], y + shadow[1]), text, font=f, fill=shadow[2])
    d.text((x, y), text, font=f, fill=fill)

def age(im, amount=0.5, tone=(120, 100, 60)):
    """Paper wear: faint grain, soft edge darkening and a few creases, so a print does not look like a clean vector."""
    im = im.convert("RGB"); w, h = im.size
    grain = Image.effect_noise((w, h), 26).convert("RGB")
    im = ImageChops.blend(im, ImageChops.multiply(im, ImageChops.blend(Image.new("RGB", (w, h), (255, 255, 255)), grain, 0.25)), amount)
    edge = Image.new("L", (w, h), 0); ImageDraw.Draw(edge).rectangle((0, 0, w - 1, h - 1), outline=255, width=max(4, w // 40))
    edge = edge.filter(ImageFilter.GaussianBlur(w // 22))
    im = Image.composite(Image.new("RGB", (w, h), tone), im, edge.point(lambda v: int(v * 0.35 * amount)))
    d = ImageDraw.Draw(im)
    for _ in range(3):
        x0 = rng.randint(0, w); d.line((x0, 0, x0 + rng.randint(-30, 30), h), fill=tuple(int(c * 0.9) for c in (255, 250, 235)), width=1)
    return im

def save(im, name): im.convert("RGB").save(os.path.join(OUT, f"br_{name}.png")); print("br_" + name, im.size)

# ---------------- the mascots, cropped from the standee art ----------------
WF = Image.open(os.path.join(ROOT, "assets", "alley", "welcome_front.png")).convert("RGBA")
CROPS = {"barnaby": (100, 960, 700, 1960), "sally": (720, 940, 1280, 1960), "hank": (1300, 960, 1920, 1960), "ricky": (1920, 900, 2500, 1960)}
def mascot(name):
    return WF.crop(CROPS[name])

# ---------------- 1. "Meet the gang" poster ----------------
def gang():
    W, H = 1100, 680
    im = Image.new("RGB", (W, H), (150, 30, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 44): d.line((x, 0, x, H), fill=(132, 24, 26), width=3)
    d.rectangle((14, 14, W - 15, H - 15), outline=GOLD, width=6)
    centered(d, 26, "MEET THE GANG!", rye(96), (252, 232, 150), W, (4, 5, (60, 8, 10)))
    centered(d, 134, "at Barnaby's Bowling Barn", rye(34), CREAM, W)
    xs = [60, 330, 600, 860]
    for name, x in zip(("barnaby", "sally", "hank", "ricky"), xs):
        m = mascot(name); sc = 470 / m.height; m = m.resize((int(m.width * sc), 470), Image.LANCZOS)
        im.paste(m, (x - 10 + (230 - m.width) // 2, 190), m)
    d.rectangle((14, 636, W - 15, 666), fill=BROWN)
    centered(d, 636, "YEE-HAW!  Every game's a ball!", sans(24, True), CREAM, W)
    save(age(im, 0.45), "gang")
gang()

# ---------------- 2. Employee of the month ----------------
def eotm():
    W, H = 480, 640
    im = Image.new("RGB", (W, H), (250, 244, 224)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), fill=(38, 30, 24))                       # frame
    d.rectangle((18, 18, W - 19, H - 19), fill=(246, 238, 212))
    d.rectangle((28, 28, W - 29, H - 29), outline=GOLD, width=4)
    centered(d, 44, "EMPLOYEE", rye(58), RED, W); centered(d, 100, "OF THE MONTH", rye(40), RED, W)
    d.rectangle((90, 168, W - 91, 470), fill=(120, 150, 190)); d.rectangle((90, 168, W - 91, 470), outline=DARK, width=5)
    m = mascot("sally"); sc = 290 / m.height; m = m.resize((int(m.width * sc), 290), Image.LANCZOS)
    d.rectangle((96, 174, W - 97, 464), fill=(196, 62, 58)); im.paste(m, ((W - m.width) // 2, 176), m)
    d.rectangle((120, 486, W - 121, 540), fill=(30, 30, 34), outline=GOLD, width=3)
    centered(d, 494, "SALLY", impact(40), GOLD, W)
    centered(d, 542, "Always smiling. Never late.", hand(20), DARK, W)
    centered(d, 568, "Never clocks out.", hand(20), (120, 20, 20), W)
    for k in range(5):
        x = 100 + k * 70; d.polygon([(x + 17 * math.cos(math.radians(a * 36 - 90)) * (1 if a % 2 == 0 else 0.45),
                                      612 + 17 * math.sin(math.radians(a * 36 - 90)) * (1 if a % 2 == 0 else 0.45)) for a in range(10)], fill=GOLD)
    save(age(im, 0.35), "eotm")
eotm()

# ---------------- 3. Wash your hands ----------------
def handwash():
    W, H = 480, 680
    im = Image.new("RGB", (W, H), (236, 244, 248)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 112), fill=(28, 96, 156))
    centered(d, 8, "EMPLOYEES MUST", impact(44), (255, 255, 255), W); centered(d, 56, "WASH HANDS", impact(54), (250, 220, 90), W)
    steps = ["WET", "SOAP", "SCRUB 20 SEC.", "RINSE", "DRY"]
    for i, s in enumerate(steps):
        y = 134 + i * 96
        d.ellipse((28, y, 92, y + 64), fill=(28, 96, 156)); centered(d, y + 6, "", impact(1), "white", 1)
        d.text((60 - d.textlength(str(i + 1), font=impact(42)) / 2, y + 6), str(i + 1), font=impact(42), fill="white")
        d.text((112, y + 12), s, font=sans(32, True), fill=(30, 40, 60))
        cx, cy = 410, y + 32                                                   # a little drop / bubble pictogram
        if i == 0:
            d.polygon([(cx, cy - 26), (cx - 18, cy + 8), (cx + 18, cy + 8)], fill=(70, 150, 220)); d.ellipse((cx - 18, cy - 8, cx + 18, cy + 28), fill=(70, 150, 220))
        elif i == 1:
            for dx, dy, r in ((-14, 8, 16), (10, -6, 12), (14, 16, 9)): d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), outline=(70, 150, 220), width=4)
        elif i == 2:
            for k in range(4): d.arc((cx - 28 + k * 4, cy - 20, cx + 28 - k * 4, cy + 22), 200, 340, fill=(70, 150, 220), width=4)
        elif i == 3:
            for k in range(3): d.line((cx - 20 + k * 20, cy - 24, cx - 26 + k * 20, cy + 24), fill=(70, 150, 220), width=5)
        else:
            d.rectangle((cx - 26, cy - 18, cx + 26, cy + 18), fill=(250, 250, 250), outline=(70, 150, 220), width=4)
    centered(d, 624, "Health Dept. notice no. 82-117", sans(18), (90, 100, 120), W)
    save(age(im, 0.35, (110, 120, 130)), "handwash")
handwash()

# ---------------- 4. Break room rules (typed memo) ----------------
def rules():
    W, H = 520, 700
    im = Image.new("RGB", (W, H), (244, 240, 226)); d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W - 25, 84), fill=RED); centered(d, 28, "BREAK ROOM RULES", impact(46), CREAM, W)
    lines = ["1. Clock out before you eat.", "2. Label your lunch.", "3. Wash your own mug.", "4. No food near the pinsetters.",
             "5. Never sit on the main stage.", "6. Report any odd smells to", "    maintenance."]
    for i, s in enumerate(lines):
        d.text((40, 112 + i * 40), s, font=typew(23, True), fill=(30, 30, 40))
    d.text((46, 580), "— Management", font=hand(28, True), fill=(40, 60, 130))
    d.rectangle((300, 620, 480, 664), outline=RED, width=4); d.text((312, 626), "READ & SIGN", font=impact(30), fill=RED)
    d.ellipse((6, 300, 30, 324), fill=(170, 170, 170))                         # hole punches
    save(age(im, 0.5), "rules")
rules()

# ---------------- 5. Work schedule board ----------------
def schedule():
    W, H = 800, 560
    im = Image.new("RGB", (W, H), (236, 240, 238)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(150, 150, 154), width=8)
    centered(d, 14, "STAFF SCHEDULE — THIS WEEK", impact(40), (40, 60, 120), W)
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]; names = ["WILL", "MARGE", "DALE", "COOKIE", "TINA"]
    x0, y0, cw, ch = 40, 80, 96, 82
    for j, dname in enumerate(days):
        d.rectangle((x0 + 100 + j * cw, y0, x0 + 100 + (j + 1) * cw, y0 + 40), fill=(40, 60, 120)); d.text((x0 + 112 + j * cw, y0 + 6), dname, font=sans(24, True), fill="white")
    shifts = {"WILL": ["E", "E", "E", "E", "E", "E", "E"], "MARGE": ["D", "D", "", "D", "D", "", ""], "DALE": ["", "", "D", "", "D", "D", "D"],
              "COOKIE": ["E", "E", "E", "", "", "E", ""], "TINA": ["N", "N", "N", "N", "N", "N", "N"]}
    for i, nm in enumerate(names):
        y = y0 + 40 + i * 78
        d.rectangle((x0, y, x0 + 100, y + 78), outline=(120, 120, 124), width=2)
        if nm == "TINA":                                                      # the old name struck out in red, the new one written under it
            d.text((x0 + 8, y + 8), nm, font=sans(24, True), fill=(30, 30, 40))
            d.line((x0 + 4, y + 22, x0 + 90, y + 20), fill=(190, 30, 30), width=4)
            d.text((x0 + 10, y + 40), "Terry", font=hand(26, True), fill=(190, 30, 30))
        else:
            d.text((x0 + 8, y + 22), nm, font=sans(24, True), fill=(30, 30, 40))
        for j in range(7):
            d.rectangle((x0 + 100 + j * cw, y, x0 + 100 + (j + 1) * cw, y + 78), outline=(120, 120, 124), width=2)
            s = shifts[nm][j]
            if s: d.text((x0 + 100 + j * cw + 30, y + 18), s, font=hand(34, True), fill={"N": (20, 20, 110), "D": (20, 110, 40), "E": (160, 70, 20)}[s])
    d.text((40, 520), "N = nights   D = days   E = evenings", font=sans(20), fill=(70, 70, 80))
    d.text((520, 516), "Will: lock up. Always.", font=hand(24, True), fill=(160, 20, 20))
    save(age(im, 0.25, (140, 140, 140)), "schedule")
schedule()

# ---------------- 6. Fire evacuation plan (from the floor plan) ----------------
def evac():
    W, H = 640, 460
    im = Image.new("RGB", (W, H), (236, 244, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 56), fill=(30, 120, 60)); centered(d, 6, "FIRE EVACUATION PLAN", impact(40), "white", W)
    ox, oy, k = 17, 100, 0.5                                                    # sketch pixels (x 128..1340, y 64..550)
    def X(x): return ox + (x - 128) * k
    def Y(y): return oy + (y - 64) * k
    def R(x1, y1, x2, y2, fill=None, width=2): d.rectangle((X(x1), Y(y1), X(x2), Y(y2)), fill=fill, outline=(60, 80, 70), width=width)
    R(128, 64, 1340, 550, (250, 250, 244), 4)
    rooms = {"ARCADE": (128, 64, 278, 239), "PRIZES": (128, 380, 268, 550), "KITCHEN": (332, 276, 538, 412), "MAINT.": (332, 159, 538, 276),
             "BREAK ROOM": (538, 159, 751, 258), "HALL": (538, 258, 623, 412), "RENTAL": (623, 258, 751, 412), "STORAGE": (666, 464, 875, 550),
             "GUARD": (494, 412, 666, 550), "BOWLING LANES": (815, 64, 1340, 430), "STAGE": (1288, 252, 1340, 405)}
    for nm, (a, b, c, e) in rooms.items():
        R(a, b, c, e, (232, 240, 230) if nm != "BREAK ROOM" else (255, 235, 150))
        f = sans(12 if nm not in ("HALL", "STAGE") else 10, True)
        if nm == "STAGE": d.text((X(1294), Y(330)), "ST", font=f, fill=(40, 60, 50)); continue
        d.text((X((a + c) / 2) - d.textlength(nm, font=f) / 2, Y((b + e) / 2) - 6), nm, font=f, fill=(40, 60, 50))
    bx, by = X(700), Y(232)
    pts = [(bx, by + 10), (X(590), Y(250)), (X(580), Y(420)), (X(560), Y(470)), (X(421), Y(525))]
    d.line(pts, fill=(210, 30, 30), width=3)
    d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(210, 30, 30)); d.text((bx + 12, by - 6), "YOU ARE HERE", font=sans(14, True), fill=(210, 30, 30))
    ex, ey = X(421), Y(550)
    d.polygon([(ex - 24, ey + 14), (ex + 10, ey + 14), (ex + 10, ey + 4), (ex + 30, ey + 24), (ex + 10, ey + 44), (ex + 10, ey + 34), (ex - 24, ey + 34)], fill=(30, 140, 70))
    d.text((ex + 38, ey + 14), "MAIN EXIT", font=sans(18, True), fill=(30, 140, 70))
    d.text((24, 420), "In case of fire, leave by the nearest exit. Do not use the drop door.", font=sans(15), fill=(60, 70, 60))
    save(age(im, 0.3, (130, 140, 130)), "evac")
evac()

# ---------------- 7. League / birthday flyer with tear-off tabs ----------------
def flyer():
    W, H = 480, 640
    im = Image.new("RGB", (W, H), (252, 226, 120)); d = ImageDraw.Draw(im)
    d.rectangle((12, 12, W - 13, H - 13), outline=(150, 30, 30), width=6)
    centered(d, 26, "BIRTHDAY", rye(66), (150, 30, 30), W); centered(d, 100, "BASH!", rye(84), (150, 30, 30), W)
    d.ellipse((150, 206, 330, 330), fill=(200, 40, 40)); centered(d, 224, "$5.99", impact(64), "white", W); centered(d, 290, "per kid", sans(24, True), "white", W)
    for i, s in enumerate(["2 games of bowling", "Shoe rental included", "Pizza & a drink", "A visit from Barnaby!"]):
        d.text((60, 352 + i * 40), "•  " + s, font=sans(28, True), fill=(60, 30, 20))
    d.text((60, 520), "Ask at the prize counter.", font=hand(24, True), fill=(60, 30, 20))
    d.line((12, 556, W - 12, 556), fill=(150, 30, 30), width=3)
    for i in range(6):                                                        # tear-off tabs; two already gone
        x = 12 + i * 76
        if i in (1, 4): continue
        d.rectangle((x, 560, x + 76, H - 13), outline=(150, 30, 30), width=2)
        tab = Image.new("RGB", (60, 76), (252, 226, 120)); ImageDraw.Draw(tab).text((8, 6), "BARN\n555\n0142", font=sans(14, True), fill=(60, 30, 20))
        im.paste(tab.rotate(90, expand=True), (x + 6, 562))
    save(age(im, 0.45), "flyer")
flyer()

# ---------------- 8. Cork board with pinned notes ----------------
def cork():
    W, H = 1024, 640
    im = Image.new("RGB", (W, H), (176, 128, 80)); d = ImageDraw.Draw(im)
    n = Image.effect_noise((W, H), 90).convert("RGB"); im = ImageChops.multiply(im, ImageChops.blend(Image.new("RGB", (W, H), (255, 255, 255)), n, 0.5))
    for _ in range(900):
        x, y, r = rng.randint(0, W), rng.randint(0, H), rng.randint(2, 6)
        ImageDraw.Draw(im).ellipse((x, y, x + r, y + r), fill=(rng.randint(120, 150), rng.randint(84, 104), rng.randint(46, 66)))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(100, 62, 30), width=18)

    def note(x, y, w, h, bg, lines, fnt, ang, ink=(30, 40, 110), pin=(200, 30, 30)):
        w = max(w, int(max(d.textlength(t, font=fnt) for t in lines)) + 34); h = max(h, len(lines) * (fnt.size + 4) + 30)
        p = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
        pd.rectangle((12, 12, w + 12, h + 12), fill=(0, 0, 0, 70))
        pd.rectangle((6, 6, w + 4, h + 4), fill=bg)
        for i, s in enumerate(lines): pd.text((16, 12 + i * (fnt.size + 4)), s, font=fnt, fill=ink)
        pd.ellipse((w // 2 - 6, 2, w // 2 + 10, 18), fill=pin); pd.ellipse((w // 2 - 3, 4, w // 2 + 3, 10), fill=(255, 200, 200))
        p = p.rotate(ang, expand=True, resample=Image.BICUBIC); im.paste(p, (x, y), p)
    note(40, 40, 230, 150, (252, 244, 150), ["Who keeps eating", "my pudding??", "", "— Dale"], hand(26, True), 3)
    note(300, 30, 210, 190, (250, 250, 244), ["LOST:", "one left boot", "(brown, spurs)", "Reward: a high five", "see Maintenance"], hand(22, True), -4, (30, 30, 30))
    note(560, 50, 200, 120, (255, 190, 200), ["Nobody touch", "the thermostat.", "It's FINE."], hand(26, True), 5, (120, 20, 60))
    note(60, 270, 250, 130, (170, 220, 250), ["Whoever keeps", "whistling: STOP."], hand(26, True), -3, (20, 40, 110))
    note(360, 290, 260, 180, (250, 250, 244), ["SPECIAL TODAY", "Chili dog + fries", "$2.50", "Pie of the day:", "ask Cookie"], hand(26, True), 2, (140, 20, 20))
    note(680, 300, 150, 120, (252, 244, 150), ["Will:", "check cam 5", "again"], hand(30, True), -5, (140, 20, 20))
    note(850, 320, 150, 190, (250, 250, 244), ["Lane 3", "is eating", "balls again."], hand(26, True), 4, (20, 20, 20))
    note(90, 440, 230, 130, (210, 240, 200), ["Birthday party", "Sat 2pm", "bring extra", "streamers"], hand(26, True), 2, (20, 80, 30))
    d = ImageDraw.Draw(im)
    pol = Image.new("RGBA", (190, 220), (250, 250, 250, 255)); pd = ImageDraw.Draw(pol)
    m = mascot("barnaby"); m = m.resize((int(m.width * 150 / m.height) if m.height else 100, 150), Image.LANCZOS); pd.rectangle((12, 12, 178, 170), fill=(150, 30, 30)); pol.paste(m, (95 - m.width // 2, 18), m)
    pd.text((24, 184), "Staff picnic '82", font=hand(18, True), fill=(30, 30, 30)); pol = pol.rotate(-4, expand=True, resample=Image.BICUBIC)
    save(im, "cork")
cork()

# ---------------- 9. Wall clock face ----------------
def clock():
    S = 512; im = Image.new("RGB", (S, S), (252, 248, 230)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, S - 7, S - 7), fill=(252, 248, 230), outline=(30, 24, 20), width=10)
    for i in range(60):
        a = math.radians(i * 6 - 90); r1 = 214 if i % 5 else 190
        d.line((S / 2 + 232 * math.cos(a), S / 2 + 232 * math.sin(a), S / 2 + r1 * math.cos(a), S / 2 + r1 * math.sin(a)), fill=(30, 24, 20), width=4 if i % 5 == 0 else 2)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90); f = rye(46); t = str(h)
        d.text((S / 2 + 160 * math.cos(a) - d.textlength(t, font=f) / 2, S / 2 + 160 * math.sin(a) - 26), t, font=f, fill=(150, 30, 30))
    centered(d, 330, "BARNABY'S", rye(30), (40, 28, 22), S)
    save(im, "clock")
clock()

# ---------------- 10. Vending machine front ----------------
def vend():
    W, H = 512, 1024
    im = Image.new("RGB", (W, H), (30, 80, 150)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 130), fill=(250, 200, 60)); centered(d, 10, "SNAX", rye(84), (150, 30, 30), W, (3, 3, (80, 50, 20)))
    d.rectangle((20, 150, 380, 900), fill=(14, 18, 26), outline=(200, 200, 210), width=6)               # glass window
    cols = [(210, 40, 40), (240, 180, 40), (60, 140, 70), (250, 250, 240), (140, 70, 40), (60, 100, 190)]
    for r in range(6):
        y = 170 + r * 120
        d.line((26, y + 100, 374, y + 100), fill=(170, 170, 180), width=6)
        for c in range(4):
            x = 40 + c * 84; col = cols[(r * 3 + c * 2) % 6]
            if (r * 7 + c * 5) % 9 == 0: continue                                                    # a few sold out
            d.rectangle((x, y + 24, x + 64, y + 98), fill=col, outline=(20, 20, 20), width=3)
            d.rectangle((x + 8, y + 44, x + 56, y + 68), fill=(250, 250, 240))
            d.ellipse((x + 4, y + 8, x + 28, y + 28), outline=(130, 130, 140), width=3)
    d.rectangle((396, 150, 496, 900), fill=(24, 50, 100), outline=(180, 190, 210), width=4)
    d.rectangle((406, 164, 486, 214), fill=(10, 20, 10)); d.text((414, 174), "0.50", font=typew(26, True), fill=(80, 240, 90))
    for r in range(5):
        for c in range(2): d.rectangle((410 + c * 40, 232 + r * 46, 440 + c * 40, 262 + r * 46), fill=(210, 210, 220), outline=(40, 40, 50), width=2)
    d.rectangle((406, 480, 486, 504), fill=(10, 10, 12)); d.text((408, 484), "COINS", font=sans(14, True), fill=(200, 200, 100))
    d.rectangle((406, 530, 486, 640), fill=(30, 30, 30), outline=(190, 190, 200), width=3)
    d.rectangle((20, 920, W - 20, 1004), fill=(14, 18, 26), outline=(200, 200, 210), width=4); d.text((200, 944), "PUSH", font=impact(34), fill=(130, 130, 140))
    save(age(im, 0.3, (60, 60, 70)), "vend")
vend()

# ---------------- 11. Locker name plates (one strip) ----------------
def names():
    W, H = 640, 64; im = Image.new("RGB", (W, H), (250, 250, 244)); d = ImageDraw.Draw(im)
    for i, s in enumerate(["WILL", "MARGE", "DALE", "COOKIE", "SPARE"]):
        x = i * 128; d.rectangle((x + 3, 3, x + 124, 60), fill=(240, 236, 210), outline=(60, 60, 64), width=3)
        f = hand(30, True); d.text((x + 64 - d.textlength(s, font=f) / 2, 12), s, font=f, fill=(30, 30, 90))
    save(im, "names")
names()

# ---------------- 12. Magazine covers (4 across) and a pizza box lid ----------------
def covers():
    W, H = 512, 160; im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    spec = [("BOWLING", (30, 90, 170), "WORLD"), ("STRIKE!", (190, 40, 40), "Monthly"), ("PIN TALK", (40, 130, 80), "Weekly"), ("LANES", (220, 160, 40), "Digest")]
    for i, (t, c, sub) in enumerate(spec):
        x = i * 128; d.rectangle((x + 2, 2, x + 125, H - 3), fill=c, outline=(250, 250, 250), width=2)
        d.text((x + 8, 8), t, font=impact(26), fill=(250, 250, 240)); d.text((x + 8, 40), sub, font=sans(14, True), fill=(250, 250, 240))
        d.ellipse((x + 34, 70, x + 94, 130), fill=(30, 30, 40)); [d.ellipse((x + 54 + dx, 82 + dy, x + 60 + dx, 88 + dy), fill=(120, 120, 130)) for dx, dy in ((0, 0), (10, 4), (-4, 10))]
    save(im, "covers")
    W, H = 256, 256; im = Image.new("RGB", (W, H), (190, 150, 100)); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 245, 245), outline=(150, 40, 30), width=6); centered(d, 70, "PIE", impact(90), (150, 40, 30), W); centered(d, 170, "HOT & FRESH", sans(22, True), (150, 40, 30), W)
    save(im, "pizza")
covers()
