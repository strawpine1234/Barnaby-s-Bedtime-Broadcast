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
TEX = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/"
def load(name):
    img = bpy.data.images.get(name + ".png") or bpy.data.images.load(TEX + name + ".png")
    return img

def tmat(name, tex, scale, rough=0.6, metal=0.0, bump=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = load(tex); im.projection = "BOX"; im.projection_blend = 0.25
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    nt.links.new(im.outputs["Color"], bs.inputs["Base Color"])
    bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = bump; bm_.inputs["Distance"].default_value = 0.004
    nt.links.new(im.outputs["Color"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    return m

def fmat(name, tex):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = load(tex)
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    nt.links.new(im.outputs["Color"], mx.inputs[6]); nt.links.new(vc.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"], bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value = 0.55
    for k in ("Specular IOR Level", "Specular"):
        if k in bs.inputs: bs.inputs[k].default_value = 0.25
    if "Sheen Weight" in bs.inputs: bs.inputs["Sheen Weight"].default_value = 0.0
    m.use_backface_culling = False
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
    return m

def vmat(name, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    return m

M = {
 "core": vmat("r_core", 0.75),
 "skin": tmat("r_skin", "t_scales", 18, 0.45, bump=0.6),
 "beak": S.mat("r_beak", "dca02a", 0.3, noise=0.15, scale=500),
 "comb": S.mat("r_comb", "a30e17", 0.4, noise=0.7, scale=450),
 "eye": S.mat("r_eye", "e8a317", 0.08),
 "pupil": S.mat("r_pupil", "050505", 0.05),
 "lobe": S.mat("r_lobe", "e8e0d0", 0.5),
 "brass": S.mat("r_brass", "c9973b", 0.28, metal=1.0, noise=0.1, scale=300),
 "leather": tmat("r_leather", "t_leather", 9, 0.5, bump=0.5),
 "boot": tmat("r_boot", "t_boot", 8, 0.38, bump=0.45),
 "bandana": tmat("r_bandana", "t_bandana", 9, 0.85, bump=0.2),
 "belt": tmat("r_belt", "t_belt", 8, 0.5),
}
FM = {k: fmat("r_feather_" + k, "f_" + k) for k in ("russet", "copper", "gold", "tail", "wing")}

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

from mathutils.bvhtree import BVHTree
class Pile:
    """Feathers of one kind, one mesh. Each feather: a pointed strip, three vertices a row, UV on the strip."""
    def __init__(self, name, kind):
        self.name, self.kind, self.bm = name, kind, bmesh.new()
        self.layer = self.bm.loops.layers.color.new("Col"); self.uvl = self.bm.loops.layers.uv.new("UVMap")
        self.vc, self.uv = {}, {}
    def strip(self, centre, side, width, n_len, tint=(1, 1, 1), profile=None, up=None, cup=0.006):
        rows = []
        for i in range(n_len + 1):
            sv = i / n_len
            p = centre(sv)
            w = width * (profile(sv) if profile else (4 * sv * (1 - sv) ** 1.0 * 1.0 + 0.1 if sv < 0.999 else 0.0))
            sd = side(sv); nr = up(sv) if up else Vector((0, 0, 1))
            lo, hi = (p - sd * w - nr * cup * 0.5, p + sd * w - nr * cup * 0.5)
            row = [self.bm.verts.new(lo), self.bm.verts.new(p + nr * cup * 0.5), self.bm.verts.new(hi)]
            for j, uu in enumerate((0.0, 0.5, 1.0)):
                self.uv[row[j]] = (uu, sv); self.vc[row[j]] = tint
            rows.append(row)
        for r0, r1 in zip(rows, rows[1:]):
            for a in range(2):
                vs = [r0[a], r0[a + 1], r1[a + 1], r1[a]]
                nrm = (vs[1].co - vs[0].co).cross(vs[3].co - vs[0].co)
                ref = up(0.5) if up else Vector((0, 0, 1))
                if nrm.dot(ref) < 0: vs.reverse()
                try: self.bm.faces.new(vs)
                except ValueError: pass
    def finish(self):
        bm = self.bm
        for f in bm.faces:
            f.smooth = True
            for l in f.loops:
                l[self.layer] = lin(self.vc[l.vert]); l[self.uvl].uv = self.uv[l.vert]
        me = bpy.data.meshes.new(self.name); bm.to_mesh(me); bm.free(); me.materials.append(FM[self.kind])
        ob = bpy.data.objects.new(self.name, me); sc.collection.objects.link(ob)
        return ob

def tint(a=0.12):
    f = 1 - rnd.uniform(0, a)
    return (f, f * (1 - rnd.uniform(0, a * 0.4)), f * (1 - rnd.uniform(0, a * 0.8)))

def ring_points(obj, centre_fn, z0, z1, dz, spacing, accept=None, arc=None, pad=0.0):
    """Feather roots in staggered rows around a part: cast rays inward at each height and angle."""
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(obj, dg)
    out, row, z = [], 0, z1
    while z >= z0 - 1e-6:
        cx, cy = centre_fn(z)
        per = 0.0; prev = None
        for k in range(48):
            th = 2 * math.pi * k / 48
            dr = Vector((math.sin(th), -math.cos(th), 0))
            h = tree.ray_cast(Vector((cx, cy, z)) + dr * 0.6, -dr)
            if h[0] is None: prev = None; continue
            if prev is not None: per += (h[0] - prev).length
            prev = h[0]
        n = max(6, int(per / spacing))
        for k in range(n):
            th = 2 * math.pi * (k + 0.5 * (row % 2)) / n
            if arc and not (arc[0] <= (th if th <= math.pi else th - 2 * math.pi) <= arc[1]): continue
            dr = Vector((math.sin(th), -math.cos(th), 0))
            h = tree.ray_cast(Vector((cx, cy, z)) + dr * 0.6, -dr)
            if h[0] is None: continue
            p, nn = h[0], h[1]
            if accept and not accept(p, nn): continue
            out.append((Vector(p), Vector(nn)))
        z -= dz; row += 1
    return out

def feather(pile, p, n, L, W, down=Vector((0, 0, -1)), tilt=0.022, n_len=4, yaw=0.14, bend=0.0):
    t = down - n * down.dot(n)
    t = t.normalized() if t.length > 0.2 else (Vector((0, 1, 0)) - n * n.y).normalized()
    ang = rnd.uniform(-yaw, yaw)
    t = (t * math.cos(ang) + n.cross(t) * math.sin(ang)).normalized()
    sd = n.cross(t).normalized(); p0 = p - n * 0.01
    L = L * rnd.uniform(0.9, 1.15)
    pile.strip(lambda s: p0 + t * (L * s) + n * (tilt * s ** 1.4 + bend * s * s), lambda s: sd, W * rnd.uniform(0.92, 1.1), n_len,
               tint(), up=lambda s: n)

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
def paint_core(ob, face_on=True):
    me = ob.data
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    cols = []
    for lp in me.loops:
        x, y, z = me.vertices[lp.vertex_index].co
        face = (np.clip((-0.1 - y) / 0.02, 0, 1) * np.clip((z - 0.88) / 0.02, 0, 1) * np.clip((0.07 - abs(x)) / 0.03, 0, 1)) if face_on else 0.0
        c = np.array((0.26, 0.09, 0.04)) * (1 - face) + np.array((0.50, 0.05, 0.05)) * face
        c = lin(c)
        cols.extend(c)
    att.data.foreach_set("color", cols)
paint_core(body)

# ---------------- legs: feathered trousers over the thigh, western boots ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065
    def thigh(p, x=x):
        return S.capsule(p, (x, 0.0, 0.49), (x * 1.05, 0.005, 0.265), 0.062, 0.05)
    th = field(f"ricky_thigh_{n}", thigh, (x - 0.1, -0.1, 0.22), (x + 0.1, 0.1, 0.56), 0.008, M["core"]); paint_core(th, False)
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
    paint_core(field(f"ricky_arm_{n}", arm, (min(sh.x, el.x) - 0.1, -0.1, 0.35), (max(sh.x, el.x) + 0.1, 0.1, 0.84), 0.009, M["core"]), False)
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

# ---------------- feathers: staggered rows, tips down, each row over the next ----------------
neckc = lambda z: (0.0, -0.035)
# chest: copper breast showing in the vest's V, and the belly under the belt
P = Pile("ricky_f_chest", "copper")
for p, n in ring_points(body, lambda z: (0, -0.012), 0.57, 0.80, 0.03, 0.03, accept=lambda p, n: abs(p[0]) < 0.075 and p[1] < -0.05):
    feather(P, p, n, 0.085, 0.024, tilt=0.02)
for p, n in ring_points(body, lambda z: (0, 0.0), 0.43, 0.545, 0.03, 0.032):
    feather(P, p, n, 0.08, 0.026, tilt=0.02)
P.finish()
# hackle: long narrow gold feathers draped over the shoulders like a cape, then a shorter collar
P = Pile("ricky_f_hackle", "gold")
for p, n in ring_points(body, neckc, 0.775, 0.855, 0.022, 0.021):
    feather(P, p, n, 0.115, 0.0125, tilt=0.034, n_len=5, yaw=0.1)
for p, n in ring_points(body, neckc, 0.835, 0.885, 0.025, 0.02):
    feather(P, p, n, 0.07, 0.011, tilt=0.025, n_len=4, yaw=0.1)
P.finish()
# neck: short russet feathers up the throat, and tufts over the shoulder caps
P = Pile("ricky_f_neck", "russet")
for p, n in ring_points(body, neckc, 0.80, 0.905, 0.02, 0.019, accept=lambda p, n: p[1] > -0.1 or p[2] < 0.86):
    feather(P, p, n, 0.055, 0.0135, tilt=0.016, n_len=3, yaw=0.1)
P.finish()
P = Pile("ricky_f_shoulder", "russet")
for s_ in (-1, 1):
    for ring, (r_, up_) in enumerate(((0.012, 0.062), (0.03, 0.052), (0.046, 0.03))):
        for k in range(6 + 2 * ring):
            ph = 2 * math.pi * (k + 0.5 * ring) / (6 + 2 * ring)
            p = Vector((s_ * 0.195 + math.cos(ph) * r_, math.sin(ph) * r_, 0.74 + up_))
            n = Vector((math.cos(ph) * (0.35 + 0.4 * ring), math.sin(ph) * (0.35 + 0.4 * ring), 0.9 - 0.3 * ring)).normalized()
            feather(P, p, n, 0.07, 0.022, down=Vector((s_ * 0.5 * (ring + 1), 0, -1)), tilt=0.02)
P.finish()
# saddle: gold-russet feathers hanging off the back over the rump
P = Pile("ricky_f_saddle", "russet")
for p, n in ring_points(body, lambda z: (0, 0.0), 0.47, 0.60, 0.03, 0.034, accept=lambda p, n: p[1] > 0.02):
    feather(P, p, n, 0.095, 0.028, tilt=0.022)
P.finish()
# pants and sleeves
for s_, nm in ((-1, "l"), (1, "r")):
    th = bpy.data.objects[f"ricky_thigh_{nm}"]; x = s_ * 0.065
    P = Pile(f"ricky_f_pants_{nm}", "russet")
    for p, n in ring_points(th, lambda z, x=x: (x * (1 + 0.05 * (0.49 - z) / 0.22), 0.0), 0.275, 0.49, 0.03, 0.03):
        feather(P, p, n, 0.085, 0.027, tilt=0.02)
    P.finish()
    arm = bpy.data.objects[f"ricky_arm_{nm}"]
    sh, el, wr = Vector((s_ * 0.19, 0, 0.765)), Vector((s_ * 0.235, 0.005, 0.58)), Vector((s_ * 0.245, -0.03, 0.41))
    def ac(z, sh=sh, el=el, wr=wr):
        a_, b_ = (sh, el) if z > el.z else (el, wr)
        t_ = (a_.z - z) / (a_.z - b_.z); q = a_.lerp(b_, t_); return (q.x, q.y)
    P = Pile(f"ricky_f_sleeve_{nm}", "russet")
    for p, n in ring_points(arm, ac, 0.46, 0.80, 0.029, 0.027):
        feather(P, p, n, 0.075, 0.023, tilt=0.02)
    P.finish()
    # flight feathers trailing off the back of the forearm
    P = Pile(f"ricky_f_flight_{nm}", "wing")
    for k in range(8):
        t = k / 7
        base = Vector((s_ * (0.25 + 0.012 * t), 0.035, 0.58 - 0.13 * t))
        ln = 0.15 + 0.13 * math.sin(math.pi * (0.1 + 0.8 * t))
        P.strip(lambda u, base=base, ln=ln: base + Vector((s_ * 0.025 * u, 0.045 * u, -ln * u)), lambda u: Vector((0, 1, 0)).cross(Vector((0, 0, -1))) * s_ * -1 if False else Vector((s_, 0, 0)),
                0.022, 7, tint(0.08), up=lambda u: Vector((0, 1, 0)), cup=0.004)
    P.finish()

# tail: sickle feathers in two tiers, with short coverts at the base
P = Pile("ricky_f_tail", "tail")
spec = [(-1.0, 0.72, 0.6), (-0.7, 0.86, 0.9), (-0.4, 1.0, 1.1), (-0.15, 1.1, 1.3), (0.15, 1.1, 1.3), (0.4, 1.0, 1.1), (0.7, 0.86, 0.9), (1.0, 0.72, 0.6), (0.0, 0.95, 0.5)]
for i, (sp, ls, dr) in enumerate(spec):
    base = Vector((sp * 0.04, 0.075, 0.54 + 0.012 * (i % 2))); L = 0.62 * ls
    def centre(u, base=base, sp=sp, L=L, dr=dr):
        a = u * L
        return Vector((base.x + sp * 1.1 * a * a, base.y + 0.45 * a + 0.5 * a * a, base.z + 1.35 * a - (0.9 + 0.5 * dr) * a * a))
    P.strip(centre, lambda u, sp=sp: Vector((math.cos(sp * 0.5), math.sin(sp * 0.5) * 0.0, 0)), 0.048 + 0.012 * ls, 14, tint(0.05),
            profile=lambda u: (0.45 + 1.7 * u) * (1 - u ** 3) if u < 0.999 else 0.0, up=lambda u: Vector((0, 1, 0.2)).normalized(), cup=0.012)
P.finish()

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
