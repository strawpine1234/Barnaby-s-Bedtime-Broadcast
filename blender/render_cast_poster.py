"""The show's cast poster: the four hosts as they were on day one, lined up on a party stage.

blender -b --factory-startup --python render_cast_poster.py   (PREVIEW=1 for a quick, half-size look)
Writes blender/preview/cast_poster_render.png; tools/make_cast_poster.py --photo puts the title on it.
The Understudy never aired, so it is not on the poster.
"""
import math
import os
import random
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
for module in (bbb_lib, bbb_cast, bbb_pose):
    importlib.reload(module)
from bbb_lib import ball, box, camera, fresh_scene, lamp, mat, rod

PREVIEW = bool(os.environ.get("PREVIEW"))
SOLO = os.environ.get("SOLO") # SOLO=barnaby: that host alone, for his own poster.
OUT = os.path.join(ROOT, "preview", (f"{SOLO}_poster_render" if SOLO else "cast_poster_render") + ("_preview.png" if PREVIEW else ".png"))

scene = fresh_scene("POSTER")
scene.render.resolution_x, scene.render.resolution_y = 1600, 2260
bbb_lib.FRESH = True # Brand new: no rips, no grime, no bare metal.


def glow(name, color, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def gloss(name, color, rough=0.25, coat=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Coat Weight"].default_value = coat
    return m


def checker(name, a, b, scale):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.3
    bsdf.inputs["Coat Weight"].default_value = 0.4
    coord = nt.nodes.new("ShaderNodeNewGeometry") # World position: square tiles whatever the box's scale.
    tex = nt.nodes.new("ShaderNodeTexChecker")
    tex.inputs["Color1"].default_value = (*a, 1)
    tex.inputs["Color2"].default_value = (*b, 1)
    tex.inputs["Scale"].default_value = scale
    nt.links.new(coord.outputs["Position"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def mural():
    """The painted night sky on the back wall, brightest at the horizon."""
    m = bpy.data.materials.new("poster_mural")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (0.2, 0.08, 0.32, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 1.0, (0.015, 0.02, 0.09, 1)
    remap = nt.nodes.new("ShaderNodeMapRange")
    remap.inputs[1].default_value, remap.inputs[2].default_value = -0.5, 0.5
    nt.links.new(sep.outputs["Z"], remap.inputs[0])
    nt.links.new(remap.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.25
    return m


# --- The set: a party stage with a painted bedtime sky ------------------------

WALL_Y = 1.5
box((0, WALL_Y + 0.1, 2.8), (9, 0.2, 5.6), mural(), bevel=0)
box((0, WALL_Y - 0.02, 0.55), (9, 0.06, 1.1), checker("poster_tiles", (0.9, 0.88, 0.82), (0.02, 0.02, 0.025), 4.5), bevel=0)
trim = gloss("poster_trim", (0.75, 0.52, 0.1), rough=0.25, coat=0.5)
box((0, WALL_Y - 0.06, 1.12), (9, 0.08, 0.07), trim, bevel=0.01)
rng = random.Random(8)
star = glow("poster_star", (1.0, 0.9, 0.55), 8)
for i in range(140):
    x, z = rng.uniform(-3.2, 3.2), rng.uniform(1.3, 5.4)
    ball((x, WALL_Y - 0.01, z), rng.uniform(0.008, 0.026), star)
moon = glow("poster_moon", (1.0, 0.82, 0.42), 4)
crescent = rod((1.25, WALL_Y, 2.55), (1.25, WALL_Y - 0.06, 2.55), 0.36, moon, verts=64)
bite = rod((1.42, WALL_Y + 0.1, 2.66), (1.42, WALL_Y - 0.2, 2.66), 0.32, None, verts=64)
bite.hide_render = bite.hide_viewport = True
cut = crescent.modifiers.new("bite", "BOOLEAN")
cut.operation, cut.object = "DIFFERENCE", bite
# Puffy cloud props hung against the wall, like a child's picture of the sky.
cloud = gloss("poster_cloud", (0.85, 0.87, 0.95), rough=0.45, coat=0.2)
for cx, cz, k in ((-1.45, 2.05, 1.0), (-0.55, 2.55, 0.8), (1.55, 1.75, 0.9), (0.55, 2.9, 0.6), (-1.7, 1.3, 0.7)):
    for j in range(7):
        ball((cx + (j - 3) * 0.13 * k, WALL_Y - 0.12, cz + math.sin(j * 1.7) * 0.05 * k + (0.06 * k if j in (2, 3, 4) else 0)),
             (0.16 * k, 0.1, 0.13 * k) if j % 2 else (0.13 * k, 0.1, 0.16 * k), cloud)
# Star garland across the stage.
for i in range(15):
    t = i / 14
    x = -2.0 + t * 4.0
    z = 3.25 - math.sin(t * math.pi) * 0.3
    colour = ((1.0, 0.3, 0.45), (0.25, 0.6, 1.0), (1.0, 0.78, 0.1), (0.4, 0.85, 0.35))[i % 4]
    ball((x, WALL_Y - 0.3, z - 0.09), (0.07, 0.02, 0.07), gloss("poster_flag_%d" % (i % 4), colour, 0.3, 0.5))
# The stage: glossy boards and a red skirt with footlights along the edge.
boards = mat("poster_boards", (0.42, 0.2, 0.08), rough=0.3, grime=0.15, scale=3, bump_strength=0.05)
for k in range(14):
    box((-3.25 + k * 0.5, 0.0, -0.05), (0.49, 4.2, 0.1), boards, bevel=0.004)
skirt = gloss("poster_skirt", (0.4, 0.03, 0.06), rough=0.5, coat=0.2)
box((0, -2.12, -0.3), (9, 0.08, 0.5), skirt, bevel=0)
box((0, -2.12, -0.06), (9, 0.11, 0.05), trim, bevel=0.01)
bulb = glow("poster_bulb", (1.0, 0.85, 0.5), 25)
for i in range(13):
    ball((-1.8 + i * 0.3, -2.12, -0.12), (0.045, 0.03, 0.03), bulb)

# --- The cast, fresh out of the workshop: standing in a row, stiff, ready for the show

LOOKS = {"wallace": (0.32, 0.27, 0.22), "barnaby": (0.04, 0.036, 0.038), "odette": (0.36, 0.3, 0.2), "pippin": (0.3, 0.2, 0.13)}
# name: (x, y, turn, arms (forward, out, bend) left and right, head (nod, 0, turn))
PLACE = {
    "barnaby": (0.0, 0.3, 0.0, ((0.0, 0.0, 0.0), (0.55, 0.2, 0.9)), (0.12, 0, 0.0)),
    "wallace": (-0.95, 0.05, 0.28, ((0.25, 0.15, 0.3), (0.35, 0.15, 0.5)), (0.08, 0, -0.08)),
    "odette": (0.98, 0.02, -0.3, ((0.3, 0.15, 0.5), (0.3, 0.15, 0.5)), (0.05, 0, 0.12)),
    "pippin": (0.5, -0.65, -0.12, ((0.25, 0.5, 0.9), (0.25, 0.5, 0.9)), (0.18, 0, -0.06)),
}
# The jaws are built hanging open; swing each up until the lower teeth meet the upper.
CLOSE = {"barnaby": 0.4, "wallace": 0.36, "pippin": 0.3}
for name, (x, y, turn, arms, head) in PLACE.items():
    if SOLO and name != SOLO:
        continue
    bbb_cast.GLOVE = LOOKS[name]
    root = bbb_pose.rig(bbb_cast.CAST[name]())
    objects = scene.objects
    for side, s, (forward, out, bend) in (("l", -1, arms[0]), ("r", 1, arms[1])):
        if f"{name}_arm_{side}" in objects:
            objects[f"{name}_arm_{side}"].rotation_euler = (-forward, -s * out, 0)
            objects[f"{name}_fore_{side}"].rotation_euler = (-bend, 0, 0)
    if f"{name}_head" in objects:
        objects[f"{name}_head"].rotation_euler = head
    if f"{name}_jaw" in objects:
        objects[f"{name}_jaw"].rotation_euler = (-CLOSE.get(name, 0.0), 0, 0)
    if name == "wallace":
        # With his mouth shut the lower jaw comes forward: bring the tusks out in front of it, and tuck the jaw in a little.
        for ob in list(scene.objects):
            if ob.type == "MESH" and any(m and m.name.endswith("tusk") for m in ob.data.materials):
                ob.location.y -= 0.1
        objects["wallace_jaw"].scale.y = 0.88
    if name == "odette": # The wings are the arms: the padded limbs under them would poke through.
        for ob in list(root.children_recursive):
            if ob.get("arm_part"):
                ob.hide_render = True
    root.location = (0, 0.1, 0) if SOLO and SOLO != "barnaby" else (x, y, 0)
    root.rotation_euler.z = turn

# --- Lights: a warm stage key, coloured rims from behind, spots on each host ----

DIM = 0.7 # Every lamp 30% down from the first version.
_lamp = lamp


def lamp(loc, target, energy, *args, **kwargs):
    return _lamp(loc, target, energy * DIM, *args, **kwargs)


lamp((-2.4, -5.0, 4.4), (0, 0, 1.3), 420, (1, 0.88, 0.72), size=3)
lamp((2.8, -4.0, 2.2), (0, 0, 1.2), 140, (0.8, 0.88, 1.0), size=2.5)
lamp((-2.2, 1.2, 3.0), (-0.6, 0, 1.4), 260, (1.0, 0.35, 0.65), size=1)
lamp((2.2, 1.2, 3.0), (0.6, 0, 1.4), 260, (0.35, 0.6, 1.0), size=1)
for x, y in ((-0.95, 0.05), (0.0, 0.3), (0.98, 0.02), (0.5, -0.65)):
    lamp((x * 0.6, y - 2.5, 4.5), (x, y, 1.0), 260, (1, 0.95, 0.85), size=0.3, kind="SPOT")
lamp((0, -1.2, -0.05), (0, 0, 0.8), 60, (1, 0.8, 0.5), size=3) # Footlight glow from below.
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.025, 1)
# A long lens, low and level: the cast fills the lower three quarters; the top is left for the title.
camera((0, -12.0, 1.2), (0, 0, 1.6), lens=88)
if SOLO == "barnaby": # Closer, head and shoulders under the name.
    scene.camera.data.lens = 150
elif SOLO: # Framed on the host: head below the name, most of the body showing.
    from mathutils import Vector
    bpy.context.view_layer.update()
    mine = [ob.matrix_world @ Vector(c) for ob in root.children_recursive if ob.type == "MESH" and not ob.hide_render for c in ob.bound_box]
    top = max(p.z for p in mine)
    width = max(p.x for p in mine) - min(p.x for p in mine)
    seen = max(top * {"pippin": 1.5, "odette": 1.15}.get(SOLO, 1.3), width * 1.41 / 0.92)
    scene.camera.data.lens = 12.0 * 36 / seen
    aim = top + 0.24 * seen - seen / 2
    scene.camera.location.z = aim
    scene.camera.rotation_euler = (math.pi / 2, 0, 0)

with bbb_lib.cycles_gpu():
    bbb_lib.cycles_scene(scene, 48 if PREVIEW else 320)
    scene.render.resolution_percentage = 50 if PREVIEW else 100
    try:
        scene.view_settings.look = "AgX - Punchy" # Strong colour, like a printed poster.
    except TypeError:
        pass
    bbb_lib.render(OUT)
result = {"out": OUT}
