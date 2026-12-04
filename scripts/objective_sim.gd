class_name ObjectiveSim
extends RefCounted
## Rules of one after-hours objective. No visuals: the view listens to the signals.
## Hunters only ever change place during a blink or while the player is moving.

signal cue(text: String)
signal blinked ## The flashlight fails for a moment; something has moved.
signal died(who: String)
signal won
signal memo_read(number: int)

const QUICK_SEC := 1.3
const SLOW_SEC := 2.6
const BREATH_SEC := 8.0
const REACT_SEC := 2.5
const DAZZLE_SEC := 2.0
const ODETTE_REACT_SEC := 4.0
const COUNT_SEC := 10.0
const FORM_SEC := 6.0
const FORM_GRACE_SEC := 1.5
const BARNABY_STEP_SEC := 1.8
const EXPOSED_SEC := 0.9
const SHUTDOWN_SEC := 5.0

var rng := RandomNumberGenerator.new()
var number := 1
var over := false
var time := 0.0

var room := ObjectiveData.START
var moving_to := ""
var light_on := true
var battery := 100.0
var noise := 0.0
var hidden := false
var holding := false ## Holding your breath. Set by the view.
var breath := BREATH_SEC
var facing := false ## Is the hunter on screen? Set by the view.
var beam := false ## Is the flashlight on the hunter? Set by the view.

var items := {} ## id -> {kind, room, slot, key}
var bag: Array = [] ## Item ids being carried.
var placed := 0
var fitted: Array = []
var fuse_order: Array = []
var knows_order := false
var memo_room := ""
var has_wrench := false
var shutdown := 0.0
var shutting_down := false

var awake: Array = []
var at := {} ## hunter -> room, "" when away
var pippin_count := -1.0
var barnaby_near := false

var _move_left := 0.0
var _timer := {}
var _here := {} ## Seconds each hunter has spent with the player.
var _exposed := 0.0
var _dazzle := 0.0
var _unseen := 0.0
var _last_hide := ""
var _hide_repeats := 0
var _pippin_spot := ""
var _pair := 0
var _pair_time := 0.0
var _warned := ""
var _follower := "" ## Comes into the next room right behind you.


func start(which: int) -> void:
	number = which
	var job := ObjectiveData.job(number)
	var slots := _free_slots()
	for i: int in job["count"]:
		var slot: Array = []
		if job.has("from"):
			slot = [job["from"][0], i]
		else:
			slot = _take_slot(slots)
		items["%s%d" % [job["kind"], i]] = {"kind": job["kind"], "room": slot[0], "slot": slot[1],
				"key": ObjectiveData.KEYS[i % 3]}
	for i in 2:
		var slot := _take_slot(slots)
		items["battery%d" % i] = {"kind": "battery", "room": slot[0], "slot": slot[1], "key": ""}
	var rooms := ["1A", "5", "6", "P", "3", "2", "G"]
	if number == 5:
		var slot := _take_slot(slots)
		items["wrench"] = {"kind": "wrench", "room": slot[0], "slot": slot[1], "key": ""}
	memo_room = rooms[rng.randi_range(0, rooms.size() - 1)]
	fuse_order = ObjectiveData.KEYS.duplicate()
	for i in range(2, 0, -1):
		var j := rng.randi_range(0, i)
		var keep: String = fuse_order[i]
		fuse_order[i] = fuse_order[j]
		fuse_order[j] = keep
	_wake(ObjectiveData.PAIRS[0] if number == 6 else job["hunters"])


## Every item place except the job's own destination, spread over rooms.
func _free_slots() -> Dictionary:
	var slots := {}
	for where: String in ["1A", "1B", "2", "3", "4A", "5", "6", "7A", "P", "G"]:
		if where != ObjectiveData.job(number)["to"] 				and where not in ObjectiveData.job(number).get("from", []):
			slots[where] = range(ObjectiveData.ITEM_SLOTS)
	return slots


func _take_slot(slots: Dictionary) -> Array:
	# Prefer rooms nothing has been put in yet.
	var most := 0
	for where: String in slots:
		most = maxi(most, slots[where].size())
	var rooms := slots.keys().filter(func(where: String) -> bool: return slots[where].size() == most)
	var pick: String = rooms[rng.randi_range(0, rooms.size() - 1)]
	var list: Array = slots[pick]
	var slot: int = list[rng.randi_range(0, list.size() - 1)]
	slots[pick] = list.filter(func(s: int) -> bool: return s != slot)
	return [pick, slot]


func _wake(who_list: Array) -> void:
	awake = who_list.duplicate()
	at.clear()
	_timer.clear()
	_here.clear()
	pippin_count = -1.0
	_dazzle = 0.0
	_unseen = 0.0
	barnaby_near = false
	for who: String in awake:
		_timer[who] = 0.0
		_here[who] = 0.0
		at[who] = ""
		if who not in ["pippin", "understudy"]:
			at[who] = _far_room()


# --- Questions the view asks ------------------------------------------------

## The hunter standing in the player's room ("" if none). The Understudy is not
## counted: it hides among the costume forms.
func hunter_here() -> String:
	for who: String in at:
		if who != "understudy" and at[who] == room:
			return who
	return ""


func understudy_here() -> bool:
	return at.get("understudy", "") == room


func forms_in_play() -> bool:
	return "understudy" in awake


func job_item_ids() -> Array:
	var kind: String = ObjectiveData.job(number)["kind"]
	return items.keys().filter(func(id: String) -> bool: return items[id]["kind"] == kind)


func has_job_item() -> bool:
	return bag.any(func(id: String) -> bool: return id in job_item_ids())


func busy() -> bool:
	return over or moving_to != ""


func can_hide() -> bool:
	return ObjectiveData.HIDES.has(room)


func progress_text() -> String:
	var job := ObjectiveData.job(number)
	var have := bag.filter(func(id: String) -> bool: return id in job_item_ids()).size()
	match number:
		1, 3: return "%d / %d delivered%s" % [placed, job["count"], "  (carrying one)" if have > 0 else ""]
		2: return "Fuses %d / 3   Fitted %d / 3" % [have + fitted.size(), fitted.size()]
		6: return "Pages %d / 3" % have
	return "%s %d / %d" % ["Tapes" if number == 4 else "Clapper", have, job["count"]] \
			+ ("   Wrench found" if has_wrench else "")


## Things to do here besides walking, hiding and picking up: [id, label].
func actions() -> Array:
	var job := ObjectiveData.job(number)
	var list := []
	if busy() or hidden:
		return list
	if number == 2 and room == "6" and not knows_order:
		list.append(["chart", "Read the wall chart"])
	if room != job["to"]:
		return list
	match number:
		1, 3:
			if has_job_item():
				list.append(["deliver", job["verb"]])
		2:
			for id: String in bag:
				if items[id]["kind"] == "fuse":
					list.append(["fit " + id, "Fit the %s fuse" % items[id]["key"]])
		4, 5:
			if bag.size() >= job["count"]:
				list.append(["deliver", job["verb"]])
		6:
			if bag.size() >= 3 and not shutting_down:
				list.append(["shutdown", "Shut down the transmitter"])
	return list


# --- Player actions ---------------------------------------------------------

func move(to: String, slow: bool) -> void:
	if busy() or hidden or to not in ObjectiveData.LINKS[room]:
		return
	moving_to = to
	_move_left = SLOW_SEC if slow else QUICK_SEC
	shutting_down = false
	shutdown = 0.0
	_follower = ""
	if at.get("barnaby", "") == room and not (facing and light_on):
		_follower = "barnaby"
	elif at.get("wallace", "") == room and not slow:
		_follower = "wallace"
	if slow:
		_make_noise(0.08)
	else:
		_make_noise(0.7 if number == 1 and not bag.is_empty() else 0.5)


func pick(id: String) -> void:
	if busy() or hidden or not light_on or not items.has(id) or items[id]["room"] != room:
		return
	if at.get("odette", "") == room:
		cue.emit("Not while she is watching. Dazzle her first.")
		return
	var kind: String = items[id]["kind"]
	if kind == "battery":
		battery = minf(battery + 50.0, 100.0)
		items[id]["room"] = ""
		cue.emit("Found a spare battery.")
		return
	if kind == "wrench":
		has_wrench = true
		items[id]["room"] = ""
		_make_noise(0.1)
		cue.emit("A wrench. Now the bell.")
		return
	if kind == "clapper" and not has_wrench:
		cue.emit("The clapper is bolted in. Find a wrench.")
		return
	if ObjectiveData.job(number).get("one_at_a_time", false) and has_job_item():
		cue.emit("You can only carry one.")
		return
	if understudy_here() and _here["understudy"] > FORM_GRACE_SEC:
		_die("understudy")
		return
	items[id]["room"] = ""
	bag.append(id)
	_make_noise(0.1)
	if kind == "toy" and pippin_count < 0.0:
		_start_count()
	if kind == "clapper":
		cue.emit("[a bedside bell tries to ring, and cannot]")


func read_memo() -> void:
	if not busy() and not hidden and light_on and memo_room == room:
		memo_room = ""
		memo_read.emit(number)


func act(id: String) -> void:
	if not actions().any(func(entry: Array) -> bool: return entry[0] == id):
		return
	match id.get_slice(" ", 0):
		"chart":
			knows_order = true
			cue.emit("Wall chart: %s, %s, %s" % fuse_order)
		"deliver":
			if number in [1, 3]:
				bag.clear()
				placed += 1
				if placed >= ObjectiveData.job(number)["count"]:
					_win()
			else:
				_win()
		"fit":
			_fit(id.get_slice(" ", 1))
		"shutdown":
			shutting_down = true
			_make_noise(0.8)


func _fit(id: String) -> void:
	if items[id]["key"] == fuse_order[fitted.size()]:
		bag.erase(id)
		fitted.append(id)
		if fitted.size() == 3:
			_win()
	else:
		bag.append_array(fitted)
		fitted.clear()
		_make_noise(1.0)
		cue.emit("[BANG] Wrong order. The fuses pop out.")


func toggle_light() -> void:
	if not over:
		light_on = not light_on and battery > 0.0


func toggle_hide() -> void:
	if busy() or (not hidden and not can_hide()):
		return
	hidden = not hidden
	holding = false
	if hidden:
		light_on = false
		shutting_down = false
		shutdown = 0.0
		_exposed = 0.0
		_hide_repeats = _hide_repeats + 1 if _last_hide == room else 1
		_last_hide = room


func _make_noise(amount: float) -> void:
	noise = minf(noise + amount, 1.0)


func _win() -> void:
	over = true
	won.emit()


## Seconds before the lights come back on, or -1 for a job with no time limit.
func time_left() -> float:
	var limit: float = ObjectiveData.job(number).get("time_limit", -1.0)
	return maxf(limit - time, 0.0) if limit > 0.0 else -1.0


func _die(who: String) -> void:
	if not over:
		over = true
		died.emit(who)


# --- Time -------------------------------------------------------------------

func tick(delta: float) -> void:
	if over:
		return
	time += delta
	if time_left() == 0.0:
		_die("lights") # Out of time: the power is back and the job is unfinished.
		return
	noise = maxf(noise - 0.07 * delta, 0.0)
	if light_on:
		battery = maxf(battery - 0.45 * delta, 0.0)
		if battery <= 0.0:
			light_on = false
			cue.emit("[the flashlight dies] Leave it off to let it recover.")
	elif battery < 15.0:
		battery += 0.6 * delta
	breath = clampf(breath + (-delta if hidden and holding else delta * 1.5), 0.0, BREATH_SEC)
	if breath <= 0.0:
		holding = false
	if moving_to != "":
		_move_left -= delta
		if _move_left <= 0.0:
			room = moving_to
			moving_to = ""
			_arrived()
	if shutting_down:
		shutdown += delta
		if shutdown >= SHUTDOWN_SEC:
			_win()
			return
	if number == 6:
		_tick_pairs(delta)
	for who: String in awake:
		if over:
			return
		_timer[who] += delta
		match who:
			"wallace": _tick_wallace(delta)
			"odette": _tick_odette(delta)
			"pippin": _tick_pippin(delta)
			"barnaby": _tick_barnaby(delta)
			"understudy": _tick_understudy(delta)


func _arrived() -> void:
	for who: String in _here:
		_here[who] = 0.0
	_dazzle = 0.0
	_unseen = 0.0
	_exposed = 0.0
	barnaby_near = false
	if at.get("odette", "") != "" and at["odette"] in ObjectiveData.LINKS[room]:
		_timer["odette"] = maxf(_timer["odette"], 3.0)
	if _follower != "" and room != "B" and hunter_here() == "":
		_send(_follower, room)
		if _follower == "barnaby":
			barnaby_near = true
			cue.emit("[a bell, right behind you]")
		else:
			_here["wallace"] = 1.0
			cue.emit("[he heard you run]")
	_follower = ""


func _tick_pairs(delta: float) -> void:
	_pair_time += delta
	if _pair_time < ObjectiveData.PAIR_SEC or hunter_here() != "" or understudy_here() \
			or pippin_count >= 0.0 or moving_to != "":
		return
	_pair_time = 0.0
	_pair = (_pair + 1) % ObjectiveData.PAIRS.size()
	_wake(ObjectiveData.PAIRS[_pair])
	blinked.emit()
	cue.emit("[something powers down. Something else wakes.]")


# --- Hunter movement --------------------------------------------------------

func _far_room() -> String:
	var rooms := []
	for least: int in [3, 2, 1]:
		rooms = ObjectiveData.LINKS.keys().filter(func(where: String) -> bool:
			return where != "B" and where not in at.values() 					and ObjectiveData.distance(where, room) >= least)
		if not rooms.is_empty():
			break
	return rooms[rng.randi_range(0, rooms.size() - 1)]


func _taken(where: String, who: String) -> bool:
	return at.keys().any(func(other: String) -> bool:
		return other != who and other != "understudy" and at[other] == where)


## Moves a hunter; entering or leaving the player's sight always costs a blink.
func _send(who: String, to: String) -> void:
	if _taken(to, who):
		return
	var was_here: bool = at[who] == room
	at[who] = to
	_timer[who] = 0.0
	_here[who] = 0.0
	if was_here or to == room:
		blinked.emit()
	if to == room:
		_exposed = 0.0
		_unseen = 0.0
		barnaby_near = false


func _leave(who: String) -> void:
	# Away from the player, and slow to come back.
	_send(who, _far_room())
	_timer[who] = -6.0


func _warn(who: String, text: String) -> void:
	var near: bool = at[who] in ObjectiveData.LINKS[room]
	var key := "%s %s %s" % [who, at[who], room]
	if near and _warned != key:
		_warned = key
		cue.emit("[%s, from the %s]" % [text, ObjectiveData.NAMES[at[who]]])


## The shared hide-and-hold-your-breath rule. True once the hunter gives up.
func _searching(who: String, delta: float, seconds: float, repeats: int) -> bool:
	_here[who] += delta
	if not holding:
		_exposed += delta
		if _exposed > EXPOSED_SEC:
			_die(who)
			return false
	if _hide_repeats >= repeats and _here[who] > seconds * 0.6:
		_die(who)
		return false
	return _here[who] >= seconds


func _tick_wallace(delta: float) -> void:
	if at["wallace"] == room:
		if hidden:
			if _searching("wallace", delta, 5.0, 4):
				_leave("wallace")
		elif moving_to == "":
			_here["wallace"] += delta
			if _here["wallace"] >= REACT_SEC:
				_die("wallace")
		return
	_warn("wallace", "pans rattle")
	if _timer["wallace"] < 3.6 or moving_to != "":
		return
	var hears := noise + (0.15 if light_on and at["wallace"] in ObjectiveData.LINKS[room] else 0.0)
	if hears > 0.3:
		_send("wallace", ObjectiveData.step_toward(at["wallace"], room))
	else:
		_wander("wallace")
	_timer["wallace"] = 0.0


func _wander(who: String) -> void:
	var ways: Array = ObjectiveData.LINKS[at[who]].filter(
			func(where: String) -> bool: return where != "B")
	_send(who, ways[rng.randi_range(0, ways.size() - 1)])


func _tick_odette(delta: float) -> void:
	if at["odette"] == room:
		if moving_to != "":
			return
		_here["odette"] += delta
		if hidden:
			if _here["odette"] >= 6.0:
				_leave("odette")
			return
		_dazzle = _dazzle + delta if beam and light_on else 0.0
		if _dazzle >= DAZZLE_SEC:
			cue.emit("[wings retreat]")
			_leave("odette")
		elif _here["odette"] >= ODETTE_REACT_SEC:
			_die("odette")
		return
	_warn("odette", "pages rustle")
	if _timer["odette"] >= 5.0 and moving_to == "":
		if rng.randf() < 0.8:
			var next := ObjectiveData.step_toward(at["odette"], room)
			_send("odette", next if next != "B" else at["odette"])
		else:
			_wander("odette")
		_timer["odette"] = 0.0


func _start_count() -> void:
	pippin_count = COUNT_SEC
	cue.emit("[Pippin: One... two...]")


func _tick_pippin(delta: float) -> void:
	if at["pippin"] == room and pippin_count < 0.0:
		if _searching("pippin", delta, 4.0, 99):
			_send("pippin", "")
			_timer["pippin"] = 0.0
			cue.emit("[Pippin: You win!]")
		return
	if pippin_count >= 0.0:
		pippin_count -= delta
		if pippin_count >= 0.0 or moving_to != "":
			pippin_count = maxf(pippin_count, 0.0)
			return
		pippin_count = -1.0
		cue.emit("[Pippin: Ready or not!]")
		if not hidden or _pippin_spot == room:
			_die("pippin")
			return
		_pippin_spot = room
		var other := hunter_here()
		if other != "":
			_leave(other)
		_send("pippin", room)
	elif number == 6 and _timer["pippin"] >= 14.0:
		_start_count()


func _tick_barnaby(delta: float) -> void:
	if at["barnaby"] == "":
		return
	if at["barnaby"] == room:
		if moving_to != "":
			return
		if hidden:
			if _searching("barnaby", delta, 5.0, 4):
				_leave("barnaby")
			return
		if facing and light_on:
			return
		_unseen += delta
		if _unseen >= BARNABY_STEP_SEC:
			_unseen = 0.0
			if barnaby_near:
				_die("barnaby")
			else:
				barnaby_near = true
				blinked.emit()
				cue.emit("[a bell, much closer]")
		return
	_warn("barnaby", "a bedside bell rings once")
	if _timer["barnaby"] >= 3.4 and moving_to == "":
		var next := ObjectiveData.step_toward(at["barnaby"], room)
		_send("barnaby", next if next != "B" else at["barnaby"])
		_timer["barnaby"] = 0.0


func _tick_understudy(delta: float) -> void:
	if at["understudy"] == room:
		if moving_to == "":
			_here["understudy"] += delta
			if _here["understudy"] >= FORM_SEC:
				_die("understudy")
		return
	if _timer["understudy"] < 8.0 or moving_to != "":
		return
	_timer["understudy"] = 0.0
	var near: Array = [room] + ObjectiveData.LINKS[room]
	var rooms := near.filter(func(where: String) -> bool: return ObjectiveData.FORMS.has(where))
	if not rooms.is_empty():
		_send("understudy", rooms[rng.randi_range(0, rooms.size() - 1)])
