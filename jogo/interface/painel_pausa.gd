class_name PainelPausa
extends PanelContainer
## Pausa: continuar, ajustes, relatorio, teste de velocidade e recomecar.

signal fechou
signal mudou(chave: StringName, valor: Variant)
signal pediu_relatorio
signal pediu_teste
signal pediu_recomeco

var _grupos: Dictionary[StringName, Array] = {}
var _copiar: Button
var _apagar: Button
var _certeza := false


func montar(opcoes: Opcoes) -> void:
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 32))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 12)
	add_child(c)
	var topo := HBoxContainer.new()
	c.add_child(topo)
	var t := Estilo.rotulo("Pausa", 42)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(t)
	var volta := Estilo.botao("Continuar", Estilo.VERDE, 240)
	volta.pressed.connect(fechou.emit)
	topo.add_child(volta)
	for o: Array in Opcoes.LISTA:
		var l := HBoxContainer.new()
		l.add_theme_constant_override(&"separation", 10)
		var r := Estilo.rotulo(o[1], 28)
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.custom_minimum_size.x = 380
		l.add_child(r)
		var botoes: Array[Button] = []
		for i in o[2].size():
			var b := Estilo.botao(o[2][i], Estilo.CREME, 130)
			b.pressed.connect(func() -> void: _marcar(o[0], i); mudou.emit(o[0], o[3][i]))
			l.add_child(b)
			botoes.append(b)
		_grupos[o[0]] = botoes
		c.add_child(l)
		_marcar(o[0], (o[3] as Array).find(opcoes.valores[o[0]]))
	var fim := HBoxContainer.new()
	fim.add_theme_constant_override(&"separation", 12)
	c.add_child(fim)
	_copiar = Estilo.botao("", Estilo.AZUL, 270)
	_copiar.pressed.connect(func() -> void: pediu_relatorio.emit(); _copiar.text = "Copiado! É só colar")
	fim.add_child(_copiar)
	var medir := Estilo.botao("Teste de velocidade", Estilo.CREME, 270)
	medir.pressed.connect(pediu_teste.emit)
	fim.add_child(medir)
	_apagar = Estilo.botao("", Estilo.CREME, 330)
	_apagar.pressed.connect(func() -> void:
		if _certeza:
			pediu_recomeco.emit()
			return
		_certeza = true
		_apagar.text = "Apagar tudo mesmo?"
		Estilo.pintar(_apagar, Estilo.CORAL))
	fim.add_child(_apagar)


func abrir() -> void:
	_certeza = false
	_copiar.text = "Copiar relatório"
	_apagar.text = "Recomeçar a fazenda"
	Estilo.pintar(_apagar, Estilo.CREME)
	show()


func _marcar(chave: StringName, qual: int) -> void:
	for i in _grupos[chave].size():
		Estilo.pintar(_grupos[chave][i], Estilo.AZUL if i == qual else Estilo.CREME)
