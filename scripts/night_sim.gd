class_name NightSim
extends RefCounted
## Rules of one night at the desk. No visuals: the view listens to the signals.

signal moved(who: String, from: String, to: String)
signal twitched(who: String, cam: String)
signal cue(text: String)
signal died(who: String)
signal won
signal blacked_out

const CAMS := ["1A", "1B", "2", "3", "4A", "4B", "5", "6", "7A", "7B"]
const HIDE_ROOMS := ["1A", "1B", "2", "3", "4A", "4B", "5", "7A", "7B"] ## Every camera with a picture.
const LEFT_DOOR := "LD"
const RIGHT_DOOR := "RD"
const INSIDE := "IN"

const DAZZLE_SEC := 2.0
const INSIDE_LIMIT_SEC := 20.0
const PIPPIN_COOLDOWN_SEC := 20.0
const PIPPIN_GRACE_SEC := 3.0
const PIPPIN_HOLD_SEC := 4.0
const UNDERSTUDY_STARE_SEC := 1.5
const UNDERSTUDY_REACT_SEC := 2.5
const UNDERSTUDY_HOLD_SEC := 2.0

var rng := RandomNumberGenerator.new()
var night := 1
var time := 0.0
var power := 100.0
var over := false
var blackout := false

var monitor_up := false
var cam := "1A"
var door := {"L": false, "R": false}
var light := {"L": false, "R": false}
var pan := 0.0 ## -1 looks fully left, 1 fully right. Set by the view.

var pos := {"odette": "1A", "wallace": "1A", "barnaby": "1A", "pippin": "3"}
var pippin_state := "idle" ## idle, hiding, grace, hold
var understudy_state := "none" ## none, cam, booth
var understudy_side := 1

var _roll_timer := {"odette": 0.0, "wallace": 0.0, "barnaby": 0.0, "pippin": 0.0}
var _inside_time := {}
var _dazzle := 0.0
var _wallace_shut := 0.0
var _wallace_wait := 6.0
var _pippin_timer := 0.0
var _understudy_stare := 0.0
var _understudy_time := 0.0
var _understudy_hold := 0.0
var _blackout_timer := 0.0


func start(which_night: int) -> void:
	night = which_night


func hour() -> int:
	return mini(int(time / NightConfig.HOUR_LENGTH_SEC), 6)


func bars() -> int:
	return 1 + int(monitor_up) + int(door["L"]) + int(door["R"]) \
			+ int(light["L"]) + int(light["R"])


func level(who: String) -> int:
	return NightConfig.level_for(who, night, hour())


func occupant(room: String) -> String:
	for who: String in pos:
		if pos[who] == room:
			return who
	return ""


func watching(room: String) -> bool:
	return monitor_up and cam == room


# --- Player actions ---------------------------------------------------------

func toggle_door(side: String) -> void:
	if _can_act():
		door[side] = not door[side]


func toggle_light(side: String) -> void:
	if _can_act():
		light[side] = not light[side]


func toggle_monitor() -> void:
	if not _can_act():
		return
	monitor_up = not monitor_up
	if monitor_up:
		_maybe_send_understudy()
	else:
		_monitor_dropped()


func select_cam(id: String) -> void:
	if not monitor_up or id == cam or not _can_act():
		return
	if cam == "5" and understudy_state == "cam" \
			and _understudy_stare > 0.0 and _understudy_stare <= UNDERSTUDY_STARE_SEC:
		understudy_state = "none"
	cam = id


## The view calls this when the player clicks Pippin on the current camera.
func click_pippin() -> void:
	if pippin_state == "hiding" and watching(pos["pippin"]):
		_pippin_done("[Pippin: You found me!]")


func _can_act() -> bool:
	if over or blackout:
		return false
	if pippin_state == "hold":
		_die("pippin")
		return false
	return true


# --- Time -------------------------------------------------------------------

func tick(delta: float) -> void:
	if over:
		return
	time += delta
	if time >= NightConfig.NIGHT_LENGTH_SEC:
		over = true
		won.emit()
		return
	if blackout:
		_blackout_timer -= delta
		if _blackout_timer <= 0.0:
			_die("barnaby")
		return
	power -= NightConfig.drain_per_second(night, bars()) * delta
	if power <= 0.0:
		_start_blackout()
		return
	_tick_door_visitors(delta)
	_tick_pippin(delta)
	_tick_understudy(delta)
	for who: String in _roll_timer:
		if over:
			return
		_roll_timer[who] += delta
		if _roll_timer[who] >= NightConfig.OPPORTUNITY_SEC[who]:
			_roll_timer[who] -= NightConfig.OPPORTUNITY_SEC[who]
			if rng.randi_range(1, NightConfig.MAX_LEVEL) <= level(who):
				opportunity(who)


func _start_blackout() -> void:
	power = 0.0
	blackout = true
	monitor_up = false
	door = {"L": false, "R": false}
	light = {"L": false, "R": false}
	_blackout_timer = rng.randf_range(5.0, 20.0)
	blacked_out.emit()
	cue.emit("[a bedside bell rings in the dark]")


func _die(who: String) -> void:
	if not over:
		over = true
		died.emit(who)


# --- Movement ---------------------------------------------------------------

## Called after a successful roll.
func opportunity(who: String) -> void:
	match who:
		"odette": _move_odette()
		"wallace": _move_wallace()
		"barnaby": _move_barnaby()
		"pippin": _start_hiding()


func _go(who: String, rooms: Array) -> bool:
	var from: String = pos[who]
	for room: String in rooms:
		if room == "5" and understudy_state == "cam":
			continue # Nobody else joins the Understudy.
		# The stage holds everyone at once, except while Pippin hides on it.
		if (room == "1A" and pos["pippin"] != "1A") or room == INSIDE or occupant(room) == "":
			pos[who] = room
			if room == INSIDE:
				_inside_time[who] = 0.0
			moved.emit(who, from, room)
			return true
	return false


func _move_odette() -> void:
	match pos["odette"]:
		"1A": _go("odette", ["1B"])
		"1B": _go("odette", ["2", "5"] if rng.randf() < 0.5 else ["5", "2"])
		"2", "5": _go("odette", ["4A"])
		"4A": _go("odette", ["4B"])
		"4B":
			_dazzle = 0.0
			if _go("odette", [LEFT_DOOR]):
				cue.emit("[pages rustle, left]")
		LEFT_DOOR:
			if not door["L"]:
				_go("odette", [INSIDE])


func _move_wallace() -> void:
	match pos["wallace"]:
		"1A": _go("wallace", ["1B"])
		"1B":
			if _go("wallace", ["6"]):
				cue.emit("[pans clatter, far off]")
		"6": _go("wallace", ["7A"])
		"7A":
			if _go("wallace", ["7B"]):
				cue.emit("[something heavy drags, right]")
		"7B":
			_wallace_shut = 0.0
			_wallace_wait = rng.randf_range(6.0, 12.0)
			if _go("wallace", [RIGHT_DOOR]):
				cue.emit("[dragging stops, right]")
		RIGHT_DOOR:
			if not door["R"]:
				_go("wallace", [INSIDE])


func _move_barnaby() -> void:
	var at: String = pos["barnaby"]
	if at == INSIDE:
		return
	if watching(at):
		twitched.emit("barnaby", at)
		return
	var went := false
	match at:
		"1A":
			# Always the last to leave the stage.
			if pos["odette"] != "1A" and pos["wallace"] != "1A":
				went = _go("barnaby", ["1B"])
		# Down the West Hall to the West Corner and the left door; a shut door sends him back.
		"1B": went = _go("barnaby", ["4A"])
		"4A": went = _go("barnaby", ["4B"])
		"4B":
			went = _go("barnaby", ["4A", "1B", "1A"] if door["L"] else [INSIDE])
	if went:
		cue.emit("[a bedside bell rings once]")


func _tick_door_visitors(delta: float) -> void:
	if pos["odette"] == LEFT_DOOR:
		_dazzle = _dazzle + delta if light["L"] else 0.0
		if _dazzle >= DAZZLE_SEC:
			_go("odette", ["1B", "1A"])
			cue.emit("[wings retreat, left]")
	if pos["wallace"] == RIGHT_DOOR:
		_wallace_shut = _wallace_shut + delta if door["R"] else 0.0
		if _wallace_shut >= _wallace_wait:
			_go("wallace", ["6", "1A"])
			cue.emit("[dragging fades, right]")
	for who: String in _inside_time:
		_inside_time[who] += delta
		if _inside_time[who] >= INSIDE_LIMIT_SEC:
			_die(who)
			return


func _monitor_dropped() -> void:
	for who: String in _inside_time:
		_die(who)
		return
	if understudy_state != "cam":
		return
	# Staring guarantees a visit; otherwise it is a coin toss.
	var comes := _understudy_stare > UNDERSTUDY_STARE_SEC or rng.randf() < 0.5
	if comes and pippin_state not in ["grace", "hold"]:
		understudy_state = "booth"
		understudy_side = -1 if rng.randf() < 0.5 else 1
		_understudy_time = 0.0
		_understudy_hold = 0.0
		cue.emit("[cloth drips, %s]" % ("left" if understudy_side < 0 else "right"))
	else:
		understudy_state = "none"


# --- Pippin -----------------------------------------------------------------

func _start_hiding() -> void:
	if pippin_state != "idle" or _pippin_timer > 0.0:
		return
	var free := HIDE_ROOMS.filter(func(room: String) -> bool:
		return pos.keys().all(func(who: String) -> bool: return who == "pippin" or pos[who] != room) \
				and not (room == "5" and understudy_state == "cam"))
	if free.is_empty():
		return
	pippin_state = "hiding"
	_pippin_timer = NightConfig.pippin_search_time(level("pippin"))
	var from: String = pos["pippin"]
	pos["pippin"] = free[rng.randi_range(0, free.size() - 1)]
	moved.emit("pippin", from, pos["pippin"])
	cue.emit("[Pippin giggles]")


func _tick_pippin(delta: float) -> void:
	_pippin_timer = maxf(_pippin_timer - delta, 0.0)
	if _pippin_timer > 0.0:
		return
	match pippin_state:
		"hiding":
			# Never overlap with the Understudy: the two counters conflict.
			if understudy_state != "booth":
				pippin_state = "grace"
				_pippin_timer = PIPPIN_GRACE_SEC
				cue.emit("[Pippin: Ready or not!]")
		"grace":
			if monitor_up or light["L"] or light["R"]:
				_die("pippin")
			else:
				pippin_state = "hold"
				_pippin_timer = PIPPIN_HOLD_SEC
		"hold":
			_pippin_done("[Pippin: You win!]")


func _pippin_done(line: String) -> void:
	var from: String = pos["pippin"]
	pippin_state = "idle"
	_pippin_timer = PIPPIN_COOLDOWN_SEC
	# Room 3 is only ever used by Pippin, so it is always free.
	pos["pippin"] = "3"
	moved.emit("pippin", from, "3")
	cue.emit(line)


# --- The Understudy ---------------------------------------------------------

func _maybe_send_understudy() -> void:
	if understudy_state == "none" and occupant("5") == "" \
			and rng.randf() < NightConfig.UNDERSTUDY_CHANCE[night - 1]:
		understudy_state = "cam"
		_understudy_stare = 0.0


func _tick_understudy(delta: float) -> void:
	if understudy_state == "cam":
		if watching("5"):
			_understudy_stare += delta
	elif understudy_state == "booth":
		_understudy_time += delta
		if pan * understudy_side <= -0.8:
			_understudy_hold += delta
			if _understudy_hold >= UNDERSTUDY_HOLD_SEC:
				understudy_state = "none"
		else:
			_understudy_hold = 0.0
			if _understudy_time >= UNDERSTUDY_REACT_SEC:
				_die("understudy")
