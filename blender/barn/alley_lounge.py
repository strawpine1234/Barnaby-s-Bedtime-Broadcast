"""The floor behind the seating: a ball rack behind each bench, and diner tables with chairs between the racks and the
rooms. Run from inside alley_blockout.py after alley_seating.py (uses Gear, bowl_ball, BALLS, tone, wx, wy, SLOT, sc,
COUNTER_WOOD, BRASS, bpy, bmesh, math, Vector, random).
Racks, ball colours, chairs and table tops each share one mesh. The doorways, the gaps between the benches and the
ways the characters walk are left clear."""
FRAME_CHROME = tone("chrome", 176, 180, 188)
SEAT_RED, TOP_CREAM = tone("vinyl", 168, 30, 40), tone("diner_top", 232, 220, 190)
FOOT_BLACK = tone("cabblack", 24, 22, 26)

def shared(u, name):
    """Turns what has been built into a mesh that any number of objects can use."""
    u.bm.normal_update()
    me = bpy.data.meshes.new(name); u.bm.to_mesh(me); u.bm.free()
    for m in u.mats: me.materials.append(m)
    return me

def put(name, me, at, turn=0.0, tip=(0.0, 0.0)):
    o = bpy.data.objects.new("al_" + name, me); sc.collection.objects.link(o)
    o.location = at; o.rotation_euler = (tip[0], tip[1], turn)
    return o

# ---------------- ball racks: two tilted shelves of balls between shaped wooden ends ----------------
RACK_LONG, RACK_DEEP = 1.3, 0.4
SHELVES = (0.2, 0.56)                              # height of each shelf's rails

def rack_mesh():
    """Length along y; the open front faces -x."""
    u = Gear()
    half, deep = RACK_LONG / 2, RACK_DEEP / 2
    outline = [(-deep, 0.0), (deep, 0.0), (deep, 0.86), (0.02, 0.9), (-0.1, 0.82), (-deep, 0.42)]
    for y0, y1 in ((-half, -half + 0.05), (half - 0.05, half)):
        ends = [[u.bm.verts.new((x, y, z)) for x, z in outline] for y in (y0, y1)]
        n = len(outline)
        made = [u.bm.faces.new(ends[0]), u.bm.faces.new(list(reversed(ends[1])))]
        made += [u.bm.faces.new((ends[0][k], ends[1][k], ends[1][(k + 1) % n], ends[0][(k + 1) % n])) for k in range(n)]
        bmesh.ops.recalc_face_normals(u.bm, faces=made)
        for f in made: f.material_index = u.slot(COUNTER_WOOD)
    inner = half - 0.05
    for z in SHELVES:
        for x in (-0.08, 0.08):                                          # the two rails a row of balls rests on
            u.rod((x, -inner, z), (x, inner, z), 0.018, FRAME_CHROME, 10)
        u.rod((-0.15, -inner, z + 0.075), (-0.15, inner, z + 0.075), 0.012, BRASS, 8)    # lip that keeps them in
    u.box((deep - 0.025, -inner, 0.08), (deep - 0.005, inner, 0.82), tone("rack_back", 36, 52, 108))
    u.box((-deep + 0.03, -inner, 0.02), (deep - 0.03, inner, 0.08), COUNTER_WOOD)
    return shared(u, "ballrack")

def ball_mesh(k):
    u = Gear()
    bowl_ball(u, (0.0, 0.0, 0.0), BALLS[k], random.Random(90 + k))
    return shared(u, f"houseball{k}")

def racks():
    frame = rack_mesh()
    balls = [ball_mesh(k) for k in range(len(BALLS))]
    r = random.Random(21)
    for n in range(4):
        at = Vector((wx(894), wy(134 + (2 * n + 1) * SLOT), 0.0))
        put(f"ballrack{n}", frame, at)
        for tier, z in enumerate(SHELVES):
            places = list(range(5))
            for gone in r.sample(places, r.choice((0, 1, 1, 2))): places.remove(gone)       # some are out on the lanes
            for k in places:
                y = -0.47 + k * 0.235 + r.uniform(-0.008, 0.008)
                put(f"rackball{n}_{tier}_{k}", balls[r.randrange(len(balls))], at + Vector((0.0, y, z + 0.082)), r.uniform(-3.1, 3.1))

def sweep(u, path, half_thick, half_tall, m, sides=12):
    """One smooth bar of oval section along a level path, its ends rounded off."""
    path = [Vector(p) for p in path]
    last = len(path) - 1
    along = [(path[min(i + 1, last)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
    stations = [(path[0] - along[0] * half_thick * 0.8, along[0], 0.45), (path[0] - along[0] * half_thick * 0.45, along[0], 0.85)]
    stations += [(p, t, 1.0) for p, t in zip(path, along)]
    stations += [(path[-1] + along[-1] * half_thick * 0.45, along[-1], 0.85), (path[-1] + along[-1] * half_thick * 0.8, along[-1], 0.45)]
    rings = []
    for p, t, size in stations:
        out = Vector((-t.y, t.x, 0.0)).normalized()
        rings.append([u.bm.verts.new(p + out * (math.cos(math.tau * k / sides) * half_thick * size)
                                       + Vector((0, 0, math.sin(math.tau * k / sides) * half_tall * size))) for k in range(sides)])
    made = [u.bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])) for a, b in zip(rings, rings[1:]) for k in range(sides)]
    made += [u.bm.faces.new(list(reversed(rings[0]))), u.bm.faces.new(rings[-1])]
    bmesh.ops.recalc_face_normals(u.bm, faces=made)
    for f in made: f.material_index = u.slot(m); f.smooth = True

# ---------------- chairs: chrome legs, a round red seat and a padded back ----------------
def chair_mesh():
    """Faces +x: the back is at -x."""
    u = Gear()
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.rod((sx * 0.17, sy * 0.17, 0.0), (sx * 0.13, sy * 0.13, 0.45), 0.017, FRAME_CHROME, 8)
            u.turned((sx * 0.17, sy * 0.17, 0.0), [(0.024, 0.0), (0.02, 0.016)], FOOT_BLACK, 8)
    ring = [(0.152 * math.cos(math.tau * k / 16), 0.152 * math.sin(math.tau * k / 16), 0.17) for k in range(17)]
    u.run(ring, 0.01, FRAME_CHROME, 6)
    u.turned((0, 0, 0.44), [(0.19, 0.0), (0.2, 0.018)], FRAME_CHROME, 24)
    u.turned((0, 0, 0.458), [(0.197, 0.0), (0.2, 0.028), (0.17, 0.052), (0.08, 0.062)], SEAT_RED, 24)
    for sy in (-1, 1):
        u.run([(-0.14, sy * 0.13, 0.45), (-0.2, sy * 0.15, 0.66), (-0.215, sy * 0.15, 0.86)], 0.016, FRAME_CHROME, 8)
    arc = [(-0.215 - 0.035 * math.cos(math.radians(a)), 0.175 * math.sin(math.radians(a))) for a in range(-75, 76, 15)]
    sweep(u, [(x, y, 0.78) for x, y in arc], 0.032, 0.062, SEAT_RED)                       # curved padded back
    sweep(u, [(x, y, 0.862) for x, y in arc], 0.016, 0.016, FRAME_CHROME, 8)               # chrome rail along its top
    return shared(u, "dinerchair")

# ---------------- tables: round cream tops with a chrome edge on one pillar ----------------
def table_mesh():
    u = Gear()
    u.turned((0, 0, 0.0), [(0.27, 0.0), (0.26, 0.022), (0.07, 0.055)], FOOT_BLACK, 24)
    u.turned((0, 0, 0.05), [(0.045, 0.0), (0.045, 0.64)], FRAME_CHROME, 14)
    u.turned((0, 0, 0.66), [(0.09, 0.0), (0.14, 0.04)], FRAME_CHROME, 18)
    u.turned((0, 0, 0.7), [(0.42, 0.0), (0.432, 0.012), (0.432, 0.034), (0.42, 0.046)], FRAME_CHROME, 36)
    u.turned((0, 0, 0.746), [(0.405, 0.0), (0.4, 0.004)], TOP_CREAM, 36)
    u.turned((0, 0, 0.7495), [(0.355, 0.0), (0.352, 0.0012)], SEAT_RED, 36)                # a red ring inlaid
    u.turned((0, 0, 0.7505), [(0.34, 0.0), (0.338, 0.0012)], TOP_CREAM, 36)
    return shared(u, "dinertable")

TABLE_TOP = 0.752

def cup(u, x, y, knocked=False):
    mark = u.mark()
    u.turned((x, y, TABLE_TOP), [(0.028, 0.0), (0.04, 0.11), (0.043, 0.115)], tone("paper", 236, 230, 212), 12)
    u.turned((x, y, TABLE_TOP + 0.042), [(0.0352, 0.0), (0.0374, 0.028)], SEAT_RED, 12)
    if knocked:
        u.settle(mark, (x, y, TABLE_TOP + 0.055), TABLE_TOP, pitch=95, yaw=-40)
        soda = tone("soda", 96, 48, 22)
        for dx, dy, rad in ((0.08, -0.07, 0.05), (0.12, -0.1, 0.032), (0.15, -0.07, 0.018)):
            u.turned((x + dx, y + dy, TABLE_TOP), [(rad, 0.0), (rad * 0.86, 0.0025)], soda, 14, False)
    else:
        u.rod((x, y, TABLE_TOP + 0.08), (x + 0.03, y + 0.012, TABLE_TOP + 0.185), 0.0045, SEAT_RED, 6)

def condiments(u, x, y):
    u.box((x - 0.04, y - 0.025, TABLE_TOP), (x + 0.04, y + 0.025, TABLE_TOP + 0.085), FRAME_CHROME)     # napkins
    u.box((x - 0.03, y - 0.027, TABLE_TOP + 0.02), (x + 0.03, y + 0.027, TABLE_TOP + 0.1), tone("paper", 236, 230, 212))
    for dx, m, lid in ((0.075, tone("ketchup", 190, 30, 26), FOOT_BLACK), (0.12, tone("mustard", 236, 184, 30), FOOT_BLACK)):
        u.turned((x + dx, y, TABLE_TOP), [(0.022, 0.0), (0.024, 0.09), (0.01, 0.12), (0.008, 0.135)], m, 10)
        u.turned((x + dx, y, TABLE_TOP + 0.135), [(0.009, 0.0), (0.004, 0.018)], lid, 8)

def pizza(u, x, y, r):
    """What is left of one: slices still on the tray, with pepperoni."""
    crust, cheese, pepper = tone("crust", 196, 132, 62), tone("cheese", 238, 188, 70), tone("pepperoni", 166, 42, 30)
    u.turned((x, y, TABLE_TOP), [(0.165, 0.0), (0.175, 0.012)], FRAME_CHROME, 28)
    for k in (0, 1, 2, 4):                                                                 # three slices are gone, one left apart
        a0, a1 = math.tau * k / 8 + 0.03, math.tau * (k + 1) / 8 - 0.03
        push = 0.03 if k == 4 else 0.004
        mx, my = math.cos((a0 + a1) / 2) * push, math.sin((a0 + a1) / 2) * push
        for rad, z0, z1, m in ((0.15, 0.012, 0.022, crust), (0.133, 0.022, 0.027, cheese)):
            pts = [(0.0, 0.0)] + [(rad * math.cos(a0 + (a1 - a0) * j / 3), rad * math.sin(a0 + (a1 - a0) * j / 3)) for j in range(4)]
            low = [u.bm.verts.new((x + mx + px, y + my + py, TABLE_TOP + z0)) for px, py in pts]
            high = [u.bm.verts.new((x + mx + px, y + my + py, TABLE_TOP + z1)) for px, py in pts]
            faces = [u.bm.faces.new(high), u.bm.faces.new(list(reversed(low)))]
            faces += [u.bm.faces.new((low[i], low[(i + 1) % 5], high[(i + 1) % 5], high[i])) for i in range(5)]
            for f in faces: f.material_index = u.slot(m)
        for j in range(2):
            a, d = a0 + (a1 - a0) * (0.35 + 0.3 * j), 0.06 + 0.04 * j + r.uniform(-0.008, 0.008)
            u.turned((x + mx + d * math.cos(a), y + my + d * math.sin(a), TABLE_TOP + 0.027), [(0.017, 0.0), (0.015, 0.004)], pepper, 10)

def fries(u, x, y, r):
    mark = u.mark()
    u.turned((x, y, TABLE_TOP), [(0.06, 0.0), (0.095, 0.045), (0.1, 0.05)], SEAT_RED, 14)
    fry = tone("fry", 240, 196, 84)
    for k in range(26):
        a, d = r.uniform(0, math.tau), r.uniform(0, 0.065)
        c = Vector((x + d * math.cos(a), y + d * math.sin(a), TABLE_TOP + 0.052 + r.uniform(0, 0.025)))
        b = r.uniform(0, math.tau); arm = Vector((math.cos(b), math.sin(b), r.uniform(-0.3, 0.5))) * 0.035
        u.rod(c - arm, c + arm, 0.006, fry, 4)
    for k in range(5):                                                                     # strays
        c = Vector((x + r.uniform(0.11, 0.2), y + r.uniform(-0.1, 0.1), TABLE_TOP + 0.007))
        b = r.uniform(0, math.tau)
        u.rod(c, c + Vector((math.cos(b), math.sin(b), 0)) * 0.055, 0.006, fry, 4)

def litter(n):
    """What was left on table n, built around the table's own middle."""
    u = Gear(); r = random.Random(50 + n)
    if n == 0: pizza(u, -0.07, 0.04, r); cup(u, 0.2, -0.1); cup(u, 0.12, 0.22); condiments(u, -0.12, -0.24)
    elif n == 1: condiments(u, -0.05, 0.02); cup(u, -0.2, -0.12, True)
    elif n == 2: fries(u, 0.08, 0.1, r); cup(u, -0.18, 0.08); condiments(u, -0.08, -0.2)
    elif n == 3: condiments(u, -0.06, 0.0)
    else: fries(u, -0.14, -0.08, r); pizza(u, 0.1, 0.12, r); cup(u, -0.1, 0.22); cup(u, 0.2, -0.18)
    return shared(u, f"tablelitter{n}")

# table: (sketch x, y), chairs as (compass degrees round the table, distance m, twist degrees)
SETS = (((810, 97), ((0, 0.62, 5), (95, 0.66, -18), (180, 0.6, 0), (268, 0.74, 30))),
        ((893, 93), ((20, 0.6, -6), (140, 0.62, 8), (250, 0.72, -35))),
        ((832, 180), ((5, 0.6, 0), (92, 0.62, 14), (200, 0.7, -22), (275, 0.6, 4))),
        ((805, 305), ((60, 0.62, -4), (175, 0.6, 10), (300, 0.66, 18))),
        ((848, 370), ((350, 0.64, 24), (110, 0.6, -8), (215, 0.7, -40))))

def tables():
    top, chair = table_mesh(), chair_mesh()
    for n, ((px, py), chairs) in enumerate(SETS):
        at = Vector((wx(px), wy(py), 0.0))
        put(f"dinertable{n}", top, at)
        put(f"tablelitter{n}", litter(n), at)
        for k, (round_, far, twist) in enumerate(chairs):
            a = math.radians(round_)
            seat = at + Vector((math.cos(a), math.sin(a), 0.0)) * far
            if n == 3 and k == 2:                                                          # one knocked over, on its back
                put(f"chair{n}_{k}", chair, seat + Vector((0.0, 0.0, 0.283)), a + math.pi + 0.4, tip=(0.0, -math.pi / 2))
            else:
                put(f"chair{n}_{k}", chair, seat, a + math.pi + math.radians(twist))        # facing the table

def lounge():
    racks()
    tables()

lounge()
