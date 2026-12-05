"""The derelict TV studio: one scene per security camera.

Rooms span x = -w/2..w/2 and y = 0..d, with the camera high up near y = 0.
Characters are instances of the originals in the BBB scene.
"""
import math
import os
import random

import importlib

import bpy
from mathutils import Vector

import bbb_mess
importlib.reload(bbb_mess)
import bbb_props
importlib.reload(bbb_props)

from bbb_cast import Batch, hide, tinted, wire
from bbb_lib import ball, box, camera, fresh_scene, lamp, mat, ring, rod

CAST = ("odette", "wallace", "pippin", "barnaby", "understudy")
DRESS_FORMS = True  # Off for the after-hours views, where the game draws them.
FLOOR = None # The last room's open floor, from litter(): x0, x1, y0, y1, seed.


# --- Characters as instances ------------------------------------------------

def character_collections():
    """Wrap each finished character in a collection that rooms can instance."""
    scene = bpy.data.scenes["BBB"]
    for name in CAST:
        root = scene.objects[name]
        col = bpy.data.collections.get("CH_" + name) or bpy.data.collections.new("CH_" + name)
        for ob in list(col.objects):
            col.objects.unlink(ob)
        for ob in [root, *root.children_recursive]:
            col.objects.link(ob)
        col.instance_offset = root.location


def put(name, loc, turn=0.0, lean=0.0):
    ob = bpy.data.objects.new("who_" + name, None)
    ob.instance_type = "COLLECTION"
    ob.instance_collection = bpy.data.collections["CH_" + name]
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (lean, 0, turn)
    return ob


# --- Materials --------------------------------------------------------------

def wall_mat(key="plaster", color=(0.2, 0.19, 0.14)):
    return mat("room_" + key, color, rough=0.9, grime=0.8, scale=1.3, bump_strength=0.25)


def wood():
    return mat("old_wood", (0.15, 0.085, 0.045), rough=0.7, grime=0.75, scale=6)


def iron():
    return mat("old_iron", (0.09, 0.085, 0.08), rough=0.5, metal=0.8, grime=0.7, scale=12)


def paint(key, color):
    return mat("paint_" + key, color, rough=0.75, grime=0.75, scale=3)


def paper():
    return mat("old_paper", (0.42, 0.36, 0.24), rough=0.95, grime=0.5, scale=8)


# --- Room shell and props ---------------------------------------------------

def room(cam_id, w, d, h, wall, floor, pipe=-1):
    scene = fresh_scene("ROOM_" + cam_id)
    box((0, d / 2, -0.05), (w, d, 0.1), floor, name="floor", bevel=0)
    box((0, d / 2, h + 0.05), (w, d, 0.1), wall_mat("ceiling", (0.12, 0.115, 0.095)), name="ceiling", bevel=0)
    box((0, d + 0.05, h / 2), (w, 0.1, h), wall, name="back", bevel=0)
    for s in (-1, 1):
        box((s * (w / 2 + 0.05), d / 2, h / 2), (0.1, d, h), wall, name="side", bevel=0)
        box((s * (w / 2 - 0.02), d / 2, 0.08), (0.04, d, 0.16), wood(), name="skirting", bevel=0)
    box((0, d - 0.02, 0.08), (w, 0.04, 0.16), wood(), name="skirting", bevel=0)
    # Ceiling grid with missing tiles and pipes.
    for k in range(int(d / 1.2)):
        rod((-w / 2, 0.6 + k * 1.2, h - 0.04), (w / 2, 0.6 + k * 1.2, h - 0.04), 0.02, iron())
    # Pipes hug the side away from the security camera.
    px = pipe * (w / 2 - 0.12)
    rod((px, 0, h - 0.12), (px, d, h - 0.12), 0.06, iron())
    rod((px - pipe * 0.14, 0, h - 0.1), (px - pipe * 0.14, d, h - 0.1), 0.035, mat("pipe_rust", (0.2, 0.09, 0.04), grime=0.7))
    return scene


def litter(w, d, n=60, seed=0):
    """Fallen plaster, papers and dust lumps."""
    global FLOOR
    FLOOR = (-w / 2 + .25, w / 2 - .25, 0.6, d - .25, seed)
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.uniform(-w / 2 + .2, w / 2 - .2), rng.uniform(0.6, d - .2)
        if rng.random() < 0.45:
            box((x, y, 0.004), (0.21, 0.29, 0.003), paper(), rot=(0, 0, rng.uniform(0, 3)), bevel=0, name="sheet")
        else:
            s = rng.uniform(.02, .07)
            box((x, y, s * 0.4), (s * 1.6, s, s * 0.7), wall_mat("rubble", (0.25, 0.23, 0.18)),
                rot=(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 3)), bevel=0.1, name="rubble")


def cables(points_list, r=0.014):
    for pts in points_list:
        wire(pts, None, (0.02, 0.02, 0.022), r)


def doorway(x, y, z=2.15, w=1.05, dark=True):
    """Door frame standing on the back wall, opening into black."""
    frame = wood()
    if dark:
        box((x, y - 0.01, z / 2), (w, 0.03, z), mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0), name="opening", bevel=0)
    for s in (-1, 1):
        box((x + s * (w / 2 + 0.05), y - 0.04, z / 2), (0.1, 0.12, z + 0.1), frame, name="jamb")
    box((x, y - 0.04, z + 0.05), (w + 0.2, 0.12, 0.1), frame, name="lintel")


def fresnel(x, y, z, target, energy, color=(1, 0.74, 0.42), on=True, stand=True):
    """Old studio lamp on a stand, or hung from a bar."""
    black = paint("lamp", (0.04, 0.04, 0.042))
    head = Vector((x, y, z))
    d = (Vector(target) - head).normalized()
    rod(head - d * 0.2, head + d * 0.14, 0.13, black, r2=0.15)
    rod(head + d * 0.135, head + d * 0.15, 0.135, mat("lens_on" if on else "lens_off", (1, 0.8, 0.5) if on else (0.1, 0.1, 0.1),
                                                     rough=0.1, emit=5 if on else 0, grime=0.2))
    if stand:
        rod((x, y, 0.35), (x, y, z - 0.12), 0.018, iron())
        for k in range(3):
            a = k * math.tau / 3
            rod((x, y, 0.45), (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.015), 0.014, iron())
    else:
        rod((x, y, z + 0.1), (x, y, z + 0.5), 0.016, iron())
    if on:
        lamp(head + d * 0.2, target, energy, color, size=1.0, kind="SPOT").data.shadow_soft_size = 0.08


def tv_camera(x, y, turn=0.0, number=1):
    """Studio pedestal camera: a rolling pedestal with a steering ring, a pan-and-tilt head
    with two pan bars, a dark camera body, a big box lens, and a hooded viewfinder on top
    with a tally light and the camera's number. The lens faces (sin turn, -cos turn)."""
    c, s = math.cos(turn), math.sin(turn)

    def at(fwd, side, z):
        """A point fwd along the lens and side to its right."""
        return (x + s * fwd + c * side, y - c * fwd + s * side, z)

    rot = (0, 0, turn)
    body = mat("tvcam_body", (0.05, 0.053, 0.058), rough=0.45, grime=0.3, scale=4, bump_strength=0.08)
    shell = mat("tvcam_shell", (0.2, 0.21, 0.22), rough=0.4, grime=0.3, scale=4, bump_strength=0.08)
    rubber = mat("rubber", (0.02, 0.02, 0.02), rough=0.9, grime=0.3)
    chrome = mat("chrome", (0.5, 0.5, 0.52), rough=0.25, metal=1.0, grime=0.4, scale=14)
    glass = mat("lens_glass", (0.01, 0.012, 0.02), rough=0.03, bump_strength=0)
    # Pedestal: a low round base on three casters, a two-stage column, the steering ring.
    rod((x, y, 0.07), (x, y, 0.19), 0.34, iron(), r2=0.3)
    for k in range(3):
        a = turn + k * math.tau / 3 + math.pi / 3
        foot = (x + math.cos(a) * 0.3, y + math.sin(a) * 0.3)
        box((foot[0], foot[1], 0.1), (0.1, 0.16, 0.06), iron(), rot=(0, 0, a + math.pi / 2))
        rod((foot[0], foot[1] - 0.035, 0.045), (foot[0], foot[1] + 0.035, 0.045), 0.045, rubber)
    rod((x, y, 0.19), (x, y, 0.74), 0.1, body, r2=0.095)
    rod((x, y, 0.74), (x, y, 1.1), 0.072, chrome)
    ring((x, y, 0.78), 0.4, 0.016, iron())
    for k in range(3):
        a = turn + k * math.tau / 3
        rod((x + math.cos(a) * 0.09, y + math.sin(a) * 0.09, 0.74),
            (x + math.cos(a) * 0.39, y + math.sin(a) * 0.39, 0.78), 0.012, iron())
    # Pan-and-tilt head and its plate.
    rod((x, y, 1.1), (x, y, 1.18), 0.12, body)
    box(at(0, 0, 1.2), (0.16, 0.2, 0.06), iron(), rot=rot)
    box(at(0.02, 0, 1.235), (0.26, 0.46, 0.03), body, rot=rot)
    # Pan bars, back and out to either side, with rubber grips; the zoom and focus demands
    # are thick knobs just in front of the grips.
    for side in (-1, 1):
        rod(at(-0.12, side * 0.1, 1.2), at(-0.6, side * 0.3, 1.04), 0.016, chrome)
        rod(at(-0.6, side * 0.3, 1.04), at(-0.64, side * 0.317, 1.027), 0.04, body)
        rod(at(-0.64, side * 0.317, 1.027), at(-0.8, side * 0.38, 0.97), 0.024, rubber)
    # Camera body, with a carrying handle on top.
    box(at(-0.06, 0, 1.39), (0.24, 0.42, 0.28), body, rot=rot, bevel=0.03)
    box(at(-0.29, 0, 1.36), (0.2, 0.06, 0.2), shell, rot=rot, bevel=0.02) # Back panel.
    for fwd in (-0.2, 0.04):
        rod(at(fwd, 0, 1.53), at(fwd, 0, 1.57), 0.012, chrome)
    # Camera cable from the back panel, sagging down to the foot of the pedestal.
    way = [at(-0.32, 0.06, 1.3), at(-0.37, 0.08, 1.22), at(-0.4, 0.09, 1.0), at(-0.33, 0.1, 0.65),
           at(-0.2, 0.1, 0.32), at(-0.12, 0.08, 0.2)]
    for a, b in zip(way, way[1:]):
        rod(a, b, 0.014, rubber)
    # Box lens: a big housing, a dark collar where it meets the body, a deep hood, the glass.
    box(at(0.36, 0, 1.38), (0.32, 0.42, 0.3), shell, rot=rot, bevel=0.035)
    box(at(0.15, 0, 1.38), (0.3, 0.04, 0.28), body, rot=rot, bevel=0.01)
    box(at(0.42, 0, 1.535), (0.12, 0.2, 0.012), mat("tvcam_stripe", (0.5, 0.05, 0.03), rough=0.5, grime=0.3), rot=rot, bevel=0)
    for side, z, w, h in ((0, 0.15, 0.34, 0.04), (0, -0.15, 0.34, 0.04), (-0.15, 0, 0.04, 0.3), (0.15, 0, 0.04, 0.3)):
        box(at(0.62, side, 1.38 + z), (w, 0.12, h), body, rot=rot, bevel=0.008)
    box(at(0.57, 0, 1.38), (0.28, 0.02, 0.28), body, rot=rot, bevel=0) # The back of the hood.
    rod(at(0.58, 0, 1.38), at(0.6, 0, 1.38), 0.11, chrome)
    rod(at(0.595, 0, 1.38), at(0.61, 0, 1.38), 0.095, glass, r2=0.09)
    # Viewfinder with its hood, the tally light and the number plate.
    rod(at(-0.06, 0, 1.53), at(-0.06, 0, 1.58), 0.04, iron())
    box(at(-0.04, 0, 1.66), (0.22, 0.28, 0.16), body, rot=rot, bevel=0.02)
    box(at(-0.24, 0, 1.66), (0.2, 0.14, 0.15), rubber, rot=rot, bevel=0.02)
    box(at(0.11, 0, 1.79), (0.12, 0.02, 0.1), mat("tally_plate", (0.75, 0.73, 0.66), rough=0.6, grime=0.3), rot=rot, bevel=0.005)
    box(at(0.11, 0, 1.745), (0.04, 0.03, 0.02), body, rot=rot, bevel=0)
    bpy.ops.object.text_add(location=at(0.121, 0, 1.79), rotation=(math.pi / 2, 0, turn))
    label = bpy.context.object
    label.data.body = str(number)
    label.data.size = 0.085
    label.data.align_x, label.data.align_y = "CENTER", "CENTER"
    label.data.extrude = 0.002
    bpy.ops.object.convert(target="MESH")
    label.name = "tally_number"
    label.data.materials.append(mat("tally_ink", (0.02, 0.02, 0.02), rough=0.6, grime=0))
    ball(at(0.1, 0.075, 1.7), (0.015, 0.025, 0.025), mat("tally", (1, 0.03, 0.01), emit=3, grime=0, bump_strength=0))


def poster(x, y, z, turn=0.0, w=0.6):
    """Cheerful, faded show poster: a moon and stars over a bed. No lettering."""
    h = w * 1.4
    c, s = math.cos(turn), math.sin(turn)

    def at(u, v, out):
        return (x + u * c + out * s, y + u * s - out * c, z + v)

    box(at(0, 0, 0.0), (w, 0.012, h), paint("poster", (0.1, 0.13, 0.22)), rot=(0, 0, turn), bevel=0, name="poster")
    ring_rot = (math.pi / 2, 0, turn)
    ring(at(w * 0.1, h * 0.2, 0.01), w * 0.16, 0.014, paint("moon", (0.5, 0.4, 0.15)), rot=ring_rot)
    box(at(0, -h * 0.25, 0.012), (w * 0.7, 0.01, h * 0.16), paint("quilt", (0.35, 0.09, 0.07)), rot=(0, 0, turn), bevel=0)
    box(at(-w * 0.24, -h * 0.13, 0.014), (w * 0.2, 0.01, h * 0.07), paper(), rot=(0, 0, turn), bevel=0)
    for u, v in ((-.3, .33), (-.15, .12), (.35, .4), (.33, .02), (-.36, 0.0)):
        ball(at(u * w, v * h, 0.01), 0.012, paint("moon", (0.5, 0.4, 0.15)))


CAST_NOSE = (800, 880) # Barnaby's nose on the poster picture, in its pixels (1600 x 2260). It honks.
CAST_POSTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "cast_poster_aged.png")


def cast_poster(x, y, z, w=0.6, turn=0.0):
    """The show's cast poster, fifteen years on (tools/make_cast_poster.py --aged), flat on a wall.
    turn 0 faces -y. The picture is read from object coordinates, so it survives the 3D studio's join and bake."""
    h = w * 2260 / 1600
    ob = box((x, y, z), (w, 0.004, h), None, rot=(0, 0, turn), bevel=0, name="cast_poster")
    m = bpy.data.materials.get("cast_poster_aged")
    if m is None:
        m = bpy.data.materials.new("cast_poster_aged")
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = 0.8
        coord = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(coord.outputs["Object"], sep.inputs[0])
        u = nt.nodes.new("ShaderNodeMath")
        u.operation, u.inputs[1].default_value = "ADD", 0.5 # Seen from the front (-y), +x is on the right.
        nt.links.new(sep.outputs["X"], u.inputs[0])
        v = nt.nodes.new("ShaderNodeMath")
        v.operation, v.inputs[1].default_value = "ADD", 0.5
        nt.links.new(sep.outputs["Z"], v.inputs[0])
        uv = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(u.outputs[0], uv.inputs["X"])
        nt.links.new(v.outputs[0], uv.inputs["Y"])
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(CAST_POSTER, check_existing=True)
        tex.extension = "EXTEND"
        nt.links.new(uv.outputs[0], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    ob.data.materials.append(m)
    return ob


def cast_poster_point(ob, px, py):
    """Where a pixel of the poster picture is in the world, on the poster's front."""
    from mathutils import Vector
    return ob.matrix_world @ Vector((px / 1600 - 0.5, -0.5, 0.5 - py / 2260))


def crate(x, y, z, size, turn=0.0):
    box((x, y, z + size / 2), (size, size, size), wood(), rot=(0, 0, turn), bevel=0.01, name="crate")
    c, s = math.cos(turn), math.sin(turn)
    for v in (0.08, 0.92):
        for off in (-1, 1):
            box((x + s * off * size * 0.5, y - c * off * size * 0.5, z + size * v), (size * 1.02, 0.025, size * 0.13),
                paint("slat", (0.2, 0.13, 0.07)), rot=(0, 0, turn), bevel=0.02)


def curtain(x0, x1, y, h, color=(0.2, 0.03, 0.03), seed=0, z0=0.03):
    """Heavy drape with uneven folds, as one wavy sheet."""
    rng = random.Random(seed)
    nx, nz = 120, 14
    verts, faces = [], []
    phase = rng.uniform(0, 9)
    for j in range(nz + 1):
        t = j / nz
        for i in range(nx + 1):
            u = i / nx
            wave = math.sin(u * (x1 - x0) * 17 + phase + math.sin(u * 9 + phase) * 1.4)
            verts.append((x0 + (x1 - x0) * u, y + wave * (0.045 + 0.04 * (1 - t)), z0 + (h - z0) * t + (math.sin(u * 23) * 0.04 if j == 0 else 0)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh = bpy.data.meshes.new("curtain")
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.materials.append(hide("drape_%d" % int(color[0] * 999 + color[2] * 99), color, fuzz=60))
    ob = bpy.data.objects.new("curtain", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def strip_light(x, y, z, length=1.2, energy=25, color=(0.75, 0.95, 0.8), along_y=False):
    size = (0.1, length, 0.05) if along_y else (length, 0.1, 0.05)
    box((x, y, z), size, mat("tube_%d" % int(energy), color, emit=3, grime=0.3, bump_strength=0), bevel=0)
    ob = lamp((x, y, z - 0.06), (x, y + 0.001, 0), energy, color, size=0.5)
    return ob


# --- The rooms --------------------------------------------------------------
# Each returns {occupant: instance}. Positions avoid overlap on stage.

def cam_1A():
    """Bedroom Stage: a painted bedroom set with an oversized bed."""
    room("1A", 9, 7.5, 3.8, wall_mat("studio", (0.1, 0.1, 0.1)), paint("studio_floor", (0.07, 0.065, 0.06)))
    box((0, 5, 0.16), (7.6, 4.4, 0.32), wood(), name="stage")
    flat = paint("set_wall", (0.13, 0.2, 0.28))
    box((0, 6.9, 1.8), (7.2, 0.06, 3), flat, name="set_flat", bevel=0)
    for k in range(24):
        box((-3.45 + k * 0.3, 6.86, 1.8), (0.09, 0.012, 3), paint("set_stripe", (0.3, 0.27, 0.17)), bevel=0)
    # Window with a wooden moon.
    box((2.35, 6.83, 2.2), (1.25, 0.05, 1.35), paint("night_sky", (0.015, 0.02, 0.05)), bevel=0)
    for x in (1.7, 2.35, 3.0):
        box((x, 6.79, 2.2), (0.07, 0.06, 1.45), paper())
    for z in (1.5, 2.2, 2.9):
        box((2.35, 6.79, z), (1.37, 0.06, 0.07), paper())
    ball((2.65, 6.8, 2.55), (0.2, 0.02, 0.2), paint("moon", (0.5, 0.4, 0.15)))
    # Bed.
    quilt = hide("quilt", (0.24, 0.07, 0.06), fuzz=70)
    box((-2.3, 5.6, 0.62), (1.7, 2.2, 0.3), quilt, bevel=0.15, name="mattress")
    box((-2.3, 5.3, 0.79), (1.8, 1.6, 0.09), quilt, bevel=0.3, name="cover")
    ball((-2.3, 6.4, 0.9), (0.5, 0.26, 0.13), hide("pillow", (0.38, 0.34, 0.26)))
    box((-2.3, 6.75, 1.0), (1.9, 0.1, 1.5), wood(), name="headboard")
    for sx in (-1, 1):
        for y in (4.6, 6.65):
            rod((-2.3 + sx * 0.9, y, 0.3), (-2.3 + sx * 0.9, y, 1.25), 0.05, wood())
            ball((-2.3 + sx * 0.9, y, 1.28), 0.08, wood())
    # Thirteen dead candles and one nightlight that is always lit.
    box((-0.9, 6.4, 0.62), (0.5, 0.45, 0.6), wood())
    ball((-0.9, 6.35, 1.02), 0.09, mat("nightlight", (1, 0.55, 0.2), emit=4, grime=0, bump_strength=0))
    lamp((-0.9, 6.15, 1.1), (-0.5, 4, 0.8), 12, (1, 0.5, 0.2), size=0.2)
    curtain(-4.45, -3.3, 2.85, 3.7, seed=1)
    curtain(3.3, 4.45, 2.85, 3.7, seed=2)
    tv_camera(-3.1, 1.7, turn=math.pi - 0.5)
    fresnel(3.2, 1.9, 2.3, (0.4, 5, 1.2), 300)
    fresnel(-1.5, 3.3, 3.2, (0, 5.2, 1), 170, (0.75, 0.85, 1), stand=False)
    fresnel(1.6, 3.3, 3.2, (0, 5, 1), 0, on=False, stand=False)
    lamp((0.4, 1.2, 3.5), (0, 5.5, 1.2), 60, (0.6, 0.75, 0.9), size=1.5)
    cables([[(3.2, 1.9, 0.02), (2.2, 1.3, 0.02), (0.9, 1.9, 0.02), (-0.4, 1.2, 0.02)], [(-3.1, 1.7, 0.02), (-2, 1.2, 0.02), (-0.5, 2.1, 0.02)]])
    litter(8.5, 2.9, 40, 1)
    camera((-0.6, 0.25, 3.25), (0, 5.2, 1.15), lens=25)
    return {"odette": put("odette", (-1.1, 4.4, 0.32), 0.1), "wallace": put("wallace", (1.75, 4.5, 0.32), -0.15),
            "barnaby": put("barnaby", (0.3, 5.1, 0.32), -0.02),
            # Pippin counts in front of the bedside table, only when the stage is empty.
            "pippin": put("pippin", (0.1, 5.95, 0.32), 0.05)}


def cam_1B():
    """Studio Floor: cameras, empty folding chairs and dead lights."""
    room("1B", 9, 9, 3.8, wall_mat("studio", (0.1, 0.1, 0.1)), paint("studio_floor", (0.07, 0.065, 0.06)))
    seat = paint("seat", (0.2, 0.06, 0.05))
    rng = random.Random(4)
    for r in range(3):
        for c in range(4):
            x, y, t = -3.6 + c * 0.75 + rng.uniform(-.1, .1), 5.2 + r * 1.0, rng.uniform(-.4, .4) + math.pi * 0.5
            box((x, y, 0.46), (0.42, 0.42, 0.04), seat, rot=(0, 0, t))
            box((x - 0.2, y, 0.78), (0.04, 0.42, 0.34), seat, rot=(0, 0.12, 0))
            for a in (-1, 1):
                for b in (-1, 1):
                    rod((x + a * 0.18, y + b * 0.18, 0.45), (x + a * 0.22, y + b * 0.2, 0), 0.011, iron())
    tv_camera(2.9, 5.6, turn=0.9, number=2)
    tv_camera(-0.4, 7.7, turn=-0.4, number=3)
    doorway(0.7, 9)
    doorway(3.1, 9)
    poster(-1.2, 8.95, 2.0)
    curtain(-4.4, -2.1, 8.75, 3.6, (0.05, 0.06, 0.11), seed=5)
    fresnel(3.7, 2.9, 2.2, (0.8, 5.5, 0.8), 260)
    fresnel(-3.8, 3.4, 2.1, (0, 0, 0), 0, on=False)
    strip_light(-1.5, 6.5, 3.7, energy=28)
    lamp((-1.6, 1.6, 3.2), (0.8, 5.2, 1.3), 75, (0.62, 0.75, 0.72), size=0.8)
    cables([[(2.9, 5.6, 0.02), (1.8, 4.2, 0.02), (0.2, 4.9, 0.02), (-1.2, 3.3, 0.02)], [(-0.4, 7.7, 0.02), (0.7, 6.2, 0.02), (0.1, 5, 0.02), (1.5, 3.2, 0.02)]])
    litter(8.5, 8.5, 80, 2)
    camera((-3.6, 0.3, 3.3), (0.6, 5.5, 0.9), lens=25)
    return {"odette": put("odette", (0.8, 6.3, 0), -0.5), "wallace": put("wallace", (1.2, 4.9, 0), -0.6), "barnaby": put("barnaby", (0.5, 4.3, 0), -0.55),
            "pippin": put("pippin", (-0.75, 6.4, 0), -0.25)} # At the end of the folding chairs.


def cam_2():
    """Prop Store: shelves, crates and set pieces."""
    room("2", 6, 6, 3, wall_mat("brick", (0.2, 0.12, 0.085)), paint("concrete", (0.13, 0.125, 0.115)))
    rng = random.Random(6)
    for y in (2.6, 4.4):
        for z in (0.5, 1.15, 1.8, 2.4):
            box((-2.6, y, z), (0.6, 1.7, 0.04), wood())
            for k in range(5):
                yy, s = y - 0.65 + k * 0.32, rng.uniform(.1, .24)
                kind = rng.random()
                col = rng.choice([("toy_red", (0.3, 0.05, 0.04)), ("toy_blue", (0.05, 0.1, 0.2)), ("toy_yel", (0.38, 0.27, 0.06)), ("toy_grn", (0.07, 0.15, 0.08))])
                if kind < 0.4:
                    ball((-2.5, yy, z + s * 0.55), s * 0.5, paint(*col))
                elif kind < 0.8:
                    box((-2.5, yy, z + s / 2), (s, s * 0.9, s), paint(*col), rot=(0, 0, rng.uniform(0, 1)))
                else:
                    rod((-2.5, yy, z + 0.02), (-2.5, yy, z + 0.3), 0.07, paint(*col), r2=0.02)
        for yy in (y - 0.85, y + 0.85):
            rod((-2.32, yy, 0), (-2.32, yy, 2.7), 0.02, iron())
    for c in ((1.9, 5.2, 0, 0.85, 0.1), (2.4, 4.2, 0, 0.7, -0.2), (1.95, 5.2, 0.85, 0.6, 0.4), (0.95, 5.4, 0, 0.6, 0.0)):
        crate(*c)
    # A painted plywood cloud and a giant clock face leaning on the wall.
    for dx, dz, r in ((0, 0.5, 0.42), (0.45, 0.45, 0.32), (-0.45, 0.42, 0.3)):
        rod((-0.6 + dx, 5.8, dz), (-0.6 + dx, 5.84, dz), r, paint("cloud", (0.4, 0.39, 0.33)), verts=40)
    rod((0.3, 5.86, 1.95), (0.3, 5.92, 1.95), 0.5, paper(), verts=48)
    rod((0.3, 5.85, 1.95), (0.3, 5.85, 2.3), 0.015, iron())
    rod((0.3, 5.85, 1.95), (0.52, 5.85, 1.85), 0.02, iron())
    strip_light(0.4, 3.0, 2.92, energy=34, along_y=True)
    lamp((2.7, 1.2, 2.6), (0.4, 4.6, 0.5), 26, (1, 0.7, 0.4), size=0.3)
    litter(5.6, 5.6, 50, 3)
    camera((2.6, 0.3, 2.7), (-0.4, 4.4, 0.85), lens=25)
    # Pippin peeks out from behind the stacked crates.
    return {"odette": put("odette", (-0.5, 4.3, 0), 0.5), "pippin": put("pippin", (1.1, 4.45, 0), 0.5)}


def cam_3():
    """Playroom Set: blocks, a toy chest and a ball pit gone stale."""
    room("3", 6.5, 6, 3.1, paint("play_wall", (0.3, 0.25, 0.12)), paint("play_floor", (0.12, 0.17, 0.16)))
    rng = random.Random(8)
    colors = [("toy_red", (0.3, 0.05, 0.04)), ("toy_blue", (0.05, 0.1, 0.2)), ("toy_yel", (0.38, 0.27, 0.06)), ("toy_grn", (0.07, 0.15, 0.08))]
    box((0, 5.96, 0.75), (6.5, 0.03, 1.3), paint("wainscot", (0.12, 0.19, 0.22)), bevel=0)
    for k in range(13):
        ball((-3 + k * 0.5, 5.95, 1.42), (0.1, 0.02, 0.1), paint(*colors[k % 4]))
    # Toy chest.
    box((-2, 5.2, 0.35), (1.3, 0.7, 0.7), paint("toy_blue", (0.05, 0.1, 0.2)), bevel=0.03)
    box((-2, 5.5, 0.98), (1.32, 0.07, 0.72), paint("toy_blue", (0.05, 0.1, 0.2)), rot=(-0.25, 0, 0), bevel=0.03)
    # Ball pit.
    for s in (-1, 1):
        box((1.9 + s * 1.05, 4.7, 0.25), (0.14, 1.9, 0.5), paint("toy_red", (0.3, 0.05, 0.04)), bevel=0.2)
    for y in (3.75, 5.65):
        box((1.9, y, 0.25), (2.2, 0.14, 0.5), paint("toy_red", (0.3, 0.05, 0.04)), bevel=0.2)
    for _ in range(330):
        ball((1.9 + rng.uniform(-.95, .95), 4.7 + rng.uniform(-.85, .85), rng.uniform(.12, .42)), 0.065, paint(*rng.choice(colors)))
    for _ in range(26):
        s = rng.choice((0.14, 0.18, 0.22))
        box((rng.uniform(-2.9, 0.6), rng.uniform(1.8, 4.4), s / 2), (s, s, s), paint(*rng.choice(colors)), rot=(0, 0, rng.uniform(0, 1.5)), bevel=0.08)
    for k in range(3):
        box((-0.55 + k * 0.03, 5.3, 0.15 + k * 0.28), (0.28, 0.28, 0.28), paint(*colors[k]), rot=(0, 0, k * 0.5), bevel=0.08)
    fresnel(-2.9, 2.3, 2.2, (-0.2, 4.4, 0.5), 190)
    strip_light(1.2, 3.6, 3.02, energy=26)
    litter(6, 5.5, 25, 5)
    camera((2.8, 0.3, 2.75), (-0.2, 4.3, 0.6), lens=25)
    return {"pippin": put("pippin", (-0.5, 3.9, 0), 0.6)}


# The 3D jobs stretch the halls so the rooms off them fit side by side, and open their side doors.
HALL_LEN = 10
HALL_DOORS = True


def hallway(cam_id, mirror, end_door=True, seed=0):
    """Long staff corridor. mirror = -1 swaps left and right."""
    w, d = 2.9, HALL_LEN
    room(cam_id, w, d, 2.7, wall_mat("hall", (0.2, 0.2, 0.145)), paint("lino", (0.13, 0.115, 0.085)), pipe=-mirror)
    for s in (-1, 1):
        box((s * (w / 2 - 0.012), d / 2, 0.55), (0.02, d, 1.0), paint("hall_lower", (0.1, 0.135, 0.115)), bevel=0)
        box((s * (w / 2 - 0.02), d / 2, 1.07), (0.03, d, 0.05), wood(), bevel=0)
    if end_door:
        doorway(0, d)
    poster(-mirror * (w / 2 - 0.004), 3.5, 1.65, turn=-mirror * -math.pi / 2, w=0.85)
    for k, y in enumerate((2.6, 7.6) if HALL_DOORS else ()):
        x = mirror * (w / 2 - 0.03)
        box((x, y, 1.02), (0.05, 0.95, 2.04), paint("hall_door", (0.17, 0.1, 0.06)))
        ball((x - mirror * 0.05, y - 0.36, 1.0), 0.035, mat("brass", (0.5, 0.32, 0.09), rough=0.3, metal=1, grime=0.7))
    rng = random.Random(seed)
    for k in range(5):
        x0 = rng.uniform(-1, 1)
        y0 = 2 + k * 1.7
        wire([(x0, y0, 2.68), (x0 + .1, y0 + .2, 2.2 + rng.uniform(-.2, .2)), (x0 + .3, y0 + .5, 2.68)], None, (0.02, 0.02, 0.022), 0.01)
    litter(w, d, 45, seed)
    camera((mirror * 1.05, 0.25, 2.42), (-mirror * 0.15, 5.5, 0.95), lens=24)


def cam_4A():
    """West Hall."""
    hallway("4A", -1, seed=11)
    strip_light(0, 4.6, 2.64, energy=24, along_y=True)
    strip_light(0, 8.6, 2.64, energy=10, color=(1, 0.7, 0.4), along_y=True)
    crate(0.95, 6.9, 0, 0.6, 0.2)
    return {"odette": put("odette", (0.1, 5.0, 0), -0.15), "barnaby": put("barnaby", (0.05, 6.1, 0), -0.08),
            "pippin": put("pippin", (0.55, 7.75, 0), -0.25)} # Behind the crate.


def cam_7A():
    """East Hall."""
    hallway("7A", 1, seed=17)
    strip_light(0, 4.4, 2.64, energy=20, color=(1, 0.75, 0.45), along_y=True)
    strip_light(0, 8.8, 2.64, energy=9, along_y=True)
    rod((-1.05, 6.4, 0), (-1.05, 6.4, 0.5), 0.2, iron(), r2=0.24)
    rod((-1.05, 6.4, 0.3), (-0.95, 6.75, 1.5), 0.015, wood())
    return {"wallace": put("wallace", (0.1, 5.0, 0), 0.1),
            "pippin": put("pippin", (0.45, 9.1, 0), 0.05)} # In the dark of the far doorway.


def corner(cam_id, mirror, seed):
    """Tight corner just outside the booth."""
    room(cam_id, 3.2, 4.2, 2.7, wall_mat("hall", (0.2, 0.2, 0.145)), paint("lino", (0.13, 0.115, 0.085)), pipe=-mirror)
    box((0, 4.18, 0.55), (3.2, 0.02, 1.0), paint("hall_lower", (0.1, 0.135, 0.115)), bevel=0)
    poster(-mirror * 0.8, 4.16, 1.75, w=0.75)
    # Fuse cabinet, conduit and a mop sink.
    box((mirror * 0.75, 4.08, 1.6), (0.55, 0.18, 0.75), iron())
    for k in range(3):
        rod((mirror * (0.6 + k * 0.14), 4.1, 1.95), (mirror * (0.6 + k * 0.14), 4.1, 2.7), 0.018, iron())
    cables([[(mirror * 0.7, 4.0, 1.3), (mirror * 0.9, 3.9, 0.6), (mirror * 1.2, 3.3, 0.03), (mirror * 0.3, 2.5, 0.02)]])
    lamp((-mirror * 0.9, 0.3, 2.3), (0, 3.2, 0.9), 7, (0.75, 0.8, 0.7), size=0.6)
    litter(3, 4, 30, seed)
    camera((mirror * 1.3, 0.2, 2.45), (-mirror * 0.15, 3.4, 1.1), lens=22)


def cam_4B():
    """West Corner."""
    corner("4B", -1, 21)
    lamp((0.3, 2.3, 2.6), (0, 3, 0), 22, (0.8, 0.95, 0.8), size=0.4)
    return {"odette": put("odette", (0.1, 2.75, 0), -0.35), "barnaby": put("barnaby", (0.0, 2.7, 0), -0.4),
            "pippin": put("pippin", (0.7, 3.15, 0), -0.5)}


def cam_7B():
    """East Corner."""
    corner("7B", 1, 23)
    lamp((-0.3, 2.2, 2.6), (0, 3, 0), 20, (1, 0.75, 0.45), size=0.4)
    return {"wallace": put("wallace", (-0.1, 3.0, 0), 0.35),
            "pippin": put("pippin", (-0.7, 3.15, 0), 0.5)}


def cam_5():
    """Wardrobe: racks of hanging costumes and bare dress forms."""
    room("5", 6, 6, 3, wall_mat("wardrobe", (0.17, 0.13, 0.13)), paint("boards", (0.14, 0.09, 0.055)))
    rng = random.Random(31)
    colors = ((0.2, 0.03, 0.03), (0.05, 0.07, 0.13), (0.26, 0.2, 0.08), (0.08, 0.12, 0.08), (0.24, 0.22, 0.17), (0.1, 0.05, 0.1))
    for x0, y in ((-1.8, 5.4), (0.6, 5.4)):
        rod((x0, y, 1.95), (x0 + 2.2, y, 1.95), 0.02, iron())
        for x in (x0, x0 + 2.2):
            rod((x, y, 0), (x, y, 1.95), 0.02, iron())
        for k in range(11):
            x = x0 + 0.12 + k * 0.19
            ob = curtain(-0.28, 0.28, 0, 1.82, rng.choice(colors), seed=k + int(y), z0=rng.uniform(.4, .9))
            ob.location = (x, y, 0)
            ob.rotation_euler.z = math.pi / 2 + rng.uniform(-.25, .25)
    cloth = bbb_props.linen()
    for x, y in ((-2.4, 3.7), (1.75, 4.2), (-0.6, 4.75)) if DRESS_FORMS else ():
        bbb_props.dress_form(x, y, cloth, turn=x * 0.4)
    # Cracked make-up mirror with one working bulb.
    box((2.9, 3.2, 1.5), (0.05, 1.1, 0.9), mat("mirror", (0.25, 0.27, 0.26), rough=0.12, metal=1, grime=0.7, scale=3, bump_strength=0.02))
    box((2.65, 3.2, 0.8), (0.5, 1.3, 0.05), wood())
    for k in range(6):
        ball((2.86, 2.6 + k * 0.24, 2.03), 0.045, mat("bulb_on" if k == 4 else "bulb_off", (1, 0.65, 0.3) if k == 4 else (0.2, 0.18, 0.14), emit=8 if k == 4 else 0, rough=0.2, bump_strength=0))
    lamp((2.6, 3.5, 2.0), (0, 4.6, 0.9), 30, (1, 0.62, 0.3), size=0.15)
    strip_light(-0.8, 3.2, 2.92, energy=22)
    # One weak pool of light on the corner where the Understudy gets left.
    lamp((-1.5, 4.3, 2.7), (-2.5, 5.4, 0.4), 16, (0.85, 0.85, 0.7), size=0.3)
    litter(5.6, 5.6, 35, 7)
    camera((2.2, 0.8, 2.55), (-0.65, 4.4, 0.95), lens=25)
    return {"odette": put("odette", (0.3, 4.2, 0), 0.4), "pippin": put("pippin", (0.75, 4.6, 0), 0.45), "understudy": put("understudy", (-2.5, 5.45, 0), 0.75)}


def abandon(avoid=()):
    """What was left behind on the last room's floor. avoid: (x, y, radius)."""
    x0, x1, y0, y1, seed = FLOOR
    return bbb_mess.scatter(x0, x1, y0, y1, seed, avoid)


PIPPIN_FIRST = ("cam_2", "cam_3", "cam_5") # Where Pippin hid when the litter was first laid.


def _messy(build):
    """A room as built, then left in a hurry. Nothing is dropped where the cast stand."""
    def wrapped():
        cast = build()
        # Pippin's later hiding places are left out, so the litter of rooms already
        # rendered stays where it was; check_pippin.py makes sure none lands on him.
        abandon([(ob.location.x, ob.location.y, 0.65) for name, ob in cast.items()
                 if name != "pippin" or build.__name__ in PIPPIN_FIRST])
        return cast
    wrapped.__name__ = build.__name__
    return wrapped


ROOMS = {key: _messy(build) for key, build in (
    ("1A", cam_1A), ("1B", cam_1B), ("2", cam_2), ("3", cam_3), ("4A", cam_4A), ("4B", cam_4B),
    ("5", cam_5), ("7A", cam_7A), ("7B", cam_7B))}


def line_ups(cam_id, cast):
    """Every set of characters the rules allow on this camera, in game order.
    ONLY, when set, keeps the line-ups with that character in them."""
    names = [n for n in ("odette", "wallace", "barnaby", "pippin", "understudy") if n in cast]
    if cam_id != "1A":
        sets = [[]] + [[n] for n in names]
    else:
        # The stage holds any of the others together; Pippin hides there only alone.
        others = [n for n in names if n != "pippin"]
        sets = [[n for i, n in enumerate(others) if bits >> i & 1] for bits in range(2 ** len(others))]
        sets += [["pippin"]] if "pippin" in names else []
    return [s for s in sets if ONLY is None or ONLY in s]


ONLY = None


# --- The control booth ------------------------------------------------------

BOOTH_SIZE = (1920, 720)
# The booth is seen as a half-circle panorama: straight ahead is the middle of
# the picture, and each side wall, with its door, is at one end.
BOOTH_LON, BOOTH_LAT = (-90.0, 90.0), (-38.0, 29.5)
BOOTH_EYE = (0.0, 0.0, 1.45)
WALL_X = 2.2 # Middle of each side wall.
DOOR_Y, DOOR_W, DOOR_H, WALL_Y = 1.0, 1.3, 2.35, 3.4
PANEL_Y = 2.05 # The door and light buttons, on the side wall toward the desk.


def side(s, along, inward, z):
    """A point on side wall s (-1 left, 1 right): along it (y), in from its middle, and up."""
    return (s * (WALL_X - inward), along, z)


def booth_pixel(scene, point):
    """Where a point lands in the panorama, in pixels."""
    import math
    cam = scene.camera
    d = cam.matrix_world.inverted() @ Vector(point)
    lon = math.degrees(math.atan2(d.x, -d.z))
    lat = math.degrees(math.atan2(d.y, math.hypot(d.x, d.z)))
    u = (lon - BOOTH_LON[0]) / (BOOTH_LON[1] - BOOTH_LON[0])
    v = (lat - BOOTH_LAT[0]) / (BOOTH_LAT[1] - BOOTH_LAT[0])
    return u * BOOTH_SIZE[0], (1 - v) * BOOTH_SIZE[1]


def booth():
    """The player's seat. Returns everything that changes between states."""
    scene = fresh_scene("BOOTH")
    scene.render.resolution_x, scene.render.resolution_y = BOOTH_SIZE
    wall = wall_mat("booth", (0.19, 0.175, 0.12))
    hall = wall_mat("hall", (0.2, 0.2, 0.145))
    floor = paint("carpet", (0.07, 0.05, 0.04))
    near, far = DOOR_Y - DOOR_W / 2, DOOR_Y + DOOR_W / 2
    back = -1.2
    box((0, 1.5, -0.05), (9, 10, 0.1), floor, bevel=0, name="floor")
    box((0, 1.1, 2.85), (9, 5.2, 0.1), wall_mat("ceiling", (0.12, 0.115, 0.095)), bevel=0, name="ceiling")
    box((0, back, 1.4), (9, 0.1, 2.8), wall, bevel=0)
    for s in (-1, 1):
        # Side wall with the doorway in it.
        box(side(s, (back + near) / 2, 0, 1.4), (0.14, near - back, 2.8), wall, bevel=0)
        box(side(s, (far + WALL_Y) / 2, 0, 1.4), (0.14, WALL_Y - far, 2.8), wall, bevel=0)
        box(side(s, DOOR_Y, 0, (DOOR_H + 2.8) / 2), (0.14, DOOR_W, 2.8 - DOOR_H), wall, bevel=0)
        for e in (near, far):
            box(side(s, e, 0.06, DOOR_H / 2), (0.16, 0.1, DOOR_H), iron())
        box(side(s, DOOR_Y, 0.06, DOOR_H + 0.05), (0.16, DOOR_W + 0.1, 0.12), iron())
        # The corner room on the other side of the door.
        box((s * 4.3, 0.9, 1.4), (0.1, 4.2, 2.8), hall, bevel=0)
        for y in (back + 0.05, 3.0):
            box((s * 3.25, y, 1.4), (2.1, 0.1, 2.8), hall, bevel=0)
        box((s * 3.25, 0.9, 2.83), (2.2, 4.3, 0.1), hall, bevel=0)
        box((s * 4.22, 1.6, 0.08), (0.04, 2.6, 0.16), wood(), bevel=0)
    # Back wall, with a long window onto the dark studio.
    box((0, WALL_Y, 0.6), (WALL_X * 2, 0.14, 1.2), wall, bevel=0)
    box((0, WALL_Y, 2.55), (WALL_X * 2, 0.14, 0.5), wall, bevel=0)
    for s in (-1, 1):
        box((s * (1.55 + WALL_X) / 2, WALL_Y, 1.75), (WALL_X - 1.55, 0.14, 1.1), wall, bevel=0)
        box((s * (WALL_X - 0.02), 1.1, 0.08), (0.04, 4.6, 0.16), wood(), bevel=0)
    box((0, WALL_Y + 0.1, 1.75), (3.1, 0.02, 1.2), mat("booth_glass", (0.006, 0.009, 0.011), rough=0.06, grime=0.4, scale=3, bump_strength=0.02), bevel=0)
    for x in (-1.5, -0.5, 0.5, 1.5):
        box((x, WALL_Y - 0.07, 1.75), (0.05, 0.06, 1.16), iron())
    for z in (1.18, 2.32):
        box((0, WALL_Y - 0.07, z), (3.05, 0.1, 0.06), iron())

    # Desk with a mixing console, dead monitors and the night watchman's clutter.
    box((0, 2.15, 0.74), (3.3, 0.95, 0.06), wood())
    for x in (-1.5, 1.5):
        box((x, 2.2, 0.36), (0.08, 0.8, 0.72), wood())
    box((0, 2.52, 0.4), (3.0, 0.04, 0.66), wood())
    panel = paint("console", (0.13, 0.125, 0.11))
    box((0, 2.1, 0.83), (1.5, 0.62, 0.1), panel, rot=(0.16, 0, 0))
    rng = random.Random(40)
    for i in range(22):
        x = -0.68 + i * 0.065
        box((x, 1.95 + rng.uniform(0, .14), 0.872), (0.03, 0.02, 0.025), paint("fader", (0.4, 0.37, 0.28)), bevel=0.1)
        for j in range(3):
            y = 2.16 + j * 0.07
            rod((x, y, 0.88 + j * 0.011), (x, y, 0.91 + j * 0.011), 0.014, rng.choice((iron(), paint("knob_r", (0.3, 0.04, 0.03)), paint("knob_k", (0.03, 0.03, 0.03)))))
    # Three old all-in-one computers; the left one still shows its last screen of text.
    for i, (x, width, turn) in enumerate(((-1.15, 0.4, 0.22), (1.1, 0.42, -0.2), (0.0, 0.32, 0.0))):
        z = 0.77
        if i == 2: # Up on a riser behind the console.
            box((0, 2.43, 0.86), (0.42, 0.36, 0.18), wood())
            z = 0.95
        bbb_props.computer(x, 2.2, z, width, live=i == 0, turn=turn)
    lamp((-1.15, 2.15, 1.0), (-1.1, 0.5, 0.8), 2.5, (0.45, 1, 0.6), size=0.3)
    rod((0.78, 1.85, 0.77), (0.78, 1.85, 0.87), 0.042, paint("mug", (0.35, 0.3, 0.2)))
    ring((0.83, 1.85, 0.82), 0.028, 0.007, paint("mug", (0.35, 0.3, 0.2)), rot=(math.pi / 2, 0, 0))
    for k in range(7):
        box((-0.95 + rng.uniform(-.15, .15), 1.9 + rng.uniform(-.08, .08), 0.772 + k * 0.002), (0.21, 0.29, 0.002), paper(), rot=(0, 0, rng.uniform(-.6, .6)), bevel=0)
    # Desk phone.
    box((1.25, 1.88, 0.8), (0.2, 0.19, 0.06), paint("phone", (0.2, 0.04, 0.03)), bevel=0.15)
    rod((1.14, 1.9, 0.87), (1.36, 1.9, 0.87), 0.022, paint("phone", (0.2, 0.04, 0.03)))
    for x in (1.14, 1.36):
        ball((x, 1.88, 0.86), 0.034, paint("phone", (0.2, 0.04, 0.03)))
    # The cast poster, taped up on the right wall between the buttons and the back corner.
    cast_poster(*side(1, 2.69, 0.074, 1.6), w=0.93, turn=-math.pi / 2)
    # Reel-to-reel rack, hanging wires, poster.
    box((-1.4, 3.1, 0.75), (0.4, 0.45, 1.5), iron())
    for z in (0.95, 1.3):
        ring((-1.4, 2.86, z), 0.11, 0.018, paint("reel", (0.3, 0.28, 0.22)), rot=(math.pi / 2, 0, 0))
        rod((-1.4, 2.86, z), (-1.4, 2.84, z), 0.04, iron())
    for k in range(6):
        x = rng.uniform(-1.6, 1.6)
        wire([(x, 3.2, 2.8), (x + .15, 3.1, 2.5 - rng.uniform(0, .18)), (x + .4, 3.2, 2.8)], None, (0.02, 0.02, 0.022), 0.009)
    cables([[(-1.5, 1.6, 0.02), (-2.2, 2.1, 0.02), (-2.0, 3.0, 0.05)]])
    litter(4.0, 3, 24, 41)

    # A single tired ceiling lamp.
    rod((0, 1.9, 2.8), (0, 1.9, 2.5), 0.008, iron())
    rod((0, 1.9, 2.38), (0, 1.9, 2.5), 0.2, paint("shade", (0.1, 0.12, 0.09)), r2=0.05)
    ball((0, 1.9, 2.37), 0.045, mat("booth_bulb", (1, 0.7, 0.35), emit=12, grime=0, bump_strength=0))
    main = [lamp((0, 1.9, 2.3), (0, 2.2, 0), 26, (1, 0.72, 0.4), size=0.25), lamp((0, -0.6, 2.2), (0, 3.4, 1.2), 14, (0.65, 0.75, 0.65), size=2)]

    for ob in main:
        ob.visible_glossy = False

    sides = {}
    for key, s, who in (("L", -1, "odette"), ("R", 1, "wallace")):
        # Riveted door with a wired-glass window, so a lit visitor still shows.
        door = []
        steel = paint("blast_door", (0.15, 0.14, 0.1))
        door.append(box(side(s, DOOR_Y, 0, 0.65), (0.07, DOOR_W, 1.3), steel))
        door.append(box(side(s, DOOR_Y, 0, 2.2), (0.07, DOOR_W, 0.3), steel))
        for e in (-1, 1):
            door.append(box(side(s, DOOR_Y + e * 0.53, 0, 1.68), (0.07, 0.24, 0.8), steel))
            for k in range(8):
                door.append(ball(side(s, DOOR_Y + e * 0.58, 0.04, 0.15 + k * 0.29), 0.016, iron()))
        for k in range(4):
            y = DOOR_Y - 0.4 + k * 0.267
            door.append(rod(side(s, y, 0, 1.3), side(s, y, 0, 2.06), 0.005, iron()))
        for k in range(8):
            door.append(box(side(s, DOOR_Y - 0.56 + k * 0.16, 0.04, 0.18), (0.01, 0.08, 0.2), paint("hazard", (0.4, 0.28, 0.04)), rot=(0.6, 0, 0), bevel=0))
        # The door light hangs just outside, over the doorway.
        light = [lamp(side(s, DOOR_Y - 0.35, -0.3, 2.55), side(s, DOOR_Y, -1.0, 1.2), 60, (1, 0.85, 0.55), size=0.3)]
        box(side(s, DOOR_Y, -0.12, 2.5), (0.1, 0.24, 0.08), iron(), name="lamp_case")
        # Button panel beside the door, on the side nearer the desk.
        box(side(s, PANEL_Y, 0.1, 1.77), (0.06, 0.26, 0.56), iron(), name="panel")
        on, off = {}, {}
        for what, z, color in (("door", 1.9, (1, 0.12, 0.04)), ("light", 1.64, (1, 0.7, 0.25))):
            on[what] = rod(side(s, PANEL_Y, 0.13, z), side(s, PANEL_Y, 0.17, z), 0.075, mat("btn_on_" + what, color, emit=2.5, grime=0, bump_strength=0))
            off[what] = rod(side(s, PANEL_Y, 0.13, z), side(s, PANEL_Y, 0.18, z), 0.075, mat("btn_off_" + what, [c * 0.13 for c in color], rough=0.35))
        # Just past the doorway, turned to face the player.
        x, y, _ = side(s, DOOR_Y, -(0.7 if who == "odette" else 1.05), 0)
        visitor = put(who, (x, y, 0), math.atan2(-x, y - BOOTH_EYE[1]))
        crate(s * 1.75, 2.95, 0, 0.55)
        ux, uy = (-1.72 if s < 0 else 1.84), 2.95
        under = put("understudy", (ux, uy, 0.55), math.atan2(-ux, uy) * 0.8)
        sides[key] = {"door": door, "light": light, "on": on, "off": off, "visitor": visitor, "under": under}
    # Kept clear: the doorways, so the doors still close on bare floor.
    bbb_mess.scatter(-2.0, 2.0, 0.4, 3.25, 41, [(s * 2.0, DOOR_Y, 0.75) for s in (-1, 1)])
    # The booth floor is mostly desk, so some of it was left where it shows.
    m = bbb_mess
    m.place(m.pippin_plush, -1.47, 2.08, 0.77, 0.8, seed=3)  # On the desk end, clear of the screens (and of the doorway, where the 3D studio clears clutter).
    m.place(m.party_hat, 1.5, 2.2, 0.77, 1.0, seed=4)
    m.place(m.backpack, -1.9, 2.25, 0.0, -1.2, seed=7)          # Floor, between desk and wall.
    m.place(m.costume, 1.92, 2.2, 0.0, 0.3, seed=8)
    m.place(m.glove, 1.85, 1.55, 0.0, 2.2, seed=9)
    m.place(m.spill_papers, -1.85, 1.6, 0.0, 0.0, seed=10)
    cam = camera(BOOTH_EYE, (BOOTH_EYE[0], 10, BOOTH_EYE[2]))
    cam.data.type = "PANO"
    cam.data.panorama_type = "EQUIRECTANGULAR"
    cam.data.longitude_min, cam.data.longitude_max = (math.radians(a) for a in BOOTH_LON)
    cam.data.latitude_min, cam.data.latitude_max = (math.radians(a) for a in BOOTH_LAT)
    return scene, sides, main


def booth_state(sides, main, key, door, light, visitor=False, under=False, dark=False):
    s = sides[key]
    for ob in s["door"]:
        ob.hide_render = not door
    for ob in s["light"]:
        ob.hide_render = not light
    for what, value in (("door", door), ("light", light)):
        s["on"][what].hide_render = dark or not value
        s["off"][what].hide_render = not dark and value
    s["visitor"].hide_render = not visitor
    s["under"].hide_render = not under
    for ob in main:
        ob.hide_render = dark
