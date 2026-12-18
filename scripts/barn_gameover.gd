class_name BarnGameOver
extends Control
## What you see after a Tape 1 jumpscare: whoever got you, sitting alone in a dark room under one bare bulb that
## flickers now and then, and a few lines on how they work. The Retry and Menu buttons are adopted from BarnView.
## The fifth one is never named, here or anywhere.

const FONT: Font = preload("res://scenes/barn/hud_font.tres")
const CREAM := Color(1, 0.94, 0.76)
const GREY := Color.BLACK
const SITS := {"barnaby": "B", "sally": "S", "ricky": "R", "hank": "H"}
const LINES := {
	"barnaby": ["BARNABY", "He walks the hallway to your door, but only while no camera is on him. Spurs or a whistle tell you he has moved.\n\n"
		+ "If he reaches the door and it is open, he waits a moment, then comes in. Twenty seconds later he has you.\n\n"
		+ "HOLD THE DOOR HANDLE and drop the door while he is outside: he gives up and walks home."],
	"sally": ["SALLY", "She has a mood you cannot see. She is happy while you watch her camera. Ignore her and she creeps one camera closer, and the more nights pass the faster she gets bored.\n\n"
		+ "Once she is at your door she knocks three times. The third knock is the end of you.\n\n"
		+ "DROP THE DOOR while she is in the hall and she goes back to her stage."],
	"ricky": ["RICKY", "He flies to the one-way window and pecks at the glass, a little faster each night. The glass cracks, and fifteen pecks shatter it.\n\n"
		+ "HOLD THE WINDOW SHUTTER shut for a couple of seconds and he gives up and flies back to his perch. The cracks stay, so do not let him start again."],
	"hank": ["HANK", "He sneaks round to the tunnel under the floor and chews the wires. Soon the lights die and the door will not come down.\n\n"
		+ "Then the out hatch rattles. You have only a moment to SHUT THE HATCH LID in the guard post.\n\n"
		+ "Blow the DOG WHISTLE on the in hatch camera to send him home early."],
	"moth": ["", "It came for your light.\n\nIt waits at the window or the hall door, and a lit flashlight is all it wants.\n\n"
		+ "KEEP THE LIGHT OFF while it is there, or shut the door or shutter on it, and it loses interest and leaves."],
}
const POSES := {"barnaby": ["cross", 40.0, 0.0], "sally": ["sit_open", -15.0, 45.0], "ricky": ["proud", -12.0, 0.0], "hank": ["sit", 0.0, -30.0]} ## Who sits otherwise than slumped: [pose, degrees the head is tipped down, degrees it is rolled counter-clockwise as you see it].
const BACK := {"ricky": 0.3048} ## Who stands this many metres further from the camera (a foot).
const FISTS := ["ricky"] ## Who has his hands clenched.
const MOTH_EYES := Vector3(0.0, 1.19, 0.0) ## Where the camera looks: his eyes, in the middle of the picture.
const MOTH_UP := 15.0 ## Degrees his head is tipped back.
const BRIGHT := 1.05 ## The bulb's strength.
const DIM := {"sally": 0.5, "moth": 0.1} ## Who is lit by less of it.
const PINPOINT := {"sally": true} ## Who has empty sockets with a white dot in each.
const DOWN_SEC := Vector2(2.2, 6.0) ## Between flickers.

var buttons: HBoxContainer
var _view: SubViewport
var _bulb: SpotLight3D
var _env: Environment
var _dim := 1.0 ## How much of the full light the one on show gets.
var _body: Node3D
var _seat: Node3D ## Holds the figure: AlleyPoses wants a Node3D for a parent.
var _camera: Camera3D
var _title: Label
var _text: Label
var _panel: VBoxContainer
var _wait := 3.0
var _flick := 0.0
var _t := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := ColorRect.new()
	back.color = GREY
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	# The picture, top left, in a black frame.
	var holder := SubViewportContainer.new()
	holder.stretch = true
	_place(holder, 0.0, 0.0, 0.7, 1.0)
	add_child(holder)
	_view = SubViewport.new()
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	holder.add_child(_view)
	_build_room()
	# NAME: and the notes, down the right.
	var card := PanelContainer.new()
	_place(card, 0.7, 0.02, 0.99, 0.96)
	var skin := StyleBoxFlat.new()
	skin.bg_color = Color(0, 0, 0, 0)
	skin.set_content_margin_all(10)
	card.add_theme_stylebox_override("panel", skin)
	add_child(card)
	_panel = VBoxContainer.new()
	_panel.add_theme_constant_override("separation", 12)
	card.add_child(_panel)
	var label := _label(20, Color(0.6, 0.58, 0.52))
	label.text = "NAME:"
	_panel.add_child(label)
	_title = _label(52, CREAM)
	_panel.add_child(_title)
	_text = _label(18, Color(0.9, 0.88, 0.8))
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_panel.add_child(_text)
	visible = false


func _label(size: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", FONT)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


## Puts a control in a rectangle given as shares of the screen.
func _place(c: Control, left: float, top: float, right: float, bottom: float) -> void:
	c.anchor_left = left
	c.anchor_top = top
	c.anchor_right = right
	c.anchor_bottom = bottom
	c.offset_left = 0
	c.offset_top = 0
	c.offset_right = 0
	c.offset_bottom = 0


## Takes over the two buttons BarnView made: they sit under the notes.
func adopt(row: HBoxContainer) -> void:
	buttons = row
	row.get_parent().remove_child(row)
	_panel.add_child(row)
	row.custom_minimum_size.y = 80
	row.add_theme_constant_override("separation", 40)
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	var names := ["Retry?", "Quit"]
	for i in row.get_child_count():
		var b: Button = row.get_child(i)
		b.text = names[i]
		b.custom_minimum_size = Vector2(170 if i == 0 else 110, 60)
		b.add_theme_font_size_override("font_size", 32)
		for style: String in ["normal", "hover", "pressed", "focus", "disabled"]:
			b.add_theme_stylebox_override(style, StyleBoxEmpty.new()) # No borders.
		b.add_theme_color_override("font_color", Color(0.95, 0.3, 0.25))
		b.add_theme_color_override("font_hover_color", Color(1, 0.6, 0.5))


func _build_room() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.5, 0.55, 0.7)
	env.ambient_light_energy = 0.02
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env = env
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	_view.add_child(world_env)
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40, 40)
	floor_mesh.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.2, 0.19, 0.18)
	paint.roughness = 0.95
	floor_mesh.material_override = paint
	_view.add_child(floor_mesh)
	_seat = Node3D.new()
	_view.add_child(_seat)
	# The one light: a spot off to the side, with nothing to show where it hangs. show_for() aims it at the face.
	_bulb = SpotLight3D.new()
	_bulb.spot_angle = 45.0
	_bulb.light_projector = _glow_texture() # The pool of light fades out from the middle, like a real bulb's.
	_bulb.spot_range = 7.0
	_bulb.spot_attenuation = 0.7
	_bulb.light_color = Color(1.0, 0.86, 0.62)
	_bulb.light_energy = BRIGHT
	_bulb.shadow_enabled = true
	_view.add_child(_bulb)
	_camera = Camera3D.new()
	_camera.fov = 40.0
	_view.add_child(_camera)
	_camera.current = true


## A radial gradient, bright in the middle and dark at the edge, for the spot to project.
func _glow_texture() -> GradientTexture2D:
	var fade := Gradient.new()
	fade.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CUBIC
	fade.offsets = PackedFloat32Array([0.0, 0.3, 0.65, 1.0])
	fade.colors = PackedColorArray([Color.WHITE, Color(0.55, 0.55, 0.55), Color(0.12, 0.12, 0.12), Color.BLACK])
	var tex := GradientTexture2D.new()
	tex.gradient = fade
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 256
	tex.height = 256
	return tex


## Close on the face, the light raking across it from the side.
func _frame(face: Vector3) -> void:
	_camera.position = face + Vector3(0.0, 0.06, 2.0)
	_camera.look_at_from_position(_camera.position, face + Vector3(0.0, 0.0, 0.0))
	_bulb.position = face + Vector3(1.7, 0.55, 0.7) # Off to the side, so the light rakes across the face.
	_bulb.look_at(face, Vector3.UP)


## Seats `who` under the bulb and writes up how they get you.
func show_for(who: String) -> void:
	if _body:
		_body.queue_free()
		_body = null
	var lines: Array = LINES[who]
	_title.text = lines[0]
	_title.visible = lines[0] != ""
	_text.text = lines[1]
	if who == "moth":
		_body = AlleyWorld.moth_model()
		_seat.add_child(_body)
		_body.scale = Vector3.ONE * 0.5 # He is nearly 2.5 m tall.
		_body.rotation.y = 0.0 # Square on, looking into the camera.
		_frame(MOTH_EYES)
		_body.position.z = 1.0 # Half way to the camera, which is 2 m off. The light comes with him.
		_bulb.position.z += 1.0
		_body.rotation.x = deg_to_rad(-MOTH_UP) # Chin up: he is turned about his eyes, which stay put.
		_body.position = Vector3(0.0, MOTH_EYES.y, 1.0) - _body.basis * Vector3(0.0, MOTH_EYES.y / 0.5, 0.0) # The model is half size, so his eyes are twice as high in his own terms
		_bloom_eyes()
	else:
		var letter: String = SITS[who]
		_body = AlleyCast.figure(letter)
		_seat.add_child(_body)
		var pose: String = POSES[who][0] if POSES.has(who) else ("sit" if letter == "H" else "floor")
		AlleyPoses.apply(_body, letter, pose)
		_body.position = Vector3.ZERO
		_body.rotation.y = deg_to_rad(10.0)
		_body.position.y -= AlleyPoses.lowest(_body)
		var eyes := Vector3.ZERO
		for dot: Node3D in (_body as AlleyFigure).eyes.get_children():
			eyes += dot.global_position / (_body as AlleyFigure).eyes.get_child_count()
		_frame(eyes)
		_body.position.z -= BACK.get(who, 0.0) # After the framing, so the camera stays put.
		AlleyPoses.stare(_body, letter, pose, _camera.global_position)
		if POSES.has(who): # Then the head drops or rolls, whatever it was looking at.
			var neck := _body.find_child("j_neck", true, false) as Node3D
			neck.rotate_object_local(Vector3.RIGHT, deg_to_rad(POSES[who][1]))
			neck.rotate_object_local(Vector3.BACK, deg_to_rad(POSES[who][2])) # About the way the face points.
	if FISTS.has(who):
		_clench()
	_env.glow_enabled = who == "moth"
	_dim = DIM.get(who, 1.0)
	if PINPOINT.has(who):
		_pinpoint(who)
	_wait = randf_range(DOWN_SEC.x, DOWN_SEC.y)
	_flick = 0.0
	visible = true


func _process(delta: float) -> void:
	if not visible or _bulb == null:
		return
	_t += delta
	var on := true
	if _flick > 0.0:
		_flick -= delta
		on = int(_flick * 22.0 + _t * 3.0) % 3 != 0 and _flick > 0.08 # Stutters, then dies for a beat.
		if _flick <= 0.0:
			_wait = randf_range(DOWN_SEC.x, DOWN_SEC.y)
	else:
		_wait -= delta
		if _wait <= 0.0:
			_flick = randf_range(0.35, 0.9)
	var hum := 1.0 + 0.03 * sin(_t * 9.0)
	_bulb.light_energy = (BRIGHT * _dim * hum) if on else 0.0


## Empties the eye sockets and leaves a white pinpoint in each (the figure's own dark look).
func _pinpoint(_who: String) -> void:
	var figure := _body as AlleyFigure
	figure.set_dark(true)
	var dot := ((figure.eyes.get_child(0) as MeshInstance3D).mesh.material as ShaderMaterial).duplicate() as ShaderMaterial
	dot.set_shader_parameter("least_pixels", 1.65) # Big enough to see from here.
	dot.set_shader_parameter("radius", 0.00088)
	for eye: MeshInstance3D in figure.eyes.get_children():
		eye.material_override = dot


## Swaps each open hand for a fist: a block of knuckles with the thumb folded across it.
func _clench() -> void:
	for side in ["l", "r"]:
		var open := _body.find_child("m_hand_" + side, true, false) as MeshInstance3D
		open.visible = false
		var skin := open.mesh.surface_get_material(0)
		for part: Array in [[Vector3(0.0, -0.07, 0.0), Vector3(0.036, 0.042, 0.04)], # [middle, half sizes of the ball]
				[Vector3(0.0, -0.045, 0.036), Vector3(0.02, 0.022, 0.018)]]: # the thumb
			var ball := MeshInstance3D.new()
			var shape := SphereMesh.new()
			shape.radius = 1.0
			shape.height = 2.0
			shape.radial_segments = 24
			shape.rings = 12
			ball.mesh = shape
			ball.material_override = skin
			ball.position = part[0]
			ball.scale = part[1]
			open.get_parent().add_child(ball)


## His eyes burn brighter than the screen can show, and the glow bleeds out round them.
func _bloom_eyes() -> void:
	_env.glow_intensity = 0.84
	_env.glow_strength = 0.72
	_env.glow_bloom = 0.15
	_env.glow_hdr_threshold = 0.9
	for part: MeshInstance3D in _body.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.mesh.surface_get_material(i) as BaseMaterial3D
			if paint and paint.resource_name.contains("iris"):
				var hot := paint.duplicate() as BaseMaterial3D
				hot.emission_energy_multiplier = 6.0
				part.set_surface_override_material(i, hot)
