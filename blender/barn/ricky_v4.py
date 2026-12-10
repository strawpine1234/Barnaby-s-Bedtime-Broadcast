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

# ---------------- machinery materials and helpers ----------------
M["steel"] = S.mat("r_steel", "a3a9b1", 0.3, metal=1.0, noise=0.12, scale=420)
M["dark"] = S.mat("r_dark", "5a5f68", 0.5, metal=0.8)
M["rubber"] = S.mat("r_rubber", "0d0d0f", 0.7)
M["cable"] = S.mat("r_cable", "17171a", 0.5)
M["wire"] = S.mat("r_wire", "8a1010", 0.5)
JOINT_OF = {}
def A(joint, *obs):
    for o in obs:
        if o is not None: JOINT_OF[o.name] = joint
    return obs[0] if obs else None

def box(name, c, size, mat, rot=(0, 0, 0), bevel=0.0025):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = S.link_bm(name, bm, mat, smooth=False, bevel=bevel, segments=2)
    ob.location = c; ob.rotation_euler = [math.radians(a) for a in rot]; return ob

def torus(name, c, R, r, mat, rot=(0, 0, 0), seg=22, minor=6):
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rings.append([bm.verts.new(((R + r * math.cos(2 * math.pi * j / minor)) * math.cos(a), (R + r * math.cos(2 * math.pi * j / minor)) * math.sin(a), r * math.sin(2 * math.pi * j / minor))) for j in range(minor)])
    for i in range(seg):
        for j in range(minor):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % minor], rings[(i + 1) % seg][(j + 1) % minor], rings[(i + 1) % seg][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = S.link_bm(name, bm, mat); ob.location = c; ob.rotation_euler = [math.radians(a) for a in rot]; return ob

def tube(name, pts, r, mat, sides=6):
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        T = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(T.z) < 0.9 else Vector((1, 0, 0))
        N = T.cross(up).normalized(); B = T.cross(N).normalized()
        rings.append([bm.verts.new(p + (N * math.cos(2 * math.pi * k / sides) + B * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
    bmesh.ops.contextual_create(bm, geom=list(rings[0])); bmesh.ops.contextual_create(bm, geom=list(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.link_bm(name, bm, mat)

def spring(name, a, b, R, r, turns, mat):
    a, b = Vector(a), Vector(b); ax = (b - a); L = ax.length; ax = ax / L
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(up).normalized(); v = ax.cross(u).normalized(); n = int(turns * 8)
    pts = [a + ax * (L * i / n) + (u * math.cos(2 * math.pi * turns * i / n) + v * math.sin(2 * math.pi * turns * i / n)) * R for i in range(n + 1)]
    return tube(name, pts, r, mat, 4)

def ball(name, c, r, mat, scale=(1, 1, 1)):
    ob = S.sphere(name, c, r, mat, scale=scale)
    me = ob.data
    return ob

def seg(p, A_, B_, ra, rb, cut_a=0.0, cut_b=0.0):
    d = S.capsule(p, tuple(A_), tuple(B_), ra, rb)
    ax = B_ - A_; L = ax.length; ax = ax / L
    t = (p[0] - A_.x) * ax.x + (p[1] - A_.y) * ax.y + (p[2] - A_.z) * ax.z
    if cut_a: d = S.smax(d, cut_a - t, 0.004)
    if cut_b: d = S.smax(d, t - (L - cut_b), 0.004)
    return d

def paint_core(ob, face_on=True):
    me = ob.data
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    cols = []
    for lp in me.loops:
        x, y, z = me.vertices[lp.vertex_index].co
        face = (np.clip((-0.1 - y) / 0.02, 0, 1) * np.clip((z - 0.88) / 0.02, 0, 1) * np.clip((0.07 - abs(x)) / 0.03, 0, 1)) if face_on else 0.0
        c = np.array((0.26, 0.09, 0.04)) * (1 - face) + np.array((0.50, 0.05, 0.05)) * face
        cols.extend(lin(c))
    att.data.foreach_set("color", cols)

# ---------------- torso, neck stub and head are separate rigid parts ----------------
def torso_sdf(p):
    pelvis = S.ell(p, (0, 0.0, 0.50), (0.125, 0.085, 0.085))
    waist = S.ell(p, (0, -0.005, 0.60), (0.115, 0.082, 0.13))
    chest = S.ell(p, (0, -0.02, 0.715), (0.158, 0.10, 0.115))
    neck = S.capsule(p, (0, -0.025, 0.79), (0, -0.037, 0.835), 0.055, 0.05)
    d = S.smin(pelvis, waist, 0.05); d = S.smin(d, chest, 0.05); d = S.smin(d, neck, 0.04)
    return S.smax(d, p[2] - 0.835, 0.003)
torso = field("ricky_torso", torso_sdf, (-0.25, -0.2, 0.38), (0.25, 0.2, 0.86), 0.01, M["core"]); paint_core(torso, False)
def head_sdf(p):
    return S.smax(S.ell(p, (0, -0.062, 0.93), (0.071, 0.09, 0.086)), 0.868 - p[2], 0.004)
head = field("ricky_head", head_sdf, (-0.12, -0.2, 0.85), (0.12, 0.1, 1.05), 0.0055, M["core"]); paint_core(head, True)
A("ricky_neck", head)
# neck column: a steel post with gimbal rings, pistons, a servo box and cables
neckcol = rod("ricky_neckpost", (0, -0.037, 0.80), (0, -0.045, 0.885), 0.021, 0.021, M["steel"], 16)
A("ricky_neck", neckcol)
A("ricky_root", torus("ricky_gimbal_low", (0, -0.04, 0.835), 0.044, 0.0035, M["steel"]), box("ricky_neck_servo", (0, 0.006, 0.832), (0.034, 0.02, 0.028), M["dark"], bevel=0.0015))
A("ricky_neck", torus("ricky_gimbal_up", (0, -0.046, 0.87), 0.041, 0.0035, M["brass"], rot=(8, 0, 0)))
for s in (-1, 1):
    A("ricky_root", rod(f"ricky_neck_ram_{s}", (s * 0.028, -0.01, 0.83), (s * 0.03, -0.02, 0.862), 0.0045, 0.0045, M["dark"], 8))
    A("ricky_neck", rod(f"ricky_neck_rod_{s}", (s * 0.03, -0.02, 0.85), (s * 0.03, -0.03, 0.875), 0.003, 0.003, M["steel"], 8))
A("ricky_neck", tube("ricky_neck_cable", [(0.015, -0.06, 0.86), (0.035, -0.05, 0.85), (0.04, -0.03, 0.835), (0.02, -0.01, 0.825)], 0.004, M["cable"]))
A("ricky_root", torus("ricky_neck_lip", (0, -0.034, 0.828), 0.052, 0.004, M["steel"]))

# ---------------- legs: thigh (feathered), exposed knee, boot shaft, ankle, foot ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065; J = lambda name, n=n: f"ricky_{name}_{n}"
    def thigh(p, x=x):
        d = S.capsule(p, (x, 0.0, 0.49), (x * 1.03, 0.005, 0.36), 0.062, 0.053)
        return S.smax(d, 0.325 - p[2], 0.004)
    th = field(f"ricky_thighcore_{n}", thigh, (x - 0.1, -0.1, 0.30), (x + 0.1, 0.1, 0.56), 0.008, M["core"]); paint_core(th, False); A(J("thigh"), th)
    def shin(p, x=x):
        d = S.capsule(p, (x, 0.012, 0.285), (x, 0.012, 0.13), 0.049, 0.047)
        return S.smax(S.smax(d, p[2] - 0.262, 0.003), 0.122 - p[2], 0.003)
    sh_ = field(f"ricky_shincore_{n}", shin, (x - 0.09, -0.07, 0.10), (x + 0.09, 0.1, 0.29), 0.006, M["boot"]); A(J("shin"), sh_)
    def foot(p, x=x):
        fo = S.capsule(p, (x, 0.0, 0.065), (x, -0.105, 0.042), 0.041, 0.032)
        toe = S.ell(p, (x, -0.125, 0.04), (0.038, 0.05, 0.03))
        heel = S.rbox(p, (x, 0.04, 0.03), (0.04, 0.035, 0.03), 0.008)
        ank = S.ell(p, (x, 0.012, 0.095), (0.047, 0.052, 0.04))
        d = S.smin(fo, toe, 0.02); d = S.smin(d, heel, 0.01); d = S.smin(d, ank, 0.015)
        return S.smax(S.smax(d, -p[2], 0.004), p[2] - 0.122, 0.003)
    ft = field(f"ricky_footcore_{n}", foot, (x - 0.09, -0.2, 0.0), (x + 0.09, 0.1, 0.13), 0.006, M["boot"]); A(J("foot"), ft)
    A(J("foot"), rod(J("spur"), (x, 0.062, 0.075), (x, 0.115, 0.07), 0.015, 0.004, M["brass"], 10),
      S.cylinder(J("rowel"), (x, 0.118, 0.07), 0.021, 0.006, M["brass"], rot=(0, 90, 0)),
      S.sphere(J("toecap"), (x, -0.138, 0.043), 0.036, M["brass"], scale=(0.9, 1.15, 0.8)))
    # knee: clevis plates on the thigh, an axle and two steel rods on the shin, a ram, a spring, cables
    kz = 0.2935
    for sx in (-1, 1):
        A(J("thigh"), box(J(f"knee_plate{sx}"), (x + sx * 0.056, 0.005, kz + 0.006), (0.0035, 0.042, 0.062), M["steel"], bevel=0.0012))
        A(J("shin"), S.sphere(J(f"knee_bolt{sx}"), (x + sx * 0.0585, 0.005, kz), 0.0065, M["brass"], scale=(0.4, 1, 1)))
    A(J("shin"), rod(J("knee_axle"), (x - 0.056, 0.005, kz), (x + 0.056, 0.005, kz), 0.0055, 0.0055, M["steel"], 10))
    for sx in (-1, 1):
        A(J("shin"), rod(J(f"knee_rod{sx}"), (x + sx * 0.022, 0.03, 0.264), (x + sx * 0.022, 0.03, 0.322), 0.0035, 0.0035, M["steel"], 8))
        A(J("thigh"), rod(J(f"knee_ram{sx}"), (x + sx * 0.022, -0.04, 0.35), (x + sx * 0.022, -0.04, 0.31), 0.0085, 0.0085, M["dark"], 10))
        A(J("shin"), rod(J(f"knee_piston{sx}"), (x + sx * 0.022, -0.04, 0.318), (x + sx * 0.022, -0.04, 0.265), 0.0045, 0.0045, M["steel"], 8))
    A(J("shin"), spring(J("knee_spring"), (x, 0.045, 0.264), (x, 0.045, 0.322), 0.011, 0.0022, 5, M["dark"]))
    A(J("shin"), tube(J("knee_cable"), [(x - 0.03, 0.025, 0.322), (x - 0.045, 0.03, 0.30), (x - 0.04, 0.03, 0.285), (x - 0.03, 0.02, 0.264)], 0.003, M["cable"]),
      tube(J("knee_wire"), [(x + 0.03, 0.02, 0.322), (x + 0.048, 0.025, 0.30), (x + 0.043, 0.025, 0.285), (x + 0.03, 0.015, 0.264)], 0.0025, M["wire"]))
    A(J("shin"), torus(J("boot_collar"), (x, 0.012, 0.262), 0.052, 0.0038, M["brass"]), torus(J("ankle_ring"), (x, 0.012, 0.122), 0.052, 0.0035, M["steel"]))
    A(J("shin"), rod(J("ankle_pin"), (x - 0.056, 0.012, 0.122), (x + 0.054, 0.012, 0.122), 0.0045, 0.0045, M["steel"], 8))
    # hip: ball housing on the pelvis, collar on the thigh
    A("ricky_root", S.sphere(J("hip_ball"), (x, 0.0, 0.5), 0.04, M["steel"]))
    A(J("thigh"), torus(J("hip_collar"), (x, 0.0, 0.485), 0.058, 0.004, M["steel"]))

# ---------------- arms: upper arm, exposed elbow, forearm, wrist, hand ----------------
for s, n in ((-1, "l"), (1, "r")):
    Sh = Vector((s * 0.19, 0.0, 0.765)); E = Vector((s * 0.235, 0.005, 0.58)); W = Vector((s * 0.245, -0.03, 0.41))
    J = lambda name, n=n: f"ricky_{name}_{n}"
    up_ = field(J("upperarm"), lambda p, Sh=Sh, E=E: seg(p, Sh, E, 0.05, 0.041, cut_b=0.032), (min(Sh.x, E.x) - 0.1, -0.1, 0.5), (max(Sh.x, E.x) + 0.1, 0.1, 0.84), 0.007, M["core"]); paint_core(up_, False); A(J("arm"), up_)
    fo_ = field(J("forearm"), lambda p, E=E, W=W: seg(p, E, W, 0.041, 0.031, cut_a=0.032, cut_b=0.02), (min(E.x, W.x) - 0.1, -0.1, 0.35), (max(E.x, W.x) + 0.1, 0.1, 0.6), 0.007, M["core"]); paint_core(fo_, False); A(J("fore"), fo_)
    # shoulder
    A("ricky_root", S.sphere(J("shoulder_ball"), tuple(Sh), 0.042, M["steel"]), box(J("shoulder_bracket"), (Sh.x - s * 0.04, 0, Sh.z), (0.03, 0.04, 0.04), M["dark"], bevel=0.0015))
    A(J("arm"), torus(J("shoulder_collar"), (Sh.x + s * 0.004, 0, Sh.z - 0.045), 0.05, 0.004, M["steel"]))
    # elbow
    for sx in (-1, 1):
        A(J("arm"), box(J(f"elbow_plate{sx}"), (E.x + sx * 0.046, E.y, E.z + 0.006), (0.0035, 0.042, 0.062), M["steel"], bevel=0.0012))
        A(J("fore"), S.sphere(J(f"elbow_bolt{sx}"), (E.x + sx * 0.0485, E.y, E.z), 0.0065, M["brass"], scale=(0.4, 1, 1)))
        A(J("fore"), rod(J(f"elbow_rod{sx}"), (E.x + sx * 0.018, E.y + 0.025, E.z - 0.034), (E.x + sx * 0.018, E.y + 0.025, E.z + 0.034), 0.0035, 0.0035, M["steel"], 8))
    A(J("fore"), rod(J("elbow_axle"), (E.x - 0.048, E.y, E.z), (E.x + 0.048, E.y, E.z), 0.0055, 0.0055, M["steel"], 10))
    A(J("arm"), rod(J("elbow_ram"), (E.x, E.y - 0.045, E.z + 0.05), (E.x, E.y - 0.045, E.z + 0.012), 0.0082, 0.0082, M["dark"], 10))
    A(J("fore"), rod(J("elbow_piston"), (E.x, E.y - 0.045, E.z + 0.02), (E.x, E.y - 0.045, E.z - 0.034), 0.0042, 0.0042, M["steel"], 8))
    A(J("fore"), spring(J("elbow_spring"), (E.x, E.y + 0.045, E.z - 0.034), (E.x, E.y + 0.045, E.z + 0.034), 0.0105, 0.0022, 5, M["dark"]))
    A(J("fore"), tube(J("elbow_cable"), [(E.x - 0.025, E.y + 0.02, E.z + 0.034), (E.x - 0.04, E.y + 0.025, E.z + 0.012), (E.x - 0.04, E.y + 0.025, E.z - 0.012), (E.x - 0.025, E.y + 0.02, E.z - 0.034)], 0.003, M["cable"]))
    A(J("fore"), torus(J("elbow_collar"), (E.x, E.y, E.z - 0.03), 0.043, 0.0038, M["brass"]))
    # wrist and hand
    A(J("fore"), torus(J("wrist_cuff"), (W.x, W.y + 0.0, W.z + 0.012), 0.033, 0.0035, M["steel"]), S.sphere(J("wrist_ball"), (W.x, W.y, W.z - 0.004), 0.017, M["steel"]))
    A(J("hand"), S.sphere(J("palm"), tuple(W + Vector((0, -0.005, -0.03))), 0.034, M["skin"], scale=(1.0, 0.8, 1.15)))
    for i, dx in enumerate((-0.022, 0.0, 0.022)):
        tip = W + Vector((dx * 1.3, -0.012 - 0.004 * (1 - abs(dx) * 40), -0.135 + 0.01 * abs(dx) * 40))
        A(J("hand"), rod(J(f"finger{i}"), W + Vector((dx, 0, -0.045)), tip, 0.0125, 0.009, M["skin"], 8), rod(J(f"fclaw{i}"), tip, tip + Vector((0, -0.01, -0.02)), 0.009, 0.0015, M["beak"], 6))
    th_ = W + Vector((-s * 0.032, -0.03, -0.04))
    A(J("hand"), rod(J("thumb"), W + Vector((-s * 0.028, -0.01, -0.03)), th_ + Vector((0, -0.02, -0.03)), 0.012, 0.008, M["skin"], 8))
    A(J("hand"), tube(J("tendon"), [(W.x - 0.01, W.y + 0.02, W.z + 0.0), (W.x - 0.012, W.y + 0.032, W.z - 0.04), (W.x - 0.01, W.y + 0.03, W.z - 0.08)], 0.0028, M["cable"]))

# tail pivot: a servo box and a pin
A("ricky_root", box("ricky_tail_servo", (0, 0.062, 0.545), (0.07, 0.034, 0.03), M["dark"], bevel=0.0015))
A("ricky_tail", rod("ricky_tail_pin", (-0.045, 0.08, 0.545), (0.045, 0.08, 0.545), 0.0055, 0.0055, M["steel"], 8))


# ---------------- head: beak, comb, wattles, eyes ----------------
loft("ricky_beak_up", [(-0.125, 0.026, 0.021, 0.925), (-0.17, 0.0205, 0.0155, 0.921), (-0.215, 0.008, 0.0075, 0.908), (-0.235, 0.002, 0.002, 0.895)], M["beak"], 12)
loft("ricky_beak_lo", [(-0.125, 0.02, 0.011, 0.903), (-0.17, 0.0145, 0.008, 0.9), (-0.21, 0.005, 0.0045, 0.892)], M["beak"], 12)
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    S.sphere(f"ricky_eye_white_{n}", (s * 0.054, -0.1, 0.947), 0.0225, M["lobe"], scale=(0.55, 1, 1))
    S.sphere(f"ricky_eye_{n}", (s * 0.0625, -0.1005, 0.947), 0.0155, M["eye"], scale=(0.5, 1, 1))
    S.sphere(f"ricky_pupil_{n}", (s * 0.069, -0.1015, 0.947), 0.008, M["pupil"], scale=(0.4, 1, 1))
    S.sphere(f"ricky_eyelid_{n}", (s * 0.056, -0.1, 0.9665), 0.0245, M["comb"], scale=(0.62, 1, 0.45))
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
# ---------------- feathers on their rigid parts ----------------
def fin(P, joint): return A(joint, P.finish())
neckc = lambda z: (0.0, -0.035)
P = Pile("ricky_f_chest", "copper")
for p, n in ring_points(torso, lambda z: (0, -0.012), 0.57, 0.80, 0.03, 0.03, accept=lambda p, n: abs(p[0]) < 0.075 and p[1] < -0.05):
    feather(P, p, n, 0.085, 0.024, tilt=0.02)
for p, n in ring_points(torso, lambda z: (0, 0.0), 0.43, 0.545, 0.03, 0.032):
    feather(P, p, n, 0.08, 0.026, tilt=0.02)
fin(P, "ricky_root")
P = Pile("ricky_f_hackle", "gold")
for p, n in ring_points(torso, neckc, 0.775, 0.83, 0.022, 0.021):
    feather(P, p, n, 0.115, 0.0125, tilt=0.034, n_len=5, yaw=0.1)
fin(P, "ricky_root")
P = Pile("ricky_f_collar", "gold")
for p, n in ring_points(neckcol, lambda z: (0, -0.041), 0.835, 0.885, 0.025, 0.02):
    feather(P, p, n, 0.07, 0.011, tilt=0.025, n_len=4, yaw=0.1)
fin(P, "ricky_neck")
P = Pile("ricky_f_throat", "russet")
for p, n in ring_points(head, lambda z: (0, -0.062), 0.872, 0.905, 0.02, 0.019, accept=lambda p, n: p[1] > -0.1 or p[2] < 0.89):
    feather(P, p, n, 0.05, 0.0135, tilt=0.016, n_len=3, yaw=0.1)
fin(P, "ricky_neck")
P = Pile("ricky_f_saddle", "russet")
for p, n in ring_points(torso, lambda z: (0, 0.0), 0.47, 0.60, 0.03, 0.034, accept=lambda p, n: p[1] > 0.02):
    feather(P, p, n, 0.095, 0.028, tilt=0.022)
fin(P, "ricky_root")
for s_, nm in ((-1, "l"), (1, "r")):
    x = s_ * 0.065
    P = Pile(f"ricky_f_pants_{nm}", "russet")
    for p, n in ring_points(bpy.data.objects[f"ricky_thighcore_{nm}"], lambda z, x=x: (x * (1 + 0.03 * (0.49 - z) / 0.14), 0.002 + 0.003 * (0.49 - z) / 0.14), 0.405, 0.49, 0.03, 0.03):
        feather(P, p, n, 0.08, 0.027, tilt=0.02)
    fin(P, f"ricky_thigh_{nm}")
    Sh, E, W = Vector((s_ * 0.19, 0, 0.765)), Vector((s_ * 0.235, 0.005, 0.58)), Vector((s_ * 0.245, -0.03, 0.41))
    def ax(z, a_, b_):
        q = a_.lerp(b_, (a_.z - z) / (a_.z - b_.z)); return (q.x, q.y)
    P = Pile(f"ricky_f_sleeve_{nm}", "russet")
    for p, n in ring_points(bpy.data.objects[f"ricky_upperarm_{nm}"], lambda z: ax(z, Sh, E), 0.70, 0.80, 0.029, 0.027):
        feather(P, p, n, 0.075, 0.023, tilt=0.02)
    fin(P, f"ricky_arm_{nm}")
    P = Pile(f"ricky_f_forearm_{nm}", "russet")
    for p, n in ring_points(bpy.data.objects[f"ricky_forearm_{nm}"], lambda z: ax(z, E, W), 0.45, 0.515, 0.029, 0.026):
        feather(P, p, n, 0.07, 0.022, tilt=0.02)
    fin(P, f"ricky_fore_{nm}")
    P = Pile(f"ricky_f_flight_{nm}", "wing")
    for k in range(8):
        t = k / 7
        base = Vector((s_ * (0.25 + 0.012 * t), 0.035, 0.54 - 0.1 * t))
        ln = 0.14 + 0.13 * math.sin(math.pi * (0.1 + 0.8 * t))
        P.strip(lambda u, base=base, ln=ln: base + Vector((s_ * 0.025 * u, 0.045 * u, -ln * u)), lambda u: Vector((s_, 0, 0)), 0.022, 7, tint(0.08), up=lambda u: Vector((0, 1, 0)), cup=0.004)
    fin(P, f"ricky_fore_{nm}")
    P = Pile(f"ricky_f_shoulder_{nm}", "russet")
    for ring, (r_, up2) in enumerate(((0.012, 0.062), (0.03, 0.052), (0.046, 0.03))):
        for k in range(6 + 2 * ring):
            ph = 2 * math.pi * (k + 0.5 * ring) / (6 + 2 * ring)
            p = Vector((s_ * 0.195 + math.cos(ph) * r_, math.sin(ph) * r_, 0.74 + up2))
            n = Vector((math.cos(ph) * (0.35 + 0.4 * ring), math.sin(ph) * (0.35 + 0.4 * ring), 0.9 - 0.3 * ring)).normalized()
            feather(P, p, n, 0.07, 0.022, down=Vector((s_ * 0.5 * (ring + 1), 0, -1)), tilt=0.02)
    fin(P, f"ricky_arm_{nm}")

P = Pile("ricky_f_tail", "tail")
spec = [(-1.0, 0.72, 0.6), (-0.7, 0.86, 0.9), (-0.4, 1.0, 1.1), (-0.15, 1.1, 1.3), (0.15, 1.1, 1.3), (0.4, 1.0, 1.1), (0.7, 0.86, 0.9), (1.0, 0.72, 0.6), (0.0, 0.95, 0.5)]
for i, (sp, ls, dr) in enumerate(spec):
    base = Vector((sp * 0.04, 0.075, 0.54 + 0.012 * (i % 2))); L = 0.62 * ls
    def centre(u, base=base, sp=sp, L=L, dr=dr):
        a = u * L
        return Vector((base.x + sp * 1.1 * a * a, base.y + 0.45 * a + 0.5 * a * a, base.z + 1.35 * a - (0.9 + 0.5 * dr) * a * a))
    P.strip(centre, lambda u, sp=sp: Vector((math.cos(sp * 0.5), 0, 0)), 0.048 + 0.012 * ls, 14, tint(0.05),
            profile=lambda u: (0.45 + 1.7 * u) * (1 - u ** 3) if u < 0.999 else 0.0, up=lambda u: Vector((0, 1, 0.2)).normalized(), cup=0.012)
fin(P, "ricky_tail")

# head parts ride the neck, the lower beak rides the jaw
for o in list(sc.objects):
    if o.name.startswith(("ricky_beak_up", "ricky_eye", "ricky_pupil", "ricky_wattle", "ricky_lobe", "ricky_comb")): JOINT_OF[o.name] = "ricky_neck"
    if o.name == "ricky_beak_lo": JOINT_OF[o.name] = "ricky_jaw"

# ---------------- chunky proportions: bake a wider, shorter stance into every part ----------------
from mathutils import Matrix
DX, DY, DZ = 1.12, 1.12, 0.92
D = Matrix.Diagonal((DX, DY, DZ, 1.0))
for ob in list(sc.objects):
    if ob.type == "MESH" and ob.name.startswith("ricky_"):
        ob.data.transform(ob.matrix_world); ob.data.transform(D); ob.matrix_world = Matrix.Identity(4)
# ---------------- rig: empties named like the project's other characters ----------------
root = bpy.data.objects.new("ricky_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"ricky_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = (loc[0] * DX, loc[1] * DY, loc[2] * DZ)
    bpy.context.view_layer.update()
    e.parent = JT[parent]; e.matrix_parent_inverse = JT[parent].matrix_world.inverted(); JT[name] = e
    bpy.context.view_layer.update()
joint("ricky_neck", (0, -0.04, 0.85), "ricky_root")
joint("ricky_jaw", (0, -0.13, 0.907), "ricky_neck")
joint("ricky_tail", (0, 0.075, 0.545), "ricky_root")
for s_, nm in ((-1, "l"), (1, "r")):
    x = s_ * 0.065
    joint(f"ricky_arm_{nm}", (s_ * 0.19, 0, 0.765), "ricky_root")
    joint(f"ricky_fore_{nm}", (s_ * 0.235, 0.005, 0.58), f"ricky_arm_{nm}")
    joint(f"ricky_hand_{nm}", (s_ * 0.245, -0.03, 0.41), f"ricky_fore_{nm}")
    joint(f"ricky_thigh_{nm}", (x, 0, 0.5), "ricky_root")
    joint(f"ricky_shin_{nm}", (x * 1.03, 0.005, 0.294), f"ricky_thigh_{nm}")
    joint(f"ricky_foot_{nm}", (x, 0.012, 0.122), f"ricky_shin_{nm}")
bpy.context.view_layer.update()
for ob in list(sc.objects):
    if ob.type != "MESH" or not ob.name.startswith("ricky_"): continue
    j = JT[JOINT_OF.get(ob.name, "ricky_root")]
    ob.parent = j; ob.matrix_parent_inverse = j.matrix_world.inverted()

HEAD_SCALE = 1.35
JT["ricky_neck"].scale = (HEAD_SCALE,) * 3
def pose(**kw):
    """pose(arm_l=(forward, out, 0), fore_l=(bend,), thigh_l=(forward, out), shin_l=(bend,), neck=(nod, tilt, turn), jaw=(open,)) in radians."""
    for e in JT.values():
        if e.name != "ricky_root": e.rotation_euler = (0, 0, 0)
    for k, v in kw.items():
        side = k[-2:] if k[-2:] in ("_l", "_r") else ""
        sg = -1 if side == "_l" else 1
        e = JT["ricky_" + k]
        if k.startswith("arm"): e.rotation_euler = (-v[0], -sg * v[1], 0)
        elif k.startswith("fore"): e.rotation_euler = (-v[0], 0, 0)
        elif k.startswith("hand"): e.rotation_euler = (-v[0], 0, sg * (v[1] if len(v) > 1 else 0))
        elif k.startswith("thigh"): e.rotation_euler = (-v[0], 0, sg * (v[1] if len(v) > 1 else 0))
        elif k.startswith("shin"): e.rotation_euler = (v[0], 0, 0)
        elif k.startswith("foot"): e.rotation_euler = (-v[0], 0, 0)
        elif k == "neck": e.rotation_euler = (v[0], v[1], v[2])
        elif k == "jaw": e.rotation_euler = (v[0], 0, 0)
        elif k == "tail": e.rotation_euler = (v[0], 0, 0)
    bpy.context.view_layer.update()

# ---------------- keep every part light ----------------
def tris(m): return sum(len(p.vertices) - 2 for p in m.polygons)
RULES = [("ricky_torso", 2600), ("ricky_head", 1600), ("ricky_thighcore_", 520), ("ricky_shincore_", 520), ("ricky_footcore_", 800), ("ricky_upperarm_", 450), ("ricky_forearm_", 450),
         ("ricky_vest", 3000), ("ricky_comb", 1200), ("palm", 160), ("toecap", 120), ("eye", 220), ("pupil", 60), ("wattle", 60), ("lobe", 50),
         ("ball", 160), ("bolt", 40)]
def lighten():
    for o in list(sc.objects):
        if o.type != "MESH" or o.name.startswith("ricky_f_"): continue
        tgt = next((v for k, v in RULES if k in o.name and (k.startswith("ricky_") and o.name.startswith(k) or not k.startswith("ricky_"))), None)
        if not tgt: continue
        dg = bpy.context.evaluated_depsgraph_get(); cur = tris(o.evaluated_get(dg).to_mesh())
        if cur <= tgt: continue
        d = o.modifiers.new("dec", "DECIMATE"); d.ratio = tgt / cur
        dg = bpy.context.evaluated_depsgraph_get()
        new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data
        o.modifiers.clear(); o.data = new
        for p in new.polygons: p.use_smooth = True
        bpy.data.meshes.remove(old)
lighten()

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
