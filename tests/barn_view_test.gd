extends SceneTree
## godot --headless --path . -s tests/barn_view_test.gd
## Plays Tape 1's night screen: holds, cameras, deaths, 6 AM, and the way there from the title.

var _failures := 0
var _checks := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


## A night with nobody moving unless the test moves them.
func night(number: int, results: Array) -> BarnView:
	var view := BarnView.create()
	view.start(number)
	view.finished.connect(func(survived: bool) -> void: results.append(survived))
	root.add_child(view)
	for who: String in view.sim._roll_timer:
		view.sim._roll_timer[who] = -100000.0
	return view


## Runs the night on, without waiting for it in real time.
func run(view: BarnView, seconds: float) -> void:
	for i in roundi(seconds * 20):
		view._process(0.05)


func shown(view: BarnView) -> Array:
	var out := []
	for entry: Array in view.world.fig_groups:
		if entry[0].visible:
			out.append(entry[1] + "/" + entry[2])
	out.sort()
	return out


func _init() -> void:
	_test.call_deferred()


func _test() -> void:
	var results := []
	var view := night(3, results)
	view.set_process(false)
	await frames(3)
	check(shown(view) == ["B/STAGE", "H/KENNEL", "R/PERCH", "S/STAGE"], "all four start at home")

	view.grab("slab")
	run(view, 0.5)
	check(view._slide.playing and view._slide.stream == view._door_down, "the door is heard going down")
	run(view, 1.7)
	check(view.sim.door_shut() and not view._slide.playing, "holding the door shuts it")
	view.let_go()
	run(view, 0.3)
	check(view._slide.playing and view._slide.stream == view._door_up, "and heard going back up")
	run(view, 2.0)
	check(view.sim.door_pos == 0.0 and not view._slide.playing, "quiet once it is up")
	view.grab("shutter")
	run(view, 1.2)
	check(view.sim.shutter_shut(), "holding the shutter shuts it")
	view.let_go()
	run(view, 3.0)

	# What the mouse is on: the same click as in play.
	view.world.look_by(0.0, deg_to_rad(-55.0)) # The door waits overhead.
	await frames(3)
	check(view.world.aim() == "slab", "looking ahead, the door is under the crosshair")

	view.toggle_monitor()
	check(view.sim.monitor_up and view.world.view == "cams", "the monitor comes up")
	for id: String in BarnConfig.ROOMS:
		view._click(BarnView.cam_key(id).get_center())
		check(view.sim.cam == id and view.world.cams[id].current, "camera %s is on its map button" % id)
	for a: String in BarnConfig.ROOMS:
		for b: String in BarnConfig.ROOMS:
			if int(a) < int(b):
				check(not BarnView.cam_key(a).intersects(BarnView.cam_key(b)), "map buttons %s and %s are apart" % [a, b])
	view.select_cam("4")
	check(view.world.cam_light.visible, "the camera has its light")
	view.world.aim_cam_light(Vector2(0.2, 0.5))
	var left: Vector3 = -view.world.cam_light.global_basis.z
	view.world.aim_cam_light(Vector2(0.8, 0.5))
	var right: Vector3 = -view.world.cam_light.global_basis.z
	check(left.angle_to(right) > deg_to_rad(20.0), "and the beam goes where it is pointed")
	view.grab("slab")
	check(view.grabbed == "", "your hands are on the monitor")

	for i in BarnConfig.PATHS["hank"].size() - 1:
		view.sim.opportunity("hank")
	check(shown(view).has("H/H4"), "Hank is shown in the tunnel")
	view.select_cam("13")
	view._click(BarnView.WHISTLE.get_center())
	check(view.sim.hank_state == "idle" and shown(view).has("H/KENNEL"), "the whistle button sends him home")
	view.toggle_monitor()

	for i in BarnConfig.PATHS["hank"].size() - 1:
		view.sim._hank_cooldown = 0.0
		view.sim.opportunity("hank")
	run(view, BarnConfig.chew_seconds(view.sim.level("hank")) + 0.2)
	check(view.sim.hank_state == "hatch", "the hatch rattles")
	view.grab("hatch")
	run(view, 1.5)
	view.let_go()
	check(view.sim.hank_state == "idle" and not view.sim.over, "holding the lid in time saves you")

	view.sim.opportunity("barnaby")
	view.sim.pos["ricky"] = "R1"
	view.sim.pos["sally"] = "S1"
	view.sim.opportunity("barnaby")
	check(view._spurs.playing != (view._whistle_in >= 0.0), "he jingles or whistles, never both")
	check(view._spurs.position.distance_to(AlleyWorld.at(AlleyWorld.SPOTS["B1"][0], 0.2)) < 0.01
			and view._whistle.position.distance_to(view._spurs.position) < 0.01, "the sound comes from where he went")

	view.sim.pecks = BarnConfig.CRACKS_FROM_PECK + 3
	run(view, 0.1)
	check(view._crack_mesh.mesh.get_surface_count() == 1, "the glass cracks")

	view.pause()
	var before := view.sim.time
	run(view, 2.0)
	check(view.sim.time == before and view.pause_menu.visible, "Esc stops the night")
	view.pause_menu.press("resume")
	run(view, 1.0)
	check(view.sim.time > before, "and Resume goes on")
	view.free()

	for who: String in BarnView.LETTER:
		results.clear()
		view = night(6, results)
		view.set_process(false)
		view.toggle_monitor()
		view.sim._die(who)
		run(view, BarnView.SCARE_SEC + 1.0)
		check(results == [false] and view._dead_body != null and not view.sim.monitor_up, "%s ends the night" % who)
		var asked := []
		view.retry_pressed.connect(func() -> void: asked.append("retry"))
		view.menu_pressed.connect(func() -> void: asked.append("menu"))
		for button: Button in view._lost_buttons.get_children():
			button.pressed.emit()
		check(view._lost.visible and asked == ["retry", "menu"], "and offers a retry or the menu")
		view.free()

	results.clear()
	view = night(2, results)
	view.set_process(false)
	view.toggle_scare_menu()
	var clock := view.sim.time
	run(view, 1.0)
	check(view._scare_menu.visible and view.sim.time == clock, "F2 opens the jumpscares and stops the night")
	view.toggle_scare_menu()
	for who: String in BarnView.SCARE_SOUND_ORDER:
		view.world.look_by(1.5, 0.3)
		view.toggle_scare_menu()
		view.preview_scare(who)
		check(is_zero_approx(view.world.yaw) and is_zero_approx(view.world.pitch), "%s turns you to the hallway" % who)
		check(view._dead_body != null and not view._scare_menu.visible and not view.playing(), "%s can be set off by hand" % who)
		var gaze: Array = view._dead_body.get_meta("gaze")
		check(gaze.size() == BarnScare.EYEBALLS[who].size() and gaze.all(func(eye: Array) -> bool:
				return eye[0].get_child(0).mesh.get_surface_count() > 0), "%s has eyes to look with" % who)
		run(view, BarnView.SCARE_SEC + 1.0)
		check(view._lost.visible and view._lost_buttons.visible, "%s cuts to the lost signal" % who)
		(view._lost_buttons.get_child(0) as Button).pressed.emit()
		check(view.playing() and view._dead_body == null and results.is_empty() and view.world.head.rotation.is_zero_approx(),
				"and the night carries on after %s" % who)
	view.free()

	results.clear()
	view = night(1, results)
	view.set_process(false)
	view.sim.time = BarnConfig.NIGHT_LENGTH_SEC - 0.5
	run(view, BarnView.DAWN_SEC + 1.0)
	check(results == [true], "6 AM wins the night")
	view.free()

	await _test_menu()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _test_menu() -> void:
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await frames(2)
	var title: TitleView = main._screen
	var chosen := []
	title.barn_night_chosen.connect(func(n: int) -> void: chosen.append(n))
	title.clock = TitleView.WARM_UP
	title.press("tape 1")
	title._process(TitleView.LOAD_SEC + 0.1)
	check(TitleView.inserted == 1 and title.page == "title", "Tape 1 goes in and shows its menu")
	title._save["barn_unlocked"] = 1
	title.press("start")
	await frames(3)
	check(chosen == [1] and main._screen is BarnDay and main._screen.night == 1, "Start begins the shift before night 1")
	main._screen.finished.emit()
	await frames(3)
	check(main._screen is BarnView and main._screen.sim.night == 1, "and its end begins night 1 of Tape 1")
	main._screen.pause()
	main._screen.pause_menu.press("quit")
	await frames(2)
	check(main._screen is TitleView, "Quit to title comes back")
	await _test_real_input(main)
	main.show_title()
	await frames(2)
	title = main._screen
	title._save["barn_unlocked"] = 4
	title.open("nights")
	var ids: Array = title.buttons.map(func(b: Dictionary) -> String: return b["id"])
	check(ids == ["night 1", "night 2", "night 3", "night 4", "back"], "its menu lists the nights reached")
	var path := "user://barn_test_save.json"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	SaveData.complete_barn_night(2, path)
	check(SaveData.load_all(path)["barn_unlocked"] == 3 and SaveData.load_all(path)["unlocked"] == 1,
			"progress is kept apart from Tape 2's")
	SaveData.complete_barn_night(6, path)
	check(SaveData.load_all(path)["barn_unlocked"] == 6, "six nights at most")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


## The mouse and keys as the window sends them, through the whole game's tree.
func _test_real_input(main: Control) -> void:
	main.start_barn_night(1)
	await frames(3)
	var view: BarnView = main._screen
	var motion := InputEventMouseMotion.new()
	motion.position = BarnView.VIEW / 2.0
	motion.relative = Vector2(-200, -100)
	root.push_input(motion)
	await frames(2)
	check(view.world.yaw > 0.1 and view.world.pitch > deg_to_rad(-30.0), "moving the mouse looks round")
	view.world.look_by(view.world.yaw, view.world.pitch - deg_to_rad(25.0)) # Straight at the door overhead.
	await frames(3)
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.position = BarnView.VIEW / 2.0
	click.pressed = true
	root.push_input(click)
	check(view.grabbed == "slab", "clicking the door takes hold of it")
	click = click.duplicate()
	click.pressed = false
	root.push_input(click)
	check(view.grabbed == "", "and letting go lets go")
	for code: Key in [KEY_SPACE, KEY_ESCAPE]:
		var key := InputEventKey.new()
		key.physical_keycode = code
		key.keycode = code
		key.pressed = true
		root.push_input(key)
		await frames(2)
		if code == KEY_SPACE:
			check(view.sim.monitor_up, "Space raises the cameras")
			click = click.duplicate()
			click.position = BarnView.cam_key("7").get_center()
			click.pressed = true
			root.push_input(click, true)
			check(view.sim.cam == "7", "clicking the map changes camera")
	check(view.paused and view.pause_menu.visible, "Esc pauses and stays paused")
