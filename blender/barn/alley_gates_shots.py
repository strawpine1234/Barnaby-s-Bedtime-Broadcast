"""Views of the drop door, its pull bar and the window shutter, raised and shut -> preview/alley_gates{TAG}.png. Run after
alley_blockout.py or alley_export.py in the same namespace (uses sc, P, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
TAG = globals().get("TAG", "")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
door, shutter = bpy.data.objects["al_drop_door"], bpy.data.objects["al_shutter"]
def view(at, look, lens, name, shut):
    door.location.z = -2.15 if shut else 0.0; shutter.location.z = -1.5 if shut else 0.0
    bpy.context.view_layer.update()
    eye.location = P(*at); eye.rotation_euler = (P(*look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 960, 540, name)
VIEWS = [((584, 474, 1.5), (584, 412, 1.6), 20, False), ((584, 474, 1.5), (584, 412, 1.3), 20, True),          # door from the guard post
         ((584, 446, 0.8), (584, 412, 0.15), 24, True), ((584, 380, 1.5), (584, 412, 1.3), 22, True),            # the pull bar; the door from the hallway
         ((560, 468, 1.5), (496, 466, 1.8), 20, False), ((560, 468, 1.5), (496, 466, 1.5), 20, True),           # shutter from the guard post
         ((470, 466, 1.6), (496, 466, 1.6), 22, False), ((470, 466, 1.6), (496, 466, 1.5), 22, True)]           # and from outside, through the glass
tiles = []
for i, (at, look, lens, shut) in enumerate(VIEWS):
    view(at, look, lens, f"g{i}", shut); tiles.append(grab(f"g{i}"))
door.location.z = 0.0; shutter.location.z = 0.0
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((540, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (6, 4, 2, 0)]        # pictures store the bottom row first
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([x for r in rows for x in (r, gap)][:-1], 0)
im = bpy.data.images.new("al_gatesheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "gates" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(len(VIEWS)): os.remove(OUT + f"g{i}.png")
