"""The prize shelves and the shoe cubbies, filled. Run from inside alley_blockout.py after alley_counters.py (uses
part, COUNTER_WOOD, BRASS, mat, link, S, bmesh, Vector, math, np). Each unit and everything on it is one mesh the
size of the grey box it replaces, so the walkthrough collides with it exactly as before. Both face east."""
import random
from mathutils import Euler
from mathutils.bvhtree import BVHTree

def tone(name, r, g, b):
    return mat("toy_" + name, tuple(((c / 255) ** 2.2) for c in (r, g, b)))

class Unit:
    """Collects boards, balls, turned shapes and flat pieces into one mesh."""
    def __init__(self):
        self.bm = bmesh.new(); self.mats = [COUNTER_WOOD]
    def slot(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def box(self, lo, hi, m, grain=1):
        part(self.bm, lo, hi, self.slot(m), grain)
    def paint(self, verts, m, smooth=True):
        i = self.slot(m)
        for f in {f for v in verts for f in v.link_faces}: f.material_index = i; f.smooth = smooth
    def ball(self, c, rx, ry, rz, m, fine=2):
        made = bmesh.ops.create_icosphere(self.bm, subdivisions=fine, radius=1.0)["verts"]
        for v in made: v.co = Vector((c[0] + v.co.x * rx, c[1] + v.co.y * ry, c[2] + v.co.z * rz))
        self.paint(made, m)
    def turned(self, c, profile, m, seg=10, smooth=True):
        """A shape spun about the upright axis from (radius, height) pairs, bottom to top."""
        rings = [[self.bm.verts.new((c[0] + r * math.cos(math.tau * k / seg), c[1] + r * math.sin(math.tau * k / seg), c[2] + z))
                  for k in range(seg)] for r, z in profile]
        made = [self.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for a, b in zip(rings, rings[1:]) for k in range(seg)]
        made += [self.bm.faces.new(list(reversed(rings[0]))), self.bm.faces.new(rings[-1])]
        i = self.slot(m)
        for f in made: f.material_index = i; f.smooth = smooth and len(f.verts) == 4
    def mark(self):
        return len(self.bm.verts)
    def settle(self, since, pivot, floor, roll=0.0, pitch=0.0, yaw=0.0, xs=None, ys=None):
        """Knocks everything built since mark() askew (degrees), then rests it on floor and keeps it inside xs, ys."""
        self.bm.verts.ensure_lookup_table()
        made = self.bm.verts[since:]
        turn = Euler((math.radians(roll), math.radians(pitch), math.radians(yaw)), "XYZ").to_matrix()
        c = Vector(pivot)
        for v in made: v.co = turn @ (v.co - c) + c
        move = Vector((0, 0, floor - min(v.co.z for v in made)))
        for i, span in ((0, xs), (1, ys)):
            if span:
                low, high = min(v.co[i] for v in made), max(v.co[i] for v in made)
                move[i] = max(span[0] - low, min(0.0, span[1] - high))
        for v in made: v.co += move
    def drape(self, under, since, floor, ys):
        """Drops what was built since mark() `since` onto the floor and onto what was built from `under` to `since`.
        It may tip and slide sideways (staying inside ys); of the ways that leave one end down on the floor, it takes
        the one that lets its middle sink lowest."""
        self.bm.verts.ensure_lookup_table(); self.bm.faces.ensure_lookup_table()
        self.bm.verts.index_update()
        low, high = self.bm.verts[under:since], self.bm.verts[since:]
        def faces(first, last):
            return [[v.index - first for v in f.verts] for f in self.bm.faces if all(first <= v.index < last for v in f.verts)]
        below = BVHTree.FromPolygons([v.co.copy() for v in low], faces(under, since))
        mine = faces(since, len(self.bm.verts))
        start = [v.co.copy() for v in high]
        middle = sum(start, Vector()) / len(start)
        up, down = Vector((0, 0, 1)), Vector((0, 0, -1))
        best = None
        for about_x in range(-48, 49, 3):
            for about_y in (-16, -8, 0, 8, 16):
                turn = Euler((math.radians(about_x), math.radians(about_y), 0.0), "XYZ").to_matrix()
                tipped = [turn @ (p - middle) + middle for p in start]
                least, most = ys[0] - min(p.y for p in tipped), ys[1] - max(p.y for p in tipped)
                if least > most: continue
                for slide in sorted({min(most, max(least, 0.025 * k)) for k in range(-4, 5)}):
                    pts = [p + Vector((0, slide, 0)) for p in tipped]
                    lift = max(floor - p.z for p in pts)
                    for p in pts:                                                # its corners against what is below
                        hit = below.ray_cast(Vector((p.x, p.y, p.z + 2.0)), down)[0]
                        if hit: lift = max(lift, hit.z - p.z)
                    tree = BVHTree.FromPolygons(pts, mine)
                    for v in low:                                                # and what is below against its faces
                        hit = tree.ray_cast(Vector((v.co.x, v.co.y, v.co.z - 2.0)), up)[0]
                        if hit: lift = max(lift, v.co.z - hit.z)
                    hovering = min(p.z for p in pts) + lift - floor > 0.006      # an end must reach the shelf
                    score = lift + 0.00002 * (abs(about_x) + abs(about_y)) + 0.02 * abs(slide) + (1.0 if hovering else 0.0)
                    if best is None or score < best[0]: best = (score, lift, pts)
        for v, p in zip(high, best[2]): v.co = p + up * best[1]
    def finish(self, name):
        self.bm.normal_update()
        me = bpy.data.meshes.new(name); self.bm.to_mesh(me); self.bm.free()
        o = link(name, me, self.mats[0])
        for m in self.mats[1:]: me.materials.append(m)
        return o

# ---------------- prizes: each sits on a shelf at p and faces +x ----------------
def plush(u, p, fur, light, kind="bear", s=1.0):
    x, y, z = p
    ink, pink = tone("eye", 16, 12, 12), tone("inner", 226, 140, 150)
    def at(dx, dy, dz): return (x + dx * s, y + dy * s, z + dz * s)
    u.ball(at(0, 0, 0.085), 0.062 * s, 0.07 * s, 0.085 * s, fur)
    u.ball(at(0.045, 0, 0.082), 0.025 * s, 0.045 * s, 0.055 * s, light)             # tummy
    u.ball(at(0.005, 0, 0.212), 0.062 * s, 0.07 * s, 0.062 * s, fur)                # head
    for k in (-1, 1):
        u.ball(at(0.058, 0.026 * k, 0.232), 0.009 * s, 0.009 * s, 0.01 * s, ink, 1)
        u.ball(at(0.048, 0.082 * k, 0.105), 0.032 * s, 0.025 * s, 0.045 * s, fur)   # arms
        u.ball(at(0.062, 0.048 * k, 0.027), 0.05 * s, 0.03 * s, 0.027 * s, fur)     # legs
        u.ball(at(0.11, 0.048 * k, 0.027), 0.006 * s, 0.022 * s, 0.02 * s, light)   # soles
        if kind == "bunny":
            u.ball(at(-0.005, 0.034 * k, 0.318), 0.014 * s, 0.022 * s, 0.065 * s, fur)
            u.ball(at(0.007, 0.034 * k, 0.318), 0.006 * s, 0.012 * s, 0.048 * s, pink)
        else:
            u.ball(at(0.0, 0.056 * k, 0.268), 0.016 * s, 0.027 * s, 0.027 * s, fur)
            u.ball(at(0.012, 0.056 * k, 0.268), 0.008 * s, 0.016 * s, 0.016 * s, light)
    if kind == "pig":
        u.ball(at(0.065, 0, 0.202), 0.018 * s, 0.032 * s, 0.024 * s, pink)
        for k in (-1, 1): u.ball(at(0.083, 0.012 * k, 0.202), 0.004 * s, 0.005 * s, 0.007 * s, ink, 1)
    else:
        u.ball(at(0.055, 0, 0.196), 0.025 * s, 0.032 * s, 0.024 * s, light)         # muzzle
        u.ball(at(0.081, 0, 0.206), 0.008 * s, 0.012 * s, 0.008 * s, ink, 1)

def play_ball(u, p, colour, band, r=0.075):
    x, y, z = p
    u.ball((x, y, z + r), r, r, r, colour)
    u.ball((x, y, z + r), r * 1.015, r * 1.015, r * 0.22, band)

def pin_trophy(u, p):
    x, y, z = p
    gold = tone("gold", 224, 172, 60)
    u.box((x - 0.055, y - 0.055, z), (x + 0.055, y + 0.055, z + 0.045), COUNTER_WOOD)
    u.turned((x, y, z + 0.045), [(0.028, 0), (0.048, 0.045), (0.045, 0.09), (0.02, 0.14), (0.018, 0.165), (0.027, 0.19), (0.012, 0.215)], gold)

def cowboy_hat(u, p, felt, band):
    x, y, z = p
    u.turned((x, y, z), [(0.105, 0.0), (0.115, 0.022), (0.098, 0.016)], felt, 14)
    u.turned((x, y, z + 0.014), [(0.062, 0.0), (0.06, 0.028)], band, 14)
    u.turned((x, y, z + 0.042), [(0.06, 0.0), (0.05, 0.05), (0.028, 0.062)], felt, 14)

def game_stack(u, p, colours):
    x, y, z = p
    for i, (c, w) in enumerate(zip(colours, (0.2, 0.17, 0.14))):
        z0 = z + i * 0.056
        mark = u.mark()
        u.box((x - 0.07, y - w / 2, z0), (x + 0.07, y + w / 2, z0 + 0.054), c)
        u.box((x + 0.07, y - w / 4, z0 + 0.012), (x + 0.073, y + w / 4, z0 + 0.042), tone("label", 238, 230, 206))
        u.settle(mark, (x, y, z0), z0, yaw=(14, -19, 31)[i])

def badge_card(u, p):
    """Three tin sheriff stars on a stand-up card."""
    x, y, z = p
    u.box((x - 0.01, y - 0.14, z), (x, y + 0.14, z + 0.15), tone("card", 150, 34, 38))
    gold = tone("gold", 224, 172, 60)
    for k in (-1, 0, 1):
        cy, cz = y + k * 0.088, z + 0.078
        mid = u.bm.verts.new((x + 0.008, cy, cz))
        rim = [u.bm.verts.new((x + 0.002, cy + math.sin(math.pi * i / 5) * (0.038 if i % 2 == 0 else 0.017),
                               cz + math.cos(math.pi * i / 5) * (0.038 if i % 2 == 0 else 0.017))) for i in range(10)]
        for i in range(10):
            u.bm.faces.new((mid, rim[(i + 1) % 10], rim[i])).material_index = u.slot(gold)

def candy_bowl(u, p, rnd):
    x, y, z = p
    u.turned((x, y, z), [(0.05, 0.0), (0.085, 0.05), (0.09, 0.056)], tone("bowl", 210, 214, 220), 12)
    sweets = [tone(n, *c) for n, c in (("red", (206, 40, 48)), ("blue", (40, 108, 200)), ("green", (46, 160, 82)), ("yellow", (240, 196, 50)))]
    for i in range(16):
        a, d = rnd.uniform(0, math.tau), rnd.uniform(0, 0.062)
        u.ball((x + d * math.cos(a), y + d * math.sin(a), z + 0.062 + rnd.uniform(0, 0.022) * (1 - d / 0.07)), 0.018, 0.018, 0.018, rnd.choice(sweets), 1)
    for dx, dy in ((0.07, 0.11), (0.04, 0.15), (-0.01, 0.125), (0.09, -0.12)):       # spilled
        u.ball((x + dx, y + dy, z + 0.018), 0.018, 0.018, 0.018, rnd.choice(sweets), 1)

def prize_shelf(x1, y1, x2, y2, h):
    x0, xa = (x1 - 584) * S, (x2 - 584) * S
    ya, yb = -(y2 - 307) * S, -(y1 - 307) * S
    u = Unit(); rnd = random.Random(5)
    lining = mat("counter_kick", (0.03, 0.016, 0.01))
    u.box((x0, ya, 0), (x0 + 0.02, yb, h), lining)                                  # back board
    for y in (ya, yb - 0.04): u.box((x0 + 0.02, y, 0), (xa, y + 0.04, h), COUNTER_WOOD, 2)
    u.box((x0 + 0.02, ya + 0.04, 0), (xa - 0.02, yb - 0.04, 0.72), COUNTER_WOOD, 2)  # closed cupboard below
    mid = (ya + yb) / 2
    for a, b in ((ya + 0.08, mid - 0.02), (mid + 0.02, yb - 0.08)):
        u.box((xa - 0.02, a, 0.12), (xa - 0.006, b, 0.64), COUNTER_WOOD, 2)
    for y in (mid - 0.06, mid + 0.06): u.ball((xa - 0.004, y, 0.4), 0.012, 0.016, 0.016, BRASS)
    shelves = (0.72, 1.12, 1.52, 1.86)
    for z in shelves[1:]:
        u.box((x0 + 0.02, ya + 0.04, z - 0.03), (xa, yb - 0.04, z), COUNTER_WOOD)
    u.box((x0 + 0.02, ya + 0.04, 0.72), (xa, yb - 0.04, 0.75), COUNTER_WOOD)
    u.box((x0 + 0.02, ya, h - 0.04), (xa + 0.015, yb, h), COUNTER_WOOD)

    brown, tan, cream = tone("brown", 146, 90, 48), tone("tan", 198, 150, 94), tone("cream", 236, 214, 176)
    blue, rose, white = tone("plushblue", 96, 142, 204), tone("plushrose", 222, 120, 140), tone("plushwhite", 232, 228, 220)
    red, teal, mustard = tone("red", 206, 40, 48), tone("teal", 38, 134, 140), tone("yellow", 240, 196, 50)
    felt, black = tone("felt", 118, 78, 44), tone("eye", 16, 12, 12)
    x = (x0 + xa) / 2 + 0.01
    rows = [
        (0.75, [lambda p: game_stack(u, p, (teal, red, mustard)), lambda p: play_ball(u, p, red, white),
                lambda p: candy_bowl(u, p, rnd), lambda p: play_ball(u, p, blue, mustard), lambda p: game_stack(u, p, (red, mustard, teal))]),
        (1.12, [lambda p: plush(u, p, brown, tan), lambda p: plush(u, p, white, rose, "bunny", 0.95),
                lambda p: plush(u, p, rose, cream, "pig"), lambda p: plush(u, p, tan, cream),
                lambda p: plush(u, p, blue, white, "bunny", 0.95), lambda p: plush(u, p, brown, cream)]),
        (1.52, [lambda p: cowboy_hat(u, p, felt, red), lambda p: pin_trophy(u, p), lambda p: badge_card(u, p),
                lambda p: pin_trophy(u, p), lambda p: cowboy_hat(u, p, black, mustard)]),
        (1.86, [lambda p: plush(u, p, tan, cream, "bear", 0.8), lambda p: play_ball(u, p, teal, white, 0.062),
                lambda p: plush(u, p, rose, cream, "pig", 0.8),
                lambda p: play_ball(u, p, mustard, red, 0.062), lambda p: plush(u, p, brown, tan, "bear", 0.8)]),
    ]
    # how each thing has been left: (roll, pitch, yaw) in degrees and a shove along the shelf in metres
    mess = {0.75: [(0, 0, -8, 0.0), (0, 0, 0, 0.07), (0, 0, 0, -0.02), (0, 0, 0, -0.06), (0, 0, 11, 0.01)],
            1.12: [(-13, -6, 24, 0.0), (7, 5, -31, -0.02), (0, 17, 12, 0.03), (19, -4, -18, -0.01),
                   (-5, -9, 22, -0.055), (86, 0, -14, 0.06)],                        # the last bear has toppled over
            1.52: [(0, -9, 25, 0.04), (0, 0, 20, -0.01), (0, -7, -9, 0.02), (84, 0, -22, 0.0), (11, 0, -30, -0.05)],
            1.86: [(12, -5, -27, 0.02), (0, 0, 0, 0.09), (-16, 8, 33, -0.04), (0, 0, 0, 0.05), (-9, 12, -40, -0.02)]}
    for z, things in rows:
        step = (yb - ya - 0.12) / len(things)
        for i, thing in enumerate(things):
            roll, pitch, yaw, shove = mess[z][i]
            y = ya + 0.06 + step * (i + 0.5) + shove
            mark = u.mark()
            thing((x, y, z))
            u.settle(mark, (x, y, z), z, roll, pitch, yaw, xs=(x0 + 0.022, xa + 0.025), ys=(ya + 0.042, yb - 0.042))
    return u.finish("prize_shelf")

# ---------------- bowling shoes in cubbies, toes out ----------------
def shoe(u, x, y, z, main, side, sole, lace):
    """Heel at x, 0.28 long toward +x, sitting on z."""
    stations = ((0.0, 0.040, 0.075), (0.07, 0.054, 0.098), (0.3, 0.054, 0.094), (0.5, 0.052, 0.072),
                (0.74, 0.059, 0.054), (0.92, 0.050, 0.042), (1.0, 0.024, 0.026))
    rings = []
    for t, w, top in stations:
        pts = [(math.cos(math.pi * i / 6), math.sin(math.pi * i / 6)) for i in range(7)]
        rings.append([u.bm.verts.new((x + 0.28 * t, y + w * c, z + 0.018 + top * (s ** 0.6 if s > 0 else 0.0))) for c, s in pts])
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        m = u.slot(main if k in (0, 1, 4, 5) else side)                             # two-tone: dark heel and toe
        for i in range(6):
            f = u.bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])); f.material_index = m; f.smooth = True
    for ring, flip, c in ((rings[0], False, main), (rings[-1], True, main)):
        u.bm.faces.new(list(reversed(ring)) if flip else ring).material_index = u.slot(c)
    outline = [(x + 0.28 * t - (0.006 if t == 0 else 0) + (0.006 if t == 1 else 0), w + 0.005) for t, w, top in stations]
    loop = [(px, y + w) for px, w in outline] + [(px, y - w) for px, w in reversed(outline)]
    low = [u.bm.verts.new((px, py, z)) for px, py in loop]; high = [u.bm.verts.new((px, py, z + 0.018)) for px, py in loop]
    n = len(loop); m = u.slot(sole)
    made = [u.bm.faces.new((low[i], high[i], high[(i + 1) % n], low[(i + 1) % n])) for i in range(n)]
    made += [u.bm.faces.new(low), u.bm.faces.new(list(reversed(high)))]
    for f in made: f.material_index = m
    for t, top in ((0.42, 0.082), (0.52, 0.070), (0.62, 0.062)):
        u.box((x + 0.28 * t - 0.006, y - 0.026, z + 0.018 + top - 0.004), (x + 0.28 * t + 0.006, y + 0.026, z + 0.018 + top + 0.005), lace)

def shoe_cubbies(x1, y1, x2, y2, h, columns=10, rows=7):
    x0, xa = (x1 - 584) * S, (x2 - 584) * S
    ya, yb = -(y2 - 307) * S, -(y1 - 307) * S
    u = Unit(); rnd = random.Random(9)
    skew = random.Random(31)                 # its own dice, so the layout above stays as it was
    lining = mat("counter_kick", (0.03, 0.016, 0.01))
    base, board = 0.18, 0.022
    u.box((x0, ya, 0), (x0 + 0.02, yb, h), lining)
    u.box((x0 + 0.02, ya + board, 0), (xa - 0.05, yb - board, base - board), lining)  # recessed plinth
    across = (yb - ya - board) / columns; up = (h - base - board) / rows
    for i in range(columns + 1):
        u.box((x0 + 0.02, ya + i * across, 0), (xa, ya + i * across + board, h), COUNTER_WOOD, 2)
    for j in range(rows + 1):
        z = base + j * up
        for i in range(columns):                                                    # between uprights: no overlaps
            a = ya + i * across + board
            u.box((x0 + 0.02, a, z - board if j == 0 else z), (xa, a + across - board, z if j == 0 else z + board), COUNTER_WOOD)
    sole, lace, cream = tone("sole", 52, 40, 32), tone("lace", 240, 236, 224), tone("shoecream", 226, 208, 170)
    pairs = [tone(n, *c) for n, c in (("shoered", (164, 38, 40)), ("shoeblue", (36, 58, 118)), ("shoegreen", (34, 98, 76)), ("shoebrown", (110, 62, 34)))]
    tag = tone("tag", 214, 166, 70)
    for j in range(rows):
        floor = base + j * up + (board if j else 0.0)
        for i in range(columns):
            a = ya + i * across + board; mid = a + (across - board) / 2
            u.box((xa, mid - 0.035, base + j * up - (board if j == 0 else 0) + 0.002),
                  (xa + 0.003, mid + 0.035, base + j * up - (board if j == 0 else 0) + 0.02), tag)   # size tag
            if rnd.random() < 0.12: continue                                        # a pair out on hire
            main = pairs[(i + j * 3 + (rnd.random() < 0.2)) % len(pairs)]
            how = rnd.random()
            single = how > 0.9
            for n, k in enumerate((-1, 1)):
                if single and n == 1: break
                x = xa - 0.31 - rnd.uniform(0.0, 0.06)
                y = mid + (rnd.uniform(-0.05, 0.05) if single else k * 0.09 + rnd.uniform(-0.012, 0.012))
                roll, yaw, tossed = 0.0, rnd.uniform(-13, 13), False
                if how < 0.16: yaw += 180                                           # shoved in toe first
                elif how < 0.30 and n == 1: roll = k * rnd.uniform(78, 96)          # tipped on its side
                elif how < 0.42 and n == 1:                                         # tossed across its partner
                    y = mid + rnd.uniform(-0.02, 0.02); yaw = 90 + rnd.uniform(-18, 18); tossed = True
                    roll = rnd.uniform(-9, 9)
                elif how < 0.60 and n == 0: yaw = rnd.uniform(-30, -16); y -= 0.005
                yaw += skew.choice((-1, 1)) * skew.uniform(1.5, 2.5)               # no two sit quite alike
                mark = u.mark()
                if n == 0: first = mark
                shoe(u, x, y, floor, main, cream, sole, lace)
                inside = (a + 0.003, a + across - board - 0.003)
                u.settle(mark, (x + 0.14, y, floor), floor, roll=roll, yaw=yaw, xs=(x0 + 0.022, xa + 0.018), ys=inside)
                if tossed: u.drape(first, mark, floor, inside)                              # leans on its partner and the shelf
    return u.finish("shoe_cubbies")
