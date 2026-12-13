extends SceneTree
## Night -> power cut -> objective -> next night -> ending, through main.gd.
## Puts the player's real save back afterwards.
## godot --path . -s tests/flow_test.gd -- <output folder>

func _initialize() -> void:
	_run()


func _run() -> void:
	TestWindow.fit(root)
	var out: String = OS.get_cmdline_user_args()[0]
	var had := FileAccess.file_exists(SaveData.DEFAULT_PATH)
	var backup := FileAccess.get_file_as_string(SaveData.DEFAULT_PATH) if had else ""
	DirAccess.remove_absolute(SaveData.DEFAULT_PATH)
	var results := {}
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	await _pause_checks(main, results)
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
	await TestWindow.snap(self, out.path_join("ending.png"))
	main.show_title()
	main._set_fullscreen(true)
	for i in 20:
		await process_frame
	results["fullscreen turns on and is saved"] = TestWindow.fullscreen(root, SaveData.load_all()["fullscreen"])
	# Headless the window never goes fullscreen, so there is no screen to keep the cursor on.
	results["fullscreen keeps the cursor on the screen"] = TestWindow.headless() or Input.mouse_mode == Input.MOUSE_MODE_CONFINED
	await TestWindow.snap(self, out.path_join("title_full.png"))
	main._set_fullscreen(false)
	for i in 20:
		await process_frame
	results["and off again"] = (TestWindow.headless() or root.mode == Window.MODE_WINDOWED) and not SaveData.load_all()["fullscreen"]
	results["windowed, the cursor is free"] = Input.mouse_mode == Input.MOUSE_MODE_VISIBLE
	var f1 := InputEventKey.new()
	f1.keycode = KEY_F1
	f1.pressed = true
	root.push_input(f1)
	for i in 3:
		await process_frame
	await TestWindow.snap(self, out.path_join("test_menu.png"))
	var tabs := main.find_child("Tapes", true, false) as TabContainer
	results["the F1 menu has a tab for each tape"] = tabs != null and tabs.get_tab_count() == 2 			and tabs.get_tab_title(0).begins_with("Tape 1") and tabs.get_tab_title(1).begins_with("Tape 2")
	results["each tab lists its nights"] = tabs != null and tabs.get_child(0).get_child_count() >= BarnConfig.NIGHT_COUNT 			and tabs.get_child(1).get_child_count() >= NightConfig.NIGHT_COUNT * 2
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


func _key(code: Key) -> void:
	var key := InputEventKey.new()
	key.keycode = code
	key.pressed = true
	root.push_input(key)
	await process_frame
	await process_frame


## A real click on one of the pause menu's buttons.
func _click(menu: PauseMenu, id: String) -> void:
	await process_frame
	var at: Vector2 = menu.buttons[id].get_global_rect().get_center()
	for down: bool in [true, false]:
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		click.pressed = down
		click.position = at
		click.global_position = at
		root.push_input(click)
		await process_frame
	await process_frame


## Esc in a night and in a 3D job: Resume, Settings and Quit, with real keys and clicks.
func _pause_checks(main: Control, results: Dictionary) -> void:
	main.start_night(1)
	await process_frame
	var night: NightView = main._screen
	await _key(KEY_ESCAPE)
	results["Esc in a night pauses it, with the menu up"] = night.paused and night.pause_menu.visible 			and night.pause_menu.buttons.has_all(["resume", "settings", "quit"])
	var time: float = night.sim.time
	await process_frame
	results["paused, the night stands still"] = night.sim.time == time
	await _click(night.pause_menu, "resume")
	results["Resume goes on"] = not night.paused and not night.pause_menu.visible
	await _key(KEY_ESCAPE)
	await _key(KEY_ESCAPE)
	results["Esc again goes on too"] = not night.paused
	await _key(KEY_ESCAPE)
	await _click(night.pause_menu, "settings")
	var subtitles := Settings.subtitles
	await _click(night.pause_menu, "subtitles")
	results["Settings in the pause menu change and are saved"] = night.pause_menu.page == "settings" 			and Settings.subtitles != subtitles and SaveData.load_all()["subtitles"] != subtitles
	await _click(night.pause_menu, "subtitles")
	night.pause_menu.buttons["volume"].value = 40
	results["volume can be set while paused"] = SaveData.load_all()["volume"] == 40
	night.pause_menu.buttons["volume"].value = 100
	night.pause_menu.buttons["vhs_static"].value = 250
	results["the VHS static can be set while paused"] = SaveData.load_all()["vhs_static"] == 250 and is_equal_approx(Settings.vhs_static, 2.5)
	await process_frame
	await TestWindow.snap(self, OS.get_cmdline_user_args()[0].path_join("pause_settings.png"))
	night.pause_menu.buttons["vhs_static"].value = 100
	night.pause_menu.buttons["vhs_static"].value = 150
	await _key(KEY_ESCAPE)
	results["Esc in Settings goes back to the pause menu"] = night.paused and night.pause_menu.page == "main"
	await _click(night.pause_menu, "quit")
	results["Quit goes to the title"] = main._screen is TitleView
	main.start_objective(1)
	await process_frame
	var walk: Objective3D = main._screen
	await _key(KEY_ESCAPE)
	results["Esc in a 3D job pauses it and lets the mouse go"] = walk.paused and walk.pause_menu.visible 			and not Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	await _click(walk.pause_menu, "resume")
	# Headless there is no mouse to hold.
	results["Resume in a 3D job goes on and holds the mouse again"] = not walk.paused 			and (TestWindow.headless() or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	await _key(KEY_ESCAPE)
	await _click(walk.pause_menu, "quit")
	results["Quit in a 3D job goes to the title"] = main._screen is TitleView
