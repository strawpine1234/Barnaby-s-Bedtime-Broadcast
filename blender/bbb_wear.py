"""Costume shirts and trousers dropped on the floor.

Each garment is a flat outline, cut into a fine mesh and creased by one height
function. Collars, stripes and patches follow the same function a little higher,
so nothing passes through anything else.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

from bbb_lib import _finish

SHIRT = [(-0.12, 0.2), (-0.05, 0.215), (0.0, 0.185), (0.05, 0.215), (0.12, 0.2), (0.27, 0.09), (0.22, 0.01), (0.135, 0.075),
         (0.15, -0.22), (0.0, -0.235), (-0.15, -0.22), (-0.135, 0.075), (-0.22, 0.01), (-0.27, 0.09)]
PANTS = [(-0.13, 0.22), (0.13, 0.22), (0.15, 0.05), (0.175, -0.27), (0.065, -0.28), (0.0, -0.01), (-0.065, -0.28),
         (-0.175, -0.27), (-0.15, 0.05)]


def _panel(points, height, lift, material, parent, name="cloth", cuts=5):
    """The outline as a creased sheet, lift above the garment's own surface."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in points])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(cuts):
        long = [e for e in bm.edges if e.calc_length() > 0.022]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        v.co.z = height(v.co.x, v.co.y) + lift
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return _finish(ob, material, parent, name)


def _creases(seed, base):
    at = Vector((seed % 97 * 0.37, seed % 53 * 0.71, 0))

    def height(x, y):
        folds = noise.noise(at + Vector((x * 9, y * 6, 0)))
        small = noise.noise(at + Vector((x * 23, y * 23, 3)))
        return base + max(0.0, folds * 0.032 + small * 0.007 + 0.008)
    return height


def _disc(x, y, r, sides=12):
    return [(x + math.cos(k * math.tau / sides) * r, y + math.sin(k * math.tau / sides) * r) for k in range(sides)]


def _bar(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def shirt(parent, seed, body, trim, button):
    h = _creases(seed, 0.004)
    _panel(SHIRT, h, 0.0, body, parent)
    for y in (-0.17, -0.1, -0.03): # Painted stripes.
        _panel(_bar(-0.133, y, 0.133, y + 0.028), h, 0.0015, trim, parent)
    for side in (-1, 1): # Collar and cuffs.
        _panel([(0.0, 0.183), (side * 0.052, 0.213), (side * 0.085, 0.165), (side * 0.035, 0.145)], h, 0.004, trim, parent)
        _panel([(side * 0.268, 0.087), (side * 0.222, 0.013), (side * 0.2, 0.028), (side * 0.244, 0.102)], h, 0.002, trim, parent)
    for y in (0.115, 0.065, 0.015):
        _panel(_disc(0.0, y, 0.011), h, 0.003, button, parent)


def pants(parent, seed, body, trim, button, patch):
    h = _creases(seed + 5, 0.004)
    _panel(PANTS, h, 0.0, body, parent)
    _panel(_bar(-0.128, 0.185, 0.128, 0.218), h, 0.002, trim, parent) # Waistband.
    for side in (-1, 1):
        _panel([(side * 0.07, 0.19), (side * 0.095, 0.19), (side * 0.045, -0.01), (side * 0.022, -0.01)], h, 0.0035, trim, parent)
        _panel(_disc(side * 0.083, 0.2, 0.012), h, 0.006, button, parent)
        _panel([(side * 0.072, -0.268), (side * 0.172, -0.258), (side * 0.169, -0.225), (side * 0.07, -0.235)], h, 0.002, trim,
               parent)
    _panel([(0.065, -0.1), (0.13, -0.09), (0.12, -0.16), (0.06, -0.155)], h, 0.003, patch, parent)
