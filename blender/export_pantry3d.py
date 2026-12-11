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
import bbb_wreck
for module in (bbb_lib, bbb_cast, bbb_mess, bbb_pose, bbb_rooms, bbb_roam, bbb_wreck):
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
# One floor plan: every room the same way round, wall to wall, each doorway cut through
# both walls so the player walks from room to room. at/normal: in the room's own metres,
# normal pointing into the room. LAYOUT: where each room's own origin sits on the plan.
DOORS = {
    "B": [dict(to="4B", at=(-2.2, 1.0), normal=(1, 0)),
          dict(to="7B", at=(2.2, 1.0), normal=(-1, 0))],
    "4B": [dict(to="B", at=(1.6, 1.8), normal=(-1, 0)),
           dict(to="4A", at=(0.8, 4.2), normal=(0, -1))],
    "7B": [dict(to="B", at=(-1.6, 1.8), normal=(1, 0)),
           dict(to="7A", at=(-0.8, 4.2), normal=(0, -1))],
    "4A": [dict(to="4B", at=(0.0, 0.0), normal=FRONT),
           dict(to="2", at=(-1.45, 2.0), normal=(1, 0)),
           dict(to="3", at=(-1.45, 9.0), normal=(1, 0)),
           dict(to="1B", at=(0.0, 12.4), normal=(0, -1))],
    "7A": [dict(to="7B", at=(0.0, 0.0), normal=FRONT),
           dict(to="G", at=(1.45, 8.2), normal=(-1, 0)),
           dict(to="S", at=(1.45, 2.6), normal=(-1, 0)),
           dict(to="1B", at=(0.0, 12.4), normal=(0, -1))],
    "2": [dict(to="4A", at=(3.0, 2.0), normal=(-1, 0))],
    "3": [dict(to="4A", at=(3.25, 2.8), normal=(-1, 0))],
    "G": [dict(to="7A", at=(-3.0, 2.0), normal=(1, 0))],
    "S": [dict(to="7A", at=(-1.8, 1.7), normal=(1, 0))],
    "1B": [dict(to="4A", at=(-3.2, 0.0), normal=FRONT),
           dict(to="7A", at=(3.2, 0.0), normal=FRONT),
           dict(to="5", at=(-4.5, 1.8), normal=(1, 0)),
           dict(to="6", at=(4.5, 4.2), normal=(-1, 0)),
           dict(to="1A", at=(-1.4, 9.0), normal=(0, -1))],
    "5": [dict(to="1B", at=(3.0, 1.4), normal=(-1, 0))],
    "6": [dict(to="1B", at=(-3.2, 1.4), normal=(1, 0)),
          dict(to="P", at=(-2.2, 6.2), normal=(0, -1))],
    "P": [dict(to="6", at=(0.0, 0.0), normal=FRONT)],
    "1A": [dict(to="1B", at=(0.0, 0.0), normal=FRONT)],
}
HALL_LEN = 12.4
LAYOUT = {"B": (0, 0), "4B": (-4.0, -0.8), "7B": (4.0, -0.8), "4A": (-3.2, 3.6), "7A": (3.2, 3.6),
          "2": (-7.85, 3.6), "3": (-8.1, 9.8), "G": (7.85, 9.8), "1B": (0, 16.2), "5": (-7.7, 16.6),
          "6": (7.9, 19.0), "P": (5.7, 25.4), "1A": (-1.4, 25.4), "S": (6.65, 4.5)}
DOOR_W, DOOR_H = 1.05, 2.15
SILL = {("4B", "B"): 0.13, ("7B", "B"): 0.13} # Out to the booth's thicker wall; elsewhere to the middle of the gap.
bbb_rooms.HALL_LEN = HALL_LEN
bbb_rooms.HALL_DOORS = False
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
    "1A": {"nightlight": [-0.9, 6.35, 1.086]},
    "S": {"vent": [0.9, 2.925, 0.95], "crowbar": [1.2, 1.05, 0.935]},
    "B": {"desk": [0.0, 2.15, 0.8]},
}
ROOM_TEX = 4096
# What was left lying about (bbb_mess pieces and the fallen plaster and papers) is baked on
# its own, so small things get as many texels as the furniture, with a normal map for its
# stitches, folds and grain.
MESS_TEX = 4096
# Walls, floors and ceilings are not baked: the game draws them sharp, in a tiling look of
# their own, in the colour they have here. Material name -> look (shaders/surface.gdshader).
LOOKS = {"room_ceiling": "ceiling", "room_hall": "plaster", "room_pantry": "plaster", "room_studio": "studio",
         "room_brick": "brick", "paint_play_wall": "painted", "room_wardrobe": "wallpaper", "paint_supper_wall": "painted",
         "room_plant": "block", "room_booth": "panel", "paint_studio_floor": "studio_floor", "paint_concrete": "concrete",
         "paint_play_floor": "playmat", "paint_boards": "boards", "paint_supper_floor": "lino", "paint_lino": "lino",
         "paint_carpet": "carpet"}
# The hunters, exported jointed so the game can move their heads and arms.
HUNTERS = ("wallace", "odette", "pippin", "barnaby")
ITEM_MODELS = ("form", "form_blood", "toy", "toy0", "toy1", "toy2", "toy3", "tape", "fuse_red", "fuse_blue", "fuse_yellow", "clapper", "page", "battery", "wrench", "crowbar", "vent_cover")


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


def _door_frame(at, normal):
    """Along-wall, into-room and up axes of a doorway, and a point on it."""
    nx, ny = normal
    tx, ty = ny, -nx  # Along the wall.

    def p(u, v, h):
        return (at[0] + tx * u + nx * v, at[1] + ty * u + ny * v, h)

    def s(a, b, c):
        return (abs(tx) * a + abs(nx) * b, abs(ty) * a + abs(ny) * b, c)
    return p, s


def make_door(at, normal, w=DOOR_W, z=DOOR_H, open_to=None, sill=0.1):
    """A doorway on a wall. Open ones are cut through it, with a sill out to the next room's;
    the locked staff door stays a dark panel."""
    p, s = _door_frame(at, normal)
    if open_to is None:
        box(p(0, 0.11, z / 2), s(w, 0.03, z), mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0), name="opening", bevel=0)
    else:
        box(p(0, -sill / 2, -0.05), s(w + 0.2, sill, 0.1), open_to, name="floor_sill", bevel=0)
    for k in (-1, 1):
        box(p(k * (w / 2 + 0.05), 0.14, z / 2), s(0.1, 0.12, z + 0.1), wood(), name="jamb")
    box(p(0, 0.14, z + 0.05), s(w + 0.2, 0.12, 0.1), wood(), name="lintel")


def _bounds_of(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (Vector([min(q[i] for q in pts) for i in range(3)]), Vector([max(q[i] for q in pts) for i in range(3)]))


def _overlaps(lo, hi, vlo, vhi):
    return all(lo[i] < vhi[i] and hi[i] > vlo[i] for i in range(3))


def _door_volume(door, inward, outward, half, top):
    p, _ = _door_frame(door["at"], door["normal"])
    pts = [p(u, v, h) for u in (-half, half) for v in (-outward, inward) for h in (0.0, top)]
    return (Vector([min(q[i] for q in pts) for i in range(3)]), Vector([max(q[i] for q in pts) for i in range(3)]))


def open_doorways(scene, name):
    """Cut each open doorway through the walls (and the skirting and panelling on them),
    and take away anything small standing in the way."""
    bpy.context.view_layer.update() # Walls just added have no place in the world until this.
    for ob in list(scene.objects):
        if ob.name.startswith(("opening", "jamb", "lintel")):
            bpy.data.objects.remove(ob, do_unlink=True) # The old painted doorways.
    for door in DOORS[name]:
        if not door["to"]:
            continue
        clear = _door_volume(door, 1.0, 0.0, 0.72, 2.25)
        cut = _door_volume(door, 0.09, 0.4, DOOR_W / 2, DOOR_H)
        cutter = None
        for ob in list(scene.objects):
            if ob.type not in ("MESH", "CURVE") or ob.name.startswith(("floor", "ceiling", "door_cut")):
                continue
            lo, hi = _bounds_of(ob)
            if not _overlaps(lo, hi, *clear) and not _overlaps(lo, hi, *cut):
                continue
            if max(hi - lo) < 1.6 or ob.type != "MESH":
                bpy.data.objects.remove(ob, do_unlink=True)
                continue
            if not _overlaps(lo, hi, *cut):
                log(f"  {name}: {ob.name} stands near the doorway to {door['to']}")
                continue
            if cutter is None:
                c_lo, c_hi = cut
                cutter = box(tuple((c_lo + c_hi) / 2), tuple(c_hi - c_lo), None, name="door_cut", bevel=0)
                cutter.hide_render = True
                cutter.display_type = "WIRE"
            log(f"  {name}: doorway to {door['to']} cut through {ob.name}")
            mod = ob.modifiers.new("door_" + door["to"], "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "EXACT"
            mod.object = cutter


def booth_alone(scene):
    """The booth's own floor, ceiling and back wall reach out under the corner rooms it was
    drawn with; those rooms are real now, so the booth stops at its own walls."""
    x0, x1, y0, y1 = BOOTH_BOUNDS
    for ob in list(scene.objects):
        if ob.type != "MESH":
            continue
        lo, hi = _bounds_of(ob)
        mid = (lo + hi) / 2
        if abs(mid.x) > x1 + 0.15:
            bpy.data.objects.remove(ob, do_unlink=True) # The corner rooms seen through the doors.
            continue
        if lo.x < x0 - 0.12 or hi.x > x1 + 0.12 or lo.y < y0 - 0.12 or hi.y > y1 + 0.12:
            nlo = Vector((max(lo.x, x0 - 0.07), max(lo.y, y0 - 0.07), lo.z))
            nhi = Vector((min(hi.x, x1 + 0.07), min(hi.y, y1 + 0.07), hi.z))
            ob.scale = (ob.scale.x * (nhi.x - nlo.x) / (hi.x - lo.x), ob.scale.y * (nhi.y - nlo.y) / (hi.y - lo.y), ob.scale.z)
            ob.location.x += (nlo.x + nhi.x) / 2 - mid.x
            ob.location.y += (nlo.y + nhi.y) / 2 - mid.y


def build_room(name):
    scene = bbb_roam.build(name)
    # Nothing left lying in a doorway.
    bbb_mess.clear_around([(d["at"][0] + d["normal"][0] * 0.8, d["at"][1] + d["normal"][1] * 0.8, 0.9) for d in DOORS[name]])
    for ob in list(scene.objects):
        if ob.type in ("CAMERA", "LIGHT") or ob.instance_type == "COLLECTION" or ob.hide_render:
            bpy.data.objects.remove(ob, do_unlink=True)
    if name == "B":
        booth_alone(scene)
        x0, x1, y0, y1 = BOOTH_BOUNDS
        return scene, (x1 - x0, y1 - y0, BOOTH_HEIGHT), BOOTH_BOUNDS
    # Other scenes in the file have their own "floor", so names may carry a number.
    floor = next(ob for ob in scene.objects if ob.name.startswith("floor"))
    back = next(ob for ob in scene.objects if ob.name.startswith("back"))
    w, d = floor.dimensions.x, floor.dimensions.y
    h = back.dimensions.z
    wall = back.active_material
    box((0, -0.05, h / 2), (w + 0.2, 0.1, h), wall, name="front", bevel=0)
    open_doorways(scene, name)
    for door in DOORS[name]:
        make_door(door["at"], door["normal"], open_to=floor.active_material if door["to"] else None,
                  sill=SILL.get((name, door["to"]), 0.1))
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


def sharp_group(ob):
    """Which texture of its own a thing gets: "mess", "props" (the shelves), or "" for none."""
    top = ob
    while top.parent:
        top = top.parent
    for group in ("set", "set2"):
        if top.name.startswith(group + "_"):
            return group # Flats, cabinets, machines, racks.
    if top.name.startswith("prop_"):
        return "props" if top.matrix_world.translation.y < 3.5 else "props2" # One bay of shelves each.
    return "mess" if top.name.startswith(("mess", "sheet", "rubble")) else ""


def texels_per_metre(ob, size):
    """How sharp the bake will be: texels along a metre of surface."""
    uv = ob.data.uv_layers.active.data
    uv_area = 0.0
    for poly in ob.data.polygons:
        pts = [uv[i].uv for i in poly.loop_indices]
        uv_area += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2
    area = sum(p.area for p in ob.data.polygons)
    return round(size * math.sqrt(uv_area / area)) if area else 0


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
            twin["group"] = sharp_group(ob)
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


def unwrap(ob, margin=0.002):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin, area_weight=1.0)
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


def _save_jpeg(image, jpg, quality):
    image.file_format = "JPEG"
    image.save(filepath=jpg, quality=quality)
    if open(jpg, "rb").read(2) != bytes((0xFF, 0xD8)):
        raise RuntimeError("not a JPEG: " + jpg)
    _plain_jpeg(jpg)


def bake(ob, size, png, normals=False):
    """Bake the surface colour (not lighting) into one texture, on copies of the materials.
    normals: also bake the materials' bumps into <name>_normal.jpg (tangent space)."""
    image = bpy.data.images.new(os.path.basename(png), size, size, alpha=False)
    bumps = None
    if normals:
        bumps = bpy.data.images.new(os.path.basename(png).replace(".png", "_normal"), size, size, alpha=False)
        bumps.colorspace_settings.name = "Non-Color"
    copies = []
    for slot in ob.material_slots:
        if slot.material is None: # The sides of a cut doorway: wall.
            slot.material = next((o.material for o in ob.material_slots if o.material and "wall" in o.material.name),
                                 next(o.material for o in ob.material_slots if o.material))
        m = slot.material.copy()
        copies.append(m)
        slot.material = m
        m.use_nodes = True
        nt = m.node_tree
        use_kept_coords(nt)
        if bumps:
            target = nt.nodes.new("ShaderNodeTexImage")
            target.name = "bake_normal"
            target.image = bumps
            nt.nodes.active = target
    scene = bpy.context.scene
    bbb_lib.cycles_scene(scene, 4)
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 6
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    if bumps:
        scene.render.bake.normal_space = "TANGENT"
        bpy.ops.object.bake(type="NORMAL", use_clear=True)
        _save_jpeg(bumps, os.path.join(OUT, os.path.basename(png).replace(".png", "_normal.jpg")), 95)
    for m in copies:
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
    bpy.ops.object.bake(type="EMIT", use_clear=True)
    image.filepath_raw = png
    image.file_format = "PNG"
    image.save()
    # Godot drops textures embedded in a .glb, so the game loads this copy instead.
    _save_jpeg(image, os.path.join(OUT, os.path.basename(png).replace(".png", ".jpg")), 90)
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
    layer.update()
    for other in list(layer.objects):
        if other not in obs and other.name in BASE.objects and not other.hide_get(view_layer=layer):
            other.hide_set(True, view_layer=layer)
            hidden.append(other)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.hide_set(False, view_layer=layer)
        o.select_set(True)
    layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_visible=True, use_active_scene=True,
                              export_apply=True, export_tangents=True, export_image_format="NONE", export_jpeg_quality=90, export_yup=True)
    for other in hidden:
        other.hide_set(False, view_layer=layer)
    for o in linked:
        BASE.collection.objects.unlink(o)
    layer.update() # Else the next export still lists what was just taken out.


def room(name):
    # The booth builds its own scene, BOOTH; working from another scene while it does crashes Blender.
    with in_scene(scene_named("BOOTH" if name == "B" else "ROOM_" + name)):
        _room(name)


def _box_minus(lo, hi, vlo, vhi):
    """A box with another taken out of it, as up to six boxes."""
    if not _overlaps(lo, hi, vlo, vhi):
        return [(lo, hi)]
    out = []
    lo, hi = lo.copy(), hi.copy()
    for i in range(3):
        if lo[i] < vlo[i]:
            a, b = lo.copy(), hi.copy()
            b[i] = vlo[i]
            out.append((a, b))
            lo[i] = vlo[i]
        if hi[i] > vhi[i]:
            a, b = lo.copy(), hi.copy()
            a[i] = vhi[i]
            out.append((a, b))
            hi[i] = vhi[i]
    return [(a, b) for a, b in out if min(b - a) > 0.01]


def _minus_doors(name, lo, hi):
    pieces = [(lo, hi)]
    if name == "B":
        return pieces
    for door in DOORS[name]:
        if door["to"]:
            vol = _door_volume(door, 0.09, 0.4, DOOR_W / 2, DOOR_H)
            pieces = [q for a, b in pieces for q in _box_minus(a, b, *vol)]
    return pieces


def _base_name(m):
    return m.name.split(".")[0]


def _shell_materials(scene):
    """The room's floor, wall and ceiling materials: {material name: part}."""
    out = {}
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.active_material:
            continue
        part = "floor" if ob.name.startswith("floor") else "ceiling" if ob.name.startswith("ceiling")             else "wall" if ob.name.startswith(("back", "side", "front")) else None
        if part and _base_name(ob.active_material) in LOOKS:
            out.setdefault(_base_name(ob.active_material), part)
    if "room_booth" in [_base_name(m) for m in bpy.data.materials] and scene.name.startswith("BOOTH"):
        out.setdefault("room_booth", "wall")
    return out


def _colour(m):
    ramp = next((n for n in m.node_tree.nodes if n.type == "VALTORGB"), None) if m.node_tree else None
    c = ramp.color_ramp.elements[-1].color if ramp else (0.2, 0.2, 0.2, 1)
    return [round(c[0], 4), round(c[1], 4), round(c[2], 4)]


def _export_shell(scene, name, meshes, shell_of):
    """Take the floor, walls and ceiling out of the room, joined one mesh per part, into
    room_<name>_shell.glb; return each part's look and colour for the game."""
    parts = {}
    info = {}
    used = set()
    for ob in meshes:
        names = [_base_name(m) for m in ob.data.materials if m]
        part = next((shell_of[n] for n in names if n in shell_of), None)
        if part is None or any(n not in shell_of for n in names if n != "export_grey"):
            continue # Only what is wholly wall, floor or ceiling.
        parts.setdefault(part, []).append(ob)
        used.add(id(ob))
        m = next(m for m in ob.data.materials if m and _base_name(m) in shell_of)
        info.setdefault(part, {"look": LOOKS[_base_name(m)], "color": _colour(m)})
    top = bpy.data.objects.new(f"room_{name}_shell", None)
    scene.collection.objects.link(top)
    for part, obs in parts.items():
        ob = join(scene, obs, "shell_" + part)
        ob.data.materials.clear()
        ob.parent = top
    export(top, os.path.join(OUT, f"room_{name}_shell.glb"))
    return info, used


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
            for lo, hi in _minus_doors(name, lo, hi):
                boxes.append([[round(v, 3) for v in (lo + hi) / 2], [round(v, 3) for v in hi - lo]])
    data = {"size": [round(w, 3), round(d, 3), round(h, 3)], "bounds": [round(v, 3) for v in bounds], "boxes": boxes,
            "origin": list(LAYOUT[name]),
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
    shell_of = _shell_materials(scene)
    meshes = realise(scene)
    data["shell"], used = _export_shell(scene, name, meshes, shell_of)
    meshes = [m for m in meshes if id(m) not in used] # The others were joined into the shell, and are gone.
    sharp = ""
    groups = {g: [m for m in meshes if m.get("group") == g] for g in ("mess", "props", "props2", "set", "set2")}
    meshes = [m for m in meshes if not m.get("group")]
    for group, own in groups.items():
        if not own:
            continue
        joined = join(scene, own, f"room_{name}_{group}")
        unwrap(joined, 0.002 if group == "mess" else 0.0007 if group.startswith("props") else 0.001) # The props are thousands of small parts.
        bake(joined, MESS_TEX, os.path.join(BAKED, f"room_{name}_{group}.png"), normals=True)
        export(joined, os.path.join(OUT, f"room_{name}_{group}.glb"))
        sharp += f", {group} {len(joined.data.polygons)} faces at {texels_per_metre(joined, MESS_TEX)} texels/m"
    ob = join(scene, meshes, "room_" + name)
    faces = len(ob.data.polygons)
    unwrap(ob)
    sharp += f", the rest at {texels_per_metre(ob, ROOM_TEX)} texels/m"
    bake(ob, ROOM_TEX, os.path.join(BAKED, f"room_{name}.png"))
    export(ob, os.path.join(OUT, f"room_{name}.glb"))
    with open(os.path.join(OUT, f"room_{name}.json"), "w") as f:
        json.dump(data, f)
    log(f"room {name}: {faces} faces, {len(boxes)} boxes, {len(data['spots'])} spots{sharp}, {round(time.time() - t)} s")


NAMES = {"1A": "Bedroom Stage", "1B": "Studio Floor", "2": "Prop Store", "3": "Playroom Set", "4A": "West Hall",
         "4B": "West Corner", "5": "Wardrobe", "6": "Supper Set", "7A": "East Hall", "7B": "East Corner", "P": "Pantry",
         "G": "Generator Room", "S": "Staff Room", "B": "Control Booth"}


def bbb_roam_name(key):
    return NAMES.get(key, key)


JOINTS = ("head", "arm_l", "fore_l", "arm_r", "fore_r") # Forearms hang from their arms.
# Hunters whose legs walk, and where each hip is. Wallace shambles after the player in the
# 3D jobs; his short legs are mostly under his belly, so only these parts swing.
LEGS = {"wallace": {"leg_l": (-0.25, 0.0, 0.5), "leg_r": (0.25, 0.0, 0.5)},
        # Odette runs: hips, and knees under them.
        "odette": {"leg_l": (-0.12, 0.0, 0.94), "leg_r": (0.12, 0.0, 0.94),
                   "shin_l": (-0.145, 0.07, 0.5), "shin_r": (0.145, 0.07, 0.5)},
        # Barnaby walks and runs: hips and knees, the loose parts showing under his gown.
        "barnaby": {"leg_l": (-0.18, 0.0, 1.0), "leg_r": (0.18, 0.0, 1.0),
                    "shin_l": (-0.19, 0.0, 0.55), "shin_r": (0.19, 0.0, 0.55)}}
PART_TEX = {"body": 2048, "head": 1024}
# Share of the triangles kept, on top of the cap per hunter: faces show loss first.
PART_KEEP = {"head": 0.65}
KEEP = 0.45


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


def _leg_of(ob, name, home):
    """The leg a part below the hips belongs to (by its side), or None."""
    if name not in LEGS or ob.name.startswith("walrus_body"):
        return None
    corners = [home @ ob.matrix_world @ Vector(c) for c in ob.bound_box]
    top = max(c.z for c in corners)
    middle = sum(c.x for c in corners) / 8
    if name == "barnaby":
        if top > 1.07 or not 0.08 < abs(middle) < 0.3 or ob.name.startswith(("gown", "badger_chest")):
            return None
        low = min(c.z for c in corners)
        return ("shin_" if (low + top) / 2 <= 0.57 else "leg_") + ("l" if middle < 0 else "r")
    if name == "odette":
        if top > 1.03 or abs(middle) < 0.045 or ob.name.startswith(("owl_body", "owl_tail")):
            return None
        return ("shin_" if top <= 0.55 else "leg_") + ("l" if middle < 0 else "r")
    if top < 0.6 and 0.12 < abs(middle) < 0.5: # Not the serving hook hanging from his hand.
        return "leg_l" if middle < 0 else "leg_r"
    return None


def _rigged(name, cast, root, depsgraph, t):
    scene = bbb_lib.fresh_scene(f"EXPORT_{name}_rig")
    home = root.matrix_world.inverted()
    pivots = {"body": Vector()}
    for joint in JOINTS:
        pivots[joint] = (home @ cast.objects[f"{name}_{joint}"].matrix_world).translation.copy()
    for joint, hip in LEGS.get(name, {}).items():
        pivots[joint] = Vector(hip)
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
        part = _part_of(ob, name)
        if part == "body":
            part = _leg_of(ob, name, home) or part
        groups.setdefault(part, []).append(twin)
    total = sum(len(o.data.polygons) for parts in groups.values() for o in parts)
    ratio = min(1.0, (120000 if name == "wallace" else 70000) / total)
    top = bpy.data.objects.new(name + "_rig", None)
    scene.collection.objects.link(top)
    empties = {"body": top}
    for joint in (*JOINTS, *LEGS.get(name, {})):
        e = bpy.data.objects.new(f"{name}_j_{joint}", None)
        scene.collection.objects.link(e)
        above = "arm_" + joint[-1] if joint.startswith("fore") else "leg_" + joint[-1] if joint.startswith("shin") else "body"
        e.parent = empties[above]
        e.location = pivots[joint] - pivots[above]
        empties[joint] = e
    faces = 0
    for part, parts in groups.items():
        ob = join(scene, parts, f"{name}_{part}")
        keep = ratio * PART_KEEP.get(part, KEEP)
        if keep < 1.0:
            dec = ob.modifiers.new("fewer", "DECIMATE")
            dec.ratio = keep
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
    for name in sorted(DOORS, key=lambda n: n == "B"): # The booth last: exporting it first upsets the others.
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
    for item, build in bbb_wreck.WRECKS.items(): # Hiding places Pippin has torn apart.
        if wanted(item):
            small_model(item, build, 1024)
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
