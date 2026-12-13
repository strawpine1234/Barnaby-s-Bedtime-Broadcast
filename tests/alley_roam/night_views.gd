extends SceneTree
## xvfb-run -a godot --path . -s tests/alley_roam/night_views.gd -- <folder> <look level>
## Night: the guard post looked round (flashlight on and off), some cameras (with their beam), and the flashlight walked
## to four places. Saves <folder>/<name>.png at full size.
const OFFICE := [["office_north", 0.0, true], ["office_west", 90.0, true], ["office_east", -90.0, true],
		["office_south", 180.0, true], ["office_north_dark", 0.0, false], ["office_west_dark", 90.0, false]]
const CAMS := ["1", "5", "6", "9", "10", "12"]
const WALKS := [["torch_carpet_hall", Vector2(250, 95), -90.0], ["torch_arcade", Vector2(200, 190), -90.0],
		["torch_kitchen", Vector2(350, 330), -90.0], ["torch_lanes", Vector2(850, 280), -90.0]]


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	Settings.look_test = int(a[1])
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	roam.figures.visible = false
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	roam.set_night(true)
	roam.set_view("walk")
	for o: Array in OFFICE:
		roam.torch_on = o[2]
		roam.set_night(true)
		roam.go_to_post()
		roam.player.rotation.y = deg_to_rad(o[1])
		roam.head.make_current()
		await _save(a[0], o[0])
	roam.torch_on = true
	roam.set_night(true)
	for w: Array in WALKS:
		roam.player.position = roam.at(w[1], 0.02)
		roam.player.rotation = Vector3(0, deg_to_rad(w[2]), 0)
		roam.head.rotation = Vector3.ZERO
		roam.head.make_current()
		await _save(a[0], w[0])
	for c: String in CAMS:
		roam.show_cam(c)
		await _save(a[0], "cam_" + c)
	quit()


func _save(folder: String, name: String) -> void:
	for f in 40:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.save_png("%s/%s.png" % [folder, name])
