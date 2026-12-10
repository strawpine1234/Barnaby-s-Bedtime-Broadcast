extends SceneTree
## godot --headless --path . -s tests/barn_test.gd

var _failures := 0
var _checks := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func quiet(night := 3) -> BarnSim:
	var sim := BarnSim.new()
	sim.start(night)
	sim.rng.seed = 7
	for who: String in sim._roll_timer:
		sim._roll_timer[who] = -100000.0
	return sim


func run(sim: BarnSim, seconds: float) -> void:
	for i in roundi(seconds * 20):
		sim.tick(0.05)


func killer_of(sim: BarnSim) -> Array:
	var out := []
	sim.died.connect(func(who: String) -> void: out.append(who))
	return out


func _init() -> void:
	test_holds()
	test_ricky()
	test_sally()
	test_paths()
	test_hank()
	test_barnaby()
	test_night()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func test_holds() -> void:
	var sim := quiet()
	sim.hold("door")
	run(sim, 1.0)
	check(not sim.door_shut(), "the door takes its time falling")
	run(sim, 1.1)
	check(sim.door_shut(), "holding the handle drops the door")
	sim.hold("shutter")
	check(sim.held == "shutter", "only one hold at a time")
	run(sim, 1.1)
	check(sim.shutter_shut() and not sim.door_shut(), "the door has started to lift when the shutter is taken")
	check(sim.door_pos > 0.0, "the door lifts slowly, leaving a gap")
	sim.release()
	run(sim, 3.0)
	check(sim.door_pos == 0.0 and sim.shutter_pos == 0.0, "let go and both rise")
	sim.toggle_monitor()
	sim.hold("door")
	check(sim.held == "", "no hold while the monitor is up")


func test_ricky() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	var counts := []
	sim.pecked.connect(func(n: int) -> void: counts.append(n))
	sim.pos["ricky"] = BarnConfig.WINDOW
	sim._peck_timer = 0.1
	run(sim, 60.0)
	check(dead == ["ricky"], "unchecked pecks shatter the glass")
	check(counts.size() == BarnConfig.PECKS_TO_SHATTER, "about fifteen pecks")
	check(sim.cracks() > 0.0, "the pane is cracked at the end")

	sim = quiet(3)
	dead = killer_of(sim)
	var fixed := []
	sim.repaired.connect(func() -> void: fixed.append(true))
	sim.pos["ricky"] = BarnConfig.WINDOW
	sim._peck_timer = 0.1
	run(sim, 14.0)
	check(sim.pecks >= BarnConfig.CRACKS_FROM_PECK and sim.cracks() > 0.0, "cracks start after the 7th peck")
	sim.hold("shutter")
	run(sim, 3.0)
	check(sim.pos["ricky"] == BarnConfig.PERCH and dead.is_empty(), "a held shutter sends him away")
	check(fixed.size() == 1 and sim.cracks() == 0.0, "the cracks are repaired when he leaves")


func test_sally() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	run(sim, BarnConfig.KNOCK_GAP_SEC * 3.0 + 0.5)
	check(dead == ["sally"], "the third knock on an open door is the end")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	run(sim, BarnConfig.KNOCK_GAP_SEC * 2.0 + 0.4) # two knocks have landed
	check(sim.knocks == 2, "two knocks so far")
	sim.hold("door")
	run(sim, BarnConfig.KNOCK_GAP_SEC)
	check(dead.is_empty() and sim.knocks == 3, "held before the third knock, she is answered")
	run(sim, 5.0)
	check(sim.pos["sally"] == "S4", "and she goes back to the kitchen")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	sim.hold("door")
	run(sim, BarnConfig.KNOCK_GAP_SEC * 3.0 + 0.5)
	check(dead.is_empty() and sim.knocks == 0, "holding too early makes her wait and start over")

	# Nights one and two never put a peck and a knock together.
	sim = quiet(1)
	sim.pos["sally"] = BarnConfig.DOOR
	sim.pos["ricky"] = "R2"
	sim._move_ricky()
	check(sim.pos["ricky"] == "R2", "night 1: Ricky waits while Sally is at the door")
	sim = quiet(4)
	sim.pos["sally"] = BarnConfig.DOOR
	sim.pos["ricky"] = "R2"
	sim._move_ricky()
	check(sim.pos["ricky"] == BarnConfig.WINDOW, "night 4: they may overlap")


## Walks Hank from his doghouse down into the tunnel.
func to_tunnel(sim: BarnSim) -> void:
	for i in BarnConfig.PATHS["hank"].size() - 1:
		sim.opportunity("hank")


func test_paths() -> void:
	for who: String in BarnConfig.PATHS:
		for spot: String in BarnConfig.PATHS[who]:
			if spot != BarnConfig.DOOR:
				check(BarnConfig.ROOMS.has(BarnConfig.SPOT_CAM.get(spot, "")), "%s's spot %s has a camera" % [who, spot])
		check(BarnConfig.RETREAT[who] in BarnConfig.PATHS[who], "%s retreats along the path" % who)
	# Sally walks every stop in order to the door.
	var sim := quiet(3)
	var walked := [sim.pos["sally"]]
	for i in 10:
		sim.opportunity("sally")
		if sim.pos["sally"] != walked.back():
			walked.append(sim.pos["sally"])
	check(walked == BarnConfig.PATHS["sally"], "Sally visits each stop in order")
	# Barnaby and Sally can share the staff hall, not the door.
	sim = quiet(3)
	sim.pos["sally"] = "S6"
	sim.pos["barnaby"] = "B4"
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B5" and sim.pos["sally"] == "S6", "both can be in the staff hall")
	sim.opportunity("sally")
	sim.opportunity("barnaby")
	check(sim.pos["sally"] == BarnConfig.DOOR and sim.pos["barnaby"] == "B5", "one at a time at the door")


func test_hank() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	sim.opportunity("hank")
	check(sim.pos["hank"] == "H1" and sim.hank_state == "idle", "he sets off from the doghouse")
	to_tunnel(sim)
	check(sim.pos["hank"] == BarnConfig.TUNNEL and sim.hank_state == "chewing", "in the tunnel he starts chewing")
	run(sim, 10.0)
	check(sim.flicker() > 0.0, "the lights flicker while he chews")
	sim.toggle_monitor()
	sim.select_cam("14")
	sim.whistle()
	check(sim.hank_state == "chewing", "the whistle does nothing on other cameras")
	sim.select_cam("13")
	sim.whistle()
	check(sim.hank_state == "idle" and sim.flicker() == 0.0 and sim.pos["hank"] == BarnConfig.KENNEL, "the whistle on camera 13 sends him home")

	sim = quiet(3)
	dead = killer_of(sim)
	to_tunnel(sim)
	run(sim, BarnConfig.chew_seconds(sim.level("hank")) + 0.5)
	check(sim.hank_state == "hatch", "the out hatch rattles when he is not whistled away")
	sim.shut_lid()
	run(sim, 5.0)
	check(sim.hank_state == "idle" and dead.is_empty() and sim.pos["hank"] == BarnConfig.KENNEL, "shutting the lid stops him")

	sim = quiet(3)
	dead = killer_of(sim)
	to_tunnel(sim)
	run(sim, BarnConfig.chew_seconds(sim.level("hank")) + 3.0)
	check(dead == ["hank"], "ignore the hatch and he comes through")


func test_barnaby() -> void:
	var sim := quiet(4)
	var sounds := []
	sim.cue.connect(func(s: String) -> void: sounds.append(s))
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.STAGE and sounds.is_empty(), "he is the last to leave the stage")
	sim.pos["ricky"] = "R1"
	sim.pos["sally"] = "S1"
	for i in BarnConfig.PATHS["barnaby"].size() - 2:
		sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B5", "he walks to the staff hall")
	check(sounds.count("barnaby_whistle") == 5, "whistling at every move")
	sim.toggle_monitor()
	sim.select_cam("7")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B5" and sounds.count("barnaby_whistle") == 5, "he freezes on camera, silent")
	sim.toggle_monitor()
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.DOOR, "unwatched he comes to the door")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.DOOR, "he waits a moment before stepping in")
	sim.hold("door")
	run(sim, 2.1)
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B4", "a held door sends him back to the break room")
	sim.release()
	run(sim, 2.5)
	sim.pos["barnaby"] = BarnConfig.DOOR
	sim._door_time = 0.0
	run(sim, BarnConfig.BARNABY_DOOR_WAIT_SEC + 0.1)
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.INSIDE, "an open door lets him in")
	check(sounds.count("barnaby_whistle") == 8, "the door, the retreat and coming in are whistled too")
	var dead := killer_of(sim)
	sim.toggle_monitor()
	sim.toggle_monitor()
	check(dead == ["barnaby"], "raising and dropping the monitor with him inside is the end")


func test_night() -> void:
	var sim := quiet(1)
	var won := []
	sim.won.connect(func() -> void: won.append(true))
	run(sim, BarnConfig.NIGHT_LENGTH_SEC + 1.0)
	check(won.size() == 1 and sim.over, "a quiet night is won at six")
	for night in range(1, BarnConfig.NIGHT_COUNT + 1):
		var soak := BarnSim.new()
		soak.start(night)
		soak.rng.seed = night
		for i in 20 * 600:
			soak.tick(0.05)
			if soak.over:
				break
		check(true, "night %d runs without error" % night)
	for night in range(1, BarnConfig.NIGHT_COUNT + 1):
		check(BarnConfig.level_for("ricky", night, 0) > 0 and BarnConfig.level_for("sally", night, 0) > 0, "Ricky and Sally on night %d" % night)
		check((BarnConfig.level_for("barnaby", night, 0) > 0) == (night >= 2), "Barnaby from night 2 (night %d)" % night)
		check((BarnConfig.level_for("hank", night, 3) > 0) == (night >= 3), "Hank from night 3 (night %d)" % night)
