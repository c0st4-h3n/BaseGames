class_name Construir
extends Node3D
## O modo de construir: o que o dedo faz no chao, a previa e a camera. O jogo fica parado enquanto isso.
## Um dedo na previa arrasta a previa, em qualquer outro lugar leva a camera. Esteira e cerca se riscam com o dedo.

signal fechou
signal fez(nome: StringName)                    ## para o som

const PEGA := 1.6                               ## metros: perto disso o dedo pega a previa
const TOQUE := 16.0                             ## pontos da tela: menos que isso foi toque, e nao arrasto

var painel := PainelConstruir.new()
var mundo: Mundo
var ambiente: Ambiente
var oficina: Oficina
var aberto := false
var id := ""                                    ## o que esta na mao, "guardar" ou nada
var _q := Vector2i(-1, -1)                      ## onde esta a previa
var _giro := 0
var _movendo := Vector2i(-1, -1)                ## obra que esta mudando de lugar
var _escolhida := Vector2i(-1, -1)
var _camera := Vector2.ZERO
var _dedos: Dictionary[int, Vector2] = {}
var _comeco := Vector2.ZERO
var _arrasta := &""                             ## o que o dedo esta fazendo: camera, previa, riscar, tirar
var _pega := Vector2.ZERO
var _ultimo := Vector2i(-1, -1)                 ## ultimo quadrado riscado
var _riscados: Array[Vector2i] = []             ## postos por este dedo
var _previa := Node3D.new()
var _anel: MeshInstance3D
var _aneis := Lotes.new()
var _chao := MeshInstance3D.new()
var _ocupado := Image.create_empty(Grade.TAMANHO.x, Grade.TAMANHO.y, false, Image.FORMAT_L8)
var _textura: ImageTexture
var _tinta := ShaderMaterial.new()
var _passeio: Rect2


func montar(de: Mundo, amb: Ambiente, ofi: Oficina, passeio: Rect2) -> void:
	mundo = de
	ambiente = amb
	oficina = ofi
	_passeio = passeio
	painel.montar(mundo)
	painel.escolheu.connect(_escolher)
	painel.confirmou.connect(_confirmar)
	painel.cancelou.connect(func() -> void: _escolher(""))
	painel.girou.connect(_girar)
	painel.guardou.connect(_guardar)
	painel.moveu.connect(_mover)
	painel.saiu.connect(fechar)
	painel.tocou.connect(tocar)
	_tinta.shader = load("res://visual/fantasma.gdshader")
	add_child(_previa)
	_aneis.malhas = oficina._paradas.malhas
	_aneis.sombra = false
	add_child(_aneis)
	_anel = MeshInstance3D.new()
	_anel.mesh = _aneis.malhas.get("Alcance")
	_anel.material_override = _tinta
	_anel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anel)
	var plano := PlaneMesh.new()
	plano.size = Vector2(Grade.TAMANHO)
	_chao.mesh = plano
	_chao.position.y = 0.035
	_chao.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_textura = ImageTexture.create_from_image(_ocupado)
	var m := ShaderMaterial.new()
	m.shader = load("res://visual/quadricula.gdshader")
	m.set_shader_parameter(&"ocupado", _textura)
	_chao.material_override = m
	add_child(_chao)
	mundo.mudou_obra.connect(func(_x: Vector2i) -> void: if aberto: _pintar_chao())
	hide()


func abrir(onde: Vector2, aba := "") -> void:
	aberto = true
	_camera = onde
	_dedos.clear()
	_pintar_chao()
	show()
	painel.abrir(aba)
	_escolher("")


func fechar() -> void:
	_escolher("")
	aberto = false
	hide()
	painel.hide()
	fechou.emit()


func _process(delta: float) -> void:
	if not aberto:
		return
	ambiente.olhar(_camera, delta)
	if _arrasta in [&"riscar", &"tirar"] and _dedos.size() == 1:
		_empurrar_camera(delta)


## Riscando perto da beirada da tela, a camera acompanha.
func _empurrar_camera(delta: float) -> void:
	var tela := get_viewport().get_visible_rect().size
	var p: Vector2 = _dedos.values()[0]
	var v := Vector2(signf(p.x - tela.x * 0.5) if absf(p.x / tela.x - 0.5) > 0.42 else 0.0, signf(p.y - tela.y * 0.5) if absf(p.y / tela.y - 0.45) > 0.38 else 0.0)
	_levar_camera(_camera + v * 5.0 * delta)


func _levar_camera(p: Vector2) -> void:
	_camera = p.clamp(_passeio.position + Vector2(3, 1), _passeio.end - Vector2(3, 1))


# ------------------------------------------------------------------ escolher
func _escolher(novo: String) -> void:
	var c := mundo.ajustes.construcao(novo)
	if c != null and mundo.economia.falta_saber(c) != "":
		painel.mostrar(&"", "Precisa pesquisar no laboratório: %s." % mundo.ajustes.pesquisa(c.pesquisa).nome)
		id = ""
		painel.escolher("")
		_refazer_previa()
		return
	id = novo
	_giro = 0
	_movendo = Vector2i(-1, -1)
	_escolhida = Vector2i(-1, -1)
	painel.escolher(novo)
	if c != null and c.lado > 0 and not c.riscar:
		_q = _perto_que_cabe(Grade.quadrado(ambiente.alvo()), c)
	_refazer_previa()
	_falar()


func _falar() -> void:
	var c := mundo.ajustes.construcao(id)
	if _movendo.x >= 0:
		var o := mundo.obras.em(_movendo)
		var ruim := _impede(o.id, _q, o)
		painel.mostrar(&"por", ruim if ruim != "" else "Arraste até o lugar novo. Mover é de graça.", ruim == "", "", _gira(o.id))
		painel._botoes.confirmar.text = "Pôr aqui"
	elif _escolhida.x >= 0:
		var o := mundo.obras.em(_escolhida)
		painel.mostrar(&"escolhida", mundo.ajustes.construcao(o.id).nome if not o.rachada else "Rachada: conserte antes de guardar.", true, o.id, _gira(o.id))
		painel._botoes.guardar.visible = not o.rachada
	elif id == "guardar":
		painel.mostrar(&"guardar", "Passe o dedo no que quer tirar. A peça volta para a sua mão.")
	elif c == null:
		painel.mostrar(&"", "Escolha o que construir, ou toque numa peça para mudar de lugar.")
	elif c.lado == 0:
		painel.mostrar(&"melhoria" if mundo.economia.pecas[id] == 0 else &"", c.texto, true, id)
	elif c.riscar:
		var n: int = mundo.economia.pecas[id]
		painel.mostrar(&"riscar", ("Arraste o dedo no chão para pôr. Você tem %d." % n) if n > 0 else "%s Compre um lote para começar." % c.texto, true, id)
	else:
		var ruim := _impede(id, _q)
		painel.mostrar(&"por", ruim if ruim != "" else c.texto, ruim == "", id, _gira(id))


func _gira(qual: String) -> bool:
	return qual == "esteira" or mundo.ajustes.construcao(qual).tipo == "enfeite"


## Por que nao cabe. Quem esta mudando de lugar nao atrapalha a si mesmo.
func _impede(qual: String, q: Vector2i, ela := {}) -> String:
	if ela.is_empty():
		return mundo.impede(qual, q)
	mundo.obras.tirar(ela.q)
	var r := mundo.impede(qual, q)
	mundo.obras.devolver(ela, ela.q)
	return r


func _perto_que_cabe(q: Vector2i, c: Construcao) -> Vector2i:
	var melhor := q
	var menor := INF
	for y in range(-6, 7):
		for x in range(-8, 9):
			var p := q + Vector2i(x, y)
			var d := Vector2(x, y).length()
			if d < menor and mundo.impede(c.id, p) == "":
				menor = d
				melhor = p
	return melhor


func _lado() -> Vector2i:
	if _movendo.x >= 0:
		return mundo.obras.em(_movendo).lado
	var c := mundo.ajustes.construcao(id)
	return Vector2i.ONE * c.lado if c != null else Vector2i.ONE


## Ha uma previa solta no chao, esperando confirmar?
func _com_previa() -> bool:
	var c := mundo.ajustes.construcao(id)
	return _movendo.x >= 0 or (c != null and c.lado > 0 and not c.riscar)


func _refazer_previa() -> void:
	for f in _previa.get_children():
		_previa.remove_child(f)
		f.queue_free()
	var qual := id
	if _movendo.x >= 0:
		qual = mundo.obras.em(_movendo).id
	if _com_previa():
		var o := {id = qual, q = _q, lado = _lado(), giro = _giro, rachada = false}
		var partes := Oficina.partes(o)
		for x: Array in [["moinho", "Moinho_pas", "Moinho", "pas"], ["besta", "Besta_topo_0", "Besta", "topo"], ["irrigador", "Irrigador_cabeca", "Irrigador", "cabeca"], ["catavento", "Catavento_pas", "Catavento", "pas"]]:
			if x[0] == qual:
				partes.append([x[1], Transform3D(Basis.IDENTITY, oficina.ponto(x[2], x[3]))])
		for x: Array in partes:
			var no := MeshInstance3D.new()
			no.mesh = _aneis.malhas.get(x[0])
			no.transform = x[1]
			no.material_override = _tinta
			_previa.add_child(no)
	_por_previa()
	_mostrar_alcances()


func _por_previa() -> void:
	var c := Obras.meio_de(_q, _lado())
	_previa.position = Vector3(c.x, 0.04, c.y)
	var qual: String = mundo.obras.em(_movendo).id if _movendo.x >= 0 else id
	if _com_previa():
		var bom := _impede(qual, _q, mundo.obras.em(_movendo) if _movendo.x >= 0 else {}) == ""
		_tinta.set_shader_parameter(&"tinta", Color(Estilo.VERDE, 0.72) if bom else Color(Estilo.CORAL, 0.72))
	_anel.visible = qual in ["besta", "irrigador"] and _com_previa()
	_anel.position = Vector3(c.x, 0.06, c.y)
	_anel.scale = Vector3.ONE * (mundo.ajustes.alcance_besta if qual == "besta" else mundo.ajustes.alcance_irriga)


## Na aba de defesa, o alcance de todas as bestas que ja estao no chao.
func _mostrar_alcances() -> void:
	_aneis.comecar()
	if painel.aba == "defesa":
		for o in mundo.obras.todas("besta"):
			if o.q == _movendo:
				continue
			var c := Obras.meio(o)
			_aneis.por("Alcance", Transform3D(Basis.from_scale(Vector3(mundo.ajustes.alcance_besta, 1, mundo.ajustes.alcance_besta)), Vector3(c.x, 0.05, c.y)))
	_aneis.terminar()


func _pintar_chao() -> void:
	for y in Grade.TAMANHO.y:
		for x in Grade.TAMANHO.x:
			var q := Vector2i(x, y)
			_ocupado.set_pixel(x, y, Color.WHITE if not mundo.grade.livre(q) or mundo.obras.tem(q) or mundo.cultivos.tem(q) else Color.BLACK)
	_textura.update(_ocupado)


# ------------------------------------------------------------------ dedos
func tocar(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			_dedos[e.index] = e.position
			if _dedos.size() == 1:
				_encostou(e.position)
			else:
				# dois dedos: sempre camera. O que o primeiro pos sem querer volta para a mao
				if _arrasta == &"riscar" and _riscados.size() == 1:
					mundo.retirar(_riscados[0])
				_arrasta = &"camera"
		elif _dedos.has(e.index):
			_dedos.erase(e.index)
			if _dedos.is_empty():
				if not e.canceled and e.position.distance_to(_comeco) < TOQUE and _arrasta in [&"", &"camera", &"previa"]:
					_tocou_em(ambiente.no_chao(e.position))
				_arrasta = &""
				_ultimo = Vector2i(-1, -1)
	elif e is InputEventScreenDrag and _dedos.has(e.index):
		var antes: Vector2 = _dedos[e.index]
		_dedos[e.index] = e.position
		_arrastou(antes, e.position)


func _encostou(p: Vector2) -> void:
	_comeco = p
	_riscados.clear()
	var chao := ambiente.no_chao(p)
	var c := mundo.ajustes.construcao(id)
	if id == "guardar":
		_arrasta = &"tirar"
		_tirar_em(Grade.quadrado(chao))
	elif c != null and c.riscar and _movendo.x < 0 and mundo.economia.pecas[id] > 0:
		_arrasta = &"riscar"
		_riscar(Grade.quadrado(chao))
	elif _com_previa() and Obras.meio_de(_q, _lado()).distance_to(chao) < PEGA:
		_arrasta = &"previa"
		_pega = Grade.centro(_q) - chao
	else:
		_arrasta = &"camera"


func _arrastou(antes: Vector2, agora: Vector2) -> void:
	match _arrasta:
		&"camera":
			_levar_camera(_camera + (ambiente.no_chao(antes) - ambiente.no_chao(agora)) / _dedos.size())
		&"previa":
			_levar_previa(Grade.quadrado(ambiente.no_chao(agora) + _pega))
		&"riscar", &"tirar":
			# o dedo rapido pula quadrados: passa por todos do caminho
			var a := ambiente.no_chao(antes)
			var b := ambiente.no_chao(agora)
			var n := ceili(a.distance_to(b) / 0.3)
			for i in range(1, n + 1):
				var q := Grade.quadrado(a.lerp(b, float(i) / n))
				if _arrasta == &"riscar":
					_riscar(q)
				else:
					_tirar_em(q)


func _levar_previa(q: Vector2i) -> void:
	if q == _q:
		return
	_q = q.clamp(Vector2i.ZERO, Grade.TAMANHO - _lado())
	_por_previa()
	_falar()


func _tocou_em(p: Vector2) -> void:
	var q := Grade.quadrado(p)
	if _com_previa():
		_levar_previa(q)
		return
	if id != "":
		return
	var o := mundo.obras.em(q)
	if o.is_empty() or Obras.fixa(o):
		_escolhida = Vector2i(-1, -1)
	else:
		_escolhida = o.q
		fez.emit(&"escolher")
	_falar()


## Um quadrado do risco. A esteira anterior vira para apontar para este.
func _riscar(q: Vector2i) -> void:
	if q == _ultimo:
		return
	var de := _ultimo
	var passo := q - de
	if de.x >= 0 and absi(passo.x) + absi(passo.y) == 2 and passo.x != 0 and passo.y != 0:
		_riscar(de + Vector2i(passo.x, 0))      # cortou na diagonal: faz a quina
		de = _ultimo
		passo = q - de
	var vizinho := de.x >= 0 and absi(passo.x) + absi(passo.y) == 1
	var giro := Obras.DIRECOES.find(passo) if vizinho else -1
	var ja := mundo.obras.id_em(q)
	if id == "esteira" and vizinho and mundo.obras.id_em(de) == "esteira" and mundo.obras.em(de).giro != giro:
		mundo.girar(de, giro)
	if ja == id:
		if de.x < 0 and id == "esteira":        # um toque numa esteira que ja existe: gira
			mundo.girar(q)
			fez.emit(&"girar")
		_ultimo = q
		return
	if ja != "" or mundo.impede(id, q) != "":
		if not vizinho or ja == "":
			_ultimo = q if ja != "" else _ultimo
		else:
			_ultimo = q                         # chegou numa maquina ou no caixote: a anterior ja aponta para ela
		return
	if mundo.economia.pecas[id] <= 0:
		_falar()
		return
	mundo.construir(id, q, giro if giro >= 0 else _giro_do_comeco(q))
	fez.emit(&"construir")
	_riscados.append(q)
	_ultimo = q
	_falar()


## A primeira esteira ja nasce saindo da maquina ou do caixote em que encosta.
func _giro_do_comeco(q: Vector2i) -> int:
	for d in 4:
		var o := mundo.obras.em(q - Obras.DIRECOES[d])
		if mundo.producao.e_maquina(o) or (not o.is_empty() and o.id == Obras.CAIXOTE):
			return d
	return 0


func _tirar_em(q: Vector2i) -> void:
	if q == _ultimo:
		return
	_ultimo = q
	if mundo.retirar(q):
		fez.emit(&"remover")


# ------------------------------------------------------------------ botoes
func _confirmar() -> void:
	var c := mundo.ajustes.construcao(id)
	if _movendo.x >= 0:
		if mundo.mover(_movendo, _q, _giro):
			fez.emit(&"construir")
			_escolher("")
		return
	if c == null:
		return
	if c.riscar or c.lado == 0:
		if mundo.comprar_peca(id):
			fez.emit(&"comprar")
		_falar()
		return
	if mundo.impede(id, _q) != "" or (mundo.economia.pecas[id] == 0 and not mundo.comprar_peca(id)):
		return
	mundo.construir(id, _q, _giro)
	fez.emit(&"construir")
	# enfeite e besta costumam vir em serie; maquina, uma de cada vez
	if mundo.economia.pecas[id] > 0:
		_escolher(id)
	else:
		_escolher("")


func _girar() -> void:
	fez.emit(&"girar")
	if _com_previa():
		_giro = (_giro + 1) % 4
		_refazer_previa()
	elif _escolhida.x >= 0:
		mundo.girar(_escolhida)


func _guardar() -> void:
	if _escolhida.x >= 0 and mundo.retirar(_escolhida):
		fez.emit(&"remover")
	_escolhida = Vector2i(-1, -1)
	_falar()


func _mover() -> void:
	if _escolhida.x < 0:
		return
	_movendo = _escolhida
	_escolhida = Vector2i(-1, -1)
	_q = _movendo
	_giro = mundo.obras.em(_movendo).giro
	_refazer_previa()
	_falar()
