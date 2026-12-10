"""Views of the kitchen -> preview/alley_kitchen{TAG}.png. Run after alley_blockout.py or alley_export.py in the same
namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
def view(at, look, lens, name):
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, name)
VIEWS = [((478, 405, 2.9), (476, 322, 0.3), 17),          # camera 6
         ((422, 407, 1.6), (435, 300, 0.8), 18),          # in from the staff door
         ((340, 345, 1.6), (500, 330, 0.8), 18),          # from the serving window
         ((465, 282, 2.7), (440, 370, 0.4), 17),          # from the north east corner
         ((470, 395, 1.7), (525, 300, 0.9), 22),          # the cooking side
         ((450, 330, 1.6), (345, 395, 0.9), 20)]          # the south west corner
tiles = []
for i, (at, look, lens) in enumerate(VIEWS):
    view(at, look, lens, f"k{i}"); tiles.append(grab(f"k{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (4, 2, 0)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([x for r in rows for x in (r, gap)][:-1], 0)
im = bpy.data.images.new("al_kitchensheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "kitchen" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(len(VIEWS)): os.remove(OUT + f"k{i}.png")
