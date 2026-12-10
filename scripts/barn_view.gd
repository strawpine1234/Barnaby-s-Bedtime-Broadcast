class_name BarnView
extends Control
## One night in Barnaby's Bowling Barn (Tape 1): the rules are BarnSim's, the building is AlleyWorld's.
## From the guard's chair you look round with the mouse and click and hold the door, the window shutter or
## the out hatch's lid. Space puts the fourteen cameras up.

signal finished(survived: bool)
signal retry_pressed ## The two buttons of the screen a lost night ends on.
signal menu_pressed

const VIEW := Vector2(1280, 720)
const INK := Color(0.04, 0.05, 0.11)
const CREAM := Color(1.0, 0.94, 0.76)
const GOLD := Color(0.98, 0.8, 0.42)
const GREEN := Color(0.85, 0.87, 0.9) ## The monitor's lettering and map.

## The floor plan on the monitor: where it sits and how many screen pixels one sketch pixel is.
const MAP_AT := Vector2(822, 524)
const MAP_SCALE := 0.36
const MAP_FROM := Vector2(128, 64) ## The sketch's top left corner.
const CAM_KEY := Vector2(24, 18)
## The tunnel camera is under the floor beside two others; its button sits a little way off.
const MAP_MOVED := {"14": Vector2(521, 478)}
const WHISTLE := Rect2(40, 626, 230, 56)
const STATIC_SEC := 0.35
const BULGE := 0.1 ## The lens bend of the camera filter.

const LETTER := {"ricky": "R", "sally": "S", "hank": "H", "barnaby": "B"}
const SCARE_SOUND := {"ricky": "barn_scare_ricky", "sally": "barn_scare_sally", "hank": "barn_scare_hank",
		"barnaby": "barn_scare_barnaby"}
const SCARE_SOUND_ORDER := ["barnaby", "sally", "ricky", "hank"] ## As they are listed under F2.
const SCARE_SEC := 1.1 ## How long a jumpscare runs before the picture is lost,
const SCARE_SECS := {"sally": BarnScare.RUN + BarnScare.LEAP, "ricky": BarnScare.PECK + 0.3} ## except hers, which goes as she reaches you, and Ricky's.
const BUTTONS_AFTER := 0.5 ## Of static, so that a panicked click does not skip it.
const STATIC := """
shader_type canvas_item;
void fragment() {
	vec2 grain = floor(UV * vec2(426.0, 240.0));
	float frame = mod(floor(TIME * 30.0), 89.0);
	float n = fract(sin(dot(grain + frame * vec2(7.31, 3.17), vec2(12.9898, 78.233))) * 43758.5453);
	float roll = 1.0 + 0.5 * smoothstep(0.12, 0.0, abs(fract(UV.y - TIME * 0.45) - 0.5));
	COLOR = vec4(vec3(n * 0.5 * roll * (0.85 + 0.15 * sin(UV.y * 900.0))), 1.0);
}
"""
const DAWN_SEC := 5.0

const HINT_SEC := 24.0
const HINTS := {
	1: ["Click and hold the door, the window shutter or the hatch lid to shut it. One at a time.",
			"Space: cameras (the mouse aims their light).   T: flashlight.   Esc: pause.",
			"Knocking at the door: shut it before the third knock.   Pecking at the glass: pull the shutter."],
	2: ["Barnaby is up tonight. He only moves while you are not watching him.",
			"Listen for his spurs. Shut the door on him when he is outside it."],
	3: ["Hank is loose. When he chews under the floor, blow the dog whistle on camera 13,",
			"or shut the hatch lid when it rattles."],
}

var sim := BarnSim.new()
var world := AlleyWorld.new()
var pause_menu := PauseMenu.new()
var paused := false
var grabbed := "" ## "", "slab", "shutter" or "hatch": what the mouse button is holding.
var lid_pos := 0.0

var _static_time := 0.0
var _door_was := false
var _end_time := -1.0
var _killer := ""
var _won := false
var _dead_body: Node3D
var _lens: Transform3D ## Where you were looking when it got you, before it knocked your head about.
var _scare_lamp: OmniLight3D
var _scare_red := 0.0
var _run_time := 0.0
var _flicker_time := 0.0
var _crack_mesh := MeshInstance3D.new()
var _cracks_drawn := -1.0
var _spurs := AudioStreamPlayer3D.new()
var _whistle := AudioStreamPlayer3D.new()
var _whistle_in := -1.0
var _slam := AudioStreamPlayer.new() ## Past the camcorder's little microphone, which would take all its weight.
var _slide := AudioStreamPlayer.new() ## The door on the move, down or up; past the microphone too.
var _scream := AudioStreamPlayer.new() ## The jumpscare, at full strength: the microphone would squash it.
var _door_down := load(Sfx.path("barn_door")) as AudioStream
var _door_up := load(Sfx.path("barn_door_up")) as AudioStream
var _door_last := 0.0
var _cctv := ColorRect.new()
var _camcorder := CamcorderLayer.new()
var _hud := Control.new()
var _font := SystemFont.new()
var _scare_menu := PanelContainer.new() ## F2: set off any jumpscare by hand, to try them out.
var _preview := false ## The scare on screen is one of those, so the night carries on after it.
var _lost := Control.new() ## Static and "SIGNAL LOST".
var _lost_buttons := HBoxContainer.new()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_font.font_names = ["Consolas", "Courier New"]
	_font.font_weight = 700
	add_child(world)
	world.set_night(true)
	world.look_by(0.0, deg_to_rad(30.0)) # Eyes on the desk, so nothing is held until you look up at it.
	var ears := AudioListener3D.new() # You hear from the chair, whichever camera you are looking through.
	world.head.add_child(ears)
	ears.make_current()
	for pair: Array in [[_spurs, "res://assets/alley/spurs.wav"], [_whistle, Sfx.path("barn_whistle")]]:
		var player: AudioStreamPlayer3D = pair[0]
		player.stream = load(pair[1])
		player.unit_size = 7.0
		world.add_child(player)
	_slam.stream = load(Sfx.path("barn_slam"))
	add_child(_slam)
	_slide.volume_db = -2.0
	add_child(_slide)
	_scream.volume_db = -3.0
	add_child(_scream)
	_build_cracks()

	var effect := ShaderMaterial.new()
	effect.shader = preload("res://shaders/cctv.gdshader")
	effect.set_shader_parameter("bulge", BULGE)
	effect.set_shader_parameter("gain", 1.0) # A plain camera: shadows are not lifted
	effect.set_shader_parameter("color_left", 0.8) # and the picture is not tinted green.
	effect.set_shader_parameter("noise", 0.035) # More grain than this swallows the eye pinpoints.
	_cctv.material = effect
	for layer: Control in [_cctv, _hud]:
		layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		layer.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(layer)
		if layer == _cctv:
			add_child(_camcorder)
	_hud.draw.connect(_draw_hud)

	sim.rng.randomize()
	sim.cue.connect(_on_cue)
	sim.moved.connect(_on_moved)
	sim.died.connect(_on_died)
	sim.won.connect(_on_won)
	_build_scare_menu()
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.resumed.connect(_resume)
	_build_lost_screen()
	_show_figures()
	_look()
	_capture()


## Call before the view is added to the tree.
func start(night: int) -> void:
	sim.start(night)


func _exit_tree() -> void:
	Sfx.hold(false)


# --- What the player does -----------------------------------------------------

func playing() -> bool:
	return not paused and not sim.over and _end_time < 0.0


## Take hold of the door ("slab"), the shutter or the hatch lid.
func grab(what: String) -> void:
	if not playing() or sim.monitor_up:
		return
	grabbed = what
	match what:
		"slab":
			sim.hold("door")
		"shutter":
			sim.hold("shutter")
			Sfx.play("barn_shutter", -0.6, -4.0)


func let_go() -> void:
	if grabbed == "shutter":
		Sfx.stop("barn_shutter")
	grabbed = ""
	sim.release()


func toggle_monitor() -> void:
	if not playing():
		return
	let_go()
	Sfx.play("monitor_down" if sim.monitor_up else "monitor_up", 0.0, -6.0)
	sim.toggle_monitor()
	if sim.over: # He was waiting behind the screen.
		return
	_static_time = STATIC_SEC if sim.monitor_up else 0.0
	_look()
	_capture()


func select_cam(id: String) -> void:
	if not playing() or not sim.monitor_up or id == sim.cam or not BarnConfig.ROOMS.has(id):
		return
	sim.select_cam(id)
	_static_time = STATIC_SEC
	Sfx.play("cam_switch", 0.0, -8.0)
	_look()


func whistle() -> void:
	sim.whistle()


func flashlight() -> void:
	if playing() and not sim.monitor_up:
		world.torch_on = not world.torch_on
		world._show_torch()
		Sfx.play("flashlight", 0.0, -6.0)


func pause() -> void:
	if not playing():
		return
	_freeze(true)
	pause_menu.show_menu()


func _resume() -> void:
	_freeze(false)


## Stops the night and its sounds where they are and frees the mouse, or takes it all up again.
func _freeze(on: bool) -> void:
	if on:
		let_go()
	paused = on
	for player: Variant in [_spurs, _whistle, _slam, _slide]:
		player.stream_paused = on
	Sfx.hold(on)
	if on:
		Settings.free_mouse()
	else:
		_capture()


# --- Signal lost --------------------------------------------------------------

func _build_lost_screen() -> void:
	var snow := ColorRect.new()
	var shader := Shader.new()
	shader.code = STATIC
	var paint := ShaderMaterial.new()
	paint.shader = shader
	snow.material = paint
	snow.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_lost.add_child(snow)
	var title := Label.new()
	title.text = "SIGNAL LOST"
	title.add_theme_font_override("font", _font)
	title.add_theme_font_size_override("font_size", 84)
	title.add_theme_color_override("font_color", CREAM)
	title.add_theme_color_override("font_outline_color", Color.BLACK)
	title.add_theme_constant_override("outline_size", 18)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.position = Vector2(0, 250)
	title.size = Vector2(VIEW.x, 100)
	_lost.add_child(title)
	_lost_buttons.add_theme_constant_override("separation", 40)
	_lost_buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	_lost_buttons.position = Vector2(0, 440)
	_lost_buttons.size = Vector2(VIEW.x, 60)
	for pair: Array in [["RETRY", _retry], ["BACK TO MENU", menu_pressed.emit]]:
		var button := Button.new()
		button.text = pair[0]
		button.focus_mode = Control.FOCUS_NONE
		button.custom_minimum_size = Vector2(280, 60)
		button.add_theme_font_override("font", _font)
		button.add_theme_font_size_override("font_size", 28)
		for state: String in ["normal", "hover", "pressed"]:
			var box := StyleBoxFlat.new()
			box.bg_color = Color(0.45, 0.1, 0.08) if state != "normal" else Color(0.04, 0.04, 0.05, 0.96)
			box.border_color = CREAM
			box.set_border_width_all(3)
			button.add_theme_stylebox_override(state, box)
		button.pressed.connect(pair[1])
		_lost_buttons.add_child(button)
	_lost.add_child(_lost_buttons)
	_lost.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_lost.visible = false
	add_child(_lost)


## Cuts from the jumpscare to the static.
func _lose_signal() -> void:
	_scream.stop()
	_scare_red = 0.0
	_lost.visible = true
	_lost_buttons.visible = false
	Settings.free_mouse()


func _retry() -> void:
	if _preview:
		_end_preview() # Back to the night you were trying them in.
	else:
		retry_pressed.emit()


# --- Trying the jumpscares ----------------------------------------------------

func _build_scare_menu() -> void:
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 8)
	var title := Label.new()
	title.text = "JUMPSCARES"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rows.add_child(title)
	var number := 1
	for who: String in SCARE_SOUND_ORDER:
		var button := Button.new()
		button.text = "%d   %s" % [number, who.capitalize()]
		button.focus_mode = Control.FOCUS_NONE
		button.custom_minimum_size = Vector2(240, 44)
		button.pressed.connect(preview_scare.bind(who))
		rows.add_child(button)
		number += 1
	var hint := Label.new()
	hint.text = "F2 or Esc to close"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rows.add_child(hint)
	var edge := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		edge.add_theme_constant_override("margin_" + side, 18)
	edge.add_child(rows)
	_scare_menu.add_child(edge)
	_scare_menu.position = Vector2(502, 190)
	_scare_menu.visible = false
	add_child(_scare_menu)


func toggle_scare_menu() -> void:
	if _scare_menu.visible:
		_scare_menu.visible = false
		_freeze(false)
	elif playing():
		if sim.monitor_up:
			toggle_monitor()
		if playing(): # Someone may have been waiting behind the screen.
			_freeze(true)
			_scare_menu.visible = true


## Plays `who`'s jumpscare without ending the night.
func preview_scare(who: String) -> void:
	if _scare_menu.visible:
		toggle_scare_menu()
	if not playing():
		return
	_preview = true
	_on_died(who)


## Puts the room back as it was before the scare.
func _end_preview() -> void:
	_preview = false
	_lost.visible = false
	_end_time = -1.0
	_killer = ""
	_scare_red = 0.0
	_dead_body.queue_free()
	_dead_body = null
	_scare_lamp.queue_free()
	world.head.rotation = Vector3.ZERO
	world.head.fov = BarnScare.FOV
	_show_figures()
	_look()
	_capture()


## Looking round the post takes the mouse; the monitor gives it back.
func _capture() -> void:
	if DisplayServer.get_name() == "headless":
		return
	if sim.monitor_up or paused:
		Settings.free_mouse()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _look() -> void:
	world.cam = sim.cam
	world.set_view("cams" if sim.monitor_up else "walk")
	_cctv.visible = sim.monitor_up and Settings.cctv
	_camcorder.visible = not sim.monitor_up


## Before the menus get it: the screen behind this one would otherwise swallow the mouse, and your head with it.
func _input(event: InputEvent) -> void:
	if pause_menu.visible or sim.over or _end_time >= 0.0:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_F2 or (_scare_menu.visible and event.physical_keycode == KEY_ESCAPE):
			get_viewport().set_input_as_handled()
			toggle_scare_menu()
			return
		if _scare_menu.visible:
			var pick: int = event.physical_keycode - KEY_1
			if pick >= 0 and pick < SCARE_SOUND_ORDER.size():
				preview_scare(SCARE_SOUND_ORDER[pick])
			return
	if _scare_menu.visible:
		return # The mouse is for its buttons.
	if event is InputEventMouseMotion:
		if not sim.monitor_up and Settings.mouse_captured():
			var speed := 0.0025 * Settings.sensitivity
			world.look_by(event.relative.x * speed, event.relative.y * speed)
	elif event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
			toggle_monitor()
		elif event.button_index == MOUSE_BUTTON_LEFT:
			if not event.pressed:
				if grabbed != "":
					let_go()
			elif sim.monitor_up:
				_click(event.position)
			elif not Settings.mouse_captured():
				_capture()
			else:
				var at := world.aim() # Only what you click on directly.
				if at != "":
					grab(at)
	elif event is InputEventKey and event.pressed and not event.echo:
		var key: Key = event.physical_keycode
		if key == KEY_ESCAPE:
			get_viewport().set_input_as_handled() # Or the pause menu would take the same press and close again.
		match key:
			KEY_ESCAPE: pause()
			KEY_SPACE, KEY_TAB: toggle_monitor()
			KEY_T: flashlight()
			KEY_E: whistle()
			KEY_D, KEY_RIGHT: select_cam(str(wrapi(int(sim.cam), 0, BarnConfig.ROOMS.size()) + 1))
			KEY_A, KEY_LEFT: select_cam(str(wrapi(int(sim.cam) - 2, 0, BarnConfig.ROOMS.size()) + 1))
			_:
				var n: int = key - KEY_0
				if n >= 0 and n <= 9:
					select_cam(str(10 if n == 0 else n))


## The point of the camera's picture (0 to 1) shown at a point of the screen, through the lens bend.
func picture_at(at: Vector2) -> Vector2:
	var uv := at / VIEW
	if not _cctv.visible:
		return uv
	var c := uv - Vector2(0.5, 0.5)
	return Vector2(0.5, 0.5) + c * (1.0 + BULGE * c.dot(c)) / (1.0 + BULGE * 0.5)


static func cam_key(id: String) -> Rect2:
	var p: Vector2 = MAP_MOVED.get(id, AlleyWorld.CAMS[id][0])
	return Rect2(MAP_AT + (p - MAP_FROM) * MAP_SCALE - CAM_KEY / 2.0, CAM_KEY)


func _click(at: Vector2) -> void:
	if sim.cam == BarnConfig.WHISTLE_CAM and WHISTLE.has_point(at):
		whistle()
		return
	for id: String in BarnConfig.ROOMS:
		if cam_key(id).has_point(at):
			select_cam(id)
			return


# --- Time ---------------------------------------------------------------------

func _process(delta: float) -> void:
	if paused:
		return
	_camcorder.advance(delta)
	_static_time = maxf(_static_time - delta, 0.0)
	if _end_time >= 0.0:
		_tick_end(delta)
	else:
		_run_time += delta
		sim.tick(delta)
		if not sim.over:
			_tick_post(delta)
	if _whistle_in >= 0.0:
		_whistle_in -= delta
		if _whistle_in < 0.0:
			_whistle.play()
	_show_cracks()
	if sim.monitor_up:
		world.aim_cam_light(picture_at(get_viewport().get_mouse_position()))
	Sfx.mic(not sim.monitor_up)
	Sfx.ambience(ambience())
	_hud.queue_redraw()


## The slide is heard for as long as the door is moving, whichever way.
func _door_noise() -> void:
	var step := sim.door_pos - _door_last
	_door_last = sim.door_pos
	if is_zero_approx(step) or (step > 0.0 and sim.door_shut()):
		_slide.stop() # At rest, or landed: the slam takes over.
		return
	var sound := _door_down if step > 0.0 else _door_up
	if _slide.stream != sound:
		_slide.stream = sound
		_slide.play()
	elif not _slide.playing and step > 0.0:
		_slide.play()


## The shutter, door and lid follow what is held, and the hatch shakes while Hank pushes at it.
func _tick_post(delta: float) -> void:
	var was := lid_pos
	lid_pos = move_toward(lid_pos, 1.0 if grabbed == "hatch" else 0.0,
			(BarnConfig.SHUTTER_DROP_PER_SEC if grabbed == "hatch" else BarnConfig.SHUTTER_LIFT_PER_SEC) * delta)
	if lid_pos >= BarnConfig.CLOSED_AT:
		if was < BarnConfig.CLOSED_AT:
			Sfx.play("barn_lid", 0.7, -4.0)
		sim.shut_lid()
	var rattle := 0.0
	if sim.hank_state == "hatch":
		rattle = sin(_run_time * 60.0) * 0.05 * (1.0 - lid_pos)
	world.place_doors(sim.door_pos, sim.shutter_pos, lid_pos, rattle)
	if sim.door_shut() and not _door_was:
		_slam.play() # It lands.
	_door_was = sim.door_shut()
	_door_noise()
	# The lights stutter while he chews, worse as the wire wears through.
	_flicker_time -= delta
	var bad := sim.flicker()
	var out := false
	if bad > 0.25 and _flicker_time <= 0.0:
		if randf() < bad * delta * 7.0:
			_flicker_time = 0.05 + randf() * 0.12 * bad
			if randf() < 0.3:
				Sfx.play("flicker", 0.0, -14.0)
	out = _flicker_time > 0.0
	world.lamps.visible = not out
	world.torch.light_energy = AlleyWorld.TORCH_LIGHT * (0.3 if out else 1.0)


func _physics_process(_delta: float) -> void:
	if _end_time < 0.0:
		world._show_eyes()


func _show_figures() -> void:
	var who := {}
	for name_: String in LETTER:
		who[LETTER[name_]] = name_
	for entry: Array in world.fig_groups:
		entry[0].visible = sim.pos[who[entry[1]]] == entry[2]


func ambience() -> Dictionary:
	if _lost.visible:
		return {"static_loop": -10.0}
	if _end_time >= 0.0:
		return {}
	if sim.monitor_up:
		var loops := {"cctv_loop": -14.0}
		if _static_time > 0.0:
			loops["static_loop"] = -17.0
		return loops
	return {"booth_loop": -16.0, "camcorder_loop": -22.0, "mic_loop": -20.0}


# --- What the rules say -------------------------------------------------------

func _on_moved(who: String, from: String, to: String) -> void:
	_show_figures()
	if sim.monitor_up and sim.cam in [BarnConfig.SPOT_CAM.get(from, ""), BarnConfig.SPOT_CAM.get(to, "")]:
		_static_time = STATIC_SEC * 2.0
	if who == "barnaby": # His noises come from where he has got to.
		var at := AlleyWorld.at(Vector2(584, 400), 1.0) # Outside the door.
		if to == BarnConfig.INSIDE:
			at = world.head.global_position
		elif AlleyWorld.SPOTS.has(to):
			var spot: Array = AlleyWorld.SPOTS[to]
			at = AlleyWorld.at(spot[0], spot[1] + 0.2)
		_spurs.position = at
		_whistle.position = at


func _on_cue(sound: String) -> void:
	match sound:
		"barnaby_spurs": _spurs.play()
		"barnaby_whistle": _whistle_in = 0.9
		"wings": Sfx.play("wings", -0.8, -4.0)
		"peck": Sfx.play("barn_peck", -0.8)
		"peck_crack": Sfx.play("barn_peck_crack", -0.8)
		"glass": Sfx.play("barn_glass", -0.5)
		"knock": Sfx.play("barn_knock")
		"gnaw": Sfx.play("barn_gnaw", 0.3, -3.0)
		"hatch_rattle": Sfx.play("barn_rattle", 0.8)
		"lid_shut": Sfx.stop("barn_rattle")
		"dog_whistle": Sfx.play("barn_dog_whistle", 0.0, -6.0)


# --- The end of the night -----------------------------------------------------

func _on_died(who: String) -> void:
	let_go()
	_killer = who
	_end_time = 0.0
	sim.monitor_up = false
	_look()
	_whistle_in = -1.0
	_slide.stop()
	for sound: String in ["barn_rattle", "barn_gnaw", "barn_shutter"]:
		Sfx.stop(sound)
	world.lamps.visible = true
	world.place_doors(0.0, 0.0, 0.0, 0.0) # It got in, so nothing is in its way.
	# You are turned to face the hallway, level, wherever you had been looking: that is where it comes from.
	world.look_by(world.yaw, world.pitch)
	for entry: Array in world.fig_groups:
		if entry[1] == LETTER[who]:
			entry[0].visible = false
	_dead_body = AlleyCast.figure(LETTER[who])
	world.add_child(_dead_body)
	BarnScare.free_eyes(_dead_body, who)
	AlleyPoses.apply(_dead_body, LETTER[who], BarnScare.ATTACKS[who]["pose"])
	_scare_lamp = OmniLight3D.new()
	_scare_lamp.light_color = Color(1.0, 0.9, 0.82)
	_scare_lamp.omni_range = 4.5 if BarnScare.ATTACKS[who].has("run") else 3.0 # To see her coming.
	world.head.add_child(_scare_lamp)
	_lens = world.head.global_transform
	_lunge()
	_scream.stream = load(Sfx.path(SCARE_SOUND[who]))
	_scream.play()


## The attack, frame by frame (see BarnScare): the body, then what it does to your view.
func _lunge() -> void:
	var hit := BarnScare.frame(_dead_body, _killer, _end_time, _lens)
	var look: Vector3 = hit["look"]
	world.head.global_basis = _lens.basis * Basis.from_euler(look)
	world.head.fov = hit["fov"]
	_scare_lamp.light_energy = 0.9 * hit["light"]
	_scare_red = hit["red"]


func _on_won() -> void:
	let_go()
	_won = true
	_slide.stop()
	_end_time = 0.0
	sim.monitor_up = false
	_look()
	_whistle_in = -1.0
	Sfx.quiet(true)
	Sfx.play("six_am")
	Settings.free_mouse()


func _tick_end(delta: float) -> void:
	var before := _end_time
	_end_time += delta
	if _won:
		if before < DAWN_SEC and _end_time >= DAWN_SEC:
			finished.emit(true)
		return
	var length: float = SCARE_SECS.get(_killer, SCARE_SEC)
	if _end_time < length:
		_lunge()
		return
	if not _lost.visible:
		_lose_signal()
		if not _preview:
			finished.emit(false)
	_lost_buttons.visible = _end_time >= length + BUTTONS_AFTER


# --- Drawing ------------------------------------------------------------------

## Cracks in the one-way glass, spreading from where he pecks. They sit on the far side of the shutter.
func _build_cracks() -> void:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.75, 0.8, 0.85)
	paint.emission_enabled = true
	paint.emission = Color(0.45, 0.5, 0.55)
	_crack_mesh.mesh = ImmediateMesh.new()
	_crack_mesh.material_override = paint
	_crack_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(_crack_mesh)


func _show_cracks() -> void:
	var much := sim.cracks()
	if much == _cracks_drawn:
		return
	_cracks_drawn = much
	var mesh: ImmediateMesh = _crack_mesh.mesh
	mesh.clear_surfaces()
	if much <= 0.0:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 1983
	var middle := Vector2(5.5, 1.62) # Along the window (z) and up it (y).
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for ray in 4 + roundi(much * 8.0):
		var from := middle
		var angle := ray * 2.399963 + rng.randf() * 0.4
		for step in 2 + roundi(much * 4.0):
			angle += rng.randf_range(-0.5, 0.5)
			var to := from + Vector2.from_angle(angle) * rng.randf_range(0.07, 0.19)
			to = Vector2(clampf(to.x, 4.35, 6.8), clampf(to.y, 0.94, 2.36))
			var side := (to - from).orthogonal().normalized() * 0.004
			for p: Vector2 in [from - side, from + side, to + side, from - side, to + side, to - side]:
				mesh.surface_add_vertex(Vector3(-3.041, p.y, p.x))
			from = to
	mesh.surface_end()


func _write(at: Vector2, text: String, size_: int, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0) -> void:
	_hud.draw_string_outline(_font, at, text, align, width, size_, 6, Color.BLACK)
	_hud.draw_string(_font, at, text, align, width, size_, color)


func _draw_hud() -> void:
	if _won:
		var dawn := minf(_end_time / 1.2, 1.0)
		_hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0, 0, 0, dawn))
		_write(Vector2(0, 380), "6 AM", 96, Color(GOLD, dawn), HORIZONTAL_ALIGNMENT_CENTER, VIEW.x)
		return
	if _end_time >= 0.0:
		if _scare_red > 0.0:
			_hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0.7, 0.02, 0.0, 0.3 * _scare_red))
		return
	var hour := sim.hour()
	_write(Vector2(1060, 52), "%d AM" % (12 if hour == 0 else hour), 38, CREAM, HORIZONTAL_ALIGNMENT_RIGHT, 180)
	_write(Vector2(1060, 80), "Night %d" % sim.night, 20, CREAM, HORIZONTAL_ALIGNMENT_RIGHT, 180)
	if sim.monitor_up:
		_draw_monitor()
	else:
		_hud.draw_circle(VIEW / 2.0, 2.5, Color(1, 1, 1, 0.55))
	if _run_time < HINT_SEC and HINTS.has(sim.night):
		var lines: Array = HINTS[sim.night]
		var fade := clampf(HINT_SEC - _run_time, 0.0, 1.0)
		for i in lines.size():
			_write(Vector2(0, 96 + i * 26), lines[i], 18, Color(CREAM, fade), HORIZONTAL_ALIGNMENT_CENTER, VIEW.x)


func _draw_monitor() -> void:
	if _static_time > 0.0:
		var cover := _static_time / (STATIC_SEC * 2.0) + 0.25
		for i in 900:
			var v := randf()
			_hud.draw_rect(Rect2(randf() * VIEW.x, randf() * VIEW.y, randf_range(4, 40), 3), Color(v, v, v, cover * randf()))
	_write(Vector2(40, 52), "CAM %s" % sim.cam, 38, GREEN)
	_write(Vector2(40, 80), BarnConfig.ROOMS[sim.cam], 20, GREEN)
	if fmod(_run_time, 1.0) < 0.6:
		_hud.draw_circle(Vector2(190, 40), 8.0, Color(0.9, 0.15, 0.1))

	var plan := Rect2(MAP_AT - Vector2(12, 12), Vector2(1212, 486) * MAP_SCALE + Vector2(24, 36))
	_hud.draw_rect(plan, Color(0, 0, 0, 0.6))
	for area: Array in AlleyWorld.AREAS:
		var r: Rect2 = area[1]
		_hud.draw_rect(Rect2(MAP_AT + (r.position - MAP_FROM) * MAP_SCALE, r.size * MAP_SCALE), Color(GREEN, 0.35), false, 1.0)
	var you := MAP_AT + (AlleyWorld.START - MAP_FROM) * MAP_SCALE
	_hud.draw_circle(you, 5.0, GOLD)
	for id: String in BarnConfig.ROOMS:
		var key := cam_key(id)
		var on: bool = id == sim.cam
		_hud.draw_rect(key, Color(0.45, 0.48, 0.55, 0.95) if on else Color(0.06, 0.07, 0.09, 0.95))
		_hud.draw_rect(key, GREEN, false, 1.5)
		_hud.draw_string(_font, key.position + Vector2(0, 14), id, HORIZONTAL_ALIGNMENT_CENTER, key.size.x, 14, Color.WHITE)

	if sim.cam == BarnConfig.WHISTLE_CAM:
		_hud.draw_rect(WHISTLE, Color(0.5, 0.21, 0.16, 0.95))
		_hud.draw_rect(WHISTLE, GOLD, false, 3.0)
		_write(WHISTLE.position + Vector2(0, 36), "DOG WHISTLE  [E]", 20, CREAM, HORIZONTAL_ALIGNMENT_CENTER, WHISTLE.size.x)
