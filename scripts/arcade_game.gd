class_name ArcadeGame
extends RefCounted
## What the four cabinet games share: a score, medal goals, sparks and the drawing helpers.
## A game is stepped with what is held (side -1/0/1, down, fire held, fire just pressed) so tests can play it.

const FIELD := Vector2(640, 480)

static var _font: SystemFont

var score := 0
var over := false ## It has ended, cleared or failed.
var time := 0.0
var shake := 0.0 ## 0 to 1, the screen jolts.
var origin := Vector2.ZERO ## Where the picture's corner is on the canvas being drawn to.
var rng := RandomNumberGenerator.new()
var _fx_rng := RandomNumberGenerator.new()
var _sparks: Array[Dictionary] = []


func _init() -> void:
	rng.seed = 1982
	_fx_rng.seed = 7


# --- What a game says about itself ---

func title() -> String:
	return ""


## Lines for the title screen.
func rules() -> PackedStringArray:
	return PackedStringArray()


func controls() -> String:
	return ""


## The scores that earn bronze, silver and gold.
func goals() -> Array[int]:
	return [100, 200, 300]


## The results screen's headline when it was not a failure.
func cleared_text() -> String:
	return ""


## What "perfect" means, shown once it has been done.
func perfect_text() -> String:
	return ""


func perfect() -> bool:
	return false


## "" for none, else bronze, silver, gold or glitch.
func medal() -> String:
	if not over:
		return ""
	if perfect():
		return "glitch"
	var g := goals()
	if score >= g[2]:
		return "gold"
	if score >= g[1]:
		return "silver"
	if score >= g[0]:
		return "bronze"
	return ""


func step(_delta: float, _side: int, _down: bool, _fire: bool, _pressed: bool) -> void:
	pass


func draw(_c: CanvasItem) -> void:
	pass


# --- Shared helpers ---

func sfx(sound: String, db := -10.0) -> void:
	Sfx.play(sound, 0.0, minf(db + 8.0, 0.0)) # The pings are quiet by themselves.


func burst(at: Vector2, color: Color, count := 10, speed := 150.0) -> void:
	for i in count:
		var v := Vector2.from_angle(_fx_rng.randf() * TAU) * speed * _fx_rng.randf_range(0.3, 1.0)
		_sparks.append({"p": at, "v": v, "life": _fx_rng.randf_range(0.3, 0.7), "color": color,
				"size": _fx_rng.randf_range(2.0, 5.0)})


func update_fx(delta: float) -> void:
	shake = maxf(shake - delta * 2.5, 0.0)
	for i in range(_sparks.size() - 1, -1, -1):
		var s := _sparks[i]
		s["life"] = float(s["life"]) - delta
		if float(s["life"]) <= 0.0:
			_sparks.remove_at(i)
			continue
		s["p"] = Vector2(s["p"]) + Vector2(s["v"]) * delta
		s["v"] = Vector2(s["v"]) * (1.0 - 2.0 * delta)


func draw_fx(c: CanvasItem) -> void:
	for s: Dictionary in _sparks:
		var col: Color = s["color"]
		col.a = clampf(float(s["life"]) * 2.5, 0.0, 1.0)
		var size_: float = s["size"]
		var p: Vector2 = s["p"]
		c.draw_rect(Rect2(p - Vector2(size_, size_) / 2.0, Vector2(size_, size_)), col)


## A sprite centred on at, scale times its own size.
func spr(c: CanvasItem, sprite: String, at: Vector2, scale_ := 3.0, flip := false, tint := Color.WHITE) -> void:
	var t := ArcadeArt.tex(sprite)
	var size_ := Vector2(t.get_size()) * scale_
	var rect := Rect2(at - size_ / 2.0, size_)
	if flip:
		rect = Rect2(at + Vector2(size_.x / 2.0, -size_.y / 2.0), Vector2(-size_.x, size_.y))
	c.draw_texture_rect(t, rect, false, tint)


static func font() -> SystemFont:
	if _font == null:
		_font = SystemFont.new()
		_font.font_names = ["Consolas", "Courier New"]
		_font.font_weight = 700
	return _font


## Text with a drop shadow; width > 0 centres it in that width.
func text(c: CanvasItem, at: Vector2, words: String, size_: int, color: Color, width := -1.0) -> void:
	var align := HORIZONTAL_ALIGNMENT_CENTER if width > 0.0 else HORIZONTAL_ALIGNMENT_LEFT
	c.draw_string(font(), at + Vector2(2, 2), words, align, width, size_, Color(0, 0, 0, 0.7))
	c.draw_string(font(), at, words, align, width, size_, color)
