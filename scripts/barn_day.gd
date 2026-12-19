class_name BarnDay
extends Control
## The shift before a Tape 1 night: the alley with its lights on and the hosts switched off at home. It starts at dusk
## outside the building: walk up to the front doors and press E to go in. You come in
## at the main entrance, and on all but night 1 do one job (night 2 the washing up, 3 the tables, 4 and 5 the arcade,
## 6 finding the missing plushes), then go to your chair in the guard post to begin the night.

signal finished
signal tape_found ## Night 7: the second tape was picked up from the workbench in the basement.
signal killed(who: String, at: Vector3, yaw: float, pitch: float) ## Night 7: you went into one of their rooms.

## Loaded when needed: a preload here would make the script and its scene wait on each other.
const SCENE_PATH := "res://scenes/barn/barn_day.tscn"
const STICKY_NOTE := preload("res://scenes/barn/sticky_note.tscn")
const DISH_RACK := preload("res://scenes/barn/dish_rack.tscn")
const PLATE := preload("res://scenes/barn/plate.tscn")
const PODIUM := preload("res://scenes/barn/podium.tscn")
const PODIUM_RUINED := preload("res://scenes/barn/podium_ruined.tscn")

const VIEW := Vector2(1280, 720)
const CREAM := Color(1.0, 0.94, 0.76)
const GOLD := Color(0.98, 0.8, 0.42)
const WALK := 3.0
const RUN := 5.5
const STEP := 0.34 ## Lanes and gutters are walked onto.
const REACH := 2.2
const WIPE_SEC := 2.0
const CHAIR_REACH := 1.5
const CROUCHED := 0.8 ## Eye height ducked down.
const EXTERIOR_SCENE := "res://scenes/barn/alley_exterior.tscn"
const EXTERIOR_AT := Vector2(734, 307) ## The outside's origin, the middle of the building, in sketch pixels.
const OUTSIDE_START := Vector3(AlleyExterior.ROAD_X, 0.02, 44.0) ## Where a shift starts, on the road, in the outside's own metres.
const DOOR_WIDE := 1.6 ## How far from the middle of the doors you can still reach them.
const FADE_SEC := 0.6
const CELLAR_WIDE := 1.6 ## How far from the hatch you can still reach it.
const OUTDOOR_FADE_SEC := 1.6 ## The crickets and wind die away over this long once you go in.
const CRICKETS_DB := -13.0
const WIND_DB := -15.0
const ENTRANCE := Vector2(421, 515) ## Where a shift starts, just inside the main doors, facing in.
const RACK_AT := Vector2(334.5, 329) ## The dish rack, on the wooden counter along the kitchen's west wall.
const PLATE_LEAN := 0.3 ## Radians the racked plates tip over to the right, seen from the kitchen.
const SALLY_AFTER := 5 ## Plates washed before she turns up.
const SALLY_BACK := 0.52 ## Metres behind the rack she stands.
## The red lines on the plan, in sketch pixels. Walk across either and Sally is gone, back on her stage.
const SALLY_LINES := [
	[Vector2(627, 235), Vector2(658, 224), Vector2(689, 205), Vector2(714, 190), Vector2(738, 173), Vector2(747, 158)],
	[Vector2(347, 405), Vector2(352, 453), Vector2(374, 482), Vector2(417, 504), Vector2(460, 535)],
]
## After a game on a cabinet he stands at the east end of Ricky's hallway (sketch pixels), looking down it.
const MOTH_HALL_AT := Vector2(772, 112)
const MOTH_STOPS := [772.0, 531.0, 440.0] ## Where he stands along the hallway (sketch x) on each visit; the second is the start of Ricky's stage.
const MOTH_DARKENED := 3 ## and this many more hallway lights go out.
const MOTH_EYES := 2.45 ## Metres up the model.
const MOTH_STARE_SEC := 1.5 ## Static fades in over this long while he is on screen; full static and he is gone,
const MOTH_STATIC_DELAY := 0.5 ## No static until he has been on screen this long.
const MOTH_DRAIN := 2.0 ## and it drains this many times faster once he is out of sight.
const MOTH_STATIC_SEC := 2.0 ## then the screen stays static, fading out over this long.
const SALLY_POSE := "grip" ## Hands out onto the counter.

const JOBS := {1: "office", 2: "kitchen", 3: "tables", 4: "arcade", 5: "arcade", 6: "plushes", 7: "gauntlet"}
## Night 7: each of them waits in a room, and going into it is the end of you. Sketch pixels: [room, who].
const DEATH_ROOMS := [[Rect2(334, 278, 196, 122), "sally"], [Rect2(334, 161, 196, 98), "barnaby"],
		[Rect2(815, 64, 525, 366), "hank"], [Rect2(128, 395, 52, 150), "ricky"], [Rect2(668, 466, 205, 82), "moth"]]
const HANK_LANE := Vector2(1055, 235) ## Where he sits, on the bowling lanes, looking down the room.
const MOTH_STORE := Vector2(884, 478) ## Where he peeks round the storage room's north-east corner from,
const MOTH_STARES_AT := Vector2(792, 96) ## at the way out of Ricky's hallway.
## What the sheet in the pause menu says about today, under the controls.
const HOW := {
	"office": ["Today: sit down in your chair in the guard post."],
	"kitchen": ["Today: wash the ten plates on the kitchen table and stand them in the rack.",
			"At the sink, hold the left button to scrub, then to rinse."],
	"tables": ["Today: wipe every table in the bowling room. Hold E.", "Then back to your chair."],
	"arcade": ["Today: play both arcade cabinets through and earn at least a bronze medal on each.", "Then back to your chair."],
	"gauntlet": ["Today: get to your chair. Do not go into the kitchen, maintenance, the bowling lanes, the prize counter or the storage room.",
			"Through the arcade, down Ricky's hallway, right into the break room."],
	"plushes": ["Today: some plushes have gone missing from the prize counter. Find them and put each one back.",
			"Then back to your chair."],
}
## The sticky note Will leaves for each day shift for every night.
const NOTES := {
	1: "Hey champ,
	Money is a bit tight, so we can only hire you for the week.
	The building is fairly new, but we have had some problems with break-ins.
	The whole thing is on reduced power for the week until we can find some way to recoup costs.",
	2: "Hi there,
The kitchen's backed up. Please wash the ten plates and stand them in the rack before you settle in for the night.
They're greasy, so scrub them well.",
	3: "Good morning,
The bowling room tables took a beating over the weekend. Please wipe down every one of them, the diner tables and the score tables.
Then head back to the guard post.",
	4: "Hello again,
Gold Rush, Cactus Hop and Pin Blaster have been acting up. Please play each one through and make sure it hands out a medal.
Then head back to your post.",
	5: "Hi,
The other cabinets are due: Moon Trucker, Star Ranch and Comet Chase. Please play each one through and make sure it hands out a medal.
Then head back to your post.",
	7: "Don't go into the kitchen, the maintenance room, the lanes, behind the prize counter or the pin and ball storage.
Go through the arcade, down Ricky's hallway and turn right into the break room. Then straight to your chair.
Don't stop. They are all awake.",
	6: "Hi,
Some of the plushes from the prize counter went missing during the move. Please look around the building and put every one you find back on the counter.
Be at your post before dark.",
}
const NOTE_AT := Vector2(492.8, 466) ## On the west face of the one-way glass between the guard post and the entrance.
const GAME_KEYS := {"star": "Star Ranch: A / D move, Space fire",
		"cactus": "Cactus Hop: Space jump (hold for higher), S duck",
		"pins": "Pin Blaster: A / D aim and steer, Space for power, then throw",
		"truck": "Moon Trucker: A / D steer, Space boost",
			"gold": "Gold Rush: Space throws the hook",
			"comet": "Comet Chase: A / D steer, Space climb"}
const TABLES := ["al_dinertable0", "al_dinertable1", "al_dinertable2", "al_dinertable3", "al_dinertable4",
		"al_scoretable0", "al_scoretable1", "al_scoretable2", "al_scoretable3"]
## Each game on the cabinet whose marquee names it: the north row faces south (n0 Star Ranch, n1 Pin Blaster, n2 Cactus Hop,
## n3 Moon Trucker); the west wall faces east (w0 Gold Rush, w1 Comet Chase, w2 Lasso Loop).
const CABINETS := {4: {"al_cab_w0": "gold", "al_cab_n2": "cactus", "al_cab_n1": "pins"},
		5: {"al_cab_w1": "comet", "al_cab_n3": "truck", "al_cab_n0": "star"}}

## The dirty plates, stacked on the centre table: [sketch px, how many].
const STACKS := [[Vector2(455.4, 345.3), 3], [Vector2(464.0, 346.0), 2], [Vector2(455.8, 355.0), 2],
		[Vector2(464.0, 355.6), 3]]
## Where plates go: [name, sketch px, height of the mark].
const STATIONS := {"sink": ["sink", Vector2(380, 290), 1.05], "rack": ["dish rack", RACK_AT, 1.2]}
## The missing plushes: [file, sketch px, looked for from this height]. Each is left in its own corner of the building.
const PLUSHES := [["ricky", Vector2(218, 190), 1.4], ["sally", Vector2(652, 403.5), 1.6], ["hank", Vector2(1278, 476), 0.6],
		["barnaby", Vector2(428, 174), 1.3]]
const MOTH_AT := [Vector2(590, 461), 1.2] ## The fifth sits on the guard's desk, once the others are back.
## Where they go back, on the glass prize counter: sketch px, six along it. The fifth takes the last.
const SLOTS := [Vector2(182, 440), Vector2(182, 466), Vector2(182, 492), Vector2(182, 518), Vector2(182, 540)]
const COUNTER_TOP := 1.07 ## The glass lid of the prize case.
const PODIUM_H := 0.085 ## The little wooden stands the plushes sit on.
## Places one might turn up: [sketch px, looked for from this height].
const HIDING := [
	[Vector2(893, 93), 0.4], [Vector2(848, 376), 0.4], [Vector2(470, 399), 0.45], [Vector2(346, 330), 0.5],
	[Vector2(152, 245), 0.5], [Vector2(262, 172), 0.5], [Vector2(152, 470), 0.5], [Vector2(752, 520), 0.5],
	[Vector2(398, 178), 0.7], [Vector2(655, 206), 0.5], [Vector2(280, 535), 0.5], [Vector2(728, 385), 0.5],
	[Vector2(1262, 235), 0.5], [Vector2(1190, 535), 0.5], [Vector2(480, 150), 0.7], [Vector2(975, 336), 0.6],
]

var night := 1
var job := "kitchen"
var begin_outside := true ## Start at dusk outside the doors. The tests turn this off to start at the entrance.
var outside := false ## Still outside, with the building's inside hidden.
var _exterior: AlleyExterior
var below := false ## Down in the basement under the cellar hatch (night 7).
var _basement: AlleyCellar
var _outside_env: Environment
var _indoor_env: Environment
var _hidden: Array[Node3D] = []
var _entering := false ## The doors have been used: fading to the inside.
var _outdoor := 1.0 ## 0 to 1, how loud the crickets and wind are: full outside, fading out from the moment you go in.
@onready var world: AlleyWorld = $World
@onready var arcade: BarnArcade = $Arcade
@onready var dishes: BarnDishes = $Dishes
@onready var _camcorder: CamcorderLayer = $Camcorder ## The same tape look as the night.
## The pause menu is in the scene; main.gd wires it up before the view is in the tree, so no @onready here.
var pause_menu: PauseMenu:
	get:
		return $PauseMenu
var paused := false
var rng := RandomNumberGenerator.new()
var targets: Array[Dictionary] = [] ## What the job is made of; each has "at", "label", "done" and "node".
var carried: Dictionary = {} ## The plate or plush in your hand.
var bonus: Dictionary = {} ## The optional fifth plush, on the desk once the job is done.
var placed := 0 ## Plushes back on the counter.
var rack_top := 1.0 ## The height of the rails clean plates stand on.
var watcher: Node3D ## Sally, once she is behind the rack.
var _moth_shown := {} ## Cabinets he has already come for.
var _moth_visits := 0 ## Times he has come.
var _moth_due := false ## A glitched medal was earned: he is waiting for you to leave the cabinet.
var _moth: Node3D
var _moth_look := 0.0
var _static_left := 0.0
@onready var _static: ColorRect = $Static
var _dead := false ## Night 7: caught.
var _moth_store: Node3D ## Night 7: peeking out of the storage room.
var _sally_gone := false ## She has been and gone: she does not come back.
var _last_px := Vector2.ZERO
var crouched := false
var _dev_note := "" ## Dev keys (F2, F3): what they just switched, shown for a moment.
var _dev_note_left := 0.0
var _dev_panel := false ## F4: the dev key list.
var _dev_moth := 0 ## F6: 0 away, then the n-th of MOTH_STOPS.
var _dev_figures := false ## F7: every figure at every stop.

@onready var _hud: Control = $Hud
var _faces := {} ## mesh -> its triangles, for _hit().
var _meshes: Array[MeshInstance3D] = []
var _step := 0.0
var _last_floor := Vector3.ZERO ## The last spot the player stood on the ground inside, to go back to if wedged on top of something.
var _wiping := false
var stamina := 1.0 ## 0 to 1; running uses it.
var winded := false ## Ran dry: no running until some is back.


## The rooms whose lights are on in each day shift; every other light is out. An empty list leaves them all on.
const LIT_ROOMS := {
	1: ["kitchen", "maintenance", "hallway", "office", "lobby"],
	2: ["kitchen", "maintenance", "hallway", "office", "lobby"],
	3: ["lanes", "breakroom", "hallway", "office", "lobby"],
	4: ["arcade", "ricky", "breakroom", "hallway", "office", "lobby"],
	5: ["arcade", "ricky", "breakroom", "hallway", "office", "lobby"],
	7: ["lobby", "westhall", "counter", "arcade", "ricky", "breakroom", "hallway", "office"], ## Only the way through.
	6: [], ## Empty: no restriction, every light in the alley is on.
}


## The day shift is the scene; make one with this, not BarnDay.new().
static func create() -> BarnDay:
	return (load(SCENE_PATH) as PackedScene).instantiate()


func start(number: int) -> void:
	night = number
	job = JOBS[number]
	Log.info("Day shift %d begins, job: %s" % [night, job])


func _ready() -> void:
	world.day_rooms = LIT_ROOMS[night]
	world.set_night(false)
	for entry: Array in world.fig_groups: # Switched off, at home.
		entry[0].visible = entry[2] in ["STAGE", "PERCH", "KENNEL"]
		entry[4].visible = false
		if entry[2] == "STAGE":
			(entry[0] as AlleyStop).look_ahead() # By day they look out at the room, not into the cameras.
	for mi: MeshInstance3D in world.world.find_children("*", "MeshInstance3D", true, false):
		if not mi.name.begins_with("al_ceilcov"):
			_meshes.append(mi)
	rng.randomize()
	match job:
		"kitchen": _set_kitchen()
		"tables": _set_tables()
		"arcade": _set_arcade()
		"plushes": _set_plushes()
		"gauntlet": _set_gauntlet()
	arcade.finished.connect(func() -> void: # Whatever the medal, he comes after the first game on each cabinet.
		if not _moth_shown.has(arcade.kind):
			_moth_shown[arcade.kind] = true
			_moth_due = true)
	arcade.passed.connect(_on_passed)
	arcade.left.connect(_close_arcade)
	dishes.washed.connect(_on_washed)
	dishes.broke.connect(_on_broke)
	dishes.left.connect(_close_dishes)
	pause_menu.resumed.connect(_resume)
	world.player.position = AlleyWorld.at(ENTRANCE, 0.02)
	world.player.rotation.y = 0.0
	world.head.rotation.x = 0.0
	if begin_outside:
		_go_outside()
	_hang_note()
	_capture()


# --- Night 7: the way through ---------------------------------------------------------

## They are each home in a room, in the dark: only their eyes show.
func _set_gauntlet() -> void:
	ResourceLoader.load_threaded_request(BarnView.SCENE_PATH) # the scare is a cut to the night's own, so have it ready
	var homes := {"S4": "sally", "B5": "barnaby", "R2": "ricky", "H2": "hank"}
	for entry: Array in world.fig_groups:
		var here: bool = homes.has(entry[2]) and entry[1] == BarnView.LETTER[homes[entry[2]]]
		entry[0].visible = here
		entry[4].visible = false
		if not here:
			continue
		var stop := entry[0] as AlleyStop
		if entry[2] == "H2": # Sat in the middle of the lanes, facing down the room.
			stop.body.rotation.y = -PI / 2.0
			stop.look_ahead()
			_seat_hank.call_deferred(stop)
		elif entry[2] == "R2": # Stood up behind the counter, chest out, looking out across it.
			stop.body.reset_pose()
			AlleyPoses.apply(stop.body, "R", "proud")
			stop.body.position.y += -AlleyPoses.lowest(stop.body)
			var eyes := Vector3.ZERO
			for dot: Node3D in stop.body.eyes.get_children():
				eyes += dot.global_position / stop.body.eyes.get_child_count()
			AlleyPoses.stare(stop.body, "R", "proud", eyes + stop.body.global_basis.z * 6.0)
		else:
			stop.look_ahead()
		stop.body.set_dark(true)
	_moth_store = AlleyWorld.moth_model()
	world.add_child(_moth_store)
	_moth_store.position = AlleyWorld.at(MOTH_STORE, 0.0)
	var to := AlleyWorld.at(MOTH_STARES_AT) - _moth_store.position
	_moth_store.rotation.y = atan2(to.x, to.z)


## Puts Hank on the lane floor once the physics world knows where it is.
func _seat_hank(stop: AlleyStop) -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	var at := AlleyWorld.at(HANK_LANE, 0.0)
	var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 3.0, at + Vector3.DOWN * 2.0)
	ray.collision_mask = 1
	var hit := world.get_world_3d().direct_space_state.intersect_ray(ray)
	var floor_y: float = hit["position"].y if not hit.is_empty() else 0.0
	stop.body.position = Vector3(at.x, floor_y, at.z)
	stop.body.position.y += floor_y - AlleyPoses.lowest(stop.body)


## Stepping into any of their rooms.
func _check_rooms() -> void:
	var px := Vector2(world.player.position.x / AlleyWorld.S + 584.0, world.player.position.z / AlleyWorld.S + 307.0)
	for entry: Array in DEATH_ROOMS:
		if (entry[0] as Rect2).has_point(px):
			_dead = true
			world.player.velocity = Vector3.ZERO
			Log.info("Day shift %d: %s got you" % [night, entry[1]])
			killed.emit(entry[1], world.player.position, world.player.rotation.y, world.head.rotation.x)
			return


# --- Outside, then through the doors -----------------------------------------------

## Dusk outside the front doors: the building's inside is hidden and the sky and fog are swapped for the outside's.
func _go_outside() -> void:
	outside = true
	_exterior = (load(EXTERIOR_SCENE) as PackedScene).instantiate()
	_exterior.own_environment = false
	_exterior.hero_camera = false
	_exterior.colliders = true
	_exterior.dusk = true
	_exterior.storm = night >= AlleyExterior.LIGHTS_OUT_NIGHT # night 7 is dark and rainy
	_exterior.night = night # the car park lights go out one by one as the nights pass
	_exterior.wilt = clampf(float(night - 1) / 5.0, 0.0, 1.0) # flowers by the building, a bit more wilted every night
	_exterior.position = AlleyWorld.at(EXTERIOR_AT)
	world.add_child(_exterior)
	for c: Node in world.get_children():
		if c is Node3D and c != world.player and c != _exterior and (c as Node3D).visible:
			(c as Node3D).visible = false
			c.process_mode = Node.PROCESS_MODE_DISABLED # nothing inside ticks while it is out of sight
			_hidden.append(c)
	var we: WorldEnvironment = world.get_node("WorldEnvironment")
	_indoor_env = we.environment
	we.environment = _exterior.make_environment()
	world.player.position = _exterior.to_global(OUTSIDE_START)
	world.player.rotation.y = 0.0
	world.player.velocity = Vector3.ZERO


## E on the doors: a fade to black, the inside, a fade back.
func _enter() -> void:
	_entering = true
	Sfx.play("door_open", 0.0, -4.0)
	var fade := ColorRect.new()
	fade.color = Color(0, 0, 0, 0)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fade)
	var tween := create_tween()
	tween.tween_property(fade, "color:a", 1.0, FADE_SEC)
	tween.tween_callback(_go_inside)
	tween.tween_property(fade, "color:a", 0.0, FADE_SEC)
	tween.tween_callback(func() -> void:
		fade.queue_free()
		_entering = false)


func _go_inside() -> void:
	if not outside:
		return
	outside = false
	var we: WorldEnvironment = world.get_node("WorldEnvironment")
	we.environment = _indoor_env
	_exterior.get_parent().remove_child(_exterior)
	_exterior.free()
	_exterior = null
	for c: Node3D in _hidden:
		c.visible = true
		c.process_mode = Node.PROCESS_MODE_INHERIT
	_hidden.clear()
	world.player.position = AlleyWorld.at(ENTRANCE, 0.02)
	world.player.rotation.y = 0.0
	world.player.velocity = Vector3.ZERO
	world.head.rotation.x = 0.0
	Log.info("Day shift %d: through the front doors" % night)


# --- Night 7: down the cellar hatch ------------------------------------------------

## A fade to black, `then` while it is black, a fade back.
func _fade_through(then: Callable) -> void:
	_entering = true
	var fade := ColorRect.new()
	fade.color = Color(0, 0, 0, 0)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fade)
	var tween := create_tween()
	tween.tween_property(fade, "color:a", 1.0, FADE_SEC)
	tween.tween_callback(then)
	tween.tween_property(fade, "color:a", 0.0, FADE_SEC)
	tween.tween_callback(func() -> void:
		fade.queue_free()
		_entering = false)


func _descend() -> void:
	Sfx.play("door_open", 0.0, -4.0)
	_fade_through(_go_below)


## The basement is built far under the outside, so nothing of either can be seen or walked into from the other.
func _go_below() -> void:
	if below or _exterior == null:
		return
	below = true
	_basement = AlleyCellar.new()
	_basement.position = _exterior.global_position + Vector3(0.0, -60.0, 0.0)
	world.add_child(_basement)
	_exterior.visible = false
	_exterior.process_mode = Node.PROCESS_MODE_DISABLED
	var we: WorldEnvironment = world.get_node("WorldEnvironment")
	_outside_env = we.environment
	we.environment = _basement.make_environment()
	world.player.position = _basement.to_global(AlleyCellar.ENTRY)
	world.player.rotation.y = -PI / 2.0 # facing east, into the room
	world.player.velocity = Vector3.ZERO
	world.head.rotation.x = 0.0
	Log.info("Day shift %d: down the cellar hatch" % night)


func _ascend() -> void:
	Sfx.play("door_open", 0.0, -4.0)
	_fade_through(_leave_below)


func _leave_below() -> void:
	if not below:
		return
	below = false
	var we: WorldEnvironment = world.get_node("WorldEnvironment")
	we.environment = _outside_env
	_basement.get_parent().remove_child(_basement)
	_basement.free()
	_basement = null
	_exterior.visible = true
	_exterior.process_mode = Node.PROCESS_MODE_INHERIT
	world.player.position = _exterior.to_global(AlleyExterior.CELLAR_AT + Vector3(3.6, 0.05, 0.0))
	world.player.rotation.y = PI / 2.0 # facing west, back at the hatch
	world.player.velocity = Vector3.ZERO
	world.head.rotation.x = 0.0
	Log.info("Day shift %d: back up from the cellar" % night)


func _take_tape() -> void:
	_basement.take_tape()
	Sfx.play("done", 0.0, -6.0)
	Log.info("Day shift %d: took the second tape" % night)
	tape_found.emit()


# --- Setting the job out ------------------------------------------------------

## A yellow sticky note from Will, listing what this day shift asks of you. Outside (the normal start) it is taped to the
## wall beside the front doors, facing the car park; with the tests' start at the entrance, it is on the entrance glass.
func _hang_note() -> void:
	if not NOTES.has(night):
		return
	var note: Node3D = STICKY_NOTE.instantiate()
	(note.get_node("Text") as Label3D).text = NOTES[night] + "\n\n- Will"
	if night >= AlleyExterior.LIGHTS_OUT_NIGHT:
		_soak(note) # the storm has been at it all day
	if outside and _exterior != null:
		note.transform = Transform3D(Basis.from_euler(Vector3(0.0, 0.0, 0.05)) * Basis.from_scale(Vector3.ONE * 1.7),
				Vector3(AlleyExterior.BAY_X + 3.0, 2.15, AlleyExterior.BAY_FRONT + 0.12))
		_exterior.add_child(note)
		return
	note.position = AlleyWorld.at(NOTE_AT, 1.6) # Faces west, toward the entrance; hung a little crooked.
	world.world.add_child(note)


## Night 7's note, after a day of rain: the paper sodden and shiny, the ink run down the page in streaks and blots until
## nothing on it can be read.
func _soak(note: Node3D) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var paper := note.get_node("Paper") as MeshInstance3D
	var wet := (paper.material_override as StandardMaterial3D).duplicate() as StandardMaterial3D
	wet.albedo_color = Color(0.62, 0.56, 0.3)
	wet.roughness = 0.12 # wet paper shines
	paper.material_override = wet
	var text := note.get_node("Text") as Label3D
	var ink := Color(0.06, 0.07, 0.18)
	text.modulate = Color(ink, 0.35)
	for i in 12: # the writing dragged down and sideways by the water, a little more with each copy
		var copy := text.duplicate() as Label3D
		copy.modulate = Color(ink, 0.2)
		copy.position += Vector3(rng.randf_range(-0.006, 0.006) * float(i) / 2.0, -0.0095 * float(i) - 0.003, 0.0003 * float(i))
		note.add_child(copy)


## The first thing a line from a to b runs into, as a fraction of the way (2 for nothing). It reads the models
## themselves: the walls' stand-in collision shapes would hold things up in mid-air.
func _hit(from: Vector3, to: Vector3, meshes: Array[MeshInstance3D] = []) -> float:
	var best := 2.0
	for mi: MeshInstance3D in (_meshes if meshes.is_empty() else meshes):
		var into := mi.global_transform.affine_inverse()
		var a := into * from
		var b := into * to
		if not mi.mesh.get_aabb().grow(0.01).intersects_segment(a, b):
			continue
		if not _faces.has(mi.mesh):
			_faces[mi.mesh] = mi.mesh.get_faces()
		var faces: PackedVector3Array = _faces[mi.mesh]
		for i in range(0, faces.size(), 3):
			var hit: Variant = Geometry3D.segment_intersects_triangle(a, b, faces[i], faces[i + 1], faces[i + 2])
			if hit != null:
				best = minf(best, a.distance_to(hit) / a.distance_to(b))
	return best


## The height of whatever is under a point, looking down from `from_y`.
func surface(x: float, z: float, from_y: float, meshes: Array[MeshInstance3D] = []) -> float:
	var t := _hit(Vector3(x, from_y, z), Vector3(x, -0.3, z), meshes)
	return lerpf(from_y, -0.3, t) if t <= 1.0 else 0.0


func _target(node: Node3D, at: Vector3, label: String, extra := {}) -> Dictionary:
	var out := {"node": node, "at": at, "label": label, "done": false, "wide": 0.2}
	out.merge(extra, true)
	targets.append(out)
	return out


func _piece(parent: Node3D, mesh: Mesh, color: Color, at: Vector3, turn := Vector3.ZERO, metal := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 0.75 - metal * 0.35
	paint.metallic = metal
	mi.material_override = paint
	mi.position = at
	mi.rotation_degrees = turn
	parent.add_child(mi)
	return mi


func _round(top: float, bottom: float, height: float) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = height
	mesh.radial_segments = 14
	mesh.rings = 1
	return mesh


func _block(x: float, y: float, z: float) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = Vector3(x, y, z)
	return mesh


## A dinner plate, with its underside at its own origin; the food is named "dirt".
func _plate() -> Node3D:
	var n: Node3D = PLATE.instantiate()
	for sauce: String in ["dirt5", "dirt6", "dirt7"]:
		n.get_node(sauce).rotation.y = rng.randf() * TAU
	n.get_node("dirt_crust").rotation_degrees = Vector3(0, rng.randf_range(0.0, 180.0), 0)
	return n


## A wire cradle on a drip tray, standing on the counter, that holds ten plates on edge.
func _build_rack() -> void:
	var rack: Node3D = DISH_RACK.instantiate() # Along the counter.
	rack.name = "dish_rack"
	var p := AlleyWorld.at(RACK_AT)
	p.y = surface(p.x, p.z, 1.5)
	rack_top = p.y + 0.056
	rack.position = p
	add_child(rack)


## Where the n-th clean plate stands (the middle of its underside): its rim on the two rails, tipped to the right.
func rack_slot(n: int) -> Vector3:
	var p := AlleyWorld.at(RACK_AT)
	var rest := Vector3(p.x, rack_top, p.z - 0.339 + n * 0.078) # Between two dividers.
	var rim := rest + Vector3(0, cos(PLATE_LEAN), -sin(PLATE_LEAN)) * 0.104 # 0.104 up the plate from the rails.
	return rim - Vector3(0, sin(PLATE_LEAN), cos(PLATE_LEAN)) * 0.018


## Sally, come to stand behind the rack, hands on the counter, watching you.
func _show_sally() -> void:
	for entry: Array in world.fig_groups: # She is not on the stage any more.
		if entry[1] == "S":
			entry[0].visible = false
	watcher = AlleyCast.figure("S")
	world.add_child(watcher)
	AlleyPoses.apply(watcher, "S", SALLY_POSE)
	var p := AlleyWorld.at(RACK_AT) + Vector3(-SALLY_BACK, 0, 0)
	watcher.position = p
	watcher.rotation.y = PI / 2.0 # Facing into the kitchen.
	watcher.position.y += surface(p.x, p.z, 0.8) - AlleyPoses.lowest(watcher)
	BarnScare.free_eyes(watcher, "sally") # Her head stays square on; only her eyes turn.
	_last_px = _player_px()
	_watch()


func _player_px() -> Vector2:
	var at_ := world.player.global_position
	return Vector2(at_.x / AlleyWorld.S + 584.0, at_.z / AlleyWorld.S + 307.0)


## Her eyes follow you; her head and body look straight ahead. Cross a red line and she is back on the stage.
func _watch() -> void:
	BarnScare._gaze(watcher, world.head.global_position)
	var now := _player_px()
	for line: Array in SALLY_LINES:
		for i in line.size() - 1:
			if Geometry2D.segment_intersects_segment(_last_px, now, line[i], line[i + 1]) != null:
				_send_sally_home()
				return
	_last_px = now


func _send_sally_home() -> void:
	watcher.queue_free()
	watcher = null
	_sally_gone = true
	for entry: Array in world.fig_groups:
		if entry[1] == "S" and entry[2] == "STAGE":
			entry[0].visible = true


func _set_kitchen() -> void:
	_build_rack()
	for s in STACKS.size():
		var p := AlleyWorld.at(STACKS[s][0])
		p.y = surface(p.x, p.z, 1.45)
		for level in int(STACKS[s][1]):
			var node := _plate()
			node.position = p + Vector3(rng.randf_range(-0.008, 0.008), level * 0.024, rng.randf_range(-0.008, 0.008))
			node.rotation.y = rng.randf() * TAU
			add_child(node)
			_target(node, node.position + Vector3(0, 0.02, 0), "a dirty plate",
					{"stack": s, "level": level, "washed": false})


## Whether another plate still lies on this one.
func _buried(t: Dictionary) -> bool:
	return targets.any(func(o: Dictionary) -> bool:
		return not o["done"] and o["stack"] == t["stack"] and o["level"] > t["level"])


func _set_tables() -> void:
	var number := 0
	for name_: String in TABLES:
		var mi: MeshInstance3D = world.world.find_child(name_, true, false)
		var box: AABB = mi.global_transform * mi.get_aabb()
		var mid := box.get_center()
		var diner := name_.begins_with("al_dinertable")
		var holder := Node3D.new()
		add_child(holder)
		var only: Array[MeshInstance3D] = [mi]
		var top := 0.0
		for i in 7:
			var out := (0.3 if diner else 0.14) * rng.randf_range(0.75, 1.1)
			var round_ := i * TAU / 7.0 + rng.randf() * 0.5
			var x := mid.x + cos(round_) * out
			var z := mid.z + sin(round_) * out
			var y := surface(x, z, box.end.y + 0.1, only)
			if y < 0.4:
				continue # Past the edge.
			top = maxf(top, y)
			var color: Color = [Color(0.2, 0.09, 0.02), Color(0.55, 0.03, 0.02), Color(0.75, 0.5, 0.05)][i % 3]
			var size := rng.randf_range(0.035, 0.075) * (1.0 if diner else 0.7)
			var spill := _piece(holder, _round(size, size, 0.004), color, Vector3(x, y + 0.002, z))
			spill.scale = Vector3(1.0, 1.0, rng.randf_range(0.5, 0.9))
			spill.rotation.y = rng.randf() * TAU
			for k in 3: # Crumbs round it.
				var cx := x + rng.randf_range(-0.07, 0.07)
				var cz := z + rng.randf_range(-0.07, 0.07)
				var cy := surface(cx, cz, box.end.y + 0.1, only)
				if cy > 0.4:
					_piece(holder, _block(0.012, 0.008, 0.01), Color(0.8, 0.62, 0.3), Vector3(cx, cy + 0.004, cz))
		number += 1
		var litter: Node3D = world.world.find_child(name_.replace("dinertable", "tablelitter"), true, false) if diner else null
		var at := Vector3(mid.x, top if top > 0.0 else box.end.y, mid.z)
		_target(holder, at, "table %d" % number, {"progress": 0.0, "litter": litter, "wide": 0.4})


func _set_arcade() -> void:
	for name_: String in CABINETS[night]:
		var mi: MeshInstance3D = world.world.find_child(name_, true, false)
		var mid: Vector3 = (mi.global_transform * mi.get_aabb()).get_center()
		var front := Vector3(mid.x + 0.4, 1.2, mid.z) if name_.begins_with("al_cab_w") else Vector3(mid.x, 1.2, mid.z + 0.4)
		var game: String = CABINETS[night][name_]
		_target(mi, front, BarnArcade.TITLES[game], {"game": game, "wide": 0.45})


func _plush(file: String) -> Node3D:
	var n: Node3D = load("res://assets/alley/plush/%s.glb" % file).instantiate()
	return n


func _set_plushes() -> void:
	for i in SLOTS.size():
		_podium(AlleyWorld.at(SLOTS[i], COUNTER_TOP), i == SLOTS.size() - 1)
	for spot: Array in PLUSHES:
		var node := _plush(spot[0])
		var p := AlleyWorld.at(spot[1])
		p.y = surface(p.x, p.z, spot[2])
		node.position = p
		node.rotation.y = -0.9 if spot[0] == "hank" else rng.randf_range(-0.5, 0.5) # Hank looks out of his house.
		add_child(node)
		_target(node, p + Vector3(0, 0.14, 0), "a plush", {"wide": 0.25})


## A small stepped wooden stand with a brass plaque on its east face, standing on the counter glass.
## The last one, for the fifth plush, is rotten: dark and split, its top slipped, chunks and splinters fallen round it.
func _podium(at: Vector3, ruined := false) -> void:
	var holder: Node3D = (PODIUM_RUINED if ruined else PODIUM).instantiate()
	holder.position = at
	add_child(holder)


## Once every plush is back, the fifth turns up on the desk. It is left alone unless you want to carry it over too.
func _show_bonus() -> void:
	if not bonus.is_empty() or job != "plushes":
		return
	var node := _plush("mothman")
	var p := AlleyWorld.at(MOTH_AT[0])
	p.y = surface(p.x, p.z, MOTH_AT[1])
	node.position = p
	node.rotation.y = PI / 2.0 + 0.35 # Turned to face whoever sits down.
	add_child(node)
	bonus = {"node": node, "at": p + Vector3(0, 0.15, 0), "label": "a plush", "done": false, "wide": 0.25}


## The plush on the counter, if you are looking at the counter with one in your hand.
func _counter_slot() -> Vector3:
	return AlleyWorld.at(SLOTS[mini(placed, SLOTS.size() - 1)], COUNTER_TOP + PODIUM_H)


# --- Doing it -----------------------------------------------------------------

func left() -> int:
	return targets.filter(func(t: Dictionary) -> bool: return not t["done"]).size()


func done() -> bool:
	return left() == 0


func playing() -> bool:
	return not paused and not _dead and not _entering and not arcade.visible and not dishes.visible


## Whether you could put a hand on a point: near enough, looked at, and nothing in the way.
func _can_reach(at: Vector3, wide: float, solid := true) -> bool:
	var eye := world.head.global_position
	var to := at - eye
	var far := to.length()
	if far > REACH + wide:
		return false
	if (-world.head.global_basis.z).angle_to(to) > atan(wide / far) + 0.12:
		return false
	if not solid:
		return true
	return _hit(eye, at) > (far - 0.12 - wide * 0.6) / far


## What E would act on now: a target, {"station": name}, {"chair": true}, {"door": true} or nothing.
func focus() -> Dictionary:
	if below:
		return {"tape": true} if not _basement.tape_taken and _can_reach(_basement.tape_point(), 0.7, false) else {}
	if outside:
		if night >= AlleyExterior.LIGHTS_OUT_NIGHT and _can_reach(_exterior.cellar_point(), CELLAR_WIDE, false):
			return {"cellar": true}
		return {"door": true} if _can_reach(_exterior.door_point(), DOOR_WIDE, false) else {}
	if not carried.is_empty():
		if job == "plushes":
			return {"station": "counter"} if _can_reach(_counter_slot(), 0.9, false) else {}
		for key: String in STATIONS:
			var at := AlleyWorld.at(STATIONS[key][1], STATIONS[key][2])
			if _can_reach(at, 0.6, false):
				return {"station": key}
		return {}
	if done():
		if not bonus.is_empty() and not bonus["done"] and _can_reach(bonus["at"], bonus["wide"]):
			return bonus
		var flat := Vector2(world.player.position.x, world.player.position.z)
		var chair := AlleyWorld.at(AlleyWorld.START)
		return {"chair": true} if flat.distance_to(Vector2(chair.x, chair.z)) < CHAIR_REACH else {}
	var best := {}
	var nearest := TAU
	for t: Dictionary in targets:
		if t["done"] or (job == "kitchen" and _buried(t)) or not _can_reach(t["at"], t["wide"]):
			continue
		var off := (-world.head.global_basis.z).angle_to(t["at"] - world.head.global_position)
		if off < nearest:
			nearest = off
			best = t
	return best


## E pressed.
func use() -> void:
	if not playing():
		return
	var what := focus()
	if what.is_empty():
		return
	if what.has("door"):
		_enter()
		return
	if what.has("cellar"):
		_descend()
		return
	if what.has("tape"):
		_take_tape()
		return
	if what.has("chair"):
		Log.info("Day shift %d done (%s), sitting down for the night" % [night, job])
		finished.emit()
		return
	match job:
		"kitchen":
			if what.has("station"):
				_put_down(what["station"])
			else:
				carried = what
				var node: Node3D = what["node"]
				remove_child(node)
				world.head.add_child(node)
				node.position = Vector3(0.22, -0.3, -0.56)
				node.rotation = Vector3(0.75, 0.0, 0.0)
				Sfx.play("pickup", 0.0, -10.0)
		"arcade":
			arcade.start(what["game"], ARCADE_ZOOM + 0.2)
			arcade.visible = true
			_lean_to_cabinet(what["node"])
		"plushes":
			if what.has("station"):
				_put_plush()
			else:
				_pick_up_plush(what)


func _pick_up_plush(t: Dictionary) -> void:
	carried = t
	var node: Node3D = t["node"]
	remove_child(node)
	world.head.add_child(node)
	node.position = Vector3(0.2, -0.34, -0.5)
	node.rotation = Vector3(0.15, -PI / 2.0 - 0.3, 0.0) # Its face to you.
	Sfx.play("pickup", 0.0, -8.0)


func _put_plush() -> void:
	var node: Node3D = carried["node"]
	world.head.remove_child(node)
	add_child(node)
	node.position = _counter_slot()
	node.rotation = Vector3(0, rng.randf_range(-0.25, 0.25), 0) # Facing the customers, east.
	placed += 1
	var was_bonus: bool = not bonus.is_empty() and carried["node"] == bonus["node"]
	carried["done"] = true
	if not was_bonus:
		_finish(carried)
		if done():
			_show_bonus()
	carried = {}
	Sfx.play("place", 0.0, -8.0)


## E at the sink washes the plate you hold; E at the rack stands a clean one in it.
func _put_down(station: String) -> void:
	if station == "sink" and not carried["washed"]:
		dishes.rng.seed = rng.randi()
		dishes.start(targets.size() - left() + 1)
		dishes.visible = true
		Settings.free_mouse()
		if DisplayServer.get_name() != "headless":
			Input.mouse_mode = Input.MOUSE_MODE_HIDDEN # The sponge is the pointer.
	elif station == "rack" and carried["washed"]:
		var node: Node3D = carried["node"]
		var slot := targets.size() - left()
		world.head.remove_child(node)
		add_child(node)
		node.rotation = Vector3(PI / 2.0 - PLATE_LEAN, 0, 0)
		node.position = rack_slot(slot)
		_finish(carried)
		carried = {}
		Sfx.play("place", 0.0, -8.0)


func _on_washed() -> void:
	Log.debug("Day shift: plate washed")
	carried["washed"] = true
	carried["label"] = "a clean plate"
	for mi: MeshInstance3D in carried["node"].get_children():
		if mi.name.begins_with("dirt"):
			mi.visible = false
	if watcher == null and not _sally_gone and targets.filter(func(t: Dictionary) -> bool: return t["washed"]).size() == SALLY_AFTER:
		_show_sally()


## Out of time: the plate smashes. It is still the plate to stand in the rack, but now in pieces.
func _on_broke() -> void:
	Log.info("Day shift: a plate was dropped (time ran out)")
	carried["washed"] = true
	carried["broken"] = true
	carried["label"] = "a broken plate"
	_break_plate(carried["node"])
	if watcher == null and not _sally_gone and targets.filter(func(t: Dictionary) -> bool: return t["washed"]).size() == SALLY_AFTER:
		_show_sally()


## Swaps the whole plate for four shards with gaps between them (one lying skewed), underside at the node's origin.
func _break_plate(node: Node3D) -> void:
	for mi: Node in node.get_children():
		mi.visible = false
	var cuts := [0.3, 1.75, 3.2, 4.45]
	for i in cuts.size():
		var a0: float = cuts[i]
		var a1: float = cuts[(i + 1) % cuts.size()]
		if a1 <= a0:
			a1 += TAU
		var mid := (a0 + a1) / 2.0
		var shard := MeshInstance3D.new()
		shard.name = "shard%d" % i
		shard.mesh = _shard_mesh(a0, a1)
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(0.86, 0.85, 0.8)
		paint.roughness = 0.4
		paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		shard.material_override = paint
		shard.position = Vector3(cos(mid), 0, -sin(mid)) * 0.022
		if i == 1: # One piece has slumped over against its neighbour.
			shard.rotation_degrees = Vector3(0, 0, 0)
			shard.rotate(Vector3(cos(mid + PI / 2.0), 0, -sin(mid + PI / 2.0)), deg_to_rad(16.0))
			shard.position += Vector3(0, 0.004, 0)
		if i == 3: # And another has tipped the other way.
			shard.rotate(Vector3(cos(mid + PI / 2.0), 0, -sin(mid + PI / 2.0)), deg_to_rad(-10.0))
			shard.position += Vector3(0, 0.003, 0)
		node.add_child(shard)


## A wedge of the plate between two angles (about its up axis): the top and underside discs, the rim and both cut faces.
func _shard_mesh(a0: float, a1: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := 8
	var top := Vector3(0, 0.018, 0)
	var low := Vector3.ZERO
	for k in steps:
		var b0 := a0 + (a1 - a0) * k / steps
		var b1 := a0 + (a1 - a0) * (k + 1) / steps
		var t0 := Vector3(cos(b0) * 0.12, 0.018, -sin(b0) * 0.12)
		var t1 := Vector3(cos(b1) * 0.12, 0.018, -sin(b1) * 0.12)
		var l0 := Vector3(cos(b0) * 0.08, 0, -sin(b0) * 0.08)
		var l1 := Vector3(cos(b1) * 0.08, 0, -sin(b1) * 0.08)
		for v: Vector3 in [top, t1, t0, low, l0, l1, t0, t1, l1, t0, l1, l0]:
			st.add_vertex(v)
	for edge: float in [a0, a1]:
		var t := Vector3(cos(edge) * 0.12, 0.018, -sin(edge) * 0.12)
		var l := Vector3(cos(edge) * 0.08, 0, -sin(edge) * 0.08)
		for v: Vector3 in [top, low, l, top, l, t]:
			st.add_vertex(v)
	st.generate_normals()
	return st.commit()


func _close_dishes() -> void:
	dishes.visible = false
	_capture()


func _finish(t: Dictionary) -> void:
	t["done"] = true
	Log.debug("Day shift %d (%s): task done" % [night, job])
	if done():
		Sfx.play("done", 0.0, -6.0)


## E held: tables take a while to wipe.
func wipe(delta: float, held: bool) -> void:
	var was := _wiping
	_wiping = false
	if job != "tables" or not held or not playing():
		return
	var t := focus()
	if t.is_empty() or t.has("chair"):
		return
	_wiping = true
	if not was or fmod(t["progress"], 0.7) < delta / WIPE_SEC:
		Sfx.play("pages", 0.0, -14.0)
	t["progress"] += delta / WIPE_SEC
	for spill: MeshInstance3D in t["node"].get_children():
		spill.transparency = clampf(t["progress"], 0.0, 1.0)
	if t["progress"] >= 1.0:
		t["node"].visible = false
		if t["litter"] != null:
			t["litter"].visible = false
		_finish(t)


func _on_passed() -> void:
	Log.info("Day shift %d: cabinet %s tested" % [night, arcade.kind])
	for t: Dictionary in targets:
		if t.get("game", "") == arcade.kind and not t["done"]:
			_finish(t)


## The cabinet's glass, the game on it, and a camera that leans in to it.
const ARCADE_ZOOM := 0.8
var _glass: MeshInstance3D
var _lean: Camera3D


func _lean_to_cabinet(cab: Node3D) -> void:
	_drop_glass()
	var box: AABB = cab.global_transform * (cab as MeshInstance3D).get_aabb()
	var west := cab.name.begins_with("al_cab_w")
	var fwd := Vector3.RIGHT if west else Vector3.BACK # towards the player
	var right := Vector3.FORWARD if west else Vector3.RIGHT # the player's right, facing the glass
	var mid := box.get_center()
	var back := (box.position.x if west else box.position.z)
	var half_w := 0.286
	var corners := []
	for e: Array in [[1.05, 0.5488, -1.0], [1.05, 0.5488, 1.0], [1.47, 0.4622, 1.0], [1.47, 0.4622, -1.0]]:
		var depth: float = back + float(e[1]) + 0.004
		var lateral := right * half_w * float(e[2])
		var p := Vector3(mid.x, box.position.y + float(e[0]), mid.z) + lateral
		if west:
			p.x = depth
		else:
			p.z = depth
		corners.append(p)
	var mesh := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array(corners)
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_texture = arcade.picture()
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	_glass = MeshInstance3D.new()
	_glass.mesh = mesh
	_glass.material_override = paint
	_glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(_glass)
	var centre: Vector3 = (corners[0] + corners[2]) * 0.5
	var up: Vector3 = ((corners[2] + corners[3]) - (corners[0] + corners[1])).normalized()
	var out: Vector3 = (corners[1] - corners[0]).cross(corners[3] - corners[0]).normalized()
	if out.dot(fwd) < 0.0:
		out = -out
	var eye := get_viewport().get_camera_3d()
	_lean = Camera3D.new()
	world.add_child(_lean)
	_lean.global_transform = eye.global_transform
	_lean.fov = eye.fov
	_lean.near = 0.03
	_lean.make_current()
	var end := Transform3D(Basis.IDENTITY, centre + out * 0.55).looking_at(centre, up)
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(_lean, "global_transform", end, ARCADE_ZOOM)
	tw.tween_property(_lean, "fov", 55.0, ARCADE_ZOOM)


func _drop_glass() -> void:
	if _glass != null:
		_glass.queue_free()
		_glass = null
	if _lean != null:
		world.head.make_current()
		_lean.queue_free()
		_lean = null


func _close_arcade() -> void:
	arcade.visible = false
	_drop_glass()
	if _moth_due and _moth == null:
		_moth_due = false
		_moth = AlleyWorld.moth_model()
		world.add_child(_moth)
		_moth_visits += 1
		var closer: float = MOTH_STOPS[mini(_moth_visits, MOTH_STOPS.size()) - 1]
		if _moth_visits >= 2: # From the second medal on, the next three hallway lights die and he comes nearer.
			AlleyLights.snuff_next(world.lamps, world, "ricky", MOTH_DARKENED)
		_moth.position = AlleyWorld.at(Vector2(closer, MOTH_HALL_AT.y), 0.0)
		_moth.rotation.y = -PI / 2.0 # Looking west, down the hallway.
		_moth_look = 0.0


## Picks up at full static when he vanishes and fades out over the rest, with no dip in between.
func _static_alpha() -> float:
	return _static_left / MOTH_STATIC_SEC


## Meeting his eyes for half a second makes him vanish, and the screen fills with static that fades.
func _tick_moth(delta: float) -> void:
	if _static_left > 0.0:
		_static_left = maxf(_static_left - delta, 0.0)
		_static.modulate.a = _static_alpha()
		_static.visible = _static_left > 0.0
	if _moth == null:
		return
	# Any part of him on screen and unblocked counts; the static swells while he is, and drains once he is not.
	var from := world.head.global_position
	var seen := false
	for up: float in [MOTH_EYES, MOTH_EYES * 0.5, 0.3]:
		var spot := _moth.global_position + Vector3(0, up, 0)
		if not world.head.is_position_in_frustum(spot):
			continue
		var ray := PhysicsRayQueryParameters3D.create(from, spot)
		ray.exclude = [world.player.get_rid()]
		ray.collision_mask = 1 # Not the walls around the furniture.
		if world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
			seen = true
			break
	_moth_look = _moth_look + delta if seen else maxf(_moth_look - delta * MOTH_DRAIN, 0.0)
	if _static_left <= 0.0:
		_static.modulate.a = clampf((_moth_look - MOTH_STATIC_DELAY) / (MOTH_STARE_SEC - MOTH_STATIC_DELAY), 0.0, 1.0)
		_static.visible = _static.modulate.a > 0.0
	if _moth_look >= MOTH_STARE_SEC:
		_moth.queue_free()
		_moth = null
		_static_left = MOTH_STATIC_SEC
		_static.modulate.a = 1.0
		_static.visible = true
		Sfx.play("cam_switch", 0.0, -4.0)


func pause() -> void:
	if paused:
		return
	paused = true
	Sfx.hold(true)
	Settings.free_mouse()
	pause_menu.sheet = sheet()
	pause_menu.show_menu()


## Controls and today's job, for the paper in the pause menu.
func sheet() -> Array[String]:
	var out: Array[String] = ["Day shift", "Mouse: look around", "WASD: walk, Shift: run, C: duck",
			"E: use (hold to wipe)", "Esc: pause, or step away from a game"]
	out.append_array(HOW[job])
	if job == "arcade":
		for game: String in CABINETS[night].values():
			out.append(GAME_KEYS[game])
	return out


func _resume() -> void:
	paused = false
	Sfx.hold(false)
	_capture()
	if dishes.visible and DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN


func _capture() -> void:
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _exit_tree() -> void:
	Sfx.hold(false)


## Turns you to look straight at a point (for the tests and the pictures).
func face(at: Vector3) -> void:
	var to := at - world.head.global_position
	world.player.rotation.y = atan2(-to.x, -to.z)
	world.head.rotation.x = atan2(to.y, Vector2(to.x, to.z).length())


func _input(event: InputEvent) -> void:
	if pause_menu.visible:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var key: Key = event.physical_keycode
		if key == KEY_ESCAPE:
			get_viewport().set_input_as_handled() # Or the pause menu would take the same press and close again.
			if arcade.visible:
				_close_arcade()
			elif dishes.visible:
				_close_dishes()
			else:
				pause()
		elif key == KEY_F2:
			_dev_look_test()
		elif key == KEY_F3:
			_dev_normal_test()
		elif key == KEY_F4:
			_dev_panel = not _dev_panel
		elif key == KEY_F5:
			_dev_lights()
		elif key == KEY_F6:
			_dev_moth_cycle()
		elif key == KEY_F7:
			_dev_all_figures()
		elif key == KEY_E:
			use()
		elif key == KEY_C and playing():
			crouched = not crouched
	elif event is InputEventMouseButton and event.pressed and playing() and not Settings.mouse_captured():
		_capture()
	elif event is InputEventMouseMotion and playing() and Settings.mouse_captured():
		var speed := 0.0025 * Settings.sensitivity
		world.player.rotate_y(-event.relative.x * speed)
		world.head.rotation.x = clampf(world.head.rotation.x - event.relative.y * speed, -1.45, 1.45)


func _physics_process(delta: float) -> void:
	if paused:
		return
	var player := world.player
	if job == "gauntlet" and not outside and not _dead and playing():
		_check_rooms()
	var dir := Vector2.ZERO
	if playing():
		dir.x = float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
		dir.y = float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))
	var running := Input.is_physical_key_pressed(KEY_SHIFT) and not crouched and not winded and dir != Vector2.ZERO
	_breathe(delta, running)
	var speed := RUN if running else WALK * (0.55 if crouched else 1.0)
	var move := player.transform.basis * Vector3(dir.x, 0, dir.y).normalized() * speed
	player.velocity.x = move.x
	player.velocity.z = move.z
	if not player.is_on_floor():
		player.velocity.y -= 9.8 * delta
	var ahead := Vector3(move.x, 0, move.z) * delta
	if player.is_on_floor() and ahead != Vector3.ZERO and _stepped_up(player, ahead):
		player.position.y += STEP
	player.move_and_slide()
	_keep_off_furniture(player)
	world.head.position.y = move_toward(world.head.position.y, CROUCHED if crouched else AlleyWorld.EYE, delta * 4.0)
	if dir != Vector2.ZERO and player.is_on_floor():
		_step -= delta * speed
		if _step <= 0.0:
			_step = 1.5
			Sfx.play("footstep", 0.0, -17.0)
	wipe(delta, Input.is_physical_key_pressed(KEY_E))


## Furniture is walled in so that nobody can climb it, but a capsule jammed into a corner can still be squeezed
## upward. Nothing in the building needs the player more than a step above the floor, so go back to where they last stood.
func _keep_off_furniture(player: CharacterBody3D) -> void:
	if _exterior != null:
		return
	if player.is_on_floor() and player.position.y < 0.3:
		_last_floor = player.position
	elif player.position.y > 0.55 and _last_floor != Vector3.ZERO:
		player.position = _last_floor
		player.velocity = Vector3.ZERO


## Whether a low step (a lane, a gutter) is what stops the player: something upright is ahead, and there is room
## for the body to carry on once lifted by STEP. Resting on the floor itself must not count as being blocked, or
## the player is lifted every frame and can slip over the lip of furniture.
func _stepped_up(player: CharacterBody3D, ahead: Vector3) -> bool:
	var hit := KinematicCollision3D.new()
	if not player.test_move(player.transform, ahead, hit) or hit.get_normal().y > 0.7:
		return false
	var lifted := player.transform.translated(Vector3(0, STEP, 0))
	return not player.test_move(lifted, ahead) and not player.test_move(lifted, Vector3(0, 0.05, 0))


## Running uses stamina up, anything else gives it back; run dry and you walk until some returns.
func _breathe(delta: float, running: bool) -> void:
	if running:
		stamina = maxf(stamina - Objective3D.STAMINA_DRAIN * delta, 0.0)
		winded = stamina <= 0.0
	else:
		stamina = minf(stamina + Objective3D.STAMINA_REST * delta, 1.0)
		winded = winded and stamina < Objective3D.WINDED_UNTIL


## F2: cycles the alley's look test (off, then each of AlleyLights.LOOK_TESTS), live. Dev only, never saved.
func _dev_look_test() -> void:
	Settings.look_test = (Settings.look_test + 1) % (AlleyLights.LOOK_TESTS.size() + 1)
	world.set_lit(true)
	_dev_say("F2 look test: %s" % AlleyLights.LOOK_TESTS.get(Settings.look_test, ["off"])[0])


## F3: normal maps on the alley's surfaces, on or off, live. Dev only, never saved.
func _dev_normal_test() -> void:
	Settings.normal_test = not Settings.normal_test
	world.set_lit(true)
	_dev_say("F3 normal maps: %s" % ("on" if Settings.normal_test else "off"))


## F5: the alley's lamps on or off, live. Dev only.
func _dev_lights() -> void:
	world.set_lit(not world.lit)
	_dev_say("F5 lights: %s" % ("on" if world.lit else "off (flat)"))


## F6: the moth at each of his hallway stops in turn, then gone. He is the real one: look at him for half a second and he leaves.
func _dev_moth_cycle() -> void:
	if _moth != null:
		_moth.queue_free()
		_moth = null
	_dev_moth = (_dev_moth + 1) % (MOTH_STOPS.size() + 1)
	if _dev_moth == 0:
		_dev_say("F6 moth: away")
		return
	_moth = AlleyWorld.moth_model()
	world.add_child(_moth)
	_moth.position = AlleyWorld.at(Vector2(MOTH_STOPS[_dev_moth - 1], MOTH_HALL_AT.y), 0.0)
	_moth.rotation.y = -PI / 2.0
	_moth_look = 0.0
	_dev_say("F6 moth: stop %d of %d (x %d)" % [_dev_moth, MOTH_STOPS.size(), int(MOTH_STOPS[_dev_moth - 1])])


## F7: every animatronic at every one of its stops, with name tags, or back to the day's own.
func _dev_all_figures() -> void:
	_dev_figures = not _dev_figures
	for entry: Array in world.fig_groups:
		entry[0].visible = _dev_figures or entry[2] in ["STAGE", "PERCH", "KENNEL"]
		entry[4].visible = _dev_figures
	_dev_say("F7 all figures: %s" % ("on" if _dev_figures else "off"))


func _dev_say(text: String) -> void:
	_dev_note = text
	_dev_note_left = 2.5
	Log.info("Dev: " + text)


## Slight static on the picture while the player stares straight at the tall figure outside.
func _tick_stare(delta: float) -> void:
	var want := 0.0
	var cam := get_viewport().get_camera_3d()
	if outside and not below and _exterior != null and cam != null:
		var head := _exterior.to_global(AlleyExterior.FIGURE_AT + Vector3(0.0, 8.0, 0.0))
		var to := head - cam.global_position
		if to.length() < 140.0 and (-cam.global_basis.z).dot(to.normalized()) > 0.992:
			want = 1.0
	_camcorder.stare = move_toward(_camcorder.stare, want, delta * (2.0 if want > 0.0 else 1.2))


func _process(delta: float) -> void:
	_dev_note_left = maxf(_dev_note_left - delta, 0.0)
	var wanted := {"booth_loop": -18.0}
	_outdoor = move_toward(_outdoor, 0.0 if (_entering or not outside or below) else 1.0, delta / OUTDOOR_FADE_SEC)
	if below and not _entering and _basement != null and _basement.at_top(world.player.global_position):
		_ascend()
	if _outdoor > 0.0:
		var gain := linear_to_db(maxf(_outdoor, 0.001))
		wanted["crickets_loop"] = CRICKETS_DB + gain
		wanted["wind_loop"] = WIND_DB + gain
	Sfx.ambience(wanted if not paused else {})
	dishes.held_still = paused
	if not paused:
		_tick_stare(delta)
		_camcorder.advance(delta)
	if watcher != null and not paused:
		_watch()
	if not paused and not arcade.visible and not dishes.visible:
		_tick_moth(delta)
	_hud.visible = not arcade.visible and not dishes.visible
	_hud.queue_redraw()


# --- Drawing ------------------------------------------------------------------

## The room a point is in.
static func room(at: Vector3) -> String:
	var px := Vector2(at.x / AlleyWorld.S + 584.0, at.z / AlleyWorld.S + 307.0)
	for a: Array in AlleyWorld.AREAS:
		if a[1].has_point(px):
			return a[0]
	return "Walkway"


func _draw_hud() -> void:
	HudBars.stamina(_hud, stamina)
	if _dev_note_left > 0.0:
		_hud.draw_string(ThemeDB.fallback_font, Vector2(24, 40), _dev_note, HORIZONTAL_ALIGNMENT_LEFT, -1, 22,
				Color(1.0, 0.92, 0.6, minf(_dev_note_left, 1.0)))
	if _dev_panel:
		var lines: Array[String] = ["F4 dev keys", "F2 look test: " + str(AlleyLights.LOOK_TESTS.get(Settings.look_test, ["off"])[0]),
				"F3 normal maps: " + ("on" if Settings.normal_test else "off"), "F5 lights: " + ("on" if world.lit else "off"),
				"F6 moth: " + (str(_dev_moth) if _dev_moth > 0 else "away"), "F7 all figures: " + ("on" if _dev_figures else "off")]
		for i: int in lines.size():
			_hud.draw_string(ThemeDB.fallback_font, Vector2(24, 80 + i * 26), lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 20,
					Color(1.0, 0.92, 0.6, 0.9))
	if playing() and not focus().is_empty():
		HudBars.reticle(_hud)
