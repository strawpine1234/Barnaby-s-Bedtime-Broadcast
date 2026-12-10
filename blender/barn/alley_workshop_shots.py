"""Views of the maintenance room -> preview/alley_workshop{TAG}.png. Run after alley_blockout.py or alley_export.py in the
same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
def view(at, look, lens, name):
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, name)
VIEWS = [((343, 165, 2.9), (435, 262, 0.4), 17),          # camera 12
         ((437, 273, 1.6), (385, 175, 0.9), 18),          # in from the kitchen, toward the bench
         ((534, 226, 1.6), (400, 220, 0.8), 18),          # in from the break room
         ((425, 220, 1.7), (505, 275, 0.8), 18),          # the south east shelves
         ((420, 225, 1.6), (338, 235, 0.9), 20),          # the west rack
         ((410, 235, 1.7), (385, 160, 1.1), 22)]          # the bench
tiles = []
for i, (at, look, lens) in enumerate(VIEWS):
    view(at, look, lens, f"w{i}"); tiles.append(grab(f"w{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (4, 2, 0)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([x for r in rows for x in (r, gap)][:-1], 0)
im = bpy.data.images.new("al_worksheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "workshop" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(len(VIEWS)): os.remove(OUT + f"w{i}.png")
