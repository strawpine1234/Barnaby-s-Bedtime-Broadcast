# Joint rig for the black moth-animatronic. exec()'d by moth.py when MOTH_RIG=1 (it shares moth.py's globals).
# Same convention as the Barn cast (alley_cast.py): a tree of empties named moth_<joint>, every part hung on one,
# rotating an empty turns everything below it about its pivot. Left is -X, the figure faces -Y.
import json
from mathutils import Matrix

JOINTS = {}   # name -> (parent, world pivot at rest)
def J(name, parent, pivot):
    JOINTS[name] = (parent, Vector(pivot))

J("root", None, (0, 0, 0))
J("chest", "root", (0, 0.0, 1.46))              # waist: bends the whole upper body
J("neck", "chest", HP)                          # the hinge under the skull: head, eyes and the antenna roots
for sx, sd in ((-1, "l"), (1, "r")):
    J("thigh_" + sd, "root", (0.11 * sx, 0.02, 1.32))
    J("shin_" + sd, "thigh_" + sd, (0.21 * sx, -0.30, 0.78))
    J("foot_" + sd, "shin_" + sd, (0.19 * sx, 0.14, 0.40))
    J("arm_" + sd, "chest", (0.29 * sx, 0.0, 2.08))
    J("fore_" + sd, "arm_" + sd, (0.38 * sx, 0.0, 1.62))
    J("hand_" + sd, "fore_" + sd, (0.35 * sx, -0.12, 0.90))
    J("wing_" + sd, "chest", (0.12 * sx, 0.17, 2.08))
    J("ant_" + sd, "neck", (0.08 * sx, -0.11, 2.515))
    J("ant_tip_" + sd, "ant_" + sd, (0.28 * sx, -0.07, 2.975))

nodes = {}
for name, (par, p) in JOINTS.items():      # dict keeps insertion order: parents come first
    e = bpy.data.objects.new("moth_" + name, None)
    e.empty_display_type = "ARROWS"; e.empty_display_size = 0.07
    link(e); e.location = p; nodes[name] = e
    if par:
        e.parent = nodes[par]; e.matrix_parent_inverse = Matrix.Translation(-JOINTS[par][1])
bpy.context.view_layer.update()

def centre(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8

def under_head(o):
    p = o.parent
    while p:
        if p == rig: return True
        p = p.parent
    return False

def classify(o):
    c = centre(o); sd = "l" if c.x < 0 else "r"; ax = abs(c.x)
    z = o.get("hz", c.z)            # hydraulic rods: judged by their upper end, so one assembly rides one joint
    if o.name.startswith("wing"):
        return "wing_" + sd
    if c.z > 2.55 and ax < 0.7 and c.y < 0.25:      # antennae (their tips sit a little behind the head)
        return ("ant_tip_" if ax > 0.25 else "ant_") + sd
    if c.y > 0.135 and c.z > 0.3:
        return "wing_" + sd
    if ax > 0.26 and z > 0.5:
        return ("arm_" if z >= 1.62 else "fore_" if z > 0.90 else "hand_") + sd
    if z < 1.45 and ax > 0.04:
        return ("thigh_" if z >= 0.78 else "shin_" if z >= 0.40 else "foot_") + sd
    return "chest" if c.z >= 1.46 else "root"

rig.parent = nodes["neck"]; rig.matrix_parent_inverse = Matrix.Translation(-JOINTS["neck"][1])
counts = {}
for o in list(bpy.data.objects):
    if o.type not in ("MESH", "CURVE") or o.parent is not None or max(o.dimensions) > 20:
        continue                                # floor, backdrop, lights, cameras, the empties, head parts (their rig is moved)
    j = classify(o)
    o.parent = nodes[j]; o.matrix_parent_inverse = Matrix.Translation(-JOINTS[j][1])
    counts[j] = counts.get(j, 0) + 1
bpy.context.view_layer.update()
print("RIG parts per joint:", json.dumps(counts, sort_keys=True))

def godot(v): return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]
json.dump({n: {"parent": JOINTS[n][0], "pivot_godot": godot(JOINTS[n][1]), "pivot_blender": [round(x, 4) for x in JOINTS[n][1]]}
           for n in JOINTS}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), PREFIX + "_joints.json"), "w"), indent=1)

def pose(angles):
    """angles: joint -> (x, y, z) degrees. Zero everything first."""
    for e in nodes.values(): e.rotation_euler = (0, 0, 0)
    for n, a in angles.items(): nodes[n].rotation_euler = tuple(math.radians(v) for v in a)

# A test pose that moves every kind of joint, to prove the rig bends where it should.
POSE_TEST = {
    "chest": (14, 0, 0), "neck": (26, 0, 10),
    "arm_l": (-60, 0, 0), "fore_l": (-55, 0, 0), "hand_l": (-20, 0, 0),
    "arm_r": (18, 0, -8), "fore_r": (28, 0, 0),
    "thigh_r": (-32, 0, 0), "shin_r": (45, 0, 0), "foot_r": (-15, 0, 0),
    "wing_l": (0, 38, 0), "wing_r": (0, -38, 0),
    "ant_l": (0, 0, 18), "ant_tip_r": (0, 0, -25),
}

if os.environ.get("MOTH_DEBUG"):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.parent and o.parent.name.startswith("moth_") and max(o.dimensions) < 0.03 and o.name.startswith("ball"):
            c = centre(o); print("SMALLBALL", o.name, o.parent.name, [round(x, 2) for x in c], o.get("hz"), [m.name for m in o.data.materials])

if os.environ.get("MOTH_DEBUG") == "float":
    pose(POSE_TEST); bpy.context.view_layer.update()
    boxes = []
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and max(o.dimensions) < 20:
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            boxes.append((o, lo, hi))
    def gap(a, b):
        d = Vector((max(a[1].x - b[2].x, b[1].x - a[2].x, 0), max(a[1].y - b[2].y, b[1].y - a[2].y, 0), max(a[1].z - b[2].z, b[1].z - a[2].z, 0)))
        return d.length
    for a in boxes:
        if max(a[0].dimensions) > 0.06: continue
        best = min(gap(a, b) for b in boxes if b[0] is not a[0])
        if best > 0.012:
            print("FLOAT", a[0].name, a[0].parent.name if a[0].parent else None, round(best, 3), [m.name for m in a[0].data.materials] if a[0].type == "MESH" else "", [round(x, 2) for x in (a[1] + a[2]) / 2])
    pose({})
