"""Eighties prizes for the prize shelf behind the counter: a boom box, a pocket cassette player, a scrambled magic cube, an
LCD handheld, a memory game, a yo-yo, a slinky, a lava lamp, wild-haired dolls, a tin robot, a slide viewer, a gumball
machine, neon shades, cassettes, a ray gun, a flying disc, a kaleidoscope, a magic screen, pinback buttons and a jar of
bouncy balls. Run from inside alley_shelves.py after prize_shelf's helpers (uses Unit, tone, math, Vector). Each takes
the Unit u and p = (x, y, z) of the middle of its footprint on the board; it faces +x and is at most 0.3 m tall and
0.24 m deep."""

def pt(name, r, g, b): return tone("p_" + name, r, g, b)
P_BLACK, P_DARK, P_GREY, P_SILVER = pt("black", 24, 24, 28), pt("dark", 52, 54, 60), pt("grey", 140, 144, 150), pt("silver", 200, 204, 210)
P_WHITE, P_CREAM, P_RED, P_ORANGE = pt("white", 236, 232, 220), pt("cream", 226, 214, 178), pt("red", 204, 38, 44), pt("orange", 236, 120, 34)
P_YELLOW, P_GREEN, P_TEAL, P_BLUE = pt("yellow", 242, 198, 48), pt("green", 52, 170, 84), pt("teal", 36, 150, 156), pt("blue", 44, 96, 190)
P_PINK, P_PURPLE, P_SKIN, P_BROWN = pt("pink", 236, 96, 154), pt("purple", 126, 70, 170), pt("skin", 238, 190, 150), pt("brown", 110, 70, 40)
P_LCD, P_LAVA, P_NEON, P_GLASS = pt("lcd", 150, 172, 120), pt("lava", 255, 110, 40), pt("neon", 120, 255, 90), GLASS
CUBE = [P_RED, P_ORANGE, P_BLUE, P_GREEN, P_WHITE, P_YELLOW]

def pile(u, c, floor, r, n, reach, cols, rnd):
    """n balls of radius r dropped one at a time into a round container about c, each coming to rest on the floor or on the
    balls already there."""
    placed = []
    for _ in range(n):
        best = None
        for _try in range(60):                                                      # of sixty tries it keeps the lowest landing
            a, d = rnd.uniform(0, math.tau), reach * math.sqrt(rnd.random())
            px, py = c[0] + d * math.cos(a), c[1] + d * math.sin(a)
            z = floor + r
            for qx, qy, qz in placed:
                dd = math.hypot(px - qx, py - qy)
                if dd < 2 * r: z = max(z, qz + math.sqrt(4 * r * r - dd * dd))
            if best is None or z < best[2] - 1e-6: best = (px, py, z)
        placed.append(best)
        u.ball(best, r, r, r, rnd.choice(cols), 1)

def disc(u, c, r, thick, m, seg=14):
    """A round plate facing +x."""
    u.rod(Vector(c), Vector(c) + Vector((thick, 0, 0)), r, m, seg)

def face4(u, pts, m, facing):
    """One flat face through four points, turned to face the way `facing` points."""
    f = u.bm.faces.new([u.bm.verts.new(p) for p in pts])
    f.material_index = u.slot(m); f.smooth = False
    f.normal_update()
    if f.normal.dot(Vector(facing)) < 0: f.normal_flip()

def boom_box(u, p, body=P_DARK):
    x, y, z = p; W, D, H = 0.36, 0.12, 0.2; fx = x + D / 2
    for s in (-1, 1): u.box((x - 0.04, y + s * 0.14 - 0.02, z), (x + 0.04, y + s * 0.14 + 0.02, z + 0.012), P_BLACK)
    u.box((x - D / 2, y - W / 2, z + 0.012), (fx, y + W / 2, z + H), body)
    for s in (-1, 1):                                                              # two speakers
        c = (fx, y + s * 0.115, z + 0.1)
        disc(u, c, 0.068, 0.004, P_SILVER, 16); disc(u, (c[0] + 0.003, c[1], c[2]), 0.054, 0.006, P_BLACK, 16)
        disc(u, (c[0] + 0.007, c[1], c[2]), 0.022, 0.008, P_GREY, 12)
    u.box((fx, y - 0.05, z + 0.118), (fx + 0.003, y + 0.05, z + 0.168), P_BLACK)       # the cassette window
    for s in (-1, 1): disc(u, (fx + 0.003, y + s * 0.026, z + 0.143), 0.011, 0.002, P_WHITE, 10)
    u.box((fx + 0.003, y - 0.05, z + 0.139), (fx + 0.0045, y + 0.05, z + 0.147), P_BROWN)
    u.box((fx, y - 0.05, z + 0.172), (fx + 0.003, y + 0.05, z + 0.19), P_CREAM)          # the tuner strip and its needle
    u.box((fx + 0.003, y + 0.012, z + 0.172), (fx + 0.0045, y + 0.016, z + 0.19), P_RED)
    for i in range(6):
        u.box((fx, y - 0.05 + i * 0.0185, z + 0.04), (fx + 0.007, y - 0.05 + i * 0.0185 + 0.015, z + 0.07), P_RED if i == 5 else P_SILVER)
    top = z + H
    u.rod((x - D / 2 + 0.02, y + W / 2 - 0.025, top), (x - 0.01, y + 0.17, top + 0.09), 0.004, P_SILVER, 5)   # the aerial
    u.ball((x - 0.01, y + 0.17, top + 0.095), 0.008, 0.008, 0.008, P_SILVER, 1)
    arc = [(x, y - 0.12 + 0.24 * k / 8, top + 0.04 * math.sin(math.pi * k / 8)) for k in range(9)]                 # the carry handle
    u.run(arc, 0.007, P_SILVER, 5)

def walkman(u, p, body=P_BLUE):
    x, y, z = p; W, D, H = 0.11, 0.04, 0.115; fx = x + D / 2
    u.box((x - D / 2, y - W / 2, z), (fx, y + W / 2, z + H), body)
    u.box((fx, y - 0.047, z + 0.038), (fx + 0.002, y + 0.047, z + 0.11), P_SILVER)
    u.box((fx + 0.002, y - 0.036, z + 0.064), (fx + 0.0035, y + 0.036, z + 0.1), P_BLACK)
    for s in (-1, 1): disc(u, (fx + 0.0035, y + s * 0.016, z + 0.082), 0.009, 0.001, P_WHITE, 10)
    for i in range(4): u.box((fx, y - 0.04 + i * 0.022, z + 0.012), (fx + 0.006, y - 0.04 + i * 0.022 + 0.017, z + 0.03), P_RED if i == 3 else P_GREY)
    band = [(x - 0.05, y + 0.075 * math.cos(math.pi * k / 8), z + 0.03 + 0.09 * math.sin(math.pi * k / 8)) for k in range(9)]
    u.run(band, 0.004, P_BLACK, 5)                                                 # headphones standing behind it
    for s in (-1, 1): u.rod((x - 0.05, y + s * 0.075 - s * 0.003, z + 0.03), (x - 0.05, y + s * 0.075 + s * 0.016, z + 0.03), 0.03, P_BLACK, 10)

def magic_cube(u, p, rnd, size=0.058):
    x, y, z = p; s = size; c = Vector((x, y, z + s / 2))
    u.box((x - s / 2, y - s / 2, z), (x + s / 2, y + s / 2, z + s), P_BLACK)
    h = s / 6 - 0.0015
    for n, a, b, solid in ((Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), 0), (Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), 1),
                           (Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), 2), (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), 3),
                           (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0)), 4), (Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 1, 0)), 5)):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                m = CUBE[solid] if rnd.random() < 0.3 else rnd.choice(CUBE)
                mid = c + n * (s / 2 + 0.0006) + a * (i * s / 3) + b * (j * s / 3)
                face4(u, [mid - a * h - b * h, mid + a * h - b * h, mid + a * h + b * h, mid - a * h + b * h], m, n)

def handheld(u, p, body=P_YELLOW):
    x, y, z = p; W, D, H = 0.095, 0.026, 0.14; fx = x + D / 2
    u.box((x - D / 2, y - W / 2, z), (fx, y + W / 2, z + H), body)
    u.box((fx, y - 0.038, z + 0.082), (fx + 0.002, y + 0.038, z + 0.13), P_DARK)
    u.box((fx + 0.002, y - 0.03, z + 0.09), (fx + 0.0032, y + 0.03, z + 0.122), P_LCD)
    u.box((fx, y - 0.032, z + 0.04), (fx + 0.004, y - 0.008, z + 0.048), P_BLACK); u.box((fx, y - 0.024, z + 0.032), (fx + 0.004, y - 0.016, z + 0.056), P_BLACK)
    disc(u, (fx, y + 0.022, z + 0.052), 0.0085, 0.005, P_RED, 10); disc(u, (fx, y + 0.038, z + 0.036), 0.0085, 0.005, P_RED, 10)
    for i in range(3): u.box((fx, y - 0.03 + i * 0.012, z + 0.012), (fx + 0.002, y - 0.022 + i * 0.012, z + 0.02), P_GREY)

def memory_game(u, p):
    """A round electronic game with four coloured pads."""
    x, y, z = p
    u.turned((x, y, z), [(0.098, 0), (0.1, 0.008), (0.1, 0.034), (0.088, 0.044), (0.03, 0.046)], P_BLACK, 20)
    for q, m in enumerate((P_GREEN, P_RED, P_YELLOW, P_BLUE)):
        a0, a1 = math.radians(q * 90 + 5), math.radians(q * 90 + 85)
        for r0, r1 in ((0.034, 0.06), (0.06, 0.087)):
            for k in range(4):
                u0, u1 = a0 + (a1 - a0) * k / 4, a0 + (a1 - a0) * (k + 1) / 4
                face4(u, [(x + r0 * math.cos(u0), y + r0 * math.sin(u0), z + 0.0456), (x + r1 * math.cos(u0), y + r1 * math.sin(u0), z + 0.0456),
                         (x + r1 * math.cos(u1), y + r1 * math.sin(u1), z + 0.0456), (x + r0 * math.cos(u1), y + r0 * math.sin(u1), z + 0.0456)], m, (0, 0, 1))
    u.turned((x, y, z + 0.044), [(0.03, 0), (0.026, 0.008), (0.012, 0.011)], P_DARK, 14)

def yoyo(u, p, body=P_RED):
    x, y, z = p
    u.turned((x, y, z), [(0.008, 0), (0.03, 0.002), (0.038, 0.008), (0.036, 0.018), (0.012, 0.02), (0.036, 0.022), (0.038, 0.032), (0.03, 0.038), (0.008, 0.04)], body, 16)
    u.turned((x, y, z + 0.0175), [(0.037, 0), (0.037, 0.005)], P_WHITE, 16)
    ring = [(x + 0.075 + 0.016 * math.cos(math.tau * k / 8), y + 0.012 + 0.016 * math.sin(math.tau * k / 8), z + 0.002) for k in range(9)]
    u.run(ring, 0.0016, P_WHITE, 4)
    u.rod((x + 0.036, y, z + 0.02), (x + 0.06, y + 0.012, z + 0.004), 0.0016, P_WHITE, 4)

def slinky(u, p, body=P_PINK, coils=12):
    x, y, z = p
    prof = [(0.046, 0.0)]
    for k in range(coils): prof += [(0.054, k * 0.0105 + 0.003), (0.046, k * 0.0105 + 0.0085)]
    u.turned((x, y, z), prof, body, 14)

def lava_lamp(u, p):
    x, y, z = p
    u.turned((x, y, z), [(0.055, 0), (0.058, 0.012), (0.045, 0.05), (0.03, 0.075), (0.04, 0.08)], P_SILVER, 14)
    u.turned((x, y, z + 0.078), [(0.03, 0), (0.04, 0.05), (0.036, 0.13), (0.024, 0.185)], P_LAVA, 12)
    u.turned((x, y, z + 0.078), [(0.034, 0), (0.046, 0.05), (0.041, 0.13), (0.029, 0.19), (0.02, 0.205)], P_GLASS, 14)
    for dz, r in ((0.05, 0.022), (0.11, 0.017), (0.15, 0.014)): u.ball((x + 0.004, y, z + 0.078 + dz), r, r, r * 1.2, P_YELLOW, 1)
    u.turned((x, y, z + 0.28), [(0.02, 0), (0.022, 0.012), (0.01, 0.025)], P_SILVER, 10)

def wild_doll(u, p, hair, outfit=P_TEAL):
    """A little doll with a tall tuft of coloured hair and a jewel in its belly."""
    x, y, z = p
    for s in (-1, 1): u.ball((x + 0.012, y + s * 0.022, z + 0.014), 0.024, 0.016, 0.014, P_SKIN, 1)
    u.ball((x, y, z + 0.05), 0.03, 0.032, 0.044, outfit, 1)
    u.ball((x + 0.027, y, z + 0.052), 0.007, 0.007, 0.007, hair, 1)
    for s in (-1, 1): u.ball((x + 0.01, y + s * 0.036, z + 0.062), 0.011, 0.011, 0.022, P_SKIN, 1)
    u.ball((x, y, z + 0.108), 0.034, 0.034, 0.034, P_SKIN, 2)
    u.turned((x, y, z + 0.115), [(0.03, -0.02), (0.046, 0.015), (0.044, 0.06), (0.03, 0.1), (0.012, 0.132), (0.0, 0.148)], hair, 10)
    for s in (-1, 1):
        u.ball((x + 0.03, y + s * 0.014, z + 0.114), 0.008, 0.008, 0.01, P_WHITE, 1); u.ball((x + 0.037, y + s * 0.014, z + 0.114), 0.004, 0.004, 0.005, P_BLACK, 1)
    u.ball((x + 0.036, y, z + 0.104), 0.006, 0.006, 0.005, P_PINK, 1)

def tin_robot(u, p, body=P_SILVER, accent=P_RED):
    x, y, z = p; fx = x + 0.03
    for s in (-1, 1): u.box((x - 0.025, y + s * 0.028 - 0.016, z), (x + 0.03, y + s * 0.028 + 0.016, z + 0.045), accent)
    u.box((x - 0.03, y - 0.048, z + 0.045), (fx, y + 0.048, z + 0.125), body)
    for i, c in enumerate((P_YELLOW, P_BLUE, P_RED)): disc(u, (fx, y - 0.026 + i * 0.026, z + 0.1), 0.009, 0.004, c, 10)
    for i in range(4): u.box((fx, y - 0.03, z + 0.056 + i * 0.008), (fx + 0.002, y + 0.03, z + 0.059 + i * 0.008), P_DARK)
    u.box((x - 0.025, y - 0.03, z + 0.125), (x + 0.025, y + 0.03, z + 0.17), body)
    for s in (-1, 1): disc(u, (x + 0.025, y + s * 0.013, z + 0.152), 0.008, 0.003, P_YELLOW, 10)
    u.box((x + 0.025, y - 0.014, z + 0.134), (x + 0.027, y + 0.014, z + 0.139), P_DARK)
    u.rod((x, y, z + 0.17), (x, y, z + 0.198), 0.002, P_GREY, 5); u.ball((x, y, z + 0.2), 0.006, 0.006, 0.006, accent, 1)
    for s in (-1, 1):
        u.rod((x, y + s * 0.048, z + 0.112), (x + 0.03, y + s * 0.078, z + 0.074), 0.009, accent, 6)
        u.ball((x + 0.034, y + s * 0.08, z + 0.07), 0.012, 0.012, 0.012, P_GREY, 1)
    u.rod((x - 0.03, y, z + 0.1), (x - 0.045, y, z + 0.1), 0.003, P_GREY, 5); u.box((x - 0.05, y - 0.01, z + 0.094), (x - 0.046, y + 0.01, z + 0.106), P_GREY)

def slide_viewer(u, p):
    """A red toy slide viewer with a reel standing in its slot."""
    x, y, z = p; W, D, H = 0.15, 0.09, 0.1; fx = x + D / 2
    u.box((x - D / 2, y - W / 2, z), (fx, y + W / 2, z + H), P_RED)
    u.box((x - 0.035, y - 0.035, z + H), (x + 0.035, y + 0.035, z + H + 0.002), P_BLACK)
    for s in (-1, 1): disc(u, (fx, y + s * 0.036, z + 0.058), 0.027, 0.012, P_BLACK, 12); disc(u, (fx + 0.012, y + s * 0.036, z + 0.058), 0.018, 0.002, P_GLASS, 12)
    u.box((x - 0.02, y + W / 2, z + 0.03), (x + 0.02, y + W / 2 + 0.012, z + 0.07), P_GREY)
    u.rod((x, y - 0.003, z + H + 0.025), (x, y + 0.003, z + H + 0.025), 0.05, P_WHITE, 20)
    for k in range(7):
        a = math.tau * k / 7
        u.rod((x + 0.036 * math.cos(a), y - 0.004, z + H + 0.025 + 0.036 * math.sin(a)), (x + 0.036 * math.cos(a), y + 0.004, z + H + 0.025 + 0.036 * math.sin(a)),
              0.008, (P_BLUE, P_ORANGE, P_GREEN, P_PINK, P_YELLOW, P_TEAL, P_PURPLE)[k], 8)

def gumball_machine(u, p, rnd):
    x, y, z = p
    u.turned((x, y, z), [(0.075, 0), (0.078, 0.01), (0.07, 0.07), (0.06, 0.09)], P_RED, 16)
    u.turned((x, y, z + 0.088), [(0.058, 0), (0.078, 0.03), (0.086, 0.07), (0.075, 0.12), (0.036, 0.155), (0.03, 0.16)], P_GLASS, 16)
    cols = (P_RED, P_YELLOW, P_GREEN, P_BLUE, P_ORANGE, P_PINK, P_WHITE)
    pile(u, (x, y), z + 0.09, 0.014, 26, 0.042, cols, rnd)
    u.turned((x, y, z + 0.246), [(0.034, 0), (0.036, 0.008), (0.022, 0.02)], P_SILVER, 12)
    fx = x + 0.07
    u.box((fx - 0.012, y - 0.03, z + 0.03), (fx + 0.004, y + 0.03, z + 0.064), P_SILVER)
    disc(u, (fx + 0.004, y, z + 0.047), 0.017, 0.012, P_GREY, 12)
    u.box((fx - 0.012, y - 0.022, z + 0.006), (fx + 0.006, y + 0.022, z + 0.024), P_BLACK)

def neon_shades(u, p, rim=P_PINK):
    x, y, z = p
    for s in (-1, 1):
        u.box((x - 0.022, y + s * 0.045 - 0.032, z), (x + 0.022, y + s * 0.045 + 0.032, z + 0.008), rim)
        u.box((x - 0.016, y + s * 0.045 - 0.026, z + 0.0082), (x + 0.016, y + s * 0.045 + 0.026, z + 0.0092), P_BLACK)
        u.box((x - 0.115, y + s * 0.073 - 0.004, z), (x - 0.02, y + s * 0.073 + 0.004, z + 0.006), rim)
    u.box((x - 0.006, y - 0.013, z + 0.003), (x + 0.006, y + 0.013, z + 0.009), rim)

def cassettes(u, p, rnd):
    x, y, z = p
    for i, c in enumerate((P_WHITE, P_BLACK, P_RED, P_BLUE)):
        z0 = z + i * 0.0172; mark = u.mark()
        u.box((x - 0.035, y - 0.054, z0), (x + 0.035, y + 0.054, z0 + 0.0168), c)
        u.box((x - 0.02, y - 0.04, z0 + 0.0168), (x + 0.02, y + 0.04, z0 + 0.0174), P_CREAM if c != P_WHITE else P_YELLOW)
        u.box((x + 0.035, y - 0.054, z0 + 0.003), (x + 0.0362, y + 0.054, z0 + 0.0138), P_ORANGE if i % 2 else P_TEAL)
        u.settle(mark, (x, y, z0), z0, yaw=rnd.uniform(-22, 22))

def ray_gun(u, p, body=P_TEAL):
    """A toy ray gun on its side, muzzle to the front."""
    x, y, z = p
    u.rod((x - 0.09, y, z + 0.028), (x + 0.07, y, z + 0.028), 0.028, body, 10)
    for dx in (-0.06, -0.01, 0.04): u.rod((x + dx, y, z + 0.028), (x + dx + 0.008, y, z + 0.028), 0.032, P_SILVER, 10)
    u.rod((x + 0.07, y, z + 0.028), (x + 0.125, y, z + 0.028), 0.014, P_SILVER, 8); u.ball((x + 0.13, y, z + 0.028), 0.017, 0.017, 0.017, P_RED, 1)
    u.box((x - 0.075, y + 0.002, z + 0.002), (x - 0.045, y + 0.058, z + 0.034), body)                     # the grip lies sideways
    u.box((x - 0.1, y - 0.004, z + 0.052), (x - 0.06, y + 0.004, z + 0.082), P_RED)                       # a tail fin
    u.ball((x - 0.02, y, z + 0.058), 0.012, 0.012, 0.01, P_YELLOW, 1)

def frisbee(u, p, body=P_ORANGE):
    x, y, z = p
    u.turned((x, y, z), [(0.0, 0.024), (0.07, 0.029), (0.115, 0.022), (0.13, 0.01), (0.13, 0.0), (0.118, 0.004), (0.06, 0.014), (0.0, 0.016)], body, 20)
    u.turned((x, y, z + 0.0005), [(0.089, 0.0262), (0.092, 0.0262)], P_WHITE, 20)

def kaleidoscope(u, p, body=P_PURPLE):
    x, y, z = p; r = 0.022
    u.rod((x - 0.1, y, z + r), (x + 0.1, y, z + r), r, body, 10)
    for dx, c in ((-0.06, P_YELLOW), (0.0, P_WHITE), (0.06, P_YELLOW)): u.rod((x + dx, y, z + r), (x + dx + 0.012, y, z + r), r * 1.12, c, 10)
    u.rod((x - 0.14, y, z + r), (x - 0.1, y, z + r), 0.012, P_BLACK, 8)
    u.rod((x + 0.1, y, z + r), (x + 0.11, y, z + r), r * 0.86, P_GLASS, 10)

def magic_screen(u, p):
    x, y, z = p; W, D, H = 0.2, 0.026, 0.15; fx = x + D / 2
    u.box((x - D / 2, y - W / 2, z), (fx, y + W / 2, z + H), P_RED)
    u.box((fx, y - 0.085, z + 0.046), (fx + 0.002, y + 0.085, z + 0.138), P_GREY)
    for s in (-1, 1): disc(u, (fx, y + s * 0.078, z + 0.022), 0.0175, 0.012, P_WHITE, 12)
    u.box((fx, y - 0.04, z + 0.141), (fx + 0.002, y + 0.04, z + 0.147), P_YELLOW)

def button_card(u, p, rnd):
    x, y, z = p
    u.box((x - 0.006, y - 0.1, z), (x + 0.006, y + 0.1, z + 0.15), P_BLUE)
    cols = (P_YELLOW, P_PINK, P_GREEN, P_WHITE, P_ORANGE, P_RED)
    for i in range(6):
        c = (x + 0.006, y - 0.058 + (i % 3) * 0.058, z + 0.1 - (i // 3) * 0.06)
        disc(u, c, 0.022, 0.005, cols[i], 12); disc(u, (c[0] + 0.005, c[1], c[2]), 0.012, 0.0008, P_WHITE if cols[i] != P_WHITE else P_BLACK, 8)

def bouncy_jar(u, p, rnd):
    x, y, z = p
    u.turned((x, y, z), [(0.06, 0), (0.062, 0.004), (0.062, 0.13), (0.05, 0.14)], P_GLASS, 14)
    u.turned((x, y, z + 0.136), [(0.052, 0), (0.056, 0.004), (0.056, 0.022), (0.05, 0.024)], P_RED, 14)
    cols = (P_RED, P_YELLOW, P_GREEN, P_BLUE, P_ORANGE, P_PINK, P_PURPLE, P_WHITE)
    pile(u, (x, y), z + 0.004, 0.0145, 30, 0.044, cols, rnd)
