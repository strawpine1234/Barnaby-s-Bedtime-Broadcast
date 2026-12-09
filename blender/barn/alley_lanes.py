"""The eight bowling lanes: boards with arrows and spots, rounded gutters, turned pins, ball returns, the painted
masking boards over the pit and the pinsetting machines behind them. Run from inside alley_blockout.py after
alley_arcade.py (uses Unit, tone, part, GLYPHS, mat, link, P, S, TEXDIR, BRASS, COUNTER_WOOD, np, bmesh, math, Vector).
Everything stays in the grey lanes' footprint. Each piece the walkthrough must not wrap together is its own object, since
it gives every object one convex collision shape. Pins and machines share one mesh each, to save vertices."""
import random

SLOT, TOP_Z = 34.25, 0.12                    # a lane's share of the width (sketch px) and the height of its boards (m)
LANE_W = 0.84                                # metres
LANE_X0, LANE_X1 = 1040, 1271                 # foul line to pit, sketch px
HEAD_X, ROW_X, PIN_GAP = 1251, 5.0, 0.228     # head pin, row spacing (px), pin spacing across (m)
GLYPHS.update({"W": "10001 10001 10001 10101 10101 11011 10001", "Y": "10001 10001 01010 00100 00100 00100 00100",
               "6": "01110 10000 11110 10001 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
               "8": "01110 10001 10001 01110 10001 10001 01110", "'": "00100 00100 01000 00000 00000 00000 00000"})

def wx(px): return (px - 584) * S
def wy(py): return -(py - 307) * S
def lane_mid(i): return wy(134 + (i + 0.5) * SLOT)

# ---------------- painted pictures (arrays run top row first) ----------------
def picture_mat(name, pixels, glow=0.0):
    h, w = pixels.shape[:2]
    old = bpy.data.images.get("al_" + name)
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.new("al_" + name, w, h, alpha=True)
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(pixels[::-1], 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = TEXDIR + name + ".png"; im.file_format = "PNG"; im.save()
    m = mat(name, tuple(float(v) for v in a[..., :3].mean((0, 1)))); m.use_nodes = True; nodes = m.node_tree.nodes
    tex = nodes.get("pic_tex") or nodes.new("ShaderNodeTexImage"); tex.name = "pic_tex"; tex.image = im; nodes.active = tex
    bsdf = nodes["Principled BSDF"]
    m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if glow:
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = glow
    return m

def c3(r, g, b): return np.array((r, g, b), np.float32) / 255.0

def spot(img, cx, cy, rx, ry, colour):
    ys, xs = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    img[((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1] = colour

def boards(w, h, n, base, seed):
    """n boards running along the picture's width, each its own shade, with grain and a thin dark seam."""
    r = np.random.default_rng(seed)
    img = np.ones((h, w, 3), np.float32) * base
    edges = np.linspace(0, h, n + 1).astype(int)
    for y0, y1 in zip(edges, edges[1:]):
        grain = np.interp(np.arange(w), np.linspace(0, w, 40), r.uniform(-0.09, 0.09, 40))
        fine = np.interp(np.arange(w), np.linspace(0, w, 300), r.uniform(-0.035, 0.035, 300))
        img[y0:y1] *= (r.uniform(0.9, 1.1) + grain + fine)[None, :, None]
        img[y0:y0 + 1] *= 0.78
    return img

def lane_art():
    """2048 x 320: foul line on the left, pit on the right. 39 boards of pale maple, darker pine mid-lane."""
    w, h = 2048, 320
    img = boards(w, h, 39, c3(212, 158, 90), 5)
    img[:, 330:1450] *= np.array((1.06, 1.05, 1.0), np.float32)
    px = lambda sx: (sx - LANE_X0) / (LANE_X1 - LANE_X0) * w
    across = lambda m: h / 2 + m / LANE_W * h
    dark, red = c3(62, 28, 16), c3(150, 40, 34)
    img[:, 0:14] = c3(20, 16, 16)                                              # foul line
    for k in (-3, -2, -1, 1, 2, 3): spot(img, 130, across(k * 0.11), 6, 8, dark)
    for k in range(-3, 4):                                                     # the seven aiming arrows, pointing at the pins
        tip, cy = 640 - abs(k) * 55, across(k * 0.105)
        ys, xs = np.mgrid[0:h, 0:w]
        img[(xs <= tip) & (xs >= tip - 80) & (np.abs(ys - cy) <= (tip - xs) * 0.17)] = red if k == 0 else dark
    deck = int(px(HEAD_X - 4))
    img[:, deck:] = boards(w - deck, h, 39, c3(226, 186, 124), 9)
    img[:, deck - 4:deck] *= 0.6
    for row in range(4):
        for k in range(row + 1):
            spot(img, px(HEAD_X + row * ROW_X), across((k - row / 2) * PIN_GAP), 10, 17, c3(96, 62, 40))
    shine = 1 + 0.07 * np.exp(-((np.arange(h) - h * 0.38) / 26.0) ** 2) + 0.05 * np.exp(-((np.arange(h) - h * 0.7) / 14.0) ** 2)
    return img * shine[:, None, None]

def approach_art():
    """256 x 2048 across all eight lanes: boards running toward the pins, with two rows of standing dots per lane."""
    w, h = 256, 2048
    strips = [boards(w, 42, 3, c3(196, 140, 78), 30 + i) for i in range(h // 42 + 1)]
    img = np.concatenate(strips, 0)[:h]
    for i in range(8):
        mid = (i + 0.5) * h / 8
        for x in (70, 190):
            for k in (-2, -1, 0, 1, 2): spot(img, x, mid + k * 36, 5, 5, c3(60, 30, 18))
    img[:, :6] = c3(120, 80, 44); img[:, -5:] = c3(20, 16, 16)
    return img

def lettering(img, body, cx, y, size, colour, shadow):
    x = int(cx - (len(body) * 6 * size - size) / 2)
    for ch in body:
        if ch in GLYPHS:
            for off, col_ in ((max(2, size // 2), shadow), (0, colour)):
                for j, row in enumerate(GLYPHS[ch].split()):
                    for i, bit in enumerate(row):
                        if bit == "1": img[y + j * size + off:y + (j + 1) * size + off, x + i * size + off:x + (i + 1) * size + off] = col_
        x += 6 * size

def mask_art():
    """2048 x 128 across all eight lanes, as seen from the bowlers (lane 1 on the left): a night-time ranch with a red
    barn over each pair of lanes, the lane numbers and the alley's name."""
    w, h = 2048, 128
    r = np.random.default_rng(17)
    t = np.linspace(0, 1, h)[:, None, None]
    img = np.ones((h, w, 3), np.float32) * (c3(20, 18, 62) * (1 - t) + c3(150, 52, 104) * t)
    for k in range(260):
        x, y = int(r.integers(2, w - 3)), int(r.integers(8, 70)); img[y:y + 2, x:x + 2] = c3(240, 236, 214)
    xs = np.arange(w)
    for base, amp, step, colour in ((92, 12, 190, c3(62, 28, 74)), (108, 8, 120, c3(30, 66, 52))):      # two lines of hills
        top = base + amp * np.sin(xs / step * 2.1 + base) + amp * 0.4 * np.sin(xs / step * 5.3)
        img[np.arange(h)[:, None] >= top[None, :]] = colour
    red, trim, roof = c3(188, 44, 40), c3(244, 232, 206), c3(90, 30, 34)
    for cx in (256, 1792):                                                       # barns on the outer pairs
        img[62:112, cx - 52:cx + 52] = red
        for j in range(30): half = int(62 - (29 - j) * 1.9); img[33 + j:34 + j, cx - half:cx + half] = roof
        img[62:66, cx - 56:cx + 56] = trim; img[76:112, cx - 20:cx + 20] = trim; img[79:112, cx - 17:cx + 17] = roof
        for j in range(33): img[79 + j, cx - 17 + j:cx - 14 + j] = trim; img[79 + j, cx + 14 - j:cx + 17 - j] = trim
    spot(img, 520, 40, 22, 22, c3(250, 224, 140)); spot(img, 531, 34, 19, 19, img[34, 575].copy())         # a crescent moon
    for i in range(9):                                                           # a gilt line between lanes
        x = min(w - 3, max(0, int(i * w / 8) - 1)); img[:, x:x + 3] = c3(214, 160, 60)
    lettering(img, "BARNABY'S BOWLING BARN", 1024, 22, 7, c3(255, 224, 96), c3(40, 10, 24))
    for i in range(8):
        cx = int((i + 0.5) * w / 8)
        spot(img, cx, 102, 18, 18, trim); spot(img, cx, 102, 15, 15, red)
        lettering(img, str(i + 1), cx, 92, 3, trim, roof)
    img[:5] = c3(214, 160, 60); img[-5:] = c3(214, 160, 60)
    return img

LANE_PIC = picture_mat("lane_boards", lane_art())
APPROACH_PIC = picture_mat("lane_approach", approach_art())
MASK_PIC = picture_mat("lane_masking", mask_art(), 0.55)

MAPLE = tone("lane_edge", 150, 100, 56)
GUTTER, CAPPING = tone("gutter", 40, 42, 54), tone("capping", 176, 180, 188)
STEEL, DARKSTEEL = tone("steel", 132, 138, 148), tone("darksteel", 58, 62, 72)
RUBBER, CUSHION = tone("rubber", 22, 20, 22), tone("cushion", 30, 27, 32)
PINWHITE, PINRED = tone("pinwhite", 244, 240, 228), tone("pinred", 204, 32, 40)
SAFETY, COPPER = tone("safety", 232, 176, 40), tone("copper", 172, 104, 60)
BALLS = [tone("ball_%s" % n, *c) for n, c in (("red", (176, 28, 40)), ("blue", (32, 66, 176)), ("black", (26, 24, 30)),
                                              ("green", (26, 130, 90)), ("purple", (112, 44, 150)), ("orange", (226, 110, 30)))]

def quad(name, corners, uvs, m):
    """One flat picture."""
    me = bpy.data.meshes.new(name); me.from_pydata(corners, [], [tuple(range(len(corners)))])
    uv = me.uv_layers.new(name="UVMap")
    for loop, p in zip(uv.data, uvs): loop.uv = p
    return link(name, me, m)

class Gear(Unit):
    """Unit plus the shapes machinery needs: rods between any two points and drums lying along an axis."""
    def rod(self, a, b, r, m, seg=8):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        side = d.orthogonal().normalized(); other = d.cross(side)
        rings = [[self.bm.verts.new(p + side * (r * math.cos(math.tau * k / seg)) + other * (r * math.sin(math.tau * k / seg)))
                  for k in range(seg)] for p in (a, b)]
        made = [self.bm.faces.new((rings[0][k], rings[0][(k + 1) % seg], rings[1][(k + 1) % seg], rings[1][k])) for k in range(seg)]
        ends = [self.bm.faces.new(list(reversed(rings[0]))), self.bm.faces.new(rings[1])]
        i = self.slot(m)
        for f in made: f.material_index = i; f.smooth = True
        for f in ends: f.material_index = i
    def run(self, points, r, m, seg=6):
        for a, b in zip(points, points[1:]): self.rod(a, b, r, m, seg)

# ---------------- the lanes and their gutters ----------------
def lane_bed(i):
    x0, x1, mid = wx(LANE_X0), wx(LANE_X1), lane_mid(i)
    y0, y1 = mid - LANE_W / 2, mid + LANE_W / 2
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    v = [bm.verts.new((x, y, z)) for z in (0.0, TOP_Z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    top = bm.faces.new(v[4:])
    for loop, p in zip(top.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): loop[uv].uv = p
    for a, b, c, d in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new((v[a], v[b], v[c], v[d])).material_index = 1
    me = bpy.data.meshes.new(f"lane{i}"); bm.to_mesh(me); bm.free()
    link(f"lane{i}", me, LANE_PIC); me.materials.append(MAPLE)

# the gutter's outline: how far out from the lane's edge, and how high
TROUGH = [(0.0, 0.0), (0.0, TOP_Z - 0.004), (0.012, 0.074), (0.036, 0.048), (0.072, 0.038), (0.108, 0.048), (0.132, 0.074),
          (0.145, TOP_Z - 0.004), (0.145, 0.138), (0.162, 0.148), (0.18, 0.138), (0.18, 0.0)]

def gutter(i, side):
    edge = lane_mid(i) + side * LANE_W / 2
    u = Gear()
    ends = [[u.bm.verts.new((x, edge + side * out, z)) for out, z in TROUGH] for x in (wx(LANE_X0), wx(LANE_X1))]
    n = len(TROUGH)
    for k in range(n):
        f = u.bm.faces.new((ends[0][k], ends[1][k], ends[1][(k + 1) % n], ends[0][(k + 1) % n]))
        f.material_index = u.slot(CAPPING if 7 <= k <= 9 else GUTTER); f.smooth = 1 <= k <= 5
    for end in ends: u.bm.faces.new(end).material_index = u.slot(GUTTER)
    bmesh.ops.recalc_face_normals(u.bm, faces=u.bm.faces[:])
    u.finish(f"gutter{i}_{'n' if side > 0 else 's'}")

# ---------------- pins: one turned shape, shared by all of them ----------------
def pin_mesh():
    profile = [(0.033, 0.0), (0.046, 0.025), (0.06, 0.075), (0.062, 0.11), (0.055, 0.155), (0.038, 0.205), (0.027, 0.238),
               (0.025, 0.255), (0.0255, 0.267), (0.027, 0.28), (0.031, 0.3), (0.0345, 0.33), (0.031, 0.358), (0.019, 0.375),
               (0.006, 0.381)]
    seg = 12
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(math.tau * k / seg), r * math.sin(math.tau * k / seg), z)) for k in range(seg)]
             for r, z in profile]
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(seg):
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])); f.smooth = True
            f.material_index = 1 if j in (6, 8) else 0                          # two red bands round the neck
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new("pinshape"); bm.to_mesh(me); bm.free()
    me.materials.append(PINWHITE); me.materials.append(PINRED)
    return me

def pins():
    shape = pin_mesh()
    left_down = {1: [(2, 0), (3, 0)], 4: [(1, 1)], 6: [(0, 0), (2, 2), (3, 3)]}    # knocked over in the last game
    r = random.Random(12)
    def new(i, row, k):
        o = bpy.data.objects.new(f"al_pin{i}_{row}_{k}", shape); sc.collection.objects.link(o); return o
    for i in range(8):
        mid = lane_mid(i)
        standing, lying = [], []
        for row in range(4):
            for k in range(row + 1):
                if (row, k) in left_down.get(i, []): continue
                o = new(i, row, k)
                o.location = (wx(HEAD_X + row * ROW_X), mid - (k - row / 2) * PIN_GAP, TOP_Z); o.rotation_euler.z = r.uniform(0, math.tau)
                standing.append(Vector((o.location.x, o.location.y)))
        for row, k in left_down.get(i, []):
            for attempt in range(4000):                       # anywhere on the deck where it touches nothing
                base = Vector((r.uniform(wx(1247), wx(1269)), mid + r.uniform(-0.36, 0.36)))
                turn = r.uniform(0, math.tau)
                axis = [base + Vector((math.cos(turn), math.sin(turn))) * (0.34 * j / 8) for j in range(9)]
                end = axis[-1] + (axis[-1] - base).normalized() * 0.04
                if not (wx(1245) < end.x < wx(1268.5) and abs(end.y - mid) < 0.37 and wx(1245) < base.x): continue
                if all((a - b).length > 0.125 for a in axis for b in standing + lying): break
            else:
                raise RuntimeError(f"no room for the fallen pin {i} {row} {k}")
            lying += axis
            o = new(i, row, k)
            o.location = (base.x, base.y, TOP_Z + 0.058); o.rotation_euler = (0, math.pi / 2, turn)

# ---------------- ball returns: one between each pair of lanes, with balls waiting ----------------
def bowl_ball(u, c, m, r):
    """A ball with its three finger holes turned somewhere on top."""
    u.ball(c, 0.105, 0.105, 0.105, m, 3)
    turn = r.uniform(0, math.tau)
    for da, tip in ((0.0, 0.42), (-0.3, 0.16), (0.3, 0.16)):
        a, t = turn + da, tip
        d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        u.rod(Vector(c) + d * 0.098, Vector(c) + d * 0.1062, 0.012, RUBBER, 8)

def ball_return(n, py):
    u = Gear()
    x0, x1, y = wx(983), wx(1007), wy(py)
    shell = tone("return_shell", 36, 52, 108)
    face = x1 - 0.31                                                              # the side the bowlers see
    outline = [(face, 0.0), (x1, 0.0), (x1, 0.18), (x1 - 0.04, 0.3), (x1 - 0.12, 0.39), (x1 - 0.21, 0.41), (face + 0.03, 0.37), (face, 0.3)]
    ends = [[u.bm.verts.new((x, y + side * 0.18, z)) for x, z in outline] for side in (-1, 1)]
    k_n = len(outline)
    made = [u.bm.faces.new(ends[0]), u.bm.faces.new(list(reversed(ends[1])))]
    made += [u.bm.faces.new((ends[0][k], ends[1][k], ends[1][(k + 1) % k_n], ends[0][(k + 1) % k_n])) for k in range(k_n)]
    for f in made: f.material_index = u.slot(shell)
    bmesh.ops.recalc_face_normals(u.bm, faces=made)
    edges = list({e for f in made for e in f.edges})
    for f in bmesh.ops.bevel(u.bm, geom=edges, offset=0.028, segments=2, affect="EDGES", profile=0.5)["faces"]:
        f.material_index = u.slot(shell); f.smooth = True
    u.rod((face - 0.004, y, 0.22), (face + 0.02, y, 0.22), 0.118, CAPPING, 20)        # chrome ring round the mouth
    u.rod((face - 0.007, y, 0.22), (face + 0.02, y, 0.22), 0.1, RUBBER, 20)
    u.box((face - 0.006, y - 0.13, 0.06), (face, y + 0.13, 0.09), BRASS)
    for side in (-1, 1):                                                          # rack rails and their legs
        u.rod((x0, y + side * 0.07, 0.2), (face, y + side * 0.07, 0.2), 0.016, CAPPING)
        u.rod((x0 + 0.02, y + side * 0.07, 0.0), (x0 + 0.02, y + side * 0.07, 0.2), 0.016, CAPPING)
    u.rod((x0, y - 0.09, 0.215), (x0, y + 0.09, 0.215), 0.026, RUBBER)
    r = random.Random(40 + n)
    room = int((face - x0 - 0.03) / 0.212)
    for k in range(min(room, r.choice((1, 2, 2)))):
        bowl_ball(u, (x0 + 0.13 + k * 0.212, y, 0.29), r.choice(BALLS), r)
    return u.finish(f"ballreturn{n}")

# ---------------- the pit: dividers, hanging cushion, painted masking ----------------
def divider(n, py):
    """The kickback board between two pin decks."""
    u = Gear()
    y, half = wy(py), 0.034
    u.box((wx(1249), y - half, 0.0), (wx(1287), y + half, 0.34), tone("kickback", 74, 36, 28))
    u.box((wx(1249), y - half - 0.004, 0.34), (wx(1287), y + half + 0.004, 0.37), CAPPING)
    for side in (-1, 1):                                                          # scuffed rubber strip pins bounce off
        a, b = sorted((y + side * half, y + side * (half + 0.008)))
        u.box((wx(1251), a, 0.17), (wx(1270), b, 0.25), RUBBER)
    return u.finish(f"kickback{n}")

def curtain(i):
    """Slats of heavy cloth that stop the ball, and the dark pit floor under them."""
    u = Gear()
    mid = lane_mid(i); r = random.Random(70 + i)
    u.box((wx(1271), mid - 0.56, 0.0), (wx(1276), mid + 0.56, 0.015), RUBBER)
    for k in range(9):
        y = mid - 0.54 + k * 0.12
        d = r.uniform(-0.012, 0.012)
        u.box((wx(1275.5) + d, y, 0.04), (wx(1275.5) + d + 0.025, y + 0.113, 0.64), CUSHION)
    u.rod((wx(1276), mid - 0.56, 0.66), (wx(1276), mid + 0.56, 0.66), 0.022, DARKSTEEL)
    return u.finish(f"curtain{i}")

def masking():
    x, y_n, y_s = wx(1270.4), wy(134), wy(134 + 8 * SLOT)
    quad("masking_face", [(x, y_n, 0.62), (x, y_s, 0.62), (x, y_s, 1.07), (x, y_n, 1.07)], [(0, 0), (1, 0), (1, 1), (0, 1)], MASK_PIC)
    u = Gear()
    u.box((x + 0.004, y_s, 0.62), (x + 0.05, y_n, 1.07), tone("mask_back", 48, 34, 30))
    u.box((x - 0.02, y_s, 1.07), (x + 0.07, y_n, 1.11), COUNTER_WOOD)
    u.box((x - 0.015, y_s, 0.59), (x + 0.05, y_n, 0.62), BRASS)
    for i in range(1, 8): u.box((x + 0.05, wy(134 + i * SLOT) - 0.02, 0.62), (x + 0.075, wy(134 + i * SLOT) + 0.02, 1.07), DARKSTEEL)
    u.finish("masking_board")

# ---------------- the pinsetting machine, built once around (0, 0): x back from the masking, y across ----------------
def machine_mesh():
    u = Gear()
    front, back, wide = wx(1276.8) - wx(1272), wx(1287) - wx(1272), 0.52             # metres, from sketch px 1272
    for x in (front + 0.02, back - 0.02):                                         # frame
        for y in (-wide, wide):
            u.box((x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, 0.99), DARKSTEEL)
        u.box((x - 0.02, -wide, 0.93), (x + 0.02, wide, 0.975), STEEL)
        u.box((x - 0.018, -wide, 0.06), (x + 0.018, wide, 0.095), DARKSTEEL)
    for y in (-wide, wide):
        u.box((front, y - 0.02, 0.93), (back, y + 0.02, 0.975), STEEL)
        u.rod((front + 0.02, y, 0.1), (back - 0.02, y, 0.9), 0.012, STEEL, 6)       # brace
    # the pin elevator: a wheel facing the back, with pockets carrying pins round
    hub = Vector((back - 0.09, -0.19, 0.5)); R = 0.27
    rim = [hub + Vector((0, R * math.cos(math.tau * k / 20), R * math.sin(math.tau * k / 20))) for k in range(21)]
    u.run(rim, 0.022, SAFETY)
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        end = hub + Vector((0, R * math.cos(a), R * math.sin(a)))
        u.rod(hub, end, 0.012, STEEL, 6)
        u.box((end.x - 0.045, end.y - 0.045, end.z - 0.02), (end.x + 0.045, end.y + 0.045, end.z + 0.005), DARKSTEEL)
        if k in (0, 2, 3):                                                        # pins riding up
            u.turned((end.x, end.y, end.z + 0.005), [(0.016, 0.0), (0.03, 0.035), (0.012, 0.1), (0.017, 0.135), (0.004, 0.165)], PINWHITE, 8)
    u.rod(hub - Vector((0.07, 0, 0)), hub + Vector((0.045, 0, 0)), 0.05, CAPPING, 12)
    # motor with cooling fins, a belt to a big pulley and on to the wheel
    for k in range(6):
        u.rod((back - 0.15, 0.2 + k * 0.032, 0.22), (back - 0.15, 0.218 + k * 0.032, 0.22), 0.105, DARKSTEEL, 14)
    u.rod((back - 0.15, 0.18, 0.22), (back - 0.15, 0.41, 0.22), 0.088, STEEL, 14)
    u.box((back - 0.25, 0.17, 0.06), (back - 0.05, 0.42, 0.12), STEEL)
    big, small = Vector((back - 0.04, 0.29, 0.66)), Vector((back - 0.04, 0.29, 0.22))
    for c, r in ((big, 0.13), (small, 0.05)):
        u.rod(c - Vector((0.018, 0, 0)), c + Vector((0.018, 0, 0)), r, CAPPING, 16)
        u.rod(c - Vector((0.03, 0, 0)), c + Vector((0.03, 0, 0)), r * 0.28, DARKSTEEL, 10)
    for side in (-1, 1):
        u.rod(small + Vector((0, side * 0.052, 0)), big + Vector((0, side * 0.132, 0)), 0.012, RUBBER, 6)
        u.rod(big + Vector((0, 0, side * 0.132)), hub + Vector((0.05, 0, side * 0.052)), 0.01, RUBBER, 6)
    # the setting table overhead: a plate with ten pin tubes under it, on two lifting rods
    tx = front + 0.15
    u.box((front + 0.045, -0.4, 0.8), (back - 0.2, 0.4, 0.825), tone("table", 46, 96, 118))
    for row in range(4):
        for k in range(row + 1):
            x, y = front + 0.075 + row * 0.05, (k - row / 2) * 0.19
            u.turned((x, y, 0.72), [(0.024, 0.0), (0.03, 0.08)], STEEL, 8)
    for y in (-0.34, 0.34):
        u.rod((tx, y, 0.825), (tx, y, 0.95), 0.018, CAPPING)
        u.rod((tx - 0.07, y, 0.93), (tx + 0.07, y, 0.93), 0.03, DARKSTEEL, 10)
    u.rod((front + 0.01, -0.49, 0.74), (front + 0.01, 0.49, 0.74), 0.022, SAFETY)     # the sweep, parked
    # the ball's way home: two rails across the bottom with one ball on them
    for x in (front + 0.07, front + 0.19):
        u.rod((x, -wide, 0.13), (x, wide, 0.1), 0.012, CAPPING, 6)
    u.ball((front + 0.13, 0.3, 0.21), 0.1, 0.1, 0.1, BALLS[1], 2)
    # grey control box with lamps, and wires looping to the motor
    u.box((back - 0.06, 0.4, 0.74), (back, 0.5, 0.91), STEEL)
    for k, m in enumerate((PINRED, SAFETY, tone("lamp_green", 60, 200, 100))):
        u.ball((back, 0.43 + k * 0.022, 0.87), 0.007, 0.008, 0.008, m, 1)
    for k, m in enumerate((RUBBER, COPPER, PINRED)):
        y = 0.43 + k * 0.025
        u.run([(back - 0.02, y, 0.74), (back - 0.015 - k * 0.008, y + 0.01, 0.55), (back - 0.08, y - 0.02, 0.38 - k * 0.02),
               (back - 0.15, 0.36 - k * 0.03, 0.31)], 0.007, m, 5)
    u.bm.normal_update()
    me = bpy.data.meshes.new("pinsetter"); u.bm.to_mesh(me); u.bm.free()
    for m in u.mats: me.materials.append(m)
    return me

def machines():
    shape = machine_mesh()
    for i in range(8):
        o = bpy.data.objects.new(f"al_pinsetter{i}", shape); sc.collection.objects.link(o)
        o.location = (wx(1272), lane_mid(i), 0.0)

def bowling():
    y_n, y_s = wy(134), wy(134 + 8 * SLOT)
    for i in range(8):
        lane_bed(i)
        for side in (-1, 1): gutter(i, side)
        curtain(i)
    # the wooden approach, flat on the floor like the other coverings
    x0, x1 = wx(980), wx(LANE_X0)
    quad("floorcov_approach", [(x0, y_s, 0.004), (x1, y_s, 0.004), (x1, y_n, 0.004), (x0, y_n, 0.004)],
         [(0, 0), (1, 0), (1, 1), (0, 1)], APPROACH_PIC)
    for n, k in enumerate((1, 3, 5, 7)): ball_return(n, 134 + k * SLOT)
    for k in range(9): divider(k, min(134 + 8 * SLOT - 1, max(135, 134 + k * SLOT)))
    pins()
    masking()
    machines()

bowling()
