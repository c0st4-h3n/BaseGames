class_name VilaPagTerras
extends VilaPagina
## O mapinha das nove terras: verde vive, rachada esta seca. Um toque escolhe; do lado, o que ela pede e o botao de reviver.

const CORES := {"fazenda": "93c766", "sul": "9fca62", "leste": "8fcf9a", "oeste": "aed06a", "norte": "6fb567", "sudeste": "86c08a", "sudoeste": "a9b968", "nordeste": "a3c79c", "noroeste": "7cc7a8"}

var pedacos: Dictionary[String, Pedaco] = {}
var escolhida := ""
var reviver: Button
var _lado: VBoxContainer
var _mapa: Control
var _momento: VilaMomento


func abrir_em(id: String) -> void:
	escolhida = id


func limpar() -> void:
	super()
	pedacos.clear()
	_momento = null


func encher() -> void:
	var t := mundo.terras
	titulo("Terras", "%d de %d já voltaram a viver" % [t.vivas.size(), t.todas().size() + 1])
	var l := VilaPecas.linha(26)
	add_child(VilaPecas.cheio(l))
	# a moldura do mapa: 64 x 48 quadrados
	_mapa = Control.new()
	_mapa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mapa.custom_minimum_size.x = 610
	_mapa.size_flags_vertical = Control.SIZE_EXPAND_FILL
	l.add_child(_mapa)
	for id: String in ["fazenda"] + t.todas():
		var p := Pedaco.new()
		p.montar(id, t.vivas.has(id), t.alcanca(id), Color(CORES.get(id, "93c766")), t.area(id))
		p.pressed.connect(escolher.bind(id))
		_mapa.add_child(p)
		pedacos[id] = p
	_mapa.resized.connect(_ladrilhar)
	_ladrilhar()
	_lado = VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(VilaPecas.esticar(_lado))
	if not pedacos.has(escolhida) or t.vivas.has(escolhida):
		escolhida = _a_proxima()
	escolher(escolhida)


## A mais barata que ja da para reviver; tudo vivo, a fazenda.
func _a_proxima() -> String:
	var t := mundo.terras
	var melhor := "fazenda"
	for id in t.todas():
		if t.alcanca(id) and (melhor == "fazenda" or int(t.dados(id).preco) < int(t.dados(melhor).preco)):
			melhor = id
	return melhor


func _ladrilhar() -> void:
	var u := minf(_mapa.size.x / 64.0, _mapa.size.y / 48.0)
	var o := (_mapa.size - Vector2(64, 48) * u) * 0.5
	for p: Pedaco in pedacos.values():
		p.position = o + Vector2(p.area.position + Vector2i(16, 12)) * u + Vector2(3, 3)
		p.size = Vector2(p.area.size) * u - Vector2(6, 6)
		p.queue_redraw()


func escolher(id: String) -> void:
	if pedacos.has(escolhida):
		pedacos[escolhida].escolher(false)
	escolhida = id
	pedacos[id].escolher(true)
	VilaPecas.esvaziar(_lado)
	reviver = null
	var t := mundo.terras
	var d := t.dados(id)
	var viva := t.vivas.has(id)
	var f := Estilo.icone("vila_terras" if viva else "vila_seca", 88)
	f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_lado.add_child(f)
	_lado.add_child(VilaPecas.ao_meio(Estilo.rotulo(d.get("nome", "A fazenda"), 42)))
	if viva:
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Onde tudo começou." if id == Terras.FAZENDA else "Viva de novo, e é sua.", 28, Estilo.CLARO, -1)))
		var b := VilaPecas.botao("Construir aqui", "construir", VilaPecas.MEL, 330, 32)
		b.name = "Construir"
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(func() -> void: caderno.ir(&"construir", {onde = Grade.centro(t.area(id).get_center())}))
		_lado.add_child(b)
		return
	if not t.alcanca(id):
		var faltam: Array = (d.antes as Array).filter(func(x: String) -> bool: return not t.vivas.has(x)).map(func(x: String) -> String: return t.dados(x).nome)
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Antes dela, %s." % " e ".join(faltam), 30, Estilo.CLARO, -1)))
	else:
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Dá para plantar, construir e receber gente nela.", 26, Estilo.CLARO, -1)))
	var paga := VilaPecas.mancha(VilaPecas.TRIGO, 28, 12)
	_lado.add_child(paga)
	paga.add_child(VilaPecas.preco(mundo.economia, int(d.preco), d.get("custa", {}), 58))
	reviver = VilaPecas.botao("Reviver", "gota", Estilo.VERDE, 330, 38)
	reviver.custom_minimum_size.y = 104
	reviver.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	VilaPecas.acender(reviver, _por_que_nao(id) == "", Estilo.VERDE)
	reviver.pressed.connect(_reviver.bind(id))
	_lado.add_child(reviver)


## As regras de reviver sao do mundo. Enquanto ele nao souber, a tela diz isso em vez de fingir.
func _por_que_nao(id: String) -> String:
	return mundo.call(&"por_que_nao_reviver", id) if mundo.has_method(&"por_que_nao_reviver") else "Esta terra ainda está descansando."


func _reviver(id: String) -> void:
	var nao := _por_que_nao(id)
	if nao != "" or not mundo.call(&"reviver", id):
		VilaPecas.negar(reviver)
		recado(nao if nao != "" else "Agora não deu. Tente de novo.")
		return
	var frase := mundo.vila.narrar("terra", id)
	VilaPecas.esvaziar(cabeca)
	limpar()
	escolhida = id
	encher()
	escolher(id)
	var p := pedacos[id]
	p.brotar()
	VilaChuva.soltar(caderno.voo, ["muda", "vila_coracao", "gota"], p.get_global_rect().get_center(), 18, 1.1, 54)
	await get_tree().create_timer(Pedaco.BROTA + 0.35).timeout # primeiro se ve a terra ficar verde
	if not is_visible_in_tree() or pedacos.get(id) != p:
		return
	var f := Estilo.icone("vila_terras", 270)
	f.size = Vector2(270, 270)
	_momento = VilaMomento.new()
	_momento.montar(f, "%s voltou a viver!" % mundo.terras.dados(id).nome, [VilaPecas.ao_meio(VilaPecas.texto(frase, 31, Estilo.CLARO, 700))] if frase != "" else [], "Que bonito!")
	var fim := func() -> void:
		if _momento != null and _momento.da_para_fechar():
			_momento = null
			VilaPecas.esvaziar(caderno.voo)
	_momento.pronto.connect(fim)
	caderno.por_cima(_momento, fim)
	VilaChuva.soltar(caderno.voo, ["vila_coracao", "muda", "estrela"], caderno.size * Vector2(0.5, 0.42), 24, 1.3, 58)


## Um pedaco do mapa, feito de massa: rachado quando seco, com tufos quando vivo.
class Pedaco extends Button:
	const BROTA := 0.9
	const SECA := Color("d3b088")
	var area := Rect2i()
	var id := ""
	var _viva := false
	var _alcanca := false
	var _cor := Color.WHITE
	var _verde := 1.0                           ## 0 a 1: quanto do verde ja cobriu
	var _escolhida := false
	var _sorte := RandomNumberGenerator.new()

	func montar(qual: String, viva: bool, alcanca: bool, cor: Color, onde: Rect2i) -> void:
		id = qual
		_viva = viva
		_alcanca = alcanca
		_cor = cor
		area = onde
		focus_mode = Control.FOCUS_NONE
		material = VilaPecas.massa()
		for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			add_theme_stylebox_override(e, StyleBoxEmpty.new())
		Estilo.com_som(self, "escolher")

	func escolher(sim: bool) -> void:
		_escolhida = sim
		z_index = 1 if sim else 0
		queue_redraw()

	func brotar() -> void:
		_verde = 0.0
		Compasso.bateu.connect(_bateu)

	## O verde anda em poses, como tudo que e de massa.
	func _bateu(_n: int) -> void:
		_verde = minf(1.0, _verde + 1.0 / (BROTA * 12.0))
		queue_redraw()
		if _verde >= 1.0:
			Compasso.bateu.disconnect(_bateu)

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var chao := _cor if _viva and _verde >= 1.0 else (SECA if _alcanca or _viva else SECA.darkened(0.1))
		var s := VilaPecas.caixa(chao, 22, 7, 0)
		s.border_color = chao.darkened(0.2)
		s.shadow_size = 4
		if _escolhida:
			s.set_border_width_all(7)
			s.border_color = Estilo.CORAL
			s.set_expand_margin_all(3)
		draw_style_box(s, r)
		_sorte.seed = hash(id)
		if not _viva or _verde < 1.0:           # as rachaduras
			for i in int(size.x * size.y / 6500.0):
				var p := Vector2(_sorte.randf_range(24, size.x - 24), _sorte.randf_range(22, size.y - 24))
				var linha := PackedVector2Array([p])
				var a := _sorte.randf_range(0, TAU)
				for k in 3:
					a += _sorte.randf_range(-0.9, 0.9)
					p = (p + Vector2(cos(a), sin(a)) * _sorte.randf_range(9, 17)).clamp(Vector2(14, 12), size - Vector2(14, 18))
					linha.append(p)
				draw_polyline(linha, chao.darkened(0.24), 3.5, true)
		if _viva and _verde < 1.0:              # a mancha verde que cresce
			for i in 9:
				var p := Vector2(_sorte.randf_range(0.2, 0.8), _sorte.randf_range(0.2, 0.8)) * size
				var raio := minf(size.x, size.y) * 0.62 * clampf(_verde * 1.6 - i * 0.06, 0.0, 1.0)
				raio = minf(raio, minf(minf(p.x, size.x - p.x), minf(p.y, size.y - p.y)) - 6)
				if raio > 2.0:
					draw_circle(p, raio, _cor, true, -1, true)
		if _viva:
			_vida()
		elif not _alcanca:                      # ainda longe: o cadeado diz sem texto
			var c := Acervo.figura("cadeado")
			draw_texture_rect(c, Rect2(size * 0.5 - Vector2(28, 30), Vector2(56, 56)), false, Color(1, 1, 1, 0.8))

	func _vida() -> void:
		var tufo := _cor.darkened(0.2)
		for i in int(size.x * size.y / 3600.0):
			var p := Vector2(_sorte.randf_range(20, size.x - 20), _sorte.randf_range(18, size.y - 24))
			for x: float in [-5.0, 0.0, 5.0]:
				draw_line(p, p + Vector2(x, -11.0 * minf(_verde, 1.0)), tufo, 4, true)
		if id == "fazenda":
			var c := Acervo.figura("casa_capivara" if VilaPecas.tem_figura("casa_capivara") else "vila_casa")
			var l := size.y * 0.62
			draw_texture_rect(c, Rect2(size * 0.5 - Vector2.ONE * l * 0.5, Vector2.ONE * l), false)
			return
		var copa := _cor.darkened(0.28)
		var k := clampf(_verde * 2.0 - 1.0, 0.0, 1.0) # as arvores nascem por ultimo
		if k <= 0.0:
			return
		for i in 2 + int(size.x / 130.0):       # arvorezinhas
			var p := Vector2(_sorte.randf_range(34, size.x - 34), _sorte.randf_range(44, size.y - 26))
			draw_line(p, p + Vector2(0, -16 * k), VilaPecas.MADEIRA_ESCURA, 8, true)
			draw_circle(p + Vector2(0, -26 * k), 17 * k, copa.darkened(0.12), true, -1, true)
			draw_circle(p + Vector2(-2, -29 * k), 15 * k, copa, true, -1, true)
