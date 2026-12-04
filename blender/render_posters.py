"""The hall cameras again, with a paper pinned over the show poster.

Run make_papers.ps1 first. Writes <camera image>__p_missing.png and __p_news.png.
"""
import sys

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import importlib
import math
import os

import bpy

import bbb_lib
import bbb_cast
import bbb_pose
import bbb_mood
import bbb_rooms
import bbb_clear
for module in (bbb_lib, bbb_cast, bbb_pose, bbb_mood, bbb_rooms, bbb_clear):
    importlib.reload(module)
# CAMS=1A,4A renders only those cameras; ONLY=pippin only the line-ups he is in.
CAMS = os.environ.get("CAMS", "").split(",") if os.environ.get("CAMS") else None
bbb_rooms.ONLY = os.environ.get("ONLY") or None

ASSETS = r"C:\Users\antho\Desktop\FNAF Fangame\assets"
# Where the show poster hangs: x, y, z, turn, width. See bbb_rooms.hallway and corner.
PLACES = {
    "4A": (1.446, 3.5, 1.65, -math.pi / 2, 0.85),
    "4B": (0.8, 4.16, 1.75, 0.0, 0.75),
    "7A": (-1.446, 3.5, 1.65, math.pi / 2, 0.85),
}


def paper_mat(kind):
    m = bpy.data.materials.new("paper_" + kind)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(ROOT + rf"\textures\{kind}.png", check_existing=True)
    tex.image.reload()
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def pin(kind, x, y, z, turn, w):
    """A sheet just in front of the poster, its lower corner curling off the wall."""
    w *= 1.06
    h = w * 1.4
    c, s = math.cos(turn), math.sin(turn)
    n = 12
    verts, faces, uvs = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            curl = max(0.0, u - v - 0.55) ** 2 * 0.45
            out = 0.035 + curl
            a, b = (u - 0.5) * w, (v - 0.5) * h + curl * 0.5
            verts.append((x + a * c + out * s, y + a * s - out * c, z + b))
            uvs.append((u, v))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            faces.append((k, k + 1, k + n + 2, k + n + 1))
    mesh = bpy.data.meshes.new("pinned_" + kind)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new()
    for loop in mesh.loops:
        layer.data[loop.index].uv = uvs[loop.vertex_index]
    for poly in mesh.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("pinned_" + kind, mesh)
    ob.data.materials.append(paper_mat(kind))
    bpy.context.scene.collection.objects.link(ob)
    return ob


bbb_rooms.character_collections()
source = bpy.data.scenes["BBB"]
count = 0
with bbb_lib.cycles_gpu():
    for cam_id, place in PLACES.items():
        if CAMS and cam_id not in CAMS:
            continue
        cast = bbb_rooms.ROOMS[cam_id]()
        scene = bpy.context.scene
        bbb_lib.cycles_scene(scene, 80)
        for name, ob in cast.items():
            bbb_pose.strike(cam_id, name, ob)
        bbb_mood.apply(cam_id, cast, bbb_pose.POSES)
        papers = {kind: pin(kind, *place) for kind in ("missing", "news")}
        litter = {name: bbb_clear.touching(name, ob)[0] for name, ob in cast.items()}
        for names in bbb_rooms.line_ups(cam_id, cast):
            for name, ob in cast.items():
                ob.hide_render = name not in names
                for piece in litter[name]:
                    piece.hide_render = name in names
            stem = ASSETS + rf"\cams\cam_{cam_id}_" + ("_".join(names) or "empty")
            for mover in [None, *names]:
                if mover:
                    # The same twitch as render_cams.py.
                    skull = source.objects[mover + "_head"]
                    rest = skull.rotation_euler.copy()
                    skull.rotation_euler = (rest.x + 0.12, -rest.y * 0.8, rest.z + 0.3)
                try:
                    for kind in papers:
                        for other, ob in papers.items():
                            ob.hide_render = other != kind
                        bbb_lib.render(stem + (f"__t_{mover}" if mover else "") + f"__p_{kind}.png")
                        count += 1
                finally:
                    if mover:
                        skull.rotation_euler = rest
result = {"images": count}
