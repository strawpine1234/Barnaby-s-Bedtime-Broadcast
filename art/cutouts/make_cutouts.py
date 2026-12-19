"""Concept sheet for Tape 1 cartoon cutouts (standees). Run: python make_cutouts.py -> cutouts_concept.svg"""
INK = "#2b1a2f"
CUT = "#fffaf0"

class Cv:
    """Collects shapes twice: once as the die-cut border, once as the coloured art."""
    def __init__(self): self.art = []; self.cut = []
    def add(self, kind, fill, attrs, sw=7, cut=True, stroke=INK):
        a = attrs
        self.art.append(f'<{kind} {a} fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
        if cut:
            self.cut.append(f'<{kind} {a} fill="{CUT}" stroke="{CUT}" stroke-width="46" stroke-linejoin="round"/>')
    def det(self, s): self.art.append(s)          # detail only, no border
    def render(self):
        edge = '<g filter="url(#shadow)">' + "".join(self.cut) + '</g>'
        line = "".join(self.cut).replace(CUT, "#d9c9a8").replace('stroke-width="46"', 'stroke-width="52"')
        return f'<g filter="url(#shadow)">{line}</g>' + "".join(self.cut) + "".join(self.art)

def ell(cx, cy, rx, ry): return f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"'
def rect(x, y, w, h, r=0): return f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"'
def path(d): return f'd="{d}"'

def eye(c, x, y, r=26, look=(4, 2)):
    c.det(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="5"/>')
    c.det(f'<circle cx="{x+look[0]}" cy="{y+look[1]}" r="{r*0.58}" fill="{INK}"/>')
    c.det(f'<circle cx="{x+look[0]+r*0.2}" cy="{y+look[1]-r*0.25}" r="{r*0.2}" fill="#fff"/>')

def foot_tab(c, cx, y):
    c.add("rect", "#c9a26a", rect(cx-120, y, 240, 42, 8), 6)
    c.det(f'<path d="M{cx-90} {y+14} H{cx+90}" stroke="#a88147" stroke-width="4" stroke-dasharray="14 10"/>')

# ---------------------------------------------------------------- Barnaby
def barnaby():
    c = Cv()
    # legs + boots
    for x in (205, 330):
        c.add("rect", "#4f7fc4", rect(x, 640, 78, 250, 18))
        c.add("path", "#7a4a2a", path(f"M{x-14} 880 h112 q10 0 10 14 v34 h-132 v-34 q0 -14 10 -14z"))
    # waving arm (left of picture) + hand
    c.add("path", "#d63a3a", path("M180 440 Q70 420 52 270 L120 250 Q135 360 215 380Z"))
    c.add("circle", "#f1ede4", 'cx="76" cy="236" r="52"')
    c.det('<circle cx="58" cy="212" r="12" fill="#f4b6c0"/><circle cx="96" cy="212" r="12" fill="#f4b6c0"/><ellipse cx="77" cy="244" rx="22" ry="18" fill="#f4b6c0"/>')
    # other arm, thumb in belt
    c.add("path", "#d63a3a", path("M420 430 Q500 480 480 600 L420 600 Q430 520 380 480Z"))
    c.add("circle", "#f1ede4", 'cx="452" cy="612" r="40"')
    # torso
    c.add("path", "#d63a3a", path("M170 400 Q300 340 430 400 L440 660 H160Z"))
    c.add("path", "#f7f1e6", path("M262 392 L338 392 L350 660 H250Z"), 6)
    c.det(f'<path d="M300 400 V655" stroke="{INK}" stroke-width="4" stroke-dasharray="10 10"/>')
    c.add("rect", "#7a4a2a", rect(150, 640, 300, 38, 12))
    c.add("rect", "#f2c14e", rect(272, 640, 56, 38, 8), 5)
    # star badge
    c.add("path", "#f2c14e", path("M205 470 l13 28 31 4 -23 21 7 30 -28 -16 -28 16 7 -30 -23 -21 31 -4z"), 5, cut=False)
    # head
    c.add("ellipse", "#f4f0e8", ell(300, 250, 150, 130))
    c.add("circle", "#2b2b33", 'cx="175" cy="150" r="42"'); c.add("circle", "#2b2b33", 'cx="425" cy="150" r="42"')
    c.add("ellipse", "#2b2b33", ell(228, 270, 62, 92), 0, cut=False)
    c.add("ellipse", "#2b2b33", ell(372, 270, 62, 92), 0, cut=False)
    c.det(f'<path d="M262 135 L338 135 L322 215 L278 215Z" fill="#f4f0e8"/>')
    eye(c, 248, 245, 28); eye(c, 352, 245, 28)
    c.add("ellipse", "#222", ell(300, 318, 34, 24), 5, cut=False)
    c.det('<path d="M300 342 V366 M262 372 Q300 410 338 372" fill="none" stroke="#2b1a2f" stroke-width="6" stroke-linecap="round"/>')
    c.det('<rect x="284" y="372" width="32" height="30" rx="6" fill="#fff" stroke="#2b1a2f" stroke-width="4"/>')
    # sheriff hat
    c.add("path", "#d8b574", path("M120 150 Q300 215 480 150 Q500 120 470 112 Q300 80 130 112 Q100 122 120 150Z"))
    c.add("path", "#d8b574", path("M190 125 Q195 20 300 18 Q405 20 410 125Z"))
    c.add("rect", "#8a5a2b", rect(190, 100, 220, 22, 6), 5, cut=False)
    c.add("path", "#f2c14e", path("M300 60 l9 18 20 3 -14 14 4 20 -19 -10 -19 10 4 -20 -14 -14 20 -3z"), 4, cut=False)
    foot_tab(c, 300, 935)
    return c

# ---------------------------------------------------------------- Hank
def hank():
    c = Cv()
    # legs
    for x in (215, 320):
        c.add("rect", "#9a5a2f", rect(x, 650, 68, 240, 20))
        c.det(f'<circle cx="{x+20}" cy="{720}" r="9" fill="#e3b78a"/><circle cx="{x+46}" cy="{800}" r="9" fill="#e3b78a"/>')
        c.add("ellipse", "#f3e5c8", ell(x+34, 905, 62, 32))
    # tail
    c.add("path", "#9a5a2f", path("M430 610 Q540 560 520 450 Q585 520 520 640 Q480 680 430 660Z"))
    # arms
    c.add("path", "#9a5a2f", path("M160 430 Q60 520 90 640 L150 630 Q140 540 205 490Z"))
    c.add("circle", "#f3e5c8", 'cx="112" cy="655" r="44"')
    c.add("path", "#9a5a2f", path("M440 430 Q540 380 520 270 L462 285 Q470 350 395 395Z"))
    c.add("circle", "#f3e5c8", 'cx="498" cy="248" r="48"')   # waving paw
    # body: teal vest over brown
    c.add("path", "#b8683a", path("M165 400 Q300 350 435 400 L450 670 Q300 710 150 670Z"))
    c.add("path", "#3fa595", path("M180 410 Q300 365 420 410 L425 600 Q300 640 175 600Z"))
    c.det(f'<path d="M300 385 V625" stroke="{INK}" stroke-width="5"/>')
    for y in (440, 500, 560):
        c.det(f'<circle cx="300" cy="{y}" r="8" fill="#f3e5c8" stroke="{INK}" stroke-width="3"/>')
    c.add("path", "#d94b4b", path("M255 385 L345 385 L300 430Z"), 5, cut=False)   # bandana
    # ears
    c.add("path", "#6b3c1f", path("M175 150 Q70 170 70 330 Q75 410 150 390 Q190 300 205 230Z"))
    c.add("path", "#6b3c1f", path("M425 150 Q530 170 530 330 Q525 410 450 390 Q410 300 395 230Z"))
    # head
    c.add("ellipse", "#b8683a", ell(300, 240, 140, 135))
    c.add("ellipse", "#f3e5c8", ell(300, 310, 92, 70), 6, cut=False)
    c.det('<circle cx="215" cy="170" r="12" fill="#8a4a24"/><circle cx="395" cy="190" r="16" fill="#8a4a24"/><circle cx="250" cy="130" r="10" fill="#8a4a24"/>')
    eye(c, 245, 225, 30, (3, 5)); eye(c, 355, 225, 30, (3, 5))
    c.det(f'<path d="M205 188 Q245 165 280 190 M320 190 Q355 165 395 188" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    c.add("ellipse", "#222", ell(300, 280, 38, 26), 5, cut=False)
    c.det('<path d="M300 306 V330 M255 335 Q300 385 345 335" fill="none" stroke="#2b1a2f" stroke-width="6" stroke-linecap="round"/>')
    c.add("path", "#ec6f86", path("M285 352 Q300 410 322 352Z"), 5, cut=False)
    foot_tab(c, 300, 935)
    return c

# ---------------------------------------------------------------- Sally
def sally():
    c = Cv()
    # legs/shoes
    for x in (240, 322):
        c.add("rect", "#f2a9b8", rect(x, 800, 40, 100, 14))
        c.add("path", "#c9344a", path(f"M{x-14} 890 h70 q8 0 8 12 v28 h-86 v-28 q0 -12 8 -12z"))
    # arms
    c.add("path", "#f2a9b8", path("M200 420 Q100 470 118 570 L172 560 Q170 500 232 470Z"))
    c.add("path", "#f2a9b8", path("M400 420 Q500 470 482 570 L428 560 Q430 500 368 470Z"))
    # tray with donuts
    c.add("rect", "#c8ccd4", rect(60, 585, 480, 22, 10), 6)
    for x in (140, 300, 460):
        c.add("ellipse", "#d99a52", ell(x, 568, 48, 24), 6, cut=False)
        c.det(f'<ellipse cx="{x}" cy="562" rx="40" ry="15" fill="#f7a8c8"/><ellipse cx="{x}" cy="564" rx="12" ry="5" fill="#d99a52"/>')
    c.add("circle", "#fff", 'cx="125" cy="580" r="36"'); c.add("circle", "#fff", 'cx="475" cy="580" r="36"')
    # dress (checks)
    c.add("path", "#fff", path("M205 400 Q300 360 395 400 L470 820 Q300 870 130 820Z"))
    sq = "".join(f'<rect x="{x}" y="{y}" width="35" height="35" fill="#e0405a"/>' for x in range(110, 500, 70) for y in range(360, 880, 70)) + "".join(f'<rect x="{x+35}" y="{y+35}" width="35" height="35" fill="#e0405a"/>' for x in range(110, 500, 70) for y in range(360, 880, 70))
    c.det('<clipPath id="dr"><path d="M205 400 Q300 360 395 400 L470 820 Q300 870 130 820Z"/></clipPath><g clip-path="url(#dr)">' + sq + '</g>')
    c.det('<path d="M205 400 Q300 360 395 400 L470 820 Q300 870 130 820Z" fill="none" stroke="#2b1a2f" stroke-width="7" stroke-linejoin="round"/>')
    c.det(f'<path d="M130 820 Q300 870 470 820" fill="none" stroke="#fff" stroke-width="14" stroke-dasharray="6 14"/>')
    c.add("path", "#fff", path("M240 395 Q300 370 360 395 L350 520 Q300 545 250 520Z"), 5, cut=False)
    c.add("ellipse", "#f2a9b8", ell(300, 395, 60, 22), 5, cut=False)
    # ears
    c.add("path", "#f2a9b8", path("M165 150 Q80 80 90 -10 Q210 10 245 95Z"))
    c.add("path", "#f2a9b8", path("M435 150 Q520 80 510 -10 Q390 10 355 95Z"))
    c.det('<path d="M150 90 Q140 40 150 10 Q200 25 220 80Z" fill="#e07d92"/><path d="M450 90 Q460 40 450 10 Q400 25 380 80Z" fill="#e07d92"/>')
    # head
    c.add("ellipse", "#f2a9b8", ell(300, 245, 150, 130))
    c.add("ellipse", "#f78fa5", ell(300, 290, 70, 52), 6, cut=False)
    c.det('<ellipse cx="278" cy="290" rx="11" ry="16" fill="#8e2f4a"/><ellipse cx="322" cy="290" rx="11" ry="16" fill="#8e2f4a"/>')
    eye(c, 228, 225, 30, (4, 4)); eye(c, 372, 225, 30, (4, 4))
    c.det(f'<path d="M190 188 Q228 172 262 192 M338 192 Q372 172 410 188" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    c.det('<circle cx="190" cy="285" r="22" fill="#ff7f9a" opacity=".6"/><circle cx="410" cy="285" r="22" fill="#ff7f9a" opacity=".6"/>')
    c.det('<path d="M255 345 Q300 380 345 345" fill="none" stroke="#2b1a2f" stroke-width="6" stroke-linecap="round"/>')
    # bow
    c.add("path", "#d93b5a", path("M300 125 L225 85 Q200 120 225 160Z M300 125 L375 85 Q400 120 375 160Z"), 6, cut=False)
    c.add("circle", "#d93b5a", 'cx="300" cy="125" r="20"', 6, cut=False)
    foot_tab(c, 300, 935)
    return c

# ---------------------------------------------------------------- Ricky
def ricky():
    c = Cv()
    # tail feathers
    for ang, col in ((-35, "#2f9a8a"), (0, "#e0642f"), (35, "#f2b632")):
        c.add("path", col, path("M300 520 Q300 380 300 300 Q360 340 340 520Z"), 6)
    c.art[-3:] = []; c.cut[-3:] = []
    for dx, col, dy in ((-150, "#2f9a8a", 0), (-70, "#e0642f", -30), (70, "#f2b632", -30), (150, "#2f9a8a", 0)):
        c.add("path", col, path(f"M300 560 Q{300+dx*1.2} 420 {300+dx} {260+dy*2}  Q{300+dx*0.2} 400 300 560Z"), 6)
    # legs
    for x in (215, 330):
        c.add("rect", "#7ea6d6", rect(x, 650, 62, 230, 18))
        c.add("path", "#8a5a2b", path(f"M{x-18} 875 h100 q10 0 10 14 v40 h-120 v-40 q0 -14 10 -14z"))
    # arms: red sleeves with white dots, yellow hands
    c.add("path", "#d63a3a", path("M180 420 Q80 440 70 560 L135 575 Q150 490 215 470Z"))
    c.add("path", "#d63a3a", path("M420 420 Q520 440 530 560 L465 575 Q450 490 385 470Z"))
    for p in ((110, 520), (150, 480), (490, 520), (450, 480), (100, 560)):
        c.det(f'<circle cx="{p[0]}" cy="{p[1]}" r="9" fill="#fff"/>')
    c.add("ellipse", "#f2c14e", ell(96, 620, 44, 56)); c.add("ellipse", "#f2c14e", ell(504, 620, 44, 56))
    # torso
    c.add("path", "#3f66b5", path("M170 400 Q300 340 430 400 L440 665 H160Z"))
    c.add("ellipse", "#f3e5c8", ell(300, 500, 60, 78), 5, cut=False)
    for y in (430, 490, 550, 610):
        c.det(f'<circle cx="300" cy="{y}" r="8" fill="#f2c14e" stroke="{INK}" stroke-width="3"/>')
    c.add("rect", "#8a5a2b", rect(150, 650, 300, 34, 12))
    # head
    c.add("ellipse", "#f4f0e8", ell(300, 245, 135, 125))
    # comb
    c.add("path", "#d63a3a", path("M205 140 Q200 50 245 70 Q250 5 300 40 Q340 -5 365 60 Q420 50 395 140Z"))
    eye(c, 245, 225, 32, (4, 3)); eye(c, 355, 225, 32, (4, 3))
    c.det(f'<path d="M205 190 Q245 168 280 188 M320 188 Q355 168 395 190" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    c.add("path", "#f2b632", path("M255 275 Q300 255 345 275 Q330 345 300 360 Q270 345 255 275Z"), 6, cut=False)
    c.det(f'<path d="M262 290 Q300 300 338 290" fill="none" stroke="{INK}" stroke-width="4"/>')
    c.add("path", "#d63a3a", path("M288 350 Q300 420 312 350Z"), 5, cut=False)
    c.det('<circle cx="195" cy="285" r="20" fill="#ff7f6a" opacity=".6"/><circle cx="405" cy="285" r="20" fill="#ff7f6a" opacity=".6"/>')
    foot_tab(c, 300, 935)
    return c

CHARS = [("Barnaby", "Sheriff badger  -  the host", barnaby),
         ("Sally", "Waitress pig  -  donut tray", sally),
         ("Hank", "Hound  -  teal vest, floppy ears", hank),
         ("Ricky", "Rooster  -  the loud one", ricky)]

W, H = 2600, 1500
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
 '<defs>',
 '<pattern id="check" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="60" height="60" fill="#fff"/><rect width="30" height="30" fill="#e0405a"/><rect x="30" y="30" width="30" height="30" fill="#e0405a"/></pattern>',
 '<filter id="shadow" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="10" dy="14" stdDeviation="8" flood-color="#000" flood-opacity=".28"/></filter>',
 '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a2e3a"/><stop offset="1" stop-color="#4a1c28"/></linearGradient>',
 '<pattern id="floor" width="120" height="120" patternUnits="userSpaceOnUse"><rect width="120" height="120" fill="#efe6d2"/><rect width="60" height="60" fill="#c8434f"/><rect x="60" y="60" width="60" height="60" fill="#c8434f"/></pattern>',
 '</defs>',
 f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
 f'<rect y="1150" width="{W}" height="350" fill="#efe6d2"/>',
 "".join(f'<rect x="{x}" y="{y}" width="60" height="60" fill="#c8434f"/>' for y in range(1150,1500,60) for x in range(0,W,60) if ((x//60)+(y//60))%2==0),
 f'<text x="{W/2}" y="110" font-family="Verdana, sans-serif" font-weight="800" font-size="70" text-anchor="middle" fill="#fff6dc" stroke="{INK}" stroke-width="10" paint-order="stroke">Barnaby\'s Bowling Barn - cartoon cutouts</text>',
 f'<text x="{W/2}" y="165" font-family="Verdana, sans-serif" font-size="34" text-anchor="middle" fill="#ffd9a8">concept sheet: flat die-cut cardboard standees with a foot tab</text>']
xs = [330, 950, 1570, 2190]
for (name, blurb, fn), x in zip(CHARS, xs):
    ch = fn()
    out.append(f'<g transform="translate({x-300},205) scale(0.98)">{ch.render()}</g>')
    out.append(f'<text x="{x}" y="1330" font-family="Verdana, sans-serif" font-weight="800" font-size="56" text-anchor="middle" fill="#fff6dc" stroke="{INK}" stroke-width="9" paint-order="stroke">{name}</text>')
    out.append(f'<text x="{x}" y="1385" font-family="Verdana, sans-serif" font-size="29" text-anchor="middle" fill="#fff6dc" stroke="{INK}" stroke-width="6" paint-order="stroke">{blurb}</text>')
out.append('</svg>')
open("cutouts_concept.svg", "w", encoding="utf-8").write("\n".join(out))
print("ok")
