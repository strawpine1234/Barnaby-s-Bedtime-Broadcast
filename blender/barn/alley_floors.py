"""Floor coverings for the alley, run from inside alley_blockout.py (uses its mat, link and P).
Each pattern is painted here into a seamless 512 px tile (blender/barn/tex/floor_*.png), nothing downloaded."""
import numpy as np

TEXDIR = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/"
N512 = 512
rng = np.random.default_rng(7)                                     # the same floors every run
yy, xx = np.mgrid[0:N512, 0:N512]

def noise(cells_x, cells_y):
    """Smooth seamless noise, -0.5..0.5."""
    g = rng.random((cells_y, cells_x)) - 0.5
    fx, fy = xx * cells_x / N512, yy * cells_y / N512
    x0, y0 = fx.astype(int), fy.astype(int); tx, ty = fx - x0, fy - y0
    x1, y1 = (x0 + 1) % cells_x, (y0 + 1) % cells_y
    return (g[y0, x0] * (1 - tx) + g[y0, x1] * tx) * (1 - ty) + (g[y1, x0] * (1 - tx) + g[y1, x1] * tx) * ty

def rgb(*c): return np.array(c, np.float32) / 255.0

def cosmic():
    """Neon swirl carpet, after the picture the user found: curling ribbons that fade from one bright colour into
    another, loose dots and fine specks on near-black. Everything wraps, so the tile has no seams."""
    r = np.random.default_rng(23)
    img = np.ones((N512, N512, 3), np.float32) * rgb(13, 10, 22)
    img *= (1 + noise(256, 256) * 0.5)[..., None]
    neon = [rgb(*c) for c in ((236, 44, 150), (36, 190, 226), (62, 206, 96), (250, 128, 36),
                              (150, 72, 214), (228, 46, 58), (52, 96, 226), (240, 206, 52))]

    def dab(cx, cy, rad, colour, alpha=1.0):
        """A soft-edged round spot, wrapping round the tile."""
        k = int(rad) + 2
        ix, iy = np.arange(int(cx) - k, int(cx) + k + 1), np.arange(int(cy) - k, int(cy) + k + 1)
        a = np.clip(rad + 0.5 - np.hypot(ix[None, :] - cx, iy[:, None] - cy), 0, 1)[..., None] * alpha
        w = np.ix_(iy % N512, ix % N512)
        img[w] = img[w] * (1 - a) + colour * a

    def blend(cols, t):
        """Colour part way along a stroke that runs through several."""
        x = t * (len(cols) - 1); i = min(int(x), len(cols) - 2)
        return cols[i] * (1 - (x - i)) + cols[i + 1] * (x - i)

    def sweep():
        """A long wavy streak, pointed at both ends, wandering across the swirls."""
        x, y = r.random(2) * N512; heading = r.uniform(0, 6.28); bend = r.uniform(0.012, 0.024); phase = r.uniform(0, 6.28)
        length = int(r.uniform(170, 300)); width = r.uniform(2.5, 4.5); cols = [neon[i] for i in r.permutation(8)[:3]]
        for i in range(length):
            t = i / (length - 1)
            dab(x, y, width * (0.2 + 0.8 * np.sin(np.pi * t)), blend(cols, t))
            a = heading + 0.9 * np.sin(i * bend * 2 + phase)
            x += np.cos(a); y += np.sin(a)

    def ribbon(cx, cy, big, turns, start, way, width, cols):
        """A spiral from the outside in: pointed at the tail, thickest part way along, a round curl at the end."""
        n = int(big * turns * 6)
        for i in range(n):
            t = i / (n - 1)
            rad = big * (1 - 0.78 * t); a = start + way * turns * 2 * np.pi * t
            thick = width * (0.15 + 0.85 * np.sin(np.pi * min(t * 0.8 + 0.04, 1)))
            if t > 0.97: thick = width * 0.9
            dab(cx + rad * np.cos(a), cy + rad * np.sin(a), thick, blend(cols, t))

    for k in range(11): sweep()
    cell = N512 / 4
    order = r.permutation(16)
    for k in range(16):                                              # one swirl to a cell, nudged, so none bunch up
        gy, gx = divmod(k, 4)
        cx = (gx + 0.5 * (gy % 2) + 0.5 + (r.random() - 0.5) * 0.45) * cell
        cy = (gy + 0.5 + (r.random() - 0.5) * 0.45) * cell
        first = order[k] % 8
        cols = [neon[first]] + [neon[(first + int(j)) % 8] for j in r.choice(7, 2, replace=False) + 1]
        ribbon(cx, cy, r.uniform(44, 76), r.uniform(0.9, 1.6), r.uniform(0, 6.28), 1 if r.random() < 0.5 else -1,
               r.uniform(5.0, 8.5), cols)
    for k in range(18):                                              # short loose streamers between them
        cx, cy = r.random(2) * N512
        cols = [neon[i] for i in r.integers(0, 8, 2)]
        ribbon(cx, cy, r.uniform(18, 34), r.uniform(0.35, 0.6), r.uniform(0, 6.28), 1 if r.random() < 0.5 else -1,
               r.uniform(1.8, 3.2), cols)
    for k in range(230):
        cx, cy = r.random(2) * N512
        dab(cx, cy, r.uniform(1.8, 4.8), neon[int(r.integers(0, 8))])
    for k in range(1100):
        cx, cy = r.random(2) * N512
        dab(cx, cy, r.uniform(0.4, 1.3), neon[int(r.integers(0, 8))], 0.75)
    return img * (1 + noise(256, 256) * 0.35)[..., None]             # the carpet's pile

def weave():
    """Basket-weave carpet: blocks of three threads, turning each block, with a pile speckle."""
    c = N512 // 8; bx, by = xx // c, yy // c; across = (bx + by) % 2 == 0
    u = np.where(across, yy % c, xx % c); v = np.where(across, xx % c, yy % c)
    thread = c / 3
    round_ = np.sin(np.pi * (u % thread) / thread) ** 0.5          # each thread bulges
    dip = 0.72 + 0.28 * np.sin(np.pi * (v + 0.5) / c) ** 0.4       # and tucks under at the block's ends
    img = np.where(across[..., None], rgb(128, 36, 40), rgb(34, 66, 78))
    stripe = ((u // thread).astype(int) == 1)
    img = np.where(stripe[..., None], rgb(186, 138, 58), img)
    shade = (0.45 + 0.55 * round_) * dip + noise(256, 256) * 0.3
    return img * shade[..., None]

def checker():
    """Two by two glazed tiles, black and white, with thin grout."""
    c = N512 // 2; white = (xx // c + yy // c) % 2 == 0
    img = np.where(white[..., None], rgb(226, 224, 214), rgb(28, 28, 30))
    img = img * (1 + noise(8, 8) * 0.07 + noise(128, 128) * 0.05)[..., None]
    img[(xx % c < 3) | (yy % c < 3)] = rgb(118, 114, 104)
    return img

def lino():
    """Four by four navy vinyl tiles in two shades, flecked (the fleck direction turning tile to tile),
    with a small cream diamond where every other pair of seams cross."""
    c = N512 // 4; tx, ty = xx // c, yy // c
    img = np.where(((tx + ty) % 2 == 0)[..., None], rgb(34, 50, 96), rgb(22, 33, 68))
    for tone, amount in ((rgb(122, 140, 184), 0.05), (rgb(12, 18, 40), 0.07)):
        flecks = np.where(((tx + ty) % 2 == 0), noise(64, 160), noise(160, 64))
        img = np.where((flecks > np.quantile(flecks, 1 - amount))[..., None], tone, img)
    img = img * (1 + noise(6, 6) * 0.08)[..., None]
    img[(xx % c < 2) | (yy % c < 2)] *= 0.6
    # distance to the nearest crossing of a coarser, two-tile grid, wrapping at the tile's edges
    dx, dy = np.abs((xx + c) % (2 * c) - c), np.abs((yy + c) % (2 * c) - c)
    img[dx + dy < 22] = rgb(206, 196, 164)
    return img

def floor_mat(name, pixels):
    """Saves the tile and returns a material that shows it, both to Workbench and to the glTF export."""
    path = TEXDIR + f"floor_{name}.png"
    old = bpy.data.images.get(f"al_floor_{name}")
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.new(f"al_floor_{name}", N512, N512, alpha=True)
    a = np.ones((N512, N512, 4), np.float32); a[..., :3] = np.clip(pixels, 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save()
    m = mat("floor_" + name, tuple(float(v) for v in a[..., :3].mean((0, 1))))
    m.use_nodes = True; nodes = m.node_tree.nodes
    tex = nodes.get("floor_tex") or nodes.new("ShaderNodeTexImage")
    tex.name = "floor_tex"; tex.image = im; nodes.active = tex
    m.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return m

exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_western.py").read())   # the western painters used below

# name: (painter, metres covered by one tile, rectangles in sketch pixels that do not overlap)
# the names stay (walls, ceilings and the checks key on them); the painters are the western set
FLOORS = {
    "cosmic":  (saloon_planks, 2.4, [(128, 64, 332, 550), (332, 412, 494, 550)]),               # entrance up to the arcade
    "weave":   (rug,     1.2, [(332, 64, 751, 159), (751, 64, 1340, 464), (666, 412, 751, 464), (875, 464, 1340, 550)]),
    "checker": (saltillo, 0.6, [(332, 276, 538, 412)]),                                    # the kitchen
    "lino":    (flagstone, 1.2, [(332, 159, 538, 276), (538, 159, 751, 258), (538, 258, 623, 412),
                               (623, 258, 751, 412), (494, 412, 666, 550), (666, 464, 875, 550)]),   # staff rooms
}
for name, (paint, size, rects) in FLOORS.items():
    m = floor_mat(name, paint())
    for k, (x1, y1, x2, y2) in enumerate(rects):
        pts = [P(x1, y2, 0.0), P(x2, y2, 0.0), P(x2, y1, 0.0), P(x1, y1, 0.0)]
        me = bpy.data.meshes.new(f"floorcov_{name}{k}"); me.from_pydata(pts, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for loop, p in zip(uv.data, pts): loop.uv = (p.x / size, p.y / size)  # world sized, so joins line up
        link(f"floorcov_{name}{k}", me, m)
