class_name PainelConstruir
extends Control
## A tela de construir. Escolher uma peca e na loja (construir_loja.gd), que ocupa a tela inteira. Aqui e o chao da fazenda, com uma barra
## embaixo: com a peca na mao, o que da para fazer com ela; sem nada na mao, guardar ou voltar para a loja. Quem decide e construir.gd.

signal saiu
signal escolheu(id: String)                     ## "guardar" = tirar pecas
signal quis_loja
signal confirmou
signal cancelou
signal girou
signal guardou
signal moveu
signal pintou(cor: int)
signal enfileirou(sim: bool)
signal tocou(evento: InputEvent)

const QUADRADO := Vector2(120, 116)             ## os botoes da barra

var mundo: Mundo
var loja := ConstruirLoja.new()
var _tela := Control.new()                      ## onde o dedo mexe na fazenda
var _margem := Recorte.new()
var _area := Control.new()
var _livre: PanelContainer                      ## sem nada na mao
var _mao: PanelContainer                        ## a peca que esta na mao
var _cores: PanelContainer                      ## a paleta, em cima da barra
var _moedas: Label
var _frase: Label
var _dita := ""                                 ## a frase inteira, sem as quebras
var _botoes: Dictionary[String, Button] = {}
var _mao_foto: TextureRect
var _mao_nome: Label
var _mao_linha := HBoxContainer.new()
var _modo := &""
var _na_mao := ""
var _cor := -1
var _em_fila := false
var _anda: Tween


func montar(de: Mundo) -> void:
	mundo = de
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventScreenTouch or e is InputEventScreenDrag:
			tocou.emit(e))
	add_child(_tela)
	add_child(_margem)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_margem.add_child(_area)
	_fazer_topo()
	_fazer_livre()
	_fazer_mao()
	_fazer_cores()
	loja.montar(mundo)
	add_child(loja)
	var fotos: Array[String] = []
	fotos.assign(mundo.ajustes.itens().keys() + mundo.ajustes.construcoes.map(func(c: Construcao) -> String: return c.id) + mundo.ajustes.roupas.map(func(r: Roupa) -> String: return r.id))
	add_child(FazendaAquece.new(fotos))
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


## A tela inteira vira loja. `id` ja chega na roda.
func abrir_loja(qual := "", id := "") -> void:
	show()
	_modo = &"?"
	_tela.hide()
	_margem.hide()
	loja.abrir(qual, id)


## O chao da fazenda, com a barra embaixo.
func ir_ao_chao() -> void:
	show()
	loja.fechar()
	_tela.show()
	_margem.show()
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)


# ------------------------------------------------------------------ o que esta na mao
## `modo`: "" nada na mao · por · fila · riscar · mover · escolhida · guardar. Sem `pode`, o botao verde apaga e diz por que.
func mostrar(modo: StringName, frase: String, pode := true, id := "", gira := false, pinta := false, cor := -1) -> void:
	_por_frase(frase, not pode)
	var c := mundo.ajustes.construcao(id)
	var com_mao := modo != &""
	if com_mao != (_modo != &"") or _modo == &"?":
		_trocar_faixa(com_mao)
	_modo = modo
	if not com_mao:
		_na_mao = ""
		return
	if id != _na_mao or modo == &"guardar":
		_na_mao = id
		_mao_foto.texture = Acervo.figura(id if c != null else "borracha")
		_mao_nome.text = c.nome if c != null else "Guardar peças"
		VilaPecas.pular(_mao_foto, 1.15)
	_cor = cor
	_em_fila = modo == &"fila"
	_escrever_linha(c, modo)
	var compra: bool = c != null and mundo.economia.pecas.get(id, 0) == 0 and modo not in [&"mover", &"escolhida"]
	var ok := _botoes.confirmar
	ok.visible = modo in [&"por", &"mover", &"riscar", &"fila"] and not (modo == &"fila" and c.lote == 1 and not compra)
	if c != null:
		var texto := "Pôr aqui"
		match modo:
			&"riscar", &"fila": texto = "Comprar" if c.lote == 1 else "Mais %d" % c.lote
			&"por": texto = "Pôr aqui" if not compra or c.tipo == "vila" else "Construir"
		VilaPecas.dizer(ok, texto)
		(ok.get_node(^"L/I") as TextureRect).texture = Acervo.figura("confirmar" if texto == "Pôr aqui" else "moeda")
	ok.set_meta(&"porque", frase if not pode else "")
	VilaPecas.acender(ok, pode, Estilo.VERDE)
	_botoes.girar.visible = gira
	_botoes.cor.visible = pinta
	_botoes.fila.visible = modo in [&"por", &"fila"] and c != null and c.tipo == "enfeite" and c.festa == ""
	_acender_quadrado(_botoes.fila, _em_fila)
	_botoes.mover.visible = modo == &"escolhida"
	_botoes.guardar.visible = modo == &"escolhida"
	if not pinta:
		_cores.hide()
	_acender_quadrado(_botoes.cor, _cores.visible)
	_marcar_cor()


## Enquanto o dedo risca ou arrasta, a barra sai da frente.
func recolher(sim: bool) -> void:
	if _modo == &"" or _modo == &"?":
		return
	var t := create_tween().set_parallel()
	t.tween_property(_mao, "modulate:a", 0.25 if sim else 1.0, 0.12)
	if sim:
		_cores.hide()


## A peca comprada pula na barra.
func comprou() -> void:
	VilaPecas.pular(_mao_foto, 1.25)
	VilaPecas.pular(_mao_linha, 1.08)


func sem_tinta() -> void:
	_por_frase("Acabou a tinta. O Tucano deixa mais na banca, quando janta." if mundo.vila.chegou("tucano") else "Falta tinta. Tem um vizinho pintor que ainda vai chegar.", true)
	VilaPecas.negar(_botoes.cor)


func _por_frase(frase: String, chama := false) -> void:
	var p := _frase.get_parent() as Control
	p.visible = frase != ""
	if frase != "" and _dita != frase:
		_dita = frase
		Hud._caber(_frase, frase)
		p.reset_size()
		_frase.add_theme_color_override(&"font_color", Estilo.CORAL.darkened(0.2) if chama else Estilo.TINTA)
		VilaPecas.pular(p, 1.05)


## Quantas tem, ou o preco inteiro com o que falta em vermelho.
func _escrever_linha(c: Construcao, modo: StringName) -> void:
	VilaPecas.esvaziar(_mao_linha)
	if c == null:
		_mao_linha.add_child(Estilo.rotulo("Passe o dedo", 28, Estilo.CLARO))
		return
	var tenho: int = mundo.economia.pecas.get(c.id, 0)
	if modo == &"escolhida" or modo == &"mover":
		_mao_linha.add_child(Estilo.rotulo("toque em outra para trocar" if modo == &"escolhida" else "de graça", 27, Estilo.CLARO))
		return
	if tenho > 0:
		_mao_linha.add_child(VilaPecas.ficha("você tem %d" % tenho, 28, Estilo.VERDE.darkened(0.3)))
	if tenho == 0 or modo == &"riscar":
		if c.lote > 1:
			_mao_linha.add_child(Estilo.rotulo("%d por" % c.lote, 28, Estilo.CLARO))
		_mao_linha.add_child(VilaPecas.preco(mundo.economia, c.preco, c.custa, 44) if c.preco > 0 or not c.custa.is_empty() else Estilo.rotulo("de graça", 28, Estilo.CLARO))


## A barra de quem nao tem nada na mao e a da peca trocam de lugar.
func _trocar_faixa(com_mao: bool) -> void:
	if _anda:
		_anda.kill()
	_livre.visible = true
	_mao.visible = true
	_mao.modulate.a = 1.0
	_cores.hide()
	_anda = create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for x: Array in [[_livre, not com_mao], [_mao, com_mao]]:
		var c: Control = x[0]
		var alto := c.get_combined_minimum_size().y
		_anda.tween_property(c, "offset_top", -alto if x[1] else 60.0, 0.22)
		_anda.tween_property(c, "offset_bottom", 0.0 if x[1] else 60.0 + alto, 0.22)
	_anda.chain().tween_callback(func() -> void:
		_livre.visible = not com_mao
		_mao.visible = com_mao)


## A tela fechou, por aqui ou pelo botao de voltar.
func largar() -> void:
	loja.fechar()
	hide()


func atualizar() -> void:
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)


# ------------------------------------------------------------------ montar
func _fazer_topo() -> void:
	var l := VilaPecas.linha(14)
	_area.add_child(l)
	var sair := VilaPecas.botao("Pronto", "confirmar", Estilo.VERDE, 210, 35)
	sair.custom_minimum_size.y = 100
	sair.name = "Pronto"
	sair.pressed.connect(saiu.emit)
	l.add_child(sair)
	_botoes.pronto = sair
	var p := VilaPecas.painel(Estilo.CREME, 14, 34, 6)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(p)
	var h := VilaPecas.linha(8)
	p.add_child(h)
	h.add_child(Estilo.icone("moeda", 54))
	_moedas = Estilo.rotulo("0", 38)
	_moedas.custom_minimum_size.x = 54
	h.add_child(_moedas)
	var f := VilaPecas.painel(VilaPecas.PAPEL, 24, 32, 6)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_preset(Control.PRESET_CENTER_TOP)
	f.anchor_left = 0.62
	f.anchor_right = 0.62
	f.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_frase = VilaPecas.ao_meio(Estilo.rotulo("", 30))
	_frase.add_theme_constant_override(&"line_spacing", -6)
	f.add_child(_frase)
	_area.add_child(f)


func _de_baixo(p: Control) -> void:
	_area.add_child(p)
	p.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN


func _fazer_livre() -> void:
	_livre = VilaPecas.painel(Estilo.CREME, 14, 36, 8)
	_de_baixo(_livre)
	var l := VilaPecas.linha(14)
	_livre.add_child(l)
	l.add_child(Estilo.icone("mover", 92))
	var t := Estilo.rotulo("Toque numa peça da fazenda para\nmover, girar, pintar ou guardar.", 30)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	t.add_theme_constant_override(&"line_spacing", -6)
	l.add_child(t)
	var tirar := Estilo.com_som(Button.new(), "escolher")
	tirar.focus_mode = Control.FOCUS_NONE
	tirar.custom_minimum_size = Vector2(150, QUADRADO.y)
	_figura_e_nome(tirar, "borracha", "Guardar", 25)
	VilaPecas.pintar_cartao(tirar, VilaPecas.TRIGO, 28)
	tirar.pressed.connect(escolheu.emit.bind("guardar"))
	l.add_child(tirar)
	_botoes.tirar = tirar
	var ir := VilaPecas.botao("Loja", "construir", Estilo.VERDE, 260, 38)
	ir.custom_minimum_size.y = QUADRADO.y
	ir.pressed.connect(quis_loja.emit)
	l.add_child(ir)
	_botoes.loja = ir


static func _figura_e_nome(b: Button, figura: String, nome: String, letra := 20, lado := 58.0) -> void:
	var v := VilaPecas.coluna(-9, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(v, Vector4(0, 2, 0, 8)))
	var i := Estilo.icone(figura, lado)
	i.name = "I"
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(i)
	var t := VilaPecas.ao_meio(Estilo.rotulo(nome, letra))
	v.add_child(t)


func _fazer_mao() -> void:
	_mao = VilaPecas.painel(Estilo.CREME, 14, 36, 8)
	_de_baixo(_mao)
	_mao.hide()
	var l := VilaPecas.linha(12)
	_mao.add_child(l)
	_mao_foto = Estilo.icone("moinho", 116)
	l.add_child(_mao_foto)
	var v := VilaPecas.coluna(-2, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	_mao_nome = Estilo.rotulo("", 36)
	_mao_nome.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(_mao_nome)
	_mao_linha.add_theme_constant_override(&"separation", 10)
	_mao_linha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mao_linha.custom_minimum_size.y = 50
	v.add_child(_mao_linha)
	for x: Array in [["mover", "Mover", "mover", moveu], ["girar", "Girar", "girar", girou], ["cor", "Cor", "tinta", null], ["fila", "Em fila", "fila", null], ["guardar", "Guardar", "mochila", guardou]]:
		var b := Estilo.com_som(Button.new())
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = QUADRADO
		_figura_e_nome(b, x[2], x[1], 25)
		_acender_quadrado(b, false)
		if x[3] is Signal:
			b.pressed.connect((x[3] as Signal).emit)
		b.hide()
		l.add_child(b)
		_botoes[x[0]] = b
	_botoes.cor.pressed.connect(_abrir_cores)
	_botoes.fila.pressed.connect(func() -> void: enfileirou.emit(not _em_fila))
	var fecha := VilaPecas.redondo("fechar", Estilo.CORAL, 108, 0.5)
	fecha.pressed.connect(cancelou.emit)
	l.add_child(fecha)
	_botoes.cancelar = fecha
	var ok := VilaPecas.botao(" ", "confirmar", Estilo.VERDE, 252, 35)
	ok.custom_minimum_size.y = QUADRADO.y
	var folego := Timer.new()                   # a proxima da serie ja aparece do lado: um toque duplo compraria duas
	folego.one_shot = true
	folego.wait_time = 0.3
	add_child(folego)
	ok.pressed.connect(func() -> void:
		var porque: String = ok.get_meta(&"porque", "")
		if porque != "":
			VilaPecas.negar(ok)
			_por_frase(porque, true)
		elif folego.is_stopped():
			folego.start()
			confirmou.emit())
	l.add_child(ok)
	_botoes.confirmar = ok


func _acender_quadrado(b: Button, sim: bool) -> void:
	VilaPecas.pintar_cartao(b, VilaPecas.MEL if sim else VilaPecas.TRIGO, 28, Estilo.CORAL if sim else Color.TRANSPARENT)


func _fazer_cores() -> void:
	_cores = VilaPecas.painel(Estilo.CREME, 12, 36, 8)
	_area.add_child(_cores)
	_cores.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_cores.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_cores.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_cores.offset_bottom = -164
	_cores.offset_top = -164
	_cores.hide()
	var l := VilaPecas.linha(4)
	_cores.add_child(l)
	var lista: Array = Ajustes.aparencias().cores
	for i in range(-1, lista.size()):
		var b := Estilo.com_som(Button.new(), "escolher")
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(96, 96)
		for e: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		var bola := Panel.new()
		bola.name = "B"
		bola.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(VilaPecas.cheio(bola, Vector4.ONE * 10))
		if i < 0:                               # a cor com que veio
			var volta := Estilo.icone("desfazer", 40)
			b.add_child(volta)
			volta.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		b.pressed.connect(func() -> void: pintou.emit(i))
		l.add_child(b)
	var custa := VilaPecas.linha(2, BoxContainer.ALIGNMENT_CENTER)
	custa.custom_minimum_size.x = 96
	custa.name = "Tinta"
	custa.add_child(Estilo.icone("tinta", 54))
	var t := Estilo.rotulo("", 28)
	t.name = "T"
	custa.add_child(t)
	l.add_child(custa)


func _abrir_cores() -> void:
	_cores.visible = not _cores.visible
	_acender_quadrado(_botoes.cor, _cores.visible)
	if _cores.visible:
		_marcar_cor()
		VilaPecas.entrar(_cores, 0.0, 0.92)


## A bolinha escolhida cresce. A primeira e a cor com que a peca veio, de graca.
func _marcar_cor() -> void:
	if not _cores.visible:
		return
	var lista: Array = Ajustes.aparencias().cores
	var l := _cores.get_child(0)
	for i in range(-1, lista.size()):
		var cor := PecaInteira.cor(_na_mao) if i < 0 else Color(lista[i])
		var s := Estilo.bola(cor, 8 if i == _cor else 0)
		s.border_color = Estilo.CORAL
		s.shadow_color = Color(0.29, 0.2, 0.15, 0.3)
		s.shadow_size = 4
		var bola := l.get_child(i + 1).get_node(^"B") as Panel
		bola.add_theme_stylebox_override(&"panel", s)
		VilaPecas.cheio(bola, Vector4.ONE * (4.0 if i == _cor else 13.0))
	var n := mundo.economia.total("tinta")
	var t := l.get_node(^"Tinta/T") as Label
	t.text = "×%d" % n
	t.add_theme_color_override(&"font_color", Estilo.TINTA if n > 0 else Estilo.CORAL.darkened(0.12))
