"""Six dark wallpapers to go with the neon carpet (blender/barn/tex/wall_dark_*.png), and a numbered sheet showing
each one above the panelling and carpet (blender/preview/wallpaper_dark.png). Run in the open Blender; it only
makes images and does not touch any scene."""
import bpy, numpy as np

ROOT = "C:/Users/antho/Desktop/FNAF Fangame/blender/"
# the painting helpers (circle, oval, capsule, diamond, put, at, save, DIGITS) are shared with the first designs
SOURCE = open(ROOT + "barn/alley_wallpaper.py").read()
exec(SOURCE[SOURCE.index("N = 512"):SOURCE.index("def pins():")])
exec(SOURCE[SOURCE.index("def save("):SOURCE.index("DESIGNS = [")])

def star(x, y, r, thin=0.28):
    """A four-pointed glint."""
    return np.minimum(diamond(x, y * thin, 0, 0, r * thin), diamond(x * thin, y, 0, 0, r * thin)) / thin

def midnight():
    """1: midnight stars. Gold glints and pale dots on deep navy."""
    img = blank(rgb(17, 22, 48))
    for cx, cy, r in ((96, 112, 30), (352, 368, 30), (368, 80, 17), (112, 352, 17), (232, 236, 11), (488, 232, 11), (232, 490, 11)):
        x, y = at(cx, cy); put(img, star(x, y, r), rgb(198, 158, 74))
    for cx, cy in rng.random((60, 2)) * N:
        x, y = at(cx, cy); put(img, circle(x, y, 0, 0, rng.uniform(1.2, 2.8)), rgb(124, 138, 180))
    return img

def neon_pins():
    """2: neon pins. Glowing outlines of pins and balls on near-black."""
    img = blank(rgb(16, 12, 28))
    def glow(sd, colour):
        line = np.abs(sd) - 2.2
        img[:] = img + colour * (np.exp(-np.maximum(line, 0) / 7.0) * 0.28)[..., None]
        put(img, line, colour * 0.9)
    for cx, cy in half_drop():
        x, y = at(cx, cy)
        body = np.minimum(np.minimum(oval(x, y, 0, 30, 34, 56), capsule(x, y, 0, -42, 0, -6, 14)), circle(x, y, 0, -52, 21))
        glow(body, rgb(214, 56, 150))
        for stripe in (-28, -16):
            put(img, np.maximum(body + 4, np.abs(y - stripe) - 2), rgb(214, 56, 150))
    for cx, cy in between():
        x, y = at(cx, cy)
        glow(circle(x, y, 0, 0, 46), rgb(40, 172, 200))
        for hx, hy in ((4, -18), (22, -8), (14, 8)): glow(circle(x, y, hx, hy, 5), rgb(40, 172, 200))
    return img

def night_stripe():
    """3: night stripe. The entrance stripe turned dark: wine, teal and old gold on navy."""
    img = blank(rgb(20, 24, 44))
    u = xx % 256
    for a, b, c in ((0, 56, (92, 30, 62)), (62, 90, (28, 84, 92)), (96, 104, (150, 112, 52)),
                    (168, 174, (150, 112, 52)), (184, 208, (36, 44, 76)), (216, 222, (28, 84, 92))):
        img[(u >= a) & (u < b)] = rgb(*c)
    return img

def starburst():
    """4: atomic starburst. 1950s bursts in muted teal and rose on charcoal."""
    img = blank(rgb(30, 30, 36))
    for centres, colour, size in ((half_drop(), rgb(58, 138, 142), 78), (between(), rgb(158, 66, 104), 52)):
        for cx, cy in centres:
            x, y = at(cx, cy)
            for k in range(12):
                a = k * np.pi / 6; reach = size if k % 2 == 0 else size * 0.62
                ex, ey = reach * np.cos(a), reach * np.sin(a)
                put(img, capsule(x, y, ex * 0.18, ey * 0.18, ex, ey, 1.8), colour)
                put(img, circle(x, y, ex, ey, 5 if k % 2 == 0 else 3.5), colour)
            put(img, circle(x, y, 0, 0, 6), rgb(176, 136, 66))
    return img

def plum_diamonds():
    """5: plum lattice. Quiet two-tone diamonds with a thin gold trellis."""
    u, v = (xx + yy) % 128, (xx - yy) % 128
    check = (((xx + yy) // 128 + (xx - yy) // 128) % 2 == 0)[..., None]
    img = np.where(check, rgb(54, 26, 58), rgb(40, 18, 46)).astype(np.float32)
    img[(u < 3) | (v < 3)] = rgb(132, 100, 58)
    for cx in range(0, N, 128):
        for cy in range(0, N, 128):
            x, y = at(cx, cy); put(img, diamond(x, y, 0, 0, 9), rgb(176, 136, 66))
    return img

def night_desert():
    """6: desert night. Saguaros, crescent moons and stars on indigo."""
    sky = rgb(28, 24, 58)
    img = blank(sky)
    for cx, cy in half_drop():
        x, y = at(cx, cy)
        arms = capsule(x, y, -10, -52, -10, 76, 15)
        for ax, ay, bx, by in ((-10, 18, -42, 18), (-42, 18, -42, -16), (-10, -4, 22, -4), (22, -4, 22, -34)):
            arms = np.minimum(arms, capsule(x, y, ax, ay, bx, by, 10))
        put(img, arms, rgb(36, 100, 96))
        put(img, np.maximum(arms, np.abs((x + 10) % 11 - 5.5) - 1), rgb(24, 70, 70))
        put(img, capsule(x, y, -66, 80, 52, 80, 3.5), rgb(112, 62, 100))
    for cx, cy in between():
        x, y = at(cx, cy)
        put(img, np.maximum(circle(x, y, 0, 0, 30), -circle(x, y, 14, -9, 27)), rgb(206, 176, 106))
        for sx, sy, r in ((52, -40, 13), (-58, 34, 10), (36, 56, 8)):
            put(img, star(x - sx, y - sy, r), rgb(150, 150, 188))
    return img

def load(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3]

def fill(tile, size, height, width=512):
    """Repeats a tile, shrunk to size x size, over an area."""
    idx = (np.arange(size) * tile.shape[0] / size).astype(int)
    small = tile[idx][:, idx]
    return small[np.arange(height) % size][:, np.arange(width) % size]

panel, carpet = load(ROOT + "barn/tex/floor_panel.png"), load(ROOT + "barn/tex/floor_cosmic.png")
DESIGNS = [("midnight", midnight), ("neonpins", neon_pins), ("nightstripe", night_stripe),
           ("starburst", starburst), ("plum", plum_diamonds), ("desert", night_desert)]
cells = []
for n, (name, paint) in enumerate(DESIGNS, 1):
    grain = (rng.random((N, N)).astype(np.float32) - 0.5) * 0.03
    tile = np.clip(paint() + grain[..., None], 0, 1)
    save("wall_dark_" + name, tile, ROOT + f"barn/tex/wall_dark_{name}.png")
    rail = np.ones((18, 512, 3), np.float32) * rgb(54, 30, 14)
    floor = fill(carpet, 384, 170); floor[:3] = 0
    cell = np.concatenate([fill(tile, 256, 520), rail, fill(panel, 300, 250), floor], 0).copy()
    cell[12:76, 12:60] = 0
    for i, bit in enumerate(DIGITS[n]):
        if bit == "1":
            r, c = divmod(i, 3); cell[19 + r * 10:29 + r * 10, 21 + c * 10:31 + c * 10] = 1
    cells.append(cell)
bar = np.ones((cells[0].shape[0], 12, 3), np.float32)
rows = [np.concatenate([cells[i], bar, cells[i + 1], bar, cells[i + 2]], 1) for i in (0, 3)]
save("wall_dark_sheet", np.concatenate([rows[0], np.ones((12, rows[0].shape[1], 3), np.float32), rows[1]], 0),
     ROOT + "preview/wallpaper_dark.png")
result = {"designs": [d[0] for d in DESIGNS]}
