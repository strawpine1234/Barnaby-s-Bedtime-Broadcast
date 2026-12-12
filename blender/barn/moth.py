# The unnamed fifth figure of Tape 1: a tall black moth-animatronic. Not on any poster, call or map.
# Run: blender.exe -b --python blender/barn/moth.py   (env MOTH_OUT, MOTH_VIEWS = front,side,face, MOTH_SAMPLES)
import bpy, bmesh, math, os, random
from mathutils import Vector

random.seed(13)
OUT = os.environ.get("MOTH_OUT", "C:/Users/antho/Desktop/FNAF Fangame/blender/preview")
VIEWS = os.environ.get("MOTH_VIEWS", "front").split(",")
WINGS = os.environ.get("MOTH_WINGS", "open")
RIG = os.environ.get("MOTH_RIG", "0") == "1"
PREFIX = "moth" if WINGS == "open" else "moth_folded"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("MOTH_SAMPLES", "96"))
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Filmic" if "Filmic" in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items.keys() else "Standard"
sc.view_settings.exposure = 0.0

# ---------- materials ----------
def principled(name, base, rough, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = base; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m

def mat_paint():
    """Black enamel, scuffed down to bare steel in patches."""
    m = bpy.data.materials.new("moth_paint"); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n): n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    paint = n.new("ShaderNodeBsdfPrincipled"); paint.inputs["Base Color"].default_value = (0.008, 0.008, 0.010, 1); paint.inputs["Roughness"].default_value = 0.38
    steel = n.new("ShaderNodeBsdfPrincipled"); steel.inputs["Base Color"].default_value = (0.20, 0.20, 0.22, 1); steel.inputs["Metallic"].default_value = 1; steel.inputs["Roughness"].default_value = 0.45
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = 0.7
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = n.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.60; rp.color_ramp.elements[1].position = 0.64
    l.new(nz.outputs["Fac"], rp.inputs["Fac"])
    mx = n.new("ShaderNodeMixShader")
    l.new(rp.outputs["Color"], mx.inputs["Fac"]); l.new(paint.outputs[0], mx.inputs[1]); l.new(steel.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    return m

def mat_fabric():
    m = bpy.data.materials.new("moth_fabric"); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.006, 0.006, 0.008, 1); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.1
    uv = n.new("ShaderNodeTexCoord")
    wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 90; wv.inputs["Distortion"].default_value = 3
    l.new(uv.outputs["UV"], wv.inputs["Vector"])
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    l.new(wv.outputs["Fac"], bump.inputs["Height"]); l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def mat_eye():
    """Red iris seen through a lens: dark pupil in the middle, ring of light, dark rim."""
    m = bpy.data.materials.new("moth_iris"); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n): n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    rp = n.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements; e[0].position = 0.30; e[0].color = (0.9, 0.9, 0.9, 1); e[1].position = 0.62; e[1].color = (0.0, 0.0, 0.0, 1)
    l.new(lw.outputs["Facing"], rp.inputs["Fac"])
    # facing is 1 in the middle: invert so the middle is the dark pupil
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    l.new(lw.outputs["Facing"], rp.inputs["Fac"])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.008, 0.004, 1); em.inputs["Strength"].default_value = 16
    mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    mul.inputs["A"].default_value = (1.0, 0.012, 0.006, 1); mul.inputs["B"].default_value = (1, 1, 1, 1)
    l.new(mul.outputs["Result"], em.inputs["Color"]); l.new(em.outputs[0], out.inputs[0])
    return m

def mat_led():
    m = bpy.data.materials.new("moth_led"); m.use_nodes = True
    n = m.node_tree.nodes
    for x in list(n): n.remove(x)
    out = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.01, 0.005, 1); em.inputs["Strength"].default_value = 30
    m.node_tree.links.new(em.outputs[0], out.inputs[0]); return m

M_PAINT = mat_paint()
M_GUN = principled("moth_gunmetal", (0.05, 0.05, 0.058, 1), 0.42, 1.0)
M_RUBBER = principled("moth_rubber", (0.012, 0.012, 0.014, 1), 0.8)
M_FABRIC = mat_fabric()
M_EYE, M_LED = mat_eye(), mat_led()
M_GLASS = principled("moth_glass", (0, 0, 0, 1), 0.03)
M_GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
M_GLASS.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
M_FLOOR = principled("moth_floor", (0.006, 0.006, 0.008, 1), 0.3)

# ---------- helpers ----------
def link(o):
    sc.collection.objects.link(o); return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def perp(d):
    d = Vector(d).normalized(); ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    return d.cross(ref).normalized()

def parent(o, par):
    if par: o.parent = par
    return o

def cyl(a, b, r1, r2=None, mat=M_PAINT, verts=20, par=None, name="part"):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r1 if r2 is None else r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat); smooth(o)
    return parent(o, par)

def ball(p, r, mat=M_GUN, scale=(1, 1, 1), par=None, seg=24, rot=(0, 0, 0), name="ball"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=p, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (r * scale[0], r * scale[1], r * scale[2])
    o.data.materials.append(mat); smooth(o)
    return parent(o, par)

def box(p, size, mat=M_PAINT, rot=(0, 0, 0), par=None, name="plate"):
    bpy.ops.mesh.primitive_cube_add(location=p, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); o.data.materials.append(mat)
    return parent(o, par)

def bolt(p, d, r, par=None):
    d = Vector(d).normalized()
    cyl(p, Vector(p) + d * r * 0.7, r, r * 0.85, M_GUN, verts=6, par=par, name="bolt")

def joint(p, r, hinge=(1, 0, 0), bolts=True, par=None):
    """Ball joint with a hinge collar and bolt heads, like the Barn cast."""
    p = Vector(p); h = Vector(hinge).normalized(); u = perp(h); v = h.cross(u)
    ball(p, r * 0.92, M_GUN, par=par, name="joint")
    cyl(p - h * r * 0.55, p + h * r * 0.55, r * 1.1, mat=M_GUN, par=par, name="collar")
    if bolts:
        for side in (-1, 1):
            for k in range(5):
                a = k / 5 * math.tau
                n = math.cos(a) * u + math.sin(a) * v
                bolt(p + h * side * r * 0.55 + n * r * 0.72, h * side, r * 0.11, par)

def chain(pts, radii, mat=M_PAINT, joints=True, rod=None, bolts=True, jscale=1.12):
    pts = [Vector(x) for x in pts]
    for i in range(len(pts) - 1):
        d = (pts[i + 1] - pts[i]).normalized()
        a = pts[i] + d * radii[i] * 0.7; b = pts[i + 1] - d * radii[i + 1] * 0.7
        cyl(a, b, radii[i] * 0.95, radii[i + 1] * 0.95, mat, name="seg")
    if joints:
        for i in range(1, len(pts) - 1):
            joint(pts[i], radii[i] * jscale, bolts=bolts)
    if rod and len(pts) >= 3:
        off = Vector(rod)
        for i in range(len(pts) - 2):
            a = pts[i].lerp(pts[i + 1], 0.25) + off; b = pts[i + 1].lerp(pts[i + 2], 0.35) + off
            hyd = [cyl(a, b, 0.007, mat=M_GUN, verts=8, name="hydraulic"),
                   ball(a, 0.011, M_GUN, seg=8), ball(b, 0.011, M_GUN, seg=8),
                   cyl(a, a.lerp(b, 0.5), 0.011, mat=M_GUN, verts=8, name="piston")]
            # sleeve and top clamp ride the upper limb, the rod and its lower clamp ride the lower one (see moth_rig_block.py)
            hyd[0]["hz"] = b.z; hyd[2]["hz"] = b.z; hyd[1]["hz"] = a.z; hyd[3]["hz"] = a.z

def curve(name, pts, radii, mat=M_RUBBER, res=10):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 1.0; cu.bevel_resolution = 3; cu.use_fill_caps = True; cu.resolution_u = res
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, c, r in zip(sp.points, pts, radii):
        p.co = (c[0], c[1], c[2], 1); p.radius = r
    sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True
    o = bpy.data.objects.new(name, cu); o.data.materials.append(mat); link(o)
    return o

def cone(base, tip, r, mat=M_PAINT, verts=6):
    cyl(base, tip, r, 0.0, mat, verts=verts, name="prong")

S = (-1, 1)

# ---------- legs ----------
for sx in S:
    hip = (0.11 * sx, 0.02, 1.32)
    pts = [hip, (0.17 * sx, -0.05, 1.05), (0.21 * sx, -0.30, 0.78), (0.19 * sx, 0.14, 0.40), (0.19 * sx, 0.10, 0.10)]
    chain(pts, [0.056, 0.042, 0.034, 0.026, 0.022], rod=(0.0, -0.055, 0.0))
    # steel foot: a plate and long jointed toes
    foot = Vector((0.20 * sx, 0.10, 0.05))
    box(foot + Vector((0, -0.12, -0.02)), (0.055, 0.16, 0.012), M_GUN, name="sole")
    for k in (-1, 0, 1):
        toe = [foot + Vector((0.0, -0.02, -0.01)), foot + Vector((0.035 * k, -0.20, -0.025)), foot + Vector((0.065 * k, -0.40, -0.035))]
        chain(toe, [0.014, 0.011, 0.007], M_GUN, bolts=False, jscale=1.1)
    joint(pts[-1], 0.04, bolts=False)
# pelvis block with hip sockets
box((0, 0.02, 1.36), (0.16, 0.09, 0.08), M_PAINT, name="pelvis")
for sx in S:
    joint((0.11 * sx, 0.02, 1.32), 0.066)
box((0, -0.06, 1.34), (0.07, 0.01, 0.05), M_GUN, name="serial_plate")

# ---------- torso: exposed spine, rib cage of bolted bands, chest plate ----------
for i in range(14):
    z = 1.42 + i * 0.054
    cyl((0, 0.085, z), (0, 0.085, z + 0.038), 0.045, mat=M_GUN, name="vertebra")
cyl((0, 0.085, 1.4), (0, 0.085, 2.2), 0.018, mat=M_GUN, name="spine_rod")
for i in range(9):
    z = 1.58 + i * 0.058
    w = 0.125 + 0.04 * math.sin(i / 8 * math.pi)
    curve("rib", [(0, 0.09, z), (-w * 0.9, 0.05, z + 0.01), (-w, -0.05, z + 0.03), (-w * 0.5, -0.125, z + 0.02), (0, -0.135, z)], [0.013] * 5, M_PAINT)
    curve("rib", [(0, 0.09, z), (w * 0.9, 0.05, z + 0.01), (w, -0.05, z + 0.03), (w * 0.5, -0.125, z + 0.02), (0, -0.135, z)], [0.013] * 5, M_PAINT)
    for sx in S:
        bolt((0.0 + 0.03 * sx, 0.115, z), (0, 1, 0), 0.012)
# hydraulic bellies
for sx in S:
    chain([(0.07 * sx, -0.03, 1.40), (0.06 * sx, -0.07, 1.52), (0.07 * sx, -0.05, 1.62)], [0.014, 0.012, 0.014], M_GUN, bolts=False)
# chest plate
ball((0, -0.09, 2.02), 0.165, M_PAINT, scale=(1.0, 0.30, 0.95), name="chest_plate")
cyl((0, -0.14, 1.88), (0, -0.14, 2.28), 0.006, mat=M_GUN, verts=6, name="seam")
for sx in S:
    for z in (1.92, 2.05, 2.18):
        bolt((0.10 * sx, -0.135, z), (0, -1, 0), 0.012)
# speaker grille in the chest
box((0, -0.178, 2.04), (0.065, 0.006, 0.06), M_GUN, name="grille_plate")
for i in range(7):
    box((0, -0.184, 2.0 + i * 0.012), (0.056, 0.004, 0.0035), M_RUBBER, name="grille_slot")

# ---------- shoulders hump, stub neck and head sunk between them (Mothman has almost no neck) ----------
ball((0, 0.035, 2.20), 0.14, M_PAINT, scale=(1.55, 0.75, 0.72), name="trapezius")
for sx in S:
    ball((0.15 * sx, 0.0, 2.15), 0.09, M_PAINT, scale=(1.1, 1.0, 0.85), name="shoulder_hump")
# a few exposed neck rings, mostly hidden
N = [Vector(x) for x in [(0, 0.02, 2.10), (0, -0.04, 2.20), (0, -0.10, 2.27)]]
for i in range(6):
    t0 = i / 6
    a = N[0].lerp(N[1], t0).lerp(N[1].lerp(N[2], t0), t0); b = a + Vector((0, -0.012, 0.014))
    cyl(a, b, 0.075, mat=M_RUBBER if i % 2 else M_GUN, verts=18, name="neck_ring")

# ---------- head: a big dark rounded block, low and forward, with two huge round red eyes ----------
rig = bpy.data.objects.new("head_rig", None); rig.location = (0, -0.13, 2.375); rig.rotation_euler = (math.radians(12), 0, math.radians(4)); link(rig)
ball((0, 0.01, 0.0), 0.125, M_PAINT, scale=(1.18, 1.0, 0.95), par=rig, name="skull")
ball((0, -0.045, -0.03), 0.105, M_PAINT, scale=(1.22, 0.6, 0.90), par=rig, name="face_block")
# seams and screws around the skull, a single hairline seam down the face
for z in (0.07, -0.01, -0.08):
    for sx in S:
        bolt((0.147 * sx * (1 - (z / 0.118) ** 2) ** 0.5, 0.0, z), (sx, 0, 0), 0.010, rig)
cyl((0, -0.085, 0.11), (0, -0.088, -0.12), 0.004, mat=M_GUN, par=rig, verts=6, name="face_seam")
# no mouth, no nose: a short vent grille low on the chest of the face block
for k in (-1, 0, 1):
    box((0.012 * k, -0.092, -0.108), (0.004, 0.004, 0.030), M_RUBBER, par=rig, name="vent_slit")

def eye(sx, r):
    er = bpy.data.objects.new("eye_rig", None); er.parent = rig; link(er)
    er.location = (0.080 * sx, -0.108, 0.004); er.rotation_euler = (0, 0, 0)
    base = Vector((0, 0, 0))
    cyl(base + Vector((0, 0.03, 0)), base + Vector((0, -0.006, 0)), r * 1.24, mat=M_GUN, par=er, name="eye_socket")
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.10, minor_radius=r * 0.15, major_segments=40, minor_segments=12, location=base + Vector((0, -0.040, 0)), rotation=(math.radians(90), 0, 0))
    t = bpy.context.active_object; t.name = "eye_bezel"; t.data.materials.append(M_GUN); smooth(t); parent(t, er)
    for k in range(10):
        a = k / 10 * math.tau
        bolt(base + Vector((math.cos(a) * r * 1.10, -0.050, math.sin(a) * r * 1.10)), (0, -1, 0), 0.0075, er)
    ball(base + Vector((0, -0.012, 0)), r * 0.98, M_EYE, scale=(1, 0.35, 1), par=er, name="iris")
    ball(base + Vector((0, -0.030, 0)), r * 1.0, M_GLASS, scale=(1, 0.5, 1), par=er, name="lens")
eye(-1, 0.058)
eye(1, 0.058)

# ---------- neck hinge: a pin and barrel under the skull, forked brackets, a nodding piston behind ----------
HP = Vector((0, -0.125, 2.225))          # hinge axis runs along X
cyl(HP + Vector((-0.17, 0, 0)), HP + Vector((0.17, 0, 0)), 0.026, mat=M_GUN, verts=20, name="hinge_pin")
cyl(HP + Vector((-0.07, 0, 0)), HP + Vector((0.07, 0, 0)), 0.052, mat=M_PAINT, verts=24, name="hinge_barrel")
for k in range(3):
    cyl(HP + Vector((-0.07 + 0.07 * k, 0, 0)), HP + Vector((-0.07 + 0.07 * k + 0.012, 0, 0)), 0.057, mat=M_GUN, verts=24, name="hinge_knuckle")
for sx in S:
    # forked bracket either side of the barrel, bolted to the shoulder block and the skull
    box(HP + Vector((0.115 * sx, 0.0, -0.01)), (0.014, 0.11, 0.115), M_GUN, name="hinge_bracket")
    box(HP + Vector((0.115 * sx, 0.0, -0.01)), (0.016, 0.062, 0.064), M_PAINT, name="hinge_cap")
    ball(HP + Vector((0.185 * sx, 0, 0)), 0.034, M_GUN, scale=(0.5, 1, 1), name="pin_head")
    cyl(HP + Vector((0.172 * sx, 0, 0)), HP + Vector((0.19 * sx, 0, 0)), 0.014, mat=M_RUBBER, verts=6, name="pin_nut")
    for k, (dy, dz) in enumerate(((0.04, 0.04), (-0.04, 0.04), (0.04, -0.045), (-0.04, -0.045))):
        bolt(HP + Vector((0.123 * sx, dy, dz - 0.01)), (sx, 0, 0), 0.010)
    # nodding piston running up the back of the neck
    chain([Vector((0.065 * sx, 0.045, 2.15)), Vector((0.065 * sx, 0.075, 2.27)), Vector((0.06 * sx, 0.085, 2.37))], [0.015, 0.013, 0.015], M_GUN, bolts=False)
# bellows between the stub neck and the skull so the gap reads as flexible
for i in range(5):
    z = 2.19 + i * 0.012
    cyl((0, -0.04, z), (0, -0.04, z + 0.008), 0.085 - abs(i - 2) * 0.006, mat=M_RUBBER, verts=22, name="bellows")

# ---------- antennae: rigid jointed rods with a comb of prongs ----------
for sx in S:
    base = Vector(rig.location) + Vector((0.08 * sx, 0.02, 0.14))
    pts = [base, base + Vector((0.06 * sx, -0.03, 0.24)), base + Vector((0.20 * sx, 0.04, 0.46)), base + Vector((0.40 * sx, 0.16, 0.47)), base + Vector((0.55 * sx, 0.30, 0.31))]
    chain(pts, [0.012, 0.010, 0.0085, 0.0070, 0.005], M_GUN, bolts=False, jscale=1.35)
    for i in range(14):
        t = 0.18 + i / 14 * 0.8
        seg = min(int(t * (len(pts) - 1)), len(pts) - 2); f = t * (len(pts) - 1) - seg
        p = pts[seg].lerp(pts[seg + 1], f); ln = 0.11 * (1 - t * 0.6)
        side = Vector((sx * 0.25, -0.35, 0.28 * (1 if i % 2 else -1))).normalized()
        cone(p, p + side * ln, 0.0045, M_PAINT, 5)
    ball(pts[-1], 0.012, M_LED, seg=10)

# ---------- arms: thick and muscular like the reference, but jointed, still hanging past the knees ----------
for sx in S:
    sh = Vector((0.29 * sx, 0.0, 2.08))
    pts = [sh, Vector((0.38 * sx, 0.0, 1.62)), Vector((0.41 * sx, -0.08, 1.24)), Vector((0.35 * sx, -0.12, 0.90))]
    chain(pts, [0.064, 0.050, 0.040, 0.030], rod=(0.0, -0.06, 0.0), jscale=1.1)
    # hulking shoulder: big plate over a ball joint
    joint(sh, 0.075, hinge=(0, 1, 0))
    ball(sh + Vector((0.015 * sx, 0, 0.035)), 0.115, M_PAINT, scale=(1.0, 0.82, 0.8), name="pauldron")
    for k in range(7):
        a = k / 7 * math.tau
        bolt(sh + Vector((0.015 * sx + math.cos(a) * 0.08, 0.09, 0.035 + math.sin(a) * 0.07)), (0, 1, 0), 0.008)
    # heavy forearm guard
    ball(pts[2].lerp(pts[3], 0.45), 0.048, M_PAINT, scale=(1.0, 0.9, 1.6), name="forearm_guard")
    wrist = pts[-1]
    joint(wrist, 0.028, bolts=False)
    box(wrist + Vector((0, -0.01, -0.04)), (0.046, 0.032, 0.038), M_PAINT, name="palm")
    for k in range(5):
        spread = (k - 2) * 0.019 * sx
        f = [wrist + Vector((spread * 0.5, -0.01, -0.06)), wrist + Vector((spread * 1.0, -0.04, -0.13)), wrist + Vector((spread * 1.3, -0.07, -0.20)), wrist + Vector((spread * 1.5, -0.06, -0.27))]
        chain(f, [0.010, 0.008, 0.007, 0.0035], M_GUN, bolts=False, jscale=1.2)

# ---------- wings: torn black cloth stretched over a jointed metal armature ----------
def wing_point(sx, th, s, Rfull):
    r = Rfull * s
    x = sx * (0.12 + r * math.cos(th) * 0.92)
    z = 2.05 + r * math.sin(th) * 1.05 - 0.25 * (r / 2.0) ** 2
    y = 0.20 + 0.55 * s ** 2
    return Vector((x, y, z))

def wing(sx):
    nt, nr = 70, 18
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UV")
    verts = []; Rs = []
    for i in range(nt + 1):
        th = math.radians(44 - 160 * i / nt)
        R = 1.5 + 0.9 * max(0, math.cos(th - math.radians(-40))) ** 1.2
        torn = 1 - 0.07 * abs(math.sin(th * 5.0 + 0.4)) - 0.16 * random.random() ** 2
        if i % 11 == 4: torn -= 0.30
        R *= torn; Rs.append((th, R))
        row = []
        for j in range(nr + 1):
            s = j / nr
            p = wing_point(sx, th, s, R); p.y += 0.10 * math.sin(s * 5 + i * 0.3) * s
            row.append(bm.verts.new(p))
        verts.append(row)
    for i in range(nt):
        for j in range(nr):
            vs = [verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]]
            uvs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if sx > 0: vs.reverse(); uvs.reverse()
            try: f = bm.faces.new(vs)
            except ValueError: continue
            for lp, (ii, jj) in zip(f.loops, uvs): lp[uvl].uv = (ii / nt, jj / nr)
    me = bpy.data.meshes.new("wing"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("wing", me); o.data.materials.append(M_FABRIC); link(o)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.008; smooth(o)
    # armature: radial struts with a joint halfway, plus rim wire
    for i in range(2, nt, 7):
        th, R = Rs[i]
        pts = [wing_point(sx, th, s, R) for s in (0.06, 0.40, 0.72, 0.96)]
        chain(pts, [0.015, 0.012, 0.009, 0.006], M_GUN, bolts=False, jscale=1.3)
    # two main spars
    for pts in ([Vector((0.12 * sx, 0.18, 2.05)), Vector((0.7 * sx, 0.30, 2.75)), Vector((1.4 * sx, 0.38, 3.0))],
                [Vector((0.12 * sx, 0.18, 2.05)), Vector((0.8 * sx, 0.34, 1.75)), Vector((1.6 * sx, 0.50, 1.2))]):
        chain(pts, [0.032, 0.020, 0.010], M_GUN, bolts=True)
    # shoulder-blade mount: big hinge with a motor housing
    m = Vector((0.12 * sx, 0.17, 2.05))
    joint(m, 0.075, hinge=(0, 0, 1))
    cyl(m + Vector((0.0, 0.03, -0.1)), m + Vector((0.0, 0.03, 0.12)), 0.035, mat=M_PAINT, name="motor")

# ---------- folded wings: two layered panels hanging straight down behind the shoulders like a cloak ----------
def fold_pos(sx, t, s, layer):
    L = (1.75 if layer == 0 else 1.15)
    xr = (0.10 if layer == 0 else 0.16)
    wid = (0.46 if layer == 0 else 0.36)
    x = sx * (xr + wid * t * (0.65 + 0.8 * s) + 0.20 * s ** 2)
    z = 2.12 - s * L * (1.0 - 0.28 * abs(t - 0.45))
    y = (0.17 if layer == 0 else 0.25) + 0.12 * s + 0.05 * math.sin(t * 3.0 + s * 4.0)
    return Vector((x, y, z))

def folded_wing(sx, layer):
    nt, nr = 22, 26
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UV")
    rnd = random.Random(7 + layer + (3 if sx > 0 else 0))
    verts = []
    for i in range(nt + 1):
        t = i / nt
        tear = 1.0 - 0.10 * abs(math.sin(t * 7.0 + 0.5)) - 0.14 * rnd.random() ** 2
        if i % 5 == 2: tear -= 0.18
        row = []
        for j in range(nr + 1):
            s = j / nr * tear
            row.append(bm.verts.new(fold_pos(sx, t, s, layer)))
        verts.append(row)
    for i in range(nt):
        for j in range(nr):
            vs = [verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]]
            uvs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if sx > 0: vs.reverse(); uvs.reverse()
            try: f = bm.faces.new(vs)
            except ValueError: continue
            for lp, (ii, jj) in zip(f.loops, uvs): lp[uvl].uv = (ii / nt, jj / nr)
    me = bpy.data.meshes.new("wing"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("wing", me); o.data.materials.append(M_FABRIC); link(o)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.008; smooth(o)
    # armature: outer and inner spar plus vertical ribs, jointed
    ribs = (0.0, 0.3, 0.65, 1.0) if layer == 0 else (0.15, 0.55, 0.95)
    for t in ribs:
        pts = [fold_pos(sx, t, s, layer) for s in (0.03, 0.30, 0.62, 0.90)]
        rad = [0.030, 0.020, 0.013, 0.008] if t in (0.0, 1.0) else [0.018, 0.013, 0.009, 0.006]
        chain(pts, rad, M_GUN, bolts=(t in (0.0, 1.0)), jscale=1.25)
    for sy in (0.45, 0.80):
        pts = [fold_pos(sx, t, sy, layer) for t in (0.0, 0.5, 1.0)]
        chain(pts, [0.010, 0.008, 0.007], M_GUN, bolts=False, jscale=1.3)
    if layer == 0:
        m = Vector((0.12 * sx, 0.17, 2.08))
        joint(m, 0.07, hinge=(1, 0, 0))
        cyl(m + Vector((0.0, 0.03, -0.09)), m + Vector((0.0, 0.03, 0.10)), 0.034, mat=M_PAINT, name="motor")

if WINGS == "folded":
    for sx in S:
        folded_wing(sx, 0); folded_wing(sx, 1)
else:
    wing(-1); wing(1)

# ---------- stage ----------
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); fl = bpy.context.active_object; fl.data.materials.append(M_FLOOR)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 8), rotation=(math.radians(90), 0, 0)); wl = bpy.context.active_object
wm = bpy.data.materials.new("wall"); wm.use_nodes = True; wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.004, 0.004, 0.006, 1); wl.data.materials.append(wm)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.002, 0.002, 0.004, 1); sc.world = w

def light(name, kind, loc, energy, color, size=1.0, target=(0, 0, 1.6)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; link(o)
    dirv = Vector(target) - Vector(loc); o.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
    return o
light("rimL", "AREA", (-2.4, 2.0, 3.8), 420, (0.45, 0.55, 1.0), 1.2)
light("rimR", "AREA", (2.4, 2.0, 3.8), 420, (0.45, 0.55, 1.0), 1.2)
light("top", "AREA", (0, -0.6, 5.0), 150, (0.8, 0.85, 1.0), 2.0, (0, -0.2, 2.0))
light("fill", "AREA", (0.5, -5.0, 1.8), 70, (0.9, 0.75, 0.7), 3.0, (0, 0, 2.0))
light("eyeglow", "POINT", (0, -0.9, 2.6), 5, (1.0, 0.08, 0.04))

# ---------- optional: stand Barnaby beside him at his in-game size (view "compare") ----------
if "compare" in VIEWS:
    bl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "barnaby.blend")
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(bl, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new("cmp_root", None); link(root)
    root.location = (-2.0, 0.0, 0.0); root.scale = (1.35, 1.35, 1.35)
    for o in set(bpy.data.objects) - before - {root}:
        if o is None or not o.name.startswith("barnaby") or o.type in ("LIGHT", "CAMERA"):
            continue
        link(o)
        if o.parent is None: o.parent = root
    light("barnabyfill", "AREA", (-3.0, -4.5, 3.2), 500, (1.0, 0.85, 0.7), 2.5, (-2.0, 0.0, 1.4))

if RIG:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "moth_rig_block.py"), encoding="utf8").read())

# ---------- render ----------
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); link(cam); sc.camera = cam
SHOTS = {
    "front": dict(loc=(0.0, -7.4, 1.35), tgt=(0, 0, 1.75), lens=50, res=(1100, 1500)),
    "side": dict(loc=(7.2, -1.2, 1.5), tgt=(0, 0, 1.75), lens=50, res=(1100, 1500)),
    "compare": dict(loc=(-0.4, -10.5, 1.5), tgt=(-0.4, 0, 1.45), lens=38, res=(1700, 1000)),
    "back": dict(loc=(0.0, 5.2, 1.35), tgt=(0, 0, 1.75), lens=40, res=(1100, 1500)),
    "pose": dict(loc=(3.9, -5.4, 1.9), tgt=(0, 0, 1.6), lens=48, res=(1300, 1500)),
    "face": dict(loc=(0.45, -1.7, 2.40), tgt=(0, -0.2, 2.34), lens=70, res=(1100, 1100)),
}
os.makedirs(OUT, exist_ok=True)
for v in VIEWS:
    s = SHOTS[v]
    cam.location = s["loc"]; cam_d.lens = s["lens"]
    cam.rotation_euler = (Vector(s["tgt"]) - Vector(s["loc"])).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = s["res"]
    if RIG: pose(POSE_TEST if v == "pose" else {})
    sc.render.filepath = os.path.join(OUT, f"{PREFIX}_{v}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)
if "compare" not in VIEWS: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), PREFIX + ("_rigged" if RIG else "") + ".blend"))
if RIG:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "moth_export_block.py"), encoding="utf8").read())
