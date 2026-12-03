"""Build every camera room and render one preview of each, fully occupied."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import os
import time

import bpy

import bbb_lib
import bbb_cast
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_rooms):
    importlib.reload(module)

os.makedirs(ROOT + r"\preview", exist_ok=True)
bbb_rooms.character_collections()
times = {}
with bbb_lib.cycles_gpu():
    for cam_id, build in bbb_rooms.ROOMS.items():
        start = time.time()
        cast = build()
        scene = bpy.context.scene
        # Only 1A holds more than one character at a time.
        for name, ob in cast.items():
            ob.hide_render = cam_id != "1A" and name != list(cast)[0]
        bbb_lib.cycles_scene(scene, 48)
        bbb_lib.render(ROOT + rf"\preview\cam_{cam_id}.png")
        times[cam_id] = round(time.time() - start, 1)
result = {"seconds": times}
