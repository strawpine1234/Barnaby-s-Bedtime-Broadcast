extends SceneTree
## godot --headless --path . -s tests/promise_log_test.gd
## Promise (scripts/classes/Promise.gd), GameUtils (its helpers) and Log (scripts/classes/Log.gd).

var _checks := 0
var _failures := 0


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("FAIL: ", what)


func _initialize() -> void:
	await _run()
	print("%d checks, %d failures" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _resolve_later(value: Variant, frames: int) -> Promise:
	var p: Promise = Promise.new()
	(func() -> void:
		for i in frames:
			await process_frame
		p.resolve(value)
	).call()
	return p


func _run() -> void:
	# Basics.
	var p: Promise = Promise.new()
	check(not p.is_resolved(), "a new promise is not resolved")
	p.resolve(7)
	check(p.is_resolved() and p.get_data() == 7, "resolve stores the data")
	check(await p.awaiter(), "a resolved promise awaits as success")
	var bad: Promise = Promise.from_error("nope")
	check(not await bad.awaiter() and bad.get_error() == "nope", "a rejected promise awaits as failure with its error")

	# A waiting promise wakes its awaiter.
	var late: Promise = _resolve_later("x", 3)
	check(await late.awaiter() and late.get_data() == "x", "awaiter waits for a later resolve")

	# then / catch / finally.
	var source: Promise = _resolve_later(21, 2)
	var chained: Promise = source.then(func(v: int) -> int: return v * 2)
	check(await chained.awaiter() and chained.get_data() == 42, "then maps the resolved value")
	var recovered: Promise = Promise.from_error("e").catch(func(e: String) -> String: return "caught " + e)
	check(await recovered.awaiter() and recovered.get_data() == "caught e", "catch recovers a rejection")
	var ran: Array[bool] = [false]
	var fin: Promise = _resolve_later(1, 1).finally(func() -> void: ran[0] = true)
	check(await fin.awaiter() and ran[0] and fin.get_data() == 1, "finally runs and keeps the result")
	var fin_bad: Promise = Promise.from_error("x").finally(func() -> void: ran[0] = false)
	check(not await fin_bad.awaiter() and not ran[0], "finally runs on a rejection and keeps it rejected")
	var deferred: Promise = _resolve_later(5, 1).then(func(v: int) -> int: return v + 1, Callable(), true)
	check(await deferred.awaiter() and deferred.get_data() == 6, "then(deferred) still maps the value")

	# Combinators.
	var every: Promise = Promise.all([_resolve_later("a", 3), _resolve_later("b", 1)] as Array[Promise])
	check(await every.awaiter() and every.get_data() == ["a", "b"], "all gives results in array order")
	var one_bad: Promise = Promise.all([_resolve_later("a", 3), Promise.from_error("boom")] as Array[Promise])
	check(not await one_bad.awaiter() and one_bad.get_error() == "boom", "all rejects with the first error")
	var empty_all: Promise = Promise.all([] as Array[Promise])
	check(await empty_all.awaiter() and empty_all.get_data() == [], "all of nothing resolves with an empty array")
	var some: Promise = Promise.any([Promise.from_error("x"), _resolve_later("ok", 2)] as Array[Promise])
	check(await some.awaiter() and some.get_data() == "ok", "any resolves with the first success")
	var none: Promise = Promise.any([Promise.from_error("x"), Promise.from_error("y")] as Array[Promise])
	check(not await none.awaiter(), "any rejects when every promise failed")
	var fast: Promise = Promise.first([_resolve_later("slow", 5), _resolve_later("quick", 1)] as Array[Promise])
	check(await fast.awaiter() and fast.get_data() == "quick", "first settles with the earliest")
	var slow: Promise = Promise.last([_resolve_later("slow", 5), _resolve_later("quick", 1)] as Array[Promise])
	check(await slow.awaiter() and slow.get_data() == "slow", "last settles with the latest")

	# Signals and tweens.
	var holder: Node = Node.new()
	root.add_child.call_deferred(holder)
	await process_frame
	var sig: Promise = Promise.from_signal(holder.tree_exiting)
	holder.queue_free()
	check(await sig.awaiter(), "from_signal resolves when the signal fires")
	var thing: Node2D = Node2D.new()
	root.add_child.call_deferred(thing)
	await process_frame
	var tween: Tween = thing.create_tween()
	tween.tween_property(thing, "position:x", 10.0, 0.1)
	var done: Promise = Promise.from_tween(tween)
	check(await done.awaiter() and is_equal_approx(thing.position.x, 10.0), "from_tween resolves when the tween ends")
	check(not await Promise.from_tween(null).awaiter(), "from_tween(null) rejects")
	check(not await Promise.from_signal(Signal()).awaiter(), "from_signal on a null signal rejects")
	thing.queue_free()

	# GameUtils.dynamic_call drops arguments the callable does not take.
	var one: Variant = await GameUtils.dynamic_call(func(a: int) -> int: return a, [1, 2, 3])
	check(one == 1, "dynamic_call drops extra arguments")
	check(await GameUtils.dynamic_call(Callable()) == null, "dynamic_call on an invalid callable gives null")

	# Log: severity filter, sections.
	Log.info("promise_log_test: info line")
	Log.warn("promise_log_test: warn line")
	Log.change_severity_level(Log.ERROR)
	Log.info("promise_log_test: this info line must NOT print")
	Log.change_severity_level(Log.DEBUG)
	Log.section("promise_log_test section")
	check(Log._section_depth() == 1, "section pushes the stack")
	Log.end_section()
	check(Log._section_depth() == 0, "end_section pops the stack")
	check(Log._severity_level == Log.DEBUG, "the severity level was restored")
