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
	add_theme_stylebox_override(&"panel", VilaPecas.caixa(Estilo.CREME, 44, 10, 38))
	material = VilaPecas.massa()
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VilaPecas.coluna(24)
	add_child(c)
	_texto = VilaPecas.ao_meio(Estilo.rotulo("", 36))
	c.add_child(_texto)
	var l := VilaPecas.linha(18, BoxContainer.ALIGNMENT_CENTER)
	c.add_child(l)
	_nao = VilaPecas.botao(" ", "", Estilo.VERDE, 320, 33)
	_nao.custom_minimum_size.y = 104
	_nao.pressed.connect(responder.bind(false))
	l.add_child(_nao)
	_sim = VilaPecas.botao(" ", "", VilaPecas.TRIGO, 320, 33)
	_sim.custom_minimum_size.y = 104
	_sim.pressed.connect(responder.bind(true))
	l.add_child(_sim)


func abrir(texto: String, nao: String, sim: String, se_sim := Callable(), se_nao := Callable()) -> void:
	_texto.text = texto
	VilaPecas.dizer(_nao, nao)
	VilaPecas.dizer(_sim, sim)
	_se_sim = se_sim
	_se_nao = se_nao
	_abriu = Time.get_ticks_msec()
	reset_size()
	VilaPecas.entrar(self)


func responder(sim: bool) -> void:
	if not visible or Time.get_ticks_msec() - _abriu < CALMA:
		return
	hide()
	fechou.emit()
	var depois := _se_sim if sim else _se_nao
	if depois.is_valid():
		depois.call()
