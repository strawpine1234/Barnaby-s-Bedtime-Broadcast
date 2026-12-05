"""The hiding places after Pippin has been at them. Each is built where it stands, in
its room's own coordinates, and exported as wreck_<room>.glb; the game cuts the whole
furniture out of the room and puts this in its place (objective_3d.gd, WRECKS)."""
import math
import random

import bpy

from bbb_lib import ball, box, mat, ring, rod
from bbb_rooms import iron, paint, paper, wood

HALF = math.pi / 2
BALLS = (("toy_red", (0.3, 0.05, 0.04)), ("toy_blue", (0.05, 0.1, 0.2)), ("toy_yel", (0.38, 0.27, 0.06)), ("toy_grn", (0.07, 0.15, 0.08)))


def _sheet(name, points, material, thick=0.008):
    """A surface from a grid of points, given a little thickness so both sides show."""
    rows, cols = len(points), len(points[0])
    faces = []
    for j in range(rows - 1):
        for i in range(cols - 1):
            a = j * cols + i
            faces.append((a, a + 1, a + cols + 1, a + cols))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p for row in points for p in row], [], faces)
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset = thick, 0.0
    return ob


def _heap(cx, cy, z, rx, ry, high, material, rng):
    """Cloth dropped in a rumpled pile."""
    rows = []
    for j in range(7):
        r = j / 6
        row = []
        for i in range(25):
            a = i / 24 * math.tau
            fold = 1 + 0.22 * math.sin(a * 5 + cx * 7) + 0.1 * math.sin(a * 11)
            lift = high * (1 - r * r) * (1 + 0.35 * math.sin(a * 3 + r * 9)) + 0.014
            row.append((cx + math.cos(a) * rx * (0.04 + r) * fold, cy + math.sin(a) * ry * (0.04 + r) * fold, z + lift))
        rows.append(row)
    _sheet("heap", rows, material)


def _strip(x0, x1, y, top, bottom, material, rng):
    """A ripped length of hanging cloth: folded, with a ragged lower edge."""
    ends = [bottom + rng.uniform(-0.18, 0.18) for _ in range(9)]
    rows = []
    for j in range(9):
        t = j / 8
        rows.append([(x0 + (x1 - x0) * (i / 8) * (1 - 0.25 * (1 - t) ** 2), y + math.sin(i * 1.9 + x0 * 5) * (0.04 + 0.02 * (1 - t)),
                      max(0.02, ends[i] + (top - ends[i]) * t)) for i in range(9)])
    _sheet("strip", rows, material)


def _scraps(x0, x1, y0, y1, z, count, materials, size, rng):
    for _ in range(count):
        box((rng.uniform(x0, x1), rng.uniform(y0, y1), z + rng.uniform(0.006, 0.03)),
            (rng.uniform(*size), rng.uniform(*size) * 0.45, 0.006), rng.choice(materials),
            rot=(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(0, 3.14)), bevel=0)


def wreck_1A():
    """The bed: legs broken, mattress ripped and dragged off, headboard snapped."""
    rng = random.Random(101)
    linen = paint("ticking", (0.33, 0.29, 0.2))
    quilt = paint("quilt_torn", (0.07, 0.1, 0.2))
    z = 0.32
    for sx in (-1, 1): # Side rails down on the stage.
        box((-2.3 + sx * 0.86, 5.5 + sx * 0.08, z + 0.07), (0.07, 1.9, 0.13), wood(), rot=(0, 0, sx * 0.07))
    box((-2.72, 6.69, z + 0.55), (0.8, 0.07, 1.05), wood(), rot=(0, -0.09, 0))
    box((-1.75, 6.5, z + 0.12), (0.78, 0.9, 0.07), wood(), rot=(0.13, 0, 0.35))
    box((-2.55, 4.52, z + 0.05), (1.3, 0.55, 0.06), wood(), rot=(0, 0, -0.12))
    box((-2.35, 5.5, z + 0.26), (1.5, 1.8, 0.2), linen, rot=(0.06, 0.12, 0.14), bevel=0.07)
    for k in range(4): # Slashes, and the stuffing coming out of them.
        x, y = -2.75 + k * 0.3, 5.0 + (k % 2) * 0.7
        top = z + 0.372 - (x + 2.35) * 0.12 + (y - 5.5) * 0.06
        box((x + 0.1, y + 0.18, top), (0.07, 0.46, 0.012), mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0), rot=(0.06, 0.12, -0.45), bevel=0)
        for i in range(22):
            t = rng.random()
            ball((x + t * 0.2 + rng.uniform(-.07, .07), y + t * 0.38 + rng.uniform(-.03, .03), top + 0.012 - (t - 0.5) * 0.025),
                 (rng.uniform(.015, .045), rng.uniform(.015, .045), rng.uniform(.01, .028)), paper())
    _heap(-1.75, 4.85, z, 0.42, 0.4, 0.16, quilt, rng)
    ball((-1.7, 5.95, z + 0.12), (0.3, 0.2, 0.09), linen, rot=(0, 0, 0.5))
    for a, b in (((-3.15, 4.55), (-2.9, 5.1)), ((-1.45, 6.1), (-1.5, 6.6))):
        rod((*a, z + 0.04), (*b, z + 0.04), 0.035, wood())
    _scraps(-3.2, -1.4, 4.45, 6.7, z, 60, (linen, paper(), quilt), (0.05, 0.14), rng)


def wreck_1B():
    """The curtain, torn to ribbons."""
    rng = random.Random(102)
    cloth = paint("drape_torn", (0.05, 0.06, 0.11))
    rod((-4.42, 8.75, 3.6), (-2.1, 8.75, 3.52), 0.025, iron())
    for x0, w, low in ((-4.4, 0.34, 0.5), (-4.0, 0.16, 2.2), (-3.65, 0.22, 2.75), (-3.25, 0.12, 1.5), (-2.85, 0.18, 2.9), (-2.45, 0.3, 1.1)):
        _strip(x0, x0 + w, 8.75, 3.57, low, cloth, rng)
    for x, rx in ((-3.85, 0.45), (-3.05, 0.5), (-2.45, 0.3)):
        _heap(x, 8.55, 0, rx, 0.28, 0.2, cloth, rng)
    _scraps(-4.4, -2.0, 7.9, 8.8, 0, 45, (cloth,), (0.07, 0.24), rng)


def wreck_2():
    """The stacked crates, broken open and thrown about."""
    rng = random.Random(103)
    straw = paint("straw", (0.4, 0.29, 0.1))
    slat = paint("slat", (0.2, 0.13, 0.07))
    for x, y, s, turn in ((2.35, 5.35, 0.7, 0.35), (1.05, 5.35, 0.5, -0.6)):
        h = s / 2
        box((x, y, 0.025), (s, s, 0.05), wood(), rot=(0, 0, turn))
        c, n = math.cos(turn), math.sin(turn)
        for side in (-1, 1): # Two walls still up, splintered at different heights.
            for k in range(4):
                u = -h + s * (k + 0.5) / 4
                tall = s * rng.uniform(0.25, 0.9)
                v = side * h if side > 0 else u
                w = u if side > 0 else h
                box((x + c * w - n * v, y + n * w + c * v, tall / 2 + 0.04),
                    (s / 4 - 0.015, 0.03, tall) if side > 0 else (0.03, s / 4 - 0.015, tall), wood(), rot=(0, 0, turn), bevel=0.004)
    for k in range(26):
        x, y = rng.uniform(0.9, 2.5), rng.uniform(3.9, 5.1)
        a = rng.uniform(0, 3.14)
        half = rng.uniform(0.14, 0.32)
        box((x, y, 0.02 + (k % 4) * 0.028), (half * 2, rng.uniform(0.05, 0.11), 0.025), rng.choice((wood(), slat)),
            rot=(rng.uniform(-.07, .07), rng.uniform(-.07, .07), a), bevel=0.006)
    _scraps(0.8, 2.7, 3.8, 5.4, 0, 110, (straw,), (0.08, 0.2), rng)


def wreck_3():
    """The ball pit: its sides burst and the balls chewed into plastic shreds."""
    rng = random.Random(104)
    red = paint("toy_red", (0.3, 0.05, 0.04))
    mats = [paint(*c) for c in BALLS]
    box((0.92, 4.95, 0.07), (0.45, 1.05, 0.13), red, rot=(0, 0, 0.18), bevel=0.06)
    box((2.93, 4.35, 0.2), (0.13, 1.0, 0.4), red, rot=(0, 0.35, 0.05), bevel=0.06)
    box((1.4, 3.8, 0.07), (0.95, 0.3, 0.13), red, rot=(0, 0, -0.14), bevel=0.06)
    box((2.35, 5.62, 0.2), (1.25, 0.13, 0.4), red, rot=(0.12, 0, 0), bevel=0.05)
    box((2.65, 3.75, 0.1), (0.55, 0.13, 0.2), red, rot=(0, 0, 0.2), bevel=0.05)
    for _ in range(620):
        x, y = 1.9 + rng.triangular(-1.15, 1.15), 4.7 + rng.triangular(-1.0, 1.0)
        heap = 0.1 * max(0.0, 1 - math.hypot((x - 1.9) / 1.1, (y - 4.7) / 0.95))
        box((x, y, 0.012 + rng.uniform(0, heap)), (rng.uniform(.045, .13), rng.uniform(.015, .045), 0.006), rng.choice(mats),
            rot=(rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.uniform(0, 3.14)), bevel=0)
    for _ in range(22): # A few that got away whole.
        ball((1.9 + rng.uniform(-1.05, 1.05), 4.7 + rng.uniform(-0.9, 0.85), 0.065), 0.065, rng.choice(mats))


def _locker(s):
    """s is the side of the wall it stands against, as in bbb_roam.locker."""
    rng = random.Random(105 + s)
    body = paint("locker", (0.12, 0.17, 0.19))
    door = paint("locker_door", (0.15, 0.21, 0.23))
    void = mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0)
    x, y = s * 1.18, 5.0
    box((x + s * 0.235, y, 1.0), (0.03, 0.62, 2.0), body, bevel=0.005) # An open shell.
    for side in (-1, 1):
        box((x, y + side * 0.295, 1.0), (0.5, 0.03, 2.0), body, bevel=0.008)
    for z in (0.015, 1.985):
        box((x, y, z), (0.5, 0.62, 0.03), body, bevel=0.008)
    box((x + s * 0.215, y, 1.0), (0.006, 0.56, 1.94), void, bevel=0)
    box((x, y, 1.62), (0.44, 0.56, 0.02), body, rot=(0.2, 0, 0), bevel=0)
    for z in (0.35, 1.7): # Torn hinges.
        box((x - s * 0.262, y + 0.29, z), (0.02, 0.05, 0.12), iron(), rot=(0, 0, s * 0.7), bevel=0.003)
    # The door, flat on the floor out from the locker, bent, its slots and knob with it.
    cx, cy, turn = s * 0.45, 4.3, s * 0.1 # Clear of the locker it came off.
    c, n = math.cos(turn), math.sin(turn)

    def at(u, v, z):
        return (cx + c * u - n * v, cy + n * u + c * v, z)

    box(at(-0.45, 0, 0.02), (0.98, 0.54, 0.016), door, rot=(0, 0, turn), bevel=0.006)
    box(at(0.47, 0, 0.065), (0.9, 0.54, 0.016), door, rot=(0, -0.1, turn), bevel=0.006)
    for k in range(5):
        box(at(0.45 + k * 0.06, 0, 0.078 + k * 0.006), (0.022, 0.34, 0.008), void, rot=(0, -0.1, turn), bevel=0)
    ball(at(0.05, -0.2, 0.05), 0.025, iron())
    _scraps(min(0.0, s * 0.9), max(0.0, s * 0.9), 3.9, 4.6, 0, 14, (paper(), body), (0.04, 0.13), rng)


def wreck_4A():
    _locker(1)


def wreck_7A():
    _locker(-1)


def wreck_5():
    """The costume rail, pulled down, everything on it ripped off."""
    rng = random.Random(106)
    steel = mat("rail_steel", (0.2, 0.2, 0.19), rough=0.4, metal=0.9, grime=0.7)
    colors = [paint("rag_%d" % i, c) for i, c in enumerate(((0.2, 0.03, 0.03), (0.05, 0.07, 0.13), (0.26, 0.2, 0.08), (0.08, 0.12, 0.08), (0.24, 0.22, 0.17)))]
    rod((2.8, 5.4, 0.06), (2.8, 5.5, 1.55), 0.022, steel) # One post still up, leaning.
    rod((2.8, 5.5, 1.55), (0.9, 5.2, 0.34), 0.02, steel) # The rail, down on the heap.
    rod((0.6, 5.65, 0.03), (0.75, 4.75, 0.03), 0.022, steel)
    for y in (5.28, 5.8):
        rod((2.78, y, 0.045), (2.82, y, 0.045), 0.045, iron())
    rod((2.8, 5.28, 0.09), (2.8, 5.8, 0.09), 0.018, steel)
    for k, (x, y, rx) in enumerate(((0.95, 5.25, 0.34), (1.45, 5.5, 0.38), (1.9, 5.15, 0.4), (2.35, 5.55, 0.32), (1.5, 4.95, 0.28))):
        _heap(x, y, 0.004 * k, rx, 0.27, 0.2 + (k % 2) * 0.09, colors[k], rng)
    for x, c in ((2.15, 0), (2.45, 1)):
        _strip(x, x + 0.18, 5.46, 0.95 + (x - 2.15) * 1.3, 0.25, colors[c], rng)
    for k in range(7): # Bare hangers.
        x, y = rng.uniform(0.7, 2.6), rng.uniform(4.55, 4.95)
        a = rng.uniform(0, 3.14)
        c, n = math.cos(a) * 0.19, math.sin(a) * 0.19
        for p, q in (((x - c, y - n), (x + c, y + n)), ((x - c, y - n), (x - n * 0.4, y + c * 0.4)), ((x + c, y + n), (x - n * 0.4, y + c * 0.4))):
            rod((*p, 0.014), (*q, 0.014), 0.007, wood())
    _scraps(0.6, 2.7, 4.5, 5.7, 0, 50, colors, (0.05, 0.18), rng)


def wreck_6():
    """The prep table, thrown over: top on edge, legs in the air, its things smashed."""
    rng = random.Random(107)
    tin = mat("tin", (0.28, 0.27, 0.25), rough=0.35, metal=1, grime=0.7, scale=10)
    cloth = paint("table_cloth", (0.22, 0.19, 0.13))
    china = paint("china", (0.42, 0.4, 0.33))
    box((-1.5, 4.45, 0.48), (2.1, 0.08, 0.95), wood()) # The top, on its long edge.
    for x in (-2.45, -0.55):
        rod((x, 4.45, 0.84), (x, 4.98, 0.84), 0.048, wood()) # The upper legs.
        rod((x, 4.45, 0.1), (x, 4.98, 0.1), 0.048, wood())
    _heap(-1.9, 4.22, 0, 0.5, 0.2, 0.14, cloth, rng)
    _strip(-1.1, -0.65, 4.37, 0.95, 0.2, cloth, rng)
    for x, y, a in ((-2.3, 4.05, 0.3), (-1.0, 4.0, -0.5)):
        rod((x, y, 0.13), (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 0.13), 0.12, tin, r2=0.13)
    for k in range(3):
        ring((-1.55 + k * 0.28, 4.1 - (k % 2) * 0.12, 0.012 + k * 0.004), 0.075, 0.009, china)
    for _ in range(55):
        box((rng.uniform(-2.5, -0.5), rng.uniform(3.9, 4.35), 0.008), (rng.uniform(.025, .08), rng.uniform(.015, .05), 0.007), china,
            rot=(rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(0, 3.14)), bevel=0)
    for x, a in ((-1.85, 0.2), (-0.75, 2.4)):
        rod((x, 4.02, 0.012), (x + 0.22 * math.cos(a), 4.02 + 0.22 * math.sin(a), 0.012), 0.009, tin)


def wreck_G():
    """The generator, gutted: panels torn off, pipes wrenched out, oil everywhere."""
    rng = random.Random(108)
    green = mat("gen_green", (0.1, 0.2, 0.12), rough=0.55, metal=0.3, grime=0.75, scale=7)
    dark = mat("gen_iron", (0.085, 0.08, 0.075), rough=0.5, metal=0.8, grime=0.75, scale=18)
    rust = mat("gen_rust", (0.2, 0.08, 0.035), rough=0.7, metal=0.5, grime=0.8, scale=14)
    oil = mat("oil", (0.006, 0.004, 0.003), rough=0.08, bump_strength=0)
    y = 4.7
    for sy in (-1, 1):
        box((-1.45, y + sy * 0.5, 0.09), (2.4, 0.12, 0.18), dark, bevel=0.01)
    box((-1.62, y, 0.45), (1.05, 0.6, 0.55), dark, bevel=0.06) # The block, heads off.
    for k in range(6):
        cx = -2.03 + k * 0.165
        ring((cx, y, 0.735), 0.055, 0.016, rust)
        ball((cx, y, 0.72), (0.045, 0.045, 0.01), oil)
    rod((-1.08, y, 0.66), (-0.42, y, 0.66), 0.38, green, verts=40)
    for x in (-1.07, -0.44):
        ring((x, y, 0.66), 0.385, 0.022, dark, rot=(0, HALF, 0))
    rod((-0.42, y, 0.66), (-0.4, y, 0.66), 0.25, oil, verts=32)
    box((-2.4, y + 0.12, 0.7), (0.34, 0.8, 0.98), green, rot=(0, -0.16, 0.12), bevel=0.05) # Radiator, knocked askew.
    for k in range(9): # Its grille, flat on the floor in front.
        box((-2.2, 4.05 - k * 0.0, 0.03), (0.5, 0.014, 0.014), dark, rot=(0, 0, 0.2), bevel=0) if k == 0 else \
            box((-2.45 + k * 0.06, 4.08 + k * 0.012, 0.018), (0.014, 0.42, 0.012), dark, rot=(0, 0, 0.2), bevel=0)
    for pts in (((-2.0, 4.4, 0.7), (-1.9, 4.15, 0.95), (-1.65, 4.05, 0.55)), ((-1.5, 4.35, 0.75), (-1.35, 4.1, 0.4), (-1.1, 4.0, 0.06)),
                ((-1.2, 4.45, 0.78), (-0.9, 4.2, 1.15), (-0.8, 4.35, 1.28)), ((-1.8, 4.9, 0.72), (-1.9, 5.1, 1.2), (-2.15, 4.85, 1.35))):
        for a, b in zip(pts, pts[1:]):
            rod(a, b, 0.035, rust)
            ball(b, 0.036, rust)
    for k, c in enumerate(((0.3, 0.03, 0.02), (0.02, 0.02, 0.02), (0.35, 0.27, 0.03))):
        wires = ((-0.75 + k * 0.1, 4.5, 1.02), (-0.72 + k * 0.16, 4.28, 0.85), (-0.85 + k * 0.2, 4.22, 0.45 + k * 0.08))
        for a, b in zip(wires, wires[1:]):
            rod(a, b, 0.012, paint("wire_%d" % k, c))
    box((-0.7, 4.12, 0.09), (0.56, 0.3, 0.17), green, rot=(0.25, 0, -0.35), bevel=0.02) # The instrument panel.
    rod((-1.85, 5.0, 0.2), (-1.15, 5.1, 0.2), 0.17, mat("tank", (0.33, 0.06, 0.04), rough=0.5, metal=0.4, grime=0.75), verts=32)
    for x, yy, r in ((-1.4, 4.12, 0.3), (-1.0, 4.05, 0.18), (-1.85, 4.1, 0.17)):
        ball((x, yy, 0.002), (r, r * 0.6, 0.004), oil)
    _scraps(-2.6, -0.3, 3.95, 4.4, 0.004, 40, (dark, rust, green), (0.03, 0.11), rng)


WRECKS = {"wreck_1A": wreck_1A, "wreck_1B": wreck_1B, "wreck_2": wreck_2, "wreck_3": wreck_3, "wreck_4A": wreck_4A,
          "wreck_5": wreck_5, "wreck_6": wreck_6, "wreck_7A": wreck_7A, "wreck_G": wreck_G}
