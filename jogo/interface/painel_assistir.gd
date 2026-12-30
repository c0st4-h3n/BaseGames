class_name PainelAssistir
extends Control
## A tela da noite. Na rua: direcional, o botao grande com a ajuda da vez, o apito e as setas de onde esta a confusao.
## Na janela: velocidade, dormir e sair para ajudar. No replay: linha do tempo, pausar e "Reforcar aqui".
## So mostra e avisa. Quem decide e assistir.gd.

signal arrastou(de: Vector2, para: Vector2)
signal tocou_pausa
signal tocou_velocidade
signal quis_ir(parte: float, soltou: bool)
signal quis_seguir
signal quis_reforcar
signal quis_sair
signal quis_janela                              ## da rua para dentro de casa
signal quis_rua                                 ## de casa para a rua
signal apertou                                  ## o dedo encostou no botao grande
signal soltou
signal apitou

enum Modo { RUA, JANELA, REPLAY }

const BOTAO := 200.0
const NOMES := {&"lanterna": "Espantar", &"recarregar": "Recarregar", &"levantar": "Levantar"}
const PEDRA := Color("c9b79d")                  ## botao sem nada para fazer agora

var modo := Modo.JANELA
var linha := LinhaDoTempo.new()
var setas := Setas.new()
var _titulo: Label
var _conta: Label
var _rosto: TextureRect
var _frase: Label
var _frase_icone: TextureRect
var _frase_caixa: PanelContainer
var _fixa := ["", ""]                           ## a frase que volta quando as outras passam: [icone, frase]
var _sair: Button
var _janela: Button
var _sair_para_a_rua: Button
var _velocidade: Array[Button] = []
var _seguir: Button
var _tocar: Button
var _tocar_icone: TextureRect
var _replay: Control
var _vivo: Control
var _rua: Control
var _acao: Button
var _acao_icone: TextureRect
var _acao_nome: Label
var _acao_atual := [&"", false]
var _apito: Button
var _apito_conta: Label
var _anel := Espera.new()
var _anel_do_apito := Espera.new()
var _tempo: Label
var _some: Tween
var _pulos: Dictionary[Control, Tween] = {}
var _tocando: Texture2D
var _pausado: Texture2D


func montar() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	_tocando = Acervo.figura("pausar2")
	_pausado = Acervo.figura("tocar")
	var tela := Control.new()
	tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tela.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventScreenDrag and modo != Modo.RUA:
			arrastou.emit(e.position - e.relative, e.position))
	add_child(tela)
	var margem := Recorte.new()
	add_child(margem)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(area)
	setas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	area.add_child(setas)
	_fazer_rua(area)
	_fazer_topo(area)
	_fazer_janela(area)
	_fazer_replay(area)


# ------------------------------------------------------------------ montar
func _fazer_topo(area: Control) -> void:
	var ficha := Estilo.painel(18)
	ficha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(ficha)
	var h := HBoxContainer.new()
	h.add_theme_constant_override(&"separation", 12)
	ficha.add_child(h)
	_rosto = Estilo.icone("farelo", 60)
	h.add_child(_rosto)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", -8)
	h.add_child(v)
	_titulo = Estilo.rotulo("", 28)
	v.add_child(_titulo)
	_conta = Estilo.rotulo("", 24, Estilo.CLARO)
	v.add_child(_conta)

	_frase_caixa = Estilo.painel(22)
	_frase_caixa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_frase_caixa.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_frase_caixa.anchor_left = 0.5
	_frase_caixa.anchor_right = 0.5
	_frase_caixa.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 14)
	_frase_caixa.add_child(f)
	_frase_icone = Estilo.icone("farelo", 58)
	f.add_child(_frase_icone)
	_frase = Estilo.rotulo("", 28)
	_frase.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	f.add_child(_frase)
	_frase_caixa.hide()
	area.add_child(_frase_caixa)

	_sair = Estilo.botao("", Estilo.CREME, 190)
	_sair.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_sair.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_sair.pressed.connect(quis_sair.emit)
	area.add_child(_sair)
	_janela = Estilo.botao("Ver da janela", Estilo.CREME, 262)
	_janela.icon = Acervo.figura("janela")
	_janela.expand_icon = true
	_janela.add_theme_constant_override(&"icon_max_width", 56)
	_janela.add_theme_constant_override(&"h_separation", 10)
	_janela.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_janela.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_janela.pressed.connect(quis_janela.emit)
	area.add_child(_janela)


func _fazer_rua(area: Control) -> void:
	_rua = Control.new()
	_rua.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rua.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_rua)
	_rua.add_child(Estilo.direcional())
	_acao = Estilo.redondo(PEDRA, BOTAO)
	_no_canto(_acao, BOTAO, 14, 10)
	_acao.button_down.connect(apertou.emit)
	_acao.button_up.connect(soltou.emit)
	Estilo.soltar_ao_sumir(_acao)
	_rua.add_child(_acao)
	_acao_icone = Estilo.icone("lanterna", 96)
	_no_meio(_acao, _acao_icone, -20)
	_acao_nome = Estilo.rotulo("", 28, Color.WHITE)
	_acao_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_acao_nome.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_acao_nome.offset_top = -76
	_acao_nome.offset_bottom = -30
	_acao_nome.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_acao.add_child(_acao_nome)
	_anel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_acao.add_child(_anel)

	_apito = Estilo.redondo(Color("ffe2ae"), 124)
	_no_canto(_apito, 124, 14 + BOTAO + 26, 128)
	_apito.pressed.connect(apitou.emit)
	_rua.add_child(_apito)
	_no_meio(_apito, Estilo.icone("apito", 70), -5)
	_apito_conta = Estilo.rotulo("", 27)
	_apito_conta.add_theme_constant_override(&"outline_size", 10)
	_apito_conta.add_theme_color_override(&"font_outline_color", Estilo.CREME)
	_apito_conta.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_apito_conta.position += Vector2(-34, -46)
	_apito_conta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_apito.add_child(_apito_conta)
	_anel_do_apito.grosso = 9.0
	_anel_do_apito.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_apito.add_child(_anel_do_apito)


func _fazer_janela(area: Control) -> void:
	_vivo = HBoxContainer.new()
	_vivo.add_theme_constant_override(&"separation", 16)
	_vivo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_vivo.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_vivo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(_vivo)
	_vivo.add_child(_botao_velocidade())
	_sair_para_a_rua = Estilo.botao("Sair e ajudar", Estilo.CORAL, 290)
	_sair_para_a_rua.icon = Acervo.figura("lanterna")
	_sair_para_a_rua.expand_icon = true
	_sair_para_a_rua.add_theme_constant_override(&"icon_max_width", 60)
	_sair_para_a_rua.add_theme_constant_override(&"h_separation", 10)
	_sair_para_a_rua.pressed.connect(quis_rua.emit)
	_vivo.add_child(_sair_para_a_rua)

	_seguir = Estilo.botao("Seguir a ação", Estilo.AZUL, 230)
	_seguir.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_seguir.pressed.connect(quis_seguir.emit)
	_seguir.hide()
	area.add_child(_seguir)


func _fazer_replay(area: Control) -> void:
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
	_no_meio(_tocar, _tocar_icone)
	_tocar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_tocar.pressed.connect(tocou_pausa.emit)
	b.add_child(_tocar)
	linha.quis.connect(quis_ir.emit)
	linha.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_child(linha)
	_tempo = Estilo.rotulo("0:00", 26, Estilo.CLARO)
	_tempo.custom_minimum_size.x = 60
	b.add_child(_tempo)
	var v := _botao_velocidade()
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.add_child(v)


func _botao_velocidade() -> Button:
	var b := Estilo.botao("1x", Estilo.CREME, 110)
	b.pressed.connect(tocou_velocidade.emit)
	_velocidade.append(b)
	return b


static func _no_canto(c: Control, lado: float, da_direita: float, de_baixo: float) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	c.offset_right = -da_direita
	c.offset_left = -da_direita - lado
	c.offset_bottom = -de_baixo
	c.offset_top = -de_baixo - lado


static func _no_meio(pai: Control, c: Control, sobe := 0.0) -> void:
	pai.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	c.offset_top += sobe
	c.offset_bottom += sobe


# ------------------------------------------------------------------ mostrar
func abrir(titulo: String, em: Modo, rosto := "farelo") -> void:
	_titulo.text = titulo
	_rosto.texture = Acervo.figura(rosto)
	_fixa = ["", ""]
	_frase_caixa.hide()
	mudar(em)
	show()
	_pular(_titulo.get_parent().get_parent().get_parent())


## Rua, janela ou replay: troca so os controles.
func mudar(em: Modo) -> void:
	modo = em
	_replay.visible = em == Modo.REPLAY
	_vivo.visible = em == Modo.JANELA
	_rua.visible = em == Modo.RUA
	_janela.visible = em == Modo.RUA
	_sair.visible = em != Modo.RUA
	_sair.text = "Fechar" if em == Modo.REPLAY else "Dormir"
	_acao_atual = [&"", false]
	setas.mostrar([])
	solta(false)
	for c: Control in {Modo.RUA: [_acao, _apito, _janela], Modo.JANELA: [_sair_para_a_rua, _sair], Modo.REPLAY: [_tocar]}[em]:
		_pular(c)


func contar(cairam: int, vieram: int) -> void:
	_conta.text = "%d de %d caíram" % [cairam, vieram]


## O botao grande: qual ajuda, se da para fazer agora, e quanto falta (1 = acabou de usar, 0 = pronta).
func mostrar_ajuda(tipo: StringName, pode: bool, falta: float) -> void:
	_anel.mostrar(falta, pode)
	if _acao_atual == [tipo, pode]:
		return
	_acao_atual = [tipo, pode]
	_acao_icone.texture = Acervo.figura(String(tipo))
	_acao_icone.modulate.a = 1.0 if pode else 0.55
	_acao_nome.text = NOMES[tipo] if pode else ""
	Estilo.pintar_redondo(_acao, Estilo.CORAL if pode else PEDRA, BOTAO)
	if pode:
		_pular(_acao_icone)


## Sem apito o botao nem aparece.
func mostrar_apito(tem: int, falta: float) -> void:
	_apito.visible = tem > 0
	_apito_conta.text = str(tem) if tem > 1 else ""
	_anel_do_apito.mostrar(falta, tem > 0)


func falar(frase: String, segundos := 3.0, icone := "") -> void:
	_por_frase(icone, frase)
	if _some:
		_some.kill()
	_some = create_tween()
	_some.tween_interval(segundos)
	_some.tween_callback(func() -> void:
		if _fixa[1] != "":
			_por_frase(_fixa[0], _fixa[1])
		else:
			_some = create_tween()
			_some.tween_property(_frase_caixa, "scale", Vector2.ONE * 0.6, 0.12)
			_some.parallel().tween_property(_frase_caixa, "modulate:a", 0.0, 0.12)
			_some.tween_callback(_frase_caixa.hide))


## A frase de quem ensina: fica ate mudar, e volta depois das outras.
func ensinar(icone: String, frase: String) -> void:
	if _fixa == [icone, frase]:
		return
	var tinha: bool = _fixa[1] != ""
	_fixa = [icone, frase]
	if frase != "":
		if _some == null or not _some.is_running():
			_por_frase(icone, frase)
	elif tinha and (_some == null or not _some.is_running()):
		_frase_caixa.hide()


func _por_frase(icone: String, frase: String) -> void:
	_frase_icone.visible = icone != ""
	if icone != "":
		_frase_icone.texture = Acervo.figura(icone)
	_frase.text = frase
	_frase_caixa.show()
	_frase_caixa.modulate.a = 1.0
	_frase_caixa.reset_size()
	_pular(_frase_caixa)


func andar(passos: int, total: int, parado: bool, velocidade: int) -> void:
	if modo == Modo.RUA:
		return
	var t := "%d:%02d" % [passos / 600, passos / 10 % 60]
	if _tempo.text != t:
		_tempo.text = t
	linha.mostrar(float(passos) / maxi(1, total))
	_tocar_icone.texture = _pausado if parado else _tocando
	for b in _velocidade:
		b.text = "%dx" % velocidade


## A camera saiu de perto da acao: oferece voltar.
func solta(sim: bool) -> void:
	_seguir.visible = sim


## Entra com um pulinho, como tudo de massinha.
func _pular(c: Control) -> void:
	if _pulos.has(c) and _pulos[c]:
		_pulos[c].kill()
	c.pivot_offset = c.size.max(c.get_combined_minimum_size()) * 0.5
	c.scale = Vector2.ONE * 0.8
	_pulos[c] = create_tween()
	_pulos[c].tween_property(c, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## O anel em volta do botao: vai fechando enquanto a ajuda recarrega e fica inteiro quando da para usar.
class Espera extends Control:
	var grosso := 13.0
	var _falta := -1.0
	var _acesa := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func mostrar(falta: float, acesa: bool) -> void:
		if absf(falta - _falta) < 0.008 and acesa == _acesa and (falta > 0.0) == (_falta > 0.0):
			return
		_falta = falta
		_acesa = acesa
		queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.5 + grosso * 0.35
		draw_arc(c, r, 0, TAU, 72, Estilo.CREME, grosso + 7.0, true)
		if _falta <= 0.0:
			draw_arc(c, r, 0, TAU, 72, Color("f2b632") if _acesa else Estilo.BORDA, grosso, true)
			return
		draw_arc(c, r, 0, TAU, 72, Estilo.BORDA, grosso, true)
		var ate := -PI / 2 + TAU * (1.0 - _falta)
		if _falta < 0.995:
			draw_arc(c, r, -PI / 2, ate, 72, Color("f2b632"), grosso, true)
		draw_circle(c + Vector2.from_angle(ate) * r, grosso * 0.72, Color("f2b632"), true, -1, true)


## Na beirada da tela, para que lado esta a confusao: o rosto de quem e uma ponta apontando.
class Setas extends Control:
	const RAIO := 40.0
	var lista: Array[Dictionary] = []           ## {onde, rumo, icone, grave}
	var _bate := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	## Cada item ja em pontos desta area. `bate` alterna a cada meio segundo, para as graves pularem.
	func mostrar(nova: Array[Dictionary], bate := false) -> void:
		if nova.is_empty() and lista.is_empty():
			return
		lista = nova
		_bate = bate
		queue_redraw()

	func _draw() -> void:
		for s in lista:
			var r: float = RAIO * (1.14 if s.grave and _bate else 1.0)
			var d: Vector2 = s.rumo
			var lado := d.orthogonal()
			var cor: Color = Estilo.CORAL if s.grave else Color("ffe2ae")
			var p: Vector2 = s.onde
			draw_circle(p + Vector2(0, 4), r + 3.0, Color(0, 0, 0, 0.18), true, -1, true)
			for x: Array in [[Estilo.CREME, 5.0], [cor, 0.0]]:
				var m: float = x[1]
				draw_colored_polygon(PackedVector2Array([p + d * (r + 24.0 + m * 1.3), p + d * r * 0.6 + lado * (r * 0.72 + m), p + d * r * 0.6 - lado * (r * 0.72 + m)]), x[0])
				draw_circle(p, r + m, x[0], true, -1, true)
			draw_circle(p, r - 6.0, Estilo.CREME, true, -1, true)
			var l := r * 1.3
			draw_texture_rect(Acervo.figura(s.icone), Rect2(p - Vector2(l, l) * 0.5, Vector2(l, l)), false)


## A noite inteira numa barra, com um sinal em cada estrago e, embaixo, um em cada ajuda da pessoa.
class LinhaDoTempo extends Control:
	signal quis(parte: float, soltou: bool)

	const CORES := {&"comeu": Color("5baa62"), &"rachou": Color("e8604a"), &"quebrou": Color("b9834f"), &"roubou": Color("f2b632"), &"levou": Color("9a7fc2")}
	const AJUDA := Color("f2b632")
	var marcas: Array[Dictionary] = []          ## {parte, nome}
	var ajudas: Array[Dictionary] = []          ## {parte, tipo}
	var _parte := 0.0
	var _dedo := -1

	func _init() -> void:
		custom_minimum_size = Vector2(300, 112)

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
		var y := size.y * 0.5
		var a := 14.0
		var w := size.x - 28.0
		draw_line(Vector2(a, y), Vector2(a + w, y), Estilo.BORDA, 16, true)
		draw_circle(Vector2(a, y), 8, Estilo.BORDA if _parte <= 0 else Estilo.AZUL, true, -1, true)
		draw_circle(Vector2(a + w, y), 8, Estilo.BORDA, true, -1, true)
		draw_line(Vector2(a, y), Vector2(a + w * _parte, y), Estilo.AZUL, 16, true)
		for m in marcas:
			var x: float = a + w * m.parte
			var cor: Color = CORES.get(m.nome, Estilo.CORAL)
			draw_line(Vector2(x, y - 14), Vector2(x, y - 24), cor, 5, true)
			draw_circle(Vector2(x, y - 32), 10, cor, true, -1, true)
		for m in ajudas:
			var x: float = a + w * m.parte
			draw_line(Vector2(x, y + 12), Vector2(x, y + 22), AJUDA, 5, true)
			draw_circle(Vector2(x, y + 36), 17, AJUDA, true, -1, true)
			draw_circle(Vector2(x, y + 36), 14, Estilo.CREME, true, -1, true)
			draw_texture_rect(Acervo.figura(String(m.tipo)), Rect2(x - 12, y + 24, 24, 24), false)
		draw_circle(Vector2(a + w * _parte, y), 19, Estilo.TINTA, true, -1, true)
		draw_circle(Vector2(a + w * _parte, y), 13, Estilo.CREME, true, -1, true)
