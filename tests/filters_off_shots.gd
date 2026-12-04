extends SceneTree
## The desk and a camera with the CCTV and VHS filters off, without touching the save:
## godot --path . -s tests/filters_off_shots.gd -- <output folder>

func _initialize() -> void:
	_run()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var main: Control = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main._set_window(false)
	for i in 20:
		await process_frame
	Settings.cctv = false
	Settings.vhs = false
	main.start_night(2)
	var view: NightView = main._screen
	view.notice_seen.disconnect(SaveData.see_notice)
	await process_frame
	view.set_process(false)
	view._camcorder.advance(0.1)
	view.sim.pan = -0.3
	await _snap(out, "off_booth", view)
	view.toggle_monitor()
	view.look_at_cam("1B")
	view._static_time = 0.0
	await _snap(out, "off_cam_1B", view)
	quit()


func _snap(out: String, shot: String, view: Control) -> void:
	view.queue_redraw()
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
