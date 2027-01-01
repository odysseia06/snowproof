extends RefCounted
## The stage file capture.gd needs, for one game. This one runs on its own in an empty project.
## Copy it into your game's tools folder and replace every part: load your real scene, put the game
## into the moment the way its own tests do, and point each mark at the real node.

var tree: SceneTree
var layer: CanvasLayer
var water: Control
var strain: Control


func start(scene_tree: SceneTree) -> void:
	tree = scene_tree
	# In a real game: seed(1), a throwaway save slot, then load the main scene and wait until it has settled.
	RenderingServer.set_default_clear_color(Color("3a5a48"))
	layer = CanvasLayer.new()
	tree.root.add_child(layer)
	water = _plate("", Control.PRESET_BOTTOM_LEFT, Vector2(40, -120))
	strain = _plate("", Control.PRESET_CENTER_BOTTOM, Vector2(-180, -288))
	await tree.process_frame


func stage(moment: Dictionary) -> void:
	# This project has no game behind it, so it draws what the scenario expects. Yours must not: use moment.state, and let the real rules decide.
	var shows: Dictionary = moment.shows
	var offer: Variant = shows.get("strain")
	water.get_node("text").text = "Water %s" % _says(shows.get("water", "0 l"))
	strain.visible = offer != null
	if offer != null:
		strain.get_node("text").text = "E  %s" % _says(offer)
		if offer is Dictionary and offer.get("blocked"):
			strain.get_node("text").text += "\nNeeds a cloth"
			strain.set_meta("blocked", true)
		else:
			strain.remove_meta("blocked")


func hud() -> Array:
	return [layer]


func marks() -> Dictionary:
	return {
		"hud.water": {"node": water},
		"hud.strain": {"node": strain, "key": "E", "state": "blocked" if strain.has_meta("blocked") else "normal"},
	}


func _says(shown: Variant) -> String:
	return str(shown.get("says", "")) if shown is Dictionary else str(shown)


func _plate(text: String, corner: Control.LayoutPreset, offset: Vector2) -> Control:
	var plate := PanelContainer.new()
	var label := Label.new()
	label.name = "text"
	label.text = text
	label.add_theme_font_size_override("font_size", 24)
	plate.add_child(label)
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color("101418")
	paper.set_content_margin_all(8)
	plate.add_theme_stylebox_override("panel", paper)
	layer.add_child(plate)
	plate.set_anchors_preset(corner)
	plate.offset_left = offset.x
	plate.offset_right = offset.x
	plate.offset_top = offset.y
	plate.offset_bottom = offset.y
	return plate
