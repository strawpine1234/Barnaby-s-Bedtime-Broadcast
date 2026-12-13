extends SceneTree
## godot --headless --path . -s tests/dev_menu_test.gd
## The F1 dev menu's switches in a day shift: look, rooms, figures, moth. Needs no window.
var failures := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		print("FAIL: " + what)


func _init() -> void:
	var day := BarnDay.create()
	day.start(5)
	root.add_child(day)
	await process_frame
	var menu: DevMenu = day._dev_menu
	check(not menu.visible, "menu starts closed")
	var f1 := InputEventKey.new()
	f1.physical_keycode = KEY_F1
	f1.pressed = true
	day._input(f1)
	check(menu.visible and not day.playing(), "F1 opens the menu and stops play")
	check(menu.find_children("*", "CheckBox", true, false).size() >= 11, "menu has its switches")
	day.dev_look(0)
	check(Settings.look_test == 0, "look off")
	day.dev_look(16)
	check(Settings.look_test == 16, "look P")
	day.dev_room(false, "office")
	check(not day.dev_room_lit("office") and not "office" in day.world.day_rooms, "office out")
	day.dev_room(true, "kitchen")
	check(day.dev_room_lit("kitchen"), "kitchen lit")
	for room: String in AlleyLights.ROOMS:
		day.dev_room(true, room)
	check(day.world.day_rooms.is_empty(), "all rooms on means nothing held back")
	for room: String in AlleyLights.ROOMS:
		day.dev_room(false, room)
	check(not day.world.day_rooms.is_empty() and not day.dev_room_lit("lanes"), "no room lit")
	day.dev_figure("H", "H3", 4)
	var shown := 0
	for entry: Array in day.world.fig_groups:
		if entry[1] == "H" and entry[0].visible:
			shown += 1
			check(entry[2] == "H3", "Hank shows only at H3")
	check(shown == 1, "Hank at one stop")
	day.dev_figure("H", "", 0)
	check(day.world.fig_groups.any(func(e: Array) -> bool: return e[2] == "KENNEL" and e[0].visible), "Hank home")
	day.dev_all_figures(true)
	check(day.world.fig_groups.all(func(e: Array) -> bool: return e[0].visible), "all figures shown")
	day.dev_all_figures(false)
	day.dev_moth(2)
	check(day._moth != null and day.dev_moth_at == 2, "moth at stop 2")
	day.dev_moth(0)
	check(day._moth == null, "moth away")
	day._input(f1)
	check(not menu.visible and day.playing(), "F1 closes the menu")
	print("dev menu: %d failures" % failures)
	quit()
