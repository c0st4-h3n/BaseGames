class_name ConstruirLoja
extends Control
## A loja do martelo, na tela inteira: a peca escolhida gira na roda, grande, com o que ela faz; do lado, as abas e os cartoes.
## Tocar num cartao so mostra. O botao grande leva a peca para a fazenda, ou compra o que nao vai no chao. Quem decide e construir.gd.

signal saiu                                     ## o X
signal levou(id: String)                        ## a pessoa vai escolher o lugar dela
signal comprou(id: String)                      ## movel ou melhoria: so paga
signal arrumou                                  ## quer mexer no que ja esta na fazenda

## chave, nome, figura. A chave e o `tipo` da construcao, ou o `grupo` dos enfeites.
const ABAS := [["producao", "Máquinas", "moinho"], ["defesa", "Defesa", "besta"], ["vila", "Vila", "casa_capivara"], ["plantas", "Plantas", "roseira"], ["caminhos", "Caminhos", "caminho_pedra"],
	["sentar", "Sentar", "banco"], ["luz", "Luz", "lampiao"], ["agua", "Água", "fonte"], ["bichos", "Jardim", "anao"], ["brincar", "Brincar", "balanco"],
	["placas", "Cercas", "cerquinha_branca"], ["festa", "Festa", "mastro_sao_joao"], ["casa", "Casa", "sofa"]]
const POR_FILA := 7                             ## abas: duas filas, todas a vista
const ABA := 84.0                               ## altura
const LADO := 496.0                             ## a coluna da peca
const DAS_MOEDAS := 128.0                       ## a peca roda a direita do X e das moedas
const CARTAO := 212.0                           ## menor altura do cartao: sobra uma beirada da terceira fila, para se ver que rola
const CARTAO_ALTO := 276.0                      ## e a maior, na aba de poucas pecas
const LARGO := 222.0                            ## menor largura do cartao
const FOTO := 128.0
const NA_HORA := 8                              ## cartoes no primeiro quadro; os outros chegam um pouco por quadro
const POR_QUADRO := 2
const VISTOS := "vistos.cfg"

var mundo: Mundo
var aba := "producao"
var escolhida := ""                             ## a que esta na roda
var palco := PecaPalco.new()
var _tocada := ""                               ## o ultimo cartao que o dedo escolheu, nesta aba
var _area := Control.new()
var _painel: PanelContainer
var _abas: Dictionary[String, Button] = {}
var _rola: ScrollContainer
var _cartoes: GridContainer
var _casas: Dictionary[String, Dictionary] = {}
var _fila: Array[String] = []                   ## cartoes que faltam montar
var _largo := LARGO                             ## do cartao, nesta tela
var _alto := CARTAO                             ## e nesta aba
var _da_altura := 0.0                           ## da tela que valeu na conta
var _moedas: Label
var _botoes: Dictionary[String, Button] = {}
var _ficha: PanelContainer                      ## nome, o que faz, preco e o botao grande
var _nome: Label
var _texto: Label
var _faz := VilaPecas.linha(4)
var _sinais := VilaPecas.coluna(8)
var _preco := VilaPecas.linha(10)
var _porque: PanelContainer                     ## no lugar do botao, quando a peca esta presa
var _porque_linha := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
var _dita := ""                                 ## por que nao da para levar a que esta na roda, ou vazio
var _roda := Control.new()                      ## onde o dedo gira a peca
var _vistos: Dictionary = {}                    ## pecas soltas que a pessoa ja viu nesta tela
var _novos: Dictionary[String, bool] = {}


func montar(de: Mundo) -> void:
	mundo = de
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()
	palco.montar()
	add_child(palco)
	var margem := Recorte.new()
	add_child(margem)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(_area)
	_fazer_lado()
	_fazer_painel()
	set_process(false)
	_area.resized.connect(_medir)
	mundo.mudou_bolsa.connect(func() -> void: if visible: atualizar())


## O mundo de fora nao aparece atras desta tela: enquanto ela esta aberta, ele nao desenha.
func abrir(qual := "", id := "") -> void:
	var ja := visible
	show()
	get_viewport().disable_3d = true
	palco.ligar(true)
	if not ja:
		_casas.clear()                          # os cartoes sao de outra visita: nao contam como vistos agora
		_ler_novos()
	var c := mundo.ajustes.construcao(id)
	var vai := aba
	if c != null:
		vai = aba_de(c)
	elif qual != "":
		vai = "plantas" if qual == "enfeite" else qual
	elif not mundo.ajustes.construcoes.any(func(x: Construcao) -> bool: return aba_de(x) == aba and not preso(x)):
		vai = "producao"                        # na ultima aba nao sobrou nada para pegar: a da vila, com tudo no lugar
	var antes := mundo.ajustes.construcao(escolhida) # volta para a peca que estava vendo
	_trocar_aba(vai, id if c != null else (escolhida if antes != null and aba_de(antes) == vai else ""))
	if not ja:
		_medir()
		VilaPecas.entrar(_painel, 0.0, 0.95)
		VilaPecas.entrar(_ficha, 0.0, 0.9)


## Fechou, por aqui ou pelo botao de voltar.
func fechar() -> void:
	if not visible:
		return
	_guardar_vistos()
	_fila.clear()
	set_process(false)
	hide()
	palco.ligar(false)
	get_viewport().disable_3d = false


## A cena saiu com a loja aberta: a tela do jogo inteiro nao pode ficar sem 3D.
func _exit_tree() -> void:
	if visible:
		get_viewport().disable_3d = false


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


# ------------------------------------------------------------------ a peca na roda
## Mostra esta peca, grande, e conta o que ela faz.
func escolher(id: String) -> void:
	var c := mundo.ajustes.construcao(id)
	if c == null:
		return
	var antes := escolhida
	escolhida = id
	palco.mostrar(c)
	for k: String in [antes, id]:
		if _casas.has(k):
			_pintar_casa(k)
	_encher_ficha()


func _encher_ficha() -> void:
	var c := mundo.ajustes.construcao(escolhida)
	if c == null:
		return
	var tenho: int = mundo.economia.pecas.get(c.id, 0)
	var falta := mundo.falta_para(c.id)
	var presa := preso(c)
	var largura := LADO - 48.0
	_caber_na_linha(_nome, c.nome, largura, 40, 30)
	Hud._caber(_texto, "Quer em outro canto? Toque em Arrumar." if c.mora != "" and _no_lugar(c) else c.texto, largura)
	_encher_faz(c)
	VilaPecas.esvaziar(_preco)
	_encher_sinais(c)
	# premio e casa de vizinho nao tem preco; o resto mostra, mesmo preso: da para ir juntando
	var paga := not (presa and (c.festa != "" or c.tipo == "vila")) and (tenho == 0 or not _no_chao(c)) and not (c.lado == 0 and tenho > 0) and not (c.unica and falta != "")
	if paga and (c.preco > 0 or not c.custa.is_empty()):
		if c.lote > 1:
			_preco.add_child(Estilo.rotulo("%d por" % c.lote, 30, Estilo.CLARO))
		for lado: float in [48.0, 44.0, 40.0]:  # a fonte pede moeda de cinco casas e mais duas coisas
			var p := VilaPecas.preco(mundo.economia, c.preco, c.custa, lado)
			_preco.add_child(p)
			if _preco.get_combined_minimum_size().x <= largura or lado == 40.0:
				break
			_preco.remove_child(p)
			p.free()
	elif paga:
		_preco.add_child(Estilo.rotulo("de graça", 32, Estilo.VERDE.darkened(0.25)))
	elif tenho > 0 and c.lado > 0 and not presa:
		_preco.add_child(Estilo.rotulo("você tem %d" % tenho, 30, Estilo.VERDE.darkened(0.25)))
	_preco.visible = _preco.get_child_count() > 0
	# o botao grande, ou por que ainda nao
	_dita = falta if tenho == 0 or not _no_chao(c) else ""
	_porque.visible = _dita != ""
	var b := _botoes.levar
	b.visible = _dita == ""
	if _dita != "":
		VilaPecas.esvaziar(_porque_linha)
		_porque_linha.add_child(Estilo.icone("confirmar" if _no_lugar(c) or c.lado == 0 and tenho > 0 else (_chave(c) if presa else "moeda"), 54))
		var t := Estilo.rotulo("", 28, Estilo.TINTA)
		t.add_theme_constant_override(&"line_spacing", -8)
		Hud._caber(t, "Já está na sua fazenda." if _no_lugar(c) else _dita, largura - 92.0)
		_porque_linha.add_child(t)
	else:
		VilaPecas.dizer(b, "Escolher o lugar" if _no_chao(c) else "Comprar")
		(b.get_node(^"L/I") as TextureRect).texture = Acervo.figura("construir" if _no_chao(c) else "moeda")
	_medir.call_deferred()


## Maquina mostra o que faz, e de que.
func _encher_faz(c: Construcao) -> void:
	VilaPecas.esvaziar(_faz)
	if c.trabalho != "":                        # o lugar de trabalho de uma familia: quem faz, e o que sai
		_faz.show()
		_faz.add_child(VilaPecas.retrato(mundo.ajustes.morador(mundo.vila.da_especie(c.trabalho)), 58))
		_faz.add_child(Estilo.rotulo("faz", 25, Estilo.CLARO))
		_por_figuras([Ajustes.familias()[c.trabalho].faz] as Array[String])
		return
	var entra: Array[String] = []
	var sai: Array[String] = []
	for r in mundo.ajustes.receitas:
		if r.maquina == c.id:
			for id: String in r.entra:
				if not entra.has(id):
					entra.append(id)
			if not sai.has(r.sai):
				sai.append(r.sai)
	_faz.visible = not sai.is_empty()
	if sai.is_empty():
		return
	if entra.size() + sai.size() <= 6:
		_faz.add_child(Estilo.rotulo("De", 25, Estilo.CLARO))
		_por_figuras(entra)
		var seta := Estilo.icone("vila_seta", 32)
		seta.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_faz.add_child(seta)
	else:
		_faz.add_child(Estilo.rotulo("Faz", 25, Estilo.CLARO))
	_por_figuras(sai)


func _por_figuras(ids: Array[String]) -> void:
	for id in ids:
		_faz.add_child(Estilo.icone(id, 52))


## O que mais ajuda a decidir, do lado da roda: quantos quadrados ocupa, se da para pintar e se acende de noite.
func _encher_sinais(c: Construcao) -> void:
	VilaPecas.esvaziar(_sinais)
	if _no_chao(c):
		_sinais.add_child(VilaPecas.ficha("%d×%d" % [c.lado, c.lado], 30, Estilo.TINTA))
	for x: Array in [[c.cores or c.mora != "", "tinta"], [c.luz, "lampiao"]]:
		if x[0]:
			var f := VilaPecas.mancha(VilaPecas.PAPEL, 24, 5)
			f.add_child(Estilo.icone(x[1], 48))
			_sinais.add_child(f)
	for f: Control in _sinais.get_children():
		f.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN


## Casa, mesa e banca, que so existem uma vez: ja esta no chao?
func _no_lugar(c: Construcao) -> bool:
	return (c.unica or c.tipo == "vila") and mundo.economia.pecas.get(c.id, 0) == 0 and mundo.tem_peca(c.id)


## A figura do que solta esta peca.
func _chave(c: Construcao) -> String:
	if c.festa != "":
		return "vila_festa"
	if c.tipo != "vila" and mundo.da_epoca(c):
		return "pesquisa" if mundo.economia.falta_saber(c) != "" else "amado"
	return "cadeado"


## Movel vai para dentro de casa e melhoria nao tem lugar: esses so se compram.
static func _no_chao(c: Construcao) -> bool:
	return c.lado > 0 and c.tipo != "movel"


func _apertou_levar() -> void:
	var c := mundo.ajustes.construcao(escolhida)
	if c == null or _dita != "":
		negar()
	elif _no_chao(c):
		levou.emit(c.id)
	else:
		comprou.emit(c.id)


func negar() -> void:
	VilaPecas.negar(_porque if _porque.visible else _botoes.levar)


## Comprou aqui mesmo: a peca pula na roda.
func festejar() -> void:
	palco.comemorar()
	VilaPecas.pular(_ficha, 1.03)


# ------------------------------------------------------------------ cartoes
func atualizar() -> void:
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)
	for id in _casas:
		_encher_casa(id)
	_encher_ficha()


func _trocar_aba(qual: String, id := "") -> void:
	if not _abas.has(qual):
		qual = "producao"
	_guardar_vistos()
	_tocada = ""
	var antes := aba
	aba = qual
	for k in _abas:
		_pintar_aba(k, k in [antes, qual] or not _abas[k].has_meta(&"pintada"))
	VilaPecas.esvaziar(_cartoes)
	_casas.clear()
	_fila.clear()
	var presas: Array[String] = []
	for c in mundo.ajustes.construcoes:
		if aba_de(c) == qual:
			(presas if preso(c) else _fila).append(c.id)
	_fila.append_array(presas)
	_alto = _altura_do_cartao(_fila.size())
	var primeira := _fila[0] if not _fila.is_empty() else ""
	_rola.scroll_vertical = 0
	for i in mini(NA_HORA, _fila.size()):
		_cartao(_fila.pop_front())
	set_process(not _fila.is_empty())
	_moedas.text = FazendaFolha.milhar(mundo.economia.moedas)
	escolher(id if id != "" else primeira)
	if id != "":
		_mostrar_cartao(id)


## Rola ate o cartao desta peca.
func _mostrar_cartao(id: String) -> void:
	if not _casas.has(id):
		montar_tudo()
	await get_tree().process_frame
	if _casas.has(id) and is_inside_tree():
		_rola.ensure_control_visible(_casas[id].botao)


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
	var b := VilaPecas.cartao(Vector2(LARGO, _alto), VilaPecas.PAPEL, 30)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(_tocar_cartao.bind(id))
	var lado := minf(_alto - CARTAO + FOTO, _largo - 24.0) # sobrou altura: vai toda para a foto
	var foto := Estilo.icone(id, lado)
	b.add_child(foto)
	_no_topo(foto, 6.0, lado)
	var nome := VilaPecas.ao_meio(Estilo.rotulo(c.nome, 27))
	b.add_child(nome)
	nome.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	nome.offset_top = -86
	nome.offset_bottom = -50
	if _duas_linhas(nome, _largo - 16.0):       # a foto cede o lugar da outra linha
		foto.custom_minimum_size = Vector2.ONE * (lado - 28.0)
		_no_topo(foto, 5.0, lado - 28.0)
		nome.offset_top = -112
		nome.offset_bottom = -52
	var linha := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(linha)
	linha.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	linha.offset_top = -50
	linha.offset_bottom = -10
	var tem := VilaPecas.ficha("", 28, Estilo.VERDE.darkened(0.3))
	b.add_child(tem)
	tem.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tem.offset_right = -8
	tem.offset_top = 8
	tem.grow_vertical = Control.GROW_DIRECTION_END
	if _novos.has(id):
		var novo := VilaPecas.ficha("novo", 27, Color.WHITE, Estilo.CORAL)
		b.add_child(novo)
		novo.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
		novo.grow_horizontal = Control.GROW_DIRECTION_END
		novo.grow_vertical = Control.GROW_DIRECTION_END
		novo.position = Vector2(8, 8)
	_cartoes.add_child(b)
	_casas[id] = {botao = b, foto = foto, linha = linha, tem = tem, de = ""}
	_encher_casa(id)
	_pintar_casa(id)


static func _no_topo(c: Control, y: float, lado: float) -> void:
	c.set_anchors_preset(Control.PRESET_CENTER_TOP)
	c.offset_left = -lado * 0.5
	c.offset_right = lado * 0.5
	c.offset_top = y
	c.offset_bottom = y + lado


## O primeiro toque mostra; outro no mesmo cartao vale o botao grande.
func _tocar_cartao(id: String) -> void:
	var de_novo := id == _tocada
	_tocada = id
	if id != escolhida:
		escolher(id)
	elif not de_novo:                           # ja estava na roda quando a aba abriu, sem ninguem pedir
		palco.comemorar()
	elif _dita != "":
		negar()
	elif _no_chao(mundo.ajustes.construcao(id)): # comprar de verdade, so no botao que mostra o preco
		_apertou_levar()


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
	(x.foto as Control).modulate = Color(1, 1, 1, 0.5) if presa else Color.WHITE
	var l: HBoxContainer = x.linha
	VilaPecas.esvaziar(l)
	if presa:
		_por_que_presa(l, c)
	elif c.lado == 0 and tenho > 0:
		l.add_child(Estilo.icone("confirmar", 36))
		l.add_child(Estilo.rotulo("já tem", 26, Estilo.VERDE.darkened(0.25)))
	elif c.unica and falta != "" and tenho == 0:
		l.add_child(Estilo.rotulo("no lugar", 26, Estilo.CLARO))
	elif tenho > 0 and _no_chao(c):
		l.add_child(Estilo.rotulo("na mão", 26, Estilo.VERDE.darkened(0.25)))
	elif c.preco == 0 and c.custa.is_empty():
		l.add_child(Estilo.rotulo("de graça", 26, Estilo.VERDE.darkened(0.25)))
	else:
		_por_preco(l, c)


## Moedas e coisas, com o que falta em vermelho. Com tres coisas, tudo encolhe um pouco para caber.
func _por_preco(l: HBoxContainer, c: Construcao) -> void:
	var apertado := c.custa.size() > 1 or (c.preco > 999 and not c.custa.is_empty()) or c.lote > 1 and not c.custa.is_empty()
	var lado := 31.0 if apertado else 38.0
	var letra := 25 if apertado else 29
	l.add_theme_constant_override(&"separation", 3 if apertado else 6)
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
	l.add_child(Estilo.icone("confirmar" if _no_lugar(c) else "cadeado", 34))
	if c.festa != "":
		l.add_child(Estilo.icone("vila_festa", 40))
		l.add_child(Estilo.rotulo("prêmio", 25, Estilo.CLARO))
	elif c.tipo == "vila":
		l.add_child(Estilo.rotulo("no lugar" if _no_lugar(c) else "ainda vem", 25, Estilo.CLARO))
	elif not mundo.da_epoca(c):
		VilaPecas.esvaziar(l)                   # a frase ja ocupa a linha inteira
		l.add_child(Estilo.rotulo("volta " + Calendario.quando(c.estacao), 24, Estilo.CLARO))
	elif mundo.economia.falta_saber(c) != "":
		l.add_child(Estilo.icone("pesquisa", 38))
		l.add_child(Estilo.rotulo("pesquise", 25, Estilo.CLARO))
	else:
		var quem := VilaPecas.retrato(mundo.ajustes.morador(c.morador), 38)
		quem.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(quem)
		l.add_child(Estilo.icone("amado", 34))
		l.add_child(Estilo.rotulo(str(c.nivel), 28, Estilo.CLARO))


func _pintar_casa(id: String) -> void:
	var presa := preso(mundo.ajustes.construcao(id))
	VilaPecas.pintar_cartao(_casas[id].botao, VilaPecas.MEL if id == escolhida else (VilaPecas.TRIGO if presa else VilaPecas.PAPEL), 30, Estilo.CORAL if id == escolhida else Color.TRANSPARENT)


## Encolhe a letra um pouco para o nome caber numa linha. Abaixo de 24 cansa de ler no celular: ai vira duas linhas.
static func _duas_linhas(l: Label, largura: float, tamanhos := [27, 26, 25, 24]) -> bool:
	var letra := l.get_theme_font(&"font")
	for tamanho: int in tamanhos:
		l.add_theme_font_size_override(&"font_size", tamanho)
		if letra.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x <= largura:
			return false
	Hud._caber(l, l.text, largura)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_constant_override(&"line_spacing", -10)
	return true


## Uma linha so: encolhe ate caber.
static func _caber_na_linha(l: Label, texto: String, largura: float, maior: int, menor: int) -> void:
	l.text = texto
	var letra := l.get_theme_font(&"font")
	var tamanho := maior
	while tamanho > menor and letra.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x > largura:
		tamanho -= 1
	l.add_theme_font_size_override(&"font_size", tamanho)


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
## A coluna da peca: o X e as moedas em cima, a roda no meio, a ficha embaixo.
func _fazer_lado() -> void:
	_roda.mouse_filter = Control.MOUSE_FILTER_STOP
	_roda.gui_input.connect(_dedo_na_roda)
	_area.add_child(_roda)
	var l := VilaPecas.coluna(10)
	_area.add_child(l)
	var sair := VilaPecas.redondo("fechar", Estilo.CORAL, 104, 0.5)
	sair.name = "Sair"
	sair.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	sair.pressed.connect(saiu.emit)
	l.add_child(sair)
	_botoes.pronto = sair
	var p := VilaPecas.painel(Estilo.CREME, 16, 34, 6)
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(p)
	var h := VilaPecas.linha(8)
	p.add_child(h)
	h.add_child(Estilo.icone("moeda", 50))
	_moedas = Estilo.rotulo("0", 36)
	h.add_child(_moedas)
	l.add_child(_sinais)
	_ficha = VilaPecas.painel(Estilo.CREME, 20, 38, 9)
	_area.add_child(_ficha)
	_ficha.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_ficha.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_ficha.custom_minimum_size.x = LADO
	var v := VilaPecas.coluna(-2)
	_ficha.add_child(v)
	_nome = Estilo.rotulo("", 40)
	v.add_child(_nome)
	_texto = Estilo.rotulo("", 28, Estilo.CLARO)
	_texto.add_theme_constant_override(&"line_spacing", -6)
	v.add_child(_texto)
	v.add_child(_faz)
	_preco.custom_minimum_size.y = 58
	v.add_child(_preco)
	var b := VilaPecas.botao("Escolher o lugar", "construir", Estilo.VERDE, 0, 36)
	b.custom_minimum_size.y = 100
	b.pressed.connect(_apertou_levar)
	v.add_child(b)
	_botoes.levar = b
	_porque = VilaPecas.mancha(VilaPecas.TRIGO, 30, 14)
	_porque.custom_minimum_size.y = 100
	_porque_linha.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_porque.add_child(_porque_linha)
	v.add_child(_porque)


func _fazer_painel() -> void:
	_painel = VilaPecas.painel(Estilo.CREME, 14, 40, 9)
	_area.add_child(_painel)
	VilaPecas.cheio(_painel, Vector4(LADO + 22.0, 0, 0, 0))
	var v := VilaPecas.coluna(12)
	_painel.add_child(v)
	var abas := VilaPecas.grade(POR_FILA, 8)
	v.add_child(abas)
	for x: Array in ABAS:
		abas.add_child(_aba(x))
	var mexer := Estilo.com_som(Button.new(), "escolher")
	mexer.focus_mode = Control.FOCUS_NONE
	mexer.custom_minimum_size = Vector2(0, ABA)
	mexer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PainelConstruir._figura_e_nome(mexer, "mover", "Arrumar", 24, 50.0)
	VilaPecas.pintar_cartao(mexer, VilaPecas.TRIGO, 26, Color.TRANSPARENT)
	mexer.pressed.connect(arrumou.emit)
	abas.add_child(mexer)
	_botoes.arrumar = mexer
	_cartoes = VilaPecas.grade(4, 10)
	_rola = VilaPecas.rolagem(_cartoes)
	v.add_child(_rola)


func _aba(x: Array) -> Button:
	var b := Estilo.com_som(Button.new(), "escolher")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, ABA)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PainelConstruir._figura_e_nome(b, x[2], x[1], 24, 50.0)
	var ponto := Panel.new()
	ponto.name = "P"
	ponto.add_theme_stylebox_override(&"panel", Estilo.bola(Estilo.CORAL, 3))
	ponto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(ponto)
	ponto.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	ponto.offset_left = -32
	ponto.offset_right = -4
	ponto.offset_top = 2
	ponto.offset_bottom = 30
	b.pressed.connect(func() -> void:
		if aba != x[0]:
			_trocar_aba(x[0]))
	_abas[x[0]] = b
	return b


func _pintar_aba(k: String, tudo: bool) -> void:
	_abas[k].set_meta(&"pintada", true)
	if tudo:
		VilaPecas.pintar_cartao(_abas[k], VilaPecas.MEL if k == aba else Estilo.CREME, 26, Estilo.CORAL if k == aba else Color.TRANSPARENT)
	(_abas[k].get_node(^"P") as Control).visible = k != aba and _novos.keys().any(func(id: String) -> bool: return aba_de(mundo.ajustes.construcao(id)) == k)


## Quando a aba inteira cabe sem rolar, os cartoes crescem.
func _altura_do_cartao(n: int) -> float:
	var livre := _area.size.y - 28.0 - ABA * 2.0 - 8.0 - 12.0
	var filas := ceilf(float(n) / _cartoes.columns)
	return clampf(floorf((livre + 10.0) / maxf(filas, 1.0)) - 10.0, CARTAO, CARTAO_ALTO)


## Quantos cartoes cabem lado a lado, e em que pedaco da tela a peca aparece: entre as moedas e a ficha.
func _medir() -> void:
	if not visible or _area.size.x <= 0.0:
		return
	var util := _area.size.x - LADO - 22.0 - 28.0
	_cartoes.columns = maxi(2, int((util + 10.0) / (LARGO + 10.0)))
	var largo := floorf((util - 10.0 * (_cartoes.columns - 1)) / _cartoes.columns)
	if largo != _largo or _area.size.y != _da_altura: # os nomes se quebram conforme a largura: refaz os cartoes
		_largo = largo
		_da_altura = _area.size.y
		_casas.clear()                          # ninguem viu ainda: o selo "novo" continua
		_trocar_aba(aba, escolhida)
	var alto := _ficha.get_combined_minimum_size().y
	_ficha.offset_top = -alto
	_ficha.offset_bottom = 0.0
	_ficha.offset_right = LADO
	_roda.size = Vector2(LADO, maxf(_area.size.y - alto, 60.0))
	var de := _area.global_position - global_position
	palco.olhar(Rect2(de + Vector2(DAS_MOEDAS, 0), _roda.size - Vector2(DAS_MOEDAS, 0)))


func _dedo_na_roda(e: InputEvent) -> void:
	if e is InputEventScreenDrag:
		palco.girar(e.relative.x)
	elif e is InputEventScreenTouch and not e.pressed:
		palco.soltar()
