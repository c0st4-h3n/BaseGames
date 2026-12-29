class_name PainelCriar
extends VilaTela
## O personagem na roda da mesa. Tres jeitos de abrir, com a mesma mesa:
## primeira vez    {primeira = true}: corpo, rosto, cabelo, roupa e nome, com um botao verde que leva de um ao outro
## guarda-roupa    {primeira = false}: tudo de novo, com o que se ganhou e costurou. Roupa que falta se experimenta aqui mesmo
## costura         {qual = "criar", primeira = false}, pela Aurora: so roupa, com o preco, e o botao de costurar
## Nada do que muda a cara custa. So roupa nova custa, e pintar uma roupa gasta uma tinta.

const CELA := Vector2(118, 118)
const LARGO := 676.0
const ABAS: Array[Array] = [[&"corpo", "criar_corpo", "Corpo"], [&"rosto", "criar_rosto", "Rosto"], [&"cabelo", "criar_cabelo", "Cabelo"], [&"roupa", "vestir", "Roupa"], [&"nome", "criar_nome", "Nome"]]
const VAGAS: Array[Array] = [["cabeca", "criar_cabeca"], ["tronco", "vestir"], ["pernas", "criar_pernas"], ["pes", "criar_pes"], ["extra", "criar_extra"]]
const PERGUNTAS := {&"corpo": "Quem chega na fazenda?", &"rosto": "E esse rostinho?", &"cabelo": "Capricha no cabelo.", &"roupa": "Com que roupa?", &"nome": "E o nome, qual é?"}
const NA_FAZENDA := 18                          ## letras do nome da fazenda
const ENTRE_PECAS := 2                          ## poses entre uma peca e outra do sorteio

var aba := &"corpo"
var vaga := "cabeca"
var primeira := false
var loja := false                               ## a Aurora esta costurando
var prova := {}                                 ## o que esta sendo experimentado: {roupa: id} ou {pinta: id, cor}
var palco := CriarPalco.new()
var teclado := func() -> int: return DisplayServer.virtual_keyboard_get_height() ## em pontos da tela do celular
var _vitrine := CriarVitrine.new()
var _calma := CriarCalma.new()
var _painel: PanelContainer
var _tira := VilaPecas.coluna(8)
var _abas: Dictionary[StringName, Button] = {}
var _corpo := MarginContainer.new()
var _pronto: Button
var _sorteia: Button
var _volta: Button
var _placa: PanelContainer                      ## o nome, no pe da roda
var _placa_nome := Estilo.rotulo("", 36)
var _placa_fazenda := Estilo.rotulo("", 25, Estilo.CLARO)
var _balao: PanelContainer
var _cala: Tween
var _frase := VilaPecas.texto("", 32)
var _cartao: PanelContainer                     ## a peca que se experimenta: quem costura, o que falta, o preco
var _celas: Array[Button] = []                  ## as opcoes da aba, na ordem
var _bolotas: Array[CriarBolota] = []
var _titulo: Label                              ## o nome da peca vestida
var _antes := {}                                ## como a pessoa estava ao abrir
var _sorteio: Array = []                        ## o que falta trocar: [campo, valor]
var _espera := 0
var _campo: LineEdit                            ## o que esta escrevendo
var _campos: Dictionary[String, LineEdit] = {}
var _dedo := -1
var _subiu := 0.0                               ## quanto a tela subiu por causa do teclado
var _so_o_boneco := false                       ## acabou: o painel foi embora


func montar(de: Mundo) -> void:
	super(de)
	add_child(palco)
	move_child(palco, 0)
	palco.montar()
	add_child(_vitrine)
	add_child(_calma)
	_vitrine.montar()
	mouse_filter = Control.MOUSE_FILTER_STOP
	gui_input.connect(_encostou)

	_painel = VilaPecas.painel(Estilo.CREME, 16)
	_painel.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	_painel.offset_left = -LARGO
	area.add_child(_painel)
	var v := VilaPecas.coluna(12)
	_painel.add_child(v)
	var meio := VilaPecas.linha(14)
	meio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(meio)
	meio.add_child(_tira)
	for x in ABAS:
		var b := VilaPecas.cartao(Vector2(104, 100), Estilo.CREME, 26)
		var c := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		VilaPecas.cheio(c, Vector4(2, 4, 2, 8))
		var i := Estilo.icone(x[1], 56)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(i)
		c.add_child(VilaPecas.ao_meio(Estilo.rotulo(x[2], 24)))
		b.add_child(c)
		b.pressed.connect(ver.bind(x[0]))
		_tira.add_child(b)
		_abas[x[0]] = b
	_corpo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_corpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_corpo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_corpo.custom_minimum_size.x = CELA.x * 4 + 24
	meio.add_child(_corpo)
	_pronto = VilaPecas.botao("Pronto", "confirmar", Estilo.VERDE, 0, 34)
	_pronto.pressed.connect(_avancar)
	v.add_child(_pronto)

	_balao = VilaPecas.painel(VilaPecas.PAPEL, 28, 30, 6)
	_balao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_balao.add_child(VilaPecas.ao_meio(_frase))
	area.add_child(_na_esquerda(_balao, true))

	var pe := VilaPecas.linha(18, BoxContainer.ALIGNMENT_BEGIN)
	pe.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	pe.offset_right = -LARGO - 24.0
	pe.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(pe)
	var lado := VilaPecas.coluna(12, BoxContainer.ALIGNMENT_END)
	pe.add_child(lado)
	_volta = VilaPecas.redondo("desfazer", Estilo.CREME, 96)
	_volta.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_volta.pressed.connect(_voltar_como_estava)
	lado.add_child(_volta)
	_sorteia = VilaPecas.redondo("criar_dado", VilaPecas.MEL, 132, 0.56)
	_sorteia.pressed.connect(sortear)
	lado.add_child(_sorteia)
	var centro := CenterContainer.new()
	area.add_child(_na_esquerda(centro, false))
	_placa = VilaPecas.painel(VilaPecas.PAPEL, 14, 28, 7)
	_placa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var p := VilaPecas.coluna(-6)
	p.custom_minimum_size.x = 190
	p.add_child(VilaPecas.ao_meio(_placa_nome))
	p.add_child(VilaPecas.ao_meio(_placa_fazenda))
	_placa.add_child(p)
	centro.add_child(_placa)
	_cartao = VilaPecas.painel(VilaPecas.PAPEL, 18, 32, 8)
	centro.add_child(_cartao)

	mundo.aparencia.mudou.connect(func() -> void: if visible: _mostrar())
	Compasso.bateu.connect(_bateu)
	_convidar.call_deferred()


## Quem ainda nao fez o personagem comeca por aqui, assim que o jogo abre.
func _convidar() -> void:
	if not mundo.aparencia.feito:
		pediu.emit(&"tela", {qual = &"criar", primeira = true})


## Alguma coisa no meio do que o painel deixa livre, em cima.
func _na_esquerda(c: Control, em_cima: bool) -> Control:
	var x := CenterContainer.new()
	x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	x.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if em_cima else Control.PRESET_BOTTOM_WIDE)
	x.offset_right = -LARGO - 24.0
	x.grow_vertical = Control.GROW_DIRECTION_END if em_cima else Control.GROW_DIRECTION_BEGIN
	x.add_child(c)
	return x


func abrir(dados := {}) -> void:
	super(dados)
	_calma.comecar()                            # o "Pronto" nasce embaixo do dedo que apertou o botao grande
	primeira = dados.get("primeira", false)
	loja = dados.has("qual") and not primeira
	prova = {}
	_sorteio = []
	_antes = _como_esta()
	vaga = "cabeca"
	_tira.visible = not loja
	_so_o_boneco = false
	get_viewport().disable_3d = true            # o mundo de fora nao aparece: nao desenha
	palco.ligar(true)
	palco.sobra = 0.0
	_medir()
	ver(&"corpo" if primeira else &"roupa")
	if not primeira:
		_dizer(("Escolha o molde. A linha é comigo." if loja else "O que vai ser hoje?"), 2.8)
	VilaPecas.entrar(_painel)
	Som.tocar("abrir", -4.0)


## E embaixo do "Pronto" fica o botao grande.
func sair(o_que: Control = area) -> void:
	_calma.comecar()
	super(o_que)


func limpar() -> void:
	super()
	prova = {}
	_sorteio = []
	_largar_campo()
	_vitrine.soltar()
	palco.ligar(false)
	get_viewport().disable_3d = false


## A camera poe o boneco no meio do que o painel deixa livre. Sem painel, ele vem para o meio da tela.
func _medir(delta := -1.0) -> void:
	var quer := 0.0 if _so_o_boneco else size.x - area.global_position.x - area.size.x + LARGO
	if visible and size.x > 0.0 and area.size.x > 0.0 and not is_equal_approx(palco.sobra, quer):
		palco.sobra = quer if delta < 0.0 else move_toward(lerpf(palco.sobra, quer, 1.0 - exp(-7.0 * delta)), quer, 0.5)
		palco.olhar()


func arrumar() -> void:
	_medir()


func voltar() -> bool:
	if _so_o_boneco:                            # a festa de quem chegou ja vai acabar
		return true
	if _campo != null:
		_largar_campo()
	elif not prova.is_empty():
		_provar({})
	elif primeira:
		var i := _qual_aba()
		if i > 0:
			ver(ABAS[i - 1][0])
	else:
		sair()
	return true


func _qual_aba() -> int:
	for i in ABAS.size():
		if ABAS[i][0] == aba:
			return i
	return 0


## O botao verde: na primeira vez leva a proxima aba; na ultima, ou no guarda-roupa, acaba.
func _avancar() -> void:
	_sorteio = []
	_calma.comecar()
	if primeira and _qual_aba() < ABAS.size() - 1:
		ver(ABAS[_qual_aba() + 1][0])
		return
	_largar_campo()
	if not primeira:
		sair()
		return
	if mundo.aparencia.nome == "":
		mundo.aparencia.mudar("nome", CriarNomes.ideias(CriarNomes.GENTE, 1)[0])
	mundo.aparencia.mudar("feito", true)
	primeira = false
	palco.focar("tudo")
	palco.de_frente()
	palco.comemorar()
	Som.tocar("conquista")
	_dizer("Boas-vindas, %s!" % mundo.aparencia.nome)
	_so_o_boneco = true
	_painel.create_tween().tween_property(_painel, "position:x", _painel.position.x + LARGO + 200.0, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	_sorteia.hide()
	await get_tree().create_timer(1.5).timeout
	if visible:
		sair()
		_painel.position.x -= LARGO + 200.0


## A frase em cima do boneco. Com `segundos`, some sozinha.
func _dizer(frase: String, segundos := 0.0) -> void:
	_frase.text = frase
	_balao.visible = frase != ""
	if _cala != null:
		_cala.kill()
		_cala = null
	if frase == "":
		return
	VilaPecas.entrar(_balao)
	if segundos > 0.0:
		_cala = _balao.create_tween()
		_cala.tween_interval(segundos)
		_cala.tween_callback(_balao.hide)


# ------------------------------------------------------------------ as abas
func ver(qual: StringName) -> void:
	_largar_campo()
	if not prova.is_empty():
		prova = {}
		palco.vestir(_ficha())
	aba = qual
	VilaPecas.esvaziar(_corpo)
	_celas.clear()
	_bolotas.clear()
	_campos.clear()
	_titulo = null
	match qual:
		&"corpo": _fazer_opcoes("Corpo", "corpo", "Tom de pele", "pele")
		&"rosto": _fazer_rosto()
		&"cabelo": _fazer_opcoes("Cabelo", "cabelo", "Cor do cabelo", "cor_cabelo")
		&"roupa": _fazer_roupa()
		&"nome": _fazer_nome()
	palco.focar({&"corpo": "tudo", &"rosto": "rosto", &"cabelo": "cabelo", &"roupa": vaga, &"nome": "tudo"}[qual])
	palco.de_frente()
	_mostrar()
	VilaPecas.entrar(_corpo)
	if primeira and _frase.text != PERGUNTAS[qual]:
		_dizer(PERGUNTAS[qual])


## Os campos que `Boneco` veste, com o que esta sendo experimentado por cima.
func _ficha() -> Dictionary:
	var f := Boneco.de(mundo.aparencia)
	if prova.has("roupa"):
		var r := mundo.ajustes.roupa(prova.roupa)
		f.veste[r.parte] = r.id
	if prova.has("pinta"):
		f.cores[prova.pinta] = prova.cor
	return f


## A mesma pessoa, com uma coisa trocada.
func _com(campo: String, valor: Variant, sem_chapeu := false) -> Dictionary:
	var f := _ficha()
	if campo in Aparencia.PARTES:
		f.veste[campo] = valor
	else:
		f[campo] = valor
	if sem_chapeu:
		f.veste.cabeca = ""
	return f


func _secao(titulo: String) -> Label:
	return Estilo.rotulo(titulo, 27, Estilo.CLARO)


func _cela(o_que: Callable, tamanho := CELA) -> Button:
	var b := VilaPecas.cartao(tamanho, VilaPecas.TRIGO, 26)
	var t := TextureRect.new()
	t.name = "F"
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(VilaPecas.cheio(t, Vector4(5, 4, 5, 9)))
	b.pressed.connect(o_que)
	_celas.append(b)
	return b


func _fazer_opcoes(titulo: String, campo: String, titulo_cor: String, campo_cor: String) -> void:
	var v := VilaPecas.coluna(8)
	_corpo.add_child(v)
	var alto := campo == "corpo"
	if alto:
		v.add_child(_secao(titulo))
	var g := VilaPecas.grade(4, 8)
	v.add_child(g)
	for i in Aparencia.opcoes(campo):
		var b := _cela(_mudar.bind(campo, i), Vector2(CELA.x, 172 if alto else 124))
		if alto:                                # cartao em pe: a foto enche a altura, e sobra so dos lados
			(b.get_node(^"F") as TextureRect).stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		g.add_child(b)
	if alto:
		v.add_child(_secao(titulo_cor))
	var c := VilaPecas.grade(4, 8)
	v.add_child(c)
	for i in Aparencia.opcoes(campo_cor):
		var b := CriarBolota.new(Color(Ajustes.aparencias()[campo_cor][i]), i, 100 if not alto else 108)
		b.custom_minimum_size.x = CELA.x
		b.pressed.connect(_mudar.bind(campo_cor, i))
		c.add_child(b)
		_bolotas.append(b)


func _fazer_rosto() -> void:
	var v := VilaPecas.coluna(8)
	_corpo.add_child(v)
	for x: Array in [["Olhos", "olhos"], ["Marquinhas", "marca"]]:
		v.add_child(_secao(x[0]))
		var g := VilaPecas.grade(4, 8)
		v.add_child(g)
		for i in Aparencia.opcoes(x[1]):
			g.add_child(_cela(_mudar.bind(x[1], i), Vector2(CELA.x, 150)))


## As roupas desta vaga, na ordem de mostrar: as da pessoa, as que ja da para ter, e as outras.
func roupas() -> Array[Roupa]:
	var a := mundo.aparencia
	var r := mundo.ajustes.roupas.filter(func(x: Roupa) -> bool: return x.parte == vaga and (a.tem(x.id) or not primeira))
	var peso := func(x: Roupa) -> int: return 0 if a.tem(x.id) else (1 + x.nivel)
	var s: Array[Roupa] = []
	for p in Vila.PONTOS.size() + 1:            # dela, sem amizade e do nivel 1 ao 5
		s.append_array(r.filter(func(x: Roupa) -> bool: return peso.call(x) == p))
	return s


func _fazer_roupa() -> void:
	var v := VilaPecas.coluna(8)
	_corpo.add_child(v)
	var l := VilaPecas.linha(4)
	v.add_child(l)
	for x in VAGAS:
		var b := VilaPecas.cartao(Vector2(96, 96), VilaPecas.MEL if x[0] == vaga else Estilo.CREME, 26)
		b.name = x[0]
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_child(VilaPecas.cheio(Estilo.icone(x[1], 60), Vector4(8, 8, 8, 14)))
		b.pressed.connect(func() -> void:
			vaga = x[0]
			ver(&"roupa"))
		l.add_child(b)
	_titulo = _secao("")
	v.add_child(_titulo)
	var g := VilaPecas.grade(5 if loja else 4, 8)
	var lista := VilaPecas.rolagem(g)
	lista.name = "Lista"
	var beira := StyleBoxEmpty.new()            # a borda do escolhido nao pode encostar no corte da lista
	beira.set_content_margin_all(3)
	lista.add_theme_stylebox_override(&"panel", beira)
	lista.custom_minimum_size.y = CELA.y * 2 + 34      # duas filas e a pontinha da terceira, para se ver que rola
	v.add_child(lista)
	for r in roupas():
		var b := _cela(_tocar_roupa.bind(r.id))
		b.name = r.id
		g.add_child(b)
		if not mundo.aparencia.tem(r.id):
			var s := Control.new()
			s.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(VilaPecas.cheio(s))
			var tranca: bool = mundo.aparencia.niveis.get(r.morador, 0) < r.nivel
			var i := Estilo.icone("cadeado", 40) if tranca else VilaPecas.retrato(mundo.ajustes.morador("arara"), 44, not mundo.vila.chegou("arara"))
			s.add_child(i)
			i.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
			i.offset_left = -50
			i.offset_top = -56
			i.offset_right = -8
			i.offset_bottom = -14
	if vaga not in Aparencia.SEMPRE:
		var b := _cela(_tocar_roupa.bind(""))
		(b.get_node(^"F") as TextureRect).texture = Acervo.figura("criar_nada")
		(b.get_node(^"F") as TextureRect).modulate.a = 0.8
		VilaPecas.cheio(b.get_node(^"F") as Control, Vector4(26, 24, 26, 30))
		g.add_child(b)
		g.move_child(b, 0)                     # tirar e coisa de todo dia: nao pode ficar no fim da lista que rola
	var fila := VilaPecas.linha(2)
	for i in range(-1, Ajustes.aparencias().cores.size()):
		var b := CriarBolota.new(Color.WHITE, i, 98)
		b.pressed.connect(_pintar.bind(i))
		fila.add_child(b)
		_bolotas.append(b)
	var rola := ScrollContainer.new()
	rola.name = "Cores"
	rola.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	rola.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	rola.scroll_deadzone = 16
	rola.custom_minimum_size.y = 100
	rola.add_child(fila)
	v.add_child(rola)


# ------------------------------------------------------------------ o que se ve
## Tudo que depende da aparencia: o boneco, as amostras, o que esta escolhido.
func _mostrar() -> void:
	var a := mundo.aparencia
	palco.vestir(_ficha())
	_placa_nome.text = a.nome if a.nome != "" else "..."
	var fazenda: Variant = a.get(&"fazenda")
	_placa_fazenda.text = fazenda if fazenda is String else ""
	_placa_fazenda.visible = _placa_fazenda.text != ""
	_placa.visible = prova.is_empty() and a.nome != "" and aba in [&"corpo", &"nome"]
	_sorteia.visible = not loja and prova.is_empty()
	_volta.visible = not primeira and not loja and prova.is_empty() and _antes != _como_esta()
	var ultima := not primeira or aba == &"nome"
	VilaPecas.dizer(_pronto, "Começar!" if primeira and ultima else ("Pronto" if ultima else "Próximo"))
	var seta := _pronto.get_node(^"L/I") as TextureRect
	seta.texture = Acervo.figura("confirmar" if ultima else "criar_seta")
	seta.get_parent().move_child(seta, 0 if ultima else 1)
	for k in _abas:
		VilaPecas.pintar_cartao(_abas[k], VilaPecas.MEL if k == aba else Estilo.CREME, 26, Estilo.CORAL if k == aba else Color.TRANSPARENT)
	_mostrar_cartao()
	match aba:
		&"corpo":
			_fotografar(range(4).map(func(i: int) -> Dictionary: return _com("corpo", i)), "corpo")
			_marcar(a.corpo, a.pele)
		&"cabelo":
			_fotografar(range(8).map(func(i: int) -> Dictionary: return _com("cabelo", i, true)), "cabelo")
			_marcar(a.cabelo, a.cor_cabelo)
		&"rosto":
			_fotografar(range(4).map(func(i: int) -> Dictionary: return _com("olhos", i, true)) + range(4).map(func(i: int) -> Dictionary: return _com("marca", i, true)), "olhos")
			for i in 8:
				_pintar_cela(_celas[i], i % 4 == (a.olhos if i < 4 else a.marca))
		&"roupa":
			_mostrar_roupa()


func _fotografar(fichas: Array, parte: String, cada: Array = []) -> void:
	var fotos := _vitrine.tirar(fichas, parte, cada)
	for i in fotos.size():
		(_celas[i].get_node(^"F") as TextureRect).texture = fotos[i]


func _marcar(qual: int, cor: int) -> void:
	for i in _celas.size():
		_pintar_cela(_celas[i], i == qual)
	for b in _bolotas:
		b.escolher(b.indice == cor)


func _pintar_cela(b: Button, sim: bool) -> void:
	VilaPecas.pintar_cartao(b, VilaPecas.MEL if sim else VilaPecas.TRIGO, 26, Estilo.CORAL if sim else Color.TRANSPARENT)


func _vestida() -> String:
	return prova.get("roupa", mundo.aparencia.veste[vaga])


func _mostrar_roupa() -> void:
	var a := mundo.aparencia
	var lista := roupas()
	var f: Array = []
	for r in lista:
		f.append(CriarRetrato.vestida(_ficha(), mundo.ajustes, r.id))
	_fotografar(f, vaga, lista.map(func(r: Roupa) -> String: return CriarRetrato.de_onde(r.id, vaga)))
	var esta := _vestida()
	for i in _celas.size():
		var id: String = lista[i].id if i < lista.size() else ""
		_pintar_cela(_celas[i], id == esta)
		if id == esta:
			_ate_ela(_celas[i])
		if id != "":
			_celas[i].get_node(^"F").modulate.a = 1.0 if a.tem(id) or loja else 0.72
	var r := mundo.ajustes.roupa(esta)
	_titulo.text = r.nome if r != null else "Sem nada"
	var da_para_pintar := r != null and a.tem(r.id)
	(_bolotas[0].get_parent().get_parent() as Control).visible = da_para_pintar
	if da_para_pintar:
		_bolotas[0].pintar(Color(Boneco.dados().roupas[r.id].natural))
		for b in _bolotas:
			if b.indice >= 0:
				b.pintar(Color(Ajustes.aparencias().cores[b.indice]))
			b.escolher(b.indice == int(prova.get("cor", a.cores.get(r.id, -1))))
			if b.indice == int(prova.get("cor", a.cores.get(r.id, -1))):
				_ate_ela(b)


## A cor ou a roupa escolhida pode estar fora do pedaco que se ve.
## A lista acabou de nascer: o ScrollContainer so sabe rolar ate um filho no quadro seguinte.
func _ate_ela(b: Control) -> void:
	if not is_inside_tree():
		return
	await get_tree().process_frame
	if is_instance_valid(b) and b.is_inside_tree():
		(b.get_parent().get_parent() as ScrollContainer).ensure_control_visible(b)


## O que se experimenta: quem costura, o que falta e quanto custa. Ou quanto de tinta leva.
func _mostrar_cartao() -> void:
	_cartao.visible = not prova.is_empty()
	VilaPecas.esvaziar(_cartao)
	if aba == &"roupa":
		palco.focar(CriarRetrato.de_onde(_vestida(), vaga), not prova.is_empty())
	if prova.is_empty():
		return
	var l := VilaPecas.linha(16)
	_cartao.add_child(l)
	var v := VilaPecas.coluna(2, BoxContainer.ALIGNMENT_CENTER)
	var b: Button
	if prova.has("pinta"):
		l.add_child(Estilo.icone("tinta", 84))
		var tem := mundo.economia.total("tinta")
		v.add_child(Estilo.rotulo("Pintar assim?", 32))
		v.add_child(Estilo.rotulo("Gasta 1 tinta. Tenho %d." % tem if tem > 0 else "Precisa de 1 tinta.", 26, Estilo.CLARO if tem > 0 else Estilo.CORAL.darkened(0.12)))
		b = VilaPecas.botao("Pintar", "", Estilo.VERDE)
		VilaPecas.acender(b, tem > 0, Estilo.VERDE)
		b.pressed.connect(_pintou)
	else:
		var r := mundo.ajustes.roupa(prova.roupa)
		var falta := _falta(r.id)
		var chegou := mundo.vila.chegou("arara")
		var tranca: bool = mundo.aparencia.niveis.get(r.morador, 0) < r.nivel
		var foto := VilaPecas.retrato(mundo.ajustes.morador("arara"), 96, not chegou)
		foto.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(foto)
		v.add_child(Estilo.rotulo(r.nome, 32))
		var frase := falta if tranca else ("" if loja else ("Leve para a Aurora costurar." if chegou else "Quem costura ainda vem para a vila."))
		if frase != "":
			v.add_child(VilaPecas.texto(frase, 26, Estilo.CORAL.darkened(0.12) if tranca else Estilo.CLARO, 330.0))
		v.add_child(VilaPecas.preco(mundo.economia, r.preco, r.custa, 40.0))
		b = VilaPecas.botao("Costurar" if loja else "Tirar", "", Estilo.VERDE if loja else Estilo.CREME)
		if loja:
			VilaPecas.acender(b, falta == "", Estilo.VERDE)
			b.pressed.connect(_costurar)
		else:
			b.pressed.connect(func() -> void:
				_calma.comecar()                # o cartao some de baixo do dedo
				_provar({}))
	b.name = "Sim"
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(v)
	l.add_child(b)


# ------------------------------------------------------------------ trocar
func _mudar(campo: String, valor: int) -> void:
	_sorteio = []
	if mundo.aparencia.get(campo) == valor:
		palco.reagir(campo)
		return
	mundo.aparencia.mudar(campo, valor)
	_trocou({"olhos": "rosto", "marca": "rosto", "cor_cabelo": "cabelo"}.get(campo, campo))
	Som.tocar("tingir" if campo in ["pele", "cor_cabelo"] else "vestir", -4.0)


func _trocou(parte: String) -> void:
	palco.reagir(parte)
	if parte == "cabelo" or parte == "rosto":
		palco.de_frente()


func _tocar_roupa(id: String) -> void:
	_sorteio = []
	if CriarRetrato.de_onde(id, vaga) == "costas" or palco.de_costas():
		palco.de_frente(CriarRetrato.de_onde(id, vaga) == "costas")
	var a := mundo.aparencia
	if id == "" or a.tem(id):
		prova = {}
		if not (a.tirar(vaga) if id == "" else a.vestir(id)):
			_mostrar()                          # ja estava com ela: so sai do que experimentava
		Som.tocar("vestir")
		_trocou(vaga)
	else:
		_provar({roupa = id})


## Experimentar nao gasta nem muda a pessoa: so o boneco daqui veste.
func _provar(o_que: Dictionary) -> void:
	prova = o_que
	_mostrar()
	Som.tocar("vestir", -4.0)
	palco.reagir(vaga)
	if not prova.is_empty():
		VilaPecas.entrar(_cartao)


func _pintar(cor: int) -> void:
	_sorteio = []
	var a := mundo.aparencia
	var id := a.veste[vaga]
	if id == "" or cor == int(a.cores.get(id, -1)):
		prova = {}
		_mostrar()
		return
	if cor < 0:                                 # a cor de fabrica volta de graca
		a.cores.erase(id)
		prova = {}
		a.mudou.emit()
		Som.tocar("tingir")
		palco.reagir(vaga)
	elif a.feito:
		_provar({pinta = id, cor = cor})
	else:
		tingir(id, cor)


func _pintou() -> void:
	if tingir(prova.pinta, prova.cor):
		_calma.comecar()
		VilaPecas.voar(voo, "tinta", _cartao.get_global_rect().get_center(), Vector2((size.x - palco.sobra) * 0.5, size.y * 0.45), 3)
	else:
		VilaPecas.negar(_cartao)
		Som.tocar("erro", -6.0)
		_dizer("Precisa de 1 tinta. O Tucano faz.", 3.0)


## Pela regra. Roupa que ninguem pintou responde por uma cor que nao e a dela, e por isso recusaria justo essa.
func tingir(id: String, cor: int) -> bool:
	var a := mundo.aparencia
	var nova := not a.cores.has(id)
	if nova:
		a.cores[id] = -1
	var experimentava := prova
	prova = {}
	if not a.tingir(id, cor):
		if nova:
			a.cores.erase(id)
		prova = experimentava
		return false
	Som.tocar("tingir")
	palco.reagir(vaga)
	return true


## A frase da regra diz o bicho ("a Arara"); aqui cada vizinho vai pelo nome.
func _falta(id: String) -> String:
	var m := mundo.ajustes.morador(mundo.ajustes.roupa(id).morador)
	return mundo.aparencia.falta_para(id).replace(m.nome + ".", m.chama + ".")


func _costurar() -> void:
	var id: String = prova.roupa
	var falta := _falta(id)
	if falta != "":
		VilaPecas.negar(_cartao)
		Som.tocar("erro", -6.0)
		_dizer(falta, 3.0)
		return
	var r := mundo.ajustes.roupa(id)
	prova = {}
	if not mundo.aparencia.comprar(id):
		return
	_calma.comecar()
	mundo.mudou_bolsa.emit()
	mundo.aparencia.vestir(id)
	ver(&"roupa")
	Som.tocar("comprar")
	Som.tocar("vestir")
	var meio := Vector2((size.x - palco.sobra) * 0.5, size.y * 0.45)
	for i: String in r.custa:
		VilaPecas.voar(voo, i, _cartao.get_global_rect().get_center(), meio, mini(r.custa[i], 3))
	palco.focar("tudo")
	palco.comemorar()
	_dizer("Ficou uma beleza!", 3.0)


# ------------------------------------------------------------------ sorteio
func _como_esta() -> Dictionary:
	var d := Boneco.de(mundo.aparencia)
	d.erase("cores")
	return d


## As pecas trocam uma a uma: cada lugar passa por uma ideia, e na pose seguinte fica com a sorteada. A roda da uma volta.
func sortear() -> void:
	var a := mundo.aparencia
	var r := Aparencia.new(mundo.ajustes, mundo.economia)
	r.armario = a.armario.duplicate()
	r.sortear(randi())
	var outra := Aparencia.new(mundo.ajustes, mundo.economia)
	outra.armario = r.armario
	outra.sortear(randi())
	prova = {}
	_sorteio = []
	for campo: String in ["corpo", "pele", "pernas", "tronco", "pes", "cor_cabelo", "cabelo", "olhos", "marca", "extra", "cabeca"]:
		for x: Aparencia in [outra, r]:
			_sorteio.append([campo, x.veste[campo] if campo in Aparencia.PARTES else x.get(campo)])
	if not a.feito:
		for parte: String in ["tronco", "pernas"]:
			_sorteio.append(["cor:" + parte, randi_range(-1, Ajustes.aparencias().cores.size() - 1)])
	_espera = 0
	palco.focar("tudo")
	palco.dar_volta()
	VilaPecas.pular(_sorteia, 1.15)
	Som.tocar("girar")


func _bateu(_n: int) -> void:
	if not visible or _sorteio.is_empty():
		return
	_espera -= 1
	if _espera > 0:
		return
	_espera = 1 if _sorteio.size() % 2 == 0 else ENTRE_PECAS
	var x: Array = _sorteio.pop_front()
	var a := mundo.aparencia
	var campo: String = x[0]
	if campo.begins_with("cor:"):
		var id: String = a.veste[campo.trim_prefix("cor:")]
		if x[1] < 0:
			a.cores.erase(id)
			a.mudou.emit()
		else:
			a.cores[id] = x[1]
			a.mudou.emit()
	elif campo in Aparencia.PARTES:
		if x[1] == "":
			a.tirar(campo)
		else:
			a.vestir(x[1])
	else:
		a.mudar(campo, x[1])
	palco.reagir({"olhos": "rosto", "marca": "rosto", "cor_cabelo": "cabelo"}.get(campo, campo.trim_prefix("cor:")))
	Som.tocar("escolher", -8.0)
	if _sorteio.is_empty():
		Som.tocar("vestir")
		palco.comemorar(&"acenar")
		palco.focar({&"corpo": "tudo", &"rosto": "rosto", &"cabelo": "cabelo", &"roupa": vaga, &"nome": "tudo"}[aba])


## Tudo como estava quando abriu o guarda-roupa. Roupa costurada e tinta gasta continuam da pessoa.
func _voltar_como_estava() -> void:
	var a := mundo.aparencia
	_sorteio = []
	_calma.comecar()
	for campo: String in Aparencia.CAMPOS:
		a.set(campo, _antes[campo])
	a.veste.assign(_antes.veste)
	a.mudou.emit()
	Som.tocar("vestir")
	palco.reagir("corpo")


# ------------------------------------------------------------------ nome
func _fazer_nome() -> void:
	var v := VilaPecas.coluna(5)
	_corpo.add_child(v)
	_um_nome(v, "nome", "Seu nome", mundo.aparencia.nome, Aparencia.LETRAS, CriarNomes.GENTE)
	if mundo.aparencia.get(&"fazenda") != null:
		_um_nome(v, "fazenda", "Nome da fazenda", mundo.aparencia.get(&"fazenda"), NA_FAZENDA, CriarNomes.FAZENDA)


func _um_nome(v: BoxContainer, campo: String, titulo: String, valor: String, letras: int, lista: Array[String]) -> void:
	v.add_child(_secao(titulo))
	var e := LineEdit.new()
	e.name = campo
	e.text = valor
	e.max_length = letras
	e.placeholder_text = "Toque para escrever"
	e.custom_minimum_size.y = 96
	e.select_all_on_focus = true
	e.context_menu_enabled = false
	e.caret_blink = true
	e.add_theme_font_size_override(&"font_size", 40)
	e.add_theme_color_override(&"font_color", Estilo.TINTA)
	e.add_theme_color_override(&"font_placeholder_color", Color(Estilo.CLARO, 0.55))
	e.add_theme_color_override(&"caret_color", Estilo.CORAL)
	e.add_theme_color_override(&"selection_color", VilaPecas.MEL.darkened(0.08))
	e.add_theme_color_override(&"font_selected_color", Estilo.TINTA)
	for s: StringName in [&"normal", &"focus", &"read_only"]:
		var f := VilaPecas.liso(VilaPecas.PAPEL, 26, 22)
		f.set_border_width_all(6)
		f.border_color = Estilo.CORAL if s == &"focus" else Estilo.BORDA
		e.add_theme_stylebox_override(s, f)
	v.add_child(e)
	_campos[campo] = e
	e.text_changed.connect(func(t: String) -> void: _escreveu(campo, t))
	e.focus_entered.connect(func() -> void: _campo = e)
	e.focus_exited.connect(func() -> void:
		if _campo == e:
			_campo = null
		e.text = str(mundo.aparencia.get(campo)))
	e.text_submitted.connect(func(_t: String) -> void: e.release_focus())
	var fila := VilaPecas.linha(8)
	v.add_child(fila)
	var ideias := VilaPecas.linha(8)
	ideias.name = "Ideias"
	ideias.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(ideias)
	var outras := func() -> void:
		VilaPecas.esvaziar(ideias)
		for n in CriarNomes.ideias(lista, 3 if campo == "nome" else 2, [str(mundo.aparencia.get(campo))]):
			var b := VilaPecas.cartao(Vector2(120, 96), VilaPecas.TRIGO, 26)
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var t := VilaPecas.ao_meio(VilaPecas.texto(n, 27, Estilo.TINTA, -1)) # nome de fazenda e comprido: vai em duas linhas
			t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			b.add_child(VilaPecas.cheio(t, Vector4(8, 0, 8, 8)))
			b.pressed.connect(func() -> void:
				_largar_campo()
				e.text = n
				_escreveu(campo, n)
				palco.reagir("rosto"))
			ideias.add_child(b)
	outras.call()
	var d := VilaPecas.redondo("criar_dado", VilaPecas.MEL, 96)
	d.pressed.connect(func() -> void:
		outras.call()
		VilaPecas.pular(d, 1.15))
	fila.add_child(d)


func _escreveu(campo: String, t: String) -> void:
	if campo == "nome" and Aparencia.limpar(t) == "":
		mundo.aparencia.nome = ""               # apagou para escrever outro: a placa acompanha
		mundo.aparencia.mudou.emit()
	else:
		mundo.aparencia.mudar(campo, t)


func _largar_campo() -> void:
	if _campo != null:
		_campo.release_focus()
	_campo = null


## O teclado do celular sobe em alguns quadros: a tela sobe com ele, so o bastante para o campo aparecer.
func _process(delta: float) -> void:
	if not visible:
		return
	_medir(delta if palco.sobra > 0.0 else -1.0)
	var quer := 0.0
	if _campo != null and _campo.is_inside_tree():
		var alto: float = teclado.call() / get_viewport().get_screen_transform().get_scale().y
		if alto > 0.0:
			quer = maxf(0.0, _campo.global_position.y + _subiu + _campo.size.y + 20.0 - (size.y - alto))
	if is_equal_approx(quer, _subiu):
		return
	_subiu = lerpf(_subiu, quer, 1.0 - exp(-18.0 * delta))
	if absf(_subiu - quer) < 0.5:
		_subiu = quer
	area.position.y = VilaTela.FOLGA - _subiu


# ------------------------------------------------------------------ o dedo na roda
func _encostou(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and _dedo < 0:
			_dedo = e.index
			_largar_campo()
		elif not e.pressed and e.index == _dedo:
			_dedo = -1
			palco.soltar()
	elif e is InputEventScreenDrag and e.index == _dedo:
		palco.girar(e.relative.x)
