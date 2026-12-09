"""A drop ceiling over the alley, run from inside alley_blockout.py after the floors (uses FLOORS, floor_mat, noise,
rgb, np, xx, yy, N512, H, P, link). Each 512 px picture is two by two tiles of 0.6 m in a hanger grid, one design
per floor zone (blender/barn/tex/floor_ceil_*.png)."""
HALF = N512 // 2

def grid_over(img, colour, shadow=0.6):
    """The metal runners the tiles sit in, with a shadow line either side."""
    dx, dy = np.minimum(xx % HALF, HALF - xx % HALF), np.minimum(yy % HALF, HALF - yy % HALF)
    near = np.minimum(dx, dy)
    img[near < 9] *= shadow
    img[near < 6] = colour
    return img

def specks(img, cells, share, colour):
    n = noise(cells, cells)
    img[n > np.quantile(n, 1 - share)] = colour
    return img

def ceil_stars():
    """Entrance and arcade: black tiles scattered with small coloured stars, to go with the neon carpet."""
    r = np.random.default_rng(31)
    img = np.ones((N512, N512, 3), np.float32) * rgb(16, 14, 28)
    img *= (1 + noise(256, 256) * 0.35)[..., None]
    neon = [rgb(*c) for c in ((236, 70, 160), (60, 196, 230), (240, 206, 70), (160, 100, 230), (225, 230, 245))]
    for k in range(70):
        cx, cy = r.random(2) * N512; size = r.uniform(7, 13) if k < 12 else r.uniform(1.2, 3.0)
        x = (xx - cx + HALF) % N512 - HALF; y = (yy - cy + HALF) % N512 - HALF
        if k < 12:                                                    # a few four-pointed ones
            sd = np.minimum(np.abs(x) + np.abs(y) * 4.0, np.abs(x) * 4.0 + np.abs(y)) - size
        else:
            sd = np.hypot(x, y) - size
        a = np.clip(0.5 - sd, 0, 1)[..., None]
        img = img * (1 - a) + neon[int(r.integers(0, len(neon)))] * a
    return grid_over(img, rgb(40, 38, 52))

def ceil_navy():
    """Around the lanes: deep navy fissured tiles in a black grid."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(30, 38, 70)
    img *= (1 + noise(8, 8) * 0.1 + noise(200, 200) * 0.3)[..., None]
    img = specks(img, 150, 0.05, rgb(14, 18, 36))
    return grid_over(img, rgb(12, 12, 16), 0.7)

def ceil_kitchen():
    """The kitchen: smooth white wipe-clean tiles with rows of small holes."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(212, 212, 204)
    img *= (1 + noise(6, 6) * 0.05 + noise(256, 256) * 0.04)[..., None]
    step = HALF / 10
    hx, hy = (xx % step) - step / 2, (yy % step) - step / 2
    img[np.hypot(hx, hy) < 3.2] = rgb(112, 112, 108)
    return grid_over(img, rgb(232, 232, 228), 0.75)

def ceil_office():
    """Staff rooms: the ordinary speckled acoustic tile, grey-white with pits and short worm-like fissures."""
    img = np.ones((N512, N512, 3), np.float32) * rgb(178, 172, 158)
    img *= (1 + noise(10, 10) * 0.08 + noise(256, 256) * 0.2)[..., None]
    img = specks(img, 180, 0.045, rgb(104, 98, 88))
    for cells in ((48, 128), (128, 48)):
        n = noise(*cells); img[n > np.quantile(n, 0.975)] *= 0.72
    return grid_over(img, rgb(208, 204, 192), 0.7)

CEILINGS = {"cosmic": ("ceil_stars", ceil_stars), "weave": ("ceil_navy", ceil_navy),
            "checker": ("ceil_kitchen", ceil_kitchen), "lino": ("ceil_office", ceil_office)}
for zone, (name, paint) in CEILINGS.items():
    m = floor_mat(name, paint())
    for k, (x1, y1, x2, y2) in enumerate(FLOORS[zone][2]):
        pts = [P(x1, y1, H), P(x2, y1, H), P(x2, y2, H), P(x1, y2, H)]   # wound to face down
        me = bpy.data.meshes.new(f"ceilcov_{zone}{k}"); me.from_pydata(pts, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for loop, p in zip(uv.data, pts): loop.uv = (p.x / 1.2, p.y / 1.2)
        link(f"ceilcov_{zone}{k}", me, m)
