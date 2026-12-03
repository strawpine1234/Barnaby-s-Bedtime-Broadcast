"""Build the control booth and render two preview states."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms):
    importlib.reload(module)

scene, sides, main = bbb_rooms.booth()
for key, side in sides.items(): # Posed as in render_booth.py.
    bbb_pose.strike("booth", "odette" if key == "L" else "wallace", side["visitor"])
    bbb_pose.strike("booth", "understudy", side["under"])
with bbb_lib.cycles_gpu():
    bbb_lib.cycles_scene(scene, 64)
    bbb_rooms.booth_state(sides, main, "L", False, True, visitor=True)
    bbb_rooms.booth_state(sides, main, "R", True, True, visitor=True)
    bbb_lib.render(ROOT + r"\preview\booth_a.png")
    bbb_rooms.booth_state(sides, main, "L", False, False)
    bbb_rooms.booth_state(sides, main, "R", False, False, under=True)
    bbb_lib.render(ROOT + r"\preview\booth_b.png")
result = {"objects": len(scene.objects)}
