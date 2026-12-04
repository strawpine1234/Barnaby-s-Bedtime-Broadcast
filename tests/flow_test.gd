extends SceneTree
## Night -> power cut -> objective -> next night -> ending, through main.gd.
## Puts the player's real save back afterwards.
## godot --path . -s tests/flow_test.gd -- <output folder>

func _initialize() -> void:
	_run()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var had := FileAccess.file_exists(SaveData.DEFAULT_PATH)
	var backup := FileAccess.get_file_as_string(SaveData.DEFAULT_PATH) if had else ""
	DirAccess.remove_absolute(SaveData.DEFAULT_PATH)
	var results := {}
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main.start_night(1)
	main._screen.sim.time = 539.99
	for i in 5:
		await process_frame
	results["winning a night starts the 3D pantry"] = main._screen is Objective3D
	results["checkpoint saved"] = SaveData.load_all()["pending"] == 1
	# Inside the real game, the mouse turns the view: main.gd's own Control sits above it.
	var walk: Objective3D = main._screen
	var turned := walk._body.rotation.y
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var look := InputEventMouseMotion.new()
	look.relative = Vector2(150, 0)
	look.position = Vector2(640, 360)
	root.push_input(look)
	await process_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	results["in the game, the mouse turns the 3D view"] = walk._body.rotation.y < turned - 0.05
	main._screen._die("wallace")
	main._screen._end_time = 0.01
	for i in 5:
		await process_frame
	results["dying keeps the checkpoint"] = not main._screen is Objective3D \
			and SaveData.load_all()["pending"] == 1
	main.start_objective(1)
	await process_frame
	main._screen._win()
	main._screen._end_time = 0.01
	for i in 5:
		await process_frame
	results["finishing unlocks night 2"] = SaveData.load_unlocked() == 2
	for number in range(2, 7):
		main.start_objective(number)
		await process_frame
		results["objective %d is played in 3D" % number] = main._screen is Objective3D and main._screen.number == number
	for number in range(1, 7):
		SaveData.add_memo(number)
	main._on_objective_finished(true, 6)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join("ending.png"))
	main.show_title()
	main._set_fullscreen(true)
	for i in 20:
		await process_frame
	results["fullscreen turns on and is saved"] = root.mode == Window.MODE_FULLSCREEN \
			and SaveData.load_all()["fullscreen"]
	results["fullscreen keeps the cursor on the screen"] = Input.mouse_mode == Input.MOUSE_MODE_CONFINED
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join("title_full.png"))
	main._set_fullscreen(false)
	for i in 20:
		await process_frame
	results["and off again"] = root.mode == Window.MODE_WINDOWED and not SaveData.load_all()["fullscreen"]
	results["windowed, the cursor is free"] = Input.mouse_mode == Input.MOUSE_MODE_VISIBLE
	var f1 := InputEventKey.new()
	f1.keycode = KEY_F1
	f1.pressed = true
	root.push_input(f1)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join("test_menu.png"))
	DirAccess.remove_absolute(SaveData.DEFAULT_PATH)
	if had:
		FileAccess.open(SaveData.DEFAULT_PATH, FileAccess.WRITE).store_string(backup)
	var failures := 0
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d flow checks, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
