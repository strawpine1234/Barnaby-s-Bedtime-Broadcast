"""The pin and ball storage room (sketch x 666-875, y 464-550; its one door is in the east wall). North wall: four steel
shelving bays of pin cartons, a pin tray, ball boxes, bowling bags, parts bins and cleaning stock, then a restoration
bench with a vice and a pegboard of outlined tools. South wall: three tiered racks of house balls. A pallet of pin cases,
a hand truck and a lane-oil drum by the west wall, a ball cart down the middle, a mop bucket and an extinguisher by the
door. Hank's spot H1 (sketch 848, 532) and the way to the door are left empty.
Self-contained: it needs only bpy, so it runs from alley_blockout.py or on its own in an open ALLEY scene (running it
again replaces its own objects). Each prop is one object, since the walkthrough gives every object one convex shape."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

_S = 0.035
def _w(px, py): return Vector(((px - 584) * _S, -(py - 307) * _S, 0.0))
_sc = globals().get("sc") or bpy.context.window.scene
NORTH, SOUTH = _w(0, 464).y - 0.08, _w(0, 550).y + 0.08         # the wall faces, in metres
WEST, EAST = _w(666, 0).x + 0.08, _w(875, 0).x - 0.08

import re
for _o in list(bpy.data.objects):
    if _o.name.startswith("al_st_") or re.match(r"al_rack[0-2](\.\d+)?$|al_rackball[0-2][0-2](\.\d+)?$", _o.name):
        bpy.data.objects.remove(_o, do_unlink=True)
for _me in list(bpy.data.meshes):
    if _me.name.startswith("st_") and not _me.users: bpy.data.meshes.remove(_me)

def st(name, r, g, b):
    m = bpy.data.materials.get("al_st_" + name) or bpy.data.materials.new("al_st_" + name)
    m.diffuse_color = (*[(c / 255) ** 2.2 for c in (r, g, b)], 1.0)
    if not m.node_tree: m.use_nodes = True
    return m

POST, DECK = st("post", 70, 86, 104), st("deck", 128, 134, 140)
KRAFT, KRAFT2, TAPE = st("kraft", 178, 140, 88), st("kraft_dark", 150, 114, 68), st("tape", 212, 186, 128)
LBL_R, LBL_B, LBL_W = st("label_red", 176, 38, 34), st("label_blue", 40, 72, 132), st("label_white", 228, 224, 210)
PIN_W, PIN_R = st("pin_white", 234, 230, 216), st("pin_red", 178, 30, 36)
BIN_B, YEL, RED = st("bin_blue", 44, 90, 158), st("yellow", 222, 182, 40), st("red", 176, 28, 26)
BLACK, CHROME, GREY, LGREY = st("black", 26, 26, 28), st("chrome", 192, 196, 204), st("grey", 112, 116, 122), st("lgrey", 170, 174, 178)
WOODL, WOODD, BENCH = st("wood_light", 180, 138, 86), st("wood_dark", 128, 92, 54), st("bench_top", 150, 106, 64)
DRUM, DRUMB, CREAM = st("drum", 34, 62, 124), st("drum_band", 24, 44, 90), st("cream", 214, 208, 190)
PEG, PAPER, GREEN = st("pegboard", 168, 136, 96), st("paper", 232, 228, 214), st("green", 60, 120, 80)
BALLS = [st("ball_" + n, *c) for n, c in (("red", (176, 28, 40)), ("blue", (32, 66, 176)), ("black", (30, 28, 34)),
                                          ("green", (26, 130, 90)), ("purple", (112, 44, 150)), ("orange", (226, 110, 30)),
                                          ("teal", (30, 150, 160)), ("pink", (214, 90, 140)))]

INK = st("ink", 40, 44, 66)
BRASS = st("brass", 196, 150, 60)
BAGS = [(st("bag_navy", 30, 44, 92), st("bag_trim_red", 196, 44, 44)), (st("bag_black", 40, 40, 46), st("bag_trim_teal", 30, 150, 160)),
        (st("bag_maroon", 116, 30, 48), st("bag_trim_gold", 226, 182, 62)), (st("bag_green", 30, 104, 70), st("bag_trim_cream", 232, 226, 204)),
        (st("bag_purple", 92, 42, 132), st("bag_trim_pink", 222, 112, 162)), (st("bag_orange", 218, 100, 30), st("bag_trim_black", 34, 34, 38))]

class SU:
    """Boards, balls, rods and turned shapes collected into one mesh, built on the floor around its own origin."""
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def slot(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s, lo, hi, m):
        made = bmesh.ops.create_cube(s.bm, size=1.0)["verts"]
        for v in made: v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
        i = s.slot(m)
        for f in {f for v in made for f in v.link_faces}: f.material_index = i
    def ball(s, c, rx, ry, rz, m, fine=2):
        made = bmesh.ops.create_icosphere(s.bm, subdivisions=fine, radius=1.0)["verts"]
        for v in made: v.co = Vector((c[0] + v.co.x * rx, c[1] + v.co.y * ry, c[2] + v.co.z * rz))
        i = s.slot(m)
        for f in {f for v in made for f in v.link_faces}: f.material_index = i; f.smooth = True
    def turned(s, c, profile, m, seg=12):
        rings = [[s.bm.verts.new((c[0] + r * math.cos(math.tau * k / seg), c[1] + r * math.sin(math.tau * k / seg), c[2] + z))
                  for k in range(seg)] for r, z in profile]
        made = [s.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for a, b in zip(rings, rings[1:]) for k in range(seg)]
        made += [s.bm.faces.new(list(reversed(rings[0]))), s.bm.faces.new(rings[-1])]
        i = s.slot(m)
        for f in made: f.material_index = i; f.smooth = len(f.verts) == 4
    def rod(s, a, b, r, m, seg=8):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        side = d.orthogonal().normalized(); other = d.cross(side)
        rings = [[s.bm.verts.new(p + side * (r * math.cos(math.tau * k / seg)) + other * (r * math.sin(math.tau * k / seg)))
                  for k in range(seg)] for p in (a, b)]
        made = [s.bm.faces.new((rings[0][k], rings[0][(k + 1) % seg], rings[1][(k + 1) % seg], rings[1][k])) for k in range(seg)]
        ends = [s.bm.faces.new(list(reversed(rings[0]))), s.bm.faces.new(rings[1])]
        i = s.slot(m)
        for f in made: f.material_index = i; f.smooth = True
        for f in ends: f.material_index = i
    def run(s, pts, r, m, seg=6):
        for a, b in zip(pts, pts[1:]): s.rod(a, b, r, m, seg)
    def sphere(s, c, rx, ry, rz, m, seg=22, rings=13):
        """A smooth UV sphere (squashable), poles up. Built by hand: bmesh's own sphere merges doubles and frees vertices,
        which would break mark()/spin(), whose ranges assume vertices are only ever added at the end."""
        top = s.bm.verts.new((c[0], c[1], c[2] + rz)); bot = s.bm.verts.new((c[0], c[1], c[2] - rz))
        ring = []
        for r in range(1, rings):
            th = math.pi * r / rings
            ring.append([s.bm.verts.new((c[0] + rx * math.sin(th) * math.cos(math.tau * k / seg), c[1] + ry * math.sin(th) * math.sin(math.tau * k / seg),
                                         c[2] + rz * math.cos(th))) for k in range(seg)])
        made = [s.bm.faces.new((top, ring[0][(k + 1) % seg], ring[0][k])) for k in range(seg)]
        for a_, b_ in zip(ring, ring[1:]):
            made += [s.bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k])) for k in range(seg)]
        made += [s.bm.faces.new((bot, ring[-1][k], ring[-1][(k + 1) % seg])) for k in range(seg)]
        i = s.slot(m)
        for f in made: f.material_index = i; f.smooth = True
    def rbox(s, lo, hi, r, m, cuts=3):
        """A box with rounded edges and corners (radius r): a subdivided cube pushed out from its inner box."""
        r = min(r, (hi[0] - lo[0]) / 2 - 1e-4, (hi[1] - lo[1]) / 2 - 1e-4, (hi[2] - lo[2]) / 2 - 1e-4)
        n0 = len(s.bm.verts)
        made = bmesh.ops.create_cube(s.bm, size=1.0)
        bmesh.ops.subdivide_edges(s.bm, edges=list({e for v in made["verts"] for e in v.link_edges}), cuts=cuts, use_grid_fill=True)
        s.bm.verts.ensure_lookup_table()
        i = s.slot(m)
        for v in s.bm.verts[n0:]:
            p = Vector([lo[k] + (v.co[k] + 0.5) * (hi[k] - lo[k]) for k in range(3)])
            inner = Vector([min(max(p[k], lo[k] + r), hi[k] - r) for k in range(3)])
            d = p - inner
            v.co = inner + d.normalized() * r if d.length > 1e-9 else p
            for f in v.link_faces: f.material_index = i; f.smooth = True
    def prism(s, pts, x0, x1, m):
        """A side profile (y, z points) extruded along x from x0 to x1: a wall with a shaped top."""
        a = [s.bm.verts.new((x0, y, z)) for y, z in pts]; b = [s.bm.verts.new((x1, y, z)) for y, z in pts]
        n = len(pts)
        made = [s.bm.faces.new(a[::-1]), s.bm.faces.new(b)] + [s.bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for k in range(n)]
        bmesh.ops.recalc_face_normals(s.bm, faces=made)
        i = s.slot(m)
        for f in made: f.material_index = i
    def mark(s): return len(s.bm.verts)
    def spin(s, since, about, yaw):
        s.bm.verts.ensure_lookup_table(); R = Matrix.Rotation(yaw, 3, "Z"); c = Vector((about[0], about[1], 0.0))
        for v in s.bm.verts[since:]: v.co = R @ (v.co - c) + c
    def xform(s, M, since=0):
        s.bm.verts.ensure_lookup_table()
        for v in s.bm.verts[since:]: v.co = M @ v.co
    def finish(s, name, at, yaw=0.0, z=0.0):
        s.bm.normal_update()
        me = bpy.data.meshes.new("st_" + name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        o = bpy.data.objects.new("al_st_" + name, me); _sc.collection.objects.link(o)
        o.location = (at[0], at[1], z); o.rotation_euler.z = yaw
        return o

# Local space for wall props: origin on the floor at the wall face, +y out into the room. Yaw puts that out-direction where
# it belongs: south of the north wall, north of the south wall, east of the west wall, west of the east wall.
YAW_N, YAW_S, YAW_W, YAW_E = math.pi, 0.0, -math.pi / 2, math.pi / 2

# ---------------- small things ----------------
PINP = [(0.033, 0.0), (0.046, 0.025), (0.06, 0.075), (0.062, 0.11), (0.055, 0.155), (0.038, 0.205), (0.027, 0.238),
        (0.025, 0.255), (0.0255, 0.267), (0.027, 0.28), (0.031, 0.3), (0.0345, 0.33), (0.031, 0.358), (0.019, 0.375), (0.006, 0.381)]
def pin(u, c):
    u.turned(c, PINP, PIN_W, 12)
    for lo, hi in ((6, 7), (8, 9)): u.turned(c, [(PINP[lo][0] + 0.0015, PINP[lo][1]), (PINP[hi][0] + 0.0015, PINP[hi][1])], PIN_R, 12)

R_BALL = 0.109
def bowl(u, c, m, rng, front=(0.0, 1.0, 0.35)):
    """A ball with its thumb and finger holes turned toward `front`."""
    u.sphere(c, R_BALL, R_BALL, R_BALL, m, 16, 10)
    n = (Vector(front) + Vector((rng.uniform(-0.3, 0.3), 0.0, rng.uniform(-0.1, 0.3)))).normalized()
    a = n.orthogonal().normalized(); b = n.cross(a)
    for du, dv in ((0.0, 0.03), (-0.022, -0.016), (0.022, -0.016)):
        d = (n * R_BALL + a * du + b * dv).normalized()
        u.sphere(Vector(c) + d * (R_BALL - 0.004), 0.0125, 0.0125, 0.0125, BLACK, 8, 4)

def carton(u, x, y, z, w, d, h, yaw, body=KRAFT, label=LBL_R):
    """A taped cardboard case whose printed label faces +y."""
    since = u.mark()
    u.box((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), body)
    u.box((x - 0.025, y - d / 2, z + h), (x + 0.025, y + d / 2, z + h + 0.005), TAPE)             # the top seam
    u.box((x - w / 2, y + d / 2 - 0.001, z + h * 0.45), (x + w / 2, y + d / 2 + 0.005, z + h * 0.55), TAPE)
    if label: u.box((x - w * 0.28, y + d / 2, z + h * 0.18), (x + w * 0.28, y + d / 2 + 0.006, z + h * 0.42), LBL_W)   # thick enough for the depth buffer
    if label: u.box((x - w * 0.28, y + d / 2 + 0.003, z + h * 0.34), (x + w * 0.28, y + d / 2 + 0.012, z + h * 0.4), label)
    u.spin(since, (x, y), yaw)

def jug(u, x, y, z, color=BIN_B):
    """A lane-conditioner jug: shouldered body, cap and a moulded handle."""
    u.turned((x, y, z), [(0.0, 0.0), (0.085, 0.0), (0.095, 0.02), (0.095, 0.17), (0.075, 0.23), (0.032, 0.26), (0.032, 0.285)], color, 12)
    u.turned((x, y, z), [(0.036, 0.285), (0.036, 0.31), (0.0, 0.31)], LBL_R, 10)
    u.turned((x, y, z), [(0.0965, 0.07), (0.0965, 0.15)], LBL_W, 12)
    u.run([(x + 0.06, y, z + 0.2), (x + 0.1, y, z + 0.25), (x + 0.1, y, z + 0.29), (x + 0.04, y, z + 0.3)], 0.009, color, 5)
    u.turned((x, y, z), [(0.037, 0.262), (0.037, 0.272)], CHROME, 10)                                   # the tamper ring
    u.box((x - 0.04, y + 0.0985, z + 0.115), (x + 0.04, y + 0.1015, z + 0.13), INK)                     # printed label text
    u.box((x - 0.03, y + 0.0985, z + 0.092), (x + 0.03, y + 0.1015, z + 0.1), INK)

def tin(u, x, y, z, r, h, color):
    u.turned((x, y, z), [(0.0, 0.0), (r, 0.0), (r * 1.04, 0.006), (r, 0.012), (r, h - 0.012), (r * 1.04, h - 0.006), (r * 0.9, h), (0.0, h)], GREY, 12)
    u.turned((x, y, z), [(r * 1.012, h * 0.2), (r * 1.012, h * 0.8)], color, 12)

# ---------------- steel shelving bays ----------------
LV = (0.10, 0.52, 0.94, 1.36, 1.84)         # deck tops
def bay_frame(u, w, d, h=2.3):
    for sx in (-1, 1):
        for sy in (0, 1):
            x, y = sx * (w / 2 - 0.025), 0.025 + sy * (d - 0.05)
            u.box((x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, h), POST)
    for z in LV:
        u.box((-w / 2, 0.0, z - 0.025), (w / 2, d, z), DECK)
        u.box((-w / 2, d - 0.014, z), (w / 2, d, z + 0.035), POST)                                  # front lip
    u.rod((-w / 2 + 0.04, 0.012, 0.14), (w / 2 - 0.04, 0.012, 1.8), 0.006, POST, 6)                # back bracing
    u.rod((w / 2 - 0.04, 0.012, 0.14), (-w / 2 + 0.04, 0.012, 1.8), 0.006, POST, 6)
    u.box((-w / 2 - 0.004, 0.0, 0.0), (-w / 2, d, 0.05), POST); u.box((w / 2, 0.0, 0.0), (w / 2 + 0.004, d, 0.05), POST)   # feet

def row_cartons(u, w, d, z, rng, hmax=0.36, stack=0.0):
    x = -w / 2 + 0.07
    while x < w / 2 - 0.25:
        cw = min(rng.uniform(0.28, 0.5), w / 2 - 0.07 - x)
        if cw < 0.22: break
        cd = rng.uniform(0.3, d - 0.07); h = rng.uniform(0.2, hmax)
        body, lab = rng.choice(((KRAFT, LBL_R), (KRAFT, LBL_B), (KRAFT2, LBL_R)))
        carton(u, x + cw / 2, 0.03 + cd / 2, z, cw, cd, h, rng.uniform(-0.04, 0.04), body, lab)
        if stack and h + 0.2 < stack:
            carton(u, x + cw / 2, 0.03 + cd / 2, z + h + 0.005, cw * 0.92, cd * 0.92, rng.uniform(0.16, stack - h - 0.02), rng.uniform(-0.05, 0.05), KRAFT2, LBL_B)
        x += cw + rng.uniform(0.012, 0.05)

def bag(u, x, y, z, pal, rng, kind="single"):
    """A bowling bag standing on its rubber base: rounded two-tone shell, piping, zipped top with a pull, a front pocket
    with its own zip and a logo patch, a padded carry handle and a luggage tag. Faces +y."""
    body, trim = pal
    W, D, H = (0.36, 0.25, 0.31) if kind == "single" else (0.37, 0.25, 0.37)
    u.rbox((x - W / 2 + 0.014, y - D / 2 + 0.012, z), (x + W / 2 - 0.014, y + D / 2 - 0.012, z + 0.03), 0.01, BLACK, 1)            # rubber base
    u.rbox((x - W / 2, y - D / 2, z + 0.022), (x + W / 2, y + D / 2, z + H), 0.075, body, 3)                                       # the shell
    u.rbox((x - W / 2 - 0.006, y - D / 2 - 0.006, z + 0.1), (x + W / 2 + 0.006, y + D / 2 + 0.006, z + 0.125), 0.075, trim, 3)     # piping round the middle
    top = z + H
    u.box((x - W / 2 + 0.09, y - 0.017, top - 0.002), (x + W / 2 - 0.09, y + 0.017, top + 0.008), trim)                           # the zip tape
    u.rod((x - W / 2 + 0.09, y, top + 0.009), (x + W / 2 - 0.09, y, top + 0.009), 0.0045, CHROME, 5)
    u.box((x + 0.05, y - 0.016, top + 0.006), (x + 0.085, y + 0.016, top + 0.02), CHROME)                                         # the slider and its pull
    u.run([(x + 0.085, y, top + 0.014), (x + 0.115, y, top + 0.012), (x + 0.12, y, top + 0.004)], 0.004, CHROME, 4)
    # the front pocket, with a zip and a logo patch
    pz = z + 0.07
    u.rbox((x - W / 2 + 0.05, y + D / 2 - 0.012, pz), (x + W / 2 - 0.05, y + D / 2 + 0.03, pz + 0.14), 0.02, trim, 2)
    u.rod((x - W / 2 + 0.07, y + D / 2 + 0.031, pz + 0.12), (x + W / 2 - 0.07, y + D / 2 + 0.031, pz + 0.12), 0.0045, CHROME, 5)
    u.box((x - 0.02, y + D / 2 + 0.028, pz + 0.114), (x - 0.005, y + D / 2 + 0.04, pz + 0.128), CHROME)
    u.box((x - 0.06, y + D / 2 + 0.026, pz + 0.025), (x + 0.06, y + D / 2 + 0.034, pz + 0.09), LBL_W)
    u.box((x - 0.045, y + D / 2 + 0.032, pz + 0.04), (x + 0.045, y + D / 2 + 0.04, pz + 0.05), body)
    u.box((x - 0.03, y + D / 2 + 0.032, pz + 0.06), (x + 0.03, y + D / 2 + 0.04, pz + 0.07), body)
    # an end pocket, and the studs where the handle is riveted on
    u.rbox((x - W / 2 - 0.02, y - 0.07, z + 0.075), (x - W / 2 + 0.01, y + 0.07, z + 0.2), 0.012, trim, 2)
    for sx in (-1, 1):
        u.box((x + sx * 0.075 - 0.028, y - 0.03, top - 0.004), (x + sx * 0.075 + 0.028, y + 0.03, top + 0.007), BLACK)
        u.ball((x + sx * 0.075, y, top + 0.008), 0.009, 0.009, 0.004, CHROME, 1)
    # the carry handle: a webbing loop with a padded grip
    u.run([(x - 0.075, y, top + 0.004), (x - 0.075, y, top + 0.055), (x - 0.04, y, top + 0.085), (x + 0.04, y, top + 0.085),
           (x + 0.075, y, top + 0.055), (x + 0.075, y, top + 0.004)], 0.0095, BLACK, 6)
    u.rod((x - 0.045, y, top + 0.085), (x + 0.045, y, top + 0.085), 0.017, trim, 8)
    # a luggage tag hanging from the handle
    u.rbox((x + 0.07, y + 0.012, top + 0.002), (x + 0.1, y + 0.016, top + 0.065), 0.003, LBL_W, 1)
    if kind != "single":                                                                                                         # the taller shoe-and-ball bag has a second zip across the front
        u.rod((x - W / 2 + 0.05, y + D / 2 + 0.003, z + 0.29), (x + W / 2 - 0.05, y + D / 2 + 0.003, z + 0.29), 0.0045, CHROME, 5)

def parts_bin(u, x, y0, z, w, d, h, color, rng, kind):
    """An open stacking parts bin: a scooped front, lipped rim, a label holder and a heap of small parts. Front faces +y."""
    t = 0.012; y1 = y0 + d
    u.box((x - w / 2, y0, z), (x + w / 2, y1, z + t), color)                                                                      # floor
    u.box((x - w / 2, y0, z), (x + w / 2, y0 + t, z + h), color)                                                                  # tall back
    u.box((x - w / 2, y1 - t, z), (x + w / 2, y1, z + h * 0.42), color)                                                           # low front
    prof = [(y0, z), (y1, z), (y1, z + h * 0.42), (y1 - d * 0.38, z + h), (y0, z + h)]
    for sx in (-1, 1): u.prism(prof, x + sx * (w / 2 - t), x + sx * (w / 2 - t) + sx * t, color)
    u.rod((x - w / 2 + 0.006, y1 - d * 0.38, z + h), (x - w / 2 + 0.006, y0 + 0.006, z + h), 0.006, color, 5)                     # rolled rim
    u.rod((x + w / 2 - 0.006, y1 - d * 0.38, z + h), (x + w / 2 - 0.006, y0 + 0.006, z + h), 0.006, color, 5)
    u.rod((x - w / 2, y0 + 0.006, z + h), (x + w / 2, y0 + 0.006, z + h), 0.007, color, 5)
    u.rod((x - w / 2 + 0.006, y1, z + h * 0.42), (x + w / 2 - 0.006, y1, z + h * 0.42), 0.007, color, 5)
    # label holder with a card and a few printed lines
    u.box((x - 0.065, y1 + 0.0, z + h * 0.1), (x + 0.065, y1 + 0.012, z + h * 0.36), GREY)
    u.box((x - 0.055, y1 + 0.012, z + h * 0.14), (x + 0.055, y1 + 0.016, z + h * 0.32), LBL_W)
    for k, ww in enumerate((0.04, 0.03, 0.045)):
        u.box((x - 0.045, y1 + 0.016, z + h * 0.28 - k * 0.02 * h / 0.2), (x - 0.045 + ww * 1.5, y1 + 0.019, z + h * 0.28 - k * 0.02 * h / 0.2 + 0.006), INK)
    # the heap of parts: a mound, with loose pieces lying on it
    mx, my, mz = x, y0 + d * 0.5, z + t
    rx, ry, rz = w * 0.42, d * 0.4, h * 0.55
    mats = {"bolts": (GREY, CHROME), "rubber": (BLACK, RED), "inserts": (BLACK, YEL), "brass": (BRASS, CHROME)}[kind]
    u.sphere((mx, my, mz), rx, ry, rz, mats[0], 14, 8)
    for k in range(26):
        a = rng.uniform(0, math.tau); rr = math.sqrt(rng.random()) * 0.92
        px, py = rx * rr * math.cos(a), ry * rr * math.sin(a)
        pz = rz * math.sqrt(max(0.0, 1.0 - rr * rr)) + 0.004
        c = (mx + px, my + py, mz + pz)
        m = mats[k % 2]
        if kind in ("bolts", "brass"):
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.0, 0.6))).normalized() * 0.022
            u.rod(Vector(c) - v, Vector(c) + v, 0.0055, m, 5)
        elif kind == "rubber":
            u.rod((c[0], c[1], c[2] - 0.004), (c[0] + rng.uniform(-0.01, 0.01), c[1], c[2] + 0.006), 0.017, m, 8)
        else:
            u.sphere(c, 0.013, 0.013, 0.01, m, 8, 5)

def ball_box(u, x, y, z, w, d, h, yaw, body, color):
    """A printed ball box: kraft carton with a coloured ball picture on the label side."""
    carton(u, x, y, z, w, d, h, yaw, body, LBL_B)
    since = u.mark()
    u.rod((x - 0.09, y + d / 2 + 0.002, z + h * 0.66), (x - 0.09, y + d / 2 + 0.011, z + h * 0.66), 0.06, color, 14)
    u.rod((x - 0.1, y + d / 2 + 0.011, z + h * 0.7), (x - 0.1, y + d / 2 + 0.014, z + h * 0.7), 0.018, LBL_W, 8)
    u.box((x + 0.02, y + d / 2 + 0.002, z + h * 0.68), (x + 0.1, y + d / 2 + 0.008, z + h * 0.72), INK)
    u.box((x + 0.02, y + d / 2 + 0.002, z + h * 0.6), (x + 0.08, y + d / 2 + 0.008, z + h * 0.63), INK)
    u.spin(since, (x, y), yaw)

def pin_tray(u, x, y, z):
    """A wooden spare-pin tray with ten pins standing in it."""
    u.box((x - 0.27, y - 0.24, z), (x + 0.27, y + 0.24, z + 0.02), WOODL)
    for lo, hi in (((x - 0.27, y - 0.24, z), (x + 0.27, y - 0.225, z + 0.07)), ((x - 0.27, y + 0.225, z), (x + 0.27, y + 0.24, z + 0.07)),
                   ((x - 0.27, y - 0.24, z), (x - 0.255, y + 0.24, z + 0.07)), ((x + 0.255, y - 0.24, z), (x + 0.27, y + 0.24, z + 0.07))):
        u.box(lo, hi, WOODD)
    for row in range(4):
        for k in range(row + 1): pin(u, (x - 0.21 + row * 0.14, y + (k - row / 2) * 0.13, z + 0.02))

def bay(n, cx, rng):
    u = SU(); w, d = 1.2, 0.45
    bay_frame(u, w, d)
    if n == 0:                                                      # pin cases, floor to ceiling
        for i, z in enumerate(LV): row_cartons(u, w, d, z, rng, 0.36, 0.0 if i < 4 else 0.42)
    elif n == 1:                                                    # more cases, and a tray of spare pins on top
        for z in LV[:4]: row_cartons(u, w, d, z, rng, 0.36)
        pin_tray(u, -0.28, 0.23, LV[4]); pin_tray(u, 0.3, 0.23, LV[4])
    elif n == 2:                                                    # ball boxes and bowling bags
        for i, z in enumerate(LV[:3]):
            x = -w / 2 + 0.17
            while x < w / 2 - 0.17:
                ball_box(u, x, 0.03 + 0.14, z, 0.27, 0.28, 0.27, rng.uniform(-0.05, 0.05), KRAFT2 if i % 2 else KRAFT, rng.choice(BALLS)); x += 0.3
        for k, z in enumerate(LV[3:]):
            for j, pal in enumerate(rng.sample(BAGS, 3)): bag(u, -0.38 + j * 0.4, 0.23, z, pal, rng, "tall" if (k + j) % 3 == 1 else "single")
    else:                                                           # parts bins, conditioner and cleaning stock
        kinds = ["bolts", "rubber", "inserts", "brass", "inserts", "bolts"]
        for k, z in enumerate(LV[:2]):
            for j in range(3):
                x = -0.4 + j * 0.4; c = (BIN_B, YEL, RED, BIN_B, GREEN, YEL)[k * 3 + j]
                parts_bin(u, x, 0.05, z, 0.34, 0.35, 0.2, c, rng, kinds[k * 3 + j])
        for j in range(4): jug(u, -0.45 + j * 0.3, 0.18 + rng.uniform(-0.04, 0.04), LV[2], BIN_B if j % 2 else LBL_W)
        for j in range(3): tin(u, -0.4 + j * 0.2, 0.15, LV[3], 0.07, 0.14, rng.choice((RED, YEL, GREEN)))
        for j in range(3): u.box((0.15 + j * 0.0, 0.08, LV[3] + j * 0.06), (0.5, 0.38, LV[3] + j * 0.06 + 0.061), CREAM)   # folded rags
        for j in range(3): carton(u, -0.4 + j * 0.4, 0.2, LV[4], 0.3, 0.32, 0.3, rng.uniform(-0.05, 0.05), KRAFT, LBL_R)
    return u.finish(f"bay{n}", (cx, NORTH), YAW_N)

# ---------------- house ball racks (south wall) ----------------
def ball_rack(n, cx, rng):
    u = SU(); w, d = 1.5, 0.42
    for sx in (-1, 1):
        for y in (0.03, d - 0.03):
            u.box((sx * (w / 2 - 0.03) - 0.025, y - 0.025, 0.0), (sx * (w / 2 - 0.03) + 0.025, y + 0.025, 1.42), POST)
        u.box((sx * (w / 2 - 0.03) - 0.02, 0.03, 0.05), (sx * (w / 2 - 0.03) + 0.02, d - 0.03, 0.09), POST)
    u.box((-w / 2 + 0.06, 0.0, 0.1), (w / 2 - 0.06, 0.018, 1.36), st("rack_back", 36, 52, 108))
    u.box((-w / 2 + 0.03, 0.0, 1.36), (w / 2 - 0.03, 0.2, 1.42), WOODD)                                # a cap board
    u.box((-0.3, 0.19, 1.36), (0.3, 0.206, 1.42), LBL_W); u.box((-0.3, 0.2, 1.385), (0.3, 0.212, 1.395), LBL_R)   # "house balls" plate
    for z in (0.3, 0.7, 1.1):
        for sx in (-1, 1): u.box((sx * (w / 2 - 0.03) - 0.02, 0.03, z - 0.03), (sx * (w / 2 - 0.03) + 0.02, d - 0.03, z - 0.005), POST)   # tier bearers
        for y in (0.2 - 0.066, 0.2 + 0.066): u.rod((-w / 2 + 0.04, y, z), (w / 2 - 0.04, y, z), 0.014, CHROME, 8)
        u.rod((-w / 2 + 0.05, d - 0.02, z + 0.08), (w / 2 - 0.05, d - 0.02, z + 0.08), 0.01, CHROME, 6)    # lip
        for k in range(6):
            if rng.random() < 0.18: continue
            bowl(u, (-0.585 + k * 0.234, 0.2, z + 0.104), rng.choice(BALLS), rng)
    return u.finish(f"ballrack{n}", (cx, SOUTH), YAW_S)

# ---------------- floor props ----------------
def pallet_stack(rng):
    u = SU()
    for x in (-0.5, -0.045, 0.41): u.box((x, -0.6, 0.0), (x + 0.09, 0.6, 0.09), WOODD)
    for y in (-0.6, -0.2, 0.2, 0.52): u.box((-0.5, y, 0.0), (0.5, y + 0.08, 0.015), WOODL)
    for i in range(7): u.box((-0.5, -0.6 + i * 0.19, 0.09), (0.5, -0.6 + i * 0.19 + 0.12, 0.115), WOODL)
    for layer in range(3):
        for cx in (-0.25, 0.25):
            for cy in (-0.3, 0.3):
                carton(u, cx + rng.uniform(-0.004, 0.004), cy + rng.uniform(-0.004, 0.004), 0.115 + layer * 0.36, 0.48, 0.58, 0.355,
                       rng.uniform(-0.03, 0.03) + (0.07 if layer == 2 else 0.0), KRAFT if layer != 1 else KRAFT2, LBL_R if layer != 1 else LBL_B)
    for z in (0.3, 0.85):                                                         # steel strapping
        u.box((-0.505, -0.52, z), (0.505, -0.5, z + 0.012), BLACK); u.box((-0.505, 0.5, z), (0.505, 0.52, z + 0.012), BLACK)
    return u

def ball_cart(rng):
    """A two-deck wire cart on casters, loaded with balls. Long side along x, handle at -x... handle end is -x."""
    u = SU(); L, Wd = 0.92, 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (L / 2 - 0.02), sy * (Wd / 2 - 0.02)
            u.rod((x, y, 0.06), (x, y, 0.98), 0.011, CHROME, 8)
            u.turned((x, y, 0.0), [(0.0, 0.0), (0.03, 0.0), (0.03, 0.065), (0.0, 0.065)], BLACK, 8)       # caster
    for z in (0.16, 0.56):
        u.box((-L / 2, -Wd / 2, z - 0.014), (L / 2, Wd / 2, z), DECK)
        for sy in (-1, 1): u.rod((-L / 2 + 0.02, sy * (Wd / 2 - 0.02), z + 0.1), (L / 2 - 0.02, sy * (Wd / 2 - 0.02), z + 0.1), 0.006, CHROME, 5)
        for sx in (-1, 1): u.rod((sx * (L / 2 - 0.02), -Wd / 2 + 0.02, z + 0.1), (sx * (L / 2 - 0.02), Wd / 2 - 0.02, z + 0.1), 0.006, CHROME, 5)
        for k in range(4):
            for j in range(2):
                if rng.random() < 0.15: continue
                bowl(u, (-0.33 + k * 0.22, -0.12 + j * 0.24, z + R_BALL), rng.choice(BALLS), rng, (0.0, 0.2, 1.0))
    u.rod((-L / 2 + 0.02, -Wd / 2 + 0.02, 0.98), (-L / 2 + 0.02, Wd / 2 - 0.02, 0.98), 0.014, BLACK, 8)     # push handle
    u.rod((-L / 2 + 0.02, -Wd / 2 + 0.02, 0.98), (-L / 2 - 0.12, -Wd / 2 + 0.02, 1.02), 0.011, CHROME, 6)
    u.rod((-L / 2 + 0.02, Wd / 2 - 0.02, 0.98), (-L / 2 - 0.12, Wd / 2 - 0.02, 1.02), 0.011, CHROME, 6)
    u.rod((-L / 2 - 0.12, -Wd / 2 + 0.02, 1.02), (-L / 2 - 0.12, Wd / 2 - 0.02, 1.02), 0.014, BLACK, 8)
    return u

def drum():
    u = SU(); r, h = 0.29, 0.88
    u.turned((0, 0, 0), [(0.0, 0.0), (r * 0.94, 0.0), (r, 0.012), (r, 0.07), (r * 1.025, 0.085), (r, 0.1), (r, 0.4), (r * 1.025, 0.44), (r, 0.48),
                         (r, 0.78), (r * 1.025, 0.795), (r, 0.81), (r, h - 0.02), (r * 0.94, h), (r * 0.9, h), (0.0, h)], DRUM, 18)
    for z in (0.085, 0.44, 0.795): u.turned((0, 0, 0), [(r * 1.027, z - 0.008), (r * 1.027, z + 0.008)], DRUMB, 18)
    u.turned((0, 0, 0), [(r * 1.003, 0.52), (r * 1.003, 0.74)], LBL_W, 18)
    u.turned((0, 0, 0), [(r * 1.006, 0.6), (r * 1.006, 0.66)], LBL_R, 18)
    u.turned((r * 0.5, 0.05, h), [(0.0, 0.0), (0.035, 0.0), (0.035, 0.022), (0.0, 0.022)], CHROME, 10)    # bung
    u.turned((-r * 0.45, -0.1, h), [(0.0, 0.0), (0.035, 0.0), (0.035, 0.022), (0.0, 0.022)], CHROME, 10)
    return u

def mop_bucket():
    u = SU()
    u.turned((0, 0, 0.0), [(0.0, 0.03), (0.15, 0.03), (0.17, 0.3), (0.2, 0.38), (0.2, 0.395), (0.175, 0.395), (0.172, 0.34), (0.145, 0.07), (0.0, 0.07)], YEL, 16)
    u.turned((0, 0, 0.0), [(0.0, 0.0), (0.13, 0.0), (0.15, 0.03), (0.0, 0.03)], BLACK, 16)
    u.box((-0.13, 0.19, 0.38), (0.13, 0.34, 0.42), GREY)                                                   # the wringer
    u.box((-0.11, 0.2, 0.42), (-0.1, 0.33, 0.5), GREY); u.box((0.1, 0.2, 0.42), (0.11, 0.33, 0.5), GREY)
    u.run([(-0.2, 0.0, 0.375), (-0.29, 0.0, 0.3), (-0.153, 0.0, 0.12)], 0.01, CHROME, 5)                         # the bail
    since = u.mark()
    u.rod((0.0, 0.0, 0.06), (0.0, 0.0, 1.32), 0.014, WOODL, 6)                                              # the mop
    for k in range(14):
        a = math.tau * k / 14
        u.rod((0.0, 0.0, 0.3), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.08), 0.007, CREAM, 4)
    u.ball((0.0, 0.0, 0.3), 0.04, 0.04, 0.03, GREY, 1)
    u.xform(Matrix.Rotation(math.radians(8), 3, "Y"), since)
    return u

def hand_truck():
    """Faces +y; stands tipped back with its handle toward -y (the wall)."""
    u = SU()
    for sx in (-1, 1):
        u.rod((sx * 0.2, 0.0, 0.0), (sx * 0.2, 0.0, 1.18), 0.014, GREY, 8)
        u.rod((sx * 0.2, 0.0, 1.18), (sx * 0.14, -0.1, 1.28), 0.014, GREY, 8)
        u.ball((sx * 0.265, 0.0, 0.09), 0.026, 0.09, 0.09, BLACK, 2)
        u.rod((sx * 0.2, 0.0, 0.09), (sx * 0.27, 0.0, 0.09), 0.012, CHROME, 6)
    for z in (0.4, 0.7, 1.0): u.rod((-0.2, 0.0, z), (0.2, 0.0, z), 0.01, GREY, 6)
    u.rod((-0.14, -0.1, 1.28), (0.14, -0.1, 1.28), 0.02, BLACK, 8)
    u.box((-0.2, 0.0, 0.0), (0.2, 0.24, 0.012), GREY)
    u.xform(Matrix.Rotation(math.radians(13), 3, "X"))
    return u

def extinguisher():
    u = SU()
    u.box((-0.05, 0.0, 0.9), (0.05, 0.012, 1.45), BLACK)                                                   # wall bracket
    u.box((-0.09, 0.0, 1.05), (0.09, 0.04, 1.08), BLACK)
    u.turned((0, 0.1, 0.96), [(0.0, 0.0), (0.06, 0.0), (0.075, 0.02), (0.075, 0.36), (0.05, 0.43), (0.03, 0.45), (0.0, 0.45)], RED, 14)
    u.turned((0, 0.1, 0.96), [(0.0765, 0.2), (0.0765, 0.3)], LBL_W, 14)
    u.box((-0.025, 0.08, 1.4), (0.025, 0.16, 1.45), BLACK)
    u.box((-0.02, 0.15, 1.37), (0.02, 0.2, 1.4), BLACK)
    u.run([(0.03, 0.12, 1.4), (0.08, 0.16, 1.3), (0.075, 0.18, 1.1)], 0.008, BLACK, 5)
    return u

def pegboard(rng):
    u = SU(); w = 1.8
    u.box((-w / 2, 0.0, 1.2), (w / 2, 0.02, 2.1), PEG)
    u.box((-w / 2 - 0.02, 0.0, 1.18), (w / 2 + 0.02, 0.03, 1.2), WOODD); u.box((-w / 2 - 0.02, 0.0, 2.1), (w / 2 + 0.02, 0.03, 2.12), WOODD)
    for sx in (-1, 1): u.box((sx * (w / 2 + 0.02) - 0.01, 0.0, 1.18), (sx * (w / 2 + 0.02) + 0.01, 0.03, 2.12), WOODD)
    out = st("outline", 34, 30, 28)
    def outlined(x, z, lo, hi): u.box((x + lo[0] - 0.012, 0.02, z + lo[1] - 0.012), (x + hi[0] + 0.012, 0.025, z + hi[1] + 0.012), out)
    y0 = 0.02
    outlined(-0.72, 1.55, (-0.07, -0.12), (0.07, 0.26)); u.box((-0.72 - 0.02, y0, 1.55 - 0.12), (-0.72 + 0.02, y0 + 0.02, 1.55 + 0.1), WOODL); u.box((-0.72 - 0.07, y0, 1.55 + 0.1), (-0.72 + 0.07, y0 + 0.025, 1.55 + 0.19), GREY)   # hammer
    outlined(-0.45, 1.6, (-0.03, -0.25), (0.03, 0.2)); u.box((-0.45 - 0.012, y0, 1.35), (-0.45 + 0.012, y0 + 0.012, 1.78), CHROME); u.ball((-0.45, y0 + 0.01, 1.8), 0.03, 0.01, 0.03, CHROME, 1)   # wrench
    outlined(-0.15, 1.65, (-0.2, -0.04), (0.2, 0.1)); u.box((-0.33, y0, 1.62), (0.03, y0 + 0.008, 1.7), LGREY); u.box((-0.33, y0, 1.7), (-0.3, y0 + 0.02, 1.75), WOODD)   # saw
    outlined(0.3, 1.5, (-0.07, -0.16), (0.07, 0.2)); u.rod((0.28, y0 + 0.01, 1.36), (0.31, y0 + 0.01, 1.62), 0.008, RED, 5); u.rod((0.32, y0 + 0.01, 1.36), (0.29, y0 + 0.01, 1.62), 0.008, RED, 5)   # pliers
    outlined(0.62, 1.7, (-0.1, -0.1), (0.1, 0.1)); u.turned((0.62, y0 + 0.012, 1.7), [(0.07, 0.0), (0.075, 0.0), (0.075, 0.02), (0.07, 0.02)], TAPE, 14)   # tape roll
    for k in range(3):                                                                                       # pegs with hooks
        u.rod((0.15 + k * 0.2, y0, 1.28), (0.15 + k * 0.2, y0 + 0.06, 1.28), 0.006, CHROME, 5)
    return u

def pin_bench(rng):
    u = SU(); L, D, T = 1.8, 0.62, 0.92
    for sx in (-1, 1):
        for sy in (0, 1): u.box((sx * (L / 2 - 0.06) - 0.03, 0.03 + sy * (D - 0.09), 0.0), (sx * (L / 2 - 0.06) + 0.03, 0.06 + sy * (D - 0.09) + 0.03, T - 0.05), POST)
    u.box((-L / 2, 0.0, T - 0.05), (L / 2, D, T), BENCH)
    u.box((-L / 2 + 0.05, 0.03, 0.24), (L / 2 - 0.05, D - 0.03, 0.27), BENCH)
    u.box((-L / 2, D - 0.02, T), (L / 2, D, T + 0.09), BENCH)
    # a vice on the east end, a pin clamped in it
    vx = 0.68
    u.box((vx - 0.09, 0.2, T), (vx + 0.09, 0.4, T + 0.09), GREY); u.box((vx - 0.09, 0.4, T + 0.04), (vx + 0.09, 0.44, T + 0.14), DRUMB)
    u.box((vx - 0.09, 0.16, T + 0.04), (vx + 0.09, 0.2, T + 0.14), DRUMB)
    u.rod((vx, 0.44, T + 0.09), (vx, 0.58, T + 0.09), 0.01, CHROME, 6); u.rod((vx - 0.05, 0.58, T + 0.09), (vx + 0.05, 0.58, T + 0.09), 0.008, CHROME, 5)
    pin(u, (vx, 0.3, T + 0.09))
    # pins at different stages, a lacquer can and spray tin, a parts tray, a hammer
    for k, c in enumerate((PIN_W, KRAFT2, PIN_W)):
        since = u.mark(); pin(u, (0.0, 0.0, 0.0)); u.xform(Matrix.Rotation(math.radians(90), 3, "Y"), since)
        u.xform(Matrix.Translation((-0.45 + k * 0.0, 0.2 + k * 0.1, T + 0.06 + 0.0)), since)
    tin(u, 0.1, 0.4, T, 0.07, 0.12, RED); tin(u, 0.25, 0.36, T, 0.045, 0.16, LBL_B)
    u.box((0.3, 0.12, T), (0.52, 0.3, T + 0.04), BIN_B); u.box((0.31, 0.13, T + 0.04), (0.51, 0.29, T + 0.045), BLACK)
    u.rod((-0.2, 0.2, T + 0.012), (-0.02, 0.28, T + 0.012), 0.012, WOODL, 6); u.box((-0.05, 0.25, T + 0.0), (0.04, 0.31, T + 0.045), GREY)     # a hammer lying down
    for j in range(3): carton(u, -0.55 + j * 0.3, 0.3, 0.27, 0.26, 0.4, 0.2, rng.uniform(-0.05, 0.05), KRAFT, LBL_R)
    return u

def inventory_board():
    u = SU()
    u.box((-0.3, 0.0, 1.35), (0.3, 0.015, 1.95), WOODD)
    u.box((-0.27, 0.015, 1.4), (0.27, 0.018, 1.88), PAPER)
    u.box((-0.27, 0.018, 1.8), (0.27, 0.021, 1.88), LBL_R)
    for k in range(7): u.box((-0.25, 0.018, 1.74 - k * 0.055), (0.25, 0.024, 1.745 - k * 0.055), st("ink", 40, 44, 66))
    u.box((-0.05, 0.0, 1.93), (0.05, 0.03, 1.97), CHROME)
    return u

def loose_pin(rng):
    u = SU(); pin(u, (0.0, 0.0, 0.0)); u.xform(Matrix.Rotation(math.radians(90), 3, "Y")); return u

def loose_ball(rng, c):
    u = SU(); bowl(u, (0.0, 0.0, R_BALL), c, rng, (0.5, 0.5, 0.7)); return u

# ---------------- place everything ----------------
rng = random.Random(1983)
for n, cx in enumerate((3.72, 4.96, 6.20, 7.44)): bay(n, cx, rng)
for n, cx in enumerate((4.6, 6.2, 7.8)): ball_rack(n, cx, rng)
pin_bench(rng).finish("bench", (9.05, NORTH), YAW_N)
pegboard(rng).finish("pegboard", (9.05, NORTH), YAW_N)
pallet_stack(rng).finish("pallet", (WEST + 0.52, -7.15), math.pi / 2 + 0.03)
ball_cart(rng).finish("ballcart", (6.1, -6.85), 0.04)
hand_truck().finish("handtruck", (WEST, -6.4), YAW_W)
inventory_board().finish("inventory", (WEST, -7.5), YAW_W)
drum().finish("oildrum", (9.62, -6.68))
mop_bucket().finish("mopbucket", (8.9, -6.62), 0.6)
extinguisher().finish("extinguisher", (EAST, -5.95), YAW_E)
loose_pin(rng).finish("pin_a", (WEST + 1.3, -6.5), 0.4, 0.062)
loose_pin(rng).finish("pin_b", (WEST + 1.15, -6.38), -0.7, 0.062)
loose_ball(rng, BALLS[1]).finish("ball_a", (3.5, -7.92), 0.0)
