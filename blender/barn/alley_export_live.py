"""Exports the alley as it is in the open Blender (hand edits included) to assets/alley/alley.glb. Unlike alley_export.py it
does NOT rebuild the blockout first, so nothing done by hand in the scene is lost. Backs the old glb up as alley.glb.bak."""
import os, shutil
# glTF reads the shader, not the viewport colour the blockout is drawn with
for m in bpy.data.materials:
    if m.name.startswith("al_") and m.node_tree:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            *rgb, a = m.diffuse_color
            b.inputs["Base Color"].default_value = (*rgb, 1.0)
            b.inputs["Roughness"].default_value = 0.9
            b.inputs["Alpha"].default_value = a
            if a < 1: m.surface_render_method = "BLENDED"
            if m.name.startswith("al_k_steel"):                            # kitchen stainless catches the light
                b.inputs["Metallic"].default_value = 0.55
                b.inputs["Roughness"].default_value = 0.42
            if m.name in ("al_br_chrome", "al_br_steel"):                  # break room chrome and stainless
                b.inputs["Metallic"].default_value = 0.6
                b.inputs["Roughness"].default_value = 0.35
            if m.name == "al_desk_glow":                                   # the monitor's text lights up
                b.inputs["Emission Color"].default_value = (*rgb, 1.0)
                b.inputs["Emission Strength"].default_value = 2.0

# metals shine, balls and pins gloss, cloth stays matte (alley_materials.py, next to the blend)
exec(compile(open(os.path.join(os.path.dirname(bpy.data.filepath), "alley_materials.py"), encoding="utf-8").read(), "alley_materials.py", "exec"))

sc = bpy.data.scenes["ALLEY"]
figures = ("al_barnaby", "al_sally", "al_ricky_body", "al_ricky_head", "al_hank_")
bpy.context.window.scene = sc
bpy.context.view_layer.update()
for o in list(sc.collection.all_objects):      # a copy: changing objects while walking the live list can crash
    o.select_set(o.type == "MESH" and o.name.startswith("al_") and not o.name.startswith(figures))
out = "C:/Users/antho/Desktop/FNAF Fangame/assets/alley/"
os.makedirs(out, exist_ok=True)
if os.path.exists(out + "alley.glb"): shutil.copy(out + "alley.glb", out + "alley.glb.bak")
bpy.ops.export_scene.gltf(filepath=out + "alley.glb", export_format="GLB", use_selection=True, use_active_scene=True,
                          export_apply=True, export_cameras=False, export_lights=False)
result = {"exported": sum(o.select_get() for o in sc.collection.all_objects), "bytes": os.path.getsize(out + "alley.glb")}
