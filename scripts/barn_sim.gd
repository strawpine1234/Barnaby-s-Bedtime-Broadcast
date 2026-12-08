class_name BarnSim
extends RefCounted
## Rules of one night in Barnaby's Bowling Barn. No visuals: the view listens to the signals.
## There is no power. You hold the door handle or the window shutter, never both.

signal moved(who: String, from: String, to: String)
signal cue(sound: String) ## A sound id for the view to play; never shown as text.
signal pecked(count: int)
signal repaired
signal died(who: String)
signal won

const CAMS := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]

var rng := RandomNumberGenerator.new()
var night := 1
var time := 0.0
var over := false

var monitor_up := false
var cam := "1"
var held := "" ## "", "door" or "shutter".
var door_pos := 0.0 ## 0 open, 1 shut.
var shutter_pos := 0.0

var pos := {"ricky": "1", "sally": "1", "hank": "10", "barnaby": "1"}
var pecks := 0
var knocks := 0
var hank_state := "idle" ## idle, chewing, chute
var chew_time := 0.0

var _roll_timer := {"ricky": 0.0, "sally": 0.0, "hank": 0.0, "barnaby": 0.0}
var _peck_timer := 0.0
var _shut_time := 0.0
var _knock_timer := 0.0
var _sally_wait := 0.0
var _sally_leave := 0.0
var _hank_cooldown := 0.0
var _chute_timer := 0.0
var _inside_time := 0.0


func start(which_night: int) -> void:
	night = which_night


func hour() -> int:
	return mini(int(time / BarnConfig.HOUR_LENGTH_SEC), 6)


func level(who: String) -> int:
	return BarnConfig.level_for(who, night, hour())


func occupant(room: String) -> String:
	for who: String in pos:
		if pos[who] == room:
			return who
	return ""


func watching(room: String) -> bool:
	return monitor_up and cam == room


func door_shut() -> bool:
	return door_pos >= BarnConfig.CLOSED_AT


func shutter_shut() -> bool:
	return shutter_pos >= BarnConfig.CLOSED_AT


## 0 for steady lights, up to 1 just before the chute rumbles.
func flicker() -> float:
	if hank_state == "chewing":
		return clampf(chew_time / BarnConfig.chew_seconds(level("hank")), 0.0, 1.0)
	return 1.0 if hank_state == "chute" else 0.0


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
	if monitor_up and id in CAMS:
		cam = id


## The dog whistle button on camera 10.
func whistle() -> void:
	if over or not watching("10") or hank_state != "chewing":
		return
	hank_state = "idle"
	chew_time = 0.0
	_hank_cooldown = 15.0
	cue.emit("whistle")


## The ball-return chute cover on the desk.
func click_chute() -> void:
	if hank_state == "chute":
		hank_state = "idle"
		chew_time = 0.0
		_hank_cooldown = 15.0
		cue.emit("chute_shut")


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
		_roll_timer[who] += delta
		if _roll_timer[who] >= BarnConfig.OPPORTUNITY_SEC[who]:
			_roll_timer[who] -= BarnConfig.OPPORTUNITY_SEC[who]
			if rng.randi_range(1, BarnConfig.MAX_LEVEL) <= level(who):
				opportunity(who)


func _move_parts(delta: float) -> void:
	var door_to := 1.0 if held == "door" else 0.0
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
		"hank": _start_chewing()
		"barnaby": _move_barnaby()


func _go(who: String, room: String) -> bool:
	if room in [BarnConfig.DOOR, BarnConfig.WINDOW, BarnConfig.INSIDE] and occupant(room) != "" \
			and room != BarnConfig.INSIDE:
		return false
	# The first two nights keep a peck and a knock from landing together.
	if night <= 2 and ((who == "ricky" and room == BarnConfig.WINDOW and pos["sally"] == BarnConfig.DOOR) \
			or (who == "sally" and room == BarnConfig.DOOR and pos["ricky"] == BarnConfig.WINDOW)):
		return false
	var from: String = pos[who]
	pos[who] = room
	moved.emit(who, from, room)
	return true


# --- Ricky: the window ------------------------------------------------------

func _move_ricky() -> void:
	match pos["ricky"]:
		"1": _go("ricky", "8") # A hop through the rafters, never seen.
		"8":
			if _go("ricky", BarnConfig.WINDOW):
				pecks = 0
				_shut_time = 0.0
				_peck_timer = 1.5
				cue.emit("wings")


func _tick_ricky(delta: float) -> void:
	if pos["ricky"] != BarnConfig.WINDOW:
		return
	if shutter_shut():
		_shut_time += delta
		if _shut_time >= BarnConfig.RICKY_RETREAT_SEC:
			if pecks >= BarnConfig.CRACKS_FROM_PECK:
				repaired.emit()
			pecks = 0
			_go("ricky", "1")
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


# --- Sally: three knocks ----------------------------------------------------

func _move_sally() -> void:
	match pos["sally"]:
		"1": _go("sally", "5")
		"5": _go("sally", "4")
		"4":
			if _go("sally", BarnConfig.DOOR):
				knocks = 0
				_knock_timer = BarnConfig.KNOCK_GAP_SEC
				_sally_wait = 0.0
				_sally_leave = 0.0


func _tick_sally(delta: float) -> void:
	if pos["sally"] != BarnConfig.DOOR:
		return
	if _sally_leave > 0.0:
		_sally_leave -= delta
		if _sally_leave <= 0.0:
			_go("sally", "4")
		return
	_knock_timer -= delta
	if _knock_timer > 0.0:
		return
	_knock_timer = BarnConfig.KNOCK_GAP_SEC
	if knocks < BarnConfig.KNOCKS - 1:
		if door_shut():
			# Shut too early: she waits, then starts over.
			knocks = 0
			_sally_wait += BarnConfig.KNOCK_GAP_SEC
			if _sally_wait >= BarnConfig.SALLY_PATIENCE_SEC:
				_go("sally", "4")
			return
		knocks += 1
		cue.emit("knock")
		return
	# The third knock.
	if door_shut():
		knocks += 1
		cue.emit("knock")
		_sally_leave = BarnConfig.SALLY_LEAVE_SEC
	else:
		_die("sally")


# --- Hank: the wires --------------------------------------------------------

func _start_chewing() -> void:
	if hank_state == "idle" and _hank_cooldown <= 0.0:
		hank_state = "chewing"
		chew_time = 0.0
		cue.emit("gnaw")


func _tick_hank(delta: float) -> void:
	_hank_cooldown = maxf(_hank_cooldown - delta, 0.0)
	match hank_state:
		"chewing":
			chew_time += delta
			if chew_time >= BarnConfig.chew_seconds(level("hank")):
				hank_state = "chute"
				_chute_timer = BarnConfig.CHUTE_WINDOW_SEC
				cue.emit("chute_rumble")
		"chute":
			_chute_timer -= delta
			if _chute_timer <= 0.0:
				_die("hank")


# --- Barnaby: the central door ----------------------------------------------

func _move_barnaby() -> void:
	var at: String = pos["barnaby"]
	if at == BarnConfig.INSIDE or watching(at):
		return
	var went := false
	match at:
		"1":
			# Always the last to leave the stage.
			if pos["ricky"] != "1" and pos["sally"] != "1":
				went = _go("barnaby", "5" if rng.randf() < 0.5 else "6")
		"5", "7": went = _go("barnaby", "4")
		"6": went = _go("barnaby", "7")
		"4": went = _go("barnaby", BarnConfig.DOOR)
		BarnConfig.DOOR:
			if door_shut():
				went = _go("barnaby", "4")
			else:
				_inside_time = 0.0
				went = _go("barnaby", BarnConfig.INSIDE)
	if went:
		cue.emit("jingle")


func _tick_barnaby(delta: float) -> void:
	if pos["barnaby"] != BarnConfig.INSIDE:
		return
	_inside_time += delta
	if _inside_time >= BarnConfig.BARNABY_INSIDE_SEC:
		_die("barnaby")
