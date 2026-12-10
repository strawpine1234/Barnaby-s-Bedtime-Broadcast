"""Views of the guard's desk -> preview/alley_desk{TAG}.png. Run after alley_blockout.py or alley_export.py in the same
namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
def view(at, look, lens, name):
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, name)
VIEWS = [((590, 486, 1.55), (590, 440, 0.7), 20),          # from the chair
         ((548, 520, 1.5), (570, 462, 0.9), 30),           # the computer, from the front left
         ((560, 500, 1.2), (590, 462, 0.8), 28),           # the whole desk from the front
         ((590, 490, 2.4), (590, 462, 0.7), 28),           # looking down on the top
         ((520, 470, 1.4), (580, 462, 0.85), 24),          # from the window side
         ((625, 480, 1.0), (606, 462, 0.8), 30)]           # the telephone and the mug
tiles = []
for i, (at, look, lens) in enumerate(VIEWS):
    view(at, look, lens, f"d{i}"); tiles.append(grab(f"d{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (4, 2, 0)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([x for r in rows for x in (r, gap)][:-1], 0)
im = bpy.data.images.new("al_desksheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "desk" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(len(VIEWS)): os.remove(OUT + f"d{i}.png")
