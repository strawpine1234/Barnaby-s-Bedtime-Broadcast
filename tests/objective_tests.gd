extends SceneTree
## godot --headless --path . -s tests/objective_tests.gd
## Rule checks, then a careful scripted player plays every objective many times.

var _failures := 0
var _room := "" ## The bot looks around for a moment in every new room.
var _since := 0.0
var _checks := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func fresh(number: int, rng_seed := 3) -> ObjectiveSim:
	var sim := ObjectiveSim.new()
	sim.rng.seed = rng_seed
	sim.start(number)
	return sim


func run(sim: ObjectiveSim, seconds: float) -> void:
	for i in roundi(seconds * 20):
		sim.tick(0.05)


func killer(sim: ObjectiveSim) -> Array:
	var dead := []
	sim.died.connect(func(who: String) -> void: dead.append(who))
	return dead


func _init() -> void:
	test_map()
	test_time_limit()
	test_hunters()
	test_jobs()
	test_art()
	test_bot()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func test_time_limit() -> void:
	var sim := fresh(1)
	sim.awake = [] # Nobody hunting: only the clock can end it.
	var dead := killer(sim)
	check(is_equal_approx(sim.time_left(), 360.0), "the pantry has 6 minutes")
	for i in 3599:
		sim.tick(0.1)
	check(not sim.over and sim.time_left() > 0.0, "still going just before 6 minutes")
	sim.tick(0.2)
	check(sim.over and dead == ["lights"], "at 6 minutes the lights come on and the job fails")
	for number in range(2, 7):
		check(fresh(number).time_left() < 0.0, "objective %d has no time limit" % number)


func test_map() -> void:
	for room: String in ObjectiveData.LINKS:
		check(ObjectiveData.distance("B", room) < 6, "reachable " + room)
		for other: String in ObjectiveData.LINKS[room]:
			check(room in ObjectiveData.LINKS[other], "two-way %s %s" % [room, other])


func place(sim: ObjectiveSim, who: String, room: String) -> void:
	sim.room = room
	sim._send(who, room)


func test_hunters() -> void:
	var sim := fresh(1)
	var dead := killer(sim)
	place(sim, "wallace", "6")
	run(sim, 3)
	check(dead == ["wallace"], "Wallace catches you standing")
	sim = fresh(1)
	dead = killer(sim)
	place(sim, "wallace", "6")
	sim.toggle_hide()
	sim.holding = true
	run(sim, 5.2)
	check(dead.is_empty() and sim.at["wallace"] != "6", "hiding with held breath beats Wallace")
	sim = fresh(1)
	dead = killer(sim)
	place(sim, "wallace", "6")
	sim.toggle_hide()
	run(sim, 1.5)
	check(dead == ["wallace"], "breathing gives you away")

	sim = fresh(2)
	dead = killer(sim)
	place(sim, "odette", "5")
	sim.beam = true
	run(sim, 2.1)
	check(dead.is_empty() and sim.at["odette"] != "5", "light dazzles Odette")
	place(sim, "odette", "5")
	sim.beam = false
	run(sim, 5.2)
	check(dead == ["odette"], "Odette catches you in the dark")

	sim = fresh(3)
	dead = killer(sim)
	sim.room = "2"
	sim._start_count()
	sim.toggle_hide()
	run(sim, 9.8)
	sim.holding = true
	run(sim, 4.5)
	check(dead.is_empty() and sim.hunter_here() == "", "hiding beats Pippin")
	sim._start_count()
	run(sim, 10.2)
	check(dead == ["pippin"], "same spot twice loses to Pippin")

	sim = fresh(4)
	dead = killer(sim)
	place(sim, "understudy", "5")
	sim.move("1B", false)
	run(sim, 1.5)
	check(dead.is_empty(), "leaving beats the Understudy")
	place(sim, "understudy", "5")
	run(sim, 6.2)
	check(dead == ["understudy"], "staying loses to the Understudy")

	sim = fresh(5)
	dead = killer(sim)
	sim.awake = ["barnaby"]
	place(sim, "barnaby", "1B")
	sim.facing = true
	run(sim, 12)
	check(dead.is_empty() and not sim.barnaby_near, "Barnaby is frozen while seen")
	sim.facing = false
	run(sim, 4)
	check(dead == ["barnaby"], "Barnaby catches you looking away")


func test_art() -> void:
	var spots: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/roam/spots.json"))
	for room: String in ObjectiveData.LINKS:
		check(spots.has(room), "spots for " + room)
		for who: String in ["", "odette", "wallace", "pippin", "barnaby", "barnaby2"]:
			if room != "B" or who in ["", "pippin"]:
				check(ResourceLoader.exists(ObjectiveView.room_path(room, who)), "%s %s" % [room, who])
		check(spots[room]["forms"].size() >= ObjectiveData.FORMS.get(room, -1) + 1, "room for one form too many " + room)
		check(spots[room].has("hide") == ObjectiveData.HIDES.has(room), "hiding place " + room)
	for kind: String in ["crate", "toy", "tape", "clapper", "page", "battery", "wrench", "form", "form_blood"]:
		check(ResourceLoader.exists(ObjectiveView.item_path(kind)), "item " + kind)
	for number in range(1, 7):
		for rng_seed in 40:
			var sim := fresh(number, rng_seed)
			check(spots[sim.memo_room].has("memo"), "memo place")
			for item: Dictionary in sim.items.values():
				check(item["slot"] < spots[item["room"]]["items"].size(), "item place")
				check(ResourceLoader.exists(ObjectiveView.item_path(item["kind"], item["key"])), "item picture")


func test_jobs() -> void:
	var sim := fresh(2)
	sim.awake = []
	for id: String in sim.job_item_ids():
		sim.bag.append(id)
		sim.items[id]["room"] = ""
	sim.room = "G"
	var wrong: Array = sim.bag.filter(func(id: String) -> bool:
		return sim.items[id]["key"] != sim.fuse_order[0])
	sim.act("fit " + wrong[0])
	check(sim.fitted.is_empty() and sim.noise == 1.0, "wrong fuse pops out loudly")
	for key: String in sim.fuse_order:
		for id: String in sim.bag.duplicate():
			if sim.items[id]["key"] == key:
				sim.act("fit " + id)
	check(sim.over, "right order wins")
	for number in range(1, 7):
		for rng_seed in 30:
			sim = fresh(number, rng_seed)
			var used := {}
			for id: String in sim.items:
				var spot := "%s/%s" % [sim.items[id]["room"], sim.items[id]["slot"]]
				check(not used.has(spot), "one item per place %d" % number)
				used[spot] = true


# --- A careful player -------------------------------------------------------

func test_bot() -> void:
	for number in range(1, 7):
		var wins := 0
		var total := 0.0
		var deaths := {}
		for rng_seed in 100:
			var sim := fresh(number, rng_seed)
			var dead := killer(sim)
			while not sim.over and sim.time < 900.0:
				_play(sim)
				sim.tick(0.1)
			if sim.over and dead.is_empty():
				wins += 1
				total += sim.time
			else:
				var why: String = "timeout" if dead.is_empty() else dead[0]
				deaths[why] = deaths.get(why, 0) + 1
		print("Objective %d: bot wins %d%%, %d s on average, lost to %s" % [
				number, wins, total / maxi(wins, 1), deaths])
		check(wins >= 35, "objective %d is winnable" % number)
		var lazy := 0
		for rng_seed in 40:
			var sim := fresh(number, rng_seed)
			var dead := killer(sim)
			while not sim.over and sim.time < 900.0:
				_work(sim, false)
				sim.tick(0.1)
			lazy += int(sim.over and dead.is_empty())
		print("   ignoring the hunters: %d%%" % (lazy * 100 / 40))


func _play(sim: ObjectiveSim) -> void:
	if sim.busy():
		return
	var who := sim.hunter_here()
	sim.facing = who == "barnaby"
	sim.beam = false
	if sim.hidden:
		var wait := sim.pippin_count >= 0.0
		# Start holding slightly late, like a person would.
		sim.holding = who != "" and sim._here[who] > 0.3
		if who == "" and not wait:
			sim.toggle_hide()
			sim.toggle_light()
		return
	if sim.understudy_here() and sim._here["understudy"] > 1.0:
		_flee(sim)
		return
	if who != "" and sim._here[who] < 0.6 and who != "barnaby":
		return # Reaction time.
	match who:
		"wallace":
			if sim.can_hide() and sim._hide_repeats < 3:
				sim.toggle_hide()
			else:
				_flee(sim)
			return
		"odette":
			if sim.battery > 2.0:
				sim.light_on = true
				sim.beam = true
			else:
				_flee(sim)
			return
	if sim.pippin_count >= 0.0:
		if sim.can_hide() and sim.room != sim._pippin_spot:
			if sim.pippin_count < 4.0:
				sim.toggle_hide()
				return
		elif sim.pippin_count < 9.0:
			for next: String in ObjectiveData.LINKS[sim.room]:
				if ObjectiveData.HIDES.has(next) and next != sim._pippin_spot:
					sim.move(next, false)
					return
			_flee(sim)
			return
	_work(sim, sim.number != 3)


func _flee(sim: ObjectiveSim) -> void:
	var ways: Array = ObjectiveData.LINKS[sim.room]
	sim.move(ways[sim.rng.randi_range(0, ways.size() - 1)], sim.hunter_here() == "wallace")


## Knows where everything is only by checking rooms in turn: goes to the nearest one left.
func _work(sim: ObjectiveSim, slow: bool) -> void:
	if sim.room != _room or sim.time < _since:
		_room = sim.room
		_since = sim.time
	if sim.time - _since < 1.8:
		return
	if sim.busy() or sim.shutting_down:
		return
	if not sim.light_on:
		sim.toggle_light()
	for id: String in sim.items:
		if sim.items[id]["room"] == sim.room and (not id.begins_with("battery") or sim.battery < 50.0):
			if sim.light_on and not (id in sim.job_item_ids() and sim.has_job_item() \
					and ObjectiveData.job(sim.number).get("one_at_a_time", false)):
				sim.pick(id)
				return
	for action: Array in sim.actions():
		if action[0].begins_with("fit"):
			var key: String = sim.items[action[0].get_slice(" ", 1)]["key"]
			if not sim.knows_order or key != sim.fuse_order[sim.fitted.size()]:
				continue
		sim.act(action[0])
		return
	var job := ObjectiveData.job(sim.number)
	var goal: String = job["to"]
	var left := sim.job_item_ids().filter(func(id: String) -> bool: return sim.items[id]["room"] != "")
	if sim.number == 5 and not sim.has_wrench:
		left = ["wrench"]
	if not left.is_empty() and not (job.get("one_at_a_time", false) and sim.has_job_item()):
		left.sort_custom(func(a: String, b: String) -> bool:
			return ObjectiveData.distance(sim.room, sim.items[a]["room"]) \
					< ObjectiveData.distance(sim.room, sim.items[b]["room"]))
		goal = sim.items[left[0]]["room"]
	elif sim.number == 2 and not sim.knows_order:
		goal = "6"
	if goal != sim.room:
		sim.move(ObjectiveData.step_toward(sim.room, goal), slow)
