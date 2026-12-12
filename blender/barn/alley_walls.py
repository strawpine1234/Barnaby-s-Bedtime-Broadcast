"""Wood panelling on the bottom third of every wall, a rail, then paper or paint above. Run from inside
alley_blockout.py (uses its mat, P, S, sc, WALL, and alley_floors.py's FLOORS, noise, rgb and floor painters).
The wall boxes themselves are re-faced, so there is no second skin to flicker against them."""
PANEL_TOP, RAIL_TOP = 1.05, 1.13

def panelling():
    """Eight upright boards, each its own shade, grain running up them, dark grooves between."""
    w = N512 // 8; board = xx // w
    img = np.zeros((N512, N512, 3), np.float32)
    for i in range(8):
        img[board == i] = rgb(138, 90, 50) * (0.88 + rng.random() * 0.24)
    img = img * (1 + noise(192, 5) * 0.2 + noise(96, 20) * 0.1)[..., None]
    img[xx % w < 4] *= 0.4
    img[(xx % w >= 4) & (xx % w < 7)] *= 1.22                        # the lit edge of each groove
    return img

def textured(name, path, tone):
    """A material showing an image already on disk."""
    old = bpy.data.images.get(f"al_{name}")
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.load(path); im.name = f"al_{name}"
    m = mat(name, tone); m.use_nodes = True; nodes = m.node_tree.nodes
    tex = nodes.get("wall_tex") or nodes.new("ShaderNodeTexImage")
    tex.name = "wall_tex"; tex.image = im; nodes.active = tex
    m.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return m

floor_mat("panel", panelling())                                      # saves tex/floor_panel.png with the others
PANEL = textured("panel", TEXDIR + "floor_panel.png", (0.42, 0.27, 0.15))
RAIL = mat("rail", (0.2, 0.11, 0.05))
NAVY = mat("navy_paint", (0.028, 0.055, 0.17))     # no longer used; the staff rooms take adobe plaster
# the floor under a wall face says which room it looks into: material, metres per tile
PAPER = {
    "cosmic":  (textured("paper_sheriff", WEST_PAPER_FILES["sheriff"], (0.2, 0.06, 0.05)), 1.0),
    "weave":   (textured("paper_brands", WEST_PAPER_FILES["brands"], (0.14, 0.07, 0.03)), 1.0),
    "checker": (textured("paper_bandana", WEST_PAPER_FILES["bandana"], (0.3, 0.05, 0.05)), 1.0),
    "lino":    (textured("paper_adobe", WEST_PAPER_FILES["adobe"], (0.3, 0.16, 0.08)), 1.0),
}

def room_at(world):
    px, py = world.x / S + 584, 307 - world.y / S
    for name, (paint, size, rects) in FLOORS.items():
        if any(x1 <= px <= x2 and y1 <= py <= y2 for x1, y1, x2, y2 in rects):
            return name
    return None                                                     # outside the building

def reface(o):
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    mw = o.matrix_world; turn = mw.to_3x3()
    verts, faces, mats, uvs = [], [], [], []
    mlist = [WALL, PANEL, RAIL] + [m for m, size in PAPER.values()]

    def face(corners, m, size, normal):
        right = (-(turn @ Vector(normal))).cross(Vector((0, 0, 1)))  # the viewer's right, so paper is never mirrored
        k = len(verts); verts.extend(corners); faces.append((k, k + 1, k + 2, k + 3)); mats.append(mlist.index(m))
        for c in corners:
            w = mw @ Vector(c); uvs.append((w.dot(right) / size, w.z / size))

    def side(normal, a, b, point):
        """One upright face from a to b along the wall: split where the room changes, then into bands of height."""
        steps = max(1, math.ceil(abs(b - a) / 0.05)); runs = []
        for i in range(steps):
            t0, t1 = a + (b - a) * i / steps, a + (b - a) * (i + 1) / steps
            room = room_at(mw @ (Vector(point((t0 + t1) / 2, 0)) + Vector(normal) * 0.12))
            if runs and runs[-1][2] == room: runs[-1][1] = t1
            else: runs.append([t0, t1, room])
        base = o.location.z
        for t0, t1, room in runs:
            for low, high, kind in ((-9, PANEL_TOP, "panel"), (PANEL_TOP, RAIL_TOP, "rail"), (RAIL_TOP, 99, "paper")):
                lo, hi = max(z0, low - base), min(z1, high - base)
                if hi - lo < 1e-4: continue
                if room is None: m, size = WALL, 1.0
                elif kind == "panel": m, size = PANEL, 1.2
                elif kind == "rail": m, size = RAIL, 1.0
                else: m, size = PAPER[room]
                face([point(t0, lo), point(t1, lo), point(t1, hi), point(t0, hi)], m, size, normal)

    side((0, -1, 0), x0, x1, lambda t, z: (t, y0, z))
    side((0, 1, 0), x1, x0, lambda t, z: (t, y1, z))
    side((1, 0, 0), y0, y1, lambda t, z: (x1, t, z))
    side((-1, 0, 0), y1, y0, lambda t, z: (x0, t, z))
    face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], WALL, 1.0, (0, 0, 1))
    face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], WALL, 1.0, (0, 0, -1))

    me = bpy.data.meshes.new(o.name[3:])
    me.from_pydata(verts, [], faces)
    for m in mlist: me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    layer = me.uv_layers.new(name="UVMap")
    for loop, uv in zip(layer.data, uvs): loop.uv = uv
    me.update(); o.data = me

bpy.context.view_layer.update()
for o in list(sc.collection.all_objects):
    if o.name.startswith("al_wall") and o.data.materials[0] == WALL:
        reface(o)
