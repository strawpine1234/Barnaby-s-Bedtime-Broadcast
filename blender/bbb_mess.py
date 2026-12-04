"""What was left behind when the studio emptied in a hurry, and what grew since.

scatter() lays it on a room's floor, around the furniture and away from the
places listed in avoid. Every piece is built at the origin under an empty, then
the empty is put down, so each piece can lie at any angle.
"""
import math
import random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

from bbb_cast import hide
from bbb_lib import ball, box, empty, mat, ring, rod

PIECES = [] # (centre, radius, root) for every piece in the current scene.

BAGS = [(0.5, 0.08, 0.06), (0.07, 0.16, 0.4), (0.55, 0.42, 0.06), (0.1, 0.3, 0.12), (0.5, 0.18, 0.32), (0.34, 0.12, 0.4)]
FELT = [(0.3, 0.06, 0.05), (0.06, 0.12, 0.25), (0.38, 0.3, 0.08), (0.1, 0.2, 0.09), (0.32, 0.16, 0.24), (0.36, 0.33, 0.27)]
PARTY = [(0.4, 0.07, 0.06), (0.08, 0.16, 0.34), (0.45, 0.35, 0.06), (0.12, 0.26, 0.1), (0.4, 0.2, 0.3)]
WAX = [(0.5, 0.05, 0.03), (0.06, 0.12, 0.4), (0.55, 0.42, 0.05), (0.08, 0.3, 0.08), (0.5, 0.2, 0.05), (0.25, 0.06, 0.3)]


def _paper():
    return mat("old_paper", (0.42, 0.36, 0.24), rough=0.95, grime=0.5, scale=8)


def _cloth(key, color, fuzz=90):
    return hide("mess_%s_%d_%d_%d" % (key, *(int(c * 99) for c in color)), color, fuzz=fuzz)


# --- Pieces: each returns (root, radius in metres) --------------------------

def backpack(rng):
    """A child's soft rucksack, sagging, half zipped."""
    e = empty("mess_backpack")
    color = rng.choice(BAGS)
    cloth = _cloth("bag", color)
    dark = _cloth("bag_trim", tuple(c * 0.45 for c in color))
    ball((0, 0, 0.17), (0.15, 0.075, 0.175), cloth, e)                 # Body.
    ball((0, 0.0, 0.29), (0.14, 0.07, 0.07), cloth, e)                 # Rounded top.
    ball((0, -0.07, 0.11), (0.11, 0.04, 0.085), cloth, e)              # Front pocket.
    ball((0, -0.02, 0.3), (0.145, 0.085, 0.045), dark, e, rot=(0.25, 0, 0))  # Lid flap.
    ring((0, 0.03, 0.36), 0.03, 0.007, dark, e, rot=(0, math.pi / 2, 0))
    for x in (-0.07, 0.07):
        rod((x, 0.075, 0.33), (x * 1.3, 0.1, 0.17), 0.012, dark, e)
        rod((x * 1.3, 0.1, 0.17), (x * 1.4, 0.075, 0.02), 0.012, dark, e)
    box((0, -0.109, 0.12), (0.09, 0.004, 0.04), _paper(), e, "name_tag", bevel=0) # The name has faded off.
    ball((0.1, -0.085, 0.2), 0.02, _cloth("charm", rng.choice(FELT), 50), e)
    pose = rng.choice([
        ((0, 0, 0), 0.0, (1, 1, 0.82)),          # Slumped where it was dropped.
        ((-math.pi / 2, 0, 0), 0.1, (1, 1, 1)),  # Face down, straps up.
        ((math.pi / 2, 0, 0), 0.11, (1, 1, 1)),  # On its back.
        ((0, math.pi / 2, 0), 0.15, (1, 1, 1)),  # On its side.
        ((0, math.pi / 2, 0), 0.15, (1, 1, 1)),
    ])
    e.scale = pose[2]
    return e, 0.22, (pose[0], pose[1])


def backpacks(rng):
    """Two to four bags dropped together by a wall, as if lined up for home time."""
    e = empty("mess_bags")
    for k in range(rng.randint(2, 4)):
        bag, _, (rot, lift) = backpack(random.Random(rng.random()))
        turn = rng.uniform(-0.7, 0.7)
        bag.rotation_euler = (Euler((0, 0, turn)).to_matrix() @ Euler(rot).to_matrix()).to_euler()
        bag.location = (-0.36 + k * 0.27 + rng.uniform(-0.03, 0.03), rng.uniform(-0.08, 0.08), lift)
        bag.parent = e
    return e, 0.55, ((0, 0, 0), 0.0)


def spill_papers(rng, n=None):
    e = empty("mess_papers")
    for k in range(n or rng.randint(4, 9)):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 0.22)
        box((math.cos(a) * r, math.sin(a) * r, 0.002 + k * 0.0012), (0.21, 0.29, 0.0012), _paper(), e, "sheet",
            rot=(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), rng.uniform(0, math.pi)), bevel=0)
    return e, 0.3, ((0, 0, 0), 0.0)


def crumpled(rng):
    e = empty("mess_crumple")
    for _ in range(rng.randint(2, 5)):
        s = rng.uniform(0.03, 0.05)
        ball((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), s * 0.8), (s, s * rng.uniform(0.7, 1), s * 0.8),
             mat("crumpled_paper", (0.4, 0.35, 0.24), rough=0.95, grime=0.5, scale=40, bump_strength=1.0), e,
             rot=(rng.uniform(0, 3), rng.uniform(0, 3), 0))
    return e, 0.2, ((0, 0, 0), 0.0)


def pippin_plush(rng):
    """A shop plush of Pippin the pangolin, sitting up: felt scales, party hat, one button eye."""
    e = empty("mess_pippin_plush")
    fur = _cloth("plush_fur", (0.3, 0.2, 0.13), 160)
    belly = _cloth("plush_belly", (0.42, 0.33, 0.22), 160)
    scales = _cloth("plush_scales", (0.17, 0.12, 0.085), 120)
    thread = mat("plush_thread", (0.03, 0.025, 0.02), rough=0.8, grime=0.2, bump_strength=0)
    ball((0, 0.01, 0.085), (0.075, 0.07, 0.085), fur, e)                # Body, sat down.
    ball((0, -0.035, 0.08), (0.055, 0.03, 0.065), belly, e)             # Soft belly.
    ball((0, -0.015, 0.19), (0.055, 0.055, 0.05), fur, e)               # Head.
    rod((0, -0.05, 0.185), (0, -0.125, 0.17), 0.026, fur, e, r2=0.011)  # Long snout.
    ball((0, -0.127, 0.17), 0.012, thread, e)                           # Stitched nose.
    # One button eye; the other came off and was sewn shut with a cross.
    ring((-0.027, -0.058, 0.205), 0.009, 0.003, thread, e, rot=(math.pi / 2, 0, 0))
    ball((-0.027, -0.059, 0.205), (0.008, 0.004, 0.008), mat("plush_button", (0.02, 0.02, 0.025), rough=0.25, grime=0.2, bump_strength=0), e)
    for a in (0.7, -0.7):
        rod((0.027 - 0.008 * math.cos(a), -0.057, 0.205 - 0.008 * math.sin(a)), (0.027 + 0.008 * math.cos(a), -0.057, 0.205 + 0.008 * math.sin(a)), 0.0018, thread, e)
    # Felt scales sewn flat down the back, row over row; the head is bare.
    for centre, radii, rows in (((0, 0.01, 0.085), (0.075, 0.07, 0.085), (0.6, 0.25, -0.1, -0.45)),):
        for e_ in rows:
            count = max(2, round(7 * math.cos(e_)))
            for k in range(count):
                a = (k - (count - 1) / 2) * (2.6 / max(count - 1, 1))
                d = Vector((math.sin(a) * math.cos(e_), math.cos(a) * math.cos(e_), math.sin(e_)))
                p = Vector(centre) + Vector((radii[0] * d.x, radii[1] * d.y, radii[2] * d.z))
                n = Vector((d.x / radii[0], d.y / radii[1], d.z / radii[2])).normalized()
                ball(tuple(p + n * 0.002), (0.022, 0.022, 0.007), scales, e, rot=n.to_track_quat("Z", "Y").to_euler())
    for s in (-1, 1):
        rod((s * 0.06, -0.02, 0.12), (s * 0.075, -0.06, 0.085), 0.017, fur, e, r2=0.013)   # Stubby arms.
        ball((s * 0.075, -0.062, 0.083), 0.015, belly, e)                                  # Paws.
        rod((s * 0.04, -0.03, 0.025), (s * 0.05, -0.1, 0.02), 0.022, fur, e, r2=0.018)     # Legs out in front.
        ball((s * 0.05, -0.105, 0.022), (0.02, 0.014, 0.02), belly, e)
    rod((0, 0.07, 0.04), (0, 0.13, 0.015), 0.03, scales, e, r2=0.012)   # Tail behind.
    hat = mat("plush_hat", (0.4, 0.07, 0.05), rough=0.8, grime=0.5, scale=12)
    rod((0.015, -0.01, 0.23), (0.03, -0.015, 0.31), 0.026, hat, e, r2=0.003)
    ball((0.031, -0.015, 0.312), 0.011, _cloth("pompom", (0.5, 0.42, 0.12), 300), e)
    return e, 0.14, ((0, 0, 0), 0.0)


def party_hat(rng):
    e = empty("mess_party_hat")
    color = rng.choice(PARTY)
    rod((0, 0, 0), (0, 0, 0.21), 0.075, mat("hat_%d" % (color[0] * 99 + color[2] * 9), color, rough=0.6, grime=0.65, scale=12), e, r2=0.004)
    ball((0, 0, 0.22), 0.026, _cloth("pompom", rng.choice(PARTY), 300), e)
    ring((0, 0, 0.004), 0.074, 0.004, mat("hat_rim", (0.5, 0.42, 0.15), rough=0.3, metal=0.6, grime=0.6), e)
    if rng.random() < 0.7:
        return e, 0.15, ((math.pi / 2 - 0.36, 0, 0), 0.075 * math.cos(0.36))  # Fallen on its side.
    return e, 0.12, ((0, 0, 0), 0.0)


def nightcap(rng):
    """A long floppy cap from the bedtime costumes."""
    e = empty("mess_nightcap")
    color = rng.choice(FELT)
    cloth = _cloth("cap", color, 120)
    pts = [(0, 0, 0.0), (0, 0.03, 0.12), (0, 0.1, 0.2), (0, 0.2, 0.22), (0, 0.27, 0.17)]
    radii = [0.1, 0.075, 0.05, 0.03, 0.016]
    for a, b, r1, r2 in zip(pts, pts[1:], radii, radii[1:]):
        rod(a, b, r1, cloth, e, r2=r2)
    for k in range(len(pts) - 2):
        ball(pts[k + 1], radii[k + 1], cloth, e)
    ring((0, 0, 0.01), 0.1, 0.018, _cloth("cap_band", (0.38, 0.36, 0.3), 200), e)
    ball(pts[-1], 0.03, _cloth("pompom", (0.4, 0.38, 0.32), 300), e)
    e.scale = (1, 1, 0.55) # Squashed flat, trodden on.
    return e, 0.25, ((0, 0, 0), 0.0)


def top_hat(rng):
    e = empty("mess_top_hat")
    felt = _cloth("top_hat", (0.03, 0.028, 0.03), 160)
    rod((0, 0, 0), (0, 0, 0.012), 0.16, felt, e, verts=32)
    rod((0, 0, 0.01), (0, 0, 0.17), 0.095, felt, e, r2=0.1, verts=32)
    rod((0, 0, 0.03), (0, 0, 0.055), 0.099, _cloth("hat_band", (0.28, 0.05, 0.05), 200), e, verts=32)
    if rng.random() < 0.6:
        e.scale = (1, 1, rng.uniform(0.4, 0.7)) # Crushed.
        return e, 0.18, ((0, rng.uniform(-0.25, 0.25), 0), 0.0)
    return e, 0.2, ((0, math.pi / 2 - 0.1, 0), 0.16) # On its brim edge.


def costume(rng):
    """A heap of felt costume: a tail, an ear, a crumpled bib."""
    e = empty("mess_costume")
    color = rng.choice(FELT)
    cloth = _cloth("costume", color, 70)
    for _ in range(rng.randint(3, 5)):
        sx, sy = rng.uniform(0.12, 0.24), rng.uniform(0.1, 0.2)
        h = rng.uniform(0.03, 0.06)
        ball((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), h * 0.8), (sx, sy, h), cloth, e, rot=(0, 0, rng.uniform(0, 3)))
    kind = rng.random()
    if kind < 0.4: # A big felt ear, still on its headband.
        ear = _cloth("ear", (color[0] * 0.8, color[1] * 0.8, color[2] * 0.8), 70)
        ball((0.2, 0.05, 0.04), (0.1, 0.03, 0.16), ear, e, rot=(1.35, 0, 0.4))
        ring((0.12, 0.0, 0.015), 0.11, 0.008, mat("band_black", (0.02, 0.02, 0.02), rough=0.4), e, rot=(0.1, 0, 0))
    elif kind < 0.7: # A striped tail.
        for k in range(5):
            ball((-0.25 + k * 0.07, 0.15 + math.sin(k) * 0.03, 0.04), 0.045 - k * 0.004,
                 _cloth("tail", color if k % 2 else (0.32, 0.3, 0.26), 70), e)
    else: # A bib with a ribbon.
        box((0.05, -0.18, 0.012), (0.24, 0.2, 0.012), _cloth("bib", (0.36, 0.34, 0.28), 60), e, rot=(0, 0, 0.3), bevel=0.04)
    return e, 0.34, ((0, 0, 0), 0.0)


def glove(rng):
    """A big four-fingered mascot glove."""
    e = empty("mess_glove")
    cloth = _cloth("glove", rng.choice([(0.38, 0.36, 0.3), (0.3, 0.06, 0.05), (0.05, 0.05, 0.05)]), 90)
    ball((0, 0, 0.035), (0.08, 0.1, 0.035), cloth, e)
    for k in range(4):
        a = -0.45 + k * 0.3
        tip = (math.sin(a) * 0.16, math.cos(a) * 0.17, 0.03)
        rod((math.sin(a) * 0.05, math.cos(a) * 0.06, 0.035), tip, 0.024, cloth, e)
        ball(tip, 0.025, cloth, e)
    rod((0.07, 0.0, 0.035), (0.14, 0.06, 0.03), 0.024, cloth, e)
    rod((0, -0.08, 0.035), (0, -0.2, 0.04), 0.06, cloth, e, r2=0.065) # The cuff.
    return e, 0.24, ((0, 0, 0), 0.0)


def chair(rng):
    """A child's chair, knocked over."""
    e = empty("mess_chair")
    color = rng.choice(PARTY)
    seat = mat("kid_chair_%d" % (color[0] * 99 + color[1] * 9), color, rough=0.5, grime=0.7, scale=6)
    box((0, 0, 0.3), (0.3, 0.3, 0.025), seat, e, "seat", bevel=0.01)
    box((0, 0.14, 0.48), (0.3, 0.025, 0.2), seat, e, "back", bevel=0.01)
    for x in (-0.13, 0.13):
        for y in (-0.13, 0.13):
            rod((x, y, 0.0), (x, y, 0.3), 0.012, mat("old_iron", (0.09, 0.085, 0.08), rough=0.5, metal=0.8, grime=0.7, scale=12), e)
    if rng.random() < 0.5:
        return e, 0.36, ((0, math.pi / 2, 0), 0.15)   # On its side.
    return e, 0.4, ((-math.pi / 2, 0, 0), 0.155)     # On its back.


def crayons(rng):
    e = empty("mess_crayons")
    for k in range(rng.randint(3, 7)):
        a = rng.uniform(0, 2 * math.pi)
        x, y = rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15)
        c = rng.choice(WAX)
        rod((x, y, 0.006), (x + math.cos(a) * 0.08, y + math.sin(a) * 0.08, 0.006), 0.0055,
            mat("crayon_%d" % (c[0] * 99 + c[2] * 9), c, rough=0.45, grime=0.3, scale=30), e, verts=8)
    box((0.05, -0.05, 0.012), (0.1, 0.035, 0.024), _paper(), e, "crayon_box", rot=(0, 0, 0.4), bevel=0.002)
    return e, 0.2, ((0, 0, 0), 0.0)


def cups(rng):
    e = empty("mess_cups")
    for k in range(rng.randint(1, 3)):
        x, y = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
        a = rng.uniform(0, 2 * math.pi)
        rod((x, y, 0.035), (x + math.cos(a) * 0.09, y + math.sin(a) * 0.09, 0.035), 0.03,
            mat("paper_cup", (0.42, 0.36, 0.3), rough=0.7, grime=0.7, scale=10), e, r2=0.038, verts=16)
    return e, 0.18, ((0, 0, 0), 0.0)


def puddle(rng):
    """Standing water from the roof, with a dark tide line."""
    e = empty("mess_puddle")
    water = mat("puddle_mud", (0.06, 0.052, 0.035), rough=0.22, grime=0.5, scale=7, bump_strength=0.08)
    stain = mat("puddle_stain", (0.05, 0.042, 0.026), rough=0.95, grime=0.7, scale=6, bump_strength=0.1)
    for k in range(rng.randint(2, 4)):
        x, y = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
        r = rng.uniform(0.14, 0.3)
        ob = rod((x, y, 0.0006), (x, y, 0.0012), r * 1.25, stain, e, verts=40)
        ob.scale = (1, rng.uniform(0.6, 1), 1)
        ob = rod((x, y, 0.0012), (x, y, 0.0018), r, water, e, verts=40)
        ob.scale = (1, rng.uniform(0.6, 1), 1)
    return e, 0.55, ((0, 0, 0), 0.0)


def mould(rng):
    e = empty("mess_mould")
    rot = mat("mould", (0.03, 0.04, 0.02), rough=1.0, grime=0.9, scale=22, bump_strength=0.8)
    for k in range(rng.randint(6, 12)):
        x, y = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
        ob = rod((x, y, 0.0004), (x, y, 0.003), rng.uniform(0.03, 0.12), rot, e, verts=24)
        ob.scale = (1, rng.uniform(0.5, 1), 1)
    return e, 0.5, ((0, 0, 0), 0.0)


KINDS = [(backpack, 0.12), (backpacks, 0.06), (spill_papers, 0.16), (crumpled, 0.08), (party_hat, 0.08), (nightcap, 0.05),
         (top_hat, 0.04), (costume, 0.1), (glove, 0.05), (chair, 0.05), (crayons, 0.08), (cups, 0.05),
         (puddle, 0.05), (mould, 0.06)]


# The most each kind can reach, so a place is checked before anything is built.
RADIUS = {backpack: 0.22, backpacks: 0.55, spill_papers: 0.3, crumpled: 0.2, party_hat: 0.15, nightcap: 0.25, top_hat: 0.2,
          costume: 0.34, glove: 0.24, chair: 0.4, crayons: 0.2, cups: 0.18, puddle: 0.55, mould: 0.5}


# --- Laying it out -----------------------------------------------------------

def _obstacles():
    """Ground-level boxes of what is already in the room, in plan."""
    out = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.name.startswith(("floor", "sheet", "rubble", "mess", "skirting", "ceiling")):
            continue
        if ob.parent and ob.parent.name.startswith("mess"):
            continue
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        if lo.z < 0.45 and hi.z > 0.012:
            out.append((lo.x, lo.y, hi.x, hi.y))
    return out


def _free(x, y, r, obstacles, avoid):
    for x0, y0, x1, y1 in obstacles:
        if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
            return False
    for (ax, ay, ar) in avoid:
        if math.hypot(x - ax, y - ay) < ar + r:
            return False
    for (c, cr, _) in PIECES:
        if math.hypot(x - c[0], y - c[1]) < (cr + r) * 0.75:
            return False
    return True


def _seen(x, y, rng):
    """Mostly where the room's camera can see it: what nobody sees is wasted."""
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None or cam.data.type == "PANO":
        return True
    q = world_to_camera_view(scene, cam, Vector((x, y, 0.05)))
    return (0.02 < q.x < 0.98 and 0.03 < q.y < 0.97 and q.z > 0) or rng.random() < 0.08


def scatter(x0, x1, y0, y1, seed=0, avoid=(), density=1.0, most=55):
    """Leave things all over the floor between x0..x1 and y0..y1.

    avoid: (x, y, radius) places to keep clear, such as where the cast stand.
    """
    PIECES.clear()
    rng = random.Random(seed * 7919 + 17)
    bpy.context.view_layer.update()
    obstacles = _obstacles()
    want = max(12, min(most, int((x1 - x0) * (y1 - y0) * density)))
    kinds, weights = zip(*KINDS)
    tries = 0
    while len(PIECES) < want and tries < want * 30:
        tries += 1
        make = rng.choices(kinds, weights)[0]
        # Bags and heaps were dropped by the walls and doors, not in the middle.
        if make in (backpack, backpacks, costume, chair) and rng.random() < 0.65:
            edge = rng.random()
            if edge < 0.35:
                x, y = x0 + rng.uniform(0.25, 0.5), rng.uniform(y0, y1)
            elif edge < 0.7:
                x, y = x1 - rng.uniform(0.25, 0.5), rng.uniform(y0, y1)
            else:
                x, y = rng.uniform(x0, x1), y1 - rng.uniform(0.25, 0.5)
        else:
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = RADIUS[make]
        if not _free(x, y, r, obstacles, avoid) or not _seen(x, y, rng):
            continue
        root, r, (rot, lift) = make(random.Random(rng.random()))
        turn = rng.uniform(0, 2 * math.pi)
        root.rotation_euler = (Euler((0, 0, turn)).to_matrix() @ Euler(rot).to_matrix()).to_euler()
        root.location = (x, y, lift)
        PIECES.append(((x, y), r, root))
    bpy.context.view_layer.update()
    return len(PIECES)


def remove(root):
    for ob in [*root.children_recursive, root]:
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            bpy.data.batch_remove([data])


def clear_around(places):
    """Take away whatever was left on (x, y, radius) places, for views that need them clear."""
    keep = []
    for c, r, root in PIECES:
        if any(math.hypot(c[0] - x, c[1] - y) < r + pr for x, y, pr in places):
            remove(root)
        else:
            keep.append((c, r, root))
    PIECES[:] = keep


def place(make, x, y, z=0.0, turn=0.0, seed=0):
    """One piece put down by hand, as it would fall: on the floor or a desk at height z."""
    root, r, (rot, lift) = make(random.Random(seed))
    root.rotation_euler = (Euler((0, 0, turn)).to_matrix() @ Euler(rot).to_matrix()).to_euler()
    root.location = (x, y, z + lift)
    PIECES.append(((x, y), r, root))
    return root
