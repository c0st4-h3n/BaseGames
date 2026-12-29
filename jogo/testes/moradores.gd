extends "res://testes/base.gd"
## Os 12 moradores de massinha abrem na Godot, com o esqueleto, as malhas trocaveis e as animacoes do contrato.

const MALHAS := ["Corpo", "Olhos_abertos", "Olhos_fechados", "Boca_sorriso", "Boca_aberta", "Oficio"]
const ANIMACOES := ["parado", "andar", "acenar", "conversar", "presente", "trabalhar", "comer", "dancar", "sentar", "assustar", "comemorar"]
const LACOS := ["parado", "andar", "conversar", "trabalhar", "comer", "dancar", "sentar"]
const OSSOS := ["raiz", "corpo", "tronco", "cabeca", "chapeu", "mao_E", "mao_D", "braco_E", "braco_D", "antebraco_E", "antebraco_D", "perna_E", "perna_D", "pe_E", "pe_D", "rabo"]

var _fichas := {}


func _ids() -> PackedStringArray:
	var ids := PackedStringArray()
	for m: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://dados/conteudo/moradores.json")):
		ids.append(m.id)
	return ids


func _abrir(id: String) -> Node3D:
	if _fichas.is_empty():
		_fichas = JSON.parse_string(FileAccess.get_file_as_string("res://arte/moradores/moradores.json"))
	var n: Node3D = (load("res://arte/moradores/%s.glb" % id) as PackedScene).instantiate()
	add_child(n)
	return n


func _poses_dos_ossos(e: Skeleton3D) -> Array[Transform3D]:
	var p: Array[Transform3D] = []
	for i in e.get_bone_count():
		p.append(e.get_bone_global_pose(i))
	return p


func teste_os_doze_abrem() -> void:
	var ids := _ids()
	_igual(ids.size(), 12, "quantos moradores")
	for id in ids:
		var n := _abrir(id)
		var triangulos := 0
		var achei := PackedStringArray()
		for x: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			achei.append(x.name)
			_igual(x.mesh.get_surface_count(), 1, "%s %s: superficies" % [id, x.name])
			var a := x.mesh.surface_get_arrays(0)
			triangulos += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
			for qual in [Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS]:
				_certo(a[qual] != null, "%s %s: falta a faixa %d da malha" % [id, x.name, qual])
		for m in MALHAS:
			_certo(m in achei, "%s: falta a malha %s" % [id, m])
		_certo(triangulos <= 4000, "%s: %d triangulos" % [id, triangulos])
		var e: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
		for o in OSSOS:
			_certo(e.find_bone(o) >= 0, "%s: falta o osso %s" % [id, o])
		_certo(_fichas.has(id), "%s: falta na ficha" % id)
		n.free()


func teste_cada_animacao_muda_de_pose() -> void:
	for id in _ids():
		var n := _abrir(id)
		var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
		var e: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
		for anim: String in ANIMACOES:
			_certo(ap.has_animation(anim), "%s: falta %s" % [id, anim])
			if not ap.has_animation(anim):
				continue
			var quantas := int(_fichas[id].poses[anim])
			_certo(absf(ap.get_animation(anim).length * 12.0 - quantas) < 0.05, "%s %s: %.2f poses, a ficha diz %d" % [id, anim, ap.get_animation(anim).length * 12.0, quantas])
			_igual(ap.get_animation(anim).loop_mode, Animation.LOOP_LINEAR if anim in LACOS else Animation.LOOP_NONE, "%s %s: laco" % [id, anim])
			ap.play(anim)
			var mudou := 0
			var antes: Array[Transform3D] = []
			for k in quantas:
				ap.seek((k + 0.5) / 12.0, true)
				var agora := _poses_dos_ossos(e)
				if k > 0 and agora != antes:
					mudou += 1
				antes = agora
				ap.seek((k + 0.9) / 12.0, true)          # dentro da mesma pose nada se mexe: chave em degrau
				_certo(_poses_dos_ossos(e) == agora, "%s %s: a pose %d desliza" % [id, anim, k])
			_certo(mudou >= quantas / 2, "%s %s: so mudou %d vezes em %d poses" % [id, anim, mudou, quantas])
		n.free()


## Uma animacao nao pode deixar sobra na outra: `parado` depois de `trabalhar` e igual a `parado` sozinho.
func teste_uma_animacao_nao_suja_a_outra() -> void:
	for id in _ids():
		var n := _abrir(id)
		var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
		var e: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
		ap.play("parado")
		ap.seek(0.5 / 12.0, true)
		var limpo := _poses_dos_ossos(e)
		ap.play("trabalhar")
		ap.seek(6.5 / 12.0, true)
		ap.play("parado")
		ap.seek(0.5 / 12.0, true)
		var depois := _poses_dos_ossos(e)
		var pior := 0.0
		for i in limpo.size():
			pior = maxf(pior, limpo[i].origin.distance_to(depois[i].origin))
			pior = maxf(pior, (limpo[i].basis.x - depois[i].basis.x).length())
		_certo(pior < 0.001, "%s: sobrou pose de trabalhar (%.3f)" % [id, pior])
		n.free()
