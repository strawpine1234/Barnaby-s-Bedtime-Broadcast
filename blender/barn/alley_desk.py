"""The guard's desk with a 1982 office computer on it: a laminate-topped steel desk with two drawer pedestals, a beige
system unit with two floppy drives, a green-screen monitor, a keyboard with a number pad, a push-button telephone, a mug,
pencils, floppies, a blotter and loose paper. Run from inside alley_blockout.py after alley_lanes.py (uses Gear, mat,
part, P, bmesh, math, Vector). The whole desk is one mesh, al_desk, filling the grey desk's footprint so the walkthrough
collides with it as before. The guard sits on the south (-Y) side and everything faces him."""

def dtone(name, r, g, b):
    return mat("desk_" + name, tuple(((c / 255) ** 2.2) for c in (r, g, b)))

LAM, BAND = dtone("laminate", 112, 70, 40), dtone("band", 26, 24, 24)
STEEL, STEEL_D, HANDLE = dtone("steel", 150, 152, 144), dtone("steel_dark", 92, 94, 90), dtone("handle", 34, 34, 36)
BEIGE, BEIGE_D, DARK = dtone("beige", 208, 198, 170), dtone("beige_dark", 164, 154, 130), dtone("dark", 28, 28, 30)
GLASS_G, GLOW = dtone("screen", 8, 26, 14), dtone("glow", 70, 255, 100)
KEY, KEY_D = dtone("key", 216, 208, 186), dtone("key_dark", 88, 84, 76)
BLOT, PAPER, INKB = dtone("blotter", 40, 66, 48), dtone("paper", 232, 226, 204), dtone("ink", 28, 44, 110)
MUG, COFFEE, PENCIL, ERASER = dtone("mug", 226, 220, 205), dtone("coffee", 52, 30, 18), dtone("pencil", 224, 178, 40), dtone("eraser", 214, 120, 130)
LABEL, RED = dtone("label", 220, 214, 196), dtone("red", 190, 30, 30)

X0, X1 = P(549, 0).x, P(631, 0).x
YN, YF = P(0, 477).y, P(0, 453).y                    # near edge (the guard's side) and far edge
TOP, T0 = 0.76, 0.73                                  # the top's surface and underside
CS = P(590, 0).x                                      # the chair's line

def loft(u, rings, m):
    """A solid through rectangles (y, x0, x1, z0, z1), nearest first."""
    vs = [[u.bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))] for y, x0, x1, z0, z1 in rings]
    i = u.slot(m); made = []
    for a, b in zip(vs, vs[1:]):
        made += [u.bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4])) for k in range(4)]
    made += [u.bm.faces.new(vs[0]), u.bm.faces.new(list(reversed(vs[-1])))]
    bmesh.ops.recalc_face_normals(u.bm, faces=made)
    for f in made: f.material_index = i; f.smooth = False

def build_desk():
    u = Gear()
    # ---- the desk ----
    u.box((X0 + 0.012, YN + 0.012, T0), (X1 - 0.012, YF, TOP), LAM, grain=0)                  # butted to the edging, never under it
    u.box((X0 - 0.004, YN - 0.004, T0), (X1 + 0.004, YN + 0.012, TOP), BAND)                  # black edging, front and ends
    for xa, xb in ((X0 - 0.004, X0 + 0.012), (X1 - 0.012, X1 + 0.004)):
        u.box((xa, YN + 0.012, T0), (xb, YF, TOP), BAND)

    def pull(xc, zc, wide=0.16):
        for s in (-1, 1): u.box((xc + s * wide / 2 - 0.006, YN - 0.012, zc - 0.007), (xc + s * wide / 2 + 0.006, YN, zc + 0.007), HANDLE)
        u.box((xc - wide / 2, YN - 0.016, zc - 0.007), (xc + wide / 2, YN - 0.006, zc + 0.007), HANDLE)

    def pedestal(xa, xb, drawers, lock=False):
        u.box((xa, YN + 0.02, 0.06), (xb, YF - 0.03, T0), STEEL_D)
        u.box((xa + 0.012, YN + 0.05, 0.0), (xb - 0.012, YF - 0.06, 0.06), DARK)                # the kick plinth
        for k, (za, zb) in enumerate(drawers):
            u.box((xa + 0.012, YN, za), (xb - 0.012, YN + 0.03, zb), STEEL)
            pull((xa + xb) / 2, (za + zb) / 2 + (0.0 if zb - za < 0.4 else 0.1))
            u.box(((xa + xb) / 2 - 0.05, YN - 0.003, zb - 0.034), ((xa + xb) / 2 + 0.05, YN, zb - 0.02), LABEL)     # a label card
            if lock and k == 0: u.ball(((xa + xb) / 2 + 0.17, YN - 0.002, zb - 0.03), 0.007, 0.005, 0.007, HANDLE, 1)

    pedestal(X0 + 0.03, X0 + 0.55, [(0.50, 0.715), (0.29, 0.49), (0.075, 0.28)], lock=True)
    pedestal(X1 - 0.55, X1 - 0.03, [(0.60, 0.715), (0.075, 0.59)])
    u.box((X0 + 0.55, YF - 0.05, 0.22), (X1 - 0.55, YF - 0.03, T0), STEEL_D)                    # the modesty panel at the back
    u.box((CS - 0.30, YN + 0.04, T0 - 0.09), (CS + 0.30, YF - 0.05, T0), STEEL_D)               # the pencil drawer over the knees
    u.box((CS - 0.28, YN, T0 - 0.082), (CS + 0.28, YN + 0.03, T0 - 0.008), STEEL)
    pull(CS, T0 - 0.045, 0.14)

    # ---- the computer, on the left ----
    cx = P(566, 0).x
    UW, UD, UH, uz0 = 0.50, 0.40, 0.13, TOP + 0.010
    uy1 = YF - 0.06; uy0 = uy1 - UD; uz1 = uz0 + UH
    for sx in (-1, 1):
        for y in (uy0 + 0.04, uy1 - 0.04): u.box((cx + sx * 0.21 - 0.015, y - 0.015, TOP), (cx + sx * 0.21 + 0.015, y + 0.015, uz0), DARK)
    part(u.bm, (cx - UW / 2, uy0, uz0), (cx + UW / 2, uy1, uz1), u.slot(BEIGE), 0, bevel=0.004)
    u.box((cx - UW / 2 + 0.012, uy0 - 0.002, uz1 - 0.026), (cx + UW / 2 - 0.012, uy0 + 0.001, uz1 - 0.022), BEIGE_D)    # the seam
    for a, b in ((cx - 0.23, cx - 0.09), (cx - 0.08, cx + 0.06)):                                # two 5.25" drives
        mid = uz0 + 0.065
        u.box((a, uy0 - 0.004, mid - 0.036), (b, uy0 + 0.002, mid + 0.036), BEIGE_D)
        u.box((a + 0.012, uy0 - 0.0065, mid + 0.006), (b - 0.012, uy0 - 0.003, mid + 0.012), DARK)       # the slot
        u.box((b - 0.04, uy0 - 0.0065, mid - 0.022), (b - 0.014, uy0 - 0.003, mid - 0.006), BEIGE)       # the latch
        u.ball((a + 0.012, uy0 - 0.005, mid - 0.025), 0.004, 0.003, 0.004, RED, 1)                     # the busy light
    for k in range(6):                                                                         # vents
        x = cx + 0.14 + k * 0.016
        u.box((x, uy0 - 0.002, uz0 + 0.03), (x + 0.005, uy0 + 0.001, uz0 + 0.10), DARK)
    u.box((cx + 0.24 - 0.04, uy0 - 0.002, uz0 + 0.012), (cx + 0.24 - 0.012, uy0 + 0.001, uz0 + 0.024), DARK)     # badge
    # the monitor
    mf = uy0 + 0.06; mz = uz1 + 0.018
    u.box((cx - 0.1, mf + 0.03, uz1), (cx + 0.1, mf + 0.2, mz), BEIGE_D)
    loft(u, [(mf, cx - 0.155, cx + 0.155, mz, mz + 0.25), (mf + 0.05, cx - 0.155, cx + 0.155, mz, mz + 0.25),
             (mf + 0.12, cx - 0.14, cx + 0.14, mz + 0.012, mz + 0.238), (mf + 0.30, cx - 0.07, cx + 0.07, mz + 0.05, mz + 0.20)], BEIGE)
    u.box((cx - 0.118, mf - 0.003, mz + 0.035), (cx + 0.118, mf + 0.01, mz + 0.215), GLASS_G)
    for z, w in ((0.185, 0.11), (0.162, 0.07), (0.139, 0.14), (0.116, 0.0)):                    # the green text and its cursor
        if w: u.box((cx - 0.10, mf - 0.0045, mz + z), (cx - 0.10 + w, mf - 0.003, mz + z + 0.008), GLOW)
        else: u.box((cx - 0.10, mf - 0.0045, mz + z), (cx - 0.088, mf - 0.003, mz + z + 0.012), GLOW)
    for dx in (0.105, 0.132): u.ball((cx + dx, mf - 0.002, mz + 0.017), 0.008, 0.005, 0.008, DARK, 1)       # knobs
    u.box((cx - 0.12, mf - 0.002, mz + 0.011), (cx - 0.06, mf, mz + 0.021), DARK)
    # the keyboard, with a number pad, sloping up away from the guard
    ky0, kd, kw = YN + 0.07, 0.145, 0.36
    zs = lambda y: TOP + 0.016 + 0.014 * (y - ky0) / kd
    loft(u, [(ky0, cx - kw / 2, cx + kw / 2, TOP, TOP + 0.016), (ky0 + kd, cx - kw / 2, cx + kw / 2, TOP, TOP + 0.030)], BEIGE_D)
    kx0, pitch = cx - kw / 2 + 0.013, 0.0185
    def key(x, yc, w, m): u.box((x, yc - 0.0083, zs(yc)), (x + w, yc + 0.0083, zs(yc) + 0.011), m)
    y0 = ky0 + 0.02
    for x, w in ((0.0, 0.03), (0.035, 0.115), (0.155, 0.03)): key(kx0 + x, y0, w, KEY_D if w != 0.115 else KEY)
    for r, (n, off) in enumerate(((10, 0.012), (11, 0.008), (12, 0.004), (13, 0.0)), 1):
        for k in range(n): key(kx0 + off + k * pitch, y0 + r * pitch, 0.0165, KEY_D if k in (0, n - 1) and r < 4 else KEY)
    for r in range(1, 5):
        for k in range(3): key(kx0 + 13 * pitch + 0.02 + k * pitch, y0 + r * pitch, 0.0165, KEY)
    u.run([(cx + 0.05, ky0 + kd, TOP + 0.034), (cx + 0.05, ky0 + kd + 0.03, TOP + 0.004), (cx - 0.02, uy0 - 0.045, TOP + 0.004),
           (cx - 0.08, uy0 - 0.02, TOP + 0.004), (cx - 0.1, uy0 - 0.003, TOP + 0.03)], 0.004, DARK, 6)           # keyboard lead
    px = cx + 0.15
    u.run([(px, uy1 - 0.02, uz0 + 0.04), (px, YF - 0.01, TOP + 0.008), (px, YF + 0.01, TOP - 0.002), (px, YF + 0.012, 0.02),
           (px + 0.03, YF + 0.02, 0.004)], 0.005, DARK, 6)                                       # the power lead over the back edge

    # ---- the rest of the desk top ----
    u.box((CS - 0.275, YN + 0.12, TOP), (CS + 0.275, YN + 0.48, TOP + 0.005), BLOT)               # a blotter at the chair
    def at(since, pivot, yaw):
        """Turns what was built since mark() `since` about the upright axis, leaving it resting where it was."""
        u.bm.verts.ensure_lookup_table(); c = Vector(pivot); turn = Matrix.Rotation(math.radians(yaw), 3, "Z")
        for v in u.bm.verts[since:]: v.co = turn @ (v.co - c) + c
    s = u.mark()                                                                               # a memo pad and a pen
    u.box((CS - 0.18, YN + 0.22, TOP + 0.005), (CS - 0.08, YN + 0.36, TOP + 0.017), PAPER)
    u.box((CS - 0.18, YN + 0.22, TOP + 0.017), (CS - 0.08, YN + 0.235, TOP + 0.019), INKB)
    at(s, (CS - 0.13, YN + 0.29, TOP), 9)
    s = u.mark()
    u.rod((CS + 0.06, YN + 0.20, TOP + 0.0095), (CS + 0.21, YN + 0.27, TOP + 0.0095), 0.0045, INKB, 6)
    u.rod((CS + 0.21, YN + 0.27, TOP + 0.0095), (CS + 0.235, YN + 0.282, TOP + 0.0095), 0.0035, HANDLE, 6)
    for k, (dx, dy, yaw) in enumerate(((0.62, 0.40, -14), (0.64, 0.36, 7), (0.60, 0.33, 22))):    # loose letters, one over another
        s = u.mark(); z = TOP + 0.0006 + 0.0025 * k
        u.box((CS + dx - 0.108, YN + dy - 0.14, z), (CS + dx + 0.108, YN + dy + 0.14, z + 0.0012), PAPER)
        for j in range(6): u.box((CS + dx - 0.085, YN + dy + 0.09 - j * 0.026, z + 0.0012), (CS + dx + 0.07 - (j % 2) * 0.05, YN + dy + 0.098 - j * 0.026, z + 0.0020), INKB)
        at(s, (CS + dx, YN + dy, TOP), yaw)
    for k, (dx, dy, yaw) in enumerate(((0.0, 0.0, 12), (0.012, 0.03, -8), (-0.008, 0.062, 25))):    # three floppies, fanned
        s = u.mark(); z = TOP + 0.0004 + 0.0026 * k; fx, fy = cx + 0.37 + dx, YN + 0.30 + dy
        u.box((fx - 0.0665, fy - 0.0665, z), (fx + 0.0665, fy + 0.0665, z + 0.0016), DARK)
        u.box((fx - 0.04, fy + 0.012, z + 0.0016), (fx + 0.04, fy + 0.058, z + 0.0025), LABEL)
        u.box((fx - 0.012, fy - 0.066, z + 0.0016), (fx + 0.012, fy - 0.03, z + 0.0019), STEEL)
        at(s, (fx, fy, TOP), yaw)
    # the telephone, to the right: a wedge with a keypad on the slope, the handset in its cradle, a coiled cord
    ph, py0, zb = P(610, 0).x, YN + 0.20, TOP + 0.004
    def slope(y): return zb + 0.05 + 0.032 * (y - (py0 + 0.04)) / 0.16                           # the keypad's sloping face
    for sx in (-1, 1):
        for y in (py0 + 0.015, py0 + 0.205): u.box((ph + sx * 0.08 - 0.012, y - 0.012, TOP), (ph + sx * 0.08 + 0.012, y + 0.012, zb), DARK)
    loft(u, [(py0 - 0.003, ph - 0.103, ph + 0.103, zb, zb + 0.012), (py0 + 0.223, ph - 0.088, ph + 0.088, zb, zb + 0.012)], BEIGE_D)   # skirt
    loft(u, [(py0, ph - 0.1, ph + 0.1, zb + 0.012, zb + 0.030), (py0 + 0.02, ph - 0.1, ph + 0.1, zb + 0.012, zb + 0.042),
             (py0 + 0.04, ph - 0.098, ph + 0.098, zb + 0.012, zb + 0.050), (py0 + 0.20, ph - 0.09, ph + 0.09, zb + 0.012, zb + 0.082),
             (py0 + 0.22, ph - 0.086, ph + 0.086, zb + 0.012, zb + 0.078)], BEIGE)
    loft(u, [(py0 + 0.05, ph - 0.07, ph + 0.07, slope(py0 + 0.05) - 0.002, slope(py0 + 0.05) + 0.002),
             (py0 + 0.155, ph - 0.07, ph + 0.07, slope(py0 + 0.155) - 0.002, slope(py0 + 0.155) + 0.002)], DARK)     # the keypad plate
    for r in range(4):
        ya, yb = py0 + 0.058 + r * 0.024, py0 + 0.058 + r * 0.024 + 0.018
        for k in range(3):
            xa = ph + (k - 1) * 0.03 - 0.011
            loft(u, [(ya, xa, xa + 0.022, slope(ya) + 0.002, slope(ya) + 0.007), (yb, xa, xa + 0.022, slope(yb) + 0.002, slope(yb) + 0.007)], KEY)
    loft(u, [(py0 + 0.162, ph - 0.05, ph + 0.05, slope(py0 + 0.162), slope(py0 + 0.162) + 0.002),
             (py0 + 0.19, ph - 0.05, ph + 0.05, slope(py0 + 0.19), slope(py0 + 0.19) + 0.002)], LABEL)              # the number card
    hy = py0 + 0.16; zh = slope(py0 + 0.20) + 0.012                                                                 # the cradle's horns
    for sx in (-1, 1):
        loft(u, [(py0 + 0.125, ph + sx * 0.085 - 0.032, ph + sx * 0.085 + 0.032, slope(py0 + 0.125) - 0.003, zh),
                 (py0 + 0.195, ph + sx * 0.085 - 0.032, ph + sx * 0.085 + 0.032, slope(py0 + 0.195) - 0.003, zh)], BEIGE_D)
        u.turned((ph + sx * 0.085, hy, zh), [(0.001, 0.0), (0.027, 0.0), (0.031, 0.005), (0.032, 0.02), (0.026, 0.031), (0.015, 0.035), (0.001, 0.035)], BEIGE, 14)
    u.run([(ph + sx * x, hy, zh + z) for sx in (-1,) for x, z in ((0.085, 0.028), (0.062, 0.038), (0.03, 0.046), (0.0, 0.048))]
          + [(ph + x, hy, zh + z) for x, z in ((0.03, 0.046), (0.062, 0.038), (0.085, 0.028))], 0.0105, BEIGE, 8)       # the handle
    def spot(t, a, b, c, d):                                                                                       # a cubic curve
        return [a[i] * (1 - t) ** 3 + 3 * b[i] * t * (1 - t) ** 2 + 3 * c[i] * t * t * (1 - t) + d[i] * t ** 3 for i in range(3)]
    a, d = Vector((ph - 0.118, hy, zh + 0.012)), Vector((ph - 0.1, py0 + 0.07, TOP + 0.03))
    b, c = Vector((ph - 0.21, hy, zh - 0.02)), Vector((ph - 0.20, py0 + 0.07, TOP + 0.016))
    path = [Vector(spot(t / 36, a, b, c, d)) for t in range(37)]
    coil = []
    for k, q in enumerate(path):
        tang = (path[min(k + 1, 36)] - path[max(k - 1, 0)]).normalized()
        side = tang.cross(Vector((0, 0, 1))).normalized(); up = tang.cross(side)
        ang = k * math.tau * 9 / 36
        coil.append(q + (side * math.cos(ang) + up * math.sin(ang)) * 0.0105)
    u.run(coil, 0.0026, BEIGE_D, 4)
    # a mug of coffee, and a pot of pencils
    mx, my = X1 - 0.20, YN + 0.26
    u.turned((mx, my, TOP), [(0.001, 0.0), (0.034, 0.0), (0.037, 0.012), (0.04, 0.09), (0.036, 0.095), (0.036, 0.012)], MUG, 12)
    u.ball((mx, my, TOP + 0.085), 0.034, 0.034, 0.002, COFFEE, 1)
    u.run([(mx + 0.038, my, TOP + 0.075), (mx + 0.062, my, TOP + 0.068), (mx + 0.066, my, TOP + 0.045), (mx + 0.05, my, TOP + 0.022),
           (mx + 0.038, my, TOP + 0.022)], 0.005, MUG, 6)
    cxp, cyp = X1 - 0.13, YF - 0.12
    u.turned((cxp, cyp, TOP), [(0.001, 0.0), (0.038, 0.0), (0.04, 0.095), (0.036, 0.095), (0.036, 0.01)], DARK, 12)
    for dx, dy in ((-0.012, 0.01), (0.014, 0.006), (0.0, -0.016)):
        tip = (cxp + dx * 1.8, cyp + dy * 1.8, TOP + 0.17)
        u.rod((cxp + dx * 0.3, cyp + dy * 0.3, TOP + 0.01), tip, 0.004, PENCIL, 6)
        u.ball(tip, 0.0045, 0.0045, 0.006, ERASER, 1)
    return u.finish("desk")

build_desk()
