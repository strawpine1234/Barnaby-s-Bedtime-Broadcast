"""The title screen: sitting on the studio floor in front of an old television.

Run make_title_art.ps1 first. Writes assets/title/dark.png (television off),
lit.png (its glow on everything), host.png (lit, with someone behind it),
tapes_dark/tapes_lit.png (the rack full, for cropping tapes out of) and
spots.json (where the screen, books, tape slots and recorder are, in pixels).
The television leans back to face the camera squarely, so its screen is a true
rectangle that the game can draw on.
"""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import json
import math
import random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_rooms
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_rooms):
    importlib.reload(module)
from bbb_lib import ball, box, camera, empty, lamp, mat, ring, rod

SAMPLES = globals().get("SAMPLES", 160)
OUT = r"C:\Users\antho\Desktop\FNAF Fangame\assets\title"
EYE = Vector((0, 0.9, 1.2))
PITCH = math.radians(21)
FAR = 1.82        # Eye to television glass.
UP = 0.135        # How far above the middle of the picture the screen sits.
SCREEN = (0.76, 0.57)


def image_mat(kind, rough=0.8):
    m = bpy.data.materials.new("title_" + kind)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(ROOT + rf"\textures\{kind}.png", check_existing=True)
    tex.image.reload()
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def sheet(w, h, z, material, parent):
    mesh = bpy.data.meshes.new("cover")
    mesh.from_pydata([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new()
    for loop, uv in zip(mesh.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        layer.data[loop.index].uv = uv
    mesh.materials.append(material)
    ob = bpy.data.objects.new("cover", mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def book(w, h, thick, color, loc, rot, art=None, seed=0):
    """A hardback lying on its back. Its origin is the middle of its underside."""
    rng = random.Random(seed)
    e = empty("book")
    cloth = mat("book_%d_%d" % (color[0] * 999, color[2] * 999), color, rough=0.8, grime=0.6, scale=9)
    for z in (0.004, thick - 0.004):
        box((0, 0, z), (w, h, 0.008), cloth, e, "board", bevel=0.003)
    box((-w / 2 + 0.004, 0, thick / 2), (0.008, h, thick), cloth, e, "spine", bevel=0.003)
    n = 9
    for k in range(n):
        z = 0.008 + (thick - 0.016) * (k + 0.5) / n
        box((0.002 + rng.uniform(-0.002, 0.002), rng.uniform(-0.002, 0.002), z),
            (w - 0.022, h - 0.02, (thick - 0.016) / n * 0.86), bbb_rooms.paper(), e, "pages", bevel=0)
    if art:
        sheet(w * 0.995, h * 0.995, thick + 0.0006, image_mat(art), e)
    e.location, e.rotation_euler = loc, rot
    bpy.context.view_layer.update()
    return e


def television():
    """Front face at y = 0 facing -y, middle of the glass at the origin."""
    e = empty("tv")
    w, h = SCREEN
    shell = mat("tv_wood", (0.12, 0.06, 0.028), rough=0.45, grime=0.6, scale=7)
    black = mat("tv_black", (0.018, 0.017, 0.016), rough=0.4, grime=0.35, scale=9)
    trim = mat("tv_trim", (0.3, 0.27, 0.2), rough=0.35, metal=0.8, grime=0.6, scale=14)
    rim, side = 0.05, 0.13
    x0, x1 = -w / 2 - rim, w / 2 + rim + side
    z0, z1 = -h / 2 - rim - 0.02, h / 2 + rim
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    # Moulded frame around the glass, sunk a little behind the cabinet's edge.
    for s in (-1, 1):
        box((s * (w / 2 + rim / 2), 0.0, 0), (rim, 0.09, h + 2 * rim), black, e, "rim", bevel=0.012)
        box((0, 0.001, s * (h / 2 + rim / 2)), (w + 2 * rim, 0.09, rim), black, e, "rim", bevel=0.012)
    glass = box((0, 0.03, 0), (w + 0.01, 0.02, h + 0.01), mat("tv_glass", (0.004, 0.005, 0.006), rough=0.12, grime=0.1, bump_strength=0), e, "glass", bevel=0)
    # Cabinet: four boards, then a deep back.
    for s, z in ((-1, z0 - 0.012), (1, z1 + 0.012)):
        box((cx, 0.17, z), (x1 - x0 + 0.05, 0.46, 0.026), shell, e, "board", bevel=0.006)
    for x in (x0 - 0.012, x1 + 0.012):
        box((x, 0.17, cz), (0.026, 0.46, z1 - z0 + 0.04), shell, e, "board", bevel=0.006)
    box((cx, 0.24, cz), (x1 - x0, 0.3, z1 - z0), black, e, "body", bevel=0.01)
    box((cx, 0.5, cz - 0.03), ((x1 - x0) * 0.7, 0.26, (z1 - z0) * 0.7), black, e, "tube", bevel=0.05)
    box((0, 0.01, z0 + 0.011), (w + 2 * rim, 0.07, 0.022), trim, e, "strip", bevel=0.004)
    # Dials and speaker slats.
    px = w / 2 + rim + side / 2
    box((px, 0.01, cz), (side - 0.004, 0.07, z1 - z0 - 0.004), mat("tv_panel", (0.06, 0.05, 0.04), rough=0.5, grime=0.6, scale=12), e, "panel", bevel=0.005)
    for k, z in enumerate((h / 2 - 0.04, h / 2 - 0.19)):
        rod((px, -0.026, z), (px, -0.034, z), 0.05, trim, e)
        rod((px, -0.03, z), (px, -0.062, z), 0.034, black, e, 0.03)
        box((px, -0.066, z), (0.012, 0.016, 0.066), trim, e, "grip", rot=(0, 0.5 + k * 1.3, 0), bevel=0.003)
    for k in range(9):
        box((px, -0.028, h / 2 - 0.3 - k * 0.026), (side - 0.05, 0.008, 0.011), black, e, "slat", bevel=0.002)
    # Rabbit ears, one bent.
    top = z1 + 0.025
    ball((cx - 0.05, 0.2, top + 0.01), (0.06, 0.05, 0.03), black, e)
    rod((cx - 0.06, 0.2, top + 0.02), (cx - 0.42, 0.24, top + 0.5), 0.004, trim, e)
    rod((cx - 0.04, 0.2, top + 0.02), (cx + 0.13, 0.18, top + 0.2), 0.004, trim, e)
    rod((cx + 0.13, 0.18, top + 0.2), (cx + 0.34, 0.16, top + 0.23), 0.0035, trim, e)
    return e, glass, (x0 - 0.025, x1 + 0.025, z0 - 0.025)


def pixel(scene, point):
    v = world_to_camera_view(scene, scene.camera, point)
    return [round(v.x * 1280, 1), round((1 - v.y) * 720, 1)]


bbb_rooms.character_collections()
floor = mat("title_boards", (0.085, 0.055, 0.035), rough=0.6, grime=0.8, scale=3)
scene = bbb_rooms.room("TITLE", 5.4, 5.6, 3.2, bbb_rooms.wall_mat(), floor)
for k in range(26): # Gaps between floorboards.
    box((-2.6 + k * 0.21, 2.8, 0.0005), (0.006, 5.6, 0.001), mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0), bevel=0)
bbb_lib.cycles_scene(scene, SAMPLES)

cam = camera(EYE, EYE + Vector((0, math.cos(PITCH), -math.sin(PITCH))), 34)
ahead = Vector((0, math.cos(PITCH), -math.sin(PITCH)))
above = Vector((0, math.sin(PITCH), math.cos(PITCH)))

tv, glass, (tx0, tx1, tz0) = television()
tv.rotation_euler = (-PITCH, 0, 0)
tv.location = EYE + ahead * FAR + above * UP + Vector((-0.05, 0, 0))
bpy.context.view_layer.update()
M = tv.matrix_world.copy()

# Everything the player can click stands in the same leaning plane as the
# television, so it faces the camera squarely and the game can crop and draw it.
def at_tv(p):
    return M @ Vector(p)


def furniture(name):
    return empty(name)  # Built at the origin; stood in the set's plane once it is made.


wood = bbb_rooms.wood()
edge = bbb_rooms.paint("slat", (0.2, 0.13, 0.07))
black = mat("vcr_black", (0.022, 0.021, 0.022), rough=0.38, grime=0.4, scale=11)
steel = mat("vcr_steel", (0.2, 0.2, 0.19), rough=0.34, metal=0.8, grime=0.5, scale=14)
void = mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0)
green = mat("vcr_green", (0.1, 0.9, 0.45), rough=0.5, bump_strength=0)
bsdf = next(n for n in green.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Emission Color"].default_value = (0.1, 0.9, 0.45, 1)
bsdf.inputs["Emission Strength"].default_value = 1.6
colors = [(0.12, 0.1, 0.04), (0.1, 0.03, 0.03), (0.04, 0.07, 0.05)]
FLOOR = -0.70  # Where the floor is, in the television's own height.

# The video recorder the television sits on.
vcr = furniture("vcr")
VX, VW, VH = 0.065, 0.70, 0.12
top = tz0 - 0.002
mid = top - VH / 2
box((VX, 0.17, mid), (VW, 0.34, VH), black, vcr, "vcr", bevel=0.008)
box((VX, -0.002, mid + 0.047), (VW - 0.02, 0.006, 0.006), steel, vcr, "trim", bevel=0.001)
MOUTH = (VX - 0.11, mid - 0.004, 0.33, 0.054)  # x, z, width, height
box((MOUTH[0], -0.003, MOUTH[1]), (MOUTH[2], 0.004, MOUTH[3]), void, vcr, "mouth", bevel=0.002)
for s in (-1, 1):
    box((MOUTH[0], -0.007, MOUTH[1] + s * (MOUTH[3] / 2 + 0.003)), (MOUTH[2] + 0.014, 0.008, 0.006), steel, vcr, "lip", bevel=0.0015)
box((VX + 0.2, -0.004, mid + 0.012), (0.12, 0.004, 0.03), void, vcr, "window", bevel=0.001)
for k, dx in enumerate((-0.033, -0.015, 0.015, 0.033)):  # 12:00, blinking forever.
    box((VX + 0.2 + dx, -0.007, mid + 0.012), (0.009, 0.001, 0.017), green, vcr, "digit", bevel=0)
for s in (-1, 1):
    box((VX + 0.2, -0.007, mid + 0.012 + s * 0.005), (0.003, 0.001, 0.003), green, vcr, "dot", bevel=0)
for k in range(5):
    box((VX + 0.145 + k * 0.034, -0.007, mid - 0.033), (0.025, 0.01, 0.014), steel, vcr, "key", bevel=0.002)
# A low stand under it.
under = top - VH
box((VX, 0.17, under - 0.013), (0.78, 0.4, 0.022), wood, vcr, "stand", bevel=0.005)
for s in (-1, 1):
    box((VX + s * 0.35, 0.03, (under + FLOOR) / 2 - 0.012), (0.045, 0.045, under - FLOOR - 0.025), edge, vcr, "leg", bevel=0.006)
box((VX, 0.17, FLOOR + 0.06), (0.74, 0.34, 0.018), edge, vcr, "lower", bevel=0.004)
for k in range(3):
    book(0.24, 0.17, 0.024, colors[k], at_tv((VX - 0.12, 0.12, FLOOR + 0.071 + k * 0.0255)), (-PITCH, 0, 0.12 * k - 0.1), seed=k)

# The bookshelf: four books lying flat, spines out, each a button.
shelf = furniture("shelf")
SX, SW, SPITCH, STOP = -0.693, 0.438, 0.122, -0.135
BH = 0.088
for s in (-1, 1):
    box((SX + s * (SW / 2 - 0.009), 0.07, (STOP + FLOOR) / 2), (0.018, 0.18, STOP - FLOOR), wood, shelf, "side", bevel=0.004)
box((SX, 0.158, STOP - 2 * SPITCH), (SW, 0.012, 4 * SPITCH), edge, shelf, "back", bevel=0.002)
for k in range(5):
    box((SX, 0.07, STOP - k * SPITCH), (SW, 0.18, 0.014), wood, shelf, "board", bevel=0.004)
spots = {}
for k, (name, color, w, dx) in enumerate((("settings", (0.11, 0.017, 0.014), 0.386, -0.004),
                                          ("fullscreen", (0.014, 0.05, 0.074), 0.372, 0.006),
                                          ("art", (0.025, 0.058, 0.019), 0.392, 0.0),
                                          ("credits", (0.052, 0.022, 0.074), 0.364, -0.008))):
    cx, cz = SX + dx, STOP - (k + 1) * SPITCH + 0.007 + BH / 2
    cloth = mat("spine_cloth_" + name, color, rough=0.8, grime=0.6, scale=9)
    box((cx, 0.075, cz), (w, 0.14, BH), cloth, shelf, "book", bevel=0.006)
    face = sheet(w - 0.008, BH - 0.006, 0.0, image_mat("spine_" + name), shelf)
    face.location, face.rotation_euler = (cx, 0.0035, cz), (math.radians(90), 0, 0)
    corners = [at_tv((cx + sx * w / 2, 0.003, cz + sz * BH / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    spots[name] = spots[name + "_book"] = corners

# The tape rack: four slots, one above another.
rack = furniture("rack")
RX, RW, PITCH_Z, RTOP = 0.815, 0.34, 0.122, -0.135
TW, TH = 0.292, 0.074
for s in (-1, 1):
    box((RX + s * (RW / 2 - 0.009), 0.07, (RTOP + FLOOR) / 2), (0.018, 0.17, RTOP - FLOOR), wood, rack, "side", bevel=0.004)
box((RX, 0.15, RTOP - 2 * PITCH_Z), (RW, 0.012, 4 * PITCH_Z), void, rack, "back", bevel=0.002)
for k in range(5):
    box((RX, 0.07, RTOP - k * PITCH_Z), (RW, 0.17, 0.014), wood, rack, "board", bevel=0.004)

shell = mat("tape_shell", (0.02, 0.02, 0.022), rough=0.4, grime=0.5, scale=15)
card = mat("tape_card", (0.55, 0.5, 0.36), rough=0.8, grime=0.55, scale=18)
red = mat("tape_red", (0.28, 0.05, 0.035), rough=0.7, grime=0.5, scale=18)
tapes = []
for k in range(4):
    cz = RTOP - k * PITCH_Z - 0.007 - TH / 2
    parts = [box((RX, 0.06, cz), (TW, 0.13, TH), shell, rack, "cassette", bevel=0.004),
             box((RX, -0.0065, cz), (TW - 0.05, 0.002, TH - 0.022), card, rack, "card", bevel=0),
             box((RX, -0.008, cz + TH / 2 - 0.017), (TW - 0.05, 0.001, 0.007), red, rack, "stripe", bevel=0)]
    tapes += parts
    spots["slot%d" % (k + 1)] = [at_tv((RX + sx * TW / 2, -0.008, cz + sz * TH / 2))
                                 for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
spots["mouth"] = [at_tv((MOUTH[0] + sx * MOUTH[2] / 2, -0.008, MOUTH[1] + sz * MOUTH[3] / 2))
                  for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
spots["vcr"] = [at_tv((VX + sx * VW / 2, -0.004, mid + sz * VH / 2))
                for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
for e in (vcr, shelf, rack):
    e.location, e.rotation_euler = tv.location, tv.rotation_euler
bpy.context.view_layer.update()

# Around it: tapes, blocks, loose pages, cables, and the set behind.
rng = random.Random(8)
tape = mat("tape_shell", (0.02, 0.02, 0.022), rough=0.4, grime=0.5, scale=15)
label = bbb_rooms.paper()
for x, y, turn, lift in ((-0.22, 1.62, 0.3, 0), (-0.17, 1.66, -0.5, 0.026), (0.2, 1.56, 2.0, 0), (1.15, 1.7, 0.7, 0), (-1.2, 1.9, 0.2, 0)):
    box((x, y, 0.0135 + lift), (0.19, 0.105, 0.025), tape, rot=(0, 0, turn), bevel=0.003, name="tape")
    box((x, y, 0.0265 + lift), (0.11, 0.05, 0.001), label, rot=(0, 0, turn), bevel=0, name="label")
for x, y, c in ((0.03, 1.72, (0.2, 0.05, 0.03)), (0.11, 1.75, (0.2, 0.14, 0.03)), (-1.02, 1.72, (0.04, 0.09, 0.14))):
    box((x, y, 0.03), (0.06, 0.06, 0.06), bbb_rooms.paint("block_%d" % (c[2] * 999), c), rot=(0, 0, rng.uniform(0, 1.5)), bevel=0.006, name="block")
for _ in range(26):
    x, y = rng.uniform(-1.7, 1.7), rng.uniform(1.2, 2.6)
    box((x, y, 0.003), (0.16, 0.21, 0.001), label, rot=(0, 0, rng.uniform(0, 3)), bevel=0, name="sheet")
for _ in range(60):
    s = rng.uniform(0.006, 0.025)
    box((rng.uniform(-2, 2), rng.uniform(1.2, 3.5), s * 0.4), (s * 1.5, s, s * 0.8), bbb_rooms.wall_mat("rubble", (0.25, 0.23, 0.18)),
        rot=(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 3)), bevel=0.1, name="rubble")
bbb_rooms.cables([
    [(0.75, 2.9, 0.3), (0.95, 2.6, 0.02), (1.3, 2.2, 0.015), (1.1, 1.5, 0.015), (1.6, 1.0, 0.015)],
    [(-0.4, 3.1, 0.2), (-0.95, 2.7, 0.02), (-1.5, 2.3, 0.015), (-1.35, 1.6, 0.015), (-2.1, 1.2, 0.015)],
], 0.009)
bbb_rooms.curtain(-2.6, -0.5, 4.9, 3.0, seed=3)
bbb_rooms.curtain(0.75, 2.6, 4.9, 3.0, seed=5)
bbb_rooms.crate(-1.95, 3.7, 0, 0.62, 0.3)
bbb_rooms.crate(1.75, 3.3, 0, 0.55, -0.2)
iron = bbb_rooms.iron()
for a in (0.5, 2.6, 4.7): # A studio camera on its tripod, still pointed this way.
    rod((1.45, 4.1, 1.15), (1.45 + 0.42 * math.cos(a), 4.1 + 0.42 * math.sin(a), 0.0), 0.018, iron)
box((1.45, 4.1, 1.32), (0.26, 0.5, 0.3), iron, rot=(0, 0, 0.25), name="camera")
rod((1.4, 3.84, 1.32), (1.35, 3.68, 1.32), 0.07, tape)

host = bbb_rooms.put("barnaby", (-0.98, 3.95, 0), 0.12)
bbb_pose.strike("1A", "barnaby", host)

# The night: a little cold light from high windows behind the curtain line.
night = [
    lamp((0.3, 4.6, 3.1), (0.0, 3.4, 0.0), 22, (0.5, 0.68, 1.0), 0.5),
    lamp((2.3, 1.0, 2.9), (0.4, 2.2, 0.2), 4, (0.5, 0.68, 1.0), 0.5),
]
# The glow, thrown from just in front of the glass.
at = M @ Vector((0, -0.05, 0))
glow = lamp(at, at - ahead, 26.0, (0.62, 0.8, 1.0), SCREEN[0])
glow.data.shape = "RECTANGLE"
glow.data.size_y = SCREEN[1]
glow.visible_camera = False
glow.visible_glossy = False
# What spills down the front of the cabinet onto the books and floor.
spill = lamp(at - ahead * 0.8 + above * 0.3, M @ Vector((0, 0.0, -0.5)), 17.0, (0.66, 0.82, 1.0), 0.6)
spill.visible_camera = False
spill.visible_glossy = False
# Enough of him to see, only where the glow leaks over the top.
rim = lamp((-1.9, 2.6, 2.4), (-0.98, 3.95, 0.5), 70.0, (0.6, 0.78, 0.95), 0.2)

w, h = SCREEN
corners = [M @ Vector((sx * w / 2, -0.0, sz * h / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
spots["screen"] = corners
bpy.context.view_layer.update()
spots = {name: [pixel(scene, p) for p in points] for name, points in spots.items()}

with bbb_lib.cycles_gpu():
    for name, on, who, full in (("dark", False, False, False), ("lit", True, False, False), ("host", True, True, False),
                                ("tapes_dark", False, False, True), ("tapes_lit", True, False, True)):
        for ob in tapes:
            ob.hide_render = not full
        for ob in (glow, spill):
            ob.hide_render = not on
        host.hide_render = rim.hide_render = not who
        bbb_lib.render(OUT + rf"\{name}.png")
with open(OUT + r"\spots.json", "w", encoding="utf8") as f:
    json.dump(spots, f, indent=1)
result = {"spots": str(spots)}
