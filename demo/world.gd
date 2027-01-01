extends Node3D
## A meadow with a chest in it, by day, at night and under snow. Everything is made in code, so the
## demo needs no art and no import.
##
## 1, 2, 3: day, night, snow. Tab: faulty or repaired HUD. F: open the chest. B: bind the wound.

const BLADES := 26000
const TREES := 70
const LIGHTS := {
	"day": {"sun": Color("fff1d6"), "power": 0.95, "sky": Color("2f62a3"), "horizon": Color("a9c3d6"), "ambient": 0.3,
		"ground": Color("3f5423"), "grass": Color("557030"), "trees": Color("2c4a2a"), "haze": 0.004},
	"night": {"sun": Color("8ea6d8"), "power": 0.16, "sky": Color("060a14"), "horizon": Color("141d2c"), "ambient": 0.35,
		"ground": Color("3c4d28"), "grass": Color("4b6030"), "trees": Color("1c2a1a"), "haze": 0.004},
	"snow": {"sun": Color("fffaf0"), "power": 0.62, "sky": Color("7f9fbe"), "horizon": Color("d5dee6"), "ambient": 0.55,
		"ground": Color("f0f3f6"), "grass": Color("8a7444"), "trees": Color("33443a"), "haze": 0.008},
}

var light := "day"

var _noise := FastNoiseLite.new()
var _sun := DirectionalLight3D.new()
var _air := Environment.new()
var _sky := ProceduralSkyMaterial.new()
var _ground := StandardMaterial3D.new()
var _grass := StandardMaterial3D.new()
var _needles := StandardMaterial3D.new()
var _blades := MultiMesh.new()
var _lid: MeshInstance3D


func _ready() -> void:
	_noise.seed = 4
	_noise.frequency = 0.02
	_bind(&"open", KEY_F)
	_bind(&"bind_wound", KEY_B)

	_sun.rotation_degrees = Vector3(-38, -35, 0)
	_sun.shadow_enabled = true
	add_child(_sun)
	_air.background_mode = Environment.BG_SKY
	_air.sky = Sky.new()
	_air.sky.sky_material = _sky
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_air.fog_enabled = true
	_air.fog_sky_affect = 0.0
	var surroundings := WorldEnvironment.new()
	surroundings.environment = _air
	add_child(surroundings)
	var eyes := Camera3D.new()
	eyes.position = Vector3(0, _height(0, 0) + 1.7, 0)
	eyes.rotation_degrees.x = -9
	add_child(eyes)
	_make_ground()
	_make_grass()
	_make_trees()
	_make_chest(Vector3(0, _height(0, -4.6), -4.6))
	set_light(light)


func _bind(action: StringName, place: Key) -> void:
	var key := InputEventKey.new()
	key.physical_keycode = place
	InputMap.add_action(action)
	InputMap.action_add_event(action, key)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"open"):
		_lid.rotation.x = 0.0 if _lid.rotation.x else deg_to_rad(70)
	elif event.is_action_pressed(&"bind_wound"):
		$HUD.bleeding = false
	elif event.is_pressed() and not event.is_echo():
		match event.physical_keycode:
			KEY_1: set_light("day")
			KEY_2: set_light("night")
			KEY_3: set_light("snow")
			KEY_TAB: $HUD.repaired = not $HUD.repaired


func set_light(name: String) -> void:
	light = name
	var look: Dictionary = LIGHTS[name]
	_sun.light_color = look.sun
	_sun.light_energy = look.power
	_sky.sky_top_color = look.sky
	_sky.sky_horizon_color = look.horizon
	_sky.ground_horizon_color = look.horizon
	_sky.ground_bottom_color = look.horizon
	_air.ambient_light_color = look.horizon.lerp(Color.WHITE, 0.3)
	_air.ambient_light_energy = look.ambient
	_air.fog_light_color = look.horizon
	_air.fog_density = look.haze
	_ground.albedo_color = look.ground
	_grass.albedo_color = look.grass
	_needles.albedo_color = look.trees
	_blades.visible_instance_count = BLADES / 9 if name == "snow" else BLADES


func _height(x: float, z: float) -> float:
	var away := clampf((Vector2(x, z).length() - 18.0) / 70.0, 0.0, 1.0)
	return 0.5 * _noise.get_noise_2d(x * 3.0, z * 3.0) + away * (9.0 + 16.0 * _noise.get_noise_2d(x, z))


func _make_ground() -> void:
	var made := SurfaceTool.new()
	made.begin(Mesh.PRIMITIVE_TRIANGLES)
	made.set_smooth_group(0)
	for z in range(-120, 20, 2):
		for x in range(-110, 110, 2):
			for corner: Vector2 in [Vector2(0, 0), Vector2(2, 0), Vector2(0, 2), Vector2(2, 0), Vector2(2, 2), Vector2(0, 2)]:
				var at := Vector2(x, z) + corner
				made.add_vertex(Vector3(at.x, _height(at.x, at.y), at.y))
	made.index()
	made.generate_normals()
	_ground.roughness = 1.0
	_show(made.commit(), _ground)


func _make_grass() -> void:
	# One triangle for each blade, lit like the ground, so the demo runs without a graphics card.
	var blade := SurfaceTool.new()
	blade.begin(Mesh.PRIMITIVE_TRIANGLES)
	blade.set_normal(Vector3.UP)
	for corner: Vector3 in [Vector3(-0.012, -0.15, 0), Vector3(0, 0.15, 0), Vector3(0.012, -0.15, 0)]:
		blade.add_vertex(corner)
	_grass.roughness = 1.0
	_grass.vertex_color_use_as_albedo = true
	_grass.cull_mode = BaseMaterial3D.CULL_DISABLED
	blade.set_material(_grass)
	_blades.transform_format = MultiMesh.TRANSFORM_3D
	_blades.use_colors = true
	_blades.mesh = blade.commit()
	_blades.instance_count = BLADES
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for i in BLADES:
		var away := 1.2 + 42.0 * pow(dice.randf(), 1.9)
		var x := (away + 1.5) * dice.randf_range(-1.7, 1.7)
		var turn := Basis.from_euler(Vector3(dice.randf_range(-0.4, 0.4), dice.randf() * TAU, dice.randf_range(-0.4, 0.4)))
		var tall := dice.randf_range(0.6, 1.5)
		_blades.set_instance_color(i, Color.WHITE * dice.randf_range(0.55, 1.3))
		_blades.set_instance_transform(i, Transform3D(turn.scaled(Vector3.ONE * tall), Vector3(x, _height(x, -away) + 0.14 * tall, -away)))
	var field := MultiMeshInstance3D.new()
	field.multimesh = _blades
	field.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(field)


func _make_trees() -> void:
	_needles.roughness = 1.0
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	for i in TREES:
		var at := Vector2(dice.randf_range(-75, 75), dice.randf_range(-85, -22))
		if absf(at.x) < 7.0:
			continue
		var tall := dice.randf_range(0.8, 1.5)
		for part in 3:
			var cone := CylinderMesh.new()
			cone.top_radius = 0.0
			cone.bottom_radius = (1.7 - 0.45 * part) * tall
			cone.height = 2.6 * tall
			cone.radial_segments = 9
			_show(cone, _needles).position = Vector3(at.x, _height(at.x, at.y) + (1.6 + 1.5 * part) * tall, at.y)


func _make_chest(at: Vector3) -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("5d3a1e")
	var box := BoxMesh.new()
	box.size = Vector3(1.0, 0.5, 0.6)
	_show(box, wood).position = at + Vector3(0, 0.25, 0)
	var top := BoxMesh.new()
	top.size = Vector3(1.06, 0.14, 0.66)
	_lid = _show(top, wood)
	_lid.position = at + Vector3(0, 0.57, 0)


func _show(mesh: Mesh, material: Material) -> MeshInstance3D:
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.material_override = material
	add_child(body)
	return body
