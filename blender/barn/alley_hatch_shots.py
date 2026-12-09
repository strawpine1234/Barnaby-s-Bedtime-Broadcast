"""Views of Hank's tunnel hatches -> preview/alley_hatches{TAG}.png: IN close up, camera 13, OUT from the side and from
your chair. Run after alley_blockout.py or alley_export.py in the same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
def view(at, look, lens, name):
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, name)
view((727, 448, 1.45), (690, 433, 0.45), 28, "h0")            # the IN hatch from the walkway
shoot(13, 960, 540, "h1")                                     # the camera that watches it
desk = [o for o in list(sc.collection.all_objects) if o.name.startswith(("al_ball_return", "al_desk"))]
for o in desk: o.hide_render = True
view((643, 459, 0.85), (643, 512, 0.5), 30, "h2")             # the OUT hatch from the side, as drawn (desk out of the way)
for o in desk: o.hide_render = False
shoot("post_right", 960, 540, "h3")                           # and from your chair
tiles = [grab(f"h{i}") for i in range(4)]
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (2, 0)]        # pictures store the bottom row first
sheet = np.concatenate([rows[0], np.ones((6, rows[0].shape[1], 4), np.float32), rows[1]], 0)
im = bpy.data.images.new("al_hatchsheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "hatches" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(4): os.remove(OUT + f"h{i}.png")
