class_name TestWindow
## Lets the test suites run headless (godot --headless): no window shows and nothing is drawn.


## True when Godot runs without a window or a renderer.
static func headless() -> bool:
	return DisplayServer.get_name() == "headless"


## A headless window is 100x100 pixels, so clicks miss and full-screen controls shrink: give it the game's size.
static func fit(root: Window) -> void:
	if headless():
		root.min_size = Vector2i(1280, 720)
		root.size = Vector2i(1280, 720)


## Saves what the window shows as a PNG. Headless there is no picture, and frame_post_draw never
## comes, so it only waits a frame.
static func snap(tree: SceneTree, path: String) -> void:
	if headless():
		await tree.process_frame
		return
	await RenderingServer.frame_post_draw
	tree.root.get_texture().get_image().save_png(path)


## Whether the window is fullscreen. Headless the window cannot change mode, so it only says what the
## save asks for there.
static func fullscreen(root: Window, saved: bool) -> bool:
	if headless():
		return saved
	return root.mode == Window.MODE_FULLSCREEN and saved
