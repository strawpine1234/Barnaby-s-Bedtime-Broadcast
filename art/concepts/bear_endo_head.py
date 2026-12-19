"""Concept sheet: the workshop endoskeleton's head reshaped as a bear animatronic's bare head (costume shell removed)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
MISSING_EYE = True
S = 2; W, H = 1500, 760
im = Image.new("RGB", (W * S, H * S), (92, 66, 44)); d = ImageDraw.Draw(im)
for y in range(H * S):                                   # workshop wall: warm brown gradient
    c = int(24 * y / (H * S)); d.line((0, y, W * S, y), fill=(98 - c, 70 - c, 46 - c))
def P(v): return v * S
def font(n, bold=False):
    for f in ("comicbd.ttf" if bold else "comic.ttf", "arial.ttf"):
        try: return ImageFont.truetype("C:/Windows/Fonts/" + f, n * S)
        except OSError: pass
    return ImageFont.load_default()
STEEL, LIGHT, DARK, EDGE = (112, 128, 150), (170, 186, 206), (58, 68, 84), (28, 32, 40)
def ell(b, fill, w=4): d.ellipse([P(v) for v in b], fill=fill, outline=EDGE, width=P(w))
def rr(b, r, fill, w=4): d.rounded_rectangle([P(v) for v in b], P(r), fill=fill, outline=EDGE, width=P(w))
def shine(cx, cy, r): ell((cx - r, cy - r * .6, cx + r, cy + r * .6), LIGHT, 0)

def front(ox, oy):
    X = lambda v: ox + v; Y = lambda v: oy + v
    # neck post and plate
    rr((X(-26), Y(130), X(26), Y(280)), 10, DARK); rr((X(-95), Y(114), X(95), Y(148)), 8, STEEL)
    # ears: plain hollow ring frames
    for s in (-1, 1):
        cx = X(s * 118); ell((cx - 52, Y(-150), cx + 52, Y(-46)), STEEL, 5); ell((cx - 32, Y(-130), cx + 32, Y(-66)), (36, 30, 28), 4)
    # skull dome and the lower face plates
    ell((X(-128), Y(-140), X(128), Y(70)), STEEL, 6); shine(X(-46), Y(-100), 44)
    # muzzle: a boxy jaw frame with exposed teeth plate, nose block
    rr((X(-78), Y(0), X(78), Y(118)), 30, DARK, 5)
    rr((X(-58), Y(70), X(58), Y(108)), 6, (200, 204, 210), 3)
    for t in range(-48, 49, 16): d.line((P(X(t)), P(Y(72)), P(X(t)), P(Y(106))), fill=EDGE, width=P(2))
    ell((X(-26), Y(18), X(26), Y(50)), (22, 22, 26), 4); d.ellipse([P(X(-14)), P(Y(22)), P(X(-2)), P(Y(30))], fill=(120, 126, 140))
    # jaw hinge bolts
    for s in (-1, 1): ell((X(s * 92) - 9, Y(86) - 9, X(s * 92) + 9, Y(86) + 9), LIGHT, 3)
    # googly eyes on stalks, as the workshop endo's own
    for s in (-1, 1):
        ex = X(s * 52)
        if s == 1 and MISSING_EYE:                                        # torn out: dark socket, bent stalk stub, two dangling wires
            ell((ex - 30, Y(-78), ex + 30, Y(-22)), (20, 16, 18), 5)
            d.line((P(ex), P(Y(-30)), P(ex + 8), P(Y(-52))), fill=EDGE, width=P(9))
            d.line((P(ex - 6), P(Y(-52)), P(ex - 22), P(Y(-6)), P(ex - 18), P(Y(26))), fill=(200, 40, 40), width=P(4))
            d.line((P(ex + 4), P(Y(-52)), P(ex + 24), P(Y(-8)), P(ex + 20), P(Y(20))), fill=(230, 190, 30), width=P(4))
            continue
        d.line((P(ex), P(Y(-18)), P(ex), P(Y(-44))), fill=EDGE, width=P(10))
        ell((ex - 36, Y(-86), ex + 36, Y(-16)), (246, 244, 236), 5); ell((ex - 11 + s * 5, Y(-66), ex + 13 + s * 5, Y(-38)), (16, 16, 20), 0)
        d.ellipse([P(ex - 5 + s * 5), P(Y(-62)), P(ex + 1 + s * 5), P(Y(-56))], fill="white")
    for i, c in enumerate(((200, 40, 40), (50, 80, 210), (230, 190, 30), (24, 24, 28))):
        px = X(-18 + i * 12); d.line((P(px), P(Y(136)), P(px + (i - 2) * 6), P(Y(212))), fill=c, width=P(5))

def note(cx, cy, rot=-5, sc=0.62):
    n = Image.new("RGBA", (P(230), P(180)), (0, 0, 0, 0)); nd = ImageDraw.Draw(n)
    nd.rectangle((P(8), P(10), P(222), P(176)), fill=(0, 0, 0, 70))
    nd.rectangle((P(2), P(2), P(214), P(166)), fill=(250, 226, 110), outline=(214, 186, 70), width=P(2))
    nd.rectangle((P(2), P(2), P(214), P(26)), fill=(240, 212, 90))
    for i, t in enumerate(("scrapped for", "copyright issues", "- will")):
        nd.text((P(14), P(34 + i * 40)), t, font=font(25, True), fill=(60, 50, 140))
    n = n.resize((int(n.width * sc), int(n.height * sc)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(n, (P(cx) - n.width // 2, P(cy) - n.height // 2), n)

def side(ox, oy):
    X = lambda v: ox + v; Y = lambda v: oy + v
    rr((X(-26), Y(130), X(26), Y(280)), 10, DARK); rr((X(-70), Y(114), X(80), Y(148)), 8, STEEL)
    ell((X(-60), Y(-150), X(30), Y(-60)), STEEL, 5); ell((X(-42), Y(-130), X(12), Y(-78)), (36, 30, 28), 4)         # ear ring seen edge-on
    ell((X(-110), Y(-140), X(100), Y(70)), STEEL, 6); shine(X(-40), Y(-100), 40)
    rr((X(20), Y(-10), X(200), Y(104)), 26, DARK, 5); rr((X(110), Y(62), X(196), Y(98)), 6, (200, 204, 210), 3)      # muzzle in profile
    ell((X(176), Y(0), X(216), Y(30)), (22, 22, 26), 4)
    ell((X(-18), Y(70), X(10), Y(98)), LIGHT, 3)                                                                       # jaw hinge
    ex = X(70)
    if MISSING_EYE:
        ell((ex - 30, Y(-78), ex + 30, Y(-22)), (20, 16, 18), 5)
        d.line((P(ex - 20), P(Y(-30)), P(ex + 2), P(Y(-50))), fill=EDGE, width=P(9))
        d.line((P(ex), P(Y(-50)), P(ex + 14), P(Y(-4)), P(ex + 10), P(Y(30))), fill=(200, 40, 40), width=P(4))
    else:
        d.line((P(ex - 20), P(Y(-30)), P(ex), P(Y(-44))), fill=EDGE, width=P(9)); ell((ex - 36, Y(-88), ex + 34, Y(-20)), (246, 244, 236), 5)
        ell((ex + 6, Y(-68), ex + 28, Y(-40)), (16, 16, 20), 0)
    for i, c in enumerate(((200, 40, 40), (50, 80, 210), (230, 190, 30))):
        d.line((P(X(-12 + i * 10)), P(Y(136)), P(X(-4 + i * 10)), P(Y(216))), fill=c, width=P(5))

d.text((P(40), P(24)), "CONCEPT: bare bear head (shell removed) - workshop endo", font=font(30, True), fill=(250, 240, 220))
d.text((P(40), P(64)), "front", font=font(22), fill=(230, 214, 190)); d.text((P(900), P(64)), "side", font=font(22), fill=(230, 214, 190))
front(380, 330); side(1010, 330)
SHOW_NOTE = False
if SHOW_NOTE: note(500, 390, -8)                                           # on the forehead of the front view
if SHOW_NOTE: note(1115, 420, -8)
d.text((P(40), P(690)), "Round ear rings, boxy muzzle frame with teeth plate and nose block, loose wires.", font=font(20), fill=(230, 214, 190))
d.text((P(40), P(720)), "Right eye torn out: dark socket, bent stalk, dangling red and yellow wires. Left googly eye kept.", font=font(20), fill=(230, 214, 190))
im = im.resize((W, H), Image.LANCZOS); im.save("bear_endo_head_concept.png"); print("ok")
