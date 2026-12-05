extends SceneTree
## godot --headless --path . -s tests/run_tests.gd

var _failures := 0
var _checks := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


## A night with rolls disabled, so each test drives characters by hand.
func quiet(night := 1) -> NightSim:
	var sim := NightSim.new()
	sim.start(night)
	sim.rng.seed = 7
	for who: String in sim._roll_timer:
		sim._roll_timer[who] = -100000.0
	return sim


func run(sim: NightSim, seconds: float) -> void:
	for i in roundi(seconds * 20):
		sim.tick(0.05)


func killer_of(sim: NightSim) -> Array:
	var out := []
	sim.died.connect(func(who: String) -> void: out.append(who))
	return out


func _init() -> void:
	test_config()
	test_odette()
	test_wallace()
	test_barnaby()
	test_pippin()
	test_understudy()
	test_power()
	test_save()
	test_soak()
	test_art()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func test_config() -> void:
	check(NightConfig.twitch_seconds() < NightConfig.MAX_MOTION_SEC, "twitch under limit")
	check(NightConfig.jumpscare_seconds() < NightConfig.MAX_MOTION_SEC, "jumpscare under limit")
	check(NightConfig.tilt_seconds() < NightConfig.MAX_MOTION_SEC, "head tilt under limit")
	check(NightConfig.TILT_WAIT_SEC + NightConfig.tilt_seconds() < NightSim.DAZZLE_SEC,
			"Odette finishes tilting before she is dazzled away")
	check(NightConfig.MAX_MOTION_SEC < 1.0, "limit under a second")
	check(NightConfig.level_for("odette", 1, 1) == 1, "no gain at 1 AM")
	check(NightConfig.level_for("odette", 1, 5) == 4, "+3 by 4 AM")
	check(NightConfig.level_for("pippin", 1, 5) == 0, "Pippin off on night 1")
	check(NightConfig.level_for("barnaby", 6, 5) == 11, "Barnaby has no hourly gain")


func test_odette() -> void:
	var sim := quiet()
	sim.pos["odette"] = "LD"
	sim.toggle_light("L")
	run(sim, 1.5)
	check(sim.pos["odette"] == "LD", "1.5 s of light is not enough")
	run(sim, 0.7)
	check(sim.pos["odette"] == "1B", "2 s of light dazzles Odette")
	sim = quiet()
	var killed := killer_of(sim)
	sim.pos["odette"] = "LD"
	sim.toggle_door("L")
	sim.opportunity("odette")
	run(sim, 20)
	check(sim.pos["odette"] == "LD", "a shut door only blocks Odette")
	sim.toggle_door("L")
	sim.opportunity("odette")
	sim.toggle_monitor()
	check(killed.is_empty(), "no strike on raising the monitor")
	sim.toggle_monitor()
	check(killed == ["odette"], "Odette strikes when the monitor drops")


func test_wallace() -> void:
	var sim := quiet()
	sim.pos["wallace"] = "7B"
	sim.opportunity("wallace")
	check(sim.pos["wallace"] == "RD", "Wallace reaches the right door")
	sim.toggle_door("R")
	run(sim, 5.5)
	check(sim.pos["wallace"] == "RD", "Wallace waits at least 6 s")
	run(sim, 7)
	check(sim.pos["wallace"] == "6", "Wallace leaves a shut door within 12 s")
	sim = quiet()
	var killed := killer_of(sim)
	sim.pos["wallace"] = "RD"
	sim.opportunity("wallace")
	run(sim, 21)
	check(killed == ["wallace"], "Wallace strikes after 20 s inside")


func test_barnaby() -> void:
	var sim := quiet()
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "1A", "Barnaby leaves the stage last")
	sim.pos["barnaby"] = "1B"
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4A", "Barnaby takes the West Hall")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4B", "then the West Corner")
	sim.toggle_monitor()
	sim.select_cam("4B")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4B", "watching freezes Barnaby")
	sim.toggle_monitor()
	sim.toggle_door("R")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "IN", "the right door does not stop him: he comes in on the left")
	sim = quiet()
	sim.pos["barnaby"] = "4B"
	sim.toggle_door("L")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "4A", "shut left door sends Barnaby back")
	sim.pos["barnaby"] = "4B"
	sim.toggle_door("L")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "IN", "unwatched and open lets Barnaby in")
	sim = quiet()
	sim.pos["barnaby"] = "4B"
	sim.pos["odette"] = "4A"
	sim.toggle_door("L")
	sim.opportunity("barnaby")
	check(sim.pos["barnaby"] == "1B", "no hallway deadlock with Odette")


func test_pippin() -> void:
	var sim := quiet(2)
	sim.opportunity("pippin")
	check(sim.pippin_state == "hiding", "Pippin hides")
	sim.toggle_monitor()
	sim.select_cam("6") # Audio only: he never hides there.
	sim.click_pippin()
	check(sim.pippin_state == "hiding", "wrong camera does not find him")
	sim.select_cam(sim.pos["pippin"])
	sim.click_pippin()
	check(sim.pippin_state == "idle" and sim.pos["pippin"] == "3", "clicking finds Pippin")
	sim.opportunity("pippin")
	check(sim.pippin_state == "idle", "20 s between rounds")
	# Any camera but the audio-only one; the stage only when nobody else is on it.
	var rooms := {}
	for i in 400:
		var s2 := NightSim.new()
		s2.rng.seed = i
		s2.start(2)
		if i % 2 == 0:
			for who: String in ["odette", "wallace", "barnaby"]:
				s2.pos[who] = "4A" if who == "odette" else ("7A" if who == "wallace" else "4B")
		s2.opportunity("pippin")
		rooms[s2.pos["pippin"]] = true
		if s2.pos["pippin"] == "1A":
			check(s2.occupant("1A") == "pippin" and ["odette", "wallace", "barnaby"].all(
					func(who: String) -> bool: return s2.pos[who] != "1A"), "Pippin hides on the stage only alone")
			s2.pos["barnaby"] = "1B"
			s2._go("barnaby", ["1A"])
			check(s2.pos["barnaby"] == "1B", "nobody walks onto the stage while Pippin hides there")
	check(not rooms.has("6") and rooms.size() >= 7, "Pippin hides on any video camera: %s" % [rooms.keys()])

	sim = quiet(2)
	var killed := killer_of(sim)
	sim.opportunity("pippin")
	run(sim, 60)
	check(killed.is_empty() and sim.pippin_state == "idle", "hiding still survives")

	for mistake: String in ["monitor", "light", "touch"]:
		sim = quiet(2)
		killed = killer_of(sim)
		sim.opportunity("pippin")
		while sim.pippin_state == "hiding":
			sim.tick(0.05)
		if mistake == "monitor":
			sim.toggle_monitor()
		elif mistake == "light":
			sim.toggle_light("L")
		run(sim, 3.2)
		if mistake == "touch":
			sim.toggle_door("L")
		check(killed == ["pippin"], "Pippin catches: " + mistake)


func test_understudy() -> void:
	for side in [-1, 1]:
		for safe in [true, false]:
			var sim := quiet(6)
			var killed := killer_of(sim)
			sim.understudy_state = "booth"
			sim.understudy_side = side
			run(sim, 1.0)
			sim.pan = -side if safe else side
			run(sim, 3.0)
			check(killed.is_empty() == safe, "Understudy side %d safe %s" % [side, safe])
	var sim := quiet(6)
	sim.toggle_monitor()
	sim.understudy_state = "cam"
	sim.select_cam("5")
	run(sim, 1.0)
	sim.select_cam("1A")
	check(sim.understudy_state == "none", "leaving cam 5 quickly cancels the visit")
	sim.understudy_state = "cam"
	sim.select_cam("5")
	run(sim, 2.0)
	sim.toggle_monitor()
	check(sim.understudy_state == "booth", "staring guarantees a visit")


func test_power() -> void:
	var sim := quiet(1)
	run(sim, 100)
	check(absf(sim.power - 91.0) < 0.01, "idle drain night 1")
	check(absf(NightConfig.drain_per_second(6, 1) * 540 - 62.1) < 0.01, "idle drain night 6")
	var killed := killer_of(sim)
	sim.toggle_door("L")
	sim.power = 0.01
	run(sim, 1)
	check(sim.blackout and not sim.door["L"], "blackout opens doors")
	run(sim, 20)
	check(killed == ["barnaby"], "Barnaby attacks after blackout")
	sim = quiet()
	var wins := []
	sim.won.connect(func() -> void: wins.append(1))
	sim.time = 539.0
	sim.power = 0.01
	run(sim, 2)
	check(wins.size() == 1, "6 AM beats the blackout")


func test_save() -> void:
	var path := "user://test_save.json"
	DirAccess.remove_absolute(path)
	check(SaveData.load_unlocked(path) == 1, "fresh save")
	SaveData.complete_night(1, path)
	check(SaveData.load_unlocked(path) == 2, "night 2 unlocks")
	SaveData.reach_objective(2, path)
	SaveData.add_memo(3, path)
	SaveData.add_memo(3, path)
	var save := SaveData.load_all(path)
	check(save["pending"] == 2 and save["unlocked"] == 2 and save["memos"] == [3], "objective checkpoint and memos")
	SaveData.complete_night(6, path)
	check(SaveData.load_all(path)["pending"] == 0 and SaveData.load_all(path)["memos"] == [3], "checkpoint clears, memos stay")
	SaveData.complete_night(1, path)
	check(SaveData.load_unlocked(path) == 6, "replays never lock nights")
	DirAccess.remove_absolute(path)


## Hands-off nights: no errors, no shared rooms, and every night ends.
func test_soak() -> void:
	for night in range(1, 7):
		for run_seed in 40:
			var sim := NightSim.new()
			sim.start(night)
			sim.rng.seed = run_seed
			var clash := false
			while not sim.over:
				sim.tick(0.1)
				var seen := {}
				for who: String in sim.pos:
					var room: String = sim.pos[who]
					if room not in ["1A", "IN"]:
						clash = clash or seen.has(room)
						seen[room] = true
			check(not clash, "one per room, night %d seed %d" % [night, run_seed])


## Every picture the rules can ask for must exist, including twitch poses.
func test_art() -> void:
	var missing := {}
	var seen := {}
	for night in range(1, 7):
		for run_seed in 60:
			var sim := NightSim.new()
			sim.start(night)
			sim.rng.seed = run_seed
			sim.door = {"L": true, "R": true}
			while sim.time < 530.0:
				sim.power = 100.0
				sim.over = false
				sim.tick(0.5)
				if fmod(sim.time, 3.0) < 0.5:
					sim.toggle_monitor()
				for cam: String in NightSim.CAMS:
					if cam == "6":
						continue
					var cast: Array = sim.pos.keys().filter(
							func(who: String) -> bool: return sim.pos[who] == cam)
					if cam == "5" and sim.understudy_state == "cam":
						cast.append("understudy")
					var key := cam + str(cast)
					if seen.has(key):
						continue
					seen[key] = true
					for mover: String in [""] + cast:
						var path := NightView.cam_path(cam, cast, mover)
						if not ResourceLoader.exists(path):
							missing[path] = true
	for cam: String in NightConfig.POSTER_CAMS:
		for names: Array in ([[], ["odette"], ["barnaby"]] if cam != "7A" else [[], ["wallace"]]) + [["pippin"]]:
			for mover: String in [""] + names:
				for paper: String in ["missing", "news"]:
					var path := NightView.cam_path(cam, names, mover, paper)
					if not ResourceLoader.exists(path):
						missing[path] = true
	for night in range(1, NightConfig.NIGHT_COUNT + 1):
		var lines := NightView.call_lines(night)
		check(lines.is_empty() == (night == 6), "nights 1 to 5 have a call")
		for i in lines.size() - 1:
			check(lines[i][0] + lines[i][1] <= lines[i + 1][0], "subtitles in order, night %d" % night)
	check(missing.is_empty(), "camera images missing: %s" % [missing.keys()])
	for state in 16:
		var light := bool(state & 2)
		if light or not state & 4:
			var path := NightView.booth_path(state & 1, light, state & 4, state & 8)
			check(ResourceLoader.exists(path), path)
			if state & 4:
				for frame in NightConfig.TILT_FRAMES:
					path = NightView.booth_path(state & 1, light, true, state & 8, frame)
					check(ResourceLoader.exists(path), path)
	for who: String in NightView.CAST_ORDER:
		for frame in NightConfig.JUMPSCARE_FRAMES:
			var path := NightView.jumpscare_path(who, frame)
			check(ResourceLoader.exists(path), path)
	var booth_buttons := NightView.load_rects("res://assets/booth_buttons.json")
	check(booth_buttons.size() == 5 and booth_buttons.has("nose"), "booth buttons, and Barnaby's nose on the poster")
	var spots := NightView.load_rects("res://assets/pippin_spots.json")
	check(NightSim.HIDE_ROOMS.all(func(cam: String) -> bool: return spots.has(cam)), "Pippin can be clicked on every camera he hides on")
	for spot: Rect2 in NightView.load_rects("res://assets/pippin_spots.json").values():
		for id: String in NightView.MAP:
			check(not spot.intersects(NightView.MAP[id]), "map clear of Pippin")
	var corner := NightView.through_lens(NightView.VIEW)
	check(corner.is_equal_approx(NightView.VIEW), "lens keeps the corners")
	check(NightView.MAP.keys().all(func(id: String) -> bool: return id in NightSim.CAMS) \
			and NightView.MAP.size() == NightSim.CAMS.size(), "every camera is on the map")
