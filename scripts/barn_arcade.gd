class_name BarnArcade
extends Control
## The four cabinets the day shift playtests: Star Ranch, Cactus Hop, Pin Blaster and Moon Trucker.
## step() runs a game from what is held, so the tests can play them without a window.

signal passed
signal left ## Esc: step away from the cabinet.

const FIELD := Vector2(640, 480)
const AT := Vector2(320, 120) ## The picture's corner on the 1280 x 720 screen.
const TITLES := {"star": "STAR RANCH", "cactus": "CACTUS HOP", "pins": "PIN BLASTER", "truck": "MOON TRUCKER"}
const STAR_SHIPS := 12
const CACTI := 8
const PINS_NEEDED := 20
const TRUCK_SEC := 20.0
const GROUND := 380.0

var kind := "star"
var won := false
var score := 0
var crashes := 0
var rng := RandomNumberGenerator.new()

## Star Ranch.
var ship_x := 320.0
var shots: Array[Vector2] = []
var ships: Array[Vector2] = []
var sweep := 1.0
var cool := 0.0
## Cactus Hop.
var hop := 0.0
var hop_speed := 0.0
var cacti: Array[float] = []
## Pin Blaster.
var swing := 0.0
var ball := Vector2.ZERO
var rolling := false
var pins: Array[Vector2] = [] ## Those still standing.
var rolls := 0
## Moon Trucker.
var lane := 1
var rocks: Array[Vector2] = [] ## x is the lane, y the height on screen.
var driven := 0.0
var _spawn := 0.0
var _fire_was := false
var _side_was := 0

var _font := SystemFont.new()
var _over := 0.0 ## Since the win.


func _init() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_font.font_names = ["Consolas", "Courier New"]
	_font.font_weight = 700


func start(which: String) -> void:
	kind = which
	won = false
	crashes = 0
	_over = 0.0
	_reset()


## From the beginning, as after losing a go.
func _reset() -> void:
	score = 0
	ship_x = 320.0
	shots.clear()
	ships.clear()
	sweep = 1.0
	cool = 0.0
	for i in STAR_SHIPS:
		ships.append(Vector2(140.0 + (i % 6) * 72.0, 90.0 + (i / 6) * 56.0))
	hop = 0.0
	hop_speed = 0.0
	cacti.clear()
	swing = 0.0
	rolling = false
	rolls = 0
	_rack()
	lane = 1
	rocks.clear()
	driven = 0.0
	_spawn = 0.6


func _rack() -> void:
	pins.clear()
	for row in 4:
		for i in row + 1:
			pins.append(Vector2(320.0 + (i - row / 2.0) * 46.0, 190.0 - row * 34.0))


## side: -1, 0 or 1. fire: Space, held.
func step(delta: float, side: int, fire: bool) -> void:
	if won:
		return
	var pressed := fire and not _fire_was
	_fire_was = fire
	match kind:
		"star": _step_star(delta, side, fire)
		"cactus": _step_cactus(delta, pressed)
		"pins": _step_pins(delta, pressed)
		"truck": _step_truck(delta, side)
	_side_was = side


func _win() -> void:
	won = true
	Sfx.play("done", 0.0, -8.0)
	passed.emit()


func _crash() -> void:
	crashes += 1
	Sfx.play("fuse", 0.0, -12.0)
	_reset()


func _step_star(delta: float, side: int, fire: bool) -> void:
	ship_x = clampf(ship_x + side * 360.0 * delta, 30.0, FIELD.x - 30.0)
	cool -= delta
	if fire and cool <= 0.0:
		cool = 0.28
		shots.append(Vector2(ship_x, 420.0))
		Sfx.play("click", 0.0, -12.0)
	var turn := false
	for i in ships.size():
		ships[i].x += sweep * 70.0 * delta
		ships[i].y += 9.0 * delta
		turn = turn or ships[i].x > FIELD.x - 40.0 or ships[i].x < 40.0
	if turn:
		sweep = -sweep
		for i in ships.size():
			ships[i].x = clampf(ships[i].x, 40.0, FIELD.x - 40.0)
	for s in range(shots.size() - 1, -1, -1):
		shots[s].y -= 520.0 * delta
		var hit := -1
		for i in ships.size():
			if absf(ships[i].x - shots[s].x) < 24.0 and absf(ships[i].y - shots[s].y) < 20.0:
				hit = i
				break
		if hit >= 0:
			ships.remove_at(hit)
			shots.remove_at(s)
			score += 1
		elif shots[s].y < 0.0:
			shots.remove_at(s)
	if ships.is_empty():
		_win()
		return
	for s: Vector2 in ships:
		if s.y > 390.0:
			_crash()
			return


func _step_cactus(delta: float, pressed: bool) -> void:
	if pressed and hop <= 0.0:
		hop_speed = 520.0
		Sfx.play("click", 0.0, -12.0)
	hop_speed -= 1500.0 * delta
	hop = maxf(hop + hop_speed * delta, 0.0)
	if hop <= 0.0:
		hop_speed = 0.0
	_spawn -= delta
	if _spawn <= 0.0 and score + cacti.size() < CACTI:
		_spawn = rng.randf_range(1.0, 1.7)
		cacti.append(FIELD.x + 20.0)
	for i in range(cacti.size() - 1, -1, -1):
		cacti[i] -= (250.0 + score * 12.0) * delta
		if absf(cacti[i] - 120.0) < 28.0 and hop < 44.0:
			_crash()
			return
		if cacti[i] < 60.0:
			cacti.remove_at(i)
			score += 1
	if score >= CACTI:
		_win()


## Where the ball stands on the line, swinging, before it is rolled.
func aim_x() -> float:
	return 320.0 + sin(swing) * 130.0


func _step_pins(delta: float, pressed: bool) -> void:
	if not rolling:
		swing += delta * 2.4
		ball = Vector2(aim_x(), 440.0)
		if pressed:
			rolling = true
			Sfx.play("drag", 0.0, -14.0)
		return
	ball.y -= 420.0 * delta
	var struck: Array[Vector2] = []
	for p: Vector2 in pins:
		if p.distance_to(ball) < 34.0:
			struck.append(p)
	# A falling pin takes its neighbours behind it along.
	var i := 0
	while i < struck.size():
		for p: Vector2 in pins:
			if p not in struck and p.y < struck[i].y and p.distance_to(struck[i]) < 42.0 \
					and absf(p.x - ball.x) < 60.0:
				struck.append(p)
		i += 1
	for p: Vector2 in struck:
		pins.erase(p)
		score += 1
		Sfx.play("pans", 0.0, -20.0)
	if ball.y < 40.0:
		rolling = false
		rolls += 1
		if score >= PINS_NEEDED:
			_win()
		elif rolls % 2 == 0 or pins.is_empty():
			_rack()


func _step_truck(delta: float, side: int) -> void:
	if side != 0 and side != _side_was:
		lane = clampi(lane + side, 0, 2)
	driven += delta
	score = int(driven)
	_spawn -= delta
	if _spawn <= 0.0:
		_spawn = rng.randf_range(0.65, 0.95)
		rocks.append(Vector2(rng.randi_range(0, 2), -30.0))
	for i in range(rocks.size() - 1, -1, -1):
		rocks[i].y += (260.0 + driven * 6.0) * delta
		if int(rocks[i].x) == lane and absf(rocks[i].y - 400.0) < 34.0:
			_crash()
			return
		if rocks[i].y > FIELD.y + 30.0:
			rocks.remove_at(i)
	if driven >= TRUCK_SEC:
		_win()


func _process(delta: float) -> void:
	if not visible:
		return
	var side := int(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) \
			- int(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
	step(minf(delta, 0.05), side, Input.is_physical_key_pressed(KEY_SPACE))
	if won:
		_over += delta
		if _over > 2.0:
			left.emit()
	queue_redraw()


func _text(at: Vector2, words: String, size_: int, color: Color, width := -1.0) -> void:
	draw_string(_font, at, words, HORIZONTAL_ALIGNMENT_CENTER if width > 0.0 else HORIZONTAL_ALIGNMENT_LEFT,
			width, size_, color)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(1280, 720)), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(AT - Vector2(18, 70), FIELD + Vector2(36, 110)), Color(0.28, 0.06, 0.07))
	_text(Vector2(AT.x, AT.y - 26), TITLES[kind], 34, Color(1.0, 0.86, 0.35), FIELD.x)
	draw_rect(Rect2(AT, FIELD), Color(0.03, 0.03, 0.09))
	draw_set_transform(AT)
	match kind:
		"star": _draw_star()
		"cactus": _draw_cactus()
		"pins": _draw_pins()
		"truck": _draw_truck()
	var goal: String = {"star": "%d / %d" % [score, STAR_SHIPS], "cactus": "%d / %d" % [score, CACTI],
			"pins": "%d / %d" % [score, PINS_NEEDED], "truck": "%d / %d s" % [score, int(TRUCK_SEC)]}[kind]
	_text(Vector2(12, 28), goal, 22, Color.WHITE)
	if won:
		draw_rect(Rect2(0, 190, FIELD.x, 90), Color(0, 0, 0, 0.8))
		_text(Vector2(0, 247), "TEST PASSED", 44, Color(0.45, 1.0, 0.55), FIELD.x)
	for y in range(0, int(FIELD.y), 4): # Scan lines.
		draw_rect(Rect2(0, y, FIELD.x, 1), Color(0, 0, 0, 0.28))
	draw_set_transform(Vector2.ZERO)


func _draw_star() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for i in 70:
		draw_circle(Vector2(r.randf() * FIELD.x, r.randf() * FIELD.y), 1.3, Color(0.8, 0.85, 1.0, 0.7))
	for s: Vector2 in ships:
		draw_colored_polygon([s + Vector2(-22, -10), s + Vector2(22, -10), s + Vector2(0, 14)], Color(0.35, 0.9, 0.48))
		draw_rect(Rect2(s + Vector2(-6, -14), Vector2(12, 6)), Color(0.8, 1.0, 0.85))
	for s: Vector2 in shots:
		draw_rect(Rect2(s + Vector2(-3, -10), Vector2(6, 18)), Color(1.0, 0.35, 0.3))
	draw_colored_polygon([Vector2(ship_x, 406), Vector2(ship_x + 28, 444), Vector2(ship_x - 28, 444)], Color(0.95, 0.78, 0.25))


func _draw_cactus() -> void:
	for y in int(GROUND):
		draw_rect(Rect2(0, y, FIELD.x, 1), Color(0.95 - y * 0.0012, 0.5 - y * 0.0006, 0.32 + y * 0.0008))
	draw_circle(Vector2(500, 150), 52.0, Color(1.0, 0.88, 0.45))
	draw_rect(Rect2(0, GROUND, FIELD.x, FIELD.y - GROUND), Color(0.47, 0.28, 0.16))
	var green := Color(0.12, 0.47, 0.28)
	for x: float in cacti:
		draw_rect(Rect2(x - 9, GROUND - 52, 18, 52), green)
		draw_rect(Rect2(x - 24, GROUND - 40, 10, 18), green)
		draw_rect(Rect2(x - 24, GROUND - 28, 18, 8), green)
		draw_rect(Rect2(x + 14, GROUND - 46, 10, 22), green)
		draw_rect(Rect2(x + 6, GROUND - 32, 18, 8), green)
	var at := Vector2(120, GROUND - 26 - hop) # A white goat.
	draw_circle(at, 20.0, Color(0.94, 0.94, 0.92))
	draw_circle(at + Vector2(18, -18), 12.0, Color(0.94, 0.94, 0.92))
	draw_circle(at + Vector2(22, -20), 2.5, Color.BLACK)
	for leg: float in [-12.0, -4.0, 6.0, 14.0]:
		draw_rect(Rect2(at + Vector2(leg, 14), Vector2(5, 12)), Color(0.8, 0.8, 0.78))


func _draw_pins() -> void:
	draw_colored_polygon([Vector2(190, 40), Vector2(450, 40), Vector2(540, 480), Vector2(100, 480)], Color(0.66, 0.44, 0.24))
	for p: Vector2 in pins:
		draw_circle(p, 13.0, Color(0.96, 0.96, 0.93))
		draw_arc(p, 8.0, 0.0, TAU, 20, Color(0.85, 0.15, 0.15), 3.0)
	draw_circle(ball, 22.0, Color(0.16, 0.36, 0.86))
	draw_circle(ball + Vector2(-6, -7), 3.0, Color(0.03, 0.07, 0.2))
	draw_circle(ball + Vector2(5, -9), 3.0, Color(0.03, 0.07, 0.2))
	if not rolling:
		draw_dashed_line(ball + Vector2(0, -30), Vector2(ball.x, 220), Color(1, 1, 1, 0.45), 2.0, 12.0)


func _draw_truck() -> void:
	draw_circle(Vector2(560, 70), 36.0, Color(0.88, 0.88, 0.78))
	draw_rect(Rect2(160, 0, 320, FIELD.y), Color(0.21, 0.21, 0.25))
	for x: float in [266.0, 374.0]:
		for i in 9:
			var y := fposmod(i * 60.0 + driven * 300.0, 540.0) - 40.0
			draw_rect(Rect2(x - 3, y, 6, 30), Color(0.98, 0.82, 0.25))
	for rock: Vector2 in rocks:
		draw_circle(Vector2(212.0 + rock.x * 108.0, rock.y), 24.0, Color(0.55, 0.5, 0.48))
		draw_circle(Vector2(205.0 + rock.x * 108.0, rock.y - 6.0), 8.0, Color(0.68, 0.63, 0.6))
	var x := 212.0 + lane * 108.0
	draw_rect(Rect2(x - 26, 370, 52, 74), Color(0.82, 0.2, 0.2))
	draw_rect(Rect2(x - 19, 378, 38, 18), Color(0.6, 0.82, 0.94))
	for wheel: Vector2 in [Vector2(-32, 382), Vector2(24, 382), Vector2(-32, 422), Vector2(24, 422)]:
		draw_rect(Rect2(Vector2(x + wheel.x, wheel.y), Vector2(8, 18)), Color(0.08, 0.08, 0.08))
