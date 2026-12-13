extends SceneTree
## xvfb-run -a godot --path . -s tests/alley_roam/area_shots.gd -- <folder> [look level]
## Saves day.png and night.png: the same seven places, 640x360 each, two across. Night is walked up to with the flashlight.
## [name, sketch px, yaw degrees (0 north, -90 east, 90 west, 180 south)]
const SPOTS := [
	["carpet hall", Vector2(250, 95), -90.0], ["arcade", Vector2(200, 190), -90.0],
	["stone hall", Vector2(576, 395), 0.0], ["kitchen", Vector2(350, 330), -90.0],
	["breakroom", Vector2(545, 200), -90.0], ["lanes", Vector2(850, 280), -90.0],
	["guard post", Vector2(590, 486), 0.0], ["maintenance", Vector2(350, 200), -90.0],
]


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 1:
		Settings.look_test = int(a[1])
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	roam.figures.visible = false
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	roam.set_view("walk")
	for night in [false, true]:
		roam.set_night(night)
		var sheet := Image.create(1280, 1440, false, Image.FORMAT_RGB8)
		for i in SPOTS.size():
			var s: Array = SPOTS[i]
			roam.player.position = roam.at(s[1], 0.02)
			roam.player.velocity = Vector3.ZERO
			roam.player.rotation = Vector3(0, deg_to_rad(s[2]), 0)
			roam.head.rotation = Vector3.ZERO
			roam.head.make_current()
			for f in 40:
				await process_frame
			await RenderingServer.frame_post_draw
			var im := root.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			im.save_png("%s/%s_%s.png" % [a[0], "night" if night else "day", String(s[0]).replace(" ", "_")])
			im.resize(640, 360, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(im, Rect2i(0, 0, 640, 360), Vector2i((i % 2) * 640, (i / 2) * 360))
		sheet.save_png("%s/%s.png" % [a[0], "night" if night else "day"])
	quit()
