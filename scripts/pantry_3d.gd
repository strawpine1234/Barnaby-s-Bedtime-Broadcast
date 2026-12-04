class_name Pantry3D
extends Control
## Stock the Pantry as a walkable 3D minigame: carry the crates from the Prop Store
## to the Pantry with WASD and mouselook while Wallace stalks the rooms around you.
## Rooms, Wallace and the crate come from blender/export_pantry3d.py.
##
## Wallace is never seen moving. He changes place only when nobody is looking at
## him: out of view, behind a wall, or in the dark (a flashlight flicker hides it
## when he is in view but unlit). Light held on him stops him, and after a while
## drives him out. He follows noise.

signal finished(survived: bool)

const VIEW := Vector2(1280, 720)
const DIR := "res://assets/pantry3d/"
const ROOMS := ["4A", "2", "1B", "6", "P"]
const START_ROOM := "4A"
const SPACING := 80.0 ## Metres between rooms in the world; each is seen on its own.
const EYE := 1.55
const HEAD := 1.6 ## Top of the player's body; anything wholly above it cannot stop a walker.
const WALK := 2.1
const CREEP := 0.95
const CARRY_SLOW := 0.8
const LOOK := 0.0026 ## Radians per pixel of mouse movement, before sensitivity.
const REACH := 2.4 ## How far the hands reach for crates and notes.
const DOOR_DEPTH := 0.8 ## How close to a doorway counts as walking into it.
const DOOR_HALF := 0.6
const BATTERY_DRAIN := 0.45 ## Percent per second with the flashlight on.
const BATTERY_REST := 0.6 ## Percent per second back, while off, up to 15%.
const TORCH_ANGLE := 24.0
const TORCH_RANGE := 13.0
const KILL_RANGE := 1.5
const GRACE_SEC := 1.4 ## In reach and unlit this long, and he has you.
const RETREAT_MIN := 3.0 ## Held in the light between these many seconds (picked
const RETREAT_MAX := 5.0 ## afresh each time he settles), and he leaves the room.
const OUT_NEAR := Vector2(0.9, 1.3) ## How long the flashlight dies when he moves in your room.
const OUT_FAR := 0.45 ## And when he shuffles about next door.
const SETTLE_SEC := 6.0 ## After you change rooms he waits at least this long to follow.
const BRIEF_SEC := 10.0
const CUT_SEC := 0.45 ## Static between rooms.
const LIGHTS_ON_SEC := 3.5
const WIN_SEC := 1.8
const GOLD := Color(0.85, 0.75, 0.48)
const PALE := Color(0.78, 0.76, 0.66)
const RED := Color(0.9, 0.3, 0.2)
const POSES := ["rest", "reach", "arms"]

var job := ObjectiveData.job(1)
var rng := RandomNumberGenerator.new()
var save_path := SaveData.DEFAULT_PATH
var rooms := {} ## id -> {"node", "data", "doors": [{to, at, normal, locked, label}]}
var room := START_ROOM
var time := 0.0 ## Seconds played; the lights come back on at the time limit.
var battery := 100.0
var light_on := false
var noise := 0.0
var carrying := -1 ## Index of the crate in hand, or -1.
var placed := 0
var crates: Array = [] ## {"node", "room", "done"}
var memo_room := ""
var over := false
var paused := false
var memo_text := ""
var caption := ""
var wallace := {"room": "", "at": Vector3.ZERO, "pose": "rest", "lit": 0.0, "reach": 0.0,
		"next": 5.0, "since": 0.0, "hold": RETREAT_MIN}

var _survived := false
var _end_time := -1.0
var _lit_up := false
var _caption_time := 0.0
var _cut := 0.0
var _blink := 0.0
var _settle := 0.0
var _stride := 0.0
var _jumpscare: Array[Texture2D] = []
var _prompt := ""
var _world := Node3D.new()
var _env := Environment.new()
var _body := CharacterBody3D.new()
var _camera := Camera3D.new()
var _torch := SpotLight3D.new()
var _spill := SpotLight3D.new()
var _wallace := Node3D.new()
var _poses := {}
var _breath := AudioStreamPlayer3D.new()
var _hud := Control.new()
var _camcorder := CamcorderLayer.new()
var _memo_node: Node3D


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	# Let mouse movement and clicks through the GUI to _unhandled_input.
	mouse_filter = MOUSE_FILTER_IGNORE
	rng.randomize()
	add_child(_world)
	_build_environment()
	for i in ROOMS.size():
		_build_room(ROOMS[i], Vector3(i * SPACING, 0, 0))
	_build_player()
	_build_wallace()
	_build_crates()
	_build_memo()
	add_child(_camcorder)
	_camcorder.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_hud)
	_hud.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_hud.mouse_filter = MOUSE_FILTER_IGNORE
	_hud.draw.connect(_draw_hud)
	_enter(START_ROOM, rooms[START_ROOM]["doors"][3]) # Coming in from the booth's corridor.
	_place_wallace("6", _spot_far_from(rooms["6"], Vector3.ZERO))
	Sfx.mic(true)
	say("[clunk]  The power is out.  Press F for your flashlight.")
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _exit_tree() -> void:
	Settings.free_mouse()


# --- Building the world -------------------------------------------------------

## Blender's metres (x right, y away, z up) in Godot's (x right, y up, z towards you).
static func b2g(x: float, y: float, z := 0.0) -> Vector3:
	return Vector3(x, z, -y)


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


func _build_room(id: String, origin: Vector3) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "room_%s.json" % id))
	var node := Node3D.new()
	node.name = "room_" + id
	node.position = origin
	_world.add_child(node)
	node.add_child(_model("room_" + id))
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
				"locked": d["locked"], "label": d["label"]})
	var spots: Array[Vector3] = []
	for s: Array in data["spots"]:
		spots.append(b2g(s[0], s[1]))
	# The light that comes back on when time is up.
	var lamp := OmniLight3D.new()
	lamp.position = b2g(0, data["size"][1] / 2.0, data["size"][2] - 0.3)
	lamp.omni_range = maxf(data["size"][0], data["size"][1]) * 1.2
	lamp.light_color = Color(1, 0.88, 0.7)
	lamp.light_energy = 0.55
	lamp.visible = false
	node.add_child(lamp)
	rooms[id] = {"node": node, "data": data, "doors": doors, "spots": spots, "lamp": lamp}
	node.visible = false


## A baked model in the baked texture that sits beside it (Godot drops the copy in the .glb).
func _model(name: String) -> Node3D:
	var model: Node3D = (load(DIR + name + ".glb") as PackedScene).instantiate()
	var skin := StandardMaterial3D.new()
	skin.albedo_texture = load(DIR + name + ".jpg")
	skin.roughness = 0.85
	skin.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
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
	_body.floor_snap_length = 0.3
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
	_set_light(false)


func _build_wallace() -> void:
	for pose: String in POSES:
		var model := _model("wallace_" + pose)
		model.visible = pose == "rest"
		_wallace.add_child(model)
		_poses[pose] = model
	_world.add_child(_wallace)
	_breath.stream = load("res://assets/audio/breath_loop.wav")
	_breath.bus = &"Mic"
	_breath.unit_size = 3.0
	_breath.max_db = 3.0
	_breath.finished.connect(_breath.play)
	_world.add_child(_breath)


func _build_crates() -> void:
	var store: Dictionary = rooms["2"]
	for i in job["count"]:
		var at: Array = store["data"]["items"][i]
		var crate := StaticBody3D.new()
		crate.collision_layer = 2
		crate.collision_mask = 0
		crate.add_child(_model("crate"))
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.46, 0.46, 0.46)
		shape.shape = box
		shape.position.y = 0.21
		crate.add_child(shape)
		crate.position = b2g(at[0], at[1], at[2])
		crate.rotation.y = rng.randf_range(-0.6, 0.6)
		crate.set_meta("crate", i)
		store["node"].add_child(crate)
		crates.append({"node": crate, "room": "2", "done": false})


## The optional note, on a wall in one of the rooms that has a spot for one.
func _build_memo() -> void:
	var choices := ROOMS.filter(func(id: String) -> bool: return rooms[id]["data"].has("memo"))
	if choices.is_empty() or (1 in SaveData.load_all(save_path)["memos"]):
		return
	memo_room = choices[rng.randi_range(0, choices.size() - 1)]
	var at: Array = rooms[memo_room]["data"]["memo"]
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
	box.size = Vector3(0.3, 0.38, 0.06)
	shape.shape = box
	note.add_child(shape)
	note.position = b2g(at[0], at[1] - 0.04, at[2]) # Just off the back wall, facing the room.
	note.set_meta("memo", true)
	rooms[memo_room]["node"].add_child(note)
	_memo_node = note


# --- Rooms and doors ----------------------------------------------------------

func _room_node(id: String) -> Node3D:
	return rooms[id]["node"]


## Walk in through a doorway: appear just inside it, facing into the room.
func _enter(id: String, door: Dictionary) -> void:
	_room_node(room).visible = false
	room = id
	var node := _room_node(id)
	node.visible = true
	var at: Vector3 = door["at"] + door["normal"] * 1.05
	_body.global_position = node.global_position + at
	_body.velocity = Vector3.ZERO
	_body.rotation.y = atan2(-door["normal"].x, -door["normal"].z)
	_camera.rotation.x = 0.0
	_settle = SETTLE_SEC
	if wallace["room"] == id and _flat(_local_player() - wallace["at"]) < 3.5:
		# Never right on top of you as you come in.
		_place_wallace(id, _spot_far_from(rooms[id], at))


func _door_to(from: String, to: String) -> Dictionary:
	for door: Dictionary in rooms[from]["doors"]:
		if door["to"] == to:
			return door
	return {}


func _neighbours(id: String) -> Array:
	var out := []
	for door: Dictionary in rooms[id]["doors"]:
		if not door["locked"] and rooms.has(door["to"]):
			out.append(door["to"])
	return out


## The doorway the player stands in, if any.
func door_here() -> Dictionary:
	var me := _local_player()
	for door: Dictionary in rooms[room]["doors"]:
		var off: Vector3 = me - door["at"]
		var side := Vector3(door["normal"].z, 0, -door["normal"].x)
		if off.dot(door["normal"]) < DOOR_DEPTH and absf(off.dot(side)) < DOOR_HALF:
			return door
	return {}


func go_through(door: Dictionary) -> void:
	if door.is_empty() or _cut > 0.0:
		return
	if door["locked"]:
		say("Locked." if door["to"] != "B" else "Not until the job is done.")
		return
	var from := room
	_cut = CUT_SEC
	noise = minf(noise + 0.08, 1.0)
	Sfx.play("door_open", 0.0, -9.0)
	_enter(door["to"], _door_to(door["to"], from))


func _local_player() -> Vector3:
	return _body.global_position - _room_node(room).global_position


static func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


# --- Wallace ------------------------------------------------------------------

func _place_wallace(id: String, at: Vector3, facing := Vector3.ZERO) -> void:
	wallace["room"] = id
	wallace["at"] = at
	wallace["reach"] = 0.0
	wallace["lit"] = 0.0
	wallace["hold"] = rng.randf_range(RETREAT_MIN, RETREAT_MAX)
	var pose: String = POSES[rng.randi_range(0, POSES.size() - 1)]
	wallace["pose"] = pose
	for each: String in _poses:
		_poses[each].visible = each == pose
	_wallace.global_position = _room_node(id).global_position + at
	var look := facing if facing != Vector3.ZERO else (_local_player() if id == room else Vector3(0, 0, -3))
	var d := look - at
	# Sometimes he faces somewhere he has no reason to.
	var turn := atan2(d.x, d.z) + (PI if rng.randf() < 0.15 else rng.randf_range(-0.3, 0.3))
	_wallace.rotation.y = turn
	_wallace.visible = id == room


func _chest() -> Vector3:
	return _wallace.global_position + Vector3(0, 1.3, 0)


## Can the player's camera see him at all, lit or not?
func wallace_in_view() -> bool:
	if wallace["room"] != room or not _camera.is_position_in_frustum(_chest()):
		return false
	return _clear_line(_camera.global_position, _chest())


## Is the flashlight on him?
func wallace_lit() -> bool:
	if not light_on or _blink > 0.0 or not wallace_in_view():
		return false
	var to := _chest() - _camera.global_position
	var ahead := -_camera.global_transform.basis.z
	return to.length() < TORCH_RANGE and rad_to_deg(ahead.angle_to(to)) < TORCH_ANGLE * 0.9


func _clear_line(from: Vector3, to: Vector3) -> bool:
	var space := _world.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	query.exclude = [_body.get_rid()]
	return space.intersect_ray(query).is_empty()


## Would he be seen standing at this spot of the player's room?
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


func _tick_wallace(delta: float) -> void:
	wallace["since"] += delta
	_settle = maxf(_settle - delta, 0.0)
	if wallace["room"] == room:
		_stalk(delta)
	else:
		wallace["next"] -= delta
		if wallace["next"] <= 0.0:
			wallace["next"] = rng.randf_range(3.5, 7.0)
			_roam()
	_place_breath()


## In the same room: closer whenever unwatched, gone if held in the light.
func _stalk(delta: float) -> void:
	var me := _local_player()
	var dist := _flat(me - wallace["at"])
	if wallace_lit():
		wallace["lit"] += delta
		wallace["reach"] = 0.0
		if wallace["lit"] >= wallace["hold"]:
			_retreat()
		return
	wallace["lit"] = maxf(wallace["lit"] - delta * 0.5, 0.0)
	if dist < KILL_RANGE:
		wallace["reach"] += delta
		if wallace["reach"] >= GRACE_SEC:
			_die("wallace")
		return
	wallace["next"] -= delta * (1.0 + noise)
	if wallace["next"] > 0.0:
		return
	wallace["next"] = rng.randf_range(2.0, 3.6)
	# Somewhere nearer, preferably where the player is not looking.
	var want := maxf(dist - rng.randf_range(1.4, 2.4), 1.0)
	var choices: Array[Vector3] = []
	var hidden: Array[Vector3] = []
	for s: Vector3 in rooms[room]["spots"]:
		var d := _flat(s - me)
		if d >= want - 0.6 and d <= want + 0.6:
			choices.append(s)
			if not _seen_at(s):
				hidden.append(s)
	if dist < 3.0:
		# Right behind you, if there is floor there.
		var behind := me + _body.global_transform.basis.z * 1.1
		var origin := _room_node(room).global_position + Vector3(0, 1.3, 0)
		if _clear_line(origin + me, origin + behind):
			hidden.clear()
			hidden.append(behind)
	var pool := hidden if not hidden.is_empty() else choices
	if pool.is_empty():
		return
	_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y)) # Your light dies, and he is elsewhere.
	_place_wallace(room, pool[rng.randi_range(0, pool.size() - 1)], me)


## Elsewhere: he keeps to the rooms next to the player's, and comes in when he hears you.
func _roam() -> void:
	var near := _neighbours(room)
	if near.is_empty():
		return
	var chance := 0.1 + noise * 0.55 + (0.12 if carrying >= 0 else 0.0)
	if wallace["room"] in near and _settle <= 0.0 and rng.randf() < chance:
		_come_in()
		return
	var to: String = near[rng.randi_range(0, near.size() - 1)]
	var info: Dictionary = rooms[to]
	var door := _door_to(to, room)
	if rng.randf() < 0.35 and not door.is_empty():
		# Standing in the doorway that leads to you, facing it.
		_place_wallace(to, door["at"] + door["normal"] * 0.5, door["at"])
	else:
		var spots: Array = info["spots"]
		_place_wallace(to, spots[rng.randi_range(0, spots.size() - 1)])
	_lights_out(OUT_FAR)
	# Something to listen for: a pan, or a drag, from that doorway.
	var here := _door_to(room, to)
	if not here.is_empty() and rng.randf() < 0.6:
		_sound_at(["pans", "drag"][rng.randi_range(0, 1)], here["at"] + Vector3(0, 1.0, 0), -6.0)


func _come_in() -> void:
	var came := wallace["room"] as String
	var door := _door_to(room, came)
	var spot := Vector3.ZERO
	var me := _local_player()
	var inside: Vector3 = door["at"] + door["normal"] * 0.6 if not door.is_empty() else me
	if not door.is_empty() and not _seen_at(inside) and _flat(inside - me) > 3.0:
		spot = inside
	else:
		var best := -1.0
		for s: Vector3 in rooms[room]["spots"]:
			var score := _flat(s - me) + (3.0 if not _seen_at(s) else 0.0)
			if _flat(s - me) > 3.0 and score > best:
				best = score
				spot = s
	_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	_place_wallace(room, spot)
	wallace["next"] = rng.randf_range(2.5, 4.0)
	say("[heavy breathing, close by]")


func _retreat() -> void:
	_lights_out(rng.randf_range(OUT_NEAR.x, OUT_NEAR.y))
	var near := _neighbours(room)
	var to: String = near[rng.randi_range(0, near.size() - 1)]
	var spots: Array = rooms[to]["spots"]
	_place_wallace(to, spots[rng.randi_range(0, spots.size() - 1)])
	wallace["next"] = rng.randf_range(6.0, 9.0)
	_settle = SETTLE_SEC
	_sound_at("drag_away", _door_to(room, to)["at"] + Vector3(0, 1.0, 0), -4.0)


## Whenever Wallace moves, the flashlight dies for a moment, then comes back by itself.
func _lights_out(seconds: float) -> void:
	if not light_on:
		return
	if _blink <= 0.0:
		Sfx.play("flicker", 0.0, -6.0)
	_blink = maxf(_blink, seconds)
	_torch.visible = false
	_spill.visible = false


## His breathing: from him in the same room, through the doorway from next door.
func _place_breath() -> void:
	var where := Vector3.INF
	var db := 0.0
	if over:
		pass
	elif wallace["room"] == room:
		where = _chest() + Vector3(0, 0.3, 0)
	else:
		var door := _door_to(room, wallace["room"])
		if not door.is_empty():
			where = _room_node(room).global_position + door["at"] + Vector3(0, 1.4, 0)
			db = -9.0
	if where == Vector3.INF:
		_breath.stop()
		return
	_breath.global_position = where
	_breath.volume_db = db
	if not _breath.playing:
		_breath.play()


func _sound_at(sound: String, local: Vector3, db: float) -> void:
	var player := AudioStreamPlayer3D.new()
	player.stream = load(Sfx.path(sound))
	player.bus = &"Mic"
	player.unit_size = 3.0
	player.volume_db = db
	_world.add_child(player)
	player.global_position = _room_node(room).global_position + local
	player.finished.connect(player.queue_free)
	player.play()


# --- Crates, notes and the flashlight -------------------------------------------

## What the player is looking at, within reach: a crate, the note, or null.
func looking_at() -> Node3D:
	var from := _camera.global_position
	var to := from - _camera.global_transform.basis.z * REACH
	var query := PhysicsRayQueryParameters3D.create(from, to, 1 | 2 | 4)
	query.exclude = [_body.get_rid()]
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or not (hit["collider"] is Node3D):
		return null
	var thing: Node3D = hit["collider"]
	return thing if thing.has_meta("crate") or thing.has_meta("memo") else null


func use() -> void:
	if over or _cut > 0.0:
		return
	if carrying >= 0:
		if room == "P":
			shelve()
		else:
			say("Take it to the Pantry.")
		return
	var thing := looking_at()
	if thing == null:
		return
	if thing.has_meta("crate"):
		pick_up(int(thing.get_meta("crate")))
	elif thing.has_meta("memo"):
		read_memo()


func pick_up(i: int) -> void:
	var crate: Dictionary = crates[i]
	if carrying >= 0 or crate["done"]:
		return
	carrying = i
	var node: StaticBody3D = crate["node"]
	node.collision_layer = 0
	node.reparent(_camera, false)
	node.position = Vector3(0.3, -0.62, -0.75)
	node.rotation = Vector3(0, 0.2, 0)
	node.scale = Vector3.ONE * 0.8
	noise = minf(noise + 0.12, 1.0)
	Sfx.play("pickup", 0.0, -4.0)


func shelve() -> void:
	if carrying < 0 or room != "P":
		return
	var crate: Dictionary = crates[carrying]
	var node: StaticBody3D = crate["node"]
	var at: Array = rooms["P"]["data"]["items"][placed]
	node.reparent(_room_node("P"), false)
	node.scale = Vector3.ONE
	node.position = b2g(at[0], at[1], at[2])
	node.rotation = Vector3(0, rng.randf_range(-0.5, 0.5), 0)
	crate["done"] = true
	crate["room"] = "P"
	carrying = -1
	placed += 1
	noise = minf(noise + 0.25, 1.0)
	Sfx.play("place", 0.0, -2.0)
	if placed >= job["count"]:
		_win()


func read_memo() -> void:
	if memo_room != room or _memo_node == null:
		return
	if not light_on:
		say("Too dark to read.")
		return
	memo_text = ObjectiveData.MEMOS[0]
	SaveData.add_memo(1, save_path)
	_memo_node.queue_free()
	_memo_node = null
	memo_room = ""
	Sfx.play("paper")


func toggle_light() -> void:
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

func time_left() -> float:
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
	_breath.stop()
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
func tick(delta: float, move := Vector2.ZERO, creeping := false) -> void:
	if over:
		return
	time += delta
	if time_left() <= 0.0:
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
	_walk(delta, move, creeping)
	noise = maxf(noise - 0.08 * delta, 0.0)
	_tick_wallace(delta)
	var door := door_here()
	if not door.is_empty() and move.y > 0.5 and _into(door):
		go_through(door)


## Is the player pushing into the doorway rather than along it?
func _into(door: Dictionary) -> bool:
	var ahead := -_body.global_transform.basis.z
	return ahead.dot(-door["normal"]) > 0.45


func _walk(delta: float, move: Vector2, creeping: bool) -> void:
	var speed := (CREEP if creeping else WALK) * (CARRY_SLOW if carrying >= 0 else 1.0)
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
	if walked <= 0.0:
		return
	noise = minf(noise + walked * (0.04 if creeping else 0.13) * (1.6 if carrying >= 0 else 1.0), 1.0)
	_stride += walked
	var step := 0.75 if creeping else 0.6
	if _stride >= step:
		_stride = 0.0
		Sfx.play("step_slow" if creeping else "step_quick", 0.0, -18.0 if creeping else -10.0)


# --- Input and drawing ----------------------------------------------------------

## The mouse is read here, before the GUI: any Control above this screen (main.gd's
## own root is one) would otherwise take the events and the view would never turn.
func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not paused and not over:
		var turn: Vector2 = event.relative * LOOK * Settings.sensitivity
		_body.rotation.y -= turn.x
		_camera.rotation.x = clampf(_camera.rotation.x - turn.y, -1.35, 1.35)
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and not paused:
		if memo_text != "":
			memo_text = ""
		elif Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif event.button_index == MOUSE_BUTTON_LEFT:
			use()
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if memo_text != "":
			memo_text = ""
			return
		match event.keycode:
			KEY_ESCAPE:
				paused = not paused
				if paused:
					Settings.free_mouse()
				else:
					Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			KEY_F:
				if not paused and not over:
					toggle_light()
			KEY_E:
				if not paused:
					use()


func _physics_process(delta: float) -> void:
	_camcorder.advance(delta)
	_camcorder.set_glitch(1.0 if not _jumpscare.is_empty() or _cut > 0.0 else 0.0)
	if paused or memo_text != "":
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
	tick(delta, move, Input.is_physical_key_pressed(KEY_SHIFT))
	Sfx.ambience(_ambience())
	_prompt = _prompt_now()
	_hud.queue_redraw()


func _ambience() -> Dictionary:
	if over:
		return {}
	var loops := {"roam_loop": -11.0, "camcorder_loop": -22.0, "mic_loop": -19.0}
	if wallace["room"] == room:
		loops["heart_loop"] = -5.0
	return loops


func _prompt_now() -> String:
	if over:
		return ""
	if carrying >= 0 and room == "P":
		return "E   Shelve the crate"
	var door := door_here()
	if not door.is_empty():
		return door["label"] + ("   (locked)" if door["locked"] else "   >")
	var thing := looking_at()
	if thing != null and carrying < 0:
		return "E   Pick up the crate" if thing.has_meta("crate") else "E   Read the note"
	return ""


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
	_text(Vector2(64, 64), job["title"], 26, GOLD)
	var left := ceili(time_left())
	_text(Vector2(330, 64), "Lights on in %d:%02d" % [left / 60, left % 60], 22, RED if left <= 60 else PALE)
	_text(Vector2(64, 92), "%d / %d delivered%s" % [placed, job["count"], "  (carrying one)" if carrying >= 0 else ""], 18, PALE)
	_text(Vector2(966, 64), ObjectiveData.NAMES.get(room, room), 24, PALE)
	_bar(Vector2(64, 110), "Battery", battery / 100.0, Color(0.75, 0.65, 0.3))
	_bar(Vector2(64, 130), "Noise", noise, Color(0.7, 0.25, 0.12))
	hud.draw_circle(VIEW * 0.5, 2.5, Color(PALE, 0.6))
	if _prompt != "":
		_centered(470, _prompt, 20, PALE)
	if time < BRIEF_SEC:
		_centered(190, job["brief"], 22, PALE)
		_centered(222, "Listen for Wallace's breathing. Keep your light on him and he cannot come closer.", 18, GOLD)
		_centered(252, "WASD move    Mouse look    Shift creep quietly    F flashlight    E or click: pick up / shelve    Esc pause", 16, PALE)
	if _caption_time > 0.0 and Settings.shows(caption):
		_centered(574, caption, 22, Color(0.92, 0.9, 0.78))
	if memo_text != "":
		hud.draw_rect(Rect2(290, 190, 700, 300), Color(0.6, 0.55, 0.4))
		hud.draw_multiline_string(ThemeDB.fallback_font, Vector2(330, 250), memo_text,
				HORIZONTAL_ALIGNMENT_LEFT, 620, 22, -1, Color(0.12, 0.09, 0.07))
		hud.draw_string(ThemeDB.fallback_font, Vector2(330, 465), "Click to put it away",
				HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.3, 0.25, 0.2))
	if paused:
		hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, 0.7))
		_centered(350, "PAUSED", 36, PALE)
		_centered(390, "Esc to go on", 18, PALE)


func _text(at: Vector2, text: String, font_size: int, color: Color) -> void:
	_hud.draw_string(ThemeDB.fallback_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _centered(y: float, text: String, font_size: int, color: Color) -> void:
	_hud.draw_string(ThemeDB.fallback_font, Vector2(0, y), text, HORIZONTAL_ALIGNMENT_CENTER, VIEW.x, font_size, color)


func _bar(at: Vector2, label: String, amount: float, color: Color) -> void:
	_text(at + Vector2(0, 10), label, 14, PALE)
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130, 12)), Color(0.12, 0.12, 0.1, 0.9))
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130 * clampf(amount, 0, 1), 12)), color)
