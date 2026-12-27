extends Node3D
var names: Array; var i := 0; var model: Node3D; var skel: Skeleton3D; var face: MeshInstance3D
var cam := Camera3D.new(); var expr := ""; var t := 0.0; var close := false; var tips := {}

func _ready():
	process_priority = 100  # run hair after the animation
	add_child(cam)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-30, -25, 0); add_child(sun)
	var we := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.2, 0.2, 0.25)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.6, 0.6, 0.65)
	we.environment = e; add_child(we)
	var ui := CanvasLayer.new(); add_child(ui)
	var label := Label.new(); label.text = "PLACEHOLDER ART - pipeline test"; label.position = Vector2(20, 40); ui.add_child(label)
	var box := HFlowContainer.new(); ui.add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); box.offset_top = -260
	for n in ["Next", "Zoom", "neutral", "smile", "angry", "mouth_open", "Hair", "Outfit", "Accessory"]:
		var b := Button.new(); b.text = n; b.custom_minimum_size = Vector2(170, 75); box.add_child(b)
		b.pressed.connect(press.bind(n))
	names = JSON.parse_string(FileAccess.get_file_as_string("res://characters/index.json"))
	show_model(); frame()

func press(n: String):
	if n == "Next": i = (i + 1) % names.size(); show_model()
	elif n == "Zoom": close = not close; frame()
	elif n in ["Hair", "Outfit", "Accessory"]:
		var part := model.find_child(n.to_lower(), true, false); part.visible = not part.visible
	else: expr = n

func frame():
	cam.position = Vector3(0, 1.56, 0.75) if close else Vector3(0, 0.95, 3.0)

func show_model():
	if model: model.queue_free()
	model = load("res://characters/%s.glb" % names[i]).instantiate(); add_child(model)
	skel = model.find_child("Skeleton3D", true, false)
	face = model.find_child("face", true, false)
	for m in model.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mat: StandardMaterial3D = m.mesh.surface_get_material(s)
			mat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
			mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	var anim: AnimationPlayer = model.find_child("AnimationPlayer", true, false)
	anim.get_animation("idle").loop_mode = Animation.LOOP_LINEAR; anim.play("idle")
	tips.clear()

func _process(delta):
	t += delta
	model.rotation.y = sin(t * 0.7) * 0.5
	for n in ["smile", "angry", "mouth_open", "blink"]:
		var v := 1.0 if n == expr else 0.0
		if n == "blink" and fmod(t, 3.5) < 0.12: v = 1.0
		var k := face.find_blend_shape_by_name(n)
		face.set_blend_shape_value(k, lerp(face.get_blend_shape_value(k), v, min(1.0, delta * 20)))
	for b in skel.get_bone_count():
		if skel.get_bone_name(b).begins_with("hair"): spring(b, delta)

# Each hair bone swings its tip toward the rest direction, with inertia. Parents come first.
func spring(b: int, delta: float):
	var parent := skel.global_transform * skel.get_bone_global_pose(skel.get_bone_parent(b))
	var head: Vector3 = parent * skel.get_bone_rest(b).origin
	var kids := skel.get_bone_children(b)
	var local: Vector3 = skel.get_bone_rest(kids[0]).origin if kids.size() else skel.get_bone_rest(b).origin
	if local.length() < 0.01: local = Vector3(0, -0.1, 0)
	var rest_dir: Vector3 = (parent.basis * local).normalized()
	var target := head + rest_dir * local.length()
	if not tips.has(b): tips[b] = [target, target]
	var cur: Vector3 = tips[b][0]
	var next: Vector3 = cur + (cur - tips[b][1]) * 0.85 + (target - cur) * min(1.0, delta * 8) + Vector3.DOWN * delta * delta
	next = head + (next - head).normalized() * local.length()
	tips[b] = [next, cur]
	var q := Quaternion(rest_dir, (next - head).normalized())
	var pq := parent.basis.get_rotation_quaternion()
	skel.set_bone_pose_rotation(b, pq.inverse() * q * pq)
