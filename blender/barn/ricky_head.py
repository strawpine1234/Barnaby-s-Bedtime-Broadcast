"""Ricky's sculpted head: swaps only the head parts of ricky_v6.py. Exec after ricky_v6.py, in the same namespace
(ricky_v7.py does both). Body, feathers, tail and neck are left exactly as v6 builds them."""
HDIR = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/"
_h = open(HDIR + "hank_detail.py").read()
exec(_h[_h.index("def hit("):_h.index("def line(")], globals())

for n_ in ("ricky_head", "ricky_beak_up", "ricky_beak_lo", "ricky_eye_l", "ricky_eye_r", "ricky_pupil_l", "ricky_pupil_r",
           "ricky_comb", "ricky_wattle_l", "ricky_wattle_r", "ricky_lobe_l", "ricky_lobe_r"):
    o_ = bpy.data.objects.get(n_)
    if o_: bpy.data.objects.remove(o_, do_unlink=True)

NEW = []                                                        # (object, joint, triangle budget or None)
def put(ob, joint="ricky_neck", budget=None): NEW.append((ob, joint, budget)); return ob

M["redskin"] = S.mat("r_redskin", "a8141a", 0.42, noise=0.5, scale=520)
M["darkred"] = S.mat("r_darkred", "5c0a0e", 0.45, noise=0.3, scale=500)
M["lid"] = S.mat("r_lid", "8e1016", 0.4)
M["sclera"] = S.mat("r_sclera", "f4efe6", 0.12)
M["iris"] = S.mat("r_iris", "e08a12", 0.08)
M["glint"] = S.mat("r_glint", "ffffff", 0.1)
M["tongue"] = S.mat("r_tongue", "c8505a", 0.35)
M["mouth"] = S.mat("r_mouth", "3a0a0c", 0.5)
M["beakdark"] = S.mat("r_beakdark", "8a5a10", 0.35)

def dot(name, c, r, mat, scale=(1, 1, 1), d=None, sub=2):
    """A small ellipsoid; with d, its local -Y (the flattened axis) points along d."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = S.link_bm(name, bm, mat); o.location = c
    if d is not None:
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(Vector(d).normalized())
    return o

def decimated(ob, tgt):
    dg = bpy.context.evaluated_depsgraph_get(); cur = sum(len(p.vertices) - 2 for p in ob.evaluated_get(dg).to_mesh().polygons)
    if cur <= tgt: return
    m_ = ob.modifiers.new("dec", "DECIMATE"); m_.ratio = tgt / cur
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data
    ob.modifiers.clear(); ob.data = new
    for p in new.polygons: p.use_smooth = True
    bpy.data.meshes.remove(old)

# ---------------- skull: brow ridges, cheek pads, a wedge running into the beak, carved eye sockets ----------------
SC = Vector((0, -0.062, 0.93))
def skull_sdf(p):
    d = S.ell(p, tuple(SC), (0.071, 0.09, 0.086))
    brow = S.smin(S.ell(p, (-0.033, -0.110, 0.969), (0.026, 0.029, 0.012)), S.ell(p, (0.033, -0.110, 0.969), (0.026, 0.029, 0.012)), 0.012)
    cheek = S.smin(S.ell(p, (-0.040, -0.098, 0.906), (0.030, 0.038, 0.027)), S.ell(p, (0.040, -0.098, 0.906), (0.030, 0.038, 0.027)), 0.012)
    face = S.capsule(p, (0, -0.095, 0.930), (0, -0.138, 0.916), 0.040, 0.021)
    d = S.smin(d, brow, 0.022); d = S.smin(d, cheek, 0.022); d = S.smin(d, face, 0.025)
    return S.smax(d, 0.868 - p[2], 0.004)

def aim(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

EYES = {}
for s in (-1, 1):
    surf_ = hit(skull_sdf, SC, aim(s * 42, 13))
    d = aim(s * 23, 3)                                         # he looks mostly forward, like the others
    EYES[s] = (surf_ - aim(s * 42, 13) * 0.011, d)

# the brows are part of the skull: a tapered ridge arched over each socket
BROW_R = (0.0012, 0.0042, 0.0056, 0.0044, 0.0012)
BROWS = {s: [hit(skull_sdf, SC, aim(s * az, el), -0.0012) for az, el in ((15, 31), (27, 36), (40, 38), (53, 35), (66, 28))] for s in (-1, 1)}
def brow_sdf(p, s):
    d = None
    pts = list(zip(BROWS[s], BROW_R))
    for (a, ra), (b_, rb) in zip(pts, pts[1:]):
        c_ = S.capsule(p, tuple(a), tuple(b_), ra, rb); d = c_ if d is None else S.smin(d, c_, 0.003)
    return d

def head_sdf2(p):
    d = skull_sdf(p)
    for s in (-1, 1): d = S.smin(d, brow_sdf(p, s), 0.0035)
    for s in (-1, 1):
        c = EYES[s][0]
        d = S.smax(d, -S.ell(p, tuple(c), (0.0255, 0.0255, 0.0255)), 0.0035)
    return d
head = put(field("ricky_head", head_sdf2, (-0.12, -0.2, 0.85), (0.12, 0.1, 1.05), 0.0026, M["core"]), budget=5200)
decimated(head, 5200)
def paint_head(ob):
    me = ob.data
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); cols = []
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        face = float(np.clip((-0.062 - co.y) / 0.022, 0, 1) * np.clip((co.z - 0.878) / 0.016, 0, 1))
        c = np.array((0.30, 0.09, 0.04)) * (1 - face) + np.array((0.48, 0.045, 0.042)) * face
        for s in (-1, 1):                                      # darker skin inside and around each socket
            k = float(np.clip((0.036 - (co - EYES[s][0]).length) / 0.008, 0, 1))
            c = c * (1 - k) + np.array((0.24, 0.02, 0.03)) * k
        for s in (-1, 1):                                      # the brow ridges are a deeper red
            k = float(np.clip((0.0045 - float(brow_sdf((co.x, co.y, co.z), s))) / 0.004, 0, 1))
            c = c * (1 - k) + np.array((0.17, 0.012, 0.018)) * k
        cols.extend(lin(c))
    att.data.foreach_set("color", cols)
paint_head(head)

# ---------------- removable globe eyes, heavy red lids, crest brows ----------------
def lid(name, c, r, up, keep, mat):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=up * (r * keep), plane_no=up, clear_inner=True)   # a straight lid edge
    o = S.link_bm(name, bm, mat); o.location = c
    for p_ in o.data.polygons: p_.use_smooth = True
    so = o.modifiers.new("so", "SOLIDIFY"); so.thickness = 0.0022; so.offset = 1.0
    return o

for s, n in ((-1, "l"), (1, "r")):
    c, d = EYES[s]
    put(dot(f"ricky_eye_{n}", c, 0.0228, M["sclera"], sub=3))
    put(dot(f"ricky_iris_{n}", c + d * 0.0182, 0.0128, M["iris"], (1, 0.45, 1), d, sub=3))
    put(dot(f"ricky_pupil_{n}", c + d * 0.0230, 0.0066, M["pupil"], (1, 0.4, 1), d))
    put(dot(f"ricky_glint_{n}", c + d * 0.0250 + Vector((-s * 0.0035, 0, 0.0045)), 0.0026, M["glint"], (1, 0.4, 1), d, sub=1))
    up = Vector((s * 0.22, -0.05, 1)).normalized()
    put(lid(f"ricky_lid_up_{n}", c, 0.0236, up, 0.46, M["lid"]))
    put(lid(f"ricky_lid_lo_{n}", c, 0.0234, Vector((0, 0, -1)), 0.70, M["lid"]))
    # a scatter of little tubercles over the cheek
    for k, (az, el, r_) in enumerate(((28, -18, .0028), (41, -21, .0033), (55, -17, .0026), (35, -29, .0025), (50, -29, .0029))):
        put(dot(f"ricky_tubercle_{n}_{k}", hit(head_sdf2, SC, aim(s * az, el), -0.0017), r_, M["lid"], sub=2))
    # white ear lobe with a darker ear hole above it
    q = hit(head_sdf2, SC, aim(s * 92, -13), -0.001)
    put(dot(f"ricky_lobe_{n}", q, 0.0145, M["lobe"], (0.85, 0.34, 1.25), aim(s * 92, -13), sub=3))
    e_ = hit(head_sdf2, SC, aim(s * 90, 5), -0.0016)
    put(dot(f"ricky_earhole_{n}", e_, 0.0062, M["mouth"], (1, 0.35, 1), aim(s * 90, 5)))

# ---------------- beak: a hooked upper mandible with ridge and nostrils, a hollow hinged lower one ----------------
def chain(p, pts, k):
    d = None
    for (a, ra), (b_, rb) in zip(pts, pts[1:]):
        c_ = S.capsule(p, a, b_, ra, rb); d = c_ if d is None else S.smin(d, c_, k)
    return d
def beak_up_sdf(p):
    q = (p[0] * 0.82, p[1], p[2])
    d = chain(q, (((0, -0.126, 0.928), 0.0235), ((0, -0.164, 0.928), 0.017), ((0, -0.192, 0.916), 0.0100), ((0, -0.204, 0.897), 0.0034)), 0.006)
    return S.smax(d, np.where(p[1] > -0.190, 0.9085 + 0.10 * (p[1] + 0.126) * -0.1 - p[2], -1.0), 0.0016)
bu = put(field("ricky_beak_up", beak_up_sdf, (-0.04, -0.215, 0.885), (0.04, -0.10, 0.96), 0.0017, M["beak"]), budget=1300); decimated(bu, 1300)
def bh(origin, d, off): return hit(beak_up_sdf, origin, d, off, 0.05)
for s, n in ((-1, "l"), (1, "r")):
    q = bh((0, -0.149, 0.931), (s, 0, 0.28), -0.0009)
    put(dot(f"ricky_nostril_{n}", q, 0.0046, M["mouth"], (1.8, 0.25, 0.45), (s, -0.2, 0.25)))
    mouthline = [bh((0, y, 0.9115), (s, 0, -0.05), 0.0002) for y in (-0.128, -0.143, -0.158, -0.172, -0.184)]
    put(tube(f"ricky_beakline_{n}", mouthline, 0.0013, M["beakdark"], 5))
    # the jaw's hinge: a steel plate and bolt at each corner of the beak
    h_ = hit(head_sdf2, (0, -0.112, 0.905), (s * 0.62, -0.78, 0), 0.0008)
    put(dot(f"ricky_jawplate_{n}", h_, 0.0058, M["steel"], (1, 0.35, 1), (s * 0.62, -0.78, 0)))
    put(dot(f"ricky_jawbolt_{n}", h_ + Vector((s * 0.0014, -0.0017, 0)), 0.0027, M["dark"], (1, 0.55, 1), (s * 0.62, -0.78, 0), sub=1))

def beak_lo_sdf(p):
    q = (p[0] * 0.84, p[1], p[2])
    d = chain(q, (((0, -0.124, 0.897), 0.0175), ((0, -0.162, 0.897), 0.0115), ((0, -0.186, 0.901), 0.0042)), 0.006)
    d = S.smax(d, p[2] - 0.906, 0.0012)
    return S.smax(d, -S.ell(p, (0, -0.148, 0.908), (0.0095, 0.032, 0.0075)), 0.0012)
bl = put(field("ricky_beak_lo", beak_lo_sdf, (-0.04, -0.20, 0.875), (0.04, -0.10, 0.915), 0.0016, M["beak"]), "ricky_jaw", 800); decimated(bl, 800)
put(dot("ricky_mouthfloor", (0, -0.147, 0.9012), 0.02, M["mouth"], (0.5, 1.4, 0.12)), "ricky_jaw")
put(dot("ricky_tongue", (0, -0.15, 0.9028), 0.012, M["tongue"], (0.5, 2.0, 0.22)), "ricky_jaw")

# ---------------- comb and wattles, sculpted as soft flesh ----------------
def comb_sdf(p):
    q = (p[0] * 1.9, p[1], p[2])
    d = chain(q, (((0, -0.124, 0.978), 0.012), ((0, -0.095, 1.003), 0.017), ((0, -0.060, 1.010), 0.019), ((0, -0.028, 0.992), 0.013)), 0.012)
    for base, tip, rb, rt in (((-0.114, 0.990), (-0.127, 1.026), 0.0115, 0.0062), ((-0.095, 1.006), (-0.101, 1.050), 0.0125, 0.0068),
                              ((-0.072, 1.012), (-0.070, 1.062), 0.0128, 0.0070), ((-0.050, 1.008), (-0.040, 1.049), 0.0122, 0.0066),
                              ((-0.032, 0.995), (-0.015, 1.022), 0.0105, 0.0058)):
        d = S.smin(d, S.capsule(q, (0, base[0], base[1]), (0, tip[0], tip[1]), rb, rt), 0.0045)
    return d / 1.5
comb = put(field("ricky_comb", comb_sdf, (-0.025, -0.15, 0.955), (0.025, 0.0, 1.08), 0.0022, M["comb"]), budget=1800); decimated(comb, 1800)
for s, n in ((-1, "l"), (1, "r")):
    def wat(p, s=s):
        q = ((p[0] - s * 0.0135) * 1.8 + s * 0.0135, p[1], p[2])
        return chain(q, (((s * 0.0105, -0.122, 0.892), 0.0055), ((s * 0.0140, -0.125, 0.872), 0.0095), ((s * 0.0155, -0.124, 0.852), 0.0138)), 0.008) / 1.4
    w = put(field(f"ricky_wattle_{n}", wat, (s * 0.015 - 0.025, -0.15, 0.832), (s * 0.015 + 0.025, -0.10, 0.905), 0.002, M["comb"]), budget=420); decimated(w, 420)

# ---------------- short feathers over the back and crown, matching the body ----------------
P = Pile("ricky_f_crown", "russet")
for p, n in ring_points(head, lambda z: (0, -0.062), 0.900, 1.004, 0.014, 0.015, accept=lambda p, n: p[1] > -0.052 and abs(p[0]) < 0.075):
    if all((p - hit(head_sdf2, SC, aim(s * 92, -4), 0.0)).length > 0.024 for s in (-1, 1)):
        feather(P, p + n * 0.0112, n, 0.034, 0.0095, down=Vector((0, 0.55, -0.83)), tilt=0.002, n_len=3, yaw=0.07, bend=-0.004)   # roots sit on the skin
put(P.finish())

bpy.context.view_layer.update()
for ob, jn, _ in NEW:
    j = JT[jn]; ob.parent = j; ob.matrix_parent_inverse = j.matrix_world.inverted()
    JOINT_OF[ob.name] = jn
bpy.context.view_layer.update()
