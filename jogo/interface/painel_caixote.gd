class_name PainelCaixote
extends PanelContainer
## Vender o que foi colhido e feito, comprar semente e terra.

signal fechou

const REPETE := 0.16                            ## segundos entre uma venda e outra com o dedo parado no cartao

var mundo: Mundo
var _moedas: Label
var _vender: Dictionary[String, Dictionary] = {}
var _comprar: Dictionary[String, Array] = {}
var _tudo: Button
var _nota: Label
var _terra: Button
var _terra_texto: Label
var _segurado := ""
var _espera := 0.0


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
	var esq := _coluna(lados, "Vender: toque para vender 1")
	var casas := GridContainer.new()
	casas.columns = 3
	casas.add_theme_constant_override(&"h_separation", 10)
	casas.add_theme_constant_override(&"v_separation", 10)
	esq.add_child(casas)
	for id in mundo.ajustes.itens():
		if mundo.ajustes.itens()[id].venda > 0 and id in ["repolho", "milho", "abobora", "fuba", "broa", "doce"]:   # ate a onda 2
			_cartao(casas, mundo.ajustes.itens()[id])
	_tudo = Estilo.botao("", Estilo.VERDE)
	_tudo.pressed.connect(func() -> void: mundo.vender_tudo())
	esq.add_child(_tudo)
	_nota = Estilo.rotulo("", 21, Estilo.CLARO)
	_nota.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	esq.add_child(_nota)

	var dir := _coluna(lados, "Comprar semente")
	for cv in mundo.ajustes.cultivos.slice(0, 3):   # ate a onda 2
		var s := _linha(dir, "semente_" + cv.id, cv.nome, "%s, vende por %d" % ["1 dia" if cv.dias == 1 else "%d dias" % cv.dias, cv.venda])
		var botoes: Array[Button] = []
		for n: int in [1, 5]:
			var b := Estilo.botao("%d por %d" % [n, n * cv.semente], Estilo.AZUL, 140)
			b.pressed.connect(func() -> void: mundo.comprar_sementes(cv.id, n))
			s.linha.add_child(b)
			botoes.append(b)
		_comprar[cv.id] = [s.quantos, botoes]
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
	_segurado = ""
	atualizar()
	show()


## Dedo parado no cartao continua vendendo.
func _process(delta: float) -> void:
	if _segurado == "" or not visible:
		return
	_espera -= delta
	if _espera <= 0.0:
		_espera = REPETE
		if not mundo.vender(_segurado, 1):
			_segurado = ""


func atualizar() -> void:
	var e := mundo.economia
	_moedas.text = str(e.moedas)
	var guardando := false
	for id in _vender:
		var n := e.total(id)
		_vender[id].quantos.text = "× %d" % n
		_vender[id].botao.disabled = n == 0
		_vender[id].icone.modulate.a = 1.0 if n > 0 else 0.35
		guardando = guardando or mundo.reserva(id) > 0
	for id in _comprar:
		_comprar[id][0].text = "× %d" % e.sementes[id]
		for i in 2:
			_comprar[id][1][i].disabled = e.moedas < [1, 5][i] * mundo.ajustes.cultivo(id).semente
	var ganho := mundo.sobra()
	_tudo.disabled = ganho == 0
	_tudo.text = "Vender tudo por %d" % ganho if ganho > 0 else "Nada sobrando para vender"
	_nota.text = "fica guardado o que as máquinas e o laboratório usam" if guardando else ""
	var cheio := e.terra >= mundo.ajustes.maximo
	_terra_texto.text = "Terra para %d canteiros\n%s" % [e.terra, "é o máximo por enquanto" if cheio else "você abriu %d" % mundo.cultivos.canteiros.size()]
	_terra.text = "+%d por %d" % [mundo.ajustes.lote, mundo.ajustes.preco_lote]
	_terra.visible = not cheio
	_terra.disabled = not mundo.pode_comprar_terra()


func _cartao(pai: Control, item: Item) -> void:
	var b := Estilo.botao("", Estilo.CREME)
	b.custom_minimum_size = Vector2(176, 146)
	for e: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
		b.add_theme_stylebox_override(e, Estilo.caixa(Color("fbe6c6") if e != &"pressed" else Color("ffdca3"), 24, 5 if e != &"pressed" else 2, 8))
	b.button_down.connect(func() -> void:
		if mundo.vender(item.id, 1):
			_segurado = item.id
			_espera = 0.45)
	b.button_up.connect(func() -> void: _segurado = "")
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_top = 4
	v.offset_bottom = -10
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", -8)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var l := HBoxContainer.new()
	l.alignment = BoxContainer.ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(l)
	var i := Estilo.icone(item.id, 66)
	l.add_child(i)
	var n := Estilo.rotulo("", 30, Estilo.CORAL.darkened(0.15))
	l.add_child(n)
	var nome := Estilo.rotulo(item.nome.get_slice(" ", 0), 24)
	nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(nome)
	var vale := Estilo.rotulo("vale %d" % item.venda, 21, Estilo.CLARO)
	vale.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(vale)
	pai.add_child(b)
	_vender[item.id] = {botao = b, quantos = n, icone = i}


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
