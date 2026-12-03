"""Render the five jumpscares: 22 frames each, 0.92 s at 24 fps."""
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

ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets"

import math
import random

os.makedirs(ASSETS + r"\jumpscares", exist_ok=True)
bbb_rooms.character_collections()
source = bpy.data.scenes["BBB"]
FRAMES = 22
with bbb_lib.cycles_gpu():
    for name in bbb_rooms.CAST:
        scene = bbb_lib.fresh_scene("SCARE")
        bbb_lib.cycles_scene(scene, 40)
        z = bbb_cast.FACE_HEIGHT[name]
        bbb_pose.strike("scare", name, bbb_rooms.put(name, (0, 0, 0)))
        bbb_lib.lamp((0.5, -1.7, z - 0.8), (0, 0, z), 26, (1, 0.8, 0.55), size=0.4)
        bbb_lib.lamp((-1.2, 0.9, z + 0.6), (0, 0, z), 30, (0.45, 0.65, 0.75), size=0.5)
        skull = source.objects[name + "_head"]
        jaw = source.objects.get(name + "_jaw")
        rest = skull.rotation_euler.copy()
        jaw_rest = jaw.rotation_euler.copy() if jaw else None
        rng = random.Random(name)
        # Pippin is child height with a long snout, so he is seen from above.
        above = 0.5 if name == "pippin" else 0.0
        if above:
            bbb_lib.lamp((-0.5, -1.5, z + 0.9), (0, 0, z), 22, (1, 0.8, 0.55), size=0.3)
        cam = bbb_lib.camera((0, -2.4, z), (0, 0, z), lens=30)
        try:
            for i in range(FRAMES):
                t = i / (FRAMES - 1)
                rush = 1 - (1 - min(1, t * 2.2)) ** 3
                dist = 2.4 - 1.42 * rush
                shake = 0.035 * rush
                cam.location = (rng.uniform(-shake, shake), -dist, z + 0.02 + above * dist + rng.uniform(-shake, shake))
                cam.rotation_euler = (math.pi / 2 - math.atan(above), rng.uniform(-.08, .08) * rush, 0)
                skull.rotation_euler = (rest.x - 0.08 + rng.uniform(-.05, .05), rest.y * (1 - rush) + rng.uniform(-.14, .14) * rush, rng.uniform(-.07, .07))
                if jaw:
                    jaw.rotation_euler.x = jaw_rest.x + 0.2 * rush * abs(math.sin(i * 0.9))
                bbb_lib.render(ASSETS + rf"\jumpscares\{name}_{i:02d}.png")
        finally:
            skull.rotation_euler = rest
            if jaw:
                jaw.rotation_euler = jaw_rest
result = {"done": list(bbb_rooms.CAST)}
