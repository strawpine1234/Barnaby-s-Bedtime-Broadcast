"""Ricky the Rooster: sculpted plastic, built piece by piece.

Thick tapered tubes for the limbs, a moulded shell for the chest, big rounded three-toed
feet, a glossy comb, and a proper face: glass eyes under lids, a two-part beak, wattle, cheeks.
Faces -Y, stands at the origin; joints are the empties ricky_arm_l/r, ricky_fore_l/r,
ricky_head and ricky_jaw (see bbb_barn_cast).
"""
import math

import bpy
from mathutils import Vector

import bbb_barn_cast as C
import bbb_lib
from bbb_lib import ball, box, empty, ring, rod


def tube(pts, radii, material, parent, name="tube", n=28, power=2.2, subdiv=2):
    """A smooth sculpted tube through points with a (rx, ry) radius at each; ends are capped."""
    pts = [Vector(p) for p in pts]
    radii = [(r, r) if not hasattr(r, "__len__") else tuple(r) for r in radii]
    tangents = []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tangents.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = tangents[i]
        u = (ref - t * ref.dot(t)).normalized()
        v = t.cross(u)
        ref = u
        rx, ry = radii[i]
        for k in range(n):
            ang = math.tau * k / n
            c, s = math.cos(ang), math.sin(ang)
            px = math.copysign(abs(c) ** (2 / power), c) * rx
            py = math.copysign(abs(s) ** (2 / power), s) * ry
            q = p + u * px + v * py
            verts.append((q.x, q.y, q.z))
    for i in range(len(pts) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    for end, flip in ((0, True), (len(pts) - 1, False)):
        verts.append(tuple(pts[end]))
        c = len(verts) - 1
        for k in range(n):
            a, b = end * n + k, end * n + (k + 1) % n
            faces.append((c, b, a) if flip else (c, a, b))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Subdivision", "SUBSURF")
    mod.levels = mod.render_levels = subdiv
    return bbb_lib._finish(ob, material, parent, name)


def segment(a, b, r1, r2, material, parent, bulge=1.12, name="segment"):
    """A thick limb piece from a to b: rounded ends, a belly in the middle."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    ln = (b - a).length
    cap1, cap2 = r1 * 0.5, r2 * 0.5
    mid = (r1 + r2) / 2 * bulge
    pts = [a - d * cap1 * 0.6, a, a.lerp(b, 0.3), a.lerp(b, 0.6), b, b + d * cap2 * 0.6]
    rad = [r1 * 0.4, r1 * 0.95, mid, (mid + r2) / 2, r2 * 0.95, r2 * 0.4]
    return tube(pts, rad, material, parent, name, n=24)


def foot(x, mat, claw):
    """A big rounded rooster foot with three toes and a short back toe."""
    secs = [(0.13, 0.06, 0.04, 0, 0.045), (0.06, 0.1, 0.06, 0, 0.06), (-0.06, 0.105, 0.055, 0, 0.055),
            (-0.17, 0.09, 0.042, 0, 0.044), (-0.23, 0.06, 0.03, 0, 0.034)]
    shifted = [(t, rx, ry, x + 0.0, cz) for t, rx, ry, _, cz in secs]
    C.loft("foot", shifted, mat, C.root_of(), axis="y", power=2.4)
    for k, ang in enumerate((-0.42, 0.0, 0.42)):
        base = Vector((x + math.sin(ang) * 0.05, -0.2, 0.045))
        tip = Vector((x + math.sin(ang) * 0.2, -0.2 - math.cos(ang) * 0.17, 0.035))
        mid = base.lerp(tip, 0.5)
        tube([base, mid, tip, tip + (tip - base).normalized() * 0.03], [(0.038, 0.032), (0.036, 0.03), (0.03, 0.026), (0.012, 0.01)], mat, C.root_of(), "toe", n=16)
        ball(tip + Vector((0, -0.005, 0.004)), (0.018, 0.022, 0.014), claw, C.root_of(), "claw")
    tube([Vector((x, 0.1, 0.05)), Vector((x, 0.17, 0.045)), Vector((x, 0.215, 0.05))], [(0.03, 0.03), (0.026, 0.026), (0.01, 0.01)], mat, C.root_of(), "back_toe", n=16)


def scales(a, b, r, rows, per, material, parent, front=-1.0, size=0.03, name="scale"):
    """Overlapping shingle plates down the front of a limb from a to b (radius r)."""
    a, b = Vector(a), Vector(b)
    for i in range(rows):
        p = a.lerp(b, (i + 0.5) / rows)
        for k in range(per):
            ang = math.pi / 2 + (k - (per - 1) / 2) * (1.9 / per) + (math.pi / 2 if front < 0 else -math.pi / 2)
            q = p + Vector((math.cos(ang) * r * 0.97, math.sin(ang) * r * 0.9, 0))
            ob = ball(q, (size, size * 0.42, size * 0.85), material, parent, name, rot=(0.35, 0, ang - math.pi / 2))


def bolts(center, r, count, parent, plane="xz", br=0.007, y_off=0.0):
    for k in range(count):
        a = math.tau * k / count
        if plane == "xz":
            q = (center[0] + math.cos(a) * r, center[1] + y_off, center[2] + math.sin(a) * r)
        else:
            q = (center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, center[2] + y_off)
        C.screw(q, parent, br)


def ricky():
    root = C.begin("ricky")
    red = C.plastic("rooster_red", (0.52, 0.02, 0.025), coat=0.8)
    gold = C.plastic("rooster_gold", (0.8, 0.5, 0.04), coat=0.8)
    cream = C.plastic("rooster_cream", (0.9, 0.82, 0.66), rough=0.3, coat=0.6)
    teal = C.plastic("rooster_teal", (0.02, 0.3, 0.28), coat=0.8)
    vest = C.plastic("ricky_vest", (0.05, 0.14, 0.38), coat=0.75)
    denim = C.plastic("ricky_denim", (0.16, 0.24, 0.42), rough=0.4, coat=0.4)
    beak = C.plastic("beak_yellow", (0.96, 0.62, 0.05), rough=0.18, coat=0.9)
    comb = C.vinyl("rooster_comb", (0.72, 0.02, 0.03))
    skin = C.plastic("rooster_leg", (0.96, 0.56, 0.05), rough=0.25, coat=0.8)
    claw = C.plastic("rooster_claw", (0.45, 0.28, 0.08), rough=0.3, coat=0.5)

    # --- legs: thick rooster legs, big feet, a brass spur at the back of each ankle
    for s in (-1, 1):
        x = s * 0.125
        hip, knee, ankle = Vector((x, 0, 0.88)), Vector((x * 1.05, -0.015, 0.52)), Vector((x, 0.005, 0.2))
        segment(hip, knee, 0.118, 0.1, skin, root, bulge=1.06, name="thigh")
        ball(knee, 0.104, skin, root, "knee")
        segment(knee, ankle, 0.09, 0.075, skin, root, bulge=1.04, name="shin")
        ball(ankle, 0.082, skin, root, "ankle")
        ring(knee - Vector((0, 0, 0.1)), 0.098, 0.005, C.rubber(), root, name="knee_gap")
        rod((x, 0.07, 0.2), (x, 0.17, 0.17), 0.016, C.brass(), root, r2=0.005, name="spur")
        foot(x, skin, claw)
        # detail: shingle plates, knee cap, piston, ankle collar, toe bands
        scales(hip.lerp(knee, 0.12), hip.lerp(knee, 0.85), 0.11, 4, 5, skin, root, size=0.034, name="thigh_scale")
        scales(knee.lerp(ankle, 0.15), knee.lerp(ankle, 0.85), 0.082, 4, 5, skin, root, size=0.028, name="shin_scale")
        ball(knee + Vector((0, -0.075, 0.0)), (0.075, 0.03, 0.07), C.steel(), root, "knee_cap")
        bolts((knee.x, knee.y, knee.z), 0.052, 6, root, "xz", 0.0065, -0.1)
        for z in (0.0, 1.0):
            ring(hip.lerp(knee, 0.04 + z * 0.9), 0.112 - 0.012 * z, 0.006, C.rubber(), root, name="thigh_band")
        rod((x, ankle.y + 0.06, knee.z - 0.04), (x, ankle.y + 0.07, ankle.z + 0.05), 0.014, C.steel(), root, name="piston_rod")
        rod((x, knee.y + 0.07, knee.z + 0.0), (x, knee.y + 0.075, knee.z - 0.17), 0.022, C.dark_steel(), root, name="piston_barrel")
        ring((x, ankle.y, ankle.z + 0.06), 0.09, 0.012, C.steel(), root, name="ankle_collar")
        bolts((x, ankle.y, ankle.z + 0.06), 0.095, 8, root, "xy", 0.0055, 0.0)
        for k, ang in enumerate((-0.42, 0.0, 0.42)):
            for f in (0.45, 0.8):
                q = Vector((x + math.sin(ang) * 0.2 * f, -0.2 - math.cos(ang) * 0.17 * f, 0.04))
                ring(q, 0.036, 0.006, C.rubber(), root, rot=(math.pi / 2 - 0.0, 0, ang), name="toe_band")
    # --- shorts and belt
    C.loft("shorts", [(0.78, 0.2, 0.15), (0.86, 0.27, 0.19), (0.96, 0.28, 0.2), (1.06, 0.26, 0.185)], denim, root, power=2.5)
    ring((0, 0, 1.04), 0.262, 0.026, C.leather("belt", (0.12, 0.06, 0.03)), root, name="belt")
    box((0, -0.255, 1.04), (0.09, 0.025, 0.07), C.brass(), root, "buckle", bevel=0.006)
    # --- chest: a vest over a cream breast
    chest = [(1.03, 0.25, 0.185), (1.12, 0.29, 0.205), (1.3, 0.325, 0.225), (1.48, 0.315, 0.215), (1.6, 0.22, 0.15), (1.68, 0.09, 0.07)]
    C.loft("vest", chest, vest, root, power=2.5)
    ball((0, -0.155, 1.36), (0.155, 0.1, 0.24), cream, root, "breast")
    for k in range(4):
        ball((0, -0.262, 1.5 - k * 0.12), 0.017, C.brass(), root, "button")
    box((0, -0.222, 1.33), (0.012, 0.01, 0.5), C.black(), root, "vest_seam", bevel=0)
    ball((0.17, -0.205, 1.5), (0.03, 0.012, 0.036), C.paint("pin_white", (0.95, 0.95, 0.9), coat=1), root, "bowling_pin_badge")
    # detail: breast scales, lapels, pocket flap, belt loops, denim seams and rivets
    for row in range(5):
        for k in range(4 - (row % 2)):
            xx = (k - (3 - (row % 2)) / 2) * 0.05
            zz = 1.56 - row * 0.055
            ball((xx, -0.236 + abs(xx) * 0.25, zz), (0.03, 0.012, 0.028), cream, root, "breast_scale")
    for sd in (-1, 1):
        rod((sd * 0.06, -0.245, 1.6), (sd * 0.13, -0.262, 1.42), 0.014, vest, root, name="lapel", r2=0.02)
        rod((sd * 0.06, -0.255, 1.6), (sd * 0.13, -0.272, 1.42), 0.004, C.paint("stitch", (0.9, 0.85, 0.6), coat=0), root, name="lapel_stitch")
        box((sd * 0.2, -0.275, 1.2), (0.1, 0.014, 0.075), vest, root, "pocket_flap", bevel=0.005)
        for z in (-0.034, 0.034):
            rod((sd * 0.15, -0.283, 1.2 + z), (sd * 0.25, -0.283, 1.2 + z), 0.003, C.paint("stitch", (0.9, 0.85, 0.6), coat=0), root, name="pocket_stitch")
        ball((sd * 0.2, -0.285, 1.2), 0.009, C.brass(), root, "pocket_button")
        box((sd * 0.16, -0.265, 1.04), (0.022, 0.012, 0.06), C.leather("belt", (0.12, 0.06, 0.03)), root, "belt_loop", bevel=0.003)
        rod((sd * 0.268, -0.02, 0.8), (sd * 0.268, -0.02, 1.02), 0.005, C.paint("stitch", (0.9, 0.85, 0.6), coat=0), root, name="side_seam")
        ball((sd * 0.215, -0.17, 0.98), 0.008, C.brass(), root, "rivet")
        ring((sd * 0.125, 0, 0.8), 0.145, 0.014, C.paint("cuff", (0.12, 0.18, 0.34), coat=0.4), root, name="shorts_cuff")
    # hackle: a ruff of long neck feathers lying down over the shoulders
    for ring_i, (reach, drop, count, tilt) in enumerate(((0.27, 0.13, 14, 0.0), (0.2, 0.08, 14, 0.5))):
        for k in range(count):
            a = math.tau * (k + 0.5 * ring_i) / count
            dirv = Vector((math.cos(a), math.sin(a) * 0.75, 0))
            base = Vector((dirv.x * 0.1, dirv.y * 0.08 - 0.01, 1.74 - ring_i * 0.03))
            tip = base + dirv * reach + Vector((0, 0, -drop))
            mid = base.lerp(tip, 0.5) + Vector((0, 0, 0.035))
            tube([base, mid, tip, tip + (tip - base).normalized() * 0.03], [(0.025, 0.008), (0.04, 0.012), (0.03, 0.01), (0.008, 0.005)],
                 red if (k + ring_i) % 2 else gold, root, "hackle", n=12, subdiv=1)
    rod((0, 0, 1.6), (0, -0.02, 1.74), 0.07, C.dark_steel(), root, name="neck")
    for k in range(4):
        ring((0, -0.005 - k * 0.003, 1.62 + k * 0.032), 0.082 - k * 0.004, 0.01, C.steel() if k % 2 else C.rubber(), root, name="neck_ring")
    C.cable([(0.04, -0.03, 1.6), (0.07, -0.06, 1.68), (0.05, -0.04, 1.76)], root, 0.007)
    C.cable([(-0.04, -0.03, 1.6), (-0.07, -0.06, 1.68), (-0.05, -0.04, 1.76)], root, 0.007)
    # --- tail fan
    cols = [red, gold, teal, red, gold, teal, red]
    for k in range(7):
        a = (k - 3) * 0.3
        base = Vector((0, 0.18, 1.0))
        tip = Vector((math.sin(a) * 0.55, 0.42 + abs(a) * 0.12, 1.0 + math.cos(a) * 0.62))
        mid = base.lerp(tip, 0.5) + Vector((0, 0.06, 0))
        tube([base, mid, tip, tip + (tip - base).normalized() * 0.04], [(0.02, 0.012), (0.075, 0.015), (0.06, 0.012), (0.02, 0.008)], cols[k], root, "tail_feather", n=16)
        rod(base.lerp(tip, 0.1), tip, 0.008, C.dark_steel(), root, name="tail_spine")
        tip2 = base + (tip - base) * 0.68 + Vector((0, 0.03, 0))
        tube([base, base.lerp(tip2, 0.5) + Vector((0, 0.07, 0)), tip2, tip2 + (tip2 - base).normalized() * 0.03], [(0.02, 0.012), (0.06, 0.016), (0.045, 0.012), (0.015, 0.008)], cols[(k + 1) % 7], root, "tail_inner", n=14, subdiv=1)
        ball(base.lerp(tip, 0.82), (0.035, 0.012, 0.05), cream, root, "tail_eye")
    ball((0, 0.2, 1.0), (0.1, 0.05, 0.1), C.steel(), root, "tail_mount")
    bolts((0, 0.2, 1.0), 0.07, 6, root, "xz", 0.0075, 0.04)
    # --- arms: red feathered sleeve, gold forearm, yellow three-fingered glove
    for s in (-1, 1):
        sh, el, wr = (0.37, 0, 1.5), (0.52, -0.02, 1.2), (0.47, -0.17, 0.95)
        j1 = empty(f"ricky_arm_{'l' if s < 0 else 'r'}", (s * sh[0], sh[1], sh[2]), root)
        j2 = empty(f"ricky_fore_{'l' if s < 0 else 'r'}", (s * el[0], el[1], el[2]), j1)
        S, E, W = (Vector((s * p[0], p[1], p[2])) for p in (sh, el, wr))
        ball(S, 0.125, red, j1, "shoulder")
        segment(S, E, 0.105, 0.09, red, j1, bulge=1.1, name="upper_arm")
        for k in range(3):
            ball(S.lerp(E, 0.3 + k * 0.22) + Vector((s * 0.085, 0.045, 0)), (0.03, 0.05, 0.06), gold if k % 2 == 0 else teal, j1, "sleeve_feather", rot=(0, 0, -s * 0.3))
        ball(E, 0.098, red, j2, "elbow")
        for sgn in (-1, 1):
            ball(E + Vector((sgn * 0.095, 0, 0)), 0.018, C.steel(), j2, "elbow_bolt")
        segment(E, W, 0.088, 0.072, gold, j2, bulge=1.05, name="forearm")
        for k in range(4):
            ball(E.lerp(W, 0.35 + k * 0.17) + Vector((s * 0.06, 0.05, -0.0)), (0.012, 0.075, 0.05), gold if k % 2 else teal, j2, "wing_feather", rot=(0, 0, -s * 0.25))
        C.hand((0.96, 0.62, 0.05), fingers=3, size=0.062, nail=claw)(tuple(W), j2, s)
        ring(S.lerp(E, 0.08), 0.118, 0.01, C.steel(), j1, rot=(0, 1.35 * s, 0), name="shoulder_collar")
        ring(W + Vector((0, 0.01, 0.03)), 0.078, 0.014, C.steel(), j2, rot=((W - E).angle(Vector((0, 0, 1))) * 0 + 0.1, 0, 0), name="wrist_cuff")
        ring(E.lerp(W, 0.08), 0.092, 0.006, C.rubber(), j2, name="elbow_gap")
        for k in range(4):
            q = S.lerp(E, 0.2 + k * 0.2)
            ball(q + Vector((s * 0.02, -0.075, 0.03)), (0.045, 0.014, 0.05), red if k % 2 else gold, j1, "sleeve_scale", rot=(0.4, 0, -s * 0.25))
        C.cable([E + Vector((s * 0.06, 0.06, 0.05)), E + Vector((s * 0.07, 0.08, -0.03)), E + Vector((s * 0.05, 0.06, -0.1))], j2, 0.007)
    # --- head
    head = empty("ricky_head", (0, -0.03, 1.72), root)
    skull = [(1.69, 0.08, 0.09, 0, -0.04), (1.76, 0.17, 0.18, 0, -0.04), (1.87, 0.215, 0.225, 0, -0.04), (1.98, 0.19, 0.2, 0, -0.04), (2.06, 0.11, 0.12, 0, -0.04), (2.1, 0.03, 0.03, 0, -0.04)]
    C.loft("head", skull, cream, head, power=2.2)
    for k, (x, z, r_) in enumerate(((0, 2.12, 0.08), (-0.075, 2.09, 0.068), (0.075, 2.09, 0.068), (-0.13, 2.03, 0.052), (0.13, 2.03, 0.052))):
        ball((x, -0.035, z), (r_, r_ * 0.62, r_ * 1.25), comb, head, "comb")
    ball((0, -0.205, 1.7), (0.032, 0.022, 0.07), comb, head, "wattle")
    tube([(0, -0.19, 1.865), (0, -0.28, 1.862), (0, -0.38, 1.84), (0, -0.46, 1.8), (0, -0.49, 1.775)], [(0.085, 0.06), (0.078, 0.056), (0.055, 0.04), (0.028, 0.022), (0.006, 0.006)], beak, head, "beak_upper", n=20)
    jaw = empty("ricky_jaw", (0, -0.2, 1.8), head)
    tube([(0, -0.19, 1.8), (0, -0.28, 1.785), (0, -0.37, 1.765), (0, -0.42, 1.752)], [(0.07, 0.034), (0.06, 0.03), (0.036, 0.02), (0.006, 0.006)], beak, jaw, "beak_lower", n=20)
    for s in (-1, 1):
        C.eye((s * 0.132, -0.19, 1.93), 0.062, head, iris=(0.7, 0.3, 0.03), lid=cream, lid_tilt=-s * 0.16)
        C.cheek((s * 0.155, -0.17, 1.8), head, 0.032)
    # detail: face plate, ear grilles, brow plumes, head plume, beak ridge, nostrils, mouth, lashes
    for s in (-1, 1):
        ball((s * 0.205, -0.03, 1.87), (0.045, 0.02, 0.06), C.dark_steel(), head, "ear_grille", rot=(0, 0, s * 1.4))
        for k in range(3):
            ring((s * 0.222, -0.03, 1.87), 0.034 - k * 0.011, 0.004, C.steel(), head, rot=(0, math.pi / 2, 0), name="ear_ring")
        ball((s * 0.12, -0.215, 1.99), (0.065, 0.025, 0.02), red, head, "brow_plume", rot=(0, -s * 0.35, 0))
        ball((s * 0.06, -0.23, 1.805), (0.012, 0.01, 0.008), C.black(), head, "nostril")
        ball((s * 0.135, -0.208, 1.865), (0.07, 0.014, 0.025), cream, head, "lower_lid")
    for k in range(3):
        tube([(0, -0.03, 2.1), (0.03 * (k - 1), -0.02, 2.19 + k * 0.01), (0.075 * (k - 1), -0.01, 2.26 + k * 0.02)], [(0.014, 0.006), (0.034, 0.01), (0.006, 0.004)], (red, gold, teal)[k], head, "head_plume", n=10, subdiv=1)
    rod((0, -0.35, 1.848), (0, -0.46, 1.8), 0.008, C.paint("beak_ridge", (1.0, 0.8, 0.2), coat=0.9), head, name="beak_ridge")
    ball((0, -0.3, 1.77), (0.055, 0.1, 0.012), C.black(), jaw, "mouth_inside")
    for sd in (-1, 1):
        for k in range(3):
            ball((sd * (0.02 + k * 0.01), -0.32 - k * 0.03, 1.775), 0.006, cream, jaw, "tooth")
    head.scale = (1.12, 1.12, 1.12)
    return root
