class_name Construir
extends Node3D
## O modo de construir: o que o dedo faz no chao, a previa e a camera. O jogo fica parado enquanto isso.
## Um dedo na previa arrasta a previa, em qualquer outro lugar leva a camera. Esteira, cerca e caminho se riscam com o dedo;
## qualquer enfeite tambem, quando a pessoa liga "Em fila".

signal fechou

const PEGA := 1.6                               ## metros: perto disso o dedo pega a previa
const LINHAS := 8                               ## do quadriculado, por quadro
const TOQUE := 16.0                             ## pontos da tela: menos que isso foi toque, e nao arrasto

var painel := PainelConstruir.new()
var mundo: Mundo
var ambiente: Ambiente
var oficina: Oficina
var aberto := false
var id := ""                                    ## o que esta na mao, "guardar" ou nada
var _da_loja := false                           ## a peca da mao veio da loja: desistir volta para la
var _q := Grade.NADA                      ## onde esta a previa
var _giro := 0
var _cor := -1                                  ## tinta da previa: -1 e a de fabrica
var _fila := false                              ## por varias iguais arrastando
var _rumo := Vector2i.ZERO                      ## da ultima posta para a penultima: a proxima previa segue nessa direcao
var _posta := Grade.NADA                        ## a ultima posta
var _movendo := Grade.NADA                ## obra que esta mudando de lugar
var _escolhida := Grade.NADA
var _camera := Vector2.ZERO
var _dedos: Dictionary[int, Vector2] = {}
var _comeco := Vector2.ZERO
var _arrasta := &""                             ## o que o dedo esta fazendo: camera, previa, riscar, tirar
var _pega := Vector2.ZERO
var _ultimo := Grade.NADA                 ## ultimo quadrado riscado
var _riscados: Array[Vector2i] = []             ## postos por este dedo
var _girada := {}                               ## a esteira que este toque girou, e como ela estava: {q, giro}
var _previa := Node3D.new()
var _anel: MeshInstance3D
var _aneis := Lotes.new()
var _chao := MeshInstance3D.new()
var _ocupado := Image.create_empty(Grade.TAMANHO.x, Grade.TAMANHO.y, false, Image.FORMAT_L8)
var _textura: ImageTexture
var _linha := 9999                              ## a proxima do quadriculado a pintar
var _tinta := ShaderMaterial.new()              ## da previa
var _piso := MeshInstance3D.new()               ## o quadrado embaixo do que esta escolhido
var _cor_piso := ShaderMaterial.new()
var _alcance := ShaderMaterial.new()
var _cenario: Cenario                           ## ate onde a camera vai: cresce com as terras


func montar(de: Mundo, amb: Ambiente, ofi: Oficina, cenario: Cenario) -> void:
	mundo = de
	ambiente = amb
	oficina = ofi
	_cenario = cenario
	painel.montar(mundo)
	painel.escolheu.connect(_escolher)
	painel.confirmou.connect(_confirmar)
	painel.cancelou.connect(_desistir)
	painel.quis_loja.connect(_abrir_loja)
	painel.loja.saiu.connect(fechar)
	painel.loja.arrumou.connect(_ao_chao)
	painel.loja.levou.connect(func(qual: String) -> void:
		_ao_chao(qual)
		_da_loja = true)
	painel.loja.comprou.connect(func(qual: String) -> void:
		if mundo.comprar_peca(qual):
			painel.loja.festejar()
		else:
			painel.loja.negar())
	painel.girou.connect(_girar)
	painel.guardou.connect(_guardar)
	painel.moveu.connect(_mover)
	painel.saiu.connect(fechar)
	painel.tocou.connect(tocar)
	painel.pintou.connect(_pintar)
	painel.enfileirou.connect(func(sim: bool) -> void: _fila = sim; _falar())
	_tinta.shader = load("res://interface/fazenda_previa.gdshader")
	_alcance.shader = load("res://visual/fantasma.gdshader")
	_alcance.set_shader_parameter(&"tinta", Color(Estilo.VERDE, 0.5))
	_cor_piso.shader = load("res://interface/fazenda_piso.gdshader")
	var quadro := PlaneMesh.new()
	quadro.size = Vector2.ONE
	_piso.mesh = quadro
	_piso.material_override = _cor_piso
	_piso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_piso)
	add_child(_previa)
	_aneis.malhas = oficina._paradas.malhas
	_aneis.sombra = false
	add_child(_aneis)
	_anel = MeshInstance3D.new()
	_anel.mesh = _aneis.malhas.get("Alcance")
	_anel.material_override = _alcance
	_anel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anel)
	var plano := PlaneMesh.new()
	plano.size = Vector2(Grade.TAMANHO)
	_chao.mesh = plano
	var meio := Obras.meio_de(Grade.ORIGEM, Grade.TAMANHO)
	_chao.position = Vector3(meio.x, 0.035, meio.y)
	_chao.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_textura = ImageTexture.create_from_image(_ocupado)
	var m := ShaderMaterial.new()
	m.shader = load("res://visual/quadricula.gdshader")
	m.set_shader_parameter(&"ocupado", _textura)
	m.set_shader_parameter(&"tamanho", Vector2(Grade.TAMANHO))
	_chao.material_override = m
	add_child(_chao)
	mundo.mudou_obra.connect(func(q: Vector2i) -> void: if aberto: _repintar_perto(q))
	hide()


## Abre na loja. Com `ja`, a peca ja vai para a mao, se der para por; senao a loja abre nela, com o motivo.
func abrir(onde: Vector2, aba := "", ja := "") -> void:
	aberto = true
	_camera = onde
	_dedos.clear()
	_linha = 0
	show()
	var c := mundo.ajustes.construcao(ja)
	if c != null and _no_chao(c) and _tem_mais(ja):
		_ao_chao(ja)
	else:
		_abrir_loja(aba, ja)


## A loja, sem nada na mao.
func _abrir_loja(aba := "", ja := "") -> void:
	_escolher("")
	painel.abrir_loja(aba, ja)


func _ao_chao(qual := "") -> void:
	painel.ir_ao_chao()
	_escolher(qual)


## Largou o que tinha na mao: volta um passo, para onde a pegou.
func _desistir() -> void:
	if _da_loja:
		_abrir_loja()
	else:
		_escolher("")


## O botao de voltar do celular. Falso se so resta fechar tudo.
func voltar() -> bool:
	if painel.loja.visible or (id == "" and _movendo == Grade.NADA and _escolhida == Grade.NADA):
		return false
	_desistir()
	return true


func fechar() -> void:
	_escolher("")
	aberto = false
	hide()
	painel.largar()
	fechou.emit()


func _process(delta: float) -> void:
	if not aberto:
		return
	if _linha < Grade.TAMANHO.y:
		for i in LINHAS:
			_pintar_linha(_linha + i)
		_linha += LINHAS
		_textura.update(_ocupado)
	# com a peca na mao, olha um pouco para baixo: a previa sobe e a barra nao a esconde
	ambiente.olhar(_camera + (Vector2(0, 1.0) if _com_previa() else Vector2.ZERO), delta)
	if _arrasta in [&"riscar", &"tirar"] and _dedos.size() == 1:
		_empurrar_camera(delta)


## Riscando perto da beirada da tela, a camera acompanha.
func _empurrar_camera(delta: float) -> void:
	var tela := get_viewport().get_visible_rect().size
	var p: Vector2 = _dedos.values()[0]
	var v := Vector2(signf(p.x - tela.x * 0.5) if absf(p.x / tela.x - 0.5) > 0.42 else 0.0, signf(p.y - tela.y * 0.5) if absf(p.y / tela.y - 0.45) > 0.38 else 0.0)
	_levar_camera(_camera + v * 5.0 * delta)


func _levar_camera(p: Vector2) -> void:
	_camera = p.clamp(_cenario.passeio.position + Vector2(3, 1), _cenario.passeio.end - Vector2(3, 1))


# ------------------------------------------------------------------ escolher
func _escolher(novo: String) -> void:
	var c := mundo.ajustes.construcao(novo)
	_da_loja = false
	if novo != id:
		_cor = -1
		_giro = 0
		_fila = false
	id = novo
	_rumo = Vector2i.ZERO
	_posta = Grade.NADA
	_movendo = Grade.NADA
	_escolhida = Grade.NADA
	if c != null and not c.riscar:
		_q = _perto_que_cabe(Grade.quadrado(_camera) + Vector2i(2, 0), c)   # do lado, e nao em cima do heroi
	_refazer_previa()
	_falar()


## Movel vai para dentro de casa e melhoria nao tem lugar: esses so se compram.
static func _no_chao(c: Construcao) -> bool:
	return c.lado > 0 and c.tipo != "movel"


## O que a pessoa tem na mao, ou pode comprar agora.
func _tem_mais(qual: String) -> bool:
	return mundo.economia.pecas.get(qual, 0) > 0 or mundo.falta_para(qual) == ""


func _falar() -> void:
	var c := mundo.ajustes.construcao(id)
	if _movendo != Grade.NADA:
		var o := mundo.obras.em(_movendo)
		var ruim := _impede(o.id, _q, o)
		painel.mostrar(&"mover", ruim if ruim != "" else "Arraste até o lugar novo. Mover é de graça.", ruim == "", o.id, _gira(o.id))
	elif _escolhida != Grade.NADA:
		var o := mundo.obras.em(_escolhida)
		painel.mostrar(&"escolhida", mundo.por_que_nao_retirar(o.q) if o.rachada else "", true, o.id, _gira(o.id), mundo.pode_pintar(o.q), o.cor)
	elif id == "guardar":
		painel.mostrar(&"guardar", "Passe o dedo no que quer tirar. A peça volta para a sua mão.")
	elif c == null:
		painel.mostrar(&"", "")
	elif c.riscar or _fila:
		var n: int = mundo.economia.pecas[id]
		var frase := "Arraste um dedo no chão para pôr. Com dois dedos você move o mapa."
		if n == 0:
			frase = mundo.falta_para(id) if not _tem_mais(id) else ("Arraste o dedo no chão: vêm %d por vez." % c.lote if c.lote > 1 else "Arraste o dedo no chão para pôr várias.")
		painel.mostrar(&"riscar" if c.riscar else &"fila", frase, mundo.falta_para(id) == "", id, _gira(id) and not c.riscar, _pinta(c), _cor)
	else:
		var ruim := _impede(id, _q)
		if ruim == "" and not _tem_mais(id):
			ruim = mundo.falta_para(id)
		painel.mostrar(&"por", ruim if ruim != "" else c.texto, ruim == "", id, _gira(id), _pinta(c), _cor)


func _pinta(c: Construcao) -> bool:
	return c.cores or c.mora != ""


func _gira(qual: String) -> bool:
	return mundo.ajustes.construcao(qual).tipo in ["enfeite", "vila"] or qual == "esteira"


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
	if _movendo != Grade.NADA:
		return mundo.obras.em(_movendo).lado
	var c := mundo.ajustes.construcao(id)
	return Vector2i.ONE * c.lado if c != null else Vector2i.ONE


## Ha uma previa solta no chao, esperando confirmar?
func _com_previa() -> bool:
	var c := mundo.ajustes.construcao(id)
	return _movendo != Grade.NADA or (c != null and not c.riscar and not _fila)


func _na_previa() -> String:
	return mundo.obras.em(_movendo).id if _movendo != Grade.NADA else id


## A peca inteira, com o que se mexe no lugar, girada e na cor escolhida.
func _refazer_previa() -> void:
	for f in _previa.get_children():
		_previa.remove_child(f)
		f.queue_free()
	if _com_previa():
		var qual := _na_previa()
		_tinta.set_shader_parameter(&"tom", PecaInteira.cor_da_obra(qual, _cor if _movendo == Grade.NADA else mundo.obras.em(_movendo).cor))
		for x: Array in PecaInteira.partes(qual, _giro, _lado().x):
			var no := MeshInstance3D.new()
			no.mesh = Acervo.malha(x[0])
			no.transform = x[1]
			no.material_override = _tinta
			_previa.add_child(no)
	_por_previa()
	_mostrar_alcances()


func _por_previa() -> void:
	var c := Obras.meio_de(_q, _lado())
	_previa.position = Vector3(c.x, 0.04, c.y)
	var qual := _na_previa()
	var com := _com_previa()
	var alvo := mundo.obras.em(_escolhida) if _escolhida != Grade.NADA and not com else {}
	if com:
		var bom := _impede(qual, _q, mundo.obras.em(_movendo) if _movendo != Grade.NADA else {}) == ""
		_tinta.set_shader_parameter(&"cabe", 1.0 if bom else 0.0)
		_marcar_piso(c, _lado(), Estilo.VERDE if bom else Estilo.CORAL)
	elif not alvo.is_empty():
		_marcar_piso(Obras.meio(alvo), alvo.lado, VilaPecas.OURO)
	_piso.visible = com or not alvo.is_empty()
	_anel.visible = qual in ["besta", "irrigador"] and com
	_anel.position = Vector3(c.x, 0.06, c.y)
	_anel.scale = Vector3.ONE * (mundo.ajustes.alcance_besta if qual == "besta" else mundo.ajustes.alcance_irriga)


func _marcar_piso(onde: Vector2, lado: Vector2i, cor: Color) -> void:
	_piso.position = Vector3(onde.x, 0.05, onde.y)
	_piso.scale = Vector3(lado.x, 1, lado.y)
	_cor_piso.set_shader_parameter(&"cor", cor)
	_cor_piso.set_shader_parameter(&"lado", Vector2(lado))


## Com uma defesa na mao, o alcance de todas as bestas que ja estao no chao.
func _mostrar_alcances() -> void:
	_aneis.comecar()
	var c := mundo.ajustes.construcao(_na_previa()) if _com_previa() else null
	if c != null and c.tipo == "defesa":
		for o in mundo.obras.todas("besta"):
			if o.q == _movendo:
				continue
			var p := Obras.meio(o)
			_aneis.por("Alcance", Transform3D(Basis.from_scale(Vector3(mundo.ajustes.alcance_besta, 1, mundo.ajustes.alcance_besta)), Vector3(p.x, 0.05, p.y)))
	_aneis.terminar()


## O quadriculado inteiro sao 3072 quadrados: ao abrir vai um pedaco por quadro, e ate la vale o da ultima vez.
func _pintar_linha(y: int) -> void:
	for x in Grade.TAMANHO.x if y < Grade.TAMANHO.y else 0:
		_pintar_quadrado(Vector2i(x, y))


func _pintar_quadrado(p: Vector2i) -> void:
	var q := p + Grade.ORIGEM
	_ocupado.set_pixelv(p, Color.WHITE if not mundo.cabe(q) or mundo.obras.tem(q) or mundo.cultivos.tem(q) else Color.BLACK)


## Uma obra entrou, saiu ou mudou: so o pedaco dela.
func _repintar_perto(q: Vector2i) -> void:
	var r := Rect2i(q - Grade.ORIGEM - Vector2i.ONE, Vector2i.ONE * 6).intersection(Rect2i(Vector2i.ZERO, Grade.TAMANHO))
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			_pintar_quadrado(Vector2i(x, y))
	_textura.update(_ocupado)


# ------------------------------------------------------------------ dedos
func tocar(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			_dedos[e.index] = e.position
			if _dedos.size() == 1:
				_encostou(e.position)
				painel.recolher(_arrasta in [&"riscar", &"tirar", &"previa"])
			else:
				# dois dedos: sempre camera. O que o primeiro pos sem querer volta para a mao
				if _arrasta == &"riscar" and _riscados.size() == 1:
					mundo.retirar(_riscados[0])
				if _arrasta == &"riscar" and not _girada.is_empty():
					mundo.girar(_girada.q, _girada.giro)
				_girada = {}
				_arrasta = &"camera"
				painel.recolher(false)
		elif _dedos.has(e.index):
			_dedos.erase(e.index)
			if _dedos.is_empty():
				if not e.canceled and e.position.distance_to(_comeco) < TOQUE and _arrasta in [&"", &"camera", &"previa"]:
					_tocou_em(ambiente.no_chao(e.position))
				_arrasta = &""
				_ultimo = Grade.NADA
				painel.recolher(false)
	elif e is InputEventScreenDrag and _dedos.has(e.index):
		var antes: Vector2 = _dedos[e.index]
		_dedos[e.index] = e.position
		_arrastou(antes, e.position)


func _encostou(p: Vector2) -> void:
	_comeco = p
	_riscados.clear()
	_girada = {}
	var chao := ambiente.no_chao(p)
	var c := mundo.ajustes.construcao(id)
	if id == "guardar":
		_arrasta = &"tirar"
		_tirar_em(Grade.quadrado(chao))
	elif c != null and (c.riscar or _fila) and _movendo == Grade.NADA and _tem_mais(id):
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
	_q = q.clamp(Grade.ORIGEM, Grade.FIM - _lado())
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
		_escolhida = Grade.NADA
	else:
		_escolhida = o.q
		Som.tocar("escolher", -4.0)
	_por_previa()
	_falar()


## Um quadrado do risco. A esteira anterior vira para apontar para este.
func _riscar(q: Vector2i) -> void:
	if q == _ultimo:
		return
	var c := mundo.ajustes.construcao(id)
	if not c.riscar:
		_enfileirar(q, c)
		return
	var de := _ultimo
	var passo := q - de
	if de != Grade.NADA and absi(passo.x) + absi(passo.y) == 2 and passo.x != 0 and passo.y != 0:
		_riscar(de + Vector2i(passo.x, 0))      # cortou na diagonal: faz a quina
		de = _ultimo
		passo = q - de
	var vizinho := de != Grade.NADA and absi(passo.x) + absi(passo.y) == 1
	var giro := Obras.DIRECOES.find(passo) if vizinho else -1
	var ja := mundo.obras.id_em(q)
	if id == "esteira" and vizinho and mundo.obras.id_em(de) == "esteira" and mundo.obras.em(de).giro != giro:
		mundo.girar(de, giro)
	if ja == id:
		if de == Grade.NADA and id == "esteira":        # um toque numa esteira que ja existe: gira
			_girada = {q = q, giro = mundo.obras.em(q).giro}
			mundo.girar(q)
		else:
			_girada = {}                        # o risco seguiu em frente: ja nao e um toque
		_ultimo = q
		return
	if ja != "" or mundo.impede(id, q) != "":
		if not vizinho or ja == "":
			_ultimo = q if ja != "" else _ultimo
		else:
			_ultimo = q                         # chegou numa maquina ou no caixote: a anterior ja aponta para ela
		return
	# a esteira olha para onde anda; a cerquinha, para o lado do risco
	var deita := c.tipo == "enfeite" and giro >= 0 and giro % 2 == 1
	if _por_uma(q, (giro if giro >= 0 else _giro_do_comeco(q)) if id == "esteira" else int(deita)):
		if deita and _riscados.size() == 2:
			mundo.girar(_riscados[0], 1)        # so agora se sabe para que lado o risco vai
		_ultimo = q


## Enfeite que nao se risca: um do lado do outro, sem encavalar.
func _enfileirar(q: Vector2i, c: Construcao) -> void:
	var canto := q - Vector2i.ONE * ((c.lado - 1) / 2)
	_ultimo = q
	if mundo.impede(id, canto) == "":
		_por_uma(canto, _giro)


## Poe uma na conta da mao, comprando mais quando acaba, e pinta se for o caso.
func _por_uma(q: Vector2i, giro: int) -> bool:
	if mundo.economia.pecas[id] <= 0 and mundo.ajustes.construcao(id).tipo != "vila" and not mundo.comprar_peca(id):
		if _arrasta == &"riscar":
			_arrasta = &"acabou"                # este dedo nao poe mais nada, e nem leva a camera
			Som.tocar("erro", -6.0)
		_falar()
		return false
	if not mundo.construir(id, q, giro):
		return false
	if _cor >= 0 and not mundo.pintar(q, _cor):
		_cor = -1                               # acabou a tinta
		painel.sem_tinta()
	_riscados.append(q)
	_falar()
	return true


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
	if mundo.obras.tem(q) and not mundo.retirar(q):
		painel.mostrar(&"guardar", mundo.por_que_nao_retirar(q))
		Som.tocar("erro", -6.0)


# ------------------------------------------------------------------ botoes
func _confirmar() -> void:
	var c := mundo.ajustes.construcao(id)
	if _movendo != Grade.NADA:
		if mundo.mover(_movendo, _q, _giro):
			_escolher("")
		return
	if c == null:
		return
	if c.riscar or _fila:
		if mundo.comprar_peca(id):
			painel.comprou()
		_falar()
		return
	if mundo.impede(id, _q) != "" or not _por_uma(_q, _giro):
		return
	# enfeite e besta costumam vir em serie: a proxima ja aparece do lado; maquina e casa, uma de cada vez
	if _tem_mais(id) and c.tipo in ["enfeite", "defesa"]:
		_proxima(c)
	else:
		_escolher("")


## A previa pula para o lugar seguinte, na mesma direcao das duas ultimas.
func _proxima(c: Construcao) -> void:
	if _posta != Grade.NADA:
		_rumo = _q - _posta
	_posta = _q
	var passo := _rumo if _rumo != Vector2i.ZERO and maxi(absi(_rumo.x), absi(_rumo.y)) <= 6 else Vector2i(c.lado, 0)
	_q = _perto_que_cabe((_q + passo).clamp(Grade.ORIGEM, Grade.FIM - _lado()), c)
	_refazer_previa()
	_falar()


func _girar() -> void:
	if _com_previa() or _fila:
		_giro = (_giro + 1) % 4
		_refazer_previa()
		Som.tocar("girar")
	elif _escolhida != Grade.NADA:
		mundo.girar(_escolhida)


func _pintar(cor: int) -> void:
	if _escolhida != Grade.NADA:
		if mundo.obras.em(_escolhida).cor != cor and not mundo.pintar(_escolhida, cor):
			painel.sem_tinta()
	elif cor >= 0 and mundo.economia.total("tinta") == 0:
		painel.sem_tinta()
	else:
		_cor = cor
		_refazer_previa()
	_falar()


func _guardar() -> void:
	if _escolhida != Grade.NADA:
		var porque := mundo.por_que_nao_retirar(_escolhida)
		if porque != "":
			painel.mostrar(&"escolhida", porque, true, mundo.obras.em(_escolhida).id, _gira(mundo.obras.em(_escolhida).id))
			Som.tocar("erro", -6.0)
			return
		mundo.retirar(_escolhida)
	_escolhida = Grade.NADA
	_por_previa()
	_falar()


func _mover() -> void:
	if _escolhida == Grade.NADA:
		return
	_movendo = _escolhida
	_escolhida = Grade.NADA
	_q = _movendo
	_giro = mundo.obras.em(_movendo).giro
	_refazer_previa()
	_falar()
