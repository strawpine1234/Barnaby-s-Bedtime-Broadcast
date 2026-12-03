"""Build all five animatronics side by side. render_lineup.py renders them."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
importlib.reload(bbb_lib)
importlib.reload(bbb_cast)
importlib.reload(bbb_pose)
from bbb_lib import box, camera, fresh_scene, lamp, mat

scene = fresh_scene()
# Meshes left over from our earlier drafts keep old materials alive.
bpy.data.batch_remove([m for m in bpy.data.meshes if m.users == 0])
for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)
GAP = 1.6
for i, build in enumerate(bbb_cast.CAST.values()):
    bbb_pose.rig(build()).location.x = (i - 2) * GAP
box((0, 0, -0.05), (16, 9, 0.1), mat("floor", (0.07, 0.06, 0.05), rough=0.5, grime=0.8, scale=2), name="floor", bevel=0)
box((0, 2.6, 2), (16, 0.1, 5), mat("wall", (0.07, 0.075, 0.06), grime=0.85, scale=1.5), name="wall", bevel=0)
for i in range(5):
    x = (i - 2) * GAP
    lamp((x - 0.9, -2.4, 3.3), (x, 0, 1.3), 42, color=(1, 0.78, 0.5), size=0.3)
    lamp((x + 0.8, 1.6, 2.6), (x, 0, 1.5), 45, color=(0.45, 0.7, 0.75), size=0.5)
camera((0, -9.2, 1.35), (0, 0, 1.2), lens=39)
for i, name in enumerate(bbb_cast.CAST):
    x, z = (i - 2) * GAP, bbb_cast.FACE_HEIGHT[name]
    camera((x - 0.25, -2.5, z - 0.05), (x, 0, z - 0.08), lens=58).name = "face_" + name
    camera((x - 0.3, -2.8, 0.9) if name == "pippin" else (x - 0.5, -5.4, 1.4), (x, 0, 0.72 if name == "pippin" else 1.22), lens=40).name = "full_" + name
scene.camera = next(o for o in scene.objects if o.type == "CAMERA" and o.name.startswith("cam"))
bpy.ops.wm.save_as_mainfile(filepath=ROOT + r"\cast.blend", copy=True)
result = {"objects": len(scene.objects)}
