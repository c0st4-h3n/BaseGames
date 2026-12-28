class_name PainelFim
extends Control
## Depois do decimo dia: os numeros da fazenda, a pergunta e o relatorio. A fazenda aparece trabalhando do lado.

signal respondeu(resposta: String)
signal pediu_relatorio
signal fechou

const PERGUNTA := "Se tivesse mais dez dias,\nvocê jogaria agora?"
const RESPOSTAS := ["Agora mesmo", "Outra hora", "Acho que não"]

var _numeros := VBoxContainer.new()
var _pergunta: VBoxContainer
var _obrigado: VBoxContainer
var _copiar: Button


func montar() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	hide()
	var margem := Recorte.new()
	add_child(margem)
	var l := HBoxContainer.new()
	l.alignment = BoxContainer.ALIGNMENT_END
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(l)
	var p := Estilo.painel(36)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(p)
	var c := VBoxContainer.new()
	c.custom_minimum_size.x = 620
	c.add_theme_constant_override(&"separation", 12)
	p.add_child(c)
	var t := Estilo.rotulo("Dez dias de fazenda!", 44)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(t)
	_numeros.add_theme_constant_override(&"separation", 2)
	c.add_child(_numeros)
	_pergunta = VBoxContainer.new()
	_pergunta.add_theme_constant_override(&"separation", 12)
	c.add_child(_pergunta)
	var q := Estilo.rotulo(PERGUNTA, 30)
	q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pergunta.add_child(q)
	var b := HBoxContainer.new()
	b.add_theme_constant_override(&"separation", 10)
	_pergunta.add_child(b)
	for r: String in RESPOSTAS:
		var x := Estilo.botao(r, Estilo.AZUL)
		x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		x.pressed.connect(func() -> void:
			respondeu.emit(r)
			_pergunta.hide()
			_obrigado.show())
		b.add_child(x)
	_obrigado = VBoxContainer.new()
	_obrigado.add_theme_constant_override(&"separation", 12)
	c.add_child(_obrigado)
	var v := Estilo.rotulo("Valeu por jogar!\nCopie o relatório e mande para quem te passou o jogo.", 26, Estilo.CLARO)
	v.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_obrigado.add_child(v)
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override(&"separation", 10)
	_obrigado.add_child(fila)
	_copiar = Estilo.botao("Copiar relatório", Estilo.AZUL)
	_copiar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_copiar.pressed.connect(func() -> void: pediu_relatorio.emit(); _copiar.text = "Copiado! É só colar")
	fila.add_child(_copiar)
	var ir := Estilo.botao("Continuar jogando", Estilo.VERDE)
	ir.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ir.pressed.connect(fechou.emit)
	fila.add_child(ir)


func abrir(mundo: Mundo) -> void:
	for f in _numeros.get_children():
		_numeros.remove_child(f)
		f.queue_free()
	var c := mundo.contas
	for x: Array in [["repolho", "Plantas colhidas", c.colheu], ["broa", "Fubá, broas e doces feitos", c.fez], ["moeda", "Moedas ganhas", c.ganhou],
			["farelo", "Ressecados derrubados", c.cairam], ["planta_perdida", "Plantas que eles comeram", c.perdeu]]:
		var l := HBoxContainer.new()
		l.add_theme_constant_override(&"separation", 14)
		_numeros.add_child(l)
		l.add_child(Estilo.icone(x[0], 50))
		var t := Estilo.rotulo(x[1], 27)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_child(t)
		l.add_child(Estilo.rotulo(str(x[2]), 32, Estilo.CORAL.darkened(0.15)))
	_pergunta.show()
	_obrigado.hide()
	_copiar.text = "Copiar relatório"
	show()
