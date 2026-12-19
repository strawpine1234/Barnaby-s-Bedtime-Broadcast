"""Replaces the maintenance pegboard's spanners and saw (al_w_pegboard) with proper ones: four forged combination
spanners (ring end up, hung on its peg through the ring; angled open jaw below) and a hand saw (wooden pistol grip with
a hand hole and three brass screws, tapered blade with a toothed edge) hung through its grip.
Run in the open ALLEY scene (bpy, bmesh, math). Edits al_w_pegboard in place and never rebuilds the room. Safe to run
twice: it removes the old pieces and its own earlier ones by position."""
import bmesh, math
from mathutils import Vector

o = bpy.data.objects["al_w_pegboard"]; me = o.data
M = {n: i for i, n in enumerate(m.name for m in me.materials)}
BRIGHT, STEEL, STEEL_D, HANDLE = M["al_k_steel_bright"], M["al_k_steel"], M["al_k_steel_dark"], M["al_k_handle"]
if "al_st_brass" in bpy.data.materials and "al_st_brass" not in M:
    me.materials.append(bpy.data.materials["al_st_brass"]); M["al_st_brass"] = len(me.materials) - 1
BRASS = M.get("al_st_brass", STEEL_D)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()

# --- 1. take the old spanners, saw and the saw's peg off (whole loose pieces, found by where they hang) ---
seen, gone = set(), []
for v in list(bm.verts):
    if v.index in seen: continue
    st, comp = [v], []
    seen.add(v.index)
    while st:
        a = st.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); st.append(b)
    x0, x1 = min(c.co.x for c in comp), max(c.co.x for c in comp)
    z0, z1 = min(c.co.z for c in comp), max(c.co.z for c in comp)
    y0 = min(c.co.y for c in comp)
    if y0 < 5.03 or y0 > 5.072: continue                      # the board and its holes are not pieces
    n = len(comp)
    old_spanner = x0 > -8.16 and x1 < -7.64 and z0 > 1.7 and z1 < 2.23 and n in (8, 16)
    old_saw = x0 > -7.25 and x1 < -6.4 and z0 > 1.55 and z1 < 1.95 and n == 8
    saw_peg = n == 10 and -7.02 < x0 < -6.98 and 1.7 < z0 < 1.8
    if old_spanner or old_saw or saw_peg: gone += comp
bmesh.ops.delete(bm, geom=gone, context="VERTS")

F = 5.064                                                       # the plane the tools hang in (py_ - 0.036)

def loop_edges(vs):
    return [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]

def piece(outer, holes, y0, y1, mi):
    """Same as prism, but builds it vertex by vertex so the walls can be stitched."""
    loops = [outer] + list(holes)
    fr, bk = [], []
    for lp in loops:
        fr.append([bm.verts.new((p[0], y0, p[1])) for p in lp])
        bk.append([bm.verts.new((p[0], y1, p[1])) for p in lp])
    faces = []
    for fl, bl in zip(fr, bk):
        n = len(fl)
        for i in range(n):
            j = (i + 1) % n
            try: faces.append(bm.faces.new((fl[i], fl[j], bl[j], bl[i])))
            except ValueError: pass
    for vsets in (fr, bk):
        edges = []
        for vs in vsets:
            for i in range(len(vs)):
                e = bm.edges.get((vs[i], vs[(i + 1) % len(vs)])) or bm.edges.new((vs[i], vs[(i + 1) % len(vs)]))
                edges.append(e)
        res = bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
        faces += [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
    faces = list(set(faces))
    for f in faces: f.material_index = mi; f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces

def circle(c, r, n=18, a0=0.0):
    return [(c[0] + r * math.cos(a0 + math.tau * i / n), c[1] + r * math.sin(a0 + math.tau * i / n)) for i in range(n)]

def rod(x, z, y0, y1, r, mi, seg=8):
    return piece(circle((x, z), r, seg), [], y0, y1, mi)

# --- 2. a combination spanner: ring end at the top (hung on the peg through it), angled open jaw below ---
def spanner(x, top, L, jaw_r, ring_r, hw):
    """x, top: where the peg is (the ring's centre); L: ring centre to jaw centre."""
    t = 0.0085                                                  # forged thickness
    ty = F - 0.002
    # ring end: an annulus with a hole just wide enough for the peg
    piece(circle((x, top), ring_r, 22), [circle((x, top), ring_r * 0.5, 14)], ty - t / 2, ty + t / 2, BRIGHT)
    # the shank: a long flat bar, thinner than the heads, a little wider in the middle
    zb, zt = top - L + jaw_r * 0.7, top - ring_r * 0.7
    sh = [(x - hw * 1.15, zt), (x - hw, zt - (zt - zb) * 0.5), (x - hw * 1.2, zb), (x + hw * 1.2, zb), (x + hw, zt - (zt - zb) * 0.5), (x + hw * 1.15, zt)]
    piece(sh, [], ty - t * 0.36, ty + t * 0.36, BRIGHT)
    # open jaw: a ring with a slot cut through it, turned 15 degrees from the shank as on a real spanner
    c = (x, top - L); g = jaw_r * 0.62; rp = g * 0.92; tilt = math.radians(15)
    a_out = math.asin(min(0.99, (g / 2) / jaw_r)); a_in = math.asin(min(0.99, (g / 2) / rp))
    pts = []
    n_out, n_in = 16, 14
    # measured from "straight down" (the side away from the ring end); the slot is on that side
    for i in range(n_out + 1):                                  # outer arc, the long way round the top
        a = a_out + (math.tau - 2 * a_out) * i / n_out
        pts.append((c[0] + jaw_r * math.sin(a), c[1] - jaw_r * math.cos(a)))
    for i in range(n_in + 1):                                   # back in through the pocket, the long way too
        a = (math.tau - a_in) - (math.tau - 2 * a_in) * i / n_in
        pts.append((c[0] + rp * math.sin(a), c[1] - rp * math.cos(a)))
    ca, sa = math.cos(tilt), math.sin(tilt)
    pts = [(c[0] + (p[0] - c[0]) * ca - (p[1] - c[1]) * sa, c[1] + (p[0] - c[0]) * sa + (p[1] - c[1]) * ca) for p in pts]
    piece(pts, [], ty - t / 2, ty + t / 2, BRIGHT)

for x, L in ((-8.10, 0.44), (-7.96, 0.37), (-7.83, 0.31), (-7.71, 0.26)):
    spanner(x, 2.17, L, 0.026 * (0.62 + 0.38 * L / 0.44), 0.021 * (0.7 + 0.3 * L / 0.44), 0.0072 * (0.75 + 0.25 * L / 0.44))

# --- 3. the saw: hung through its grip on a peg of its own ---
SX, PEGZ = -7.0, 2.245
rod(SX, PEGZ, 5.040, 5.076, 0.0058, STEEL_D, 6)                 # the peg
ox, oz = SX, PEGZ - 0.057                                       # the hand hole's centre
def S(p): return (ox + p[0], oz + p[1])
ty = F - 0.001
handle = [(-0.047, -0.09), (-0.05, -0.02), (-0.047, 0.07), (-0.032, 0.115), (0.0, 0.126), (0.03, 0.112), (0.047, 0.07),
          (0.051, 0.0), (0.05, -0.05), (0.047, -0.09)]
hole = [(-0.022 + 0.044 * (0.5 + 0.5 * math.cos(math.tau * i / 16)), -0.025 + 0.088 * (0.5 + 0.5 * math.sin(math.tau * i / 16))) for i in range(16)]
piece([S(p) for p in handle], [[S(p) for p in hole]], ty - 0.0115, ty + 0.0115, HANDLE)
# blade: spine straight down the left, heel wide, toe narrow, teeth along the right edge
L, TIP_W, N = 0.47, 0.022, 78
blade = [(-0.045, -0.085), (-0.045, -0.085 - L)]                # spine, heel to toe
toe_x = -0.045 + TIP_W
for i in range(N + 1):                                          # teeth, toe back up to the heel
    u = 1 - i / N; z = -0.085 - L * u
    base_x = 0.045 + (toe_x - 0.045) * u
    blade.append((base_x - (0.0045 if i % 2 else 0.0), z))
blade.append((0.045, -0.085))
piece([S(p) for p in blade], [], ty - 0.0016, ty + 0.0016, STEEL)
for p in ((-0.03, -0.045), (0.0, -0.062), (0.03, -0.045)):        # the grip's three brass screws
    rod(S(p)[0], S(p)[1], ty - 0.0145, ty + 0.0145, 0.0055, BRASS, 8)

bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
result = {"verts": len(me.vertices), "removed": len(gone)}
