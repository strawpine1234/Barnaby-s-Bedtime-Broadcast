"""Hank's detail pass: coat markings and surface hardware. No shape changes.
Exec'd by hank_v1.py just before the rig, in its namespace. Parts named hank_dt_* are built light and never decimated."""

# ---------------- coat markings: soft ragged patches painted in rest-pose object space ----------------
def marked(name, regions, ragged=1.3):
    m = tmat(name, "t_hound", 12, 0.78, bump=0.5)
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD"); mp = next(n for n in nt.nodes if n.type == "MAPPING")
    prev = next(n for n in nt.nodes if n.type == "TEX_IMAGE").outputs["Color"]
    def vm(op, a, b=None):
        n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = op
        nt.links.new(a, n.inputs[0])
        if b is not None: n.inputs[1].default_value = b
        return n
    def mth(op, a, b):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op; nt.links.new(a, n.inputs[0])
        if isinstance(b, float): n.inputs[1].default_value = b
        else: nt.links.new(b, n.inputs[1])
        return n.outputs[0]
    no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 38.0; no.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    rag = mth("MULTIPLY", mth("SUBTRACT", no.outputs["Fac"], 0.5), ragged)
    for c, r, tex in regions:
        d = vm("MULTIPLY", vm("SUBTRACT", tc.outputs["Object"], c).outputs[0], tuple(1 / v for v in r))
        ln = vm("LENGTH", d.outputs[0]).outputs["Value"]
        mr = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(mth("ADD", ln, rag), mr.inputs["Value"])
        mr.inputs["From Min"].default_value = 1.14; mr.inputs["From Max"].default_value = 0.88
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = load(tex); im.projection = "BOX"; im.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(mr.outputs["Result"], mx.inputs[0]); nt.links.new(prev, mx.inputs[6]); nt.links.new(im.outputs["Color"], mx.inputs[7])
        prev = mx.outputs[2]
    nt.links.new(prev, bs.inputs["Base Color"])
    return m

def paint(obname, mat):
    o = bpy.data.objects[obname]; o.data.materials.clear(); o.data.materials.append(mat)

CR, DK = "t_hound_cream", "t_hound_dk"
paint("hank_torso", marked("h_m_torso", [((0, 0.09, 0.69), (0.19, 0.27, 0.14), DK), ((0, -0.38, 0.45), (0.11, 0.13, 0.17), CR), ((0, -0.03, 0.33), (0.09, 0.27, 0.075), CR)]))
face = [((0, -0.80, 0.715), (0.085, 0.14, 0.075), CR), ((0, -0.635, 0.845), (0.022, 0.12, 0.075), CR),
        ((-0.052, -0.60, 0.838), (0.016, 0.035, 0.012), CR), ((0.052, -0.60, 0.838), (0.016, 0.035, 0.012), CR)]
paint("hank_head", marked("h_m_head", face, 0.45))
paint("hank_jawbowl", marked("h_m_jaw", [((0, -0.77, 0.67), (0.09, 0.15, 0.09), CR)], 0.45))
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.115
    paint(f"hank_fpawcore_{n}", marked(f"h_m_fpaw_{n}", [((x, -0.28, 0.01), (0.1, 0.13, 0.085), CR)]))
    paint(f"hank_fforecore_{n}", marked(f"h_m_ffore_{n}", [((x, -0.25, 0.05), (0.09, 0.09, 0.11), CR)]))
    paint(f"hank_hfootcore_{n}", marked(f"h_m_hfoot_{n}", [((x, 0.28, 0.01), (0.1, 0.14, 0.11), CR)]))
paint("hank_tail1core", marked("h_m_tail1", [((0, 0.47, 0.64), (0.09, 0.14, 0.09), DK)]))

# ---------------- small helpers ----------------
def dot(name, c, r, mat, scale=(1, 1, 1), sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = S.link_bm(name, bm, mat); o.location = c; return o

def hit(sdf, origin, d, off=0.0, reach=0.3):
    """Surface point of a part: walk from an inside point along d to where the field turns positive."""
    o = Vector(origin); d = Vector(d).normalized(); lo, hi = 0.0, None
    for i in range(1, 121):
        t = reach * i / 120
        q = o + d * t
        if float(sdf((q.x, q.y, q.z))) > 0: hi = t; break
        lo = t
    if hi is None: hi = reach
    for _ in range(18):
        mid = (lo + hi) / 2; q = o + d * mid
        if float(sdf((q.x, q.y, q.z))) > 0: hi = mid
        else: lo = mid
    return o + d * (lo + off)

def line(joint, name, pts, r, mat, sides=5):
    return A(joint, tube(name, [tuple(p) for p in pts], r, mat, sides))

M["seam"] = S.mat("h_seam", "21150e", 0.55)
M["claw"] = S.mat("h_claw", "3a2c22", 0.3)
M["stitch"] = S.mat("h_stitch", "d8c39a", 0.7)

# ---------------- body: panel seams with rivets, spine seam ----------------
for k, y0 in enumerate((-0.095, 0.19)):
    ring = [hit(torso_sdf, (0, y0, 0.50), (math.sin(a), 0, math.cos(a)), 0.0006) for a in np.linspace(0, 2 * math.pi, 73)]
    line("hank_root", f"hank_dt_seam_{k}", ring, 0.0024, M["seam"])
    for i, deg in enumerate(range(10, 360, 22)):
        a = math.radians(deg)
        for side in (-1, 1):
            p = hit(torso_sdf, (0, y0 + side * 0.012, 0.50), (math.sin(a), 0, math.cos(a)), 0.0008)
            A("hank_root", dot(f"hank_dt_rivet_{k}_{i}_{side}", tuple(p), 0.0042, M["steel"], sub=0))
spine = [hit(torso_sdf, (0, y, 0.50), (0, 0, 1), 0.0006) for y in np.linspace(-0.26, 0.39, 60)]
line("hank_root", "hank_dt_seam_spine", spine, 0.0022, M["seam"])

# flank hatches: vent slots and a latch
for s in (-1, 1):
    for i in range(4):
        A("hank_root", box(f"hank_dt_vent_{s}_{i}", (s * 0.1362, 0.072 + i * 0.019, 0.50), (0.003, 0.007, 0.052), M["rubber"], bevel=0.0008))
    A("hank_root", rod(f"hank_dt_latch_{s}", (s * 0.1385, 0.150, 0.482), (s * 0.1385, 0.150, 0.518), 0.0042, 0.0042, M["brass"], 8))

# sternum nameplate lettering
cu = bpy.data.curves.new("hank_dt_font", "FONT"); cu.body = "HANK"; cu.size = 0.023; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.0014
tmp = bpy.data.objects.new("hank_dt_tmp", cu); sc.collection.objects.link(tmp)
me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(tmp, do_unlink=True)
nameob = bpy.data.objects.new("hank_dt_name", me); sc.collection.objects.link(nameob)
me.materials.clear(); me.materials.append(M["brass"])
nameob.location = (0, -0.3935, 0.443); nameob.rotation_euler = (math.radians(90), 0, 0)
A("hank_root", nameob)

# ---------------- collar studs and buckle, bandana knot with tails ----------------
e1 = Vector((1, 0, 0)); e2 = NU.cross(e1).normalized()
for i in range(14):
    a = 2 * math.pi * i / 14
    p = nc_ + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.108
    A("hank_root", dot(f"hank_dt_stud_{i}", tuple(p), 0.0068, M["brass"]))
A("hank_root", torus_dir("hank_dt_tagring", (0, nc_.y - 0.103, nc_.z - 0.014), 0.008, 0.0018, M["steel"], (1, 0, 0)))
kn = NA + NU * 0.065
knot = Vector((0.072, kn.y + 0.052, kn.z + 0.062))
A("hank_root", dot("hank_dt_knot", tuple(knot), 0.02, M["bandana"], (1.0, 0.9, 0.8), sub=2))
for k, (dx, dz) in enumerate(((0.055, -0.035), (0.04, -0.075))):
    tip = knot + Vector((dx, 0.035, dz))
    A("hank_root", rod(f"hank_dt_knottail_{k}", tuple(knot), tuple(tip), 0.011, 0.002, M["bandana"], 6))

# ---------------- face ----------------
SK = (0, -0.545, 0.775)
def hd(az, el, off=0.0004):
    a, e = math.radians(az), math.radians(el)
    return hit(head_sdf, SK, (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)), off)
# centre seam over the skull, and the seam where the muzzle shell bolts on
line("hank_neck", "hank_dt_seam_skull", [hit(head_sdf, SK, (0, -math.cos(math.radians(e)), math.sin(math.radians(e))), 0.0003) for e in np.linspace(82, 150, 20)], 0.0018, M["seam"])
muzring = [hit(head_sdf, (0, -0.655, 0.755), (math.cos(math.radians(a)), 0, math.sin(math.radians(a))), 0.0005) for a in np.linspace(-28, 208, 44)]
line("hank_neck", "hank_dt_seam_muzzle", muzring, 0.0015, M["seam"])
for i, a in ((0, -5), (5, 185)):                               # only the lowest pair of muzzle rivets
    p = hit(head_sdf, (0, -0.643, 0.755), (math.cos(math.radians(a)), 0, math.sin(math.radians(a))), 0.0006)
    A("hank_neck", dot(f"hank_dt_muzrivet_{i}", tuple(p), 0.0042, M["steel"], sub=0))
for sx in (-1, 1):
    # whisker pads: rows of follicles with a few bent whiskers
    for r, ang in enumerate((-14, 2, 18)):
        for c_, y in enumerate((-0.728, -0.747, -0.766, -0.783)):
            a = math.radians(ang)
            p = hit(head_sdf, (0, y - r * 0.003, 0.748), (sx * math.cos(a), 0, math.sin(a)), 0.0002)
            A("hank_neck", dot(f"hank_dt_follicle_{sx}_{r}_{c_}", tuple(p), 0.0027, M["seam"], sub=0))
            if r < 2 and c_ % 2 == 0:
                out = Vector((sx, -0.35, -0.1)).normalized()
                line("hank_neck", f"hank_dt_whisker_{sx}_{r}_{c_}", [p, p + out * 0.018 + Vector((0, 0, -0.002)), p + out * 0.034 + Vector((0, 0, -0.012))], 0.00065, M["stitch"], 4)
    # heavy lower eyelid
    ex, ez = sx * 0.062, 0.80
    A("hank_neck", dot(f"hank_dt_lowlid_{sx}", (ex, -0.593, ez - 0.0155), 0.0232, M["lid"], (1.0, 1.0, 0.36), sub=2))
    # lip line along the flews
    lip = [hit(head_sdf, (0, y, 0.728), (sx, 0, -0.12), 0.0004) for y in np.linspace(-0.785, -0.60, 26)]
    line("hank_neck", f"hank_dt_lip_{sx}", lip, 0.0017, M["seam"])
# groove down the front of the nose, and a few more lower teeth along the sides
line("hank_neck", "hank_dt_nosegroove", [(0, -0.8245, 0.766), (0, -0.8255, 0.752), (0, -0.821, 0.736)], 0.0015, M["pupil"])
for sx in (-1, 1):
    for k, y in enumerate((-0.745, -0.718, -0.692)):
        A("hank_jaw", rod(f"hank_dt_sidetooth_{sx}_{k}", (sx * 0.029, y, 0.714), (sx * 0.029, y, 0.732), 0.0044, 0.0012, M["sclera"], 6))
        A("hank_neck", rod(f"hank_dt_uptooth_{sx}_{k}", (sx * 0.033, y + 0.012, 0.722), (sx * 0.033, y + 0.012, 0.705), 0.0042, 0.001, M["sclera"], 6))

# ---------------- ears: stitched hem, a rivet and a torn notch patch ----------------
for sx in (-1, 1):
    ear = EARS[sx]; j = f"hank_ear_{'l' if sx < 0 else 'r'}"
    def eh(t, dy, dz=0.0, off=0.0006, sx=sx, ear=ear):
        c = (sx * (0.088 + 0.022 * t), -0.525 + 0.025 * t + dy, 0.79 - 0.25 * t + dz)
        return hit(ear, c, (sx, 0, 0), off, 0.06)
    hem = [(t, -0.030, 0.0) for t in np.linspace(0.05, 1.0, 22)]
    hem += [(1.0, 0.030 * math.sin(a), -0.034 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 12)[1:-1]]
    hem += [(t, 0.030, 0.0) for t in np.linspace(1.0, 0.05, 22)]
    pts = [eh(*h) for h in hem]
    for i in range(0, len(pts) - 1, 2):
        line(j, f"hank_dt_stitch_{sx}_{i}", [pts[i], pts[i].lerp(pts[i + 1], 0.8)], 0.0015, M["stitch"], 4)
    A(j, dot(f"hank_dt_earrivet_{sx}", tuple(eh(0.06, 0.0, 0.0, 0.001)), 0.0085, M["brass"], (0.5, 1, 1), sub=2))
    if sx > 0:                                           # one stitched-up tear
        gash = [eh(t, dy) for t, dy in ((0.62, -0.024), (0.67, -0.010), (0.70, -0.014), (0.75, 0.002), (0.80, 0.006))]
        line(j, "hank_dt_tear", gash, 0.0019, M["seam"], 4)
        for k, (t, dy) in enumerate(((0.645, -0.016), (0.70, -0.011), (0.76, 0.003))):
            line(j, f"hank_dt_tearstitch_{k}", [eh(t - 0.03, dy + 0.012, 0.0, 0.0012), eh(t + 0.03, dy - 0.012, 0.0, 0.0012)], 0.0012, M["stitch"], 4)

# ---------------- legs: pivot caps, shell seams, claws and toe grooves ----------------
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.115
    for pre, jn, c, r in (("sh", f"hank_fup_{n}", (-0.2405, 0.49), 0.072), ("hip", f"hank_hup_{n}", (0.292, 0.50), 0.083)):
        xs = x + s * (r - 0.004)
        A(jn, rod(f"hank_dt_{pre}cap_{n}", (xs, c[0], c[1]), (xs + s * 0.008, c[0], c[1]), 0.03, 0.028, M["dark"], 20),
          torus_dir(f"hank_dt_{pre}ring_{n}", (xs + s * 0.008, c[0], c[1]), 0.022, 0.0028, M["steel"], (1, 0, 0)),
          rod(f"hank_dt_{pre}hex_{n}", (xs + s * 0.007, c[0], c[1]), (xs + s * 0.015, c[0], c[1]), 0.0105, 0.0105, M["brass"], 6))
        for i in range(4):
            a = math.pi / 4 + math.pi / 2 * i
            A(jn, dot(f"hank_dt_{pre}rivet_{n}_{i}", (xs + s * 0.008, c[0] + 0.0265 * math.cos(a), c[1] + 0.0265 * math.sin(a)), 0.0032, M["steel"], sub=0))
    # a seam ring round each limb shell: (joint, start, end, start radius, end radius, where along it)
    E, W, K, Hk = Vector((x, -0.25, 0.30)), Vector((x, -0.245, 0.075)), Vector((x, 0.215, 0.30)), Vector((x, 0.33, 0.17))
    for k, (jn, a, b, ra, rb, t) in enumerate(((f"hank_fup_{n}", Vector((x, -0.24, 0.50)), E, 0.072, 0.052, 0.62),
                                               (f"hank_ffore_{n}", E, W, 0.05, 0.034, 0.46),
                                               (f"hank_hup_{n}", Vector((x, 0.30, 0.52)), K, 0.086, 0.054, 0.64),
                                               (f"hank_hshin_{n}", K, Hk, 0.054, 0.036, 0.5))):
        A(jn, torus_dir(f"hank_dt_limbseam_{n}_{k}", tuple(a.lerp(b, t)), ra + (rb - ra) * t + 0.0004, 0.0021, M["seam"], tuple((b - a).normalized())))
    for jn, ytoe, spread, rad in ((f"hank_ffore_{n}", -0.322, 0.027, 0.02), (f"hank_hfoot_{n}", 0.232, 0.026, 0.019)):
        def toes(p, x=x, ytoe=ytoe, spread=spread, rad=rad):
            d = S.ell(p, (x, ytoe + 0.057, 0.034), (0.051, 0.078, 0.034))
            for k in (-1, 0, 1):
                d = S.smin(d, S.ell(p, (x + k * spread, ytoe, 0.022), (rad, 0.03, rad)), 0.012)
            return d
        for k in (-1, 0, 1):
            tx = x + k * spread
            A(jn, rod(f"hank_dt_claw_{jn}_{k}", (tx, ytoe - 0.022, 0.024), (tx, ytoe - 0.045, 0.004), 0.0066, 0.0007, M["claw"], 8))
        for k in (-0.5, 0.5):
            gx = x + k * spread
            groove = [hit(toes, (gx, y, 0.012), (0, 0, 1), 0.0004, 0.1) for y in np.linspace(ytoe - 0.022, ytoe + 0.026, 10)]
            line(jn, f"hank_dt_groove_{jn}_{k}", groove, 0.0018, M["seam"])

# ---------------- the chewed cable: frayed end, a broken plug, tooth-bared copper ----------------
end = Vector((0.105, -0.67, 0.47))
A("hank_jaw", rod("hank_dt_ferrule", tuple(end + Vector((0, 0, 0.006))), tuple(end + Vector((0.001, 0.001, -0.016))), 0.0075, 0.0075, M["steel"], 10))
for i, d in enumerate(((-0.014, -0.004), (-0.004, 0.012), (0.011, -0.008), (0.015, 0.008), (0.001, -0.014))):
    line("hank_jaw", f"hank_dt_strand_{i}", [end + Vector((0, 0, -0.016)), end + Vector((d[0] * 0.5, d[1] * 0.5, -0.03)), end + Vector((d[0], d[1], -0.04))], 0.0011, M["copper"], 4)
line("hank_jaw", "hank_dt_cable2", [(-0.02, -0.774, 0.72), (-0.048, -0.782, 0.70), (-0.058, -0.76, 0.665), (-0.05, -0.742, 0.645)], 0.0032, M["cable"], 6)
for i in range(3):
    line("hank_jaw", f"hank_dt_strandb_{i}", [(-0.05, -0.742, 0.645), (-0.044 - 0.008 * i, -0.738 + 0.004 * i, 0.624)], 0.0009, M["copper"], 4)
