"""Render every state of the control booth. Each image holds both sides in the same state."""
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
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms):
    importlib.reload(module)

TILT_FRAMES = 10 # Must match NightConfig.TILT_FRAMES.
ONLY_VISITORS = False # True skips the images nobody stands in.
SPOTS_ONLY = bool(os.environ.get("SPOTS_ONLY")) # Only rewrite booth_buttons.json: no pictures.
ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets"

os.makedirs(ASSETS + r"\office", exist_ok=True)
bbb_rooms.character_collections()
scene, sides, main = bbb_rooms.booth()
for key, side in sides.items():
    bbb_pose.strike("booth", "odette" if key == "L" else "wallace", side["visitor"])
    bbb_pose.strike("booth", "understudy", side["under"])
bpy.context.view_layer.update()
spots = {}
for key, side in sides.items():
    for what, ob in side["on"].items():
        x, y = bbb_rooms.booth_pixel(scene, ob.matrix_world.translation)
        spots[f"{what} {key}"] = [round(x - 30), round(y - 26), 60, 52] # The buttons are 54 px apart.
# Barnaby's nose on the cast poster: press it and it honks. Bigger than the nose, which is only a few pixels here.
poster = next(ob for ob in scene.objects if ob.name.startswith("cast_poster"))
x, y = bbb_rooms.booth_pixel(scene, bbb_rooms.cast_poster_point(poster, *bbb_rooms.CAST_NOSE))
spots["nose"] = [round(x - 12), round(y - 12), 24, 24]
with open(ASSETS + r"\booth_buttons.json", "w") as f:
    json.dump(spots, f)
if SPOTS_ONLY:
    raise SystemExit(0)
count = 0
with bbb_lib.cycles_gpu():
    bbb_lib.cycles_scene(scene, 80)
    for door in (0, 1):
        for light in (0, 1):
            for visitor in range(light + 1):
                for under in (0, 1):
                    for key in sides:
                        bbb_rooms.booth_state(sides, main, key, door, light, visitor, under)
                    if not visitor and ONLY_VISITORS:
                        continue
                    # The plain file is the last frame, head fully tipped; _t0 is upright.
                    for frame in range(TILT_FRAMES if visitor else 1):
                        tail = ""
                        if visitor:
                            for name in bbb_pose.CURIOUS:
                                bbb_pose.wonder(name, frame / (TILT_FRAMES - 1))
                            bpy.context.view_layer.update()
                            if frame < TILT_FRAMES - 1:
                                tail = f"_t{frame}"
                        bbb_lib.render(ASSETS + rf"\office\booth_d{door}l{light}v{visitor}u{under}{tail}.png")
                        count += 1
    if not ONLY_VISITORS:
        for key in sides:
            bbb_rooms.booth_state(sides, main, key, 0, 0, dark=True)
        bbb_lib.render(ASSETS + r"\office\booth_dark.png")
result = {"images": count + 1, "spots": spots}
