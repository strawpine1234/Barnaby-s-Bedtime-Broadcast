class_name ArcadeComet
extends ArcadeGame
## Comet Chase: a comet streaks across the top of the sky for 60 seconds and you fly in its tail. A/D steer; Space
## climbs, and letting go sinks. The closer you sit to the head, the faster the draft scores. Asteroids rain down
## (three hull points), and the comet sheds a crystal now and then that is worth catching.

const DURATION := 60.0
const HEAD_Y := 66.0
const TAIL_STEP := 22.0
const TAIL_LEN := 16
const TAIL_LAG := 0.1 ## Seconds of the comet's path between tail points.
const SHIP_MIN_Y := 110.0
const SHIP_MAX_Y := 450.0
const CRYSTAL_EVERY := 4.0

class Rock:
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var radius := 18.0

var x := 320.0 ## The ship.
var y := 400.0
var hull := 3
var hits := 0
var invuln := 0.0
var rocks: Array[Rock] = []
var crystals: Array[Vector2] = []
var crystals_caught := 0
var crystals_missed := 0
var finished := false
var drafting := false
var _rock_t := 1.5
var _crystal_t := 3.0
var _score_f := 0.0
var _stars: Array[Vector3] = []


func _init() -> void:
	super()
	for i in 70:
		_stars.append(Vector3(_fx_rng.randf() * FIELD.x, _fx_rng.randf() * FIELD.y, 1.0 + float(i % 3)))


func title() -> String:
	return "COMET CHASE"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Stay in the comet's tail for 60 seconds: that is the score.",
		"The nearer its head, the faster it pays.",
		"Asteroids cost hull. Three hull points.",
		"Catch the crystals it sheds for +100 each.",
	])


func controls() -> String:
	return "A / D STEER     SPACE CLIMB"


func goals() -> Array[int]:
	return [3200, 4800, 6000]


func perfect_text() -> String:
	return "Sixty seconds, no hull lost, every crystal caught"


func cleared_text() -> String:
	return "COMET CAUGHT" if finished else ""


func perfect() -> bool:
	return finished and hits == 0 and crystals_missed == 0 and score >= goals()[2]


## Where the comet is, side to side, at a moment of the flight.
func path(t: float) -> float:
	return 320.0 + 150.0 * sin(t * 0.8) + 40.0 * sin(t * 2.1 + 1.0)


func tail_x(k: float, at_time := -1.0) -> float:
	var t := time if at_time < 0.0 else at_time
	return path(t - k * TAIL_LAG)


func half_width(k: float) -> float:
	return 48.0 - k * 2.0


## How far down the tail a height is: 0 at the head.
func tail_k(at_y: float) -> float:
	return (at_y - HEAD_Y) / TAIL_STEP


## Points a second for sitting at this spot, 0 outside the tail.
func draft_at(px: float, py: float) -> float:
	var k := tail_k(py)
	if k < 0.0 or k > TAIL_LEN:
		return 0.0
	if absf(px - tail_x(k)) > half_width(k):
		return 0.0
	return 150.0 * (1.0 - k / 20.0)


func step(delta: float, side: int, _down: bool, fire: bool, _pressed: bool) -> void:
	if over:
		return
	time += delta
	update_fx(delta)
	invuln = maxf(invuln - delta, 0.0)
	x = clampf(x + side * 300.0 * delta, 24.0, FIELD.x - 24.0)
	y = clampf(y + (-230.0 if fire else 170.0) * delta, SHIP_MIN_Y, SHIP_MAX_Y)
	var rate := draft_at(x, y)
	drafting = rate > 0.0
	_score_f += rate * delta
	_spawn(delta)
	_move(delta)
	if over:
		return
	score = int(_score_f) + crystals_caught * 100
	if time >= DURATION:
		finished = true
		over = true
		sfx("arcade_win", -10.0)


func _spawn(delta: float) -> void:
	var hard := minf(time / DURATION, 1.0)
	_rock_t -= delta
	if _rock_t <= 0.0:
		_rock_t = lerpf(1.0, 0.55, hard) * rng.randf_range(0.7, 1.25)
		var r := Rock.new()
		r.radius = rng.randf_range(14.0, 26.0)
		r.pos = Vector2(rng.randf_range(20.0, FIELD.x - 20.0), -30.0)
		r.vel = Vector2(rng.randf_range(-40.0, 40.0), rng.randf_range(110.0, 190.0) + 40.0 * hard)
		rocks.append(r)
	_crystal_t -= delta
	if _crystal_t <= 0.0:
		_crystal_t = CRYSTAL_EVERY
		crystals.append(Vector2(tail_x(0.0), HEAD_Y + 14.0))


func _move(delta: float) -> void:
	for i in range(rocks.size() - 1, -1, -1):
		var r := rocks[i]
		r.pos += r.vel * delta
		if invuln <= 0.0 and r.pos.distance_to(Vector2(x, y)) < r.radius + 13.0:
			rocks.remove_at(i)
			hull -= 1
			hits += 1
			invuln = 1.6
			shake = 0.8
			burst(Vector2(x, y), Color(1.0, 0.7, 0.3), 22, 200.0)
			sfx("arcade_hurt", -8.0)
			if hull <= 0:
				over = true
				return
		elif r.pos.y > FIELD.y + 40.0:
			rocks.remove_at(i)
	for i in range(crystals.size() - 1, -1, -1):
		crystals[i].y += 140.0 * delta
		if crystals[i].distance_to(Vector2(x, y)) < 34.0:
			burst(crystals[i], Color(0.6, 0.95, 1.0), 10, 150.0)
			crystals.remove_at(i)
			crystals_caught += 1
			sfx("arcade_ping_hi", -10.0)
		elif crystals[i].y > FIELD.y + 20.0:
			crystals.remove_at(i)
			crystals_missed += 1


func draw(c: CanvasItem) -> void:
	for s: Vector3 in _stars:
		var sy := fposmod(s.y + time * 40.0 * s.z, FIELD.y)
		c.draw_rect(Rect2(s.x, sy, s.z, s.z), Color(0.7, 0.8, 1.0, 0.25 + 0.2 * s.z))
	# The tail, widest at the head, in bands of the path it has flown.
	for k in range(TAIL_LEN, 0, -1):
		var a := Vector2(tail_x(float(k - 1)), HEAD_Y + (k - 1) * TAIL_STEP)
		var b := Vector2(tail_x(float(k)), HEAD_Y + k * TAIL_STEP)
		var fade := 1.0 - float(k) / (TAIL_LEN + 1)
		var wa := half_width(float(k - 1))
		var wb := half_width(float(k))
		c.draw_colored_polygon(PackedVector2Array([a + Vector2(-wa, 0), a + Vector2(wa, 0), b + Vector2(wb, 0), b + Vector2(-wb, 0)]), Color(0.35, 0.7, 1.0, 0.14 + 0.22 * fade))
		c.draw_line(a, b, Color(0.8, 0.95, 1.0, 0.25 + 0.4 * fade), 4.0 * fade + 1.0)
	var head := Vector2(tail_x(0.0), HEAD_Y)
	c.draw_circle(head, 26.0, Color(0.5, 0.8, 1.0, 0.25))
	c.draw_circle(head, 17.0, Color(0.75, 0.93, 1.0))
	c.draw_circle(head, 10.0, Color.WHITE)
	for r: Rock in rocks:
		spr(c, "rock", r.pos, r.radius / 8.0, false, Color(0.9, 0.75, 0.65))
	for p: Vector2 in crystals:
		var bob := sin(time * 6.0 + p.y * 0.05) * 3.0
		c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -13 + bob), p + Vector2(9, 0 + bob), p + Vector2(0, 13 + bob), p + Vector2(-9, 0 + bob)]), Color(0.55, 0.95, 1.0))
		c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -13 + bob), p + Vector2(3, 0 + bob), p + Vector2(0, 4 + bob), p + Vector2(-3, 0 + bob)]), Color.WHITE)
	if not (invuln > 0.0 and int(time * 14.0) % 2 == 0) and not (over and hull <= 0):
		if drafting:
			c.draw_circle(Vector2(x, y), 22.0, Color(0.6, 0.9, 1.0, 0.18))
		spr(c, "ship", Vector2(x, y), 2.4)
	draw_fx(c)
	text(c, Vector2(12, 26), "SCORE %05d" % score, 22, Color.WHITE)
	var left := maxf(DURATION - time, 0.0)
	text(c, Vector2(FIELD.x - 110, 26), "%d:%02d" % [int(left) / 60, int(left) % 60], 24, Color(1.0, 0.86, 0.35))
	for i in hull:
		spr(c, "heart", Vector2(FIELD.x - 28.0 - i * 32.0, 56.0), 3.0)
	if drafting:
		text(c, Vector2(12, 52), "DRAFTING +%d/s" % int(draft_at(x, y)), 16, Color(0.6, 0.9, 1.0))
