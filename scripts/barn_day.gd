class_name BarnDay
extends Control
## The shift before a Tape 1 night: the alley with its lights on and the hosts switched off at home. You come in
## at the main entrance, and on all but night 1 do one job (night 2 the washing up, 3 the tables, 4 and 5 the arcade,
## 6 the spare head parts), then go to your chair in the guard post to begin the night.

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
const PART_SCALE := 1.5 ## The hidden head parts, a bit over life size so they can be spotted.
const ENTRANCE := Vector2(421, 515) ## Where a shift starts, just inside the main doors, facing in.
const RACK_AT := Vector2(334.5, 329) ## The dish rack, on the wooden counter along the kitchen's west wall.
const PLATE_LEAN := 0.3 ## Radians the racked plates tip over to the right, seen from the kitchen.
const SALLY_AFTER := 5 ## Plates washed before she turns up.
const SALLY_BACK := 0.52 ## Metres behind the rack she stands.
const SALLY_POSE := "grip" ## Hands out onto the counter.

const JOBS := {1: "office", 2: "kitchen", 3: "tables", 4: "arcade", 5: "arcade", 6: "heads"}
## What the sheet in the pause menu says about today, under the controls.
const HOW := {
	"office": ["Today: sit down in your chair in the guard post."],
	"kitchen": ["Today: wash the ten plates on the kitchen table and stand them in the rack.",
			"At the sink, hold the left button to scrub, then to rinse."],
	"tables": ["Today: wipe every table in the bowling room. Hold E.", "Then back to your chair."],
	"arcade": ["Today: test the two arcade cabinets, then back to your chair."],
	"heads": ["Today: five spare head parts are hidden about the building. Duck to look under things.",
			"Then back to your chair."],
}
const GAME_KEYS := {"star": "Star Ranch: A / D move, Space fire", "cactus": "Cactus Hop: Space jump",
		"pins": "Pin Blaster: Space rolls the ball", "truck": "Moon Trucker: A / D change lane"}
const TABLES := ["al_dinertable0", "al_dinertable1", "al_dinertable2", "al_dinertable3", "al_dinertable4",
		"al_scoretable0", "al_scoretable1", "al_scoretable2", "al_scoretable3"]
const CABINETS := {4: {"al_cab_n0": "star", "al_cab_n2": "cactus"}, 5: {"al_cab_n1": "pins", "al_cab_n3": "truck"}}

## The dirty plates, stacked on the centre table: [sketch px, how many].
const STACKS := [[Vector2(455.4, 345.3), 3], [Vector2(464.0, 346.0), 2], [Vector2(455.8, 355.0), 2],
		[Vector2(464.0, 355.6), 3]]
## Where plates go: [name, sketch px, height of the mark].
const STATIONS := {"sink": ["sink", Vector2(380, 290), 1.05], "rack": ["dish rack", RACK_AT, 1.2]}
## The head parts: [name, whose model, which piece].
const PARTS := [["Barnaby's ear", "B", "m_ear_l"], ["Sally's jaw", "S", "m_jaw"], ["Ricky's lower beak", "R", "m_jaw"],
		["Hank's jaw", "H", "m_jaw"], ["a spare eye", "", ""]]
## Places one might turn up: [sketch px, looked for from this height].
const HIDING := [
	[Vector2(893, 93), 0.4], [Vector2(848, 376), 0.4], [Vector2(470, 399), 0.45], [Vector2(346, 330), 0.5],
	[Vector2(152, 245), 0.5], [Vector2(262, 172), 0.5], [Vector2(152, 470), 0.5], [Vector2(752, 520), 0.5],
	[Vector2(398, 178), 0.7], [Vector2(655, 206), 0.5], [Vector2(280, 535), 0.5], [Vector2(728, 385), 0.5],
	[Vector2(1262, 235), 0.5], [Vector2(1190, 535), 0.5], [Vector2(480, 150), 0.7], [Vector2(975, 336), 0.6],
]

var night := 1
var job := "kitchen"
var world := AlleyWorld.new()
var arcade := BarnArcade.new()
var dishes := BarnDishes.new()
var _camcorder := CamcorderLayer.new() ## The same tape look as the night.
var pause_menu := PauseMenu.new()
var paused := false
var rng := RandomNumberGenerator.new()
var targets: Array[Dictionary] = [] ## What the job is made of; each has "at", "label", "done" and "node".
var carried: Dictionary = {} ## The plate in your hand, in the kitchen.
var rack_top := 1.0 ## The height of the rails clean plates stand on.
var watcher: Node3D ## Sally, once she is behind the rack.
var crouched := false

var _hud := Control.new()
var _faces := {} ## mesh -> its triangles, for _hit().
var _meshes: Array[MeshInstance3D] = []
var _step := 0.0
var _wiping := false
var stamina := 1.0 ## 0 to 1; running uses it.
var winded := false ## Ran dry: no running until some is back.


func start(number: int) -> void:
	night = number
	job = JOBS[number]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(world)
	world.set_night(false)
	for entry: Array in world.fig_groups: # Switched off, at home.
		entry[0].visible = entry[2] in ["STAGE", "PERCH", "KENNEL"]
		entry[4].visible = false
	for mi: MeshInstance3D in world.world.find_children("*", "MeshInstance3D", true, false):
		if not mi.name.begins_with("al_ceilcov"):
			_meshes.append(mi)
	rng.randomize()
	match job:
		"kitchen": _set_kitchen()
		"tables": _set_tables()
		"arcade": _set_arcade()
		"heads": _set_heads()
	add_child(_camcorder) # Over the world, under the bars, the games and the menu.
	_hud.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_hud.mouse_filter = MOUSE_FILTER_IGNORE
	_hud.draw.connect(_draw_hud)
	add_child(_hud)
	arcade.visible = false
	arcade.passed.connect(_on_passed)
	arcade.left.connect(_close_arcade)
	add_child(arcade)
	dishes.visible = false
	dishes.washed.connect(_on_washed)
	dishes.left.connect(_close_dishes)
	add_child(dishes)
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.resumed.connect(_resume)
	world.player.position = AlleyWorld.at(ENTRANCE, 0.02)
	world.player.rotation.y = 0.0
	world.head.rotation.x = 0.0
	_capture()


# --- Setting the job out ------------------------------------------------------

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
	_watch()


func _watch() -> void:
	AlleyPoses.stare(watcher, "S", SALLY_POSE, world.head.global_position)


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


## The mesh of one piece of a host, at the size it is on them, sat on its own origin.
func _part(who: String, piece: String) -> Node3D:
	var n := Node3D.new()
	if who == "":
		var white := SphereMesh.new()
		white.radius = 0.045
		white.height = 0.09
		_piece(n, white, Color(0.9, 0.88, 0.8), Vector3(0, 0.045, 0))
		_piece(n, _round(0.022, 0.022, 0.006), Color(0.12, 0.3, 0.55), Vector3(0, 0.05, 0.042), Vector3(90, 0, 0))
		_piece(n, _round(0.01, 0.01, 0.007), Color(0.02, 0.02, 0.02), Vector3(0, 0.05, 0.044), Vector3(90, 0, 0))
		return n
	var figure := AlleyCast.figure(who)
	var mi: MeshInstance3D = figure.find_child(piece, true, false)
	var place := Transform3D.IDENTITY
	var node: Node3D = mi
	while node != figure:
		place = node.transform * place
		node = node.get_parent()
	place = figure.transform * place
	var copy := MeshInstance3D.new()
	copy.mesh = mi.mesh
	copy.material_override = mi.material_override
	for i in mi.get_surface_override_material_count():
		copy.set_surface_override_material(i, mi.get_surface_override_material(i))
	var box := place * mi.mesh.get_aabb()
	place.origin -= Vector3(box.get_center().x, box.position.y, box.get_center().z)
	copy.transform = place
	n.add_child(copy)
	figure.free()
	return n


func _set_heads() -> void:
	var places := HIDING.duplicate()
	for i in PARTS.size():
		var spot: Array = places.pop_at(rng.randi_range(0, places.size() - 1))
		var node := _part(PARTS[i][1], PARTS[i][2])
		var p := AlleyWorld.at(spot[0])
		p.y = surface(p.x, p.z, spot[1])
		node.position = p
		node.rotation.y = rng.randf() * TAU
		node.scale = Vector3.ONE * PART_SCALE
		add_child(node)
		_target(node, p + Vector3(0, 0.08, 0), PARTS[i][0])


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
	if done():
		var flat := Vector2(world.player.position.x, world.player.position.z)
		var chair := AlleyWorld.at(AlleyWorld.START)
		return {"chair": true} if flat.distance_to(Vector2(chair.x, chair.z)) < CHAIR_REACH else {}
	if not carried.is_empty():
		for key: String in STATIONS:
			var at := AlleyWorld.at(STATIONS[key][1], STATIONS[key][2])
			if _can_reach(at, 0.6, false):
				return {"station": key}
		return {}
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
		"heads":
			what["node"].visible = false
			_finish(what)
			Sfx.play("pickup", 0.0, -6.0)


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
	carried["washed"] = true
	carried["label"] = "a clean plate"
	for mi: MeshInstance3D in carried["node"].get_children():
		if mi.name.begins_with("dirt"):
			mi.visible = false
	if watcher == null and targets.filter(func(t: Dictionary) -> bool: return t["washed"]).size() == SALLY_AFTER:
		_show_sally()


func _close_dishes() -> void:
	dishes.visible = false
	_capture()


func _finish(t: Dictionary) -> void:
	t["done"] = true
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
	for t: Dictionary in targets:
		if t.get("game", "") == arcade.kind and not t["done"]:
			_finish(t)


func _close_arcade() -> void:
	arcade.visible = false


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
