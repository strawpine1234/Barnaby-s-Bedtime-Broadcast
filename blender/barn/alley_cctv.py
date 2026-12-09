"""The security cameras themselves: an old-style box camera with a lens, sun hood and red lamp on a ceiling bracket at
each of the camera positions. Run from inside alley_blockout.py after the camera views are made (uses CAM_OBJ, CAMS,
Gear, tone, H, sc, bpy, bmesh, math, Vector).
The views are untouched. Many points are too close into a corner for a camera behind them, so each model is moved out
into the room, and up, only as far as it needs: always above the top edge of its own picture, so none sees itself."""
IVORY, SHADOW = tone("cctv_ivory", 206, 200, 182), tone("cctv_dark", 34, 34, 38)
METALWORK, RING = tone("cctv_bracket", 112, 116, 124), tone("chrome", 176, 180, 188)
LENS, GLINT = tone("cctv_glass", 18, 30, 52), tone("cctv_glint", 150, 190, 230)
LEAD = tone("cctv_lead", 20, 20, 22)

def glowing(name, r, g, b, strength):
    m = tone(name, r, g, b); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (*m.diffuse_color[:3], 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m

LAMP = glowing("cctv_lamp", 255, 40, 32, 3.0)

def rounded(u, lo, hi, m, r):
    made = bmesh.ops.create_cube(u.bm, size=1.0)["verts"]
    for v in made: v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
    edges = list({e for v in made for e in v.link_edges})
    new = bmesh.ops.bevel(u.bm, geom=edges, offset=r, segments=2, affect="EDGES", profile=0.5)
    i = u.slot(m)
    for f in {f for v in new["verts"] for f in v.link_faces}: f.material_index = i

def head_mesh():
    """In the view's own directions: x right, y up, z back from the lens point. One shape, shared by every camera."""
    u = Gear()
    rounded(u, (-0.068, -0.062, 0.135), (0.068, 0.062, 0.385), IVORY, 0.014)          # body
    rounded(u, (-0.060, -0.054, 0.383), (0.060, 0.054, 0.402), SHADOW, 0.005)         # back plate
    for x in (-0.028, 0.028):                                                         # its two sockets
        u.rod((x, -0.012, 0.40), (x, -0.012, 0.43), 0.012, RING, 10)
    u.rod((0, 0, 0.105), (0, 0, 0.14), 0.05, SHADOW, 20)                              # lens mount
    u.rod((0, 0, 0.07), (0, 0, 0.108), 0.043, SHADOW, 20)                             # barrel
    for z in (0.079, 0.088, 0.097):                                                   # focus ring ridges
        u.rod((0, 0, z), (0, 0, z + 0.004), 0.047, SHADOW, 24)
    u.rod((0, 0, 0.064), (0, 0, 0.074), 0.046, RING, 24)                              # front ring
    u.rod((0, 0, 0.061), (0, 0, 0.066), 0.033, LENS, 20)                              # glass
    u.ball((-0.011, 0.012, 0.0615), 0.008, 0.008, 0.002, GLINT, 1)
    rounded(u, (-0.084, 0.068, 0.062), (0.084, 0.080, 0.37), IVORY, 0.004)            # sun hood
    for side in (-1, 1):
        a, b = sorted((side * 0.074, side * 0.084))
        rounded(u, (a, 0.022, 0.095), (b, 0.072, 0.30), IVORY, 0.003)
        for k in range(5):                                                            # vent slots
            a, b = sorted((side * 0.067, side * 0.0695))
            u.box((a, -0.045, 0.25 + k * 0.022), (b, 0.005, 0.26 + k * 0.022), SHADOW)
    for x in (-0.03, 0.03):                                                           # spacers holding the hood
        u.box((x - 0.008, 0.06, 0.18), (x + 0.008, 0.07, 0.30), SHADOW)
    u.rod((0.044, -0.04, 0.124), (0.044, -0.04, 0.137), 0.012, SHADOW, 10)            # lamp collar
    u.ball((0.044, -0.04, 0.122), 0.008, 0.008, 0.006, LAMP, 2)
    u.box((-0.05, -0.048, 0.1335), (-0.012, -0.036, 0.136), RING)                     # maker's plate
    u.rod((0, 0.078, 0.255), (0, 0.098, 0.255), 0.02, METALWORK, 12)                  # stud the bracket takes
    u.bm.normal_update()
    me = bpy.data.meshes.new("cctv_head"); u.bm.to_mesh(me); u.bm.free()
    for m in u.mats: me.materials.append(m)
    return me

def mount(n, cam, at, size, ceiling):
    """The bracket from the ceiling to the stud on top of the camera, and the lead looping up beside it."""
    u = Gear()
    turn = cam.rotation_euler.to_matrix()
    def of(x, y, z): return at + turn @ (Vector((x, y, z)) * size)
    stud = of(0, 0.098, 0.255)
    knuckle = stud + Vector((0, 0, 0.022 * size))
    knuckle.z = min(knuckle.z, ceiling - 0.02 * size)
    u.rod(stud, knuckle, 0.012 * size, METALWORK, 8)
    u.ball(tuple(knuckle), 0.027 * size, 0.027 * size, 0.027 * size, SHADOW, 2)            # swivel
    top = Vector((knuckle.x, knuckle.y, ceiling))
    u.rod(knuckle, top, 0.017 * size, METALWORK, 10)
    u.rod(top - Vector((0, 0, 0.014 * size)), top, 0.062 * size, METALWORK, 18)           # ceiling plate
    for dx, dy in ((0.04, 0), (-0.02, 0.035), (-0.02, -0.035)):                           # screws
        p = top + Vector((dx * size, dy * size, -0.016 * size))
        u.ball(tuple(p), 0.008 * size, 0.008 * size, 0.005 * size, RING, 1)
    back = turn @ Vector((0, 0, 1)); flat = Vector((back.x, back.y, 0)).normalized()
    for x, m in ((-0.028, LEAD), (0.028, LEAD)):
        a = of(x, -0.012, 0.43); end = top + flat * (0.07 * size) + (turn @ Vector((x, 0, 0))) * size
        sag = a + flat * (0.04 * size) + Vector((0, 0, -0.045 * size))
        rise = a.lerp(end, 0.55) + flat * (0.05 * size)
        points = [a]
        for k in range(1, 13):                                                            # a smooth curve through them
            t = k / 12
            points.append(a * (1 - t) ** 3 + sag * 3 * t * (1 - t) ** 2 + rise * 3 * t * t * (1 - t) + end * t ** 3)
        for p in points: p.z = min(p.z, ceiling - 0.004)
        u.run(points, 0.0065 * size, m, 6)
    u.finish(f"cctvmount{n}")

def fit(cam, shape, size, ceiling, dg):
    """Where to hang a camera: clear of what is behind its view point, under the ceiling and out of its own picture."""
    turn = cam.rotation_euler.to_matrix()
    ahead = turn @ Vector((0, 0, -1)); flat = Vector((ahead.x, ahead.y, 0)).normalized()
    side = Vector((-flat.y, flat.x, 0))
    wide = 18.0 / cam.data.lens                                   # half the picture's width per metre of depth
    tall = wide * 9 / 16 + 0.025                                  # and its height, with a margin
    room = 9.0                                                    # how far back it is to the nearest surface
    for across in (-0.09, 0.0, 0.09):
        for up in (-0.06, 0.05):
            hit, loc = sc.ray_cast(dg, cam.location + side * across + Vector((0, 0, up)), -flat, distance=2.0)[:2]
            if hit: room = min(room, (loc - cam.location).dot(-flat))
    points = [turn @ (v.co * size) for v in shape.vertices]
    back = turn.transposed()
    for lift in [k * 0.005 for k in range(52)]:
        for out in [k * 0.01 for k in range(61)]:
            move = flat * out + Vector((0, 0, lift))
            if max((move + p).dot(-flat) for p in points) > room - 0.07 * size: continue    # a few cm for the leads
            if cam.location.z + lift + max(p.z for p in points) > ceiling - 0.012: continue
            local = [back @ (move + p) for p in points]
            if any(q.z < -0.02 and q.y < -q.z * tall and abs(q.x) < -q.z * (wide + 0.025) for q in local): continue
            return cam.location + move
    return None

def cameras():
    shape = head_mesh()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    places = {}
    for n in CAMS:                                                 # all placed before any is built, so none measures another
        ceiling = -0.12 if n == 14 else H
        for size in (1.0, 0.92, 0.84, 0.76, 0.68, 0.6, 0.52, 0.44, 0.36, 0.28):   # as big as the spot allows
            at = fit(CAM_OBJ[n], shape, size, ceiling, dg)
            if at: break
        else:
            raise RuntimeError(f"no room to hang camera {n}")
        places[n] = (at, size, ceiling)
    for n, (at, size, ceiling) in places.items():
        cam = CAM_OBJ[n]
        o = bpy.data.objects.new(f"al_cctv{n}", shape); sc.collection.objects.link(o)
        o.location = at; o.rotation_euler = cam.rotation_euler; o.scale = (size, size, size)
        mount(n, cam, at, size, ceiling)
        CCTV_MOVED[n] = [round((at - cam.location).length, 2), size]

CCTV_MOVED = {}
cameras()
