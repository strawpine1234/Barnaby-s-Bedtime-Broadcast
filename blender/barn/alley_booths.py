"""Booths and cafe tables on the empty floor beside the arcade (west end, between the arcade cabinets and the serving
window wall). Run from inside alley_blockout.py after alley_lounge.py (uses Gear, shared, put, table_mesh, chair_mesh,
tone, wx, wy, TABLE_TOP, FRAME_CHROME, SEAT_RED, TOP_CREAM, FOOT_BLACK, COUNTER_WOOD, part, bmesh, math, Vector).
Three high-backed red vinyl booths stand end-on against the west wall, three round tables with chairs in front of them.
The only things on any table are a ketchup bottle and a mustard bottle."""

def sauce_bottles(u, x, y, turn=0.0, lean=0.0):
    """A ketchup and a mustard bottle standing on a table top, a hand apart."""
    for dx, dy, m in ((0.0, 0.0, tone("ketchup", 190, 30, 26)), (0.055, 0.02 + lean, tone("mustard", 236, 184, 30))):
        bx = x + dx * math.cos(turn) - dy * math.sin(turn); by = y + dx * math.sin(turn) + dy * math.cos(turn)
        u.turned((bx, by, TABLE_TOP), [(0.022, 0.0), (0.024, 0.09), (0.01, 0.12), (0.008, 0.135)], m, 10)
        u.turned((bx, by, TABLE_TOP + 0.135), [(0.009, 0.0), (0.004, 0.018)], FOOT_BLACK, 8)

def sauces_mesh(n, x, y, turn):
    u = Gear(); sauce_bottles(u, x, y, turn)
    return shared(u, f"sauces{n}")

# ---------------- a booth: two benches with tall padded backs round a table; the open end faces +x ----------------
BOOTH_LONG, SEAT_D, GAP = 1.7, 0.5, 0.78            # bench length, seat depth, space between the benches (the table is a little narrower)

def booth_mesh():
    u = Gear()
    wood = COUNTER_WOOD
    vinyl = SEAT_RED
    edge = tone("diner_edge", 214, 208, 196)
    half, y0 = BOOTH_LONG / 2, GAP / 2
    for s in (-1, 1):
        a, b = y0, y0 + SEAT_D                         # seat from the table out to the back
        lo, hi = (min(s * a, s * b), max(s * a, s * b))
        u.box((-half, lo, 0.0), (half, hi, 0.30), wood, 2)                                        # the base
        part(u.bm, (-half, lo, 0.30), (half, hi, 0.46), u.slot(vinyl), 0, bevel=0.03)             # the seat cushion
        trim = tone("booth_trim", 96, 24, 24)
        n = 11; cw = BOOTH_LONG / n
        face, deep = (hi, hi + 0.055) if s > 0 else (lo, lo - 0.055)                    # the padded face of the back, and its depth
        bk0, bk1 = (deep, deep + 0.07) if s > 0 else (deep - 0.07, deep)
        part(u.bm, (-half, bk0, 0.30), (half, bk1, 1.22), u.slot(trim), 0, bevel=0.01)            # the plain backing board
        for i in range(n):                                                                         # tall channels, each one puffed up
            x0 = -half + i * cw + 0.006
            f0, f1 = min(face, deep), max(face, deep)
            part(u.bm, (x0, f0, 0.40), (x0 + cw - 0.012, f1, 1.17), u.slot(vinyl), 0, bevel=0.032)
        u.box((-half - 0.02, min(face, bk0), 1.17), (half + 0.02, max(face, bk1), 1.235), trim)   # a dark capping along the top
        for ex in (-half - 0.02, half):                                                            # side panels at both ends
            u.box((ex, min(face, bk0), 0.30), (ex + 0.02, max(face, bk1), 1.235), trim)
    # the table: a cream top with a chrome edge on one fat pedestal bolted to the floor
    tw, td = BOOTH_LONG * 0.66, GAP - 0.04
    u.box((-tw / 2, -td / 2, 0.7), (tw / 2, td / 2, 0.746), FRAME_CHROME)
    u.box((-tw / 2 + 0.012, -td / 2 + 0.012, 0.746), (tw / 2 - 0.012, td / 2 - 0.012, 0.7505), TOP_CREAM)
    u.turned((0, 0, 0.0), [(0.2, 0.0), (0.19, 0.02), (0.06, 0.05)], FOOT_BLACK, 20)
    u.turned((0, 0, 0.05), [(0.05, 0.0), (0.05, 0.65)], FRAME_CHROME, 14)
    u.box((-0.2, -0.12, 0.6), (0.2, 0.12, 0.7), FOOT_BLACK)
    return shared(u, "boothset")

# booth: sketch (x, y) of the middle of its table
BOOTHS = ((157, 250), (157, 316), (157, 382))
# cafe table: (sketch x, y), chairs as (compass degrees round the table, distance m, twist degrees)
CAFE = (((242, 246), ((10, 0.62, 6), (100, 0.66, -14), (200, 0.6, 10), (290, 0.7, 22))),
        ((248, 318), ((35, 0.62, -6), (150, 0.64, 12), (255, 0.62, -18))),
        ((240, 390), ((0, 0.64, 8), (95, 0.6, -10), (185, 0.68, 20), (280, 0.62, -4))))

def booths():
    booth, top, chair = booth_mesh(), table_mesh(), chair_mesh()
    for n, (px, py) in enumerate(BOOTHS):
        at = Vector((wx(px), wy(py), 0.0))
        put(f"booth{n}", booth, at)
        put(f"boothsauce{n}", sauces_mesh(n, 0.0, 0.1 - 0.05 * n, 0.3 * (n - 1)), at)
    for n, ((px, py), chairs) in enumerate(CAFE):
        at = Vector((wx(px), wy(py), 0.0))
        put(f"cafetable{n}", top, at)
        put(f"cafesauce{n}", sauces_mesh(10 + n, 0.05, -0.08 * (n % 2), 0.6 * n), at)
        for k, (round_, far, twist) in enumerate(chairs):
            a = math.radians(round_)
            seat = at + Vector((math.cos(a), math.sin(a), 0.0)) * far
            put(f"cafechair{n}_{k}", chair, seat, a + math.pi + math.radians(twist))

booths()
