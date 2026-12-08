"""All four Tape 1 animatronics side by side on one floor, to compare size and style.
Loads each from its saved .blend into scene LINEUP (the character files are not changed)."""
import bpy, math
from mathutils import Vector, Matrix

B = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/"
OUT = "C:/Users/antho/Desktop/FNAF Fangame/blender/preview/"
old = bpy.data.scenes.get("LINEUP")
if old:
    for o in list(old.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = old or bpy.data.scenes.new("LINEUP")
bpy.context.window.scene = sc

# name, file, scene, turn (degrees about Z)
CAST = [("Ricky", "ricky.blend", "RICKY", 0), ("Sally", "sally.blend", "SALLY", 0),
        ("Barnaby", "barnaby.blend", "BARNABY", 0), ("Hank", "hank.blend", "HANK", -48)]
groups = []
for name, fn, scn, turn in CAST:
    with bpy.data.libraries.load(B + fn, link=False) as (src, dst):
        assert scn in src.scenes, (fn, list(src.scenes))
        dst.scenes = [scn]
    got = dst.scenes[0]
    prefix = name.lower() + "_"
    obs = [o for o in got.collection.all_objects if o.name.startswith(prefix) and o.type in ("MESH", "EMPTY")]
    for o in obs: sc.collection.objects.link(o)
    bpy.data.scenes.remove(got)
    holder = bpy.data.objects.new("lu_" + name, None); sc.collection.objects.link(holder)
    bpy.context.view_layer.update()
    for o in obs:
        if o.parent is None or o.parent not in obs:
            mw = o.matrix_world.copy(); o.parent = holder; o.matrix_world = mw
    holder.rotation_euler.z = math.radians(turn)
    bpy.context.view_layer.update()
    groups.append((name, holder, [o for o in obs if o.type == "MESH"]))

def bounds(meshes):
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]

GAP = 0.16
boxes = [bounds(m) for _, _, m in groups]
total = sum(hi[0] - lo[0] for lo, hi in boxes) + GAP * (len(groups) - 1)
x = -total / 2
info = {}
ink = bpy.data.materials.new("lu_ink"); ink.use_nodes = True
nt = ink.node_tree; em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.8, 0.75, 0.65, 1)
nt.links.new(em.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
for (name, holder, meshes), (lo, hi) in zip(groups, boxes):
    w = hi[0] - lo[0]
    holder.location = (x - lo[0], -(lo[1] + hi[1]) / 2, -lo[2])
    cx = x + w / 2; x += w + GAP
    h = hi[2] - lo[2]; info[name] = round(h, 2)
    cu = bpy.data.curves.new("lu_t" + name, "FONT"); cu.body = f"{name}\n{h:.2f} m"; cu.size = 0.085; cu.align_x = "CENTER"
    t = bpy.data.objects.new("lu_t" + name, cu); sc.collection.objects.link(t)
    t.location = (cx, 0.0, h + 0.15); t.rotation_euler = (math.radians(90), 0, 0); cu.materials.append(ink)
bpy.context.view_layer.update()

fm = bpy.data.materials.new("lu_floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.045, 0.032, 0.025, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "lu_floorplane"; fl.data.materials.append(fm)
for nm, loc, en in (("key", (-2.6, -3.4, 3.4), 950), ("fill", (3.4, -2.8, 1.9), 330), ("rim", (0.6, 3.0, 2.8), 560)):
    li = bpy.data.lights.new("lu_" + nm, "AREA"); li.energy = en; li.size = 3.0
    lo_ = bpy.data.objects.new("lu_" + nm, li); sc.collection.objects.link(lo_); lo_.location = loc
    lo_.rotation_euler = (Vector((0, 0, 0.7)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.world = bpy.data.worlds.get("lu_world") or bpy.data.worlds.new("lu_world"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1800, 1000
try: sc.eevee.taa_render_samples = 32
except Exception: pass
cam = bpy.data.objects.new("lu_cam", bpy.data.cameras.new("lu_cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
width = total + 0.4
dist = width / (36.0 / cam.data.lens)
for view, yaw, pitch in (("front", 0, 5), ("angle", -22, 10)):
    a, p = math.radians(yaw), math.radians(pitch)
    aim = Vector((0, 0, 0.76))
    cam.location = aim + Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * dist
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUT + "lineup_" + view + ".png"
    bpy.ops.render.render(write_still=True)
result = {"heights": info, "total_width": round(total, 2)}
