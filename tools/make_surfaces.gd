extends SceneTree
## Writes the seamless detail textures the room surfaces tile (shaders/surface.gdshader).
## godot --headless --path . -s tools/make_surfaces.gd

const OUT := "res://assets/surfaces/"


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	# Fine grain: plaster, concrete, wood grain, carpet pile. One tile is a metre.
	var fine := FastNoiseLite.new()
	fine.seed = 11
	fine.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	fine.frequency = 0.012
	fine.fractal_type = FastNoiseLite.FRACTAL_FBM
	fine.fractal_octaves = 7
	fine.fractal_gain = 0.55
	_save(fine, "fine", 1024)
	# Big soft blotches: damp, grime, stains. One tile is about eight metres.
	var blot := FastNoiseLite.new()
	blot.seed = 23
	blot.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	blot.frequency = 0.008
	blot.fractal_type = FastNoiseLite.FRACTAL_FBM
	blot.fractal_octaves = 4
	_save(blot, "blot", 512)
	# Cracks: the edges between cells.
	var cells := FastNoiseLite.new()
	cells.seed = 37
	cells.noise_type = FastNoiseLite.TYPE_CELLULAR
	cells.frequency = 0.01
	cells.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_DIV
	cells.domain_warp_enabled = true
	cells.domain_warp_amplitude = 18.0
	cells.domain_warp_frequency = 0.02
	_save(cells, "cells", 1024)
	quit(0)


func _save(noise: FastNoiseLite, name: String, size: int) -> void:
	var image := noise.get_seamless_image(size, size, false, false, 0.1, true)
	image.convert(Image.FORMAT_L8)
	image.save_png(OUT + name + ".png")
	print("wrote ", name)
