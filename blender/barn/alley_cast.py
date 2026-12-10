# Exports the four Tape 1 animatronics for the alley walkthrough:
# assets/alley/cast/<name>.glb (one merged mesh per joint, on the joint nodes
# j_neck, j_arm_l ... so the walkthrough can pose them) and eyes.json (where the
# darkness pinpoints go, from the neck joint, in Godot coordinates). Appends from the .blend files into
# the open Blender and removes it all again; nothing is saved to any .blend.
import bpy, json, os
from mathutils import Matrix, Vector

ROOT = "C:/Users/antho/Desktop/FNAF Fangame/"
OUT = ROOT + "assets/alley/cast/"
BAKE_SIZE = 512
KINDS = ["scenes", "objects", "meshes", "materials", "collections", "images", "node_groups",
         "worlds", "lights", "cameras", "curves", "actions", "textures"]


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def box_source(m):
    """(image, scale) for a plain box projected texture, 'mix' for blended ones, else None."""
    sock = principled(m).inputs["Base Color"]
    if not sock.is_linked:
        return None
    n = sock.links[0].from_node
    if n.type == "TEX_IMAGE" and n.projection == "BOX":
        mapping = n.inputs[0].links[0].from_node
        return n.image, mapping.inputs["Scale"].default_value[0]
    if n.type == "MIX" and any(t.type == "TEX_IMAGE" and t.projection == "BOX" for t in m.node_tree.nodes):
        return "mix"
    return None


def plain(m, image, name):
    out = bpy.data.materials.new(name)
    out.use_nodes = True
    p = principled(out)
    for key in ("Roughness", "Metallic"):
        p.inputs[key].default_value = principled(m).inputs[key].default_value
    t = out.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = image
    out.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    return out


def box_uv(me, scale, slot):
    uv = me.uv_layers["UVMap"].data
    for f in me.polygons:
        if f.material_index != slot:
            continue
        a = max(range(3), key=lambda i: abs(f.normal[i]))
        u, v = [(1, 2), (0, 2), (0, 1)][a]
        for li in f.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co[u] * scale, co[v] * scale)


def bake(o, slot, tag):
    """Bake one object's blended colours into its own texture."""
    me = o.data
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    me.uv_layers.active = me.uv_layers["UVMap"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new(tag, BAKE_SIZE, BAKE_SIZE)
    src = me.materials[slot]
    work = src.copy()
    me.materials[slot] = work
    nt = work.node_tree
    colour = principled(work).inputs["Base Color"].links[0].from_socket
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(colour, emit.inputs["Color"])
    output = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    nt.links.new(emit.outputs[0], output.inputs["Surface"])
    target = nt.nodes.new("ShaderNodeTexImage")
    target.image = img
    nt.nodes.active = target
    bpy.ops.object.bake(type="EMIT", margin=8)
    img.pack()
    me.materials[slot] = plain(src, img, tag)


def godot(v):
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]


def export(name):
    before = {k: set(getattr(bpy.data, k)) for k in KINDS}
    home = bpy.context.window.scene
    try:
        with bpy.data.libraries.load(ROOT + "blender/barn/" + name + ".blend", link=False) as (src, dst):
            dst.scenes = [s for s in src.scenes if s.upper() == name.upper()]
        sc = dst.scenes[0]
        bpy.context.window.scene = sc
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 1
        bpy.context.view_layer.update()
        everything = list(sc.collection.all_objects)
        meshes = [o for o in everything if o.type == "MESH" and "floor" not in o.name.split(".")[0][-6:]
                  and not o.hide_render]
        deps = bpy.context.evaluated_depsgraph_get()
        worlds = {o: o.matrix_world.copy() for o in meshes}
        built = {o: bpy.data.meshes.new_from_object(o.evaluated_get(deps)) for o in meshes}
        short = lambda o: o.name.split(".")[0][len(name) + 1:]
        empties = [o for o in everything if o.type == "EMPTY"]
        pivots = {short(o): o.matrix_world.translation.copy() for o in empties}
        above = {short(o): (short(o.parent) if o.parent else None) for o in empties}
        joint_of = {o: short(o.parent) for o in meshes}
        for o in meshes:
            o.modifiers.clear()
            o.data = built[o]
            o.parent = None
            o.matrix_world = worlds[o]
        for o in everything:
            if o not in meshes:
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()

        # the pinpoints sit just in front of each pupil (Hank has one pupil, so one dot)
        eyes = []
        for o in meshes:
            if "pupil" not in o.name:
                continue
            pts = [o.matrix_world @ v.co for v in o.data.vertices]
            mid = sum(pts, Vector()) / len(pts)
            ball_name = o.name.replace("pupil", "eyeball" if name in ("barnaby", "hank") else "eye")
            ball = next(b for b in meshes if b.name.split(".")[0] == ball_name.split(".")[0])
            bpts = [ball.matrix_world @ v.co for v in ball.data.vertices]
            centre = sum(bpts, Vector()) / len(bpts)
            ahead = (mid - centre).normalized()
            front = max((p - mid).dot(ahead) for p in pts)
            eyes.append({"at": godot(mid + ahead * (front + 0.003)), "ahead": godot(ahead)})

        mixes = 0
        flat = {}
        for o in meshes:
            me = o.data
            if "UVMap" not in me.uv_layers:
                me.uv_layers.new(name="UVMap")
            me.uv_layers.active = me.uv_layers["UVMap"]
            me.uv_layers["UVMap"].active_render = True
            for slot, m in enumerate(me.materials):
                if m is None:
                    continue
                kind = box_source(m)
                if kind == "mix":
                    mixes += 1
                    bake(o, slot, "%s_bake%d" % (name, mixes))
                elif kind:
                    box_uv(me, kind[1], slot)
                    if m not in flat:
                        flat[m] = plain(m, kind[0], m.name.split(".")[0] + "_flat")
                    me.materials[slot] = flat[m]

        for e in eyes:
            e["at"] = [round(a - b, 4) for a, b in zip(e["at"], godot(pivots["neck"]))]

        # one mesh per joint, in the joint's own space, hung on a tree of empties
        nodes = {}
        for j in pivots:
            nodes[j] = bpy.data.objects.new("j_" + j, None)
            sc.collection.objects.link(nodes[j])
        for j, node in nodes.items():
            up = above[j]
            if up:
                node.parent = nodes[up]
            node.location = pivots[j] - (pivots[up] if up else Vector())
        tris = 0
        low, high = 1e9, -1e9
        groups = {j: [o for o in meshes if joint_of[o] == j] for j in pivots}
        parts = len(meshes)
        for j in pivots:
            group = groups[j]
            if not group:
                continue
            bpy.ops.object.select_all(action="DESELECT")
            for o in group:
                o.select_set(True)
            bpy.context.view_layer.objects.active = group[0]
            if len(group) > 1:
                bpy.ops.object.join()
            part = group[0]
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            low = min(low, min(v.co.z for v in part.data.vertices))
            high = max(high, max(v.co.z for v in part.data.vertices))
            tris += sum(len(p.vertices) - 2 for p in part.data.polygons)
            part.data.transform(Matrix.Translation(-pivots[j]))
            part.name = "m_" + j
            part.parent = nodes[j]
            part.matrix_parent_inverse = Matrix()
            part.location = (0, 0, 0)

        os.makedirs(OUT, exist_ok=True)
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=OUT + name + ".glb", export_format="GLB", use_selection=True,
                                  use_active_scene=True, export_animations=False, export_yup=True)
        return {"eyes": eyes, "low": round(low, 4), "high": round(high, 4), "tris": tris,
                "parts": parts, "joints": len(pivots), "baked": mixes}
    finally:
        if bpy.context.object and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.context.window.scene = home
        for k in KINDS:
            new = [x for x in getattr(bpy.data, k) if x not in before[k]]
            if new:
                bpy.data.batch_remove(new)


def run(names=("barnaby", "sally", "ricky", "hank")):
    path = OUT + "eyes.json"
    data = json.load(open(path)) if os.path.exists(path) else {}
    for n in names:
        data[n] = export(n)
    json.dump(data, open(path, "w"), indent=1)
    return data
