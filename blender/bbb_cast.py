"""The five original animatronics: torn shells over full endoskeletons.

Each character faces -Y, stands at the origin and hangs from an empty with its
name. "<name>_head" and "<name>_jaw" are the moving parts.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

import bbb_lib
from bbb_lib import ball, blood_cloth, box, empty, mat, ring, rod

# Built as new (bbb_lib.FRESH): only these holes of each shell are kept, the openings
# the costume was made with (eyes, mouth, neck, cuffs, hems); every rip is closed.
KEEP = {"owl_body": (1,), "owl_shawl": (0, 2), "owl_head": (0,), "owl_face": (0, 1, 3),
        "walrus_body": (3,), "walrus_bib": (1,), "walrus_upper": (0,), "walrus_fore": (0, 1), "walrus_leg": (0,),
        "walrus_head": (0, 1, 2), "walrus_jaw": (0,), "pango_head": (0, 1, 2), "pango_jaw": (0,),
        "badger_chest": (1,), "gown": (0, 1, 2, 3), "gown_sleeve": (0,), "badger_head": (0, 1, 2),
        "badger_stripe": (0, 1), "badger_jaw": (0,)}
GLOVE = (0.4, 0.36, 0.3) # Built as new: the covered limbs and mitts of whoever is being built.


def glove():
    return hide("h_glove_%d_%d_%d" % tuple(int(c * 99) for c in GLOVE), GLOVE)


# --- Materials --------------------------------------------------------------

def steel():
    return mat("endo_steel", (0.23, 0.2, 0.18), rough=0.36, metal=0.95, grime=0.8, scale=14)


def rust():
    return mat("endo_rust", (0.2, 0.085, 0.04), rough=0.75, metal=0.5, grime=0.75, scale=18)


def void():
    return mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0)


def rubber():
    return mat("worn_rubber", (0.045, 0.04, 0.037), rough=0.6, grime=0.5, scale=25)


def bone():
    return mat("enamel", (0.5, 0.42, 0.26), rough=0.2, grime=0.6, scale=16, bump_strength=0.03)


def hide(name, color, rough=0.9, fuzz=140.0):
    """Filthy fabric/rubber. The "torn" attribute blackens the edges of holes."""
    fresh = bbb_lib.FRESH
    if fresh:
        name = "new_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    link = nt.links.new
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    coord = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def tex(scale, detail):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        link(coord, n.inputs["Vector"])
        return n.outputs[0]

    def ramp(source, p0, c0, p1, c1):
        n = nt.nodes.new("ShaderNodeValToRGB")
        for e, p, c in zip(n.color_ramp.elements, (p0, p1), (c0, c1)):
            e.position, e.color = p, (*c, 1)
        link(source, n.inputs[0])
        return n.outputs[0]

    def times(a, b):
        n = nt.nodes.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        link(a, n.inputs[0])
        link(b, n.inputs[1])
        return n.outputs[0]

    base = ramp(tex(2.6, 14), 0.28, [c * (0.85 if fresh else 0.4) for c in color], 0.72, [c * (1.15 if fresh else 1) for c in color])
    specks = ramp(tex(38, 10), 0.3, (0.92, 0.9, 0.88) if fresh else (0.5, 0.44, 0.38), 0.6, (1, 1, 1))
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "torn"
    edge = ramp(attr.outputs["Fac"], 0.1, (1, 1, 1), 0.85, (0.07, 0.04, 0.03))
    link(times(times(base, specks), edge), bsdf.inputs["Base Color"])
    previous = None
    for scale, dist in ((fuzz, 0.004), (22, 0.012)):
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.7
        bump.inputs["Distance"].default_value = dist
        link(tex(scale, 4), bump.inputs["Height"])
        if previous:
            link(previous, bump.inputs["Normal"])
        previous = bump.outputs[0]
    link(previous, bsdf.inputs["Normal"])
    return m


# --- Shells -----------------------------------------------------------------

def attach(ob, parent):
    if parent:
        bpy.context.view_layer.update()
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def shell(name, parts, material, parent, holes=(), tears=0.5, voxel=0.013,
          lumps=0.012, thick=0.012, seed=0, folds=0.0):
    """Fuse parts into one surface, wrinkle it, then rip real holes through it.

    parts: ("b", loc, size, rot) balls and ("r", a, b, r1, r2) rods.
    holes: (centre, radii) ellipsoids. tears: noise above this is removed.
    """
    if bbb_lib.FRESH:
        holes = [h for i, h in enumerate(holes) if i in KEEP.get(name, ())]
        tears = 9.0
    obs = []
    for p in parts:
        if p[0] == "b":
            obs.append(ball(p[1], p[2], None, rot=p[3] if len(p) > 3 else (0, 0, 0)))
        else:
            obs.append(rod(p[1], p[2], p[3], None, r2=p[4]))
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    ob = obs[0]
    bpy.context.view_layer.objects.active = ob
    if len(obs) > 1:
        bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mod = ob.modifiers.new("Remesh", "REMESH")
    mod.mode, mod.voxel_size = "VOXEL", voxel
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = mesh
    ob.name = name

    bm = bmesh.new()
    bm.from_mesh(mesh)
    for _ in range(5):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    for v in bm.verts:
        v.co = v.co + v.normal * (noise.noise(v.co * 5 + off) + 0.45 * noise.noise(v.co * 15 + off)) * lumps

    if folds:
        # Sagging creases that run around the body, like perished rubber.
        for v in bm.verts:
            q = v.co.z * 46 + noise.noise(v.co * 4 + off) * 7
            crease = abs(math.sin(q)) ** 0.45 - 0.8
            v.co = v.co + v.normal * crease * folds * (0.5 + noise.noise(v.co * 3 - off))

    def damage(p):
        """1 or more means ripped away; just below 1 is frayed edge."""
        rag = noise.noise(p * 9 + off) * 0.28 + noise.noise(p * 28 + off) * 0.12
        worst = 0.0
        for centre, radii in holes:
            d = math.sqrt(sum(((p[i] - centre[i]) / radii[i]) ** 2 for i in range(3)))
            worst = max(worst, 2.0 - d + rag)
        n = noise.noise(Vector((p.x * 5, p.y * 5, p.z * 2.6)) + off) + noise.noise(p * 24 + off) * 0.1
        return max(worst, 1 + (n - tears) * 2.2)

    torn = bm.verts.layers.float.new("torn")
    for v in bm.verts:
        v[torn] = min(1.0, max(0.0, (damage(v.co) - 0.72) / 0.28))
    doomed = [f for f in bm.faces if damage(f.calc_center_median()) >= 1]
    bmesh.ops.delete(bm, geom=doomed, context="FACES")
    # Drop crumbs left floating between two holes.
    seen, crumbs = set(), []
    for start in bm.faces:
        if start in seen:
            continue
        island, stack = [], [start]
        seen.add(start)
        while stack:
            f = stack.pop()
            island.append(f)
            for e in f.edges:
                for other in e.link_faces:
                    if other not in seen:
                        seen.add(other)
                        stack.append(other)
        if len(island) < 90:
            crumbs += island
    bmesh.ops.delete(bm, geom=crumbs, context="FACES")
    # Relax the stair-stepped rims so the rips follow a natural line.
    rim = {}
    for e in bm.edges:
        if e.is_boundary:
            v, w = e.verts
            rim.setdefault(v, []).append(w)
            rim.setdefault(w, []).append(v)
    for _ in range(6):
        moved = {v: v.co.lerp(sum((w.co for w in ws), Vector()) / len(ws), 0.5) for v, ws in rim.items()}
        for v, co in moved.items():
            v.co = co
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.clear()
    mesh.materials.append(material)
    solid = ob.modifiers.new("Thickness", "SOLIDIFY")
    solid.thickness, solid.offset = thick, -1
    return attach(ob, parent)


# --- Strands, feathers and plates -------------------------------------------

def tinted(name, rough=0.75, metal=0.0, scale=40.0):
    """Material coloured by the per-vertex "tint" attribute, with fine noise."""
    if bbb_lib.FRESH:
        name = "new_" + name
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
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "tint"
    coord = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 8
    link(coord, n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.3, (0.35, 0.31, 0.27, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.65, (1, 1, 1, 1)
    link(n.outputs[0], r.inputs[0])
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    link(attr.outputs["Color"], mul.inputs[0])
    link(r.outputs[0], mul.inputs[1])
    link(mul.outputs[0], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.003
    link(n.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bsdf.inputs["Normal"])
    return m


class Batch:
    """Thousands of small leaves gathered into one mesh."""

    def __init__(self):
        self.verts, self.faces, self.tints = [], [], []

    def leaf(self, p, d, n, length, width, tint, cup=0.15, curl=0.0, segs=4, bars=0.0, blunt=0.5):
        d = d.normalized()
        side = d.cross(n)
        if side.length < 1e-4:
            return
        side.normalize()
        n = side.cross(d)
        base = len(self.verts)
        for i in range(segs + 1):
            t = i / segs
            w = width * (0.25 + 0.75 * min(1, t * 2.5)) * max(0.04, (1 - t ** 4) ** blunt)
            mid = p + d * (length * t) + n * (curl * length * t * t)
            dark = 1 - bars * (0.5 + 0.5 * math.sin(t * 19))
            for s, shade in ((-1, 1.0), (0, 0.68), (1, 0.9)):
                self.verts.append(mid + side * (s * w * 0.5) + n * (0 if s else cup * w))
                self.tints.append([c * shade * dark for c in tint])
            if i:
                a = base + (i - 1) * 3
                self.faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]

    def strand(self, p, d, side, length, width, tint):
        base = len(self.verts)
        mid = p + d * length * 0.55
        tip = p + d * length + Vector((0, 0, -length * 0.3))
        self.verts += [p - side * width, p + side * width, mid - side * width * 0.7, mid + side * width * 0.7, tip]
        dark = [c * 0.45 for c in tint]
        self.tints += [dark, dark, tint, tint, tint]
        self.faces += [(base, base + 1, base + 3, base + 2), (base + 2, base + 3, base + 4)]

    def build(self, name, material, parent, thick=0.0):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        layer = mesh.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
        flat = []
        for t in self.tints:
            flat += [*t, 1.0]
        layer.data.foreach_set("color", flat)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.materials.append(material)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        if thick:
            mod = ob.modifiers.new("Thickness", "SOLIDIFY")
            mod.thickness = thick
        return attach(ob, parent)


def surface(ob, per_m2, seed=0):
    """Random points over a shell: yields position, normal, rng. Skips frayed rims."""
    rng = random.Random(seed)
    torn = ob.data.attributes.get("torn")
    for poly in ob.data.polygons:
        want = poly.area * per_m2
        count = int(want) + (rng.random() < want % 1)
        if not count:
            continue
        vs = [ob.data.vertices[i].co for i in poly.vertices]
        if torn and torn.data[poly.vertices[0]].value > 0.75:
            continue
        for _ in range(count):
            w = [rng.random() for _ in vs]
            total = sum(w)
            yield sum((v * (k / total) for v, k in zip(vs, w)), Vector()), poly.normal.copy(), rng


def flow(p, n, lift):
    """Direction hair or feathers lie in: down and back, hugging the surface."""
    d = Vector((0, 0.35, -1))
    d = d - n * d.dot(n)
    if d.length < 0.05:
        d = Vector((0, 1, 0))
    return (d.normalized() + n * lift).normalized()


def fur(ob, color, length=0.022, per_m2=70000, width=0.0007, seed=0):
    """Short, matted, clumped strands with bald patches."""
    batch = Batch()
    for p, n, rng in surface(ob, per_m2, seed):
        bald = -1.0 if bbb_lib.FRESH else noise.noise(p * 7 + Vector((seed, 0, 0)))
        if bald > 0.3 + rng.random() * 0.15:
            continue
        clump = Vector((noise.noise(p * 38), noise.noise(p * 38 + Vector((9, 0, 0))), noise.noise(p * 38 + Vector((0, 9, 0)))))
        d = (flow(p, n, 0.42) + clump * 0.75).normalized()
        if d.dot(n) < 0.12:
            d = (d + n * 0.4).normalized()
        shade = rng.uniform(0.55, 1.25) * (0.8 + 0.4 * noise.noise(p * 4))
        side = d.cross(n).normalized()
        batch.strand(p, d, side, length * rng.uniform(0.5, 1.15) * (1 - max(0, bald)), width, [c * shade for c in color])
    return batch.build(ob.name + "_fur", tinted("fur_strand", rough=0.6, scale=12), ob.parent)


# --- Endoskeleton -----------------------------------------------------------

def wire(points, parent, color=(0.03, 0.03, 0.035), r=0.006):
    data = bpy.data.curves.new("wire", "CURVE")
    data.dimensions, data.bevel_depth = "3D", r
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, p in zip(spline.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("wire", data)
    bpy.context.scene.collection.objects.link(ob)
    data.materials.append(mat("wire_%d_%d_%d" % tuple(int(c * 99) for c in color), color, rough=0.4, grime=0.6))
    return attach(ob, parent)


def horn(points, radii, material, parent, name="horn"):
    """Smooth tapering curve."""
    ob = wire(points, parent, r=1.0)
    ob.name = name
    ob.data.use_fill_caps, ob.data.bevel_resolution = True, 8
    ob.data.materials.clear()
    ob.data.materials.append(material)
    for bp, r in zip(ob.data.splines[0].bezier_points, radii):
        bp.radius = r
    return ob


WIRES = ((0.28, 0.02, 0.015), (0.03, 0.03, 0.035), (0.3, 0.2, 0.03), (0.03, 0.07, 0.14))


def spill(centre, parent, n=6, length=0.28, seed=0):
    """Loose wires hanging out of a wound."""
    if bbb_lib.FRESH:
        return
    rng = random.Random(seed)
    c = Vector(centre)
    for i in range(n):
        a = c + Vector((rng.uniform(-.06, .06), 0.07, rng.uniform(-.05, .05)))
        out = c + Vector((rng.uniform(-.1, .1), -rng.uniform(.04, .1), -0.03))
        end = out + Vector((rng.uniform(-.07, .07), rng.uniform(-.02, .04), -length * rng.uniform(0.4, 1)))
        wire([a, out, end], parent, WIRES[i % 4], 0.0055)


def bones(points, parent, r=0.03):
    """Twin-rod limb with round joints, collars and a piston on each segment."""
    if bbb_lib.FRESH: # Covered by the costume: one soft padded limb.
        for a, b in zip(points, points[1:]):
            rod(a, b, r * 1.5, glove(), parent)
            ball(b, r * 1.5, glove(), parent)
        ball(points[0], r * 1.5, glove(), parent)
        return
    for i, (a, b) in enumerate(zip(points, points[1:])):
        a, b = Vector(a), Vector(b)
        side = (b - a).cross(Vector((0, 1, 0.01))).normalized() * r * 0.75
        rod(a + side, b + side, r * 0.42, steel(), parent)
        rod(a - side, b - side, r * 0.42, rust(), parent)
        front = Vector((0, -r * 1.1, 0))
        rod(a.lerp(b, 0.1) + front, a.lerp(b, 0.55) + front, r * 0.4, steel(), parent)
        rod(a.lerp(b, 0.5) + front, a.lerp(b, 0.92) + front, r * 0.2, steel(), parent)
        for t in (0.25, 0.5, 0.75):
            m = a.lerp(b, t)
            d = (b - a).normalized() * r * 0.22
            rod(m - d, m + d, r * 1.25, rust(), parent)
        ball(b, r * 1.35, steel(), parent)
        rod(b + Vector((-r * 1.6, 0, 0)), b + Vector((r * 1.6, 0, 0)), r * 0.7, rust(), parent)
    ball(points[0], r * 1.4, steel(), parent)


def tag_new(before, part):
    for ob in bpy.context.scene.objects:
        if ob.name not in before:
            ob["arm_part"] = part


def names_now():
    return {ob.name for ob in bpy.context.scene.objects}


def arm_bones(points, parent, r):
    """Bones tagged so the rig knows which side of the elbow they are on."""
    before = names_now()
    bones(points[:2], parent, r)
    tag_new(before, "arm")
    before = names_now()
    bones(points[1:], parent, r)
    tag_new(before, "fore")


def hand(at, parent, *args, **kwargs):
    before = names_now()
    build_hand(at, parent, *args, **kwargs)
    tag_new(before, "fore")


def build_hand(at, parent, reach=0.17, fingers=4, r=0.012, tip=0.07, spread=0.034, drop=-1.0, seed=0):
    """Jointed metal fingers with blunt, rounded tips. `tip` is the last segment."""
    rng = random.Random(seed)
    at = Vector(at)
    if bbb_lib.FRESH: # A plush mitt with fat fingers.
        ball(at, (spread * fingers * 0.62, 0.05, 0.065), glove(), parent, "palm")
        for i in range(fingers):
            x = (i - (fingers - 1) / 2) * spread
            a = at + Vector((x, 0, drop * 0.03))
            end = a + Vector((x * 0.6, -reach * 0.25, drop * reach * 0.7))
            rod(a, end, r * 1.9, glove(), parent)
            ball(end, r * 1.9, glove(), parent, "fingertip")
        return
    box(at, (spread * fingers * 0.95, 0.035, 0.07), steel(), parent, "palm")
    for i in range(fingers):
        x = (i - (fingers - 1) / 2) * spread
        a = at + Vector((x, 0, drop * 0.03))
        b = a + Vector((x * 0.5, -0.03, drop * reach * rng.uniform(0.4, 0.55)))
        c = b + Vector((x * 0.2, -reach * 0.3, drop * reach * 0.35))
        rod(a, b, r, steel(), parent)
        ball(b, r * 1.35, rust(), parent)
        rod(b, c, r * 0.9, steel(), parent)
        ball(c, r * 1.2, rust(), parent)
        end = c + Vector((0, -0.012, drop * min(tip, 0.045)))
        rod(c, end, r * 0.9, steel(), parent)
        ball(end, r * 1.05, rubber(), parent, 'fingertip')


def torso(parent, z0, z1, width, depth, ribs=6, y=0.0):
    """Spine, ribs, a dead motor and wiring, visible through the shell's holes."""
    n = 10
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1)
        rod((0, y + 0.03, z - 0.018), (0, y + 0.03, z + 0.018), 0.042, rust() if i % 2 else steel(), parent)
    rod((0, y + 0.03, z0), (0, y + 0.03, z1), 0.022, steel(), parent)
    for i in range(ribs):
        t = (i + 0.5) / ribs
        z = z0 + (z1 - z0) * (0.3 + 0.65 * t)
        w = width * (0.72 + 0.28 * math.sin(t * math.pi))
        for s in (-1, 1):
            prev = None
            for k in range(8):
                a = k / 7 * 2.7
                p = Vector((s * math.sin(a) * w, y + math.cos(a) * depth, z - 0.07 * k / 7))
                if prev:
                    rod(prev, p, 0.012, steel(), parent, verts=10)
                prev = p
    rod((-width * 0.9, y, z1), (width * 0.9, y, z1), 0.03, steel(), parent)
    rod((-width * 0.6, y, z0), (width * 0.6, y, z0), 0.042, steel(), parent)
    mid = z0 + (z1 - z0) * 0.45
    rod((-width * 0.4, y - depth * 0.3, mid), (width * 0.4, y - depth * 0.3, mid), 0.07, rust(), parent)
    rng = random.Random(int(width * 1000))
    for i in range(8):
        x = rng.uniform(-.6, .6) * width
        wire([(x, y, z1 - 0.04), (x * 1.3, y - depth * 0.75, (z0 + z1) / 2 + rng.uniform(-.1, .1)),
              (x * 0.4, y - depth * 0.3, z0 + 0.05)], parent, WIRES[i % 4], 0.007)


def teeth(parent, c, rx, ry, n, length, up=False, r=0.016, arc=1.25, seed=0, skip=0.1):
    """A worn arc of flat, blunt denture teeth. up=True for a lower jaw."""
    rng = random.Random(seed)
    d = 1 if up else -1
    for i in range(n):
        if rng.random() < skip:
            continue
        a = -arc + 2 * arc * i / (n - 1)
        tall = length * rng.uniform(0.82, 1.0)
        at = (c[0] + rx * math.sin(a), c[1] - ry * math.cos(a), c[2] + d * (tall * 0.5 - 0.01))
        # The bevel is applied before the object's scale, so it is a share of the tooth.
        tooth = box(at, (r * 1.75, r * 1.2, tall), bone(), parent, "tooth",
                    rot=(0, rng.uniform(-.07, .07), math.atan2(ry * math.sin(a), rx * math.cos(a))), bevel=0.3)
        tooth.modifiers["Bevel"].segments = 5
        for poly in tooth.data.polygons:
            poly.use_smooth = True


def gums(parent, c, rx, ry, r=0.02, arc=1.35):
    prev = None
    for i in range(13):
        a = -arc + 2 * arc * i / 12
        p = Vector((c[0] + rx * math.sin(a), c[1] - ry * math.cos(a), c[2]))
        if prev:
            rod(prev, p, r, rust(), parent, verts=10)
        prev = p


def stare(loc, r, parent, color=(1, 0.8, 0.5), glow=9.0, dead=False):
    """Deep-set eye: dark socket, dirty glass, steel iris ring, pinpoint of light."""
    x, y, z = loc
    dead = dead and not bbb_lib.FRESH
    ball((x, y + r * 0.55, z), r * 1.35, void(), parent, "socket")
    sclera = mat("old_eye", (0.42, 0.35, 0.24), rough=0.12, grime=0.55, scale=30, bump_strength=0.03)
    ball(loc, r, sclera, parent, "eye")
    amber = mat("iris_%d" % int(color[2] * 99), [c * k for c, k in zip(color, (0.2, 0.11, 0.06))],
                rough=0.08, grime=0.85, scale=90, bump_strength=0)
    ball((x, y - r * 0.5, z), (r * 0.62, r * 0.56, r * 0.62), amber, parent, "iris")
    ball((x, y - r * 0.8, z), (r * 0.36, r * 0.29, r * 0.36),
         mat("pupil_gloss", (0.001, 0.001, 0.001), rough=0.03, bump_strength=0), parent, "pupil")
    ring((x, y - r * 0.3, z), r * 0.98, r * 0.06, steel(), parent, rot=(math.pi / 2, 0, 0))
    if not dead:
        ball((x, y - r * 1.06, z), r * 0.085, mat("pin2_%d" % int(color[2] * 99), color, emit=glow, grime=0, bump_strength=0), parent, "pin")


def skull(head, c, w, d, h):
    """Metal skull that shows wherever the face shell is gone."""
    x, y, z = c
    ball((x, y + d * 0.12, z + h * 0.12), (w * 0.72, d * 0.7, h * 0.72), steel(), head, "skull")
    box((x, y - d * 0.5, z - h * 0.35), (w * 1.0, d * 0.55, h * 0.22), rust(), head, "maxilla")
    for s in (-1, 1):
        rod((x + s * w * 0.66, y, z + h * 0.1), (x + s * w * 0.62, y - d * 0.2, z - h * 0.6), 0.014, steel(), head)
        ball((x + s * w * 0.68, y + d * 0.05, z - h * 0.35), w * 0.16, rust(), head, "hinge")
        wire([(x + s * w * 0.4, y - d * 0.5, z + h * 0.5), (x + s * w * 0.75, y - d * 0.45, z),
              (x + s * w * 0.5, y - d * 0.35, z - h * 0.5)], head, WIRES[0 if s > 0 else 3], 0.005)


def feet(parent, x, size, toes=3, y=-0.06):
    if bbb_lib.FRESH: # Soft costume feet.
        for s in (-1, 1):
            ball((s * x, y - size[1] * 0.1, 0.06), (size[0] * 0.62, size[1] * 0.75, 0.065), glove(), parent, "foot")
        return
    for s in (-1, 1):
        box((s * x, y, 0.045), (size[0], size[1], 0.06), steel(), parent, "foot")
        box((s * x, y + size[1] * 0.2, 0.1), (size[0] * 0.6, size[1] * 0.4, 0.08), rust(), parent, "ankle")
        for t in range(toes):
            tx = s * x + (t - (toes - 1) / 2) * size[0] / toes
            ball((tx, y - size[1] * 0.5, 0.04), (size[0] / toes * 0.48, 0.05, 0.034), rubber(), parent, 'toe')


# --- Characters -------------------------------------------------------------

def feathers(ob, length, width, color, parent=None, per_m2=1500, seed=0, bars=0.0, lift=0.12):
    """Overlapping feathers over a shell. color(p, n, rng) returns a tint."""
    batch = Batch()
    for p, n, rng in surface(ob, per_m2, seed):
        if noise.noise(p * 6 + Vector((seed, 3, 0))) > 0.46:
            continue  # moulted patch
        d = flow(p, n, lift + rng.uniform(-0.05, 0.16))
        d = (d + Vector((rng.uniform(-.2, .2), rng.uniform(-.1, .1), 0))).normalized()
        k = rng.uniform(0.75, 1.2)
        batch.leaf(p, d, n, length * k, width * k, color(p, n, rng), cup=0.18, curl=-0.1, bars=bars * rng.random(), segs=5)
    return batch.build(ob.name + "_feathers", tinted("feather", rough=0.7, scale=60), parent or ob.parent)


def odette():
    """Barn owl story reader: real plumage, moulting to the frame, one wing half bare."""
    root = empty("odette")
    skin = hide("h_owl_skin", (0.16, 0.115, 0.075))
    shawl = hide("h_shawl", (0.085, 0.1, 0.085))

    def plumage(p, n, rng):
        """Cream speckled front, tawny and ash back."""
        k = rng.uniform(0.6, 1.1)
        if n.y < -0.15:
            speck = 0.3 if rng.random() < 0.13 else 1.0
            return [c * k * speck for c in (0.5, 0.41, 0.28)]
        mix = (0.17, 0.15, 0.135) if rng.random() < 0.35 else (0.33, 0.19, 0.075)
        return [c * k for c in mix]

    torso(root, 0.92, 1.72, 0.19, 0.14)
    body = shell("owl_body", [("b", (0, 0, 1.45), (0.29, 0.23, 0.38)), ("b", (0, 0.02, 1.08), (0.23, 0.2, 0.3))], skin, root,
                 holes=[((0.1, -0.22, 1.2), (0.12, 0.16, 0.19)), ((0, 0, 1.86), (0.11, 0.11, 0.08))], tears=0.6, seed=1)
    feathers(body, 0.085, 0.042, plumage, per_m2=2600, seed=2, bars=0.35)
    spill((0.1, -0.16, 1.12), root, n=5, length=0.25, seed=2)
    tail = Batch()
    rng = random.Random(8)
    for k in range(11):
        x = (k - 5) * 0.034
        tail.leaf(Vector((x, 0.16, 0.98)), Vector((x * 1.2, 0.28, -1)), Vector((0, 1, 0.2)), rng.uniform(.4, .52), 0.065,
                  (0.27, 0.17, 0.075), bars=0.6, segs=12)
    for s in (-1, 1):
        # Folded wing: shoulder, wrist, then a long hand. Her left has lost most of it.
        arm = [Vector((s * 0.25, 0.02, 1.68)), Vector((s * 0.44, 0.06, 1.3)), Vector((s * 0.4, -0.06, 0.98)), Vector((s * 0.36, 0.02, 0.72))]
        arm_bones(arm, root, 0.023)
        wing = Batch()
        keep = 0.95 if s < 0 else 0.5
        out = Vector((s * 0.45, -0.88, 0.1)).normalized()
        for row, (count, length, width, push) in enumerate(((26, 0.56, 0.085, 0.0), (34, 0.32, 0.07, 0.012), (46, 0.18, 0.058, 0.022), (64, 0.1, 0.045, 0.03))):
            for k in range(count):
                if rng.random() > keep:
                    continue
                t = k / (count - 1) * 2.999
                i = int(t)
                p = arm[i].lerp(arm[i + 1], t - i) + out * (0.024 + push) + Vector((rng.uniform(-.05, .05), 0, rng.uniform(-.02, .02)))
                d = Vector((s * (0.3 - 0.13 * t) + rng.uniform(-.06, .06), 0.06, -1))
                tone = rng.uniform(0.6, 1.1)
                col = (0.3, 0.18, 0.075) if rng.random() < 0.65 else (0.16, 0.145, 0.13)
                wing.leaf(p, d, out, length * rng.uniform(0.85, 1.1), width, [c * tone for c in col], bars=0.6 if row < 2 else 0.25, segs=12 if row < 2 else 6)
        wing.build("owl_wing", tinted("feather", rough=0.7, scale=60), root)
        bones([(s * 0.12, 0, 0.94), (s * 0.15, 0.07, 0.5), (s * 0.13, 0, 0.1)], root, 0.026)
        thigh = shell("owl_thigh", [("r", (s * 0.12, 0, 0.98), (s * 0.145, 0.06, 0.58), 0.12, 0.06)], skin, root, tears=0.5, voxel=0.012, seed=7 + s)
        feathers(thigh, 0.06, 0.03, plumage, per_m2=3000, seed=12 + s)
    tail.build("owl_tail", tinted("feather", rough=0.7, scale=60), root)
    feet(root, 0.13, (0.12, 0.15))
    fur(shell("owl_shawl", [("r", (0, 0, 1.5), (0, 0, 1.84), 0.37, 0.15), ("b", (0, 0, 1.72), (0.3, 0.23, 0.12))], shawl, root,
          holes=[((0, 0, 1.44), (0.6, 0.6, 0.12)), ((0.02, -0.32, 1.55), (0.1, 0.2, 0.2)), ((0, 0, 1.93), (0.13, 0.13, 0.1))],
          tears=0.4, lumps=0.035, thick=0.007, seed=2), (0.1, 0.12, 0.1), 0.011, per_m2=60000, width=0.0005)
    for i in range(70):
        a = i / 70 * math.tau
        p = Vector((math.cos(a) * 0.355, math.sin(a) * 0.35, 1.56))
        q = p + Vector((rng.uniform(-.03, .03), rng.uniform(-.02, .02), -rng.uniform(.06, .24)))
        wire([p, p.lerp(q, 0.5) + Vector((rng.uniform(-.015, .015), 0, 0)), q], root, (0.07, 0.08, 0.065), rng.uniform(.0015, .0035))
    bones([(0, 0.02, 1.74), (0, 0, 1.98)], root, 0.032)

    head = empty("odette_head", (0, 0, 1.97), root)
    skull(head, (0, 0, 2.17), 0.2, 0.17, 0.2)
    smash = ((0.2, -0.18, 2.3), (0.12, 0.2, 0.12))
    crown = shell("owl_head", [("b", (0, 0.01, 2.18), (0.27, 0.21, 0.25)), ("b", (0, 0.02, 2.06), (0.22, 0.19, 0.18))], skin, head,
                  voxel=0.011, seed=9, holes=[((0, -0.25, 2.15), (0.2, 0.12, 0.2)), smash], tears=0.62)
    feathers(crown, 0.045, 0.024, plumage, per_m2=6500, seed=15, bars=0.3)
    # Heart-shaped facial disc: fine pale feathers radiating from each eye.
    disc, ruff = Batch(), Batch()
    eyes = [Vector((-0.095, -0.195, 2.18)), Vector((0.095, -0.195, 2.18))]

    def outline(a):
        return 0.152 + 0.035 * math.sin(a) + 0.045 * max(0.0, -math.sin(a)) ** 1.5

    def gone(p):
        return sum(((p[i] - smash[0][i]) / smash[1][i]) ** 2 for i in range(3)) < 1 + noise.noise(p * 20) * 0.5

    for e, s in zip(eyes, (-1, 1)):
        for row in range(15):
            r = 0.05 + row * 0.0095
            for k in range(130):
                a = math.tau * (k + 0.5 * (row % 2)) / 130 + rng.uniform(-.03, .03)
                d = Vector((math.cos(a), 0, math.sin(a)))
                # Heart outline: wide at the cheeks, meeting between the eyes.
                reach = outline(a)
                p = e + d * r + Vector((0, 0.012 - r * 0.1, 0))
                if r > reach or p.x * s < 0.004 or gone(p):
                    continue
                tone = rng.uniform(0.75, 1.05) * (0.42 + 0.58 * min(1, row / 4.5))
                disc.leaf(p, d + Vector((0, -0.28, -0.08)), Vector((0, -1, 0)), rng.uniform(.026, .042), 0.0055, [c * tone for c in (0.56, 0.48, 0.36)], cup=0.1, segs=3)
        for k in range(420):
            a = math.tau * k / 420
            d = Vector((math.cos(a), 0, math.sin(a)))
            p = e + d * (outline(a) + rng.uniform(-.012, .02)) + Vector((0, rng.uniform(-.034, -.02), 0))
            if p.x * s < 0.02 or gone(p):
                continue
            tone = rng.uniform(0.5, 1.1)
            ruff.leaf(p, d + Vector((rng.uniform(-.2, .2), 0.4, rng.uniform(-.2, .2))), Vector((0, -1, 0)), rng.uniform(.022, .04), 0.011,
                      [c * tone for c in ((0.2, 0.105, 0.045) if rng.random() < 0.6 else (0.09, 0.06, 0.035))], segs=4)
    feather = tinted("feather", rough=0.7, scale=60)
    disc.build("owl_disc", feather, head)
    ruff.build("owl_ruff", feather, head)
    shell("owl_face", [("b", (s * 0.085, -0.14, 2.16), (0.14, 0.05, 0.18), (0, s * -0.2, 0)) for s in (-1, 1)], hide("h_owl_face", (0.34, 0.28, 0.2)), head,
          voxel=0.008, lumps=0.005, seed=10, tears=0.7,
          holes=[((-0.095, -0.2, 2.18), (0.052, 0.2, 0.052)), ((0.095, -0.2, 2.18), (0.052, 0.2, 0.052)), smash, ((0, -0.2, 2.03), (0.045, 0.2, 0.05))])
    for e in eyes:
        # Barn owls have almost black eyes; the light sits deep inside.
        x, y, z = e + Vector((0, 0.03, 0))
        ball((x, y + 0.02, z), 0.056, void(), head, "socket")
        ball((x, y, z), 0.047, mat("owl_eye_black", (0.006, 0.004, 0.003), rough=0.02, grime=0.3, bump_strength=0), head, "eye")
        ring((x, y - 0.012, z), 0.046, 0.004, rubber(), head, rot=(math.pi / 2, 0, 0))
        ball((x, y - 0.0465, z), 0.0042, mat("owl_pin", (1, 0.6, 0.25), emit=9, grime=0, bump_strength=0), head, "pin")
    brass = mat("spectacles", (0.36, 0.25, 0.1), rough=0.3, metal=1, grime=0.7, scale=40)
    for s in (-1, 1):
        ring((s * 0.095, -0.262, 2.175), 0.07, 0.0042, brass, head, rot=(math.pi / 2, s * 0.08, 0))
        rod((s * 0.165, -0.26, 2.18), (s * 0.26, -0.02, 2.2), 0.003, brass, head)
    wire([(-0.026, -0.264, 2.18), (0, -0.275, 2.195), (0.026, -0.264, 2.18)], head, r=0.004).data.materials[0] = brass
    beak = mat("beak_keratin", (0.36, 0.28, 0.18), rough=0.32, grime=0.7, scale=26, bump_strength=0.15)
    horn([(0, -0.17, 2.15), (0, -0.235, 2.1), (0, -0.262, 2.045), (0, -0.245, 1.995)], (0.018, 0.028, 0.02, 0.003), beak, head, "owl_beak")
    ball((0, -0.175, 2.03), (0.04, 0.04, 0.045), void(), head, "gullet")
    jaw = empty("odette_jaw", (0, -0.08, 2.05), head)
    horn([(0, -0.16, 2.01), (0, -0.205, 1.985), (0, -0.228, 1.975)], (0.022, 0.016, 0.004), beak, jaw, "owl_lower_beak")
    head.rotation_euler = (0.08, 0.42, 0)
    return root


def wallace():
    """Walrus cook: belly split open, one tusk snapped, mouth that does not close."""
    root = empty("wallace")
    skin = hide("h_walrus", (0.2, 0.135, 0.105), rough=0.5, fuzz=60)
    bib = hide("h_bib", (0.4, 0.36, 0.27))
    torso(root, 0.5, 1.5, 0.43, 0.36, ribs=7)
    shell("walrus_body", folds=0.022, parts=[("b", (0, 0, 0.85), (0.62, 0.52, 0.6)), ("b", (0, 0, 1.35), (0.53, 0.42, 0.36)),
                          ("b", (0, 0, 0.5), (0.48, 0.42, 0.3))], material=skin, parent=root, voxel=0.018, lumps=0.03, thick=0.025, seed=21,
          holes=[((0.22, -0.5, 0.78), (0.23, 0.3, 0.34)), ((-0.42, -0.36, 0.95), (0.12, 0.2, 0.15)),
                 ((-0.15, -0.42, 0.44), (0.16, 0.2, 0.1)), ((0, 0, 1.72), (0.22, 0.22, 0.14))], tears=0.56)
    fur(shell("walrus_bib", [("b", (-0.05, -0.36, 1.26), (0.27, 0.12, 0.28))], bib, root, lumps=0.02, seed=22, thick=0.008,
          holes=[((0.1, -0.45, 1.0), (0.18, 0.2, 0.13)), ((0, -0.1, 1.3), (0.5, 0.17, 0.5))], tears=0.45), (0.4, 0.35, 0.25), 0.006, per_m2=70000, width=0.0005)
    spill((0.2, -0.46, 0.72), root, n=12, length=0.5, seed=4)
    for s in (-1, 1):
        arm = [(s * 0.5, 0, 1.45), (s * 0.82, -0.06, 1.06), (s * 0.78, -0.36, 0.74)]
        arm_bones(arm, root, 0.05)
        shell("walrus_upper", folds=0.016, parts=[("r", arm[0], arm[1], 0.17, 0.14), ("b", arm[0], (0.2, 0.19, 0.19))], material=skin, parent=root, voxel=0.014,
              lumps=0.02, seed=24 + s, holes=[(arm[1], (0.17, 0.17, 0.11)), ((s * 0.68, -0.16, 1.25), (0.08, 0.12, 0.13))], tears=0.45)
        if s > 0:
            shell("walrus_fore", folds=0.014, parts=[("r", arm[1], arm[2], 0.135, 0.12)], material=skin, parent=root, voxel=0.013, lumps=0.02, seed=28,
                  holes=[(arm[1], (0.16, 0.14, 0.12)), (arm[2], (0.14, 0.1, 0.1))], tears=0.36)
        before = names_now()
        hand((s * 0.78, -0.38, 0.7), root, reach=0.17, fingers=4, r=0.021, spread=0.05, tip=0.09, seed=s + 8)
        if bbb_lib.FRESH and s < 0: # The fist round the spoon replaces the open fingers.
            for name in names_now() - before:
                if not name.startswith("palm"):
                    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
        bones([(s * 0.25, 0, 0.5), (s * 0.3, -0.04, 0.12)], root, 0.055)
        shell("walrus_leg", folds=0.016, parts=[("r", (s * 0.25, 0, 0.5), (s * 0.3, -0.03, 0.14), 0.21, 0.19)], material=skin, parent=root, voxel=0.016, lumps=0.02,
              seed=30 + s, holes=[((s * 0.3, 0, 0.06), (0.3, 0.3, 0.1))], tears=0.4)
    feet(root, 0.31, (0.27, 0.38), toes=4)
    # A cleaver-flat serving hook in place of a cosy ladle.
    if bbb_lib.FRESH: # On the poster: a closed fist, the handle standing up through it.
        rod((-0.775, -0.45, 0.9), (-0.8, -0.5, 0.2), 0.022, steel(), root)
        ball((-0.775, -0.45, 0.9), 0.034, steel(), root)
        for z in (0.7, 0.636, 0.572): # Fingers wrapped round the front of it, and the thumb above.
            y = -0.462 - (0.73 - z) * 0.07
            a, b = (-0.71, y + 0.04, z), (-0.755, y - 0.035, z)
            c = (-0.835, y - 0.02, z)
            for p, q in ((a, b), (b, c)):
                rod(p, q, 0.032, glove(), root)
            for q in (b, c):
                ball(q, 0.032, glove(), root)
    else:
        rod((-0.78, -0.43, 0.64), (-0.8, -0.5, 0.2), 0.016, steel(), root)
    ring((-0.8, -0.52, 0.15), 0.05, 0.013, rust(), root, rot=(0, math.pi / 2, 0))
    bones([(0, 0, 1.52), (0, -0.04, 1.74)], root, 0.06)
    head = empty("wallace_head", (0, -0.03, 1.7), root)
    c = (0, -0.08, 1.95)
    skull(head, c, 0.29, 0.29, 0.25)
    shell("walrus_head", folds=0.01, parts=[("b", (0, -0.05, 1.97), (0.34, 0.32, 0.28)), ("b", (-0.13, -0.33, 1.87), (0.17, 0.15, 0.12)),
                          ("b", (0.13, -0.33, 1.87), (0.17, 0.15, 0.12)), ("b", (-0.15, -0.28, 2.09), (0.1, 0.09, 0.05)),
                          ("b", (0.15, -0.28, 2.09), (0.1, 0.09, 0.05))], material=skin, parent=head, lumps=0.015, seed=33,
          holes=[((-0.145, -0.36, 2.02), (0.072, 0.16, 0.058)), ((0.145, -0.36, 2.02), (0.072, 0.16, 0.058) if bbb_lib.FRESH else (0.095, 0.16, 0.085)),
                 ((0, -0.2, 1.72), (0.24, 0.26, 0.12)), ((0.27, -0.12, 1.9), (0.13, 0.17, 0.15)), ((-0.1, 0, 2.27), (0.13, 0.15, 0.1))],
          tears=0.55)
    for s in (-1, 1):
        stare((s * 0.145, -0.27, 2.02), 0.052, head, (1, 0.5, 0.2), dead=s > 0)
    ball((0, -0.485, 1.92), (0.06, 0.035, 0.04), void(), head, "nose")
    ivory = mat("tusk", (0.45, 0.35, 0.17), rough=0.35, grime=0.75, scale=12)
    horn([(-0.14, -0.36, 1.88), (-0.17, -0.45, 1.6), (-0.19, -0.42, 1.32)], (0.045, 0.036, 0.012), ivory, head, 'tusk')
    rod((0.14, -0.38, 1.86), (0.16, -0.42, 1.64), 0.045, ivory, head, r2=0.036, verts=7)
    gums(head, (0, -0.2, 1.8), 0.2, 0.2)
    teeth(head, (0, -0.2, 1.79), 0.2, 0.2, 14, 0.055, r=0.022, seed=5)
    jaw = empty("wallace_jaw", (0, 0, 1.85), head)
    shell("walrus_jaw", folds=0.009, parts=[("b", (0, -0.2, 1.57), (0.26, 0.24, 0.1))], material=skin, parent=jaw, seed=36, lumps=0.015,
          holes=[((0, -0.18, 1.66), (0.22, 0.2, 0.09)), ((-0.2, -0.28, 1.54), (0.1, 0.12, 0.08))], tears=0.5)
    gums(jaw, (0, -0.19, 1.6), 0.2, 0.2)
    teeth(jaw, (0, -0.19, 1.61), 0.2, 0.2, 13, 0.05, up=True, r=0.021, seed=6, skip=0.18)
    for s in (-1, 1):
        rod((s * 0.22, 0.0, 1.87), (s * 0.21, -0.1, 1.57), 0.018, steel(), jaw)
        for k in range(8):
            a = Vector((s * (0.08 + (k % 4) * 0.045), -0.45, 1.85 + (k // 4) * 0.045))
            rod(a, a + Vector((s * 0.1, -0.06, -0.15)), 0.004, steel(), head, r2=0.001, verts=6)
    cloth = hide("h_cookhat", (0.38, 0.35, 0.27))
    fur(shell("cook_hat", [("r", (0.08, 0.02, 2.2), (0.12, 0.04, 2.38), 0.19, 0.2), ("b", (0.15, 0.05, 2.42), (0.25, 0.23, 0.1))],
          cloth, head, lumps=0.035, seed=38, holes=[((0.22, -0.15, 2.43), (0.1, 0.14, 0.1))], tears=0.5), (0.36, 0.33, 0.25), 0.006, per_m2=70000, width=0.0005)
    head.rotation_euler = (0.06, -0.1, 0)
    return root


def pippin():
    """Pangolin games host: crouched, bristling tin scales, long split snout."""
    root = empty("pippin")
    skin = hide("h_pango", (0.25, 0.165, 0.115), fuzz=80)
    torso(root, 0.36, 0.84, 0.16, 0.13, ribs=5)
    shell("pango_body", folds=0.005, parts=[("b", (0, 0.03, 0.62), (0.23, 0.2, 0.27)), ("b", (0, 0.02, 0.42), (0.19, 0.17, 0.15))], material=skin, parent=root,
          voxel=0.01, seed=41, holes=[((0.02, -0.2, 0.58), (0.13, 0.14, 0.19))], tears=0.45)
    spill((0.02, -0.15, 0.5), root, n=6, length=0.22, seed=9)
    rng = random.Random(12)

    plates = {root: Batch()}

    def scale(p, n, size, parent=root):
        """One broad, keeled tin shield overlapping the row below."""
        shade = rng.uniform(0.5, 1.2)
        plates.setdefault(parent, Batch()).leaf(
            p - n * 0.004, flow(p, n, rng.uniform(0.12, 0.4)), n, size * 1.7, size * 1.5,
            (0.3 * shade, 0.165 * shade, 0.085 * shade), cup=0.16, curl=-0.12, segs=7, blunt=0.6)

    def coat(centre, size, rows, per_row, big, parent=root):
        for r in range(rows):
            phi = 0.2 + (r + 0.5) / rows * 2.5
            for c in range(per_row):
                th = math.tau * (c + 0.5 * (r % 2)) / per_row
                n = Vector((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
                if n.y < -0.62 or rng.random() < 0.07:
                    continue
                scale(Vector(centre) + Vector([n[i] * size[i] * 1.03 for i in range(3)]), n, big, parent)

    coat((0, 0.03, 0.6), (0.24, 0.21, 0.3), 11, 18, 0.075)
    prev = Vector((0, 0.18, 0.38))
    for k in range(12):
        nxt = Vector((math.sin(k * 0.4) * 0.42, 0.26 + k * 0.045, max(0.06, 0.3 - k * 0.035)))
        rod(prev, nxt, 0.085 - k * 0.006, glove() if bbb_lib.FRESH else steel(), root, r2=0.08 - k * 0.006)
        for s in (-1, 0, 1):
            scale(nxt + Vector((s * 0.06, 0, 0.05)), Vector((s * 0.7, 0, 0.7)), 0.07 - k * 0.003)
        prev = nxt
    for s in (-1, 1):
        arm = [(s * 0.2, -0.02, 0.8), (s * 0.4, -0.06, 0.6), (s * 0.3, -0.3, 0.56)]
        arm_bones(arm, root, 0.024)
        shell("pango_arm", folds=0.005, parts=[("r", arm[0], arm[1], 0.066, 0.055)], material=skin, parent=root, voxel=0.008, lumps=0.006, seed=43 + s, tears=0.25)
        hand((s * 0.3, -0.33, 0.55), root, reach=0.17, fingers=3, r=0.014, spread=0.042, tip=0.17, seed=s + 5)
        bones([(s * 0.13, 0, 0.38), (s * 0.23, -0.1, 0.25), (s * 0.18, -0.02, 0.08)], root, 0.027)
        shell("pango_leg", folds=0.005, parts=[("r", (s * 0.13, 0, 0.38), (s * 0.22, -0.09, 0.26), 0.085, 0.07)], material=skin, parent=root, voxel=0.009, seed=47 + s, tears=0.35)
    for s in (-1, 1):
        for k in range(26):
            a = Vector((s * 0.2, -0.02, 0.8)).lerp(Vector((s * 0.4, -0.06, 0.6)), (k % 9) / 9)
            th = (k // 9) * 1.1 + 0.2
            n = Vector((s * math.cos(th) * 0.7, math.sin(th) - 0.3, 0.6)).normalized()
            scale(a + n * 0.065, n, 0.04, s)
    feet(root, 0.18, (0.13, 0.17))
    bones([(0, 0, 0.84), (0, -0.06, 0.97)], root, 0.03)
    head = empty("pippin_head", (0, -0.04, 0.95), root)
    c = (0, -0.08, 1.08)
    skull(head, c, 0.135, 0.15, 0.13)
    shell("pango_head", folds=0.005, parts=[("b", c, (0.165, 0.17, 0.15)), ("r", (0, -0.16, 1.08), (0, -0.47, 1.03), 0.1, 0.034)], material=skin, parent=head,
          voxel=0.007, lumps=0.007, thick=0.008, seed=50,
          holes=[((-0.095, -0.22, 1.12), (0.044, 0.1, 0.044)), ((0.1, -0.2, 1.12), (0.075, 0.1, 0.07)),
                 ((0, -0.3, 0.965), (0.12, 0.22, 0.045)), ((0.05, -0.34, 1.08), (0.05, 0.07, 0.04))], tears=0.5)
    coat((0, -0.05, 1.1), (0.165, 0.16, 0.15), 7, 15, 0.045, head)
    stare((-0.092, -0.175, 1.12), 0.038, head, (1, 0.62, 0.2))
    button = mat("button", (0.015, 0.015, 0.018), rough=0.2)
    if bbb_lib.FRESH: # His button eye, sewn on tight.
        rod((0.1, -0.19, 1.12), (0.1, -0.215, 1.12), 0.075, button, head)
        for k in range(4):
            a = k * math.pi / 2 + 0.7
            ball((0.1 + math.cos(a) * 0.022, -0.216, 1.12 + math.sin(a) * 0.022), 0.008, bone(), head)
    else:
        # The button eye has come off and hangs from its thread.
        ball((0.1, -0.16, 1.12), 0.05, void(), head, "socket")
        wire([(0.1, -0.2, 1.12), (0.125, -0.25, 1.06), (0.13, -0.25, 0.98)], head, (0.3, 0.02, 0.02), 0.0035)
        rod((0.13, -0.245, 0.955), (0.135, -0.262, 0.955), 0.036, button, head)
        for k in range(4):
            a = k * math.pi / 2 + 0.7
            ball((0.134 + math.cos(a) * 0.011, -0.262, 0.955 + math.sin(a) * 0.011), 0.005, bone(), head)
    ball((0, -0.495, 1.04), (0.034, 0.025, 0.027), void(), head, "nose")
    jaw = empty("pippin_jaw", (0, -0.08, 1.02), head)
    shell("pango_jaw", [("r", (0, -0.14, 0.93), (0, -0.42, 0.85), 0.07, 0.025)], material=skin, parent=jaw, voxel=0.007, lumps=0.005, seed=53,
          holes=[((0, -0.28, 0.955), (0.06, 0.2, 0.035))], tears=0.5)
    tongue = mat("tongue", (0.17, 0.035, 0.03), rough=0.3, grime=0.6)
    if not bbb_lib.FRESH: # New, his tongue stayed in his mouth.
        wire([(0, -0.15, 0.96), (0.01, -0.38, 0.92), (0.04, -0.5, 0.8), (0.02, -0.5, 0.62), (0.07, -0.53, 0.5)], jaw, (0.16, 0.03, 0.03), 0.011)
        ball((0.07, -0.53, 0.5), (0.014, 0.014, 0.02), tongue, jaw)
    fur(shell("party_hat", [("r", (0.05, -0.05, 1.2), (0.17, -0.02, 1.48), 0.1, 0.012)], hide("h_partyhat", (0.26, 0.045, 0.035)), head,
          voxel=0.008, lumps=0.012, seed=55, holes=[((0.13, -0.11, 1.33), (0.04, 0.07, 0.06))], tears=0.5), (0.27, 0.045, 0.035), 0.005, per_m2=90000, width=0.0005)
    for parent, batch in plates.items():
        on_arm = isinstance(parent, int)
        batch.build("pango_armplates" if on_arm else "plates", tinted("tin_plate", rough=0.42, metal=0.8, scale=26),
                    root if on_arm else parent, thick=0.004)
    head.rotation_euler = (0.05, 0.3, 0)
    return root


def barnaby():
    """Badger host: towering, stooped, jaw unhinged, gown in ribbons."""
    root = empty("barnaby")
    dark = hide("h_badger_dark", (0.035, 0.032, 0.034))
    white = hide("h_badger_white", (0.44, 0.4, 0.32))
    gown = hide("h_gown", (0.135, 0.02, 0.024))
    trim = hide("h_trim", (0.27, 0.19, 0.07))
    torso(root, 1.0, 1.82, 0.3, 0.2, ribs=7)
    fur(shell("badger_chest", [("b", (0, 0, 1.55), (0.36, 0.25, 0.36)), ("b", (0, 0, 1.2), (0.27, 0.21, 0.25))], white, root, seed=61,
          holes=[((0.1, -0.24, 1.42), (0.15, 0.2, 0.25)), ((0, 0, 1.92), (0.14, 0.14, 0.1))], tears=0.45), (0.42, 0.37, 0.29), 0.03)
    spill((0.1, -0.22, 1.35), root, n=8, length=0.4, seed=15)
    fur(shell("gown", [("r", (0, 0.02, 0.2), (0, 0.02, 1.3), 0.5, 0.35), ("b", (0, 0.02, 1.55), (0.43, 0.31, 0.36))], gown, root,
          voxel=0.016, lumps=0.045, thick=0.014, seed=62, tears=0.47,
          holes=[((0, -0.42, 1.55), (0.22, 0.34, 0.5)), ((0, -0.5, 0.5), (0.16, 0.3, 0.6)), ((0, 0, 0.12), (0.8, 0.8, 0.2)),
                 ((0, 0, 1.95), (0.2, 0.2, 0.14)), ((-0.36, -0.3, 0.75), (0.11, 0.2, 0.2))]), (0.15, 0.024, 0.026), 0.01, per_m2=45000, width=0.0005)
    ring((0, 0.02, 1.16), 0.385, 0.022, trim, root)
    wire([(0.05, -0.37, 1.16), (0.09, -0.46, 0.9), (0.06, -0.47, 0.6)], root, (0.2, 0.14, 0.05), 0.014)
    wire([(0.02, -0.37, 1.16), (-0.03, -0.46, 0.95), (-0.02, -0.46, 0.74)], root, (0.2, 0.14, 0.05), 0.014)
    for s in (-1, 1):
        arm = [(s * 0.39, 0, 1.75), (s * 0.6, 0, 1.25), (s * 0.52, -0.24, 0.84)]
        arm_bones(arm, root, 0.037)
        fur(shell("gown_sleeve", [("r", arm[0], arm[1], 0.14, 0.13), ("b", arm[0], (0.16, 0.15, 0.15))], gown, root, voxel=0.013,
              lumps=0.028, seed=64 + s, tears=0.38, holes=[(arm[1], (0.18, 0.18, 0.1)), ((s * 0.5, -0.14, 1.5), (0.06, 0.1, 0.14))]), (0.15, 0.024, 0.026), 0.01, per_m2=55000, width=0.0005)
        if s < 0:
            fur(shell("badger_fore", [("r", arm[1], arm[2], 0.08, 0.07)], dark, root, voxel=0.009, lumps=0.01, seed=67, tears=0.3), (0.04, 0.036, 0.036), 0.025)
        hand((s * 0.52, -0.26, 0.79), root, reach=0.2, fingers=4, r=0.015, spread=0.042, tip=0.13, seed=s + 12)
        bones([(s * 0.16, 0, 1.0), (s * 0.19, -0.05, 0.55), (s * 0.18, 0, 0.1)], root, 0.042)
        fur(shell("badger_shin", [("r", (s * 0.19, -0.05, 0.52), (s * 0.18, 0, 0.16), 0.1, 0.085)], dark, root, voxel=0.011, seed=69 + s, tears=0.3), (0.04, 0.036, 0.036), 0.025)
    feet(root, 0.18, (0.17, 0.28), toes=4)
    brass = mat("brass", (0.5, 0.32, 0.09), rough=0.3, metal=1, grime=0.7)
    rod((-0.52, -0.37, 0.72), (-0.52, -0.38, 0.6), 0.016, brass, root)
    rod((-0.52, -0.38, 0.62), (-0.52, -0.38, 0.45), 0.032, brass, root, r2=0.1, verts=32)
    ball((-0.52, -0.38, 0.435), 0.026, steel(), root, "clapper")
    bones([(0, 0, 1.84), (0, -0.08, 2.06)], root, 0.045)
    head = empty("barnaby_head", (0, -0.05, 2.02), root)
    c = (0, -0.1, 2.24)
    skull(head, c, 0.22, 0.24, 0.2)
    eyes = [((-0.115, -0.36, 2.3), (0.06, 0.13, 0.05)), ((0.12, -0.33, 2.3), (0.1, 0.16, 0.1))]
    if bbb_lib.FRESH: # Before the right eye was knocked loose, both openings matched.
        eyes[1] = ((0.115, -0.36, 2.3), (0.06, 0.13, 0.05))
    mouth = ((0, -0.36, 2.08), (0.19, 0.36, 0.075))
    fur(shell("badger_head", [("b", (0, -0.08, 2.27), (0.25, 0.26, 0.21)), ("r", (0, -0.2, 2.24), (0, -0.6, 2.15), 0.165, 0.065),
                          ("b", (-0.12, -0.28, 2.37), (0.09, 0.08, 0.04)), ("b", (0.12, -0.28, 2.37), (0.09, 0.08, 0.04))],
          white, head, voxel=0.01, lumps=0.011, seed=71, tears=0.52,
          holes=eyes + [mouth, ((0.21, -0.2, 2.2), (0.11, 0.17, 0.12)), ((-0.06, -0.03, 2.48), (0.1, 0.12, 0.07))]), (0.46, 0.41, 0.32), 0.02)
    for s in (-1, 1):
        # Black stripes are a second, thinner skin over the pale one.
        fur(shell("badger_stripe", [("b", (s * 0.135, -0.13, 2.3), (0.095, 0.275, 0.165), (0.12, s * 0.2, s * 0.22))], dark, head,
              voxel=0.009, lumps=0.009, seed=73 + s, holes=eyes + [((0.22, -0.2, 2.2), (0.1, 0.15, 0.11))], tears=0.45), (0.035, 0.032, 0.034), 0.02)
        stare((s * 0.115, -0.265, 2.3), 0.046, head, (1, 0.85, 0.6))
        if s < 0 or bbb_lib.FRESH:
            fur(shell("badger_ear", [("b", (s * 0.21, 0.02, 2.46), (0.08, 0.04, 0.09))], dark, head, voxel=0.008, lumps=0.006, seed=76, tears=0.4,
                  holes=[((s * 0.27, 0, 2.52), (0.05, 0.06, 0.05))]), (0.04, 0.036, 0.036), 0.016)
        else:
            rod((0.19, 0.02, 2.38), (0.23, 0.03, 2.53), 0.013, steel(), head)
            wire([(0.2, 0, 2.42), (0.27, -0.04, 2.47), (0.31, -0.02, 2.38)], head, WIRES[0], 0.005)
    ball((0, -0.61, 2.17), (0.055, 0.04, 0.042), void(), head, "nose")
    gums(head, (0, -0.26, 2.12), 0.115, 0.29)
    teeth(head, (0, -0.26, 2.11), 0.115, 0.3, 17, 0.042, r=0.015, arc=1.4, seed=11)
    for s in (-1, 1):
        horn([(s * 0.062, -0.515, 2.12), (s * 0.067, -0.532, 2.07), (s * 0.066, -0.522, 2.02)], (0.016, 0.0125, 0.003), bone(), head, "canine")
    jaw = empty("barnaby_jaw", (0, -0.02, 2.14), head)
    fur(shell("badger_jaw", [("r", (0, -0.12, 1.94), (0, -0.46, 1.81), 0.12, 0.06)], white, jaw, voxel=0.01, lumps=0.01, seed=78,
          holes=[((0, -0.3, 1.97), (0.1, 0.28, 0.06)), ((0.1, -0.2, 1.88), (0.07, 0.1, 0.07))], tears=0.5), (0.42, 0.37, 0.29), 0.018)
    gums(jaw, (0, -0.2, 1.92), 0.1, 0.2, r=0.016)
    teeth(jaw, (0, -0.2, 1.92), 0.1, 0.24, 14, 0.04, up=True, r=0.014, arc=1.4, seed=12, skip=0.15)
    for s in (-1, 1):
        horn([(s * 0.06, -0.395, 1.91), (s * 0.067, -0.412, 1.955), (s * 0.068, -0.404, 1.995)], (0.0145, 0.011, 0.003), bone(), jaw, "canine")
    for s in (-1, 1):
        rod((s * 0.15, -0.02, 2.16), (s * 0.11, -0.12, 1.92), 0.014, steel(), jaw)
    head.rotation_euler = (0.1, -0.16, 0)
    return root


def understudy(stage=2):
    """Never finished: bare frame, stolen parts, and a face that soaks through."""
    root = empty("understudy")
    torso(root, 1.0, 1.72, 0.24, 0.16, ribs=8)
    spill((0, -0.12, 1.12), root, n=12, length=0.55, seed=20)
    arms = {-1: [(-0.3, 0, 1.7), (-0.46, 0.02, 1.2), (-0.42, -0.18, 0.72)], 1: [(0.3, 0, 1.7), (0.48, 0.04, 1.14), (0.46, -0.12, 0.55)]}
    for s, arm in arms.items():
        arm_bones(arm, root, 0.028)
        end = Vector(arm[-1])
        hand(end + Vector((0, -0.02, -0.04)), root, reach=0.26, fingers=4 if s < 0 else 5, r=0.011, tip=0.12, seed=s + 30)
    fur(shell("stolen_sleeve", [("r", arms[-1][0], arms[-1][1], 0.12, 0.11)], hide("h_gown", (0.135, 0.02, 0.024)), root,
          voxel=0.012, lumps=0.025, seed=81, tears=0.32), (0.15, 0.024, 0.026), 0.01, per_m2=55000, width=0.0005)
    for s in (-1, 1):
        bones([(s * 0.14, 0, 1.0), (s * 0.18, -0.05, 0.54), (s * 0.16, 0, 0.1)], root, 0.034)
    shell("stolen_leg", [("r", (-0.14, 0, 0.98), (-0.18, -0.05, 0.56), 0.15, 0.12)], hide("h_walrus", (0.2, 0.135, 0.105), rough=0.5), root,
          voxel=0.013, lumps=0.02, seed=83, tears=0.35)
    stolen, rng = Batch(), random.Random(4)
    for k in range(34):
        a = Vector(arms[1][0]).lerp(Vector(arms[1][1]), rng.random())
        stolen.leaf(a + Vector((rng.uniform(-.03, .04), -0.04, 0)), Vector((rng.uniform(0, .3), 0.05, -1)), Vector((0.4, -0.9, 0.1)), rng.uniform(.14, .34), 0.05,
                    [c * rng.uniform(.5, 1) for c in (0.3, 0.18, 0.075)], bars=0.5, segs=8)
    stolen.build("stolen_wing", tinted("feather", rough=0.7, scale=60), root)
    feet(root, 0.16, (0.12, 0.26))
    bones([(0, 0, 1.74), (0, -0.03, 1.86)], root, 0.03)
    head = empty("understudy_head", (0, 0, 1.86), root)
    sack = ball((0, -0.02, 2.06), (0.19, 0.2, 0.26), blood_cloth(stage), head, "cloth_head")
    fine = sack.modifiers.new("Subdivision", "SUBSURF")
    fine.levels = fine.render_levels = 2
    for size, strength in ((0.75, 0.26), (0.2, 0.09)):
        tex = bpy.data.textures.new("wrinkle", "CLOUDS")
        tex.noise_scale = size
        crease = sack.modifiers.new("Wrinkle", "DISPLACE")
        crease.texture, crease.strength = tex, strength
    fur(shell("sack_hem", [("r", (0, 0, 1.68), (0, -0.01, 1.87), 0.17, 0.085)], hide("h_sack", (0.4, 0.34, 0.25)), head,
          voxel=0.008, lumps=0.025, seed=85, tears=0.4, holes=[((0, 0, 1.66), (0.3, 0.3, 0.06))]), (0.4, 0.34, 0.25), 0.007, per_m2=80000, width=0.0005)
    twine = mat("twine", (0.2, 0.14, 0.07))
    for k in range(3):
        ring((0, -0.01, 1.845 + k * 0.014), 0.1, 0.008, twine, head, rot=(0.06 * k, 0.05, 0))
    wire([(0.04, -0.1, 1.85), (0.07, -0.16, 1.75), (0.05, -0.15, 1.6)], head, (0.17, 0.12, 0.06), 0.006)
    head.rotation_euler = (0.06, 0.34, 0)
    return root


CAST = {"odette": odette, "wallace": wallace, "pippin": pippin, "barnaby": barnaby, "understudy": understudy}
FACE_HEIGHT = {"odette": 2.1, "wallace": 1.85, "pippin": 1.03, "barnaby": 2.15, "understudy": 2.02}
