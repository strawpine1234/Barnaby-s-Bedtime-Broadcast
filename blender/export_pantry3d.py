"""Walkable 3D rooms, hunters and items for the after-hours jobs (scripts/objective_3d.gd).

Each room on the route is built as for the after-hours views, closed with a front
wall, given real doorways, joined into one mesh, unwrapped and baked to a colour
texture, then written to assets/pantry3d as a .glb with a .json beside it:
  size      [w, d, h] in metres; bounds [x0, x1, y0, y1], the floor inside the walls (Blender axes)
  boxes     collision boxes [[cx, cy, cz], [sx, sy, sz]]
  doors     {"to", "at": [x, y], "normal": [nx, ny], "locked", "label"}
  spots     free floor points [x, y, z] where a hunter can stand
  items     the after-hours item spots; forms: costume form spots; memo: the memo spot, if any
  hide      the hiding place, [centre, size], if any; fixtures: chart, fuse board, toy chest...
Each hunter is written jointed (body, head, arms, forearms), each part in its own baked texture;
the job items and the costume forms are small models of their own.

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
# Set ONLY (or the EXPORT_ONLY environment variable, comma separated) to export only those names.
ONLY = globals().get("ONLY") or ([s for s in os.environ.get("EXPORT_ONLY", "").split(",") if s] or None)

# Doorways in each room's own metres: where on the wall, the way into the room,
# the room beyond. "make" builds a new frame there; otherwise the room already has
# one. A door with no "to" never opens. Which doors are locked is up to each job.
FRONT = (0, 1)
DOORS = {
    "1A": [dict(to="1B", at=(0.0, 0.0), normal=FRONT, make=True)],
    "1B": [dict(to="4A", at=(-3.0, 0.0), normal=FRONT, make=True),
           dict(to="6", at=(3.1, 9.0), normal=(0, -1)),
           dict(to="1A", at=(0.7, 9.0), normal=(0, -1)),
           dict(to="7A", at=(3.0, 0.0), normal=FRONT, make=True),
           dict(to="5", at=(-4.5, 2.0), normal=(1, 0), make=True)],
    "2": [dict(to="4A", at=(0.0, 0.0), normal=FRONT, make=True)],
    "3": [dict(to="4A", at=(0.0, 0.0), normal=FRONT, make=True)],
    "4A": [dict(to="2", at=(-1.45, 2.6), normal=(1, 0)),
           dict(to="3", at=(-1.45, 7.6), normal=(1, 0)),
           dict(to="1B", at=(0.0, 10.0), normal=(0, -1)),
           dict(to="4B", at=(0.0, 0.0), normal=FRONT, make=True)],
    "4B": [dict(to="4A", at=(0.5, 0.0), normal=FRONT, make=True),
           dict(to="B", at=(1.6, 2.2), normal=(-1, 0), make=True)],
    "5": [dict(to="1B", at=(0.0, 0.0), normal=FRONT, make=True)],
    "6": [dict(to="1B", at=(0.0, 0.0), normal=FRONT, make=True),
          dict(to="P", at=(2.75, 6.2), normal=(0, -1))],
    "P": [dict(to="6", at=(0.0, 0.0), normal=FRONT, make=True)],
    "7A": [dict(to="7B", at=(0.0, 0.0), normal=FRONT, make=True),
           dict(to="1B", at=(0.0, 10.0), normal=(0, -1)),
           dict(to="G", at=(1.45, 7.6), normal=(-1, 0)),
           dict(to="", at=(1.45, 2.6), normal=(-1, 0))],
    "7B": [dict(to="7A", at=(-0.5, 0.0), normal=FRONT, make=True),
           dict(to="B", at=(-1.6, 2.2), normal=(1, 0), make=True)],
    "G": [dict(to="7A", at=(0.0, 0.0), normal=FRONT, make=True)],
    "B": [dict(to="4B", at=(-2.2, 1.0), normal=(1, 0)),
          dict(to="7B", at=(2.2, 1.0), normal=(-1, 0))],
}
# The booth is not a plain box: its walls are its own (bbb_rooms.booth).
BOOTH_BOUNDS = (-2.2, 2.2, -1.2, 3.4)
BOOTH_HEIGHT = 2.8
# Things the jobs use that are part of a room: [x, y, z] in the room's metres.
FIXTURES = {
    "6": {"chart": [0.55, 6.15, 1.55]},
    "G": {"board": [[0.52 + k * 0.23, 5.58, 1.6] for k in range(3)],
          "lights": [[x - 0.2 + j * 0.1, 4.97, 1.12] for x in (1.75, 2.45) for j in range(5)],
          "transmitter": [2.1, 4.99, 1.2]},
    "3": {"chest": [-2.0, 5.2, 0.75]},
    "B": {"desk": [0.0, 2.15, 0.8]},
}
ROOM_TEX = 4096
# The hunters, exported jointed so the game can move their heads and arms.
HUNTERS = ("wallace", "odette", "pippin", "barnaby")
ITEM_MODELS = ("form", "form_blood", "toy", "tape", "fuse_red", "fuse_blue", "fuse_yellow", "clapper", "page", "battery", "wrench")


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


def make_door(at, normal, w=1.05, z=2.15):
    """A doorway on a wall, opening into black, seen from inside the room."""
    void = mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0)
    nx, ny = normal
    tx, ty = ny, -nx  # Along the wall.

    def p(u, v, h):
        return (at[0] + tx * u + nx * v, at[1] + ty * u + ny * v, h)

    def s(a, b, c):
        return (abs(tx) * a + abs(nx) * b, abs(ty) * a + abs(ny) * b, c)

    box(p(0, 0.11, z / 2), s(w, 0.03, z), void, name="opening", bevel=0)
    for k in (-1, 1):
        box(p(k * (w / 2 + 0.05), 0.14, z / 2), s(0.1, 0.12, z + 0.1), wood(), name="jamb")
    box(p(0, 0.14, z + 0.05), s(w + 0.2, 0.12, 0.1), wood(), name="lintel")


def build_room(name):
    scene = bbb_roam.build(name)
    # Nothing left lying in a doorway.
    bbb_mess.clear_around([(d["at"][0] + d["normal"][0] * 0.8, d["at"][1] + d["normal"][1] * 0.8, 0.9) for d in DOORS[name]])
    for ob in list(scene.objects):
        if ob.type in ("CAMERA", "LIGHT") or ob.instance_type == "COLLECTION" or ob.hide_render:
            bpy.data.objects.remove(ob, do_unlink=True)
    if name == "B":
        x0, x1, y0, y1 = BOOTH_BOUNDS
        return scene, (x1 - x0, y1 - y0, BOOTH_HEIGHT), BOOTH_BOUNDS
    # Other scenes in the file have their own "floor", so names may carry a number.
    floor = next(ob for ob in scene.objects if ob.name.startswith("floor"))
    back = next(ob for ob in scene.objects if ob.name.startswith("back"))
    w, d = floor.dimensions.x, floor.dimensions.y
    h = back.dimensions.z
    wall = back.active_material
    box((0, -0.05, h / 2), (w + 0.2, 0.1, h), wall, name="front", bevel=0)
    for door in DOORS[name]:
        if door.get("make"):
            make_door(door["at"], door["normal"])
    return scene, (w, d, h), (-w / 2, w / 2, 0.0, d)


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


def floor_z(scene, x, y):
    """Height of the floor at a point: the stage on the Bedroom Stage, else 0."""
    depsgraph = scene.view_layers[0].depsgraph
    hit, loc, *_ = scene.ray_cast(depsgraph, Vector((x, y, 1.2)), Vector((0, 0, -1)))
    return round(loc.z, 3) if hit and 0.02 < loc.z < 0.5 else 0.0


def free_spots(scene, bounds):
    x0, x1, y0, y1 = bounds
    obstacles = bbb_mess._obstacles()
    out = []
    y = y0 + 0.6
    while y < y1 - 0.4:
        x = x0 + 0.45
        while x < x1 - 0.4:
            if bbb_mess._free(x, y, 0.38, obstacles, []):
                out.append([round(x, 2), round(y, 2), floor_z(scene, x, y)])
            x += 0.5
        y += 0.5
    return out


def keep_object_coords(ob):
    """Store each vertex's own object-space position, so materials that are patterned by
    object coordinates (the Understudy's blood) still bake right once the parts are joined."""
    co = [0.0] * (len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", co)
    attr = ob.data.attributes.new("objco", "FLOAT_VECTOR", "POINT")
    attr.data.foreach_set("vector", co)


def use_kept_coords(nt):
    """In a material copy about to be baked: read the stored positions instead."""
    for node in list(nt.nodes):
        if node.type == "TEX_COORD" and node.outputs["Object"].links:
            kept = nt.nodes.new("ShaderNodeAttribute")
            kept.attribute_name = "objco"
            for link in list(node.outputs["Object"].links):
                nt.links.new(kept.outputs["Vector"], link.to_socket)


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
            keep_object_coords(twin)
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
        use_kept_coords(nt)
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
    image.file_format = "JPEG"
    image.save(filepath=jpg, quality=90)
    if open(jpg, "rb").read(2) != bytes((0xFF, 0xD8)):
        raise RuntimeError("not a JPEG: " + jpg)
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
    """Only this object and what hangs from it are visible while it is written: the
    exporter's own selection filter lets other objects through when Blender runs in the background."""
    obs = [ob, *ob.children_recursive]
    linked = [o for o in obs if o.name not in BASE.collection.objects] # The booth is built in the file's own scene.
    for o in linked:
        BASE.collection.objects.link(o)
    layer = BASE.view_layers[0]
    hidden = []
    for other in layer.objects:
        if other not in obs and not other.hide_get(view_layer=layer):
            other.hide_set(True, view_layer=layer)
            hidden.append(other)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.hide_set(False, view_layer=layer)
        o.select_set(True)
    layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_visible=True, use_active_scene=True,
                              export_apply=True, export_image_format="NONE", export_jpeg_quality=90, export_yup=True)
    for other in hidden:
        other.hide_set(False, view_layer=layer)
    for o in linked:
        BASE.collection.objects.unlink(o)


def room(name):
    # The booth builds its own scene, BOOTH; working from another scene while it does crashes Blender.
    with in_scene(scene_named("BOOTH" if name == "B" else "ROOM_" + name)):
        _room(name)


def _room(name):
    t = time.time()
    scene, (w, d, h), bounds = build_room(name)
    boxes = []
    for ob in scene.objects:
        got = solid(ob)
        if got:
            lo, hi = got
            if name == "B" and not (bounds[0] - 0.2 < (lo.x + hi.x) / 2 < bounds[1] + 0.2):
                continue # The corner rooms seen through the booth doors are only scenery.
            boxes.append([[round(v, 3) for v in (lo + hi) / 2], [round(v, 3) for v in hi - lo]])
    data = {"size": [round(w, 3), round(d, 3), round(h, 3)], "bounds": [round(v, 3) for v in bounds], "boxes": boxes,
            "spots": free_spots(scene, bounds),
            "doors": [{"to": door["to"], "at": list(door["at"]), "normal": list(door["normal"]),
                       "locked": door["to"] == "", "label": bbb_roam_name(door["to"]) if door["to"] else "Staff door"}
                      for door in DOORS[name]],
            "items": [list(p) for p in bbb_roam.ITEMS.get(name, [])],
            "forms": [list(p) for p in bbb_roam.FORMS.get(name, [])],
            "fixtures": FIXTURES.get(name, {})}
    if name in bbb_roam.MEMO:
        data["memo"] = list(bbb_roam.MEMO[name])
    if name in bbb_roam.HIDES:
        data["hide"] = [list(v) for v in bbb_roam.HIDES[name]]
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
         "4B": "West Corner", "5": "Wardrobe", "6": "Supper Set", "7A": "East Hall", "7B": "East Corner", "P": "Pantry",
         "G": "Generator Room", "B": "Control Booth"}


def bbb_roam_name(key):
    return NAMES.get(key, key)


JOINTS = ("head", "arm_l", "fore_l", "arm_r", "fore_r") # Forearms hang from their arms.
PART_TEX = {"body": 2048, "head": 1024}


def rigged(name):
    """A hunter as jointed parts, arms hanging, for the game to move: {name}_rig.glb holds
    empties {name}_j_<joint> at each pivot, with a mesh {name}_<part> under each, each part
    in its own baked texture {name}_<part>.jpg."""
    t = time.time()
    cast = bpy.data.scenes["BBB"]
    root = cast.objects[name]
    bbb_pose.strike("rest", name)
    with in_scene(cast):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        depsgraph.update()
    with in_scene(scene_named(f"EXPORT_{name}_rig")):
        _rigged(name, cast, root, depsgraph, t)


def _part_of(ob, name):
    p = ob
    while p is not None:
        for joint in JOINTS:
            if p.name == f"{name}_{joint}":
                return joint
        p = p.parent
    return "body"


def _rigged(name, cast, root, depsgraph, t):
    scene = bbb_lib.fresh_scene(f"EXPORT_{name}_rig")
    home = root.matrix_world.inverted()
    pivots = {"body": Vector()}
    for joint in JOINTS:
        pivots[joint] = (home @ cast.objects[f"{name}_{joint}"].matrix_world).translation.copy()
    groups = {}
    for ob in [root, *root.children_recursive]:
        # Strands and feathers are millions of faces; the baked shell under them carries their colour.
        if ob.type != "MESH" or ob.hide_render or "_fur" in ob.name or "_feathers" in ob.name:
            continue
        data = bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))
        twin = bpy.data.objects.new(ob.name, data)
        twin.matrix_world = home @ ob.matrix_world
        scene.collection.objects.link(twin)
        keep_object_coords(twin)
        groups.setdefault(_part_of(ob, name), []).append(twin)
    total = sum(len(o.data.polygons) for parts in groups.values() for o in parts)
    ratio = min(1.0, (120000 if name == "wallace" else 70000) / total)
    top = bpy.data.objects.new(name + "_rig", None)
    scene.collection.objects.link(top)
    empties = {"body": top}
    for joint in JOINTS:
        e = bpy.data.objects.new(f"{name}_j_{joint}", None)
        scene.collection.objects.link(e)
        above = "arm_" + joint[-1] if joint.startswith("fore") else "body"
        e.parent = empties[above]
        e.location = pivots[joint] - pivots[above]
        empties[joint] = e
    faces = 0
    for part, parts in groups.items():
        ob = join(scene, parts, f"{name}_{part}")
        if ratio < 1.0:
            dec = ob.modifiers.new("fewer", "DECIMATE")
            dec.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=dec.name)
        faces += len(ob.data.polygons)
        unwrap(ob)
        bake(ob, PART_TEX.get(part, 1024), os.path.join(BAKED, f"{name}_{part}.png"))
        ob.data.transform(Matrix.Translation(-pivots[part])) # Turns about its own joint.
        ob.parent = empties[part]
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.location = (0, 0, 0)
    export(top, os.path.join(OUT, name + "_rig.glb"))
    log(f"{name} rig: {total} faces -> {faces}, parts {sorted(groups)}, {round(time.time() - t)} s")


def small_model(name, build, tex=1024):
    """A crate, a job item or a costume form, standing on its own origin."""
    with in_scene(scene_named("EXPORT_" + name)):
        scene = bbb_lib.fresh_scene("EXPORT_" + name)
        build()
        ob = join(scene, realise(scene), name)
        unwrap(ob)
        bake(ob, tex, os.path.join(BAKED, name + ".png"))
        export(ob, os.path.join(OUT, name + ".glb"))
        log(name + " done")


def wanted(name):
    return ONLY is None or name in ONLY


LEFTOVER = []
EXPORTS = []
BASE = bpy.context.scene
os.makedirs(OUT, exist_ok=True)
os.makedirs(BAKED, exist_ok=True)
open(LOG, "w").close()
with bbb_lib.cycles_gpu():
    for name in DOORS:
        if wanted(name):
            room(name)
    for who in HUNTERS:
        if wanted(who):
            rigged(who)
    if wanted("crate"):
        small_model("crate", lambda: bbb_rooms.crate(0, 0, 0, 0.42, 0.0))
    for item in ITEM_MODELS:
        if wanted(item):
            small_model(item, bbb_roam.SPRITES[item][0], 1024 if item.startswith("form") else 512)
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
