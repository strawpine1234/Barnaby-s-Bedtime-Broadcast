## Minimal awaitable promise-style helper for GDScript flow control.[br][br]
##
## A [class Promise] can be resolved (optionally with data) or rejected with an error.[br]
## Callers typically await completion via [method Promise.awaiter] or aggregate via
## [method Promise.all], [method Promise.any], [method Promise.first], or [method Promise.last].[br][br]
##
## Internal state:[br]
## • [member Promise._resolved] tracks completion.[br]
## • [member Promise._rejected] marks failure.[br]
## • [member Promise._err] stores the rejection reason.[br]
## • [member Promise._data] stores optional resolve data.[br]
class_name Promise extends Resource

## Emitted when the promise transitions to resolved (success or rejection).[br]
## Used by [method Promise.awaiter].
signal on_resolved

## True once the promise has been resolved via [method Promise.resolve].
var _resolved: bool = false

## True if the promise was rejected via [method Promise.reject].
var _rejected: bool = false

## Rejection reason set by [method Promise.reject].
var _err: Variant = null

## Optional resolved payload set by [method Promise.resolve].
var _data: Variant = null

## Resolves this promise, optionally with a payload, and wakes any awaiters.[br]
## [param data]: Value stored in [member Promise._data].
func resolve(data: Variant = null) -> void:
	_data = data
	_resolved = true
	on_resolved.emit()

## Returns the resolved payload stored in [member Promise._data].
func get_data() -> Variant:
	return _data

## Rejects this promise with a reason, logs it, then resolves (to wake awaiters).[br]
## [param reason]: Value stored in [member Promise._err].
func reject(reason: Variant = null) -> void:
	_rejected = true
	_err = reason
	Log.error("Promise rejected with reason: %s" % str(reason))
	resolve()

## Returns the rejection reason stored in [member Promise._err].
func get_error() -> Variant:
	return _err

## Returns whether this promise has been resolved via [method Promise.resolve].
func is_resolved() -> bool:
	return _resolved

## Awaits completion and returns success status.[br]
## Returns [code]true[/code] if resolved and not rejected, otherwise [code]false[/code].
func awaiter() -> bool:
	if not _resolved: await on_resolved
	return not _rejected

## Accepts success and optional failure callback functions that will be invoked when the promise is resolved.
## If [param deferred] is true, the callbacks will be invoked on the main thread. [br]
## [param success]: Function to invoke when the promise is resolved successfully. [br]
## [param failure]: Function to invoke when the promise is rejected. [br]
## [param deferred]: If true, callbacks will be invoked on the main thread. [br]
## Returns a new promise instance for chaining.
func then(success: Callable, failure: Callable = Callable(), deferred: bool = false) -> Promise:
	var chained: Promise = Promise.new()
	if not success.is_valid():
		chained.reject("Invalid success function passed to Promise.then()")
		return chained
	if not failure.is_null() and not failure.is_valid():
		chained.reject("Invalid failure function passed to Promise.then()")
		return chained
	_settle_then(self, chained, success, failure, deferred)
	return chained

func _settle_then(source: Promise, chained: Promise, success: Callable, failure: Callable, deferred: bool) -> void:
	var result: bool = await source.awaiter()
	if result:
		if deferred:
			var p: Promise = GameUtils.dynamic_call_deferred(success, [source.get_data()])
			var p_res: bool = await p.awaiter()
			if p_res: chained.resolve(p.get_data())
			else: chained.reject(p.get_error())
		else:
			chained.resolve(await GameUtils.dynamic_call(success, [source.get_data()]))

	elif failure.is_valid():
		if deferred:
			var p: Promise = GameUtils.dynamic_call_deferred(failure, [source.get_error()])
			var p_res: bool = await p.awaiter()
			if p_res: chained.resolve(p.get_data())
			else: chained.reject(p.get_error())
		else:
			chained.resolve(await GameUtils.dynamic_call(failure, [source.get_error()]))

	else:
		chained.reject(source.get_error())

## Accepts a failure callback that will be invoked only if the promise is rejected.[br]
## If [param deferred] is true, the callback will be invoked on the main thread.[br]
## [param failure]: Function to invoke when the promise is rejected.
## [param deferred]: If true, the callback will be invoked on the main thread.
## Returns a new promise: resolves with this promise's data if it succeeded, otherwise
## settles based on [param failure]'s outcome.
func catch(failure: Callable, deferred: bool = false) -> Promise:
	var chained: Promise = Promise.new()
	if not failure.is_valid():
		chained.reject("Invalid failure function passed to Promise.catch()")
		return chained

	_settle_catch(self, chained, failure, deferred)
	return chained

func _settle_catch(source: Promise, chained: Promise, failure: Callable, deferred: bool) -> void:
	var result: bool = await source.awaiter()
	if result:
		chained.resolve(source.get_data())
	else:
		if deferred:
			var p: Promise = GameUtils.dynamic_call_deferred(failure, [source.get_error()])
			var p_res: bool = await p.awaiter()
			if p_res: chained.resolve(p.get_data())
			else: chained.reject(p.get_error())
		else:
			chained.resolve(await GameUtils.dynamic_call(failure, [source.get_error()]))

## Accepts a function that will be invoked regardless of the promise's success or failure.[br]
## If [param deferred] is true, the callback will be invoked on the main thread.[br]
## [param callback]: Function to invoke regardless of the promise's outcome.
## [param deferred]: If true, the callback will be invoked on the main thread.
## Returns a new promise that settles the same way as this one, once [param callback] has run.
func finally(callback: Callable, deferred: bool = false) -> Promise:
	var chained: Promise = Promise.new()
	if not callback.is_valid():
		chained.reject("Invalid callback function passed to Promise.finally()")
		return chained

	_settle_finally(self, chained, callback, deferred)
	return chained

func _settle_finally(source: Promise, chained: Promise, callback: Callable, deferred: bool) -> void:
	var result: bool = await source.awaiter()

	if deferred:
		var p: Promise = GameUtils.dynamic_call_deferred(callback)
		await p.awaiter()
	else:
		await GameUtils.dynamic_call(callback)

	if result: chained.resolve(source.get_data())
	else: chained.reject(source.get_error())

## Awaits every promise in the array and resolves with their data, in array order, once all
## succeed. Rejects as soon as any promise rejects, without waiting on the rest (null entries
## count as failure).[br]
## [param promises]: List of [class Promise] instances (null entries count as failure).
## Returns a new promise that resolves with an [Array] of every promise's data, or rejects
## with the first error encountered.
static func all(promises: Array[Promise]) -> Promise:
	var chained: Promise = Promise.new()
	if promises.is_empty():
		chained.resolve([])
		return chained

	var results: Array[Variant] = []
	results.resize(promises.size())
	var remaining: Array[int] = [promises.size()]

	for i in promises.size():
		_settle_all(promises[i], i, chained, results, remaining)
	return chained

static func _settle_all(promise: Promise, index: int, chained: Promise, results: Array[Variant], remaining: Array[int]) -> void:
	if promise == null:
		if not chained.is_resolved(): chained.reject("Null promise in Promise.all()")
		return

	var ok: bool = await promise.awaiter()
	if chained.is_resolved(): return

	if not ok:
		chained.reject(promise.get_error())
		return

	results[index] = promise.get_data()
	remaining[0] -= 1
	if remaining[0] <= 0:
		chained.resolve(results)

## Resolves as soon as any promise in the array resolves; rejects only once every promise
## has failed (null entries count as failure).[br]
## [param promises]: List of [class Promise] instances (null entries count as failure).
## Returns a new promise that resolves with the first successful result found, or rejects
## once all have failed.
static func any(promises: Array[Promise]) -> Promise:
	var chained: Promise = Promise.new()
	if promises.is_empty():
		chained.reject("No promises given to Promise.any()")
		return chained

	var remaining: Array[int] = [promises.size()]
	for promise in promises:
		_settle_any(promise, chained, remaining)
	return chained

static func _settle_any(promise: Promise, chained: Promise, remaining: Array[int]) -> void:
	var ok: bool = false
	if promise != null: ok = await promise.awaiter()

	if chained.is_resolved(): return

	if ok:
		chained.resolve(promise.get_data())
		return

	remaining[0] -= 1
	if remaining[0] <= 0:
		chained.reject("All promises failed in Promise.any()")

## Settles with whichever promise in the array resolves or rejects first.[br]
## [param promises]: List of [class Promise] instances (null entries are ignored).
## Returns a new promise that mirrors the outcome of the first promise to settle.
static func first(promises: Array[Promise]) -> Promise:
	var chained: Promise = Promise.new()
	if promises.is_empty():
		chained.reject("No promises given to Promise.first()")
		return chained

	for promise in promises:
		if promise != null: _settle_first(promise, chained)
	return chained

static func _settle_first(promise: Promise, chained: Promise) -> void:
	var ok: bool = await promise.awaiter()
	if chained.is_resolved(): return
	if ok: chained.resolve(promise.get_data())
	else: chained.reject(promise.get_error())

## Settles with whichever promise in the array resolves or rejects last.[br]
## [param promises]: List of [class Promise] instances (null entries are ignored).
## Returns a new promise that mirrors the outcome of the last promise to settle.
static func last(promises: Array[Promise]) -> Promise:
	var chained: Promise = Promise.new()
	var valid_promises: Array[Promise] = promises.filter(func(p: Promise) -> bool: return p != null)
	if valid_promises.is_empty():
		chained.reject("No promises given to Promise.last()")
		return chained

	var remaining: Array[int] = [valid_promises.size()]
	for promise in valid_promises:
		_settle_last(promise, chained, remaining)
	return chained

static func _settle_last(promise: Promise, chained: Promise, remaining: Array[int]) -> void:
	var ok: bool = await promise.awaiter()
	remaining[0] -= 1
	if remaining[0] <= 0:
		if ok: chained.resolve(promise.get_data())
		else: chained.reject(promise.get_error())

## Creates a new promise that resolves when the given [class Tween] completes. [br]
## [param tween]: Tween to monitor.
static func from_tween(tween: Tween) -> Promise:
	var promise: Promise = Promise.new()
	GameUtils.await_tween(tween, promise)
	return promise

## Creates a new promise that resolves the next time the given [Signal] is emitted.[br]
## [param sig]: Signal to await. The promise's data becomes: [code]null[/code] if the signal
## has no arguments, the single argument if it has exactly one, or an [Array] of all arguments
## if it has more than one (matching GDScript's own [code]await[/code]-on-signal behavior).
static func from_signal(sig: Signal) -> Promise:
	var promise: Promise = Promise.new()
	_await_signal(sig, promise)
	return promise

static func _await_signal(sig: Signal, promise: Promise) -> void:
	if sig.is_null():
		promise.reject("Invalid signal!")
		return
	var result: Variant = await sig
	promise.resolve(result)
	
static func from_error(err: String = "An unknown error occurred") -> Promise:
	var promise: Promise = Promise.new()
	promise.reject(err)
	return promise