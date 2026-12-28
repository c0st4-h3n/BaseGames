class_name Pergunta
extends PanelContainer
## Uma pergunta com duas respostas. A que nao muda nada e a verde.

signal fechou

const CALMA := 400                              ## milissegundos em que ignora toque, para um toque duplo nao responder sozinho

var _texto: Label
var _sim: Button
var _nao: Button
var _se_sim := Callable()
var _se_nao := Callable()
var _abriu := 0


func montar() -> void:
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 36))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 20)
	add_child(c)
	_texto = Estilo.rotulo("", 34)
	_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(_texto)
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 18)
	l.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_child(l)
	_nao = Estilo.botao("", Estilo.VERDE, 280)
	_nao.pressed.connect(responder.bind(false))
	l.add_child(_nao)
	_sim = Estilo.botao("", Estilo.CREME, 280)
	_sim.pressed.connect(responder.bind(true))
	l.add_child(_sim)


func abrir(texto: String, nao: String, sim: String, se_sim := Callable(), se_nao := Callable()) -> void:
	_texto.text = texto
	_nao.text = nao
	_sim.text = sim
	_se_sim = se_sim
	_se_nao = se_nao
	_abriu = Time.get_ticks_msec()
	reset_size()
	show()


func responder(sim: bool) -> void:
	if not visible or Time.get_ticks_msec() - _abriu < CALMA:
		return
	hide()
	fechou.emit()
	var depois := _se_sim if sim else _se_nao
	if depois.is_valid():
		depois.call()
