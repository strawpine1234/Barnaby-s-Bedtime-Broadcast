@tool
class_name AlleyCast
## The four animatronics in the walkthrough. Each is a scene (scenes/barn/cast/*.tscn, an AlleyFigure inherited from
## assets/alley/cast/*.glb, which comes from blender/barn/alley_cast.py). The moth is the same without the script.

const NAMES := {"B": "barnaby", "S": "sally", "R": "ricky", "H": "hank"}
const SIZE := {"B": 1.35, "S": 1.3, "R": 1.2, "H": 1.0} ## How much bigger than modelled each one stands: the scale of its scene's root.
const SCENES := {
	"B": preload("res://scenes/barn/cast/barnaby.tscn"),
	"S": preload("res://scenes/barn/cast/sally.tscn"),
	"R": preload("res://scenes/barn/cast/ricky.tscn"),
	"H": preload("res://scenes/barn/cast/hank.tscn"),
}
const MOTH: PackedScene = preload("res://scenes/barn/cast/moth.tscn")


## A character standing at the origin facing +Z. Its eye dots hang from the neck joint (its `eyes`).
static func figure(who: String) -> AlleyFigure:
	return SCENES[who].instantiate()
