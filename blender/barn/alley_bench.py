"""The restoration bench on the guard post's east wall, to the guard's right: bowling balls at the north end (spinner,
finger-hole drill, polish and pads), pins at the south end (turning jig, pins at three stages, paint and filler), tools on
a pegboard above. Run from inside alley_blockout.py after alley_desk.py (uses Gear, mat, P, wx-free sketch maths, BALLS,
STEEL, DARKSTEEL, RUBBER, PINWHITE, PINRED, COPPER). It faces west, toward the chair."""
import random

def btone(name, r, g, b): return mat("bench_" + name, tuple(((c / 255) ** 2.2) for c in (r, g, b)))
BTOP = btone("top", 156, 112, 68); BLEG = btone("frame", 74, 80, 84); BPEG = btone("pegboard", 166, 134, 94)
BRED = btone("red", 172, 36, 32); BBLUE = btone("blue", 48, 92, 168); BYEL = btone("yellow", 224, 176, 46)
BGRN = btone("green", 66, 128, 84); BCLOTH = btone("cloth", 222, 214, 190); BMAPLE = btone("maple", 198, 156, 100)
BHAND = btone("handle", 128, 76, 40); BBLK = btone("black", 28, 28, 30); BPUTTY = btone("putty", 214, 190, 150)
BCARD = btone("card", 154, 116, 76); BTIN = btone("tin", 168, 170, 172)
brng = random.Random(1982)

X1 = P(666, 0).x - T / 2 - 0.015          # the wall's face
X0 = X1 - 0.74
Y0, Y1 = P(0, 488).y, P(0, 417).y         # south and north ends
TOP = 0.92
R_BALL = 0.109

def ball(u, c, m, holes=True, face=(-0.6, -0.2, 0.75)):
    u.ball(c, R_BALL, R_BALL, R_BALL, m, 3)
    if not holes: return
    n = Vector(face).normalized(); a = n.orthogonal().normalized(); b = n.cross(a)
    for du, dv in ((0.0, 0.03), (-0.022, -0.016), (0.022, -0.016)):       # thumb and two fingers
        d = (n * R_BALL + a * du + b * dv).normalized()
        u.ball(Vector(c) + d * (R_BALL - 0.006), 0.012, 0.012, 0.012, BBLK, 1)

PIN = [(0.033, 0.0), (0.046, 0.025), (0.06, 0.075), (0.062, 0.11), (0.055, 0.155), (0.038, 0.205), (0.027, 0.238),
       (0.025, 0.255), (0.0255, 0.267), (0.027, 0.28), (0.031, 0.3), (0.0345, 0.33), (0.031, 0.358), (0.019, 0.375),
       (0.006, 0.381)]

def pin(u, c, body, bands=None):
    u.turned(c, PIN, body, 14)
    if bands:
        for lo, hi in ((6, 7), (8, 9)):
            u.turned(c, [(PIN[lo][0] + 0.0015, PIN[lo][1]), (PIN[hi][0] + 0.0015, PIN[hi][1])], bands, 14)

# ---------------- the bench itself ----------------
u = Gear()
for y in (Y0 + 0.05, (Y0 + Y1) / 2, Y1 - 0.05):
    for x in (X0 + 0.05, X1 - 0.05): u.box((x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, TOP - 0.07), BLEG)
    u.box((X0 + 0.05, y - 0.015, 0.2), (X1 - 0.05, y + 0.015, 0.24), BLEG)
u.box((X0, Y0, TOP - 0.07), (X1, Y1, TOP), BTOP)
u.box((X0 - 0.006, Y0, TOP - 0.07), (X0, Y1, TOP - 0.052), BLEG)                  # a steel edge
u.box((X0 + 0.04, Y0 + 0.04, 0.24), (X1 - 0.03, Y1 - 0.04, 0.27), BTOP)          # the lower shelf
u.box((X1 - 0.025, Y0, TOP), (X1, Y1, TOP + 0.09), BTOP)                          # the back lip
u.finish("bench_frame")

# ---------------- balls: the spinner, the drill, balls waiting ----------------
u = Gear()
cx, cy = X0 + 0.32, Y1 - 0.82                                                     # the spinner: a tub, a ball being polished
u.box((cx - 0.17, cy - 0.17, TOP), (cx + 0.17, cy + 0.17, TOP + 0.055), BBLK)
u.turned((cx, cy, TOP + 0.055), [(0.15, 0), (0.17, 0.03), (0.175, 0.14), (0.185, 0.15), (0.185, 0.162), (0.16, 0.162),
                                 (0.115, 0.075), (0.05, 0.07)], BRED, 20)
ball(u, (cx, cy, TOP + 0.227), BALLS[1])
u.ball((cx - 0.171, cy, TOP + 0.11), 0.008, 0.02, 0.02, BYEL, 1)                  # the switch
u.run([(cx + 0.16, cy + 0.05, TOP + 0.07), (X1 - 0.06, cy + 0.12, TOP + 0.01), (X1 - 0.035, cy + 0.12, TOP + 0.09)], 0.008, BBLK, 5)

dx, dy = X0 + 0.40, Y1 - 0.25                                                     # the finger-hole drill
u.box((dx - 0.17, dy - 0.15, TOP), (dx + 0.28, dy + 0.15, TOP + 0.035), DARKSTEEL)
u.rod((dx + 0.2, dy, TOP + 0.03), (dx + 0.2, dy, TOP + 0.8), 0.028, STEEL, 12)
u.box((dx - 0.05, dy - 0.07, TOP + 0.66), (dx + 0.25, dy + 0.07, TOP + 0.8), BGRN)
u.turned((dx + 0.2, dy, TOP + 0.8), [(0.05, 0), (0.05, 0.05), (0.02, 0.07)], BBLK, 12)
u.rod((dx, dy, TOP + 0.66), (dx, dy, TOP + 0.56), 0.022, STEEL, 12)               # chuck and bit
u.rod((dx, dy, TOP + 0.56), (dx, dy, TOP + 0.42), 0.011, BTIN, 8)
u.rod((dx + 0.1, dy - 0.07, TOP + 0.73), (dx + 0.1, dy - 0.16, TOP + 0.73), 0.012, STEEL)
for a in (0.4, 2.5, 4.6):                                                         # the feed wheel
    end = (dx + 0.1 + 0.11 * math.cos(a), dy - 0.15, TOP + 0.73 + 0.11 * math.sin(a))
    u.rod((dx + 0.1, dy - 0.15, TOP + 0.73), end, 0.008, STEEL, 6); u.ball(end, 0.018, 0.018, 0.018, BBLK, 1)
u.turned((dx, dy, TOP + 0.035), [(0.1, 0), (0.095, 0.045), (0.075, 0.06), (0.06, 0.035)], BLEG, 18)    # the ball jig
ball(u, (dx, dy, TOP + 0.173), BALLS[4], face=(0.0, 0.0, 1.0))

for x, y, m in ((X0 + 0.17, Y1 - 0.52, BALLS[0]), (X0 + 0.52, Y1 - 0.5, BALLS[3])):   # two waiting on rings
    u.turned((x, y, TOP), [(0.075, 0), (0.078, 0.02), (0.058, 0.026), (0.05, 0.006)], RUBBER, 16)
    ball(u, (x, y, TOP + 0.115), m)

for k, (y, m, cap) in enumerate(((Y1 - 0.6, BYEL, BBLK), (Y1 - 0.72, BBLUE, PINWHITE), (Y1 - 0.98, PINWHITE, BRED), (Y1 - 1.07, BGRN, BBLK))):
    x = X1 - 0.11 - 0.02 * (k % 2)                                                # polish and cleaner
    h = 0.17 + 0.025 * (k % 3)
    u.turned((x, y, TOP), [(0.036, 0), (0.038, h * 0.75), (0.016, h * 0.9), (0.016, h)], m, 12)
    u.turned((x, y, TOP + h), [(0.019, 0), (0.019, 0.025)], cap, 10)
    u.turned((x, y, TOP + h * 0.22), [(0.0395, 0), (0.0395, h * 0.32)], BCLOTH, 12)
for k, m in enumerate((BGRN, BBLUE, BYEL, BRED, BCLOTH)):                          # sanding pads, coarse to fine
    u.turned((X0 + 0.13 + 0.007 * (k % 2), Y1 - 0.98, TOP + 0.018 * k), [(0.07, 0), (0.07, 0.016)], m, 16)
since = u.mark()
u.ball((X0 + 0.3, Y1 - 1.1, TOP + 0.02), 0.11, 0.085, 0.016, BCLOTH, 2)             # the rag
u.settle(since, (X0 + 0.3, Y1 - 1.1, TOP), TOP, yaw=28)
u.finish("bench_balls")

# ---------------- pins: turned on a jig, stripped, primed, banded ----------------
u = Gear()
jx, jy = X0 + 0.26, Y0 + 0.72                                                      # the jig: a pin held between two centres
u.box((jx - 0.08, jy - 0.32, TOP), (jx + 0.08, jy + 0.32, TOP + 0.03), DARKSTEEL)
for s in (-1, 1):
    u.box((jx - 0.045, jy + s * 0.24 - 0.025, TOP + 0.03), (jx + 0.045, jy + s * 0.24 + 0.025, TOP + 0.17), BGRN)
    u.rod((jx, jy + s * 0.215, TOP + 0.135), (jx, jy + s * 0.185, TOP + 0.135), 0.016, STEEL, 10)
since = u.mark()
pin(u, (jx, jy - 0.19, TOP + 0.072), PINWHITE, PINRED)
u.settle(since, (jx, jy, TOP + 0.135), TOP + 0.073, roll=-90)
u.rod((jx, jy - 0.265, TOP + 0.135), (jx, jy - 0.31, TOP + 0.135), 0.012, STEEL)      # the crank
u.rod((jx, jy - 0.31, TOP + 0.135), (jx, jy - 0.31, TOP + 0.06), 0.009, STEEL)
u.rod((jx, jy - 0.31, TOP + 0.06), (jx, jy - 0.36, TOP + 0.06), 0.014, BHAND)

pin(u, (X0 + 0.5, Y0 + 0.98, TOP), BMAPLE)                                          # stripped to the wood
pin(u, (X0 + 0.54, Y0 + 0.78, TOP), PINWHITE)                                       # primed
pin(u, (X0 + 0.5, Y0 + 0.57, TOP), PINWHITE, PINRED)                                # done
since = u.mark()
pin(u, (X0 + 0.17, Y0 + 0.2, TOP), BMAPLE)                                          # one lying by the sandpaper
u.settle(since, (X0 + 0.17, Y0 + 0.2, TOP + 0.19), TOP, roll=-90, yaw=38, xs=(X0 + 0.03, X1 - 0.1), ys=(Y0 + 0.03, Y0 + 0.5))
for k, yaw in enumerate((14, -9, 31)):                                              # sandpaper sheets
    since = u.mark()
    x, y = X0 + 0.38, Y0 + 0.2
    u.box((x - 0.07, y - 0.055, TOP + 0.002 * k), (x + 0.07, y + 0.055, TOP + 0.002 * k + 0.0018), BCARD if k % 2 else BHAND)
    u.settle(since, (x, y, TOP), TOP + 0.002 * k, yaw=yaw)

for y, m in ((Y0 + 0.14, PINWHITE), (Y0 + 0.34, BRED)):                              # two open tins of paint
    x = X1 - 0.13
    u.turned((x, y, TOP), [(0.068, 0), (0.068, 0.13), (0.074, 0.134), (0.062, 0.136), (0.06, 0.118)], BTIN, 18)
    u.turned((x, y, TOP + 0.118), [(0.06, 0), (0.001, 0.002)], m, 18)
    u.turned((x, y, TOP + 0.03), [(0.0695, 0), (0.0695, 0.07)], BCLOTH, 18)
    u.run([(x - 0.01, y - 0.071, TOP + 0.134), (x - 0.01, y - 0.05, TOP + 0.137)], 0.008, m, 5)       # a drip
x, y = X1 - 0.13, Y0 + 0.34                                                          # a brush laid across the red one
u.rod((x - 0.12, y, TOP + 0.143), (x + 0.01, y, TOP + 0.143), 0.008, BHAND)
u.box((x + 0.01, y - 0.018, TOP + 0.136), (x + 0.045, y + 0.018, TOP + 0.15), BTIN)
u.box((x + 0.045, y - 0.017, TOP + 0.137), (x + 0.085, y + 0.017, TOP + 0.147), BRED)

gx, gy = X1 - 0.2, Y0 + 1.16                                                         # spray gun standing on its cup
u.turned((gx, gy, TOP), [(0.042, 0), (0.046, 0.085), (0.02, 0.1)], BTIN, 14)
u.rod((gx, gy, TOP + 0.1), (gx, gy, TOP + 0.14), 0.016, DARKSTEEL)
u.rod((gx - 0.075, gy, TOP + 0.145), (gx + 0.05, gy, TOP + 0.145), 0.025, BTIN, 12)
u.rod((gx - 0.098, gy, TOP + 0.145), (gx - 0.075, gy, TOP + 0.145), 0.032, DARKSTEEL, 12)
u.rod((gx + 0.03, gy, TOP + 0.13), (gx + 0.085, gy, TOP + 0.04), 0.016, BBLK)
u.run([(gx + 0.085, gy, TOP + 0.04), (X1 - 0.05, gy + 0.05, TOP + 0.008), (X1 - 0.045, gy + 0.16, TOP + 0.008)], 0.007, BBLK, 5)

fx, fy = X0 + 0.14, Y0 + 1.17                                                        # a tub of filler and its knife
u.turned((fx, fy, TOP), [(0.055, 0), (0.062, 0.07), (0.067, 0.072), (0.055, 0.074), (0.053, 0.055)], BBLUE, 16)
u.turned((fx, fy, TOP + 0.055), [(0.053, 0), (0.03, 0.012), (0.001, 0.014)], BPUTTY, 16)
u.rod((fx + 0.09, fy - 0.08, TOP + 0.012), (fx + 0.09, fy + 0.01, TOP + 0.012), 0.012, BHAND)
u.box((fx + 0.07, fy + 0.01, TOP), (fx + 0.11, fy + 0.085, TOP + 0.003), STEEL)
for k, y in enumerate((Y0 + 0.5, Y0 + 0.62)):                                        # rolls of neck-stripe tape
    u.turned((X1 - 0.1, y, TOP), [(0.045, 0), (0.045, 0.024), (0.02, 0.024), (0.02, 0)], PINRED if k == 0 else BCLOTH, 18)
u.finish("bench_pins")

# ---------------- under the bench: old pins in a crate, balls in a tray ----------------
u = Gear()
bx, by, z = (X0 + X1) / 2, Y0 + 0.5, 0.27
u.box((bx - 0.25, by - 0.3, z), (bx + 0.25, by + 0.3, z + 0.02), BMAPLE)
for xa, ya, xb, yb in ((-0.25, -0.3, 0.25, -0.28), (-0.25, 0.28, 0.25, 0.3), (-0.25, -0.28, -0.23, 0.28), (0.23, -0.28, 0.25, 0.28)):
    u.box((bx + xa, by + ya, z + 0.02), (bx + xb, by + yb, z + 0.19), BMAPLE)
for i, x in enumerate((-0.14, 0.0, 0.14)):                                          # standing, some chipped bare
    for j, y in enumerate((-0.17, 0.0, 0.17)):
        if (i, j) == (2, 0): continue
        worn = (i + 2 * j) % 4 == 1
        pin(u, (bx + x + brng.uniform(-0.012, 0.012), by + y + brng.uniform(-0.012, 0.012), z + 0.02),
            BMAPLE if worn else PINWHITE, None if worn else PINRED)
ty = Y1 - 0.55
u.box((bx - 0.17, ty - 0.45, z), (bx + 0.17, ty + 0.45, z + 0.015), BLEG)
for x in (bx - 0.17, bx + 0.155): u.box((x, ty - 0.45, z + 0.015), (x + 0.015, ty + 0.45, z + 0.07), BLEG)
for k, m in enumerate((BALLS[2], BALLS[5], BALLS[1])):
    ball(u, (bx + brng.uniform(-0.02, 0.02), ty - 0.27 + k * 0.26, z + 0.015 + R_BALL), m, face=(-1.0, brng.uniform(-0.4, 0.4), 0.3))
u.finish("bench_under")

# ---------------- the pegboard and its tools ----------------
u = Gear()
ya, yb, za, zb = Y0 + 0.1, Y1 - 0.5, 1.16, 2.02
face = X1 - 0.02
u.box((face, ya, za), (X1 + 0.012, yb, zb), BPEG)
for y0, y1 in ((ya - 0.025, ya), (yb, yb + 0.025)): u.box((face - 0.008, y0, za - 0.025), (X1 + 0.012, y1, zb + 0.025), BLEG)
for z0, z1 in ((za - 0.025, za), (zb, zb + 0.025)): u.box((face - 0.008, ya, z0), (X1 + 0.012, yb, z1), BLEG)
for i in range(int((yb - ya - 0.08) / 0.1) + 1):
    for j in range(8): u.box((face - 0.002, ya + 0.04 + i * 0.1, za + 0.06 + j * 0.105), (face, ya + 0.054 + i * 0.1, za + 0.074 + j * 0.105), BBLK)
f = face - 0.022

def peg(y, z): u.rod((face, y, z), (f - 0.02, y, z), 0.006, DARKSTEEL, 5)

y = ya + 0.1                                                                         # files
for k, ln in enumerate((0.3, 0.26, 0.22)):
    peg(y, 1.9)
    u.rod((f, y, 1.9), (f, y, 1.8), 0.017, BHAND); u.box((f - 0.004, y - 0.011, 1.8 - ln), (f + 0.004, y + 0.011, 1.8), DARKSTEEL)
    y += 0.07
for k, w in enumerate((0.035, 0.055, 0.08)):                                          # putty knives
    y = ya + 0.36 + k * 0.1
    peg(y, 1.89)
    u.rod((f, y, 1.9), (f, y, 1.77), 0.015, BBLK); u.box((f - 0.003, y - w / 2, 1.65), (f + 0.003, y + w / 2, 1.77), STEEL)
for k, (w, m) in enumerate(((0.03, BRED), (0.045, PINWHITE), (0.065, BCLOTH))):        # paint brushes
    y = ya + 0.72 + k * 0.095
    peg(y, 1.9)
    u.rod((f, y, 1.91), (f, y, 1.76), 0.01, BHAND); u.box((f - 0.008, y - w / 2, 1.72), (f + 0.008, y + w / 2, 1.76), BTIN)
    u.box((f - 0.007, y - w / 2 + 0.003, 1.65), (f + 0.007, y + w / 2 - 0.003, 1.72), m)
y = ya + 1.1                                                                         # outside calipers, for a pin's belly
peg(y, 1.9)
u.turned((f, y, 1.885), [(0.014, 0), (0.014, 0.03)], BTIN, 10)
for s in (-1, 1):
    u.run([(f, y, 1.9), (f, y + s * 0.09, 1.79), (f, y + s * 0.085, 1.68), (f, y + s * 0.02, 1.62)], 0.008, STEEL)
y = ya + 1.34                                                                        # tape on a peg
for k, (z, m) in enumerate(((1.82, PINRED), (1.82, BYEL))):
    hy_ = y + k * 0.14
    peg(hy_, z + 0.035)
    u.run([(f, hy_ + 0.052 * math.cos(math.tau * i / 16), z + 0.052 * math.sin(math.tau * i / 16)) for i in range(17)], 0.016, m)
for k, (m, y) in enumerate(((BGRN, ya + 0.14), (BBLUE, ya + 0.32), (BYEL, ya + 0.5))):   # hand sanding blocks on a rail
    u.box((f - 0.04, y - 0.065, 1.34), (face, y + 0.065, 1.4), BMAPLE)
    u.box((f - 0.044, y - 0.067, 1.325), (face, y + 0.067, 1.34), m)
for k in range(5):                                                                   # drill bits in a block, big to small
    y = ya + 0.74 + k * 0.065
    peg(y, 1.5)
    u.rod((f, y, 1.5), (f, y, 1.42 - 0.012 * (4 - k)), 0.007, DARKSTEEL)
    u.rod((f, y, 1.42 - 0.012 * (4 - k)), (f, y, 1.28), 0.021 - 0.0028 * k, BTIN, 10)
y = ya + 1.25                                                                        # a hand polisher hung by its loop
peg(y, 1.55)
u.rod((f - 0.03, y, 1.52), (f - 0.03, y, 1.38), 0.032, BRED, 12)
u.rod((f - 0.03, y, 1.38), (f - 0.03, y, 1.34), 0.062, DARKSTEEL, 16)
u.rod((f - 0.03, y, 1.34), (f - 0.03, y, 1.31), 0.06, BCLOTH, 16)
u.finish("bench_pegboard")

made = [o for o in sc.collection.objects if o.name.startswith("al_bench_")]
print("bench triangles", sum(len(p.vertices) - 2 for o in made for p in o.data.polygons))
