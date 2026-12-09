"""Views of the racks and tables -> preview/alley_lounge[_suffix].png. Run after alley_blockout.py or alley_export.py in the
same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT). Set SUFFIX first to keep an earlier sheet."""
import bpy, numpy as np
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
VIEWS = [((915, 80, 2.7), (815, 215, 0.3), 20),      # down the room from the back corner
         ((778, 128, 1.55), (835, 80, 0.7), 24),       # a table up close
         ((780, 440, 2.6), (880, 300, 0.4), 20),       # from the other end
         ((850, 262, 1.5), (895, 320, 0.45), 24)]      # the ball racks
tiles = []
for at, look, lens in VIEWS:
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, "eye"); tiles.append(grab("eye"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (2, 0)]        # pictures store the bottom row first
sheet = np.concatenate([rows[0], np.ones((6, rows[0].shape[1], 4), np.float32), rows[1]], 0)
im = bpy.data.images.new("al_loungesheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "lounge" + globals().get("SUFFIX", "") + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
os_path = OUT + "eye.png"
__import__("os").remove(os_path)
