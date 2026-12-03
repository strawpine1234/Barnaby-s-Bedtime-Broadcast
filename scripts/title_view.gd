class_name TitleView
extends Control
## The title screen: sitting on the studio floor in front of an old television.
## The books either side of it are the settings and fullscreen buttons.

signal night_chosen(night: int)
signal objective_chosen(number: int)
signal volume_pressed
signal fullscreen_pressed
signal quit_pressed

const VIEW := Vector2(1280, 720)
const TUBE := Vector2(640, 480) ## The picture on the television, before it is bent.
const BULGE := 0.14 ## Same as in crt.gdshader.
const WARM_UP := 1.6
const START := Rect2(184, 358, 272, 96)
const INK := Color(0.04, 0.05, 0.11)
const CREAM := Color(1.0, 0.94, 0.76)
const GOLD := Color(0.98, 0.8, 0.42)

static var _warm := false ## It stays on once the player has seen it come on.

var page := "title" ## "title", "nights" or "settings".
var buttons := [] ## On the television: {"id", "rect", "text"}.
var clock := 0.0

var _save := {}
var _spots := {}
var _hover := ""
var _glow := 0.0
var _retuning := 0.0
var _visitor := false
var _visit_at := 0.0
var _rng := RandomNumberGenerator.new()
var _art := {}
var _tube := SubViewport.new()
var _page_layer := Control.new()
var _screen := TextureRect.new()
var _camcorder := CamcorderLayer.new()
var _effect := ShaderMaterial.new()
var _font := SystemFont.new()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_rng.randomize()
	_visit_at = _rng.randf_range(14.0, 30.0)
	_font.font_names = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial"]
	_font.font_weight = 700
	for file: String in ["dark", "lit", "host", "title", "start"]:
		_art[file] = load("res://assets/title/%s.png" % file)
	var read: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/title/spots.json"))
	for spot: String in read:
		var points := PackedVector2Array()
		for p: Array in read[spot]:
			points.append(Vector2(p[0], p[1]))
		_spots[spot] = points
	_tube.size = Vector2i(TUBE)
	_tube.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_tube.disable_3d = true
	add_child(_tube)
	_page_layer.size = TUBE
	_page_layer.draw.connect(_draw_page)
	_tube.add_child(_page_layer)
	_effect.shader = preload("res://shaders/crt.gdshader")
	_effect.set_shader_parameter("bulge", BULGE)
	var tube_rect := screen_rect()
	_screen.texture = _tube.get_texture()
	_screen.material = _effect
	_screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_screen.position = tube_rect.position
	_screen.size = tube_rect.size
	_screen.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_screen)
	add_child(_camcorder)
	if _warm:
		clock = WARM_UP
	else:
		Sfx.play("monitor_up", 0.0, -3.0)
	_warm = true
	refresh()


func screen_rect() -> Rect2:
	var points: PackedVector2Array = _spots["screen"]
	return Rect2(points[0], points[2] - points[0])


## Show the settings and unlocked nights as they are now saved.
func refresh() -> void:
	_save = SaveData.load_all()
	open(page)


func open(to: String) -> void:
	page = to
	buttons = []
	match page:
		"title":
			buttons = [{"id": "start", "rect": START, "text": ""}]
		"nights":
			if _save["pending"] > 0:
				_add("objective", Rect2(60, 92, 520, 62), "Continue")
			for night in range(1, int(_save["unlocked"]) + 1):
				var i := night - 1
				_add("night %d" % night, Rect2(60 + i % 2 * 270, 170 + i / 2 * 72, 250, 60), "Night %d" % night)
			_add("back", Rect2(220, 396, 200, 58), "Back")
		"settings":
			_add("volume", Rect2(120, 130, 400, 66), "Volume: %d%%" % _save["volume"])
			_add("quit", Rect2(120, 214, 400, 66), "Quit game")
			_add("back", Rect2(220, 396, 200, 58), "Back")
	_page_layer.queue_redraw()


func _add(id: String, rect: Rect2, text: String) -> void:
	buttons.append({"id": id, "rect": rect, "text": text})


## What is under a point on the window: a button's id, "settings", "fullscreen" or "".
func spot_at(at: Vector2) -> String:
	var p := _camcorder.through(at)
	var rect := screen_rect()
	if rect.has_point(p):
		# The same bend as the shader.
		var c := (p - rect.position) / rect.size - Vector2(0.5, 0.5)
		var uv := Vector2(0.5, 0.5) + c * (1.0 + BULGE * c.dot(c)) / (1.0 + BULGE * 0.25)
		for button: Dictionary in buttons:
			if button["rect"].has_point(uv * TUBE):
				return button["id"]
		return ""
	for book: String in ["settings", "fullscreen"]:
		if Geometry2D.is_point_in_polygon(p, _spots[book + "_book"]):
			return book
	return ""


func press(id: String) -> void:
	if id == "" or clock < WARM_UP * 0.5:
		return
	Sfx.play("click")
	match id:
		"start":
			if _save["unlocked"] == 1 and _save["pending"] == 0:
				night_chosen.emit(1)
			else:
				_retune("nights")
		"settings":
			_retune("title" if page == "settings" else "settings")
		"fullscreen":
			fullscreen_pressed.emit()
		"volume":
			volume_pressed.emit()
		"objective":
			objective_chosen.emit(int(_save["pending"]))
		"quit":
			quit_pressed.emit()
		"back":
			_retune("title")
		_:
			night_chosen.emit(int(id.trim_prefix("night ")))


## Changing the page is changing the channel.
func _retune(to: String) -> void:
	_retuning = 0.35
	Sfx.play("cam_switch", 0.0, -8.0)
	open(to)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		press(spot_at(event.position))


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action("ui_accept") and page == "title":
		press("start")
	elif event.is_action("ui_cancel") and page != "title":
		press("back")


func _process(delta: float) -> void:
	clock += delta
	_retuning = maxf(_retuning - delta, 0.0)
	Sfx.mic(true)
	_camcorder.advance(delta)
	var over := spot_at(get_local_mouse_position())
	if over != _hover:
		_hover = over
		_page_layer.queue_redraw()
	mouse_default_cursor_shape = CURSOR_POINTING_HAND if _hover != "" else CURSOR_ARROW

	# Every so often the picture fails, and comes back with somebody standing
	# behind the set. It fails again, and nobody is.
	var since := clock - _visit_at
	var fail := 0.0
	for at: float in [0.0, 1.5]:
		fail = maxf(fail, 1.0 - absf(since - at - 0.2) / 0.2)
	_visitor = since >= 0.2 and since < 1.7
	if since > 2.5:
		_visit_at = clock + _rng.randf_range(20.0, 50.0)
	fail = maxf(fail, _retuning / 0.35 * 0.6)
	_effect.set_shader_parameter("power", clampf(clock / WARM_UP, 0.0, 1.0))
	_effect.set_shader_parameter("fuzz", 1.0 + 3.4 * maxf(fail, 0.0))
	_glow = smoothstep(0.2, 1.0, clock / WARM_UP) * (0.86 + 0.08 * sin(clock * 11.0) * sin(clock * 3.7)
			+ 0.06 * sin(clock * 1.9)) * (1.0 - maxf(fail, 0.0))
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(_art["dark"], Rect2(Vector2.ZERO, VIEW), false)
	draw_texture_rect(_art["host" if _visitor else "lit"], Rect2(Vector2.ZERO, VIEW), false, Color(1, 1, 1, _glow))
	if _hover in ["settings", "fullscreen"]:
		var edge: PackedVector2Array = _spots[_hover].duplicate()
		var soft := PackedVector2Array()
		# Follow the button's rounded ends.
		for i in 4:
			var corner := edge[i]
			var before := corner.lerp(edge[(i + 3) % 4], 0.5 if i % 2 == 0 else 0.15)
			var after := corner.lerp(edge[(i + 1) % 4], 0.15 if i % 2 == 0 else 0.5)
			for k in 9:
				var t := k / 8.0
				soft.append(before.lerp(corner, t).lerp(corner.lerp(after, t), t))
		draw_colored_polygon(soft, Color(GOLD, 0.16))
		soft.append(soft[0])
		draw_polyline(soft, Color(GOLD, 0.95), 4.0, true)


func _draw_page() -> void:
	var paper := _page_layer
	paper.draw_rect(Rect2(Vector2.ZERO, TUBE), Color(0.05, 0.075, 0.15))
	if page == "title":
		paper.draw_texture_rect(_art["title"], Rect2(48, 22, 544, 321), false)
		var grow := 8.0 if _hover == "start" else 0.0
		paper.draw_texture_rect(_art["start"], START.grow(grow), false,
				Color(1.25, 1.2, 1.1) if _hover == "start" else Color.WHITE)
		return
	_write("Tonight's episode" if page == "nights" else "Settings", Rect2(0, 22, TUBE.x, 60), 44, GOLD)
	for button: Dictionary in buttons:
		var lit: bool = button["id"] == _hover
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.82, 0.41, 0.29) if lit else Color(0.5, 0.21, 0.16)
		box.set_corner_radius_all(26)
		box.border_color = INK
		box.set_border_width_all(5)
		paper.draw_style_box(box, button["rect"])
		_write(button["text"], button["rect"], 34, CREAM)


func _write(text: String, rect: Rect2, font_size: int, color: Color) -> void:
	var at := Vector2(rect.position.x, rect.get_center().y + (_font.get_ascent(font_size) - _font.get_descent(font_size)) / 2.0)
	_page_layer.draw_string_outline(_font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, 14, INK)
	_page_layer.draw_string_outline(_font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, 4, color)
	_page_layer.draw_string(_font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, color)
