extends SceneTree
## Sounds exist, loop, and match the game's state; the real mix is recorded.
## godot --path . -s tests/audio_test.gd -- <output folder>

var _failures := 0
var _checks := 0
var _record := AudioEffectRecord.new()


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func _initialize() -> void:
	_run()


func wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func _run() -> void:
	TestWindow.fit(root)
	test_files()
	test_cues()
	test_save()
	Sfx.quiet()
	await process_frame
	AudioServer.add_bus_effect(0, _record) # After the limiter: what you hear.
	await test_night()
	await test_call()
	await test_objective()
	await test_mic()
	await test_mix(OS.get_cmdline_user_args()[0])
	print("%d checks, %d failures" % [_checks, _failures])
	Sfx.quiet(true)
	await process_frame
	quit(1 if _failures else 0)


## Every sound name in the scripts has a file, and every file is used.
func test_files() -> void:
	var code := ""
	for file in DirAccess.get_files_at("res://scripts"):
		if file.ends_with(".gd"):
			code += FileAccess.get_file_as_string("res://scripts/" + file)
	var used := {}
	var find := RegEx.create_from_string('"([a-z_]+)"')
	for hit in find.search_all(code):
		used[hit.get_string(1)] = true
	for who: String in ["odette", "wallace", "pippin", "barnaby", "understudy"]:
		used["scare_" + who] = true
	for night in range(1, 6):
		used["call_%d" % night] = true
		var lines := NightView.call_lines(night)
		var length: float = load(Sfx.path("call_%d" % night)).get_length()
		# The first night's call has all the rules to give, and may run on past 1 AM.
		var limit := NightConfig.HOUR_LENGTH_SEC * (1.25 if night == 1 else 1.0)
		check(length > lines[-1][0] + lines[-1][1] and length < limit,
				"call %d fits its subtitles and its time" % night)
	var files := 0
	for file in DirAccess.get_files_at(Sfx.DIR):
		if file.ends_with(".wav"):
			files += 1
			check(used.has(file.get_basename()), "unused sound " + file)
	check(files >= 55, "sounds are there")
	var played := RegEx.create_from_string('(?:Sfx\\.play\\(|loops\\[|\\{)"([a-z_]+)"(?=[,)\\]:])')
	for hit in played.search_all(code):
		var sound := hit.get_string(1)
		if hit.get_string(0).begins_with("Sfx") or sound.ends_with("_loop"):
			check(ResourceLoader.exists(Sfx.path(sound)), "missing sound " + sound)
	for who: String in ["odette", "wallace", "pippin", "barnaby", "understudy"]:
		check(ResourceLoader.exists(Sfx.path("scare_" + who)), "scare of " + who)
		var scare: AudioStream = load(Sfx.path("scare_" + who))
		check(scare.get_length() < 2.0, "scare of %s is short" % who)


## Every bracketed caption the rules can send has a sound.
func test_cues() -> void:
	var find := RegEx.create_from_string('(?:cue\\.emit|_pippin_done|say)\\("(\\[[^"]*)"|_warn\\("[a-z]+", "([^"]*)"')
	var seen := 0
	for file: String in ["night_sim", "objective_sim", "objective_view"]:
		for hit in find.search_all(FileAccess.get_file_as_string("res://scripts/%s.gd" % file)):
			var text := hit.get_string(1) + hit.get_string(2)
			if text.begins_with("[%s, from"):
				continue # The template; its texts are the _warn calls.
			seen += 1
			var cue := Sfx.find_cue(text)
			check(not cue.is_empty() and ResourceLoader.exists(Sfx.path(cue[1])), "no sound for " + text)
	check(seen >= 24, "found the captions (%d)" % seen)


func test_save() -> void:
	var path := "user://audio_test_save.json"
	DirAccess.remove_absolute(path)
	check(SaveData.load_all(path)["volume"] == 100, "default volume")
	SaveData.set_volume(40, path)
	SaveData.complete_night(1, path)
	check(SaveData.load_all(path)["volume"] == 40 and SaveData.load_unlocked(path) == 2, "volume is kept")
	DirAccess.remove_absolute(path)


func quiet_night() -> NightView:
	var view := NightView.new()
	view.sim.start(1)
	for who: String in view.sim._roll_timer:
		view.sim._roll_timer[who] = -100000.0
	root.add_child(view)
	return view


func test_night() -> void:
	var view := quiet_night()
	await wait(0.4)
	check("booth_loop" in Sfx.playing() and "static_loop" not in Sfx.playing(), "booth hum")
	view.sim.toggle_door("L")
	view.sim.toggle_light("R")
	await wait(0.1)
	check("door_shut" in Sfx.playing() and "light_loop" in Sfx.playing(), "door and light")
	check(Sfx._me._loops["light_loop"]["player"].bus == &"Pan4", "right light is on the right")
	view.toggle_monitor()
	view.sim.pos["wallace"] = "6"
	view.look_at_cam("6")
	await wait(0.6)
	check("pans_loop" in Sfx.playing() and "cctv_loop" in Sfx.playing(), "pans on cam 6")
	view.paused = true
	await wait(0.1)
	var loop: AudioStreamPlayer = Sfx._me._loops["booth_loop"]["player"]
	var at := loop.get_playback_position()
	check(loop.stream_paused, "pausing holds the sound")
	await wait(0.2)
	view.paused = false
	await wait(0.1)
	check(not loop.stream_paused and loop.get_playback_position() >= at, "and unpausing resumes it")
	view.toggle_monitor()
	view.sim.pos["wallace"] = NightSim.RIGHT_DOOR
	await wait(0.5)
	check("breath_loop" in Sfx.playing() and "pans_loop" not in Sfx.playing(), "Wallace breathes at the door")
	view.sim._die("wallace")
	await wait(0.2)
	check(Sfx.playing() == ["scare_wallace"], "a jumpscare silences the rest: %s" % [Sfx.playing()])
	view.queue_free()
	Sfx.quiet(true)
	view = quiet_night()
	view.sim.power = 0.001
	await wait(0.5)
	check("bell_dark" in Sfx.playing() and "power_down" in Sfx.playing()
			and "blackout_loop" in Sfx.playing() and "booth_loop" not in Sfx.playing(), "blackout")
	view.queue_free()
	Sfx.quiet(true)
	await process_frame


func test_call() -> void:
	var view := NightView.new()
	view.sim.start(1)
	view.with_call = true
	root.add_child(view)
	await wait(0.3)
	check("call_1" in Sfx.playing() and view.subtitle() == "", "the phone rings first")
	view._call_time = 5.5
	check(view.subtitle().begins_with("Hello?"), "then there are subtitles")
	var player: AudioStreamPlayer = Sfx._me._shots.filter(
			func(p: AudioStreamPlayer) -> bool: return p.get_meta("sound") == "call_1")[0]
	view.paused = true
	await wait(0.1)
	var at := view._call_time
	check(player.stream_paused, "pausing holds the call")
	await wait(0.2)
	check(view._call_time == at, "and its subtitles")
	view.paused = false
	await wait(0.1)
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = NightView.MUTE_BUTTON.get_center()
	view._gui_input(click)
	await wait(0.1)
	check("call_1" not in Sfx.playing() and not view.on_call(), "the call can be muted")
	# The papers: notice first, newspaper only afterwards, gone on the next camera.
	var told := []
	view.notice_seen.connect(func() -> void: told.append(1))
	NightView.always_poster = true
	view.toggle_monitor()
	view.look_at_cam("4A")
	check(view.poster == "missing", "the notice comes first")
	await wait(0.8)
	check(told.size() == 1, "seeing it is remembered once")
	var kinds := {}
	for i in 60:
		view.look_at_cam("7A")
		kinds[view.poster] = true
	check(kinds.size() == 2 and kinds.has("news"), "then the newspaper can appear")
	view.look_at_cam("1A")
	check(view.poster == "", "never in other rooms")
	NightView.always_poster = false
	var seen := 0
	for i in 20000:
		view.look_at_cam("4B")
		seen += int(view.poster != "")
	check(seen > 120 and seen < 290, "about one look in a hundred (%d of 20000)" % seen)
	view.queue_free()
	Sfx.quiet(true)
	await process_frame


func test_objective() -> void:
	var view := ObjectiveView.new()
	view.save_path = "user://audio_test_save.json"
	view.sim.rng.seed = 3
	view.sim.start(3)
	root.add_child(view)
	await wait(0.2)
	check("six_am" in Sfx.playing() and "roam_loop" not in Sfx.playing(), "6 AM chime")
	view.advance(ObjectiveView.LIT_SEC)
	await wait(0.4)
	check("power_down" in Sfx.playing() and "roam_loop" in Sfx.playing(), "the power cut")
	view.sim.toggle_light()
	view.sim.move("7B", false)
	for i in 3:
		await process_frame
	check("flashlight" in Sfx.playing() and "step_quick" in Sfx.playing(), "flashlight and steps")
	await wait(1.4)
	view.sim._start_count()
	await wait(0.2)
	check("pippin_count" in Sfx.playing(), "Pippin counts")
	view._on_memo(3)
	await wait(0.1)
	var count: AudioStreamPlayer = Sfx._me._held.filter(
			func(p: AudioStreamPlayer) -> bool: return p.get_meta("sound") == "pippin_count")[0]
	check(count.stream_paused and "paper" in Sfx.playing(), "reading a memo pauses the count")
	view.memo_text = ""
	await wait(0.1)
	check(not count.stream_paused, "the count goes on afterwards")
	view.sim.room = "4A" # Ways: Studio Floor, Playroom, Prop Store, West Corner.
	check(view._side_of("[pans rattle, from the Studio Floor]") == -1.0
			and view._side_of("[pans rattle, from the West Corner]") == 1.0
			and view._side_of("[a bell, right behind you]") == 0.0, "sounds come from their doorway's side")
	view.sim._win()
	await wait(0.4)
	check("done" in Sfx.playing() and "roam_loop" not in Sfx.playing()
			and "pippin_count" not in Sfx.playing(), "finishing")
	view.queue_free()
	Sfx.quiet(true)
	DirAccess.remove_absolute("user://audio_test_save.json")
	await process_frame


func record(seconds: float, what: Callable) -> Dictionary:
	_record.set_recording_active(true)
	what.call()
	await wait(seconds)
	_record.set_recording_active(false)
	var wav := _record.get_recording()
	Sfx.quiet(true)
	await wait(0.1)
	var data := wav.data
	var left := 0.0
	var right := 0.0
	var peak := 0.0
	for i in range(0, data.size() - 3, 4):
		var l := data.decode_s16(i) / 32768.0
		var r := data.decode_s16(i + 2) / 32768.0
		left += l * l
		right += r * r
		peak = maxf(peak, maxf(absf(l), absf(r)))
	var n := maxf(data.size() / 4.0, 1.0)
	return {"wav": wav, "l": linear_to_db(sqrt(left / n) + 1e-6), "r": linear_to_db(sqrt(right / n) + 1e-6), "peak": peak}


## How bright a recording is: the size of sample-to-sample steps next to its level.
func brightness(take: Dictionary) -> float:
	var data: PackedByteArray = take["wav"].data
	var steps := 0.0
	var all := 0.0
	for i in range(0, data.size() - 7, 4):
		var a := data.decode_s16(i) / 32768.0
		var b := data.decode_s16(i + 4) / 32768.0
		steps += (b - a) * (b - a)
		all += a * a
	return sqrt(steps / maxf(all, 1e-9))


func test_mic() -> void:
	Sfx.mic(false)
	var clean := await record(1.0, func() -> void: Sfx.play("static_loop"))
	Sfx.mic(true)
	var taped := await record(1.0, func() -> void: Sfx.play("static_loop"))
	print("static through the mic: brightness %.2f -> %.2f, level %.1f -> %.1f dB" % [
			brightness(clean), brightness(taped), clean["l"], taped["l"]])
	check(brightness(taped) < brightness(clean) * 0.7, "the microphone is dull")
	var view := quiet_night()
	await wait(0.1)
	var bus := AudioServer.get_bus_index("Mic")
	check(not AudioServer.is_bus_bypassing_effects(bus), "the booth is heard through the camcorder")
	view.toggle_monitor()
	await wait(0.1)
	check(AudioServer.is_bus_bypassing_effects(bus), "the monitor is not")
	view.sim._die("odette")
	await wait(0.1)
	check(not AudioServer.is_bus_bypassing_effects(bus), "jumpscares are")
	view.queue_free()
	Sfx.quiet(true)
	await process_frame


func test_mix(out: String) -> void:
	Sfx.mic(true)
	var levels := {}
	var left := await record(1.5, func() -> void: Sfx.cue("[pages rustle, left]"))
	var right := await record(1.5, func() -> void: Sfx.cue("[something heavy drags, right]"))
	check(left["l"] > left["r"] + 6.0 and right["r"] > right["l"] + 6.0, "left and right")
	levels["pages left"] = left
	levels["drag right"] = right
	for who: String in ["odette", "wallace", "pippin", "barnaby", "understudy"]:
		levels["scare " + who] = await record(1.0, func() -> void: Sfx.play("scare_" + who))
	for state: Array in [["booth", {}], ["monitor", {"monitor_up": true}]]:
		var view := quiet_night()
		for key: String in state[1]:
			view.sim.set(key, state[1][key])
		await wait(0.5)
		levels[state[0]] = await record(1.5, func() -> void: pass)
		Sfx.mic(true)
		view.queue_free()
		Sfx.quiet(true)
	for set_of: Array in [["title", {"music_loop": -8.0}], ["roaming", {"roam_loop": -9.0, "camcorder_loop": -22.0, "mic_loop": -19.0}],
			["hunter here", {"roam_loop": -9.0, "camcorder_loop": -22.0, "heart_loop": -4.0, "breath_loop": -6.0}],
			["blackout", {"blackout_loop": -4.0, "heart_loop": -10.0}]]:
		levels[set_of[0]] = await record(3.0, func() -> void: Sfx.ambience(set_of[1]))
	levels["pile-up"] = await record(1.0, func() -> void:
		for who: String in ["odette", "wallace", "pippin", "barnaby"]:
			Sfx.play("scare_" + who))
	for what: String in levels:
		var l: Dictionary = levels[what]
		print("%-16s left %6.1f dB  right %6.1f dB  peak %.2f" % [what, l["l"], l["r"], l["peak"]])
		check(l["peak"] > 0.01 and l["peak"] < 0.95, "%s is audible and does not clip" % what)
	for what: String in ["booth", "roaming"]:
		check(levels["scare odette"]["l"] > levels[what]["l"] + 12.0, "jumpscares stand out from " + what)
	levels["title"]["wav"].save_to_wav(out.path_join("mix_title.wav"))
