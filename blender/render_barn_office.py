"""Render the Scorekeeper's Booth as layers.

blender -b --factory-startup --python render_barn_office.py
env PREVIEW=1: small and quick, into blender/preview/ ; LAYERS=base,slab,... picks some.
Layers go to assets/barn/office/<layer>.png, and the click spots to assets/barn_booth_buttons.json.
"""
import importlib
import json
import os
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy

import bbb_lib
import bbb_barn_cast
import bbb_barn_office as office
for module in (bbb_lib, bbb_barn_cast, office):
    importlib.reload(module)

PREVIEW = bool(os.environ.get("PREVIEW"))
WANT = [w for w in os.environ.get("LAYERS", "").split(",") if w]
ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets\barn\office"
OUT = os.path.join(ROOT, "preview") if PREVIEW else ASSETS
os.makedirs(OUT, exist_ok=True)

scene, parts = office.build()
bpy.context.view_layer.update()
if PREVIEW:
    scene.render.resolution_percentage = 60

static = [parts["base"], parts["glass"]]
layers = {
    "base": (static, False),
    "slab": ([parts["slab"]], True),
    "shutter": ([parts["shutter"]], True),
    "ricky": ([parts["ricky"]], True),
    "sally": ([parts["sally"]], True),
    "barnaby": ([parts["barnaby"]], True),
}
for k, g in enumerate(parts["cracks"], start=1):
    layers[f"crack{k}"] = ([g], True)
# A whole-room check: everything at once.
layers["all"] = (static + [parts["slab"], parts["shutter"], parts["ricky"], parts["sally"]] + parts["cracks"][1:2], False)

layers["ricky_peck"] = layers["ricky"]
POSES = {"ricky_peck": ("ricky_head", 0.5)} # Head nodded in, mid-peck.
layers["check"] = (static + [parts["ricky"]] + parts["cracks"][1:2], False)
names = WANT or ([n for n in layers if n not in ("all", "check")] if not PREVIEW else ["base", "ricky", "ricky_peck", "sally", "barnaby"])
with bbb_lib.cycles_gpu():
    bbb_lib.cycles_scene(scene, 40 if PREVIEW else 128)
    for name in names:
        groups, transparent = layers[name]
        office.show(scene, groups, transparent)
        pose = POSES.get(name)
        if pose:
            head = scene.objects[pose[0]]
            head.rotation_euler.x += pose[1]
        bbb_lib.render(os.path.join(OUT, f"barn_office_{name}.png" if PREVIEW else f"{name}.png"))
        if pose:
            head.rotation_euler.x -= pose[1]

if not PREVIEW:
    spots = {}
    for what, pt in (("handle", (office.DOOR_X + 0.42, office.FRONT_Y - 0.2, 1.25)),
                     ("lever", (-office.ROOM_X + 0.4, 0.34, 1.1)),
                     ("chute", (1.0, 1.7, 0.85)),
                     ("window_top_left", (-office.ROOM_X, office.WIN_Y0, office.WIN_Z1)),
                     ("window_bottom_right", (-office.ROOM_X, office.WIN_Y1, office.WIN_Z0)),
                     ("door_top_left", (-office.DOOR_X, office.FRONT_Y - 0.28, office.DOOR_H)),
                     ("door_bottom_right", (office.DOOR_X, office.FRONT_Y - 0.28, 0.0)),
                     ("crack", (-office.ROOM_X, office.CRACK_AT[0], office.CRACK_AT[1]))):
        x, y = office.pixel(pt)
        spots[what] = [round(x), round(y)]
    with open(r"C:\Users\antho\Desktop\FNAF Fangame\assets\barn_booth_buttons.json", "w") as f:
        json.dump(spots, f)
result = {"out": OUT, "layers": names}
