extends Control
## Switches between the title, a night and the result screens.

const MENU := preload("res://scenes/menu/menu.tscn")
const TEST_MENU := preload("res://scenes/menu/test_menu.tscn")
const MUSIC := {"music_loop": -26.0}
const TITLE_LOOPS := {"music_loop": -24.0, "static_loop": -36.0, "mic_loop": -28.0}
const NO_TAPE_LOOPS := {"static_loop": -30.0, "mic_loop": -28.0}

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


## The loading screen, then `action`: what a player-started shift, night or job goes through. `paths` are scenes to fetch on a
## thread while it shows. The start_* functions themselves stay instant (the tests and the F1 menu use them).
func _loading(action: Callable, paths: Array = [], tips: Array[String] = LoadingScreen.BARN_TIPS) -> void:
	if DisplayServer.get_name() == "headless" and not LoadingScreen.show_when_headless:
		action.call() # The test suites run headless and click straight through.
		return
	_menu_loops = {}
	var screen := LoadingScreen.create(paths, tips)
	screen.done.connect(func() -> void:
		if _screen == screen:
			action.call())
	_swap(screen)


func _load_barn_shift(night: int) -> void:
	_loading(start_barn_shift.bind(night), [BarnDay.SCENE_PATH, BarnDay.EXTERIOR_SCENE] if BarnDay.JOBS.has(night) else [BarnView.SCENE_PATH]) # day shifts also fetch the outside now, so walking out does not hitch


func _load_barn_night(night: int) -> void:
	_loading(start_barn_night.bind(night), [BarnView.SCENE_PATH])


func _load_night(night: int) -> void:
	_loading(start_night.bind(night), [], LoadingScreen.TAPE2_TIPS)


func _load_objective(number: int) -> void:
	_loading(start_objective.bind(number), [], LoadingScreen.TAPE2_TIPS)


func _menu(heading: String, buttons: Array, story := "", loops := MUSIC) -> void:
	_menu_loops = loops
	var center: CenterContainer = MENU.instantiate()
	var box: VBoxContainer = center.get_node("Box")
	center.get_node("Box/Heading").text = heading
	var text: Label = center.get_node("Box/Story")
	if story != "":
		text.text = story
	else:
		text.free()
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


## F9 anywhere: fullbright, every surface drawn at its full colour with no lighting.
func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_F9:
		var vp := get_viewport()
		var on := vp.debug_draw != Viewport.DEBUG_DRAW_UNSHADED
		vp.debug_draw = Viewport.DEBUG_DRAW_UNSHADED if on else Viewport.DEBUG_DRAW_DISABLED
		get_viewport().set_input_as_handled()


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
	var center: CenterContainer = TEST_MENU.instantiate()
	var tabs: TabContainer = center.get_node("Box/Tapes")
	for page: Array in [[tabs.get_node("Tape1"), barn], [tabs.get_node("Tape2"), tristful]]:
		for entry: Array in page[1]:
			var button := Button.new()
			button.text = entry[0]
			button.pressed.connect(entry[1])
			button.pressed.connect(Sfx.play.bind("click"))
			page[0].add_child(button)
	tabs.current_tab = tab
	var back: Button = center.get_node("Box/Back")
	back.pressed.connect(show_title)
	back.pressed.connect(Sfx.play.bind("click"))
	_swap(center)


func show_title() -> void:
	Log.info("Screen: title")
	var view := TitleView.create()
	view.night_chosen.connect(_load_night)
	view.barn_night_chosen.connect(_load_barn_shift)
	view.objective_chosen.connect(_load_objective)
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
		_game_over([["Retry night %d" % night, _load_night.bind(night)], ["Title", show_title]])
		return
	SaveData.reach_objective(night)
	_load_objective(night)


## The way into a Tape 1 night: its job first, where there is one. A retry goes straight back to the night.
func start_barn_shift(night: int, outside := true) -> void:
	if not BarnDay.JOBS.has(night):
		start_barn_night(night)
		return
	Log.info("Screen: Tape 1 day shift %d (job: %s)" % [night, BarnDay.JOBS[night]])
	var view := BarnDay.create()
	view.start(night)
	view.begin_outside = outside
	view.killed.connect(_on_day_killed.bind(night))
	view.finished.connect(_load_barn_night.bind(night))
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)


## Night 7's day shift: they caught you where you stood. The night's own jumpscare, played right there.
func _on_day_killed(who: String, at: Vector3, yaw: float, pitch: float, night: int) -> void:
	Log.info("Screen: Tape 1 day shift %d, killed by %s" % [night, who])
	var view := BarnView.create()
	view.start(night)
	view.finished.connect(_on_barn_night_finished.bind(night))
	view.retry_pressed.connect(func() -> void: _loading(start_barn_shift.bind(night, false), [BarnDay.SCENE_PATH, BarnDay.EXTERIOR_SCENE]))
	view.menu_pressed.connect(show_title)
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)
	view.start_killed(who, at, yaw, pitch)


func start_barn_night(night: int) -> void:
	Log.info("Screen: Tape 1 night %d" % night)
	var view := BarnView.create()
	view.start(night)
	view.finished.connect(_on_barn_night_finished.bind(night))
	view.retry_pressed.connect(_load_barn_night.bind(night))
	view.menu_pressed.connect(show_title)
	view.pause_menu.quit_pressed.connect(show_title)
	_swap(view)


func _on_barn_night_finished(survived: bool, night: int) -> void:
	Log.info("Tape 1 night %d %s" % [night, "survived" if survived else "lost"])
	if not survived:
		return # The view stays up with its own "signal lost" screen.
	SaveData.complete_barn_night(night)
	if night < BarnConfig.STORY_NIGHTS:
		_menu("Night %d complete" % night, [
				["Night %d" % (night + 1), _load_barn_shift.bind(night + 1)], ["Title", show_title]])
	elif night == BarnConfig.STORY_NIGHTS:
		_menu("Inception", [["Night 7", _load_barn_night.bind(night + 1)], ["Title", show_title]],
				"Six nights, and the Bowling Barn is quiet.

TAPE 1 COMPLETE")
	else:
		_menu("Night 7 complete", [["Title", show_title]], "Nobody was supposed to see this.")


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
				_load_objective.bind(number)], ["Title", show_title]])
		return
	SaveData.complete_night(number)
	if number < NightConfig.NIGHT_COUNT:
		_menu("Night %d complete" % number, [
				["Night %d" % (number + 1), _load_night.bind(number + 1)], ["Title", show_title]])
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
