@tool
class_name AlleyPoses
## How each animatronic holds itself at each of its spots: peeking through curtains, leaning over tables,
## perched on counters and so on. Angles are degrees about the model's own axes (it faces +Z, so +x tips
## forward, +y turns, +z tips towards -X). "_l" parts are on the -X side.

## Joint angles. "root" tips the whole body about its hips (about its hind hips for Hank);
## upright legs are put back under it afterwards.
const BIPED := {
	"wave": {"root": Vector3(0, 0, 3), "arm_r": Vector3(-10, 0, 105), "fore_r": Vector3(0, 0, 65), "arm_l": Vector3(0, 0, -14), "fore_l": Vector3(-25, 0, 0)},
	"peep": {"arm_l": Vector3(-108, 0, -10), "fore_l": Vector3(-15, 0, 0), "arm_r": Vector3(-108, 0, 10), "fore_r": Vector3(-15, 0, 0)},
	"loom": {"arm_l": Vector3(0, 0, -4), "arm_r": Vector3(0, 0, 4), "thigh_l": Vector3(-46, 0, 0), "shin_l": Vector3(86, 0, 0), "foot_l": Vector3(-40, 0, 0), "thigh_r": Vector3(-46, 0, 0), "shin_r": Vector3(86, 0, 0), "foot_r": Vector3(-40, 0, 0)},
	"slit": {"root": Vector3(24, 0, 0), "arm_l": Vector3(-6, 0, -10), "fore_l": Vector3(-12, 0, 0), "arm_r": Vector3(-6, 0, 10), "fore_r": Vector3(-12, 0, 0), "thigh_l": Vector3(-30, 0, 0), "shin_l": Vector3(54, 0, 0), "foot_l": Vector3(-24, 0, 0), "thigh_r": Vector3(-30, 0, 0), "shin_r": Vector3(54, 0, 0), "foot_r": Vector3(-24, 0, 0)},
	"shy": {"root": Vector3(6, 0, -3), "neck": Vector3(10, 0, -22), "arm_l": Vector3(-35, 0, 14), "fore_l": Vector3(-55, 0, 25), "arm_r": Vector3(-35, 0, -14), "fore_r": Vector3(-55, 0, -25)},
	"crow": {"root": Vector3(-8, 0, 0), "neck": Vector3(-28, 0, 8), "jaw": Vector3(26, 0, 0), "arm_l": Vector3(18, 0, -52), "fore_l": Vector3(-30, 0, 92), "arm_r": Vector3(18, 0, 52), "fore_r": Vector3(-30, 0, -92), "thigh_r": Vector3(-62, 0, 6), "shin_r": Vector3(96, 0, 0), "foot_r": Vector3(-20, 0, 0)},
	"peek_l": {"root": Vector3(6, 0, 20), "neck": Vector3(-4, 0, 22), "arm_l": Vector3(-80, 0, -25), "fore_l": Vector3(-55, 0, 0), "arm_r": Vector3(10, 0, 8)},
	"peek_r": {"root": Vector3(6, 0, -20), "neck": Vector3(-4, 0, -22), "arm_r": Vector3(-80, 0, 25), "fore_r": Vector3(-55, 0, 0), "arm_l": Vector3(10, 0, -8)},
	"over": {"root": Vector3(28, 0, 0), "neck": Vector3(-28, 0, 10), "arm_l": Vector3(-49, 0, -14), "fore_l": Vector3(-30, 0, 0), "hand_l": Vector3(25, 0, 0), "arm_r": Vector3(-49, 0, 14), "fore_r": Vector3(-30, 0, 0), "hand_r": Vector3(25, 0, 0)},
	"grip": {"neck": Vector3(-8, 0, 10), "arm_l": Vector3(-82, 0, -12), "fore_l": Vector3(-8, 0, 0), "arm_r": Vector3(-82, 0, 12), "fore_r": Vector3(-8, 0, 0), "palms": 8.0},
	"lean_on": {"root": Vector3(8, 0, 13), "neck": Vector3(-6, 0, -26), "arm_l": Vector3(-15, 0, -48), "fore_l": Vector3(-35, 0, 0), "arm_r": Vector3(-5, 0, 6), "thigh_r": Vector3(-12, 0, 0), "shin_r": Vector3(24, 0, 0)},
	"stalk": {"root": Vector3(18, 0, 0), "neck": Vector3(-12, 0, 24), "arm_l": Vector3(-40, 0, -16), "fore_l": Vector3(-35, 0, 0), "arm_r": Vector3(14, 0, 14), "fore_r": Vector3(-45, 0, 0), "thigh_l": Vector3(-36, 0, 0), "shin_l": Vector3(26, 0, 0), "thigh_r": Vector3(22, 0, 0), "shin_r": Vector3(24, 0, 0)},
	"crouch": {"root": Vector3(26, 0, 0), "neck": Vector3(-26, 0, 18), "arm_l": Vector3(-42, 0, -12), "fore_l": Vector3(-68, 0, 0), "arm_r": Vector3(-42, 0, 12), "fore_r": Vector3(-68, 0, 0), "thigh_l": Vector3(-82, 0, -8), "shin_l": Vector3(128, 0, 0), "foot_l": Vector3(-46, 0, 0), "thigh_r": Vector3(-82, 0, 8), "shin_r": Vector3(128, 0, 0), "foot_r": Vector3(-46, 0, 0)},
	"peck": {"root": Vector3(6, 0, 0), "neck": Vector3(-8, 0, 0), "arm_l": Vector3(12, 0, -22), "fore_l": Vector3(-22, 0, 0), "arm_r": Vector3(12, 0, 22), "fore_r": Vector3(-22, 0, 0), "thigh_l": Vector3(-18, 0, -4), "shin_l": Vector3(34, 0, 0), "foot_l": Vector3(-16, 0, 0), "thigh_r": Vector3(-18, 0, 4), "shin_r": Vector3(34, 0, 0), "foot_r": Vector3(-16, 0, 0)},
	"perch": {"root": Vector3(34, 0, 0), "neck": Vector3(-36, 0, -24), "arm_l": Vector3(32, 0, -28), "fore_l": Vector3(-20, 0, 0), "arm_r": Vector3(32, 0, 28), "fore_r": Vector3(-20, 0, 0), "thigh_l": Vector3(-96, 0, -16), "shin_l": Vector3(138, 0, 0), "foot_l": Vector3(-42, 0, 0), "thigh_r": Vector3(-96, 0, 16), "shin_r": Vector3(138, 0, 0), "foot_r": Vector3(-42, 0, 0)},
	"floor": {"neck": Vector3(14, 0, 0), "arm_l": Vector3(-30, 0, -10), "fore_l": Vector3(-70, 0, 0), "arm_r": Vector3(-30, 0, 10), "fore_r": Vector3(-70, 0, 0), "thigh_l": Vector3(-84, 0, -8), "shin_l": Vector3(20, 0, 0), "foot_l": Vector3(-10, 0, 0), "thigh_r": Vector3(-84, 0, 8), "shin_r": Vector3(20, 0, 0), "foot_r": Vector3(-10, 0, 0)}, ## Slumped on the floor: the game-over screens.
	"cross": {"neck": Vector3(14, 0, 0), "arm_l": Vector3(-18, 0, -4), "fore_l": Vector3(-92, 55, 0), "arm_r": Vector3(-18, 0, 4), "fore_r": Vector3(-92, -55, 0), "thigh_l": Vector3(-84, 0, -8), "shin_l": Vector3(20, 0, 0), "foot_l": Vector3(-10, 0, 0), "thigh_r": Vector3(-84, 0, 8), "shin_r": Vector3(20, 0, 0), "foot_r": Vector3(-10, 0, 0)}, ## Sat with arms folded: Barnaby on his game-over screen.
	"sit_open": {"root": Vector3(0, 0, 16), "neck": Vector3(0, 0, 0), "jaw": Vector3(30, 0, 0), "arm_l": Vector3(2, 0, -5), "fore_l": Vector3(-6, 0, 0), "arm_r": Vector3(2, 0, 5), "fore_r": Vector3(-6, 0, 0), "thigh_l": Vector3(-84, 0, -8), "shin_l": Vector3(20, 0, 0), "foot_l": Vector3(-10, 0, 0), "thigh_r": Vector3(-84, 0, 8), "shin_r": Vector3(20, 0, 0), "foot_r": Vector3(-10, 0, 0)}, ## Sat, arms at her sides, mouth open: Sally on her game-over screen.
	"proud": {"root": Vector3(-9, 0, 0), "neck": Vector3(0, 0, 0), "arm_l": Vector3(-6, 0, -20), "fore_l": Vector3(-75, 62, 0), "arm_r": Vector3(-6, 0, 20), "fore_r": Vector3(-75, -62, 0), "thigh_l": Vector3(0, 0, -3), "thigh_r": Vector3(0, 0, 3)}, ## Stood chest out, hands on his sides: Ricky on his game-over screen.
	"reach": {"root": Vector3(14, -8, 0), "neck": Vector3(-6, 8, -18), "jaw": Vector3(14, 0, 0), "arm_r": Vector3(-86, 0, 6), "fore_r": Vector3(-8, 0, 0), "hand_r": Vector3(-20, 0, 0), "arm_l": Vector3(16, 0, -8)},
}
const HOUND := {
	"lie": {"neck": Vector3(6, 14, 16), "fup_l": Vector3(-82, 0, 0), "ffore_l": Vector3(-6, 0, 0), "fup_r": Vector3(-82, 0, 0), "ffore_r": Vector3(-6, 0, 0), "hup_l": Vector3(-74, 0, -10), "hshin_l": Vector3(138, 0, 0), "hfoot_l": Vector3(-132, 0, 0), "hup_r": Vector3(-74, 0, 10), "hshin_r": Vector3(138, 0, 0), "hfoot_r": Vector3(-132, 0, 0), "tail": Vector3(-30, 40, 0)},
	"peek": {"root": Vector3(6, 0, 0), "neck": Vector3(-10, 0, 28), "jaw": Vector3(10, 0, 0), "fup_l": Vector3(-24, 0, 0), "ffore_l": Vector3(-30, 0, 0), "tail": Vector3(20, 0, 0)},
	"sit": {"root": Vector3(-30, 0, 0), "neck": Vector3(20, 0, -22), "hup_l": Vector3(-50, 0, -8), "hshin_l": Vector3(112, 0, 0), "hfoot_l": Vector3(-90, 0, 0), "hup_r": Vector3(-50, 0, 8), "hshin_r": Vector3(112, 0, 0), "hfoot_r": Vector3(-90, 0, 0), "tail": Vector3(40, 20, 0)},
	"rear": {"root": Vector3(-46, 0, 0), "neck": Vector3(34, 34, 14), "jaw": Vector3(12, 0, 0), "fup_l": Vector3(-34, 0, 0), "ffore_l": Vector3(-24, 0, 0), "fup_r": Vector3(-48, 0, 0), "ffore_r": Vector3(-8, 0, 0), "tail": Vector3(30, 0, 0)},
	"paws_up": {"root": Vector3(-55, 0, 0), "neck": Vector3(34, 0, 14), "jaw": Vector3(12, 0, 0), "fup_l": Vector3(-108, 0, 0), "ffore_l": Vector3(60, 0, 0), "fup_r": Vector3(-92, 0, 0), "ffore_r": Vector3(44, 0, 0), "tail": Vector3(30, 0, 0)},
	"crawl": {"neck": Vector3(-34, 0, 18), "jaw": Vector3(20, 0, 0), "fup_l": Vector3(-52, 0, 0), "ffore_l": Vector3(-10, 0, 0), "fup_r": Vector3(22, 0, 0), "ffore_r": Vector3(-56, 0, 0), "hup_l": Vector3(-30, 0, 0), "hshin_l": Vector3(56, 0, 0), "hfoot_l": Vector3(-30, 0, 0), "hup_r": Vector3(-30, 0, 0), "hshin_r": Vector3(56, 0, 0), "hfoot_r": Vector3(-30, 0, 0)},
}

## Spot -> [pose, metres from the spot (x east, z south), height it rests on (null: the spot's floor),
## camera its body faces, degrees turned away from that camera]. "S/STAGE" is Sally's own place on the stage.
## At "DOOR" Barnaby stoops so his eyes meet the slit once the drop door is down.
## At "S6" Sally peeks out from the right of the curtain at the far end of the hallway.
## Whatever the body does, the head stares into the camera that watches the spot (BarnConfig.SPOT_CAM).
const SPOTS := {
	"STAGE": ["wave", Vector2.ZERO, null, "", -90.0], "S/STAGE": ["shy", Vector2.ZERO, null, "", -45.0],
	"DOOR": ["slit", Vector2.ZERO, null, "", 0.0],
	"PERCH": ["crow", Vector2(0.0, -0.15), null, "2", 0.0], "KENNEL": ["lie", Vector2(0.0, -0.05), 0.13, "11", 0.0],
	"B1": ["lean_on", Vector2(0.15, 0.33), null, "3", 0.0], "B2": ["stalk", Vector2.ZERO, null, "4", 0.0],
	"B3": ["loom", Vector2(-0.905, 3.955), null, "8", 0.0], "B4": ["over", Vector2(-0.45, -1.0), null, "", -78.0],
	"B5": ["stalk", Vector2.ZERO, null, "12", 0.0],
	"S1": ["crouch", Vector2.ZERO, null, "3", 0.0], "S2": ["peek_r", Vector2(0.55, -0.1), null, "1", 0.0],
	"S3": ["crouch", Vector2(0.85, -0.55), null, "9", 0.0], "S4": ["grip", Vector2(-1.85, -0.65), null, "", 0.0],
	"S5": ["reach", Vector2.ZERO, null, "12", 0.0], "S6": ["peek_l", Vector2(0.0, -3.5), null, "", 0.0],
	"R1": ["peek_l", Vector2(1.3, 0.81), null, "1", 0.0], "R2": ["peep", Vector2(-0.03, 0.0), null, "", 90.0],
	"R3": ["peck", Vector2.ZERO, null, "", 90.0],
	"H1": ["peek", Vector2(1.4, 0.0), null, "10", 0.0], "H2": ["sit", Vector2.ZERO, null, "11", 0.0],
	"H3": ["paws_up", Vector2(-0.34, -0.55), null, "", -60.0], "H4": ["crawl", Vector2.ZERO, null, "14", 0.0],
}


## Bends a figure from AlleyCast. Its lowest point is then still to be set on whatever it rests on.
static func apply(body: Node3D, who: String, pose: String) -> void:
	var hound := who == "H"
	var angles: Dictionary = (HOUND if hound else BIPED)[pose]
	for part: String in angles:
		if part != "root" and part != "palms":
			var joint: Node3D = body.find_child("j_" + part, true, false)
			joint.basis = _turn(angles[part])
	if angles.has("root"):
		_tip(body, who, angles["root"])
	if angles.has("palms"):
		flatten_hands(body, angles["palms"])


static func _tip(body: Node3D, who: String, lean: Vector3) -> void:
	var hound := who == "H"
	var root: Node3D = body.find_child("j_root", true, false)
	var tip := _turn(lean)
	var hip := Vector3(0, 0.52, -0.3) if hound else Vector3(0, 0.75 if who == "B" else 0.5, 0)
	root.transform = Transform3D(tip, hip - tip * hip)
	for leg: String in (["hup_l", "hup_r"] if hound else ["thigh_l", "thigh_r"]):
		var joint: Node3D = body.find_child("j_" + leg, true, false)
		joint.basis = tip.inverse() * joint.basis


## Turns a posed figure's head so it stares into the lens at `point`, keeping the pose's head tilt. If the neck
## would have to twist past NECK_TURN the body comes round by the rest. The figure must be in the tree.
const NECK_TURN := 75.0 ## Degrees either side.
const NECK_REACH := {"peep": 100.0, "paws_up": 105.0} ## Poses that stay squared up to a counter, so the head goes further.
const NECK_LIFT := 55.0 ## Degrees up or down.


static func stare(body: Node3D, who: String, pose: String, point: Vector3) -> void:
	var angles: Dictionary = (HOUND if who == "H" else BIPED)[pose]
	var tilt := deg_to_rad((angles.get("neck", Vector3.ZERO) as Vector3).z)
	var neck: Node3D = body.find_child("j_neck", true, false)
	var eyes: Node3D = (body as AlleyFigure).eyes
	var reach := deg_to_rad(NECK_REACH.get(pose, NECK_TURN))
	for pass_no in 4: # The eyes move as the neck turns, so aim again from where they end up.
		var face := Vector3.ZERO
		for dot: Node3D in eyes.get_children():
			face += dot.global_position / eyes.get_child_count()
		var want := (point - face).normalized()
		if pass_no == 0:
			var flat := body.global_basis.inverse() * want
			var turn := atan2(flat.x, flat.z)
			body.rotate_y(turn - clampf(turn, -reach, reach))
		var lift := clampf(asin(want.y), -deg_to_rad(NECK_LIFT), deg_to_rad(NECK_LIFT))
		var level := Vector2(want.x, want.z).normalized() * cos(lift)
		want = Vector3(level.x, sin(lift), level.y)
		var dir := (neck.get_parent_node_3d().global_basis.inverse() * want).normalized()
		neck.basis = Basis(dir, tilt) * Basis.looking_at(-dir) # The face is the neck's +Z.


## Lays both hands palm down, fingers forward, each turned out by `out` degrees. At rest a hand hangs with its
## fingers down and its palm towards the body.
static func flatten_hands(body: Node3D, out: float) -> void:
	for side: float in [-1.0, 1.0]:
		var hand: Node3D = body.find_child("j_hand_l" if side < 0.0 else "j_hand_r", true, false)
		var fingers := Vector3.BACK.rotated(Vector3.UP, side * deg_to_rad(out)) # BACK is +Z, the way it faces.
		var want := Basis(fingers, Vector3.DOWN, fingers.cross(Vector3.DOWN))
		var palm := Vector3(-side, 0, 0)
		var rest := Basis(Vector3.DOWN, palm, Vector3.DOWN.cross(palm))
		var above := Basis.IDENTITY
		var node := hand.get_parent_node_3d()
		while node != body:
			above = node.basis * above
			node = node.get_parent_node_3d()
		hand.basis = above.inverse() * want * rest.inverse()


## The lowest point of the posed figure, measured in the space its parent is in.
static func lowest(body: Node3D) -> float:
	var low := INF
	for mi: MeshInstance3D in body.find_children("m_*", "MeshInstance3D", true, false):
		var to_body := Transform3D.IDENTITY
		var node: Node3D = mi
		while node != body.get_parent():
			to_body = node.transform * to_body
			node = node.get_parent()
		if (to_body * mi.mesh.get_aabb()).position.y >= low:
			continue
		for i in mi.mesh.get_surface_count():
			for v: Vector3 in mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				low = minf(low, (to_body * v).y)
	return low


static func _turn(deg: Vector3) -> Basis:
	return Basis.from_euler(Vector3(deg_to_rad(deg.x), deg_to_rad(deg.y), deg_to_rad(deg.z)))
