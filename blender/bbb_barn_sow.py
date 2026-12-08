"""Sally the Sow: five feet tall (about 1.5 m), a show animatronic with soft vinyl body segments
(thighs, upper arms, hips, feet) and hard mechanical limbs between them: glossy shin and forearm
shells, bare steel knee, elbow, wrist and ankle joints. Gingham dress, apron, mini-pin necklace,
a tray of plastic pies.

Faces -Y, stands at the origin. Joint empties: sally_arm_l/r (shoulder), sally_fore_l/r (elbow),
sally_head and sally_jaw.
"""
import math

import bpy
from mathutils import Vector

import bbb_barn_cast as C
from bbb_lib import ball, box, empty, ring, rod

HEIGHT = 1.52


def gingham(name, light, dark, period=0.05, radius=0.22):
    """Real gingham: light squares, mid stripes and dark squares where they cross, wrapped round z."""
    name = "barn_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Coat Weight"].default_value = 0.0
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])

    def math_node(op, a=None, b=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    angle = math_node("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    u = math_node("MULTIPLY", angle, radius / period)
    v = math_node("MULTIPLY", sep.outputs["Z"], 1.0 / period)
    su = math_node("LESS_THAN", math_node("FRACT", u), 0.5)
    sv = math_node("LESS_THAN", math_node("FRACT", v), 0.5)
    total = math_node("MULTIPLY", math_node("ADD", su, sv), 0.5)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    mid = tuple((a + b) / 2 + 0.05 for a, b in zip(light, dark))
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.4
    ramp.color_ramp.elements[1].color = (*mid, 1)
    e = ramp.color_ramp.elements.new(0.9)
    e.color = (*light, 1)
    nt.links.new(total, ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def joint(at, r, parent, axis=(1, 0, 0)):
    """An exposed steel joint: a ball on a dark axle, nothing more."""
    at, axis = Vector(at), Vector(axis).normalized()
    ball(at, r, C.steel(), parent, "joint")
    rod(at - axis * r * 1.3, at + axis * r * 1.3, r * 0.42, C.dark_steel(), parent, name="axle")
    for sgn in (-1, 1):
        ball(at + axis * sgn * r * 1.32, (r * 0.3, r * 0.3, r * 0.16), C.dark_steel(), parent, "axle_cap",
             rot=axis.to_track_quat("Z", "Y").to_euler())


def segment(a, b, r1, r2, material, parent, name):
    a, b = Vector(a), Vector(b)
    rod(a, b, r1, material, parent, r2=r2, name=name)
    ball(a, r1, material, parent, name + "_end")
    ball(b, r2, material, parent, name + "_end")


def sow():
    root = C.begin("sally")
    soft = C.vinyl("sow_skin", (0.86, 0.56, 0.54))
    shell = C.plastic("sow_shell2", (0.88, 0.62, 0.6), rough=0.34, coat=0.25)
    snout_m = C.vinyl("sow_snout2", (0.78, 0.42, 0.42))
    dress = gingham("sally_gingham2", (0.95, 0.93, 0.9), (0.55, 0.09, 0.12))
    cream = C.felt("sally_apron2", (0.9, 0.88, 0.82))
    red = C.plastic("sally_red", (0.5, 0.08, 0.1), coat=0.7)
    shoe = C.leather("sally_shoe", (0.4, 0.04, 0.05))

    # --- legs: soft thigh, bare knee joint, glossy shin, bare ankle, soft trotter in a shoe
    for s in (-1, 1):
        x = s * 0.1
        hip, knee, ankle = Vector((x, 0, 0.82)), Vector((x, 0, 0.47)), Vector((x, 0, 0.12))
        segment(hip, knee + Vector((0, 0, 0.07)), 0.1, 0.078, soft, root, "thigh")
        joint(knee, 0.046, root)
        segment(knee - Vector((0, 0, 0.06)), ankle + Vector((0, 0, 0.055)), 0.062, 0.046, shell, root, "shin")
        C.seam((x, 0, 0.3), (0, 0, 1), 0.062, root)
        joint(ankle, 0.034, root)
        ball((x, -0.06, 0.05), (0.075, 0.15, 0.05), shoe, root, "shoe")
        ring((x, -0.01, 0.1), 0.052, 0.007, C.brass(), root, name="strap")
        box((x, -0.06, 0.008), (0.13, 0.28, 0.016), C.black(), root, "sole", bevel=0.006)
    ball((0, 0, 0.84), (0.2, 0.15, 0.1), soft, root, "pelvis")

    # --- body: a flared gingham skirt, apron, bodice and puffed sleeves over a soft torso
    skirt = C.loft("skirt", [(0.66, 0.3, 0.3), (0.74, 0.262, 0.262), (0.82, 0.222, 0.222), (0.9, 0.19, 0.185), (0.96, 0.168, 0.16)],
                   dress, root, n=72, power=2.0, subdiv=1)
    for v in skirt.data.vertices: # Pleats: the cloth gathers and falls in folds.
        a = math.atan2(v.co.y, v.co.x)
        k = 1.0 + 0.045 * math.sin(a * 22) * (1.0 - (v.co.z - 0.66) / 0.4 * 0.7)
        v.co.x *= k
        v.co.y *= k
    ring((0, 0, 0.67), 0.298, 0.016, cream, root, name="hem")
    ring((0, 0, 0.95), 0.17, 0.02, red, root, name="sash")
    C.loft("bodice", [(0.94, 0.17, 0.13), (1.0, 0.19, 0.145), (1.1, 0.215, 0.155), (1.17, 0.17, 0.12), (1.2, 0.08, 0.07)], dress, root, power=2.4)
    box((0, -0.15, 0.83), (0.24, 0.02, 0.24), cream, root, "apron", bevel=0.015, rot=(0.15, 0, 0))
    ball((0, -0.13, 1.08), (0.1, 0.035, 0.075), cream, root, "bib")
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        ball((math.cos(a) * 0.11, -math.sin(a) * 0.09, 1.2), (0.012, 0.012, 0.022), C.paint("pin_white", (0.95, 0.95, 0.9), coat=1), root, "necklace_pin")

    # --- arms: soft puff and upper arm, bare elbow, glossy forearm, bare wrist, hand
    hold = C.hand((0.93, 0.55, 0.6), fingers=4, size=0.044)
    for s in (-1, 1):
        side = "l" if s < 0 else "r"
        sh = Vector((s * 0.21, 0, 1.08))
        el = Vector((s * 0.25, -0.01, 0.84))
        wr = Vector((s * 0.25, -0.27, 0.86)) if s < 0 else Vector((s * 0.25, -0.03, 0.62))
        j1 = empty(f"sally_arm_{side}", sh, root)
        j2 = empty(f"sally_fore_{side}", el, j1)
        ball(sh + Vector((s * 0.02, 0, 0.03)), (0.075, 0.07, 0.065), dress, j1, "puff_sleeve")
        joint(sh, 0.036, j1, (1, 0, 0))
        segment(sh + Vector((0, 0, -0.03)), el + Vector((0, 0, 0.05)), 0.058, 0.05, soft, j1, "upper_arm")
        joint(el, 0.04, j2)
        d = (wr - el).normalized()
        segment(el + d * 0.055, wr - d * 0.05, 0.043, 0.034, shell, j2, "forearm")
        C.seam(el.lerp(wr, 0.55), d, 0.04, j2)
        joint(wr, 0.03, j2)
        hold((wr.x, wr.y, wr.z - 0.01), j2, s)
    # The tray of pies, carried in the left hand.
    tc = Vector((-0.25, -0.3, 0.9))
    box(tc, (0.38, 0.3, 0.018), C.steel(), root, "tray", bevel=0.008)
    for k, (dx, dy) in enumerate(((-0.09, -0.04), (0.09, -0.05), (0.0, 0.07))):
        p = tc + Vector((dx, dy, 0.009))
        rod(p, p + Vector((0, 0, 0.04)), 0.058, C.plastic("pie_crust", (0.75, 0.48, 0.17), rough=0.55, coat=0.1), root, name="pie")
        rod(p + Vector((0, 0, 0.038)), p + Vector((0, 0, 0.046)), 0.043,
            C.plastic("pie_fill%d" % k, [(0.5, 0.04, 0.08), (0.7, 0.28, 0.05), (0.2, 0.1, 0.35)][k], rough=0.12, coat=1), root, name="filling")

    # --- neck and head
    rod((0, 0, 1.17), (0, -0.015, 1.27), 0.05, C.dark_steel(), root, name="neck")
    ring((0, -0.005, 1.2), 0.056, 0.011, soft, root, name="neck_collar")
    head = empty("sally_head", (0, -0.02, 1.27), root)
    skull = [(1.26, 0.12, 0.12, 0, -0.02), (1.3, 0.165, 0.15, 0, -0.02), (1.36, 0.188, 0.168, 0, -0.02),
             (1.43, 0.172, 0.152, 0, -0.02), (1.48, 0.1, 0.09, 0, -0.02), (1.505, 0.03, 0.03, 0, -0.02)]
    C.loft("head", skull, shell, head, power=2.2)
    C.band(skull, 1.3, head)
    # A short, wide snout ending in a soft flat disc with big nostrils.
    C.loft("snout", [(-0.12, 0.088, 0.066, 0, 1.335), (-0.175, 0.082, 0.062, 0, 1.335), (-0.215, 0.076, 0.057, 0, 1.335)], snout_m, head, axis="y", power=2.2)
    ball((0, -0.226, 1.335), (0.082, 0.024, 0.062), snout_m, head, "snout_disc")
    for s_ in (-1, 1):
        ball((s_ * 0.03, -0.247, 1.34), (0.0125, 0.007, 0.022), C.black(), head, "nostril", rot=(0, s_ * 0.3, 0))
        # Big round eyes, set close, under a soft brow.
        C.eye((s_ * 0.078, -0.148, 1.4), 0.04, head, iris=(0.3, 0.5, 0.25), lid=shell, lid_tilt=s_ * 0.05)
        # Round rosy cheek pads.
        C.cheek((s_ * 0.122, -0.14, 1.305), head, 0.042, (0.78, 0.3, 0.32))
        # Upright rounded ears with a darker inside.
        ball((s_ * 0.135, -0.03, 1.5), (0.082, 0.03, 0.092), shell, head, "ear", rot=(0, s_ * 0.45, 0))
        ball((s_ * 0.135, -0.05, 1.5), (0.058, 0.014, 0.068), snout_m, head, "ear_inner", rot=(0, s_ * 0.45, 0))
        # The jaw pivot on each side, bare steel.
        C.jaw_hinge((0.172, -0.03, 1.27), head, 0.017) if s_ > 0 else None
    # The mouth hangs open on its hinge: a dark cavity, two steel rods and a lower jaw plate.
    ball((0, -0.075, 1.255), (0.12, 0.105, 0.05), C.black(), head, "mouth_cavity")
    jaw = empty("sally_jaw", (0, -0.03, 1.27), head)
    ball((0, -0.085, 1.2), (0.115, 0.115, 0.048), shell, jaw, "lower_jaw", rot=(0.18, 0, 0))
    ball((0, -0.17, 1.205), (0.065, 0.03, 0.03), snout_m, jaw, "chin_pad", rot=(0.18, 0, 0))
    for s_ in (-1, 1):
        rod((s_ * 0.06, -0.06, 1.283), (s_ * 0.06, -0.08, 1.21), 0.007, C.dark_steel(), head, name="jaw_rod")
    bow = C.plastic("sally_bow", (0.5, 0.08, 0.1), coat=0.4)
    ball((-0.04, -0.07, 1.515), (0.05, 0.026, 0.038), bow, head, "bow_l", rot=(0, 0.5, 0))
    ball((0.04, -0.07, 1.515), (0.05, 0.026, 0.038), bow, head, "bow_r", rot=(0, -0.5, 0))
    ball((0.0, -0.07, 1.515), 0.02, bow, head, "bow_knot")
    return root
