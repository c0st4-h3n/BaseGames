class_name PainelCaixote
extends PanelContainer
## Vender a colheita e comprar semente e terra.

signal fechou

var mundo: Mundo
var _moedas: Label
var _vender: Dictionary[String, Dictionary] = {}
var _comprar: Dictionary[String, Array] = {}
var _tudo: Button
var _terra: Button
var _terra_texto: Label


func montar(de: Mundo) -> void:
	mundo = de
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 28))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 10)
	add_child(c)
	var topo := HBoxContainer.new()
	topo.add_theme_constant_override(&"separation", 12)
	c.add_child(topo)
	var t := Estilo.rotulo("Caixote", 40)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(t)
	topo.add_child(Estilo.icone("moeda", 46))
	_moedas = Estilo.rotulo("", 36)
	_moedas.custom_minimum_size.x = 90
	topo.add_child(_moedas)
	var sair := Estilo.botao("Fechar", Estilo.CREME, 150)
	sair.pressed.connect(fechou.emit)
	topo.add_child(sair)

	var lados := HBoxContainer.new()
	lados.add_theme_constant_override(&"separation", 40)
	c.add_child(lados)
	var esq := _coluna(lados, "Vender a colheita")
	var dir := _coluna(lados, "Comprar semente")
	for cv in mundo.ajustes.cultivos:
		var l := _linha(esq, cv.id, cv.nome, "vale %d" % cv.venda)
		var um := Estilo.botao("Vender 1", Estilo.CREME, 140)
		um.pressed.connect(func() -> void: mundo.vender(cv.id, 1))
		l.linha.add_child(um)
		l.um = um
		_vender[cv.id] = l
		var s := _linha(dir, "semente_" + cv.id, cv.nome, "%s, vende por %d" % ["1 dia" if cv.dias == 1 else "%d dias" % cv.dias, cv.venda])
		var botoes: Array[Button] = []
		for n: int in [1, 5]:
			var b := Estilo.botao("%d por %d" % [n, n * cv.semente], Estilo.AZUL, 140)
			b.pressed.connect(func() -> void: mundo.comprar_sementes(cv.id, n))
			s.linha.add_child(b)
			botoes.append(b)
		_comprar[cv.id] = [s.quantos, botoes]
	_tudo = Estilo.botao("", Estilo.VERDE)
	_tudo.pressed.connect(func() -> void: mundo.vender_tudo())
	esq.add_child(_tudo)
	var lt := HBoxContainer.new()
	lt.add_theme_constant_override(&"separation", 14)
	dir.add_child(lt)
	lt.add_child(Estilo.icone("terra", 60))
	_terra_texto = Estilo.rotulo("", 24)
	_terra_texto.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lt.add_child(_terra_texto)
	_terra = Estilo.botao("", Estilo.AZUL, 190)
	_terra.pressed.connect(func() -> void: mundo.comprar_terra())
	lt.add_child(_terra)
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


func abrir() -> void:
	atualizar()
	show()


func atualizar() -> void:
	var e := mundo.economia
	_moedas.text = str(e.moedas)
	for id in _vender:
		_vender[id].quantos.text = "× %d" % e.mochila[id]
		_vender[id].um.disabled = e.mochila[id] == 0
		_comprar[id][0].text = "× %d" % e.sementes[id]
		for i in 2:
			_comprar[id][1][i].disabled = e.moedas < [1, 5][i] * mundo.ajustes.cultivo(id).semente
	_tudo.disabled = e.na_mochila() == 0
	_tudo.text = "Vender tudo por %d" % e.valor() if e.na_mochila() > 0 else "Nada para vender"
	var cheio := e.terra >= mundo.ajustes.maximo
	_terra_texto.text = "Terra para %d canteiros\n%s" % [e.terra, "é o máximo por enquanto" if cheio else "você abriu %d" % mundo.cultivos.canteiros.size()]
	_terra.text = "+%d por %d" % [mundo.ajustes.lote, mundo.ajustes.preco_lote]
	_terra.visible = not cheio
	_terra.disabled = not mundo.pode_comprar_terra()


func _coluna(pai: Control, titulo: String) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 8)
	pai.add_child(v)
	v.add_child(Estilo.rotulo(titulo, 28, Estilo.CLARO))
	return v


func _linha(pai: Control, icone: String, nome: String, detalhe: String) -> Dictionary:
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 12)
	pai.add_child(l)
	l.add_child(Estilo.icone(icone, 64))
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", -8)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.custom_minimum_size.x = 190
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	var cima := HBoxContainer.new()
	v.add_child(cima)
	cima.add_child(Estilo.rotulo(nome, 28))
	var quantos := Estilo.rotulo("", 28, Estilo.CORAL.darkened(0.15))
	cima.add_child(quantos)
	v.add_child(Estilo.rotulo(detalhe, 21, Estilo.CLARO))
	return {linha = l, quantos = quantos}
