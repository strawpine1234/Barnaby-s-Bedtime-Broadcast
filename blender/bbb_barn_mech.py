"""The machine under Ricky's costume: steel hubs, hinges, pistons and bolts where a real animatronic
would show its joints. Same world coordinates as bbb_barn_rooster; each part is parented to the joint it moves with.
"""
import math

import bpy
from mathutils import Vector

import bbb_barn_cast as C
from bbb_lib import ball, box, ring, rod


def _bolts(centre, axis, radius, count, parent, r=0.0055, offset=0.0, turn=0.0):
    """A ring of bolt heads on a flat face whose normal is axis."""
    axis = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u)
    for k in range(count):
        a = turn + math.tau * k / count
        p = Vector(centre) + u * math.cos(a) * radius + v * math.sin(a) * radius + axis * offset
        ball(p, (r, r, r * 0.55), C.dark_steel(), parent, "bolt", rot=axis.to_track_quat("Z", "Y").to_euler())


def hub(at, axis, r, length, parent, bolts=6):
    """A steel drum joint: a barrel across the limb with end caps and bolts."""
    at, axis = Vector(at), Vector(axis).normalized()
    a, b = at - axis * length / 2, at + axis * length / 2
    rod(a, b, r, C.steel(), parent, name="hub")
    for end, sign in ((a, -1), (b, 1)):
        rod(end, end + axis * sign * 0.006, r * 1.12, C.dark_steel(), parent, name="hub_cap")
        rod(end + axis * sign * 0.006, end + axis * sign * 0.013, r * 0.42, C.brass(), parent, name="hub_pin")
        _bolts(end, axis * sign, r * 0.78, bolts, parent, r=r * 0.085, offset=0.007 * sign if False else 0.0)


def piston(a, b, r, parent):
    """A hydraulic ram: a steel sleeve with a polished rod running out of it."""
    a, b = Vector(a), Vector(b)
    mid = a.lerp(b, 0.55)
    rod(a, mid, r, C.dark_steel(), parent, name="ram_sleeve")
    ring(mid, r * 1.15, r * 0.22, C.steel(), parent, rot=(b - a).to_track_quat("Z", "Y").to_euler(), name="ram_collar")
    rod(mid, b, r * 0.5, C.steel(), parent, name="ram_rod")
    ball(a, r * 0.9, C.steel(), parent, "ram_eye")
    ball(b, r * 0.7, C.steel(), parent, "ram_eye")


def shoulder(sh, s, j1):
    """A flush steel cap where the arm turns in the shoulder, with a few bolts."""
    hub(sh + Vector((s * 0.046, 0.0, -0.02)), (1, 0, 0), 0.036, 0.03, j1, bolts=5)


def elbow(el, s, j1, j2):
    """One hinge barrel across the elbow, no longer than the arm is wide."""
    hub(el, (1, 0, 0), 0.032, 0.1, j2, bolts=4)


def wrist(wr, j2):
    ring(wr + Vector((0, 0, 0.02)), 0.037, 0.0085, C.steel(), j2, name="wrist_cuff")


def leg(x, root):
    """A hinge at the hock and a small one at the ankle."""
    hub(Vector((x, 0.05, 0.205)), (1, 0, 0), 0.026, 0.07, root, bolts=4)
    hub(Vector((x, 0.03, 0.04)), (1, 0, 0), 0.016, 0.06, root, bolts=3)


def head(head_ob, skull_c=(0.0, -0.265, 0.985)):
    """Bolted head shell: a split line, jaw hinge hubs, steel ears and a bolted neck mount."""
    sx, sy, sz = 0.036, 0.05, 0.04
    seam = ring(skull_c, 1.0, 0.055, C.rubber(), head_ob, rot=(0, math.pi / 2, 0), name="head_seam")
    seam.scale = (sz * 0.99, sy * 0.99, 0.045) # After the quarter turn: local x is up, y is forward, z is across.
    for k in range(3):
        for s in (-1, 1):
            a = 0.8 + 0.7 * k
            ball((s * 0.0395, -0.268 + math.cos(a) * 0.016, 0.962 + math.sin(a) * 0.016), (0.0016, 0.0016, 0.0016), C.dark_steel(), head_ob, "grille_bolt")


def neck(root, centre=(0.0, -0.07, 0.882)):
    ring(centre, 0.066, 0.012, C.steel(), root, name="neck_ring")
