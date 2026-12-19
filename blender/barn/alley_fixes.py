"""Four in-place fixes to the open ALLEY scene (bpy, bmesh, math). Nothing is rebuilt, so hand edits stay.
1. the knocked-over diner chair on the lounge carpet (al_chair3_2) goes;
2. the break room dish rack's three flat, overlapping plates become dished plates standing in the rack's slots;
3. the drop door's recessed panels stop sharing the underside plane with its frame (z-fighting);
4. Hank's doghouse is hollow (no painted doorway), with an arched door, trim, battens and a ridge cap.
Safe to run twice."""
import bmesh, math
from mathutils import Vector

# ---------- 1. the downed chair ----------
o = bpy.data.objects.get("al_chair3_2")
if o: bpy.data.objects.remove(o, do_unlink=True)

# ---------- 3. the heavy door's underside ----------
door = bpy.data.objects["al_drop_door"].data
zmin = min(v.co.z for v in door.vertices)
ycs = sorted({round(v.co.y, 3) for v in door.vertices if abs(v.co.z - zmin) < 1e-4})
yc = (ycs[0] + ycs[-1]) / 2                                  # the wall's middle: panels are +-0.03 of it, the frame +-0.05
for v in door.vertices:
    if abs(v.co.z - zmin) < 1e-4 and abs(abs(v.co.y - yc) - 0.03) < 0.002: v.co.z += 0.004
door.update()

# ---------- 2. the dish rack's plates ----------
kit = bpy.data.objects["al_br_kitchenette"].data
M = {m.name: i for i, m in enumerate(kit.materials)}
bm = bmesh.new(); bm.from_mesh(kit); bm.verts.ensure_lookup_table()
seen, gone = set(), []
for v in list(bm.verts):
    if v.index in seen: continue
    st, comp = [v], []
    seen.add(v.index)
    while st:
        a = st.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); st.append(b)
    xs = [c.co.x for c in comp]; ys = [c.co.y for c in comp]; zs = [c.co.z for c in comp]
    if len(comp) == 56 and 0.9 < min(zs) < 0.92 and max(zs) - min(zs) < 0.02 and 0.14 < max(xs) - min(xs) < 0.16 and 0.07 < min(ys) < 0.08:
        gone += comp                                                                   # the old flat plates
    elif len(comp) == 144 and 0.91 < min(zs) < 0.93 and max(zs) > 0.98 and -0.8 < min(xs) and max(xs) < -0.5:
        gone += comp                                                                   # our own earlier standing plates
bmesh.ops.delete(bm, geom=gone, context="VERTS")
PROFILE = [(0.0, 0.0), (0.052, 0.0), (0.084, 0.011), (0.09, 0.0145), (0.0865, 0.0145), (0.082, 0.0105), (0.05, 0.0035), (0.0, 0.0035)]
LEAN = math.radians(11)
def plate(cx, mi, seg=18):
    cy, sc = 0.205, 0.85                                          # behind the mugs, which stand in the rack's front half
    rings = []
    for r, a in PROFILE:
        ring = []
        for k in range(seg):
            t = math.tau * k / seg
            dy, dz = r * sc * math.cos(t), r * sc * math.sin(t)
            dy, dz = dy * math.cos(LEAN) - dz * math.sin(LEAN), dy * math.sin(LEAN) + dz * math.cos(LEAN)
            ring.append((cx + a - 0.007, cy + dy, dz))
        rings.append(ring)
    lo = min(p[2] for ring in rings for p in ring)
    rings = [[bm.verts.new((p[0], p[1], p[2] - lo + 0.917)) for p in ring] for ring in rings]
    faces = [bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for a, b in zip(rings, rings[1:]) for k in range(seg)]
    faces += [bm.faces.new(list(reversed(rings[0]))), bm.faces.new(rings[-1])]
    for f in faces: f.material_index = mi; f.smooth = len(f.verts) == 4
    bmesh.ops.recalc_face_normals(bm, faces=faces)
for cx, mi in ((-0.714, M["al_br_white"]), (-0.648, M["al_br_plate_blue"]), (-0.582, M["al_br_white"])):
    plate(cx, mi)
bm.normal_update(); bm.to_mesh(kit); bm.free(); kit.update()

# ---------- 4. Hank's doghouse ----------
fl = bpy.data.objects["al_dh_floor"]
C = Vector((fl.location.x, fl.location.y)); TURN = fl.rotation_euler.z
for n in ("al_dh_back", "al_dh_dark", "al_dh_jamb-1", "al_dh_jamb1", "al_dh_lintel", "al_dh_gable0", "al_dh_gable1", "al_dh_shell"):
    ob = bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
wood = bpy.data.materials["al_wood"]
trim = bpy.data.materials.get("al_dh_trim") or bpy.data.materials.new("al_dh_trim")
trim.diffuse_color = (0.33 ** 2.2, 0.21 ** 2.2, 0.12 ** 2.2, 1.0)
if not trim.node_tree: trim.use_nodes = True
metal = bpy.data.materials["al_metal"]

me = bpy.data.meshes.new("dh_shell"); bm = bmesh.new()
def W(x, y, z):
    ca, sa = math.cos(TURN), math.sin(TURN)
    return Vector((C.x + x * ca - y * sa, C.y + x * sa + y * ca, z))
def slab(outer, hole, y0, y1, mi):
    """A flat wall in the x-z plane of the kennel's own frame, from y0 to y1; `hole` may be None."""
    loops = [outer] + ([hole] if hole else [])
    fr = [[bm.verts.new(W(p[0], y0, p[1])) for p in lp] for lp in loops]
    bk = [[bm.verts.new(W(p[0], y1, p[1])) for p in lp] for lp in loops]
    faces = []
    for fl_, bl in zip(fr, bk):
        n = len(fl_)
        for i in range(n): faces.append(bm.faces.new((fl_[i], fl_[(i + 1) % n], bl[(i + 1) % n], bl[i])))
    for vs in (fr, bk):
        edges = [bm.edges.get((l[i], l[(i + 1) % len(l)])) or bm.edges.new((l[i], l[(i + 1) % len(l)])) for l in vs for i in range(len(l))]
        faces += [g for g in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)["geom"] if isinstance(g, bmesh.types.BMFace)]
    faces = list(set(faces))
    for f in faces: f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=faces)
def block(lo, hi, mi):
    made = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in made:
        p = [(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)]
        v.co = W(*p)
    for f in {f for v in made for f in v.link_faces}: f.material_index = mi
def arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
IW, EAVE, APEX, ZF = 0.55, 0.88, 1.28, 0.04
pent = [(-IW, ZF), (IW, ZF), (IW, EAVE), (0.0, APEX), (-IW, EAVE)]
OPEN_R, OPEN_Z = 0.30, 0.58
door_hole = [(OPEN_R, 0.08), (OPEN_R, OPEN_Z)] + arc(0, OPEN_Z, OPEN_R, 0.0, math.pi, 14)[1:] + [(-OPEN_R, 0.08)]
mi_w, mi_t, mi_m = 0, 1, 2
me.materials.append(wood); me.materials.append(trim); me.materials.append(metal)
slab(pent, door_hole, -0.60, -0.54, mi_w)                      # the front, with an arched doorway you can look into
slab(pent, None, 0.54, 0.60, mi_w)                             # the back
# arch trim: a U of boards round the doorway
T = 0.045
outer = [(OPEN_R + T, 0.08), (OPEN_R + T, OPEN_Z)] + arc(0, OPEN_Z, OPEN_R + T, 0.0, math.pi, 14)[1:] + [(-OPEN_R - T, 0.08)]
inner = [(-OPEN_R, 0.08), (-OPEN_R, OPEN_Z)] + arc(0, OPEN_Z, OPEN_R, math.pi, 0.0, 14)[1:] + [(OPEN_R, 0.08)]
slab(outer + inner, None, -0.625, -0.60, mi_t)
# vertical battens on the faces, corner posts, a doorstep, bargeboards and a ridge cap
for k in range(-4, 5):
    x = k * 0.12
    block((x - 0.012, 0.60, 0.09), (x + 0.012, 0.612, 0.86), mi_t)                                                          # back battens
    if abs(x) > OPEN_R + T + 0.03 and abs(x) < 0.5: block((x - 0.012, -0.612, 0.09), (x + 0.012, -0.60, 0.86), mi_t)             # front battens beside the arch
for k in range(-4, 5):
    y = k * 0.13
    for s in (-1, 1):
        block((s * 0.55 + (0.0 if s > 0 else -0.012), y - 0.012, 0.09), (s * 0.55 + (0.012 if s > 0 else 0.0), y + 0.012, 0.86), mi_t)
for sx in (-1, 1):
    for sy in (-1, 1):
        block((sx * 0.55 - 0.035, sy * 0.60 - 0.035, 0.0), (sx * 0.55 + 0.035, sy * 0.60 + 0.035, 0.9), mi_t)
block((-0.38, -0.82, 0.0), (0.38, -0.60, 0.055), mi_t)                                                      # doorstep
block((-0.06, -0.69, 1.32), (0.06, 0.69, 1.37), mi_m)                                                       # ridge cap
bm.to_mesh(me); bm.free(); me.update()
sh = bpy.data.objects.new("al_dh_shell", me)
for coll in fl.users_collection: coll.objects.link(sh)
result = {"zmin": zmin, "yc": yc, "plates_removed": len(gone), "shell_verts": len(me.vertices)}
