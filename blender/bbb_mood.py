"""Camera lighting: rooms nearly black, with hard slivers of light that catch
only part of whoever is standing there. Each beam touches its own character
and nothing else, so it leaves no spotlight circles on the scenery.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from bbb_lib import lamp

# How much of each room's ordinary light survives.
DIM = {"1A": 0.17, "1B": 0.28, "2": 0.27, "3": 0.28, "4A": 0.36, "4B": 0.2, "5": 0.25, "7A": 0.36, "7B": 0.2}
WARM, COLD, SICK = (1, 0.72, 0.42), (0.6, 0.78, 0.95), (0.78, 0.95, 0.7)
# (part, side the light comes from, lit radius in metres, strength, colour)
# part: "l"/"r" for that hand, or (x, z) on the body. Side -1 is screen left.
SLIVERS = {
    ("1A", "odette"): [((-0.12, 2.12), -1, 0.2, 13, COLD)],
    ("1A", "barnaby"): [((0.12, 2.1), 1, 0.17, 12, WARM)],
    ("1A", "wallace"): [((0.16, 1.68), 1, 0.24, 11, WARM), ("l", -1, 0.17, 7, COLD)],
    ("1B", "odette"): [((0.12, 2.12), 1, 0.19, 15, COLD), ("l", -1, 0.3, 9, COLD)],
    ("1B", "wallace"): [((-0.14, 1.72), -1, 0.24, 13, COLD), ("r", 1, 0.2, 10, WARM)],
    ("1B", "barnaby"): [((0.1, 2.1), 1, 0.17, 14, WARM), ("r", 1, 0.2, 8, WARM)],
    ("2", "odette"): [((-0.13, 2.12), -1, 0.18, 12, WARM)],
    ("2", "pippin"): [((0, 1.02), -1, 0.22, 13, WARM)],
    ("3", "pippin"): [((-0.05, 1.0), -1, 0.22, 14, WARM), ("l", -1, 0.16, 10, WARM)],
    ("4A", "odette"): [((-0.12, 2.1), -1, 0.19, 13, SICK), ("l", -1, 0.18, 6, SICK)],
    ("7A", "wallace"): [((0.15, 1.7), 1, 0.22, 12, WARM), ("l", -1, 0.18, 10, WARM)],
    ("7A", "barnaby"): [((-0.1, 2.08), -1, 0.24, 14, WARM), ("r", 1, 0.2, 8, WARM)],
    ("4B", "odette"): [((0.12, 2.12), 1, 0.2, 8, SICK), ("l", -1, 0.2, 5, SICK)],
    ("7B", "wallace"): [((-0.15, 1.72), -1, 0.23, 8, WARM), ("l", -1, 0.16, 5, WARM)],
    ("7B", "barnaby"): [((0.11, 2.08), 1, 0.24, 9, WARM), ("r", 1, 0.17, 6, COLD)],
    ("5", "odette"): [((-0.12, 2.12), -1, 0.18, 12, WARM)],
    ("5", "pippin"): [((-0.05, 1.02), -1, 0.21, 13, WARM)],
    ("1A", "pippin"): [((0, 1.02), -1, 0.22, 12, WARM)],
    ("1B", "pippin"): [((0.05, 1.02), 1, 0.22, 13, COLD)],
    ("4A", "pippin"): [((-0.05, 1.02), -1, 0.22, 12, SICK)],
    ("7A", "pippin"): [((0.05, 1.0), 1, 0.24, 14, WARM)],
    ("4B", "pippin"): [((0.05, 1.02), 1, 0.21, 8, SICK)],
    ("7B", "pippin"): [((-0.05, 1.02), -1, 0.21, 8, WARM)],
    ("5", "understudy"): [((0.04, 2.05), -1, 0.25, 6, SICK), ("l", -1, 0.17, 6, SICK)],
}
REACH = 1.7
GAIN = 7


def apply(cam_id, cast, poses):
    """Call once per built room, after every character has been posed."""
    scene = bpy.context.scene
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= DIM[cam_id]
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.12
    source = bpy.data.scenes["BBB"]
    source.view_layers[0].update()
    for name, ob in cast.items():
        turn = poses.get((cam_id, name), {}).get("turn", 0)
        facing = Euler((ob.rotation_euler.x, 0, ob.rotation_euler.z - turn)).to_matrix()
        place = Matrix.Translation(ob.location) @ ob.rotation_euler.to_matrix().to_4x4()
        for part, side, radius, strength, color in SLIVERS.get((cam_id, name), []):
            if isinstance(part, str):
                root = source.objects[name].matrix_world.inverted()
                joint = source.objects[f"{name}_fore_{part}"].matrix_world
                at = place @ (root @ (joint @ Vector((0, -0.12, -0.45))))
            else:
                at = ob.location + facing @ Vector((part[0], -0.15, part[1]))
            flat = Matrix.Rotation(ob.rotation_euler.z - turn, 3, "Z")
            # Tall faces are lit from below: creepier, and clear of the low ceilings.
            rise = -0.45 if at.z > 1.5 else 0.5
            start = at + flat @ Vector((side * 0.8, -0.65, rise)).normalized() * REACH
            beam = lamp(start, at, strength * GAIN * REACH ** 2, color, kind="SPOT", size=2 * math.atan(radius / REACH))
            beam.data.spot_blend = 0.22
            beam.data.shadow_soft_size = 0.02
            beam.light_linking.receiver_collection = bpy.data.collections["CH_" + name]
            beam.light_linking.blocker_collection = bpy.data.collections["CH_" + name]
