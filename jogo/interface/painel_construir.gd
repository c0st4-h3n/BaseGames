class_name PainelConstruir
extends Control
## A tela de construir. Escolhendo: uma faixa embaixo, com abas e cartoes. Com a peca na mao, a faixa desce e fica so uma barra
## fina com o que da para fazer com ela, para ver a fazenda. So mostra e avisa. Quem decide e construir.gd.

signal saiu
signal escolheu(id: String)                     ## "" = nenhum, "guardar" = tirar pecas
signal confirmou
signal cancelou
signal girou
signal guardou
signal moveu
signal pintou(cor: int)
signal enfileirou(sim: bool)
signal tocou(evento: InputEvent)

## chave, nome, figura. A chave e o `tipo` da construcao, ou o `grupo` dos enfeites.
const ABAS := [["producao", "Máquinas", "moinho"], ["defesa", "Defesa", "besta"], ["vila", "Vila", "casa_capivara"], ["plantas", "Plantas", "roseira"], ["caminhos", "Caminhos", "caminho_pedra"],
	["sentar", "Sentar", "banco"], ["luz", "Luz", "lampiao"], ["agua", "Água", "fonte"], ["bichos", "Jardim", "anao"], ["brincar", "Brincar", "balanco"],
	["placas", "Cercas", "cerquinha_branca"], ["festa", "Festa", "mastro_sao_joao"], ["casa", "Casa", "sofa"]]
const CARTAO := Vector2(182, 184)
const NA_HORA := 4                              ## cartoes no primeiro quadro; os outros chegam um pouco por quadro
const POR_QUADRO := 2
const VISTOS := "vistos.cfg"

var mundo: Mundo
var aba := "producao"
var _tela: Control
var _area := Control.new()
var _faixa: PanelContainer                      ## abas e cartoes
var _mao: PanelContainer                        ## a peca que esta na mao
var _cores: PanelContainer                      ## a paleta, em cima da barra
var _abas: Dictionary[String, Button] = {}
var _rola_abas: ScrollContainer
var _rola: ScrollContainer
var _cartoes := HBoxContainer.new()
var _casas: Dictionary[String, Dictionary] = {}
var _fila: Array[String] = []                   ## cartoes que faltam montar
var _moedas: Label
var _frase: Label
var _dita := ""                                 ## a frase inteira, sem as quebras
var _botoes: Dictionary[String, Button] = {}
var _mao_foto: TextureRect
var _mao_nome: Label
var _mao_linha := HBoxContainer.new()
var _escolhido := ""
var _modo := &""
var _na_mao := ""
var _cor := -1
var _em_fila := false
var _vistos: Dictionary = {}                    ## pecas soltas que a pessoa ja viu nesta tela
var _novos: Dictionary[String, bool] = {}
var _anda: Tween


func montar(de: Mundo) -> void:
	mundo = de
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	_tela = Control.new()
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventScreenTouch or e is InputEventScreenDrag:
			tocou.emit(e))
	add_child(_tela)
	var margem := Recorte.new()
	add_child(margem)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(_area)
	_fazer_topo()
	_fazer_faixa()
	_fazer_mao()
	_fazer_cores()
	set_process(false)
	var fotos: Array[String] = []
	fotos.assign(mundo.ajustes.itens().keys() + mundo.ajustes.construcoes.map(func(c: Construcao) -> String: return c.id) + mundo.ajustes.roupas.map(func(r: Roupa) -> String: return r.id))
	add_child(FazendaAquece.new(fotos))
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


func abrir(qual := "") -> void:
	show()
	_casas.clear()                              # os cartoes sao de outra visita: nao contam como vistos agora
	_ler_novos()
	var vai := aba
	if qual != "":
		vai = "plantas" if qual == "enfeite" else qual
	elif not mundo.ajustes.construcoes.any(func(c: Construcao) -> bool: return aba_de(c) == aba and not preso(c)):
		vai = "producao"                        # na ultima aba nao sobrou nada para pegar: a da vila, com tudo no lugar
	_modo = &"?"
	_trocar_aba(vai)
	mostrar(&"", "")
	VilaPecas.entrar(_faixa, 0.0, 0.94)


## Presa e a que nem com dinheiro da: falta descobrir, falta amizade, e de outra estacao, e premio ou o dono ainda nao veio.
func preso(c: Construcao) -> bool:
	if mundo.economia.pecas.get(c.id, 0) > 0:
		return false
	if c.festa != "" or c.tipo == "vila":
		return mundo.falta_para(c.id) != ""
	return not mundo.da_epoca(c) or mundo.economia.falta_saber(c) != "" or (c.morador != "" and mundo.vila.nivel(c.morador) < c.nivel)


## Em que aba esta uma construcao.
static func aba_de(c: Construcao) -> String:
	return c.tipo if c.tipo in ["producao", "defesa", "vila"] else c.grupo


# ------------------------------------------------------------------ o que esta na mao
## `modo`: "" nada na mao · por · fila · riscar · mover · escolhida · guardar · melhoria · movel. Sem `pode`, o botao verde apaga e diz por que.
func mostrar(modo: StringName, frase: String, pode := true, id := "", gira := false, pinta := false, cor := -1) -> void:
	_por_frase(frase, not pode or (modo == &"" and frase != ""))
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
	ok.visible = modo in [&"por", &"mover", &"riscar", &"fila", &"melhoria", &"movel"] and not (modo == &"fila" and c.lote == 1 and not compra)
	if c != null:
		var texto := "Pôr aqui"
		match modo:
			&"riscar", &"fila", &"movel": texto = "Comprar" if c.lote == 1 else "Mais %d" % c.lote
			&"melhoria": texto = "Melhorar"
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
		_mao_linha.add_child(Estilo.rotulo("Passe o dedo", 24, Estilo.CLARO))
		return
	var tenho: int = mundo.economia.pecas.get(c.id, 0)
	if modo == &"escolhida" or modo == &"mover":
		_mao_linha.add_child(Estilo.rotulo("toque em outra para trocar" if modo == &"escolhida" else "de graça", 24, Estilo.CLARO))
		return
	if tenho > 0:
		_mao_linha.add_child(VilaPecas.ficha("você tem %d" % tenho, 24, Estilo.VERDE.darkened(0.3)))
	if tenho == 0 or modo in [&"riscar", &"movel"]:
		if c.lote > 1:
			_mao_linha.add_child(Estilo.rotulo("%d por" % c.lote, 25, Estilo.CLARO))
		_mao_linha.add_child(VilaPecas.preco(mundo.economia, c.preco, c.custa, 40) if c.preco > 0 or not c.custa.is_empty() else Estilo.rotulo("de graça", 25, Estilo.CLARO))


## A faixa de escolher e a barra da mao trocam de lugar.
func _trocar_faixa(com_mao: bool) -> void:
	if _anda:
		_anda.kill()
	_faixa.visible = true
	_mao.visible = true
	_mao.modulate.a = 1.0
	_cores.hide()
	_anda = create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for x: Array in [[_faixa, not com_mao], [_mao, com_mao]]:
		var c: Control = x[0]
		var alto := c.get_combined_minimum_size().y
		_anda.tween_property(c, "offset_top", -alto if x[1] else 60.0, 0.22)
		_anda.tween_property(c, "offset_bottom", 0.0 if x[1] else 60.0 + alto, 0.22)
	_anda.chain().tween_callback(func() -> void:
		_faixa.visible = not com_mao
		_mao.visible = com_mao)


func escolher(id: String) -> void:
	var antes := _escolhido
	_escolhido = id
	for k: String in [antes, id]:
		if _casas.has(k):
			_pintar_casa(k)


## A tela fechou, por aqui ou pelo botao de voltar.
func largar() -> void:
	_guardar_vistos()
	_fila.clear()
	hide()


# ------------------------------------------------------------------ cartoes
func atualizar() -> void:
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)
	for id in _casas:
		_encher_casa(id)


func _trocar_aba(qual: String) -> void:
	if not _abas.has(qual):
		qual = "producao"
	_guardar_vistos()
	var antes := aba
	aba = qual
	for k in _abas:
		_pintar_aba(k, k in [antes, qual] or not _abas[k].has_meta(&"pintada"))
	_rola_abas.ensure_control_visible.call_deferred(_abas[qual])
	VilaPecas.esvaziar(_cartoes)
	_casas.clear()
	_escolhido = ""
	_fila.clear()
	var presas: Array[String] = []
	for c in mundo.ajustes.construcoes:
		if aba_de(c) == qual:
			(presas if preso(c) else _fila).append(c.id)
	_fila.append_array(presas)
	_rola.scroll_horizontal = 0
	for i in mini(NA_HORA, _fila.size()):
		_cartao(_fila.pop_front())
	set_process(not _fila.is_empty())
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)



func _process(_delta: float) -> void:
	for i in mini(POR_QUADRO, _fila.size()):
		_cartao(_fila.pop_front())
	set_process(not _fila.is_empty())


## Monta agora o que falta, para quem precisa do cartao ja.
func montar_tudo() -> void:
	while not _fila.is_empty():
		_cartao(_fila.pop_front())


func _cartao(id: String) -> void:
	var c := mundo.ajustes.construcao(id)
	var b := VilaPecas.cartao(CARTAO, VilaPecas.PAPEL, 28)
	b.pressed.connect(_tocar_cartao.bind(id))
	var foto := Estilo.icone(id, 98)
	b.add_child(foto)
	foto.position = Vector2((CARTAO.x - 98) * 0.5, 6)
	foto.size = Vector2(98, 98)
	var nome := VilaPecas.ao_meio(Estilo.rotulo(c.nome, 23))
	b.add_child(nome)
	nome.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	nome.offset_top = 102
	nome.offset_bottom = 134
	if _duas_linhas(nome, CARTAO.x - 14):       # a foto cede o lugar da outra linha
		foto.position = Vector2((CARTAO.x - 78) * 0.5, 4)
		foto.custom_minimum_size = Vector2(78, 78)
		foto.size = Vector2(78, 78)
		nome.offset_top = 86
		nome.offset_bottom = 132
	var linha := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(linha)
	linha.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	linha.offset_top = -50
	linha.offset_bottom = -12
	var tem := VilaPecas.ficha("", 25, Estilo.VERDE.darkened(0.3))
	b.add_child(tem)
	tem.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tem.offset_right = -6
	tem.offset_top = 6
	tem.grow_vertical = Control.GROW_DIRECTION_END
	if _novos.has(id):
		var novo := VilaPecas.ficha("novo", 24, Color.WHITE, Estilo.CORAL)
		b.add_child(novo)
		novo.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
		novo.grow_horizontal = Control.GROW_DIRECTION_END
		novo.grow_vertical = Control.GROW_DIRECTION_END
		novo.position = Vector2(6, 6)
	_cartoes.add_child(b)
	_casas[id] = {botao = b, foto = foto, linha = linha, tem = tem, de = ""}
	_encher_casa(id)
	_pintar_casa(id)


func _tocar_cartao(id: String) -> void:
	var c := mundo.ajustes.construcao(id)
	if preso(c):
		VilaPecas.negar(_casas[id].botao)
	escolheu.emit(id)


## So mexe no que mudou: roda a cada compra.
func _encher_casa(id: String) -> void:
	var c := mundo.ajustes.construcao(id)
	var x := _casas[id]
	var tenho: int = mundo.economia.pecas.get(id, 0)
	var presa := preso(c)
	var falta := mundo.falta_para(id)
	var chave := "%d %s %s" % [tenho, presa, falta]
	if x.de == chave:
		return
	x.de = chave
	(x.tem as Control).visible = tenho > 0 and c.lado > 0
	(x.tem.get_node(^"T") as Label).text = "×%d" % tenho
	(x.foto as Control).modulate = Color(1, 1, 1, 0.4) if presa else Color.WHITE
	var l: HBoxContainer = x.linha
	VilaPecas.esvaziar(l)
	if presa:
		_por_que_presa(l, c)
	elif c.lado == 0 and tenho > 0:
		l.add_child(Estilo.icone("confirmar", 34))
		l.add_child(Estilo.rotulo("já tem", 23, Estilo.VERDE.darkened(0.25)))
	elif c.unica and falta != "" and tenho == 0:
		l.add_child(Estilo.rotulo("no lugar", 23, Estilo.CLARO))
	elif tenho > 0:
		l.add_child(Estilo.rotulo("na mão", 23, Estilo.VERDE.darkened(0.25)))
	elif c.preco == 0 and c.custa.is_empty():
		l.add_child(Estilo.rotulo("de graça", 23, Estilo.VERDE.darkened(0.25)))
	else:
		_por_preco(l, c)


## Moedas e coisas, com o que falta em vermelho. Com tres coisas, tudo encolhe um pouco para caber.
func _por_preco(l: HBoxContainer, c: Construcao) -> void:
	var apertado := c.custa.size() > 1 or (c.preco > 999 and not c.custa.is_empty()) or c.lote > 1 and not c.custa.is_empty()
	var lado := 27.0 if apertado else 32.0
	var letra := 22 if apertado else 25
	l.add_theme_constant_override(&"separation", 2 if apertado else 4)
	if c.lote > 1:
		l.add_child(Estilo.rotulo("%d:" % c.lote, letra, Estilo.CLARO))
	var ruim := Estilo.CORAL.darkened(0.12)
	l.add_child(Estilo.icone("moeda", lado))
	l.add_child(Estilo.rotulo(FazendaFolha.milhar(c.preco), letra, Estilo.TINTA if mundo.economia.moedas >= c.preco else ruim))
	for id: String in c.custa:
		l.add_child(Estilo.icone(id, lado + 4))
		l.add_child(Estilo.rotulo(str(int(c.custa[id])), letra, Estilo.TINTA if mundo.economia.total(id) >= int(c.custa[id]) else ruim))


## O que solta esta peca, em figura: a pesquisa, o vizinho e o nivel, a festa, ou quem ainda vai chegar.
func _por_que_presa(l: HBoxContainer, c: Construcao) -> void:
	l.add_child(Estilo.icone("cadeado", 30))
	if c.festa != "":
		l.add_child(Estilo.icone("vila_festa", 36))
		l.add_child(Estilo.rotulo("prêmio", 22, Estilo.CLARO))
	elif c.tipo == "vila":
		l.add_child(Estilo.rotulo("no lugar" if (mundo.vila.chegou(c.mora) if c.mora != "" else mundo.tem_peca(c.id)) else "ainda vem", 22, Estilo.CLARO))
	elif not mundo.da_epoca(c):
		VilaPecas.esvaziar(l)                   # a frase ja ocupa a linha inteira
		l.add_child(Estilo.rotulo("volta " + Calendario.quando(c.estacao), 20, Estilo.CLARO))
	elif mundo.economia.falta_saber(c) != "":
		l.add_child(Estilo.icone("pesquisa", 34))
		l.add_child(Estilo.rotulo("pesquise", 21, Estilo.CLARO))
	else:
		l.add_child(VilaPecas.retrato(mundo.ajustes.morador(c.morador), 40))
		l.add_child(Estilo.icone("amado", 30))
		l.add_child(Estilo.rotulo(str(c.nivel), 25, Estilo.CLARO))


func _pintar_casa(id: String) -> void:
	var presa := preso(mundo.ajustes.construcao(id))
	VilaPecas.pintar_cartao(_casas[id].botao, VilaPecas.MEL if id == _escolhido else (VilaPecas.TRIGO if presa else VilaPecas.PAPEL), 28, Estilo.CORAL if id == _escolhido else Color.TRANSPARENT)


## Encolhe a letra um pouco para o nome caber numa linha. Abaixo de 20 ninguem le no celular: ai vira duas linhas.
static func _duas_linhas(l: Label, largura: float) -> bool:
	var letra := l.get_theme_font(&"font")
	for tamanho in [23, 22, 21, 20]:
		l.add_theme_font_size_override(&"font_size", tamanho)
		if letra.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x <= largura:
			return false
	Hud._caber(l, l.text, largura)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_constant_override(&"line_spacing", -9)
	return true


# ------------------------------------------------------------------ novidade
func _solta(c: Construcao) -> bool:
	return not preso(c)


## O nome na lista das vistas. O que e de uma estacao volta a ser novidade todo ano.
func _visto(c: Construcao) -> String:
	return c.id if c.estacao < 0 else "%s %d" % [c.id, Calendario.ano(mundo.relogio.dia)]


## O que se soltou desde a ultima vez que a pessoa abriu esta aba. A primeira vez de todas nao conta: seria tudo.
func _ler_novos() -> void:
	var quem := str(mundo.semente)
	if _vistos.get("de") != quem:
		var f := ConfigFile.new()
		f.load(Salvamento.pasta + VISTOS)
		var ja: Variant = f.get_value("vistos", quem) if f.has_section_key("vistos", quem) else null
		_vistos = {de = quem}
		for c in mundo.ajustes.construcoes:
			if (ja is Array and _visto(c) in ja) or (not ja is Array and _solta(c)):
				_vistos[_visto(c)] = true
	_novos.clear()
	for c in mundo.ajustes.construcoes:
		if not _vistos.has(_visto(c)) and _solta(c) and mundo.da_epoca(c):
			_novos[c.id] = true


## Saiu da aba: o que estava nela ja foi visto.
func _guardar_vistos() -> void:
	if _casas.is_empty() or _vistos.is_empty():
		return
	var mudou := false
	for id: String in _casas:
		if _novos.has(id):
			_novos.erase(id)
			_vistos[_visto(mundo.ajustes.construcao(id))] = true
			mudou = true
	if mudou and not Amostra.aberta():
		var f := ConfigFile.new()               # so a fazenda de agora: as velhas saem do arquivo
		f.set_value("vistos", _vistos.de, _vistos.keys())
		f.save(Salvamento.pasta + VISTOS)


# ------------------------------------------------------------------ montar
func _fazer_topo() -> void:
	var l := VilaPecas.linha(14)
	_area.add_child(l)
	var sair := VilaPecas.botao("Pronto", "confirmar", Estilo.VERDE, 190, 32)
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
	h.add_child(Estilo.icone("moeda", 48))
	_moedas = Estilo.rotulo("0", 32)
	_moedas.custom_minimum_size.x = 54
	h.add_child(_moedas)
	var f := VilaPecas.painel(VilaPecas.PAPEL, 24, 32, 6)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_preset(Control.PRESET_CENTER_TOP)
	f.anchor_left = 0.62
	f.anchor_right = 0.62
	f.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_frase = VilaPecas.ao_meio(Estilo.rotulo("", 27))
	_frase.add_theme_constant_override(&"line_spacing", -6)
	f.add_child(_frase)
	_area.add_child(f)


func _de_baixo(p: Control) -> void:
	_area.add_child(p)
	p.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN


func _fazer_faixa() -> void:
	_faixa = VilaPecas.painel(Estilo.CREME, 12, 36, 8)
	_de_baixo(_faixa)
	var v := VilaPecas.coluna(8)
	_faixa.add_child(v)
	var cima := VilaPecas.linha(8)
	v.add_child(cima)
	var abas := VilaPecas.linha(6)
	abas.mouse_filter = Control.MOUSE_FILTER_PASS
	_rola_abas = VilaPecas.rolagem(abas, false)
	_rola_abas.size_flags_vertical = Control.SIZE_FILL
	_rola_abas.custom_minimum_size.y = 98
	cima.add_child(_rola_abas)
	for x: Array in ABAS:
		abas.add_child(_aba(x))
	var tirar := Estilo.com_som(Button.new(), "escolher")
	tirar.focus_mode = Control.FOCUS_NONE
	tirar.custom_minimum_size = Vector2(112, 98)
	_figura_e_nome(tirar, "borracha", "Guardar")
	VilaPecas.pintar_cartao(tirar, VilaPecas.TRIGO, 26)
	tirar.pressed.connect(escolheu.emit.bind("guardar"))
	cima.add_child(tirar)
	_botoes.tirar = tirar
	_cartoes.add_theme_constant_override(&"separation", 10)
	_cartoes.mouse_filter = Control.MOUSE_FILTER_PASS
	_rola = VilaPecas.rolagem(_cartoes, false)
	_rola.size_flags_vertical = Control.SIZE_FILL
	_rola.custom_minimum_size.y = CARTAO.y + 6
	v.add_child(_rola)


func _aba(x: Array) -> Button:
	var b := Estilo.com_som(Button.new(), "escolher")
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.custom_minimum_size = Vector2(100, 98)
	_figura_e_nome(b, x[2], x[1])
	var ponto := Panel.new()
	ponto.name = "P"
	ponto.add_theme_stylebox_override(&"panel", Estilo.bola(Estilo.CORAL, 3))
	ponto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ponto.size = Vector2(26, 26)
	ponto.position = Vector2(72, 2)
	b.add_child(ponto)
	b.pressed.connect(func() -> void:
		if aba != x[0]:
			_trocar_aba(x[0])
			escolheu.emit(""))
	_abas[x[0]] = b
	return b


func _pintar_aba(k: String, tudo: bool) -> void:
	_abas[k].set_meta(&"pintada", true)
	if tudo:
		VilaPecas.pintar_cartao(_abas[k], VilaPecas.MEL if k == aba else Estilo.CREME, 26, Estilo.CORAL if k == aba else Color.TRANSPARENT)
	(_abas[k].get_node(^"P") as Control).visible = k != aba and _novos.keys().any(func(id: String) -> bool: return aba_de(mundo.ajustes.construcao(id)) == k)


static func _figura_e_nome(b: Button, figura: String, nome: String, letra := 20) -> void:
	var v := VilaPecas.coluna(-9, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(v, Vector4(0, 2, 0, 8)))
	var i := Estilo.icone(figura, 58)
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
	_mao_foto = Estilo.icone("moinho", 104)
	l.add_child(_mao_foto)
	var v := VilaPecas.coluna(-2, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	_mao_nome = Estilo.rotulo("", 32)
	_mao_nome.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(_mao_nome)
	_mao_linha.add_theme_constant_override(&"separation", 10)
	_mao_linha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mao_linha.custom_minimum_size.y = 46
	v.add_child(_mao_linha)
	for x: Array in [["mover", "Mover", "mover", moveu], ["girar", "Girar", "girar", girou], ["cor", "Cor", "tinta", null], ["fila", "Em fila", "fila", null], ["guardar", "Guardar", "mochila", guardou]]:
		var b := Estilo.com_som(Button.new())
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(108, 104)
		_figura_e_nome(b, x[2], x[1], 21)
		_acender_quadrado(b, false)
		if x[3] is Signal:
			b.pressed.connect((x[3] as Signal).emit)
		b.hide()
		l.add_child(b)
		_botoes[x[0]] = b
	_botoes.cor.pressed.connect(_abrir_cores)
	_botoes.fila.pressed.connect(func() -> void: enfileirou.emit(not _em_fila))
	var fecha := VilaPecas.redondo("fechar", Estilo.CORAL, 100, 0.5)
	fecha.pressed.connect(cancelou.emit)
	l.add_child(fecha)
	_botoes.cancelar = fecha
	var ok := VilaPecas.botao(" ", "confirmar", Estilo.VERDE, 236, 32)
	ok.custom_minimum_size.y = 104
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
	_cores.offset_bottom = -152
	_cores.offset_top = -152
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
