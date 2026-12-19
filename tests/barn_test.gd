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
	sim._mood_sec = 1e9 # And Sally stays content.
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
	test_barnaby_shut_out()
	test_sally()
	test_paths()
	test_hank()
	test_barnaby()
	test_night()
	test_moth()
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
	run(sim, 120.0)
	check(dead == ["ricky"], "unchecked pecks shatter the glass")
	check(counts.size() == BarnConfig.PECKS_TO_SHATTER + BarnConfig.FREE_PECKS and sim.pecks == BarnConfig.PECKS_TO_SHATTER, "fifteen damaging pecks after the two free taps")
	check(sim.cracks() > 0.0, "the pane is cracked at the end")

	sim = quiet(3)
	dead = killer_of(sim)
	sim.pos["ricky"] = BarnConfig.WINDOW
	sim._peck_timer = 0.1
	run(sim, 45.0)
	check(sim.pecks >= BarnConfig.CRACKS_FROM_PECK and sim.cracks() > 0.0, "cracks start after the 7th peck")
	sim.hold("shutter")
	run(sim, 3.0)
	check(sim.pos["ricky"] == BarnConfig.PERCH and dead.is_empty(), "a held shutter sends him away")
	var kept := sim.pecks
	check(kept >= BarnConfig.CRACKS_FROM_PECK and sim.cracks() > 0.0, "the cracks stay after he leaves")
	sim.release()
	sim._go("ricky", BarnConfig.WINDOW)
	sim._shut_time = 0.0
	sim._peck_timer = 0.1
	run(sim, 25.0)
	check(sim.pecks > kept, "back at the glass, his pecks add to the old cracks")


func test_barnaby_shut_out() -> void:
	var sim := quiet(3)
	sim.pos["barnaby"] = BarnConfig.DOOR
	sim._door_time = 0.0
	sim.hold("door")
	run(sim, 6.0) # about 2 s to drop, then at most 1.5 s more
	check(sim.pos["barnaby"] == BarnConfig.RETREAT["barnaby"], "shut out, Barnaby goes within a moment")


func test_sally() -> void:
	var sim := quiet(3)
	var dead := killer_of(sim)
	sim.pos["sally"] = BarnConfig.DOOR
	sim._knock_timer = BarnConfig.KNOCK_GAP_SEC
	run(sim, BarnConfig.KNOCK_GAP_SEC * 3.0 + 0.5)
	check(dead == ["sally"], "the third knock on an open door is the end")

	for at: String in [BarnConfig.DOOR, "S6"]:
		sim = quiet(3)
		dead = killer_of(sim)
		sim.pos["sally"] = at
		sim.sally_mood = 0.0
		sim.hold("door")
		run(sim, 3.0)
		check(dead.is_empty() and sim.pos["sally"] == BarnConfig.STAGE, "the door shut on her at %s sends her to the stage" % at)
		check(absf(sim.sally_mood - 0.75) < 0.1, "three quarters content (%.2f)" % sim.sally_mood)

	sim = quiet(3)
	sim.pos["sally"] = "S3"
	sim.sally_mood = 0.4
	sim.hold("door")
	run(sim, 3.0)
	check(sim.pos["sally"] == "S3", "the door does nothing to her anywhere else")

	# Ignored, she stays put until her mood is gone, then walks to the door.
	for night: int in [1, 6]:
		var secs := BarnConfig.sally_mood_secs(night)
		for trial in 5:
			sim = quiet(night)
			sim.rng.seed = trial
			sim._mood_sec = 0.0
			var took := 0.0
			while sim.pos["sally"] == BarnConfig.STAGE and took < 60.0:
				sim.tick(0.05)
				took += 0.05
			check(took >= secs.x - 0.2 and took <= secs.y + 0.2, "night %d: she stays content %.1f s" % [night, took])
			var jumps := 0
			while sim.pos["sally"] != BarnConfig.DOOR and jumps < 10:
				var from: String = sim.pos["sally"]
				run(sim, secs.x - 0.5)
				check(sim.pos["sally"] == from, "night %d: she waits at %s until ignored there too" % [night, from])
				var waited := 0.0
				while sim.pos["sally"] == from and waited < 60.0:
					run(sim, 0.1)
					waited += 0.1
				jumps += 1
			check(sim.pos["sally"] == BarnConfig.DOOR, "night %d: then comes to the door (%s)" % [night, sim.pos["sally"]])
	check(BarnConfig.sally_mood_secs(1) == Vector2(20, 30) and BarnConfig.sally_mood_secs(6) == Vector2(5, 8), "20-30 s down to 5-8 s")

	# Looking in on her keeps her where she is and cheers her up.
	sim = quiet(6)
	sim.pos["sally"] = "S2"
	sim.sally_mood = 0.05
	sim.toggle_monitor()
	sim.select_cam(BarnConfig.SPOT_CAM["S2"])
	run(sim, 40.0)
	check(sim.pos["sally"] == "S2" and sim.sally_mood == 1.0, "watched, she stays and is content")
	sim.select_cam("2")
	run(sim, 2.0)
	check(sim.sally_mood < 0.8, "and it runs down again off her camera")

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
	var heard := []
	var shy := quiet(3)
	shy.cue.connect(func(sound: String) -> void: heard.append(sound))
	for i in 5:
		shy.opportunity("sally")
	check(not heard.has("giggle"), "no giggle before she reaches the hall")
	shy.opportunity("sally")
	check(shy.pos["sally"] == "S6" and heard.count("giggle") == 1, "she giggles as she reaches the hall")
	shy.opportunity("sally")
	check(heard.count("giggle") == 1, "once, not again at the door")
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
	check(sim.pos["barnaby"] == "B5" and sim.pos["sally"] == "S6", "both can wait at their last stops")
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
	run(sim, 3.0)
	check(not sim.lights_out(), "the lights are still on before five seconds of chewing")
	run(sim, 3.0)
	check(sim.lights_out(), "after five seconds of chewing the lights go out")
	sim.hold("door")
	run(sim, 3.0)
	check(sim.door_pos == 0.0 and not sim.door_shut(), "and the door will not close")
	sim.release()
	run(sim, 4.0)
	check(sim.flicker() > 0.0, "the lights flicker while he chews")
	sim.toggle_monitor()
	sim.select_cam("14")
	sim.whistle()
	check(sim.hank_state == "chewing", "the whistle does nothing on other cameras")
	sim.select_cam("13")
	sim.whistle()
	check(sim.hank_state == "idle" and sim.flicker() == 0.0 and sim.pos["hank"] == BarnConfig.KENNEL, "the whistle on camera 13 sends him home")
	check(not sim.lights_out(), "the lights come back when he goes")
	sim.toggle_monitor()
	sim.hold("door")
	run(sim, 3.0)
	check(sim.door_shut(), "and the door works again")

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
	sim.pos["ricky"] = "R1" # Sally still on the stage doesn't hold him there.
	for i in BarnConfig.PATHS["barnaby"].size() - 2:
		sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B5", "he walks to the maintenance room")
	check(sounds.size() == 5 and sounds.all(func(x: String) -> bool: return x in ["barnaby_spurs", "barnaby_whistle"]), "one sound at every move: spurs or whistle, never both")
	sim.toggle_monitor()
	sim.select_cam("12")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "B5" and sounds.size() == 5, "he freezes on camera, silent")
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
	check(sounds.size() == 8, "the door, the retreat and coming in each make a sound too")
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


func test_moth() -> void:
	check(quiet(4).moth_at == "" and _moth_run(4, false) == "", "no moth before night 5")
	var sim := quiet(5)
	run(sim, BarnConfig.MOTH_FIRST_SEC + 1.0)
	check(sim.moth_at in BarnConfig.MOTH_LURKS, "he shows up on a single-camera spot")
	var before := sim.moth_charge
	run(sim, 5.0)
	var creep := sim.moth_charge - before
	sim.moth_charge = 0.0
	sim.moth_lit = true
	run(sim, 5.0)
	check(sim.moth_charge > creep * 4.0, "light brings him on much faster")
	run(sim, BarnConfig.moth_lit_secs(5))
	check(sim.moth_at in [BarnConfig.MOTH_HALL, BarnConfig.MOTH_WINDOW], "enough light and he comes to the hall or the glass")
	sim.moth_lit = false
	sim.torch_on = false
	run(sim, BarnConfig.MOTH_LEAVE_SEC + 0.5)
	check(sim.moth_at == "", "light off at the door or glass and he leaves")
	# Flashlight left on: the end.
	var dead := killer_of(sim)
	sim._moth_go(BarnConfig.MOTH_WINDOW)
	sim.torch_on = true
	run(sim, BarnConfig.moth_attack_secs(5) + 0.5)
	check(dead == ["moth"], "a flashlight left on with him at the glass is the end")
	# The shutter keeps the light from him; the door likewise.
	var shut := quiet(6)
	shut._moth_go(BarnConfig.MOTH_WINDOW)
	shut.torch_on = true
	shut.hold("shutter")
	run(shut, 1.2)
	var d2 := killer_of(shut)
	run(shut, 10.0)
	check(d2.is_empty(), "behind the shutter your light does not reach him")
	# Both ways taken: he waits.
	var busy := quiet(5)
	busy.pos["ricky"] = BarnConfig.WINDOW
	busy.pos["sally"] = BarnConfig.DOOR
	busy._moth_go("5")
	busy.moth_charge = 1.0
	busy._moth_approach()
	check(busy.moth_at == "5", "with the door and the glass both taken he stays put")
	# Others cannot take his place.
	var door := quiet(5)
	door._moth_go(BarnConfig.MOTH_HALL)
	check(not door._go("sally", BarnConfig.DOOR), "Sally cannot knock where he stands")


func _moth_run(night: int, _x: bool) -> String:
	var sim := quiet(night)
	run(sim, 120.0)
	return sim.moth_at
