"""Hank's tunnel hatches, shaped like the user's drawing: a domed lid with a loop handle, standing open on a round
hinge over a squared collar. Run from inside alley_blockout.py (uses Gear, shared, put, tone, METAL, P, bpy, bmesh,
math, Vector, BVHTree). Both hatches share three meshes. Built in the hatch's own space: u runs from the hinge toward
the lid's free end, v across, z up."""
H_PAINT = METAL
H_INSIDE = tone("hatch_inside", 112, 20, 24)
H_STEEL = tone("hatch_steel", 158, 161, 168)
H_DARK = tone("hatch_dark", 62, 64, 70)
H_RUBBER = tone("hatch_rubber", 20, 18, 18)
H_PIT = tone("hatch_pit", 5, 4, 4)
H_YELLOW = tone("hatch_yellow", 236, 186, 22)

def rounded(u0, u1, half, r, steps=5):
    """A rounded rectangle, anticlockwise seen from above: (point, outward direction) pairs."""
    r = max(0.005, min(r, (u1 - u0) / 2 - 0.001, half - 0.001))
    out = []
    for cu, cv, start in ((u1 - r, half - r, 0), (u0 + r, half - r, 90), (u0 + r, -half + r, 180), (u1 - r, -half + r, 270)):
        for k in range(steps + 1):
            a = math.radians(start + 90 * k / steps)
            n = (math.cos(a), math.sin(a))
            out.append(((cu + r * n[0], cv + r * n[1]), n))
    return out

def skin(g, rings, m, smooth=True):
    """Faces between successive rings of equal length."""
    made = [[g.bm.verts.new(p) for p in ring] for ring in rings]
    i = g.slot(m)
    for a, b in zip(made, made[1:]):
        for k in range(len(a)):
            f = g.bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k])); f.material_index = i; f.smooth = smooth
    return made

def cap(g, ring, m, down=False):
    f = g.bm.faces.new(list(reversed(ring)) if down else ring); f.material_index = g.slot(m)

def band(g, path, profile, m):
    """Sweeps a profile of (outward, up) steps round a rounded rectangle."""
    return skin(g, [[(p[0] + n[0] * o, p[1] + n[1] * o, z) for p, n in path] for o, z in profile], m)

def sharpen(g):
    """Smooth round the curves, crisp at the corners."""
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=0.0002)
    g.bm.normal_update()
    for e in g.bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(50): e.smooth = False

def bolt(g, at, r, m):
    g.turned(at, [(r, 0.0), (r * 0.9, r * 0.45), (r * 0.5, r * 0.7)], m, seg=8)

def stripes(g, path, near, far, z, step=0.085, slant=0.07):
    """Slanted warning bands round the rounded rectangle, from `near` to `far` out from its edge, yellow and black."""
    pts = [Vector((p[0], p[1], 0)) for p, n in path]; nor = [Vector((n[0], n[1], 0)) for p, n in path]
    lens = [(pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts))]; total = sum(lens)
    count = 2 * round(total / step / 2)                                  # even, so the colours meet
    def at(s, out):
        s %= total; i = 0
        while s > lens[i]: s -= lens[i]; i += 1
        t = s / lens[i] if lens[i] else 0.0; j = (i + 1) % len(pts)
        n = (nor[i] * (1 - t) + nor[j] * t).normalized()
        p = pts[i].lerp(pts[j], t) + n * out
        return (p.x, p.y, z)
    for k in range(count):
        s0, s1 = total * k / count, total * (k + 1) / count
        quad = [g.bm.verts.new(at(s0, near)), g.bm.verts.new(at(s0 + slant, far)),
                g.bm.verts.new(at(s1 + slant, far)), g.bm.verts.new(at(s1, near))]
        f = g.bm.faces.new(quad); f.material_index = g.slot(H_YELLOW if k % 2 else H_RUBBER); f.smooth = False
        if f.normal.z < 0: f.normal_flip()

# ---------------- the collar: floor plate, raised coaming, rubber seal and the ladder down ----------------
def hatch_collar():
    g = Gear()
    path = rounded(-0.46, 0.58, 0.40, 0.15)                     # the same outline as the lid's mouth
    # floor plate with a bevelled edge and a ring of bolts
    band(g, path, [(0.125, 0.0), (0.115, 0.012), (0.0, 0.012)], H_DARK)
    stripes(g, path, 0.028, 0.1, 0.0125)                      # yellow and black warning bands round the collar
    for k in range(0, len(path), 3):
        (pu, pv), (nu, nv) = path[k]
        bolt(g, (pu + nu * 0.1125, pv + nv * 0.1125, 0.012), 0.011, H_STEEL)
    # coaming: a flared foot, upright wall, rolled lip, then down the inside
    band(g, path, [(0.022, 0.012), (0.004, 0.04), (0.0, 0.062), (0.0, 0.24), (0.018, 0.252), (0.022, 0.276), (0.012, 0.294),
                   (-0.012, 0.3), (-0.052, 0.3), (-0.07, 0.29), (-0.076, 0.272)], H_PAINT)
    band(g, path, [(-0.076, 0.272), (-0.076, 0.014)], H_INSIDE)
    band(g, path, [(-0.016, 0.299), (-0.022, 0.313), (-0.042, 0.313), (-0.048, 0.299)], H_RUBBER)     # seal
    band(g, path, [(0.001, 0.145), (0.009, 0.15), (0.009, 0.17), (0.001, 0.175)], H_PAINT)            # stiffening rib
    # the drop: black, with the top of a ladder against the far end
    floor = [g.bm.verts.new((p[0] - n[0] * 0.075, p[1] - n[1] * 0.075, 0.014)) for p, n in path]
    cap(g, floor, H_PIT)
    for v in (-0.13, 0.13):
        g.run([(0.485, v, 0.015), (0.485, v, 0.325), (0.51, v, 0.34)], 0.016, H_STEEL, seg=8)
    for z in (0.06, 0.15, 0.24):
        g.rod((0.485, -0.13, z), (0.485, 0.13, z), 0.012, H_STEEL, seg=8)
    sharpen(g)
    return shared(g, "hatch_collar")

# ---------------- the lid: a hollow dome with a rim, straps, rivets and the loop handle ----------------
#            height, u from, u to, half width, corner radius
DOME = [(0.000, 0.000, 1.040, 0.400, 0.15), (0.100, 0.004, 1.036, 0.400, 0.16), (0.200, 0.022, 1.012, 0.390, 0.19),
        (0.300, 0.085, 0.968, 0.362, 0.22), (0.385, 0.185, 0.895, 0.320, 0.22), (0.448, 0.300, 0.800, 0.255, 0.20),
        (0.484, 0.420, 0.700, 0.165, 0.13)]
CROWN = (0.55, 0.0, 0.5)

def hatch_lid():
    """Built round the hinge pin: its mouth is 0.12 m in front of the pin and 0.043 m above it."""
    g = Gear()
    def ring(z, u0, u1, half, r): return [(p[0], p[1], z) for p, n in rounded(u0, u1, half, r)]
    outer = skin(g, [ring(*level) for level in DOME], H_PAINT)
    top = g.bm.verts.new(CROWN)
    for k in range(len(outer[-1])):
        f = g.bm.faces.new((outer[-1][k], outer[-1][(k + 1) % len(outer[-1])], top))
        f.material_index = g.slot(H_PAINT); f.smooth = True
    # the underside, a wall's thickness in
    T = 0.035
    inner = skin(g, [ring(max(0.0, z - (T if z > 0 else 0.0)), u0 + T, u1 - T, half - T, max(0.03, r - T))
                     for z, u0, u1, half, r in reversed(DOME)], H_INSIDE)
    middle = g.bm.verts.new((CROWN[0], 0.0, CROWN[2] - T - 0.005))
    for k in range(len(inner[0])):
        f = g.bm.faces.new((inner[0][(k + 1) % len(inner[0])], inner[0][k], middle))
        f.material_index = g.slot(H_INSIDE); f.smooth = True
    skin(g, [ring(0.0, 0.035, 1.005, 0.365, 0.12), ring(0.0, 0.0, 1.04, 0.4, 0.15)], H_PAINT, smooth=False)   # the mouth

    # where the dome's surface is, for laying things on it
    g.bm.verts.index_update()
    shell = BVHTree.FromPolygons([v.co.copy() for v in g.bm.verts], [[v.index for v in f.verts] for f in g.bm.faces])
    def on(u, v): return shell.ray_cast(Vector((u, v, 1.0)), Vector((0, 0, -1)))[0]
    def under(u, v): return shell.ray_cast(Vector((u, v, 0.02)), Vector((0, 0, 1)))[0]

    path = rounded(0.0, 1.04, 0.4, 0.15)
    band(g, path, [(-0.002, -0.006), (0.02, 0.002), (0.022, 0.034), (0.012, 0.046), (-0.002, 0.05)], H_PAINT)   # rim
    band(g, path, [(-0.034, 0.002), (-0.028, -0.016), (-0.01, -0.016), (-0.004, 0.002)], H_RUBBER)             # seal
    for k in range(0, len(path), 2):                                    # rivets round the rim
        (pu, pv), (nu, nv) = path[k]
        g.ball((pu + nu * 0.021, pv + nv * 0.021, 0.019), 0.013, 0.013, 0.013, H_STEEL, fine=1)
    for u, v in ((0.24, 0.421), (0.42, 0.421), (0.62, 0.421), (0.8, 0.421), (1.061, 0.12), (1.061, -0.12)):
        for s in ((1, -1) if v > 0.3 else (1,)):
            g.ball((u, v * s, 0.019), 0.013, 0.013, 0.013, H_STEEL, fine=1)

    for v in (-0.2, 0.2):                                               # two raised straps over the dome
        spots = [on(0.03 + 0.98 * k / 16, v) for k in range(17)]
        line = [p + Vector((0, 0, 0.004)) for p in spots if p is not None]
        line = ([Vector((-0.002, v, 0.045)), Vector((0.002, v, 0.11))] + line +
                [Vector((1.038, v, 0.11)), Vector((1.042, v, 0.045))])                # right down to the rim
        g.run(line, 0.017, H_PAINT, seg=8)
        for p in line[1:-1]: g.ball(p, 0.017, 0.017, 0.017, H_PAINT, fine=1)
        for p in line[2::4]: g.ball(p + Vector((0, 0, 0.016)), 0.011, 0.011, 0.008, H_STEEL, fine=1)
    for u in (0.34, 0.72):                                              # braces inside, seen when it stands open
        line = [under(u, -0.3 + 0.6 * k / 8) for k in range(9)]
        g.run([p - Vector((0, 0, 0.008)) for p in line if p is not None], 0.018, H_DARK, seg=6)

    # the loop handle near the free end, as drawn
    a, b = on(0.78, 0.0), on(0.93, 0.0)
    lean = Vector((a.z - b.z, 0.0, b.x - a.x)).normalized()             # square to the dome there
    along = (b - a).normalized()
    loop = [a - lean * 0.01, a + lean * 0.085, a + lean * 0.115 + along * 0.03,
            b + lean * 0.115 - along * 0.03, b + lean * 0.085, b - lean * 0.01]
    g.run(loop, 0.022, H_DARK, seg=10)
    for p in loop[1:-1]: g.ball(p, 0.022, 0.022, 0.022, H_DARK, fine=2)
    g.rod(a + lean * 0.115 + along * 0.04, b + lean * 0.115 - along * 0.04, 0.029, H_RUBBER, seg=10)   # grip
    for p in (a, b): g.rod(p - lean * 0.012, p + lean * 0.012, 0.04, H_STEEL, seg=12)                  # its feet
    sharpen(g)
    for v in g.bm.verts: v.co += FOOT_REL                               # from the mouth's corner to the hinge pin
    for v in (-0.148, 0.148):                                           # knuckles that turn with the lid, and their leaves
        g.rod((0.0, v - 0.075, 0.0), (0.0, v + 0.075, 0.0), 0.08, H_DARK, seg=16)
        a, b = FOOT_REL + Vector((-0.018, v, 0.012)), FOOT_REL + Vector((-0.012, v, 0.14))   # on the outside, clear of the inner wall
        g.run([Vector((0.01, v, 0.055)), a, b], 0.024, H_DARK, seg=8)
        g.ball(a, 0.024, 0.024, 0.024, H_DARK, fine=1); g.ball(b, 0.022, 0.045, 0.026, H_DARK, fine=2)
    return shared(g, "hatch_lid")

# ---------------- the hinge: posts bolted to the floor, knuckles on a pin, straps onto the lid ----------------
OPEN = math.radians(17)
PIN = Vector((-0.58, 0.0, 0.289))                                       # the hinge pin, behind the collar and a little below its top
FOOT_REL = Vector((0.12, 0.0, 0.043))                                    # the lid's mouth corner, from the pin, when it is shut

def hatch_hinge():
    g = Gear()
    u, z = PIN.x, PIN.z
    def barrel(v0, v1, r, m, seg=16): g.rod((u, v0, z), (u, v1, z), r, m, seg=seg)
    barrel(-0.37, 0.37, 0.03, H_STEEL, 10)                              # pin
    for v in (-0.385, 0.385): barrel(v - 0.015, v + 0.015, 0.05, H_DARK, 8)    # nuts
    for v0, v1 in ((-0.35, -0.23), (-0.065, 0.065), (0.23, 0.35)):      # knuckles fixed to the posts
        barrel(v0, v1, 0.085, H_STEEL)
    for v in (-0.29, 0.0, 0.29):                                        # posts, feet and ties to the collar
        g.rod((u, v, 0.012), (u, v, z - 0.05), 0.032, H_PAINT, seg=10)
        g.rod((u, v, 0.012), (u, v, 0.03), 0.06, H_DARK, seg=12)
        for du in (-0.04, 0.04): bolt(g, (u + du, v, 0.03), 0.012, H_STEEL)
        g.rod((u, v, 0.12), (-0.485, v, 0.12), 0.02, H_PAINT, seg=8)
        g.rod((u, v, 0.22), (-0.487, v, 0.15), 0.013, H_PAINT, seg=6)
    g.rod((u, -0.29, 0.07), (u, 0.29, 0.07), 0.016, H_DARK, seg=8)
    sharpen(g)
    return shared(g, "hatch_hinge")

HATCH_PARTS = {"collar": hatch_collar(), "lid": hatch_lid(), "hinge": hatch_hinge()}

def hatch(name, px, py, toward):
    """The lid's free end points at `toward`."""
    c = P(px, py); d = P(*toward) - c; turn = math.atan2(d.y, d.x)
    def at(u, v, z): return (c.x + u * math.cos(turn) - v * math.sin(turn), c.y + u * math.sin(turn) + v * math.cos(turn), z)
    put(name + "_collar", HATCH_PARTS["collar"], at(0, 0, 0), turn)
    put(name + "_hinge", HATCH_PARTS["hinge"], at(0, 0, 0), turn)
    lid = put(name + "_lid", HATCH_PARTS["lid"], at(*PIN), turn)         # its origin is the pin, so turning it opens or shuts it
    lid.rotation_euler = (0.0, -OPEN, turn)
