"""Barnaby's country-western sheriff get-up: suede vest with fringe, star badge, nameplate, slung hip belt with lasso and keys.
Exec'd by barnaby_v1.py before the neck joint, in its namespace. Torso only; everything rides on barnaby_root."""

M["vest"] = tmat("b1_vest", "t_suede", 9, 0.62, bump=0.45)
M["vesttrim"] = S.mat("b1_vesttrim", "1c100a", 0.35, noise=0.2, scale=300)
M["fringe"] = S.mat("b1_fringe", "a8713f", 0.6, noise=0.25, scale=500)
M["gold"] = S.mat("b1_gold", "e0ad3c", 0.2, metal=1.0, noise=0.05, scale=300)
M["rope"] = S.mat("b1_rope", "c9a56a", 0.8, noise=0.4, scale=900)

# ---------------- the vest: a thin leather shell over the shirt, open down the front ----------------
VT = 0.013                                                     # how far its outer face stands off the body
def gap(z): return 0.030 + 0.040 * np.clip((z - 0.95) / 0.17, 0.0, 1.0) ** 1.2
def hem(x): return 0.852 - 0.026 * np.exp(-((np.abs(x) - 0.062) / 0.030) ** 2)       # two points at the front
def vo(p): return body_sdf(p) - VT
def vest_sdf(p):
    d = np.maximum(body_sdf(p) - VT, -(body_sdf(p) - 0.003))
    d = np.maximum(d, np.where(p[1] < 0, hem(p[0]), 0.852) - p[2])
    d = np.maximum(d, p[2] - 1.142)
    opening = np.maximum(np.abs(p[0]) - gap(p[2]), p[1] + 0.02)
    d = np.maximum(d, -opening)
    d = np.maximum(d, -S.ell(p, (0, -0.022, 1.152), (0.078, 0.080, 0.036)))                       # neck hole
    for sx in (-1, 1):
        d = np.maximum(d, -S.ell(p, (sx * 0.19, 0.0, 1.045), (0.052, 0.082, 0.078)))              # armholes
    return d
vest = field("barnaby_vest", vest_sdf, (-0.22, -0.17, 0.80), (0.22, 0.15, 1.17), 0.0036, M["vest"])

def vfront(x, z, off=0.0): return hit(vo, (x, 0.0, z), (0, -1, 0), off)
def vback(x, z, off=0.0): return hit(vo, (x, 0.0, z), (0, 1, 0), off)

for sx in (-1, 1):
    zz = np.linspace(0.84, 1.125, 34)
    edge = [vfront(sx * (float(gap(z)) + 0.002), z, 0.0) for z in zz]
    line("barnaby_root", f"barnaby_dt_vedge_{sx}", edge, 0.0036, M["vesttrim"], 6)
    st = [vfront(sx * (float(gap(z)) + 0.011), z, 0.0008) for z in zz]
    for i in range(0, len(st) - 1, 2):
        line("barnaby_root", f"barnaby_dt_vstitch_{sx}_{i}", [st[i], st[i].lerp(st[i + 1], 0.75)], 0.0013, M["stitch"], 4)
    hemline = [vfront(sx * x, float(hem(x)) + 0.003, 0.0) for x in np.linspace(float(gap(0.852)), 0.115, 26)]
    line("barnaby_root", f"barnaby_dt_vhem_{sx}", hemline, 0.0034, M["vesttrim"], 6)
    # slanted pocket with a flap seam and a concho
    pk = [vfront(sx * x, 0.902 + 0.20 * (x - 0.055), 0.0012) for x in np.linspace(0.052, 0.112, 12)]
    line("barnaby_root", f"barnaby_dt_vpocket_{sx}", pk, 0.0033, M["vesttrim"], 6)
    c = vfront(sx * 0.082, 0.894, 0.003)
    A("barnaby_root", dot(f"barnaby_dt_concho_{sx}", tuple(c), 0.0105, M["gold"], (1, 0.35, 1), sub=2),
      dot(f"barnaby_dt_conchopin_{sx}", (c.x, c.y - 0.004, c.z), 0.004, M["steel"], (1, 0.6, 1), sub=1))
    # western front yoke seam with leather fringe hanging from it
    yk = [vfront(sx * x, 1.088 - 0.10 * (x - 0.06), 0.001) for x in np.linspace(float(gap(1.088)) + 0.004, 0.128, 18)]
    line("barnaby_root", f"barnaby_dt_vyoke_{sx}", yk, 0.0030, M["vesttrim"], 6)
    for i, x in enumerate(np.linspace(float(gap(1.07)) + 0.008, 0.124, 11)):
        z0 = 1.086 - 0.10 * (x - 0.06); ln = 0.030 + 0.006 * (i % 2)
        line("barnaby_root", f"barnaby_dt_fringe_{sx}_{i}", [vfront(sx * x, z0 - ln * t, 0.003 + 0.004 * t) for t in (0.0, 0.5, 1.0)], 0.0021, M["fringe"], 5)
# back yoke with a long fringe, and a gold star stitched below it
backyoke = [vback(x, 1.072 - 0.025 * math.exp(-(x / 0.04) ** 2), 0.001) for x in np.linspace(-0.13, 0.13, 40)]
line("barnaby_root", "barnaby_dt_vbackyoke", backyoke, 0.0034, M["vesttrim"], 6)
for i, x in enumerate(np.linspace(-0.124, 0.124, 33)):
    z0 = 1.070 - 0.025 * math.exp(-(x / 0.04) ** 2); ln = 0.05 + 0.008 * (i % 2)
    line("barnaby_root", f"barnaby_dt_bfringe_{i}", [vback(x, z0 - ln * t, 0.003 + 0.007 * t) for t in (0.0, 0.5, 1.0)], 0.0022, M["fringe"], 5)

# bound edges: round both armholes, along the back hem and over the shoulders at the neck
for sx in (-1, 1):
    arm = []
    for t in np.linspace(0, 2 * math.pi, 49):
        lo_, hi_ = 0.0, 1.0
        for _ in range(24):
            m_ = (lo_ + hi_) / 2
            q = (sx * (0.19 - 0.052 * math.sqrt(max(0.0, 1 - m_ * m_))), 0.082 * m_ * math.cos(t), 1.045 + 0.078 * m_ * math.sin(t))
            if float(body_sdf(q)) - (VT - 0.001) > 0: hi_ = m_
            else: lo_ = m_
        arm.append(q)
    line("barnaby_root", f"barnaby_dt_armbind_{sx}", arm, 0.0038, M["vesttrim"], 6)
backhem = [hit(vo, (0, 0, 0.855), (math.sin(a), -math.cos(a), 0), 0.0) for a in np.linspace(math.pi * 0.52, math.pi * 1.48, 40)]
line("barnaby_root", "barnaby_dt_backhem", backhem, 0.0042, M["vesttrim"], 6)

# leather tie with a little chain holding the vest across the middle
g = float(gap(0.935)) + 0.006
chain = [vfront(x, 0.935 - 0.016 * (1 - (x / g) ** 2), 0.006) for x in np.linspace(-g, g, 13)]
for i in range(len(chain) - 1):
    a, b = chain[i], chain[i + 1]
    A("barnaby_root", torus_dir(f"barnaby_dt_link_{i}", tuple((a + b) / 2), 0.0042, 0.0013, M["gold"], (0, 1, 0) if i % 2 else (0, 0, 1)))
for sx in (-1, 1):
    A("barnaby_root", dot(f"barnaby_dt_chainstud_{sx}", tuple(vfront(sx * g, 0.935, 0.004)), 0.0082, M["gold"], (1, 0.4, 1), sub=2))

# ---------------- the badge, nameplate and bowling-pin lapel pin ----------------
def normal_at(p):
    e = 0.002
    return Vector([float(vo(tuple(p[j] + (e if j == i else 0) for j in range(3)))) - float(vo(tuple(p[j] - (e if j == i else 0) for j in range(3)))) for i in range(3)]).normalized()

def star(name, p, R, r, depth, mat):
    n = normal_at(p); right = Vector((0, 0, 1)).cross(n).normalized(); up = n.cross(right).normalized()
    bm = bmesh.new()
    pts = [(R if i % 2 == 0 else r, math.pi / 2 + math.pi * i / 5) for i in range(10)]
    back = [bm.verts.new(p + right * (q * math.cos(a)) + up * (q * math.sin(a))) for q, a in pts]
    fr = [bm.verts.new(v.co + n * depth) for v in back]
    mid = bm.verts.new(p + n * (depth * 1.9))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((back[i], back[j], fr[j], fr[i])); bm.faces.new((fr[i], fr[j], mid))
    bm.faces.new(list(reversed(back)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    A("barnaby_root", S.link_bm(name, bm, mat, smooth=False))
    for i in range(0, 10, 2):
        A("barnaby_root", dot(f"{name}_tip{i}", tuple(p + (right * math.cos(pts[i][1]) + up * math.sin(pts[i][1])) * R + n * depth * 0.5), 0.0052, mat, sub=2))
    return n, right, up

bp = vfront(0.092, 1.0, 0.002)
n, right, up = star("barnaby_dt_badge", bp, 0.040, 0.019, 0.005, M["gold"])
A("barnaby_root", torus_dir("barnaby_dt_badgering", tuple(bp + n * 0.0095), 0.0165, 0.0017, M["gold"], tuple(n)),
  rod("barnaby_dt_badgeboss", tuple(bp + n * 0.004), tuple(bp + n * 0.0092), 0.0158, 0.015, M["gold"], 24))
bar = bp + n * 0.0115
yaw = math.degrees(math.atan2(n.x, -n.y))
A("barnaby_root", box("barnaby_dt_badgebar", tuple(bar), (0.052, 0.004, 0.013), M["gold"], rot=(0, 0, yaw), bevel=0.0012))
text("barnaby_dt_sheriff", "barnaby_root", "SHERIFF", 0.0112, tuple(bar + n * 0.0028), M["seam"], rot=(90, 0, yaw), extrude=0.0006)

np_ = vfront(-0.087, 1.006, 0.0045)
n2 = normal_at(np_); yaw2 = math.degrees(math.atan2(n2.x, -n2.y))
A("barnaby_root", box("barnaby_dt_plate", tuple(np_), (0.068, 0.005, 0.022), M["gold"], rot=(0, 0, yaw2), bevel=0.002))
text("barnaby_dt_name", "barnaby_root", "BARNABY", 0.0128, tuple(np_ + n2 * 0.0038), M["seam"], rot=(90, 0, yaw2), extrude=0.0006)
pp = vfront(-0.087, 0.964, 0.003)
A("barnaby_root", dot("barnaby_dt_pinbody", tuple(pp), 0.0098, M["pearl"], (0.95, 0.4, 1.4), sub=2),
  dot("barnaby_dt_pinhead", (pp.x, pp.y, pp.z + 0.018), 0.0056, M["pearl"], (1, 0.5, 1.05), sub=2),
  dot("barnaby_dt_pinstripe", (pp.x, pp.y - 0.003, pp.z + 0.0115), 0.0047, M["pinred"], (1.0, 0.45, 0.45), sub=2))

# ---------------- slung hip belt (no gun): conchos, a coiled lasso, a ring of jail keys ----------------
def slung(a, off):
    z = 0.783 - 0.026 * math.sin(a)                            # hangs lower on his left hip (+X)
    return hit(body_sdf, (0, 0, z), (math.sin(a), -math.cos(a), 0), off)
loop = [slung(a, 0.011) for a in np.linspace(0, 2 * math.pi, 73)]
for k, dz in enumerate((-0.0105, 0.0, 0.0105)):
    line("barnaby_root", f"barnaby_dt_sling_{k}", [p + Vector((0, 0, dz)) for p in loop], 0.0068, M["leather"], 6)
for i in range(16):
    p = slung(2 * math.pi * (i + 0.5) / 16, 0.0185)
    A("barnaby_root", dot(f"barnaby_dt_slingstud_{i}", tuple(p), 0.0062, M["gold"], sub=1))
# lasso: five turns of rope tied to the belt on the left hip
lc = Vector((0.176, -0.012, 0.712))
for k in range(5):
    A("barnaby_root", torus_dir(f"barnaby_dt_coil_{k}", tuple(lc + Vector((0.0035 * (k - 2), 0.003 * (k % 3 - 1), 0.0025 * (k % 2)))),
                                0.052 - 0.0018 * (k % 3), 0.0052, M["rope"], (1.0, 0.04 * (k - 2), 0.05 * (k % 2))))
A("barnaby_root", torus_dir("barnaby_dt_coilwrap", tuple(lc + Vector((0, 0, 0.051))), 0.016, 0.0048, M["leather"], (0, 1, 0)))
top = slung(math.pi / 2, 0.016)
line("barnaby_root", "barnaby_dt_coilstrap", [top, (top + lc + Vector((0, 0, 0.062))) / 2 + Vector((0.008, 0, 0)), lc + Vector((0, 0, 0.062))], 0.0056, M["leather"], 6)
line("barnaby_root", "barnaby_dt_ropetail", [lc + Vector((0.012, -0.03, -0.04)), lc + Vector((0.016, -0.048, -0.075)), lc + Vector((0.012, -0.05, -0.105))], 0.0048, M["rope"], 6)
# jail keys on the right hip
kt = slung(-1.05, 0.020)
A("barnaby_root", torus_dir("barnaby_dt_keyring", (kt.x, kt.y, kt.z - 0.026), 0.019, 0.0026, M["steel"], (kt.x, kt.y, 0)))
for k, dx in enumerate((-0.012, 0.0, 0.012)):
    a_ = Vector((kt.x + dx, kt.y - 0.002 * k, kt.z - 0.043)); b_ = a_ + Vector((dx * 0.5, -0.004, -0.043))
    A("barnaby_root", rod(f"barnaby_dt_keyshaft_{k}", tuple(a_), tuple(b_), 0.0027, 0.0027, M["brass"], 8),
      torus_dir(f"barnaby_dt_keybow_{k}", tuple(a_), 0.0062, 0.0022, M["brass"], (kt.x, kt.y, 0)),
      box(f"barnaby_dt_keybit_{k}", (b_.x + 0.004, b_.y, b_.z + 0.006), (0.009, 0.0026, 0.009), M["brass"], bevel=0.0006))
