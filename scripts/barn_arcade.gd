class_name BarnArcade
extends Control
## The cabinets the day shift playtests: Star Ranch, Cactus Hop, Pin Blaster, Moon Trucker, Gold Rush and Comet Chase.
## Each is a full game (see ArcadeStar, ArcadeHop, ArcadePins, ArcadeTruck) with a title screen, a results
## screen and bronze, silver and gold medals. Doing everything perfectly earns a secret fourth one that nothing on the cabinet mentions.
## step() runs it from what is held, so the tests can play without a window.

signal passed ## The first bronze or better this visit: the cabinet is tested.
signal glitched ## The secret medal.
signal finished ## A game has ended, with or without a medal.
signal left ## Esc: step away from the cabinet.

## Loaded when needed: a preload here would make the script and its scene wait on each other.
const SCENE_PATH := "res://scenes/barn/barn_arcade.tscn"
const FIELD := ArcadeGame.FIELD
const AT := Vector2(320, 120) ## The picture's corner on the 1280 x 720 screen.
const TITLES := {"star": "STAR RANCH", "cactus": "CACTUS HOP", "pins": "PIN BLASTER", "truck": "MOON TRUCKER",
		"gold": "GOLD RUSH", "comet": "COMET CHASE"}
## Loaded by path, so a project whose class list is out of date (an editor open before a game was added) still finds them.
const GAMES := {
	"star": preload("res://scripts/arcade_star.gd"), "cactus": preload("res://scripts/arcade_hop.gd"),
	"pins": preload("res://scripts/arcade_pins.gd"), "truck": preload("res://scripts/arcade_truck.gd"),
	"gold": preload("res://scripts/arcade_gold.gd"), "comet": preload("res://scripts/arcade_comet.gd"),
}
const MEDAL_COLORS := {"bronze": Color(0.8, 0.5, 0.25), "silver": Color(0.8, 0.83, 0.9), "gold": Color(1.0, 0.82, 0.22)}

## The best score and medal of each cabinet this session, whoever plays.
static var best := {}
## Tests set this to play the same game every time.
static var fixed_seed := 0

var kind := "star"
var game: ArcadeGame
var phase := "title" ## title, play, result.
var won := false ## A medal has been earned this visit.
var medal := ""
var new_best := false
var score: int:
	get: return game.score if game != null else 0
var _fire_was := false
var _t := 0.0
## The picture's own layer, in the scene; a getter so the cabinet also works before it is in the tree.
var _screen: Control:
	get:
		return $Screen


## The cabinet is a scene; make one with this, not BarnArcade.new().
static func create() -> BarnArcade:
	return (load(SCENE_PATH) as PackedScene).instantiate()


func start(which: String) -> void:
	kind = which
	won = false
	_new_game()
	phase = "title"
	_t = 0.0
	_fire_was = true # A press that opened the cabinet must not also start the game.


func _new_game() -> void:
	game = (GAMES[kind] as GDScript).new()
	if fixed_seed != 0:
		game.rng.seed = fixed_seed
	else:
		game.rng.randomize()
	medal = ""
	new_best = false


## side: -1, 0 or 1. fire: Space, held. down: S or the down arrow, held.
func step(delta: float, side: int, fire: bool, down := false) -> void:
	var pressed := fire and not _fire_was
	_fire_was = fire
	_t += delta
	match phase:
		"title":
			if pressed and _t > 0.3:
				phase = "play"
				Sfx.play("arcade_ping_lo", 0.0, -2.0)
		"play":
			game.step(delta, side, down, fire, pressed)
			if game.over:
				_finish()
		"result":
			if pressed and _t > 1.2:
				_new_game()
				phase = "play"


func _finish() -> void:
	phase = "result"
	_t = 0.0
	medal = game.medal()
	var old: Dictionary = best.get(kind, {"score": -1, "rank": 0})
	new_best = game.score > int(old["score"])
	if new_best:
		best[kind] = {"score": game.score, "medal": medal}
	if medal == "glitch":
		Sfx.play("arcade_glitch", 0.0, -2.0)
		glitched.emit()
	elif medal != "":
		Sfx.play("arcade_win", 0.0, -2.0)
	else:
		Sfx.play("arcade_lose", 0.0, -3.0)
	finished.emit()
	if medal != "" and not won:
		won = true
		passed.emit()


func _process(delta: float) -> void:
	if not visible:
		return
	var side := int(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) \
			- int(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
	var down := Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)
	step(minf(delta, 0.05), side, Input.is_physical_key_pressed(KEY_SPACE), down)
	queue_redraw()


# --- Drawing ---

func _text(at: Vector2, words: String, size_: int, color: Color, width := -1.0) -> void:
	game.text(_screen, at, words, size_, color, width)


func _draw() -> void:
	if game == null:
		return
	draw_rect(Rect2(Vector2.ZERO, Vector2(1280, 720)), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(AT - Vector2(18, 70), FIELD + Vector2(36, 110)), Color(0.28, 0.06, 0.07))
	game.text(self, Vector2(AT.x, AT.y - 26), TITLES[kind], 34, Color(1.0, 0.86, 0.35), FIELD.x)
	game.text(self, Vector2(AT.x, AT.y + FIELD.y + 30.0), game.controls(), 16, Color(0.85, 0.8, 0.75), FIELD.x)
	_screen.queue_redraw()


## The picture itself, on a child that clips whatever a game draws past its edge.
func _draw_screen() -> void:
	if game == null:
		return
	_screen.draw_rect(Rect2(Vector2.ZERO, FIELD), Color(0.03, 0.03, 0.09))
	var origin := Vector2.ZERO
	if game.shake > 0.0:
		origin = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * game.shake * 6.0
	game.origin = origin
	_screen.draw_set_transform(origin)
	match phase:
		"title":
			_draw_title()
		"play":
			game.draw(_screen)
		"result":
			game.draw(_screen)
			_draw_result()
	_screen.draw_set_transform(Vector2.ZERO)
	for y in range(0, int(FIELD.y), 4): # Scan lines.
		_screen.draw_rect(Rect2(0, y, FIELD.x, 1), Color(0, 0, 0, 0.26))


func _draw_title() -> void:
	_screen.draw_rect(Rect2(0, 0, FIELD.x, FIELD.y), Color(0.04, 0.03, 0.12))
	_text(Vector2(0, 74), TITLES[kind], 50, Color(1.0, 0.86, 0.35), FIELD.x)
	var y := 126.0
	for line: String in game.rules():
		_text(Vector2(0, y), line, 17, Color(0.9, 0.9, 1.0), FIELD.x)
		y += 26.0
	var goals := game.goals()
	y = 262.0
	var names := ["bronze", "silver", "gold"]
	for i in 3:
		var at := Vector2(FIELD.x / 2.0 - 190.0 + i * 190.0, y + 30.0)
		_draw_medal(at, names[i], 26.0)
		_text(Vector2(at.x - 70.0, at.y + 50.0), "%d" % goals[i], 20, MEDAL_COLORS[names[i]], 140.0)
	if best.has(kind):
		_text(Vector2(0, y + 152.0), "BEST %d" % int(best[kind]["score"]), 18, Color(1.0, 0.86, 0.35), FIELD.x)
	if int(_t * 2.0) % 2 == 0:
		_text(Vector2(0, FIELD.y - 36.0), "PRESS SPACE TO START", 26, Color.WHITE, FIELD.x)


func _draw_result() -> void:
	_screen.draw_rect(Rect2(40, 70, FIELD.x - 80, 340), Color(0.02, 0.02, 0.08, 0.92))
	_screen.draw_rect(Rect2(40, 70, FIELD.x - 80, 340), Color(1.0, 0.86, 0.35, 0.8), false, 3.0)
	var headline := "GAME OVER"
	if medal == "glitch":
		headline = _scramble(7)
	elif game.cleared_text() != "":
		headline = game.cleared_text()
	_text(Vector2(0, 124), headline, 40, _result_color(), FIELD.x)
	_text(Vector2(0, 168), "SCORE %d" % game.score, 28, Color.WHITE, FIELD.x)
	if new_best:
		_text(Vector2(0, 196), "NEW BEST", 18, Color(1.0, 0.86, 0.35), FIELD.x)
	if medal != "":
		_draw_medal(Vector2(FIELD.x / 2.0, 274), medal, 44.0)
		var label: String = _scramble(6) + " MEDAL" if medal == "glitch" else medal.to_upper() + " MEDAL"
		_text(Vector2(0, 350), label, 22, _result_color(), FIELD.x)
		if medal == "glitch":
			_text(Vector2(0, 374), _scramble(34), 14, Color(0.6, 1.0, 0.7), FIELD.x)
		else:
			_text(Vector2(0, 374), "TEST PASSED", 18, Color(0.45, 1.0, 0.55), FIELD.x)
	else:
		_text(Vector2(0, 262), "NO MEDAL. BRONZE NEEDS %d" % game.goals()[0], 20, Color(1.0, 0.6, 0.5), FIELD.x)
	if _t > 1.2 and int(_t * 2.0) % 2 == 0:
		_text(Vector2(0, 398), "SPACE: PLAY AGAIN      ESC: LEAVE", 16, Color.WHITE, FIELD.x)
	if medal == "glitch":
		_glitch_over()


## Random letters and numbers that reshuffle a dozen times a second.
func _scramble(count: int) -> String:
	var rr := RandomNumberGenerator.new()
	rr.seed = int(Time.get_ticks_msec() / 80)
	var out := ""
	for i in count:
		out += "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"[rr.randi_range(0, 35)]
	return out


func _result_color() -> Color:
	if medal == "glitch":
		return Color.from_hsv(fposmod(_t * 1.5, 1.0), 0.6, 1.0)
	return MEDAL_COLORS.get(medal, Color(1.0, 0.6, 0.5))


## A coin on two ribbons. The glitch one is a flickering mess of the other three.
func _draw_medal(at: Vector2, tier: String, r: float) -> void:
	if tier == "glitch":
		var rr := RandomNumberGenerator.new()
		rr.seed = int(Time.get_ticks_msec() / 90)
		for i in 14:
			var col := Color.from_hsv(rr.randf(), 0.7, 1.0, 0.85)
			var p := at + Vector2(rr.randf_range(-r, r), rr.randf_range(-r, r))
			_screen.draw_rect(Rect2(p, Vector2(rr.randf_range(6.0, r), rr.randf_range(3.0, 10.0))), col)
		_screen.draw_circle(at, r * 0.75, Color(0.03, 0.03, 0.06))
		_screen.draw_arc(at, r * 0.75, 0.0, TAU, 28, Color.from_hsv(rr.randf(), 0.6, 1.0), 4.0)
		_text(Vector2(at.x - r, at.y + r * 0.3), "?!", int(r * 0.9), Color.from_hsv(rr.randf(), 0.5, 1.0), r * 2.0)
		return
	var col: Color = MEDAL_COLORS[tier]
	_screen.draw_colored_polygon([at + Vector2(-r * 0.7, 0), at + Vector2(-r * 0.2, 0), at + Vector2(-r * 0.1, r * 1.5), at + Vector2(-r * 0.5, r * 1.25), at + Vector2(-r * 0.9, r * 1.5)], Color(0.75, 0.15, 0.18))
	_screen.draw_colored_polygon([at + Vector2(r * 0.7, 0), at + Vector2(r * 0.2, 0), at + Vector2(r * 0.1, r * 1.5), at + Vector2(r * 0.5, r * 1.25), at + Vector2(r * 0.9, r * 1.5)], Color(0.15, 0.3, 0.75))
	_screen.draw_circle(at, r, col.darkened(0.35))
	_screen.draw_circle(at, r * 0.86, col)
	_screen.draw_circle(at, r * 0.62, col.lightened(0.18))
	var star: PackedVector2Array = []
	for i in 10:
		star.append(at + Vector2.from_angle(-PI / 2.0 + i * PI / 5.0) * (r * 0.5 if i % 2 == 0 else r * 0.22))
	_screen.draw_colored_polygon(star, col.darkened(0.25))
	_screen.draw_arc(at + Vector2(-r * 0.2, -r * 0.2), r * 0.7, PI * 1.05, PI * 1.5, 10, Color(1, 1, 1, 0.5), 3.0)


## Torn bands of the picture, as if the cabinet itself were corrupted.
func _glitch_over() -> void:
	var rr := RandomNumberGenerator.new()
	rr.seed = int(Time.get_ticks_msec() / 70)
	for i in 7:
		var y := rr.randf() * FIELD.y
		var col := Color.from_hsv(rr.randf(), 0.8, 1.0, 0.22)
		_screen.draw_rect(Rect2(rr.randf_range(-20.0, 40.0), y, FIELD.x, rr.randf_range(2.0, 12.0)), col)
