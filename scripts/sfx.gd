class_name Sfx
extends Node
## Plays the sounds made by tools/make_audio.py. Call the static functions; the
## node that does the work adds itself to the tree the first time.

const DIR := "res://assets/audio/"
const SILENT_DB := -60.0
const FADE_PER_SEC := 4.0 ## Of full loudness: loops take a quarter second.
const PAN_STEPS := 5 ## Buses from hard left to hard right.

## The first phrase found in a caption decides its sound: [phrase, sound, dB].
const CUES := [
	["bell rings in the dark", "bell_dark", 0.0],
	["bell rings once", "bell", -4.0],
	["bell, right behind you", "bell_near", 0.0],
	["bell, much closer", "bell_near", -1.0],
	["bell tries to ring", "bell_dead", 0.0],
	["pages rustle", "pages", -2.0],
	["wings retreat", "wings", 0.0],
	["pans clatter", "pans", -9.0],
	["pans rattle", "pans", -5.0],
	["heavy drags", "drag", -3.0],
	["dragging stops", "drag_stop", -1.0],
	["dragging fades", "drag_away", -1.0],
	["cloth drips", "drip", 0.0],
	["Pippin giggles", "giggle", -3.0],
	["One... two...", "pippin_count", 0.0],
	["Ready or not", "pippin_ready", 0.0],
	["You found me", "pippin_found", -2.0],
	["You win", "pippin_win", -2.0],
	["spare battery", "pickup", 0.0],
	["A wrench", "pickup", 0.0],
	["[BANG]", "fuse_bang", 0.0],
	["flashlight dies", "dead_light", 0.0],
	["he heard you run", "drag_stop", 0.0],
	["something powers down", "power_down", -5.0],
	["power is out", "power_down", 0.0],
]

static var _me: Sfx

var _loops := {} ## name -> {player, level 0..1, db, wanted}
var _shots: Array[AudioStreamPlayer] = []
var _held: Array[AudioStreamPlayer] = []
var _holding := false


# --- What the game calls ----------------------------------------------------

## One sound. pan: -1 left, 1 right.
static func play(sound: String, pan := 0.0, db := 0.0) -> void:
	# Deferred, so it works while the tree is still being built.
	_node()._play.call_deferred(sound, pan, db)


static func stop(sound: String) -> void:
	var me := _node()
	for player: AudioStreamPlayer in me._shots.duplicate():
		if player.get_meta("sound") == sound:
			me._shots.erase(player)
			player.queue_free()


## The sound that goes with a caption, if it has one.
static func cue(text: String, pan := 0.0) -> void:
	var found := find_cue(text)
	if not found.is_empty():
		if text.ends_with(", left]"):
			pan = -1.0
		elif text.ends_with(", right]"):
			pan = 1.0
		play(found[1], pan, found[2])


static func find_cue(text: String) -> Array:
	for entry: Array in CUES:
		if text.contains(entry[0]):
			return entry
	return []


## The loops that should be heard now: name -> dB or [dB, pan]. Others fade out.
static func ambience(wanted: Dictionary) -> void:
	_node()._want(wanted)


## Pausing keeps everything where it was. Sounds started while held still play.
static func hold(on: bool) -> void:
	var me := _node()
	if on == me._holding:
		return
	me._holding = on
	if on:
		me._held = me._everything()
	for player in me._held:
		if is_instance_valid(player):
			player.stream_paused = on
	if not on:
		me._held = []


## Cuts every one-shot; with loops too, for sudden silence.
static func quiet(loops_too := false) -> void:
	var me := _node()
	hold(false)
	for player in me._shots:
		player.queue_free()
	me._shots.clear()
	if loops_too:
		for sound: String in me._loops:
			me._loops[sound]["player"].queue_free()
		me._loops.clear()


## First-person moments are heard through the watchman's old camcorder.
static func mic(on: bool) -> void:
	_node()
	var bus := AudioServer.get_bus_index("Mic")
	if AudioServer.is_bus_bypassing_effects(bus) == on:
		AudioServer.set_bus_bypass_effects(bus, not on)


static func set_volume(percent: int) -> void:
	AudioServer.set_bus_volume_linear(0, percent / 100.0)
	AudioServer.set_bus_mute(0, percent <= 0)


static func path(sound: String) -> String:
	return DIR + sound + ".wav"


## What can be heard, for tests.
static func playing() -> Array:
	var names := []
	for player in _node()._everything():
		names.append(player.get_meta("sound"))
	return names


# --- How it works -----------------------------------------------------------

static func _node() -> Sfx:
	if not is_instance_valid(_me):
		_me = Sfx.new()
		_me.name = "Sfx"
		_build_buses()
		(Engine.get_main_loop() as SceneTree).root.add_child.call_deferred(_me)
	return _me


static func _build_buses() -> void:
	if AudioServer.get_bus_index("Pan0") >= 0:
		return
	# Jumpscares are loud, so nothing is ever allowed past this.
	var limit := AudioEffectHardLimiter.new()
	limit.ceiling_db = -1.0
	AudioServer.add_bus_effect(0, limit)
	_build_mic()
	for i in PAN_STEPS:
		AudioServer.add_bus()
		var bus := AudioServer.bus_count - 1
		AudioServer.set_bus_name(bus, "Pan%d" % i)
		AudioServer.set_bus_send(bus, "Mic")
		var panner := AudioEffectPanner.new()
		panner.pan = (i / (PAN_STEPS - 1.0) * 2.0 - 1.0) * 0.8
		AudioServer.add_bus_effect(bus, panner)
		# The panner folds both channels into one side, which makes it louder.
		AudioServer.set_bus_volume_db(bus, -5.0 * absf(panner.pan))


## A cheap microphone the size of a pinhead, fifteen years old.
static func _build_mic() -> void:
	AudioServer.add_bus()
	var bus := AudioServer.bus_count - 1
	AudioServer.set_bus_name(bus, "Mic")
	AudioServer.set_bus_send(bus, "Master")
	var stereo := AudioEffectStereoEnhance.new()
	stereo.pan_pullout = 0.8 # Two capsules a centimetre apart.
	var low := AudioEffectHighPassFilter.new()
	low.cutoff_hz = 190.0
	low.db = AudioEffectFilter.FILTER_12DB
	var high := AudioEffectLowPassFilter.new()
	high.cutoff_hz = 4800.0
	high.db = AudioEffectFilter.FILTER_18DB
	var body := AudioEffectEQ6.new() # 32, 100, 320, 1000, 3200 and 10000 Hz.
	for band: Array in [[0, -12.0], [1, -8.0], [2, 1.0], [3, 4.0], [4, 5.0], [5, -10.0]]:
		body.set_band_gain_db(band[0], band[1])
	# Automatic gain: ducks after a bang, then slowly lifts the hiss again.
	var gain := AudioEffectCompressor.new()
	gain.threshold = -13.0 # Much lower and Godot flattens the jumpscares.
	gain.ratio = 1.4
	gain.attack_us = 2000.0
	gain.release_ms = 900.0
	gain.gain = 1.0
	var crunch := AudioEffectDistortion.new()
	crunch.mode = AudioEffectDistortion.MODE_CLIP
	crunch.drive = 0.25
	crunch.keep_hf_hz = 4800.0
	for effect: AudioEffect in [stereo, low, high, body, gain, crunch]:
		AudioServer.add_bus_effect(bus, effect)
	AudioServer.set_bus_bypass_effects(bus, true)


static func bus_for(pan: float) -> StringName:
	return "Pan%d" % roundi((clampf(pan, -1.0, 1.0) + 1.0) * 0.5 * (PAN_STEPS - 1))


func _everything() -> Array[AudioStreamPlayer]:
	var all := _shots.duplicate()
	for sound: String in _loops:
		all.append(_loops[sound]["player"])
	return all


func _player(sound: String) -> AudioStreamPlayer:
	var stream: AudioStreamWAV = load(path(sound))
	if sound.ends_with("_loop"):
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = roundi(stream.get_length() * stream.mix_rate)
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.set_meta("sound", sound)
	add_child(player)
	return player


func _play(sound: String, pan: float, db: float) -> void:
	var player := _player(sound)
	player.bus = bus_for(pan)
	player.volume_db = db
	_shots.append(player)
	player.finished.connect(func() -> void:
		_shots.erase(player)
		player.queue_free())
	player.play()


func _want(wanted: Dictionary) -> void:
	for sound: String in _loops:
		_loops[sound]["wanted"] = false
	for sound: String in wanted:
		var value: Variant = wanted[sound]
		var db: float = value[0] if value is Array else value
		var pan: float = value[1] if value is Array else 0.0
		if not _loops.has(sound):
			if not is_inside_tree():
				continue # The next frame asks again.
			var player := _player(sound)
			player.volume_db = SILENT_DB
			player.bus = bus_for(pan)
			player.play()
			_loops[sound] = {"player": player, "level": 0.0}
		_loops[sound]["wanted"] = true
		_loops[sound]["db"] = db
		_loops[sound]["player"].bus = bus_for(pan)


func _process(delta: float) -> void:
	if _holding:
		return
	for sound: String in _loops.keys():
		var entry: Dictionary = _loops[sound]
		entry["level"] = move_toward(entry["level"], 1.0 if entry["wanted"] else 0.0, FADE_PER_SEC * delta)
		if entry["level"] <= 0.0 and not entry["wanted"]:
			entry["player"].queue_free()
			_loops.erase(sound)
		else:
			entry["player"].volume_db = maxf(entry["db"] + linear_to_db(maxf(entry["level"], 0.001)), SILENT_DB)
