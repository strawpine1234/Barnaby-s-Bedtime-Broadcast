"""After-hours art. ONLY (a list of rooms) and SAMPLES can be overridden for previews."""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import json
import os

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_rooms
import bbb_roam
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms, bbb_roam):
    importlib.reload(module)

OUT = r"C:\Users\antho\Desktop\FNAF Fangame\assets\roam"
ONLY = None
SAMPLES = 64
WHO = [("odette", "odette", "4A"), ("wallace", "wallace", "7A"), ("pippin", "pippin", "3"), ("barnaby", "barnaby", "7A"), ("barnaby2", "barnaby", "7B")]

os.makedirs(OUT, exist_ok=True)
bbb_rooms.character_collections()
spots, count = {}, 0
with bbb_lib.cycles_gpu():
    for name in bbb_roam.HUNTER:
        if ONLY and name not in ONLY:
            continue
        scene = bbb_roam.build(name)
        bbb_lib.cycles_scene(scene, SAMPLES)
        spots[name] = bbb_roam.spots(name)
        bbb_lib.render(OUT + rf"\{name}_empty.png")
        for label, who, place in WHO:
            if (name == "B" and who != "pippin") or (ONLY and label not in ("wallace", "barnaby2")):
                continue
            x, y, z = bbb_roam.HUNTER[name]
            if label == "barnaby2":
                x, y, z = x * 0.5, 3.5, z
            elif label == "barnaby" and name not in ("P", "4B", "7B"):
                y += 0.9
            elif who == "pippin" and name != "B":
                y -= 0.5
            ob = bbb_rooms.put(who, (x, y, z), -x / y * 0.8 if y else 0)
            bbb_pose.strike(place, who, ob)
            ob.rotation_euler.z = -x / y * 0.8
            bbb_lib.render(OUT + rf"\{name}_{label}.png")
            bpy.data.objects.remove(ob)
            count += 1
    for name in bbb_roam.SPRITES:
        scene = bbb_roam.sprite_scene(name)
        bbb_lib.cycles_scene(scene, 64)
        scene.render.image_settings.color_mode = "RGBA"
        bbb_lib.render(OUT + rf"\item_{name}.png")
if not ONLY:
    with open(OUT + r"\spots.json", "w") as f:
        json.dump(spots, f)
result = {"images": count}
