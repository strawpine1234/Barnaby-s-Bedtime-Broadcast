"""Lists the pieces of the maintenance room that nothing holds up. Run in the open Blender after alley_blockout.py or
alley_export.py. Every object is split into its separate pieces; a piece is held if it touches (within TOL) the floor,
a wall or another held piece. result["floating"] groups what is left: object, pieces, middle (sketch px, height m),
size and the gap to the nearest held thing."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S, TOL = 0.035, 0.004
ROOM = (Vector((-9.1, 0.9, -0.2)), Vector((-1.4, 5.4, 3.3)))
MINE = ("al_w_", "al_spare_")

def islands(o):
    me = o.data; pts = [o.matrix_world @ v.co for v in me.vertices]
    top = list(range(len(pts)))
    def find(i):
        while top[i] != i: top[i] = top[top[i]]; i = top[i]
        return i
    for e in me.edges: top[find(e.vertices[0])] = find(e.vertices[1])
    groups = {}
    for f in me.polygons: groups.setdefault(find(f.vertices[0]), []).append(list(f.vertices))
    for faces in groups.values():
        ids = sorted({i for f in faces for i in f}); at = {i: k for k, i in enumerate(ids)}
        yield o.name, [pts[i] for i in ids], [[at[i] for i in f] for f in faces]

class Piece:
    def __init__(self, name, pts, faces):
        self.name, self.pts = name, pts
        self.lo = Vector([min(p[i] for p in pts) for i in range(3)]); self.hi = Vector([max(p[i] for p in pts) for i in range(3)])
        self.tree = BVHTree.FromPolygons(pts, faces)
        # corners, edge middles and face middles, so a large flat face touching a small thing is still found
        self.marks = pts + [sum((pts[i] for i in f), Vector()) / len(f) for f in faces] + \
                     [(pts[f[k]] + pts[f[k - 1]]) / 2 for f in faces for k in range(len(f))]
    def near(self, other):
        return all(self.lo[i] - TOL <= other.hi[i] and other.lo[i] - TOL <= self.hi[i] for i in range(3))
    def touches(self, other):
        if not self.near(other): return False
        if self.tree.overlap(other.tree): return True
        for a, b in ((self, other), (other, self)):
            for p in a.marks:
                if all(b.lo[i] - TOL <= p[i] <= b.hi[i] + TOL for i in range(3)) and b.tree.find_nearest(p, TOL)[0] is not None: return True
        return False

sc = bpy.data.scenes["ALLEY"]
fixed, loose = [], []
for o in sc.collection.all_objects:
    if o.type != "MESH" or not o.name.startswith("al_"): continue
    if o.name.startswith(MINE): loose += [Piece(*i) for i in islands(o)]
    else:
        corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if all(max(c[i] for c in corners) >= ROOM[0][i] and min(c[i] for c in corners) <= ROOM[1][i] for i in range(3)):
            fixed += [Piece(*i) for i in islands(o)]
held, rest, front = [], loose[:], fixed[:]
while front:
    new = [p for p in rest if any(p.touches(q) for q in front)]
    rest = [p for p in rest if p not in new]; held += new; front = new
clusters = []
while rest:
    group = [rest.pop()]
    for p in group:
        more = [q for q in rest if q.touches(p)]
        rest = [q for q in rest if q not in more]; group += more
    clusters.append(group)
report = []
for g in clusters:
    lo = Vector([min(p.lo[i] for p in g) for i in range(3)]); hi = Vector([max(p.hi[i] for p in g) for i in range(3)])
    gap = 9.0
    for p in g:
        for v in p.pts[::max(1, len(p.pts) // 60)]:
            for q in held + fixed:
                hit = q.tree.find_nearest(v, gap)
                if hit[0] is not None: gap = hit[3]
    mid = (lo + hi) / 2
    report.append({"object": g[0].name, "pieces": len(g), "px": [round(mid.x / S + 584), round(307 - mid.y / S)], "z": [round(lo.z, 2), round(hi.z, 2)],
                   "size": [round(v, 2) for v in hi - lo], "gap_mm": round(gap * 1000)})
report.sort(key=lambda r: (r["object"], -r["pieces"]))
result = {"floating": report, "held": len(held), "total": len(loose)}
