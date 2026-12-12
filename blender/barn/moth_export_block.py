# exec()'d at the very end of moth.py when MOTH_RIG=1 (after the renders and the .blend are saved: this empties the scene).
# Writes blender/barn/moth_export/<open|folded>.glb in the same layout as the Barn cast (alley_cast.py): a tree of
# j_<joint> nodes (location relative to the parent joint), one merged mesh m_<joint> on each, plain materials.
# Not under assets/: blender/ is .gdignore'd, so the game neither imports nor references it.
import bmesh

EXPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moth_export")
os.makedirs(EXPORT_DIR, exist_ok=True)
NAME = "folded" if WINGS == "folded" else "open"

def flat(name, color, rough, metal=0.0, glow=0.0):
    m = bpy.data.materials.new("x_" + name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if glow:
        b.inputs["Emission Color"].default_value = (1.0, 0.02, 0.01, 1); b.inputs["Emission Strength"].default_value = glow
    return m

SIMPLE = {
    "moth_paint": flat("paint", (0.012, 0.012, 0.015, 1), 0.45),
    "moth_gunmetal": flat("gunmetal", (0.07, 0.07, 0.08, 1), 0.42, 1.0),
    "moth_rubber": flat("rubber", (0.015, 0.015, 0.018, 1), 0.85),
    "moth_fabric": flat("fabric", (0.008, 0.008, 0.011, 1), 0.92),
    "moth_iris": flat("iris", (0.02, 0.0, 0.0, 1), 0.3, 0.0, 6.0),
    "moth_led": flat("led", (0.02, 0.0, 0.0, 1), 0.3, 0.0, 6.0),
}
order = list(SIMPLE.values())

def joint_of(o):
    p = o.parent
    while p:
        if p.name.startswith("moth_") and p.name[5:] in nodes: return p.name[5:]
        p = p.parent
    return None

deps = bpy.context.evaluated_depsgraph_get()
groups = {j: {"v": [], "f": [], "m": [], "s": []} for j in JOINTS}
skipped = 0
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE"): continue
    j = joint_of(o)
    if j is None: continue
    if any(m and m.name == "moth_glass" for m in (o.data.materials if o.type == "MESH" else [])):
        skipped += 1; continue               # the clear lens shell over each eye: not worth a see-through draw in game
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(o.matrix_world)
    g = groups[j]; base = len(g["v"])
    g["v"] += [tuple(v.co) for v in me.vertices]
    names = [m.name if m else "moth_paint" for m in me.materials] or ["moth_paint"]
    for p in me.polygons:
        g["f"].append(tuple(base + i for i in p.vertices))
        nm = names[min(p.material_index, len(names) - 1)]
        g["m"].append(order.index(SIMPLE.get(nm, SIMPLE["moth_paint"])))
        g["s"].append(p.use_smooth)
    bpy.data.meshes.remove(me)

# clear the working scene, then build only the export tree
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
out_nodes = {}
for name, (par, p) in JOINTS.items():
    e = bpy.data.objects.new("j_" + name, None); sc.collection.objects.link(e)
    e.location = p - (JOINTS[par][1] if par else Vector((0, 0, 0)))
    if par: e.parent = out_nodes[par]
    out_nodes[name] = e
tris = 0
for name, g in groups.items():
    if not g["f"]: continue
    me = bpy.data.meshes.new("m_" + name)
    me.from_pydata([Vector(v) - JOINTS[name][1] for v in g["v"]], [], g["f"])
    for m in order: me.materials.append(m)
    me.polygons.foreach_set("material_index", g["m"]); me.polygons.foreach_set("use_smooth", g["s"])
    me.update()
    part = bpy.data.objects.new("m_" + name, me); sc.collection.objects.link(part)
    part.parent = out_nodes[name]
    tris += sum(len(p.vertices) - 2 for p in me.polygons)
bpy.context.view_layer.update()
path = os.path.join(EXPORT_DIR, NAME + ".glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_animations=False, export_yup=True)
import shutil
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), PREFIX + "_joints.json"), os.path.join(EXPORT_DIR, NAME + "_joints.json"))
print("EXPORTED", path, "tris", tris, "joints", len(JOINTS), "lens shells skipped", skipped, "bytes", os.path.getsize(path))
