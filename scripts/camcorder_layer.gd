class_name CamcorderLayer
extends Control
## Found-footage look for everything seen through the watchman's own eyes.
## Add it above the picture and below the HUD.

const VIEW := Vector2(1280, 720)
## The whole picture, shake included, fits inside the shader's black border.
const ZOOM := 1.07
const SHAKE := 0.0045 ## Furthest the picture drifts, in screen widths.

var recorded := 0.0 ## Seconds of tape used.

var _sway := Vector2.ZERO
var _tape := ColorRect.new()
var _marks := Control.new()
var _effect := ShaderMaterial.new()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	# The picture below may already use a screen-reading effect (the flashlight).
	var copy := BackBufferCopy.new()
	copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(copy)
	_effect.shader = preload("res://shaders/camcorder.gdshader")
	_effect.set_shader_parameter("zoom", ZOOM)
	_tape.material = _effect
	for layer: Control in [_tape, _marks]:
		add_child(layer)
		layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		layer.mouse_filter = MOUSE_FILTER_IGNORE
	_marks.draw.connect(_draw_marks)


func advance(delta: float) -> void:
	recorded += delta
	# With the filter off the picture is shown as it is: no tape, no shake.
	_tape.visible = Settings.vhs
	_marks.visible = false # No REC counter: the HUD is only the two bars.
	if not Settings.vhs:
		_sway = Vector2.ZERO
		return
	# Slow breathing drift plus a small tremor; never fast enough to distract.
	var t := recorded
	_sway = Vector2(sin(t * 0.9) * 0.6 + sin(t * 2.3 + 1.0) * 0.3 + sin(t * 7.1) * 0.06,
			sin(t * 1.2 + 2.0) * 0.6 + sin(t * 2.9) * 0.25 + sin(t * 6.3) * 0.06) * SHAKE
	_effect.set_shader_parameter("sway", _sway)
	_effect.set_shader_parameter("grain", Settings.vhs_static)
	_effect.set_shader_parameter("bar", Settings.vhs_bar)
	_marks.queue_redraw()


## Leave one part of the picture off the tape (window pixels); an empty rect for none.
func set_clear(part: Rect2) -> void:
	_effect.set_shader_parameter("clear", Vector4(part.position.x / VIEW.x, part.position.y / VIEW.y,
			part.size.x / VIEW.x, part.size.y / VIEW.y))


func set_glitch(amount: float) -> void:
	_effect.set_shader_parameter("glitch", amount)


## Where on the steady picture a point on the shaking screen is, so that clicks
## and the flashlight land on what the player sees.
func through(at: Vector2) -> Vector2:
	if not Settings.vhs:
		return at
	return ((at / VIEW - Vector2(0.5, 0.5)) * ZOOM + Vector2(0.5, 0.5) + _sway) * VIEW


func _draw_marks() -> void:
	var ink := Color(0.92, 0.92, 0.88, 0.5)
	if fmod(recorded, 1.6) < 0.9:
		_marks.draw_circle(Vector2(566, 50), 6.0, Color(0.8, 0.08, 0.05, 0.9))
	var s := int(recorded)
	_marks.draw_string(ThemeDB.fallback_font, Vector2(580, 57), "REC  %d:%02d:%02d" % [
			s / 3600, s / 60 % 60, s % 60], HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(ink, 0.85))
