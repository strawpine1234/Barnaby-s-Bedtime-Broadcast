class_name ArcadeStar
extends ArcadeGame
## Star Ranch: five waves of alien rustlers march down on the ranch. Shoot them, dodge their bombs, and
## shoot the bonus saucer that crosses once a wave. Three lives; if they reach the ranch it is over.

const WAVES := 5
const ROWS := [3, 4, 4, 5, 5]
const COLS := [6, 7, 8, 8, 8]
const KINDS := {3: ["C", "B", "A"], 4: ["C", "B", "B", "A"], 5: ["C", "B", "B", "A", "A"]}
const VALUE := {"A": 10, "B": 20, "C": 30}
const COLORS := {"A": Color(0.35, 0.85, 0.4), "B": Color(0.3, 0.55, 1.0), "C": Color(0.72, 0.42, 0.95)}
const SPACING := Vector2(46.0, 34.0)
const SHIP_Y := 440.0
const UFO_Y := 34.0
const INVADE_Y := 392.0

class Foe:
	var slot := Vector2.ZERO
	var kind := "A"

var wave := 0
var foes: Array[Foe] = []
var form := Vector2.ZERO ## Where the top left of the formation is.
var dir := 1.0
var ship_x := 320.0
var lives := 3
var invuln := 0.0
var cool := 0.0
var shots: Array[Vector2] = []
var bombs: Array[Vector2] = []
var ufo_x := 0.0
var ufo_on := false
var ufo_dir := 1.0
var ufo_done := false ## This wave's saucer has been shot or has gone.
var ufos_hit := 0
var cleared := false
var invaded := false
var banner := 0.0
var _total := 1
var _bomb_t := 1.0
var _ufo_t := 4.0
var _stars: Array[Vector3] = []


func _init() -> void:
	super()
	for i in 60:
		_stars.append(Vector3(_fx_rng.randf() * FIELD.x, _fx_rng.randf() * FIELD.y, 1.0 + float(i % 3)))
	_spawn_wave()


func title() -> String:
	return "STAR RANCH"


func rules() -> PackedStringArray:
	return PackedStringArray([
		"Five waves of alien rustlers are after the ranch.",
		"Shoot them all. Their bombs cost a life. Three lives.",
		"Shoot the saucer that crosses each wave for 100.",
		"Clear a wave +100. Lives left at the end +100 each.",
	])


func controls() -> String:
	return "A / D MOVE     SPACE FIRE"


func goals() -> Array[int]:
	return [1500, 2800, 3800]


func perfect_text() -> String:
	return "All five waves, no life lost, every saucer shot"


func cleared_text() -> String:
	return "RANCH SAVED" if cleared else ""


func perfect() -> bool:
	return cleared and lives == 3 and ufos_hit == WAVES


func _spawn_wave() -> void:
	foes.clear()
	var rows: int = ROWS[wave]
	var cols: int = COLS[wave]
	var kinds: Array = KINDS[rows]
	for r in rows:
		for c in cols:
			var f := Foe.new()
			f.slot = Vector2(c * SPACING.x, r * SPACING.y)
			f.kind = kinds[r]
			foes.append(f)
	_total = foes.size()
	form = Vector2((FIELD.x - (cols - 1) * SPACING.x) / 2.0, 70.0)
	dir = 1.0
	bombs.clear()
	_bomb_t = 1.4
	_ufo_t = 4.0
	ufo_on = false
	ufo_done = false
	banner = 1.6


func foe_at(f: Foe) -> Vector2:
	return form + f.slot


func step(delta: float, side: int, _down: bool, fire: bool, _pressed: bool) -> void:
	if over:
		return
	time += delta
	update_fx(delta)
	invuln = maxf(invuln - delta, 0.0)
	ship_x = clampf(ship_x + side * 340.0 * delta, 24.0, FIELD.x - 24.0)
	cool -= delta
	if fire and cool <= 0.0 and shots.size() < 3:
		cool = 0.24
		shots.append(Vector2(ship_x, SHIP_Y - 24.0))
		sfx("arcade_ping_lo", -14.0)
	_move_shots(delta)
	if banner > 0.0:
		banner -= delta
		return
	if not foes.is_empty():
		_march(delta)
		if over:
			return
		_drop_bombs(delta)
	_move_bombs(delta)
	_ufo(delta)
	if over:
		return
	if foes.is_empty() and ufo_done:
		_next_wave()


func _move_shots(delta: float) -> void:
	for i in range(shots.size() - 1, -1, -1):
		shots[i].y -= 560.0 * delta
		var hit := false
		for j in range(foes.size() - 1, -1, -1):
			var p := foe_at(foes[j])
			if absf(p.x - shots[i].x) < 19.0 and absf(p.y - shots[i].y) < 15.0:
				score += VALUE[foes[j].kind]
				burst(p, COLORS[foes[j].kind], 12)
				foes.remove_at(j)
				sfx("arcade_ping", -16.0)
				hit = true
				break
		if not hit and ufo_on and absf(ufo_x - shots[i].x) < 28.0 and absf(UFO_Y - shots[i].y) < 14.0:
			score += 100
			ufos_hit += 1
			ufo_on = false
			ufo_done = true
			burst(Vector2(ufo_x, UFO_Y), Color(1.0, 0.9, 0.4), 22, 200.0)
			sfx("arcade_ping_hi", -8.0)
			hit = true
		if hit or shots[i].y < -10.0:
			shots.remove_at(i)


func _march(delta: float) -> void:
	var killed := 1.0 - float(foes.size()) / _total
	form.x += dir * (38.0 + wave * 9.0) * (1.0 + killed * 2.2) * delta
	var lo := INF
	var hi := -INF
	var low := 0.0
	for f: Foe in foes:
		lo = minf(lo, form.x + f.slot.x)
		hi = maxf(hi, form.x + f.slot.x)
		low = maxf(low, form.y + f.slot.y)
	if (dir > 0.0 and hi > FIELD.x - 28.0) or (dir < 0.0 and lo < 28.0):
		dir = -dir
		form.x += dir * 3.0
		form.y += 16.0
		low += 16.0
	if low > INVADE_Y:
		invaded = true
		lives = 0
		over = true
		shake = 1.0
		burst(Vector2(ship_x, SHIP_Y), Color(1.0, 0.8, 0.3), 30, 220.0)
		sfx("arcade_hurt", -6.0)


func _drop_bombs(delta: float) -> void:
	_bomb_t -= delta
	if _bomb_t > 0.0:
		return
	_bomb_t = maxf(0.4, 1.5 - wave * 0.2) * rng.randf_range(0.6, 1.3)
	var f: Foe = foes[rng.randi_range(0, foes.size() - 1)]
	if rng.randf() < 0.4: # Some aim at you.
		for g: Foe in foes:
			if absf(foe_at(g).x - ship_x) < absf(foe_at(f).x - ship_x):
				f = g
	for g: Foe in foes: # Always the lowest of its column.
		if is_equal_approx(g.slot.x, f.slot.x) and g.slot.y > f.slot.y:
			f = g
	bombs.append(foe_at(f) + Vector2(0, 14))


func _move_bombs(delta: float) -> void:
	for i in range(bombs.size() - 1, -1, -1):
		bombs[i].y += (190.0 + wave * 25.0) * delta
		if invuln <= 0.0 and absf(bombs[i].x - ship_x) < 18.0 and absf(bombs[i].y - SHIP_Y) < 18.0:
			bombs.remove_at(i)
			_hurt()
			if over:
				return
		elif bombs[i].y > FIELD.y:
			bombs.remove_at(i)


func _hurt() -> void:
	lives -= 1
	invuln = 1.8
	shake = 0.8
	burst(Vector2(ship_x, SHIP_Y), Color(1.0, 0.7, 0.25), 24, 200.0)
	sfx("arcade_hurt", -8.0)
	if lives <= 0:
		over = true


func _ufo(delta: float) -> void:
	if ufo_done:
		return
	if not ufo_on:
		_ufo_t -= delta
		if _ufo_t <= 0.0 or foes.is_empty():
			ufo_on = true
			ufo_dir = 1.0 if wave % 2 == 0 else -1.0
			ufo_x = -30.0 if ufo_dir > 0.0 else FIELD.x + 30.0
		return
	ufo_x += ufo_dir * (150.0 + wave * 15.0) * delta
	if ufo_x < -40.0 or ufo_x > FIELD.x + 40.0:
		ufo_on = false
		ufo_done = true


func _next_wave() -> void:
	score += 100
	wave += 1
	sfx("arcade_win", -10.0)
	if wave >= WAVES:
		score += lives * 100
		cleared = true
		over = true
	else:
		_spawn_wave()


func draw(c: CanvasItem) -> void:
	for s: Vector3 in _stars:
		var y := fposmod(s.y + time * 14.0 * s.z, FIELD.y)
		c.draw_rect(Rect2(s.x, y, s.z, s.z), Color(0.7, 0.8, 1.0, 0.25 + 0.2 * s.z))
	var frame := int(time * 2.0) % 2
	for f: Foe in foes:
		spr(c, "enemy%s%d" % [f.kind, frame], foe_at(f))
	if ufo_on:
		spr(c, "ufo", Vector2(ufo_x, UFO_Y))
	for s: Vector2 in shots:
		spr(c, "shot_p", s, 3.0)
	for b: Vector2 in bombs:
		spr(c, "shot_e", b, 3.0)
	if not (invuln > 0.0 and int(time * 14.0) % 2 == 0) and not (over and lives <= 0):
		spr(c, "ship", Vector2(ship_x, SHIP_Y), 3.0)
	draw_fx(c)
	text(c, Vector2(12, 26), "SCORE %05d" % score, 22, Color.WHITE)
	text(c, Vector2(FIELD.x - 190, 26), "WAVE %d / %d" % [mini(wave + 1, WAVES), WAVES], 22, Color(1.0, 0.86, 0.35))
	for i in lives:
		spr(c, "ship", Vector2(30.0 + i * 34.0, FIELD.y - 18.0), 1.6)
	if banner > 0.0 and not over:
		text(c, Vector2(0, 250), "WAVE %d" % (wave + 1), 46, Color(1.0, 0.86, 0.35), FIELD.x)
