import bpy, math, os
from mathutils import Vector
sc = bpy.data.scenes["BARNABY"]
bpy.context.window.scene = sc
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 800
try: sc.eevee.taa_render_samples = 16
except Exception: pass
cam = bpy.data.objects.get("sq_cam") or bpy.data.objects.new("sq_cam", bpy.data.cameras.new("sq_cam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
cam.data.lens = LENS if "LENS" in globals() else 70
cam.data.clip_start = 0.01
sc.camera = cam
out = "C:/Users/antho/Desktop/FNAF Fangame/blender/preview/barnaby1_"
done = []
for name, aim, yaw, pitch, dist in VIEWS:
    a, p = math.radians(yaw), math.radians(pitch)
    aim = Vector(aim)
    cam.location = aim + Vector((math.sin(a)*math.cos(p), -math.cos(a)*math.cos(p), math.sin(p))) * dist
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = out + name + ".png"
    bpy.ops.render.render(write_still=True)
    done.append(name)
result = {"done": done}
