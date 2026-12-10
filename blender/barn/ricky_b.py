"""Ricky part B: feathers (body, neck hackles, thighs, wings, tail). Run after ricky_a.py."""
import math, random
import bpy, bmesh, numpy as np
from mathutils import Vector
import sculpt_lib as S

sc = bpy.data.scenes["RICKY"]
rnd = random.Random(11)
for o in [o for o in sc.objects if o.name.startswith("ricky_f_")]:
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith("r_feather")]:
    bpy.data.materials.remove(m)

# --- feather material: vertex colour with a soft sheen ---
fm = bpy.data.materials.new("r_feather")
fm.use_nodes = True
nt = fm.node_tree
bs = nt.nodes["Principled BSDF"]
col = nt.nodes.new("ShaderNodeVertexColor"); col.layer_name = "Col"
nt.links.new(col.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.42
for k in ("Sheen Weight", "Coat Weight"):
    if k in bs.inputs: bs.inputs[k].default_value = 0.35 if k.startswith("Sheen") else 0.15
fm.use_backface_culling = False

def lin(c):
    return tuple(max(0.0, v) ** 2.2 for v in c) + (1.0,)

class Pile:
    """All feathers of one region, one mesh."""
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.layer = self.bm.loops.layers.color.new("Col")
        self.vc = {}
    def strip(self, centre, side, tangent_fn, length, width, n_len, root_col, tip_col, lift=0.02, curl=0.0, profile=None, up=None):
        """A feather: centre(s) -> point, side(s) -> unit width vector. Three vertices a row."""
        rows = []
        for i in range(n_len + 1):
            s = i / n_len
            p = centre(s)
            w = width * (profile(s) if profile else (4 * s * (1 - s) ** 1.2 * 1.14 if s > 0.02 else 0.12))
            sd = side(s)
            nrm = up(s) if up else Vector((0, 0, 1))
            row = [self.bm.verts.new(p - sd * w), self.bm.verts.new(p + nrm * 0.0015), self.bm.verts.new(p + sd * w)]
            # a slight ridge down the middle
            row[1].co = p + nrm * 0.0035
            k = min(1.0, s * 1.15)
            c = tuple(root_col[j] + (tip_col[j] - root_col[j]) * k for j in range(3))
            edge = tuple(v * 0.82 for v in c)
            self.vc[row[0]] = edge; self.vc[row[1]] = c; self.vc[row[2]] = edge
            rows.append(row)
        for r0, r1 in zip(rows, rows[1:]):
            for a in range(2):
                self.bm.faces.new((r0[a], r0[a + 1], r1[a + 1], r1[a]))
    def finish(self):
        bm = self.bm
        for f in bm.faces:
            f.smooth = True
            for l in f.loops:
                l[self.layer] = lin(self.vc[l.vert])
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me); bm.free()
        me.materials.append(fm)
        ob = bpy.data.objects.new(self.name, me)
        sc.collection.objects.link(ob)
        return ob

def jit(c, a=0.1):
    f = 1 + rnd.uniform(-a, a)
    return tuple(min(1.0, v * f) for v in c)

# --- sample the core: points with spacing, normals ---
core = bpy.data.objects["ricky_body"]
me = core.data
me.calc_loop_triangles()
V = np.array([v.co[:] for v in me.vertices])
T = np.array([t.vertices[:] for t in me.loop_triangles])
A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
nrm = np.cross(B - A, C - A)
area = np.linalg.norm(nrm, axis=1) / 2
nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1)[:, None], 1e-12)
prob = area / area.sum()

def sample(count, accept, spacing_fn, tries=60000):
    out, grid = [], {}
    idx = np.random.RandomState(5).choice(len(T), size=tries, p=prob)
    r = np.random.RandomState(6).dirichlet((1, 1, 1), size=tries)
    pts = A[idx] * r[:, :1] + B[idx] * r[:, 1:2] + C[idx] * r[:, 2:]
    for p, n in zip(pts, nrm[idx]):
        if not accept(p, n):
            continue
        sp = spacing_fn(p)
        key = (int(p[0] // sp), int(p[1] // sp), int(p[2] // sp))
        near = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if (q - p).dot(q - p) < sp * sp:
                            near = True; break
                    if near: break
                if near: break
            if near: break
        if near:
            continue
        grid.setdefault(key, []).append(p)
        out.append((Vector(p), Vector(n)))
        if len(out) >= count:
            break
    return out

def along_surface(p, n, prefer=Vector((0, 0, -1))):
    """Unit direction on the tangent plane pointing 'down' (or the preferred way)."""
    t = prefer - n * prefer.dot(n)
    if t.length < 0.2:
        t = Vector((0, 1, 0)) - n * n.y
    return t.normalized()

def body_feather(pile, p, n, L, W, root, tip, down=Vector((0, 0, -1)), tilt=0.02, n_len=4):
    t = along_surface(p, n, down)
    sd0 = n.cross(t).normalized()
    p0 = p - n * 0.009
    def centre(s):
        return p0 + t * (L * s) + n * (tilt * s ** 1.3 + 0.0)
    pile.strip(centre, lambda s: sd0, None, L, W, n_len, jit(root), jit(tip), up=lambda s: n)

# regions
chest = Pile("ricky_f_body")
def reg_body(p, n):
    return 0.40 < p[2] < 0.80 and not (p[2] > 0.74 and p[1] < -0.07 and abs(p[0]) < 0.09 and False)
for p, n in sample(900, lambda p, n: 0.40 < p[2] < 0.76 and not (abs(p[0]) > 0.04 and p[2] < 0.46), lambda p: 0.042):
    front = p[1] < -0.06
    root = (0.30, 0.08, 0.03)
    tip = (0.70, 0.30, 0.07) if front else (0.55, 0.16, 0.05)
    body_feather(chest, p, n, 0.115 if p[2] > 0.5 else 0.10, 0.034, root, tip, tilt=0.024)
chest.finish()

hack = Pile("ricky_f_hackle")
for p, n in sample(260, lambda p, n: p[2] > 0.74 and (p[1] > -0.2 or p[2] < 0.93), lambda p: 0.026):
    body_feather(hack, p, n, 0.115 if p[2] < 0.9 else 0.06, 0.017, (0.55, 0.28, 0.04), (0.95, 0.62, 0.10), tilt=0.018, n_len=5)
hack.finish()

thigh = Pile("ricky_f_thigh")
for p, n in sample(160, lambda p, n: p[2] < 0.5 and abs(p[0]) > 0.04, lambda p: 0.04):
    body_feather(thigh, p, n, 0.085, 0.03, (0.25, 0.07, 0.02), (0.5, 0.17, 0.05), tilt=0.02)
thigh.finish()

# --- tail: nine sickle feathers arching up and back, black with a green gleam ---
tail = Pile("ricky_f_tail")
def tail_feather(spread, lenscale, droop, col_tip):
    base = Vector((spread * 0.04, 0.17, 0.60))
    L = 0.5 * lenscale
    def centre(s):
        a = s * L
        x = base.x + spread * 0.55 * a * a * 2.0
        y = base.y + 0.55 * a + 0.35 * a * a
        z = base.z + 0.95 * a - (0.6 + droop) * a * a
        return Vector((x, y, z))
    def side(s):
        return Vector((1, 0, 0.0))
    tail.strip(centre, side, None, L, 0.028 + 0.01 * lenscale, 12,
               (0.03, 0.06, 0.04), col_tip,
               profile=lambda s: (0.55 + 1.5 * s) * (1 - s ** 3) if s < 1 else 0.0, up=lambda s: Vector((0, 1, 0.2)).normalized())
for i, (sp, ls, dr) in enumerate([(-1.0, 0.7, 0.6), (-0.7, 0.85, 0.9), (-0.4, 1.0, 1.1), (-0.15, 1.12, 1.3),
                                   (0.15, 1.12, 1.3), (0.4, 1.0, 1.1), (0.7, 0.85, 0.9), (1.0, 0.7, 0.6), (0.0, 0.95, 0.5)]):
    tail_feather(sp, ls, dr, (0.03 + 0.04 * (i % 3), 0.28 - 0.04 * (i % 2), 0.16))
tail.finish()

# --- wings: folded at the sides, coverts over long flight feathers ---
def wing(side):
    pile = Pile("ricky_f_wing_" + ("l" if side < 0 else "r"))
    shoulder = Vector((side * 0.165, -0.02, 0.69))
    # flight feathers: a fan hanging from shoulder, long, pointed, bronze-black
    for k in range(9):
        t = k / 8
        ln = 0.26 + 0.2 * math.sin(math.pi * (0.2 + 0.7 * t)) + 0.04 * t
        ang = (-0.15 + 0.4 * t)
        base = shoulder + Vector((side * 0.012, 0.03 + 0.1 * t, -0.1 - 0.03 * t))
        def centre(s, base=base, ln=ln, ang=ang):
            return base + Vector((side * (0.045 + 0.06 * s * s) * (1 - 0.0), 0.0 + ang * s * 0.6 + 0.13 * s * 0.0, -ln * s))
        pile.strip(centre, lambda s: Vector((0, 1, 0)) if True else None, None, ln, 0.026, 8,
                   (0.2, 0.07, 0.03), (0.1 + 0.02 * k, 0.07, 0.05),
                   up=lambda s: Vector((side, 0, 0)))
    # covert rows: short rounded feathers
    for row in range(4):
        for k in range(6):
            base = shoulder + Vector((side * 0.035, -0.03 + k * 0.032, -0.02 - row * 0.065))
            def centre(s, base=base):
                return base + Vector((side * 0.022 * s, 0.0, -0.1 * s))
            pile.strip(centre, lambda s: Vector((0, 1, 0)), None, 0.1, 0.022, 4,
                       (0.35, 0.1, 0.03), (0.72 - 0.05 * row, 0.3 - 0.04 * row, 0.08), up=lambda s: Vector((side, 0, 0)))
    return pile.finish()
wing(-1); wing(1)
result = {"tris": sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH"),
          "feathers_tris": sum(len(o.data.polygons) for o in sc.objects if o.name.startswith("ricky_f_"))}
