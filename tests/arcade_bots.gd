class_name ArcadeBots
extends RefCounted
## Simple players for the cabinet tests and pictures. Skill 0 stands there, 1 plays well.


## [side, fire, down]: what a bot of this skill holds this tick.
static func bot(cab: BarnArcade, kind: String, skill: float, tick: int) -> Array:
	match kind:
		"star": return _star(cab.game as ArcadeStar, skill)
		"cactus": return _hop(cab.game as ArcadeHop, skill)
		"pins": return _pins(cab.game as ArcadePins, skill, tick)
		"truck": return _truck(cab.game as ArcadeTruck, skill)
	return [0, false, false]


static func _star(g: ArcadeStar, skill: float) -> Array:
	if skill <= 0.0:
		return [0, false, false]
	# Dodge what is falling on you first.
	for b: Vector2 in g.bombs:
		if absf(b.x - g.ship_x) < 30.0 and b.y > 300.0 and b.y < 460.0:
			var away := -1 if b.x > g.ship_x else 1
			if g.ship_x < 60.0:
				away = 1
			elif g.ship_x > 580.0:
				away = -1
			return [away, false, false]
	var aim := g.ship_x
	if g.ufo_on and skill >= 1.0:
		aim = g.ufo_x + g.ufo_dir * (150.0 + g.wave * 15.0) * (g.SHIP_Y - g.UFO_Y) / 560.0
	elif not g.foes.is_empty():
		var low: ArcadeStar.Foe = g.foes[0]
		for f: ArcadeStar.Foe in g.foes:
			if g.foe_at(f).y > g.foe_at(low).y and absf(g.foe_at(f).x - g.ship_x) < 120.0:
				low = f
		var p := g.foe_at(low)
		aim = p.x + g.dir * 38.0 * 0.7
	var side := int(signf(aim - g.ship_x)) if absf(aim - g.ship_x) > 5.0 else 0
	return [side, side == 0 or skill < 1.0, false]


static func _hop(g: ArcadeHop, skill: float) -> Array:
	if skill <= 0.0:
		return [0, false, false]
	var jump := false
	var duck := false
	var speed := g.speed()
	var first: ArcadeHop.Thing = null
	for t: ArcadeHop.Thing in g.things:
		if t.kind == "coin" or t.taken:
			continue
		var dx := g.screen_x(t) - ArcadeHop.GX
		if t.kind == "vulture":
			duck = duck or (dx > -30.0 and dx < 70.0 + 0.05 * speed)
		elif dx > -40.0 and (first == null or g.screen_x(t) < g.screen_x(first)):
			first = t
	if first != null:
		var lo := g.screen_x(first)
		var hi := lo
		for t: ArcadeHop.Thing in g.things:
			if t.kind != "coin" and t.kind != "vulture" and not t.taken and absf(g.screen_x(t) - lo) < 70.0:
				hi = maxf(hi, g.screen_x(t))
		var closing := speed - first.vx * (1.0 if first.born >= 0.0 else 0.0)
		var centre := (lo + hi) / 2.0 - ArcadeHop.GX
		jump = centre < closing * 0.327 and centre > -30.0
	if skill < 1.0:
		jump = jump and g.time > 3.0 # Late to the first ones.
	if g.ufo_phase == 1 or g.ufo_phase == 2: # Time the hop to meet the UFO in the air.
		var eta := (g.ufo_x - ArcadeHop.GX) / ArcadeHop.UFO_SPEED
		if g.ufo_phase == 1:
			eta = (ArcadeHop.UFO_AT - g.time) + (ArcadeHop.FIELD.x + 80.0 - ArcadeHop.GX) / ArcadeHop.UFO_SPEED
		jump = eta < 0.17 and eta > 0.0
	var hold := jump or (g.y > 0.0 and g.vy > 0.0)
	return [0, hold, duck]


static func _pins(g: ArcadePins, skill: float, tick: int) -> Array:
	if skill <= 0.0:
		return [0, tick % 600 == 0, false]
	var target := ArcadePins.CENTER + 8.0
	if skill < 1.0:
		target = ArcadePins.CENTER + 40.0
	match g.phase:
		"aim":
			if absf(g.aim_x - target) > 2.0:
				return [1 if target > g.aim_x else -1, false, false]
			return [0, tick % 4 < 2, false] # Tap Space.
		"power":
			var want := 0.97 if skill >= 1.0 else 0.4
			return [0, g.power >= want and tick % 2 == 0, false]
	return [0, false, false]


static func _truck(g: ArcadeTruck, skill: float) -> Array:
	if skill <= 0.0:
		return [0, false, false]
	var best_x := g.x
	var best_cost := INF
	var wanted := g.x
	# Candidate x positions across the road; the cheapest clear one wins.
	for cx in range(int(ArcadeTruck.ROAD_L) + 24, int(ArcadeTruck.ROAD_R) - 20, 6):
		var cost := absf(cx - g.x) * 0.02
		for t: ArcadeTruck.Thing in g.things:
			var y := g.screen_y(t)
			if t.taken or y < ArcadeTruck.TRUCK_Y - 260.0 or y > ArcadeTruck.TRUCK_Y + 30.0:
				continue
			var gap := absf(t.x - cx)
			var ahead := (ArcadeTruck.TRUCK_Y - y) / 260.0
			if t.kind == "rock" and gap < 56.0:
				cost += 1000.0 - ahead * 300.0
			elif t.kind == "crater" and gap < 60.0:
				cost += 40.0
			elif (t.kind == "crate" or t.kind == "fuel") and gap < 18.0 and skill >= 1.0:
				cost -= 3.0 * (1.0 - ahead * 0.5)
		if cost < best_cost:
			best_cost = cost
			best_x = cx
	wanted = best_x
	var side := int(signf(wanted - g.x)) if absf(wanted - g.x) > 8.0 else 0
	return [side, g.fuel > 0.05 and skill >= 1.0, false]
