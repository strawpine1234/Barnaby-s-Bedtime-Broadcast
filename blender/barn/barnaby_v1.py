"""Tape 1 Barnaby: the badger host as he first appeared, spotless. About 1.55 m with the hat.
Same build as ricky_v6.py / sally_v1.py / hank_v1.py: rigid parts on named joint empties, exposed ball joints.
Run barnaby_tex.py first, then exec this in the open Blender. Builds scene BARNABY from scratch. Faces -Y."""
import sys, math, random
sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

sc = bpy.data.scenes.get("BARNABY") or bpy.data.scenes.new("BARNABY")
bpy.context.window.scene = sc
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith(("b1_", "b1floor"))]:
    bpy.data.materials.remove(m)

B = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/"
TEX = B + "tex/"
def load(name):
    return bpy.data.images.get(name + ".png") or bpy.data.images.load(TEX + name + ".png")

def tmat(name, tex, scale, rough=0.6, metal=0.0, bump=0.25, mask_tex=None):
    """Box-projected texture; with mask_tex, vertices whose 'mk' attribute is 1 show that texture instead."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(t):
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = load(t); im.projection = "BOX"; im.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"]); return im.outputs["Color"]
    col = img(tex)
    if mask_tex:
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "mk"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(at.outputs["Fac"], mx.inputs[0]); nt.links.new(col, mx.inputs[6]); nt.links.new(img(mask_tex), mx.inputs[7])
        col = mx.outputs[2]
    nt.links.new(col, bs.inputs["Base Color"])
    bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = bump; bm_.inputs["Distance"].default_value = 0.003
    nt.links.new(col, bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    return m

M = {
 "head": tmat("b1_head", "t_badger_white", 12, 0.42, bump=0.35, mask_tex="t_badger_dark"),
 "white": tmat("b1_white", "t_badger_white", 12, 0.42, bump=0.35),
 "black": tmat("b1_black", "t_badger_dark", 12, 0.42, bump=0.35),
 "ear": tmat("b1_ear", "t_badger_dark", 12, 0.42, bump=0.35, mask_tex="t_badger_white"),
 "shirt": tmat("b1_shirt", "t_redshirt", 9, 0.6, bump=0.25, mask_tex="t_creamshirt"),
 "red": tmat("b1_red", "t_redshirt", 9, 0.6, bump=0.25),
 "cream": tmat("b1_creamcloth", "t_creamshirt", 9, 0.6, bump=0.25),
 "denim": tmat("b1_denim", "t_denim", 9, 0.7, bump=0.35),
 "felt": tmat("b1_felt", "t_felt", 7, 0.75, bump=0.3),
 "leather": tmat("b1_leather", "t_leather", 8, 0.35, bump=0.35),
 "boot": tmat("b1_boot", "t_boot", 8, 0.25, bump=0.35),
 "nose": S.mat("b1_nose", "121012", 0.14),
 "mouth": S.mat("b1_mouth", "5a1a20", 0.4),
 "tongue": S.mat("b1_tongue", "d0606c", 0.35),
 "tooth": S.mat("b1_tooth", "efe8d6", 0.18),
 "sclera": S.mat("b1_sclera", "f4efe6", 0.12),
 "iris": S.mat("b1_iris", "c98a22", 0.1),
 "pupil": S.mat("b1_pupil", "050505", 0.05),
 "pearl": S.mat("b1_pearl", "f3efe4", 0.12),
 "turq": S.mat("b1_turq", "18a89a", 0.15),
 "pinred": S.mat("b1_pinred", "b01820", 0.35),
 "stitch": S.mat("b1_stitch", "d9b46a", 0.6),
 "seam": S.mat("b1_seam", "241a16", 0.55),
 "brass": S.mat("b1_brass", "d0a040", 0.22, metal=1.0, noise=0.08, scale=300),
 "steel": S.mat("b1_steel", "a3a9b1", 0.28, metal=1.0, noise=0.1, scale=420),
 "dark": S.mat("b1_dark", "5a5f68", 0.5, metal=0.8),
 "rubber": S.mat("b1_rubber", "0d0d0f", 0.7),
 "cable": S.mat("b1_cable", "17171a", 0.5),
 "wire": S.mat("b1_wire", "8a1010", 0.5),
 "bone": S.mat("b1_bone", "5b6068", 0.36, metal=0.95, noise=0.25, scale=650),
}

# helpers shared with Sally (rod, field, A, box, torus, torus_dir, tube, ball, seg, skel_joint, bow) and Hank (dot, hit, line)
exec("\n".join(open(B + "sally_v1.py").read().split("\n")[66:164]), globals())
_h = open(B + "hank_detail.py").read()
exec(_h[_h.index("def dot("):_h.index('M["seam"]')], globals())
def unit(a, b): return (Vector(b) - Vector(a)).normalized()

# ---------------- triangle budget: small things get only as many faces as their size can show ----------------
def dot(name, c, r, mat, scale=(1, 1, 1), sub=1):
    big = r * max(scale)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1 if big < 0.0058 else 2 if big < 0.016 else 3, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = S.link_bm(name, bm, mat); o.location = c; return o

def torus(name, c, R, r, mat, rot=(0, 0, 0), seg=22, minor=6, _make=torus):
    return _make(name, c, R, r, mat, rot=rot, seg=max(8, min(22, int(R * 600))), minor=4 if r < 0.0045 else 6)

def rod(name, a, b, ra, rb, mat, seg=12, _make=rod):
    big = max(ra, rb)
    return _make(name, a, b, ra, rb, mat, min(seg, 6 if big < 0.007 else 10 if big < 0.03 else 14))

def line(joint, name, pts, r, mat, sides=5):
    pts = [tuple(p) for p in pts]
    if len(pts) > 40: pts = pts[:-1:2] + [pts[-1]]              # every other point is plenty for a trim cord
    return A(joint, tube(name, pts, r, mat, min(sides, 4 if r < 0.0036 else 5)))

def limb(name, a, b, ra, rb, ca, cb, mat, voxel=0.006):
    a, b = Vector(a), Vector(b); m = max(ra, rb) + 0.03
    lo = tuple(min(a[i], b[i]) - m for i in range(3)); hi = tuple(max(a[i], b[i]) + m for i in range(3))
    return field(name, lambda p: seg(p, a, b, ra, rb, ca, cb), lo, hi, voxel, mat)

def strip(name, joint, left, right, mat, thick=0.0025):
    """A flat band of cloth between two point rows, given a little thickness toward -Y."""
    bm = bmesh.new()
    rows = [[bm.verts.new(Vector(p) + Vector((0, off, 0))) for p in pts] for off in (-thick, 0.001) for pts in (left, right)]
    fl, fr, bl, br = rows
    for i in range(len(left) - 1):
        for a, b in ((fl, fr), (br, bl), (bl, fl), (fr, br)):
            bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    bm.faces.new((fl[0], bl[0], br[0], fr[0])); bm.faces.new((fl[-1], fr[-1], br[-1], bl[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return A(joint, S.link_bm(name, bm, mat, smooth=False))

def text(name, joint, body, size, loc, mat, rot=(90, 0, 0), extrude=0.0012):
    cu = bpy.data.curves.new(name, "FONT"); cu.resolution_u = 2; cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude
    tmp = bpy.data.objects.new(name + "_t", cu); sc.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); me.materials.clear(); me.materials.append(mat)
    ob.location = loc; ob.rotation_euler = [math.radians(a) for a in rot]; return A(joint, ob)

# ================= torso: shirt above the belt, jeans hips below, a short neck stub =================
BELT = 0.822
def body_sdf(p):
    pelvis = S.ell(p, (0, 0.0, 0.775), (0.135, 0.102, 0.09))
    waist = S.ell(p, (0, 0.0, 0.87), (0.126, 0.096, 0.12))
    chest = S.ell(p, (0, -0.012, 1.005), (0.172, 0.117, 0.138))
    sh = S.capsule(p, (-0.115, 0, 1.068), (0.115, 0, 1.068), 0.062, 0.062)
    d = S.smin(pelvis, waist, 0.05); d = S.smin(d, chest, 0.05); d = S.smin(d, sh, 0.045)
    d = S.smin(d, S.capsule(p, (0, -0.012, 1.09), (0, -0.018, 1.155), 0.064, 0.058), 0.025)
    return S.smax(d, p[2] - 1.15, 0.003)
shirt = field("barnaby_shirt", lambda p: S.smax(body_sdf(p), BELT - p[2], 0.002), (-0.22, -0.16, 0.80), (0.22, 0.14, 1.17), 0.0055, M["shirt"])
hips = field("barnaby_hips", lambda p: S.smax(body_sdf(p), p[2] - BELT, 0.002), (-0.18, -0.14, 0.67), (0.18, 0.14, 0.84), 0.006, M["denim"])

def front(x, z, off=0.0): return hit(body_sdf, (x, 0.0, z), (0, -1, 0), off)
def yoke_z(x): return 1.052 - 0.034 * abs(math.sin(math.pi * x / 0.115))       # the double-pointed western yoke
# button placket, pearl snaps, collar points
zs_ = np.linspace(0.832, 1.118, 26)
strip("barnaby_dt_placket", "barnaby_root", [front(-0.017, z, 0.001) for z in zs_], [front(0.017, z, 0.001) for z in zs_], M["cream"])
for k, z in enumerate((0.855, 0.907, 0.959, 1.011, 1.063)):
    p = front(0, z, 0.005)
    A("barnaby_root", dot(f"barnaby_dt_snaprim_{k}", tuple(p), 0.0095, M["brass"], (1, 0.35, 1), sub=2),
      dot(f"barnaby_dt_snap_{k}", (p.x, p.y - 0.0025, p.z), 0.0068, M["pearl"], (1, 0.45, 1), sub=2))
for sx in (-1, 1):
    strip(f"barnaby_dt_collar_{sx}", "barnaby_root",
          [(sx * 0.012, -0.078, 1.150), (sx * 0.020, front(sx * 0.020, 1.12, 0.017).y, 1.12)],
          [(sx * 0.068, -0.055, 1.146), (sx * 0.058, front(sx * 0.058, 1.095, 0.019).y, 1.095)], M["red"], 0.004)
# bolo tie: cord, turquoise stone in a brass setting, two tipped tails
for sx in (-1, 1):
    cord = [(sx * 0.055, -0.055, 1.14), front(sx * 0.035, 1.12, 0.012), front(sx * 0.008, 1.085, 0.014)]
    tail = [front(sx * 0.008, 1.075, 0.014), front(sx * 0.016, 1.035, 0.012), front(sx * 0.024, 0.99, 0.012)]
    line("barnaby_root", f"barnaby_dt_bolocord_{sx}", cord, 0.0036, M["leather"], 6)
    line("barnaby_root", f"barnaby_dt_bolotail_{sx}", tail, 0.0036, M["leather"], 6)
    t = tail[-1]
    A("barnaby_root", rod(f"barnaby_dt_bolotip_{sx}", tuple(t + Vector((0, 0, 0.004))), tuple(t + Vector((0, 0, -0.024))), 0.0048, 0.002, M["brass"], 10))
bs_ = front(0, 1.08, 0.016)
A("barnaby_root", dot("barnaby_dt_boloset", tuple(bs_), 0.027, M["brass"], (0.85, 0.35, 1.05), sub=2),
  dot("barnaby_dt_bolostone", (bs_.x, bs_.y - 0.008, bs_.z), 0.017, M["turq"], (0.8, 0.45, 1.1), sub=2))
# belt with a big oval buckle
def around(z, off): return [hit(body_sdf, (0, 0, z), (math.sin(a), -math.cos(a), 0), off) for a in np.linspace(0, 2 * math.pi, 65)]
for k, dz in enumerate((-0.012, 0.0, 0.012)):
    line("barnaby_root", f"barnaby_dt_belt_{k}", around(BELT + dz, 0.0015), 0.0072, M["leather"], 6)
bk = front(0, BELT, 0.013)
A("barnaby_root", dot("barnaby_dt_buckle", tuple(bk), 0.036, M["brass"], (1.35, 0.28, 0.92), sub=3),
  torus_dir("barnaby_dt_buckrim", (bk.x, bk.y - 0.009, bk.z), 0.027, 0.0028, M["steel"], (0, 1, 0)))
text("barnaby_dt_bb", "barnaby_root", "BB", 0.028, (bk.x, bk.y - 0.0105, bk.z), M["leather"])
for sx in (-1, 1):
    line("barnaby_root", f"barnaby_dt_jeanpocket_{sx}", [front(sx * x, z, 0.001) for x, z in ((0.04, 0.808), (0.055, 0.782), (0.08, 0.768), (0.108, 0.766))], 0.0018, M["stitch"], 4)
line("barnaby_root", "barnaby_dt_fly", [front(x, z, 0.001) for x, z in ((0.0, 0.808), (0.0, 0.76), (0.0, 0.72))], 0.0018, M["stitch"], 4)

exec(open(B + "barnaby_sheriff.py").read(), globals())

# ================= neck joint =================
A("barnaby_neck", rod("barnaby_neckpost", (0, -0.018, 1.12), (0, -0.02, 1.24), 0.022, 0.022, M["steel"], 16))
skel_joint("barnaby_neck", (0, -0.019, 1.17), (0, -0.02, 1.19), (0, -0.018, 1.15), 0.056, 0.055, 0.03, "barnaby_neck", "barnaby_root", pin_len=0.045)

# ================= head: broad badger skull, tapering snout, hinged jaw =================
def head_sdf(p):
    skull = S.ell(p, (0, -0.018, 1.30), (0.122, 0.115, 0.112))
    cheek = S.smin(S.ell(p, (-0.082, -0.045, 1.262), (0.058, 0.058, 0.048)), S.ell(p, (0.082, -0.045, 1.262), (0.058, 0.058, 0.048)), 0.02)
    snout = S.capsule(p, (0, -0.09, 1.284), (0, -0.235, 1.256), 0.068, 0.035)
    brow = S.smin(S.ell(p, (-0.052, -0.112, 1.35), (0.038, 0.032, 0.016)), S.ell(p, (0.052, -0.112, 1.35), (0.038, 0.032, 0.016)), 0.02)
    d = S.smin(skull, cheek, 0.03); d = S.smin(d, snout, 0.035); d = S.smin(d, brow, 0.025)
    d = S.smin(d, S.capsule(p, (0, -0.02, 1.215), (0, -0.02, 1.26), 0.06, 0.07), 0.025)
    for sx in (-1, 1):
        d = S.smax(d, -S.ell(p, (sx * 0.052, -0.124, 1.318), (0.028, 0.028, 0.028)), 0.003)
    d = S.smax(d, np.where(p[1] < -0.07, 1.236 - p[2], -1.0), 0.003)
    return S.smax(d, 1.19 - p[2], 0.004)
head = field("barnaby_head", head_sdf, (-0.18, -0.30, 1.18), (0.18, 0.12, 1.43), 0.0042, M["head"])
A("barnaby_neck", head)

def jaw_sdf(p):
    d = S.smin(S.ell(p, (0, -0.092, 1.222), (0.074, 0.072, 0.033)), S.capsule(p, (0, -0.13, 1.218), (0, -0.226, 1.222), 0.036, 0.025), 0.03)
    d = S.smax(d, p[2] - 1.244, 0.002)
    return S.smax(d, -S.ell(p, (0, -0.14, 1.245), (0.036, 0.088, 0.025)), 0.003)
jaw = field("barnaby_jawbowl", jaw_sdf, (-0.12, -0.28, 1.17), (0.12, 0.0, 1.26), 0.0038, M["white"])
A("barnaby_jaw", jaw)
A("barnaby_jaw", dot("barnaby_dt_mouthfloor", (0, -0.14, 1.232), 0.08, M["mouth"], (0.46, 1.0, 0.1), sub=3),
  dot("barnaby_dt_tongue", (0, -0.15, 1.2345), 0.04, M["tongue"], (0.55, 1.5, 0.2), sub=3))
for k in range(8):                                    # rounded teeth; only the badger canines come to a point
    a = math.radians(-63 + 18 * k)
    x, y = math.sin(a) * 0.027, -0.2 - math.cos(a) * 0.028
    A("barnaby_jaw", dot(f"barnaby_dt_ltooth_{k}", (x, y, 1.243), 0.0056, M["tooth"], (0.85, 0.75, 1.25), sub=2))
    A("barnaby_neck", dot(f"barnaby_dt_utooth_{k}", (x * 1.12, y - 0.004, 1.2345), 0.0058, M["tooth"], (0.85, 0.75, 1.2), sub=2))
for sx in (-1, 1):
    A("barnaby_neck", rod(f"barnaby_dt_canine_{sx}", (sx * 0.029, -0.214, 1.238), (sx * 0.030, -0.217, 1.212), 0.0062, 0.0016, M["tooth"], 10))
    A("barnaby_jaw", box(f"barnaby_jawplate{sx}", (sx * 0.0765, -0.062, 1.233), (0.004, 0.024, 0.034), M["steel"], bevel=0.001),
      dot(f"barnaby_dt_jawbolt_{sx}", (sx * 0.0795, -0.062, 1.233), 0.0062, M["steel"], (0.5, 1, 1), sub=1))
# nose with nostrils and the line down to the lip
A("barnaby_neck", dot("barnaby_dt_nose", (0, -0.262, 1.264), 0.027, M["nose"], (1.1, 0.8, 0.8), sub=3))
for sx in (-1, 1):
    A("barnaby_neck", dot(f"barnaby_dt_nostril_{sx}", (sx * 0.0115, -0.282, 1.263), 0.0068, M["pupil"], (0.6, 0.35, 1.0), sub=2))
line("barnaby_neck", "barnaby_dt_philtrum", [(0, -0.277, 1.249), (0, -0.272, 1.238)], 0.0016, M["seam"])
for sx in (-1, 1):
    lip = [hit(head_sdf, (0, y, 1.248), (sx, 0, -0.18), 0.0005) for y in np.linspace(-0.245, -0.10, 20)]
    line("barnaby_neck", f"barnaby_dt_lip_{sx}", lip, 0.0021, M["seam"])
    for r in range(3):
        for c_ in range(4):
            a = math.radians(-12 + 15 * r)
            p = hit(head_sdf, (0, -0.19 - 0.012 * c_ - 0.002 * r, 1.262), (sx * math.cos(a), 0, math.sin(a)), 0.0002)
            A("barnaby_neck", dot(f"barnaby_dt_follicle_{sx}_{r}_{c_}", tuple(p), 0.0019, M["seam"], sub=0))
# eyes: removable globes with amber irises, friendly upper lids and brows
for sx in (-1, 1):
    ex, ey, ez = sx * 0.052, -0.124, 1.318
    A("barnaby_neck", dot(f"barnaby_dt_eyeball_{sx}", (ex, ey, ez), 0.0248, M["sclera"], sub=3),
      dot(f"barnaby_dt_iris_{sx}", (ex - sx * 0.002, ey - 0.0185, ez - 0.001), 0.0128, M["iris"], (1, 0.5, 1), sub=3),
      dot(f"barnaby_dt_pupil_{sx}", (ex - sx * 0.002, ey - 0.0232, ez - 0.001), 0.0064, M["pupil"], (1, 0.45, 1), sub=2),
      dot(f"barnaby_dt_glint_{sx}", (ex - sx * 0.006, ey - 0.0258, ez + 0.0045), 0.0027, M["pearl"], (1, 0.4, 1), sub=1),
      dot(f"barnaby_dt_lid_{sx}", (ex, ey + 0.001, ez + 0.0228), 0.0265, M["black"], (1.0, 1.0, 0.28), sub=3))
    brow = [hit(head_sdf, (0, -0.03, 1.30), Vector((sx * x, -0.14, z)) - Vector((0, -0.03, 1.30)), 0.001) for x, z in ((0.024, 1.356), (0.04, 1.366), (0.056, 1.367), (0.072, 1.357))]
    line("barnaby_neck", f"barnaby_dt_brow_{sx}", brow, 0.0042, M["white"], 7)
# round ears with pale rims
for sx in (-1, 1):
    n = "l" if sx < 0 else "r"; c = (sx * 0.122, -0.012, 1.368)
    def ear(p, c=c):
        d = S.ell(p, c, (0.041, 0.022, 0.043))
        return S.smax(d, -S.ell(p, (c[0], c[1] - 0.022, c[2] + 0.002), (0.027, 0.02, 0.029)), 0.003)
    A(f"barnaby_ear_{n}", field(f"barnaby_ear_{n}", ear, (c[0] - 0.06, c[1] - 0.05, c[2] - 0.06), (c[0] + 0.06, c[1] + 0.04, c[2] + 0.06), 0.0034, M["ear"]))

# ---------------- cowboy hat ----------------
HZ = 1.388
def hat_mesh():
    prof = [(0.02, 0.108), (0.35, 0.112), (0.62, 0.128), (0.82, 0.122), (0.94, 0.098), (1.0, 0.045), (1.03, 0.004),
            (1.18, 0.0), (1.42, 0.0), (1.66, 0.0), (1.9, 0.002), (2.02, 0.006)]
    N = 44; bm = bmesh.new(); rings = []
    for r, h in prof:
        ring = []
        for i in range(N):
            a = 2 * math.pi * i / N; cx, cy = math.cos(a), math.sin(a)
            out = max(0.0, r - 1.03)
            z = HZ + h + out * out * (0.066 * cx * cx - 0.016 * cy * cy)
            if h > 0.09:                                       # the crown's front-to-back crease and front pinch
                z -= 0.026 * math.exp(-(r * cx / 0.3) ** 2) * (1 if r < 0.8 else 0.3)
            pinch = 1.0 - (0.12 * math.exp(-((a - 3 * math.pi / 2 - 0.6) / 0.35) ** 2) + 0.12 * math.exp(-((a - 3 * math.pi / 2 + 0.6) / 0.35) ** 2)) * (1 if h > 0.04 else 0)
            ring.append(bm.verts.new((cx * 0.106 * r * pinch, -0.016 + cy * 0.106 * r * pinch, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(N):
            bm.faces.new((r0[i], r0[(i + 1) % N], r1[(i + 1) % N], r1[i]))
    bm.faces.new(rings[0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rim = [v.co.copy() for v in rings[-1]]
    return S.link_bm("barnaby_dt_hat", bm, M["felt"]), rim
hat, rim = hat_mesh()
A("barnaby_neck", hat)
A("barnaby_neck", tube("barnaby_dt_hatrim", rim + [rim[0]], 0.0052, M["leather"], 5))   # every point: the brim edge is a silhouette
for k, (dz, r_) in enumerate(((0.018, 0.0036), (0.027, 0.0042), (0.036, 0.0036))):
    band = [(math.cos(a) * 0.1095 * (1.0 - dz * 0.35), -0.016 + math.sin(a) * 0.1095 * (1.0 - dz * 0.35), HZ + dz) for a in np.linspace(0, 2 * math.pi, 57)]
    line("barnaby_neck", f"barnaby_dt_hatband_{k}", band, r_, M["leather"], 6)
A("barnaby_neck", dot("barnaby_dt_hatbadge", (0, -0.125, HZ + 0.028), 0.017, M["brass"], (1.1, 0.35, 1.0), sub=2))
text("barnaby_dt_hatstar", "barnaby_neck", "★", 0.022, (0, -0.1325, HZ + 0.029), M["steel"])

# ================= arms: short sleeve, ball elbow, black fur forearm, ball wrist, four-fingered hand =================
for s in (-1, 1):
    n = "l" if s < 0 else "r"; J = lambda name, n=n: f"barnaby_{name}_{n}"
    Sh = Vector((s * 0.232, 0.0, 1.062)); E = Vector((s * 0.287, 0.006, 0.862)); W = Vector((s * 0.305, -0.028, 0.672))
    u1, u2 = unit(Sh, E), unit(E, W)
    # shoulder: bracket from the body to a ball the sleeve hangs on
    A("barnaby_root", rod(J("shbracket"), (s * 0.13, 0, 1.062), (s * 0.19, 0, 1.064), 0.024, 0.024, M["steel"], 14),
      dot(J("dt_shball"), (s * 0.192, 0, 1.064), 0.033, M["bone"], sub=3))
    A(J("arm"), rod(J("shsocket"), (s * 0.20, 0, 1.064), tuple(Sh), 0.026, 0.045, M["bone"], 16))
    A(J("arm"), limb(J("upperarm"), Sh, E, 0.067, 0.054, 0.0, 0.03, M["red"]))
    for k, (t, m_, r_) in enumerate(((0.74, "cream", 0.0075), (0.64, "cream", 0.003))):
        p = Sh.lerp(E, t); rr = 0.067 + (0.054 - 0.067) * t
        A(J("arm"), torus_dir(J(f"dt_cuff{k}"), tuple(p), rr + 0.0012, r_, M[m_], tuple(u1)))
    A(J("fore"), limb(J("forearm"), E, W, 0.054, 0.041, 0.03, 0.024, M["black"]))
    A(J("fore"), torus_dir(J("dt_wristcuff"), tuple(W - u2 * 0.034), 0.0445, 0.007, M["leather"], tuple(u2)),
      dot(J("dt_wriststud"), tuple(W - u2 * 0.034 + Vector((0, -0.05, 0))), 0.0072, M["brass"], (1, 0.5, 1), sub=1))
    skel_joint(f"barnaby_elbow_{n}", tuple(E), tuple(E - u1 * 0.03), tuple(E + u2 * 0.03), 0.052, 0.05, 0.03, J("arm"), J("fore"), pin_len=0.046)
    A(J("fore"), dot(J("dt_wristball"), tuple(W), 0.023, M["bone"], sub=3))
    A(J("hand"), rod(J("wristpost"), tuple(W), tuple(W + Vector((0, 0, -0.035))), 0.017, 0.021, M["steel"], 14))
    P = W + Vector((0, -0.004, -0.062))
    def palm(p, P=P): return S.smin(S.ell(p, tuple(P), (0.024, 0.04, 0.036)), S.ell(p, (P.x, P.y, P.z + 0.022), (0.022, 0.03, 0.02)), 0.012)
    A(J("hand"), field(J("palm"), palm, (P.x - 0.05, P.y - 0.06, P.z - 0.05), (P.x + 0.05, P.y + 0.06, P.z + 0.06), 0.0036, M["black"]))
    # three fingers and a thumb: padded segments with a steel knuckle between
    for f, fy in enumerate((-0.026, 0.0, 0.026)):
        a_ = Vector((P.x, P.y + fy, P.z - 0.028)); b_ = a_ + Vector((-s * 0.003, fy * 0.12, -0.036)); c_ = b_ + Vector((-s * 0.017, 0, -0.026))
        A(J("hand"), rod(J(f"dt_f{f}a"), tuple(a_), tuple(b_), 0.0125, 0.0112, M["black"], 12), dot(J(f"dt_f{f}k"), tuple(b_), 0.0105, M["steel"], sub=2),
          rod(J(f"dt_f{f}b"), tuple(b_), tuple(c_), 0.0108, 0.0098, M["black"], 12), dot(J(f"dt_f{f}t"), tuple(c_), 0.0102, M["black"], sub=2))
    a_ = Vector((P.x - s * 0.008, P.y - 0.032, P.z + 0.004)); b_ = a_ + Vector((-s * 0.008, -0.024, -0.026)); c_ = b_ + Vector((-s * 0.012, -0.002, -0.026))
    A(J("hand"), rod(J("dt_tha"), tuple(a_), tuple(b_), 0.0135, 0.012, M["black"], 12), dot(J("dt_thk"), tuple(b_), 0.011, M["steel"], sub=2),
      rod(J("dt_thb"), tuple(b_), tuple(c_), 0.0115, 0.0102, M["black"], 12), dot(J("dt_tht"), tuple(c_), 0.0106, M["black"], sub=2))

# ================= legs: jeans, ball knee, spurred cowboy boots =================
for s in (-1, 1):
    n = "l" if s < 0 else "r"; J = lambda name, n=n: f"barnaby_{name}_{n}"
    x = s * 0.082
    H = Vector((x, 0.0, 0.752)); K = Vector((x * 1.08, -0.002, 0.452)); An = Vector((x * 1.12, 0.012, 0.15))
    u1, u2 = unit(H, K), unit(K, An)
    A(J("thigh"), limb(J("thighcore"), H, K, 0.082, 0.064, 0.0, 0.031, M["denim"]))
    A(J("shin"), limb(J("shincore"), K, An, 0.063, 0.055, 0.031, 0.0, M["denim"]))
    skel_joint(f"barnaby_knee_{n}", tuple(K), tuple(K - u1 * 0.031), tuple(K + u2 * 0.031), 0.062, 0.06, 0.033, J("thigh"), J("shin"), pin_len=0.05)
    for jn, a, b, ra, rb in ((J("thigh"), H, K, 0.082, 0.064), (J("shin"), K, An, 0.063, 0.055)):
        L = (b - a).length
        seam = [a.lerp(b, t) + Vector((s * (ra + (rb - ra) * t + 0.0006), 0, 0)) for t in np.linspace(0.14, 1 - 0.034 / L, 12)]
        if jn == J("shin"): seam = [a.lerp(b, t) + Vector((s * (ra + (rb - ra) * t + 0.0006), 0, 0)) for t in np.linspace(0.034 / L, 0.78, 12)]
        line(jn, jn + "_dt_seam", seam, 0.0017, M["stitch"], 4)
    bx = x * 1.12
    def boot(p, x=bx):
        vamp = S.capsule(p, (x, 0.005, 0.062), (x, -0.105, 0.044), 0.052, 0.036)
        toe = S.capsule(p, (x, -0.11, 0.04), (x, -0.17, 0.034), 0.034, 0.012)
        shaft = S.capsule(p, (x, 0.012, 0.075), (x, 0.014, 0.215), 0.058, 0.072)
        heel = S.rbox(p, (x, 0.043, 0.028), (0.034, 0.03, 0.028), 0.006)
        d = S.smin(vamp, toe, 0.015); d = S.smin(d, shaft, 0.025); d = S.smin(d, heel, 0.008)
        top = p[2] - (0.222 - 0.028 * np.exp(-((p[0] - x) / 0.022) ** 2))      # the scalloped V at the front and back
        return S.smax(S.smax(d, -p[2], 0.003), top, 0.003)
    A(J("foot"), field(J("boot"), boot, (bx - 0.09, -0.21, -0.01), (bx + 0.09, 0.11, 0.24), 0.0045, M["boot"]))
    def bh(y, z, off, x=bx): return hit(boot, (x, y, z), (s, 0, 0), off, 0.12)
    line(J("foot"), J("dt_bootstitch"), [bh(y, z, 0.0008) for y, z in ((0.04, 0.17), (0.02, 0.19), (-0.0, 0.165), (0.012, 0.13), (0.024, 0.165), (0.004, 0.185))], 0.0016, M["stitch"], 4)
    line(J("foot"), J("dt_welt"), [bh(y, 0.014, 0.001) for y in np.linspace(-0.145, 0.055, 24)], 0.0026, M["stitch"], 4)
    A(J("foot"), box(J("dt_toecap"), (bx, -0.168, 0.034), (0.019, 0.016, 0.019), M["brass"], bevel=0.007))
    # spur: strap, yoke, and a spinning rowel
    A(J("foot"), torus(J("dt_spurstrap"), (bx, 0.018, 0.082), 0.0605, 0.0058, M["leather"]),
      rod(J("dt_spurneck"), (bx, 0.07, 0.074), (bx, 0.112, 0.066), 0.0058, 0.0044, M["brass"], 10),
      rod(J("dt_rowelaxle"), (bx - 0.009, 0.114, 0.066), (bx + 0.009, 0.114, 0.066), 0.0036, 0.0036, M["steel"], 8))
    for k in range(8):
        a = 2 * math.pi * k / 8
        A(J("foot"), rod(J(f"dt_rowel{k}"), (bx, 0.114, 0.066), (bx, 0.114 + 0.022 * math.cos(a), 0.066 + 0.022 * math.sin(a)), 0.0042, 0.0012, M["steel"], 6))

# ================= rig =================
root = bpy.data.objects.new("barnaby_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"barnaby_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = loc
    bpy.context.view_layer.update()
    e.parent = JT[parent]; e.matrix_parent_inverse = JT[parent].matrix_world.inverted(); JT[name] = e
    bpy.context.view_layer.update()
joint("barnaby_neck", (0, -0.019, 1.17), "barnaby_root")
joint("barnaby_jaw", (0, -0.062, 1.233), "barnaby_neck")
for s, n in ((-1, "l"), (1, "r")):
    joint(f"barnaby_ear_{n}", (s * 0.11, -0.012, 1.34), "barnaby_neck")
    joint(f"barnaby_arm_{n}", (s * 0.192, 0, 1.064), "barnaby_root")
    joint(f"barnaby_fore_{n}", (s * 0.287, 0.006, 0.862), f"barnaby_arm_{n}")
    joint(f"barnaby_hand_{n}", (s * 0.305, -0.028, 0.672), f"barnaby_fore_{n}")
    joint(f"barnaby_thigh_{n}", (s * 0.082, 0, 0.752), "barnaby_root")
    joint(f"barnaby_shin_{n}", (s * 0.0886, -0.002, 0.452), f"barnaby_thigh_{n}")
    joint(f"barnaby_foot_{n}", (s * 0.0918, 0.012, 0.15), f"barnaby_shin_{n}")
bpy.context.view_layer.update()
for ob in list(sc.objects):
    if ob.type != "MESH" or not ob.name.startswith("barnaby_"): continue
    j = JT[JOINT_OF.get(ob.name, "barnaby_root")]
    ob.parent = j; ob.matrix_parent_inverse = j.matrix_world.inverted()
bpy.context.view_layer.update()

def pose(**kw):
    """pose(arm_l=(forward, out), fore_l=(bend,), hand_l=(bend,), thigh_l=(forward,), shin_l=(bend,), neck=(nod, tilt, turn), jaw=(open,)) in radians."""
    for e in JT.values():
        if e.name != "barnaby_root": e.rotation_euler = (0, 0, 0)
    for k, v in kw.items():
        sg = -1 if k.endswith("_l") else 1
        e = JT["barnaby_" + k]
        if k.startswith("arm"): e.rotation_euler = (-v[0], -sg * (v[1] if len(v) > 1 else 0), 0)
        elif k.startswith("shin"): e.rotation_euler = (v[0], 0, 0)
        elif k == "neck": e.rotation_euler = tuple(v)
        elif k == "jaw": e.rotation_euler = (v[0], 0, 0)
        else: e.rotation_euler = (-v[0], 0, 0)
    bpy.context.view_layer.update()

JT["barnaby_neck"].scale = (1.14, 1.14, 1.14)            # a big host's head
for n_ in ("l", "r"): JT[f"barnaby_hand_{n_}"].scale = (1.22, 1.22, 1.22)
bpy.context.view_layer.update()

# ================= keep every part light, then paint the markings =================
def tris(m): return sum(len(p.vertices) - 2 for p in m.polygons)
RULES = {"barnaby_vest": 7000, "barnaby_shirt": 3500, "barnaby_hips": 900, "barnaby_head": 8500, "barnaby_jawbowl": 1800, "barnaby_ear_l": 600, "barnaby_ear_r": 600}
def lighten():
    for o in list(sc.objects):
        if o.type != "MESH" or "_dt_" in o.name: continue
        tgt = RULES.get(o.name)
        if tgt is None:
            tgt = 700 if "boot" in o.name else 350 if "palm" in o.name else 360 if any(k in o.name for k in ("arm", "core")) else None
        dg = bpy.context.evaluated_depsgraph_get(); cur = tris(o.evaluated_get(dg).to_mesh())
        if tgt is None:
            if cur <= 200: continue
            tgt = 120
        if cur <= tgt: continue
        d = o.modifiers.new("dec", "DECIMATE"); d.ratio = tgt / cur
        dg = bpy.context.evaluated_depsgraph_get()
        new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data
        o.modifiers.clear(); o.data = new
        for p in new.polygons: p.use_smooth = True
        bpy.data.meshes.remove(old)
lighten()

def paint_mask(name, fn):
    me = bpy.data.objects[name].data
    at = me.attributes.get("mk") or me.attributes.new("mk", "FLOAT", "POINT")
    at.data.foreach_set("value", [min(1.0, max(0.0, fn(v.co))) for v in me.vertices])

# the badger's two black stripes: from beside the nose, over each eye, back past the ear
STRIPE = [((0.022, -0.235, 1.274), 0.01), ((0.04, -0.175, 1.306), 0.024), ((0.054, -0.122, 1.325), 0.046),
          ((0.078, -0.07, 1.352), 0.047), ((0.100, -0.015, 1.362), 0.05), ((0.09, 0.07, 1.34), 0.048)]
def stripes(co):
    q = Vector((abs(co.x), co.y, co.z)); best = 9.0
    for (a, wa), (b, wb) in zip(STRIPE, STRIPE[1:]):
        a, b = Vector(a), Vector(b); ab = b - a
        t = min(1.0, max(0.0, (q - a).dot(ab) / ab.length_squared))
        best = min(best, (q - a - ab * t).length - (wa + (wb - wa) * t))
    return 0.5 - best / 0.005
paint_mask("barnaby_head", stripes)
paint_mask("barnaby_shirt", lambda co: 0.5 + (co.z - yoke_z(co.x)) / 0.004)
for n, s in (("l", -1), ("r", 1)):
    paint_mask(f"barnaby_ear_{n}", lambda co, s=s: 0.5 + (math.hypot(co.x - s * 0.122, co.z - 1.368) - 0.031) / 0.004 if co.z > 1.37 else 0.0)

# ================= stage =================
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "floor"; fl.data.materials.append(S.mat("b1floor", "2a2420", 0.8))
if fl.name not in sc.collection.objects: sc.collection.objects.link(fl)
for nm, loc, en in (("key", (-1.8, -2.4, 2.8), 600), ("fill", (2.4, -1.8, 1.5), 170), ("rim", (0.5, 2.4, 2.2), 320)):
    li = bpy.data.lights.new(nm, "AREA"); li.energy = en; li.size = 1.5
    lo = bpy.data.objects.new(nm, li); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
sc.render.engine = "BLENDER_EEVEE"
zs = [(o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == "MESH" and o.name != "floor" for c in o.bound_box]
result = {"polys": sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name != "floor"), "height": round(max(zs) - min(zs), 3), "objects": len(sc.objects)}
