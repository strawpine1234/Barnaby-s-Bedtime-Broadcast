class_name AlleyWorld
extends Node3D
## The Tape 1 bowling alley in 3D: the building and its lights, the guard post's door, shutter and hatch lid,
## the fourteen cameras and the animatronics at their spots. The night (scripts/barn_view.gd) and the
## walkthrough (tests/alley_roam) are both built on it. alley.glb comes from blender/barn/alley_export.py.
## Positions here are in the floor sketch's pixels.

## Walk around the grey Tape 1 alley to test the layout. Not part of the game (tests/ is left out of builds).
## alley.glb comes from blender/barn/alley_export.py. Positions here are in the floor sketch's pixels.
const S := 0.035 ## Metres per sketch pixel, as in alley_blockout.py.
const EYE := 1.55
const START := Vector2(590, 486) ## The guard's chair.
## Camera number: [point, looks at, height, aim height, lens mm], copied from alley_blockout.py.
const CAMS := {
	"1": [Vector2(137, 74), Vector2(230, 175), 2.9, 0.6, 17], "2": [Vector2(476, 102), Vector2(492, 176), 2.9, 0.9, 17],
	"3": [Vector2(1330, 73), Vector2(1215, 185), 2.9, 0.4, 17], "4": [Vector2(1044, 168), Vector2(1285, 330), 3.0, 0.5, 17],
	"5": [Vector2(548, 168), Vector2(655, 250), 2.9, 0.6, 17], "6": [Vector2(478, 405), Vector2(476, 322), 2.9, 0.3, 17],
	"7": [Vector2(550, 404), Vector2(590, 325), 2.8, 0.9, 17], "8": [Vector2(630, 400), Vector2(710, 295), 2.9, 0.7, 17],
	"9": [Vector2(134, 544), Vector2(240, 420), 2.9, 0.6, 17], "10": [Vector2(674, 472), Vector2(775, 540), 2.8, 0.4, 22],
	"11": [Vector2(1332, 542), Vector2(1190, 420), 2.9, -5.2, 17], "12": [Vector2(343, 165), Vector2(435, 262), 2.9, 0.4, 17],
	"13": [Vector2(815, 452), Vector2(722, 418), 2.8, 0.3, 20], "14": [Vector2(521, 424), Vector2(521, 468), -0.28, -1.0, 17],
}
## Every spot: [point, floor height]. STOPS in alley_routes.py, plus the four homes.
const SPOTS := {
	"STAGE": [Vector2(1313, 330), 0.6], "PERCH": [Vector2(491, 174), 0.4], "KENNEL": [Vector2(1219, 524), 0.05],
	"DOOR": [Vector2(584, 390.4), 0.0], # Right outside the drop door.
	"B1": [Vector2(1297, 146), 0.0], "B2": [Vector2(1135, 253), 0.12], "B3": [Vector2(677, 272), 0.0],
	"B4": [Vector2(702, 236), 0.0], "B5": [Vector2(477, 240), 0.0],
	"S1": [Vector2(1230, 128), 0.0], "S2": [Vector2(189, 212), 0.0], "S3": [Vector2(298, 428), 0.0],
	"S4": [Vector2(510, 350), 0.0], "S5": [Vector2(399, 259), 0.0], "S6": [Vector2(606, 350), 0.0],
	"R1": [Vector2(241, 126), 0.0], "R2": [Vector2(162, 441), 0.0], "R3": [Vector2(488.6, 464.5), 0.0],
	"H1": [Vector2(848, 532), 0.0], "H2": [Vector2(886, 447), 0.0], "H3": [Vector2(771, 404), 0.0], "H4": [Vector2(521, 465), -1.4],
}
## Office mode: the things you shut by clicking and holding on them, by the name of the model the crosshair is on.
## Area names for the screen, first match wins.
const AREAS := [
	["Guard post", Rect2(494, 412, 172, 138)], ["Staff hallway", Rect2(538, 258, 85, 154)],
	["Break room", Rect2(538, 159, 213, 99)], ["Maintenance", Rect2(332, 159, 206, 117)],
	["Kitchen", Rect2(332, 276, 206, 136)], ["Shoe & ball rental", Rect2(623, 258, 128, 154)],
	["Pin & ball storage", Rect2(666, 464, 209, 86)], ["Main stage", Rect2(1288, 252, 52, 153)],
	["Bowling lanes", Rect2(815, 64, 525, 366)], ["Arcade", Rect2(128, 64, 150, 175)],
	["Prize counter", Rect2(128, 380, 140, 170)], ["Main entrance", Rect2(268, 430, 226, 120)],
]
const CLICKABLE := {
	"al_drop_door": "slab", "al_gate_header": "slab",
	"al_shutter": "shutter", "al_shutter_hood": "shutter", "al_hatch_out_lid": "hatch",
}
const CLICK_RANGE := 8.0
const TORCH_LIGHT := 0.25 ## The strength of your flashlight: very, very weak.
const CAM_LIGHT := 0.18 ## And of a camera's beam.
## Where the moth stands, in sketch pixels: his lurk spots are circled regions that only the camera of that number shows.
const MOTH_AT := {"5": Vector2(635, 250), "6": Vector2(501, 353), "9": Vector2(334, 533), "10": Vector2(780, 473),
		"12": Vector2(377, 272), "hall": Vector2(584, 372), "window": Vector2(479.0, 466.5)}
const HATCH_OPEN_DEG := 17.0 ## How far the out hatch's lid stands open in alley.glb.
const LOOK_YAW := Vector2(-140.0, 100.0) ## Degrees right and left of straight ahead you can turn in the office.
const LOOK_PITCH := Vector2(-50.0, 35.0)
var player: CharacterBody3D
var head: Camera3D
var cams := {}
var figures := Node3D.new()
var ceiling: Array[Node] = []
var view := "walk" ## walk, cams, map
var cam := "1"
var env: Environment
var lamps: Node3D
var flat: Node3D
var lit := true
var cam_light: SpotLight3D
var night := false ## Every light turned down to AlleyLights.NIGHT.
var world: Node3D
var torch: SpotLight3D ## The flashlight, carried in night mode.
var torch_on := true
var clicker: AudioStreamPlayer ## The flashlight's switch.
var slab: Node3D
var shutter: Node3D
var lid: Node3D ## The out hatch's lid, in the guard post.
var lid_open: Basis
var lid_shut: Basis
var yaw := 0.0 ## Radians, office only.
var pitch := 0.0
var day_rooms: Array = [] ## When not empty, a day shift lights only these rooms (AlleyLights.ROOMS).
var moth: Node3D ## The fifth one (nights 5 and 6): placed by place_moth, hidden while away.
var fig_groups: Array = [] ## [group, who letter, spot, model, name tag] for every figure.


## Sketch pixels and a height to world metres (Blender's north, +Y, is -Z here).
static func at(p: Vector2, y := 0.0) -> Vector3:
	return Vector3((p.x - 584.0) * S, y, (p.y - 307.0) * S)


func _ready() -> void:
	_build_world()
	_build_player()
	_build_cameras()
	_build_figures()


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


## Ricky at the window, pecking the glass. `timer` is the seconds until his next peck (the sim's countdown): he draws his
## head back and opens his beak as it runs out, strikes the moment it reaches 0 (start_peck() is called then), and
## recoils; in between he bobs and cocks his head. Joints are turned on top of the pose he was given at his spot.
const WIND_UP := 0.3 ## Seconds before a peck that the head starts to go back.
const STRIKE_SEC := 0.07
const RECOIL_SEC := 0.3
var _since_peck := 9.0
var _bird: Dictionary = {}
var _bird_clock := 0.0

## A joint's rest transform turned by `turn` about the joint's own origin (a joint sits at its pivot in its parent's space).
func _about(rest: Transform3D, turn: Basis) -> Transform3D:
	return Transform3D(turn, rest.origin - turn * rest.origin) * rest


func start_peck() -> void:
	_since_peck = 0.0


func tick_window_ricky(delta: float, timer: float) -> void:
	if _bird.is_empty():
		for entry: Array in fig_groups:
			if entry[1] == "R" and entry[2] == "R3":
				var body: Node3D = entry[3]
				_bird = {"group": entry[0]}
				for part: String in ["neck", "jaw", "arm_l", "arm_r", "root"]:
					var joint: Node3D = body.find_child("j_" + part, true, false)
					_bird[part] = joint
					_bird[part + "_rest"] = joint.transform
		if _bird.is_empty():
			return
	if not (_bird["group"] as Node3D).visible:
		return
	_bird_clock += delta
	_since_peck += delta
	var back := 0.0 # How far the wind-up has got, 0 to 1.
	var hit := 0.0 # 0 resting, 1 beak on the glass.
	if _since_peck < STRIKE_SEC:
		hit = _since_peck / STRIKE_SEC
		back = 1.0 - hit
	elif _since_peck < STRIKE_SEC + RECOIL_SEC:
		var r := (_since_peck - STRIKE_SEC) / RECOIL_SEC
		hit = 1.0 - r * r * (3.0 - 2.0 * r)
	else:
		back = smoothstep(WIND_UP, 0.0, timer)
	var bob := sin(_bird_clock * 7.0) * 0.07 * (1.0 - back) * (1.0 - hit)
	var cock := sin(_bird_clock * 2.3) * 0.18 * (1.0 - back) * (1.0 - hit)
	var pitch := -0.55 * back + 0.4 * hit + bob
	var neck: Node3D = _bird["neck"]
	neck.transform = _about(_bird["neck_rest"], Basis(Vector3.BACK, cock) * Basis(Vector3.RIGHT, pitch))
	var jaw: Node3D = _bird["jaw"]
	jaw.transform = _about(_bird["jaw_rest"], Basis(Vector3.RIGHT, 0.5 * back * back))
	var flare := 0.35 * back + 0.25 * hit
	for side: float in [-1.0, 1.0]:
		var arm: Node3D = _bird["arm_l" if side < 0.0 else "arm_r"]
		arm.transform = _about(_bird["arm_%s_rest" % ("l" if side < 0.0 else "r")], Basis(Vector3.BACK, side * flare))
	var root: Node3D = _bird["root"]
	var lean := Basis(Vector3.RIGHT, 0.14 * hit - 0.08 * back)
	var hip := Vector3(0, 0.5, 0)
	root.transform = Transform3D(lean, hip - lean * hip) * (_bird["root_rest"] as Transform3D)


## A small digital clock on the guard's desk, at its left end, left of the keyboard and turned to face the chair: its green
## digits show the time of the night (12:00 AM to 6:00 AM). set_clock() updates it; until then it stays hidden.
const CLOCK_AT := Vector2(554.2, 469.5)
var desk_clock: Node3D
var _clock_text: Label3D

func _build_desk_clock() -> void:
	desk_clock = Node3D.new()
	desk_clock.name = "al_deskclock"
	desk_clock.position = at(CLOCK_AT, 0.76)
	desk_clock.rotation.y = deg_to_rad(28.0)
	desk_clock.scale = Vector3.ONE * 1.35
	desk_clock.visible = false
	add_child(desk_clock)
	var case := StandardMaterial3D.new()
	case.albedo_color = Color(0.1, 0.1, 0.11)
	case.roughness = 0.5
	var body := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.15, 0.055, 0.07)
	box.material = case
	body.mesh = box
	body.position.y = 0.0275
	desk_clock.add_child(body)
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.02, 0.05, 0.03)
	var window := MeshInstance3D.new()
	var pane := BoxMesh.new()
	pane.size = Vector3(0.125, 0.032, 0.004)
	pane.material = glass
	window.mesh = pane
	window.position = Vector3(0, 0.0285, 0.0355)
	desk_clock.add_child(window)
	for x: float in [-0.055, 0.055]: # Two little feet.
		var foot := MeshInstance3D.new()
		var peg := BoxMesh.new()
		peg.size = Vector3(0.02, 0.006, 0.05)
		peg.material = case
		foot.mesh = peg
		foot.position = Vector3(x, -0.002, 0.0)
		desk_clock.add_child(foot)
	_clock_text = Label3D.new()
	_clock_text.pixel_size = 0.00042
	_clock_text.font_size = 64
	_clock_text.outline_size = 0
	_clock_text.modulate = Color(0.45, 1.0, 0.55)
	_clock_text.shaded = false
	_clock_text.position = Vector3(0, 0.0285, 0.0382)
	desk_clock.add_child(_clock_text)


## Show the clock at this many seconds into the night (an hour is BarnConfig.HOUR_LENGTH_SEC long).
func set_clock(seconds: float) -> void:
	if desk_clock == null:
		return
	desk_clock.visible = true
	var hours := minf(seconds / BarnConfig.HOUR_LENGTH_SEC, 6.0)
	var h := int(hours)
	var m := int((hours - h) * 60.0)
	_clock_text.text = "%d:%02d AM" % [12 if h == 0 else h, m]


## A wooden cover strip over the join where the arcade's planks meet the carpet of the corridor north of the
## maintenance room (sketch x = 332, y 64 to 159), with a rounded edge each side so nothing catches the eye.
func _build_threshold() -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_texture = load("res://assets/alley/alley_floor_counter_wood.png")
	wood.albedo_color = Color(1.0, 0.9, 0.8)
	wood.roughness = 0.65
	var from := at(Vector2(332, 64), 0.0)
	var to := at(Vector2(332, 159), 0.0)
	var length := absf(to.z - from.z)
	var mid := (from + to) / 2.0
	var holder := Node3D.new()
	holder.name = "al_threshold"
	holder.position = mid
	add_child(holder)
	for part: Array in [[0.17, 0.014, 0.0], [0.12, 0.012, 0.014]]: # width, height, bottom
		var mesh := BoxMesh.new()
		mesh.size = Vector3(part[0], part[1], length)
		mesh.material = wood
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.position.y = part[2] + part[1] / 2.0
		holder.add_child(mi)
	for k in [-1, 1]: # A rounded nosing down each long edge.
		var round_ := CylinderMesh.new()
		round_.top_radius = 0.013
		round_.bottom_radius = 0.013
		round_.height = length
		round_.radial_segments = 8
		round_.material = wood
		var rod := MeshInstance3D.new()
		rod.mesh = round_
		rod.rotation_degrees = Vector3(90, 0, 0)
		rod.position = Vector3(0.06 * k, 0.026, 0.0)
		holder.add_child(rod)


## The window's dirt, on one flat sheet filling the opening. Unlit, so it can't glare.
func _build_grime(box: AABB) -> void:
	var sheet := QuadMesh.new()
	sheet.size = Vector2(box.size.z, box.size.y)
	var m := _paint(Color.WHITE, true)
	m.albedo_texture = ImageTexture.create_from_image(_grime_picture())
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	sheet.material = m
	var mi := MeshInstance3D.new()
	mi.name = "Grime"
	mi.mesh = sheet
	mi.position = box.get_center()
	mi.rotation.y = PI / 2.0 # Facing into the guard post.
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


## Old glass: dirt gathered along the sill and into the corners, wiped smears, runs and specks.
static func _grime_picture() -> Image:
	var w := 512
	var h := 286
	var cloud := FastNoiseLite.new()
	cloud.seed = 1983
	cloud.frequency = 0.012
	cloud.fractal_octaves = 4
	var fine := FastNoiseLite.new()
	fine.seed = 58
	fine.frequency = 0.14
	var rng := RandomNumberGenerator.new()
	rng.seed = 1983
	var smears := [] # Centre, half size, tilt, strength.
	for i in 6:
		smears.append([Vector2(rng.randf_range(40, w - 40), rng.randf_range(90, h - 30)),
				Vector2(rng.randf_range(24, 62), rng.randf_range(7, 18)), rng.randf_range(-0.7, 0.7), rng.randf_range(0.06, 0.12)])
	var runs := [] # Across, start, length, strength.
	for i in 11:
		runs.append([rng.randf_range(8, w - 8), rng.randf_range(0, 70), rng.randf_range(50, 190), rng.randf_range(0.04, 0.11)])
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var n := cloud.get_noise_2d(x, y) * 0.5 + 0.5
			var edge := minf(minf(x, w - 1 - x) / 90.0, minf(y * 1.6, h - 1 - y) / 70.0)
			var a := 0.02 + 0.05 * smoothstep(0.45, 0.8, n) + 0.22 * pow(clampf(1.0 - edge, 0.0, 1.0), 2.0) * (0.4 + n)
			for s: Array in smears:
				var d: Vector2 = (Vector2(x, y) - s[0]).rotated(-s[2]) / s[1]
				if d.length_squared() < 1.0:
					a += s[3] * (1.0 - d.length_squared()) * (0.6 + 0.8 * absf(fine.get_noise_2d(d.x * 6.0, d.y * 60.0)))
			for r: Array in runs:
				var off := absf(x - r[0] - 3.0 * fine.get_noise_2d(r[0], y * 0.3))
				var t: float = (y - r[1]) / r[2]
				if off < 2.5 and t > 0.0 and t < 1.0:
					a += r[3] * (1.0 - off / 2.5) * (0.4 + t)
			a *= 0.85 + 0.3 * fine.get_noise_2d(x, y)
			img.set_pixel(x, y, Color(0.15, 0.135, 0.095, clampf(a, 0.0, 0.4)))
	for i in 420:
		var at := Vector2i(rng.randi_range(1, w - 3), rng.randi_range(1, h - 3))
		img.fill_rect(Rect2i(at, Vector2i.ONE * (2 if i % 9 == 0 else 1)), Color(0.2, 0.18, 0.13, rng.randf_range(0.2, 0.55)))
	img.generate_mipmaps()
	return img


func _build_world() -> void:
	var alley: Node3D = load("res://assets/alley/alley.glb").instantiate()
	add_child(alley)
	world = alley
	for mi: MeshInstance3D in alley.find_children("*", "MeshInstance3D", true, false):
		if mi.name.begins_with("al_ceilcov"):
			ceiling.append(mi) # Hidden on the map; nothing to bump into.
		elif not mi.name.begins_with("al_floorcov") and not mi.name.begins_with("al_doorcurtain") and not mi.name.begins_with("al_lamp_"): # Floor coverings, cloth you brush past, light fittings.
			mi.create_convex_collision()
	# The office window is nearly clear, and unlit: your flashlight would otherwise turn the pane into a wall of glare.
	var pane: MeshInstance3D = alley.find_child("al_oneway_glass", true, false)
	pane.visible = false # Its box has no useful UVs, so a flat grimy sheet stands in for it.
	_build_grime(pane.global_transform * pane.get_aabb())
	slab = alley.find_child("al_drop_door", true, false)
	shutter = alley.find_child("al_shutter", true, false) # Both slide straight down: the door 2.15 m, the shutter 1.5 m.
	# The lid turns about the hinge pin, which is its node's origin; Blender's +Y is -Z here.
	lid = alley.find_child("al_hatch_out_lid", true, false)
	lid_open = lid.transform.basis
	lid_shut = Basis((lid_open * Vector3(0, 0, -1)).normalized(), deg_to_rad(HATCH_OPEN_DEG)) * lid_open

	_build_threshold()
	_build_desk_clock()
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
	cam_light = SpotLight3D.new()
	cam_light.light_energy = CAM_LIGHT
	cam_light.light_color = Color(1.0, 0.93, 0.8)
	cam_light.light_specular = 0.2
	cam_light.spot_range = 45.0 # To the far end of the lanes, faintly.
	cam_light.spot_attenuation = 0.35
	cam_light.spot_angle = 11.0
	cam_light.spot_angle_attenuation = 1.2
	cam_light.shadow_enabled = true
	cam_light.shadow_bias = 0.03
	cam_light.visible = false
	add_child(cam_light)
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
	if on and not night and not day_rooms.is_empty():
		AlleyLights.restrict(lamps, world, env, day_rooms)
	_show_cam_light()
	_show_torch()
	_show_eyes()


## At night a camera is blind but for its own weak flashlight, there only while you watch it.
func _show_cam_light() -> void:
	cam_light.visible = night and lit and view == "cams"
	if cam_light.visible:
		aim_cam_light(Vector2(0.5, 0.5))


## Swings the beam from the watched camera to a point of its picture (0 to 1 across and down).
func aim_cam_light(uv: Vector2) -> void:
	var from: Camera3D = cams[cam]
	var along := from.project_ray_normal(uv * from.get_viewport().get_visible_rect().size)
	# Just ahead of the lens, so the camera's own housing does not shade it.
	cam_light.look_at_from_position(from.global_position + along * 0.2, from.global_position + along * 2.0,
			Vector3.UP)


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
	torch.light_energy = TORCH_LIGHT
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


## Back to the guard's chair, facing the slab door.
func go_to_post() -> void:
	player.position = at(START, 0.02)
	player.velocity = Vector3.ZERO
	player.rotation = Vector3.ZERO
	head.rotation = Vector3.ZERO
	yaw = 0.0
	pitch = 0.0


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


func _build_figures() -> void:
	add_child(figures)
	var heights := {"B": 1.56, "S": 1.10, "R": 1.07, "H": 0.93}
	var homes := {"STAGE": [["B", Vector2(1313, 330)], ["S", Vector2(1313, 292)]], "PERCH": [["R", Vector2(491, 174)]], "KENNEL": [["H", Vector2(1219, 524)]], "DOOR": [["B", Vector2(584, 390.4)]]}
	for spot: String in SPOTS:
		var floor_y: float = SPOTS[spot][1]
		for entry: Array in homes.get(spot, [[spot[0], SPOTS[spot][0]]]):
			var who: String = entry[0]
			var base := at(entry[1], floor_y)
			var group := Node3D.new()
			figures.add_child(group)
			var body := AlleyCast.figure(who)
			group.add_child(body)
			_pose(body, who, spot, base)
			var tag := Label3D.new()
			tag.text = spot if spot.length() == 2 else {"B": "Barnaby", "S": "Sally", "R": "Ricky", "H": "Hank"}[who]
			tag.pixel_size = 0.004
			tag.font_size = 48
			tag.outline_size = 12
			tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			var tall: float = 1.0 if spot == "B3" else heights[who] * AlleyCast.SIZE[who] + 0.2 # At B3 he is right under the camera.
			tag.position = Vector3(body.position.x, base.y + tall, body.position.z)
			group.add_child(tag)
			fig_groups.append([group, who, spot, body, tag])
	_show_eyes()
	moth = moth_model()
	moth.visible = false
	figures.add_child(moth)


## The moth, wings folded, standing at the origin facing +Z.
static func moth_model() -> Node3D:
	return (load("res://assets/alley/cast/moth.glb") as PackedScene).instantiate()


## Stands him at one of MOTH_AT's places (a camera number, "hall" or "window") facing whoever sees him there, or hides him.
func place_moth(id: String) -> void:
	moth.visible = id != ""
	if id == "":
		return
	moth.position = at(MOTH_AT[id], 0.0)
	var from: Vector3 = (cams[id] as Camera3D).global_position if cams.has(id) else at(START, EYE)
	var to: Vector3 = from - moth.position
	moth.rotation.y = atan2(to.x, to.z)


## Whether your flashlight, or the beam of the camera you are watching, is on him.
func moth_lit() -> bool:
	if not moth.visible:
		return false
	return _beam_hits([moth.global_position + Vector3(0, 1.5, 0), moth.global_position + Vector3(0, 2.4, 0)])


## Puts a figure in its spot's pose (AlleyPoses), resting on whatever is under it and staring into its camera
## (outside the door, where there is no camera, at the guard).
func _pose(body: Node3D, who: String, spot: String, base: Vector3) -> void:
	var d: Array = AlleyPoses.SPOTS.get(who + "/" + spot, AlleyPoses.SPOTS[spot])
	base += Vector3(d[1].x, 0, d[1].y)
	if d[2] != null:
		base.y = d[2]
	var yaw_to := 0.0
	if d[3] != "":
		var to: Vector3 = cams[d[3]].global_position - base
		yaw_to = atan2(to.x, to.z)
	AlleyPoses.apply(body, who, d[0])
	body.position = base
	body.rotation.y = yaw_to + deg_to_rad(d[4])
	body.position.y += base.y - AlleyPoses.lowest(body)
	var seen: Vector3 = cams[BarnConfig.SPOT_CAM[spot]].global_position if BarnConfig.SPOT_CAM.has(spot) and spot != "R3" else at(START, EYE) # At the window he looks in at the guard.
	AlleyPoses.stare(body, who, d[0], seen)


## Eye pinpoints only in the dark: at night, and not while your flashlight is on that character.
## The name tags are the other way about, as they would glow.
func _show_eyes() -> void:
	var dark := night and lit and view != "map"
	for entry: Array in fig_groups:
		var body: Node3D = entry[3]
		entry[4].visible = not (night and lit)
		AlleyCast.set_dark(body, dark and not _torch_on_figure(body))


## Whether your flashlight, or the beam of the camera you are watching, is on that character.
func _torch_on_figure(body: Node3D) -> bool:
	if not body.is_visible_in_tree():
		return false
	var eyes: Node3D = body.get_meta("eyes")
	var face: Vector3 = eyes.get_child(0).global_position
	return _beam_hits([face, body.global_position.lerp(face, 0.6)])


## Whether either beam reaches any of the points, with nothing in the way.
func _beam_hits(points: Array) -> bool:
	for light: SpotLight3D in [torch, cam_light]:
		if not light.visible:
			continue
		for point: Vector3 in points:
			var to := point - light.global_position
			if to.length() > light.spot_range or (-light.global_transform.basis.z).angle_to(to) > deg_to_rad(light.spot_angle * 0.9):
				continue
			var eye := head.global_position if light == torch else light.global_position
			var ray := PhysicsRayQueryParameters3D.create(eye, point)
			ray.exclude = [player.get_rid()]
			if get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
				return true
	return false


func set_view(v: String) -> void:
	view = v
	for tiles: MeshInstance3D in ceiling:
		tiles.visible = v != "map"
	match v:
		"walk": head.make_current()
		"cams": cams[cam].make_current()
	_show_torch()
	_show_cam_light()


func show_cam(id: String) -> void:
	if cams.has(id):
		cam = id
		set_view("cams")


## The drop door, shutter and hatch lid as far shut as given (0 to 1). rattle shakes the lid.
func place_doors(slab_to: float, shutter_to: float, lid_to: float, rattle := 0.0) -> void:
	if not slab.has_meta("up"):
		slab.set_meta("up", slab.position.y)
	slab.position.y = float(slab.get_meta("up")) - 2.15 * slab_to
	shutter.position.y = -1.5 * shutter_to
	lid.transform.basis = Basis((lid_open * Vector3(0, 0, -1)).normalized(), rattle) * lid_open.slerp(lid_shut, lid_to)
