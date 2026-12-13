class_name ObjectiveView
extends Control
## First-person, node-based view of an after-hours objective.
## Art comes from blender/render_roam.py.

signal finished(survived: bool)

const VIEW := Vector2(1280, 720)
const WORLD_W := 1920.0
const LIT_SEC := 2.2 ## The booth stays lit this long before the power dies.
const LIGHTS_ON_SEC := 3.5 ## How long the lit room shows when time runs out.
const BRIEF_SEC := 9.0
const BLINK_SEC := 0.45
const BEAM_RADIUS := 0.34 ## Screen heights; the shader uses the same number.
const GOLD := Color(0.85, 0.75, 0.48)
const PALE := Color(0.78, 0.76, 0.66)
## Metres covered by each square item picture.
const SPRITE_SPAN := {"crate": 0.8, "form": 2.0, "form_blood": 2.0}
const BREATH_HINT := "SOMETHING IS HERE.  Hold the left mouse button to hold your breath."

var sim := ObjectiveSim.new()
var spots: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/roam/spots.json"))
var pan := 0.0
var intro := 0.0 ## Seconds since 6 AM; the sim waits until the lights are out.
var paused := false
var pause_menu := PauseMenu.create()
var memo_text := ""
var save_path := SaveData.DEFAULT_PATH
var caption := ""

var _caption_time := 0.0
var _blink := 0.0
var _end_time := -1.0
var _survived := false
var _jumpscare: Array[Texture2D] = []
var _textures := {}
var _heard := {} ## Last frame's state; changes make a sound.
var _buttons: Array = [] ## [Rect2, Callable] rebuilt every draw.
var _aim := VIEW * 0.5
var _torch := ColorRect.new()
var _camcorder := CamcorderLayer.create()
var _hud := Control.new()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var effect := ShaderMaterial.new()
	effect.shader = preload("res://shaders/flashlight.gdshader")
	effect.set_shader_parameter("radius", BEAM_RADIUS)
	_torch.material = effect
	for layer: Control in [_torch, _hud]:
		add_child(layer)
		if layer == _torch:
			add_child(_camcorder)
		layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		layer.mouse_filter = MOUSE_FILTER_IGNORE
	_hud.draw.connect(_draw_hud)
	sim.light_on = false # You have to reach for it.
	sim.cue.connect(say)
	sim.blinked.connect(func() -> void:
		_blink = BLINK_SEC
		Sfx.play("flicker", 0.0, -5.0))
	sim.died.connect(_on_died)
	sim.won.connect(_on_won)
	sim.memo_read.connect(_on_memo)
	_heard = _sound_state()
	Sfx.mic(true)
	Sfx.play("six_am", 0.0, -3.0)
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.resumed.connect(func() -> void: paused = false)


## Esc: the game stops and the pause menu comes up. Its Resume (or Esc again) goes on.
func pause() -> void:
	paused = true
	pause_menu.show_menu()


func say(text: String) -> void:
	caption = text
	_caption_time = 4.5
	Sfx.cue(text, _side_of(text))


## Sounds "from the X" come from the side its doorway button is on.
func _side_of(text: String) -> float:
	var ways: Array = ObjectiveData.LINKS[sim.room]
	for i in ways.size():
		if ways.size() > 1 and text.ends_with("from the %s]" % ObjectiveData.NAMES[ways[i]]):
			return i / (ways.size() - 1.0) * 2.0 - 1.0
	return 0.0


func _on_memo(number: int) -> void:
	memo_text = ObjectiveData.MEMOS[number - 1]
	SaveData.add_memo(number, save_path)
	Sfx.hold(true) # Pippin must not go on counting while the game waits.
	Sfx.play("paper")


func _on_died(who: String) -> void:
	if who == "lights":
		# No jumpscare: the building simply lights up around you, job undone.
		Sfx.quiet(true)
		Sfx.play("flicker")
		Sfx.play("light_on", 0.0, 2.0)
		_end_time = LIGHTS_ON_SEC
		return
	Sfx.quiet(true)
	Sfx.play("scare_" + who)
	for i in NightConfig.JUMPSCARE_FRAMES:
		_jumpscare.append(load(NightView.jumpscare_path(who, i)))
	_end_time = NightConfig.jumpscare_seconds() + 1.3


func _on_won() -> void:
	_survived = true
	Sfx.quiet()
	Sfx.play("power_down" if sim.number == 6 else "done")
	_end_time = 1.8


## Time ran out and the power came back.
func lit_up() -> bool:
	return sim.over and not _survived and _jumpscare.is_empty()


func lights_out() -> bool:
	return intro >= LIT_SEC


func _process(delta: float) -> void:
	_aim = _camcorder.through(get_local_mouse_position().clamp(Vector2.ZERO, VIEW))
	advance(delta)


# --- Sound ------------------------------------------------------------------

func _sound_state() -> Dictionary:
	return {"light": sim.light_on, "moving": sim.moving_to != "", "hidden": sim.hidden,
			"holding": sim.holding, "bag": sim.bag.size(), "placed": sim.placed, "fitted": sim.fitted.size()}


func _play_changes() -> void:
	var now := _sound_state()
	var was := _heard
	_heard = now
	if now["hidden"] != was["hidden"]:
		Sfx.play("hide", 0.0, -3.0)
	elif now["light"] != was["light"] and sim.battery > 0.0:
		Sfx.play("flashlight", 0.0, -3.0)
	if now["moving"] and not was["moving"]:
		Sfx.play("step_slow" if sim._move_left > ObjectiveSim.QUICK_SEC else "step_quick", 0.0, -2.0)
	if now["holding"] != was["holding"] and now["hidden"]:
		Sfx.play("breath_in" if now["holding"] else "breath_out")
	if now["placed"] > was["placed"]:
		Sfx.play("place")
	elif now["fitted"] > was["fitted"]:
		Sfx.play("fuse")
	elif now["bag"] > was["bag"] and now["fitted"] == was["fitted"]:
		Sfx.play("pickup")


func ambience() -> Dictionary:
	if not _jumpscare.is_empty() or sim.over:
		return {}
	if not lights_out():
		return {"booth_loop": -14.0, "mic_loop": -19.0}
	var loops := {"roam_loop": -9.0, "camcorder_loop": -22.0, "mic_loop": -19.0}
	# The Understudy is not counted: you have to notice it yourself.
	var hunter := sim.hunter_here()
	if hunter != "":
		loops["heart_loop"] = -4.0
		if hunter == "odette":
			loops["pages_loop"] = -10.0
		elif hunter != "pippin":
			loops["breath_loop"] = -6.0
	if sim.shutting_down:
		loops["transmitter_loop"] = -13.0
	return loops


func advance(delta: float) -> void:
	Sfx.hold(paused or memo_text != "")
	if not paused and memo_text == "":
		_camcorder.advance(delta)
		if _end_time >= 0.0:
			_end_time -= delta
			if _end_time < 0.0:
				finished.emit(_survived)
				return
		var before := intro
		intro += delta
		if before < LIT_SEC and lights_out():
			say("[clunk]  The power is out.  Press F for your flashlight.")
		_blink = maxf(_blink - delta, 0.0)
		_caption_time = maxf(_caption_time - delta, 0.0)
		if lights_out():
			var x := _aim.x / VIEW.x
			if not sim.hidden:
				pan = clampf(pan + (-1.0 if x < 0.15 else (1.0 if x > 0.85 else 0.0)) * 1.8 * Settings.sensitivity * delta,
						-1.0, 1.0)
			_look()
			sim.tick(delta)
			_play_changes()
		Sfx.ambience(ambience())
	queue_redraw()


## Tells the rules whether the hunter is on screen and in the beam.
func _look() -> void:
	var target := _hunter_rect()
	sim.facing = target.size.x > 0.0 and Rect2(Vector2.ZERO, VIEW).grow(-40).intersects(target)
	var nearest := _aim.clamp(target.position, target.end)
	sim.beam = sim.facing and nearest.distance_to(_aim) < BEAM_RADIUS * VIEW.y * 0.35


func _hunter_rect() -> Rect2:
	return _screen_rect(spots[sim.room]["hunter"]) if sim.hunter_here() != "" else Rect2()


func _scroll() -> float:
	return (pan + 1.0) * 0.5 * (WORLD_W - VIEW.x)


func _screen_rect(r: Array) -> Rect2:
	return Rect2(r[0] - _scroll(), r[1], r[2], r[3])


## A picture standing at a floor point: [x, y, pixels per metre].
func _sprite_rect(at: Array, kind: String) -> Rect2:
	var side: float = SPRITE_SPAN.get(kind, 0.6) * at[2]
	return Rect2(at[0] - _scroll() - side * 0.5, at[1] - side * 0.97, side, side)


# --- Input ------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	if memo_text != "":
		memo_text = ""
		return
	match event.keycode:
		KEY_ESCAPE:
			if not paused:
				pause()
		KEY_F:
			if lights_out() and not paused and not sim.hidden:
				sim.toggle_light()
		KEY_E:
			if lights_out() and not paused:
				sim.toggle_hide()


func _gui_input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
		return
	if not event.pressed:
		sim.holding = false
		return
	if memo_text != "":
		memo_text = ""
		return
	if paused or not lights_out() or sim.over:
		return
	for button: Array in _buttons:
		if button[0].has_point(event.position):
			button[1].call()
			return
	if sim.hidden:
		sim.holding = true
		return
	if sim.busy() or not sim.light_on:
		return
	var at := _camcorder.through(event.position)
	for id: String in sim.items:
		var item: Dictionary = sim.items[id]
		if item["room"] == sim.room and _item_click(item).has_point(at):
			sim.pick(id)
			return
	if sim.memo_room == sim.room and _memo_rect().grow(12).has_point(at):
		sim.read_memo()


func _item_click(item: Dictionary) -> Rect2:
	var at: Array = spots[sim.room]["items"][item["slot"]]
	return Rect2(at[0] - _scroll() - 48, at[1] - 70, 96, 84)


func _memo_rect() -> Rect2:
	var at: Array = spots[sim.room]["memo"]
	return Rect2(at[0] - _scroll() - 0.11 * at[2], at[1] - 0.15 * at[2], 0.22 * at[2], 0.3 * at[2])


# --- Drawing ----------------------------------------------------------------

func _texture(path: String) -> Texture2D:
	if not _textures.has(path):
		_textures[path] = load(path)
	return _textures[path]


static func room_path(room: String, hunter: String) -> String:
	return "res://assets/roam/%s_%s.png" % [room, "empty" if hunter == "" else hunter]


static func item_path(kind: String, key := "") -> String:
	return "res://assets/roam/item_%s%s.png" % [kind, "_" + key if kind == "fuse" else ""]


func _draw() -> void:
	_hud.queue_redraw()
	_camcorder.set_glitch(0.0 if _jumpscare.is_empty() else 1.0)
	_torch.visible = lights_out() and _jumpscare.is_empty() and not lit_up()
	if not _jumpscare.is_empty():
		var t := NightConfig.jumpscare_seconds() + 1.3 - _end_time
		var frame := int(t * NightConfig.JUMPSCARE_FPS)
		if frame < _jumpscare.size():
			draw_texture_rect(_jumpscare[frame], Rect2(Vector2.ZERO, VIEW), false)
		else:
			draw_rect(Rect2(Vector2.ZERO, VIEW), Color.BLACK)
		return
	if not lights_out():
		draw_texture_rect(_texture(NightView.booth_path(false, false, false, false)),
				Rect2(-_scroll(), 0, WORLD_W, 720), false)
		return
	var dark := not lit_up() and (sim.moving_to != "" or _blink > 0.0 or sim.hidden or not sim.light_on)
	var power := 0.0 if dark else 1.0
	if sim.battery < 12.0 and randf() < 0.12:
		power *= 0.35
	var effect := _torch.material as ShaderMaterial
	effect.set_shader_parameter("power", power)
	effect.set_shader_parameter("aim", _aim / VIEW)
	if dark:
		draw_rect(Rect2(Vector2.ZERO, VIEW), Color.BLACK)
		return
	var who := sim.hunter_here()
	if who == "barnaby" and sim.barnaby_near:
		who = "barnaby2"
	draw_texture_rect(_texture(room_path(sim.room, who)), Rect2(-_scroll(), 0, WORLD_W, 720), false)
	if sim.memo_room == sim.room:
		draw_rect(_memo_rect(), Color(0.27, 0.24, 0.17))
		for i in 6:
			var r := _memo_rect()
			draw_rect(Rect2(r.position + r.size * Vector2(0.15, 0.15 + i * 0.12), r.size * Vector2(0.65, 0.03)),
					Color(0.07, 0.055, 0.045))
	if who == "" or who == "odette":
		_draw_forms()
	for id: String in sim.items:
		var item: Dictionary = sim.items[id]
		if item["room"] == sim.room:
			draw_texture_rect(_texture(item_path(item["kind"], item["key"])),
					_sprite_rect(spots[sim.room]["items"][item["slot"]], item["kind"]), false)


func _draw_forms() -> void:
	var places: Array = spots[sim.room]["forms"]
	var count: int = ObjectiveData.FORMS.get(sim.room, 0)
	for i in count + int(sim.understudy_here()):
		var kind := "form_blood" if i == count else "form"
		draw_texture_rect(_texture(item_path(kind)), _sprite_rect(places[i], kind), false)


func _text(at: Vector2, text: String, font_size := 20, color := PALE) -> void:
	_hud.draw_string(ThemeDB.fallback_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _centered(y: float, text: String, font_size := 22, color := PALE) -> void:
	_hud.draw_string(ThemeDB.fallback_font, Vector2(0, y), text,
			HORIZONTAL_ALIGNMENT_CENTER, VIEW.x, font_size, color)


func _button(rect: Rect2, label: String, what: Callable, color := PALE) -> void:
	_hud.draw_rect(rect, Color(0.1, 0.1, 0.085, 0.8))
	_hud.draw_rect(rect, Color(color, 0.5), false, 1.5)
	_hud.draw_string(ThemeDB.fallback_font, rect.position + Vector2(0, rect.size.y * 0.5 + 6), label,
			HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, 17, color)
	_buttons.append([rect, what])


func _bar(at: Vector2, label: String, amount: float, color: Color) -> void:
	_text(at + Vector2(0, 11), label, 14)
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130, 12)), Color(0.12, 0.12, 0.1, 0.9))
	_hud.draw_rect(Rect2(at + Vector2(80, 0), Vector2(130 * clampf(amount, 0, 1), 12)), color)


func _draw_hud() -> void:
	_buttons = []
	if not _jumpscare.is_empty():
		return
	if not lights_out():
		_centered(340, "6 AM", 64, GOLD)
		return
	if lit_up():
		_centered(330, "The lights are back on.", 40, GOLD)
		_centered(376, "Out of time.", 24)
		return
	if sim.over:
		_hud.draw_rect(Rect2(Vector2.ZERO, VIEW), Color.BLACK)
		_centered(360, "Done.", 44, GOLD)
		return
	var job := ObjectiveData.job(sim.number)
	_text(Vector2(64, 64), job["title"], 26, GOLD)
	if sim.time_left() >= 0.0:
		var left := ceili(sim.time_left())
		_text(Vector2(330, 64), "Lights on in %d:%02d" % [left / 60, left % 60], 22,
				Color(0.9, 0.3, 0.2) if left <= 60 else PALE)
	_text(Vector2(64, 92), sim.progress_text(), 18)
	_text(Vector2(966, 64), ObjectiveData.NAMES[sim.room if sim.moving_to == "" else sim.moving_to], 24)
	if sim.forms_in_play() and ObjectiveData.FORMS.has(sim.room):
		_text(Vector2(966, 92), "Room tag: %d costume form%s" % [ObjectiveData.FORMS[sim.room],
				"" if ObjectiveData.FORMS[sim.room] == 1 else "s"], 18)
	_bar(Vector2(64, 110), "Battery", sim.battery / 100.0, Color(0.75, 0.65, 0.3))
	_bar(Vector2(64, 130), "Noise", sim.noise, Color(0.7, 0.25, 0.12))
	if sim.hidden:
		_bar(Vector2(64, 150), "Breath", sim.breath / ObjectiveSim.BREATH_SEC, Color(0.35, 0.55, 0.65))
	if intro < LIT_SEC + BRIEF_SEC:
		_centered(190, job["brief"], 22)
		_centered(222, job["tip"], 18, GOLD)
		_centered(252, "F flashlight    Hold Shift and click a door to creep    E hide    Esc pause", 16)
	if sim.pippin_count >= 0.0:
		_centered(130, "Pippin is counting: %d" % (10 - int(sim.pippin_count)), 26, GOLD)
	var hunter := sim.hunter_here()
	if sim.hidden:
		_centered(340, "You are hiding %s." % ObjectiveData.HIDES[sim.room], 22)
		if hunter != "" and hunter != "odette":
			_centered(380, BREATH_HINT, 22, Color(0.85, 0.3, 0.2))
	elif hunter != "" and not sim.light_on:
		_centered(380, "SOMETHING IS HERE.", 24, Color(0.85, 0.3, 0.2))
	if sim.moving_to != "":
		_centered(360, "...", 40)
	elif not paused and memo_text == "":
		_draw_choices()
	if sim.shutting_down:
		_centered(300, "Shutting down: %d%%" % int(sim.shutdown / ObjectiveSim.SHUTDOWN_SEC * 100), 26, GOLD)
	if _caption_time > 0.0 and Settings.shows(caption):
		_centered(574, caption, 22, Color(0.92, 0.9, 0.78))
	if memo_text != "":
		_hud.draw_rect(Rect2(290, 190, 700, 300), Color(0.6, 0.55, 0.4))
		_hud.draw_multiline_string(ThemeDB.fallback_font, Vector2(330, 250), memo_text,
				HORIZONTAL_ALIGNMENT_LEFT, 620, 22, -1, Color(0.12, 0.09, 0.07))
		_hud.draw_string(ThemeDB.fallback_font, Vector2(330, 465), "Click to put it away",
				HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.3, 0.25, 0.18))


func _draw_choices() -> void:
	if sim.hidden:
		_button(Rect2(530, 640, 220, 40), "Come out  [E]", sim.toggle_hide, GOLD)
		return
	var ways: Array = ObjectiveData.LINKS[sim.room]
	var wide := 190.0
	var x := VIEW.x * 0.5 - (ways.size() * (wide + 10) - 10) * 0.5
	for to: String in ways:
		_button(Rect2(x, 642, wide, 38), ObjectiveData.NAMES[to],
				func() -> void: sim.move(to, Input.is_key_pressed(KEY_SHIFT)))
		x += wide + 10
	var y := 594.0
	for action: Array in sim.actions():
		_button(Rect2(960, y, 260, 38), action[1], sim.act.bind(action[0]), GOLD)
		y -= 46
	if sim.can_hide():
		_button(Rect2(64, 594, 260, 38), "Hide %s  [E]" % ObjectiveData.HIDES[sim.room], sim.toggle_hide)
