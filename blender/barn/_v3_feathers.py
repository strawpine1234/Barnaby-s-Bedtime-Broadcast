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
    for p, n in ring_points(bpy.data.objects[f"ricky_thigh_{nm}"], lambda z, x=x: (x * (1 + 0.03 * (0.49 - z) / 0.14), 0.002 + 0.003 * (0.49 - z) / 0.14), 0.33, 0.49, 0.03, 0.03):
        feather(P, p, n, 0.085, 0.027, tilt=0.02)
    fin(P, f"ricky_thigh_{nm}")
    Sh, E, W = Vector((s_ * 0.19, 0, 0.765)), Vector((s_ * 0.235, 0.005, 0.58)), Vector((s_ * 0.245, -0.03, 0.41))
    def ax(z, a_, b_):
        q = a_.lerp(b_, (a_.z - z) / (a_.z - b_.z)); return (q.x, q.y)
    P = Pile(f"ricky_f_sleeve_{nm}", "russet")
    for p, n in ring_points(bpy.data.objects[f"ricky_arm_{nm}"], lambda z: ax(z, Sh, E), 0.62, 0.80, 0.029, 0.027):
        feather(P, p, n, 0.075, 0.023, tilt=0.02)
    fin(P, f"ricky_arm_{nm}")
    P = Pile(f"ricky_f_forearm_{nm}", "russet")
    for p, n in ring_points(bpy.data.objects[f"ricky_fore_{nm}"], lambda z: ax(z, E, W), 0.45, 0.545, 0.029, 0.026):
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

# ---------------- rig: empties named like the project's other characters ----------------
root = bpy.data.objects.new("ricky_root", None); sc.collection.objects.link(root); root.empty_display_size = 0.15
JT = {"ricky_root": root}
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.045; e.location = loc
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
RULES = [("ricky_torso", 2600), ("ricky_head", 1600), ("ricky_thigh_", 520), ("ricky_shin_", 520), ("ricky_foot_", 800), ("ricky_arm_", 450), ("ricky_fore_", 450),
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

