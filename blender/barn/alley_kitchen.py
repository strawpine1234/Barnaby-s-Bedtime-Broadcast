"""The snack kitchen, 1982: a cooking line under a hood on the east wall (fryer, range, griddle), a three-bay sink and a
two-door reach-in fridge on the north wall, a steel prep table with the hot dog roller, a popcorn cart by the serving
window and a stocked rack, trash and mop along the south wall. Run from inside alley_blockout.py after the counters and
lanes (uses Gear, mat, H). Each piece is its own mesh so its collision stays tight; Sally peeks over the prep table, so
it keeps the old island's footprint and 0.9 m top, with nothing tall at its east end."""
import random

def ktone(name, r, g, b): return mat("k_" + name, tuple(((c / 255) ** 2.2) for c in (r, g, b)))
STEEL = ktone("steel", 168, 172, 176); STEEL_D = ktone("steel_dark", 112, 116, 122); CHROME = ktone("steel_bright", 205, 208, 212)
IRON = ktone("iron", 34, 34, 36); BLACK = ktone("black", 18, 18, 20); PLATE = ktone("griddle", 62, 58, 54)
KRED = ktone("red", 150, 26, 26); KYEL = ktone("yellow", 214, 170, 30); CREAM = ktone("cream", 214, 204, 178)
CHINA = ktone("china", 222, 222, 214); OIL = ktone("oil", 126, 82, 22); CARD = ktone("card", 150, 112, 72)
SACK = ktone("sack", 196, 180, 146); TIN = ktone("tin", 150, 152, 150); LBL_G = ktone("label_green", 44, 98, 56)
LBL_B = ktone("label_blue", 42, 66, 130); WHITE = ktone("paper", 228, 224, 208); SAUSAGE = ktone("sausage", 152, 70, 42)
BUN = ktone("bun", 192, 138, 70); CORN = ktone("popcorn", 232, 210, 140); BIN = ktone("bin", 74, 78, 74)
MOPHEAD = ktone("mophead", 128, 122, 108); HANDLE = ktone("handle", 142, 104, 62); WATER = ktone("water", 60, 66, 62)
GLASS = ktone("glass", 190, 214, 222); GLASS.diffuse_color = (*GLASS.diffuse_color[:3], 0.14)
krng = random.Random(1982)
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_kitchen_props.py").read())

def pot(u, x, y, z, r, h, m, lid=False, yaw=None, long=False):
    """An open pot or pan standing on z; yaw (degrees) turns its handle, long gives a skillet's single handle."""
    u.turned((x, y, z), [(r * 0.94, 0), (r, 0.015), (r, h), (r * 1.06, h + 0.012), (r * 0.92, h + 0.012), (r * 0.9, 0.02)], m, 14)
    if lid:
        u.turned((x, y, z + h + 0.013), [(r * 1.02, 0), (r * 0.96, 0.02), (r * 0.5, 0.045), (r * 0.1, 0.055)], m, 14)
        u.ball((x, y, z + h + 0.08), 0.022, 0.022, 0.016, BLACK, 1)
    if yaw is not None:
        d = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        c = Vector((x, y, z + h * 0.8))
        u.rod(c + d * r, c + d * (r + (0.24 if long else 0.07)), 0.014 if long else 0.01, BLACK if long else STEEL_D)

def bar_handle(u, a, b, out):
    """A tube handle from a to b standing off a face by the vector out."""
    a, b, out = Vector(a), Vector(b), Vector(out)
    u.rod(a + out, b + out, 0.014, CHROME)
    for p in (a.lerp(b, 0.08), a.lerp(b, 0.92)): u.rod(p, p + out, 0.01, CHROME)

def legs(u, x0, y0, x1, y1, top, r=0.025):
    for x in (x0 + 0.05, x1 - 0.05):
        for y in (y0 + 0.05, y1 - 0.05):
            u.rod((x, y, 0.045), (x, y, top), r, STEEL_D)
            u.turned((x, y, 0), [(r * 1.5, 0), (r * 1.2, 0.045)], BLACK, 8)

WX = -1.68                                              # the east wall's face, and the cooking line's front
FX = -2.40

# ---------------- deep fryer: two wells, one basket down, one hung up to drain ----------------
u = Gear()
y0, y1 = -0.08, 0.72
legs(u, FX, y0, WX, y1, 0.16)
u.box((FX, y0, 0.16), (WX, y1, 0.84), STEEL)
for ya, yb in ((y0 + 0.03, 0.30), (0.34, y1 - 0.03)):
    u.box((FX - 0.012, ya, 0.2), (FX, yb, 0.66), STEEL_D)                          # the cupboard doors
    bar_handle(u, (FX - 0.012, ya + 0.06, 0.6), (FX - 0.012, yb - 0.06, 0.6), (-0.035, 0, 0))
    u.box((FX + 0.09, ya + 0.02, 0.84), (WX - 0.16, yb - 0.02, 0.846), OIL)        # oil in the well
    u.rod((FX - 0.02, (ya + yb) / 2, 0.75), (FX, (ya + yb) / 2, 0.75), 0.028, BLACK)
u.box((FX, y0, 0.84), (FX + 0.09, y1, 0.9), STEEL)                                 # the rim round the wells
u.box((WX - 0.16, y0, 0.84), (WX, y1, 0.9), STEEL)
for ya, yb in ((y0, y0 + 0.05), (0.30, 0.34), (y1 - 0.05, y1)):
    u.box((FX + 0.09, ya, 0.84), (WX - 0.16, yb, 0.9), STEEL)
u.box((WX - 0.05, y0, 0.9), (WX, y1, 1.2), STEEL)                                  # splash back

def basket(cy, z, m):
    x0, x1, ya, yb = FX + 0.13, WX - 0.2, cy - 0.12, cy + 0.12
    for zz in (z, z + 0.13):
        u.run([(x0, ya, zz), (x1, ya, zz), (x1, yb, zz), (x0, yb, zz), (x0, ya, zz)], 0.006, m)
    for k in range(7):
        x = x0 + (x1 - x0) * k / 6
        u.run([(x, ya, z + 0.13), (x, ya, z), (x, yb, z), (x, yb, z + 0.13)], 0.0035, m, 4)
    u.rod((x0, cy, z + 0.13), (x0 - 0.1, cy, z + 0.21), 0.007, m)
    u.rod((x0 - 0.1, cy, z + 0.21), (x0 - 0.24, cy, z + 0.22), 0.016, BLACK)
basket(0.11, 0.80, STEEL_D)
basket(0.53, 0.97, STEEL_D)
u.rod((WX - 0.05, 0.53, 1.14), (WX - 0.24, 0.53, 1.07), 0.008, STEEL_D)            # the hook it hangs on
u.finish("k_fryer")

# ---------------- six-burner range with its oven ----------------
u = Gear()
y0, y1 = -1.38, -0.14
legs(u, FX, y0, WX, y1, 0.14)
u.box((FX, y0, 0.14), (WX, y1, 0.88), STEEL)
u.box((FX - 0.025, y0 + 0.06, 0.2), (FX, y1 - 0.06, 0.66), STEEL_D)                # oven door
u.box((FX - 0.03, y0 + 0.28, 0.32), (FX - 0.025, y1 - 0.28, 0.54), BLACK)          # its window
bar_handle(u, (FX - 0.025, y0 + 0.12, 0.62), (FX - 0.025, y1 - 0.12, 0.62), (-0.05, 0, 0))
u.box((FX - 0.04, y0, 0.72), (FX, y1, 0.86), STEEL)                                # the knob rail
for k in range(8):
    y = y0 + 0.1 + k * (y1 - y0 - 0.2) / 7
    u.rod((FX - 0.04, y, 0.79), (FX - 0.07, y, 0.79), 0.026, BLACK)
    u.box((FX - 0.075, y - 0.004, 0.79), (FX - 0.07, y + 0.004, 0.815), CHROME)
u.box((FX, y0, 0.88), (WX, y1, 0.9), IRON)
burners = [(x, y) for x in (FX + 0.2, FX + 0.49) for y in (y0 + 0.21, (y0 + y1) / 2, y1 - 0.21)]
for x, y in burners:
    u.turned((x, y, 0.9), [(0.07, 0), (0.065, 0.015), (0.035, 0.022)], BLACK, 12)
    ring = [(x + 0.13 * math.cos(math.tau * k / 10), y + 0.13 * math.sin(math.tau * k / 10), 0.945) for k in range(11)]
    u.run(ring, 0.009, IRON, 4)
    for dx, dy in ((0.13, 0), (-0.13, 0), (0, 0.13), (0, -0.13)):
        u.rod((x + dx, y + dy, 0.945), (x + dx * 0.25, y + dy * 0.25, 0.945), 0.008, IRON, 4)
        u.rod((x + dx, y + dy, 0.9), (x + dx, y + dy, 0.945), 0.008, IRON, 4)
u.box((WX - 0.05, y0, 0.9), (WX, y1, 1.24), STEEL)
u.box((WX - 0.2, y0, 1.24), (WX, y1, 1.27), STEEL)                                 # the high shelf
pot(u, *burners[4], 0.954, 0.145, 0.27, STEEL, lid=True, yaw=95)
pot(u, *burners[0], 0.954, 0.13, 0.05, IRON, yaw=214, long=True)
pot(u, *burners[2], 0.954, 0.11, 0.13, STEEL, yaw=156, long=True)
squeeze(u, WX - 0.1, -1.18, 1.27, 0.04, 0.21, KRED); squeeze(u, WX - 0.1, -1.07, 1.27, 0.04, 0.2, KYEL)
cruet(u, WX - 0.1, -0.5, 1.27, 0.042, 0.28, OILG)
shaker(u, WX - 0.12, -0.38, 1.27, 0.03, 0.11); shaker(u, WX - 0.08, -0.3, 1.27, 0.03, 0.11, INKB)
u.finish("k_range")

# ---------------- flat-top griddle on a steel stand ----------------
u = Gear()
y0, y1 = -2.66, -1.44
legs(u, FX, y0, WX, y1, 0.72)
u.box((FX + 0.03, y0 + 0.03, 0.22), (WX - 0.03, y1 - 0.03, 0.245), STEEL_D)        # undershelf
u.box((FX, y0, 0.72), (WX, y1, 0.9), STEEL)
u.box((FX + 0.09, y0 + 0.04, 0.9), (WX - 0.04, y1 - 0.04, 0.915), PLATE)
for ya, yb in ((y0, y0 + 0.035), (y1 - 0.035, y1)): u.box((FX, ya, 0.9), (WX, yb, 0.99), STEEL)
u.box((WX - 0.035, y0, 0.9), (WX, y1, 1.06), STEEL)
u.box((FX + 0.02, y0 + 0.04, 0.9), (FX + 0.075, y1 - 0.04, 0.903), BLACK)          # grease trough
for k in range(3):
    y = y0 + 0.25 + k * 0.36
    u.rod((FX, y, 0.81), (FX - 0.035, y, 0.81), 0.025, BLACK)
since = u.mark()                                                                   # a spatula left on the plate
u.box((-2.16, -2.0, 0.92), (-2.06, -1.88, 0.924), CHROME)
u.rod((-2.11, -1.88, 0.926), (-2.11, -1.8, 0.945), 0.006, CHROME)
u.rod((-2.11, -1.8, 0.945), (-2.11, -1.66, 0.948), 0.014, BLACK)
u.settle(since, (-2.11, -1.9, 0.92), 0.915, yaw=34)
for x, y in ((-1.95, -2.38), (-1.88, -2.19)):                                      # two burgers forgotten on it
    u.turned((x, y, 0.915), [(0.058, 0), (0.062, 0.012), (0.05, 0.022)], SAUSAGE, 10)
u.turned((-2.2, -2.45, 0.915), [(0.08, 0), (0.08, 0.025), (0.015, 0.035), (0.015, 0.09), (0.032, 0.1), (0.028, 0.125)], IRON, 10)
for x, y, z, yaw in ((-2.12, -2.35, 0.245, 12), (-2.0, -1.78, 0.245, -8)):         # sheet pans under it
    for k in range(3):
        since = u.mark()
        u.box((x - 0.2, y - 0.24, z + k * 0.022), (x + 0.2, y + 0.24, z + k * 0.022 + 0.018), STEEL_D if k % 2 else STEEL)
        u.settle(since, (x, y, z), z + k * 0.022, yaw=yaw + krng.uniform(-9, 9))
u.finish("k_griddle")

# ---------------- the hood over all three, its duct, and the tools hanging beneath ----------------
u = Gear()
y0, y1 = -2.74, 0.78
low = [(-2.52, y0), (WX + 0.02, y0), (WX + 0.02, y1), (-2.52, y1)]
top = [(-2.2, y0 + 0.14), (WX + 0.02, y0 + 0.14), (WX + 0.02, y1 - 0.14), (-2.2, y1 - 0.14)]
rings = [[u.bm.verts.new((x, y, z)) for x, y in ring] for ring, z in ((low, 2.02), (low, 2.12), (top, 2.42))]
faces = [u.bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])) for a, b in zip(rings, rings[1:]) for k in range(4)]
faces += [u.bm.faces.new(rings[-1]), u.bm.faces.new(list(reversed(rings[0])))]
for f in faces: f.material_index = u.slot(STEEL)
faces[-1].material_index = u.slot(STEEL_D)
for k in range(7):                                                                 # the grease filters
    y = y0 + 0.16 + k * 0.47
    u.box((-2.38, y, 2.005), (-1.84, y + 0.38, 2.02), IRON)
    for j in range(4): u.box((-2.36, y + 0.04 + j * 0.09, 1.997), (-1.86, y + 0.075 + j * 0.09, 2.005), STEEL_D)
u.box((-2.08, -1.0, 2.42), (WX + 0.02, -0.5, H), STEEL_D)                          # duct to the ceiling
for y in (y0 + 0.2, y1 - 0.2): u.rod((WX - 0.1, y, 2.4), (WX - 0.1, y, H), 0.01, STEEL_D)
u.rod((WX - 0.03, y0 + 0.2, 1.62), (WX - 0.03, y1 - 0.2, 1.62), 0.012, CHROME)     # utensil rail
for k, (y, kind) in enumerate(((-2.5, "turner"), (-2.34, "ladle"), (-2.05, "whisk"), (-1.62, "turner"), (-1.2, "ladle"),
                               (-1.03, "tongs"), (-0.55, "ladle"), (0.1, "whisk"), (0.45, "turner"))):
    since = u.mark(); x = WX - 0.05
    u.run([(x + 0.02, y, 1.62), (x, y, 1.6), (x, y, 1.57)], 0.004, STEEL_D, 4)
    u.rod((x, y, 1.575), (x, y, 1.32), 0.009, BLACK if k % 3 == 0 else CHROME)
    if kind == "turner": u.box((x - 0.004, y - 0.045, 1.2), (x + 0.004, y + 0.045, 1.32), CHROME)
    elif kind == "ladle": u.turned((x - 0.02, y, 1.27), [(0.012, 0), (0.045, 0.018), (0.052, 0.055)], CHROME, 10)
    elif kind == "whisk":
        for a in range(4):
            c, s = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
            u.run([(x, y, 1.33), (x + 0.04 * c, y + 0.04 * s, 1.25), (x, y, 1.18), (x - 0.04 * c, y - 0.04 * s, 1.25), (x, y, 1.33)], 0.0025, CHROME, 3)
    else:
        for side in (-1, 1): u.rod((x, y, 1.32), (x, y + side * 0.035, 1.16), 0.007, CHROME)
u.finish("k_hood")

# ---------------- three-bay sink with drainboard, faucet and the washing nobody finished ----------------
u = Gear()
x0, x1, y0, y1 = -8.06, -6.22, 0.36, 1.0
legs(u, x0, y0, x1, y1, 0.62)
u.box((x0 + 0.04, y0 + 0.05, 0.2), (x1 - 0.04, y1 - 0.05, 0.215), STEEL_D)
bays = [(x0 + 0.05, x0 + 0.47), (x0 + 0.52, x0 + 0.94), (x0 + 0.99, x0 + 1.41)]
for a, b in bays:
    u.box((a, y0 + 0.07, 0.62), (b, y1 - 0.12, 0.645), STEEL_D)
    for lo, hi in (((a - 0.012, y0 + 0.058), (a, y1 - 0.108)), ((b, y0 + 0.058), (b + 0.012, y1 - 0.108)),
                   ((a, y0 + 0.058), (b, y0 + 0.07)), ((a, y1 - 0.12), (b, y1 - 0.108))):
        u.box((*lo, 0.62), (*hi, 0.9), STEEL)
u.box((x0, y0, 0.86), (x1, y0 + 0.058, 0.915), STEEL)                              # rim front and back
u.box((x0, y1 - 0.108, 0.86), (x1, y1, 0.915), STEEL)
for a, b in ((x0, bays[0][0]), (bays[0][1], bays[1][0]), (bays[1][1], bays[2][0])):
    u.box((a, y0 + 0.058, 0.86), (b, y1 - 0.108, 0.915), STEEL)
u.box((bays[2][1], y0 + 0.058, 0.86), (x1, y1 - 0.108, 0.9), STEEL)                # drainboard
for k in range(5): u.rod((bays[2][1] + 0.07 + k * 0.07, y0 + 0.09, 0.9), (bays[2][1] + 0.07 + k * 0.07, y1 - 0.14, 0.9), 0.006, CHROME)
u.box((x0, y1 - 0.03, 0.915), (x1, y1, 1.2), STEEL)
u.box((bays[0][0], y0 + 0.07, 0.645), (bays[0][1], y1 - 0.12, 0.78), WATER)
mid = (bays[0][1] + bays[1][0]) / 2
u.run([(mid, y1 - 0.06, 0.915), (mid, y1 - 0.06, 1.14), (mid, y1 - 0.12, 1.19), (mid, y1 - 0.26, 1.17), (mid, y1 - 0.28, 1.11)], 0.017, CHROME, 8)
for s in (-1, 1): u.rod((mid + s * 0.09, y1 - 0.03, 1.02), (mid + s * 0.09, y1 - 0.09, 1.02), 0.02, CHROME)
px_ = bays[2][0] - 0.02                                                            # the pre-rinse hose on its spring
u.rod((px_, y1 - 0.05, 0.915), (px_, y1 - 0.05, 1.45), 0.012, CHROME)
u.run([(px_, y1 - 0.05, 1.45), (px_, y1 - 0.09, 1.56), (px_, y1 - 0.18, 1.58), (px_, y1 - 0.28, 1.5), (px_, y1 - 0.3, 1.33)], 0.014, STEEL_D, 8)
u.turned((px_, y1 - 0.3, 1.23), [(0.034, 0), (0.026, 0.035), (0.016, 0.1)], BLACK, 10)
cx = (bays[1][0] + bays[1][1]) / 2
for k in range(5):                                                                 # plates slumped in the middle bay
    since = u.mark()
    u.turned((cx, 0.62, 0.66), [(0.07, 0), (0.12, 0.012), (0.126, 0.02)], CHINA, 14)
    u.settle(since, (cx, 0.62, 0.66), 0.646 + k * 0.021, roll=krng.uniform(-9, 14), pitch=krng.uniform(-14, 9),
             xs=(bays[1][0], bays[1][1]), ys=(y0 + 0.07, y1 - 0.12))
pot(u, (bays[2][0] + bays[2][1]) / 2, 0.64, 0.645, 0.15, 0.2, STEEL_D, yaw=40)
z = 0.907
for k in range(8):
    u.turned((x1 - 0.19 + krng.uniform(-0.012, 0.012), 0.62 + krng.uniform(-0.012, 0.012), z),
             [(0.075, 0), (0.12, 0.012), (0.125, 0.018)], CHINA, 14); z += 0.019
for k, (dx, dy) in enumerate(((0.05, -0.1), (0.17, -0.18))):
    since = u.mark()
    u.turned((x1 - 0.4 + dx, 0.66 + dy, 0.91), [(0.032, 0), (0.04, 0.1), (0.044, 0.105), (0.036, 0.105), (0.03, 0.012)], CHINA, 10)
    u.settle(since, (x1 - 0.4 + dx, 0.66 + dy, 0.91), 0.906, roll=88 * k, yaw=25 * k)
u.finish("k_sink")

# ---------------- the shelf above the sink ----------------
u = Gear()
u.box((x0, 0.72, 1.68), (x1, 1.02, 1.705), STEEL)
for x in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
    u.box((x - 0.012, 1.0, 1.46), (x + 0.012, 1.02, 1.68), STEEL_D)
    u.rod((x, 1.0, 1.48), (x, 0.78, 1.68), 0.01, STEEL_D, 6)
pot(u, x0 + 0.24, 0.86, 1.705, 0.14, 0.2, STEEL, lid=True, yaw=0)
pot(u, x0 + 0.6, 0.87, 1.705, 0.11, 0.14, STEEL_D, yaw=250, long=True)
z = 1.705
for r in (0.16, 0.14, 0.13):
    u.turned((x0 + 1.04 + krng.uniform(-0.02, 0.02), 0.87, z), [(r * 0.5, 0), (r, 0.07), (r * 1.05, 0.078), (r * 0.9, 0.07), (r * 0.45, 0.015)], CHROME, 14); z += 0.035
since = u.mark(); pot(u, x1 - 0.14, 0.86, 1.705, 0.12, 0.1, STEEL, yaw=200, long=True)
u.settle(since, (x1 - 0.14, 0.86, 1.755), 1.705, roll=180)
mug(u, x0 + 1.33, 0.79, 1.705, 0.042, 0.09, CHINA, 200); mug(u, x0 + 1.44, 0.82, 1.705, 0.042, 0.09, MUGBLUE, 30)
since = u.mark(); mug(u, x0 + 1.37, 0.95, 1.705, 0.042, 0.09, CHINA, 90)
u.settle(since, (x0 + 1.37, 0.95, 1.75), 1.705, roll=78, yaw=40)                    # one knocked on its side                         # one put away upside down
u.finish("k_shelf")

# ---------------- two-door reach-in fridge ----------------
u = Gear()
x0, x1, y0, y1 = -4.12, -2.74, 0.26, 1.0
legs(u, x0, y0, x1, y1, 0.14, 0.03)
u.box((x0, y0, 0.14), (x1, y1, 2.02), STEEL)
mid = (x0 + x1) / 2
for a, b, hx in ((x0 + 0.03, mid - 0.008, mid - 0.07), (mid + 0.008, x1 - 0.03, mid + 0.07)):
    u.box((a - 0.006, y0 - 0.006, 0.19), (b + 0.006, y0, 1.74), BLACK)             # the door seal
    u.box((a, y0 - 0.045, 0.196), (b, y0 - 0.006, 1.734), CHROME)
    bar_handle(u, (hx, y0 - 0.045, 0.85), (hx, y0 - 0.045, 1.4), (0, -0.05, 0))
    for z in (0.35, 1.55):
        edge = a if hx > (a + b) / 2 else b
        u.box((edge - 0.02, y0 - 0.055, z), (edge + 0.02, y0 - 0.045, z + 0.09), STEEL_D)
u.box((x0 + 0.05, y0 - 0.02, 1.78), (x1 - 0.05, y0, 1.98), IRON)                   # the motor grille
for k in range(5): u.box((x0 + 0.07, y0 - 0.03, 1.8 + k * 0.036), (x1 - 0.07, y0 - 0.02, 1.812 + k * 0.036), STEEL_D)
for x, z, w, h, lean, mg in ((-3.98, 1.42, 0.14, 0.18, -7, KRED), (-3.72, 1.55, 0.2, 0.13, 4, LBL_B), (-3.28, 1.18, 0.15, 0.2, 9, KYEL)):
    since = u.mark()                                                               # slips stuck on with magnets
    u.box((x, y0 - 0.048, z), (x + w, y0 - 0.0455, z + h), WHITE)
    u.box((x + w / 2 - 0.022, y0 - 0.062, z + h - 0.045), (x + w / 2 + 0.022, y0 - 0.048, z + h - 0.012), mg)
    for j in range(3): u.box((x + 0.02, y0 - 0.0495, z + 0.025 + j * 0.032), (x + w - 0.02 - 0.02 * j, y0 - 0.048, z + 0.033 + j * 0.032), BLACK)
    c = Vector((x + w / 2, y0 - 0.048, z + h / 2)); turn = Euler((0, math.radians(lean), 0)).to_matrix()
    u.bm.verts.ensure_lookup_table()
    for v in u.bm.verts[since:]: v.co = turn @ (v.co - c) + c
for k, (bx, bw, bh) in enumerate(((-3.95, 0.36, 0.22), (-3.52, 0.3, 0.16), (-3.14, 0.28, 0.24))):
    since = u.mark()                                                               # boxes stored on top
    u.box((bx, 0.45, 2.02), (bx + bw, 0.85, 2.02 + bh), CARD)
    u.box((bx + bw / 2 - 0.025, 0.449, 2.02), (bx + bw / 2 + 0.025, 0.851, 2.021 + bh), SACK)
    u.settle(since, (bx + bw / 2, 0.65, 2.02), 2.02, yaw=(-14, 6, 21)[k])
u.finish("k_fridge")

# ---------------- steel prep table: hot dog roller and the makings at the west end ----------------
u = Gear()
x0, x1, y0, y1 = -6.78, -4.0, -1.92, -1.16
for x in (x0 + 0.06, (x0 + x1) / 2, x1 - 0.06):
    for y in (y0 + 0.06, y1 - 0.06):
        u.rod((x, y, 0.045), (x, y, 0.85), 0.028, STEEL_D)
        u.turned((x, y, 0), [(0.042, 0), (0.034, 0.045)], BLACK, 8)
u.box((x0, y0, 0.85), (x1, y1, 0.9), STEEL)
u.box((x0 + 0.04, y0 + 0.04, 0.25), (x1 - 0.04, y1 - 0.04, 0.275), STEEL_D)
pot(u, -6.45, -1.54, 0.275, 0.2, 0.34, STEEL, lid=True, yaw=0)
pot(u, -6.0, -1.5, 0.275, 0.16, 0.24, STEEL_D, yaw=35)
z = 0.275
for r in (0.2, 0.18, 0.16):
    u.turned((-5.45 + krng.uniform(-0.025, 0.025), -1.55, z), [(r * 0.5, 0), (r, 0.09), (r * 1.05, 0.1), (r * 0.9, 0.09), (r * 0.45, 0.015)], CHROME, 14); z += 0.04
for bx, by, bw, bh, yaw in ((-4.9, -1.54, 0.42, 0.24, 8), (-4.42, -1.5, 0.34, 0.3, -17)):
    since = u.mark()
    u.box((bx - bw / 2, by - 0.18, 0.275), (bx + bw / 2, by + 0.18, 0.275 + bh), CARD)
    u.settle(since, (bx, by, 0.275), 0.275, yaw=yaw)
rx0, rx1, ry0, ry1 = -6.66, -6.06, -1.82, -1.34                                    # the roller grill
u.box((rx0, ry0, 0.9), (rx1, ry1, 0.99), STEEL_D)
u.box((rx0 + 0.05, ry0 - 0.006, 0.925), (rx0 + 0.2, ry0, 0.965), BLACK)
for x in (rx0 + 0.09, rx0 + 0.17): u.rod((x, ry0 - 0.006, 0.945), (x, ry0 - 0.02, 0.945), 0.014, KRED)
for x in (rx0, rx1 - 0.025): u.box((x, ry0, 0.99), (x + 0.025, ry1, 1.045), STEEL)
rolls = [ry0 + 0.05 + k * 0.063 for k in range(7)]
for y in rolls: u.rod((rx0 + 0.025, y, 1.015), (rx1 - 0.025, y, 1.015), 0.019, CHROME)
for k in (0, 1, 3, 4):
    y = (rolls[k] + rolls[k + 1]) / 2; s = krng.uniform(-0.05, 0.05)
    u.rod((rx0 + 0.17 + s, y, 1.047), (rx0 + 0.4 + s, y, 1.047), 0.019, SAUSAGE)
    for x in (rx0 + 0.17 + s, rx0 + 0.4 + s): u.ball((x, y, 1.047), 0.019, 0.019, 0.019, SAUSAGE, 1)
for x, y, m, tip in ((-5.88, -1.34, KRED, False), (-5.78, -1.4, KYEL, False), (-5.72, -1.72, KRED, True)):
    since = u.mark()
    u.turned((x, y, 0.9), [(0.036, 0), (0.038, 0.15), (0.015, 0.18), (0.012, 0.2), (0.004, 0.23)], m, 10)
    if tip: u.settle(since, (x, y, 0.9), 0.9, pitch=90, yaw=-38)
since = u.mark()                                                                   # board, knife and open buns
u.box((-5.52, -1.78, 0.9), (-5.06, -1.46, 0.93), HANDLE)
u.settle(since, (-5.3, -1.62, 0.9), 0.9, yaw=-6)
since = u.mark()
u.box((-5.42, -1.68, 0.93), (-5.22, -1.64, 0.933), CHROME)
u.box((-5.22, -1.678, 0.93), (-5.11, -1.648, 0.946), BLACK)
u.settle(since, (-5.25, -1.66, 0.93), 0.93, yaw=27)
for x, y, z, yaw in ((-5.4, -1.54, 0.93, 20), (-5.24, -1.55, 0.93, -35), (-5.62, -1.55, 0.9, 70)):
    since = u.mark()
    u.ball((x, y, z + 0.025), 0.08, 0.04, 0.03, BUN, 2)
    u.settle(since, (x, y, z), z, yaw=yaw)
z = 0.9
for k in range(6):                                                                 # a leaning pile of paper boats
    since = u.mark()
    u.box((-4.95 + k * 0.007, -1.5, z), (-4.73 + k * 0.007, -1.34, z + 0.012), KRED if k % 2 else WHITE)
    u.settle(since, (-4.84, -1.42, z), z, yaw=krng.uniform(-12, 12)); z += 0.012
u.finish("k_island")

# ---------------- popcorn cart in the north west corner ----------------
u = Gear()
x0, x1, y0, y1 = -8.66, -8.1, 0.26, 0.94
for y in (y0 + 0.14, y1 - 0.14):
    pass
for x in (x1 - 0.1,):
    for y, s in ((y0 + 0.02, -1), (y1 - 0.02, 1)):
        ring = [(x + 0.16 * math.cos(math.tau * k / 14), y, 0.17 + 0.16 * math.sin(math.tau * k / 14)) for k in range(15)]
        u.run(ring, 0.016, BLACK, 6)
        for k in range(0, 14, 2): u.rod((x, y, 0.17), ring[k], 0.005, CHROME, 4)
        u.rod((x, y, 0.17), (x, y - s * 0.08, 0.17), 0.012, STEEL_D)
for y in (y0 + 0.1, y1 - 0.1): u.rod((x0 + 0.08, y, 0.0), (x0 + 0.08, y, 0.36), 0.022, KRED)
u.box((x0, y0 + 0.05, 0.34), (x1, y1 - 0.05, 0.9), KRED)
u.box((x1, y0 + 0.1, 0.44), (x1 + 0.008, y1 - 0.1, 0.8), CREAM)
u.box((x1 + 0.008, y0 + 0.13, 0.47), (x1 + 0.012, y1 - 0.13, 0.77), KRED)
for k in range(3): u.box((x1 + 0.012, y0 + 0.2, 0.69 - k * 0.075), (x1 + 0.016, y1 - 0.2, 0.73 - k * 0.075), KYEL)
u.box((x0, y0 + 0.05, 0.9), (x1, y1 - 0.05, 0.93), CHROME)
for x in (x0 + 0.015, x1 - 0.015):
    for y in (y0 + 0.065, y1 - 0.065): u.rod((x, y, 0.93), (x, y, 1.55), 0.015, CHROME)
u.box((x0 - 0.01, y0 + 0.04, 1.55), (x1 + 0.01, y1 - 0.04, 1.63), KRED)
u.box((x0 - 0.012, y0 + 0.038, 1.575), (x1 + 0.012, y1 - 0.038, 1.605), CREAM)
u.turned(((x0 + x1) / 2, (y0 + y1) / 2, 1.63), [(0.2, 0), (0.15, 0.06), (0.05, 0.1)], KRED, 12)
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
u.rod((cx, cy, 1.55), (cx, cy, 1.4), 0.008, STEEL_D)
since = u.mark(); pot(u, cx, cy, 1.28, 0.09, 0.1, STEEL, yaw=90)
u.settle(since, (cx, cy, 1.33), 1.27, roll=26)                                     # the kettle left tipped
for k in range(150):
    dx, dy = krng.uniform(-0.22, 0.22), krng.uniform(-0.23, 0.23)
    heap = max(0.0, 1 - ((dx + 0.07) ** 2 + (dy - 0.06) ** 2) / 0.07)
    u.ball((cx + dx, cy + dy, 0.945 + krng.random() * heap * 0.13), 0.02, 0.018, 0.017, CORN, 1)
for a, b in (((x0 + 0.01, y0 + 0.062), (x1 - 0.01, y0 + 0.064)), ((x0 + 0.01, y1 - 0.064), (x1 - 0.01, y1 - 0.062)),
             ((x1 - 0.016, y0 + 0.07), (x1 - 0.014, y1 - 0.07))):
    u.box((*a, 0.93), (*b, 1.55), GLASS)
for x, y in ((-8.16, 0.12), (-8.28, 0.16), (-8.02, 0.3), (-8.2, 0.22), (-7.97, 0.1)):
    u.ball((x, y, 0.014), 0.018, 0.017, 0.014, CORN, 1)                            # some spilt on the floor
u.finish("k_popcorn")

# ---------------- dry goods rack on the south wall ----------------
u = Gear()
x0, x1, y0, y1 = -8.32, -6.66, -3.58, -3.1
for x in (x0, x1):
    for y in (y0, y1): u.rod((x, y, 0), (x, y, 1.85), 0.016, STEEL_D)
decks = (0.16, 0.66, 1.16, 1.66)
for z in decks:
    for y in (y0, y1): u.rod((x0, y, z), (x1, y, z), 0.012, STEEL_D)
    for k in range(15):
        x = x0 + (x1 - x0) * k / 14
        u.rod((x, y0, z + 0.006), (x, y1, z + 0.006), 0.006, CHROME, 4)
def can(x, y, z, r, h, label, stripe=CREAM, tip=False):
    since = u.mark()
    tin(u, x, y, z, r, h, label, stripe)
    if tip: u.settle(since, (x, y, z + h / 2), z, pitch=90, yaw=krng.uniform(-60, 60), xs=(x0 + 0.03, x1 - 0.03), ys=(y0 + 0.02, y1 - 0.02))
def case(x, z, w, h, yaw, stripe=KRED, flaps=(0, 0), seal=True, d=0.3):
    since = u.mark()
    carton(u, x, -3.5, z, w, d, h, stripe, flaps, seal)
    u.settle(since, (x + w / 2, -3.35, z), z, yaw=yaw)
def sag(x, y, z, sx, sy, sz, yaw, body, tag, roll=0):
    since = u.mark()
    sack(u, x, y, z, sx, sy, sz * 2, SACK, tag, body)
    u.settle(since, (x, y, z + sz), z, yaw=yaw, roll=roll)
def tinjar(x, y, z, r, h, content, lid, yaw=0.0):
    since = u.mark()
    jar(u, x, y, z, r, h, content, lid)
    u.settle(since, (x, y, z + h / 2), z, yaw=yaw)
top = [z + 0.012 for z in decks]
u.box((x0 + 0.02, y0 + 0.02, decks[3] + 0.006), (x1 - 0.02, y1 - 0.02, decks[3] + 0.012), WHITE)   # a liner on the top deck for the small things
sag(-8.0, -3.34, top[0], 0.29, 0.17, 0.22, 7, WHITE, LBL_B); sag(-7.45, -3.36, top[0], 0.25, 0.16, 0.21, -19, CREAM, KRED)
sag(-6.98, -3.34, top[0], 0.2, 0.15, 0.17, 31, WHITE, LBL_G, roll=7)
for i, (x, y, lab, stripe, tip) in enumerate(((-8.2, -3.42, LBL_G, CREAM, False), (-8.05, -3.3, LBL_G, CREAM, False), (-7.9, -3.43, KRED, KYEL, False),
                                             (-7.72, -3.28, KRED, KYEL, False), (-7.52, -3.38, KRED, KYEL, True), (-7.28, -3.3, LBL_B, CREAM, True))):
    can(x, y, top[1], 0.07, 0.19, lab, stripe, tip)
can(-8.19, -3.42, top[1] + 0.19, 0.07, 0.19, LBL_G)
tinjar(-7.07, -3.4, top[1], 0.07, 0.2, PICKLE, LID_GOLD, 12); tinjar(-6.92, -3.3, top[1], 0.07, 0.2, JAM, KRED_D, -20)
tinjar(-6.8, -3.42, top[1], 0.062, 0.17, HONEY, LID_GOLD, 40)
case(-8.26, top[2], 0.38, 0.28, -5, LBL_G, (0, 0), True); case(-7.84, top[2], 0.3, 0.2, 16, KYEL, (0, 0), False)
case(-7.8, top[2] + 0.2, 0.24, 0.14, -22, KRED, (40, 60), False, 0.22)
for i, x in enumerate((-7.4, -7.23, -7.08, -6.82)):
    can(x, -3.34 + krng.uniform(-0.1, 0.1), top[2], 0.055, 0.2 + 0.03 * (i % 2), (KYEL, LBL_B, KYEL, LBL_G)[i], (CREAM, KYEL, KRED, CREAM)[i], i == 3)
for x, n in ((-8.14, 8), (-7.9, 6), (-6.95, 9)):                                   # paper cups up top
    cups(u, x, -3.34 + krng.uniform(-0.03, 0.03), top[3], 0.045 + 0.005 * (n % 2), n, WHITE, KRED)
napkins(u, -7.74, -3.46, top[3], 0.2, 0.22, 26, KRED)
since = u.mark(); napkins(u, -7.74, -3.44, top[3] + 0.195, 0.2, 0.2, 9, KRED)
u.settle(since, (-7.64, -3.34, top[3] + 0.195), top[3] + 0.195, yaw=14)
cruet(u, -7.4, -3.4, top[3], 0.04, 0.28, OILG); squeeze(u, -7.3, -3.28, top[3], 0.04, 0.2, KRED); squeeze(u, -7.2, -3.4, top[3], 0.04, 0.2, KYEL)
u.finish("k_rack")

# ---------------- soda crates, trash can and the mop, east of the staff door ----------------
u = Gear()
def crate(x, y, z, yaw, m, full):
    since = u.mark()
    for dz in (0.0, 0.1, 0.22):
        for lo, hi in (((x - 0.24, y - 0.17), (x + 0.24, y - 0.15)), ((x - 0.24, y + 0.15), (x + 0.24, y + 0.17)),
                       ((x - 0.24, y - 0.15), (x - 0.22, y + 0.15)), ((x + 0.22, y - 0.15), (x + 0.24, y + 0.15))):
            u.box((*lo, z + dz), (*hi, z + dz + 0.04), m)
    for sx in (-0.23, 0.23):
        for sy in (-0.16, 0.16): u.box((x + sx - 0.012, y + sy - 0.012, z), (x + sx + 0.012, y + sy + 0.012, z + 0.26), m)
    u.box((x - 0.23, y - 0.16, z), (x + 0.23, y + 0.16, z + 0.012), m)
    for i in range(4):
        for j in range(3):
            if krng.random() < full:
                u.turned((x - 0.165 + i * 0.11, y - 0.1 + j * 0.1, z + 0.012),
                         [(0.032, 0), (0.033, 0.19), (0.013, 0.26), (0.014, 0.3)], LBL_G, 8)
    u.settle(since, (x, y, z), z, yaw=yaw)
crate(-4.4, -3.38, 0.0, 4, KRED, 0.4)
crate(-4.37, -3.4, 0.262, -11, KYEL, 0.8)
crate(-3.8, -3.36, 0.0, 17, KRED, 0.7)
u.finish("k_crates")

u = Gear()
u.turned((-3.18, -3.32, 0), [(0.22, 0), (0.27, 0.74), (0.285, 0.76), (0.255, 0.76), (0.21, 0.05)], BIN, 18)
u.ball((-3.22, -3.3, 0.62), 0.17, 0.17, 0.12, BLACK, 2)
for x, y, z, r in ((-3.1, -3.36, 0.7, 0.075), (-3.27, -3.22, 0.72, 0.06), (-2.8, -3.18, 0.0, 0.055)):
    u.ball((x, y, z + r), r, r * 0.9, r * 0.85, WHITE, 1)
since = u.mark()                                                                   # its lid, leaning against it
u.turned((-2.93, -3.1, 0.3), [(0.29, 0), (0.28, 0.025), (0.08, 0.05), (0.04, 0.08)], BIN, 18)
u.settle(since, (-2.93, -3.1, 0.3), 0.0, roll=-72, yaw=-35)
u.finish("k_trash")

u = Gear()
u.turned((-2.55, -3.38, 0.06), [(0.15, 0), (0.18, 0.28), (0.19, 0.29), (0.17, 0.29), (0.145, 0.02)], KYEL, 14)
u.turned((-2.55, -3.38, 0.08), [(0.15, 0), (0.16, 0.12)], WATER, 14)
for a in (45, 135, 225, 315):
    x, y = -2.55 + 0.13 * math.cos(math.radians(a)), -3.38 + 0.13 * math.sin(math.radians(a))
    u.ball((x, y, 0.032), 0.032, 0.032, 0.032, BLACK, 1)
    u.rod((x, y, 0.04), (x, y, 0.075), 0.01, STEEL_D)
u.rod((-2.56, -3.36, 0.14), (-2.42, -3.6, 1.45), 0.016, HANDLE)                    # mop stood in it, against the wall
for k in range(18):
    a = math.tau * k / 18
    u.rod((-2.56, -3.36, 0.24), (-2.56 + 0.11 * math.cos(a), -3.36 + 0.11 * math.sin(a), 0.12 + 0.03 * (k % 3)), 0.012, MOPHEAD, 4)
u.finish("k_mop")
