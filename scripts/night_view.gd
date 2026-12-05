class_name NightView
extends Control
## Draws a night from the images rendered in Blender (see blender/render_*.py).

signal finished(survived: bool)
signal notice_seen ## The missing notice was on screen, with a clear picture.

const VIEW := Vector2(1280, 720)
const WORLD_W := 1920.0
const ROOM_NAMES := {
	"1A": "Bedroom Stage", "1B": "Studio Floor", "2": "Prop Store",
	"3": "Playroom Set", "4A": "West Hall", "4B": "West Corner",
	"5": "Wardrobe", "6": "Supper Set", "7A": "East Hall", "7B": "East Corner",
}
## Floor plan, drawn over the feed: the studio as walked in the after-hours jobs, to scale
## (blender/export_pantry3d.py LAYOUT). Each room with a camera is also its button.
const MAP := {
	"1A": Rect2(1150, 453, 63, 53), "5": Rect2(1116, 525, 42, 42),
	"1B": Rect2(1160, 507, 63, 63), "6": Rect2(1224, 507, 45, 43),
	"3": Rect2(1112, 573, 46, 42), "4A": Rect2(1159, 572, 20, 87),
	"7A": Rect2(1204, 572, 20, 87), "2": Rect2(1115, 616, 42, 42),
	"4B": Rect2(1152, 660, 22, 29), "7B": Rect2(1208, 660, 22, 29),
}
## Rooms without a camera.
const MAP_BOOTH := Rect2(1176, 660, 31, 32)
const MAP_GENERATOR := Rect2(1225, 574, 42, 41)
const MAP_PANTRY := Rect2(1215, 469, 32, 36)
## Doorways between rooms.
const MAP_DOORS := [
	Rect2(1172, 672, 6, 9), Rect2(1204, 672, 6, 9), Rect2(1164, 656, 9, 6), Rect2(1209, 656, 9, 6),
	Rect2(1155, 640, 6, 9), Rect2(1155, 591, 6, 9), Rect2(1164, 568, 9, 6), Rect2(1222, 596, 6, 9),
	Rect2(1209, 568, 9, 6), Rect2(1156, 553, 6, 9), Rect2(1220, 536, 6, 9), Rect2(1177, 504, 9, 6),
	Rect2(1227, 504, 9, 6),
]
## Must match `bulge` in shaders/cctv.gdshader.
const LENS_BULGE := 0.16
## The order names appear in inside a camera image's filename.
const CAST_ORDER := ["odette", "wallace", "barnaby", "pippin", "understudy"]
const MUTE_BUTTON := Rect2(64, 124, 150, 32)
const MONITOR_BAR := Rect2(340, 646, 600, 36)

## Test menu: every look at a hall camera finds one of the papers.
static var always_poster := false

var sim := NightSim.new()
var with_call := false ## Set by main.gd before the night begins.
var knows_notice := false ## The newspaper only appears once the notice has been seen.
var poster := "" ## "", "missing" or "news"
## Clickable areas, exported by the Blender scripts so they match the art.
var buttons := load_rects("res://assets/booth_buttons.json") ## World coordinates.
var pippin_spots := load_rects("res://assets/pippin_spots.json")
var caption := ""
var paused := false
var pause_menu := PauseMenu.new()

var _caption_time := 0.0
var _twitch_time := 0.0
var _twitch_cast: Array = []
var _twitch_who := ""
var _static_time := 0.0
var _stale := {} ## Rooms that changed unseen; next look shows brief static.
var _end_time := -1.0
var _killer := ""
var _jumpscare: Array[Texture2D] = []
var _textures := {}
var _tilt := {"L": 0.0, "R": 0.0} ## Seconds each lit doorway visitor has been looked at.
var _call: Array = [] ## Subtitles of the phone call: [start, length, text].
var _call_time := 0.0
var _heard := {} ## Last frame's doors, lights and monitor; changes make a sound.
var _cctv := ColorRect.new()
var _camcorder := CamcorderLayer.new() ## The booth and jumpscares.
var _hud := Control.new() ## Above the CCTV effect, so it stays sharp.


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var effect := ShaderMaterial.new()
	effect.shader = preload("res://shaders/cctv.gdshader")
	effect.set_shader_parameter("bulge", LENS_BULGE)
	_cctv.material = effect
	for layer: Control in [_cctv, _hud]:
		layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		layer.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(layer)
		if layer == _cctv:
			add_child(_camcorder)
	_hud.draw.connect(_draw_hud)
	sim.moved.connect(_on_moved)
	sim.twitched.connect(_on_twitched)
	sim.cue.connect(show_caption)
	sim.died.connect(_on_died)
	sim.won.connect(func() -> void: finished.emit(true))
	_heard = _sound_state()
	if with_call:
		_start_call()
	add_child(pause_menu) # Last, so it is on top of everything.
	pause_menu.resumed.connect(func() -> void: paused = false)


## Esc: the game stops and the pause menu comes up. Its Resume (or Esc again) goes on.
func pause() -> void:
	paused = true
	pause_menu.show_menu()


# --- The phone and the posters ----------------------------------------------

static func call_lines(night: int) -> Array:
	var calls: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/calls.json"))
	return calls.get(str(night), [])


func _start_call() -> void:
	_call = call_lines(sim.night)
	_call_time = 0.0
	if not _call.is_empty():
		Sfx.play("call_%d" % sim.night, 0.5, -8.0)


func on_call() -> bool:
	return not _call.is_empty()


func mute_call() -> void:
	if on_call():
		_call = []
		Sfx.stop("call_%d" % sim.night)
		Sfx.play("click", 0.5)


func _tick_call(delta: float) -> void:
	if on_call():
		_call_time += delta
		if _call_time > _call[-1][0] + _call[-1][1] + 1.0:
			_call = []


func subtitle() -> String:
	for line: Array in _call:
		if _call_time >= line[0] and _call_time < line[0] + line[1] + 0.35:
			return line[2]
	return ""


func _roll_poster() -> void:
	poster = ""
	if sim.monitor_up and sim.cam in NightConfig.POSTER_CAMS \
			and (always_poster or randf() < NightConfig.POSTER_CHANCE[sim.night - 1]):
		poster = "news" if knows_notice and randf() < 0.5 else "missing"


func _note_poster() -> void:
	if poster == "missing" and not knows_notice and sim.monitor_up and _static_time <= 0.0:
		knows_notice = true
		notice_seen.emit()


static func load_rects(path: String) -> Dictionary:
	var rects := {}
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for key: String in data:
		var r: Array = data[key]
		rects[key] = Rect2(r[0], r[1], r[2], r[3])
	return rects


static func cam_path(cam: String, cast: Array, mover := "", paper := "") -> String:
	var names := CAST_ORDER.filter(func(who: String) -> bool: return who in cast)
	return "res://assets/cams/cam_%s_%s%s%s.png" % [cam,
			"empty" if names.is_empty() else "_".join(names),
			"" if mover == "" else "__t_" + mover,
			"" if paper == "" else "__p_" + paper]


## Visitors have a picture for each step of their head tilt; the last is the plain one.
static func booth_path(door: bool, light: bool, visitor: bool, understudy: bool,
		tilt := NightConfig.TILT_FRAMES - 1) -> String:
	return "res://assets/office/booth_d%dl%dv%du%d%s.png" % [
			int(door), int(light), int(visitor), int(understudy),
			"_t%d" % tilt if visitor and tilt < NightConfig.TILT_FRAMES - 1 else ""]


## How far a doorway visitor has tipped its head.
func tilt_frame(side: String) -> int:
	return clampi(int((_tilt[side] - NightConfig.TILT_WAIT_SEC) * NightConfig.TILT_FPS),
			0, NightConfig.TILT_FRAMES - 1)


func _booth_side_path(side: String, tilt: int) -> String:
	var visitor := sim.occupant(NightSim.LEFT_DOOR if side == "L" else NightSim.RIGHT_DOOR)
	return booth_path(sim.door[side], sim.light[side], sim.light[side] and visitor != "",
			sim.understudy_state == "booth" and (sim.understudy_side < 0) == (side == "L"), tilt)


## In the dark they straighten up again, so every look at them is their first.
func _tick_tilt(delta: float) -> void:
	for side: String in _tilt:
		var room := NightSim.LEFT_DOOR if side == "L" else NightSim.RIGHT_DOOR
		if sim.over or sim.blackout or sim.monitor_up or not sim.light[side] or sim.occupant(room) == "":
			_tilt[side] = 0.0
		elif _tilt[side] > 0.0 or (sim.pan <= 0.0 if side == "L" else sim.pan >= 0.0):
			# It only begins once you are facing that way.
			var before: float = _tilt[side]
			_tilt[side] += delta
			if before < NightConfig.TILT_WAIT_SEC:
				# Load the pictures one by one during the stare, so the tilt is smooth.
				for frame in NightConfig.TILT_FRAMES:
					var path := _booth_side_path(side, frame)
					if not _textures.has(path):
						_texture(path)
						break
				if _tilt[side] >= NightConfig.TILT_WAIT_SEC:
					Sfx.play("tilt", -1.0 if side == "L" else 1.0, -8.0)


static func jumpscare_path(who: String, frame: int) -> String:
	return "res://assets/jumpscares/%s_%02d.png" % [who, frame]


func _texture(path: String) -> Texture2D:
	if not _textures.has(path):
		_textures[path] = load(path)
	return _textures[path]


func show_caption(text: String) -> void:
	caption = text
	_caption_time = 4.0
	Sfx.cue(text)


func cast_in(room: String) -> Array:
	var cast: Array = sim.pos.keys().filter(
			func(who: String) -> bool: return sim.pos[who] == room)
	if room == "5" and sim.understudy_state == "cam":
		cast.append("understudy")
	return cast


func _on_moved(who: String, from: String, to: String) -> void:
	_stale[from] = true
	_stale[to] = true
	if sim.watching(from):
		_twitch_cast = cast_in(from).filter(
				func(other: String) -> bool: return other != who) + [who]
		_begin_twitch(who)
	elif sim.watching(to):
		_lose_signal()


func _on_twitched(who: String, room: String) -> void:
	_twitch_cast = cast_in(room)
	_begin_twitch(who)


func _begin_twitch(who: String) -> void:
	_twitch_who = who
	_twitch_time = NightConfig.twitch_seconds()


func _lose_signal() -> void:
	_static_time = randf_range(NightConfig.SIGNAL_LOSS_MIN_SEC, NightConfig.SIGNAL_LOSS_MAX_SEC)
	_stale.erase(sim.cam)


func _on_died(who: String) -> void:
	_killer = who
	_call = []
	Sfx.quiet(true)
	Sfx.mic(true)
	Sfx.play("scare_" + who)
	for i in NightConfig.JUMPSCARE_FRAMES:
		_jumpscare.append(load(jumpscare_path(who, i)))
	_end_time = NightConfig.jumpscare_seconds() + 1.5


# --- Sound ------------------------------------------------------------------

func _sound_state() -> Dictionary:
	return {"door L": sim.door["L"], "door R": sim.door["R"], "light L": sim.light["L"],
			"light R": sim.light["R"], "monitor": sim.monitor_up, "cam": sim.cam, "blackout": sim.blackout}


## The noise of everything that changed since the last frame, however it changed.
func _play_changes() -> void:
	var now := _sound_state()
	var was := _heard
	_heard = now
	if now["blackout"]:
		if not was["blackout"]:
			Sfx.play("power_down")
		return
	for side: String in ["L", "R"]:
		var pan := -1.0 if side == "L" else 1.0
		if now["door " + side] != was["door " + side]:
			Sfx.play("door_shut" if now["door " + side] else "door_open", pan, -2.0)
		if now["light " + side] != was["light " + side]:
			Sfx.play("light_on" if now["light " + side] else "click", pan, -4.0)
	if now["monitor"] != was["monitor"]:
		Sfx.play("monitor_up" if now["monitor"] else "monitor_down", 0.0, -5.0)
	elif now["cam"] != was["cam"] and now["monitor"]:
		Sfx.play("cam_switch", 0.0, -6.0)


## Every loop that belongs to this moment.
func ambience() -> Dictionary:
	if _end_time >= 0.0:
		return {"static_loop": -10.0} if _end_time < 1.5 else {}
	if sim.blackout:
		return {"blackout_loop": -4.0, "heart_loop": -10.0, "mic_loop": -19.0}
	var loops := {"booth_loop": -14.0}
	if sim.light["L"] or sim.light["R"]:
		loops["light_loop"] = [-10.0, float(sim.light["R"]) - float(sim.light["L"])]
	if sim.monitor_up:
		loops["cctv_loop"] = -14.0
		if _twitch_time > 0.0 or _static_time > 0.0:
			loops["static_loop"] = -17.0
		elif sim.cam == "6" and sim.pos["wallace"] == "6":
			loops["pans_loop"] = -5.0
	else:
		loops["camcorder_loop"] = -22.0
		loops["mic_loop"] = -19.0
	match sim.pos["wallace"]:
		"7A": loops["drag_loop"] = [-21.0, 1.0]
		"7B": loops["drag_loop"] = [-13.0, 1.0]
		NightSim.RIGHT_DOOR: loops["breath_loop"] = [-13.0, 1.0]
	if sim.pos["odette"] == NightSim.LEFT_DOOR:
		loops["pages_loop"] = [-8.0, -1.0]
	if NightSim.INSIDE in sim.pos.values():
		loops["breath_loop"] = -9.0
	if sim.understudy_state == "booth":
		loops["drip_loop"] = [-5.0, float(sim.understudy_side)]
		loops["heart_loop"] = -8.0
	return loops


func _process(delta: float) -> void:
	Sfx.hold(paused)
	if paused:
		queue_redraw()
		return
	_camcorder.advance(delta)
	if _end_time >= 0.0:
		_end_time -= delta
		if _end_time < 0.0:
			finished.emit(false)
			return
	if not sim.monitor_up:
		var x := get_local_mouse_position().x / VIEW.x
		var dir := -1.0 if x < 0.2 else (1.0 if x > 0.8 else 0.0)
		sim.pan = clampf(sim.pan + dir * 2.2 * Settings.sensitivity * delta, -1.0, 1.0)
	if _twitch_time > 0.0:
		_twitch_time -= delta
		if _twitch_time <= 0.0:
			_lose_signal()
	_static_time = maxf(_static_time - delta, 0.0)
	_caption_time = maxf(_caption_time - delta, 0.0)
	sim.tick(delta)
	_tick_tilt(delta)
	_tick_call(delta)
	_note_poster()
	Sfx.mic(not sim.monitor_up or _end_time >= 0.0)
	_play_changes()
	Sfx.ambience(ambience())
	queue_redraw()


func look_at_cam(id: String) -> void:
	sim.select_cam(id)
	_refresh_feed()


func _refresh_feed() -> void:
	_roll_poster()
	_twitch_time = 0.0
	_static_time = 0.5 if _stale.has(sim.cam) else 0.12
	_stale.erase(sim.cam)


func toggle_monitor() -> void:
	sim.toggle_monitor()
	_refresh_feed()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			if not paused:
				pause()
		elif paused:
			return
		elif event.keycode == KEY_SPACE:
			toggle_monitor()
		elif event.keycode == KEY_M:
			mute_call()
		elif event.keycode >= KEY_0 and event.keycode <= KEY_9:
			look_at_cam(NightSim.CAMS[posmod(event.keycode - KEY_1, 10)])


func _gui_input(event: InputEvent) -> void:
	if paused or not (event is InputEventMouseButton and event.pressed \
			and event.button_index == MOUSE_BUTTON_LEFT):
		return
	var at: Vector2 = event.position
	if on_call() and MUTE_BUTTON.has_point(at):
		mute_call()
	elif MONITOR_BAR.has_point(at):
		toggle_monitor()
	elif sim.monitor_up:
		for id: String in MAP:
			if MAP[id].has_point(at):
				look_at_cam(id)
				return
		if _static_time <= 0.0 and _twitch_time <= 0.0 \
				and pippin_spots.get(sim.cam, Rect2()).has_point(through_lens(at)):
			sim.click_pippin()
	else:
		var world := _camcorder.through(at) + Vector2(_scroll(), 0)
		for key: String in buttons:
			if buttons[key].has_point(world):
				var parts := key.split(" ")
				if key == "nose":
					honk(world.x)
				elif parts[0] == "door":
					sim.toggle_door(parts[1])
				else:
					sim.toggle_light(parts[1])


## Barnaby's nose on the cast poster, at x across the booth picture: it honks.
func honk(x: float) -> void:
	Sfx.play("honk", x / WORLD_W * 2.0 - 1.0, -4.0)


func _scroll() -> float:
	return (sim.pan + 1.0) * 0.5 * (WORLD_W - VIEW.x)


## Where on the flat camera image a point on the bulging screen looks.
static func through_lens(at: Vector2) -> Vector2:
	if not Settings.cctv:
		return at # No lens: the picture is flat.
	var c := at / VIEW - Vector2(0.5, 0.5)
	c *= (1.0 + LENS_BULGE * c.dot(c)) / (1.0 + LENS_BULGE * 0.5)
	return (c + Vector2(0.5, 0.5)) * VIEW


# --- Drawing ----------------------------------------------------------------

func _text(at: Vector2, text: String, font_size := 20, color := Color(0.75, 0.72, 0.6),
		canvas: Control = _hud) -> void:
	canvas.draw_string(ThemeDB.fallback_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _static(amount: float) -> void:
	draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0.08, 0.09, 0.08, amount))
	for i in int(1400 * amount):
		draw_rect(Rect2(randf() * VIEW.x, randf() * VIEW.y, randf_range(4, 40), 3),
				Color(1, 1, 1, randf() * 0.5 * amount))


func _draw() -> void:
	var watching := sim.monitor_up and _end_time < 0.0
	_cctv.visible = watching and Settings.cctv
	_camcorder.visible = not watching
	_camcorder.set_glitch(1.0 if _end_time >= 0.0 else 0.0)
	_hud.visible = _end_time < 0.0
	_hud.queue_redraw()
	if _end_time >= 0.0:
		_draw_jumpscare()
		return
	if sim.monitor_up:
		_draw_monitor()
	else:
		_draw_booth()


func _draw_jumpscare() -> void:
	var t := NightConfig.jumpscare_seconds() + 1.5 - _end_time
	var frame := int(t * NightConfig.JUMPSCARE_FPS)
	if frame < _jumpscare.size():
		draw_texture_rect(_jumpscare[frame], Rect2(Vector2.ZERO, VIEW), false)
	else:
		_static(1.0)


## Each booth image holds both sides in the same state, so the two halves are
## drawn from whichever image matches that side.
func _draw_booth() -> void:
	var half := Vector2(WORLD_W * 0.5, VIEW.y)
	for side: String in ["L", "R"]:
		var path := "res://assets/office/booth_dark.png"
		if not sim.blackout:
			path = _booth_side_path(side, tilt_frame(side))
		var from := Rect2(Vector2(0.0 if side == "L" else half.x, 0), half)
		draw_texture_rect_region(_texture(path), Rect2(from.position - Vector2(_scroll(), 0), half), from)


func _draw_monitor() -> void:
	var cast := cast_in(sim.cam)
	var mover := ""
	if _twitch_time > 0.0:
		cast = _twitch_cast
		# Stepped at 12 fps between two poses.
		if int(_twitch_time * NightConfig.TWITCH_FPS) % 2 == 0:
			mover = _twitch_who
	(_cctv.material as ShaderMaterial).set_shader_parameter(
			"blood", 0.8 if "understudy" in cast else 0.0)
	draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0.06, 0.075, 0.06))
	if sim.cam == "6":
		_text(Vector2(470, 340), "VIDEO LOST - AUDIO ONLY", 26, Color(0.75, 0.72, 0.6), self)
	else:
		draw_texture_rect(_texture(cam_path(sim.cam, cast, mover, poster)), Rect2(Vector2.ZERO, VIEW), false)
	if _twitch_time > 0.0:
		_static(1.0 - _twitch_time / NightConfig.twitch_seconds())
	elif _static_time > 0.0:
		_static(1.0)
	else:
		_static(0.06)


func _draw_feed_labels() -> void:
	_text(Vector2(40, 60), "CAM %s  %s" % [sim.cam, ROOM_NAMES[sim.cam]], 26)
	# Night time runs 40 times faster than real time: 90 s to the hour.
	var clock := int(sim.time * 3600.0 / NightConfig.HOUR_LENGTH_SEC)
	var hour := clock / 3600
	_text(Vector2(40, 88), "%02d:%02d:%02d AM" % [
			12 if hour == 0 else hour, clock / 60 % 60, clock % 60], 18)
	if fmod(sim.time, 1.6) < 0.9:
		_hud.draw_circle(Vector2(48, 108), 6.0, Color(0.7, 0.08, 0.05))
	_text(Vector2(62, 114), "REC", 18)


func _draw_map() -> void:
	var line := Color(0.72, 0.78, 0.66, 0.55)
	for room: Rect2 in [MAP_GENERATOR, MAP_PANTRY, MAP_BOOTH]:
		_hud.draw_rect(room, Color(0, 0, 0, 0.18))
		_hud.draw_rect(room, Color(line, 0.3), false, 1.5)
	for id: String in MAP:
		var lit := id == sim.cam
		_hud.draw_rect(MAP[id], Color(0.45, 0.62, 0.22, 0.45) if lit else Color(0, 0, 0, 0.28))
		_hud.draw_rect(MAP[id], line, false, 1.5)
	for door: Rect2 in MAP_DOORS:
		_hud.draw_rect(door, Color(0.5, 0.55, 0.45, 0.75))
	for id: String in MAP:
		# A little camera with its number underneath.
		var c: Vector2 = MAP[id].get_center()
		var ink := Color(0.95, 1.0, 0.8) if id == sim.cam else Color(0.78, 0.8, 0.68, 0.85)
		_hud.draw_rect(Rect2(c + Vector2(-8, -13), Vector2(11, 8)), ink)
		_hud.draw_colored_polygon(PackedVector2Array([
				c + Vector2(3, -9), c + Vector2(9, -13), c + Vector2(9, -5)]), ink)
		_hud.draw_string(ThemeDB.fallback_font, c + Vector2(-25, 11), id,
				HORIZONTAL_ALIGNMENT_CENTER, 50, 14, ink)
	_hud.draw_string(ThemeDB.fallback_font, MAP_BOOTH.get_center() + Vector2(-19, 5), "YOU",
			HORIZONTAL_ALIGNMENT_CENTER, 38, 11, Color(0.85, 0.7, 0.4, 0.9))


func _draw_hud() -> void:
	if sim.monitor_up:
		_draw_feed_labels()
		_draw_map()
	if not sim.blackout:
		_text(Vector2(64, 640), "Power %d%%" % ceili(sim.power), 22)
		for i in sim.bars():
			_hud.draw_rect(Rect2(64 + i * 18, 652, 14, 24),
					Color(0.3, 0.5, 0.15) if i < 2 else Color(0.6, 0.35, 0.1))
		_hud.draw_rect(MONITOR_BAR, Color(0.2, 0.2, 0.17, 0.7))
		_hud.draw_string(ThemeDB.fallback_font, MONITOR_BAR.position + Vector2(0, 25), "MONITOR",
				HORIZONTAL_ALIGNMENT_CENTER, MONITOR_BAR.size.x, 18, Color(0.75, 0.72, 0.6))
	_text(Vector2(1124, 66), "%d AM" % (12 if sim.hour() == 0 else sim.hour()), 30)
	_text(Vector2(1124, 94), "Night %d" % sim.night, 18)
	if _caption_time > 0.0 and Settings.shows(caption):
		_text(Vector2(440, 622), caption, 22, Color(0.9, 0.88, 0.75))
	if on_call():
		_hud.draw_rect(MUTE_BUTTON, Color(0.1, 0.1, 0.085, 0.75))
		_hud.draw_rect(MUTE_BUTTON, Color(0.75, 0.72, 0.6, 0.5), false, 1.5)
		_hud.draw_string(ThemeDB.fallback_font, MUTE_BUTTON.position + Vector2(0, 22), "Mute call  [M]",
				HORIZONTAL_ALIGNMENT_CENTER, MUTE_BUTTON.size.x, 16, Color(0.78, 0.76, 0.66))
		if subtitle() != "" and Settings.subtitles:
			var font := ThemeDB.fallback_font
			var size := font.get_multiline_string_size(subtitle(), HORIZONTAL_ALIGNMENT_CENTER, 760, 21)
			_hud.draw_rect(Rect2(640 - size.x * 0.5 - 14, 82, size.x + 28, size.y + 14), Color(0, 0, 0, 0.6))
			_hud.draw_multiline_string(font, Vector2(260, 88 + font.get_ascent(21)), subtitle(),
					HORIZONTAL_ALIGNMENT_CENTER, 760, 21, -1, Color(0.92, 0.9, 0.78))
