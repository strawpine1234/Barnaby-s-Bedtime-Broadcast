extends SceneTree
## Real mouse clicks and the CCTV layer: godot --headless --path . -s tests/click_test.gd

func _initialize() -> void:
	_run()


func _click(at: Vector2) -> void:
	for down: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = at
		event.global_position = at
		root.push_input(event)
	await process_frame


func _run() -> void:
	TestWindow.fit(root)
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main._set_window(false) # The saved setting may be fullscreen; positions here are 1280x720.
	for i in 20:
		await process_frame
	await process_frame
	main.start_night(1)
	var view: NightView = main._screen
	view.set_process(false)
	await process_frame
	var failures := 0
	var results := {"view fills the screen": view.size == NightView.VIEW,
			"CCTV fills the screen": view._cctv.size == NightView.VIEW}
	view.sim.pan = -1.0
	await _click(view.buttons["door L"].get_center())
	results["left door button"] = view.sim.door["L"]
	view.sim.pan = 1.0
	await _click(view.buttons["light R"].get_center() - Vector2(640, 0))
	results["right light button"] = view.sim.light["R"]
	await _click(view.buttons["nose"].get_center() - Vector2(640, 0))
	await process_frame
	results["Barnaby's nose on the poster honks"] = "honk" in Sfx.playing()
	await _click(NightView.MONITOR_BAR.get_center())
	results["monitor bar"] = view.sim.monitor_up
	for id: String in NightView.MAP:
		await _click(NightView.MAP[id].get_center())
		results["map " + id] = view.sim.cam == id
	view.sim.pippin_state = "hiding"
	view.look_at_cam("3")
	view._static_time = 0.0
	await _click(view.pippin_spots["3"].get_center())
	results["clicking Pippin"] = view.sim.pippin_state == "idle"
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d clicks and sizes, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
