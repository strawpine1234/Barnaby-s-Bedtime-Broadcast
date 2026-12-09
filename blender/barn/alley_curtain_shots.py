"""Views of the doorway curtains, signs and shoe cubbies -> preview/alley_curtains.png. Run after alley_blockout.py or
alley_export.py in the same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
VIEWS = [((850, 215, 1.6), (751, 222, 1.25), 24),      # break room door from the bowling alley
         ((452, 505, 1.6), (440, 412, 1.35), 24),      # kitchen door on the main walkway
         ((955, 505, 1.6), (875, 502, 1.25), 24),      # storage door
         ((735, 325, 1.35), (632, 325, 1.15), 28)]      # the shoe cubbies
tiles = []
for at, look, lens in VIEWS:
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, "eye"); tiles.append(grab("eye"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (2, 0)]        # pictures store the bottom row first
sheet = np.concatenate([rows[0], np.ones((6, rows[0].shape[1], 4), np.float32), rows[1]], 0)
im = bpy.data.images.new("al_curtainsheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "curtains.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
os.remove(OUT + "eye.png")
