"""Red curtains in every inside doorway, parted and tied back, and STAFF ONLY signs beside the ones the public sees.
Run from inside alley_blockout.py after alley_lounge.py (uses DOORS, Gear, shared, put, tone, picture_mat, lettering,
quad, c3, GLYPHS, BRASS, T, P, box, mat, np, bmesh, math, Vector).
Doorways of one width share one mesh. The walkthrough gives curtains no collision: you brush through them."""
VELVET = (tone("velvet_deep", 98, 8, 20), tone("velvet_mid", 150, 16, 30), tone("velvet_lit", 188, 32, 42))
FRINGE = tone("fringe", 214, 162, 62)
GLYPHS.update({"F": "11111 10000 10000 11110 10000 10000 10000"})

ROD_Z, TIE_Z = 2.24, 1.05

def sheet(u, columns, rows, point, material):
    """A grid of cloth: point(i, j) places a vertex, material(i, j) colours the face to its upper right."""
    grid = [[u.bm.verts.new(point(i, j)) for i in range(columns + 1)] for j in range(rows + 1)]
    for j in range(rows):
        for i in range(columns):
            f = u.bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.material_index = u.slot(material(i, j)); f.smooth = True

def fold_colour(phase):
    """Crests catch the light, the creases between them stay dark."""
    w = math.sin(phase)
    return VELVET[2] if w > 0.55 else (VELVET[1] if w > -0.35 else VELVET[0])

def curtain_mesh(wide):
    """Built round the middle of a doorway: along x, through the wall y."""
    u = Gear()
    half = wide / 2 - 0.06                                              # up to the inside of each jamb
    heights = (0.035, 0.09, 0.35, 0.65, 0.9, TIE_Z, 1.2, 1.4, 1.65, 1.9, 2.08, ROD_Z)
    spread = (0.33, 0.33, 0.30, 0.25, 0.19, 0.17, 0.23, 0.31, 0.41, 0.54, 0.62, 1.0)    # metres, but the top fills its half
    folds, columns = 6, 36
    for side in (-1, 1):
        def point(i, j, side=side):
            t, z = i / columns, heights[j]
            reach = half + 0.01 if j == len(heights) - 1 else min(spread[j], half)
            deep = 0.028 + 0.024 * min(1.0, abs(z - TIE_Z) / 0.8)        # pinched flat where it is tied
            ripple = math.sin(t * folds * math.tau) + 0.25 * math.sin(t * 17.0 + z * 3.0 + side)
            sag = 0.05 * t * t if TIE_Z < z < ROD_Z else 0.0             # the free edge droops
            return Vector((side * (half - t * reach), deep * ripple, z - sag))
        sheet(u, columns, len(heights) - 1, point, lambda i, j: FRINGE if j == 0 else fold_colour((i + 0.5) / columns * folds * math.tau))
        mid = side * (half - 0.087)                                      # the gold tie and its tassel
        loop = [(mid + 0.098 * math.cos(math.tau * k / 16), 0.058 * math.sin(math.tau * k / 16), TIE_Z) for k in range(17)]
        u.run(loop, 0.016, FRINGE, 8)
        for face in (-1, 1):
            at = (mid - side * 0.075, face * 0.062)
            u.rod((at[0], at[1], TIE_Z), (at[0], face * 0.07, TIE_Z - 0.12), 0.006, FRINGE, 6)
            u.turned((at[0], face * 0.07, TIE_Z - 0.21), [(0.027, 0.0), (0.016, 0.06), (0.022, 0.075), (0.008, 0.095)], FRINGE, 10)
    u.rod((-half - 0.02, 0.0, ROD_Z + 0.01), (half + 0.02, 0.0, ROD_Z + 0.01), 0.018, BRASS, 10)
    swags, across = 3, 48
    for face in (-1, 1):                                                 # a scalloped pelmet on both sides
        def point(i, j, face=face):
            t = i / across
            drop = 0.17 + 0.09 * abs(math.sin(t * swags * math.pi))
            z = (2.30 - drop, 2.30 - drop + 0.03, 2.30)[j]
            return Vector((-half - 0.02 + t * (2 * half + 0.04), face * (0.07 + 0.012 * math.sin(t * 14 * math.tau)), z))
        sheet(u, across, 2, point, lambda i, j: FRINGE if j == 0 else fold_colour((i + 0.5) / across * 14 * math.tau))
    return shared(u, f"curtain{round(wide * 100)}")

def curtains():
    made = {}
    for n, (a, b) in enumerate(DOORS):
        p, q = P(*a), P(*b); d = q - p; key = round(d.length * 100)
        if key not in made: made[key] = curtain_mesh(d.length)
        put(f"doorcurtain{n}", made[key], (p + q) / 2, math.atan2(d.y, d.x))

# ---------------- the signs: cream enamel with a red border, in a brass frame ----------------
def sign_art():
    w, h = 256, 144
    img = np.ones((h, w, 3), np.float32) * c3(238, 228, 200)
    red, shade = c3(166, 20, 30), c3(206, 178, 150)
    for inset, colour in ((4, red), (11, img[0, 0].copy())):
        img[inset:h - inset, inset:w - inset] = colour
    lettering(img, "STAFF", w / 2, 20, 7, red, shade)
    lettering(img, "ONLY", w / 2, 78, 7, red, shade)
    return img

SIGN_PIC = picture_mat("sign_staff", sign_art())
SIGN_W, SIGN_H, SIGN_Z = 0.52, 0.2925, 1.62

def sign(n, px, py, facing):
    """On the wall whose middle runs through sketch point px, py; facing is the way out into the room."""
    out = Vector((facing[0], facing[1], 0.0))
    right = (-out).cross(Vector((0, 0, 1)))                              # the reader's right
    at = P(px, py, SIGN_Z) + out * (T / 2 + 0.012)
    size = (abs(right.x) * (SIGN_W + 0.05) + abs(out.x) * 0.024, abs(right.y) * (SIGN_W + 0.05) + abs(out.y) * 0.024, SIGN_H + 0.05)
    box(f"staffplate{n}", at, size, BRASS)
    face = at + out * 0.0135
    corners = [face + right * (sx * SIGN_W / 2) + Vector((0, 0, sz * SIGN_H / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    quad(f"staffsign{n}", corners, ((0, 0), (1, 0), (1, 1), (0, 1)), SIGN_PIC)

curtains()
sign(0, 751, 244.5, (1, 0))        # break room door, seen from the bowling alley
sign(1, 875, 476, (1, 0))          # storage door, seen from the bowling alley
sign(2, 459, 412, (0, -1))         # kitchen door on the main walkway
