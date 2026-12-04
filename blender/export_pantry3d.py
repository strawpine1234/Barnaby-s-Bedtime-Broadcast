"""Walkable 3D rooms, Wallace and a crate for the Stock the Pantry minigame.

Each room on the route is built as for the after-hours views, closed with a front
wall, given real doorways, joined into one mesh, unwrapped and baked to a colour
texture, then written to assets/pantry3d as a .glb with a .json beside it:
  size      [w, d, h] in metres; the room runs x -w/2..w/2, y 0..d, z 0..h (Blender axes)
  boxes     collision boxes [[cx, cy, cz], [sx, sy, sz]]
  doors     {"to", "at": [x, y], "normal": [nx, ny], "locked", "label"}
  spots     free floor points where Wallace can stand
  items     the after-hours item spots; memo: the memo spot, if the room has one
Wallace is written in three poses, each one mesh with its own baked texture.

Run in Blender over MCP. Progress goes to blender/preview/pantry3d.log.
"""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import json
import math
import os
import time

import bmesh
import bpy
from mathutils import Matrix, Vector

import bbb_lib
import bbb_cast
import bbb_mess
import bbb_pose
import bbb_rooms
import bbb_roam
for module in (bbb_lib, bbb_cast, bbb_mess, bbb_pose, bbb_rooms, bbb_roam):
    importlib.reload(module)
from bbb_lib import box, mat
from bbb_rooms import wood

OUT = r"C:\Users\antho\Desktop\FNAF Fangame\assets\pantry3d"
LOG = ROOT + r"\preview\pantry3d.log"
BAKED = ROOT + r"\preview\pantry3d" # The baked textures; the .glb files carry their own copies.
ONLY = globals().get("ONLY")  # Set to a list of names to export only those.

# Doorways in each room's own metres: where on the wall, the way into the room,
# the room beyond, and whether it opens. "wall" makes a new frame; "keep" reuses
# one the room already has.
DOORS = {
    "2": [dict(to="4A", at=(0.0, 0.0), normal=(0, 1), make=True)],
    "4A": [dict(to="2", at=(-1.45, 2.6), normal=(1, 0)),
           dict(to="3", at=(-1.45, 7.6), normal=(1, 0), locked=True),
           dict(to="1B", at=(0.0, 10.0), normal=(0, -1)),
           dict(to="B", at=(0.0, 0.0), normal=(0, 1), make=True, locked=True)],
    "1B": [dict(to="4A", at=(-3.0, 0.0), normal=(0, 1), make=True),
           dict(to="6", at=(3.1, 9.0), normal=(0, -1)),
           dict(to="1A", at=(0.7, 9.0), normal=(0, -1), locked=True)],
    "6": [dict(to="1B", at=(0.0, 0.0), normal=(0, 1), make=True),
          dict(to="P", at=(2.75, 6.2), normal=(0, -1))],
    "P": [dict(to="6", at=(0.0, 0.0), normal=(0, 1), make=True)],
}
ROOM_TEX = 4096
WALLACE_TEX = 2048
POSES = {"rest": None, "reach": "1B", "arms": "7A"}


def in_scene(scene):
    """Work in a scene, with or without a window (Blender may run in the background)."""
    if bpy.context.window:
        bpy.context.window.scene = scene
    return bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0])


def scene_named(name):
    return bpy.data.scenes.get(name) or bpy.data.scenes.new(name)


def log(text):
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {text}\n")


def front_door(x, y, w=1.05, z=2.15):
    """A doorway in the front wall, opening into black, seen from inside the room."""
    void = mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0)
    box((x, y + 0.11, z / 2), (w, 0.03, z), void, name="opening", bevel=0)
    for s in (-1, 1):
        box((x + s * (w / 2 + 0.05), y + 0.14, z / 2), (0.1, 0.12, z + 0.1), wood(), name="jamb")
    box((x, y + 0.14, z + 0.05), (w + 0.2, 0.12, 0.1), wood(), name="lintel")


def build_room(name):
    scene = bbb_roam.build(name)
    for ob in list(scene.objects):
        if ob.type in ("CAMERA", "LIGHT") or ob.instance_type == "COLLECTION" or ob.hide_render:
            bpy.data.objects.remove(ob, do_unlink=True)
    # Other scenes in the file have their own "floor", so names may carry a number.
    floor = next(ob for ob in scene.objects if ob.name.startswith("floor"))
    back = next(ob for ob in scene.objects if ob.name.startswith("back"))
    w, d = floor.dimensions.x, floor.dimensions.y
    h = back.dimensions.z
    wall = back.active_material
    box((0, -0.05, h / 2), (w + 0.2, 0.1, h), wall, name="front", bevel=0)
    for door in DOORS[name]:
        if door.get("make"):
            front_door(door["at"][0], door["at"][1])
    return scene, (w, d, h)


def solid(ob):
    """World-space box of a mesh, or None for what the player walks through or over."""
    if ob.type != "MESH" or ob.name.startswith(("sheet", "rubble", "ceiling", "opening", "skirting")):
        return None
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    size = hi - lo
    if ob.name.startswith("floor"):
        return lo, hi
    if lo.z > 1.6 or size.z < 0.12 or max(size) < 0.3:
        return None
    top = ob
    while top.parent:
        top = top.parent
    if top.name.startswith("mess") and max(size) < 0.5:
        return None
    return lo, hi


def free_spots(w, d):
    obstacles = bbb_mess._obstacles()
    out = []
    y = 0.6
    while y < d - 0.4:
        x = -w / 2 + 0.45
        while x < w / 2 - 0.4:
            if bbb_mess._free(x, y, 0.38, obstacles, []):
                out.append([round(x, 2), round(y, 2)])
            x += 0.5
        y += 0.5
    return out


def realise(scene):
    """Every visible thing as a plain, unparented mesh with modifiers applied."""
    depsgraph = scene.view_layers[0].depsgraph
    depsgraph.update()
    plain = bbb_lib.mat("export_grey", (0.2, 0.2, 0.2))
    meshes = []
    for ob in list(scene.objects):
        if ob.type in ("MESH", "CURVE", "FONT", "SURFACE") and not ob.hide_render:
            data = bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))
            twin = bpy.data.objects.new(ob.name, data)
            twin.matrix_world = ob.matrix_world.copy()
            if not data.materials:
                data.materials.append(plain)
            meshes.append(twin)
    for ob in list(scene.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for twin in meshes:
        scene.collection.objects.link(twin)
    return meshes


def join(scene, meshes, name):
    for ob in meshes:
        ob.data.transform(ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in meshes:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


def unwrap(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, area_weight=1.0)
    bpy.ops.object.mode_set(mode="OBJECT")


def _albedo_source(m):
    """The Principled BSDF whose base colour is the surface's colour, if any."""
    out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out and out.inputs["Surface"].links:
        first = out.inputs["Surface"].links[0].from_node
        if first.type == "BSDF_PRINCIPLED":
            return first
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _plain_jpeg(path):
    """Drop the comment, EXIF and colour-profile blocks Blender writes: Godot will not read them."""
    b = open(path, "rb").read()
    out, i = bytearray(b[:2]), 2
    while True:
        marker, length = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
        if marker == 0xDA:
            out += b[i:]
            break
        if marker not in (0xE1, 0xE2, 0xFE):
            out += b[i:i + 2 + length]
        i += 2 + length
    open(path, "wb").write(out)


def bake(ob, size, png):
    """Bake the surface colour (not lighting) into one texture, on copies of the materials."""
    image = bpy.data.images.new(os.path.basename(png), size, size, alpha=False)
    copies = []
    for slot in ob.material_slots:
        m = slot.material.copy()
        copies.append(m)
        slot.material = m
        m.use_nodes = True
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        emit = nt.nodes.new("ShaderNodeEmission")
        source = _albedo_source(m)
        if source is None:
            emit.inputs["Color"].default_value = (0.1, 0.1, 0.1, 1)
        elif source.inputs["Base Color"].links:
            nt.links.new(source.inputs["Base Color"].links[0].from_socket, emit.inputs["Color"])
        else:
            emit.inputs["Color"].default_value = source.inputs["Base Color"].default_value
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
        target = nt.nodes.new("ShaderNodeTexImage")
        target.image = image
        nt.nodes.active = target
    scene = bpy.context.scene
    bbb_lib.cycles_scene(scene, 4)
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 6
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type="EMIT", use_clear=True)
    image.filepath_raw = png
    image.file_format = "PNG"
    image.save()
    # Godot drops textures embedded in a .glb, so the game loads this copy instead.
    jpg = os.path.join(OUT, os.path.basename(png).replace(".png", ".jpg"))
    image.save(filepath=jpg, quality=90)
    _plain_jpeg(jpg)
    # The exported mesh wears only the baked texture.
    baked = bpy.data.materials.new(os.path.basename(png).replace(".png", ""))
    baked.use_nodes = True
    bsdf = next(n for n in baked.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = baked.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    baked.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    ob.data.materials.clear()
    ob.data.materials.append(baked)
    for poly in ob.data.polygons:
        poly.material_index = 0
    LEFTOVER.extend(copies) # Removed at the very end: the scene still refers to them until then.


def export(ob, glb):
    """Queued: glTF export from another scene crashes Blender in the background, so all
    exports happen at the end, from the file's own scene."""
    EXPORTS.append((ob, glb))


def export_now(ob, glb):
    """Only this object is visible while it is written: the exporter's own selection
    filter lets other objects through when Blender runs in the background."""
    BASE.collection.objects.link(ob)
    layer = BASE.view_layers[0]
    hidden = []
    for other in layer.objects:
        if other != ob and not other.hide_get(view_layer=layer):
            other.hide_set(True, view_layer=layer)
            hidden.append(other)
    ob.hide_set(False, view_layer=layer)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_visible=True, use_active_scene=True,
                              export_apply=True, export_image_format="NONE", export_jpeg_quality=90, export_yup=True)
    for other in hidden:
        other.hide_set(False, view_layer=layer)
    BASE.collection.objects.unlink(ob)


def room(name):
    with in_scene(scene_named("ROOM_" + name)):
        _room(name)


def _room(name):
    t = time.time()
    scene, (w, d, h) = build_room(name)
    boxes = []
    for ob in scene.objects:
        got = solid(ob)
        if got:
            lo, hi = got
            boxes.append([[round(v, 3) for v in (lo + hi) / 2], [round(v, 3) for v in hi - lo]])
    data = {"size": [round(w, 3), round(d, 3), round(h, 3)], "boxes": boxes, "spots": free_spots(w, d),
            "doors": [{"to": door["to"], "at": list(door["at"]), "normal": list(door["normal"]),
                       "locked": door.get("locked", False), "label": bbb_roam_name(door["to"])} for door in DOORS[name]],
            "items": [list(p) for p in bbb_roam.ITEMS.get(name, [])]}
    if name in bbb_roam.MEMO:
        data["memo"] = list(bbb_roam.MEMO[name])
    meshes = realise(scene)
    ob = join(scene, meshes, "room_" + name)
    faces = len(ob.data.polygons)
    unwrap(ob)
    bake(ob, ROOM_TEX, os.path.join(BAKED, f"room_{name}.png"))
    export(ob, os.path.join(OUT, f"room_{name}.glb"))
    with open(os.path.join(OUT, f"room_{name}.json"), "w") as f:
        json.dump(data, f)
    log(f"room {name}: {faces} faces, {len(boxes)} boxes, {len(data['spots'])} spots, {round(time.time() - t)} s")


NAMES = {"1A": "Bedroom Stage", "1B": "Studio Floor", "2": "Prop Store", "3": "Playroom Set", "4A": "West Hall",
         "6": "Supper Set", "P": "Pantry", "B": "Control Booth"}


def bbb_roam_name(key):
    return NAMES.get(key, key)


def wallace(pose_name, place):
    t = time.time()
    cast = bpy.data.scenes["BBB"]
    root = cast.objects["wallace"]
    bbb_pose.strike(place or "rest", "wallace")
    depsgraph = cast.view_layers[0].depsgraph
    depsgraph.update()
    with in_scene(scene_named("EXPORT_wallace_" + pose_name)):
        _wallace(pose_name, root, depsgraph, t)


def _wallace(pose_name, root, depsgraph, t):
    scene = bbb_lib.fresh_scene("EXPORT_wallace_" + pose_name)
    home = root.matrix_world.inverted()
    parts = []
    for ob in [root, *root.children_recursive]:
        if ob.type != "MESH" or ob.hide_render or ob.name.endswith("_fur") or "_fur" in ob.name:
            continue
        data = bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))
        twin = bpy.data.objects.new(ob.name, data)
        twin.matrix_world = home @ ob.matrix_world
        scene.collection.objects.link(twin)
        parts.append(twin)
    ob = join(scene, parts, "wallace_" + pose_name)
    faces = len(ob.data.polygons)
    if faces > 120000:
        dec = ob.modifiers.new("fewer", "DECIMATE")
        dec.ratio = 120000 / faces
        bpy.ops.object.modifier_apply(modifier=dec.name)
    unwrap(ob)
    bake(ob, WALLACE_TEX, os.path.join(BAKED, f"wallace_{pose_name}.png"))
    export(ob, os.path.join(OUT, f"wallace_{pose_name}.glb"))
    log(f"wallace {pose_name}: {faces} faces -> {len(ob.data.polygons)}, {round(time.time() - t)} s")


def crate_model():
    with in_scene(scene_named("EXPORT_crate")):
        _crate()


def _crate():
    scene = bbb_lib.fresh_scene("EXPORT_crate")
    bbb_rooms.crate(0, 0, 0, 0.42, 0.0)
    ob = join(scene, realise(scene), "crate")
    unwrap(ob)
    bake(ob, 1024, os.path.join(BAKED, "crate.png"))
    export(ob, os.path.join(OUT, "crate.glb"))
    log("crate done")


LEFTOVER = []
EXPORTS = []
BASE = bpy.context.scene
os.makedirs(OUT, exist_ok=True)
os.makedirs(BAKED, exist_ok=True)
open(LOG, "w").close()
with bbb_lib.cycles_gpu():
    for name in DOORS:
        if ONLY is None or name in ONLY:
            room(name)
    for pose_name, place in POSES.items():
        if ONLY is None or "wallace" in ONLY:
            wallace(pose_name, place)
    if ONLY is None or "crate" in ONLY:
        crate_model()
if bpy.context.window:
    bpy.context.window.scene = BASE
for ob, glb in EXPORTS:
    export_now(ob, glb)
    log("wrote " + os.path.basename(glb))
for m in LEFTOVER:
    if m.users == 0:
        bpy.data.materials.remove(m)
log("ALL DONE")
result = {"log": open(LOG).read()}
