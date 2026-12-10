extends SceneTree
## godot --headless --path . -s tests/alley_roam/walk_check.gd
## Checks every spot can be walked to from the guard's chair. With a window and "-- <folder>" it saves pictures.

const CELL := 0.15


func _init() -> void:
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	for i in 10:
		await physics_frame
	var failures := 0
	var reached := _flood(roam)
	for spot: String in roam.SPOTS:
		# The tunnel is under the floor and the two stages and doghouse bed are not walking spots.
		if spot in ["H4", "STAGE", "PERCH", "KENNEL"]:
			continue
		var target: Vector3 = roam.at(roam.SPOTS[spot][0])
		var near := false
		for cell: Vector2i in reached:
			if Vector2(cell.x * CELL, cell.y * CELL).distance_to(Vector2(target.x, target.z)) < 0.5:
				near = true
				break
		if not near:
			failures += 1
			print("FAIL: cannot walk to ", spot)
	# Standing still at the chair, you stay on the floor.
	if absf(roam.player.position.y) > 0.1:
		failures += 1
		print("FAIL: the player is not standing on the floor, y = ", roam.player.position.y)
	# A running jump from the front gets you over the rental counter.
	roam.player.position = roam.at(Vector2(700, 428), 0.02)
	for i in 20:
		await physics_frame
	_key(KEY_W, true)
	_key(KEY_SPACE, true)
	for i in 70:
		await physics_frame
	_key(KEY_W, false)
	_key(KEY_SPACE, false)
	if roam.area() != "Shoe & ball rental":
		failures += 1
		print("FAIL: cannot jump the rental counter, ended in ", roam.area())
	# Holding E at the handle drops the slab; letting go lifts it.
	roam.go_to_post()
	roam.player.position = roam.at(roam.SLAB_AT, 0.02)
	_key(KEY_E, true)
	for i in 150: # It shuts in about two seconds now.
		await physics_frame
	if roam.slab_pos < 0.99:
		failures += 1
		print("FAIL: the slab did not drop")
	_key(KEY_E, false)
	for i in 120:
		await physics_frame
	if roam.slab_pos > 0.01:
		failures += 1
		print("FAIL: the slab did not lift")
	roam.go_to_post()
	for i in 20:
		await physics_frame
	print("%d places reached, %d failures" % [reached.size(), failures])

	var args := OS.get_cmdline_user_args()
	if args.size() > 0 and DisplayServer.get_name() != "headless":
		var out: String = args[0]
		await _snap(out.path_join("roam_chair.png"))
		roam.player.position = roam.at(Vector2(581, 395))
		for i in 20:
			await physics_frame
		await _snap(out.path_join("roam_hall.png"))
		roam.player.position = roam.at(Vector2(760, 130))
		roam.player.rotation.y = deg_to_rad(-120)
		for i in 20:
			await physics_frame
		await _snap(out.path_join("roam_lanes.png"))
		roam.set_view("map")
		await _snap(out.path_join("roam_map.png"))
		roam.show_cam("7")
		await _snap(out.path_join("roam_cam7.png"))
	roam.free()
	quit(1 if failures > 0 else 0)


func _key(code: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = down
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _snap(path: String) -> void:
	for i in 15:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


## Every floor cell a standing body can get to, ignoring anything low enough to step or jump onto (0.34 m).
func _flood(roam: Node3D) -> Dictionary:
	var space: PhysicsDirectSpaceState3D = roam.get_world_3d().direct_space_state
	var body := CapsuleShape3D.new()
	body.radius = 0.25
	body.height = 1.3
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = body
	query.exclude = [roam.player.get_rid()]
	var start: Vector3 = roam.at(roam.START)
	var first := Vector2i(roundi(start.x / CELL), roundi(start.z / CELL))
	var seen := {first: true}
	var queue: Array[Vector2i] = [first]
	while not queue.is_empty():
		var c: Vector2i = queue.pop_back()
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n := c + d
			if seen.has(n) or absf(n.x * CELL) > 28.0 or absf(n.y * CELL) > 8.6:
				continue
			query.transform = Transform3D(Basis(), Vector3(n.x * CELL, 0.35 + body.height / 2, n.y * CELL))
			if space.intersect_shape(query, 1).is_empty():
				seen[n] = true
				queue.append(n)
	return seen
