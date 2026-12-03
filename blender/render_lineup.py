"""Render the cast in Cycles from the open Blender, then restore its settings."""
import time

import bpy

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
scene = bpy.data.scenes["BBB"]
prefs = bpy.context.preferences.addons["cycles"].preferences
old_type = prefs.compute_device_type
old_engine = scene.render.engine
old_camera = scene.camera
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
old_use = [(d, d.use) for d in prefs.devices]
times = {}
try:
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 128
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    for cam in [o for o in scene.objects if o.type == "CAMERA"]:
        start = time.time()
        scene.camera = cam
        name = cam.name if cam.name.startswith(("face_", "full_")) else "lineup"
        scene.render.filepath = ROOT + "\\" + name + ".png"
        bpy.ops.render.render(write_still=True, scene=scene.name)
        times[name] = round(time.time() - start, 1)
finally:
    for d, use in old_use:
        d.use = use
    prefs.compute_device_type = old_type
    scene.render.engine = old_engine
    scene.camera = old_camera
result = {"seconds": times, "restored_device_type": prefs.compute_device_type}
