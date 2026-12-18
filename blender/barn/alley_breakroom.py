"""The break room (sketch x 538-751, y 159-258): a kitchenette with sink, microwave and coffee maker along the north wall, a
snack machine, a row of five staff lockers, a bookshelf, a water cooler and bin, a formica table with four vinyl chairs and
its lunch clutter, and the notices: cork board, schedule, rules, hand-washing, evacuation map, birthday flyer, employee of
the month, the gang poster, a wall clock and a time clock with its card rack. Posters come from art/breakroom/make_breakroom_art.py
(blender/barn/tex/br_*.png). Barnaby's route crosses the room along the south side (sketch y 236-242 and the diagonal from the
east door to the south door), so the middle and the south-east stay empty.
Self-contained (only bpy): runs from alley_blockout.py or on its own in an open ALLEY scene; running it again replaces its own
objects (al_br_*) and the old grey table and locker stand-ins. Each prop is one object, since the walkthrough gives every object
one convex shape."""
import bpy, bmesh, math, random, re
from mathutils import Vector, Matrix

_S = 0.035
def wx(px): return (px - 584) * _S
def wy(py): return (307 - py) * _S
TEX = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/"
_sc = globals().get("sc") or bpy.context.window.scene
NF, SF = wy(159) - 0.08, wy(258) + 0.08            # north / south wall faces (metres)
WF, EF = wx(538) + 0.08, wx(751) - 0.08            # west / east wall faces

for _o in list(bpy.data.objects):
    if _o.name.startswith("al_br_") or re.match(r"al_break_table(\.\d+)?$|al_break_leg(\.\d+)?$|al_locker[0-3](\.\d+)?$", _o.name):
        bpy.data.objects.remove(_o, do_unlink=True)
for _me in list(bpy.data.meshes):
    if _me.name.startswith("br_") and not _me.users: bpy.data.meshes.remove(_me)

def mt(name, r, g, b, alpha=1.0):
    m = bpy.data.materials.get("al_br_" + name) or bpy.data.materials.new("al_br_" + name)
    m.diffuse_color = (*[(c / 255) ** 2.2 for c in (r, g, b)], alpha)
    if not m.node_tree: m.use_nodes = True
    return m

def picture(name):
    """A material showing blender/barn/tex/br_<name>.png."""
    old = bpy.data.images.get("al_br_" + name)
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.load(TEX + f"br_{name}.png", check_existing=False); im.name = "al_br_" + name; im.pack()
    m = bpy.data.materials.get("al_br_pic_" + name) or bpy.data.materials.new("al_br_pic_" + name)
    m.diffuse_color = (0.6, 0.6, 0.6, 1.0); m.use_nodes = True
    nodes = m.node_tree.nodes
    tex = nodes.get("pic_tex") or nodes.new("ShaderNodeTexImage"); tex.name = "pic_tex"; tex.image = im; nodes.active = tex
    m.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return m

PINE, PINED, FORM, FORMR = mt("pine", 196, 148, 92), mt("pine_dark", 142, 98, 58), mt("formica", 230, 218, 186), mt("formica_red", 156, 36, 34)
CHROME, BLACK, GREY, LGREY = mt("chrome", 196, 200, 208), mt("black", 26, 26, 28), mt("grey", 104, 108, 114), mt("lgrey", 168, 172, 176)
WHITE, ALMOND, RED, VINYL = mt("white", 236, 232, 220), mt("almond", 218, 206, 174), mt("red", 176, 30, 30), mt("vinyl", 158, 34, 34)
SAGE, SAGED, STEEL = mt("sage", 108, 138, 114), mt("sage_dark", 78, 104, 86), mt("steel", 150, 156, 164)
BLUE, YEL, GREEN, BROWN = mt("blue", 40, 88, 160), mt("yellow", 232, 186, 44), mt("green", 54, 120, 74), mt("brown", 92, 58, 34)
PAPER, CREAM, DARK, WOODF = mt("paper", 238, 232, 214), mt("cream", 222, 212, 184), mt("dark", 14, 14, 16), mt("frame", 52, 34, 22)
GLASS, JUG, PINK = mt("glass", 170, 210, 230, 0.2), mt("jug", 110, 170, 230, 0.45), mt("pink", 214, 110, 140)
GOLD, ORANGE, PURPLE = mt("gold", 214, 170, 58), mt("orange", 224, 118, 36), mt("purple", 112, 54, 150)

class SU:
    """Boxes, bevelled boxes, turned shapes, rods and picture cards collected into one mesh built around its own origin.
    Wall props: origin on the floor at the wall face, +y out into the room; a reader facing the wall sees +x on their left."""
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def slot(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s, lo, hi, m):
        made = bmesh.ops.create_cube(s.bm, size=1.0)["verts"]
        for v in made: v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
        i = s.slot(m)
        for f in {f for v in made for f in v.link_faces}: f.material_index = i
    def bbox(s, lo, hi, m, r=0.01):
        start = len(s.bm.faces)
        made = bmesh.ops.create_cube(s.bm, size=1.0)["verts"]
        for v in made: v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
        r = min(r, 0.45 * min(hi[i] - lo[i] for i in range(3)))
        if r > 0.0015: bmesh.ops.bevel(s.bm, geom=list({e for v in made for e in v.link_edges}), offset=r, segments=1, affect="EDGES")
        s.bm.faces.ensure_lookup_table(); i = s.slot(m)
        for f in s.bm.faces[start:]: f.material_index = i
    def ball(s, c, rx, ry, rz, m, fine=2):
        made = bmesh.ops.create_icosphere(s.bm, subdivisions=fine, radius=1.0)["verts"]
        for v in made: v.co = Vector((c[0] + v.co.x * rx, c[1] + v.co.y * ry, c[2] + v.co.z * rz))
        i = s.slot(m)
        for f in {f for v in made for f in v.link_faces}: f.material_index = i; f.smooth = True
    def turned(s, c, profile, m, seg=14):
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
    def card(s, cx, z0, z1, w, y, m, uv=(0.0, 0.0, 1.0, 1.0)):
        """A picture facing +y; its left edge (for a reader in the room) is at the larger x."""
        x0, x1 = cx - w / 2, cx + w / 2; u0, v0, u1, v1 = uv
        vs = [s.bm.verts.new(p) for p in ((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1))]
        f = s.bm.faces.new(vs); f.material_index = s.slot(m)
        lay = s.bm.loops.layers.uv.verify()
        for lp, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): lp[lay].uv = (u, v)
    def disc(s, cx, cz, r, y, m, seg=36):
        """A round picture (a clock face) facing +y."""
        lay = s.bm.loops.layers.uv.verify(); c = s.bm.verts.new((cx, y, cz)); i = s.slot(m)
        ring = [s.bm.verts.new((cx - r * math.cos(math.tau * k / seg), y, cz + r * math.sin(math.tau * k / seg))) for k in range(seg)]
        for k in range(seg):
            f = s.bm.faces.new((c, ring[(k + 1) % seg], ring[k])); f.material_index = i
            for lp in f.loops:
                p = lp.vert.co; lp[lay].uv = (0.5 - (p.x - cx) / (2 * r), 0.5 + (p.z - cz) / (2 * r))
    def frame(s, cx, z0, z1, w, y, m, border=0.025, fm=None):
        fm = fm or WOODF
        s.box((cx - w / 2 - border, y, z0 - border), (cx + w / 2 + border, y + 0.022, z1 + border), fm)
        s.card(cx, z0, z1, w, y + 0.026, m)
    def finish(s, name, at, yaw=0.0, z=0.0):
        s.bm.normal_update()
        me = bpy.data.meshes.new("br_" + name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        o = bpy.data.objects.new("al_br_" + name, me); _sc.collection.objects.link(o)
        o.location = (at[0], at[1], z); o.rotation_euler.z = yaw
        return o

YAW_N, YAW_S, YAW_W, YAW_E = math.pi, 0.0, -math.pi / 2, math.pi / 2
rng = random.Random(1983)

# ---------------- small things ----------------
def can(u, x, y, z, color, r=0.033, h=0.122):
    u.turned((x, y, z), [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.006), (r, h - 0.01), (r * 0.9, h - 0.004), (r * 0.85, h)], color, 12)
    u.turned((x, y, z + h), [(r * 0.85, 0.0), (r * 0.8, 0.003), (0.0, 0.003)], CHROME, 12)

def mug(u, x, y, z, color, turn=0.0, r=0.04, h=0.095):
    u.turned((x, y, z), [(0.0, 0.0), (r, 0.0), (r * 1.02, 0.005), (r * 1.04, h), (r * 0.9, h), (r * 0.88, h - 0.01), (0.0, 0.008)], color, 14)
    a = turn
    u.run([(x + math.cos(a) * r, y + math.sin(a) * r, z + h * 0.8), (x + math.cos(a) * (r + 0.03), y + math.sin(a) * (r + 0.03), z + h * 0.65),
           (x + math.cos(a) * r, y + math.sin(a) * r, z + h * 0.25)], 0.006, color, 5)

def handle_bar(u, cx, z, y, length=0.12, vertical=False):
    if vertical: u.rod((cx, y, z - length / 2), (cx, y, z + length / 2), 0.006, CHROME, 6)
    else: u.rod((cx - length / 2, y, z), (cx + length / 2, y, z), 0.006, CHROME, 6)

# ---------------- staff lockers (north wall, east end) ----------------
def lockers():
    u = SU(); n, w, d, h = 5, 0.4, 0.5, 1.9; half = n * w / 2
    u.box((-half, 0.0, 0.0), (half, d - 0.02, 0.08), DARK)                                            # plinth
    for i in range(n):
        lx = half - i * w                                                                           # i = 0 is the reader's left
        x0, x1 = lx - w, lx
        u.bbox((x0, 0.0, 0.08), (x1, d, h), SAGE, 0.008)
        u.bbox((x0 + 0.01, d, 0.1), (x1 - 0.01, d + 0.014, h - 0.02), SAGED, 0.006)                  # the door, a shade darker
        mid = (x0 + x1) / 2
        for k in range(7):                                                                          # louvres, top and bottom
            u.box((mid - 0.13, d + 0.014, h - 0.09 - k * 0.032), (mid + 0.13, d + 0.019, h - 0.078 - k * 0.032), DARK)
        for k in range(4):
            u.box((mid - 0.13, d + 0.014, 0.15 + k * 0.032), (mid + 0.13, d + 0.019, 0.162 + k * 0.032), DARK)
        u.bbox((mid + 0.09, d + 0.014, 0.98), (mid + 0.15, d + 0.036, 1.22), CHROME, 0.006)        # latch and handle
        u.box((mid + 0.108, d + 0.036, 1.04), (mid + 0.132, d + 0.046, 1.16), GREY)
        u.card(mid, 1.5, 1.57, 0.16, d + 0.022, NAMES, (i / 5 + 0.004, 0.06, (i + 1) / 5 - 0.004, 0.94))
        if i in (1, 3):                                                                             # a padlock
            u.bbox((mid - 0.1, d + 0.014, 1.04), (mid - 0.07, d + 0.03, 1.08), GOLD, 0.004)
    # things left on top: a bowling bag, a hat, a flat box
    u.ball((half - 0.2, 0.25, h + 0.11), 0.17, 0.09, 0.11, BLUE, 2); u.box((half - 0.36, 0.16, h), (half - 0.04, 0.34, h + 0.015), BLACK)
    u.rod((half - 0.27, 0.25, h + 0.2), (half - 0.13, 0.25, h + 0.2), 0.01, BLACK, 5)
    u.turned((-half + 0.2, 0.25, h), [(0.0, 0.0), (0.11, 0.0), (0.11, 0.01), (0.07, 0.02), (0.07, 0.11), (0.0, 0.12)], mt("hat", 196, 170, 110), 14)
    u.turned((-half + 0.2, 0.25, h), [(0.14, 0.0), (0.14, 0.012), (0.1, 0.02), (0.1, 0.0)], mt("hat", 196, 170, 110), 14)
    u.box((-0.15, 0.08, h), (0.15, 0.42, h + 0.16), mt("kraft", 178, 140, 88))
    return u

# ---------------- kitchenette run (north wall, west) ----------------
RUN0, RUN1 = -0.98, 1.72
def kitchenette():
    u = SU(); cx = (RUN0 + RUN1) / 2
    def L(xw): return -(xw - cx)                                  # world x -> local x on the north wall
    def span(a, b): return (L(max(a, b)), L(min(a, b)))
    a, b = span(RUN0, RUN1)
    u.box((a, 0.0, 0.0), (b, 0.52, 0.1), DARK)                                                          # kick
    u.box((a, 0.02, 0.1), (b, 0.58, 0.86), PINED)
    for xw in [RUN0 + 0.45 * k for k in range(6)]:                                                      # doors and drawers
        lo, hi = span(xw + 0.015, xw + 0.435)
        if hi - lo < 0.2: continue
        u.bbox((lo, 0.58, 0.14), (hi, 0.6, 0.8), PINE, 0.006)
        u.bbox((lo + 0.03, 0.6, 0.18), (hi - 0.03, 0.605, 0.76), PINED, 0.003)
        handle_bar(u, lo + 0.05 if (round(lo * 100) % 2) else hi - 0.05, 0.7, 0.625, 0.1, True)
    u.bbox((a - 0.01, 0.0, 0.86), (b + 0.01, 0.63, 0.9), FORM, 0.008)                                   # laminate top
    u.box((a - 0.01, 0.0, 0.9), (b + 0.01, 0.025, 1.42), mt("tile_backsplash", 236, 228, 206))         # tiled splashback
    for k in range(14):
        z = 0.93 + k * 0.035; u.box((a - 0.01, 0.025, z), (b + 0.01, 0.0275, z + 0.0035), mt("grout", 168, 156, 128))
    for k in range(int((RUN1 - RUN0) / 0.12)):
        xx = L(RUN0 + 0.06 + k * 0.12); u.box((xx - 0.0018, 0.025, 0.9), (xx + 0.0018, 0.0275, 1.42), mt("grout", 168, 156, 128))
    # sink: stainless slab, two dark basins, gooseneck tap
    sx0, sx1 = span(0.05, 0.88)
    u.bbox((sx0, 0.06, 0.9), (sx1, 0.54, 0.915), STEEL, 0.004)
    for lo, hi in ((sx0 + 0.04, (sx0 + sx1) / 2 - 0.02), ((sx0 + sx1) / 2 + 0.02, sx1 - 0.04)):
        u.box((lo, 0.1, 0.9155), (hi, 0.5, 0.9175), DARK)
    sm = L(0.465)
    u.turned((sm, 0.045, 0.915), [(0.03, 0.0), (0.03, 0.05), (0.014, 0.06)], CHROME, 10)
    u.run([(sm, 0.045, 0.975), (sm, 0.045, 1.12), (sm, 0.1, 1.2), (sm, 0.2, 1.17), (sm, 0.23, 1.1)], 0.011, CHROME, 8)
    for dx in (-0.1, 0.1): u.rod((sm + dx, 0.05, 0.915), (sm + dx, 0.05, 0.96), 0.008, CHROME, 6); u.box((sm + dx - 0.02, 0.04, 0.96), (sm + dx + 0.02, 0.06, 0.975), RED if dx > 0 else BLUE)
    # coffee maker + glass pot, toaster, canisters, dish rack with mugs, microwave
    cm = L(-0.8)
    u.bbox((cm - 0.1, 0.12, 0.9), (cm + 0.1, 0.34, 0.94), BLACK, 0.008); u.bbox((cm - 0.09, 0.28, 0.9), (cm + 0.09, 0.36, 1.26), BLACK, 0.01)
    u.bbox((cm - 0.1, 0.16, 1.18), (cm + 0.1, 0.36, 1.26), BLACK, 0.01)
    u.turned((cm, 0.2, 0.94), [(0.0, 0.0), (0.05, 0.0), (0.075, 0.05), (0.07, 0.14), (0.0, 0.14)], mt("pot", 120, 70, 40, 0.55), 14)
    u.box((cm - 0.045, 0.32, 0.99), (cm + 0.045, 0.335, 1.01), RED)
    tm = L(-0.4)
    u.bbox((tm - 0.13, 0.12, 0.9), (tm + 0.13, 0.32, 1.06), CHROME, 0.02)
    for dx in (-0.05, 0.05): u.box((tm + dx - 0.035, 0.14, 1.055), (tm + dx + 0.035, 0.3, 1.062), DARK)
    u.box((tm + 0.14, 0.2, 0.97), (tm + 0.17, 0.23, 1.0), BLACK)
    for k, (col, tall) in enumerate(((CREAM, 0.2), (CREAM, 0.17), (CREAM, 0.14))):
        u.turned((L(-0.2 + 0.085 * k), 0.12, 0.9), [(0.0, 0.0), (0.04, 0.0), (0.045, 0.02), (0.045, tall - 0.02), (0.04, tall), (0.0, tall)], col, 12)
        u.turned((L(-0.2 + 0.085 * k), 0.12, 0.9 + tall), [(0.047, 0.0), (0.047, 0.02), (0.0, 0.025)], [RED, GREEN, YEL][k], 12)
    rk = L(1.02)
    u.box((rk - 0.11, 0.12, 0.9), (rk + 0.11, 0.42, 0.915), GREY)
    for k in range(4): u.box((rk - 0.1 + k * 0.066, 0.13, 0.915), (rk - 0.094 + k * 0.066, 0.4, 0.935), GREY)
    for k in range(3): u.turned((rk - 0.08 + k * 0.08, 0.15, 0.915), [(0.0, 0.0), (0.075, 0.0), (0.075, 0.015), (0.0, 0.015)], [WHITE, mt("plate_blue", 120, 150, 200), WHITE][k], 14)
    mug(u, rk + 0.07, 0.34, 0.915, YEL, 1.2); mug(u, rk - 0.06, 0.36, 0.915, RED, 3.0)
    mw = L(1.45)
    u.bbox((mw - 0.26, 0.1, 0.9), (mw + 0.26, 0.46, 1.19), ALMOND, 0.012)
    u.box((mw + 0.02, 0.46, 0.93), (mw + 0.22, 0.468, 1.16), mt("mw_front", 150, 112, 70))                      # woodgrain control panel
    u.box((mw - 0.23, 0.46, 0.93), (mw + 0.0, 0.468, 1.16), DARK)                                               # door window
    u.bbox((mw - 0.235, 0.468, 0.935), (mw - 0.005, 0.472, 1.155), mt("mw_glass", 28, 34, 40), 0.004)
    for k in range(3): u.box((mw + 0.06, 0.468, 1.1 - k * 0.04), (mw + 0.18, 0.474, 1.12 - k * 0.04), BLACK)
    u.rod((mw + 0.0, 0.47, 0.95), (mw + 0.0, 0.47, 1.14), 0.007, CHROME, 6)
    # wall cabinets over the western half, pelmet on top
    ca0, ca1 = span(RUN0, 0.42)
    u.box((ca0, 0.02, 1.48), (ca1, 0.34, 2.18), PINED)
    for k in range(3):
        lo, hi = span(RUN0 + 0.015 + k * (1.4 / 3), RUN0 + (k + 1) * (1.4 / 3) - 0.015)
        u.bbox((lo, 0.34, 1.5), (hi, 0.355, 2.16), PINE, 0.006); u.bbox((lo + 0.03, 0.355, 1.54), (hi - 0.03, 0.36, 2.12), PINED, 0.003)
        handle_bar(u, (lo + hi) / 2 + (0.06 if k % 2 else -0.06), 1.62, 0.385, 0.1, True)
    u.box((ca0 - 0.01, 0.0, 2.18), (ca1 + 0.01, 0.36, 2.22), PINE)
    return u

def fridge():
    u = SU(); w, d, h = 0.55, 0.6, 0.9
    u.bbox((-w / 2, 0.0, 0.04), (w / 2, d, h), ALMOND, 0.02)
    u.box((-w / 2 + 0.02, 0.02, 0.0), (w / 2 - 0.02, d - 0.04, 0.04), DARK)
    u.box((-w / 2, d, 0.62), (w / 2, d + 0.004, 0.628), GREY)                                         # freezer seam
    u.bbox((w / 2 - 0.08, d + 0.004, 0.66), (w / 2 - 0.05, d + 0.03, 0.86), CHROME, 0.006)
    u.bbox((w / 2 - 0.08, d + 0.004, 0.2), (w / 2 - 0.05, d + 0.03, 0.58), CHROME, 0.006)
    for k, c in enumerate((RED, BLUE, YEL, GREEN)):
        u.bbox((-0.2 + k * 0.07, d + 0.004, 0.72 - (k % 2) * 0.08), (-0.17 + k * 0.07, d + 0.012, 0.75 - (k % 2) * 0.08), c, 0.004)
    u.box((-0.15, d + 0.004, 0.4), (-0.03, d + 0.006, 0.52), mt("note_y", 250, 240, 150))
    # a radio on top
    u.bbox((-0.2, 0.14, h), (0.2, 0.3, h + 0.15), BLACK, 0.015); u.box((-0.17, 0.3, h + 0.04), (0.0, 0.304, h + 0.13), GREY)
    for k in range(5): u.box((-0.17, 0.304, h + 0.05 + k * 0.016), (0.0, 0.307, h + 0.054 + k * 0.016), DARK)
    u.turned((0.1, 0.3, h + 0.09), [(0.0, 0.0), (0.04, 0.0), (0.04, 0.006), (0.0, 0.006)], GREY, 12)
    u.rod((0.18, 0.2, h + 0.15), (0.12, 0.2, h + 0.3), 0.004, CHROME, 5)
    return u

# ---------------- snack machine ----------------
def vending():
    u = SU(); w, d, h = 0.9, 0.8, 1.85
    u.bbox((-w / 2, 0.0, 0.06), (w / 2, d, h), RED, 0.015)
    u.box((-w / 2 + 0.03, 0.04, 0.0), (w / 2 - 0.03, d - 0.04, 0.06), DARK)
    u.card(0.0, 0.06, h, w, d + 0.004, VEND)
    wl, wr = w / 2 - 20 / 512 * w, w / 2 - 380 / 512 * w; zt, zb = h - 150 / 1024 * 1.8, h - 900 / 1024 * 1.8
    u.box((wr, d + 0.006, zb), (wl, d + 0.016, zt), GLASS)                                              # the window's plexiglass
    u.box((wr - 0.01, d + 0.004, zb - 0.01), (wl + 0.01, d + 0.012, zb), CHROME); u.box((wr - 0.01, d + 0.004, zt), (wl + 0.01, d + 0.012, zt + 0.01), CHROME)
    u.box((-w / 2 + 0.04, d + 0.004, 0.14), (w / 2 - 0.04, d + 0.03, 0.24), BLACK)                   # dispensing flap
    u.box((0.28, d + 0.006, 1.1), (0.4, d + 0.012, 1.14), BLACK)                                      # coin slot
    return u

# ---------------- water cooler, bin, bookshelf, extinguisher ----------------
def cooler():
    u = SU(); u.bbox((-0.16, 0.0, 0.0), (0.16, 0.34, 0.96), mt("cooler", 224, 224, 220), 0.015)
    u.box((-0.13, 0.34, 0.4), (0.13, 0.352, 0.62), DARK)
    u.bbox((-0.07, 0.34, 0.62), (-0.03, 0.4, 0.68), RED, 0.004); u.bbox((0.03, 0.34, 0.62), (0.07, 0.4, 0.68), BLUE, 0.004)
    u.box((-0.13, 0.33, 0.34), (0.13, 0.4, 0.36), CHROME)
    u.bbox((-0.16, 0.0, 0.96), (0.16, 0.34, 1.0), mt("cooler", 224, 224, 220), 0.01)
    u.turned((0.0, 0.17, 1.0), [(0.0, 0.0), (0.12, 0.0), (0.14, 0.06), (0.14, 0.28), (0.1, 0.36), (0.04, 0.4), (0.0, 0.4)], JUG, 16)
    u.turned((0.0, 0.17, 1.0), [(0.0, 0.0), (0.115, 0.0), (0.135, 0.06), (0.134, 0.15), (0.0, 0.15)], mt("water", 120, 180, 240, 0.7), 16)
    u.rod((0.2, 0.08, 0.7), (0.2, 0.08, 1.05), 0.03, mt("cups", 240, 240, 236), 10)                      # a cup tube on the side
    return u

def bin_():
    u = SU(); u.turned((0, 0, 0), [(0.0, 0.0), (0.15, 0.0), (0.19, 0.05), (0.21, 0.52), (0.2, 0.56), (0.0, 0.56)], GREEN, 16)
    u.turned((0, 0, 0.56), [(0.205, 0.0), (0.21, 0.02), (0.0, 0.03)], mt("lid", 40, 90, 56), 16)
    u.box((-0.05, -0.02, 0.4), (0.05, 0.02, 0.43), BLACK)
    u.ball((0.0, 0.0, 0.62), 0.1, 0.1, 0.05, mt("bag", 30, 30, 34), 2)
    return u

def bookshelf():
    u = SU(); w, d, h = 0.8, 0.32, 1.9
    for sx in (-1, 1): u.bbox((sx * (w / 2 - 0.0125) - 0.0125, 0.0, 0.0), (sx * (w / 2 - 0.0125) + 0.0125, d, h), PINED, 0.004)
    u.box((-w / 2, 0.0, 0.0), (w / 2, 0.012, h), PINED)
    zs = (0.08, 0.5, 0.9, 1.3, 1.65)
    for z in zs: u.bbox((-w / 2, 0.012, z), (w / 2, d, z + 0.022), PINE, 0.004)
    u.bbox((-w / 2 - 0.01, 0.0, h), (w / 2 + 0.01, d + 0.01, h + 0.02), PINE, 0.004)
    cols = (RED, BLUE, GREEN, YEL, BROWN, GREY, PURPLE, ORANGE)
    def binders(z, x0, n, hh):
        x = x0
        for _ in range(n):
            ww = rng.uniform(0.028, 0.05); c = rng.choice(cols)
            u.box((x, 0.05, z), (x - ww, d - 0.03, z + hh + rng.uniform(-0.02, 0.02)), c); x -= ww + 0.002
    binders(0.102, 0.36, 12, 0.3); binders(0.522, 0.3, 6, 0.3)                                        # ring binders
    # board games lying flat, a trophy, VHS tapes, a first-aid box, tins
    for k, c in enumerate((RED, BLUE, GREEN)): u.box((-0.3, 0.04, 0.522 + k * 0.045), (0.2 - k * 0.03, d - 0.03, 0.564 + k * 0.045), c)
    u.turned((0.25, 0.16, 0.922), [(0.0, 0.0), (0.05, 0.0), (0.05, 0.02), (0.015, 0.03), (0.015, 0.12), (0.06, 0.2), (0.05, 0.22), (0.0, 0.22)], GOLD, 14)
    for k in range(9): u.box((-0.36 + k * 0.034, 0.06, 0.922), (-0.33 + k * 0.034, 0.3, 1.12), BLACK if k % 3 else GREY)
    u.bbox((-0.3, 0.06, 1.322), (0.0, 0.26, 1.5), WHITE, 0.01); u.box((-0.17, 0.26, 1.38), (-0.13, 0.264, 1.45), RED); u.box((-0.2, 0.26, 1.405), (-0.1, 0.264, 1.425), RED)
    for k in range(3): can(u, 0.12 + k * 0.08, 0.16, 1.322, [RED, YEL, GREEN][k], 0.032, 0.14)
    for k in range(4): u.box((-0.36, 0.06, 1.672 + k * 0.045), (0.36 - k * 0.04, d - 0.03, 1.715 + k * 0.045), [PAPER, CREAM, PAPER, CREAM][k])
    return u

def extinguisher():
    u = SU(); u.turned((0, 0.07, 1.2), [(0.0, 0.0), (0.05, 0.0), (0.065, 0.03), (0.065, 0.3), (0.04, 0.38), (0.0, 0.38)], RED, 14)
    u.turned((0, 0.07, 1.58), [(0.015, 0.0), (0.015, 0.04), (0.0, 0.05)], BLACK, 8)
    u.box((-0.02, 0.07, 1.5), (0.06, 0.1, 1.53), BLACK); u.box((-0.07, 0.0, 1.35), (0.07, 0.012, 1.4), BLACK); u.box((-0.07, 0.0, 1.5), (0.07, 0.012, 1.55), BLACK)
    u.box((-0.04, 0.0, 1.3), (0.04, 0.012, 1.65), BLACK)
    return u

# ---------------- table, chairs, tabletop clutter ----------------
TX, TY, TL, TW = 1.35, 3.46, 2.3, 0.84
def table():
    u = SU()
    u.bbox((-TL / 2, -TW / 2, 0.72), (TL / 2, TW / 2, 0.76), FORM, 0.006)
    u.bbox((-TL / 2 - 0.005, -TW / 2 - 0.005, 0.7), (TL / 2 + 0.005, TW / 2 + 0.005, 0.72), FORMR, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (TL / 2 - 0.1), sy * (TW / 2 - 0.1)
            u.rod((x, y, 0.0), (x, y, 0.7), 0.021, CHROME, 8); u.turned((x, y, 0.0), [(0.0, 0.0), (0.03, 0.0), (0.03, 0.012), (0.0, 0.012)], BLACK, 8)
    u.rod((-TL / 2 + 0.1, -TW / 2 + 0.1, 0.3), (-TL / 2 + 0.1, TW / 2 - 0.1, 0.3), 0.012, CHROME, 6)
    u.rod((TL / 2 - 0.1, -TW / 2 + 0.1, 0.3), (TL / 2 - 0.1, TW / 2 - 0.1, 0.3), 0.012, CHROME, 6)
    return u

def tabletop():
    u = SU(); z = 0.76
    # kept clean: no food, cans, mugs or lunch bags left out; just the napkins, sauces, magazines and a notepad
    u.bbox((0.88, -0.24, z), (0.98, -0.14, z + 0.1), CHROME, 0.01)                                      # napkin dispenser
    u.turned((0.68, -0.3, z), [(0.0, 0.0), (0.018, 0.0), (0.016, 0.065), (0.0, 0.07)], WHITE, 8); u.turned((0.74, -0.3, z), [(0.0, 0.0), (0.018, 0.0), (0.016, 0.065), (0.0, 0.07)], DARK, 8)
    u.bbox((-0.95, 0.0, z), (-0.62, 0.22, z + 0.012), mt("cover1", 190, 40, 40), 0.002)
    u.bbox((-0.93, -0.02, z + 0.012), (-0.6, 0.2, z + 0.024), mt("cover2", 30, 90, 170), 0.002)
    u.bbox((-0.9, -0.01, z + 0.024), (-0.58, 0.21, z + 0.034), mt("cover3", 40, 130, 80), 0.002)
    u.bbox((-0.9, -0.28, z), (-0.8, -0.2, z + 0.01), WHITE, 0.002); u.bbox((-0.86, -0.28, z + 0.0), (-0.76, -0.2, z + 0.005), PAPER, 0.001)
    u.turned((-0.2, -0.3, z), [(0.0, 0.0), (0.02, 0.0), (0.018, 0.11), (0.006, 0.15)], RED, 8); u.turned((-0.12, -0.3, z), [(0.0, 0.0), (0.02, 0.0), (0.018, 0.11), (0.006, 0.15)], YEL, 8)
    return u

def chair():
    u = SU(); sw = 0.42
    u.bbox((-sw / 2, -sw / 2, 0.43), (sw / 2, sw / 2, 0.5), VINYL, 0.025)
    u.bbox((-sw / 2 + 0.01, -sw / 2 + 0.01, 0.41), (sw / 2 - 0.01, sw / 2 - 0.01, 0.43), CHROME, 0.004)
    u.bbox((-sw / 2, -sw / 2 - 0.04, 0.66), (sw / 2, -sw / 2 + 0.01, 0.9), VINYL, 0.02)
    for sx in (-1, 1):
        u.rod((sx * (sw / 2 - 0.03), -sw / 2 + 0.03, 0.0), (sx * (sw / 2 - 0.03), -sw / 2 + 0.03, 0.43), 0.012, CHROME, 6)
        u.rod((sx * (sw / 2 - 0.03), sw / 2 - 0.03, 0.0), (sx * (sw / 2 - 0.03), sw / 2 - 0.03, 0.43), 0.012, CHROME, 6)
        u.rod((sx * (sw / 2 - 0.03), -sw / 2 + 0.03, 0.43), (sx * (sw / 2 - 0.03), -sw / 2 - 0.02, 0.68), 0.012, CHROME, 6)
        u.rod((sx * (sw / 2 - 0.03), -sw / 2 + 0.03, 0.2), (sx * (sw / 2 - 0.03), sw / 2 - 0.03, 0.2), 0.008, CHROME, 5)
    return u

# ---------------- wall notices ----------------
def wall_pictures(items):
    """items: (centre x on the wall, bottom z, width, picture, aspect w/h, framed) -> one SU."""
    u = SU()
    for cx, z0, w, pic, aspect, border in items:
        h = w / aspect
        if border: u.frame(cx, z0, z0 + h, w, 0.0, pic, border, WOODF if border > 0.02 else PAPER)
        else:
            u.box((cx - w / 2 - 0.004, 0.0, z0 - 0.004), (cx + w / 2 + 0.004, 0.006, z0 + h + 0.004), PAPER); u.card(cx, z0, z0 + h, w, 0.01, pic)
        if border and border <= 0.02:
            for sx in (-1, 1): u.ball((cx + sx * (w / 2 - 0.01), 0.026, z0 + h - 0.01), 0.008, 0.008, 0.008, RED, 1)
    return u

def clock():
    u = SU(); r = 0.21
    # a disc standing in the wall plane: a rim of rods around, then the face
    for k in range(24):
        a0, a1 = math.tau * k / 24, math.tau * (k + 1) / 24
        p0 = (-(r + 0.014) * math.cos(a0), 0.025, (r + 0.014) * math.sin(a0)); p1 = (-(r + 0.014) * math.cos(a1), 0.025, (r + 0.014) * math.sin(a1))
        u.rod(p0, p1, 0.016, WOODF, 6)
    u.disc(0, 0, r, 0.034, CLOCKF)
    u.box((-0.003, 0.034, -0.002), (0.003, 0.037, 0.15), BLACK); u.box((-0.003, 0.034, -0.002), (0.095, 0.037, 0.003), BLACK)
    u.ball((0, 0.04, 0), 0.012, 0.01, 0.012, RED, 1)
    return u

def timeclock():
    u = SU()
    u.bbox((-0.14, 0.0, 0.0), (0.14, 0.14, 0.34), mt("tclock", 186, 176, 150), 0.012)
    u.disc(0.0, 0.24, 0.07, 0.142, CLOCKF)
    u.box((-0.1, 0.14, 0.1), (0.1, 0.165, 0.17), DARK); u.box((-0.04, 0.165, 0.11), (0.04, 0.17, 0.16), mt("tclock_light", 200, 40, 40))
    u.bbox((-0.1, 0.14, 0.0), (0.1, 0.17, 0.05), GREY, 0.006)
    # time-card rack: a slotted board and cards
    u.bbox((-0.17, 0.0, 0.44), (0.17, 0.02, 0.9), DARK, 0.004)
    for k in range(6):
        zz = 0.5 + k * 0.065; u.bbox((-0.16, 0.02, zz), (0.16, 0.06, zz + 0.012), mt("rack", 120, 90, 60), 0.002)
        if k not in (2, 5): u.box((-0.1, 0.022, zz + 0.012), (0.1, 0.03, zz + 0.06), mt("tcard", 232, 226, 190))
    return u

# ---------------- build ----------------
NAMES, VEND, CLOCKF, PIZZA = picture("names"), picture("vend"), picture("clock"), picture("pizza")
PIC = {n: picture(n) for n in ("gang", "eotm", "handwash", "rules", "schedule", "evac", "flyer", "cork")}

lockers().finish("lockers", (wx(718) , NF), YAW_N)
kitchenette().finish("kitchenette", ((RUN0 + RUN1) / 2, NF), YAW_N)
fridge().finish("fridge", (WF + 0.275, NF), YAW_N)
vending().finish("snacks", (2.3, NF), YAW_N)
cooler().finish("cooler", (4.88, SF), YAW_S)
bin_().finish("bin", (5.4, SF + 0.25))
bookshelf().finish("bookshelf", (1.5, SF), YAW_S)
extinguisher().finish("extinguisher", (-1.3, SF), YAW_S)
table().finish("table", (TX, TY))
tabletop().finish("tabletop", (TX, TY), 0.0, 0.0)
# pushed all the way in: the backrest (local y -0.20..-0.25) rests 2 cm off the table edge (table y 3.04-3.88), seat fully
# under the top. x 0.85 / 1.85 sits between the table legs (x 0.30 and 2.40; chair legs are +-0.18 from the chair centre).
for k, (cx, cy, yaw) in enumerate(((0.85, 3.705, math.pi), (1.85, 3.705, math.pi), (0.85, 3.215, 0.0), (1.85, 3.215, 0.0))):
    chair().finish(f"chair{k}", (cx, cy), yaw)

# posters, by wall: local x is the reader's left, so centres are -(world x - wall origin)
wall_pictures([(-2.98, 1.45, 0.4, PIC["eotm"], 480 / 640, 0.025), (-3.43, 1.45, 0.4, PIC["flyer"], 480 / 640, 0.012)]).finish("posters_n", (0.0, NF), YAW_N)
wall_pictures([(-1.1, 1.5, 1.2, PIC["cork"], 1024 / 640, 0.04)]).finish("corkboard", (0.0, NF), YAW_N)
wall_pictures([(2.25, 1.38, 0.4, PIC["rules"], 520 / 700, 0.012), (2.72, 1.38, 0.4, PIC["handwash"], 480 / 680, 0.012)]).finish("posters_s", (0.0, SF), YAW_S)
wall_pictures([(5.17, 1.55, 1.1, PIC["gang"], 1100 / 680, 0.03)]).finish("gang", (0.0, SF), YAW_S)
wall_pictures([(0.0, 1.3, 0.9, PIC["schedule"], 800 / 560, 0.03)]).finish("schedule", (WF, 4.3), YAW_W)
wall_pictures([(0.0, 2.05, 0.5, PIC["evac"], 640 / 460, 0.012)]).finish("evac", (EF, 2.2), YAW_E)
clock().finish("clock", (2.3, NF), YAW_N, 2.5)
timeclock().finish("timeclock", (EF, 2.2), YAW_E, 0.95)
