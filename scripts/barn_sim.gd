class_name BarnSim
extends RefCounted
## Rules of one night in Barnaby's Bowling Barn. No visuals: the view listens to the signals.
## There is no power. You hold the door handle or the window shutter, never both.

signal moved(who: String, from: String, to: String)
signal cue(sound: String) ## A sound id for the view to play; never shown as text.
signal pecked(count: int)
signal died(who: String)
signal won

var rng := RandomNumberGenerator.new()
var night := 1
var time := 0.0
var over := false

var monitor_up := false
var cam := "1"
var held := "" ## "", "door" or "shutter".
var door_pos := 0.0 ## 0 open, 1 shut.
var shutter_pos := 0.0

## Spot ids from BarnConfig.PATHS, not camera numbers.
var pos := {"ricky": BarnConfig.PERCH, "sally": BarnConfig.STAGE, "hank": BarnConfig.KENNEL, "barnaby": BarnConfig.STAGE}
var pecks := 0
var knocks := 0
var sally_mood := 1.0 ## 1 content, 0 coming to find you. Never shown.
var hank_state := "idle" ## idle, chewing, hatch
var chew_time := 0.0

var _roll_timer := {"ricky": 0.0, "sally": 0.0, "hank": 0.0, "barnaby": 0.0}
var _peck_timer := 0.0
var _shut_time := 0.0
var _knock_timer := 0.0
var _mood_sec := 0.0 ## How long this spell of being ignored takes to use a full mood up.
var _hank_cooldown := 0.0
var _dark := false ## The lights went out when he chewed through; they stay out until he is sent home.
var _lid_timer := 0.0
var _inside_time := 0.0
var _door_time := 0.0 ## How long Barnaby has stood at the door.


func start(which_night: int) -> void:
	night = which_night


func hour() -> int:
	return mini(int(time / BarnConfig.HOUR_LENGTH_SEC), 6)


func level(who: String) -> int:
	return BarnConfig.level_for(who, night, hour())


func occupant(spot: String) -> String:
	for who: String in pos:
		if pos[who] == spot:
			return who
	return ""


func watching(room: String) -> bool:
	return monitor_up and cam == room


## The spot a character would step to next, or "" at the end of the path.
func next_spot(who: String) -> String:
	var path: Array = BarnConfig.PATHS[who]
	var i := path.find(pos[who])
	return path[i + 1] if i >= 0 and i + 1 < path.size() else ""


func door_shut() -> bool:
	return door_pos >= BarnConfig.CLOSED_AT


func shutter_shut() -> bool:
	return shutter_pos >= BarnConfig.CLOSED_AT


## 0 for steady lights, up to 1 just before the out hatch rattles.
func flicker() -> float:
	if hank_state == "chewing":
		return clampf(chew_time / BarnConfig.chew_seconds(level("hank")), 0.0, 1.0)
	return 1.0 if hank_state == "hatch" else 0.0


## True once Hank has chewed on the wires long enough: the lights are out and the door will not come down.
func lights_out() -> bool:
	return _dark


## How far the window glass has cracked, 0 for whole to 1 just before it shatters.
func cracks() -> float:
	if pecks < BarnConfig.CRACKS_FROM_PECK:
		return 0.0
	return float(pecks - BarnConfig.CRACKS_FROM_PECK + 1) / float(BarnConfig.PECKS_TO_SHATTER - BarnConfig.CRACKS_FROM_PECK + 1)


# --- Player actions ---------------------------------------------------------

## Grab the door handle or the shutter. Only one at a time: the other lets go.
func hold(what: String) -> void:
	if over or monitor_up or what not in ["door", "shutter"]:
		return
	held = what


func release() -> void:
	held = ""


func toggle_monitor() -> void:
	if over:
		return
	monitor_up = not monitor_up
	if monitor_up:
		held = "" # Your hands are on the monitor.
	elif pos["barnaby"] == BarnConfig.INSIDE:
		_die("barnaby")


func select_cam(id: String) -> void:
	if monitor_up and BarnConfig.ROOMS.has(id):
		cam = id


## The dog whistle button on the in hatch camera.
func whistle() -> void:
	if over or not watching(BarnConfig.WHISTLE_CAM) or hank_state != "chewing":
		return
	_send_hank_home()
	cue.emit("dog_whistle")


## The lid of the out hatch, in the guard post.
func shut_lid() -> void:
	if over or hank_state != "hatch":
		return
	_send_hank_home()
	cue.emit("lid_shut")


# --- Time -------------------------------------------------------------------

func tick(delta: float) -> void:
	if over:
		return
	time += delta
	if time >= BarnConfig.NIGHT_LENGTH_SEC:
		over = true
		won.emit()
		return
	_move_parts(delta)
	_tick_ricky(delta)
	_tick_sally(delta)
	_tick_hank(delta)
	_tick_barnaby(delta)
	for who: String in _roll_timer:
		if over:
			return
		if who == "sally": # Her mood moves her, not chance.
			continue
		_roll_timer[who] += delta
		if _roll_timer[who] >= BarnConfig.OPPORTUNITY_SEC[who]:
			_roll_timer[who] -= BarnConfig.OPPORTUNITY_SEC[who]
			if rng.randi_range(1, BarnConfig.MAX_LEVEL) <= level(who):
				opportunity(who)


func _move_parts(delta: float) -> void:
	var door_to := 1.0 if held == "door" and not _dark else 0.0 # No power, no door.
	var shutter_to := 1.0 if held == "shutter" else 0.0
	door_pos = move_toward(door_pos, door_to,
			(BarnConfig.DOOR_DROP_PER_SEC if door_to > door_pos else BarnConfig.DOOR_LIFT_PER_SEC) * delta)
	shutter_pos = move_toward(shutter_pos, shutter_to,
			(BarnConfig.SHUTTER_DROP_PER_SEC if shutter_to > shutter_pos else BarnConfig.SHUTTER_LIFT_PER_SEC) * delta)


func _die(who: String) -> void:
	if not over:
		over = true
		died.emit(who)


func opportunity(who: String) -> void:
	match who:
		"ricky": _move_ricky()
		"sally": _move_sally()
		"hank": _move_hank()
		"barnaby": _move_barnaby()


func _go(who: String, spot: String) -> bool:
	# Only one fits at the door. Elsewhere they can share a room.
	if spot == BarnConfig.DOOR and occupant(spot) != "":
		return false
	# The first two nights keep a peck and a knock from landing together.
	if night <= 2 and ((who == "ricky" and spot == BarnConfig.WINDOW and pos["sally"] == BarnConfig.DOOR) \
			or (who == "sally" and spot == BarnConfig.DOOR and pos["ricky"] == BarnConfig.WINDOW)):
		return false
	var from: String = pos[who]
	if who == "barnaby" and spot == BarnConfig.DOOR:
		_door_time = 0.0
	pos[who] = spot
	moved.emit(who, from, spot)
	if who == "sally" and spot == BarnConfig.SALLY_HALL[0]:
		cue.emit("giggle") # She has reached your hallway.
	return true


# --- Ricky: the window ------------------------------------------------------

## Seconds until Ricky's next peck at the window (the view winds his head back as it runs out).
func peck_countdown() -> float:
	return _peck_timer


func _move_ricky() -> void:
	var to := next_spot("ricky")
	if to != "" and _go("ricky", to) and to == BarnConfig.WINDOW:
		_shut_time = 0.0 # The glass stays as cracked as he left it: pecks carries over between visits.
		_peck_timer = 3.0
		cue.emit("wings")


func _tick_ricky(delta: float) -> void:
	if pos["ricky"] != BarnConfig.WINDOW:
		return
	if shutter_shut():
		_shut_time += delta
		if _shut_time >= BarnConfig.RICKY_RETREAT_SEC:
			_go("ricky", BarnConfig.RETREAT["ricky"])
			cue.emit("wings")
		return
	_shut_time = 0.0
	_peck_timer -= delta
	if _peck_timer > 0.0:
		return
	_peck_timer = BarnConfig.peck_gap(level("ricky"))
	pecks += 1
	pecked.emit(pecks)
	cue.emit("peck" if pecks < BarnConfig.CRACKS_FROM_PECK else "peck_crack")
	if pecks >= BarnConfig.PECKS_TO_SHATTER:
		cue.emit("glass")
		_die("ricky")


# --- Sally: her mood, then three knocks --------------------------------------

func _move_sally() -> void:
	var to := next_spot("sally")
	if to != "" and _go("sally", to) and to == BarnConfig.DOOR:
		knocks = 0
		_knock_timer = BarnConfig.KNOCK_GAP_SEC


func _tick_sally(delta: float) -> void:
	var at: String = pos["sally"]
	if at in BarnConfig.SALLY_HALL and door_shut():
		knocks = 0
		sally_mood = BarnConfig.SALLY_MOOD_SENT_HOME
		_mood_sec = 0.0
		_go("sally", BarnConfig.RETREAT["sally"])
		return
	if at == BarnConfig.DOOR:
		_knock_timer -= delta
		if _knock_timer <= 0.0:
			_knock_timer = BarnConfig.KNOCK_GAP_SEC
			knocks += 1
			cue.emit("knock")
			if knocks >= BarnConfig.KNOCKS:
				_die("sally")
		return
	if level("sally") <= 0:
		return
	if watching(BarnConfig.SPOT_CAM[at]):
		sally_mood = minf(sally_mood + delta / BarnConfig.SALLY_CHEER_SEC, 1.0)
		_mood_sec = 0.0
		return
	if _mood_sec <= 0.0: # A fresh spell of being ignored.
		var secs := BarnConfig.sally_mood_secs(night)
		_mood_sec = rng.randf_range(secs.x, secs.y)
	sally_mood = maxf(sally_mood - delta / _mood_sec, 0.0)
	if sally_mood > 0.0:
		return
	_move_sally()
	if pos["sally"] != at: # One camera on, and content again until she is ignored there too.
		sally_mood = 1.0
		_mood_sec = 0.0


# --- Hank: the wires --------------------------------------------------------

## Doghouse, round to the in hatch, down into the tunnel; there he chews.
func _move_hank() -> void:
	if hank_state != "idle" or _hank_cooldown > 0.0:
		return
	var to := next_spot("hank")
	if to != "" and _go("hank", to) and to == BarnConfig.TUNNEL:
		hank_state = "chewing"
		chew_time = 0.0
		cue.emit("gnaw")


func _send_hank_home() -> void:
	hank_state = "idle"
	chew_time = 0.0
	_dark = false
	_hank_cooldown = 15.0
	_go("hank", BarnConfig.RETREAT["hank"])


func _tick_hank(delta: float) -> void:
	_hank_cooldown = maxf(_hank_cooldown - delta, 0.0)
	match hank_state:
		"chewing":
			chew_time += delta
			if not _dark and chew_time >= BarnConfig.HANK_BLACKOUT_SEC:
				_dark = true
				cue.emit("power_down")
			if chew_time >= BarnConfig.chew_seconds(level("hank")):
				hank_state = "hatch"
				_lid_timer = BarnConfig.LID_WINDOW_SEC
				cue.emit("hatch_rattle")
		"hatch":
			_lid_timer -= delta
			if _lid_timer <= 0.0:
				_die("hank")


# --- Barnaby: the slab door -------------------------------------------------

## He only moves unwatched, and every time he does his spurs jingle and he whistles.
func _move_barnaby() -> void:
	var at: String = pos["barnaby"]
	if at == BarnConfig.INSIDE or watching(BarnConfig.SPOT_CAM.get(at, "")):
		return
	# Always the last to leave the stage.
	if at == BarnConfig.STAGE and pos["ricky"] == BarnConfig.PERCH:
		return
	var to := next_spot("barnaby")
	if at == BarnConfig.DOOR:
		if door_shut():
			to = BarnConfig.RETREAT["barnaby"]
		elif _door_time < BarnConfig.BARNABY_DOOR_WAIT_SEC:
			return
		else:
			to = BarnConfig.INSIDE
			_inside_time = 0.0
	if to != "" and _go("barnaby", to):
		cue.emit("barnaby_spurs")
		cue.emit("barnaby_whistle")


func _tick_barnaby(delta: float) -> void:
	if pos["barnaby"] == BarnConfig.DOOR:
		_door_time += delta
	if pos["barnaby"] != BarnConfig.INSIDE:
		return
	_inside_time += delta
	if _inside_time >= BarnConfig.BARNABY_INSIDE_SEC:
		_die("barnaby")
