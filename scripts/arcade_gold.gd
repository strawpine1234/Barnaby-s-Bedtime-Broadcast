class_name ArcadeGold
extends ArcadeGame
## Gold Rush: a prospector lowers a hook into the mine for 60 seconds. The hook swings; Space throws it along
## the line it points down. Nuggets pay, gems pay and come up fast, big nuggets pay a lot and come up slowly, and
## rocks are nearly worthless and heavy. Every throw that comes back empty is a wasted trip.

const DURATION := 60.0
const PIVOT := Vector2(320.0, 74.0)
const MAX_SWING := 1.15 ## Radians either side of straight down.
const SWING_RATE := 1.7
const OUT_SPEED := 300.0
const EMPTY_BACK := 380.0
const KINDS := {
	"small": {"value": 50, "radius": 13.0, "pull": 200.0, "count": 8},
	"medium": {"value": 150, "radius": 20.0, "pull": 140.0, "count": 6},
	"large": {"value": 400, "radius": 30.0, "pull": 80.0, "count": 3},
	"gem": {"value": 300, "radius": 11.0, "pull": 240.0, "count": 3},
	"rock": {"value": 20, "radius": 24.0, "pull": 70.0, "count": 5},
}

class Lump:
	var kind := "small"
	var pos := Vector2.ZERO
	var radius := 10.0
	var taken := false

var lumps: Array[Lump] = []
var state := "swing" ## swing, out, back.
var angle := 0.0
var throw_angle := 0.0
var rope := 0.0
var held: Lump = null
var throws := 0
var misses := 0
var finished := false
var _swing_t := 0.0
var _built := false
var _flash := 0.0
var _flash_text := ""


func title() -> String:
	return "GOLD RUSH"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Sixty seconds in the mine. Throw the hook with Space.",
		"Nuggets pay, big ones pay a lot but come up slowly.",
		"Gems are worth 300 and come up fast. Rocks are junk.",
		"A throw that finds nothing is a wasted trip.",
	])


func controls() -> String:
	return "SPACE THROW THE HOOK"


func goals() -> Array[int]:
	return [1200, 2000, 2800]


func perfect_text() -> String:
	return "Sixty seconds, every throw brings something up, and a fortune"


func cleared_text() -> String:
	return "TIME UP" if finished else ""


func perfect() -> bool:
	return finished and misses == 0 and score >= goals()[2]


func hook() -> Vector2:
	var a := throw_angle if state != "swing" else angle
	return PIVOT + Vector2(sin(a), cos(a)) * rope


func _build() -> void:
	_built = true
	for kind: String in KINDS:
		var d: Dictionary = KINDS[kind]
		for i in int(d["count"]):
			for attempt in 200:
				var p := Vector2(rng.randf_range(40.0, FIELD.x - 40.0), rng.randf_range(160.0, FIELD.y - 36.0))
				var ok := true
				for o: Lump in lumps:
					if o.pos.distance_to(p) < o.radius + float(d["radius"]) + 12.0:
						ok = false
						break
				if ok:
					var l := Lump.new()
					l.kind = kind
					l.pos = p
					l.radius = d["radius"]
					lumps.append(l)
					break


func step(delta: float, _side: int, _down: bool, _fire: bool, pressed: bool) -> void:
	if over:
		return
	if not _built:
		_build()
	time += delta
	update_fx(delta)
	_flash = maxf(_flash - delta, 0.0)
	match state:
		"swing":
			if time >= DURATION:
				finished = true
				over = true
				sfx("arcade_win", -10.0)
				return
			_swing_t += delta
			angle = MAX_SWING * sin(_swing_t * SWING_RATE)
			if pressed:
				state = "out"
				throw_angle = angle
				rope = 0.0
				throws += 1
				sfx("arcade_ping_lo", -14.0)
		"out":
			rope += OUT_SPEED * delta
			var h := hook()
			for l: Lump in lumps:
				if not l.taken and l.pos.distance_to(h) < l.radius + 6.0:
					held = l
					break
			if held != null:
				state = "back"
				sfx("arcade_ping", -14.0)
			elif h.x < 0.0 or h.x > FIELD.x or h.y > FIELD.y - 4.0:
				misses += 1
				state = "back"
				_say("NOTHING")
		"back":
			var speed := EMPTY_BACK if held == null else float(KINDS[held.kind]["pull"])
			rope = maxf(rope - speed * delta, 0.0)
			if held != null:
				held.pos = hook()
			if rope <= 0.0:
				if held != null:
					var v: int = KINDS[held.kind]["value"]
					score += v
					held.taken = true
					burst(PIVOT + Vector2(0, 18), Color(1.0, 0.85, 0.3), 12, 160.0)
					sfx("arcade_ping_hi", -10.0)
					_say("+%d" % v)
					held = null
				state = "swing"


func _say(words: String) -> void:
	_flash = 0.9
	_flash_text = words


func draw(c: CanvasItem) -> void:
	# The mine: dirt below a strip of daylight and a rail for the cart.
	c.draw_rect(Rect2(0, 0, FIELD.x, FIELD.y), Color(0.2, 0.12, 0.07))
	c.draw_rect(Rect2(0, 0, FIELD.x, 96), Color(0.45, 0.7, 0.9))
	c.draw_rect(Rect2(0, 96, FIELD.x, 12), Color(0.35, 0.22, 0.1))
	for i in 40:
		var p := Vector2(fposmod(i * 97.0, FIELD.x), 112.0 + fposmod(i * 53.0, 360.0))
		c.draw_rect(Rect2(p, Vector2(6, 4)), Color(0.27, 0.17, 0.1))
	c.draw_rect(Rect2(PIVOT.x - 70, 92, 140, 6), Color(0.3, 0.3, 0.34))
	# The prospector in his cart.
	c.draw_rect(Rect2(PIVOT.x - 30, PIVOT.y - 26, 60, 30), Color(0.55, 0.15, 0.12))
	c.draw_rect(Rect2(PIVOT.x - 34, PIVOT.y - 28, 68, 6), Color(0.35, 0.1, 0.08))
	c.draw_circle(Vector2(PIVOT.x - 18, 90), 7.0, Color(0.15, 0.15, 0.18))
	c.draw_circle(Vector2(PIVOT.x + 18, 90), 7.0, Color(0.15, 0.15, 0.18))
	c.draw_circle(Vector2(PIVOT.x, PIVOT.y - 38), 10.0, Color(0.93, 0.8, 0.6))
	c.draw_rect(Rect2(PIVOT.x - 14, PIVOT.y - 54, 28, 8), Color(0.6, 0.4, 0.2))
	c.draw_rect(Rect2(PIVOT.x - 8, PIVOT.y - 62, 16, 10), Color(0.6, 0.4, 0.2))
	# Everything in the ground.
	for l: Lump in lumps:
		if not l.taken:
			_draw_lump(c, l)
	# Rope and hook.
	var h := hook()
	var a := throw_angle if state != "swing" else angle
	c.draw_line(PIVOT + Vector2(0, 6), h, Color(0.85, 0.8, 0.7), 3.0)
	var d := Vector2(sin(a), cos(a))
	var side := Vector2(d.y, -d.x)
	c.draw_polyline(PackedVector2Array([h + side * 12.0 - d * 6.0, h + side * 8.0 + d * 6.0, h, h - side * 8.0 + d * 6.0, h - side * 12.0 - d * 6.0]), Color(0.75, 0.78, 0.85), 4.0)
	draw_fx(c)
	text(c, Vector2(12, 26), "$%d" % score, 26, Color(1.0, 0.9, 0.3))
	var left := maxf(DURATION - time, 0.0)
	text(c, Vector2(FIELD.x - 110, 26), "%d:%02d" % [int(left) / 60, int(left) % 60], 24, Color(0.15, 0.1, 0.05))
	if _flash > 0.0:
		text(c, Vector2(0, 160), _flash_text, 30, Color(1.0, 0.95, 0.6, minf(_flash * 2.0, 1.0)), FIELD.x)


func _draw_lump(c: CanvasItem, l: Lump) -> void:
	var p := l.pos
	var r := l.radius
	match l.kind:
		"rock":
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(-r, 4), p + Vector2(-r * 0.6, -r * 0.8), p + Vector2(r * 0.3, -r), p + Vector2(r, -2), p + Vector2(r * 0.7, r * 0.8), p + Vector2(-r * 0.5, r * 0.9)]), Color(0.45, 0.46, 0.5))
			c.draw_circle(p + Vector2(-r * 0.25, -r * 0.3), r * 0.28, Color(0.62, 0.63, 0.68))
		"gem":
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r * 1.2), p + Vector2(r, 0), p + Vector2(0, r * 1.2), p + Vector2(-r, 0)]), Color(0.4, 0.9, 1.0))
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r * 1.2), p + Vector2(r * 0.4, 0), p + Vector2(0, r * 0.4), p + Vector2(-r * 0.4, 0)]), Color(0.85, 1.0, 1.0))
		_:
			var col := Color(1.0, 0.82, 0.2)
			c.draw_circle(p, r, col.darkened(0.3))
			c.draw_circle(p + Vector2(-r * 0.08, -r * 0.08), r * 0.88, col)
			c.draw_circle(p + Vector2(-r * 0.3, -r * 0.35), r * 0.3, Color(1.0, 0.97, 0.7))
			c.draw_circle(p + Vector2(r * 0.45, r * 0.3), r * 0.22, col.darkened(0.15))
