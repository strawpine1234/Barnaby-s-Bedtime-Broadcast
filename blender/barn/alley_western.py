"""Western floors and wallpapers for the alley, painted into seamless 512 px tiles (nothing downloaded). Run from inside
alley_floors.py after its helpers (uses np, N512, xx, yy, rng, noise, rgb); alley_walls.py loads the wallpaper files.
Floors: saloon planks, a southwestern rug, saltillo tile, flagstone. Wallpapers: sheriff stars and horseshoes, leather
brands, bandana paisley, adobe plaster. The old painters (cosmic, weave, checker, lino) stay in alley_floors.py unused."""

def wrapped(cx, cy):
    """Offsets from (cx, cy) that wrap round the tile, so a shape near an edge continues on the far side."""
    return ((xx - cx + N512 / 2) % N512 - N512 / 2).astype(np.float32), ((yy - cy + N512 / 2) % N512 - N512 / 2).astype(np.float32)

def put(img, mask, colour, alpha=1.0):
    a = (mask.astype(np.float32) * alpha)[..., None]
    img[:] = img * (1 - a) + np.asarray(colour, np.float32) * a

def soft(sd, edge=1.2):
    """A signed distance (negative inside) turned into a gently antialiased 0..1 mask."""
    return np.clip(0.5 - sd / edge, 0, 1)

def capsule_sd(dx, dy, ax, ay, bx, by, r):
    px, py, vx, vy = dx - ax, dy - ay, bx - ax, by - ay
    t = np.clip((px * vx + py * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
    return np.hypot(px - vx * t, py - vy * t) - r

def star_sd(dx, dy, R, r):
    """Five pointed star, one point up (y runs down the tile)."""
    th = np.arctan2(dy, dx) + np.pi / 2
    t = np.mod(th, 2 * np.pi / 5); t = np.minimum(t, 2 * np.pi / 5 - t)
    Bx, By = r * np.cos(np.pi / 5), r * np.sin(np.pi / 5)
    Cx, Cy = Bx - R, By
    s = R * By / (np.cos(t) * Cy - np.sin(t) * Cx)
    return np.hypot(dx, dy) - s

# ---------------- floors ----------------
def saloon_planks():
    """Sixteen boards, worn dark oak, butt joints staggered, nail heads at the ends and a pale path worn down the middle."""
    w = N512 // 16; board = xx // w
    img = np.zeros((N512, N512, 3), np.float32)
    g = np.random.default_rng(31)
    for i in range(16): img[board == i] = rgb(104, 68, 40) * (0.8 + g.random() * 0.4)
    joint = [int(g.integers(0, N512)) for _ in range(16)]
    run = (yy - np.array(joint)[board]) % 256                      # each board is two lengths long
    img = img * (1 + noise(160, 6) * 0.28 + noise(64, 24) * 0.12)[..., None]
    img *= (0.86 + 0.14 * np.sin((xx % w) / w * np.pi))[..., None]     # boards crown slightly
    img[xx % w < 3] *= 0.35
    img[run < 3] *= 0.35
    img[(xx % w >= 3) & (xx % w < 5)] *= 1.15
    for i in range(16):                                            # two nails at each end of each length
        for n in range(2):
            for yj in (joint[i] + 10, joint[i] + 246):
                cx = i * w + (9 if n == 0 else w - 9)
                d = np.hypot(*wrapped(cx, yj % N512))
                put(img, soft(d - 2.2), rgb(30, 22, 16))
    wear = noise(3, 5) + noise(8, 12) * 0.5
    img *= (1 + np.clip(wear, -0.5, 0.5) * 0.35)[..., None]
    return img

def rug():
    """Southwestern diamonds: nested diamonds in cream, turquoise, black and rust, banded with zigzags, on terracotta."""
    dx, dy = wrapped(256, 256)
    d1 = np.abs(dx) + np.abs(dy)
    cx, cy = wrapped(0, 0)
    d2 = np.minimum(np.abs(cx) + np.abs(cy), 1e6)
    d = np.where(d1 < 256, d1, d2)
    img = np.ones((N512, N512, 3), np.float32) * rgb(150, 66, 42)
    bands = [(24, (236, 220, 180)), (50, (38, 150, 150)), (62, (28, 24, 24)), (96, (122, 44, 30)), (104, (236, 220, 180)),
             (112, (28, 24, 24)), (150, None), (160, (28, 24, 24)), (200, (160, 70, 44)), (212, (28, 24, 24)),
             (224, (236, 220, 180)), (240, (122, 44, 30))]
    lo = 0
    for hi, c in bands:
        m = (d >= lo) & (d < hi)
        if c is None:                                              # the zigzag band: two colours chasing round
            alt = (((np.arctan2(dy, dx) + np.pi) * 16 / np.pi).astype(int) % 2 == 0)
            put(img, m & alt, rgb(38, 150, 150)); put(img, m & ~alt, rgb(236, 220, 180))
        else:
            put(img, m, rgb(*c))
        lo = hi
    thread = 1 + 0.12 * np.sin(xx * np.pi) * 0.5 + 0.12 * np.sin(yy * np.pi) * 0.5
    img = img * thread[..., None] * (1 + noise(256, 256) * 0.3)[..., None] * 0.82
    return img

def saltillo():
    """Terracotta squares, each its own mottled shade, with pale grout and the odd chip."""
    c = N512 // 2; g = np.random.default_rng(5)
    tx, ty = xx // c, yy // c
    shade = g.uniform(0.82, 1.12, (2, 2))[ty, tx]
    img = np.ones((N512, N512, 3), np.float32) * rgb(176, 94, 54) * shade[..., None]
    img *= (1 + noise(8, 8) * 0.22 + noise(64, 64) * 0.12 + noise(160, 160) * 0.08)[..., None]
    for _ in range(40):
        cx, cy = g.random(2) * N512
        put(img, soft(np.hypot(*wrapped(cx, cy)) - g.uniform(1.5, 4)), rgb(120, 60, 34), 0.5)
    edge = (xx % c < 4) | (yy % c < 4)
    img[edge] = rgb(104, 92, 76) * (1 + noise(128, 128)[edge] * 0.2)[..., None]
    img[((xx % c >= 4) & (xx % c < 7)) | ((yy % c >= 4) & (yy % c < 7))] *= 0.88
    return img

def flagstone():
    """Irregular flagstones in dusty tan and grey-brown, set in dark mortar. Voronoi cells that wrap round the tile."""
    g = np.random.default_rng(12)
    pts = g.random((13, 2)) * N512
    best = np.full((N512, N512), 1e9, np.float32); second = best.copy(); idx = np.zeros((N512, N512), int)
    for ox in (-N512, 0, N512):
        for oy in (-N512, 0, N512):
            for k, (px, py) in enumerate(pts):
                d = np.hypot(xx - (px + ox), yy - (py + oy)).astype(np.float32)
                closer = d < best
                second = np.where(closer, best, np.minimum(second, d)); idx = np.where(closer, k, idx); best = np.where(closer, d, best)
    base = np.array([(150, 130, 100), (130, 118, 100), (164, 140, 104), (118, 104, 92), (146, 122, 90)], np.float32) / 255
    cols = base[g.integers(0, 5, 13)] * g.uniform(0.85, 1.1, (13, 1))
    img = cols[idx] * (1 + noise(24, 24) * 0.25 + noise(128, 128) * 0.12)[..., None]
    gap = second - best
    img[gap < 5] = rgb(44, 38, 32)
    img[(gap >= 5) & (gap < 9)] *= 0.8
    return img

# ---------------- wallpapers ----------------
def paper_sheriff():
    """Oxblood paper with gold sheriff's stars and silver horseshoes, and a faint diagonal trellis."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(72, 28, 26)
    lat = ((xx + yy) % 128 < 3) | ((xx - yy) % 128 < 3)
    put(img, lat, rgb(88, 36, 30))
    for cx, cy in ((128, 128), (384, 384)):
        dx, dy = wrapped(cx, cy)
        put(img, soft(star_sd(dx, dy, 50, 22)), rgb(208, 160, 64))
        put(img, soft(star_sd(dx, dy, 34, 15)), rgb(168, 118, 44))
        for k in range(5):                                         # the ball tips
            a = k * 2 * np.pi / 5 - np.pi / 2
            put(img, soft(np.hypot(dx - 52 * np.cos(a), dy - 52 * np.sin(a)) - 4.5), rgb(226, 190, 96))
    for cx, cy in ((384, 128), (128, 384)):
        dx, dy = wrapped(cx, cy)
        r = np.hypot(dx, dy)
        ring = np.abs(r - 30) - 6.5
        gap = (dy < 0) & (np.abs(dx) < np.abs(dy) * 0.85)
        put(img, soft(np.where(gap, 1.0, ring)), rgb(184, 180, 170))
        for a in (0.65, 1.1, 1.55, 2.0, 2.45):
            for s in (-1, 1):
                nx, ny = 30 * np.sin(a * s), 30 * np.cos(a * s)
                if ny > 5: put(img, soft(np.hypot(dx - nx, dy - ny) - 1.8), rgb(58, 30, 28))
    for cx, cy in ((256, 256), (0, 0), (256, 0), (0, 256)):
        dx, dy = wrapped(cx, cy)
        put(img, soft(np.hypot(dx, dy) - 3.5), rgb(168, 126, 56))
    return img * (1 + noise(128, 128) * 0.06)[..., None]

def paper_brands():
    """Patchwork leather in four browns, saddle-stitched at the seams, each patch branded with a different mark."""
    g = np.random.default_rng(8)
    px, py = xx // 256, yy // 256
    tones = np.array([(100, 62, 36), (86, 52, 30), (110, 68, 38), (92, 56, 32)], np.float32) / 255
    img = tones[(py * 2 + px)] * (1 + noise(96, 96) * 0.18 + noise(220, 220) * 0.08)[..., None]
    mx, my = xx % 256, yy % 256
    seam = (mx < 3) | (my < 3)
    img[seam] *= 0.4
    for off in (9, -9):
        near_x = np.abs(((mx - 0) + off + 256) % 256 - 0) < 1.3
        near_y = np.abs(((my - 0) + off + 256) % 256 - 0) < 1.3
        put(img, near_x & (((yy // 7) % 2) == 0), rgb(214, 188, 138))
        put(img, near_y & (((xx // 7) % 2) == 0), rgb(214, 188, 138))
    ink = rgb(48, 26, 14)
    def mark(cx, cy, kind):
        dx, dy = wrapped(cx, cy)
        r = np.hypot(dx, dy)
        if kind == 0:                                              # circle bar
            sd = np.minimum(np.abs(r - 44) - 5, capsule_sd(dx, dy, -44, 0, 44, 0, 5))
        elif kind == 1:                                            # diamond in a ring
            sd = np.minimum(np.abs(np.abs(dx) + np.abs(dy) - 44) - 5, np.abs(r - 58) - 4)
        elif kind == 2:                                            # rocker
            arc = np.where(dy > -4, np.abs(r - 44) - 5, 1e3)
            sd = np.minimum(arc, capsule_sd(dx, dy, -40, -22, 40, -22, 5))
        else:                                                      # four arrows
            sd = np.minimum(capsule_sd(dx, dy, -46, 0, 46, 0, 4.5), capsule_sd(dx, dy, 0, -46, 0, 46, 4.5))
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ex, ey = 46 * sx, 46 * sy
                for t in (-1, 1):
                    sd = np.minimum(sd, capsule_sd(dx, dy, ex, ey, ex - 14 * sx + 14 * t * sy, ey - 14 * sy + 14 * t * sx, 4))
        put(img, soft(sd), ink, 0.85)
        put(img, soft(sd + 2.2) * (1 - soft(sd - 0.5)), rgb(140, 92, 56), 0.5)    # a lit lip on the pressed edge
    for k, (cx, cy) in enumerate(((128, 128), (384, 128), (128, 384), (384, 384))): mark(cx, cy, k)
    return img

def paper_bandana():
    """Red bandana: cream paisleys in rows, small dots between, and a woven cloth grain."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(150, 36, 38)
    cream = rgb(232, 216, 184)
    for j in range(4):
        for i in range(4):
            cx, cy = 64 + i * 128, 64 + j * 128
            dx, dy = wrapped(cx, cy)
            if (i + j) % 2: dx = -dx
            head = np.hypot(dx, dy - 10) - 24
            tail = np.full_like(dx, 1e3)
            for k in range(11):
                t = k / 10
                tail = np.minimum(tail, np.hypot(dx - (4 + 22 * t ** 1.5), dy - (-4 - 40 * t)) - (14 * (1 - t) + 2))
            body = np.minimum(head, tail)
            put(img, soft(body), cream)
            put(img, soft(np.hypot(dx, dy - 10) - 14), rgb(150, 36, 38))
            put(img, soft(np.hypot(dx, dy - 10) - 6), cream)
            for a in np.linspace(0.3, 2.8, 6):
                put(img, soft(np.hypot(dx - 33 * np.cos(a), dy - 10 - 33 * np.sin(a)) - 2.2), rgb(150, 36, 38))
    for cx, cy in ((0, 0), (128, 0), (0, 128), (128, 128), (256, 0), (0, 256), (256, 256), (384, 384), (384, 0), (0, 384),
                   (256, 128), (128, 256), (384, 128), (128, 384), (256, 384), (384, 256)):
        dx, dy = wrapped(cx, cy)
        put(img, soft(np.hypot(dx, dy) - 3.5), cream)
    thread = 0.93 + 0.07 * ((xx % 4 < 2) ^ (yy % 4 < 2))
    return img * thread[..., None] * (1 + noise(192, 192) * 0.08)[..., None] * 0.9

def paper_adobe():
    """Dusty adobe plaster: sand-coloured, trowelled, with a few darker stains."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(150, 112, 78)
    img *= (1 + noise(10, 10) * 0.16 + noise(48, 48) * 0.08 + noise(200, 200) * 0.05)[..., None]
    g = np.random.default_rng(3)
    for _ in range(6):
        cx, cy = g.random(2) * N512
        put(img, soft(np.hypot(*wrapped(cx, cy)) / g.uniform(30, 70) * 10 - 10, 6), rgb(110, 78, 52), 0.25)
    return img

def save_png(name, pixels):
    """Writes a painted tile beside the floors and returns its path."""
    path = TEXDIR + name + ".png"
    old = bpy.data.images.get("al_save_" + name)
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.new("al_save_" + name, N512, N512, alpha=True)
    a = np.ones((N512, N512, 4), np.float32); a[..., :3] = np.clip(pixels[::-1], 0, 1)     # Blender's first row is the bottom, so flip: shapes drawn upright stay upright on the wall
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
    return path

WALL_WEST = {"sheriff": paper_sheriff, "brands": paper_brands, "bandana": paper_bandana, "adobe": paper_adobe}
WEST_PAPER_FILES = {name: save_png("wall_west_" + name, paint()) for name, paint in WALL_WEST.items()}
