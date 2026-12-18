"""Gives every al_ material a believable surface before export: chrome and brass shine, balls and pins are glossy,
vinyl and formica have a sheen, glass is smooth, cloth and paper stay matte. The export script resets everything to
roughness 0.9 first, so this runs after that loop (alley_export_live.py execs it). Rules are matched in order on the
material name; the first hit wins. Values are (metallic, roughness). Metals stay moderate: the game has no sky to reflect."""
import bpy

RULES = [
    # --- shiny metals ---
    (("chrome",), (0.7, 0.24)),
    (("brass", "gold", "copper", "lidgold"), (0.8, 0.3)),
    (("darksteel", "steel_dark", "hatch_steel", "desk_steel", "toy_steel", "iron"), (0.55, 0.42)),
    (("al_metal", "al_st_post", "br_rack"), (0.4, 0.5)),
    # --- smooth, hard, glossy ---
    (("glass",), (0.0, 0.05)),
    (("toy_ball", "st_ball", "rollball", "return_shell"), (0.0, 0.16)),
    (("pinred", "pinwhite", "pin_red", "pin_white", "rimwhite"), (0.0, 0.22)),
    (("lane_boards", "lane_approach"), (0.0, 0.2)),                       # lacquered maple
    (("diner_top", "formica", "toy_table"), (0.0, 0.3)),
    (("china", "mug", "br_cups", "plate", "thermos", "br_pot", "br_jug", "br_water", "k_water", "k_oil"), (0.0, 0.3)),
    (("ketchup", "mustard", "k_jam", "k_honey", "k_pickle"), (0.0, 0.28)),
    (("toy_cab", "toy_button", "coindoor", "knobred"), (0.0, 0.38)),      # arcade cabinets and buttons
    (("st_drum", "st_bin_blue", "k_bin"), (0.0, 0.4)),
    (("toy_vinyl", "br_vinyl", "toy_seat", "br_bag"), (0.0, 0.4)),        # seat vinyl, but not the cloth
    (("toy_safety", "toy_hatch_yellow", "toy_gate_grey", "toy_lamp_green", "toy_lampshade", "toy_lamp_trim"), (0.0, 0.5)),
    (("al_counter", "al_counter_kick", "caseshelf", "toy_gutter", "toy_kickback"), (0.0, 0.5)),
    # --- clearly matte ---
    (("rubber", "hatch_rubber"), (0.0, 0.85)),
    (("felt", "velvet", "fringe", "cushion", "cloth", "fur", "toy_plush", "popcorn", "kraft", "paper", "sack"), (0.0, 1.0)),
]
SKIP = ("glow", "screen", "glint", "cctv_lamp", "bulb")              # emissive or lit: leave as the export left them

touched = {}
for m in bpy.data.materials:
    if not m.name.startswith("al_") or not m.node_tree: continue
    b = m.node_tree.nodes.get("Principled BSDF")
    if not b or any(s in m.name for s in SKIP): continue
    for keys, (met, rough) in RULES:
        if any(k in m.name for k in keys):
            b.inputs["Metallic"].default_value = met
            b.inputs["Roughness"].default_value = rough
            touched[m.name] = (met, rough)
            break
