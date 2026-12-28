class_name PainelConstruir
extends Control
## A tela de construir: cartoes embaixo, botoes na direita, e o resto da tela para tocar no chao.
## So mostra e avisa. Quem decide e construir.gd.

signal saiu
signal escolheu(id: String)                     ## "" = nenhum, "guardar" = tirar pecas
signal confirmou
signal cancelou
signal girou
signal guardou
signal moveu
signal tocou(evento: InputEvent)

const ABAS := [["producao", "Produção", "moinho"], ["defesa", "Defesa", "besta"], ["enfeite", "Enfeites", "vaso"]]
const CARTAO := Vector2(172, 150)

var mundo: Mundo
var aba := "producao"
var _cartoes := HBoxContainer.new()
var _abas: Dictionary[String, Button] = {}
var _largura := 172.0
var _casas: Dictionary[String, Dictionary] = {}
var _moedas: Label
var _frase: Label
var _botoes: Dictionary[String, Button] = {}
var _escolhido := ""


func montar(de: Mundo) -> void:
	mundo = de
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	var tela := Control.new()
	tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tela.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventScreenTouch or e is InputEventScreenDrag:
			tocou.emit(e))
	add_child(tela)
	var margem := Recorte.new()
	add_child(margem)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(area)
	_fazer_topo(area)
	_fazer_cartoes(area)
	_fazer_lado(area)
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


func abrir(qual := "") -> void:
	show()
	if qual != "":
		aba = qual
	_trocar_aba(aba)
	mostrar(&"", "")


## O que os botoes da direita oferecem. `modo`: "" nada, por, riscar, escolhida, guardar.
func mostrar(modo: StringName, frase: String, pode := true, id := "", gira := false) -> void:
	_frase.text = frase
	_frase.get_parent().visible = frase != ""
	var c := mundo.ajustes.construcao(id)
	var tenho: int = mundo.economia.pecas.get(id, 0)
	var compra := c != null and tenho == 0
	_botoes.confirmar.visible = modo == &"por" or (modo == &"riscar" and c != null) or modo == &"melhoria"
	_botoes.confirmar.disabled = not pode or (compra and mundo.economia.moedas < c.preco)
	if c != null:
		if modo == &"riscar":
			_botoes.confirmar.text = "+%d por %d" % [c.lote, c.preco]
			_botoes.confirmar.disabled = mundo.economia.moedas < c.preco
		else:
			_botoes.confirmar.text = "Pôr aqui" if not compra else "%s · %d" % ["Melhorar" if modo == &"melhoria" else "Construir", c.preco]
	_botoes.cancelar.visible = modo in [&"por", &"escolhida", &"riscar", &"guardar", &"melhoria"]
	_botoes.girar.visible = gira
	_botoes.mover.visible = modo == &"escolhida"
	_botoes.guardar.visible = modo == &"escolhida"


func escolher(id: String) -> void:
	_escolhido = id
	for k in _casas:
		var s := Estilo.caixa(Color("ffe2ae") if k == id else Estilo.CREME, 22, 5, 8)
		if k == id:
			s.set_border_width_all(6)
			s.border_color = Estilo.CORAL
		for e: StringName in [&"normal", &"hover", &"pressed"]:
			(_casas[k].botao as Button).add_theme_stylebox_override(e, s)


func atualizar() -> void:
	var e := mundo.economia
	_moedas.text = str(e.moedas)
	for id in _casas:
		var c := mundo.ajustes.construcao(id)
		if c == null:
			continue
		var preso := e.falta_saber(c) != ""
		var linha: Label = _casas[id].linha
		if preso:
			linha.text = "pesquisar"
		elif c.lado == 0 and e.pecas[id] > 0:
			linha.text = "já tem"
		elif e.pecas[id] > 0:
			linha.text = "× %d" % e.pecas[id]
		else:
			linha.text = str(c.preco) if c.lote == 1 else "%d por %d" % [c.lote, c.preco]
		linha.add_theme_color_override(&"font_color", Estilo.VERDE.darkened(0.25) if e.pecas[id] > 0 else (Estilo.CLARO if preso or e.moedas >= c.preco else Estilo.CORAL.darkened(0.1)))
		_casas[id].icone.modulate.a = 0.35 if preso else 1.0
		_casas[id].cadeado.visible = preso


func _trocar_aba(qual: String) -> void:
	aba = qual
	_largura = 146.0 if qual == "enfeite" else CARTAO.x # os enfeites sao seis: mais estreito, para nao entrar embaixo dos botoes
	for k in _abas:
		Estilo.pintar(_abas[k], Estilo.AZUL if k == qual else Estilo.CREME)
	for f in _cartoes.get_children():
		_cartoes.remove_child(f)
		f.queue_free()
	_casas.clear()
	for c in mundo.ajustes.construcoes:
		if c.tipo == qual and c.peca in ["", "Vaso", "Banco", "Lampiao_novo", "Catavento_base", "Anao", "Espantalho"]:   # ate a onda 2
			_cartao(c.id, c.id, c.nome)
	_cartao("guardar", "borracha", "Guardar")
	_casas["guardar"].linha.text = "tirar peças"
	atualizar()
	escolher("")
	escolheu.emit("")


func _cartao(id: String, icone: String, nome: String) -> void:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(_largura, CARTAO.y)
	Estilo.com_som(b, "escolher")
	b.pressed.connect(escolheu.emit.bind(id))
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_top = 8
	v.offset_bottom = -12
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", -6)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var i := Estilo.icone(icone, 72)
	v.add_child(i)
	var n := Estilo.rotulo(nome, 23 if _largura > 150.0 else 20)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	var l := Estilo.rotulo("", 23, Estilo.CLARO)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	var cadeado := Estilo.icone("cadeado", 44)
	cadeado.position = Vector2(_largura - 52, 8)
	cadeado.hide()
	b.add_child(cadeado)
	_cartoes.add_child(b)
	_casas[id] = {botao = b, linha = l, icone = i, cadeado = cadeado}


func _fazer_topo(area: Control) -> void:
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 14)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(l)
	var sair := Estilo.botao("Pronto", Estilo.VERDE, 170)
	sair.pressed.connect(saiu.emit)
	l.add_child(sair)
	var p := Estilo.painel(16)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(p)
	var h := HBoxContainer.new()
	h.add_theme_constant_override(&"separation", 10)
	p.add_child(h)
	h.add_child(Estilo.icone("moeda", 46))
	_moedas = Estilo.rotulo("0", 32)
	_moedas.custom_minimum_size.x = 54
	h.add_child(_moedas)
	var f := Estilo.painel(26)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_preset(Control.PRESET_CENTER_TOP)
	f.anchor_left = 0.6
	f.anchor_right = 0.6
	f.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_frase = Estilo.rotulo("", 27)
	_frase.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	f.add_child(_frase)
	area.add_child(f)


func _fazer_cartoes(area: Control) -> void:
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.add_theme_constant_override(&"separation", 10)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(v)
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 10)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(l)
	for x: Array in ABAS:
		var b := Estilo.botao(x[1], Estilo.CREME, 180)
		b.custom_minimum_size.y = 88
		b.pressed.connect(_trocar_aba.bind(x[0]))
		l.add_child(b)
		_abas[x[0]] = b
	_cartoes.add_theme_constant_override(&"separation", 10)
	_cartoes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(_cartoes)


func _fazer_lado(area: Control) -> void:
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	v.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.add_theme_constant_override(&"separation", 10)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(v)
	for x: Array in [["mover", "Mover", Estilo.AZUL, moveu], ["girar", "Girar", Estilo.CREME, girou], ["guardar", "Guardar", Estilo.CREME, guardou],
			["cancelar", "Cancelar", Estilo.CREME, cancelou], ["confirmar", "", Estilo.VERDE, confirmou]]:
		var b := Estilo.botao(x[1], x[2], 250)
		b.pressed.connect((x[3] as Signal).emit)
		b.hide()
		v.add_child(b)
		_botoes[x[0]] = b
