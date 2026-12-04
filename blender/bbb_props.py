"""Finer props: turned wood, the costume dress forms and the booth's old desk computers."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from bbb_cast import wire
from bbb_lib import _finish, ball, box, mat, rod


# --- Shapes -----------------------------------------------------------------

def _smooth(points, steps=4):
    """Catmull-Rom through a profile of tuples, so turned and sewn shapes have no kinks."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (Vector(p) for p in pts[i - 1:i + 3])
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(points[-1]))
    return out


def _rings_mesh(name, rings, verts):
    """A closed surface from rings of points (bottom to top), capped at both ends."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    loops = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(loops, loops[1:]):
        for i in range(verts):
            j = (i + 1) % verts
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring, flip in ((loops[0], True), (loops[-1], False)):
        centre = bm.verts.new(sum((v.co for v in ring), Vector()) / verts)
        for i in range(verts):
            j = (i + 1) % verts
            bm.faces.new((ring[j], ring[i], centre) if flip else (ring[i], ring[j], centre))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lathe(loc, profile, material, verts=28, name="turned"):
    """Turned wood: profile is (radius, height) pairs from the bottom up."""
    prof = _smooth(profile)
    rings = [[(r * math.cos(2 * math.pi * i / verts), r * math.sin(2 * math.pi * i / verts), z) for i in range(verts)]
             for r, z in prof]
    ob = _rings_mesh(name, rings, verts)
    ob.location = loc
    return _finish(ob, material, None, name)


def tube(points, r, material, r_end=None, name="tube"):
    """A bent, tapering rod along a smooth curve."""
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions, data.bevel_depth, data.bevel_resolution = "3D", r, 3
    data.use_fill_caps = True
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for k, (bp, p) in enumerate(zip(spline.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if r_end is not None:
            bp.radius = 1 + (r_end / r - 1) * k / (len(points) - 1)
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    data.materials.append(material)
    return ob


def _place(parts, at, turn):
    """Move a prop built round the origin to where it stands."""
    move = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")
    bpy.context.view_layer.update()
    for ob in parts:
        ob.matrix_world = move @ ob.matrix_world
    return parts


# --- Dress forms -------------------------------------------------------------

def linen():
    """The forms' worn linen cover."""
    return mat("form_linen", (0.42, 0.355, 0.245), rough=0.92, grime=0.45, scale=4, bump_strength=0.12)


# The torso, sewn over a padded frame: (height, half width, half depth), hips to neck.
TORSO = ((0.87, 0.148, 0.108), (0.91, 0.172, 0.127), (1.0, 0.176, 0.13), (1.1, 0.142, 0.106), (1.18, 0.136, 0.104),
         (1.27, 0.153, 0.115), (1.36, 0.165, 0.112), (1.44, 0.175, 0.1), (1.5, 0.163, 0.088), (1.545, 0.11, 0.07),
         (1.575, 0.062, 0.056), (1.6, 0.05, 0.049), (1.66, 0.047, 0.046))
TORSO_MID, TORSO_SIZE = 1.265, (0.2, 0.15, 0.4) # Unit coordinates, so the blood cloth's face lands on the chest.


def _torso_point(a, z, hw, hd):
    """A point on the torso's cross-section at angle a (front is -y): squarish at the shoulders, with a bust."""
    c, s = math.cos(a), math.sin(a)
    n = 2.0 + 1.4 * max(0.0, (z - 1.38) / 0.17) * (z < 1.55)
    x = hw * math.copysign(abs(c) ** (2 / n), c)
    y = hd * math.copysign(abs(s) ** (2 / n), s)
    if s < 0: # The front: a modest bust, the back stays flat.
        for side in (-1, 1):
            d = math.atan2(math.sin(a - (-math.pi / 2 + side * 0.5)), math.cos(a - (-math.pi / 2 + side * 0.5)))
            y -= 0.026 * math.exp(-(d / 0.42) ** 2) * math.exp(-((z - 1.3) / 0.055) ** 2)
    else:
        y *= 0.94
    return x, y


def dress_form(x, y, cloth, turn=0.0, blood=None, stand=None):
    """A tailor's dress form: linen torso with piped seams, turned finial, baluster post and tripod legs.
    blood: the torso's material instead of the cloth (the one the Understudy soaked through)."""
    stand = stand or mat("form_stand", (0.5, 0.47, 0.4), rough=0.55, grime=0.7, scale=7)
    piping = mat("form_piping", (0.19, 0.155, 0.1), rough=0.9, grime=0.4, scale=20)
    parts = []
    verts = 40
    prof = _smooth(TORSO, 5)
    rings = []
    for z, hw, hd in prof:
        rings.append([_torso_point(2 * math.pi * i / verts, z, hw, hd) + (z,) for i in range(verts)])
    sx, sy, sz = TORSO_SIZE
    unit = [[((p[0]) / sx, p[1] / sy, (p[2] - TORSO_MID) / sz) for p in ring] for ring in rings]
    torso = _rings_mesh("form_torso", unit, verts)
    torso.scale = TORSO_SIZE
    torso.location = (0, 0, TORSO_MID)
    parts.append(_finish(torso, blood or cloth, None, "form_torso"))
    # Piping down both side seams, round the neck and along the hem.
    for side in (0, math.pi):
        seam = [_torso_point(side, z, hw * 1.012, hd) + (z,) for z, hw, hd in TORSO[:-2]]
        parts.append(wire(seam, None, (0.19, 0.155, 0.1), r=0.0045))
    for z, hw, hd in (TORSO[0], TORSO[-2]):
        hem = [_torso_point(2 * math.pi * i / 24, z, hw * 1.02, hd * 1.02) + (z,) for i in range(25)]
        parts.append(wire(hem, None, (0.19, 0.155, 0.1), r=0.005))
    # Neck cap and finial.
    parts.append(lathe((0, 0, 1.655), ((0.0, 0), (0.05, 0), (0.054, 0.012), (0.05, 0.024), (0.022, 0.03), (0.018, 0.045),
                                       (0.03, 0.06), (0.036, 0.085), (0.028, 0.11), (0.012, 0.13), (0.0, 0.14)), stand, name="finial"))
    # Post, baluster and the tripod.
    parts.append(rod((0, 0, 0.42), (0, 0, 0.88), 0.012, stand))
    parts.append(lathe((0, 0, 0.1), ((0.0, 0), (0.042, 0), (0.046, 0.03), (0.034, 0.05), (0.03, 0.07), (0.04, 0.1),
                                     (0.05, 0.16), (0.046, 0.22), (0.03, 0.26), (0.022, 0.28), (0.028, 0.3), (0.02, 0.32),
                                     (0.014, 0.33), (0.0, 0.335)), stand, name="baluster"))
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.3
        c, s = math.cos(a), math.sin(a)
        leg = [(0.03 * c, 0.03 * s, 0.15), (0.12 * c, 0.12 * s, 0.1), (0.22 * c, 0.22 * s, 0.035), (0.29 * c, 0.29 * s, 0.018)]
        parts.append(tube(leg, 0.019, stand, r_end=0.013, name="leg"))
        parts.append(ball((0.29 * c, 0.29 * s, 0.012), (0.018, 0.018, 0.012), stand))
    return _place(parts, (x, y, 0), turn)


# --- The booth's desk computers ---------------------------------------------

def _grid_mesh(name, w, h, bulge, cells=16):
    """A screen face, w by h, bowed outwards (to -y) like CRT glass."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    grid = []
    for j in range(cells + 1):
        row = []
        for i in range(cells + 1):
            u, v = i / cells * 2 - 1, j / cells * 2 - 1
            row.append(bm.verts.new((u * w / 2, -bulge * (1 - u * u) * (1 - v * v), v * h / 2)))
        grid.append(row)
    for j in range(cells):
        for i in range(cells):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])) # Facing -y, out of the screen.
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def screen_glass(live):
    """Dark grimy glass; the live one shows rows of green text on scanlines."""
    name = "crt_text" if live else "crt_glass"
    m = bpy.data.materials.get(name)
    if m and m.users:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.12
    link = nt.links.new
    dark = (0.012, 0.016, 0.014, 1)
    if not live:
        dirt = nt.nodes.new("ShaderNodeTexNoise")
        dirt.inputs["Scale"].default_value = 18
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = dark
        ramp.color_ramp.elements[1].color = (0.05, 0.05, 0.045, 1)
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.75
        link(dirt.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], bsdf.inputs["Base Color"])
        return m
    coord = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    link(coord, sep.inputs[0])
    x, _, z = sep.outputs

    def op(kind, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    rows = 55.0 # Lines of text per metre of screen height.
    row = op("FLOOR", op("MULTIPLY", z, rows))
    in_line = op("LESS_THAN", op("FRACT", op("MULTIPLY", z, rows)), 0.62)
    char = op("FLOOR", op("MULTIPLY", x, 150.0))
    in_char = op("LESS_THAN", op("FRACT", op("MULTIPLY", x, 150.0)), 0.72)
    words = nt.nodes.new("ShaderNodeTexNoise")
    words.inputs["Scale"].default_value = 1.0
    words.inputs["Detail"].default_value = 0
    vec = nt.nodes.new("ShaderNodeCombineXYZ")
    link(op("MULTIPLY", char, 0.33), vec.inputs[0])
    link(op("MULTIPLY", row, 1.7), vec.inputs[1])
    link(vec.outputs[0], words.inputs["Vector"])
    # Line length: each row of text stops somewhere, some rows are blank.
    length = nt.nodes.new("ShaderNodeTexWhiteNoise")
    length.noise_dimensions = "1D"
    link(row, length.inputs["W"])
    ends = op("LESS_THAN", op("MULTIPLY", op("ADD", x, 0.5), 1.0), op("MULTIPLY", length.outputs[0], 0.95))
    lit = op("MULTIPLY", op("MULTIPLY", op("GREATER_THAN", words.outputs[0], 0.47), in_char), op("MULTIPLY", in_line, ends))
    scan = op("ADD", 0.75, op("MULTIPLY", op("SINE", op("MULTIPLY", z, 1400.0)), 0.25))
    level = op("MULTIPLY", op("ADD", op("MULTIPLY", lit, 0.85), 0.12), scan)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.01, 0.03, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.25, 0.85, 0.4, 1)
    link(level, ramp.inputs[0])
    link(ramp.outputs[0], bsdf.inputs["Base Color"])
    link(ramp.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.6
    return m


def computer(x, y, z, width, live=False, turn=0.0):
    """A compact 1980s all-in-one: yellowed plastic case, bowed CRT in a deep bezel, drive slot and vents.
    Stands on (x, y, z) facing -y."""
    w, h, d = width, width * 1.12, width * 1.05
    shell = mat("computer_case", (0.46, 0.41, 0.3), rough=0.5, grime=0.3, scale=3.5, bump_strength=0.05)
    bezel = mat("computer_bezel", (0.37, 0.33, 0.24), rough=0.55, grime=0.3, scale=3.5, bump_strength=0.05)
    slot = mat("computer_slot", (0.02, 0.02, 0.02), rough=0.6, grime=0.2)
    parts = []
    foot = 0.05 * w
    parts.append(box((0, d / 2, foot / 2), (w * 0.94, d * 0.96, foot), bezel, bevel=0.004)) # Recessed foot.
    parts.append(box((0, d * 0.42, foot + (h - foot) / 2), (w, d * 0.84, h - foot), shell, bevel=0.018 * w / 0.4))
    # The back, narrowing round the picture tube.
    parts.append(box((0, d * 0.86, foot + h * 0.5), (w * 0.86, d * 0.3, h * 0.78), shell, bevel=0.03 * w / 0.4))
    # Screen: glass bowed out of a bezel set into the front.
    sw, sh = w * 0.7, w * 0.52
    sz = foot + h - w * 0.19 - sh / 2 # The same strip above the screen; a short chin below it.
    frame = w * 0.045
    for (cx, cz, fw, fh) in ((0, sz + sh / 2 + frame / 2, sw + frame * 2, frame), (0, sz - sh / 2 - frame / 2, sw + frame * 2, frame),
                             (-(sw + frame) / 2, sz, frame, sh), ((sw + frame) / 2, sz, frame, sh)):
        parts.append(box((cx, -0.006, cz), (fw, 0.016, fh), bezel, rot=(0, 0, 0), bevel=0.003))
    face = _grid_mesh("crt_face", sw, sh, 0.012 * w / 0.4)
    face.location = (0, -0.004, sz)
    parts.append(_finish(face, screen_glass(live), None, "crt_face"))
    # Drive slot with its eject button, a vent strip under it, and the power light.
    dz = foot + w * 0.27
    parts.append(box((w * 0.12, -0.002, dz), (w * 0.34, 0.01, w * 0.022), slot, bevel=0))
    parts.append(box((w * 0.32, -0.003, dz - w * 0.035), (w * 0.03, 0.008, w * 0.014), bezel, bevel=0.002))
    for k in range(5):
        parts.append(box((-w * 0.2, -0.002, foot + w * 0.1 + k * w * 0.018), (w * 0.32, 0.006, w * 0.006), slot, bevel=0))
    parts.append(ball((-w * 0.38, -0.004, dz), w * 0.01, mat("computer_led_on" if live else "computer_led", (0.1, 0.5, 0.15) if live else (0.05, 0.08, 0.05),
                                                           rough=0.3, emit=2 if live else 0, grime=0, bump_strength=0)))
    # Cooling slots down both sides and across the top.
    for side in (-1, 1):
        for k in range(9):
            parts.append(box((side * w / 2, d * 0.25 + k * d * 0.06, foot + h * 0.82), (0.008, d * 0.035, h * 0.12), slot, bevel=0))
    for k in range(8):
        parts.append(box((0, d * 0.3 + k * d * 0.06, foot + h - 0.002), (w * 0.4, d * 0.014, 0.006), slot, bevel=0))
    return _place(parts, (x, y, z), turn)
