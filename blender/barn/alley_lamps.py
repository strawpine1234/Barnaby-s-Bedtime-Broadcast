"""The light fittings. Run from inside alley_blockout.py before alley_cctv.py (uses Gear, shared, put, tone, mat, H,
wx, wy, math, Vector). Each object is named al_lamp_<kind>_<n> and its origin is where its light comes from: the
walkthrough (tests/alley_roam/alley_lights.gd) puts a lamp there. One mesh per kind."""

def glow(name, rgb255, strength):
    """A surface that shines by itself."""
    linear = tuple((c / 255) ** 2.2 for c in rgb255)
    m = mat("glow_" + name, linear); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*linear, 1.0)
    b.inputs["Emission Strength"].default_value = strength
    return m

TRIM_WHITE, TRIM_CHROME = tone("lamp_trim", 150, 150, 154), tone("chrome", 176, 180, 188)
SHADE_RED, SHADE_GREEN = tone("vinyl", 168, 30, 40), tone("lamp_green", 34, 92, 66)
CORD, CAGE = tone("cabblack", 24, 22, 26), tone("darksteel", 58, 62, 72)

def disc(u, z, r, m, seg=20):
    u.turned((0, 0, z), [(r * 0.96, 0.0), (r, 0.004)], m, seg, False)

def panel_mesh():
    """A 1.2 x 0.6 m fluorescent troffer, flush in the ceiling grid. Origin just under its diffuser."""
    u = Gear()
    diffuser = glow("panel", (232, 238, 255), 2.2)
    for x0, y0, x1, y1 in ((-0.6, -0.3, 0.6, -0.27), (-0.6, 0.27, 0.6, 0.3), (-0.6, -0.27, -0.57, 0.27), (0.57, -0.27, 0.6, 0.27)):
        u.box((x0, y0, 0.03), (x1, y1, 0.069), TRIM_WHITE)
    u.box((-0.57, -0.27, 0.045), (0.57, 0.27, 0.06), diffuser)
    for y in (-0.09, 0.09): u.box((-0.57, y - 0.006, 0.038), (0.57, y + 0.006, 0.045), TRIM_WHITE)
    return shared(u, "lamp_panel")

def can_mesh():
    """A round downlight set into the ceiling."""
    u = Gear()
    ring = [(0.13 * math.cos(math.tau * k / 20), 0.13 * math.sin(math.tau * k / 20), 0.058) for k in range(21)]
    u.run(ring, 0.012, TRIM_CHROME, 6)
    disc(u, 0.056, 0.118, glow("can", (255, 226, 178), 3.0))
    return shared(u, "lamp_can")

def hanging_mesh(name, shade, drop, bulb):
    """An enamel dome on a cord. Origin at the bulb; the cord runs `drop` metres up to the ceiling."""
    u = Gear()
    u.turned((0, 0, -0.02), [(0.23, 0.0), (0.215, 0.025), (0.16, 0.085), (0.07, 0.125), (0.035, 0.16)], shade, 24)
    disc(u, -0.021, 0.19, glow(name, bulb, 1.2), 24)
    u.ball((0, 0, -0.04), 0.045, 0.045, 0.05, glow(name + "_bulb", bulb, 4.0), 2)
    u.rod((0, 0, 0.14), (0, 0, drop), 0.008, CORD, 6)
    u.turned((0, 0, drop - 0.03), [(0.03, 0.0), (0.05, 0.029)], CORD, 12)
    return shared(u, "lamp_" + name)

def cage_mesh():
    """A caged bulb for the tunnel."""
    u = Gear()
    u.ball((0, 0, 0), 0.04, 0.04, 0.05, glow("cage", (255, 190, 110), 4.0), 2)
    for k in range(6):
        a = math.tau * k / 6
        u.run([(0.02 * math.cos(a), 0.02 * math.sin(a), -0.075), (0.065 * math.cos(a), 0.065 * math.sin(a), 0.0), (0.04 * math.cos(a), 0.04 * math.sin(a), 0.07)], 0.004, CAGE, 5)
    u.turned((0, 0, 0.06), [(0.045, 0.0), (0.05, 0.035)], CAGE, 12)
    return shared(u, "lamp_cage")

def stage_mesh():
    """A black theatre can on a short arm, its lens toward +x and down."""
    u = Gear()
    aim = Vector((1.0, 0.0, -0.75)).normalized()
    u.rod(-aim * 0.17, aim * 0.1, 0.11, CORD, 16)
    u.rod(aim * 0.09, aim * 0.12, 0.125, CAGE, 16)
    u.rod(aim * 0.119, aim * 0.124, 0.095, glow("stagelens", (255, 214, 190), 3.0), 16)
    u.rod((0, 0, 0.1), (0, 0, 0.35), 0.014, CAGE, 8)
    return shared(u, "lamp_stage")

# sketch pixels
PANELS = ((385, 218), (480, 222), (385, 344), (482, 344), (592, 207), (697, 207), (580, 300), (580, 372),
          (686, 300), (686, 372), (722, 505), (825, 505))
CANS = ((180, 110), (275, 110), (180, 215), (275, 215), (180, 325), (275, 325), (180, 440), (275, 440), (180, 515), (300, 515),
        (400, 480), (465, 515),                                                      # entrance
        (370, 112), (480, 112), (590, 112), (700, 112),                              # the walkway along the north
        (790, 140), (775, 270), (790, 438), (720, 438), (865, 250), (880, 440), (945, 500),
        (945, 110), (945, 172), (945, 238), (945, 305), (945, 374), (945, 435),      # behind the benches
        (1010, 202), (1010, 340), (1080, 100), (1190, 100), (1295, 100), (1080, 480), (1180, 480), (1295, 480),
        (1130, 168), (1130, 305), (1130, 374), (1130, 237),                          # over the lanes
        (1232, 168), (1232, 237), (1232, 305), (1232, 374),                          # on the pins
        (1315, 190))
PENDANTS = ((810, 97), (893, 93), (832, 180), (805, 305), (848, 370))                # one over each diner table
STAGE = ((1252, 282), (1252, 376))

def lamps():
    meshes = {"panel": panel_mesh(), "can": can_mesh(), "pendant": hanging_mesh("pendant", SHADE_RED, 0.78, (255, 206, 140)),
              "desk": hanging_mesh("desk", SHADE_GREEN, 0.7, (255, 196, 120)), "cage": cage_mesh(), "stage": stage_mesh()}
    spots = [("panel", p, H - 0.07) for p in PANELS] + [("can", p, H - 0.062) for p in CANS]
    spots += [("pendant", p, H - 0.78) for p in PENDANTS]
    spots += [("desk", (585, 458), H - 0.7), ("cage", (521, 452), -0.2)]
    spots += [("stage", p, H - 0.36) for p in STAGE]
    count = {}
    for kind, (px, py), z in spots:
        n = count[kind] = count.get(kind, -1) + 1
        put(f"lamp_{kind}_{n}", meshes[kind], Vector((wx(px), wy(py), z)))

lamps()
