extends SceneTree
## Real clicks and screenshots of an objective:
## godot --path . -s tests/objective_click_test.gd -- <output folder>

var view: ObjectiveView
var out := ""
var results := {}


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


func _key(code: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	root.push_input(event)
	await process_frame


func _snap(shot: String) -> void:
	view.queue_redraw()
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))


func _start(number: int) -> void:
	if view != null:
		view.queue_free()
	view = ObjectiveView.new()
	view.save_path = "user://test_click_save.json"
	view.sim.rng.seed = 5
	view.sim.start(number)
	view.sim.awake = []
	root.add_child(view)
	view.set_process(false)
	await process_frame


func _run() -> void:
	out = OS.get_cmdline_user_args()[0]
	await process_frame
	await _start(1)
	await _snap("roam_6am")
	view.advance(2.3)
	results["flashlight starts off"] = not view.sim.light_on
	await _snap("roam_dark")
	await _key(KEY_F)
	results["F turns the flashlight on"] = view.sim.light_on
	view._aim = Vector2(560, 420)
	await _snap("roam_booth")
	view.intro = 60.0
	view._caption_time = 0.0
	await _snap("roam_exits")
	await _click(view._buttons[0][0].get_center())
	results["clicking a door walks"] = view.sim.moving_to == "4B"
	view.advance(3.0)
	results["and arrives"] = view.sim.room == "4B"
	view.sim.room = "2"
	view.pan = -0.2
	await _snap("roam_crates")
	await _click(view._item_click(view.sim.items["crate1"]).get_center())
	results["clicking a crate picks it up"] = view.sim.bag.size() == 1
	view.sim.room = "P"
	await _snap("roam_pantry")
	for button: Array in view._buttons.duplicate():
		if button[0].position.x == 960:
			await _click(button[0].get_center())
	results["shelving a crate"] = view.sim.placed == 1
	view.sim.room = view.sim.memo_room
	view.pan = 0.0
	view.pan = clampf((view.spots[view.sim.room]["memo"][0] - 640.0) / 640.0 * 2.0 - 1.0, -1, 1)
	view._aim = view._memo_rect().get_center()
	await _snap("roam_memo_wall")
	await _click(view._memo_rect().get_center())
	results["reading a memo"] = view.memo_text != ""
	await _snap("roam_memo")
	view.memo_text = ""
	view.sim.room = "6"
	view.sim.at = {"wallace": "6"}
	view.sim._here = {"wallace": 0.0}
	view.pan = 0.0
	view._aim = Vector2(690, 250)
	await _snap("roam_wallace")
	await _key(KEY_E)
	results["E hides"] = view.sim.hidden
	await _snap("roam_hidden")
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(640, 300)
	root.push_input(press)
	await process_frame
	results["holding the mouse holds your breath"] = view.sim.holding
	await _start(4)
	view.intro = 60.0
	view.sim.awake = ["understudy"]
	view.sim.at = {"understudy": "5"}
	view.sim._here = {"understudy": 0.0}
	view.sim.room = "5"
	view.sim.light_on = true
	view._aim = Vector2(560, 300)
	await _snap("roam_forms")
	for where: Array in [["1A", "odette"], ["4A", "barnaby"], ["7A", "barnaby"], ["3", "pippin"], ["G", ""]]:
		view.sim.room = where[0]
		view.sim.at = {where[1]: where[0]} if where[1] != "" else {}
		view.sim.barnaby_near = where[0] == "7A"
		view._aim = Vector2(640, 300)
		await _snap("roam_%s" % where[0])
	view._on_died("pippin")
	view._end_time -= 0.5
	await _snap("roam_scare")
	DirAccess.remove_absolute("user://test_click_save.json")
	var failures := 0
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d objective clicks, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
