extends SceneTree
## godot --headless --path . -s tests/alley_roam/hank_check.gd
## Office mode runs Hank alone: shutting the out hatch lid in time sends him home; leaving it open lets him in.


func _init() -> void:
	var failures := 0
	var roam: Node3D = load("res://tests/alley_roam/alley_roam.tscn").instantiate()
	root.add_child(roam)
	for i in 10:
		await physics_frame
	roam.set_office(true)
	var sim: BarnSim = roam.sim
	if sim == null:
		failures += 1
		print("FAIL: no sim in the office")
	# Hank climbs the tunnel on his own.
	sim.rng.seed = 7
	for i in 60 * 40:
		await physics_frame
		if sim.hank_state != "idle":
			break
	if sim.hank_state != "chewing" and sim.hank_state != "hatch":
		failures += 1
		print("FAIL: Hank never came to the tunnel: ", sim.hank_state, " at ", sim.pos["hank"])
	# At the rattle, holding the lid down sends him home.
	sim.hank_state = "hatch"
	sim.pos["hank"] = BarnConfig.TUNNEL
	sim._lid_timer = BarnConfig.LID_WINDOW_SEC
	roam.grabbed = "hatch"
	for i in 120:
		await physics_frame
	if sim.over or sim.hank_state != "idle" or sim.pos["hank"] != BarnConfig.KENNEL:
		failures += 1
		print("FAIL: the lid did not send Hank home: ", sim.hank_state, " at ", sim.pos["hank"], " over ", sim.over)
	var shown := ""
	for entry: Array in roam.fig_groups:
		if entry[0].visible:
			shown += entry[2] + " "
	if shown.strip_edges() != "KENNEL":
		failures += 1
		print("FAIL: Hank's figure is not alone at the kennel: ", shown)
	# Left open, he gets in.
	roam.grabbed = ""
	for i in 300:
		await physics_frame
	sim._send_hank_home()
	sim.hank_state = "hatch"
	sim.pos["hank"] = BarnConfig.TUNNEL
	sim._lid_timer = BarnConfig.LID_WINDOW_SEC
	for i in 200:
		await physics_frame
	if not sim.over:
		failures += 1
		print("FAIL: an open lid did not let Hank in")
	roam.set_office(false)
	if roam.sim != null:
		failures += 1
		print("FAIL: the sim outlived the office")
	print("hank check: ", failures, " failures")
	quit(failures)
