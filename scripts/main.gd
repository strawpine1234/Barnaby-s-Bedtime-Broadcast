extends Control
## Switches between the title, a night and the result screens.

const MUSIC := {"music_loop": -14.0}
const TITLE_LOOPS := {"music_loop": -12.0, "static_loop": -24.0, "mic_loop": -22.0}
const NO_TAPE_LOOPS := {"static_loop": -18.0, "mic_loop": -22.0}

var _screen: Control
var _menu_loops := {}


func _ready() -> void:
	var save := SaveData.load_all()
	Sfx.set_volume(save["volume"])
	Settings.use(save)
	if save["fullscreen"]:
		_set_window(true)
	show_title()


func _process(_delta: float) -> void:
	# The nights and objectives choose their own ambience.
	if not (_screen is NightView or _screen is BarnView or _screen is BarnDay or _screen is ObjectiveView
			or _screen is Objective3D):
		Sfx.ambience(_menu_loops)


func _swap(next: Control) -> void:
	Sfx.quiet()
	Sfx.mic(false) # Nights and objectives turn it on themselves.
	if _screen != null:
		_screen.queue_free()
	_screen = next
	add_child(next)
	_free_mouse()


func _menu(heading: String, buttons: Array, story := "", loops := MUSIC) -> void:
	_menu_loops = loops
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	center.add_child(box)
	var label := Label.new()
	label.text = heading
	label.add_theme_font_size_override("font_size", 44)
	label.add_theme_color_override("font_color", Color(0.75, 0.66, 0.38))
	box.add_child(label)
	if story != "":
		var text := Label.new()
		text.text = story
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.custom_minimum_size = Vector2(760, 0)
		text.add_theme_font_size_override("font_size", 20)
		box.add_child(text)
	for entry: Array in buttons:
		var button := Button.new()
		button.text = entry[0]
		button.pressed.connect(entry[1])
		# After the action, which may change screens and cut sounds.
		button.pressed.connect(Sfx.play.bind("click"))
		box.add_child(button)
	_swap(center)


## F1 on a menu: jump to any night or objective, for testing.
func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_F1 \
			and not (_screen is NightView or _screen is BarnView or _screen is BarnDay or _screen is ObjectiveView
				or _screen is Objective3D):
		_test_menu()


## The test menu has a tab for each tape; `tab` is the one showing (the hall-papers switch rebuilds it).
func _test_menu(tab := 0) -> void:
	_menu_loops = MUSIC
	var barn := []
	for number in range(1, BarnConfig.NIGHT_COUNT + 1):
		barn.append(["Night %d" % number, start_barn_night.bind(number)])
		if BarnDay.JOBS.has(number):
			barn.append(["Day shift before night %d" % number, start_barn_shift.bind(number)])
	var tristful := []
	for number in range(1, NightConfig.NIGHT_COUNT + 1):
		tristful.append(["Night %d" % number, start_night.bind(number)])
		tristful.append(["Objective %d: %s" % [number, ObjectiveData.job(number)["title"]], start_objective.bind(number)])
	tristful.append(["Hall papers: %s" % ("always" if NightView.always_poster else "rare"),
			func() -> void:
				NightView.always_poster = not NightView.always_poster
				_test_menu(1)])
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	center.add_child(box)
	var label := Label.new()
	label.text = "Test menu"
	label.add_theme_font_size_override("font_size", 44)
	label.add_theme_color_override("font_color", Color(0.75, 0.66, 0.38))
	box.add_child(label)
	var tabs := TabContainer.new()
	tabs.name = "Tapes"
	tabs.custom_minimum_size = Vector2(620, 0)
	box.add_child(tabs)
	for page: Array in [["Tape 1: Bowling Barn", barn], ["Tape 2: Tristful", tristful]]:
		var list := VBoxContainer.new()
		list.name = "Tape%d" % (tabs.get_tab_count() + 1)
		list.add_theme_constant_override("separation", 8)
		for entry: Array in page[1]:
			var button := Button.new()
			button.text = entry[0]
			button.pressed.connect(entry[1])
			button.pressed.connect(Sfx.play.bind("click"))
			list.add_child(button)
		tabs.add_child(list)
		tabs.set_tab_title(tabs.get_tab_count() - 1, page[0])
	tabs.current_tab = tab
	var back := Button.new()
	back.text = "Back"
	back.pressed.connect(show_title)
	back.pressed.connect(Sfx.play.bind("click"))
	box.add_child(back)
	_swap(center)


func show_title() -> void:
	Log.info("Screen: title")
	var view := TitleView.new()
	view.night_chosen.connect(start_night)
	view.barn_night_chosen.connect(start_barn_shift)
	view.objective_chosen.connect(start_objective)
	view.fullscreen_pressed.connect(func() -> void: _set_fullscreen(not SaveData.load_all()["fullscreen"]))
	view.quit_pressed.connect(get_tree().quit)
	view.tape_changed.connect(func(loaded: bool) -> void: _menu_loops = TITLE_LOOPS if loaded else NO_TAPE_LOOPS)
	_menu_loops = TITLE_LOOPS if TitleView.inserted != 0 else NO_TAPE_LOOPS
	_swap(view)


func _set_fullscreen(on: bool) -> void:
	SaveData.set_fullscreen(on)
	_set_window(on)
	_refresh_title()


func _refresh_title() -> void:
	if _screen is TitleView:
		_screen.refresh()


func _set_window(full: bool) -> void:
	get_window().mode = Window.MODE_FULLSCREEN if full else Window.MODE_WINDOWED
	_free_mouse()


## Fullscreen keeps the cursor on the game's screen while the game has focus. The
## The 3D jobs capture the mouse themselves.
func _free_mouse() -> void:
	if not (_screen is Objective3D or _screen is BarnView or _screen is BarnDay):
		Settings.free_mouse()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_IN and is_inside_tree():
		_free_mouse()


func _game_over(buttons: Array) -> void:
	_menu("Goodnight.", buttons, "", {"roam_loop": -12.0})
	Sfx.play("goodnight")


func start_night(night: int) -> void:
	Log.info("Screen: Tape 2 desk night %d" % night)
	var view := NightView.new()
	view.sim.start(night)
	view.with_call = true
	view.knows_notice = SaveData.load_all()["notice"]
	view.notice_seen.connect(SaveData.see_notice)
	view.finished.connect(_on_night_finished.bind(night))
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)


func _on_night_finished(survived: bool, night: int) -> void:
	Log.info("Tape 2 desk night %d %s" % [night, "survived" if survived else "lost"])
	if not survived:
		_game_over([["Retry night %d" % night, start_night.bind(night)], ["Title", show_title]])
		return
	SaveData.reach_objective(night)
	start_objective(night)


## The way into a Tape 1 night: its job first, where there is one. A retry goes straight back to the night.
func start_barn_shift(night: int) -> void:
	if not BarnDay.JOBS.has(night):
		start_barn_night(night)
		return
	Log.info("Screen: Tape 1 day shift %d (job: %s)" % [night, BarnDay.JOBS[night]])
	var view := BarnDay.new()
	view.start(night)
	view.finished.connect(start_barn_night.bind(night))
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)


func start_barn_night(night: int) -> void:
	Log.info("Screen: Tape 1 night %d" % night)
	var view := BarnView.create()
	view.start(night)
	view.finished.connect(_on_barn_night_finished.bind(night))
	view.retry_pressed.connect(start_barn_night.bind(night))
	view.menu_pressed.connect(show_title)
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)


func _on_barn_night_finished(survived: bool, night: int) -> void:
	Log.info("Tape 1 night %d %s" % [night, "survived" if survived else "lost"])
	if not survived:
		return # The view stays up with its own "signal lost" screen.
	SaveData.complete_barn_night(night)
	if night < BarnConfig.NIGHT_COUNT:
		_menu("Night %d complete" % night, [
				["Night %d" % (night + 1), start_barn_shift.bind(night + 1)], ["Title", show_title]])
	else:
		_menu("Inception", [["Title", show_title]],
				"Six nights, and the Bowling Barn is quiet.

TAPE 1 COMPLETE")


func start_objective(number: int) -> void:
	Log.info("Screen: Tape 2 after-hours job %d (%s)" % [number, ObjectiveData.job(number)["title"]])
	# Every after-hours job is played in 3D.
	var walk := Objective3D.new()
	walk.number = number
	walk.finished.connect(_on_objective_finished.bind(number))
	walk.pause_menu.quit_pressed.connect(show_title)
	_swap(walk)


func _on_objective_finished(survived: bool, number: int) -> void:
	Log.info("Tape 2 job %d %s" % [number, "completed" if survived else "failed"])
	if not survived:
		_game_over([["Try again: %s" % ObjectiveData.job(number)["title"],
				start_objective.bind(number)], ["Title", show_title]])
		return
	SaveData.complete_night(number)
	if number < NightConfig.NIGHT_COUNT:
		_menu("Night %d complete" % number, [
				["Night %d" % (number + 1), start_night.bind(number + 1)], ["Title", show_title]])
	else:
		_show_ending()


func _show_ending() -> void:
	var found: int = SaveData.load_all()["memos"].size()
	if found >= ObjectiveData.MEMOS.size():
		_menu("The Last Episode", [["Title", show_title]],
				"The broadcast ends. One by one the hosts lower their heads. They think it is bedtime at last.\n\n" \
				+ "You carry the six pages out with you. By morning the station manager's signature is on every front page. " \
				+ "Five names are read aloud, and this time nobody says they went home early.\n\nTRUE ENDING")
	else:
		_menu("Off Air", [["Title", show_title]],
				"The broadcast ends. One by one the hosts lower their heads. They think it is bedtime at last.\n\n" \
				+ "You lock the door behind you. Nobody ever asks what happened here.\n\n" \
				+ "NORMAL ENDING   (memos found: %d of %d)" % [found, ObjectiveData.MEMOS.size()])
