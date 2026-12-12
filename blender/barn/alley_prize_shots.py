"""The prize shelf behind the counter, left and right halves, then top and bottom close views -> preview/alley_prizes{TAG}.png.
Run in the namespace left by alley_blockout.py (uses sc, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
from mathutils import Vector
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
X0, YA, YB = -15.8, -6.93, -4.655
tiles = []
views = [((-12.3, -7.4, 1.6), (-14.05, -7.4, 0.85), 34), ((-12.3, -5.0, 1.6), (-14.05, -5.0, 0.85), 34),
         ((-12.0, -6.27, 1.9), (-15.8, -6.27, 1.1), 22), ((-12.8, -6.27, 1.45), (-14.05, -6.27, 0.85), 30)]
for i, (at, look, lens) in enumerate(views):
    eye.location = Vector(at); eye.rotation_euler = (Vector(look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 900, 560, f"q{i}"); tiles.append(grab(f"q{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((560, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (0, 2)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([rows[0], gap, rows[1]], 0)
im = bpy.data.images.new("al_prizesheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "prizes" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(4): os.remove(OUT + f"q{i}.png")
