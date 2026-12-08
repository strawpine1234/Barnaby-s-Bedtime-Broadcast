"""Western gear for Ricky: a creased cowboy hat with a slot for his comb, a neckerchief, an open
leather vest with a brass sheriff's star, a tooled belt with a buckle, and brass spurs.

Everything is built in the same world coordinates as bbb_barn_rooster and parented to the joint it moves with.
"""
import math

import bpy
from mathutils import Vector

import bbb_barn_cast as C
import bbb_lib
from bbb_lib import ball, box, empty, ring, rod


def mats():
    return {
        "felt": C.felt("hat_felt", (0.34, 0.2, 0.09)),
        "band": C.leather("hat_band", (0.07, 0.035, 0.02)),
        "leather": C.leather("vest_leather", (0.2, 0.085, 0.035)),
        "dark_leather": C.leather("belt_leather", (0.09, 0.04, 0.02)),
        "brass": C.brass(),
        "scarf": C.felt("neckerchief_red", (0.5, 0.015, 0.02)),
        "dot": C.felt("neckerchief_dot", (0.85, 0.82, 0.75)),
    }


def _solid(name, verts, faces, material, parent, thick=0.008, sub=1):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    if thick:
        m = ob.modifiers.new("Solidify", "SOLIDIFY")
        m.thickness, m.offset = thick, 0.0
    if sub:
        m = ob.modifiers.new("Subdivision", "SUBSURF")
        m.levels = m.render_levels = sub
    return bbb_lib._finish(ob, material, parent, name)


def _slot(ob, centre, size):
    """A hidden box that cuts a notch in ob, so the comb can come through."""
    cutter = box(centre, size, C.black(), ob.parent, name="comb_slot", bevel=0)
    cutter.hide_render = True
    cutter.hide_viewport = True
    m = ob.modifiers.new("Slot", "BOOLEAN")
    m.object, m.operation = cutter, "DIFFERENCE"
    return cutter


def hat(head, M, cx=0.0, cy=-0.262, z0=1.008, k=0.76):
    """Brim and a creased crown, resting on the skull above the eyes. Cut where the comb passes."""
    head = empty("hat_pivot", (cx, cy, z0), head)
    brim_secs = [(z0 - 0.004, 0.083, 0.087, cx, cy), (z0 + 0.004, 0.083, 0.087, cx, cy)]
    brim = C.loft("hat_brim", brim_secs, M["felt"], head, power=2.0, subdiv=2, n=40)
    # A cowboy brim rolls up at the sides: lift vertices by their x.
    for v in brim.data.vertices:
        x = (v.co.x - cx) / 0.083
        y = (v.co.y - cy) / 0.087
        v.co.z += 0.022 * x * x - 0.012 * max(y, 0.0)
    crown_secs = [
        (z0 - 0.002, 0.046, 0.054, cx, cy), (z0 + 0.02, 0.0455, 0.053, cx, cy),
        (z0 + 0.045, 0.043, 0.05, cx, cy), (z0 + 0.062, 0.038, 0.046, cx, cy + 0.002),
        (z0 + 0.07, 0.03, 0.04, cx, cy + 0.004),
    ]
    crown = C.loft("hat_crown", crown_secs, M["felt"], head, power=2.3, subdiv=2, n=40)
    # The pinch down the middle of the crown.
    for v in crown.data.vertices:
        if v.co.z > z0 + 0.05 and abs(v.co.x - cx) < 0.012:
            v.co.z -= 0.012 * (1 - abs(v.co.x - cx) / 0.012)
    C.loft("hat_band", [(z0 + 0.004, 0.0475, 0.0555, cx, cy), (z0 + 0.02, 0.0468, 0.0545, cx, cy)], M["band"], head, power=2.3, subdiv=1, n=40)
    for s in (-1, 1):
        ball((cx + s * 0.0405, cy - 0.012, z0 + 0.0125), (0.003, 0.007, 0.007), M["brass"], head, "hat_stud")
    for ob in (brim, crown):
        _slot(ob, (cx, cy, z0 + 0.0205), (0.014, 0.2, 0.075))
    head.scale = (k, k, k) # The hat stays hat-sized while the head grows.


def neckerchief(root, M, body_point, neck_c=(0.0, -0.062, 0.835)):
    """A knotted red bandana: a collar round the neck and a triangle hanging on the chest."""
    collar = ring(neck_c, 0.092, 0.012, M["scarf"], root, name="neckerchief")
    collar.scale.z = 0.9
    for k in range(10):
        a = math.tau * k / 10
        ball(Vector(neck_c) + Vector((math.cos(a) * 0.092, math.sin(a) * 0.092, 0.012)), 0.0045, M["dot"], root, "scarf_dot")
    apex, an, _ = body_point(1.05, -math.pi / 2)
    corners = []
    for s in (-1, 1):
        p, n, _ = body_point(0.42, -math.pi / 2 + s * 0.85)
        corners.append(p + n * 0.034)
    centre, cn, _ = body_point(0.7, -math.pi / 2)
    verts = [tuple(corners[0]), tuple(corners[1]), tuple(apex + an * 0.036), tuple(centre + cn * 0.046)]
    _solid("neckerchief_tri", verts, [(0, 3, 2), (3, 1, 2), (0, 1, 3)], M["scarf"], root, thick=0.004, sub=2)
    ball(apex + an * 0.04, 0.012, M["scarf"], root, "scarf_tip")


def vest(root, M, body_point):
    """Two leather panels over the sides of the chest, leaving the glossy breast showing between."""
    rows, cols = 22, 10
    for s in (-1, 1):
        grid = []
        for i in range(rows + 1):
            phi = 0.62 + (2.05 - 0.62) * i / rows
            for j in range(cols + 1):
                t = j / cols
                theta = -math.pi / 2 + s * (0.5 + 0.8 * t)
                p, n, _ = body_point(phi, theta)
                edge = 0.032 + 0.006 * math.sin(math.pi * t) # a slightly raised rolled edge
                grid.append(tuple(p + n * edge))
        faces = []
        for i in range(rows):
            for j in range(cols):
                a = i * (cols + 1) + j
                faces.append((a, a + 1, a + cols + 2, a + cols + 1))
        _solid("vest_panel", grid, faces, M["leather"], root, thick=0.008, sub=1)
        # A row of stitches down the front edge.
        for i in range(2, rows - 1, 2):
            phi = 0.62 + (2.05 - 0.62) * i / rows
            p, n, tail = body_point(phi, -math.pi / 2 + s * 0.5)
            ball(p + n * 0.042, (0.006, 0.0022, 0.0022), M["dark_leather"], root, "stitch", rot=(0, 0, 0))
    # The brass star on the left of the chest.
    p, n, tail = body_point(0.95, -math.pi / 2 - 0.82)
    centre = p + n * 0.05
    pts = []
    for k in range(10):
        r = 0.026 if k % 2 == 0 else 0.0115
        a = math.tau * k / 10
        pts.append((math.sin(a) * r, math.cos(a) * r, 0.0))
    verts = [(x, y, z) for x, y, z in pts] + [(0.0, 0.0, 0.0)]
    faces = [(10, k, (k + 1) % 10) for k in range(10)]
    star = _solid("badge", verts, faces, M["brass"], root, thick=0.006, sub=0)
    star.rotation_euler = (n.to_track_quat("Z", "Y")).to_euler()
    star.location = centre
    for k in range(0, 10, 2):
        a = math.tau * k / 10
        off = Vector((math.sin(a) * 0.026, math.cos(a) * 0.026, 0.004))
        off.rotate(n.to_track_quat("Z", "Y"))
        ball(centre + off, 0.0038, M["brass"], root, "badge_tip")


def belt(root, M, body_point, phi=1.95):
    """A tooled belt round the lower belly with a big brass buckle in front."""
    cols = 48
    for half in (0, 1):
        grid, faces = [], []
        for i in range(2):
            for j in range(cols + 1):
                theta = -math.pi / 2 - 2.3 + 4.6 * j / cols
                p, n, _ = body_point(phi + 0.07 * i, theta)
                grid.append(tuple(p + n * 0.026))
        for j in range(cols):
            faces.append((j, j + 1, j + cols + 2, j + cols + 1))
        _solid("belt", grid, faces, M["dark_leather"], root, thick=0.01, sub=1)
        break
    p, n, _ = body_point(phi + 0.035, -math.pi / 2)
    rot = n.to_track_quat("Z", "Y").to_euler()
    box(p + n * 0.052, (0.075, 0.056, 0.012), M["brass"], root, "buckle", rot=rot, bevel=0.005)
    box(p + n * 0.059, (0.048, 0.03, 0.006), M["dark_leather"], root, "buckle_inset", rot=rot, bevel=0.003)
    for s in (-1, 1):
        q, qn, _ = body_point(phi + 0.035, -math.pi / 2 + s * 0.38)
        ball(q + qn * 0.044, 0.0065, M["brass"], root, "belt_stud")


def spurs(root, M, x, y=0.0, z=0.05, s=1):
    """A leather strap round the ankle and a brass spur with a star rowel at the heel."""
    ring((x, y, z), 0.026, 0.0065, M["dark_leather"], root, name="spur_strap")
    rod((x, y + 0.026, z), (x, y + 0.062, z - 0.004), 0.0045, M["brass"], root, name="spur_neck")
    star = []
    for k in range(12):
        a = math.tau * k / 12
        r = 0.02 if k % 2 == 0 else 0.0105
        star.append((math.sin(a) * r, 0.0, math.cos(a) * r))
    verts = star + [(0.0, 0.0, 0.0)]
    faces = [(12, k, (k + 1) % 12) for k in range(12)]
    rowel = _solid("rowel", verts, faces, M["brass"], root, thick=0.003, sub=0)
    rowel.location = (x, y + 0.066, z - 0.004)
    ball((x, y + 0.066, z - 0.004), 0.004, M["brass"], root, "rowel_pin")
