"""The Pantry's no-name groceries, the Supper Set's crockery, and the Prop Store's
big flats: a bedtime clock and a sleepy cloud.

Groceries and crockery stand on z = 0 and face +x, under an empty named prop_*
(the clock and cloud: set_*), which tells export_pantry3d to bake them sharp.
"""
import math
import random

import bpy
from mathutils import Vector

from bbb_lib import _finish, ball, box, empty, mat, ring, rod
from bbb_shelf import _star, cut

HALF = math.pi / 2


def _flat(key, color, rough=0.75, grime=0.55, scale=18):
    return mat("goods_" + key, color, rough=rough, grime=grime, scale=scale, bump_strength=0.15)


def ink():
    return _flat("ink", (0.03, 0.022, 0.018), grime=0.2)


def label_paper():
    return _flat("label", (0.5, 0.44, 0.3))


def words(text, size, material, parent, at=(0, 0, 0), radius=None):
    """Lettering facing +x, centred on at; radius wraps it round a can standing on the z axis."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.size = text, size
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.offset = size * 0.018 # A little heavier, to read from across a room.
    curve.resolution_u = 3
    flat = bpy.data.objects.new("words", curve)
    bpy.context.scene.collection.objects.link(flat)
    mesh = bpy.data.meshes.new_from_object(flat.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(flat)
    for v in mesh.vertices:
        u, up = v.co.x, v.co.y
        if radius:
            v.co = Vector((math.cos(u / radius) * radius, math.sin(u / radius) * radius, up + at[2]))
        else:
            v.co = Vector((at[0], at[1] + u, at[2] + up))
    ob = bpy.data.objects.new("words", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return _finish(ob, material, parent, "words", smooth=False)


def _fit(text, size, room):
    return min(size, room / (max(len(line) for line in text.split("\n")) * 0.66))


# --- Groceries ---------------------------------------------------------------

CANS = (("TOMATO\nSOUP", (0.36, 0.05, 0.035)), ("GREEN\nPEAS", (0.08, 0.2, 0.07)), ("SWEET\nCORN", (0.45, 0.31, 0.05)),
        ("BAKED\nBEANS", (0.07, 0.1, 0.24)), ("PEACH\nSLICES", (0.45, 0.18, 0.05)), ("MILK\nPOWDER", (0.2, 0.28, 0.34)))
BOXES = (("CORN\nFLAKES", (0.45, 0.27, 0.05)), ("OATS", (0.1, 0.12, 0.26)), ("CRACKERS", (0.34, 0.06, 0.05)),
         ("SUGAR", (0.22, 0.3, 0.36)), ("RICE", (0.1, 0.22, 0.12)), ("COCOA", (0.18, 0.08, 0.04)))
JARS = (("JAM", (0.2, 0.025, 0.03)), ("HONEY", (0.38, 0.19, 0.02)), ("PICKLES", (0.09, 0.14, 0.03)), ("FLOUR", (0.42, 0.38, 0.28)))


def can(e, rng):
    text, color = rng.choice(CANS)
    r, h = rng.uniform(0.055, 0.068), rng.uniform(0.13, 0.19)
    tin = mat("goods_tin", (0.3, 0.29, 0.27), rough=0.35, metal=0.9, grime=0.65, scale=14)
    rod((0, 0, 0), (0, 0, h), r, tin, e, verts=28)
    for z in (0.006, h - 0.006):
        ring((0, 0, z), r, 0.0035, tin, e)
    rod((0, 0, h * 0.14), (0, 0, h * 0.86), r + 0.0012, _flat("can%d%d" % (color[0] * 99, color[1] * 99), color), e, verts=28)
    rod((0, 0, h * 0.3), (0, 0, h * 0.72), r + 0.002, label_paper(), e, verts=28)
    words(text, _fit(text, h * 0.17, r * 2.1), ink(), e, at=(0, 0, h * 0.51), radius=r + 0.0032)
    return r


def carton(e, rng):
    text, color = rng.choice(BOXES)
    w, d, h = rng.uniform(0.12, 0.15), rng.uniform(0.06, 0.075), rng.uniform(0.19, 0.27)
    box((0, 0, h / 2), (d, w, h), _flat("box%d%d" % (color[0] * 99, color[2] * 99), color), e, bevel=0.003)
    box((d / 2 + 0.001, 0, h * 0.68), (0.002, w * 0.86, h * 0.34), label_paper(), e, bevel=0)
    words(text, _fit(text, h * 0.12, w * 0.82), ink(), e, at=(d / 2 + 0.0035, 0, h * 0.68))
    # A plain drawing: a bowl with something heaped in it.
    for dy, dz in ((-0.018, 0.012), (0.018, 0.012), (0.0, 0.026)):
        ball((d / 2, dy, h * 0.24 + dz), (0.004, 0.019, 0.017), _flat("heap", (0.5, 0.35, 0.1)), e)
    cut([(-w * 0.28, h * 0.25), (w * 0.28, h * 0.25), (w * 0.16, h * 0.13), (-w * 0.16, h * 0.13)], 0.004, label_paper(),
        e).location.x = d / 2 + 0.004
    return max(w, d) / 2


def jar(e, rng):
    text, color = rng.choice(JARS)
    r, h = rng.uniform(0.05, 0.065), rng.uniform(0.12, 0.18)
    glass = _flat("fill%d%d" % (color[0] * 99, color[1] * 99), color, rough=0.2, grime=0.45)
    rod((0, 0, 0), (0, 0, h), r, glass, e, verts=28)
    rod((0, 0, h), (0, 0, h + 0.016), r, glass, e, r2=r * 0.72, verts=28)
    lid = _flat("lid", rng.choice([(0.35, 0.07, 0.05), (0.07, 0.1, 0.2), (0.25, 0.23, 0.2)]), rough=0.4)
    rod((0, 0, h + 0.016), (0, 0, h + 0.042), r * 0.78, lid, e, verts=28)
    rod((0, 0, h * 0.26), (0, 0, h * 0.68), r + 0.0014, label_paper(), e, verts=28)
    words(text, _fit(text, h * 0.18, r * 2.1), ink(), e, at=(0, 0, h * 0.47), radius=r + 0.0028)
    return r


def stock(u0, u1, line, z, turn, rng):
    """Groceries along one shelf. line(u) gives (x, y) at u along it; turn faces them out."""
    u = u0 + 0.1
    while u < u1 - 0.1:
        if rng.random() < 0.72:
            make = rng.choices((can, carton, jar), (0.45, 0.3, 0.25))[0]
            e = empty("prop_" + make.__name__)
            make(e, rng)
            x, y = line(u)
            back = rng.uniform(-0.06, 0.12)
            e.location = (x + math.cos(turn) * back, y + math.sin(turn) * back, z)
            e.rotation_euler.z = turn + rng.uniform(-0.3, 0.3)
        u += rng.uniform(0.17, 0.26)
    bpy.context.view_layer.update()


# --- Crockery -----------------------------------------------------------------

def _turned(profile, material, parent, name, at=(0, 0, 0), sides=32):
    """A shape turned on a wheel: profile is (radius, height) from the foot, outside then inside."""
    verts, faces = [], []
    for r, z in profile:
        verts += [(at[0] + math.cos(k * math.tau / sides) * r, at[1] + math.sin(k * math.tau / sides) * r, at[2] + z)
                  for k in range(sides)]
    for j in range(len(profile) - 1):
        for k in range(sides):
            a, b = j * sides + k, j * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return _finish(ob, material, parent, name)


def china(color=(0.46, 0.44, 0.38)):
    return _flat("china%d%d%d" % tuple(c * 99 for c in color), color, rough=0.25, grime=0.55)


def bowl(e, color, z=0.0, r=0.1):
    m = china(color)
    _turned([(0.001, 0), (r * 0.5, 0), (r * 0.52, 0.01), (r * 0.82, 0.027), (r, 0.062), (r * 0.99, 0.068), (r * 0.92, 0.064),
             (r * 0.76, 0.034), (r * 0.45, 0.018), (0.001, 0.016)], m, e, "bowl", (0, 0, z))
    ring((0, 0, z + 0.048), r * 0.945, 0.0032, china((0.08, 0.12, 0.26)), e)


def mug(e, color, z=0.0, r=0.045, h=0.095):
    m = china(color)
    _turned([(0.001, 0), (r * 0.9, 0), (r, 0.008), (r, h), (r * 0.94, h + 0.003), (r * 0.86, h - 0.002), (r * 0.86, 0.012),
             (0.001, 0.012)], m, e, "mug", (0, 0, z))
    ring((0, r + 0.022, z + h * 0.52), 0.025, 0.0065, m, e, rot=(0, HALF, 0))
    ring((0, 0, z + h * 0.78), r + 0.0005, 0.0028, china((0.08, 0.12, 0.26)), e)


def plate(e, color, z=0.0, r=0.115):
    _turned([(0.001, 0), (r * 0.62, 0), (r, 0.016), (r * 0.98, 0.02), (r * 0.62, 0.008), (0.001, 0.007)], china(color), e,
            "plate", (0, 0, z))
    ring((0, 0, z + 0.017), r * 0.9, 0.0025, china((0.3, 0.06, 0.05)), e)


def table_setting(x, y, z):
    """Cups and bowls left on the prep table, 1.8 m of it from x."""
    white, blue, red, yellow = (0.46, 0.44, 0.38), (0.1, 0.18, 0.34), (0.34, 0.07, 0.05), (0.45, 0.32, 0.07)

    placed = [] # Built at the origin, put down afterwards.

    def put(name, dx, dy, turn=0.0):
        e = empty("prop_" + name)
        placed.append((e, (x + dx, y + dy, z), turn))
        return e

    stack = put("bowls", 0.1, 0.12)
    for k, c in enumerate((white, blue, white, yellow)):
        bowl(stack, c, k * 0.024)
    mug(put("mug", 0.31, -0.12, 2.4), red)
    e = put("setting", 0.52, -0.06)
    plate(e, white)
    bowl(e, red, 0.008, 0.078)
    mug(put("mug", 0.74, 0.14, -0.7), blue)
    mug(put("mug", 0.82, -0.13, 0.9), white)
    e = put("plates", 1.04, 0.08)
    for k in range(4):
        plate(e, white if k % 2 else blue, k * 0.01)
    bowl(put("bowl", 1.28, -0.12), blue)
    tipped = put("tipped", 1.45, 0.08, 0.5) # One on its side.
    on_side = empty("prop_side", (0, 0, 0))
    mug(on_side, yellow)
    on_side.parent = tipped
    on_side.rotation_euler.x = HALF * 0.995
    on_side.location = (0, 0.045, 0.046)
    e = put("setting", 1.68, -0.04)
    plate(e, yellow, r=0.075)
    mug(e, white, 0.008, 0.036, 0.062)
    spoon = mat("goods_spoon", (0.3, 0.29, 0.27), rough=0.3, metal=0.9, grime=0.6, scale=14)
    for dx, dy, turn in ((0.3, 0.1, 0.4), (0.62, 0.17, 1.9), (1.02, -0.17, -0.5)):
        e = put("spoon", dx, dy, turn)
        rod((-0.07, 0, 0.005), (0.045, 0, 0.007), 0.0045, spoon, e, verts=10)
        ball((0.065, 0, 0.007), (0.024, 0.015, 0.006), spoon, e)
    for e, at, turn in placed:
        e.location = at
        e.rotation_euler.z = turn
    bpy.context.view_layer.update()


# --- Set pieces ---------------------------------------------------------------

def _stand(e, x, y, z):
    """Put a flat down once built, its +x front turned to face -y."""
    e.location = (x, y, z)
    e.rotation_euler.z = -HALF
    bpy.context.view_layer.update()


def bedtime_clock(x, y, z, r=0.5):
    """The show's painted wall clock, stopped at bedtime."""
    e = empty("set_clock")
    wood = _flat("clock_rim", (0.3, 0.06, 0.045), scale=8)
    gold = _flat("clock_gold", (0.45, 0.3, 0.06), scale=8)
    face = _flat("clock_face", (0.5, 0.45, 0.31), grime=0.45, scale=4)
    blue = _flat("clock_blue", (0.06, 0.1, 0.24), scale=8)
    rod((-0.03, 0, 0), (0.025, 0, 0), r, wood, e, verts=64)
    rod((0.025, 0, 0), (0.031, 0, 0), r * 0.87, face, e, verts=64)
    ring((0.027, 0, 0), r * 0.94, r * 0.055, wood, e, rot=(0, HALF, 0))
    ring((0.034, 0, 0), r * 0.87, 0.012, gold, e, rot=(0, HALF, 0))
    for n in range(1, 13):
        a = n * math.pi / 6
        words(str(n), r * 0.17, blue, e, at=(0.0335, math.sin(a) * r * 0.69, math.cos(a) * r * 0.69))
    for k in range(60):
        a = k * math.pi / 30
        ball((0.031, math.sin(a) * r * 0.81, math.cos(a) * r * 0.81), 0.006 if k % 5 == 0 else 0.003, ink(), e)
    # A painted night inside the numbers.
    moon = [(math.cos(a) * 0.075, 0.19 + math.sin(a) * 0.075) for a in (math.radians(d) for d in range(60, 301, 20))]
    moon += [(0.038 + math.cos(a) * 0.057, 0.19 + math.sin(a) * 0.057) for a in (math.radians(d) for d in range(240, 119, -20))]
    cut(moon, 0.003, gold, e).location.x = 0.0325
    for sy, sz, sr in ((-0.14, 0.14, 0.035), (0.15, 0.1, 0.025), (0.11, -0.16, 0.032), (-0.12, -0.15, 0.022)):
        cut(_star(sy, sz, sr), 0.003, gold, e).location.x = 0.0325
    # Hands: a little past seven, long one on the three.
    for angle, length, width, depth in ((math.radians(217), r * 0.45, 0.03, 0.045), (math.radians(96), r * 0.66, 0.02, 0.055)):
        d = Vector((math.sin(angle), math.cos(angle)))
        s = Vector((d.y, -d.x))
        pts = [-d * 0.07 - s * width * 0.5, d * length * 0.8 - s * width * 0.35, d * length * 0.76 - s * width,
               d * length, d * length * 0.76 + s * width, d * length * 0.8 + s * width * 0.35, -d * 0.07 + s * width * 0.5]
        cut([(p.x, p.y) for p in pts], 0.006, ink(), e).location.x = depth
    rod((0.03, 0, 0), (0.066, 0, 0), 0.032, gold, e)
    _stand(e, x, y, z)


def sleepy_cloud(x, y):
    """A sawn plywood cloud, asleep, propped on its battens."""
    e = empty("set_cloud")
    white = _flat("cloud_white", (0.46, 0.49, 0.5), grime=0.5, scale=3.5)
    edge = _flat("cloud_edge", (0.09, 0.17, 0.32), scale=6)
    timber = mat("goods_batten", (0.24, 0.14, 0.065), rough=0.7, grime=0.7, scale=18)
    # The outline: scallops over the top, a flat foot.
    lumps = ((-0.52, 0.3, 0.23), (-0.24, 0.52, 0.27), (0.16, 0.6, 0.3), (0.5, 0.35, 0.25))
    outline = []
    for i in range(121):
        u = -0.75 + i * (1.5 / 120)
        top = max([cz + math.sqrt(r * r - (u - cx) ** 2) for cx, cz, r in lumps if abs(u - cx) < r] or [0.0])
        if top > 0.0:
            outline.append((u, top))
    outline += [(outline[-1][0], 0.06), (outline[0][0], 0.06)]
    cut(outline, 0.04, edge, e)
    mid = Vector((0.0, 0.36))
    inner = [((Vector(p) - mid) * 0.9 + mid) for p in outline]
    cut([(p.x, p.y) for p in inner], 0.008, white, e).location.x = 0.022
    blush = _flat("cloud_blush", (0.45, 0.16, 0.15))
    for side in (-1, 1):
        lid = [(0.031, side * 0.17 + k * 0.03, 0.46 - math.cos(k * math.pi / 6) * 0.035) for k in range(-3, 4)]
        for p, q in zip(lid, lid[1:]):
            rod(p, q, 0.009, ink(), e, verts=10)
        for p in lid[1:-1:2]:
            rod(p, (p[0], p[1] + (p[1] - side * 0.17) * 0.25, p[2] - 0.035), 0.0045, ink(), e, verts=8)
        ball((0.027, side * 0.31, 0.34), (0.006, 0.065, 0.04), blush, e)
    smile = [(0.031, k * 0.022, 0.33 - math.cos(k * math.pi / 8) * 0.032) for k in range(-4, 5)]
    for p, q in zip(smile, smile[1:]):
        rod(p, q, 0.0085, ink(), e, verts=10)
    for side in (-1, 1):
        box((-0.032, side * 0.4, 0.28), (0.024, 0.06, 0.52), timber, e)
        box((-0.07, side * 0.4, 0.012), (0.1, 0.07, 0.024), timber, e)
    _stand(e, x, y, 0.0)
