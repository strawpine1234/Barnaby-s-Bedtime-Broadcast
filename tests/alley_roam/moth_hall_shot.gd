extends SceneTree
## xvfb-run -a godot --path . -s tests/alley_roam/moth_hall_shot.gd -- <folder> [look level...]
## Day 5, down the carpet hallway from (250,95) with the moth at each of his stops (barn_day.gd MOTH_STOPS), per look level.
const STOPS := [772.0]


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var levels: Array = [0, 14]
	if a.size() > 1:
		levels = []
		for x in a.slice(1):
			levels.append(int(x))
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 10:
		await process_frame
	roam.figures.visible = false
	for layer: CanvasLayer in roam.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	roam.day_rooms = ["arcade", "ricky", "breakroom", "hallway", "office"]
	var eye := Camera3D.new()
	eye.fov = 70
	eye.near = 0.05
	eye.cull_mask &= ~2
	roam.add_child(eye)
	eye.global_position = roam.at(Vector2(250, 95), 1.55)
	eye.rotation_degrees = Vector3(0, -90, 0)
	eye.make_current()
	var moth: Node3D = AlleyWorld.moth_model()
	roam.world.add_child(moth)
	moth.rotation.y = -PI / 2.0
	for level in levels:
		Settings.look_test = level
		roam.set_lit(true)
		for x in STOPS:
			moth.position = AlleyWorld.at(Vector2(x, 112), 0.0)
			for f in 40:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/moth_L%d_x%d.png" % [a[0], level, int(x)])
	quit()
