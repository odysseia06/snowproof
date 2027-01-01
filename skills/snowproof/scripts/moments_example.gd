extends RefCounted
## The moments capture.gd takes pictures of, for one game. Copy this file into the game's tools
## folder, or beside its captures, and change every part of it.
##
## Keep each moment repeatable: fixed seed, place, hour and weather. Stage the state the way the
## game's own tests do, and open screens with real key presses, so the picture shows what a player
## would get.

var tree: SceneTree
var world: Node


## Load the game and wait until it has settled. Point its save slot at a throwaway file first, so
## that a run never touches the player's own saves.
func start(scene_tree: SceneTree) -> void:
	tree = scene_tree
	seed(1)
	world = load("res://main.tscn").instantiate()
	tree.root.add_child(world)
	tree.current_scene = world
	await frames(60)


## The nodes that make up the interface: CanvasLayers or Controls. The script hides them for the
## second picture.
func hud(_scene_tree: SceneTree) -> Array[Node]:
	return [world.get_node("HUD")]


## `name` names the files. `light` is a label for the contact sheet: bright, dark, snow.
## `about` says what the player is doing. `set` stages the moment and `after` undoes it. `settle`
## is how many frames to wait after `set`, when the usual 12 are too few.
func moments() -> Array[Dictionary]:
	return [
		{"name": "walk_bright", "light": "bright", "about": "Walking, nothing going on"},
		{"name": "walk_dark", "light": "dark", "about": "The same place at night", "settle": 90,
			"set": func() -> void: world.set_hour(23.5)},
		{"name": "bag_full", "light": "bright", "about": "The bag with nothing left to fit",
			"set": func() -> void:
				world.set_hour(10.0)
				world.fill_bag()
				await tap(KEY_I),
			"after": func() -> void: await tap(KEY_I)},
	]


## Optional. The colours used for text that a script draws itself with draw_string(). Such text has
## no node to ask, so measure.py looks for these colours in the picture instead.
func inks() -> Array[Color]:
	return [Color("e4eef0")]


func frames(count: int) -> void:
	for i in count:
		await tree.process_frame


## Press and release the key at a place on the keyboard, named after a US one.
func tap(place: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = place
		event.keycode = DisplayServer.keyboard_get_keycode_from_physical(place)
		event.pressed = down
		tree.root.push_input(event)
		await tree.process_frame
