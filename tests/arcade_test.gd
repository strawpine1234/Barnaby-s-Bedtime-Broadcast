extends SceneTree
## godot --headless --path . -s tests/arcade_test.gd
## Plays the six cabinet games with simple bots: each game must run to its end, score, and award the medals
## its goals promise, and a flawless run must earn the glitch medal.

const DT := 1.0 / 60.0

var _failures := 0
var _checks := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func _init() -> void:
	_test.call_deferred()


## Runs one cabinet from its title to the results with a bot. skill 0 is a bot that only stands there.
func run(kind: String, skill: float, seed_ := 11) -> BarnArcade:
	BarnArcade.fixed_seed = seed_
	var cab := BarnArcade.create()
	cab.start(kind)
	cab.step(DT, 0, false)
	for i in 30:
		cab.step(DT, 0, false)
	cab.step(DT, 0, true) # Space starts it.
	cab.step(DT, 0, false)
	var tick := 0
	while cab.phase != "result" and tick < 60 * 400:
		tick += 1
		var input := ArcadeBots.bot(cab, kind, skill, tick)
		cab.step(DT, input[0], input[1], input[2])
	return cab


func _test() -> void:
	for kind: String in ["star", "cactus", "pins", "truck", "gold", "comet"]:
		var idle := run(kind, 0.0)
		check(idle.phase == "result" or kind == "pins", "%s: standing still ends in a result" % kind)
		check(idle.medal == "" or kind == "pins", "%s: doing nothing earns no medal (%d)" % [kind, idle.score])
		var good := run(kind, 1.0)
		var g := good.game
		print("%s: skill 1 -> score %d, medal '%s', time %.1f" % [kind, good.score, good.medal, g.time])
		if kind == "cactus":
			check(g.ufo_hit, "Cactus Hop: the UFO can be jumped into")
			print("   hearts %d hits %d coins %d missed %d dist %d" % [g.hearts, g.hits, g.coins, g.coins_missed, g.meters()])
		if kind == "truck":
			print("   hull %d crates %d missed %d dist %d" % [g.hull, g.crates, g.crates_missed, g.dist])
		if kind == "star":
			print("   lives %d ufos %d wave %d" % [g.lives, g.ufos_hit, g.wave])
		print("   idle: %d (%s)" % [idle.score, idle.medal])
	# Medals: each goal earns its tier, one point short earns the tier below.
	var games := {"star": ArcadeStar.new(), "cactus": ArcadeHop.new(), "pins": ArcadePins.new(), "truck": ArcadeTruck.new(), "gold": ArcadeGold.new(), "comet": ArcadeComet.new()}
	for kind: String in games:
		var g: ArcadeGame = games[kind]
		var goals := g.goals()
		g.over = true
		var want := ["", "bronze", "silver", "gold"]
		for i in 3:
			g.score = goals[i] - 1
			check(g.medal() == want[i], "%s: %d is %s" % [kind, g.score, want[i] if want[i] != "" else "no medal"])
			g.score = goals[i]
			check(g.medal() == want[i + 1], "%s: %d is %s" % [kind, g.score, want[i + 1]])
		check(goals[0] < goals[1] and goals[1] < goals[2], "%s: the goals climb" % kind)
	# The secret fourth tier needs everything perfect, and only that.
	var star: ArcadeStar = games["star"]
	star.over = true
	star.cleared = true
	star.lives = 3
	star.ufos_hit = 5
	star.score = 4300
	check(star.medal() == "glitch", "Star Ranch: a flawless run is glitch")
	star.lives = 2
	check(star.medal() == "gold", "Star Ranch: losing a life is only gold")
	var hop: ArcadeHop = games["cactus"]
	hop.finished = true
	hop.hits = 0
	hop.coins_missed = 0
	hop.score = 4300
	check(hop.medal() == "gold", "Cactus Hop: a flawless run that never met the UFO is only gold")
	hop.ufo_hit = true
	check(hop.medal() == "glitch", "Cactus Hop: a flawless run that jumps into the UFO is glitch")
	hop.coins_missed = 1
	check(hop.medal() != "glitch", "Cactus Hop: a missed coin is not")
	var truck: ArcadeTruck = games["truck"]
	truck.finished = true
	truck.crashes = 0
	truck.crates_missed = 0
	truck.score = 9000
	check(truck.medal() == "glitch", "Moon Trucker: a flawless run is glitch")
	truck.crates_missed = 1
	check(truck.medal() == "gold", "Moon Trucker: a missed crate is only gold")
	var gold: ArcadeGold = games["gold"]
	gold.finished = true
	gold.misses = 0
	gold.score = 3000
	check(gold.medal() == "glitch", "Gold Rush: a flawless run is glitch")
	gold.misses = 1
	check(gold.medal() == "gold", "Gold Rush: a wasted throw is only gold")
	var comet: ArcadeComet = games["comet"]
	comet.finished = true
	comet.hits = 0
	comet.crystals_missed = 0
	comet.score = 9000
	check(comet.medal() == "glitch", "Comet Chase: a flawless run is glitch")
	comet.hits = 1
	check(comet.medal() == "gold", "Comet Chase: a hit is only gold")
	# The cabinet: title, play, results, and playing again.
	BarnArcade.fixed_seed = 11
	var cab := BarnArcade.create()
	var passes := [0]
	cab.passed.connect(func() -> void: passes[0] += 1)
	cab.start("pins")
	check(cab.phase == "title", "a cabinet opens on its title screen")
	for i in 30:
		cab.step(DT, 0, false)
	cab.step(DT, 0, true)
	check(cab.phase == "play", "Space starts the game")
	cab.step(DT, 0, false)
	cab.game.over = true
	cab.game.score = 270
	cab.step(DT, 0, false)
	check(cab.phase == "result" and cab.medal == "glitch" and cab.won and passes[0] == 1, "a perfect bowling game ends in the glitch medal, once")
	for i in 90:
		cab.step(DT, 0, false)
	cab.step(DT, 0, true)
	check(cab.phase == "play" and cab.game.score == 0, "Space plays again from nothing")
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)
