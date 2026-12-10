class_name BarnMenu
## How the television's menus look with Tape 1 in: a plank wall ringed with marquee bulbs, western lettering,
## a painted sign, pins and a ball, and wooden buttons. TitleView draws its pages with these.

const FACE: Font = preload("res://assets/fonts/Rye-Regular.ttf")
const INK := Color(0.09, 0.04, 0.02)
const CREAM := Color(1.0, 0.93, 0.74)
const GOLD := Color(1.0, 0.76, 0.28)
const RED := Color(0.62, 0.13, 0.09)
const WOOD := Color(0.42, 0.23, 0.11)
const WOOD_LIT := Color(0.66, 0.38, 0.16)


## The wall behind every page, with the bulbs chasing round it.
static func backdrop(on: CanvasItem, size: Vector2, clock: float) -> void:
	var wide := size.x / 9.0
	for i in 9:
		var shade := 0.78 + 0.22 * fposmod(i * 0.618, 1.0)
		on.draw_rect(Rect2(i * wide, 0, wide, size.y), Color(0.17, 0.085, 0.055) * Color(shade, shade, shade))
		for k in 5: # Grain.
			var x := i * wide + 8.0 + fposmod(i * 23.0 + k * 31.0, wide - 14.0)
			var y := fposmod(i * 97.0 + k * 113.0, size.y - 90.0)
			on.draw_line(Vector2(x, y), Vector2(x + 2.0, y + 40.0 + fposmod(k * 29.0, 50.0)), Color(0, 0, 0, 0.22), 1.5)
		on.draw_rect(Rect2(i * wide, 0, 2.0, size.y), Color(0, 0, 0, 0.55))
	for i in 12: # Darker towards the edges.
		on.draw_rect(Rect2(Vector2.ZERO, size).grow(-i * 5.0), Color(0, 0, 0, 0.055), false, 10.0)
	var inner := Rect2(Vector2.ZERO, size).grow(-17.0)
	on.draw_rect(inner, INK, false, 12.0)
	on.draw_rect(inner, RED, false, 7.0)
	var across := 18
	var down := 13
	var bulbs: Array[Vector2] = []
	for i in across:
		bulbs.append(Vector2(lerpf(inner.position.x, inner.end.x, float(i) / across), inner.position.y))
	for i in down:
		bulbs.append(Vector2(inner.end.x, lerpf(inner.position.y, inner.end.y, float(i) / down)))
	for i in across:
		bulbs.append(Vector2(lerpf(inner.end.x, inner.position.x, float(i) / across), inner.end.y))
	for i in down:
		bulbs.append(Vector2(inner.position.x, lerpf(inner.end.y, inner.position.y, float(i) / down)))
	for i in bulbs.size():
		var lit := posmod(i - int(clock * 6.0), 3) == 0
		if lit:
			on.draw_circle(bulbs[i], 9.0, Color(1.0, 0.7, 0.2, 0.22))
		on.draw_circle(bulbs[i], 4.0, Color(1.0, 0.93, 0.65) if lit else Color(0.55, 0.38, 0.16))


## Lettering with a dark edge and a drop shadow, centred on a point.
static func letters(on: CanvasItem, text: String, centre: Vector2, size: int, color: Color) -> void:
	var span := FACE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var at := centre + Vector2(-span / 2.0, (FACE.get_ascent(size) - FACE.get_descent(size)) / 2.0)
	var drop := Vector2(size, size) * 0.07
	on.draw_string_outline(FACE, at + drop, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, size / 5, Color(0, 0, 0, 0.5))
	on.draw_string_outline(FACE, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, size / 5, INK)
	on.draw_string(FACE, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


## The same, bent over an arch whose top is at `top`.
static func arch(on: CanvasItem, text: String, top: Vector2, radius: float, size: int, color: Color) -> void:
	var span := FACE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var hub := top + Vector2(0, radius)
	var half := (FACE.get_ascent(size) - FACE.get_descent(size)) / 2.0
	for pass_no in 3: # Shadow, edge, face, so no letter's edge covers its neighbour.
		var along := -span / 2.0
		for letter in text:
			var wide := FACE.get_string_size(letter, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
			var turn := (along + wide / 2.0) / radius
			var at := hub + Vector2(sin(turn), -cos(turn)) * radius
			on.draw_set_transform(at + (Vector2(size, size) * 0.07 if pass_no == 0 else Vector2.ZERO), turn)
			var pen := Vector2(-wide / 2.0, half)
			if pass_no < 2:
				on.draw_string_outline(FACE, pen, letter, HORIZONTAL_ALIGNMENT_LEFT, -1, size, size / 5,
						Color(0, 0, 0, 0.5) if pass_no == 0 else INK)
			else:
				on.draw_string(FACE, pen, letter, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)
			along += wide
	on.draw_set_transform(Vector2.ZERO)


## A wooden plank with a brass edge. `full` (0-1) makes it a slider filled that far.
static func plank(on: CanvasItem, rect: Rect2, lit: bool, full := -1.0, face := WOOD) -> void:
	var box := StyleBoxFlat.new()
	box.set_corner_radius_all(9)
	box.bg_color = Color(0, 0, 0, 0.45)
	on.draw_style_box(box, Rect2(rect.position + Vector2(3, 5), rect.size))
	var wood := face.lightened(0.2) if lit else face
	box.bg_color = Color(0.13, 0.065, 0.035) if full >= 0.0 else wood
	on.draw_style_box(box, rect)
	if full >= 0.0:
		box.bg_color = WOOD_LIT if lit else WOOD
		on.draw_style_box(box, Rect2(rect.position, Vector2(maxf(rect.size.x * full, 18.0), rect.size.y)))
	for k in 2: # Grain.
		var y := rect.position.y + rect.size.y * (0.3 + 0.42 * k)
		on.draw_line(Vector2(rect.position.x + 24.0 + k * 40.0, y), Vector2(rect.end.x - 56.0 + k * 22.0, y), Color(0, 0, 0, 0.16), 2.0)
	box.draw_center = false
	box.border_color = INK
	box.set_border_width_all(5)
	on.draw_style_box(box, rect)
	box.border_color = CREAM if lit else GOLD.darkened(0.15)
	box.set_border_width_all(2)
	box.set_corner_radius_all(6)
	on.draw_style_box(box, rect.grow(-5.0))
	for x: float in [rect.position.x + 13.0, rect.end.x - 13.0]: # Nails.
		on.draw_circle(Vector2(x, rect.get_center().y), 3.5, INK)
		on.draw_circle(Vector2(x - 1.0, rect.get_center().y - 1.0), 1.5, CREAM)


static func star(on: CanvasItem, centre: Vector2, radius: float, color := GOLD) -> void:
	var points := PackedVector2Array()
	for i in 10:
		var angle := -PI / 2.0 + i * PI / 5.0
		points.append(centre + Vector2(cos(angle), sin(angle)) * (radius if i % 2 == 0 else radius * 0.45))
	on.draw_colored_polygon(points, color)
	points.append(points[0])
	on.draw_polyline(points, INK, 2.0, true)


static func _pin(on: CanvasItem, foot: Vector2, tall: float, lean: float) -> void:
	const HALF := [[0.0, 0.13], [0.1, 0.2], [0.28, 0.24], [0.45, 0.2], [0.62, 0.1], [0.72, 0.085], [0.82, 0.12],
			[0.92, 0.13], [0.98, 0.09], [1.0, 0.0]] # [height, half width] as shares of the pin.
	var points := PackedVector2Array()
	for p: Array in HALF:
		points.append(Vector2(p[1], -p[0]) * tall)
	for i in range(HALF.size() - 2, -1, -1):
		points.append(Vector2(-HALF[i][1], -HALF[i][0]) * tall)
	on.draw_set_transform(foot, lean)
	on.draw_colored_polygon(points, CREAM)
	for h: float in [0.66, 0.74]:
		on.draw_rect(Rect2(-0.088 * tall, -h * tall, 0.176 * tall, 0.035 * tall), RED)
	points.append(points[0])
	on.draw_polyline(points, INK, 3.0, true)
	on.draw_set_transform(Vector2.ZERO)


static func pins_and_ball(on: CanvasItem, middle: Vector2) -> void:
	for side: float in [-1.0, 1.0]:
		_pin(on, middle + Vector2(side * 92.0, 28.0), 66.0, side * 0.24)
		_pin(on, middle + Vector2(side * 60.0, 36.0), 76.0, side * 0.07)
	on.draw_circle(middle + Vector2(3, 8), 37.0, Color(0, 0, 0, 0.4))
	on.draw_circle(middle, 37.0, INK)
	on.draw_circle(middle, 33.0, Color(0.13, 0.2, 0.42))
	on.draw_arc(middle, 25.0, PI * 1.05, PI * 1.45, 12, Color(0.6, 0.72, 1.0, 0.7), 5.0, true)
	for hole: Vector2 in [Vector2(2, -12), Vector2(15, -7), Vector2(8, 6)]:
		on.draw_circle(middle + hole, 4.5, INK)


## The first page: the sign over the door, and the two buttons. `hover` is the button under the mouse.
static func title(on: CanvasItem, size: Vector2, start: Rect2, nights: Rect2, hover: String) -> void:
	var mid := size.x / 2.0
	arch(on, "Barnaby's", Vector2(mid, 84), 520.0, 66, GOLD)
	var sign_ := Rect2(mid - 262.0, 136, 524, 104)
	plank(on, sign_, false, -1.0, RED)
	letters(on, "Bowling Barn", sign_.get_center(), 58, CREAM)
	for x: float in [96.0, size.x - 96.0]:
		star(on, Vector2(x, 82), 19.0)
		star(on, Vector2(x + (30.0 if x < mid else -30.0), 112), 9.0)
	pins_and_ball(on, Vector2(mid, 298))
	for entry: Array in [["start", start, "START"], ["nights", nights, "NIGHTS"]]:
		var hot: bool = hover == entry[0]
		var button: Rect2 = (entry[1] as Rect2).grow(6.0 if hot else 0.0)
		plank(on, button, hot, -1.0, WOOD_LIT)
		letters(on, entry[2], button.get_center(), 44, Color.WHITE if hot else CREAM)


## A page's heading, between two stars.
static func heading(on: CanvasItem, size: Vector2, text: String) -> void:
	var mid := size.x / 2.0
	letters(on, text, Vector2(mid, 56), 40, GOLD)
	var half := FACE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x / 2.0 + 28.0
	for x: float in [mid - half, mid + half]:
		star(on, Vector2(x, 55), 12.0)
