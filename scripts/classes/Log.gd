@tool

## Static logging utility with severity filtering and rich console output.[br][br]
##
## Registers itself as a Godot [class Logger] via [method Log._static_init], and exposes
## static helpers for printing formatted messages with optional backtraces.
class_name Log
extends Logger
## BBB DIFFERENCES from the Lutrosis copy (port these back if you sync the two):[br]
## 1. Default level is INFO, or [code]LOG_LEVEL=debug|info|warn|error|critical[/code] in the environment.[br]
## 2. Plain text (no colour codes) when headless or [code]LOG_PLAIN=1[/code], so captured test output stays readable.[br]
## 3. [method Log.set_plain_text] to switch that by hand.

## Severity levels used for filtering and formatting.
enum Severity {
	## Verbose diagnostic output intended for development and debugging.
	DEBUG,

	## General informational messages describing normal execution flow.
	INFO,

	## Issues that are handled automatically or are not immediately harmful,
	## but may indicate a potential problem if they persist.
	WARN,

	## Directly problematic errors that indicate incorrect behavior or
	## failed operations, but do not halt execution.
	ERROR,

	## Fatal errors indicating the application cannot safely continue.[br]
	## Always triggers an assertion failure.
	CRITICAL,
	
	## Custom debugging functionality. Meaning is user-defined.
	CUSTOM,
}

## Rich-text color names for each [enum Log.Severity] label.
const SEVERITY_COLORS: Dictionary[Severity, String] = {
	Severity.DEBUG: "web_gray",
	Severity.INFO: "lime_green",
	Severity.WARN: "goldenrod",
	Severity.ERROR: "red",
	Severity.CRITICAL: "dark_red",
}

const DEBUG: Severity = Severity.DEBUG
const INFO: Severity = Severity.INFO
const WARN: Severity = Severity.WARN
const ERROR: Severity = Severity.ERROR
const CRITICAL: Severity = Severity.CRITICAL
const CUSTOM: Severity = Severity.CUSTOM

static var _severity_strings: PackedStringArray = Severity.keys()
static var _is_valid: bool
static var _severity_level: Severity = Severity.INFO

## If true, messages are printed without rich-text colour codes.
static var _plain_text: bool = false

## Active section name stack for automatic begin/end pairing.
static var _section_stack: Array[String] = []

## Active section width stack to keep begin/end dividers aligned.
static var _section_width_stack: Array[int] = []

## If true, log lines and section banners are indented based on current section depth.
static var _indent_by_section_depth: bool = true

## Number of spaces per section depth level.
static var _indent_per_level: int = 2

## Maximum indentation depth applied to output (extra depth is clamped).
static var _maximum_indent_level: int = 5

## Character used for indentation.
const INDENT_CHAR: String = " "

## Wrapper and labels used for section output.
const SECTION_WRAPPER: String = "-"
const SECTION_HEADER: String = "[SECTION]:"

const END_SECTION_WRAPPER: String = "-"
const END_SECTION_HEADER: String = "[END]:"
const MIN_HEADER_PADDING: int = 4

## Colors for section blocks.
const SECTION_WRAPPER_COLOR: Color = Color.LIGHT_GRAY
const SECTION_HEADER_COLOR: Color = Color.LIGHT_GRAY

## Formats a single log entry as a timestamped, source-tagged string.[br]
## [param message]: Message text to append after the prefix.[br]
## [param severity]: Severity value from [enum Log.Severity].
static func _format_log_message(message: String, severity: Severity) -> String:
	var script_backtraces: Array[ScriptBacktrace] = Engine.capture_script_backtraces()
	var script: String = _get_first_gdscript_backtrace(script_backtraces)

	var prefix: String = "[{time}] [{script}] {severity}: ".format({
		"time": Time.get_time_string_from_system(),
		"script": script.get_file(),
		"severity": _severity_strings[severity],
	})

	if _indent_by_section_depth and not _section_stack.is_empty():
		prefix = _indent_prefix(_section_stack.size()) + prefix

	return "%s%s" % [prefix, message]

## Formats a single custom log entry as a timestamped, source-tagged string.[br]
## [param message]: Message text to append after the prefix.[br]
## [param type]: Custom label to display (not part of [enum Log.Severity]).
static func _format_custom_log_message(message: String, type: String) -> String:
	var script_backtraces: Array[ScriptBacktrace] = Engine.capture_script_backtraces()
	var script: String = _get_first_gdscript_backtrace(script_backtraces)

	var prefix: String = "[{time}] [{script}] {type}: ".format({
		"time": Time.get_time_string_from_system(),
		"script": script.get_file(),
		"type": type,
	})

	if _indent_by_section_depth and not _section_stack.is_empty():
		prefix = _indent_prefix(_section_stack.size()) + prefix

	return "%s%s" % [prefix, message]

## Ensures the logger is registered with the OS exactly once.[br]
## Sets [member Log._is_valid] and registers [class Log] via [method OS.add_logger].
static func _ensure_init() -> void:
	if _is_valid:
		return
	_is_valid = true
	OS.add_logger(Log.new())

## Godot invokes this on script load for static initialization.[br]
## Registers [class Log] via [method OS.add_logger].
static func _static_init() -> void:
	_is_valid = true
	OS.add_logger(Log.new())
	_plain_text = DisplayServer.get_name() == "headless" or OS.get_environment("LOG_PLAIN") != ""
	var wanted: String = OS.get_environment("LOG_LEVEL").to_upper()
	if Severity.has(wanted):
		_severity_level = Severity[wanted]

## Switches colour codes off ([code]true[/code]) or on ([code]false[/code]).
static func set_plain_text(plain: bool) -> void:
	_plain_text = plain

## Sets the minimum [enum Log.Severity] required for logs to print.[br]
## [param min_level]: Minimum severity threshold.
static func change_severity_level(min_level: Severity) -> void:
	_ensure_init()
	_severity_level = min_level

## Configures indentation settings for log lines and section banners.[br]
## [param enabled]: Toggles indentation.[br]
## [param spaces_per_level]: Sets the number of spaces per depth level.[br]
## [param max_indent_level]: Clamps depth to avoid excessive indentation.
static func set_indent_by_section_depth(enabled: bool, spaces_per_level: int = 2, max_indent_level: int = 5) -> void:
	_indent_by_section_depth = enabled
	_indent_per_level = maxi(0, spaces_per_level)
	_maximum_indent_level = maxi(0, max_indent_level)

## Returns the active section depth.[br]
## This is derived from [member Log._section_stack].
static func _section_depth() -> int:
	return _section_stack.size()

## Returns the clamped indentation level based on current depth.[br]
## [param depth]: Current section depth (usually from [method Log._section_depth]).
static func _clamped_indent_level(depth: int) -> int:
	return mini(depth, _maximum_indent_level)

## Builds an indentation prefix for the given depth.[br]
## [param depth]: Current section depth (usually from [method Log._section_depth]).
static func _indent_prefix(depth: int) -> String:
	if not _indent_by_section_depth:
		return ""
	var level: int = _clamped_indent_level(depth)
	return INDENT_CHAR.repeat(level * _indent_per_level)

## Prints a rich-formatted message, coloring the first line based on severity.[br]
## [param message]: Fully formatted message.[br]
## [param severity]: Severity value from [enum Log.Severity].
static func _print_event(message: String, severity: Severity) -> void:
	if _plain_text:
		print(message)
		return
	var message_lines: PackedStringArray = message.split("\n")
	message_lines[0] = "[b][color=%s]%s[/color][/b]" % [
		SEVERITY_COLORS[severity],
		message_lines[0]
	]
	print_rich.call("%s" % "\n".join(message_lines))

## Prints a rich-formatted message, coloring the first line using an explicit [class Color].[br]
## Uses HTML hex to avoid reliance on named colors.[br]
## [param message]: Fully formatted message.[br]
## [param color]: Color to apply to the first line.
static func _print_event_with_color(message: String, color: Color) -> void:
	if _plain_text:
		print(message)
		return
	var message_lines: PackedStringArray = message.split("\n")
	message_lines[0] = "[b][color=%s]%s[/color][/b]" % [
		"#%s" % color.to_html(true),
		message_lines[0]
	]
	print_rich.call("%s" % "\n".join(message_lines))

## Returns the first captured GDScript frame file path (ignoring the log functions).[br]
## [param script_backtraces]: Frames captured from [method Engine.capture_script_backtraces].
static func _get_first_gdscript_backtrace(script_backtraces: Array[ScriptBacktrace]) -> String:
	var gdscript: int = script_backtraces.find_custom(func(backtrace: ScriptBacktrace) -> bool:
		return backtrace.get_language_name() == "GDScript")
	if gdscript == -1: return "???"
	if script_backtraces[gdscript].get_frame_count() < 3: return "???" # 3 is first after log funcs
	return script_backtraces[gdscript].get_frame_file(2) # 2 to ignore log funcs

## Builds a multi-line, human-readable GDScript backtrace string.[br]
## [param script_backtraces]: Frames captured from [method Engine.capture_script_backtraces].
static func _get_gdscript_backtrace(script_backtraces: Array[ScriptBacktrace]) -> String:
	var gdscript: int = script_backtraces.find_custom(func(backtrace: ScriptBacktrace) -> bool:
		return backtrace.get_language_name() == "GDScript")
	if gdscript == -1: return "Backtrace N/A"
	var trace: ScriptBacktrace = script_backtraces[gdscript]
	var msg: String = "--- Start of Backtrace ---\n"
	for i in range(1, trace.get_frame_count()): # 1 to ignore log function
		var file_path: String = trace.get_frame_file(i)
		var function_name: String = trace.get_frame_function(i)
		var line_num: int = trace.get_frame_line(i)

		msg += "[%d] %s (%s:%d)\n" % [i - 1, function_name, file_path, line_num]
	msg += "--- End of Backtrace ---\n"
	return msg

## Logs a [constant Log.Severity.DEBUG] message.
static func debug(...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.DEBUG
	if _severity_level > severity: return
	for msg in args:
		msg = _format_log_message(str(msg), severity)
		_print_event(msg, severity)

## Logs a [constant Log.Severity.INFO] message.
static func info(...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.INFO
	if _severity_level > severity: return
	for msg in args:
		msg = _format_log_message(str(msg), severity)
		_print_event(msg, severity)

## Logs a [constant Log.Severity.WARN] message.
static func warn(...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.WARN
	if _severity_level > severity: return
	for msg in args:
		msg = _format_log_message(str(msg), severity)
		_print_event(msg, severity)

## Logs a [constant Log.Severity.ERROR] message.[br]
## Captures and appends a GDScript backtrace via [method Log._get_gdscript_backtrace].
static func error(...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.ERROR
	if _severity_level > severity: return
	for msg in args:
		msg = _format_log_message(str(msg), severity)
		var script_backtraces: Array[ScriptBacktrace] = Engine.capture_script_backtraces()
		msg += "\n" + _get_gdscript_backtrace(script_backtraces)
		_print_event(msg, severity)

## Logs a [constant Log.Severity.CRITICAL] message and triggers an assertion failure.[br]
## Captures and appends a GDScript backtrace via [method Log._get_gdscript_backtrace].[br]
## [b]Note:[/b] In a release build, code execution will not pause.
static func critical(...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.CRITICAL
	if _severity_level > severity: return
	for msg in args:
		msg = _format_log_message(str(msg), severity)
		var script_backtraces: Array[ScriptBacktrace] = Engine.capture_script_backtraces()
		msg += "\n" + _get_gdscript_backtrace(script_backtraces)
		_print_event(msg, severity)
	
	assert(false, "Check Output tab for details.")

## Prints a single blank line (alias for [method @GlobalScope.print]).
static func blank() -> void:
	print()

## Logs a custom message with an explicit [class Color].[br]
## [param name]: Custom severity label.[br]
## [param color]: Color to apply to the first line.[br]
## [param args]: Messages to print (each becomes its own entry).
static func custom(name: String, color: Color, ...args) -> void:
	_ensure_init()
	var severity: Severity = Severity.CUSTOM
	if _severity_level > severity: return
	for msg in args:
		msg = _format_custom_log_message(str(msg), name)
		var script_backtraces: Array[ScriptBacktrace] = Engine.capture_script_backtraces()
		msg += "\n" + _get_gdscript_backtrace(script_backtraces)
		_print_event_with_color(msg, color)

## Prints a visual "section start" block and pushes it to the active stack.[br]
## Intended for grouping related logs during debugging.[br]
## [param name]: Section label to push onto [member Log._section_stack].
static func section(name: String) -> void:
	_ensure_init()

	# Depth before push: indent the start banner at the parent's depth.
	var depth: int = _section_depth()
	var indent: String = _indent_prefix(depth)

	var width: int = name.length() + SECTION_HEADER.length()
	_section_stack.append(name)
	_section_width_stack.append(width)

	_print_event_with_color(indent + SECTION_WRAPPER.repeat(width), SECTION_WRAPPER_COLOR)
	_print_event_with_color(indent + "%s %s" % [SECTION_HEADER, name], SECTION_HEADER_COLOR)
	_print_event_with_color(indent + SECTION_WRAPPER.repeat(width), SECTION_WRAPPER_COLOR)

## Centers [param text] within [param width] using spaces.[br]
## Does not right-pad to avoid trailing whitespace in output.[br]
## [param text]: Text to center.[br]
## [param width]: Total width (in characters) to center within.
static func _center_text_no_right_pad(text: String, width: int) -> String:
	if text.length() >= width:
		return text
	var diff: int = width - text.length()
	var left_pad: int = ceili(diff / 2.0)
	return " ".repeat(left_pad) + text

## Prints a visual "section end" block and pops from the active stack.[br]
## Includes the ended section name for readability.[br]
## Adds an extra blank line only when closing the outermost section.
static func end_section() -> void:
	_ensure_init()

	if _section_stack.is_empty() or _section_width_stack.is_empty():
		warn("end_section() called with no active section.")
		return

	var ended_name: String = _section_stack.pop_back()
	var width_from_start: int = _section_width_stack.pop_back()

	# After pop, depth matches the indentation level of the corresponding section().
	var depth: int = _section_depth()
	var indent: String = _indent_prefix(depth)

	var end_label: String = "%s %s" % [END_SECTION_HEADER, ended_name]
	var min_end_width: int = end_label.length() + MIN_HEADER_PADDING
	var width: int = maxi(width_from_start, min_end_width)

	_print_event_with_color(indent + END_SECTION_WRAPPER.repeat(width), SECTION_WRAPPER_COLOR)

	var centered: String = _center_text_no_right_pad(end_label, width)
	_print_event_with_color(indent + centered, SECTION_HEADER_COLOR)

	_print_event_with_color(indent + END_SECTION_WRAPPER.repeat(width), SECTION_WRAPPER_COLOR)
