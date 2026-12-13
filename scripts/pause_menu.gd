class_name PauseMenu
extends Control
## Esc in the middle of a night or a job: Resume, Settings or Quit to the title.
## Settings here are the title screen's own (volume, mouse sensitivity, the VHS static,
## subtitles, the two filters) plus fullscreen, saved at once and used at once.
## The screen it pauses adds it as its last child, opens it with show_menu() and
## hears back through resumed; main.gd listens for quit_pressed.

signal resumed
signal quit_pressed

const INK := Color(0.04, 0.05, 0.11)
const CREAM := Color(1.0, 0.94, 0.76)
const GOLD := Color(0.98, 0.8, 0.42)
const SLIDERS := {
	"volume": [0, 100, 1, "Volume"],
	"sensitivity": [SaveData.SENSITIVITY_MIN, SaveData.SENSITIVITY_MAX, 5, "Mouse sensitivity"],
	"vhs_static": [0, SaveData.VHS_STATIC_MAX, 5, "VHS static"],
}
const SWITCHES := {"subtitles": "Call subtitles", "cctv": "CCTV filter", "vhs": "VHS filter",
		"fullscreen": "Fullscreen"}

var save_path := SaveData.DEFAULT_PATH ## The tests give it one of their own.
var page := "main" ## "main" or "settings".
var sheet: Array[String] = [] ## What is written on the paper beside the menu: its heading, then lines.
var buttons := {} ## id -> the Button (or HSlider) for it, on the page shown.

var _font := SystemFont.new()
var _box := VBoxContainer.new()
var _paper := Control.new() ## Holds the sheet, so it can lie a little askew.


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP # Nothing under the menu can be clicked.
	process_mode = PROCESS_MODE_ALWAYS
	_font.font_names = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial"]
	_font.font_weight = 700
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.72)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	shade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(shade)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	center.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(center)
	var panel := PanelContainer.new()
	var back := StyleBoxFlat.new()
	back.bg_color = Color(0.05, 0.075, 0.15, 0.96)
	back.border_color = INK
	back.set_border_width_all(6)
	back.set_corner_radius_all(18)
	back.set_content_margin_all(34)
	panel.add_theme_stylebox_override("panel", back)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 46)
	row.mouse_filter = MOUSE_FILTER_IGNORE
	center.add_child(row)
	row.add_child(panel)
	_paper.mouse_filter = MOUSE_FILTER_IGNORE
	_paper.size_flags_vertical = SIZE_SHRINK_CENTER
	row.add_child(_paper)
	_box.add_theme_constant_override("separation", 14)
	_box.custom_minimum_size = Vector2(440, 0)
	panel.add_child(_box)
	hide()


func show_menu() -> void:
	_write_sheet()
	_open("main")
	show()


## The controls, in someone's handwriting on a sheet of lined paper.
func _write_sheet() -> void:
	for child in _paper.get_children():
		_paper.remove_child(child)
		child.queue_free()
	if sheet.is_empty():
		return
	var hand := SystemFont.new()
	hand.font_names = ["Segoe Print", "Ink Free", "Comic Sans MS"]
	var wide := 420.0
	var row := hand.get_height(17) # One written line, and the gap between the ruled ones.
	var tall := 76.0
	var ink := Color(0.12, 0.14, 0.3)
	var words: Array[Label] = []
	for i in sheet.size():
		var line := Label.new()
		line.text = sheet[i]
		line.add_theme_font_override("font", hand)
		line.add_theme_font_size_override("font_size", 28 if i == 0 else 17)
		line.add_theme_color_override("font_color", ink)
		line.add_theme_constant_override("line_spacing", 0)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.custom_minimum_size = Vector2(wide - 66.0, 0)
		line.position = Vector2(48, 24 if i == 0 else tall)
		line.size = Vector2(wide - 66.0, 0)
		words.append(line)
		if i > 0:
			var high := hand.get_multiline_string_size(sheet[i], HORIZONTAL_ALIGNMENT_LEFT, wide - 66.0, 17).y
			tall += row * maxi(roundi(high / row), 1)
	tall += 30.0
	var paper := Panel.new()
	var look := StyleBoxFlat.new()
	look.bg_color = Color(0.95, 0.92, 0.82)
	look.shadow_color = Color(0, 0, 0, 0.5)
	look.shadow_size = 14
	look.shadow_offset = Vector2(5, 8)
	paper.add_theme_stylebox_override("panel", look)
	paper.size = Vector2(wide, tall)
	paper.pivot_offset = paper.size / 2.0
	paper.rotation = deg_to_rad(1.8)
	paper.mouse_filter = MOUSE_FILTER_IGNORE
	var y := 76.0 + row
	while y < tall - 10.0: # Ruled lines.
		var rule := ColorRect.new()
		rule.color = Color(0.45, 0.62, 0.85, 0.45)
		rule.position = Vector2(0, y - 3.0)
		rule.size = Vector2(wide, 1)
		paper.add_child(rule)
		y += row
	var margin := ColorRect.new()
	margin.color = Color(0.85, 0.3, 0.3, 0.6)
	margin.position = Vector2(36, 0)
	margin.size = Vector2(2, tall)
	paper.add_child(margin)
	var tape := ColorRect.new()
	tape.color = Color(0.82, 0.74, 0.5, 0.7)
	tape.position = Vector2(wide / 2.0 - 48.0, -12)
	tape.size = Vector2(96, 26)
	paper.add_child(tape)
	for line in words:
		paper.add_child(line)
	_paper.custom_minimum_size = paper.size
	_paper.add_child(paper)


func _open(to: String) -> void:
	page = to
	_paper.visible = to == "main" and not sheet.is_empty()
	buttons = {}
	for child in _box.get_children():
		_box.remove_child(child)
		child.queue_free()
	_box.add_theme_constant_override("separation", 14 if page == "main" else 6) # Seven rows have to fit the screen.
	var heading := Label.new()
	heading.text = "Paused" if page == "main" else "Settings"
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	heading.add_theme_font_override("font", _font)
	heading.add_theme_font_size_override("font_size", 44)
	heading.add_theme_color_override("font_color", GOLD)
	heading.add_theme_color_override("font_outline_color", INK)
	heading.add_theme_constant_override("outline_size", 12)
	_box.add_child(heading)
	if page == "main":
		_button("resume", "Resume", press.bind("resume"))
		_button("settings", "Settings", press.bind("settings"))
		_button("quit", "Quit to title", press.bind("quit"))
		buttons["resume"].grab_focus.call_deferred()
		return
	var save := SaveData.load_all(save_path)
	for key: String in SLIDERS:
		var range_: Array = SLIDERS[key]
		var label := _label("%s  %d%%" % [range_[3], save[key]])
		var slider := HSlider.new()
		slider.min_value = range_[0]
		slider.max_value = range_[1]
		slider.step = range_[2]
		slider.value = save[key]
		slider.custom_minimum_size = Vector2(0, 28)
		slider.value_changed.connect(func(value: float) -> void:
			label.text = "%s  %d%%" % [range_[3], int(value)]
			set_option(key, int(value)))
		_box.add_child(slider)
		buttons[key] = slider
	for key: String in SWITCHES:
		_button(key, "%s: %s" % [SWITCHES[key], "On" if save[key] else "Off"], press.bind(key), 24)
	_button("back", "Back", press.bind("back"))
	buttons["back"].grab_focus.call_deferred()


func _label(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_override("font", _font)
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_color", CREAM)
	_box.add_child(label)
	return label


func _button(id: String, text: String, action: Callable, font_size := 30) -> void:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(0, 54 if font_size >= 30 else 44)
	button.add_theme_font_override("font", _font)
	button.add_theme_font_size_override("font_size", font_size)
	button.add_theme_color_override("font_outline_color", INK)
	button.add_theme_constant_override("outline_size", 10)
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		button.add_theme_color_override(state, CREAM)
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var look := StyleBoxFlat.new()
		look.bg_color = Color(0.82, 0.41, 0.29) if state in ["hover", "pressed"] else Color(0.5, 0.21, 0.16)
		look.border_color = GOLD if state == "focus" else INK
		look.set_border_width_all(5)
		look.set_corner_radius_all(24)
		look.draw_center = state != "focus" # The focus box is drawn over the others.
		button.add_theme_stylebox_override(state, look)
	button.pressed.connect(action)
	_box.add_child(button)
	buttons[id] = button


func press(id: String) -> void:
	Sfx.play("click")
	match id:
		"resume":
			hide()
			resumed.emit()
		"settings":
			_open("settings")
		"back":
			_open("main")
		"quit":
			hide()
			quit_pressed.emit()
		"fullscreen":
			var on: bool = not SaveData.load_all(save_path)["fullscreen"]
			SaveData.set_fullscreen(on, save_path)
			if DisplayServer.get_name() != "headless":
				get_window().mode = Window.MODE_FULLSCREEN if on else Window.MODE_WINDOWED
				Settings.free_mouse()
			_open("settings")
		_:
			set_option(id, not SaveData.load_all(save_path)[id])
			_open("settings")
	if page == "settings" and buttons.has(id):
		buttons[id].grab_focus.call_deferred()


## Saved, and used from now on: the game reads Settings every frame.
func set_option(key: String, value: Variant) -> void:
	SaveData.set_option(key, value, save_path)
	var save := SaveData.load_all(save_path)
	Settings.use(save)
	Sfx.set_volume(save["volume"])


## Esc goes back a page, or out of the menu. The menu sees it before the screen under it.
func _unhandled_input(event: InputEvent) -> void:
	if visible and event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		press("back" if page == "settings" else "resume")
