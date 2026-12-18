"""Replaces the workshop endoskeleton's little skull with a bare bear head (costume shell removed): round skull, two ear
rings, boxy muzzle with a teeth plate and nose block, one googly eye kept, the other torn out (dark socket, bent stalk, two
dangling wires), a neck plate it rests on, and a sticky note on the muzzle ("scrapped for copyright issues - will").
Run in the open ALLEY scene (uses bpy, bmesh, math). Edits al_w_endo in place (never rebuilds the room) and makes
al_w_endo_note. Concept: art/concepts/bear_endo_head_concept.png. Safe to run twice: it only removes what sits above z 1.56."""
import bmesh, math, os
from mathutils import Vector, Matrix

o = bpy.data.objects["al_w_endo"]; me = o.data
M = {n: i for i, n in enumerate(m.name for m in me.materials)}
STEEL_D, BRIGHT, STEEL, EYEW, BLACK, RED, YEL = (M["al_k_steel_dark"], M["al_k_steel_bright"], M["al_k_steel"], M["al_w_eye_white"],
                                                  M["al_k_black"], M["al_k_red"], M["al_k_yellow"])
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()

# --- 1. take the old head off: every loose piece whose lowest point is above the neck rod's shoulder ---
seen, gone = set(), []
for v in list(bm.verts):
    if v.index in seen: continue
    stack, comp = [v], []
    seen.add(v.index)
    while stack:
        a = stack.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); stack.append(b)
    if min(x.co.z for x in comp) >= 1.56: gone += comp
bmesh.ops.delete(bm, geom=gone, context="VERTS")
rod = max((v for v in bm.verts if abs(v.co.x + 4.86) < 0.03 and abs(v.co.y - 4.35) < 0.05), key=lambda v: v.co.z)
TOP = rod.co.z                                   # the neck rod's top: the head rests on it
CX, CY = rod.co.x, rod.co.y

# --- 2. helpers: build in the head's own frame (x its right, y forward, z up) and place it facing world -Y ---
def W(p): return Vector((CX - p[0], CY - p[1], TOP + p[2]))
def vert(p): return bm.verts.new(W(p))
def finish(faces, mi, smooth=False):
    for f in faces: f.material_index = mi; f.smooth = smooth
    bmesh.ops.recalc_face_normals(bm, faces=faces)
def sphere(c, rx, ry, rz, mi, seg=18, rings=10):
    top = vert((c[0], c[1], c[2] + rz)); bot = vert((c[0], c[1], c[2] - rz)); ring = []
    for r in range(1, rings):
        th = math.pi * r / rings
        ring.append([vert((c[0] + rx * math.sin(th) * math.cos(math.tau * k / seg), c[1] + ry * math.sin(th) * math.sin(math.tau * k / seg),
                           c[2] + rz * math.cos(th))) for k in range(seg)])
    fs = [bm.faces.new((top, ring[0][(k + 1) % seg], ring[0][k])) for k in range(seg)]
    for a, b in zip(ring, ring[1:]):
        fs += [bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for k in range(seg)]
    fs += [bm.faces.new((bot, ring[-1][k], ring[-1][(k + 1) % seg])) for k in range(seg)]
    finish(fs, mi, True)
def box(lo, hi, mi, bevel=0.0):
    vs = [vert((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    fs = [bm.faces.new([vs[i] for i in f]) for f in q]
    finish(fs, mi)
    if bevel:
        es = list({e for f in fs for e in f.edges})
        res = bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, affect="EDGES", profile=0.5)
        for f in res["faces"]: f.material_index = mi; f.smooth = True
def cyl(a, b, r, mi, seg=14, cap=True):
    A, B = Vector(a), Vector(b); d = (B - A).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
    ra = [vert(A + (s * math.cos(math.tau * k / seg) + t * math.sin(math.tau * k / seg)) * r) for k in range(seg)]
    rb = [vert(B + (s * math.cos(math.tau * k / seg) + t * math.sin(math.tau * k / seg)) * r) for k in range(seg)]
    fs = [bm.faces.new((ra[k], ra[(k + 1) % seg], rb[(k + 1) % seg], rb[k])) for k in range(seg)]
    if cap: fs += [bm.faces.new(ra[::-1]), bm.faces.new(rb)]
    finish(fs, mi, True)
def run(pts, r, mi, seg=6):
    for p, q in zip(pts, pts[1:]): cyl(p, q, r, mi, seg, False)

# --- 3. the head ---
box((-0.085, -0.06, -0.012), (0.085, 0.07, 0.014), STEEL, 0.006)            # neck plate, sunk a little onto the rod's top
Z0 = 0.014                                                                   # everything else rests on the plate
sphere((0, -0.01, Z0 + 0.12), 0.115, 0.105, 0.097, STEEL, 22, 12)             # skull
for sx in (-1, 1):                                                           # ear rings: a disc of steel with a dark hollow
    c = (sx * 0.108, -0.01, Z0 + 0.205)
    cyl((c[0], c[1] - 0.014, c[2]), (c[0], c[1] + 0.014, c[2]), 0.049, STEEL, 20)
    cyl((c[0], c[1] + 0.0135, c[2]), (c[0], c[1] + 0.0155, c[2]), 0.031, BLACK, 20)
box((-0.07, -0.01, Z0), (0.07, 0.165, Z0 + 0.105), STEEL_D, 0.016)           # muzzle frame
box((-0.05, 0.158, Z0 + 0.012), (0.05, 0.171, Z0 + 0.044), BRIGHT)           # teeth plate
for k in range(-3, 4): box((k * 0.0135 - 0.0008, 0.1705, Z0 + 0.012), (k * 0.0135 + 0.0008, 0.1722, Z0 + 0.044), BLACK)
sphere((0, 0.163, Z0 + 0.085), 0.024, 0.014, 0.015, BLACK, 12, 6)            # nose block
for sx in (-1, 1): sphere((sx * 0.088, 0.0, Z0 + 0.034), 0.011, 0.011, 0.011, BRIGHT, 8, 5)   # jaw hinge bolts
EZ = Z0 + 0.13                                                               # eye height
cyl((0.047, 0.065, EZ - 0.03), (0.047, 0.092, EZ), 0.007, STEEL_D, 8)        # kept eye (its right) on its stalk
sphere((0.047, 0.108, EZ), 0.034, 0.03, 0.034, EYEW, 14, 8)
sphere((0.052, 0.136, EZ), 0.014, 0.008, 0.015, BLACK, 8, 5)
sphere((-0.047, 0.098, EZ), 0.031, 0.008, 0.031, BLACK, 14, 6)               # torn-out eye: dark socket,
run([(-0.047, 0.07, EZ - 0.03), (-0.052, 0.098, EZ - 0.012), (-0.04, 0.115, EZ - 0.006)], 0.0055, STEEL_D, 6)   # bent stalk stub,
run([(-0.05, 0.1, EZ - 0.004), (-0.062, 0.118, EZ - 0.04), (-0.058, 0.13, Z0 + 0.106)], 0.0035, RED, 4)         # and two wires hanging down
run([(-0.042, 0.1, EZ - 0.002), (-0.032, 0.12, EZ - 0.036), (-0.038, 0.14, Z0 + 0.106)], 0.0035, YEL, 4)
bm.to_mesh(me); bm.free(); me.update()

# --- 4. the sticky note, stuck on the muzzle's front ---
tex = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/w_note.png"   # painted by art/breakroom-style script: make_note.py next to this file
img = bpy.data.images.get("al_w_note")
if img: bpy.data.images.remove(img)
img = bpy.data.images.load(tex, check_existing=False); img.name = "al_w_note"; img.pack()
mat = bpy.data.materials.get("al_w_note") or bpy.data.materials.new("al_w_note")
mat.use_nodes = True; mat.diffuse_color = (0.95, 0.85, 0.4, 1.0)
nt = mat.node_tree; node = nt.nodes.get("note_tex") or nt.nodes.new("ShaderNodeTexImage"); node.name = "note_tex"; node.image = img
nt.links.new(node.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
old = bpy.data.objects.get("al_w_endo_note")
if old: bpy.data.objects.remove(old)
nm = bpy.data.meshes.new("al_w_endo_note"); nb = bmesh.new()
w, h, t = 0.052, 0.044, 0.0012
qs = [nb.verts.new((x, y, z)) for x in (-w, w) for y in (0, t) for z in (-h, h)]
for f_ in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]: nb.faces.new([qs[i] for i in f_])
uv = nb.loops.layers.uv.new("UVMap")
bmesh.ops.recalc_face_normals(nb, faces=nb.faces)
for f_ in nb.faces:                                              # the +y face carries the writing: map it to the whole picture
    for l in f_.loops:
        l[uv].uv = (1 - (l.vert.co.x + w) / (2 * w), (l.vert.co.z + h) / (2 * h))
nb.to_mesh(nm); nb.free(); nm.materials.append(mat)
note = bpy.data.objects.new("al_w_endo_note", nm); bpy.data.scenes["ALLEY"].collection.objects.link(note)
# faces toward the head's front (world -Y); sits on the muzzle's front, a little crooked
front = W((0.0, 0.1725, 0.0))
note.location = Vector((front.x, front.y, TOP + Z0 + 0.065))
note.rotation_mode = "XYZ"; note.rotation_euler = (math.radians(-4), math.radians(-7), math.pi)
result = {"removed_verts": len(gone), "top": TOP, "head_at": [CX, CY], "verts": len(me.vertices)}
