extends SceneTree
## Jobs 2 to 6 in 3D: every room, hiding, each hunter's rules, and each job finished.
## godot --path . -s tests/jobs3d_test.gd -- <output folder>
## Uses a save file of its own; the player's real save is not touched.

var out := ""
var results := {}
const SAVE := "user://jobs3d_test_save.json"
const POSES_LATER := {"wallace": "arms", "odette": "wings", "pippin": "wave", "barnaby": "bell"}


func _initialize() -> void:
	_run()


func fresh(number: int, still := true) -> Objective3D:
	var view := Objective3D.new()
	view.number = number
	view.save_path = SAVE
	root.add_child(view)
	if still:
		for who: String in view.hunters:
			view.hunters[who]["next"] = 9999.0 # Hold them still unless a check wants them.
			view.hunters[who]["still"] = true
		view.pair_time = -9999.0
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return view


func _snap(shot: String) -> void:
	for i in 4:
		await process_frame
	await TestWindow.snap(self, out.path_join(shot + ".png"))


## Stand at a point of a room, looking towards another.
func stand(view: Objective3D, id: String, at: Vector3, look_at: Vector3) -> void:
	if view.room != id:
		view._show_room(id)
	view._body.global_position = view._room_node(id).global_position + at
	var d := look_at - at
	view._body.rotation.y = atan2(-d.x, -d.z)
	view._camera.rotation.x = atan2(d.y - Objective3D.EYE, Vector2(d.x, d.z).length())


## Put a hunter right in front of the player.
func in_front(view: Objective3D, who: String, metres: float) -> void:
	var me := view._local_player()
	var ahead := -view._body.global_transform.basis.z
	view._place(who, view.room, me + ahead * metres, me)


func ticks(view: Objective3D, seconds: float, step := 1.0 / 30.0) -> void:
	for i in int(seconds / step):
		view.tick(step)


## Stand within reach of this room's hiding place and get in.
func hide(view: Objective3D, id: String) -> void:
	if view.room != id:
		view._show_room(id)
	var spot: Array = view.rooms[id]["data"]["hide"]
	var centre := Objective3D.b2g(spot[0][0], spot[0][1])
	var best := Vector3.ZERO
	var near := INF
	for s: Vector3 in view.rooms[id]["spots"]:
		view._body.global_position = view._room_node(id).global_position + s
		if view.can_hide() and Objective3D._flat(s - centre) < near:
			near = Objective3D._flat(s - centre)
			best = s
	stand(view, id, best, centre + Vector3(0, 0.5, 0))
	view.toggle_hide()


func take_all(view: Objective3D, kind: String) -> void:
	for id: String in view.sim.items:
		var info: Dictionary = view.sim.items[id]
		if info["kind"] == kind and view.items.has(id):
			view._show_room(info["room"])
			for who: String in view.awake:
				if view.hunters[who]["room"] == view.room:
					view._place(who, "", Vector3.ZERO) # Out of the way: this check is about the items.
			view.light_on = true
			view.take(id)


func _run() -> void:
	TestWindow.fit(root)
	out = OS.get_cmdline_user_args()[0]
	DirAccess.remove_absolute(SAVE)
	root.size = Vector2i(1280, 720)
	await process_frame # Until the tree is running, a new view is not set up, so nothing could be held still.

	# --- Every room ---------------------------------------------------------
	var view := fresh(2)
	await process_frame
	results["jobs 2-6 start in the booth with every room"] = view.room == "B" and view.rooms.size() == 14
	results["the booth leads to both corners"] = not view._door_to("B", "4B")["locked"] and not view._door_to("B", "7B")["locked"]
	var unpaired := []
	for id: String in view.rooms:
		for door: Dictionary in view.rooms[id]["doors"]:
			if door["to"] != "" and view._door_to(door["to"], id).is_empty():
				unpaired.append("%s>%s" % [id, door["to"]])
	results["every door has a door back: %s" % [unpaired]] = unpaired.is_empty()
	var linked := []
	for id: String in ObjectiveData.LINKS:
		for to: String in ObjectiveData.LINKS[id]:
			if view._door_to(id, to).is_empty():
				linked.append("%s>%s" % [id, to])
	results["every link of the map is a door: %s" % [linked]] = linked.is_empty()
	results["every room has floor for the hunters"] = view.rooms.keys().all( # They never go in the Staff Room.
			func(id: String) -> bool: return id == Objective3D.STAFF or view.rooms[id]["spots"].size() >= 10)
	view.toggle_light()
	await _snap("j3d_booth")
	# Walk out of each doorway of each room and straight back: nothing wedges you.
	var wedged := []
	for id: String in view.rooms:
		for door: Dictionary in view.rooms[id]["doors"]:
			if id == Objective3D.STAFF or door["to"] == Objective3D.STAFF:
				continue # Locked until the notes are found; checked further down.
			view._enter(id, door)
			view._cut = 0.0
			view._body.rotation.y = atan2(door["normal"].x, door["normal"].z) + 0.3 # Back towards it, at a slant.
			for i in 90:
				await physics_frame
				view.tick(1.0 / 60.0, Vector2(0, 1), true)
			if view.room != id:
				continue # Went through: fine.
			var there := view._local_player()
			for i in 40:
				await physics_frame
				view.tick(1.0 / 60.0, Vector2(0, -1))
			if view.room == id and Objective3D._flat(view._local_player() - there) < 0.8:
				wedged.append("%s>%s" % [id, door["to"]])
	results["no doorway wedges you: %s" % [wedged]] = wedged.is_empty()
	# One floor plan: every room loaded, and every doorway walked straight through.
	results["the whole studio is loaded at once"] = view.rooms.values().all(func(r: Dictionary) -> bool: return r.has("model"))
	var shut := []
	for id: String in view.rooms:
		for door: Dictionary in view.rooms[id]["doors"]:
			if door["to"] == "" or id == Objective3D.STAFF or door["to"] == Objective3D.STAFF:
				continue
			view._enter(id, door)
			view._body.rotation.y = atan2(door["normal"].x, door["normal"].z) # Facing the doorway.
			for i in 150:
				await physics_frame
				view.tick(1.0 / 60.0, Vector2(0, 1))
				if view.room == door["to"]:
					break
			if view.room != door["to"]:
				shut.append("%s>%s" % [id, door["to"]])
	results["every doorway walks straight into the next room: %s" % [shut]] = shut.is_empty()
	# The Bedroom Stage can be walked up onto.
	view._enter("1A", view._door_to("1A", "1B"))
	view._cut = 0.0
	var climbed := false
	for i in 200:
		await physics_frame
		view.tick(1.0 / 60.0, Vector2(0, 1))
		if view._body.global_position.y > 0.25:
			climbed = true
			break
	results["you can step up onto the Bedroom Stage"] = climbed
	view.light_on = true
	view._torch.visible = true
	await _snap("j3d_stage")
	view.queue_free()

	# --- Hiding -------------------------------------------------------------
	view = fresh(3)
	await process_frame
	view._show_room("4A")
	view._body.global_position = view._room_node("4A").global_position + Objective3D.b2g(0, 1.0)
	results["too far from the locker to hide"] = not view.can_hide()
	view.toggle_light()
	hide(view, "4A")
	results["in reach, E hides you, light off"] = view.hiding and not view.light_on
	view.toggle_light()
	results["no flashlight while hiding"] = not view.light_on
	ticks(view, 0.6)
	results["hiding, you crouch"] = view._camera.position.y < 1.0
	var spot := view._local_player()
	view.tick(0.1, Vector2(0, 1))
	results["hiding, you cannot walk"] = Objective3D._flat(view._local_player() - spot) < 0.01
	await _snap("j3d_hidden")
	view.toggle_hide()
	ticks(view, 0.6)
	results["E again and you come out"] = not view.hiding and view._camera.position.y > 1.4
	view.queue_free()

	# --- Job 2: Odette and the generator ------------------------------------
	view = fresh(2)
	await process_frame
	results["three fuses and two batteries lie about"] = view.items.size() == 5
	results["Odette starts far off"] = view.hunters["odette"]["room"] != "" \
			and ObjectiveData.distance(view.hunters["odette"]["room"], "B") >= 2
	var fuse := ""
	for id: String in view.sim.items:
		if view.sim.items[id]["kind"] == "fuse":
			fuse = id
	view._show_room(view.sim.items[fuse]["room"])
	view.take(fuse)
	results["too dark to take anything"] = view.items.has(fuse)
	view.light_on = true
	view._place("odette", view.room, view._spot_far_from(view.rooms[view.room], view._local_player()))
	view.hunters["odette"]["state"] = "run"
	view.take(fuse)
	results["not while Odette watches"] = view.items.has(fuse)
	view._place("odette", "", Vector3.ZERO)
	view.take(fuse)
	results["with the light, taken into the hand"] = not view.items.has(fuse) and view.held == fuse
	# Odette: rests on the stage, vanishes, runs at you; a flash sends her home.
	view.queue_free()
	view = fresh(2, false)
	await process_frame
	var o: Dictionary = view.hunters["odette"]
	results["Odette rests on the stage"] = o["room"] == "1A" and o["state"] == "rest" \
			and o["next"] >= Objective3D.ODETTE_REST_MIN and o["next"] <= Objective3D.ODETTE_REST_MAX
	view._show_room("1B")
	stand(view, "1B", Objective3D.b2g(0, 2.0), Objective3D.b2g(0, 8.0, 1.5))
	view._settle = 0.0
	o["next"] = 0.05
	ticks(view, 0.2)
	results["she wakes"] = o["state"] == "wake"
	ticks(view, Objective3D.ODETTE_WAKE_SEC)
	results["then she is gone from the stage"] = o["state"] == "gone" and not (o["node"] as Node3D).visible
	ticks(view, Objective3D.ODETTE_GONE_SEC + 0.1)
	var from: float = (o["node"] as Node3D).global_position.distance_to(view._body.global_position)
	ticks(view, 0.5)
	var odette_near: float = (o["node"] as Node3D).global_position.distance_to(view._body.global_position)
	results["she runs at you"] = o["state"] == "run" and odette_near < from - 1.0
	var had: float = view.battery
	view._body.rotation.y = atan2(-((o["node"] as Node3D).global_position.x - view._body.global_position.x),
			-((o["node"] as Node3D).global_position.z - view._body.global_position.z))
	view._camera.rotation.x = 0.0
	await process_frame
	var flashed: bool = view.flash()
	results["a flash costs battery"] = flashed and view.battery <= had - Objective3D.FLASH_COST + 0.1
	results["no second flash at once"] = not view.flash()
	results["flashed, she reels"] = o["state"] == "reel"
	ticks(view, Objective3D.ODETTE_REEL_SEC + 0.1)
	results["and runs back"] = o["state"] == "flee"
	ticks(view, 10.0)
	results["to rest on the stage"] = o["room"] == "1A" and o["state"] == "rest" and not view.over
	view._settle = 0.0
	o["next"] = 0.0
	ticks(view, 12.0)
	results["unflashed, Odette gets you"] = view.over and not view._survived
	view.queue_free()
	view = fresh(2)
	await process_frame
	take_all(view, "fuse")
	results["all three fuses in hand"] = view.sim.bag.size() == 3
	view._show_room("6")
	view.use_fixture("chart")
	results["the wall chart gives the order"] = view.sim.knows_order
	view._show_room("G")
	var order: Array = view.sim.fuse_order
	var wrong := ""
	for id: String in view.sim.bag:
		if view.sim.items[id]["key"] == order[2]:
			wrong = id
	var right := ""
	for id: String in view.sim.bag:
		if view.sim.items[id]["key"] == order[0]:
			right = id
	view._hold(right)
	view.use_fixture("board")
	view._hold(wrong)
	view.use_fixture("board")
	await create_timer(0.4).timeout
	results["wrong order: they pop out, back into the hand"] = view.sim.fitted.is_empty() and view.sim.bag.size() == 3 \
			and view._carried.size() == 3
	for key: String in order:
		for id: String in view.sim.bag.duplicate():
			if view.sim.items[id]["key"] == key:
				view._hold(id)
				view.use_fixture("board")
	results["the right order wins"] = view.over and view._survived
	view.queue_free()

	# --- Job 3: Pippin and the toys -----------------------------------------
	view = fresh(3)
	await process_frame
	var toy := ""
	for id: String in view.sim.items:
		if view.sim.items[id]["kind"] == "toy" and view.sim.items[id]["room"] != "3":
			toy = id
	view._show_room(view.sim.items[toy]["room"])
	view.light_on = true
	view.take(toy)
	results["a toy starts Pippin counting"] = view.pippin_count > 9.0
	results["he counts on the Playroom Set, face to the wall"] = view.hunters["pippin"]["room"] == "3" \
			and view.hunters["pippin"]["pose"] == "count"
	ticks(view, Objective3D.COUNT_SEC + 0.2)
	results["not hiding by ten: Pippin gets you"] = view.over and not view._survived
	view.queue_free()
	view = fresh(3)
	await process_frame
	view.hunters["pippin"]["next"] = 9999.0
	view._start_count()
	hide(view, "6")
	ticks(view, Objective3D.COUNT_SEC + 0.1)
	view.holding = true
	results["hiding: he comes looking, in your room"] = not view.over and view.hunters["pippin"]["room"] == "6" \
			and view.searched()
	ticks(view, Objective3D.PIPPIN_SEARCH_SEC + 0.2)
	results["breath held: he gives up"] = not view.over and view.hunters["pippin"]["room"] == ""
	view.holding = false
	view._start_count()
	ticks(view, Objective3D.COUNT_SEC + 0.2)
	results["the same hiding place twice running: found"] = view.over and not view._survived
	view.queue_free()
	view = fresh(3)
	await process_frame
	view._start_count()
	hide(view, "6")
	view.holding = false
	ticks(view, Objective3D.COUNT_SEC + 0.1)
	ticks(view, 1.2)
	results["breathing while he searches: found"] = view.over and not view._survived
	view.queue_free()
	view = fresh(3)
	await process_frame
	view.hunters["pippin"]["next"] = 9999.0
	for id: String in view.sim.items:
		if view.sim.items[id]["kind"] != "toy":
			continue
		view._show_room(view.sim.items[id]["room"])
		view.light_on = true
		view.take(id)
		view.pippin_count = -1.0
		view._show_room("3")
		view.use_fixture("chest")
	results["four toys in the chest wins"] = view.over and view._survived and view.sim.placed == 4
	view.queue_free()

	# --- Job 4: the Understudy and the tapes --------------------------------
	view = fresh(4)
	await process_frame
	var forms_ok := true
	for id: String in ObjectiveData.FORMS:
		var count := view._room_node(id).find_children("*", "Node3D", false, false).filter(
				func(n: Node) -> bool: return n.scene_file_path.ends_with("form.glb")).size()
		forms_ok = forms_ok and count == ObjectiveData.FORMS[id] and view._form_spare.has(id)
	results["each room has the forms on its tag, and a spare place"] = forms_ok
	view._show_room("5")
	view._place("understudy", "5", view._form_spare["5"])
	results["one form too many"] = view.understudy_here()
	ticks(view, Objective3D.FORM_SEC - 0.5)
	results["it waits a while"] = not view.over
	view._enter("1B", view._door_to("1B", "5"))
	ticks(view, 1.0)
	view._enter("5", view._door_to("5", "1B"))
	ticks(view, Objective3D.FORM_SEC - 0.5)
	results["leaving the room starts its patience over"] = not view.over
	ticks(view, 0.7)
	results["stay too long and it has you"] = view.over and not view._survived
	view.queue_free()
	view = fresh(4)
	await process_frame
	var tape := ""
	for id: String in view.sim.items:
		if view.sim.items[id]["kind"] == "tape" and ObjectiveData.FORMS.has(view.sim.items[id]["room"]):
			tape = id
	var where: String = view.sim.items[tape]["room"]
	view._show_room(where)
	view.light_on = true
	view._place("understudy", where, view._form_spare[where])
	ticks(view, 2.0)
	view.take(tape)
	results["touch anything with it there: it has you"] = view.over and not view._survived
	view.queue_free()
	view = fresh(4)
	await process_frame
	take_all(view, "tape")
	view._show_room("B")
	view.use_fixture("desk")
	results["six tapes locked in the desk wins"] = view.over and view._survived
	view.queue_free()

	# --- Job 5: Barnaby and the bell -----------------------------------------
	view = fresh(5)
	await process_frame
	results["Barnaby and Wallace are both awake"] = view.awake.has("barnaby") and view.awake.has("wallace")
	take_all(view, "clapper")
	results["no clapper without a wrench"] = view.sim.bag.is_empty()
	take_all(view, "wrench")
	take_all(view, "clapper")
	results["with the wrench, the clapper comes out"] = view.sim.bag.size() == 1
	view._show_room("B")
	view.use_fixture("desk")
	results["locked in the drawer wins"] = view.over and view._survived
	view.queue_free()
	view = fresh(5)
	await process_frame
	view._place("wallace", "", Vector3.ZERO)
	view._enter("1B", view._door_to("1B", "4A"))
	view._cut = 0.0
	view.light_on = true
	var barnaby: Dictionary = view.hunters["barnaby"]
	view._place("barnaby", "6", view._any_spot("6"))
	results["he has legs to walk on"] = ["leg_l", "leg_r", "shin_l", "shin_r"].all(
			func(j: String) -> bool: return not barnaby["joints"][j].find_children("*", "MeshInstance3D", true, false).is_empty())
	view._place("wallace", "", Vector3.ZERO) # Nobody in his way.
	barnaby["next"] = 0.0
	var seen := {"6": true}
	var rings := 0
	var entries := 0
	var stepped := 0.0
	var was: String = barnaby["room"]
	view.caption = ""
	var post: String = view.room
	var was_at: Transform3D = view._body.global_transform # Showing another room moves you there.
	view._show_room("B") # Out of his way too.
	view._settle = 9999.0
	for i in 1800: # A minute and a half of him alone.
		view._tick_barnaby(0.05)
		view._animate("barnaby", 0.05)
		stepped = maxf(stepped, absf(barnaby["joints"]["leg_l"].rotation.x))
		if "bell rings" in view.caption:
			rings += 1
			view.caption = ""
		if barnaby["room"] != was:
			entries += 1
			was = barnaby["room"]
			seen[was] = true
	results["Barnaby walks from room to room %s" % [seen.keys()]] = seen.size() > 2 and stepped > 0.2
	results["and never into the booth"] = not seen.has("B")
	results["his bell rings once for each room he enters (%d of %d)" % [rings, entries]] = rings == entries and entries > 2
	view._show_room(post)
	view._body.global_transform = was_at
	in_front(view, "barnaby", 5.0)
	barnaby["state"] = ""
	view.light_on = true
	var gap: float = Objective3D._flat(view._local_player() - barnaby["at"])
	view.caption = ""
	ticks(view, Objective3D.BARNABY_ALERT_SEC * 0.5)
	results["in your room, he warns you first, even in your light"] = barnaby["state"] == "rush" and not view.over
	ticks(view, 0.7)
	results["then he rushes you"] = Objective3D._flat(view._local_player() - barnaby["at"]) < gap - 0.8
	results["running, with no bell"] = barnaby["run"] > 0.9 and not "bell" in view.caption
	ticks(view, 4.0)
	results["and he kills you"] = view.over and not view._survived
	view.queue_free()
	view = fresh(5)
	await process_frame
	view._place("wallace", "", Vector3.ZERO)
	view._enter("1B", view._door_to("1B", "4A"))
	view._cut = 0.0
	barnaby = view.hunters["barnaby"]
	in_front(view, "barnaby", 4.0)
	view.tick(0.05)
	view.go_through(view._door_to("1B", "6"))
	ticks(view, 2.0)
	results["get out of the room and you live"] = not view.over and barnaby["room"] == "1B" and barnaby["state"] == ""
	view.queue_free()
	view = fresh(5)
	await process_frame
	view._place("wallace", "", Vector3.ZERO)
	view._show_room("6")
	barnaby = view.hunters["barnaby"]
	hide(view, "6")
	view._place("barnaby", "6", view._any_spot("6"))
	var went := false # He may well wander back in later.
	for i in int(Objective3D.SEARCH_SEC + 25.0):
		ticks(view, 1.0)
		went = went or barnaby["room"] != "6"
	results["hidden, he looks about and wanders on"] = not view.over and went
	view.queue_free()

	# --- Job 6: all of them, two at a time ----------------------------------
	view = fresh(6, false)
	await process_frame
	results["two awake at a time"] = view.awake == ObjectiveData.PAIRS[0]
	for who: String in view.hunters:
		view.hunters[who]["next"] = 9999.0
	view.pair_time = ObjectiveData.PAIR_SEC
	view.tick(0.05)
	results["then the next two"] = view.awake == ObjectiveData.PAIRS[1]
	view.pair_time = -9999.0
	for who: String in view.hunters:
		view.hunters[who]["next"] = 9999.0
	for who: String in view.awake:
		view._place(who, "", Vector3.ZERO)
	take_all(view, "page")
	view._show_room("G")
	view.use_fixture("transmitter")
	results["with the pages, the transmitter starts shutting down"] = view.sim.shutting_down
	ticks(view, 2.6)
	var dark := view._pilots.filter(func(b: MeshInstance3D) -> bool: return not b.visible).size()
	results["its lights go out one by one"] = dark > 2 and dark < view._pilots.size()
	view._enter("7A", view._door_to("7A", "G"))
	results["walking away stops it"] = not view.sim.shutting_down
	view._enter("G", view._door_to("G", "7A"))
	view.use_fixture("transmitter")
	view.light_on = true
	stand(view, "G", Objective3D.b2g(1.0, 2.5), Objective3D.b2g(2.1, 5.0, 1.2))
	await _snap("j3d_transmitter")
	ticks(view, Objective3D.SHUTDOWN_SEC + 0.2)
	results["stay five seconds and the broadcast ends"] = view.over and view._survived
	view.queue_free()

	# --- Seen through a doorway: a move there blinks the flashlight ------------
	view = fresh(2)
	await process_frame
	var door_1a: Dictionary = view._door_to("1B", "1A")
	stand(view, "1B", door_1a["at"] + door_1a["normal"] * 3.0, door_1a["at"] + Vector3(0, 1.4, 0))
	view.light_on = true
	view._blink = 0.0
	var beyond: Vector3 = view._room_node("1A").global_position - view._room_node("1B").global_position
	view._place("odette", "1A", door_1a["at"] - door_1a["normal"] * 2.5 - beyond, door_1a["at"] - beyond)
	results["a hunter in the next room is seen through the doorway"] = view.in_view("odette") and view.room == "1B"
	view._ai_moving = true
	view._move_to("odette", "5")
	view._ai_moving = false
	results["and if it moves while seen, the flashlight blinks first"] = view._blink > 0.5
	view.queue_free()

	# --- Wallace never goes into the booth: he waits at its door -----------------
	view = fresh(5)
	await process_frame
	view._place("barnaby", "", Vector3.ZERO)
	view._place("wallace", "4A", view.rooms["4A"]["spots"][0])
	view.wallace["still"] = false
	var in_booth := false
	for i in 900:
		view.tick(0.05)
		in_booth = in_booth or view.wallace["room"] == "B"
	var door: Dictionary = view._door_to("B", "4B")
	var waits: float = Objective3D._flat(view._wallace.global_position - (view._room_node("B").global_position + door["at"]))
	results["Wallace never comes into the booth, but waits by its door (%.1f m)" % waits] = 			not in_booth and not view.over and waits < 2.5
	view.queue_free()

	# --- Alive where they stand: they move, but never step ---------------------
	view = fresh(6)
	await process_frame
	var lively := []
	for who: String in ["wallace", "pippin", "barnaby"]: # Odette sleeps, or runs.
		for each: String in view.hunters:
			view._place(each, "", Vector3.ZERO)
		view._enter("1B", view._door_to("1B", "4A"))
		view._cut = 0.0
		view.light_on = false
		in_front(view, who, 2.6)
		var h: Dictionary = view.hunters[who]
		var d: Vector3 = view._local_player() - h["at"]
		h["node"].rotation.y = atan2(d.x, d.z) + 0.6 # Facing a little away from you.
		var stood: Vector3 = h["node"].global_position
		var parts := {}
		for j: String in h["joints"]:
			parts[j] = h["joints"][j].transform
		var changed := {}
		var turned := 0.0
		for i in 300: # Ten seconds, of the motion alone: the rules are checked elsewhere.
			view._animate(who, 1.0 / 30.0)
			for j: String in parts:
				if not h["joints"][j].transform.is_equal_approx(parts[j]):
					changed[j] = true
			turned = maxf(turned, absf(h["look"].y))
		var still: bool = h["node"].global_position.is_equal_approx(stood) and h["room"] == "1B"
		if not (still and changed.has("arm_l") and changed.has("arm_r") and changed.has("head") 				and changed.has("body") and turned > 0.3):
			lively.append("%s %s %s %.2f" % [who, still, changed.keys(), turned])
	# His shamble: legs, body and head all on the move, the right leg dragging.
	var wal_h: Dictionary = view.hunters["wallace"]
	wal_h["moving"] = 1.0
	var swung := {}
	for i in 60:
		wal_h["gait"] += 0.1
		view._animate("wallace", 1.0 / 30.0)
		for j: String in ["leg_l", "leg_r", "body"]:
			swung[j] = maxf(swung.get(j, 0.0), absf(wal_h["joints"][j].rotation.x if j != "body" else wal_h["joints"][j].rotation.z))
	results["Wallace shambles: his legs step, the right one dragging, and his weight rolls (%s)" % [swung]] = 			swung["leg_l"] > 0.25 and swung["leg_r"] > 0.08 and swung["leg_r"] < swung["leg_l"] and swung["body"] > 0.08
	wal_h["moving"] = 0.0
	results["each one breathes, sways, moves its arms and follows you with its head, without a step: %s" 			% [lively]] = lively.is_empty()
	var limit := 0.0
	var wal: Dictionary = view.hunters["wallace"]
	in_front(view, "wallace", 2.6)
	var before: Basis = wal["joints"]["arm_r"].basis
	for i in 30:
		view._animate("wallace", 1.0 / 30.0)
		limit = maxf(limit, wal["joints"]["arm_r"].basis.get_rotation_quaternion().angle_to(before.get_rotation_quaternion()))
		before = wal["joints"]["arm_r"].basis
	results["slowly: no limb jumps in a frame (%.3f rad)" % limit] = limit < 0.08
	view.queue_free()

	# --- Each hunter in the beam, for a look ----------------------------------
	view = fresh(6)
	await process_frame
	for who: String in ["wallace", "odette", "pippin", "barnaby", "understudy"]:
		for each: String in view.hunters:
			view._place(each, "", Vector3.ZERO)
		view._enter("1B", view._door_to("1B", "4A"))
		view._cut = 0.0
		view.time = 20.0 # Past the briefing.
		view.light_on = true
		view._torch.visible = true
		view._spill.visible = true
		view._camera.rotation.x = -0.12
		in_front(view, who, 2.6)
		view.hunters[who]["node"].rotation.y += 0.4
		await _snap("j3d_" + who)
		if who != "understudy":
			view.light_on = false
			view._pose(who, POSES_LATER[who])
			for i in 150:
				view._animate(who, 1.0 / 30.0)
			view.light_on = true
			await _snap("j3d_%s_later" % who)
	view.queue_free()

	# --- Each job's note is in its own room; five open the Staff Room, whose vent holds the sixth.
	DirAccess.remove_absolute(SAVE)
	var note_rooms := {2: "G", 3: "3", 4: "1A", 5: "2"}
	for n: int in note_rooms:
		var other := fresh(n)
		await process_frame
		results["job %d's note is in room %s" % [n, note_rooms[n]]] = other.memo_room == note_rooms[n]
		other.queue_free()
	view = fresh(2)
	await process_frame
	var staff_door: Dictionary = view._door_to("7A", "S")
	results["the staff door is shut, with a door in it, before any notes"] = staff_door["locked"] and staff_door.has("slab")
	for n: int in [1, 2, 3, 4]:
		SaveData.add_memo(n, SAVE)
	view._finish_memo(5)
	results["the fifth note opens the staff door"] = not staff_door["locked"] and view.staff_open()
	view._show_room("S")
	view.pry_vent()
	results["the vent will not come off by hand"] = view._vent_cover != null and not view.has_crowbar
	view.take_crowbar()
	view.pry_vent()
	results["with the crowbar the cover comes off"] = view._vent_cover == null and view.has_crowbar
	view.light_on = true
	view.read_vent_note()
	results["the last note is in the vent"] = 6 in SaveData.load_all(SAVE)["memos"] and view.memo_text == ObjectiveData.MEMOS[5]
	view.queue_free()

	DirAccess.remove_absolute(SAVE)
	var failures := 0
	for what: String in results:
		if not results[what]:
			failures += 1
			print("FAIL: ", what)
	print("%d 3D job checks, %d failures" % [results.size(), failures])
	quit(1 if failures > 0 else 0)
