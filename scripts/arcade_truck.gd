class_name ArcadeTruck
extends ArcadeGame
## Moon Trucker: haul cargo across the moon for 120 seconds and see how far you get. Steer between the rocks,
## scoop up cargo crates for bonus, use Space to boost on fuel cells. Three hull points. The road is always
## the same, and there is always a clear line through it.

const DURATION := 120.0
const ROAD_L := 150.0
const ROAD_R := 490.0
const LANES := 4 ## Only the painted lines.
const TRUCK_Y := 400.0
const PX_PER_M := 4.0
const COURSE_SEED := 1969
const COURSE_END := 16000.0

class Thing:
	var kind := "rock" ## rock, crater, crate, fuel.
	var x := 0.0
	var d := 0.0 ## Metres from the start.
	var taken := false
	var missed := false

var things: Array[Thing] = []
var x := 320.0 ## The truck's, on the screen.
var vx := 0.0
var speed := 0.0 ## Metres a second.
var dist := 0.0 ## Metres driven.
var fuel := 1.0
var hull := 3
var crashes := 0
var invuln := 0.0
var crates := 0
var crates_missed := 0
var boosting := false
var finished := false
var _bumps: Array[Vector3] = [] ## Little craters in the dust either side, x, y, size.


func _init() -> void:
	super()
	speed = 20.0
	_build()
	for i in 40:
		var side := -1.0 if i % 2 == 0 else 1.0
		var edge := ROAD_L - 10.0 if side < 0.0 else ROAD_R + 10.0
		_bumps.append(Vector3(edge + side * _fx_rng.randf_range(6.0, 130.0), _fx_rng.randf() * FIELD.y, _fx_rng.randf_range(5.0, 16.0)))


func title() -> String:
	return "MOON TRUCKER"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Drive as far as you can in 120 seconds.",
		"Dodge rocks (a hit costs hull) and craters (they slow you).",
		"Scoop crates: +50 each. Fuel cells feed the boost.",
		"Score is metres driven plus crates. Three hull points.",
	])


func controls() -> String:
	return "A / D STEER     SPACE BOOST"


func goals() -> Array[int]:
	return [5500, 7000, 8400]


func perfect_text() -> String:
	return "Drive the full 120 seconds, never hit a rock, miss no crate"


func cleared_text() -> String:
	return "TIME UP" if finished else ""


func perfect() -> bool:
	return finished and crashes == 0 and crates_missed == 0 and score >= goals()[2]


func lane_x(lane: int) -> float:
	return ROAD_L + (ROAD_R - ROAD_L) / LANES * (lane + 0.5)


func cruise() -> float:
	return 46.0 + 0.14 * time


# --- The course: a clear lane runs through every row ---

func _build() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = COURSE_SEED
	var path := 320.0 ## Where the clear line runs; rocks keep well away from it.
	var d := 90.0
	while d < COURSE_END:
		var hard := minf(d / 9000.0, 1.0)
		path = clampf(path + r.randf_range(-62.0, 62.0), ROAD_L + 46.0, ROAD_R - 46.0)
		var count := 1 + int(r.randf() < 0.5 + 0.3 * hard) + int(r.randf() < 0.4 * hard)
		for i in count:
			var rx := r.randf_range(ROAD_L + 22.0, ROAD_R - 22.0)
			if absf(rx - path) < 84.0: # Push it out of the clear line.
				rx = path + signf(rx - path + 0.001) * 84.0
			if rx < ROAD_L + 22.0 or rx > ROAD_R - 22.0:
				rx = path - signf(rx - path) * 84.0
			_add("crater" if r.randf() < 0.28 else "rock", rx, d)
		var roll := r.randf()
		if roll < 0.12:
			_add("crate", path, d)
		elif roll < 0.2:
			_add("fuel", path, d)
		d += lerpf(34.0, 24.0, hard) + r.randf() * 8.0


func _add(kind: String, x_: float, d: float) -> void:
	var t := Thing.new()
	t.kind = kind
	t.x = x_
	t.d = d
	things.append(t)


func screen_y(t: Thing) -> float:
	return TRUCK_Y - (t.d - dist) * PX_PER_M


# --- Play ---

func step(delta: float, side: int, _down: bool, fire: bool, _pressed: bool) -> void:
	if over:
		return
	time += delta
	update_fx(delta)
	invuln = maxf(invuln - delta, 0.0)
	vx = clampf(vx + side * 1000.0 * delta, -290.0, 290.0)
	if side == 0:
		vx = move_toward(vx, 0.0, 1400.0 * delta)
	x = clampf(x + vx * delta, ROAD_L + 18.0, ROAD_R - 18.0)
	boosting = fire and fuel > 0.0
	if boosting:
		fuel = maxf(fuel - 0.2 * delta, 0.0)
	else:
		fuel = minf(fuel + 0.025 * delta, 1.0)
	var target := cruise() * (1.45 if boosting else 1.0)
	speed = move_toward(speed, target, (26.0 if speed < target else 60.0) * delta)
	dist += speed * delta
	_collide()
	if over:
		return
	score = int(dist) + crates * 50
	if time >= DURATION:
		finished = true
		over = true
		sfx("arcade_win", -10.0)


func _collide() -> void:
	for t: Thing in things:
		var y := screen_y(t)
		if t.taken or t.missed or y < -60.0 or y > FIELD.y + 60.0:
			continue
		if y > TRUCK_Y + 40.0:
			if t.kind == "crate":
				t.missed = true
				crates_missed += 1
			continue
		var close_y := absf(y - TRUCK_Y) < (20.0 if t.kind == "crater" else 30.0)
		var near_x := absf(t.x - x) < (34.0 if t.kind == "crater" else 30.0)
		if not (close_y and near_x):
			continue
		match t.kind:
			"crate":
				t.taken = true
				crates += 1
				burst(Vector2(t.x, y), Color(0.9, 0.7, 0.3), 8, 120.0)
				sfx("arcade_ping_hi", -12.0)
			"fuel":
				t.taken = true
				fuel = minf(fuel + 0.3, 1.0)
				burst(Vector2(t.x, y), Color(0.4, 0.8, 1.0), 8, 120.0)
				sfx("arcade_ping_hi", -14.0)
			"crater":
				t.taken = true
				speed *= 0.55
				shake = 0.35
				sfx("arcade_ping_lo", -8.0)
			"rock":
				if invuln <= 0.0 and absf(t.x - x) < 34.0:
					t.taken = true
					hull -= 1
					crashes += 1
					invuln = 1.4
					speed *= 0.25
					shake = 0.9
					burst(Vector2(x, TRUCK_Y), Color(0.7, 0.7, 0.72), 18, 200.0)
					sfx("arcade_hurt", -8.0)
					if hull <= 0:
						over = true
						return


# --- Drawing ---

func draw(c: CanvasItem) -> void:
	c.draw_rect(Rect2(0, 0, FIELD.x, FIELD.y), Color(0.34, 0.35, 0.4))
	for b: Vector3 in _bumps:
		var y := fposmod(b.y + dist * PX_PER_M, FIELD.y + 40.0) - 20.0
		c.draw_circle(Vector2(b.x, y), b.z, Color(0.27, 0.28, 0.33))
		c.draw_arc(Vector2(b.x, y), b.z, PI, TAU, 12, Color(0.45, 0.46, 0.52), 2.0)
	c.draw_rect(Rect2(ROAD_L - 8, 0, ROAD_R - ROAD_L + 16, FIELD.y), Color(0.12, 0.12, 0.16))
	c.draw_rect(Rect2(ROAD_L, 0, ROAD_R - ROAD_L, FIELD.y), Color(0.2, 0.2, 0.25))
	for l in LANES - 1:
		var lx := ROAD_L + (ROAD_R - ROAD_L) / LANES * (l + 1)
		for i in 9:
			var y := fposmod(i * 60.0 + dist * PX_PER_M, 540.0) - 40.0
			c.draw_rect(Rect2(lx - 2, y, 4, 28), Color(0.9, 0.78, 0.25, 0.8))
	for i in 9: # Marker lights along both edges.
		var y := fposmod(i * 60.0 + dist * PX_PER_M, 540.0) - 40.0
		c.draw_rect(Rect2(ROAD_L - 14, y, 5, 8), Color(0.4, 0.8, 1.0))
		c.draw_rect(Rect2(ROAD_R + 9, y, 5, 8), Color(1.0, 0.5, 0.35))
	for t: Thing in things:
		var y := screen_y(t)
		if t.taken or y < -50.0 or y > FIELD.y + 50.0:
			continue
		var at := Vector2(t.x, y)
		match t.kind:
			"rock": spr(c, "rock", at, 3.0)
			"crate": spr(c, "crate", at + Vector2(0, sin(time * 4.0 + t.d) * 2.0), 3.0)
			"fuel": spr(c, "fuel", at, 3.0)
			"crater":
				c.draw_set_transform(origin + at, 0.0, Vector2(1.0, 0.55))
				c.draw_circle(Vector2.ZERO, 40.0, Color(0.07, 0.07, 0.1))
				c.draw_arc(Vector2.ZERO, 40.0, 0.0, TAU, 24, Color(0.4, 0.4, 0.46), 4.0)
				c.draw_set_transform(origin)
	var blink := invuln > 0.0 and int(time * 14.0) % 2 == 0
	if boosting:
		for k in 3:
			c.draw_rect(Rect2(x - 9 + k * 6, TRUCK_Y + 28, 4, 14 + (int(time * 30.0) + k) % 3 * 6), Color(1.0, 0.6 + k * 0.1, 0.2))
	if not blink:
		spr(c, "truck", Vector2(x, TRUCK_Y), 2.0)
	draw_fx(c)
	text(c, Vector2(12, 28), "%.2f KM" % (dist / 1000.0), 24, Color.WHITE)
	text(c, Vector2(12, 54), "CRATES %d" % crates, 18, Color(0.95, 0.75, 0.35))
	var left := maxf(DURATION - time, 0.0)
	text(c, Vector2(FIELD.x - 130, 28), "%d:%02d" % [int(left) / 60, int(left) % 60], 24, Color(1.0, 0.86, 0.35))
	for i in hull:
		spr(c, "heart", Vector2(FIELD.x - 28.0 - i * 32.0, 56.0), 3.0)
	c.draw_rect(Rect2(12, 70, 110, 10), Color(0, 0, 0, 0.6))
	c.draw_rect(Rect2(12, 70, 110.0 * fuel, 10), Color(0.35, 0.8, 1.0))
	text(c, Vector2(12, 98), "%d M/S" % int(speed), 16, Color(0.8, 0.8, 0.9))
