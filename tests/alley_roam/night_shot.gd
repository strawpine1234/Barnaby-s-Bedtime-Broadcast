extends SceneTree
## xvfb-run -a godot --path . -s tests/alley_roam/night_shot.gd -- <folder> [look level]
## Night in the guard's chair looking up the hallway at the moth, with the flashlight on: as the game has it, then with a look level.
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var level := int(a[1]) if a.size() > 1 else 14
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	roam.set_view("walk")
	roam.set_night(true)
	roam.go_to_post()
	roam.place_moth("hall")
	roam.head.make_current()
	roam.head.rotation.x = 0.0
	for pass_i in 2:
		if pass_i == 1:
			AlleyLights.look_test(roam.lamps, roam.env, level)
		for f in 40:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/night_%s.png" % [a[0], "game" if pass_i == 0 else str(level)])
	quit()
