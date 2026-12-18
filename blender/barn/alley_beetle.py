"""Barnaby's car park: the player's vintage round-backed beetle, a made-up make ("Bumblebug").

Run inside Blender (MCP). Builds the car in a new scene "Beetle", nose toward +Y, wheels on z = 0, units metres:
about 4.06 long, 1.55 wide, 1.5 high. Writes assets/alley/alley_beetle.glb (Godot-ready, no textures).
No real maker's badge or lettering is modelled; the badge and number plate are Label3Ds added in Godot.
"""
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, "C:/Users/antho/.claude/skills/blender-live-character/scripts")
import importlib

import sculpt_lib as S

importlib.reload(S)

OUT = "C:/Users/antho/Desktop/FNAF Fangame/assets/alley/alley_beetle.glb"
VOXEL = 0.03
TARGET_BODY_TRIS = 14000
WIDEN = 1.1
L = 4.06
WHEEL_Y = (1.32, -1.14)  # front, rear axle
WHEEL_R = 0.32
WHEEL_X = 0.66
BELT = 0.97

# side profile: (y, top z)
# Traced from the user's side-view diagram (blueprint): 88.7 px per metre, ground at row 388, nose at the left.
TOP = [(2.03, 0.5), (1.96, 0.58), (1.83, 0.66), (1.62, 0.76), (1.35, 0.85), (1.0, 0.93), (0.8, 0.99), (0.72, 1.05), (0.58, 1.24),
       (0.5, 1.33), (0.44, 1.44), (0.37, 1.48), (0.24, 1.51), (0.1, 1.53), (-0.1, 1.54), (-0.3, 1.54), (-0.57, 1.52), (-0.85, 1.45),
       (-1.12, 1.31), (-1.4, 1.09), (-1.67, 0.82), (-1.85, 0.72), (-2.03, 0.5)]
BOT = [(2.03, 0.42), (1.9, 0.3), (1.4, 0.26), (-1.4, 0.26), (-1.9, 0.3), (-2.03, 0.42)]
WID = [(2.03, 0.45), (1.9, 0.54), (1.5, 0.67), (1.0, 0.73), (0.0, 0.74), (-1.0, 0.74), (-1.6, 0.7), (-1.95, 0.55),
       (-2.03, 0.45)]


def table(pts, lo=-2.2, hi=2.2, n=881, smooth=0.08):
    pts = sorted(pts)
    ys = np.linspace(lo, hi, n)
    v = np.interp(ys, [p[0] for p in pts], [p[1] for p in pts])
    k = int(smooth / (ys[1] - ys[0]))
    ker = np.hanning(2 * k + 1)
    ker /= ker.sum()
    vp = np.pad(v, k, mode="edge")
    return ys, np.convolve(vp, ker, mode="valid")


TT, WT, BT = table(TOP), table(WID), table(BOT)


def lut(tab, y):
    return np.interp(y, tab[0], tab[1])


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def body_field(p):
    x, y, z = np.abs(p[0]), p[1], p[2]
    top, bot, w = lut(TT, y), lut(BT, y), lut(WT, y)
    t = np.clip((y + L / 2) / L, 0.0, 1.0)
    e = np.sqrt(np.maximum(0.0, 1.0 - np.abs(2 * t - 1) ** 6))
    yc = (top + bot) / 2
    hh = np.maximum((top - bot) / 2 * e, 1e-3)
    w = np.maximum(w * e, 1e-3)
    taper = np.interp(z, [0.85, 0.95, 1.1, 1.3, 1.6], [1.0, 0.93, 0.79, 0.75, 0.72])  # traced from the front view
    xs = x / (w * taper)
    zs = np.abs(z - yc) / hh
    n = 2.4
    q = (xs ** n + zs ** n) ** (1.0 / n)
    d = (q - 1.0) * np.minimum(w, hh) * 0.95
    d = np.maximum(d, np.abs(y) - L / 2)
    # wings: bulges over the wheels that stand proud of the bonnet and rear deck
    for cy, ry, cz, rz in ((1.32, 0.66, 0.62, 0.38), (-1.14, 0.72, 0.6, 0.4)):
        wing = S.ell((x, y, z), (0.58, cy, cz), (0.22, ry, rz))
        d = S.smin(d, wing, 0.1)
    # wheel arches
    for wy in WHEEL_Y:
        arch = np.maximum(np.sqrt((y - wy) ** 2 + (z - WHEEL_R) ** 2) - (WHEEL_R + 0.07), 0.45 - x)
        d = S.smax(d, -arch, 0.03)
    return d


def top_at(y):
    return lut(TT, y)


def glass_faces(c):
    x, y, z = np.abs(c[0]), c[1], c[2]
    top = top_at(y)
    band = (z > BELT + 0.03) & (z < top - 0.1)
    # side windows, with the B pillar between the door glass and the quarter glass
    side = band & (y > -0.85) & (y < 0.8) & (x > 0.4) & ~((y > -0.2) & (y < -0.1))
    # windscreen, with narrow A pillars
    screen = band & (y > 0.62) & (y < 1.0) & (x < 0.5)
    # small oval rear window
    rear = band & (y > -1.3) & (y < -0.88) & (x < 0.4)
    return (side | screen | rear).astype(np.int32)


def grad_n(P):
    e = 0.004
    g = np.stack([(body_field((P[:, 0] + e * (i == 0), P[:, 1] + e * (i == 1), P[:, 2] + e * (i == 2)))
                   - body_field((P[:, 0] - e * (i == 0), P[:, 1] - e * (i == 1), P[:, 2] - e * (i == 2)))) for i in range(3)], axis=1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def project(a, b, axis, lo, hi):
    """Points on the body surface at fixed (a, b) on the other two axes, found by bisection along `axis` from
    an inside value `lo` to an outside value `hi`. Returns (n, 3)."""
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    lo = np.full_like(a, lo)
    hi = np.full_like(a, hi)
    other = [i for i in range(3) if i != axis]
    for _ in range(36):
        m = (lo + hi) / 2
        P = [None, None, None]
        P[axis], P[other[0]], P[other[1]] = m, a, b
        inside = body_field(tuple(P)) < 0
        lo = np.where(inside, m, lo)
        hi = np.where(inside, hi, m)
    out = np.zeros((len(a), 3))
    out[:, axis], out[:, other[0]], out[:, other[1]] = (lo + hi) / 2, a, b
    return out


def lift(P, off):
    return P + grad_n(P) * off


def grid_mesh(name, G, material, flip):
    """G: (nu, nv, 3) points -> smooth mesh object, normals outward."""
    nu, nv = G.shape[:2]
    verts = G.reshape(-1, 3)
    faces = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            faces.append((a, d, c, b) if flip else (a, b, c, d))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces)
    me.update()
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def facing_out(ob, G):
    """True when the grid's faces already point away from the body."""
    me = ob.data
    pc = np.array(me.polygons[len(me.polygons) // 2].center)
    n = np.array(me.polygons[len(me.polygons) // 2].normal)
    gn = grad_n(pc[None, :])[0]
    return float(n @ gn) > 0


def tube3d(name, pts, radius, material):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts):
        sp.points[i].co = (q[0], q[1], q[2], 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    ob2 = bpy.data.objects.new(name, me)
    me.materials.append(material)
    for q in me.polygons:
        q.use_smooth = True
    bpy.context.scene.collection.objects.link(ob2)
    return ob2


def mirror_x(P):
    Q = P.copy()
    Q[..., 0] *= -1
    return Q


def details(glass, chrome, rubber):
    """Window glass panels laid on the body, chrome window trim, door seams and handles."""
    out = []
    zb = BELT + 0.03
    NU, NV = 26, 12

    def side_window(name, yfront, yrear, front_slope, rear_slope, zmax):
        us = np.linspace(0, 1, NU)
        vs = np.linspace(0, 1, NV)
        G = np.zeros((NU, NV, 3))
        for j, v in enumerate(vs):
            z0 = zb + v * (zmax - zb)
            yf = yfront - front_slope * (z0 - zb) / (zmax - zb)
            yr = yrear + rear_slope * (z0 - zb) / (zmax - zb)
            ys = yr + us * (yf - yr)
            cap = top_at(ys) - 0.1
            zs = np.minimum(z0, cap)
            G[:, j, :] = project(ys, zs, 0, 0.2, 1.0)
        return G

    def lift_grid(G, off):
        return lift(G.reshape(-1, 3), off).reshape(G.shape)

    def place(name, G, mirror):
        Gl = lift_grid(G, 0.008)
        flip = False
        ob = grid_mesh(name, Gl, glass, flip)
        if not facing_out(ob, Gl):
            bpy.data.objects.remove(ob)
            flip = True
            ob = grid_mesh(name, Gl, glass, flip)
        out.append(ob)
        edge = np.concatenate([Gl[:, 0], Gl[-1, 1:], Gl[::-1, -1][1:], Gl[0, ::-1][1:]])
        pts = lift(edge, 0.012)
        out.append(tube3d(name + "_trim", pts, 0.016, chrome))
        if mirror:
            out.append(grid_mesh(name + "_m", mirror_x(Gl), glass, not flip))
            out.append(tube3d(name + "_trim_m", mirror_x(pts), 0.016, chrome))

    place("beetle_win_door", side_window("d", 0.58, -0.2, 0.2, 0.0, 1.3), True)
    place("beetle_win_quarter", side_window("q", -0.34, -1.02, 0.0, 0.14, 1.27), True)
    # windscreen (projected along Y) and the rear window
    us, vs = np.linspace(-1, 1, NU), np.linspace(0, 1, NV)
    G = np.zeros((NU, NV, 3))
    for j, v in enumerate(vs):
        z = 1.0 + v * 0.34
        G[:, j, :] = project(us * (0.5 - 0.12 * v), np.full(NU, z), 1, 0.0, 1.3)[:, [1, 0, 2]] if False else \
            project(us * (0.5 - 0.12 * v), np.full(NU, z), 1, 0.0, 1.3)
    place("beetle_win_screen", G, False)
    G = np.zeros((NU, NV, 3))
    for j, v in enumerate(vs):
        z = 1.04 + v * 0.22
        G[:, j, :] = project(us * (0.4 - 0.07 * v), np.full(NU, z), 1, 0.0, -1.7)
    place("beetle_win_rear", G, False)
    # door seams and handles
    for sx in (1, -1):
        for yy in (0.69, -0.3):
            zs = np.linspace(0.34, 0.99, 14)
            P = lift(project(np.full(14, yy), zs, 0, 0.2, 1.0), 0.004)
            P[:, 0] *= sx
            out.append(tube3d("beetle_seam", P, 0.006, rubber))
        ys = np.linspace(-0.3, 0.69, 22)
        P = lift(project(ys, np.full(22, 0.34), 0, 0.2, 1.0), 0.004)
        P[:, 0] *= sx
        out.append(tube3d("beetle_seam", P, 0.006, rubber))
        ys = np.linspace(-0.24, -0.1, 5)
        P = lift(project(ys, np.full(5, 0.86), 0, 0.2, 1.0), 0.018)
        P[:, 0] *= sx
        out.append(tube3d("beetle_handle", P, 0.016, chrome))
    return out


def sphere_lp(name, c, r, material, scale=(1, 1, 1), sub=3):
    """A light sphere (game resolution), smooth shaded."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    ob = S.link_bm(name, bm, material)
    ob.location = c
    return ob


def new_scene():
    old = bpy.data.scenes.get("Beetle")
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(old)
    sc = bpy.data.scenes.new("Beetle")
    bpy.context.window.scene = sc
    return sc


def mk(name, rgb, rough, metal=0.0, emit=0.0):
    m = S.mat(name, rgb, rough, metal)
    if emit:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
        b.inputs["Emission Strength"].default_value = emit
    return m


def tube(name, pts, radius, mat, z):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (px, py) in enumerate(pts):
        sp.points[i].co = (px, py, z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    ob2 = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    bpy.context.scene.collection.objects.link(ob2)
    return ob2


def build():
    sc = new_scene()
    paint = mk("beetle_paint", "b80a08", 0.2, 0.3)
    glass = mk("beetle_glass", "0b1217", 0.05, 0.6)
    chrome = mk("beetle_chrome", "d8dadd", 0.12, 1.0)
    rubber = mk("beetle_rubber", "0b0b0c", 0.85)
    lamp = mk("beetle_lamp", "fff2c8", 0.3, 0.0, 3.0)
    tail = mk("beetle_tail", "d01010", 0.3, 0.0, 1.5)
    rim = mk("beetle_rim", "b0b3b8", 0.3, 0.6)
    plate_bg = mk("beetle_plate", "f2eed8", 0.5)
    parts = []

    body = S.mesh_from_field("beetle_body", body_field, (-0.95, -2.2, 0.1), (0.95, 2.2, 1.7), VOXEL, [paint])
    t0 = sum(len(q.vertices) - 2 for q in body.data.polygons)
    dec = body.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, TARGET_BODY_TRIS / t0)
    parts.append(body)
    parts += details(glass, chrome, rubber)

    for sx in (-1, 1):
        # running boards
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.2, 1.55, 0.05), verts=bm.verts)
        rb = S.link_bm("beetle_board", bm, rubber, bevel=0.02, segments=2)
        rb.location = (sx * 0.8, 0.0, 0.25)
        parts.append(rb)
        # headlamps stand on the front wings
        hl = sphere_lp("beetle_headlamp", (sx * 0.6, 1.8, 0.83), 0.115, lamp, scale=(1.0, 0.8, 1.0))
        hr = sphere_lp("beetle_headrim", (sx * 0.6, 1.74, 0.83), 0.14, chrome, scale=(1.0, 0.6, 1.0))
        parts += [hr, hl]
        # tail lamps on the rear wings
        tl = sphere_lp("beetle_taillamp", (sx * 0.62, -1.86, 0.68), 0.08, tail, scale=(1.0, 0.55, 1.35))
        parts.append(tl)
        # bumper overriders
        for yy, sgn in ((2.0, 1), (-2.0, -1)):
            ov = sphere_lp("beetle_overrider", (sx * 0.5, yy + sgn * 0.02, 0.42), 0.05, chrome, scale=(1, 1.6, 1))
            parts.append(ov)
        # wheels
        for wy in WHEEL_Y:
            tyre = S.cylinder("beetle_tyre", (sx * WHEEL_X, wy, WHEEL_R), WHEEL_R, 0.2, rubber, rot=(0, 90, 0))
            hub = S.cylinder("beetle_rim", (sx * (WHEEL_X + 0.02), wy, WHEEL_R), 0.205, 0.21, rim, rot=(0, 90, 0))
            cap = sphere_lp("beetle_cap", (sx * (WHEEL_X + 0.1), wy, WHEEL_R), 0.19, chrome, scale=(0.3, 1.0, 1.0))
            parts += [tyre, hub, cap]
    # bumpers: a slim chrome U across the nose and the tail
    parts.append(tube("beetle_bumper_f", [(-0.84, 1.66), (-0.8, 1.9), (-0.55, 2.02), (0.55, 2.02), (0.8, 1.9), (0.84, 1.66)], 0.04, chrome, 0.42))
    parts.append(tube("beetle_bumper_r", [(-0.84, -1.66), (-0.8, -1.9), (-0.55, -2.02), (0.55, -2.02), (0.8, -1.9), (0.84, -1.66)], 0.04, chrome, 0.42))
    # exhaust tip and plate
    parts.append(S.cylinder("beetle_exhaust", (0.3, -2.0, 0.3), 0.035, 0.1, chrome, rot=(90, 0, 0)))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.4, 0.015, 0.16), verts=bm.verts)
    pl = S.link_bm("beetle_plate", bm, plate_bg, bevel=0.005)
    pl.location = (0.0, -2.06, 0.58)
    parts.append(pl)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.4, 0.015, 0.16), verts=bm.verts)
    pf = S.link_bm("beetle_plate_front", bm, plate_bg, bevel=0.005)
    pf.location = (0.0, 2.05, 0.5)
    parts.append(pf)

    root = bpy.data.objects.new("Beetle", None)
    root.scale = (WIDEN, 1.0, 1.0)  # the diagram's car is about 1.07 times as wide as tall
    sc.collection.objects.link(root)
    for p in parts:
        p.parent = root
    return sc, parts, root


def finish(parts):
    """Apply modifiers and make every part smooth; return triangle count."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in parts:
        if ob.type != "MESH":
            continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        old = ob.data
        ob.modifiers.clear()
        ob.data = me
        bpy.data.meshes.remove(old)
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    return tris


def stage(sc):
    w = bpy.data.worlds.new("BeetleWorld")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.1, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.world = w
    for name, loc, energy in (("key", (4, 5, 5), 900), ("fill", (-5, -2, 3), 350), ("rim", (0, -6, 4), 500)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 4
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        d = Vector((0, 0, 0.8)) - Vector(loc)
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    gd = bpy.data.meshes.new("ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=8)
    bm.to_mesh(gd)
    bm.free()
    g = bpy.data.objects.new("ground", gd)
    gm = S.mat("ground_m", "303338", 0.9)
    gd.materials.append(gm)
    sc.collection.objects.link(g)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540


sc, parts, root = build()
tris = finish(parts)
stage(sc)
result = {"tris": tris, "parts": len(parts)}
