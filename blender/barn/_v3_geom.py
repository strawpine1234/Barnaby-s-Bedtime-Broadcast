# ---------------- machinery materials and helpers ----------------
M["steel"] = S.mat("r_steel", "a3a9b1", 0.3, metal=1.0, noise=0.12, scale=420)
M["dark"] = S.mat("r_dark", "2c2f35", 0.42, metal=0.9)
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
neckcol = rod("ricky_neckpost", (0, -0.037, 0.80), (0, -0.045, 0.885), 0.03, 0.03, M["steel"], 16)
A("ricky_neck", neckcol)
A("ricky_root", torus("ricky_gimbal_low", (0, -0.04, 0.835), 0.045, 0.006, M["steel"]), box("ricky_neck_servo", (0, 0.002, 0.835), (0.05, 0.03, 0.04), M["dark"]))
A("ricky_neck", torus("ricky_gimbal_up", (0, -0.046, 0.87), 0.042, 0.006, M["brass"], rot=(8, 0, 0)))
for s in (-1, 1):
    A("ricky_root", rod(f"ricky_neck_ram_{s}", (s * 0.028, -0.01, 0.83), (s * 0.03, -0.02, 0.862), 0.008, 0.008, M["dark"], 8))
    A("ricky_neck", rod(f"ricky_neck_rod_{s}", (s * 0.03, -0.02, 0.85), (s * 0.03, -0.03, 0.875), 0.005, 0.005, M["steel"], 8))
A("ricky_neck", tube("ricky_neck_cable", [(0.015, -0.06, 0.86), (0.035, -0.05, 0.85), (0.04, -0.03, 0.835), (0.02, -0.01, 0.825)], 0.004, M["cable"]))
A("ricky_root", torus("ricky_neck_lip", (0, -0.034, 0.828), 0.052, 0.007, M["steel"]))

# ---------------- legs: thigh (feathered), exposed knee, boot shaft, ankle, foot ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.065; J = lambda name, n=n: f"ricky_{name}_{n}"
    def thigh(p, x=x):
        d = S.capsule(p, (x, 0.0, 0.49), (x * 1.03, 0.005, 0.36), 0.062, 0.053)
        return S.smax(d, 0.325 - p[2], 0.004)
    th = field(f"ricky_thigh_{n}", thigh, (x - 0.1, -0.1, 0.30), (x + 0.1, 0.1, 0.56), 0.008, M["core"]); paint_core(th, False); A(J("thigh"), th)
    def shin(p, x=x):
        d = S.capsule(p, (x, 0.012, 0.285), (x, 0.012, 0.13), 0.049, 0.047)
        return S.smax(S.smax(d, p[2] - 0.262, 0.003), 0.122 - p[2], 0.003)
    sh_ = field(f"ricky_shin_{n}", shin, (x - 0.09, -0.07, 0.10), (x + 0.09, 0.1, 0.29), 0.006, M["boot"]); A(J("shin"), sh_)
    def foot(p, x=x):
        fo = S.capsule(p, (x, 0.0, 0.065), (x, -0.105, 0.042), 0.041, 0.032)
        toe = S.ell(p, (x, -0.125, 0.04), (0.038, 0.05, 0.03))
        heel = S.rbox(p, (x, 0.04, 0.03), (0.04, 0.035, 0.03), 0.008)
        ank = S.ell(p, (x, 0.012, 0.095), (0.047, 0.052, 0.04))
        d = S.smin(fo, toe, 0.02); d = S.smin(d, heel, 0.01); d = S.smin(d, ank, 0.015)
        return S.smax(S.smax(d, -p[2], 0.004), p[2] - 0.122, 0.003)
    ft = field(f"ricky_foot_{n}", foot, (x - 0.09, -0.2, 0.0), (x + 0.09, 0.1, 0.13), 0.006, M["boot"]); A(J("foot"), ft)
    A(J("foot"), rod(J("spur"), (x, 0.062, 0.075), (x, 0.115, 0.07), 0.015, 0.004, M["brass"], 10),
      S.cylinder(J("rowel"), (x, 0.118, 0.07), 0.021, 0.006, M["brass"], rot=(0, 90, 0)),
      S.sphere(J("toecap"), (x, -0.138, 0.043), 0.036, M["brass"], scale=(0.9, 1.15, 0.8)))
    # knee: clevis plates on the thigh, an axle and two steel rods on the shin, a ram, a spring, cables
    kz = 0.2935
    for sx in (-1, 1):
        A(J("thigh"), box(J(f"knee_plate{sx}"), (x + sx * 0.058, 0.005, kz + 0.012), (0.008, 0.07, 0.085), M["steel"]))
        A(J("shin"), S.sphere(J(f"knee_bolt{sx}"), (x + sx * 0.066, 0.005, kz), 0.011, M["brass"], scale=(0.5, 1, 1)))
    A(J("shin"), rod(J("knee_axle"), (x - 0.062, 0.005, kz), (x + 0.062, 0.005, kz), 0.011, 0.011, M["steel"], 12))
    for sx in (-1, 1):
        A(J("shin"), rod(J(f"knee_rod{sx}"), (x + sx * 0.022, 0.03, 0.264), (x + sx * 0.022, 0.03, 0.322), 0.008, 0.008, M["steel"], 8))
        A(J("thigh"), rod(J(f"knee_ram{sx}"), (x + sx * 0.022, -0.04, 0.36), (x + sx * 0.022, -0.04, 0.31), 0.0145, 0.0145, M["dark"], 10))
        A(J("shin"), rod(J(f"knee_piston{sx}"), (x + sx * 0.022, -0.04, 0.318), (x + sx * 0.022, -0.04, 0.265), 0.0075, 0.0075, M["steel"], 8))
    A(J("shin"), spring(J("knee_spring"), (x, 0.045, 0.264), (x, 0.045, 0.322), 0.016, 0.0036, 5, M["dark"]))
    A(J("shin"), tube(J("knee_cable"), [(x - 0.03, 0.025, 0.322), (x - 0.045, 0.03, 0.30), (x - 0.04, 0.03, 0.285), (x - 0.03, 0.02, 0.264)], 0.0045, M["cable"]),
      tube(J("knee_wire"), [(x + 0.03, 0.02, 0.322), (x + 0.048, 0.025, 0.30), (x + 0.043, 0.025, 0.285), (x + 0.03, 0.015, 0.264)], 0.0035, M["wire"]))
    A(J("shin"), torus(J("boot_collar"), (x, 0.012, 0.262), 0.052, 0.0065, M["brass"]), torus(J("ankle_ring"), (x, 0.012, 0.122), 0.052, 0.0065, M["steel"]))
    A(J("shin"), rod(J("ankle_pin"), (x - 0.056, 0.012, 0.122), (x + 0.056, 0.012, 0.122), 0.008, 0.008, M["steel"], 10))
    # hip: ball housing on the pelvis, collar on the thigh
    A("ricky_root", S.sphere(J("hip_ball"), (x, 0.0, 0.5), 0.045, M["steel"]))
    A(J("thigh"), torus(J("hip_collar"), (x, 0.0, 0.485), 0.058, 0.007, M["steel"]))

# ---------------- arms: upper arm, exposed elbow, forearm, wrist, hand ----------------
for s, n in ((-1, "l"), (1, "r")):
    Sh = Vector((s * 0.19, 0.0, 0.765)); E = Vector((s * 0.235, 0.005, 0.58)); W = Vector((s * 0.245, -0.03, 0.41))
    J = lambda name, n=n: f"ricky_{name}_{n}"
    up_ = field(J("arm"), lambda p, Sh=Sh, E=E: seg(p, Sh, E, 0.05, 0.041, cut_b=0.032), (min(Sh.x, E.x) - 0.1, -0.1, 0.5), (max(Sh.x, E.x) + 0.1, 0.1, 0.84), 0.007, M["core"]); paint_core(up_, False); A(J("arm"), up_)
    fo_ = field(J("fore"), lambda p, E=E, W=W: seg(p, E, W, 0.041, 0.031, cut_a=0.032, cut_b=0.02), (min(E.x, W.x) - 0.1, -0.1, 0.35), (max(E.x, W.x) + 0.1, 0.1, 0.6), 0.007, M["core"]); paint_core(fo_, False); A(J("fore"), fo_)
    # shoulder
    A("ricky_root", S.sphere(J("shoulder_ball"), tuple(Sh), 0.05, M["steel"]), box(J("shoulder_bracket"), (Sh.x - s * 0.045, 0, Sh.z), (0.05, 0.06, 0.06), M["dark"]))
    A(J("arm"), torus(J("shoulder_collar"), (Sh.x + s * 0.004, 0, Sh.z - 0.045), 0.052, 0.007, M["steel"]))
    # elbow
    for sx in (-1, 1):
        A(J("arm"), box(J(f"elbow_plate{sx}"), (E.x + sx * 0.048, E.y, E.z + 0.012), (0.008, 0.07, 0.085), M["steel"]))
        A(J("fore"), S.sphere(J(f"elbow_bolt{sx}"), (E.x + sx * 0.056, E.y, E.z), 0.011, M["brass"], scale=(0.5, 1, 1)))
        A(J("fore"), rod(J(f"elbow_rod{sx}"), (E.x + sx * 0.018, E.y + 0.025, E.z - 0.034), (E.x + sx * 0.018, E.y + 0.025, E.z + 0.034), 0.0075, 0.0075, M["steel"], 8))
    A(J("fore"), rod(J("elbow_axle"), (E.x - 0.054, E.y, E.z), (E.x + 0.054, E.y, E.z), 0.011, 0.011, M["steel"], 12))
    A(J("arm"), rod(J("elbow_ram"), (E.x, E.y - 0.045, E.z + 0.05), (E.x, E.y - 0.045, E.z + 0.012), 0.0135, 0.0135, M["dark"], 10))
    A(J("fore"), rod(J("elbow_piston"), (E.x, E.y - 0.045, E.z + 0.02), (E.x, E.y - 0.045, E.z - 0.034), 0.007, 0.007, M["steel"], 8))
    A(J("fore"), spring(J("elbow_spring"), (E.x, E.y + 0.045, E.z - 0.034), (E.x, E.y + 0.045, E.z + 0.034), 0.015, 0.0035, 5, M["dark"]))
    A(J("fore"), tube(J("elbow_cable"), [(E.x - 0.025, E.y + 0.02, E.z + 0.034), (E.x - 0.04, E.y + 0.025, E.z + 0.012), (E.x - 0.04, E.y + 0.025, E.z - 0.012), (E.x - 0.025, E.y + 0.02, E.z - 0.034)], 0.0045, M["cable"]))
    A(J("fore"), torus(J("elbow_collar"), (E.x, E.y, E.z - 0.03), 0.043, 0.006, M["brass"]))
    # wrist and hand
    A(J("fore"), torus(J("wrist_cuff"), (W.x, W.y + 0.0, W.z + 0.012), 0.033, 0.006, M["steel"]), S.sphere(J("wrist_ball"), (W.x, W.y, W.z - 0.004), 0.022, M["steel"]))
    A(J("hand"), S.sphere(J("palm"), tuple(W + Vector((0, -0.005, -0.03))), 0.034, M["skin"], scale=(1.0, 0.8, 1.15)))
    for i, dx in enumerate((-0.022, 0.0, 0.022)):
        tip = W + Vector((dx * 1.3, -0.012 - 0.004 * (1 - abs(dx) * 40), -0.135 + 0.01 * abs(dx) * 40))
        A(J("hand"), rod(J(f"finger{i}"), W + Vector((dx, 0, -0.045)), tip, 0.0125, 0.009, M["skin"], 8), rod(J(f"fclaw{i}"), tip, tip + Vector((0, -0.01, -0.02)), 0.009, 0.0015, M["beak"], 6))
    th_ = W + Vector((-s * 0.032, -0.03, -0.04))
    A(J("hand"), rod(J("thumb"), W + Vector((-s * 0.028, -0.01, -0.03)), th_ + Vector((0, -0.02, -0.03)), 0.012, 0.008, M["skin"], 8))
    A(J("hand"), tube(J("tendon"), [(W.x - 0.01, W.y + 0.02, W.z + 0.0), (W.x - 0.012, W.y + 0.032, W.z - 0.04), (W.x - 0.01, W.y + 0.03, W.z - 0.08)], 0.004, M["cable"]))

# tail pivot: a servo box and a pin
A("ricky_root", box("ricky_tail_servo", (0, 0.062, 0.545), (0.1, 0.05, 0.04), M["dark"]))
A("ricky_tail", rod("ricky_tail_pin", (-0.06, 0.08, 0.545), (0.06, 0.08, 0.545), 0.01, 0.01, M["steel"], 10))

