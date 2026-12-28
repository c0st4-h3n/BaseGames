class_name PainelAssistir
extends Control
## A tela de assistir ao ataque. Ao vivo: velocidade e dormir. No replay: linha do tempo, pausar e "Reforcar aqui".
## So mostra e avisa. Quem decide e assistir.gd.

signal arrastou(de: Vector2, para: Vector2)
signal tocou_pausa
signal tocou_velocidade
signal quis_ir(parte: float, soltou: bool)
signal quis_seguir
signal quis_reforcar
signal quis_sair

var linha := LinhaDoTempo.new()
var _titulo: Label
var _conta: Label
var _frase: Label
var _sair: Button
var _velocidade: Array[Button] = []
var _seguir: Button
var _tocar: Button
var _tocar_icone: TextureRect
var _replay: Control
var _vivo: Control
var _tempo: Label
var _some: Tween


func montar() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	var tela := Control.new()
	tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tela.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventScreenDrag:
			arrastou.emit(e.position - e.relative, e.position))
	add_child(tela)
	var margem := Recorte.new()
	add_child(margem)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(area)

	var ficha := Estilo.painel(18)
	ficha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(ficha)
	var h := HBoxContainer.new()
	h.add_theme_constant_override(&"separation", 12)
	ficha.add_child(h)
	h.add_child(Estilo.icone("farelo", 60))
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", -8)
	h.add_child(v)
	_titulo = Estilo.rotulo("", 28)
	v.add_child(_titulo)
	_conta = Estilo.rotulo("", 23, Estilo.CLARO)
	v.add_child(_conta)

	var f := Estilo.painel(26)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_preset(Control.PRESET_CENTER_TOP)
	f.anchor_left = 0.52
	f.anchor_right = 0.52
	f.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_frase = Estilo.rotulo("", 28)
	f.add_child(_frase)
	f.hide()
	area.add_child(f)

	_sair = Estilo.botao("", Estilo.CREME, 190)
	_sair.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_sair.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_sair.pressed.connect(quis_sair.emit)
	area.add_child(_sair)

	_vivo = HBoxContainer.new()
	_vivo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_vivo.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_vivo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(_vivo)
	_vivo.add_child(_botao_velocidade())

	_replay = VBoxContainer.new()
	_replay.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_replay.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_replay.add_theme_constant_override(&"separation", 12)
	_replay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_replay)
	var reforco := Estilo.botao("Reforçar aqui", Estilo.CORAL, 270)
	reforco.size_flags_horizontal = Control.SIZE_SHRINK_END
	reforco.pressed.connect(quis_reforcar.emit)
	_replay.add_child(reforco)
	var barra := Estilo.painel(18)
	_replay.add_child(barra)
	var b := HBoxContainer.new()
	b.add_theme_constant_override(&"separation", 16)
	barra.add_child(b)
	_tocar = Estilo.botao("", Color("ffe2ae"), 96)
	_tocar_icone = Estilo.icone("pausar2", 64)
	_tocar.add_child(_tocar_icone)
	_tocar_icone.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_tocar.pressed.connect(tocou_pausa.emit)
	b.add_child(_tocar)
	linha.quis.connect(quis_ir.emit)
	linha.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_child(linha)
	_tempo = Estilo.rotulo("0:00", 26, Estilo.CLARO)
	_tempo.custom_minimum_size.x = 60
	b.add_child(_tempo)
	b.add_child(_botao_velocidade())

	_seguir = Estilo.botao("Seguir a ação", Estilo.AZUL, 230)
	_seguir.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_seguir.pressed.connect(quis_seguir.emit)
	_seguir.hide()
	area.add_child(_seguir)


func _botao_velocidade() -> Button:
	var b := Estilo.botao("1x", Estilo.CREME, 110)
	b.pressed.connect(tocou_velocidade.emit)
	_velocidade.append(b)
	return b


func abrir(titulo: String, replay: bool) -> void:
	_titulo.text = titulo
	_replay.visible = replay
	_vivo.visible = not replay
	_sair.text = "Fechar" if replay else "Dormir"
	(_frase.get_parent() as Control).hide()
	solta(false)
	show()


func contar(cairam: int, vieram: int) -> void:
	_conta.text = "%d de %d caíram" % [cairam, vieram]


func falar(frase: String, segundos := 3.0) -> void:
	var p := _frase.get_parent() as Control
	_frase.text = frase
	p.show()
	p.modulate.a = 1.0
	if _some:
		_some.kill()
	_some = create_tween()
	_some.tween_interval(segundos)
	_some.tween_property(p, "modulate:a", 0.0, 0.3)
	_some.tween_callback(p.hide)


func andar(passos: int, total: int, parado: bool, velocidade: int) -> void:
	_tempo.text = "%d:%02d" % [passos / 600, passos / 10 % 60]
	linha.mostrar(float(passos) / maxi(1, total))
	_tocar_icone.texture = load("res://interface/icones/%s.svg" % ("tocar" if parado else "pausar2"))
	for b in _velocidade:
		b.text = "%dx" % velocidade


## A camera saiu de perto da acao: oferece voltar.
func solta(sim: bool) -> void:
	_seguir.visible = sim


## A noite inteira numa barra, com um sinal em cada estrago.
class LinhaDoTempo extends Control:
	signal quis(parte: float, soltou: bool)

	const CORES := {&"comeu": Color("5baa62"), &"rachou": Color("e8604a"), &"quebrou": Color("b9834f"), &"roubou": Color("f2b632")}
	var marcas: Array[Dictionary] = []          ## {parte, nome}
	var _parte := 0.0
	var _dedo := -1

	func _init() -> void:
		custom_minimum_size = Vector2(300, 96)

	func mostrar(parte: float) -> void:
		if _dedo < 0 and absf(parte - _parte) > 0.0005:
			_parte = parte
			queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventScreenTouch and (_dedo < 0 or _dedo == e.index):
			_dedo = e.index if e.pressed else -1
			if e.pressed:
				_ir(e.position.x, false)
			else:
				quis.emit(_parte, true)         # vale onde o dedo estava; quando o app sai da frente, a posicao vem zerada
		elif e is InputEventScreenDrag and e.index == _dedo:
			_ir(e.position.x, false)

	func _ir(x: float, soltou: bool) -> void:
		_parte = clampf((x - 14.0) / (size.x - 28.0), 0.0, 1.0)
		queue_redraw()
		quis.emit(_parte, soltou)

	func _draw() -> void:
		var y := size.y * 0.62
		var a := 14.0
		var w := size.x - 28.0
		draw_line(Vector2(a, y), Vector2(a + w, y), Estilo.BORDA, 16, true)
		draw_circle(Vector2(a, y), 8, Estilo.BORDA if _parte <= 0 else Estilo.AZUL, true, -1, true)
		draw_circle(Vector2(a + w, y), 8, Estilo.BORDA, true, -1, true)
		draw_line(Vector2(a, y), Vector2(a + w * _parte, y), Estilo.AZUL, 16, true)
		for m in marcas:
			var x: float = a + w * m.parte
			draw_line(Vector2(x, y - 14), Vector2(x, y - 26), CORES[m.nome], 5, true)
			draw_circle(Vector2(x, y - 32), 10, CORES[m.nome], true, -1, true)
		draw_circle(Vector2(a + w * _parte, y), 19, Estilo.TINTA, true, -1, true)
		draw_circle(Vector2(a + w * _parte, y), 13, Estilo.CREME, true, -1, true)
