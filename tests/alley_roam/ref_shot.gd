extends SceneTree
## godot --path . -s tests/alley_roam/ref_shot.gd -- <folder> [x y yaw]
## Needs a window. Renders the look levels H, I and J from one spot (default: the carpet hallway, 250,95, yaw -90).
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var out: String = a[0]
	var p := Vector2(250, 95) if a.size() < 4 else Vector2(float(a[1]), float(a[2]))
	var yaw: float = -90.0 if a.size() < 4 else float(a[3])
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	roam.figures.visible = false
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var eye := Camera3D.new()
	eye.fov = 70
	eye.near = 0.05
	eye.cull_mask &= ~2
	roam.add_child(eye)
	eye.global_position = roam.at(p, 1.55)
	eye.rotation_degrees = Vector3(0, yaw, 0)
	eye.make_current()
	for level in [13, 14]:
		Settings.look_test = level
		roam.set_lit(true)
		for f in 40:
			await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.save_png("%s/look_%d.png" % [out, level])
	quit()
