"""Yogi-Bear / Hanna-Barbera style cartoon versions of the Barnaby's Bowling Barn cast.
python make_hb_cast.py   (needs Godot for the SVG -> PNG step)
Outputs hb_<name>.png (transparent, one per character) and hb_cast_sheet.png (the four on a painted backdrop).
Style rules: flat fills, no gradients on the characters, one darker "shade" shape per part, outlines in a dark
tint of the part's own colour (never pure black), big round heads, no neck, a collar/bow tie on everyone,
simple oval eyes with a heavy lid, chunky tube limbs."""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
ROOT = HERE.rsplit("/art/", 1)[0]
GODOT = "C:/Users/antho/Desktop/Godot_v4.7.2-stable_win64.exe"
OL = 5  # outline width
_n = [0]


def uid():
    _n[0] += 1
    return f"u{_n[0]}"


def shape(tag, fill, line, extra="", w=OL):
    return f'<{tag} {extra} fill="{fill}" stroke="{line}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def ell(cx, cy, rx, ry, fill, line, w=OL, rot=0):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return shape("ellipse", fill, line, f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{t}', w)


def path(d, fill, line, w=OL):
    return shape("path", fill, line, f'd="{d}"', w)


def flat(d, fill):
    return f'<path d="{d}" fill="{fill}"/>'


def tube(pts, width, fill, line):
    """A chunky limb: dark wide stroke under, flat colour over (Hanna-Barbera noodle arm)."""
    d = "M" + " L".join(f"{x} {y}" for x, y in pts) if len(pts) == 2 else "M{} {} Q{} {} {} {}".format(*pts[0], *pts[1], *pts[2])
    return (f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{width + OL * 2}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{width}" stroke-linecap="round"/>')


def eye(cx, cy, rx, ry, lid, line, look=0.0, lid_amt=0.42, tilt=0):
    """White oval, black pupil, heavy lid in the face colour (the lid is clipped to the eye)."""
    c = uid()
    px = cx + look * rx * 0.55
    lid_h = ry * 2 * lid_amt
    return (f'<clipPath id="{c}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>'
            + ell(cx, cy, rx, ry, "#fffdf5", line, 4)
            + f'<g clip-path="url(#{c})">'
            + ell(px, cy + ry * 0.12, rx * 0.5, ry * 0.62, "#241a1c", "#241a1c", 0)
            + f'<circle cx="{px - rx * 0.1}" cy="{cy - ry * 0.06}" r="{rx * 0.13}" fill="#fffdf5"/>'
            + f'<rect x="{cx - rx - 4}" y="{cy - ry - 4}" width="{rx * 2 + 8}" height="{lid_h + 4}" fill="{lid}" stroke="{line}" stroke-width="4" '
              f'transform="rotate({tilt} {cx} {cy})"/>'
            + "</g>"
            + ell(cx, cy, rx, ry, "none", line, 4))


def bow(cx, cy, fill, dark, s=1.0):
    return (path(f"M{cx} {cy} L{cx - 40 * s} {cy - 24 * s} Q{cx - 50 * s} {cy} {cx - 40 * s} {cy + 24 * s} Z", fill, dark, 4)
            + path(f"M{cx} {cy} L{cx + 40 * s} {cy - 24 * s} Q{cx + 50 * s} {cy} {cx + 40 * s} {cy + 24 * s} Z", fill, dark, 4)
            + ell(cx, cy, 11 * s, 13 * s, fill, dark, 4))


def smile(cx, cy, w, h, line, open_=True):
    if not open_:
        return f'<path d="M{cx - w} {cy} Q{cx} {cy + h} {cx + w} {cy}" fill="none" stroke="{line}" stroke-width="5" stroke-linecap="round"/>'
    return (path(f"M{cx - w} {cy} Q{cx} {cy + h * 1.9} {cx + w} {cy} Q{cx} {cy - h * 0.2} {cx - w} {cy} Z", "#7a2330", line, 4)
            + f'<clipPath id="m{cx}{cy}"><path d="M{cx - w} {cy} Q{cx} {cy + h * 1.9} {cx + w} {cy} Q{cx} {cy - h * 0.2} {cx - w} {cy} Z"/></clipPath>'
            + f'<g clip-path="url(#m{cx}{cy})"><ellipse cx="{cx}" cy="{cy + h * 1.25}" rx="{w * 0.55}" ry="{h * 0.7}" fill="#ee7c8c"/></g>')


def shoe(x, s, fill, line, sole, rx=42):
    """Chunky blob shoe pointing outwards (s = -1 left, +1 right) with a darker flat sole."""
    cx = x + 12 * s
    c = uid()
    return (f'<clipPath id="{c}"><ellipse cx="{cx}" cy="672" rx="{rx}" ry="21"/></clipPath>'
            + ell(cx, 672, rx, 21, fill, line)
            + f'<g clip-path="url(#{c})"><rect x="{cx - rx}" y="682" width="{rx * 2}" height="14" fill="{sole}"/></g>'
            + ell(cx, 672, rx, 21, "none", line))


SHADOW = True  # the cutouts turn this off: a cardboard standee casts its own shadow in 3D


def shadow(cx, y, rx):
    if not SHADOW:
        return ""
    return f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="15" fill="#1d2b17" opacity="0.28"/>'


# ---------------------------------------------------------------- Barnaby
def barnaby(part="all"):
    """part: all = whole character, bust = head, hat and torso only (the hayloft window)."""
    full = part == "all"
    L = "#2f2a33"
    fur, furd = "#7d7885", "#5f5a68"
    o = [shadow(250, 692, 150)]
    if full:
        # legs + boots
        for x, s in ((212, -1), (288, 1)):
            o.append(tube([(x, 540), (x, 640)], 48, "#4f83c9", "#2b4f86"))
            o.append(shoe(x, s, "#8a5530", "#4a2b17", "#5d3820"))
        # arms (back one waves, front one rests)
        o.append(tube([(172, 410), (112, 392), (96, 318)], 42, fur, L))
        o.append(ell(96, 300, 30, 30, "#f6f0e2", "#a89f8c"))
        o.append(tube([(330, 415), (372, 470), (352, 530)], 42, fur, L))
        o.append(ell(350, 545, 30, 30, "#f6f0e2", "#a89f8c"))
    # torso: cream shirt, red vest, belt
    o.append(path("M168 372 Q146 470 176 548 L324 548 Q354 470 332 372 Z", "#f1e6c8", "#5d3e2c"))
    o.append(path("M168 372 Q146 470 176 548 L226 548 L238 400 Z", "#d94a43", "#7d2320"))
    o.append(path("M332 372 Q354 470 324 548 L274 548 L262 400 Z", "#d94a43", "#7d2320"))
    o.append(flat("M176 520 L226 520 L226 548 L176 548 Z", "#b53a35") + flat("M274 520 L324 520 L324 548 L274 548 Z", "#b53a35"))
    o.append(path("M170 520 L330 520 L330 552 L170 552 Z", "#7a4a26", "#3f2412"))
    o.append(path("M232 516 L268 516 L268 556 L232 556 Z", "#f0c33c", "#8a6414", 4))
    # star on vest
    o.append(path("M198 446 L206 462 L224 464 L211 476 L215 494 L198 485 L181 494 L185 476 L172 464 L190 462 Z", "#f4cf4a", "#8a6414", 4))
    # head
    o.append(ell(140, 152, 38, 36, "#35303a", "#1f1a23"))
    o.append(ell(360, 152, 38, 36, "#35303a", "#1f1a23"))
    o.append(ell(142, 156, 18, 16, "#e8a2a8", "#e8a2a8", 0))
    o.append(ell(358, 156, 18, 16, "#e8a2a8", "#e8a2a8", 0))
    o.append(ell(250, 262, 140, 118, "#f6f1e4", "#5d5560"))
    o.append(flat("M136 300 Q150 372 250 376 Q350 372 364 300 Q350 350 250 352 Q150 350 136 300 Z", "#dcd2bd"))
    # black badger stripes through the eyes
    o.append(path("M150 176 Q132 270 168 322 Q200 330 214 300 Q226 240 220 168 Z", "#35303a", "#1f1a23", 4))
    o.append(path("M350 176 Q368 270 332 322 Q300 330 286 300 Q274 240 280 168 Z", "#35303a", "#1f1a23", 4))
    o.append(eye(194, 252, 27, 33, "#35303a", "#1f1a23", look=0.4, lid_amt=0.22, tilt=-4))
    o.append(eye(306, 252, 27, 33, "#35303a", "#1f1a23", look=-0.4, lid_amt=0.22, tilt=4))
    # muzzle
    o.append(ell(250, 310, 60, 42, "#fffaf0", "#a89f8c", 4))
    o.append(ell(250, 286, 24, 16, "#26222b", "#1f1a23", 3))
    o.append(f'<path d="M250 302 L250 318" stroke="#5d5560" stroke-width="4" stroke-linecap="round"/>')
    o.append(smile(250, 322, 38, 14, "#5d3e2c"))
    # bow tie
    o.append(bow(250, 378, "#d94a43", "#7d2320"))
    # sheriff hat: crown, band, brim, star
    o.append(path("M162 160 Q164 70 250 66 Q336 70 338 160 Z", "#d7b36a", "#8a6a2a"))
    o.append(flat("M162 160 Q170 138 250 138 Q330 138 338 160 L338 148 Q330 120 250 120 Q170 120 162 148 Z", "#b8934a"))
    o.append(path("M166 152 Q250 132 334 152 L336 172 Q250 152 164 172 Z", "#8a5530", "#4a2b17", 4))
    o.append(path("M96 176 Q90 158 150 164 Q250 148 350 164 Q410 158 404 176 Q392 204 250 204 Q108 204 96 176 Z", "#e2bf78", "#8a6a2a"))
    o.append(flat("M110 186 Q250 214 390 186 Q384 206 250 208 Q116 206 110 186 Z", "#b8934a"))
    o.append(path("M250 100 L256 116 L274 118 L261 129 L265 146 L250 137 L235 146 L239 129 L226 118 L244 116 Z", "#f4cf4a", "#8a6414", 4))
    return o


# ---------------------------------------------------------------- Sally
def sally():
    L = "#7d3a4e"
    pink, pinkd = "#f4a9bb", "#e07f98"
    o = [shadow(250, 692, 150)]
    # legs + shoes
    for x in (214, 286):
        o.append(tube([(x, 590), (x, 654)], 28, pink, L))
        o.append(path(f"M{x - 28} 690 Q{x - 30} 656 {x - 6} 654 L{x + 14} 654 Q{x + 40} 660 {x + 36} 690 Z", "#d63b4f", "#7a1f2c"))
    # back arm holds tray up high
    o.append(tube([(176, 420), (120, 400), (92, 330)], 36, pink, L))
    o.append(ell(94, 316, 26, 26, pink, L))
    # tray with donut
    o.append(path("M44 296 Q94 318 144 296 L140 306 Q94 326 48 306 Z", "#c8ccd4", "#6a707c", 4))
    o.append(ell(94, 284, 30, 14, "#e8a85c", "#8a5420", 4))
    o.append(path("M66 282 Q94 262 122 282 Q94 296 66 282 Z", "#f492b4", "#a83a64", 4))
    o.append(ell(94, 282, 8, 4, "#e8a85c", "#8a5420", 3))
    # dress (gingham) with apron-white collar
    dress = "M176 384 Q150 500 106 612 Q250 640 394 612 Q350 500 324 384 Z"
    sq = "".join(f'<rect x="{gx}" y="{gy}" width="26" height="26" fill="#e2434f"/>'
                 for gy in range(372, 650, 26) for gx in range(96, 410, 26) if ((gx - 96) // 26 + (gy - 372) // 26) % 2 == 0)
    o.append(f'<clipPath id="dr"><path d="{dress}"/></clipPath><g clip-path="url(#dr)"><rect x="90" y="370" width="320" height="290" fill="#fff6ee"/>{sq}</g>')
    o.append(path(dress, "none", "#7a1f2c"))
    o.append(path("M106 612 Q250 640 394 612 L396 624 Q250 654 104 624 Z", "#fff6ee", "#b8a89a", 4))
    # front arm
    o.append(tube([(330, 420), (368, 478), (326, 530)], 36, pink, L))
    o.append(ell(318, 536, 26, 26, pink, L))
    # head
    o.append(path("M132 190 Q82 96 112 52 Q160 64 196 130 Z", pink, L))
    o.append(path("M368 190 Q418 96 388 52 Q340 64 304 130 Z", pink, L))
    o.append(path("M134 170 Q104 106 118 76 Q150 90 176 138 Z", pinkd, pinkd, 0))
    o.append(path("M366 170 Q396 106 382 76 Q350 90 324 138 Z", pinkd, pinkd, 0))
    o.append(ell(250, 258, 138, 118, pink, L))
    o.append(flat("M126 290 Q140 366 250 372 Q360 366 374 290 Q352 346 250 350 Q148 346 126 290 Z", pinkd))
    o.append(ell(158, 308, 24, 17, "#f2788f", "#f2788f", 0))
    o.append(ell(342, 308, 24, 17, "#f2788f", "#f2788f", 0))
    o.append(eye(200, 244, 28, 34, pink, L, look=0.3, lid_amt=0.16, tilt=-3))
    o.append(eye(300, 244, 28, 34, pink, L, look=-0.3, lid_amt=0.16, tilt=3))
    for sx in (-1, 1):  # lashes
        cx = 250 + sx * 50
        for k, (dx, dy) in enumerate(((16, -4), (22, -18), (14, -30))):
            o.append(f'<path d="M{cx + sx * 20} {244 - 22 + k * 8} l{sx * dx} {dy}" stroke="{L}" stroke-width="5" stroke-linecap="round"/>')
    # snout
    o.append(ell(250, 310, 58, 40, "#f68fa8", L, 4))
    o.append(ell(232, 308, 8, 13, "#a83a64", "#a83a64", 0))
    o.append(ell(268, 308, 8, 13, "#a83a64", "#a83a64", 0))
    o.append(smile(250, 342, 30, 9, L, open_=False))
    # collar + bow tie
    o.append(path("M178 372 Q250 408 322 372 Q318 396 250 412 Q182 396 178 372 Z", "#fff6ee", "#b8a89a", 4))
    o.append(bow(250, 396, "#e2434f", "#7a1f2c", 0.9))
    # hair bow
    o.append(bow(250, 128, "#e2434f", "#7a1f2c", 1.1))
    return o


# ---------------------------------------------------------------- Hank
def hank():
    L = "#4a2c1a"
    br, brd = "#b5713e", "#8f5530"
    o = [shadow(250, 692, 160)]
    # tail
    o.append(tube([(340, 560), (410, 520), (408, 440)], 26, br, L))
    # legs + big feet
    for x, s in ((212, -1), (288, 1)):
        o.append(tube([(x, 560), (x, 648)], 40, br, L))
        o.append(shoe(x, s, "#f3e6c8", "#8f7a52", "#d9c79c", 46))
    # arms: left raised, right holds the ball
    o.append(tube([(172, 420), (120, 410), (100, 340)], 40, br, L))
    o.append(ell(98, 326, 28, 28, br, L))
    o.append(tube([(330, 424), (380, 470), (350, 540)], 40, br, L))
    o.append(ell(340, 600, 44, 44, "#3a74c4", "#1e3f78"))
    o.append(flat("M322 590 a6 6 0 1 0 0.1 0 Z M346 584 a6 6 0 1 0 0.1 0 Z M338 606 a6 6 0 1 0 0.1 0 Z", "#16264a"))
    o.append(ell(346, 548, 28, 28, br, L))
    # shirt + vest + bandana
    o.append(path("M170 372 Q150 470 180 566 L320 566 Q350 470 330 372 Z", "#f6ecd2", "#8f7a52"))
    o.append(path("M170 372 Q150 470 180 566 L232 566 L240 420 Z", "#2f9d8e", "#145a52"))
    o.append(path("M330 372 Q350 470 320 566 L268 566 L260 420 Z", "#2f9d8e", "#145a52"))
    for by in (470, 512):
        o.append(ell(250, by, 7, 7, "#fff1b8", "#8a6414", 3))
    o.append(path("M184 384 L316 384 L250 462 Z", "#df4a45", "#8a2420", 4))
    # ears (long, floppy) behind head
    o.append(path("M150 150 Q70 150 74 260 Q78 360 130 350 Q170 340 170 240 Z", "#6e4326", "#3a2012"))
    o.append(path("M350 150 Q430 150 426 260 Q422 360 370 350 Q330 340 330 240 Z", "#6e4326", "#3a2012"))
    # head
    o.append(ell(250, 246, 126, 112, br, L))
    o.append(path("M250 140 Q214 160 206 210 Q200 260 232 290 L268 290 Q300 260 294 210 Q286 160 250 140 Z", "#f6ecd2", "#8f7a52", 0))
    o.append(ell(184, 168, 46, 38, "#7a4526", "#7a4526", 0))  # brown patch round one eye
    o.append(ell(250, 306, 72, 52, "#f6ecd2", "#8f7a52", 4))
    o.append(eye(208, 232, 26, 30, br, L, look=0.5, lid_amt=0.32, tilt=-6))
    o.append(eye(292, 232, 26, 30, br, L, look=-0.5, lid_amt=0.32, tilt=6))
    o.append(ell(250, 276, 32, 22, "#26201e", "#1a1412", 3))
    o.append(ell(242, 270, 9, 5, "#6e6a6a", "#6e6a6a", 0))
    o.append(smile(250, 312, 40, 15, L))
    o.append(path("M236 330 Q250 372 264 330 Z", "#ee6f86", "#a83a50", 4))
    # collar
    o.append(path("M180 376 Q250 410 320 376 Q316 398 250 410 Q184 398 180 376 Z", "#df4a45", "#8a2420", 4))
    return o


# ---------------------------------------------------------------- Ricky
def ricky():
    L = "#6a1f1d"
    red, redd = "#e04a3a", "#b83228"
    o = [shadow(250, 692, 150)]
    # tail feathers behind
    for i, (col, ang) in enumerate((("#2f9d8e", -42), ("#f08a2e", -22), ("#d63b3b", 0), ("#f4cf4a", 22), ("#2f9d8e", 42))):
        o.append(f'<g transform="rotate({ang} 250 560)">' + path("M250 560 Q214 470 250 392 Q286 470 250 560 Z", col, "#3a2a1c", 4) + "</g>")
    # legs (yellow) + talons
    for x, s in ((222, -1), (278, 1)):
        o.append(tube([(x, 590), (x, 654)], 16, "#f4b83a", "#8a5a14"))
        o.append(path(f"M{x - 40} 690 Q{x} 650 {x + 40} 690 L{x + 26} 690 L{x} 674 L{x - 26} 690 Z", "#f4b83a", "#8a5a14", 4))
    # wings as arms, raised
    o.append(tube([(176, 430), (110, 400), (98, 322)], 44, "#2f9d8e", "#145a52"))
    o.append(ell(98, 300, 30, 30, "#f6e7c0", "#a89258"))
    o.append(tube([(326, 430), (390, 400), (402, 322)], 44, "#2f9d8e", "#145a52"))
    o.append(ell(402, 300, 30, 30, "#f6e7c0", "#a89258"))
    # body: teal feather vest over an orange belly
    o.append(path("M172 380 Q146 480 184 590 L316 590 Q354 480 328 380 Z", "#2f9d8e", "#145a52"))
    o.append(path("M204 392 Q190 480 214 580 L286 580 Q310 480 296 392 Z", "#f6b04a", "#8a5a14", 4))
    for fy in (440, 490, 540):
        o.append(f'<path d="M222 {fy} q28 20 56 0" fill="none" stroke="#c9741c" stroke-width="5" stroke-linecap="round"/>')
    o.append(path("M180 560 L320 560 L322 592 L178 592 Z", "#7a4a26", "#3f2412"))
    o.append(path("M236 556 L264 556 L264 596 L236 596 Z", "#f0c33c", "#8a6414", 4))
    # head
    o.append(path("M184 140 Q170 90 196 70 Q208 104 226 126 Q226 80 250 52 Q274 80 274 126 Q292 104 304 70 Q330 90 316 140 Z", red, L))
    o.append(ell(250, 252, 132, 116, red, L))
    o.append(flat("M122 290 Q140 370 250 374 Q360 370 378 290 Q352 348 250 352 Q148 348 122 290 Z", redd))
    o.append(ell(150, 296, 20, 14, "#f0755f", "#f0755f", 0))
    o.append(ell(350, 296, 20, 14, "#f0755f", "#f0755f", 0))
    o.append(eye(204, 236, 28, 32, red, L, look=0.3, lid_amt=0.32, tilt=-12))
    o.append(eye(296, 236, 28, 32, red, L, look=-0.3, lid_amt=0.32, tilt=12))
    # beak open, shouting
    o.append(path("M200 296 Q250 262 300 296 Q250 312 200 296 Z", "#f6c93a", "#8a5a14"))
    o.append(path("M204 304 Q250 396 296 304 Q250 322 204 304 Z", "#7a2330", L, 4))
    o.append(path("M212 306 Q250 330 288 306 Q250 318 212 306 Z", "#f6c93a", "#8a5a14", 4))
    o.append(ell(250, 346, 24, 13, "#ee7c8c", "#ee7c8c", 0))
    # wattle
    o.append(path("M236 382 Q250 420 264 382 Q250 394 236 382 Z", "#d63b3b", L, 4))
    # bow tie
    o.append(bow(250, 392, "#f4cf4a", "#8a6414", 0.95))
    return o


CAST = {"barnaby": barnaby, "sally": sally, "hank": hank, "ricky": ricky}
LABEL = {"barnaby": "BARNABY", "sally": "SALLY", "hank": "HANK", "ricky": "RICKY"}
ROLE = {"barnaby": "the Sheriff", "sally": "the Waitress", "hank": "the Hound", "ricky": "the Loud One"}


def svg_char(name):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="500" height="720" viewBox="0 0 500 720">'
            + "".join(CAST[name]()) + "</svg>")


def backdrop(w, h):
    """Painted-cel forest scene: warm dusk sky, pine silhouettes, mown clearing, halftone dots like the TV."""
    o = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6a85a"/><stop offset="0.55" stop-color="#f9d28a"/>'
         f'<stop offset="1" stop-color="#fbe7b4"/></linearGradient>'
         '<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="6" cy="6" r="2.1" fill="#7a3a1c" opacity="0.2"/></pattern></defs>',
         f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    o.append(f'<circle cx="{w * 0.5}" cy="{h * 0.5}" r="{h * 0.34}" fill="#fff3c8" opacity="0.7"/>')
    # far pines (lighter green) then near pines (darker)
    import random
    rnd = random.Random(7)
    for layer, (col, base, hmin, hmax) in enumerate((("#6a9a5a", h * 0.66, 160, 260), ("#3f7a4a", h * 0.7, 220, 360))):
        x = -30
        while x < w + 40:
            th = rnd.uniform(hmin, hmax) * (h / 1000)
            tw = th * 0.42
            o.append(f'<path d="M{x} {base} L{x + tw / 2} {base - th} L{x + tw} {base} Z" fill="{col}"/>')
            o.append(f'<path d="M{x + tw * 0.1} {base - th * 0.3} L{x + tw / 2} {base - th * 1.02} L{x + tw * 0.9} {base - th * 0.3} Z" fill="{col}"/>')
            x += tw * rnd.uniform(0.55, 0.8)
    o.append(f'<path d="M0 {h * 0.7} Q{w * 0.5} {h * 0.62} {w} {h * 0.7} L{w} {h} L0 {h} Z" fill="#8cc067"/>')
    o.append(f'<path d="M0 {h * 0.8} Q{w * 0.5} {h * 0.74} {w} {h * 0.8} L{w} {h} L0 {h} Z" fill="#74ad55"/>')
    o.append(f'<rect width="{w}" height="{h}" fill="url(#dots)"/>')
    return o


def svg_sheet():
    W, H = 2000, 1000
    sc = 1.12
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'] + backdrop(W, H)
    o.append(f'<text x="{W / 2}" y="92" font-size="76" font-weight="bold" text-anchor="middle" fill="#fff6dc" stroke="#7a3a1c" stroke-width="9" paint-order="stroke" font-family="Arial Black, Impact, Arial">'
             "BARNABY'S BOWLING BARN</text>")
    for i, name in enumerate(CAST):
        x = 70 + i * 470
        body = "".join(CAST[name]())
        o.append(f'<g transform="translate({x} 150) scale({sc})">{body}</g>')
        o.append(f'<text x="{x + 250 * sc}" y="{H - 50}" font-size="46" font-weight="bold" text-anchor="middle" fill="#fff6dc" stroke="#7a3a1c" stroke-width="7" paint-order="stroke" font-family="Arial Black, Impact, Arial">{LABEL[name]}</text>')
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    pairs = []
    for name in CAST:
        open(f"{HERE}/_{name}.svg", "w", encoding="utf-8").write(svg_char(name))
        pairs += [f"{HERE}/_{name}.svg", f"{HERE}/hb_{name}.png"]
    open(f"{HERE}/_sheet.svg", "w", encoding="utf-8").write(svg_sheet())
    pairs += [f"{HERE}/_sheet.svg", f"{HERE}/hb_cast_sheet.png"]
    open(f"{HERE}/_raster.gd", "w").write('''extends SceneTree
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(0, a.size(), 2):
		var img := Image.new()
		img.load_svg_from_string(FileAccess.get_file_as_string(a[i]), 1.0)
		img.save_png(a[i + 1])
	quit()
''')
    r = subprocess.run([GODOT, "--headless", "--path", ROOT, "--script", "res://art/cast_hb/_raster.gd", "--"] + pairs,
                       capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-600:])
    for p in pairs[::2]:
        os.remove(p)
    os.remove(f"{HERE}/_raster.gd")
