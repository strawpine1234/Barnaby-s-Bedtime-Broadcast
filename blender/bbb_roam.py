"""First-person views for the after-hours objectives.

Every room is seen from its near wall at eye height in one wide image. The game
darkens it and adds the flashlight, so these are lit as if by that flashlight.
"""
import math
import random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import bbb_mess
import bbb_rooms
import bbb_staff
from bbb_cast import hide
from bbb_lib import ball, blood_cloth, box, fresh_scene, lamp, mat, ring, rod
from bbb_rooms import (cables, crate, curtain, doorway, iron, litter, paint, paper, poster, put, room, strip_light, wall_mat, wood)

SIZE = (1920, 720)


def cam_6():
    """Supper Set: a painted kitchen where Wallace cooked."""
    room("6", 6.4, 6.2, 3.1, paint("supper_wall", (0.2, 0.22, 0.15)), paint("supper_floor", (0.16, 0.14, 0.1)))
    for i in range(9):
        for j in range(8):
            if (i + j) % 2:
                box((-2.85 + i * 0.71, 0.4 + j * 0.75, 0.002), (0.7, 0.74, 0.004), paint("tile_dark", (0.07, 0.05, 0.045)), bevel=0)
    # Prep table, with a cloth hanging low enough to hide behind.
    box((-1.5, 4.5, 0.92), (2.1, 0.95, 0.08), wood())
    for x in (-2.45, -0.55):
        for y in (4.1, 4.9):
            box((x, y, 0.45), (0.09, 0.09, 0.9), wood())
    curtain(-2.5, -0.5, 4.02, 0.93, (0.22, 0.19, 0.13), seed=61, z0=0.12)
    rng = random.Random(62)
    tin = mat("tin", (0.28, 0.27, 0.25), rough=0.35, metal=1, grime=0.7, scale=10)
    for k in range(6):
        rng.uniform(.06, .22), rng.uniform(.07, .13) # Drawn still: the pans below keep their sizes.
    bbb_rooms.bbb_goods.table_setting(-2.4, 4.45, 0.96)
    # Stove with a hood, hanging pans, shelves.
    box((1.7, 5.75, 0.5), (1.3, 0.8, 1.0), paint("stove", (0.24, 0.22, 0.17)))
    box((1.7, 5.33, 0.45), (0.9, 0.04, 0.5), mat("oven", (0.01, 0.01, 0.01), rough=0.2, bump_strength=0))
    rod((1.2, 5.3, 0.78), (2.2, 5.3, 0.78), 0.018, tin)
    for x in (1.4, 2.0):
        for y in (5.55, 5.95):
            ring((x, y, 1.01), 0.13, 0.014, iron())
    rod((1.4, 5.6, 1.03), (1.4, 5.6, 1.3), 0.2, tin, r2=0.22)
    bbb_rooms.bbb_fixtures.vent_hood()
    rod((-2.6, 4.6, 2.35), (0.1, 4.6, 2.35), 0.016, iron())
    for k in range(7):
        x, r = -2.4 + k * 0.38, rng.uniform(.1, .18)
        rod((x, 4.6, 2.33), (x, 4.6, 2.05), 0.009, iron())
        rod((x, 4.57, 2.05 - r), (x, 4.63, 2.05 - r), r, tin)
    for z in (1.5, 1.95):
        box((-0.6, 6.05, z), (1.9, 0.25, 0.04), wood())
        for k in range(8):
            x = -1.4 + k * 0.23
            rod((x, 6.03, z + 0.02), (x, 6.03, z + rng.uniform(.13, .26)), rng.uniform(.05, .08), paint(*rng.choice([("jar_a", (0.25, 0.1, 0.05)), ("jar_b", (0.2, 0.2, 0.12)), ("jar_c", (0.32, 0.26, 0.15))])))
    box((0.55, 6.17, 1.55), (0.5, 0.02, 0.65), paper(), bevel=0, name="chart")
    for k, c in enumerate(((0.35, 0.04, 0.03), (0.05, 0.1, 0.3), (0.4, 0.3, 0.05))):
        ball((0.4 + k * 0.15, 6.15, 1.62), (0.045, 0.012, 0.045), paint("chart_%d" % k, c))
    doorway(2.75, 6.2, w=0.7)
    litter(6, 5.8, 45, 63)


def cam_P():
    """Pantry: tight, full of shelves."""
    room("P", 4.6, 5.2, 2.7, wall_mat("pantry", (0.19, 0.17, 0.12)), paint("concrete", (0.13, 0.125, 0.115)))
    rng = random.Random(71)

    def shelf(x0, x1, y, along_x=True):
        # Groceries face into the room: forward from the back wall, inward from the sides.
        turn = -math.pi / 2 if along_x else (0.0 if y < 0 else math.pi)
        for z in (0.35, 0.9, 1.45, 2.0):
            mid = ((x0 + x1) / 2, y, z) if along_x else (y, (x0 + x1) / 2, z)
            box(mid, (x1 - x0, 0.5, 0.04) if along_x else (0.5, x1 - x0, 0.04), wood())
            line = (lambda u: (u, y)) if along_x else (lambda u: (y, u))
            # The side runs stop short of the back run, which crosses their far ends.
            bbb_rooms.bbb_goods.stock(x0, x1, line, z + 0.02, turn, rng)
        for u in (x0, x1):
            for v in (y - 0.23, y + 0.23):
                at = (u, v) if along_x else (v, u)
                rod((*at, 0), (*at, 2.4), 0.022, iron())

    shelf(-2.1, 1.1, 4.85)
    shelf(1.6, 4.5, -2.0, along_x=False)
    shelf(1.6, 4.5, 2.0, along_x=False)
    for x, y in ((1.6, 4.8), (1.5, 4.2)):
        for k in range(3):
            ball((x, y, 0.16 + k * 0.2), (0.3, 0.22, 0.14), hide("sack_flour", (0.32, 0.28, 0.2)))
    rod((0, 3, 2.7), (0, 3, 2.35), 0.008, iron())
    litter(3.4, 4.8, 35, 72)


def cam_G():
    """Generator Room: the generator, the fuse board and the transmitter."""
    room("G", 6, 5.8, 3, wall_mat("plant", (0.16, 0.16, 0.14)), paint("concrete", (0.13, 0.125, 0.115)))
    bbb_rooms.bbb_fixtures.generator()
    bbb_rooms.bbb_fixtures.fuse_board()
    bbb_rooms.bbb_fixtures.transmitter() # Still on.
    cables([[(-0.1, 4.4, 0.03), (0.4, 3.9, 0.03), (1.1, 4.5, 0.03), (1.8, 4.9, 0.1)], [(0.75, 5.6, 1.0), (0.6, 5.3, 0.3), (0.2, 4.9, 0.03), (-0.2, 4.7, 0.3)]])
    litter(5.6, 5.4, 30, 82)


def locker(x, y, s):
    """Tall staff locker against a side wall. s is the wall's side."""
    body = paint("locker", (0.12, 0.17, 0.19))
    box((x, y, 1.0), (0.5, 0.62, 2.0), body, bevel=0.01)
    box((x - s * 0.26, y, 1.0), (0.015, 0.54, 1.88), paint("locker_door", (0.15, 0.21, 0.23)), bevel=0.01)
    for k in range(5):
        box((x - s * 0.272, y, 1.55 + k * 0.06), (0.012, 0.34, 0.022), mat("void", (0.0015, 0.001, 0.001), rough=1, bump_strength=0), bevel=0)
    ball((x - s * 0.285, y - 0.2, 1.05), 0.025, iron())


def build(name):
    bbb_rooms.DRESS_FORMS = False
    try:
        if name in ("6", "P", "G", "S"):
            {"6": cam_6, "P": cam_P, "G": cam_G, "S": bbb_staff.cam_S}[name]()
            bbb_rooms.abandon()
        elif name == "B":
            _, sides, main = bbb_rooms.booth()
            for key in sides:
                bbb_rooms.booth_state(sides, main, key, 0, 0)
        else:
            for ob in bbb_rooms.ROOMS[name]().values():
                ob.hide_render = True
            if name in ("4A", "7A"):
                s = 1 if name == "4A" else -1
                locker(s * 1.18, 5.0, s)
    finally:
        bbb_rooms.DRESS_FORMS = True
    # Keep the floor clear wherever the game puts something or someone.
    x, y, _ = HUNTER[name]
    places = [(x, y, 0.65), (x, y + 0.9, 0.6), (x * 0.5, 3.5, 0.6), (x, y - 0.5, 0.6)]
    places += [(p[0], p[1], 0.3) for p in ITEMS.get(name, []) + FORMS.get(name, [])]
    if name in MEMO:
        places.append((MEMO[name][0], MEMO[name][1], 0.3))
    if name in HIDES:
        (cx, cy, _), (sx, sy, _) = HIDES[name]
        places.append((cx, cy, max(sx, sy) / 2 + 0.2))
    bbb_mess.clear_around(places)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= 0.12
    data = bpy.data.cameras.new("eye")
    data.lens = 16
    eye = bpy.data.objects.new("eye", data)
    scene.collection.objects.link(eye)
    eye.location = (0, 0.3 if name != "B" else 0, 1.55)
    eye.rotation_euler = (math.radians(85), 0, 0)
    scene.camera = eye
    # The flashlight itself, held just beside the head, plus a little bounce.
    lamp((0.25, eye.location.y - 0.1, 1.45), (0, 5, 1.1), 150, (1, 0.93, 0.78), size=0.12)
    lamp((0, 2.6, 2.4), (0, 4.5, 0.8), 9, (1, 0.9, 0.75), size=1.6)
    return scene


# Where things can be, in each room's own metres.
HUNTER = {"1A": (0.3, 5.0, 0.32), "1B": (0.5, 4.1, 0), "2": (-0.1, 4.0, 0), "3": (-0.6, 4.0, 0), "4A": (0, 4.2, 0), "4B": (0, 3.5, 0),
          "5": (0.1, 4.1, 0), "6": (0.5, 4.1, 0), "7A": (0, 4.2, 0), "7B": (0, 3.5, 0), "P": (0, 3.8, 0), "G": (0.3, 4.0, 0), "S": (0.0, 2.2, 0), "B": (1.0, 3.0, 0)}
ITEMS = {"1A": [(-0.6, 3.9, .32), (1.5, 4.0, .32), (2.5, 4.6, .32)], "1B": [(-0.4, 4.0, 0), (1.9, 4.3, 0), (1.0, 5.8, 0)],
         "2": [(-1.2, 3.6, 0), (-0.5, 4.6, 0), (0.2, 3.5, 0), (0.75, 4.7, 0), (1.2, 3.7, 0)], "3": [(-1.5, 3.7, 0), (-0.2, 4.6, 0), (0.45, 3.5, 0)],
         "4A": [(-0.7, 3.6, 0), (0.6, 3.9, 0), (-0.5, 5.4, 0)], "5": [(-1.3, 3.6, 0), (0.6, 3.7, 0), (1.7, 4.2, 0)],
         "6": [(-1.1, 4.4, .97), (0.5, 3.7, 0), (1.6, 4.4, 0)], "7A": [(0.7, 3.6, 0), (-0.5, 3.9, 0), (0.5, 5.4, 0)],
         "P": [(-0.9, 3.7, 0), (0.1, 4.2, 0), (0.9, 3.6, 0)], "G": [(-0.4, 3.6, 0), (0.6, 4.4, 0), (1.5, 3.9, 0)]}
FORMS = {"1A": [(2.2, 5.6, .32), (-0.5, 5.9, .32)], "1B": [(2.0, 5.0, 0), (-0.6, 6.4, 0), (1.5, 7.2, 0)], "2": [(-1.5, 4.9, 0), (0.35, 5.2, 0), (-0.6, 5.2, 0)],
         "3": [(-1.2, 4.9, 0), (0.5, 5.2, 0)], "4A": [(-0.9, 6.0, 0), (0.6, 6.8, 0)], "5": [(-1.9, 4.4, 0), (1.5, 4.9, 0), (-0.3, 4.9, 0)],
         "6": [(0.5, 5.3, 0), (2.5, 4.9, 0)], "7A": [(0.9, 6.0, 0), (-0.5, 6.8, 0)], "P": [(1.2, 4.4, 0), (-1.2, 4.4, 0)], "G": [(1.1, 5.1, 0), (0.1, 5.3, 0)]}
MEMO = {"1A": (1.2, 6.8, 1.6), "2": (-0.9, 5.9, 1.2), "3": (0.9, 5.9, 1.75), "5": (0.15, 5.9, 2.2), "6": (-1.7, 6.1, 1.3), "P": (1.45, 5.1, 1.5), "G": (-0.5, 5.7, 1.7), "S": bbb_staff.MEMO_AT}
# Hiding places: centre and size.
HIDES = {"1A": ((-2.3, 5.3, 0.6), (1.9, 2, 0.7)), "1B": ((-3.3, 8.7, 1.7), (2.2, 0.2, 3.2)), "2": ((2.0, 5.0, 0.7), (1.2, 1, 1.4)),
         "3": ((1.9, 4.7, 0.3), (2.2, 1.9, 0.6)), "4A": ((1.18, 5, 1), (0.5, 0.62, 2)), "7A": ((-1.18, 5, 1), (0.5, 0.62, 2)),
         "5": ((1.7, 5.4, 1.2), (2.2, 0.5, 1.5)), "6": ((-1.5, 4.3, 0.5), (2.1, 0.6, 0.9)), "G": ((-1.5, 4.7, 0.7), (2.2, 1.2, 1.2)),
         "B": ((0, 2.4, 0.75), (2.0, 0.9, 0.5))}


def to_px(scene, p):
    q = world_to_camera_view(scene, scene.camera, Vector(p))
    return q.x * SIZE[0], (1 - q.y) * SIZE[1], q.z


def spots(name):
    """Screen positions for the game, all in pixels of the wide image."""
    scene = bpy.context.scene
    bpy.context.view_layer.update()

    def point(p):
        x, y, depth = to_px(scene, p)
        return [round(x), round(y), round(SIZE[0] * scene.camera.data.lens / 36 / depth)]  # pixels per metre

    def rect(centre, size):
        pts = [to_px(scene, [c + s * k / 2 for c, s, k in zip(centre, size, (a, b, c2))]) for a in (-1, 1) for b in (-1, 1) for c2 in (-1, 1)]
        x0, x1 = max(0, min(p[0] for p in pts)), min(SIZE[0], max(p[0] for p in pts))
        y0, y1 = max(0, min(p[1] for p in pts)), min(SIZE[1], max(p[1] for p in pts))
        return [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]

    h = HUNTER[name]
    out = {"hunter": rect((h[0], h[1], h[2] + 1.1), (1.2, 0.4, 2.2)), "items": [point(p) for p in ITEMS.get(name, [])],
           "forms": [point(p) for p in FORMS.get(name, [])]}
    if name in MEMO:
        out["memo"] = point(MEMO[name])
    if name in HIDES:
        out["hide"] = rect(*HIDES[name])
    return out


# --- Things the game draws on top -------------------------------------------

def form(blood=False):
    cloth = bbb_rooms.bbb_props.linen()
    # The odd one out: something has soaked through the cloth.
    bbb_rooms.bbb_props.dress_form(0, 0, cloth, blood=blood_cloth(2) if blood else None)


def sprite_crate():
    crate(0, 0, 0, 0.42, 0.25)


def sprite_fuse(color):
    def make():
        rod((-0.13, 0, 0.07), (0.13, 0, 0.07), 0.055, mat("fuse_" + color, {"red": (0.5, 0.03, 0.02), "blue": (0.04, 0.12, 0.5), "yellow": (0.6, 0.42, 0.03)}[color], rough=0.3, grime=0.4))
        for s in (-1, 1):
            rod((s * 0.11, 0, 0.07), (s * 0.18, 0, 0.07), 0.06, mat("fuse_cap", (0.6, 0.42, 0.18), rough=0.3, metal=1, grime=0.5))
    return make


def sprite_toy():
    for k, (z, r, c) in enumerate(((0.05, 0.13, (0.3, 0.05, 0.04)), (0.12, 0.11, (0.38, 0.27, 0.06)), (0.19, 0.085, (0.05, 0.1, 0.2)), (0.25, 0.06, (0.07, 0.15, 0.08)))):
        ring((0, 0, z), r, 0.04 - k * 0.004, paint(("toy_red", "toy_yel", "toy_blue", "toy_grn")[k], c))
    ball((0, 0, 0.33), 0.045, paint("toy_red", (0.3, 0.05, 0.04)))


# The four lost toys of Tidy the Playroom: each its own, about a third of a metre.
def _toy_paint(name):
    return paint("toy_" + name, {"red": (0.42, 0.045, 0.03), "yel": (0.55, 0.36, 0.045), "blue": (0.04, 0.12, 0.33),
                                 "grn": (0.06, 0.22, 0.08), "cream": (0.6, 0.52, 0.34), "black": (0.02, 0.018, 0.016)}[name])


def toy_rings():
    """Stacking rings on a rocking base."""
    rod((0, 0, 0), (0, 0, 0.03), 0.15, wood(), r2=0.13)
    rod((0, 0, 0.02), (0, 0, 0.29), 0.018, wood())
    for z, r, thick, c in ((0.065, 0.1, 0.037, "red"), (0.13, 0.085, 0.032, "yel"), (0.185, 0.07, 0.028, "blue"), (0.232, 0.056, 0.024, "grn")):
        ring((0, 0, z), r, thick, _toy_paint(c))
    ball((0, 0, 0.292), 0.04, _toy_paint("red"))


def toy_train():
    """A wooden pull-along engine on its cord."""
    box((0, 0, 0.075), (0.3, 0.13, 0.035), _toy_paint("blue"), bevel=0.008)
    rod((-0.12, 0, 0.14), (0.045, 0, 0.14), 0.055, _toy_paint("red"))
    rod((-0.135, 0, 0.14), (-0.12, 0, 0.14), 0.045, _toy_paint("yel"))
    box((0.095, 0, 0.16), (0.1, 0.12, 0.135), _toy_paint("grn"), bevel=0.008)
    box((0.095, 0, 0.235), (0.125, 0.145, 0.02), _toy_paint("red"), bevel=0.008)
    for s in (-1, 1):
        box((0.095, s * 0.0615, 0.18), (0.055, 0.004, 0.05), _toy_paint("black"), bevel=0)
    rod((-0.085, 0, 0.18), (-0.085, 0, 0.255), 0.017, _toy_paint("black"), r2=0.027)
    ball((-0.015, 0, 0.19), 0.024, _toy_paint("yel"))
    for x, r in ((-0.095, 0.042), (0.0, 0.042), (0.105, 0.055)):
        for s in (-1, 1):
            rod((x, s * 0.068, r), (x, s * 0.092, r), r, wood())
            ball((x, s * 0.093, r), 0.012, _toy_paint("red"))
    rod((-0.15, 0, 0.07), (-0.21, -0.05, 0.008), 0.004, _toy_paint("cream"))
    ball((-0.215, -0.054, 0.016), 0.016, _toy_paint("red"))


def toy_box():
    """A jack-in-the-box, sprung open: a patched cloth star on a coil."""
    box((0, 0, 0.085), (0.17, 0.17, 0.17), _toy_paint("blue"), bevel=0.008)
    for x in (-0.085, 0.085):
        for y in (-0.085, 0.085):
            rod((x, y, 0.004), (x, y, 0.166), 0.008, _toy_paint("yel"))
    for k in range(5):
        a = math.pi / 2 + k * math.tau / 5
        rod((0, -0.089, 0.085), (0.05 * math.cos(a), -0.089, 0.085 + 0.05 * math.sin(a)), 0.014, _toy_paint("yel"), r2=0.001)
    box((0, 0.125, 0.215), (0.17, 0.018, 0.17), _toy_paint("red"), rot=(-0.45, 0, 0), bevel=0.006)
    rod((0.085, 0, 0.09), (0.12, 0, 0.09), 0.007, iron())
    rod((0.12, 0, 0.09), (0.12, -0.04, 0.12), 0.007, iron())
    ball((0.12, -0.04, 0.12), 0.017, _toy_paint("red"))
    for k in range(5):
        ring((0.003 * k, -0.004 * k, 0.18 + k * 0.02), 0.032, 0.006, iron(), rot=(0.07 * k, 0.04 * k, 0))
    for k in range(5):
        a = math.pi / 2 + k * math.tau / 5
        end = (0.015 + 0.09 * math.cos(a), -0.02, 0.31 + 0.09 * math.sin(a))
        rod((0.015, -0.02, 0.31), end, 0.035, _toy_paint("yel"), r2=0.008)
        ball(end, 0.012, _toy_paint("red"))
    ball((0.015, -0.025, 0.31), 0.044, _toy_paint("cream"))
    for s in (-1, 1):
        ball((0.015 + s * 0.016, -0.067, 0.322), 0.007, _toy_paint("black"))


def toy_drum():
    """A tin drum with its two sticks laid across it."""
    rod((0, 0, 0.012), (0, 0, 0.15), 0.12, _toy_paint("red"), verts=28)
    for z in (0.018, 0.145):
        ring((0, 0, z), 0.12, 0.014, _toy_paint("yel"))
    rod((0, 0, 0.145), (0, 0, 0.158), 0.11, _toy_paint("cream"), verts=28)
    for k in range(10):
        a, b = k * math.tau / 10, (k + 0.5) * math.tau / 10
        low, high = (0.124 * math.cos(a), 0.124 * math.sin(a), 0.03), (0.124 * math.cos(b), 0.124 * math.sin(b), 0.133)
        rod(low, high, 0.004, _toy_paint("cream"))
        rod(high, (0.124 * math.cos(a + math.tau / 10), 0.124 * math.sin(a + math.tau / 10), 0.03), 0.004, _toy_paint("cream"))
    for s in (-1, 1):
        rod((-0.15, s * 0.07, 0.17), (0.13, -s * 0.05, 0.18), 0.008, wood())
        ball((0.138, -s * 0.054, 0.181), 0.021, wood())


def sprite_tape():
    box((0, 0, 0.11), (0.36, 0.07, 0.21), paint("tape", (0.03, 0.03, 0.033)), rot=(-0.2, 0, 0.15))
    box((0, -0.045, 0.13), (0.22, 0.01, 0.1), paper(), rot=(-0.2, 0, 0.15), bevel=0)


def sprite_clapper():
    brass = mat("brass", (0.5, 0.32, 0.09), rough=0.3, metal=1, grime=0.7)
    rod((-0.12, 0, 0.06), (0.1, 0, 0.07), 0.018, brass)
    ball((0.13, 0, 0.07), 0.065, brass)
    ring((-0.14, 0, 0.06), 0.03, 0.01, brass, rot=(math.pi / 2, 0, 0))


def sprite_page():
    for k in range(3):
        box((k * 0.012, 0, 0.14), (0.2, 0.004, 0.28), paper(), rot=(-0.25, 0.05 * k, 0.1 * k - .1), bevel=0)
    for k in range(8):
        box((0, -0.03, 0.22 - k * 0.022), (0.14, 0.004, 0.006), paint("ink", (0.04, 0.03, 0.03)), rot=(-0.25, 0.04, 0), bevel=0)


def sprite_battery():
    for s in (-1, 1):
        rod((s * 0.05, 0, 0), (s * 0.05, 0, 0.15), 0.042, mat("cell", (0.5, 0.2, 0.03), rough=0.35, grime=0.4))
        rod((s * 0.05, 0, 0.15), (s * 0.05, 0, 0.17), 0.016, iron())


def sprite_wrench():
    steel = mat("tin", (0.28, 0.27, 0.25), rough=0.35, metal=1, grime=0.7, scale=10)
    box((0, 0, 0.05), (0.3, 0.03, 0.045), steel, rot=(0, -0.12, 0))
    ring((0.18, 0, 0.07), 0.045, 0.02, steel, rot=(math.pi / 2, 0, 0))
    ring((-0.18, 0, 0.03), 0.035, 0.016, steel, rot=(math.pi / 2, 0, 0))


# name: (builder, metres the square picture covers)
SPRITES = {"form": (form, 2.0), "form_blood": (lambda: form(True), 2.0), "crate": (sprite_crate, 0.8), "toy": (sprite_toy, 0.6), "toy0": (toy_rings, 0.6), "toy1": (toy_train, 0.6), "toy2": (toy_box, 0.6), "toy3": (toy_drum, 0.6), "tape": (sprite_tape, 0.6),
           "fuse_red": (sprite_fuse("red"), 0.6), "fuse_blue": (sprite_fuse("blue"), 0.6), "fuse_yellow": (sprite_fuse("yellow"), 0.6),
           "clapper": (sprite_clapper, 0.6), "page": (sprite_page, 0.6), "battery": (sprite_battery, 0.6), "wrench": (sprite_wrench, 0.6),
           "crowbar": (bbb_staff.crowbar, 0.8), "vent_cover": (bbb_staff.vent_cover, 1.0)}


def sprite_scene(name):
    make, span = SPRITES[name]
    scene = fresh_scene("SPRITE")
    make()
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 512 if span > 1 else 256
    data = bpy.data.cameras.new("eye")
    data.type, data.ortho_scale = "ORTHO", span
    eye = bpy.data.objects.new("eye", data)
    scene.collection.objects.link(eye)
    tilt = 0.12 if span < 1 else 0.0
    eye.location = (0, -5 * math.cos(tilt), span / 2 * 0.96 + 5 * math.sin(tilt))
    eye.rotation_euler = (math.pi / 2 - tilt, 0, 0)
    scene.camera = eye
    lamp((0.4, -3, span * 0.8), (0, 0, span * 0.3), 60 if span > 1 else 55, (1, 0.93, 0.78), size=0.3)
    return scene
