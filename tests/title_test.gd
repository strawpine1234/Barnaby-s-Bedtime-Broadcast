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


## Press on a slider, move to a share of its length, and let go.
func _drag(id: String, share: float) -> void:
	var middle := _find(id)
	var button: Dictionary = main._screen.buttons.filter(func(b: Dictionary) -> bool: return b["id"] == id)[0]
	# Search along the slider's row for the window point over the wanted tube x.
	var rect: Rect2 = button["rect"]
	var want := rect.position.x + TitleView.SLIDER_PAD + (rect.size.x - TitleView.SLIDER_PAD * 2.0) * share
	var to := middle
	for x in range(0, 1280):
		var on: Vector2 = main._screen.tube_at(Vector2(x, middle.y))
		if on.x >= 0.0 and absf(on.x - want) < absf(main._screen.tube_at(to).x - want):
			to = Vector2(x, middle.y)
	var down := InputEventMouseButton.new()
	down.button_index = MOUSE_BUTTON_LEFT
	down.pressed = true
	down.position = middle
	root.push_input(down)
	var move := InputEventMouseMotion.new()
	move.position = to
	root.push_input(move)
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.position = to
	root.push_input(up)
	await process_frame


func _wheel(id: String, button: MouseButton) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.pressed = true
	event.position = _find(id)
	root.push_input(event)
	await process_frame


func _snap(shot: String) -> void:
	for i in 4:
		await process_frame
	await TestWindow.snap(self, out.path_join(shot + ".png"))


func _run() -> void:
	TestWindow.fit(root)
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
	results["no tape, no signal"] = view.page == "nosignal"
	for book: String in TitleView.BOOKS:
		results[book + " is on the shelf"] = _find(book).x > 0 and _find(book).x < 300
	await _click("tape 2")
	await create_timer(TitleView.LOAD_SEC + 0.4).timeout
	results["the tape brings up the menu"] = view.page == "title" and TitleView.inserted == 2
	await _click("art")
	results["the art book opens"] = view.page == "art" and view.leaf == 0
	for entry: Array in TitleView.ART_BOOK:
		results["art page " + entry[0]] = load("res://assets/art_book/%s.jpg" % entry[0]) is Texture2D
	await create_timer(0.5).timeout
	await _snap("title_art")
	await _click("next")
	results["next turns the page"] = view.leaf == 1
	await _click("prev")
	await _click("prev")
	results["and it goes round"] = view.leaf == TitleView.ART_BOOK.size() - 1
	await _snap("title_art_last")
	await _wheel("next", MOUSE_BUTTON_WHEEL_DOWN)
	results["the wheel turns pages too"] = view.leaf == 0
	await _click("back")
	results["the art book closes"] = view.page == "title"
	await _click("settings")
	results["the book opens the settings"] = view.page == "settings"
	view._hover = "volume"
	await create_timer(0.5).timeout
	await _snap("title_settings")
	await _drag("volume", 0.0)
	results["dragging volume to the left end is silence"] = SaveData.load_all()["volume"] == 0 			and view.buttons[0]["text"] == "Volume  0%"
	await _drag("volume", 0.5)
	var half: int = SaveData.load_all()["volume"]
	results["half way is about half (%d)" % half] = half >= 40 and half <= 60
	await _wheel("volume", MOUSE_BUTTON_WHEEL_UP)
	results["the wheel adds exactly 1"] = SaveData.load_all()["volume"] == half + 1
	await _drag("sensitivity", 1.0)
	results["mouse sensitivity reaches its top and is used"] = SaveData.load_all()["sensitivity"] == SaveData.SENSITIVITY_MAX 			and is_equal_approx(Settings.sensitivity, SaveData.SENSITIVITY_MAX / 100.0)
	await _wheel("sensitivity", MOUSE_BUTTON_WHEEL_DOWN)
	results["the wheel takes 5 off sensitivity"] = SaveData.load_all()["sensitivity"] == SaveData.SENSITIVITY_MAX - 5
	await _drag("vhs_static", 1.0)
	results["VHS static reaches its top and is used"] = SaveData.load_all()["vhs_static"] == SaveData.VHS_STATIC_MAX and is_equal_approx(Settings.vhs_static, SaveData.VHS_STATIC_MAX / 100.0)
	for key: String in ["subtitles", "cctv", "vhs"]:
		await _click(key)
		results["%s turns off, is saved and used" % key] = SaveData.load_all()[key] == false and not {"subtitles": Settings.subtitles, "cctv": Settings.cctv, "vhs": Settings.vhs}[key]
	results["no tape over the picture with VHS off"] = not view._camcorder._tape.visible
	view._hover = ""
	await _snap("title_settings_off")
	results["night view shows no lens with CCTV off"] = NightView.through_lens(Vector2(5, 5)) == Vector2(5, 5)
	for key: String in ["subtitles", "cctv", "vhs"]:
		await _click(key)
	results["and back on"] = Settings.subtitles and Settings.cctv and Settings.vhs and view._camcorder._tape.visible
	results["the hosts' sounds are never captioned"] = not Settings.shows("[pans clatter]") and not Settings.shows("[Pippin giggles]")
	results["but messages always show"] = Settings.shows("[clunk]  Press F.") and Settings.shows("Found a spare battery.")
	await _click("back")
	results["back"] = view.page == "title"
	await _click("fullscreen")
	for i in 20:
		await process_frame
	results["the other book turns fullscreen on"] = TestWindow.fullscreen(root, SaveData.load_all()["fullscreen"])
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
	results["continue goes to the objective, in 3D"] = main._screen is Objective3D and main._screen.number == 6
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
