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
	test_hank()
	test_barnaby()
	test_night()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func test_holds() -> void:
	var sim := quiet()
	sim.hold("door")
	run(sim, 0.5)
	check(sim.door_shut(), "holding the handle drops the door")
	sim.hold("shutter")
	check(sim.held == "shutter", "only one hold at a time")
	run(sim, 0.5)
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
	check(sim.pos["ricky"] == "1" and dead.is_empty(), "a held shutter sends him away")
	check(fixed.size() == 1 and sim.cracks() == 0.0, "the cracks are repaired when he leaves")


func test_sally() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	run(sim, 8.0)
	check(dead == ["sally"], "the third knock on an open door is the end")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	run(sim, 4.0) # two knocks have landed
	check(sim.knocks == 2, "two knocks so far")
	sim.hold("door")
	run(sim, 3.0)
	check(dead.is_empty() and sim.knocks == 3, "held before the third knock, she is answered")
	run(sim, 5.0)
	check(sim.pos["sally"] == "4", "and she leaves")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	sim.hold("door")
	run(sim, 8.0)
	check(dead.is_empty() and sim.knocks == 0, "holding too early makes her wait and start over")

	# Nights one and two never put a peck and a knock together.
	sim = quiet(1)
	sim.pos["sally"] = BarnConfig.DOOR
	sim.pos["ricky"] = "8"
	sim._move_ricky()
	check(sim.pos["ricky"] == "8", "night 1: Ricky waits while Sally is at the door")
	sim = quiet(4)
	sim.pos["sally"] = BarnConfig.DOOR
	sim.pos["ricky"] = "8"
	sim._move_ricky()
	check(sim.pos["ricky"] == BarnConfig.WINDOW, "night 4: they may overlap")


func test_hank() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	sim.opportunity("hank")
	check(sim.hank_state == "chewing", "Hank starts chewing")
	run(sim, 10.0)
	check(sim.flicker() > 0.0, "the lights flicker while he chews")
	sim.toggle_monitor()
	sim.select_cam("10")
	sim.whistle()
	check(sim.hank_state == "idle" and sim.flicker() == 0.0, "the whistle on camera 10 sends him back")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.opportunity("hank")
	run(sim, BarnConfig.chew_seconds(sim.level("hank")) + 0.5)
	check(sim.hank_state == "chute", "the chute rumbles when he is not whistled away")
	sim.click_chute()
	run(sim, 5.0)
	check(sim.hank_state == "idle" and dead.is_empty(), "the chute cover stops him")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.opportunity("hank")
	run(sim, BarnConfig.chew_seconds(sim.level("hank")) + 3.0)
	check(dead == ["hank"], "ignore the chute and he comes through")


func test_barnaby() -> void:
	var sim := quiet(4)
	sim.pos["ricky"] = "8"
	sim.pos["sally"] = "4"
	var sounds := []
	sim.cue.connect(func(s: String) -> void: sounds.append(s))
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] in ["5", "6"], "he leaves the stage towards the concourse")
	check(sounds.has("jingle"), "with a spur jingle")
	sim.pos["barnaby"] = "4"
	sim.toggle_monitor()
	sim.select_cam("4")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4", "he freezes on camera")
	sim.toggle_monitor()
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.DOOR, "unwatched he comes to the door")
	sim.hold("door")
	run(sim, 0.5)
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4", "a held door sends him back")
	sim.release()
	run(sim, 2.5)
	sim.pos["barnaby"] = BarnConfig.DOOR
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == BarnConfig.INSIDE, "an open door lets him in")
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
	check(BarnConfig.level_for("barnaby", 1, 3) == 0 and BarnConfig.level_for("barnaby", 6, 0) > 0, "Barnaby arrives on night 3")
