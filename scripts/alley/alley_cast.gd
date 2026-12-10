class_name AlleyCast
## The four animatronics in the walkthrough (assets/alley/cast/*.glb and eyes.json come from blender/barn/alley_cast.py),
## and how their eyes look in the dark: solid black, with a tiny pinpoint of white in each.

const NAMES := {"B": "barnaby", "S": "sally", "R": "ricky", "H": "hank"}
const SIZE := {"B": 1.35, "S": 1.3, "R": 1.2, "H": 1.0} ## How much bigger than modelled each one stands.
const EYE_PARTS := ["sclera", "iris", "pupil", "glint", "blind"] ## Materials that make up an eyeball.
const DOT := """
shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, shadows_disabled;
uniform float radius = 0.0016;
uniform float least_pixels = 0.8; // So a far-off or camera-view dot does not vanish.

void vertex() {
	vec3 centre = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 ahead = normalize(mat3(MODELVIEW_MATRIX) * vec3(0.0, 0.0, 1.0));
	float away = max(-centre.z, 0.05);
	float pixel = 2.0 * away / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float r = dot(ahead, normalize(-centre)) > 0.1 ? max(radius, pixel * least_pixels) : 0.0;
	// Drawn a little towards the viewer so the eye it sits on does not cut it in half.
	float pull = min(r + 0.015, away * 0.5);
	vec3 corner = (centre + vec3(VERTEX.xy * 2.0 * r, 0.0)) * ((away - pull) / away);
	POSITION = PROJECTION_MATRIX * vec4(corner, 1.0);
}

void fragment() {
	if (length(UV - 0.5) > 0.5) {
		discard;
	}
	ALBEDO = vec3(2.5);
}
"""

static var _eyes := {}
static var _dot: QuadMesh
static var _black: StandardMaterial3D


## A character standing at the origin facing +Z. Its dots hang from the neck joint (meta "eyes").
static func figure(who: String) -> Node3D:
	var key: String = NAMES[who]
	if _eyes.is_empty():
		_eyes = JSON.parse_string(FileAccess.get_file_as_string("res://assets/alley/cast/eyes.json"))
		var shader := Shader.new()
		shader.code = DOT
		var paint := ShaderMaterial.new()
		paint.shader = shader
		_dot = QuadMesh.new()
		_dot.size = Vector2.ONE
		_dot.material = paint
		_black = StandardMaterial3D.new()
		_black.albedo_color = Color.BLACK
		_black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var body: Node3D = load("res://assets/alley/cast/%s.glb" % key).instantiate()
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if m and m.resource_name.contains("feather"): # Cut-out feathers, not see-through ones.
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var balls := [] # [mesh, surface] of every eyeball part.
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m and EYE_PARTS.any(func(part: String) -> bool: return m.resource_name.contains(part)):
				balls.append([mi, i])
	body.set_meta("balls", balls)
	body.scale = Vector3.ONE * SIZE[who]
	var eyes := Node3D.new()
	eyes.name = "Eyes"
	eyes.visible = false
	body.find_child("j_neck", true, false).add_child(eyes)
	body.set_meta("eyes", eyes)
	for e: Dictionary in _eyes[key]["eyes"]:
		var dot := MeshInstance3D.new()
		dot.mesh = _dot
		dot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dot.extra_cull_margin = 0.5
		var ahead := _vec(e["ahead"])
		dot.transform = Transform3D(Basis.looking_at(-ahead), _vec(e["at"])) # Its +Z is the way the eye looks.
		eyes.add_child(dot)
	return body


## The dark look on or off.
static func set_dark(body: Node3D, dark: bool) -> void:
	var eyes: Node3D = body.get_meta("eyes")
	if eyes.visible == dark:
		return
	eyes.visible = dark
	for ball: Array in body.get_meta("balls"):
		ball[0].set_surface_override_material(ball[1], _black if dark else null)


static func _vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
