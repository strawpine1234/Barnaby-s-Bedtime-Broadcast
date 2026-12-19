class_name AlleyWorld
extends Node3D
## The Tape 1 bowling alley in 3D: the building and its lights, the guard post's door, shutter and hatch lid,
## the fourteen cameras and the animatronics at their spots. The night (scripts/barn_view.gd) and the
## walkthrough (tests/alley_roam) are both built on it. alley.glb comes from blender/barn/alley_export.py.
## Positions here are in the floor sketch's pixels.

## Walk around the grey Tape 1 alley to test the layout. Not part of the game (tests/ is left out of builds).
## alley.glb comes from blender/barn/alley_export.py. Positions here are in the floor sketch's pixels.
const S := AlleySpots.S ## Metres per sketch pixel, as in alley_blockout.py.
const EYE := AlleySpots.EYE
const START := AlleySpots.START ## The guard's chair.
const ENTRY_AT := Vector2(422.5, 550) ## The main entrance's barn doors, in the south wall (sketch x 370-475).
const WELCOME_AT := Vector2(364.5, 424) ## The cardboard welcome standee: between the end of the staff-hall wall and the staff-door frame, facing the front doors.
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
const SPOTS := AlleySpots.SPOTS ## Every spot: [point, floor height]. Where the stops are is in alley_spots.gd.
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
## Everything below marked "scene" is placed in the editor (scenes/barn/alley_world.tscn); change it there, not here.
@onready var player: CharacterBody3D = $Player # scene
@onready var head: Camera3D = $Player/Head # scene
@onready var torch: SpotLight3D = $Player/Head/Torch ## The flashlight, carried in night mode. Scene.
@onready var figures: Node3D = $Figures ## An AlleyStop for every stop, and the moth. Scene.
@onready var world: Node3D = $Alley # scene: alley.glb
@onready var env: Environment = $WorldEnvironment.environment # scene
@onready var flat: Node3D = $FlatLight # scene
@onready var cam_light: SpotLight3D = $CamLight # scene
@onready var clicker: AudioStreamPlayer = $Clicker ## The flashlight's switch. Scene.
@onready var desk_clock: Node3D = $al_deskclock # scene
@onready var _clock_text: Label3D = $al_deskclock/Digits # scene
var cams := {} ## Camera number (as text) to the Camera3D named Cam<number> under $Cameras in the scene.
var ceiling: Array[Node] = []
var view := "walk" ## walk, cams, map
var cam := "1"
var lamps: Node3D
var lit := true
var night := false ## Every light turned down to AlleyLights.NIGHT.
var torch_on := true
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
	return AlleySpots.at(p, y)


func _ready() -> void:
	_collect_cameras()
	_build_world()
	var welcome := WelcomeCutout.make(at(WELCOME_AT))
	add_child(welcome)
	welcome.hang_light(lamps)
	add_child(BarnEntrance.make(at(ENTRY_AT)))
	go_to_post()
	_collect_figures()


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

## Show the clock at this many seconds into the night (an hour is BarnConfig.HOUR_LENGTH_SEC long).
func set_clock(seconds: float) -> void:
	if desk_clock == null:
		return
	desk_clock.visible = true
	var hours := minf(seconds / BarnConfig.HOUR_LENGTH_SEC, 6.0)
	var h := int(hours)
	var m := int((hours - h) * 60.0)
	_clock_text.text = "%d:%02d AM" % [12 if h == 0 else h, m]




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


## The cameras are Cam1 to Cam14 under $Cameras in the scene (their poses are placed there; CAMS above only
## feeds the map's button positions and must agree with them).
func _collect_cameras() -> void:
	for c: Camera3D in $Cameras.get_children():
		cams[c.name.trim_prefix("Cam")] = c


## What the scene cannot hold: things read off the imported alley.glb and the lamps built from it.
func _build_world() -> void:
	player.collision_mask = 1 | SKIRT_LAYER
	for shelf: MeshInstance3D in world.find_children("al_br_bookshelf*", "MeshInstance3D", true, false):
		_trim_shelf_boards(shelf)
	for st: MeshInstance3D in world.find_children("al_st_*", "MeshInstance3D", true, false):
		if st.name.begins_with("al_st_bay") or st.name.begins_with("al_st_ballrack"):
			_tuck_storage(st)
	for mi: MeshInstance3D in world.find_children("*", "MeshInstance3D", true, false):
		if mi.name.begins_with("al_ceilcov"):
			ceiling.append(mi) # Hidden on the map; nothing to bump into.
		elif not mi.name.begins_with("al_floorcov") and not mi.name.begins_with("al_doorcurtain") and not mi.name.begins_with("al_lamp_"): # Floor coverings, cloth you brush past, light fittings.
			mi.create_convex_collision()
			_add_skirt(mi)
	# The office window is nearly clear, and unlit: your flashlight would otherwise turn the pane into a wall of glare.
	var pane: MeshInstance3D = world.find_child("al_oneway_glass", true, false)
	pane.visible = false # Its box has no useful UVs, so a flat grimy sheet stands in for it.
	_build_grime(pane.global_transform * pane.get_aabb())
	slab = world.find_child("al_drop_door", true, false)
	shutter = world.find_child("al_shutter", true, false) # Both slide straight down: the door 2.15 m, the shutter 1.5 m.
	# The lid turns about the hinge pin, which is its node's origin; Blender's +Y is -Z here.
	lid = world.find_child("al_hatch_out_lid", true, false)
	lid_open = lid.transform.basis
	lid_shut = Basis((lid_open * Vector3(0, 0, -1)).normalized(), deg_to_rad(HATCH_OPEN_DEG)) * lid_open

	AlleyLights.quality(get_viewport())
	lamps = AlleyLights.build(self, world, at(SPOTS["STAGE"][0], 0.9))
	set_lit(true)


## The bookcase's shelf boards run the full width, so their ends share a plane with the dark side panels and
## flicker (z-fighting). Pull every light-pine vertex between the sides in to the panels' inner faces.
const SHELF_INNER_X := 0.372
func _trim_shelf_boards(mi: MeshInstance3D) -> void:
	var src := mi.mesh as ArrayMesh
	var out := ArrayMesh.new()
	for s in src.get_surface_count():
		var arrays := src.surface_get_arrays(s)
		var mat := src.surface_get_material(s)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if mat != null and mat.resource_name == "al_br_pine":
			for i in verts.size():
				var v := verts[i]
				if absf(v.x) > SHELF_INNER_X and absf(v.x) < 0.405 and v.y < 1.89:
					v.x = signf(v.x) * SHELF_INNER_X
					verts[i] = v
			arrays[Mesh.ARRAY_VERTEX] = verts
		out.add_surface_from_arrays(src.surface_get_primitive_type(s), arrays)
		out.surface_set_material(out.get_surface_count() - 1, mat)
	mi.mesh = out


## The storage shelving bays are boxes laid through each other: decks and front lips end exactly flush with the posts, and
## the rack cap board tops out exactly level with its posts, so the shared faces flicker. Tuck the inner boards in 3 mm.
const BAY_W := 1.2 ## Of alley_storage.py's bays (w, d); mesh space is Blender's with y -> -z and z -> y.
const BAY_D := 0.45
const TUCK := 0.003
func _tuck_storage(mi: MeshInstance3D) -> void:
	var src := mi.mesh as ArrayMesh
	var is_bay := mi.name.begins_with("al_st_bay")
	var out := ArrayMesh.new()
	for s in src.get_surface_count():
		var arrays := src.surface_get_arrays(s)
		var mat := src.surface_get_material(s)
		var mname := mat.resource_name if mat != null else ""
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in verts.size():
			var v := verts[i]
			if is_bay and mname == "al_st_deck":
				if absf(v.x) > BAY_W / 2 - 0.001: v.x = signf(v.x) * (BAY_W / 2 - TUCK)
				if v.z > -0.001: v.z = -TUCK
				elif v.z < -BAY_D + 0.001: v.z = -BAY_D + TUCK
			elif is_bay and mname == "al_st_post" and v.y > 0.06 and v.y < 2.29: # The front lip, not the posts.
				if absf(v.x) > BAY_W / 2 - 0.001: v.x = signf(v.x) * (BAY_W / 2 - TUCK)
				if v.z < -BAY_D + 0.001: v.z = -BAY_D + TUCK
			elif not is_bay and mname == "al_st_wood_dark" and v.y > 1.419:
				v.y = 1.42 - TUCK
			verts[i] = v
		arrays[Mesh.ARRAY_VERTEX] = verts
		out.add_surface_from_arrays(src.surface_get_primitive_type(s), arrays)
		out.surface_set_material(out.get_surface_count() - 1, mat)
	mi.mesh = out


## Things that can be stepped onto or over on purpose: floors, lanes, gutters, the mechanisms and rooms you may enter.
const SKIRT_SKIP := ["al_floor", "al_wall", "al_lane", "al_gutter", "al_hatch_", "al_tun_", "al_dh_", "al_bed_",
		"al_drop_door", "al_shutter", "al_oneway", "al_d_", "al_masking", "al_entry", "al_lamp_", "al_doorcurtain"]
const SKIRT_MIN_TOP := 0.25 ## Anything lower than this is stepped over like a gutter.
const SKIRT_FLOOR_MAX := 0.35 ## A thing must start near the floor: shelves and fittings hung above it are left alone.
const SKIRT_LAYER := 2 ## Only the player collides with the walls: your crosshair, torch and eyes look straight through them.
const SKIRT_HEIGHT := 2.0 ## Short things still get a wall this tall, so the step-up hop cannot clear them and nobody can stand on top.


## The solid hulls slope in with height (pins, chairs, rounded tops), so the player could walk up their sides. This
## wraps each standing piece of furniture in an invisible straight-sided wall: its outline, from its foot up.
func _add_skirt(mi: MeshInstance3D) -> void:
	for skip: String in SKIRT_SKIP:
		if mi.name.begins_with(skip):
			return
	var xf := mi.global_transform
	var faces := mi.mesh.get_faces()
	if faces.is_empty():
		return
	var low := INF
	var high := -INF
	var outline := PackedVector2Array()
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for v: Vector3 in faces:
		var w := xf * v
		low = minf(low, w.y)
		high = maxf(high, w.y)
		outline.append(Vector2(w.x, w.z))
		lo = lo.min(Vector2(w.x, w.z))
		hi = hi.max(Vector2(w.x, w.z))
	if high < SKIRT_MIN_TOP or low > SKIRT_FLOOR_MAX or hi.x - lo.x > 6.0 or hi.y - lo.y > 6.0:
		return
	var ring := Geometry2D.convex_hull(outline)
	if ring.size() > 1 and ring[0] == ring[ring.size() - 1]:
		ring.remove_at(ring.size() - 1)
	if ring.size() < 3:
		return
	var bottom := low - 0.03
	var top := maxf(high, low + SKIRT_HEIGHT)
	var points := PackedVector3Array()
	for p: Vector2 in ring:
		points.append(Vector3(p.x, bottom, p.y))
		points.append(Vector3(p.x, top, p.y))
	var shape := ConvexPolygonShape3D.new()
	shape.points = points
	var body := StaticBody3D.new()
	body.name = "Skirt_" + String(mi.name)
	body.collision_layer = SKIRT_LAYER
	body.collision_mask = 0
	var owner_shape := CollisionShape3D.new()
	owner_shape.shape = shape
	body.add_child(owner_shape)
	add_child(body)
	body.global_transform = Transform3D.IDENTITY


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
	AlleyLights.look_test(lamps, env, Settings.look_test if on and not night else 0) # Dev menu only.
	AlleyLights.normal_test(world, Settings.normal_test)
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
	query.collision_mask = 1
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return ""
	var node: Node = hit.collider
	while node and node != self:
		if CLICKABLE.has(String(node.name)):
			return CLICKABLE[String(node.name)]
		node = node.get_parent()
	return ""


## The figures are in the scene: an AlleyStop for each stop, which places and poses its own figure. This gathers them
## for the rules as [stop, who letter, spot, model, name tag].
func _collect_figures() -> void:
	for node: Node in figures.get_children():
		if node is AlleyStop:
			var stop := node as AlleyStop
			fig_groups.append([stop, stop.who, stop.spot, stop.body, stop.tag])
	_show_eyes()
	moth = $Figures/Moth


## The moth, wings folded, standing at the origin facing +Z.
static func moth_model() -> Node3D:
	return AlleyCast.MOTH.instantiate()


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


## Eye pinpoints only in the dark: at night, and not while your flashlight is on that character.
## The name tags are the other way about, as they would glow.
func _show_eyes() -> void:
	var dark := night and lit and view != "map"
	for entry: Array in fig_groups:
		var body: Node3D = entry[3]
		entry[4].visible = not (night and lit)
		(body as AlleyFigure).set_dark(dark and not _torch_on_figure(body))


## Whether your flashlight, or the beam of the camera you are watching, is on that character.
func _torch_on_figure(body: Node3D) -> bool:
	if not body.is_visible_in_tree():
		return false
	var eyes: Node3D = (body as AlleyFigure).eyes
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
			ray.collision_mask = 1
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
