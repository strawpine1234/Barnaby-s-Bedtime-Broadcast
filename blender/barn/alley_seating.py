"""The seating behind the bowlers: for each pair of lanes a red vinyl bench facing the pins, with its scoring table
between it and the ball return. Run from inside alley_blockout.py after alley_lanes.py (uses Gear, Unit's helpers, shoe,
cowboy_hat, tone, picture_mat, lettering, quad, spot, c3, wx, wy, SLOT, GLYPHS, BRASS, COUNTER_WOOD, COUNTER_TOP, np,
bmesh, math, Vector, random). Each bench and table is built around its own origin, then turned into place; the gaps
between the benches are the way through to the lanes."""
GLYPHS.update({"9": "01110 10001 10001 01111 00001 00001 01110", "X": "10001 10001 01010 00100 01010 10001 10001",
               "/": "00001 00010 00010 00100 01000 01000 10000"})

BACK_Y = 0.0                                       # while being built, a piece faces +y from its back at y = 0
BENCH_X, TABLE_X = 915, 966                        # sketch px: the benches' backs, the tables' lane-side edge
BENCH_W, TABLE_W = 1.75, 0.52                      # metres across
VINYL, PIPING = tone("vinyl", 168, 30, 40), tone("piping", 238, 224, 190)
CHROME = tone("chrome", 176, 180, 188)
PAPER, PENCIL, GRAPHITE = tone("paper", 236, 230, 212), tone("pencil", 240, 184, 40), tone("graphite", 40, 38, 40)

class Seat(Gear):
    """d runs from the bench's back toward the lanes."""
    def at(self, x, d, z): return (x, BACK_Y + d, z)
    def slab(self, x0, x1, d0, d1, z0, z1, m):
        self.box(self.at(x0, d0, z0), self.at(x1, d1, z1), m, 0)
    def soft(self, x0, x1, d0, d1, z0, z1, m, round_=0.028, lean=0.0):
        """A padded block with rounded edges; lean tips its top back toward d = 0."""
        made = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        lo, hi = self.at(x0, d0, z0), self.at(x1, d1, z1)
        for v in made: v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
        edges = list({e for v in made for e in v.link_edges})
        new = bmesh.ops.bevel(self.bm, geom=edges, offset=round_, segments=3, affect="EDGES", profile=0.5)
        done = {f for v in new["verts"] for f in v.link_faces}      # the flat sides too, which the bevel remakes
        i = self.slot(m)
        for f in done: f.material_index = i; f.smooth = True
        if lean:
            for v in {v for f in done for v in f.verts}: v.co.y -= lean * (v.co.z - z0) / (z1 - z0)
    def outline(self, x0, x1, points, m):
        """A side-on shape of (d, z) points, as thick as x0 to x1."""
        ends = [[self.bm.verts.new(self.at(x, d, z)) for d, z in points] for x in (x0, x1)]
        n = len(points)
        made = [self.bm.faces.new(ends[0]), self.bm.faces.new(list(reversed(ends[1])))]
        made += [self.bm.faces.new((ends[0][k], ends[1][k], ends[1][(k + 1) % n], ends[0][(k + 1) % n])) for k in range(n)]
        bmesh.ops.recalc_face_normals(self.bm, faces=made)
        i = self.slot(m)
        for f in made: f.material_index = i

# ---------------- a bench ----------------
def place(o, px, py, turn):
    o.location = (wx(px), wy(py), 0.0); o.rotation_euler.z = turn
    return o

def bench(n, py, extra=None):
    u = Seat()
    x0, x1 = -BENCH_W / 2, BENCH_W / 2
    end = [(0.0, 0.0), (0.58, 0.0), (0.61, 0.38), (0.66, 0.5), (0.62, 0.57), (0.2, 0.6), (0.12, 0.88), (0.06, 0.93), (0.0, 0.93)]
    for a, b in ((x0, x0 + 0.055), (x1 - 0.055, x1)):                             # shaped wooden ends with chrome arm rails
        u.outline(a, b, end, COUNTER_WOOD)
        mid = (a + b) / 2
        u.run([u.at(mid, 0.18, 0.625), u.at(mid, 0.6, 0.595), u.at(mid, 0.655, 0.52)], 0.022, CHROME, 10)
    inner0, inner1 = x0 + 0.055, x1 - 0.055
    u.slab(inner0, inner1, 0.0, 0.055, 0.28, 0.9, COUNTER_WOOD)                   # back board and its brass cap
    u.slab(inner0, inner1, -0.0, 0.07, 0.9, 0.925, BRASS)
    u.slab(inner0, inner1, 0.14, 0.58, 0.28, 0.37, COUNTER_WOOD)                  # seat frame
    u.rod(u.at(inner0, 0.52, 0.13), u.at(inner1, 0.52, 0.13), 0.018, CHROME)      # foot rail
    seats = max(2, round((inner1 - inner0) / 0.43))
    step = (inner1 - inner0) / seats
    for i in range(seats):
        a, b = inner0 + i * step + 0.006, inner0 + (i + 1) * step - 0.006
        mid = (a + b) / 2
        u.soft(a, b, 0.16, 0.64, 0.365, 0.475, VINYL, 0.04)
        u.soft(a, b, 0.115, 0.215, 0.5, 0.875, VINYL, 0.04, lean=0.06)
        u.rod(u.at(mid - 0.045, 0.214, 0.54), u.at(mid - 0.045, 0.16, 0.835), 0.008, PIPING, 6)    # two cream stripes
        u.rod(u.at(mid + 0.045, 0.214, 0.54), u.at(mid + 0.045, 0.16, 0.835), 0.008, PIPING, 6)
        for side in (-1, 1):
            u.rod(u.at(mid + side * 0.045, 0.23, 0.475), u.at(mid + side * 0.045, 0.6, 0.475), 0.007, PIPING, 6)
    if extra: extra(u, inner0, inner1)
    return place(u.finish(f"bench{n}"), BENCH_X, py, -math.pi / 2)      # facing east, down the lanes

# ---------------- things left behind ----------------
def popcorn(u, x0, x1):
    """A striped tub tipped over on the seat, spilling."""
    r = random.Random(4)
    x, d, z = x0 + 0.3, 0.42, 0.475
    mark = u.mark()
    for k in range(10):                                                            # stripes: ten red and white staves
        a0, a1 = math.tau * k / 10, math.tau * (k + 1) / 10
        ring = [u.bm.verts.new((x + r_ * math.cos(a), BACK_Y + d + r_ * math.sin(a), z + h))
                for r_, h, a in ((0.05, 0.0, a0), (0.05, 0.0, a1), (0.072, 0.15, a1), (0.072, 0.15, a0))]
        u.bm.faces.new(ring).material_index = u.slot(PIPING if k % 2 else VINYL)
    u.settle(mark, (x, BACK_Y + d, z + 0.07), z, pitch=98, yaw=12)
    corn = [tone("popcorn", 244, 220, 140), tone("popcorn2", 250, 238, 190)]
    for k in range(24):
        px = x + 0.1 + abs(r.gauss(0, 0.07)); pd = d + r.gauss(0, 0.06)
        u.ball(u.at(px, min(0.6, max(0.25, pd)), z + 0.012), 0.016, 0.015, 0.012, r.choice(corn), 1)
    for k in range(7):                                                             # and some on the floor
        u.ball(u.at(x + r.uniform(0.0, 0.35), r.uniform(0.62, 0.68), 0.011), 0.015, 0.014, 0.011, r.choice(corn), 1)

def kicked_off_shoes(u, x0, x1):
    sole, lace = tone("sole", 52, 40, 32), tone("lace", 240, 236, 224)
    red, cream = tone("shoered", 164, 38, 40), tone("shoecream", 226, 208, 170)
    mid = (x0 + x1) / 2
    mark = u.mark(); shoe(u, mid - 0.34, BACK_Y + 0.4, 0.0, red, cream, sole, lace)
    u.settle(mark, (mid - 0.2, BACK_Y + 0.4, 0.05), 0.0, yaw=74)
    mark = u.mark(); shoe(u, mid + 0.08, BACK_Y + 0.46, 0.0, red, cream, sole, lace)
    u.settle(mark, (mid + 0.22, BACK_Y + 0.46, 0.05), 0.0, roll=82, yaw=128)

def forgotten_hat(u, x0, x1):
    mark = u.mark()
    cowboy_hat(u, u.at(x1 - 0.2, 0.4, 0.475), tone("hat_tan", 176, 128, 76), tone("hat_band", 92, 40, 30))
    u.settle(mark, u.at(x1 - 0.2, 0.4, 0.52), 0.474, pitch=-7, yaw=25)

# ---------------- the scoring tables ----------------
def sheet_art(seed, names, thrown):
    """320 x 224: a paper score sheet, one row a bowler, filled in as far as frame `thrown`."""
    r = np.random.default_rng(seed)
    img = np.ones((224, 320, 3), np.float32) * c3(238, 232, 212)
    red, line, ink = c3(170, 36, 40), c3(110, 120, 150), c3(30, 40, 96)
    img[6:34, 8:312] = red
    lettering(img, "BARN SCORES", 160, 13, 2, c3(250, 244, 224), c3(90, 14, 20))
    top, high = 42, 44
    for row in range(5): img[top + row * high:top + row * high + 2, 8:312] = line
    for x in [8, 90] + [90 + k * 22 for k in range(1, 11)]: img[top:top + 4 * high + 2, x:x + 2] = line
    for row, name in enumerate(names):
        y = top + row * high
        lettering(img, name, 49, y + 15, 2, ink, img[y + 20, 60].copy())
        total = 0
        for f in range(thrown - (row >= 2)):
            x = 90 + f * 22
            mark_ = ["X", "/", str(r.integers(1, 9))][int(r.choice(3, p=(0.2, 0.3, 0.5)))]
            lettering(img, mark_, x + 12, y + 6, 1, ink, ink)
            total += int(r.integers(6, 21))
            lettering(img, str(total), x + 12, y + 26, 1, ink, ink)
    return img

def scoring_table(n, py, names, thrown, spilled):
    u = Seat()
    x0, x1 = -TABLE_W / 2, TABLE_W / 2; mid = 0.0
    top = 0.74
    u.soft(mid - 0.17, mid + 0.17, 0.1, 0.46, 0.0, 0.05, tone("cabblack", 24, 22, 26), 0.015)      # foot
    u.slab(mid - 0.09, mid + 0.09, 0.19, 0.37, 0.05, top - 0.06, COUNTER_WOOD)                       # column
    for z in (0.1, 0.6): u.slab(mid - 0.1, mid + 0.1, 0.18, 0.38, z, z + 0.022, BRASS)
    u.soft(x0, x1, 0.03, 0.62, top - 0.06, top, COUNTER_TOP, 0.018)
    for d in (0.033, 0.617): u.rod(u.at(x0 + 0.03, d, top - 0.03), u.at(x1 - 0.03, d, top - 0.03), 0.012, CHROME)
    u.slab(x0 + 0.02, x1 - 0.02, 0.04, 0.12, top, top + 0.075, COUNTER_WOOD)                         # raised back shelf
    # a little shaded lamp leaning over the sheet
    shade = tone("lampshade", 36, 92, 70)
    foot = x0 + 0.09
    u.turned(u.at(foot, 0.08, top + 0.075), [(0.038, 0.0), (0.03, 0.014)], BRASS, 12)
    u.run([u.at(foot, 0.08, top + 0.08), u.at(foot, 0.08, top + 0.25), u.at(foot + 0.04, 0.13, top + 0.29),
           u.at(foot + 0.07, 0.18, top + 0.27)], 0.009, BRASS, 8)
    u.turned(u.at(foot + 0.08, 0.195, top + 0.2), [(0.07, 0.0), (0.055, 0.04), (0.02, 0.068)], shade, 14)
    u.ball(u.at(foot + 0.08, 0.195, top + 0.205), 0.026, 0.026, 0.02, tone("bulb", 255, 236, 170), 1)
    # pencils
    for k, (a, b) in enumerate((((x1 - 0.11, 0.3), (x1 - 0.05, 0.45)), ((mid - 0.03, 0.55), (mid + 0.13, 0.575)))):
        tip = (b[0] + (b[0] - a[0]) * 0.14, b[1] + (b[1] - a[1]) * 0.14)
        u.rod(u.at(a[0], a[1], top + 0.007), u.at(b[0], b[1], top + 0.007), 0.006, PENCIL, 6)
        u.rod(u.at(b[0], b[1], top + 0.007), u.at(tip[0], tip[1], top + 0.007), 0.003, GRAPHITE, 6)
        u.rod(u.at(a[0], a[1], top + 0.007), u.at(a[0] - (b[0] - a[0]) * 0.1, a[1] - (b[1] - a[1]) * 0.1, top + 0.007), 0.0065, VINYL, 6)
    # a paper cup, standing or knocked over with its puddle
    cup = [(0.03, 0.0), (0.042, 0.115), (0.045, 0.12)]
    cx, cd = x1 - 0.1, 0.19
    mark = u.mark()
    u.turned(u.at(cx, cd, top), cup, PAPER, 12)
    u.turned(u.at(cx, cd, top + 0.045), [(0.037, 0.0), (0.0392, 0.03)], VINYL, 12)
    if spilled:
        u.settle(mark, u.at(cx, cd, top + 0.06), top, pitch=94, yaw=62)
        soda = tone("soda", 96, 48, 22)
        for dx, dd, r in ((0.01, 0.13, 0.05), (-0.03, 0.17, 0.035), (0.03, 0.19, 0.022), (-0.07, 0.22, 0.014)):
            u.turned(u.at(cx + dx, cd + dd, top), [(r, 0.0), (r * 0.86, 0.0025)], soda, 14, False)
    else:
        u.rod(u.at(cx, cd, top + 0.08), u.at(cx + 0.035, cd + 0.01, top + 0.19), 0.005, VINYL, 6)     # straw
    place(u.finish(f"scoretable{n}"), TABLE_X, py, math.pi / 2)        # its raised shelf toward the lanes, the sheet to the bench
    # the score sheet itself, lying a little crooked, read from the bench
    paint = picture_mat(f"score_sheet{n}", sheet_art(60 + n, names, thrown))
    turn = math.radians((7, -11, 4, -6)[n])
    cx, cy = mid - 0.06, BACK_Y + 0.37
    def corner(a, b): return (cx + a * math.cos(turn) - b * math.sin(turn), cy + a * math.sin(turn) + b * math.cos(turn), top + 0.002)
    w, h = 0.15, 0.105
    sheet = quad(f"scoresheet{n}", [corner(w, h), corner(-w, h), corner(-w, -h), corner(w, -h)], [(0, 0), (1, 0), (1, 1), (0, 1)], paint)
    place(sheet, TABLE_X, py, math.pi / 2)

def seating():
    extras = (popcorn, kicked_off_shoes, None, forgotten_hat)
    sheets = ((("DUSTY", "SUE", "TEX", "MABEL"), 7, False), (("ROY", "DOT", "BUCK", "LU"), 10, True),
              (("BEAU", "ANNE", "CLAY", "NELL"), 4, False), (("PETE", "KAY", "SAM", "LOU"), 9, False))
    for n in range(4):
        py = 134 + (2 * n + 1) * SLOT                              # the middle of each pair of lanes
        bench(n, py, extras[n])
        scoring_table(n, py, *sheets[n])

seating()
