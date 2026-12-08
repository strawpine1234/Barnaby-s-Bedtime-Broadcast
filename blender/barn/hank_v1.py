"""Hank the Hound: a four-legged hound animatronic (about 0.58 m at the shoulder, 0.9 m nose to rump).
Same build as sally_v1.py / ricky_v6.py: rigid parts on named joint empties, exposed endoskeleton ball joints.
Run inside the open Blender after hank_tex.py: exec(open(...).read()). Builds scene HANK from scratch.
Faces -Y, stands on z=0."""
import sys, math, random
sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

sc = bpy.data.scenes.get("HANK") or bpy.data.scenes.new("HANK")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith(("h_", "hfloor"))]:
    bpy.data.materials.remove(m)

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
 "coat": tmat("h_coat", "t_hound", 12, 0.78, bump=0.5),
 "coat_dk": tmat("h_coat_dk", "t_hound_dk", 12, 0.78, bump=0.5),
 "cream": S.mat("h_cream", "e3cc9c", 0.75, noise=0.3, scale=400),
 "nose": S.mat("h_nose", "15100f", 0.18),
 "leather": tmat("h_leather", "t_leather", 8, 0.5, bump=0.4),
 "bandana": tmat("h_bandana", "t_bandana", 6, 0.85, bump=0.3),
 "mouth": S.mat("h_mouth", "6a2229", 0.4),
 "tongue": S.mat("h_tongue", "d9646f", 0.35),
 "sclera": S.mat("h_sclera", "f4efe6", 0.15),
 "iris": S.mat("h_iris", "5a3416", 0.1),
 "pupil": S.mat("h_pupil", "050505", 0.05),
 "blind": S.mat("h_blind", "4e5054", 0.18),
 "lid": S.mat("h_lid", "4a2c18", 0.6),
 "brass": S.mat("h_brass", "c9973b", 0.28, metal=1.0, noise=0.1, scale=300),
 "copper": S.mat("h_copper", "c0652b", 0.3, metal=1.0, noise=0.15, scale=400),
 "steel": S.mat("h_steel", "a3a9b1", 0.3, metal=1.0, noise=0.12, scale=420),
 "dark": S.mat("h_dark", "5a5f68", 0.5, metal=0.8),
 "rubber": S.mat("h_rubber", "0d0d0f", 0.7),
 "cable": S.mat("h_cable", "17171a", 0.5),
 "wire": S.mat("h_wire", "8a1010", 0.5),
 "pad": S.mat("h_pad", "2a1c19", 0.55),
 "bone": S.mat("h_bone", "5b6068", 0.36, metal=0.95, noise=0.25, scale=650),
}

# helpers shared with Sally (rod, field, A, box, torus, torus_dir, tube, ball, seg, skel_joint, bow)
_src = open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/sally_v1.py").read().split("\n")
exec("\n".join(_src[66:164]), globals())

def unit(a, b): return (Vector(b) - Vector(a)).normalized()

def limb(name, a, b, ra, rb, ca, cb, mat, voxel=0.006, extra=None):
    """A tapered limb segment from a to b, flat-cut ca from a and cb from b (so a ball joint can sit in the gap)."""
    a, b = Vector(a), Vector(b); m = max(ra, rb) + 0.03
    def fn(p):
        d = seg(p, a, b, ra, rb, ca, cb)
        return extra(p, d) if extra else d
    lo = (min(a.x, b.x) - m, min(a.y, b.y) - m, min(a.z, b.z) - m)
    hi = (max(a.x, b.x) + m, max(a.y, b.y) + m, max(a.z, b.z) + m)
    return field(name, fn, lo, hi, voxel, mat)

# ---------------- torso with a short neck stub ----------------
NA, NB = Vector((0, -0.30, 0.56)), Vector((0, -0.46, 0.70)); NCUT = 0.02
NU = (NB - NA).normalized(); NF = NB - NU * NCUT            # centre of the neck stub's flat end
def torso_sdf(p):
    chest = S.ell(p, (0, -0.20, 0.50), (0.15, 0.19, 0.18))
    barrel = S.ell(p, (0, 0.05, 0.495), (0.135, 0.24, 0.155))
    hips = S.ell(p, (0, 0.30, 0.52), (0.13, 0.14, 0.145))
    d = S.smin(chest, barrel, 0.09); d = S.smin(d, hips, 0.08)
    return S.smin(d, seg(p, NA, NB, 0.098, 0.086, 0.0, NCUT), 0.06)
torso = field("hank_torso", torso_sdf, (-0.25, -0.55, 0.28), (0.25, 0.52, 0.76), 0.008, M["coat"])

# ---------------- head: skull, long muzzle, hanging flews; the jaw is its own hinged bowl ----------------
NC = NF + NU * 0.017; NUP = NF + NU * 0.033                 # neck ball centre and the head's base
HIP_Z = 0.715
def head_sdf(p):
    skull = S.ell(p, (0, -0.545, 0.775), (0.082, 0.095, 0.082))
    brow = S.smin(S.ell(p, (-0.048, -0.59, 0.822), (0.036, 0.034, 0.016)), S.ell(p, (0.048, -0.59, 0.822), (0.036, 0.034, 0.016)), 0.02)
    muz = S.capsule(p, (0, -0.60, 0.765), (0, -0.79, 0.745), 0.054, 0.04)
    flew = S.smin(S.ell(p, (-0.040, -0.69, 0.728), (0.03, 0.09, 0.04)), S.ell(p, (0.040, -0.69, 0.728), (0.03, 0.09, 0.04)), 0.02)
    cap = S.capsule(p, tuple(NUP), (0, -0.52, 0.755), 0.075, 0.07)
    d = S.smin(skull, brow, 0.03); d = S.smin(d, muz, 0.04); d = S.smin(d, flew, 0.03); d = S.smin(d, cap, 0.03)
    d = S.smax(d, -0.800 - p[1], 0.004)
    for sx in (-1, 1):
        d = S.smax(d, -S.ell(p, (sx * 0.062, -0.592, 0.80), (0.0245, 0.0245, 0.0245)), 0.003)
    return S.smax(d, np.where(p[1] < -0.50, HIP_Z - p[2], -1.0), 0.004)
head = field("hank_head", head_sdf, (-0.15, -0.86, 0.66), (0.15, -0.40, 0.92), 0.0048, M["coat"])
A("hank_neck", head)

def jaw_sdf(p):
    d = S.smin(S.ell(p, (0, -0.58, 0.695), (0.062, 0.075, 0.035)), S.capsule(p, (0, -0.64, 0.693), (0, -0.775, 0.69), 0.04, 0.036), 0.03)
    d = S.smax(d, p[2] - 0.727, 0.002)
    d = S.smax(d, -0.800 - p[1], 0.004)
    return S.smax(d, -S.ell(p, (0, -0.665, 0.725), (0.04, 0.1, 0.03)), 0.004)
jaw = field("hank_jawbowl", jaw_sdf, (-0.12, -0.86, 0.64), (0.12, -0.45, 0.74), 0.0042, M["coat"])
A("hank_jaw", jaw)
A("hank_jaw", S.sphere("hank_jawlining", (0, -0.665, 0.717), 0.1, M["mouth"], scale=(0.4, 0.95, 0.06)),
  S.sphere("hank_tongue", (0, -0.69, 0.719), 0.05, M["tongue"], scale=(0.5, 1.5, 0.2)))
for k in range(6):                                     # lower teeth along the front of the jaw
    a_ = math.radians(-50 + 20 * k)
    A("hank_jaw", S.sphere(f"hank_ltooth_{k}", (math.sin(a_) * 0.034, -0.775 + (1 - math.cos(a_)) * 0.02, 0.724), 0.0058, M["sclera"], scale=(0.8, 0.8, 1.5)))
for sx in (-1, 1):
    A("hank_neck", rod(f"hank_fang{sx}", (sx * 0.03, -0.768, 0.722), (sx * 0.03, -0.772, 0.693), 0.0075, 0.0015, M["sclera"], 8))
    A("hank_jaw", box(f"hank_jawplate{sx}", (sx * 0.0655, -0.53, 0.714), (0.004, 0.026, 0.034), M["steel"], bevel=0.001),
      S.sphere(f"hank_jawbolt{sx}", (sx * 0.0685, -0.53, 0.714), 0.0062, M["steel"], scale=(0.5, 1, 1)))
A("hank_neck", S.sphere("hank_nose", (0, -0.8, 0.752), 0.034, M["nose"], scale=(1.05, 0.7, 0.8)))
for sx in (-1, 1):
    A("hank_neck", S.sphere(f"hank_nostril{sx}", (sx * 0.0145, -0.826, 0.752), 0.0095, M["pupil"], scale=(0.55, 0.3, 1.0)))

# ---------------- eyes: removable globes in carved sockets, heavy lids ----------------
for sx in (-1, 1):
    ex, ey, ez = sx * 0.062, -0.592, 0.80
    A("hank_neck", S.sphere(f"hank_eyeball{sx}", (ex, ey, ez), 0.0215, M["sclera" if sx == 1 else "blind"]),
      S.sphere(f"hank_lid{sx}", (ex, ey - 0.001, ez + 0.0115), 0.0245, M["lid"], scale=(1.0, 1.0, 0.5)))
    if sx == 1:                                                # only his left eye has a pupil; the right one is greyed out
        look = Vector((0.80, -0.60, 0.0))                      # out of the side-facing socket, a little forward
        side = Vector((0.60, 0.80, 0.0))
        for part, rad, out, along, up, mat in (("iris", 0.0098, 0.0186, 0.0, -0.0032, "iris"),
                                               ("pupil", 0.0062, 0.0212, 0.0, -0.0032, "pupil"),
                                               ("glint", 0.0020, 0.0232, -0.0028, -0.0006, "sclera")):
            o = S.sphere(f"hank_{part}{sx}", Vector((ex, ey, ez + up)) + look * out + side * along, rad, M[mat], scale=(1, 0.4, 1))
            o.rotation_euler.z = math.atan2(look.x, -look.y)
            A("hank_neck", o)

# ---------------- ears: long flat flaps hung from a hinge ----------------
EARS = {}
for sx in (-1, 1):
    def ear(p, sx=sx):
        d = None
        for i in range(7):
            t = i / 6
            e = S.ell(p, (sx * (0.088 + 0.022 * t), -0.525 + 0.025 * t, 0.79 - 0.25 * t), (0.0105, 0.046 - 0.004 * t, 0.05))
            d = e if d is None else S.smin(d, e, 0.018)
        return d
    EARS[sx] = ear
    A(f"hank_ear_{'l' if sx < 0 else 'r'}", field(f"hank_ear_{'l' if sx < 0 else 'r'}", ear, (sx * 0.12 - 0.07, -0.64, 0.5), (sx * 0.12 + 0.07, -0.42, 0.88), 0.0045, M["coat_dk"]))
    A(f"hank_ear_{'l' if sx < 0 else 'r'}", S.sphere(f"hank_earhinge{sx}", (sx * 0.083, -0.525, 0.79), 0.012, M["steel"]))

# ---------------- neck joint: ball and socket between the torso stub and the head ----------------
A("hank_neck", rod("hank_neckpost", tuple(NC - NU * 0.05), tuple(NC + NU * 0.05), 0.02, 0.02, M["steel"], 16))
skel_joint("hank_neck", tuple(NC), tuple(NUP), tuple(NF), 0.07, 0.07, 0.034, "hank_neck", "hank_root", pin_len=0.055)
# collar and a red bandana over the neck stub
nc_ = NA + NU * 0.105
A("hank_root", torus_dir("hank_collar", tuple(nc_), 0.096, 0.012, M["leather"], tuple(NU)),
  S.sphere("hank_tag", (0, nc_.y - 0.098, nc_.z - 0.03), 0.021, M["brass"], scale=(1.0, 0.25, 1.0)))
A("hank_root", torus_dir("hank_bandana", tuple(NA + NU * 0.065), 0.099, 0.013, M["bandana"], tuple(NU)),
  S.sphere("hank_bandana_drape", (0, NA.y + NU.y * 0.065 - 0.075, NA.z + NU.z * 0.065 - 0.05), 0.07, M["bandana"], scale=(1.0, 0.22, 0.95)))

# ---------------- legs ----------------
FJ = lambda n, s: f"hank_{n}_{'l' if s < 0 else 'r'}"
for s in (-1, 1):
    x = s * 0.115; n = "l" if s < 0 else "r"
    # ---- front: shoulder, ball elbow, forearm, paw ----
    H = Vector((x, -0.24, 0.50)); E = Vector((x, -0.25, 0.30)); W = Vector((x, -0.245, 0.075))
    u1, u2 = unit(H, E), unit(E, W)
    A(FJ("fup", s), limb(FJ("fupcore", s), H, E, 0.072, 0.052, 0.0, 0.031, M["coat"]))
    A(FJ("ffore", s), limb(FJ("fforecore", s), E, W, 0.05, 0.034, 0.031, 0.0, M["coat"]))
    def paw(p, x=x):
        d = S.ell(p, (x, -0.265, 0.034), (0.052, 0.078, 0.034))
        for k in (-1, 0, 1):
            d = S.smin(d, S.ell(p, (x + k * 0.027, -0.322, 0.022), (0.02, 0.03, 0.02)), 0.012)
        return S.smax(d, -p[2], 0.004)
    A(FJ("ffore", s), field(FJ("fpawcore", s), paw, (x - 0.09, -0.40, -0.01), (x + 0.09, -0.16, 0.1), 0.0045, M["coat"]))
    A(FJ("ffore", s), torus(FJ("fwrist", s), (x, -0.245, 0.105), 0.039, 0.0075, M["leather"]),
      S.sphere(FJ("fwristbuckle", s), (x, -0.283, 0.105), 0.0078, M["brass"], scale=(1, 0.5, 1)))
    skel_joint(f"hank_elbow_{n}", tuple(E), tuple(E - u1 * 0.031), tuple(E + u2 * 0.031), 0.05, 0.047, 0.03, FJ("fup", s), FJ("ffore", s), pin_len=0.045)
    # ---- hind: hip, ball stifle, shin, ball hock, foot ----
    H = Vector((x, 0.30, 0.52)); K = Vector((x, 0.215, 0.30)); Hk = Vector((x, 0.33, 0.17)); W = Vector((x, 0.315, 0.075))
    u1, u2, u3 = unit(H, K), unit(K, Hk), unit(Hk, W)
    A(FJ("hup", s), limb(FJ("hupcore", s), H, K, 0.086, 0.054, 0.0, 0.031, M["coat"]))
    A(FJ("hshin", s), limb(FJ("hshincore", s), K, Hk, 0.054, 0.036, 0.031, 0.031, M["coat"]))
    def hfoot(p, x=x, Hk=Hk, W=W):
        d = seg(p, Hk, W, 0.036, 0.029, 0.031, 0.0)
        pw = S.ell(p, (x, 0.29, 0.034), (0.05, 0.078, 0.034))
        for k in (-1, 0, 1):
            pw = S.smin(pw, S.ell(p, (x + k * 0.026, 0.232, 0.022), (0.019, 0.03, 0.019)), 0.012)
        return S.smax(S.smin(d, pw, 0.015), -p[2], 0.004)
    A(FJ("hfoot", s), field(FJ("hfootcore", s), hfoot, (x - 0.09, 0.15, -0.01), (x + 0.09, 0.42, 0.2), 0.0045, M["coat"]))
    skel_joint(f"hank_knee_{n}", tuple(K), tuple(K - u1 * 0.031), tuple(K + u2 * 0.031), 0.054, 0.05, 0.031, FJ("hup", s), FJ("hshin", s), pin_len=0.048)
    skel_joint(f"hank_hock_{n}", tuple(Hk), tuple(Hk - u2 * 0.031), tuple(Hk + u3 * 0.031), 0.036, 0.034, 0.026, FJ("hshin", s), FJ("hfoot", s), pin_len=0.038)
    A(FJ("hfoot", s), torus(FJ("hankle", s), (x, 0.322, 0.105), 0.033, 0.007, M["leather"]))

# ---------------- tail: two segments on a ball joint ----------------
T0, Tc, Tt = Vector((0, 0.43, 0.56)), Vector((0, 0.56, 0.70)), Vector((0, 0.60, 0.88))
A("hank_tail", limb("hank_tail1core", T0, Tc, 0.044, 0.032, 0.0, 0.03, M["coat"]))
A("hank_tail2", limb("hank_tail2core", Tc, Tt, 0.03, 0.015, 0.03, 0.0, M["coat"]),
  S.sphere("hank_tailtip", (0, 0.603, 0.885), 0.024, M["cream"], scale=(1, 1, 1.7)))
tu1, tu2 = unit(T0, Tc), unit(Tc, Tt)
skel_joint("hank_tailj", tuple(Tc), tuple(Tc - tu1 * 0.03), tuple(Tc + tu2 * 0.03), 0.03, 0.028, 0.02, "hank_tail", "hank_tail2", pin_len=0.03)

# ---------------- body hardware: sternum plate, flank hatches, and a wire he is chewing ----------------
A("hank_root", box("hank_sternum", (0, -0.386, 0.455), (0.075, 0.008, 0.11), M["steel"], bevel=0.0015))
for bx in (-0.028, 0.028):
    for bz in (-0.04, 0.04):
        A("hank_root", S.sphere(f"hank_sternbolt_{bx}_{bz}", (bx, -0.391, 0.455 + bz), 0.006, M["brass"], scale=(1, 0.5, 1)))
for s in (-1, 1):
    A("hank_root", box(f"hank_hatch{s}", (s * 0.1315, 0.10, 0.50), (0.008, 0.13, 0.10), M["steel"], rot=(0, 0, 0), bevel=0.0015))
    for by in (0.045, 0.155):
        for bz in (-0.036, 0.036):
            A("hank_root", S.sphere(f"hank_hatchbolt_{s}_{by}_{bz}", (s * 0.1365, by, 0.50 + bz), 0.0055, M["brass"], scale=(0.5, 1, 1)))
A("hank_jaw", tube("hank_chewcable", [(0.03, -0.772, 0.72), (0.06, -0.78, 0.70), (0.085, -0.74, 0.63), (0.10, -0.70, 0.55), (0.105, -0.67, 0.47)], 0.0042, M["wire"]),
  tube("hank_chewcopper", [(0.028, -0.77, 0.72), (0.047, -0.775, 0.715), (0.06, -0.77, 0.69)], 0.0022, M["copper"]))

exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/hank_detail.py").read(), globals())

# ---------------- rig ----------------
root = bpy.data.objects.new("hank_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"hank_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = loc
    bpy.context.view_layer.update()
    e.parent = JT[parent]; e.matrix_parent_inverse = JT[parent].matrix_world.inverted(); JT[name] = e
    bpy.context.view_layer.update()
joint("hank_neck", tuple(NC), "hank_root")
joint("hank_jaw", (0, -0.52, 0.72), "hank_neck")
joint("hank_tail", tuple(T0), "hank_root"); joint("hank_tail2", tuple(Tc), "hank_tail")
for s in (-1, 1):
    n = "l" if s < 0 else "r"; x = s * 0.115
    joint(f"hank_ear_{n}", (s * 0.083, -0.525, 0.79), "hank_neck")
    joint(f"hank_fup_{n}", (x, -0.24, 0.50), "hank_root")
    joint(f"hank_ffore_{n}", (x, -0.25, 0.30), f"hank_fup_{n}")
    joint(f"hank_hup_{n}", (x, 0.30, 0.52), "hank_root")
    joint(f"hank_hshin_{n}", (x, 0.215, 0.30), f"hank_hup_{n}")
    joint(f"hank_hfoot_{n}", (x, 0.33, 0.17), f"hank_hshin_{n}")
bpy.context.view_layer.update()
for ob in list(sc.objects):
    if ob.type != "MESH" or not ob.name.startswith("hank_"): continue
    j = JT[JOINT_OF.get(ob.name, "hank_root")]
    ob.parent = j; ob.matrix_parent_inverse = j.matrix_world.inverted()
bpy.context.view_layer.update()

def pose(**kw):
    """pose(fup_l=(rx,), ffore_l=(rx,), hup_l=(rx,), hshin_l=(rx,), hfoot_l=(rx,), neck=(nod,tilt,turn), jaw=(open,), tail=(rx,), tail2=(rx,), ear_l=(rx,rz)).
    Radians about each joint. For limbs +rx swings the lower end backward; neck/jaw +rx nods the muzzle down."""
    for e in JT.values():
        if e.name != "hank_root": e.rotation_euler = (0, 0, 0)
    for k, v in kw.items():
        JT["hank_" + k].rotation_euler = tuple(v) + (0,) * (3 - len(v))
    bpy.context.view_layer.update()

# ---------------- keep every part light ----------------
def tris(m): return sum(len(p.vertices) - 2 for p in m.polygons)
RULES = [("hank_torso", 7000), ("hank_head", 7000), ("hank_jawbowl", 3600), ("hank_ear_", 1200), ("hank_fupcore", 600), ("hank_fforecore", 600), ("hank_fpawcore", 700),
         ("hank_hupcore", 600), ("hank_hshincore", 600), ("hank_hfootcore", 800), ("hank_tail1core", 400), ("hank_tail2core", 400),
         ("eye", 120), ("pupil", 220), ("iris", 260), ("ball", 160), ("bolt", 40)]
def lighten():
    for o in list(sc.objects):
        if o.type != "MESH" or o.name.startswith("hank_dt_"): continue
        tgt = next((v for k, v in RULES if k in o.name and (k.startswith("hank_") and o.name.startswith(k) or not k.startswith("hank_"))), None)
        dg = bpy.context.evaluated_depsgraph_get(); cur = tris(o.evaluated_get(dg).to_mesh())
        if not tgt:
            if cur <= 700: continue
            tgt = 140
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
fl = bpy.context.object; fl.name = "floor"; fl.data.materials.append(S.mat("hfloor", "2a2420", 0.8))
if fl.name not in sc.collection.objects: sc.collection.objects.link(fl)
for nm, loc, en in (("key", (-1.8, -2.2, 2.4), 500), ("fill", (2.2, -1.6, 1.3), 140), ("rim", (0.5, 2.2, 1.9), 280)):
    li = bpy.data.lights.new(nm, "AREA"); li.energy = en; li.size = 1.5
    lo = bpy.data.objects.new(nm, li); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
sc.render.engine = "BLENDER_EEVEE"
zs = [(o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == "MESH" and o.name != "floor" for c in o.bound_box]
result = {"polys": sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name != "floor"), "height": round(max(zs) - min(zs), 3), "objects": len(sc.objects)}
