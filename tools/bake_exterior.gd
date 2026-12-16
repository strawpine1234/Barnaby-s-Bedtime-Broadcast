extends SceneTree
## Builds the exterior from scripts/alley/alley_exterior.gd and saves it as scenes/barn/alley_exterior.tscn, so every
## piece can be moved and changed in the editor. Re-run after changing the builder code (this overwrites the scene):
##   godot --path . --resolution 320x180 -s tools/bake_exterior.gd   (not --headless: the instance data of the trees is read back from the renderer)

const OUT := "res://scenes/barn/alley_exterior.tscn"


var _ext: AlleyExterior
var _frames := 0


func _initialize() -> void:
	_ext = AlleyExterior.new()
	_ext.own_environment = false
	_ext.hero_camera = false
	_ext.sky_lights = false
	root.add_child(_ext)
	_ext.name = "AlleyExterior"


## The nodes are made in _ready, which runs on the first frame.
func _process(_delta: float) -> bool:
	_frames += 1
	if _frames == 3:
		_bake(_ext)
	return false


func _bake(ext: AlleyExterior) -> void:
	_own(ext, ext)
	ext.prebuilt = true
	ext.own_environment = true
	ext.hero_camera = true
	ext.sky_lights = true
	var scene := PackedScene.new()
	var err := scene.pack(ext)
	if err != OK:
		push_error("pack failed: %d" % err)
		quit(1)
		return
	err = ResourceSaver.save(scene, OUT)
	print("baked ", OUT, " (", ext.get_child_count(), " top-level nodes), result ", err)
	quit(0 if err == OK else 1)


## Every node belongs to the scene, with a readable name (the builder's unnamed nodes are "@Type@123").
func _own(node: Node, scene_root: Node) -> void:
	for child in node.get_children():
		if str(child.name).begins_with("@"):
			child.name = child.get_class()
		child.owner = scene_root
		_own(child, scene_root)
