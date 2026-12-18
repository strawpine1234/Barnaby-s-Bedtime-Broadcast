class_name WelcomeCutout
extends Node3D
## The cardboard "WELCOME" standee in the main entrance: the four mascots on a western false-front board. It is
## thick cardboard: a printed front, a plain back and a few cardboard layers between them for the edge, all cut
## to the same die-cut outline by the picture's alpha, with a folded easel leg behind. The art is
## art/cutouts/make_welcome_sign.py -> assets/alley/welcome_front.png and welcome_back.png.

const FRONT: Texture2D = preload("res://assets/alley/welcome_front.png")
const BACK: Texture2D = preload("res://assets/alley/welcome_back.png")
const SIZE := Vector2(2.0, 1.615) ## Width and height in metres: the picture is 2600 x 2100 with the die-cut edge. It fits between the wall end and the staff-door frame.
const THICK := 0.05 ## Cardboard thickness.
const LAYERS := 6
const LEG_TILT_DEG := 11.0
const CARDBOARD := Color(0.72, 0.55, 0.35)
const CEILING := 3.2 ## Height of the ceiling the spotlight hangs from.
const LIGHT_FROM := Vector3(0, 3.0, 1.25) ## The lamp, in front of the board and a little below the ceiling.


## A standee whose feet are at `at`, facing `yaw` radians (0 faces +Z, south).
static func make(at: Vector3, yaw := 0.0) -> WelcomeCutout:
	var c := WelcomeCutout.new()
	c.name = "WelcomeCutout"
	c.position = at
	c.rotation.y = yaw
	return c


var _spot: SpotLight3D
var _lens: StandardMaterial3D


func _ready() -> void:
	var front := _cut_material(FRONT)
	var back := _cut_material(BACK)
	var edge := _cut_material(BACK)
	edge.cull_mode = BaseMaterial3D.CULL_DISABLED
	_quad(front, THICK / 2.0, false)
	_quad(back, -THICK / 2.0, true)
	for i in range(1, LAYERS):
		_quad(edge, lerpf(-THICK / 2.0, THICK / 2.0, float(i) / LAYERS), false)
	_easel()
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(SIZE.x * 0.94, SIZE.y * 0.9, THICK * 2.0)
	shape.shape = box
	shape.position = Vector3(0, SIZE.y * 0.47, 0)
	body.add_child(shape)
	add_child(body)


func _cut_material(tex: Texture2D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.roughness = 0.88
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _quad(mat: Material, z: float, flip: bool) -> void:
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = SIZE
	mi.mesh = q
	mi.material_override = mat
	mi.position = Vector3(0, SIZE.y / 2.0, z)
	if flip:
		mi.rotation.y = PI
	add_child(mi)


## A strip of folded cardboard hinged high on the back, leaning to the floor behind the board.
func _easel() -> void:
	var pivot := Node3D.new()
	pivot.position = Vector3(0, SIZE.y * 0.78, -THICK / 2.0 - 0.012)
	pivot.rotation.x = deg_to_rad(LEG_TILT_DEG)
	add_child(pivot)
	var leg := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.7, SIZE.y * 0.78, 0.02)
	leg.mesh = b
	var m := StandardMaterial3D.new()
	m.albedo_color = CARDBOARD
	m.roughness = 0.95
	leg.material_override = m
	leg.position = Vector3(0, -SIZE.y * 0.39, 0)
	pivot.add_child(leg)


## A ceiling spotlight on a short stem, aimed at the board. Its light joins `lamps` so the day shifts' lit rooms, the
## night and the lights-off switch treat it like every other fitting.
func hang_light(lamps: Node3D) -> void:
	var target := Vector3(0, SIZE.y * 0.5, 0)
	var aim := Basis.looking_at(target - LIGHT_FROM, Vector3.UP)
	var metal := StandardMaterial3D.new()
	metal.albedo_color = Color(0.12, 0.12, 0.13)
	metal.metallic = 0.6
	metal.roughness = 0.45
	var lens_mat := StandardMaterial3D.new()
	lens_mat.albedo_color = Color(1.0, 0.93, 0.75)
	lens_mat.roughness = 0.3
	lens_mat.emission = Color(1.0, 0.88, 0.62)
	lens_mat.emission_energy_multiplier = 3.0
	_part(_cylinder(0.12, 0.02), metal, Vector3(0, CEILING - 0.01, LIGHT_FROM.z), Basis.IDENTITY) # Ceiling plate.
	var stem_top := CEILING - 0.02
	var stem_len := stem_top - LIGHT_FROM.y
	_part(_cylinder(0.014, stem_len), metal, Vector3(0, LIGHT_FROM.y + stem_len / 2.0, LIGHT_FROM.z), Basis.IDENTITY)
	var along := aim * Basis(Vector3.RIGHT, PI / 2.0) # A cylinder's axis is Y; turn it onto the aim (-Z).
	_part(_cylinder(0.085, 0.24), metal, LIGHT_FROM + aim * Vector3(0, 0, -0.03), along) # Housing.
	_part(_cylinder(0.07, 0.012), lens_mat, LIGHT_FROM + aim * Vector3(0, 0, -0.155), along) # Lens.
	var spot := SpotLight3D.new()
	spot.light_color = Color(1.0, 0.88, 0.7)
	spot.light_energy = 5.0
	spot.set_meta("full", 5.0)
	spot.set_meta("goes_out", true)
	spot.spot_range = 6.0
	spot.spot_angle = 36.0
	spot.spot_angle_attenuation = 0.7
	spot.shadow_enabled = true
	spot.shadow_bias = 0.04
	spot.shadow_blur = 1.2
	spot.light_specular = 0.3
	lamps.add_child(spot)
	_spot = spot
	_lens = lens_mat
	set_process(true)
	spot.global_transform = Transform3D(global_transform.basis * aim, global_transform * LIGHT_FROM)


## The lens glows only while its lamp does (the day shifts and the night switch the light, not the fitting).
func _process(_delta: float) -> void:
	if _spot != null:
		_lens.emission_enabled = _spot.light_energy > 0.0 and _spot.is_visible_in_tree()


func _cylinder(r: float, h: float) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = h
	c.radial_segments = 20
	return c


func _part(mesh: Mesh, mat: Material, at: Vector3, basis: Basis) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.transform = Transform3D(basis, at)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
