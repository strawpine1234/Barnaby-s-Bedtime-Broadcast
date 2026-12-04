"""Arm joints for the cast, and one distinct pose per character per place.

A pose is a dict:
  l, r   (forward, outward, elbow bend) in radians for the screen-left/right arm
  head   (nod, turn, tilt) added to the character's resting head angle
  ll, lr (hip forward, splay, knee bend), only for characters in LEGS
  sit    height of the hips above the spot it is placed on
  lean   whole body tipped forward; turn: extra body rotation
"""
import bpy
from mathutils import Vector

# Shoulder and elbow on the +x side; the other side mirrors them.
ARMS = {
    "odette": ((0.25, 0.02, 1.68), (0.44, 0.06, 1.3)),
    "wallace": ((0.5, 0, 1.45), (0.82, -0.06, 1.06)),
    "pippin": ((0.2, -0.02, 0.8), (0.4, -0.06, 0.6)),
    "barnaby": ((0.39, 0, 1.75), (0.6, 0, 1.25)),
    "understudy": ((0.3, 0, 1.7), (0.47, 0.03, 1.17)),
}
# Hip and knee on the +x side, only for characters that sit.
LEGS = {"understudy": ((0.14, 0, 1.0), (0.18, -0.05, 0.54))}
UPPER = ("owl_wing", "walrus_upper", "pango_arm", "pango_armplates", "gown_sleeve", "stolen_sleeve", "stolen_wing")
FORE = ("walrus_fore", "badger_fore")
# Things held in the screen-left hand: centre and radius.
HELD = {"wallace": ((-0.79, -0.47, 0.4), 0.36), "barnaby": ((-0.52, -0.38, 0.57), 0.24)}


def rig(root):
    """Hang arm parts from shoulder and elbow empties. Call with root at the origin."""
    name = root.name
    bpy.context.view_layer.update()
    joints = {}
    for side, s in (("l", -1), ("r", 1)):
        parent = root
        for part, at in zip(("arm", "fore"), ARMS[name]):
            e = bpy.data.objects.new(f"{name}_{part}_{side}", None)
            bpy.context.scene.collection.objects.link(e)
            e.empty_display_size = 0.1
            e.location = (s * at[0], at[1], at[2])
            bpy.context.view_layer.update()
            e.parent = parent
            e.matrix_parent_inverse = parent.matrix_world.inverted()
            bpy.context.view_layer.update()
            joints[part, side] = parent = e
    if name in LEGS:
        for side, s in (("l", -1), ("r", 1)):
            parent = root
            for part, at in zip(("thigh", "shin"), LEGS[name]):
                e = bpy.data.objects.new(f"{name}_{part}_{side}", None)
                bpy.context.scene.collection.objects.link(e)
                e.empty_display_size = 0.1
                e.location = (s * at[0], at[1], at[2])
                bpy.context.view_layer.update()
                e.parent = parent
                e.matrix_parent_inverse = parent.matrix_world.inverted()
                bpy.context.view_layer.update()
                joints[part, side] = parent = e
    moves = []
    for ob in root.children:
        if ob.type == "EMPTY":
            continue
        centre = sum((ob.matrix_world @ Vector(c) for c in ob.bound_box), Vector()) / 8
        part = ob.get("arm_part")
        if ob.name.startswith(FORE):
            part = "fore"
        elif ob.name.startswith(UPPER):
            part = "arm"
        elif not part and name in HELD and (centre - Vector(HELD[name][0])).length < HELD[name][1]:
            part = "fore"
        if not part and name in LEGS and abs(centre.x) > 0.08 and not ob.name.startswith("wire"):
            hip, knee = (p[2] for p in LEGS[name])
            if centre.z < hip + 0.01:
                part = "thigh" if centre.z > knee - 0.015 else "shin"
        if part:
            moves.append((ob, joints[part, "l" if centre.x < 0 else "r"]))
    for ob, joint in moves:
        world = ob.matrix_world.copy()
        ob.parent = joint
        ob.matrix_parent_inverse = joint.matrix_world.inverted()
        ob.matrix_world = world
    return root


HANG = (0, 0, 0)
# Dropped in a corner like a puppet nobody picked up.
SLUMP = {"l": (0.15, 0.15, 0.9), "r": (0.1, 0.25, 0.95), "ll": (1.22, 0.3, 0.05), "lr": (1.9, 0.12, 1.4),
         "head": (0.3, 0, 0.25), "lean": -0.3, "sit": 0.13}
POSES = {
    # Bedroom Stage: still performing for nobody.
    ("1A", "odette"): {"l": (0.5, 0.15, 0), "r": (0.5, 0.15, 0), "head": (0.12, 0, 0)},
    ("1A", "wallace"): {"l": (0.9, 0.1, 0.5), "r": HANG, "head": (0, 0.12, 0.08)},
    ("1A", "barnaby"): {"l": (0.35, 0.55, 0.5), "r": (0.35, 0.55, 0.5)},
    # Studio Floor
    ("1B", "odette"): {"l": (0.1, 1.15, 0), "r": (0.1, 1.0, 0), "head": (0.1, 0, -0.75)},
    ("1B", "wallace"): {"l": (0.1, 0, 0), "r": (1.2, 0.1, 0.3), "lean": 0.14, "head": (-0.12, -0.2, 0)},
    ("1B", "barnaby"): {"l": (1.5, 0.15, 0.7), "r": HANG, "head": (0, 0.15, 0.35)},
    # Prop Store: Odette's back is turned, her head is not. Pippin covers his eyes.
    ("2", "odette"): {"l": (-0.1, 0.2, 0), "r": (-0.1, 0.2, 0), "turn": 2.6, "head": (0, -2.6, -0.2)},
    ("2", "pippin"): {"l": (1.5, -0.35, 1.0), "r": (1.5, -0.35, 1.0), "head": (0.1, 0, -0.2)},
    # Playroom Set: waving.
    ("3", "pippin"): {"l": (0.4, 2.0, 0.5), "r": (0.2, 0.2, 0.2), "head": (0, 0.1, 0.2), "turn": -0.15},
    # Halls
    ("4A", "odette"): {"l": (0.2, 0.35, 0), "r": (-0.35, 0.1, 0), "lean": 0.2, "head": (-0.15, 0.1, -0.9)},
    ("7A", "wallace"): {"l": (1.25, 0, 0.2), "r": (1.35, 0, 0.2), "lean": 0.08, "head": (0, 0, 0.15)},
    ("7A", "barnaby"): {"l": (0.8, 0.5, 0.9), "r": (-0.2, 0.1, 0.1), "lean": 0.1, "head": (-0.08, -0.1, -0.35), "turn": 0.35},
    # Corners: close to the lens and looking into it.
    ("4B", "odette"): {"l": (0.9, 0.5, 0), "r": (0.2, 0.1, 0), "lean": 0.12, "head": (-0.35, 0, 0.35)},
    ("7B", "wallace"): {"l": HANG, "r": (0.3, 0.2, 0.9), "head": (-0.3, 0.1, -0.2), "turn": -0.2},
    ("7B", "barnaby"): {"l": (1.3, 0, 0.4), "r": (1.65, 0.1, 0.3), "lean": 0.1, "head": (-0.3, 0, 0.2)},
    # Wardrobe: hiding among the costumes.
    ("5", "odette"): {"l": (1.0, -0.35, 0), "r": (1.0, -0.35, 0), "head": (0.2, 0.2, -0.3)},
    ("5", "pippin"): {"l": (0, 0.95, 0.1), "r": (0, 0.95, 0.1), "head": (-0.1, -0.35, 0)},
    ("5", "understudy"): SLUMP,
    # Pippin's other hiding places: counting, peeking, or very still.
    ("1A", "pippin"): {"l": (1.5, -0.35, 1.0), "r": (1.5, -0.35, 1.0), "head": (0.1, 0, 0.2)},
    ("1B", "pippin"): {"l": (0, 0.95, 0.1), "r": (0, 0.95, 0.1), "head": (-0.1, 0.35, 0)},
    ("4A", "pippin"): {"l": (0.55, 0.15, 0.4), "r": (0.55, 0.15, 0.4), "head": (-0.1, 0.2, 0.15)},
    ("7A", "pippin"): {"l": (0.4, 1.6, 0.5), "r": HANG, "head": (0, 0.1, -0.2)},
    ("4B", "pippin"): {"l": (1.5, -0.35, 1.0), "r": (1.5, -0.35, 1.0), "head": (0.1, 0, -0.25)},
    ("7B", "pippin"): {"l": (0, 0.95, 0.1), "r": (0, 0.95, 0.1), "head": (-0.15, -0.3, 0)},
    # Control booth
    ("booth", "odette"): {"l": (0.5, -0.05, 0), "r": (0.3, 0.2, 0), "lean": 0.06, "head": (-0.05, 0.15, -0.62)},
    ("booth", "wallace"): {"l": (1.7, 0, 0.6), "r": (1.7, 0, 0.6), "head": (0, 0, 0, 0.03)},
    ("booth", "understudy"): {**SLUMP, "l": (-0.25, 0.1, 0.3), "r": (-0.2, 0.1, 0.25), "head": (0.2, 0, -0.75)},
    # Jumpscares: arms coming up for a hug.
    ("scare", "odette"): {"l": (0.6, 1.3, 0), "r": (0.6, 1.3, 0)},
    ("scare", "wallace"): {"l": (1.6, 0.35, 0.3), "r": (1.6, 0.35, 0.3)},
    ("scare", "pippin"): {"l": (0.5, 1.1, 0.3), "r": (0.5, 1.1, 0.3), "head": (-0.15, 0, 0)},
    ("scare", "barnaby"): {"l": (1.6, 0.35, 0.3), "r": (1.6, 0.35, 0.3)},
    ("scare", "understudy"): {"l": (1.6, 0.25, 0.3), "r": (1.6, 0.25, 0.3)},
}


# (nod, turn, tilt, lift); Wallace needs the lift to keep his jaw off his shoulders.
# Seen in the booth doorway, they tip their heads like a child meeting something new.
CURIOUS = {"odette": (0.06, 0.1, 0.22), "wallace": (-0.14, -0.06, -0.38, 0.06)}


def turn_head(name, angles):
    skull = bpy.data.scenes["BBB"].objects[name + "_head"]
    if "rest" not in skull:
        skull["rest"] = list(skull.rotation_euler)
    if "rest_z" not in skull:
        skull["rest_z"] = skull.location.z
    nod, turn, tilt, *lift = angles
    skull.location.z = skull["rest_z"] + (lift[0] if lift else 0)
    x, y, z = skull["rest"]
    skull.rotation_euler = (x + nod, y + tilt, z + turn)


def wonder(name, amount):
    """Head between its booth pose (0) and fully tipped (1)."""
    amount = amount * amount * (3 - 2 * amount)
    start = POSES["booth", name]["head"]
    turn_head(name, [a + (b - a) * amount for a, b in zip(start, CURIOUS[name])])


def strike(place, name, instance=None):
    """Put a character into its pose for a place. Poses replace each other."""
    objects = bpy.data.scenes["BBB"].objects
    pose = POSES.get((place, name), {})
    for side, s in (("l", -1), ("r", 1)):
        forward, out, bend = pose.get(side, HANG)
        objects[f"{name}_arm_{side}"].rotation_euler = (-forward, -s * out, 0)
        objects[f"{name}_fore_{side}"].rotation_euler = (-bend, 0, 0)
        if name in LEGS:
            forward, out, bend = pose.get("l" + side, HANG)
            objects[f"{name}_thigh_{side}"].rotation_euler = (-forward, 0, s * out)
            objects[f"{name}_shin_{side}"].rotation_euler = (bend, 0, 0)
    turn_head(name, pose.get("head", HANG))
    if instance:
        instance.rotation_euler.x += pose.get("lean", 0)
        instance.rotation_euler.z += pose.get("turn", 0)
        if "sit" in pose:
            hip = Vector((0, 0, LEGS[name][0][2]))
            instance.location += Vector((0, 0, pose["sit"])) - instance.rotation_euler.to_matrix() @ hip
