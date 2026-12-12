"""Stock for the kitchen's shelves: tins with rolled rims and ring pulls, glass jars with contents, squeeze bottles and
shakers, crimped paper sacks, flap-top cartons with tape and prints, nested paper cups, mugs and canisters. Run from
inside alley_kitchen.py after its colours (uses ktone, the colours, krng, math, Vector). Every function adds to a Gear u
standing on z; wrap one in u.mark() / u.settle() to knock it askew."""

LID_GOLD = ktone("lidgold", 196, 150, 40); TAPE = ktone("tape", 204, 178, 112); INKB = ktone("ink", 44, 38, 34)
CARD_D = ktone("card_dark", 110, 80, 50); PICKLE = ktone("pickle", 92, 118, 46); JAM = ktone("jam", 120, 24, 40)
HONEY = ktone("honey", 214, 150, 36); KRED_D = ktone("red_dark", 104, 20, 20); CAPW = ktone("cap_white", 232, 230, 220)
OILG = ktone("oil_glass", 172, 150, 56); MUGBLUE = ktone("mug_blue", 58, 92, 150); BROWN = ktone("brown_label", 120, 74, 40)

def smooth(a, b, x): t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def band(u, x, y, z, r, z0, z1, m, seg=12):
    """A label wrapped round something upright."""
    u.turned((x, y, z), [(r, z0), (r, z1)], m, seg)

def orient(u, first, centre):
    """Flips the faces made since vertex `first` that look toward the middle given by centre(face_centre)."""
    u.bm.faces.ensure_lookup_table()
    for f in u.bm.faces:
        if min(v.index for v in f.verts) >= first:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - centre(f.calc_center_median())) < 0: f.normal_flip()

def loft(u, rings, m, centre, smooth_=True):
    """Skins a stack of rings (lists of Vectors, bottom to top) and closes both ends."""
    first = len(u.bm.verts)
    vs = [[u.bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vs[0]); made = []
    for a, b in zip(vs, vs[1:]):
        made += [u.bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for k in range(n)]
    made += [u.bm.faces.new(vs[0]), u.bm.faces.new(list(reversed(vs[-1])))]
    i = u.slot(m)
    for f in made: f.material_index = i; f.smooth = smooth_ and len(f.verts) == 4
    orient(u, first, centre)

def patch(u, rows, m):
    """A grid of points (rows of Vectors, bottom to top) as quads, facing away from the grid's middle-back."""
    first = len(u.bm.verts)
    vs = [[u.bm.verts.new(p) for p in row] for row in rows]
    made = [u.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])) for a, b in zip(vs, vs[1:]) for k in range(len(a) - 1)]
    i = u.slot(m)
    for f in made: f.material_index = i; f.smooth = False
    return first, made

# ---------------- tins ----------------
def tin(u, x, y, z, r, h, label, stripe=CREAM, seg=10, pull=True):
    """A can: beaded rims, a rib above and below the label, a recessed lid with a ring pull, a paper label with a stripe."""
    u.turned((x, y, z), [(r * 0.92, 0), (r * 1.03, 0.005), (r * 1.03, 0.011), (r, 0.016), (r * 0.985, 0.026), (r, 0.036),
                         (r, h - 0.036), (r * 0.985, h - 0.026), (r, h - 0.016), (r * 1.03, h - 0.011), (r * 1.03, h - 0.005),
                         (r * 0.92, h), (r * 0.84, h - 0.006), (r * 0.8, h - 0.012)], TIN, seg)
    band(u, x, y, z, r * 1.012, 0.04, h - 0.04, label, seg)
    band(u, x, y, z, r * 1.017, h * 0.44, h * 0.58, stripe, seg)
    if pull:
        ring = [(x + r * 0.28 + r * 0.2 * math.cos(math.tau * k / 8), y + r * 0.2 * math.sin(math.tau * k / 8), z + h - 0.006) for k in range(9)]
        u.run(ring, 0.0028, CHROME, 4)
        u.rod((x - r * 0.1, y, z + h - 0.006), (x + r * 0.08, y, z + h - 0.006), 0.004, CHROME, 4)

def canister(u, x, y, z, r, h, body, lid, seg=12):
    """A tin canister for flour or sugar: shouldered lid with a knob, a label plate."""
    u.turned((x, y, z), [(r * 0.94, 0), (r, 0.008), (r, h * 0.82), (r * 0.96, h * 0.85), (r * 0.9, h * 0.86)], body, seg)
    u.turned((x, y, z + h * 0.84), [(r * 0.97, 0), (r * 1.02, 0.01), (r * 0.99, 0.034), (r * 0.7, 0.05), (r * 0.18, 0.058)], lid, seg)
    u.ball((x, y, z + h * 0.84 + 0.07), r * 0.17, r * 0.17, 0.02, lid, 1)
    band(u, x, y, z, r * 1.008, h * 0.2, h * 0.64, CREAM, seg)
    band(u, x, y, z, r * 1.012, h * 0.34, h * 0.5, body, seg)

# ---------------- glass: jars, bottles, shakers ----------------
def jar(u, x, y, z, r, h, content, lid, label=CREAM, seg=12):
    """A glass jar with its contents, a shouldered neck, a ridged lid and a label."""
    u.turned((x, y, z), [(r * 0.84, 0), (r, 0.008), (r, h * 0.6), (r * 0.9, h * 0.72), (r * 0.64, h * 0.8), (r * 0.62, h * 0.86)], GLASS, seg)
    u.turned((x, y, z), [(r * 0.8, 0.006), (r * 0.94, 0.012), (r * 0.94, h * 0.56), (r * 0.82, h * 0.66), (r * 0.5, h * 0.74)], content, seg)
    u.turned((x, y, z + h * 0.84), [(r * 0.68, 0), (r * 0.68, h * 0.1), (r * 0.64, h * 0.115), (r * 0.5, h * 0.115)], lid, seg)
    band(u, x, y, z, r * 1.012, h * 0.16, h * 0.46, label, seg)
    band(u, x, y, z, r * 1.016, h * 0.27, h * 0.35, content, seg)

def squeeze(u, x, y, z, r, h, body, cap=CAPW, seg=10):
    """A squeeze bottle with sloped shoulders and a pointed nozzle cap."""
    u.turned((x, y, z), [(r * 0.8, 0), (r * 0.96, 0.008), (r, 0.03), (r, h * 0.58), (r * 0.88, h * 0.7), (r * 0.5, h * 0.82), (r * 0.36, h * 0.86)], body, seg)
    u.turned((x, y, z + h * 0.85), [(r * 0.4, 0), (r * 0.44, h * 0.03), (r * 0.44, h * 0.08), (r * 0.3, h * 0.13), (r * 0.08, h * 0.17)], cap, seg)
    band(u, x, y, z, r * 1.012, h * 0.2, h * 0.5, CAPW, seg)

def cruet(u, x, y, z, r, h, fill, cork=BROWN, seg=10):
    """A tall bottle of oil or vinegar with a long neck and a stopper."""
    u.turned((x, y, z), [(r * 0.8, 0), (r, 0.008), (r, h * 0.46), (r * 0.78, h * 0.58), (r * 0.3, h * 0.7), (r * 0.27, h * 0.88),
                         (r * 0.36, h * 0.9), (r * 0.36, h * 0.93)], fill, seg)
    u.turned((x, y, z + h * 0.92), [(r * 0.26, 0), (r * 0.26, h * 0.06), (r * 0.34, h * 0.07), (r * 0.34, h * 0.1)], cork, seg)
    band(u, x, y, z, r * 1.012, h * 0.14, h * 0.36, CREAM, seg)

def shaker(u, x, y, z, r, h, fill=CAPW, seg=10):
    """A glass shaker with a domed chrome cap."""
    u.turned((x, y, z), [(r * 0.86, 0), (r, 0.006), (r, h * 0.66), (r * 0.9, h * 0.72)], GLASS, seg)
    u.turned((x, y, z), [(r * 0.8, 0.006), (r * 0.9, 0.01), (r * 0.9, h * 0.5)], fill, seg)
    u.turned((x, y, z + h * 0.68), [(r * 0.9, 0), (r * 0.94, h * 0.04), (r * 0.9, h * 0.14), (r * 0.6, h * 0.28), (r * 0.2, h * 0.32)], CHROME, seg)

# ---------------- paper: sacks, cartons, cups ----------------
def sack(u, x, y, z, w, d, h, body, tag, print_m, seg=16):
    """A paper sack: flat bottom, a belly, a crimped top bound with a tag, and a printed panel on the front (+y)."""
    def at(t, a, grow=1.0):
        width = w * (0.94 + 0.06 * math.sin(math.pi * min(1.0, t * 1.2))) * (1.0 - 0.1 * smooth(0.8, 1.0, t))
        depth = d * (0.88 + 0.12 * smooth(0.0, 0.3, t)) * (1.0 - 0.88 * smooth(0.7, 1.0, t))
        c, s = math.cos(a), math.sin(a)
        e = 2 / 5.0
        return Vector((x + grow * width * math.copysign(abs(c) ** e, c), y + grow * depth * math.copysign(abs(s) ** e, s), z + h * t))
    ts = [0.0, 0.05, 0.2, 0.4, 0.6, 0.76, 0.88, 0.96, 1.0]
    rings = [[at(t, math.tau * k / seg + 0.1) * (1.0) for k in range(seg)] for t in ts]
    for ring in rings[1:-1]:
        for i, p in enumerate(ring): ring[i] = p + Vector((krng.uniform(-0.002, 0.002), krng.uniform(-0.002, 0.002), 0))
    rings[0] = [Vector((p.x, p.y, z)) for p in rings[0]]
    loft(u, rings, body, lambda p: Vector((x, y, p.z)))
    # the printed panel on the front: a coloured block with a pale roundel
    rows_t = (0.2, 0.34, 0.5, 0.64)
    spread = [-0.55, -0.27, 0.0, 0.27, 0.55]
    first, faces = patch(u, [[at(t, math.pi / 2 + a, 1.012) for a in spread] for t in rows_t], tag)
    orient(u, first, lambda p: Vector((x, y, p.z)))
    first, faces = patch(u, [[at(t, math.pi / 2 + a, 1.02) for a in spread[1:4]] for t in (0.28, 0.4, 0.5, 0.58)], print_m)
    orient(u, first, lambda p: Vector((x, y, p.z)))
    # the crimp bound with a strip of tape
    u.box((x - w * 0.86, y - d * 0.16, z + h * 0.84), (x + w * 0.86, y + d * 0.16, z + h * 0.895), tag)
    u.box((x - w * 0.88, y - d * 0.04, z + h * 0.9), (x + w * 0.88, y + d * 0.3, z + h * 0.99), body)
    u.box((x - w * 0.88, y + d * 0.3, z + h * 0.9), (x + w * 0.88, y + d * 0.34, z + h * 0.94), tag)

def tilt_x(u, since, pivot, deg):
    """Turns what was built since `since` about the x axis through pivot (y, z)."""
    u.bm.verts.ensure_lookup_table()
    c = math.cos(math.radians(deg)); s = math.sin(math.radians(deg))
    for v in u.bm.verts[since:]:
        dy, dz = v.co.y - pivot[0], v.co.z - pivot[1]
        v.co.y, v.co.z = pivot[0] + dy * c - dz * s, pivot[1] + dy * s + dz * c

def carton(u, x, y, z, w, d, h, stripe, flaps=(0, 0), seal=True):
    """A cardboard case with a printed panel on its front (+y): a stripe, a pale label, a roundel, handle slots, packing
    tape, and top flaps either shut (seal) or folded up by the angles in flaps (front, back)."""
    u.box((x, y, z), (x + w, y + d, z + h), CARD)
    u.box((x + 0.004, y + 0.004, z + h - 0.002), (x + w - 0.004, y + d - 0.004, z + h + 0.001), CARD_D)       # the dark inside
    fr, bk = flaps
    for side in (0, 1):
        since = u.mark()
        lo, hi = (y + d - 0.002, y + d + d * 0.5) if side == 0 else (y - d * 0.5, y + 0.002)
        # the flap lies flat over the top and is folded about its hinge along the top edge
        if side == 0: u.box((x + 0.002, y + d / 2, z + h), (x + w - 0.002, y + d, z + h + 0.004), CARD)
        else: u.box((x + 0.002, y, z + h), (x + w - 0.002, y + d / 2, z + h + 0.004), CARD)
        ang = fr if side == 0 else bk
        if ang: tilt_x(u, since, (y + d if side == 0 else y, z + h), -ang if side == 0 else ang)
    if seal and not fr and not bk:
        u.box((x + w * 0.4, y + d * 0.08, z + h + 0.003), (x + w * 0.6, y + d * 0.92, z + h + 0.006), TAPE)
        u.box((x + w * 0.4, y + d + 0.001, z + h - 0.07), (x + w * 0.6, y + d + 0.003, z + h + 0.004), TAPE)
    f = y + d + 0.002
    u.box((x + w * 0.08, f - 0.001, z + h * 0.18), (x + w * 0.92, f + 0.001, z + h * 0.34), stripe)
    u.box((x + w * 0.14, f - 0.001, z + h * 0.42), (x + w * 0.62, f + 0.002, z + h * 0.74), WHITE)
    u.rod((x + w * 0.78, f - 0.001, z + h * 0.58), (x + w * 0.78, f + 0.003, z + h * 0.58), h * 0.13, stripe, 10)
    for sx in (x - 0.001, x + w + 0.001):
        u.box((sx - 0.001, y + d * 0.3, z + h * 0.62), (sx + 0.001, y + d * 0.7, z + h * 0.78), INKB)

def cups(u, x, y, z, r, n, body, rim, seg=12):
    """A sleeve of paper cups nested one in another: a tapered stack with a rolled rim every few centimetres."""
    prof = [(r * 0.6, 0)]
    for k in range(n):
        base = 0.03 + k * 0.026
        prof += [(r * 0.62 + (r * 0.34) * (base / (0.03 + n * 0.026)), base), (r * 0.7 + (r * 0.3) * (base / (0.03 + n * 0.026)), base + 0.012),
                 (r * 0.74 + (r * 0.3) * (base / (0.03 + n * 0.026)), base + 0.016)]
    u.turned((x, y, z), prof, body, seg)
    top = prof[-1][1]
    u.turned((x, y, z + top - 0.012), [(prof[-1][0], 0), (prof[-1][0] * 1.06, 0.006), (prof[-1][0] * 1.04, 0.014)], rim, seg)

def napkins(u, x, y, z, w, d, n, wrap):
    """A stack of folded napkins with a paper band round it."""
    for k in range(n):
        u.box((x, y, z + k * 0.0075), (x + w, y + d, z + k * 0.0075 + 0.0072), CREAM if k % 3 else WHITE)
    u.box((x + w * 0.38, y - 0.002, z), (x + w * 0.62, y + d + 0.002, z + n * 0.0075), wrap)

def mug(u, x, y, z, r, h, body, yaw=0.0, seg=12):
    """A diner mug with a thick rim and a handle."""
    u.turned((x, y, z), [(r * 0.86, 0), (r, 0.01), (r * 1.01, h * 0.9), (r * 1.06, h)], body, seg)
    u.turned((x, y, z + h * 0.97), [(r * 0.96, 0), (r * 0.92, 0.002)], BLACK, seg)                          # the dark coffee
    d = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)); side = Vector((-d.y, d.x, 0))
    pts = [Vector((x, y, z)) + d * (r * (1.0 + 0.4 * math.sin(math.pi * k / 6))) + Vector((0, 0, h * (0.82 - 0.64 * k / 6))) for k in range(7)]
    u.run(pts, 0.0075, body, 6)
