"""Barnaby in the hayloft window of the exterior: head and shoulders, and his waving arm as a separate layer so it can wave in 3D.
python make_window_barnaby.py  (needs Godot for SVG->PNG). Writes assets/alley/window_barnaby_body.png and window_barnaby_arm.png.
Both images share one canvas, so the arm layer pivots about the shoulder at canvas (232, 548)."""
import subprocess, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GODOT = "C:/Users/antho/Desktop/Godot_v4.7.2-stable_win64.exe"
os.chdir(HERE)
sys.path.insert(0, os.path.join(ROOT, "art", "cast_hb"))
import make_hb_cast as hb               # Yogi Bear / Hanna-Barbera style Barnaby
hb.SHADOW = False

VB = (-50, 20, 610, 600)
# the 500x720 character canvas is scaled 1.5 and moved so the head sits where the old head did (centre 300, 320)
BUST = "translate(-75 -73) scale(1.5)"

def layer(arm_only):
    if arm_only:
        L, fur = "#2f2a33", "#7d7885"
        art = hb.tube([(232, 548), (110, 565), (92, 420)], 56, fur, L)
        art += hb.ell(90, 392, 44, 44, "#f6f0e2", "#a89f8c", 6)
        art += '<path d="M24 340 q-18 -34 4 -66 M12 400 q-26 -6 -42 -34" stroke="#ffd26a" stroke-width="9" fill="none" stroke-linecap="round"/>'
        return art
    return f'<g transform="{BUST}">' + "".join(hb.barnaby("bust")) + "</g>"

pairs = []
for name, arm in (("body", False), ("arm", True)):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{VB[2]}" height="{VB[3]}" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}">'
           + layer(arm) + "</svg>")
    open(f"_win_{name}.svg", "w", encoding="utf-8").write(svg)
    pairs += [f"{HERE}/_win_{name}.svg", f"{ROOT}/assets/alley/window_barnaby_{name}.png"]
open("_win.gd", "w").write('''extends SceneTree
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(0, a.size(), 2):
		var img := Image.new()
		img.load_svg_from_string(FileAccess.get_file_as_string(a[i]), 3.0)
		img.save_png(a[i + 1])
	quit()
''')
subprocess.run([GODOT, "--headless", "--path", ROOT, "--script", "res://art/cutouts/_win.gd", "--"] + pairs, check=True, capture_output=True)
for f in os.listdir("."):
    if f.startswith("_win"):
        os.remove(f)
print("done")
