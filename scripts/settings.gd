class_name Settings
extends RefCounted
## The player's options, as the screens read them every frame. Loaded from the
## save at start-up and again whenever the settings page changes one.

static var subtitles := true ## Phone call subtitles and sound captions.
static var sensitivity := 1.0 ## How fast the view pans at the screen edges; 1 is normal.
static var cctv := true ## The security-camera look on the monitor.
static var vhs := true ## The camcorder tape look on everything seen first-hand.


static func use(save: Dictionary) -> void:
	subtitles = save["subtitles"]
	sensitivity = save["sensitivity"] / 100.0
	cctv = save["cctv"]
	vhs = save["vhs"]


## Whether a caption is shown. A caption that is only a sound, like "[pans clatter]",
## is a subtitle; one that tells the player something always shows.
static func shows(caption: String) -> bool:
	return subtitles or not (caption.begins_with("[") and caption.ends_with("]"))
