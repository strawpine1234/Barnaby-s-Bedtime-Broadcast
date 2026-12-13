class_name Settings
extends RefCounted
## The player's options, as the screens read them every frame. Loaded from the
## save at start-up and again whenever the settings page changes one.

static var subtitles := true ## Phone call subtitles. Nothing else is subtitled.
static var sensitivity := 1.0 ## How fast the view pans at the screen edges; 1 is normal.
static var cctv := true ## The security-camera look on the monitor.
static var vhs := true ## The camcorder tape look on everything seen first-hand.
static var vhs_static := 1.5 ## How strong the tape's ambient grain is; 1 is the old look.
static var vhs_bar := 1.0 ## The fuzz bar rolling down the picture. Not an option: always full.
## Dev menu only (F1 on a menu), never saved: try-outs for the alley's look, off unless switched on.
static var look_test := 16 ## The alley's look: a key of AlleyLights.LOOK_TESTS (16 is P, the default); 0 is the original lighting.
static var normal_test := true ## Normal maps on the alley's surfaces, from assets/alley/normals/.


static func use(save: Dictionary) -> void:
	subtitles = save["subtitles"]
	sensitivity = save["sensitivity"] / 100.0
	cctv = save["cctv"]
	vhs = save["vhs"]
	vhs_static = save["vhs_static"] / 100.0


## Whether a caption is shown. One that is only a sound, like "[pans clatter]" or
## "[Pippin giggles]", never is: the hosts are heard, not read. One that tells the
## player something always shows.
static func shows(caption: String) -> bool:
	return not (caption.begins_with("[") and caption.ends_with("]"))


## The cursor, when the game is not using it for looking around: kept inside the
## screen in fullscreen, so a flick to the edge never lands on another window.
static func free_mouse() -> void:
	var mode := DisplayServer.window_get_mode()
	var full := mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
	Input.mouse_mode = Input.MOUSE_MODE_CONFINED if full else Input.MOUSE_MODE_VISIBLE


## Whether the game holds the mouse for looking around. With no window at all (the tests run
## headless) there is no mouse to hold, so the mouse's moves always count there.
static func mouse_captured() -> bool:
	return Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or DisplayServer.get_name() == "headless"
