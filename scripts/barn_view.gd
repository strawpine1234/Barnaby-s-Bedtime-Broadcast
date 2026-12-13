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

## The minimap on the monitor: a floor plan of the building in the bottom right corner, a button on it where each
## camera hangs. MAP_ORIGIN is the sketch pixel at its top left, MAP_SCALE how many screen pixels one sketch pixel is.
const MAP_AT := Vector2(770, 504)
const MAP_ORIGIN := Vector2(112, 46)
const MAP_SCALE := 0.4
const MAP_SIZE := Vector2(496, 200)
const CAM_KEY := Vector2(30, 22)
## Cameras whose button sits somewhere other than the camera itself, so buttons never overlap (14 is under the floor).
const MAP_SIDE := {"14": Vector2(730, 666)} ## Buttons kept beside the map, left of its frame, rather than on it.
const MAP_NUDGE := {"6": Vector2(462, 405), "14": Vector2(545, 478)}
## The rooms of the plan, in sketch pixels: [name, rectangle, colour]. The carpet of the main hall is the ground.
const MAP_LABEL_TOP := ["KITCHEN", "LANES", "PRIZE COUNTER"] ## The rest are written along their bottom edge, clear of the buttons.
const MAP_ROOMS := [
	["ARCADE", Rect2(112, 46, 209, 400), Color(0.34, 0.24, 0.14)],
	["PRIZE COUNTER", Rect2(112, 446, 209, 100), Color(0.3, 0.21, 0.13)],
	["MAINTENANCE", Rect2(321, 144, 210, 117), Color(0.24, 0.24, 0.27)],
	["BREAK ROOM", Rect2(531, 144, 220, 102), Color(0.27, 0.27, 0.3)],
	["KITCHEN", Rect2(321, 262, 210, 141), Color(0.4, 0.2, 0.15)],
	["STAFF HALL", Rect2(533, 246, 86, 155), Color(0.26, 0.26, 0.29)],
	["SHOE RENTAL", Rect2(620, 246, 132, 159), Color(0.27, 0.27, 0.3)],
	["OFFICE", Rect2(487, 405, 176, 137), Color(0.2, 0.22, 0.25)],
	["PIN STORAGE", Rect2(663, 454, 214, 88), Color(0.26, 0.26, 0.29)],
	["LANES", Rect2(984, 120, 312, 278), Color(0.42, 0.3, 0.16)],
	["STAGE", Rect2(1300, 240, 51, 160), Color(0.3, 0.22, 0.15)],
]
const WHISTLE := Rect2(40, 626, 230, 56)
const STATIC_SEC := 0.35
const BULGE := 0.1 ## The lens bend of the camera filter.

const LETTER := {"ricky": "R", "sally": "S", "hank": "H", "barnaby": "B"}
const SCARE_SOUND := {"ricky": "barn_scare_ricky", "sally": "barn_scare_sally", "hank": "barn_scare_hank",
		"barnaby": "barn_scare_barnaby", "moth": "barn_scare_ricky"}
const SCARE_SOUND_ORDER := ["barnaby", "sally", "ricky", "hank"] ## As they are listed under F2.
const SCARE_SEC := 1.1 ## How long a jumpscare runs before the picture is lost,
const SCARE_SECS := {"sally": BarnScare.RUN + BarnScare.LEAP, "ricky": BarnScare.PECK + 0.3, "moth": 1.0} ## except hers, which goes as she reaches you, and Ricky's.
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
const FOV_MOTH := 70.0

## The sheet in the pause menu.
const SHEET: Array[String] = ["Night shift",
		"Mouse: look around",
		"Click and hold: shut the door, the window shutter or the hatch lid",
		"Space or right click: cameras",
		"1-9, 0, A and D, or click a number: change camera",
		"E: dog whistle (camera 13)",
		"T: flashlight",
		"Esc: pause"]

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
	world.set_clock(0.0)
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
	pause_menu.sheet = SHEET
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


## Where a camera's button is: on the minimap, over the camera's place in the building.
static func cam_key(id: String) -> Rect2:
	if id in MAP_SIDE:
		return Rect2(MAP_SIDE[id], CAM_KEY)
	var sketch: Vector2 = MAP_NUDGE.get(id, AlleyWorld.CAMS[id][0])
	var at := MAP_AT + (sketch - MAP_ORIGIN) * MAP_SCALE - CAM_KEY / 2.0
	return Rect2(at.clamp(MAP_AT, MAP_AT + MAP_SIZE - CAM_KEY), CAM_KEY)


static func _map_point(sketch: Vector2) -> Vector2:
	return MAP_AT + (sketch - MAP_ORIGIN) * MAP_SCALE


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
		sim.torch_on = world.torch_on and world.torch.visible
		sim.moth_lit = sim.moth_at != "" and world.moth_lit()
		sim.tick(delta)
		world.set_clock(sim.time)
		world.tick_window_ricky(delta, sim.peck_countdown())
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
	out = _flicker_time > 0.0 or sim.lights_out()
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
	world.place_moth(sim.moth_at)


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
	if who == "moth":
		if sim.monitor_up and sim.cam in [from, to]:
			_static_time = STATIC_SEC * 2.0
		return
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
		"peck":
			Sfx.play("barn_peck", -0.8)
			world.start_peck()
		"peck_crack":
			Sfx.play("barn_peck_crack", -0.8)
			world.start_peck()
		"glass": Sfx.play("barn_glass", -0.5)
		"knock": Sfx.play("barn_knock")
		"giggle": Sfx.play("barn_giggle")
		"power_down": Sfx.play("power_down", 0.0, -3.0)
		"gnaw": Sfx.play("barn_gnaw", 0.3, -3.0)
		"hatch_rattle": Sfx.play("barn_rattle", 0.8)
		"lid_shut": Sfx.stop("barn_rattle")
		"dog_whistle": Sfx.play("barn_dog_whistle", 0.0, -6.0)


# --- The end of the night -----------------------------------------------------

func _on_died(who: String) -> void:
	if who == "moth":
		_moth_dies()
		return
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


## He is drawn in to the light: out of the dark at the glass or the door and into your face, shuddering.
func _moth_dies() -> void:
	let_go()
	_killer = "moth"
	_end_time = 0.0
	sim.monitor_up = false
	_look()
	_whistle_in = -1.0
	_slide.stop()
	for sound: String in ["barn_rattle", "barn_gnaw", "barn_shutter"]:
		Sfx.stop(sound)
	world.lamps.visible = true
	world.place_doors(0.0, 0.0, 0.0, 0.0)
	world.look_by(world.yaw, world.pitch)
	_dead_body = AlleyWorld.moth_model()
	world.add_child(_dead_body)
	world.moth.visible = false
	_scare_lamp = OmniLight3D.new()
	_scare_lamp.light_color = Color(1.0, 0.9, 0.82)
	_scare_lamp.omni_range = 4.0
	world.head.add_child(_scare_lamp)
	_lens = world.head.global_transform
	_lunge()
	_scream.stream = load(Sfx.path(SCARE_SOUND["moth"]))
	_scream.play()


## The moth's own attack: his face is in the lens in a quarter of a second, wings shaking, and then he fills it.
func _moth_frame() -> Dictionary:
	var ahead := -_lens.basis.z
	var t := _end_time
	var rush := smoothstep(0.0, 0.28, t)
	var shake := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * (0.02 + 0.05 * rush)
	var dist := lerpf(3.5, 0.55, pow(rush, 1.6))
	var drop := lerpf(0.0, 0.15, rush) # His head dips a little as he comes in.
	var floor_y := _lens.origin.y - 2.45 + drop # His eyes at the lens: they sit about 2.45 m up the model.
	_dead_body.position = Vector3(_lens.origin.x, floor_y, _lens.origin.z) + ahead * dist + shake
	_dead_body.rotation = Vector3(0, atan2(-ahead.x, -ahead.z), 0)
	var jolt := smoothstep(0.2, 0.3, t) * (1.0 - smoothstep(0.3, 0.6, t))
	return {"look": Vector3(deg_to_rad(shake.x * 90.0), deg_to_rad(shake.y * 90.0), deg_to_rad(jolt * 6.0 * sin(t * 50.0))),
			"fov": FOV_MOTH - 12.0 * jolt, "light": lerpf(0.3, 0.9, rush), "red": jolt}


## The attack, frame by frame (see BarnScare): the body, then what it does to your view.
func _lunge() -> void:
	var hit := _moth_frame() if _killer == "moth" else BarnScare.frame(_dead_body, _killer, _end_time, _lens)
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


## The whole crack network, made once, like shattered glass: cracks fan out from the beak, each in a wedge of its own
## (so none cross), and short rings join neighbouring cracks at about the same distance out, closing the shards.
## Segments are [from, to, width, appears_at]; appears_at is the share of the pecks (0 to 1) at which that bit gives way.
var _crack_segs: Array = []

func _plan_cracks() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1983
	var strike := Vector2(5.53, 1.02) # Along the window (z) and up it (y): where the beak lands.
	var rays := 15
	var from_angle := -0.05 * PI
	var span := 1.1 * PI
	var gaps := []
	var total := 0.0
	for i in rays:
		gaps.append(rng.randf_range(0.5, 1.5))
		total += gaps[i]
	var tracks := [] # Per crack: [point, appears_at] from the strike outwards.
	var angle := from_angle
	for i in rays:
		var gap: float = gaps[i] / total * span
		angle += gap
		var theta := angle - gap * 0.5
		var dir := Vector2.from_angle(theta)
		# How far this direction runs before it leaves the pane.
		var reach := 99.0
		reach = minf(reach, (6.8 - strike.x) / dir.x if dir.x > 0.001 else 99.0)
		reach = minf(reach, (strike.x - 4.35) / -dir.x if dir.x < -0.001 else 99.0)
		reach = minf(reach, (2.36 - strike.y) / dir.y if dir.y > 0.001 else 99.0)
		reach = minf(reach, (strike.y - 0.94) / -dir.y if dir.y < -0.001 else 99.0)
		reach *= rng.randf_range(0.55, 1.0) if i % 3 != 0 else 1.0 # Some stop short.
		var delay := 0.0 if i % 5 == 2 else rng.randf_range(0.0, 0.35)
		var count := rng.randi_range(5, 9)
		var line := [[strike, delay]]
		var prev := strike
		for k in range(1, count + 1):
			var t := pow(float(k) / count, 1.5) * rng.randf_range(0.94, 1.06)
			var turn := rng.randf_range(-0.12, 0.12) * gap # Wobble, but only inside its own wedge.
			var at := delay + minf(t, 1.0) * (0.45 + 0.4 * sin(theta))
			var point := strike + Vector2.from_angle(theta + turn) * reach * minf(t, 1.0)
			_crack_segs.append([prev, point, 1.0 - 0.5 * float(k) / count, at])
			line.append([point, at])
			prev = point
		tracks.append(line)
	for i in rays - 1:
		for k in range(1, 10):
			if k >= tracks[i].size() or k >= tracks[i + 1].size():
				break
			if k > 2 and rng.randf() < 0.25: # Rings are patchy further out.
				continue
			var pair_at := maxf(tracks[i][k][1], tracks[i + 1][k][1]) + 0.02
			_crack_segs.append([tracks[i][k][0], tracks[i + 1][k][0], 0.5, pair_at])


func _show_cracks() -> void:
	var much := clampf(float(sim.pecks) / float(BarnConfig.PECKS_TO_SHATTER), 0.0, 1.0)
	if much == _cracks_drawn:
		return
	_cracks_drawn = much
	var mesh: ImmediateMesh = _crack_mesh.mesh
	mesh.clear_surfaces()
	if much <= 0.0:
		return
	if _crack_segs.is_empty():
		_plan_cracks()
	var paint: StandardMaterial3D = _crack_mesh.material_override
	paint.emission = Color(0.45, 0.5, 0.55) * (0.6 + much * 0.6)
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for seg: Array in _crack_segs:
		if seg[3] <= much:
			_crack_line(mesh, seg[0], seg[1], (0.004 + much * 0.007) * seg[2])
	mesh.surface_end()


func _crack_line(mesh: ImmediateMesh, from: Vector2, to: Vector2, width: float) -> void:
	var side := (to - from).orthogonal().normalized() * width
	for p: Vector2 in [from - side, from + side, to + side, from - side, to + side, to - side]:
		mesh.surface_add_vertex(Vector3(-3.041, p.y, p.x))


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
	if sim.monitor_up:
		_draw_monitor()
	elif Settings.mouse_captured() and world.aim() != "":
		HudBars.reticle(_hud)


## The floor plan: rooms as tinted blocks, then a button for each camera, the chosen one lit with the way it looks.
func _draw_map() -> void:
	# Faint white line-work on the picture, like a security-camera floor plan.
	var line := Color(1, 1, 1, 0.38)
	var frame := Rect2(MAP_AT, MAP_SIZE)
	_hud.draw_rect(frame, Color(0, 0, 0, 0.12))
	for room: Array in MAP_ROOMS:
		var r: Rect2 = room[1]
		var box := Rect2(_map_point(r.position), r.size * MAP_SCALE)
		_hud.draw_rect(box, line, false, 1.0)
		var label := _font.get_string_size(room[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 10)
		if label.x < box.size.x - 4.0:
			_hud.draw_string(_font, box.position + Vector2(0, 11.0 if room[0] in MAP_LABEL_TOP else box.size.y - 4.0), room[0], HORIZONTAL_ALIGNMENT_CENTER, box.size.x, 10, Color(1, 1, 1, 0.28))
	_hud.draw_rect(frame, line, false, 1.5)
	var cam: Array = AlleyWorld.CAMS[sim.cam]
	var from := _map_point(MAP_NUDGE.get(sim.cam, cam[0]))
	var look := (_map_point(cam[1]) - _map_point(cam[0])).normalized() * 30.0
	_hud.draw_colored_polygon([from, from + look.rotated(0.45) * 1.2, from + look.rotated(-0.45) * 1.2], Color(1, 1, 1, 0.2))
	for id: String in BarnConfig.ROOMS:
		var key := cam_key(id)
		var on: bool = id == sim.cam
		_hud.draw_rect(key, Color(1, 1, 1, 0.8) if on else Color(0, 0, 0, 0.4))
		_hud.draw_rect(key, Color(1, 1, 1, 0.75), false, 1.5)
		_hud.draw_string(_font, key.position + Vector2(0, 16), id, HORIZONTAL_ALIGNMENT_CENTER, key.size.x, 14, Color.BLACK if on else Color(1, 1, 1, 0.85))


func _draw_monitor() -> void:
	if _static_time > 0.0:
		var cover := _static_time / (STATIC_SEC * 2.0) + 0.25
		for i in 900:
			var v := randf()
			_hud.draw_rect(Rect2(randf() * VIEW.x, randf() * VIEW.y, randf_range(4, 40), 3), Color(v, v, v, cover * randf()))
	_draw_map()
	if sim.cam == BarnConfig.WHISTLE_CAM:
		_hud.draw_rect(WHISTLE, Color(0.5, 0.21, 0.16, 0.95))
		_hud.draw_rect(WHISTLE, GOLD, false, 3.0)
		_write(WHISTLE.position + Vector2(0, 36), "DOG WHISTLE", 20, CREAM, HORIZONTAL_ALIGNMENT_CENTER, WHISTLE.size.x)
