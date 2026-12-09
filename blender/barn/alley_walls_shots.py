"""Four eye-level pictures of the walls (blender/preview/alley_walls.png). Run after alley_export.py or
alley_blockout.py, in the same namespace."""
import numpy as np
views = (((455, 535), (250, 330)), ((560, 112), (900, 175)), ((505, 398), (385, 300)), ((590, 398), (575, 262)))
tiles = []
for k, (here, there) in enumerate(views):
    cd = bpy.data.cameras.new("al_eye"); cd.lens = 18; cd.clip_start = 0.05
    c = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(c); c.location = P(*here, 1.55)
    c.rotation_euler = (P(*there, 1.3) - c.location).to_track_quat("-Z", "Y").to_euler(); CAM_OBJ["eye"] = c
    shoot("eye", 960, 540, "eye"); tiles.append(grab("eye"))
    bpy.data.objects.remove(c, do_unlink=True)
bar = np.ones((540, 8, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (0, 2)]
grid = np.concatenate([rows[1], np.ones((8, rows[0].shape[1], 4), np.float32), rows[0]], 0)
im = bpy.data.images.new("al_walls", grid.shape[1], grid.shape[0], alpha=True); im.pixels.foreach_set(grid.ravel())
im.filepath_raw = OUT + "walls.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
os.remove(OUT + "eye.png")
sc.camera = CAM_OBJ["top"]
