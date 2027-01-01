extends SceneTree
## Takes pictures of a game's interface in moments you stage, each with the interface shown and
## hidden, and writes down where every piece of text stands. Nothing is written into the game.
##
##   godot --path <game> --script <skill>/scripts/capture.gd -- --moments <moments.gd> \
##       --out <folder> [--sizes 1280x720,1920x1080,2560x1080] [--only name,name]
##
## The moments file belongs to one game. Copy moments_example.gd and change it. Each moment is staged
## once and taken at every size, in <folder>/<width>x<height>/:
##   <name>.on.png    the interface shown
##   <name>.off.png   the same frame with the interface hidden
##   <name>.off2.png  hidden again, which shows how much the world moves by itself
##   <name>.json      every text control on screen: its box, size and colour, in picture pixels
##
## Exit 0: all pictures saved. 1: something failed, and the message says what.
## It needs a real window. A headless run draws nothing.

const SIZES := "1280x720,1920x1080,2560x1080"
const SETTLE_FRAMES := 12
const RESIZE_FRAMES := 8

var _stage: Object
var _failed := false


func _initialize() -> void:
	# The player's own mouse and keyboard stay out of it.
	root.unfocusable = true
	root.mouse_passthrough = true
	# Autoloads do not exist yet, and the moments file may need them.
	_run.call_deferred()


func _process(_delta: float) -> bool:
	if Input.mouse_mode != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return false


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var file := _argument(args, "--moments")
	var out := _argument(args, "--out")
	if file.is_empty() or out.is_empty():
		return _stop("Give both --moments <file.gd> and --out <folder>.")
	if DisplayServer.get_name() == "headless":
		return _stop("A headless run draws nothing. Run it in a window.")

	var script := GDScript.new()
	script.source_code = FileAccess.get_file_as_string(file)
	if script.source_code.is_empty() or script.reload() != OK:
		return _stop("Cannot read or compile %s." % file)
	_stage = script.new()
	for method in ["start", "hud", "moments"]:
		if not _stage.has_method(method):
			return _stop("%s has no %s()." % [file, method])

	var sizes: Array[Vector2i] = []
	var wanted := _argument(args, "--sizes")
	for size in (wanted if wanted else SIZES).split(",", false):
		var sides := size.split("x")
		if sides.size() != 2 or not sides[0].is_valid_int() or not sides[1].is_valid_int():
			return _stop("%s is not a size. Write it as 1280x720." % size)
		sizes.append(Vector2i(int(sides[0]), int(sides[1])))
		if DirAccess.make_dir_recursive_absolute(out.path_join(size)) != OK:
			return _stop("Cannot make the folder %s." % out.path_join(size))
	var only := _argument(args, "--only").split(",", false)

	await _stage.start(self)
	var moments: Array = _stage.moments()
	var known := moments.map(func(moment: Dictionary) -> String: return moment.name)
	for name in only:
		if name not in known:
			return _stop("There is no moment called %s. There are: %s" % [name, ", ".join(known)])
	for moment: Dictionary in moments:
		if only.is_empty() or moment.name in only:
			await _stage_and_take(moment, sizes, out)
	quit(1 if _failed else 0)


func _stage_and_take(moment: Dictionary, sizes: Array[Vector2i], out: String) -> void:
	if moment.has("set"):
		await moment.set.call()
	for i in moment.get("settle", SETTLE_FRAMES):
		await process_frame
	for size in sizes:
		if await _resize(size):
			await _take(moment, out.path_join("%dx%d" % [size.x, size.y]))
	if moment.has("after"):
		await moment.after.call()


## A title bar would make the window shorter than asked on a screen of the same height.
func _resize(size: Vector2i) -> bool:
	root.mode = Window.MODE_WINDOWED
	root.borderless = true
	root.size = size
	for i in RESIZE_FRAMES:
		await process_frame
	if root.size != size:
		_report("The window became %s instead of %s. Use a smaller size of the same shape." % [root.size, size])
		return false
	return true


func _take(moment: Dictionary, out: String) -> void:
	# Stop the world, shaders included, so the three pictures differ only by the interface.
	var was_paused := paused
	var speed := Engine.time_scale
	paused = true
	Engine.time_scale = 0.0

	var shown: Array[Node] = []
	for node: Node in _stage.hud(self):
		if node and node.visible:
			shown.append(node)
	if shown.is_empty():
		_report("%s: hud() returned nothing that is visible." % moment.name)

	var picture := await _picture()
	var texts := _texts(shown, Vector2(picture.get_size()) / root.get_visible_rect().size)
	for node in shown:
		node.visible = false
	var hidden := await _picture()
	var hidden_again := await _picture()
	for node in shown:
		node.visible = true

	var path := out.path_join(moment.name)
	for pair in [["on", picture], ["off", hidden], ["off2", hidden_again]]:
		if pair[1].save_png("%s.%s.png" % [path, pair[0]]) != OK:
			_report("Cannot save %s.%s.png." % [path, pair[0]])
	var record := FileAccess.open(path + ".json", FileAccess.WRITE)
	record.store_string(JSON.stringify({
		"moment": moment.name, "light": moment.get("light", ""), "about": moment.get("about", ""),
		"size": [picture.get_width(), picture.get_height()], "inks": _inks(), "texts": texts}, "\t"))
	record.close()
	print("%s  %d texts" % [path, texts.size()])

	paused = was_paused
	Engine.time_scale = speed


func _picture() -> Image:
	# Two frames: one for the change to reach the renderer, one to be drawn.
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


## The colours the game's own drawing code writes text in, if the moments file lists them.
func _inks() -> Array:
	if not _stage.has_method("inks"):
		return []
	return _stage.inks().map(func(ink: Color) -> Array: return [ink.r8, ink.g8, ink.b8])


## Every visible control that shows text. Text drawn by a script in _draw() is not here.
func _texts(nodes: Array[Node], to_picture: Vector2) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	var waiting: Array[Node] = nodes.duplicate()
	while not waiting.is_empty():
		var node: Node = waiting.pop_back()
		if node is CanvasItem and not node.visible or node is CanvasLayer and not node.visible:
			continue
		waiting.append_array(node.get_children())
		if node is Control and typeof(node.get("text")) == TYPE_STRING:
			var entry := _text(node, to_picture)
			if not entry.is_empty():
				found.append(entry)
	return found


func _text(control: Control, to_picture: Vector2) -> Dictionary:
	var words: String = control.get("text").strip_edges()
	if control is RichTextLabel:
		words = control.get_parsed_text().strip_edges()
	if words.is_empty() or not control.is_visible_in_tree():
		return {}
	var rich := control is RichTextLabel
	var font := control.get_theme_font(&"normal_font" if rich else &"font")
	var size := control.get_theme_font_size(&"normal_font_size" if rich else &"font_size")
	var color := control.get_theme_color(&"default_color" if rich else &"font_color")
	if control is Label and control.label_settings:
		font = control.label_settings.font if control.label_settings.font else font
		size = control.label_settings.font_size
		color = control.label_settings.font_color

	var box := Rect2(Vector2.ZERO, control.size)
	var cut := false
	if control is Label:
		box = _ink(control, box)
		cut = control.get_visible_line_count() < control.get_line_count()
		if control.autowrap_mode == TextServer.AUTOWRAP_OFF and not cut:
			for line in control.text.split("\n"):
				var width := font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
				cut = cut or width > control.size.x + 1.0
	elif control is Button and control.clip_text:
		cut = font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > control.size.x

	var place := control.get_global_transform_with_canvas()
	var on_picture := Transform2D.IDENTITY.scaled(to_picture) * place * box
	# What a parent that clips its children lets through.
	var seen := on_picture.intersection(Rect2(Vector2.ZERO, root.get_visible_rect().size * to_picture))
	var above: Node = control.get_parent()
	while above is Control:
		if above.clip_contents:
			var frame: Rect2 = Transform2D.IDENTITY.scaled(to_picture) * above.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, above.size)
			seen = seen.intersection(frame)
		above = above.get_parent()
	if not seen.has_area():
		return {}

	var tint := control.self_modulate
	var item: Node = control
	while item is CanvasItem:
		tint *= item.modulate
		item = item.get_parent()
	color *= tint
	var scale := place.get_scale().y * to_picture.y
	return {
		"path": String(root.get_path_to(control)), "text": words,
		"box": [seen.position.x, seen.position.y, seen.size.x, seen.size.y],
		# Top of the tallest letter to the bottom of the lowest, as the font gives it.
		"height": font.get_height(size) * scale,
		"color": [color.r8, color.g8, color.b8, color.a8],
		"cut": cut, "outside": seen.size.x < on_picture.size.x - 1.0 or seen.size.y < on_picture.size.y - 1.0,
	}


func _ink(label: Label, all: Rect2) -> Rect2:
	var ink := Rect2()
	for i in mini(label.get_total_character_count(), 400):
		var letter := label.get_character_bounds(i)
		if letter.has_area():
			ink = ink.merge(letter) if ink.has_area() else letter
	return ink if ink.has_area() else all


func _argument(args: PackedStringArray, name: String) -> String:
	var at := args.find(name)
	return args[at + 1] if at >= 0 and at + 1 < args.size() else ""


func _report(problem: String) -> void:
	_failed = true
	printerr("capture: " + problem)


func _stop(problem: String) -> void:
	_report(problem)
	quit(1)
