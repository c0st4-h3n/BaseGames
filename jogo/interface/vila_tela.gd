class_name VilaTela
extends Painel
## O que as telas da vila tem em comum: a area livre do recorte, a camada do que voa, e entrar e sair com um pulinho.

const FOLGA := 18                               ## alem do recorte: nada importante a menos de 48 pontos da borda

var area := Control.new()                       ## onde as coisas da tela ficam
var voo := Control.new()                        ## por cima de tudo: figuras voando e festas
var _saindo := false


func montar(de: Mundo) -> void:
	super(de)
	VilaPecas.aquecer(de.ajustes)
	var r := Recorte.new()
	add_child(r)
	var m := MarginContainer.new()
	for lado: String in ["left", "top", "right", "bottom"]:
		m.add_theme_constant_override("margin_" + lado, FOLGA)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.add_child(m)
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(area)
	voo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	VilaPecas.cheio(voo)
	add_child(voo)
	visibility_changed.connect(func() -> void:
		if not visible:
			_saindo = false
			limpar())
	resized.connect(func() -> void: if visible: arrumar())


func abrir(dados := {}) -> void:
	_saindo = false
	super(dados)


## Some com um pulinho e so entao avisa a principal. Um toque a mais no meio nao conta.
func sair(o_que: Control = area) -> void:
	if _saindo or not visible:
		return
	_saindo = true
	Som.tocar("fechar", -4.0)
	VilaPecas.sair(o_que, func() -> void:
		o_que.show()
		if visible:
			fechou.emit())


## Vai para outra tela, ou para fora, sem o pulinho.
func ir(o_que: StringName, dados: Dictionary) -> void:
	if not _saindo:
		_saindo = true
		pediu.emit(o_que, dados)


## Fechou, por aqui ou por fora: nada fica voando, falando nem guardado.
func limpar() -> void:
	VilaPecas.esvaziar(voo)


## A tela mudou de tamanho.
func arrumar() -> void:
	pass


func voltar() -> bool:
	sair()
	return true


## Um painel por cima, no meio, com o fundo escuro. Tocar fora chama `fora`.
func por_cima(c: Control, fora := Callable()) -> Control:
	var veu := ColorRect.new()
	veu.color = Color(0.17, 0.11, 0.09, 0.55)
	VilaPecas.cheio(veu)
	veu.z_index = 2                             # o pedaco escolhido do mapa das terras sobe 1
	if fora.is_valid():
		veu.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventScreenTouch and e.pressed:
				fora.call())
	voo.add_child(veu)
	veu.modulate.a = 0.0
	veu.create_tween().tween_property(veu, "modulate:a", 1.0, 0.15)
	veu.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	c.grow_horizontal = Control.GROW_DIRECTION_BOTH
	c.grow_vertical = Control.GROW_DIRECTION_BOTH
	VilaPecas.entrar(c)
	return veu
