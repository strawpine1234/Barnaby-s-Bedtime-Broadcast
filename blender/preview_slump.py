"""Quick look at the Understudy on cam 5 and in the booth."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms):
    importlib.reload(module)

bbb_rooms.character_collections()
with bbb_lib.cycles_gpu():
    cast = bbb_rooms.ROOMS["5"]()
    bbb_lib.cycles_scene(bpy.context.scene, 40)
    for name, ob in cast.items():
        ob.hide_render = name != "understudy"
    bbb_pose.strike("5", "understudy", cast["understudy"])
    bbb_lib.render(ROOT + r"\preview\slump_5.png")
    scene, sides, main = bbb_rooms.booth()
    bbb_lib.cycles_scene(scene, 40)
    for key, side in sides.items():
        bbb_pose.strike("booth", "understudy", side["under"])
        bbb_pose.strike("booth", "odette" if key == "L" else "wallace", side["visitor"])
        bbb_rooms.booth_state(sides, main, key, 0, 1, key == "R", True)
    bbb_lib.render(ROOT + r"\preview\slump_booth.png")
result = {"ok": True}
