"""Four room views (arcade, lanes, kitchen, maintenance) to compare floors and wallpaper -> preview/alley_rooms{TAG}.png.
Run in the namespace left by alley_blockout.py (uses P, sc, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
from mathutils import Vector
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
views = [((300, 330, 1.6), (128, 250, 0.9), 22), ((800, 430, 1.7), (1150, 160, 0.7), 20),
         ((525, 405, 1.7), (345, 290, 0.8), 18), ((700, 240, 1.7), (560, 175, 0.8), 18)]
tiles = []
for i, (a, b, lens) in enumerate(views):
    eye.location = P(*a); eye.rotation_euler = (P(*b) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 900, 560, f"w{i}"); tiles.append(grab(f"w{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((560, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (0, 2)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([rows[1], gap, rows[0]], 0)                  # grab is bottom-up, so this puts room 1 at the top
im = bpy.data.images.new("al_roomsheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "rooms" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(4): os.remove(OUT + f"w{i}.png")
