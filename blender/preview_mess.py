"""Quick look at the abandoned clutter in some rooms: blender/preview/mess_<room>.png."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_mood
import bbb_rooms
import bbb_mess
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_mood, bbb_mess, bbb_rooms):
    importlib.reload(module)

ONLY = globals().get("ONLY", ["1B", "2", "3", "5", "4A", "7B"])
SAMPLES = globals().get("SAMPLES", 32)
bbb_rooms.character_collections()
counts = {}
with bbb_lib.cycles_gpu():
    for cam_id in ONLY:
        cast = bbb_rooms.ROOMS[cam_id]()
        counts[cam_id] = len(bbb_mess.PIECES)
        scene = bbb_lib.bpy.context.scene
        bbb_lib.cycles_scene(scene, SAMPLES)
        for name, ob in cast.items():
            bbb_pose.strike(cam_id, name, ob)
        bbb_mood.apply(cam_id, cast, bbb_pose.POSES)
        bbb_lib.render(ROOT + rf"\preview\mess_{cam_id}.png")
result = {"pieces": counts}
