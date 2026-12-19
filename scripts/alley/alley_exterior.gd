class_name AlleyExterior
extends Node3D
## The outside of Barnaby's Bowling Barn at night: a red barn-board bowling alley with a gambrel roof, a gabled
## entrance bay, a porch, a silo, a big roadside sign, a lit car park, and nothing else for miles: just forest.
## The geometry is built here in code (no models), in metres, and baked into scenes/barn/alley_exterior.tscn by
## tools/bake_exterior.gd: the scene is what the game and the editor use, so edit it there, or change the code and re-bake. The building is centred on the origin, its long front
## (the entrance side) faces +Z, and the road comes in from +Z. Open scenes/barn/alley_exterior.tscn to look at it.

const RYE: Font = preload("res://assets/fonts/Rye-Regular.ttf")
const W := 42.0 ## Building width (x), as in the floor sketch: 1212 px * 0.035.
const D := 17.0 ## Depth (z).
const WALL_H := 6.0
const BAY_X := -10.9 ## The entrance bay's centre: the doors sit at sketch x 370-475.
const BAY_W := 13.6
const BAY_FRONT := 12.0 ## z of the bay's front wall.
const BAY_H := 7.3
const PORCH_X := Vector2(-4.4, 21.3)
const ROAD_X := 4.0
const SIGN_AT := Vector3(16.0, 0.0, 36.0)
const SIGN_SIZE := Vector2(12.0, 7.6)
const SIGN_POST_H := 15.0 ## Height of the two posts: the board sits on top of them.
const FIGURE_AT := Vector3(-98.0, 0.0, 124.0) ## A tall dark figure far out in the woods to the south-west, seen down an opening cut through the trees from the car park.
const BEETLE_AT := Vector3(-6.3, 0.0, 34.7) ## The player's car, nose up to the concrete block on the far side of the car park, by the road.
const FREEWAY_Z := 175.0 ## The freeway crossing the far end of the road.
const PORCH_DECK := 0.3 ## Low enough to step onto.
const PLANTER_X: Array[float] = [-15.4, -13.9, -7.9, -6.4] ## Centres of the planter boxes either side of the front doors.
const PLANTER_Z := 12.5
const SIREN_SCALE := 2.85 ## The figure's model is about 3.6 m tall (head and horns included): this makes it about 10 m, like the pines.
const LAMP_ENERGY := 2.2
const LIGHTS_OUT_NIGHT := 7 ## From this night on nothing outside is lit: no lamps, lanterns, sign bulbs or glowing windows.
const KEEP_LAMP := 0 ## The one light that stays on after LIGHTS_OUT_NIGHT: the left-most post, on the barn side.
const CELLAR_AT := Vector3(W / 2.0 + 0.3, 0.0, -4.5) ## A cellar hatch against the right-hand (east) wall, behind the silo.
const LAMP_DEAD_ORDER: Array[int] = [4, 5, 3, 0, 2, 1] ## Which car park lights die first: the far back ones, then the sides, the two by the doors last.
const PLANTER_H := 0.5 ## Height of a box above the deck.
const LAMP_POSTS: Array[Vector2] = [Vector2(-25.2, 14.4), Vector2(-9.0, 14.4), Vector2(9.0, 14.4), Vector2(25.2, 14.4), Vector2(-25.2, 37.6), Vector2(-4.0, 37.6)] ## On the edges of the car park, behind the rows of spaces, never in them.
const SIGN_Y := 13.2 ## Centre of the sign board.
const BARN_RED := Color(0.5, 0.09, 0.07)
const TRIM := Color(0.94, 0.94, 0.92) ## White paint on wood (see _trim_mat).
const ROOF := Color(0.18, 0.16, 0.17)
const WARM := Color(1.0, 0.76, 0.38)
const GOLD := Color(1.0, 0.8, 0.32)
const LOFT_Y := 8.5 ## Centre of the hayloft window in the entrance gable, where Barnaby waves.
const LOFT_SIZE := 1.9 ## The glass, square.
const LOFT_BODY: Texture2D = preload("res://assets/alley/window_barnaby_body.png")
const LOFT_ARM: Texture2D = preload("res://assets/alley/window_barnaby_arm.png")
## The art's canvas is 610 x 600 units, the shoulder (the arm's pivot) at (232, 548) on it, the middle at (255, 320).
const LOFT_PIVOT := Vector2(-23.0, -228.0)
const WAVE_RAD := 0.38 ## How far the arm swings either way.
const WAVE_HZ := 1.7

@export var own_environment := true ## Adds a WorldEnvironment with the sky and fog. Off if a scene supplies its own (see make_environment).
@export var dusk := false ## Sunset instead of night: orange horizon, low warm sun, no stars.
@export var colliders := false ## Ground, walls and a fence round the clearing, so the player can walk about.
@export var hero_camera := true ## A camera on the road looking at the front, made current.
@export var seed_value := 7
@export var storm := false ## Heavy rain under a black overcast: no moon or stars, thick dark fog, rain falling round the player.
@export var night := 0 ## Which night's state the car park lights are in (1 to 6: that many are dead, the rest flicker). 0 leaves them all on.
@export var wilt := -1.0 ## Flowers round the building, made at run time (never baked): 0 fresh, 1 dead. Below 0 there are none.
@export var prebuilt := false ## The scene already holds the geometry (baked): only the sky, collision and camera are made at run time.
@export var sky_lights := true ## The sun or moon light, the moon and the stars. Off while baking, so they are not saved into the scene.

var _rng := RandomNumberGenerator.new()
var _cache := {}
var _wave_arm: Node3D
var _wave_body: Node3D
var _wave_t := 0.0
var _bulb_mats: Array[StandardMaterial3D] = [] ## The roadside sign's two sets of chaser bulbs, A and B.
var _bulb_t := 0.0
var _rain_node: GPUParticles3D
var _lamps_state: Array[Dictionary] = []


func _ready() -> void:
	_rng.seed = seed_value
	if own_environment:
		var we := WorldEnvironment.new()
		we.environment = make_environment()
		add_child(we)
	if sky_lights:
		_celestial()
	if prebuilt:
		_wave_body = get_node_or_null("Building/WaveBody")
		_wave_arm = get_node_or_null("Building/WaveBody/WaveArm")
	else:
		_ground()
		_building()
		_porch()
		_silo()
		_sign()
		_lamps()
		_forest()
		_freeway()
		_beetle()
		_figure()
	if wilt >= 0.0:
		_flowers(clampf(wilt, 0.0, 1.0))
	_find_bulbs()
	if night > 0:
		_setup_lamps()
		_siren_sound()
	_cellar()
	if storm:
		_rain()
	if night >= LIGHTS_OUT_NIGHT:
		_lights_out()
		_footprints()
	if colliders:
		_colliders()
	if hero_camera:
		var cam := Camera3D.new()
		cam.fov = 58.0
		cam.far = 900.0
		add_child(cam)
		cam.look_at_from_position(Vector3(ROAD_X - 1.0, 2.2, 82.0), Vector3(-2.0, 5.4, 8.0))
		cam.current = true


# ------------------------------------------------------------------ small helpers

func _mat(color: Color, rough := 0.9, tex: Texture2D = null, tile := 0.4) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	if tex != null:
		m.albedo_texture = tex
		m.normal_enabled = true
		m.normal_texture = _normal_of(tex)
		m.normal_scale = 1.4
		m.uv1_triplanar = true
		m.uv1_scale = Vector3(tile, tile, tile)
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


## A normal map read off a texture's own brightness (dark seams and pits are low, light is high), so the planks get
## real grooves and the gravel, asphalt and grass catch the light. Tiles without a seam. Cached per texture.
func _normal_of(tex: Texture2D) -> ImageTexture:
	var key := "normal%d" % tex.get_instance_id()
	if _cache.has(key):
		return _cache[key]
	var src: Image = _cache.get("height%d" % tex.get_instance_id(), tex.get_image())
	if src.is_compressed():
		src.decompress()
	var w := src.get_width()
	var h := src.get_height()
	var height := PackedFloat32Array()
	height.resize(w * h)
	for y in h:
		for x in w:
			var c := src.get_pixel(x, y)
			height[y * w + x] = c.r * 0.3 + c.g * 0.59 + c.b * 0.11
	var img := Image.create(w, h, true, Image.FORMAT_RGB8)
	var strength := 5.0
	for y in h:
		for x in w:
			var l := height[y * w + (x + w - 1) % w]
			var r := height[y * w + (x + 1) % w]
			var u := height[((y + h - 1) % h) * w + x]
			var d := height[((y + 1) % h) * w + x]
			var n := Vector3((l - r) * strength, (u - d) * strength, 1.0).normalized()
			img.set_pixel(x, y, Color(n.x * 0.5 + 0.5, n.y * 0.5 + 0.5, n.z * 0.5 + 0.5))
	img.generate_mipmaps()
	var out := ImageTexture.create_from_image(img)
	_cache[key] = out
	return out


func _glow(color: Color, energy := 2.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = color
	m.emission_energy_multiplier = energy
	return m


func _box(parent: Node, centre: Vector3, size: Vector3, mat: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = centre
	mi.rotation = rot
	parent.add_child(mi)
	return mi


func _cyl(parent: Node, centre: Vector3, radius: float, height: float, mat: Material, top_radius := -1.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.bottom_radius = radius
	cm.top_radius = radius if top_radius < 0.0 else top_radius
	cm.height = height
	cm.radial_segments = 20
	cm.rings = 1
	mi.mesh = cm
	mi.material_override = mat
	mi.position = centre
	parent.add_child(mi)
	return mi


## Lettering in the western font, `width` metres wide.
func _label(text: String, color: Color, width: float, outline := Color(0.06, 0.02, 0.02)) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font = RYE
	l.font_size = 96
	l.modulate = color
	l.outline_modulate = outline
	l.outline_size = 14
	l.shaded = false
	l.double_sided = false
	l.pixel_size = width / RYE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 96).x
	return l


## Solid sign letters: the text extruded into real geometry `depth` metres thick, in painted metal that catches the
## light, over a darker, slightly larger copy set a little behind it that reads as the dark edge and a drop shadow.
## `width` is the whole word's width in metres. The front faces +Z, like _label.
func _text3d(text: String, color: Color, width: float, depth: float, shadow := Color(0.05, 0.02, 0.02)) -> Node3D:
	var root := Node3D.new()
	var px := width / RYE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 96).x
	var face_mat := StandardMaterial3D.new()
	face_mat.albedo_color = color
	face_mat.metallic = 0.45
	face_mat.roughness = 0.38
	face_mat.emission_enabled = true # a little glow so it still reads at dusk, as the flat text did
	face_mat.emission = color
	face_mat.emission_energy_multiplier = 0.22
	var back_mat := StandardMaterial3D.new()
	back_mat.albedo_color = shadow
	back_mat.roughness = 0.8
	for layer in 2:
		var tm := TextMesh.new()
		tm.text = text
		tm.font = RYE
		tm.font_size = 96
		tm.pixel_size = px * (1.02 if layer == 1 else 1.0)
		tm.depth = depth if layer == 0 else depth * 0.8
		tm.curve_step = 0.4
		tm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var mi := MeshInstance3D.new()
		mi.mesh = tm
		mi.material_override = face_mat if layer == 0 else back_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = Vector3(0.0, 0.0, depth * 0.5 if layer == 0 else depth * 0.05)
		root.add_child(mi)
	return root


## A triangle wound the way Godot calls front-facing (clockwise from outside), with its normal `n` pointing out.
func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, n: Vector3, col := Color.WHITE) -> void:
	if (b - a).cross(c - a).dot(n) > 0.0:
		var t := b
		b = c
		c = t
	for v: Vector3 in [a, b, c]:
		st.set_color(col)
		st.set_normal(n)
		st.add_vertex(v)


## A convex profile (x = across, y = up) extruded along local X by `length`: side faces with `side_mat`, the two
## end plates with `cap_mat`. A profile's across axis becomes local Z.
func _prism(profile: PackedVector2Array, length: float, side_mat: Material, cap_mat: Material) -> MeshInstance3D:
	var centre := Vector2.ZERO
	for p in profile:
		centre += p
	centre /= float(profile.size())
	var c3 := Vector3(0.0, centre.y, centre.x)
	var h := length / 2.0
	var mesh := ArrayMesh.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in profile.size():
		var a := profile[i]
		var b := profile[(i + 1) % profile.size()]
		var p0 := Vector3(-h, a.y, a.x)
		var p1 := Vector3(h, a.y, a.x)
		var p2 := Vector3(h, b.y, b.x)
		var p3 := Vector3(-h, b.y, b.x)
		var n := (p1 - p0).cross(p3 - p0).normalized()
		if n.dot((p0 + p2) / 2.0 - c3) < 0.0:
			n = -n
		_tri(st, p0, p1, p2, n)
		_tri(st, p0, p2, p3, n)
	st.set_material(side_mat)
	st.commit(mesh)
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sx: float in [-1.0, 1.0]:
		var hub := Vector3(sx * h, centre.y, centre.x)
		for i in profile.size():
			var a := profile[i]
			var b := profile[(i + 1) % profile.size()]
			_tri(st, hub, Vector3(sx * h, a.y, a.x), Vector3(sx * h, b.y, b.x), Vector3(sx, 0.0, 0.0))
	st.set_material(cap_mat)
	st.commit(mesh)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	return mi


## Vertical or horizontal weathered boards, in grey, for tinting with the material's colour: each board its own
## shade, long wavy grain, a few knots with rings, butt joints with nail heads, split cracks and worn edges. The
## normal map is read off this, so the seams, knots and splits are cut into the surface. Cached.
func _planks(horizontal: bool) -> ImageTexture:
	var key := "planks%s" % horizontal
	if _cache.has(key):
		return _cache[key]
	var size := 256
	var board := 16
	var noise := FastNoiseLite.new()
	noise.frequency = 0.05
	noise.seed = 3
	var streak := FastNoiseLite.new()
	streak.frequency = 0.9
	streak.seed = 17
	var vals := PackedFloat32Array()
	vals.resize(size * size) # indexed [across * size + along]
	var rng := RandomNumberGenerator.new()
	rng.seed = 23
	var joint_at: Array[int] = [] # where each board's butt joint falls along its length
	var shifts: Array[float] = []
	for pl in size / board:
		joint_at.append(rng.randi_range(40, size - 40))
		shifts.append(rng.randf() * 40.0)
	for across in size:
		var plank := across / board
		var seam := across % board
		var tint := 0.55 + 0.45 * fposmod(sin(float(plank) * 12.9898) * 43758.5453, 1.0)
		for along in size:
			var wave := noise.get_noise_2d(float(along) * 0.12 + shifts[plank] * 3.0, float(plank) * 40.0) * 3.0
			var grain := 0.86 + 0.14 * streak.get_noise_2d(float(along) * 0.05 + shifts[plank], (float(across) + wave) * 2.2)
			grain *= 0.92 + 0.16 * noise.get_noise_2d(float(along) * 0.35, float(across) * 1.9)
			var k := tint * grain
			if seam == 0:
				k *= 0.3
			elif seam == 1:
				k *= 0.7
			elif seam == board - 1:
				k *= 1.12 # a worn, bleached edge catching the light
			if absi(along - joint_at[plank]) <= 0:
				k *= 0.35 # the butt joint
			elif absi(along - joint_at[plank]) == 1:
				k *= 0.7
			vals[across * size + along] = k
	# Knots: dark ovals with a ring round them, elongated along the grain.
	for kn in 9:
		var ka := rng.randi_range(0, size - 1)
		var kc := rng.randi_range(0, size - 1)
		var kl := rng.randf_range(3.0, 5.0)
		var kw := rng.randf_range(2.0, 3.0)
		for dy in range(-7, 8):
			for dx in range(-9, 10):
				var d := sqrt(pow(float(dx) / (kl * 1.5), 2.0) + pow(float(dy) / (kw * 1.5), 2.0))
				var ring := 0.78 + 0.22 * cos(d * 14.0)
				if d < 1.0:
					var idx: int = posmod(kc + dy, size) * size + posmod(ka + dx, size)
					vals[idx] *= lerpf(0.35, 1.0, d) * ring
	# Nail heads either side of every butt joint, and a few long splits along the grain.
	for pl in size / board:
		for off in [-4, 4]:
			for dy in [3, board - 4]:
				var idx: int = (pl * board + dy) * size + posmod(joint_at[pl] + off, size)
				vals[idx] *= 0.25
	for sp in 7:
		var sy := rng.randi_range(0, size - 1)
		var sx := rng.randi_range(0, size - 1)
		for st in rng.randi_range(25, 70):
			sx = posmod(sx + 1, size)
			if rng.randf() < 0.15:
				sy = posmod(sy + rng.randi_range(-1, 1), size)
			vals[sy * size + sx] *= 0.4
	var img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var k := clampf(vals[(y if horizontal else x) * size + (x if horizontal else y)], 0.0, 1.0)
			img.set_pixel(x, y, Color(k, k, k, 1.0))
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## Real gravel: about 1800 separate pebbles per tile (512 px for about 2 m, so a few cm each), each a rounded dome in
## its own stone colour (greys, tans, browns, the odd white one), packed tight with dark sandy gaps between. The
## pebbles' heights are kept for the normal map, so each one stands up from the ground. Tiles seamlessly. Cached.
func _gravel_tex() -> ImageTexture:
	if _cache.has("gravel"):
		return _cache["gravel"]
	var size := 512
	var cell := 9.0
	var n := int(size / cell) + 1 # 43 pebbles a side, wrapped
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var palette: Array[Color] = [Color(0.62, 0.6, 0.56), Color(0.5, 0.48, 0.45), Color(0.72, 0.65, 0.52), Color(0.58, 0.5, 0.4),
			Color(0.42, 0.4, 0.39), Color(0.8, 0.78, 0.72), Color(0.55, 0.45, 0.36), Color(0.36, 0.34, 0.33)]
	var step := float(size) / float(n)
	var cx := PackedFloat32Array()
	var cy := PackedFloat32Array()
	var cr := PackedFloat32Array()
	var ce := PackedFloat32Array() # how stretched the pebble is
	var cc: Array[Color] = []
	for j in n:
		for i in n:
			cx.append((float(i) + 0.5 + rng.randf_range(-0.35, 0.35)) * step)
			cy.append((float(j) + 0.5 + rng.randf_range(-0.35, 0.35)) * step)
			cr.append(step * rng.randf_range(0.42, 0.68))
			ce.append(rng.randf_range(0.7, 1.4))
			var base := palette[rng.randi() % palette.size()]
			cc.append(base * rng.randf_range(0.7, 1.2))
	var sand := FastNoiseLite.new()
	sand.frequency = 0.5
	sand.seed = 5
	var col_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	var h_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var gi := int(float(x) / step)
			var gj := int(float(y) / step)
			var best := 9.0
			var bk := 0
			for dj in range(-1, 2):
				for di in range(-1, 2):
					var k := posmod(gj + dj, n) * n + posmod(gi + di, n)
					var px := cx[k]
					# unwrap: shift the pebble by whole tiles so the nearest copy is used
					var ddx := x - px
					ddx -= roundf(ddx / size) * size
					var ddy := y - cy[k]
					ddy -= roundf(ddy / size) * size
					var d := sqrt(ddx * ddx / (ce[k]) + ddy * ddy * ce[k]) / cr[k]
					if d < best:
						best = d
						bk = k
			var grit := 0.85 + 0.15 * sand.get_noise_2d(x, y)
			var height := 0.0
			var c := Color(0.3, 0.27, 0.22) * grit
			if best < 1.0:
				height = sqrt(1.0 - best * best) # a rounded dome
				var lit := 0.2 + 0.95 * pow(height, 0.8) # dark where the pebbles meet
				c = cc[bk] * lit * (0.92 + 0.12 * sand.get_noise_2d(x * 2.0, y * 2.0))
			var g := clampf(height * 0.9 + 0.1 * grit, 0.0, 1.0)
			col_img.set_pixel(x, y, Color(c.r, c.g, c.b, 1.0))
			h_img.set_pixel(x, y, Color(g, g, g, 1.0))
	col_img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(col_img)
	_cache["gravel"] = tex
	_cache["height%d" % tex.get_instance_id()] = h_img
	return tex


## Mottled colour between a and b, for grass, asphalt and gravel. Cached.
func _speckle(a: Color, b: Color, freq: float) -> ImageTexture:
	var key := "speckle%s%s%s" % [a, b, freq]
	if _cache.has(key):
		return _cache[key]
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = freq
	noise.fractal_octaves = 4
	var fine := FastNoiseLite.new()
	fine.frequency = 0.6
	fine.seed = 9
	var img := Image.create(256, 256, true, Image.FORMAT_RGBA8)
	for y in 256:
		for x in 256:
			var t := clampf(0.5 + noise.get_noise_2d(x, y) * 0.9 + fine.get_noise_2d(x, y) * 0.25, 0.0, 1.0)
			img.set_pixel(x, y, a.lerp(b, t))
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## Paving with a few cracks in it: the mottled colour of _speckle, 512 px for about 16 m, with only a handful of
## hairline cracks (a wandering line with a couple of side branches each) painted darker. _normal_of reads the dark
## lines as grooves, so they are cut into the surface as well. Tiles seamlessly. Cached.
func _cracked(a: Color, b: Color, freq: float) -> ImageTexture:
	var key := "cracked%s%s%s" % [a, b, freq]
	if _cache.has(key):
		return _cache[key]
	var size := 512
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = freq * 0.5
	noise.fractal_octaves = 4
	var fine := FastNoiseLite.new()
	fine.frequency = 0.45
	fine.seed = 9
	var img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var t := clampf(0.5 + noise.get_noise_2d(x, y) * 0.9 + fine.get_noise_2d(x, y) * 0.25, 0.0, 1.0)
			img.set_pixel(x, y, a.lerp(b, t))
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	for k in 4:
		_crack(img, rng, Vector2(rng.randf() * size, rng.randf() * size), rng.randf() * TAU, rng.randi_range(200, 380), 1.0, 2)
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## One crack walked across img from `at`, heading `dir`: it wobbles as it goes and now and then throws off a thinner
## branch. `depth` stops the branching.
func _crack(img: Image, rng: RandomNumberGenerator, at: Vector2, dir: float, steps: int, strength: float, depth: int) -> void:
	var size := img.get_width()
	var p := at
	var a := dir
	for i in steps:
		a += rng.randf_range(-0.07, 0.07) + (rng.randf_range(-0.55, 0.55) if rng.randf() < 0.07 else 0.0) # straight runs with sudden jagged kinks
		p += Vector2(cos(a), sin(a)) * 1.6
		var fade := 1.0 - float(i) / float(steps) * 0.6
		var px := posmod(int(p.x), size)
		var py := posmod(int(p.y), size)
		var c := img.get_pixel(px, py)
		img.set_pixel(px, py, c * (1.0 - 0.92 * strength * fade) + Color(0, 0, 0, 0))
		if strength > 0.9 and i % 2 == 0: # the main cracks are a little wider
			for o: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
				var qx := posmod(px + o.x, size)
				var qy := posmod(py + o.y, size)
				img.set_pixel(qx, qy, img.get_pixel(qx, qy) * (1.0 - 0.6 * fade))
		if depth > 0 and rng.randf() < 0.014:
			_crack(img, rng, p, a + rng.randf_range(0.4, 0.9) * (1.0 if rng.randf() < 0.5 else -1.0), rng.randi_range(25, 70), 0.6, depth - 1)


# ------------------------------------------------------------------ sky and ground

## The sky and fog for this look (night or dusk), for a WorldEnvironment to use.
func make_environment() -> Environment:
	var sky_mat := ProceduralSkyMaterial.new()
	if dusk:
		sky_mat.sky_top_color = Color(0.012, 0.016, 0.07)
		sky_mat.sky_horizon_color = Color(0.26, 0.09, 0.08)
		sky_mat.ground_horizon_color = Color(0.09, 0.045, 0.06)
		sky_mat.ground_bottom_color = Color(0.04, 0.03, 0.05)
	else:
		sky_mat.sky_top_color = Color(0.012, 0.025, 0.08)
		sky_mat.sky_horizon_color = Color(0.1, 0.14, 0.27)
		sky_mat.ground_horizon_color = Color(0.07, 0.1, 0.17)
		sky_mat.ground_bottom_color = Color(0.02, 0.03, 0.05)
	if storm:
		sky_mat.sky_top_color = Color(0.008, 0.01, 0.014)
		sky_mat.sky_horizon_color = Color(0.03, 0.035, 0.045)
		sky_mat.ground_horizon_color = Color(0.025, 0.028, 0.035)
		sky_mat.ground_bottom_color = Color(0.01, 0.01, 0.014)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.2, 0.17, 0.3) if dusk else Color(0.22, 0.29, 0.46)
	env.ambient_light_energy = 0.32 if dusk else 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color(0.1, 0.055, 0.08) if dusk else Color(0.08, 0.11, 0.2)
	env.fog_density = 0.007 if dusk else 0.009
	env.glow_enabled = true
	env.glow_bloom = 0.04
	if storm:
		env.ambient_light_color = Color(0.1, 0.12, 0.16)
		env.ambient_light_energy = 0.16
		env.fog_light_color = Color(0.03, 0.035, 0.045)
		env.fog_density = 0.02
	return env


## The light from the sky, the moon, and the stars.
func _celestial() -> void:
	var light := DirectionalLight3D.new()
	light.light_color = Color(1.0, 0.5, 0.3) if dusk else Color(0.58, 0.68, 1.0)
	light.light_energy = 0.22 if dusk else 0.7
	light.shadow_enabled = true
	light.directional_shadow_max_distance = 140.0
	add_child(light)
	# A low sun in the south-west at dusk, grazing the front; the moon high on the left at night.
	light.rotation_degrees = Vector3(-9.0, -62.0, 0.0) if dusk else Vector3(-34.0, -28.0, 0.0)
	if storm: # the cloud hides the sky: just a faint grey wash, no moon, no stars
		light.light_color = Color(0.5, 0.58, 0.7)
		light.light_energy = 0.07
		light.shadow_enabled = false
		return
	var moon := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 16.0
	sm.height = 32.0
	moon.mesh = sm
	var mm := _glow(Color(0.92, 0.95, 1.0), 1.0 if dusk else 1.4)
	mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mm.disable_fog = true
	moon.material_override = mm
	moon.position = Vector3(-120.0, 110.0 if dusk else 150.0, -420.0)
	moon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(moon)
	var star_mesh := SphereMesh.new()
	star_mesh.radius = 0.6
	star_mesh.height = 1.2
	star_mesh.radial_segments = 4
	star_mesh.rings = 2
	var star_mat := _mat(Color(1.0, 1.0, 1.0))
	star_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	star_mat.disable_fog = true
	star_mesh.material = star_mat
	var stars := MultiMesh.new()
	stars.transform_format = MultiMesh.TRANSFORM_3D
	stars.mesh = star_mesh
	stars.instance_count = 160 if dusk else 900
	for i in stars.instance_count:
		var dir := Vector3(_rng.randfn(), absf(_rng.randfn()) * 0.7 + 0.5 if dusk else absf(_rng.randfn()) * 0.7 + 0.12, _rng.randfn()).normalized()
		var s := _rng.randf_range(0.18, 0.5) # very small stars
		stars.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(s, s, s)), dir * 520.0))
	var star_node := MultiMeshInstance3D.new()
	star_node.multimesh = stars
	star_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(star_node)


## Where the front doors are, for a hand to reach for (the point between the two leaves).
## Where to look to use the cellar hatch (worth doing only on night 7, when it stands open).
func cellar_point() -> Vector3:
	return to_global(CELLAR_AT + Vector3(2.0, 0.4, 0.0))


func door_point() -> Vector3:
	return to_global(Vector3(BAY_X, 1.9, BAY_FRONT))


## Invisible solids: the ground, the building, silo, sign and lamp posts, and a fence round the clearing and the
## stretch of road the player starts on.
func _colliders() -> void:
	var body := StaticBody3D.new()
	body.name = "Collision"
	add_child(body)
	var solid := func(centre: Vector3, size: Vector3) -> void:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		cs.position = centre
		body.add_child(cs)
	solid.call(Vector3(0.0, -0.5, 0.0), Vector3(900.0, 1.0, 900.0))
	solid.call(Vector3(0.0, 4.0, 0.0), Vector3(W + 0.8, 8.0, D + 0.8))
	var bay_depth := BAY_FRONT - (D / 2.0 - 0.3)
	solid.call(Vector3(BAY_X, 4.0, BAY_FRONT - bay_depth / 2.0), Vector3(BAY_W + 0.4, 8.0, bay_depth + 0.3))
	solid.call(Vector3(mid_porch(), PORCH_DECK / 2.0, D / 2.0 + 1.3), Vector3(PORCH_X.y - PORCH_X.x, PORCH_DECK, 2.6))
	solid.call(Vector3(BAY_X, PORCH_DECK / 2.0, BAY_FRONT + 0.9), Vector3(BAY_W - 3.0, PORCH_DECK, 1.8))
	var silo := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 2.8
	cyl.height = 12.0
	silo.shape = cyl
	silo.position = Vector3(W / 2.0 + 2.6, 6.0, 3.0)
	body.add_child(silo)
	for px: float in [-4.6, 4.6]:
		solid.call(SIGN_AT + Vector3(px, SIGN_POST_H / 2.0, 0.0), Vector3(0.9, SIGN_POST_H, 0.9))
	solid.call(SIGN_AT + Vector3(0.0, 0.5, 0.0), Vector3(12.8, 1.0, 1.6))
	solid.call(BEETLE_AT + Vector3(0.0, 0.75, 0.0), Vector3(1.9, 1.5, 4.1))
	for p: Vector2 in LAMP_POSTS:
		solid.call(Vector3(p.x, 3.0, p.y), Vector3(0.4, 6.0, 0.4))
	# The fence: the clearing's edges, and the road out to where the player starts.
	var h := 12.0
	solid.call(Vector3(-36.0, h / 2.0, 12.0), Vector3(1.0, h, 70.0))
	solid.call(Vector3(36.0, h / 2.0, 12.0), Vector3(1.0, h, 70.0))
	solid.call(Vector3(0.0, h / 2.0, -23.0), Vector3(74.0, h, 1.0))
	solid.call(Vector3(-21.5, h / 2.0, 47.0), Vector3(29.0, h, 1.0)) # either side of the road mouth, x -36..-7 and 15..36
	solid.call(Vector3(25.5, h / 2.0, 47.0), Vector3(21.0, h, 1.0))
	solid.call(Vector3(-7.0, h / 2.0, 58.0), Vector3(1.0, h, 22.0))
	solid.call(Vector3(15.0, h / 2.0, 58.0), Vector3(1.0, h, 22.0))
	solid.call(Vector3(ROAD_X, h / 2.0, 69.0), Vector3(23.0, h, 1.0))


func mid_porch() -> float:
	return (PORCH_X.x + PORCH_X.y) / 2.0


func _ground() -> void:
	var grass := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(900.0, 900.0)
	grass.mesh = pm
	grass.material_override = _mat(Color(1, 1, 1), 1.0, _speckle(Color(0.06, 0.14, 0.05), Color(0.14, 0.26, 0.08), 0.03), 0.12)
	add_child(grass)
	var asphalt := _mat(Color(0.5, 0.5, 0.55), 0.85, _cracked(Color(0.08, 0.08, 0.09), Color(0.17, 0.17, 0.19), 0.08), 0.0625)
	_box(self, Vector3(0.0, 0.03, 26.0), Vector3(54.0, 0.06, 25.0), asphalt)
	_box(self, Vector3(ROAD_X, 0.03, 116.75), Vector3(9.0, 0.06, 156.5), asphalt) # starts where the car park ends (z 38.5), not overlapping it: same-height tops would z-fight
	var gravel := _mat(Color(0.8, 0.76, 0.68), 1.0, _gravel_tex(), 0.5)
	(gravel as StandardMaterial3D).normal_scale = 0.9
	_box(self, Vector3(0.0, 0.02, -2.0), Vector3(52.0, 0.04, 30.0), gravel) # worn ground round the building
	_gravel_edge(gravel)
	_stones()
	# Concrete wheel stops on the outer edges of the car park (the barn side and the far side) instead of painted lines.
	var concrete := _mat(Color(0.74, 0.74, 0.71), 0.95, _speckle(Color(0.62, 0.62, 0.6), Color(0.8, 0.8, 0.77), 0.05), 0.5)
	for i in 12:
		var cx := -23.1 + 4.2 * float(i)
		_wheel_stop(Vector3(cx, 0.0, 15.7), concrete)
		if cx > -4.2 and cx < 12.6: # the road mouth is left open
			continue
		_wheel_stop(Vector3(cx, 0.0, 37.0), concrete)
	var yellow := _mat(Color(0.9, 0.7, 0.15), 0.9)
	for i in 25:
		_box(self, Vector3(ROAD_X, 0.07, 42.0 + 6.0 * float(i)), Vector3(0.18, 0.02, 2.6), yellow)


## A precast concrete parking block: a long low bar with chamfered top edges and two dowel holes.
func _wheel_stop(at_pos: Vector3, mat: Material) -> void:
	_box(self, at_pos + Vector3(0.0, 0.07, 0.0), Vector3(1.9, 0.14, 0.24), mat)
	_box(self, at_pos + Vector3(0.0, 0.15, 0.0), Vector3(1.8, 0.04, 0.14), mat) # chamfered top
	_box(self, at_pos + Vector3(0.0, 0.1, 0.0), Vector3(1.9, 0.06, 0.2), mat, Vector3(0.0, 0.0, 0.0))
	for sx: float in [-0.7, 0.7]:
		_cyl(self, at_pos + Vector3(sx, 0.171, 0.0), 0.025, 0.01, _mat(Color(0.25, 0.25, 0.24), 0.9))


# ------------------------------------------------------------------ the building

func _lantern(parent: Node, at_pos: Vector3) -> void:
	_box(parent, at_pos + Vector3(0.0, 0.0, -0.25), Vector3(0.08, 0.08, 0.5), _mat(Color(0.05, 0.05, 0.05)))
	var shade := _cyl(parent, at_pos + Vector3(0.0, 0.0, 0.05), 0.32, 0.22, _mat(Color(0.06, 0.07, 0.06), 0.5), 0.1)
	shade.rotation.x = 0.0
	_box(parent, at_pos + Vector3(0.0, -0.15, 0.05), Vector3(0.16, 0.1, 0.16), _glow(WARM, 4.0))
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.8, 0.5)
	light.light_energy = 2.6
	light.omni_range = 15.0
	light.position = at_pos + Vector3(0.0, -0.4, 0.8)
	parent.add_child(light)


func _building() -> void:
	var siding := _mat(BARN_RED, 0.85, _planks(false), 0.4)
	var trim := _trim_mat()
	var roof := _mat(ROOF, 0.9, _planks(true), 0.3)
	var stone := _mat(Color(0.32, 0.31, 0.3), 0.95, _speckle(Color(0.2, 0.2, 0.2), Color(0.45, 0.44, 0.42), 0.1), 0.3)
	var b := Node3D.new()
	b.name = "Building"
	add_child(b)
	_box(b, Vector3(0.0, 0.3, 0.0), Vector3(W + 0.6, 0.7, D + 0.6), stone)
	_box(b, Vector3(0.0, WALL_H / 2.0, 0.0), Vector3(W, WALL_H, D), siding)
	for sx: float in [-1.0, 1.0]:
		for sz: float in [-1.0, 1.0]:
			_box(b, Vector3(sx * (W / 2.0 + 0.1), WALL_H / 2.0, sz * (D / 2.0 + 0.1)), Vector3(0.4, WALL_H, 0.4), trim)
	# Gambrel roof over the whole length.
	var gambrel := _prism(PackedVector2Array([Vector2(-9.2, 5.7), Vector2(9.2, 5.7), Vector2(9.2, 6.0), Vector2(5.4, 9.4),
			Vector2(0.0, 11.4), Vector2(-5.4, 9.4), Vector2(-9.2, 6.0)]), W, roof, siding)
	b.add_child(gambrel)
	# Thick roof slabs over each slope, overhanging the walls and the ends.
	var pts: Array[Vector2] = [Vector2(9.2, 5.9), Vector2(5.4, 9.5), Vector2(0.0, 11.5), Vector2(-5.4, 9.5), Vector2(-9.2, 5.9)]
	for i in pts.size() - 1:
		var lo := pts[i]
		var hi := pts[i + 1]
		var dir := (hi - lo).normalized()
		if i == 0:
			lo -= dir * 0.8 # eave overhang
		if i == pts.size() - 2:
			hi += dir * 0.8
		var d2 := hi - lo
		var n2 := Vector2(-d2.y, d2.x).normalized()
		if d2.x < 0.0:
			n2 = -n2
		if n2.y < 0.0:
			n2 = -n2
		var mid2 := (lo + hi) / 2.0 + n2 * 0.3
		var slab := _box(b, Vector3(0.0, mid2.y, mid2.x), Vector3(W + 1.6, 0.6, d2.length() + 0.3), roof)
		slab.rotation.x = -atan2(d2.y, d2.x) if d2.x > 0.0 else -atan2(-d2.y, -d2.x)
	_box(b, Vector3(0.0, 11.9, 0.0), Vector3(W + 1.7, 0.35, 1.2), roof) # ridge cap
	# The entrance bay: a taller gabled block pushed out at the front, where the doors are.
	var bay_depth := BAY_FRONT - (D / 2.0 - 0.3)
	_box(b, Vector3(BAY_X, BAY_H / 2.0, BAY_FRONT - bay_depth / 2.0), Vector3(BAY_W, BAY_H, bay_depth), siding)
	var gable := _prism(PackedVector2Array([Vector2(-7.0, BAY_H), Vector2(7.0, BAY_H), Vector2(0.0, 10.7)]), bay_depth, roof, siding)
	gable.position = Vector3(BAY_X, 0.0, BAY_FRONT - bay_depth / 2.0)
	gable.rotation.y = PI / 2.0
	b.add_child(gable)
	for sx: float in [-1.0, 1.0]:
		var lo := Vector2(sx * 7.0, BAY_H - 0.1)
		var hi := Vector2(0.0, 10.8)
		var d2 := hi - lo
		var n2 := Vector2(-d2.y, d2.x).normalized()
		if n2.y < 0.0:
			n2 = -n2
		lo -= (hi - lo).normalized() * 0.8
		d2 = hi - lo
		var mid2 := (lo + hi) / 2.0 + n2 * 0.3
		var slab := _box(b, Vector3(BAY_X + mid2.x, mid2.y, BAY_FRONT - bay_depth / 2.0 + 0.4), Vector3(d2.length() + 0.3, 0.6, bay_depth + 0.8), roof)
		slab.rotation.z = atan2(d2.y, d2.x) if d2.x > 0.0 else atan2(-d2.y, -d2.x)
	_box(b, Vector3(BAY_X, 11.1, BAY_FRONT - bay_depth / 2.0 + 0.4), Vector3(1.2, 0.35, bay_depth + 0.9), roof) # bay ridge cap
	for sx: float in [-1.0, 1.0]: # corner boards of the bay
		_box(b, Vector3(BAY_X + sx * (BAY_W / 2.0 + 0.1), BAY_H / 2.0, BAY_FRONT - 0.1), Vector3(0.36, BAY_H, 0.36), trim)
	# The big doors with their white X braces.
	var wood := _mat(Color(0.2, 0.1, 0.06), 0.9, _planks(false), 0.5)
	var fz := BAY_FRONT + 0.02
	for sx: float in [-1.0, 1.0]:
		var cx := BAY_X + sx * 1.05
		_box(b, Vector3(cx, 1.9, fz), Vector3(2.0, 3.8, 0.16), wood)
		var ang := atan2(3.3, 1.7)
		for sgn: float in [-1.0, 1.0]:
			_box(b, Vector3(cx, 1.9, fz + 0.1), Vector3(0.14, 3.7, 0.06), trim, Vector3(0.0, 0.0, sgn * (PI / 2.0 - ang)))
	_box(b, Vector3(BAY_X, 3.95, fz), Vector3(4.6, 0.3, 0.2), trim) # header
	_box(b, Vector3(BAY_X - 2.2, 1.9, fz), Vector3(0.24, 3.8, 0.2), trim)
	_box(b, Vector3(BAY_X + 2.2, 1.9, fz), Vector3(0.24, 3.8, 0.2), trim)
	_lantern(b, Vector3(BAY_X - 3.3, 4.1, fz + 0.1))
	_lantern(b, Vector3(BAY_X + 3.3, 4.1, fz + 0.1))
	_hayloft(b, trim)
	# The sign board over the doors.
	_box(b, Vector3(BAY_X, 5.7, fz), Vector3(9.4, 1.5, 0.14), _mat(Color(0.1, 0.06, 0.05), 0.8))
	_box(b, Vector3(BAY_X, 5.7, fz - 0.01), Vector3(9.7, 1.8, 0.1), trim)
	var over := _text3d("BOWLING", GOLD, 8.2, 0.16)
	over.position = Vector3(BAY_X, 5.7, fz + 0.08)
	b.add_child(over)
	# The back: a loading door and a lamp over it.
	_box(b, Vector3(6.0, 1.6, -D / 2.0 - 0.04), Vector3(2.6, 3.2, 0.1), wood)
	var back := Node3D.new()
	back.position = Vector3(6.0, 0.0, -D / 2.0)
	back.rotation.y = PI
	b.add_child(back)
	_lantern(back, Vector3(0.0, 3.8, -0.1))
	# Weathervane on the ridge: a pole and an arrow.
	var iron := _mat(Color(0.04, 0.04, 0.05), 0.5)
	_cyl(b, Vector3(-4.0, 12.6, 0.0), 0.05, 2.4, iron)
	_box(b, Vector3(-4.0, 13.5, 0.0), Vector3(1.6, 0.12, 0.05), iron)
	_box(b, Vector3(-4.8, 13.5, 0.0), Vector3(0.5, 0.5, 0.05), iron, Vector3(0.0, 0.0, PI / 4.0))


## The window high in the entrance gable, with a cartoon Barnaby behind the glass waving at the car park.
func _hayloft(parent: Node, trim: Material) -> void:
	var c := Vector3(BAY_X, LOFT_Y, BAY_FRONT)
	var half := LOFT_SIZE / 2.0
	for sx: float in [-1.0, 1.0]:
		_box(parent, c + Vector3(sx * (half + 0.15), 0.0, 0.05), Vector3(0.3, LOFT_SIZE + 0.6, 0.2), trim)
		_box(parent, c + Vector3(0.0, sx * (half + 0.15), 0.05), Vector3(LOFT_SIZE + 0.6, 0.3, 0.2), trim)
	_box(parent, c + Vector3(0.0, -half - 0.35, 0.12), Vector3(LOFT_SIZE + 1.0, 0.12, 0.4), trim) # sill
	_box(parent, c + Vector3(0.0, 0.0, 0.02), Vector3(LOFT_SIZE, LOFT_SIZE, 0.06), _glow(Color(1.0, 0.72, 0.36), 0.9))
	var k := LOFT_SIZE / 610.0
	var quad := QuadMesh.new()
	quad.size = Vector2(610.0, 600.0) * k
	_wave_body = Node3D.new()
	_wave_body.name = "WaveBody"
	_wave_body.position = c + Vector3(0.0, 0.0, 0.07)
	parent.add_child(_wave_body)
	var body := MeshInstance3D.new()
	body.mesh = quad
	body.material_override = _cutout(LOFT_BODY)
	_wave_body.add_child(body)
	var pivot := Vector3(LOFT_PIVOT.x * k, LOFT_PIVOT.y * k, 0.03)
	_wave_arm = Node3D.new()
	_wave_arm.name = "WaveArm"
	_wave_arm.position = pivot
	_wave_body.add_child(_wave_arm)
	var arm := MeshInstance3D.new()
	arm.mesh = quad
	arm.material_override = _cutout(LOFT_ARM)
	arm.position = Vector3(-pivot.x, -pivot.y, 0.0)
	_wave_arm.add_child(arm)
	var glass := MeshInstance3D.new()
	var gq := QuadMesh.new()
	gq.size = Vector2(LOFT_SIZE, LOFT_SIZE)
	glass.mesh = gq
	var gm := StandardMaterial3D.new()
	gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gm.albedo_color = Color(0.75, 0.85, 1.0, 0.1)
	gm.roughness = 0.1
	glass.material_override = gm
	glass.position = c + Vector3(0.0, 0.0, 0.15)
	glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(glass)
	var lamp := OmniLight3D.new() # the room's light, spilling out onto the gable
	lamp.light_color = Color(1.0, 0.75, 0.45)
	lamp.light_energy = 1.0
	lamp.omni_range = 5.0
	lamp.position = c + Vector3(0.0, 0.0, 1.3)
	parent.add_child(lamp)


## A picture with see-through edges that also glows a little, so it reads in the dark.
func _cutout(tex: Texture2D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.emission_enabled = true
	m.emission_texture = tex
	m.emission_energy_multiplier = 0.8
	m.roughness = 1.0
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _process(delta: float) -> void:
	if _rain_node != null: # the rain falls round whoever is looking, wherever they walk
		var cam := get_viewport().get_camera_3d()
		if cam != null:
			_rain_node.global_position = cam.global_position + Vector3(0.0, 9.0, 0.0)
	_tick_lamps(delta)
	_tick_bulbs(delta)
	if _wave_arm == null:
		return
	_wave_t += delta
	_wave_arm.rotation.z = sin(_wave_t * TAU * WAVE_HZ) * WAVE_RAD
	_wave_body.rotation.z = sin(_wave_t * 1.6) * 0.02


## Night 7: every light outside is off, but the one at KEEP_LAMP (only the sun and the moon in the sky stay). Lights are switched off and glowing
## materials stop glowing, however they were made (baked into the scene or built at run time).
func _lights_out() -> void:
	var kept := get_node_or_null("Lamp%d" % KEEP_LAMP)
	for l: Node in find_children("*", "Light3D", true, false):
		if not l is DirectionalLight3D and not (kept != null and kept.is_ancestor_of(l)):
			(l as Light3D).visible = false
	var dark := func(mat: Material) -> void:
		var m := mat as StandardMaterial3D
		if m != null and m.emission_enabled:
			m.emission_enabled = false
			m.albedo_color = m.albedo_color.darkened(0.6)
	for n: Node in find_children("*", "GeometryInstance3D", true, false):
		if kept != null and kept.is_ancestor_of(n):
			continue
		if n is MeshInstance3D:
			var mi := n as MeshInstance3D
			if mi.mesh is SphereMesh and (mi.mesh as SphereMesh).radius > 10.0:
				continue # the moon
			dark.call(mi.material_override)
			if mi.mesh != null:
				for i in mi.mesh.get_surface_count():
					dark.call(mi.get_active_material(i))
		elif n is MultiMeshInstance3D:
			var mm := (n as MultiMeshInstance3D).multimesh
			if mm != null and mm.mesh != null:
				for i in mm.mesh.get_surface_count():
					dark.call(mm.mesh.surface_get_material(i))


## Finds the two sets of sign bulbs (built into the baked scene) to blink them.
func _find_bulbs() -> void:
	_bulb_mats.clear()
	for nm in ["BulbsA", "BulbsB"]:
		var mmi := find_child(nm, true, false) as MultiMeshInstance3D
		if mmi == null:
			return
		_bulb_mats.append(mmi.multimesh.mesh.material as StandardMaterial3D)


## The sign's bulbs take turns, like marquee lights: every other bulb is on, and every half second the two sets swap.
func _tick_bulbs(delta: float) -> void:
	if _bulb_mats.size() != 2 or night >= LIGHTS_OUT_NIGHT:
		return
	_bulb_t += delta
	var a_on := int(_bulb_t / 0.5) % 2 == 0
	for g in 2:
		var on := a_on == (g == 0)
		var m := _bulb_mats[g]
		m.emission_enabled = on
		m.albedo_color = Color(1.0, 0.85, 0.5) if on else Color(0.2, 0.17, 0.12)


func _porch() -> void:
	var wood := _mat(Color(0.34, 0.21, 0.12), 0.9, _planks(true), 0.5)
	var roof := _mat(ROOF, 0.9, _planks(true), 0.3)
	var p := Node3D.new()
	p.name = "Porch"
	add_child(p)
	var len := PORCH_X.y - PORCH_X.x
	var mid := (PORCH_X.x + PORCH_X.y) / 2.0
	_box(p, Vector3(mid, PORCH_DECK / 2.0, D / 2.0 + 1.3), Vector3(len, PORCH_DECK, 2.6), wood)
	_box(p, Vector3(BAY_X, PORCH_DECK / 2.0, BAY_FRONT + 0.9), Vector3(BAY_W - 3.0, PORCH_DECK, 1.8), wood)
	_box(p, Vector3(BAY_X, 0.09, BAY_FRONT + 2.0), Vector3(5.0, 0.18, 0.7), wood) # a step
	_box(p, Vector3(mid, 4.35, D / 2.0 + 1.4), Vector3(len, 0.18, 3.0), roof, Vector3(0.1, 0.0, 0.0))
	var post := _trim_mat()
	var x := PORCH_X.x + 0.5
	while x < PORCH_X.y:
		_box(p, Vector3(x, 2.0, D / 2.0 + 2.4), Vector3(0.22, 3.8, 0.22), post)
		x += 3.9
	_box(p, Vector3(mid, 1.0, D / 2.0 + 2.5), Vector3(len, 0.1, 0.1), post) # rail
	# Planter boxes on the deck either side of the doors, filled with soil (the flowers are added at run time).
	var box_wood := _mat(Color(0.3, 0.17, 0.09), 0.9, _planks(true), 0.8)
	var soil := _mat(Color(0.1, 0.07, 0.05), 1.0)
	for bx: float in PLANTER_X:
		_box(p, Vector3(bx, PORCH_DECK + PLANTER_H / 2.0 - 0.02, PLANTER_Z), Vector3(1.4, PLANTER_H, 0.55), box_wood)
		_box(p, Vector3(bx, PORCH_DECK + PLANTER_H - 0.03, PLANTER_Z), Vector3(1.28, 0.04, 0.43), soil)
		for lx: float in [-0.66, 0.66]: # corner posts and a rim, so it reads as a box
			_box(p, Vector3(bx + lx, PORCH_DECK + PLANTER_H / 2.0, PLANTER_Z), Vector3(0.1, PLANTER_H + 0.05, 0.6), box_wood)
		_box(p, Vector3(bx, PORCH_DECK + PLANTER_H + 0.01, PLANTER_Z + 0.27), Vector3(1.4, 0.06, 0.06), box_wood)
		_box(p, Vector3(bx, PORCH_DECK + PLANTER_H + 0.01, PLANTER_Z - 0.27), Vector3(1.4, 0.06, 0.06), box_wood)
	# A pair of benches and a bowling pin planter, so it looks lived-in.
	var bench := _mat(Color(0.3, 0.18, 0.1), 0.9)
	for bx: float in [2.0, 12.0]:
		_box(p, Vector3(bx, 0.6, D / 2.0 + 0.7), Vector3(2.4, 0.1, 0.6), bench)
		_box(p, Vector3(bx, 0.95, D / 2.0 + 0.45), Vector3(2.4, 0.5, 0.08), bench)


## White-painted wood for all the trim: boards with a thick coat of white paint, brush strokes and a hint of grain
## showing through, hairline cracks in the paint, patches flaked away to grey weathered wood, board joints with
## nail heads and a little rust bleed under them. One tile is about a metre. Colour plus a stored height map for
## the normal map. Cached material.
func _trim_mat() -> StandardMaterial3D:
	if _cache.has("trim_mat"):
		return _cache["trim_mat"]
	var size := 256
	var rng := RandomNumberGenerator.new()
	rng.seed = 505
	var brush := FastNoiseLite.new() # long strokes along the board
	brush.frequency = 0.02
	brush.seed = 2
	var grain := FastNoiseLite.new()
	grain.frequency = 0.03
	grain.seed = 6
	var flake := FastNoiseLite.new() # where the paint has gone
	flake.frequency = 0.035
	flake.fractal_octaves = 3
	flake.seed = 12
	var crack := FastNoiseLite.new()
	crack.noise_type = FastNoiseLite.TYPE_CELLULAR
	crack.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	crack.frequency = 0.05
	crack.seed = 31
	var col_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	var h_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	var nails: Array[Vector2] = []
	for k in range(20, size, 64):
		nails.append(Vector2(k, 128))
	for y in size:
		for x in size:
			var stroke := brush.get_noise_2d(x * 0.18, y * 4.0) # long in x, thin in y
			var wood := grain.get_noise_2d(x * 0.12, y * 2.5)
			var h := 0.62 + 0.05 * stroke + 0.03 * wood
			var paint := 0.95 + 0.03 * stroke
			var c := Color(paint, paint, paint * 0.98) * (1.0 - 0.05 * absf(wood)) # faint grain through the paint
			# hairline cracks in the dry paint
			var cr := crack.get_noise_2d(x, y)
			if cr > 0.93:
				c *= 0.72
				h -= 0.12
			# flaked patches: grey, weathered wood with the grain showing, sunk below the paint
			var fl := flake.get_noise_2d(x, y)
			if fl > 0.4:
				var gw := 0.5 + 0.5 * grain.get_noise_2d(x * 0.08, y * 5.0)
				c = Color(0.46, 0.43, 0.38) * (0.7 + 0.5 * gw)
				h = 0.35 + 0.1 * gw
			elif fl > 0.34: # the lifted edge of the paint
				c *= 0.9
				h = 0.75
			# the board joint: a dark gap, with nail heads either side of it
			var jy := absi(y - 128)
			if jy < 2:
				c *= 0.45
				h = 0.15
			elif jy == 2:
				c *= 0.8
			for n: Vector2 in nails:
				var dx := float(posmod(x - int(n.x) + 128, size) - 128)
				var dy := float(y) - 128.0
				var d := sqrt(dx * dx + dy * dy)
				if d < 3.0:
					c = Color(0.3, 0.29, 0.28)
					h = 0.85
				elif d < 5.0:
					c *= 0.88
				elif dy > 0.0 and dy < 22.0 and absf(dx) < 1.5: # rust bleeding down from the nail
					c = c.lerp(Color(0.55, 0.35, 0.22), 0.4 * (1.0 - dy / 22.0))
			col_img.set_pixel(x, y, Color(c.r, c.g, c.b, 1.0))
			h_img.set_pixel(x, y, Color(clampf(h, 0.0, 1.0), clampf(h, 0.0, 1.0), clampf(h, 0.0, 1.0), 1.0))
	col_img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(col_img)
	_cache["height%d" % tex.get_instance_id()] = h_img
	var m := StandardMaterial3D.new()
	m.albedo_color = TRIM
	m.albedo_texture = tex
	m.normal_enabled = true
	m.normal_texture = _normal_of(tex)
	m.normal_scale = 1.0
	m.roughness = 0.72
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(1.0, 1.0, 1.0)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_cache["trim_mat"] = m
	return m


## Corrugated steel sheets, one tile = one sheet wide and two courses high (the second course shifted half a sheet, as
## they are laid). Vertical ribs, overlapping seams with a lip, rows of round-head rivets, grime and rust running down
## from the seams. Colour and a stored height map (for the normal map). Tiles seamlessly sideways. Cached.
func _sheet_metal_tex() -> ImageTexture:
	if _cache.has("sheet_metal"):
		return _cache["sheet_metal"]
	var size := 512
	var half := size / 2
	var rib := 16 # px per rib
	var rng := RandomNumberGenerator.new()
	rng.seed = 311
	var rust := FastNoiseLite.new()
	rust.frequency = 0.012
	rust.seed = 8
	var streak := FastNoiseLite.new()
	streak.frequency = 0.03
	streak.seed = 21
	var heights := PackedFloat32Array()
	heights.resize(size * size)
	var col_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	var h_img := Image.create(size, size, true, Image.FORMAT_RGBA8)
	var rivets: Array[Vector2] = []
	for course in 2:
		var y0 := course * half
		var seam_x := 0 if course == 0 else half # this course's vertical seam
		for k in range(10, size, 22): # along the top lip of the course
			rivets.append(Vector2(k + (6 if course == 1 else 0), y0 + 11))
		for k in range(14, half, 24): # up the vertical seam, either side
			rivets.append(Vector2(posmod(seam_x + 9, size), y0 + k))
			rivets.append(Vector2(posmod(seam_x - 9, size), y0 + k))
	var rivet_at := {}
	for r: Vector2 in rivets:
		rivet_at[Vector2i(int(r.x), int(r.y))] = true
	for y in size:
		var course := y / half
		var ly := y % half # height within the course
		var seam_x := 0 if course == 0 else half
		for x in size:
			var ph := float(x % rib) / float(rib) * TAU
			var h := 0.5 + 0.5 * sin(ph) # the ribs
			var shade := 0.88 + 0.12 * h
			# the horizontal lap: a raised lip along the top of each course, shadow under it
			if ly < 7:
				h = 0.9
				shade = 1.08
			elif ly < 12:
				h = 0.15
				shade = 0.55
			# the vertical butt seam, a thin overlap
			var dx := absi(posmod(x - seam_x + half, size) - half)
			if dx < 2:
				h = 0.95
				shade = 0.5
			elif dx < 4:
				h = 0.7 * h
				shade *= 0.8
			# rivet heads
			var near_rivet := 0.0
			for ox in range(-4, 5):
				for oy in range(-4, 5):
					if rivet_at.has(Vector2i(posmod(x + ox, size), posmod(y + oy, size))):
						var rd := sqrt(float(ox * ox + oy * oy))
						if rd <= 3.7:
							near_rivet = maxf(near_rivet, 1.0 - rd / 4.2)
			if near_rivet > 0.0:
				h = maxf(h, 0.7 + near_rivet * 0.4)
				shade = lerpf(shade, 1.2 - (0.0 if near_rivet > 0.5 else 0.4), 0.8)
			heights[y * size + x] = h
			# rust and grime: patchy, and streaked downward from the seams
			var grime := rust.get_noise_2d(x * 1.0, y * 0.35) * 0.5 + 0.5
			var drip := streak.get_noise_2d(x * 3.0, y * 0.25) * 0.5 + 0.5
			var near_seam := 1.0 if (ly < 14 or dx < 6) else 0.0
			var rusty := clampf((grime - 0.6) * 2.4 + near_seam * 0.3 * drip + (1.0 - float(ly) / float(half)) * 0.05, 0.0, 0.9)
			var steel := Color(0.78, 0.82, 0.85) * shade * (0.92 + 0.08 * rust.get_noise_2d(x * 0.3, y * 0.3))
			var c := steel.lerp(Color(0.5, 0.27, 0.14) * shade, rusty)
			col_img.set_pixel(x, y, Color(c.r, c.g, c.b, 1.0))
			h_img.set_pixel(x, y, Color(h, h, h, 1.0))
	col_img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(col_img)
	_cache["sheet_metal"] = tex
	_cache["height%d" % tex.get_instance_id()] = h_img
	return tex


func _silo() -> void:
	var sheets := _sheet_metal_tex()
	var metal := StandardMaterial3D.new()
	metal.albedo_color = Color(0.62, 0.66, 0.7)
	metal.albedo_texture = sheets
	metal.normal_enabled = true
	metal.normal_texture = _normal_of(sheets)
	metal.normal_scale = 1.2
	metal.roughness = 0.55
	metal.metallic = 0.35
	metal.uv1_scale = Vector3(6.0, 5.0, 1.0) # 6 sheets round, 10 courses (two to a tile) up
	metal.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var s := Node3D.new()
	s.name = "Silo"
	s.position = Vector3(W / 2.0 + 2.6, 0.0, 3.0)
	add_child(s)
	_cyl(s, Vector3(0.0, 5.8, 0.0), 2.6, 11.6, metal)
	var dome := MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 2.6
	hm.height = 2.6
	hm.is_hemisphere = true
	dome.mesh = hm
	dome.material_override = _mat(Color(0.3, 0.32, 0.34), 0.5)
	dome.position = Vector3(0.0, 11.6, 0.0)
	s.add_child(dome)
	var band := _mat(Color(0.2, 0.22, 0.24), 0.5)
	for y: float in [1.5, 3.8, 6.1, 8.4, 10.7]:
		_cyl(s, Vector3(0.0, y, 0.0), 2.66, 0.14, band)
	_cyl(s, Vector3(0.0, 0.2, 0.0), 3.0, 0.4, _mat(Color(0.3, 0.3, 0.3), 0.95))


# ------------------------------------------------------------------ the thing in the trees

## A very tall, very thin black figure standing perfectly still far off in the trees, tall as a pine: a siren-headed thing (a
## hub with two pairs of loudspeaker horns on a bare neck), arms to below its knees, long spidery fingers and torn rags.
## It has no light on it: just a shape against the dusk. One merged mesh, drawn unshaded so it stays a pure silhouette.
func _figure() -> void:
	var f := Node3D.new()
	f.name = "Figure"
	f.position = FIGURE_AT
	f.rotation.y = atan2(4.0 - FIGURE_AT.x, 44.0 - FIGURE_AT.z) # front (+Z) faces the player's spawn point
	f.scale = Vector3.ONE * SIREN_SCALE
	add_child(f)
	var rng := RandomNumberGenerator.new()
	rng.seed = 13
	var c := Color(1, 1, 1)
	var parts: Array = []
	var ball := func(at: Vector3, size: Vector3) -> void:
		parts.append([_blob(10, 6), Transform3D(Basis.from_scale(size), at), c])
	# legs: long and thin, with knees that bend a little the wrong way, and long narrow feet
	for sx: float in [-1.0, 1.0]:
		var hip := Vector3(sx * 0.1, 1.55, 0.0)
		var knee := Vector3(sx * 0.12, 0.85, 0.05)
		var ankle := Vector3(sx * 0.1, 0.08, -0.03)
		parts.append(_limb(hip, knee, 0.075, 0.05, c, 8))
		parts.append(_limb(knee, ankle, 0.05, 0.03, c, 8))
		parts.append(_limb(ankle, Vector3(sx * 0.1, 0.03, 0.26), 0.03, 0.015, c, 6))
		ball.call(knee, Vector3(0.055, 0.055, 0.055))
	ball.call(Vector3(0.0, 1.58, 0.0), Vector3(0.2, 0.12, 0.12)) # pelvis
	# a long narrow trunk, hunched forward, with a ribcage and very narrow, uneven shoulders
	parts.append(_limb(Vector3(0.0, 1.55, 0.0), Vector3(0.0, 2.2, 0.06), 0.11, 0.15, c, 10))
	ball.call(Vector3(0.0, 2.15, 0.06), Vector3(0.19, 0.28, 0.12))
	parts.append(_limb(Vector3(-0.3, 2.4, 0.07), Vector3(0.28, 2.37, 0.07), 0.04, 0.04, c, 6))
	# a tall bare neck, and on top a hub with two pairs of big loudspeaker horns pointing out and forward
	var hub := Vector3(0.0, 2.98, 0.2)
	parts.append(_limb(Vector3(0.0, 2.38, 0.07), Vector3(0.0, 2.72, 0.2), 0.055, 0.045, c, 8))
	parts.append(_limb(Vector3(0.0, 2.68, 0.2), Vector3(0.0, 3.38, 0.2), 0.09, 0.07, c, 10))
	parts.append(_limb(Vector3(0.0, 3.33, 0.2), Vector3(0.0, 3.58, 0.2), 0.02, 0.02, c, 5)) # a mast on top
	for sx: float in [-1.0, 1.0]:
		for row in 2:
			var y := hub.y + 0.22 * float(row) - 0.05
			var root := Vector3(sx * 0.05, y, hub.z)
			var mouth := Vector3(sx * (0.3 + 0.04 * float(row)), y + 0.01 * float(row), hub.z + 0.24 - 0.04 * float(row))
			var dir := (mouth - root).normalized()
			parts.append(_limb(root, mouth, 0.03, 0.11, c, 12)) # the flaring horn
			parts.append(_limb(mouth - dir * 0.02, mouth, 0.125, 0.125, c, 12)) # its rim
	# arms to below the knees, with elbows, and long, spidery fingers
	for sx: float in [-1.0, 1.0]:
		var sh := Vector3(sx * 0.3, 2.4, 0.07)
		var el := Vector3(sx * 0.4, 1.5, 0.0)
		var wr := Vector3(sx * 0.37, 0.72, 0.12)
		parts.append(_limb(sh, el, 0.042, 0.03, c, 8))
		parts.append(_limb(el, wr, 0.03, 0.022, c, 8))
		ball.call(el, Vector3(0.036, 0.036, 0.036))
		ball.call(wr + Vector3(0.0, -0.05, 0.0), Vector3(0.035, 0.07, 0.02))
		for k in 4:
			var fx := (float(k) - 1.5) * 0.02
			var len := rng.randf_range(0.28, 0.42)
			var tip := wr + Vector3(fx + sx * rng.randf_range(0.0, 0.03), -0.1 - len, 0.02 + rng.randf_range(-0.03, 0.05))
			parts.append(_limb(wr + Vector3(fx, -0.07, 0.0), tip, 0.011, 0.004, c, 4))
	# a few torn rags hanging from the waist and shoulders
	for i in 9:
		var a := TAU * float(i) / 9.0 + rng.randf() * 0.4
		var top := Vector3(cos(a) * 0.15, rng.randf_range(1.5, 2.2), sin(a) * 0.09 + 0.02)
		var drop := rng.randf_range(0.4, 1.1)
		parts.append(_limb(top, top + Vector3(cos(a) * 0.04, -drop, sin(a) * 0.03), 0.04, 0.004, c, 4))
	var mi := MeshInstance3D.new()
	mi.mesh = _merge(parts)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.012, 0.016, 0.03)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	f.add_child(mi)


# ------------------------------------------------------------------ the car

const BEETLE_MODEL: PackedScene = preload("res://assets/alley/alley_beetle.glb")


## The player's car: a mint-condition vintage round-backed two-door, modelled in Blender (blender/barn/alley_beetle.py).
## Its make is made up ("Bumblebug"): only the number plate is added here. Nose points to -Z.
func _beetle() -> void:
	var car := BEETLE_MODEL.instantiate() as Node3D
	car.name = "Beetle"
	car.position = BEETLE_AT
	car.rotation.y = PI # the model's nose points to -Z; here it faces the far-side block
	add_child(car)
	var stray := car.find_child("Cube", true, false)
	if stray != null:
		stray.queue_free()
	# The car is parked with everything off: the head and tail lamps are plain glass, not glowing.
	for mi: Node in car.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i) as StandardMaterial3D
			if mat != null and mat.emission_enabled and (String(mat.resource_name).contains("lamp") or String(mat.resource_name).contains("tail")):
				var off := mat.duplicate() as StandardMaterial3D
				off.emission_enabled = false
				off.albedo_color = off.albedo_color.darkened(0.45)
				m.set_surface_override_material(i, off)
	for l: Node in car.find_children("*", "Light3D", true, false):
		l.queue_free()
	var plate := _label("BB 1963", Color(0.1, 0.1, 0.3), 0.34)
	plate.position = Vector3(0.0, 0.58, 2.075)
	car.add_child(plate)


# ------------------------------------------------------------------ the freeway

## A wide road across the far end of the access road, with cars on it, so the road comes from somewhere.
func _freeway() -> void:
	var f := Node3D.new()
	f.name = "Freeway"
	f.position = Vector3(0.0, 0.0, FREEWAY_Z)
	add_child(f)
	var asphalt := _mat(Color(0.5, 0.5, 0.55), 0.85, _speckle(Color(0.07, 0.07, 0.08), Color(0.15, 0.15, 0.17), 0.08), 0.2)
	var white := _mat(Color(0.85, 0.85, 0.8), 0.9)
	var yellow := _mat(Color(0.9, 0.7, 0.15), 0.9)
	_box(f, Vector3(0.0, 0.04, 0.0), Vector3(800.0, 0.08, 22.0), asphalt)
	for sz: float in [-1.0, 1.0]:
		_box(f, Vector3(0.0, 0.09, sz * 10.2), Vector3(800.0, 0.02, 0.25), white)
	_box(f, Vector3(0.0, 0.09, -0.25), Vector3(800.0, 0.02, 0.15), yellow)
	_box(f, Vector3(0.0, 0.09, 0.25), Vector3(800.0, 0.02, 0.15), yellow)
	for i in 60:
		for lane: float in [-5.2, 5.2]:
			_box(f, Vector3(-300.0 + 10.0 * float(i), 0.09, lane), Vector3(3.0, 0.02, 0.18), white)
	# Guardrails along both sides, broken where the access road joins.
	var rail := _mat(Color(0.55, 0.57, 0.6), 0.5)
	for sz: float in [-1.0, 1.0]:
		for seg in [[-400.0, -8.0], [16.0, 400.0]] if sz < 0.0 else [[-400.0, 400.0]]:
			var a: float = seg[0]
			var b: float = seg[1]
			_box(f, Vector3((a + b) / 2.0, 0.7, sz * 11.6), Vector3(b - a, 0.3, 0.1), rail)
	# Tall lamps along the far side.
	var iron := _mat(Color(0.05, 0.05, 0.06), 0.5)
	for i in 14:
		var x := -240.0 + 38.0 * float(i)
		_cyl(f, Vector3(x, 5.0, 12.5), 0.15, 10.0, iron)
		_box(f, Vector3(x, 10.0, 11.4), Vector3(0.5, 0.15, 2.6), iron)
		_box(f, Vector3(x, 9.9, 10.4), Vector3(0.4, 0.06, 0.7), _glow(Color(1.0, 0.78, 0.45), 6.0))
	# A green sign for the turn-off.
	var gs := Node3D.new()
	gs.position = Vector3(-14.0, 0.0, -12.5)
	f.add_child(gs)
	for sx: float in [-2.6, 2.6]:
		_box(gs, Vector3(sx, 2.0, 0.0), Vector3(0.2, 4.0, 0.2), iron)
	_box(gs, Vector3(0.0, 4.6, 0.0), Vector3(6.4, 2.6, 0.15), _mat(Color(0.04, 0.35, 0.18), 0.6))
	var gl := _label("BARNABY'S BOWLING BARN
NEXT RIGHT", Color(0.95, 0.95, 0.9), 8.0)
	gl.position = Vector3(0.0, 4.6, 0.12)
	gs.add_child(gl)
	# Cars with their lights on: [x, lane z, direction].
	var car_cols: Array[Color] = [Color(0.5, 0.1, 0.1), Color(0.15, 0.2, 0.4), Color(0.7, 0.7, 0.7), Color(0.1, 0.1, 0.12), Color(0.2, 0.35, 0.2)]
	var cars := [[-90.0, -7.8, 1.0], [-35.0, -3.0, 1.0], [60.0, -7.8, 1.0], [120.0, -3.0, 1.0], [-120.0, 3.0, -1.0], [-20.0, 7.8, -1.0], [45.0, 3.0, -1.0], [150.0, 7.8, -1.0], [-170.0, -7.8, 1.0], [95.0, 7.8, -1.0]]
	for i in cars.size():
		var c: Array = cars[i]
		var cx: float = c[0]
		var cz: float = c[1]
		var dir: float = c[2]
		_box(f, Vector3(cx, 0.65, cz), Vector3(4.2, 0.8, 1.8), _mat(car_cols[i % car_cols.size()], 0.5))
		_box(f, Vector3(cx - 0.2 * dir, 1.3, cz), Vector3(2.3, 0.6, 1.6), _mat(Color(0.08, 0.1, 0.14), 0.3))
		for lz: float in [-0.6, 0.6]:
			_box(f, Vector3(cx + 2.1 * dir, 0.7, cz + lz), Vector3(0.1, 0.2, 0.35), _glow(Color(1.0, 0.95, 0.75), 6.0))
			_box(f, Vector3(cx - 2.1 * dir, 0.7, cz + lz), Vector3(0.1, 0.2, 0.35), _glow(Color(1.0, 0.1, 0.05), 4.0))


# ------------------------------------------------------------------ the big sign

## A tall bowling pin made by turning a profile, in cream with two red neck stripes.
func _pin_mesh() -> ArrayMesh:
	var prof: Array[Vector2] = [Vector2(0.17, 0.0), Vector2(0.19, 0.06), Vector2(0.25, 0.22), Vector2(0.27, 0.32), Vector2(0.22, 0.48),
			Vector2(0.13, 0.6), Vector2(0.11, 0.68), Vector2(0.13, 0.76), Vector2(0.17, 0.84), Vector2(0.17, 0.92),
			Vector2(0.12, 0.98), Vector2(0.0, 1.0)]
	var rows := 60
	var segs := 20
	var rad: Array[float] = []
	for i in rows + 1:
		var t := float(i) / float(rows)
		var r := 0.0
		for j in prof.size() - 1:
			if t >= prof[j].y and t <= prof[j + 1].y and prof[j + 1].y > prof[j].y:
				r = lerpf(prof[j].x, prof[j + 1].x, (t - prof[j].y) / (prof[j + 1].y - prof[j].y))
				break
		rad.append(r)
	var cream := Color(0.95, 0.92, 0.84)
	var red := Color(0.75, 0.08, 0.06)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rows:
		var y0 := float(i) / float(rows)
		var y1 := float(i + 1) / float(rows)
		var mid := (y0 + y1) / 2.0
		var col := red if (mid > 0.70 and mid < 0.745) or (mid > 0.775 and mid < 0.82) else cream
		for k in segs:
			var a0 := TAU * float(k) / float(segs)
			var a1 := TAU * float(k + 1) / float(segs)
			var p00 := Vector3(cos(a0) * rad[i], y0, sin(a0) * rad[i])
			var p01 := Vector3(cos(a1) * rad[i], y0, sin(a1) * rad[i])
			var p10 := Vector3(cos(a0) * rad[i + 1], y1, sin(a0) * rad[i + 1])
			var p11 := Vector3(cos(a1) * rad[i + 1], y1, sin(a1) * rad[i + 1])
			var dr := rad[i + 1] - rad[i]
			var dy := y1 - y0
			var nr := Vector2(dy, -dr).normalized()
			var n0 := Vector3(cos(a0) * nr.x, nr.y, sin(a0) * nr.x)
			var n1 := Vector3(cos(a1) * nr.x, nr.y, sin(a1) * nr.x)
			var nm := (n0 + n1).normalized()
			_tri(st, p00, p01, p11, nm, col)
			_tri(st, p00, p11, p10, nm, col)
	var mesh := ArrayMesh.new()
	st.commit(mesh)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.3
	mesh.surface_set_material(0, m)
	return mesh


func _sign() -> void:
	var s := Node3D.new()
	s.name = "Sign"
	s.position = SIGN_AT
	add_child(s)
	var wood := _mat(Color(0.2, 0.12, 0.08), 0.9, _planks(false), 0.4)
	var red := _mat(BARN_RED, 0.8, _planks(false), 0.4)
	var cream := _trim_mat()
	var navy := _mat(Color(0.05, 0.06, 0.14), 0.6)
	for sx: float in [-4.6, 4.6]:
		_box(s, Vector3(sx, SIGN_POST_H / 2.0, 0.0), Vector3(0.7, SIGN_POST_H, 0.7), wood)
	_box(s, Vector3(0.0, 0.5, 0.0), Vector3(12.8, 1.0, 1.6), _mat(Color(0.3, 0.3, 0.3), 0.95)) # stone footing
	var w := SIGN_SIZE.x
	var h := SIGN_SIZE.y
	_box(s, Vector3(0.0, SIGN_Y, 0.0), Vector3(w, h, 0.7), red)
	for sz: float in [-1.0, 1.0]:
		_box(s, Vector3(0.0, SIGN_Y, sz * 0.37), Vector3(w - 1.0, h - 1.0, 0.06), cream)
		_box(s, Vector3(0.0, SIGN_Y, sz * 0.4), Vector3(w - 1.25, h - 1.25, 0.06), navy)
		var l1 := _text3d("BARNABY'S", GOLD, 9.2, 0.2)
		l1.position = Vector3(0.0, SIGN_Y + 2.0, sz * 0.45)
		var l2 := _text3d("BOWLING BARN", Color(0.97, 0.93, 0.82), 9.2, 0.2)
		l2.position = Vector3(0.0, SIGN_Y - 0.35, sz * 0.45)
		var l3 := _text3d("LANES  *  ARCADE  *  SNACKS", Color(0.95, 0.5, 0.35), 8.0, 0.16)
		l3.position = Vector3(0.0, SIGN_Y - 2.4, sz * 0.45)
		if sz < 0.0:
			for l: Node3D in [l1, l2, l3]:
				l.rotation.y = PI
		s.add_child(l1)
		s.add_child(l2)
		s.add_child(l3)
	# Chaser bulbs round the red frame.
	var bulb := SphereMesh.new()
	bulb.radius = 0.11
	bulb.height = 0.22
	bulb.radial_segments = 8
	bulb.rings = 4
	bulb.material = _glow(Color(1.0, 0.85, 0.5), 5.0)
	# Two interleaved sets, A and B, every other bulb round the frame: they take turns (see _tick_bulbs).
	var spots: Array[Array] = [[], []]
	var hx := w / 2.0 - 0.25
	var hy := h / 2.0 - 0.25
	var step := 0.5
	var x := -hx
	var n := 0
	while x <= hx + 0.01:
		for sy: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				spots[(n + (0 if sy < 0.0 else 1)) % 2].append(Vector3(x, SIGN_Y + sy * hy, sz * 0.4))
		x += step
		n += 1
	var y := -hy + step
	var m := 0
	while y < hy - 0.01:
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				spots[(m + (0 if sx < 0.0 else 1)) % 2].append(Vector3(sx * hx, SIGN_Y + y, sz * 0.4))
		y += step
		m += 1
	for g in 2:
		var gm := MultiMesh.new()
		gm.transform_format = MultiMesh.TRANSFORM_3D
		var bm := bulb.duplicate() as SphereMesh
		bm.material = _glow(Color(1.0, 0.85, 0.5), 5.0) # each set has its own, so one can go dark while the other shines
		gm.mesh = bm
		gm.instance_count = spots[g].size()
		for i in spots[g].size():
			gm.set_instance_transform(i, Transform3D(Basis(), spots[g][i]))
		var bulbs := MultiMeshInstance3D.new()
		bulbs.name = "BulbsA" if g == 0 else "BulbsB"
		bulbs.multimesh = gm
		bulbs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		s.add_child(bulbs)
	# The big pin and ball standing on top.
	var pin := MeshInstance3D.new()
	pin.mesh = _pin_mesh()
	pin.scale = Vector3(4.2, 4.2, 4.2)
	pin.position = Vector3(-3.4, SIGN_Y + h / 2.0, 0.0)
	s.add_child(pin)
	var ball := MeshInstance3D.new()
	var bm := SphereMesh.new()
	bm.radius = 1.15
	bm.height = 2.3
	ball.mesh = bm
	var bmat := _mat(Color(0.03, 0.03, 0.06), 0.18)
	bmat.metallic = 0.4
	ball.material_override = bmat
	ball.position = Vector3(3.2, SIGN_Y + h / 2.0 + 1.15, 0.0)
	s.add_child(ball)
	for hole: Vector3 in [Vector3(-0.3, 0.55, 1.0), Vector3(0.3, 0.55, 1.0), Vector3(0.0, 0.1, 1.1)]:
		var hm := MeshInstance3D.new()
		var cm := SphereMesh.new()
		cm.radius = 0.14
		cm.height = 0.28
		hm.mesh = cm
		hm.material_override = _mat(Color.BLACK, 0.5)
		hm.position = ball.position + hole.normalized() * 1.12
		s.add_child(hm)
	# Floodlights from the ground, and a halo of light on the grass.
	for sx: float in [-4.0, 4.0]:
		_box(s, Vector3(sx, 0.2, 4.5), Vector3(0.5, 0.4, 0.5), _mat(Color(0.05, 0.05, 0.05)))
		var sp := SpotLight3D.new()
		sp.light_color = Color(1.0, 0.85, 0.6)
		sp.light_energy = 20.0
		sp.spot_range = 30.0
		sp.spot_angle = 40.0
		sp.spot_attenuation = 0.6
		s.add_child(sp)
		sp.look_at_from_position(Vector3(sx, 0.5, 4.5), Vector3(sx * 0.3, SIGN_Y, 0.0))
	var glow := OmniLight3D.new()
	glow.light_color = Color(1.0, 0.75, 0.4)
	glow.light_energy = 1.6
	glow.omni_range = 18.0
	glow.position = Vector3(0.0, SIGN_Y, 3.0)
	s.add_child(glow)


func _lamps() -> void:
	var steel := _mat(Color(0.2, 0.22, 0.22), 0.45)
	var dark := _mat(Color(0.1, 0.11, 0.11), 0.5)
	var concrete := _mat(Color(0.42, 0.42, 0.4), 0.95)
	for i in LAMP_POSTS.size():
		var p := LAMP_POSTS[i]
		var lamp := Node3D.new()
		lamp.name = "Lamp%d" % i
		lamp.position = Vector3(p.x, 0.0, p.y)
		add_child(lamp)
		# Foot: a concrete plinth with anchor bolts, then a flared steel base and a tapering pole with a service hatch.
		_cyl(lamp, Vector3(0.0, 0.25, 0.0), 0.3, 0.5, concrete)
		for k in 4:
			var a := TAU * float(k) / 4.0 + 0.78
			_cyl(lamp, Vector3(cos(a) * 0.19, 0.55, sin(a) * 0.19), 0.025, 0.12, dark)
		_cyl(lamp, Vector3(0.0, 0.85, 0.0), 0.2, 0.7, steel, 0.14)
		_cyl(lamp, Vector3(0.0, 1.25, 0.0), 0.17, 0.1, dark) # collar
		_cyl(lamp, Vector3(0.0, 3.8, 0.0), 0.13, 5.1, steel, 0.075)
		_cyl(lamp, Vector3(0.0, 2.3, 0.0), 0.15, 0.06, dark) # band
		_box(lamp, Vector3(0.0, 1.9, 0.13), Vector3(0.18, 0.4, 0.04), dark) # hatch
		# The arm points in towards the middle of the car park.
		var to := Vector2(-p.x, 25.0 - p.y)
		if to.length() < 1.0:
			to = Vector2(0.0, 1.0)
		to = to.normalized()
		var arm := Node3D.new()
		arm.name = "Arm"
		arm.position = Vector3(0.0, 6.3, 0.0)
		arm.rotation.y = atan2(-to.y, to.x)
		lamp.add_child(arm)
		_cyl(arm, Vector3(0.0, 0.0, 0.0), 0.1, 0.16, dark) # cap on the pole
		var rise := _cyl(arm, Vector3(0.2, 0.2, 0.0), 0.05, 0.56, steel)
		rise.rotation.z = -PI / 4.0
		var reach := _cyl(arm, Vector3(1.1, 0.4, 0.0), 0.045, 1.6, steel)
		reach.rotation.z = PI / 2.0
		var brace := _cyl(arm, Vector3(0.7, 0.1, 0.0), 0.02, 1.0, dark) # support strut under the arm
		brace.rotation.z = -PI / 3.4
		# The cobra head: a rounded housing, a dark cap, and the bright lens underneath.
		_box(arm, Vector3(1.95, 0.4, 0.0), Vector3(1.0, 0.13, 0.36), steel)
		_box(arm, Vector3(1.95, 0.49, 0.0), Vector3(0.8, 0.06, 0.28), dark)
		_cyl(arm, Vector3(2.45, 0.4, 0.0), 0.18, 0.13, steel)
		_cyl(arm, Vector3(1.45, 0.4, 0.0), 0.18, 0.13, steel)
		var head := _box(arm, Vector3(1.95, 0.32, 0.0), Vector3(0.9, 0.04, 0.28), _glow(Color(1.0, 0.82, 0.5), 5.0))
		head.name = "Head"
		_box(arm, Vector3(1.95, 0.35, 0.0), Vector3(0.98, 0.03, 0.33), dark) # lens frame
		var light := OmniLight3D.new()
		light.name = "Light"
		light.light_color = Color(1.0, 0.8, 0.5)
		light.light_energy = LAMP_ENERGY
		light.omni_range = 17.0
		light.position = Vector3(1.95, -0.3, 0.0)
		arm.add_child(light)


## A cellar hatch in the east wall, behind the silo: two slanted doors on concrete cheeks. It is chained shut with a padlock
## on the odd nights before the last (1, 3, 5), shut but unchained on the even ones, and standing open on night 7.
func _cellar() -> void:
	var root := Node3D.new()
	root.name = "Cellar"
	root.position = CELLAR_AT
	root.scale = Vector3.ONE * 1.3
	add_child(root)
	var concrete := _mat(Color(0.5, 0.5, 0.47), 0.95, _speckle(Color(0.36, 0.36, 0.34), Color(0.58, 0.58, 0.55), 0.08), 0.5)
	var wood := _mat(Color(0.55, 0.45, 0.4), 0.9, _planks(false), 0.5)
	var iron := _mat(Color(0.12, 0.12, 0.13), 0.45)
	iron.metallic = 0.7
	var black := StandardMaterial3D.new()
	black.albedo_color = Color(0.0, 0.0, 0.0)
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var ang := atan2(0.95, 2.0)
	var slope := Node3D.new()
	slope.position = Vector3(1.0, 0.475, 0.0)
	slope.rotation.z = -ang
	root.add_child(slope)
	for sz: float in [-1.0, 1.0]:
		_box(slope, Vector3(0.0, -0.62, sz * 1.12), Vector3(2.2, 1.2, 0.2), concrete) # the cheek walls
	_box(slope, Vector3(0.0, -0.08, 0.0), Vector3(2.1, 0.02, 2.0), black) # the dark below
	_box(root, Vector3(0.1, 0.97, 0.0), Vector3(0.22, 0.12, 2.5), concrete) # lintel at the wall
	var open := night >= LIGHTS_OUT_NIGHT
	for sz: float in [-1.0, 1.0]:
		var hinge := Node3D.new() # each leaf hinges on its outer edge
		hinge.position = Vector3(0.0, 0.0, sz * 1.0)
		hinge.rotation.x = sz * deg_to_rad(108.0) if open else 0.0
		slope.add_child(hinge)
		_box(hinge, Vector3(0.0, 0.0, -sz * 0.5), Vector3(2.2, 0.08, 1.0), wood)
		for bx: float in [-0.7, 0.0, 0.7]: # iron straps across the boards
			_box(hinge, Vector3(bx, 0.045, -sz * 0.5), Vector3(0.1, 0.02, 0.96), iron)
		# a pull handle
		_box(hinge, Vector3(0.45, 0.07, -sz * 0.18), Vector3(0.04, 0.05, 0.04), iron)
		_box(hinge, Vector3(0.45, 0.07, -sz * 0.42), Vector3(0.04, 0.05, 0.04), iron)
		_box(hinge, Vector3(0.45, 0.1, -sz * 0.3), Vector3(0.04, 0.02, 0.28), iron)
	if not open and night % 2 == 1 or night == 0:
		# A chain through both handles and round the seam, closed with a brass padlock.
		var link := TorusMesh.new()
		link.inner_radius = 0.026
		link.outer_radius = 0.042
		link.rings = 8
		link.ring_segments = 5
		link.material = iron
		for i in 19:
			var m := MeshInstance3D.new()
			m.mesh = link
			m.position = Vector3(0.45, 0.125, -0.55 + 0.06 * float(i))
			m.rotation = Vector3(0.0, 0.0, 0.0) if i % 2 == 0 else Vector3(0.0, 0.0, PI / 2.0)
			slope.add_child(m)
		for i in 8: # the slack hanging down the slope from the padlock
			var m := MeshInstance3D.new()
			m.mesh = link
			m.position = Vector3(0.45 + 0.05 * float(i + 1), 0.115 - 0.004 * float(i), 0.0)
			m.rotation = Vector3(PI / 2.0, 0.0, 0.0) if i % 2 == 0 else Vector3(0.0, 0.0, 0.0)
			slope.add_child(m)
		var brass := _mat(Color(0.72, 0.55, 0.2), 0.35)
		brass.metallic = 0.8
		_box(slope, Vector3(0.45, 0.17, 0.0), Vector3(0.1, 0.12, 0.06), brass)
		_cyl(slope, Vector3(0.45, 0.25, 0.0), 0.022, 0.1, brass)
	if colliders:
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(2.3, 0.6, 2.5)
		cs.shape = bs
		cs.position = Vector3(1.15, 0.3, 0.0)
		body.add_child(cs)
		root.add_child(body)


## Rain: streaks falling in a box round the camera (the box follows it), and a loop of rain noise.
func _rain() -> void:
	var rain := GPUParticles3D.new()
	rain.name = "Rain"
	rain.amount = 5000
	rain.lifetime = 0.9
	rain.preprocess = 1.0
	rain.local_coords = false
	rain.visibility_aabb = AABB(Vector3(-40.0, -30.0, -40.0), Vector3(80.0, 40.0, 80.0))
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(22.0, 0.5, 22.0)
	pm.direction = Vector3(0.18, -1.0, 0.05)
	pm.spread = 2.0
	pm.initial_velocity_min = 17.0
	pm.initial_velocity_max = 21.0
	pm.gravity = Vector3(0.0, -6.0, 0.0)
	pm.particle_flag_align_y = true
	rain.process_material = pm
	var streak := BoxMesh.new()
	streak.size = Vector3(0.012, 0.6, 0.012)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.7, 0.82, 0.24)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.disable_fog = true
	streak.material = mat
	rain.draw_pass_1 = streak
	rain.position = Vector3(0.0, 9.0, 24.0)
	add_child(rain)
	_rain_node = rain
	var hiss := AudioStreamPlayer.new()
	hiss.name = "RainSound"
	hiss.stream = _rain_loop()
	hiss.volume_db = -13.0
	hiss.autoplay = true
	add_child(hiss)


## A few seconds of rain noise (hiss with a slow swell), cross-faded at the seam so it loops cleanly.
func _rain_loop() -> AudioStreamWAV:
	var rate := 22050
	var n := rate * 4
	var fade := rate / 4
	var r := RandomNumberGenerator.new()
	r.seed = 11
	var raw := PackedFloat32Array()
	raw.resize(n + fade)
	var lp := 0.0
	var lp2 := 0.0
	for i in n + fade:
		var white := r.randf_range(-1.0, 1.0)
		lp += (white - lp) * 0.45
		lp2 += (white - lp2) * 0.04
		var swell := 0.8 + 0.2 * sin(float(i) / float(rate) * TAU * 0.35)
		raw[i] = (lp * 0.55 + lp2 * 0.9) * swell
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in n:
		var v := raw[i]
		if i < fade:
			var t := float(i) / float(fade)
			v = raw[i] * t + raw[n + i] * (1.0 - t)
		data.encode_s16(i * 2, int(clampf(v * 0.5, -1.0, 1.0) * 32000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = rate
	w.stereo = false
	w.data = data
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_begin = 0
	w.loop_end = n
	return w


## Where a boot print lies on the ground: a little above whatever is under it (porch deck, asphalt, gravel or grass).
func _ground_y(x: float, z: float) -> float:
	if z < BAY_FRONT + 1.8 and absf(x - BAY_X) < 5.3 and z > BAY_FRONT:
		return PORCH_DECK + 0.012
	if absf(x) < 27.0 and z > 13.5 and z < 38.5:
		return 0.085
	if absf(x) < 26.0 and z < 13.0:
		return 0.07
	return 0.065


## A boot print, toe up: a sole and a heel with a gap between, tread notches cut out, ragged edges, in wet mud.
func _boot_texture() -> ImageTexture:
	var img := Image.create(32, 64, false, Image.FORMAT_RGBA8)
	var noise := FastNoiseLite.new()
	noise.frequency = 0.35
	noise.seed = 5
	for y in 64:
		for x in 32:
			var dx := float(x) - 16.0
			var sole := (dx / 11.0) * (dx / 11.0) + ((float(y) - 20.0) / 18.0) * ((float(y) - 20.0) / 18.0)
			var heel := (dx / 9.0) * (dx / 9.0) + ((float(y) - 52.0) / 8.0) * ((float(y) - 52.0) / 8.0)
			var edge := noise.get_noise_2d(x, y) * 0.22
			var inside := sole + edge < 1.0 or heel + edge < 1.0
			if inside and y < 44 and (y % 6 == 2 or y % 6 == 3) and x > 5 and x < 27:
				inside = noise.get_noise_2d(x * 3, y * 3) > 0.15 # tread: broken ridges
			img.set_pixel(x, y, Color(0.09, 0.055, 0.03, 1.0) if inside else Color(0.0, 0.0, 0.0, 0.0))
	return ImageTexture.create_from_image(img)


## Night 7: a trail of muddy boot prints from the front doors, along the front, round the east end past the silo and
## to the cellar hatch. The mud wears off along the way, so they are darkest by the doors.
func _footprints() -> void:
	# A smooth, wandering line through a few waypoints (a Catmull-Rom curve with a slow sideways drift on top), not straight
	# runs and corners: someone cutting the corner round the silo, not marching on a grid.
	var way: Array[Vector2] = [Vector2(BAY_X, BAY_FRONT + 0.3), Vector2(BAY_X + 0.9, 13.5), Vector2(-6.0, 13.7), Vector2(0.0, 14.6),
			Vector2(8.0, 13.6), Vector2(15.0, 14.7), Vector2(22.0, 13.9), Vector2(27.2, 10.5), Vector2(28.3, 5.0),
			Vector2(27.0, -0.8), Vector2(25.9, -3.7), Vector2(CELLAR_AT.x + 3.2, CELLAR_AT.z + 0.2)]
	var line: Array[Vector2] = []
	for k in way.size() - 1:
		var p0 := way[maxi(k - 1, 0)]
		var p1 := way[k]
		var p2 := way[k + 1]
		var p3 := way[mini(k + 2, way.size() - 1)]
		for q in 24:
			var t := float(q) / 24.0
			line.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t * t * t))
	line.append(way[way.size() - 1])
	var drift := FastNoiseLite.new()
	drift.seed = 21
	drift.frequency = 0.06
	var along: Array[float] = [0.0]
	for k in range(1, line.size()):
		along.append(along[k - 1] + line[k].distance_to(line[k - 1]))
	var length: float = along[along.size() - 1]
	var steps: Array = []
	var side := 1.0
	var d := 0.0
	var k := 0
	while d < length:
		while k < line.size() - 2 and along[k + 1] < d:
			k += 1
		var seg_len := maxf(along[k + 1] - along[k], 0.0001)
		var f := clampf((d - along[k]) / seg_len, 0.0, 1.0)
		var dir := (line[k + 1] - line[k]).normalized()
		var base := line[k].lerp(line[k + 1], f)
		var fade_in := minf(d / 3.0, 1.0) * minf((length - d) / 3.0, 1.0) # no wander right at the doors and the hatch
		var wander := drift.get_noise_1d(d) * 0.9 * fade_in
		var perp := Vector2(-dir.y, dir.x)
		var at := base + perp * (wander + side * 0.13 + _rng.randf_range(-0.05, 0.05)) + dir * _rng.randf_range(-0.05, 0.05)
		var near_lamp := false
		for lp: Vector2 in LAMP_POSTS:
			if at.distance_to(lp) < 0.6:
				near_lamp = true
		if not near_lamp:
			# toes turned out a touch, each foot a little off the line of travel
			steps.append([at, dir, side, d / length, -side * 0.12 + _rng.randf_range(-0.16, 0.16)])
		d += _rng.randf_range(0.62, 0.84)
		side = -side
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var quad := QuadMesh.new()
	quad.size = Vector2(0.26, 0.52)
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = _boot_texture()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.35 # wet
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	quad.material = mat
	mm.mesh = quad
	mm.instance_count = steps.size()
	for i in steps.size():
		var st: Array = steps[i]
		var at: Vector2 = st[0]
		var dir: Vector2 = st[1]
		var psi := atan2(-dir.x, -dir.y) + float(st[4])
		var basis := Basis(Vector3.UP, psi) * Basis(Vector3.RIGHT, -PI / 2.0) * Basis.from_scale(Vector3(float(st[2]), 1.0, 1.0))
		mm.set_instance_transform(i, Transform3D(basis, Vector3(at.x, _ground_y(at.x, at.y), at.y)))
		var fade := lerpf(1.0, 0.7, float(st[3]))
		mm.set_instance_color(i, Color(1.0, 1.0, 1.0, fade))
	var inst := MultiMeshInstance3D.new()
	inst.name = "Footprints"
	inst.multimesh = mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)


## Switches the car park lights for the given night: each night one more is dead (in LAMP_DEAD_ORDER, the far
## ones first), and the rest flicker now and then, more often as the nights go on. Night 6 is all dark.
func _setup_lamps() -> void:
	_lamps_state.clear()
	var dead := clampi(night, 0, LAMP_POSTS.size())
	var f := clampf(float(night - 1) / 5.0, 0.0, 1.0)
	for i in LAMP_POSTS.size():
		var lamp := get_node_or_null("Lamp%d" % i)
		if lamp == null:
			continue
		if night >= LIGHTS_OUT_NIGHT and i == KEEP_LAMP:
			_lamp_show({"head": lamp.find_child("Head", true, false), "light": lamp.find_child("Light", true, false)}, true)
			continue # steady: no flicker, no dying
		var rank := LAMP_DEAD_ORDER.find(i)
		var st := {"head": lamp.find_child("Head", true, false), "light": lamp.find_child("Light", true, false), "alive": rank >= dead, "t": 0.0, "burst": 0.0,
				"next": _rng.randf_range(2.0, 8.0), "dying": rank == dead, "f": f}
		_lamps_state.append(st)
		_lamp_show(st, st["alive"])


## A siren wailing far away from where the figure stands: it gets louder the closer you walk, and comes back after a long pause.
func _siren_sound() -> void:
	var player := AudioStreamPlayer3D.new()
	player.name = "SirenSound"
	player.stream = load("res://assets/audio/siren_far.wav")
	player.position = FIGURE_AT + Vector3(0.0, 9.0, 0.0)
	player.unit_size = 14.0
	player.max_distance = 450.0
	player.volume_db = -5.0
	player.attenuation_filter_cutoff_hz = 1500.0 # air eats the highs with distance
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	add_child(player)
	var again := func() -> void:
		get_tree().create_timer(_rng.randf_range(14.0, 32.0)).timeout.connect(func() -> void:
			if is_instance_valid(player): player.play())
	player.finished.connect(again)
	get_tree().create_timer(5.0).timeout.connect(func() -> void:
		if is_instance_valid(player): player.play())


func _lamp_show(st: Dictionary, on: bool) -> void:
	(st["light"] as OmniLight3D).light_energy = LAMP_ENERGY if on else 0.0
	var m := ((st["head"] as MeshInstance3D).material_override as StandardMaterial3D)
	m.emission_enabled = on
	m.albedo_color = Color(1.0, 0.82, 0.5) if on else Color(0.08, 0.07, 0.06)


func _tick_lamps(delta: float) -> void:
	for st: Dictionary in _lamps_state:
		if not st["alive"]:
			continue
		var f: float = st["f"]
		if st["burst"] > 0.0:
			st["burst"] = float(st["burst"]) - delta
			st["t"] = float(st["t"]) - delta
			if float(st["t"]) <= 0.0:
				st["t"] = _rng.randf_range(0.03, 0.12)
				_lamp_show(st, _rng.randf() < 0.45)
			if float(st["burst"]) <= 0.0:
				_lamp_show(st, true)
				# the next one to go dies a little more often; all of them flicker more as the nights pass
				var gap := _rng.randf_range(3.0, 9.0) / (0.5 + 2.0 * f)
				st["next"] = gap / 3.0 if st["dying"] else gap
		else:
			st["next"] = float(st["next"]) - delta
			if float(st["next"]) <= 0.0:
				st["burst"] = _rng.randf_range(0.25, 0.8) * (1.0 + (1.0 if st["dying"] else 0.0))
				st["t"] = 0.0


# ------------------------------------------------------------------ flowers

## Where the flowers grow: a few small clumps in the grass round the gravel and car park, rare and spread out.
const FLOWER_SPOTS: Array[Vector2] = [Vector2(-34.0, -14.0), Vector2(-33.0, -3.0), Vector2(-34.5, 7.0), Vector2(-32.5, 17.0), Vector2(-33.5, 27.0),
		Vector2(-32.0, 36.0), Vector2(34.0, -13.0), Vector2(33.0, -2.0), Vector2(34.5, 8.0), Vector2(32.5, 18.0), Vector2(33.5, 28.0),
		Vector2(-20.0, -26.0), Vector2(-6.0, -27.0), Vector2(9.0, -25.5), Vector2(22.0, -26.5),
		Vector2(-33.0, -9.0), Vector2(-35.0, 2.0), Vector2(-33.5, 12.0), Vector2(-34.0, 22.0), Vector2(-33.0, 31.5), Vector2(-34.5, 40.0),
		Vector2(33.5, -8.0), Vector2(35.0, 3.0), Vector2(33.0, 13.0), Vector2(34.0, 23.0), Vector2(33.0, 33.0), Vector2(34.5, 41.0),
		Vector2(-27.0, -26.0), Vector2(-13.0, -26.5), Vector2(1.0, -27.5), Vector2(15.5, -26.0), Vector2(28.0, -25.0)]


## A handful of flowers. w is how wilted they are: stems lean over further and further, heads nod, petals
## fall and the colour drains to brown and grey, until by w = 1 they are dead stalks over a ring of dropped petals.
func _flowers(w: float) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 2718
	var root := Node3D.new()
	root.name = "Flowers"
	add_child(root)
	for spot in FLOWER_SPOTS:
		var base_col: Color = FLOWER_COLOURS[r.randi() % FLOWER_COLOURS.size()]
		for k in r.randi_range(1, 3):
			var at := spot + Vector2(r.randf_range(-0.5, 0.5), r.randf_range(-0.5, 0.5))
			_flower(root, Vector3(at.x, 0.0, at.y), 1.6, w, r, base_col)
	# the planter boxes either side of the front doors
	var boxes := Node3D.new()
	boxes.name = "PlanterFlowers"
	add_child(boxes)
	for bx in PLANTER_X:
		var col: Color = FLOWER_COLOURS[r.randi() % FLOWER_COLOURS.size()]
		for i in 24: # a full box: lots of small flowers
			var at := Vector3(bx + r.randf_range(-0.62, 0.62), PORCH_DECK + PLANTER_H, PLANTER_Z + r.randf_range(-0.17, 0.17))
			_flower(boxes, at, r.randf_range(0.55, 0.85), w, r, col if r.randf() < 0.7 else FLOWER_COLOURS[r.randi() % FLOWER_COLOURS.size()])


const FLOWER_COLOURS: Array[Color] = [Color(1.0, 0.82, 0.18), Color(0.95, 0.38, 0.58), Color(0.96, 0.95, 0.9), Color(0.62, 0.42, 0.92), Color(1.0, 0.5, 0.2)]


## One flower planted at `at` (parent space), size `scale`, wilted by `w` (give or take a little).
func _flower(parent: Node3D, at: Vector3, scale: float, w: float, r: RandomNumberGenerator, base_col: Color) -> void:
	var dead := Color(0.3, 0.21, 0.11)
	var fw := clampf(w + r.randf_range(-0.12, 0.12), 0.0, 1.0)
	var fl := Node3D.new()
	fl.position = at
	fl.rotation.y = r.randf() * TAU
	fl.scale = Vector3.ONE * scale
	parent.add_child(fl)
	# every flower gets its own height and its own crooked stem: a lean at the base, and a bend part-way up
	var h := lerpf(0.28, 1.05, pow(r.randf(), 1.4)) * (1.0 - 0.3 * fw)
	var pivot := Node3D.new()
	pivot.rotation = Vector3(fw * r.randf_range(0.9, 1.35) + r.randf_range(-0.28, 0.28), 0.0, r.randf_range(-0.3, 0.3)) # leans, more as it dies
	fl.add_child(pivot)
	var green := Color(0.12, 0.3, 0.09).lerp(Color(0.32, 0.26, 0.1), fw)
	green = green.lerp(Color(0.1, 0.34, 0.1), r.randf_range(0.0, 0.3) * (1.0 - fw))
	var stem_m := _mat(green, 0.9)
	var h1 := h * r.randf_range(0.4, 0.65)
	var stem := _cyl(pivot, Vector3(0.0, h1 * 0.5, 0.0), 0.013, h1, stem_m, 0.011)
	stem.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for side in [-1.0, 1.0]: # two long leaves, drooping more as they die
		var leaf := _cyl(pivot, Vector3(side * 0.07, h1 * 0.4, 0.0), 0.035, r.randf_range(0.14, 0.3), stem_m, 0.0)
		leaf.rotation.z = -side * (0.7 + fw * 0.5 + r.randf_range(-0.2, 0.3))
		leaf.scale = Vector3(1.0, 1.0, 0.3)
		leaf.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var upper := Node3D.new() # the top part of the stem bends off the lower part
	upper.position = Vector3(0.0, h1, 0.0)
	upper.rotation = Vector3(r.randf_range(-0.45, 0.45) + fw * 0.4, 0.0, r.randf_range(-0.45, 0.45))
	pivot.add_child(upper)
	var h2 := h - h1
	var stem2 := _cyl(upper, Vector3(0.0, h2 * 0.5, 0.0), 0.011, h2, stem_m, 0.008)
	stem2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var head := Node3D.new()
	head.position = Vector3(0.0, h2, 0.0)
	head.rotation = Vector3(fw * 1.5 + r.randf_range(-0.4, 0.4), 0.0, r.randf_range(-0.35, 0.35)) # heads nod every which way
	head.scale = Vector3.ONE * r.randf_range(0.75, 1.25)
	upper.add_child(head)
	var col := base_col.lerp(dead, fw * 0.85)
	col = col.lerp(Color(col.get_luminance(), col.get_luminance(), col.get_luminance()), fw * 0.3)
	var pm := _mat(col, 0.8)
	var petals := 8 - int(fw * 5.0) # petals drop off
	for i in petals:
		var a := TAU * float(i) / 8.0
		var petal := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.5
		sm.height = 1.0
		sm.radial_segments = 6
		sm.rings = 3
		petal.mesh = sm
		petal.material_override = pm
		petal.scale = Vector3(0.1, 0.018, 0.045) * (1.0 - 0.25 * fw)
		petal.position = Vector3(cos(a), 0.0, sin(a)) * 0.07
		petal.rotation = Vector3(0.0, -a, fw * 0.9 + 0.12) # the petals fold down toward the stem
		petal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		head.add_child(petal)
	var centre := _cyl(head, Vector3.ZERO, 0.035, 0.03, _mat(Color(0.85, 0.6, 0.1).lerp(Color(0.18, 0.1, 0.05), fw), 0.8))
	centre.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in int(fw * 7.0): # fallen petals on the ground
		var fp := _cyl(fl, Vector3(r.randf_range(-0.25, 0.25), 0.0, r.randf_range(-0.25, 0.25)), 0.03, 0.004, pm)
		fp.scale = Vector3(1.5, 1.0, 0.8)
		fp.rotation.y = r.randf() * TAU
		fp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# ------------------------------------------------------------------ trees and foliage

## Pieces [mesh, transform, colour] merged into one mesh whose vertex colours carry the pieces' colours.
func _merge(parts: Array) -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var idx := PackedInt32Array()
	for part: Array in parts:
		var arr: Array = (part[0] as Mesh).surface_get_arrays(0)
		var xf: Transform3D = part[1]
		var nb := xf.basis.inverse().transposed()
		var base := v.size()
		for vert: Vector3 in arr[Mesh.ARRAY_VERTEX]:
			v.append(xf * vert)
			c.append(part[2])
		for nor: Vector3 in arr[Mesh.ARRAY_NORMAL]:
			n.append((nb * nor).normalized())
		for i: int in arr[Mesh.ARRAY_INDEX]:
			idx.append(base + i)
	var out: Array = []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = v
	out[Mesh.ARRAY_NORMAL] = n
	out[Mesh.ARRAY_COLOR] = c
	out[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	# Fine grain over bark and needles: mottled albedo plus a bumpy normal map, in the tree's own space.
	var grain := _speckle(Color(0.55, 0.55, 0.55), Color(1.0, 1.0, 1.0), 0.09)
	m.albedo_texture = grain
	m.normal_enabled = true
	m.normal_texture = _normal_of(grain)
	m.normal_scale = 1.6
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(0.7, 0.7, 0.7)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mesh.surface_set_material(0, m)
	return mesh


func _cone(r: float, h: float, segs := 7) -> CylinderMesh:
	var cm := CylinderMesh.new()
	cm.top_radius = 0.0
	cm.bottom_radius = r
	cm.height = h
	cm.radial_segments = segs
	cm.rings = 1
	return cm


func _blob(segs := 8, rings := 5) -> SphereMesh:
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = segs
	sm.rings = rings
	return sm


func _trunk(r_top: float, r_bot: float, h: float, segs := 6) -> CylinderMesh:
	var cm := CylinderMesh.new()
	cm.top_radius = r_top
	cm.bottom_radius = r_bot
	cm.height = h
	cm.radial_segments = segs
	cm.rings = 1
	return cm


## Trees come in three levels of detail: 2 = close to the front (full, layered), 1 = middle, 0 = far (few facets).
func _pine_mesh(q := 1) -> ArrayMesh:
	if q == 0:
		var far: Array = [[_trunk(0.2, 0.32, 3.2, 4), Transform3D(Basis(), Vector3(0.0, 1.6, 0.0)), Color(0.2, 0.12, 0.07)]]
		for k in 4:
			var shade := 0.88 + 0.06 * float(k)
			far.append([_cone(2.4 - 0.55 * float(k), 4.0, 6), Transform3D(Basis(), Vector3(0.0, 3.4 + 1.8 * float(k), 0.0)),
					Color(0.07 * shade, 0.2 * shade, 0.1 * shade)])
		return _merge(far)
	if q == 1:
		return _merge(_pine_parts_close(0.45))
	return _merge(_pine_parts_close())


## Basis whose Y axis points along dir (for placing cones and limbs).
func _aim(dir: Vector3) -> Basis:
	var y := dir.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	return Basis(x, y, x.cross(y).normalized())


## A tapered limb from a to b as a [mesh, transform, colour] piece.
func _limb(a: Vector3, b: Vector3, r0: float, r1: float, col: Color, segs := 6) -> Array:
	var cm := CylinderMesh.new()
	cm.bottom_radius = r0
	cm.top_radius = r1
	cm.height = a.distance_to(b)
	cm.radial_segments = segs
	cm.rings = 1
	return [cm, Transform3D(_aim(b - a), (a + b) * 0.5), col]


## Full-detail pine: a ridged trunk, then about 190 separate boughs in drooping whorls (each with side
## twigs and a flat needle fan), thick near the bottom and thinning to a leader at the top.
func _pine_parts_close(detail := 1.0) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var parts: Array = []
	var full := detail >= 0.99
	parts.append(_limb(Vector3(0.0, -0.1, 0.0), Vector3(0.0, 11.8, 0.0), 0.42, 0.04, Color(0.2, 0.12, 0.07), 14 if full else 8))
	if full:
		for k in 9: # bark ridges up the lower trunk
			var ba := TAU * float(k) / 9.0 + rng.randf() * 0.3
			parts.append(_limb(Vector3(cos(ba) * 0.38, 0.0, sin(ba) * 0.38), Vector3(cos(ba) * 0.27, 4.2, sin(ba) * 0.27), 0.05, 0.03, Color(0.14, 0.085, 0.05), 4))
	for k in 5: # root flare
		var a := TAU * float(k) / 5.0 + rng.randf() * 0.4
		parts.append(_limb(Vector3(cos(a) * 0.12, 0.7, sin(a) * 0.12), Vector3(cos(a) * 0.75, -0.05, sin(a) * 0.75), 0.11, 0.2, Color(0.17, 0.1, 0.06), 5))
	var whorls := int(24.0 * detail)
	for w in whorls:
		var f := float(w) / float(whorls - 1)
		var y := 2.2 + 9.0 * f
		var reach := lerpf(2.9, 0.3, pow(f, 0.85))
		var n := maxi(int(lerpf(15.0, 5.0, f) * lerpf(0.55, 1.0, minf(detail, 1.0))), 4)
		var off := rng.randf() * TAU
		for i in n:
			var a := off + TAU * float(i) / float(n) + rng.randf_range(-0.25, 0.25)
			var l := reach * rng.randf_range(0.8, 1.15)
			var droop := lerpf(0.5, 0.15, f) + rng.randf_range(-0.08, 0.1)
			var dir := Vector3(cos(a), -droop, sin(a)).normalized()
			var base := Vector3(0.0, y + rng.randf_range(-0.15, 0.15), 0.0)
			var tip := base + dir * l
			var g := rng.randf_range(0.8, 1.25)
			var col := Color(0.06 * g, 0.2 * g, 0.09 * g) * lerpf(0.8, 1.15, f)
			parts.append(_limb(base, tip, 0.045, 0.012, Color(0.18, 0.11, 0.07), 4 if full else 3))
			# needle fan: a long flat cone along the bough, plus two shorter ones to the sides, and an upturned tip
			var fan := _cone(0.5 * l / 2.6 + 0.12, l * 0.95, 6)
			parts.append([fan, Transform3D(_aim(dir) * Basis.from_scale(Vector3(1.0, 1.0, 0.45)), base + dir * l * 0.5), col])
			if full: # a second, lower fan under the bough, and a tuft at the tip
				parts.append([_cone(0.36 * l / 2.6 + 0.1, l * 0.8, 6), Transform3D(_aim(dir + Vector3(0.0, -0.25, 0.0)) * Basis.from_scale(Vector3(1.0, 1.0, 0.4)), base + dir * l * 0.45 + Vector3(0.0, -0.12, 0.0)), col * 0.8])
				parts.append([_blob(5, 3), Transform3D(Basis.from_scale(Vector3(0.22, 0.12, 0.22) * (l / 2.6 + 0.4)), tip + Vector3(0.0, 0.05, 0.0)), col * 1.15])
			for side in ([-1.0, 1.0] if full else []):
				var sd: Vector3 = (dir + Vector3(-dir.z, 0.0, dir.x) * side * 0.55).normalized()
				var sb := base + dir * l * rng.randf_range(0.35, 0.55)
				var sl := l * 0.5
				parts.append([_cone(0.3 * l / 2.6 + 0.08, sl, 5), Transform3D(_aim(sd) * Basis.from_scale(Vector3(1.0, 1.0, 0.5)), sb + sd * sl * 0.5), col * 0.95])
	parts.append([_cone(0.28, 1.6, 7), Transform3D(Basis(), Vector3(0.0, 11.9, 0.0)), Color(0.09, 0.26, 0.11)])
	return parts


func _oak_mesh(q := 1) -> ArrayMesh:
	if q == 0:
		var far: Array = [[_trunk(0.2, 0.38, 3.4, 4), Transform3D(Basis(), Vector3(0.0, 1.7, 0.0)), Color(0.22, 0.14, 0.09)]]
		for blob: Array in [[Vector3(0.0, 4.9, 0.0), Vector3(2.6, 2.0, 2.6), Color(0.13, 0.31, 0.1)],
				[Vector3(0.4, 6.2, 0.0), Vector3(1.6, 1.3, 1.6), Color(0.17, 0.35, 0.12)]]:
			far.append([_blob(6, 3), Transform3D(Basis.from_scale(blob[1]), blob[0]), blob[2]])
		return _merge(far)
	if q == 1:
		var parts: Array = [[_trunk(0.2, 0.38, 3.4), Transform3D(Basis(), Vector3(0.0, 1.7, 0.0)), Color(0.22, 0.14, 0.09)]]
		for blob: Array in [[Vector3(0.0, 4.7, 0.0), Vector3(2.3, 1.9, 2.3), Color(0.12, 0.3, 0.1)],
				[Vector3(1.3, 5.4, 0.5), Vector3(1.7, 1.4, 1.7), Color(0.16, 0.34, 0.11)],
				[Vector3(-1.1, 5.1, -0.8), Vector3(1.7, 1.4, 1.7), Color(0.1, 0.26, 0.09)],
				[Vector3(0.2, 6.4, 0.0), Vector3(1.5, 1.2, 1.5), Color(0.18, 0.36, 0.12)]]:
			parts.append([_blob(), Transform3D(Basis.from_scale(blob[1]), blob[0]), blob[2]])
		return _merge(parts)
	return _merge(_oak_parts_close())


## Full-detail oak: a ridged, flared trunk that forks into limbs and branches, with a crown of about 140
## small leaf clumps in varied greens (darker inside, lighter on top).
func _oak_parts_close() -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 91
	var parts: Array = []
	var bark := Color(0.22, 0.14, 0.09)
	parts.append(_limb(Vector3(0.0, -0.1, 0.0), Vector3(0.0, 3.4, 0.0), 0.42, 0.26, bark, 14))
	for k in 6: # root flare and bark ridges
		var a := TAU * float(k) / 6.0 + rng.randf() * 0.4
		parts.append(_limb(Vector3(cos(a) * 0.15, 0.9, sin(a) * 0.15), Vector3(cos(a) * 0.95, -0.05, sin(a) * 0.95), 0.1, 0.24, bark * 0.85, 5))
		parts.append(_limb(Vector3(cos(a) * 0.3, 0.2, sin(a) * 0.3), Vector3(cos(a) * 0.27, 2.8, sin(a) * 0.27), 0.05, 0.035, bark * 0.7, 4))
	var tips: Array[Vector3] = []
	for i in 6:
		var a := TAU * float(i) / 6.0 + rng.randf() * 0.5
		var out := Vector3(cos(a), 0.0, sin(a))
		var knee := Vector3(0.0, 3.3, 0.0) + out * rng.randf_range(0.7, 1.1) + Vector3(0.0, rng.randf_range(0.5, 0.9), 0.0)
		var tip := knee + out * rng.randf_range(1.0, 1.6) + Vector3(0.0, rng.randf_range(0.5, 1.4), 0.0)
		parts.append(_limb(Vector3(0.0, 3.2, 0.0), knee, 0.2, 0.13, bark, 7))
		parts.append(_limb(knee, tip, 0.13, 0.05, bark, 6))
		tips.append(tip)
		for t in 2: # twigs
			var tw := tip + Vector3(rng.randf_range(-0.9, 0.9), rng.randf_range(0.2, 0.9), rng.randf_range(-0.9, 0.9))
			parts.append(_limb(knee.lerp(tip, 0.7), tw, 0.05, 0.02, bark, 4))
			tips.append(tw)
	for i in 150:
		var c: Vector3
		if rng.randf() < 0.7 and not tips.is_empty():
			c = tips[rng.randi() % tips.size()] + Vector3(rng.randf_range(-1.1, 1.1), rng.randf_range(-0.3, 1.0), rng.randf_range(-1.1, 1.1))
		else:
			var u := Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(0.0, 1.0), rng.randf_range(-1.0, 1.0))
			if u.length() > 1.0: u = u.normalized()
			c = Vector3(u.x * 3.3, 4.6 + u.y * 2.8, u.z * 3.3)
		var h := clampf((c.y - 3.8) / 4.0, 0.0, 1.0)
		var sc := rng.randf_range(0.5, 0.95)
		var g := rng.randf_range(0.8, 1.2)
		var col := Color(0.09 * g, 0.24 * g, 0.07 * g).lerp(Color(0.2 * g, 0.4 * g, 0.12 * g), h)
		parts.append([_blob(9, 5), Transform3D(Basis(Vector3.UP, rng.randf() * TAU) * Basis.from_scale(Vector3(sc * 1.15, sc * 0.8, sc * 1.15)), c), col])
	return parts


func _bush_mesh(q := 1) -> ArrayMesh:
	if q == 2:
		return _merge(_bush_parts_close())
	var parts: Array = []
	for blob: Array in [[Vector3(0.0, 0.5, 0.0), Vector3(1.0, 0.65, 1.0), Color(0.08, 0.22, 0.08)],
			[Vector3(0.7, 0.4, 0.3), Vector3(0.75, 0.5, 0.75), Color(0.1, 0.26, 0.09)],
			[Vector3(-0.6, 0.4, -0.3), Vector3(0.8, 0.55, 0.8), Color(0.07, 0.2, 0.07)]]:
		parts.append([_blob(7, 4), Transform3D(Basis.from_scale(blob[1]), blob[0]), blob[2]])
	return _merge(parts)


## Full-detail bush: woody stems and about 50 small leaf clumps of different sizes and greens, piled into a
## ragged, uneven mound (darker underneath, lighter and a little yellower on top), with a few leaves poking out.
func _bush_parts_close() -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 33
	var parts: Array = []
	var bark := Color(0.2, 0.13, 0.08)
	for i in 7:
		var a := TAU * float(i) / 7.0 + rng.randf() * 0.5
		var tip := Vector3(cos(a) * rng.randf_range(0.3, 0.8), rng.randf_range(0.5, 0.9), sin(a) * rng.randf_range(0.3, 0.8))
		parts.append(_limb(Vector3(cos(a) * 0.05, 0.0, sin(a) * 0.05), tip, 0.035, 0.015, bark, 4))
	for i in 52:
		var u := Vector3(rng.randfn(), rng.randf_range(0.0, 1.0), rng.randfn())
		u = u.normalized() * pow(rng.randf(), 0.35)
		var c := Vector3(u.x * 1.15, 0.28 + absf(u.y) * 0.9 * (1.0 - 0.45 * Vector2(u.x, u.z).length()), u.z * 1.15)
		var h := clampf(c.y / 1.1, 0.0, 1.0)
		var g := rng.randf_range(0.8, 1.2)
		var col := Color(0.06 * g, 0.17 * g, 0.06 * g).lerp(Color(0.16 * g, 0.34 * g, 0.09 * g), h)
		var sc := rng.randf_range(0.2, 0.42) * (1.0 - 0.25 * h)
		parts.append([_blob(8, 5), Transform3D(Basis(Vector3.UP, rng.randf() * TAU) * Basis.from_scale(Vector3(sc * 1.2, sc * 0.85, sc * 1.2)), c), col])
	for i in 9: # loose leaves sticking out round the edge
		var a := rng.randf() * TAU
		var tipb := Vector3(cos(a) * 1.15, rng.randf_range(0.25, 0.7), sin(a) * 1.15)
		var dir := Vector3(cos(a), rng.randf_range(0.1, 0.6), sin(a))
		parts.append([_cone(0.07, 0.5, 4), Transform3D(_aim(dir) * Basis.from_scale(Vector3(1.0, 1.0, 0.4)), tipb), Color(0.14, 0.32, 0.09) * rng.randf_range(0.85, 1.15)])
	return parts


func _tuft_mesh() -> ArrayMesh:
	var parts: Array = []
	for i in 7:
		var a := TAU * float(i) / 7.0
		var lean := Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, 0.3 + 0.12 * float(i % 3))
		var h := 0.55 + 0.12 * float(i % 4)
		var cm := CylinderMesh.new()
		cm.top_radius = 0.0
		cm.bottom_radius = 0.05
		cm.height = h
		cm.radial_segments = 3
		cm.rings = 1
		parts.append([cm, Transform3D(lean, lean * Vector3(0.0, h / 2.0, 0.0)), Color(0.14, 0.3, 0.1) * (0.8 + 0.07 * float(i % 3))])
	return _merge(parts)


## Loose stones lying on the gravel: about 1500 small rounded rocks, thrown in a MultiMesh, mostly tiny with some bigger.
func _stones() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 612
	var items: Array = []
	for i in 1500:
		var p := Vector2(r.randf_range(-25.0, 25.0), r.randf_range(-16.0, 12.0))
		var sz := r.randf_range(0.03, 0.08) if r.randf() < 0.9 else r.randf_range(0.09, 0.2)
		var basis := Basis(Vector3.UP, r.randf() * TAU) * Basis.from_scale(Vector3(sz * r.randf_range(0.8, 1.4), sz * r.randf_range(0.45, 0.8), sz * r.randf_range(0.8, 1.3)))
		var v := r.randf_range(0.55, 1.15)
		items.append([Transform3D(basis, Vector3(p.x, 0.04, p.y)), Color(v, v * r.randf_range(0.9, 1.0), v * r.randf_range(0.75, 0.95))])
	_spawn(items, _merge([[_blob(6, 4), Transform3D(), Color(0.5, 0.48, 0.44)]]), false)


## Ragged, uneven edge for the gravel: overlapping blobs of different sizes along the three open sides,
## plus loose stones and thin patches drifting out onto the grass. Own random stream, so the forest is unchanged.
func _gravel_edge(gravel: Material) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 4417
	var x0 := -29.0
	var x1 := 29.0
	var z0 := -20.0
	var z1 := 13.0
	var spots: Array[Vector2] = []
	var t := 0.0
	while t < 1.0:
		var d := t * 2.0 * ((x1 - x0) + (z1 - z0))
		var side := (x1 - x0)
		var p: Vector2
		if d < (z1 - z0): p = Vector2(x0, z1 - d) # west side, going north
		elif d < (z1 - z0) + side: p = Vector2(x0 + d - (z1 - z0), z0) # north side
		else: p = Vector2(x1, z0 + minf(d - (z1 - z0) - side, z1 - z0)) # east side, going south
		spots.append(p)
		t += r.randf_range(0.006, 0.014)
	for p in spots:
		var inward := Vector2(-signf(p.x) if absf(p.x) > 28.0 else 0.0, 1.0 if p.y < -19.0 else 0.0)
		var c := p + inward * r.randf_range(-3.5, 2.5) + Vector2(r.randf_range(-1.5, 1.5), r.randf_range(-1.5, 1.5))
		var blob := _cyl(self, Vector3(c.x, 0.012 + r.randf() * 0.02, c.y), r.randf_range(1.3, 4.2), 0.03, gravel)
		blob.scale = Vector3(r.randf_range(0.6, 1.6), 1.0, r.randf_range(0.6, 1.6))
		blob.rotation.y = r.randf() * TAU
	# loose stones and scuffed patches out on the grass
	for i in 220:
		var p := spots[r.randi() % spots.size()]
		var c := p + Vector2(r.randf_range(-7.0, 7.0), r.randf_range(-7.0, 7.0))
		if c.y > 13.0: continue
		var st := _cyl(self, Vector3(c.x, 0.015, c.y), r.randf_range(0.12, 0.7), 0.03, gravel)
		st.scale = Vector3(r.randf_range(0.7, 1.5), 1.0, r.randf_range(0.7, 1.5))
		st.rotation.y = r.randf() * TAU


## True when the ground there is taken: the building, car park, road, sign and the cleared ground round them.
func _clear(p: Vector2, pad: float) -> bool:
	if absf(p.x) < 36.0 + pad and p.y > -22.0 - pad and p.y < 46.0 + pad:
		return true
	if absf(p.y - FREEWAY_Z) < 20.0 + pad:
		return true
	# a lane of open ground (no trees or bushes) so the far figure can be seen from the car park
	# the opening runs on past him, so the pale horizon shows behind and he stands out against it
	var here := Vector2(FIGURE_AT.x, FIGURE_AT.z)
	var from := here + (here - Vector2(-22.0, 30.0)).normalized() * 70.0
	var lane := Vector2(-22.0, 30.0) - from
	var t := clampf((p - from).dot(lane) / lane.length_squared(), 0.0, 1.0)
	if p.distance_to(from + lane * t) < 5.0 + maxf(pad, 0.0):
		return true
	return absf(p.x - ROAD_X) < 11.0 + pad and p.y > 30.0


func _spawn(into: Array, mesh: Mesh, shadows: bool) -> void:
	var xforms: Array[Transform3D] = []
	var colors: Array[Color] = []
	for item: Array in into:
		xforms.append(item[0])
		colors.append(item[1])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.instance_count = xforms.size()
	mm.mesh = mesh
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
		mm.set_instance_color(i, colors[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	if not shadows:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _tint(base := 1.0) -> Color:
	var v := base * _rng.randf_range(0.75, 1.2)
	return Color(v * _rng.randf_range(0.9, 1.1), v, v * _rng.randf_range(0.85, 1.05))


func _place(ring: bool, pad: float, min_ring := 0.0) -> Variant:
	for _try in 60:
		var p: Vector2
		if ring:
			var a := _rng.randf() * TAU
			var k := _rng.randf_range(0.0, 1.0)
			p = Vector2(cos(a) * (40.0 + min_ring + 60.0 * k * k), 10.0 + sin(a) * (34.0 + min_ring + 60.0 * k * k))
		else:
			p = Vector2(_rng.randf_range(-170.0, 170.0), _rng.randf_range(-150.0, 190.0))
		if not _clear(p, pad):
			return p
	return null


## Level of detail for a tree at p: close to the front of the barn and the car park the trees are full,
## and they thin out to a few facets toward the edges of the woods.
func _lod(p: Vector2) -> int:
	var d := p.distance_to(Vector2(0.0, 28.0))
	if d < 32.0: return 2
	if d < 80.0: return 1
	return 0


func _forest() -> void:
	var pines: Array = [[], [], []] # by level of detail, far to close
	var oaks: Array = [[], [], []]
	var bushes: Array = [[], [], []] # by level of detail
	var tufts: Array = []
	for i in 1000:
		var p: Variant = _place(i < 520, 0.0)
		if p == null:
			continue
		_rng.randf() # (kept so every tree stays where it was)
		var is_pine := true # the woods are all pines
		var s := _rng.randf_range(0.8, 1.8) if is_pine else _rng.randf_range(0.85, 1.5)
		var w := s * _rng.randf_range(0.85, 1.2)
		var basis := Basis(Vector3.UP, _rng.randf() * TAU) * Basis.from_scale(Vector3(w, s, w))
		var item := [Transform3D(basis, Vector3(p.x, 0.0, p.y)), _tint()]
		var lod := _lod(Vector2(p.x, p.y))
		(pines if is_pine else oaks)[lod].append(item)
	for i in 520:
		var p: Variant = _place(i < 380, -5.0)
		if p == null:
			continue
		var s := _rng.randf_range(0.8, 2.0)
		var basis := Basis(Vector3.UP, _rng.randf() * TAU) * Basis.from_scale(Vector3(s * _rng.randf_range(0.9, 1.4), s, s))
		bushes[_lod(Vector2(p.x, p.y))].append([Transform3D(basis, Vector3(p.x, 0.0, p.y)), _tint(1.0)])
	# Shrubs hugging the building's foundation where there is no porch, and round the silo.
	for x: float in [-20.5, -17.2, 22.2, 24.0]:
		bushes[2].append([Transform3D(Basis.from_scale(Vector3(0.8, 0.8, 0.8)), Vector3(x, 0.0, D / 2.0 + 1.1)), _tint()])
	for x in range(-18, 19, 4):
		bushes[2].append([Transform3D(Basis.from_scale(Vector3(0.9, 0.9, 0.9)), Vector3(float(x) + _rng.randf(), 0.0, -D / 2.0 - 1.2)), _tint()])
	for i in 1800:
		var p := Vector2(_rng.randf_range(-60.0, 60.0), _rng.randf_range(-34.0, 70.0))
		var on_lot := absf(p.x) < 28.0 and p.y > 12.0 and p.y < 40.0
		var on_road := absf(p.x - ROAD_X) < 5.5 and p.y > 38.0
		var on_building := absf(p.x) < 26.0 and p.y > -10.5 and p.y < 14.0
		var on_gravel := absf(p.x) < 29.0 and p.y > -20.0 and p.y < 16.0
		if on_lot or on_road or on_building or on_gravel:
			continue
		var s := _rng.randf_range(0.7, 1.7)
		var basis := Basis(Vector3.UP, _rng.randf() * TAU) * Basis.from_scale(Vector3(s, s * _rng.randf_range(0.8, 1.5), s))
		tufts.append([Transform3D(basis, Vector3(p.x, 0.0, p.y)), _tint()])
	for q in 3:
		_spawn(pines[q], _pine_mesh(q), true)
		_spawn(oaks[q], _oak_mesh(q), true)
	for q in 3:
		_spawn(bushes[q], _bush_mesh(q), false)
	_spawn(tufts, _tuft_mesh(), false)
