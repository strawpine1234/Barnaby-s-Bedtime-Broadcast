"""The Staff Room: behind the East Hall's staff door, full of tools, with a sheet-metal
vent whose cover can be pried off. The cover and the crowbar are separate models the
game places itself; the duct stands open at the front in the room model.

Room metres: x -1.8..1.8, y 0..3.4 (the door is in the west wall at y 1.7), height 2.7.
"""
import math
import random

from bbb_lib import ball, box, mat, ring, rod
from bbb_rooms import iron, litter, paint, room, wall_mat, wood

W, D, H = 3.6, 3.4, 2.7
# Where the duct is on the back wall, and the cover that closes it.
VENT = (0.9, 3.4, 0.95)
DUCT = (0.72, 0.42, 0.46) # outer width, height, depth into the room
CRATE_AT = (1.2, 1.05, 0.935) # the crowbar on the workbench
MEMO_AT = (0.9, 3.33, 0.95)


def steel():
    return mat("tin", (0.28, 0.27, 0.25), rough=0.35, metal=1, grime=0.7, scale=10)


def red():
    return paint("tool_red", (0.3, 0.06, 0.05))


def hammer(x, y, z, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    rod((x, y, z), (x + c * 0.3, y + s * 0.3, z), 0.014, wood())
    box((x + c * 0.3, y + s * 0.3, z), (0.05, 0.1, 0.045), steel(), rot=(0, 0, turn), bevel=0.004)


def spanner(x, y, z, turn=0.0, length=0.28):
    c, s = math.cos(turn), math.sin(turn)
    box((x + c * length / 2, y + s * length / 2, z), (length, 0.03, 0.012), steel(), rot=(0, 0, turn), bevel=0.003)
    for k in (0, 1):
        ring((x + c * length * k, y + s * length * k, z), 0.026, 0.01, steel())


def can(x, y, z, colour, r=0.07, h=0.17):
    rod((x, y, z), (x, y, z + h), r, paint("can_" + str(colour), colour))
    rod((x, y, z + h), (x, y, z + h + 0.008), r * 0.9, steel())


def cam_S():
    room("S", W, D, H, wall_mat("pantry", (0.17, 0.165, 0.14)), paint("concrete", (0.13, 0.125, 0.115)))
    rng = random.Random(97)
    # --- Workbench along the east wall, a pegboard above it.
    box((1.42, 1.15, 0.9), (0.72, 1.9, 0.07), wood(), name="bench")
    for y in (0.25, 2.05):
        for x in (1.14, 1.7):
            box((x, y, 0.43), (0.07, 0.07, 0.86), wood(), name="bench_leg")
    box((1.42, 1.15, 0.3), (0.64, 1.8, 0.04), wood(), name="bench_shelf")
    box((1.42, 0.9, 0.15), (0.5, 0.5, 0.26), paint("toolbox", (0.12, 0.14, 0.1)), name="bench_box")
    # A vise at the near end.
    box((1.5, 0.35, 1.0), (0.14, 0.12, 0.14), iron(), name="vise")
    rod((1.43, 0.35, 1.0), (1.2, 0.35, 1.0), 0.014, iron())
    ball((1.18, 0.35, 1.0), 0.03, iron())
    hammer(1.35, 1.55, 0.945, 2.0)
    spanner(1.5, 1.8, 0.94, 1.2)
    spanner(1.25, 0.7, 0.94, -0.5, 0.22)
    can(1.55, 2.05, 0.935, (0.2, 0.17, 0.09))
    box((1.7, 1.15, 1.75), (0.03, 2.2, 0.9), wood(), name="pegboard")
    for k in range(10):
        for j in range(5):
            ball((1.683, 0.15 + k * 0.2, 1.4 + j * 0.2), 0.008, mat("peg", (0.01, 0.008, 0.006), rough=1, bump_strength=0))
    # Tools hung on it.
    for y, z, turn in ((0.4, 1.9, 1.2), (0.7, 2.05, 0.0), (1.0, 1.95, -0.7), (1.35, 2.0, 0.3), (1.7, 1.85, -1.0)):
        rod((1.66, y, z), (1.66, y, z - 0.38), 0.011, steel())
        rod((1.66, y, z - 0.38), (1.66, y + 0.03, z - 0.45), 0.02, steel(), r2=0.026)
    for y in (0.5, 1.1, 1.7):
        ring((1.66, y, 1.55), 0.05, 0.01, steel(), rot=(0, math.pi / 2, 0))
        rod((1.66, y, 1.6), (1.66, y, 1.5), 0.008, wood())
    # A saw, and a coil of cord on a hook.
    box((1.66, 0.55, 1.35), (0.02, 0.5, 0.1), steel(), rot=(0.1, 0, 0), name="saw")
    rod((1.66, 0.8, 1.22), (1.66, 0.8, 1.1), 0.03, wood())
    ring((1.66, 1.5, 1.2), 0.12, 0.018, paint("cord", (0.03, 0.03, 0.035)), rot=(0, math.pi / 2, 0))
    ring((1.66, 1.5, 1.2), 0.09, 0.018, paint("cord", (0.03, 0.03, 0.035)), rot=(0, math.pi / 2, 0))
    # --- Shelf rack against the back wall, west half.
    for x in (-1.6, -0.4):
        for y in (3.15, 3.38):
            rod((x, y, 0), (x, y, 2.2), 0.018, iron())
    for z in (0.4, 0.95, 1.5, 2.05):
        box((-1.0, 3.26, z), (1.3, 0.28, 0.025), iron(), name="rack_board")
    colours = [(0.3, 0.07, 0.05), (0.08, 0.12, 0.2), (0.2, 0.17, 0.09), (0.1, 0.16, 0.1)]
    for z in (0.42, 0.97, 1.52):
        for k in range(5):
            can(-1.5 + k * 0.24, 3.26 + rng.uniform(-0.04, 0.04), z, rng.choice(colours), r=rng.uniform(0.05, 0.08), h=rng.uniform(0.12, 0.22))
    for k in range(3):
        box((-1.35 + k * 0.4, 3.26, 2.15), (0.3, 0.22, 0.16), paint("carton", (0.22, 0.17, 0.1)), rot=(0, 0, rng.uniform(-0.05, 0.05)))
    # --- Red rolling tool chest in the north-west corner... a little out from the wall.
    box((-1.3, 2.35, 0.55), (0.62, 0.48, 0.9), red(), name="chest")
    for k in range(4):
        box((-1.3 + 0.0, 2.108, 0.2 + k * 0.2), (0.5, 0.012, 0.15), paint("drawer", (0.34, 0.08, 0.06)), bevel=0.004, name="drawer")
        box((-1.3, 2.098, 0.2 + k * 0.2), (0.2, 0.012, 0.02), steel(), bevel=0.003)
    box((-1.3, 2.35, 1.03), (0.66, 0.52, 0.04), paint("chest_top", (0.22, 0.05, 0.04)), name="chest_lid")
    for x in (-1.55, -1.05):
        for y in (2.2, 2.5):
            rod((x, y, 0.03), (x, y, 0.1), 0.04, iron())
    hammer(-1.45, 2.3, 1.08, 0.4)
    # --- A ladder against the west wall, north of the door.
    for y in (2.9, 3.2):
        rod((-1.78, y, 0), (-1.62, y - 0.0, 2.0), 0.022, wood())
    for k in range(7):
        z = 0.25 + k * 0.28
        rod((-1.77 + 0.16 * z / 2.0, 2.9, z), (-1.77 + 0.16 * z / 2.0, 3.2, z), 0.016, wood())
    # --- Barrels and planks, sawhorses in the middle of the floor.
    for x, y in ((-1.4, 0.35), (-0.85, 0.3)):
        rod((x, y, 0), (x, y, 0.85), 0.26, paint("barrel", (0.1, 0.14, 0.17)), verts=28)
        for z in (0.15, 0.7):
            ring((x, y, z), 0.262, 0.015, iron())
    for y in (0.7, 1.3):
        box((-0.15, y, 0.42), (0.06, 0.06, 0.84), wood(), rot=(0.0, 0.25, 0.0), name="horse_leg")
        box((-0.15, y, 0.84), (0.05, 0.55, 0.05), wood(), name="horse")
    for k in range(3):
        box((-0.15, 1.0 + rng.uniform(-0.03, 0.03), 0.89 + k * 0.035), (0.14, 1.45, 0.03), wood(), name="plank",
            rot=(0, 0, rng.uniform(-0.06, 0.06)))
    # --- A hard hat and a lamp on a hook, wires across the ceiling.
    ball((-0.1, 3.3, 1.9), (0.13, 0.13, 0.09), paint("hat", (0.4, 0.34, 0.06)))
    rod((-0.1, 3.3, 2.4), (-0.1, 3.3, 2.0), 0.008, iron())
    # --- The vent: a sheet-metal duct on the back wall, open at the front.
    vx, vy, vz = VENT
    dw, dh, dd = DUCT
    zinc = mat("duct", (0.2, 0.2, 0.2), rough=0.45, metal=0.9, grime=0.6, scale=9)
    t = 0.025
    box((vx, vy - dd / 2, vz + dh / 2 - t / 2), (dw, dd, t), zinc, bevel=0.003, name="duct_top")
    box((vx, vy - dd / 2, vz - dh / 2 + t / 2), (dw, dd, t), zinc, bevel=0.003, name="duct_floor")
    for s in (-1, 1):
        box((vx + s * (dw / 2 - t / 2), vy - dd / 2, vz), (t, dd, dh), zinc, bevel=0.003, name="duct_side")
    # A flange round the open front, where the cover sits.
    for s in (-1, 1):
        box((vx + s * (dw / 2 + 0.02), vy - dd + 0.01, vz), (0.05, 0.02, dh + 0.1), zinc, bevel=0.002, name="flange")
    for s in (-1, 1):
        box((vx, vy - dd + 0.01, vz + s * (dh / 2 + 0.02)), (dw + 0.1, 0.02, 0.05), zinc, bevel=0.002, name="flange")
    # --- Mess: a few bolts and offcuts on the floor, a rag by the bench.
    for _ in range(14):
        x, y = rng.uniform(-1.6, 1.0), rng.uniform(0.3, 3.0)
        box((x, y, 0.01), (rng.uniform(0.03, 0.07), rng.uniform(0.03, 0.07), 0.02), steel(), rot=(0, 0, rng.uniform(0, 3)), bevel=0.003, name="scrap")
    litter(3.4, 3.2, 20, 98)


def crowbar():
    """A pry bar lying along y on its side, hooked at both ends, on its own origin."""
    bar = mat("crowbar", (0.2, 0.05, 0.04), rough=0.35, metal=1, grime=0.5, scale=8)
    rod((0, -0.3, 0.014), (0, 0.3, 0.014), 0.014, bar)
    rod((0, 0.3, 0.014), (0.0, 0.345, 0.045), 0.014, bar, r2=0.011)
    rod((0, 0.345, 0.045), (0.0, 0.37, 0.09), 0.011, bar, r2=0.006)
    rod((0, -0.3, 0.014), (0.0, -0.33, 0.012), 0.016, bar)
    box((0, -0.35, 0.014), (0.03, 0.05, 0.012), bar, rot=(0.2, 0, 0), bevel=0.001)


def vent_cover():
    """The louvred cover plate, standing on the wall side: 0.8 wide, 0.5 tall, centred on its origin."""
    zinc = mat("duct", (0.2, 0.2, 0.2), rough=0.45, metal=0.9, grime=0.6, scale=9)
    box((0, 0, 0), (0.8, 0.02, 0.5), zinc, bevel=0.003, name="cover")
    dark = mat("slot", (0.01, 0.01, 0.01), rough=1, bump_strength=0)
    for k in range(7):
        box((0, -0.012, -0.18 + k * 0.06), (0.64, 0.006, 0.026), dark, bevel=0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            ball((sx * 0.35, -0.012, sz * 0.2), 0.016, iron())
            box((sx * 0.35, -0.0135, sz * 0.2), (0.022, 0.003, 0.004), dark, bevel=0)
