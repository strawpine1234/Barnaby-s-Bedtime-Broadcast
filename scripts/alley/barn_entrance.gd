class_name BarnEntrance
extends Node3D
## The main entrance seen from inside: the same big plank barn doors with white X braces, cream trim and iron
## straps as the outside (AlleyExterior), shut, in the opening the glass doors used to fill. Local +Z points into
## the building. Pure decoration: the glass slabs it hides keep their collision.

const OPENING := 3.675 ## Width of the gap in the wall (105 sketch px).
const HEIGHT := 2.4 ## Height of the gap, up to the lintel wall.
const TRIM := Color(0.88, 0.84, 0.74)
const IRON := Color(0.06, 0.06, 0.07)
const WOOD := Color(0.2, 0.1, 0.06)


## Standing in the wall's plane at `at`, facing into the building (towards -Z, north).
static func make(at: Vector3) -> BarnEntrance:
	var e := BarnEntrance.new()
	e.name = "BarnEntrance"
	e.position = at
	e.rotation.y = PI
	return e


func _ready() -> void:
	var wood := _mat(WOOD, 0.9, _planks())
	var trim := _mat(TRIM, 0.8)
	var iron := _mat(IRON, 0.5)
	var z := 0.14 # leaf face plane, just proud of the wall
	var leaf_w := OPENING / 2.0 - 0.06
	var leaf_h := HEIGHT - 0.1
	for sx: float in [-1.0, 1.0]:
		var cx := sx * (leaf_w / 2.0 + 0.02)
		_box(Vector3(cx, leaf_h / 2.0 + 0.03, z), Vector3(leaf_w, leaf_h, 0.1), wood)
		# White X braces, as on the outside doors.
		var ang := atan2(leaf_h - 0.3, leaf_w - 0.3)
		var blen := Vector2(leaf_w - 0.3, leaf_h - 0.3).length()
		for sgn: float in [-1.0, 1.0]:
			_box(Vector3(cx, leaf_h / 2.0 + 0.03, z + 0.06), Vector3(blen, 0.12, 0.04), trim, Vector3(0.0, 0.0, sgn * ang))
		# A frame round the leaf under the braces.
		_box(Vector3(cx, 0.09, z + 0.055), Vector3(leaf_w, 0.12, 0.03), trim)
		_box(Vector3(cx, leaf_h - 0.03, z + 0.055), Vector3(leaf_w, 0.12, 0.03), trim)
		_box(Vector3(cx + sx * (leaf_w / 2.0 - 0.06), leaf_h / 2.0 + 0.03, z + 0.055), Vector3(0.12, leaf_h, 0.03), trim)
		_box(Vector3(cx - sx * (leaf_w / 2.0 - 0.06), leaf_h / 2.0 + 0.03, z + 0.055), Vector3(0.12, leaf_h, 0.03), trim)
		# Iron straps with a hinge pin at the outer edge, and a ring pull at the middle.
		for y: float in [0.55, leaf_h - 0.5]:
			_box(Vector3(cx + sx * 0.3, y, z + 0.085), Vector3(leaf_w - 0.6, 0.07, 0.02), iron)
		var pull := _box(Vector3(sx * 0.14, 1.1, z + 0.14), Vector3(0.05, 0.55, 0.05), iron)
		pull.name = "Pull"
	# The frame: jambs, header and a threshold.
	for sx: float in [-1.0, 1.0]:
		_box(Vector3(sx * (OPENING / 2.0 + 0.04), HEIGHT / 2.0, 0.1), Vector3(0.26, HEIGHT, 0.18), trim)
	_box(Vector3(0.0, HEIGHT - 0.02, 0.1), Vector3(OPENING + 0.5, 0.26, 0.18), trim)
	_box(Vector3(0.0, 0.015, 0.1), Vector3(OPENING, 0.03, 0.3), _mat(WOOD, 0.9))
	# The glass doors and their posts: out of sight (their collision stays).
	var world := get_parent()
	if world != null:
		for mi: MeshInstance3D in world.find_children("al_entry*", "MeshInstance3D", true, false):
			mi.visible = false


func _mat(color: Color, rough: float, tex: Texture2D = null) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	if tex != null:
		m.albedo_texture = tex
		m.uv1_scale = Vector3(1.0, 1.0, 1.0)
	return m


func _box(at: Vector3, size: Vector3, mat: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = mat
	mi.mesh = mesh
	mi.position = at
	mi.rotation = rot
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


## Vertical planks with seams and grain, as grey that the wood colour tints.
func _planks() -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.05
	noise.seed = 3
	var img := Image.create(128, 128, true, Image.FORMAT_RGBA8)
	for y in 128:
		for x in 128:
			var plank := x / 16
			var seam := x % 16
			var tint := 0.62 + 0.38 * fposmod(sin(float(plank) * 12.9898) * 43758.5453, 1.0)
			var grain := 0.88 + 0.24 * noise.get_noise_2d(float(y) * 0.12 + float(plank) * 40.0, float(x) * 1.8)
			var k := tint * grain
			if seam == 0:
				k *= 0.4
			elif seam == 1:
				k *= 0.75
			img.set_pixel(x, y, Color(k, k, k, 1.0))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)
