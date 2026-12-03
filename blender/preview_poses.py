"""Quick contact-sheet renders of every pose."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import json
import os

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_mood
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_mood, bbb_rooms):
    importlib.reload(module)

ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets"


bbb_rooms.character_collections()
done = []
with bbb_lib.cycles_gpu():
    for cam_id, build in bbb_rooms.ROOMS.items():
        cast = build()
        scene = bpy.context.scene
        bbb_lib.cycles_scene(scene, 24)
        scene.render.resolution_percentage = 50
        for name, ob in cast.items():
            bbb_pose.strike(cam_id, name, ob)
        bbb_mood.apply(cam_id, cast, bbb_pose.POSES)
        for name in cast:
            for other, ob in cast.items():
                ob.hide_render = cam_id != "1A" and other != name
            if cam_id != "1A" or name == "odette":
                bbb_lib.render(ROOT + rf"\preview\pose_{cam_id}_{name}.png")
                done.append(cam_id + name)
        scene.render.resolution_percentage = 100
result = {"done": done}
