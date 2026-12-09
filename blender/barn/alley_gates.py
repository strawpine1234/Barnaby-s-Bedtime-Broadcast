"""The guard post's two things you hold: the drop door to the staff hallway and the window shutter. Run from inside
alley_blockout.py (uses Unit, Gear, tone, MANUAL, P, H, math, Vector, bmesh).
Both are one mesh each that the walkthrough slides straight down: al_drop_door drops 2.15 m, al_shutter drops 1.5 m.
The door runs in the thickness of the wall and hides inside the lintel when raised; the shutter's curtain winds into the
hood above the window. Everything else (guide channels, header and bar, hood) stays put."""
G_GREEN = MANUAL
G_DEEP = tone("gate_green_deep", 22, 112, 50)
D_FRAME = tone("gate_grey", 122, 126, 134)             # the drop door and its header are grey; the shutter matches
D_PANEL = tone("gate_grey_deep", 84, 88, 97)
G_STEEL = tone("hatch_steel", 158, 161, 168)
G_DARK = tone("hatch_dark", 62, 64, 70)
G_YELLOW = tone("hatch_yellow", 236, 186, 22)
G_BLACK = tone("hatch_rubber", 20, 18, 18)
G_SLOT = tone("gate_slot", 6, 6, 8)

def poly(u, pts, m, toward):
    """A flat face facing roughly `toward`."""
    f = u.bm.faces.new([u.bm.verts.new(p) for p in pts]); f.material_index = u.slot(m); f.smooth = False
    f.normal_update()
    if f.normal.dot(Vector(toward)) < 0: f.normal_flip()

def clip_x(pts, lo, hi):
    """A polygon of (x, z) pairs cut to lo <= x <= hi."""
    for edge, keep in ((lo, lambda p: p[0] >= lo), (hi, lambda p: p[0] <= hi)):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if keep(a): out.append(a)
            if keep(a) != keep(b):
                t = (edge - a[0]) / (b[0] - a[0]); out.append((edge, a[1] + (b[1] - a[1]) * t))
        pts = out
    return pts

def warning_bands(u, x0, x1, z0, z1, y, toward, w=0.13, slant=0.11):
    """Slanted yellow and black bands on a face at depth y."""
    k = 0
    while x0 - slant + k * w < x1:
        a = x0 - slant + k * w
        cut = clip_x([(a, z0), (a + w, z0), (a + w + slant, z1), (a + slant, z1)], x0, x1)
        if len(cut) >= 3: poly(u, [(x, y, z) for x, z in cut], G_YELLOW if k % 2 else G_BLACK, toward)
        k += 1

def rivet(u, at, along):
    """A domed rivet head; `along` is the axis it points out of (0 x, 1 y, 2 z)."""
    r = [0.021, 0.021, 0.021]; r[along] = 0.011
    u.ball(at, r[0], r[1], r[2], G_STEEL, fine=1)

# ---------------- the drop door: a green steel gate in the thickness of the wall ----------------
DOOR_X0, DOOR_X1 = P(546, 0).x - 0.04, P(622, 0).x + 0.04       # the edges slide into the guide channels
DOOR_Y = P(0, 412).y                                              # the middle of the wall
DOOR_Z0, DOOR_Z1 = 2.15, 2.15 + 2.45                              # raised; dropping 2.15 m shuts the opening to the lintel
FACE = 0.05

def build_door():
    u = Gear()
    x0, x1, z0, z1, yc = DOOR_X0, DOOR_X1, DOOR_Z0, DOOR_Z1, DOOR_Y
    cx = (x0 + x1) / 2; sl_z = z0 + 1.62                                           # the viewing slot, cut right through
    hx, hz = 0.34, 0.06
    for (xa, xb), (za, zb) in (((x0, x1), (z0, sl_z - hz)), ((x0, x1), (sl_z + hz, z1)),     # the recessed panels, around the hole
                               ((x0, cx - hx), (sl_z - hz, sl_z + hz)), ((cx + hx, x1), (sl_z - hz, sl_z + hz))):
        u.box((xa, yc - 0.03, za), (xb, yc + 0.03, zb), D_PANEL)
    stile, rail = 0.14, 0.18
    mid = z0 + 1.2
    inner = x1 - x0 - 2 * stile
    div = [x0 + stile + inner * k / 3 for k in (1, 2)]
    frame = [((x0, x0 + stile), (z0, z1)), ((x1 - stile, x1), (z0, z1)),                      # stiles
             ((x0, x1), (z1 - rail * 0.9, z1)), ((x0, x1), (z0, z0 + rail + 0.04)), ((x0, x1), (mid - 0.07, mid + 0.07))]
    frame += [((d - 0.05, d + 0.05), (z0, z1)) for d in div]
    for (xa, xb), (za, zb) in frame:
        u.box((xa, yc - FACE, za), (xb, yc + FACE, zb), D_FRAME)
    for s in (-1, 1):
        y = yc + s * (FACE + 0.003)
        toward = (0, s, 0)
        warning_bands(u, x0 + stile, x1 - stile, z0 + 0.03, z0 + rail + 0.01, y, toward)
        for z in (z1 - 0.08, mid):
            n = 8
            for k in range(n): rivet(u, (x0 + 0.3 + (x1 - x0 - 0.6) * k / (n - 1), y, z), 1)
        for z in (z0 + rail + 0.35, z0 + 1.7, z1 - 0.4):
            for x in (x0 + stile / 2, x1 - stile / 2): rivet(u, (x, y, z), 1)
        ya, yb2 = sorted((yc + s * FACE, yc + s * (FACE + 0.008)))                 # a steel frame round the hole, on each face
        for (xa, xb), (za, zb) in (((cx - 0.4, cx + 0.4), (sl_z + hz, sl_z + 0.09)), ((cx - 0.4, cx + 0.4), (sl_z - 0.09, sl_z - hz)),
                                   ((cx - 0.4, cx - hx), (sl_z - hz, sl_z + hz)), ((cx + hx, cx + 0.4), (sl_z - hz, sl_z + hz))):
            u.box((xa, ya, za), (xb, yb2, zb), G_STEEL)
    for (xa, xb), (za, zb) in (((cx - hx, cx + hx), (sl_z + hz - 0.012, sl_z + hz)), ((cx - hx, cx + hx), (sl_z - hz, sl_z - hz + 0.012)),
                               ((cx - hx, cx - hx + 0.012), (sl_z - hz, sl_z + hz)), ((cx + hx - 0.012, cx + hx), (sl_z - hz, sl_z + hz))):
        u.box((xa, yc - FACE, za), (xb, yc + FACE, zb), G_DARK)                    # the lining of the hole
    cx = (x0 + x1) / 2                                                             # the pull bar, bolted across the hazard stripes of the bottom rail
    zc = z0 + 0.11
    fy = yc - (FACE + 0.003)                                                       # the door's face toward the guard
    yb = fy - 0.085                                                                # standing off the door
    for dx in (-0.34, 0.34):
        u.box((cx + dx - 0.03, yb - 0.01, zc - 0.045), (cx + dx + 0.03, fy, zc + 0.045), G_DARK)
        u.rod((cx + dx, fy, zc), (cx + dx, yb, zc), 0.02, G_STEEL, seg=8)
    u.rod((cx - 0.5, yb, zc), (cx + 0.5, yb, zc), 0.03, G_STEEL, seg=12)
    u.rod((cx - 0.28, yb, zc), (cx + 0.28, yb, zc), 0.038, G_BLACK, seg=12)
    for sx in (-1, 1): u.ball((cx + sx * 0.52, yb, zc), 0.04, 0.04, 0.04, G_YELLOW, fine=2)
    u.finish("drop_door")

def build_channels():
    """Steel angle on each face of the wall, over the door's edge, bolted through."""
    for k, xe in enumerate((DOOR_X0 + 0.04, DOOR_X1 - 0.04)):
        u = Unit(); sign = 1 if k == 0 else -1                                      # which way is into the doorway
        xa, xb = (xe - 0.05, xe + 0.13) if sign == 1 else (xe - 0.13, xe + 0.05)
        for s in (-1, 1):
            ya, yb = (DOOR_Y + s * 0.08, DOOR_Y + s * 0.125); ya, yb = min(ya, yb), max(ya, yb)
            u.box((xa, ya, 0.0), (xb, yb, H), G_DARK)
            face = DOOR_Y + s * 0.127
            for z in (0.25, 0.85, 1.45, 2.05, 2.65):
                rivet(u, (xe + 0.04 * sign, face, z), 1)
        u.finish(f"gate_rail{k}")

def build_bar():
    """A hazard-striped header strip across the top of the doorway."""
    u = Gear()
    xa, xb = DOOR_X0 + 0.04 + 0.14, DOOR_X1 - 0.04 - 0.14               # between the guide channels
    face = DOOR_Y - 0.08                                                 # the wall's face toward the guard
    za, zb = 2.46, 2.7
    u.box((xa, face - 0.04, za), (xb, face, zb), D_FRAME)               # the plate
    u.box((xa, face - 0.046, za), (xb, face - 0.04, za + 0.022), G_DARK)    # edge trim
    u.box((xa, face - 0.046, zb - 0.022), (xb, face - 0.04, zb), G_DARK)
    warning_bands(u, xa, xb, za + 0.022, zb - 0.022, face - 0.0405, (0, -1, 0))
    for k in range(8):
        x = xa + 0.1 + (xb - xa - 0.2) * k / 7
        for z in (za + 0.011, zb - 0.011): rivet(u, (x, face - 0.048, z), 1)
    u.finish("gate_header")

# ---------------- the window shutter: a roll-down curtain behind the one-way glass ----------------
WIN_Y0, WIN_Y1 = P(0, 428).y, P(0, 505).y                        # south edge of the north end ... of the opening
WIN_X = P(494, 0).x + T / 2                                       # the wall's face toward the guard
CURTAIN = (WIN_X + 0.025, WIN_X + 0.034, WIN_X + 0.048)           # back, valley, ridge
SH_Z0, SH_SLATS, SLAT = 2.4, 20, 0.075                           # raised; the curtain is 1.5 m, dropping 1.5 m to the sill

def build_shutter():
    u = Gear(); xb, xv, xr = CURTAIN
    y0, y1 = WIN_Y0 - 0.07, WIN_Y1 + 0.07                         # the edges run in the side guides
    prof = []
    for k in range(SH_SLATS):                                    # the ribbed front, slat after slat
        z = SH_Z0 + k * SLAT
        prof += [(xv, z), (xr, z + 0.012), (xr, z + SLAT - 0.014)]
    prof += [(xv, SH_Z0 + SH_SLATS * SLAT)]
    front = [[u.bm.verts.new((x, y, z)) for x, z in prof] for y in (y0, y1)]
    m = u.slot(D_FRAME)
    for a, b in zip(range(len(prof) - 1), range(1, len(prof))):
        f = u.bm.faces.new((front[0][a], front[0][b], front[1][b], front[1][a])); f.material_index = m; f.smooth = False
        f.normal_update()
        if f.normal.x < 0: f.normal_flip()
    top = SH_Z0 + SH_SLATS * SLAT
    poly(u, [(xb, y0, SH_Z0), (xb, y1, SH_Z0), (xb, y1, top), (xb, y0, top)], D_PANEL, (-1, 0, 0))
    ya, yb = WIN_Y1 + 0.095, WIN_Y0 - 0.095                       # the bottom bar sits between the guides
    u.box((xb - 0.004, ya, SH_Z0), (xr + 0.03, yb, SH_Z0 + 0.09), G_DARK)
    k = 0
    while True:                                                   # warning bands along the bar's face
        a = ya + k * 0.13
        if a >= yb: break
        lo, hi = a, min(a + 0.13, yb)
        poly(u, [(xr + 0.031, lo, SH_Z0 + 0.008), (xr + 0.031, hi, SH_Z0 + 0.008), (xr + 0.031, hi, SH_Z0 + 0.082), (xr + 0.031, lo, SH_Z0 + 0.082)],
             G_YELLOW if k % 2 else G_BLACK, (1, 0, 0))
        k += 1
    cy = (WIN_Y0 + WIN_Y1) / 2
    cord_top = Vector((xr + 0.04, cy, SH_Z0)); cord_end = cord_top - Vector((0, 0, 0.5))
    u.rod(cord_top, cord_end, 0.005, G_DARK, seg=6)
    u.turned((cord_end.x, cord_end.y, cord_end.z - 0.12), [(0.0, 0.0), (0.024, 0.01), (0.036, 0.05), (0.03, 0.09), (0.012, 0.118), (0.0, 0.125)], G_YELLOW, seg=12)
    u.finish("shutter")

def build_shutter_frame():
    u = Unit(); xb, xv, xr = CURTAIN
    for ya, yb in ((WIN_Y0 - 0.09, WIN_Y0), (WIN_Y1, WIN_Y1 + 0.09)):   # side guides: a back strip and a front lip
        u.box((xb - 0.006, ya, 0.9), (xb - 0.002, yb, SH_Z0 + 0.08), G_DARK)
        u.box((xr + 0.014, ya, 0.9), (xr + 0.05, yb, SH_Z0 + 0.08), G_STEEL)
        for z in (1.1, 1.5, 1.9, 2.3): rivet(u, (xr + 0.052, (ya + yb) / 2, z), 0)
    u.finish("shutter_guides")
    # the roller hood above the window, rounded at the front
    h = Unit(); ya, yb = WIN_Y1 - 0.05, WIN_Y0 + 0.05
    x0 = WIN_X
    prof = [(x0, 2.48), (x0 + 0.24, 2.48), (x0 + 0.31, 2.52), (x0 + 0.335, 2.62), (x0 + 0.34, 3.0), (x0 + 0.315, 3.12), (x0 + 0.25, 3.18), (x0, 3.19)]
    ring = [[h.bm.verts.new((x, y, z)) for x, z in prof] for y in (ya, yb)]
    m = h.slot(D_FRAME)
    for a in range(len(prof)):
        b = (a + 1) % len(prof)
        f = h.bm.faces.new((ring[0][a], ring[0][b], ring[1][b], ring[1][a])); f.material_index = m; f.smooth = False
        f.normal_update()
        centre = Vector((x0 + 0.15, (ya + yb) / 2, 2.85))
        if f.normal.dot(f.calc_center_median() - centre) < 0: f.normal_flip()
    for r, want in ((ring[0], (0, 1, 0)), (ring[1], (0, -1, 0))):
        f = h.bm.faces.new(r); f.material_index = m; f.smooth = False; f.normal_update()
        if f.normal.dot(Vector(want)) > 0: f.normal_flip()
    for k in range(4):                                                         # straps across the hood
        y = ya + 0.2 + (yb - ya - 0.4) * k / 3
        h.box((x0 + 0.325, y - 0.04, 2.62), (x0 + 0.352, y + 0.04, 3.0), G_DARK)
        for z in (2.7, 2.9): h.ball((x0 + 0.354, y, z), 0.011, 0.02, 0.02, G_STEEL, fine=1)
    h.finish("shutter_hood")

build_door(); build_channels(); build_bar()
build_shutter(); build_shutter_frame()
