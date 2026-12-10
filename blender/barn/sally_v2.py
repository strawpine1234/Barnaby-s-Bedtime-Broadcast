"""Sally the Sow, second pass: styled after the pink Pigpatch reference (bare pink body, pale belly patch, brown thigh plates,
big round mismatched eyes, red cheeks, small snout, upright ears, bare pig feet). The gingham version is sally_v1.py.
Same build as ricky_v6.py: rigid parts on named joint empties, exposed endoskeleton ball joints.
Run inside the open Blender after sally_tex.py: exec(open(...).read()). Builds scene SALLY from scratch."""
import sys, math, random
sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

sc = bpy.data.scenes.get("SALLY") or bpy.data.scenes.new("SALLY")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith(("s_", "sfloor"))]:
    bpy.data.materials.remove(m)
rnd = random.Random(23)

def lin(c): return tuple(max(0.0, v) ** 2.2 for v in c) + (1.0,)

# ---------------- materials ----------------
TEX = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/"
def load(name):
    return bpy.data.images.get(name + ".png") or bpy.data.images.load(TEX + name + ".png")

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

M = {
 "skin": tmat("s_skin", "t_pig", 14, 0.5, bump=0.5),
 "dress": tmat("s_dress", "t_gingham", 6, 0.85, bump=0.35),
 "cotton": tmat("s_cotton", "t_cotton", 8, 0.85, bump=0.3),
 "shoe": tmat("s_shoe", "t_shoe", 8, 0.22, bump=0.3),
 "snout": S.mat("s_snout", "f8a8bf", 0.35, noise=0.25, scale=500),
 "brown": S.mat("s_brown", "8b5127", 0.5, noise=0.35, scale=500),
 "belly": S.mat("s_belly", "f7b3c8", 0.4, noise=0.2, scale=500),
 "socket": S.mat("s_socket", "17090c", 0.3),
 "mouthred": S.mat("s_mouthred", "3a0d12", 0.5),
 "tongue": S.mat("s_tongue", "d94a63", 0.4),
 "nostril": S.mat("s_nostril", "6a2c2e", 0.3),
 "blush": S.mat("s_blush", "e23548", 0.45),
 "sclera": S.mat("s_sclera", "f4efe6", 0.15),
 "iris": S.mat("s_iris", "5a3416", 0.1),
 "iris_b": S.mat("s_iris_b", "3a86d0", 0.1),
 "iris_g": S.mat("s_iris_g", "3fae5c", 0.1),
 "pupil": S.mat("s_pupil", "050505", 0.05),
 "lash": S.mat("s_lash", "1a0f0c", 0.4),
 "hair": tmat("s_hair", "t_hair", 22, 0.4, bump=0.6),
 "mouth": S.mat("s_mouth", "7a2a30", 0.4),
 "nail": S.mat("s_nail", "5a4030", 0.4),
 "brass": S.mat("s_brass", "c9973b", 0.28, metal=1.0, noise=0.1, scale=300),
 "pin": S.mat("s_pin", "f2ece0", 0.3),
 "pinred": S.mat("s_pinred", "b01820", 0.35),
 "steel": S.mat("s_steel", "a3a9b1", 0.3, metal=1.0, noise=0.12, scale=420),
 "dark": S.mat("s_dark", "5a5f68", 0.5, metal=0.8),
 "rubber": S.mat("s_rubber", "0d0d0f", 0.7),
 "cable": S.mat("s_cable", "17171a", 0.5),
 "wire": S.mat("s_wire", "8a1010", 0.5),
 "bone": S.mat("s_bone", "5b6068", 0.36, metal=0.95, noise=0.25, scale=650),
}

# ---------------- helpers (as in ricky_v6) ----------------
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
    return S.mesh_from_field(name, fn, lo, hi, voxel, [mat])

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

def torus_dir(name, c, R, r, mat, d):
    ob = torus(name, c, R, r, mat)
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
    return ob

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

def ball(name, c, r, mat, scale=(1, 1, 1)):
    return S.sphere(name, c, r, mat, scale=scale)

def seg(p, A_, B_, ra, rb, cut_a=0.0, cut_b=0.0):
    d = S.capsule(p, tuple(A_), tuple(B_), ra, rb)
    ax = B_ - A_; L = ax.length; ax = ax / L
    t = (p[0] - A_.x) * ax.x + (p[1] - A_.y) * ax.y + (p[2] - A_.z) * ax.z
    if cut_a: d = S.smax(d, cut_a - t, 0.004)
    if cut_b: d = S.smax(d, t - (L - cut_b), 0.004)
    return d

def skel_joint(pre, c, up_end, dn_end, ru, rd, rb, jup, jdn, sleeves=True, wires=True, pin_len=None):
    """A ball-and-socket endoskeleton joint; up_end / dn_end are the centres of the two cut faces it joins."""
    c, ue, de = Vector(c), Vector(up_end), Vector(dn_end)
    ud, dd = (ue - c).normalized(), (de - c).normalized()
    X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
    A(jup, ball(pre + "_ball", tuple(c), rb, M["bone"]))
    A(jup, rod(pre + "_cup_up", tuple(ue), tuple(c + ud * rb * 0.5), ru * 0.92, rb * 0.82, M["bone"], 16))
    A(jdn, rod(pre + "_cup_dn", tuple(de), tuple(c + dd * rb * 0.5), rd * 0.92, rb * 0.82, M["bone"], 16))
    A(jup, torus_dir(pre + "_rim_up", tuple(ue - ud * 0.002), ru * 0.93, 0.0028, M["steel"], ud))
    A(jdn, torus_dir(pre + "_rim_dn", tuple(de - dd * 0.002), rd * 0.93, 0.0028, M["steel"], dd))
    pl = pin_len if pin_len else rb * 1.0 + 0.012
    A(jdn, rod(pre + "_pin", tuple(c - X * pl), tuple(c + X * pl), 0.004, 0.004, M["steel"], 8))
    for sx in (-1, 1):
        A(jdn, S.sphere(pre + f"_bolt{sx}", tuple(c + X * sx * pl), 0.0055, M["steel"], scale=(0.5, 1, 1)))
    if sleeves:
        for sx in (-1, 1):
            A(jdn, tube(pre + f"_sleeve{sx}", [ue - ud * 0.012 + X * sx * (rb + 0.006) + Y * 0.008, c + X * sx * (rb + 0.012) + Y * 0.012, de - dd * 0.012 + X * sx * (rb + 0.006) + Y * 0.008], 0.0048, M["rubber"], 6))
    if wires:
        A(jdn, tube(pre + "_cable", [ue - ud * 0.01 - X * 0.012 + Y * rb, c - X * 0.02 + Y * (rb + 0.014) + ud * 0.008, c - X * 0.016 + Y * (rb + 0.012) + dd * 0.01, de - dd * 0.01 - X * 0.012 + Y * rb], 0.0028, M["cable"]),
          tube(pre + "_wire", [ue - ud * 0.01 + X * 0.012 - Y * rb, c + X * 0.022 - Y * (rb + 0.012) + ud * 0.006, c + X * 0.018 - Y * (rb + 0.01) + dd * 0.01, de - dd * 0.01 + X * 0.012 - Y * rb], 0.0024, M["wire"]))

def bow(name, c, size, mat, joint, spin=0.0, flat=0.45):
    """A ribbon bow: two loops, a knot and two short tails, built from small ellipsoids."""
    obs = []
    for sx in (-1, 1):
        o = S.sphere(f"{name}_loop{sx}", (c[0] + sx * size * 0.9, c[1], c[2]), size, mat, scale=(1.0, flat, 0.62))
        o.rotation_euler = (0, math.radians(sx * -14), 0); obs.append(o)
        t = S.sphere(f"{name}_tail{sx}", (c[0] + sx * size * 0.3, c[1], c[2] - size * 0.95), size * 0.38, mat, scale=(0.4, flat * 0.8, 1.5))
        t.rotation_euler = (0, math.radians(sx * 14), 0); obs.append(t)
    obs.append(S.sphere(f"{name}_knot", tuple(c), size * 0.4, mat, scale=(1.0, flat * 1.2, 0.9)))
    A(joint, *obs)
    return obs

# ---------------- torso, neck stub and head are separate rigid parts ----------------
def torso_sdf(p):
    pelvis = S.ell(p, (0, 0.0, 0.50), (0.172, 0.118, 0.095))
    waist = S.ell(p, (0, -0.005, 0.60), (0.148, 0.108, 0.13))
    chest = S.ell(p, (0, -0.02, 0.715), (0.172, 0.112, 0.115))
    neck = S.capsule(p, (0, -0.025, 0.79), (0, -0.037, 0.835), 0.055, 0.05)
    d = S.smin(pelvis, waist, 0.05); d = S.smin(d, chest, 0.05); d = S.smin(d, neck, 0.04)
    return S.smax(d, p[2] - 0.835, 0.003)
torso = field("sally_torso", torso_sdf, (-0.25, -0.2, 0.38), (0.25, 0.2, 0.86), 0.01, M["skin"])

def head_sdf(p):
    skull = S.ell(p, (0, -0.05, 0.932), (0.118, 0.102, 0.088))
    cheek = S.smin(S.ell(p, (-0.062, -0.085, 0.9), (0.056, 0.055, 0.05)), S.ell(p, (0.062, -0.085, 0.9), (0.056, 0.055, 0.05)), 0.02)
    snout = S.capsule(p, (0, -0.112, 0.9), (0, -0.165, 0.898), 0.047, 0.043)
    d = S.smin(skull, cheek, 0.03); d = S.smin(d, snout, 0.025)
    d = S.smax(d, -0.188 - p[1], 0.004)                  # the snout ends in a flat disc
    return S.smax(d, 0.868 - p[2], 0.004)
head = field("sally_head", head_sdf, (-0.16, -0.25, 0.85), (0.16, 0.1, 1.06), 0.0055, M["skin"])
A("sally_neck", head)
neckcol = rod("sally_neckpost", (0, -0.037, 0.80), (0, -0.045, 0.94), 0.021, 0.021, M["steel"], 16)
A("sally_neck", neckcol)
skel_joint("sally_neck", (0, -0.042, 0.897), (0, -0.042, 0.923), (0, -0.042, 0.845), 0.05, 0.05, 0.03, "sally_neck", "sally_root", pin_len=0.04)

# ---------------- legs: thigh under the skirt, ball knee, white sock, red shoe ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065; J = lambda name, n=n: f"sally_{name}_{n}"
    def thigh(p, x=x):
        d = S.capsule(p, (x, 0.0, 0.49), (x * 1.03, 0.005, 0.36), 0.066, 0.056)
        return S.smax(d, 0.325 - p[2], 0.004)
    th = field(f"sally_thighcore_{n}", thigh, (x - 0.1, -0.1, 0.30), (x + 0.1, 0.1, 0.56), 0.008, M["brown"]); A(J("thigh"), th)
    def shin(p, x=x):
        d = S.capsule(p, (x, 0.012, 0.285), (x, 0.012, 0.13), 0.05, 0.048)
        return S.smax(S.smax(d, p[2] - 0.262, 0.003), 0.122 - p[2], 0.003)
    sh_ = field(f"sally_shincore_{n}", shin, (x - 0.09, -0.07, 0.10), (x + 0.09, 0.1, 0.29), 0.006, M["skin"]); A(J("shin"), sh_)
    def foot(p, x=x):
        fo = S.capsule(p, (x, 0.0, 0.062), (x, -0.095, 0.044), 0.043, 0.036)
        toe = S.ell(p, (x, -0.118, 0.042), (0.04, 0.048, 0.032))
        heel = S.rbox(p, (x, 0.038, 0.032), (0.04, 0.033, 0.03), 0.008)
        ank = S.ell(p, (x, 0.012, 0.095), (0.048, 0.052, 0.04))
        d = S.smin(fo, toe, 0.02); d = S.smin(d, heel, 0.01); d = S.smin(d, ank, 0.015)
        return S.smax(S.smax(d, -p[2], 0.004), p[2] - 0.122, 0.003)
    ft = field(f"sally_footcore_{n}", foot, (x - 0.09, -0.2, 0.0), (x + 0.09, 0.1, 0.13), 0.006, M["skin"]); A(J("foot"), ft)
    skel_joint(f"sally_knee_{n}", (x * 1.03, 0.005, 0.2935), (x * 1.03, 0.005, 0.325), (x * 1.03, 0.005, 0.262), 0.055, 0.051, 0.028, J("thigh"), J("shin"), pin_len=0.04)
    # lace cuff on the sock, ankle ring and pin on the shoe
    A(J("shin"), torus(J("ankle_ring"), (x, 0.012, 0.122), 0.052, 0.0035, M["bone"]))
    A(J("shin"), rod(J("ankle_pin"), (x - 0.056, 0.012, 0.122), (x + 0.054, 0.012, 0.122), 0.0045, 0.0045, M["bone"], 8))
    # bare pig foot: three round toes with dark claws
    for k, dx in enumerate((-0.021, 0.0, 0.021)):
        c0 = (x + dx, -0.135, 0.036); c1 = (x + dx * 1.25, -0.168, 0.03)
        A(J("foot"), rod(J(f"toe{k}"), (x + dx * 0.9, -0.11, 0.04), c1, 0.0165, 0.0145, M["skin"], 10),
          S.sphere(J(f"toetip{k}"), c1, 0.0155, M["skin"]), rod(J(f"claw{k}"), c1, (c1[0], c1[1] - 0.014, c1[2] - 0.004), 0.009, 0.004, M["nail"], 6))
    # hip: ball housing on the pelvis, collar on the thigh
    A("sally_root", S.sphere(J("hip_ball"), (x, 0.0, 0.5), 0.04, M["bone"]))
    A(J("thigh"), torus(J("hip_collar"), (x, 0.0, 0.485), 0.06, 0.004, M["bone"]))

# ---------------- arms: puff sleeve, bare upper arm, ball elbow, forearm, hand ----------------
for s, n in ((-1, "l"), (1, "r")):
    Sh = Vector((s * 0.215, 0.0, 0.765)); E = Vector((s * 0.268, 0.005, 0.58)); W = Vector((s * 0.276, -0.03, 0.41))
    J = lambda name, n=n: f"sally_{name}_{n}"
    up_ = field(J("upperarm"), lambda p, Sh=Sh, E=E: seg(p, Sh, E, 0.053, 0.043, cut_b=0.032), (min(Sh.x, E.x) - 0.1, -0.1, 0.5), (max(Sh.x, E.x) + 0.1, 0.1, 0.84), 0.007, M["skin"]); A(J("arm"), up_)
    fo_ = field(J("forearm"), lambda p, E=E, W=W: seg(p, E, W, 0.043, 0.033, cut_a=0.032, cut_b=0.02), (min(E.x, W.x) - 0.1, -0.1, 0.35), (max(E.x, W.x) + 0.1, 0.1, 0.6), 0.007, M["skin"]); A(J("fore"), fo_)
    A("sally_root", S.sphere(J("shoulder_ball"), tuple(Sh), 0.044, M["bone"]), box(J("shoulder_bracket"), (Sh.x - s * 0.04, 0, Sh.z), (0.03, 0.04, 0.04), M["dark"], bevel=0.0015))
    au_, af_ = (E - Sh).normalized(), (W - E).normalized()
    skel_joint(f"sally_elbow_{n}", tuple(E), tuple(E - au_ * 0.032), tuple(E + af_ * 0.032), 0.043, 0.042, 0.024, J("arm"), J("fore"), pin_len=0.034)
    A(J("fore"), rod(J("wrist_cup"), tuple(W - af_ * 0.02), tuple(W - af_ * 0.004), 0.033, 0.021, M["bone"], 14), torus_dir(J("wrist_rim"), tuple(W - af_ * 0.018), 0.031, 0.003, M["steel"], af_), S.sphere(J("wrist_ball"), tuple(W + af_ * 0.004), 0.02, M["bone"]))
    # relaxed hand: the palm faces the thigh, the fingers curl in toward the body and the thumb points forward
    A(J("hand"), S.sphere(J("palm"), tuple(W + Vector((0, -0.005, -0.032))), 0.036, M["skin"], scale=(0.8, 1.0, 1.15)))
    for i, dy in enumerate((-0.021, 0.0, 0.021)):
        tip = W + Vector((-s * (0.014 + 0.004 * (1 - abs(dy) * 40)), dy * 1.2 - 0.005, -0.118 + 0.01 * abs(dy) * 40))
        A(J("hand"), rod(J(f"finger{i}"), W + Vector((0, dy - 0.005, -0.045)), tip, 0.0145, 0.011, M["skin"], 8), rod(J(f"fnail{i}"), tip, tip + Vector((-s * 0.006, 0, -0.014)), 0.0105, 0.006, M["nail"], 6))
    A(J("hand"), rod(J("thumb"), W + Vector((0, -0.03, -0.028)), W + Vector((-s * 0.004, -0.064, -0.06)), 0.0135, 0.01, M["skin"], 8))
    A(J("hand"), tube(J("tendon"), [(W.x - 0.01, W.y + 0.02, W.z + 0.0), (W.x - 0.012, W.y + 0.032, W.z - 0.04), (W.x - 0.01, W.y + 0.03, W.z - 0.08)], 0.0028, M["cable"]))

# tail pivot: a servo box and a pin
A("sally_root", box("sally_tail_servo", (0, 0.07, 0.545), (0.07, 0.034, 0.03), M["bone"], bevel=0.0015))
A("sally_tail", rod("sally_tail_pin", (-0.045, 0.088, 0.545), (0.045, 0.088, 0.545), 0.0055, 0.0055, M["steel"], 8))
# a curly pig tail poking out below the apron bow
pts = []
for i in range(30):
    a = i * 0.34; R = 0.075 * (1 - i / 42)
    pts.append((0.0, 0.13 + 0.07 * (i / 30) + R * math.sin(a), 0.54 + R * (1 - math.cos(a)) * 0.9 + 0.005 * i))
A("sally_tail", tube("sally_curltail", pts, 0.0135, M["skin"], 8))

# ---------------- head: ears, eyes, snout, bow ----------------
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    ear = S.sphere(f"sally_ear_{n}", (s * 0.088, -0.02, 1.0), 0.047, M["skin"], scale=(0.22, 0.85, 1.0))
    ear.rotation_euler = (math.radians(-6), math.radians(s * 30), math.radians(s * -26)); A("sally_neck", ear)
    inner = S.sphere(f"sally_earin_{n}", (s * 0.09, -0.032, 1.0), 0.035, M["snout"], scale=(0.16, 0.7, 0.88))
    inner.rotation_euler = ear.rotation_euler; A("sally_neck", inner)
    A("sally_neck", S.sphere(f"sally_socket_{n}", (s * 0.05, -0.124, 0.953), 0.0335, M["socket"], scale=(1.0, 0.5, 1.0)),
      S.sphere(f"sally_eye_{n}", (s * 0.05, -0.131, 0.953), 0.0285, M["sclera"], scale=(1.0, 0.5, 1.0)),
      S.sphere(f"sally_iris_{n}", (s * 0.05, -0.1415, 0.953), 0.0185, M["iris_b"] if s < 0 else M["iris_g"], scale=(1.0, 0.4, 1.0)),
      S.sphere(f"sally_pupil_{n}", (s * 0.05, -0.1455, 0.953), 0.0095, M["pupil"], scale=(1.0, 0.4, 1.0)),
      S.sphere(f"sally_glint_{n}", (s * 0.0445, -0.1475, 0.96), 0.0042, M["sclera"], scale=(1.0, 0.4, 1.0)),
      S.sphere(f"sally_blush_{n}", (s * 0.077, -0.116, 0.9), 0.036, M["blush"], scale=(1.0, 0.25, 1.0)),
      S.sphere(f"sally_nostril_{n}", (s * 0.0145, -0.1945, 0.9), 0.0098, M["nostril"], scale=(0.7, 0.4, 1.3)))
A("sally_neck", torus_dir("sally_snout_rim", (0, -0.178, 0.899), 0.0385, 0.0065, M["snout"], (0, 1, 0)))
A("sally_neck", S.sphere("sally_snout_tip", (0, -0.184, 0.899), 0.0405, M["snout"], scale=(1.0, 0.3, 0.95)))
# ---------------- jaw: a hinged lower jaw bowl, dark mouth lining, tongue, two rows of teeth, hinge rods and wires ----------------
JC = (0.0, -0.115, 0.83)
def jaw_outer(p): return S.ell(p, JC, (0.082, 0.086, 0.034))
def jaw_cavity(p): return S.ell(p, (JC[0], JC[1], JC[2] + 0.016), (0.072, 0.076, 0.034))
def jaw_bowl(p):
    d = S.smax(jaw_outer(p), -jaw_cavity(p), 0.003)
    d = S.smax(d, p[2] - 0.852, 0.002)                          # the rim
    return S.smax(d, -(p[1] + 0.2) , 0.003)
jaw = field("sally_jaw_bowl", jaw_bowl, (-0.12, -0.2, 0.76), (0.12, 0.03, 0.87), 0.0035, M["skin"]); A("sally_jaw", jaw)
def jaw_lining(p):
    d = S.smax(jaw_cavity(p), -(S.ell(p, (JC[0], JC[1], JC[2] + 0.016), (0.066, 0.07, 0.028))), 0.002)
    return S.smax(d, p[2] - 0.849, 0.002)
A("sally_jaw", field("sally_jaw_lining", jaw_lining, (-0.1, -0.2, 0.78), (0.1, 0.0, 0.86), 0.0035, M["mouthred"]))
A("sally_jaw", S.sphere("sally_tongue", (0, -0.115, 0.845), 0.055, M["tongue"], scale=(0.62, 0.95, 0.3)))
A("sally_neck", S.sphere("sally_palate", (0, -0.1, 0.8705), 0.082, M["mouthred"], scale=(1.0, 1.0, 0.1)))
for k in range(7):                                                 # lower teeth along the rim of the jaw
    a = math.radians(-66 + 22 * k)
    tt = S.sphere(f"sally_ltooth_{k}", (0.066 * math.sin(a), -0.115 - 0.072 * math.cos(a), 0.859), 0.0082, M["sclera"], scale=(0.75, 0.6, 1.5)); tt.rotation_euler = (0, 0, a); A("sally_jaw", tt)
for k in range(7):                                                 # upper teeth hang from the head
    a = math.radians(-63 + 21 * k)
    tt = S.sphere(f"sally_utooth_{k}", (0.07 * math.sin(a), -0.115 - 0.072 * math.cos(a), 0.862), 0.0088, M["sclera"], scale=(0.75, 0.6, 1.5)); tt.rotation_euler = (0, 0, a); A("sally_neck", tt)
for s in (-1, 1):
    n_ = "l" if s < 0 else "r"
    A("sally_neck", S.sphere(f"sally_hinge_{n_}", (s * 0.088, -0.04, 0.862), 0.0125, M["steel"], scale=(0.6, 1.0, 1.0)))
    A("sally_jaw", rod(f"sally_hingerod_{n_}", (s * 0.088, -0.04, 0.862), (s * 0.079, -0.07, 0.836), 0.0065, 0.0065, M["dark"], 8),
      tube(f"sally_jawwire_{n_}", [(s * 0.064, -0.084, 0.884), (s * 0.075, -0.088, 0.868), (s * 0.07, -0.094, 0.852), (s * 0.066, -0.108, 0.85)], 0.0032, M["cable"], 5),
      S.sphere(f"sally_jawbolt_{n_}", (s * 0.064, -0.084, 0.884), 0.0075, M["steel"]))

# ---------------- a bigger head, like the reference: scale every head part about the neck joint ----------------
HS = 1.38; PV = Vector((0, -0.042, 0.865))
for o in list(sc.objects):
    if o.type == "MESH" and JOINT_OF.get(o.name) in ("sally_neck", "sally_jaw") and not o.name.startswith(("sally_neck_", "sally_neckpost")):
        o.location = PV + (Vector(o.location) - PV) * HS
        o.scale = Vector(o.scale) * HS
        o.location.z += 0.055                                # lifts the head clear of the shoulders

# ---------------- pale belly patch, belly button, brown shorts ----------------
A("sally_root", S.sphere("sally_belly", (0, -0.1, 0.64), 0.125, M["belly"], scale=(1.0, 0.3, 1.15)),
  S.sphere("sally_navel", (0, -0.128, 0.58), 0.008, M["skin"], scale=(1.0, 0.5, 1.0)))
def shorts(p):
    outer = S.ell(p, (0, 0.0, 0.50), (0.18, 0.127, 0.104)); inner = S.ell(p, (0, 0.0, 0.50), (0.172, 0.118, 0.095))
    d = S.smax(outer, -inner, 0.002)
    return S.smax(S.smax(d, p[2] - 0.55, 0.004), 0.42 - p[2], 0.004)
field("sally_shorts", shorts, (-0.2, -0.16, 0.4), (0.2, 0.16, 0.58), 0.006, M["brown"])
A("sally_root", box("sally_belt", (0, 0.0, 0.552), (0.01, 0.01, 0.01), M["brown"], bevel=0.001))

# ---------------- rig: empties named like the project's other characters ----------------
root = bpy.data.objects.new("sally_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"sally_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = loc
    bpy.context.view_layer.update()
    e.parent = JT[parent]; e.matrix_parent_inverse = JT[parent].matrix_world.inverted(); JT[name] = e
    bpy.context.view_layer.update()
joint("sally_neck", (0, -0.04, 0.905), "sally_root")
joint("sally_jaw", (0, -0.12, 0.94), "sally_neck")
joint("sally_tail", (0, 0.075, 0.545), "sally_root")
for s_, nm in ((-1, "l"), (1, "r")):
    x = s_ * 0.065
    joint(f"sally_arm_{nm}", (s_ * 0.215, 0, 0.765), "sally_root")
    joint(f"sally_fore_{nm}", (s_ * 0.268, 0.005, 0.58), f"sally_arm_{nm}")
    joint(f"sally_hand_{nm}", (s_ * 0.276, -0.03, 0.41), f"sally_fore_{nm}")
    joint(f"sally_thigh_{nm}", (x, 0, 0.5), "sally_root")
    joint(f"sally_shin_{nm}", (x * 1.03, 0.005, 0.294), f"sally_thigh_{nm}")
    joint(f"sally_foot_{nm}", (x, 0.012, 0.122), f"sally_shin_{nm}")
bpy.context.view_layer.update()
for ob in list(sc.objects):
    if ob.type != "MESH" or not ob.name.startswith("sally_"): continue
    j = JT[JOINT_OF.get(ob.name, "sally_root")]
    ob.parent = j; ob.matrix_parent_inverse = j.matrix_world.inverted()

def pose(**kw):
    """pose(arm_l=(forward, out, 0), fore_l=(bend,), thigh_l=(forward, out), shin_l=(bend,), neck=(nod, tilt, turn), jaw=(open,)) in radians."""
    for e in JT.values():
        if e.name != "sally_root": e.rotation_euler = (0, 0, 0)
    for k, v in kw.items():
        side = k[-2:] if k[-2:] in ("_l", "_r") else ""
        sg = -1 if side == "_l" else 1
        e = JT["sally_" + k]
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
RULES = [("sally_jaw_", 8000), ("tooth", 500), ("sally_shorts", 9000), ("sally_torso", 2600), ("sally_head", 2200), ("sally_dress", 4200), ("sally_apron", 2400), ("sally_thighcore_", 520), ("sally_shincore_", 520),
         ("sally_footcore_", 800), ("sally_upperarm_", 450), ("sally_forearm_", 450), ("palm", 500), ("eye", 700), ("pupil", 300), ("iris", 500), ("sally_belly", 2500),
         ("sally_hair", 2200), ("ear", 900), ("ball", 400), ("bolt", 120)]
def lighten():
    for o in list(sc.objects):
        if o.type != "MESH": continue
        tgt = next((v for k, v in RULES if k in o.name and (k.startswith("sally_") and o.name.startswith(k) or not k.startswith("sally_"))), None)
        dg = bpy.context.evaluated_depsgraph_get(); cur = tris(o.evaluated_get(dg).to_mesh())
        if not tgt:
            if cur <= 700: continue
            tgt = 700                    # every small sphere (bolts, glints, bows...) comes in at 5k otherwise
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
fl = bpy.context.object; fl.name = "floor"; fl.data.materials.append(S.mat("sfloor", "2a2420", 0.8))
if fl.name not in sc.collection.objects: sc.collection.objects.link(fl)
for nm, loc, en in (("key", (-1.5, -2, 2.2), 450), ("fill", (2, -1.5, 1.2), 120), ("rim", (0.5, 2, 1.8), 250)):
    li = bpy.data.lights.new(nm, "AREA"); li.energy = en; li.size = 1.5
    lo = bpy.data.objects.new(nm, li); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
sc.render.engine = "BLENDER_EEVEE"
zs = [(o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == "MESH" and o.name != "floor" for c in o.bound_box]
result = {"polys": sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name != "floor"), "height": round(max(zs) - min(zs), 3), "objects": len(sc.objects)}
