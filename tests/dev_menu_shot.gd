extends SceneTree
## xvfb-run -a godot --path . -s tests/dev_menu_shot.gd -- <out.png>
## Day 5 with the F1 menu open, Hank placed at H3 and the moth at stop 1.
func _init() -> void:
	var day := BarnDay.create()
	day.start(5)
	root.add_child(day)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 20:
		await process_frame
	day.world.player.position = AlleyWorld.at(Vector2(250, 95), 0.02)
	day.world.player.rotation = Vector3(0, deg_to_rad(-90), 0)
	day.dev_moth(1)
	day.dev_figure("H", "H3", 4)
	var f1 := InputEventKey.new()
	f1.physical_keycode = KEY_F1
	f1.pressed = true
	day._input(f1)
	for i in 40:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	quit()
