"""PROPOSED routes for the Tape 1 cast, drawn over the blockout plan (blender/preview/alley_routes.png).
Rebuilds the blockout, adds coloured lines, renders, then takes them away again. No game code reads this."""
exec(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/alley_blockout.py").read())

BARNABY = mat("r_barnaby", (0.05, 0.45, 0.95))
SALLY = mat("r_sally", (0.95, 0.2, 0.55))
RICKY = mat("r_ricky", (0.98, 0.75, 0.03))
HANK = mat("r_hank", (0.1, 0.85, 0.3))

def arrow(name, a, b, m, z):
    """A flat arrowhead halfway from a to b."""
    p, q = P(*a, z), P(*b, z); u = (q - p).normalized(); side = Vector((-u.y, u.x, 0)); mid = (p + q) / 2
    me = bpy.data.meshes.new(name)
    me.from_pydata([mid + u * 0.28, mid - u * 0.22 + side * 0.26, mid - u * 0.22 - side * 0.26], [], [(0, 1, 2)])
    link(name, me, m, "route")

def route(who, pts, m, z, dashed=False):
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        dashes(f"{who}{j}_", [a, b], m, 0.15, z, 10 if dashed else 9999, 6 if dashed else 0, "route")
        if math.dist(a, b) > 40: arrow(f"{who}_arrow{j}", a, b, m, z + 0.02)
    for k, a in enumerate(pts[1:-1]): cyl(f"{who}_joint{k}", P(*a, z), 0.075, 0.02, m, group="route")
    cyl(f"{who}_start", P(*pts[0], z + 0.03), 0.26, 0.02, m, group="route")
    cyl(f"{who}_end", P(*pts[-1], z + 0.03), 0.18, 0.02, m, group="route")

# where each one stops, from the user's handwriting (sketch pixels). R2 is 9 px west of the pen mark to clear the counter.
STOPS = {
    "B": [(1297, 146), (1135, 253), (677, 272), (702, 236), (477, 240)],
    "S": [(1230, 128), (189, 212), (298, 428), (510, 350), (399, 259), (606, 350)],
    "R": [(241, 126), (162, 441), (467, 466)],
    "H": [(848, 532), (886, 447), (771, 404), (521, 465)],
}
b1, b2, b3, b4, b5 = STOPS["B"]; s1, s2, s3, s4, s5, s6 = STOPS["S"]; r1, r2, r3 = STOPS["R"]; h1, h2, h3, h4 = STOPS["H"]

# Barnaby: stage, onto the lanes, through the break room into the rental, back out, then to your door
route("barnaby", [(1315, 330), (1315, 160), b1, b2, (1010, 271), (890, 271), (790, 207), (752, 207), (694, 238), b3, (694, 258), b4, (574, 242), (540, 228),
                  b5, (540, 228), (574, 250), (574, 402)], BARNABY, 3.60)
route("sally", [(1300, 292), (1275, 150), s1, (700, 134), (525, 150), (462, 150), (305, 150), s2, (298, 250), s3, (300, 440),
                (422, 440), (422, 385), s4, (484, 300), (436, 285), s5, (440, 232), (540, 228), (592, 250), s6, (596, 300),
                (596, 402)], SALLY, 3.62)
route("ricky", [(491, 160), (470, 112), r1, (162, 250), r2, (178, 415), (240, 415), (300, 466), r3, (487, 468)], RICKY, 3.64)
route("hank", [(1252, 464), (893, 512), h1, (895, 505), h2, h3, IN_AT], HANK, 3.66)
route("hank_under", TUNNEL, HANK, 3.68, dashed=True)

RED, WHITE = mat("r_stop", (0.9, 0.02, 0.02)), mat("r_num", (1.0, 1.0, 1.0))
for letter, spots in STOPS.items():
    for k, (px, py) in enumerate(spots):
        cyl(f"stop_{letter}{k}", P(px, py, 3.75), 0.3, 0.02, RED, seg=20, group="route")
        text(f"stop_num_{letter}{k}", f"{letter}{k + 1}", P(px, py, 3.8), 0.3, WHITE, "route")

# key
slab("key_back", 176, 258, 296, 372, 3.69, 3.70, mat("r_key", (0.04, 0.04, 0.05)), "route")
for k, (name, m) in enumerate((("BARNABY", BARNABY), ("SALLY", SALLY), ("RICKY", RICKY), ("HANK", HANK))):
    y = 274 + k * 22
    slab(f"key_line{k}", 182, y - 3, 206, y + 3, 3.71, 3.72, m, "route")
    t = text(f"key_name{k}", name, P(213, y, 3.73), 0.45, INK, "route"); t.data.align_x = "LEFT"
t = text("key_note", "dashed = under\nthe floor", P(182, 362, 3.73), 0.25, INK, "route"); t.data.align_x = "LEFT"

shoot("top", 1820, 1000, "routes")
for o in list(sc.collection.all_objects):
    if o.name.startswith("route_"): bpy.data.objects.remove(o, do_unlink=True)

# the OUT hatch from the side, to compare with the drawing
cd = bpy.data.cameras.new("al_peek"); cd.type = "ORTHO"; cd.ortho_scale = 2.4; cd.clip_start = 0.05
c = bpy.data.objects.new("al_peek", cd); sc.collection.objects.link(c)
c.location = P(641, 465, 0.68); c.rotation_euler = (math.pi / 2, 0, math.pi); CAM_OBJ["peek"] = c
hidden = [o for o in sc.collection.all_objects if o.name.startswith(("al_ball_return", "al_desk"))]
for o in hidden: o.hide_render = True
shoot("peek", 640, 420, "hatch_side")
for o in hidden: o.hide_render = False
bpy.data.objects.remove(c, do_unlink=True)
sc.camera = CAM_OBJ["top"]
result = {"objects": len(sc.collection.all_objects)}
