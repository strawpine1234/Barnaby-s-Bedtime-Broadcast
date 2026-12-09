"""Stands each character on each of its spots and renders it through the camera meant to show it
(blender/preview/alley_spots.png). Run after alley_routes.py's STOPS change. Prints how much of each is seen."""
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_routes.py").read())
import os
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

# the camera that is meant to show each spot
VIEW = {"B1": 3, "B2": 4, "B3": 8, "B4": 5, "B5": 7, "S1": 3, "S2": 1, "S3": 9, "S4": 6, "S5": 12, "S6": 7,
        "R1": 1, "R2": 9, "R3": 9, "H1": 10, "H2": 11, "H3": 13, "H4": 14}
HEIGHT = {"B": 1.56, "S": 1.10, "R": 1.07, "H": 0.93}
COLOUR = {"B": BARNABY, "S": SALLY, "R": RICKY, "H": HANK}
NAME = {"B": "Barnaby", "S": "Sally", "R": "Ricky", "H": "Hank"}
DECK = {"B2": 0.12, "H4": -1.4}                                   # on a lane; on the tunnel floor

def stand(code, px, py):
    """A plain figure at true height: upright for three of them, on four legs for Hank."""
    who, h, z, m = code[0], HEIGHT[code[0]], DECK.get(code, 0.0), COLOUR[code[0]]
    c = P(px, py, z)
    if who == "H":
        along = (0, 1) if code == "H4" else (1, 0)                # lengthways down the tunnel
        a = Vector((along[0], along[1], 0))
        parts = [box("spot_body", c + Vector((0, 0, 0.48)), (0.34, 0.34, 0.3), m, group="spot"),
                 box("spot_head", c - a * 0.34 + Vector((0, 0, 0.76)) if code == "H4" else c + a * 0.38 + Vector((0, 0, 0.76)), (0.24, 0.24, 0.26), m, group="spot")]
        parts[0].scale = (1 + 1.1 * abs(a.x), 1 + 1.1 * abs(a.y), 1)
        for u in (-0.26, 0.26):
            for v in (-0.11, 0.11):
                side = Vector((-a.y, a.x, 0))
                parts.append(box("spot_leg", c + a * u + side * v + Vector((0, 0, 0.17)), (0.09, 0.09, 0.34), m, group="spot"))
        return parts
    return [cyl("spot_body", c + Vector((0, 0, h * 0.37)), 0.22, h * 0.74, m, 0.17, group="spot"),
            cyl("spot_head", c + Vector((0, 0, h * 0.87)), 0.17, h * 0.26, m, 0.14, group="spot")]

def seen(code, px, py, n):
    """Share of sample points up the figure that are in frame with nothing in the way."""
    cam = CAM_OBJ[n]; dg = bpy.context.evaluated_depsgraph_get(); good = total = 0
    right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for f in (0.2, 0.4, 0.6, 0.8, 0.95):
        for side in (-0.14, 0.0, 0.14):
            t = P(px, py, DECK.get(code, 0.0) + HEIGHT[code[0]] * f) + right * side; total += 1
            v = world_to_camera_view(sc, cam, t); d = t - cam.location
            if 0 < v.x < 1 and 0 < v.y < 1 and v.z > 0 and not sc.ray_cast(dg, cam.location + d.normalized() * 0.06, d.normalized(), distance=d.length - 0.08)[0]:
                good += 1
    return round(good / total, 2)

homes = [o for o in sc.collection.all_objects if o.name.startswith(("al_barnaby", "al_sally", "al_ricky_body", "al_ricky_head", "al_hank"))]
marks = [o for o in sc.collection.all_objects if o.name.startswith("mark_")]
for o in homes: o.hide_render = True
for o in homes + marks: o.hide_set(True)
sc.render.resolution_x, sc.render.resolution_y = 640, 360

score, tiles = {}, []
for letter, spots in STOPS.items():
    for k, (px, py) in enumerate(spots):
        code = f"{letter}{k + 1}"; n = VIEW[code]
        sc.render.resolution_x, sc.render.resolution_y = 640, 360
        bpy.context.view_layer.update()
        score[code] = [n, seen(code, px, py, n)]
        parts = stand(code, px, py)
        c = CAM_OBJ[n]; scale = 17 / c.data.lens
        tag = text("tag", f"{code}  {NAME[letter]}  -  camera {n}", c.matrix_world @ Vector((-0.41 * scale, 0.215 * scale, -0.42)), 0.026 * scale, INK, "tag")
        tag.rotation_euler = c.rotation_euler; tag.data.align_x = "LEFT"; tag.show_in_front = True
        shoot(n, 640, 360, "spot")
        tiles.append(grab("spot"))
        for o in parts + [tag]: bpy.data.objects.remove(o, do_unlink=True)

for o in homes: o.hide_render = False
for o in homes + marks: o.hide_set(False)
bar = np.ones((360, 6, 4), np.float32)
tiles += [np.ones((360, 640, 4), np.float32)] * (-len(tiles) % 4)  # blank tiles fill the last row
rows = [np.concatenate([x for t in tiles[i:i + 4] for x in (t, bar)][:-1], 1) for i in range(0, len(tiles), 4)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
grid = np.concatenate([x for row in rows[::-1] for x in (row, gap)][:-1], 0)
im = bpy.data.images.new("al_spots", grid.shape[1], grid.shape[0], alpha=True); im.pixels.foreach_set(grid.ravel())
im.filepath_raw = OUT + "spots.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
os.remove(OUT + "spot.png")
sc.camera = CAM_OBJ["top"]
result = score
