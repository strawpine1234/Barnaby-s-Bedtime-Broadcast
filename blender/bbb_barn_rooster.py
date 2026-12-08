"""Ricky the Rooster, an anthropomorphic rooster: about 3.5 feet (1.07 m) from the ground to the top of the comb.

He stands upright on two legs like a short person, with a feathered chest, real arms ending in
three-fingered hands, and a rooster's head, comb and tail. Everything is built from real-looking parts.

Overlapping feathers (hundreds of them, joined into a few meshes per colour), a bare red face with
a serrated comb and wattles, scaled yellow legs with a bone spur and three-toed feet, and a sweep
of arching sickle tail feathers. He faces -Y and stands at the origin.
Joints are the empties ricky_head, ricky_jaw, ricky_arm_l/r (shoulder) and ricky_fore_l/r (wrist).
"""
import math
import random

import bpy
from mathutils import Vector

import bbb_barn_cast as C
import bbb_barn_western as W
import bbb_barn_mech as X
import bbb_lib
from bbb_barn_ricky import tube
from bbb_lib import ball, empty, rod

HEIGHT = 1.07
TILT = 1.3 # The body axis is nearly vertical: the "front" end is the neck, the "tail" end the hips.

# Torso ellipsoid: centre, half length (front to tail), half width, half height.
BODY_C = Vector((0.0, 0.0, 0.575))
BODY_A, BODY_B, BODY_H = 0.27, 0.17, 0.15
FRONT = Vector((0.0, -math.cos(TILT), math.sin(TILT)))
SIDE = Vector((1.0, 0.0, 0.0))
UP = SIDE.cross(FRONT) * -1  # perpendicular to the body axis, pointing upward


class Plumage:
    """Collects feathers as one mesh per (material, parent) so hundreds stay cheap."""

    def __init__(self):
        self.parts = {}

    def feather(self, base, tip, width, hint, material, parent, bend=0.25, ctrl=None, cup=0.18, point=1.0, n=9, curl=0.0):
        base, tip, hint = Vector(base), Vector(tip), Vector(hint).normalized()
        length = (tip - base).length
        if ctrl is None:
            ctrl = base.lerp(tip, 0.5) + hint * bend * length
        ctrl = Vector(ctrl)
        verts, faces = self.parts.setdefault((material.name, id(parent)), (material, parent, [], []))[2:]
        start = len(verts)
        prev_side = None
        for i in range(n + 1):
            t = i / n
            p = (1 - t) ** 2 * base + 2 * (1 - t) * t * ctrl + t * t * tip
            tan = (2 * (1 - t) * (ctrl - base) + 2 * t * (tip - ctrl)).normalized()
            side = tan.cross(hint)
            if side.length < 0.15 and prev_side is not None:
                side = prev_side
            side = side.normalized()
            prev_side = side
            normal = tan.cross(side)
            if normal.dot(hint) < 0:
                normal = -normal
            w = width * (1 - t ** (1.6 + point)) ** 0.55 * min(1.0, 0.3 + t * 5.0)
            lift = cup * w
            flick = normal * curl * length * t * t * 0.3
            verts.append(tuple(p - side * w - normal * lift + flick))
            verts.append(tuple(p + flick))
            verts.append(tuple(p + side * w - normal * lift + flick))
        for i in range(n):
            a = start + i * 3
            b = a + 3
            faces.append((a, a + 1, b + 1, b))
            faces.append((a + 1, a + 2, b + 2, b + 1))

    def flush(self):
        for material, parent, verts, faces in self.parts.values():
            mesh = bpy.data.meshes.new("plumage")
            mesh.from_pydata(verts, [], faces)
            mesh.update()
            ob = bpy.data.objects.new("plumage_" + material.name.replace("barn_", ""), mesh)
            bpy.context.scene.collection.objects.link(ob)
            bbb_lib._finish(ob, material, parent, ob.name)
        self.parts = {}


def body_point(phi, theta):
    """A point on the torso, with the surface normal and the direction towards the tail."""
    cp, sp = math.cos(phi), math.sin(phi)
    ct, st = math.cos(theta), math.sin(theta)
    p = BODY_C + FRONT * (BODY_A * cp) + SIDE * (BODY_B * sp * ct) + UP * (BODY_H * sp * st)
    n = (FRONT * (cp / BODY_A) + SIDE * (sp * ct / BODY_B) + UP * (sp * st / BODY_H)).normalized()
    tail = (FRONT * (-BODY_A * sp) + SIDE * (BODY_B * cp * ct) + UP * (BODY_H * cp * st)).normalized()
    return p, n, tail


def mats():
    P = C.paint
    return {
        "gold": P("rooster_hackle", (0.62, 0.2, 0.012), rough=0.36, coat=0.45),
        "amber": P("rooster_amber", (0.72, 0.33, 0.03), rough=0.36, coat=0.45),
        "chest": P("rooster_chestnut", (0.3, 0.05, 0.012), rough=0.4, coat=0.4),
        "red": P("rooster_red_back", (0.42, 0.065, 0.012), rough=0.4, coat=0.4),
        "wing": P("rooster_wing", (0.2, 0.04, 0.012), rough=0.42, coat=0.35),
        "dark": P("rooster_black", (0.012, 0.02, 0.02), rough=0.3, coat=0.5, metal=0.0),
        "green": P("rooster_green", (0.0, 0.11, 0.07), rough=0.22, coat=0.8, metal=0.25),
        "blue": P("rooster_bluegreen", (0.0, 0.07, 0.14), rough=0.22, coat=0.8, metal=0.25),
        "belly": P("rooster_belly", (0.12, 0.03, 0.012), rough=0.5, coat=0.2),
        "leg": P("rooster_leg_scale", (0.78, 0.45, 0.04), rough=0.35, coat=0.55),
        "claw": P("rooster_claw", (0.28, 0.2, 0.12), rough=0.3, coat=0.5),
        "bone": P("rooster_spur", (0.82, 0.78, 0.62), rough=0.3, coat=0.5),
        "comb": C.plastic("rooster_comb_red", (0.55, 0.02, 0.025), rough=0.14, coat=1.0),
        "face": C.plastic("rooster_face", (0.5, 0.04, 0.035), rough=0.14, coat=1.0),
        "beak": C.plastic("rooster_beak", (0.72, 0.5, 0.15), rough=0.16, coat=1.0),
        "lobe": C.steel(),
    }


def comb_shape(parent, material):
    """A flat serrated comb, thickened and rounded."""
    prof = [(-0.302, 1.0), (-0.302, 1.026), (-0.292, 1.05), (-0.284, 1.066), (-0.274, 1.046), (-0.262, 1.07),
            (-0.25, 1.044), (-0.238, 1.068), (-0.226, 1.04), (-0.214, 1.055), (-0.204, 1.025), (-0.198, 0.99)]
    verts = [(0.0, y, z) for y, z in prof]
    mesh = bpy.data.meshes.new("comb")
    mesh.from_pydata(verts, [], [tuple(range(len(verts)))])
    mesh.update()
    ob = bpy.data.objects.new("comb", mesh)
    bpy.context.scene.collection.objects.link(ob)
    for name, kw in (("tri", None), ("solid", 0.012), ("sub", 2)):
        if name == "tri":
            ob.modifiers.new("Triangulate", "TRIANGULATE")
        elif name == "solid":
            m = ob.modifiers.new("Solidify", "SOLIDIFY")
            m.thickness, m.offset = kw, 0.0
        else:
            m = ob.modifiers.new("Subdivision", "SUBSURF")
            m.levels = m.render_levels = kw
    return bbb_lib._finish(ob, material, parent, "comb")


def rooster():
    root = C.begin("ricky")
    M = mats()
    fur = Plumage()
    rnd = random.Random(11)

    # --- legs: bare scaled shanks, a bone spur, three toes forward and one back
    for s in (-1, 1):
        x = s * 0.09
        hock, ankle = Vector((x, 0.05, 0.21)), Vector((x, 0.0, 0.03))
        tube([hock + Vector((0, 0, 0.05)), hock, hock.lerp(ankle, 0.5), ankle], [(0.03, 0.03), (0.024, 0.024), (0.018, 0.018), (0.02, 0.02)], M["leg"], root, "shank", n=18)
        for k in range(10):
            f = k / 9
            q = hock.lerp(ankle, 0.08 + f * 0.8)
            ball(q + Vector((0, -0.014 + 0.004 * f, 0)), (0.0145, 0.005, 0.0105), M["leg"], root, "scute")
            ball(q + Vector((s * 0.013, -0.004, 0)), (0.006, 0.0125, 0.0105), M["leg"], root, "scute")
            ball(q + Vector((-s * 0.013, -0.004, 0)), (0.006, 0.0125, 0.0105), M["leg"], root, "scute")
        rod((x - s * 0.004, 0.055, 0.1), (x - s * 0.01, 0.085, 0.14), 0.011, M["bone"], root, r2=0.0015, name="spur")
        ball(Vector((x, 0.0, 0.032)), (0.02, 0.025, 0.018), M["leg"], root, "ankle")
        for ang in (-0.5, 0.0, 0.5):
            a = Vector((x, -0.005, 0.02))
            tip = Vector((x + math.sin(ang) * 0.085, -0.005 - math.cos(ang) * 0.11, 0.01))
            tube([a, a.lerp(tip, 0.5) + Vector((0, 0, 0.006)), tip], [(0.012, 0.01), (0.009, 0.0085), (0.006, 0.006)], M["leg"], root, "toe", n=12, subdiv=1)
            for f in (0.3, 0.62):
                ball(a.lerp(tip, f) + Vector((0, 0, 0.007)), (0.0125, 0.01, 0.0075), M["leg"], root, "toe_scute")
            claw_tip = tip + (tip - a).normalized() * 0.03 - Vector((0, 0, 0.005))
            rod(tip, claw_tip, 0.0065, M["claw"], root, r2=0.0008, name="claw")
        a = Vector((x, 0.012, 0.02))
        tip = Vector((x, 0.065, 0.012))
        tube([a, tip], [(0.011, 0.009), (0.006, 0.006)], M["leg"], root, "hind_toe", n=10, subdiv=1)
        rod(tip, tip + Vector((0, 0.026, -0.003)), 0.0055, M["claw"], root, r2=0.0008, name="hind_claw")
        # thigh: a feathered drumstick above the hock, tucked up under the body
        ball(Vector((x * 1.05, 0.02, 0.3)), (0.07, 0.075, 0.13), M["belly"], root, "thigh")
        X.leg(x, root)
        for row in range(3):
            for k in range(20):
                a = math.tau * (k + 0.5 * row) / 20
                base = Vector((x * 1.05 + math.cos(a) * 0.07, 0.02 + math.sin(a) * 0.075, 0.4 - row * 0.05))
                tip = base + Vector((math.cos(a) * 0.012, 0.012, -0.1 - 0.01 * row))
                fur.feather(base, tip, 0.02, Vector((math.cos(a), math.sin(a), 0.1)), M["chest"] if k % 3 else M["belly"], root, bend=0.2, cup=0.3, point=1.2, n=5)

    # --- body shell and its feathers
    ball(BODY_C, (BODY_B * 0.97, BODY_A * 0.97, BODY_H * 0.97), M["chest"], root, "torso", rot=(-TILT, 0, 0))
    for ip in range(26):
        phi = 0.16 + ip * (math.pi - 0.3) / 25
        count = max(6, int(24 * math.sin(phi) + 4))
        for it in range(count):
            theta = math.tau * (it + 0.5 * (ip % 2)) / count + rnd.uniform(-0.05, 0.05)
            p, n, tail = body_point(phi, theta)
            up = math.sin(theta) # towards the back
            if up < -0.35 and phi < 2.1:
                m = M["dark"] if rnd.random() < 0.7 else M["green"] # glossy breast
            elif up < -0.35:
                m = M["belly"]
            elif up > 0.35:
                m = M["red"] if phi < 1.8 else M["gold"]
            else:
                m = M["chest"]
            length = 0.095 + rnd.uniform(-0.01, 0.015)
            tip = p + tail * length + n * 0.012 + Vector((0, 0, -0.012))
            fur.feather(p, tip, 0.03 + rnd.uniform(-0.003, 0.004), n, m, root, bend=0.12, cup=0.25, point=0.7, n=5, curl=rnd.uniform(0.0, 0.25))

    # --- neck and head
    neck_pts = [Vector((0, -0.03, 0.78)), Vector((0, -0.05, 0.84)), Vector((0, -0.075, 0.9)), Vector((0, -0.09, 0.935))]
    tube([neck_pts[0] + Vector((0, 0.01, -0.04))] + neck_pts, [(0.1, 0.09), (0.095, 0.085), (0.075, 0.07), (0.055, 0.052), (0.04, 0.04)], M["gold"], root, "neck", n=24)
    # Hackles: long narrow feathers growing from the neck and lying down over the shoulders.
    for row, (frac, reach, hang, count) in enumerate(((0.2, 0.15, 0.14, 22), (0.45, 0.13, 0.13, 20), (0.7, 0.11, 0.12, 18), (0.9, 0.09, 0.1, 14))):
        c = neck_pts[0].lerp(neck_pts[-1], frac)
        rad = 0.1 - frac * 0.055
        for k in range(count):
            a = math.tau * (k + 0.5 * (row % 2)) / count + rnd.uniform(-0.05, 0.05)
            d = Vector((math.cos(a), math.sin(a) * 0.9, 0))
            base = c + d * rad
            back = max(d.y, 0.0)
            tip = base + d * 0.03 + Vector((0, 0.03 + back * 0.05, -hang * (0.8 + 0.4 * rnd.random()))) + Vector((0, 0, 0))
            m = M["gold"] if (k + row) % 3 else M["amber"]
            fur.feather(base, tip, 0.017, d + Vector((0, 0, 0.3)), m, root, bend=0.35, cup=0.3, point=1.6, n=7)
    head = empty("ricky_head", (0, -0.26, 0.935), root)
    EYE_X = 0.021
    ball((0, -0.265, 0.985), (0.034, 0.05, 0.04), M["face"], head, "skull")
    ball((0, -0.292, 0.972), (0.026, 0.026, 0.026), M["face"], head, "face")
    comb_shape(head, M["comb"])
    for s in (-1, 1):
        ball((s * 0.037, -0.268, 0.962), (0.007, 0.012, 0.018), M["lobe"], head, "earlobe")
        ball((s * EYE_X, -0.295, 0.989), 0.0125, M["face"], head, "eye_socket")
        ball((s * EYE_X, -0.3, 1.004), (0.014, 0.008, 0.005), M["comb"], head, "brow", rot=(0, -s * 0.35, 0))
        ball((s * EYE_X, -0.2995, 0.989), 0.0095, C.paint("rooster_eye", (0.9, 0.38, 0.02), rough=0.08, coat=1.0, emit=0.15), head, "iris")
        ball((s * EYE_X, -0.3085, 0.989), 0.0048, C.black(), head, "pupil")
        ball((s * (EYE_X + 0.003), -0.3105, 0.9925), 0.0016, C.paint("catchlight", (1, 1, 1), rough=0.1, coat=0, emit=8.0), head, "catchlight")
        ball((s * 0.0105, -0.31, 0.938), (0.009, 0.0065, 0.022), M["comb"], head, "wattle")
        ball((s * 0.007, -0.314, 0.915), (0.0065, 0.005, 0.014), M["comb"], head, "wattle_tip")
        ball((s * 0.01, -0.324, 0.99), (0.0035, 0.004, 0.0025), C.black(), head, "nostril")
    tube([(0, -0.292, 0.982), (0, -0.33, 0.978), (0, -0.37, 0.962), (0, -0.396, 0.944)], [(0.0165, 0.013), (0.0145, 0.0115), (0.0095, 0.0075), (0.0015, 0.0015)], M["beak"], head, "beak_upper", n=16, subdiv=1)
    jaw = empty("ricky_jaw", (0, -0.3, 0.965), head)
    tube([(0, -0.292, 0.958), (0, -0.33, 0.953), (0, -0.362, 0.945), (0, -0.38, 0.938)], [(0.0125, 0.0085), (0.011, 0.0075), (0.007, 0.005), (0.0015, 0.0015)], M["beak"], jaw, "beak_lower", n=14, subdiv=1)
    ball((0, -0.35, 0.952), (0.008, 0.026, 0.0025), M["comb"], jaw, "mouth")
    X.head(head)
    WM = W.mats()
    W.hat(head, WM)
    head.scale = (2.1, 2.1, 2.1) # A bigger head, so the face reads from across a room.
    head.location.z -= 0.14 # Comb near 1.07 m, hat a little over.
    head.location.y += 0.17 # Sits on the upright neck, over the chest.

    # --- arms: feathered sleeves, a cuff of long wing feathers, three-fingered hands
    for s in (-1, 1):
        tag = "l" if s < 0 else "r"
        sh = Vector((s * 0.2, 0.0, 0.74))
        el = Vector((s * 0.235, 0.01, 0.55))
        wr = Vector((s * 0.235, -0.08, 0.38))
        j1 = empty(f"ricky_arm_{tag}", sh, root)
        j2 = empty(f"ricky_fore_{tag}", el, j1)
        ball(sh + Vector((0, 0, -0.02)), 0.058, M["red"], j1, "shoulder")
        tube([sh, sh.lerp(el, 0.5), el], [(0.062, 0.058), (0.055, 0.052), (0.05, 0.048)], M["red"], j1, "upper_arm", n=20)
        for row in range(3):
            for k in range(14):
                a = math.tau * (k + 0.5 * (row % 2)) / 14
                f = 0.05 + row * 0.28
                c = sh.lerp(el, f)
                d = Vector((math.cos(a), math.sin(a), 0))
                base = c + d * 0.058
                tip = base + Vector((0, 0.004, -0.1)) + d * 0.01
                m = (M["red"], M["chest"], M["red"])[row] if k % 5 else M["amber"]
                fur.feather(base, tip, 0.024, d, m, j1, bend=0.1, cup=0.3, point=1.0, n=5)
        ball(el, 0.052, M["red"], j2, "elbow")
        tube([el, el.lerp(wr, 0.5), wr], [(0.05, 0.047), (0.045, 0.042), (0.034, 0.032)], M["amber"], j2, "forearm", n=18)
        for row in range(2):
            for k in range(12):
                a = math.tau * (k + 0.5 * row) / 12
                c = el.lerp(wr, 0.1 + row * 0.35)
                d = Vector((math.cos(a), math.sin(a), 0))
                base = c + d * 0.047
                tip = base + Vector((0, 0.0, -0.09)) + d * 0.008
                fur.feather(base, tip, 0.02, d, M["amber"] if k % 3 else M["gold"], j2, bend=0.1, cup=0.3, point=1.0, n=5)
        for k in range(8):  # long flight feathers trailing off the back of the forearm
            f = k / 7
            base = el.lerp(wr, 0.15 + 0.7 * f) + Vector((0, 0.04, 0))
            tip = base + Vector((s * 0.01, 0.1 + 0.03 * f, -0.2 - 0.04 * (1 - abs(f - 0.5) * 2)))
            fur.feather(base, tip, 0.026, Vector((s, 0.6, 0.1)), M["dark"] if k % 2 else M["wing"], j2, bend=0.1, cup=0.25, point=1.0, n=8)
        ring_at = wr + Vector((0, 0, 0.012))
        ball(ring_at, (0.042, 0.04, 0.03), M["leg"], j2, "wrist")
        X.shoulder(sh, s, j1)
        X.elbow(el, s, j1, j2)
        X.wrist(wr, j2)
        for k, ang in enumerate((-0.5, 0.0, 0.5, 1.25)):
            a = wr + Vector((s * math.sin(ang) * 0.015, -0.01, -0.01))
            if k == 3:  # a short thumb
                tip = a + Vector((-s * 0.045, -0.02, -0.025))
            else:
                tip = a + Vector((math.sin(ang) * 0.035, -0.03, -0.085 - 0.01 * (1 - abs(ang))))
            tube([a, a.lerp(tip, 0.5), tip], [(0.014, 0.012), (0.011, 0.0105), (0.0075, 0.0075)], M["leg"], j2, "finger", n=12, subdiv=1)
            for f in (0.35, 0.65):
                ball(a.lerp(tip, f), (0.0125, 0.0105, 0.0095), M["leg"], j2, "knuckle")
            rod(tip, tip + (tip - a).normalized() * 0.03, 0.0075, M["claw"], j2, r2=0.001, name="claw")

    # --- tail: arching sickle feathers over a shorter fan
    for k in range(9):
        f = (k - 4) / 4
        base = Vector((f * 0.03, 0.16, 0.42 + abs(f) * 0.02))
        tip = Vector((f * 0.2, 0.42 + abs(f) * 0.07, 0.5 - abs(f) * 0.08))
        ctrl = Vector((f * 0.11, 0.4, 0.9 + (1 - abs(f)) * 0.08))
        fur.feather(base, tip, 0.046, Vector((f * 0.6, -0.4, 0.9)), M["green"] if k % 2 else M["blue"], root, ctrl=ctrl, cup=0.15, point=0.9, n=14)
    for k in range(7):
        f = (k - 3) / 3
        base = Vector((f * 0.03, 0.15, 0.45))
        tip = Vector((f * 0.12, 0.4, 0.66 - abs(f) * 0.08))
        ctrl = Vector((f * 0.08, 0.32, 0.8))
        fur.feather(base, tip, 0.04, Vector((f * 0.4, -0.4, 0.9)), M["dark"], root, ctrl=ctrl, cup=0.15, point=0.9, n=10)
    for k in range(6):  # the long arching sickles that top it all
        f = (k - 2.5) / 2.5
        base = Vector((f * 0.012, 0.17, 0.5))
        tip = Vector((f * 0.13, 0.55, 0.42 + abs(f) * 0.04))
        ctrl = Vector((f * 0.09, 0.36, 0.98 - abs(f) * 0.04))
        fur.feather(base, tip, 0.03, Vector((f * 0.5, -0.3, 0.9)), M["green"] if k % 2 else M["dark"], root, ctrl=ctrl, cup=0.12, point=0.8, n=16)

    W.neckerchief(root, WM, body_point)
    W.vest(root, WM, body_point)
    W.belt(root, WM, body_point)
    X.neck(root)
    for s in (-1, 1):
        W.spurs(root, WM, s * 0.09, 0.0, 0.075, s)
    fur.flush()
    return root
