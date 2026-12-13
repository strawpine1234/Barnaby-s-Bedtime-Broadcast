class_name BarnDishes
extends Control
## Washing one plate on night 1's shift: scrub the food off, rinse the suds away. Laid out like a handheld
## cooking game, two screens one above the other. step() runs it from the mouse, so the tests can play it.

signal washed ## The plate is clean.
signal broke ## The time ran out: the plate slips and smashes.
signal left ## Step away: after the sparkle, or Esc part way.

## Loaded when needed: a preload here would make the script and its scene wait on each other.
const SCENE_PATH := "res://scenes/barn/barn_dishes.tscn"
const TOP := Rect2(400, 6, 480, 348)
const BOTTOM := Rect2(400, 366, 480, 348)
const CENTRE := Vector2(640, 540) ## The plate's middle.
const PLATE := 150.0
const SQUASH := 0.88 ## Seen a little from the near side.
const SPONGE := 46.0 ## How far round it the sponge cleans.
const STREAM := 58.0 ## How far round it the water rinses.
const RUB := 300.0 ## Pixels of rubbing that take a stain right off.
const SECONDS := 20.0
const SHINE_SEC := 1.6
const INK := Color(0.22, 0.12, 0.1)

var phase := "scrub" ## scrub, rinse, shine (it is clean), or broke (the time ran out).
var broke_while := "" ## Which of scrub or rinse the plate broke in.
var number := 1
var time_left := SECONDS
var stains: Array[Dictionary] = [] ## "at" on screen, "r", "dirt" 1 to 0.
var bubbles: Array[Dictionary] = [] ## "at", "r".
var rating := ""
var held_still := false ## The game is paused.
var rng := RandomNumberGenerator.new()

var _mouse := CENTRE
var _held := false
var _rubbed := 0.0 ## Since the last bubble.
var _sound := 0.0
var _shine := 0.0
var _clock := 0.0
var _font: SystemFont = preload("res://scenes/barn/dishes_font.tres")


## The screen is a scene; make one with this, not BarnDishes.new().
static func create() -> BarnDishes:
	return (load(SCENE_PATH) as PackedScene).instantiate()


func start(which: int) -> void:
	number = which
	phase = "scrub"
	time_left = SECONDS
	rating = ""
	broke_while = ""
	_shine = 0.0
	_rubbed = 0.0
	_held = false
	_mouse = CENTRE + Vector2(170, 100)
	bubbles.clear()
	stains.clear()
	# One big puddle of sauce, off to a side, and splashes round it.
	var puddle := Vector2.from_angle(rng.randf() * TAU) * 28.0
	for i in 8:
		_stain(puddle + Vector2.from_angle(i * TAU / 7.0) * (0.0 if i == 7 else rng.randf_range(24.0, 44.0)),
				rng.randf_range(22.0, 34.0))
	for i in 7:
		_stain(Vector2.from_angle(i * TAU / 7.0 + rng.randf()) * rng.randf_range(70.0, 108.0), rng.randf_range(7.0, 15.0))


func _stain(from_middle: Vector2, r: float) -> void:
	stains.append({"at": CENTRE + Vector2(from_middle.x, from_middle.y * SQUASH), "r": r, "dirt": 1.0})


## How much of the job in hand is done, 0 to 1.
func progress() -> float:
	if phase != "scrub":
		return 1.0
	var dirt := 0.0
	for s: Dictionary in stains:
		dirt += s["dirt"]
	return 1.0 - dirt / maxf(stains.size(), 1.0)


## mouse: where the pointer is on the 1280 x 720 screen. held: the left button.
func step(delta: float, mouse: Vector2, held: bool) -> void:
	var moved := minf(mouse.distance_to(_mouse), 60.0) if held and _held else 0.0
	_mouse = mouse
	_held = held
	_clock += delta
	_sound -= delta
	match phase:
		"scrub":
			time_left = maxf(time_left - delta, 0.0)
			_scrub(moved)
			_check_time()
		"rinse":
			time_left = maxf(time_left - delta, 0.0)
			if held:
				_rinse()
			_check_time()
		"shine", "broke":
			_shine += delta
			if _shine >= SHINE_SEC and _shine - delta < SHINE_SEC:
				left.emit()


## Out of time: the plate slips out of your hands and smashes (unless that last bit of rinsing just finished it).
func _check_time() -> void:
	if time_left > 0.0 or phase not in ["scrub", "rinse"]:
		return
	broke_while = phase
	phase = "broke"
	_shine = 0.0
	rating = "SMASH!"
	Sfx.play("barn_glass", 0.0, -5.0)
	broke.emit()


func _on_plate(at: Vector2, more := 0.0) -> bool:
	var off := at - CENTRE
	return Vector2(off.x, off.y / SQUASH).length() < PLATE + more


func _scrub(moved: float) -> void:
	if moved <= 0.5 or not _on_plate(_mouse, 20.0):
		return
	var dirty := false
	for s: Dictionary in stains:
		if s["dirt"] > 0.0 and _mouse.distance_to(s["at"]) < SPONGE + s["r"] * 0.5:
			s["dirt"] = maxf(s["dirt"] - moved / RUB, 0.0)
			dirty = true
	_rubbed += moved
	while _rubbed > 16.0: # Suds come up as you work.
		_rubbed -= 16.0
		var at := _mouse + Vector2(rng.randf_range(-34, 34), rng.randf_range(-26, 26))
		if _on_plate(at, -12.0):
			bubbles.append({"at": at, "r": rng.randf_range(7.0, 17.0)})
			if bubbles.size() > 80:
				bubbles.pop_front()
	if _sound <= 0.0:
		_sound = 0.2
		Sfx.play("scrub", 0.0, -9.0 if dirty else -14.0)
	if progress() >= 0.999:
		phase = "rinse"
		_sound = 0.0
		Sfx.play("click", 0.0, -8.0)


func _rinse() -> void:
	if _sound <= 0.0:
		_sound = 0.35
		Sfx.play("water", 0.0, -10.0)
	for i in range(bubbles.size() - 1, -1, -1):
		if _mouse.distance_to(bubbles[i]["at"]) < STREAM:
			bubbles.remove_at(i)
	if bubbles.is_empty():
		phase = "shine"
		_shine = 0.0
		rating = "PERFECT!" if time_left > 8.0 else ("GREAT!" if time_left > 0.0 else "CLEAN!")
		Sfx.play("done", 0.0, -8.0)
		washed.emit()


func _process(delta: float) -> void:
	if not visible or held_still:
		return
	step(minf(delta, 0.05), get_local_mouse_position(), Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))
	queue_redraw()


# --- Drawing ------------------------------------------------------------------

func _text(at: Vector2, words: String, size_: int, color: Color, width := -1.0, outline := Color(0, 0, 0, 0)) -> void:
	var align := HORIZONTAL_ALIGNMENT_CENTER if width > 0.0 else HORIZONTAL_ALIGNMENT_LEFT
	if outline.a > 0.0:
		draw_string_outline(_font, at, words, align, width, size_, 10, outline)
	draw_string(_font, at, words, align, width, size_, color)


func _panel(rect: Rect2, color: Color, radius: int, border := Color(0, 0, 0, 0), thick := 0) -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(radius)
	box.border_color = border
	box.set_border_width_all(thick)
	box.anti_aliasing = true
	draw_style_box(box, rect)


func _oval(at: Vector2, rx: float, ry: float, color: Color, turn := 0.0) -> void:
	var points := PackedVector2Array()
	for i in 40:
		var p := Vector2(cos(i * TAU / 40.0) * rx, sin(i * TAU / 40.0) * ry)
		points.append(at + p.rotated(turn))
	draw_colored_polygon(points, color)
	points.append(points[0])
	draw_polyline(points, color, 1.0, true)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), Color(0.04, 0.03, 0.04, 0.9))
	_draw_top()
	_draw_bottom()


func _draw_top() -> void:
	_panel(TOP.grow(5), Color(0.18, 0.2, 0.25), 16)
	draw_rect(TOP, Color(1.0, 0.86, 0.88))
	for i in 12: # Gingham.
		draw_rect(Rect2(TOP.position.x + i * 40.0, TOP.position.y, 20, TOP.size.y), Color(0.96, 0.45, 0.58, 0.22))
	for i in 9:
		draw_rect(Rect2(TOP.position.x, TOP.position.y + i * 40.0, TOP.size.x, minf(20.0, TOP.size.y - i * 40.0)),
				Color(0.96, 0.45, 0.58, 0.22))
	var title: String = {"scrub": "Wash the plate!", "rinse": "Rinse it off!", "shine": "All clean!", "broke": "Oh no!"}[phase]
	var pill := Rect2(TOP.position + Vector2(40, 18), Vector2(400, 62))
	_panel(pill, Color.WHITE, 31, Color(0.93, 0.4, 0.55), 5)
	_text(pill.position + Vector2(0, 43), title, 32, INK, pill.size.x)
	# The clock.
	var dial := TOP.position + Vector2(112, 188)
	draw_circle(dial + Vector2(0, 5), 70.0, Color(0, 0, 0, 0.18), true, -1.0, true)
	draw_circle(dial, 70.0, Color(0.93, 0.4, 0.55), true, -1.0, true)
	draw_circle(dial, 60.0, Color.WHITE, true, -1.0, true)
	var gone := 1.0 - time_left / SECONDS
	if gone > 0.001:
		var wedge := PackedVector2Array([dial])
		for i in 33:
			wedge.append(dial + Vector2.from_angle(-PI / 2 + gone * TAU * i / 32.0) * 58.0)
		draw_colored_polygon(wedge, Color(1.0, 0.85, 0.55))
	for i in 12:
		var d := Vector2.from_angle(i * TAU / 12.0)
		draw_line(dial + d * 50.0, dial + d * 57.0, INK, 3.0, true)
	var count := Rect2(dial - Vector2(38, 26), Vector2(76, 52))
	_panel(count, Color(1.0, 0.55, 0.12), 12, Color.WHITE, 4)
	_text(count.position + Vector2(0, 39), "%d" % ceili(time_left), 34, Color.WHITE, count.size.x, Color(0.6, 0.25, 0.0))
	_draw_sally(TOP.position + Vector2(342, 214))
	if phase == "shine" or phase == "broke":
		var pop := 1.0 + 0.25 * maxf(0.0, 1.0 - _shine * 4.0)
		_text(TOP.position + Vector2(0, 132), rating, int(48 * pop), Color(1.0, 0.8, 0.1) if phase == "shine" else Color(1.0, 0.35, 0.3), TOP.size.x, INK)


## Sally the pig, cheering you on from the corner.
func _draw_sally(at: Vector2) -> void:
	var skin := Color(0.97, 0.66, 0.67)
	var deep := Color(0.86, 0.43, 0.49)
	var bob := sin(_clock * 4.0) * (5.0 if phase == "shine" else 2.0)
	var foot := TOP.end.y
	# Shoulders, gingham dress and apron, cut off by the screen's edge.
	draw_colored_polygon([Vector2(at.x - 74, foot), Vector2(at.x - 52, at.y + 62 + bob), Vector2(at.x + 52, at.y + 62 + bob),
			Vector2(at.x + 74, foot)], Color(0.3, 0.52, 0.82))
	draw_colored_polygon([Vector2(at.x - 38, foot), Vector2(at.x - 30, at.y + 82 + bob), Vector2(at.x + 30, at.y + 82 + bob),
			Vector2(at.x + 38, foot)], Color(0.98, 0.97, 0.92))
	for s: float in [-1.0, 1.0]:
		draw_line(Vector2(at.x + s * 27, at.y + 84 + bob), Vector2(at.x + s * 40, at.y + 62 + bob), Color(0.98, 0.97, 0.92), 10.0, true)
	var head := at + Vector2(0, bob)
	for s: float in [-1.0, 1.0]: # Ears.
		var tip := head + Vector2(s * 76, -66)
		draw_colored_polygon([head + Vector2(s * 20, -58), tip, head + Vector2(s * 70, -8)], skin)
		draw_colored_polygon([head + Vector2(s * 36, -50), head + Vector2(s * 66, -56), head + Vector2(s * 62, -24)], deep)
	_oval(head, 74.0, 68.0, skin)
	for s: float in [-1.0, 1.0]:
		_oval(head + Vector2(s * 48, 20), 14.0, 9.0, Color(0.95, 0.45, 0.52, 0.55))
		if phase == "broke":
			draw_circle(head + Vector2(s * 28, -8), 6.0, INK, true, -1.0, true) # Wide, shocked eyes.
			draw_circle(head + Vector2(s * 26, -10), 2.0, Color.WHITE, true, -1.0, true)
		else:
			draw_arc(head + Vector2(s * 28, -10), 13.0, PI * 1.12, PI * 1.88, 16, INK, 4.5, true) # Happy eyes.
	_oval(head + Vector2(0, 16), 28.0, 20.0, deep)
	_oval(head + Vector2(0, 14), 24.0, 17.0, Color(0.95, 0.56, 0.6))
	for s: float in [-1.0, 1.0]:
		_oval(head + Vector2(s * 10, 15), 4.5, 7.0, Color(0.5, 0.18, 0.22))
	if phase == "shine":
		_oval(head + Vector2(0, 49), 15.0, 11.0, Color(0.55, 0.12, 0.18))
		_oval(head + Vector2(0, 54), 9.0, 5.0, Color(0.95, 0.45, 0.5))
	elif phase == "broke":
		draw_arc(head + Vector2(0, 52), 15.0, PI * 1.2, PI * 1.8, 16, INK, 4.0, true) # A worried frown.
	else:
		draw_arc(head + Vector2(0, 38), 17.0, PI * 0.2, PI * 0.8, 16, INK, 4.0, true)
	# A yellow bow by one ear.
	var bow := head + Vector2(40, -62)
	for s: float in [-1.0, 1.0]:
		draw_colored_polygon([bow, bow + Vector2(s * 30, -16), bow + Vector2(s * 30, 14)], Color(1.0, 0.8, 0.2))
	draw_circle(bow, 8.0, Color(0.93, 0.62, 0.08), true, -1.0, true)


func _draw_bottom() -> void:
	_panel(BOTTOM.grow(5), Color(0.18, 0.2, 0.25), 16)
	draw_rect(BOTTOM, Color(0.36, 0.62, 0.85))
	var counter := BOTTOM.grow(-16)
	_panel(counter, Color(0.84, 0.88, 0.9), 20, Color(0.2, 0.42, 0.66), 6)
	for i in range(1, 8): # Tiles.
		draw_line(Vector2(counter.position.x + i * 56.0, counter.position.y + 6), Vector2(counter.position.x + i * 56.0,
				counter.end.y - 6), Color(0.72, 0.78, 0.82), 2.0)
	for i in range(1, 6):
		draw_line(Vector2(counter.position.x + 6, counter.position.y + i * 56.0), Vector2(counter.end.x - 6,
				counter.position.y + i * 56.0), Color(0.72, 0.78, 0.82), 2.0)
	if phase == "broke":
		_draw_shards()
		return
	# The plate.
	_oval(CENTRE + Vector2(6, 12), PLATE, PLATE * SQUASH, Color(0, 0, 0, 0.2))
	_oval(CENTRE, PLATE, PLATE * SQUASH, Color(0.68, 0.72, 0.76))
	_oval(CENTRE + Vector2(0, -2), PLATE - 3, (PLATE - 3) * SQUASH, Color(0.99, 0.99, 0.97))
	_oval(CENTRE + Vector2(0, 1), PLATE - 34, (PLATE - 34) * SQUASH, Color(0.86, 0.88, 0.88))
	_oval(CENTRE + Vector2(0, 3), PLATE - 39, (PLATE - 39) * SQUASH, Color(0.96, 0.96, 0.94))
	# Sauce, all of one colour first so the blobs run together.
	for s: Dictionary in stains:
		if s["dirt"] > 0.0:
			_oval(s["at"], s["r"] * 1.1, s["r"] * 0.95, Color(0.4, 0.17, 0.05, s["dirt"]))
	for i in stains.size():
		var s: Dictionary = stains[i]
		if s["dirt"] > 0.0:
			_oval(s["at"] + Vector2(-2, -2), s["r"] * 0.7, s["r"] * 0.55, Color(0.62, 0.27, 0.07, s["dirt"]))
			_oval(s["at"] + Vector2(-s["r"] * 0.35, -s["r"] * 0.3), s["r"] * 0.18, s["r"] * 0.1,
					Color(1.0, 0.75, 0.5, s["dirt"] * 0.8))
			if i % 3 == 0: # A bit of something stuck in it.
				_oval(s["at"] + Vector2(s["r"] * 0.2, s["r"] * 0.15), 7.0, 5.0, Color(0.92, 0.7, 0.22, s["dirt"]), i * 1.3)
				_oval(s["at"] + Vector2(-s["r"] * 0.3, s["r"] * 0.35), 4.0, 3.0, Color(0.3, 0.5, 0.2, s["dirt"]), i * 0.7)
	for b: Dictionary in bubbles:
		draw_circle(b["at"], b["r"], Color(1, 1, 1, 0.88), true, -1.0, true)
		draw_arc(b["at"], b["r"], 0, TAU, 24, Color(0.62, 0.76, 0.92), 2.0, true)
		draw_circle(b["at"] + Vector2(-0.35, -0.35) * b["r"], b["r"] * 0.22, Color(0.72, 0.86, 1.0), true, -1.0, true)
	if phase == "shine":
		for i in 5:
			var at := CENTRE + Vector2.from_angle(i * TAU / 5.0 - 1.2) * (62.0 + (i % 2) * 44.0)
			_sparkle(at, 20.0 + 12.0 * sin(_clock * 9.0 + i * 1.7))
	elif phase == "rinse":
		_draw_tap()
	else:
		_draw_sponge()


## The plate in four pieces, flung apart a little more for the first third of a second.
func _draw_shards() -> void:
	var spread := minf(_shine / 0.35, 1.0)
	spread = 1.0 - (1.0 - spread) * (1.0 - spread)
	var cuts := [0.3, 1.75, 3.2, 4.45]
	for i in cuts.size():
		var a0: float = cuts[i]
		var a1: float = cuts[(i + 1) % cuts.size()]
		if a1 <= a0:
			a1 += TAU
		var mid := (a0 + a1) / 2.0
		var away := Vector2.from_angle(mid) * (10.0 + 36.0 * spread)
		away.y *= SQUASH
		var rim := PackedVector2Array([CENTRE + away])
		var inner := PackedVector2Array([CENTRE + away + Vector2(0, 2)])
		for k in 13:
			var d := Vector2.from_angle(a0 + (a1 - a0) * k / 12.0)
			rim.append(CENTRE + away + Vector2(d.x * PLATE, d.y * PLATE * SQUASH))
			inner.append(CENTRE + away + Vector2(d.x * (PLATE - 34.0), d.y * (PLATE - 34.0) * SQUASH + 1.0))
		draw_colored_polygon(rim, Color(0.99, 0.99, 0.97))
		draw_colored_polygon(inner, Color(0.9, 0.91, 0.9))
		var edge := rim.duplicate()
		edge.append(edge[0])
		draw_polyline(edge, Color(0.55, 0.6, 0.66), 3.0, true)
	for i in 6: # Crumbs.
		draw_circle(CENTRE + Vector2.from_angle(i * 1.9 + 0.4) * (150.0 + 24.0 * (i % 3)) * Vector2(1.0, SQUASH), 4.0, Color(0.95, 0.95, 0.92))


func _draw_sponge() -> void:
	var at := _mouse
	var tilt := sin(_clock * 22.0) * 0.12 if _held else 0.0
	draw_set_transform(at + (Vector2.ZERO if _held else Vector2(0, -10)), -0.25 + tilt)
	_panel(Rect2(-50, -28, 100, 62), Color(0, 0, 0, 0.18), 18)
	_panel(Rect2(-48, -30, 96, 58), Color(0.98, 0.8, 0.2), 16, Color(0.8, 0.58, 0.06), 3)
	_panel(Rect2(-48, -36, 96, 30), Color(0.22, 0.62, 0.38), 14, Color(0.12, 0.42, 0.24), 3)
	for p: Vector2 in [Vector2(-30, 6), Vector2(-8, 16), Vector2(16, 4), Vector2(32, 16), Vector2(4, -1)]:
		draw_circle(p, 3.5, Color(0.84, 0.62, 0.08), true, -1.0, true)
	draw_set_transform(Vector2.ZERO)


## The tap's spray head, and its water while the button is down.
func _draw_tap() -> void:
	var head := _mouse + Vector2(34, -84)
	if _held:
		draw_colored_polygon([head + Vector2(-16, 10), head + Vector2(6, 22), _mouse + Vector2(30, 6), _mouse + Vector2(-34, -4)],
				Color(0.45, 0.76, 0.98, 0.55))
		for i in 9:
			var t := fposmod(_clock * 3.0 + i * 0.117, 1.0)
			var from := head + Vector2(-6 + (i % 3) * 5, 16)
			draw_circle(from.lerp(_mouse + Vector2((i % 5 - 2) * 14, 0), t), 4.0, Color(0.85, 0.95, 1.0), true, -1.0, true)
		draw_arc(_mouse, STREAM * 0.7, 0, TAU, 32, Color(0.6, 0.85, 1.0, 0.6), 4.0, true)
	draw_line(head + Vector2(12, -6), head + Vector2(84, -52), Color(0.34, 0.38, 0.44), 20.0, true)
	draw_line(head + Vector2(12, -6), head + Vector2(84, -52), Color(0.72, 0.76, 0.82), 12.0, true)
	draw_set_transform(head, -0.55)
	_panel(Rect2(-24, -16, 48, 34), Color(0.76, 0.8, 0.86), 10, Color(0.34, 0.38, 0.44), 3)
	_panel(Rect2(-28, 12, 40, 12), Color(0.2, 0.22, 0.26), 5)
	draw_set_transform(Vector2.ZERO)


func _sparkle(at: Vector2, r: float) -> void:
	var points := PackedVector2Array()
	for i in 8:
		points.append(at + Vector2.from_angle(i * TAU / 8.0) * (r if i % 2 == 0 else r * 0.24))
	draw_colored_polygon(points, Color(1.0, 0.86, 0.2))
	draw_circle(at, r * 0.18, Color.WHITE, true, -1.0, true)
