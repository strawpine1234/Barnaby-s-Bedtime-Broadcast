"""The cast poster: a flat cartoon of the four hosts as they looked on day one, under the title in bubble letters.

python tools/make_cast_poster.py            the drawn cartoon: art/cast_poster.svg and .png
python tools/make_cast_poster.py --photo    the title over blender/preview/cast_poster_render.png (from
                                            blender/render_cast_poster.py): art/cast_poster_photo.svg and .png
python tools/make_cast_poster.py --aged     the photo poster fifteen years on, for the booth wall: art/cast_poster_aged.png
Both are 1600 x 2260, made into PNGs by Microsoft Edge in headless mode.
The Understudy never aired, so it is not on the poster.
"""
import math
import os
import pathlib
import random
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "art"
W, H = 1600, 2260
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

INK = "#24163f" # The one outline colour, like an inked cartoon.
SW = 8 # Outline width.
GOLD = "#f7bd3a"


def solid(shapes, fill, extra=""):
    """Shapes filled as one, with a single ink outline round the outside (no seams where they overlap)."""
    body = "".join(shapes)
    return (f'<g fill="{INK}" stroke="{INK}" stroke-width="{SW * 2}" stroke-linejoin="round">{body}</g>'
            f'<g fill="{fill}" {extra}>{body}</g>')


def limb(d, color, width, cap="round"):
    """A rounded tube along a path: sleeves, arms, handles. cap="butt" makes a band (a cuff)."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + SW * 2}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="{cap}" stroke-linejoin="round"/>')


def line(d, width=6, color=INK, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def circle(x, y, r, fill="", extra=""):
    fill = f' fill="{fill}"' if fill else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"{fill} {extra}/>'


def ellipse(x, y, rx, ry, fill="", extra=""):
    fill = f' fill="{fill}"' if fill else ""
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}"{fill} {extra}/>'


def star_path(x, y, r, points=5, inner=0.48, turn=0.0):
    pts = []
    for i in range(points * 2):
        a = turn - math.pi / 2 + i * math.pi / points
        k = r if i % 2 == 0 else r * inner
        pts.append(f"{x + math.cos(a) * k:.1f},{y + math.sin(a) * k:.1f}")
    return "M" + " L".join(pts) + "Z"


def eye(x, y, r, look=(3, 4)):
    """A big friendly cartoon eye with two sparkles."""
    return (circle(x, y, r, "#ffffff", f'stroke="{INK}" stroke-width="5"')
            + circle(x + look[0], y + look[1], r * 0.62, "#1d1630")
            + circle(x + look[0] + r * 0.25, y + look[1] - r * 0.28, r * 0.24, "#ffffff")
            + circle(x + look[0] - r * 0.2, y + look[1] + r * 0.25, r * 0.1, "#ffffff"))


def mirror(d):
    """Mirror a path's x coordinates (paths here use absolute commands and plain number pairs)."""
    out, toks = [], d.replace(",", " ").split()
    i, expect_x = 0, True
    for t in toks:
        if t[0].isalpha():
            out.append(t)
            expect_x = True
            continue
        out.append(str(-float(t)) if expect_x else t)
        expect_x = not expect_x
    return " ".join(out)


def both(make):
    """Draw something on the left and its mirror image on the right."""
    return make(1) + make(-1)


_ids = iter(range(1, 100000))


def rim(body, colour, dx, dy, opacity=1.0):
    """Colour the strip of a shape that its own copy, moved by (dx, dy), leaves uncovered: a shadow or a lit edge.
    body uses no fill or stroke colours of its own (or currentColor), so the mask can paint it white and black."""
    i = next(_ids)
    return (f'<mask id="rim{i}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000">'
            f'<g fill="#fff" color="#fff">{body}</g><g fill="#000" color="#000" transform="translate({dx} {dy})">{body}</g></mask>'
            f'<rect x="-3000" y="-3000" width="6000" height="6000" fill="{colour}" opacity="{opacity}" mask="url(#rim{i})"/>')


def shaded(shapes, fill, shadow, light=None, off=(18, 12), extra=""):
    """A solid with a shadow down its lower right and a lit edge up its upper left (the light is up and to the left)."""
    body = "".join(shapes)
    out = solid(shapes, fill, extra)
    out += rim(body, shadow, -off[0], -off[1])
    if light:
        out += rim(body, light, off[0] * 0.5, off[1] * 0.6)
    return out


def shaded_limb(d, color, width, shadow, light=None, off=(14, 10), cap="round"):
    body = f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{width}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    out = limb(d, color, width, cap) + rim(body, shadow, -off[0], -off[1])
    if light:
        out += rim(body, light, off[0] * 0.5, off[1] * 0.5)
    return out


def bezier(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def fluff(x, y, r, n=7, k=0.42):
    """A fluffy pompom: a ring of puffs round a middle."""
    return [circle(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n), r * k * 1.4) for i in range(n)] + [circle(x, y, r)]


# --- The cast (each drawn standing on y = 0, centred on x = 0) ----------------------------------

def barnaby():
    gown, gown_d, gown_l = "#dc3b4b", "#a82640", "#f2707a"
    white, white_d, black, fur, fur_d, fur_l = "#f8f5ef", "#d8d1ca", "#2b2734", "#6b6d7e", "#4c4e5d", "#8d90a1"
    gold_d, pad = "#c98a14", "#e8a3b5"
    g = []
    # Slippers with pompoms.
    g.append(shaded([ellipse(-78, -24, 80, 32), ellipse(78, -24, 80, 32)], GOLD, gold_d, "#ffe08a"))
    g.append(both(lambda s: line(f"M {-s * 140} -30 Q {-s * 78} -52 {-s * 18} -30", 4, gold_d, 'stroke-dasharray="8 7"')))
    g.append(both(lambda s: shaded(fluff(-s * 112, -42, 13), "#ffffff", "#d9d3e6")))
    # Raised arms in gown sleeves: waving on the left, ringing the bell on the right.
    for s in (1, -1):
        d = f"M {-s * 110} -590 Q {-s * 215} -615 {-s * 248} -760"
        g.append(shaded_limb(d, gown, 96, gown_d, gown_l))
        g.append(line(f"M {-s * 168} -640 Q {-s * 196} -650 {-s * 206} -676", 5, gown_d) + line(f"M {-s * 196} -600 Q {-s * 222} -620 {-s * 230} -650", 5, gown_d))
        g.append(shaded_limb(f"M {-s * 243} -736 L {-s * 250} -782", GOLD, 100, gold_d, off=(10, 6), cap="butt"))
        g.append(line(f"M {-s * 200} -754 L {-s * 296} -764", 4, gold_d, 'stroke-dasharray="7 7"'))
    # The waving paw, palm out: pads and little claws.
    paw = [circle(-252, -822, 44), ellipse(-292, -850, 15, 22, 'transform="rotate(-35 -292 -850)"'),
           ellipse(-270, -876, 15, 24, 'transform="rotate(-15 -270 -876)"'), ellipse(-240, -882, 15, 24),
           ellipse(-212, -866, 14, 22, 'transform="rotate(25 -212 -866)"')]
    g.append(shaded(paw, fur, fur_d, fur_l, off=(12, 9)))
    g.append(ellipse(-252, -812, 22, 17, pad) + "".join(circle(x, y, 7, pad) for x, y in ((-288, -846), (-268, -866), (-240, -870), (-216, -858))))
    g.append("".join(line(f"M {x} {y} l {dx} {dy}", 5, "#fff4dc") for x, y, dx, dy in ((-302, -866, -6, -10), (-274, -896, -3, -12), (-240, -903, 0, -12), (-206, -884, 5, -10))))
    g.append(line("M -340 -860 Q -352 -830 -340 -800", 7) + line("M -362 -878 Q -380 -830 -362 -782", 7))
    # The gown: shading, folds, stars, trim.
    gown_path = "M -140 -640 C -185 -480 -215 -260 -210 -55 Q 0 -25 210 -55 C 215 -260 185 -480 140 -640 Q 0 -690 -140 -640 Z"
    g.append(shaded([f'<path d="{gown_path}"/>'], gown, gown_d, gown_l, off=(30, 10)))
    for d in ("M -112 -600 Q -128 -500 -108 -420", "M 118 -610 Q 140 -510 128 -420", "M -130 -370 Q -150 -220 -160 -70",
              "M -66 -368 Q -78 -210 -92 -58", "M 96 -372 Q 112 -220 120 -62", "M 156 -360 Q 176 -220 182 -70"):
        g.append(line(d, 5, gown_d, 'opacity="0.8"'))
    g.append(shaded_limb("M -206 -72 Q 0 -40 206 -72", GOLD, 18, gold_d))
    for x, y, r, a in ((-120, -250, 15, 0.2), (-75, -120, 12, -0.3), (125, -300, 14, 0.4), (150, -140, 12, 0.1),
                       (-150, -470, 12, -0.2), (-35, -270, 11, 0.6), (75, -200, 11, -0.5), (-160, -150, 10, 0.2), (-178, -320, 9, 0.5)):
        g.append(f'<path d="{star_path(x, y, r, turn=a)}" fill="{GOLD}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    # A breast pocket with a toothbrush in it.
    g.append(shaded_limb("M 128 -556 L 146 -626", "#4fb3e8", 14, "#2f84b8"))
    g.append(solid(['<rect x="136" y="-664" width="22" height="40" rx="6" transform="rotate(14 147 -644)"/>'], "#ffffff"))
    g.append("".join(line(f"M {139 + k * 5} -660 l 2 32", 2.5, "#9fd8f5") for k in range(4)))
    g.append(shaded(['<path d="M 92 -572 L 168 -580 L 172 -508 Q 132 -494 98 -504 Z"/>'], gown, gown_d, off=(10, 8)))
    g.append(shaded_limb("M 94 -570 L 166 -578", GOLD, 12, gold_d))
    # Chest fur, lapels, front edge.
    g.append(f'<path d="M -72 -660 L 0 -432 L 72 -660 Z" fill="{white}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    g.append(line("M -34 -618 Q -24 -604 -14 -616 Q -4 -602 6 -614 Q 16 -600 26 -612", 4, white_d))
    for s in (1, -1):
        g.append(shaded_limb(f"M {-s * 80} -655 L {-s * 4} -425", GOLD, 24, gold_d))
        g.append(line(f"M {-s * 80} -655 L {-s * 4} -425", 3, gold_d, 'stroke-dasharray="6 6"'))
    g.append(shaded_limb("M 2 -425 Q 18 -240 34 -46", GOLD, 20, gold_d))
    # A rope belt, knot and tassels.
    g.append(shaded_limb("M -193 -405 Q 0 -378 193 -405", GOLD, 26, gold_d))
    g.append(line("M -193 -405 Q 0 -378 193 -405", 22, gold_d, 'stroke-dasharray="4 11" opacity="0.7"'))
    g.append(shaded_limb("M 26 -390 Q 14 -340 6 -300", GOLD, 14, gold_d) + shaded_limb("M 34 -390 Q 52 -345 60 -305", GOLD, 14, gold_d))
    for x in (6, 60):
        g.append(shaded([f'<path d="M {x - 8} -308 L {x + 8} -308 L {x + 16} -262 L {x - 16} -262 Z"/>'], GOLD, gold_d, off=(8, 4)))
        g.append("".join(line(f"M {x + k * 6} -296 L {x + k * 9} -266", 2.5, gold_d) for k in (-1, 0, 1)))
    g.append(shaded([ellipse(30, -394, 24, 20)], GOLD, gold_d, "#ffe08a", off=(8, 6)))
    # Head: ears, white face with cheek tufts, black stripes over the eyes.
    head = "M 0 -660 C -95 -660 -168 -720 -163 -812 C -158 -905 -82 -955 0 -955 C 82 -955 158 -905 163 -812 C 168 -720 95 -660 0 -660 Z"
    tuft = "M -150 -800 L -190 -772 L -162 -758 L -186 -730 L -150 -734 L -158 -706 L -120 -716 Z"
    for s in (1, -1):
        g.append(shaded([circle(-s * 118, -925, 40)], black, "#17151c", "#4a4658", off=(10, 8)))
        g.append(circle(-s * 118, -922, 19, pad) + line(f"M {-s * 126} -930 L {-s * 116} -914 M {-s * 112} -934 L {-s * 110} -914", 3, "#c97a91"))
    g.append(shaded([f'<path d="{head}"/>', f'<path d="{tuft}"/>', f'<path d="{mirror(tuft)}"/>'], white, white_d, off=(22, 14)))
    g.append(f'<clipPath id="barnaby_head"><path d="{head}"/></clipPath>')
    stripe = "M -14 -742 C -62 -772 -125 -795 -175 -830 L -175 -990 L -36 -990 C -40 -880 -30 -800 -14 -742 Z"
    g.append(f'<g clip-path="url(#barnaby_head)"><g fill="{black}"><path d="{stripe}"/><path d="{mirror(stripe)}"/></g>'
             + line("M -60 -884 Q -92 -916 -128 -906", 9, "#4a4658") + line("M 60 -884 Q 92 -916 128 -906", 9, "#4a4658")
             + line("M -150 -840 Q -160 -860 -156 -880", 6, "#4a4658") + "</g>")
    g.append(f'<path d="{head}" fill="none" stroke="{INK}" stroke-width="{SW}"/>')
    g.append(line("M -12 -930 L -6 -905 M 8 -935 L 4 -910", 4, white_d))
    g.append(both(lambda s: ellipse(-s * 100, -742, 26, 15, "#ff8fa8", 'opacity="0.6"')))
    g.append(eye(-64, -822, 32, (4, 5)) + eye(64, -822, 32, (-2, 5)))
    g.append(line("M -94 -874 Q -66 -894 -38 -878", 9, "#ffffff") + line("M 94 -874 Q 66 -894 38 -878", 9, "#ffffff"))
    for s in (1, -1):
        for k, y in enumerate((-728, -712, -696)):
            g.append(line(f"M {-s * 52} {y} Q {-s * 90} {y - 8 + k * 6} {-s * 128} {y - 10 + k * 12}", 3))
        g.append("".join(circle(-s * x, y, 3, "#b7aea6") for x, y in ((40, -722), (52, -712), (38, -706))))
    g.append(shaded([ellipse(0, -738, 32, 21)], "#1d1630", "#000000", "#4a4458", off=(8, 6)))
    g.append(ellipse(-12, -746, 10, 5, "#ffffff", 'opacity="0.85"') + ellipse(-12, -730, 6, 4, "#000") + ellipse(12, -730, 6, 4, "#000"))
    g.append(line("M 0 -718 L 0 -706", 5))
    g.append(f'<path d="M -44 -706 Q 0 -648 44 -706 Q 0 -690 -44 -706 Z" fill="#8f2036" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    g.append('<path d="M -16 -700 L 16 -700 L 14 -689 L -14 -689 Z" fill="#ffffff"/>' + line("M 0 -700 L 0 -689", 2, "#d8d1ca"))
    g.append(ellipse(0, -674, 16, 8, "#ff7f98"))
    g.append(line("M -16 -662 L -10 -652 M 0 -660 L 0 -649 M 16 -662 L 10 -652", 3, white_d))
    # The brass bell, with a bow on its handle, swinging as it rings.
    bell = [shaded_limb("M 250 -880 L 250 -845", "#9a6233", 26, "#6e421f", "#c18a55"),
            shaded([f'<path d="M 205 -735 C 205 -800 225 -838 250 -838 C 275 -838 295 -800 295 -735 L 312 -716 L 188 -716 Z"/>',
                    circle(250, -704, 14)], GOLD, gold_d, "#ffe7a0", off=(16, 6)),
            line("M 192 -730 L 308 -730", 5), line("M 212 -790 L 288 -790", 3, gold_d), line("M 207 -770 L 293 -770", 3, gold_d),
            f'<path d="{star_path(250, -752, 11)}" fill="{gold_d}"/>',
            f'<path d="M 222 -748 C 222 -790 232 -816 246 -820" fill="none" stroke="#fff6c8" stroke-width="9" stroke-linecap="round"/>',
            solid(['<path d="M 250 -842 L 220 -858 L 222 -828 Z"/>', '<path d="M 250 -842 L 280 -858 L 278 -828 Z"/>', circle(250, -842, 9)], "#4fb3e8"),
            shaded([ellipse(250, -872, 50, 40)], fur, fur_d, fur_l, off=(12, 9)),
            line("M 216 -878 Q 222 -858 236 -856 M 236 -882 Q 240 -860 252 -856 M 256 -884 Q 260 -862 270 -858", 4),
            line("M 280 -884 Q 292 -870 284 -852", 4), ellipse(272, -896, 6, 4, "#fff4dc"), ellipse(252, -900, 6, 4, "#fff4dc")]
    g.append(f'<g transform="translate(0 40) rotate(20 250 -872)">{"".join(bell)}</g>')
    g.append(line("M 352 -760 Q 372 -735 356 -700", 7) + line("M 380 -785 Q 410 -735 384 -680", 7))
    for x, y, k in ((405, -880, 1.0), (330, -990, 0.8)):
        g.append(f'<g transform="translate({x} {y}) scale({k})">'
                 + shaded([ellipse(0, 0, 20, 15, 'transform="rotate(-20)"'), '<path d="M 14 -4 L 18 -70 L 44 -58 L 42 -44 L 24 -50 L 22 2 Z"/>'], GOLD, gold_d, off=(6, 4)) + "</g>")
    return "".join(g)


def wallace():
    brown, brown_d, brown_l, brown_dd = "#b97c4f", "#93603a", "#d6996a", "#6e4428"
    pad, pad_d, cream, cream_d = "#ecc196", "#cf9d6e", "#fffaf0", "#e4d8c2"
    g = []
    # Rear flippers, with their digits.
    rear = [ellipse(-150, -25, 98, 33, 'transform="rotate(-8 -150 -25)"'), ellipse(150, -25, 98, 33, 'transform="rotate(8 150 -25)"')]
    g.append(shaded(rear, brown_d, brown_dd, brown, off=(12, 8)))
    g.append(both(lambda s: "".join(line(f"M {-s * (205 + k * 12)} {-38 + k * 10} L {-s * (238 + k * 10)} {-34 + k * 12}", 4, brown_dd) for k in range(3))))
    # Body: shading, folds round the neck, a few freckles.
    g.append(shaded([ellipse(0, -300, 252, 287)], brown, brown_d, brown_l, off=(30, 18)))
    g.append(ellipse(0, -232, 178, 208, "#d8a171") + rim(ellipse(0, -232, 178, 208), "#c38956", -16, -12))
    for d in ("M -205 -445 Q -180 -425 -150 -432", "M -225 -400 Q -200 -385 -176 -392", "M 205 -445 Q 180 -425 150 -432", "M 225 -400 Q 200 -385 176 -392",
              "M -96 -92 Q 0 -70 96 -92", "M -70 -58 Q 0 -44 70 -58"):
        g.append(line(d, 5, "#9b6640" if abs(int(d.split()[1])) > 150 else "#c38956"))
    rng = random.Random(6)
    for _ in range(14):
        a = rng.uniform(0.9, 2.2) * (1 if rng.random() < 0.5 else -1)
        g.append(circle(math.sin(a) * 215, -300 - math.cos(a) * 240, rng.uniform(3, 5), brown_d))
    # The bib, with stitching and an embroidered heart.
    bib = "M -128 -505 Q -144 -288 0 -252 Q 144 -288 128 -505 Z"
    g.append(shaded([f'<path d="{bib}"/>'], cream, cream_d, off=(16, 10)))
    g.append(f'<path d="M -104 -470 Q -116 -305 0 -278 Q 116 -305 104 -470" fill="none" stroke="#e5485a" stroke-width="5" stroke-dasharray="14 9" stroke-linecap="round"/>')
    g.append(f'<path d="M 0 -340 C -30 -365 -42 -395 -20 -405 C -8 -410 0 -400 0 -392 C 0 -400 8 -410 20 -405 C 42 -395 30 -365 0 -340 Z" fill="#e5485a" stroke="{INK}" stroke-width="4"/>')
    g.append(ellipse(-16, -392, 6, 4, "#ffffff", 'opacity="0.7"'))
    # Supper: a steaming bowl held out in both flippers, a spoon in it.
    flipper = "M -215 -400 C -262 -330 -250 -240 -150 -196 C -120 -186 -104 -214 -124 -236 C -170 -270 -186 -320 -178 -380 Z"
    g.append(shaded([f'<path d="{flipper}"/>', f'<path d="{mirror(flipper)}"/>'], brown_d, brown_dd, brown, off=(12, 8)))
    for x in (-50, 0, 50):
        g.append(line(f"M {x} -255 C {x - 20} -290 {x + 20} -320 {x} -350 C {x - 14} -372 {x + 8} -392 {x} -410", 7, "#ffffff", 'opacity="0.9"'))
    g.append(shaded_limb("M 62 -236 L 120 -330", "#d3d9e2", 14, "#9aa4b4", "#ffffff"))
    g.append(shaded([ellipse(124, -338, 16, 11, 'transform="rotate(-60 124 -338)"')], "#d3d9e2", "#9aa4b4", off=(5, 4)))
    g.append(ellipse(0, -232, 128, 26, "#f2a24a", f'stroke="{INK}" stroke-width="{SW}"'))
    g.append(ellipse(0, -228, 110, 17, "#e98f33", 'opacity="0.6"'))
    for x, y, r, c in ((-62, -236, 11, "#ff8a3d"), (-30, -228, 9, "#ff8a3d"), (34, -232, 10, "#ff8a3d"), (82, -236, 8, "#ff8a3d")):
        g.append(circle(x, y, r, c, f'stroke="#c9601f" stroke-width="2.5"') + circle(x, y, r * 0.4, "#ffb070"))
    for x, y in ((-46, -240), (-8, -244), (14, -226), (56, -224), (-88, -228)):
        g.append(circle(x, y, 6, "#7cc95a", 'stroke="#4f9a35" stroke-width="2"'))
    g.append(ellipse(4, -238, 20, 7, "#ffd08a") + ellipse(-90, -238, 10, 4, "#fff0c9", 'opacity="0.8"'))
    bowl = '<path d="M -134 -226 Q -128 -130 0 -124 Q 128 -130 134 -226 Q 0 -200 -134 -226 Z"/>'
    g.append(shaded([bowl], "#4fb3e8", "#2f84b8", "#9fdcff", off=(18, 10)))
    g.append(line("M -118 -184 Q 0 -160 118 -184", 10, "#ffffff", 'opacity="0.9"'))
    g.append("".join(circle(x, -168 - (x / 118) ** 2 * 14, 5, "#2f84b8") for x in range(-90, 100, 30)))
    g.append(both(lambda s: shaded([ellipse(-s * 132, -210, 32, 26, f'transform="rotate({s * 20} {-s * 132} -210)"')], brown_d, brown_dd, brown, off=(8, 6))
                  + "".join(line(f"M {-s * (118 + k * 12)} -228 Q {-s * (112 + k * 14)} -210 {-s * (120 + k * 12)} -192", 3.5, brown_dd) for k in range(3))))
    # Head and chef's hat.
    g.append(shaded([ellipse(0, -555, 178, 146)], brown, brown_d, brown_l, off=(24, 16)))
    hat = ['<rect x="-102" y="-718" width="204" height="56" rx="14"/>', circle(-76, -768, 60), circle(0, -804, 74), circle(76, -768, 60)]
    g.append(shaded(hat, "#ffffff", "#d9d9ea", off=(18, 12)))
    g.append(line("M -100 -716 L 100 -716", 5) + line("M -92 -690 L 92 -690", 3, "#c9c9dc", 'stroke-dasharray="9 7"'))
    for x in (-62, -22, 22, 62):
        g.append(line(f"M {x} -712 Q {x * 0.8} {-760 - abs(x) * 0.2} {x * 0.6} -800", 4, "#c9c9dc"))
    g.append(line("M -40 -790 Q -30 -760 -42 -730", 4) + line("M 40 -790 Q 30 -760 42 -730", 4))
    g.append(both(lambda s: ellipse(-s * 132, -520, 26, 15, "#ff8fa8", 'opacity="0.55"')))
    g.append(eye(-68, -612, 26, (3, 4)) + eye(68, -612, 26, (-2, 4)))
    g.append(shaded_limb("M -98 -656 Q -70 -682 -40 -666", brown_dd, 11, "#4d2f1b") + shaded_limb("M 98 -656 Q 70 -682 40 -666", brown_dd, 11, "#4d2f1b"))
    g.append(line("M -88 -628 Q -68 -638 -48 -630", 3, brown_dd) + line("M 88 -628 Q 68 -638 48 -630", 3, brown_dd))
    # Tusks, whisker pads, nose.
    tusk = "M -50 -462 C -58 -420 -62 -378 -50 -340 C -36 -378 -26 -420 -22 -456 Z"
    for s in (1, -1):
        d = tusk if s > 0 else mirror(tusk)
        g.append(shaded([f'<path d="{d}"/>'], cream, cream_d, off=(6, 4)))
        g.append(line(f"M {-s * 52} -418 Q {-s * 42} -414 {-s * 32} -420 M {-s * 53} -392 Q {-s * 45} -388 {-s * 38} -394", 3, "#d6c7a8"))
    g.append(shaded([circle(-54, -505, 63), circle(54, -505, 63)], pad, pad_d, "#fbdcb8", off=(14, 12)))
    for s in (1, -1):
        for dx, dy in ((30, -520), (50, -495), (72, -520), (36, -470), (66, -472), (90, -498), (92, -540), (58, -545), (20, -495)):
            g.append(circle(-s * dx, dy, 4.5, brown_d))
        for k, (y0, y1) in enumerate(((-530, -556), (-512, -518), (-494, -484), (-476, -452))):
            g.append(line(f"M {-s * 112} {y0} Q {-s * 152} {y0 + (y1 - y0) * 0.4 - 6} {-s * 192} {y1}", 4))
    g.append(shaded([ellipse(0, -560, 35, 23)], "#3a2526", "#1e1314", "#6a4a4a", off=(8, 6)))
    g.append(ellipse(-10, -567, 11, 5, "#ffffff", 'opacity="0.8"') + ellipse(-13, -553, 6, 4, "#120a0a") + ellipse(13, -553, 6, 4, "#120a0a"))
    g.append(line("M -22 -446 Q 0 -430 22 -446", 6))
    return "".join(g)


def odette():
    buff, buff_d, buff_l, buff_dd = "#e5aa5f", "#c68541", "#f6c886", "#9a6128"
    disc, disc_d, teal, teal_d = "#fffaf0", "#eedfcb", "#27a8a0", "#167b77"
    g = []
    # Tail feathers and feet.
    g.append(shaded(['<path d="M -70 -120 L -110 -10 L -40 -60 L 0 10 L 40 -60 L 110 -10 L 70 -120 Z"/>'], buff_d, buff_dd, off=(10, 8)))
    g.append(line("M -60 -100 L -92 -26 M 0 -90 L 0 -6 M 60 -100 L 92 -26", 4, buff_dd))
    for s in (1, -1):
        toes = [ellipse(-s * 60 + d * 26, -14, 14, 24, f'transform="rotate({d * 18} {-s * 60 + d * 26} -14)"') for d in (-1, 0, 1)]
        g.append(shaded(toes, "#f29b38", "#c66f1a", off=(6, 5)))
        g.append("".join(ellipse(-s * 60 + d * 34, 10, 6, 8, "#3a2a2a") for d in (-1, 0, 1)))
    # Body, with a speckled, scalloped breast.
    g.append(shaded([ellipse(0, -330, 162, 312)], buff, buff_d, buff_l, off=(28, 16)))
    g.append(ellipse(0, -270, 106, 222, "#fbf0dc") + rim(ellipse(0, -270, 106, 222), "#ecd9bb", -12, -10))
    for row in range(5):
        y = -440 + row * 64
        for x in range(-84 + (row % 2) * 21, 90, 42):
            if (x / 100) ** 2 + ((y + 270) / 210) ** 2 < 0.9:
                g.append(line(f"M {x - 16} {y} Q {x} {y + 16} {x + 16} {y}", 3, "#e9d2ac"))
    rng = random.Random(4)
    for _ in range(26):
        x, y = rng.uniform(-80, 80), rng.uniform(-450, -90)
        if (x / 100) ** 2 + ((y + 270) / 215) ** 2 < 0.85:
            g.append(line(f"M {x - 7:.0f} {y - 4:.0f} Q {x:.0f} {y + 4:.0f} {x + 7:.0f} {y - 4:.0f}", 4, buff_d))
    # Wings, with spotted coverts and long flight feathers.
    wing = "M -128 -545 C -205 -470 -215 -330 -168 -252 C -140 -290 -112 -332 -88 -385 Z"
    for s in (1, -1):
        d = wing if s > 0 else mirror(wing)
        feathers = [ellipse(-s * (170 - k * 16), -300 + k * 18, 15, 62, f'transform="rotate({s * (14 - k * 8)} {-s * (170 - k * 16)} {-300 + k * 18})"') for k in range(3)]
        g.append(shaded(feathers, buff_l, buff_d, off=(8, 6)))
        g.append(shaded([f'<path d="{d}"/>'], buff_d, buff_dd, buff, off=(14, 8)))
        for k in range(3):
            y = -500 + k * 50
            g.append(line(f"M {-s * (136 + k * 6)} {y} Q {-s * (156 + k * 8)} {y + 18} {-s * (176 + k * 2)} {y + 8}", 3.5, buff_dd))
        g.append("".join(circle(-s * x, y, 4.5, "#fff3dd") for x, y in ((150, -480), (168, -430), (146, -420), (176, -380), (158, -360))))
    # The storybook, open at a picture of the moon.
    g.append(shaded(['<path d="M -158 -338 L 0 -306 L 158 -338 L 158 -196 L 0 -164 L -158 -196 Z"/>'], "#d9435a", "#a82640", off=(12, 8)))
    g.append(both(lambda s: f'<path d="M {-s * 158} -224 L {-s * 158} -196 L {-s * 130} -190 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'))
    for k, (dy, c) in enumerate(((10, "#efe5d3"), (5, "#f6eee0"))):
        g.append(f'<path d="M -140 {-212 + dy} Q -70 {-224 + dy} 0 {-186 + dy} Q 70 {-224 + dy} 140 {-212 + dy}" fill="none" stroke="{INK}" stroke-width="3"/>')
    pages = "M -140 -348 Q -70 -360 0 -322 Q 70 -360 140 -348 L 140 -212 Q 70 -224 0 -186 Q -70 -224 -140 -212 Z"
    g.append(f'<path d="{pages}" fill="#fffaf0" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    g.append(rim(f'<path d="{pages}"/>', "#efe3cf", -10, 0))
    g.append(line("M 0 -322 L 0 -186", 4))
    g.append(circle(-72, -286, 26, "#ffd85e", f'stroke="{INK}" stroke-width="3"') + circle(-60, -294, 22, "#fffaf0"))
    g.append("".join(f'<path d="{star_path(x, y, 7)}" fill="#7a68cc"/>' for x, y in ((-108, -312), (-36, -308), (-112, -256), (-40, -250))))
    g.append(line("M -116 -224 Q -72 -236 -24 -214", 4, "#b9a9c9"))
    for k in range(4):
        y = -318 + k * 26
        g.append(line(f"M 18 {y + 12} Q 64 {y - 8} 118 {y}", 4, "#b9a9c9"))
    g.append(f'<path d="{star_path(70, -210, 14)}" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
    g.append(shaded_limb("M 4 -186 Q 10 -150 2 -120", "#4fb3e8", 12, "#2f84b8") + f'<path d="M -6 -124 L 2 -108 L 12 -124 Z" fill="#4fb3e8" stroke="{INK}" stroke-width="3"/>')
    tips = [ellipse(-152, -262, 30, 44, 'transform="rotate(-15 -152 -262)"'), ellipse(152, -262, 30, 44, 'transform="rotate(15 152 -262)"')]
    g.append(shaded(tips, buff_d, buff_dd, buff, off=(8, 6)))
    g.append(both(lambda s: line(f"M {-s * 168} -282 Q {-s * 150} -270 {-s * 136} -276 M {-s * 168} -256 Q {-s * 150} -244 {-s * 134} -250", 3, buff_dd)))
    # Shawl: polka dots, a striped border, knotted fringe, a brooch.
    shawl = "M -168 -548 Q 0 -470 168 -548 L 180 -462 Q 120 -396 0 -372 Q -120 -396 -180 -462 Z"
    g.append(shaded([f'<path d="{shawl}"/>'], teal, teal_d, "#5fcfc6", off=(20, 12)))
    g.append(f'<clipPath id="odette_shawl"><path d="{shawl}"/></clipPath>')
    g.append('<g clip-path="url(#odette_shawl)">'
             + "".join(circle(x, y, 6, "#ffffff", 'opacity="0.75"') for x in range(-170, 180, 34) for y in range(-540, -400, 30))
             + line("M -190 -470 Q -120 -404 0 -380 Q 120 -404 190 -470", 30, teal_d)
             + line("M -190 -470 Q -120 -404 0 -380 Q 120 -404 190 -470", 6, "#ffd85e", 'stroke-dasharray="12 10"') + "</g>")
    g.append(f'<path d="{shawl}" fill="none" stroke="{INK}" stroke-width="5"/>')
    for i in range(-8, 9):
        t = (i + 8) / 16
        x = -180 + t * 360
        y = -462 + (1 - (2 * t - 1) ** 2) * 90 + 2
        g.append(line(f"M {x:.0f} {y:.0f} L {x * 1.03:.0f} {y + 26:.0f}", 6, teal_d) + circle(x * 1.01, y + 8, 4.5, teal_d))
    g.append(shaded([circle(0, -400, 19)], GOLD, "#c98a14", off=(6, 5)) + circle(0, -400, 9, "#e5485a", f'stroke="{INK}" stroke-width="3"') + circle(-3, -403, 3, "#ffffff"))
    # Head: tufts, speckles, the heart-shaped face with its feathered ruff.
    head = [ellipse(0, -690, 178, 150), circle(-50, -834, 22), circle(-16, -842, 24), circle(22, -840, 22)]
    g.append(shaded(head, buff, buff_d, buff_l, off=(24, 14)))
    g.append(line("M -36 -826 Q -30 -810 -20 -804 M 4 -828 Q 6 -812 12 -806", 3.5, buff_d))
    rng = random.Random(9)
    for _ in range(22):
        a = rng.uniform(-2.7, -0.45)
        r = rng.uniform(0.75, 0.93)
        g.append(circle(math.cos(a) * 170 * r, -690 + math.sin(a) * 142 * r, rng.uniform(3.5, 5.5), "#ffffff", 'opacity="0.75"'))
    heart = "M 0 -556 C -62 -588 -152 -638 -148 -712 C -143 -785 -62 -795 0 -748 C 62 -795 143 -785 148 -712 C 152 -638 62 -588 0 -556 Z"
    g.append(f'<path d="{heart}" fill="{disc}" stroke="{buff_d}" stroke-width="12"/>')
    g.append(f'<clipPath id="odette_face"><path d="{heart}"/></clipPath><g clip-path="url(#odette_face)">')
    for s in (1, -1):
        for k in range(11):
            a = math.pi * (0.55 + k * 0.105)
            x0, y0 = -s * 56 + math.cos(a) * s * 55, -690 + math.sin(a) * 55
            x1, y1 = -s * 56 + math.cos(a) * s * 110, -690 + math.sin(a) * 110
            g.append(line(f"M {x0:.0f} {y0:.0f} L {x1:.0f} {y1:.0f}", 3, disc_d))
    g.append(rim(f'<path d="{heart}"/>', disc_d, -14, -10) + "</g>")
    g.append(f'<path d="{heart}" fill="none" stroke="{INK}" stroke-width="4"/>')
    g.append(both(lambda s: ellipse(-s * 100, -640, 22, 13, "#ff8fa8", 'opacity="0.55"')))
    g.append(eye(-56, -690, 33, (3, 4)) + eye(56, -690, 33, (-2, 4)))
    for s in (1, -1):
        g.append("".join(line(f"M {-s * (56 + 28 * math.cos(a)):.0f} {-690 - 28 * math.sin(a):.0f} l {-s * 12 * math.cos(a):.0f} {-12 * math.sin(a):.0f}", 4)
                         for a in (0.75, 1.0, 1.25)))
    # Reading glasses on a beaded chain.
    for s in (1, -1):
        d = f"M {-s * 104} -688 Q {-s * 168} -610 {-s * 150} -536"
        g.append(line(d, 10, INK, 'stroke-dasharray="0.1 13"') + line(d, 6, "#e8b43a", 'stroke-dasharray="0.1 13"'))
    for x in (-56, 56):
        g.append(circle(x, -690, 48, "none", f'stroke="{INK}" stroke-width="16"'))
        g.append(circle(x, -690, 48, "#ffffff", f'fill-opacity="0.12" stroke="#e8b43a" stroke-width="7"'))
        g.append(circle(x, -690, 48, "none", f'stroke="#fff3c4" stroke-width="2.5" stroke-dasharray="40 260"'))
        g.append(line(f"M {x - 26} -712 L {x - 10} -728", 5, "#ffffff", 'opacity="0.8"') + line(f"M {x - 30} -694 L {x - 22} -702", 4, "#ffffff", 'opacity="0.7"'))
    g.append(line("M -10 -702 Q 0 -716 10 -702", 6, "#e8b43a"))
    g.append(shaded(['<path d="M -17 -650 Q 0 -586 17 -650 Q 0 -660 -17 -650 Z"/>'], "#f4b25a", "#c98a2e", off=(6, 4)))
    g.append(circle(-6, -646, 2.5, "#8a5a1e") + circle(6, -646, 2.5, "#8a5a1e"))
    return "".join(g)


def pippin():
    bronze, scale_c, bronze_d, bronze_l, cream, cream_d = "#c7813a", "#e2a253", "#9b5d24", "#f2c27a", "#f9e6c4", "#e8cc9c"
    g = []
    # Tail: a curl of scales, biggest at the body.
    tail = []
    for i in range(13, -1, -1):
        t = i / 13
        x, y = bezier((80, -70), (270, -60), (215, -265), t)
        r = 48 - 30 * t
        tail.append(circle(x, y, r, scale_c, f'stroke="{INK}" stroke-width="6"'))
        tail.append(line(f"M {x - r * 0.55:.0f} {y - r * 0.1:.0f} Q {x - r * 0.5:.0f} {y - r * 0.55:.0f} {x:.0f} {y - r * 0.62:.0f}", 4, bronze_l))
        tail.append(line(f"M {x - r * 0.55:.0f} {y + r * 0.1:.0f} Q {x:.0f} {y + r * 0.55:.0f} {x + r * 0.55:.0f} {y + r * 0.1:.0f}", 4, bronze_d))
    g.append("".join(tail))
    # Legs with little claws.
    g.append(shaded([ellipse(-58, -26, 48, 30), ellipse(58, -26, 48, 30)], bronze_d, "#7a4519", bronze, off=(10, 8)))
    g.append(both(lambda s: "".join(line(f"M {-s * (40 + k * 18)} -6 L {-s * (42 + k * 18)} 10", 9, INK) + line(f"M {-s * (40 + k * 18)} -6 L {-s * (42 + k * 18)} 10", 5, cream) for k in range(3))))
    # Raised arms, scaled, with cream paws.
    for s in (1, -1):
        p0, p1, p2 = (-s * 98, -230), (-s * 168, -278), (-s * 186, -382)
        g.append(shaded_limb(f"M {p0[0]} {p0[1]} Q {p1[0]} {p1[1]} {p2[0]} {p2[1]}", bronze, 54, bronze_d, bronze_l))
        for t in (0.3, 0.52, 0.74):
            x, y = bezier(p0, p1, p2, t)
            g.append(f'<path d="M {x - 16:.0f} {y - 8:.0f} Q {x - 14:.0f} {y + 12:.0f} {x:.0f} {y + 14:.0f} Q {x + 14:.0f} {y + 12:.0f} {x + 16:.0f} {y - 8:.0f}" '
                     f'fill="{scale_c}" stroke="{INK}" stroke-width="3.5" transform="rotate({s * -30} {x:.0f} {y:.0f})"/>')
        g.append(shaded([circle(-s * 190, -404, 28)], cream, cream_d, off=(8, 6)))
        g.append(ellipse(-s * 190, -398, 12, 9, "#f4b8c2"))
        g.append("".join(line(f"M {-s * (172 + k * 15)} -428 L {-s * (170 + k * 17)} -446", 10, INK) + line(f"M {-s * (172 + k * 15)} -428 L {-s * (170 + k * 17)} -446", 5, "#ffffff") for k in range(3)))
    # Scaly body round a cream belly.
    body = ellipse(0, -172, 136, 156)
    g.append(solid([body], bronze))
    g.append(f'<clipPath id="pippin_body">{body}</clipPath><g clip-path="url(#pippin_body)">')
    for row, y in enumerate(range(-330, 0, 34)):
        for x in range(-150 + (row % 2) * 19, 170, 38):
            g.append(f'<path d="M {x - 19} {y} Q {x - 19} {y + 30} {x} {y + 34} Q {x + 19} {y + 30} {x + 19} {y}" fill="{scale_c}" stroke="{INK}" stroke-width="4"/>')
            g.append(line(f"M {x - 12} {y + 6} Q {x - 11} {y + 20} {x - 3} {y + 26}", 3.5, bronze_l))
    g.append("</g>" + rim(body, bronze_d, -26, -14, 0.75))
    g.append(shaded([ellipse(0, -150, 82, 116)], cream, cream_d, off=(14, 10)).replace(f'stroke-width="{SW * 2}"', 'stroke-width="10"', 1))
    for y, w in ((-100, 30), (-150, 40), (-200, 36), (-60, 22)):
        g.append(line(f"M {-w} {y} Q 0 {y + 14} {w} {y}", 4, "#e3c79c"))
    # Head (smooth, no scales on top), the button eye, the party hat.
    for s in (1, -1):
        g.append(shaded([circle(-s * 96, -386, 22)], bronze, bronze_d, off=(6, 5)) + circle(-s * 96, -386, 11, "#f4b8c2"))
    g.append(shaded([ellipse(0, -345, 112, 96)], bronze, bronze_d, bronze_l, off=(20, 14)))
    g.append(ellipse(0, -322, 84, 66, cream) + rim(ellipse(0, -322, 84, 66), cream_d, -12, -8))
    g.append(both(lambda s: ellipse(-s * 66, -300, 16, 10, "#ff8fa8", 'opacity="0.65"')))
    g.append(eye(-42, -360, 23, (3, 3)))
    g.append(line("M -62 -396 Q -44 -408 -26 -398", 5) + line("M 24 -398 Q 42 -408 60 -396", 5))
    g.append(shaded([circle(42, -360, 23)], "#e8475a", "#b8263a", "#ff8a98", off=(7, 6)) + circle(42, -360, 15, "none", f'stroke="#b8263a" stroke-width="4"'))
    g.append("".join(circle(42 + dx, -360 + dy, 3.6, "#ffe3e6") for dx, dy in ((-6, -6), (6, -6), (-6, 6), (6, 6))))
    g.append(line("M 36 -354 L 48 -366", 2.5, "#ffffff") + line("M 36 -366 L 48 -354", 2.5, "#ffffff"))
    g.append(line("M 28 -372 Q 32 -378 38 -380", 3.5, "#ffffff", 'opacity="0.8"'))
    snout = '<path d="M -30 -332 C -28 -300 -14 -284 0 -282 C 14 -284 28 -300 30 -332 Z"/>'
    g.append(shaded([snout], "#f0cd9b", "#d6ad78", off=(8, 5)))
    g.append(line("M -26 -318 Q 0 -310 26 -318", 3, "#d6ad78") + line("M -22 -302 Q 0 -296 22 -302", 3, "#d6ad78"))
    g.append(ellipse(0, -288, 15, 10, "#5c2e2c") + ellipse(-4, -291, 5, 3, "#ffffff") + circle(-5, -285, 2.5, "#2a1414") + circle(5, -285, 2.5, "#2a1414"))
    g.append(f'<path d="M -26 -268 Q 0 -244 26 -268 Q 0 -260 -26 -268 Z" fill="#8f2036" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    hat = "M -56 -424 L 22 -598 L 64 -414 Q 4 -400 -56 -424 Z"
    g.append(solid([f'<path d="{hat}"/>'], "#ef4b5f"))
    g.append(f'<clipPath id="pippin_hat"><path d="{hat}"/></clipPath><g clip-path="url(#pippin_hat)"><g fill="#ffd84a">')
    for k in range(4):
        y = -440 - k * 44
        g.append(f'<path d="M -80 {y} L 90 {y - 40} L 90 {y - 22} L -80 {y + 18} Z"/>')
    g.append("</g>" + "".join(circle(x, y, 4.5, "#ffffff") for x, y in ((-14, -470), (30, -486), (6, -520), (36, -440), (-32, -440), (24, -556)))
             + rim(f'<path d="{hat}"/>', "#b8263a", -14, 0, 0.5) + "</g>")
    g.append(f'<path d="{hat}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>')
    g.append(shaded(fluff(22, -604, 16), "#ffffff", "#d9d3e6", off=(8, 6)))
    # Confetti, because every round is a party.
    rng = random.Random(3)
    colours = ["#ff5a8f", "#3fb9ff", "#6fd85c", "#ffd43b", "#b67dff", "#ff9b21"]
    placed = 0
    while placed < 16:
        x, y = rng.uniform(-260, 260), rng.uniform(-680, -440)
        if abs(x) < 80 and y > -620:
            continue
        placed += 1
        g.append(f'<rect x="{x - 9:.0f}" y="{y - 5:.0f}" width="18" height="10" rx="2" fill="{rng.choice(colours)}" stroke="{INK}" stroke-width="3" '
                 f'transform="rotate({rng.uniform(-70, 70):.0f} {x:.0f} {y:.0f})"/>')
    return "".join(g)


# --- The set ------------------------------------------------------------------------------------

def backdrop():
    g = ['<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#0d1243"/><stop offset="0.45" stop-color="#2a1c6c"/><stop offset="0.8" stop-color="#55308a"/><stop offset="1" stop-color="#7a3f93"/></linearGradient>',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    rng = random.Random(11)
    for _ in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, 1700)
        g.append(circle(x, y, rng.uniform(1.5, 3.5), "#fff4c9", f'opacity="{rng.uniform(0.4, 0.9):.2f}"'))
    for _ in range(34):
        x, y, r = rng.uniform(150, W - 150), rng.uniform(40, 1500), rng.uniform(9, 22)
        g.append(f'<path d="{star_path(x, y, r, turn=rng.uniform(-0.4, 0.4))}" fill="#ffe27a" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    # A sleepy crescent moon.
    mx, my = 1350, 1015
    g.append(f'<mask id="moon_ink"><rect width="{W}" height="{H}" fill="#fff"/>{circle(mx + 58, my - 40, 84, "#000")}</mask>'
             f'<mask id="moon_gold"><rect width="{W}" height="{H}" fill="#fff"/>{circle(mx + 58, my - 40, 92, "#000")}</mask>')
    g.append(circle(mx, my, 150, "#ffe9a0", 'opacity="0.10"'))
    g.append(circle(mx, my, 110, INK, 'mask="url(#moon_ink)"') + circle(mx, my, 102, "#ffd85e", 'mask="url(#moon_gold)"'))
    g.append(line(f"M {mx - 82} {my + 2} Q {mx - 66} {my + 18} {mx - 50} {my + 6}", 6))
    g.append(ellipse(mx - 58, my + 36, 14, 8, "#ff9db0", 'opacity="0.7"'))
    g.append(line(f"M {mx - 40} {my + 62} Q {mx - 22} {my + 70} {mx - 8} {my + 58}", 6))
    # The station's radio mast, sending the show out.
    tx = 255
    g.append(f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" fill="none">'
             f'<path d="M {tx - 70} 1720 L {tx} 1180 L {tx + 70} 1720"/>'
             + "".join(f'<path d="M {tx - 70 + k * 12} {1720 - k * 92} L {tx + 70 - (k + 1) * 12} {1720 - (k + 1) * 92} M {tx + 70 - k * 12} {1720 - k * 92} L {tx - 70 + (k + 1) * 12} {1720 - (k + 1) * 92}"/>' for k in range(5))
             + "</g>")
    g.append(f'<g stroke="#b9acec" stroke-width="3" stroke-linejoin="round" fill="none"><path d="M {tx - 70} 1720 L {tx} 1180 L {tx + 70} 1720"/>'
             + "".join(f'<path d="M {tx - 70 + k * 12} {1720 - k * 92} L {tx + 70 - (k + 1) * 12} {1720 - (k + 1) * 92} M {tx + 70 - k * 12} {1720 - k * 92} L {tx - 70 + (k + 1) * 12} {1720 - (k + 1) * 92}"/>' for k in range(5))
             + "</g>")
    g.append(circle(tx, 1170, 30, "#ff5470", 'opacity="0.35"') + circle(tx, 1170, 16, "#ff5470", f'stroke="{INK}" stroke-width="5"'))
    for k in range(3):
        r = 60 + k * 45
        g.append(line(f"M {tx - r * 0.7:.0f} {1170 - r * 0.7:.0f} A {r} {r} 0 0 1 {tx + r * 0.7:.0f} {1170 - r * 0.7:.0f}", 7, "#ffd85e", f'opacity="{0.9 - k * 0.25:.2f}"'))
    # Painted clouds along the back of the stage.
    for cx, cy, k in ((260, 1720, 1.2), (690, 1760, 0.9), (1130, 1730, 1.1), (1460, 1700, 1.0), (40, 1640, 0.8)):
        puffs = [circle(cx + dx * k, cy + dy * k, r * k) for dx, dy, r in ((-120, 20, 70), (-50, -30, 95), (50, -10, 85), (130, 25, 65), (0, 40, 80))]
        g.append(solid(puffs, "#5d4bb0"))
        g.append(circle(cx - 60 * k, cy - 50 * k, 48 * k, "#7a68cc", 'opacity="0.8"') + circle(cx + 40 * k, cy - 35 * k, 40 * k, "#7a68cc", 'opacity="0.8"'))
    # Stage floor in perspective, with a spotlight.
    g.append('<linearGradient id="boards" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9c5a33"/><stop offset="1" stop-color="#d08d52"/></linearGradient>')
    g.append(f'<path d="M 0 1830 L {W} 1830 L {W} 2140 L 0 2140 Z" fill="url(#boards)" stroke="{INK}" stroke-width="{SW}"/>')
    for k in range(-12, 13):
        x0, x1 = 800 + k * 70, 800 + k * 150
        g.append(line(f"M {x0} 1830 L {x1} 2140", 4, "#7d4426", 'opacity="0.55"'))
    for y in (1880, 1945, 2030):
        g.append(line(f"M 0 {y} L {W} {y}", 3, "#7d4426", 'opacity="0.35"'))
    g.append('<radialGradient id="spot"><stop offset="0" stop-color="#fff6d8" stop-opacity="0.55"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></radialGradient>')
    g.append(ellipse(800, 1985, 720, 150, "url(#spot)"))
    g.append(f'<path d="M 560 0 L 1040 0 L 1460 1990 L 140 1990 Z" fill="#fff6d8" opacity="0.06"/>')
    return "".join(g)


def front():
    """Curtains, the stage apron and its footlights: drawn over everything."""
    g = []
    for s in (1, -1):
        def X(x):
            return x if s > 0 else W - x
        curtain = f"M {X(0)} 0 L {X(175)} 0 C {X(175)} 500 {X(150)} 1050 {X(92)} 1260 C {X(140)} 1500 {X(160)} 1800 {X(180)} 2140 L {X(0)} 2140 Z"
        g.append(solid([f'<path d="{curtain}"/>'], "#c42a3f"))
        for k in range(3):
            x = 25 + k * 40
            g.append(line(f"M {X(x)} 10 C {X(x)} 500 {X(x - 15)} 1000 {X(x * 0.5)} 1250 C {X(x * 0.7)} 1500 {X(x)} 1800 {X(x + 10)} 2130", 10, "#931c33", 'opacity="0.8"'))
        g.append(limb(f"M {X(-10)} 1250 Q {X(50)} 1272 {X(96)} 1258", GOLD, 26))
        g.append(limb(f"M {X(96)} 1262 Q {X(104)} 1300 {X(98)} 1340", GOLD, 12))
        g.append(solid([f'<path d="M {X(86)} 1336 L {X(110)} 1336 L {X(120)} 1400 L {X(76)} 1400 Z"/>', circle(X(98), 1332, 14)], GOLD))
    # Apron, with footlights and a little goodnight.
    g.append(f'<rect x="-10" y="2140" width="{W + 20}" height="140" fill="#8a2036" stroke="{INK}" stroke-width="{SW}"/>')
    g.append(limb(f"M 0 2150 L {W} 2150", GOLD, 14))
    for k in range(9):
        x = 90 + k * 177.5
        g.append(circle(x, 2150, 40, "#fff0a8", 'opacity="0.35"') + solid([ellipse(x, 2150, 26, 16)], "#fff3b8"))
    g.append(f'<text x="800" y="2232" text-anchor="middle" font-family="Arial Black" font-size="48" fill="{GOLD}" stroke="{INK}" stroke-width="10" stroke-linejoin="round" paint-order="stroke">Goodnight, little ones!</text>')
    return "".join(g)


# --- The title in bubble letters ---------------------------------------------------------------

CANDY = ["#ff9b21", "#ffd43b", "#ff5a8f", "#3fb9ff", "#6fd85c", "#b67dff"]


def title(ribbon=True, words=(("Barnaby's", 255, 205, 1240, 34), ("Bedtime", 490, 240, 1180, 26), ("Broadcast", 720, 205, 1300, 30))):
    defs = ['<filter id="puff" x="-10%" y="-10%" width="120%" height="120%">'
            '<feGaussianBlur in="SourceAlpha" stdDeviation="7" result="blur"/>'
            '<feSpecularLighting in="blur" surfaceScale="7" specularConstant="0.85" specularExponent="22" lighting-color="#ffffff" result="spec">'
            '<feDistantLight azimuth="235" elevation="52"/></feSpecularLighting>'
            '<feComposite in="spec" in2="SourceAlpha" operator="in" result="shine"/>'
            '<feComposite in="SourceGraphic" in2="shine" operator="arithmetic" k1="0" k2="1" k3="0.75" k4="0"/></filter>']
    for i, c in enumerate(CANDY):
        defs.append(f'<linearGradient id="candy{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/>'
                    f'<stop offset="0.35" stop-color="{c}"/><stop offset="1" stop-color="{c}"/></linearGradient>')
    out = ["".join(defs)]
    colour = 0
    for word, base, size, length, arch in words:
        n = len(word)
        ys = [base - arch * math.sin(math.pi * (i + 0.5) / n) + (9 if i % 2 else -9) for i in range(n)]
        rot = [(-6 if i % 2 else 5) for i in range(n)]
        spans = []
        for i, ch in enumerate(word):
            c = colour % len(CANDY)
            if ch != "'":
                colour += 1
            spans.append((ch, c))
        attrs = (f'x="800" y="{base}" text-anchor="middle" font-family="Arial Black" font-size="{size}" textLength="{length}" lengthAdjust="spacing" '
                 f'stroke-linejoin="round" stroke-linecap="round"')

        def layer(style, per_letter=None):
            # A thinner rim on the i, or the outline fills the gap and its dot joins the stem.
            width = re.search(r'stroke-width="(\d+)"', style).group(1)
            thin = lambda ch: f'stroke-width="{max(4, int(width) * 0.42):.0f}"' if ch == "i" else ""
            tspans = "".join(f'<tspan dy="{ys[i] - (ys[i - 1] if i else base):.1f}" rotate="{rot[i]}" {thin(ch)} {per_letter(c) if per_letter else ""}>{"&#39;" if ch == "\'" else ch}</tspan>'
                             for i, (ch, c) in enumerate(spans))
            return f'<text {attrs} {style}>{tspans}</text>'

        out.append(f'<g transform="translate(10 14)">{layer(f"fill=\"#120a2e\" stroke=\"#120a2e\" stroke-width=\"58\"")}</g>')
        out.append(layer('fill="#ffffff" stroke="#ffffff" stroke-width="58"'))
        out.append(layer(f'fill="{INK}" stroke="{INK}" stroke-width="42"'))
        out.append(f'<g filter="url(#puff)">{layer("stroke-width=\"16\"", lambda c: f"fill=\"url(#candy{c})\" stroke=\"{CANDY[c]}\"")}</g>')
    if not ribbon:
        return "".join(out)
    # A ribbon naming the cast.
    y = 845
    ribbon = f"M 330 {y - 44} Q 800 {y - 70} 1270 {y - 44} L 1270 {y + 36} Q 800 {y + 10} 330 {y + 36} Z"
    out.append(both_ends(y))
    out.append(solid([f'<path d="{ribbon}"/>'], GOLD))
    out.append(f'<path id="ribbon_text" d="M 360 {y + 14} Q 800 {y - 12} 1240 {y + 14}" fill="none"/>')
    out.append(f'<text font-family="Arial Black" font-size="38" fill="#3a1d5e" text-anchor="middle"><textPath href="#ribbon_text" startOffset="50%">'
               f'Barnaby · Wallace · Odette · Pippin</textPath></text>')
    return "".join(out)


def both_ends(y):
    g = []
    for s in (1, -1):
        x = 330 if s > 0 else 1270
        tail = f"M {x} {y - 20} L {x - s * 110} {y - 14} L {x - s * 75} {y + 30} L {x - s * 115} {y + 76} L {x + s * 20} {y + 66} Z"
        g.append(solid([f'<path d="{tail}"/>'], "#d79a1e"))
    return "".join(g)


def poster():
    cast = [
        ("barnaby", barnaby(), 800, 1985, 1.0),
        ("wallace", wallace(), 370, 1975, 0.92),
        ("odette", odette(), 1250, 1975, 0.97),
        ("pippin", pippin(), 792, 2120, 1.05),
    ]
    parts = [backdrop()]
    for name, art, x, y, k in cast:
        parts.append(ellipse(x, y - 4, 230 * k if name != "pippin" else 170, 30, "#3b1a2a", 'opacity="0.35"'))
        parts.append(f'<g id="{name}" transform="translate({x} {y}) scale({k})">{art}</g>')
    parts.append(front())
    parts.append(title())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + "".join(parts) + "</svg>")


def photo_poster(render):
    """The title in bubble letters over the Blender render of the cast on their party stage."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<image href="{render.as_uri()}" x="0" y="0" width="{W}" height="{H}"/>'
            '<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0620" stop-opacity="0.75"/>'
            '<stop offset="1" stop-color="#0b0620" stop-opacity="0"/></linearGradient>'
            f'<rect width="{W}" height="700" fill="url(#shade)"/>'
            f'<g transform="translate(800 18) scale(0.8) translate(-800 0)">{title(ribbon=False)}</g>'
            f'<text x="800" y="2196" text-anchor="middle" font-family="Arial Black" font-size="86" fill="#ffffff" stroke="{INK}" '
            f'stroke-width="18" stroke-linejoin="round" paint-order="stroke">Goodnight, little ones!</text>'
            "</svg>")


def aged_poster(photo):
    """The photo poster after fifteen years on the booth wall: sun-faded and yellowed, water-stained,
    creased where it was folded for the post, taped at the top and bent at one corner."""
    rng = random.Random(15)
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<filter id="fade" color-interpolation-filters="sRGB">'
         '<feColorMatrix type="saturate" values="0.5"/>'
         '<feComponentTransfer><feFuncR type="linear" slope="0.74" intercept="0.17"/><feFuncG type="linear" slope="0.7" intercept="0.14"/>'
         '<feFuncB type="linear" slope="0.6" intercept="0.07"/></feComponentTransfer></filter>',
         '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/>'
         '<feColorMatrix type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.36  0 0 0 0 0.22  0 0 0 -1.6 1.05"/></filter>',
         '<filter id="mottle" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.004 0.006" numOctaves="4" seed="8"/>'
         '<feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.34  0 0 0 0 0.14  0 0 0 2.6 -1.25"/></filter>',
         '<filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>',
         f'<image href="{photo.as_uri()}" width="{W}" height="{H}" filter="url(#fade)"/>',
         # Sun-bleached from the top, where the ceiling lamp hung over it.
         '<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3e2b8" stop-opacity="0.38"/>'
         '<stop offset="0.6" stop-color="#f3e2b8" stop-opacity="0.08"/><stop offset="1" stop-color="#f3e2b8" stop-opacity="0"/></linearGradient>',
         f'<rect width="{W}" height="{H}" fill="url(#sun)"/>',
         f'<rect width="{W}" height="{H}" filter="url(#mottle)" style="mix-blend-mode:multiply"/>',
         f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity="0.55" style="mix-blend-mode:multiply"/>',
         # Browned edges.
         '<radialGradient id="edge" cx="0.5" cy="0.5" r="0.75"><stop offset="0.62" stop-color="#8a5a24" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#6b4116" stop-opacity="0.75"/></radialGradient>',
         f'<rect width="{W}" height="{H}" fill="url(#edge)" style="mix-blend-mode:multiply"/>']
    # Water stains: a pale wash with a darker tide mark round its edge.
    for x, y, r in ((1260, 380, 210), (300, 1830, 260), (1180, 1990, 150), (520, 640, 120)):
        g.append(f'<radialGradient id="st{x}" cx="0.5" cy="0.5" r="0.5"><stop offset="0.7" stop-color="#b58a4a" stop-opacity="0.18"/>'
                 f'<stop offset="0.93" stop-color="#7a5221" stop-opacity="0.5"/><stop offset="1" stop-color="#7a5221" stop-opacity="0"/></radialGradient>')
        g.append(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * rng.uniform(0.7, 1.0):.0f}" fill="url(#st{x})" '
                 f'transform="rotate({rng.uniform(0, 90):.0f} {x} {y})" style="mix-blend-mode:multiply" filter="url(#soft)"/>')
    # Folded in four for the post: a dark crease with a worn, rubbed-white ridge beside it.
    for d in (f"M 0 {H / 2} L {W} {H / 2 + 6}", f"M {W / 2} 0 L {W / 2 - 5} {H}"):
        g.append(f'<path d="{d}" stroke="#4a3216" stroke-width="5" opacity="0.45" filter="url(#soft)"/>')
        g.append(f'<path d="{d}" stroke="#fff4dc" stroke-width="2" opacity="0.3" transform="translate(4 4)" stroke-dasharray="90 14 40 22 160 9"/>')
    # Scuffs and scratches.
    for _ in range(40):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        a, l = rng.uniform(0, math.pi), rng.uniform(20, 140)
        g.append(f'<path d="M {x:.0f} {y:.0f} l {math.cos(a) * l:.0f} {math.sin(a) * l:.0f}" stroke="#fff6e2" stroke-width="{rng.uniform(1, 3):.1f}" opacity="{rng.uniform(0.2, 0.5):.2f}"/>')
    # Yellowed tape across the top corners, and the pin holes from before it was taped.
    for x, turn in ((70, -38), (W - 70, 38)):
        g.append(f'<rect x="{x - 110}" y="20" width="220" height="70" fill="#e8cf86" opacity="0.6" transform="rotate({turn} {x} 55)"/>')
        g.append(f'<rect x="{x - 110}" y="20" width="220" height="70" fill="none" stroke="#a7863f" stroke-width="3" opacity="0.6" transform="rotate({turn} {x} 55)"/>')
    for x, y in ((150, 140), (W - 160, 150), (W / 2, 60)):
        g.append(circle(x, y, 6, "#2a1a0c", 'opacity="0.8"') + circle(x + 3, y + 3, 9, "none", 'stroke="#7a5221" stroke-width="3" opacity="0.5"'))
    # The bottom right corner has come away and folded over: the back of the paper shows.
    c = 190
    g.append(f'<path d="M {W} {H - c} L {W} {H} L {W - c} {H} Z" fill="#4b3a2a"/>')
    g.append(f'<path d="M {W} {H - c} L {W - c} {H} L {W - c * 0.92} {H - c * 0.92} Z" fill="#d9c49a"/>')
    g.append(f'<path d="M {W} {H - c} L {W - c} {H} L {W - c * 0.92} {H - c * 0.92} Z" fill="none" stroke="#8d7346" stroke-width="3"/>')
    g.append(f'<path d="M {W - c * 0.92} {H - c * 0.92} L {W - c * 0.98} {H - c * 0.86}" stroke="#3a2a18" stroke-width="10" opacity="0.35" filter="url(#soft)"/>')
    g.append("</svg>")
    return "".join(g)


def solo_poster(who, render):
    """A host's own poster: the name alone over the render of them (SOLO=who)."""
    name = who.title()
    solo = title(ribbon=False, words=((name, 300, 280, 190 * len(name), 40),))
    return photo_poster(render).split("<g transform")[0] + solo + "</svg>"


def shoot(svg, png):
    page = OUT / "_poster_page.html"
    page.write_text(f'<!DOCTYPE html><html><body style="margin:0;background:#000">{svg.read_text(encoding="utf-8")}</body></html>', encoding="utf-8")
    try:
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars", f"--screenshot={png}",
                        f"--window-size={W},{H}", "--virtual-time-budget=3000", page.as_uri()], check=True, timeout=120,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        page.unlink(missing_ok=True)
    print(png, png.stat().st_size)


def main():
    OUT.mkdir(exist_ok=True)
    who = next((a[2:] for a in sys.argv if a[2:] in ("barnaby", "wallace", "odette", "pippin")), None)
    if who:
        # SOLO=<who> blender/render_cast_poster.py first. Flattened with the name, then aged
        # like the booth's poster.
        flat_svg, flat = OUT / f"{who}_poster_photo.svg", OUT / f"{who}_poster_photo.png"
        flat_svg.write_text(solo_poster(who, ROOT / "blender" / "preview" / f"{who}_poster_render.png"), encoding="utf-8")
        shoot(flat_svg, flat)
        svg, png = OUT / f"{who}_poster.svg", ROOT / "assets" / "surfaces" / f"{who}_poster.png"
        svg.write_text(aged_poster(flat), encoding="utf-8")
    elif "--aged" in sys.argv:
        # The photo poster, fifteen years on: the texture for the one in the booth.
        svg, png = OUT / "cast_poster_aged.svg", OUT / "cast_poster_aged.png"
        svg.write_text(aged_poster(OUT / "cast_poster_photo.png"), encoding="utf-8")
    elif "--photo" in sys.argv:
        # The rendered version: blender/render_cast_poster.py first.
        svg, png = OUT / "cast_poster_photo.svg", OUT / "cast_poster_photo.png"
        svg.write_text(photo_poster(ROOT / "blender" / "preview" / "cast_poster_render.png"), encoding="utf-8")
    else:
        svg, png = OUT / "cast_poster.svg", OUT / "cast_poster.png"
        svg.write_text(poster(), encoding="utf-8")
    shoot(svg, png)


if __name__ == "__main__":
    main()
