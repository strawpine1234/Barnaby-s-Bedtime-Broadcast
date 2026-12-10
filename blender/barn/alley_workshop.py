"""The maintenance room: a workbench and pegboard on the north wall, an open rack of spare heads and limbs on the west
wall, a headless endoskeleton on a stand beside Ricky's recess, a barrel of legs and arms and a parts shelf along the
south wall. The spare heads, limbs, boots and hat are the cast's own meshes with fewer triangles. Run from inside
alley_blockout.py after the kitchen (uses Gear, mat, pot, bar_handle and the kitchen's colours). Sally stands at
sketch (399, 259) facing camera 12, so the floor between the two stays empty."""
import random
from mathutils import Euler

def wtone(name, r, g, b): return mat("w_" + name, tuple(((c / 255) ** 2.2) for c in (r, g, b)))
BENCH = wtone("bench", 118, 82, 50); PEG = wtone("pegboard", 150, 118, 80); TOOLRED = wtone("toolred", 140, 30, 26)
BLUE = wtone("blueprint", 52, 84, 140); FUR_B = wtone("fur_brown", 108, 68, 40); FUR_P = wtone("fur_pink", 206, 128, 128)
CLOTH = wtone("cloth", 70, 104, 150); COPPER = wtone("copper", 176, 106, 62); BARREL = wtone("barrel", 62, 82, 66)
EYEW = wtone("eye_white", 218, 216, 204); RUST = wtone("rust", 112, 66, 42)
wrng = random.Random(1983)

def wx(px): return (px - 584) * S
def wy(py): return (307 - py) * S

# ---------------- the cast's own parts, borrowed from their .blend files ----------------
CAST = {}
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_cast.py").read(), CAST)
KINDS = CAST["KINDS"]
TRIS = {"head": 1100, "earshell_l": 340, "earshell_r": 340, "earlin_l": 300, "earlin_r": 300, "ear_l": 300, "ear_r": 300,
        "jawbowl": 450, "dt_hat": 600, "comb": 400, "beak_up": 450, "beak_lo": 300}

for kind in ("meshes", "materials", "images"):                     # what an earlier run left behind
    for x in list(getattr(bpy.data, kind)):
        if x.name.startswith("spare_") and not x.users: getattr(bpy.data, kind).remove(x)

def borrow(name, wanted):
    """{key: mesh} for each key: (joints, keep(part) -> bool). One mesh per key, in the character's standing pose."""
    before = {k: set(getattr(bpy.data, k)) for k in KINDS}
    home = bpy.context.window.scene
    made, kept = {}, set()
    with bpy.data.libraries.load(CAST["ROOT"] + "blender/barn/" + name + ".blend", link=False) as (src, dst):
        dst.scenes = [s for s in src.scenes if s.upper() == name.upper()]
    cs = dst.scenes[0]
    bpy.context.window.scene = cs
    cs.render.engine = "CYCLES"; cs.cycles.samples = 1
    bpy.context.view_layer.update()
    short = lambda o: o.name.split(".")[0][len(name) + 1:]
    parts = [o for o in list(cs.collection.all_objects) if o.type == "MESH" and o.parent and not o.hide_render]
    done, flat, shrunk = {}, {}, set()
    def finished(o):
        """The part as a mesh in world space, thinned out, with materials that survive glTF."""
        if o in done: return done[o]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear(); o.data = me
        if "UVMap" not in me.uv_layers: me.uv_layers.new(name="UVMap")
        me.uv_layers.active = me.uv_layers["UVMap"]
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        target = TRIS.get(short(o), max(24, min(220, int(n * 0.45))))
        if n > target:
            mod = o.modifiers.new("thin", "DECIMATE"); mod.ratio = target / n
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear(); o.data = me
        for slot, m in enumerate(me.materials):
            if m is None: continue
            kind = CAST["box_source"](m)
            if kind == "mix":
                CAST["bake"](o, slot, "spare_%s_%s" % (name, short(o)))
            elif kind:
                CAST["box_uv"](me, kind[1], slot)
                if m not in flat:
                    flat[m] = CAST["plain"](m, kind[0], "spare_" + m.name.split(".")[0])
                me.materials[slot] = flat[m]
        me = o.data
        me.transform(o.matrix_world)
        done[o] = me
        return me
    for key, (joints, keep) in wanted.items():
        mats, bm = [], bmesh.new()
        for o in parts:
            if o.parent.name.split(".")[0][len(name) + 1:] not in joints or not keep(short(o)): continue
            me = finished(o).copy()
            slots = []
            for m in me.materials:
                if m not in mats: mats.append(m)
                slots.append(mats.index(m))
            for f in me.polygons: f.material_index = slots[f.material_index] if slots else 0
            bm.from_mesh(me); bpy.data.meshes.remove(me)
        out = bpy.data.meshes.new("spare_" + key); bm.to_mesh(out); bm.free()
        for m in mats:
            out.materials.append(m); kept.add(m)
            if m and m.use_nodes:
                for t in m.node_tree.nodes:
                    if t.type == "TEX_IMAGE" and t.image:
                        img = t.image
                        if img not in shrunk and max(img.size) > 256:
                            img.scale(256, 256); img.pack()
                        shrunk.add(img); kept.add(img)
                        if not img.name.startswith("spare_"): img.name = "spare_" + img.name
        made[key] = out; kept.add(out)
    bpy.context.window.scene = home
    for k in KINDS:
        new = [x for x in getattr(bpy.data, k) if x not in before[k] and x not in kept]
        if new: bpy.data.batch_remove(new)
    return made

HEAD_JOINTS = ("neck", "jaw", "ear_l", "ear_r")
def head_part(p): return not p.startswith(("neck_", "neckpost", "dt_follicle", "dt_whisker", "dt_hat", "chew", "dt_strand", "dt_cable", "dt_ferrule"))
def every(p): return True
SPARE = {}
SPARE.update(borrow("barnaby", {"head_barnaby": (HEAD_JOINTS, head_part), "hat": (("neck",), lambda p: p.startswith("dt_hat")),
                                "arm_barnaby": (("arm_r", "fore_r", "hand_r"), lambda p: not p.startswith("shsocket")), "hand_barnaby": (("hand_l",), every),
                                "boot_l": (("foot_l",), every), "boot_r": (("foot_r",), every)}))
SPARE.update(borrow("sally", {"head_sally": (HEAD_JOINTS, head_part), "arm_sally": (("arm_l", "fore_l", "hand_l"), every),
                              "leg_sally": (("thigh_r", "shin_r", "foot_r"), every)}))
SPARE.update(borrow("ricky", {"head_ricky": (HEAD_JOINTS, head_part), "leg_ricky": (("thigh_l", "shin_l", "foot_l"), every)}))
SPARE.update(borrow("hank", {"head_hank": (HEAD_JOINTS, head_part), "tail_hank": (("tail", "tail2"), every),
                             "leg_hank": (("fup_l", "ffore_l"), lambda p: not p.startswith("dt_claw"))}))

def rest(me):
    """Tips a mesh the least it takes to lie stably: onto a side of its outline that its weight is over."""
    area, mid = 0.0, Vector()
    for f in me.polygons: area += f.area; mid += f.area * f.center
    mid /= area
    bm = bmesh.new(); bm.from_mesh(me)
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in set(hull["geom"])], context="FACES_ONLY")
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts[:], edges=bm.edges[:])
    bm.normal_update()
    down, best = Vector((0, 0, -1)), None
    for f in bm.faces:
        n = f.normal
        if n.length < 0.5: continue
        if n.dot(f.calc_center_median() - mid) < 0: n = -n
        on = mid - n * (mid - f.verts[0].co).dot(n)                    # the weight, dropped onto this side
        turns = [(b.co - a.co).cross(on - a.co).dot(f.normal) for a, b in ((l.vert, l.link_loop_next.vert) for l in f.loops)]
        if all(t >= 0 for t in turns) or all(t <= 0 for t in turns):
            tip = n.angle(down)
            if best is None or tip < best[0]: best = (tip, n.copy())
    bm.free()
    me.transform(best[1].rotation_difference(down).to_matrix().to_4x4())

def spare(key, px, py, z, yaw=0.0, roll=0.0, pitch=0.0, name=None, loose=True):
    """Sets a borrowed part down with the middle of its footprint at sketch (px, py) and its lowest point at z."""
    me = SPARE[key].copy()
    me.transform(Euler((math.radians(roll), math.radians(pitch), math.radians(yaw)), "XYZ").to_matrix().to_4x4())
    if loose: rest(me)                                             # not for what hangs or stands in the barrel
    lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
    me.transform(Matrix.Translation((wx(px) - (lo[0] + hi[0]) / 2, wy(py) - (lo[1] + hi[1]) / 2, z - lo[2])))
    o = bpy.data.objects.new("al_spare_" + (name or key), me); sc.collection.objects.link(o)
    return o
# the characters face -Y as modelled: yaw 90 looks east, 180 north, 0 south

# ---------------- the workbench and what is on it ----------------
bx0, bx1, by0, by1 = wx(354), wx(437), 4.36, 5.08
u = Gear()
for x in (bx0 + 0.07, (bx0 + bx1) / 2, bx1 - 0.07):
    for y in (by0 + 0.07, by1 - 0.07): u.box((x - 0.04, y - 0.04, 0), (x + 0.04, y + 0.04, 0.86), STEEL_D)
u.box((bx0, by0, 0.86), (bx1, by1, 0.93), BENCH)
u.box((bx0 + 0.04, by0 + 0.06, 0.28), (bx1 - 0.04, by1 - 0.04, 0.31), BENCH)
vx = bx1 - 0.28                                                    # the vise
u.box((vx - 0.07, by0 - 0.06, 0.93), (vx + 0.07, by0 + 0.2, 0.99), IRON)
u.box((vx - 0.1, by0 - 0.06, 0.99), (vx + 0.1, by0 - 0.01, 1.08), IRON)
u.box((vx - 0.1, by0 + 0.04, 0.99), (vx + 0.1, by0 + 0.09, 1.08), IRON)
u.rod((vx, by0 - 0.06, 1.01), (vx, by0 - 0.17, 1.01), 0.016, CHROME)
u.rod((vx - 0.08, by0 - 0.15, 1.01), (vx + 0.08, by0 - 0.15, 1.01), 0.008, CHROME)
since = u.mark()                                                   # a blueprint left unrolled, one corner over the edge
u.box((-6.9, 4.42, 0.931), (-6.35, 4.86, 0.934), BLUE)
for k in range(5): u.box((-6.86, 4.47 + k * 0.08, 0.934), (-6.5 - k * 0.03, 4.475 + k * 0.08, 0.935), WHITE)
u.settle(since, (-6.62, 4.64, 0.933), 0.93, yaw=-11)
u.rod((-6.32, 4.5, 0.955), (-6.25, 4.92, 0.955), 0.024, BLUE)       # a rolled one
for x, y, yaw in ((-7.15, 4.5, 28), (-6.1, 4.62, -63), (-7.55, 4.46, 74)):      # wrenches and screwdrivers
    since = u.mark()
    u.box((x - 0.13, y - 0.012, 0.93), (x + 0.1, y + 0.012, 0.944), CHROME)
    u.box((x + 0.1, y - 0.035, 0.93), (x + 0.16, y - 0.012, 0.944), CHROME)
    u.box((x + 0.1, y + 0.012, 0.93), (x + 0.16, y + 0.035, 0.944), CHROME)
    u.settle(since, (x, y, 0.93), 0.93, yaw=yaw)
for x, y, yaw, m in ((-6.95, 4.45, -20, KYEL), (-5.75, 4.5, 41, TOOLRED)):
    since = u.mark()
    u.rod((x, y, 0.95), (x + 0.1, y, 0.95), 0.02, m); u.rod((x + 0.1, y, 0.95), (x + 0.25, y, 0.95), 0.007, CHROME)
    u.settle(since, (x, y, 0.95), 0.93, yaw=yaw)
u.turned((-7.9, 4.55, 0.93), [(0.05, 0), (0.05, 0.1), (0.015, 0.13), (0.012, 0.15)], TIN, 10)     # oil can
u.rod((-7.9, 4.55, 1.07), (-7.78, 4.47, 1.12), 0.006, TIN)
u.turned((-5.62, 4.82, 0.93), [(0.036, 0), (0.04, 0.095), (0.034, 0.095), (0.03, 0.012)], CHINA, 10)   # cold coffee
for x, y, m in ((-7.95, 4.85, COPPER), (-7.76, 4.9, KRED), (-7.72, 4.7, LBL_B)):   # wire spools
    u.turned((x, y, 0.93), [(0.075, 0), (0.075, 0.012), (0.045, 0.016), (0.045, 0.09), (0.075, 0.094), (0.075, 0.106)], m, 12)
for k in range(26):                                                # nuts and screws spilled about
    x, y = wrng.uniform(-7.4, -6.9), wrng.uniform(4.55, 4.9)
    u.turned((x, y, 0.93), [(0.011, 0), (0.011, 0.01)], STEEL_D if k % 3 else CHROME, 6)
tx, ty = -6.15, 4.92                                               # the clamp lamp
u.rod((tx, ty, 0.93), (tx + 0.05, ty - 0.05, 1.3), 0.011, IRON); u.rod((tx + 0.05, ty - 0.05, 1.3), (tx - 0.12, ty - 0.24, 1.42), 0.011, IRON)
u.turned((tx - 0.12, ty - 0.24, 1.34), [(0.095, 0), (0.07, 0.07), (0.028, 0.11)], BARREL, 12)
for x, y, z, w, d, h, m in ((-7.9, 4.45, 0.31, 0.5, 0.45, 0.28, CARD), (-7.3, 4.5, 0.31, 0.4, 0.4, 0.36, CARD),
                            (-6.2, 4.55, 0.31, 0.55, 0.35, 0.2, TOOLRED)):         # boxes on the lower shelf
    since = u.mark()
    u.box((x, y, z), (x + w, y + d, z + h), m)
    u.box((x + w * 0.2, y - 0.002, z + h * 0.35), (x + w * 0.75, y, z + h * 0.7), WHITE)
    u.settle(since, (x + w / 2, y + d / 2, z), z, yaw=wrng.uniform(-10, 10), ys=(by0 + 0.06, by1 - 0.04))
u.finish("w_bench")
spare("head_barnaby", 372, 171.5, 0.93, yaw=-24, pitch=-5, name="head_bench")
spare("hand_barnaby", 396, 176, 0.93, yaw=35, roll=88, name="hand_bench")

# ---------------- pegboard over the bench ----------------
u = Gear()
py_ = 5.10                                                        # the wall's face
u.box((-8.3, py_ - 0.025, 1.34), (-5.25, py_, 2.34), PEG)
for i in range(30):
    for j in range(9): u.box((-8.22 + i * 0.1, py_ - 0.027, 1.42 + j * 0.105), (-8.205 + i * 0.1, py_ - 0.025, 1.435 + j * 0.105), BLACK)
f = py_ - 0.036
for x, z in ((-8.1, 2.17), (-7.96, 2.17), (-7.83, 2.17), (-7.71, 2.17), (-7.46, 2.14), (-7.0, 1.75), (-6.1, 2.06),
             (-7.08, 1.59), (-6.92, 1.56)):
    u.rod((x, py_ - 0.025, z), (x, f - 0.025, z), 0.006, STEEL_D, 5)
for x, l in ((-8.1, 0.44), (-7.96, 0.37), (-7.83, 0.31), (-7.71, 0.26)):           # spanners, biggest first
    u.rod((x, f, 2.16), (x, f, 2.16 - l), 0.014, CHROME)
    u.box((x - 0.035, f - 0.012, 2.16), (x - 0.012, f + 0.012, 2.22), CHROME); u.box((x + 0.012, f - 0.012, 2.16), (x + 0.035, f + 0.012, 2.22), CHROME)
u.rod((-7.46, f, 2.16), (-7.46, f, 1.72), 0.017, HANDLE); u.box((-7.55, f - 0.03, 2.14), (-7.37, f + 0.02, 2.22), IRON)   # hammer
since = u.mark()                                                    # a saw hung askew
u.box((-7.2, f - 0.006, 1.68), (-6.62, f + 0.006, 1.82), STEEL); u.box((-6.62, f - 0.02, 1.66), (-6.46, f + 0.02, 1.88), HANDLE)
u.settle(since, (-6.5, f, 1.82), 1.6, pitch=14)
for k in range(5):                                                  # a coil of cable
    r = 0.17 - 0.006 * k
    ring = [(-6.1 + r * math.cos(math.tau * i / 14), f - 0.008 * k, 1.9 + r * math.sin(math.tau * i / 14) + 0.004 * k) for i in range(15)]
    u.run(ring, 0.011, BLACK, 4)
for x, z, m in ((-7.08, 1.6, TOOLRED), (-6.92, 1.57, KYEL)):
    u.rod((x, f, z), (x, f, z - 0.13), 0.022, m); u.rod((x, f, z - 0.13), (x, f, z - 0.4), 0.008, CHROME)
u.rod((-5.55, py_ - 0.02, 2.04), (-5.55, py_ - 0.2, 2.07), 0.016, HANDLE)                   # the hat's peg
u.finish("w_pegboard")
spare("hat", 425.4, 164.3, 1.66, roll=90, name="hat_peg", loose=False)

# ---------------- open rack along the west wall: heads, limbs and fur ----------------
rx0, rx1, ry0, ry1 = -8.73, -8.14, 1.42, 4.0
decks = (0.1, 0.6, 1.13, 1.76)
u = Gear()
for x in (rx0 + 0.02, rx1 - 0.02):
    for y in (ry0 + 0.02, (ry0 + ry1) / 2, ry1 - 0.02): u.box((x - 0.02, y - 0.02, 0), (x + 0.02, y + 0.02, 1.84), STEEL_D)
for z in decks:
    u.box((rx0, ry0, z - 0.025), (rx1, ry1, z), BENCH)
    u.box((rx1 - 0.008, ry0, z - 0.045), (rx1 + 0.004, ry1, z + 0.006), STEEL_D)
for y, w, h, yaw in ((1.72, 0.42, 0.32, 9), (2.2, 0.36, 0.24, -13), (3.68, 0.46, 0.34, 6)):  # boxes along the bottom
    since = u.mark()
    u.box((rx0 + 0.05, y - w / 2, decks[0]), (rx1 - 0.05, y + w / 2, decks[0] + h), CARD)
    u.box((rx0 + 0.05, y - 0.03, decks[0]), (rx1 - 0.049, y + 0.03, decks[0] + h + 0.002), SACK)
    u.settle(since, (-8.43, y, decks[0]), decks[0], yaw=yaw)
for y, m, r in ((2.68, FUR_B, 0.1), (2.92, FUR_P, 0.085), (2.8, CLOTH, 0.08)):      # bolts of fur and cloth
    z = decks[0] + r + (0.16 if m == CLOTH else 0)
    u.rod((rx0 + 0.04, y, z), (rx1 + 0.06, y + wrng.uniform(-0.05, 0.05), z), r, m, 12)
    u.rod((rx1 + 0.058, y, z), (rx1 + 0.075, y, z), r * 0.28, CARD)
for y, r in ((1.56, 0.085), (1.74, 0.07)):                           # glue and paint
    u.turned((-8.3, y, decks[2]), [(r, 0), (r, 0.17), (r * 1.06, 0.175), (r * 1.06, 0.19)], TIN, 12)
    u.turned((-8.3, y, decks[2] + 0.04), [(r * 1.02, 0), (r * 1.02, 0.09)], LBL_B if r > 0.08 else KYEL, 12)
since = u.mark()                                                     # a tray of spare eyes
u.box((-8.62, 3.62, decks[2]), (-8.22, 3.96, decks[2] + 0.025), STEEL_D)
for i in range(4):
    for j in range(3):
        if (i, j) in ((1, 2), (3, 0)): continue
        c = (-8.55 + j * 0.13 + wrng.uniform(-0.015, 0.015), 3.68 + i * 0.075, decks[2] + 0.062)
        u.ball(c, 0.037, 0.037, 0.037, EYEW)
        u.ball((c[0] + 0.033, c[1] + wrng.uniform(-0.012, 0.012), c[2] + wrng.uniform(-0.008, 0.014)), 0.009, 0.015, 0.015, BLACK, 1)
top = decks[3]                                                       # the top board, seen from camera 12: heaped
for y, w, d, h, yaw in ((1.66, 0.42, 0.4, 0.2, -17), (1.7, 0.3, 0.28, 0.13, 22), (3.72, 0.38, 0.42, 0.16, 11)):
    z = top + (0.2 if w == 0.3 else 0)
    since = u.mark()
    u.box((-8.43 - d / 2, y - w / 2, z), (-8.43 + d / 2, y + w / 2, z + h), CARD)
    u.box((-8.43 - d / 2 - 0.002, y - 0.025, z), (-8.43 + d / 2 + 0.002, y + 0.025, z + h + 0.002), SACK)
    u.settle(since, (-8.43, y, z), z, yaw=yaw)
for y, m, yaw in ((3.4, FUR_P, 24), (3.36, FUR_B, -31)):             # offcuts of fur thrown over each other
    since = u.mark()
    z = top + (0.018 if m == FUR_B else 0)
    u.box((-8.6, y - 0.14, z), (-8.22, y + 0.14, z + 0.018), m)
    u.settle(since, (-8.41, y, z), z, yaw=yaw)
for k in range(9):                                                   # loose bolts and washers
    u.turned((wrng.uniform(-8.62, -8.24), wrng.uniform(2.3, 2.6), top), [(0.02, 0), (0.02, 0.014)], CHROME if k % 2 else STEEL_D, 6)
u.finish("w_rack")
spare("head_sally", 342, 205, decks[2], yaw=83, pitch=0, name="head_rack_sally")
spare("head_ricky", 342.5, 229, decks[2], yaw=108, pitch=0, name="head_rack_ricky")
spare("head_hank", 342.5, 250, decks[2], yaw=72, pitch=68, name="head_rack_hank")
spare("head_barnaby", 342, 207, decks[1], yaw=97, name="head_rack_barnaby")
spare("head_ricky", 342, 247.5, decks[3], yaw=64, roll=11, name="head_top_ricky")
spare("leg_sally", 342, 238, decks[1], yaw=4, roll=90, name="leg_rack")
spare("tail_hank", 342.5, 215, decks[3], yaw=22, roll=0, name="tail_rack")
spare("arm_sally", 342, 232, decks[3], yaw=-9, roll=90, name="arm_rack")

# ---------------- endoskeleton on its stand, waiting for a head and a coat ----------------
u = Gear()
cx, cy = wx(445), wy(181)
u.turned((cx, cy, 0), [(0.27, 0), (0.25, 0.045), (0.06, 0.07)], IRON, 16)
u.rod((cx, cy, 0.05), (cx, cy, 0.92), 0.028, STEEL_D)
u.box((cx - 0.15, cy - 0.07, 0.9), (cx + 0.15, cy + 0.07, 0.99), STEEL_D)           # hips
for sx in (-1, 1):
    u.ball((cx + sx * 0.14, cy, 0.9), 0.055, 0.055, 0.055, CHROME)
u.rod((cx - 0.14, cy, 0.9), (cx - 0.17, cy - 0.03, 0.58), 0.022, CHROME)             # one thigh left on
u.ball((cx - 0.17, cy - 0.03, 0.57), 0.04, 0.04, 0.04, STEEL_D)
for k in range(7): u.turned((cx, cy, 0.99 + k * 0.06), [(0.032, 0), (0.05, 0.015), (0.032, 0.035)], CHROME, 10)   # spine
u.rod((cx, cy, 0.95), (cx, cy, 1.5), 0.02, STEEL_D)                                  # the shaft the spine is threaded on
u.ball((cx + 0.27, cy - 0.12, 0.92), 0.034, 0.034, 0.034, STEEL_D)                   # the wrist
for k, (z, r) in enumerate(((1.17, 0.14), (1.27, 0.17), (1.37, 0.17))):             # ribs
    for sy in (-1, 1): u.rod((cx, cy, z), (cx, cy + sy * r * 0.62, z), 0.009, STEEL, 5)
    ring = [(cx + r * math.cos(math.tau * i / 14), cy + r * 0.62 * math.sin(math.tau * i / 14), z) for i in range(15)]
    u.run(ring, 0.011, STEEL, 5)
u.rod((cx - 0.25, cy, 1.45), (cx + 0.25, cy, 1.45), 0.022, STEEL_D)                  # shoulders
for sx in (-1, 1): u.ball((cx + sx * 0.25, cy, 1.45), 0.052, 0.052, 0.052, CHROME)
u.run([(cx + 0.25, cy, 1.45), (cx + 0.29, cy - 0.02, 1.16), (cx + 0.27, cy - 0.12, 0.92)], 0.019, CHROME, 6)   # one arm left on
u.ball((cx + 0.29, cy - 0.02, 1.16), 0.034, 0.034, 0.034, STEEL_D)
for dx in (-0.028, 0, 0.028): u.rod((cx + 0.27 + dx, cy - 0.12, 0.92), (cx + 0.27 + dx * 1.4, cy - 0.16, 0.84), 0.007, CHROME, 4)
u.rod((cx, cy, 1.4), (cx, cy - 0.04, 1.68), 0.022, STEEL_D)
since = u.mark()                                                                    # the bare skull, slumped
u.ball((cx, cy - 0.04, 1.69), 0.11, 0.1, 0.095, STEEL)
u.box((cx - 0.075, cy - 0.15, 1.58), (cx + 0.075, cy - 0.04, 1.615), STEEL_D)
for sx in (-1, 1):
    u.ball((cx + sx * 0.045, cy - 0.125, 1.7), 0.034, 0.03, 0.034, EYEW)
    u.ball((cx + sx * 0.045, cy - 0.154, 1.7), 0.014, 0.008, 0.014, BLACK, 1)
    u.rod((cx + sx * 0.05, cy - 0.02, 1.76), (cx + sx * 0.09, cy, 1.87), 0.007, CHROME, 4)
u.settle(since, (cx, cy - 0.03, 1.62), 1.565, roll=14, pitch=-9)
for k, (m, sx) in enumerate(((KRED, -0.07), (KYEL, 0.04), (BLACK, 0.1), (LBL_B, -0.02))):   # loose wiring
    u.run([(cx + sx * 0.5, cy - 0.03, 1.5), (cx + sx * 1.6, cy - 0.15, 1.28 - 0.05 * k), (cx + sx, cy - 0.1, 0.98 - 0.09 * k)], 0.006, m, 4)
u.finish("w_endo")

# ---------------- a barrel of spare legs and arms, boots and a stool by the bench ----------------
u = Gear()
cx, cy = wx(450), wy(206)
u.turned((cx, cy, 0), [(0.2, 0), (0.25, 0.3), (0.2, 0.62), (0.185, 0.62), (0.23, 0.3), (0.18, 0.03)], BARREL, 16)
for z in (0.07, 0.31, 0.56):
    r = {0.07: 0.215, 0.31: 0.253, 0.56: 0.216}[z]
    u.turned((cx, cy, z), [(r, 0), (r + 0.008, 0.012), (r, 0.025)], RUST, 16)
for k, m in enumerate((CLOTH, CREAM, KRED, FUR_B, CREAM)):          # stuffed with rags, the limbs poking out
    a = k * 1.3
    u.ball((cx + 0.07 * math.cos(a), cy + 0.07 * math.sin(a), 0.5 + 0.012 * k), 0.14, 0.12, 0.07, m, 2)
u.finish("w_barrel")
spare("leg_ricky", 448.5, 205, 0.36, yaw=40, roll=8, pitch=-9, name="leg_barrel", loose=False)
spare("leg_hank", 452.5, 206, 0.34, yaw=-70, roll=-6, pitch=11, name="leg_barrel2", loose=False)
spare("arm_barnaby", 449.5, 208.5, 0.38, yaw=150, roll=-13, pitch=4, name="arm_barrel", loose=False)
spare("boot_l", 371, 177, 0.0, yaw=-16, name="boot_floor")
spare("boot_r", 381, 183, 0.0, yaw=62, roll=90, name="boot_floor2")

u = Gear()
cx, cy = wx(405), wy(193)                                            # the stool
for a in range(3):
    c, s = math.cos(math.tau * a / 3 + 0.4), math.sin(math.tau * a / 3 + 0.4)
    u.rod((cx + 0.2 * c, cy + 0.2 * s, 0), (cx + 0.09 * c, cy + 0.09 * s, 0.6), 0.019, STEEL_D)
u.turned((cx, cy, 0.6), [(0.16, 0), (0.165, 0.035), (0.14, 0.05)], TOOLRED, 14)
since = u.mark()                                                     # a rag thrown on it
u.ball((cx + 0.03, cy - 0.02, 0.665), 0.11, 0.08, 0.017, CREAM, 2)
u.settle(since, (cx, cy, 0.66), 0.648, yaw=30)
x, y = wx(420), wy(187)                                              # the open toolbox on the floor
since = u.mark()
u.box((x - 0.24, y - 0.12, 0), (x + 0.24, y + 0.12, 0.015), TOOLRED)
for lo, hi in (((x - 0.24, y - 0.12), (x + 0.24, y - 0.105)), ((x - 0.24, y + 0.105), (x + 0.24, y + 0.12)),
               ((x - 0.24, y - 0.105), (x - 0.225, y + 0.105)), ((x + 0.225, y - 0.105), (x + 0.24, y + 0.105))):
    u.box((*lo, 0), (*hi, 0.16), TOOLRED)
u.box((x - 0.24, y + 0.12, 0.15), (x + 0.24, y + 0.3, 0.17), TOOLRED)               # its lid, thrown back
for k in range(6):
    a = wrng.uniform(-0.5, 0.5); px2, py2 = x + wrng.uniform(-0.06, 0.06), y + wrng.uniform(-0.07, 0.07)
    u.rod((px2 - 0.13 * math.cos(a), py2 - 0.05 * math.sin(a), 0.026), (px2 + 0.13 * math.cos(a), py2 + 0.05 * math.sin(a), 0.026), 0.012, CHROME if k % 2 else HANDLE)
u.settle(since, (x, y, 0), 0.0, yaw=-17)
u.finish("w_stool")

# ---------------- parts shelf along the south wall, east of the kitchen door ----------------
sx0, sx1, sy0, sy1 = wx(467), wx(533), 1.18, 1.72
decks = (0.12, 0.66, 1.3)
u = Gear()
for x in (sx0 + 0.02, sx1 - 0.02):
    for y in (sy0 + 0.02, sy1 - 0.02): u.box((x - 0.02, y - 0.02, 0), (x + 0.02, y + 0.02, 1.34), STEEL_D)
for z in decks: u.box((sx0, sy0, z - 0.03), (sx1, sy1, z), STEEL_D)
for x, w, h, yaw, z in ((-3.78, 0.5, 0.34, -7, decks[0]), (-3.18, 0.42, 0.27, 12, decks[0]), (-2.2, 0.55, 0.4, 4, decks[0]),
                        (-3.82, 0.4, 0.26, 15, decks[1])):
    since = u.mark()
    u.box((x - w / 2, 1.22, z), (x + w / 2, 1.66, z + h), CARD)
    u.box((x - w * 0.3, 1.66, z + h * 0.3), (x + w * 0.3, 1.663, z + h * 0.68), WHITE)
    u.settle(since, (x, 1.44, z), z, yaw=yaw)
for x, y, r in ((-2.72, 1.38, 0.1), (-2.66, 1.58, 0.075)):           # paint cans, one with drips
    u.turned((x, y, decks[0]), [(r, 0), (r, 0.2), (r * 1.05, 0.21)], TIN, 14)
    for k in range(4):
        a = math.radians(60 + k * 22)
        u.rod((x + r * math.cos(a), y + r * math.sin(a), decks[0] + 0.21), (x + r * math.cos(a), y + r * math.sin(a), decks[0] + 0.1 + 0.025 * (k % 3)), 0.011, FUR_P, 4)
for k in range(4):                                                   # gears, stacked unevenly
    x, y, z = -2.05 + wrng.uniform(-0.03, 0.03), 1.45 + wrng.uniform(-0.03, 0.03), decks[1] + k * 0.032
    r = 0.12 - k * 0.012
    u.turned((x, y, z), [(r, 0), (r, 0.03)], STEEL if k % 2 else RUST, 12)
    for t in range(10):
        a = math.tau * t / 10 + k * 0.2
        u.rod((x + r * math.cos(a), y + r * math.sin(a), z + 0.015), (x + (r + 0.025) * math.cos(a), y + (r + 0.025) * math.sin(a), z + 0.015), 0.013, STEEL if k % 2 else RUST, 4)
for x, y, turns in ((-2.4, 1.4, 7), (-2.36, 1.6, 5)):                # springs
    pts = [(x + 0.045 * math.cos(i * 1.05), y + 0.045 * math.sin(i * 1.05), decks[1] + 0.008 + i * 0.006) for i in range(turns * 6)]
    u.run(pts, 0.006, CHROME, 3)
since = u.mark()                                                     # servo motors in a heap
for k, (x, y) in enumerate(((-3.3, 1.38), (-3.12, 1.5), (-3.25, 1.55), (-3.02, 1.36))):
    m0 = u.mark()
    u.box((x - 0.07, y - 0.045, decks[1]), (x + 0.07, y + 0.045, decks[1] + 0.08), BLACK)
    u.rod((x + 0.03, y, decks[1] + 0.08), (x + 0.03, y, decks[1] + 0.115), 0.025, CHROME)
    u.run([(x - 0.07, y, decks[1] + 0.03), (x - 0.12, y + 0.03, decks[1] + 0.006), (x - 0.1, y + 0.1, decks[1] + 0.006)], 0.005, KRED, 3)
    u.settle(m0, (x, y, decks[1] + 0.04), decks[1], yaw=wrng.uniform(-70, 70))
u.finish("w_shelf")
spare("head_sally", 478, 266, decks[2], yaw=163, name="head_shelf_sally")
spare("head_hank", 503, 265.5, decks[2], yaw=196, pitch=-68, name="head_shelf_hank")
spare("head_barnaby", 522, 265, decks[2], yaw=178, roll=-7, name="head_shelf_barnaby")
spare("hand_barnaby", 486, 265, decks[1], yaw=150, roll=-85, name="hand_shelf")

# ---------------- loose bits dropped on the floor round the bench ----------------
u = Gear()
for k in range(34):
    x, y = wrng.uniform(-7.4, -5.3), wrng.uniform(3.55, 4.3)
    if k % 5 == 0:
        a = wrng.uniform(0, math.tau)
        u.rod((x, y, 0.008), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.008), 0.008, CHROME, 4)
    else:
        u.turned((x, y, 0), [(0.014, 0), (0.014, 0.011)], STEEL_D if k % 3 else COPPER, 6)
u.run([(-6.0, 4.34, 0.9), (-5.9, 4.2, 0.3), (-5.75, 4.0, 0.008), (-5.3, 3.9, 0.008), (-5.0, 4.15, 0.008)], 0.009, BLACK, 4)
u.finish("w_floorbits")

tris = sum(len(p.vertices) - 2 for o in sc.collection.objects if o.name.startswith(("al_w_", "al_spare_")) for p in o.data.polygons)
print("workshop triangles", tris)
