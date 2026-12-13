extends SceneTree
## Rebuilds scenes/barn/cast/<name>.tscn for the five animatronics:
##   godot --headless --path . -s tools/make_cast_scenes.gd
## Each is a small text scene INHERITED from assets/alley/cast/<name>.glb (the Blender export): it links to the model
## instead of copying it. The four characters add the AlleyFigure script, the size they stand at and, under the neck
## joint, an Eyes node with one dot per eye from assets/alley/cast/eyes.json.
## Run it again whenever the glb files or eyes.json are re-exported from Blender (blender/barn/alley_cast.py).
## Hand edits to these scenes (a changed size, a prop added) are overwritten, so make them here.

const SIZE := {"barnaby": 1.35, "sally": 1.3, "ricky": 1.2, "hank": 1.0} ## Keep equal to AlleyCast.SIZE (the tests check).
const LETTER := {"barnaby": "B", "sally": "S", "ricky": "R", "hank": "H"}
const NECK := "j_root/j_neck" ## Where the neck joint is under each model's root.


func _init() -> void:
	var eyes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/alley/cast/eyes.json"))
	for key: String in ["barnaby", "sally", "ricky", "hank", "moth"]:
		var model: Node = (load("res://assets/alley/cast/%s.glb" % key) as PackedScene).instantiate()
		var root_name: String = model.name
		var neck: Node = model.get_node_or_null(NECK)
		if SIZE.has(key) and neck == null:
			push_error("%s has no %s: the neck moved in the model" % [key, NECK])
			continue
		var text: String = "[gd_scene format=3]\n\n"
		text += "[ext_resource type=\"PackedScene\" path=\"res://assets/alley/cast/%s.glb\" id=\"1_model\"]\n" % key
		if SIZE.has(key):
			text += "[ext_resource type=\"Script\" path=\"res://scripts/alley/alley_figure.gd\" id=\"2_figure\"]\n"
			text += "[ext_resource type=\"Mesh\" path=\"res://scenes/barn/cast/eye_dot.tres\" id=\"3_dot\"]\n"
		text += "\n[node name=\"%s\" instance=ExtResource(\"1_model\")]\n" % root_name
		if SIZE.has(key):
			text += "script = ExtResource(\"2_figure\")\n"
			text += "scale = %s\n" % var_to_str(Vector3.ONE * SIZE[key])
			text += "who = \"%s\"\n\n" % LETTER[key]
			text += "[node name=\"Eyes\" type=\"Node3D\" parent=\"%s\"]\n" % NECK
			text += "unique_name_in_owner = true\nvisible = false\n"
			var number: int = 1
			for e: Dictionary in eyes[key]["eyes"]:
				var ahead: Vector3 = Vector3(e["ahead"][0], e["ahead"][1], e["ahead"][2])
				var at: Vector3 = Vector3(e["at"][0], e["at"][1], e["at"][2])
				var placed: Transform3D = Transform3D(Basis.looking_at(-ahead), at) # Its +Z is the way the eye looks.
				text += "\n[node name=\"Eye%d\" type=\"MeshInstance3D\" parent=\"%s/Eyes\"]\n" % [number, NECK]
				text += "transform = %s\n" % var_to_str(placed)
				text += "extra_cull_margin = 0.5\ncast_shadow = 0\nmesh = ExtResource(\"3_dot\")\n"
				number += 1
		var path: String = "res://scenes/barn/cast/%s.tscn" % key
		var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
		file.store_string(text)
		file.close()
		print(key, ": wrote ", path, " (", text.length(), " bytes)")
		model.free()
	quit()
