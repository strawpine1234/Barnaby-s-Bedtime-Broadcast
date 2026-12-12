class_name ArcadeHop
extends ArcadeGame
## Cactus Hop: a goat runs the desert for 90 seconds, always faster. Jump the cacti and tumbleweeds, duck under
## the vultures, grab the coins. Three hearts. The course is the same every run, so it can be learned.

const DURATION := 90.0
const GROUND := 392.0
const GX := 130.0 ## Where the goat stands on the screen.
const COURSE_SEED := 1982
const COURSE_END := 36000.0
const UFO_AT := DURATION / 2.0 ## Halfway, something swoops in. Nothing says so beforehand.
const UFO_WARN := 1.0 ## The screen flickers this long first.
const UFO_SPEED := 1100.0
const UFO_Y := 82.0 ## Its height above the ground: you have to be in the air to meet it.

class Thing:
	var kind := "cactus" ## cactus, big, vulture, tumble, coin.
	var x := 0.0 ## Pixels from the start, centre.
	var y := 0.0 ## Its bottom, above the ground.
	var w := 24.0
	var h := 42.0
	var vx := 0.0
	var born := -1.0 ## When a tumbleweed came into view and began to roll.
	var taken := false
	var missed := false

var things: Array[Thing] = []
var dist := 0.0 ## Pixels run.
var y := 0.0 ## The goat's feet above the ground.
var vy := 0.0
var ducking := false
var hearts := 3
var hits := 0
var invuln := 0.0
var stumble := 0.0
var coins := 0
var coins_missed := 0
var finished := false
var bonus := 0
var ufo_phase := 0 ## 0 not yet, 1 warning, 2 swooping, 3 gone.
var ufo_x := 0.0
var ufo_hit := false
var _flash := 0.0
var _buffer := 0.0
var _dust: Array[Vector2] = []


func _init() -> void:
	super()
	_build()


func title() -> String:
	return "CACTUS HOP"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Run the desert for 90 seconds. It only gets faster.",
		"Jump cacti and tumbleweeds. Hold jump for a higher hop.",
		"Duck under the vultures. Grab every coin (5 each).",
		"Three hearts. 1 point a metre, +100 per heart at the end.",
	])


func controls() -> String:
	return "SPACE JUMP (HOLD = HIGHER)     S / DOWN DUCK"


func goals() -> Array[int]:
	return [2400, 3600, 4300]


func perfect_text() -> String:
	return "Run the full 90 seconds without a hit, miss no coin, and jump into the UFO"


func cleared_text() -> String:
	return "COURSE COMPLETE" if finished else ""


func perfect() -> bool:
	return finished and hits == 0 and coins_missed == 0 and ufo_hit


func meters() -> int:
	return int(dist / 10.0)


func speed() -> float:
	return (250.0 + 2.4 * time) * (0.6 if stumble > 0.0 else 1.0)


# --- The course ---

func _thing(kind: String, x: float, y_: float, w: float, h: float, vx := 0.0) -> void:
	var t := Thing.new()
	t.kind = kind
	t.x = x
	t.y = y_
	t.w = w
	t.h = h
	t.vx = vx
	things.append(t)


func _cactus(x: float, big := false) -> void:
	_thing("big" if big else "cactus", x, 0.0, 30.0 if big else 24.0, 57.0 if big else 42.0)


func _coin(x: float, y_: float) -> void:
	_thing("coin", x, y_, 26.0, 26.0)


func _arc(x: float) -> void: # Five coins along a jump over whatever is at x.
	var heights := [14.0, 52.0, 70.0, 52.0, 14.0]
	for i in 5:
		_coin(x + (i - 2) * 46.0, heights[i])


func _build() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = COURSE_SEED
	var x := 900.0
	while x < COURSE_END:
		var hard := minf(x / 20000.0, 1.0)
		var at := x + 110.0
		var pick := r.randf()
		if pick < 0.22:
			_cactus(at)
			_arc(at)
		elif pick < 0.36:
			_cactus(at, true)
			_arc(at)
		elif pick < 0.50:
			_cactus(at)
			_cactus(at + 40.0)
			_arc(at + 20.0)
		elif pick < 0.64:
			_thing("vulture", at, 30.0, 40.0, 26.0)
			for i in 3:
				_coin(at + (i - 1) * 46.0, 4.0)
		elif pick < 0.80:
			_thing("tumble", at + 260.0, 0.0, 30.0, 30.0, -150.0)
		elif pick < 0.90:
			_cactus(at, true)
			_cactus(at + 44.0)
			_arc(at + 22.0)
		else:
			_thing("vulture", at, 30.0, 40.0, 26.0)
			_cactus(at + 150.0)
			_arc(at + 150.0)
		x += 260.0 + lerpf(200.0, 90.0, hard) + r.randf() * 120.0


# --- Play ---

func step(delta: float, _side: int, down: bool, fire: bool, pressed: bool) -> void:
	if over:
		return
	time += delta
	update_fx(delta)
	invuln = maxf(invuln - delta, 0.0)
	stumble = maxf(stumble - delta, 0.0)
	dist += speed() * delta
	ducking = down and y <= 0.0
	_buffer = 0.12 if pressed else maxf(_buffer - delta, 0.0)
	if _buffer > 0.0 and y <= 0.0 and not ducking:
		vy = 620.0
		_buffer = 0.0
		sfx("arcade_ping_lo", -12.0)
	if y > 0.0 or vy > 0.0:
		if not fire and vy > 250.0:
			vy = 250.0 # Let go early for a short hop.
		vy -= 1900.0 * delta
		y += vy * delta
		if y <= 0.0:
			y = 0.0
			vy = 0.0
			for i in 3:
				_dust.append(Vector2(GX - 10.0 + i * 10.0, GROUND))
	if y <= 0.0 and int(time * 24.0) % 3 == 0:
		_dust.append(Vector2(GX - 20.0, GROUND - 2.0))
	_collide()
	if over:
		return
	_ufo(delta)
	for i in range(_dust.size() - 1, -1, -1):
		_dust[i] += Vector2(-speed() * delta * 0.6, -16.0 * delta)
		if _dust[i].x < GX - 90.0:
			_dust.remove_at(i)
	score = meters() + coins * 5 + bonus
	if time >= DURATION:
		finished = true
		bonus = hearts * 100
		score += bonus
		over = true
		sfx("arcade_win", -10.0)


func _ufo(delta: float) -> void:
	_flash = maxf(_flash - delta * 3.0, 0.0)
	match ufo_phase:
		0:
			if time >= UFO_AT - UFO_WARN:
				ufo_phase = 1
				sfx("arcade_glitch", -4.0)
		1:
			if time >= UFO_AT:
				ufo_phase = 2
				ufo_x = FIELD.x + 80.0
		2:
			ufo_x -= UFO_SPEED * delta
			var top := y + (22.0 if ducking else 44.0)
			if absf(ufo_x - GX) < 48.0 and y < UFO_Y + 17.0 and top > UFO_Y - 17.0:
				ufo_hit = true
				ufo_phase = 3
				_flash = 1.0
				shake = 0.8
				burst(Vector2(GX, GROUND - UFO_Y), Color(0.6, 1.0, 0.8), 30, 260.0)
				sfx("arcade_glitch", -2.0)
			elif ufo_x < -90.0:
				ufo_phase = 3


func screen_x(t: Thing) -> float:
	var sx := t.x - dist + GX
	if t.born >= 0.0:
		sx += t.vx * (time - t.born) # A tumbleweed rolls at you once it is in view.
	return sx


func _collide() -> void:
	for t: Thing in things:
		if t.vx != 0.0 and t.born < 0.0 and t.x - dist + GX < FIELD.x + 40.0:
			t.born = time
	var top := y + (22.0 if ducking else 44.0)
	for t: Thing in things:
		var tx := screen_x(t)
		if t.taken or t.missed or tx > FIELD.x + 80.0:
			continue
		if tx < GX - 60.0:
			if t.kind == "coin":
				t.missed = true
				coins_missed += 1
			continue
		var pad := 0.0 if t.kind == "coin" else 5.0
		var overlap_x := absf(tx - GX) < t.w / 2.0 + 16.0 - pad
		var overlap_y := t.y + pad < top and t.y + t.h - pad > y
		if not (overlap_x and overlap_y):
			continue
		if t.kind == "coin":
			t.taken = true
			coins += 1
			burst(Vector2(tx, GROUND - t.y - 12.0), Color(1.0, 0.88, 0.3), 6, 90.0)
			sfx("arcade_ping_hi", -16.0)
		elif invuln <= 0.0:
			hearts -= 1
			hits += 1
			invuln = 1.5
			stumble = 0.6
			vy = 300.0
			shake = 0.6
			burst(Vector2(GX, GROUND - y - 20.0), Color(1.0, 0.9, 0.9), 14, 170.0)
			sfx("arcade_hurt", -8.0)
			if hearts <= 0:
				over = true
				return


# --- Drawing ---

func draw(c: CanvasItem) -> void:
	for i in 60: # Sky.
		var f := i / 60.0
		c.draw_rect(Rect2(0, i * (GROUND / 60.0), FIELD.x, GROUND / 60.0 + 1.0), Color(0.98 - f * 0.12, 0.45 + f * 0.3, 0.3 + f * 0.25))
	c.draw_circle(Vector2(500, 150), 54.0, Color(1.0, 0.92, 0.5))
	c.draw_circle(Vector2(500, 150), 44.0, Color(1.0, 0.97, 0.7))
	_mesas(c, 0.06, 70.0, 0.0, Color(0.62, 0.3, 0.32))
	_mesas(c, 0.15, 48.0, 2.3, Color(0.45, 0.2, 0.26))
	c.draw_rect(Rect2(0, GROUND, FIELD.x, FIELD.y - GROUND), Color(0.52, 0.31, 0.17))
	c.draw_rect(Rect2(0, GROUND, FIELD.x, 6), Color(0.66, 0.42, 0.24))
	for i in 12: # Pebbles scroll with the ground.
		c.draw_rect(Rect2(fposmod(i * 83.0 - dist, FIELD.x + 40.0) - 20.0, GROUND + 16.0 + (i * 37) % 70, 8, 3), Color(0.4, 0.23, 0.13))
	for t: Thing in things:
		var tx := screen_x(t)
		if tx < -60.0 or tx > FIELD.x + 60.0 or t.taken:
			continue
		var base := GROUND - t.y
		match t.kind:
			"cactus": spr(c, "cactus_s", Vector2(tx, base - 22.5), 3.0)
			"big": spr(c, "cactus_b", Vector2(tx, base - 30.0), 3.0)
			"vulture": spr(c, "vulture%d" % (int(time * 5.0) % 2), Vector2(tx, base - 14.0), 3.0)
			"tumble": spr(c, "tumble", Vector2(tx, base - 15.0), 3.0, int(time * 8.0) % 2 == 0)
			"coin": spr(c, "coin%d" % (int(time * 6.0) % 2), Vector2(tx, base - 13.0), 3.0)
	for d: Vector2 in _dust:
		c.draw_rect(Rect2(d, Vector2(5, 5)), Color(0.85, 0.7, 0.5, 0.6))
	if not (invuln > 0.0 and int(time * 14.0) % 2 == 0):
		if ducking:
			spr(c, "goat_duck", Vector2(GX, GROUND - y - 13.5), 3.0)
		elif y > 0.0:
			spr(c, "goat_jump", Vector2(GX, GROUND - y - 18.0), 3.0)
		else:
			spr(c, "goat_run%d" % (int(dist / 40.0) % 2), Vector2(GX, GROUND - 21.0), 3.0)
	draw_fx(c)
	if ufo_phase == 1 and int(time * 24.0) % 2 == 0: # A flicker down the right edge, then it comes.
		c.draw_rect(Rect2(FIELD.x - 36.0, 0, 36, FIELD.y), Color(1.0, 0.2, 0.3, 0.35))
	if ufo_phase == 2:
		for k in 8:
			c.draw_rect(Rect2(ufo_x + 20.0 + k * 22.0, GROUND - UFO_Y - 10.0 + k % 3 * 6.0, 30, 3), Color(0.6, 1.0, 0.9, 0.5 - k * 0.06))
		spr(c, "ufo", Vector2(ufo_x, GROUND - UFO_Y), 4.0, false, Color(0.8, 1.0, 0.9))
	if _flash > 0.0:
		c.draw_rect(Rect2(0, 0, FIELD.x, FIELD.y), Color(1, 1, 1, _flash * 0.8))
	text(c, Vector2(12, 28), "%d M" % meters(), 24, Color.WHITE)
	text(c, Vector2(12, 54), "COINS %d" % coins, 18, Color(1.0, 0.88, 0.3))
	for i in hearts:
		spr(c, "heart", Vector2(FIELD.x - 28.0 - i * 32.0, 24.0), 3.0)
	var left := clampf(1.0 - time / DURATION, 0.0, 1.0)
	c.draw_rect(Rect2(FIELD.x / 2.0 - 100.0, 14, 200, 10), Color(0, 0, 0, 0.5))
	c.draw_rect(Rect2(FIELD.x / 2.0 - 100.0, 14, 200.0 * left, 10), Color(1.0, 0.86, 0.35))


func _mesas(c: CanvasItem, parallax: float, tall: float, phase: float, color: Color) -> void:
	for i in 108:
		var x := i * 6.0
		var wx := x + dist * parallax
		var h := tall * (0.55 + 0.3 * sin(wx * 0.011 + phase) + 0.25 * signf(sin(wx * 0.004 + phase * 2.0)))
		c.draw_rect(Rect2(x, GROUND - h, 6, h), color)
