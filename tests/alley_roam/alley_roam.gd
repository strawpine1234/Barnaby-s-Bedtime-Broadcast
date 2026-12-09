extends Node3D
## Walk around the grey Tape 1 alley to test the layout. Not part of the game (tests/ is left out of builds).
## alley.glb comes from blender/barn/alley_export.py. Positions here are in the floor sketch's pixels.

const S := 0.035 ## Metres per sketch pixel, as in alley_blockout.py.
const EYE := 1.55
const WALK := 3.0
const RUN := 6.0
const STEP := 0.34 ## Lanes and gutters are walked onto; stages and counters need a jump.
const JUMP := 4.9 ## About 1.2 m: over the counters.
const START := Vector2(590, 522) ## The guard's chair.

## Camera number: [point, looks at, height, aim height, lens mm], copied from alley_blockout.py.
const CAMS := {
	"1": [Vector2(137, 74), Vector2(230, 175), 2.9, 0.6, 17], "2": [Vector2(476, 102), Vector2(492, 176), 2.9, 0.9, 17],
	"3": [Vector2(1330, 73), Vector2(1215, 185), 2.9, 0.4, 17], "4": [Vector2(1044, 168), Vector2(1285, 330), 3.0, 0.5, 17],
	"5": [Vector2(548, 168), Vector2(655, 250), 2.9, 0.6, 17], "6": [Vector2(530, 402), Vector2(470, 325), 2.9, 0.3, 17],
	"7": [Vector2(550, 404), Vector2(592, 280), 2.8, 0.9, 17], "8": [Vector2(630, 400), Vector2(710, 295), 2.9, 0.7, 17],
	"9": [Vector2(134, 544), Vector2(240, 420), 2.9, 0.6, 17], "10": [Vector2(674, 472), Vector2(775, 540), 2.8, 0.4, 22],
	"11": [Vector2(1332, 542), Vector2(1190, 420), 2.9, 0.5, 17], "12": [Vector2(343, 165), Vector2(435, 262), 2.9, 0.4, 17],
	"13": [Vector2(815, 452), Vector2(722, 418), 2.8, 0.3, 20], "14": [Vector2(521, 424), Vector2(521, 468), -0.28, -1.0, 17],
}
## Every spot: [point, floor height]. STOPS in alley_routes.py, plus the four homes.
const SPOTS := {
	"STAGE": [Vector2(1313, 330), 0.6], "PERCH": [Vector2(491, 174), 0.4], "KENNEL": [Vector2(1219, 524), 0.05],
	"B1": [Vector2(1297, 146), 0.0], "B2": [Vector2(1135, 253), 0.12], "B3": [Vector2(677, 272), 0.0],
	"B4": [Vector2(702, 236), 0.0], "B5": [Vector2(574, 272), 0.0],
	"S1": [Vector2(1230, 128), 0.0], "S2": [Vector2(189, 212), 0.0], "S3": [Vector2(298, 428), 0.0],
	"S4": [Vector2(510, 350), 0.0], "S5": [Vector2(399, 259), 0.0], "S6": [Vector2(608, 280), 0.0],
	"R1": [Vector2(241, 126), 0.0], "R2": [Vector2(162, 441), 0.0], "R3": [Vector2(467, 466), 0.0],
	"H1": [Vector2(848, 532), 0.0], "H2": [Vector2(886, 447), 0.0], "H3": [Vector2(771, 404), 0.0], "H4": [Vector2(521, 465), -1.4],
}
## Area names for the screen, first match wins.
const AREAS := [
	["Guard post", Rect2(494, 412, 172, 138)], ["Staff hallway", Rect2(538, 258, 85, 154)],
	["Break room", Rect2(538, 159, 213, 99)], ["Maintenance", Rect2(332, 159, 206, 117)],
	["Kitchen", Rect2(332, 276, 206, 136)], ["Shoe & ball rental", Rect2(623, 258, 128, 154)],
	["Pin & ball storage", Rect2(666, 464, 209, 86)], ["Main stage", Rect2(1288, 252, 52, 153)],
	["Bowling lanes", Rect2(815, 64, 525, 366)], ["Arcade", Rect2(128, 64, 150, 175)],
	["Prize counter", Rect2(128, 380, 140, 170)], ["Main entrance", Rect2(268, 430, 226, 120)],
]
## Where you stand to hold each one.
const SLAB_AT := Vector2(584, 426)
const SHUTTER_AT := Vector2(500, 466)
## Office mode: the things you shut by clicking and holding on them, by the name of the model the crosshair is on.
const CLICKABLE := {
	"al_drop_door": "slab", "al_gate_header": "slab",
	"al_shutter": "shutter", "al_shutter_hood": "shutter", "al_hatch_out_lid": "hatch",
}
const CLICK_RANGE := 8.0
const CLOSE_SPEED := 0.25 ## They shut at a quarter of BarnConfig's drop speed (75% slower); lifting is as before.
const HATCH_OPEN_DEG := 17.0 ## How far the out hatch's lid stands open in alley.glb.
const LOOK_YAW := Vector2(-100.0, 85.0) ## Degrees right and left of straight ahead you can turn in the office.
const LOOK_PITCH := Vector2(-50.0, 35.0)

var player: CharacterBody3D
var head: Camera3D
var cams := {}
var top: Camera3D
var cam_tags: Array[Label3D] = []
var figures := Node3D.new()
var ceiling: Array[Node] = []
var marker: MeshInstance3D
var info: Label
var prompt: Label
var help: Label
var view := "walk" ## walk, cams, map
var cam := "1"
var env: Environment
var lamps: Node3D
var flat: Node3D
var lit := true
var night := false ## Every light turned down to AlleyLights.NIGHT.
var world: Node3D
var torch: SpotLight3D ## The flashlight, carried in night mode.
var torch_on := true
var clicker: AudioStreamPlayer ## The flashlight's switch.
var slab: Node3D
var shutter: Node3D
var slab_pos := 0.0 ## 0 open, 1 shut.
var shutter_pos := 0.0
var lid: Node3D ## The out hatch's lid, in the guard post.
var lid_pos := 0.0
var lid_open: Basis
var lid_shut: Basis
var office := false ## K: sat in the chair, looking round with the mouse, shutting things by looking at them.
var yaw := 0.0 ## Radians, office only.
var pitch := 0.0
var cross: Label
var grabbed := "" ## What the left mouse button is holding down in the office.
var _seen := ""
var _seen_timer := 0.0


## Sketch pixels and a height to world metres (Blender's north, +Y, is -Z here).
static func at(p: Vector2, y := 0.0) -> Vector3:
	return Vector3((p.x - 584.0) * S, y, (p.y - 307.0) * S)


func _ready() -> void:
	_build_world()
	_build_player()
	_build_cameras()
	_build_figures()
	_build_hud()
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _paint(color: Color, unshaded := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.9
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m


func _box(parent: Node, centre: Vector3, size: Vector3, color: Color, unshaded := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _paint(color, unshaded)
	mi.mesh = mesh
	mi.position = centre
	parent.add_child(mi)
	return mi


func _build_world() -> void:
	var alley: Node3D = load("res://tests/alley_roam/alley.glb").instantiate()
	add_child(alley)
	world = alley
	for mi: MeshInstance3D in alley.find_children("*", "MeshInstance3D", true, false):
		if mi.name.begins_with("al_ceilcov"):
			ceiling.append(mi) # Hidden on the map; nothing to bump into.
		elif not mi.name.begins_with("al_floorcov") and not mi.name.begins_with("al_doorcurtain") and not mi.name.begins_with("al_lamp_"): # Floor coverings, cloth you brush past, light fittings.
			mi.create_convex_collision()
	slab = alley.find_child("al_drop_door", true, false)
	shutter = alley.find_child("al_shutter", true, false) # Both slide straight down: the door 2.15 m, the shutter 1.5 m.
	# The lid turns about the hinge pin, which is its node's origin; Blender's +Y is -Z here.
	lid = alley.find_child("al_hatch_out_lid", true, false)
	lid_open = lid.transform.basis
	lid_shut = Basis((lid_open * Vector3(0, 0, -1)).normalized(), deg_to_rad(HATCH_OPEN_DEG)) * lid_open

	AlleyLights.quality(get_viewport())
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.025)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	lamps = AlleyLights.build(self, alley, at(SPOTS["STAGE"][0], 0.9))
	flat = Node3D.new() # The old even light, to compare against with L.
	add_child(flat)
	for turn: Vector3 in [Vector3(-55, 35, 0), Vector3(-30, -140, 0)]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = turn
		sun.light_energy = 0.55 if turn.y > 0 else 0.25
		flat.add_child(sun)
	set_lit(true)


## The alley's own lamps and shadows, or the flat light it had before.
func set_lit(on: bool) -> void:
	lit = on
	lamps.visible = on
	flat.visible = not on
	if on:
		AlleyLights.environment(env)
	else:
		env.ambient_light_color = Color(0.75, 0.77, 0.85)
		env.ambient_light_energy = 0.45
		env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		env.ssao_enabled = false
		env.glow_enabled = false
	AlleyLights.night(lamps, world, env, night and on, on)
	_show_torch()


## Night mode, in the alley's own lighting (so it also leaves the flat light).
func set_night(on: bool) -> void:
	night = on
	set_lit(true)


func _build_player() -> void:
	player = CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.25
	capsule.height = 1.7
	shape.shape = capsule
	shape.position.y = 0.85
	player.add_child(shape)
	player.floor_snap_length = 0.4
	head = Camera3D.new()
	head.position.y = EYE
	head.fov = 70
	head.near = 0.05
	player.add_child(head)
	torch = SpotLight3D.new()
	torch.position = Vector3(0.2, -0.2, -0.05) # Held low on the right, so its shadows show.
	torch.rotation_degrees = Vector3(1.2, 1.4, 0) # Aimed back to the middle of the view.
	torch.light_color = Color(1.0, 0.95, 0.84)
	torch.light_energy = 1.25
	torch.spot_range = 14.0
	torch.spot_angle = 27.0
	torch.spot_angle_attenuation = 1.4
	torch.spot_attenuation = 0.8
	torch.shadow_enabled = true
	torch.shadow_bias = 0.03
	torch.visible = false
	head.add_child(torch)
	clicker = AudioStreamPlayer.new()
	clicker.volume_db = -6.0
	add_child(clicker)
	add_child(player)
	go_to_post()
	head.make_current()


## Only while walking at night: it is in your hand, not on the cameras or the map.
func _show_torch() -> void:
	if torch:
		torch.visible = torch_on and night and lit and view == "walk"


## After N or T: the switch is heard only when the flashlight really went on or off.
func _click(was_on: bool) -> void:
	if torch.visible != was_on:
		clicker.stream = preload("res://tests/alley_roam/torch_on.wav") if torch.visible else preload("res://tests/alley_roam/torch_off.wav")
		clicker.play()


## Back to the guard's chair, facing the slab door.
func go_to_post() -> void:
	player.position = at(START, 0.02)
	player.velocity = Vector3.ZERO
	player.rotation = Vector3.ZERO
	head.rotation = Vector3.ZERO
	yaw = 0.0
	pitch = 0.0


## K: sit in the chair and look round with the mouse, or get up and walk.
func set_office(on: bool) -> void:
	office = on
	grabbed = ""
	if on:
		go_to_post()
		pitch = deg_to_rad(-30.0) # Eyes on the desk, so nothing is held until you look up at it.
		head.rotation.x = pitch
		set_view("walk")
		if DisplayServer.get_name() != "headless":
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Turn your head in the office, within what a seated guard can do.
func look_by(dx: float, dy: float) -> void:
	yaw = clampf(yaw - dx, deg_to_rad(LOOK_YAW.x), deg_to_rad(LOOK_YAW.y))
	pitch = clampf(pitch - dy, deg_to_rad(LOOK_PITCH.x), deg_to_rad(LOOK_PITCH.y))
	player.rotation.y = yaw
	head.rotation.x = pitch


## What the crosshair is directly on: "slab", "shutter", "hatch" or "".
func aim() -> String:
	var from := head.global_position
	var query := PhysicsRayQueryParameters3D.create(from, from - head.global_transform.basis.z * CLICK_RANGE)
	query.exclude = [player.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return ""
	var node: Node = hit.collider
	while node and node != self:
		if CLICKABLE.has(String(node.name)):
			return CLICKABLE[String(node.name)]
		node = node.get_parent()
	return ""


func _build_cameras() -> void:
	for n: String in CAMS:
		var d: Array = CAMS[n]
		var c := Camera3D.new()
		c.keep_aspect = Camera3D.KEEP_WIDTH
		c.fov = rad_to_deg(2.0 * atan(18.0 / d[4]))
		c.near = 0.05
		add_child(c)
		c.look_at_from_position(at(d[0], d[2]), at(d[1], d[3]))
		cams[n] = c
		var tag := Label3D.new()
		tag.text = "CAM %s" % n
		tag.pixel_size = 0.003
		tag.font_size = 48
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.modulate = Color(0.85, 0.55, 1.0)
		if n != "14":
			# Just under the camera, so a camera never looks into its own tag.
			tag.position = at(d[0], 2.45)
			tag.layers = 2
			cam_tags.append(tag)
			# On the map the number sits a little way along the view, so neighbours like 6 and 7 part.
			tag.set_meta("here", tag.position)
			tag.set_meta("map", at(d[0] + (d[1] - d[0]).normalized() * 26.0, 3.5))
			add_child(tag)
	for c: Camera3D in cams.values():
		c.cull_mask &= ~2
	top = Camera3D.new()
	top.projection = Camera3D.PROJECTION_ORTHOGONAL
	top.keep_aspect = Camera3D.KEEP_WIDTH
	top.size = 44.0
	add_child(top)
	top.look_at_from_position(at(Vector2(734, 307), 30), at(Vector2(734, 307)), Vector3(0, 0, -1))
	marker = _box(self, Vector3.ZERO, Vector3(0.35, 0.1, 0.9), Color(1, 1, 1), true)
	marker.visible = false


func _build_figures() -> void:
	add_child(figures)
	var colours := {"B": Color(0.1, 0.5, 0.95), "S": Color(0.95, 0.3, 0.6), "R": Color(0.95, 0.75, 0.05), "H": Color(0.15, 0.8, 0.35)}
	var heights := {"B": 1.56, "S": 1.10, "R": 1.07, "H": 0.93}
	var homes := {"STAGE": [["B", Vector2(1313, 330)], ["S", Vector2(1313, 292)]], "PERCH": [["R", Vector2(491, 174)]], "KENNEL": [["H", Vector2(1219, 524)]]}
	for spot: String in SPOTS:
		var floor_y: float = SPOTS[spot][1]
		for entry: Array in homes.get(spot, [[spot[0], SPOTS[spot][0]]]):
			var who: String = entry[0]
			var base := at(entry[1], floor_y)
			var h: float = heights[who]
			var col: Color = colours[who]
			if who == "H":
				var along := Vector3(0, 0, 1) if spot == "H4" else Vector3(1, 0, 0)
				var side := Vector3(along.z, 0, along.x)
				_box(figures, base + Vector3(0, 0.48, 0), along * 0.72 + side * 0.34 + Vector3(0, 0.3, 0), col)
				_box(figures, base + along * 0.38 + Vector3(0, 0.76, 0), Vector3(0.24, 0.26, 0.24), col)
				for u: float in [-0.26, 0.26]:
					for v: float in [-0.11, 0.11]:
						_box(figures, base + along * u + side * v + Vector3(0, 0.17, 0), Vector3(0.09, 0.34, 0.09), col)
			else:
				for part: Array in [[0.37, 0.74, 0.17, 0.22], [0.87, 0.26, 0.14, 0.17]]:
					var mi := MeshInstance3D.new()
					var mesh := CylinderMesh.new()
					mesh.height = h * part[1]
					mesh.top_radius = part[2]
					mesh.bottom_radius = part[3]
					mesh.material = _paint(col)
					mi.mesh = mesh
					mi.position = base + Vector3(0, h * part[0], 0)
					figures.add_child(mi)
			var tag := Label3D.new()
			tag.text = spot if spot.length() == 2 else {"B": "Barnaby", "S": "Sally", "R": "Ricky", "H": "Hank"}[who]
			tag.pixel_size = 0.004
			tag.font_size = 48
			tag.outline_size = 12
			tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			tag.position = base + Vector3(0, h + 0.2, 0)
			figures.add_child(tag)


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	info = Label.new()
	info.position = Vector2(20, 14)
	prompt = Label.new()
	prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	prompt.position = Vector2(440, 610)
	prompt.size = Vector2(400, 30)
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	help = Label.new()
	help.position = Vector2(20, 686)
	cross = Label.new()
	cross.text = "+"
	cross.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	cross.visible = false
	for l: Label in [info, prompt, help, cross]:
		l.add_theme_color_override("font_outline_color", Color.BLACK)
		l.add_theme_constant_override("outline_size", 6)
		l.add_theme_font_size_override("font_size", 18)
		layer.add_child(l)


func set_view(v: String) -> void:
	view = v
	for tiles: MeshInstance3D in ceiling:
		tiles.visible = v != "map"
	marker.visible = v == "map"
	for tag in cam_tags:
		tag.position = tag.get_meta("map" if v == "map" else "here")
		tag.pixel_size = 0.012 if v == "map" else 0.003
		tag.no_depth_test = v == "map"
	match v:
		"walk": head.make_current()
		"cams": cams[cam].make_current()
		"map": top.make_current()
	_show_torch()


func show_cam(id: String) -> void:
	if cams.has(id):
		cam = id
		set_view("cams")


func _step_cam(by: int) -> void:
	show_cam(str(wrapi(int(cam) - 1 + by, 0, CAMS.size()) + 1))


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and office and view == "walk":
		if not event.pressed:
			grabbed = ""
		elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			grabbed = aim() # Only what you click on directly; a click on the wall holds nothing.
	if event is InputEventMouseMotion and view == "walk" and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if office:
			look_by(event.relative.x * 0.0025, event.relative.y * 0.0025)
		else:
			player.rotate_y(-event.relative.x * 0.0025)
			head.rotation.x = clampf(head.rotation.x - event.relative.y * 0.0025, -1.45, 1.45)
	elif event is InputEventMouseButton and event.pressed:
		if view == "cams":
			_step_cam(1 if event.button_index == MOUSE_BUTTON_LEFT else -1)
		else:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_TAB: set_view("walk" if view == "cams" else "cams")
			KEY_M: set_view("walk" if view == "map" else "map")
			KEY_F: figures.visible = not figures.visible
			KEY_L: set_lit(not lit)
			KEY_N:
				var was := torch.visible
				set_night(not night)
				_click(was)
			KEY_T:
				if night and lit and view == "walk": # Nothing to switch otherwise.
					var was := torch.visible
					torch_on = not torch_on
					_show_torch()
					_click(was)
			KEY_K: set_office(not office)
			KEY_R:
				go_to_post()
				set_view("walk")
			KEY_RIGHT, KEY_D:
				if view == "cams": _step_cam(1)
			KEY_LEFT, KEY_A:
				if view == "cams": _step_cam(-1)
			_:
				var n: int = event.physical_keycode - KEY_0
				if view == "cams" and n >= 0 and n <= 9:
					show_cam(str(10 if n == 0 else n))


## "slab", "shutter" or "" for what is within reach.
func in_reach() -> String:
	var here := Vector2(player.position.x, player.position.z)
	for pair: Array in [["slab", SLAB_AT], ["shutter", SHUTTER_AT]]:
		var p := at(pair[1])
		if here.distance_to(Vector2(p.x, p.z)) < 1.1:
			return pair[0]
	return ""


## Cameras that have you in the picture with nothing in the way.
func seen_by() -> PackedStringArray:
	var out := PackedStringArray()
	var chest := player.position + Vector3(0, 1.1, 0)
	var space := get_world_3d().direct_space_state
	for n: String in cams:
		var c: Camera3D = cams[n]
		if not c.is_position_in_frustum(chest):
			continue
		var ray := PhysicsRayQueryParameters3D.create(c.position, chest)
		ray.exclude = [player.get_rid()]
		if space.intersect_ray(ray).is_empty():
			out.append(n)
	return out


func area() -> String:
	var px := Vector2(player.position.x / S + 584.0, player.position.z / S + 307.0)
	for a: Array in AREAS:
		if a[1].has_point(px):
			return a[0]
	return "Walkway"


func _physics_process(delta: float) -> void:
	var dir := Vector2.ZERO
	if view == "walk" and not office:
		dir.x = float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
		dir.y = float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))
	var speed := RUN if Input.is_physical_key_pressed(KEY_SHIFT) else WALK
	var move := player.transform.basis * Vector3(dir.x, 0, dir.y).normalized() * speed
	player.velocity.x = move.x
	player.velocity.z = move.z
	if not player.is_on_floor():
		player.velocity.y -= 9.8 * delta
	elif view == "walk" and not office and Input.is_physical_key_pressed(KEY_SPACE):
		player.velocity.y = JUMP
	# Step up onto anything low.
	var ahead := Vector3(move.x, 0, move.z) * delta
	if player.is_on_floor() and ahead != Vector3.ZERO and player.test_move(player.transform, ahead) \
			and not player.test_move(player.transform.translated(Vector3(0, STEP, 0)), ahead):
		player.position.y += STEP
	player.move_and_slide()

	var reach := ""
	if view == "walk":
		reach = aim() if office else in_reach()
	if not office or view != "walk":
		grabbed = ""
	var holding := (grabbed if office else reach) if (office or Input.is_physical_key_pressed(KEY_E)) else "" # In the office you hold what you clicked on.
	slab_pos = _toward(slab_pos, holding == "slab", BarnConfig.DOOR_DROP_PER_SEC * CLOSE_SPEED, BarnConfig.DOOR_LIFT_PER_SEC, delta)
	shutter_pos = _toward(shutter_pos, holding == "shutter", BarnConfig.SHUTTER_DROP_PER_SEC * CLOSE_SPEED, BarnConfig.SHUTTER_LIFT_PER_SEC, delta)
	if not slab.has_meta("up"):
		slab.set_meta("up", slab.position.y)
	slab.position.y = float(slab.get_meta("up")) - 2.15 * slab_pos
	shutter.position.y = -1.5 * shutter_pos
	lid_pos = _toward(lid_pos, holding == "hatch", BarnConfig.SHUTTER_DROP_PER_SEC * CLOSE_SPEED, BarnConfig.SHUTTER_LIFT_PER_SEC, delta)
	lid.transform.basis = lid_open.slerp(lid_shut, lid_pos)

	marker.position = player.position + Vector3(0, 4.0, 0)
	marker.rotation.y = player.rotation.y
	_seen_timer -= delta
	if _seen_timer <= 0.0:
		_seen_timer = 0.2
		_seen = ", ".join(seen_by())
	var names := {"slab": "slab door", "shutter": "window shutter", "hatch": "out hatch"}
	if office and grabbed != "":
		prompt.text = "Shutting the %s" % names[grabbed]
	elif reach == "":
		prompt.text = ""
	elif office:
		prompt.text = "Click and hold the %s" % names[reach]
	else:
		prompt.text = "Hold E: %s" % names[reach]
	cross.visible = office and view == "walk"
	match view:
		"walk":
			info.text = "%s%s\nCameras that see you: %s" % ["OFFICE   " if office else "", area(), _seen if _seen != "" else "none"]
			if office:
				help.text = "Mouse look   click and hold the door, window shutter or hatch to shut it   Tab cameras   K get up   N night%s   Esc mouse" % ("   T flashlight" if night and lit else "")
			else:
				help.text = "WASD walk   Shift run   Space jump   Tab cameras   M map   F figures   L lights   N night%s   K office   R post   Esc mouse" % ("   T flashlight" if night and lit else "")
		"cams":
			info.text = "CAMERA %s  %s" % [cam, BarnConfig.ROOMS[cam]]
			help.text = "Click or A / D to change camera   1-9, 0 jump to one   Tab back to walking   F figures   L lights   N night"
		"map":
			info.text = "MAP: you are the white mark (%s)" % area()
			help.text = "M back to walking   F figures"


func _toward(value: float, held: bool, drop: float, lift: float, delta: float) -> float:
	return move_toward(value, 1.0 if held else 0.0, (drop if held else lift) * delta)
