class_name AlleyLights
## The walkthrough's lighting: a shadow-casting lamp at every fitting in alley.glb (blender/barn/alley_lamps.py),
## with soft contact shadows, glow and film-like tone mapping over a dim blue fill.

## By day the lights keep this much of the strengths below: 20% less.
const DAY := 0.8
## At night every lamp is out but the one in the guard post, which keeps this much of its full strength.
const NIGHT := 0.3

## The guard post (sketch pixels, as in alley_roam.gd).
const OFFICE := Rect2(494, 412, 172, 138)
## Signs and cabinets that glow by themselves; they are switched off with the lamps.
const GLOWING := ["al_lane_masking", "al_arcade_atlas"]

## The rooms the day shifts light, in sketch pixels. Where the fittings hang decides which room each belongs to.
const ROOMS := {
	"kitchen": Rect2(321, 262, 210, 141), "maintenance": Rect2(321, 144, 210, 117), "breakroom": Rect2(531, 144, 220, 102),
	"hallway": Rect2(533, 246, 86, 155), "office": OFFICE, "lanes": Rect2(815, 60, 540, 440),
	"arcade": Rect2(112, 46, 209, 260), "ricky": Rect2(321, 46, 460, 98),
}
## Signs that glow only while their room is lit.
const GLOWING_IN := {"al_lane_masking": "lanes", "al_arcade_atlas": "arcade"}

## kind: [colour, energy, range m, half cone degrees]
const KINDS := {
	"panel": [Color(0.86, 0.9, 1.0), 2.2, 6.0, 78.0],
	"can": [Color(1.0, 0.86, 0.66), 2.5, 6.0, 57.0],
	"pendant": [Color(1.0, 0.78, 0.52), 3.2, 4.5, 62.0],
	"desk": [Color(1.0, 0.72, 0.45), 1.8, 4.5, 70.0],
	"cage": [Color(1.0, 0.65, 0.35), 0.9, 3.5, 0.0], ## Shines all round.
	"stage": [Color(1.0, 0.72, 0.62), 6.0, 7.0, 34.0],
}


## Hangs the lamps under `world` and returns them, so they can be switched off together.
static func build(world: Node3D, alley: Node3D, stage_at: Vector3) -> Node3D:
	var lamps := Node3D.new()
	lamps.name = "Lamps"
	world.add_child(lamps)
	for mi: MeshInstance3D in alley.find_children("al_lamp_*", "MeshInstance3D", true, false):
		var kind := String(mi.name).split("_")[2]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # A fitting must not shade its own light.
		var d: Array = KINDS[kind]
		var light: Light3D
		if d[3] == 0.0:
			var omni := OmniLight3D.new()
			omni.omni_range = d[2]
			light = omni
		else:
			var spot := SpotLight3D.new()
			spot.spot_range = d[2]
			spot.spot_angle = d[3]
			spot.spot_angle_attenuation = 0.7
			light = spot
		light.light_color = d[0]
		light.light_energy = d[1]
		light.set_meta("full", d[1])
		var px := Vector2(mi.global_position.x / 0.035 + 584.0, mi.global_position.z / 0.035 + 307.0)
		var goes_out := not OFFICE.has_point(px) or mi.global_position.y < 0.0 # The tunnel bulb under the post goes too.
		light.set_meta("goes_out", goes_out)
		mi.set_meta("goes_out", goes_out)
		light.shadow_enabled = true
		light.shadow_bias = 0.04
		light.shadow_blur = 1.2
		light.light_specular = 0.3
		lamps.add_child(light)
		var from := mi.global_position
		if kind == "stage":
			light.look_at_from_position(from + (stage_at - from).normalized() * 0.15, stage_at)
		else:
			light.position = from
			light.rotation_degrees.x = -90.0
	return lamps


static func environment(env: Environment) -> void:
	env.ambient_light_color = Color(0.5, 0.54, 0.78)
	env.ambient_light_energy = 0.24
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.ssao_enabled = true # Darkens the creases and where things meet the floor.
	env.ssao_radius = 0.7
	env.ssao_intensity = 3.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_hdr_threshold = 1.1


## Turns the lamps, the fill light and the shine of the fittings down for night, or back up.
## Call after environment(), which sets the fill to its full strength.
static func night(lamps: Node3D, alley: Node3D, env: Environment, on: bool, own := true) -> void:
	var keep := NIGHT if on else DAY
	for light: Light3D in lamps.get_children():
		light.light_energy = float(light.get_meta("full")) * (0.0 if on and light.get_meta("goes_out") else keep)
	if own: # The old flat light keeps its own fill as it was.
		env.ambient_light_energy *= 0.0 if on else keep # Pitch black away from the lamps.
	signs(alley, on)
	for mi: MeshInstance3D in alley.find_children("al_lamp_*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if m and m.emission_enabled:
				if not m.has_meta("full"):
					m.set_meta("full", m.emission_energy_multiplier)
				m.emission_energy_multiplier = float(m.get_meta("full")) * keep
				if mi.get_meta("goes_out", false):
					# The fittings share their material, so a dead one wears its own unlit copy.
					var dead: BaseMaterial3D = null
					if on:
						dead = m.duplicate()
						dead.emission_enabled = false
					mi.set_surface_override_material(i, dead)


static func _in_rooms(p: Vector3, rooms: Array) -> bool:
	var px := Vector2(p.x / 0.035 + 584.0, p.z / 0.035 + 307.0)
	return rooms.any(func(room: String) -> bool: return (ROOMS[room] as Rect2).has_point(px))


## A day shift with only some rooms lit (names from ROOMS): every other fitting is out, and its sign. Call after night(..., false).
static func restrict(lamps: Node3D, alley: Node3D, env: Environment, rooms: Array) -> void:
	for light: Light3D in lamps.get_children():
		if not _in_rooms(light.position, rooms):
			light.light_energy = 0.0
	env.ambient_light_energy *= 0.032 # The dark rooms are almost black.
	for mi: MeshInstance3D in alley.find_children("al_lamp_*", "MeshInstance3D", true, false):
		if _in_rooms(mi.global_position, rooms):
			continue
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if m and m.emission_enabled:
				var dead: BaseMaterial3D = m.duplicate()
				dead.emission_enabled = false
				mi.set_surface_override_material(i, dead)
	for mi: MeshInstance3D in alley.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if m and GLOWING_IN.has(m.resource_name) and not (GLOWING_IN[m.resource_name] in rooms):
				var dead: BaseMaterial3D = m.duplicate()
				dead.emission_enabled = false
				mi.set_surface_override_material(i, dead)


## Puts out the next `count` lit fittings inside one room, east to west (`ROOMS` name), and returns how many went out.
static func snuff_next(lamps: Node3D, alley: Node3D, room: String, count: int) -> int:
	var lit: Array[Light3D] = []
	for light: Light3D in lamps.get_children():
		var px := Vector2(light.position.x / 0.035 + 584.0, light.position.z / 0.035 + 307.0)
		if light.light_energy > 0.0 and (ROOMS[room] as Rect2).has_point(px):
			lit.append(light)
	lit.sort_custom(func(a: Light3D, b: Light3D) -> bool: return a.position.x > b.position.x)
	var out := lit.slice(0, count)
	for light: Light3D in out:
		light.light_energy = 0.0
		for mi: MeshInstance3D in alley.find_children("al_lamp_*", "MeshInstance3D", true, false):
			if mi.global_position.distance_to(light.position) > 0.3:
				continue
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
				if m and m.emission_enabled:
					var dead: BaseMaterial3D = m.duplicate()
					dead.emission_enabled = false
					mi.set_surface_override_material(i, dead)
	return out.size()



## Gives the glowing signs an unlit copy of their paint at night, and their own back by day.
static func signs(alley: Node3D, off: bool) -> void:
	for mi: MeshInstance3D in alley.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if m and m.resource_name in GLOWING:
				var dead: BaseMaterial3D = null
				if off:
					dead = m.duplicate()
					dead.emission_enabled = false
				mi.set_surface_override_material(i, dead)


## Enough shadow maps for every lamp, and smoothed edges.
static func quality(view: Viewport) -> void:
	view.positional_shadow_atlas_size = 8192
	for quadrant in 4:
		view.set_positional_shadow_atlas_quadrant_subdiv(quadrant, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16)
	view.msaa_3d = Viewport.MSAA_2X
