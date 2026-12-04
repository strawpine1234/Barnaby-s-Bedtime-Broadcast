"""Render every legal line-up of every camera, plus a twitch pose per mover.
Litter a character would stand in is hidden while it is in the picture (bbb_clear)."""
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
import bbb_clear
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_mood, bbb_rooms, bbb_clear):
    importlib.reload(module)
# CAMS=1A,4A renders only those cameras; ONLY=pippin only the line-ups he is in.
CAMS = os.environ.get("CAMS", "").split(",") if os.environ.get("CAMS") else None
bbb_rooms.ONLY = os.environ.get("ONLY") or None

ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets"

os.makedirs(ASSETS + r"\cams", exist_ok=True)
bbb_rooms.character_collections()
source = bpy.data.scenes["BBB"]
spots, count = {}, 0
if CAMS and os.path.exists(ASSETS + r"\pippin_spots.json"):
    with open(ASSETS + r"\pippin_spots.json") as f:
        spots = json.load(f) # Only some cameras: keep the others' spots.
with bbb_lib.cycles_gpu():
    for cam_id, build in bbb_rooms.ROOMS.items():
        if CAMS and cam_id not in CAMS:
            continue
        cast = build()
        scene = bpy.context.scene
        bbb_lib.cycles_scene(scene, 80)
        for name, ob in cast.items():
            bbb_pose.strike(cam_id, name, ob)
        bbb_mood.apply(cam_id, cast, bbb_pose.POSES)
        if "pippin" in cast:
            at = cast["pippin"].location
            bpy.context.view_layer.update()
            pts = [world_to_camera_view(scene, scene.camera, at + Vector((x, y, z)))
                   for x in (-.5, .5) for y in (-.2, .2) for z in (0, 1.4)]
            xs, ys = [q.x * 1280 for q in pts], [(1 - q.y) * 720 for q in pts]
            spots[cam_id] = [round(min(xs)), round(min(ys)), round(max(xs) - min(xs)), round(max(ys) - min(ys))]
        litter = {name: bbb_clear.touching(name, ob)[0] for name, ob in cast.items()}
        for names in bbb_rooms.line_ups(cam_id, cast):
            for name, ob in cast.items():
                ob.hide_render = name not in names
                for piece in litter[name]:
                    piece.hide_render = name in names
            stem = ASSETS + rf"\cams\cam_{cam_id}_" + ("_".join(names) or "empty")
            bbb_lib.render(stem + ".png")
            count += 1
            for mover in names:
                skull = source.objects[mover + "_head"]
                rest = skull.rotation_euler.copy()
                skull.rotation_euler = (rest.x + 0.12, -rest.y * 0.8, rest.z + 0.3)
                try:
                    bbb_lib.render(stem + f"__t_{mover}.png")
                finally:
                    skull.rotation_euler = rest
                count += 1
with open(ASSETS + r"\pippin_spots.json", "w") as f:
    json.dump(spots, f)
result = {"images": count, "spots": spots}
