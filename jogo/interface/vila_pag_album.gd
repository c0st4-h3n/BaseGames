class_name VilaPagAlbum
extends VilaPagina
## O album de figurinhas: oito paginas, cada uma com a vaga em branco do que ainda falta.

const NA_HORA := 18                             ## figurinhas no primeiro quadro: a tela cheia
const POR_QUADRO := 4
const LARGURA := 1096.0                         ## a folha no celular de recorte dos dois lados: os nomes tem de caber nela
const PAGINAS := [[&"plantas", "Plantas", "abobora"], [&"receitas", "Receitas", "forno"], [&"roupas", "Roupas", "vestir"], [&"enfeites", "Enfeites", "vaso_girassol"],
	[&"vizinhos", "Vizinhos", "vila_vizinhos"], [&"festas", "Festas", "vila_festa"], [&"historias", "Casos", "livro"], [&"segredos", "Segredos", "estrela"]]

var pagina := &"plantas"
var medalhas: Dictionary[StringName, Button] = {}
var figurinhas: Array[Control] = []
var _fila: Array[Callable] = []                 ## as figurinhas que faltam montar: pagina grande chega aos poucos, sem engasgo


func abrir_em(id: String) -> void:
	pagina = StringName(id)


func limpar() -> void:
	super()
	_fila.clear()
	medalhas.clear()
	figurinhas.clear()


func encher() -> void:
	figurinhas.clear()
	medalhas.clear()
	_fila.clear()
	var anda := mundo.vila.progresso()
	var fita := VilaPecas.linha(8)
	fita.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cabeca.add_child(fita)
	for x: Array in PAGINAS:
		var p: Array = anda[String(x[0])]
		var ligada: bool = x[0] == pagina
		var b := VilaPecas.cartao(Vector2(110, 96), VilaPecas.MEL if ligada else VilaPecas.TRIGO, 26)
		if ligada:
			VilaPecas.pintar_cartao(b, VilaPecas.MEL, 26, Estilo.CORAL)
		var v := VilaPecas.coluna(-8, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(v, Vector4(2, 4, 2, 10)))
		var l := VilaPecas.linha(3, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(l)
		l.add_child(Estilo.icone("confirmar" if p[0] >= p[1] else x[2], 42))
		l.add_child(Estilo.rotulo("%d/%d" % [p[0], p[1]], 24, Estilo.CLARO))
		v.add_child(VilaPecas.ao_meio(Estilo.rotulo(x[1], 24)))
		b.pressed.connect(func() -> void:
			pagina = x[0]
			caderno.reencher())
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fita.add_child(b)
		medalhas[x[0]] = b
	var g := VilaPecas.grade(6, 12)
	add_child(VilaPecas.cheio(VilaPecas.rolagem(g)))
	var a := mundo.vila.album
	match pagina:
		&"plantas":
			for c in mundo.ajustes.cultivos:
				_cola(g, c.id, mundo.ajustes.itens()[c.id].nome, a.plantas.has(c.id), "Nasce %s." % Calendario.quando(c.estacao))
		&"receitas":
			for i in mundo.ajustes.derivados:
				if i.grupo in ["criacao", "feito"]:
					_cola(g, i.id, i.nome, a.receitas.has(i.id), "Ainda falta provar: %s." % i.nome)
		&"roupas":
			for parte in Aparencia.PARTES:      # chapeu com chapeu, bota com bota
				for x in mundo.ajustes.roupas:
					if x.parte == parte:
						_fila.append(_cola.bind(g, x.id, x.nome, a.roupas.has(x.id), VilaPecas.de_onde(mundo, x), null, Callable(), x))
		&"enfeites":
			for x in mundo.ajustes.construcoes:
				if x.tipo == "enfeite":
					_fila.append(_cola.bind(g, x.id, x.nome, a.enfeites.has(x.id), VilaPecas.de_onde(mundo, x), null, Callable(), x))
		&"vizinhos":
			g.columns = 8                       # os dezesseis de uma vez
			g.add_theme_constant_override(&"h_separation", 6)
			for m in mundo.ajustes.moradores:
				var tem: bool = a.vizinhos.has(m.id)
				_cola(g, "", m.chama, tem, "Esse ainda não chegou.", VilaPecas.retrato(m, 120, not tem), caderno.trocar.bind(&"vizinhos", m.id))
		&"festas":
			g.columns = 4
			for f: Dictionary in Ajustes.calendario().festas:
				var n := int(a.festas.get(f.id, 0))
				_cola(g, f.premio.construcao if VilaPecas.tem_figura(f.premio.construcao) else "vila_festa", f.nome + (" × %d" % n if n > 1 else ""), n > 0, "%s: dia %d, %s." % [f.nome, int(f.dia), Calendario.quando(int(f.estacao))])
		&"historias":
			for i in Vila.HISTORIAS:
				_caso(g, "historias", i, a.historias > i, "livro", "O Vô Tomé conta outro caso com o livro que ele faz.")
		&"segredos":
			g.columns = 4
			for i in Vila.HISTORIAS / Vila.POR_SEGREDO:
				_caso(g, "segredos", i, a.segredos > i, "estrela", "A cada %d casos, um segredo." % Vila.POR_SEGREDO)
	_montar(NA_HORA)


func _process(_delta: float) -> void:
	_montar(POR_QUADRO)


## Cola mais algumas da fila. Sem numero, todas.
func _montar(n := 9999) -> void:
	for i in mini(n, _fila.size()):
		_fila.pop_front().call()
	set_process(not _fila.is_empty())


## O mesmo num relance, embaixo da sombra: o que segura primeiro.
func _origem(x: Resource) -> Control:
	var l := VilaPecas.linha(3, BoxContainer.ALIGNMENT_CENTER)
	l.custom_minimum_size.y = 36
	if x is Construcao and x.festa != "":
		var grandao: bool = x.festa == "grandao"
		l.add_child(Estilo.icone("grandao" if grandao else "vila_festa", 34))
		l.add_child(Estilo.rotulo("vencer" if grandao else "festa", 24, Estilo.CLARO))
	elif x is Construcao and not mundo.da_epoca(x):
		l.add_child(Estilo.icone("vila_ano", 32))
		l.add_child(Estilo.rotulo(Calendario.quando(x.estacao), 24, Estilo.CLARO))
	elif VilaPecas.falta_amizade(mundo, x):
		l.add_child(VilaPecas.retrato(mundo.ajustes.morador(x.morador), 36, not mundo.vila.chegou(x.morador)))
		l.add_child(Estilo.icone("amado", 26))
		l.add_child(Estilo.rotulo(str(x.nivel), 24, Estilo.CLARO))
	else:
		l.add_child(Estilo.icone("moeda", 28))
		l.add_child(Estilo.rotulo(FazendaFolha.milhar(x.preco), 24, Estilo.CLARO))
	return l


## Uma figurinha colada, ou a vaga pontilhada com a sombra do que falta.
func _cola(g: Control, figura: String, nome: String, tem: bool, dica: String, pronta: Control = null, faz := Callable(), de: Resource = null) -> void:
	var b := Figurinha.new()
	b.montar(tem)
	var v := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	var beira := 10.0 if pronta == null else 6.0
	b.add_child(VilaPecas.cheio(v, Vector4(beira, 12, beira, 12)))
	var i := pronta if pronta != null else Estilo.icone(figura, 116)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if not tem and pronta == null:
		i.modulate = Color(0.45, 0.33, 0.24, 0.22)  # so a sombra
	v.add_child(i)
	if de != null and not tem:
		v.add_child(_origem(de))
	else:
		var t := VilaPecas.ao_meio(Estilo.rotulo(nome if tem else "?", 25, Estilo.TINTA if tem else Estilo.CLARO))
		t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		v.add_child(t)
		if pronta != null:                      # o nome ganha sempre duas linhas: os rostos ficam alinhados
			b.custom_minimum_size.y = 210
			t.custom_minimum_size.y = 62
			t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			ConstruirLoja._duas_linhas(t, LARGURA / (g as GridContainer).columns - 20.0, [25, 24])
		if tem and pronta == null and ConstruirLoja._duas_linhas(t, LARGURA / (g as GridContainer).columns - 30.0, [25, 24]): # a figura cede o lugar das outras linhas
			i.custom_minimum_size = Vector2.ONE * (94.0 if t.text.count("\n") == 1 else 72.0)
	b.pressed.connect(faz if tem and faz.is_valid() else recado.bind(nome + "." if tem else dica))
	g.add_child(b)
	figurinhas.append(b)


func _caso(g: Control, parte: String, i: int, tem: bool, figura: String, dica: String) -> void:
	var c := Falas.caso(parte, i)
	_cola(g, figura, c.titulo, tem, dica, null, _reler.bind(c))


func _reler(c: Dictionary) -> void:
	var leitura := VilaLeitura.new()
	leitura.montar_livro([[c.titulo, c.texto]], "jabuti", mundo.ajustes)
	var fecha := func() -> void: VilaPecas.esvaziar(caderno.voo)
	leitura.pronto.connect(fecha)
	Som.tocar("carta")
	caderno.por_cima(leitura, fecha)


class Figurinha extends Button:
	var _tem := false

	func montar(tem: bool) -> void:
		_tem = tem
		focus_mode = Control.FOCUS_NONE
		mouse_filter = Control.MOUSE_FILTER_PASS
		custom_minimum_size = Vector2(130, 186)
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			add_theme_stylebox_override(e, StyleBoxEmpty.new())
		Estilo.com_som(self, "escolher")

	func _draw() -> void:
		if _tem:                                # figurinha: borda branca recortada
			var s := Estilo.caixa(VilaPecas.TRIGO, 22, 7, 0)
			s.set_border_width_all(7)
			s.border_color = Color.WHITE
			draw_style_box(s, Rect2(Vector2(3, 2), size - Vector2(6, 10)))
			return
		var r := Rect2(Vector2(5, 4), size - Vector2(10, 14))
		draw_style_box(VilaPecas.liso(Estilo.CREME.darkened(0.05), 22), r)
		for lado: Array in [[r.position + Vector2(20, 0), r.position + Vector2(r.size.x - 20, 0)], [r.position + Vector2(20, r.size.y), r.end - Vector2(20, 0)],
				[r.position + Vector2(0, 20), r.position + Vector2(0, r.size.y - 20)], [r.position + Vector2(r.size.x, 20), r.end - Vector2(0, 20)]]:
			draw_dashed_line(lado[0], lado[1], Estilo.BORDA, 4, 12)
