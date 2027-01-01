extends SceneTree
## Snowproof for Godot 4: stages the moments of a plan in the running game and saves what was drawn.
## Nothing is written into the game.
##
##   godot --path <game> --script <skill>/adapters/godot/capture.gd -- --plan <plan.json> --stage <stage.gd>
##
## The stage file belongs to one game. Copy stream_example.gd and change it. It has:
##   start(tree)       load the game and wait until it has settled
##   stage(moment)     put the game into one moment; `moment` comes from the scenario files
##   hud()             the nodes that make up the interface, hidden for the second picture
##   marks()           {"hud.water": {"node": node, "state": "normal", "key": "E"}}, what is on screen now
##   world()           optional: {"mast": Vector2}, points in the world, in viewport units
##   events()          optional: ["moored"], what the game did because of the moment's last step
##   after(moment)     optional: undo the moment
##
## Exit 0: all pictures saved. 1: something failed, and the message says what.
## It needs a real window. A headless run draws nothing.

const SETTLE_FRAMES := 12
const RESIZE_FRAMES := 8

var _stage: Object
var _plan: Dictionary
var _failed := false


func _initialize() -> void:
	# The player's own mouse and keyboard stay out of it.
	root.unfocusable = true
	root.mouse_passthrough = true
	# Autoloads do not exist yet, and the stage file may need them.
	_run.call_deferred()


func _process(_delta: float) -> bool:
	if Input.mouse_mode != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return false


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var file := _argument(args, "--stage")
	var plan: Variant = JSON.parse_string(FileAccess.get_file_as_string(_argument(args, "--plan")))
	if file.is_empty() or not plan is Dictionary:
		return _stop("Give both --plan <plan.json> and --stage <stage.gd>.")
	if DisplayServer.get_name() == "headless":
		return _stop("A headless run draws nothing. Run it in a window.")
	_plan = plan

	var script := GDScript.new()
	script.source_code = FileAccess.get_file_as_string(file)
	if script.source_code.is_empty() or script.reload() != OK:
		return _stop("Cannot read or compile %s." % file)
	_stage = script.new()
	for method in ["start", "stage", "hud", "marks"]:
		if not _stage.has_method(method):
			return _stop("%s has no %s()." % [file, method])

	await _stage.start(self)
	for moment: Dictionary in _plan.moments:
		await _stage.stage(moment)
		for i in SETTLE_FRAMES:
			await process_frame
		for size: Array in _plan.sizes:
			if await _resize(Vector2i(int(size[0]), int(size[1]))):
				await _take(moment, "%s/%dx%d" % [_plan.out, size[0], size[1]])
		if _stage.has_method("after"):
			await _stage.after(moment)
	quit(1 if _failed else 0)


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
	# Stop the world, shaders included, so the pictures differ only by the interface.
	var was_paused := paused
	var speed := Engine.time_scale
	paused = true
	Engine.time_scale = 0.0

	var picture := await _picture()
	var to_picture := Vector2(picture.get_size()) / root.get_visible_rect().size
	var elements: Array[Dictionary] = []
	var texts: Array[Dictionary] = []
	var marks: Dictionary = _stage.marks()
	for id: String in marks:
		var mark: Dictionary = marks[id]
		var node: Control = mark.node
		if not node or not node.is_visible_in_tree():
			continue
		var found := _texts(node, to_picture, id)
		texts.append_array(found)
		var box: Rect2 = Transform2D.IDENTITY.scaled(to_picture) * node.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, node.size)
		elements.append({"id": id, "box": [box.position.x, box.position.y, box.size.x, box.size.y],
			"state": mark.get("state", "normal"), "key": mark.get("key", ""),
			# Text a script draws itself has no node to ask, so the mark may say it.
			"says": mark.get("says", " ".join(found.map(func(text: Dictionary) -> String: return text.text)))})

	var shown: Array = _stage.hud().filter(func(node: Node) -> bool: return node and node.visible)
	for node: Node in shown:
		node.visible = false
	var hidden := await _picture()
	var hidden_again := await _picture()
	for node: Node in shown:
		node.visible = true

	DirAccess.make_dir_recursive_absolute(out)
	var path := out.path_join(moment.name)
	for pair: Array in [["on", picture], ["off", hidden], ["off2", hidden_again]]:
		if pair[1].save_png("%s.%s.png" % [path, pair[0]]) != OK:
			_report("Cannot save %s.%s.png." % [path, pair[0]])
	var world := {}
	if _stage.has_method("world"):
		var points: Dictionary = _stage.world()
		for name: String in points:
			var point: Vector2 = points[name] / root.get_visible_rect().size
			world[name] = [point.x, point.y]
	var record := {
		"moment": moment.name, "light": moment.get("light", ""), "about": moment.get("about", ""),
		"size": [picture.get_width(), picture.get_height()], "world": world,
		"elements": elements, "inks": [], "texts": texts}
	if _stage.has_method("events"):
		record.events = _stage.events()
	var file := FileAccess.open(path + ".json", FileAccess.WRITE)
	file.store_string(JSON.stringify(record, "\t"))
	file.close()
	print("%s  %d elements, %d texts" % [path, elements.size(), texts.size()])

	paused = was_paused
	Engine.time_scale = speed


func _picture() -> Image:
	# Two frames: one for the change to reach the renderer, one to be drawn.
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


## Every visible control under a marked one that shows text.
func _texts(node: Node, to_picture: Vector2, id: String) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	if node is CanvasItem and not node.visible:
		return found
	if node is Control and typeof(node.get("text")) == TYPE_STRING:
		var entry := _text(node, to_picture)
		if not entry.is_empty():
			entry.element = id
			found.append(entry)
	for child in node.get_children():
		found.append_array(_texts(child, to_picture, id))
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
		"color": [color.r8, color.g8, color.b8, 255], "alpha": color.a,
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
