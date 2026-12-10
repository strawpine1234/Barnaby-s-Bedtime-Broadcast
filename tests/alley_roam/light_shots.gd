extends SceneTree
## godot --path . --screen 1 -s tests/alley_roam/light_shots.gd -- <folder>
## Needs a window. Saves sheet_lit.png and sheet_flat.png (six views each) and cams.png (the 14 cameras), and
## prints the frame rate of the slowest view. sheet_night.png is the six views in night mode,
## sheet_torch.png the same walked up to with the flashlight.

## [from, to, eye height, aim height] in sketch pixels and metres.
const VIEWS := [
	[Vector2(765, 425), Vector2(900, 210), 1.7, 0.7], [Vector2(965, 190), Vector2(1250, 330), 1.8, 0.4],
	[Vector2(262, 300), Vector2(168, 130), 1.6, 0.9], [Vector2(405, 538), Vector2(440, 412), 1.6, 1.3],
	[Vector2(526, 400), Vector2(390, 300), 1.7, 0.9], [Vector2(590, 486), Vector2(584, 405), 1.55, 1.35],
]


func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	roam.figures.visible = false
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var eye := Camera3D.new()
	eye.fov = 70
	eye.near = 0.05
	eye.cull_mask &= ~2
	roam.add_child(eye)
	var worst := 100000.0
	for lit: bool in [true, false]:
		roam.set_lit(lit)
		var sheet := Image.create(1920, 1620, false, Image.FORMAT_RGB8)
		for i in VIEWS.size():
			var v: Array = VIEWS[i]
			eye.look_at_from_position(roam.at(v[0], v[2]), roam.at(v[1], v[3]))
			eye.make_current()
			var shot: Image = await _picture(40)
			if lit:
				var t := Time.get_ticks_usec()
				for f in 90:
					await process_frame
				worst = minf(worst, 90.0 / ((Time.get_ticks_usec() - t) / 1000000.0))
			shot.resize(960, 540, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(shot, Rect2i(0, 0, 960, 540), Vector2i((i % 2) * 960, (i / 2) * 540))
		sheet.save_png(out + ("/sheet_lit.png" if lit else "/sheet_flat.png"))
	roam.set_night(true)
	var dark := Image.create(1920, 1620, false, Image.FORMAT_RGB8)
	for i in VIEWS.size():
		var v: Array = VIEWS[i]
		eye.look_at_from_position(roam.at(v[0], v[2]), roam.at(v[1], v[3]))
		eye.make_current()
		var shot: Image = await _picture(40)
		shot.resize(960, 540, Image.INTERPOLATE_LANCZOS)
		dark.blit_rect(shot, Rect2i(0, 0, 960, 540), Vector2i((i % 2) * 960, (i / 2) * 540))
	dark.save_png(out + "/sheet_night.png")
	var held := Image.create(1920, 1620, false, Image.FORMAT_RGB8)
	roam.set_view("walk")
	for i in VIEWS.size():
		var v: Array = VIEWS[i]
		var from: Vector3 = roam.at(v[0], 0.02)
		var look: Vector3 = roam.at(v[1], v[3]) - roam.at(v[0], 1.57)
		roam.player.position = from
		roam.player.velocity = Vector3.ZERO
		roam.player.rotation.y = atan2(-look.x, -look.z)
		roam.head.rotation.x = atan2(look.y, Vector2(look.x, look.z).length())
		roam.head.make_current()
		var shot: Image = await _picture(40)
		shot.resize(960, 540, Image.INTERPOLATE_LANCZOS)
		held.blit_rect(shot, Rect2i(0, 0, 960, 540), Vector2i((i % 2) * 960, (i / 2) * 540))
	held.save_png(out + "/sheet_torch.png")
	print("flashlight on while walking: ", roam.torch.visible)
	roam.show_cam("1")
	print("flashlight on in camera view: ", roam.torch.visible)
	var night_grid := Image.create(2560, 1440, false, Image.FORMAT_RGB8)
	for n in 14:
		roam.show_cam(str(n + 1))
		var shot: Image = await _picture(20)
		shot.resize(640, 360, Image.INTERPOLATE_LANCZOS)
		night_grid.blit_rect(shot, Rect2i(0, 0, 640, 360), Vector2i((n % 4) * 640, (n / 4) * 360))
	night_grid.save_png(out + "/cams_night.png")
	roam.set_night(false)
	var grid := Image.create(2560, 1440, false, Image.FORMAT_RGB8)
	for n in 14:
		roam.show_cam(str(n + 1))
		var shot: Image = await _picture(20)
		shot.resize(640, 360, Image.INTERPOLATE_LANCZOS)
		grid.blit_rect(shot, Rect2i(0, 0, 640, 360), Vector2i((n % 4) * 640, (n / 4) * 360))
	grid.save_png(out + "/cams.png")
	print("slowest view: %d frames a second at %s" % [int(worst), str(root.size)])
	quit()


func _picture(wait: int) -> Image:
	for f in wait:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im
