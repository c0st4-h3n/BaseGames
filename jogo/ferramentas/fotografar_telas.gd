extends "res://ferramentas/fotografar.gd"
## As fotos que so as telas usam. O retrato de cada parente das familias: o mesmo corpo da vizinha, menor, com a cor de roupa dele
## (interface/fotos/<especie>_<1..3>.png). E o machado e a picareta, que vao na barra da mao ao lado da enxada.
## Refazer quando mudar cor ou altura em familias.json, ou o modelo da vizinha.
## Uso: xvfb-run -a godot --path jogo --rendering-method mobile res://ferramentas/fotografar_telas.tscn   Depois: godot --headless --path jogo --import

const MEIO := {"galinha": [0.83, 0.40], "vaca": [1.02, 0.54], "ovelha": [0.82, 0.44]} ## altura do meio da foto e metade do lado, no corpo da mae, em metros


func _tudo() -> void:
	await _foto("machado", [["personagem:Machado", Transform3D(Basis(Vector3.BACK, 0.42) * Basis(Vector3.UP, 0.9), Vector3.ZERO)]])
	await _foto("picareta", [["personagem:Picareta", Transform3D(Basis(Vector3.BACK, 0.42) * Basis(Vector3.UP, 0.9), Vector3.ZERO)]])
	for e: String in Ajustes.familias():
		var alto: float = Vizinho.ficha_de(e).altura
		for i in (Ajustes.familias()[e].parentes as Array).size():
			var p: Dictionary = Ajustes.familias()[e].parentes[i]
			await _parente("%s_%d" % [e, i + 1], e, Color(p.cor), float(p.altura) / alto)


func _parente(id: String, mae: String, cor: Color, tamanho: float) -> void:
	if not _quero(id):
		return
	for f in _palco.get_children():
		f.free()
	var corpo: Node3D = (load("res://arte/moradores/%s.glb" % mae) as PackedScene).instantiate()
	_palco.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(16.0)), Vector3.ZERO)
	_palco.add_child(corpo)
	var toca: AnimationPlayer = corpo.find_children("*", "AnimationPlayer", true, false)[0]
	toca.play(&"parado")
	toca.seek(0.0, true)
	await get_tree().process_frame
	var e: Skeleton3D = corpo.find_children("*", "Skeleton3D", true, false)[0]
	var cabeca := remap(clampf(tamanho, 0.65, 0.95), 0.65, 0.95, 1.25, 1.0) # crianca se conhece pela cabeca grande
	e.set_bone_pose_scale(e.find_bone("cabeca"), Vector3.ONE * cabeca)
	await get_tree().process_frame
	for m: MeshInstance3D in corpo.find_children("*", "MeshInstance3D", true, false):
		if String(m.name) in ["Corpo", "Olhos_abertos", "Boca_sorriso"]:
			var no := MeshInstance3D.new()
			no.mesh = _arredondar(m.bake_mesh_from_current_skeleton_pose())
			no.material_override = Materiais.fresca()
			no.set_instance_shader_parameter(&"tom", cor)
			_palco.add_child(no)
			no.global_transform = m.global_transform
	corpo.hide()
	var q: Array = MEIO[mae]
	var perto := lerpf(1.0, tamanho, 0.55)      # o menor aparece menor no retrato, mas nao some
	await _clicar(id, Vector3(0, q[0] * lerpf(1.0, cabeca, 0.35), 0), q[1] / perto, deg_to_rad(8.0), BUSTO, true)
