"""Tape 1 cutouts, v2: animated-commercial mascot style. python make_cutouts_v2.py -> cutouts_concept_v3.svg"""
import itertools
INK = "#2b1a2f"; CUT = "#fffaf0"; EDGE = "#d9c9a8"
_id = itertools.count(1)
DEFS = []

def grad(c1, c2):
    i = f"g{next(_id)}"
    DEFS.append(f'<radialGradient id="{i}" cx="0.35" cy="0.28" r="0.85"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient>')
    return f"url(#{i})"

class Cv:
    def __init__(self): self.art = []; self.cut = []
    def add(self, kind, fill, attrs, sw=8, cut=True):
        self.art.append(f'<{kind} {attrs} fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
        if cut: self.cut.append((kind, attrs, 46, True))
    def tube(self, d, col, w=36, dots=False):
        self.art.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w+16}" stroke-linecap="round" stroke-linejoin="round"/>')
        self.art.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
        if dots: self.art.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="9" stroke-dasharray="0 30" stroke-linecap="round"/>')
        self.cut.append(("path", f'd="{d}"', w + 56, False))
    def det(self, s): self.art.append(s)
    def render(self):
        edge = "".join(f'<{k} {a} fill="{EDGE}" stroke="{EDGE}" stroke-width="{w+8}" stroke-linejoin="round" stroke-linecap="round"{"" if f else " fill-opacity=\"0\""}/>' if False else
                       (f'<{k} {a} fill="{EDGE if f else "none"}" stroke="{EDGE}" stroke-width="{w+8}" stroke-linejoin="round" stroke-linecap="round"/>') for k, a, w, f in self.cut)
        body = "".join((f'<{k} {a} fill="{CUT if f else "none"}" stroke="{CUT}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>') for k, a, w, f in self.cut)
        return f'<g filter="url(#shadow)">{edge}</g>{body}' + "".join(self.art)

def ell(cx, cy, rx, ry): return f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"'
def rect(x, y, w, h, r=0): return f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"'
def path(d): return f'd="{d}"'

def eye(c, x, y, rx=40, ry=50, look=(5, 6), lash=False):
    c.det(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" stroke="{INK}" stroke-width="7"/>')
    c.det(f'<ellipse cx="{x+look[0]}" cy="{y+look[1]}" rx="{rx*0.64}" ry="{ry*0.72}" fill="#3b2218"/>')
    c.det(f'<ellipse cx="{x+look[0]}" cy="{y+look[1]+ry*0.12}" rx="{rx*0.4}" ry="{ry*0.42}" fill="#16090a"/>')
    c.det(f'<circle cx="{x+look[0]-rx*0.22}" cy="{y+look[1]-ry*0.3}" r="{rx*0.3}" fill="#fff"/><circle cx="{x+look[0]+rx*0.25}" cy="{y+look[1]+ry*0.3}" r="{rx*0.13}" fill="#fff"/>')
    if lash:
        for dx, dy in ((-1, -0.95), (0, -1.12), (1, -0.95)):
            s = 1 if x > 300 else 1
            c.det(f'<path d="M{x+dx*rx*0.75} {y+dy*ry*0.85} l{dx*16+ (8 if x>300 else -8)*abs(dx) } -16" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')

def grin(c, cx, cy, w, h, tongue="#f0708a"):
    i = f"m{next(_id)}"
    d = f"M{cx-w} {cy} Q{cx} {cy+h*2} {cx+w} {cy} Q{cx} {cy+h*0.2} {cx-w} {cy}Z"
    c.det(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    c.det(f'<path d="{d}" fill="#6a1424"/><g clip-path="url(#{i})"><ellipse cx="{cx}" cy="{cy+h*1.25}" rx="{w*0.55}" ry="{h*0.65}" fill="{tongue}"/><rect x="{cx-w}" y="{cy-6}" width="{w*2}" height="{h*0.32}" fill="#fff"/></g>')
    c.det(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')

def glove(c, x, y, r=44, rot=0):
    c.add("circle", "#fff", f'cx="{x}" cy="{y}" r="{r}"', 8)
    c.det(f'<path d="M{x-r*0.35} {y-r*0.5} v{r*0.5} M{x+r*0.05} {y-r*0.6} v{r*0.55} M{x+r*0.42} {y-r*0.45} v{r*0.45}" stroke="#bfb8c8" stroke-width="5" stroke-linecap="round"/>')

def shoe(c, x, y, col, flip=1):
    c.add("path", col, path(f"M{x-52*flip} {y-18} Q{x-52*flip} {y-44} {x-10*flip} {y-42} L{x+20*flip} {y-42} Q{x+86*flip} {y-30} {x+86*flip} {y+8} Q{x+86*flip} {y+28} {x+50*flip} {y+28} L{x-40*flip} {y+28} Q{x-58*flip} {y+28} {x-52*flip} {y-18}Z"), 8)
    c.det(f'<path d="M{x+10*flip} {y+14} h{60*flip}" stroke="#fff" stroke-width="7" opacity=".55" stroke-linecap="round"/>')

def shine(c, x, y, rx=70, ry=26, rot=-28):
    c.det(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" opacity=".38" transform="rotate({rot} {x} {y})"/>')

def sparkle(c, x, y, s=26, col="#ffe27a"):
    c.det(f'<path d="M{x} {y-s} Q{x+4} {y-4} {x+s} {y} Q{x+4} {y+4} {x} {y+s} Q{x-4} {y+4} {x-s} {y} Q{x-4} {y-4} {x}  {y-s}Z" fill="{col}" stroke="{INK}" stroke-width="4"/>')

def tab(c, cx, y):
    c.add("rect", "#c9a26a", rect(cx-130, y, 260, 44, 10), 7)
    c.det(f'<path d="M{cx-100} {y+16} H{cx+100}" stroke="#a88147" stroke-width="4" stroke-dasharray="14 10"/>')

# ------------------------------------------------------------ Barnaby
def barnaby():
    c = Cv()
    tab(c, 300, 925)
    for x, f in ((255, -1), (345, 1)):
        c.tube(f"M{x} 690 L{x} 830", "#4f86d6", 44)
        shoe(c, x + 14 * f, 872, "#8a5028", f)
    c.tube("M370 560 Q480 590 450 660", "#d63a3a", 38); glove(c, 448, 668, 40)
    # torso
    c.add("path", "#d63a3a", path("M225 505 Q300 480 375 505 L395 700 Q300 725 205 700Z"), 8)
    c.add("path", "#f6f0e2", path("M272 498 L328 498 L340 705 Q300 718 260 705Z"), 6)
    c.add("rect", "#7a4a2a", rect(205, 672, 190, 36, 14), 7)
    c.add("rect", "#f5c542", rect(275, 674, 50, 32, 8), 5)
    c.add("path", "#f5c542", path("M240 560 l11 22 25 3 -18 17 5 25 -23 -12 -23 12 5 -25 -18 -17 25 -3z"), 5, cut=False)
    # waving arm
    c.tube("M232 548 Q110 560 92 420", "#d63a3a", 38); glove(c, 90, 392, 48)
    c.det('<path d="M30 340 q-18 -34 4 -66 M18 400 q-26 -6 -42 -34" stroke="#ffd26a" stroke-width="9" fill="none" stroke-linecap="round"/>')
    # head
    for x in (125, 475):
        c.add("circle", "#2c2b36", f'cx="{x}" cy="175" r="62"', 8)
        c.det(f'<circle cx="{x}" cy="180" r="30" fill="#f4a8b4"/>')
    c.add("ellipse", grad("#ffffff", "#e8e1d4"), ell(300, 320, 222, 192), 9)
    c.add("ellipse", "#2c2b36", ell(190, 345, 78, 128), 0, cut=False)
    c.add("ellipse", "#2c2b36", ell(410, 345, 78, 128), 0, cut=False)
    c.det(f'<ellipse cx="300" cy="320" rx="222" ry="192" fill="none" stroke="{INK}" stroke-width="9"/>')
    shine(c, 215, 200, 62, 22)
    eye(c, 222, 305, 44, 54, (6, 6)); eye(c, 378, 305, 44, 54, (-6, 6))
    c.det(f'<path d="M168 238 Q222 205 270 240 M330 240 Q378 205 432 238" fill="none" stroke="#f4f0e8" stroke-width="10" stroke-linecap="round"/>')
    c.add("ellipse", "#1c1c24", ell(300, 388, 48, 34), 7, cut=False)
    c.det('<ellipse cx="288" cy="376" rx="16" ry="8" fill="#fff" opacity=".7"/>')
    grin(c, 300, 420, 92, 66)
    c.det('<circle cx="175" cy="430" r="24" fill="#ff8aa0" opacity=".75"/><circle cx="425" cy="430" r="24" fill="#ff8aa0" opacity=".75"/>')
    # hat
    c.add("path", "#d9b36a", path("M110 190 Q300 250 490 185 Q520 150 485 138 Q300 100 120 140 Q85 152 110 190Z"), 8)
    c.add("path", "#d9b36a", path("M180 160 Q185 40 300 36 Q420 40 420 160Z"), 8)
    c.add("rect", "#8a5028", rect(180, 126, 240, 28, 8), 6, cut=False)
    c.add("path", "#f5c542", path("M300 78 l11 22 24 3 -17 17 4 24 -22 -11 -22 11 4 -24 -17 -17 24 -3z"), 5, cut=False)
    sparkle(c, 520, 330, 24)
    return c

# ------------------------------------------------------------ Sally
def sally():
    c = Cv()
    tab(c, 300, 925)
    for x in (265, 335):
        c.tube(f"M{x} 790 L{x} 860", "#f7b0bf", 30)
        c.add("path", "#d6314e", path(f"M{x-40} 880 Q{x-40} 845 {x-6} 846 L{x+24} 846 Q{x+44} 850 {x+44} 880 Q{x+44} 900 {x+20} 900 L{x-28} 900 Q{x-40} 900 {x-40} 880Z"), 7)
    # dress
    d = "M232 500 Q300 478 368 500 L470 800 Q300 850 130 800Z"
    c.add("path", "#fff", path(d), 8)
    i = f"d{next(_id)}"
    sq = "".join(f'<rect x="{x}" y="{y}" width="34" height="34" fill="#e0405a"/><rect x="{x+34}" y="{y+34}" width="34" height="34" fill="#e0405a"/>' for x in range(100, 500, 68) for y in range(470, 880, 68))
    c.det(f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{sq}</g><path d="{d}" fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    c.add("path", "#fff", path("M258 496 Q300 484 342 496 L336 590 Q300 608 264 590Z"), 6, cut=False)
    c.det('<path d="M135 800 q25 28 55 8 q25 28 55 10 q28 24 55 8 q28 20 55 -6 q28 18 55 -8 q22 8 55 -12" fill="none" stroke="#2b1a2f" stroke-width="6" stroke-linecap="round" opacity=".9"/>')
    # arm on hip
    c.tube("M240 530 Q150 560 175 650 Q190 680 225 660", "#f7b0bf", 34); glove(c, 232, 660, 38)
    # arm up with tray
    c.tube("M365 530 Q470 520 480 420", "#f7b0bf", 34); glove(c, 482, 395, 44)
    c.add("ellipse", "#cfd5df", ell(482, 372, 96, 20), 7)
    for x, y, col in ((432, 338, "#f7a8c8"), (486, 322, "#fff3c4"), (536, 338, "#9ad6ff")):
        c.add("ellipse", "#d99a52", ell(x, y + 6, 40, 24), 6, cut=False)
        c.det(f'<ellipse cx="{x}" cy="{y}" rx="36" ry="17" fill="{col}"/><ellipse cx="{x}" cy="{y+2}" rx="11" ry="5" fill="#d99a52"/>')
        c.det(f'<path d="M{x-18} {y-6} l6 -4 M{x+4} {y-9} l6 3 M{x+16} {y+1} l5 -5" stroke="#6a3a96" stroke-width="4" stroke-linecap="round"/>')
    # ears
    c.add("path", "#f7b0bf", path("M140 170 Q60 100 75 -10 Q215 -5 250 100Z"), 8)
    c.add("path", "#f7b0bf", path("M460 170 Q540 100 525 -10 Q385 -5 350 100Z"), 8)
    c.det('<path d="M128 105 Q122 45 135 6 Q190 14 225 80Z" fill="#e8809a"/><path d="M472 105 Q478 45 465 6 Q410 14 375 80Z" fill="#e8809a"/>')
    # head
    c.add("ellipse", grad("#ffd0da", "#f2a0b4"), ell(300, 320, 218, 185), 9)
    shine(c, 205, 205, 60, 22)
    c.add("ellipse", "#f58aa2", ell(300, 372, 92, 66), 7, cut=False)
    c.det('<ellipse cx="270" cy="372" rx="13" ry="20" fill="#8e2f4a"/><ellipse cx="330" cy="372" rx="13" ry="20" fill="#8e2f4a"/><ellipse cx="285" cy="345" rx="26" ry="9" fill="#fff" opacity=".55"/>')
    eye(c, 215, 300, 42, 52, (6, 5), lash=True); eye(c, 385, 300, 42, 52, (-2, 5), lash=True)
    c.det('<circle cx="152" cy="390" r="28" fill="#ff6f90" opacity=".65"/><circle cx="448" cy="390" r="28" fill="#ff6f90" opacity=".65"/>')
    c.det('<path d="M248 438 Q300 478 352 438" fill="none" stroke="#2b1a2f" stroke-width="8" stroke-linecap="round"/>')
    # bow
    c.add("path", "#e03a5e", path("M300 138 L215 88 Q185 135 218 182Z M300 138 L385 88 Q415 135 382 182Z"), 7, cut=False)
    c.add("circle", "#e03a5e", 'cx="300" cy="138" r="24"', 7, cut=False)
    sparkle(c, 90, 300, 22, "#fff3a0")
    return c

# ------------------------------------------------------------ Hank
def hank():
    c = Cv()
    tab(c, 300, 925)
    # tail wag
    c.tube("M385 690 Q500 690 520 570 Q525 540 545 520", "#a85d2f", 34)
    c.det('<path d="M570 560 q22 -20 12 -52 M585 600 q30 -12 34 -44" stroke="#ffd26a" stroke-width="8" fill="none" stroke-linecap="round"/>')
    for x, f in ((258, -1), (342, 1)):
        c.tube(f"M{x} 700 L{x} 830", "#a85d2f", 46)
        c.add("ellipse", "#f6e8cc", ell(x + 12 * f, 872, 60, 34), 8)
        c.det(f'<path d="M{x+4*f-14} 862 v14 M{x+4*f+10} 858 v18 M{x+4*f+34} 862 v14" stroke="#bfa57a" stroke-width="5" stroke-linecap="round"/>')
    # torso with vest
    c.add("path", "#b8683a", path("M222 505 Q300 482 378 505 L396 705 Q300 730 204 705Z"), 8)
    c.add("path", "#3fb5a3", path("M232 512 Q300 492 368 512 L374 680 Q300 702 226 680Z"), 7)
    c.det(f'<path d="M300 500 V692" stroke="{INK}" stroke-width="6"/>')
    for y in (545, 595, 645): c.det(f'<circle cx="300" cy="{y}" r="9" fill="#f6e8cc" stroke="{INK}" stroke-width="4"/>')
    c.add("path", "#e24a4a", path("M248 495 L352 495 L300 548Z"), 6, cut=False)
    # arm holding a bowling ball
    c.tube("M375 545 Q480 570 470 650", "#b8683a", 38)
    c.add("circle", grad("#7ec8ff", "#1f58b8"), 'cx="470" cy="690" r="58"', 8)
    c.det('<circle cx="450" cy="670" r="8" fill="#10325f"/><circle cx="478" cy="662" r="8" fill="#10325f"/><circle cx="466" cy="690" r="8" fill="#10325f"/><ellipse cx="448" cy="666" rx="14" ry="8" fill="#fff" opacity=".5" transform="rotate(-30 448 666)"/>')
    glove(c, 438, 640, 34)
    # waving arm
    c.tube("M228 548 Q120 560 110 440", "#b8683a", 38); glove(c, 108, 412, 46)
    # ears
    c.add("path", "#6b3c1f", path("M165 150 Q40 175 40 330 Q42 470 150 440 Q200 330 215 220Z"), 8)
    c.add("path", "#6b3c1f", path("M435 150 Q560 175 560 330 Q558 470 450 440 Q400 330 385 220Z"), 8)
    # head
    c.add("ellipse", grad("#d98a54", "#a85d2f"), ell(300, 300, 205, 178), 9)
    c.add("ellipse", "#7a4222", ell(200, 250, 62, 70), 0, cut=False)
    shine(c, 230, 190, 60, 22)
    c.add("ellipse", "#f6e8cc", ell(300, 385, 118, 84), 8, cut=False)
    eye(c, 225, 270, 40, 52, (4, 7)); eye(c, 375, 270, 40, 52, (4, 7))
    c.det(f'<path d="M170 205 Q225 180 275 220 M325 220 Q375 180 430 205" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
    c.add("ellipse", "#1c1c24", ell(300, 345, 52, 36), 7, cut=False)
    c.det('<ellipse cx="284" cy="332" rx="18" ry="9" fill="#fff" opacity=".7"/>')
    grin(c, 300, 408, 84, 78, "#ff6f8a")
    sparkle(c, 70, 230, 22)
    return c

# ------------------------------------------------------------ Ricky (matches ricky.glb)
def spiky(cx, cy, r, n, col, inner=0.72, rot=0):
    import math
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr*math.cos(a):.0f} {cy + rr*math.sin(a):.0f}")
    return "M" + " L".join(pts) + "Z"

def ricky():
    c = Cv()
    tab(c, 300, 925)
    # dark green tail feathers behind
    for dx, dy, col in ((-170, -10, "#2e6a58"), (-90, -60, "#3a8068"), (0, -90, "#2e6a58"), (90, -60, "#3a8068"), (170, -10, "#2e6a58")):
        c.add("path", col, path(f"M300 720 Q{300+dx*1.35} {600+dy} {300+dx*1.05} {470+dy*1.4} Q{300+dx*0.1} {600+dy} 300 720Z"), 8)
        c.det(f'<path d="M{300+dx*0.55} {640+dy*0.4} Q{300+dx*0.85} {560+dy*0.9} {300+dx*1.02} {485+dy*1.4}" stroke="#d9622b" stroke-width="6" fill="none" stroke-linecap="round"/>')
    # legs with silver joint rings + round golden-glint feet
    for x, f in ((258, -1), (342, 1)):
        c.tube(f"M{x} 740 L{x} 840", "#6b2c1c", 46)
        c.det(f'<ellipse cx="{x}" cy="790" rx="30" ry="9" fill="none" stroke="#cfd4de" stroke-width="9"/><ellipse cx="{x}" cy="790" rx="30" ry="9" fill="none" stroke="{INK}" stroke-width="3"/>')
        c.add("ellipse", "#7a3320", ell(x + 14 * f, 872, 66, 34), 8)
        c.det(f'<circle cx="{x+14*f}" cy="868" r="13" fill="#f2c230" stroke="{INK}" stroke-width="4"/>')
        for k in (-1, 0, 1):
            tx = x + 14 * f + k * 30
            c.det(f'<path d="M{tx-9} 898 L{tx} 922 L{tx+9} 898Z" fill="#f5c92a" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    # feathered thigh skirt
    zig = "M205 690 " + "".join(f"L{205+i*20} {768 if i%2==0 else 724} " for i in range(0, 11)) + "L405 690Z"
    c.add("path", "#c9552a", path(zig), 8)
    c.det('<path d="M225 705 q15 22 30 0 M265 705 q15 22 30 0 M305 705 q15 22 30 0 M345 705 q15 22 30 0" stroke="#7a2a18" stroke-width="5" fill="none" stroke-linecap="round"/>')
    # torso: dark leather chest with rust feather scales
    c.add("path", "#2d1c1a", path("M222 505 Q300 480 378 505 L396 700 Q300 722 204 700Z"), 8)
    for row, y in enumerate((540, 585, 630)):
        n = 4 - (row % 2)
        for k in range(n):
            x = 300 + (k - (n - 1) / 2) * 52
            c.det(f'<path d="M{x-24} {y} q24 36 48 0" fill="#b84a22" stroke="{INK}" stroke-width="4"/>')
    c.add("rect", "#5a3a22", rect(204, 668, 192, 34, 12), 7)
    c.add("circle", "#e0aa3c", 'cx="300" cy="685" r="21"', 6, cut=False)
    c.det('<circle cx="300" cy="685" r="8" fill="#8a5a14"/>')
    # arms flung up, red-brown, tan hands with yellow claws
    c.tube("M232 550 Q112 530 90 392", "#8a2f26", 42)
    c.tube("M368 550 Q488 530 510 392", "#8a2f26", 42)
    for hx in (88, 512):
        c.add("ellipse", "#c9a23a", ell(hx, 352, 40, 52), 8)
        for k in (-1, 0, 1):
            tx = hx + k * 24
            c.det(f'<path d="M{tx-9} 308 L{tx} 276 L{tx+9} 308Z" fill="#f5c92a" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    # orange hackle ruff + shoulder feather tufts
    c.add("path", "#e0702a", path("M170 500 " + "".join(f"L{170+i*20} {585 if i%2==0 else 520} " for i in range(0, 13)) + "L430 500Z"), 8)
    c.det('<path d="M215 520 L225 565 M265 520 L275 575 M325 520 L335 575 M375 520 L385 565" stroke="#8a3a14" stroke-width="5" stroke-linecap="round"/>')
    for sx in (200, 400):
        c.add("path", "#a8321f", path(spiky(sx, 545, 56, 8, "#a8321f")), 7)
    # head: crimson, grey ear discs, tall single comb
    for ex in (108, 492):
        c.add("ellipse", "#e4e6ee", ell(ex, 335, 24, 34), 6)
    c.add("path", "#d22a2a", path("M262 168 Q282 20 300 -45 Q320 20 340 168Z"), 8)
    c.add("path", "#d22a2a", path("M222 178 Q214 100 250 96 Q252 150 262 175Z"), 7, cut=False)
    c.add("path", "#d22a2a", path("M378 178 Q386 100 350 96 Q348 150 338 175Z"), 7, cut=False)
    c.add("ellipse", grad("#ee5646", "#a8201c"), ell(300, 322, 192, 176), 9)
    shine(c, 222, 215, 58, 22)
    for x, look in ((228, (5, 4)), (372, (-5, 4))):
        c.det(f'<ellipse cx="{x}" cy="300" rx="42" ry="52" fill="#fff3d0" stroke="{INK}" stroke-width="7"/>')
        c.det(f'<ellipse cx="{x+look[0]}" cy="{300+look[1]}" rx="30" ry="38" fill="#f58a1c"/><ellipse cx="{x+look[0]}" cy="{300+look[1]}" rx="15" ry="20" fill="#16090a"/>')
        c.det(f'<circle cx="{x+look[0]-10}" cy="{300+look[1]-14}" r="10" fill="#fff"/><circle cx="{x+look[0]+10}" cy="{300+look[1]+12}" r="5" fill="#fff"/>')
    c.det('<path d="M170 240 L272 272 M430 240 L328 272" stroke="#6a1212" stroke-width="20" stroke-linecap="round"/>')
    c.add("path", "#f5c92a", path("M232 378 Q300 336 368 378 Q340 410 300 412 Q260 410 232 378Z"), 8, cut=False)
    c.add("path", "#6a1424", path("M250 406 Q300 442 350 406 Q336 468 300 472 Q264 468 250 406Z"), 7, cut=False)
    c.det('<ellipse cx="300" cy="450" rx="30" ry="16" fill="#f0708a"/>')
    c.add("path", "#f5c92a", path("M262 436 Q300 478 338 436 Q326 490 300 494 Q274 490 262 436Z"), 8, cut=False) if False else None
    c.add("path", "#d22a2a", path("M268 482 Q258 548 282 556 Q292 520 296 484Z"), 7, cut=False)
    c.add("path", "#d22a2a", path("M332 482 Q342 548 318 556 Q308 520 304 484Z"), 7, cut=False)
    c.det('<circle cx="150" cy="392" r="22" fill="#ff8a6a" opacity=".5"/><circle cx="450" cy="392" r="22" fill="#ff8a6a" opacity=".5"/>')
    c.det('<path d="M100 250 q-34 -10 -50 -44 M500 250 q34 -10 50 -44" stroke="#ffd26a" stroke-width="9" fill="none" stroke-linecap="round"/>')
    sparkle(c, 560, 180, 22)
    return c

CHARS = [("Barnaby", "Sheriff badger - the host", barnaby), ("Sally", "Waitress pig - donut tray", sally),
         ("Hank", "Hound - bowling ball buddy", hank), ("Ricky", "Rooster - the loud one", ricky)]
W, H = 2600, 1500
body = []
xs = [330, 950, 1570, 2190]
for (n, b, fn), x in zip(CHARS, xs):
    body.append(f'<g transform="translate({x-300},175)">{fn().render()}</g>')
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>',
       '<filter id="shadow" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="10" dy="14" stdDeviation="8" flood-color="#000" flood-opacity=".28"/></filter>',
       '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb347"/><stop offset="1" stop-color="#ff6f61"/></linearGradient>',
       *DEFS, '</defs>', f'<rect width="{W}" height="{H}" fill="url(#bg)"/>']
# sunburst rays + floor
import math
cx, cy = W / 2, 620
for k in range(24):
    a0, a1 = k * 2 * math.pi / 24, (k + 0.5) * 2 * math.pi / 24
    out.append(f'<path d="M{cx} {cy} L{cx+3000*math.cos(a0):.0f} {cy+3000*math.sin(a0):.0f} L{cx+3000*math.cos(a1):.0f} {cy+3000*math.sin(a1):.0f}Z" fill="#fff" opacity=".1"/>')
out.append(f'<rect y="1165" width="{W}" height="335" fill="#fff4d6"/>')
out += [f'<rect x="{x}" y="{y}" width="65" height="67" fill="#e8465c"/>' for y in range(1165, 1500, 67) for x in range(0, W, 65) if (x // 65 + y // 67) % 2 == 0]
out += body + ['</svg>']
open("cutouts_concept_v3.svg", "w", encoding="utf-8").write("\n".join(out))
print("ok")
