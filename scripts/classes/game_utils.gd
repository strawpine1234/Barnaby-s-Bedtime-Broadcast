class_name GameUtils
extends RefCounted
## The few helpers Promise (scripts/classes/Promise.gd) calls, copied from Lutrosis's GameUtils autoload.
## Lutrosis's is an autoload Node; this one is a plain static class so it needs no entry in project.godot, and
## Promise.gd can stay identical in both projects. Do not also register an autoload named GameUtils.


## Calls [param callable] with [param args], dropping trailing arguments it does not accept, and awaits it.
static func dynamic_call(callable: Callable, args: Array[Variant] = []) -> Variant:
	if not callable.is_valid():
		Log.error("Invalid callable passed to dynamic_call()")
		return null
	var num_args: int = callable.get_argument_count()
	var num_to_drop: int = maxi(args.size() - num_args, 0)
	if num_to_drop == 0:
		return await callable.callv(args)

	return await callable.unbind(num_to_drop).callv(args)


## Like [method dynamic_call], but runs on the next idle frame; the returned Promise resolves with the result.
static func dynamic_call_deferred(callable: Callable, args: Array[Variant] = []) -> Promise:
	var promise: Promise = Promise.new()
	if not callable.is_valid():
		promise.reject("Invalid callable passed to dynamic_call_deferred()")
		return promise
	(func() -> void:
		promise.resolve(await dynamic_call(callable, args))
	).call_deferred()
	return promise


## Resolves [param promise] once [param tween] has finished (or been killed).
static func await_tween(tween: Tween, promise: Promise) -> void:
	if tween == null:
		promise.reject("Invalid tween!")
		return
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	while tween.is_valid():
		await tree.process_frame
	promise.resolve()
