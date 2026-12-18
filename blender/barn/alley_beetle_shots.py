"""Render review views of the Beetle scene to shots_tmp/beetle_*.png (run inside Blender)."""
import math

import bpy
from mathutils import Vector

sc = bpy.data.scenes["Beetle"]
bpy.context.window.scene = sc
OUTDIR = "C:/Users/antho/Desktop/FNAF Fangame/shots_tmp/"
cam_d = bpy.data.cameras.get("bcam") or bpy.data.cameras.new("bcam")
cam = bpy.data.objects.get("bcam") or bpy.data.objects.new("bcam", cam_d)
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
sc.camera = cam
cam_d.lens = 45
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = "PNG"
VIEWS = VIEWS if "VIEWS" in globals() else {
    "quarter": ((5.2, 4.6, 1.5), (0, 0, 0.7)),
    "side": ((14.0, 0.0, 0.75), (0, 0, 0.75)),
    "rear": ((-3.8, -5.0, 1.4), (0, 0, 0.7)),
    "front": ((3.6, 5.2, 1.0), (0, 0.4, 0.7)),
}
done = []
for name, (loc, tgt) in VIEWS.items():
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUTDIR + "beetle_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    done.append(sc.render.filepath)
result = {"files": done}
