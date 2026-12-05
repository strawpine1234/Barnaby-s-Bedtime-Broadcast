"""What a posed character would pass through where it stands.

Small litter it touches is hidden while it is in the picture (the change happens
under camera static); anything else is a blocker, and the spot has to move."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import bbb_mess

SMALL = 0.6 # Litter bigger than this across is never hidden; move the character instead.


def _tree(objects, matrix, depsgraph):
    verts, polys = [], []
    for o in objects:
        ev = o.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        m = matrix(o)
        base = len(verts)
        verts += [m @ v.co for v in mesh.vertices]
        polys += [[base + i for i in p.vertices] for p in mesh.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)


def _size(objects):
    pts = [o.matrix_world @ Vector(c) for o in objects if o.type == "MESH" for c in o.bound_box]
    if not pts:
        return 0.0
    return max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))


def touching(name, instance):
    """(litter to hide, blockers) for a character placed by instance in the current scene."""
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    source = bpy.data.scenes["BBB"].view_layers[0]
    source.update()
    place = instance.matrix_world
    body = _tree([o for o in bpy.data.collections["CH_" + name].all_objects if o.type == "MESH"],
                 lambda o: place @ o.matrix_world, source.depsgraph)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    pieces = {}
    for _, _, root in bbb_mess.PIECES:
        for ob in [root, *root.children_recursive]:
            pieces[ob.name] = root
    hide, block = set(), []
    for ob in scene.objects:
        if ob.type != "MESH" or ob.name.startswith("who_"):
            continue
        if not body.overlap(_tree([ob], lambda o: o.matrix_world, depsgraph)):
            continue
        root = pieces.get(ob.name)
        group = [root, *root.children_recursive] if root else [ob]
        litter = root is not None or ob.name.startswith(("sheet", "rubble"))
        # Clothes lie flat and wide: lifted out whole from a picture where anyone stands on them.
        if litter and (_size(group) <= SMALL or (root and root.name.startswith("mess_clothes"))):
            hide.update(o.name for o in group)
        else:
            block.append(ob.name)
    return [scene.objects[n] for n in sorted(hide)], block
