class_name MovelPainel
extends VilaTela
## Arrumar a casa: na direita, o que da para por; no quarto, o dedo leva cada movel. Nada se perde: guardar volta para a mao,
## e desfazer volta um passo de cada vez.

const LARGO := 540.0                            ## o painel da direita
const TOQUE := 16.0                             ## menos que isso foi toque, e nao arrasto
const PEGA := 0.85                              ## metros em volta da peca que esta na mao

var arrumar_casa: MovelArrumar
var casa: PorDentro
var aba := &"moveis"
var na_mao := {}                                ## {id, q, giro, de: o movel que mudou de lugar, ou vazio}
var escolhido := {}                             ## o movel selecionado no quarto
var _abas: Dictionary[StringName, Button] = {}
var _lista: ScrollContainer
var _corpo := MarginContainer.new()
var _cartoes: Dictionary[String, Button] = {}
var _painel: PanelContainer
var _frase := VilaPecas.texto("", 30)
var _balao: PanelContainer
var _botoes := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
var _bolotas: Array[CriarBolota] = []
var _tintas: Label
var _desfazer: Button
var _pronto: Button
var _acoes: Dictionary[StringName, Button] = {}
var _comeco := Vector2.INF
var _dedo := -1
var _arrastou := false
var _pega := Vector2.ZERO
var _calma := CriarCalma.new()                  ## o que mudou embaixo do dedo
var _calma_botoes := CriarCalma.new()           ## tocou num movel do quarto: so os botoes que apareceram esperam


func casa_de(d: PorDentro) -> void:
	casa = d


func montar(de: Mundo) -> void:
	super(de)
	add_child(_calma)
	add_child(_calma_botoes)
	arrumar_casa = MovelArrumar.new(de)
	_painel = VilaPecas.painel(Estilo.CREME, 16)
	_painel.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	_painel.offset_left = -LARGO
	area.add_child(_painel)
	var v := VilaPecas.coluna(10)
	_painel.add_child(v)
	var topo := VilaPecas.linha(10)
	v.add_child(topo)
	for x: Array in [[&"moveis", "sofa", "Móveis"], [&"parede", "movel_papel", "Parede"], [&"piso", "movel_piso", "Piso"]]:
		var b := VilaPecas.cartao(Vector2(140, 96), Estilo.CREME, 26)
		var c := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
		VilaPecas.cheio(c, Vector4(2, 4, 2, 8))
		var i := Estilo.icone(x[1], 52)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(i)
		c.add_child(VilaPecas.ao_meio(Estilo.rotulo(x[2], 25)))
		b.add_child(c)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.visible = x[0] == &"moveis" or arrumar_casa.casa.get(&"papel") != null
		b.pressed.connect(_ver.bind(x[0]))
		topo.add_child(b)
		_abas[x[0]] = b
	topo.visible = arrumar_casa.casa.get(&"papel") != null
	_corpo.mouse_filter = Control.MOUSE_FILTER_PASS
	_lista = VilaPecas.rolagem(_corpo)
	v.add_child(_lista)

	var baixo := VilaPecas.linha(12)
	v.add_child(baixo)
	_desfazer = VilaPecas.botao("Desfazer", "desfazer", Estilo.CREME, 0, 27)
	_desfazer.pressed.connect(_voltar_um)
	baixo.add_child(VilaPecas.esticar(_desfazer))
	_pronto = VilaPecas.botao("Pronto", "confirmar", Estilo.VERDE)
	_pronto.pressed.connect(sair)
	baixo.add_child(VilaPecas.esticar(_pronto))

	var pe := VilaPecas.coluna(12, BoxContainer.ALIGNMENT_END)
	pe.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	pe.offset_right = -LARGO - 20.0
	pe.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(pe)
	_balao = VilaPecas.painel(VilaPecas.PAPEL, 24, 28, 6)
	_balao.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_balao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_balao.add_child(VilaPecas.ao_meio(_frase))
	pe.add_child(_balao)
	pe.add_child(_botoes)
	for x: Array in [[&"girar", "Girar", "girar", Estilo.CREME], [&"cor", "Cor", "movel_cor", Estilo.CREME], [&"guardar", "Guardar", "movel_guardar", Estilo.CREME], [&"deixar", "Deixar", "cancelar", Estilo.CREME],
			[&"por", "Pôr aqui", "", Estilo.VERDE]]:
		var b := VilaPecas.botao(x[1], x[2], x[3])
		b.pressed.connect(_apertou.bind(x[0]))
		b.mouse_filter = Control.MOUSE_FILTER_STOP # senao o toque tambem vai para o quarto, que esta atras
		_botoes.add_child(b)
		_acoes[x[0]] = b
	_calma_botoes.so_em = _botoes
	gui_input.connect(_encostou)


## Quantos pontos da tela o painel cobre na direita: a camera centraliza o quarto no que sobra.
func sobra() -> float:
	return size.x - _painel.global_position.x


func abrir(dados := {}) -> void:
	super(dados)
	_calma.comecar()
	arrumar_casa.esquecer()
	largar()
	Som.tocar("abrir", -4.0)
	casa.previa.show()
	casa.recolher(true)
	_ver(&"moveis")
	VilaPecas.entrar(_painel)
	_dizer("Toque num móvel da lista, ou arraste os do quarto.")


## Embaixo do "Pronto" fica o botao grande da fazenda.
func sair(o_que: Control = area) -> void:
	_calma.comecar()
	super(o_que)


func limpar() -> void:
	super()
	largar()
	if casa != null and casa.previa != null:
		casa.previa.hide()
		casa.recolher(false)


func voltar() -> bool:
	if not na_mao.is_empty() or not escolhido.is_empty():
		largar()
		return true
	return super()


# ------------------------------------------------------------------ a lista
func _ver(qual: StringName) -> void:
	aba = qual
	_dizer("")
	if qual != &"cor":
		largar()
	for k in _abas:
		VilaPecas.pintar_cartao(_abas[k], VilaPecas.MEL if k == qual else Estilo.CREME, 26, Estilo.CORAL if k == qual else Color.TRANSPARENT)
	VilaPecas.esvaziar(_corpo)
	_cartoes.clear()
	_lista.scroll_vertical = 0
	match qual:
		&"moveis": _corpo.add_child(_moveis())
		&"parede": _corpo.add_child(_estampas(&"papel", MovelQuarto.PAPEIS))
		&"piso": _corpo.add_child(_estampas(&"piso", MovelQuarto.PISOS))
		&"cor": _corpo.add_child(_fazer_cores())
	_atualizar()


func _moveis() -> Control:
	var g := VilaPecas.grade(2, 10)
	var lista := mundo.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo == "movel")
	# o que ja e da pessoa vem na frente; depois o que da para comprar, do mais barato
	lista.sort_custom(func(a: Construcao, b: Construcao) -> bool:
		var ta: bool = mundo.economia.pecas.get(a.id, 0) > 0
		var tb: bool = mundo.economia.pecas.get(b.id, 0) > 0
		return a.preco < b.preco if ta == tb else ta)
	for c: Construcao in lista:
		var b := VilaPecas.cartao(Vector2(236, 212), VilaPecas.TRIGO, 28)
		b.name = c.id
		var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		VilaPecas.cheio(v, Vector4(6, 6, 6, 12))
		b.add_child(v)
		var i := Estilo.icone(c.id, 122)
		i.name = "I"
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(i)
		var nome := VilaPecas.ao_meio(Estilo.rotulo("", 27))
		ConstruirLoja._caber_na_linha(nome, c.nome, 216.0, 27, 24)
		v.add_child(nome)
		var pe := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
		pe.name = "P"
		v.add_child(pe)
		b.pressed.connect(_pegar.bind(c.id))
		g.add_child(b)
		_cartoes[c.id] = b
	return g


func _estampas(campo: StringName, nomes: Array[String]) -> Control:
	var v := VilaPecas.coluna(12)
	var g := VilaPecas.grade(3, 10)
	v.add_child(g)
	for i in nomes.size():
		var b := VilaPecas.cartao(Vector2(158, 168), VilaPecas.TRIGO, 24)
		var c := VilaPecas.coluna(-2, BoxContainer.ALIGNMENT_CENTER)
		VilaPecas.cheio(c, Vector4(6, 8, 6, 10))
		b.add_child(c)
		var a := ColorRect.new()
		a.name = "A"
		a.custom_minimum_size = Vector2(108, 108)
		a.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		a.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = load("res://interface/movel_amostra.gdshader")
		m.set_shader_parameter(campo, i)
		a.material = m
		c.add_child(a)
		c.add_child(VilaPecas.ao_meio(Estilo.rotulo(nomes[i], 24)))
		b.pressed.connect(func() -> void:
			if arrumar_casa.escolher(campo, i):
				Som.tocar("construir", -6.0)
				_atualizar())
		g.add_child(b)
		_cartoes["%s%d" % [campo, i]] = b
	if campo == &"papel":
		var cores := VilaPecas.grade(4, 6)
		v.add_child(cores)
		for i in range(-1, Ajustes.aparencias().cores.size()):
			var b := CriarBolota.new(MovelQuarto.cor_da_parede(i), i, 104)
			b.pressed.connect(func() -> void:
				if arrumar_casa.escolher(&"cor", i):
					Som.tocar("tingir", -4.0)
					_atualizar())
			cores.add_child(b)
			_cartoes["cor%d" % i] = b
	return v


## O que muda quando a casa ou a bolsa muda: contas, precos, o que esta escolhido.
func _atualizar() -> void:
	_desfazer.modulate.a = 1.0 if arrumar_casa.pode_voltar() else 0.45
	if aba == &"moveis":
		for id: String in _cartoes:
			var b := _cartoes[id]
			var n: int = mundo.economia.pecas.get(id, 0)
			var c := mundo.ajustes.construcao(id)
			var falta := mundo.falta_para(id) if n == 0 else ""
			var pe := b.get_child(0).get_node(^"P")
			VilaPecas.esvaziar(pe)
			(b.get_child(0).get_node(^"I") as Control).modulate.a = 1.0 if n > 0 or falta == "" else 0.5
			if n > 0:
				pe.add_child(Estilo.rotulo("tenho %d" % n, 27))
			elif c.morador != "" and mundo.vila.nivel(c.morador) < c.nivel:
				pe.add_child(VilaPecas.retrato(mundo.ajustes.morador(c.morador), 40, not mundo.vila.chegou(c.morador)))
				pe.add_child(Estilo.icone("vila_coracao", 34))
				pe.add_child(Estilo.rotulo(str(c.nivel), 28))
			else:
				pe.add_child(Estilo.icone("moeda", 36))
				pe.add_child(Estilo.rotulo(FazendaFolha.milhar(c.preco), 28, Estilo.TINTA if mundo.economia.moedas >= c.preco else Estilo.CORAL.darkened(0.12)))
			var mao: bool = na_mao.get("id", "") == id and (na_mao.de as Dictionary).is_empty()
			VilaPecas.pintar_cartao(b, VilaPecas.MEL if mao or n > 0 else VilaPecas.TRIGO, 28, Estilo.CORAL if mao else Color.TRANSPARENT)
	elif aba == &"cor":
		_mostrar_cores()
	else:
		var papel := casa.escolhido(&"papel", 0)
		var piso := casa.escolhido(&"piso", 0)
		var cor := casa.escolhido(&"cor", -1)
		for k: String in _cartoes:
			if _cartoes[k] is CriarBolota:
				(_cartoes[k] as CriarBolota).escolher((_cartoes[k] as CriarBolota).indice == cor)
				continue
			var este: bool = k == "papel%d" % papel or k == "piso%d" % piso
			VilaPecas.pintar_cartao(_cartoes[k], VilaPecas.MEL if este else VilaPecas.TRIGO, 24, Estilo.CORAL if este else Color.TRANSPARENT)
			var m := (_cartoes[k].get_child(0).get_node(^"A") as ColorRect).material as ShaderMaterial
			m.set_shader_parameter(&"parede", MovelQuarto.cor_da_parede(cor))
			m.set_shader_parameter(&"desenho", MovelQuarto.cor_do_desenho(cor))
	_mostrar_acoes()


# ------------------------------------------------------------------ na mao
## Tocou num cartao: a peca aparece no quarto, transparente, no lugar livre mais perto do meio.
func _pegar(id: String) -> void:
	largar()
	var falta := mundo.falta_para(id) if mundo.economia.pecas.get(id, 0) == 0 else ""
	var c := mundo.ajustes.construcao(id)
	var q := arrumar_casa.perto(id, Vector2i(4, 0) if c.parede else Vector2i(4, 3))
	if q == Casa.NADA:
		_dizer("Não cabe mais nada desse tipo no quarto.")
		VilaPecas.negar(_cartoes[id])
		return
	na_mao = {id = id, q = q, giro = 0, de = {}}
	_mostrar_mao()
	_dizer("%s. %s" % [c.nome, falta if falta != "" else c.texto])
	_atualizar()


func _mostrar_mao() -> void:
	if na_mao.is_empty():
		casa.previa.por("", Casa.NADA, 0, false)
	else:
		casa.previa.por(na_mao.id, na_mao.q, na_mao.giro, _cabe() == "")


func _cabe() -> String:
	return arrumar_casa.impede(na_mao.id, na_mao.q, na_mao.de)


func _levar(q: Vector2i) -> void:
	if q == na_mao.q:
		return
	na_mao.q = q
	Som.tocar("girar", -14.0)
	_mostrar_mao()
	var ruim := _cabe()
	_dizer(ruim if ruim != "" else "Aqui cabe.")
	_mostrar_acoes()


## Solta o que estava na mao ou escolhido, sem mudar a casa.
func largar() -> void:
	if not (na_mao.get("de", {}) as Dictionary).is_empty():
		_esconder(na_mao.de, false)
	na_mao = {}
	escolhido = {}
	_dedo = -1
	_arrastou = false
	if casa != null and casa.previa != null:
		_mostrar_mao()
		casa.previa.marcar({})
	if aba == &"cor":
		_ver(&"moveis")
	elif not _acoes.is_empty():
		_mostrar_acoes()


func _esconder(m: Dictionary, sim: bool) -> void:
	var no := casa.pecas.no_de(m)
	if no != null:
		no.visible = not sim


func _escolher(m: Dictionary) -> void:
	escolhido = m
	var c := mundo.ajustes.construcao(m.id)
	casa.previa.marcar(m, c.parede)
	_dizer("%s. %s" % [c.nome, c.texto])
	_mostrar_acoes()


func _dizer(frase: String) -> void:
	_frase.text = frase
	_balao.visible = frase != ""


func _mostrar_acoes() -> void:
	var nova: bool = not na_mao.is_empty() and (na_mao.de as Dictionary).is_empty()
	var id: String = na_mao.get("id", escolhido.get("id", ""))
	var c := mundo.ajustes.construcao(id) if id != "" else null
	_acoes[&"girar"].visible = c != null and not c.parede
	_acoes[&"cor"].visible = not escolhido.is_empty() and c.cores
	_acoes[&"guardar"].visible = not escolhido.is_empty()
	_acoes[&"deixar"].visible = nova
	_acoes[&"por"].visible = nova
	if nova:
		var tem: bool = mundo.economia.pecas.get(id, 0) > 0
		var falta := "" if tem else mundo.falta_para(id)
		VilaPecas.dizer(_acoes[&"por"], "Pôr aqui" if tem else ("Comprar por %d" % c.preco if falta == "" else "Falta algo"))
		VilaPecas.acender(_acoes[&"por"], _cabe() == "" and falta == "", Estilo.VERDE)


func _apertou(o_que: StringName) -> void:
	if o_que in [&"cor", &"guardar", &"deixar"]:
		_calma.comecar()
	match o_que:
		&"girar":
			if not na_mao.is_empty():
				na_mao.giro = (int(na_mao.giro) + 1) % 4
				_mostrar_mao()
				Som.tocar("girar", -4.0)
			elif arrumar_casa.mover(escolhido, escolhido.q, (int(escolhido.giro) + 1) % 4):
				Som.tocar("girar", -4.0)
				_escolher(arrumar_casa.em(escolhido.id, escolhido.q))
				casa.pecas.pular(escolhido)
				_atualizar()
		&"cor":
			var este := escolhido
			_ver(&"cor" if aba != &"cor" else &"moveis")
			_escolher(este)
		&"guardar":
			var id: String = escolhido.id
			var este := escolhido
			var de := casa.quarto.na_tela(casa.pecas.no_de(escolhido).position + Vector3(0, 0.5, 0))
			largar()
			if arrumar_casa.guardar(este):
				Som.tocar("remover", -2.0)
				if _cartoes.has(id):
					VilaPecas.voar(voo, id, de, _cartoes[id].get_global_rect().get_center().clamp(Vector2.ZERO, size), 1, 100)
				_dizer("Guardado. Está na sua mão, na lista ao lado.")
				_atualizar()
		&"deixar":
			largar()
			_dizer("")
			_atualizar()
		&"por": _por_na_casa()


func _por_na_casa() -> void:
	var ruim := _cabe()
	if ruim != "":
		_dizer(ruim)
		VilaPecas.negar(_acoes[&"por"])
		return
	var id: String = na_mao.id
	if mundo.economia.pecas.get(id, 0) == 0:
		var falta := mundo.falta_para(id)
		if falta != "" or not mundo.comprar_peca(id):
			_dizer(falta if falta != "" else "Agora não dá para comprar.")
			VilaPecas.negar(_acoes[&"por"])
			return
	var q: Vector2i = na_mao.q
	if arrumar_casa.por(id, q, na_mao.giro):
		_calma.comecar()                        # no lugar deste botao aparece o Guardar
		Som.tocar("movel")
		largar()
		_escolher(arrumar_casa.em(id, q))
		_atualizar()


func _voltar_um() -> void:
	largar()
	if arrumar_casa.voltar():
		Som.tocar("remover", -4.0)
		_dizer("Voltou um passo.")
	else:
		VilaPecas.negar(_desfazer)
		_dizer("Não tem o que desfazer.")
	_atualizar()


# ------------------------------------------------------------------ cor
func _fazer_cores() -> Control:
	var v := VilaPecas.coluna(8)
	var conta := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
	conta.add_child(Estilo.icone("tinta", 64))
	_tintas = Estilo.rotulo("", 28)
	conta.add_child(_tintas)
	v.add_child(conta)
	var g := VilaPecas.grade(3, 12)
	g.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(g)
	_bolotas.clear()
	for i in range(-1, Ajustes.aparencias().cores.size()):
		var b := CriarBolota.new(Color.WHITE if i < 0 else Color(Ajustes.aparencias().cores[i]), i, 124)
		b.pressed.connect(_tingir.bind(b))
		g.add_child(b)
		_bolotas.append(b)
	return v


func _mostrar_cores() -> void:
	var n := mundo.economia.total("tinta")
	_tintas.text = "Cada cor gasta 1. Tenho %d." % n if n > 0 else "Acabou a tinta."
	if escolhido.is_empty():
		return
	_bolotas[0].pintar(MovelPecas.cor_de(escolhido.id, -1))
	for b in _bolotas:
		b.escolher(b.indice == int(escolhido.cor))


func _tingir(b: CriarBolota) -> void:
	if escolhido.is_empty() or b.indice == int(escolhido.cor):
		return
	if not arrumar_casa.pintar(escolhido, b.indice):
		VilaPecas.negar(b)
		_dizer("Precisa de 1 tinta. O Tucano faz.")
		return
	Som.tocar("tingir")
	escolhido = arrumar_casa.em(escolhido.id, escolhido.q)
	casa.pecas.pular(escolhido)
	_atualizar()


# ------------------------------------------------------------------ o dedo no quarto
func _encostou(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and _dedo < 0:
			_dedo = e.index
			_comeco = e.position
			_arrastou = false
			_desceu(e.position)
		elif not e.pressed and e.index == _dedo:
			_dedo = -1
			_soltou(e.position, e.canceled)
			_botoes.modulate.a = 1.0
			_balao.modulate.a = 1.0
	elif e is InputEventScreenDrag and e.index == _dedo:
		if not _arrastou and e.position.distance_to(_comeco) > TOQUE:
			_arrastou = true
			_comecou_a_levar()
			if not na_mao.is_empty():           # botao e frase saem da frente do dedo
				_botoes.modulate.a = 0.0
				_balao.modulate.a = 0.0
		if _arrastou:
			_levou(e.position)


func _ponto(tela: Vector2, id: String) -> Vector2:
	return casa.quarto.no_chao(tela, mundo.ajustes.construcao(id).parede)


func _desceu(p: Vector2) -> void:
	if aba not in [&"moveis", &"cor"]:
		return
	if not na_mao.is_empty():
		var c := MovelPecas.meio(na_mao.q)
		_pega = Vector2(c.x, 0.0) - Vector2(_ponto(p, na_mao.id).x, 0.0) if mundo.ajustes.construcao(na_mao.id).parede else c - _ponto(p, na_mao.id)
		if _pega.length() > PEGA:
			_pega = Vector2.ZERO
		return
	var m := casa.movel_em(p, true)
	if m.is_empty():
		largar()
		_dizer("")
	else:
		_calma_botoes.comecar()
		_escolher(m)
		Som.tocar("escolher", -8.0)
		casa.pecas.pular(m)


## O dedo andou: o movel escolhido sai do chao.
func _comecou_a_levar() -> void:
	if na_mao.is_empty() and not escolhido.is_empty():
		na_mao = {id = escolhido.id, q = escolhido.q, giro = escolhido.giro, de = escolhido}
		var c := MovelPecas.meio(escolhido.q)
		var d := _ponto(_comeco, escolhido.id)
		_pega = Vector2(c.x - d.x, 0.0) if mundo.ajustes.construcao(escolhido.id).parede else c - d
		_esconder(escolhido, true)
		escolhido = {}
		casa.previa.marcar({})
		_mostrar_mao()
		Som.tocar("levantar", -6.0)
		_mostrar_acoes()


func _levou(p: Vector2) -> void:
	if na_mao.is_empty():
		return
	var c := mundo.ajustes.construcao(na_mao.id)
	var d := _ponto(p, na_mao.id) + _pega
	var q := MovelPecas.quadrado(Vector2(d.x, -2.5) if c.parede else d)
	_levar(q.clamp(Vector2i.ZERO, Casa.TAMANHO - Vector2i.ONE))


func _soltou(p: Vector2, cancelou: bool) -> void:
	if na_mao.is_empty():
		return
	if (na_mao.de as Dictionary).is_empty():
		if not _arrastou and not cancelou:      # tocou num lugar: a peca vai para la
			_pega = Vector2.ZERO
			_levou(p)
		return
	var de: Dictionary = na_mao.de
	var q: Vector2i = na_mao.q
	var ruim := _cabe()
	largar()
	if q != de.q and ruim == "" and not cancelou and arrumar_casa.mover(de, q):
		Som.tocar("movel")
		_escolher(arrumar_casa.em(de.id, q))
		casa.pecas.pular(escolhido)
		_atualizar()
		return
	_escolher(de)
	if ruim != "" and q != de.q:
		Som.tocar("erro", -6.0)
		_dizer(ruim)
