class_name FloorGrid
extends RefCounted
## The studio's floor as a grid of small cells, for a walker who must go round things:
## Wallace, who shambles after the player. It is built from the rooms' own collision
## boxes, the ones the player bumps into. Cells he cannot stand in are solid; cells near
## anything cost more, so he keeps to open floor and goes close to things only in doorways.
## Everything here is on the floor plan: Godot's x and z, as Vector2(x, z).

const CELL := 0.15
const CLEAR := 0.42 ## How near his middle may come to anything: doorways are 1.05 m wide, so
## this keeps him to their middle (a column of cells is always within reach of it).
const ROOMY := 0.8 ## Nearer than this to anything costs more...
const NEAR_COST := 6.0 ## ...this many times more.
const LOW := 0.4 ## Anything lower than this he steps up onto, like the Bedroom Stage.
const TALL := 1.6 ## Anything wholly above this he walks under.
const SNAP := 14 ## How many cells away to look for open floor near a wanted point.
const STRAIGHTEN := 4 ## Corners straightened in each path.
const LOOK_AHEAD := 40 ## Cells ahead looked at for each.

var astar := AStarGrid2D.new()
var gap := CLEAR ## This walker's own CLEAR: set before build.
var _corner := Vector2.ZERO ## Where cell (0, 0) starts.


## floors: the rectangles he may walk in. solids: rectangles he may not, which
## are grown by CLEAR all round.
func build(floors: Array[Rect2], solids: Array[Rect2]) -> void:
	var all := floors[0]
	for r: Rect2 in floors:
		all = all.merge(r)
	all = all.grow(1.0)
	_corner = all.position
	astar.region = Rect2i(0, 0, ceili(all.size.x / CELL), ceili(all.size.y / CELL))
	astar.cell_size = Vector2(CELL, CELL)
	astar.offset = _corner + Vector2(CELL, CELL) / 2.0 # A cell's point is its middle.
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()
	astar.fill_solid_region(astar.region, true)
	for r: Rect2 in floors:
		_fill(r, func(cell: Vector2i) -> void: astar.set_point_solid(cell, false))
	for r: Rect2 in solids:
		_fill(r.grow(ROOMY), func(cell: Vector2i) -> void: astar.set_point_weight_scale(cell, NEAR_COST))
	for r: Rect2 in solids:
		_fill(r.grow(gap), func(cell: Vector2i) -> void: astar.set_point_solid(cell, true))


func _fill(r: Rect2, each: Callable) -> void:
	var from := cell_of(r.position)
	var to := cell_of(r.end)
	for x in range(maxi(from.x, 0), mini(to.x, astar.region.size.x - 1) + 1):
		for y in range(maxi(from.y, 0), mini(to.y, astar.region.size.y - 1) + 1):
			if r.has_point(point_of(Vector2i(x, y))):
				each.call(Vector2i(x, y))


func cell_of(p: Vector2) -> Vector2i:
	return Vector2i(floori((p.x - _corner.x) / CELL), floori((p.y - _corner.y) / CELL))


func point_of(cell: Vector2i) -> Vector2:
	return _corner + (Vector2(cell) + Vector2(0.5, 0.5)) * CELL


func open(p: Vector2) -> bool:
	var cell := cell_of(p)
	return astar.is_in_boundsv(cell) and not astar.is_point_solid(cell)


## The open cell nearest a point, or (-1, -1) if there is none close by.
func nearest_open(p: Vector2) -> Vector2i:
	var at := cell_of(p)
	for ring in SNAP + 1:
		var best := Vector2i(-1, -1)
		var far := INF
		for x in range(at.x - ring, at.x + ring + 1):
			for y in range(at.y - ring, at.y + ring + 1):
				if maxi(absi(x - at.x), absi(y - at.y)) != ring:
					continue
				var cell := Vector2i(x, y)
				if astar.is_in_boundsv(cell) and not astar.is_point_solid(cell):
					var d := point_of(cell).distance_squared_to(p)
					if d < far:
						far = d
						best = cell
		if best.x >= 0:
			return best
	return Vector2i(-1, -1)


## The way from one point to another, straightened where the floor allows. Empty if
## there is none. The first point is the first one to walk to, not the start.
func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	var a := nearest_open(from)
	var b := nearest_open(to)
	if a.x < 0 or b.x < 0:
		return PackedVector2Array()
	var cells := astar.get_id_path(a, b)
	if cells.is_empty():
		return PackedVector2Array()
	var way := PackedVector2Array()
	for cell: Vector2i in cells:
		way.append(point_of(cell))
	way[way.size() - 1] = to if open(to) else point_of(b)
	# Straighten the next few corners: from each, on to the furthest point in plain sight
	# (looking only so far ahead). The rest is only a rough guide, redone as he goes.
	var out := PackedVector2Array()
	var here := from
	var i := 0
	while i < way.size() and out.size() < STRAIGHTEN:
		var j := mini(way.size() - 1, i + LOOK_AHEAD)
		while j > i and not clear(here, way[j]):
			j -= 1
		out.append(way[j])
		here = way[j]
		i = j + 1
	while i < way.size():
		out.append(way[mini(i + 3, way.size() - 1)])
		i += 4
	return out


## Open floor all along a line, with room for his bulk either side.
func clear(a: Vector2, b: Vector2) -> bool:
	var along := b - a
	var length := along.length()
	if length < 0.001:
		return open(a)
	var side := Vector2(-along.y, along.x) / length * 0.16
	var steps := ceili(length / (CELL * 0.5))
	for k in steps + 1:
		var p := a + along * (float(k) / steps)
		if not (open(p) and open(p + side) and open(p - side)):
			return false
		if astar.get_point_weight_scale(cell_of(p)) > 1.0 and k > 0 and k < steps:
			return false # Never cut a corner close to things: keep to the way found.
	return true
