"""Shared Blender helpers for Barnaby's Bedtime Broadcast."""

import contextlib
import math
import random
import time

import bpy
from mathutils import Vector, noise

SCENE = "BBB"
FRESH = False # True builds things as new: own material names, hardly any grime (the cast poster).


def fresh_scene(name=SCENE):
    """Rebuild only our own scene; anything else in the file is left alone."""
    old = bpy.data.scenes.get(name)
    if old:
        for ob in list(old.objects):
            data = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if data and data.users == 0:
                bpy.data.batch_remove([data])
        scene = old
    else:
        scene = bpy.data.scenes.new(name)
    if scene.world is None:
        scene.world = bpy.data.worlds.new(name)
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.01, 0.012, 0.012, 1)
        bg.inputs[1].default_value = 0.4
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    if bpy.context.window:
        bpy.context.window.scene = scene
    return scene


def mat(name, color, rough=0.85, metal=0.0, grime=0.6, scale=5.0, emit=0.0, bump_strength=0.35):
    """Base colour broken up by dark, noisy grime and a light bump."""
    if FRESH:
        name, grime, bump_strength = "new_" + name, grime * 0.15, bump_strength * 0.4
    m = bpy.data.materials.get(name)
    if m and m.users:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 10
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*[c * (1 - grime) for c in color], 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (*color, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.02
    link = nt.links.new
    link(coord.outputs["Object"], noise.inputs["Vector"])
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], bsdf.inputs["Base Color"])
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bsdf.inputs["Normal"])
    return m


# --- Primitives -------------------------------------------------------------

ROUND_TOL = 0.001 # Metres a flat side may stray from the true curve.


def sides(radius, most, least=8):
    """How many sides a circle this big needs: a button needs far fewer than a barrel."""
    radius = abs(radius)
    if radius <= ROUND_TOL:
        return min(least, most)
    n = math.ceil(math.pi / math.acos(1 - ROUND_TOL / radius))
    return min(most, max(least, n + n % 2))

def _finish(ob, material, parent, name, smooth=True):
    ob.name = name
    if material:
        ob.data.materials.append(material)
    if smooth:
        for poly in ob.data.polygons:
            poly.use_smooth = True
    if parent:
        # Keep the world placement given to the primitive.
        bpy.context.view_layer.update()
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob



def sheet(loc, size, material, parent=None, rot=(0, 0, 0), name="sheet", seed=0, curl=1.0):
    """A sheet of paper lying where it fell: gently waved, a corner or two curled up off
    the floor. It never dips below loc. curl 0 keeps it nearly flat (for one under another)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=7, y_subdivisions=9, size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    rng = random.Random(seed)
    w, h = size[0], size[1]
    corners = rng.sample([(-1, -1), (1, -1), (-1, 1), (1, 1)], rng.choice((1, 1, 2)))
    lift = [rng.uniform(0.006, 0.022) * curl for _ in corners]
    fold = rng.uniform(-0.4, 0.4) # A crease left from being folded once.
    crease = rng.uniform(0.0, 0.004) * curl
    phase = Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0))
    for v in ob.data.vertices:
        u, t = v.co.x * 2, v.co.y * 2 # -1..1 across and along.
        z = 0.0
        for (cx, cy), up in zip(corners, lift):
            near = max(0.0, 1 - math.hypot(u - cx, t - cy) / 1.3)
            z += up * near ** 2.2
        z += crease * max(0.0, 1 - abs(t - fold) * 3)
        z += (noise.noise(phase + Vector((u * 1.3, t * 1.3, 0))) * 0.5 + 0.5) * 0.0025 * max(curl, 0.15)
        v.co = Vector((v.co.x * w, v.co.y * h, z))
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset = max(size[2], 0.0008), 1.0
    return _finish(ob, material, parent, name)


def crumple(ob, seed=0, amount=0.3):
    """Squash a ball into a crumpled lump: creased in and out at random, sharp-edged."""
    phase = Vector((seed * 3.7, seed * 1.3, seed * 2.1))
    for v in ob.data.vertices:
        d = v.co.normalized()
        bump = noise.noise(phase + d * 2.2) * 0.65 + noise.noise(phase + d * 6.0) * 0.35
        v.co = v.co * (1 + amount * bump)
    for poly in ob.data.polygons:
        poly.use_smooth = False
    return ob


def ball(loc, size, material, parent=None, name="ball", rot=(0, 0, 0)):
    scale = size if hasattr(size, "__len__") else (size,) * 3
    n = sides(max(map(abs, scale)), 32, 10)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=max(6, round(n * 0.625)), location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = scale
    return _finish(ob, material, parent, name)


def box(loc, size, material, parent=None, name="box", rot=(0, 0, 0), bevel=0.015):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = size
    if bevel:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments = bevel, 1 if bevel <= 0.004 else 2 # Too fine to see as round.
    return _finish(ob, material, parent, name, smooth=False)


def rod(a, b, r1, material, parent=None, r2=None, name="rod", verts=20):
    """Cylinder or cone from point a to point b."""
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(
        vertices=sides(max(r1, r1 if r2 is None else r2), verts), radius1=r1, radius2=r1 if r2 is None else r2,
        depth=(b - a).length, location=(a + b) / 2)
    ob = bpy.context.object
    ob.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return _finish(ob, material, parent, name)


def ring(loc, major, minor, material, parent=None, rot=(0, 0, 0), name="ring"):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, location=loc, rotation=rot,
        major_segments=sides(major + minor, 48, 16), minor_segments=sides(minor, 12, 6))
    return _finish(bpy.context.object, material, parent, name)


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.empty_display_size = 0.2
    bpy.context.view_layer.update()
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def blood_cloth(stage=2):
    """Pale cloth with a face soaking through from inside. stage: 1 faint, 2 clear, 3 soaked."""
    name = f"blood_cloth_{stage}"
    old = bpy.data.materials.get(name)
    if old:
        old.name = name + "_old"
    m = bpy.data.materials.new(name)
    if old:
        # Whatever wore the old one (the Understudy's head) wears the new one.
        old.user_remap(m)
        bpy.data.materials.remove(old)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    link = nt.links.new

    def math_node(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    coord = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5
    noise.inputs["Detail"].default_value = 8
    link(coord, noise.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    link(coord, sep.inputs[0])
    x, y, z = sep.outputs
    wobble = math_node("MULTIPLY", math_node("SUBTRACT", noise.outputs[0], 0.5), 1.3)

    def blot(cx, cz, rx, rz):
        """1 at the centre, 0 at the edge of an ellipse on the front of the head."""
        dx = math_node("DIVIDE", math_node("SUBTRACT", x, cx), rx)
        dz = math_node("DIVIDE", math_node("SUBTRACT", z, cz), rz)
        d = math_node("SQRT", math_node("ADD", math_node("MULTIPLY", dx, dx), math_node("MULTIPLY", dz, dz)))
        return math_node("SUBTRACT", 1.0, d)

    k = {1: 0.75, 2: 1.0, 3: 1.3}[stage]
    parts = [blot(-0.36, 0.26, 0.23 * k, 0.21 * k), blot(0.37, 0.2, 0.28 * k, 0.25 * k)]
    # Wide sagging smile: distance to one uneven curve, fading out at the corners.
    curve = math_node("ADD", math_node("MULTIPLY", math_node("MULTIPLY", x, x), 0.85),
                      math_node("ADD", math_node("MULTIPLY", x, 0.09), -0.52))
    off = math_node("DIVIDE", math_node("ABSOLUTE", math_node("SUBTRACT", z, curve)), 0.13 * k)
    side = math_node("POWER", math_node("DIVIDE", math_node("ABSOLUTE", x), 0.66), 4)
    parts.append(math_node("SUBTRACT", 1.0, math_node("ADD", off, side)))
    # Runs from the eyes and mouth.
    for cx, top, length in ((-0.4, 0.2, 0.3), (0.31, 0.15, 0.42), (0.45, 0.1, 0.24), (-0.2, -0.5, 0.26), (0.24, -0.5, 0.34)):
        parts.append(blot(cx, top - length * 0.5 * k, 0.035 * k, length * k * 0.8))
    mask = parts[0]
    for p in parts[1:]:
        mask = math_node("MAXIMUM", mask, p)
    mask = math_node("ADD", mask, wobble)
    mask = math_node("MULTIPLY", mask, math_node("LESS_THAN", y, 0.1))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.02, (0.56, 0.49, 0.38, 1)
    cr.elements[1].position, cr.elements[1].color = 0.75, (0.07, 0.002, 0.002, 1)
    for pos, col in ((0.07, (0.2, 0.075, 0.035, 1)), (0.2, (0.17, 0.012, 0.008, 1))):
        cr.elements.new(pos).color = col
    link(mask, ramp.inputs[0])
    # Old dirt and damp over the whole cloth.
    dirt = nt.nodes.new("ShaderNodeTexNoise")
    dirt.inputs["Scale"].default_value = 2.2
    dirt.inputs["Detail"].default_value = 12
    link(coord, dirt.inputs["Vector"])
    dirt_ramp = nt.nodes.new("ShaderNodeValToRGB")
    dirt_ramp.color_ramp.elements[0].position = 0.36
    dirt_ramp.color_ramp.elements[0].color = (0.2, 0.15, 0.1, 1)
    dirt_ramp.color_ramp.elements[1].position = 0.66
    dirt_ramp.color_ramp.elements[1].color = (0.85, 0.8, 0.7, 1)
    link(dirt.outputs[0], dirt_ramp.inputs[0])
    mix = nt.nodes.new("ShaderNodeVectorMath")
    mix.operation = "MULTIPLY"
    link(ramp.outputs[0], mix.inputs[0])
    link(dirt_ramp.outputs[0], mix.inputs[1])
    link(mix.outputs[0], bsdf.inputs["Base Color"])
    wet = nt.nodes.new("ShaderNodeMapRange")
    for i, v in enumerate((0.15, 0.5, 0.95, 0.16), start=1):
        wet.inputs[i].default_value = v
    link(mask, wet.inputs[0])
    link(wet.outputs[0], bsdf.inputs["Roughness"])
    weave = nt.nodes.new("ShaderNodeTexNoise")
    weave.inputs["Scale"].default_value = 70
    link(coord, weave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.inputs["Distance"].default_value = 0.01
    link(weave.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bsdf.inputs["Normal"])
    return m


# --- Lights and camera ------------------------------------------------------

def lamp(loc, target, energy, color=(1, 0.75, 0.42), size=0.6, kind="AREA"):
    data = bpy.data.lights.new("lamp", kind)
    data.energy, data.color = energy, color
    if kind == "AREA":
        data.size = size
    elif kind == "SPOT":
        data.spot_size, data.spot_blend = size, 0.6
    ob = bpy.data.objects.new("lamp", data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(loc, target, lens=35):
    data = bpy.data.cameras.new("cam")
    data.lens = lens
    ob = bpy.data.objects.new("cam", data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    return ob


def render(path):
    scene = bpy.context.scene
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path)
    for attempt in range(4):
        try:
            bpy.ops.render.render(write_still=True)
            return
        except RuntimeError as error:
            # Windows sometimes holds the old picture open for a moment (a scan or a preview).
            if "cannot save" not in str(error) or attempt == 3:
                raise
            time.sleep(2)


@contextlib.contextmanager
def cycles_gpu():
    """Let Cycles use the GPU, then put the user's preference back."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    old_type = prefs.compute_device_type
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    old_use = [(d, d.use) for d in prefs.devices]
    try:
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        yield
    finally:
        for d, use in old_use:
            d.use = use
        prefs.compute_device_type = old_type


def cycles_scene(scene, samples=96):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
