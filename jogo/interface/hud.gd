class_name Hud
extends CanvasLayer
## O que fica na tela enquanto joga: direcional, botao de acao, barra, dia, moedas e avisos.
## So mostra e avisa o que foi tocado. Quem decide e a principal.

signal apertou                                  ## o dedo encostou no botao de acao
signal soltou
signal escolheu(id: String)
signal pausou
signal quis_construir
signal quis_caderno
signal apertou_segunda                          ## o botao pequeno, em cima do grande

const BARRA := ["enxada", "repolho", "milho", "abobora"]
const BOTAO := 200.0

var raiz := Control.new()                       ## os paineis entram aqui, por cima de tudo
var direcional: VirtualJoystick
var _area := Control.new()
var _acao: Button
var _acao_icone: TextureRect
var _acao_nome: Label
var _acao_atual := ["", ""]
var _segunda: Button
var _segunda_icone: TextureRect
var _segunda_nome := Estilo.rotulo("", 24)
var _casas: Dictionary[String, Button] = {}
var _contas: Dictionary[String, Label] = {}
var _construir: Button
var _anel: Anel
var _dia: Label
var _moedas: Label
var _mochila: Label
var _rumo := Rumo.new()
var _rumo_barra := Rumo.new()                   ## aponta o que tocar na barra
var _dica: PanelContainer
var _dica_texto: Label
var _recado: PanelContainer
var _aviso: PanelContainer
var _aviso_texto: Label
var _recado_texto: Label
var _cortina := ColorRect.new()
var _cortina_texto: Label
var _some: Tween
var _pulos: Dictionary[Control, Tween] = {}


func _ready() -> void:
	raiz.theme = Estilo.tema()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	var margem := Recorte.new()
	raiz.add_child(margem)
	raiz.add_child(_rumo)
	raiz.move_child(_rumo, 0)
	_rumo.hide()
	_rumo_barra.rotation = PI / 2
	_rumo_barra.hide()
	_area.add_child(_rumo_barra)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(_area)
	direcional = Estilo.direcional()
	_area.add_child(direcional)
	_fazer_topo()
	_fazer_barra()
	_fazer_acao()
	_fazer_avisos()
	_fazer_cortina()


# ------------------------------------------------------------------ mostrar
func mostrar_acao(icone: String, nome: String) -> void:
	if _acao_atual == [icone, nome]:
		return
	_acao_atual = [icone, nome]
	_acao_icone.texture = Acervo.figura(icone)
	_acao_nome.text = nome
	Estilo.pintar_redondo(_acao, Estilo.CORAL if nome != "" else Color("c9b79d"), BOTAO)
	_acao_icone.modulate.a = 1.0 if nome != "" else 0.45


## O que mais da para fazer com o mesmo alvo. Nome vazio esconde.
func mostrar_segunda(icone: String, nome: String) -> void:
	_segunda.visible = nome != ""
	if nome != "" and _segunda_nome.text != nome:
		_segunda_nome.text = nome
		_segunda_icone.texture = Acervo.figura(icone)


func mostrar_bolsa(e: Economia) -> void:
	if _moedas.text != str(e.moedas):
		_moedas.text = str(e.moedas)
		pular(_moedas)
	if _mochila.text != str(e.na_mochila()):
		_mochila.text = str(e.na_mochila())
		pular(_mochila)
	for id in _contas:
		var n: int = e.sementes[id]
		_contas[id].text = str(n)
		_casas[id].get_child(0).modulate.a = 1.0 if n > 0 else 0.4


func mostrar_escolha(id: String) -> void:
	for k: String in BARRA:
		var s := Estilo.caixa(Color("ffe2ae") if k == id else Estilo.CREME, 24, 5, 8)
		if k == id:
			s.set_border_width_all(6)
			s.border_color = Estilo.CORAL
		for e: StringName in [&"normal", &"hover", &"pressed"]:
			_casas[k].add_theme_stylebox_override(e, s)
	if _casas.has(id):
		pular(_casas[id].get_child(0))


func mostrar_dia(numero: int, parte: float, noite: float) -> void:
	var t := "Dia %d" % numero
	if _dia.text != t:
		_dia.text = t
	_anel.mostrar(parte, noite)


## Frase da dica do comeco. Vazia esconde.
func dica(frase: String) -> void:
	_dica.visible = frase != ""
	if frase != "" and _dica_texto.text != frase:
		_dica_texto.text = frase
		pular(_dica)


## Aviso que fica: o ataque de hoje a noite. Vazio esconde.
func aviso(frase: String) -> void:
	_aviso.visible = frase != ""
	_aviso_texto.text = frase


## O alvo da dica saiu da tela: uma seta em volta do personagem diz para que lado ir. Tudo em pontos da tela.
func apontar_fora(alvo: Vector2, heroi: Vector2, ligada: bool) -> void:
	_rumo.visible = ligada and not Rect2(Vector2.ZERO, raiz.size).grow(-30).has_point(alvo)
	if _rumo.visible:
		var d := (alvo - heroi).normalized()
		_rumo.position = heroi + d * 165.0
		_rumo.rotation = d.angle()


## Aponta uma casa da barra, ou nenhuma.
func apontar_barra(id: String) -> void:
	_rumo_barra.visible = _casas.has(id)
	_rumo_barra.rotation = PI / 2 if id != "construir" else -PI / 2
	if _rumo_barra.visible:
		var c := _casas[id]
		var sobe := 6.0 if Time.get_ticks_msec() / 350 % 2 == 0 else 0.0
		_rumo_barra.global_position = c.global_position + Vector2(c.size.x * 0.5, -48.0 - sobe if id != "construir" else c.size.y + 48.0 + sobe)


## Solta o que os dedos estavam segurando. Ao sair do app, nem todo aparelho avisa que o dedo levantou.
static func soltar_dedos() -> void:
	for i in 10:
		var e := InputEventScreenTouch.new()
		e.index = i
		e.pressed = false
		e.canceled = true
		Input.parse_input_event(e)
	Input.flush_buffered_events()


## Recado curto que some sozinho.
func recado(frase: String, segundos := 2.6) -> void:
	_recado_texto.text = frase
	_recado.show()
	_recado.modulate.a = 1.0
	if _some:
		_some.kill()
	_some = create_tween()
	_some.tween_interval(segundos)
	_some.tween_property(_recado, "modulate:a", 0.0, 0.3)
	_some.tween_callback(_recado.hide)


## Fecha a cortina, chama `no_escuro` e abre de novo.
func escurecer(frase: String, no_escuro: Callable) -> Signal:
	_cortina_texto.text = frase
	_cortina.modulate.a = 0.0
	_cortina.show()
	var t := create_tween()
	t.tween_property(_cortina, "modulate:a", 1.0, 0.45)
	t.tween_callback(no_escuro)
	t.tween_interval(0.7)
	t.tween_property(_cortina, "modulate:a", 0.0, 0.5)
	t.tween_callback(_cortina.hide)
	return t.finished


## Esconde os controles quando um painel abre, para nada ficar tocavel embaixo dele.
func mostrar_controles(sim: bool) -> void:
	_area.visible = sim


func pular(c: Control) -> void:
	if _pulos.has(c) and _pulos[c]:
		_pulos[c].kill()
	c.pivot_offset = c.size * 0.5
	c.scale = Vector2.ONE * 1.22
	_pulos[c] = create_tween()
	_pulos[c].tween_property(c, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ------------------------------------------------------------------ montar
func _fazer_topo() -> void:
	var l := HBoxContainer.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_constant_override(&"separation", 14)
	_area.add_child(l)
	_anel = Anel.new()
	_dia = Estilo.rotulo("Dia 1", 32)
	l.add_child(_ficha([_anel, _dia]))
	_moedas = Estilo.rotulo("0", 32)
	_moedas.custom_minimum_size.x = 44
	l.add_child(_ficha([Estilo.icone("moeda", 48), _moedas]))
	_mochila = Estilo.rotulo("0", 32)
	_mochila.custom_minimum_size.x = 24
	l.add_child(_ficha([Estilo.icone("mochila", 48), _mochila]))

	var pausa := Estilo.botao("")
	pausa.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	pausa.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	pausa.pressed.connect(pausou.emit)
	_por_no_meio(pausa, Estilo.icone("pausa", 52))
	_area.add_child(pausa)
	_construir = Estilo.botao("", Color("ffe2ae"))
	_construir.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_construir.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_construir.offset_right = -Estilo.TOQUE - 16
	_construir.offset_left = _construir.offset_right - Estilo.TOQUE
	_construir.pressed.connect(quis_construir.emit)
	_por_no_meio(_construir, Estilo.icone("construir", 66))
	_area.add_child(_construir)
	_casas["construir"] = _construir
	var caderno := Estilo.botao("", Color("ffe2ae"))
	caderno.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	caderno.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	caderno.offset_right = -2 * (Estilo.TOQUE + 16)
	caderno.offset_left = caderno.offset_right - Estilo.TOQUE
	caderno.pressed.connect(quis_caderno.emit)
	_por_no_meio(caderno, Estilo.icone("caderno", 62))
	_area.add_child(caderno)
	_casas["caderno"] = caderno


func _ficha(coisas: Array) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 6, 14))
	p.custom_minimum_size.y = 76
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 10)
	p.add_child(l)
	for c: Control in coisas:
		c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(c)
	return p


func _fazer_barra() -> void:
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 10)
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	l.anchor_left = 0.55
	l.anchor_right = 0.55
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_area.add_child(l)
	for id: String in BARRA:
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(108, 108)
		_por_no_meio(b, Estilo.icone(id if id == "enxada" else "semente_" + id, 72))
		if id != "enxada":
			var n := Estilo.rotulo("0", 26)
			n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 6)
			n.grow_horizontal = Control.GROW_DIRECTION_BEGIN
			n.grow_vertical = Control.GROW_DIRECTION_BEGIN
			n.add_theme_constant_override(&"outline_size", 10)
			n.add_theme_color_override(&"font_outline_color", Estilo.CREME)
			b.add_child(n)
			_contas[id] = n
		# button_down: escolher na hora em que o dedo encosta, sem esperar soltar
		b.button_down.connect(escolheu.emit.bind(id))
		Estilo.com_som(b, "escolher")
		l.add_child(b)
		_casas[id] = b


func _fazer_acao() -> void:
	_acao = Estilo.redondo(Estilo.CORAL, BOTAO)
	_acao.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_acao.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_acao.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_acao.offset_right = -14
	_acao.offset_left = -14 - BOTAO
	_acao.offset_bottom = -10
	_acao.offset_top = -10 - BOTAO
	_acao.button_down.connect(apertou.emit)
	_acao.button_up.connect(soltou.emit)
	_area.add_child(_acao)
	_acao_icone = Estilo.icone("mao", 92)
	_por_no_meio(_acao, _acao_icone)
	_acao_icone.offset_top -= 22
	_acao_icone.offset_bottom -= 22
	_acao_nome = Estilo.rotulo("", 30, Color.WHITE)
	_acao_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_acao_nome.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_acao_nome.offset_top = -78
	_acao_nome.offset_bottom = -30
	_acao_nome.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_acao.add_child(_acao_nome)
	_segunda = Estilo.redondo(Color("ffe2ae"), 118)
	_segunda.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_segunda.offset_right = -14 - BOTAO - 18
	_segunda.offset_left = _segunda.offset_right - 118
	_segunda.offset_bottom = -150
	_segunda.offset_top = _segunda.offset_bottom - 118
	_segunda.pressed.connect(apertou_segunda.emit)
	_area.add_child(_segunda)
	_segunda_icone = Estilo.icone("mao", 58)
	_por_no_meio(_segunda, _segunda_icone)
	_segunda_icone.offset_top -= 12
	_segunda_icone.offset_bottom -= 12
	_segunda_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_segunda_nome.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_segunda_nome.offset_top = -46
	_segunda_nome.offset_bottom = -12
	_segunda_nome.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_segunda.add_child(_segunda_nome)
	_segunda.hide()


func _fazer_avisos() -> void:
	_aviso_texto = Estilo.rotulo("", 27, Color.WHITE)
	_aviso = _ficha([Estilo.icone("farelo", 50), _aviso_texto])
	_aviso.add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CORAL, 34, 6, 16))
	_aviso.position.y = 90
	_aviso.hide()
	_area.add_child(_aviso)

	_dica = Estilo.painel(26)
	_dica.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dica.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_dica.anchor_left = 0.62
	_dica.anchor_right = 0.62
	_dica.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_dica_texto = Estilo.rotulo("", 27)
	_dica_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_dica_texto.custom_minimum_size.x = 520
	_dica_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_dica.add_child(_dica_texto)
	_dica.hide()
	_area.add_child(_dica)

	_recado = Estilo.painel(26)
	_recado.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_recado.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_recado.anchor_left = 0.55
	_recado.anchor_right = 0.55
	_recado.offset_bottom = -160
	_recado.offset_top = -160
	_recado.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_recado.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_recado_texto = Estilo.rotulo("", 28)
	_recado.add_child(_recado_texto)
	_recado.hide()
	raiz.add_child(_recado)                     # fora da area dos controles: tem que aparecer com painel aberto


func _fazer_cortina() -> void:
	_cortina.color = Color("241a2e")
	_cortina.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cortina.hide()
	_cortina_texto = Estilo.rotulo("", 54, Estilo.CREME)
	_cortina_texto.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cortina_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cortina_texto.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_cortina.add_child(_cortina_texto)
	_cortina.z_index = 10
	raiz.add_child(_cortina)


static func _por_no_meio(pai: Control, c: Control) -> void:
	pai.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER)


class Rumo extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_circle(Vector2.ZERO, 38, Estilo.CREME, true, -1, true)
		# com cabo: um triangulo sozinho, girado, parece apontar para qualquer um dos tres cantos
		draw_colored_polygon(PackedVector2Array([Vector2(25, 0), Vector2(3, -19), Vector2(3, 19)]), Estilo.CORAL)
		draw_rect(Rect2(-20, -7.5, 24, 15), Estilo.CORAL)


## O relogio do dia: um anel que enche, com sol ou lua no meio.
class Anel extends Control:
	var _parte := 0.0
	var _noite := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(54, 54)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func mostrar(parte: float, noite: float) -> void:
		# so redesenha quando muda o bastante para aparecer
		if absf(parte - _parte) < 0.004 and absf(noite - _noite) < 0.05:
			return
		_parte = parte
		_noite = noite
		queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		draw_arc(c, 22, 0, TAU, 40, Estilo.BORDA, 9, true)
		var cor := Color("f2b632").lerp(Estilo.AZUL, _noite)
		if _parte > 0.01:
			draw_arc(c, 22, -PI / 2, -PI / 2 + TAU * _parte, 40, cor, 9, true)
		draw_circle(c, 11, cor, true, -1, true)
		if _noite > 0.5:
			draw_circle(c + Vector2(5, -4), 9, Estilo.CREME, true, -1, true)
