"""Line up the Barnaby's Bowling Barn cast and render them.

blender -b --factory-startup --python preview_barn_cast.py   (env WHO=ricky for one close-up, PREVIEW=1 for fast)
Writes blender/preview/barn_cast[_who].png
"""
import importlib
import math
import os
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy

import bbb_lib
import bbb_barn_cast
importlib.reload(bbb_lib)
importlib.reload(bbb_barn_cast)
from bbb_lib import box, camera, fresh_scene, lamp, mat

WHO = os.environ.get("WHO")
PREVIEW = bool(os.environ.get("PREVIEW"))
CLOSE = bool(os.environ.get("CLOSE"))
OUT = os.path.join(ROOT, "preview", "barn_cast" + ("_" + WHO if WHO else "") + ("_close" if CLOSE else "") + os.environ.get("TAG", "") + ".png")

scene = fresh_scene("BARNCAST")
scene.render.resolution_x, scene.render.resolution_y = (1400, 700) if not WHO else (900, 1100)

names = [WHO] if WHO else list(bbb_barn_cast.CAST)
gap = 1.7
for i, name in enumerate(names):
    x = (i - (len(names) - 1) / 2) * gap
    root = bbb_barn_cast.CAST[name]()
    root.location = (x, 0, 0)
    root.rotation_euler.z = {"ricky": 0.15, "sally": 0.0, "hank": -0.1, "barnaby": -0.1}[name] if not WHO else float(os.environ.get("ROT", "0.25"))

# A barn: checkered lino and red timber boards.
floor = bpy.data.materials.new("barn_floor")
floor.use_nodes = True
nt = floor.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Roughness"].default_value = 0.25
bsdf.inputs["Coat Weight"].default_value = 0.6
coord = nt.nodes.new("ShaderNodeNewGeometry")
check = nt.nodes.new("ShaderNodeTexChecker")
check.inputs["Color1"].default_value = (0.9, 0.88, 0.8, 1)
check.inputs["Color2"].default_value = (0.5, 0.05, 0.05, 1)
check.inputs["Scale"].default_value = 3.0
nt.links.new(coord.outputs["Position"], check.inputs["Vector"])
nt.links.new(check.outputs["Color"], bsdf.inputs["Base Color"])
box((0, 0, -0.05), (14, 9, 0.1), floor, name="floor", bevel=0)
box((0, 2.4, 2.2), (14, 0.1, 5), mat("barn_wall", (0.16, 0.04, 0.03), rough=0.55, grime=0.1, scale=2), name="wall", bevel=0)
lamp((-2.4, -4.5, 4.2), (0, 0, 1.2), 380, (1, 0.9, 0.75), size=3)
lamp((3.0, -3.5, 2.4), (0, 0, 1.2), 180, (0.85, 0.9, 1.0), size=2.5)
lamp((0, 1.4, 3.2), (0, 0, 1.4), 300, (1, 0.7, 0.45), size=2)
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.03, 1)
if WHO:
    top = bbb_barn_cast.FACE_HEIGHT[WHO]
    if CLOSE:
        camera((0.35, -2.0, top), (0, 0, top - 0.02), lens=60)
    else:
        camera((0, -max(top * 3.4, 2.4), top * 0.6), (0, 0, top * 0.5), lens=50)
else:
    camera((0, -8.2, 1.3), (0, 0, 1.2), lens=42)

with bbb_lib.cycles_gpu():
    bbb_lib.cycles_scene(scene, 40 if PREVIEW else 160)
    bbb_lib.render(OUT)
result = {"out": OUT}
