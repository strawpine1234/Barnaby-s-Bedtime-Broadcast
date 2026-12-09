"""Six wallpaper designs for the Tape 1 alley, painted here as seamless 512 px tiles (blender/barn/tex/wall_*.png)
with a numbered sheet to choose from (blender/preview/wallpaper_designs.png). Run in the open Blender; it only
makes images and does not touch any scene. Rows are painted top first and flipped when saved."""
import bpy, numpy as np

ROOT = "C:/Users/antho/Desktop/FNAF Fangame/blender/"
N = 512
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)

def rgb(*c): return np.array(c, np.float32) / 255.0
def blank(c): return np.ones((N, N, 3), np.float32) * c
def put(img, sd, colour):
    """Paints where the signed distance is negative, with a soft one-pixel edge."""
    a = np.clip(0.5 - sd, 0, 1)[..., None]; img[:] = img * (1 - a) + colour * a

def at(cx, cy):
    """Pixel offsets from a point, wrapping round the tile so motifs join across its edges."""
    return (xx - cx + N / 2) % N - N / 2, (yy - cy + N / 2) % N - N / 2

def circle(x, y, cx, cy, r): return np.hypot(x - cx, y - cy) - r
def oval(x, y, cx, cy, rx, ry): return (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)
def capsule(x, y, ax, ay, bx, by, r):
    px, py, dx, dy = x - ax, y - ay, bx - ax, by - ay
    t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - t * dx, py - t * dy) - r
def diamond(x, y, cx, cy, r): return (np.abs(x - cx) + np.abs(y - cy) - r) * 0.707

def half_drop(): return [(128, 128), (384, 384)]
def between(): return [(384, 128), (128, 384)]

def pins():
    """1: retro bowling. Pins and balls on cream, with small gold sparks."""
    img = blank(rgb(232, 220, 190))
    for cx, cy in half_drop():
        x, y = at(cx, cy)
        body = np.minimum(np.minimum(oval(x, y, 0, 30, 34, 56), capsule(x, y, 0, -42, 0, -6, 14)), circle(x, y, 0, -52, 21))
        put(img, body - 5, rgb(40, 52, 92)); put(img, body, rgb(250, 246, 234))
        for stripe in (-28, -14):
            put(img, np.maximum(body, np.abs(y - stripe) - 4), rgb(174, 40, 40))
    for cx, cy in between():
        x, y = at(cx, cy)
        put(img, circle(x, y, 0, 0, 50), rgb(36, 50, 96)); put(img, circle(x, y, -16, -18, 13), rgb(92, 112, 164))
        for hx, hy in ((6, -20), (26, -10), (18, 8)): put(img, circle(x, y, hx, hy, 7), rgb(232, 220, 190))
        for k in (-1, 1): put(img, capsule(x, y, k * 66, -8, k * 88, -14, 3), rgb(174, 40, 40))
    for cx, cy in ((0, 0), (256, 0), (0, 256), (256, 256)):
        x, y = at(cx, cy)
        put(img, np.minimum(diamond(x, y * 0.35, 0, 0, 7), diamond(x * 0.35, y, 0, 0, 7)), rgb(188, 140, 52))
    return img

def horseshoes():
    """2: lucky horseshoes. Cream shoes, open end up, on navy with gold diamonds."""
    img = blank(rgb(28, 40, 76))
    img[(xx % 64) < 3] *= 1.18
    for cx, cy in half_drop() + between():
        x, y = at(cx, cy)
        r = np.hypot(x, y * 0.92)
        ring = np.maximum(np.abs(r - 44) - 13, np.minimum(-y - 20, 24 - np.abs(x)))
        put(img, ring, rgb(224, 208, 170))
        for a in (20, 65, 115, 160, -5, 185):
            put(img, circle(x, y, 44 * np.cos(np.radians(a)), 48 * np.sin(np.radians(a)), 3.5), rgb(28, 40, 76))
    for cx, cy in ((0, 0), (256, 0), (0, 256), (256, 256), (128, 256), (384, 256), (128, 0), (384, 0)):
        x, y = at(cx, cy)
        put(img, diamond(x, y, 0, 0, 12 if cx % 256 == 0 else 7), rgb(196, 148, 56))
    return img

def bandana():
    """3: red bandana. Dotted medallions and teardrops in white on barn red."""
    img = blank(rgb(146, 30, 34)); white, dark = rgb(236, 226, 206), rgb(40, 16, 20)
    for cx, cy in half_drop():
        x, y = at(cx, cy)
        put(img, diamond(x, y, 0, 0, 62), white); put(img, diamond(x, y, 0, 0, 50), rgb(146, 30, 34))
        put(img, circle(x, y, 0, 0, 22), dark); put(img, circle(x, y, 0, 0, 10), white)
        for k in range(16):
            a = k * np.pi / 8
            put(img, circle(x, y, 84 * np.cos(a), 84 * np.sin(a), 7 if k % 2 == 0 else 4), white)
    for cx, cy, turn in ((384, 128, 1), (128, 384, -1)):
        x, y = at(cx, cy)
        for scale, colour in ((1.0, white), (0.68, dark), (0.32, white)):
            sd = np.full((N, N), 1e9, np.float32)
            for i in range(14):                                     # a curled drop: shrinking circles on an arc
                t = i / 13; a = t * 2.4
                px = turn * (38 * np.sin(a) * t); py = 30 - 92 * t
                sd = np.minimum(sd, circle(x, y, px, py, max((1 - t) * 40 * scale, 2.5 * scale)))
            put(img, sd, colour)
    for gx in range(0, N, 64):
        for gy in range(0, N, 64):
            if (gx % 256, gy % 256) not in ((128, 128),):
                x, y = at(gx, gy); put(img, circle(x, y, 0, 0, 3), white)
    return img

def gingham():
    """4: picnic gingham. Red and cream checks, like a tablecloth."""
    img = blank(rgb(236, 228, 208))
    red = rgb(158, 38, 40)
    for band in (xx % 128 < 64, yy % 128 < 64):
        img[band] = img[band] * 0.46 + red * 0.54
    thread = ((xx + yy) % 8 < 3)[..., None]
    img = np.where(thread, img * 0.93, img)
    for line in (np.abs(xx % 128 - 96) < 2, np.abs(yy % 128 - 96) < 2):
        img[line] = img[line] * 0.4 + rgb(40, 52, 92) * 0.6
    return img

def stripes():
    """5: sunset stripe. A 1960s bowling-alley stripe in cream, rust, mustard and navy."""
    img = blank(rgb(228, 212, 176))
    u = xx % 256
    for a, b, c in ((0, 56, (172, 76, 40)), (62, 90, (206, 150, 48)), (96, 106, (172, 76, 40)),
                    (168, 176, (36, 50, 96)), (184, 208, (36, 50, 96)), (216, 224, (36, 50, 96))):
        img[(u >= a) & (u < b)] = rgb(*c)
    return img

def desert():
    """6: desert evening. Saguaros, setting suns and mesas on sand."""
    img = blank(rgb(220, 180, 128))
    for cx, cy in half_drop():
        x, y = at(cx, cy)
        put(img, np.maximum(circle(x, y, 34, -18, 44), y - 16), rgb(190, 74, 42))
        mesa = np.maximum(np.maximum(y - 74, 28 - y), np.abs(x) - 70 - (y - 28) * 0.7)
        put(img, mesa, rgb(142, 82, 56))
        arms = capsule(x, y, -20, -52, -20, 70, 15)
        for ax, ay, bx, by in ((-20, 12, -52, 12), (-52, 12, -52, -22), (-20, -8, 12, -8), (12, -8, 12, -38)):
            arms = np.minimum(arms, capsule(x, y, ax, ay, bx, by, 10))
        put(img, arms - 4, rgb(220, 180, 128)); put(img, arms, rgb(48, 92, 74))
        put(img, np.maximum(arms, np.abs((x + 20) % 11 - 5.5) - 1), rgb(32, 66, 54))
        put(img, capsule(x, y, -84, 76, 84, 76, 4), rgb(92, 52, 40))
    for cx, cy in between():
        x, y = at(cx, cy)
        for k in (-1, 1):
            put(img, capsule(x, y, 0, 0, k * 26, -12, 3.5), rgb(92, 52, 40))        # a far-off bird
    return img

def save(name, img, path):
    h, w = img.shape[:2]
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.new(name, w, h, alpha=True)
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(img[::-1], 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)

DIGITS = {1: "010110010010111", 2: "111001111100111", 3: "111001111001111",
          4: "101101111001001", 5: "111100111001111", 6: "111100111101111"}
DESIGNS = [("pins", pins), ("horseshoes", horseshoes), ("bandana", bandana),
           ("gingham", gingham), ("stripes", stripes), ("desert", desert)]
panels = []
for n, (name, paint) in enumerate(DESIGNS, 1):
    paper = (rng.random((N, N)).astype(np.float32) - 0.5) * 0.05
    tile = np.clip(paint() + paper[..., None], 0, 1)
    save("wall_" + name, tile, ROOT + f"barn/tex/wall_{name}.png")
    small = (tile[0::2, 0::2] + tile[1::2, 0::2] + tile[0::2, 1::2] + tile[1::2, 1::2]) / 4
    panel = np.tile(small, (2, 2, 1))
    panel[12:76, 12:60] = 0
    for i, bit in enumerate(DIGITS[n]):
        if bit == "1":
            r, c = divmod(i, 3); panel[19 + r * 10:29 + r * 10, 21 + c * 10:31 + c * 10] = 1
    panels.append(panel)
bar, gap = np.ones((N, 12, 3), np.float32), np.ones((12, N * 3 + 24, 3), np.float32)
rows = [np.concatenate([panels[i], bar, panels[i + 1], bar, panels[i + 2]], 1) for i in (0, 3)]
save("wall_sheet", np.concatenate([rows[0], gap, rows[1]], 0), ROOT + "preview/wallpaper_designs.png")
result = {"designs": [d[0] for d in DESIGNS]}
