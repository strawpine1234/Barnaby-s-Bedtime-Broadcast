class_name Objective3D
extends Control
## The after-hours jobs as walkable 3D: WASD and mouselook through the studio's
## rooms, with a flashlight, while the hunters of that job stalk the rooms around you.
## Rooms, hunters and items come from blender/export_pantry3d.py.
##
## Wallace walks: he shambles after the player, very slowly, the whole time, lit or
## not, watched or not, round the furniture and through the doorways (FloorGrid finds
## his way), and never into the booth. Hide and he searches; reach you and he has you.
##
## No other hunter is ever seen walking. Each changes place only when nobody is looking
## at it: out of view, behind a wall, or in the dark (the flashlight dies for a moment
## whenever one moves in or next to your room). Where it stands it is alive: it
## breathes, sways, lifts and lowers its arms, and turns its head to follow you.
##
## Job 1 (Stock the Pantry) keeps its own crates and clock. Jobs 2 to 6 keep their
## items, fuse order and deliveries in an ObjectiveSim, as the 2D version does; this
## screen only places things in 3D and runs the hunters.

signal finished(survived: bool)

const VIEW := Vector2(1280, 720)
const DIR := "res://assets/pantry3d/"
const ALL_ROOMS := ["B", "4B", "4A", "2", "3", "1B", "1A", "5", "6", "P", "7A", "7B", "G"]
const STAFF := "S" ## Behind the East Hall's staff door: opens once five notes are found.
const BUILT := ["B", "4B", "4A", "2", "3", "1B", "1A", "5", "6", "P", "7A", "7B", "G", "S"]
## Each job's note lies in its own room. The sixth is in the Staff Room vent.
const MEMO_ROOMS := {1: "P", 2: "G", 3: "3", 4: "1A", 5: "2"}
const SHELF_MEMO := [-2.55, 2.58, 1.345] ## Job 5's note: lying flat on the stack of books on a Prop Store shelf.
const PANTRY_ROOMS := ["B", "4B", "4A", "2", "1B", "6", "P"] ## The booth and its corridor are open for job 1 too.
const AFTER_NOTE_AT := [1.0, 2.12, 1.05] ## The sticky note, stuck over the right-hand monitor in the booth (room coordinates).
const EYE := 1.55
const CROUCH := 0.72 ## Eye height while hiding.
const HEAD := 1.6 ## Top of the player's body; anything wholly above it cannot stop a walker.
const STEP_UP := 0.36 ## Low enough to walk up onto: the Bedroom Stage.
const WALK := 2.1
const CREEP := 0.95
const SPRINT := 3.6 ## Running, with Shift, while there is stamina.
const STEP_SEC := {"creep": 0.7, "walk": 0.48, "run": 0.3} ## Time between footsteps.
const STAMINA_DRAIN := 0.2 ## Of a full bar, per second of running: five seconds of it.
const STAMINA_REST := 0.14 ## Back per second while not running.
const WINDED_UNTIL := 0.35 ## Run dry and you cannot run again until the bar is back this far.
const CARRY_SLOW := 0.8
const LOOK := 0.0026 ## Radians per pixel of mouse movement, before sensitivity.
const REACH := 2.4 ## How far the hands reach for crates, items and notes.
const DOOR_DEPTH := 0.8 ## How close to a doorway counts as walking into it.
const DOOR_HALF := 0.6
const HIDE_REACH := 1.5 ## How close to a hiding place you must be to get in.
const BATTERY_DRAIN := 0.45 ## Percent per second with the flashlight on.
const BATTERY_REST := 0.6 ## Percent per second back, while off, up to 15%.
const TORCH_ANGLE := 24.0
const TORCH_RANGE := 13.0
const KILL_RANGE := 1.5
const GRACE_SEC := 1.4 ## In reach this long, and Wallace has you.
const WALLACE_SPEED := 0.42 ## Metres a second, on average: slow, but he never stops coming.
const WALLACE_TURN := 1.4 ## Radians a second he turns as he shuffles round.
const STRIDE := 0.45 ## Floor covered by each step of his shamble.
const REPATH_SEC := 0.8 ## How often he works out his way to you afresh.
const DOOR_SQUEEZE := 1.5 ## Nearer a doorway than this, he squeezes and stoops to get through.
## In the Pantry, Wallace throws: let him see you this long and he stops, digs into the split
## in his belly, rips out a rotten chunk and throws it at you. It slows you to a crawl for
## SLOW_SEC, with no running and no hiding, while he waddles after you faster.
const SIGHT_SEC := 4.0
const SIGHT_RANGE := 16.0 ## Metres he sees across, in the dark or not.
const SIGHT_ANGLE := 75.0 ## Degrees either side of the way he faces.
const THROW_SEC := 2.6 ## The whole throw, from the dig to the follow-through; he stands still.
const THROW_AT := 2.05 ## When the chunk leaves his hand.
## His right arm through the throw: [time, (forward, outward, elbow)]. Into the belly, a dig,
## out with the chunk, wound up over his head, and over and down at you.
const THROW_ARM := [[0.0, Vector3.ZERO], [0.55, Vector3(-0.3, -0.8, 0.7)], [1.25, Vector3(-0.3, -0.8, 0.8)],
		[1.5, Vector3(0.8, -0.9, 0.1)], [1.95, Vector3(2.8, 0.3, 0.5)], [2.15, Vector3(1.3, 0.0, 0.1)],
		[THROW_SEC, Vector3(0.6, 0.0, 0.2)]]
const CHUNK_HAND := Vector3(-0.04, -0.44, 0.36) ## The chunk in his hand, in his forearm's space.
const CHUNK_SPEED := 8.5
const CHUNK_STEER := 12.0 ## How hard it curves after you, metres a second each second.
const CHUNK_HIT := 0.75 ## How close it must come to your head.
const SLOW_SEC := 4.0
const SLOWED := 0.3 ## Of your walking speed, while slowed.
const WALLACE_HASTE := 2.4 ## How much faster he waddles while you are slowed.
const RETREAT_MIN := 3.0 ## Held in the light between these many seconds (picked
const RETREAT_MAX := 5.0 ## afresh each time he settles), and Wallace leaves the room.
const OUT_NEAR := Vector2(0.9, 1.3) ## How long the flashlight dies when one moves in your room.
const OUT_FAR := 0.45 ## And when one shuffles about next door.
const SETTLE_SEC := 6.0 ## After you change rooms nobody follows for this long.
const BREATH_SEC := 8.0
const EXPOSED_SEC := 0.9 ## Breathing while something searches your hiding place.
const SEARCH_SEC := 5.0
const SEARCH_REPEATS := 4 ## Hide in the same room this many times running and you are found.
const DAZZLE_SEC := 2.0
## Odette rests on the Bedroom Stage, then is gone from it and comes running at you.
## A flash (right click) sends her running back.
const ODETTE_REST_MIN := 15.0 ## Seconds from one rush to the next. Nowhere is safe, not even the booth.
const ODETTE_REST_MAX := 40.0
const ODETTE_WAKE_SEC := 0.9 ## Head up, wings out, before she goes.
const ODETTE_GONE_SEC := 1.2 ## Only her wings are heard, before the run.
const ODETTE_RUN_FROM := 9.0 ## Metres of floor from you where her run begins.
const ODETTE_SPEED := 4.6 ## Faster than you can run.
const ODETTE_REACH := 1.1
const ODETTE_CLEAR := 0.25 ## How near her middle comes to anything.
const ODETTE_REEL_SEC := 0.8
const ODETTE_SETTLE_SEC := 0.7
const ODETTE_STUCK_SEC := 6.0 ## How long she hunts for a way to you before giving up.
const ODETTE_HIDDEN_SEC := 6.0 ## How long she waits by a hiding place.
const ODETTE_STAGE := Vector2(0.7, 4.5) ## Where she rests, in the Bedroom Stage's metres.
const SPARE_CHARGE := 20.0 ## Percent a spare battery on the furniture gives back.
const SPARE_BACK_MIN := 10.0 ## Seconds before another turns up somewhere else.
const SPARE_BACK_MAX := 20.0
const SPARES_PER_ROOM := 2
const FLASH_COST := 10.0 ## Percent of the battery.
const FLASH_WAIT := 4.0
const FLASH_RANGE := 14.0
const FLASH_ANGLE := 35.0
const BARNABY_PAUSE_SEC := Vector2(2.0, 5.0) ## How long he stands about before walking on.
const BARNABY_WALK_SPEED := 1.0 ## Metres a second, wandering.
const BARNABY_ALERT_SEC := 0.8 ## He sees you, raises his arms, and then comes.
const BARNABY_RUSH_SPEED := 4.2 ## Metres a second: faster than you can run.
const BARNABY_REACH := 1.1 ## This near, and he has you.
const COUNT_SEC := 10.0 ## His first count; each one after is shorter.
const PIPPIN_COUNTS := [10, 8, 6, 5]
const PEEK_EVERY := Vector2(18.0, 32.0) ## Seconds between one peek round a doorway and the next.
const PEEK_SEC := 5.0 ## Not flashed in this long, he starts a count.
const PIPPIN_SEARCH_SEC := 4.0
const PIPPIN_EVERY_SEC := 14.0
const FORM_SEC := 8.0
const FORM_GRACE_SEC := 1.5
const UNDERSTUDY_MOVE_SEC := 8.0
const SHUTDOWN_SEC := 5.0
const FLINCH_SEC := 0.5
const BRIEF_SEC := 10.0
const CUT_SEC := 0.45 ## Static between rooms.
const LIGHTS_ON_SEC := 3.5
const WIN_SEC := 1.8
const GOLD := Color(0.85, 0.75, 0.48)
const PALE := Color(0.78, 0.76, 0.66)
const RED := Color(0.9, 0.3, 0.2)
const POSES := {"wallace": ["rest", "reach", "arms"], "odette": ["rest", "lean", "wings"],
		"pippin": ["rest", "wave", "count"], "barnaby": ["rest", "bell", "reach"], "understudy": ["rest"]}
## What each pose does to the joints. l and r: (forward, outward, elbow bend) for the arm
## on the hunter's -x and +x side; head: (nod, turn, tilt); lean: the whole body tipped forward.
## Hunters move between these slowly in plain view, but never step from where they stand.
const GESTURES := {
	"wallace": {"rest": {}, "reach": {"r": Vector3(1.2, 0.1, 0.3), "lean": 0.08, "head": Vector3(0.1, 0, 0)},
		"arms": {"l": Vector3(1.25, 0, 0.2), "r": Vector3(1.35, 0, 0.2), "lean": 0.06}},
	"odette": {"rest": {"l": Vector3(0.5, 0.15, 0), "r": Vector3(0.5, 0.15, 0), "head": Vector3(0.12, 0, 0)},
		"lean": {"l": Vector3(0.2, 0.35, 0), "r": Vector3(-0.3, 0.1, 0), "lean": 0.16, "head": Vector3(-0.1, 0, 0.5)},
		"wings": {"l": Vector3(0.1, 1.15, 0), "r": Vector3(0.1, 1.0, 0), "head": Vector3(0.05, 0, -0.3)}},
	"pippin": {"rest": {}, "wave": {"l": Vector3(0.4, 2.0, 0.5), "r": Vector3(0.2, 0.2, 0.2), "head": Vector3(0, 0, -0.2)},
		"count": {"l": Vector3(1.5, -0.35, 1.0), "r": Vector3(1.5, -0.35, 1.0), "head": Vector3(0.1, 0, 0)}},
	"barnaby": {"rest": {}, "bell": {"l": Vector3(1.5, 0.15, 0.7), "head": Vector3(0, 0, -0.3)},
		"reach": {"l": Vector3(1.3, 0, 0.4), "r": Vector3(1.65, 0.1, 0.3), "lean": 0.08}},
}
const GESTURE_MIN := 3.0 ## Seconds a hunter holds one pose before easing into another.
const GESTURE_MAX := 7.0
const GESTURE_RATE := 0.9 ## How quickly limbs ease toward a new pose: slow, like a tired motor.
const LOOK_RATE := 0.8 ## How quickly a head turns to follow you.
const LOOK_TURN := 0.75 ## The furthest a head turns from where the body faces.
const CHEST := {"wallace": 1.3, "odette": 1.55, "pippin": 0.7, "barnaby": 1.6, "understudy": 1.25}
const LOOPS := {"wallace": "breath_loop", "odette": "talons_loop"} ## Heard from where they stand.
const COUNT_SPOT := Vector3(-0.5, 0.0, -3.9) ## Pippin counts here, on the Playroom Set, facing the wall.
const HAND := Vector3(0.3, -0.42, -0.62)
const BREATH_HINT := "SOMETHING IS HERE.  Hold the left mouse button to hold your breath."
const HINTS := {
	1: "Wallace never stops coming. Keep moving, and never let him watch you for long: he throws.",
	2: "Odette rests on the Bedroom Stage, but not for long. Right click to flash her when she runs at you.",
	3: "Each toy starts Pippin counting. Be hidden in time. Right click to flash him off the doorways.",
	4: "Count the costume forms against the room's tag. One too many? Touch nothing and leave.",
	5: "Barnaby wanders, ringing his bell in each new room. Never share a room with him. Wallace follows.",
	6: "They are all awake, two at a time. Everything you learned still works.",
}

const PILOT_SPILL := 0.35
## Where each hiding place's furniture is, [low corner, high corner] in the room's
## Blender coordinates: cut out of the room when Pippin wrecks it, and wreck_<room>
## (blender/bbb_wreck.py) put there instead. The booth's desk is left whole.
const WRECKS := {
	"1A": [Vector3(-3.35, 4.36, 0.29), Vector3(-1.25, 6.8, 1.95)], "1B": [Vector3(-4.52, 8.6, -0.01), Vector3(-1.98, 8.9, 3.75)],
	"2": [Vector3(0.55, 3.7, 0.004), Vector3(2.9, 5.85, 1.6)], "3": [Vector3(0.74, 3.6, 0.004), Vector3(3.1, 5.78, 0.58)],
	"4A": [Vector3(0.85, 4.62, -0.01), Vector3(1.47, 5.38, 2.05)], "7A": [Vector3(-1.47, 4.62, -0.01), Vector3(-0.85, 5.38, 2.05)],
	"5": [Vector3(0.45, 4.95, -0.01), Vector3(2.95, 5.95, 2.08)], "6": [Vector3(-2.65, 3.9, 0.005), Vector3(-0.38, 5.05, 1.3)],
	"G": [Vector3(-2.75, 4.05, 0.005), Vector3(-0.18, 5.3, 1.52)],
}

var number := 1 ## Which job; set before the screen is added.
var job := {}
var sim := ObjectiveSim.new() ## Items and deliveries for jobs 2 to 6.
var rng := RandomNumberGenerator.new()
var save_path := SaveData.DEFAULT_PATH
var rooms := {} ## id -> {"node", "data", "doors": [{to, at, normal, locked, label}], "spots", "lamp"}
var open_booth := true ## Job 1 starts in the booth with its corridor open. Tests turn this off to start in the West Hall.
var room := ""
var time := 0.0 ## Seconds played; in the Pantry the lights come back on at the time limit.
var battery := 100.0
var spares: Array[Dictionary] = [] ## {"node", "back": seconds until it is there again, 0 while it is}.
var _spare_places: Array[Dictionary] = [] ## Every flat top in this job: {"room", "at"}.
var light_on := false
var stamina := 1.0 ## 0 to 1.
var slowed := 0.0 ## Seconds left of being slowed by Wallace's throw.
var winded := false ## Ran dry: no running until stamina is back to WINDED_UNTIL.
var carrying := -1 ## Job 1: index of the crate in hand, or -1.
var placed := 0
var crates: Array = [] ## Job 1: {"node", "room", "done"}
var items := {} ## Jobs 2-6: item id -> its node, while it lies somewhere.
var held := "" ## The item id in hand, of those in sim.bag.
var memo_room := ""
var over := false
var paused := false
var pause_menu := PauseMenu.create()
var memo_text := ""
var note_text := "" ## The sticky note, held up to read.
var _sheet: Texture2D ## The note being read: held, or it is gone before it is drawn.
var caption := ""
var hunters := {} ## who -> {"room", "at", "pose", "lit", "here", "next", ...}
var awake: Array = []
var wallace := {} ## The same dictionary as hunters["wallace"], when he is in this job.
var hiding := false ## In this room's hiding place.
var holding := false ## Holding your breath, while hiding.
var breath := BREATH_SEC
var pippin_count := -1.0 ## Seconds left of Pippin's count, or -1.
var shutdown := 0.0
var pair := 0
var pair_time := 0.0

var _survived := false
var _end_time := -1.0
var _lit_up := false
var _caption_time := 0.0
var _cut := 0.0
var _blink := 0.0
var _settle := 0.0
var _stride := 0.0
var _bob := 0.0
var _exposed := 0.0
var _gasp := false
var _hide_room := ""
var _hide_repeats := 0
var _pippin_spot := ""
var wrecked := {} ## Room id -> its hiding place has been torn apart.
var counts := 0 ## Counts started so far.
var count_length := 10 ## How high this one goes.
var _said := 0 ## The last number he said.
var _skip_at := 0.0 ## Seconds left when he jumps ahead, or 0 for an honest count.
var _jumpscare: Array[Texture2D] = []
var _prompt := ""
var _world := Node3D.new()
var _env := Environment.new()
var _body := CharacterBody3D.new()
var _camera := Camera3D.new()
var _torch := SpotLight3D.new()
var _spill := SpotLight3D.new()
var _hand := Node3D.new()
var _wallace: Node3D ## Wallace's node, when he is in this job.
var _floor := FloorGrid.new() ## The floor Wallace finds his way across.
var _slim := FloorGrid.new() ## And Odette's: she is narrow, and gets through tighter gaps.
var _breath: AudioStreamPlayer3D
var _hud := Control.new()
var _camcorder := CamcorderLayer.create()
var _memo_node: Node3D
var _vent_note: Node3D
var _vent_cover: Node3D
var _crowbar_node: Node3D
var has_crowbar := false
var _staff_unlocked := false ## The fifth note was found just now: the staff door opened.
var _chunk: Node3D ## The rotten chunk in flight, or null.
var _chunk_velocity := Vector3.ZERO
var _chunk_time := 0.0
var _blots: Array = [] ## Where the chunk splattered over your view: [centre, radius].
var _carried := {} ## Item id -> its node in the hand.
var _board: Array = [] ## [item id, node] of the fuses fitted into the board, in order.
var _pilots: Array[MeshInstance3D] = []
var flash_wait := 0.0 ## Seconds before the flashlight can flash again.
var _flash_light: SpotLight3D
var _flash_veil: ColorRect
var _pilot_lights: Array[OmniLight3D] = [] ## The pilot lamps' faint light, one per rack of five.
var _hum: AudioStreamPlayer3D
var _form_spare := {} ## Room -> where the Understudy stands among that room's forms.
var _requested := {}
var _ai_moving := false ## While the hunters' own rules move them: a move in sight blinks the flashlight.


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	# Let mouse movement and clicks through the GUI to _input.
	mouse_filter = MOUSE_FILTER_IGNORE
	rng.randomize()
	job = ObjectiveData.job(number)
	add_child(_world)
	_build_environment()
	# The whole studio, every room in its place on one floor plan, walked through seamlessly.
	for id: String in BUILT:
		for path: String in [DIR + "room_%s.glb" % id, DIR + "room_%s.jpg" % id, DIR + "room_%s_shell.glb" % id,
				DIR + "room_%s_mess.glb" % id, DIR + "room_%s_mess.jpg" % id, DIR + "room_%s_mess_normal.jpg" % id,
				DIR + "room_%s_props.glb" % id, DIR + "room_%s_props.jpg" % id, DIR + "room_%s_props_normal.jpg" % id,
				DIR + "room_%s_props2.glb" % id, DIR + "room_%s_props2.jpg" % id, DIR + "room_%s_props2_normal.jpg" % id,
				DIR + "room_%s_set.glb" % id, DIR + "room_%s_set.jpg" % id, DIR + "room_%s_set_normal.jpg" % id,
				DIR + "room_%s_set2.glb" % id, DIR + "room_%s_set2.jpg" % id, DIR + "room_%s_set2_normal.jpg" % id]:
			if ResourceLoader.exists(path) and not ResourceLoader.has_cached(path) \
					and ResourceLoader.load_threaded_request(path) == OK:
				_requested[path] = true
	for id: String in BUILT:
		_build_room(id)
	for id: String in BUILT:
		_ensure_model(id)
	_build_locked_doors()
	_build_floor()
	_build_player()
	for who: String in cast():
		_build_hunter(who)
	if number == 1:
		_build_crates()
	else:
		_start_job()
	_build_memo()
	_build_pilots()
	_build_nightlight()
	_build_spares()
	if uses_forms():
		_build_forms()
	add_child(_camcorder)
	_camcorder.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_hud)
	_hud.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_hud.mouse_filter = MOUSE_FILTER_IGNORE
	_hud.draw.connect(_draw_hud)
	if number == 1 and not open_booth:
		_enter("4A", _door_to("4A", "4B"))
	else:
		_start_in_booth() # Every job begins in the Control Booth, in front of the desk.
	if number == 1:
		_wake(["wallace"])
		_place_wallace("6", _spot_far_from(rooms["6"], Vector3.ZERO))
	else:
		_wake(ObjectiveData.PAIRS[0] if number == 6 else job["hunters"])
	_build_after_note()
	Sfx.mic(true)
	say("[clunk]  The power is out.  Press F for your flashlight.")
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.save_path = save_path
	pause_menu.resumed.connect(func() -> void:
		paused = false
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Esc: the game stops, the mouse is let go and the pause menu comes up.
## Its Resume (or Esc again) goes on, holding the mouse for looking around again.
func pause() -> void:
	paused = true
	Settings.free_mouse()
	pause_menu.sheet = sheet()
	pause_menu.show_menu()


## Controls, the job, and what you have learned of it, for the paper in the pause menu.
func sheet() -> Array[String]:
	var out: Array[String] = [job["title"], "Mouse: look around", "WASD: walk, Shift: run, Ctrl or C: creep",
			"F: flashlight, right click: flash", "E or click: use, hide", "Hold left click while hiding: hold breath",
			"Q or wheel: change what's in your hand", "Esc: pause", job["brief"]]
	if number == 2 and sim.knows_order:
		out.append("Wall chart: %s, %s, %s" % sim.fuse_order)
	if uses_forms():
		var tags := PackedStringArray()
		for id: String in ObjectiveData.FORMS:
			tags.append("%s %d" % [ObjectiveData.NAMES[id], ObjectiveData.FORMS[id]])
		out.append("Costume forms per room: " + ", ".join(tags))
	return out


func _exit_tree() -> void:
	Settings.free_mouse()


## The five notes of the other jobs have been found: the staff door opens.
func staff_open() -> bool:
	if number == 1:
		return false
	var found: Array = SaveData.load_all(save_path)["memos"]
	return [1, 2, 3, 4, 5].all(func(n: int) -> bool: return n in found)


func _door_shut(d: Dictionary) -> bool:
	if d["to"] == STAFF:
		return not staff_open()
	return d["locked"] or d["to"] not in room_list()


func room_list() -> Array:
	if number == 1:
		return PANTRY_ROOMS if open_booth else PANTRY_ROOMS.slice(2)
	return ALL_ROOMS


## Every hunter this job can wake.
func cast() -> Array:
	if number == 1:
		return ["wallace"]
	if number == 6:
		return ["wallace", "odette", "pippin", "barnaby", "understudy"]
	return job["hunters"]


func uses_forms() -> bool:
	return "understudy" in cast()


# --- Building the world -------------------------------------------------------

## Blender's metres (x right, y away, z up) in Godot's (x right, y up, z towards you).
static func b2g(x: float, y: float, z := 0.0) -> Vector3:
	return Vector3(x, z, -y)


static func _point(p: Array) -> Vector3:
	return b2g(p[0], p[1], p[2] if p.size() > 2 else 0.0)


func _build_environment() -> void:
	_env.background_mode = Environment.BG_COLOR
	_env.background_color = Color.BLACK
	# Pitch black: nothing is seen that the flashlight does not reach.
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.45, 0.5, 0.55)
	_env.ambient_light_energy = 0.0
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.fog_enabled = true
	_env.fog_light_color = Color.BLACK
	_env.fog_density = 0.05
	var holder := WorldEnvironment.new()
	holder.environment = _env
	_world.add_child(holder)


func _build_room(id: String) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "room_%s.json" % id))
	var node := Node3D.new()
	node.name = "room_" + id
	node.position = b2g(data["origin"][0], data["origin"][1])
	_world.add_child(node)
	var walls := StaticBody3D.new()
	node.add_child(walls)
	for b: Array in data["boxes"]:
		if b[0][2] - b[1][2] / 2.0 >= HEAD:
			continue # Lintels and things on high shelves: walking under them must never wedge you.
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(b[1][0], b[1][2], b[1][1]).max(Vector3(0.05, 0.05, 0.05))
		shape.shape = box
		shape.position = b2g(b[0][0], b[0][1], b[0][2])
		walls.add_child(shape)
	var doors := []
	for d: Dictionary in data["doors"]:
		doors.append({"to": d["to"], "at": b2g(d["at"][0], d["at"][1]), "normal": b2g(d["normal"][0], d["normal"][1]),
				"locked": _door_shut(d), "label": d["label"]})
	var spots: Array[Vector3] = []
	for s: Array in data["spots"]:
		spots.append(_point(s))
	var bounds: Array = data["bounds"]
	# The light that comes back on when time is up.
	var lamp := OmniLight3D.new()
	lamp.position = b2g((bounds[0] + bounds[1]) / 2.0, (bounds[2] + bounds[3]) / 2.0, data["size"][2] - 0.3)
	lamp.omni_range = maxf(data["size"][0], data["size"][1]) * 1.2
	lamp.light_color = Color(1, 0.88, 0.7)
	lamp.light_energy = 0.55
	lamp.visible = false
	node.add_child(lamp)
	rooms[id] = {"node": node, "data": data, "doors": doors, "spots": spots, "lamp": lamp}


## The floor Wallace finds his way across: every room of this job but the booth, round
## everything standing in them, and never through a shut door.
func _build_floor() -> void:
	var floors: Array[Rect2] = []
	var solids: Array[Rect2] = []
	var booth_floor: Array[Rect2] = [] # Only Odette goes in there.
	for id: String in rooms:
		var data: Dictionary = rooms[id]["data"]
		var at: Vector3 = _room_node(id).position
		var b: Array = data["bounds"]
		if id in room_list() and id != "B":
			floors.append(Rect2(at.x + b[0], at.z - b[3], b[1] - b[0], b[3] - b[2]).grow(0.2))
		elif id == "B":
			booth_floor.append(Rect2(at.x + b[0], at.z - b[3], b[1] - b[0], b[3] - b[2]).grow(0.2))
		for box: Array in data["boxes"]:
			if box[0][2] - box[1][2] / 2.0 >= FloorGrid.TALL or box[0][2] + box[1][2] / 2.0 <= FloorGrid.LOW:
				continue
			var middle := at + b2g(box[0][0], box[0][1])
			var size := Vector2(box[1][0], box[1][1])
			solids.append(Rect2(Vector2(middle.x, middle.z) - size / 2.0, size))
		for door: Dictionary in rooms[id]["doors"]:
			if door["locked"] and door["to"] != "":
				var slab: Vector3 = at + door["at"] - door["normal"] * 0.05
				var size := Vector2(0.06, 1.15) if absf(door["normal"].x) > 0.5 else Vector2(1.15, 0.06)
				solids.append(Rect2(Vector2(slab.x, slab.z) - size / 2.0, size))
	_floor.build(floors, solids)
	_slim.gap = ODETTE_CLEAR
	_slim.build(floors + booth_floor, solids)


## Doorways out of this job's part of the studio are shut, and the staff door never
## opens: a closed door in each.
func _build_locked_doors() -> void:
	var grain := FastNoiseLite.new()
	grain.frequency = 0.03
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.55, 0.5, 0.45))
	ramp.set_color(1, Color.WHITE)
	var texture := NoiseTexture2D.new()
	texture.noise = grain
	texture.color_ramp = ramp
	texture.seamless = true
	var wood := _door_paint(Color(0.3, 0.17, 0.09), 0.75)
	var panel := _door_paint(Color(0.23, 0.125, 0.065), 0.8)
	for mat: StandardMaterial3D in [wood, panel]:
		mat.albedo_texture = texture
		mat.uv1_triplanar = true
		mat.uv1_scale = Vector3(5.0, 0.5, 5.0) # The grain runs up the door.
	var brass := _door_paint(Color(0.55, 0.42, 0.18), 0.35)
	brass.metallic = 0.8
	for id: String in room_list():
		for door: Dictionary in rooms[id]["doors"]:
			if not door["locked"]:
				continue
			var slab := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			shape.shape = BoxShape3D.new()
			(shape.shape as BoxShape3D).size = Vector3(1.15, 2.2, 0.06)
			shape.position.y = 1.1
			slab.add_child(shape)
			_door_box(slab, Vector3(1.15, 2.2, 0.06), Vector3(0, 1.1, 0), wood)
			# Four raised panels and a handle, facing into the room.
			for x: float in [-0.23, 0.23]:
				_door_box(slab, Vector3(0.34, 0.82, 0.02), Vector3(x, 1.55, 0.035), panel)
				_door_box(slab, Vector3(0.34, 0.62, 0.02), Vector3(x, 0.55, 0.035), panel)
			_door_box(slab, Vector3(0.07, 0.18, 0.012), Vector3(0.45, 1.02, 0.036), brass)
			var knob := MeshInstance3D.new()
			knob.mesh = SphereMesh.new()
			(knob.mesh as SphereMesh).radius = 0.035
			(knob.mesh as SphereMesh).height = 0.07
			knob.material_override = brass
			knob.position = Vector3(0.45, 1.02, 0.085)
			slab.add_child(knob)
			# The staff door was never cut through its wall: it stands just in front.
			door["slab"] = slab
			var out := 0.14 if door["to"] == "" else -0.05
			slab.position = door["at"] + door["normal"] * out
			slab.rotation.y = atan2(door["normal"].x, door["normal"].z)
			_room_node(id).add_child(slab)


static func _door_paint(colour: Color, roughness: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.roughness = roughness
	return mat


func _door_box(door: Node3D, size: Vector3, at: Vector3, mat: Material) -> void:
	var mesh := MeshInstance3D.new()
	mesh.mesh = BoxMesh.new()
	(mesh.mesh as BoxMesh).size = size
	mesh.material_override = mat
	mesh.position = at
	door.add_child(mesh)


## Which room a point of the world is in ("" in a doorway between two).
func room_at(world: Vector3) -> String:
	for id: String in rooms:
		var b: Array = rooms[id]["data"]["bounds"]
		var p := world - _room_node(id).global_position
		if p.x >= b[0] and p.x <= b[1] and -p.z >= b[2] and -p.z <= b[3]:
			return id
	return ""


## The room's own model, loaded the first time it is needed.
func _ensure_model(id: String) -> void:
	if not rooms[id].has("model"):
		var model := _model("room_" + id)
		rooms[id]["model"] = model
		rooms[id]["node"].add_child(model)
		_attach_frames(id, model)
		_hang_stars(id)
		_hang_poster(id, model)
		# What was left lying about, and the Prop Store's shelves, have sharper textures of
		# their own and normal maps.
		for part: String in ["mess", "props", "props2", "set", "set2"]:
			if ResourceLoader.exists(DIR + "room_%s_%s.glb" % [id, part]):
				rooms[id]["node"].add_child(_model("room_%s_%s" % [id, part]))
		_add_shell(id)


## The baked door frames stand a little off their walls: carry the back of each
## one into the wall. The booth has frames of its own.
func _attach_frames(id: String, model: Node3D) -> void:
	if id == "B":
		return
	var node := _room_node(id)
	for instance: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var to_room := node.global_transform.affine_inverse() * instance.global_transform
		var back := to_room.affine_inverse()
		var whole := instance.mesh
		var fixed := ArrayMesh.new()
		var moved := 0
		for s in whole.get_surface_count():
			var arrays := whole.surface_get_arrays(s)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			for i in points.size():
				var p := to_room * points[i]
				for door: Dictionary in rooms[id]["doors"]:
					var normal: Vector3 = door["normal"]
					var off: Vector3 = p - door["at"]
					var out := off.dot(normal)
					var along := absf(off.dot(Vector3(-normal.z, 0.0, normal.x)))
					if absf(out - 0.08) < 0.004 and along > 0.52 and along < 0.63 and p.y > -0.06 and p.y < 2.26:
						points[i] = back * (p - normal * (out + 0.01))
						moved += 1
						break
			arrays[Mesh.ARRAY_VERTEX] = points
			fixed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			fixed.surface_set_material(s, whole.surface_get_material(s))
		if moved > 0:
			instance.mesh = fixed


## The star wallpaper along the foot of the hall and corner walls, hung in front of
## the baked band and left open at each doorway.
func _hang_stars(id: String) -> void:
	if id not in ["4A", "7A", "4B", "7B"]:
		return
	var b: Array = rooms[id]["data"]["bounds"]
	var runs := [] # [one end, other end, the way into the room], on the wall's face.
	if id.ends_with("A"):
		for side: float in [-1.0, 1.0]:
			var x: float = b[1] if side > 0 else b[0]
			runs.append([b2g(x, b[2]), b2g(x, b[3]), Vector3(-side, 0, 0)])
	else:
		runs.append([b2g(b[0], b[3]), b2g(b[1], b[3]), b2g(0, -1)])
	var paper := StandardMaterial3D.new()
	paper.albedo_texture = load("res://assets/surfaces/stars.png")
	paper.roughness = 0.9
	paper.albedo_color = Color(0.75, 0.75, 0.75)
	paper.cull_mode = BaseMaterial3D.CULL_DISABLED
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for run: Array in runs:
		var from: Vector3 = run[0]
		var normal: Vector3 = run[2]
		var length := from.distance_to(run[1])
		var along: Vector3 = (run[1] - from) / length
		var gaps := []
		for door: Dictionary in rooms[id]["doors"]:
			if door["normal"].is_equal_approx(normal):
				var middle: float = (door["at"] - from).dot(along)
				gaps.append(Vector2(middle - 0.6, middle + 0.6))
		gaps.sort()
		gaps.append(Vector2(length, length))
		var start := 0.0
		for gap: Vector2 in gaps:
			if gap.x - start > 0.01:
				for corner: Array in [[start, 0.16], [gap.x, 0.16], [gap.x, 1.045], [start, 0.16], [gap.x, 1.045], [start, 1.045]]:
					tool.set_normal(normal)
					tool.set_uv(Vector2(corner[0], -corner[1]) / 0.9)
					tool.add_vertex(from + along * corner[0] + normal * (0.0235 if id.ends_with("A") else 0.0315) + Vector3(0, corner[1], 0))
			start = maxf(start, gap.y)
	tool.generate_tangents()
	var strip := MeshInstance3D.new()
	strip.name = "stars"
	strip.mesh = tool.commit()
	strip.material_override = paper
	_room_node(id).add_child(strip)


## The hosts' posters, as bbb_rooms.poster hangs them: x, y, z, turn, width and who.
const POSTERS := {"4A": [1.446, 3.5, 1.65, -PI / 2, 0.85, "odette"], "7A": [-1.446, 3.5, 1.65, PI / 2, 0.85, "wallace"],
		"4B": [0.8, 4.16, 1.75, 0.0, 0.75, "barnaby"], "7B": [-0.8, 4.16, 1.75, 0.0, 0.75, "pippin"],
		"1B": [-1.2, 8.95, 2.0, 0.0, 0.6, "barnaby"]}
## Where each poster hangs now, on the wall itself: x, y, z of the wall and the turn. The corner and
## studio ones were baked into a doorway (the doors there are real in the walk-through), so they move.
const HUNG := {"4A": [1.45, 3.5, 1.65, -PI / 2], "7A": [-1.45, 3.5, 1.65, PI / 2],
		"4B": [-1.6, 2.9, 1.65, PI / 2], "7B": [1.6, 2.9, 1.65, -PI / 2], "1B": [1.9, 9.0, 2.0, 0.0]}


## A sharp copy in place of the baked one, whose raised pieces are taken off first.
func _hang_poster(id: String, model: Node3D) -> void:
	if not POSTERS.has(id):
		return
	var p: Array = POSTERS[id]
	var normal := b2g(sin(p[3]), -cos(p[3]))
	var along := Vector3(absf(normal.z), 0.0, absf(normal.x))
	var centre := b2g(p[0], p[1], p[2])
	var half: Vector3 = along * (p[4] / 2.0 + 0.02) + Vector3(0, p[4] * 0.72, 0)
	var cut := AABB(centre - normal * 0.004 - half, Vector3.ZERO).expand(centre + normal * 0.04 + half).abs()
	var node := _room_node(id)
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_cut_mesh(mesh, node.global_transform.affine_inverse() * mesh.global_transform, cut)
	var sheet := MeshInstance3D.new()
	sheet.name = "host_poster"
	var quad := QuadMesh.new()
	quad.size = Vector2(p[4], p[4] * 2260.0 / 1600.0)
	sheet.mesh = quad
	var paper := StandardMaterial3D.new()
	paper.albedo_texture = load("res://assets/surfaces/%s_poster.png" % p[5])
	paper.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	paper.roughness = 0.85
	sheet.material_override = paper
	var hung: Array = HUNG[id]
	var facing := b2g(sin(hung[3]), -cos(hung[3]))
	sheet.position = b2g(hung[0], hung[1], hung[2]) + facing * 0.0015 # Flat on the wall.
	sheet.rotation.y = atan2(facing.x, facing.z)
	_room_node(id).add_child(sheet)


## Looks of the floors, walls and ceilings, as numbered in shaders/surface.gdshader.
const LOOKS := ["plaster", "painted", "brick", "block", "wallpaper", "studio", "panel", "ceiling",
		"concrete", "lino", "boards", "carpet", "playmat", "studio_floor"]
static var _surfaces := {}


## The room's floor, walls and ceiling, drawn in fine detail by the surface shader.
func _add_shell(id: String) -> void:
	var path := DIR + "room_%s_shell.glb" % id
	var looks: Dictionary = rooms[id]["data"].get("shell", {})
	if looks.is_empty() or not ResourceLoader.exists(path):
		return
	var shell: Node3D = (_resource(path) as PackedScene).instantiate()
	for mesh: MeshInstance3D in shell.find_children("shell_*", "MeshInstance3D", true, false):
		var part := mesh.name.trim_prefix("shell_").get_slice("_", 0) # Blender's .002 arrives as _002.
		if looks.has(part):
			mesh.material_override = _surface(looks[part]["look"], looks[part]["color"])
	rooms[id]["node"].add_child(shell)


static func _surface(look: String, color: Array) -> ShaderMaterial:
	var key := "%s %s" % [look, color]
	if not _surfaces.has(key):
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://shaders/surface.gdshader")
		mat.set_shader_parameter("look", maxi(LOOKS.find(look), 0))
		mat.set_shader_parameter("base_color", Vector3(color[0], color[1], color[2]))
		mat.set_shader_parameter("fine_tex", preload("res://assets/surfaces/fine.png"))
		mat.set_shader_parameter("blot_tex", preload("res://assets/surfaces/blot.png"))
		mat.set_shader_parameter("cells_tex", preload("res://assets/surfaces/cells.png"))
		_surfaces[key] = mat
	return _surfaces[key]


func _resource(path: String) -> Resource:
	if _requested.has(path):
		_requested.erase(path)
		return ResourceLoader.load_threaded_get(path)
	return load(path)


## A baked model in the baked texture that sits beside it (Godot drops the copy in the .glb).
func _model(name: String) -> Node3D:
	var model: Node3D = (_resource(DIR + name + ".glb") as PackedScene).instantiate()
	var skin := StandardMaterial3D.new()
	skin.albedo_texture = _resource(DIR + name + ".jpg")
	skin.roughness = 0.85
	skin.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if ResourceLoader.exists(DIR + name + "_normal.jpg"):
		skin.normal_enabled = true
		skin.normal_texture = _resource(DIR + name + "_normal.jpg")
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = skin
	return model


func _build_player() -> void:
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = HEAD - 0.1 # A hand's width under anything that is kept.
	shape.shape = capsule
	shape.position.y = capsule.height / 2.0
	_body.add_child(shape)
	_body.collision_mask = 1
	_body.floor_snap_length = 0.4
	_world.add_child(_body)
	_camera.position.y = EYE
	_camera.fov = 70.0
	_camera.near = 0.05
	_camera.current = true
	_body.add_child(_camera)
	_torch.position = Vector3(0.16, -0.14, 0.0)
	_torch.spot_angle = TORCH_ANGLE
	_torch.spot_angle_attenuation = 1.4
	_torch.spot_range = TORCH_RANGE
	_torch.light_energy = 3.2
	_torch.light_color = Color(1, 0.92, 0.78)
	_torch.shadow_enabled = true
	_camera.add_child(_torch)
	_spill.position = _torch.position
	_spill.spot_angle = 34.0 # A thin halo round the beam; past it, nothing.
	_spill.spot_range = 7.0
	_spill.light_energy = 0.05
	_spill.light_color = _torch.light_color
	_camera.add_child(_spill)
	_hand.position = HAND
	_camera.add_child(_hand)
	_set_light(false)


## A hunter in jointed parts, each in its own baked texture: the body, and under it
## empties at the neck, shoulders and elbows that the game turns.
func _rig(who: String) -> Dictionary:
	var model: Node3D = (_resource(DIR + who + "_rig.glb") as PackedScene).instantiate()
	var joints := {"body": model}
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var part := "body"
		var above := mesh.get_parent()
		if above.name.begins_with(who + "_j_"):
			part = above.name.trim_prefix(who + "_j_")
			joints[part] = above
		var skin := StandardMaterial3D.new()
		skin.albedo_texture = _resource(DIR + "%s_%s.jpg" % [who, part])
		skin.roughness = 0.85
		if who == "odette": # Her feathers are thin: seen from behind too, as the wings swing.
			skin.cull_mode = BaseMaterial3D.CULL_DISABLED
		skin.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		mesh.material_override = skin
	return joints


func _build_hunter(who: String) -> void:
	var node := Node3D.new()
	node.name = who
	var pivot := Node3D.new() # Odette's flinch tips this, never the hunter's place.
	node.add_child(pivot)
	var joints := {}
	if who == "understudy":
		pivot.add_child(_model("form_blood")) # As still as the dummies it stands among.
	else:
		joints = _rig(who)
		pivot.add_child(joints["body"])
	node.visible = false
	_world.add_child(node)
	var still := {"l": Vector3.ZERO, "r": Vector3.ZERO, "head": Vector3.ZERO, "lean": 0.0}
	var h := {"room": "", "at": Vector3.ZERO, "pose": "rest", "lit": 0.0, "reach": 0.0, "next": 5.0, "since": 0.0,
			"hold": RETREAT_MIN, "here": 0.0, "dazzle": 0.0, "flinch": 0.0,
			"state": "", "node": node, "pivot": pivot, "joints": joints, "loop": null,
			"goal": still.duplicate(), "now": still.duplicate(), "look": Vector2.ZERO,
			"clock": rng.randf_range(0.0, 60.0), "gesture": rng.randf_range(GESTURE_MIN, GESTURE_MAX)}
	if LOOPS.has(who):
		var loop := AudioStreamPlayer3D.new()
		loop.stream = load(Sfx.path(LOOPS[who]))
		loop.bus = &"Mic"
		loop.unit_size = 3.0
		loop.max_db = 3.0
		loop.finished.connect(loop.play)
		_world.add_child(loop)
		h["loop"] = loop
	hunters[who] = h
	if who == "barnaby":
		# Where he is walking to ("" while he stands), the way there, how far through his steps
		# he is, and how much he is walking and running (0 to 1).
		h.merge({"to": "", "target": Vector2.ZERO, "way": PackedVector2Array(), "way_in": 0.0,
				"step_at": 0.0, "go": 0.0, "run": 0.0})
	if who == "wallace":
		wallace = h
		_wallace = node
		_breath = h["loop"]
		# His shamble: the way he is taking, how far through his steps he is, how much he is
		# walking (0 to 1), squeezing through a doorway (0 to 1), and the twitches of his head.
		h.merge({"path": PackedVector2Array(), "path_in": 0.0, "gait": 0.0, "steps": 0, "moving": 0.0,
				"squeeze": 0.0, "jerk": Vector3.ZERO, "jerk_t": 0.0, "jerk_in": 3.0, "still": false,
				# His throw: how long he has seen you, how far into the throw he is (-1: not
				# throwing), the chunk in his hand, how much he hurries, and whether he throws at all.
				"sight": 0.0, "throw": -1.0, "held": null, "haste": 0.0, "throws": number == 1})


func _build_crates() -> void:
	var store: Dictionary = rooms["2"]
	for i in job["count"]:
		var at: Array = store["data"]["items"][i]
		var crate := _pickable("crate", 0.46, 0.21)
		crate.position = _point(at)
		crate.rotation.y = rng.randf_range(-0.6, 0.6)
		crate.set_meta("crate", i)
		store["node"].add_child(crate)
		crates.append({"node": crate, "room": "2", "done": false})


## Something the hands can take: its model, and a box the eye can land on.
func _pickable(model: String, size: float, lift: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = 2
	body.collision_mask = 0
	body.add_child(_model(model))
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3.ONE * size
	shape.shape = box
	shape.position.y = lift
	body.add_child(shape)
	return body


static var _tops := {} ## Room id -> its flat tops, worked out once: the models never change.


## Spare batteries lying on chair seats, tables and crates all over the job's rooms.
## Where a top is flat and clear is read off the room's own model, so none floats or sinks.
func _build_spares() -> void:
	for id: String in room_list():
		if id == "B":
			continue
		_ensure_model(id)
		if not _tops.has(id):
			_tops[id] = _flat_tops(id)
		var places: Array = _tops[id].duplicate()
		for i in range(places.size() - 1, 0, -1): # Shuffled with the job's own dice.
			var j := rng.randi_range(0, i)
			var swap: Vector3 = places[i]
			places[i] = places[j]
			places[j] = swap
		for at: Vector3 in places:
			_spare_places.append({"room": id, "at": at})
		var made: Array[Vector3] = []
		for at: Vector3 in places:
			if made.size() >= SPARES_PER_ROOM:
				break
			if made.any(func(other: Vector3) -> bool: return other.distance_to(at) < 1.6):
				continue
			made.append(at)
			var node := _pickable("battery", 0.26, 0.08)
			node.position = at
			node.rotation.y = rng.randf_range(-PI, PI)
			node.set_meta("spare", spares.size())
			_room_node(id).add_child(node)
			spares.append({"node": node, "back": 0.0})


## Points (in the room's own space) on top of furniture: between knee and chest high,
## level for a battery's width, nothing just above, and within reach of open floor.
func _flat_tops(id: String) -> Array[Vector3]:
	var room_node := _room_node(id)
	var wanted: Array[Vector2] = []
	for box: Array in rooms[id]["data"]["boxes"]:
		var top: float = box[0][2] + box[1][2] / 2.0
		if top < 0.4 or top > 1.3 or box[1][0] < 0.2 or box[1][1] < 0.2:
			continue
		for off: Vector2 in [Vector2.ZERO, Vector2(0.28, 0.0), Vector2(-0.28, 0.0), Vector2(0.0, 0.28), Vector2(0.0, -0.28)]:
			var p := b2g(box[0][0] + off.x * box[1][0], box[0][1] + off.y * box[1][1])
			wanted.append(Vector2(p.x, p.z))
	if wanted.is_empty():
		return []
	# Five probes at each: its middle and a little either side.
	var probes: Array[Vector2] = []
	for p: Vector2 in wanted:
		for off: Vector2 in [Vector2.ZERO, Vector2(0.06, 0), Vector2(-0.06, 0), Vector2(0, 0.06), Vector2(0, -0.06)]:
			probes.append(p + off)
	var hits: Array[PackedFloat32Array] = []
	hits.resize(probes.size())
	var area := Rect2(probes[0], Vector2.ZERO)
	for p: Vector2 in probes:
		area = area.expand(p)
	for mesh: MeshInstance3D in room_node.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh == null:
			continue
		var xf := room_node.global_transform.affine_inverse() * mesh.global_transform
		var faces: PackedVector3Array = xf * mesh.mesh.get_faces()
		for f in range(0, faces.size(), 3):
			var a := faces[f]
			var b := faces[f + 1]
			var c := faces[f + 2]
			var low := minf(a.y, minf(b.y, c.y))
			if low > 1.6 or maxf(a.y, maxf(b.y, c.y)) < 0.35:
				continue
			var x0 := minf(a.x, minf(b.x, c.x))
			var x1 := maxf(a.x, maxf(b.x, c.x))
			var z0 := minf(a.z, minf(b.z, c.z))
			var z1 := maxf(a.z, maxf(b.z, c.z))
			if x1 < area.position.x or x0 > area.end.x or z1 < area.position.y or z0 > area.end.y:
				continue
			for i in probes.size():
				var p := probes[i]
				if p.x < x0 or p.x > x1 or p.y < z0 or p.y > z1:
					continue
				var met: Variant = Geometry3D.ray_intersects_triangle(Vector3(p.x, 3.0, p.y), Vector3.DOWN, a, b, c)
				if met != null:
					var list := hits[i]
					list.append((met as Vector3).y)
					hits[i] = list
	var found: Array[Vector3] = []
	for n in wanted.size():
		var height := -1.0
		for y: float in hits[n * 5]:
			if y <= 1.15 and y > height:
				height = y
		if height < 0.4:
			continue
		var good := true
		for k in 5:
			var level := false
			for y: float in hits[n * 5 + k]:
				if absf(y - height) < 0.012:
					level = true
				elif y > height and y < height + 0.2:
					good = false # Something in the way just above.
			good = good and level
		if not good:
			continue
		var world := room_node.global_transform * Vector3(wanted[n].x, height, wanted[n].y)
		var floor_at := Vector2(world.x, world.z)
		var cell := _slim.nearest_open(floor_at)
		if cell.x < 0 or _slim.point_of(cell).distance_to(floor_at) > 0.9:
			continue
		found.append(Vector3(wanted[n].x, height + 0.003, wanted[n].y))
	return found


## The next one turns up on another top: not where this one was, not beside another
## spare and not right by you. With nowhere else to go it stays where it was.
func _move_spare(node: StaticBody3D) -> void:
	var was := node.global_position
	var free: Array[Dictionary] = []
	for place: Dictionary in _spare_places:
		var world: Vector3 = _room_node(place["room"]).global_transform * (place["at"] as Vector3)
		if world.distance_to(was) < 1.6 or world.distance_to(_body.global_position) < 3.0:
			continue
		if spares.any(func(other: Dictionary) -> bool:
				return other["node"] != node and (other["node"] as Node3D).global_position.distance_to(world) < 1.6):
			continue
		free.append(place)
	if free.is_empty():
		return
	var to: Dictionary = free[rng.randi_range(0, free.size() - 1)]
	node.reparent(_room_node(to["room"]), false)
	node.position = to["at"]
	node.rotation.y = rng.randf_range(-PI, PI)


## Take a spare off the furniture. It is left there if the battery is already full.
func take_spare(i: int) -> void:
	var spare: Dictionary = spares[i]
	if over or hiding or spare["back"] > 0.0:
		return
	if battery >= 100.0:
		say("The battery is already full.")
		return
	battery = minf(battery + SPARE_CHARGE, 100.0)
	spare["back"] = rng.randf_range(SPARE_BACK_MIN, SPARE_BACK_MAX)
	var node: StaticBody3D = spare["node"]
	node.visible = false
	node.collision_layer = 0
	Sfx.play("pickup", 0.0, -4.0)


func _tick_spares(delta: float) -> void:
	for spare: Dictionary in spares:
		if spare["back"] <= 0.0:
			continue
		spare["back"] -= delta
		if spare["back"] <= 0.0:
			_move_spare(spare["node"])
			(spare["node"] as StaticBody3D).visible = true
			(spare["node"] as StaticBody3D).collision_layer = 2


## Jobs 2 to 6: the job's items, batteries and fixtures, placed as the ObjectiveSim decides.
func _start_job() -> void:
	sim.rng = rng
	sim.start(number)
	sim._wake([]) # The hunters are run here, in 3D.
	sim.cue.connect(say)
	sim.won.connect(_win)
	for id: String in sim.items:
		var info: Dictionary = sim.items[id]
		var at: Array = rooms[info["room"]]["data"]["items"][info["slot"]]
		var kind: String = info["kind"]
		var model: String = "fuse_" + info["key"] if kind == "fuse" else kind
		if kind == "toy": # Each lost toy is its own.
			model = "toy%d" % (int(id.trim_prefix("toy")) % 4)
		var node := _pickable(model, 0.34, 0.1)
		node.position = _point(at)
		node.rotation.y = rng.randf_range(-PI, PI)
		node.set_meta("item", id)
		rooms[info["room"]]["node"].add_child(node)
		items[id] = node
	_build_fixtures()


func _build_fixtures() -> void:
	var wanted := {2: ["chart", "board"], 3: ["chest"], 4: ["desk"], 5: ["desk"], 6: ["transmitter"]}
	for id: String in rooms:
		var fixtures: Dictionary = rooms[id]["data"].get("fixtures", {})
		for name: String in fixtures:
			if name not in wanted.get(number, []):
				continue
			var at: Array = fixtures[name] if name != "board" else fixtures[name][1]
			var size: Vector3 = {"chart": Vector3(0.5, 0.65, 0.08), "board": Vector3(0.8, 0.5, 0.2),
					"chest": Vector3(1.4, 0.9, 0.8), "desk": Vector3(3.3, 0.35, 0.95),
					"transmitter": Vector3(1.4, 1.8, 0.3)}[name]
			var body := StaticBody3D.new()
			body.collision_layer = 4
			body.collision_mask = 0
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = size
			shape.shape = box
			body.add_child(shape)
			body.position = _point(at)
			body.set_meta("fixture", name)
			rooms[id]["node"].add_child(body)
		if number == 6 and fixtures.has("lights"):
			_hum = AudioStreamPlayer3D.new()
			_hum.stream = load(Sfx.path("transmitter_loop"))
			_hum.bus = &"Mic"
			_hum.unit_size = 2.0
			_hum.volume_db = -6.0
			_hum.finished.connect(_hum.play)
			rooms[id]["node"].add_child(_hum)
			_hum.position = _point(fixtures["transmitter"])
			_hum.play()


## The transmitter's pilot lamps: it is still on, so they glow softly in every job and
## throw a little orange on the panel. In job 6 they go out one by one.
func _build_pilots() -> void:
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(1, 0.15, 0.05)
	glow.emission_enabled = true
	glow.emission = Color(1, 0.12, 0.03)
	glow.emission_energy_multiplier = 2.0
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(1, 0.25, 0.06, 0.3), Color(1, 0.12, 0.02, 0.0)])
	var disc := GradientTexture2D.new()
	disc.gradient = fade
	disc.fill = GradientTexture2D.FILL_RADIAL
	disc.fill_from = Vector2(0.5, 0.5)
	disc.fill_to = Vector2(0.5, 0.0)
	var halo := StandardMaterial3D.new()
	halo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	halo.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	halo.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	halo.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	halo.albedo_texture = disc
	for id: String in rooms:
		var lamps: Array = rooms[id]["data"].get("fixtures", {}).get("lights", [])
		for p: Array in lamps:
			var bulb := MeshInstance3D.new()
			var ball := SphereMesh.new()
			ball.radius = 0.022
			ball.height = 0.044
			ball.radial_segments = 12
			ball.rings = 6
			bulb.mesh = ball
			bulb.material_override = glow
			bulb.position = _point(p) + Vector3(0, 0, 0.01)
			var ring := MeshInstance3D.new()
			var quad := QuadMesh.new()
			quad.size = Vector2(0.13, 0.13)
			ring.mesh = quad
			ring.material_override = halo
			ring.position = Vector3(0, 0, 0.02)
			bulb.add_child(ring) # Goes out with its lamp.
			rooms[id]["node"].add_child(bulb)
			_pilots.append(bulb)
		for k in lamps.size() / 5:
			var spill := OmniLight3D.new()
			spill.light_color = Color(1, 0.3, 0.08)
			spill.light_energy = PILOT_SPILL
			spill.omni_range = 0.55
			spill.position = _point(lamps[k * 5 + 2]) + Vector3(0, 0, 0.12)
			rooms[id]["node"].add_child(spill)
			_pilot_lights.append(spill)


## The stage bedroom's nightlight, always lit: a warm globe and its glow on the table.
func _build_nightlight() -> void:
	for id: String in rooms:
		var fixtures: Dictionary = rooms[id]["data"].get("fixtures", {})
		if not fixtures.has("nightlight"):
			continue
		var glass := StandardMaterial3D.new()
		glass.albedo_color = Color(1, 0.6, 0.25)
		glass.emission_enabled = true
		glass.emission = Color(1, 0.5, 0.16)
		glass.emission_energy_multiplier = 1.3
		var globe := MeshInstance3D.new()
		var ball := SphereMesh.new()
		ball.radius = 0.07 # Just inside the baked glass's brass ribs.
		ball.height = 0.136
		ball.radial_segments = 20
		ball.rings = 10
		globe.mesh = ball
		globe.material_override = glass
		globe.position = _point(fixtures["nightlight"])
		rooms[id]["node"].add_child(globe)
		var light := OmniLight3D.new()
		light.light_color = Color(1, 0.55, 0.22)
		light.light_energy = 0.6
		light.omni_range = 1.5
		light.position = _point(fixtures["nightlight"]) + Vector3(0, 0.12, 0.12)
		rooms[id]["node"].add_child(light)


## Each rack gives only as much light as it has lamps still lit.
func _dim_spill() -> void:
	for k in _pilot_lights.size():
		var lit := _pilots.slice(k * 5, k * 5 + 5).filter(func(b: MeshInstance3D) -> bool: return b.visible).size()
		_pilot_lights[k].light_energy = PILOT_SPILL * lit / 5.0


## The costume forms: as many as each room's tag says, in its form spots. The spot
## left over is where the Understudy stands when it is in that room.
func _build_forms() -> void:
	for id: String in rooms:
		var spots: Array = rooms[id]["data"].get("forms", [])
		if spots.is_empty() or not ObjectiveData.FORMS.has(id):
			continue
		var order := range(spots.size())
		for i in range(order.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var keep: int = order[i]
			order[i] = order[j]
			order[j] = keep
		var count: int = ObjectiveData.FORMS[id]
		for k in count:
			var form := _model("form")
			form.position = _point(spots[order[k]])
			form.rotation.y = rng.randf_range(-0.5, 0.5)
			rooms[id]["node"].add_child(form)
		_form_spare[id] = _point(spots[order[count]])


## The job's note, in its own room, and the Staff Room's tools and vent.
func _build_memo() -> void:
	var found: Array = SaveData.load_all(save_path)["memos"]
	_build_staff(6 not in found)
	if not MEMO_ROOMS.has(number) or number in found:
		return
	memo_room = MEMO_ROOMS[number]
	if not rooms.has(memo_room) or not rooms[memo_room]["data"].has("memo"):
		memo_room = ""
		return
	if number == 5:
		_memo_node = _make_note(memo_room, SHELF_MEMO, true)
	else:
		_memo_node = _make_note(memo_room, rooms[memo_room]["data"]["memo"], false)


## A sheet of paper that can be read: on a wall facing the room, or lying flat.
func _make_note(id: String, at: Array, flat: bool) -> StaticBody3D:
	var note := StaticBody3D.new()
	note.collision_layer = 4
	note.collision_mask = 0
	var sheet := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.24, 0.32)
	sheet.mesh = quad
	var paper := StandardMaterial3D.new()
	paper.albedo_color = Color(0.62, 0.57, 0.44)
	sheet.material_override = paper
	note.add_child(sheet)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.3, 0.06, 0.38) if flat else Vector3(0.3, 0.38, 0.06)
	shape.shape = box
	note.add_child(shape)
	if flat:
		note.position = b2g(at[0], at[1], at[2] + 0.005)
		note.rotation = Vector3(-PI / 2.0, 0.0, 0.15)
	else:
		note.position = b2g(at[0], at[1] - 0.04, at[2]) # Just off the back wall, facing the room.
	note.set_meta("memo", true)
	rooms[id]["node"].add_child(note)
	return note


## The yellow sticky note on the booth's right-hand monitor: this job's brief, written to the guard.
func _build_after_note() -> void:
	var words: String = ObjectiveData.AFTER_NIGHT_NOTES.get(number, "")
	if words == "" or not rooms.has("B"):
		return
	var note := StaticBody3D.new()
	note.collision_layer = 4
	note.collision_mask = 0
	var sheet := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.17, 0.17)
	sheet.mesh = quad
	var yellow := StandardMaterial3D.new()
	yellow.albedo_color = Color(1.0, 0.9, 0.35)
	yellow.emission_enabled = true
	yellow.emission = Color(1.0, 0.9, 0.35)
	yellow.emission_energy_multiplier = 0.08
	sheet.material_override = yellow
	note.add_child(sheet)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.24, 0.24, 0.08)
	shape.shape = box
	note.add_child(shape)
	var at: Array = AFTER_NOTE_AT
	note.position = b2g(at[0], at[1], at[2])
	note.rotation = Vector3(0.0, 0.0, 0.08)
	note.set_meta("afternote", true)
	rooms["B"]["node"].add_child(note)


## The Staff Room: a crowbar on the bench, and a vent cover screwed over the last note.
func _build_staff(with_note: bool) -> void:
	if not rooms.has(STAFF) or not ResourceLoader.exists(DIR + "crowbar.glb"):
		return
	var fixtures: Dictionary = rooms[STAFF]["data"]["fixtures"]
	var node := _room_node(STAFF)
	var bar := StaticBody3D.new()
	bar.collision_layer = 4
	bar.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.16, 0.14, 0.8)
	shape.shape = box
	shape.position = Vector3(0, 0.05, 0)
	bar.add_child(shape)
	bar.add_child(_model("crowbar"))
	bar.position = b2g(fixtures["crowbar"][0], fixtures["crowbar"][1], fixtures["crowbar"][2])
	bar.set_meta("tool", "crowbar")
	node.add_child(bar)
	_crowbar_node = bar
	if with_note:
		_vent_note = _make_note(STAFF, rooms[STAFF]["data"]["memo"], false)
	var cover := StaticBody3D.new()
	cover.collision_layer = 4
	cover.collision_mask = 0
	var plate := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(0.8, 0.5, 0.08)
	plate.shape = slab
	cover.add_child(plate)
	cover.add_child(_model("vent_cover"))
	cover.position = b2g(fixtures["vent"][0], fixtures["vent"][1], fixtures["vent"][2])
	cover.set_meta("vent", true)
	node.add_child(cover)
	_vent_cover = cover


## The crowbar goes in the pocket.
func take_crowbar() -> void:
	if _crowbar_node == null:
		return
	has_crowbar = true
	_crowbar_node.collision_layer = 0
	Sfx.play("pickup", 0.0, -4.0)
	var gone := _crowbar_node
	_crowbar_node = null
	_to_hand(gone, Vector3(0, -0.3, -0.3), Vector3.ZERO, 0.2)
	get_tree().create_timer(0.3).timeout.connect(gone.queue_free)
	say("A crowbar.")


## The vent cover comes off its screws and clatters to the floor.
func pry_vent() -> void:
	if _vent_cover == null:
		return
	if not has_crowbar:
		say("Screwed on tight. You would need something to pry it with.")
		return
	var cover := _vent_cover
	_vent_cover = null
	cover.collision_layer = 0
	Sfx.play("fuse_bang", 0.0, -8.0)
	var floor_at := cover.position + Vector3(0, 0, 0)
	floor_at.y = 0.03
	floor_at += Vector3(0, 0, 0.55)
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(cover, "position", floor_at, 0.4)
	tween.tween_property(cover, "rotation", Vector3(-PI / 2.0, 0.0, 0.2), 0.4)
	say("The cover comes off.")


func read_vent_note() -> void:
	if _vent_note == null:
		return
	if not light_on:
		say("Too dark to read.")
		return
	var note := _vent_note
	_vent_note = null
	note.queue_free()
	_finish_memo(6)


## The note is read and kept; the fifth opens the staff door.
func _finish_memo(n: int) -> void:
	var was_open := staff_open()
	memo_text = ObjectiveData.MEMOS[n - 1]
	SaveData.add_memo(n, save_path)
	Sfx.play("paper")
	if not was_open and staff_open():
		for door: Dictionary in rooms["7A"]["doors"]:
			if door["to"] == STAFF:
				door["locked"] = false
				if door.has("slab") and is_instance_valid(door["slab"]):
					(door["slab"] as Node).queue_free()
		Sfx.play("door_open", 0.0, -6.0)
		_staff_unlocked = true


# --- Rooms and doors ----------------------------------------------------------

func _room_node(id: String) -> Node3D:
	return rooms[id]["node"]


func _show_room(id: String) -> void:
	if room_at(_body.global_position) != id:
		# Not standing there yet: in the middle of it, so the room follows where you are.
		var b: Array = rooms[id]["data"]["bounds"]
		var middle := b2g((b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0)
		var best := middle
		for spot: Vector3 in rooms[id]["spots"]:
			if _flat(spot - middle) < _flat(best - middle) or best == middle:
				best = spot
		_body.global_position = _room_node(id).global_position + best
	room = id
	sim.room = id
	for who: String in hunters:
		hunters[who]["here"] = 0.0
	_exposed = 0.0


## Every job begins in the Control Booth, in front of the desk.
func _start_in_booth() -> void:
	_show_room("B")
	_body.global_position = _room_node("B").global_position + b2g(0.0, 0.3)
	_body.rotation.y = 0.0
	_settle = SETTLE_SEC


## Walk in through a doorway: appear just inside it, facing into the room.
func _enter(id: String, door: Dictionary) -> void:
	_show_room(id)
	var node := _room_node(id)
	var at: Vector3 = door["at"] + door["normal"] * 1.05
	_body.global_position = node.global_position + at
	_body.velocity = Vector3.ZERO
	_body.rotation.y = atan2(-door["normal"].x, -door["normal"].z)
	_camera.rotation.x = 0.0
	_settle = SETTLE_SEC
	if sim.shutting_down and id != "G":
		_stop_shutdown()
	for who: String in awake:
		var h: Dictionary = hunters[who]
		if h["room"] == id and who == "barnaby" and _flat(_local_player() - h["at"]) < 3.5:
			# Never right on top of you as you come in.
			_place(who, id, _spot_far_from(rooms[id], at))


func _door_to(from: String, to: String) -> Dictionary:
	for door: Dictionary in rooms[from]["doors"]:
		if door["to"] == to:
			return door
	return {}


func _neighbours(id: String) -> Array:
	var out := []
	for door: Dictionary in rooms[id]["doors"]:
		if not door["locked"] and rooms.has(door["to"]) and door["to"] != STAFF and id != STAFF:
			out.append(door["to"])
	return out


## Where a hunter can go from a room: never into the booth.
func _ways(id: String) -> Array:
	return _neighbours(id).filter(func(to: String) -> bool: return to != "B")


## The doorway the player stands in, if any.
func door_here() -> Dictionary:
	var me := _local_player()
	for door: Dictionary in rooms[room]["doors"]:
		var off: Vector3 = me - door["at"]
		var side := Vector3(door["normal"].z, 0, -door["normal"].x)
		if off.dot(door["normal"]) < DOOR_DEPTH and absf(off.dot(side)) < DOOR_HALF:
			return door
	return {}


## Straight through a doorway into the next room, as if walked.
func go_through(door: Dictionary) -> void:
	if door.is_empty() or hiding:
		return
	if door["locked"]:
		_locked(door)
		return
	var from := room
	var node := _room_node(door["to"])
	var inside: Dictionary = _door_to(door["to"], from)
	_body.global_position = node.global_position + inside["at"] + inside["normal"] * 1.05
	_body.velocity = Vector3.ZERO
	_body.rotation.y = atan2(-inside["normal"].x, -inside["normal"].z)
	_show_room(door["to"])
	_crossed()


func _locked(door: Dictionary) -> void:
	if door["to"] == STAFF:
		say("Staff only. The door will not budge.")
		return
	say("Not until the job is done." if number == 1 and door["to"] in ["4B", "B", "3", "5", "7A", "1A"] else "Locked.")


## Into another room, on foot.
func _crossed() -> void:
	_settle = SETTLE_SEC
	if sim.shutting_down and room != "G":
		_stop_shutdown()


## Whenever the player walks from one room into the next.
func _track_room() -> void:
	var now := room_at(_body.global_position)
	if now != "" and now != room:
		_show_room(now)
		_crossed()


func _local_player() -> Vector3:
	return _body.global_position - _room_node(room).global_position


static func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


## The shortest way from one room towards another, keeping out of the booth.
func _step_toward(from: String, to: String) -> String:
	if from == to:
		return from
	var back := {to: to}
	var queue := [to]
	while not queue.is_empty():
		var at: String = queue.pop_front()
		for next: String in _neighbours(at):
			if not back.has(next) and next != "B":
				back[next] = at
				queue.append(next)
	return back.get(from, from)


## Another hunter standing in a room ("" if none). The Understudy is among the forms, and
## Pippin counting on the Playroom Set is not in anyone's way.
func _occupant(id: String, who: String) -> String:
	for other: String in awake:
		if other != who and other != "understudy" and hunters[other]["room"] == id \
				and hunters[other]["state"] != "count":
			return other
	return ""


## Somewhere far from the player that nobody else is in.
func _far_room() -> String:
	var choices := []
	for least: int in [3, 2, 1]:
		choices = room_list().filter(func(id: String) -> bool:
			return id != "B" and id != room and _occupant(id, "") == "" \
					and ObjectiveData.distance(id, "7A" if room == STAFF else room) >= least)
		if not choices.is_empty():
			break
	if choices.is_empty():
		return ""
	return choices[rng.randi_range(0, choices.size() - 1)]


# --- Hunters: where they are, and whether they are seen ----------------------

func _place(who: String, id: String, at: Vector3, facing := Vector3.ZERO) -> void:
	var h: Dictionary = hunters[who]
	h["room"] = id
	h["at"] = at
	h["reach"] = 0.0
	h["lit"] = 0.0
	h["here"] = 0.0
	h["dazzle"] = 0.0
	h["flinch"] = 0.0
	h["hold"] = rng.randf_range(RETREAT_MIN, RETREAT_MAX)
	if h.has("path"):
		h["path"] = PackedVector2Array()
		h["path_in"] = 0.0
		_end_throw()
	if h.has("step_at"):
		h["way"] = PackedVector2Array()
		h["way_in"] = 0.0
		h["to"] = ""
		h["go"] = 0.0
		h["run"] = 0.0
	var node: Node3D = h["node"]
	# Through a doorway you can see into the next room: nobody is ever seen to move.
	var seen_going: bool = _ai_moving and node.visible and in_view(who)
	(h["pivot"] as Node3D).rotation = Vector3.ZERO
	if id == "":
		node.visible = false
		if seen_going:
			_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
		return
	var choices: Array = POSES[who].filter(func(p: String) -> bool: return p != "count")
	_pose(who, choices[rng.randi_range(0, choices.size() - 1)], true)
	node.global_position = _room_node(id).global_position + at
	var look := facing if facing != Vector3.ZERO else (_local_player() if id == room else Vector3(0, 0, -3))
	var d := look - at
	# Sometimes they face somewhere they have no reason to.
	var turn := atan2(d.x, d.z) + (PI if rng.randf() < 0.15 and who != "understudy" else rng.randf_range(-0.3, 0.3))
	node.rotation.y = turn
	node.visible = true
	if seen_going or (_ai_moving and in_view(who)):
		_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))


## Sets the pose a hunter eases into. snap puts it there at once: only ever unseen.
func _pose(who: String, pose: String, snap := false) -> void:
	var h: Dictionary = hunters[who]
	h["pose"] = pose
	if not GESTURES.has(who):
		return
	var shape: Dictionary = GESTURES[who][pose]
	var goal: Dictionary = h["goal"]
	var wobble := 0.0 if pose == "count" else 0.12 # Never quite the same twice.
	for side: String in ["l", "r"]:
		goal[side] = shape.get(side, Vector3.ZERO) + Vector3(rng.randf_range(-wobble, wobble),
				rng.randf_range(-wobble, wobble) * 0.5, rng.randf_range(0.0, wobble))
	goal["head"] = shape.get("head", Vector3.ZERO)
	goal["lean"] = shape.get("lean", 0.0)
	h["gesture"] = rng.randf_range(GESTURE_MIN, GESTURE_MAX)
	if snap:
		h["now"] = goal.duplicate()
		h["look"] = Vector2.ZERO
		_animate(who, 0.0)


## Kept for the Pantry's own checks.
func _place_wallace(id: String, at: Vector3, facing := Vector3.ZERO) -> void:
	_place("wallace", id, at, facing)


func _chest(who := "wallace") -> Vector3:
	return (hunters[who]["node"] as Node3D).global_position + Vector3(0, CHEST[who], 0)


## Can the player's camera see this hunter at all, lit or not?
func in_view(who: String) -> bool:
	if hunters[who]["room"] == "" or not _camera.is_position_in_frustum(_chest(who)):
		return false
	return _clear_line(_camera.global_position, _chest(who))


## Is the flashlight on this hunter?
func is_lit(who: String) -> bool:
	if not light_on or _blink > 0.0 or not in_view(who):
		return false
	var to := _chest(who) - _camera.global_position
	var ahead := -_camera.global_transform.basis.z
	return to.length() < TORCH_RANGE and rad_to_deg(ahead.angle_to(to)) < TORCH_ANGLE * 0.9


func wallace_in_view() -> bool:
	return in_view("wallace")


func wallace_lit() -> bool:
	return is_lit("wallace")


func _clear_line(from: Vector3, to: Vector3) -> bool:
	var space := _world.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	query.exclude = [_body.get_rid()]
	return space.intersect_ray(query).is_empty()


## Would someone be seen standing at this spot of the player's room?
func _seen_at(at: Vector3) -> bool:
	var p := _room_node(room).global_position + at + Vector3(0, 1.3, 0)
	return _camera.is_position_in_frustum(p) and _clear_line(_camera.global_position, p)


func _spot_far_from(info: Dictionary, from: Vector3) -> Vector3:
	var best := Vector3.ZERO
	var far := -1.0
	for s: Vector3 in info["spots"]:
		var d := _flat(s - from) + rng.randf() * 0.5
		if d > far:
			far = d
			best = s
	return best


func _any_spot(id: String) -> Vector3:
	var spots: Array = rooms[id]["spots"]
	return spots[rng.randi_range(0, spots.size() - 1)] if not spots.is_empty() else Vector3.ZERO


## Where a hunter steps in: the doorway it came by if that is out of sight, else
## somewhere far off and unseen.
func _entry_spot(came := "") -> Vector3:
	var me := _local_player()
	var door := _door_to(room, came) if came != "" else {}
	if not door.is_empty():
		var inside: Vector3 = door["at"] + door["normal"] * 0.6
		if not _seen_at(inside) and _flat(inside - me) > 3.0:
			return inside
	var spot := _spot_far_from(rooms[room], me)
	var best := -1.0
	for s: Vector3 in rooms[room]["spots"]:
		var score := _flat(s - me) + (3.0 if not _seen_at(s) else 0.0)
		if _flat(s - me) > 3.0 and score > best:
			best = score
			spot = s
	return spot


## A spot about `by` metres nearer the player than `dist`, out of sight if there is one
## (right behind the player, with `behind_too`, when already close). INF if none.
func _nearer(me: Vector3, by: Vector2, behind_too: bool, dist: float) -> Vector3:
	var want := maxf(dist - rng.randf_range(by.x, by.y), 1.0)
	var choices: Array[Vector3] = []
	var unseen: Array[Vector3] = []
	for s: Vector3 in rooms[room]["spots"]:
		var d := _flat(s - me)
		if d >= want - 0.6 and d <= want + 0.6:
			choices.append(s)
			if not _seen_at(s):
				unseen.append(s)
	if behind_too and dist < 3.0:
		# Right behind you, if there is floor there.
		var behind := me + _body.global_transform.basis.z * 1.1
		var origin := _room_node(room).global_position + Vector3(0, 1.3, 0)
		if _clear_line(origin + me, origin + behind):
			unseen.clear()
			unseen.append(behind)
	var pool := unseen if not unseen.is_empty() else choices
	return pool[rng.randi_range(0, pool.size() - 1)] if not pool.is_empty() else Vector3.INF


## Put a hunter in another room, nowhere near the player.
func _leave(who: String) -> void:
	var h: Dictionary = hunters[who]
	if h["room"] == room:
		_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	var to := _far_room()
	_place(who, to, _any_spot(to) if to != "" else Vector3.ZERO)
	h["next"] = rng.randf_range(6.0, 9.0)
	h["state"] = ""
	_exposed = 0.0


## Move a hunter into a room that is not the player's.
func _move_to(who: String, id: String) -> void:
	_place(who, id, _any_spot(id))
	if id in _neighbours(room):
		_lights_out(OUT_FAR)


## Come into the player's room, out of sight.
func _come_in(who := "wallace") -> void:
	var came: String = hunters[who]["room"]
	_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	_place(who, room, _entry_spot(came))
	hunters[who]["next"] = rng.randf_range(2.5, 4.0)
	match who:
		"wallace": say("[heavy breathing, close by]")
		"odette": say("[pages rustle, close]")
		"barnaby": _ring()


## The flashlight dies for a moment whenever a hunter moves, then comes back by itself.
func _lights_out(seconds: float) -> void:
	if not light_on:
		return
	if _blink <= 0.0:
		Sfx.play("flicker", 0.0, -6.0)
	_blink = maxf(_blink, seconds)
	_torch.visible = false
	_spill.visible = false


## A warning from the next room: its sound from the doorway between.
func _warn(who: String) -> void:
	var h: Dictionary = hunters[who]
	var door := _door_to(room, h["room"])
	if door.is_empty():
		return
	var sound: String = {"wallace": "pans", "odette": "talons", "barnaby": "bell"}.get(who, "")
	if sound != "":
		_sound_at(sound, door["at"] + Vector3(0, 1.2, 0), -5.0)


# --- Hunters: what each does ---------------------------------------------------

func _wake(list: Array) -> void:
	for who: String in hunters:
		if who not in list:
			_place(who, "", Vector3.ZERO)
			hunters[who]["state"] = ""
	if "pippin" not in list:
		pippin_count = -1.0
	awake = list.filter(func(who: String) -> bool: return hunters.has(who))
	for who: String in awake:
		var h: Dictionary = hunters[who]
		h["state"] = ""
		match who:
			"pippin":
				_place(who, "", Vector3.ZERO)
				h["next"] = PIPPIN_EVERY_SEC
			"understudy":
				_place(who, "", Vector3.ZERO)
				h["next"] = UNDERSTUDY_MOVE_SEC
			"odette":
				_odette_rest("rest")
			_:
				var to := _far_room()
				_place(who, to, _any_spot(to) if to != "" else Vector3.ZERO)
				h["next"] = rng.randf_range(3.0, 6.0)


func _tick_hunters(delta: float) -> void:
	_settle = maxf(_settle - delta, 0.0)
	_tick_spares(delta)
	flash_wait = maxf(flash_wait - delta, 0.0)
	_fade_flash()
	for who: String in awake.duplicate():
		if over:
			return
		var h: Dictionary = hunters[who]
		h["since"] += delta
		match who:
			"wallace": _tick_wallace(delta)
			"odette": _tick_odette(delta)
			"pippin": _tick_pippin(delta)
			"barnaby": _tick_barnaby(delta)
			"understudy": _tick_understudy(delta)
		_animate(who, delta)
	_place_loops()


## Hunters are never still: they breathe and sway, ease from one pose to the next, and
## turn their heads to follow you. Odette flinches when dazzled.
func _animate(who: String, delta: float) -> void:
	if who == "odette":
		_animate_odette(delta)
		return
	var h: Dictionary = hunters[who]
	var pivot: Node3D = h["pivot"]
	if h["flinch"] > 0.0:
		h["flinch"] = maxf(h["flinch"] - delta, 0.0)
		pivot.rotation = Vector3(-0.22 * sin(PI * (1.0 - h["flinch"] / FLINCH_SEC)), 0, 0)
	else:
		pivot.rotation = Vector3.ZERO
	var joints: Dictionary = h["joints"]
	if joints.is_empty():
		return
	h["clock"] += delta
	h["gesture"] -= delta
	if h["gesture"] <= 0.0 and h["state"] not in ["count", "rush"]:
		var choices: Array = POSES[who].filter(func(p: String) -> bool: return p != "count" and p != h["pose"])
		_pose(who, choices[rng.randi_range(0, choices.size() - 1)])
	var step := 1.0 - exp(-GESTURE_RATE * delta)
	var now: Dictionary = h["now"]
	var goal: Dictionary = h["goal"]
	for key: String in ["l", "r", "head"]:
		now[key] = (now[key] as Vector3).lerp(goal[key], step)
	now["lean"] = lerpf(now["lean"], goal["lean"], step)
	# The head follows you, slowly, as far as a neck turns.
	var want := Vector2.ZERO
	var node: Node3D = h["node"]
	if h["room"] == room and room != "" and h["state"] != "count" and joints.has("head"):
		var neck: Vector3 = (joints["head"] as Node3D).global_position
		var eye: Vector3 = node.global_transform.affine_inverse() * _camera.global_position
		var local: Vector3 = node.global_transform.affine_inverse() * neck
		var to := eye - local
		var turn := atan2(to.x, to.z)
		if absf(turn) < 2.2: # Not when you are behind it.
			want = Vector2(clampf(atan2(-to.y, Vector2(to.x, to.z).length()), -0.35, 0.3),
					clampf(turn, -LOOK_TURN, LOOK_TURN))
	h["look"] = (h["look"] as Vector2).lerp(want, 1.0 - exp(-LOOK_RATE * delta))
	_set_joints(h)


func _set_joints(h: Dictionary) -> void:
	var joints: Dictionary = h["joints"]
	var now: Dictionary = h["now"]
	var t: float = h["clock"]
	var counting: bool = h["state"] == "count"
	# Breathing and a slow sway; while counting, the head bobs with each number.
	var body: Node3D = joints["body"]
	body.rotation = Vector3(now["lean"] + 0.012 * sin(t * 1.4), 0, 0.025 * sin(t * 0.55))
	# Wallace's shamble (none for the others): g runs through his steps, m is how much he walks.
	var g: float = h.get("gait", 0.0)
	var m: float = h.get("moving", 0.0)
	var sq: float = h.get("squeeze", 0.0)
	var hitch := g + 0.4 * sin(g) # Uneven: the right leg drags behind the left.
	if h.has("gait"):
		# Hunched, lurching into each step, his weight rolling from foot to foot; stooped
		# and squashed narrower to get through a doorway.
		# Hurrying after you, slowed, he waddles: his weight rolls much further side to side.
		var waddle: float = 1.0 + 1.3 * h.get("haste", 0.0)
		body.rotation += Vector3(m * (0.14 + 0.06 * maxf(sin(2.0 * g), 0.0)) + sq * 0.38,
				m * 0.07 * sin(hitch) * waddle, m * 0.12 * sin(hitch) * waddle)
		body.position.y = -m * 0.03 * absf(cos(hitch))
		(h["pivot"] as Node3D).scale = Vector3(1.0 - 0.2 * sq, 1.0 - 0.14 * sq, 1.0 + 0.06 * sq)
		if joints.has("leg_l"):
			(joints["leg_l"] as Node3D).basis = Basis(Vector3.RIGHT, -m * 0.34 * sin(g))
			(joints["leg_r"] as Node3D).basis = Basis(Vector3.UP, m * 0.22) * Basis(Vector3.RIGHT, m * 0.16 * sin(g))
	for side: String in ["l", "r"]:
		if not joints.has("arm_" + side):
			continue
		var s := -1.0 if side == "l" else 1.0
		var arm: Vector3 = now[side] + Vector3(0.05 * sin(t * 0.8 + s), 0, 0.06 * sin(t * 1.1 + 2.0 * s))
		# Walking, his arms swing loose and late, the forearms dangling; tucked in at a doorway.
		arm += Vector3(m * 0.22 * sin(g + (0.8 if side == "l" else 0.8 + PI)), -sq * 0.3,
				m * 0.2 * maxf(sin(g + 1.6), 0.0))
		(joints["arm_" + side] as Node3D).basis = Basis(Vector3.BACK, s * arm.y) * Basis(Vector3.RIGHT, -arm.x)
		(joints["fore_" + side] as Node3D).basis = Basis(Vector3.RIGHT, -maxf(arm.z, 0.0))
	if joints.has("head"):
		var head: Vector3 = now["head"] + Vector3(h["look"].x + (0.08 * maxf(sin(t * 6.0), 0.0) if counting else 0.0),
				h["look"].y, 0.03 * sin(t * 0.7))
		# Wallace's head lolls as he walks, bows under a doorway, and twitches.
		head += Vector3(sq * 0.45, 0, m * 0.16 * sin(hitch * 0.5))
		head += (h.get("jerk", Vector3.ZERO) as Vector3) * pow(h.get("jerk_t", 0.0), 2.0)
		(joints["head"] as Node3D).basis = Basis(Vector3.UP, head.y) * Basis(Vector3.BACK, -head.z) * Basis(Vector3.RIGHT, head.x)
	if h.has("step_at"):
		_set_legs(h)


## Barnaby's walk, and his run: legs striding, arms swinging against them, leaning into it.
func _set_legs(h: Dictionary) -> void:
	var joints: Dictionary = h["joints"]
	var g: float = h["step_at"]
	var m: float = h["go"]
	var r: float = h["run"]
	var body: Node3D = joints["body"]
	var lean: float = m * (0.05 + 0.23 * r)
	body.rotation += Vector3(lean, 0.04 * m * sin(g), 0.05 * m * sin(g))
	body.position.y = m * lerpf(0.025, 0.09, r) * absf(sin(g))
	for side: String in ["l", "r"]:
		var phase := g + (0.0 if side == "l" else PI)
		var thigh := -m * lerpf(0.55, 0.8, r) * sin(phase)
		var knee := m * lerpf(0.75, 1.4, r) * maxf(cos(phase), 0.0)
		(joints["leg_" + side] as Node3D).basis = Basis(Vector3.RIGHT, thigh - lean)
		(joints["shin_" + side] as Node3D).basis = Basis(Vector3.RIGHT, knee)
		var arm: Node3D = joints["arm_" + side]
		arm.basis = Basis(Vector3.RIGHT, m * 0.3 * sin(phase)) * arm.basis
		# Running, they pump: elbows bent, each swinging against its leg.
		var pump := Basis(Vector3.RIGHT, -(0.05 - 0.55 * sin(phase)))
		arm.basis = arm.basis.slerp(pump, r)
		var fore: Node3D = joints["fore_" + side]
		fore.basis = fore.basis.slerp(Basis(Vector3.RIGHT, -0.85), r)


## The shared hide-and-hold-your-breath rule. True once the searcher gives up.
func _search(who: String, delta: float, seconds: float, repeats: int, lethal := true) -> bool:
	var h: Dictionary = hunters[who]
	h["here"] += delta
	if not lethal: # Barnaby only looks about; hiding from him is safe.
		return h["here"] >= seconds
	if not holding:
		_exposed += delta
		if _exposed > EXPOSED_SEC:
			_die(who)
			return false
	if _hide_repeats >= repeats and h["here"] > seconds * 0.6:
		_die(who)
		return false
	return h["here"] >= seconds


func _tick_wallace(delta: float) -> void:
	var h := wallace
	h["gesture"] = INF # His arms go with the chase, not with idle gestures.
	h["jerk_in"] -= delta
	if h["jerk_in"] <= 0.0:
		# Now and then his head snaps aside, and slowly comes back.
		h["jerk_in"] = rng.randf_range(2.5, 6.0)
		h["jerk"] = Vector3(rng.randf_range(-0.2, 0.3), rng.randf_range(-0.5, 0.5), rng.randf_range(-0.45, 0.45))
		h["jerk_t"] = 1.0
	h["jerk_t"] = maxf(h["jerk_t"] - delta * 2.5, 0.0)
	if h["room"] == "":
		return
	var node: Node3D = h["node"]
	var me := Vector2(_body.global_position.x, _body.global_position.z)
	var at := Vector2(node.global_position.x, node.global_position.z)
	var dist := at.distance_to(me)
	h["haste"] = move_toward(h["haste"], 1.0 if slowed > 0.0 else 0.0, delta * 2.0)
	if hiding:
		_end_throw() # He cannot see you any more.
	var pose := "reach" if dist < 4.0 and not hiding else "rest"
	if h["pose"] != pose and h["throw"] < 0.0:
		_pose("wallace", pose)
	if h["room"] == room and hiding:
		_shuffle(delta, at, me)
		if _search("wallace", delta, SEARCH_SEC, SEARCH_REPEATS):
			_leave("wallace")
		return
	if dist < KILL_RANGE and room != "B":
		h["reach"] += delta
		_shuffle(delta, at, me)
		if h["reach"] >= GRACE_SEC:
			_die("wallace")
		return
	h["reach"] = maxf(h["reach"] - delta, 0.0)
	if h["still"]:
		_shuffle(delta, at, at)
		return
	if h["throw"] >= 0.0:
		_tick_throw(delta, at, me)
		return
	if h["throws"] and slowed <= 0.0 and _chunk == null and wallace_sees_you():
		h["sight"] += delta
		if h["sight"] >= SIGHT_SEC:
			h["sight"] = 0.0
			h["throw"] = 0.0
			_shuffle(delta, at, me)
			return
	else:
		h["sight"] = 0.0 if slowed > 0.0 else maxf(h["sight"] - delta * 2.0, 0.0)
	h["path_in"] -= delta
	if h["path_in"] <= 0.0 or (h["path"] as PackedVector2Array).is_empty():
		h["path"] = _floor.path(at, _wallace_goal(me))
		h["path_in"] = REPATH_SEC
	var way: PackedVector2Array = h["path"]
	while not way.is_empty() and at.distance_to(way[0]) < 0.15:
		way.remove_at(0)
	h["path"] = way
	if way.is_empty():
		_shuffle(delta, at, me)
	else:
		_shuffle(delta, at, way[0], true)


## Can Wallace see you: in front of him, near enough, nothing in between, and you not
## hiding or in the booth? He needs no light to see by.
func wallace_sees_you() -> bool:
	if hiding or room == "B" or wallace["room"] == "":
		return false
	var eye := _chest() + Vector3(0, 0.45, 0)
	var me := _camera.global_position
	if eye.distance_to(me) > SIGHT_RANGE:
		return false
	var node: Node3D = wallace["node"]
	var to := me - eye
	to.y = 0.0
	var ahead := Vector3(sin(node.rotation.y), 0, cos(node.rotation.y))
	if to.length() > 0.01 and rad_to_deg(ahead.angle_to(to)) > SIGHT_ANGLE:
		return false
	return _clear_line(eye, me)


## A moment of the throw. He stands, turning to keep you in front of him.
func _tick_throw(delta: float, at: Vector2, me: Vector2) -> void:
	var h := wallace
	var was: float = h["throw"]
	var t: float = was + delta
	h["throw"] = t
	_shuffle(delta, at, me)
	var arm := _throw_arm(t)
	if t > 0.55 and t < 1.25: # Digging about inside.
		arm += Vector3(0.06 * sin(t * 31.0), 0.04 * sin(t * 23.0), 0.15 * sin(t * 17.0))
	var bow := smoothstep(0.15, 0.6, t) * (1.0 - smoothstep(1.3, 1.65, t))
	var wind := smoothstep(1.5, 1.95, t) * (1.0 - smoothstep(2.05, 2.3, t))
	var now: Dictionary = h["now"]
	var goal: Dictionary = h["goal"]
	for d: Dictionary in [now, goal]:
		d["r"] = arm
		d["lean"] = 0.16 * bow - 0.08 * wind + 0.1 * smoothstep(2.0, 2.2, t) * (1.0 - smoothstep(2.3, THROW_SEC, t))
		d["head"] = Vector3(0.5 * bow - 0.1 * wind, 0, 0)
	var local: Vector3 = (h["node"] as Node3D).global_position - _room_node(room).global_position + Vector3(0, 0.9, 0)
	for cue: Array in [[0.55, "squelch", -4.0], [1.25, "rip", -2.0], [2.0, "throw", -6.0]]:
		if was < cue[0] and t >= cue[0]:
			_sound_at(cue[1], local, cue[2], rng.randf_range(0.9, 1.05))
	if was < 1.3 and t >= 1.3:
		h["held"] = _make_chunk()
		(h["joints"]["fore_r"] as Node3D).add_child(h["held"])
		(h["held"] as Node3D).position = CHUNK_HAND
	if was < THROW_AT and t >= THROW_AT:
		_let_fly()
	if t >= THROW_SEC:
		_end_throw()


## Where his right arm is at a moment of the throw, eased between THROW_ARM's keys.
func _throw_arm(t: float) -> Vector3:
	for i in range(1, THROW_ARM.size()):
		if t <= THROW_ARM[i][0]:
			var a: Array = THROW_ARM[i - 1]
			var b: Array = THROW_ARM[i]
			return (a[1] as Vector3).lerp(b[1], smoothstep(a[0], b[0], t))
	return THROW_ARM[-1][1]


## The throw stops: done, or cut short. Whatever is still in his hand goes.
func _end_throw() -> void:
	var h := wallace
	if h.is_empty() or not h.has("throw"):
		return
	if h["held"] != null:
		(h["held"] as Node3D).queue_free()
		h["held"] = null
	if h["throw"] >= 0.0:
		h["throw"] = -1.0
		_pose("wallace", "rest")


## A rotten chunk of him: dark, wet lumps with mouldy patches and strands of old stuffing.
func _make_chunk() -> Node3D:
	var chunk := Node3D.new()
	var rot := StandardMaterial3D.new()
	rot.albedo_color = Color(0.24, 0.16, 0.08)
	rot.roughness = 0.3 # Wet.
	var mould := StandardMaterial3D.new()
	mould.albedo_color = Color(0.3, 0.33, 0.15)
	mould.roughness = 0.85
	var stuffing := StandardMaterial3D.new()
	stuffing.albedo_color = Color(0.34, 0.29, 0.18)
	stuffing.roughness = 0.9
	for k in 6:
		var lump := MeshInstance3D.new()
		var ball := SphereMesh.new()
		ball.radius = rng.randf_range(0.055, 0.09)
		ball.height = ball.radius * 2.0 * rng.randf_range(0.65, 1.0)
		ball.radial_segments = 10
		ball.rings = 6
		lump.mesh = ball
		lump.material_override = mould if k % 3 == 2 else rot
		lump.position = Vector3(rng.randf_range(-0.05, 0.05), rng.randf_range(-0.04, 0.04), rng.randf_range(-0.05, 0.05))
		lump.rotation = Vector3(rng.randf_range(-PI, PI), rng.randf_range(-PI, PI), 0)
		chunk.add_child(lump)
	for k in 3:
		var strand := MeshInstance3D.new()
		var thread := CylinderMesh.new()
		thread.top_radius = 0.007
		thread.bottom_radius = 0.003
		thread.height = rng.randf_range(0.08, 0.16)
		thread.radial_segments = 5
		strand.mesh = thread
		strand.material_override = stuffing
		strand.position = Vector3(rng.randf_range(-0.04, 0.04), -0.07, rng.randf_range(-0.04, 0.04))
		strand.rotation = Vector3(rng.randf_range(-0.5, 0.5), 0, rng.randf_range(-0.5, 0.5))
		chunk.add_child(strand)
	return chunk


## Out of his hand and at you.
func _let_fly() -> void:
	var h := wallace
	if h["held"] == null:
		return
	_chunk = h["held"]
	h["held"] = null
	_chunk.reparent(_world, true)
	var to := _camera.global_position + Vector3(0, -0.15, 0) - _chunk.global_position
	_chunk_velocity = to.normalized() * CHUNK_SPEED + Vector3(0, 0.8, 0)
	_chunk_time = 0.0


## The chunk in flight: it curves after you, and splats on you or on whatever is in the way.
func _tick_chunk(delta: float) -> void:
	if _chunk == null:
		return
	_chunk_time += delta
	var at := _chunk.global_position
	var head := _camera.global_position + Vector3(0, -0.15, 0)
	if not hiding:
		_chunk_velocity = _chunk_velocity.move_toward((head - at).normalized() * CHUNK_SPEED, CHUNK_STEER * delta)
	else:
		_chunk_velocity.y -= 9.8 * delta
	var next := at + _chunk_velocity * delta
	_chunk.rotation += Vector3(7.0, 5.0, 3.0) * delta
	if not hiding and Geometry3D.get_closest_point_to_segment(head, at, next).distance_to(head) < CHUNK_HIT:
		_chunk.queue_free()
		_chunk = null
		_hit_by_chunk()
		return
	var query := PhysicsRayQueryParameters3D.create(at, next, 1)
	query.exclude = [_body.get_rid()]
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty() or _chunk_time > 3.0:
		_sound_at("splat", (hit.get("position", at) as Vector3) - _room_node(room).global_position, -6.0, 1.2)
		_chunk.queue_free()
		_chunk = null
		return
	_chunk.global_position = next


## Hit: rot over your eyes, and for SLOW_SEC you can hardly move, cannot run and cannot hide.
func _hit_by_chunk() -> void:
	slowed = SLOW_SEC
	Sfx.play("splat", 0.0, 0.0)
	_blots = []
	for k in 9:
		var side := -1.0 if k % 2 == 0 else 1.0
		var drops := []
		for d in 4: # Flecks thrown out round each blot.
			drops.append([Vector2.from_angle(rng.randf_range(0, TAU)) * rng.randf_range(1.1, 1.7), rng.randf_range(0.1, 0.22)])
		_blots.append([Vector2(640 + side * rng.randf_range(260, 640), rng.randf_range(40, 680)), rng.randf_range(50, 130), drops])
	say("It hits you. You can hardly move.")


## Where Wallace heads: for the player, or, while the player is in the booth he never
## goes into, just outside the booth doorway nearest him.
func _wallace_goal(me: Vector2) -> Vector2:
	if room != "B" and room_at(_body.global_position) != "B":
		return me
	var node: Node3D = wallace["node"]
	var best := me
	var far := INF
	for door: Dictionary in rooms["B"]["doors"]:
		if door["locked"]:
			continue
		var out: Vector3 = _room_node("B").position + door["at"] - door["normal"] * 0.9
		var d := _flat(out - node.global_position)
		if d < far:
			far = d
			best = Vector2(out.x, out.z)
	return best


## A moment of Wallace's shamble: he turns toward target and, walking, lurches on toward
## it, fastest as his weight tips forward, nearly still as each foot comes down.
func _shuffle(delta: float, at: Vector2, target: Vector2, walking := false) -> void:
	var h := wallace
	var node: Node3D = h["node"]
	var to := target - at
	var moved := 0.0
	var turned := 0.0
	if to.length() > 0.05:
		var turn := wrapf(atan2(to.x, to.y) - node.rotation.y, -PI, PI)
		turned = clampf(turn, -WALLACE_TURN * delta, WALLACE_TURN * delta)
		node.rotation.y += turned
		if walking:
			var lurch := 0.4 + 1.2 * pow(sin(h["gait"]), 2.0)
			var facing := 1.0 if absf(turn) < 0.6 else 0.3 # Mostly turning on the spot first.
			var speed := WALLACE_SPEED * lerpf(1.0, WALLACE_HASTE, h["haste"])
			moved = minf(speed * lurch * facing * delta, to.length())
			var next := at + to.normalized() * moved
			node.global_position = Vector3(next.x, _floor_height(next, node.global_position.y, delta), next.y)
	# Turning on the spot, his feet still shuffle.
	h["gait"] += (moved + absf(turned) * 0.25) / STRIDE * PI
	h["moving"] = move_toward(h["moving"], 1.0 if walking else 0.0, delta * 1.5)
	var step := floori(h["gait"] / PI)
	if step != h["steps"]:
		h["steps"] = step
		_wallace_step(step % 2 == 0)
	var now := room_at(node.global_position)
	if now != "":
		h["room"] = now
	h["at"] = node.global_position - _room_node(h["room"]).global_position
	# Squeezing through a doorway: he is wider and taller than any of them.
	var near := INF
	for door: Dictionary in rooms[h["room"]]["doors"]:
		if not door["locked"]:
			near = minf(near, _flat(h["at"] - door["at"]))
	h["squeeze"] = move_toward(h["squeeze"], smoothstep(DOOR_SQUEEZE, 0.5, near), delta * 2.0)


## The floor under a point: he steps up onto anything low, such as the Bedroom Stage.
func _floor_height(p: Vector2, y: float, delta: float) -> float:
	var space := _world.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 0.9, p.y), Vector3(p.x, y - 1.0, p.y), 1)
	query.exclude = [_body.get_rid()]
	var hit := space.intersect_ray(query)
	return y if hit.is_empty() else move_toward(y, hit["position"].y, delta * 0.9)


## One of his steps, heard: the left foot thumps down, the right drags after it.
func _wallace_step(thump: bool) -> void:
	var node: Node3D = wallace["node"]
	if _flat(node.global_position - _body.global_position) > 14.0:
		return
	var local := node.global_position - _room_node(room).global_position
	if thump:
		_sound_at("footstep", local, -2.0, rng.randf_range(0.5, 0.6))
	else:
		_sound_at("drag", local, -13.0, rng.randf_range(1.05, 1.25))


## Odette rests on the stage; then she is gone, and comes running. Flash her and she
## runs all the way back. Unlike the others (but Wallace) she is seen moving.
func _tick_odette(delta: float) -> void:
	var h: Dictionary = hunters["odette"]
	h["t"] = h.get("t", 0.0) + delta
	var state: String = h["state"]
	var node: Node3D = h["node"]
	# Her clock runs whatever she is doing and wherever you are.
	h["next"] -= delta
	match state:
		"rest":
			if h["next"] <= 0.0:
				h["next"] = rng.randf_range(ODETTE_REST_MIN, ODETTE_REST_MAX)
				_odette_state("wake")
				_odette_sound("talons", node.global_position, 0.0)
		"wake":
			if h["t"] >= ODETTE_WAKE_SEC:
				if in_view("odette"):
					_lights_out(OUT_FAR)
				h["spawn"] = _odette_start()
				node.visible = false
				h["room"] = ""
				_odette_state("gone")
		"gone":
			if h["t"] >= ODETTE_GONE_SEC:
				node.global_position = h["spawn"]
				node.rotation.y = atan2(_body.global_position.x - node.global_position.x,
						_body.global_position.z - node.global_position.z)
				node.visible = true
				h["room"] = room_at(node.global_position) if room_at(node.global_position) != "" else room
				h["path_in"] = 0.0
				h["stuck"] = 0.0
				_odette_state("run")
				_odette_sound("wings", node.global_position, 4.0)
		"run":
			var me := _body.global_position
			var near := Vector2(me.x - node.global_position.x, me.z - node.global_position.z).length()
			if near < ODETTE_REACH and h["room"] == room:
				if hiding:
					_odette_state("search")
				else:
					_die("odette")
				return
			if _odette_move(Vector2(me.x, me.z), ODETTE_SPEED, delta) and near >= ODETTE_REACH:
				# No way to you just now: she waits for one before giving up.
				h["stuck"] = h.get("stuck", 0.0) + delta
				if h["stuck"] >= ODETTE_STUCK_SEC:
					_odette_flee()
			else:
				h["stuck"] = 0.0
		"search":
			if not hiding:
				_die("odette")
			elif h["t"] >= ODETTE_HIDDEN_SEC:
				_odette_flee()
		"reel":
			if h["t"] >= ODETTE_REEL_SEC:
				_odette_flee()
		"flee":
			var home := _odette_home()
			if _odette_move(Vector2(home.x, home.z), ODETTE_SPEED * 1.15, delta) or h["t"] > 12.0:
				_odette_rest("settle")
		"settle":
			if h["t"] >= ODETTE_SETTLE_SEC:
				_odette_state("rest")


func _odette_state(state: String) -> void:
	hunters["odette"]["state"] = state
	hunters["odette"]["t"] = 0.0


func _odette_home() -> Vector3:
	return _room_node("1A").global_position + b2g(ODETTE_STAGE.x, ODETTE_STAGE.y, 0.32)


## Put her on the stage, facing out over it.
func _odette_rest(state: String) -> void:
	_place("odette", "1A", _odette_home() - _room_node("1A").global_position)
	var h: Dictionary = hunters["odette"]
	(h["node"] as Node3D).rotation.y = 0.0
	if state == "rest": # A fresh start; coming back from a rush, the clock runs on.
		h["next"] = rng.randf_range(ODETTE_REST_MIN, ODETTE_REST_MAX)
	h["stride"] = 0.0
	_odette_state(state)


func _odette_flee() -> void:
	hunters["odette"]["path_in"] = 0.0
	_odette_state("flee")


## Where her run begins: on her way from the stage to you, no further off than ODETTE_RUN_FROM.
func _odette_start() -> Vector3:
	var home := _odette_home()
	var me := _body.global_position
	var way: PackedVector2Array = _slim.path(Vector2(home.x, home.z), Vector2(me.x, me.z))
	if way.size() < 2:
		return home
	var left := ODETTE_RUN_FROM
	for i in range(way.size() - 1, 0, -1):
		var step := way[i].distance_to(way[i - 1])
		if step >= left:
			var at := way[i].move_toward(way[i - 1], left)
			return Vector3(at.x, 0.0, at.y)
		left -= step
	return home


## Run towards a point round the furniture. True once there (or there is no way).
func _odette_move(target: Vector2, speed: float, delta: float) -> bool:
	var h: Dictionary = hunters["odette"]
	var node: Node3D = h["node"]
	var at := Vector2(node.global_position.x, node.global_position.z)
	if at.distance_to(target) < 0.25:
		return true
	h["path_in"] = h.get("path_in", 0.0) - delta
	if h["path_in"] <= 0.0:
		h["way"] = _slim.path(at, target)
		h["path_in"] = 0.25
	var way: PackedVector2Array = h.get("way", PackedVector2Array())
	while not way.is_empty() and at.distance_to(way[0]) < 0.2:
		way.remove_at(0)
	h["way"] = way
	if way.is_empty():
		# The last stretch: straight there if it is close.
		if at.distance_to(target) > 1.6:
			return true
		way = PackedVector2Array([target])
	var left := speed * delta
	var next := at
	for point: Vector2 in way:
		var step := next.distance_to(point)
		next = next.move_toward(point, left)
		left -= step
		if left <= 0.0:
			break
	var moved := next - at
	if moved.length() > 0.001:
		node.rotation.y = lerp_angle(node.rotation.y, atan2(moved.x, moved.y), 1.0 - exp(-14.0 * delta))
	node.global_position = Vector3(next.x, _floor_height(next, node.global_position.y, delta * 5.0), next.y)
	var before: float = h.get("stride", 0.0)
	h["stride"] = before + moved.length() / 0.75 * PI
	if floori(before / PI) != floori(h["stride"] / PI) and _flat(node.global_position - _body.global_position) < 14.0:
		_odette_sound("talon", node.global_position, 0.0, rng.randf_range(0.92, 1.08))
	var now := room_at(node.global_position)
	if now != "":
		h["room"] = now
	h["at"] = node.global_position - _room_node(h["room"]).global_position
	return false


func _odette_sound(sound: String, at: Vector3, db: float, pitch := 1.0) -> void:
	_sound_at(sound, at + Vector3(0, 1.2, 0) - _room_node(room).global_position, db, pitch)


## Her whole body for what she is doing: asleep, waking, running with wings swept back
## and beating, reeling from the flash, fleeing, folding herself back to rest.
func _animate_odette(delta: float) -> void:
	var h: Dictionary = hunters["odette"]
	var joints: Dictionary = h["joints"]
	var state: String = h["state"]
	var t: float = h.get("t", 0.0)
	h["clock"] += delta
	var c: float = h["clock"]
	var g: float = h.get("stride", 0.0)
	var l := Vector3(0.15, 0.02, 0)
	var r := l
	var head := Vector3(0.5, 0.0, 0.22) # Asleep: head bowed, wings folded.
	var lean := 0.08
	var rate := 6.0
	match state:
		"wake": # Coiled to spring: crouched, wings drawn back, head up and cocked.
			l = Vector3(-0.75, 0.3, 0.3)
			r = l
			head = Vector3(-0.35, 0, -0.35)
			lean = 0.38
		"gone", "run":
			l = Vector3(-0.9, 0.8 + 0.5 * sin(c * 17.0), 0.2)
			r = l
			head = Vector3(-0.4, 0, 0.15)
			lean = 0.5
			rate = 18.0
		"search":
			l = Vector3(0.3, 0.45, 0.2)
			r = l
			head = Vector3(0.2, 0.7 * sin(c * 2.2), 0.3)
			lean = 0.25
		"reel": # Wings thrown up over her face, recoiling.
			l = Vector3(2.2, 0.35, 1.5)
			r = Vector3(2.0, 0.45, 1.65)
			head = Vector3(0.35, 0.6 + 0.1 * sin(c * 30.0), 0.2)
			lean = -0.35
			rate = 16.0
		"flee":
			l = Vector3(-0.35, 0.45 + 0.3 * sin(c * 14.0), 0.35)
			r = l
			head = Vector3(0.3, 0, 0)
			lean = 0.42
			rate = 12.0
		"settle": # One last spread, then folded.
			if t < ODETTE_SETTLE_SEC * 0.45:
				l = Vector3(0.2, 1.0, 0)
				r = l
				head = Vector3(0.1, 0, 0)
	var step := 1.0 - exp(-rate * delta)
	var now: Dictionary = h["now"]
	now["l"] = (now["l"] as Vector3).lerp(l, step)
	now["r"] = (now["r"] as Vector3).lerp(r, step)
	now["head"] = (now["head"] as Vector3).lerp(head, step)
	now["lean"] = lerpf(now["lean"], lean, step)
	h["look"] = Vector2.ZERO
	_set_joints(h)
	var running := state in ["run", "flee"]
	(joints["body"] as Node3D).position.y = 0.07 * absf(sin(g)) if running else 0.0
	if not joints.has("leg_l"):
		return
	for side: String in ["l", "r"]:
		var phase := g + (0.0 if side == "l" else PI)
		var thigh := -0.85 * sin(phase) if running else 0.0
		var knee := 1.3 * maxf(cos(phase), 0.0) if running else 0.0
		if state == "reel":
			thigh = -0.45 if side == "l" else 0.3
			knee = 0.35
		# The hips hang under a leaning body: swing against the lean to stay underneath.
		(joints["leg_" + side] as Node3D).basis = Basis(Vector3.RIGHT, thigh - float(now["lean"]) * (1.0 if running else 0.6))
		(joints["shin_" + side] as Node3D).basis = Basis(Vector3.RIGHT, knee)


## Is this hunter close enough and near enough the middle of the view for a flash?
func _flash_reaches(who: String) -> bool:
	if not in_view(who):
		return false
	var to := _chest(who) - _camera.global_position
	return to.length() < FLASH_RANGE and rad_to_deg((-_camera.global_transform.basis.z).angle_to(to)) < FLASH_ANGLE


## A blinding flash from the flashlight. It costs battery and needs a moment to recharge.
func flash() -> bool:
	if over or hiding or flash_wait > 0.0:
		return false
	if battery < FLASH_COST:
		say("Not enough battery to flash.")
		return false
	battery -= FLASH_COST
	flash_wait = FLASH_WAIT
	Sfx.play("flashlight")
	if _flash_light == null:
		_flash_light = SpotLight3D.new()
		_flash_light.spot_angle = 55.0
		_flash_light.spot_range = FLASH_RANGE
		_flash_light.light_color = Color(0.95, 0.97, 1.0)
		_camera.add_child(_flash_light)
		_flash_veil = ColorRect.new()
		_flash_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_flash_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(_flash_veil)
	_fade_flash()
	if "pippin" in awake and hunters["pippin"]["state"] == "peek" and _flash_reaches("pippin"):
		say("[Pippin giggles]")
		_leave_peek()
	if "odette" in awake and hunters["odette"]["state"] in ["wake", "run", "search"] and _flash_reaches("odette"):
		_odette_state("reel")
	return true


func _fade_flash() -> void:
	if _flash_light == null:
		return
	var left := clampf(1.0 - (FLASH_WAIT - flash_wait) / 0.4, 0.0, 1.0)
	_flash_light.light_energy = 14.0 * left
	_flash_light.visible = left > 0.0
	_flash_veil.color = Color(1, 1, 1, 0.45 * left * left)


func _random_way(id: String) -> String:
	var ways := _ways(id)
	return ways[rng.randi_range(0, ways.size() - 1)] if not ways.is_empty() else ""


## Barnaby only wanders: he stands a while, walks to another room, and rings his bell as he
## enters it. Share a room with him, unhidden, and he charges; get out, or he has you.
func _tick_barnaby(delta: float) -> void:
	var h: Dictionary = hunters["barnaby"]
	if h["room"] == "":
		return
	if h["state"] == "rush" and h["room"] != room: # You got out.
		h["state"] = ""
		_stand(h)
	elif h["state"] != "rush" and h["room"] == room and not hiding:
		h["state"] = "rush"
		h["alert"] = BARNABY_ALERT_SEC
		h["way_in"] = 0.0
		_pose("barnaby", "reach")
	var moved := 0.0
	if h["state"] == "rush":
		moved = _rush(delta)
	else:
		# Hidden, he looks about for a little, then goes elsewhere.
		if h["room"] == room and _search("barnaby", delta, SEARCH_SEC, SEARCH_REPEATS, false) \
				and h["to"] in ["", room]:
			_head_off()
		moved = _stroll(delta)
	if over:
		return
	var running: bool = h["state"] == "rush"
	h["go"] = move_toward(h["go"], 1.0 if moved > 0.0 else 0.0, delta * 4.0)
	h["run"] = move_toward(h["run"], 1.0 if running else 0.0, delta * 5.0)
	var before := floori(h["step_at"] / PI)
	h["step_at"] += moved / (0.95 if running else 0.55) * PI
	var node: Node3D = h["node"]
	if floori(h["step_at"] / PI) != before and _flat(node.global_position - _body.global_position) < 14.0:
		_sound_at("heavy_step", node.global_position - _room_node(room).global_position,
				6.0 if running else 2.0, rng.randf_range(0.92, 1.05))


## Stop where he is for a moment.
func _stand(h: Dictionary) -> void:
	h["to"] = ""
	h["next"] = rng.randf_range(BARNABY_PAUSE_SEC.x, BARNABY_PAUSE_SEC.y)


## Choose a room next door to walk to: any but the one he has just left, unless that is the
## only way.
func _head_off() -> void:
	var h: Dictionary = hunters["barnaby"]
	var ways := _ways(h["room"]).filter(func(id: String) -> bool: return _occupant(id, "barnaby") == "" \
			and (id != room or _settle <= 0.0))
	var onward := ways.filter(func(id: String) -> bool: return id != h.get("came", ""))
	if not onward.is_empty():
		ways = onward
	var node: Node3D = h["node"]
	var at := Vector2(node.global_position.x, node.global_position.z)
	while not ways.is_empty():
		var to: String = ways.pop_at(rng.randi_range(0, ways.size() - 1))
		for attempt in 8: # Some of the floor has no way to it.
			var spot: Vector3 = _room_node(to).global_position + _any_spot(to)
			if _floor.path(at, Vector2(spot.x, spot.z)).is_empty():
				continue
			h["came"] = h["room"]
			h["to"] = to
			h["target"] = Vector2(spot.x, spot.z)
			h["way_in"] = 0.0
			_pose("barnaby", "rest")
			return
	# Boxed in where he stands: while nobody is looking, he starts again from a doorway.
	var doors: Array = rooms[h["room"]]["doors"].filter(func(d: Dictionary) -> bool: return not d["locked"])
	if not doors.is_empty() and not (h["room"] == room and in_view("barnaby")):
		var door: Dictionary = doors[rng.randi_range(0, doors.size() - 1)]
		h["at"] = door["at"] + door["normal"] * 0.7
		node.global_position = _room_node(h["room"]).global_position + h["at"]
	_stand(h)


## Wandering: standing, or on his way. Returns how far he walked.
func _stroll(delta: float) -> float:
	var h: Dictionary = hunters["barnaby"]
	if h["to"] == "":
		h["next"] -= delta
		if h["next"] <= 0.0:
			_head_off()
		return 0.0
	var moved := _walk_to(h, h["target"], BARNABY_WALK_SPEED, delta)
	var node: Node3D = h["node"]
	var now := room_at(node.global_position)
	if now != "" and now != h["room"]:
		h["room"] = now
		h["here"] = 0.0
		_ring()
	h["at"] = node.global_position - _room_node(h["room"]).global_position
	var at := Vector2(node.global_position.x, node.global_position.z)
	if moved <= 0.0 or at.distance_to(h["target"]) < 0.3:
		_stand(h)
	return moved


## A step along the way to `goal` (world x and z), turning to face it. Returns how far.
func _walk_to(h: Dictionary, goal: Vector2, speed: float, delta: float) -> float:
	var node: Node3D = h["node"]
	var at := Vector2(node.global_position.x, node.global_position.z)
	h["way_in"] -= delta
	if h["way_in"] <= 0.0:
		h["way"] = _floor.path(at, goal)
		h["way_in"] = 0.25
	var way: PackedVector2Array = h["way"]
	while not way.is_empty() and at.distance_to(way[0]) < 0.2:
		way.remove_at(0)
	h["way"] = way
	if way.is_empty():
		if h["state"] != "rush":
			return 0.0
		way = PackedVector2Array([goal]) # Nowhere the floor plan knows: straight at you.
	var next := at.move_toward(way[0], speed * delta)
	node.rotation.y = lerp_angle(node.rotation.y, atan2(way[0].x - at.x, way[0].y - at.y), 1.0 - exp(-10.0 * delta))
	node.global_position = Vector3(next.x, _floor_height(next, node.global_position.y, delta), next.y)
	return at.distance_to(next)


## His bell, as he walks into a room: faint from across the studio.
func _ring() -> void:
	var h: Dictionary = hunters["barnaby"]
	var from: Vector3 = _room_node(h["room"]).global_position + h["at"] - _room_node(room).global_position
	_sound_at("bell", from + Vector3(0, 1.4, 0), 2.0)
	say("[a bedside bell rings %s]" % ("close by" if h["room"] == room or h["room"] in _neighbours(room) else "far off"))


## Straight at you, round whatever is in the way. Returns how far he ran.
func _rush(delta: float) -> float:
	var h: Dictionary = hunters["barnaby"]
	var node: Node3D = h["node"]
	var me := Vector2(_body.global_position.x, _body.global_position.z)
	var at := Vector2(node.global_position.x, node.global_position.z)
	h["alert"] -= delta
	if h["alert"] > 0.0: # Turning on you.
		node.rotation.y = lerp_angle(node.rotation.y, atan2(me.x - at.x, me.y - at.y), 1.0 - exp(-10.0 * delta))
		return 0.0
	var moved := _walk_to(h, me, BARNABY_RUSH_SPEED, delta)
	h["at"] = node.global_position - _room_node(room).global_position
	if _flat(h["at"] - _local_player()) < BARNABY_REACH:
		_die("barnaby")
	return moved


func _start_count() -> void:
	var h: Dictionary = hunters["pippin"]
	if h["state"] == "peek":
		_place("pippin", "", Vector3.ZERO)
		h["state"] = ""
	_wreck_last()
	count_length = PIPPIN_COUNTS[mini(counts, PIPPIN_COUNTS.size() - 1)]
	counts += 1
	pippin_count = count_length
	_said = 0
	# After the first, he cheats: somewhere in the middle he jumps ahead.
	_skip_at = count_length * rng.randf_range(0.45, 0.75) if counts > 1 else 0.0
	# He counts on the Playroom Set, face to the wall, if he can get there unseen.
	if rooms.has("3") and not (room == "3" and _seen_at(COUNT_SPOT)):
		_place("pippin", "3", COUNT_SPOT, COUNT_SPOT + Vector3(0, 0, -1))
		_pose("pippin", "count", true)
		h["state"] = "count"


## The last place you hid from him, torn to pieces: it is no use to you again.
func _wreck_last() -> void:
	var spot := _pippin_spot
	if spot == "" or wrecked.has(spot) or (hiding and room == spot):
		return
	wrecked[spot] = true
	_show_wreck(spot)
	var data: Dictionary = rooms[spot]["data"]
	if data.has("hide"):
		var at: Array = data["hide"][0]
		var world: Vector3 = _room_node(spot).global_position + b2g(at[0], at[1], 0.8)
		_sound_at("fuse_bang", world - _room_node(room).global_position, -4.0, rng.randf_range(0.75, 0.9))
	say("Something is being torn apart in the %s." % ObjectiveData.NAMES[spot])


## Cut the whole furniture out of the room's model and put the wreckage in its place.
func _show_wreck(id: String) -> void:
	if not WRECKS.has(id) or not ResourceLoader.exists(DIR + "wreck_%s.glb" % id):
		return
	_ensure_model(id)
	var low: Vector3 = WRECKS[id][0]
	var high: Vector3 = WRECKS[id][1]
	var cut := AABB(b2g(low.x, high.y, low.z), Vector3(high.x - low.x, high.z - low.z, high.y - low.y))
	var node := _room_node(id)
	for part: Node in node.get_children():
		# The room itself and its furnishings: not the floor and walls, nor the litter.
		var path: String = part.scene_file_path.get_file()
		if path.begins_with("room_") and not path.contains("_shell") and not path.contains("_mess"):
			for mesh: MeshInstance3D in part.find_children("*", "MeshInstance3D", true, false):
				_cut_mesh(mesh, node.global_transform.affine_inverse() * mesh.global_transform, cut)
	node.add_child(_model("wreck_" + id))
	# No spare battery left floating where a top used to be.
	_spare_places = _spare_places.filter(func(place: Dictionary) -> bool:
			return place["room"] != id or not cut.has_point(place["at"]))
	for spare: Dictionary in spares:
		var battery_node: StaticBody3D = spare["node"]
		if battery_node.get_parent() == node and cut.has_point(battery_node.position):
			_move_spare(battery_node)


## Drop every triangle lying wholly inside the box. The shared model is left alone.
func _cut_mesh(instance: MeshInstance3D, to_room: Transform3D, cut: AABB) -> void:
	var whole := instance.mesh
	var left := ArrayMesh.new()
	for s in whole.get_surface_count():
		var arrays := whole.surface_get_arrays(s)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var inside := PackedByteArray()
		inside.resize(points.size())
		for i in points.size():
			inside[i] = 1 if cut.has_point(to_room * points[i]) else 0
		var kept := PackedInt32Array()
		for i in range(0, index.size(), 3):
			if inside[index[i]] + inside[index[i + 1]] + inside[index[i + 2]] < 3:
				kept.append(index[i])
				kept.append(index[i + 1])
				kept.append(index[i + 2])
		if kept.is_empty():
			continue
		arrays[Mesh.ARRAY_INDEX] = kept
		left.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		left.surface_set_material(left.get_surface_count() - 1, whole.surface_get_material(s))
	instance.mesh = left


## Between counts he peeks round a doorway of your room. Flash him (right click)
## and he goes; leave him be and he starts counting.
func _tick_peek(delta: float) -> void:
	var h: Dictionary = hunters["pippin"]
	if h["state"] == "peek":
		h["peek_t"] += delta
		if h["room"] != room: # You walked away from him.
			_leave_peek() if h["peek_t"] < PEEK_SEC else _start_count()
		elif h["peek_t"] >= PEEK_SEC:
			_start_count()
		return
	h["peek_in"] = h.get("peek_in", rng.randf_range(PEEK_EVERY.x, PEEK_EVERY.y)) - delta
	if h["peek_in"] > 0.0 or hiding or room == "B" or _occupant(room, "pippin") != "":
		return
	var doors: Array = rooms[room]["doors"].filter(func(d: Dictionary) -> bool:
			return not d["locked"] and d["to"] != "" and d["to"] != "B")
	while not doors.is_empty():
		var door: Dictionary = doors.pop_at(rng.randi_range(0, doors.size() - 1))
		var normal: Vector3 = door["normal"]
		var along := Vector3(-normal.z, 0.0, normal.x)
		var at: Vector3 = door["at"] - normal * 0.3 + along * 0.2
		at.y = 0.0
		if _seen_at(at) or _flat(at - _local_player()) < 2.5:
			continue
		_place("pippin", room, at, at + normal)
		_pose("pippin", "rest", true)
		h["state"] = "peek"
		h["peek_t"] = 0.0
		say("[Pippin giggles]")
		return
	h["peek_in"] = 2.0 # Every doorway is in view: soon.


func _leave_peek() -> void:
	var h: Dictionary = hunters["pippin"]
	_place("pippin", "", Vector3.ZERO)
	h["state"] = ""
	h["peek_in"] = rng.randf_range(PEEK_EVERY.x, PEEK_EVERY.y)


## Pippin counts, then looks for you. Be hiding, and not where you hid last time.
func _tick_pippin(delta: float) -> void:
	var h: Dictionary = hunters["pippin"]
	if h["state"] == "seek":
		if _search("pippin", delta, PIPPIN_SEARCH_SEC, 99):
			say("[Pippin: You win!]")
			_place("pippin", "", Vector3.ZERO)
			h["state"] = ""
			h["next"] = PIPPIN_EVERY_SEC
			h["peek_in"] = rng.randf_range(PEEK_EVERY.x, PEEK_EVERY.y)
		return
	if pippin_count >= 0.0:
		pippin_count -= delta
		if _skip_at > 0.0 and pippin_count <= _skip_at:
			pippin_count = maxf(pippin_count - (rng.randi_range(2, 3) if count_length > 7 else 1), minf(pippin_count, 1.5))
			_skip_at = 0.0
		var number_now := mini(count_length - ceili(pippin_count) + 1, count_length)
		if pippin_count > 0.0 and number_now > _said:
			_said = number_now
			Sfx.play("pippin_n%d" % _said)
		if pippin_count > 0.0:
			return
		pippin_count = -1.0
		say("[Pippin: Ready or not!]")
		if not hiding or _pippin_spot == room:
			_die("pippin")
			return
		_pippin_spot = room
		var other := _occupant(room, "pippin")
		if other != "":
			_leave(other)
		var me := _local_player()
		var spot := _nearer(me, Vector2(-2.0, -1.5), false, 0.5) # Two metres or so from you.
		_place("pippin", room, spot if spot != Vector3.INF else _entry_spot(), me)
		h["state"] = "seek"
		_exposed = 0.0
		return
	_tick_peek(delta)
	if number == 6 and h["state"] != "peek":
		h["next"] -= delta
		if h["next"] <= 0.0:
			_start_count()


func understudy_here() -> bool:
	return "understudy" in awake and hunters["understudy"]["room"] == room


## The Understudy stands among the costume forms as one of them. Stay too long in a
## room with one form too many, or touch anything there, and it has you.
func _tick_understudy(delta: float) -> void:
	var h: Dictionary = hunters["understudy"]
	var node: Node3D = h["node"]
	if h["room"] == room:
		h["here"] += delta
		if not in_view("understudy"):
			# Whenever you look away, it has turned to face you.
			var d: Vector3 = _local_player() - h["at"]
			node.rotation.y = atan2(d.x, d.z)
		if h["here"] >= FORM_SEC:
			_die("understudy")
		return
	h["next"] -= delta
	if h["next"] > 0.0:
		return
	h["next"] = UNDERSTUDY_MOVE_SEC
	var near := ([room] + _ways(room)).filter(func(id: String) -> bool: return _form_spare.has(id))
	if near.is_empty():
		return
	var to: String = near[rng.randi_range(0, near.size() - 1)]
	if to == room:
		if _seen_at(_form_spare[to]) or _settle > 0.0:
			h["next"] = 1.0
			return
		_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	_place("understudy", to, _form_spare[to], _local_player() if to == room else Vector3.ZERO)


func _tick_pairs(delta: float) -> void:
	pair_time += delta
	if pair_time < ObjectiveData.PAIR_SEC or hiding or pippin_count >= 0.0 \
			or awake.any(func(who: String) -> bool: return hunters[who]["room"] == room):
		return
	pair_time = 0.0
	pair = (pair + 1) % ObjectiveData.PAIRS.size()
	_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	_wake(ObjectiveData.PAIRS[pair])
	say("[something powers down. Something else wakes.]")


## Breathing and rustling: from them in the same room, through the doorway from next door.
func _place_loops() -> void:
	for who: String in hunters:
		var h: Dictionary = hunters[who]
		var loop: AudioStreamPlayer3D = h["loop"]
		if loop == null:
			continue
		var where := Vector3.INF
		var db := 0.0
		if over or who not in awake or h["room"] == "":
			pass
		elif h["room"] == room:
			where = _chest(who) + Vector3(0, 0.3, 0)
		else:
			var door := _door_to(room, h["room"])
			if not door.is_empty():
				where = _room_node(room).global_position + door["at"] + Vector3(0, 1.4, 0)
				db = -9.0
		if where == Vector3.INF:
			loop.stop()
			continue
		loop.global_position = where
		loop.volume_db = db
		if not loop.playing:
			loop.play()


func _sound_at(sound: String, local: Vector3, db: float, pitch := 1.0) -> void:
	var player := AudioStreamPlayer3D.new()
	player.stream = load(Sfx.path(sound))
	player.pitch_scale = pitch
	player.bus = &"Mic"
	player.unit_size = 3.0
	player.volume_db = db
	_world.add_child(player)
	player.global_position = _room_node(room).global_position + local
	player.finished.connect(player.queue_free)
	player.play()


# --- Hiding -------------------------------------------------------------------

## Close enough to this room's hiding place to get in.
func can_hide() -> bool:
	if hiding or wrecked.has(room) or not rooms[room]["data"].has("hide"):
		return false
	var hide: Array = rooms[room]["data"]["hide"]
	var me := _local_player()
	var dx := maxf(absf(me.x - hide[0][0]) - hide[1][0] / 2.0, 0.0)
	var dy := maxf(absf(-me.z - hide[0][1]) - hide[1][1] / 2.0, 0.0)
	return Vector2(dx, dy).length() <= HIDE_REACH


func toggle_hide() -> void:
	if over or _cut > 0.0:
		return
	if hiding:
		hiding = false
		holding = false
		Sfx.play("hide", 0.0, -3.0)
		return
	if not can_hide():
		return
	if slowed > 0.0:
		say("Not like this. You can hardly move.")
		return
	hiding = true
	holding = false
	_set_light(false)
	_exposed = 0.0
	_hide_repeats = _hide_repeats + 1 if _hide_room == room else 1
	_hide_room = room
	if sim.shutting_down:
		_stop_shutdown()
	Sfx.play("hide", 0.0, -3.0)


func searched() -> bool:
	return hiding and awake.any(func(who: String) -> bool:
		return hunters[who]["room"] == room and who != "understudy" and hunters[who]["state"] not in ["count", "peek"])


func _breathe(delta: float) -> void:
	breath = clampf(breath + (-delta if hiding and holding else delta * 1.5), 0.0, BREATH_SEC)
	if breath <= 0.0:
		_gasp = true
		holding = false
	elif breath >= 2.0:
		_gasp = false


# --- Crates, items, notes and the flashlight -----------------------------------

## What the player is looking at, within reach: a crate, an item, a fixture, the note, or null.
func looking_at() -> Node3D:
	var from := _camera.global_position
	var to := from - _camera.global_transform.basis.z * REACH
	var query := PhysicsRayQueryParameters3D.create(from, to, 1 | 2 | 4)
	query.exclude = [_body.get_rid()]
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or not (hit["collider"] is Node3D):
		return null
	var thing: Node3D = hit["collider"]
	for meta: String in ["crate", "memo", "afternote", "item", "fixture", "spare", "tool", "vent"]:
		if thing.has_meta(meta):
			return thing
	return null


func use() -> void:
	if over or _cut > 0.0:
		return
	if hiding:
		toggle_hide()
		return
	if number == 1 and carrying >= 0:
		if room == "P":
			shelve()
		else:
			say("Take it to the Pantry.")
		return
	var thing := looking_at()
	if thing == null:
		if can_hide():
			toggle_hide()
		elif not door_here().is_empty() and door_here()["locked"]:
			_locked(door_here())
		return
	if thing.has_meta("crate"):
		pick_up(int(thing.get_meta("crate")))
	elif thing.has_meta("tool"):
		take_crowbar()
	elif thing.has_meta("vent"):
		pry_vent()
	elif thing.has_meta("afternote"):
		note_text = ObjectiveData.AFTER_NIGHT_NOTES.get(number, "")
		Sfx.play("click", 0.0, -6.0)
	elif thing.has_meta("memo"):
		if thing == _vent_note:
			read_vent_note()
		else:
			read_memo()
	elif thing.has_meta("item"):
		take(thing.get_meta("item"))
	elif thing.has_meta("fixture"):
		use_fixture(thing.get_meta("fixture"))
	elif thing.has_meta("spare"):
		take_spare(int(thing.get_meta("spare")))


## Into the hand, in a quarter of a second.
func _to_hand(node: Node3D, at: Vector3, turn: Vector3, size: float) -> void:
	node.reparent(_hand if node is StaticBody3D and not node.has_meta("crate") else _camera, true)
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(node, "position", at, 0.25)
	tween.tween_property(node, "rotation", turn, 0.25)
	tween.tween_property(node, "scale", Vector3.ONE * size, 0.25)


## Out of the hand to a place in a room, then left there (or gone, with `free`).
func _to_place(node: Node3D, id: String, at: Vector3, turn: float, free := false) -> void:
	node.reparent(_room_node(id), true)
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(node, "position", at, 0.3)
	tween.tween_property(node, "rotation", Vector3(0, turn, 0), 0.3)
	tween.tween_property(node, "scale", Vector3.ONE, 0.3)
	if free:
		tween.chain().tween_callback(node.queue_free)


func pick_up(i: int) -> void:
	var crate: Dictionary = crates[i]
	if carrying >= 0 or crate["done"]:
		return
	carrying = i
	var node: StaticBody3D = crate["node"]
	node.collision_layer = 0
	_to_hand(node, Vector3(0.3, -0.62, -0.75), Vector3(0, 0.2, 0), 0.8)
	Sfx.play("pickup", 0.0, -4.0)


func shelve() -> void:
	if carrying < 0 or room != "P":
		return
	var crate: Dictionary = crates[carrying]
	var node: StaticBody3D = crate["node"]
	var at: Array = rooms["P"]["data"]["items"][placed]
	_to_place(node, "P", _point(at), rng.randf_range(-0.5, 0.5))
	crate["done"] = true
	crate["room"] = "P"
	carrying = -1
	placed += 1
	Sfx.play("place", 0.0, -2.0)
	if placed >= job["count"]:
		_win()


func item_label(id: String) -> String:
	var info: Dictionary = sim.items[id]
	return {"fuse": "%s fuse" % info["key"], "toy": "toy", "tape": "tape", "clapper": "bell clapper",
			"page": "script page", "battery": "battery", "wrench": "wrench"}.get(info["kind"], info["kind"])


## Jobs 2 to 6: take an item, if the room allows it.
func take(id: String) -> void:
	if over or hiding or not items.has(id):
		return
	if not light_on:
		say("Too dark to see. Use your flashlight.")
		return
	if "odette" in awake and hunters["odette"]["room"] == room and hunters["odette"]["state"] not in ["rest", "settle"]:
		say("Not while she is coming for you. Flash her first.")
		return
	if understudy_here() and hunters["understudy"]["here"] > FORM_GRACE_SEC:
		_die("understudy")
		return
	sim.room = room
	sim.light_on = true
	sim.pick(id)
	if sim.items[id]["room"] != "":
		return # Not allowed: the sim said why.
	var kind: String = sim.items[id]["kind"]
	var node: StaticBody3D = items[id]
	items.erase(id)
	node.collision_layer = 0
	Sfx.play("pickup", 0.0, -4.0)
	if kind == "battery" or kind == "wrench":
		if kind == "battery":
			battery = minf(battery + SPARE_CHARGE, 100.0)
		_to_hand(node, Vector3(0, -0.3, -0.3), Vector3.ZERO, 0.2) # Into a pocket.
		get_tree().create_timer(0.3).timeout.connect(node.queue_free)
		return
	_to_hand(node, Vector3.ZERO, Vector3(-0.2, 0.5, 0.1), 0.5)
	_carried[id] = node
	_hold(id)
	if kind == "toy" and "pippin" in awake and pippin_count < 0.0 and hunters["pippin"]["state"] != "seek":
		_start_count()


## Show one carried item in the hand; the rest are in the pockets.
func _hold(id: String) -> void:
	held = id
	for each: String in _carried:
		(_carried[each] as Node3D).visible = each == id


## Mouse wheel: the next thing carried.
func cycle_held(step: int) -> void:
	var ids := sim.bag.filter(func(id: String) -> bool: return _carried.has(id))
	if ids.is_empty():
		return
	var i := maxi(ids.find(held), 0)
	_hold(ids[posmod(i + step, ids.size())])


func _action(id: String) -> bool:
	sim.room = room
	return sim.actions().any(func(entry: Array) -> bool: return entry[0] == id)


func use_fixture(name: String) -> void:
	sim.room = room
	match name:
		"chart":
			if _action("chart"):
				sim.act("chart")
				Sfx.play("paper")
		"board":
			if held != "" and sim.items[held]["kind"] == "fuse" and _action("fit " + held):
				_fit(held)
			else:
				say("Three empty sockets. Bring the fuses.")
		"chest":
			if _action("deliver"):
				var id := held
				sim.act("deliver")
				_drop(id, "3", _point(rooms["3"]["data"]["fixtures"]["chest"]) + Vector3(0, 0.2, 0), true)
				Sfx.play("place", 0.0, -2.0)
		"desk":
			if _action("deliver"):
				for id: String in sim.bag.duplicate():
					_drop(id, "B", _point(rooms["B"]["data"]["fixtures"]["desk"]) + Vector3(rng.randf_range(-0.4, 0.4), 0.05, 0), false)
				sim.act("deliver")
			else:
				say("Not yet.  " + sim.progress_text())
		"transmitter":
			if _action("shutdown"):
				sim.act("shutdown")
				shutdown = 0.0
				say("Shutting down...  stay with it.")
			elif not sim.shutting_down:
				say("It is still on air.  Find the 3 script pages first.")


## An item out of the hand into the room: into the toy chest, onto the desk...
func _drop(id: String, where: String, at: Vector3, free: bool, turn := INF) -> void:
	if not _carried.has(id):
		return
	var node: Node3D = _carried[id]
	_carried.erase(id)
	node.visible = true
	_to_place(node, where, at, rng.randf_range(-0.6, 0.6) if turn == INF else turn, free)
	if held == id:
		held = ""
		var rest := sim.bag.filter(func(each: String) -> bool: return _carried.has(each) and each != id)
		if not rest.is_empty():
			_hold(rest[0])


func _fit(id: String) -> void:
	var before := sim.fitted.size()
	sim.act("fit " + id)
	var sockets: Array = rooms["G"]["data"]["fixtures"]["board"]
	if sim.fitted.size() > before:
		# Pushed home into its socket.
		_board.append([id, _carried[id]])
		_drop(id, "G", _point(sockets[before]) + Vector3(0, 0, 0.05), false, 0.0)
		Sfx.play("fuse", 0.0, -3.0)
		return
	# Wrong order: every fitted fuse jumps out of the board and back into the hand.
	for entry: Array in _board:
		var node: Node3D = entry[1]
		var back := node.position + Vector3(0, 0.25, 0.45)
		var tween := create_tween()
		tween.tween_property(node, "position", back, 0.18).set_ease(Tween.EASE_OUT)
		tween.tween_callback(_pocket.bind(entry[0], node))
	_board.clear()


## A fuse that popped out of the board goes back in your pocket.
func _pocket(id: String, node: Node3D) -> void:
	_carried[id] = node
	node.reparent(_hand, false)
	node.position = Vector3.ZERO
	node.visible = held == ""
	if held == "":
		held = id


func _stop_shutdown() -> void:
	sim.shutting_down = false
	shutdown = 0.0
	for bulb: MeshInstance3D in _pilots:
		bulb.visible = true
	_dim_spill()


func _tick_shutdown(delta: float) -> void:
	if not sim.shutting_down:
		return
	shutdown += delta
	var dark := int(shutdown / SHUTDOWN_SEC * _pilots.size())
	for i in _pilots.size():
		_pilots[i].visible = i >= dark
	_dim_spill()
	if _hum != null:
		_hum.volume_db = lerpf(-6.0, -30.0, clampf(shutdown / SHUTDOWN_SEC, 0.0, 1.0))
	if shutdown >= SHUTDOWN_SEC:
		if _hum != null:
			_hum.stop()
		_win()


func read_memo() -> void:
	if memo_room != room or _memo_node == null:
		return
	if not light_on:
		say("Too dark to read.")
		return
	_memo_node.queue_free()
	_memo_node = null
	memo_room = ""
	_finish_memo(number)


func toggle_light() -> void:
	if hiding:
		say("Not while hiding.")
		return
	if battery <= 0.0 and not light_on:
		say("[click]  The battery is dead. Leave it off a while.")
		return
	_set_light(not light_on)
	Sfx.play("flashlight", 0.0, -6.0)


func _set_light(on: bool) -> void:
	light_on = on
	_torch.visible = on
	_spill.visible = on


# --- Time and endings -----------------------------------------------------------

## Seconds before the lights come back on, or -1 for a job with no clock.
func time_left() -> float:
	if not job.has("time_limit"):
		return -1.0
	return maxf(float(job["time_limit"]) - time, 0.0)


func say(text: String) -> void:
	caption = text
	_caption_time = 4.0
	Sfx.cue(text, 0.0)


func _win() -> void:
	if over:
		return
	over = true
	_survived = true
	Sfx.quiet()
	Sfx.play("done")
	_end_time = WIN_SEC


func _die(who: String) -> void:
	if over:
		return
	over = true
	for h: Dictionary in hunters.values():
		if h["loop"] != null:
			(h["loop"] as AudioStreamPlayer3D).stop()
	Sfx.quiet(true)
	if who == "lights":
		_lit_up = true
		for id: String in rooms:
			rooms[id]["lamp"].visible = true
		_env.ambient_light_energy = 0.12
		_set_light(false)
		Sfx.play("flicker")
		Sfx.play("light_on", 0.0, 2.0)
		_end_time = LIGHTS_ON_SEC
		return
	Sfx.play("scare_" + who)
	for i in NightConfig.JUMPSCARE_FRAMES:
		_jumpscare.append(load(NightView.jumpscare_path(who, i)))
	_end_time = NightConfig.jumpscare_seconds() + 1.3


## Everything that happens in a step of play, apart from reading the keyboard and mouse.
func tick(delta: float, move := Vector2.ZERO, creeping := false, sprinting := false) -> void:
	if over:
		return
	time += delta
	if time_left() == 0.0:
		_die("lights")
		return
	_cut = maxf(_cut - delta, 0.0)
	_blink = maxf(_blink - delta, 0.0)
	_caption_time = maxf(_caption_time - delta, 0.0)
	if light_on:
		battery = maxf(battery - BATTERY_DRAIN * delta, 0.0)
		if battery <= 0.0:
			_set_light(false)
			say("[the flashlight dies]  Leave it off to let it recover.")
	elif battery < 15.0:
		battery += BATTERY_REST * delta
	_torch.visible = light_on and _blink <= 0.0
	_spill.visible = _torch.visible
	# A weak battery gives a weak beam.
	_torch.light_energy = 3.2 * clampf(0.35 + battery / 25.0, 0.35, 1.0)
	_breathe(delta)
	if hiding:
		_camera_height(delta, CROUCH, 0.0)
		_rest(delta, false)
	else:
		_walk(delta, move, creeping, sprinting)
	slowed = maxf(slowed - delta, 0.0)
	_track_room()
	_ai_moving = true
	_tick_hunters(delta)
	_tick_chunk(delta)
	if not over and number == 6:
		_tick_pairs(delta)
	_ai_moving = false
	if over:
		return
	_tick_shutdown(delta)


## Eye height, with a gentle bob while walking; it eases to `target` (lower when hiding).
func _camera_height(delta: float, target: float, bob: float) -> void:
	var y := lerpf(_camera.position.y, target, clampf(delta * 8.0, 0.0, 1.0))
	_camera.position.y = y if bob == 0.0 else target + bob
	_hand.position = HAND + Vector3(bob * 0.4, bob * 0.6, 0)


func _walk(delta: float, move: Vector2, creeping: bool, sprinting := false) -> void:
	var running := sprinting and not creeping and not winded and stamina > 0.0 and move.length() > 0.1 and slowed <= 0.0
	_rest(delta, running)
	var speed := (SPRINT if running else (CREEP if creeping else WALK)) * (CARRY_SLOW if carrying >= 0 else 1.0) \
			* (SLOWED if slowed > 0.0 else 1.0)
	var basis := _body.global_transform.basis
	var wish := (-basis.z * move.y + basis.x * move.x)
	wish.y = 0.0
	if wish.length() > 1.0:
		wish = wish.normalized()
	# move_and_slide steps by the frame it is called in, whatever delta this tick covers.
	var frame := get_physics_process_delta_time() if Engine.is_in_physics_frame() else get_process_delta_time()
	var steps := maxf(delta / maxf(frame, 0.0001), 0.001)
	_body.velocity = Vector3(wish.x * speed, -4.0, wish.z * speed) * steps
	var before := _body.global_position
	_body.move_and_slide()
	_body.velocity /= steps
	var walked := _flat(_body.global_position - before)
	if wish.length() > 0.1 and walked < speed * delta * 0.5 and _body.is_on_wall():
		_step_up(wish.normalized())
		walked = _flat(_body.global_position - before)
	if walked <= 0.0005:
		_camera_height(delta, EYE, 0.0)
		return
	_stride += walked
	_bob += walked
	_camera_height(delta, EYE, sin(_bob * TAU / (1.6 if running else 1.25)) * (0.012 if creeping else (0.05 if running else 0.03)))
	# One footstep at a time, quicker as you go faster: every STEP_SEC of walking at that pace.
	var pace: float = STEP_SEC["run" if running else ("creep" if creeping else "walk")]
	if _stride >= speed * pace:
		_stride = 0.0
		Sfx.play("footstep", 0.0, -20.0 if creeping else (-9.0 if running else -13.0))


## Running uses stamina up; anything else gives it back. Run it dry and you are winded,
## and cannot run again until it is back to WINDED_UNTIL.
func _rest(delta: float, running: bool) -> void:
	if running:
		stamina = maxf(stamina - STAMINA_DRAIN * delta, 0.0)
		if stamina <= 0.0:
			winded = true
			Sfx.play("breath_out", 0.0, -4.0)
	else:
		stamina = minf(stamina + STAMINA_REST * delta, 1.0)
		winded = winded and stamina < WINDED_UNTIL


## Up onto something low, such as the Bedroom Stage, when walking into its edge.
func _step_up(ahead: Vector3) -> void:
	var up := Vector3.UP * STEP_UP
	var start := _body.global_transform
	if _body.test_move(start, up):
		return
	var raised := start.translated(up)
	var forward := ahead * 0.15
	if _body.test_move(raised, forward):
		return
	_body.global_position += up + forward


# --- Input and drawing ----------------------------------------------------------

## The mouse is read here, before the GUI: any Control above this screen (main.gd's
## own root is one) would otherwise take the events and the view would never turn.
func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Settings.mouse_captured() and not paused and not over:
		var turn: Vector2 = event.relative * LOOK * Settings.sensitivity
		_body.rotation.y -= turn.x
		_camera.rotation.x = clampf(_camera.rotation.x - turn.y, -1.35, 1.35)
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and not paused:
		if memo_text != "" or note_text != "":
			memo_text = ""
			note_text = ""
		elif not Settings.mouse_captured():
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			flash()
		elif event.button_index == MOUSE_BUTTON_LEFT and not hiding:
			use()
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			cycle_held(-1)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cycle_held(1)
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if memo_text != "" or note_text != "":
			memo_text = ""
			note_text = ""
			return
		match event.keycode:
			KEY_ESCAPE:
				if not paused:
					pause()
			KEY_F:
				if not paused and not over:
					toggle_light()
			KEY_E:
				if not paused:
					use()
			KEY_Q:
				if not paused:
					cycle_held(1)


func _physics_process(delta: float) -> void:
	_camcorder.advance(delta)
	_camcorder.set_glitch(1.0 if not _jumpscare.is_empty() or _cut > 0.0 else 0.0)
	if paused or memo_text != "" or note_text != "":
		queue_redraw()
		_hud.queue_redraw()
		return
	if _end_time >= 0.0:
		_end_time -= delta
		if _end_time < 0.0:
			finished.emit(_survived)
			return
	var move := Vector2.ZERO
	if Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP):
		move.y += 1.0
	if Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN):
		move.y -= 1.0
	if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT):
		move.x += 1.0
	if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT):
		move.x -= 1.0
	var was := holding
	holding = hiding and not _gasp and (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
			or Input.is_physical_key_pressed(KEY_SPACE))
	if holding != was and hiding:
		Sfx.play("breath_in" if holding else "breath_out")
	tick(delta, move, Input.is_physical_key_pressed(KEY_CTRL) or Input.is_physical_key_pressed(KEY_C),
			Input.is_physical_key_pressed(KEY_SHIFT))
	Sfx.ambience(_ambience())
	_prompt = _prompt_now()
	_hud.queue_redraw()


func _ambience() -> Dictionary:
	if over:
		return {}
	var loops := {"roam_loop": -11.0, "camcorder_loop": -22.0, "mic_loop": -25.0}
	if awake.any(func(who: String) -> bool: return hunters[who]["room"] == room and hunters[who]["state"] != "count"):
		loops["heart_loop"] = -5.0
	return loops


func _prompt_now() -> String:
	if over:
		return ""
	if hiding:
		return "E   Come out"
	if number == 1 and carrying >= 0 and room == "P":
		return "E   Shelve the crate"
	var door := door_here()
	if not door.is_empty() and door["locked"]:
		return door["label"] + "   (locked)"
	var thing := looking_at()
	if thing != null:
		if thing.has_meta("crate"):
			return "E   Pick up the crate" if carrying < 0 else ""
		if thing.has_meta("tool"):
			return "E   Take the crowbar"
		if thing.has_meta("vent"):
			return "E   Pry off the cover" if has_crowbar else "A vent cover, screwed on tight"
		if thing.has_meta("afternote"):
			return "E   Read the sticky note"
		if thing.has_meta("memo"):
			return "E   Read the note"
		if thing.has_meta("item"):
			return "E   Pick up the " + item_label(thing.get_meta("item"))
		if thing.has_meta("fixture"):
			return _fixture_prompt(thing.get_meta("fixture"))
		if thing.has_meta("spare"):
			return "E   Take the spare battery"
	if can_hide():
		return "E   Hide " + ObjectiveData.HIDES[room]
	if wrecked.has(room):
		return "This hiding place has been torn apart."
	return ""


func _fixture_prompt(name: String) -> String:
	match name:
		"chart":
			return "E   Read the wall chart" if not sim.knows_order else "Wall chart: %s, %s, %s" % sim.fuse_order
		"board":
			if held != "" and sim.items[held]["kind"] == "fuse":
				return "E   Fit the %s fuse" % sim.items[held]["key"]
			return "The fuse board"
		"chest":
			return "E   " + job["verb"] if _action("deliver") else "The toy chest"
		"desk":
			return "E   " + job["verb"] if _action("deliver") else "The desk drawer"
		"transmitter":
			if sim.shutting_down:
				return "Shutting down..."
			return "E   Shut down the transmitter" if _action("shutdown") else "The transmitter, still on air"
	return ""


func _progress() -> String:
	if number == 1:
		return "%d / %d delivered%s" % [placed, job["count"], "  (carrying one)" if carrying >= 0 else ""]
	return sim.progress_text()


func _draw_hud() -> void:
	var hud := _hud
	if not _jumpscare.is_empty():
		var t := NightConfig.jumpscare_seconds() + 1.3 - _end_time
		var frame := int(t * NightConfig.JUMPSCARE_FPS)
		if frame < _jumpscare.size():
			hud.draw_texture_rect(_jumpscare[frame], Rect2(Vector2.ZERO, VIEW), false)
		else:
			hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color.BLACK)
		return
	if _cut > 0.0:
		hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, clampf(_cut / CUT_SEC, 0.0, 1.0) * 0.85))
	if _lit_up:
		_centered(330, "The lights are back on.", 40, GOLD)
		_centered(376, "Out of time.", 24, PALE)
		return
	if over:
		hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color.BLACK)
		_centered(360, "Done.", 44, GOLD)
		return
	if hiding:
		_draw_hiding()
	if slowed > 0.0:
		# The rot over your eyes, wiped away as the slow wears off.
		var fade := clampf(slowed / SLOW_SEC, 0.0, 1.0)
		for blot: Array in _blots:
			hud.draw_circle(blot[0], blot[1], Color(0.13, 0.09, 0.04, 0.75 * fade))
			hud.draw_circle(blot[0] + Vector2(blot[1] * 0.5, blot[1] * 0.3), blot[1] * 0.45, Color(0.18, 0.17, 0.07, 0.6 * fade))
			for drop: Array in blot[2]:
				hud.draw_circle(blot[0] + drop[0] * blot[1], blot[1] * drop[1], Color(0.13, 0.09, 0.04, 0.7 * fade))
	HudBars.torch(hud, battery / 100.0)
	HudBars.stamina(hud, stamina)
	if not hiding and memo_text == "" and looking_at() != null:
		HudBars.reticle(hud)
	if note_text != "":
		hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, 0.65))
		hud.draw_rect(Rect2(340, 150, 600, 360), Color(1.0, 0.9, 0.35))
		hud.draw_multiline_string(ThemeDB.fallback_font, Vector2(372, 196), note_text + "

- The night supervisor",
				HORIZONTAL_ALIGNMENT_LEFT, 536, 24, -1, Color(0.1, 0.12, 0.3))
	if memo_text != "": # The sheet itself, drawn by tools/make_notes.ps1.
		_sheet = load("res://assets/notes/note_%d.png" % (ObjectiveData.MEMOS.find(memo_text) + 1))
		hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, 0.65))
		var tall := VIEW.y - 50.0
		var wide := tall * _sheet.get_width() / _sheet.get_height()
		hud.draw_texture_rect(_sheet, Rect2((VIEW.x - wide) / 2.0, 8, wide, tall), false)


## Peering out from the hiding place: a narrow gap, the rest in the dark.
func _draw_hiding() -> void:
	var hud := _hud
	var locker: bool = ObjectiveData.HIDES.get(room, "") == "in the locker"
	hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, 0.55))
	if locker:
		for k in 9:
			hud.draw_rect(Rect2(0, 60 + k * 72, VIEW.x, 46), Color(0.02, 0.025, 0.025, 0.95))
	else:
		hud.draw_rect(Rect2(0, 0, VIEW.x, 250), Color(0.01, 0.008, 0.006, 0.92))
		hud.draw_rect(Rect2(0, 470, VIEW.x, 250), Color(0.01, 0.008, 0.006, 0.92))


func _text(at: Vector2, text: String, font_size: int, color: Color) -> void:
	_hud.draw_string(ThemeDB.fallback_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _centered(y: float, text: String, font_size: int, color: Color) -> void:
	_hud.draw_string(ThemeDB.fallback_font, Vector2(0, y), text, HORIZONTAL_ALIGNMENT_CENTER, VIEW.x, font_size, color)


func _bar(at: Vector2, label: String, amount: float, color: Color) -> void:
	_text(at + Vector2(0, 10), label, 14, PALE)
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130, 12)), Color(0.12, 0.12, 0.1, 0.9))
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130 * clampf(amount, 0, 1), 12)), color)
