"""Barnaby's Bowling Barn: the Scorekeeper's Booth, the player's seat.

A half-circle panorama like the Tape 2 booth: the central steel door is straight ahead
(on the far wall), the large window onto the West Lanes is on the left. Everything that
moves is a separate group, so render_barn_office.py can render it as its own layer.
"""
import math
import random

import bpy

import bbb_barn_cast
import bbb_lib
from bbb_lib import ball, box, camera, empty, fresh_scene, lamp, mat, ring, rod

BOOTH_SIZE = (1920, 720)
BOOTH_LON, BOOTH_LAT = (-90.0, 90.0), (-38.0, 29.5)
EYE = (0.0, 0.0, 1.25)
# Room: x -2.2..2.2, y -1.2..3.4. Door in the far wall, window in the left wall.
ROOM_X, FRONT_Y, BACK_Y, CEIL = 2.2, 3.4, -1.2, 2.8
DOOR_X, DOOR_H = 0.8, 2.3
WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1 = 0.5, 2.9, 0.85, 2.4
CRACK_AT = (1.7, 1.85) # Where the glass takes its pecks: y, z.


def pixel(point):
    """Where a point lands in the panorama, in pixels."""
    d = point_in_camera(point)
    lon = math.degrees(math.atan2(d[0], -d[2]))
    lat = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
    u = (lon - BOOTH_LON[0]) / (BOOTH_LON[1] - BOOTH_LON[0])
    v = (lat - BOOTH_LAT[0]) / (BOOTH_LAT[1] - BOOTH_LAT[0])
    return u * BOOTH_SIZE[0], (1 - v) * BOOTH_SIZE[1]


def point_in_camera(point):
    cam = bpy.context.scene.camera
    return cam.matrix_world.inverted() @ bbb_lib.Vector(point)


# --- Materials --------------------------------------------------------------

def timber(key="timber", color=(0.2, 0.045, 0.03)):
    return mat("barn_" + key, color, rough=0.45, grime=0.12, scale=4, bump_strength=0.3)


def pine():
    return mat("barn_pine", (0.3, 0.16, 0.07), rough=0.35, grime=0.1, scale=7, bump_strength=0.2)


def plate():
    return mat("barn_plate", (0.42, 0.44, 0.47), rough=0.3, metal=1.0, grime=0.2, scale=10)


def dark_steel():
    return mat("barn_dark_steel", (0.1, 0.105, 0.115), rough=0.35, metal=1.0, grime=0.15, scale=10)


def brassy():
    return mat("barn_brass", (0.62, 0.4, 0.12), rough=0.22, metal=1.0, grime=0.1, scale=8)


def glow(name, color, strength=6.0):
    return mat(name, color, rough=0.4, emit=strength, grime=0, bump_strength=0)


def lino(a=(0.9, 0.87, 0.78), b=(0.45, 0.04, 0.04), scale=3.0, name="barn_lino"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.5
    coord = nt.nodes.new("ShaderNodeNewGeometry")
    check = nt.nodes.new("ShaderNodeTexChecker")
    check.inputs["Color1"].default_value = (*a, 1)
    check.inputs["Color2"].default_value = (*b, 1)
    check.inputs["Scale"].default_value = scale
    nt.links.new(coord.outputs["Position"], check.inputs["Vector"])
    nt.links.new(check.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# --- Capturing groups of objects ---------------------------------------------

class Group(list):
    pass


class grab:
    """with grab() as g: ... collects every object made inside the block."""

    def __enter__(self):
        self.before = set(bpy.context.scene.objects)
        self.group = Group()
        return self.group

    def __exit__(self, *exc):
        self.group.extend(o for o in bpy.context.scene.objects if o not in self.before)


# --- The room -----------------------------------------------------------------

def room():
    wall = timber()
    trim = timber("trim", (0.18, 0.04, 0.025))
    box((0, 1.1, -0.05), (ROOM_X * 2, 4.6, 0.1), pine(), bevel=0, name="floor")
    box((0, 1.1, CEIL + 0.05), (ROOM_X * 2, 4.6, 0.1), timber("ceiling", (0.2, 0.05, 0.03)), bevel=0, name="ceiling")
    box((0, BACK_Y, 1.4), (ROOM_X * 2, 0.1, 2.8), wall, bevel=0)
    # Right wall: vertical boards, a scoreboard and a trophy shelf are added by props().
    box((ROOM_X, 1.1, 1.4), (0.14, 4.6, 2.8), wall, bevel=0, name="wall_right")
    for k in range(12):
        box((ROOM_X - 0.075, BACK_Y + 0.2 + k * 0.4, 1.4), (0.02, 0.06, 2.8), trim, bevel=0, name="batten")
    # Far wall with the doorway.
    for s in (-1, 1):
        box((s * (DOOR_X + ROOM_X) / 2, FRONT_Y, 1.4), (ROOM_X - DOOR_X, 0.14, 2.8), wall, bevel=0, name="wall_front")
    box((0, FRONT_Y, (DOOR_H + CEIL) / 2), (DOOR_X * 2, 0.14, CEIL - DOOR_H), wall, bevel=0, name="wall_front_top")
    # Left wall with the window.
    box((-ROOM_X, (BACK_Y + WIN_Y0) / 2, 1.4), (0.14, WIN_Y0 - BACK_Y, 2.8), wall, bevel=0, name="wall_left")
    box((-ROOM_X, (WIN_Y1 + FRONT_Y) / 2, 1.4), (0.14, FRONT_Y - WIN_Y1, 2.8), wall, bevel=0, name="wall_left")
    box((-ROOM_X, (WIN_Y0 + WIN_Y1) / 2, WIN_Z0 / 2), (0.14, WIN_Y1 - WIN_Y0, WIN_Z0), wall, bevel=0, name="wall_left_low")
    box((-ROOM_X, (WIN_Y0 + WIN_Y1) / 2, (WIN_Z1 + CEIL) / 2), (0.14, WIN_Y1 - WIN_Y0, CEIL - WIN_Z1), wall, bevel=0, name="wall_left_high")
    # Window frame and sill, and a wide outside ledge.
    frame = pine()
    for y in (WIN_Y0, WIN_Y1):
        box((-ROOM_X + 0.05, y, (WIN_Z0 + WIN_Z1) / 2), (0.1, 0.08, WIN_Z1 - WIN_Z0 + 0.08), frame, name="frame")
    for z in (WIN_Z0, WIN_Z1):
        box((-ROOM_X + 0.05, (WIN_Y0 + WIN_Y1) / 2, z), (0.1, WIN_Y1 - WIN_Y0 + 0.08, 0.08), frame, name="frame")
    box((-ROOM_X + 0.05, (WIN_Y0 + WIN_Y1) / 2, WIN_Z0 - 0.03), (0.34, WIN_Y1 - WIN_Y0 + 0.16, 0.05), frame, name="sill")
    box((-ROOM_X - 0.22, (WIN_Y0 + WIN_Y1) / 2, WIN_Z0 - 0.04), (0.4, WIN_Y1 - WIN_Y0 + 0.1, 0.07), pine(), name="ledge")
    # Ceiling beams.
    for y in (-0.5, 0.8, 2.1, 3.3):
        box((0, y, CEIL - 0.11), (ROOM_X * 2, 0.2, 0.22), timber("beam", (0.14, 0.03, 0.02)), name="beam")
    # Skirting.
    box((ROOM_X - 0.09, 1.1, 0.08), (0.04, 4.6, 0.16), trim, bevel=0, name="skirt")
    # Door frame with its guide rails.
    for s in (-1, 1):
        box((s * (DOOR_X + 0.06), FRONT_Y - 0.07, DOOR_H / 2), (0.12, 0.14, DOOR_H), dark_steel(), name="rail")
        for k in range(9):
            ball((s * (DOOR_X + 0.06), FRONT_Y - 0.15, 0.15 + k * 0.26), 0.014, plate(), name="rivet")
    box((0, FRONT_Y - 0.07, DOOR_H + 0.14), (DOOR_X * 2 + 0.28, 0.2, 0.28), dark_steel(), name="header")
    for k in range(8):
        ball((-DOOR_X + 0.1 + k * 0.2, FRONT_Y - 0.18, DOOR_H + 0.14), 0.015, plate(), name="rivet")
    # The big steel handle beside the door, on a cable over the header.
    box((DOOR_X + 0.42, FRONT_Y - 0.1, 1.3), (0.1, 0.06, 0.9), dark_steel(), name="handle_rail")
    rod((DOOR_X + 0.42, FRONT_Y - 0.2, 1.5), (DOOR_X + 0.42, FRONT_Y - 0.2, 1.0), 0.03, plate(), name="handle_post")
    rod((DOOR_X + 0.22, FRONT_Y - 0.2, 1.25), (DOOR_X + 0.62, FRONT_Y - 0.2, 1.25), 0.034, plate(), name="handle_bar")
    ball((DOOR_X + 0.22, FRONT_Y - 0.2, 1.25), 0.05, plate(), name="handle_end")
    ball((DOOR_X + 0.62, FRONT_Y - 0.2, 1.25), 0.05, plate(), name="handle_end")
    # The shutter lever beside the window.
    box((-ROOM_X + 0.1, 0.34, 1.3), (0.06, 0.2, 0.7), dark_steel(), name="lever_plate")
    rod((-ROOM_X + 0.15, 0.34, 1.62), (-ROOM_X + 0.4, 0.34, 1.1), 0.034, plate(), name="lever")
    ball((-ROOM_X + 0.4, 0.34, 1.1), 0.06, mat("barn_grip", (0.7, 0.04, 0.04), rough=0.3, grime=0, bump_strength=0), name="lever_grip")


def desk():
    wood = pine()
    box((0, 1.65, 0.74), (2.7, 0.95, 0.06), wood, name="desk_top")
    for x in (-1.25, 1.25):
        box((x, 1.65, 0.36), (0.1, 0.85, 0.72), wood, name="desk_leg")
    box((0, 2.08, 0.4), (2.5, 0.04, 0.66), wood, name="desk_back")
    # Phone, guest-book clipboard, score sheets, a mug.
    red = mat("barn_phone", (0.55, 0.04, 0.04), rough=0.3, grime=0, bump_strength=0)
    box((-0.85, 1.45, 0.8), (0.22, 0.2, 0.07), red, bevel=0.03, name="phone")
    rod((-0.97, 1.47, 0.88), (-0.73, 1.47, 0.88), 0.022, red, name="handset")
    box((-0.4, 1.3, 0.775), (0.26, 0.34, 0.012), pine(), rot=(0, 0, 0.2), name="clipboard")
    box((-0.4, 1.3, 0.783), (0.2, 0.28, 0.004), mat("barn_paper", (0.9, 0.88, 0.8), rough=0.9, grime=0, bump_strength=0), rot=(0, 0, 0.2), bevel=0, name="paper")
    rng = random.Random(3)
    for k in range(5):
        box((0.1 + rng.uniform(-0.1, 0.1), 1.35 + rng.uniform(-0.1, 0.1), 0.772 + k * 0.002), (0.21, 0.29, 0.002),
            mat("barn_paper", (0.9, 0.88, 0.8), rough=0.9, grime=0, bump_strength=0), rot=(0, 0, rng.uniform(-0.5, 0.5)), bevel=0, name="score_sheet")
    rod((0.55, 1.5, 0.77), (0.55, 1.5, 0.86), 0.04, mat("barn_mug", (0.9, 0.88, 0.8), rough=0.2, grime=0, bump_strength=0), name="mug")
    # A little brass bell on the corner, as at any scorer's table.
    rod((-1.15, 1.9, 0.77), (-1.15, 1.9, 0.8), 0.06, brassy(), r2=0.045, name="bell_base")
    ball((-1.15, 1.9, 0.84), (0.05, 0.05, 0.045), brassy(), name="bell")


def chute():
    """The ball-return chute set into the desk: a dark hood with a hinged steel cover. Returns the cover parts."""
    box((1.0, 1.75, 0.8), (0.46, 0.5, 0.1), dark_steel(), name="chute_hood", bevel=0.03)
    ball((1.0, 1.75, 0.78), (0.17, 0.2, 0.1), mat("barn_hole", (0.004, 0.004, 0.005), rough=0.5, grime=0, bump_strength=0), name="chute_mouth")
    ball((1.0, 1.58, 0.87), (0.17, 0.02, 0.1), plate(), name="chute_cover_front") # Hole's dark; the cover is a dome.
    ball((0.95, 1.85, 0.835), (0.07, 0.07, 0.07), mat("barn_ball", (0.07, 0.1, 0.45), rough=0.12, grime=0, bump_strength=0), name="resting_ball")


def concourse():
    """What lies beyond the central door: the Main Concourse."""
    box((0, 7.0, -0.05), (10, 7.4, 0.1), lino(), bevel=0, name="conc_floor")
    box((0, 10.6, 1.8), (10, 0.2, 4.2), timber("conc_wall", (0.22, 0.05, 0.03)), bevel=0, name="conc_far")
    for s in (-1, 1):
        box((s * 5.0, 7.0, 1.8), (0.2, 7.4, 4.2), timber("conc_wall", (0.22, 0.05, 0.03)), bevel=0, name="conc_side")
    box((0, 7.0, 3.9), (10, 7.4, 0.1), timber("ceiling", (0.2, 0.05, 0.03)), bevel=0, name="conc_ceiling")
    # Neon star and pin signs on the far wall, never words.
    pink = glow("neon_pink", (1.0, 0.18, 0.45), 9)
    blue = glow("neon_blue", (0.15, 0.55, 1.0), 9)
    gold = glow("neon_gold", (1.0, 0.7, 0.15), 9)
    for k, (x, m_) in enumerate(((-3.2, pink), (0, gold), (3.2, blue))):
        ring((x, 10.45, 2.8), 0.55, 0.035, m_, rot=(math.pi / 2, 0, 0), name="neon_ring")
        for a in range(5):
            ang = a * 2 * math.pi / 5 + math.pi / 2
            rod((x, 10.45, 2.8), (x + math.cos(ang) * 0.5, 10.45, 2.8 + math.sin(ang) * 0.5), 0.025, m_, name="neon_star")
    # Bales and a rail, so it reads as a barn.
    hay = mat("barn_hay", (0.8, 0.6, 0.2), rough=0.9, grime=0.1, scale=30, bump_strength=0.6)
    for x, y in ((-3.6, 5.5), (-3.6, 6.5), (3.6, 6.2), (3.6, 7.2)):
        box((x, y, 0.3), (0.9, 0.55, 0.6), hay, name="bale")
    for x in (-1.6, 1.6):
        lamp((x, 6.5, 3.5), (x, 7.5, 0), 220, (1, 0.82, 0.55), size=1.0)


def lanes():
    """What lies beyond the window: the West Lanes, six of them running away to their pins."""
    lane_wood = mat("barn_lane", (0.78, 0.55, 0.28), rough=0.12, grime=0.05, scale=14, bump_strength=0.05)
    dark = mat("barn_gutter", (0.02, 0.02, 0.025), rough=0.4, grime=0, bump_strength=0)
    hood = mat("barn_hood", (0.22, 0.04, 0.03), rough=0.3, grime=0.05, bump_strength=0)
    box((-10.2, 1.8, -0.06), (17, 8.0, 0.1), lino(name="barn_lino_b", a=(0.18, 0.18, 0.2), b=(0.5, 0.05, 0.05)), bevel=0, name="lane_floor")
    box((-15.0, 1.8, 2.2), (0.2, 8.0, 5.0), timber("conc_wall", (0.22, 0.05, 0.03)), bevel=0, name="lane_far")
    box((-10.2, 1.8, 4.7), (17, 8.0, 0.1), timber("ceiling", (0.12, 0.03, 0.02)), bevel=0, name="lane_ceiling")
    pin = mat("barn_pin", (0.94, 0.93, 0.88), rough=0.15, grime=0, bump_strength=0)
    stripe = mat("barn_pin_red", (0.7, 0.03, 0.03), rough=0.15, grime=0, bump_strength=0)
    for lane in range(6):
        y = -0.5 + lane * 1.1 # Lanes 1..6 run across y -1.05..5.55; the window sees the middle.
        box((-9.6, y, -0.015), (14.5, 0.95, 0.04), lane_wood, bevel=0.004, name="lane")
        for s in (-1, 1):
            box((-9.6, y + s * 0.52, -0.05), (14.5, 0.14, 0.05), dark, bevel=0, name="gutter")
        box((-2.9, y, -0.012), (0.04, 0.95, 0.002), mat("barn_foul", (0.05, 0.05, 0.05), rough=0.3, grime=0, bump_strength=0), bevel=0, name="foul_line")
        for k in range(7):
            box((-5.0 - k * 0.55, y + (k % 2 - 0.5) * 0.12, -0.005), (0.1, 0.03, 0.002), dark, rot=(0, 0, math.pi / 4), bevel=0, name="arrow")
        box((-14.0, y, 1.7), (1.0, 1.1, 1.0), hood, name="masking_unit")
        box((-14.4, y, 1.3), (0.1, 0.95, 0.5), dark, bevel=0, name="pit_curtain")
        for row, count in enumerate((4, 3, 2, 1)):
            for p in range(count):
                px, py = -13.2 - (3 - row) * 0.0 - row * 0.14, y + (p - (count - 1) / 2) * 0.15
                rod((px, py, 0.0), (px, py, 0.38), 0.03, pin, r2=0.035, name="pin")
                ball((px, py, 0.4), (0.03, 0.03, 0.04), pin, name="pin_head")
                ring((px, py, 0.31), 0.034, 0.005, stripe, name="pin_stripe")
        # Neon light strips above every lane.
        strip = glow("neon_strip", (0.7, 0.85, 1.0), 4)
        box((-8.0, y, 3.4), (14, 0.06, 0.06), strip, bevel=0, name="lane_neon")
        box((-14.0, y, 2.45), (1.0, 0.04, 0.05), glow("neon_lane", (1.0, 0.55, 0.15), 5), bevel=0, name="lane_sign")
    lamp((-7.0, 1.7, 4.4), (-7.0, 1.7, 0), 700, (0.9, 0.93, 1.0), size=6)
    lamp((-13.0, 1.7, 3.0), (-13.0, 1.7, 0.2), 500, (1, 0.85, 0.6), size=3)


def glass_and_cracks():
    """The window glass, and four stages of cracking around the spot Ricky pecks."""
    with grab() as glass:
        g = mat("barn_glass", (0.85, 0.95, 1.0), rough=0.02, grime=0, bump_strength=0)
        bsdf = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Transmission Weight"].default_value = 1.0
        bsdf.inputs["IOR"].default_value = 1.05
        box((-ROOM_X + 0.04, (WIN_Y0 + WIN_Y1) / 2, (WIN_Z0 + WIN_Z1) / 2), (0.01, WIN_Y1 - WIN_Y0, WIN_Z1 - WIN_Z0), g, bevel=0, name="glass")
    rng = random.Random(8)
    white = mat("barn_crack", (0.95, 0.97, 1.0), rough=0.3, emit=0.8, grime=0, bump_strength=0)
    stages = []
    spokes = [(a + rng.uniform(-0.25, 0.25), rng.uniform(0.35, 0.8)) for a in [k * math.tau / 9 for k in range(9)]]
    for stage in range(1, 5):
        with grab() as g_:
            reach = 0.25 + 0.38 * stage
            for a, length in spokes[: 3 + 2 * stage]:
                length *= reach
                pts = [(0.0, 0.0)]
                for step in range(1, 4):
                    t = step / 3
                    jig = rng.uniform(-0.06, 0.06)
                    pts.append((math.cos(a + jig) * length * t, math.sin(a + jig) * length * t))
                for p, q in zip(pts, pts[1:]):
                    mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                    ln = math.hypot(q[0] - p[0], q[1] - p[1])
                    ang = math.atan2(q[1] - p[1], q[0] - p[0])
                    box((-ROOM_X + 0.05, CRACK_AT[0] + mid[0], CRACK_AT[1] + mid[1]), (0.004, ln, 0.006), white, rot=(ang, 0, 0), bevel=0, name="crack")
            ring((-ROOM_X + 0.05, CRACK_AT[0], CRACK_AT[1]), 0.05 * stage, 0.004, white, rot=(0, math.pi / 2, 0), name="crack_ring")
        stages.append(g_)
    return glass, stages


def shutter():
    """A steel roller shutter, shown fully shut."""
    with grab() as g:
        y0, y1 = WIN_Y0 - 0.02, WIN_Y1 + 0.02
        z0, z1 = WIN_Z0 - 0.04, WIN_Z1 + 0.04
        n = 16
        h = (z1 - z0) / n
        for k in range(n):
            box((-ROOM_X + 0.13, (y0 + y1) / 2, z0 + h * (k + 0.5)), (0.03, y1 - y0, h * 0.9), plate(), bevel=0.004, name="slat")
        box((-ROOM_X + 0.15, (y0 + y1) / 2, z0 + 0.03), (0.06, y1 - y0 + 0.04, 0.07), dark_steel(), name="shutter_bar")
        for side in (y0, y1):
            box((-ROOM_X + 0.13, side, (z0 + z1) / 2), (0.07, 0.04, z1 - z0), dark_steel(), name="shutter_rail")
        ball((-ROOM_X + 0.2, (y0 + y1) / 2, z0 + 0.03), 0.04, brassy(), name="shutter_knob")
    return g


def slab():
    """The steel door, shown fully dropped. It is the heavy riveted plate, ribbed, with a hazard stripe."""
    with grab() as g:
        z0, z1 = 0.0, DOOR_H
        y = FRONT_Y - 0.28
        box((0, y, (z0 + z1) / 2), (DOOR_X * 2 - 0.02, 0.1, z1 - z0), plate(), bevel=0.01, name="slab_plate")
        for k in range(6):
            box((0, y - 0.06, 0.25 + k * 0.38), (DOOR_X * 2 - 0.1, 0.03, 0.08), dark_steel(), bevel=0.006, name="slab_rib")
        for s in (-1, 1):
            for k in range(11):
                ball((s * (DOOR_X - 0.07), y - 0.055, 0.1 + k * 0.21), 0.017, plate(), name="slab_rivet")
        for k in range(8):
            box((-0.6 + k * 0.17, y - 0.056, 0.1), (0.07, 0.01, 0.16), mat("barn_hazard", (0.9, 0.62, 0.05), rough=0.4, grime=0, bump_strength=0), rot=(0, 0, 0.7), bevel=0, name="hazard")
        # A steel handle across the room side of the plate.
        for s in (-1, 1):
            rod((s * 0.45, y - 0.06, 1.18), (s * 0.45, y - 0.17, 1.18), 0.025, plate(), name="handle_post")
        rod((-0.45, y - 0.17, 1.18), (0.45, y - 0.17, 1.18), 0.032, plate(), name="slab_handle")
    return g


def visitors():
    """Who stands outside the door and window."""
    out = {}
    with grab() as g:
        r = bbb_barn_cast.ricky()
        r.location = (-ROOM_X - 0.95, CRACK_AT[0] + 0.05, 0.1)
        r.rotation_euler.z = math.pi / 2 # Faces +x, towards the glass.
    out["ricky"] = g
    with grab() as g:
        s = bbb_barn_cast.sally()
        s.location = (0.0, FRONT_Y + 0.9, 0)
        s.rotation_euler.z = 0.0 # Faces the booth.
    out["sally"] = g
    with grab() as g:
        b = bbb_barn_cast.barnaby()
        b.location = (0.0, FRONT_Y + 0.9, 0)
        b.rotation_euler.z = 0.0
    out["barnaby"] = g
    with grab() as g:
        h = bbb_barn_cast.hank()
        h.location = (4.0, 4.0, 0)
        h.hide_render = True
    out["hank"] = g
    return out


def build():
    scene = fresh_scene("BARNOFFICE")
    scene.render.resolution_x, scene.render.resolution_y = BOOTH_SIZE
    bbb_lib.FRESH = True
    scene.view_settings.exposure = -0.5
    parts = {}
    with grab() as g:
        room()
        desk()
        chute()
        concourse()
        lanes()
        # Lights inside: a warm lantern over the desk and a cool fill from the door.
        rod((0, 1.4, CEIL), (0, 1.4, 2.45), 0.008, dark_steel(), name="lamp_cord")
        rod((0, 1.4, 2.35), (0, 1.4, 2.45), 0.18, mat("barn_shade", (0.5, 0.35, 0.12), rough=0.3, metal=0.6, grime=0, bump_strength=0), r2=0.05, name="lamp_shade")
        ball((0, 1.4, 2.33), 0.05, glow("barn_bulb", (1, 0.75, 0.4), 14), name="bulb")
        lamp((0, 1.4, 2.3), (0, 1.6, 0), 45, (1, 0.78, 0.5), size=0.4)
        lamp((0.0, 0.2, 2.5), (0.0, 3.0, 0.5), 22, (0.9, 0.85, 0.8), size=2)
        lamp((-1.6, 1.7, 2.5), (-2.0, 1.7, 1.5), 25, (0.8, 0.88, 1.0), size=1.5)
    parts["base"] = g
    glass, cracks = glass_and_cracks()
    parts["glass"], parts["cracks"] = glass, cracks
    parts["shutter"] = shutter()
    parts["slab"] = slab()
    parts.update(visitors())
    cam = camera(EYE, (EYE[0], 10, EYE[2]))
    cam.data.type = "PANO"
    cam.data.panorama_type = "EQUIRECTANGULAR"
    cam.data.longitude_min, cam.data.longitude_max = (math.radians(a) for a in BOOTH_LON)
    cam.data.latitude_min, cam.data.latitude_max = (math.radians(a) for a in BOOTH_LAT)
    return scene, parts


def show(scene, groups, transparent=False):
    """Render only these object groups (everything else hidden); lights stay lit."""
    keep = {o for g in groups for o in g}
    for ob in scene.objects:
        if ob.type in ("LIGHT", "CAMERA"):
            continue
        ob.hide_render = ob not in keep
    scene.render.film_transparent = transparent
