"""Sally the Sow as a bipedal humanoid pig in a gingham dress, about 3.6 ft (1.1 m with ears and bow).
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
 "snout": S.mat("s_snout", "f0a9a1", 0.35, noise=0.25, scale=500),
 "nostril": S.mat("s_nostril", "6a2c2e", 0.3),
 "blush": S.mat("s_blush", "e87878", 0.5),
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
    pelvis = S.ell(p, (0, 0.0, 0.50), (0.125, 0.09, 0.09))
    waist = S.ell(p, (0, -0.005, 0.60), (0.092, 0.074, 0.13))
    chest = S.ell(p, (0, -0.02, 0.715), (0.133, 0.094, 0.115))
    neck = S.capsule(p, (0, -0.025, 0.79), (0, -0.037, 0.835), 0.055, 0.05)
    d = S.smin(pelvis, waist, 0.05); d = S.smin(d, chest, 0.05); d = S.smin(d, neck, 0.04)
    return S.smax(d, p[2] - 0.835, 0.003)
torso = field("sally_torso", torso_sdf, (-0.25, -0.2, 0.38), (0.25, 0.2, 0.86), 0.01, M["skin"])

def head_sdf(p):
    skull = S.ell(p, (0, -0.05, 0.935), (0.108, 0.10, 0.095))
    cheek = S.smin(S.ell(p, (-0.052, -0.085, 0.905), (0.05, 0.05, 0.045)), S.ell(p, (0.052, -0.085, 0.905), (0.05, 0.05, 0.045)), 0.02)
    snout = S.capsule(p, (0, -0.118, 0.913), (0, -0.182, 0.91), 0.058, 0.05)
    d = S.smin(skull, cheek, 0.03); d = S.smin(d, snout, 0.025)
    d = S.smax(d, -0.208 - p[1], 0.004)                  # the snout ends in a flat disc
    for sx in (-1, 1):                                   # a deep socket for each removable eye
        d = S.smax(d, -S.ell(p, (sx * 0.05, -0.138, 0.952), (0.031, 0.034, 0.031)), 0.003)
    return S.smax(d, 0.868 - p[2], 0.004)
head = field("sally_head", head_sdf, (-0.16, -0.25, 0.85), (0.16, 0.1, 1.06), 0.0055, M["skin"])
A("sally_neck", head)
# the jaw: its own hollow bowl under the head, hinged at each side (the head is lifted by HU after the rig is built)
def jaw_sdf(p):
    d = S.smin(S.ell(p, (0, -0.07, 0.884), (0.094, 0.086, 0.04)), S.capsule(p, (0, -0.12, 0.876), (0, -0.18, 0.874), 0.043, 0.037), 0.03)
    d = S.smax(d, p[2] - 0.897, 0.002)
    d = S.smax(d, -0.208 - p[1], 0.004)
    return S.smax(d, -S.ell(p, (0, -0.078, 0.9), (0.076, 0.07, 0.034)), 0.004)       # carve the mouth cavity
jawbowl = field("sally_jawbowl", jaw_sdf, (-0.16, -0.25, 0.82), (0.16, 0.1, 0.91), 0.0045, M["skin"])
A("sally_jaw", jawbowl)
A("sally_jaw", S.sphere("sally_jawlining", (0.0, -0.085, 0.886), 0.1, M["pupil"], scale=(0.74, 0.66, 0.11)),
  S.sphere("sally_tongue", (0.0, -0.095, 0.889), 0.05, M["tongue"] if "tongue" in M else M["mouth"], scale=(0.5, 0.95, 0.2)))
for k in range(7):                                    # a row of small lower teeth along the front of the jaw
    a_ = math.radians(-54 + 18 * k)
    A("sally_jaw", S.sphere(f"sally_ltooth_{k}", (math.sin(a_) * 0.064, -0.07 - math.cos(a_) * 0.064, 0.896), 0.0075, M["sclera"], scale=(0.8, 0.8, 1.3)))
for sx in (-1, 1):                                    # hinge plate, post and bolt on each side
    A("sally_jaw", box(f"sally_jawplate{sx}", (sx * 0.097, -0.062, 0.898), (0.004, 0.024, 0.036), M["steel"], bevel=0.001),
      rod(f"sally_jawhinge{sx}", (sx * 0.0995, -0.062, 0.872), (sx * 0.0995, -0.062, 0.935), 0.0065, 0.0065, M["dark"], 10),
      S.sphere(f"sally_jawbolt{sx}", (sx * 0.1035, -0.062, 0.898), 0.0065, M["steel"], scale=(0.5, 1, 1)))
neckcol = rod("sally_neckpost", (0, -0.037, 0.80), (0, -0.045, 0.905), 0.021, 0.021, M["steel"], 16)
A("sally_neck", neckcol)
skel_joint("sally_neck", (0, -0.042, 0.852), (0, -0.042, 0.868), (0, -0.042, 0.835), 0.05, 0.05, 0.03, "sally_neck", "sally_root", pin_len=0.04)

# ---------------- legs: thigh under the skirt, ball knee, white sock, red shoe ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065; J = lambda name, n=n: f"sally_{name}_{n}"
    def thigh(p, x=x):
        d = S.capsule(p, (x, 0.0, 0.49), (x * 1.03, 0.005, 0.36), 0.066, 0.056)
        return S.smax(d, 0.325 - p[2], 0.004)
    th = field(f"sally_thighcore_{n}", thigh, (x - 0.1, -0.1, 0.30), (x + 0.1, 0.1, 0.56), 0.008, M["skin"]); A(J("thigh"), th)
    def shin(p, x=x):
        d = S.capsule(p, (x, 0.012, 0.285), (x, 0.012, 0.13), 0.05, 0.048)
        return S.smax(S.smax(d, p[2] - 0.262, 0.003), 0.122 - p[2], 0.003)
    sh_ = field(f"sally_shincore_{n}", shin, (x - 0.09, -0.07, 0.10), (x + 0.09, 0.1, 0.29), 0.006, M["cotton"]); A(J("shin"), sh_)
    def foot(p, x=x):
        fo = S.capsule(p, (x, 0.0, 0.062), (x, -0.095, 0.044), 0.043, 0.036)
        toe = S.ell(p, (x, -0.118, 0.042), (0.04, 0.048, 0.032))
        heel = S.rbox(p, (x, 0.038, 0.032), (0.04, 0.033, 0.03), 0.008)
        ank = S.ell(p, (x, 0.012, 0.095), (0.048, 0.052, 0.04))
        d = S.smin(fo, toe, 0.02); d = S.smin(d, heel, 0.01); d = S.smin(d, ank, 0.015)
        return S.smax(S.smax(d, -p[2], 0.004), p[2] - 0.122, 0.003)
    ft = field(f"sally_footcore_{n}", foot, (x - 0.09, -0.2, 0.0), (x + 0.09, 0.1, 0.13), 0.006, M["shoe"]); A(J("foot"), ft)
    # mary-jane strap with a brass buckle, and a small bow on the toe
    A(J("foot"), torus(J("strap"), (x, 0.006, 0.1), 0.048, 0.0055, M["shoe"], rot=(8, 0, 0)),
      S.sphere(J("buckle"), (x, -0.045, 0.098), 0.0085, M["brass"], scale=(1.0, 0.5, 1.0)))
    skel_joint(f"sally_knee_{n}", (x * 1.03, 0.005, 0.2935), (x * 1.03, 0.005, 0.325), (x * 1.03, 0.005, 0.262), 0.055, 0.051, 0.028, J("thigh"), J("shin"), pin_len=0.04)
    # lace cuff on the sock, ankle ring and pin on the shoe
    A(J("shin"), torus(J("sock_cuff"), (x, 0.012, 0.262), 0.053, 0.0055, M["cotton"]), torus(J("ankle_ring"), (x, 0.012, 0.122), 0.052, 0.0035, M["bone"]))
    A(J("shin"), rod(J("ankle_pin"), (x - 0.056, 0.012, 0.122), (x + 0.054, 0.012, 0.122), 0.0045, 0.0045, M["bone"], 8))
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
    # puff sleeve with a gathered cuff
    mid = Sh + Vector((0, 0, 0.022))                       # centred above the shoulder so the arm's rounded top stays inside it
    pf = S.sphere(J("puff"), tuple(mid), 0.077, M["dress"], scale=(1.0, 0.95, 0.9))
    A(J("arm"), pf, torus_dir(J("puff_cuff"), tuple(Sh + au_ * 0.125), 0.052, 0.006, M["dress"], au_), torus_dir(J("puff_lace"), tuple(Sh + au_ * 0.133), 0.054, 0.0035, M["cotton"], au_))
    # extra ball joint where the upper arm meets the torso (under the sleeve puff): post from the torso, a bone ball, a collar on the arm
    AP = Vector((s * 0.16, 0.0, 0.745))
    A("sally_root", rod(J("pit_post"), (s * 0.125, 0.0, AP.z), tuple(AP), 0.022, 0.022, M["bone"], 12),
      torus_dir(J("pit_flange"), (s * 0.136, 0.0, AP.z), 0.03, 0.0035, M["steel"], (s, 0, 0)))
    A("sally_root", S.sphere(J("pit_ball"), tuple(AP), 0.03, M["bone"]))
    A(J("arm"), torus_dir(J("pit_collar"), tuple(AP + Vector((s * 0.018, 0, 0))), 0.034, 0.0035, M["steel"], (s, 0, 0)))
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
    a = i * 0.34; R = 0.05 * (1 - i / 42)
    pts.append((0.0, 0.088 + 0.07 * (i / 30) + R * math.sin(a), 0.545 + R * (1 - math.cos(a)) * 0.9 + 0.004 * i))
A("sally_tail", tube("sally_curltail", pts, 0.0105, M["skin"], 8))

# ---------------- head: ears, eyes, snout, bow ----------------
def surf(x, z, off=0.0):
    """y of the skull's front surface at (x, z); lets things be set right on the skin."""
    k = max(0.03, 1.0 - (x / 0.108) ** 2 - ((z - 0.935) / 0.095) ** 2)
    return -0.05 - 0.10 * math.sqrt(k) - off
EAR_K = 0.672                                  # 0.84 (first shrink) x 0.8 (a further 20% smaller)
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    # a cupped, leaf-shaped pig ear folded forward: a thin shell with a hollow inner face and a pale lining
    O_ = np.array((s * 0.075, -0.04, 0.985))
    v_ = np.array((s * 0.5, -0.1, 0.86)); v_ /= np.linalg.norm(v_)
    n_ = np.array((s * 0.55, -0.8, -0.2)); n_ = n_ - v_ * n_.dot(v_); n_ /= np.linalg.norm(n_)
    u_ = np.cross(v_, n_)
    def _loc(p, O_=O_, u_=u_, v_=v_, n_=n_):
        q = (p[0] - O_[0], p[1] - O_[1], p[2] - O_[2])
        return tuple((q[0] * a[0] + q[1] * a[1] + q[2] * a[2]) / EAR_K for a in (u_, v_, n_))      # EAR_K shrinks the ear about its base
    def _outer(p):
        l = _loc(p)
        return S.smin(S.smin(S.ell(l, (0, 0.03, 0), (0.052, 0.05, 0.027)), S.ell(l, (0, 0.07, 0), (0.042, 0.05, 0.022)), 0.03), S.ell(l, (0, 0.105, 0), (0.022, 0.045, 0.017)), 0.03)
    def _cav(p):
        l = _loc(p)
        return S.smin(S.smin(S.ell(l, (0, 0.035, 0.006), (0.043, 0.045, 0.024)), S.ell(l, (0, 0.072, 0.005), (0.033, 0.045, 0.02)), 0.03), S.ell(l, (0, 0.106, 0.004), (0.014, 0.04, 0.014)), 0.03)
    _lo = tuple(O_ - 0.14); _hi = tuple(O_ + 0.14)
    A("sally_neck", field(f"sally_earshell_{n}", lambda p: S.smax(_outer(p), -_cav(p), 0.002), _lo, _hi, 0.0035, M["skin"]),
      field(f"sally_earlin_{n}", lambda p: np.maximum(np.maximum(_cav(p), -_cav(p) - 0.007), _outer(p) + 0.0005), _lo, _hi, 0.0016, M["snout"]))
    EX, EY, EZ = s * 0.05, -0.1225, 0.952
    A("sally_neck", S.sphere(f"sally_eyelining_{n}", (EX, -0.1085, EZ), 0.029, M["pupil"]),                       # dark socket interior
      S.sphere(f"sally_eye_{n}", (EX, EY, EZ), 0.024, M["sclera"], scale=(1.0, 0.9, 1.0)),                     # the round eyeball, seated in the socket
      S.sphere(f"sally_iris_{n}", (EX, EY - 0.019, EZ - 0.001), 0.0145, M["iris_b"] if s < 0 else M["iris_g"], scale=(1.0, 0.5, 1.0)),
      S.sphere(f"sally_pupil_{n}", (EX, EY - 0.024, EZ - 0.001), 0.0078, M["pupil"], scale=(1.0, 0.4, 1.0)),
      S.sphere(f"sally_glint_{n}", (EX - s * 0.0045, EY - 0.0285, EZ + 0.006), 0.0035, M["sclera"], scale=(1.0, 0.4, 1.0)),
      S.sphere(f"sally_blush_{n}", (s * 0.075, -0.1, 0.905), 0.024, M["blush"], scale=(0.3, 0.7, 1.0)),
      S.sphere(f"sally_nostril_{n}", (s * 0.0195, -0.2092, 0.912), 0.011, M["nostril"], scale=(0.7, 0.24, 1.2)))
    for k in range(4):                                  # lashes root in the skin at the top rim of the socket and stick out forward and up
        a0 = 0.15 + 0.38 * k
        x0, z0 = 0.05 + 0.033 * math.sin(a0), 0.952 + 0.033 * math.cos(a0)
        x1, z1 = 0.05 + 0.0415 * math.sin(a0), 0.952 + 0.0415 * math.cos(a0)
        A("sally_neck", rod(f"sally_lash_{n}{k}", (s * x0, surf(x0, z0, -0.002), z0), (s * x1, surf(x0, z0, 0.0) - 0.011, z1), 0.0024, 0.0008, M["lash"], 4))
A("sally_neck", S.sphere("sally_snout_tip", (0, -0.1965, 0.911), 0.048, M["snout"], scale=(1.0, 0.3, 0.88)))
# smile: a dark line under the snout that curls up into a dimple on each cheek, and a pair of arched brows
from mathutils.bvhtree import BVHTree
_bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
def on_face(x, z, lift=0.0015):
    h = _bvh.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)))
    return (x, h[0].y - lift, z) if h[0] is not None else None
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    A("sally_neck", tube(f"sally_brow_{n}", [(s * x_, surf(x_, z_, -0.0015), z_) for x_, z_ in ((0.027, 0.99), (0.037, 0.996), (0.048, 1.0), (0.059, 0.998), (0.068, 0.99))], 0.0035, M["hair"], 5))
bow("sally_hairbow", (0.0, -0.05, 1.04), 0.032, M["dress"], "sally_neck")

# ---------------- dress, apron, necklace ----------------
SKA = lambda t_: 0.106 + 0.078 * t_ ** 1.1       # skirt half-width in x at height factor t (0 at the waist, 1 at the hem)
SKB = lambda t_: 0.083 + 0.052 * t_              # ... and in y
FOLDS, FOLD_AMP = 18, 0.026                       # gathered folds that grow toward the hem
def skirt_o(p):
    t = np.clip((0.612 - p[2]) / 0.23, 0, 1)
    a = SKA(t); b = SKB(t)
    fold = 1.0 + FOLD_AMP * np.sin(FOLDS * np.arctan2(p[1], p[0])) * t ** 1.3
    return (np.sqrt((p[0] / a) ** 2 + (p[1] / b) ** 2) / fold - 1.0) * np.minimum(a, b) * 0.85
def bodice_o(p, g=0.0):                          # fitted to the torso: just over its chest and waist
    chest = S.ell(p, (0, -0.018, 0.72), (0.141 - g, 0.099 - g, 0.126 - g))
    waist = S.ell(p, (0, -0.005, 0.612), (0.103 - g, 0.081 - g, 0.11 - g))
    return S.smin(chest, waist, 0.045)
SH = 0.010                                       # fabric thickness
def dress_o(p): return S.smin(bodice_o(p), skirt_o(p), 0.05)
def dress_i(p): return S.smin(bodice_o(p, SH), skirt_o(p) + SH, 0.05)
def dress(p):
    d = S.smax(dress_o(p), -dress_i(p), 0.002)
    top = 0.808 - 0.055 * np.clip((np.abs(p[0]) - 0.05) / 0.09, 0, 1) ** 1.4     # the top edge slopes down over the shoulders
    d = S.smax(d, p[2] - top, 0.004); d = S.smax(d, 0.385 - p[2], 0.004)
    d = S.smax(d, -S.ell(p, (0, -0.1, 0.815), (0.105, 0.105, 0.075)), 0.01)           # the neckline
    for sx in (-1, 1):
        d = S.smax(d, -S.capsule(p, (sx * 0.215, 0, 0.77), (sx * 0.268, 0, 0.58), 0.078, 0.066), 0.004)
    return d
field("sally_dress", dress, (-0.34, -0.26, 0.37), (0.34, 0.25, 0.82), 0.0042, M["dress"])
def apron(p):
    d = S.smax(dress_o(p) - 0.011, -dress_o(p), 0.002)
    d = S.smax(d, p[1] + 0.012, 0.004)                                                   # front only
    half = 0.058 + 0.10 * np.clip((0.70 - p[2]) / 0.3, 0, 1)
    d = S.smax(d, abs(p[0]) - half, 0.004)
    d = S.smax(d, p[2] - 0.79, 0.004); d = S.smax(d, 0.405 - p[2], 0.004)
    return d
field("sally_apron", apron, (-0.32, -0.26, 0.39), (0.32, 0.02, 0.8), 0.0038, M["cotton"])
def edge_y(fn, x, z, front=True, off=0.0):
    """y where fn (a signed distance) crosses `off` going in from the front or the back at (x, z)."""
    lo, hi = (-0.3, 0.0) if front else (0.3, 0.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        if fn((x, mid, z)) > off: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def loop_at(z, a, b, cy, fold_amp=0.0, folds=FOLDS, tt=0.0, n=90):
    pts = []
    for k in range(n + 1):
        th = 2 * math.pi * k / n
        r = (1.0 + fold_amp * math.sin(folds * th) * tt ** 1.3) / math.sqrt((math.cos(th) / a) ** 2 + (math.sin(th) / b) ** 2)
        pts.append((r * math.cos(th), cy + r * math.sin(th), z))
    return pts
A("sally_root", tube("sally_hem", loop_at(0.3935, SKA(0.96) - 0.0015, SKB(0.96) - 0.0015, 0.0, FOLD_AMP, FOLDS, 0.96, 400), 0.0105, M["cotton"], 8))       # piping along the hem
A("sally_root", tube("sally_waistseam", loop_at(0.612, 0.1075, 0.0855, -0.005), 0.0035, M["cotton"], 5))                           # seam at the waist
py = edge_y(dress_o, 0.0, 0.47, True, 0.011)
A("sally_root", box("sally_pocket", (0, py - 0.0025, 0.47), (0.075, 0.008, 0.07), M["cotton"], bevel=0.003))
by = edge_y(dress_o, 0.0, 0.605, False, 0.0)
bow("sally_waistbow", (0.0, by + 0.013, 0.605), 0.04, M["cotton"], "sally_root", flat=0.4)
for k, zb in enumerate((0.64, 0.685, 0.73)):                                                                                       # buttons down the back
    A("sally_root", S.sphere(f"sally_backbutton_{k}", (0.0, edge_y(dress_o, 0.0, zb, False, 0.0) + 0.0015, zb), 0.0065, M["brass"], scale=(1.0, 0.5, 1.0)))

# the apron's neck strap: a flat ribbon from each top corner, up over the chest, round the back of the neck
def ribbon(name, pts, width, thick, mat, axis=(0.0, -0.037)):
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        T = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        Nn = Vector((p.x - axis[0], p.y - axis[1], 0.0)).normalized()
        W = T.cross(Nn).normalized(); Nn = W.cross(T).normalized()
        rings.append([bm.verts.new(p + W * sx_ * width / 2 + Nn * sn_ * thick / 2) for sx_, sn_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4): bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bmesh.ops.contextual_create(bm, geom=list(rings[0])); bmesh.ops.contextual_create(bm, geom=list(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.link_bm(name, bm, mat, smooth=False, bevel=0.0007, segments=2)
def apron_y(x, z): return edge_y(lambda q: dress_o(q) - 0.011, x, z, True, 0.0)
def apron_half(z): return 0.058 + 0.10 * min(1.0, max(0.0, (0.70 - z) / 0.3))
def apron_pt(x, z): return (x, apron_y(x, z) + 0.0045, z)                     # centred in the thickness of the cloth
edge = [apron_pt(-(apron_half(z) - 0.0035), z) for z in np.linspace(0.786, 0.4095, 26)]                     # up the left side, down to the hem
edge += [apron_pt(x, 0.4095) for x in np.linspace(-(apron_half(0.4095) - 0.0035), apron_half(0.4095) - 0.0035, 90)[1:-1]]
edge += [apron_pt(apron_half(z) - 0.0035, z) for z in np.linspace(0.4095, 0.786, 26)]
A("sally_root", tube("sally_apronedge", edge, 0.0045, M["cotton"], 8))      # a rolled edge down both sides and along the bottom of the apron
NR, NZ = 0.066, 0.838                                          # the strap rings the neck just above the necklace
left = [(-0.054, apron_y(0.054, 0.784) - 0.002, 0.784), (-0.052, apron_y(0.052, 0.8) - 0.003, 0.80), (-0.052, -0.088, 0.822), (-NR * math.sin(math.radians(58)), -0.037 - NR * math.cos(math.radians(58)), NZ)]
ring = [(NR * math.sin(math.radians(a)) * -1, -0.037 - NR * math.cos(math.radians(a)), NZ) for a in range(80, 181, 20)]
path = left + ring + [(-x, y, z) for x, y, z in reversed(ring[:-1])] + [(-x, y, z) for x, y, z in reversed(left)]
A("sally_root", ribbon("sally_neckstrap", path, 0.016, 0.0045, M["cotton"]))
for sx in (-1, 1):                                              # a brass button holds each strap end to the apron
    A("sally_root", S.sphere(f"sally_strapbutton_{sx}", (sx * 0.054, apron_y(0.054, 0.784) - 0.004, 0.784), 0.0075, M["brass"], scale=(1.0, 0.55, 1.0)))
# mini-pin necklace
A("sally_root", torus("sally_chain", (0, -0.037, 0.826), 0.064, 0.0025, M["brass"], seg=30))
for k in range(7):
    ang = math.radians(-60 + 20 * k)
    cx = math.sin(ang) * 0.066; cy = -0.037 - math.cos(ang) * 0.066; cz = 0.826 - 0.012 * math.cos(ang * 0.9) - 0.01
    A("sally_root", rod(f"sally_pin_{k}", (cx, cy - 0.003, cz + 0.014), (cx, cy - 0.003, cz - 0.014), 0.0075, 0.0055, M["pin"], 8),
      torus(f"sally_pinstripe_{k}", (cx, cy - 0.003, cz + 0.004), 0.0072, 0.0014, M["pinred"], seg=10, minor=4))

# ---------------- rig: empties named like the project's other characters ----------------
root = bpy.data.objects.new("sally_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"sally_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = loc
    bpy.context.view_layer.update()
    e.parent = JT[parent]; e.matrix_parent_inverse = JT[parent].matrix_world.inverted(); JT[name] = e
    bpy.context.view_layer.update()
joint("sally_neck", (0, -0.04, 0.85), "sally_root")
joint("sally_jaw", (0, -0.062, 0.898), "sally_neck")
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
HU = 0.035
for ob in list(sc.objects):                  # lift the head and everything on it to make room for the jaw
    if ob.type == "MESH" and ob.parent is JT["sally_neck"] and not ob.name.startswith("sally_neck"): ob.location.z += HU
JT["sally_neck"].location.y += 0.012      # head and neck sit a hair further back (the jaw and everything on the head follow)
bpy.context.view_layer.update()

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
RULES = [("sally_earshell", 6000), ("sally_earlin", 9000), ("sally_jawbowl", 6000), ("sally_torso", 2600), ("sally_head", 2200), ("sally_dress", 14000), ("sally_apron", 7000), ("sally_thighcore_", 520), ("sally_shincore_", 520),
         ("sally_footcore_", 800), ("sally_upperarm_", 450), ("sally_forearm_", 450), ("palm", 160), ("eye", 120), ("pupil", 60), ("iris", 80),
         ("ear", 200), ("eyerim", 500), ("puff", 200), ("ball", 160), ("bolt", 40)]
def lighten():
    for o in list(sc.objects):
        if o.type != "MESH": continue
        tgt = next((v for k, v in RULES if k in o.name and (k.startswith("sally_") and o.name.startswith(k) or not k.startswith("sally_"))), None)
        dg = bpy.context.evaluated_depsgraph_get(); cur = tris(o.evaluated_get(dg).to_mesh())
        if not tgt:
            if cur <= 700: continue
            tgt = 140                    # every small sphere (bolts, glints, bows...) comes in at 5k otherwise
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
