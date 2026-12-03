extends SceneTree
## Saves screenshots of key desk states: godot --path . -s tests/shots.gd -- <output folder>

func _initialize() -> void:
	_run()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main._set_window(false) # The saved setting may be fullscreen; positions here are 1280x720.
	for i in 20:
		await process_frame
	main._screen.clock = 5.0
	await _snap(out, "title")
	main.start_night(3)
	var view: NightView = main._screen
	view.notice_seen.disconnect(SaveData.see_notice) # Leave the player's save alone.
	await process_frame
	view.sim.pos["odette"] = "LD"
	view.sim.toggle_light("L")
	view.set_process(false)
	view.sim.pan = -1.0
	await _snap(out, "booth_odette", view)
	view.sim.understudy_state = "booth"
	view.sim.pan = 1.0
	await _snap(out, "booth_understudy", view)
	view.sim.understudy_state = "none"
	view.toggle_monitor()
	view._static_time = 0.0
	await _snap(out, "cam_1A", view)
	view.look_at_cam("3")
	view._static_time = 0.0
	await _snap(out, "cam_3", view)
	view._on_twitched("pippin", "3")
	view._twitch_time *= 0.4
	await _snap(out, "cam_twitch", view)
	view._twitch_time = 0.0
	for shot: Array in [["7B", "barnaby"], ["4B", "odette"], ["1B", "wallace"]]:
		view.sim.pos[shot[1]] = shot[0]
		view.look_at_cam(shot[0])
		view._static_time = 0.0
		await _snap(out, "cam_" + shot[0], view)
	view.sim.understudy_state = "cam"
	view.look_at_cam("5")
	view._static_time = 0.0
	await _snap(out, "cam_5", view)
	NightView.always_poster = true
	view.knows_notice = false
	view.look_at_cam("4A")
	view._static_time = 0.0
	view._call_time = 35.0
	await _snap(out, "cam_notice", view)
	view.look_at_cam("7A")
	view.poster = "news"
	view._static_time = 0.0
	await _snap(out, "cam_news", view)
	NightView.always_poster = false
	view.toggle_monitor()
	await _snap(out, "booth_call", view)
	view._on_died("barnaby")
	view._end_time -= 0.5
	await _snap(out, "jumpscare", view)
	quit()


func _snap(out: String, shot: String, view: Control = null) -> void:
	if view != null:
		view.queue_redraw()
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
