# Exports the folded Mothman as ONE static mesh (no joints) so it can be placed in Godot for pictures.
# Run: blender.exe -b blender/barn/moth_folded.blend --python blender/barn/moth_static_export.py
import bpy, os
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moth_export", "folded_static.glb")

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
deps = bpy.context.evaluated_depsgraph_get()
verts, faces, mats, smooth = [], [], [], []
n_obj = 0
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.hide_render or max(o.dimensions) > 10:
        continue
    if o.type == "MESH" and any(m and m.name == "moth_glass" for m in o.data.materials):
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(o.matrix_world)
    base = len(verts)
    verts += [tuple(v.co) for v in me.vertices]
    names = [m.name if m else "moth_paint" for m in me.materials] or ["moth_paint"]
    for p in me.polygons:
        faces.append(tuple(base + i for i in p.vertices))
        nm = names[min(p.material_index, len(names) - 1)]
        mats.append(order.index(SIMPLE.get(nm, SIMPLE["moth_paint"])))
        smooth.append(p.use_smooth)
    bpy.data.meshes.remove(me)
    n_obj += 1
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
me = bpy.data.meshes.new("moth_static")
me.from_pydata(verts, [], faces)
for m in order:
    me.materials.append(m)
me.polygons.foreach_set("material_index", mats); me.polygons.foreach_set("use_smooth", smooth)
me.update()
ob = bpy.data.objects.new("moth_static", me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=False, export_animations=False, export_yup=True)
print("EXPORTED", OUT, "objects", n_obj, "faces", len(faces), "height", max(v[2] for v in verts), "bytes", os.path.getsize(OUT))
