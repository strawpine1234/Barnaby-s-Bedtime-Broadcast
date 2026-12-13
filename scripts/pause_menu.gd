class_name PauseMenu
extends Control
## Esc in the middle of a night or a job: Resume, Settings or Quit to the title.
## Settings here are the title screen's own (volume, mouse sensitivity, the VHS static,
## subtitles, the two filters) plus fullscreen, saved at once and used at once.
## The screen it pauses adds it as its last child, opens it with show_menu() and
## hears back through resumed; main.gd listens for quit_pressed.
## The frame is in scenes/ui/pause_menu.tscn; the buttons and the sheet of paper are scenes too.

signal resumed
signal quit_pressed

const SCENE_PATH := "res://scenes/ui/pause_menu.tscn"
const BUTTON := preload("res://scenes/ui/pause_button.tscn")
const PAPER := preload("res://scenes/ui/pause_paper.tscn")
const FONT := preload("res://scenes/ui/pause_font.tres")
const HAND := preload("res://scenes/ui/pause_hand_font.tres") ## The handwriting on the sheet.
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

## Looked up on use, not in _ready: the screen wires this menu before it is in the tree.
var _box: VBoxContainer:
	get:
		return $Center/Row/Panel/Box
var _heading: Label:
	get:
		return $Center/Row/Panel/Box/Heading
var _paper: Control: ## Holds the sheet, so it can lie a little askew.
	get:
		return $Center/Row/Paper


## The scene, as the Tape 2 screens make it in code.
static func create() -> PauseMenu:
	return (load(SCENE_PATH) as PackedScene).instantiate()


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
	var hand := HAND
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
	var paper: Panel = PAPER.instantiate() # With its margin line and the tape; the ruled lines go beneath them.
	paper.size = Vector2(wide, tall)
	paper.pivot_offset = paper.size / 2.0
	var y := 76.0 + row
	var at := 0
	while y < tall - 10.0: # Ruled lines.
		var rule := ColorRect.new()
		rule.color = Color(0.45, 0.62, 0.85, 0.45)
		rule.position = Vector2(0, y - 3.0)
		rule.size = Vector2(wide, 1)
		paper.add_child(rule)
		paper.move_child(rule, at)
		at += 1
		y += row
	var margin: ColorRect = paper.get_node("Margin")
	margin.size = Vector2(2, tall)
	for line in words:
		paper.add_child(line)
	_paper.custom_minimum_size = paper.size
	_paper.add_child(paper)


func _open(to: String) -> void:
	page = to
	_paper.visible = to == "main" and not sheet.is_empty()
	buttons = {}
	for child in _box.get_children():
		if child != _heading:
			_box.remove_child(child)
			child.queue_free()
	_box.add_theme_constant_override("separation", 14 if page == "main" else 6) # Seven rows have to fit the screen.
	_heading.text = "Paused" if page == "main" else "Settings"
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
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_color", CREAM)
	_box.add_child(label)
	return label


func _button(id: String, text: String, action: Callable, font_size := 30) -> void:
	var button: Button = BUTTON.instantiate() # 30 point, 54 tall; the switches are smaller.
	button.text = text
	if font_size < 30:
		button.custom_minimum_size = Vector2(0, 44)
		button.add_theme_font_size_override("font_size", font_size)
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
