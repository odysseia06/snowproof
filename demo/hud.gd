extends CanvasLayer
## Two HUDs that say the same things. The faulty one has the mistakes that FAULTS.md lists. The
## repaired one shows what the same information looks like without them.

const PALE := Color("f2f5f2")
const THIN := Color(0.03, 0.06, 0.07, 0.4)
const PLATE := Color(0.06, 0.08, 0.09, 0.88)
const NOTICE := "The chest is swollen shut from the damp, so it takes you a while to open it."

var repaired := false:
	set(value):
		repaired = value
		_build()

## The wound stays until the player binds it.
var bleeding := true:
	set(value):
		bleeding = value
		_build()

var _root: Control
var _notice: Control
var _left := 0.0


func _ready() -> void:
	_build()


func _process(delta: float) -> void:
	_left -= delta
	if _notice and _left <= 0.0:
		_notice.hide()


func _build() -> void:
	if _root:
		_root.free()
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	if repaired:
		_build_repaired()
	else:
		_build_faulty()


func _build_faulty() -> void:
	var readings := Readings.new()
	readings.set_anchors_preset(Control.PRESET_FULL_RECT)
	readings.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(readings)

	_notice = _words(NOTICE, 16)
	_notice.position = Vector2(24, 20)
	_root.add_child(_notice)
	_left = 3.0

	if bleeding:
		var wound := _words("Bleeding   B bind the wound", 16)
		_root.add_child(wound)
		wound.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 24)

	var panel := _plate(Color(0.06, 0.08, 0.09, 0.8))
	var rows := VBoxContainer.new()
	rows.add_child(_words("Old chest", 20, false))
	rows.add_child(_words("E   Open", 16, false))
	var inside := _words("Holds grandmother's waxed travelling cloak", 16, false)
	inside.clip_text = true
	inside.custom_minimum_size.x = 250
	rows.add_child(inside)
	rows.add_child(_words("1 of 12 things", 7, false))
	panel.add_child(rows)
	panel.custom_minimum_size = Vector2(290, 190)
	_root.add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)


func _build_repaired() -> void:
	var readings := _plate(PLATE)
	var line := HBoxContainer.new()
	line.add_theme_constant_override(&"separation", 22)
	line.add_child(_words("72 bpm", 18, false))
	line.add_child(_words("36.4 °C", 18, false))
	readings.add_child(line)
	_root.add_child(readings)
	readings.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 24)

	_notice = _plate(PLATE)
	_notice.add_child(_words(NOTICE, 16, false))
	_notice.position = Vector2(24, 20)
	_root.add_child(_notice)
	_left = 1.0 + NOTICE.split(" ").size() / 3.0

	var low := VBoxContainer.new()
	low.add_theme_constant_override(&"separation", 10)
	low.add_child(_prompt("Old chest", &"open", "Open", "Holds grandmother's waxed travelling cloak"))
	if bleeding:
		low.add_child(_warning())
	_root.add_child(low)
	low.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 24)


func _prompt(title: String, action: StringName, verb: String, detail: String) -> Control:
	var plate := _plate(PLATE)
	plate.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var rows := VBoxContainer.new()
	var line := HBoxContainer.new()
	line.add_theme_constant_override(&"separation", 10)
	line.add_child(_words(title, 20, false))
	line.add_child(_cap(action))
	line.add_child(_words(verb, 18, false))
	rows.add_child(line)
	rows.add_child(_words(detail, 16, false))
	plate.add_child(rows)
	return plate


func _warning() -> Control:
	var plate := _plate(Color("6b1512"))
	plate.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var line := HBoxContainer.new()
	line.add_theme_constant_override(&"separation", 10)
	line.add_child(_words("! Bleeding", 20, false))
	line.add_child(_cap(&"bind_wound"))
	line.add_child(_words("Bind the wound", 18, false))
	plate.add_child(line)
	return plate


func _cap(action: StringName) -> Control:
	var cap := _plate(PALE, 3)
	var label := _words(_key_label(InputMap.action_get_events(action)[0].physical_keycode), 16, false)
	label.add_theme_color_override(&"font_color", Color("101416"))
	cap.add_child(label)
	return cap


func _words(text: String, size: int, on_world := true) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override(&"font_size", size)
	label.add_theme_color_override(&"font_color", PALE)
	if on_world:
		label.add_theme_color_override(&"font_outline_color", THIN)
		label.add_theme_constant_override(&"outline_size", 3)
	return label


func _plate(color: Color, room := 10) -> PanelContainer:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(4)
	box.content_margin_left = room + 2
	box.content_margin_right = room + 2
	box.content_margin_top = room * 0.5
	box.content_margin_bottom = room * 0.5
	var plate := PanelContainer.new()
	plate.add_theme_stylebox_override(&"panel", box)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return plate


## The name printed on the key. The skill's reference/godot.md explains it.
func _key_label(place: Key) -> String:
	if DisplayServer.get_name() == "headless":
		return OS.get_keycode_string(place)
	var label := DisplayServer.keyboard_get_label_from_physical(place)
	if label == KEY_I and DisplayServer.keyboard_get_keycode_from_physical(place) != KEY_I:
		return "İ"
	if label > KEY_SPACE and label < KEY_SPECIAL:
		return String.chr(label)
	return OS.get_keycode_string(label)


## Drawn by hand, so no Label holds this text. The moments file gives its colour in inks().
class Readings extends Control:
	func _draw() -> void:
		var font := get_theme_default_font()
		var x := 24.0
		for part: Array in [["72", 18], ["bpm", 11], ["", 18], ["36.4", 18], ["°C", 11]]:
			var at := Vector2(x, size.y - 26.0)
			draw_string_outline(font, at, part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, part[1], 3, THIN)
			draw_string(font, at, part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, part[1], PALE)
			x += font.get_string_size(part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, part[1]).x + (4.0 if part[0] else 18.0)
