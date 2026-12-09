"""Grey blockout of the Tape 1 bowling alley, traced from the user's sketch (plan/floorplan_sketch.png).
Positions are written in the sketch's own pixels so they can be checked against it. Run in the open Blender:
it (re)builds scene ALLEY. North is the top of the sketch (+Y).
The user asked for a bigger bowling room: its east wall is at x 1340, 300 px past the sketch's."""
import bpy, bmesh, math
from mathutils import Vector

S = 0.035                        # metres per sketch pixel: the building comes out about 42 x 17 m
H = 3.2                          # wall height
T = 0.16                         # wall thickness

def P(px, py, z=0.0): return Vector(((px - 584) * S, -(py - 307) * S, z))

old = bpy.data.scenes.get("ALLEY")
if old:
    for o in list(old.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
sc = old or bpy.data.scenes.new("ALLEY")
bpy.context.window.scene = sc

def mat(name, rgb, alpha=1.0):
    m = bpy.data.materials.get("al_" + name) or bpy.data.materials.new("al_" + name)
    m.diffuse_color = (*rgb, alpha)
    return m

WALL, FLOOR, PROP = mat("wall", (0.42, 0.42, 0.43)), mat("floor", (0.16, 0.16, 0.17)), mat("prop", (0.27, 0.27, 0.29))
METAL, MANUAL, COUNTER = mat("metal", (0.55, 0.02, 0.02)), mat("manual", (0.03, 0.4, 0.08)), mat("counter", (0.75, 0.25, 0.35))
GLASS, WOOD, PIN = mat("glass", (0.2, 0.6, 0.85), 0.28), mat("wood", (0.28, 0.14, 0.07)), mat("pin", (0.85, 0.85, 0.82))
CAM, INK, STAND = mat("cam", (0.3, 0.02, 0.35)), mat("ink", (0.95, 0.93, 0.85)), mat("stand", (0.8, 0.5, 0.08))

def link(name, me, m, group="al"):
    o = bpy.data.objects.new(f"{group}_{name}", me); me.materials.append(m); sc.collection.objects.link(o); return o

def box(name, c, size, m, rot=0.0, group="al"):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.to_mesh(me); bm.free()
    o = link(name, me, m, group); o.location = c; o.rotation_euler.z = rot; return o

def cyl(name, c, r, h, m, r2=None, seg=12, group="al"):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h); bm.to_mesh(me); bm.free()
    o = link(name, me, m, group); o.location = c; return o

def slab(name, x1, y1, x2, y2, z0, z1, m, group="al"):
    """A box given by two corners in sketch pixels and a height range in metres."""
    a, b = P(x1, y1), P(x2, y2)
    return box(name, ((a.x + b.x) / 2, (a.y + b.y) / 2, (z0 + z1) / 2), (abs(b.x - a.x), abs(b.y - a.y), z1 - z0), m, group=group)

N = [0]
def wall(a, b, h=H, m=WALL, thick=T, z0=0.0):
    """A straight wall between two sketch points."""
    p, q = P(*a), P(*b); d = q - p; N[0] += 1
    return box(f"wall{N[0]}", ((p.x + q.x) / 2, (p.y + q.y) / 2, z0 + h / 2), (d.length + thick, thick, h), m, math.atan2(d.y, d.x))

DOORS = []
def doorway(name, a, b):
    """A lintel and two dark wood jambs; alley_curtains.py hangs the curtain."""
    p, q = P(*a), P(*b); d = q - p; u = d.normalized()
    wall(a, b, h=H - 2.3, z0=2.3); DOORS.append((a, b))
    for k, e in enumerate((p, q)): box(f"{name}_jamb{k}", (e.x, e.y, 1.15), (0.12, 0.2, 2.3), mat("rail", (0.2, 0.11, 0.05)), math.atan2(u.y, u.x))

# ---------------- floor and outer shell, with the main entrance in the south wall ----------------
slab("floor", 128, 64, 1340, 550, -0.1, -0.02, FLOOR)   # sunk under the coverings, or the two flicker through each other
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_floors.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_counters.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_shelves.py").read())
wall((128, 64), (1340, 64)); wall((1340, 64), (1340, 550)); wall((128, 64), (128, 550))
wall((128, 550), (370, 550)); wall((475, 550), (1340, 550))
wall((370, 550), (475, 550), h=H - 2.4, z0=2.4)
for k, x in enumerate((385, 421, 458)):                       # glass entrance doors
    slab(f"entry{k}", x - 15, 549, x + 15, 551, 0, 2.4, GLASS)
for x in (370, 403, 440, 475): slab(f"entrypost{x}", x - 2, 547, x + 2, 551, 0, 2.4, PROP)

# ---------------- maintenance / western storage, kitchen, break room ----------------
wall((332, 159), (453, 159)); wall((529, 159), (538, 159))     # north of maintenance, open at Ricky's stage
wall((453, 159), (529, 159), h=H - 2.6, z0=2.6)
wall((332, 159), (332, 314)); wall((332, 400), (332, 412))    # west side, with the kitchen's serving window
counter("serving_counter", 327, 314, 342, 400, 1.05, "we", "w"); wall((332, 314), (332, 400), h=H - 2.2, z0=2.2)
wall((332, 276), (415, 276)); doorway("d_kitchen_maint", (415, 276), (458, 276)); wall((458, 276), (538, 276))
wall((332, 412), (399, 412)); doorway("d_staff_kitchen", (399, 412), (445, 412)); wall((445, 412), (538, 412))   # staff door facing the main entrance
wall((538, 159), (538, 205)); doorway("d_maint_break", (538, 205), (538, 248)); wall((538, 248), (538, 412))
wall((538, 159), (751, 159))
wall((751, 159), (751, 183)); doorway("d_break_lanes", (751, 183), (751, 232)); wall((751, 232), (751, 257))
wall((538, 258), (553, 258)); doorway("d_break_hall", (612, 258), (553, 258)); wall((612, 258), (672, 258))
doorway("d_break_rental", (672, 258), (715, 258)); wall((715, 258), (751, 258))

# ---------------- staff hallway, shoe and ball rental (its grey lines are counters) ----------------
wall((623, 258), (623, 412))
wall((538, 412), (545, 412))
counter("rental_counter_e", 744, 262, 756, 416, 1.1, "nswe", "e")
counter("rental_counter_s", 627, 398, 744, 409, 1.1, "ns", "s")

# ---------------- guard post: the drop door to the north, one-way glass to the west ----------------
wall((623, 412), (666, 412)); wall((666, 412), (666, 550))
wall((494, 412), (545, 412))
wall((545, 412), (623, 412), h=H - 2.45, z0=2.45)             # lintel the slab drops from
wall((494, 520), (494, 550))
wall((494, 412), (494, 428)); wall((494, 505), (494, 520))
wall((494, 428), (494, 505), h=0.9); wall((494, 428), (494, 505), h=H - 2.4, z0=2.4)
slab("oneway_glass", 493, 428, 495, 505, 0.9, 2.4, GLASS)
slab("desk", 540, 462, 622, 486, 0.72, 0.8, WOOD)
for x in (543, 619): slab(f"desk_leg{x}", x - 3, 464, x + 3, 484, 0, 0.72, WOOD)
slab("monitor", 541, 466, 562, 470, 0.8, 1.08, PROP)
slab("ball_return", 640, 430, 662, 486, 0, 0.75, PROP)
for i in range(3): cyl(f"desk_ball{i}", P(651, 440 + i * 18, 0.87), 0.13, 0.22, STAND, 0.08)

# ---------------- pin and ball storage ----------------
wall((668, 464), (875, 464))
wall((875, 464), (875, 488)); doorway("d_storage", (875, 488), (875, 538)); wall((875, 538), (875, 550))
for i, x in enumerate((690, 733, 776)):
    slab(f"rack{i}", x, 530, x + 32, 544, 0, 1.9, PROP)
    for j in range(3): cyl(f"rackball{i}{j}", P(x + 8 + j * 10, 524, 0.14), 0.13, 0.24, STAND, 0.09)

# ---------------- prize counter, arcade with skee-ball ----------------
counter("prize_counter", 173, 424, 192, 546, 1.1, "nswe", "e")
prize_shelf(131, 440, 138, 505, 2.2)
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_arcade.py").read())

# ---------------- eight bowling lanes running east to the pins, the main stage beyond ----------------
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_lanes.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_seating.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_lounge.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_curtains.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_gates.py").read())   # the drop door, its pull bar and the window shutter
slab("stage", 1288, 252, 1338, 405, 0.0, 0.6, WOOD)
slab("stage_curtain", 1332, 252, 1338, 405, 0.6, H, METAL)
slab("stage_header", 1288, 252, 1296, 405, H - 0.35, H, WOOD)
for y in (252, 405): slab(f"stage_post{y}", 1288, y - 3, 1296, y + 3, 0.6, H, WOOD)

# ---------------- furniture so the rooms read ----------------
slab("break_table", 625, 190, 680, 222, 0.7, 0.76, WOOD); slab("break_leg", 648, 202, 658, 210, 0, 0.7, PROP)
for i in range(4): slab(f"locker{i}", 690 + i * 14, 161, 702 + i * 14, 176, 0, 2.0, PROP)
counter("k_counter_n", 345, 280, 405, 298, 0.9, "swe"); counter("k_island", 390, 340, 470, 362, 0.9)
slab("k_stove", 516, 290, 535, 340, 0, 0.95, PROP); slab("k_fridge", 340, 385, 372, 409, 0, 2.0, PROP)
slab("m_bench", 336, 163, 440, 182, 0, 0.9, WOOD); slab("m_shelf", 336, 200, 352, 268, 0, 2.2, PROP)
slab("m_crates", 470, 235, 505, 268, 0, 0.8, WOOD); slab("m_stand", 508, 244, 532, 269, 0, 1.4, PROP)
shoe_cubbies(626, 270, 640, 380, 2.2)

# ---------------- Ricky's own stage: a curved recess open to the back walkway ----------------
def half_round(name, cx, cy, rx, ry, z0, z1, m, seg=20):
    """Half an oval prism, flat side on the wall at cy, bulging south. Sizes in sketch pixels."""
    ring = [P(cx + rx * math.cos(math.pi * i / seg), cy + ry * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    n = len(ring)
    verts = [(p.x, p.y, z0) for p in ring] + [(p.x, p.y, z1) for p in ring]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return link(name, me, m)

# its curved back bulges into the maintenance room, clear of the metal door folded back at x 533
def arc(rx, ry, seg=14): return [(491 + rx * math.cos(math.pi * i / seg), 159 + ry * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
back = arc(38, 38)
for a_, b_ in zip(back, back[1:]): wall(a_, b_)
lining = arc(35, 35)
for a_, b_ in zip(lining, lining[1:]): wall(a_, b_, h=H - 0.4, m=METAL, thick=0.04, z0=0.4)
half_round("ricky_stage", 491, 159, 37, 37, 0.0, 0.4, WOOD)
slab("ricky_lip", 453, 156, 529, 159, 0.34, 0.4, METAL)
slab("ricky_header", 451, 154, 531, 159, 2.6, 2.85, WOOD)
for x in (453, 529): slab(f"ricky_post{x}", x - 2, 154, x + 2, 159, 0.0, 2.6, WOOD)

# ---------------- grey stand-ins at true height: on the stages, and Hank on his bed ----------------
for who, px, py, h, deck in (("barnaby", 1313, 330, 1.56, 0.6), ("sally", 1313, 292, 1.10, 0.6), ("ricky", 491, 174, 1.06, 0.4)):
    p = P(px, py, deck);cyl(f"{who}_body", p + Vector((0, 0, h * 0.37)), 0.2, h * 0.74, STAND, 0.16)
    cyl(f"{who}_head", p + Vector((0, 0, h * 0.87)), 0.17, h * 0.26, STAND, 0.14)
p = P(1219, 524, 0.05); box("hank_body", p + Vector((-0.1, 0, 0.24)), (0.65, 0.32, 0.3), STAND); box("hank_head", p + Vector((0.3, 0, 0.48)), (0.3, 0.22, 0.24), STAND)

# ---------------- the walls: wood panelling below, paper or paint above ----------------
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_walls.py").read())
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_ceiling.py").read())

# ---------------- cameras: where each triangle's point is, looking toward its flat side ----------------
# number: (name, point in sketch pixels, point on the floor it looks at, its height, aim height)
CAMS = {
    1:  ("Arcade",           (137, 74),   (230, 175), 2.9, 0.6),
    2:  ("Ricky's stage",    (476, 102),  (492, 176), 2.9, 0.9),
    3:  ("Lanes, back",      (1330, 73),  (1215, 185), 2.9, 0.4),
    4:  ("Over the lanes",   (1044, 168), (1285, 330), 3.0, 0.5),
    5:  ("Break room",       (548, 168),  (655, 250), 2.9, 0.6),
    6:  ("Kitchen",          (530, 402),  (470, 325), 2.9, 0.3),
    7:  ("Staff hallway",    (550, 404),  (592, 280), 2.8, 0.9),
    8:  ("Shoe & ball rental", (630, 400), (710, 295), 2.9, 0.7),
    9:  ("Prize counter",    (134, 544),  (240, 420), 2.9, 0.6),
    10: ("Pin & ball storage", (674, 472), (775, 540), 2.8, 0.4),
    11: ("Lanes, front",     (1332, 542), (1190, 420), 2.9, 0.5),
    14: ("Tunnel",           (521, 424),  (521, 468), -0.28, -1.0),   # under the floor
    13: ("In hatch",         (815, 452),  (722, 418), 2.8, 0.3),   # added at the user's request
    12: ("Maintenance",      (343, 165),  (435, 262), 2.9, 0.4),     # added at the user's request
}
CAM_OBJ = {}
for n, (label, at, look, hz, az) in CAMS.items():
    cd = bpy.data.cameras.new(f"al_cam{n}"); cd.lens = {10: 22, 13: 20}.get(n, 17); cd.clip_start = 0.05
    c = bpy.data.objects.new(f"al_cam{n}", cd); sc.collection.objects.link(c); c.location = P(*at, hz)
    c.rotation_euler = (P(*look, az) - c.location).to_track_quat("-Z", "Y").to_euler(); CAM_OBJ[n] = c

def text(name, body, c, size, m, group="mark"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.materials.append(m); o = bpy.data.objects.new(f"{group}_{name}", cu); sc.collection.objects.link(o); o.location = c; return o

# ---------------- Hank's doghouse and bed, in the corner under camera 11 ----------------
def doghouse(px, py, face):
    """A gabled kennel whose door looks toward the sketch point `face`. 1.1 wide, 1.2 deep, 1.3 to the ridge."""
    c = P(px, py); to = P(*face) - c; turn = math.atan2(to.y, to.x) + math.pi / 2
    def at(x, y, z): return Vector((c.x + x * math.cos(turn) - y * math.sin(turn), c.y + x * math.sin(turn) + y * math.cos(turn), z))
    def part(name, xyz, size, m): box(name, at(*xyz), size, m, turn)
    part("dh_floor", (0, 0, 0.04), (1.1, 1.2, 0.08), WOOD)
    part("dh_back", (0, 0.57, 0.46), (1.1, 0.06, 0.84), WOOD)
    part("dh_dark", (0, -0.5, 0.42), (0.64, 0.01, 0.72), mat("dark", (0.015, 0.012, 0.01)))   # reads as an open doorway
    for k in (-1, 1):
        part(f"dh_side{k}", (0.52 * k, 0, 0.46), (0.06, 1.2, 0.84), WOOD)
        part(f"dh_jamb{k}", (0.43 * k, -0.57, 0.42), (0.24, 0.06, 0.76), WOOD)
    part("dh_lintel", (0, -0.57, 0.84), (1.1, 0.06, 0.1), WOOD)
    for k, y in enumerate((-0.57, 0.57)):                      # gable ends
        pts = [at(-0.55, y - 0.03, 0.88), at(0.55, y - 0.03, 0.88), at(0, y - 0.03, 1.28),
               at(-0.55, y + 0.03, 0.88), at(0.55, y + 0.03, 0.88), at(0, y + 0.03, 1.28)]
        me = bpy.data.meshes.new("gable"); me.from_pydata(pts, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
        link(f"dh_gable{k}", me, WOOD)
    pitch = math.atan2(0.4, 0.55); run = math.hypot(0.65, 0.65 * 0.4 / 0.55)
    for k in (-1, 1):
        r = box(f"dh_roof{k}", at(0.31 * k, 0, 1.11), (run, 1.34, 0.06), METAL, turn)
        r.rotation_euler = (0, pitch * k, turn)
    sign = text("dh_sign", "HANK", at(0, -0.62, 1.0), 0.2, INK, "al"); sign.rotation_euler = (math.pi / 2, 0, turn)

def dogbed(px, py):
    c = P(px, py)
    cyl("bed_cushion", c + Vector((0, 0, 0.07)), 0.52, 0.12, COUNTER, seg=24)
    for i in range(18):                                        # a padded rim, open at the front
        a = i * math.tau / 18
        if i in (12, 13, 14): continue
        box(f"bed_rim{i}", c + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.14)), (0.14, 0.22, 0.24), METAL, a)

doghouse(1262, 456, (1332, 542))
dogbed(1222, 524)

# ---------------- Hank's tunnel hatches, shaped like the user's drawing: a domed lid on a hinge ----------------
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_hatches.py").read())

IN_AT, OUT_AT = (688, 433), (643, 512)
hatch("hatch_in", *IN_AT, (710, 462))                       # outside, below the shoe rental counter
hatch("hatch_out", *OUT_AT, (590, 512))                     # in the guard post, lid toward your chair

# the tunnel runs under the floor, so it shows only on the plan: dashes following the user's blue outline
def dashes(name, pts, m, width, z, dash=9, gap=6, group="mark"):
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        length = math.dist(a, b); t = 0.0; k = 0
        while t < length:
            u0, u1 = t / length, min(t + dash, length) / length
            p0 = P(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0); p1 = P(a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
            d = p1 - p0
            box(f"{name}{j}_{k}", ((p0.x + p1.x) / 2, (p0.y + p1.y) / 2, z), (d.length, width, 0.02), m, math.atan2(d.y, d.x), group)
            t += dash + gap; k += 1

TUNNEL = [IN_AT, (668, 427), (521, 427), (521, 512), (626, 512)]
dashes("tunnel", TUNNEL, mat("tunnel", (0.55, 0.32, 0.1)), 0.5, 3.52)
text("staff_label", "STAFF DOOR", P(422, 430, 3.75), 0.3, INK)
text("in_label", "IN", P(688, 412, 3.75), 0.5, INK)
text("out_label", "OUT", P(643, 538, 3.75), 0.5, INK)
text("tunnel_label", "TUNNEL (UNDER FLOOR)", P(590, 444, 3.75), 0.3, INK)

# ---------------- the stretch of tunnel camera 14 looks down: 1 m wide, 1.3 m high, wires along one side ----------------
EARTH = mat("earth", (0.2, 0.14, 0.09))
slab("tun_floor", 506, 418, 536, 522, -1.5, -1.4, EARTH)
slab("tun_roof", 506, 418, 536, 522, -0.12, -0.1, EARTH)
for x in (506, 536): slab(f"tun_side{x}", x - 1, 418, x + 1, 522, -1.4, -0.12, EARTH)
for y in (418, 522): slab(f"tun_end{y}", 506, y - 1, 536, y + 1, -1.4, -0.12, EARTH)
for y in range(440, 521, 20):                                   # timber props
    for x in (508, 534): slab(f"tun_prop{x}_{y}", x - 1, y - 2, x + 1, y + 2, -1.4, -0.12, WOOD)
for k, (z, m) in enumerate(((-0.55, METAL), (-0.68, PROP), (-0.8, COUNTER))):
    slab(f"tun_wire{k}", 508, 420, 509, 520, z, z + 0.035, m)

# light fittings, one mesh per kind
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_lamps.py").read())

# the cameras you can see, hung last so they measure everything around them
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_cctv.py").read())

# markers and room names, shown only on the top-down plan
for n, (label, at, look, hz, az) in CAMS.items():
    p, q = P(*at, 3.6), P(*look, 3.6); u = (q - p).normalized(); side = Vector((-u.y, u.x, 0))
    me = bpy.data.meshes.new(f"tri{n}")
    me.from_pydata([p, p + u * 1.0 + side * 0.5, p + u * 1.0 - side * 0.5], [], [(0, 1, 2)])
    link(f"tri{n}", me, CAM, "mark")
    text(f"num{n}", str(n), p + u * 0.68 + Vector((0, 0, 0.05)), 0.48, INK)
for name, px, py in (("ARCADE &\nSKEE-BALL", 205, 108), ("MAINTENANCE &\nWESTERN STORAGE", 428, 232), ("KITCHEN", 425, 322), ("BREAK ROOM", 650, 177),
                     ("STAFF\nHALL", 581, 320), ("SHOE &\nBALL RENTAL", 688, 340), ("GUARD POST", 578, 495), ("MAIN\nENTRANCE", 420, 520),
                     ("PIN & BALL STORAGE", 780, 495), ("BOWLING LANES", 1150, 120), ("STAGE", 1314, 240), ("PRIZE COUNTER", 232, 400),
                     ("RICKY'S STAGE", 491, 136)):
    text("room" + name[:8], name, P(px, py, 3.7), 0.42, INK)

for i, (a, b) in enumerate(DOORS):
    slab(f"door{i}", min(a[0], b[0]) - 3, min(a[1], b[1]) - 3 * (a[1] == b[1]), max(a[0], b[0]) + 3, max(a[1], b[1]) + 3 * (a[1] == b[1]), 3.45, 3.5, METAL, "mark")
slab("glassline", 490, 428, 498, 505, 3.45, 3.5, mat("glassmark", (0.2, 0.6, 0.85)), "mark")
slab("greenline", 546, 408, 622, 416, 3.95, 4.0, MANUAL, "mark")

# the player's two views from the chair
for nm, look, lens in (("post_front", (584, 405), 16), ("post_left", (494, 470), 16), ("post_right", (643, 508), 16)):
    cd = bpy.data.cameras.new("al_" + nm); cd.lens = lens; cd.clip_start = 0.05
    c = bpy.data.objects.new("al_" + nm, cd); sc.collection.objects.link(c); c.location = P(590, 522, 1.55)
    c.rotation_euler = (P(*look, 0.45 if nm == "post_right" else 1.35) - c.location).to_track_quat("-Z", "Y").to_euler(); CAM_OBJ[nm] = c

cd = bpy.data.cameras.new("al_top"); cd.type = "ORTHO"; cd.ortho_scale = 44.0
top = bpy.data.objects.new("al_top", cd); sc.collection.objects.link(top); top.location = P(734, 307, 30); CAM_OBJ["top"] = top

# ---------------- render: flat Workbench shading, no lights needed ----------------
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = True; sh.shadow_intensity = 0.25
sc.world = bpy.data.worlds.get("al_world") or bpy.data.worlds.new("al_world"); sc.world.color = (0.02, 0.02, 0.025)
sc.view_settings.view_transform = "Standard"

OUT = "C:/Users/antho/Desktop/FNAF Fangame/blender/preview/alley_"
def shoot(key, w, h, name):
    marks = key == "top"
    for o in list(sc.collection.all_objects):      # a copy: hiding while walking the live list crashes Blender
        if o.name.startswith("mark_"): o.hide_render = not marks
        if o.name.startswith("al_ceilcov"): o.hide_render = marks      # the plan looks down through the roof
    sh.show_shadows = False                                           # indoors, the roof would shade everything
    sc.camera = CAM_OBJ[key]; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = OUT + name + ".png"; bpy.ops.render.render(write_still=True)

shoot("top", 1820, 1000, "plan")
for n in CAMS: shoot(n, 640, 360, f"cam{n:02d}")
for v in ("post_front", "post_left", "post_right"): shoot(v, 960, 540, v)

# the views side by side, numbered, for looking over
import numpy as np
def grab(name):
    im = bpy.data.images.load(OUT + name + ".png"); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); bpy.data.images.remove(im); return a
def label_shot(n):
    """Each tile carries its camera number: re-rendered with the label pinned in front of the lens."""
    c = CAM_OBJ[n]; m = c.matrix_world
    k = 17 / c.data.lens                                      # a longer lens sees a narrower slice
    t = text(f"tag{n}", f"{n}  {CAMS[n][0]}", m @ Vector((-0.41 * k, 0.215 * k, -0.42)), 0.026 * k, INK, "tag")
    bpy.context.view_layer.update(); t.rotation_euler = c.rotation_euler; t.data.align_x = "LEFT"; t.show_in_front = True
    shoot(n, 640, 360, f"cam{n:02d}"); bpy.data.objects.remove(t, do_unlink=True)
for n in CAMS: label_shot(n)
tiles = [grab(f"cam{n:02d}") for n in sorted(CAMS)]
while len(tiles) % 3:
    blank = np.zeros((360, 640, 4), np.float32); blank[..., 3] = 1; tiles.append(blank)
bar = np.ones((360, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1], bar, tiles[i + 2]], 1) for i in range(0, len(tiles), 3)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
grid = np.concatenate([x for row in rows[::-1] for x in (row, gap)][:-1], 0)
im = bpy.data.images.new("al_grid", grid.shape[1], grid.shape[0], alpha=True); im.pixels.foreach_set(grid.ravel())
im.filepath_raw = OUT + "cams.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)

bpy.data.libraries.write("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_blockout.blend", {sc}, fake_user=True)
result = {"objects": len(sc.collection.all_objects), "size_m": [round(1212 * S, 1), round(486 * S, 1)]}
