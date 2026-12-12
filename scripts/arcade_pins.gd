class_name ArcadePins
extends ArcadeGame
## Pin Blaster: nine frames of ten-pin bowling, seen from above. A / D slides the ball along the line, Space starts
## the power meter and Space again throws. Steer it a little as it rolls. Real scoring: strikes and spares carry
## bonuses, and the ninth frame gives the extra balls, so a perfect game is 270.

const FRAMES := 9
const CENTER := 320.0
const LANE_HALF := 120.0
const PIN_R := 10.0
const BALL_R := 16.0
const BALL_Y := 432.0
const PIT_Y := 44.0
const AIM_RANGE := 106.0
const MAX_SCORE := 270
const PIN_FRICTION := 900.0 ## How fast a sliding pin stops.
const PIN_BOUNCE := 0.62 ## How much of a hit a pin passes on to the next.

class Pin:
	var home := Vector2.ZERO
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var fallen := false ## Hit hard enough to topple.
	var gone := false ## Off the lane, into a gutter or the pit.
	var ang := 0.0

var pins: Array[Pin] = []
var frames: Array = [] ## Per frame, the pins each ball knocked down.
var frame := 0
var phase := "aim" ## aim, power, roll, sweep
var aim_x := CENTER
var power := 0.0
var ball := Vector2(CENTER, BALL_Y)
var bvel := Vector2.ZERO
var ball_gone := false
var in_gutter := false
var rack_ball := 0 ## Which ball at this rack.
var message := ""
var last_roll := 0
var _power_t := 0.0
var _roll_t := 0.0
var _hold := 0.0
var _rack_down := 0 ## Pins already down at this rack before this ball.
var _spin := 0.0


func _init() -> void:
	super()
	for f in FRAMES:
		frames.append([])
	_new_rack()


func title() -> String:
	return "PIN BLASTER"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Nine frames of bowling, two balls each. Real scoring.",
		"A / D slides the ball. Space starts the power meter,",
		"Space again throws it: the top of the bar hits hardest.",
		"Steer a little with A / D once it rolls. The 9th frame bonus balls count.",
	])


func controls() -> String:
	return "A / D AIM AND STEER     SPACE POWER, THEN THROW"


func goals() -> Array[int]:
	return [100, 150, 200]


func perfect_text() -> String:
	return "Nine strikes in a row: a perfect 270"


func cleared_text() -> String:
	return "GAME COMPLETE"


func perfect() -> bool:
	return over and score >= MAX_SCORE


func _new_rack() -> void:
	pins.clear()
	for row in 4:
		for i in row + 1:
			var p := Pin.new()
			p.home = Vector2(CENTER + (i - row / 2.0) * 36.0, 170.0 - row * 30.0)
			p.pos = p.home
			pins.append(p)
	rack_ball = 0
	_rack_down = 0


# --- Scoring ---

func rolls_flat() -> Array[int]:
	var seq: Array[int] = []
	for fr: Array in frames:
		for n: int in fr:
			seq.append(n)
	return seq


## The running total after each frame, or -1 where it still depends on balls to come.
func totals() -> Array[int]:
	var seq := rolls_flat()
	var out: Array[int] = []
	var i := 0
	var total := 0
	var known := true
	for f in FRAMES - 1:
		var s := -1
		if i < seq.size():
			if seq[i] == 10:
				if i + 2 < seq.size():
					s = 10 + seq[i + 1] + seq[i + 2]
				i += 1
			elif i + 1 < seq.size():
				s = seq[i] + seq[i + 1]
				if s == 10:
					s = 10 + seq[i + 2] if i + 2 < seq.size() else -1
				i += 2
			else:
				i += 1
		if s < 0:
			known = false
		if known:
			total += s
			out.append(total)
		else:
			out.append(-1)
	if known and over:
		for k in range(i, seq.size()):
			total += seq[k]
		out.append(total)
	else:
		out.append(-1)
	return out


## What the scoreboard shows for a frame's balls.
func marks(f: int) -> String:
	var out := ""
	var left := 10 ## Pins standing before this ball.
	for n: int in frames[f]:
		var mark := str(n) if n > 0 else "-"
		if n == left:
			mark = "X" if left == 10 else "/"
		out += mark + " "
		left -= n
		if left == 0:
			left = 10
	return out.strip_edges()


# --- Playing ---

func step(delta: float, side: int, _down: bool, _fire: bool, pressed: bool) -> void:
	if over:
		return
	time += delta
	update_fx(delta)
	match phase:
		"aim":
			aim_x = clampf(aim_x + side * 150.0 * delta, CENTER - AIM_RANGE, CENTER + AIM_RANGE)
			ball = Vector2(aim_x, BALL_Y)
			if pressed:
				phase = "power"
				_power_t = 0.0
				sfx("arcade_ping_lo", -12.0)
		"power":
			_power_t += delta * 1.25
			power = 1.0 - absf(fposmod(_power_t, 2.0) - 1.0)
			if pressed:
				_throw()
		"roll":
			var steps := ceili(delta / 0.004)
			for i in steps:
				_sim(delta / steps, side)
				if phase != "roll":
					break
		"sweep":
			_hold -= delta
			if _hold <= 0.0:
				_next()


func _throw() -> void:
	phase = "roll"
	bvel = Vector2(0.0, -(250.0 + 400.0 * power))
	ball_gone = false
	in_gutter = false
	_roll_t = 0.0
	sfx("arcade_ping_lo", -10.0)


func _sim(dt: float, side: int) -> void:
	_roll_t += dt
	if not ball_gone:
		if not in_gutter:
			bvel.x = clampf(bvel.x + side * 170.0 * dt, -130.0, 130.0)
		ball += bvel * dt
		_spin += bvel.length() * dt * 0.05
		if not in_gutter and absf(ball.x - CENTER) > LANE_HALF:
			in_gutter = true
			ball.x = CENTER + signf(ball.x - CENTER) * (LANE_HALF + 14.0)
			bvel.x = 0.0
			sfx("arcade_ping", -18.0)
		if ball.y < PIT_Y:
			ball_gone = true
	var moving := false
	for p: Pin in pins:
		if p.gone:
			continue
		if not ball_gone and not in_gutter:
			_hit_ball(p)
		p.pos += p.vel * dt
		if p.fallen:
			p.vel = p.vel.move_toward(Vector2.ZERO, PIN_FRICTION * dt)
			p.ang += p.vel.x * dt * 0.05
		if p.pos.y < PIT_Y or absf(p.pos.x - CENTER) > LANE_HALF + 8.0:
			p.gone = true
			p.vel = Vector2.ZERO
		if p.vel.length() > 6.0:
			moving = true
	for i in pins.size():
		if pins[i].gone:
			continue
		for j in range(i + 1, pins.size()):
			if not pins[j].gone:
				_hit_pins(pins[i], pins[j])
	if (ball_gone and not moving and _roll_t > 0.6) or _roll_t > 5.0:
		_settle()


func _hit_ball(p: Pin) -> void:
	var d := p.pos - ball
	var dist := d.length()
	if dist >= BALL_R + PIN_R or dist < 0.001:
		return
	var n := d / dist
	var rel := (bvel - p.vel).dot(n)
	p.pos = ball + n * (BALL_R + PIN_R)
	if rel <= 0.0:
		return
	var j := (1.55 * rel) / (1.0 / 5.0 + 1.0)
	bvel -= n * (j / 5.0)
	p.vel += n * j
	_topple(p)


func _hit_pins(a: Pin, b: Pin) -> void:
	var d := b.pos - a.pos
	var dist := d.length()
	if dist >= PIN_R * 2.0 or dist < 0.001:
		return
	var n := d / dist
	var overlap := PIN_R * 2.0 - dist
	a.pos -= n * overlap / 2.0
	b.pos += n * overlap / 2.0
	var rel := (a.vel - b.vel).dot(n)
	if rel <= 0.0:
		return
	var j := PIN_BOUNCE * rel
	a.vel -= n * j
	b.vel += n * j
	_topple(a)
	_topple(b)


func _topple(p: Pin) -> void:
	if not p.fallen and p.vel.length() > 28.0:
		p.fallen = true
		sfx("arcade_ping", -20.0)
		burst(p.pos, Color(1.0, 1.0, 0.95), 3, 70.0)


func _settle() -> void:
	ball_gone = true
	var down := 0
	for p: Pin in pins:
		if p.fallen or p.gone:
			down += 1
	last_roll = down - _rack_down
	for p: Pin in pins: # The ones left standing go back where they were.
		if not (p.fallen or p.gone):
			p.pos = p.home
			p.vel = Vector2.ZERO
	var first := rack_ball == 0
	message = ""
	if down == 10 and first:
		message = "STRIKE!"
		sfx("arcade_win", -8.0)
		shake = 0.7
	elif down == 10:
		message = "SPARE!"
		sfx("arcade_ping_hi", -8.0)
	elif last_roll == 0:
		message = "GUTTER" if in_gutter else "MISS"
	else:
		message = "%d PINS" % last_roll
	phase = "sweep"
	_hold = 1.3


func _next() -> void:
	var fr: Array = frames[frame]
	fr.append(last_roll)
	var n := fr.size()
	var done := false
	var fresh := false
	if frame < FRAMES - 1:
		done = (n == 1 and last_roll == 10) or n == 2
	elif n == 1:
		fresh = last_roll == 10
	elif n == 2:
		var a: int = fr[0]
		if a == 10:
			fresh = last_roll == 10
		elif a + last_roll == 10:
			fresh = true
		else:
			done = true
	else:
		done = true
	var kept: Array[Pin] = []
	for p: Pin in pins:
		if not (p.fallen or p.gone):
			kept.append(p)
	if done:
		frame += 1
		if frame >= FRAMES:
			over = true
			score = totals()[FRAMES - 1]
			phase = "done"
			return
		_new_rack()
	elif fresh:
		_new_rack()
	else:
		pins = kept
		_rack_down = 10 - kept.size()
		rack_ball += 1
	var t := totals()
	for k in range(t.size() - 1, -1, -1):
		if t[k] >= 0:
			score = t[k]
			break
	phase = "aim"
	ball = Vector2(aim_x, BALL_Y)
	message = ""


# --- Drawing ---

func draw(c: CanvasItem) -> void:
	c.draw_rect(Rect2(0, 0, FIELD.x, FIELD.y), Color(0.07, 0.05, 0.1))
	var left := CENTER - LANE_HALF
	c.draw_rect(Rect2(left - 28.0, 0, 28, FIELD.y), Color(0.14, 0.1, 0.18)) # Gutters.
	c.draw_rect(Rect2(CENTER + LANE_HALF, 0, 28, FIELD.y), Color(0.14, 0.1, 0.18))
	c.draw_rect(Rect2(left, 0, LANE_HALF * 2.0, FIELD.y), Color(0.82, 0.6, 0.34))
	for i in 20:
		c.draw_rect(Rect2(left + i * 12.0, 0, 1, FIELD.y), Color(0.66, 0.46, 0.25))
	c.draw_rect(Rect2(left, 0, LANE_HALF * 2.0, PIT_Y), Color(0.04, 0.03, 0.06))
	c.draw_rect(Rect2(left, 410, LANE_HALF * 2.0, 3), Color(0.8, 0.15, 0.15))
	for i in 7:
		var x := left + 30.0 + i * 30.0
		c.draw_colored_polygon([Vector2(x, 300 - absf(i - 3.0) * 12.0), Vector2(x - 5, 314 - absf(i - 3.0) * 12.0), Vector2(x + 5, 314 - absf(i - 3.0) * 12.0)], Color(0.5, 0.3, 0.15))
	for p: Pin in pins:
		if p.gone:
			continue
		if p.fallen:
			c.draw_set_transform(origin + p.pos, p.ang)
			c.draw_rect(Rect2(-12, -5, 24, 10), Color(0.96, 0.96, 0.92))
			c.draw_rect(Rect2(-3, -5, 5, 10), Color(0.85, 0.12, 0.12))
			c.draw_circle(Vector2(-12, 0), 5.0, Color(0.96, 0.96, 0.92))
			c.draw_set_transform(origin)
		else:
			c.draw_circle(p.pos + Vector2(2, 3), PIN_R, Color(0, 0, 0, 0.25))
			c.draw_circle(p.pos, PIN_R, Color(0.97, 0.97, 0.93))
			c.draw_arc(p.pos, 6.5, 0.0, TAU, 18, Color(0.85, 0.12, 0.12), 2.5)
			c.draw_circle(p.pos + Vector2(-3, -3), 2.0, Color(1, 1, 1))
	if not ball_gone:
		c.draw_circle(ball + Vector2(3, 4), BALL_R, Color(0, 0, 0, 0.3))
		c.draw_circle(ball, BALL_R, Color(0.16, 0.34, 0.86))
		c.draw_circle(ball + Vector2(-5, -6), 5.0, Color(0.5, 0.7, 1.0, 0.7))
		for k in 3:
			var a := _spin + k * 0.9 + 1.2
			c.draw_circle(ball + Vector2(cos(a), sin(a)) * 7.0, 2.4, Color(0.03, 0.06, 0.2))
	if phase == "aim":
		c.draw_dashed_line(ball + Vector2(0, -22), Vector2(ball.x, 200), Color(1, 1, 1, 0.4), 2.0, 12.0)
	draw_fx(c)
	_scoreboard(c)
	_side_panel(c)
	if message != "" and phase == "sweep":
		text(c, Vector2(left, 260), message, 40, Color(1.0, 0.9, 0.35), LANE_HALF * 2.0)


func _scoreboard(c: CanvasItem) -> void:
	c.draw_rect(Rect2(8, 8, 150, 464), Color(0, 0, 0, 0.55))
	var t := totals()
	for f in FRAMES:
		var y := 30.0 + f * 48.0
		var current := f == frame and not over
		c.draw_rect(Rect2(12, y - 16, 142, 42), Color(1.0, 0.86, 0.35, 0.22) if current else Color(1, 1, 1, 0.06))
		text(c, Vector2(16, y), "%d" % (f + 1), 14, Color(0.7, 0.7, 0.8))
		text(c, Vector2(40, y), marks(f), 16, Color.WHITE)
		if t[f] >= 0:
			text(c, Vector2(60, y + 20), str(t[f]), 18, Color(1.0, 0.86, 0.35))


func _side_panel(c: CanvasItem) -> void:
	var x := CENTER + LANE_HALF + 40.0
	text(c, Vector2(x, 34), "FRAME", 14, Color(0.7, 0.7, 0.8))
	text(c, Vector2(x, 60), "%d / %d" % [mini(frame + 1, FRAMES), FRAMES], 22, Color.WHITE)
	text(c, Vector2(x, 100), "BALL %d" % (frames[mini(frame, FRAMES - 1)].size() + 1), 18, Color(1.0, 0.86, 0.35))
	var bx := x + 30.0
	c.draw_rect(Rect2(bx - 2, 148, 34, 244), Color(0, 0, 0, 0.7))
	for i in 20:
		var f := i / 19.0
		var on := phase == "power" and power >= 1.0 - f
		var col := Color(0.3 + 0.7 * f, 1.0 - 0.7 * f, 0.2) if f < 1.0 else Color(1, 0.2, 0.2)
		col = col if on else col.darkened(0.7)
		c.draw_rect(Rect2(bx, 150 + i * 12, 30, 10), col)
	text(c, Vector2(x, 414), "POWER", 14, Color(0.7, 0.7, 0.8))
