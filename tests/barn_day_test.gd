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
	var view := BarnDay.new()
	view.start(number)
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


## Plays a cabinet's game the way someone paying attention would.
func play(game: BarnArcade) -> void:
	var tick := 0
	while not game.won and tick < 60 * 240:
		tick += 1
		var side := 0
		var fire := false
		match game.kind:
			"star":
				if not game.ships.is_empty():
					var low: Vector2 = game.ships[0]
					for s: Vector2 in game.ships:
						if s.y > low.y:
							low = s
					var aim := low.x + game.sweep * 70.0 * (420.0 - low.y) / 520.0
					side = int(signf(aim - game.ship_x)) if absf(aim - game.ship_x) > 6.0 else 0
					fire = side == 0
			"cactus":
				for x: float in game.cacti:
					fire = fire or (x > 150.0 and x < 205.0 and game.hop <= 0.0)
			"pins":
				fire = not game.rolling and absf(game.aim_x() - (300.0 if game.rolls % 2 == 0 else 345.0)) < 12.0
			"truck":
				var danger := func(lane: int) -> bool:
					return game.rocks.any(func(r: Vector2) -> bool: return int(r.x) == lane and r.y > 180.0 and r.y < 450.0)
				if tick % 2 == 0 and danger.call(game.lane):
					for step: int in [-1, 1, -2, 2]:
						var to := game.lane + step
						if to >= 0 and to <= 2 and not danger.call(to):
							side = signi(step)
							break
		game.step(1.0 / 60.0, side, fire)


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
		check(view.targets.size() == 2, "two cabinets on night %d" % number)
		for t: Dictionary in view.targets:
			if not go(view, t["at"], is_target(t)):
				check(false, "can reach %s" % t["label"])
				continue
			view.use()
			check(view.arcade.visible and view.arcade.kind == t["game"], "%s starts" % t["label"])
			view.arcade.rng.seed = 11
			play(view.arcade)
			check(view.arcade.won and t["done"], "%s can be passed (%d, %d crashes)" % [t["label"], view.arcade.score, view.arcade.crashes])
			view.arcade.left.emit()
			check(not view.arcade.visible, "and left")
		finish_at_chair(view, over)
		view.free()

	# Night 6: the head parts, then every place one could have been hidden.
	over = []
	view = await shift(6, over)
	check(view.targets.size() == 5, "five parts are hidden")
	for t: Dictionary in view.targets:
		if not go(view, t["at"], is_target(t)):
			check(false, "can take %s at %s" % [t["label"], t["at"]])
			continue
		view.use()
		check(t["done"] and not t["node"].visible, "%s is found" % t["label"])
	finish_at_chair(view, over)
	for spot: Array in BarnDay.HIDING:
		var p := AlleyWorld.at(spot[0])
		p.y = view.surface(p.x, p.z, spot[1])
		view.targets.clear()
		var t := view._target(Node3D.new(), p + Vector3(0, 0.08, 0), "a part")
		check(go(view, t["at"], is_target(t)), "a part hidden at %s (%.2f m up) can be taken" % [spot[0], p.y])
		t["node"].free()
	view.free()

	print("%d shift checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)
