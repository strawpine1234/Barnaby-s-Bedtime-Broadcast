"""Detailed plush toys of the four Tape 1 characters (Barnaby, Sally, Ricky, Hank): big head, stubby body, felt/fur,
stitched seams, glossy eyes. Original designs from our own cast. Each plush is ONE mesh, ~0.3 m tall, facing +X, feet on z=0.
Run in Blender (open file). build_all() makes them in scene PLUSH and renders a lineup to blender/preview/plush_lineup.png."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler

OUT = "C:/Users/antho/Desktop/FNAF Fangame/blender/preview/"
_mats = {}

def fabric(name, rgb, rough=0.92, fuzz=0.15, bump=0.35, scale=260.0, gloss=False):
    key = name
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new("pl_" + name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(((c / 255) ** 2.2) for c in rgb) + (1,)
    b.inputs["Roughness"].default_value = 0.12 if gloss else rough
    if not gloss:
        for k in ("Sheen Weight",):
            if k in b.inputs: b.inputs[k].default_value = fuzz * 0.3
        if "Sheen Roughness" in b.inputs: b.inputs["Sheen Roughness"].default_value = 0.5
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _mats[key] = m
    return m

def gingham(name, a, b, tiles=14.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new("pl_" + name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tiles, tiles, tiles)
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Color1"].default_value = tuple(((c / 255) ** 2.2) for c in a) + (1,)
    ck.inputs["Color2"].default_value = tuple(((c / 255) ** 2.2) for c in b) + (1,)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.9
    _mats[name] = m
    return m

class U:
    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.mats = []
    def slot(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def paint(self, verts, m, smooth=True):
        i = self.slot(m)
        for f in {f for v in verts for f in v.link_faces}: f.material_index = i; f.smooth = smooth
    def ball(self, c, rx, ry, rz, m, fine=3, rot=(0, 0, 0), squash=None):
        made = bmesh.ops.create_icosphere(self.bm, subdivisions=fine, radius=1.0)["verts"]
        R = Euler([math.radians(a) for a in rot], "XYZ").to_matrix()
        for v in made:
            p = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
            v.co = R @ p + Vector(c)
        self.paint(made, m)
        return made
    def rod(self, a, b, r, m, seg=6):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        side = d.orthogonal().normalized(); other = d.cross(side)
        rings = [[self.bm.verts.new(p + side * (r * math.cos(math.tau * k / seg)) + other * (r * math.sin(math.tau * k / seg)))
                  for k in range(seg)] for p in (a, b)]
        i = self.slot(m); made = []
        for k in range(seg):
            made.append(self.bm.faces.new((rings[0][k], rings[0][(k + 1) % seg], rings[1][(k + 1) % seg], rings[1][k])))
        made += [self.bm.faces.new(list(reversed(rings[0]))), self.bm.faces.new(rings[1])]
        for f in made: f.material_index = i; f.smooth = len(f.verts) == 4
    def run(self, pts, r, m, seg=6):
        for a, b in zip(pts, pts[1:]): self.rod(a, b, r, m, seg)
    def cone(self, base, tip, r, m, seg=10):
        """Soft cone / spike from base circle radius r to tip."""
        base, tip = Vector(base), Vector(tip); d = (tip - base).normalized()
        side = d.orthogonal().normalized(); other = d.cross(side)
        ring = [self.bm.verts.new(base + side * r * math.cos(math.tau * k / seg) + other * r * math.sin(math.tau * k / seg)) for k in range(seg)]
        t = self.bm.verts.new(tip); i = self.slot(m)
        for k in range(seg):
            f = self.bm.faces.new((ring[k], ring[(k + 1) % seg], t)); f.material_index = i; f.smooth = True
        f = self.bm.faces.new(list(reversed(ring))); f.material_index = i
    def stitches(self, c, rx, ry, rz, plane, n, m, a0=0.0, a1=math.tau, off=1.012, size=0.0075, r=0.0011):
        """Little dashes laid round an ellipsoid along one of its great circles (plane: 'xz','yz','xy')."""
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            da = (a1 - a0) / n * 0.38
            def pt(t):
                u, v = math.cos(t), math.sin(t)
                if plane == "xz": q = (u * rx, 0, v * rz)
                elif plane == "yz": q = (0, u * ry, v * rz)
                else: q = (u * rx, v * ry, 0)
                return Vector(c) + Vector(q) * off
            self.rod(pt(a - da), pt(a + da), r, m, 4)
    def finish(self, sc, loc=(0, 0, 0)):
        self.bm.normal_update()
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        o = bpy.data.objects.new(self.name, me); sc.collection.objects.link(o); o.location = loc
        return o

INK = lambda: fabric("ink", (14, 10, 10), gloss=True)
WHITE = lambda: fabric("eyewhite", (244, 240, 230), gloss=True)
THREAD = lambda: fabric("thread", (36, 26, 24), rough=0.95, fuzz=0, bump=0)

def eyes(u, y=0.04, z=0.205, x=0.092, r=0.021, iris=None, lid=None):
    ink = INK(); wh = WHITE()
    for k in (-1, 1):
        if iris:
            u.ball((x - 0.004, y * k, z), r * 0.8, r * 1.0, r * 1.05, wh, 2)
            u.ball((x + 0.006, y * k, z - 0.001), r * 0.55, r * 0.68, r * 0.74, iris, 2)
            u.ball((x + 0.013, y * k, z - 0.001), r * 0.34, r * 0.42, r * 0.46, ink, 2)
        else:
            u.ball((x, y * k, z), r * 0.7, r * 0.88, r * 1.0, ink, 2)
        u.ball((x + 0.012, y * k - 0.005, z + 0.008), r * 0.28, r * 0.28, r * 0.28, wh, 1)     # catch-light
        if lid:
            u.ball((x - 0.001, y * k, z + r * 0.62), r * 0.82, r * 1.12, r * 0.52, lid, 2)

def base(u, skin, body, leg, arm=None, hand=None, foot=None, head_scale=1.0):
    """The shared plush frame: fat egg head, small pear body, tube arms, stubby legs."""
    arm = arm or skin; hand = hand or skin; foot = foot or leg
    u.ball((0, 0, 0.088), 0.062, 0.07, 0.078, body)                                     # body
    u.ball((0.003, 0, 0.19), 0.098 * head_scale, 0.108 * head_scale, 0.088 * head_scale, skin, 4)   # head
    for k in (-1, 1):
        u.ball((0.012, 0.082 * k, 0.108), 0.03, 0.027, 0.05, arm, 3, rot=(14 * k, 0, 0))    # arm
        u.ball((0.03, 0.09 * k, 0.062), 0.027, 0.025, 0.026, hand, 2)                        # mitten
        u.ball((0.03, 0.04 * k, 0.03), 0.034, 0.03, 0.03, leg, 3)                            # leg
        u.ball((0.066, 0.04 * k, 0.016), 0.04, 0.031, 0.018, foot, 3)                        # foot

# ---------------------------------------------------------------- Barnaby: badger sheriff
def barnaby(sc, loc):
    u = U("plush_barnaby")
    grey = fabric("bar_grey", (150, 150, 156), fuzz=0.9, bump=0.6, scale=420)
    white = fabric("bar_white", (238, 234, 224), fuzz=0.9, bump=0.5, scale=420)
    black = fabric("bar_black", (30, 28, 30), fuzz=0.8, bump=0.5, scale=420)
    red = fabric("bar_red", (176, 40, 44), rough=0.8, fuzz=0.3, bump=0.25, scale=150)
    jean = fabric("bar_jean", (66, 96, 150), rough=0.8, fuzz=0.2, bump=0.45, scale=180)
    boot = fabric("bar_boot", (122, 72, 40), rough=0.6, fuzz=0.1, bump=0.15, scale=90)
    felt = fabric("bar_felt", (196, 158, 104), rough=0.9, fuzz=0.6, bump=0.3, scale=200)
    band = fabric("bar_band", (96, 52, 30), rough=0.7, fuzz=0.1, bump=0.1)
    gold = fabric("bar_gold", (232, 184, 62), gloss=True)
    th = THREAD()
    base(u, grey, red, jean, arm=red, hand=white, foot=boot)
    # shirt: white placket, pockets, belt
    u.ball((0.04, 0, 0.09), 0.026, 0.012, 0.06, white, 2)
    for z in (0.065, 0.09, 0.115): u.ball((0.063, 0, z), 0.004, 0.004, 0.004, black, 1)
    u.cone((0.058, 0.0, 0.0425), (0.058, 0.0, 0.0425), 0.0001, black, 3) if False else None
    u.ball((0.0, 0, 0.048), 0.064, 0.072, 0.012, band, 3)                                 # belt
    u.ball((0.063, 0, 0.048), 0.007, 0.016, 0.012, gold, 2)                              # buckle
    u.ball((0.056, 0.046, 0.108), 0.012, 0.022, 0.026, gold, 2)                           # star badge base
    for k in range(5):                                                                    # star points
        a = math.tau * k / 5 + math.pi / 2
        u.cone((0.067, 0.046 + 0.006 * math.cos(a), 0.108 + 0.006 * math.sin(a)), (0.067, 0.046 + 0.021 * math.cos(a), 0.108 + 0.021 * math.sin(a)), 0.006, gold, 5)
    # badger head: white face with a dark stripe each side of the eye, black cheeks, round ears
    u.ball((0.06, 0, 0.18), 0.052, 0.078, 0.07, white, 4)                                  # white face front
    for k in (-1, 1):
        u.ball((0.052, 0.062 * k, 0.2), 0.044, 0.028, 0.05, black, 3, rot=(0, 0, 18 * k))   # eye stripe
        u.ball((0.02, 0.085 * k, 0.262), 0.025, 0.036, 0.034, black, 3)                    # ear
        u.ball((0.03, 0.084 * k, 0.26), 0.012, 0.024, 0.024, white, 2)                     # ear inner/white tip
    u.ball((0.101, 0, 0.176), 0.03, 0.04, 0.03, white, 3)                                   # snout
    u.ball((0.126, 0, 0.186), 0.011, 0.018, 0.011, INK(), 2)                                # nose
    u.run([(0.118, -0.024, 0.165), (0.123, 0, 0.162), (0.118, 0.024, 0.165)], 0.0014, th)   # smile
    eyes(u, y=0.037, z=0.205, x=0.088, r=0.02, iris=fabric("bar_iris", (120, 78, 36), gloss=True), lid=grey)
    for k in (-1, 1):                                                                       # fluffy cheek tufts
        u.ball((0.045, 0.108 * k, 0.15), 0.024, 0.016, 0.02, white, 3, rot=(0, 0, -20 * k))
    # hat
    u.ball((0.0, 0, 0.257), 0.135, 0.145, 0.012, felt, 3)                                   # brim
    u.ball((0.0, 0, 0.27), 0.07, 0.074, 0.032, felt, 3)                                     # crown
    u.ball((0.0, 0, 0.292), 0.056, 0.058, 0.022, felt, 3)
    u.ball((0.0, 0, 0.268), 0.073, 0.077, 0.01, band, 2)                                    # band
    u.ball((0.07, 0, 0.268), 0.006, 0.014, 0.01, gold, 2)                                   # hat buckle
    u.stitches((0, 0, 0.257), 0.128, 0.138, 0.01, "xy", 28, th, off=1.0, r=0.0012)
    # stitched seams
    u.stitches((0.003, 0, 0.19), 0.098, 0.108, 0.088, "yz", 20, th, a0=math.radians(-60), a1=math.radians(10))
    u.stitches((0, 0, 0.088), 0.062, 0.07, 0.078, "xy", 16, th, off=1.0)
    for k in (-1, 1):
        u.stitches((0.012, 0.082 * k, 0.108), 0.03, 0.027, 0.05, "xy", 8, th)
        u.stitches((0.03, 0.04 * k, 0.03), 0.034, 0.03, 0.03, "yz", 8, th, off=1.0)
    return u.finish(sc, loc)

# ---------------------------------------------------------------- Sally: pig waitress
def sally(sc, loc):
    u = U("plush_sally")
    pink = fabric("sal_pink", (240, 168, 178), fuzz=0.9, bump=0.5, scale=420)
    pale = fabric("sal_pale", (250, 200, 206), fuzz=0.9, bump=0.5, scale=420)
    deep = fabric("sal_deep", (214, 108, 126), fuzz=0.6, bump=0.3, scale=300)
    dress = gingham("sal_gingham", (196, 52, 70), (246, 236, 228), 22.0)
    bowc = fabric("sal_bow", (200, 44, 66), rough=0.5, fuzz=0.1, bump=0.1)
    white = fabric("sal_apron", (248, 244, 238), rough=0.85, fuzz=0.3, bump=0.2)
    shoe = fabric("sal_shoe", (178, 40, 52), rough=0.35, fuzz=0.0, bump=0.0)
    th = THREAD()
    base(u, pink, dress, pink, arm=pink, hand=pink, foot=shoe)
    # skirt: wide gingham bell over the legs
    u.ball((0, 0, 0.065), 0.075, 0.088, 0.062, dress, 3)
    u.ball((0.0, 0, 0.034), 0.08, 0.094, 0.014, white, 3)                                   # hem ruffle
    u.stitches((0, 0, 0.034), 0.082, 0.096, 0.012, "xy", 26, th, off=1.0)
    u.ball((0.052, 0, 0.1), 0.02, 0.042, 0.05, white, 3)                                     # apron bib
    u.ball((0.07, 0, 0.115), 0.006, 0.014, 0.012, deep, 2)                                    # little heart patch
    u.ball((0.0, 0, 0.128), 0.05, 0.062, 0.012, deep, 3)                                      # collar
    # head: pig
    u.ball((0.098, 0, 0.18), 0.026, 0.044, 0.034, pale, 4)                                    # snout
    u.ball((0.118, 0, 0.18), 0.011, 0.04, 0.032, pale, 3)
    for k in (-1, 1):
        u.ball((0.126, 0.012 * k, 0.18), 0.004, 0.006, 0.01, INK(), 1)                        # nostrils
        u.ball((0.08, 0.075 * k, 0.168), 0.02, 0.02, 0.018, deep, 3)                          # blushing cheeks
        u.ball((0.0, 0.1 * k, 0.262), 0.024, 0.048, 0.048, pink, 3, rot=(-26 * k, 0, 0))    # big floppy ears
        u.ball((0.012, 0.106 * k, 0.262), 0.01, 0.036, 0.036, deep, 3, rot=(-26 * k, 0, 0))
        for j in range(3): u.rod((0.087, 0.048 * k + 0.008 * k * j, 0.222), (0.091, 0.048 * k + 0.008 * k * j + 0.002 * k, 0.232), 0.0009, th, 4)  # lashes
    eyes(u, y=0.04, z=0.208, x=0.09, r=0.021, iris=fabric("sal_iris", (84, 150, 204), gloss=True), lid=pink)
    u.ball((0.04, 0.0, 0.272), 0.016, 0.022, 0.014, bowc, 3)                                   # bow centre
    for k in (-1, 1):
        u.ball((0.04, 0.032 * k, 0.274), 0.012, 0.036, 0.022, bowc, 3, rot=(20 * k, 0, 0))
    u.run([(0.112, -0.022, 0.15), (0.118, 0, 0.147), (0.112, 0.022, 0.15)], 0.0014, th)
    u.stitches((0.003, 0, 0.19), 0.098, 0.108, 0.088, "yz", 20, th, a0=math.radians(-60), a1=math.radians(10))
    for k in (-1, 1): u.stitches((0.012, 0.082 * k, 0.108), 0.03, 0.027, 0.05, "xy", 8, th)
    return u.finish(sc, loc)

# ---------------------------------------------------------------- Ricky: rooster (matches ricky.blend)
def ricky(sc, loc):
    u = U("plush_ricky")
    red = fabric("ric_red", (206, 48, 40), rough=0.7, fuzz=0.3, bump=0.3, scale=300)
    dkred = fabric("ric_dkred", (160, 30, 30), rough=0.7, fuzz=0.3, bump=0.3, scale=300)
    black = fabric("ric_black", (34, 34, 38), fuzz=0.7, bump=0.6, scale=380)
    green = fabric("ric_green", (28, 118, 96), fuzz=0.7, bump=0.6, scale=380)
    orange = fabric("ric_orange", (226, 140, 40), fuzz=0.8, bump=0.6, scale=380)
    amber = fabric("ric_amber", (240, 176, 70), fuzz=0.8, bump=0.6, scale=380)
    copper = fabric("ric_copper", (160, 84, 40), fuzz=0.7, bump=0.5, scale=300)
    gold = fabric("ric_gold", (232, 176, 80), fuzz=0.6, bump=0.4, scale=300)
    beak = fabric("ric_beak", (232, 196, 120), rough=0.6, fuzz=0.1, bump=0.1)
    leg = fabric("ric_leg", (236, 190, 70), rough=0.7, fuzz=0.2, bump=0.3, scale=300)
    lobe = fabric("ric_lobe", (226, 228, 232), rough=0.6, fuzz=0.2, bump=0.1)
    th = THREAD()
    base(u, red, black, leg, arm=copper, hand=gold, foot=leg)
    # chest: overlapping dark/green feather scallops, rows drooping down the front
    for r in range(5):
        n = 6 + r % 2
        for j in range(n):
            ang = math.radians(-62 + 124 * (j + 0.5 * (r % 2)) / max(n - 1, 1)) if n > 1 else 0
            ang = max(-1.1, min(1.1, ang))
            c = green if (r + j) % 3 else black
            u.ball((0.056 * math.cos(ang) + 0.004, 0.066 * math.sin(ang), 0.123 - 0.021 * r), 0.006, 0.014, 0.018, c, 2,
                   rot=(0, -10, math.degrees(ang)))
    # orange hackle collar: leaves hanging from the neck all the way round
    for j in range(18):
        ang = math.tau * j / 18
        c = orange if j % 2 else amber
        u.ball((0.07 * math.cos(ang), 0.078 * math.sin(ang), 0.132), 0.006, 0.013, 0.034, c, 2, rot=(0, -14, math.degrees(ang)))
        u.ball((0.074 * math.cos(ang + 0.17), 0.082 * math.sin(ang + 0.17), 0.112), 0.006, 0.012, 0.028, amber if j % 2 else orange, 2, rot=(0, -14, math.degrees(ang + 0.17)))
    # copper wing stripes
    for k in (-1, 1):
        for j in range(3): u.ball((0.025, 0.088 * k + 0.004 * k, 0.138 - 0.02 * j), 0.027, 0.026, 0.006, gold, 2, rot=(14 * k, 0, 0))
    # head: red face, tall comb, beak, wattles, white lobes, angry brow
    for j, (dx, dz, sz) in enumerate(((0.032, 0.0, 0.020), (0.012, 0.012, 0.028), (-0.012, 0.014, 0.03), (-0.034, 0.004, 0.022))):
        u.ball((dx, 0, 0.272 + dz), 0.014, 0.012, sz, red, 3)
    u.ball((0.1, 0, 0.175), 0.05, 0.02, 0.015, beak, 3, rot=(0, 12, 0))                  # upper beak
    u.ball((0.092, 0, 0.158), 0.036, 0.016, 0.008, beak, 3, rot=(0, -6, 0))                     # lower beak
    for k in (-1, 1):
        u.ball((0.074, 0.018 * k, 0.128), 0.01, 0.01, 0.034, dkred, 3, rot=(0, 0, 0))         # wattles
        u.ball((0.0, 0.103 * k, 0.185), 0.006, 0.02, 0.026, lobe, 3)                           # ear lobes
        u.ball((0.07, 0.062 * k, 0.168), 0.016, 0.016, 0.013, dkred, 3)                       # cheeks
    eyes(u, y=0.04, z=0.206, x=0.088, r=0.021, iris=fabric("ric_iris", (230, 150, 30), gloss=True), lid=dkred)
    # tail fan behind, green / black / copper, standing up
    for i, a in enumerate((-34, -17, 0, 17, 34)):
        c = (green, black, copper, black, green)[i]
        u.ball((-0.07, 0.022 * math.sin(math.radians(a)) * 3, 0.115 + 0.012 * (2 - abs(i - 2))), 0.012, 0.014, 0.06, c, 3,
               rot=(a * 0.6, -28, 0))
    u.stitches((0.003, 0, 0.19), 0.098, 0.108, 0.088, "yz", 20, th, a0=math.radians(-60), a1=math.radians(10))
    for k in (-1, 1): u.stitches((0.03, 0.04 * k, 0.03), 0.034, 0.03, 0.03, "yz", 8, th, off=1.0)
    return u.finish(sc, loc)

# ---------------------------------------------------------------- Hank: floppy-eared dog
def hank(sc, loc):
    u = U("plush_hank")
    brown = fabric("han_brown", (150, 96, 56), fuzz=0.9, bump=0.6, scale=420)
    tan = fabric("han_tan", (226, 190, 140), fuzz=0.9, bump=0.5, scale=420)
    dark = fabric("han_dark", (104, 62, 36), fuzz=0.9, bump=0.6, scale=420)
    teal = fabric("han_teal", (50, 150, 134), rough=0.8, fuzz=0.3, bump=0.4, scale=200)
    red = fabric("han_red", (196, 48, 50), rough=0.6, fuzz=0.2, bump=0.2)
    white = fabric("han_white", (246, 242, 234), fuzz=0.6, bump=0.3)
    th = THREAD()
    base(u, brown, tan, brown, arm=brown, hand=tan, foot=tan)
    u.ball((0.03, 0, 0.1), 0.045, 0.062, 0.058, teal, 3)                                       # vest
    u.ball((0.058, 0, 0.088), 0.01, 0.009, 0.036, white, 2)                                        # placket
    for z in (0.07, 0.088, 0.106): u.ball((0.067, 0, z), 0.004, 0.004, 0.004, INK(), 1)
    u.ball((0.02, 0, 0.14), 0.04, 0.058, 0.015, red, 3)                                         # neckerchief
    u.cone((0.055, 0, 0.14), (0.07, 0, 0.098), 0.026, red, 6)
    for k in (-1, 1):                                                                           # spots on arms & legs
        u.ball((0.02, 0.092 * k, 0.12), 0.006, 0.006, 0.006, white, 1)
        u.ball((0.07, 0.044 * k, 0.04), 0.009, 0.009, 0.009, white, 1)
    # head: tan muzzle, black nose, big dark floppy ears, brown eye patch
    u.ball((0.088, 0, 0.17), 0.04, 0.05, 0.038, tan, 4)                                         # muzzle
    u.ball((0.124, 0, 0.18), 0.013, 0.02, 0.012, INK(), 3)                                       # nose
    u.run([(0.122, 0, 0.17), (0.124, 0, 0.158)], 0.0013, th, 4)
    u.run([(0.118, -0.026, 0.152), (0.124, -0.01, 0.152), (0.124, 0.01, 0.152), (0.118, 0.026, 0.152)], 0.0013, th, 4)  # mouth
    for k in (-1, 1):
        u.ball((0.0, 0.122 * k, 0.15), 0.028, 0.018, 0.098, dark, 4, rot=(4 * k, 0, 0))        # long hanging ears
        u.ball((0.0, 0.112 * k, 0.222), 0.024, 0.022, 0.04, dark, 3)                           # joined smoothly at the top
        u.ball((0.07, 0.07 * k, 0.148), 0.018, 0.018, 0.015, fabric("han_blush", (232, 150, 130), fuzz=0.6), 3)
    eyes(u, y=0.04, z=0.205, x=0.088, r=0.021, iris=fabric("han_iris", (84, 56, 30), gloss=True), lid=brown)
    # tail stub
    u.ball((-0.07, 0, 0.07), 0.02, 0.016, 0.03, brown, 3, rot=(0, -30, 0))
    u.stitches((0.003, 0, 0.19), 0.098, 0.108, 0.088, "yz", 20, th, a0=math.radians(-60), a1=math.radians(10))
    u.stitches((0, 0, 0.088), 0.062, 0.07, 0.078, "xy", 16, th, off=1.0)
    for k in (-1, 1): u.stitches((0.012, 0.082 * k, 0.108), 0.03, 0.027, 0.05, "xy", 8, th)
    return u.finish(sc, loc)

# ---------------------------------------------------------------- the fifth plush: a mothman (from moth.py's concept)
def lamp(name, rgb, power=3.0):
    if name in _mats: return _mats[name]
    m = fabric(name, rgb, gloss=True)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = tuple(((c / 255) ** 2.2) for c in rgb) + (1,)
    b.inputs["Emission Strength"].default_value = power
    return m

def mothman(sc, loc):
    u = U("plush_mothman")
    fur = fabric("mo_fur", (20, 19, 22), fuzz=1.0, bump=0.9, scale=520)
    fur2 = fabric("mo_fur2", (34, 32, 36), fuzz=1.0, bump=0.9, scale=520)
    wing = fabric("mo_wing", (26, 25, 29), rough=0.95, fuzz=0.8, bump=0.5, scale=240)
    spot = fabric("mo_spot", (92, 22, 24), rough=0.9, fuzz=0.3, bump=0.2)
    eye = lamp("mo_eye", (190, 10, 10), 0.35)
    th = fabric("mo_thread", (110, 28, 28), rough=0.95, fuzz=0, bump=0)
    base(u, fur, fur, fur2, arm=fur, hand=fur2, foot=fur2, head_scale=0.86)
    u.ball((0.03, 0, 0.09), 0.04, 0.05, 0.06, fur2, 3)                                       # fluffy chest
    for k in (-1, 1):
        u.ball((0.02, 0.07 * k, 0.15), 0.036, 0.034, 0.03, fur2, 3)                         # ruff / shoulders
        u.ball((0.07, 0.056 * k, 0.2), 0.03, 0.036, 0.04, eye, 3)                            # big lamp eyes
        u.ball((0.083, 0.062 * k, 0.208), 0.008, 0.008, 0.008, fabric("mo_hl", (255, 230, 220), gloss=True), 1)
        for j in range(2):                                                                   # the small extra eyes
            u.ball((0.1, 0.02 * k + 0.018 * k * j, 0.235 + 0.008 * j), 0.007, 0.007, 0.007, eye, 2)
    u.ball((0.098, 0, 0.245), 0.007, 0.007, 0.007, eye, 2)
    u.ball((0.0, 0, 0.17), 0.075, 0.085, 0.035, fur2, 3)                                      # neck ruff, fuzzy
    # antennae: soft curved rods with round tips
    for k in (-1, 1):
        pts = [(0.03, 0.03 * k, 0.262), (0.03, 0.05 * k, 0.31), (0.05, 0.085 * k, 0.345), (0.07, 0.12 * k, 0.35)]
        u.run(pts, 0.0045, fur, 6)
        u.ball(pts[-1], 0.011, 0.011, 0.011, eye, 2)
        for q in (1, 2): u.ball((pts[q][0], pts[q][1], pts[q][2]), 0.008, 0.008, 0.008, fur2, 2)
    # wings folded down: long soft panels hanging behind the shoulders like a cape, dull eyespots low on them
    for k in (-1, 1):
        for i, (xx, yy, zz, ry, rz, tilt) in enumerate(((-0.058, 0.07, 0.16, 0.05, 0.15, 5), (-0.066, 0.1, 0.15, 0.05, 0.14, 9), (-0.072, 0.04, 0.14, 0.045, 0.13, 3), (-0.078, 0.125, 0.13, 0.04, 0.115, 12))):
            u.ball((xx, yy * k, zz), 0.01, ry, rz, wing if i % 2 == 0 else fur, 3, rot=(tilt * k, -4, 0))
        u.ball((-0.07, 0.1 * k, 0.12), 0.004, 0.018, 0.024, spot, 3, rot=(9 * k, -4, 0))
    u.stitches((0.003, 0, 0.19), 0.084, 0.093, 0.076, "yz", 20, th, a0=math.radians(-60), a1=math.radians(10))
    return u.finish(sc, loc)

BUILDERS = (("Barnaby", barnaby), ("Sally", sally), ("Ricky", ricky), ("Hank", hank))

def stage():
    old = bpy.data.scenes.get("PLUSH")
    if old:
        for o in list(old.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = old or bpy.data.scenes.new("PLUSH")
    bpy.context.window.scene = sc
    _mats.clear()
    for m in [m for m in bpy.data.materials if m.name.startswith("pl_")]: bpy.data.materials.remove(m)
    return sc

def lineup(sc, names=None, shots=(("front", 0, 8), ("angle", -32, 14)), tag="lineup", res=(1800, 780)):
    made = []
    pick = [b for b in BUILDERS + (('Mothman', mothman),) if (names is None and b[0] != 'Mothman') or (names and b[0] in names)]
    for i, (nm, fn) in enumerate(pick):
        made.append(fn(sc, (0, -(i - (len(pick) - 1) / 2) * 0.3, 0)))
    # floor + lights + camera
    fm = bpy.data.materials.new("pl_floor"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.09, 0.07, 1)
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.0005)); fl = bpy.context.object; fl.data.materials.append(fm)
    sc.collection.objects.link(fl) if fl.name not in sc.objects else None
    for nm, loc, en in (("key", (1.2, -1.0, 1.5), 90), ("fill", (1.5, 1.2, 0.8), 40), ("rim", (-1.2, 0.2, 1.4), 70)):
        li = bpy.data.lights.new("pl_" + nm, "AREA"); li.energy = en; li.size = 1.4
        o = bpy.data.objects.new("pl_" + nm, li); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.15)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.world = bpy.data.worlds.get("pl_world") or bpy.data.worlds.new("pl_world"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.05, 0.05, 1)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    cam = bpy.data.objects.new("pl_cam", bpy.data.cameras.new("pl_cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 70
    width = 0.3 * len(pick) + 0.1
    dist = width / (36.0 / cam.data.lens) * (res[1] / res[0]) ** -0.0 * 1.05
    for view, yaw, pitch in shots:
        a, p = math.radians(yaw), math.radians(pitch)
        aim = Vector((0, 0, 0.14))
        cam.location = aim + Vector((math.cos(a) * math.cos(p), math.sin(a) * math.cos(p), math.sin(p))) * dist
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + f"plush_{tag}_{view}.png"
        bpy.ops.render.render(write_still=True)
    return {m.name: len(m.data.vertices) for m in made}

def build_all(**kw):
    return lineup(stage(), **kw)

def export_game(folder="C:/Users/antho/Desktop/FNAF Fangame/assets/alley/plush/"):
    """One .glb per plush (feet on z=0, facing +X), with solid colours (the gingham becomes a flat pink-red)."""
    import os
    os.makedirs(folder, exist_ok=True)
    sc = stage()
    out = {}
    for nm, fn in BUILDERS + (("Mothman", mothman),):
        o = fn(sc, (0, 0, 0))
        for m in o.data.materials:
            b = m.node_tree.nodes["Principled BSDF"]
            if m.name == "pl_sal_gingham":
                for l in list(m.node_tree.links): m.node_tree.links.remove(l)
                b.inputs["Base Color"].default_value = tuple(((c / 255) ** 2.2) for c in (226, 136, 148)) + (1,)
        for ob in sc.objects: ob.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        path = folder + nm.lower() + ".glb"
        bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_apply=True, export_yup=True)
        out[nm] = os.path.getsize(path)
        bpy.data.objects.remove(o, do_unlink=True)
    return out
