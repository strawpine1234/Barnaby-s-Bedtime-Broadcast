class_name BarnDay
extends Control
## The shift before a Tape 1 night: the alley with its lights on and the hosts switched off at home. You come in
## at the main entrance, and on all but night 1 do one job (night 2 the washing up, 3 the tables, 4 and 5 the arcade,
## 6 finding the missing plushes), then go to your chair in the guard post to begin the night.

signal finished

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
const MOTH_STARE_SEC := 0.5 ## Eye contact this long and he is gone,
const MOTH_STATIC_SEC := 2.0 ## and the screen is static, fading out over this long.
## Chunky TV static: every block is a fresh random grey on every frame, with the odd torn strip and a few white flecks.
const STATIC := """
shader_type canvas_item;
float hash(vec2 p, float t) {
	vec3 q = fract(vec3(p.xyx) * 0.1031 + t * 0.0713);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
void fragment() {
	float t = floor(TIME * 60.0);
	float strip = floor(UV.y * 48.0);
	float torn = step(0.82, hash(vec2(strip, 7.0), t)); // Some strips slide sideways.
	vec2 slid = vec2(UV.x + torn * hash(vec2(strip, 3.0), t), UV.y);
	vec2 cell = floor(slid * vec2(183.0, 103.0));
	float n = hash(cell, t);
	n = pow(n, 0.8) * (0.55 + 0.65 * hash(cell + 91.0, t + 5.0));
	n += step(0.985, hash(cell + 17.0, t + 11.0)) * 0.6; // White flecks.
	COLOR = vec4(vec3(clamp(n, 0.0, 1.0)), 1.0);
}
"""
const MOTH_STATIC_IN := 0.3 ## Of those, the fade in.
const MOTH_CONE_DEG := 9.0
const SALLY_POSE := "grip" ## Hands out onto the counter.

const JOBS := {1: "office", 2: "kitchen", 3: "tables", 4: "arcade", 5: "arcade", 6: "plushes"}
## What the sheet in the pause menu says about today, under the controls.
const HOW := {
	"office": ["Today: sit down in your chair in the guard post."],
	"kitchen": ["Today: wash the ten plates on the kitchen table and stand them in the rack.",
			"At the sink, hold the left button to scrub, then to rinse."],
	"tables": ["Today: wipe every table in the bowling room. Hold E.", "Then back to your chair."],
	"arcade": ["Today: play both arcade cabinets through and earn at least a bronze medal on each.", "Then back to your chair."],
	"plushes": ["Today: some plushes have gone missing from the prize counter. Find them and put each one back.",
			"Then back to your chair."],
}
## The sticky note Will leaves for each day shift from night 2 on.
const NOTES := {
	2: "Hi there,
The kitchen's backed up. Please wash the ten plates and stand them in the rack before you settle in for the night.
They're greasy, so scrub them well.",
	3: "Good morning,
The bowling room tables took a beating over the weekend. Please wipe down every one of them, the diner tables and the score tables.
Then head back to the guard post.",
	4: "Hello again,
Star Ranch and Cactus Hop have been acting up. Please play each one through and make sure it hands out a medal.
Then head back to your post.",
	5: "Hi,
The other two cabinets are due: Pin Blaster and Moon Trucker. Please play each one through and make sure it hands out a medal.
Then head back to your post.",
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
const CABINETS := {4: {"al_cab_n0": "gold", "al_cab_n2": "cactus", "al_cab_n1": "pins"},
		5: {"al_cab_n1": "comet", "al_cab_n3": "truck", "al_cab_n2": "cactus"}}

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
var world: AlleyWorld = preload("res://scenes/barn/alley_world.tscn").instantiate()
var arcade := BarnArcade.new()
var dishes := BarnDishes.new()
var _camcorder := CamcorderLayer.new() ## The same tape look as the night.
var pause_menu := PauseMenu.new()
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
var _static := ColorRect.new()
var _sally_gone := false ## She has been and gone: she does not come back.
var _last_px := Vector2.ZERO
var crouched := false

var _hud := Control.new()
var _faces := {} ## mesh -> its triangles, for _hit().
var _meshes: Array[MeshInstance3D] = []
var _step := 0.0
var _wiping := false
var stamina := 1.0 ## 0 to 1; running uses it.
var winded := false ## Ran dry: no running until some is back.


## The rooms whose lights are on in each day shift; every other light is out.
const LIT_ROOMS := {
	1: ["kitchen", "maintenance", "hallway", "office"],
	2: ["kitchen", "maintenance", "hallway", "office"],
	3: ["lanes", "breakroom", "hallway", "office"],
	4: ["arcade", "ricky", "breakroom", "hallway", "office"],
	5: ["arcade", "ricky", "breakroom", "hallway", "office"],
	6: ["kitchen", "maintenance", "breakroom", "lanes", "arcade", "ricky"], ## All but the office and the hallway.
}


func start(number: int) -> void:
	night = number
	job = JOBS[number]
	Log.info("Day shift %d begins, job: %s" % [night, job])


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(world)
	world.day_rooms = LIT_ROOMS[night]
	world.set_night(false)
	for entry: Array in world.fig_groups: # Switched off, at home.
		entry[0].visible = entry[2] in ["STAGE", "PERCH", "KENNEL"]
		entry[4].visible = false
	for mi: MeshInstance3D in world.world.find_children("*", "MeshInstance3D", true, false):
		if not mi.name.begins_with("al_ceilcov"):
			_meshes.append(mi)
	rng.randomize()
	_hang_note()
	match job:
		"kitchen": _set_kitchen()
		"tables": _set_tables()
		"arcade": _set_arcade()
		"plushes": _set_plushes()
	add_child(_camcorder) # Over the world, under the bars, the games and the menu.
	_hud.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_hud.mouse_filter = MOUSE_FILTER_IGNORE
	_hud.draw.connect(_draw_hud)
	add_child(_hud)
	var shader := Shader.new()
	shader.code = STATIC
	var noise := ShaderMaterial.new()
	noise.shader = shader
	_static.material = noise
	_static.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_static.mouse_filter = MOUSE_FILTER_IGNORE
	_static.modulate.a = 0.0
	_static.visible = false
	add_child(_static)
	arcade.visible = false
	arcade.finished.connect(func() -> void: # Whatever the medal, he comes after the first game on each cabinet.
		if not _moth_shown.has(arcade.kind):
			_moth_shown[arcade.kind] = true
			_moth_due = true)
	arcade.passed.connect(_on_passed)
	arcade.left.connect(_close_arcade)
	add_child(arcade)
	dishes.visible = false
	dishes.washed.connect(_on_washed)
	dishes.broke.connect(_on_broke)
	dishes.left.connect(_close_dishes)
	add_child(dishes)
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.resumed.connect(_resume)
	world.player.position = AlleyWorld.at(ENTRANCE, 0.02)
	world.player.rotation.y = 0.0
	world.head.rotation.x = 0.0
	_capture()


# --- Setting the job out ------------------------------------------------------

## A yellow sticky note taped to the entrance glass, listing what each day shift from night 2 on asks of you.
## Tonight's line is marked with an arrow.
func _hang_note() -> void:
	if not NOTES.has(night):
		return
	var note := Node3D.new()
	note.name = "StickyNote"
	note.position = AlleyWorld.at(NOTE_AT, 1.6)
	note.rotation = Vector3(0.0, -PI / 2.0, deg_to_rad(3.0)) # Faces west, toward the entrance; hung a little crooked.
	var paper := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.46, 0.5)
	paper.mesh = quad
	var yellow := StandardMaterial3D.new()
	yellow.albedo_color = Color(1.0, 0.9, 0.35)
	yellow.emission_enabled = true
	yellow.emission = Color(1.0, 0.9, 0.35)
	yellow.emission_energy_multiplier = 0.18
	yellow.roughness = 1.0
	paper.material_override = yellow
	note.add_child(paper)
	var text: String = NOTES[night] + "\n\n- Will"
	var label := Label3D.new()
	label.text = text
	label.font_size = 26
	label.pixel_size = 0.00085
	label.modulate = Color(0.1, 0.12, 0.3)
	label.outline_size = 0
	label.width = 400.0
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	label.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	label.position = Vector3(-0.2, 0.225, 0.002)
	label.double_sided = false
	note.add_child(label)
	for corner: float in [-1.0, 1.0]: # Two strips of tape across the top corners.
		var tape := MeshInstance3D.new()
		var strip := QuadMesh.new()
		strip.size = Vector2(0.1, 0.032)
		tape.mesh = strip
		var clear := StandardMaterial3D.new()
		clear.albedo_color = Color(0.95, 0.92, 0.8, 0.5)
		clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		tape.material_override = clear
		tape.position = Vector3(0.18 * corner, 0.25, 0.004)
		tape.rotation.z = deg_to_rad(-38.0 * corner)
		note.add_child(tape)
	world.world.add_child(note)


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


## A dinner plate, built with its underside at its own origin; the food is named "dirt".
func _plate() -> Node3D:
	var n := Node3D.new()
	var china := Color(0.86, 0.85, 0.8)
	_piece(n, _round(0.12, 0.08, 0.018), china, Vector3(0, 0.009, 0))
	_piece(n, _round(0.088, 0.088, 0.002), china.darkened(0.08), Vector3(0, 0.0185, 0))
	_piece(n, _round(0.116, 0.116, 0.001), Color(0.55, 0.1, 0.09), Vector3(0, 0.0182, 0)) # A red line round the rim.
	_piece(n, _round(0.108, 0.108, 0.001), china, Vector3(0, 0.0189, 0))
	for s: Array in [[0.052, 0.02, 0.012, Color(0.42, 0.17, 0.05)], [0.024, -0.045, -0.03, Color(0.62, 0.3, 0.06)],
			[0.014, -0.03, 0.055, Color(0.42, 0.17, 0.05)]]:
		var sauce := _piece(n, _round(s[0], s[0], 0.003), s[3], Vector3(s[1], 0.0205, s[2]))
		sauce.scale = Vector3(1.0, 1.0, 0.7)
		sauce.rotation.y = rng.randf() * TAU
		sauce.name = "dirt%d" % n.get_child_count()
	var crust := _piece(n, _block(0.045, 0.012, 0.018), Color(0.75, 0.52, 0.22), Vector3(0.035, 0.026, -0.015),
			Vector3(0, rng.randf_range(0.0, 180.0), 0))
	crust.name = "dirt_crust"
	return n


## A wire cradle on a drip tray, standing on the counter, that holds ten plates on edge.
func _build_rack() -> void:
	var rack := Node3D.new()
	rack.name = "dish_rack"
	var p := AlleyWorld.at(RACK_AT)
	p.y = surface(p.x, p.z, 1.5)
	rack_top = p.y + 0.056
	rack.position = p
	rack.rotation_degrees.y = 90.0 # Along the counter.
	add_child(rack)
	var steel := Color(0.5, 0.52, 0.55)
	var wire := Color(0.75, 0.77, 0.8)
	_piece(rack, _block(0.88, 0.022, 0.38), steel, Vector3(0, 0.011, 0), Vector3.ZERO, 0.7) # Drip tray.
	for z: float in [-0.188, 0.188]:
		_piece(rack, _block(0.89, 0.035, 0.012), steel, Vector3(0, 0.031, z), Vector3.ZERO, 0.8)
	for x: float in [-0.436, 0.436]:
		_piece(rack, _block(0.012, 0.035, 0.38), steel, Vector3(x, 0.031, 0), Vector3.ZERO, 0.8)
	for z: float in [-0.06, 0.06]: # Rails the plates rest on, up on feet.
		_piece(rack, _round(0.008, 0.008, 0.84), wire, Vector3(0, 0.048, z), Vector3(0, 0, 90), 0.9)
		for x: float in [-0.4, 0.0, 0.4]:
			_piece(rack, _round(0.006, 0.006, 0.03), wire, Vector3(x, 0.034, z), Vector3.ZERO, 0.9)
	for i in 11: # The dividers.
		var x := -0.39 + i * 0.078
		for z: float in [-0.095, 0.095]:
			_piece(rack, _round(0.005, 0.005, 0.12), wire, Vector3(x, 0.082, z), Vector3.ZERO, 0.9)
			_piece(rack, _round(0.005, 0.005, 0.04), wire, Vector3(x, 0.048, z * 0.82), Vector3(90, 0, 0), 0.9)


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
		var front := Vector3(mid.x, 1.2, mid.z + 0.4) # The north wall's cabinets face south.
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
	var holder := Node3D.new()
	holder.position = at
	var wood := Color(0.17, 0.1, 0.07) if ruined else Color(0.42, 0.2, 0.1)
	var brass := Color(0.22, 0.2, 0.15) if ruined else Color(0.85, 0.62, 0.22)
	var steps := [[0.125, 0.0, 0.02], [0.085, 0.02, 0.045], [0.115, 0.065, 0.02]] # radius, bottom, height
	for k in steps.size():
		var part: Array = steps[k]
		var cyl := CylinderMesh.new()
		cyl.top_radius = part[0] * (0.92 if part[1] == 0.0 else 1.0)
		cyl.bottom_radius = part[0]
		cyl.height = part[2]
		cyl.radial_segments = 7 if ruined else 20 # Worn into a rough many-sided lump.
		var mi := _piece(holder, cyl, wood * (1.0 + 0.25 * k) if ruined else wood, Vector3(0, part[1] + part[2] / 2.0, 0))
		if ruined and k == 1: # The column has gone over at the top, sagging to one side.
			mi.rotation_degrees = Vector3(0, 0, 5)
			mi.scale = Vector3(1.0, 0.92, 1.0)
		if ruined and k == 2: # The top has slipped off true and its tilted edge sits on the column.
			mi.position += Vector3(0.012, -0.004, 0.01)
			mi.rotation_degrees = Vector3(4, 0, -7)
	var plaque := BoxMesh.new()
	plaque.size = Vector3(0.004, 0.022, 0.06)
	var tag := _piece(holder, plaque, brass, Vector3(0.087, 0.043, 0), Vector3.ZERO, 0.2 if ruined else 0.6)
	if ruined: # Tarnished and hanging by one screw.
		tag.position = Vector3(0.089, 0.036, 0.004)
		tag.rotation_degrees = Vector3(18, 0, 0)
	if ruined:
		var gen := RandomNumberGenerator.new()
		gen.seed = 77
		var rot := Color(0.09, 0.055, 0.04)
		for k in 7: # Fallen chunks and splinters, each lying flat on the glass.
			var chunk := BoxMesh.new()
			var long := gen.randf_range(0.02, 0.07) if k > 2 else gen.randf_range(0.025, 0.04)
			chunk.size = Vector3(long, gen.randf_range(0.006, 0.016), gen.randf_range(0.006, 0.025))
			var a := gen.randf() * TAU
			var r := gen.randf_range(0.13, 0.26)
			var bit := _piece(holder, chunk, wood * gen.randf_range(0.8, 1.4), Vector3(cos(a) * r, chunk.size.y / 2.0, sin(a) * r))
			bit.rotation.y = gen.randf() * TAU
		var stain := CylinderMesh.new() # A dark stain where it has leaked and rotted into the glass.
		stain.top_radius = 0.2
		stain.bottom_radius = 0.2
		stain.height = 0.001
		_piece(holder, stain, rot, Vector3(0.03, 0.0006, 0.0)).scale = Vector3(1.0, 1.0, 0.7)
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
	return not paused and not arcade.visible and not dishes.visible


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


## What E would act on now: a target, {"station": name}, {"chair": true} or nothing.
func focus() -> Dictionary:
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
			arcade.start(what["game"])
			arcade.visible = true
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


func _close_arcade() -> void:
	arcade.visible = false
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


## Fades in over its first moments, then out over the rest.
func _static_alpha() -> float:
	var gone := MOTH_STATIC_SEC - _static_left
	return minf(gone / MOTH_STATIC_IN, _static_left / (MOTH_STATIC_SEC - MOTH_STATIC_IN))


## Meeting his eyes for half a second makes him vanish, and the screen fills with static that fades.
func _tick_moth(delta: float) -> void:
	if _static_left > 0.0:
		_static_left = maxf(_static_left - delta, 0.0)
		_static.modulate.a = _static_alpha()
		_static.visible = _static_left > 0.0
	if _moth == null:
		return
	var eyes := _moth.global_position + Vector3(0, MOTH_EYES, 0)
	var from := world.head.global_position
	var ahead := -world.head.global_transform.basis.z
	var seen := ahead.angle_to(eyes - from) < deg_to_rad(MOTH_CONE_DEG)
	if seen:
		var ray := PhysicsRayQueryParameters3D.create(from, eyes)
		ray.exclude = [world.player.get_rid()]
		seen = world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	_moth_look = _moth_look + delta if seen else 0.0
	if _moth_look >= MOTH_STARE_SEC:
		_moth.queue_free()
		_moth = null
		_static_left = MOTH_STATIC_SEC
		_static.modulate.a = 0.0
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
	if player.is_on_floor() and ahead != Vector3.ZERO and player.test_move(player.transform, ahead) \
			and not player.test_move(player.transform.translated(Vector3(0, STEP, 0)), ahead):
		player.position.y += STEP
	player.move_and_slide()
	world.head.position.y = move_toward(world.head.position.y, CROUCHED if crouched else AlleyWorld.EYE, delta * 4.0)
	if dir != Vector2.ZERO and player.is_on_floor():
		_step -= delta * speed
		if _step <= 0.0:
			_step = 1.5
			Sfx.play("footstep", 0.0, -17.0)
	wipe(delta, Input.is_physical_key_pressed(KEY_E))


## Running uses stamina up, anything else gives it back; run dry and you walk until some returns.
func _breathe(delta: float, running: bool) -> void:
	if running:
		stamina = maxf(stamina - Objective3D.STAMINA_DRAIN * delta, 0.0)
		winded = stamina <= 0.0
	else:
		stamina = minf(stamina + Objective3D.STAMINA_REST * delta, 1.0)
		winded = winded and stamina < Objective3D.WINDED_UNTIL


func _process(delta: float) -> void:
	Sfx.ambience({"booth_loop": -18.0} if not paused else {})
	dishes.held_still = paused
	if not paused:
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
	if playing() and not focus().is_empty():
		HudBars.reticle(_hud)
