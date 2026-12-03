"""Only the control booth's after-hours views (B_empty, B_pippin) and its entry in spots.json.

The same as render_roam.py does for the booth, for when only the booth has changed.
"""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import json

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_rooms
import bbb_roam
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms, bbb_roam):
    importlib.reload(module)

OUT = r"C:\Users\antho\Desktop\FNAF Fangame\assets\roam"
SAMPLES = 64

bbb_rooms.character_collections()
with bbb_lib.cycles_gpu():
    scene = bbb_roam.build("B")
    bbb_lib.cycles_scene(scene, SAMPLES)
    spot = bbb_roam.spots("B")
    bbb_lib.render(OUT + r"\B_empty.png")
    x, y, z = bbb_roam.HUNTER["B"]
    ob = bbb_rooms.put("pippin", (x, y, z), -x / y * 0.8)
    bbb_pose.strike("3", "pippin", ob)
    ob.rotation_euler.z = -x / y * 0.8
    bbb_lib.render(OUT + r"\B_pippin.png")
    bpy.data.objects.remove(ob)
with open(OUT + r"\spots.json") as f:
    spots = json.load(f)
spots["B"] = spot
with open(OUT + r"\spots.json", "w") as f:
    json.dump(spots, f)
result = {"B": spot}
