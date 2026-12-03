extends SceneTree
## The title screen with real clicks. Puts the player's real save back afterwards.
## godot --path . -s tests/title_test.gd -- <output folder>

var main: Control
var out := ""


func _initialize() -> void:
	_run()


## Where on the window a spot is: the first point found on a fine grid, nearest its middle.
func _find(id: String) -> Vector2:
	var sum := Vector2.ZERO
	var n := 0
	for x in range(4, 1280, 8):
		for y in range(4, 720, 8):
			if main._screen.spot_at(Vector2(x, y)) == id:
				sum += Vector2(x, y)
				n += 1
	return sum / n if n > 0 else Vector2(-1, -1)


func _click(id: String) -> void:
	var at := _find(id)
	for down: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = at
		event.global_position = at
		root.push_input(event)
	await process_frame


func _snap(shot: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))


func _run() -> void:
	out = OS.get_cmdline_user_args()[0]
	var had := FileAccess.file_exists(SaveData.DEFAULT_PATH)
	var backup := FileAccess.get_file_as_string(SaveData.DEFAULT_PATH) if had else ""
	DirAccess.remove_absolute(SaveData.DEFAULT_PATH)
	var results := {}
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var view: TitleView = main._screen
	results["opens switched off"] = view.clock < 0.5
	view.clock = 0.75
	await _snap("title_warming")
	view.clock = 5.0
	await _snap("title")
	view.set_process(false)
	view._hover = "settings"
	view.queue_redraw()
	await _snap("title_hover")
	view.set_process(true)
	var settings := _find("settings")
	var full := _find("fullscreen")
	results["settings on the right, fullscreen on the left"] = settings.x > 900 and full.x < 400 and full.x > 0
	await _click("settings")
	results["the book opens the settings"] = view.page == "settings"
	view._hover = "volume"
	await create_timer(0.5).timeout
	await _snap("title_settings")
	await _click("volume")
	results["volume goes down and is shown"] = SaveData.load_all()["volume"] == 80 and view.buttons[0]["text"] == "Volume: 80%"
	await _click("back")
	results["back"] = view.page == "title"
	await _click("fullscreen")
	for i in 20:
		await process_frame
	results["the other book turns fullscreen on"] = root.mode == Window.MODE_FULLSCREEN and SaveData.load_all()["fullscreen"]
	main._set_fullscreen(false)
	for i in 20:
		await process_frame
	results["still on the same title screen"] = main._screen == view
	view.clock = view._visit_at + 0.9
	await _snap("title_visitor")
	results["somebody is there"] = view._visitor
	view.clock = view._visit_at + 2.0
	await process_frame
	await process_frame
	results["and gone"] = not view._visitor
	await _click("start")
	results["START begins night 1"] = main._screen is NightView and main._screen.sim.night == 1
	SaveData.complete_night(5)
	SaveData.reach_objective(6)
	main.show_title()
	view = main._screen
	await process_frame
	results["already warm the second time"] = view.clock >= TitleView.WARM_UP
	await _click("start")
	results["START shows the nights"] = view.page == "nights" and view.buttons.size() == 8
	await create_timer(0.5).timeout
	await _snap("title_nights")
	for button: Dictionary in view.buttons:
		results["can reach " + button["id"]] = _find(button["id"]).x > 0
	await _click("night 4")
	results["night 4"] = main._screen is NightView and main._screen.sim.night == 4
	main.show_title()
	await process_frame
	await _click("start")
	await _click("objective")
	results["continue goes to the objective"] = main._screen is ObjectiveView
	DirAccess.remove_absolute(SaveData.DEFAULT_PATH)
	if had:
		FileAccess.open(SaveData.DEFAULT_PATH, FileAccess.WRITE).store_string(backup)
	var failures := 0
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d title checks, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
