"""The kitchen stock laid out on a plank away from the building, in two close views -> preview/alley_props{TAG}.png.
Run in the namespace left by alley_blockout.py (uses Gear, the colours, sc, CAM_OBJ, shoot, grab, OUT)."""
import bpy, numpy as np, os
from mathutils import Vector
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_kitchen_props.py").read())
TAG = globals().get("TAG", "")
for o in [o for o in sc.objects if o.name.startswith("al_props")]: bpy.data.objects.remove(o, do_unlink=True)
u = Gear()
X, Y = -20.0, -30.0
u.box((X - 0.1, Y - 0.5, -0.02), (X + 3.3, Y + 0.7, 0.0), WOOD if "WOOD" in globals() else CARD)
tin(u, X + 0.1, Y, 0, 0.07, 0.19, LBL_G); tin(u, X + 0.3, Y, 0, 0.07, 0.19, KRED, KYEL); tin(u, X + 0.5, Y, 0, 0.055, 0.2, KYEL, KRED)
tin(u, X + 0.68, Y, 0, 0.055, 0.17, LBL_B)
canister(u, X + 0.95, Y, 0, 0.11, 0.26, CREAM, LID_GOLD); canister(u, X + 1.22, Y, 0, 0.1, 0.22, KRED, TIN)
jar(u, X + 1.5, Y, 0, 0.07, 0.2, PICKLE, LID_GOLD); jar(u, X + 1.72, Y, 0, 0.07, 0.2, JAM, KRED_D); jar(u, X + 1.94, Y, 0, 0.065, 0.17, HONEY, LID_GOLD)
squeeze(u, X + 2.18, Y, 0, 0.04, 0.2, KRED); squeeze(u, X + 2.3, Y, 0, 0.04, 0.2, KYEL); cruet(u, X + 2.45, Y, 0, 0.045, 0.3, OILG)
shaker(u, X + 2.6, Y, 0, 0.032, 0.11); shaker(u, X + 2.7, Y, 0, 0.032, 0.11, INKB)
mug(u, X + 2.85, Y, 0, 0.042, 0.09, CHINA, 20); mug(u, X + 3.0, Y, 0, 0.042, 0.09, MUGBLUE, 160)
sack(u, X + 0.35, Y - 0.35, 0, 0.28, 0.17, 0.5, SACK, LBL_B, WHITE); sack(u, X + 0.95, Y - 0.35, 0, 0.26, 0.16, 0.46, SACK, KRED, CREAM)
carton(u, X + 1.4, Y - 0.5, 0, 0.4, 0.3, 0.26, KRED); carton(u, X + 1.95, Y - 0.5, 0, 0.36, 0.28, 0.24, LBL_G, flaps=(50, 70))
carton(u, X + 2.45, Y - 0.5, 0, 0.3, 0.22, 0.2, KYEL, flaps=(25, 0), seal=False)
cups(u, X + 2.95, Y - 0.3, 0, 0.05, 8, WHITE, KRED); napkins(u, X + 2.8, Y - 0.6, 0, 0.16, 0.14, 24, KRED)
u.finish("props_line")
cd = bpy.data.cameras.new("al_eye"); cd.clip_start = 0.05
eye = bpy.data.objects.new("al_eye", cd); sc.collection.objects.link(eye); CAM_OBJ["eye"] = eye
tiles = []
for i, (at, look, lens) in enumerate([((X + 0.9, Y + 1.5, 0.45), (X + 0.9, Y, 0.15), 40), ((X + 2.4, Y + 1.6, 0.4), (X + 2.4, Y, 0.12), 40),
                                      ((X + 0.9, Y + 1.1, 0.5), (X + 0.9, Y - 0.35, 0.25), 40), ((X + 2.3, Y + 1.1, 0.5), (X + 2.3, Y - 0.4, 0.2), 40)]):
    eye.location = Vector(at); eye.rotation_euler = (Vector(look) - eye.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    shoot("eye", 800, 450, f"p{i}"); tiles.append(grab(f"p{i}"))
bpy.data.objects.remove(eye, do_unlink=True); del CAM_OBJ["eye"]
bar = np.ones((450, 6, 4), np.float32)
rows = [np.concatenate([tiles[i], bar, tiles[i + 1]], 1) for i in (0, 2)]
gap = np.ones((6, rows[0].shape[1], 4), np.float32)
sheet = np.concatenate([rows[0], gap, rows[1]], 0)
im = bpy.data.images.new("al_propsheet", sheet.shape[1], sheet.shape[0], alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = OUT + "props" + TAG + ".png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for i in range(4): os.remove(OUT + f"p{i}.png")
