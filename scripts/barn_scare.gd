class_name BarnScare
extends RefCounted
## The attack at the end of a lost night. The animatronic comes up at you from the floor, swings once and shoves its
## face into yours, mouth wide. Hank comes from your right and goes for your throat; Ricky comes from your left, takes
## you by the shoulders, rears back and drives its beak into your neck. It is over in about a second, like the scares
## it takes after.
## Everything is placed by its face, so however wildly it thrashes, the face stays in yours.

const BEAT := 0.34 ## Seconds the one swing takes, between arriving and the last shove.
const RUSH := 0.18 ## Seconds it takes to get from out of sight into your face.
const FINAL := 0.52 ## The last lunge starts here, right into the lens.
const FOV := 70.0
const WIND := 0.42 ## Hank has drawn its head back,
const BITE := 0.62 ## and its jaws shut under your chin.
## Each eyeball that can see, in the neck joint's own space: [x, y, z, radius]. Hank's other eye is blind.
const EYEBALLS := {
	"barnaby": [[-0.0593, 0.1687, 0.1197, 0.0283], [0.0593, 0.1687, 0.1197, 0.0283]],
	"sally": [[-0.0505, 0.1374, 0.0868, 0.024], [0.0495, 0.1374, 0.0868, 0.024]],
	"ricky": [[-0.046, 0.0959, 0.0731, 0.0228], [0.046, 0.0959, 0.0731, 0.0228]],
	"hank": [[0.0622, 0.1017, 0.1338, 0.0215]],
}
const RUN := 0.85 ## Sally sprints up the hallway for this long,
const LEAP := 0.32 ## then is in the air for this long, and the picture is gone as she lands on you.
const HOLD := 0.42 ## Ricky has you by the shoulders,
const REAR := 0.74 ## has drawn its head right back,
const PECK := 0.86 ## and its beak is in your neck.
const GAZE_TURN := 40.0 ## Degrees an eye can turn from where it was made to look.
const COCK := 0.28 ## Barnaby has his right fist drawn right back,
const LAND := 0.38 ## and it lands: a right hook to the side of your head.
const KNOCK_SEC := 0.9 ## How long you reel from it, and the picture goes dark over the last part.
const ARM_SWING := 0.55 ## How much of the way from "a" to "b" the arms really travel.

## "pose" is what its legs and tail hold, "neck" how far the head tips down to face you from it. "near" is metres from the lens to its eyes for a model of size 1.
## "a" and "b" are joint angles in degrees that it is thrown between, beat by beat. "whip" is how far the head
## is flung about each axis, "roll" how far the whole body lurches over. "from" is where it comes from, in metres
## right and up of where it ends up, and "lean" how far it is tipped over (degrees, anticlockwise) as it comes.
const ATTACKS := {
	"barnaby": {"punch": true, "from": Vector2(0, -1.35), "pose": "reach", "near": 0.47, "roll": 18.0, "neck": -30.0, "whip": Vector3(24, 30, 30),
		"a": {"arm_l": Vector3(-128, 0, -42), "fore_l": Vector3(-35, 0, 10), "arm_r": Vector3(-62, 0, 58), "fore_r": Vector3(-75, 0, 0)},
		"b": {"arm_l": Vector3(-62, 0, -58), "fore_l": Vector3(-75, 0, 0), "arm_r": Vector3(-128, 0, 42), "fore_r": Vector3(-35, 0, -10)}},
	"sally": {"run": true, "from": Vector2(0, -1.3), "pose": "reach", "near": 0.45, "roll": 26.0, "neck": -22.0, "whip": Vector3(18, 35, 52),
		"a": {"arm_l": Vector3(-140, 0, -30), "fore_l": Vector3(-20, 0, 0), "arm_r": Vector3(-45, 0, 40), "fore_r": Vector3(-100, 0, 0)},
		"b": {"arm_l": Vector3(-45, 0, -40), "fore_l": Vector3(-100, 0, 0), "arm_r": Vector3(-140, 0, 30), "fore_r": Vector3(-20, 0, 0)}},
	"ricky": {"grab": true, "from": Vector2(-1.8, -0.1), "lean": -55.0, "pose": "crow", "near": 0.46},
	"hank": {"bite": true, "from": Vector2(1.9, -0.1), "lean": 55.0, "pose": "rear", "near": 0.56, "roll": 24.0, "neck": 40.0, "whip": Vector3(22, 55, 34),
		"a": {"fup_l": Vector3(30, 0, -16), "ffore_l": Vector3(-20, 0, 0), "fup_r": Vector3(30, 0, 16), "ffore_r": Vector3(-20, 0, 0)}, # Forelegs down and back: it comes with its teeth.
		"b": {"fup_l": Vector3(30, 0, -16), "ffore_l": Vector3(-20, 0, 0), "fup_r": Vector3(30, 0, 16), "ffore_r": Vector3(-20, 0, 0)}},
}


## Where everything is `time` seconds into `who`'s attack, with `head` the lens as it was at the start.
## Moves the body; returns {"look": camera jolt in radians, "fov": degrees, "light": 0..2 of normal, "red": 0..1}.
static func frame(body: Node3D, who: String, time: float, head: Transform3D) -> Dictionary:
	var attack: Dictionary = ATTACKS[who]
	if attack.has("run"):
		return _charge(body, time, head)
	if attack.has("grab"):
		return _peck(body, who, time, head)
	if attack.has("punch"):
		return _hook(body, time, head)
	var letter: String = BarnView.LETTER[who]
	var near: float = attack["near"] * AlleyCast.SIZE[letter] # A bigger head stops further off.
	var beat := 0
	var into := 0.0
	if time >= RUSH:
		beat = 1 + int((minf(time, FINAL) - RUSH) / BEAT)
		into = (time - RUSH - (beat - 1) * BEAT) / BEAT
	if time >= FINAL:
		beat = 99
		into = (time - FINAL) / BEAT
	# One heavy swing that takes most of the beat: gathering speed, then easing into place.
	var snap := smoothstep(0.0, 0.85, into)
	var was := _key(attack, beat - 1 if beat != 99 else 1, near)
	var now := _key(attack, beat, near)
	var tremble := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5)

	var biting: bool = attack.has("bite") and time >= RUSH
	var worry := 0.0 # Once its jaws have you, it shakes its head like a dog with a toy.
	if biting:
		var strike := time >= WIND
		was = _bite(attack, 1 if strike else 0, near)
		now = _bite(attack, 2 if strike else 1, near)
		snap = smoothstep(WIND, BITE, time) if strike else smoothstep(RUSH, WIND, time)
		worry = smoothstep(BITE, BITE + 0.1, time) * sin((time - BITE) * 24.0)
	var dist: float = lerpf(was["dist"], now["dist"], snap)
	var side: Vector2 = (was["side"] as Vector2).lerp(now["side"], snap)
	var lean := 0.0
	if time < RUSH: # Into view, a touch past the mark and back.
		var t := time / RUSH - 1.0
		var left := -(2.0 * t * t * t + t * t) # 1 where it starts, 0 on the mark.
		side += (attack["from"] as Vector2) * left
		lean = float(attack.get("lean", 0.0)) * clampf(left, 0.0, 1.0)
	var shake := Vector3.ZERO # Once it has you, its head shudders from side to side and it keeps coming.
	if biting:
		shake = Vector3(0, worry * 9.0, worry * 7.0)
	elif beat == 99:
		var grown := minf(into, 1.0)
		shake = Vector3(0, sin(time * 34.0) * 11.0, sin(time * 27.0) * 8.0) * grown
		dist -= near * 0.08 * minf(into / 1.6, 1.0)
	for part: String in now["joints"]:
		var joint: Node3D = body.find_child("j_" + part, true, false)
		if joint:
			var angle: Vector3 = (was["joints"][part] as Vector3).lerp(now["joints"][part], snap)
			if biting and part == "jaw" and time > BITE:
				angle.x = lerpf(angle.x, 14.0, smoothstep(BITE, BITE + 0.07, time)) # Snap.
			joint.basis = AlleyPoses._turn(angle + (shake if part == "neck" else Vector3.ZERO) + tremble * (3.0 if part == "neck" or part == "jaw" else 1.5))

	var ahead := -head.basis.z
	var lurch: Vector3 = (was["body"] as Vector3).lerp(now["body"], snap)
	side.x += worry * 0.06
	lurch.z += worry * 12.0
	body.rotation = Vector3(deg_to_rad(lurch.x), atan2(-ahead.x, -ahead.z) + deg_to_rad(lurch.y), deg_to_rad(lurch.z + lean))
	body.position = Vector3.ZERO
	var eyes: Node3D = (body as AlleyFigure).eyes
	var face := Vector3.ZERO
	for dot: Node3D in eyes.get_children():
		face += dot.global_position / eyes.get_child_count()
	body.position = head.origin + ahead * dist + head.basis.x * side.x + head.basis.y * (side.y - 0.05) \
			+ tremble * 0.008 - face
	_gaze(body, head.origin)

	# The blow of each arrival: it lands as the swing does, then dies away.
	var hit := 0.0 if time < RUSH else smoothstep(0.35, 0.6, into) * (1.0 - smoothstep(0.6, 1.1, into))
	var odd := beat % 2 == 1
	var kick: Vector3 = Vector3(_rand(beat, 20), _rand(beat, 21), _rand(beat, 22)) * hit
	var look := Vector3(deg_to_rad(kick.x * 3.0 + tremble.x * 0.4), deg_to_rad(kick.y * 3.0 + tremble.y * 0.4),
			deg_to_rad(kick.z * 7.0 + tremble.z * 0.3))
	var light := 1.6 if time < RUSH else lerpf(1.0, 1.8, hit)
	if biting: # Your view tips down to it and is dragged about.
		var down := smoothstep(WIND, BITE, time)
		hit = down * (1.0 - smoothstep(BITE + 0.1, BITE + 0.35, time))
		look = Vector3(deg_to_rad(-4.0 * down + tremble.x), deg_to_rad(worry * 2.0), deg_to_rad(worry * 7.0))
		return {"look": look, "fov": FOV - 10.0 * hit, "light": lerpf(1.0, 1.8, hit), "red": hit}
	return {"look": look, "fov": FOV - 10.0 * hit * (1.0 if odd or beat == 99 else 0.35), "light": light,
			"red": hit if beat == 3 or beat == 99 else 0.0}


## Cuts each iris and pupil out of the head, so that they can turn on their eyeballs. Call once, on a new figure.
static func free_eyes(body: Node3D, who: String) -> void:
	var head: MeshInstance3D = body.find_child("m_neck", true, false)
	var old: Mesh = head.mesh
	var rest := ArrayMesh.new() # The head without them.
	var eyes: Array = [] # [mesh of what moves, the middle of its eyeball, sum of its points, how many, reach]
	for e: Array in EYEBALLS[who]:
		eyes.append([ArrayMesh.new(), Vector3(e[0], e[1], e[2]), Vector3.ZERO, 0, e[3] * 1.3])
	for i in old.get_surface_count():
		var paint := old.surface_get_material(i)
		var arrays := old.surface_get_arrays(i)
		if ["iris", "pupil", "glint"].any(func(part: String) -> bool: return paint.resource_name.contains(part)):
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var left := PackedInt32Array()
			var taken: Array = eyes.map(func(_e: Array) -> PackedInt32Array: return PackedInt32Array())
			for t in range(0, order.size(), 3):
				var corners := order.slice(t, t + 3)
				var to := -1
				for n in eyes.size(): # The same paint is used elsewhere on the head, so only what is on a ball.
					var middle: Vector3 = eyes[n][1]
					var reach: float = eyes[n][4]
					if points[corners[0]].distance_to(middle) < reach and points[corners[1]].distance_to(middle) < reach \
							and points[corners[2]].distance_to(middle) < reach:
						to = n
				if to < 0:
					left.append_array(corners)
					continue
				var chosen: PackedInt32Array = taken[to]
				chosen.append_array(corners)
				taken[to] = chosen
				for c in corners:
					eyes[to][2] += points[c]
					eyes[to][3] += 1
			for n in eyes.size():
				if taken[n].is_empty():
					continue
				var part := arrays.duplicate()
				part[Mesh.ARRAY_INDEX] = taken[n]
				var moving: ArrayMesh = eyes[n][0]
				moving.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, part)
				moving.surface_set_material(moving.get_surface_count() - 1, paint)
			if left.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = left
		rest.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		rest.surface_set_material(rest.get_surface_count() - 1, paint)
	head.mesh = rest
	var pivots := []
	for eye: Array in eyes:
		var middle: Vector3 = eye[1]
		var pivot := Node3D.new()
		pivot.position = middle
		head.add_child(pivot)
		var moving := MeshInstance3D.new()
		moving.mesh = eye[0]
		moving.position = -middle
		pivot.add_child(moving)
		pivots.append([pivot, ((eye[2] as Vector3) / maxi(eye[3], 1) - middle).normalized()])
	body.set_meta("gaze", pivots)


## Turns the eyes on `point`, as far as they will go.
static func _gaze(body: Node3D, point: Vector3) -> void:
	for eye: Array in body.get_meta("gaze", []):
		var pivot: Node3D = eye[0]
		var rest: Vector3 = eye[1]
		var space: Node3D = pivot.get_parent()
		var want := (space.global_transform.affine_inverse() * point - pivot.position).normalized()
		var axis := rest.cross(want)
		pivot.basis = Basis.IDENTITY if axis.length() < 0.0001 \
				else Basis(axis.normalized(), minf(rest.angle_to(want), deg_to_rad(GAZE_TURN)))


## Barnaby's own: he steps up to you, hauls his right fist back, and swings it round into the side of your head.
## His right is on your left, so the blow comes from there and snaps your view round to the right.
static func _hook(body: Node3D, time: float, head: Transform3D) -> Dictionary:
	var near: float = 0.6 * AlleyCast.SIZE["B"]
	if not body.has_meta("fists"):
		body.set_meta("fists", true)
		_fists(body)
	var cock := smoothstep(0.0, COCK, time)
	var swing := pow(smoothstep(COCK, LAND, time), 1.4)
	var hit := time - LAND
	# Joint angles for his punching arm (the model's _l side, on your left), his guard, and his body.
	var ready := {"arm_l": Vector3(-70, -40, -50), "fore_l": Vector3(-60, 60, 0), "arm_r": Vector3(-90, 0, -20),
			"fore_r": Vector3(-20, 0, 0), "neck": Vector3(-6, 0, 0)}
	var thrown := {"arm_l": Vector3(-160, 80, -20), "fore_l": Vector3(-20, -90, 0), "arm_r": Vector3(-90, 0, -20),
			"fore_r": Vector3(-20, 0, 0), "neck": Vector3(-6, 0, 0)}
	var rest := {"arm_l": Vector3(-8, 0, -12), "fore_l": Vector3(-30, 0, 0), "arm_r": Vector3(-8, 0, 12),
			"fore_r": Vector3(-30, 0, 0), "neck": Vector3(-6, 0, 0)}
	for part: String in ready:
		var joint: Node3D = body.find_child("j_" + part, true, false)
		if joint:
			var angle: Vector3 = (rest[part] as Vector3).lerp(ready[part], cock).lerp(thrown[part], swing)
			joint.basis = AlleyPoses._turn(angle)
	for leg: String in ["thigh_l", "thigh_r", "shin_l", "shin_r", "foot_l", "foot_r"]:
		var joint: Node3D = body.find_child("j_" + leg, true, false)
		if joint:
			joint.basis = Basis.IDENTITY
	var ahead := -head.basis.z
	var twist := lerpf(-34.0, 32.0, swing) * cock # Shoulders wound back, then thrown through.
	var dist := near * 1.5 + near * 0.15 * cock - near * 0.95 * swing # He is simply there, rocks back, and steps into it.
	body.rotation = Vector3(deg_to_rad(-6.0 * cock), atan2(-ahead.x, -ahead.z) + deg_to_rad(twist), 0)
	body.position = Vector3.ZERO
	var eyes: Node3D = (body as AlleyFigure).eyes
	var face := Vector3.ZERO
	for dot: Node3D in eyes.get_children():
		face += dot.global_position / eyes.get_child_count()
	body.position = head.origin + ahead * dist + head.basis.y * -0.05 - face
	_gaze(body, head.origin)
	# The blow: your view is thrown round to the right, shakes, and the picture goes dark.
	var jolt := 0.0
	var red := 0.0
	var black := 0.0
	var snow := false
	var look := Vector3.ZERO
	var fov := FOV
	if hit >= 0.0:
		var into := hit / KNOCK_SEC
		jolt = exp(-into * 3.2)
		look = Vector3(deg_to_rad(10.0 * jolt), deg_to_rad(-48.0 * jolt - 6.0 * sin(hit * 14.0) * jolt), deg_to_rad(16.0 * jolt))
		fov = FOV - 22.0 * jolt
		red = jolt
		black = smoothstep(0.7, 1.0, into)
		snow = true
	return {"look": look, "fov": fov, "light": lerpf(0.6, 1.3, cock), "red": red, "black": black, "static": snow}


## Closes each of his own hands into a fist: the digits' segments are bent at their joints, bent copies of the
## hand's own pieces, so the fist keeps the glove's real look.
const KNUCKLES := [-0.108, -0.147, -0.173] ## Heights of the three finger joints on the open hand.
const CURL := [88.0, 92.0, 60.0] ## How far each joint folds, degrees.

static func _fists(body: Node3D) -> void:
	for side in ["l", "r"]:
		var open := body.find_child("m_hand_" + side, true, false) as MeshInstance3D
		var fist := MeshInstance3D.new()
		fist.mesh = fist_mesh(open.mesh, 1.0 if side == "l" else -1.0)
		open.get_parent().add_child(fist)
		open.visible = false


## A copy of an open hand mesh with every finger and thumb piece folded in, `sign` for which way the palm faces.
static func fist_mesh(open: ArrayMesh, sign: float) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in open.get_surface_count():
		var arrays := open.surface_get_arrays(s)
		var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var ix: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		# Group vertices into the connected pieces they belong to (welding the duplicates at seams).
		var weld := {}
		var parent := PackedInt32Array()
		var slot := PackedInt32Array()
		slot.resize(v.size())
		for i in v.size():
			var key := Vector3i((v[i] * 10000.0).round())
			if not weld.has(key):
				weld[key] = parent.size()
				parent.append(parent.size())
			slot[i] = weld[key]
		for t in range(0, ix.size(), 3):
			for e in [1, 2]:
				var ra := _root(parent, slot[ix[t]])
				var rb := _root(parent, slot[ix[t + e]])
				if ra != rb:
					parent[ra] = rb
		var low := {} # piece root -> [lowest y sum, count]
		for i in v.size():
			var r := _root(parent, slot[i])
			var sum: Array = low.get(r, [0.0, 0.0])
			sum[0] += v[i].y
			sum[1] += 1.0
			low[r] = sum
		for i in v.size():
			var r := _root(parent, slot[i])
			var mid: float = low[r][0] / low[r][1]
			var thumb: bool = v[i].z > 0.055 and v[i].x > 0.004
			var level := 0
			var joints := KNUCKLES.map(func(y: float) -> float: return y + 0.0)
			if thumb:
				joints = [-0.09, -0.125, -0.15]
			for j in joints:
				if mid < j:
					level += 1
			var p := v[i]
			var nn := n[i]
			for k in range(level - 1, -1, -1): # innermost joint first, out to the knuckle
				var pivot := Vector3(0.004 if not thumb else 0.02, joints[k], 0.0)
				var turn := Basis(Vector3.BACK, deg_to_rad(CURL[k] * (0.8 if thumb else 1.0)) * sign)
				p = pivot + turn * (p - pivot)
				nn = turn * nn
			v[i] = p
			n[i] = nn
		arrays[Mesh.ARRAY_VERTEX] = v
		arrays[Mesh.ARRAY_NORMAL] = n
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(s, open.surface_get_material(s))
	return out


static func _root(parent: PackedInt32Array, x: int) -> int:
	while parent[x] != x:
		parent[x] = parent[parent[x]]
		x = parent[x]
	return x


## Hank's own attack: 0 as it arrives, 1 drawn back with its jaws wide, 2 in at your throat with its head on its side.
static func _bite(attack: Dictionary, step: int, near: float) -> Dictionary:
	var pose := _key(attack, 0, near)
	if step == 0:
		return pose
	var tip: float = attack["neck"]
	var struck := step == 2
	pose["dist"] = near * (0.78 if struck else 1.2)
	pose["side"] = Vector2(-0.04, -0.27 if struck else 0.03)
	pose["body"] = Vector3(8, 0, 24) if struck else Vector3(-6, 0, 0)
	pose["joints"]["neck"] = Vector3(tip - 2.0, -16, 34) if struck else Vector3(tip - 12.0, 0, -10)
	pose["joints"]["jaw"] = Vector3(58, 0, 0)
	return pose


## Sally's: a running start from far down the hallway, then she throws herself at the lens.
static func _charge(body: Node3D, time: float, head: Transform3D) -> Dictionary:
	var ahead := -head.basis.z
	var floor_y := head.origin.y - AlleyWorld.EYE
	var stride := time * TAU * 3.0
	var swing := sin(stride)
	var up := clampf((time - RUN) / LEAP, 0.0, 1.0) # How far through the leap.
	var flung := smoothstep(0.0, 0.5, up) # How far into the flying pose.
	var running := {"neck": Vector3(-22, 0, 0), "jaw": Vector3(24, 0, 0),
			"arm_l": Vector3(55.0 * swing, 0, -12), "fore_l": Vector3(-80, 0, 0),
			"arm_r": Vector3(-55.0 * swing, 0, 12), "fore_r": Vector3(-80, 0, 0),
			"thigh_l": Vector3(-58.0 * swing - 8.0, 0, 0), "shin_l": Vector3(28.0 + 60.0 * maxf(0.0, cos(stride)), 0, 0),
			"thigh_r": Vector3(58.0 * swing - 8.0, 0, 0), "shin_r": Vector3(28.0 + 60.0 * maxf(0.0, -cos(stride)), 0, 0),
			"foot_l": Vector3(-10, 0, 0), "foot_r": Vector3(-10, 0, 0)}
	var flying := {"neck": Vector3(-56, 0, 8), "jaw": Vector3(58, 0, 0),
			"arm_l": Vector3(-146, 0, -26), "fore_l": Vector3(-12, 0, 0),
			"arm_r": Vector3(-146, 0, 26), "fore_r": Vector3(-12, 0, 0),
			"thigh_l": Vector3(22, 0, -8), "shin_l": Vector3(45, 0, 0),
			"thigh_r": Vector3(44, 0, 8), "shin_r": Vector3(85, 0, 0),
			"foot_l": Vector3(20, 0, 0), "foot_r": Vector3(20, 0, 0)}
	for part: String in running:
		var joint: Node3D = body.find_child("j_" + part, true, false)
		if joint:
			joint.basis = AlleyPoses._turn((running[part] as Vector3).lerp(flying[part], flung))
	body.rotation = Vector3(deg_to_rad(lerpf(20.0, 56.0, flung)), atan2(-ahead.x, -ahead.z), 0)
	body.position = Vector3.ZERO
	var eyes: Node3D = (body as AlleyFigure).eyes
	var face := Vector3.ZERO
	for dot: Node3D in eyes.get_children():
		face += dot.global_position / eyes.get_child_count()
	# Where her face is: down the hallway and bobbing with each footfall, then an arc into the lens.
	var flat := head.origin + ahead * lerpf(7.0, 2.4, pow(clampf(time / RUN, 0.0, 1.0), 1.3))
	var from := Vector3(flat.x, floor_y + 1.45 + 0.09 * absf(cos(stride)), flat.z)
	var to := head.origin + ahead * 0.28 + head.basis.y * -0.04
	body.position = from.lerp(to, pow(up, 1.4)) + head.basis.y * sin(up * PI) * 0.3 - face
	_gaze(body, head.origin)
	var step := absf(swing) * clampf(time / RUN, 0.0, 1.0) * (1.0 - up) # The floor shakes harder as she nears.
	return {"look": Vector3(deg_to_rad(-1.3 * step), 0, deg_to_rad(0.8 * swing * (1.0 - up))),
			"fov": FOV - 9.0 * up, "light": lerpf(0.35, 1.4, clampf(time / (RUN + LEAP), 0.0, 1.0)), "red": 0.0}


## Ricky's own: in from your left, both wings clamped on your shoulders, its head hauled back, then down into your neck.
static func _peck(body: Node3D, who: String, time: float, head: Transform3D) -> Dictionary:
	var attack: Dictionary = ATTACKS[who]
	var near: float = attack["near"] * AlleyCast.SIZE[BarnView.LETTER[who]]
	var grab := smoothstep(RUSH, HOLD, time)
	var cock := smoothstep(HOLD, REAR, time)
	var slam := pow(clampf((time - REAR) / (PECK - REAR), 0.0, 1.0), 2.0) # Gathering speed all the way in.
	var stuck := smoothstep(PECK, PECK + 0.05, time)
	var worry := stuck * sin((time - PECK) * 30.0) * (1.0 - 0.5 * smoothstep(PECK, PECK + 0.3, time))
	var tremble := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5)
	var neck := Vector3(8, 0, 0).lerp(Vector3(-46, 0, -6), cock).lerp(Vector3(12, 0, 16), slam)
	var jaw := lerpf(lerpf(30.0, 52.0, cock), 14.0, slam)

	var ahead := -head.basis.z
	var side := Vector2.ZERO
	var lean := 0.0
	if time < RUSH:
		var t := time / RUSH - 1.0
		var left := -(2.0 * t * t * t + t * t)
		side = (attack["from"] as Vector2) * left
		lean = float(attack["lean"]) * clampf(left, 0.0, 1.0)
	var joint := func(part: String) -> Node3D: return body.find_child("j_" + part, true, false)
	(joint.call("jaw") as Node3D).basis = AlleyPoses._turn(Vector3(jaw, 0, 0))
	var neck_joint: Node3D = joint.call("neck")
	# Placed by its face as it looks at you, and then the head and body move from there.
	neck_joint.basis = AlleyPoses._turn(Vector3(8, 0, 0))
	body.rotation = Vector3(0, atan2(-ahead.x, -ahead.z), deg_to_rad(lean))
	body.position = Vector3.ZERO
	var eyes: Node3D = (body as AlleyFigure).eyes
	var face := Vector3.ZERO
	for dot: Node3D in eyes.get_children():
		face += dot.global_position / eyes.get_child_count()
	body.position = head.origin + ahead * near + head.basis.x * side.x + head.basis.y * (side.y - 0.05) - face
	body.rotation.x = deg_to_rad(lerpf(lerpf(0.0, -7.0, cock), 12.0, slam))
	neck_joint.basis = AlleyPoses._turn(neck + Vector3(0, worry * 7.0, worry * 6.0) + tremble * 3.0)
	# The slam takes the point of its beak to just under your chin, wherever that carries the rest of it.
	var throat := head.origin + ahead * 0.2 + head.basis.y * -0.31 + head.basis.x * (0.015 + worry * 0.012)
	body.position += (throat - neck_joint.global_transform * _beak(body)) * slam + tremble * 0.006

	for wing: Array in [["l", -1.0], ["r", 1.0]]:
		var out: float = wing[1] # -1 for the wing on your left as it faces you, which is its right.
		var arm: Node3D = joint.call("arm_" + wing[0])
		var fore: Node3D = joint.call("fore_" + wing[0])
		var hand: Node3D = joint.call("hand_" + wing[0])
		# Flung wide as it arrives.
		var open_arm := AlleyPoses._turn(Vector3(-60, 0, 70.0 * out))
		var open_fore := AlleyPoses._turn(Vector3(-40, 0, -20.0 * out))
		arm.basis = open_arm
		fore.basis = open_fore
		hand.basis = AlleyPoses._turn(Vector3(-35, 0, 0))
		var shoulder := head.origin + ahead * 0.2 - head.basis.y * 0.19 + head.basis.x * (0.26 * out)
		for pass_no in 8: # Bend the elbow, then swing the whole wing, until the hand is on the shoulder.
			for part: Node3D in [fore, arm]:
				var tip := hand.global_transform * Vector3(0, -0.08, 0)
				var from := (tip - part.global_position).normalized()
				var to := (shoulder - part.global_position).normalized()
				if from.cross(to).length() > 0.0001:
					part.global_basis = Basis(from.cross(to).normalized(), from.angle_to(to)) * part.global_basis
		arm.basis = open_arm.slerp(arm.basis.orthonormalized(), grab)
		fore.basis = open_fore.slerp(fore.basis.orthonormalized(), grab)
	_gaze(body, head.origin)

	# It jolts you as it takes hold, and again, far harder, as the beak lands.
	var seized := smoothstep(HOLD - 0.06, HOLD, time) * (1.0 - smoothstep(HOLD, HOLD + 0.2, time))
	var struck := stuck * (1.0 - smoothstep(PECK + 0.1, PECK + 0.35, time))
	var down := smoothstep(REAR, PECK, time)
	var look := Vector3(deg_to_rad(-6.0 * down + 2.5 * seized + tremble.x * (0.4 + 1.5 * seized)),
			deg_to_rad(worry * 2.5 + tremble.y * 0.5), deg_to_rad(worry * 7.0 + 4.0 * seized * sin(time * 60.0)))
	return {"look": look, "fov": FOV - 6.0 * seized - 11.0 * struck, "light": lerpf(1.15, 1.45, maxf(seized, struck)),
			"red": struck}


## The point of the beak, in the neck joint's own space: the furthest forward of anything on the head.
static func _beak(body: Node3D) -> Vector3:
	if not body.has_meta("beak"):
		var head: MeshInstance3D = body.find_child("m_neck", true, false)
		var point := Vector3.ZERO
		for i in head.mesh.get_surface_count():
			for v: Vector3 in head.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				if v.z > point.z:
					point = v
		body.set_meta("beak", head.transform * point)
	return body.get_meta("beak")


## What the attack is thrown to on one beat. The same every time, so it is choreography rather than noise.
static func _key(attack: Dictionary, beat: int, near: float) -> Dictionary:
	var odd := beat % 2 == 1 # Odd beats slam in, even ones haul back for the next.
	var flip := 1.0 if (beat / 2) % 2 == 0 else -1.0
	var whip: Vector3 = attack["whip"]
	var joints := {}
	var pose: Dictionary = attack["a" if (beat / 2) % 2 == 0 else "b"]
	var part_no := 0
	for part: String in pose:
		part_no += 1
		var middle := (attack["a"][part] as Vector3).lerp(attack["b"][part], 0.5)
		joints[part] = middle.lerp(pose[part], ARM_SWING) + Vector3(_rand(beat, part_no), 0, _rand(beat, part_no + 7)) * 8.0
	joints["neck"] = Vector3(float(attack.get("neck", 0.0)) + whip.x * (0.5 if odd else -1.0), whip.y * flip * (0.4 + 0.6 * absf(_rand(beat, 9))),
			whip.z * (-flip if odd else flip))
	joints["jaw"] = Vector3(48.0 if odd else 4.0, 0, 0)
	var dist := near * (1.0 if odd else 1.4)
	var side := Vector2(flip * (0.05 if odd else 0.17), _rand(beat, 11) * 0.07)
	var lurch := Vector3(12.0 if odd else -4.0, _rand(beat, 12) * 14.0, flip * float(attack["roll"]) * (1.0 if odd else 0.6))
	if beat == 0:
		dist = near * 0.9
		side = Vector2.ZERO
		joints["neck"].x = float(attack.get("neck", 0.0)) # Facing you as it arrives, not chin first.
	elif beat == 99: # All the way in, mouth wide, head over to one side.
		dist = near * 0.76
		side = Vector2.ZERO
		lurch = Vector3(14, 0, float(attack["roll"]))
		joints["neck"] = Vector3(float(attack.get("neck", 0.0)) - 8.0, 0, -whip.z * 0.6)
		joints["jaw"] = Vector3(55, 0, 0)
	return {"dist": dist, "side": side, "body": lurch, "joints": joints}


## A fixed number from -1 to 1 for this beat and use.
static func _rand(beat: int, use: int) -> float:
	return fposmod(sin(beat * 12.9898 + use * 78.233) * 43758.5453, 1.0) * 2.0 - 1.0
