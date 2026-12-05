"""The studio's larger things: the stage set's framing, fuse cabinet, toy chest,
vent hood, generator, fuse board, transmitter and the wardrobe's hanging clothes.

Those under an empty named set_* or set2_* are baked in a sharp texture of their own
by export_pantry3d.
"""
import math
import random

import bpy

from bbb_cast import hide
from bbb_goods import words
from bbb_lib import _finish, ball, box, empty, mat, ring, rod
from bbb_shelf import _star, cut

HALF = math.pi / 2
FRONT = (HALF, 0, 0) # Turns a ring's axis to face along y.


def _m(key, color, rough=0.7, metal=0.0, grime=0.65, scale=10, bump=0.2):
    return mat("fix_" + key, color, rough=rough, metal=metal, grime=grime, scale=scale, bump_strength=bump)


def steel():
    return _m("steel", (0.2, 0.2, 0.19), 0.45, 0.85)


def black():
    return _m("black", (0.025, 0.023, 0.022), 0.55, grime=0.3)


def brass():
    return _m("brass", (0.45, 0.3, 0.08), 0.35, 0.9)


def porcelain():
    return _m("porcelain", (0.48, 0.45, 0.36), 0.25)


def timber():
    return _m("timber", (0.22, 0.12, 0.055), 0.7, scale=16, bump=0.35)


def rust():
    return _m("rust", (0.2, 0.085, 0.035), 0.75, 0.4, scale=22, bump=0.5)


def cream():
    return _m("cream", (0.46, 0.4, 0.26))


def red():
    return _m("red", (0.34, 0.045, 0.035))


def yellow():
    return _m("yellow", (0.5, 0.34, 0.03))


def keep(child, parent):
    """Hang child from parent without moving it."""
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def text(s, size, material, x, y, z, parent):
    """Lettering on a face that looks along -y."""
    holder = empty("fix_text")
    words(s, size, material, holder)
    holder.location = (x, y, z)
    holder.rotation_euler.z = -HALF
    keep(holder, parent)


def flat(points, x, y, z, material, parent, thick=0.004):
    """A shape cut from sheet, points (across, up), facing -y."""
    ob = cut(points, thick, material, None)
    ob.rotation_euler.z = -HALF
    ob.location = (x, y, z)
    keep(ob, parent)


def pipe(points, r, material, parent):
    for a, b in zip(points, points[1:]):
        rod(a, b, r, material, parent, verts=16)
    for p in points[1:-1]:
        ball(p, r * 1.05, material, parent)


def warning(x, y, z, size, parent):
    """A yellow triangle with a lightning bolt."""
    for pts, material, out in (([(-0.5, -0.4), (0.5, -0.4), (0, 0.5)], yellow(), 0.0),
                               ([(0.06, 0.28), (-0.12, -0.04), (0.0, -0.02), (-0.07, -0.32), (0.14, 0.05), (0.02, 0.03)],
                                black(), 0.004)):
        flat([(p[0] * size, p[1] * size) for p in pts], x, y - out, z, material, parent, 0.003)


# --- The Bedroom Stage's set ------------------------------------------------

def set_framing(wall_material):
    """Closes the painted flat in: returns to the back wall, a header to the ceiling,
    timber posts and rails, so nothing is left standing on its own."""
    e = empty("fix_set_frame")
    for s in (-1, 1):
        box((s * 3.63, 7.2, 1.9), (0.06, 0.6, 3.8), wall_material, e, bevel=0)
        box((s * 3.63, 6.85, 1.9), (0.14, 0.12, 3.8), timber(), e, bevel=0.008)
        for z in (0.9, 2.1, 3.0): # Bolted corner plates.
            box((s * 3.63, 6.786, z), (0.09, 0.008, 0.16), steel(), e, bevel=0)
            for dz in (-0.055, 0.055):
                ball((s * 3.63, 6.78, z + dz), 0.014, steel(), e)
    box((0, 6.9, 3.55), (7.2, 0.06, 0.5), wall_material, e, bevel=0)
    for z in (3.3, 3.755):
        box((0, 6.84, z), (7.26, 0.08, 0.09), timber(), e, bevel=0.008)
    for k in range(25): # A scalloped valance along the top.
        ball((-3.5 + k * 0.292, 6.855, 3.25), (0.14, 0.015, 0.1), _m("valance", (0.3, 0.05, 0.05), 0.9), e)


# --- The corner rooms' fuse cabinet ------------------------------------------

def fuse_cabinet(mirror):
    """Steel cabinet, its door hanging open on rows of screw fuses and a main switch."""
    e = empty("set_fusebox")
    x, back, z = mirror * 0.75, 4.18, 1.6
    shell = _m("cab", (0.17, 0.19, 0.18), 0.5, 0.5)
    box((x, back - 0.015, z), (0.55, 0.03, 0.75), shell, e, bevel=0.004)
    for s in (-1, 1):
        box((x + s * 0.265, back - 0.09, z), (0.02, 0.18, 0.75), shell, e, bevel=0.004)
        box((x, back - 0.09, z + s * 0.365), (0.51, 0.18, 0.02), shell, e, bevel=0.004)
    face = back - 0.034
    box((x, face, z), (0.5, 0.008, 0.7), _m("cab_inner", (0.36, 0.33, 0.25)), e, bevel=0)
    for row, dz in enumerate((0.19, 0.02)):
        for k in range(4):
            fx = x - 0.165 + k * 0.11
            box((fx, face - 0.01, z + dz), (0.085, 0.014, 0.13), porcelain(), e, bevel=0.006)
            rod((fx, face - 0.015, z + dz), (fx, face - 0.055, z + dz), 0.03, brass(), e)
            ring((fx, face - 0.038, z + dz), 0.03, 0.004, brass(), e, rot=FRONT)
            if not (row == 1 and k == 2): # One socket left empty.
                rod((fx, face - 0.055, z + dz), (fx, face - 0.072, z + dz), 0.024, porcelain(), e)
                ball((fx, face - 0.073, z + dz), (0.012, 0.004, 0.012), black(), e)
            box((fx, face - 0.019, z + dz - 0.082), (0.06, 0.003, 0.022), cream(), e, bevel=0)
            text(str(row * 4 + k + 1), 0.02, black(), fx, face - 0.022, z + dz - 0.082, e)
    box((x - 0.07, face - 0.02, z - 0.21), (0.16, 0.035, 0.17), black(), e, bevel=0.008)
    pipe([(x - 0.11, face - 0.04, z - 0.18), (x - 0.11, face - 0.085, z - 0.215), (x - 0.03, face - 0.085, z - 0.215),
          (x - 0.03, face - 0.04, z - 0.18)], 0.008, steel(), e)
    rod((x - 0.12, face - 0.085, z - 0.215), (x - 0.02, face - 0.085, z - 0.215), 0.017, red(), e)
    text("MAIN", 0.028, cream(), x - 0.07, face - 0.039, z - 0.27, e)
    for k, c in enumerate(((0.35, 0.04, 0.03), (0.05, 0.1, 0.35), (0.45, 0.3, 0.04))): # Wiring.
        wx = x + 0.07 + k * 0.045
        pipe([(wx, face - 0.01, z - 0.07), (wx, face - 0.03, z - 0.2), (x + 0.1 + k * 0.02, face - 0.01, z - 0.33)], 0.007,
             _m("wire%d" % k, c, 0.5), e)
    # The door, swung out on its hinges.
    door = empty("fix_door")
    box((-mirror * 0.275, 0, 0), (0.55, 0.018, 0.75), shell, door, bevel=0.006)
    box((-mirror * 0.275, -0.011, 0), (0.47, 0.006, 0.66), _m("cab_lining", (0.4, 0.36, 0.25)), door, bevel=0)
    text("FUSES", 0.06, black(), -mirror * 0.275, -0.016, 0.22, door)
    for k in range(5): # The circuit list, long unreadable.
        box((-mirror * 0.275, -0.015, 0.08 - k * 0.05), (0.32 - (k % 2) * 0.07, 0.002, 0.01), black(), door, bevel=0)
    warning(-mirror * 0.275, -0.016, -0.22, 0.17, door)
    for dz in (-0.25, 0.25):
        rod((0, 0, dz - 0.05), (0, 0, dz + 0.05), 0.014, steel(), door)
    door.location = (x + mirror * 0.285, back - 0.19, z)
    door.rotation_euler.z = mirror * 1.75
    keep_moved = door
    bpy.context.view_layer.update()
    keep(keep_moved, e)
    for k in range(3):
        cx = mirror * (0.6 + k * 0.14)
        rod((cx, 4.1, 1.97), (cx, 4.1, 2.7), 0.018, steel(), e)
        rod((cx, 4.1, 1.97), (cx, 4.1, 2.02), 0.027, steel(), e)
        for cz in (2.2, 2.52):
            box((cx, 4.14, cz), (0.07, 0.08, 0.022), steel(), e, bevel=0.003)


# --- The toy chest ------------------------------------------------------------

def toy_chest(x, y):
    """A plank chest with iron corners, its lid thrown back on a jumble of toys."""
    e = empty("set_chest")
    paint = _m("chest_blue", (0.05, 0.12, 0.25))
    trim = _m("chest_trim", (0.45, 0.28, 0.05))
    w, d, h = 1.3, 0.7, 0.66
    box((x, y, 0.1), (w - 0.06, d - 0.06, 0.04), timber(), e)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ball((x + sx * (w / 2 - 0.09), y + sy * (d / 2 - 0.09), 0.05), 0.05, timber(), e)
    for k in range(3): # Three planks to a side, with a shadow line between.
        z = 0.1 + (h - 0.1) / 3 * (k + 0.5)
        ph = (h - 0.1) / 3 - 0.008
        for s in (-1, 1):
            box((x, y + s * (d / 2 - 0.02), z), (w, 0.04, ph), paint, e, bevel=0.008)
            box((x + s * (w / 2 - 0.02), y, z), (0.04, d - 0.08, ph), paint, e, bevel=0.008)
    front = y - d / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((x + sx * (w / 2 - 0.035), y + sy * (d / 2 - 0.003), (h + 0.1) / 2), (0.085, 0.014, h - 0.1), steel(), e, bevel=0.003)
            for z in (0.17, 0.37, 0.58):
                ball((x + sx * (w / 2 - 0.035), y + sy * (d / 2 + 0.006), z), 0.012, brass(), e)
        px = x + sx * (w / 2 + 0.012) # Rope handles.
        pipe([(px, y - 0.14, 0.47), (px + sx * 0.035, y - 0.08, 0.39), (px + sx * 0.035, y + 0.08, 0.39), (px, y + 0.14, 0.47)],
             0.017, _m("rope", (0.35, 0.25, 0.12), 0.95, scale=40, bump=0.8), e)
    for sy in (-1, 1):
        box((x, y + sy * (d / 2 - 0.02), h + 0.012), (w + 0.03, 0.06, 0.03), trim, e, bevel=0.008)
    for sx in (-1, 1):
        box((x + sx * (w / 2 - 0.02), y, h + 0.012), (0.06, d - 0.1, 0.03), trim, e, bevel=0.008)
    text("TOYS", 0.16, cream(), x, front - 0.002, 0.37, e)
    for sx in (-1, 1):
        flat(_star(0, 0, 0.09), x + sx * 0.37, front - 0.004, 0.37, trim, e, 0.006)
    box((x, front - 0.01, 0.58), (0.1, 0.016, 0.11), brass(), e, bevel=0.01)
    ball((x, front - 0.02, 0.565), (0.012, 0.006, 0.02), black(), e)
    # The lid: a shallow arch of slats, standing open behind.
    lid = empty("fix_lid")
    for k in range(6):
        u = (k + 0.5) / 6
        box((0, math.sin(u * math.pi) * 0.075, d * u), (w + 0.02, 0.035, d / 6 + 0.004), paint, lid, bevel=0.006)
    for sx in (-1, 0, 1):
        pts = [(sx * (w / 2 - 0.05), math.sin(k / 8 * math.pi) * 0.075 - 0.022, d * k / 8) for k in range(9)]
        pipe(pts, 0.012, steel(), lid)
    lid.location = (x, y + d / 2 - 0.02, h + 0.04)
    lid.rotation_euler.x = -0.22
    keep(lid, e)
    # What is still inside, heaped to just under the rim.
    rng = random.Random(23)
    toys = [_m("toy%d" % k, c, 0.6) for k, c in enumerate(((0.33, 0.05, 0.04), (0.06, 0.13, 0.28), (0.45, 0.3, 0.05),
                                                           (0.08, 0.2, 0.09), (0.36, 0.2, 0.28)))]
    box((x, y, 0.35), (w - 0.09, d - 0.09, 0.4), _m("chest_shadow", (0.035, 0.025, 0.02), 0.95), e, bevel=0)
    for k in range(21):
        at = (x - 0.48 + (k % 7) * 0.16 + rng.uniform(-0.02, 0.02), y - 0.18 + (k // 7) * 0.18 + rng.uniform(-0.02, 0.02),
              0.58 + rng.uniform(-0.01, 0.03))
        m = rng.choice(toys)
        kind = k % 4
        if kind == 0:
            ball(at, 0.07, m, e)
            ring(at, 0.0705, 0.008, cream(), e, rot=(rng.uniform(0, 1), rng.uniform(0, 1), 0))
        elif kind == 1:
            box(at, (0.1, 0.1, 0.1), m, e, rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3)), bevel=0.012)
        elif kind == 2:
            rod((at[0], at[1], at[2] - 0.02), (at[0] + rng.uniform(-0.05, 0.05), at[1], at[2] + 0.1), 0.05, m, e, r2=0.004)
        else:
            ring(at, 0.055, 0.018, m, e, rot=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0))


# --- The Supper Set's vent hood -----------------------------------------------

def _frustum(low, high, z0, z1, material, parent):
    """Four sloping sides from the rectangle low=(x0,x1,y0,y1) up to the rectangle high."""
    verts = [(x, y, z) for (x0, x1, y0, y1), z in ((low, z0), (high, z1))
             for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    faces = [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4, 5, 6, 7)]
    mesh = bpy.data.meshes.new("hood")
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("hood", mesh)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset = 0.012, 0.0
    return _finish(ob, material, parent, "hood", smooth=False)


def vent_hood(x=1.7):
    """A riveted sheet-metal canopy over the stove, with its filters and flue."""
    e = empty("set_hood")
    metal = _m("hood", (0.27, 0.27, 0.25), 0.38, 0.9, scale=6)
    _frustum((x - 0.76, x + 0.76, 5.34, 6.18), (x - 0.28, x + 0.28, 5.74, 6.18), 2.07, 2.52, metal, e)
    for y, depth in ((5.34, 0.03), (6.17, 0.025)):
        box((x, y, 2.03), (1.55, depth, 0.1), metal, e, bevel=0.006)
    for s in (-1, 1):
        box((x + s * 0.76, 5.76, 2.03), (0.03, 0.82, 0.1), metal, e, bevel=0.006)
    for k in range(9):
        ball((x - 0.68 + k * 0.17, 5.322, 2.03), 0.014, steel(), e)
    for s in (-1, 1): # Folded seams.
        rod((x + s * 0.76, 5.34, 2.075), (x + s * 0.28, 5.74, 2.525), 0.014, steel(), e)
    for k in range(3): # Grease filters underneath.
        fx = x - 0.48 + k * 0.48
        box((fx, 5.76, 2.065), (0.44, 0.72, 0.012), black(), e, bevel=0.002)
        for j in range(7):
            box((fx, 5.46 + j * 0.1, 2.052), (0.4, 0.035, 0.012), steel(), e, rot=(0.5, 0, 0), bevel=0)
    box((x, 5.96, 2.535), (0.6, 0.45, 0.03), metal, e, bevel=0.004)
    rod((x, 5.96, 2.54), (x, 5.96, 3.1), 0.17, metal, e)
    for z in (2.58, 2.82, 3.06):
        ring((x, 5.96, z), 0.173, 0.012, steel(), e)


# --- The generator ------------------------------------------------------------

def generator():
    """A skid-mounted diesel set: radiator, engine, alternator, tank and panel."""
    e = empty("set2_generator")
    green = _m("gen_green", (0.1, 0.2, 0.12), 0.55, 0.3, scale=7)
    dark = _m("gen_iron", (0.085, 0.08, 0.075), 0.5, 0.8, scale=18)
    y = 4.7
    for sy in (-1, 1): # Skid rails and cross members.
        box((-1.45, y + sy * 0.5, 0.09), (2.4, 0.12, 0.18), dark, e, bevel=0.01)
        for k in range(8):
            ball((-2.55 + k * 0.31, y + sy * 0.562, 0.09), 0.02, steel(), e)
    for x in (-2.55, -1.7, -0.9, -0.35):
        box((x, y, 0.13), (0.12, 0.9, 0.08), dark, e, bevel=0.008)
    # Radiator at the left end, its grille to the room.
    box((-2.38, y, 0.76), (0.34, 1.02, 1.08), green, e, bevel=0.05)
    box((-2.38, y - 0.512, 0.76), (0.26, 0.012, 0.92), black(), e, bevel=0)
    for k in range(17):
        box((-2.38, y - 0.525, 0.33 + k * 0.054), (0.27, 0.014, 0.012), steel(), e, bevel=0)
    for dx in (-0.135, 0, 0.135):
        box((-2.38 + dx, y - 0.532, 0.76), (0.012, 0.012, 0.93), steel(), e, bevel=0)
    rod((-2.38, y, 1.29), (-2.38, y, 1.36), 0.06, brass(), e)
    # Engine block, six finned cylinder heads and the manifold.
    box((-1.62, y, 0.55), (1.05, 0.6, 0.62), dark, e, bevel=0.06)
    box((-1.62, y - 0.31, 0.5), (0.9, 0.04, 0.34), green, e, bevel=0.012)
    for k in range(7):
        for z in (0.38, 0.62):
            ball((-2.02 + k * 0.133, y - 0.335, z), 0.016, steel(), e)
    for k in range(6):
        cx = -2.03 + k * 0.165
        for j in range(4):
            box((cx, y, 0.88 + j * 0.034), (0.13, 0.46, 0.014), dark, e, bevel=0.003)
        box((cx, y, 1.04), (0.115, 0.36, 0.075), red(), e, bevel=0.025)
        ball((cx, y - 0.08, 1.082), 0.018, steel(), e)
        pipe([(cx, y - 0.2, 0.94), (cx, y - 0.34, 0.93), (cx, y - 0.36, 0.8)], 0.032, rust(), e)
    rod((-2.08, y - 0.36, 0.8), (-1.16, y - 0.36, 0.8), 0.048, rust(), e)
    # Fan belt and pulleys.
    for pz, r in ((0.68, 0.11), (0.4, 0.07)):
        rod((-2.17, y - 0.5, pz), (-2.17, y - 0.56, pz), r, steel(), e)
        ball((-2.17, y - 0.565, pz), 0.03, brass(), e)
    for s in (-1, 1):
        rod((-2.17 + s * 0.108, y - 0.545, 0.68), (-2.17 + s * 0.07, y - 0.545, 0.4), 0.012, black(), e)
    # Alternator: a ribbed drum with a vented end bell.
    rod((-1.08, y, 0.66), (-0.42, y, 0.66), 0.38, green, e, verts=48)
    for x in (-1.07, -0.92, -0.58, -0.44):
        ring((x, y, 0.66), 0.385, 0.022, dark, e, rot=(0, HALF, 0))
    rod((-0.42, y, 0.66), (-0.27, y, 0.66), 0.32, dark, e, r2=0.27, verts=48)
    for k in range(18):
        a = k * math.tau / 18
        rod((-0.265, y + math.cos(a) * 0.12, 0.66 + math.sin(a) * 0.12), (-0.265, y + math.cos(a) * 0.23, 0.66 + math.sin(a) * 0.23),
            0.012, black(), e, verts=8)
    rod((-0.27, y, 0.66), (-0.2, y, 0.66), 0.07, steel(), e)
    for k in range(6):
        a = k * math.tau / 6
        ball((-0.275, y + math.cos(a) * 0.25, 0.66 + math.sin(a) * 0.25), 0.022, steel(), e)
    box((-0.75, y, 0.23), (0.55, 0.62, 0.14), dark, e, bevel=0.02)
    # Instrument panel on top of the alternator.
    box((-0.75, y - 0.1, 1.18), (0.56, 0.3, 0.34), green, e, bevel=0.02)
    face = y - 0.255
    for k, gx in enumerate((-0.91, -0.75)):
        rod((gx, face, 1.23), (gx, face - 0.025, 1.23), 0.065, steel(), e)
        rod((gx, face - 0.025, 1.23), (gx, face - 0.028, 1.23), 0.052, porcelain(), e)
        a = (-0.7, 0.9)[k]
        rod((gx, face - 0.031, 1.23), (gx + math.sin(a) * 0.045, face - 0.031, 1.23 + math.cos(a) * 0.045), 0.004, red(), e)
    for gx, m in ((-0.59, red()), (-0.535, yellow())):
        rod((gx, face, 1.25), (gx, face - 0.03, 1.25), 0.022, m, e)
    box((-0.56, face - 0.006, 1.12), (0.11, 0.008, 0.09), black(), e, bevel=0)
    rod((-0.56, face - 0.01, 1.12), (-0.52, face - 0.07, 1.14), 0.012, steel(), e)
    text("VOLTS    AMPS", 0.026, cream(), -0.83, face - 0.004, 1.12, e)
    box((-0.75, y - 0.384, 0.66), (0.3, 0.012, 0.15), brass(), e, bevel=0.002) # A plate with no maker's name.
    text("DIESEL SET\n50 kW", 0.035, black(), -0.75, y - 0.393, 0.66, e)
    warning(-1.62, y - 0.335, 0.5, 0.17, e)
    # Exhaust, from the manifold up and away through the ceiling.
    pipe([(-2.08, y - 0.36, 0.8), (-2.17, y + 0.1, 1.2), (-2.1, y + 0.1, 1.5)], 0.06, rust(), e)
    rod((-2.1, y + 0.1, 1.5), (-2.1, y + 0.1, 2.15), 0.15, rust(), e)
    for z in (1.52, 1.825, 2.13):
        ring((-2.1, y + 0.1, z), 0.152, 0.014, dark, e)
    rod((-2.1, y + 0.1, 2.15), (-2.1, y + 0.1, 3.0), 0.075, rust(), e)
    ring((-2.1, y + 0.1, 2.97), 0.095, 0.022, dark, e)
    # Day tank behind.
    rod((-1.65, y + 0.34, 1.28), (-0.95, y + 0.34, 1.28), 0.17, _m("tank", (0.33, 0.06, 0.04), 0.5, 0.4), e, verts=36)
    for x in (-1.55, -1.05):
        ring((x, y + 0.34, 1.28), 0.172, 0.012, dark, e, rot=(0, HALF, 0))
        box((x, y + 0.34, 0.97), (0.07, 0.22, 0.3), dark, e, bevel=0.006)
    rod((-1.3, y + 0.34, 1.44), (-1.3, y + 0.34, 1.5), 0.045, brass(), e)
    text("FUEL", 0.07, cream(), -1.3, y + 0.165, 1.28, e)
    pipe([(-0.95, y + 0.34, 1.2), (-0.86, y + 0.34, 1.05), (-1.1, y + 0.32, 0.8)], 0.016, brass(), e)


# --- The fuse board and the transmitter --------------------------------------

def fuse_board():
    """The three-socket board the job's fuses go into. Socket mouths stay where they were."""
    e = empty("set_board")
    body = _m("board", (0.15, 0.17, 0.17), 0.5, 0.6)
    box((0.75, 5.72, 1.5), (0.82, 0.16, 1.02), body, e, bevel=0.012)
    for s in (-1, 1):
        box((0.75 + s * 0.395, 5.628, 1.5), (0.035, 0.025, 0.99), steel(), e, bevel=0.004)
        box((0.75, 5.628, 1.5 + s * 0.492), (0.76, 0.025, 0.035), steel(), e, bevel=0.004)
        for k in (-1, 1):
            ball((0.75 + s * 0.395, 5.612, 1.5 + k * 0.45), 0.016, brass(), e)
    for k, label in enumerate(("I", "II", "III")):
        x = 0.52 + k * 0.23
        box((x, 5.632, 1.6), (0.18, 0.016, 0.24), porcelain(), e, bevel=0.012)
        ring((x, 5.61, 1.6), 0.068, 0.016, brass(), e, rot=FRONT)
        rod((x, 5.63, 1.6), (x, 5.605, 1.6), 0.05, black(), e)
        for dz in (-0.095, 0.095):
            ball((x, 5.622, 1.6 + dz), 0.013, steel(), e)
        box((x, 5.632, 1.82), (0.1, 0.012, 0.065), cream(), e, bevel=0.003)
        text(label, 0.05, black(), x, 5.624, 1.82, e)
        pipe([(x, 5.628, 1.47), (x, 5.62, 1.36), (x + 0.03, 5.63, 1.3)], 0.01, black(), e)
    text("MAIN FUSES", 0.062, cream(), 0.75, 5.637, 1.935, e)
    box((0.75, 5.633, 1.2), (0.54, 0.014, 0.13), yellow(), e, bevel=0.004)
    text("DANGER  440 V", 0.05, black(), 0.75, 5.624, 1.2, e)
    warning(0.47, 5.636, 1.07, 0.1, e)
    box((0.93, 5.625, 1.07), (0.16, 0.03, 0.09), black(), e, bevel=0.006)
    for s in (-1, 1):
        rod((0.93 + s * 0.05, 5.61, 1.07), (0.93 + s * 0.05, 5.565, 1.095), 0.009, brass(), e)
    rod((0.88, 5.565, 1.095), (0.98, 5.565, 1.095), 0.015, red(), e)
    for x in (0.52, 0.98):
        rod((x, 5.73, 2.0), (x, 5.73, 3.0), 0.028, steel(), e)
        for z in (2.3, 2.75):
            box((x, 5.77, z), (0.09, 0.06, 0.03), steel(), e, bevel=0.003)


def transmitter():
    """Two racks of the old transmitter: meters, knobs, switches and louvres."""
    e = empty("set_transmitter")
    cab = _m("tx", (0.2, 0.2, 0.17), 0.5, 0.4, scale=6)
    plate = _m("tx_plate", (0.3, 0.29, 0.23), 0.4, 0.6, scale=8)
    lit = mat("pilot_on", (1, 0.12, 0.03), emit=6, grime=0, bump_strength=0)
    rng = random.Random(12)
    for n, x in enumerate((1.75, 2.45)):
        box((x, 5.36, 1.06), (0.66, 0.7, 2.08), cab, e, bevel=0.018)
        box((x, 5.36, 0.03), (0.68, 0.72, 0.06), black(), e, bevel=0.004)
        for s in (-1, 1): # Rack rails and their screws.
            box((x + s * 0.3, 5.003, 1.08), (0.035, 0.016, 1.96), steel(), e, bevel=0.003)
            for k in range(12):
                ball((x + s * 0.3, 4.993, 0.2 + k * 0.165), 0.008, black(), e)
        box((x, 5.0, 1.59), (0.56, 0.014, 0.66), plate, e, bevel=0.004) # Meter panel.
        for j in range(4):
            mx, mz = x - 0.14 + (j % 2) * 0.28, 1.74 - (j // 2) * 0.3
            box((mx, 4.985, mz), (0.23, 0.02, 0.21), black(), e, bevel=0.012)
            box((mx, 4.973, mz + 0.012), (0.19, 0.006, 0.14), porcelain(), e, bevel=0)
            for k in range(9):
                a = -0.9 + k * 0.225
                rod((mx + math.sin(a) * 0.095, 4.968, mz - 0.045 + math.cos(a) * 0.095),
                    (mx + math.sin(a) * 0.115, 4.968, mz - 0.045 + math.cos(a) * 0.115), 0.0025, black(), e, verts=6)
            a = rng.uniform(-0.75, 0.75)
            rod((mx, 4.964, mz - 0.045), (mx + math.sin(a) * 0.105, 4.964, mz - 0.045 + math.cos(a) * 0.105), 0.0035, red(), e,
                verts=6)
            ball((mx, 4.966, mz - 0.045), 0.012, black(), e)
            text(("PLATE kV", "GRID mA", "R.F. OUT", "MOD %")[(j + n * 2) % 4], 0.022, black(), mx, 4.967, mz - 0.072, e)
        text("TRANSMITTER " + "AB"[n], 0.036, cream(), x, 4.99, 1.98, e)
        box((x, 5.0, 1.12), (0.56, 0.012, 0.09), black(), e, bevel=0.003) # Pilot lamps: the job's lights sit over these.
        for j in range(5):
            ring((x - 0.2 + j * 0.1, 4.992, 1.12), 0.024, 0.006, brass(), e, rot=FRONT)
            ball((x - 0.2 + j * 0.1, 4.99, 1.12), 0.019, lit, e)
        box((x, 5.0, 0.9), (0.56, 0.014, 0.28), plate, e, bevel=0.004) # Knobs and toggles.
        for j in range(3):
            kx = x - 0.17 + j * 0.17
            rod((kx, 4.995, 0.96), (kx, 4.95, 0.96), 0.042, black(), e, r2=0.036)
            for k in range(7):
                a = -2.1 + k * 0.7
                ball((kx + math.sin(a) * 0.058, 4.99, 0.96 + math.cos(a) * 0.058), 0.005, black(), e)
            a = rng.uniform(-2, 2)
            rod((kx, 4.947, 0.96), (kx + math.sin(a) * 0.036, 4.947, 0.96 + math.cos(a) * 0.036), 0.0045, cream(), e, verts=6)
        for j in range(4):
            tx = x - 0.18 + j * 0.12
            rod((tx, 4.995, 0.83), (tx, 4.975, 0.83), 0.018, steel(), e)
            rod((tx, 4.975, 0.83), (tx, 4.95, 0.83 + (0.028 if rng.random() < 0.5 else -0.028)), 0.007, porcelain(), e)
        box((x, 5.0, 0.43), (0.52, 0.012, 0.54), black(), e, bevel=0.003)
        for k in range(10):
            box((x, 4.988, 0.2 + k * 0.05), (0.46, 0.024, 0.02), cab, e, rot=(0.55, 0, 0), bevel=0)
        for s in (-1, 1):
            pipe([(x + s * 0.2, 5.0, 0.74), (x + s * 0.2, 4.955, 0.74), (x + s * 0.2, 4.955, 0.68), (x + s * 0.2, 5.0, 0.68)],
                 0.009, steel(), e)


# --- The wardrobe's clothes ---------------------------------------------------

def _loft(sections, material, parent, offset=0.0, sides=40, folds=0.0, phase=0.0, name="garment"):
    """A closed garment from level cross-sections (z, width along x, thickness along y),
    creased lengthways. Bands of colour reuse it with a small offset."""
    verts = []
    for z, w, t in sections:
        for k in range(sides):
            a = k * math.tau / sides
            c, s = math.cos(a), math.sin(a)
            crease = 1.0 + folds * math.sin(a * 11 + phase + z * 3.0)
            verts.append((math.copysign(abs(c) ** 0.7, c) * (w / 2 + offset),
                          math.copysign(abs(s) ** 0.8, s) * (t / 2 * crease + offset), z))
    faces = [(j * sides + k, j * sides + (k + 1) % sides, (j + 1) * sides + (k + 1) % sides, (j + 1) * sides + k)
             for j in range(len(sections) - 1) for k in range(sides)]
    faces.append(tuple(range(sides)))
    faces.append(tuple(range((len(sections) - 1) * sides, len(sections) * sides))[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.flip_normals() # The sections run downwards.
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return _finish(ob, material, parent, name)


def _between(sections, z):
    for (z0, w0, t0), (z1, w1, t1) in zip(sections, sections[1:]):
        if z1 <= z <= z0:
            u = (z0 - z) / (z0 - z1)
            return (z, w0 + (w1 - w0) * u, t0 + (t1 - t0) * u)
    return (z, sections[-1][1], sections[-1][2])


def hung(kind, color, trim, seed, parent):
    """One thing on a hanger at the origin, shoulders along x, the rail at z = 1.95."""
    rng = random.Random(seed)
    body = hide("wear_%d" % int(color[0] * 999 + color[2] * 99), color, fuzz=70)
    band = hide("wear_%d" % int(trim[0] * 999 + trim[2] * 99), trim, fuzz=70)
    wood = timber()
    ring((0, 0, 1.95), 0.028, 0.004, steel(), parent, rot=(0, HALF, 0))
    rod((0, 0, 1.922), (0, 0, 1.84), 0.004, steel(), parent)
    for s in (-1, 1):
        rod((0, 0, 1.845), (s * 0.19, 0, 1.775), 0.011, wood, parent)
    phase = rng.uniform(0, 6)
    if kind == "trousers":
        rod((-0.19, 0, 1.775), (0.19, 0, 1.775), 0.011, wood, parent)
        waist = [(1.8, 0.32, 0.05), (1.7, 0.33, 0.07), (1.5, 0.34, 0.07)]
        _loft(waist, body, parent, folds=0.12, phase=phase)
        _loft([_between(waist, 1.79), _between(waist, 1.74)], band, parent, offset=0.003, folds=0.12, phase=phase)
        bottom = rng.uniform(0.66, 0.74)
        for s in (-1, 1):
            leg = [(1.52, 0.165, 0.065), (1.15, 0.14, 0.052), (bottom, 0.125, 0.04)]
            _loft(leg, body, parent, folds=0.15, phase=phase + s).location.x += s * 0.086
            ball((s * 0.09, -0.04, 1.765), (0.016, 0.007, 0.016), brass(), parent)
        return
    long = {"shirt": 1.08, "coat": 0.78, "dress": rng.uniform(0.62, 0.72)}[kind]
    shape = [(1.835, 0.13, 0.04), (1.79, 0.36, 0.062), (1.72, 0.43, 0.072), (1.55, 0.34, 0.064)]
    shape += {"shirt": [(1.3, 0.34, 0.064), (long, 0.37, 0.068)],
              "coat": [(1.2, 0.37, 0.076), (long, 0.44, 0.08)],
              "dress": [(1.4, 0.27, 0.055), (1.05, 0.4, 0.076), (long, 0.5, 0.082)]}[kind]
    _loft(shape, body, parent, folds=0.2, phase=phase)
    for z in {"shirt": (1.45, 1.32, 1.19), "coat": (long + 0.06,), "dress": (long + 0.06, long + 0.14, 1.41)}[kind]:
        _loft([_between(shape, z + 0.025), _between(shape, z - 0.025)], band, parent, offset=0.0035, folds=0.2, phase=phase)
    low = 1.22 if kind == "shirt" else 1.08
    for s in (-1, 1): # Sleeves hanging beside the body.
        if kind == "dress":
            ball((s * 0.205, 0, 1.69), (0.065, 0.044, 0.08), band, parent)
            continue
        elbow = (s * 0.235, 0, 1.47)
        rod((s * 0.19, 0, 1.73), elbow, 0.042, body, parent, r2=0.036)
        ball(elbow, 0.036, body, parent)
        rod(elbow, (s * 0.24, 0, low), 0.036, body, parent, r2=0.03)
        rod((s * 0.2398, 0, low + 0.05), (s * 0.24, 0, low - 0.004), 0.034, band, parent)
    for s in (-1, 1):
        for out in (-1, 1): # Collar, front and back.
            ball((s * 0.045, out * (_between(shape, 1.78)[2] / 2 + 0.007), 1.79), (0.05, 0.008, 0.022), band, parent,
                 rot=(0, s * 0.5, 0))
    if kind != "dress":
        for k in range(4):
            z = 1.68 - k * 0.12
            for out in (-1, 1):
                ball((0.0, out * (_between(shape, z)[2] * 0.6 + 0.004), z), (0.017, 0.009, 0.017), brass(), parent)


def clothes_rack(x0, y, colors, rng):
    """A wheeled rail of costumes, each a different cut."""
    e = empty("set_rack" if x0 < 0 else "set2_rack")
    rod((x0, y, 1.95), (x0 + 2.2, y, 1.95), 0.02, steel(), e)
    for x in (x0, x0 + 2.2):
        rod((x, y, 0.09), (x, y, 1.95), 0.022, steel(), e)
        ball((x, y, 1.95), 0.032, steel(), e)
        # The feet reach back toward the wall, leaving the floor in front clear.
        rod((x, y - 0.06, 0.09), (x, y + 0.42, 0.09), 0.018, steel(), e)
        for dy in (-0.04, 0.4):
            rod((x - 0.02, y + dy, 0.045), (x + 0.02, y + dy, 0.045), 0.045, black(), e)
    rod((x0, y, 0.35), (x0 + 2.2, y, 0.35), 0.014, steel(), e)
    for k in range(11):
        x = x0 + 0.13 + k * 0.194
        kind = rng.choice(("shirt", "coat", "dress", "trousers", "coat", "dress"))
        first = rng.choice(colors)
        second = rng.choice([c for c in colors if c != first])
        one = empty("fix_hung")
        hung(kind, first, second, k + int(x0 * 10) + 40, one)
        one.location = (x, y, 0)
        one.rotation_euler.z = HALF + rng.uniform(-0.06, 0.06)
        keep_at = one.matrix_basis.copy()
        one.parent = e # The rail's empty is at the origin.
        one.matrix_basis = keep_at
    bpy.context.view_layer.update()
