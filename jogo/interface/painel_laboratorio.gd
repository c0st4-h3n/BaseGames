class_name PainelLaboratorio
extends PanelContainer
## Quatro cartoes de pesquisa. Cada um diz o que libera e o que ainda falta levar.

signal fechou

var mundo: Mundo
var _cartoes: Dictionary[String, Dictionary] = {}


func montar(de: Mundo) -> void:
	mundo = de
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 28))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 14)
	add_child(c)
	var topo := HBoxContainer.new()
	c.add_child(topo)
	var t := Estilo.rotulo("Laboratório", 40)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(t)
	var sair := Estilo.botao("Fechar", Estilo.CREME, 150)
	sair.pressed.connect(fechou.emit)
	topo.add_child(sair)
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 16)
	c.add_child(l)
	for p in mundo.ajustes.pesquisas.slice(0, 4):   # ate a onda 2
		_cartao(l, p)
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


func _cartao(pai: Control, p: Pesquisa) -> void:
	var caixa := PanelContainer.new()
	caixa.add_theme_stylebox_override(&"panel", Estilo.caixa(Color("fbe6c6"), 26, 5, 16))
	pai.add_child(caixa)
	var v := VBoxContainer.new()
	v.custom_minimum_size = Vector2(288, 400)
	v.add_theme_constant_override(&"separation", 8)
	caixa.add_child(v)
	v.add_child(Estilo.icone(p.icone, 104))
	var n := Estilo.rotulo(p.nome, 32)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	var t := Estilo.rotulo(p.texto, 23, Estilo.CLARO)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(t)
	var custos := HBoxContainer.new()
	custos.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(custos)
	var contas := {}
	for item in p.custo:
		custos.add_child(Estilo.icone(item, 60))
		contas[item] = Estilo.rotulo("", 30)
		custos.add_child(contas[item])
	var b := Estilo.botao("Pesquisar", Estilo.VERDE)
	b.pressed.connect(func() -> void: mundo.pesquisar(p.id))
	v.add_child(b)
	_cartoes[p.id] = {botao = b, custos = custos, contas = contas}


func abrir() -> void:
	atualizar()
	show()


func atualizar() -> void:
	for id in _cartoes:
		var p := mundo.ajustes.pesquisa(id)
		var feita: bool = mundo.economia.sabe.get(id, false)
		var x := _cartoes[id]
		x.custos.modulate.a = 0.0 if feita else 1.0
		for item: String in x.contas:
			var tem := mini(mundo.economia.total(item), p.custo[item])
			x.contas[item].text = "%d de %d" % [tem, p.custo[item]]
			x.contas[item].add_theme_color_override(&"font_color", Estilo.VERDE.darkened(0.25) if tem >= p.custo[item] else Estilo.CORAL.darkened(0.15))
		x.botao.disabled = not mundo.pode_pesquisar(id)
		if feita:
			x.botao.text = "Descoberto!"
		elif p.antes != "" and not mundo.economia.sabe.get(p.antes, false):
			x.botao.text = "Depois do %s" % mundo.ajustes.pesquisa(p.antes).nome.to_lower()
		else:
			x.botao.text = "Pesquisar"
