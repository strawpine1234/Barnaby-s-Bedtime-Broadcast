"""Ricky the Rooster, part A: stage, core body, head, legs. Run inside the open Blender."""
import sys, math
sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

# --- scene ---
sc = bpy.data.scenes.get("RICKY") or bpy.data.scenes.new("RICKY")
for m in [m for m in bpy.data.materials if m.name.startswith(("r_","floor"))]:
    bpy.data.materials.remove(m)
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.window.scene = sc
sc.render.engine = "BLENDER_EEVEE"

# --- materials ---
M = {
 "core": S.mat("r_core", "6b2c12", 0.9),
 "beak": S.mat("r_beak", "e0a02a", 0.35),
 "shank": S.mat("r_shank", "d9a928", 0.45, noise=0.6, scale=300),
 "comb": S.mat("r_comb", "b3121c", 0.28),
 "eye": S.mat("r_eye", "e8a317", 0.08),
 "pupil": S.mat("r_pupil", "050505", 0.05),
 "brass": S.mat("r_brass", "c9973b", 0.25, metal=1.0),
 "leather": S.mat("r_leather", "4a2a16", 0.6, noise=0.3, scale=180),
}

# --- helpers ---
def loft(name, sections, mat, ring=14, bevel=0.0):
    """sections: (y, half width, half height, z centre); last one may be a point."""
    bm = bmesh.new()
    rings = []
    for y, hw, hh, zc in sections:
        rings.append([bm.verts.new((hw * math.cos(2 * math.pi * i / ring), y, zc + hh * math.sin(2 * math.pi * i / ring))) for i in range(ring)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(ring):
            j = (i + 1) % ring
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bmesh.ops.contextual_create(bm, geom=list(rings[0]))
    bmesh.ops.contextual_create(bm, geom=list(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.link_bm(name, bm, mat, bevel=bevel)

def rod(name, a, b, ra, rb, mat, seg=14):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=(b - a).length)
    ob = S.link_bm(name, bm, mat)
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    return ob

# --- core body (hidden under feathers): leaning torso, S-neck, small head ---
def body(p):
    torso = S.capsule(p, (0, 0.09, 0.47), (0, -0.07, 0.68), 0.12, 0.165)
    chest = S.ell(p, (0, -0.10, 0.65), (0.15, 0.12, 0.15))
    back = S.ell(p, (0, 0.10, 0.57), (0.11, 0.10, 0.14))
    neck1 = S.capsule(p, (0, -0.08, 0.75), (0, -0.13, 0.88), 0.085, 0.05)
    neck2 = S.capsule(p, (0, -0.13, 0.88), (0, -0.17, 0.96), 0.05, 0.043)
    head = S.ell(p, (0, -0.18, 0.975), (0.046, 0.066, 0.05))
    d = S.smin(torso, chest, 0.07)
    d = S.smin(d, back, 0.05)
    d = S.smin(d, neck1, 0.07)
    d = S.smin(d, neck2, 0.04)
    d = S.smin(d, head, 0.025)
    for s in (-1, 1):
        d = S.smin(d, S.ell(p, (s * 0.10, 0.02, 0.36), (0.07, 0.095, 0.12)), 0.04)
    return d
core = S.mesh_from_field("ricky_body", body, (-0.3, -0.32, 0.15), (0.3, 0.3, 1.1), 0.011, [M["core"]])

# --- legs: yellow scaled shanks, talon feet, leather ankle strap, brass spur ---
for s, n in ((-1, "l"), (1, "r")):
    x = s * 0.10
    rod(f"ricky_shank_{n}", (x, 0.0, 0.05), (x, 0.0, 0.29), 0.032, 0.027, M["shank"])
    rod(f"ricky_knuckle_{n}", (x, 0.0, 0.035), (x, 0.0, 0.07), 0.04, 0.04, M["shank"], 12)
    for i, (dx, dy) in enumerate([(-0.065, -0.14), (0, -0.17), (0.065, -0.14), (0, 0.09)]):
        tip = (x + dx, dy, 0.014)
        rod(f"ricky_toe_{n}{i}", (x, 0.0, 0.04), tip, 0.02, 0.013, M["shank"], 10)
        rod(f"ricky_claw_{n}{i}", tip, (tip[0] + dx * 0.2, tip[1] + (-0.04 if dy < 0 else 0.04), 0.002), 0.013, 0.002, M["beak"], 8)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.041, radius2=0.041, depth=0.04)
    st = S.link_bm(f"ricky_strap_{n}", bm, M["leather"], smooth=True, bevel=0.002)
    st.location = (x, 0.0, 0.14)
    rod(f"ricky_spur_{n}", (x, 0.03, 0.14), (x, 0.095, 0.135), 0.016, 0.004, M["brass"], 10)
    S.cylinder(f"ricky_rowel_{n}", (x, 0.1, 0.135), 0.022, 0.006, M["brass"], rot=(0, 90, 0))

# --- head details ---
loft("ricky_beak_up", [(-0.222, 0.021, 0.017, 0.972), (-0.255, 0.016, 0.0125, 0.968), (-0.285, 0.006, 0.006, 0.958), (-0.298, 0.0015, 0.0015, 0.948)], M["beak"], 12)
loft("ricky_beak_lo", [(-0.222, 0.016, 0.008, 0.953), (-0.255, 0.011, 0.0065, 0.951), (-0.28, 0.0035, 0.0035, 0.945)], M["beak"], 12)
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    S.sphere(f"ricky_eye_{n}", (s * 0.039, -0.19, 0.985), 0.0175, M["eye"], scale=(0.55, 1, 1))
    S.sphere(f"ricky_pupil_{n}", (s * 0.0455, -0.192, 0.985), 0.009, M["pupil"], scale=(0.4, 1, 1))
    S.sphere(f"ricky_wattle_{n}", (s * 0.011, -0.215, 0.925), 0.01, M["comb"], scale=(0.5, 0.8, 3.2))
    S.sphere(f"ricky_lobe_{n}", (s * 0.044, -0.158, 0.955), 0.013, S.mat("r_lobe", "e8e0d0", 0.5), scale=(0.35, 0.9, 1.2))
# single serrated comb, a thick red slab
prof = [(-0.215, 1.005), (-0.208, 1.04), (-0.196, 1.03), (-0.188, 1.068), (-0.173, 1.042), (-0.162, 1.078),
        (-0.15, 1.04), (-0.14, 1.06), (-0.128, 1.012)]
bm = bmesh.new()
vs = [bm.verts.new((-0.009, y, z)) for y, z in prof]
f = bm.faces.new(vs)
ex = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0.018, 0, 0), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
comb = S.link_bm("ricky_comb", bm, M["comb"], bevel=0.004, segments=2)
sub = comb.modifiers.new("sub", "SUBSURF"); sub.levels = 2

# --- stage: floor, light, camera ---
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "floor"
fl.data.materials.append(S.mat("floor", "2a2420", 0.8))
bpy.data.collections  # (objects were linked to scene.collection by bpy.ops in the active scene)
for nm, loc, en in (("key", (-1.5, -2, 2.2), 450), ("fill", (2, -1.5, 1.2), 120), ("rim", (0.5, 2, 1.8), 250)):
    li = bpy.data.lights.new(nm, "AREA"); li.energy = en; li.size = 1.5
    lo = bpy.data.objects.new(nm, li); sc.collection.objects.link(lo); lo.location = loc
    d = Vector((0, 0, 0.6)) - Vector(loc)
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.world = sc.world or bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
result = {"objects": len(sc.objects), "tris": sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH")}
