"""Pippin's newer hiding places: is anything in the way, and how does he look there?
Lists objects overlapping his spot and writes quick previews to preview/pippin_<cam>.png."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import os

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_mood
import bbb_rooms
import bbb_clear
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_mood, bbb_rooms, bbb_clear):
    importlib.reload(module)

CAMS = os.environ.get("PIPPIN_CAMS", "1A,1B,4A,4B,7A,7B").split(",")
SKIP = ("who_", "room", "floor", "wall", "ceiling", "pipe", "skirting")
bbb_rooms.character_collections()
report = {}
with bbb_lib.cycles_gpu():
    for cam_id in CAMS:
        cast = bbb_rooms.ROOMS[cam_id]()
        scene = bpy.context.scene
        bbb_lib.cycles_scene(scene, 24)
        scene.render.resolution_percentage = 50
        for name, ob in cast.items():
            bbb_pose.strike(cam_id, name, ob)
            ob.hide_render = name != "pippin"
        bbb_mood.apply(cam_id, cast, bbb_pose.POSES)
        hide, near = bbb_clear.touching("pippin", cast["pippin"])
        print("PIPPIN hides", cam_id, [o.name for o in hide], flush=True)
        for o in hide:
            o.hide_render = True
        report[cam_id] = near
        print("PIPPIN", cam_id, near, flush=True)
        if not os.environ.get("NO_RENDER"):
            bbb_lib.render(ROOT + rf"\preview\pippin_{cam_id}.png")
print("PIPPIN DONE", report, flush=True)
