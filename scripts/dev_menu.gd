class_name DevMenu
extends CanvasLayer
## F1 in a day shift: a panel of switches for the alley's look and its figures, instead of a key for each.
## Dev only (never saved, never in the player's way): the day shift calls the dev_* functions below, this only draws the controls.
## Built here in code because it is a throwaway tool; it has no scene.

const WHO := {"B": "Barnaby", "S": "Sally", "R": "Ricky", "H": "Hank"}
const HOME := "home (as the day has them)"

var day: BarnDay


static func attach(to: BarnDay) -> DevMenu:
	var menu := DevMenu.new()
	menu.day = to
	menu.layer = 100
	menu.visible = false
	to.add_child(menu)
	return menu


## Rebuilt each time it opens, so it shows what the day shift is really doing.
func open() -> void:
	for child in get_children():
		child.queue_free()
	_build()
	visible = true


func close() -> void:
	visible = false


func _build() -> void:
	var panel := PanelContainer.new()
	panel.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	panel.custom_minimum_size.x = 380
	panel.offset_left = -390
	panel.offset_right = -10
	panel.offset_top = 10
	panel.offset_bottom = -10
	add_child(panel)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	var box := VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(box)
	_heading(box, "Dev menu (F1 or Esc closes)")

	_heading(box, "Look")
	var look := OptionButton.new()
	for level: int in AlleyLights.LOOK_CYCLE:
		look.add_item(AlleyLights.LOOK_TESTS[level][0] if level != 0 else "Off: the original lighting", level)
	look.select(maxi(AlleyLights.LOOK_CYCLE.find(Settings.look_test), 0))
	look.item_selected.connect(func(i: int) -> void: day.dev_look(look.get_item_id(i)))
	box.add_child(look)
	box.add_child(_check("Normal maps", Settings.normal_test, day.dev_normals))
	box.add_child(_check("Lamps (off is the old flat light)", day.world.lit, day.dev_lights))

	_heading(box, "Rooms lit")
	for room: String in AlleyLights.ROOMS:
		box.add_child(_check(room.capitalize(), day.dev_room_lit(room), day.dev_room.bind(room)))

	_heading(box, "Animatronics")
	box.add_child(_check("Every figure at every stop, with tags", day.dev_figures_all, day.dev_all_figures))
	for who: String in WHO:
		var row := HBoxContainer.new()
		var label := Label.new()
		label.text = WHO[who]
		label.custom_minimum_size.x = 80
		row.add_child(label)
		var pick := OptionButton.new()
		pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pick.add_item(HOME)
		var spots: Array[String] = []
		for entry: Array in day.world.fig_groups:
			if entry[1] == who:
				spots.append(entry[2])
				pick.add_item(entry[2])
		pick.select(day.dev_figure_at.get(who, 0))
		pick.item_selected.connect(func(i: int) -> void: day.dev_figure(who, "" if i == 0 else spots[i - 1], i))
		row.add_child(pick)
		box.add_child(row)

	_heading(box, "Moth")
	var moth := OptionButton.new()
	moth.add_item("Away")
	for x: float in BarnDay.MOTH_STOPS:
		moth.add_item("Hallway, x %d" % int(x))
	moth.select(day.dev_moth_at)
	moth.item_selected.connect(day.dev_moth)
	box.add_child(moth)


func _heading(box: Control, text: String) -> void:
	var label := Label.new()
	label.text = text
	label.add_theme_color_override("font_color", Color(1.0, 0.92, 0.6))
	label.add_theme_constant_override("line_spacing", 6)
	box.add_child(HSeparator.new())
	box.add_child(label)


func _check(text: String, on: bool, handler: Callable) -> CheckBox:
	var check := CheckBox.new()
	check.text = text
	check.button_pressed = on
	check.toggled.connect(handler)
	return check
