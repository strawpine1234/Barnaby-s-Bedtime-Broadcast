class_name LoadingScreen
extends Control
## The screen between a menu and a shift: a "PLEASE STAND BY" test card in the manner of the old Fallout loading screen. An olive
## CRT picture, concentric rings and a fan drawn in code, scanlines, grain and a slow flicker, a line of advice and a thin bar
## along the bottom. The bar follows the real load of the scenes it is given (fetched on a thread, so the card keeps flickering);
## it never fills faster than MIN_TIME, so the screen is never just a flash. Then `done` fires and the caller builds the real screen.

signal done

const MIN_TIME := 2.4
const HOLD := 0.3 ## At full, before handing over.
const TIP_EVERY := 6.0
const FONT := preload("res://scenes/barn/hud_font.tres")
const CENTRE := Vector2(640.0, 330.0)
const INK := Color(0.1, 0.12, 0.06)
const LINE := Color(0.14, 0.17, 0.09, 0.8)
const LIGHT := Color(0.82, 0.88, 0.62)

const BARN_TIPS: Array[String] = [
	"Sally only moves when nobody is watching her. Keep the camera on her and she stays put.",
	"If something is standing in the hall, shut the door. Doors do not care how long you were on shift.",
	"The blue bar is how much running you have left. The orange one is your flashlight. That is all you get.",
	"Check the sticky note beside the front doors before you clock in. Will leaves one for every shift.",
	"Barnaby loves birthday parties. Barnaby loves them a little too much.",
	"Finish your day shift job first. The night shift does not begin until the floor is ready.",
	"Rental shoes go back on the shelf. Please do not wear them in the arcade.",
	"Please do not feed the animatronics. They have been fed.",
	"The cameras only help if you are looking at the right one.",
	"A flashlight is a tool, not a toy. Aim it with purpose.",
	"The Bowling Barn is a family establishment. Wipe your feet.",
	"The prize counter is for customers. The prize counter is always for customers.",
]

const TAPE2_TIPS: Array[String] = [
	"Keep an eye on the power meter. Everything on the desk runs off it.",
	"The hosts only go home when it is bedtime. It is never bedtime when you want it to be.",
	"Memos are worth reading, even the ones nobody signed.",
	"If you can hear the broadcast, the broadcast can hear you.",
	"Lock the door behind you. Then check that you did.",
]

## Headless runs (the test suites) skip the screen so a click leads straight to the next one; a test of the screen itself sets this.
static var show_when_headless := false

var paths: PackedStringArray = []
var tips: Array[String] = BARN_TIPS
var _elapsed := 0.0
var _shown := 0.0
var _finished := false
var _card: Control
var _tip: Label
var _tip_clock := 0.0
var _tip_order: Array[int] = []
var _title_font: SystemFont
var _noise := RandomNumberGenerator.new()


static func create(scene_paths: Array, tip_list: Array[String] = BARN_TIPS) -> LoadingScreen:
	var screen := LoadingScreen.new()
	screen.paths = PackedStringArray(scene_paths)
	screen.tips = tip_list
	return screen


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	for path in paths:
		ResourceLoader.load_threaded_request(path, "", true)
	_title_font = SystemFont.new()
	_title_font.font_names = PackedStringArray(["Arial Black", "Impact", "Arial"])
	_title_font.font_weight = 900
	var tube := _picture()
	add_child(tube)
	tube.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_card = Control.new()
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.draw.connect(_draw_card)
	add_child(_card)
	_card.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tip = Label.new()
	_tip.position = Vector2(240.0, 590.0)
	_tip.size = Vector2(800.0, 70.0)
	_tip.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_tip.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tip.add_theme_font_override("font", FONT)
	_tip.add_theme_font_size_override("font_size", 20)
	_tip.add_theme_color_override("font_color", LIGHT)
	_tip.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	_tip.add_theme_constant_override("shadow_offset_x", 2)
	_tip.add_theme_constant_override("shadow_offset_y", 2)
	add_child(_tip)
	_tip_order.assign(range(tips.size()))
	_tip_order.shuffle()
	_next_tip()
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.4)


func _process(delta: float) -> void:
	_elapsed += delta
	_tip_clock += delta
	if _tip_clock >= TIP_EVERY:
		_next_tip()
	var real := _progress()
	_shown = move_toward(_shown, minf(real, _elapsed / MIN_TIME), delta * 1.5)
	_card.queue_redraw()
	if not _finished and real >= 1.0 and _shown >= 0.999:
		_finished = true
		await get_tree().create_timer(HOLD).timeout
		done.emit()


func _next_tip() -> void:
	_tip_clock = 0.0
	if tips.is_empty():
		return
	_tip.text = tips[_tip_order.pop_front()]
	if _tip_order.is_empty():
		_tip_order.assign(range(tips.size()))
		_tip_order.shuffle()


## 0..1 across every scene being fetched; a scene that failed or was never asked for counts as done (the caller loads it plainly).
func _progress() -> float:
	if paths.is_empty():
		return 1.0
	var total := 0.0
	for path in paths:
		var amount := []
		var status := ResourceLoader.load_threaded_get_status(path, amount)
		if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			total += float(amount[0]) if not amount.is_empty() else 0.0
		else:
			total += 1.0
	return total / paths.size()


## The picture tube: olive in the middle, nearly black at the corners.
func _picture() -> TextureRect:
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(0.6, 0.64, 0.42), Color(0.34, 0.38, 0.22), Color(0.07, 0.09, 0.04)])
	fade.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	var texture := GradientTexture2D.new()
	texture.gradient = fade
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.46)
	texture.fill_to = Vector2(1.05, 0.46)
	texture.width = 512
	texture.height = 288
	var tube := TextureRect.new()
	tube.texture = texture
	tube.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tube.stretch_mode = TextureRect.STRETCH_SCALE
	tube.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return tube


func _draw_card() -> void:
	var t := _elapsed
	_noise.seed = int(t * 24.0) # The grain moves 24 times a second.
	var tear := _noise.randf() < 0.06 # An occasional sideways hiccup.
	var jitter := _noise.randf_range(-5.0, 5.0) if tear else 0.0
	_card.draw_set_transform(Vector2(jitter, 0.0))
	_grid()
	_rings()
	_fan()
	_ticks()
	_base_marks()
	var wide := _title_font.get_string_size("PLEASE STAND BY", HORIZONTAL_ALIGNMENT_LEFT, -1, 70).x
	var at := Vector2(CENTRE.x - wide / 2.0, CENTRE.y + 24.0)
	_card.draw_string_outline(_title_font, at, "PLEASE STAND BY", HORIZONTAL_ALIGNMENT_LEFT, -1, 70, 8, Color(0.62, 0.66, 0.44, 0.9))
	_card.draw_string(_title_font, at, "PLEASE STAND BY", HORIZONTAL_ALIGNMENT_LEFT, -1, 70, INK)
	_card.draw_set_transform(Vector2.ZERO)
	# The bar, a hairline along the bottom.
	_card.draw_rect(Rect2(440.0, 676.0, 400.0, 3.0), Color(0.0, 0.0, 0.0, 0.35))
	_card.draw_rect(Rect2(440.0, 676.0, 400.0 * _shown, 3.0), LIGHT)
	_card.draw_string(FONT, Vector2(440.0, 668.0), "LOADING", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, LIGHT.darkened(0.25))
	_screen_effects(t)


func _grid() -> void:
	for x in range(40, 1280, 80):
		_card.draw_line(Vector2(x, 0.0), Vector2(x, 720.0), Color(LINE, 0.12), 1.0)
	for y in range(10, 720, 80):
		_card.draw_line(Vector2(0.0, y), Vector2(1280.0, y), Color(LINE, 0.12), 1.0)


func _rings() -> void:
	_card.draw_arc(CENTRE, 262.0, 0.0, TAU, 120, LINE, 7.0, true)
	_card.draw_arc(CENTRE, 238.0, 0.0, TAU, 120, LINE, 2.0, true)
	_card.draw_arc(CENTRE, 176.0, 0.0, TAU, 96, LINE, 2.0, true)
	_card.draw_arc(CENTRE, 74.0, 0.0, TAU, 64, LINE, 2.0, true)
	for side in [-1.0, 1.0]: # The two smaller circles either side.
		var c := CENTRE + Vector2(side * 450.0, 0.0)
		_card.draw_arc(c, 124.0, 0.0, TAU, 80, LINE, 3.0, true)
		_card.draw_arc(c, 98.0, 0.0, TAU, 64, Color(LINE, 0.55), 2.0, true)
		_card.draw_line(c + Vector2(-124.0, 0.0), c + Vector2(124.0, 0.0), Color(LINE, 0.6), 2.0)
		_card.draw_line(c + Vector2(0.0, -124.0), c + Vector2(0.0, 124.0), Color(LINE, 0.6), 2.0)
	_card.draw_line(CENTRE + Vector2(-560.0, 0.0), CENTRE + Vector2(560.0, 0.0), Color(LINE, 0.7), 2.0)
	_card.draw_line(CENTRE + Vector2(0.0, -300.0), CENTRE + Vector2(0.0, 300.0), Color(LINE, 0.7), 2.0)


## The fan: thin wedges, alternating long and short, round the middle.
func _fan() -> void:
	for k in 36:
		var angle := TAU * k / 36.0 + 0.05
		var reach := 174.0 if k % 2 == 0 else 120.0
		var spread := 0.05
		var points := PackedVector2Array([CENTRE + Vector2.from_angle(angle - spread) * 76.0, CENTRE + Vector2.from_angle(angle - spread * 0.5) * reach,
				CENTRE + Vector2.from_angle(angle + spread * 0.5) * reach, CENTRE + Vector2.from_angle(angle + spread) * 76.0])
		_card.draw_colored_polygon(points, Color(LINE, 0.34))


## Marks round the big ring: short every 6 degrees, long every 30.
func _ticks() -> void:
	for k in 60:
		var angle := TAU * k / 60.0
		var long := k % 5 == 0
		var from := CENTRE + Vector2.from_angle(angle) * (262.0 - (22.0 if long else 11.0))
		_card.draw_line(from, CENTRE + Vector2.from_angle(angle) * 262.0, LINE, 2.0 if long else 1.0)
	for k in range(-9, 10): # And a scale along the crossbar.
		var h := 12.0 if k % 5 == 0 else 6.0
		_card.draw_line(CENTRE + Vector2(k * 24.0, -h), CENTRE + Vector2(k * 24.0, h), Color(LINE, 0.8), 1.0)


## A little stepped wedge under the ring, like the pattern's foot.
func _base_marks() -> void:
	var y := CENTRE.y + 292.0
	for k in 5:
		var half := 64.0 - k * 12.0
		_card.draw_rect(Rect2(CENTRE.x - half, y + k * 7.0 - 28.0, half * 2.0, 4.0), Color(LINE, 0.7))
	_card.draw_colored_polygon(PackedVector2Array([Vector2(CENTRE.x - 11.0, y - 40.0), Vector2(CENTRE.x + 11.0, y - 40.0), Vector2(CENTRE.x, y - 22.0)]), LINE)


func _screen_effects(t: float) -> void:
	# Scanlines.
	for y in range(0, 720, 3):
		_card.draw_line(Vector2(0.0, y), Vector2(1280.0, y), Color(0, 0, 0, 0.14), 1.0)
	# A slow bright band rolling down the tube.
	var band := fmod(t * 70.0, 900.0) - 120.0
	_card.draw_rect(Rect2(0.0, band, 1280.0, 90.0), Color(1.0, 1.0, 0.8, 0.035))
	# Grain.
	for k in 260:
		var p := Vector2(_noise.randf() * 1280.0, _noise.randf() * 720.0)
		var shade := _noise.randf()
		_card.draw_rect(Rect2(p, Vector2(2.0, 2.0)), Color(shade, shade, shade * 0.8, 0.11))
	# Flicker.
	var flick := 0.04 * sin(t * 37.0) * sin(t * 5.3) + (0.05 if _noise.randf() < 0.03 else 0.0)
	if flick > 0.0:
		_card.draw_rect(Rect2(0.0, 0.0, 1280.0, 720.0), Color(1.0, 1.0, 0.85, flick))
	else:
		_card.draw_rect(Rect2(0.0, 0.0, 1280.0, 720.0), Color(0.0, 0.0, 0.0, -flick))
