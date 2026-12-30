class_name PainelConversa
extends VilaTela
## Falar com um vizinho: o balao que se escreve sozinho, e depois as escolhas (presente, pedido e o que so ele faz).
## Um toque termina a frase, o outro passa. Nada passa sozinho: cada um le no seu tempo.

const LADO := 430.0                             ## a coluna das escolhas, na direita
const LETRAS := 32.0                            ## por segundo, enquanto a voz nao diz a dela
const CALMA := 0.35                             ## segundos em que a escolha recem-nascida ignora o toque de quem estava lendo
const PERTO := 6.0                              ## metros de um lado ao outro da tela
const REACAO := {&"ama": ["Amou!", "vila_coracao", 16], &"gosta": ["Gostou!", "vila_gosta", 9], &"normal": ["Aceitou!", "vila_presente", 5],
	&"nao_curte": ["Valeu a intenção", "vila_careta", 3]}

var id := ""
var bandejas: Dictionary[StringName, VilaBandeja] = {
	&"presente": VilaPresente.new(), &"loja": VilaLoja.new(), &"feira": VilaFeira.new(), &"encomendas": VilaEncomendas.new(), &"pintar": VilaPintar.new(),
	&"servico": VilaServico.new(), &"familia": VilaCasaCheia.new()}
var escolhas := VilaPecas.coluna(12, BoxContainer.ALIGNMENT_END)
var botoes: Dictionary[StringName, Button] = {} ## as escolhas que estao na tela, pelo nome
var _onde := Vector2.INF
var _fila: Array[Dictionary] = []               ## o que falta mostrar: balao, festa, ganhou, reacao
var _balao: PanelContainer
var _texto := Label.new()
var _placa: PanelContainer
var _nome: Label
var _oficio: Label
var _amizade: PanelContainer
var _coracoes := VilaCoracoes.new(46)
var _falta: Label
var _mais: TextureRect
var _retrato := Control.new()
var _letras := 0.0
var _total := 0
var _ritmo := LETRAS
var _calma := 0.0                               ## quanto falta para as escolhas valerem
var _festejando: VilaMomento
var _guardada := {}                             ## a fala que uma bandeja trouxe, para quando ela sair da frente


func montar(de: Mundo) -> void:
	super(de)
	gui_input.connect(_tocou)
	_balao = VilaPecas.painel(Estilo.CREME, 34, 46, 11)
	_balao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_balao)
	_balao.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_balao.offset_right = -LADO - 26
	_balao.offset_top = -224
	var bico := Bico.new()
	_balao.add_child(bico)
	bico.top_level = false
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING # a palavra ja nasce na linha certa
	_texto.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_texto.add_theme_font_size_override(&"font_size", 37)
	_texto.add_theme_constant_override(&"line_spacing", -4)
	var m := MarginContainer.new()
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_theme_constant_override(&"margin_top", 26)
	m.add_theme_constant_override(&"margin_right", 46)
	m.add_child(_texto)
	_balao.add_child(m)

	_placa = VilaPecas.painel(Estilo.AZUL, 24, 28, 6)
	_placa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_placa)
	_placa.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_placa.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_placa.offset_left = 34
	_placa.offset_bottom = -188
	_placa.offset_top = _placa.offset_bottom
	_placa.rotation_degrees = -1.6
	var l := VilaPecas.linha(14)
	_placa.add_child(l)
	_nome = Estilo.rotulo("", 36, Color.WHITE)
	l.add_child(_nome)
	_oficio = Estilo.rotulo("", 26, Color.WHITE)
	l.add_child(_oficio)

	_amizade = VilaPecas.painel(Estilo.CREME, 18, 30, 6)
	_amizade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_amizade)
	_amizade.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_amizade.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_amizade.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_amizade.offset_right = -LADO - 60
	_amizade.offset_left = _amizade.offset_right
	_amizade.offset_bottom = -192
	_amizade.offset_top = _amizade.offset_bottom
	l = VilaPecas.linha(12)
	_amizade.add_child(l)
	_coracoes.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(_coracoes)
	_falta = Estilo.rotulo("", 25, Estilo.CLARO)
	l.add_child(_falta)

	_mais = Estilo.icone("vila_seta", 44)
	area.add_child(_mais)
	_mais.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_mais.offset_right = -LADO - 46
	_mais.offset_left = _mais.offset_right - 44
	_mais.offset_bottom = -26
	_mais.offset_top = -70
	_retrato.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_retrato)
	_retrato.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_retrato.offset_left = 210
	_retrato.offset_top = -620

	area.add_child(escolhas)
	escolhas.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	escolhas.offset_left = -LADO
	for k in bandejas:
		var b := bandejas[k]
		VilaPecas.cheio(b)
		b.montar(mundo, voo)
		area.add_child(b)
		b.voltou.connect(_voltou_da_bandeja)
		b.falou.connect(func(r: Dictionary) -> void: _guardada = r)
		b.pediu.connect(ir)
		b.acenou.connect(pediu.emit)
		b.avisou.connect(func(frase: String) -> void: pediu.emit(&"recado", {frase = frase}))
	(bandejas[&"servico"] as VilaServico).casa.connect(_ver_a_casa)


## {id, presente, onde: lugar do vizinho em metros, se a principal souber}
func abrir(d := {}) -> void:
	super(d)
	id = str(d.get("id", ""))
	_onde = d.get("onde", Vector2.INF)
	var vila := mundo.vila
	if mundo.ajustes.morador(id) == null or not (vila.chegou(id) or vila.esperando == id):
		_saindo = true
		fechou.emit.call_deferred()
		return
	var m := mundo.ajustes.morador(id)
	_nome.text = m.chama
	_oficio.text = m.oficio
	_placa.add_theme_stylebox_override(&"panel", VilaPecas.caixa(_cor_da_placa(m), 28, 6, 24))
	VilaPecas.esvaziar(_retrato)
	if _onde == Vector2.INF:                    # sem o vizinho na frente da camera, a foto dele
		var aro := Panel.new()
		aro.size = Vector2(324, 328)
		aro.position = Vector2(-12, -12)
		aro.mouse_filter = Control.MOUSE_FILTER_IGNORE
		aro.material = VilaPecas.massa()
		aro.add_theme_stylebox_override(&"panel", Estilo.bola(Estilo.CREME, 10))
		_retrato.add_child(aro)
		_retrato.add_child(VilaPecas.retrato(m, 300))
	for b: VilaBandeja in bandejas.values():
		b.hide()
	_amizade.visible = vila.chegou(id)
	_mostrar_amizade(false)
	_fila.clear()
	_calar_escolhas()
	_texto.text = ""
	_mais.hide()
	_enquadrar(false)
	for x: Control in [_balao, _placa]:
		VilaPecas.entrar(x, 0.0 if x == _balao else 0.08)
	if d.get("presente", false) and vila.chegou(id) and vila.estado[id].conheceu:
		if vila.estado[id].deu:
			_presente_repetido()
		else:
			_abrir_bandeja(&"presente")
	else:
		_ouvir(vila.conversar(id))


static func _cor_da_placa(m: Morador) -> Color:
	var c := Color(m.cor)
	return c.darkened(clampf((c.get_luminance() - 0.32) * 1.1, 0.0, 0.5))   # a letra branca tem que aparecer


func limpar() -> void:
	super()
	_fila.clear()
	_guardada = {}
	_festejando = null
	_calar()
	_calar_escolhas()
	for b: VilaBandeja in bandejas.values():
		b.hide()
		b.limpar()


func voltar() -> bool:
	for b: VilaBandeja in bandejas.values():
		if b.visible:
			b.fechar()
			return true
	_tchau()
	return true


## O vizinho fica na parte livre da tela: em cima do balao, ou ao lado da bandeja.
func _enquadrar(com_bandeja: bool) -> void:
	if _onde != Vector2.INF:
		pediu.emit(&"camera", {onde = _onde + (Vector2(PERTO * 0.31, 0.35) if com_bandeja else Vector2(PERTO * 0.13, 1.0)), largura = PERTO})


# ------------------------------------------------------------------ a fala
## Poe na fila tudo que uma fala traz: a reacao, os baloes, o que ele trouxe, e a festa se a amizade subiu.
func _ouvir(r: Dictionary) -> void:
	if r.is_empty():
		_mostrar_escolhas()
		return
	if r.get("reacao", &"") != &"":
		_fila.append({tipo = &"reacao", qual = r.reacao})
	_por_baloes(r)
	if not (r.get("trouxe", {}) as Dictionary).is_empty():
		_fila.append({tipo = &"ganhou", itens = r.trouxe, moedas = 0})
	if int(r.get("pontos", 0)) > 0 and int(r.get("subiu", 0)) == 0:
		_mostrar_amizade(true)
	if int(r.get("subiu", 0)) > 0:
		_fila.append({tipo = &"subiu", nivel = r.subiu})
		_por_baloes(r.get("depois", {}))
	_avancar()


func _por_baloes(r: Dictionary) -> void:
	var primeiro := true
	for t: String in r.get("texto", []):
		_fila.append({tipo = &"balao", texto = t, gesto = r.gesto if primeiro else &"conversar"})
		primeiro = false


## O proximo da fila. Fila vazia: as escolhas.
func _avancar() -> void:
	_calar_escolhas()
	_mais.hide()
	if _fila.is_empty():
		_mostrar_escolhas()
		return
	var x: Dictionary = _fila.pop_front()
	match x.tipo:
		&"balao":
			_dizer(x.texto)
			pediu.emit(&"gesto", {id = id, gesto = x.gesto})
		&"reacao":
			_reagir(x.qual)
			_avancar()
		&"ganhou":
			ganhar(x.itens, x.moedas, "Ganhou da vizinhança!")
			_avancar()
		&"subiu":
			_festejar(x.nivel)


func _dizer(t: String) -> void:
	_texto.text = t
	_texto.visible_characters = 0
	_letras = 0.0
	_total = t.length()
	var s := Som.falar(id, _total)              # a voz diz quanto tempo leva
	_ritmo = _total / s if s > 0.0 else LETRAS


func escrevendo() -> bool:
	return _total > 0


func _process(delta: float) -> void:
	if not visible:
		return
	_calma -= delta
	if escrevendo():
		_letras += delta * _ritmo
		_texto.visible_characters = mini(int(_letras), _total)
		if _letras >= _total:
			_terminar()
	elif _mais.visible:
		_mais.offset_bottom = -26.0 - absf(sin(Time.get_ticks_msec() / 260.0)) * 9.0
		_mais.offset_top = _mais.offset_bottom - 44.0


func _terminar() -> void:
	_total = 0
	_texto.visible_characters = -1
	if _fila.is_empty():
		_mostrar_escolhas()
	else:
		_mais.show()


func _calar() -> void:
	_total = 0
	_texto.visible_characters = -1
	Som.calar()


func _tocou(e: InputEvent) -> void:
	if not (e is InputEventScreenTouch and e.pressed) or _saindo or _festejando != null:
		return
	if escrevendo():
		_calar()
		_terminar()
	elif _mais.visible:
		Som.tocar("toque", -8.0)
		_avancar()


# ------------------------------------------------------------------ amizade
func _mostrar_amizade(devagar: bool) -> void:
	if not mundo.vila.chegou(id):
		return
	_coracoes.mostrar(VilaCoracoes.quanto(mundo.vila, id), devagar)
	var p := mundo.vila.para_subir(id)
	_falta.text = "faltam %d" % p.falta if p.falta > 1 else ("falta 1" if p.falta == 1 else "amizade de verdade")
	if devagar:
		VilaPecas.pular(_amizade, 1.1)


## Em cima da cabeca do vizinho, na tela.
func _cabeca() -> Vector2:
	var r := area.get_global_rect()
	return r.position + (r.size * Vector2(0.38, 0.3) if _onde != Vector2.INF else Vector2(_retrato.offset_left + 440, r.size.y * 0.34))


func _reagir(qual: StringName) -> void:
	var x: Array = REACAO[qual]
	var p := VilaPecas.painel(Estilo.CORAL if qual == &"ama" else (VilaPecas.OURO if qual == &"gosta" else Estilo.CREME), 26, 34, 8)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := VilaPecas.linha(12)
	p.add_child(l)
	l.add_child(Estilo.icone(x[1], 76 if qual == &"ama" else 60))
	l.add_child(Estilo.rotulo(x[0], 54 if qual == &"ama" else 40, Color.WHITE if qual in [&"ama", &"gosta"] else Estilo.TINTA))
	voo.add_child(p)
	p.reset_size()
	p.global_position = _cabeca() - Vector2(p.size.x * 0.5, 120)
	p.rotation_degrees = -4.0
	VilaPecas.entrar(p, 0.0, 0.4)
	_some_depois(p, 1.5)
	if qual != &"nao_curte":
		VilaChuva.soltar(voo, ["vila_coracao"], _cabeca(), x[2])
	if qual in [&"ama", &"gosta"]:
		Som.tocar("coracao")


func _some_depois(p: Control, segundos: float) -> void:
	var t := p.create_tween()
	t.tween_interval(segundos)
	t.tween_property(p, "position:y", p.position.y - 40.0, 0.25)
	t.parallel().tween_property(p, "modulate:a", 0.0, 0.25)
	t.tween_callback(p.queue_free)


## O que entrou na mochila: aparece grande no alto e some.
func ganhar(itens: Dictionary, moedas: int, titulo := "") -> void:
	if itens.is_empty() and moedas <= 0:
		return
	var p := VilaPecas.painel(VilaPecas.PAPEL, 28, 36, 8)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(v)
	if titulo != "":
		v.add_child(VilaPecas.ao_meio(Estilo.rotulo(titulo, 28, Estilo.CLARO)))
	var l := VilaPecas.linha(18, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(l)
	if moedas > 0:
		l.add_child(Estilo.icone("moeda", 74))
		l.add_child(Estilo.rotulo("+%d" % moedas, 48))
	for i: String in itens:
		l.add_child(Estilo.icone(i, 84))
		l.add_child(Estilo.rotulo("+%d" % itens[i], 48))
	voo.add_child(p)
	p.reset_size()
	p.position = Vector2((voo.size.x - LADO - p.size.x) * 0.5, 40)
	VilaPecas.entrar(p, 0.0, 0.5)
	_some_depois(p, 2.0)
	if moedas > 0:
		Som.tocar("moeda")


func _festejar(nivel: int) -> void:
	_mostrar_amizade(true)
	_festejando = VilaMomento.amizade(mundo, id, nivel)
	por_cima(_festejando, _acabar_festa)
	_festejando.pronto.connect(_acabar_festa)
	VilaChuva.soltar(voo, ["vila_coracao", "vila_coracao", "estrela"], size * Vector2(0.5, 0.45), 26, 1.35, 60)
	Som.tocar("subiu_nivel")
	pediu.emit(&"gesto", {id = id, gesto = &"comemorar"})


func _acabar_festa() -> void:
	if _festejando == null or not _festejando.da_para_fechar():
		return
	_festejando = null
	VilaPecas.esvaziar(voo)
	_avancar()


# ------------------------------------------------------------------ escolhas
func _calar_escolhas() -> void:
	botoes.clear()
	VilaPecas.esvaziar(escolhas)


func _mostrar_escolhas() -> void:
	_calar_escolhas()
	_mais.hide()
	_calma = CALMA
	var vila := mundo.vila
	var itens: Array[Control] = []
	if vila.esperando == id:
		itens.append(_escolha(&"lugar", "Escolher o lugar", "casa_" + id, Estilo.VERDE, _escolher_lugar, true))
	else:
		var p := _pedido()
		if not p.is_empty():
			itens.append(_bilhete(p))
		var outras := _do_oficio()
		var g := VilaPecas.grade(2, 12)
		itens.append(g)
		g.add_child(_escolha(&"presentear", "Presentear", "vila_presente", Estilo.CREME, _presentear))
		if vila.estado[id].deu:                 # ja ganhou hoje: o visto diz isso sem texto
			var ok := Estilo.icone("confirmar", 44)
			botoes[&"presentear"].add_child(ok)
			ok.position = Vector2(150, 8)
		for o in outras:
			g.add_child(o)
	itens.append(_escolha(&"tchau", "Tchau", "vila_tchau", VilaPecas.MEL, _tchau, true))
	for i in itens.size():
		escolhas.add_child(itens[i])
	for i in itens.size():
		VilaPecas.entrar(itens[i], i * 0.05)


## Um botao da coluna: deitado quando e largo, em pe quando sao dois lado a lado.
func _escolha(nome: StringName, texto: String, figura: String, cor: Color, faz: Callable, largo := false) -> Button:
	var b := Estilo.botao("", cor)
	b.custom_minimum_size = Vector2(LADO if largo else (LADO - 12) * 0.5, 104 if largo else 128)
	var c: BoxContainer = VilaPecas.linha(16, BoxContainer.ALIGNMENT_CENTER) if largo else VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(c, Vector4(6, 4, 6, 12)))
	var i := Estilo.icone(figura, 76 if largo else 66)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	i.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.add_child(i)
	c.add_child(VilaPecas.ao_meio(Estilo.rotulo(texto, 34 if largo else 27, Color.WHITE if cor.get_luminance() < 0.6 else Estilo.TINTA)))
	b.pressed.connect(func() -> void:
		if not _saindo and _calma <= 0.0:
			faz.call())
	botoes[nome] = b
	return b


func _pedido() -> Dictionary:
	for p in mundo.vila.pedidos:
		if p.de == id:
			return p
	return {}


## O pedido e um bilhete preso com fita: o que, quantos faltam, ate quando e o que paga.
func _bilhete(p: Dictionary) -> Control:
	var c := VilaPecas.painel(VilaPecas.PAPEL, 18, 22, 7)
	var v := VilaPecas.coluna(8)
	c.add_child(v)
	var l := VilaPecas.linha(14)
	v.add_child(l)
	var tenho: int = mini(mundo.economia.total(p.item), p.n)
	var f := VilaPecas.item(p.item, 116, "× %d" % p.n)
	l.add_child(f)
	var faz := mundo.ajustes.morador(mundo.ajustes.itens()[p.item].de)
	if faz != null:                             # um precisa do que o outro faz: o rosto diz de quem sai
		var r := VilaPecas.retrato(faz, 50)
		r.position = Vector2(-8, -6)
		f.add_child(r)
	var d := VilaPecas.coluna(-2, BoxContainer.ALIGNMENT_CENTER)
	d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(d)
	var i: Item = mundo.ajustes.itens()[p.item]
	d.add_child(VilaPecas.texto(i.nome, 27, Estilo.TINTA, 200))
	var h := VilaPecas.linha(6)
	d.add_child(h)
	h.add_child(Estilo.icone("vila_prazo", 34))
	h.add_child(Estilo.rotulo(VilaPecas.prazo(p.ate, mundo.vila.dia()), 25, Estilo.CORAL.darkened(0.12) if p.ate <= mundo.vila.dia() else Estilo.CLARO))
	var paga := VilaPecas.preco(mundo.economia, p.moedas, p.premio, 40, false)
	paga.alignment = BoxContainer.ALIGNMENT_BEGIN
	d.add_child(paga)
	var pode: bool = tenho >= int(p.n)
	var b := VilaPecas.botao("Entregar" if pode else ("Você tem %d de %d" % [tenho, p.n]), "confirmar" if pode else "", Estilo.VERDE, int(LADO - 36))
	VilaPecas.acender(b, pode, Estilo.VERDE)
	b.pressed.connect(func() -> void:
		if not _saindo and _calma <= 0.0:
			_entregar(p, b))
	botoes[&"entregar"] = b
	v.add_child(b)
	return c


## O que so este vizinho faz por voce.
func _do_oficio() -> Array[Button]:
	var r: Array[Button] = []
	var vila := mundo.vila
	match id:
		"capivara": r.append(_escolha(&"mesa", "Pôr a mesa", "mesa", Estilo.CREME, ir.bind(&"tela", {qual = &"mesa", aba = &"mesa"})))
		"tatu": r.append(_escolha(&"obra", "Máquinas", "moinho", Estilo.CREME, ir.bind(&"construir", {aba = "producao"})))
		"joao": r.append(_escolha(&"servico", "O serviço", "obra", Estilo.CREME, _abrir_bandeja.bind(&"servico")))
		"angola": r.append(_escolha(&"encomendas", "Encomendas", "vila_encomenda", Estilo.CREME, _abrir_bandeja.bind(&"encomendas")))
		"tamandua", "preguica": r.append(_escolha(&"obra", "Enfeites", "vaso", Estilo.CREME, ir.bind(&"construir", {aba = "enfeite"})))
		"quati":
			r.append(_escolha(&"loja", "Loja", "vila_loja", Estilo.CREME, _abrir_bandeja.bind(&"loja")))
			if Calendario.feira(vila.dia()):
				r.append(_escolha(&"feira", "Feira", "vila_feira", VilaPecas.MEL, _abrir_bandeja.bind(&"feira")))
		"arara": r.append(_escolha(&"roupas", "Roupas", "linha", Estilo.CREME, ir.bind(&"tela", {qual = &"criar", primeira = false})))
		"tucano": r.append(_escolha(&"pintar", "Pintar", "tinta", Estilo.CREME, _abrir_bandeja.bind(&"pintar")))
		"sapo": r.append(_escolha(&"cancao", "Canção", "cancao", Estilo.CREME, _usar.bind("cancao")))
		"onca": r.append(_escolha(&"obra", "Defesas", "besta", Estilo.CREME, ir.bind(&"construir", {aba = "defesa"})))
		"jabuti": r.append(_escolha(&"historia", "Um caso", "historia", Estilo.CREME, _usar.bind("historia")))
		"lobo": r.append(_escolha(&"mapinha", "Explorar", "mapinha", Estilo.CREME, _usar.bind("mapinha")))
	if VilaFamilia.tem(mundo, id):
		r.append(_escolha(&"familia", "A família", "familia", Estilo.CREME, _abrir_bandeja.bind(&"familia")))
		var f: Dictionary = Ajustes.familias()[mundo.ajustes.morador(id).especie]
		var lugares := mundo.obras.todas(f.trabalho)
		if not lugares.is_empty():
			r.append(_escolha(&"trabalho", mundo.ajustes.construcao(f.trabalho).nome.get_slice(" ", 0), f.trabalho, Estilo.CREME, ir.bind(&"tela", {qual = &"maquina", q = lugares[0].q})))
	if not vila.festa.is_empty():
		r.append(_escolha(&"festa", "Festa", "vila_festa", VilaPecas.MEL, ir.bind(&"tela", {qual = &"mesa", aba = &"festa"})))
	return r


func _tchau() -> void:
	if not _saindo:
		_calar()
		pediu.emit(&"gesto", {id = id, gesto = &"acenar"})
		pediu.emit(&"camera", {})
		sair()


func _escolher_lugar() -> void:
	ir(&"construir", {aba = "vila", id = "casa_" + id})


func _presentear() -> void:
	if mundo.vila.estado[id].deu:
		_presente_repetido()
	else:
		_abrir_bandeja(&"presente")


## Ja ganhou hoje: ele mesmo conta. Este comando nao gasta nada.
func _presente_repetido() -> void:
	for i in mundo.economia.mochila:
		if mundo.economia.total(i) > 0:
			_ouvir(mundo.vila.presentear(id, i))
			return
	pediu.emit(&"recado", {frase = "%s já ganhou presente hoje." % mundo.ajustes.morador(id).chama})
	_mostrar_escolhas()


func _entregar(p: Dictionary, b: Button) -> void:
	var i := mundo.vila.pedidos.find(p)
	if i < 0 or mundo.vila.dia() > p.ate:       # venceu com a tela aberta
		pediu.emit(&"recado", {frase = "Esse pedido já passou. Logo vem outro."})
		VilaPecas.negar(b)
		_mostrar_escolhas()
		return
	if not mundo.vila.pode_entregar(i):
		var falta: int = p.n - mundo.economia.total(p.item)
		pediu.emit(&"recado", {frase = "%s %d %s." % ["Falta" if falta == 1 else "Faltam", falta, Falas.do_item(mundo.ajustes.itens()[p.item], falta)]})
		VilaPecas.negar(b)
		return
	var de := b.get_global_rect().get_center() - Vector2(0, 110)
	if not mundo.vila.entregar(i):
		VilaPecas.negar(b)
		return
	pediu.emit(&"heroi", {gesto = &"entregar"})
	VilaPecas.voar(voo, p.item, de, _cabeca() + Vector2(0, 120), p.n)
	ganhar(p.premio, p.moedas)
	pediu.emit(&"gesto", {id = id, gesto = &"presente", item = p.item})
	_ouvir(mundo.vila.ultima_fala)


# ------------------------------------------------------------------ cancao, historia e mapinha
func _usar(item: String) -> void:
	var b: Button = botoes.get(StringName(item))
	var tinha := mundo.economia.total(item)
	var antes := mundo.vila.nivel(id)
	var r := mundo.vila.usar(item)
	if r.is_empty():
		if b != null:
			VilaPecas.negar(b)
		var nome := mundo.ajustes.morador(id).chama
		pediu.emit(&"recado", {frase = ("Uma por dia. Amanhã tem mais." if tinha > 0 else
			"%s deixa %s na banca quando janta bem." % [nome, {"cancao": "a canção", "historia": "o livro", "mapinha": "o mapinha"}[item]])})
		return
	_calar_escolhas()
	if mundo.vila.nivel(id) > antes:            # a roda de historia vale amizade para todos
		_fila.append({tipo = &"subiu", nivel = mundo.vila.nivel(id)})
	match item:
		"cancao":
			VilaChuva.soltar(voo, ["cancao", "vila_coracao"], _cabeca(), 14)
			pediu.emit(&"gesto", {id = id, gesto = &"dancar"})
			_cartaz("cancao", "Hoje a granja, a leiteria e a fiação rendem em dobro!")
			_avancar()
		"mapinha":
			ganhar(r.itens, r.moedas, "Olha o que apareceu no caminho!")
			for s: String in r.sementes:
				_cartaz("semente_" + s if VilaPecas.tem_figura("semente_" + s) else s, "%d sementes de %s!" % [r.sementes[s], Falas.do_item(mundo.ajustes.itens()[s])])
			pediu.emit(&"gesto", {id = id, gesto = &"comemorar"})
			_avancar()
		"historia":
			var folhas: Array = [[r.titulo, r.texto]]
			if r.segredo > 0:
				folhas.append(["Segredo: " + str(r.segredo_titulo), r.segredo_texto])
			var livro := VilaLeitura.new()
			livro.montar_livro(folhas, id, mundo.ajustes)
			por_cima(livro)
			livro.pronto.connect(func() -> void:
				VilaPecas.esvaziar(voo)
				if r.segredo > 0:
					ganhar(r.premio, 0, "Descobriu um segredo!")
				_mostrar_amizade(true)
				_avancar())


## Uma frase com figura, no alto, por dois segundos.
func _cartaz(figura: String, frase: String) -> void:
	var p := VilaPecas.painel(VilaPecas.PAPEL, 28, 36, 8)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := VilaPecas.linha(16, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(l)
	l.add_child(Estilo.icone(figura, 84))
	l.add_child(Estilo.rotulo(frase, 34))
	voo.add_child(p)
	p.reset_size()
	p.position = Vector2((voo.size.x - LADO - p.size.x) * 0.5, 40)
	VilaPecas.entrar(p, 0.0, 0.5)
	_some_depois(p, 2.4)


# ------------------------------------------------------------------ bandejas
func _abrir_bandeja(qual: StringName, de_quem := id) -> void:
	_calar_escolhas()
	for x: Control in [_balao, _placa, _amizade, _mais]:
		x.hide()
	_retrato.offset_left = 20 if _onde == Vector2.INF else _retrato.offset_left
	_enquadrar(true)
	bandejas[qual].abrir(de_quem)


## O Joao mostra a casa de uma familia: a bandeja dele sai, e a dela entra no lugar.
func _ver_a_casa(de_quem: String) -> void:
	bandejas[&"servico"].hide()
	bandejas[&"servico"].limpar()
	_abrir_bandeja(&"familia", de_quem)


func _voltou_da_bandeja() -> void:
	_retrato.offset_left = 210
	_enquadrar(false)
	for x: Control in [_balao, _placa]:
		VilaPecas.entrar(x)
	_amizade.visible = mundo.vila.chegou(id)
	var r := _guardada
	_guardada = {}
	_ouvir(r)


## O rabicho do balao, apontando para o vizinho.
class Bico extends Control:
	const ONDE := 0.42

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var x := size.x * ONDE
		var p := PackedVector2Array()
		for i in 13:                            # sobe numa curva, dobra a ponta e desce
			var k := i / 12.0
			p.append(Vector2(x - 46, 8).bezier_interpolate(Vector2(x - 14, 4), Vector2(x - 22, -40), Vector2(x - 8, -44), k))
		for i in 13:
			var k := i / 12.0
			p.append(Vector2(x - 2, -44).bezier_interpolate(Vector2(x + 12, -40), Vector2(x + 8, 2), Vector2(x + 46, 8), k))
		draw_colored_polygon(p, Estilo.CREME)
