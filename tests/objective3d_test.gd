extends SceneTree
## The 3D Stock the Pantry: walking, doors, crates, Wallace, the clock and the note.
## godot --path . -s tests/pantry3d_test.gd -- <output folder>
## Uses a save file of its own; the player's real save is not touched.

var out := ""
var results := {}
const SAVE := "user://pantry3d_test_save.json"


func _initialize() -> void:
	_run()


func fresh() -> Objective3D:
	var view := Objective3D.new()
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
func stand(view: Objective3D, at: Vector3, look_at: Vector3) -> void:
	view._body.global_position = view._room_node(view.room).global_position + at
	var d := look_at - at
	view._body.rotation.y = atan2(-d.x, -d.z)
	view._camera.rotation.x = atan2(d.y - Objective3D.EYE, Vector2(d.x, d.z).length()) if d.y > 0.0 else -0.25


func _run() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.remove_absolute(SAVE)
	root.size = Vector2i(1280, 720)
	var view := fresh()
	await process_frame
	results["starts in the West Hall, with the whole studio there and five rooms open"] = view.room == "4A" and view.rooms.size() == 13 and view.room_list().size() == 5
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

	# The booth door is locked: walking into it stops you, and you can always walk away.
	view._place_wallace("", Vector3.ZERO) # Out of the way: these checks are about walking.
	view.wallace["next"] = 99999.0
	var start_spot := view._local_player()
	var booth_door: Dictionary = view._door_to("4A", "4B")
	view._body.global_position = view._room_node("4A").global_position + booth_door["at"] + booth_door["normal"] * 1.05
	view._body.rotation.y = PI - 0.4 # Back into it at a slant, a step at a time as in play.
	for i in 180:
		await physics_frame
		view.tick(1.0 / 60.0, Vector2(0, 1))
	view.use()
	results["the booth door is shut, and says why"] = view.room == "4A" and view.caption == "Not until the job is done."
	var at_door := view._local_player()
	for i in 40:
		await physics_frame
		view.tick(1.0 / 60.0, Vector2(0, -1))
	results["and you can walk away from it"] = view._flat(view._local_player() - at_door) > 0.8
	var wedged := []
	for id: String in view.room_list():
		view._enter(id, view.rooms[id]["doors"][0])
		view._cut = 0.0
		var door_at: Dictionary = view.rooms[id]["doors"][0]
		view._body.rotation.y = atan2(door_at["normal"].x, door_at["normal"].z) # Back towards the door.
		for i in 120:
			await physics_frame
			view.tick(1.0 / 60.0, Vector2(0, 1), true)
		var there := view._local_player()
		for i in 40:
			await physics_frame
			view.tick(1.0 / 60.0, Vector2(0, -1))
		if view.room == id and view._flat(view._local_player() - there) < 0.8:
			wedged.append(id)
	results["no doorway wedges you: %s" % [wedged]] = wedged.is_empty()
	view._enter("4A", view._door_to("4A", "4B"))
	view._cut = 0.0
	view._body.global_position = view._room_node("4A").global_position + start_spot
	view._body.rotation.y = 0.0

	# Doors.
	var door: Dictionary = view._door_to("4A", "2")
	stand(view, door["at"] + door["normal"] * 0.8, door["at"])
	for i in 90:
		await physics_frame
		view.tick(1.0 / 60.0, Vector2(0, 1))
	results["walking through the side doorway, you are in the Prop Store"] = view.room == "2"
	view._cut = 0.0
	var booth: Dictionary = view._door_to("4A", "4B")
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
	for i in 55:
		view.tick(1.0 / 30.0)
	results["under three seconds in the light, he stays"] = view.wallace["room"] == "1B"
	var dark_as_he_went := false
	for i in 75:
		view.tick(1.0 / 30.0)
		if view.wallace["room"] != "1B":
			dark_as_he_went = not view._torch.visible and view._blink >= 0.85
			break
	results["by five seconds in the light, he leaves the room"] = view.wallace["room"] != "1B" and not view.over
	results["and the flashlight dies as he goes"] = dark_as_he_went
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

	# Pitch black, and whenever he moves the flashlight dies for a moment.
	view = fresh()
	await process_frame
	results["nothing lights the rooms but the flashlight"] = view._env.ambient_light_energy == 0.0
	view.toggle_light()
	me = view._local_player()
	var behind := view._body.global_transform.basis.z
	view._place_wallace(view.room, me + behind * 5.0)
	var was: Vector3 = view.wallace["at"]
	view.wallace["next"] = 0.0
	view.tick(0.05)
	results["when Wallace moves, the flashlight goes out"] = view.wallace["at"] != was and not view._torch.visible and not view._spill.visible
	for i in 45:
		view.tick(1.0 / 30.0)
	results["and comes back on by itself"] = view.light_on and view._torch.visible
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
