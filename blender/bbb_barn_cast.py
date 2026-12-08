"""Barnaby's Bowling Barn: the cast, brand new and built like real show animatronics.

Hard moulded plastic shells with panel seams and screws, soft vinyl for ears, snouts and
combs, rubber bellows over steel joints, glass eyes under mechanical lids, hinged jaws.

Each character faces -Y, stands at the origin and hangs from an empty with its name.
Joints are empties named "<name>_arm_l/r" (shoulder), "<name>_fore_l/r" (elbow),
"<name>_head" and "<name>_jaw", so poses can move them.
"""
import math

import bpy
from mathutils import Vector

import bbb_lib
from bbb_lib import ball, box, empty, ring, rod

_ROOT = [None]


def root_of():
    return _ROOT[0]


def begin(name):
    root = empty(name)
    _ROOT[0] = root
    return root


# --- Materials --------------------------------------------------------------

def _principled(name, color, rough, coat, metal, peel, scale, emit=0.0, transmit=0.0, ior=1.45, jitter=0.04):
    name = "barn_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    link = nt.links.new
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    if transmit:
        bsdf.inputs["Transmission Weight"].default_value = transmit
        bsdf.inputs["IOR"].default_value = ior
    coord = nt.nodes.new("ShaderNodeTexCoord")
    if jitter:
        # Moulded parts are never one flat colour: a little drift across each panel.
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 3.0
        n.inputs["Detail"].default_value = 2
        link(coord.outputs["Object"], n.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*color, 1)
        mix.inputs[7].default_value = (*[c * (1 - jitter * 3) for c in color], 1)
        link(n.outputs["Fac"], mix.inputs[0])
        link(mix.outputs[2], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    if not (metal or emit or transmit) and color[0] + color[1] + color[2] > 0.1:
        # Crevices go darker and warmer, as on a well-lit sculpted toy.
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = 0.14
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        link(ao.outputs["AO"], inv.inputs[1])
        amt = nt.nodes.new("ShaderNodeMath")
        amt.operation = "MULTIPLY"
        amt.inputs[1].default_value = 0.85
        link(inv.outputs[0], amt.inputs[0])
        shade = nt.nodes.new("ShaderNodeMix")
        shade.data_type = "RGBA"
        link(amt.outputs[0], shade.inputs[0])
        if jitter:
            link(mix.outputs[2], shade.inputs[6])
        else:
            shade.inputs[6].default_value = (*color, 1)
        shade.inputs[7].default_value = (color[0] * 0.2, color[1] * 0.12, color[2] * 0.1, 1)
        link(shade.outputs[2], bsdf.inputs["Base Color"])
    if peel:
        # The orange-peel grain of injection moulding or spray paint.
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 4
        link(coord.outputs["Object"], n.inputs["Vector"])
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = peel
        b.inputs["Distance"].default_value = 0.0015
        link(n.outputs["Fac"], b.inputs["Height"])
        link(b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def plastic(name, color, rough=0.22, coat=0.7):
    """Hard glossy moulded shell, smooth like injection-moulded toy plastic."""
    return _principled(name, color, rough, coat, 0.0, 0.05, 260.0)


def paint(name, color, rough=0.32, coat=0.55, metal=0.0, bump=0.0, scale=90.0, emit=0.0):
    return _principled(name, color, rough, coat, metal, bump, scale, emit=emit)


def vinyl(name, color):
    """Soft vinyl skin: satin, with a fine grain."""
    return _principled(name, color, 0.5, 0.1, 0.0, 0.25, 140.0)


def felt(name, color):
    return _principled(name, color, 0.95, 0.0, 0.0, 0.6, 90.0)


def leather(name, color):
    return _principled(name, color, 0.4, 0.25, 0.0, 0.35, 60.0)


def rubber():
    return _principled("rubber", (0.018, 0.018, 0.02), 0.7, 0.0, 0.0, 0.2, 120.0, jitter=0)


def steel():
    return _principled("steel", (0.6, 0.62, 0.66), 0.24, 0.0, 1.0, 0.05, 200.0, jitter=0)


def dark_steel():
    return _principled("dark_steel", (0.12, 0.125, 0.135), 0.35, 0.0, 1.0, 0.05, 200.0, jitter=0)


def brass():
    return _principled("brass", (0.66, 0.43, 0.12), 0.2, 0.2, 1.0, 0.0, 100.0, jitter=0)


def black():
    return _principled("black", (0.012, 0.012, 0.014), 0.18, 0.8, 0.0, 0.0, 100.0, jitter=0)


def glass():
    return _principled("glass", (0.95, 0.97, 1.0), 0.02, 0.0, 0.0, 0.0, 100.0, transmit=1.0, ior=1.2, jitter=0)


def gingham(name, a, b, scale=26.0):
    name = "barn_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Coat Weight"].default_value = 0.4
    coord = nt.nodes.new("ShaderNodeTexCoord")
    check = nt.nodes.new("ShaderNodeTexChecker")
    check.inputs["Color1"].default_value = (*a, 1)
    check.inputs["Color2"].default_value = (*b, 1)
    check.inputs["Scale"].default_value = scale
    nt.links.new(coord.outputs["Object"], check.inputs["Vector"])
    nt.links.new(check.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# --- Mechanical parts -------------------------------------------------------

def aim(a, b):
    return (Vector(b) - Vector(a)).to_track_quat("Z", "Y").to_euler()


def loft(name, secs, material, parent, axis="z", n=32, power=2.4, subdiv=2):
    """A smooth shell through cross-sections: (t, rx, ry[, cx, cy]) along z (rings in xy) or y (rings in xz).

    power above 2 squares the rings off a little, like a moulded panel."""
    verts, faces = [], []
    for sec in secs:
        t, rx, ry = sec[:3]
        cx, cy = (sec[3], sec[4]) if len(sec) > 3 else (0.0, 0.0)
        for i in range(n):
            a = math.tau * i / n
            c, sn = math.cos(a), math.sin(a)
            px = math.copysign(abs(c) ** (2 / power), c) * rx
            py = math.copysign(abs(sn) ** (2 / power), sn) * ry
            verts.append((cx + px, cy + py, t) if axis == "z" else (cx + px, t, cy + py))
    for k in range(len(secs) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    for end, flip in ((0, True), (len(secs) - 1, False)):
        sec = secs[end]
        cx, cy = (sec[3], sec[4]) if len(sec) > 3 else (0.0, 0.0)
        verts.append((cx, cy, sec[0]) if axis == "z" else (cx, sec[0], cy))
        c = len(verts) - 1
        for i in range(n):
            a, b = end * n + i, end * n + (i + 1) % n
            faces.append((c, b, a) if flip else (c, a, b))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Subdivision", "SUBSURF")
    mod.levels = mod.render_levels = subdiv
    return bbb_lib._finish(ob, material, parent, name)


def band(secs, t, parent, axis="z", depth=0.0045, grow=0.94):
    """A dark panel line round a lofted shell at t."""
    for a, b in zip(secs, secs[1:]):
        if a[0] <= t <= b[0] or b[0] <= t <= a[0]:
            f = (t - a[0]) / (b[0] - a[0])
            lerp = lambda i, d=0.0: (a[i] if len(a) > i else d) + ((b[i] if len(b) > i else d) - (a[i] if len(a) > i else d)) * f
            rx, ry, cx, cy = lerp(1) * grow, lerp(2) * grow, lerp(3), lerp(4)
            mean = (rx + ry) / 2
            at = (cx, cy, t) if axis == "z" else (cx, t, cy)
            ob = ring(at, 1.0, depth / mean, rubber(), parent, rot=(0, 0, 0) if axis == "z" else (math.pi / 2, 0, 0), name="panel_line")
            ob.scale = (rx, ry, mean) if axis == "z" else (rx, mean, ry)
            return ob


def cable(points, parent, r=0.006, color=None):
    """A bundle of wire as a smooth bevelled curve."""
    curve = bpy.data.curves.new("cable", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = r
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, pt in zip(spline.bezier_points, points):
        bp.co = pt
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("cable", curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(color or rubber())
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def capsule(a, b, r1, r2, m, parent, name="segment"):
    rod(a, b, r1, m, parent, r2=r2, name=name)
    ball(a, r1, m, parent, name + "_end")
    ball(b, r2, m, parent, name + "_end")


def seam(at, direction, r, parent, depth=0.006):
    """A dark panel line running round a part."""
    p = Vector(at)
    ring(p, r, depth, rubber(), parent, rot=Vector(direction).to_track_quat("Z", "Y").to_euler(), name="seam")


def bellows(a, b, r, n, parent, m=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    for i in range(n):
        p = a.lerp(b, (i + 0.5) / n)
        ring(p, r, r * 0.3, m or rubber(), parent, rot=d.to_track_quat("Z", "Y").to_euler(), name="bellows")


def pivot(at, r, parent, axis=(1, 0, 0)):
    """A steel ball joint with a bolt through it."""
    ball(at, r, steel(), parent, "joint")
    p = Vector(at)
    ax = Vector(axis)
    rod(p - ax * r * 1.25, p + ax * r * 1.25, r * 0.28, dark_steel(), parent, name="pin")


def screw(at, parent, r=0.0065):
    ball(at, (r, r, r * 0.55), dark_steel(), parent, "screw")


def hand(color, fingers=4, size=0.06, nail=None):
    size *= 1.22
    """A moulded hand: hard palm, jointed fingers with a dark rubber joint between each segment."""
    skin = plastic("hand_%d%d%d" % tuple(int(c * 9) for c in color), color, rough=0.3, coat=0.4)

    def make(at, parent, s):
        x, y, z = at
        ball((x, y - 0.005, z - size * 0.95), (size * 1.15, size * 0.62, size * 1.05), skin, parent, "palm")
        ring((x, y, z + size * 0.1), size * 0.9, size * 0.14, rubber(), parent, name="wrist_ring")
        for k in range(fingers):
            fx = x + ((k - (fingers - 1) / 2) * size * 0.7) * (1 if s > 0 else -1)
            length = size * (0.8 if fingers == 3 else (0.7 + 0.12 * (1 - abs(k - 1.5) / 1.5)))
            p = Vector((fx, y - 0.005, z - size * 1.7))
            for seg in range(3):
                q = p + Vector((0, -size * 0.12 * seg, -length * (1.0 - seg * 0.15)))
                capsule(p, q, size * 0.36 * (1 - seg * 0.1), size * 0.34 * (1 - seg * 0.1), skin, parent, "finger")
                if seg < 2:
                    ball(q, size * 0.24, rubber(), parent, "knuckle")
                    ring(q, size * 0.33, size * 0.035, steel(), parent, rot=(math.pi / 2, 0, 0), name="finger_band")
                p = q
            if nail:
                ball(p + Vector((0, -size * 0.1, -size * 0.12)), (size * 0.22, size * 0.2, size * 0.3), nail, parent, "claw")
        thumb0 = Vector((x - s * size * 0.95, y - 0.01, z - size * 0.9))
        thumb1 = thumb0 + Vector((-s * size * 0.5, -size * 0.45, -size * 0.9))
        capsule(thumb0, thumb1, size * 0.32, size * 0.28, skin, parent, "thumb")
    return make


def limb(root, who, s, shoulder, elbow, wrist, r1, r2, upper, fore, hand_fn):
    """An arm: steel shoulder ball, a shell, a bellows elbow on a bolted joint, a shell, a hand."""
    side = "l" if s < 0 else "r"
    mir = lambda p: (s * p[0], p[1], p[2])
    j1 = empty(f"{who}_arm_{side}", mir(shoulder), root)
    j2 = empty(f"{who}_fore_{side}", mir(elbow), j1)
    sh, el, wr = Vector(mir(shoulder)), Vector(mir(elbow)), Vector(mir(wrist))
    ball(sh, r1 * 1.12, upper, j1, "shoulder")
    ring(sh + (el - sh).normalized() * r1 * 0.95, r1 * 0.98, 0.006, rubber(), j1, rot=aim(sh, el), name="shoulder_gap")
    d1 = (el - sh).normalized()
    capsule(sh + d1 * r1 * 0.9, el - d1 * r1 * 0.9, r1, r1 * 0.88, upper, j1, "upper_arm")
    seam(sh + d1 * (el - sh).length * 0.55, d1, r1 * 0.97, j1)
    ball(el, r1 * 1.0, upper, j2, "elbow")
    ring(el - d1 * r1 * 0.78, r1 * 0.9, 0.006, rubber(), j2, rot=aim(sh, el), name="elbow_gap")
    for sgn in (-1, 1):
        ball(el + Vector((sgn * r1 * 0.98, 0, 0)), r1 * 0.2, steel(), j2, "elbow_bolt")
    d2 = (wr - el).normalized()
    capsule(el + d2 * r1 * 0.2, wr - d2 * r2 * 0.6, r1 * 0.86, r2, fore, j2, "forearm")
    seam(el + d2 * (wr - el).length * 0.6, d2, r2 * 1.02, j2)
    for k in range(2):
        screw(el + d2 * r1 * 0.5 + Vector((s * r1 * 0.85, 0, 0)) * (1 if k else -1), j2)
    ring(wr - d2 * r2 * 0.4, r2 * 1.05, 0.009, dark_steel(), j2, rot=aim(wr, el), name="wrist_band")
    hand_fn(mir(wrist), j2, s)
    return j1, j2


def leg(root, s, hip, ankle, r, trouser, foot_fn):
    """Thigh and shin over a bellows knee; the hip is a joint under the waist shell."""
    mir = lambda p: (s * p[0], p[1], p[2])
    h, a = Vector(mir(hip)), Vector(mir(ankle))
    knee = h.lerp(a, 0.5)
    ball(h, r * 1.0, trouser, root, "hip")
    d = (a - h).normalized()
    capsule(h + d * r * 0.8, knee - d * r * 0.55, r, r * 0.94, trouser, root, "thigh")
    ball(knee, r * 0.98, trouser, root, "knee")
    ring(knee - d * r * 0.7, r * 0.9, 0.006, rubber(), root, rot=aim(h, a), name="knee_gap")
    for sgn in (-1, 1):
        ball(knee + Vector((sgn * r * 0.96, 0, 0)), r * 0.2, steel(), root, "knee_bolt")
    capsule(knee + d * r * 0.55, a - d * r * 0.5, r * 0.9, r * 0.72, trouser, root, "shin")
    seam(h.lerp(a, 0.28), d, r * 1.0, root)
    foot_fn(mir(ankle), s)


def boot(color, spur=False, length=0.3, height=0.16):
    shell = leather("boot_%d%d%d" % tuple(int(c * 9) for c in color), color)
    sole = _principled("sole", (0.03, 0.025, 0.02), 0.7, 0.0, 0.0, 0.1, 100.0, jitter=0)

    def make(at, s):
        x, y, z = at
        ball((x, y, 0.155), 0.075, steel(), root_of(), "ankle")
        box((x, y - length * 0.28, height * 0.42), (0.19, length * 1.15, height * 0.85), shell, root_of(), "boot", bevel=0.045)
        box((x, y - length * 0.28, 0.014), (0.2, length * 1.17, 0.03), sole, root_of(), "sole", bevel=0.01)
        box((x, y + 0.1, 0.035), (0.18, 0.1, 0.05), sole, root_of(), "heel", bevel=0.01)
        capsule((x, y + 0.02, z + 0.17), (x, y + 0.02, 0.12), 0.078, 0.084, shell, root_of(), "shaft")
        ring((x, y + 0.02, z + 0.17), 0.082, 0.009, brass(), root_of(), name="boot_trim")
        if spur:
            rod((x, y + 0.095, 0.07), (x, y + 0.2, 0.07), 0.012, brass(), root_of(), name="spur")
            ring((x, y + 0.205, 0.07), 0.024, 0.004, brass(), root_of(), rot=(0, math.pi / 2, 0), name="rowel")
            for k in range(6):
                a = k * math.tau / 6
                rod((x, y + 0.205, 0.07), (x, y + 0.205 + math.cos(a) * 0.032, 0.07 + math.sin(a) * 0.032), 0.003, brass(), root_of(), name="rowel_point")
    return make


def eye(loc, r, parent, iris=(0.9, 0.55, 0.12), lid=None, lid_tilt=0.0, brow=None, lashes=False):
    """A glass eye in a dark bezel, with a mechanical upper lid on its own pin."""
    x, y, z = loc
    r *= 1.18
    ring((x, y - r * 0.3, z), r * 1.1, r * 0.07, lid or rubber(), parent, rot=(math.pi / 2, 0, 0), name="bezel")
    ball((x, y + r * 0.1, z), (r * 1.05, r * 0.9, r * 1.05), black(), parent, "socket")
    ball(loc, (r, r * 0.85, r), paint("eye_white", (0.95, 0.94, 0.9), rough=0.12, coat=1.0, emit=0.5), parent, "eyeball")
    iris_m = paint("iris_%d%d" % (int(iris[0] * 99), int(iris[1] * 99)), iris, rough=0.1, coat=1.0, emit=0.45)
    ball((x, y - r * 0.74, z), (r * 0.62, r * 0.14, r * 0.62), iris_m, parent, "iris")
    ball((x, y - r * 0.82, z), (r * 0.28, r * 0.1, r * 0.28), black(), parent, "pupil")
    ball((x + r * 0.2, y - r * 0.88, z + r * 0.22), (r * 0.12, r * 0.04, r * 0.12),
         paint("catchlight", (1, 1, 1), rough=0.1, coat=0, emit=6.0), parent, "catchlight")
    ball((x, y - r * 0.3, z), (r * 1.04, r * 0.88, r * 1.04), glass(), parent, "cornea")
    if lid:
        ball((x, y - r * 0.18, z + r * 0.78), (r * 1.1, r * 0.95, r * 0.55), lid, parent, "upper_lid", rot=(0, lid_tilt, 0))
    if brow:
        rod((x - r * 1.1, y - r * 0.3, z + r * 1.35 - lid_tilt * r), (x + r * 1.1, y - r * 0.3, z + r * 1.35 + lid_tilt * r), r * 0.14, brow, parent, name="brow")
    if lashes:
        for k in range(5):
            a = 0.35 + k * 0.6
            rod((x + math.cos(a) * r * 1.05, y - r * 0.55, z + math.sin(a) * r * 1.05),
                (x + math.cos(a) * r * 1.5, y - r * 0.65, z + math.sin(a) * r * 1.5), r * 0.035, black(), parent, name="lash")


def cheek(at, parent, r=0.05, color=(0.85, 0.12, 0.12)):
    """A round rosy cheek, a glossy disc set into the face."""
    x, y, z = at
    ball(at, (r, r * 0.35, r * 0.9), vinyl("cheek_%d" % int(color[0] * 99), color), parent, "cheek", rot=(0, 0, -math.copysign(0.4, x)))


def jaw_hinge(at, parent, r=0.03):
    """The exposed pin where a jaw swings, on both cheeks."""
    for s in (-1, 1):
        x, y, z = at
        ball((s * x, y, z), r, steel(), parent, "hinge")
        rod((s * x - s * r, y, z), (s * x + s * r * 1.3, y, z), r * 0.45, dark_steel(), parent, name="hinge_pin")


def torso(root, plate, base, z_waist, z_chest, w, d, seams=True, secs=None):
    """Chest shell and pelvis shell joined by a bellows waist on a steel spine."""
    if secs:
        loft("chest", secs, plate, root, power=2.6)
        band(secs, z_waist + 0.2, root)
        band(secs, secs[-2][0], root)
    else:
        ball((0, 0, z_chest), (w, d, (z_chest - z_waist) * 0.62 + 0.1), plate, root, "chest")
    ball((0, 0, z_waist - 0.04), (w * 0.82, d * 0.85, 0.13), base, root, "pelvis")
    rod((0, 0, z_waist - 0.02), (0, 0, z_waist + 0.16), w * 0.5, dark_steel(), root, name="waist")
    rod((0, 0, z_waist - 0.04), (0, 0, z_waist + 0.2), w * 0.14, dark_steel(), root, name="spine")
    if seams:
        seam((0, 0, z_waist + 0.2), (0, 0, 1), w * 0.84, root)
        for sgn in (-1, 1):
            for k in range(2):
                screw((sgn * w * 0.5, -d * 0.82, z_chest - 0.08 + k * 0.2), root)


# --- Ricky the Rooster ------------------------------------------------------

def ricky():
    root = begin("ricky")
    red = plastic("rooster_red", (0.5, 0.02, 0.02), coat=0.6)
    gold = plastic("rooster_gold", (0.78, 0.48, 0.04), coat=0.55)
    cream = plastic("rooster_cream", (0.9, 0.82, 0.64), rough=0.35)
    teal = plastic("rooster_teal", (0.02, 0.3, 0.28), coat=0.6)
    vest = plastic("ricky_vest", (0.05, 0.13, 0.36), coat=0.55)
    denim = plastic("ricky_denim", (0.14, 0.22, 0.4), rough=0.5, coat=0.15)
    beak = plastic("beak_yellow", (0.95, 0.6, 0.04), rough=0.22, coat=0.8)
    comb = vinyl("rooster_comb", (0.7, 0.02, 0.03))
    for s in (-1, 1):
        leg(root, s, (0.12, 0, 0.98), (0.13, 0, 0.2), 0.11, denim, boot((0.3, 0.12, 0.04), spur=True))
    torso(root, vest, denim, 0.98, 1.3, 0.3, 0.2, secs=[(1.0, 0.22, 0.16), (1.1, 0.27, 0.19), (1.3, 0.31, 0.21), (1.5, 0.3, 0.2), (1.6, 0.2, 0.14), (1.66, 0.08, 0.06)])
    ball((0, -0.13, 1.42), (0.19, 0.09, 0.12), cream, root, "chest_feathers")
    box((0, -0.255, 1.22), (0.035, 0.012, 0.5), black(), root, "vest_placket", bevel=0)
    for k in range(4):
        ball((0, -0.265, 1.4 - k * 0.11), 0.017, brass(), root, "button")
    ring((0, 0, 1.02), 0.255, 0.028, leather("belt", (0.1, 0.06, 0.03)), root, name="belt")
    box((0, -0.255, 1.02), (0.09, 0.02, 0.07), brass(), root, "buckle", bevel=0.005)
    ball((0.13, -0.265, 1.43), (0.03, 0.01, 0.035), paint("pin_white", (0.95, 0.95, 0.9), coat=1), root, "bowling_pin_badge")
    # Tail fan: moulded plates with a raised spine each.
    cols = [red, gold, teal, red, gold, teal, red]
    for k in range(7):
        a = (k - 3) * 0.3
        c = Vector((math.sin(a) * 0.28, 0.3 + abs(a) * 0.1, 1.12 + math.cos(a) * 0.3))
        ball(c, (0.06, 0.012, 0.4), cols[k], root, "tail_feather", rot=(-0.35, a, 0))
        ball(c + Vector((0, -0.01, 0)), (0.012, 0.012, 0.38), dark_steel(), root, "tail_spine", rot=(-0.35, a, 0))
    for s in (-1, 1):
        limb(root, "ricky", s, (0.34, 0, 1.52), (0.5, -0.02, 1.2), (0.46, -0.16, 0.95), 0.105, 0.088, red, gold, hand((0.95, 0.6, 0.04), fingers=3))
        for k in range(4):
            ball((s * (0.55 + k * 0.004), 0.0 + k * 0.025, 1.38 - k * 0.085), (0.016, 0.09, 0.07), gold if k % 2 == 0 else teal, root, "wing_plate", rot=(0, 0, -s * 0.15))
    # Neck on a bellows; head with a split beak.
    rod((0, 0, 1.58), (0, -0.02, 1.72), 0.07, dark_steel(), root, name="neck")
    rod((0, 0, 1.55), (0, -0.02, 1.7), 0.04, dark_steel(), root, name="neck_post")
    head = empty("ricky_head", (0, -0.03, 1.72), root)
    skull = [(1.69, 0.08, 0.09, 0, -0.04), (1.76, 0.155, 0.165, 0, -0.04), (1.86, 0.2, 0.21, 0, -0.04), (1.96, 0.18, 0.19, 0, -0.04), (2.04, 0.1, 0.11, 0, -0.04), (2.08, 0.03, 0.03, 0, -0.04)]
    loft("head", skull, cream, head, power=2.2)
    band(skull, 1.99, head)
    band(skull, 1.76, head)
    ball((0, -0.0, 2.0), (0.03, 0.03, 0.03), dark_steel(), head, "crown_bolt")
    for k, (x, z, r_) in enumerate(((0, 2.07, 0.075), (-0.07, 2.04, 0.065), (0.07, 2.04, 0.065), (-0.12, 1.99, 0.05), (0.12, 1.99, 0.05))):
        ball((x, -0.03, z), (r_, r_ * 0.5, r_ * 1.2), comb, head, "comb")
    ball((0, -0.2, 1.7), (0.032, 0.022, 0.07), comb, head, "wattle")
    rod((0, -0.2, 1.84), (0, -0.46, 1.78), 0.075, beak, head, r2=0.012, name="beak_upper")
    jaw = empty("ricky_jaw", (0, -0.2, 1.8), head)
    rod((0, -0.2, 1.8), (0, -0.4, 1.75), 0.055, beak, jaw, r2=0.012, name="beak_lower")
    jaw_hinge((0.185, -0.1, 1.84), head, 0.018)
    for s in (-1, 1):
        eye((s * 0.13, -0.17, 1.9), 0.062, head, lid=cream, lid_tilt=-s * 0.18, brow=None)
        cheek((s * 0.15, -0.16, 1.78), head, 0.032)
    head.scale = (1.12, 1.12, 1.12)
    return root


# --- Sally the Sow ----------------------------------------------------------

def sally():
    root = begin("sally")
    pink = vinyl("sow_pink", (0.88, 0.45, 0.5))
    shell = plastic("sow_shell", (0.88, 0.46, 0.5), coat=0.55)
    dark = vinyl("sow_dark", (0.7, 0.3, 0.36))
    dress = gingham("sally_gingham", (0.95, 0.93, 0.9), (0.5, 0.1, 0.13))
    apron = plastic("sally_apron", (0.95, 0.94, 0.9), rough=0.4)
    shoe = leather("sally_shoe", (0.4, 0.04, 0.05))
    for s in (-1, 1):
        h, a = Vector((s * 0.12, 0, 0.55)), Vector((s * 0.12, 0, 0.12))
        capsule(h, a, 0.085, 0.07, shell, root, "leg")
        pivot(Vector((s * 0.12, 0, 0.35)), 0.05, root)
        ball((s * 0.12, 0, 0.13), 0.06, steel(), root, "ankle")
        box((s * 0.12, -0.07, 0.05), (0.15, 0.3, 0.1), shoe, root, "shoe", bevel=0.045)
        ring((s * 0.12, -0.04, 0.085), 0.058, 0.006, brass(), root, name="strap")
    # A moulded skirt, bodice and apron over a bellows waist.
    rod((0, 0, 0.32), (0, 0, 1.08), 0.55, dress, root, r2=0.24, name="skirt")
    ring((0, 0, 0.34), 0.545, 0.018, apron, root, name="hem")
    loft("bodice", [(1.06, 0.2, 0.15), (1.14, 0.27, 0.2), (1.28, 0.3, 0.22), (1.4, 0.22, 0.16), (1.46, 0.09, 0.07)], dress, root, power=2.4)
    box((0, -0.22, 0.72), (0.4, 0.024, 0.55), apron, root, "apron", bevel=0.02, rot=(0.12, 0, 0))
    ball((0, -0.2, 1.26), (0.17, 0.05, 0.12), apron, root, "bib")
    ring((0, 0.0, 0.7), 0.3, 0.02, plastic("sally_sash", (0.5, 0.08, 0.1)), root, name="sash")
    for k in range(11):
        a = math.pi * (k + 0.5) / 11
        ball((math.cos(a) * 0.17, -math.sin(a) * 0.15, 1.42), (0.017, 0.017, 0.032), paint("pin_white", (0.95, 0.95, 0.9), coat=1), root, "necklace_pin")
    for s in (-1, 1):
        limb(root, "sally", s, (0.3, 0, 1.3), (0.42, -0.04, 1.05), (0.4, -0.18, 0.88) if s > 0 else (0.28, -0.3, 1.0), 0.092, 0.078, shell, shell,
             hand((0.95, 0.94, 0.9), fingers=4, size=0.052))
    box((-0.28, -0.34, 0.99), (0.5, 0.36, 0.025), steel(), root, "tray", bevel=0.01)
    for k, (dx, dy) in enumerate(((-0.12, -0.05), (0.1, -0.06), (0.0, 0.08))):
        rod((-0.28 + dx, -0.34 + dy, 1.0), (-0.28 + dx, -0.34 + dy, 1.05), 0.07, plastic("pie_crust", (0.75, 0.48, 0.17), rough=0.55, coat=0.1), root, name="pie")
        rod((-0.28 + dx, -0.34 + dy, 1.045), (-0.28 + dx, -0.34 + dy, 1.055), 0.052, plastic("pie_fill%d" % k, [(0.5, 0.04, 0.08), (0.7, 0.28, 0.05), (0.2, 0.1, 0.35)][k], rough=0.12, coat=1), root, name="filling")
    rod((0, 0, 1.42), (0, -0.02, 1.56), 0.075, dark_steel(), root, name="neck")
    rod((0, 0, 1.4), (0, -0.02, 1.54), 0.04, dark_steel(), root, name="neck_post")
    head = empty("sally_head", (0, -0.03, 1.55), root)
    skull = [(1.5, 0.1, 0.1, 0, -0.04), (1.58, 0.2, 0.19, 0, -0.04), (1.7, 0.26, 0.25, 0, -0.04), (1.81, 0.245, 0.235, 0, -0.04), (1.89, 0.16, 0.16, 0, -0.04), (1.93, 0.05, 0.05, 0, -0.04)]
    loft("head", skull, shell, head, power=2.2)
    band(skull, 1.58, head)
    ball((0, -0.015, 1.9), (0.03, 0.03, 0.03), dark_steel(), head, "crown_bolt")
    loft("snout", [(-0.18, 0.125, 0.105, 0, 1.665), (-0.28, 0.12, 0.1, 0, 1.665), (-0.335, 0.108, 0.09, 0, 1.665)], dark, head, axis="y", power=2.2)
    ring((0, -0.2, 1.66), 0.122, 0.006, rubber(), head, rot=(math.pi / 2, 0, 0), name="snout_seam")
    for s in (-1, 1):
        ball((s * 0.038, -0.335, 1.655), (0.022, 0.01, 0.03), black(), head, "nostril")
        eye((s * 0.115, -0.2, 1.76), 0.058, head, iris=(0.2, 0.45, 0.8), lid=shell, lid_tilt=s * 0.15, lashes=True)
        ball((s * 0.22, -0.02, 1.86), (0.11, 0.04, 0.17), dark, head, "ear", rot=(0.1, s * 0.5, 0))
        pivot((s * 0.2, -0.02, 1.8), 0.02, head, axis=(0, 1, 0))
        cheek((s * 0.14, -0.18, 1.68), head, 0.045, (0.9, 0.25, 0.3))
    jaw = empty("sally_jaw", (0, -0.15, 1.63), head)
    ball((0, -0.3, 1.6), (0.07, 0.04, 0.012), paint("sow_mouth", (0.2, 0.02, 0.03), rough=0.6, coat=0), jaw, "mouth")
    jaw_hinge((0.2, -0.1, 1.64), head, 0.02)
    bow = plastic("sally_bow", (0.5, 0.08, 0.1), coat=0.7)
    ball((-0.1, -0.05, 1.93), (0.07, 0.04, 0.05), bow, head, "bow_l", rot=(0, 0.5, 0))
    ball((0.0, -0.05, 1.93), (0.07, 0.04, 0.05), bow, head, "bow_r", rot=(0, -0.5, 0))
    ball((-0.05, -0.05, 1.93), 0.028, bow, head, "bow_knot")
    head.scale = (1.1, 1.1, 1.1)
    return root


# --- Hank the Hound ---------------------------------------------------------

def hank():
    root = begin("hank")
    brown = plastic("hound_brown", (0.32, 0.14, 0.055), coat=0.5)
    deep = vinyl("hound_deep", (0.19, 0.075, 0.035))
    tan = plastic("hound_tan", (0.8, 0.6, 0.38), rough=0.36, coat=0.4)
    shirt = plastic("hank_shirt", (0.04, 0.28, 0.24), coat=0.55)
    cream = plastic("shoe_cream", (0.92, 0.88, 0.76), rough=0.25, coat=0.8)
    red = plastic("shoe_red", (0.58, 0.04, 0.04), rough=0.25, coat=0.8)
    bandana = plastic("hank_bandana", (0.62, 0.03, 0.03), rough=0.5, coat=0.2)
    for s in (-1, 1):
        h, a = Vector((s * 0.11, 0, 0.8)), Vector((s * 0.11, -0.01, 0.15))
        ball(h, 0.085, brown, root, "hip")
        knee = h.lerp(a, 0.5)
        capsule(h - Vector((0, 0, 0.06)), knee + Vector((0, 0, 0.06)), 0.095, 0.085, brown, root, "thigh")
        ball(knee, 0.082, brown, root, "knee")
        capsule(knee - Vector((0, 0, 0.06)), a + Vector((0, 0, 0.04)), 0.082, 0.07, brown, root, "shin")
        ball((s * 0.11, -0.01, 0.14), 0.056, steel(), root, "ankle")
        box((s * 0.11, -0.06, 0.06), (0.14, 0.28, 0.12), cream, root, "shoe", bevel=0.05)
        box((s * 0.11, -0.13, 0.065), (0.145, 0.1, 0.1), red, root, "shoe_toe", bevel=0.04)
        ball((s * 0.11, 0.0, 0.11), (0.07, 0.06, 0.04), red, root, "heel")
        for k in range(3):
            screw((s * 0.11 + (k - 1) * 0.03, -0.08, 0.125), root)
    torso(root, brown, brown, 0.82, 1.15, 0.3, 0.215, secs=[(0.82, 0.2, 0.15), (0.95, 0.25, 0.18), (1.1, 0.29, 0.21), (1.3, 0.3, 0.22), (1.45, 0.23, 0.17), (1.52, 0.1, 0.08)])
    loft("shirt", [(0.98, 0.262, 0.19), (1.1, 0.298, 0.218), (1.3, 0.308, 0.226), (1.44, 0.24, 0.18), (1.49, 0.14, 0.11)], shirt, root, power=2.6)
    ring((0, 0, 1.43), 0.215, 0.02, shirt, root, name="collar")
    ball((0, -0.07, 1.4), (0.14, 0.1, 0.08), tan, root, "chest_patch")
    box((0, -0.245, 1.1), (0.06, 0.012, 0.6), cream, root, "placket", bevel=0)
    for k in range(4):
        ball((0, -0.255, 1.3 - k * 0.12), 0.017, cream, root, "button")
    prev = Vector((0, 0.18, 0.95))
    for k in range(6):
        nxt = Vector((0, 0.18 + k * 0.05, 0.95 + math.sin(k * 0.55) * 0.18 + k * 0.05))
        capsule(prev, nxt, 0.045 - k * 0.003, 0.042 - k * 0.003, brown, root, "tail")
        if k:
            ball(prev, 0.032, rubber(), root, "tail_joint")
        prev = nxt
    for s in (-1, 1):
        limb(root, "hank", s, (0.3, 0, 1.4), (0.42, -0.03, 1.12), (0.4, -0.12, 0.88), 0.09, 0.076, brown, brown, hand((0.32, 0.14, 0.055), fingers=3, size=0.052))
    rod((0, 0, 1.48), (0, -0.04, 1.6), 0.08, dark_steel(), root, name="neck")
    rod((0, 0, 1.46), (0, -0.04, 1.58), 0.045, dark_steel(), root, name="neck_post")
    head = empty("hank_head", (0, -0.03, 1.6), root)
    skull = [(1.6, 0.1, 0.11, 0, -0.06), (1.67, 0.175, 0.19, 0, -0.06), (1.76, 0.2, 0.22, 0, -0.06), (1.85, 0.185, 0.2, 0, -0.06), (1.91, 0.11, 0.12, 0, -0.06), (1.94, 0.04, 0.04, 0, -0.06)]
    loft("head", skull, brown, head, power=2.2)
    band(skull, 1.67, head)
    loft("muzzle", [(-0.15, 0.105, 0.095, 0, 1.675), (-0.3, 0.105, 0.088, 0, 1.67), (-0.43, 0.07, 0.065, 0, 1.675)], tan, head, axis="y", power=2.2)
    ring((0, -0.12, 1.68), 0.11, 0.005, rubber(), head, rot=(math.pi / 2, 0, 0), name="muzzle_seam")
    ball((0, -0.43, 1.69), (0.055, 0.035, 0.04), black(), head, "nose")
    ball((0, -0.1, 1.78), (0.07, 0.1, 0.05), deep, head, "brow_patch")
    for s in (-1, 1):
        eye((s * 0.09, -0.235, 1.78), 0.054, head, iris=(0.45, 0.28, 0.08), lid=brown, lid_tilt=s * 0.3)
        ball((s * 0.215, -0.04, 1.62), (0.06, 0.1, 0.24), deep, head, "ear", rot=(0, s * 0.12, 0))
        cheek((s * 0.15, -0.14, 1.66), head, 0.04, (0.8, 0.2, 0.12))
        pivot((s * 0.21, -0.04, 1.8), 0.022, head, axis=(0, 1, 0))
    jaw = empty("hank_jaw", (0, -0.12, 1.63), head)
    ball((0, -0.25, 1.6), (0.085, 0.16, 0.03), tan, jaw, "lower_jaw")
    ball((0, -0.3, 1.64), (0.08, 0.12, 0.015), paint("hound_mouth", (0.2, 0.02, 0.03), rough=0.6, coat=0), jaw, "mouth")
    ball((0, -0.35, 1.598), (0.025, 0.04, 0.012), vinyl("tongue", (0.72, 0.2, 0.25)), jaw, "tongue")
    tooth = paint("tooth", (0.95, 0.92, 0.85), rough=0.15, coat=1)
    for s in (-1, 1):
        for k in range(4):
            box((s * 0.045, -0.4 + k * 0.045, 1.628), (0.012, 0.014, 0.02), tooth, jaw, "tooth", bevel=0.002)
    jaw_hinge((0.19, -0.08, 1.64), head, 0.022)
    bpy.context.view_layer.update()
    # The bandana: a moulded ring of cloth with a folded point in front.
    loft("bandana_roll", [(1.42, 0.15, 0.13, 0, -0.01), (1.48, 0.165, 0.145, 0, -0.01), (1.54, 0.12, 0.105, 0, -0.01)], bandana, root, power=2.2)
    tri = bpy.data.meshes.new("bandana_point")
    tri.from_pydata([(-0.17, -0.1, 1.47), (0.17, -0.1, 1.47), (0.0, -0.2, 1.27), (-0.07, -0.16, 1.46), (0.07, -0.16, 1.46)], [], [(0, 3, 2), (3, 4, 2), (4, 1, 2)])
    tri.update()
    tob = bpy.data.objects.new("bandana_point", tri)
    bpy.context.scene.collection.objects.link(tob)
    sol = tob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.012
    bbb_lib._finish(tob, bandana, root, "bandana_point")
    head.scale = (1.1, 1.1, 1.1)
    return root


# --- Barnaby (as he first appeared: a badger, spotless) ----------------------

def barnaby():
    root = begin("barnaby")
    white = plastic("badger_white", (0.8, 0.77, 0.7), rough=0.3, coat=0.5)
    dark = plastic("badger_dark", (0.03, 0.03, 0.035), rough=0.3, coat=0.5)
    jeans = plastic("barnaby_jeans", (0.08, 0.14, 0.27), rough=0.5, coat=0.15)
    shirt = plastic("barnaby_shirt", (0.55, 0.04, 0.04), rough=0.3, coat=0.6)
    cream = plastic("barnaby_cream", (0.93, 0.88, 0.74), rough=0.38, coat=0.4)
    hat = leather("barnaby_hat", (0.52, 0.36, 0.18))
    for s in (-1, 1):
        leg(root, s, (0.16, 0, 1.0), (0.17, 0, 0.2), 0.138, jeans, boot((0.36, 0.18, 0.07), spur=True, length=0.34))
    chest = [(1.0, 0.3, 0.2), (1.12, 0.34, 0.225), (1.32, 0.38, 0.25), (1.52, 0.4, 0.25), (1.7, 0.39, 0.235), (1.82, 0.3, 0.19), (1.9, 0.13, 0.1)]
    torso(root, shirt, jeans, 1.0, 1.45, 0.36, 0.25, secs=chest)
    loft("yoke", [(1.64, 0.392, 0.238), (1.7, 0.397, 0.24), (1.82, 0.31, 0.2), (1.9, 0.135, 0.105)], cream, root, power=2.6)
    box((0, -0.255, 1.4), (0.07, 0.012, 0.6), cream, root, "stripe", bevel=0)
    for k in range(5):
        ball((0, -0.265, 1.68 - k * 0.12), 0.016, paint("button_w", (0.95, 0.95, 0.9), coat=1), root, "button")
    ring((0, 0, 1.03), 0.3, 0.032, leather("belt2", (0.12, 0.07, 0.03)), root, name="belt")
    box((0, -0.3, 1.03), (0.12, 0.02, 0.08), brass(), root, "buckle", bevel=0.005)
    ring((0, -0.08, 1.86), 0.12, 0.01, leather("bolo_cord", (0.1, 0.06, 0.03)), root, rot=(0.25, 0, 0), name="bolo_cord")
    ball((0, -0.24, 1.72), (0.035, 0.015, 0.045), paint("turquoise", (0.05, 0.55, 0.5), rough=0.15, coat=1), root, "bolo_stone")
    for s in (-1, 1):
        limb(root, "barnaby", s, (0.42, 0, 1.8), (0.6, 0, 1.3), (0.54, -0.2, 0.9), 0.118, 0.1, shirt, dark, hand((0.8, 0.77, 0.7), fingers=4, size=0.064))
        ring((s * 0.57, -0.08, 1.15), 0.09, 0.015, cream, root, rot=(0.0, math.pi / 2, 0), name="cuff")
    rod((0, 0, 1.88), (0, -0.04, 2.02), 0.1, dark_steel(), root, name="neck")
    rod((0, 0, 1.85), (0, -0.04, 2.0), 0.055, dark_steel(), root, name="neck_post")
    head = empty("barnaby_head", (0, -0.05, 2.0), root)
    skull = [(1.99, 0.1, 0.11, 0, -0.12), (2.05, 0.19, 0.21, 0, -0.12), (2.13, 0.235, 0.255, 0, -0.12), (2.23, 0.245, 0.262, 0, -0.12), (2.33, 0.225, 0.24, 0, -0.1), (2.41, 0.16, 0.17, 0, -0.08), (2.46, 0.06, 0.07, 0, -0.07)]
    loft("head", skull, white, head, power=2.2)
    band(skull, 2.05, head)
    loft("snout", [(-0.2, 0.13, 0.115, 0, 2.17), (-0.33, 0.105, 0.095, 0, 2.165), (-0.48, 0.07, 0.065, 0, 2.158), (-0.55, 0.05, 0.048, 0, 2.152)], white, head, axis="y", power=2.2)
    ball((0, -0.575, 2.15), (0.052, 0.04, 0.04), black(), head, "nose")
    for s in (-1, 1):
        ball((s * 0.13, -0.1, 2.24), (0.07, 0.24, 0.12), dark, head, "stripe", rot=(0.1, s * 0.12, s * 0.1))
        eye((s * 0.115, -0.375, 2.24), 0.062, head, iris=(0.85, 0.58, 0.18), lid=white, lid_tilt=s * 0.25)
        ball((s * 0.2, 0.0, 2.38), (0.08, 0.04, 0.09), dark, head, "ear")
    jaw = empty("barnaby_jaw", (0, -0.1, 2.08), head)
    rod((0, -0.2, 2.005), (0, -0.5, 2.02), 0.095, white, jaw, r2=0.05, name="lower_jaw")
    ball((0, -0.38, 2.08), (0.1, 0.17, 0.03), paint("badger_mouth", (0.03, 0.005, 0.005), rough=0.6, coat=0), jaw, "mouth")
    tooth = paint("tooth", (0.95, 0.92, 0.85), rough=0.15, coat=1)
    for row, z in ((0, 2.1), (1, 2.052)):
        for k in range(6):
            for s in (-1, 1):
                ball((s * (0.052 + 0.011 * k), -0.49 + 0.045 * k, z), (0.011, 0.016, 0.017), tooth, jaw, "tooth")
        for x in (-0.025, 0, 0.025):
            ball((x, -0.525, z), (0.011, 0.014, 0.017), tooth, jaw, "tooth")
    jaw_hinge((0.2, -0.04, 2.1), head, 0.025)
    rod((0, -0.08, 2.4), (0, -0.08, 2.43), 0.43, hat, head, r2=0.39, name="brim")
    rod((0, -0.08, 2.42), (0, -0.08, 2.62), 0.2, hat, head, r2=0.17, name="crown")
    ball((0, -0.08, 2.62), (0.17, 0.2, 0.05), hat, head, "crown_top")
    ring((0, -0.08, 2.46), 0.2, 0.018, leather("hat_band", (0.12, 0.06, 0.03)), head, name="hat_band")
    box((0, -0.285, 2.46), (0.07, 0.015, 0.05), brass(), head, "hat_buckle", bevel=0.006)
    head.rotation_euler = (0.04, 0, 0)
    head.scale = (1.1, 1.1, 1.1)
    return root


def ricky_sculpted():
    import bbb_barn_ricky
    return bbb_barn_ricky.ricky()


def ricky_real():
    import bbb_barn_rooster
    return bbb_barn_rooster.rooster()


def sally_sow():
    import bbb_barn_sow
    return bbb_barn_sow.sow()


CAST = {"ricky": ricky_real, "sally": sally_sow, "hank": hank, "barnaby": barnaby}
FACE_HEIGHT = {"ricky": 0.98, "sally": 1.36, "hank": 1.7, "barnaby": 2.22}
