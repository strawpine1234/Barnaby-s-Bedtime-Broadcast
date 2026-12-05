"""The Bedroom Stage's furniture: the oversized bed, its bedside table and the nightlight.

All under empties named set2_*, so export_pantry3d bakes them a sharp texture of their
own. Detail comes from shape and a few materials, not from dense meshes.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

from bbb_cast import hide
from bbb_lib import _finish, ball, box, empty, mat, ring, rod
from bbb_shelf import _pillow

HALF = math.pi / 2


def _wood():
    return mat("bed_wood", (0.2, 0.095, 0.04), rough=0.5, grime=0.6, scale=14, bump_strength=0.3)


def _dark():
    return mat("bed_wood_dark", (0.075, 0.037, 0.018), rough=0.55, grime=0.5, scale=14, bump_strength=0.25)


def _brass():
    return mat("bed_brass", (0.45, 0.3, 0.08), rough=0.35, metal=0.9, grime=0.6, scale=12, bump_strength=0.1)


def _gold():
    return mat("bed_gold", (0.55, 0.38, 0.08), rough=0.55, grime=0.5, scale=10, bump_strength=0.15)


def _linen():
    return mat("bed_linen", (0.4, 0.36, 0.28), rough=0.9, grime=0.55, scale=9, bump_strength=0.4)


def _solid(name, verts, faces, materials, parent, indices=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    for m in materials[1:]:
        mesh.materials.append(m)
    _finish(ob, materials[0], parent, name, smooth=smooth)
    if indices:
        # _finish put the first material last; put it back in front.
        mesh.materials.clear()
        for m in materials:
            mesh.materials.append(m)
        for poly, i in zip(mesh.polygons, indices):
            poly.material_index = i
    return ob


def _board(points, y, thick, material, parent, bevel=0.012):
    """A flat sawn board facing along y: points are (x, z) round its outline."""
    n = len(points)
    verts = [(x, y - thick / 2, z) for x, z in points] + [(x, y + thick / 2, z) for x, z in points]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    faces += [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    ob = _solid("board", verts, faces, [material], parent)
    mod = ob.modifiers.new("Bevel", "BEVEL")
    mod.width, mod.segments = bevel, 2
    mod.limit_method = "ANGLE"
    return ob


def _arch(cx, half, bottom, shoulder, crown, n=18):
    top = [(cx + half * (1 - 2 * k / n), shoulder + (crown - shoulder) * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return [(cx - half, bottom), (cx + half, bottom)] + top


def _turned(x, y, z0, height, material, parent):
    """A lathe-turned bed post with a ball on top."""
    profile = [(0, 0.052), (0.1, 0.052), (0.13, 0.034), (0.2, 0.047), (0.5, 0.034), (0.7, 0.045), (0.74, 0.03),
               (0.78, 0.05), (0.92, 0.05), (0.94, 0.028)]
    n = 16
    verts, faces = [], []
    for t, r in profile:
        verts += [(x + r * math.cos(k * 2 * math.pi / n), y + r * math.sin(k * 2 * math.pi / n), z0 + t * height)
                  for k in range(n)]
    for j in range(len(profile) - 1):
        faces += [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for k in range(n)]
    faces.append([len(verts) - n + k for k in range(n)])
    _solid("post", verts, faces, [material], parent, smooth=False)
    ball((x, y, z0 + height * 0.94 + 0.05), 0.062, material, parent)


def _quilt(cx, e):
    """A patchwork quilt draped over the mattress: it hangs down both sides and the foot,
    puffs between its stitch lines and creases where it falls."""
    half, y0, y1, top = 0.842, 4.505, 6.0, 0.805
    hang = 0.27
    cloths = [hide(f"quilt_{i}", c, fuzz=70) for i, c in enumerate(
        ((0.27, 0.06, 0.05), (0.06, 0.09, 0.2), (0.38, 0.24, 0.07), (0.34, 0.29, 0.2)))]
    cols, rows, per = 8, 7, 5 # Patches across and along, and quads along a patch's edge.
    nu, nv = cols * per, rows * per
    across, along = half + hang, (y1 - y0) + hang
    phase = Vector((3.1, 7.7, 1.3))
    verts = []
    for j in range(nv + 1):
        v = j / nv * along - hang # Below 0 is the part hanging off the foot.
        for i in range(nu + 1):
            u = i / nu * 2 * across - across
            side, foot = max(abs(u) - half, 0.0), max(-v, 0.0)
            x = math.copysign(min(abs(u), half), u)
            y = y0 + max(v, 0.0)
            z = top - max(side, foot)
            puff = abs(math.sin(math.pi * i / per) * math.sin(math.pi * j / per))
            fold = noise.noise(phase + Vector((u * 4.5, v * 4.5, 0)))
            lift = 0.016 * puff + 0.012 * fold
            if side and side >= foot:
                x += math.copysign(max(0.0, 0.4 * lift + 0.012 * math.sin(v * 17) * side / hang), u)
            elif foot:
                y -= max(0.0, 0.4 * lift + 0.012 * math.sin(u * 17) * foot / hang)
            else:
                z += lift
            verts.append((cx + x, y, z))
    rng = random.Random(31)
    patch = {}
    for r in range(rows):
        for c in range(cols):
            near = {patch.get((r - 1, c)), patch.get((r, c - 1))}
            patch[r, c] = rng.choice([k for k in range(len(cloths)) if k not in near])
    faces, indices = [], []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append([a, a + 1, a + nu + 2, a + nu + 1])
            indices.append(patch[j // per, i // per])
    ob = _solid("quilt", verts, faces, cloths, e, indices, smooth=True)
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset = 0.012, 0.0
    # The sheet turned down over its top edge.
    box((cx, y1 + 0.02, top + 0.012), (half * 2 + 0.012, 0.2, 0.035), _linen(), e, bevel=0.016)


def bed(cx=-2.3, floor=0.32):
    e = empty("set2_bed")
    wood, dark, gold = _wood(), _dark(), _gold()
    for sx in (-1, 1):
        x = cx + sx * 0.9
        _turned(x, 4.5, floor - 0.02, 0.86, wood, e)
        _turned(x, 6.7, floor - 0.02, 1.28, wood, e)
        box((cx + sx * 0.875, 5.6, 0.52), (0.05, 2.16, 0.16), wood, e, bevel=0.012) # Side rails.
        box((cx + sx * 0.903, 5.6, 0.52), (0.012, 2.0, 0.07), dark, e, bevel=0.004)
    # Footboard, low enough to see over.
    _board(_arch(cx, 0.86, 0.45, 0.66, 0.74), 4.46, 0.045, wood, e)
    # Headboard: an arched board with a raised panel, a moon and stars.
    _board(_arch(cx, 0.87, 0.45, 1.5, 1.82), 6.74, 0.07, wood, e)
    _board(_arch(cx, 0.72, 0.9, 1.43, 1.68), 6.695, 0.02, dark, e)
    moon = [(cx + 0.17 * math.cos(a), 1.38 + 0.17 * math.sin(a)) for a in
            [math.radians(60 + k * 20) for k in range(13)]]
    moon += [(cx + 0.075 + 0.14 * math.cos(a), 1.395 + 0.14 * math.sin(a)) for a in
             [math.radians(262 - k * 20) for k in range(1, 9)]]
    _board(moon, 6.678, 0.016, gold, e, bevel=0.004)
    for sx, z, r in ((-0.45, 1.45, 0.07), (0.42, 1.34, 0.055), (0.3, 1.55, 0.04), (-0.3, 1.22, 0.035)):
        star = []
        for k in range(10):
            a, d = HALF + k * math.pi / 5, r if k % 2 == 0 else r * 0.45
            star.append((cx + sx + d * math.cos(a), z + d * math.sin(a)))
        _board(star, 6.678, 0.016, gold, e, bevel=0.003)
    # Slats' box, mattress with piped edges, pillow, quilt.
    box((cx, 5.6, 0.55), (1.68, 2.14, 0.1), dark, e, bevel=0.012)
    ticking = _linen()
    box((cx, 5.6, 0.68), (1.66, 2.16, 0.2), ticking, e, bevel=0.07)
    for z in (0.615, 0.745):
        for sx in (-1, 1):
            rod((cx + sx * 0.828, 4.6, z), (cx + sx * 0.828, 6.6, z), 0.008, dark, e)
    _pillow((cx, 6.37, 0.875), (1.12, 0.5, 0.22), _linen(), e, 0.05)
    _quilt(cx, e)


def bedside(x=-0.9, y=6.4, floor=0.32):
    """A table with a drawer and a shelf, a storybook left on it."""
    e = empty("set2_bedside")
    wood, dark, brass = _wood(), _dark(), _brass()
    top = 0.92
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = x + sx * 0.215, y + sy * 0.19
            rod((px, py, floor), (px, py, floor + 0.17), 0.02, wood, e, r2=0.032)
            box((px, py, (floor + 0.17 + top) / 2), (0.056, 0.056, top - floor - 0.17), wood, e, bevel=0.008)
    box((x, y, top + 0.018), (0.56, 0.5, 0.036), wood, e, bevel=0.012)
    box((x, y, top - 0.008), (0.52, 0.46, 0.016), dark, e, bevel=0.005)
    box((x, y + 0.012, 0.8), (0.44, 0.37, 0.2), wood, e, bevel=0.006) # Drawer case.
    box((x, y - 0.184, 0.8), (0.37, 0.022, 0.145), wood, e, bevel=0.01)
    box((x, y - 0.198, 0.8), (0.29, 0.008, 0.085), dark, e, bevel=0.003)
    ring((x, y - 0.216, 0.795), 0.028, 0.006, brass, e, rot=(HALF, 0, 0))
    ball((x, y - 0.207, 0.823), 0.014, brass, e)
    box((x, y, 0.5), (0.44, 0.39, 0.025), dark, e, bevel=0.006)       # Shelf.
    for i, (color, dx, turn) in enumerate((((0.07, 0.12, 0.25), -0.02, 0.12), ((0.3, 0.07, 0.05), 0.01, -0.1))):
        z = 0.532 + i * 0.045
        cover = mat(f"bed_book{i}", color, rough=0.7, grime=0.6, scale=12)
        box((x + dx, y - 0.03, z), (0.25, 0.19, 0.038), _linen(), e, rot=(0, 0, turn), bevel=0.003)
        for dz in (-0.02, 0.02):
            box((x + dx, y - 0.03, z + dz), (0.265, 0.205, 0.007), cover, e, rot=(0, 0, turn), bevel=0.002)


def nightlight(x=-0.9, y=6.35, z=0.956):
    """A little lamp: china foot, a glowing glass globe with a brass collar and a cap."""
    e = empty("set2_nightlight")
    china = mat("bed_china", (0.2, 0.28, 0.36), rough=0.25, grime=0.45, scale=14, bump_strength=0.1)
    glow = mat("nightlight", (1, 0.55, 0.2), emit=4, grime=0, bump_strength=0)
    brass = _brass()
    rod((x, y, z), (x, y, z + 0.022), 0.085, china, e, r2=0.075)
    rod((x, y, z + 0.022), (x, y, z + 0.062), 0.035, china, e, r2=0.05)
    ring((x, y, z + 0.066), 0.052, 0.009, brass, e)
    ball((x, y, z + 0.13), (0.075, 0.075, 0.072), glow, e)
    for k in range(4): # Brass ribs over the glass.
        a = k * HALF + math.pi / 4
        pts = [(x + 0.078 * math.cos(t) * math.cos(a), y + 0.078 * math.cos(t) * math.sin(a), z + 0.13 + 0.075 * math.sin(t))
               for t in (math.radians(d) for d in (-60, -30, 0, 30, 60))]
        for p, q in zip(pts, pts[1:]):
            rod(p, q, 0.0035, brass, e)
    rod((x, y, z + 0.194), (x, y, z + 0.232), 0.055, china, e, r2=0.012)
    ball((x, y, z + 0.24), 0.014, brass, e)
