"""The arcade: upright cabinets with made-up games, and two roll-for-points lanes. Run from inside alley_blockout.py
after alley_shelves.py (uses Unit, tone, COUNTER_WOOD, COUNTER_TOP, BRASS, TEXDIR, np, S, Vector, bmesh, math).
Each machine is one mesh inside the footprint of the grey box it replaces. Screens, signs and target boards share
one painted atlas (blender/barn/tex/arcade_atlas.png) that glows."""
ATLAS = 1024
SCREENS_ON = False                      # the cabinets stand switched off; True shows the painted games

# ---------------- the painted atlas ----------------
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "G": "01111 10000 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "11111 00100 00100 00100 00100 00100 11111",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
}
art = np.zeros((ATLAS, ATLAS, 3), np.float32)                     # top row first; flipped when saved
ay, ax = np.mgrid[0:ATLAS, 0:ATLAS].astype(np.float32)

def col(r, g, b): return np.array((r, g, b), np.float32) / 255.0
def fill(x0, y0, x1, y1, c): art[int(y0):int(y1), int(x0):int(x1)] = c
def disc(cx, cy, r, c, ring=0.0):
    x0, y0, x1, y1 = max(0, int(cx - r - 2)), max(0, int(cy - r - 2)), int(cx + r + 3), int(cy + r + 3)
    d = np.hypot(ax[y0:y1, x0:x1] - cx, ay[y0:y1, x0:x1] - cy)
    a = np.clip(r - d + 0.5, 0, 1)
    if ring: a = a * np.clip(d - (r - ring) + 0.5, 0, 1)
    art[y0:y1, x0:x1] = art[y0:y1, x0:x1] * (1 - a[..., None]) + c * a[..., None]
def words(text, cx, y, size, c, shadow=None):
    width = len(text) * 6 * size - size
    x = cx - width / 2
    for ch in text:
        if ch in GLYPHS:
            for j, row in enumerate(GLYPHS[ch].split()):
                for i, bit in enumerate(row):
                    if bit == "1":
                        if shadow is not None: fill(x + i * size + size * 0.7, y + j * size + size * 0.7, x + (i + 1) * size + size * 0.7, y + (j + 1) * size + size * 0.7, shadow)
                        fill(x + i * size, y + j * size, x + (i + 1) * size, y + (j + 1) * size, c)
        x += 6 * size

_r = np.random.default_rng(41)
def stars(x, y, w, h, n):
    for k in range(n):
        disc(x + _r.uniform(4, w - 4), y + _r.uniform(4, h - 4), _r.uniform(0.8, 1.8), col(220, 225, 255))

def ship(cx, cy, s, c):
    for j in range(5): fill(cx - (j + 1) * s, cy + j * s, cx + (j + 1) * s, cy + (j + 1) * s, c)

def screen(n, x, y):
    """256 x 256: one picture per game, each with a score along the top."""
    if n == 0:      # STAR RANCH: ships among stars
        fill(x, y, x + 256, y + 256, col(8, 8, 30)); stars(x, y, 256, 256, 60)
        for i in range(5): ship(x + 48 + i * 40, y + 60 + (i % 2) * 24, 3, col(90, 230, 120))
        ship(x + 128, y + 196, 5, col(240, 200, 60)); fill(x + 126, y + 140, x + 130, y + 176, col(255, 80, 80))
    elif n == 1:    # PIN BLASTER: a lane and its pins
        fill(x, y, x + 256, y + 256, col(30, 12, 48))
        for j in range(60, 256): half = 26 + (j - 60) * 0.5; fill(x + 128 - half, y + j, x + 128 + half, y + j + 1, col(170, 112, 60))
        for row in range(3):
            for i in range(3 - row):
                px = x + 128 + (i - (2 - row) / 2) * 24; py = y + 92 - row * 18
                disc(px, py, 8, col(245, 245, 240)); disc(px, py - 12, 5, col(245, 245, 240)); fill(px - 5, py - 9, px + 5, py - 6, col(220, 40, 40))
        disc(x + 140, y + 200, 22, col(40, 90, 220)); disc(x + 134, y + 192, 4, col(10, 20, 60))
    elif n == 2:    # CACTUS HOP: hopping over cacti at sunset
        for j in range(256): fill(x, y + j, x + 256, y + j + 1, col(250 - j * 0.4, 130 - j * 0.2, 80 + j * 0.2))
        disc(x + 190, y + 90, 34, col(255, 224, 110)); fill(x, y + 200, x + 256, y + 256, col(120, 70, 40))
        for cx in (60, 190):
            fill(x + cx - 7, y + 140, x + cx + 7, y + 200, col(30, 120, 70)); fill(x + cx - 24, y + 158, x + cx - 14, y + 180, col(30, 120, 70))
            fill(x + cx - 24, y + 172, x + cx, y + 180, col(30, 120, 70)); fill(x + cx + 14, y + 150, x + cx + 24, y + 170, col(30, 120, 70))
            fill(x + cx, y + 163, x + cx + 24, y + 170, col(30, 120, 70))
        disc(x + 126, y + 112, 16, col(240, 240, 236)); disc(x + 138, y + 100, 9, col(240, 240, 236)); disc(x + 141, y + 98, 2.5, col(20, 20, 20))
    elif n == 3:    # MOON TRUCKER: a road to the moon
        fill(x, y, x + 256, y + 256, col(14, 10, 40)); stars(x, y, 256, 110, 30); disc(x + 128, y + 80, 30, col(225, 225, 200))
        fill(x, y + 120, x + 256, y + 256, col(60, 30, 80))
        for j in range(120, 256):
            half = 6 + (j - 120) * 0.75; fill(x + 128 - half, y + j, x + 128 + half, y + j + 1, col(55, 55, 62))
            if (j // 14) % 2: fill(x + 126, y + j, x + 130, y + j + 1, col(250, 210, 60))
        fill(x + 130, y + 190, x + 182, y + 226, col(210, 50, 50)); fill(x + 138, y + 196, x + 174, y + 208, col(150, 210, 240))
        disc(x + 140, y + 228, 7, col(20, 20, 20)); disc(x + 172, y + 228, 7, col(20, 20, 20))
    elif n == 4:    # GOLD RUSH: a mine of ladders and nuggets
        fill(x, y, x + 256, y + 256, col(48, 28, 18))
        for j in (90, 150, 210): fill(x + 10, y + j, x + 246, y + j + 10, col(150, 96, 50))
        for lx in (60, 180):
            fill(x + lx, y + 90, x + lx + 4, y + 210, col(200, 160, 100)); fill(x + lx + 22, y + 90, x + lx + 26, y + 210, col(200, 160, 100))
            for j in range(100, 210, 14): fill(x + lx, y + j, x + lx + 26, y + j + 3, col(200, 160, 100))
        for k in range(9): disc(x + 24 + (k * 83) % 220, y + 78 + (k % 3) * 60, 7, col(255, 204, 50))
        disc(x + 128, y + 126, 10, col(240, 200, 160)); fill(x + 120, y + 134, x + 136, y + 150, col(60, 110, 210)); fill(x + 114, y + 114, x + 142, y + 119, col(190, 40, 40))
    elif n == 5:    # COMET CHASE
        fill(x, y, x + 256, y + 256, col(6, 16, 36)); stars(x, y, 256, 256, 45)
        for k in range(26): disc(x + 44 + k * 5.5, y + 196 - k * 4.2, 3 + k * 0.75, col(60 + k * 7, 120 + k * 5, 230))
        disc(x + 190, y + 86, 22, col(240, 250, 255)); disc(x + 66, y + 80, 26, col(200, 90, 60)); disc(x + 66, y + 80, 36, col(230, 190, 120), 4)
    else:           # LASSO LOOP
        fill(x, y, x + 256, y + 256, col(70, 170, 200)); fill(x, y + 180, x + 256, y + 256, col(190, 140, 80))
        disc(x + 96, y + 100, 46, col(120, 70, 30), 7)
        for k in range(20): disc(x + 136 + k * 3.4, y + 128 + k * 3.2, 3.5, col(120, 70, 30))
        fill(x + 186, y + 176, x + 226, y + 200, col(236, 150, 160)); disc(x + 222, y + 170, 12, col(236, 150, 160))
        for lx in (190, 204, 218): fill(x + lx, y + 198, x + lx + 5, y + 214, col(180, 90, 110))
    fill(x + 6, y + 8, x + 250, y + 34, col(0, 0, 0)); words("0%d500" % (n % 5), x + 72, y + 11, 3, col(255, 255, 255))
    words("1P", x + 214, y + 11, 3, col(255, 80, 80))
    art[y:y + 256:3, x:x + 256] *= 0.82                           # scan lines

TITLES = [("STAR RANCH", (30, 20, 90), (255, 214, 70)), ("PIN BLASTER", (120, 20, 90), (130, 240, 255)),
          ("CACTUS HOP", (230, 110, 50), (30, 90, 56)), ("MOON TRUCKER", (24, 20, 60), (255, 150, 60)),
          ("GOLD RUSH", (110, 24, 24), (255, 214, 70)), ("COMET CHASE", (12, 60, 110), (255, 255, 255)),
          ("LASSO LOOP", (44, 130, 140), (255, 238, 190)), ("BARN ROLL", (150, 30, 34), (255, 232, 170))]

def marquee(n, x, y):
    """256 x 80."""
    text, back, front = TITLES[n]
    for j in range(80): fill(x, y + j, x + 256, y + j + 1, col(*back) * (1.25 - 0.5 * abs(j - 40) / 40))
    fill(x, y + 4, x + 256, y + 8, col(*front)); fill(x, y + 72, x + 256, y + 76, col(*front))
    size = 3 if len(text) > 10 else 4 if len(text) > 8 else 4
    words(text, x + 128, y + 40 - 3.5 * size, size if len(text) < 12 else 3, col(*front), col(0, 0, 0))

BOARD_W, BOARD_H = 0.72, 0.853                                    # metres; painted 256 x 304 px
HOLES = [(0.36, 0.25, 0.22, "10"), (0.36, 0.2, 0.07, "20"), (0.36, 0.385, 0.062, "30"), (0.36, 0.545, 0.058, "40"),
         (0.36, 0.685, 0.052, "50"), (0.1, 0.74, 0.05, "100"), (0.62, 0.74, 0.05, "100")]   # across, up the board, radius

def target_art(x, y):
    fill(x, y, x + 256, y + 304, col(36, 52, 108))
    k = 256 / BOARD_W
    for a, s, r, label in HOLES:
        cx, cy = x + a * k, y + 304 - s * k
        disc(cx, cy, r * k, col(150, 36, 40) if label == "10" else col(214, 160, 60))
        disc(cx, cy, r * k * 0.62, col(14, 10, 12))
    for a, s, r, label in HOLES:
        cx, cy = x + a * k, y + 304 - s * k
        # beside each hole, clear of its raised rim; the big ring and the corners have theirs underneath
        if label == "10":    tx, ty = cx, y + 304 - 0.105 * k
        elif label == "100": tx, ty = cx, cy + r * k + 6
        else:                tx, ty = cx + r * k + 17, cy - 7
        words(label, tx, ty, 2, col(255, 255, 255), col(0, 0, 0))

for i in range(7): screen(i, (i % 4) * 256, (i // 4) * 256)
for i in range(8): marquee(i, (i % 4) * 256, 512 + (i // 4) * 80)
target_art(0, 672)

def atlas_material():
    old = bpy.data.images.get("al_arcade_atlas")
    if old: bpy.data.images.remove(old)
    im = bpy.data.images.new("al_arcade_atlas", ATLAS, ATLAS, alpha=True)
    a = np.ones((ATLAS, ATLAS, 4), np.float32); a[..., :3] = np.clip(art[::-1], 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = TEXDIR + "arcade_atlas.png"; im.file_format = "PNG"; im.save()
    m = mat("arcade_atlas", (0.2, 0.2, 0.3)); m.use_nodes = True; nodes = m.node_tree.nodes
    tex = nodes.get("atlas_tex") or nodes.new("ShaderNodeTexImage"); tex.name = "atlas_tex"; tex.image = im; nodes.active = tex
    bsdf = nodes["Principled BSDF"]
    m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.8           # lit screens and signs
    return m

SCREENS = atlas_material()

# ---------------- building machines in their own coordinates ----------------
class Machine(Unit):
    """d runs from the machine's back toward the player, a across from the player's left, z up (metres)."""
    def __init__(self, origin, front):
        super().__init__()
        self.o, self.f = Vector(origin), Vector(front)
        self.r = (-self.f).cross(Vector((0, 0, 1)))
        self.uv = self.bm.loops.layers.uv.verify()
    def at(self, d, a, z): return self.o + self.f * d + self.r * a + Vector((0, 0, z))
    def faces_done(self, faces, m):
        i = self.slot(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self.bm.normal_update()
        for fc in faces:
            fc.material_index = i
            flat = max(range(3), key=lambda k: abs(fc.normal[k]))
            u, v = [k for k in range(3) if k != flat]
            for loop in fc.loops: loop[self.uv].uv = (loop.vert.co[v] / 1.2, loop.vert.co[u] / 0.6)
    def prism(self, profile, a0, a1, m):
        """A side-on outline of (d, z) points, as thick as a0 to a1."""
        one = [self.bm.verts.new(self.at(d, a0, z)) for d, z in profile]
        two = [self.bm.verts.new(self.at(d, a1, z)) for d, z in profile]
        n = len(profile)
        faces = [self.bm.faces.new(one), self.bm.faces.new(list(reversed(two)))]
        faces += [self.bm.faces.new((one[i], two[i], two[(i + 1) % n], one[(i + 1) % n])) for i in range(n)]
        self.faces_done(faces, m)
    def block(self, d0, d1, a0, a1, z0, z1, m):
        self.prism([(d0, z0), (d1, z0), (d1, z1), (d0, z1)], a0, a1, m)
    def flat(self, corners, m):
        """One face; corners (d, a, z) counter-clockwise as the viewer sees it."""
        fc = self.bm.faces.new([self.bm.verts.new(self.at(*c)) for c in corners])
        fc.material_index = self.slot(m)
        return fc
    def picture(self, corners, px, py, w, h):
        """A rectangle of the atlas: corners go bottom-left, bottom-right, top-right, top-left."""
        fc = self.flat(corners, SCREENS)
        spots = ((px, py + h), (px + w, py + h), (px + w, py), (px, py))
        for loop, (x, y) in zip(fc.loops, spots): loop[self.uv].uv = (x / ATLAS, 1 - y / ATLAS)
    def knob(self, d, a, z, r, m, fine=1):
        c = self.at(d, a, z); self.ball((c.x, c.y, c.z), r, r, r, m, fine)
    def post(self, d, a, z, profile, m, seg=8):
        c = self.at(d, a, z); self.turned((c.x, c.y, c.z), profile, m, seg)

def footprint(x1, y1, x2, y2):
    return (x1 - 584) * S, (x2 - 584) * S, -(y2 - 307) * S, -(y1 - 307) * S

def arcade_cabinet(name, rect, facing, n, paint, stripe, lean=0.0):
    x0, x1, y0, y1 = footprint(*rect)
    if facing == "s": c = Machine((x0, y1, 0), (0, -1, 0)); W = x1 - x0
    else:             c = Machine((x0, y0, 0), (1, 0, 0)); W = y1 - y0
    body, trim = tone("cab%d" % n, *paint), tone("stripe%d" % n, *stripe)
    black, chrome = tone("cabblack", 24, 22, 26), tone("chrome", 176, 180, 188)
    side = [(0.0, 0.0), (0.68, 0.0), (0.68, 0.8), (0.734, 0.9), (0.734, 0.96), (0.6, 1.04), (0.55, 1.5), (0.68, 1.54),
            (0.68, 1.79), (0.62, 1.8), (0.0, 1.8)]
    core = [(0.02, 0.0), (0.66, 0.0), (0.66, 0.8), (0.715, 0.9), (0.715, 0.945), (0.55, 1.015), (0.45, 1.5),
            (0.63, 1.545), (0.63, 1.775), (0.58, 1.79), (0.02, 1.79)]
    c.prism(side, 0.0, 0.03, body); c.prism(side, W - 0.03, W, body)
    c.prism(core, 0.03, W - 0.03, black)
    for a, out in ((-0.002, -1), (W + 0.002, 1)):                  # slanted stripes painted down each side
        for low, high in ((0.42, 0.56), (0.62, 0.68)):
            pts = [(0.04, a, low), (0.62, a, low + 0.42), (0.62, a, high + 0.42), (0.04, a, high)]
            fc = c.flat(pts if out > 0 else list(reversed(pts)), trim)
            fc.normal_update()
            if fc.normal.dot(c.r * out) < 0: fc.normal_flip()
    # screen, leaning back in its recess, and the lit sign above
    def slant(z): return 0.55 + (0.45 - 0.55) * (z - 1.015) / (1.5 - 1.015) + 0.006
    glass = [(slant(1.05), 0.065, 1.05), (slant(1.05), W - 0.065, 1.05), (slant(1.47), W - 0.065, 1.47), (slant(1.47), 0.065, 1.47)]
    if SCREENS_ON:
        c.picture(glass, (n % 4) * 256, (n // 4) * 256, 256, 256)
    else:                                                           # dead dark glass with a faint slanting reflection
        c.flat(glass, tone("screenoff", 22, 30, 32))
        for a0, wide in ((0.14, 0.07), (0.26, 0.025)):
            c.flat([(slant(z) + 0.001, a, z) for a, z in ((a0, 1.09), (a0 + wide, 1.09), (a0 + wide + 0.17, 1.43), (a0 + 0.17, 1.43))],
                   tone("screenglint", 40, 52, 56))
    c.picture([(0.634, 0.045, 1.565), (0.634, W - 0.045, 1.565), (0.634, W - 0.045, 1.765), (0.634, 0.045, 1.765)],
              (n % 4) * 256, 512 + (n // 4) * 80, 256, 80)
    # controls on the sloping shelf
    def shelf(t): return 0.715 - 0.165 * t, 0.945 + 0.07 * t         # t 0 at the front lip, 1 under the screen
    c.prism([(0.716, 0.945), (0.716, 0.952), (0.551, 1.022), (0.551, 1.015)], 0.03, W - 0.03, trim)
    d, z = shelf(0.5)
    c.post(d, W * 0.28, z, [(0.034, 0.004), (0.03, 0.016)], chrome)
    c.post(d, W * 0.28 + lean, z + 0.012, [(0.008, 0.0), (0.008, 0.06)], chrome, 6)
    c.knob(d, W * 0.28 + lean * 2, z + 0.084, 0.024, tone("knobred", 214, 36, 40), 2)
    for i, colour in enumerate(((240, 196, 50), (40, 120, 220), (46, 170, 90))):
        d, z = shelf(0.34 + 0.16 * (i % 2))
        c.post(d, W * 0.55 + i * 0.082, z + 0.004, [(0.026, 0.0), (0.026, 0.012), (0.018, 0.018)], tone("button%d" % i, *colour), 10)
    # coin door with two lit slots, and a speaker slot under the shelf
    c.block(0.66, 0.672, W * 0.3, W * 0.7, 0.26, 0.62, tone("coindoor", 70, 72, 80))
    for a in (W * 0.4, W * 0.56):
        c.block(0.672, 0.678, a, a + 0.04, 0.44, 0.53, tone("coinlit", 232, 78, 40))
        c.block(0.678, 0.68, a + 0.016, a + 0.024, 0.455, 0.515, black)
    c.block(0.672, 0.682, W * 0.46, W * 0.54, 0.31, 0.35, chrome)
    for k in range(4): c.block(0.66, 0.664, W * 0.28, W * 0.72, 0.68 + k * 0.022, 0.69 + k * 0.022, chrome)
    c.block(0.02, 0.67, 0.03, W - 0.03, 0.0, 0.07, black)
    return c.finish(name)

def roll_lane(name, rect, seed):
    """Roll a ball up the ramp and off the hump into the rings."""
    x0, x1, y0, y1 = footprint(*rect)
    L, W = x1 - x0, y1 - y0
    c = Machine((x1, y1, 0), (-1, 0, 0))
    rnd = __import__("random").Random(seed)
    black, chrome = tone("cabblack", 24, 22, 26), tone("chrome", 176, 180, 188)
    wood, white = tone("rollball", 190, 130, 72), tone("rimwhite", 236, 232, 218)
    side = [(0.0, 0.0), (L, 0.0), (L, 0.82), (1.0, 0.9), (0.76, 1.12), (0.66, 1.56), (0.0, 1.62)]
    c.prism(side, 0.0, 0.06, COUNTER_WOOD); c.prism(side, W - 0.06, W, COUNTER_WOOD)
    top = [(L - 0.03, 0.74), (1.0, 0.8), (0.9, 0.828), (0.83, 0.878), (0.78, 0.95)]
    c.prism(top + [(d, z - 0.05) for d, z in reversed(top)], 0.06, W - 0.06, COUNTER_TOP)
    c.block(1.0, L - 0.02, 0.06, W - 0.06, 0.0, 0.69, COUNTER_WOOD)                 # the cabinet under the ramp
    c.block(0.0, 1.0, 0.06, W - 0.06, 0.0, 0.62, black)
    c.block(0.0, 0.07, 0.06, W - 0.06, 0.62, 1.56, black)                          # back of the target well
    # the target board, tipped toward the player, with raised rims round each hole
    low, high = Vector((0.66, 0.86)), Vector((0.1, 1.5))                           # (d, z) of its bottom and top edges
    up = (high - low).normalized(); out = Vector((up.y, -up.x))
    if out.x < 0: out = -out
    def board(a, s, lift=0.0):
        q = low + up * s + out * lift
        return (q.x, 0.06 + a, q.y)
    reach = (high - low).length
    c.picture([board(0, 0), board(W - 0.12, 0), board(W - 0.12, reach), board(0, reach)], 0, 672, 256, 304)
    scale = (W - 0.12) / BOARD_W
    for a, s, r, label in HOLES:
        rings = []
        for radius, lift in ((r, 0.004), (r - 0.004, 0.028), (r - 0.016, 0.028), (r - 0.02, 0.004)):
            rings.append([c.bm.verts.new(c.at(*board((a + radius * math.cos(math.tau * k / 16)) * scale,
                                                     (s + radius * math.sin(math.tau * k / 16)) * reach / BOARD_H, lift))) for k in range(16)])
        faces = [c.bm.faces.new((p[k], p[(k + 1) % 16], q[(k + 1) % 16], q[k])) for p, q in zip(rings, rings[1:]) for k in range(16)]
        c.faces_done(faces, white)
    # lit header
    c.block(0.0, 0.11, 0.0, W, 1.62, 1.9, tone("stripe_roll", 36, 52, 108))
    c.picture([(0.113, 0.04, 1.645), (0.113, W - 0.04, 1.645), (0.113, W - 0.04, 1.875), (0.113, 0.04, 1.875)], 768, 592, 256, 80)
    # the balls, all stored in the holder beside the lane: they roll down it and queue against the end stop
    def ramp(d): return 0.74 + (0.8 - 0.74) * (L - 0.03 - d) / (L - 0.03 - 1.0)
    def bar(d0, d1, a0, a1, h):                                                     # lying along the ramp
        c.prism([(d1, ramp(d1)), (d0, ramp(d0)), (d0, ramp(d0) + h), (d1, ramp(d1) + h)], a0, a1, chrome)
    bar(1.6, L - 0.04, W - 0.2, W - 0.18, 0.055)                                    # rail
    bar(L - 0.07, L - 0.04, W - 0.18, W - 0.06, 0.055)                              # end stop
    for i in range(rnd.randint(6, 7)):
        d = L - 0.12 - i * 0.101
        c.knob(d, W - 0.12 + rnd.uniform(-0.006, 0.006), ramp(d) + 0.05, 0.05, wood, 2)
    # coin box, start button and a tongue of tickets
    c.block(L - 0.02, L - 0.006, 0.12, 0.4, 0.3, 0.6, tone("coindoor", 70, 72, 80))
    c.block(L - 0.006, L, 0.17, 0.21, 0.44, 0.53, tone("coinlit", 232, 78, 40))
    c.block(L - 0.006, L, 0.3, 0.34, 0.44, 0.53, tone("coinlit", 232, 78, 40))
    c.block(L - 0.02, L - 0.006, W - 0.34, W - 0.16, 0.46, 0.5, black)              # ticket slot
    orange, pale = tone("ticket", 240, 140, 44), tone("ticket2", 250, 190, 96)
    a, z = W - 0.31, 0.48
    for i in range(7):                                                             # spilling down, swaying as it goes
        a2 = a + rnd.uniform(-0.025, 0.025); z2 = z - 0.066
        d1, d2 = L - 0.004 + (i % 2) * 0.003, L - 0.004 + ((i + 1) % 2) * 0.003
        c.flat([(d2, a2, z2), (d2, a2 + 0.11, z2), (d1, a + 0.11, z), (d1, a, z)], orange if i % 2 else pale)
        a, z = a2, z2
    return c.finish(name)

def arcade():
    looks = [((36, 44, 128), (240, 196, 50)), ((128, 30, 112), (80, 220, 240)), ((214, 100, 36), (40, 110, 70)),
             ((34, 30, 70), (236, 120, 40)), ((150, 34, 34), (240, 196, 50)), ((24, 92, 140), (236, 236, 236)),
             ((30, 122, 126), (240, 220, 170))]
    leans = (0.0, 0.012, -0.014, 0.0, 0.01, 0.0, -0.01)                            # joysticks left where last pushed
    for i in range(4):
        arcade_cabinet(f"cab_n{i}", (140 + i * 33, 69, 160 + i * 33, 90), "s", i, *looks[i], lean=leans[i])
    for i in range(3):
        arcade_cabinet(f"cab_w{i}", (131, 130 + i * 34, 152, 152 + i * 34), "e", 4 + i, *looks[4 + i], lean=leans[4 + i])
    for i in range(2):
        roll_lane(f"skee{i}", (196, 140 + i * 38, 266, 164 + i * 38), 3 + i)

arcade()
