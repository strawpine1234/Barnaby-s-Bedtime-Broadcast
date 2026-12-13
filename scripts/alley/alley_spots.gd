@tool
class_name AlleySpots
extends RefCounted
## Where things stand in the alley, in the floor sketch's pixels (blender/barn/alley_blockout.py and alley_routes.py):
## the stops the animatronics walk to, and the maths from sketch pixels to Godot metres. Used by AlleyWorld and, in the
## editor as well as in the game, by AlleyStop. Change a stop here; its figure follows.

const S := 0.035 ## Metres per sketch pixel, as in alley_blockout.py.
const EYE := 1.55
const START := Vector2(590, 486) ## The guard's chair.

## Every spot: [point, floor height]. STOPS in alley_routes.py, plus the four homes.
const SPOTS := {
	"STAGE": [Vector2(1313, 330), 0.6], "PERCH": [Vector2(491, 174), 0.4], "KENNEL": [Vector2(1219, 524), 0.05],
	"DOOR": [Vector2(584, 390.4), 0.0], # Right outside the drop door.
	"B1": [Vector2(1297, 146), 0.0], "B2": [Vector2(1135, 253), 0.12], "B3": [Vector2(677, 272), 0.0],
	"B4": [Vector2(702, 236), 0.0], "B5": [Vector2(477, 240), 0.0],
	"S1": [Vector2(1230, 128), 0.0], "S2": [Vector2(189, 212), 0.0], "S3": [Vector2(298, 428), 0.0],
	"S4": [Vector2(510, 350), 0.0], "S5": [Vector2(399, 259), 0.0], "S6": [Vector2(606, 350), 0.0],
	"R1": [Vector2(241, 126), 0.0], "R2": [Vector2(162, 441), 0.0], "R3": [Vector2(488.6, 464.5), 0.0],
	"H1": [Vector2(848, 532), 0.0], "H2": [Vector2(886, 447), 0.0], "H3": [Vector2(771, 404), 0.0], "H4": [Vector2(521, 465), -1.4],
}

## Each stop's figure and where it stands: [who, point] for the places two of them can be at, which are the homes.
## Everywhere else it is the letter the spot starts with (B1 is Barnaby's) at the spot's own point.
const HOMES := {
	"STAGE": [["B", Vector2(1313, 330)], ["S", Vector2(1313, 292)]], "PERCH": [["R", Vector2(491, 174)]],
	"KENNEL": [["H", Vector2(1219, 524)]], "DOOR": [["B", Vector2(584, 390.4)]],
}
const HEIGHTS := {"B": 1.56, "S": 1.10, "R": 1.07, "H": 0.93} ## As modelled, for where a name tag floats.


## Sketch pixels and a height to world metres (Blender's north, +Y, is -Z here).
static func at(p: Vector2, y := 0.0) -> Vector3:
	return Vector3((p.x - 584.0) * S, y, (p.y - 307.0) * S)


## Every figure of the alley as [who, spot], in the order of SPOTS.
static func figures() -> Array:
	var out: Array = []
	for spot: String in SPOTS:
		for entry: Array in HOMES.get(spot, [[spot[0], SPOTS[spot][0]]]):
			out.append([entry[0], spot])
	return out


## The sketch point `who` stands at when at `spot`.
static func point(who: String, spot: String) -> Vector2:
	for entry: Array in HOMES.get(spot, [[spot[0], SPOTS[spot][0]]]):
		if entry[0] == who:
			return entry[1]
	return SPOTS[spot][0]
