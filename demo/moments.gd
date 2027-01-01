extends RefCounted
## The demo's moments for capture.gd: both HUDs, by day, at night and on snow.

var tree: SceneTree
var demo: Node


func start(scene_tree: SceneTree) -> void:
	tree = scene_tree
	demo = load("res://demo.tscn").instantiate()
	tree.root.add_child(demo)
	tree.current_scene = demo
	demo.get_node("HUD").set_process(false)  # A slow computer must not lose the notice.
	for i in 20:
		await tree.process_frame


func hud(_scene_tree: SceneTree) -> Array[Node]:
	return [demo.get_node("HUD")]


func moments() -> Array[Dictionary]:
	var all: Array[Dictionary] = []
	for repaired in [false, true]:
		for light in {"day": "bright", "night": "dark", "snow": "snow"}:
			all.append({
				"name": "%s_%s" % [light, "repaired" if repaired else "faulty"],
				"light": {"day": "bright", "night": "dark", "snow": "snow"}[light],
				"about": "Bleeding in front of a chest, with a notice",
				"set": func() -> void:
					demo.set_light(light)
					demo.get_node("HUD").repaired = repaired})
	return all


func inks() -> Array[Color]:
	return [Color("f2f5f2")]
