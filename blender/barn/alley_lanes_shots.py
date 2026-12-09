"""Views of the bowling lanes -> preview/alley_lanes[_suffix].png. Run after alley_blockout.py or alley_export.py in the
same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT). Set SUFFIX first to keep an earlier sheet."""
import bpy, numpy as np
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
VIEWS = [((992, 250, 1.55), (1240, 270, 0.4), 24),     # a bowler's view from the approach
         ((1190, 236, 1.35), (1262, 262, 0.25), 24),    # up close to the pins
         ((1322, 128, 1.9), (1275, 205, 0.4), 20),     # round the back, at the machines
         ((1055, 330, 2.8), (1275, 215, 0.2), 20)]      # from above
tiles = []
for at, look, lens in VIEWS:
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, "eye"); tiles.append(grab("eye"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (2, 0)]        # pictures store the bottom row first
sheet = np.concatenate([rows[0], np.ones((6, rows[0].shape[1], 4), np.float32), rows[1]], 0)
im = bpy.data.images.new("al_lanesheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "lanes" + globals().get("SUFFIX", "") + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
os_path = OUT + "eye.png"
__import__("os").remove(os_path)
