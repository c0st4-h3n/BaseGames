class_name VilaPagAlbum
extends VilaPagina
## O album de figurinhas: seis paginas, cada uma com a vaga em branco do que ainda falta.

const PAGINAS := [[&"plantas", "Plantas", "abobora"], [&"receitas", "Receitas", "forno"], [&"vizinhos", "Vizinhos", "vila_vizinhos"],
	[&"festas", "Festas", "vila_festa"], [&"historias", "Casos", "livro"], [&"segredos", "Segredos", "estrela"]]

var pagina := &"plantas"
var medalhas: Dictionary[StringName, Button] = {}
var figurinhas: Array[Control] = []


func abrir_em(id: String) -> void:
	pagina = StringName(id)


func limpar() -> void:
	super()
	medalhas.clear()
	figurinhas.clear()


func encher() -> void:
	figurinhas.clear()
	medalhas.clear()
	var anda := mundo.vila.progresso()
	for x: Array in PAGINAS:
		var p: Array = anda[String(x[0])]
		var ligada: bool = x[0] == pagina
		var b := VilaPecas.cartao(Vector2(150, 96), VilaPecas.MEL if ligada else VilaPecas.TRIGO, 26)
		if ligada:
			VilaPecas.pintar_cartao(b, VilaPecas.MEL, 26, Estilo.CORAL)
		var l := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(l, Vector4(8, 4, 8, 10)))
		l.add_child(Estilo.icone("confirmar" if p[0] >= p[1] else x[2], 52))
		var v := VilaPecas.coluna(-10, BoxContainer.ALIGNMENT_CENTER)
		l.add_child(v)
		v.add_child(Estilo.rotulo(x[1], 23))
		v.add_child(Estilo.rotulo("%d/%d" % [p[0], p[1]], 23, Estilo.CLARO))
		b.pressed.connect(func() -> void:
			pagina = x[0]
			caderno.reencher())
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cabeca.add_child(b)
		medalhas[x[0]] = b
	var g := VilaPecas.grade(6, 12)
	add_child(VilaPecas.cheio(VilaPecas.rolagem(g)))
	var a := mundo.vila.album
	match pagina:
		&"plantas":
			for c in mundo.ajustes.cultivos:
				_cola(g, c.id, mundo.ajustes.itens()[c.id].nome, a.plantas.has(c.id), "Nasce %s." % _na(c.estacao))
		&"receitas":
			for i in mundo.ajustes.derivados:
				if i.grupo in ["criacao", "feito"]:
					_cola(g, i.id, i.nome, a.receitas.has(i.id), "Ainda falta provar: %s." % i.nome)
		&"vizinhos":
			for m in mundo.ajustes.moradores:
				var tem: bool = a.vizinhos.has(m.id)
				_cola(g, "", m.chama, tem, "Esse ainda não chegou.", VilaPecas.retrato(m, 128, not tem), caderno.trocar.bind(&"vizinhos", m.id))
		&"festas":
			g.columns = 4
			for f: Dictionary in Ajustes.calendario().festas:
				var n := int(a.festas.get(f.id, 0))
				_cola(g, f.premio.construcao if VilaPecas.tem_figura(f.premio.construcao) else "vila_festa", f.nome + (" × %d" % n if n > 1 else ""), n > 0, "%s: dia %d, %s." % [f.nome, int(f.dia), _na(int(f.estacao))])
		&"historias":
			for i in Vila.HISTORIAS:
				_caso(g, "historias", i, a.historias > i, "livro", "O Vô Tomé conta outro caso com o livro que ele faz.")
		&"segredos":
			g.columns = 4
			for i in Vila.HISTORIAS / Vila.POR_SEGREDO:
				_caso(g, "segredos", i, a.segredos > i, "estrela", "A cada %d casos, um segredo." % Vila.POR_SEGREDO)


static func _na(estacao: int) -> String:
	return ["na primavera", "no verão", "no outono", "no inverno"][clampi(estacao, 0, 3)]


## Uma figurinha colada, ou a vaga pontilhada com a sombra do que falta.
func _cola(g: Control, figura: String, nome: String, tem: bool, dica: String, pronta: Control = null, faz := Callable()) -> void:
	var b := Figurinha.new()
	b.montar(tem)
	var v := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(v, Vector4(10, 12, 10, 12)))
	var i := pronta if pronta != null else Estilo.icone(figura, 116)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if not tem and pronta == null:
		i.modulate = Color(0.45, 0.33, 0.24, 0.22)  # so a sombra
	v.add_child(i)
	var t := VilaPecas.ao_meio(Estilo.rotulo(nome if tem else "?", 23, Estilo.TINTA if tem else Estilo.CLARO))
	t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(t)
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
		custom_minimum_size = Vector2(150, 178)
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
