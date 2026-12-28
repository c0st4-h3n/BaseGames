class_name Tela
extends CanvasLayer
## Controles e painel de ajustes da prova.

signal mudou(opcao: StringName, valor: Variant)
signal pediu_medicao
signal cancelou

const OPCOES := [
	[&"noite", "Hora", ["Dia", "Noite"], [false, true], 0],
	[&"inimigos", "Ressecados", ["0", "18", "40", "80"], [0, 18, 40, 80], 1],
	[&"desfoque", "Desfoque", ["Não", "Sim"], [false, true], 1],
	[&"sombra", "Sombras", ["Não", "Sim"], [false, true], 1],
	[&"brilho", "Brilho", ["Não", "Sim"], [false, true], 0],
	[&"suavizar", "Bordas lisas", ["Não", "2x", "4x"], [0, 1, 2], 1],
	[&"nitidez", "Nitidez do 3D", ["60%", "80%", "100%"], [0.6, 0.8, 1.0], 2],
	[&"mato", "Mato e flores", ["Não", "Sim"], [false, true], 1],
	[&"mexida", "Massa mexida", ["Não", "Sim"], [0.0, 1.0], 1],
	[&"poses", "Poses por segundo", ["8", "12", "15"], [8.0, 12.0, 15.0], 1],
	[&"passos", "Andar", ["Liso", "Em passos"], [false, true], 0],
]

var direcional: VirtualJoystick
var _margem := MarginContainer.new()
var _quadros: Label
var _detalhe: Label
var _ajustes: PanelContainer
var _abrir: HBoxContainer
var _resultado: PanelContainer
var _texto: Label
var _linhas: GridContainer
var _copiar: Button
var _titulo: Label
var _faixa: PanelContainer
var _faixa_texto: Label
var _grupos := {}
var _relatorio := ""
var _recorte := {}


func _ready() -> void:
	var raiz := Control.new()
	raiz.theme = Estilo.tema()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	_margem.set_anchors_preset(Control.PRESET_FULL_RECT)
	_margem.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_margem)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_margem.add_child(area)
	_fazer_direcional(area)
	_fazer_medidor(area)
	_fazer_ajustes(area)
	_fazer_resultado(raiz)
	_respeitar_recorte()
	get_viewport().size_changed.connect(_respeitar_recorte)
	# virar o celular de um lado para o outro muda o recorte sem mudar o tamanho, e nenhum sinal avisa
	var relogio := Timer.new()
	relogio.wait_time = 0.7
	relogio.autostart = true
	relogio.timeout.connect(_respeitar_recorte)
	add_child(relogio)


func mostrar_quadros(fps: float, gpu: float) -> void:
	_quadros.text = "%d quadros/s" % roundi(fps)
	_detalhe.text = ("GPU %.1f ms" % gpu).replace(".", ",") if gpu > 0.0 else "GPU sem medida"


## O botao de voltar do Android. Devolve falso se nao havia nada para fechar.
func voltar() -> bool:
	if _resultado.visible:
		_resultado.hide()
		return true
	if _ajustes.visible:
		_fechar_ajustes()
		return true
	return false


## Marca no painel o valor que esta valendo.
func marcar(opcao: StringName, valor: Variant) -> void:
	var g: Dictionary = _grupos[opcao]
	for i in g.botoes.size():
		Estilo.pintar(g.botoes[i], Estilo.AZUL if g.valores[i] == valor else Estilo.CREME)


func medindo(texto: String) -> void:
	_ajustes.hide()
	_resultado.hide()
	_abrir.hide()
	_faixa.visible = texto != ""
	_faixa_texto.text = texto
	if texto == "":
		_abrir.show()


func mostrar_resultado(titulo: String, tabela: Array[PackedStringArray], relatorio: String) -> void:
	medindo("")
	_titulo.text = titulo
	_relatorio = relatorio
	_copiar.text = "Copiar relatório"
	_copiar.visible = relatorio != ""
	_texto.visible = tabela.is_empty()
	_texto.text = relatorio if relatorio != "" else "O jogo saiu da frente no meio da medição.\nÉ só tocar em Fazer o teste de novo."
	for c in _linhas.get_children():
		c.queue_free()
	for i in tabela.size():
		for k in tabela[i].size():
			var r := Estilo.rotulo(tabela[i][k], 24, Estilo.CLARO if i == 0 or k > 1 else Estilo.TINTA)
			r.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if k == 0 else HORIZONTAL_ALIGNMENT_RIGHT
			_linhas.add_child(r)
	_resultado.show()


func _fechar_ajustes() -> void:
	_ajustes.hide()
	_abrir.show()


func _fazer_direcional(pai: Control) -> void:
	# a zona de toque e o quarto de baixo, na esquerda: o direcional nasce onde o polegar encostar
	direcional = VirtualJoystick.new()
	direcional.anchor_top = 0.35
	direcional.anchor_right = 0.42
	direcional.anchor_bottom = 1.0
	direcional.joystick_mode = VirtualJoystick.JOYSTICK_FOLLOWING
	direcional.joystick_size = 210.0
	direcional.tip_size = 98.0
	direcional.initial_offset_ratio = Vector2(0.2, 0.68)
	direcional.deadzone_ratio = 0.12
	direcional.add_theme_stylebox_override(&"normal_joystick", Estilo.bola(Color(Estilo.CREME, 0.35), 7))
	direcional.add_theme_stylebox_override(&"pressed_joystick", Estilo.bola(Color(Estilo.CREME, 0.45), 7))
	direcional.add_theme_stylebox_override(&"normal_tip", Estilo.bola(Estilo.CREME))
	direcional.add_theme_stylebox_override(&"pressed_tip", Estilo.bola(Color("ffe2ae")))
	pai.add_child(direcional)


func _fazer_medidor(pai: Control) -> void:
	var p := Estilo.painel()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pai.add_child(p)
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", -8)
	p.add_child(c)
	_quadros = Estilo.rotulo("…", 36)
	_quadros.custom_minimum_size.x = 210
	_detalhe = Estilo.rotulo("", 22, Estilo.CLARO)
	c.add_child(_quadros)
	c.add_child(_detalhe)

	_faixa = Estilo.painel()
	_faixa.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_faixa.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_faixa.grow_vertical = Control.GROW_DIRECTION_BEGIN
	pai.add_child(_faixa)
	var linha := HBoxContainer.new()
	linha.add_theme_constant_override(&"separation", 24)
	_faixa.add_child(linha)
	_faixa_texto = Estilo.rotulo("", 28)
	linha.add_child(_faixa_texto)
	var parar := Estilo.botao("Parar", Estilo.CORAL)
	parar.pressed.connect(cancelou.emit)
	linha.add_child(parar)
	_faixa.hide()


func _fazer_ajustes(pai: Control) -> void:
	_abrir = HBoxContainer.new()
	_abrir.add_theme_constant_override(&"separation", 14)
	_abrir.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_abrir.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	pai.add_child(_abrir)
	var medir := Estilo.botao("Fazer o teste", Estilo.VERDE, 220)
	medir.pressed.connect(pediu_medicao.emit)
	_abrir.add_child(medir)
	var ajustar := Estilo.botao("Ajustes", Estilo.CREME, 150)
	ajustar.pressed.connect(func() -> void: _ajustes.show(); _abrir.hide())
	_abrir.add_child(ajustar)

	_ajustes = Estilo.painel()
	_ajustes.anchor_left = 1.0
	_ajustes.anchor_right = 1.0
	_ajustes.anchor_bottom = 1.0
	_ajustes.offset_left = -690
	_ajustes.hide()
	pai.add_child(_ajustes)
	var tudo := VBoxContainer.new()
	tudo.add_theme_constant_override(&"separation", 10)
	_ajustes.add_child(tudo)

	var topo := HBoxContainer.new()
	topo.add_theme_constant_override(&"separation", 12)
	tudo.add_child(topo)
	var titulo := Estilo.rotulo("Ajustes", 40)
	titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(titulo)
	var fechar := Estilo.botao("Fechar")
	fechar.pressed.connect(_fechar_ajustes)
	var ultimo := Estilo.botao("Último resultado")
	ultimo.pressed.connect(func() -> void:
		mostrar_resultado("Último resultado", [], FileAccess.get_file_as_string(Prova.GUARDADO)))
	topo.add_child(ultimo)
	topo.add_child(fechar)
	_ajustes.visibility_changed.connect(func() -> void: ultimo.visible = FileAccess.file_exists(Prova.GUARDADO))

	var rolar := ScrollContainer.new()
	rolar.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rolar.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tudo.add_child(rolar)
	var lista := VBoxContainer.new()
	lista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lista.add_theme_constant_override(&"separation", 10)
	rolar.add_child(lista)
	for o: Array in OPCOES:
		var l := HBoxContainer.new()
		l.add_theme_constant_override(&"separation", 8)
		var r := Estilo.rotulo(o[1], 26)
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_child(r)
		var botoes: Array[Button] = []
		for i in o[2].size():
			var b := Estilo.botao(o[2][i])
			b.mouse_filter = Control.MOUSE_FILTER_PASS    # deixa rolar a lista com o dedo em cima do botao
			b.pressed.connect(func() -> void: mudou.emit(o[0], o[3][i]))
			l.add_child(b)
			botoes.append(b)
		_grupos[o[0]] = {botoes = botoes, valores = o[3]}
		lista.add_child(l)


func _fazer_resultado(pai: Control) -> void:
	_resultado = Estilo.painel(36)
	_resultado.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_resultado.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_resultado.grow_vertical = Control.GROW_DIRECTION_BOTH
	_resultado.hide()
	pai.add_child(_resultado)
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 12)
	_resultado.add_child(c)
	_titulo = Estilo.rotulo("", 42)
	c.add_child(_titulo)
	_linhas = GridContainer.new()
	_linhas.columns = 5
	_linhas.add_theme_constant_override(&"h_separation", 30)
	_linhas.add_theme_constant_override(&"v_separation", -5)
	c.add_child(_linhas)
	_texto = Estilo.rotulo("", 20)
	c.add_child(_texto)
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 14)
	c.add_child(l)
	_copiar = Estilo.botao("Copiar relatório", Estilo.AZUL)
	_copiar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_copiar.pressed.connect(func() -> void:
		DisplayServer.clipboard_set(_relatorio)
		_copiar.text = "Copiado! Agora é só colar")
	l.add_child(_copiar)
	var ok := Estilo.botao("Fechar")
	ok.pressed.connect(func() -> void: _resultado.hide())
	l.add_child(ok)


## Nada embaixo do furo da camera nem da curva da tela.
func _respeitar_recorte() -> void:
	var janela := Vector2(DisplayServer.window_get_size())
	var livre := Rect2(DisplayServer.get_display_safe_area())
	var escala := get_viewport().get_visible_rect().size / janela
	var m := {left = 30.0, top = 24.0, right = 30.0, bottom = 24.0}
	if OS.has_feature("mobile") and livre.has_area():
		m.left = maxf(m.left, livre.position.x * escala.x + 10)
		m.top = maxf(m.top, livre.position.y * escala.y + 10)
		m.right = maxf(m.right, (janela.x - livre.end.x) * escala.x + 10)
		m.bottom = maxf(m.bottom, (janela.y - livre.end.y) * escala.y + 10)
	if m == _recorte:
		return
	_recorte = m
	for lado: String in m:
		_margem.add_theme_constant_override("margin_" + lado, int(m[lado]))
