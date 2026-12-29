class_name Boneco
extends Node3D
## O personagem em pecas: corpo, rosto, cabelo e roupa no mesmo esqueleto. Serve ao jogo e a tela de criar personagem.
## Uso: montar(), vestir(aparencia), tocar(&"andar") e, a cada batida do Compasso, avancar().
## `aparencia` tem os campos de `Aparencia` (docs/V1.md); o que faltar vem de INICIAL.

const POSES_POR_SEGUNDO := 12.0                 ## como a animacao foi feita no Blender
const INICIAL := {
	corpo = 0, pele = 4, olhos = 0, marca = 2, cabelo = 1, cor_cabelo = 0,
	veste = {cabeca = "chapeu_palha", tronco = "camiseta", pernas = "jardineira", pes = "botina", extra = ""}, cores = {},
}
const DO_CORPO: Array[String] = ["Corpo_cabeca", "Corpo_maos", "Corpo_bracos", "Corpo_tronco", "Corpo_quadril", "Corpo_pernas", "Corpo_pes"]
const PARTES: Array[String] = ["cabeca", "tronco", "pernas", "pes", "extra"]
const SOLTA := Vector3(0.0, 0.10, 0.08)         ## onde a peca do Acervo fica, a partir do osso da mao
const BARRA := {1: "pe_D", 5: "pe_E"}           ## poses do andar em que o cano da galocha furaria a saia, e o pe que sobe
const FERRAMENTAS: Array[String] = ["Enxada", "Regador", "Saquinho", "Lanterna", "Martelo", "Cesta", "Machado", "Picareta"]

static var _pecas: Dictionary[String, Array] = {}       ## nome -> [malha, amarracao]
static var _folgadas: Dictionary[String, Skin] = {}     ## "peca folga" -> a mesma amarracao, mais larga
static var _dados: Dictionary = {}                      ## arte/roupas.json: o que cada roupa esconde, os corpos e os gestos

var aparencia := {}                             ## a ultima vestida, ja completa
var massa := Materiais.fresca()                 ## o material do corpo inteiro. Trocar antes de `montar` (Materiais.marcada)
var _esqueleto: Skeleton3D
var _player: AnimationPlayer
var _vagas: Dictionary[String, MeshInstance3D] = {}     ## um no por lugar: trocar de roupa so troca a malha
var _solta: MeshInstance3D                      ## peca do Acervo na mao; so nasce se alguem segurar uma
var _escala: Dictionary[int, Vector3] = {}      ## osso -> quanto o tipo de corpo estica
var _aperta := false                            ## cano alto com barra rodada: o cano baixa um pouco nas poses de BARRA
var _folga := 1.0                               ## quanto o extra cresce para passar por cima do casaco
var _justa := 1.0                               ## quanto a calca encolhe no quadril para caber debaixo do casaco
var _anim := &""
var _pose := 0.0
var _rosto := [false, false]
var _olhar := Vector2.ZERO                      ## quanto a cabeca vira (para o lado, para baixo), por cima do gesto
var _cabeca := -1


static func dados() -> Dictionary:
	if _dados.is_empty():
		_dados = JSON.parse_string(FileAccess.get_file_as_string("res://arte/roupas.json"))
	return _dados


## Todas as malhas dos dois arquivos, pelo nome.
static func pecas() -> Dictionary[String, Array]:
	if _pecas.is_empty():
		for c: String in ["res://arte/personagem.glb", "res://arte/roupas.glb"]:
			var cena: Node = (load(c) as PackedScene).instantiate()
			for m: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
				_pecas[String(m.name)] = [m.mesh, m.skin]
			cena.free()
	return _pecas


func montar() -> void:
	if _esqueleto != null:
		return
	pecas()
	var cena: Node3D = (load("res://arte/personagem.glb") as PackedScene).instantiate()
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		m.free()
	add_child(cena)
	_esqueleto = cena.find_children("*", "Skeleton3D", true, false)[0]
	_player = cena.find_children("*", "AnimationPlayer", true, false)[0]
	_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for n: String in DO_CORPO + ["Olhos", "Boca", "Marca", "Cabelo"] + PARTES + ["Mao"]:
		var m := MeshInstance3D.new()
		m.name = n
		m.material_override = massa
		m.set_instance_shader_parameter(&"vivo", 1.0)
		m.visible = false
		_esqueleto.add_child(m)
		m.skeleton = NodePath("..")             # desde a 4.6 o padrao e vazio
		_vagas[n] = m
	vestir(INICIAL)
	tocar(&"parado")


## Os campos que `vestir` espera, tirados da aparencia da pessoa.
static func de(a: Aparencia) -> Dictionary:
	return {corpo = a.corpo, pele = a.pele, olhos = a.olhos, marca = a.marca, cabelo = a.cabelo, cor_cabelo = a.cor_cabelo, veste = a.veste.duplicate(), cores = a.cores.duplicate()}


func vestir(a: Dictionary) -> void:
	var t := Ajustes.aparencias()
	aparencia = INICIAL.duplicate(true)
	for campo in a:
		if campo == "veste":
			(aparencia.veste as Dictionary).merge(a.veste, true)
		else:
			aparencia[campo] = a[campo]
	var veste: Dictionary = aparencia.veste
	var pele := _cor(t.pele, aparencia.pele)
	var fios := _cor(t.cor_cabelo, aparencia.cor_cabelo)
	var escondidas := {}
	var cobre := false
	var sem_pernas := false
	for r: Dictionary in t.roupas:
		if veste.get(r.parte, "") == r.id:
			cobre = cobre or r.get("cobre_cabelo", false)
			sem_pernas = sem_pernas or r.get("sem_pernas", false)
	_folga = _marca_da(veste.tronco, "folga", 1.0)
	if not sem_pernas and _marca_da(veste.extra, "cintura", false): # o avental passa por cima do martelo no cinto
		_folga = maxf(_folga, _marca_da(veste.pernas, "folga", 1.0))
	_justa = _marca_da(veste.pernas, "por_baixo", 1.0) if _marca_da(veste.tronco, "folga", 1.0) > 1.0 else 1.0
	for p in PARTES:
		var id: String = veste.get(p, "")
		var ficha: Dictionary = dados().roupas.get(id, {})
		if ficha.is_empty() or (p == "pernas" and sem_pernas):
			_por(p, "")
			continue
		_por(p, _peca_da_roupa(id), cor_da_roupa(id))
		for e: String in ficha.esconde:
			escondidas[e] = true
	for c in DO_CORPO:
		_por(c, "" if escondidas.has(c) else c, pele)
	var marca: String = _nome(t.marca, aparencia.marca)
	_por("Marca", "" if marca == "nada" else "Marca_" + marca, fios if marca == "barba" else pele)
	var cabelo: String = _nome(t.cabelo, aparencia.cabelo)
	_por("Cabelo", "Cabelo_" + cabelo + ("_chapeu" if cobre else ""), fios)
	_vagas["Olhos"].set_instance_shader_parameter(&"tom", fios)          # a sobrancelha vem junto
	rosto(_rosto[0], _rosto[1])
	_aperta = _marca_da(veste.pes, "cano", false) and (_marca_da(veste.tronco, "rodada", false) or not sem_pernas and _marca_da(veste.pernas, "rodada", false))
	# corpo e a folga do chapeu sao escala de osso, posta depois de cada pose
	_escala.clear()
	var corpo: Dictionary = dados().corpos[_nome(t.corpo, aparencia.corpo)]
	for osso: String in corpo:
		_escala[_esqueleto.find_bone(osso)] = Vector3(corpo[osso][0], corpo[osso][1], corpo[osso][2])
	var folga: float = 1.0 if cobre else dados().chapeu_no_cabelo[cabelo]
	if folga != 1.0:
		_escala[_esqueleto.find_bone("chapeu")] = Vector3.ONE * folga
	_esqueleto.reset_bone_poses()
	if _anim != &"":
		pose(_pose)


## A cor escolhida para a roupa, ou a de fabrica (indice -1 ou nenhum).
func cor_da_roupa(id: String) -> Color:
	var i: int = aparencia.cores.get(id, -1)
	return _cor(Ajustes.aparencias().cores, i) if i >= 0 else Color(dados().roupas[id].natural)


func tem(anim: StringName) -> bool:
	return _player.has_animation(anim)


## Comeca um gesto do zero, ja na primeira pose.
func tocar(anim: StringName) -> void:
	_anim = anim if tem(anim) else &"parado"
	for p in PARTES:                            # saia e vestido tem outra peca para sentar e agachar
		if _vagas[p].visible:
			_malha(p, _peca_da_roupa(aparencia.veste[p]))
	_esqueleto.reset_bone_poses()                # osso que este gesto nao mexe volta ao lugar
	_player.play(_anim)
	pose(0.0)


func tocando() -> StringName:
	return _anim


func em_pose() -> float:
	return _pose


## Quantas poses tem o gesto de agora (ou outro).
func poses(anim := &"") -> int:
	return roundi(_player.get_animation(_anim if anim == &"" else anim).length * POSES_POR_SEGUNDO)


func em_laco() -> bool:
	return dados().animacoes.get(String(_anim), {}).get("laco", false)


## Poe na pose `n` (conta de 0). Laco da a volta; gesto que toca uma vez para na ultima.
func pose(n: float) -> void:
	_pose = n
	var k := floorf(n)
	k = fposmod(k, poses()) if em_laco() else clampf(k, 0.0, poses() - 1)
	for b in _escala:
		_esqueleto.set_bone_pose_scale(b, Vector3.ONE)
	# cai sempre no meio da pose, longe da emenda entre duas chaves
	_player.seek((k + 0.5) / POSES_POR_SEGUNDO, true)
	for b in _escala:
		_esqueleto.set_bone_pose_scale(b, _esqueleto.get_bone_pose_scale(b) * _escala[b])
	if _aperta:
		for i: int in BARRA:
			var pe := _esqueleto.find_bone(BARRA[i])
			_esqueleto.set_bone_pose_scale(pe, _escala.get(pe, Vector3.ONE) * (0.78 if _anim == &"andar" and int(k) == i else 1.0))
	if _olhar != Vector2.ZERO:
		_esqueleto.set_bone_pose_rotation(_cabeca, _esqueleto.get_bone_pose_rotation(_cabeca) * Quaternion(Vector3.UP, _olhar.x) * Quaternion(Vector3.RIGHT, _olhar.y))


## Vira a cabeca por cima do gesto: radianos para o lado e para baixo. Vale ate chamar de novo com zero.
func olhar(para: Vector2) -> void:
	_cabeca = _esqueleto.find_bone("cabeca")
	_olhar = para
	pose(_pose)


## Anda no gesto. Falso quando um gesto que toca uma vez ja acabou.
func avancar(quanto := 1.0) -> bool:
	if not em_laco() and _pose + quanto >= poses():
		return false
	pose(_pose + quanto)
	return true


func rosto(fechado := false, boca_aberta := false) -> void:
	_rosto = [fechado, boca_aberta]
	_malha("Olhos", "Olhos_fechados" if fechado else "Olhos_" + _nome(Ajustes.aparencias().olhos, aparencia.olhos))
	_malha("Boca", "Boca_aberta" if boca_aberta else "Boca_sorriso")


## O que vai na mao: uma de FERRAMENTAS, uma peca do Acervo (a comida, um presente) ou "" para mao vazia.
func na_mao(malha := "") -> void:
	_malha("Mao", malha)
	var solta := malha != "" and not _vagas["Mao"].visible and Acervo.tem(malha)
	if solta and _solta == null:
		var a := BoneAttachment3D.new()
		_esqueleto.add_child(a)
		a.bone_name = "mao_E"
		_solta = MeshInstance3D.new()
		_solta.material_override = massa
		_solta.material_overlay = _vagas["Mao"].material_overlay
		_solta.position = SOLTA
		_solta.scale = Vector3.ONE * 0.8
		a.add_child(_solta)
	if _solta != null:
		_solta.visible = solta
		if solta:
			_solta.mesh = Acervo.malha(malha)


## Desenha o corpo outra vez com este material, por cima (Silhueta). Olho, boca e marca ficam dentro da cabeca: nao precisam. `null` tira.
func cobrir(material: Material) -> void:
	for v in _vagas:
		if v not in ["Olhos", "Boca", "Marca"]:
			_vagas[v].material_overlay = material
	if _solta != null:
		_solta.material_overlay = material


func _peca_da_roupa(id: String) -> String:
	var sentada := "Roupa_%s_sentada" % id
	return sentada if dados().animacoes.get(String(_anim), {}).get("sentada", false) and _pecas.has(sentada) else "Roupa_" + id


func _por(vaga: String, malha: String, cor := Color.WHITE) -> void:
	_malha(vaga, malha)
	_vagas[vaga].set_instance_shader_parameter(&"tom", cor)


func _malha(vaga: String, malha: String) -> void:
	var m := _vagas[vaga]
	m.visible = _pecas.has(malha)
	if m.visible:
		m.mesh = _pecas[malha][0]
		m.skin = _folgada(malha, {"extra": _folga, "pernas": _justa}.get(vaga, 1.0))


## A amarracao da peca, `k` vezes mais larga no tronco, para os lados e para a frente, sem subir: avental, capa e casco passam por cima do casaco,
## e o cinto com martelo passa por baixo.
func _folgada(malha: String, k: float) -> Skin:
	if k == 1.0:
		return _pecas[malha][1]
	var chave := "%s %.2f" % [malha, k]
	if not _folgadas.has(chave):
		var larga: Skin = (_pecas[malha][1] as Skin).duplicate()
		var tronco := _esqueleto.find_bone("tronco")
		for i in larga.get_bind_count():
			if larga.get_bind_name(i) == &"tronco" or larga.get_bind_name(i) == &"" and larga.get_bind_bone(i) == tronco:
				larga.set_bind_pose(i, Transform3D(Basis.from_scale(Vector3(k, 1.0, k)), Vector3.ZERO) * larga.get_bind_pose(i))
		_folgadas[chave] = larga
	return _folgadas[chave]


## Um recado da ficha da roupa (roupas.json): folga, cano alto, barra rodada.
func _marca_da(id: String, campo: String, falta: Variant) -> Variant:
	return (dados().roupas.get(id, {}) as Dictionary).get(campo, falta)


static func _cor(lista: Array, i: int) -> Color:
	return Color(lista[clampi(i, 0, lista.size() - 1)])


static func _nome(lista: Array, i: int) -> String:
	return lista[clampi(i, 0, lista.size() - 1)]
