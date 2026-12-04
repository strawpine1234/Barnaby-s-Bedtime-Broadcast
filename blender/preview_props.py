"""Preview the dress forms and the desk computer. blender -b studio.blend --python preview_props.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bbb_props
from bbb_cast import hide
from bbb_lib import blood_cloth, box, camera, fresh_scene, lamp, mat, render

fresh_scene("PROPS")
box((0, 1.2, -0.01), (6, 6, 0.02), mat("prev_floor", (0.1, 0.08, 0.06)), bevel=0)
box((0, 2.2, 1.5), (6, 0.1, 3), mat("prev_wall", (0.12, 0.11, 0.09)), bevel=0)
cloth = bbb_props.linen()
bbb_props.dress_form(-1.05, 0.9, cloth, turn=0.0)
bbb_props.dress_form(-0.35, 1.1, cloth, turn=1.0, blood=blood_cloth(2))
box((0.95, 1.0, 0.37), (1.4, 0.7, 0.74), mat("prev_desk", (0.15, 0.085, 0.045)))
bbb_props.computer(0.65, 0.85, 0.74, 0.4, live=True, turn=0.25)
bbb_props.computer(1.3, 0.95, 0.74, 0.32, live=False, turn=-0.15)
lamp((-1.2, -1.6, 2.6), (0, 1, 1), 260, (1, 0.85, 0.7), size=1.5)
lamp((2.5, -0.5, 1.8), (0.8, 1, 1), 90, (0.7, 0.8, 1.0), size=1)
camera((0.0, -2.6, 1.45), (0.0, 1.0, 1.0), lens=32)
render(os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview", "props.png"))
