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
	view.open_booth = false # These checks start in the West Hall with the booth shut.
	root.add_child(view)
	view.wallace["still"] = true # Hold him still unless a check wants him.
	# Give the cursor back at once, so moving the real mouse during the run changes nothing.
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return view


func _snap(shot: String) -> void:
	for i in 4:
		await process_frame
	await TestWindow.snap(self, out.path_join(shot + ".png"))


## Stand at a point of the current room, looking towards another.
func stand(view: Objective3D, at: Vector3, look_at: Vector3) -> void:
	view._body.global_position = view._room_node(view.room).global_position + at
	var d := look_at - at
	view._body.rotation.y = atan2(-d.x, -d.z)
	view._camera.rotation.x = atan2(d.y - Objective3D.EYE, Vector2(d.x, d.z).length()) if d.y > 0.0 else -0.25


func _run() -> void:
	TestWindow.fit(root)
	out = OS.get_cmdline_user_args()[0]
	DirAccess.remove_absolute(SAVE)
	root.size = Vector2i(1280, 720)
	var view := fresh()
	await process_frame
	results["starts in the West Hall, with the whole studio there and five rooms open"] = view.room == "4A" and view.rooms.size() == 14 and view.room_list().size() == 5
	var booth_view := Objective3D.new()
	booth_view.save_path = SAVE
	root.add_child(booth_view)
	await process_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	results["job 1 starts in the Control Booth, its corridor open, a sticky note on the desk"] = booth_view.room == "B" 			and booth_view.room_list().size() == 7 and not booth_view._door_to("4A", "4B")["locked"] 			and booth_view.rooms["B"]["node"].get_children().any(func(c: Node) -> bool: return c.has_meta("afternote"))
	booth_view.free()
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
	results["walking does not tire you"] = view.stamina == 1.0
	var walked := view._body.global_position.distance_to(start)
	start = view._body.global_position
	view._body.rotation.y += PI # Back the way you came, with room to run.
	for i in 15: # Half a second: not as far as the booth door behind you.
		view.tick(1.0 / 30.0, Vector2(0, 1), false, true)
	var ran := view._body.global_position.distance_to(start)
	results["Shift runs, faster than walking (%.2f m in half the time %.2f m took)" % [ran, walked]] = ran > walked * 0.5 * 1.4
	results["running uses stamina up"] = view.stamina < 0.95 and view.stamina > 0.85
	view.stamina = 0.005
	view.tick(1.0 / 30.0, Vector2(0, 1), false, true)
	results["run it dry and you are winded"] = view.winded and view.stamina == 0.0
	start = view._body.global_position
	view._body.rotation.y += PI
	for i in 30:
		view.tick(1.0 / 30.0, Vector2(0, 1), false, true)
	results["winded, Shift only walks"] = view._body.global_position.distance_to(start) < walked * 1.1
	for i in 90:
		view.tick(1.0 / 30.0)
	results["standing, the breath comes back"] = not view.winded and view.stamina > Objective3D.WINDED_UNTIL
	view.stamina = 1.0

	# The booth door is locked: walking into it stops you, and you can always walk away.
	view._place_wallace("", Vector3.ZERO) # Out of the way: these checks are about walking.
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

	# Wallace: close, lit or not, he takes you.
	view = fresh()
	await process_frame
	var me := view._local_player()
	view.toggle_light()
	view._place_wallace(view.room, me + Vector3(0, 0, -1.0))
	for i in 50:
		view.tick(1.0 / 30.0)
	results["close, lit or not, Wallace gets you"] = view.over and not view._survived and not view._jumpscare.is_empty()
	view.queue_free()

	# Wallace shambles after you, slowly, all the time: lit, watched, through doorways.
	view = fresh()
	await process_frame
	view._enter("1B", view._door_to("1B", "4A"))
	me = view._local_player()
	var ahead := -view._body.global_transform.basis.z
	view._place_wallace("1B", me + ahead * 5.0, me)
	view._camera.rotation.x = 0.05
	view.toggle_light()
	for i in 3:
		await process_frame
	await _snap("p3d_wallace_lit")
	results["Wallace can be seen in the light"] = view.wallace_lit()
	view.wallace["still"] = false
	var far: float = view._flat(view.wallace["at"] - me)
	var biggest := 0.0
	var blinked := false
	var was: Vector3 = view._wallace.global_position
	for i in 90:
		view.tick(1.0 / 30.0)
		biggest = maxf(biggest, view._flat(view._wallace.global_position - was))
		was = view._wallace.global_position
		blinked = blinked or view._blink > 0.0
	var nearer: float = view._flat(view.wallace["at"] - me)
	results["in the light and watched, he still comes, slowly (%.2f m in 3 s)" % (far - nearer)] = 			far - nearer > 0.6 and far - nearer < Objective3D.WALLACE_SPEED * 3.0 * 1.6 and not view.over
	results["he walks, never jumps (%.3f m in a frame)" % biggest] = biggest < Objective3D.WALLACE_SPEED * 1.7 / 30.0
	results["and the flashlight never dies for him"] = not blinked and view._torch.visible
	var legs: Dictionary = view.wallace["joints"]
	results["his legs are jointed"] = legs.has("leg_l") and legs.has("leg_r")
	view.queue_free()

	# Let him watch you for four seconds and he digs in his belly and throws.
	view = fresh()
	await process_frame
	view._enter("1B", view._door_to("1B", "4A"))
	me = view._local_player()
	var open_floor := Objective3D.b2g(0.6, 5.2) # Clear of the chairs, about 6 m from you.
	view._place_wallace("1B", open_floor, me)
	var wp := view._room_node("1B").global_position + open_floor
	results["(he stands on open floor, %.1f m from you)" % view._flat(open_floor - me)] = view._floor.open(Vector2(wp.x, wp.z))
	view.wallace["still"] = false
	var started := -1.0
	for i in 150:
		view.tick(1.0 / 30.0)
		if view.wallace["throw"] >= 0.0:
			started = (i + 1) / 30.0
			break
	results["seen for 4 s, in the dark, he starts to throw (%.2f s)" % started] = started >= 3.95 and started < 4.1
	var stood: Vector3 = view._wallace.global_position
	var into := INF
	var in_hand := false
	var joints: Dictionary = view.wallace["joints"]
	var belly: Vector3
	for i in 63: # To the moment it leaves his hand.
		view.tick(1.0 / 30.0)
		var t: float = view.wallace["throw"]
		belly = (joints["body"] as Node3D).global_transform * Vector3(0.24, 0.8, 0.42)
		var hand: Vector3 = (joints["fore_r"] as Node3D).global_transform * Objective3D.CHUNK_HAND
		if t > 0.6 and t < 1.2:
			into = minf(into, hand.distance_to(belly))
		if t > 1.35 and t < 2.0:
			in_hand = in_hand or view.wallace["held"] != null
	results["his hand goes into the split in his belly (%.2f m)" % into] = into < 0.15
	results["and comes out holding a rotten chunk"] = in_hand
	results["he stands still to throw"] = view._flat(view._wallace.global_position - stood) < 0.05
	var flew := false
	for i in 60:
		view.tick(1.0 / 30.0)
		flew = flew or view._chunk != null
		if view.slowed > 0.0:
			break
	results["the chunk flies and hits you"] = flew and view.slowed > Objective3D.SLOW_SEC - 0.2 and not view.over
	view.wallace["still"] = true
	start = view._body.global_position
	for i in 30:
		view.tick(1.0 / 30.0, Vector2(0, -1), false, true)
	var crawled := view._body.global_position.distance_to(start)
	results["slowed, you crawl and cannot run (%.2f m in 1 s)" % crawled] = crawled < Objective3D.WALK * Objective3D.SLOWED * 1.2 			and view.stamina == 1.0
	view._body.global_position = view._room_node("1B").global_position + Objective3D.b2g(-3.3, 7.8)
	view.toggle_hide()
	results["slowed, you cannot hide"] = view.can_hide() and not view.hiding
	view.wallace["still"] = false
	view._body.global_position = view._room_node("1B").global_position + me
	was = view._wallace.global_position
	for i in 30:
		view.tick(1.0 / 30.0)
	var hurried: float = view._flat(view._wallace.global_position - was)
	results["while you are slowed he waddles faster (%.2f m in 1 s)" % hurried] = hurried > Objective3D.WALLACE_SPEED * 1.6
	view.wallace["still"] = true
	for i in 90:
		view.tick(1.0 / 30.0)
	start = view._body.global_position
	for i in 10:
		view.tick(1.0 / 30.0, Vector2(0, -1), false, true)
	results["it wears off after 4 s: you can run again"] = view.slowed == 0.0 and view.stamina < 1.0
	view._body.global_position = view._room_node("1B").global_position + Objective3D.b2g(-3.3, 7.8)
	view.toggle_hide()
	results["and hide again, where he cannot see you"] = view.hiding and not view.wallace_sees_you()
	view.queue_free()

	# From two rooms off, round the furniture and through the doorways, to you.
	view = fresh()
	await process_frame
	view._place_wallace("2", view.rooms["2"]["spots"][0])
	view.wallace["still"] = false
	view.wallace["throws"] = false # This one is about his way through the rooms.
	var rooms_on_way := ["2"]
	var squeezed := 0.0
	var clear := true
	biggest = 0.0
	was = view._wallace.global_position
	for i in 1200:
		view.tick(0.05)
		if view.over:
			break
		var w: Vector3 = view._wallace.global_position
		biggest = maxf(biggest, view._flat(w - was))
		was = w
		if i > 20 and not view._floor.open(Vector2(w.x, w.z)): # Once off the spot he was put on.
			clear = false
		if view.wallace["room"] != rooms_on_way[-1]:
			rooms_on_way.append(view.wallace["room"])
		squeezed = maxf(squeezed, view.wallace["squeeze"])
	results["from the Prop Store he walks to you and has you (%s)" % [rooms_on_way]] = 			view.over and not view._survived and rooms_on_way == ["2", "4A"]
	results["walking, never jumping (%.3f m)" % biggest] = biggest < Objective3D.WALLACE_SPEED * 1.7 * 0.05
	results["keeping clear of walls and furniture"] = clear
	results["squeezing to get through the doorway (%.2f)" % squeezed] = squeezed > 0.8
	view.queue_free()

	# Pitch black.
	view = fresh()
	await process_frame
	results["nothing lights the rooms but the flashlight"] = view._env.ambient_light_energy == 0.0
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
	results["the note is in one of the rooms"] = view.memo_room == "P"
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
