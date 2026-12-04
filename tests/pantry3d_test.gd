extends SceneTree
## The 3D Stock the Pantry: walking, doors, crates, Wallace, the clock and the note.
## godot --path . -s tests/pantry3d_test.gd -- <output folder>
## Uses a save file of its own; the player's real save is not touched.

var out := ""
var results := {}
const SAVE := "user://pantry3d_test_save.json"


func _initialize() -> void:
	_run()


func fresh() -> Pantry3D:
	var view := Pantry3D.new()
	view.save_path = SAVE
	root.add_child(view)
	view.wallace["next"] = 999.0 # Hold him still unless a check wants him.
	# Give the cursor back at once, so moving the real mouse during the run changes nothing.
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return view


func _snap(shot: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))


## Stand at a point of the current room, looking towards another.
func stand(view: Pantry3D, at: Vector3, look_at: Vector3) -> void:
	view._body.global_position = view._room_node(view.room).global_position + at
	var d := look_at - at
	view._body.rotation.y = atan2(-d.x, -d.z)
	view._camera.rotation.x = atan2(d.y - Pantry3D.EYE, Vector2(d.x, d.z).length()) if d.y > 0.0 else -0.25


func _run() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.remove_absolute(SAVE)
	root.size = Vector2i(1280, 720)
	var view := fresh()
	await process_frame
	results["starts in the West Hall"] = view.room == "4A" and view.rooms.size() == 5
	results["three crates in the Prop Store"] = view.crates.size() == 3 \
			and view.crates.all(func(c: Dictionary) -> bool: return c["room"] == "2")
	results["six minutes on the clock"] = view.time_left() > 359.0 and view.time_left() <= 360.0
	# Real mouse input, through the window as the player sends it.
	var turned := view._body.rotation.y
	var pitched := view._camera.rotation.x
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var look := InputEventMouseMotion.new()
	look.relative = Vector2(120, 40)
	look.position = Vector2(640, 360)
	root.push_input(look)
	await process_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	results["moving the mouse turns and tilts the view"] = view._body.rotation.y < turned - 0.05 \
			and view._camera.rotation.x < pitched - 0.02
	view._body.rotation.y = turned
	view._camera.rotation.x = pitched
	view.toggle_light()
	await _snap("p3d_hall")
	var start: Vector3 = view._body.global_position
	for i in 30:
		view.tick(1.0 / 30.0, Vector2(0, 1))
	results["W walks forward"] = view._body.global_position.distance_to(start) > 1.0
	results["walking makes noise"] = view.noise > 0.05

	# Doors.
	var door: Dictionary = view._door_to("4A", "2")
	stand(view, door["at"] + door["normal"] * 0.5, door["at"])
	view.tick(0.05, Vector2(0, 1))
	results["walking into the side door goes to the Prop Store"] = view.room == "2"
	view._cut = 0.0
	var booth: Dictionary = view._door_to("4A", "B")
	results["the booth door is locked"] = booth["locked"]

	# Crates.
	var crate: Node3D = view.crates[0]["node"]
	var spot: Vector3 = crate.global_position - view._room_node("2").global_position
	stand(view, spot + Vector3(0, 0, 1.1), spot + Vector3(0, 0.25, 0))
	for i in 3:
		await process_frame
	await _snap("p3d_store")
	results["looking at a crate shows it"] = view.looking_at() == crate
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = Vector2(640, 360)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	root.push_input(click)
	await process_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	results["E picks it up"] = view.carrying == 0
	view.use()
	results["it can only go to the Pantry"] = view.carrying == 0 and view.placed == 0
	view.pick_up(1)
	results["only one at a time"] = view.carrying == 0
	view._enter("P", view._door_to("P", "6"))
	view.use()
	results["shelved in the Pantry"] = view.placed == 1 and view.carrying == -1
	view.pick_up(1)
	view.shelve()
	view.pick_up(2)
	view.shelve()
	results["three shelved wins"] = view.over and view._survived
	view.queue_free()

	# Wallace: unlit and close, he takes you.
	view = fresh()
	await process_frame
	var me := view._local_player()
	view._place_wallace(view.room, me + Vector3(0, 0, -1.0))
	for i in 50:
		view.tick(1.0 / 30.0)
	results["close and unlit, Wallace gets you"] = view.over and not view._survived and not view._jumpscare.is_empty()
	view.queue_free()

	# Wallace: held in the light, he cannot come closer, then leaves.
	view = fresh()
	await process_frame
	view._enter("1B", view._door_to("1B", "4A"))
	me = view._local_player()
	var ahead := -view._body.global_transform.basis.z
	view._place_wallace("1B", me + ahead * 4.0, me)
	view._camera.rotation.x = 0.05
	view.toggle_light()
	for i in 3:
		await process_frame
	await _snap("p3d_wallace_lit")
	results["Wallace can be seen in the light"] = view.wallace_lit()
	var where: Vector3 = view.wallace["at"]
	view.wallace["next"] = 0.0
	for i in 30:
		view.tick(1.0 / 30.0)
	results["lit, he does not move"] = view.wallace["at"] == where and view.wallace["room"] == "1B"
	for i in 90:
		view.tick(1.0 / 30.0)
	results["held in the light, he leaves the room"] = view.wallace["room"] != "1B" and not view.over
	view.toggle_light()
	view.wallace["next"] = 0.0
	view._settle = 0.0
	view.noise = 1.0
	var came := false
	for i in 120:
		view.noise = 1.0 # Keep making a racket: the check is that noise draws him, not luck.
		view.tick(0.5)
		if view.wallace["room"] == view.room:
			came = true
			break
	results["noise brings him into your room"] = came
	if came:
		results["he comes in out of sight"] = not view.wallace_lit() and view._flat(view.wallace["at"] - view._local_player()) > 1.4
	view.queue_free()

	# Next door: his breathing comes through the doorway.
	view = fresh()
	await process_frame
	view._place_wallace("2", view.rooms["2"]["spots"][0])
	view.tick(0.05)
	var through: Dictionary = view._door_to("4A", "2")
	results["breathing comes from the doorway to his room"] = view._breath.playing \
			and view._breath.global_position.distance_to(view._room_node("4A").global_position + through["at"]) < 1.6
	view._place_wallace("P", view.rooms["P"]["spots"][0])
	view.tick(0.05)
	results["two rooms away he cannot be heard"] = not view._breath.playing
	view.queue_free()

	# The clock and the note.
	view = fresh()
	await process_frame
	view.time = 359.95
	view.tick(0.1)
	results["at six minutes the lights come on and you fail"] = view._lit_up and view.over and not view._survived
	await _snap("p3d_lights")
	view.queue_free()
	view = fresh()
	await process_frame
	results["the note is in one of the rooms"] = view.memo_room in ["2", "6", "P"]
	view._enter(view.memo_room, view.rooms[view.memo_room]["doors"][0])
	view.read_memo()
	results["too dark to read without the light"] = view.memo_text == ""
	view.toggle_light()
	view.read_memo()
	results["with the light it is read and kept"] = view.memo_text != "" and 1 in SaveData.load_all(SAVE)["memos"]
	view.queue_free()

	DirAccess.remove_absolute(SAVE)
	var failures := 0
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d pantry 3D checks, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
