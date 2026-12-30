class_name VilaPagTerras
extends VilaPagina
## O mapinha das nove terras: verde vive, rachada esta seca, com cavalete esta em obra. Um toque escolhe; do lado, o que ela pede e o
## botao de chamar o Joao, ou quanto falta para ele acabar, e a ordem das obras.

const CORES := {"fazenda": "93c766", "sul": "9fca62", "leste": "8fcf9a", "oeste": "aed06a", "norte": "6fb567", "sudeste": "86c08a", "sudoeste": "a9b968", "nordeste": "a3c79c", "noroeste": "7cc7a8"}

var pedacos: Dictionary[String, Pedaco] = {}
var escolhida := ""
var reviver: Button                             ## chama o Joao: e o primeiro passo para ela voltar a viver
var _lado: VBoxContainer
var _mapa: Control


func abrir_em(id: String) -> void:
	escolhida = id


func limpar() -> void:
	super()
	pedacos.clear()
	reviver = null


func encher() -> void:
	var t := mundo.terras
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
		p.montar(id, t.vivas.has(id), t.alcanca(id), Color(CORES.get(id, "93c766")), t.area(id), _feito(id))
		p.pressed.connect(escolher.bind(id))
		_mapa.add_child(p)
		pedacos[id] = p
	_lado = VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(VilaPecas.esticar(_lado))
	_mapa.resized.connect(_ladrilhar)
	_ladrilhar()
	if not pedacos.has(escolhida) or t.vivas.has(escolhida):
		escolhida = _a_proxima()
	escolher(escolhida)


## Quanto desta terra ja foi limpo, de 0 a 1, ou -1 se ninguem mexe nela.
func _feito(id: String) -> float:
	return mundo.empreitada.servico(VilaObras.lugar(mundo, &"terra", id)).get("feito", 0.0) if mundo.terras.em_obra.has(id) else -1.0


## A que esta em obra; sem nenhuma, a mais barata que ja da para chamar; tudo vivo, a fazenda.
func _a_proxima() -> String:
	var t := mundo.terras
	for s in mundo.empreitada.fila:
		if s.tipo == &"terra":
			return s.id
	var melhor := "fazenda"
	for id in t.todas():
		if t.alcanca(id) and (melhor == "fazenda" or int(t.dados(id).preco) < int(t.dados(melhor).preco)):
			melhor = id
	return melhor


func _ladrilhar() -> void:
	if _lado != null:                           # folha mais alta, respiro maior
		_lado.add_theme_constant_override(&"separation", int(clampf(10.0 + (_mapa.size.y - 490.0) * 0.07, 10.0, 34.0)))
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
	var obra := t.em_obra.has(id)
	var topo := VilaPecas.linha(14, BoxContainer.ALIGNMENT_CENTER)
	_lado.add_child(topo)
	topo.add_child(Estilo.icone("vila_terras" if viva else ("obra" if obra else "vila_seca"), 68))
	topo.add_child(Estilo.rotulo(d.get("nome", "A fazenda"), 42))
	var ficha := VilaPecas.mancha(Estilo.VERDE if viva else (VilaPecas.OURO if obra else VilaPecas.APAGADO), 22, 4)
	(ficha.get_theme_stylebox(&"panel") as StyleBoxFlat).content_margin_left = 16
	(ficha.get_theme_stylebox(&"panel") as StyleBoxFlat).content_margin_right = 16
	ficha.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ficha.add_child(Estilo.rotulo("viva" if viva else ("em obra" if obra else "seca"), 26, Color.WHITE if viva else Estilo.TINTA))
	topo.add_child(ficha)
	if viva:
		_viva(id)
	elif obra:
		_em_obra(id)
	else:
		_seca(id, d)
	_ordem(id)


## A ordem das obras fica na cabeca da folha. Uma obra so, a que ja esta aberta embaixo, nao precisa de fila.
func _ordem(id: String) -> void:
	VilaPecas.esvaziar(cabeca)
	var f := mundo.empreitada.fila
	if f.is_empty() or (f.size() == 1 and f[0].tipo == &"terra" and f[0].id == id):
		titulo("Terras", _quantas())
		return
	cabeca.add_child(Estilo.rotulo("Terras", 44))
	var fila := VilaObras.fila(mundo, {tipo = &"terra", id = id}, _ir_na_obra)
	fila.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cabeca.add_child(fila)


func _quantas() -> String:
	var t := mundo.terras
	return "%d de %d já %s a viver" % [t.vivas.size(), t.todas().size() + 1, "voltaram" if t.vivas.size() > 1 else "voltou"]


func _viva(id: String) -> void:
	_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Onde tudo começou." if id == Terras.FAZENDA else "Viva de novo, e é sua.", 30, Estilo.CLARO, -1)))
	var b := VilaPecas.botao("Construir aqui", "construir", VilaPecas.MEL, 360, 34)
	b.name = "Construir"
	b.custom_minimum_size.y = 104
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(func() -> void: caderno.ir(&"construir", {onde = Grade.centro(mundo.terras.area(id).get_center())}))
	_lado.add_child(b)


## O Joao trabalhando nela: quanto falta, em dias e em coisas, e como dar uma mao.
func _em_obra(id: String) -> void:
	var i := VilaObras.lugar(mundo, &"terra", id)
	var s := mundo.empreitada.servico(i)
	var baixo := VilaObras.fazendo(mundo) if i <= 0 else "Começa depois de: %s." % VilaObras.nome(mundo, mundo.empreitada.fila[i - 1])
	_lado.add_child(VilaObras.cartao(mundo, VilaObras.falta(s.get("dias", 0)), baixo))
	var n := mundo.empreitada.faltam(id)
	var v := VilaPecas.coluna(0)
	_lado.add_child(v)
	v.add_child(VilaPecas.barra(s.get("feito", 0.0), 42))
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo("Já saíram %d de %d" % [n[1] - n[0], n[1]] if n[0] < n[1] else "Faltam %d para tirar" % n[0], 27, Estilo.CLARO)))
	var a := VilaPecas.linha(12)
	_lado.add_child(a)
	a.add_child(Estilo.icone("machado", 66))
	var frase := VilaPecas.texto("Tire você o que é pequeno, com o machado: acaba mais cedo.", 27, Estilo.TINTA, -1)
	frase.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	a.add_child(frase)


## O que ela pede, e o botao de chamar. Sem o Joao na vila, a foto dele e quando chega.
func _seca(id: String, d: Dictionary) -> void:
	var t := mundo.terras
	var nao := mundo.por_que_nao_chamar(id)
	var tem_joao := mundo.vila.chegou(Empreitada.QUEM)
	if not t.alcanca(id):
		var faltam: Array = (d.antes as Array).filter(func(x: String) -> bool: return not t.vivas.has(x)).map(func(x: String) -> String: return t.dados(x).nome)
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Antes dela, %s." % " e ".join(faltam), 30, Estilo.CLARO, -1)))
	elif tem_joao:
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Mais %d canteiros. O João leva uns %d dias." % [int(d.canteiros), VilaObras.leva(mundo)], 28, Estilo.CLARO, -1)))
	if not tem_joao:
		_lado.add_child(VilaObras.sem_ele(mundo))
	if mundo.vila.esperando != Empreitada.QUEM: # com ele no portao, o passo e um so: a casa
		var paga := VilaPecas.mancha(VilaPecas.TRIGO, 30, 10)
		paga.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_lado.add_child(paga)
		paga.add_child(VilaPecas.conta(mundo.economia, int(d.preco), d.get("custa", {}), 96 if (d.get("custa", {}) as Dictionary).size() < 4 else 80))
	if tem_joao and t.alcanca(id) and nao != "": # o que falta, em palavras
		_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto(nao, 27, Estilo.CORAL.darkened(0.2), -1)))
	if mundo.vila.esperando == Empreitada.QUEM:
		var casa := VilaPecas.botao("Pôr a casa dele", "casa_joao", Estilo.VERDE, 400, 36)
		casa.name = "Casa"
		casa.custom_minimum_size.y = 104
		casa.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		casa.pressed.connect(caderno.ir.bind(&"construir", {aba = "vila", id = "casa_joao"}))
		_lado.add_child(casa)
	if not tem_joao:
		return
	reviver = VilaPecas.botao("Chamar o João", "machado", Estilo.VERDE, 400, 38)
	reviver.custom_minimum_size.y = 100
	reviver.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	VilaPecas.acender(reviver, nao == "", Estilo.VERDE)
	reviver.pressed.connect(_reviver.bind(id))
	_lado.add_child(reviver)


## Tocou numa obra da fila: a terra se escolhe aqui; a casa mora na pagina da familia.
func _ir_na_obra(s: Dictionary) -> void:
	if s.tipo == &"terra":
		escolher(s.id)
	else:
		caderno.trocar(&"vizinhos", "%s/familia" % s.id)


func _reviver(id: String) -> void:
	var nao := mundo.por_que_nao_chamar(id)
	if not mundo.chamar(id):
		VilaPecas.negar(reviver)
		recado(nao if nao != "" else "Agora não deu. Tente de novo.")
		return
	limpar()
	escolhida = id
	encher()
	escolher(id)
	var p := pedacos[id]
	VilaPecas.pular(p, 1.12)
	Som.tocar("construir")
	VilaChuva.soltar(caderno.voo, ["machado", "picareta", "madeira"], p.get_global_rect().get_center(), 14, 1.0, 58)
	recado("O Mestre João já vai para lá. Quer ajudar? Leve o machado.")


## Um pedaco do mapa, feito de massa: rachado quando seco, com tufos quando vivo, e com o cavalete e o verde chegando quando em obra.
class Pedaco extends Button:
	const SECA := Color("d3b088")
	var area := Rect2i()
	var id := ""
	var _viva := false
	var _alcanca := false
	var _cor := Color.WHITE
	var _feito := -1.0                          ## da obra, de 0 a 1. Negativo: ninguem mexe aqui
	var _escolhida := false
	var _sorte := RandomNumberGenerator.new()

	func montar(qual: String, viva: bool, alcanca: bool, cor: Color, onde: Rect2i, feito := -1.0) -> void:
		id = qual
		_viva = viva
		_alcanca = alcanca
		_cor = cor
		area = onde
		_feito = feito
		focus_mode = Control.FOCUS_NONE
		material = VilaPecas.massa()
		for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			add_theme_stylebox_override(e, StyleBoxEmpty.new())
		Estilo.com_som(self, "escolher")

	func em_obra() -> bool:
		return _feito >= 0.0

	func escolher(sim: bool) -> void:
		_escolhida = sim
		z_index = 1 if sim else 0
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var chao := _cor if _viva else (SECA.lightened(0.12) if em_obra() else (SECA if _alcanca else SECA.darkened(0.1)))
		var s := VilaPecas.caixa(chao, 22, 7, 0)
		s.border_color = chao.darkened(0.2)
		s.shadow_size = 4
		if em_obra():
			s.set_border_width_all(6)
			s.border_color = VilaPecas.OURO
		if _escolhida:
			s.set_border_width_all(7)
			s.border_color = Estilo.CORAL
			s.set_expand_margin_all(3)
		draw_style_box(s, r)
		_sorte.seed = hash(id)
		if not _viva:                           # as rachaduras
			for i in int(size.x * size.y / 6500.0):
				var p := Vector2(_sorte.randf_range(24, size.x - 24), _sorte.randf_range(22, size.y - 24))
				var linha := PackedVector2Array([p])
				var a := _sorte.randf_range(0, TAU)
				for k in 3:
					a += _sorte.randf_range(-0.9, 0.9)
					p = (p + Vector2(cos(a), sin(a)) * _sorte.randf_range(9, 17)).clamp(Vector2(14, 12), size - Vector2(14, 18))
					linha.append(p)
				draw_polyline(linha, chao.darkened(0.24), 3.5, true)
		if _viva:
			_vida()
		elif em_obra():
			_obra()
		elif not _alcanca:                      # ainda longe: o cadeado diz sem texto
			var c := Acervo.figura("cadeado")
			draw_texture_rect(c, Rect2(size * 0.5 - Vector2(28, 30), Vector2(56, 56)), false, Color(1, 1, 1, 0.8))

	## O verde volta em manchas, do tamanho do que ja foi limpo, e o cavalete fica no meio.
	func _obra() -> void:
		for i in 7:
			var p := Vector2(_sorte.randf_range(0.14, 0.86), _sorte.randf_range(0.16, 0.8)) * size
			var raio := minf(size.x, size.y) * 0.3 * clampf(_feito * 1.5 - i * 0.07, 0.0, 1.0)
			raio = minf(raio, minf(minf(p.x, size.x - p.x), minf(p.y, size.y - p.y)) - 9)
			if raio > 3.0:
				draw_circle(p, raio, _cor, true, -1, true)
		var lado := minf(size.x, size.y) * 0.62
		draw_texture_rect(Acervo.figura("obra"), Rect2((size - Vector2.ONE * lado) * 0.5 - Vector2(0, 3), Vector2.ONE * lado), false)

	func _vida() -> void:
		var tufo := _cor.darkened(0.2)
		for i in int(size.x * size.y / 3600.0):
			var p := Vector2(_sorte.randf_range(20, size.x - 20), _sorte.randf_range(18, size.y - 24))
			for x: float in [-5.0, 0.0, 5.0]:
				draw_line(p, p + Vector2(x, -11.0), tufo, 4, true)
		if id == "fazenda":
			var c := Acervo.figura("casa_capivara" if VilaPecas.tem_figura("casa_capivara") else "vila_casa")
			var l := size.y * 0.62
			draw_texture_rect(c, Rect2(size * 0.5 - Vector2.ONE * l * 0.5, Vector2.ONE * l), false)
			return
		var copa := _cor.darkened(0.28)
		for i in 2 + int(size.x / 130.0):       # arvorezinhas
			var p := Vector2(_sorte.randf_range(34, size.x - 34), _sorte.randf_range(44, size.y - 26))
			draw_line(p, p + Vector2(0, -16), VilaPecas.MADEIRA_ESCURA, 8, true)
			draw_circle(p + Vector2(0, -26), 17, copa.darkened(0.12), true, -1, true)
			draw_circle(p + Vector2(-2, -29), 15, copa, true, -1, true)
