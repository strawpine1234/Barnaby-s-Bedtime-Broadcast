class_name HudBars
extends RefCounted
## All the HUD there is: how much running is left (blue, along the bottom) and how much flashlight (orange,
## up the right side). No names, numbers or frames. Controls are on the sheet in the pause menu.

const STAMINA := Color(0.22, 0.52, 0.95)
const TORCH := Color(1.0, 0.56, 0.1)
const WIDE := 360.0
const TALL := 260.0


static func stamina(on: CanvasItem, amount: float) -> void:
	var w := WIDE * clampf(amount, 0.0, 1.0)
	if w > 0.0:
		on.draw_rect(Rect2(640.0 - w / 2.0, 692.0, w, 10.0), STAMINA)


static func torch(on: CanvasItem, amount: float) -> void:
	var h := TALL * clampf(amount, 0.0, 1.0)
	if h > 0.0:
		on.draw_rect(Rect2(1248.0, 360.0 + TALL / 2.0 - h, 10.0, h), TORCH)
