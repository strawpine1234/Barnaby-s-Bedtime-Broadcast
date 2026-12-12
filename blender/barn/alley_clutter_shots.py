"""Close views of the kitchen's stocked shelves -> preview/alley_clutter{TAG}.png. Run after alley_blockout.py in the same
namespace (uses sc, CAM_OBJ, shoot, grab, OUT). Points are in Blender metres."""
import bpy, numpy as np, os
from mathutils import Vector
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
VIEWS = [((-7.5, -1.3, 1.15), (-7.5, -3.3, 0.95), 34),      # the dry goods rack
         ((-7.1, -0.5, 1.75), (-7.1, 0.9, 1.85), 28),       # the shelf over the sink
         ((-4.1, -0.77, 1.45), (-1.7, -0.77, 1.3), 34),     # the range's high shelf
         ((-7.5, -2.0, 1.1), (-7.5, -3.3, 0.35), 50)]       # the rack's low decks
VIEWS = globals().get("VIEWS_OVERRIDE", VIEWS)
tiles = []
for i, (at, look, lens) in enumerate(VIEWS):
    eye.location = Vector(at); eye.rotation_euler = (Vector(look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 800, 450, f"c{i}"); tiles.append(grab(f"c{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((450, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (0, 2)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([rows[0], gap, rows[1]], 0)
im = bpy.data.images.new("al_cluttersheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "clutter" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(len(VIEWS)): os.remove(OUT + f"c{i}.png")
