@tool
class_name AlleyStop
extends Node3D
## One animatronic at one of its stops. In the scene (scenes/barn/alley_world.tscn, under Figures) it is this node with
## the character as its Body (an instance of scenes/barn/cast/<name>.tscn) and a name Tag.
## The stop's point comes from AlleySpots, its pose from AlleyPoses and the camera it stares into from
## BarnConfig.SPOT_CAM, so those tables stay the place to change them: this node places and poses its Body from them
## whenever it is ready, in the editor and in the game. In the editor that is undone as the scene is saved, so the
## file only holds which stop this is.
## The rules hide and show the whole stop (visible).
## To add a stop: add its spot to AlleySpots.SPOTS (and AlleyPoses.SPOTS), instance the character here, name it and set Spot.

@export var who := "" ## B, S, R or H: whose figure this is. Must match the character in Body.
@export var spot := "": ## A key of AlleySpots.SPOTS (or a home: STAGE, PERCH, KENNEL, DOOR).
	set(value):
		spot = value
		refresh()

## The character standing here.
var body: AlleyFigure:
	get:
		return get_node("Body")
## Its floating name (or spot) label, only shown where the walkthrough wants it.
var tag: Label3D:
	get:
		return get_node("Tag")


var _body_rest := Transform3D.IDENTITY ## Editor only: the body's own transform (its stand-size scale) before it is placed.


func _ready() -> void:
	if Engine.is_editor_hint():
		_body_rest = body.transform
	refresh()


## Stands the body at this spot in its pose, facing the camera that watches it, and writes its name tag.
func refresh() -> void:
	if not is_node_ready() or not AlleySpots.SPOTS.has(spot) or who == "":
		return
	var cameras: Node = _cameras()
	if cameras == null:
		return
	body.reset_pose()
	var floor_y: float = AlleySpots.SPOTS[spot][1]
	var home: Vector3 = AlleySpots.at(AlleySpots.point(who, spot), floor_y)
	var d: Array = AlleyPoses.SPOTS.get(who + "/" + spot, AlleyPoses.SPOTS[spot])
	var base: Vector3 = home + Vector3(d[1].x, 0, d[1].y)
	if d[2] != null:
		base.y = d[2]
	var yaw_to := 0.0
	if d[3] != "":
		var to: Vector3 = (cameras.get_node("Cam" + d[3]) as Camera3D).global_position - base
		yaw_to = atan2(to.x, to.z)
	AlleyPoses.apply(body, who, d[0])
	body.position = base
	body.rotation.y = yaw_to + deg_to_rad(d[4])
	body.position.y += base.y - AlleyPoses.lowest(body)
	var seen: Vector3 = AlleySpots.at(AlleySpots.START, AlleySpots.EYE) # At the window he looks in at the guard.
	if BarnConfig.SPOT_CAM.has(spot) and spot != "R3":
		seen = (cameras.get_node("Cam" + BarnConfig.SPOT_CAM[spot]) as Camera3D).global_position
	AlleyPoses.stare(body, who, d[0], seen)
	tag.text = spot if spot.length() == 2 else AlleyCast.NAMES[who].capitalize()
	var tall: float = 1.0 if spot == "B3" else AlleySpots.HEIGHTS[who] * AlleyCast.SIZE[who] + 0.2 # At B3 he is right under the camera.
	tag.position = Vector3(body.position.x, home.y + tall, body.position.z)


## Turns the head to look straight out the way the body faces, instead of into the camera (the day shift's stage).
func look_ahead() -> void:
	var d: Array = AlleyPoses.SPOTS.get(who + "/" + spot, AlleyPoses.SPOTS[spot])
	body.reset_pose()
	AlleyPoses.apply(body, who, d[0])
	var eyes := Vector3.ZERO
	for dot: Node3D in body.eyes.get_children():
		eyes += dot.global_position / body.eyes.get_child_count()
	AlleyPoses.stare(body, who, d[0], eyes + body.global_basis.z * 6.0)


## The Cameras node of the alley this stop is in.
func _cameras() -> Node:
	var world: Node = owner if owner != null else get_parent().get_parent()
	return world.get_node_or_null("Cameras")


func _clear() -> void:
	body.reset_pose()
	body.transform = _body_rest
	tag.text = ""
	tag.position = Vector3.ZERO


func _notification(what: int) -> void:
	if what == NOTIFICATION_EDITOR_PRE_SAVE and Engine.is_editor_hint() and is_node_ready():
		_clear() # So the pose is not saved into the scene as changes to the model,
		refresh.call_deferred() # and put back once the save is done.


func _validate_property(property: Dictionary) -> void:
	if property["name"] == "spot":
		property["hint"] = PROPERTY_HINT_ENUM_SUGGESTION
		property["hint_string"] = ",".join(PackedStringArray(AlleySpots.SPOTS.keys()))
	elif property["name"] == "who":
		property["hint"] = PROPERTY_HINT_ENUM
		property["hint_string"] = "B,S,R,H"
