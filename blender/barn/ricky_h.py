"""Ricky the Rooster as a bipedal humanoid chicken, about 3.5 ft (1.07 m with the comb).
Run inside the open Blender: exec(open(...).read()). Builds scene RICKY from scratch."""
import sys, math, random
sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

H = 1.07
sc = bpy.data.scenes.get("RICKY") or bpy.data.scenes.new("RICKY")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith(("r_", "floor"))]:
    bpy.data.materials.remove(m)
rnd = random.Random(11)

def lin(c): return tuple(max(0.0, v) ** 2.2 for v in c) + (1.0,)
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------------- materials ----------------
M = {
 "core": S.mat("r_core", "5a2410", 0.9),
 "skin": S.mat("r_skin", "d9a928", 0.45, noise=0.5, scale=320),
 "beak": S.mat("r_beak", "e0a02a", 0.32),
 "comb": S.mat("r_comb", "8f0b14", 0.5),
 "eye": S.mat("r_eye", "e8a317", 0.08),
 "pupil": S.mat("r_pupil", "050505", 0.05),
 "lobe": S.mat("r_lobe", "e8e0d0", 0.5),
 "brass": S.mat("r_brass", "c9973b", 0.22, metal=1.0),
 "leather": S.mat("r_leather", "4a2512", 0.55, noise=0.35, scale=160),
 "boot": S.mat("r_boot", "6b3a1c", 0.4, noise=0.25, scale=200),
 "bandana": S.mat("r_bandana", "a8141a", 0.8),
 "belt": S.mat("r_belt", "2b170c", 0.5),
}
fm = bpy.data.materials.new("r_feather")
fm.use_nodes = True
nt = fm.node_tree
bs = nt.nodes["Principled BSDF"]
vcn = nt.nodes.new("ShaderNodeVertexColor"); vcn.layer_name = "Col"
nt.links.new(vcn.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.7
for k in ("Specular IOR Level","Specular"):
    if k in bs.inputs: bs.inputs[k].default_value = 0.15
fm.use_backface_culling = False

# ---------------- helpers ----------------
def loft(name, sections, mat, ring=14, bevel=0.0):
    bm = bmesh.new(); rings = []
    for y, hw, hh, zc in sections:
        rings.append([bm.verts.new((hw * math.cos(2 * math.pi * i / ring), y, zc + hh * math.sin(2 * math.pi * i / ring))) for i in range(ring)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(ring):
            j = (i + 1) % ring
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bmesh.ops.contextual_create(bm, geom=list(rings[0])); bmesh.ops.contextual_create(bm, geom=list(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.link_bm(name, bm, mat, bevel=bevel)

def rod(name, a, b, ra, rb, mat, seg=12):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=(b - a).length)
    ob = S.link_bm(name, bm, mat)
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    return ob

def field(name, fn, lo, hi, voxel, mat):
    ob = S.mesh_from_field(name, fn, lo, hi, voxel, [mat])
    return ob

class Pile:
    def __init__(self, name):
        self.name, self.bm = name, bmesh.new()
        self.layer = self.bm.loops.layers.color.new("Col"); self.vc = {}
    def strip(self, centre, side, length, width, n_len, root, tip, profile=None, up=None):
        rows = []
        for i in range(n_len + 1):
            s = i / n_len
            p = centre(s)
            w = width * (profile(s) if profile else (4 * s * (1 - s) ** 1.2 * 1.14 if s > 0.02 else 0.12))
            sd = side(s); nr = up(s) if up else Vector((0, 0, 1))
            row = [self.bm.verts.new(p - sd * w), self.bm.verts.new(p + nr * 0.0035), self.bm.verts.new(p + sd * w)]
            k = min(1.0, s * 1.15)
            c = tuple(root[j] + (tip[j] - root[j]) * k for j in range(3))
            e = tuple(v * 0.82 for v in c)
            self.vc[row[0]], self.vc[row[1]], self.vc[row[2]] = e, c, e
            rows.append(row)
        for r0, r1 in zip(rows, rows[1:]):
            for a in range(2):
                vs = [r0[a], r0[a + 1], r1[a + 1], r1[a]]
                nrm = (vs[1].co - vs[0].co).cross(vs[3].co - vs[0].co)
                ref = up(0.5) if up else Vector((0, 0, 1))
                if nrm.dot(ref) < 0: vs.reverse()
                self.bm.faces.new(vs)
    def finish(self):
        bm = self.bm
        for f in bm.faces:
            f.smooth = True
            for l in f.loops:
                l[self.layer] = lin(self.vc[l.vert])
        me = bpy.data.meshes.new(self.name); bm.to_mesh(me); bm.free(); me.materials.append(fm)
        ob = bpy.data.objects.new(self.name, me); sc.collection.objects.link(ob)
        return ob

def jit(c, a=0.1):
    f = 1 + rnd.uniform(-a, a)
    return tuple(min(1.0, v * f) for v in c)

def sample(obj, count, accept, spacing, tries=40000, seed=5):
    me = obj.data; me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1) / 2
    nr = nr / np.maximum(np.linalg.norm(nr, axis=1)[:, None], 1e-12)
    rs = np.random.RandomState(seed)
    idx = rs.choice(len(T), size=tries, p=ar / ar.sum()); r = rs.dirichlet((1, 1, 1), size=tries)
    pts = A[idx] * r[:, :1] + B[idx] * r[:, 1:2] + C[idx] * r[:, 2:]
    out, grid = [], {}
    for p, n in zip(pts, nr[idx]):
        if not accept(p, n): continue
        sp = spacing(p) if callable(spacing) else spacing
        key = (int(p[0] // sp), int(p[1] // sp), int(p[2] // sp)); near = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if ((q - p) ** 2).sum() < sp * sp: near = True; break
                    if near: break
                if near: break
            if near: break
        if near: continue
        grid.setdefault(key, []).append(p); out.append((Vector(p), Vector(n)))
        if len(out) >= count: break
    return out

def feather(pile, p, n, L, W, root, tip, down=Vector((0, 0, -1)), tilt=0.022, n_len=4):
    t = down - n * down.dot(n)
    t = t.normalized() if t.length > 0.2 else (Vector((0, 1, 0)) - n * n.y).normalized()
    sd = n.cross(t).normalized(); p0 = p - n * 0.009
    pile.strip(lambda s: p0 + t * (L * s) + n * (tilt * s ** 1.3), lambda s: sd, L, W, n_len, jit(root), jit(tip), up=lambda s: n)

# ---------------- torso, neck, head core (feathers + vest go over it) ----------------
def torso(p):
    pelvis = S.ell(p, (0, 0.0, 0.50), (0.125, 0.085, 0.085))
    waist = S.ell(p, (0, -0.005, 0.60), (0.115, 0.082, 0.13))
    chest = S.ell(p, (0, -0.02, 0.715), (0.158, 0.10, 0.115))
    neck = S.capsule(p, (0, -0.025, 0.79), (0, -0.04, 0.865), 0.055, 0.048)
    head = S.ell(p, (0, -0.062, 0.93), (0.071, 0.09, 0.086))
    d = S.smin(pelvis, waist, 0.05); d = S.smin(d, chest, 0.05)
    d = S.smin(d, neck, 0.04); d = S.smin(d, head, 0.03)
    return d
body = field("ricky_body", torso, (-0.25, -0.2, 0.38), (0.25, 0.2, 1.05), 0.01, M["core"])

# ---------------- legs: feathered trousers over the thigh, western boots ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065
    def thigh(p, x=x):
        return S.capsule(p, (x, 0.0, 0.49), (x * 1.05, 0.005, 0.265), 0.062, 0.05)
    th = field(f"ricky_thigh_{n}", thigh, (x - 0.1, -0.1, 0.22), (x + 0.1, 0.1, 0.56), 0.008, M["core"])
    def boot(p, x=x):
        shaft = S.capsule(p, (x, 0.012, 0.285), (x, 0.012, 0.09), 0.048, 0.046)
        foot = S.capsule(p, (x, 0.0, 0.065), (x, -0.105, 0.042), 0.041, 0.032)
        toe = S.ell(p, (x, -0.125, 0.04), (0.038, 0.05, 0.03))
        heel = S.rbox(p, (x, 0.04, 0.03), (0.04, 0.035, 0.03), 0.008)
        d = S.smin(shaft, foot, 0.025); d = S.smin(d, toe, 0.02); d = S.smin(d, heel, 0.01)
        return S.smax(d, -p[2] + 0.0, 0.004)
    field(f"ricky_boot_{n}", boot, (x - 0.09, -0.2, 0.0), (x + 0.09, 0.1, 0.32), 0.008, M["boot"])
    rod(f"ricky_spur_{n}", (x, 0.062, 0.1), (x, 0.115, 0.098), 0.015, 0.004, M["brass"], 10)
    S.cylinder(f"ricky_rowel_{n}", (x, 0.118, 0.098), 0.021, 0.006, M["brass"], rot=(0, 90, 0))
    cap = S.sphere(f"ricky_toecap_{n}", (x, -0.138, 0.043), 0.036, M["brass"], scale=(0.9, 1.15, 0.8))
    # tall shaft stitching band
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.058, radius2=0.058, depth=0.012)
    band = S.link_bm(f"ricky_bootband_{n}", bm, M["brass"], bevel=0.002); band.location = (x, 0.012, 0.27)

# ---------------- arms: feathered sleeves, scaled three-fingered hands ----------------
for s, n in ((-1, "l"), (1, "r")):
    sh = Vector((s * 0.19, 0.0, 0.765)); el = Vector((s * 0.235, 0.005, 0.58)); wr = Vector((s * 0.245, -0.03, 0.41))
    def arm(p, sh=sh, el=el, wr=wr):
        u = S.capsule(p, tuple(sh), tuple(el), 0.05, 0.04)
        f = S.capsule(p, tuple(el), tuple(wr), 0.04, 0.03)
        return S.smin(u, f, 0.025)
    field(f"ricky_arm_{n}", arm, (min(sh.x, el.x) - 0.1, -0.1, 0.35), (max(sh.x, el.x) + 0.1, 0.1, 0.84), 0.009, M["core"])
    # hand: palm, three fingers, a thumb, small dark claws
    palm = S.sphere(f"ricky_palm_{n}", tuple(wr + Vector((0, -0.005, -0.03))), 0.034, M["skin"], scale=(1.0, 0.8, 1.15))
    for i, dx in enumerate((-0.022, 0.0, 0.022)):
        tip = wr + Vector((dx * 1.3, -0.012 - 0.004 * (1 - abs(dx) * 40), -0.135 + 0.01 * abs(dx) * 40))
        rod(f"ricky_finger_{n}{i}", wr + Vector((dx, 0, -0.045)), tip, 0.0125, 0.009, M["skin"], 8)
        rod(f"ricky_fclaw_{n}{i}", tip, tip + Vector((0, -0.01, -0.02)), 0.009, 0.0015, M["beak"], 6)
    th = wr + Vector((-s * 0.032, -0.03, -0.04))
    rod(f"ricky_thumb_{n}", wr + Vector((-s * 0.028, -0.01, -0.03)), th + Vector((0, -0.02, -0.03)), 0.012, 0.008, M["skin"], 8)

# ---------------- head: beak, comb, wattles, eyes ----------------
loft("ricky_beak_up", [(-0.128, 0.02, 0.017, 0.925), (-0.162, 0.0155, 0.0125, 0.92), (-0.19, 0.006, 0.006, 0.91), (-0.203, 0.0015, 0.0015, 0.9)], M["beak"], 12)
loft("ricky_beak_lo", [(-0.128, 0.015, 0.008, 0.905), (-0.16, 0.0105, 0.0065, 0.903), (-0.185, 0.0035, 0.0035, 0.897)], M["beak"], 12)
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    S.sphere(f"ricky_eye_{n}", (s * 0.054, -0.1, 0.947), 0.0185, M["eye"], scale=(0.55, 1, 1))
    S.sphere(f"ricky_pupil_{n}", (s * 0.0642, -0.103, 0.947), 0.0095, M["pupil"], scale=(0.4, 1, 1))
    S.sphere(f"ricky_wattle_{n}", (s * 0.011, -0.12, 0.88), 0.01, M["comb"], scale=(0.5, 0.8, 3.2))
    S.sphere(f"ricky_lobe_{n}", (s * 0.0695, -0.058, 0.912), 0.013, M["lobe"], scale=(0.35, 0.9, 1.2))
prof = [(-0.12, 0.985), (-0.113, 1.02), (-0.101, 1.01), (-0.093, 1.048), (-0.078, 1.022), (-0.067, 1.058),
        (-0.055, 1.02), (-0.045, 1.04), (-0.03, 0.992)]
bm = bmesh.new(); vs = [bm.verts.new((-0.009, y, z)) for y, z in prof]; f = bm.faces.new(vs)
ex = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0.018, 0, 0), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
comb = S.link_bm("ricky_comb", bm, M["comb"], bevel=0.004, segments=2); comb.modifiers.new("sub", "SUBSURF").levels = 2

# ---------------- bandana, belt, vest ----------------
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=28, radius1=0.063, radius2=0.057, depth=0.04)
bd = S.link_bm("ricky_bandana", bm, M["bandana"], bevel=0.003); bd.location = (0, -0.03, 0.805)
tri = bmesh.new()
a, b2, c = tri.verts.new((-0.045, -0.085, 0.795)), tri.verts.new((0.045, -0.085, 0.795)), tri.verts.new((0, -0.1, 0.725))
tri.faces.new((a, b2, c))
bmesh.ops.solidify(tri, geom=list(tri.faces), thickness=0.006)
tr = S.link_bm("ricky_bandana_tip", tri, M["bandana"], bevel=0.002)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.128, radius2=0.12, depth=0.035)
bmesh.ops.scale(bm, vec=(1.0, 0.78, 1.0), verts=bm.verts)
belt = S.link_bm("ricky_belt", bm, M["belt"], bevel=0.002); belt.location = (0, 0.0, 0.55)
buckle = S.cylinder("ricky_buckle", (0, -0.1, 0.55), 0.03, 0.01, M["brass"], rot=(90, 0, 0))
def vest(p):
    outer = S.ell(p, (0, -0.012, 0.66), (0.168, 0.108, 0.20))
    inner = S.ell(p, (0, -0.012, 0.66), (0.156, 0.096, 0.19))
    shell = S.smax(outer, -inner, 0.002)
    slit = S.rbox(p, (0, -0.15, 0.64), (0.03 + 0.18 * np.clip((p[2] - 0.5) / 0.3, 0, 1) * 0.35, 0.09, 0.3), 0.01)
    shell = S.smax(shell, -slit, 0.004)
    shell = S.smax(shell, p[2] - 0.80, 0.004); shell = S.smax(shell, 0.545 - p[2], 0.004)
    for sx in (-1, 1):
        shell = S.smax(shell, -S.capsule(p, (sx * 0.19, 0, 0.77), (sx * 0.235, 0, 0.58), 0.065, 0.055), 0.004)
    return shell
field("ricky_vest", vest, (-0.22, -0.16, 0.52), (0.22, 0.12, 0.83), 0.007, M["leather"])
star = S.cylinder("ricky_star", (0.07, -0.113, 0.72), 0.022, 0.006, M["brass"], rot=(90, 0, 0))

# ---------------- feathers ----------------
def russet(front): return ((0.30, 0.08, 0.03), (0.72, 0.30, 0.07) if front else (0.55, 0.17, 0.05))
chest = Pile("ricky_f_chest")
for p, n in sample(body, 420, lambda p, n: 0.56 < p[2] < 0.80 and p[1] < -0.045 and abs(p[0]) < 0.11, 0.032):
    r, t = (0.45, 0.20, 0.06), (0.95, 0.72, 0.38)
    feather(chest, p, n, 0.075, 0.026, r, t, tilt=0.02)
chest.finish()
hack = Pile("ricky_f_hackle")
for p, n in sample(body, 230, lambda p, n: 0.76 < p[2] < 0.88, 0.024, seed=9):
    feather(hack, p, n, 0.1, 0.017, (0.55, 0.28, 0.04), (0.96, 0.64, 0.10), tilt=0.03, n_len=5)
hack.finish()
cap = Pile("ricky_f_head")
for p, n in sample(body, 300, lambda p, n: 0.865 < p[2] < 1.0 and p[1] > -0.085 + 0.04 * max(0.0, 0.93 - p[2]) * 0, 0.017, seed=12):
    feather(cap, p, n, 0.032, 0.011, (0.40, 0.12, 0.04), (0.70, 0.34, 0.08), down=Vector((0, 1, -0.5)), tilt=0.006, n_len=3)
cap.finish()
for s, n in ((-1, "l"), (1, "r")):
    th = bpy.data.objects[f"ricky_thigh_{n}"]
    pile = Pile(f"ricky_f_pants_{n}")
    for p, nn in sample(th, 110, lambda p, nn: p[2] > 0.27, 0.034, seed=3 + (s > 0)):
        feather(pile, p, nn, 0.085, 0.03, (0.25, 0.07, 0.02), (0.55, 0.19, 0.05), tilt=0.02)
    pile.finish()
    arm = bpy.data.objects[f"ricky_arm_{n}"]
    pile = Pile(f"ricky_f_arm_{n}")
    for p, nn in sample(arm, 150, lambda p, nn: p[2] > 0.45, 0.03, seed=7 + (s > 0)):
        feather(pile, p, nn, 0.075, 0.024, (0.32, 0.09, 0.03), (0.68, 0.26, 0.07), tilt=0.022)
    # trailing wing feathers off the back of the forearm
    for k in range(7):
        t = k / 6
        base = Vector((s * 0.245, 0.03, 0.55 - 0.12 * t))
        ln = 0.11 + 0.12 * math.sin(math.pi * (0.15 + 0.7 * t)); ln = max(ln, 0.1)
        pile.strip(lambda u, base=base, ln=ln: base + Vector((s * 0.02 * u, 0.06 * u, -ln * u)),
                   lambda u: Vector((s, 0, 0)), ln, 0.022, 7, (0.2, 0.07, 0.03), (0.06, 0.06, 0.05),
                   up=lambda u: Vector((0, 1, 0)))
    pile.finish()

# tail: a fan of sickle feathers rising from behind the belt
tail = Pile("ricky_f_tail")
for i, (sp, ls, dr) in enumerate([(-1.0, 0.7, 0.6), (-0.7, 0.85, 0.9), (-0.4, 1.0, 1.1), (-0.15, 1.1, 1.3),
                                   (0.15, 1.1, 1.3), (0.4, 1.0, 1.1), (0.7, 0.85, 0.9), (1.0, 0.7, 0.6), (0.0, 0.95, 0.5)]):
    base = Vector((sp * 0.04, 0.075, 0.54)); L = 0.62 * ls
    def centre(u, base=base, sp=sp, L=L, dr=dr):
        a = u * L
        return Vector((base.x + sp * 1.1 * a * a, base.y + 0.45 * a + 0.5 * a * a, base.z + 1.35 * a - (0.9 + 0.5 * dr) * a * a))
    tail.strip(centre, lambda u: Vector((1, 0, 0)), L, 0.045 + 0.012 * ls, 14, (0.02, 0.05, 0.04),
               (0.06 + 0.03 * (i % 3), 0.50 - 0.07 * (i % 2), 0.30),
               profile=lambda u: (0.55 + 1.5 * u) * (1 - u ** 3), up=lambda u: Vector((0, 1, 0.2)).normalized())
tail.finish()

# ---------------- stage ----------------
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "floor"; fl.data.materials.append(S.mat("floor", "2a2420", 0.8))
if fl.name not in sc.collection.objects: sc.collection.objects.link(fl)
for nm, loc, en in (("key", (-1.5, -2, 2.2), 450), ("fill", (2, -1.5, 1.2), 120), ("rim", (0.5, 2, 1.8), 250)):
    li = bpy.data.lights.new(nm, "AREA"); li.energy = en; li.size = 1.5
    lo = bpy.data.objects.new(nm, li); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
sc.render.engine = "BLENDER_EEVEE"
dg = bpy.context.evaluated_depsgraph_get()
tris = sum(len(o.data.loop_triangles) if False else len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name != "floor")
zs = [(o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == "MESH" and o.name != "floor" for c in o.bound_box]
result = {"polys": tris, "height": round(max(zs) - min(zs), 3), "objects": len(sc.objects)}
