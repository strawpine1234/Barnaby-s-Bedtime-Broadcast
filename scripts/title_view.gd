class_name TitleView
extends Control
## The title screen: sitting on the studio floor in front of an old television.
## The set stands on a video recorder: it shows no signal until a tape from the
## rack on the right is put in. The books on the left are buttons. With Tape 1 in,
## the pages are drawn as BarnMenu has them.

signal night_chosen(night: int)
signal barn_night_chosen(night: int) ## A night of Tape 1.
signal objective_chosen(number: int)
signal fullscreen_pressed
signal quit_pressed
signal tape_changed(loaded: bool)

## Loaded when needed: a preload here would make the script and its scene wait on each other.
const SCENE_PATH := "res://scenes/title/title_view.tscn"
const ROOM_PATH := "res://scenes/title/living_room.tscn"
const VIEW := Vector2(1280, 720)
const TUBE := Vector2(640, 480) ## The picture on the television, before it is bent.
const BULGE := 0.14 ## Same as in crt.gdshader, and as the screen material in the scene.
const WARM_UP := 1.6
const START := Rect2(184, 358, 272, 96)
const BARN_START := Rect2(80, 358, 232, 96) ## Tape 1 has two: play on, or pick a night.
const BARN_NIGHTS := Rect2(328, 358, 232, 96)
const INK := Color(0.04, 0.05, 0.11)
const CREAM := Color(1.0, 0.94, 0.76)
const GOLD := Color(0.98, 0.8, 0.42)
const BOOKS := ["settings", "fullscreen", "art", "credits"]
const POWER_AT := Vector2(940, 464) ## The power button on the television's side panel.
const POWER_R := 19.0
## The tapes the player has, by rack slot.
const TAPES := {2: "TAPE 2: TRISTFUL", 1: "TAPE 1: INCEPTION"}
const LOAD_SEC := 1.6 ## A tape's trip from the rack into the recorder, and back out.
## The parts of that trip, as shares of it: drawn out of its slot, carried to the
## mouth, drawn back into the machine, and the flap dropping shut behind it.
const PULLED := 0.16
const CARRIED := 0.58
const SWALLOWED := 0.86
## The settings page's sliders: saved key, lowest and highest value, wheel step, label.
const SLIDERS := {
	"volume": [0, 100, 1, "Volume"],
	"sensitivity": [SaveData.SENSITIVITY_MIN, SaveData.SENSITIVITY_MAX, 5, "Mouse sensitivity"],
	"vhs_static": [0, SaveData.VHS_STATIC_MAX, 5, "VHS static"],
}
const SWITCHES := {"subtitles": "Call subtitles", "cctv": "CCTV filter", "vhs": "VHS filter"}
const SLIDER_PAD := 12.0 ## Tube pixels at each end of a slider that mean its lowest and highest.
## The concept art book's pages, in order: picture in assets/art_book (made by tools/make_art_book.ps1) and caption.
const ART_BOOK := [
	["t2_lineup", "Tape 2: the cast"],
	["t2_barnaby", "Tape 2: Barnaby"], ["t2_barnaby_face", "Tape 2: Barnaby up close"],
	["t2_pippin", "Tape 2: Pippin"], ["t2_pippin_face", "Tape 2: Pippin up close"],
	["t2_odette", "Tape 2: Odette"], ["t2_odette_face", "Tape 2: Odette up close"],
	["t2_wallace", "Tape 2: Wallace"], ["t2_wallace_face", "Tape 2: Wallace up close"],
	["t2_understudy", "Tape 2: the Understudy"], ["t2_understudy_face", "Tape 2: the Understudy up close"],
	["early_group", "Bowling Barn, early try: the four"],
	["early_barnaby", "Early try: Barnaby"], ["early_barnaby_face", "Early try: Barnaby's face"],
	["early_hank", "Early try: Hank on two legs"], ["early_hank_face", "Early try: Hank's face"],
	["early_ricky_bird", "Early try: Ricky as a real rooster"], ["early_ricky_cowboy", "Early try: Ricky in a hat and vest"],
	["early_ricky_joints", "Early try: Ricky with joints showing"],
	["early_sally", "Early try: Sally"], ["early_sally_face", "Early try: Sally's face"],
	["early_sally_ears", "Early try: Sally with new ears"], ["early_sally_jaw", "Early try: Sally with a hinged jaw"],
	["barn_front", "Bowling Barn: the cast now"], ["barn_angle", "Bowling Barn: the cast, from the side"],
]
const ART_FRAME := Rect2(40, 82, 560, 270) ## Where on the picture tube a page's art fits.

static var _warm := false ## It stays on once the player has seen it come on.
static var inserted := 0 ## The slot of the tape in the recorder, 0 for none.

var page := "title" ## "nosignal", "title", "nights", "settings", "art" or "credits".
var leaf := 0 ## The page the concept art book is open at.
var loading := 0 ## The slot of the tape on its way in or out.
var _ejecting := false
var _load_t := 0.0
var buttons := [] ## On the television: {"id", "rect", "text", "size"}, and "fill" (0-1) for sliders.
var clock := 0.0

var _save := {}
var _spots := {}
var _hover := ""
var _dragging := "" ## The slider held down, saved when it is let go.
var _glow := 0.0
var _retuning := 0.0
var _visitor := false
var _visit_at := 0.0
var _rng := RandomNumberGenerator.new()
var _art := {}
var _leaves := {} ## The art book pages looked at, kept: a texture let go of draws nothing.

## The picture tube, the television's screen and the camcorder are in the scene. The screen sits where
## "screen" is in assets/title/spots.json (see screen_rect()): move one and the other has to follow.
@export var font: Font ## The lettering on the set and the tapes.
@onready var _page_layer: Control = $Tube/PageLayer
@onready var _screen: TextureRect = $Screen
@onready var _camcorder: CamcorderLayer = $Camcorder
@onready var _effect: ShaderMaterial = _screen.material


## The title screen is the scene; make one with this, not TitleView.new(). It is the 3D
## living room unless `room` is false (the old painted set, scenes/title/title_view.tscn).
static func create(room := true) -> TitleView:
	return (load(ROOM_PATH if room else SCENE_PATH) as PackedScene).instantiate()


func _ready() -> void:
	_rng.randomize()
	_visit_at = _rng.randf_range(14.0, 30.0)
	for file: String in ["dark", "lit", "host", "title", "start", "tapes_dark", "tapes_lit"]:
		_art[file] = load("res://assets/title/%s.png" % file)
	var read: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/title/spots.json"))
	for spot: String in read:
		var points := PackedVector2Array()
		for p: Array in read[spot]:
			points.append(Vector2(p[0], p[1]))
		_spots[spot] = points
	if _warm:
		clock = WARM_UP
	else:
		Sfx.play("monitor_up", 0.0, -3.0)
	_warm = true
	if inserted == 0:
		page = "nosignal"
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
		"art":
			_add("prev", Rect2(60, 396, 160, 58), "Previous", 30)
			_add("back", Rect2(240, 396, 160, 58), "Back", 30)
			_add("next", Rect2(420, 396, 160, 58), "Next", 30)
		"credits":
			_add("back", Rect2(220, 396, 200, 58), "Back")
		"erase":
			_add("erase_yes", Rect2(60, 330, 240, 62), "Erase it", 30)
			_add("back", Rect2(340, 330, 240, 62), "Keep it", 30)
		"title":
			buttons = [{"id": "start", "rect": BARN_START if inserted == 1 else START, "text": ""}]
			if inserted == 1:
				buttons.append({"id": "nights", "rect": BARN_NIGHTS, "text": ""})
		"nights":
			if _save["pending"] > 0 and inserted != 1:
				_add("objective", Rect2(60, 92, 520, 62), "Continue")
			var shown := int(_save["barn_unlocked" if inserted == 1 else "unlocked"])
			for night in range(1, mini(shown, 6) + 1):
				var i := night - 1
				_add("night %d" % night, Rect2(60 + i % 2 * 270, 170 + i / 2 * 72, 250, 60), "Night %d" % night)
			if shown > 6: # The seventh sits on the bottom row beside Back.
				_add("night 7", Rect2(330, 396, 250, 58), "Night 7")
				_add("back", Rect2(60, 396, 250, 58), "Back")
			else:
				_add("back", Rect2(220, 396, 200, 58), "Back")
		"settings":
			var y := 80.0
			for key: String in SLIDERS:
				var range_: Array = SLIDERS[key]
				_add(key, Rect2(70, y, 500, 38), "%s  %d%%" % [range_[3], _save[key]], 22)
				buttons[-1]["fill"] = inverse_lerp(range_[0], range_[1], _save[key])
				y += 42.0
			for key: String in SWITCHES:
				_add(key, Rect2(70, y, 500, 38), "%s: %s" % [SWITCHES[key], "On" if _save[key] else "Off"], 22)
				y += 42.0
			_add("erase", Rect2(70, 400, 160, 52), "Erase save", 22)
			_add("quit", Rect2(240, 400, 160, 52), "Quit game", 22)
			_add("back", Rect2(410, 400, 160, 52), "Back", 22)
	_page_layer.queue_redraw()


func _add(id: String, rect: Rect2, text: String, font_size := 34) -> void:
	buttons.append({"id": id, "rect": rect, "text": text, "size": font_size})


## Where on the television's own picture a point on the window falls, or (-1, -1) off it.
func tube_at(at: Vector2) -> Vector2:
	var p := _camcorder.through(at)
	var rect := screen_rect()
	if not rect.has_point(p):
		return Vector2(-1, -1)
	# The same bend as the shader.
	var c := (p - rect.position) / rect.size - Vector2(0.5, 0.5)
	return (Vector2(0.5, 0.5) + c * (1.0 + BULGE * c.dot(c)) / (1.0 + BULGE * 0.25)) * TUBE


## What is under a point on the window: a button's id, "settings", "fullscreen" or "".
func spot_at(at: Vector2) -> String:
	var p := _camcorder.through(at)
	if screen_rect().has_point(p):
		var on := tube_at(at)
		for button: Dictionary in buttons:
			if button["rect"].has_point(on):
				return button["id"]
		return ""
	if p.distance_to(POWER_AT) <= POWER_R:
		return "power"
	for book: String in BOOKS:
		if Geometry2D.is_point_in_polygon(p, _spots[book + "_book"]):
			return book
	for slot: int in TAPES:
		if slot != inserted and slot != loading and Geometry2D.is_point_in_polygon(p, _spots["slot%d" % slot]):
			return "tape %d" % slot
	if inserted != 0 and Geometry2D.is_point_in_polygon(p, _spots["vcr"]):
		return "eject"
	return ""


func press(id: String) -> void:
	if id == "" or clock < WARM_UP * 0.5 or loading != 0:
		return
	Sfx.play("click")
	if id.begins_with("tape "):
		loading = int(id.trim_prefix("tape "))
		_ejecting = false
		_load_t = 0.0
		return
	match id:
		"start":
			if inserted == 1: # On with the latest night reached.
				barn_night_chosen.emit(int(_save["barn_unlocked"]))
			elif _save["unlocked"] == 1 and _save["pending"] == 0:
				night_chosen.emit(1)
			else:
				_retune("nights")
		"nights":
			_retune("nights")
		"settings", "art", "credits", "erase":
			_retune(_home() if page == id else id)
		"erase_yes":
			SaveData.erase_progress()
			_save = SaveData.load_all()
			Sfx.play("cam_switch", 0.0, -4.0)
			_retune(_home())
		"eject":
			# The same trip, run backwards.
			loading = inserted
			_ejecting = true
			_load_t = LOAD_SEC
			inserted = 0
			tape_changed.emit(false)
			_retune("nosignal")
		"fullscreen":
			fullscreen_pressed.emit()
		"subtitles", "cctv", "vhs":
			SaveData.set_option(id, not _save[id])
			_changed()
		"volume", "sensitivity", "vhs_static":
			pass # Sliders are dragged, not pressed.
		"objective":
			objective_chosen.emit(int(_save["pending"]))
		"quit", "power":
			quit_pressed.emit()
		"back":
			_retune(_home())
		"prev":
			turn(-1)
		"next":
			turn(1)
		_:
			var chosen := barn_night_chosen if inserted == 1 else night_chosen
			chosen.emit(int(id.trim_prefix("night ")))


## Leaf through the concept art book; it goes round from the last page to the first.
func turn(step: int) -> void:
	leaf = posmod(leaf + step, ART_BOOK.size())
	_page_layer.queue_redraw()


## The page the set rests on: the menu of the tape in it, if there is one.
func _home() -> String:
	return "title" if inserted != 0 else "nosignal"


func _insert() -> void:
	inserted = loading
	loading = 0
	tape_changed.emit(true)
	Sfx.play("click")
	Sfx.play("monitor_up", 0.0, -6.0)
	_retune("title")


## Changing the page is changing the channel.
func _retune(to: String) -> void:
	_retuning = 0.35
	Sfx.play("cam_switch", 0.0, -8.0)
	open(to)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var over := spot_at(event.position)
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			if over in SLIDERS and clock >= WARM_UP * 0.5:
				_dragging = over
				_slide(event.position)
			else:
				press(over)
		elif event.button_index == MOUSE_BUTTON_LEFT and _dragging != "":
			_let_go()
		elif event.pressed and over in SLIDERS and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			# The wheel moves a slider one exact step.
			var range_: Array = SLIDERS[over]
			var step: int = range_[2] if event.button_index == MOUSE_BUTTON_WHEEL_UP else -range_[2]
			_set_slider(over, _save[over] + step)
			SaveData.set_option(over, _save[over])
			_changed()
		elif event.pressed and page == "art" and tube_at(event.position).x >= 0.0 and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			turn(1 if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1)
	elif event is InputEventMouseMotion and _dragging != "":
		_slide(event.position)


## The slider being dragged follows the mouse, heard and seen at once; it is saved on release.
func _slide(at: Vector2) -> void:
	var x := tube_at(at).x
	if x < 0.0:
		return
	var rect: Rect2
	for button: Dictionary in buttons:
		if button["id"] == _dragging:
			rect = button["rect"]
	var range_: Array = SLIDERS[_dragging]
	var share := clampf((x - rect.position.x - SLIDER_PAD) / (rect.size.x - SLIDER_PAD * 2.0), 0.0, 1.0)
	_set_slider(_dragging, roundi(lerpf(range_[0], range_[1], share) / range_[2]) * range_[2])


func _set_slider(key: String, value: int) -> void:
	var range_: Array = SLIDERS[key]
	_save[key] = clampi(value, range_[0], range_[1])
	if key == "volume":
		Sfx.set_volume(_save[key])
	open(page)


func _let_go() -> void:
	SaveData.set_option(_dragging, _save[_dragging])
	_dragging = ""
	Sfx.play("click")
	_changed()


## An option was saved: the game uses it from now on, and the page shows it.
func _changed() -> void:
	_save = SaveData.load_all()
	Settings.use(_save)
	Sfx.set_volume(_save["volume"])
	open(page)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action("ui_accept") and page == "title":
		press("start")
	elif event.is_action("ui_accept") and page == "nosignal":
		press("tape %d" % TAPES.keys()[0])
	elif event.is_action("ui_cancel") and page != _home():
		press("back")
	elif page == "art" and (event.is_action("ui_left") or event.is_action("ui_right")):
		press("prev" if event.is_action("ui_left") else "next")


func _process(delta: float) -> void:
	clock += delta
	_retuning = maxf(_retuning - delta, 0.0)
	Sfx.mic(true)
	_camcorder.advance(delta)
	if loading != 0:
		_load_t += -delta if _ejecting else delta
		if _ejecting and _load_t <= 0.0:
			loading = 0
		elif not _ejecting and _load_t >= LOAD_SEC:
			_insert()
	if page == "nosignal" or inserted == 1: # The snow, or the chasing bulbs.
		_page_layer.queue_redraw()
	var over := _dragging if _dragging != "" else spot_at(get_local_mouse_position())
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
	# The concept art is shown sharp: neither the tube's fuzz nor the camcorder's.
	var sharp := page == "art"
	_effect.set_shader_parameter("clean", sharp)
	_camcorder.set_clear(screen_rect() if sharp else Rect2())
	_glow = smoothstep(0.2, 1.0, clock / WARM_UP) * (0.86 + 0.08 * sin(clock * 11.0) * sin(clock * 3.7)
			+ 0.06 * sin(clock * 1.9)) * (1.0 - maxf(fail, 0.0))
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(_art["dark"], Rect2(Vector2.ZERO, VIEW), false)
	draw_texture_rect(_art["host" if _visitor else "lit"], Rect2(Vector2.ZERO, VIEW), false, Color(1, 1, 1, _glow))
	_draw_tapes()
	_draw_power()
	if _hover.begins_with("tape ") or _hover == "eject":
		var box: PackedVector2Array = _spots["vcr" if _hover == "eject" else "slot" + _hover.trim_prefix("tape ")].duplicate()
		box.append(box[0])
		draw_polyline(box, Color(GOLD, 0.95), 3.0, true)
	if _hover in BOOKS:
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


## A round power button under the vents: it glows red while the set is on, and
## turning it off quits the game.
func _draw_power() -> void:
	var hot := _hover == "power"
	var lit := 0.55 + 0.45 * _glow
	draw_circle(POWER_AT, POWER_R + 3.0, Color(0.03, 0.03, 0.035))
	draw_circle(POWER_AT, POWER_R, Color(0.2, 0.19, 0.18) * Color(lit, lit, lit) if not hot else Color(0.42, 0.14, 0.12))
	var mark := Color(1.0, 0.3, 0.22, 0.55 + 0.45 * _glow) if not hot else Color(1.0, 0.75, 0.6)
	draw_arc(POWER_AT, 8.0, -PI * 0.3, -PI * 0.7 + TAU, 20, mark, 2.5, true)
	draw_line(POWER_AT + Vector2(0, -11), POWER_AT + Vector2(0, -2), mark, 2.5, true)
	if hot:
		draw_arc(POWER_AT, POWER_R + 3.0, 0.0, TAU, 28, Color(GOLD, 0.95), 3.0, true)


func _spot_rect(spot: String) -> Rect2:
	var points: PackedVector2Array = _spots[spot]
	return Rect2(points[0], points[2] - points[0])


## Speeds up from rest and slows to rest again, over one part of the trip.
func _ease(from: float, to: float, at: float) -> float:
	var t := clampf((at - from) / (to - from), 0.0, 1.0)
	return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


## The tapes in the rack, cut out of the picture of the full rack, the one on the
## move, and the recorder's flap.
func _draw_tapes() -> void:
	var mouth := _spot_rect("mouth")
	for slot: int in TAPES:
		if slot == inserted:
			continue
		var from := _spot_rect("slot%d" % slot)
		if slot != loading:
			_draw_tape(slot, from, from, 1.0)
			continue
		var at := _load_t / LOAD_SEC
		var held := from.size * 1.14 # Nearer the camera once out of the rack.
		var entry := Vector2(mouth.size.x * 0.94, mouth.size.y * 0.84)
		var pull := _ease(0.0, PULLED, at)
		var carry := _ease(PULLED, CARRIED, at)
		var back := _ease(CARRIED, SWALLOWED, at)
		var size_ := from.size.lerp(held, pull).lerp(entry, carry) * lerpf(1.0, 0.9, back)
		var centre := (from.get_center() + Vector2(-10.0, -6.0) * pull).lerp(mouth.get_center(), carry)
		centre.y -= sin(carry * PI) * 46.0 + back * mouth.size.y * 0.08
		var shade := 1.0 - 0.25 * back # A little shadow inside, never gone: the flap hides it.
		_draw_tape(slot, from, Rect2(centre - size_ / 2.0, size_), shade)
	_draw_flap(mouth)


func _draw_tape(slot: int, from: Rect2, to: Rect2, shade: float) -> void:
	for layer: Array in [["tapes_dark", 1.0], ["tapes_lit", _glow]]:
		var art: Texture2D = _art[layer[0]]
		var pixels := art.get_size() / VIEW
		draw_texture_rect_region(art, to, Rect2(from.position * pixels, from.size * pixels),
				Color(shade, shade, shade, layer[1] * minf(shade * 2.5, 1.0)))
	draw_set_transform(to.position, 0.0, to.size / from.size)
	draw_string(font, Vector2(0, from.size.y * 0.7), TAPES[slot], HORIZONTAL_ALIGNMENT_CENTER, from.size.x, 14,
			Color(0.08, 0.05, 0.04, shade))
	draw_set_transform(Vector2.ZERO)


## A black plastic flap that drops over the opening behind the tape.
func _draw_flap(mouth: Rect2) -> void:
	var shut := 0.0
	if loading != 0:
		var t := clampf((_load_t / LOAD_SEC - SWALLOWED) / (1.0 - SWALLOWED), 0.0, 1.0)
		shut = t * t * (3.0 - 2.0 * t)
	elif inserted != 0:
		shut = 1.0
	if shut <= 0.0:
		return
	var flap := Rect2(mouth.position, Vector2(mouth.size.x, mouth.size.y * shut))
	var light := 0.6 + 0.4 * _glow
	draw_rect(flap, Color(0.065, 0.072, 0.09) * Color(light, light, light))
	draw_rect(Rect2(flap.position.x, flap.end.y - 2.0, flap.size.x, 2.0), Color(0.19, 0.21, 0.26) * Color(light, light, light))
	if shut > 0.5: # A shallow finger ridge.
		draw_rect(Rect2(flap.position.x + flap.size.x * 0.3, flap.get_center().y, flap.size.x * 0.4, 2.0), Color(0.02, 0.022, 0.03))


## A worn-out tuner with nothing to show: snow, rolling bands and a label that jumps.
func _draw_no_signal() -> void:
	var paper := _page_layer
	paper.draw_rect(Rect2(Vector2.ZERO, TUBE), Color(0.03, 0.035, 0.05))
	for i in 1400:
		var v := _rng.randf()
		paper.draw_rect(Rect2(_rng.randf() * TUBE.x, _rng.randf() * TUBE.y, _rng.randf_range(2, 14), 2),
				Color(v, v, v, _rng.randf_range(0.1, 0.55)))
	for band in 3:
		var y := fposmod(clock * (40.0 + band * 55.0) + band * 190.0, TUBE.y + 80.0) - 60.0
		paper.draw_rect(Rect2(0, y, TUBE.x, 14.0 + band * 12.0), Color(0.7, 0.75, 0.85, 0.09))
	var jump := Vector2(_rng.randf_range(-14, 14), 0) if _rng.randf() < 0.08 else Vector2.ZERO
	var at := Vector2(0, 250) + jump
	for ghost: Array in [[Vector2(-5, 0), Color(1, 0.2, 0.3, 0.6)], [Vector2(5, 0), Color(0.2, 0.9, 1, 0.6)], [Vector2.ZERO, CREAM]]:
		paper.draw_string(font, at + ghost[0], "NO SIGNAL", HORIZONTAL_ALIGNMENT_CENTER, TUBE.x, 64, ghost[1])


func _draw_page() -> void:
	var paper := _page_layer
	if page == "nosignal":
		_draw_no_signal()
		return
	var barn := inserted == 1
	if barn:
		BarnMenu.backdrop(paper, TUBE, clock)
	else:
		paper.draw_rect(Rect2(Vector2.ZERO, TUBE), Color(0.05, 0.075, 0.15))
	if page == "title":
		if barn:
			BarnMenu.title(paper, TUBE, BARN_START, BARN_NIGHTS, _hover)
			return
		paper.draw_texture_rect(_art["title"], Rect2(48, 22, 544, 321), false)
		var grow := 8.0 if _hover == "start" else 0.0
		paper.draw_texture_rect(_art["start"], START.grow(grow), false,
				Color(1.25, 1.2, 1.1) if _hover == "start" else Color.WHITE)
		return
	var heading: String = {"nights": "Tonight's episode", "settings": "Settings", "art": "Concept art",
			"credits": "Credits", "erase": "Erase save"}[page]
	if barn:
		BarnMenu.heading(paper, TUBE, heading)
	else:
		_write(heading, Rect2(0, 22, TUBE.x, 60), 44, GOLD)
	if page == "art":
		_draw_art()
	elif page == "erase":
		var warn := ["Erase all saved progress?", "Every night goes back to the first.", "Your settings are kept."]
		for i in warn.size():
			_write(warn[i], Rect2(0, 120 + i * 56, TUBE.x, 50), 28, CREAM)
	elif page == "credits":
		var lines := ["Barnaby's Bedtime Broadcast", "An original fan-made horror game", "Built with Godot and Blender",
				"Made with help from Claude Code"]
		if barn: # The lettering's licence asks to be named.
			lines.append("Rye font by Sorkin Type (SIL OFL)")
		for i in lines.size():
			_write(lines[i], Rect2(0, 120 + i * 56, TUBE.x, 50), 28, CREAM)
	for button: Dictionary in buttons:
		var lit: bool = button["id"] == _hover
		var rect: Rect2 = button["rect"]
		if barn and button["id"] == "night 7":
			_glitch_plank(paper, rect, lit, button["text"], button["size"])
			continue
		if barn:
			BarnMenu.plank(paper, rect, lit, float(button.get("fill", -1.0)))
			_write(button["text"], rect, button["size"] - 4, CREAM)
			continue
		var radius := mini(26, int(rect.size.y / 2))
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.82, 0.41, 0.29) if lit else Color(0.5, 0.21, 0.16)
		box.set_corner_radius_all(radius)
		box.border_color = INK
		box.set_border_width_all(5)
		if button.has("fill"):
			# A slider: a dark groove, filled as far as its value.
			var groove := box.duplicate()
			groove.bg_color = Color(0.17, 0.08, 0.07)
			paper.draw_style_box(groove, rect)
			var full := SLIDER_PAD + (rect.size.x - SLIDER_PAD * 2.0) * float(button["fill"])
			var fill := StyleBoxFlat.new()
			fill.bg_color = box.bg_color
			fill.set_corner_radius_all(radius)
			paper.draw_style_box(fill, Rect2(rect.position, Vector2(maxf(full, radius * 2.0), rect.size.y)))
			box.draw_center = false
		paper.draw_style_box(box, rect)
		_write(button["text"], rect, button["size"], CREAM)


## Night 7's button: the plank tears, shifts sideways in red and blue ghosts, and is full of snow.
func _glitch_plank(paper: CanvasItem, rect: Rect2, lit: bool, text: String, size_: int) -> void:
	var bad := _rng.randf() < 0.18 # now and then it jumps hard
	var shake := Vector2(_rng.randf_range(-3.0, 3.0) * (3.0 if bad else 1.0), _rng.randf_range(-1.5, 1.5))
	var ghost := _rng.randf_range(6.0, 16.0)
	paper.draw_rect(Rect2(rect.position + Vector2(-ghost, 1.0), rect.size), Color(1.0, 0.1, 0.1, 0.5))
	paper.draw_rect(Rect2(rect.position + Vector2(ghost, -1.0), rect.size), Color(0.1, 0.8, 1.0, 0.45))
	var moved := Rect2(rect.position + shake, rect.size)
	BarnMenu.plank(paper, moved, lit)
	for k in 8: # torn bars through it
		var y := rect.position.y + _rng.randf() * rect.size.y
		var cut := Rect2(rect.position.x - 8.0 + _rng.randf_range(-14.0, 14.0), y, rect.size.x + 16.0, _rng.randf_range(3.0, 9.0))
		paper.draw_rect(cut, Color(0.02, 0.02, 0.03, 0.7) if k % 2 == 0 else Color(0.95, 0.9, 0.8, 0.35))
	for k in 420: # snow
		var v := _rng.randf()
		paper.draw_rect(Rect2(rect.position.x - 6.0 + _rng.randf() * (rect.size.x + 12.0), rect.position.y - 4.0 + _rng.randf() * (rect.size.y + 8.0),
				_rng.randf_range(3.0, 22.0), _rng.randf_range(1.0, 4.0)), Color(v, v, v, _rng.randf_range(0.3, 0.9)))
	_write(text, Rect2(moved.position + Vector2(-2.0, 0.0), moved.size), size_ - 4, Color(1.0, 0.2, 0.2, 0.6))
	_write(text, Rect2(moved.position + Vector2(2.0, 0.0), moved.size), size_ - 4, Color(0.2, 0.9, 1.0, 0.5))
	if _rng.randf() > 0.12: # and the lettering drops out for a frame
		_write(text, moved, size_ - 4, CREAM)


## The open page of the concept art book: the picture, as large as fits, over its caption.
func _draw_art() -> void:
	if not _leaves.has(leaf):
		_leaves[leaf] = load("res://assets/art_book/%s.jpg" % ART_BOOK[leaf][0])
	var art: Texture2D = _leaves[leaf]
	var size_ := art.get_size() * minf(ART_FRAME.size.x / art.get_width(), ART_FRAME.size.y / art.get_height())
	var at := Rect2(ART_FRAME.get_center() - size_ / 2.0, size_)
	_page_layer.draw_rect(at.grow(4), CREAM)
	_page_layer.draw_texture_rect(art, at, false)
	_write("%s   %d/%d" % [ART_BOOK[leaf][1], leaf + 1, ART_BOOK.size()], Rect2(0, 356, TUBE.x, 34), 22, CREAM)


func _write(text: String, rect: Rect2, font_size: int, color: Color) -> void:
	if inserted == 1:
		BarnMenu.letters(_page_layer, text, rect.get_center(), font_size, color)
		return
	var at := Vector2(rect.position.x, rect.get_center().y + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0)
	_page_layer.draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, 14, INK)
	_page_layer.draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, 4, color)
	_page_layer.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, color)
