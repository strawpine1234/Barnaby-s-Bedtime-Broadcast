class_name SaveData
extends RefCounted
## Progress on disk.
## unlocked: highest night the player may start. pending: the objective that must
## be finished before the next night unlocks (0 for none). memos: numbers found.
## volume: percent. notice: whether the missing notice has been seen in a hall.
## barn_unlocked: highest night of Tape 1 the player may start (Tape 1 has no jobs between nights).
## subtitles, cctv, vhs: options, on by default. sensitivity: edge panning speed, percent.

const DEFAULT_PATH := "user://save.json"
const SENSITIVITY_MIN := 25
const SENSITIVITY_MAX := 200
const VHS_STATIC_MAX := 300 ## Percent: the tape's ambient grain.


static func load_all(path := DEFAULT_PATH) -> Dictionary:
	var save := {"unlocked": 1, "pending": 0, "memos": [], "volume": 100, "fullscreen": false, "notice": false,
			"subtitles": true, "cctv": true, "vhs": true, "sensitivity": 100, "barn_unlocked": 1,
			"vhs_static": 150}
	if not FileAccess.file_exists(path):
		return save
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		Log.warn("Save file %s is not readable, using defaults" % path)
		return save
	if data.get("unlocked") is float:
		save["unlocked"] = clampi(int(data["unlocked"]), 1, NightConfig.NIGHT_COUNT)
	if data.get("barn_unlocked") is float:
		save["barn_unlocked"] = clampi(int(data["barn_unlocked"]), 1, BarnConfig.NIGHT_COUNT)
	if data.get("pending") is float:
		save["pending"] = clampi(int(data["pending"]), 0, NightConfig.NIGHT_COUNT)
	if data.get("volume") is float:
		save["volume"] = clampi(int(data["volume"]), 0, 100)
	if data.get("notice") is bool:
		save["notice"] = data["notice"]
	if data.get("fullscreen") is bool:
		save["fullscreen"] = data["fullscreen"]
	for option: String in ["subtitles", "cctv", "vhs"]:
		if data.get(option) is bool:
			save[option] = data[option]
	if data.get("sensitivity") is float:
		save["sensitivity"] = clampi(int(data["sensitivity"]), SENSITIVITY_MIN, SENSITIVITY_MAX)
	if data.get("vhs_static") is float:
		save["vhs_static"] = clampi(int(data["vhs_static"]), 0, VHS_STATIC_MAX)
	if data.get("memos") is Array:
		for number: Variant in data["memos"]:
			if number is float and int(number) not in save["memos"]:
				save["memos"].append(int(number))
	return save


## The erase-save book: progress goes back to the start (nights, objective, memos, notice); the options stay as they are.
static func erase_progress(path := DEFAULT_PATH) -> void:
	Log.info("Erasing saved progress in %s" % path)
	var save := load_all(path)
	var fresh := load_all("user://no_such_save_file.json")
	for key: String in ["unlocked", "pending", "memos", "notice", "barn_unlocked"]:
		save[key] = fresh[key]
	_store(save, path)


static func _store(save: Dictionary, path: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		Log.error("Could not write save: %s" % path)
		return
	file.store_string(JSON.stringify(save))


static func load_unlocked(path := DEFAULT_PATH) -> int:
	return load_all(path)["unlocked"]


## Surviving the desk: the objective comes next, even after a restart.
static func reach_objective(night: int, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save["pending"] = night
	Log.info("Save: Tape 2 job %d reached" % night)
	_store(save, path)


static func complete_night(night: int, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save["unlocked"] = maxi(save["unlocked"], mini(night + 1, NightConfig.NIGHT_COUNT))
	save["pending"] = 0
	Log.info("Save: Tape 2 night %d complete, %d unlocked" % [night, save["unlocked"]])
	_store(save, path)


## A Tape 1 night survived to 6 AM: the next one may be started.
static func complete_barn_night(night: int, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save["barn_unlocked"] = maxi(save["barn_unlocked"], mini(night + 1, BarnConfig.NIGHT_COUNT))
	Log.info("Save: Tape 1 night %d complete, %d unlocked" % [night, save["barn_unlocked"]])
	_store(save, path)


static func set_volume(percent: int, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save["volume"] = percent
	_store(save, path)


## One of the settings page's options: subtitles, cctv, vhs or sensitivity.
static func set_option(key: String, value: Variant, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save[key] = value
	_store(save, path)


static func set_fullscreen(on: bool, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	save["fullscreen"] = on
	_store(save, path)


static func see_notice(path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	if not save["notice"]:
		save["notice"] = true
		_store(save, path)


static func add_memo(number: int, path := DEFAULT_PATH) -> void:
	var save := load_all(path)
	if number not in save["memos"]:
		save["memos"].append(number)
		_store(save, path)
