"""Wooden counters for the kitchen, prize counter and shoe rental. Run from inside alley_blockout.py after the floors
(uses floor_mat, noise, rgb, rng, np, S, link, mat). counter() takes the same sketch rectangle and height as the
placeholder box it replaces and stays inside it, so routes, camera views and jumps are unchanged. Each counter is one
mesh: recessed toe kick, framed raised panels, a thick overhanging worktop and, on the customers' side, a brass strip."""
KICK, TOP, INSET, FRAME = 0.1, 0.07, 0.05, 0.025

def timber(base, boards):
    """Fine grain running along the picture's width; boards > 1 gives a butcher-block of strips."""
    img = np.ones((N512, N512, 3), np.float32) * base
    if boards > 1:
        w = N512 // boards
        for i in range(boards): img[yy // w == i] *= 0.9 + rng.random() * 0.2
        img[yy % w < 2] *= 0.72
    grain = noise(5, 192) * 0.22 + noise(16, 96) * 0.16 + noise(64, 256) * 0.08
    return img * (1 + grain)[..., None]

_state = rng.bit_generator.state                       # leave the wall panelling's boards as they were
COUNTER_WOOD = floor_mat("counter_wood", timber(rgb(132, 62, 34), 1))     # reddish cherry
COUNTER_TOP = floor_mat("counter_top", timber(rgb(190, 134, 72), 8))      # honey butcher block
rng.bit_generator.state = _state
COUNTER_DARK = mat("counter_kick", (0.03, 0.016, 0.01))
BRASS = mat("brass", (0.55, 0.36, 0.08))
COUNTER_MATS = [COUNTER_WOOD, COUNTER_TOP, COUNTER_DARK, BRASS]

def part(bm, lo, hi, m, grain, bevel=0.0):
    """One board, given by two corners in metres. grain is the axis (0 x, 1 y, 2 z) its fibres follow."""
    made = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in made:
        v.co = Vector([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
    faces = {f for v in made for f in v.link_faces}
    for f in faces: f.material_index = m
    if bevel:
        edges = {e for f in faces for e in f.edges}
        faces |= set(bmesh.ops.bevel(bm, geom=list(edges), offset=bevel, segments=1, affect="EDGES", profile=0.5)["faces"])
    uv = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in [f for f in faces if f.is_valid]:
        f.material_index = m
        flat = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != flat]
        if b == grain: a, b = b, a
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[a] / 1.2, loop.vert.co[b] / 0.6)

def counter(name, x1, y1, x2, y2, h, panels="nswe", brass=""):
    """panels / brass: which sides (n s w e, north being up on the sketch) are visible and which face customers."""
    lo = [(x1 - 584) * S, -(y2 - 307) * S]; hi = [(x2 - 584) * S, -(y1 - 307) * S]
    body_lo = [lo[0] + INSET, lo[1] + INSET]; body_hi = [hi[0] - INSET, hi[1] - INSET]
    long_axis = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1
    bm = bmesh.new()
    part(bm, (body_lo[0] + 0.03, body_lo[1] + 0.03, 0.0), (body_hi[0] - 0.03, body_hi[1] - 0.03, KICK), 2, long_axis)
    part(bm, (body_lo[0], body_lo[1], KICK), (body_hi[0], body_hi[1], h - TOP), 0, 2)
    part(bm, (lo[0], lo[1], h - TOP), (hi[0], hi[1], h), 1, long_axis, bevel=0.016)
    for side in "nswe":
        axis = 0 if side in "ns" else 1                 # the face runs along this axis
        deep = 1 - axis
        out = 1 if side in "ne" else -1
        face = body_hi[deep] if out > 0 else body_lo[deep]
        a, b = body_lo[axis], body_hi[axis]
        if side in "ns":                                # the long way round takes the corners, so none overlap
            a -= FRAME if "w" in panels else 0.0
            b += FRAME if "e" in panels else 0.0

        def board(u0, u1, z0, z1, proud, m, grain_axis, bevel=0.0):
            p, q = [0.0, 0.0, z0], [0.0, 0.0, z1]
            p[axis], q[axis] = u0, u1
            p[deep], q[deep] = sorted((face, face + out * proud))
            part(bm, p, q, m, grain_axis, bevel)

        if side in panels:
            bays = max(1, round((b - a) / 0.6)); stile = 0.07
            step = (b - a - stile) / bays
            low_rail, high_rail = KICK + 0.09, h - TOP - 0.1
            for i in range(bays + 1):
                board(a + i * step, a + i * step + stile, KICK, h - TOP, FRAME, 0, 2)
            for i in range(bays):
                u0, u1 = a + i * step + stile, a + (i + 1) * step
                board(u0, u1, KICK, low_rail, FRAME, 0, axis)
                board(u0, u1, high_rail, h - TOP, FRAME, 0, axis)
                board(u0 + 0.035, u1 - 0.035, low_rail + 0.035, high_rail - 0.035, 0.018, 0, 2, bevel=0.009)
        if side in brass:
            board(a, b, h - TOP - 0.05, h - TOP - 0.022, 0.042, 3, axis, bevel=0.006)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(name, me, COUNTER_MATS[0])                 # link() gives the first slot
    for m in COUNTER_MATS[1:]: me.materials.append(m)
    return o
