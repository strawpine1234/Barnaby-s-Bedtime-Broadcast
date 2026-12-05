"""What is kept on the Prop Store shelves: the leftovers of a bedtime show.

Each builder makes one prop at the origin under an empty named prop_*, standing on
z = 0 and facing +x. shelve() sets them out along a shelf. export_pantry3d bakes
them with the clutter, in the sharp texture.
"""
import math
import random

import bpy
from mathutils import Vector

from bbb_lib import _finish, ball, box, empty, mat, ring, rod, sheet

HALF = math.pi / 2


def _paint(key, color, grime=0.7):
    return mat("prop_" + key, color, rough=0.7, grime=grime, scale=14)


def red():
    return _paint("red", (0.33, 0.05, 0.04))


def blue():
    return _paint("blue", (0.05, 0.1, 0.24))


def gold():
    return _paint("gold", (0.42, 0.28, 0.06))


def green():
    return _paint("green", (0.07, 0.17, 0.09))


def cream():
    return _paint("cream", (0.46, 0.4, 0.27))


def dark():
    return _paint("dark", (0.025, 0.022, 0.025), 0.3)


def tin():
    return mat("prop_tin", (0.22, 0.21, 0.19), rough=0.45, metal=0.8, grime=0.7, scale=14)


def timber():
    return mat("prop_timber", (0.24, 0.14, 0.065), rough=0.7, grime=0.7, scale=18)


def cloth(key, color):
    return mat("prop_cloth_" + key, color, rough=0.95, grime=0.7, scale=60, bump_strength=0.8)


def card():
    return mat("prop_card", (0.28, 0.17, 0.08), rough=0.95, grime=0.75, scale=9)


def cut(points, thick, material, parent, name="cutout"):
    """A flat shape sawn from board. points are (y, z); it is thick along x, facing +x."""
    n = len(points)
    verts = [(s * thick / 2, y, z) for s in (-1, 1) for y, z in points]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return _finish(ob, material, parent, name, smooth=False)


def _star(cy, cz, r, points=5):
    return [(cy + math.sin(k * math.pi / points) * (r if k % 2 == 0 else r * 0.45),
             cz + math.cos(k * math.pi / points) * (r if k % 2 == 0 else r * 0.45)) for k in range(points * 2)]


# --- The props: each (builder, width along the shelf, height) ----------------

def alarm_clock(e):
    """The show's oversized bedtime clock, stopped."""
    for y in (-0.07, 0.07):
        rod((0, y * 0.8, 0.07), (0.02, y * 1.25, 0.012), 0.012, tin(), e)
        ball((0.02, y * 1.25, 0.012), 0.012, tin(), e)
        ball((0, y * 1.1, 0.32), (0.05, 0.055, 0.035), gold(), e, rot=(-math.copysign(0.5, y), 0, 0))
    rod((-0.05, 0, 0.18), (0.05, 0, 0.18), 0.135, red(), e, verts=40)
    rod((0.05, 0, 0.18), (0.056, 0, 0.18), 0.112, cream(), e, verts=40)
    ring((0.056, 0, 0.18), 0.118, 0.011, tin(), e, rot=(0, HALF, 0))
    for k in range(12):
        a = k * math.pi / 6
        ball((0.058, math.sin(a) * 0.09, 0.18 + math.cos(a) * 0.09), (0.003, 0.006, 0.006), dark(), e)
    rod((0.061, 0, 0.18), (0.061, -0.045, 0.215), 0.005, dark(), e)
    rod((0.064, 0, 0.18), (0.064, 0.07, 0.2), 0.0035, dark(), e)
    ball((0.065, 0, 0.18), 0.008, tin(), e)
    ring((0, 0, 0.345), 0.035, 0.006, tin(), e, rot=(0, HALF, 0))


def moon(e):
    """A sleepy plywood crescent on a foot."""
    box((0, 0, 0.012), (0.1, 0.22, 0.024), timber(), e)
    outer = [(math.cos(a) * 0.15, 0.185 + math.sin(a) * 0.15) for a in (math.radians(d) for d in range(55, 316, 13))]
    inner = [(0.075 + math.cos(a) * 0.115, 0.185 + math.sin(a) * 0.115)
             for a in (math.radians(d) for d in range(250, 109, -14))]
    cut(outer + inner, 0.03, gold(), e)
    lid = [(0.019, -0.095 + k * 0.011, 0.215 - math.sin((k + 2) / 4 * math.pi) * 0.012) for k in range(-2, 3)]
    for p, q in zip(lid, lid[1:]): # A shut eye, with lashes.
        rod(p, q, 0.0045, dark(), e, verts=8)
        rod(q, (q[0], q[1], q[2] - 0.013), 0.0022, dark(), e, verts=6)
    ball((0.016, -0.085, 0.14), (0.004, 0.022, 0.016), red(), e)


def star_flat(e):
    box((0, 0, 0.012), (0.09, 0.16, 0.024), timber(), e)
    rod((-0.012, 0, 0.02), (-0.012, 0, 0.2), 0.009, timber(), e)
    cut(_star(0, 0.23, 0.135), 0.018, gold(), e)
    cut(_star(0, 0.23, 0.07), 0.004, cream(), e).location.x = 0.012


def books(e):
    """Bedtime storybooks, stacked and swollen with damp."""
    z = 0.0
    for k, (color, w, d, h) in enumerate(((blue(), 0.27, 0.2, 0.05), (red(), 0.24, 0.185, 0.038),
                                          (green(), 0.25, 0.18, 0.045), (cream(), 0.2, 0.15, 0.03))):
        turn = (0.08, -0.12, 0.05, 0.28)[k]
        box((0, 0, z + 0.004), (d, w, 0.008), color, e, rot=(0, 0, turn), bevel=0.002)
        box((-0.006 * math.cos(turn), -0.006 * math.sin(turn), z + h / 2), (d - 0.018, w - 0.014, h - 0.016), paper(), e,
            rot=(0, 0, turn), bevel=0)
        box((0, 0, z + h - 0.004), (d, w, 0.008), color, e, rot=(0, 0, turn), bevel=0.002)
        s, c = math.sin(turn), math.cos(turn)
        box(((d / 2 - 0.004) * c, (d / 2 - 0.004) * s, z + h / 2), (0.008, w, h), color, e, rot=(0, 0, turn), bevel=0.003)
        for y in (-0.06, 0.06): # Gilt bands on the spine.
            box(((d / 2) * c - y * s, (d / 2) * s + y * c, z + h / 2), (0.002, 0.01, h - 0.006), gold(), e,
                rot=(0, 0, turn), bevel=0)
        z += h


def paper():
    return mat("prop_pages", (0.4, 0.34, 0.22), rough=0.95, grime=0.55, scale=30)


def drum(e):
    rod((0, 0, 0.012), (0, 0, 0.17), 0.13, red(), e, verts=40)
    rod((0, 0, 0.17), (0, 0, 0.178), 0.122, cream(), e, verts=40)
    for z in (0.014, 0.17):
        ring((0, 0, z), 0.13, 0.012, gold(), e)
    for k in range(14):
        a, b = k * math.tau / 14, (k + 0.5) * math.tau / 14
        low = (math.cos(a) * 0.135, math.sin(a) * 0.135, 0.02)
        high = (math.cos(b) * 0.135, math.sin(b) * 0.135, 0.163)
        rod(low, high, 0.003, cream(), e, verts=8)
        rod(high, (math.cos(a + math.tau / 14) * 0.135, math.sin(a + math.tau / 14) * 0.135, 0.02), 0.003, cream(), e, verts=8)
    for s in (-1, 1): # Two sticks crossed on the skin.
        z = 0.188 + (s + 1) * 0.008
        rod((-0.07, -0.08 * s, z), (0.07, 0.08 * s, z), 0.008, timber(), e)
        ball((0.075, 0.086 * s, z), 0.015, timber(), e)


def jack_box(e):
    """A jack-in-the-box left sprung, its head lolling."""
    box((0, 0, 0.085), (0.17, 0.17, 0.17), blue(), e, bevel=0.008)
    for y in (-0.086, 0.086):
        cut(_star(y, 0.085, 0.05), 0.004, gold(), e).location.x = 0.0
    cut(_star(0, 0.085, 0.055), 0.004, gold(), e).location.x = 0.087
    box((-0.14, 0, 0.215), (0.012, 0.17, 0.17), blue(), e, rot=(0, -0.75, 0), bevel=0.003) # Lid, thrown back.
    for k in range(6):
        ring((0.004 * k, 0.003 * k * k / 3, 0.175 + k * 0.02), 0.032, 0.005, tin(), e, rot=(0.06 * k, 0.04, 0))
    ball((0.03, 0.04, 0.34), 0.062, cream(), e)
    ball((0.092, 0.04, 0.333), 0.017, red(), e)
    for y in (0.018, 0.062):
        ball((0.084, y, 0.357), (0.006, 0.009, 0.009), dark(), e)
    ring((0.026, 0.037, 0.288), 0.04, 0.012, red(), e, rot=(0.25, 0, 0))
    rod((0.025, 0.045, 0.39), (0.0, 0.085, 0.45), 0.042, green(), e, r2=0.003)
    ball((0.0, 0.087, 0.452), 0.014, gold(), e)


def sock_puppet(e):
    """A spare hand puppet slumped over its stand."""
    wool = cloth("puppet", (0.12, 0.22, 0.2))
    rod((0, 0, 0), (0, 0, 0.022), 0.075, timber(), e)
    rod((0, 0, 0.02), (0, 0, 0.2), 0.012, timber(), e)
    rod((0, 0, 0.05), (0, 0, 0.22), 0.07, wool, e, r2=0.05)
    ball((0.02, 0, 0.245), (0.07, 0.062, 0.05), wool, e, rot=(0, 0.35, 0))
    ball((0.062, 0, 0.197), (0.055, 0.045, 0.016), wool, e, rot=(0, 0.75, 0)) # Hanging jaw.
    ball((0.06, 0, 0.212), (0.04, 0.032, 0.009), red(), e, rot=(0, 0.6, 0))
    for y, r in ((-0.032, 0.022), (0.032, 0.017)):
        ball((0.068, y, 0.272), r, cream(), e)
        ball((0.068 + r * 0.9, y, 0.27), r * 0.45, dark(), e)
    hair = cloth("wool_hair", (0.35, 0.12, 0.03))
    for k in range(11):
        y = -0.05 + k * 0.01
        rod((-0.01, y * 0.7, 0.285), (-0.05 - (k % 3) * 0.012, y * 1.4, 0.25 - (k % 4) * 0.015), 0.005, hair, e, verts=8)
    for s in (-1, 1):
        rod((0, s * 0.05, 0.16), (0.045, s * 0.12, 0.06), 0.018, wool, e, r2=0.014)
        ball((0.047, s * 0.122, 0.053), 0.022, cream(), e)


def rocking_horse(e):
    coat = _paint("horse", (0.42, 0.36, 0.27), 0.8)
    for x in (-0.055, 0.055):
        pts = [(x, y, 0.013 + (y / 0.17) ** 2 * 0.05) for y in (-0.17 + 0.0425 * i for i in range(9))]
        for a, b in zip(pts, pts[1:]):
            rod(a, b, 0.012, red(), e)
            ball(b, 0.012, red(), e)
        for y in (-0.08, 0.08):
            rod((x, y, 0.025), (x * 0.55, y * 0.85, 0.15), 0.014, coat, e)
    ball((0, 0, 0.175), (0.058, 0.13, 0.062), coat, e)
    rod((0, 0.08, 0.2), (0, 0.15, 0.3), 0.038, coat, e, r2=0.028)
    ball((0, 0.17, 0.31), (0.032, 0.065, 0.035), coat, e, rot=(-0.45, 0, 0))
    for x in (-0.018, 0.018):
        rod((x, 0.145, 0.335), (x * 1.4, 0.14, 0.375), 0.012, coat, e, r2=0.002)
        ball((x * 1.75, 0.18, 0.322), 0.007, dark(), e)
    for k in range(7):
        t = k / 6
        rod((0, 0.065 + t * 0.07, 0.23 + t * 0.11), (0.012, 0.025 + t * 0.07, 0.235 + t * 0.09), 0.009, dark(), e, r2=0.002)
    box((0, -0.01, 0.235), (0.1, 0.09, 0.016), red(), e)
    ring((0, -0.01, 0.241), 0.05, 0.004, gold(), e)
    for k in range(5):
        rod((0, -0.12, 0.19), ((k - 2) * 0.014, -0.185, 0.095 + abs(k - 2) * 0.008), 0.007, dark(), e, r2=0.002)


def blocks(e):
    """Nursery blocks, each face with a painted shape."""
    s = 0.095
    for y, z, turn, color, mark in ((-0.052, 0, 0.1, red(), "star"), (0.052, 0, -0.14, blue(), "ring"),
                                    (0.0, s, 0.35, gold(), "moon")):
        c, sn = math.cos(turn), math.sin(turn)
        box((0, y, z + s / 2), (s * 0.96, s * 0.96, s * 0.99), color, e, rot=(0, 0, turn), bevel=0.007)
        face = empty("prop_face", (c * s * 0.485, y + sn * s * 0.485, z + s / 2), None)
        face.rotation_euler.z = turn
        face.parent = e
        if mark == "star":
            cut(_star(0, 0, 0.034), 0.004, cream(), None).parent = face
        elif mark == "ring":
            ring((0, 0, 0), 0.024, 0.006, cream(), None, rot=(0, HALF, 0)).parent = face
        else:
            pts = [(math.cos(a) * 0.032, math.sin(a) * 0.032) for a in (math.radians(d) for d in range(60, 301, 30))]
            pts += [(0.016 + math.cos(a) * 0.024, math.sin(a) * 0.024) for a in (math.radians(d) for d in range(240, 119, -30))]
            cut(pts, 0.004, dark(), None).parent = face


def tea_set(e):
    china = mat("prop_china", (0.45, 0.43, 0.37), rough=0.25, grime=0.55, scale=20, bump_strength=0.1)
    ball((0, -0.045, 0.072), (0.075, 0.075, 0.065), china, e)
    rod((0, -0.045, 0), (0, -0.045, 0.014), 0.045, china, e)
    ring((0, -0.045, 0.132), 0.032, 0.006, blue(), e)
    ball((0, -0.045, 0.14), (0.03, 0.03, 0.014), china, e)
    ball((0, -0.045, 0.157), 0.011, blue(), e)
    rod((0, -0.105, 0.065), (0, -0.155, 0.12), 0.016, china, e, r2=0.008)
    ring((0, 0.035, 0.08), 0.034, 0.008, china, e, rot=(0, HALF, 0))
    ring((0, -0.045, 0.074), 0.0755, 0.004, blue(), e)
    for x, y in ((0.07, 0.1), (-0.06, 0.12)):
        rod((x, y, 0), (x, y, 0.006), 0.047, china, e)
        rod((x, y, 0.006), (x, y, 0.06), 0.023, china, e, r2=0.033)
        ring((x, y, 0.06), 0.031, 0.003, blue(), e)
        rod((x, y, 0.06), (x, y, 0.061), 0.028, dark(), e)
        ring((x, y + 0.033, 0.034), 0.015, 0.004, china, e, rot=(0, HALF, 0))


def film_cans(e):
    z = 0.0
    for k in range(4):
        x, y = (0.0, 0.012, -0.01, 0.006)[k], (0.0, -0.016, 0.01, 0.02)[k]
        rod((x, y, z), (x, y, z + 0.034), 0.135, tin(), e, verts=40)
        ring((x, y, z + 0.03), 0.133, 0.005, tin(), e)
        box((x + 0.134, y, z + 0.016), (0.006, 0.07, 0.022), paper(), e, rot=(0, 0, 0), bevel=0)
        z += 0.036
    for dz in (0.006, 0.034): # A reel with film still on it, on top.
        ring((0, 0, z + dz), 0.1, 0.008, dark(), e)
        for i in range(3):
            a = i * math.tau / 3
            rod((0, 0, z + dz), (math.cos(a) * 0.098, math.sin(a) * 0.098, z + dz), 0.007, dark(), e, verts=8)
    rod((0, 0, z), (0, 0, z + 0.042), 0.028, tin(), e)
    ring((0, 0, z + 0.02), 0.052, 0.014, dark(), e)


def paint_tins(e):
    for (x, y, z, color) in ((0, -0.065, 0, blue()), (0.01, 0.075, 0, gold()), (0, 0.0, 0.134, red())):
        rod((x, y, z), (x, y, z + 0.13), 0.063, tin(), e, verts=32)
        for dz in (0.006, 0.124):
            ring((x, y, z + dz), 0.063, 0.005, tin(), e)
        rod((x, y, z + 0.13), (x, y, z + 0.134), 0.052, color, e)
        for i, (a, drop) in enumerate(((-0.5, 0.075), (0.15, 0.045), (0.6, 0.095))): # Dried runs.
            p = (x + math.cos(a) * 0.0635, y + math.sin(a) * 0.0635)
            rod((*p, z + 0.124), (*p, z + 0.124 - drop), 0.007, color, e, r2=0.004)
            ball((*p, z + 0.124 - drop), 0.006, color, e)
    rod((-0.03, -0.04, 0.276), (0.05, 0.075, 0.29), 0.007, timber(), e)
    rod((0.05, 0.075, 0.29), (0.065, 0.097, 0.293), 0.012, tin(), e)
    rod((0.065, 0.097, 0.293), (0.088, 0.13, 0.297), 0.014, dark(), e, r2=0.004)


def costume_box(e):
    """A cardboard box of scraps, flaps open, with a scarf trailing out."""
    w, d, h = 0.34, 0.26, 0.17
    box((0, 0, 0.006), (d, w, 0.012), card(), e, bevel=0)
    for s in (-1, 1):
        box((s * (d / 2 - 0.005), 0, h / 2), (0.01, w, h), card(), e, bevel=0.002)
        box((0, s * (w / 2 - 0.005), h / 2), (d - 0.02, 0.01, h), card(), e, bevel=0.002)
        box((0, s * (w / 2 + 0.02), h + 0.018), (d - 0.02, 0.065, 0.007), card(), e, rot=(s * 0.7, 0, 0), bevel=0)
    box((d / 2 + 0.002, -0.03, 0.09), (0.003, 0.13, 0.055), paper(), e, bevel=0) # The label, unreadable now.
    for k in range(3):
        box((d / 2 + 0.004, -0.035, 0.105 - k * 0.015), (0.001, 0.09 - k * 0.015, 0.004), dark(), e, bevel=0)
    for (x, y, color, r) in ((0.02, -0.09, (0.3, 0.07, 0.1), 0.075), (-0.03, 0.04, (0.1, 0.1, 0.26), 0.085),
                             (0.04, 0.1, (0.34, 0.26, 0.08), 0.055)):
        ball((x, y, h - 0.025), (r, r, r * 0.55), cloth("scrap%d" % int(color[0] * 99), color), e)
    scarf = cloth("scarf", (0.32, 0.06, 0.05))
    trail = [(0.04, 0.02, 0.2), (0.115, 0.04, 0.188), (0.142, 0.055, 0.17), (0.146, 0.065, 0.1), (0.15, 0.08, 0.035)]
    for a, b in zip(trail, trail[1:]):
        rod(a, b, 0.017, scarf, e)
        ball(b, 0.017, scarf, e)


def lantern(e):
    glass = mat("prop_glass", (0.3, 0.22, 0.08), rough=0.15, grime=0.8, scale=25, bump_strength=0.05)
    rod((0, 0, 0), (0, 0, 0.035), 0.075, tin(), e)
    rod((0, 0, 0.035), (0, 0, 0.17), 0.045, glass, e)
    for k in range(4):
        a = k * HALF + 0.6
        p = (math.cos(a) * 0.06, math.sin(a) * 0.06)
        rod((*p, 0.03), (*p, 0.175), 0.006, tin(), e, verts=8)
    rod((0, 0, 0.17), (0, 0, 0.22), 0.072, red(), e, r2=0.02)
    ball((0, 0, 0.225), 0.018, tin(), e)
    ring((0, 0, 0.255), 0.036, 0.005, tin(), e, rot=(0, HALF, 0))


def megaphone(e):
    rod((0, -0.12, 0.102), (0, 0.13, 0.102), 0.03, red(), e, r2=0.095, verts=36)
    for y, r in ((-0.12, 0.031), (0.13, 0.095), (0.04, 0.072)):
        ring((0, y, 0.096), r, 0.007, cream(), e, rot=(HALF, 0, 0))
    rod((0, 0.131, 0.096), (0, 0.132, 0.096), 0.086, dark(), e)
    rod((0, -0.15, 0.096), (0, -0.12, 0.096), 0.022, tin(), e)
    ring((0, -0.045, 0.036), 0.028, 0.007, tin(), e, rot=(0, HALF, 0))
    box((0, -0.045, 0.006), (0.05, 0.05, 0.012), timber(), e)


def train(e):
    """A pull-along wooden engine."""
    box((0, 0, 0.06), (0.1, 0.3, 0.025), red(), e, bevel=0.006)
    rod((0, -0.02, 0.115), (0, 0.13, 0.115), 0.044, blue(), e)
    rod((0, 0.13, 0.115), (0, 0.14, 0.115), 0.034, gold(), e)
    box((0, -0.085, 0.14), (0.095, 0.11, 0.135), green(), e, bevel=0.006)
    box((0, -0.085, 0.214), (0.115, 0.13, 0.016), red(), e)
    box((0.048, -0.085, 0.16), (0.004, 0.06, 0.055), dark(), e, bevel=0)
    rod((0, 0.095, 0.15), (0, 0.095, 0.215), 0.018, gold(), e, r2=0.028)
    ball((0, 0.03, 0.162), 0.022, gold(), e)
    for y, r in ((-0.095, 0.045), (0.005, 0.032), (0.1, 0.032)):
        for s in (-1, 1):
            rod((s * 0.053, y, r), (s * 0.072, y, r), r, timber(), e, verts=28)
            ball((s * 0.073, y, r), 0.009, tin(), e)
    rod((0, 0.15, 0.058), (0.03, 0.185, 0.006), 0.003, cream(), e, verts=8)


def toy_phone(e):
    body = red()
    box((0, 0, 0.032), (0.17, 0.2, 0.064), body, e, bevel=0.022)
    ball((-0.01, 0, 0.06), (0.062, 0.075, 0.045), body, e)
    rod((0.05, 0, 0.062), (0.062, 0, 0.092), 0.05, cream(), e)
    face = Vector((0.012, 0, 0.03)).normalized()
    for k in range(9):
        a = k * math.tau / 11
        up = Vector((-face.z, 0, face.x))
        p = Vector((0.062, 0, 0.092)) + Vector((0, math.sin(a), 0)) * 0.034 + up * math.cos(a) * 0.034
        ball(tuple(p + face * 0.001), 0.007, dark(), e)
    for s in (-1, 1):
        rod((-0.03, s * 0.055, 0.08), (-0.03, s * 0.055, 0.125), 0.009, tin(), e)
        ball((-0.03, s * 0.092, 0.142), (0.036, 0.034, 0.026), body, e)
    rod((-0.03, -0.09, 0.145), (-0.03, 0.09, 0.145), 0.017, body, e)
    for i in range(8): # The curled cord.
        ring((0.02 - i * 0.004, 0.108 + i * 0.008, 0.014), 0.012, 0.0028, dark(), e, rot=(HALF, 0, 0.5))


def spinning_top(e):
    ball((0, -0.07, 0.085), (0.085, 0.085, 0.085), blue(), e) # A show ball with a gold star band.
    ring((0, -0.07, 0.085), 0.0845, 0.008, gold(), e, rot=(0.35, 0.2, 0))
    rod((0.0, 0.1, 0.0), (0.0, 0.1, 0.07), 0.004, tin(), e, r2=0.07)
    rod((0.0, 0.1, 0.07), (0.0, 0.1, 0.125), 0.07, green(), e, r2=0.02)
    ring((0.0, 0.1, 0.072), 0.069, 0.007, red(), e)
    rod((0.0, 0.1, 0.125), (0.0, 0.1, 0.17), 0.007, tin(), e)
    ball((0.0, 0.1, 0.172), 0.014, red(), e)


def clapper(e):
    box((-0.01, 0, 0.1), (0.02, 0.28, 0.2), dark(), e, bevel=0.003)
    for z, w in ((0.14, 0.24), (0.095, 0.24), (0.05, 0.24)):
        box((0.001, 0, z), (0.002, w, 0.003), cream(), e, bevel=0)
    box((0.001, -0.03, 0.073), (0.002, 0.003, 0.046), cream(), e, bevel=0)
    for z, tilt in ((0.213, 0.0), (0.262, 0.28)):
        y0 = -0.14
        for k in range(7):
            y = y0 + (k + 0.5) * 0.04
            lift = (y - y0) * math.tan(tilt) if tilt else 0.0
            box((-0.01, y0 + (y - y0), z + lift - (0.022 if tilt else 0.0)), (0.022, 0.04, 0.026), cream() if k % 2 else dark(), e,
                rot=(tilt, 0, 0), bevel=0)
    rod((-0.022, -0.132, 0.212), (0.006, -0.132, 0.212), 0.012, tin(), e)


def pillows(e):
    """Pillows and a folded patchwork quilt from the bedroom set."""
    for z, color in ((0.0, (0.1, 0.1, 0.24)), (0.034, (0.27, 0.07, 0.07)), (0.068, (0.28, 0.23, 0.12))):
        box((0, 0, z + 0.017), (0.26, 0.36, 0.034), cloth("quilt%d" % int(color[0] * 99), color), e, bevel=0.015)
    _pillow((0, -0.02, 0.136), (0.2, 0.28, 0.07), cloth("pillow", (0.4, 0.37, 0.3)), e, 0.08)
    _pillow((0.01, 0.02, 0.205), (0.17, 0.23, 0.06), cloth("pillow2", (0.2, 0.26, 0.34)), e, -0.2)


def _pillow(at, size, material, e, turn):
    """Plump in the middle, pinched to four corners; at is the middle of it."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=at, rotation=(0, 0, turn))
    ob = bpy.context.object
    for v in ob.data.vertices:
        # A superellipsoid: square in plan, thinning to the edges.
        x, y, z = v.co
        sx, sy = (math.copysign(abs(c) ** 0.45, c) for c in (x, y))
        v.co = Vector((sx * size[0] / 2, sy * size[1] / 2, z * size[2] / 2 * (1 - 0.55 * max(abs(sx), abs(sy)) ** 4)))
    return _finish(ob, material, e, "pillow")


def backdrops(e):
    """Painted skies rolled up and tied."""
    for x, z, color in ((-0.065, 0.058, blue()), (0.062, 0.052, cloth("canvas", (0.32, 0.27, 0.17))), (0.0, 0.152, green())):
        r = z if z < 0.1 else 0.05
        rod((x, -0.3, z), (x, 0.3, z), r, color, e)
        for y in (-0.3, 0.3):
            ring((x, y, z), r * 0.55, 0.006, cream(), e, rot=(HALF, 0, 0))
        for y in (-0.19, 0.19):
            ring((x, y, z), r + 0.002, 0.006, cream(), e, rot=(HALF, 0, 0))


PROPS = {
    "clock": (alarm_clock, 0.3, 0.37), "moon": (moon, 0.31, 0.34), "star": (star_flat, 0.27, 0.37),
    "books": (books, 0.31, 0.17), "drum": (drum, 0.3, 0.22), "jack": (jack_box, 0.23, 0.47),
    "puppet": (sock_puppet, 0.3, 0.3), "horse": (rocking_horse, 0.49, 0.38), "blocks": (blocks, 0.23, 0.19),
    "tea": (tea_set, 0.35, 0.17), "film": (film_cans, 0.3, 0.19), "paint": (paint_tins, 0.3, 0.31),
    "box": (costume_box, 0.45, 0.23), "lantern": (lantern, 0.17, 0.3), "megaphone": (megaphone, 0.31, 0.2),
    "train": (train, 0.39, 0.23), "phone": (toy_phone, 0.36, 0.18), "top": (spinning_top, 0.35, 0.19),
    "clapper": (clapper, 0.29, 0.32), "pillows": (pillows, 0.38, 0.28), "backdrops": (backdrops, 0.62, 0.21),
}


def shelve(names, x, y, z, length=1.62, seed=0):
    """Set props out along a shelf running in y, centred on (x, y), its top at z."""
    rng = random.Random(seed)
    gap = (length - sum(PROPS[n][1] for n in names)) / max(len(names) - 1, 1)
    assert gap > 0.0, "too much for one shelf: %s" % (names,)
    at = y - length / 2
    for name in names:
        build, width, _ = PROPS[name]
        e = empty("prop_" + name)
        build(e)
        e.location = (x + rng.uniform(-0.04, 0.05), at + width / 2, z)
        e.rotation_euler.z = rng.uniform(-0.12, 0.12) if gap > 0.02 else 0.0
        at += width + gap
    bpy.context.view_layer.update()
