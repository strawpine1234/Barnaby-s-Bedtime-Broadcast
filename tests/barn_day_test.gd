extends SceneTree
## godot --headless --path . -s tests/barn_day_test.gd
## Does every Tape 1 shift: each thing can be walked up to and acted on, and the chair then starts the night.

const CELL := 0.15

var _failures := 0
var _checks := 0
var _open: Array[Vector3] = [] ## Floor you can walk to from the chair.


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func _init() -> void:
	_test.call_deferred()


func shift(number: int, over: Array) -> BarnDay:
	var view := BarnDay.create()
	view.start(number)
	view.begin_outside = false
	view.rng.seed = 5
	view.finished.connect(func() -> void: over.append(number))
	root.add_child(view)
	view.set_physics_process(false)
	await frames(3)
	return view


func _flood(view: BarnDay) -> void:
	var space := view.world.get_world_3d().direct_space_state
	var body := CapsuleShape3D.new()
	body.radius = 0.25
	body.height = 1.3
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = body
	query.exclude = [view.world.player.get_rid()]
	var start := AlleyWorld.at(AlleyWorld.START)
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
	_open.clear()
	for c: Vector2i in seen:
		_open.append(Vector3(c.x * CELL, 0.02, c.y * CELL))


## Stands you somewhere you could have walked to, looking at a point, so that `wanted` is what E would act on.
func go(view: BarnDay, at: Vector3, wanted: Callable) -> bool:
	var near := _open.filter(func(p: Vector3) -> bool: return Vector2(p.x - at.x, p.z - at.z).length() < 2.4)
	near.sort_custom(func(a: Vector3, b: Vector3) -> bool:
		return absf(Vector2(a.x - at.x, a.z - at.z).length() - 1.0) < absf(Vector2(b.x - at.x, b.z - at.z).length() - 1.0))
	for eye: float in [AlleyWorld.EYE, BarnDay.CROUCHED]:
		view.world.head.position.y = eye
		for p: Vector3 in near:
			view.world.player.position = p
			view.face(at)
			view.world.player.force_update_transform()
			view.world.head.force_update_transform()
			if wanted.call(view.focus()):
				return true
	return false


func is_target(t: Dictionary) -> Callable:
	return func(f: Dictionary) -> bool: return f.get("node") == t["node"]


## Scrubs a plate and rinses it, the way a hand on the mouse would. Returns the seconds it took.
func wash(game: BarnDishes) -> float:
	var at: Vector2 = game.CENTRE
	var time := 0.0
	check(game.phase == "scrub" and game.progress() < 0.01, "it starts filthy")
	game.step(1.0 / 60.0, at, false)
	game.step(1.0, at + Vector2(80, 0), false)
	check(game.progress() < 0.01, "waving the sponge without pressing does nothing")
	for pass_: String in ["scrub", "rinse"]:
		while game.phase == pass_ and time < 120.0:
			var aim: Vector2 = game.CENTRE
			if pass_ == "scrub":
				for s: Dictionary in game.stains:
					if s["dirt"] > 0.0:
						aim = s["at"]
						break
			elif not game.bubbles.is_empty():
				aim = game.bubbles[0]["at"]
			# Rub back and forth over it, no faster than a hand moves.
			at = at.move_toward(aim + Vector2(30.0 if int(time * 8.0) % 2 == 0 else -30.0, 0), 900.0 / 60.0)
			game.step(1.0 / 60.0, at, true)
			time += 1.0 / 60.0
		if pass_ == "scrub":
			check(game.phase == "rinse" and not game.bubbles.is_empty(), "scrubbed, it is all suds")
	return time


## Plays a cabinet through the way someone paying attention would, from its title screen to its results.
func play(cab: BarnArcade) -> void:
	var tick := 0
	cab.step(1.0 / 60.0, 0, false)
	for i in 30:
		cab.step(1.0 / 60.0, 0, false)
	cab.step(1.0 / 60.0, 0, true) # Space starts it.
	cab.step(1.0 / 60.0, 0, false)
	while cab.phase != "result" and tick < 60 * 400:
		tick += 1
		var input := ArcadeBots.bot(cab, cab.kind, 1.0, tick)
		cab.step(1.0 / 60.0, input[0], input[1], input[2])


func finish_at_chair(view: BarnDay, over: Array) -> void:
	check(view.done(), "night %d: the job is done" % view.night)
	view.world.player.position = AlleyWorld.at(AlleyWorld.START, 0.02)
	check(view.focus().has("chair"), "night %d: the chair offers the night" % view.night)
	view.use()
	check(over == [view.night], "night %d: sitting down starts it" % view.night)


func _test() -> void:
	# Night 1: nothing to do but go and sit down.
	var over := []
	var view: BarnDay = await shift(1, over)
	check(view.job == "office" and view.targets.is_empty(), "night 1 has no job")
	check(BarnDay.room(view.world.player.position) == "Main entrance" and view.focus().is_empty(),
			"you come in at the main entrance, away from your chair")
	finish_at_chair(view, over)
	view.free()

	# Night 2: the washing up.
	over = []
	view = await shift(2, over)
	_flood(view)
	var door := AlleyWorld.at(BarnDay.ENTRANCE)
	check(BarnDay.room(view.world.player.position) == "Main entrance", "you come in at the main entrance")
	check(_open.any(func(p: Vector3) -> bool: return Vector2(p.x - door.x, p.z - door.z).length() < CELL * 1.5),
			"and can walk from there to your chair")
	check(view.targets.size() == 10 and view.job == "kitchen", "ten dirty plates")
	view.world.player.position = AlleyWorld.at(AlleyWorld.START, 0.02)
	check(view.focus().is_empty(), "the chair does nothing until the job is done")
	for t: Dictionary in view.targets:
		check(BarnDay.room(t["at"]) == "Kitchen" and absf(t["at"].y - 0.93) < 0.1,
				"a plate lies on the centre table (%s)" % t["at"])
	var sink := func() -> bool:
		return go(view, AlleyWorld.at(BarnDay.STATIONS["sink"][1], BarnDay.STATIONS["sink"][2]),
				func(f: Dictionary) -> bool: return f.get("station") == "sink")
	var rack := func() -> bool:
		return go(view, AlleyWorld.at(BarnDay.STATIONS["rack"][1], BarnDay.STATIONS["rack"][2]),
				func(f: Dictionary) -> bool: return f.get("station") == "rack")
	for number in 10:
		var t: Dictionary = {}
		for o: Dictionary in view.targets:
			if t.is_empty() and not o["done"] and go(view, o["at"], is_target(o)):
				t = o
		if t.is_empty():
			check(false, "plate %d can be picked up" % (number + 1))
			break
		check(not view._buried(t), "plate %d is off the top of its stack" % (number + 1))
		view.use()
		check(view.carried == t, "plate %d is in your hand" % (number + 1))
		check(rack.call(), "can get to the dish rack")
		view.use()
		check(not t["done"], "a dirty plate doesn't go in the rack")
		check(sink.call(), "can get to the sink")
		view.use()
		check(view.dishes.visible and not view.playing(), "the washing starts")
		if number == 0:
			view.dishes.left.emit()
			check(not view.dishes.visible and view.carried == t and not t["washed"], "stepping away leaves it dirty")
			view.use()
		if number == 9: # Run out of the time: the last plate smashes, and goes in the rack in pieces.
			view.dishes.step(BarnDishes.SECONDS + 1.0, view.dishes.CENTRE + Vector2(2000, 0), false)
			check(view.dishes.phase == "broke" and view.dishes.rating == "SMASH!", "the plate breaks when the time runs out")
			check(t["washed"] and view.carried.get("broken", false) and view.carried["label"] == "a broken plate", "it is a broken plate now")
			check(t["node"].find_children("shard*", "MeshInstance3D", false, false).size() == 4, "in four shards")
			check(t["node"].find_children("shard*", "MeshInstance3D", false, false).all(func(m: Node) -> bool: return m.visible), "the shards show")
		else:
			var took := wash(view.dishes)
			check(view.dishes.phase == "shine" and t["washed"], "plate %d comes clean (%.1f s, %s)" % [number + 1, took,
					view.dishes.rating])
		check((view.watcher != null) == (number >= 4), "Sally is behind the rack from the fifth plate on (%d)" % (number + 1))
		view.dishes.step(BarnDishes.SHINE_SEC, view.dishes.CENTRE, false)
		check(not view.dishes.visible, "and the washing closes")
		view.use()
		check(not t["done"], "it doesn't want washing twice")
		check(rack.call(), "can get back to the rack")
		view.use()
		check(t["done"] and view.carried.is_empty(), "plate %d stands in the rack" % (number + 1))
		check(t["node"].position.distance_to(view.rack_slot(number)) < 0.01, "in its own slot")
	check(view.watcher != null and view.watcher.has_meta("gaze"), "Sally's eyes are free to follow you")
	view._last_px = Vector2(343, 470)
	view.world.player.global_position = AlleyWorld.at(Vector2(383, 466), 0.02)
	view._watch()
	check(view.watcher == null and view._sally_gone, "crossing a red line sends Sally home")
	check(view.world.fig_groups.any(func(e: Array) -> bool: return e[1] == "S" and e[2] == "STAGE" and e[0].visible),
			"she is back on the stage")
	finish_at_chair(view, over)
	view.free()

	# Night 3: the tables.
	over = []
	view = await shift(3, over)
	check(view.targets.size() == 9, "nine tables to wipe")
	for t: Dictionary in view.targets:
		check(t["node"].get_child_count() >= 6, "%s has spills on it (%d bits)" % [t["label"], t["node"].get_child_count()])
		if not go(view, t["at"], is_target(t)):
			check(false, "can reach %s at %s" % [t["label"], t["at"]])
			continue
		view.wipe(BarnDay.WIPE_SEC * 0.5, true)
		check(not t["done"] and t["progress"] > 0.4, "%s takes a moment" % t["label"])
		view.wipe(BarnDay.WIPE_SEC * 0.6, true)
		check(t["done"] and not t["node"].visible and (t["litter"] == null or not t["litter"].visible),
				"%s is clean" % t["label"])
	finish_at_chair(view, over)
	view.free()

	# Nights 4 and 5: the arcade.
	for number: int in [4, 5]:
		over = []
		view = await shift(number, over)
		check(view.targets.size() == 3, "three cabinets on night %d" % number)
		for t: Dictionary in view.targets:
			if not go(view, t["at"], is_target(t)):
				check(false, "can reach %s" % t["label"])
				continue
			view.use()
			check(view.arcade.visible and view.arcade.kind == t["game"], "%s starts" % t["label"])
			BarnArcade.fixed_seed = 11
			view.arcade.start(t["game"])
			play(view.arcade)
			check(view.arcade.won and t["done"], "%s earns a medal (%s, %d)" % [t["label"], view.arcade.medal, view.arcade.score])
			view.arcade.left.emit()
			check(not view.arcade.visible, "and left")
		finish_at_chair(view, over)
		view.free()

	# Night 6: four missing plushes to carry back to the prize counter, then the optional fifth on the desk.
	over = []
	view = await shift(6, over)
	check(view.targets.size() == 4, "four plushes are missing")
	check(view.bonus.is_empty(), "no fifth plush yet")
	var sat := true
	for t: Dictionary in view.targets:
		var p: Vector3 = t["node"].position
		sat = sat and p.y > 0.0 and view.surface(p.x, p.z, p.y + 0.3) <= p.y + 0.02
	check(sat, "every plush rests on something")
	for t: Dictionary in view.targets:
		if not go(view, t["at"], is_target(t)):
			check(false, "can take %s at %s" % [t["label"], t["at"]])
			continue
		view.use()
		check(not view.carried.is_empty() and not t["done"], "a plush is in hand")
		check(go(view, view._counter_slot(), func(f: Dictionary) -> bool: return f.has("station")), "the counter takes it")
		view.use()
		check(t["done"] and view.carried.is_empty(), "%s is back" % t["label"])
	check(view.done() and not view.bonus.is_empty(), "all four back: the fifth turns up")
	var moth: Dictionary = view.bonus
	check(go(view, moth["at"], is_target(moth)), "the fifth can be reached on the desk")
	finish_at_chair(view, over)
	view.free()
	view = await shift(6, over)
	for t: Dictionary in view.targets: # The fifth is optional: finish without it.
		t["node"].visible = false
		view.carried = t
		view._put_plush()
	check(view.done(), "done without the fifth")
	view.free()

	# Starting outside: dusk at the road, the doors let you in.
	var shift_over := []
	var out := BarnDay.create()
	out.start(2)
	out.finished.connect(func() -> void: shift_over.append(2))
	root.add_child(out)
	await frames(30)
	check(out.outside and out._exterior != null, "a shift starts outside")
	check(out.focus().is_empty(), "nothing to use on the road")
	await create_timer(0.8).timeout
	check("crickets_loop" in Sfx.playing() and "wind_loop" in Sfx.playing(), "crickets and wind are heard outside")
	check(out.world.player.position.y < 0.2 and out.world.player.is_on_floor(), "you stand on the ground out there")
	var db := out._exterior.door_point()
	check(Vector2(db.x, db.z).distance_to(Vector2(out.world.player.position.x, out.world.player.position.z)) > 20.0,
			"and start a good walk from the doors")
	var lights_off := out.world.world.visible == false
	check(lights_off, "the inside is hidden while you are out")
	out.world.player.position = Vector3(db.x, 0.02, db.z + 1.8)
	out.face(db)
	await frames(3)
	check(out.focus().has("door"), "the doors can be used from the porch")
	out.face(db + Vector3(20.0, 0.0, 0.0))
	check(out.focus().is_empty(), "but not when looking away")
	out.face(db)
	out.use()
	check(out._entering and not out.playing(), "E starts going in")
	await create_timer(1.6).timeout
	check(not out.outside and out._exterior == null, "and the outside is gone")
	check(out.world.world.visible and BarnDay.room(out.world.player.position) == "Main entrance", "you are inside at the main entrance")
	check(out.focus().is_empty() and out.playing(), "free to walk about")
	await create_timer(1.8).timeout
	check(not ("crickets_loop" in Sfx.playing()) and not ("wind_loop" in Sfx.playing()), "and the crickets and wind have faded out")
	out.free()

	# Night 7: each room of theirs is the end of you; the way through is not.
	var over7: Array = []
	var gauntlet := await shift(7, over7)
	gauntlet.set_physics_process(true)
	var caught: Array = []
	gauntlet.killed.connect(func(who: String, _at: Vector3, _yaw: float, _pitch: float) -> void: caught.append(who))
	var rooms := {"sally": Vector2(430, 340), "barnaby": Vector2(430, 200), "hank": Vector2(1000, 300), "ricky": Vector2(150, 470), "moth": Vector2(760, 510)}
	for who: String in rooms:
		gauntlet._dead = false
		caught.clear()
		gauntlet.world.player.position = AlleyWorld.at(rooms[who], 0.02)
		await frames(3)
		check(caught == [who], "night 7: going into the %s room is %s's" % [who, who])
	for safe: Vector2 in [Vector2(250, 470), Vector2(220, 350), Vector2(200, 150), Vector2(600, 100), Vector2(640, 200), Vector2(575, 330)]:
		gauntlet._dead = false
		caught.clear()
		gauntlet.world.player.position = AlleyWorld.at(safe, 0.02)
		await frames(3)
		check(caught.is_empty(), "night 7: %s is on the way through" % [safe])
	gauntlet.free()

	# Night 7: the cellar hatch leads down to the basement, where the second tape waits.
	var cel := BarnDay.create()
	cel.start(7)
	root.add_child(cel)
	await frames(30)
	var hatch := cel._exterior.cellar_point()
	cel.world.player.position = cel._exterior.to_global(AlleyExterior.CELLAR_AT + Vector3(3.6, 0.05, 0.0))
	cel.face(hatch)
	await frames(3)
	check(cel.focus().has("cellar"), "night 7: the cellar hatch can be used")
	cel.use()
	await create_timer(1.6).timeout
	check(cel.below and cel._basement != null, "night 7: E on the hatch takes you down")
	check(not cel._exterior.visible, "the outside is hidden down there")
	check(cel.focus().is_empty(), "nothing to use at the foot of the stair")
	cel.world.player.position = cel._basement.to_global(Vector3(3.0, 0.05, 0.3))
	cel.face(cel._basement.tape_point())
	await frames(3)
	check(cel.focus().has("tape"), "the tape on the workbench can be taken")
	var got: Array = []
	cel.tape_found.connect(func() -> void: got.append(true))
	cel.use()
	check(got.size() == 1 and cel._basement.tape_taken and cel.focus().is_empty(), "and it is gone once taken")
	cel.world.player.position = cel._basement.to_global(Vector3(-4.3, 2.05, -2.85))
	await create_timer(1.8).timeout
	check(not cel.below and cel._basement == null and cel._exterior.visible, "climbing the stair brings you back outside")
	cel.free()
	var early := await shift(5, [])
	check(not early.below, "no basement on other nights")
	early.free()

	print("%d shift checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)
