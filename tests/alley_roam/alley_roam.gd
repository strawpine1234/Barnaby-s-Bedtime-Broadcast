extends AlleyWorld
## Walk around the Tape 1 alley to test the layout. Not part of the game (tests/ is left out of builds):
## the building, cameras and figures are AlleyWorld's (scripts/alley/alley_world.gd).

const WALK := 3.0
const RUN := 6.0
const STEP := 0.34 ## Lanes and gutters are walked onto; stages and counters need a jump.
const JUMP := 4.9 ## About 1.2 m: over the counters.
## Where you stand to hold each one.
const SLAB_AT := Vector2(584, 426)
const SHUTTER_AT := Vector2(500, 466)
const OFFICE_NIGHT := 4 ## Which night's Hank level the office uses.
var top: Camera3D
var cam_tags: Array[Label3D] = []
var marker: MeshInstance3D
var info: Label
var prompt: Label
var help: Label
var slab_pos := 0.0 ## 0 open, 1 shut.
var shutter_pos := 0.0
var lid_pos := 0.0
var office := false ## K: sat in the chair, looking round with the mouse, shutting things by looking at them.
var cross: Label
var grabbed := "" ## What the left mouse button is holding down in the office.
var _seen := ""
var _seen_timer := 0.0
var sim: BarnSim ## In the office, Hank is live: he comes up the tunnel and the lid sends him home. Nobody else is.
var hank_roll := 0.0
var hank_note := ""
var spurs: AudioStreamPlayer3D ## Barnaby's boots, heard from wherever he has got to.
var barnaby_step := 0 ## J: which of his stops he is at.
var _figures_were := false


func _ready() -> void:
	super()
	_build_hud()
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## After N or T: the switch is heard only when the flashlight really went on or off.
func _click(was_on: bool) -> void:
	if torch.visible != was_on:
		clicker.stream = preload("res://assets/alley/torch_on.wav") if torch.visible else preload("res://assets/alley/torch_off.wav")
		clicker.play()


## J, to hear him coming: Barnaby takes one stop along his route and his spurs jingle from there.
func walk_barnaby() -> void:
	if spurs == null:
		spurs = AudioStreamPlayer3D.new()
		spurs.stream = preload("res://assets/alley/spurs.wav")
		spurs.unit_size = 6.0
		add_child(spurs)
	var route: Array = BarnConfig.PATHS["barnaby"].slice(0, -1) # The stage and B1 to B5; the doorway has no spot.
	barnaby_step = (barnaby_step + 1) % route.size()
	var stop: Array = SPOTS[route[barnaby_step]]
	spurs.position = at(stop[0], stop[1] + 0.15)
	spurs.play()


## K: sit in the chair and look round with the mouse, or get up and walk.
func set_office(on: bool) -> void:
	office = on
	grabbed = ""
	if on and sim == null:
		sim = BarnSim.new()
		sim.rng.randomize()
		sim.start(OFFICE_NIGHT)
		sim.died.connect(_on_died)
		sim.cue.connect(_on_cue)
		hank_roll = 0.0
		hank_note = ""
		_figures_were = figures.visible
		figures.visible = true
	elif not on and sim != null:
		sim = null
		figures.visible = _figures_were
		for entry: Array in fig_groups:
			entry[0].visible = true
	if on:
		go_to_post()
		pitch = deg_to_rad(-30.0) # Eyes on the desk, so nothing is held until you look up at it.
		head.rotation.x = pitch
		set_view("walk")
		if DisplayServer.get_name() != "headless":
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Turn your head in the office, within what a seated guard can do.
func _on_died(who: String) -> void:
	hank_note = "%s got in through the hatch. K twice to try again." % who.capitalize()


func _on_cue(sound: String) -> void:
	match sound:
		"gnaw": hank_note = "Hank is in the tunnel, chewing."
		"hatch_rattle": hank_note = "The hatch is rattling! Shut the lid!"
		"lid_shut": hank_note = "Lid shut. Hank has gone home."


## Hank's part of the night, run alone: his moves, his chewing, his rattle, and the lid that stops him.
func _tick_hank(delta: float) -> void:
	if sim == null or sim.over:
		return
	sim._tick_hank(delta)
	hank_roll += delta
	if hank_roll >= BarnConfig.OPPORTUNITY_SEC["hank"]:
		hank_roll -= BarnConfig.OPPORTUNITY_SEC["hank"]
		if sim.rng.randi_range(1, BarnConfig.MAX_LEVEL) <= sim.level("hank"):
			sim.opportunity("hank")
	if lid_pos >= BarnConfig.CLOSED_AT:
		sim.shut_lid()
	for entry: Array in fig_groups: # Only Hank is on tonight, shown where the rules have him.
		entry[0].visible = entry[1] == "H" and sim.pos["hank"] == entry[2]


## The walkthrough also labels each camera and has a map view from above.
func _collect_cameras() -> void:
	super()
	for n: String in CAMS:
		var d: Array = CAMS[n]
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
	super(v)
	marker.visible = v == "map"
	for tag in cam_tags:
		tag.position = tag.get_meta("map" if v == "map" else "here")
		tag.pixel_size = 0.012 if v == "map" else 0.003
		tag.no_depth_test = v == "map"
	if v == "map":
		top.make_current()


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
			KEY_J: walk_barnaby()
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
	slab_pos = _toward(slab_pos, holding == "slab", BarnConfig.DOOR_DROP_PER_SEC, BarnConfig.DOOR_LIFT_PER_SEC, delta)
	shutter_pos = _toward(shutter_pos, holding == "shutter", BarnConfig.SHUTTER_DROP_PER_SEC, BarnConfig.SHUTTER_LIFT_PER_SEC, delta)
	lid_pos = _toward(lid_pos, holding == "hatch", BarnConfig.SHUTTER_DROP_PER_SEC, BarnConfig.SHUTTER_LIFT_PER_SEC, delta)
	_tick_hank(delta)
	_show_eyes()
	var rattle := 0.0
	if sim != null and sim.hank_state == "hatch" and not sim.over:
		rattle = sin(Time.get_ticks_msec() * 0.06) * 0.05 * (1.0 - lid_pos) # He is pushing it from below.
	place_doors(slab_pos, shutter_pos, lid_pos, rattle)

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
			if sim != null:
				info.text += "\n" + hank_note
			if office:
				help.text = "Mouse look   click and hold the door, window shutter or hatch to shut it   Tab cameras   K get up   N night%s   Esc mouse" % ("   T flashlight" if night and lit else "")
			else:
				help.text = "WASD walk   Shift run   Space jump   Tab cameras   M map   F figures   L lights   N night%s   K office   R post   J Barnaby steps   Esc mouse" % ("   T flashlight" if night and lit else "")
		"cams":
			info.text = "CAMERA %s  %s" % [cam, BarnConfig.ROOMS[cam]]
			help.text = "Click or A / D to change camera   1-9, 0 jump to one   Tab back to walking   F figures   L lights   N night"
		"map":
			info.text = "MAP: you are the white mark (%s)" % area()
			help.text = "M back to walking   F figures"


func _toward(value: float, held: bool, drop: float, lift: float, delta: float) -> float:
	return move_toward(value, 1.0 if held else 0.0, (drop if held else lift) * delta)
