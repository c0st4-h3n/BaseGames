class_name VilaPecas
extends RefCounted
## As pecas de massinha das telas da vila: retrato, item com quantidade, preco, cartao, papel, e os pulinhos.
## So monta e mostra. Nenhuma regra.

const TRIGO := Color("fbe6c6")
const MEL := Color("ffe2ae")
const MADEIRA := Color("b67f55")
const MADEIRA_ESCURA := Color("8f5e42")
const PAPEL := Color("fffaf0")
const LILAS := Color("9b6bc2")
const OURO := Color("e9a93a")
const APAGADO := Color("d8c4a4")
const PULO := 0.2                               ## segundos do pulinho de entrar e de sair

static var _massa: ShaderMaterial
static var _redondo: ShaderMaterial
static var _quente := false


# ------------------------------------------------------------------ massa
static func massa() -> ShaderMaterial:
	if _massa == null:
		_massa = ShaderMaterial.new()
		_massa.shader = load("res://interface/vila_massa.gdshader")
		_massa.set_shader_parameter(&"relevo", load("res://arte/massa_normal.png"))
	return _massa


## Caixa de massa com os cantos um pouco diferentes um do outro, como quem enrolou na mao.
static func caixa(cor: Color, raio := 30, fundo := 7, margem := 18) -> StyleBoxFlat:
	var s := Estilo.caixa(cor, raio, fundo, margem)
	s.corner_radius_top_left = int(raio * 1.12)
	s.corner_radius_bottom_right = int(raio * 1.2)
	s.corner_radius_bottom_left = int(raio * 0.92)
	return s


static func painel(cor := Estilo.CREME, margem := 22, raio := 34, fundo := 8) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", caixa(cor, raio, fundo, margem))
	p.material = massa()
	return p


## So a cor, sem borda nem sombra: o fundo de um pedaco da tela.
static func mancha(cor: Color, raio := 24, margem := 12) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", liso(cor, raio, margem))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func liso(cor: Color, raio := 24, margem := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(raio)
	s.corner_detail = 10
	s.set_content_margin_all(margem)
	return s


static func pintar_painel(p: Control, cor: Color, raio := 34, fundo := 8, margem := 22) -> void:
	p.add_theme_stylebox_override(&"panel", caixa(cor, raio, fundo, margem))


## Botao que e um cartao: o conteudo entra por cima, sem pegar toque.
static func cartao(tamanho: Vector2, cor := TRIGO, raio := 26) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS  # arrastar em cima dele rola a lista
	b.custom_minimum_size = tamanho
	pintar_cartao(b, cor, raio)
	return Estilo.com_som(b, "escolher")


static func pintar_cartao(b: Button, cor: Color, raio := 26, borda := Color.TRANSPARENT) -> void:
	for e: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
		var s := caixa(cor.darkened(0.05) if e == &"pressed" else cor, raio, 6 if e != &"pressed" else 2, 10)
		s.border_color = cor.darkened(0.13)
		s.shadow_size = 4
		if borda.a > 0.0:
			s.set_border_width_all(6)
			s.border_color = borda
		b.add_theme_stylebox_override(e, s)


## Botao gordo com figura e palavra.
static func botao(texto: String, figura := "", cor := Estilo.CREME, largura := 0, letra := 30) -> Button:
	var b := Estilo.botao("", cor, largura)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	var l := HBoxContainer.new()
	l.name = "L"
	l.alignment = BoxContainer.ALIGNMENT_CENTER
	l.add_theme_constant_override(&"separation", 10)
	cheio(l, Vector4(14, 2, 14, 10))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(l)
	if figura != "":
		var i := Estilo.icone(figura, 56)
		i.name = "I"
		i.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(i)
	var t := Estilo.rotulo(texto, letra, Estilo.TINTA if cor.get_luminance() > 0.6 else Color.WHITE)
	t.name = "T"
	t.visible = texto != ""
	l.add_child(t)
	l.minimum_size_changed.connect(func() -> void: b.custom_minimum_size.x = maxf(maxi(largura, Estilo.TOQUE), l.get_combined_minimum_size().x + 28.0))
	return b


static func dizer(b: Button, texto: String) -> void:
	var t := b.get_node(^"L/T") as Label
	t.text = texto
	t.visible = texto != ""


## Liga ou apaga sem desligar o toque: quem toca no apagado ouve por que nao da.
static func acender(b: Button, sim: bool, cor: Color) -> void:
	Estilo.pintar(b, cor if sim else APAGADO)
	var t := b.get_node_or_null(^"L/T") as Label
	if t != null:
		t.add_theme_color_override(&"font_color", Color.WHITE if sim and cor.get_luminance() <= 0.6 else (Estilo.TINTA if sim else Estilo.CLARO))
	b.set_meta(&"aceso", sim)


static func redondo(figura: String, cor: Color, lado := 96.0, dentro := 0.5) -> Button:
	var b := Estilo.com_som(Estilo.redondo(cor, lado))
	var i := Estilo.icone(figura, lado * dentro)
	b.add_child(i)
	i.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	i.offset_top -= 4
	i.offset_bottom -= 4
	return b


# ------------------------------------------------------------------ lugar
static func cheio(c: Control, m := Vector4.ZERO) -> Control:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.offset_left = m.x
	c.offset_top = m.y
	c.offset_right = -m.z
	c.offset_bottom = -m.w
	return c


static func linha(junto := 12, alinha := BoxContainer.ALIGNMENT_BEGIN) -> HBoxContainer:
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", junto)
	l.alignment = alinha
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func coluna(junto := 8, alinha := BoxContainer.ALIGNMENT_BEGIN) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", junto)
	v.alignment = alinha
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return v


static func esticar(c: Control) -> Control:
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c


## Lista que rola com o dedo, sem barra.
static func rolagem(dentro: Control, em_pe := true) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED if em_pe else ScrollContainer.SCROLL_MODE_SHOW_NEVER
	s.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER if em_pe else ScrollContainer.SCROLL_MODE_DISABLED
	s.scroll_deadzone = 14
	esticar(s)
	dentro.mouse_filter = Control.MOUSE_FILTER_PASS
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(dentro)
	return s


static func grade(colunas: int, junto := 12) -> GridContainer:
	var g := GridContainer.new()
	g.columns = colunas
	g.add_theme_constant_override(&"h_separation", junto)
	g.add_theme_constant_override(&"v_separation", junto)
	return g


static func esvaziar(c: Node) -> void:
	for f in c.get_children():
		c.remove_child(f)
		f.queue_free()


static func texto(t: String, letra := 28, cor := Estilo.TINTA, largura := 0.0) -> Label:
	var l := Estilo.rotulo(t, letra, cor)
	if largura != 0.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = maxf(largura, 0.0)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_theme_constant_override(&"line_spacing", -6)
	return l


static func ao_meio(l: Label) -> Label:
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


# ------------------------------------------------------------------ figuras
## Tudo que as telas da vila mostram fica na mao antes do primeiro toque: nada de ler arquivo no meio do jogo.
static func aquecer(ajustes: Ajustes) -> void:
	if _quente:
		return
	_quente = true
	massa()
	for id: String in ["coracao", "coracao_vazio", "gosta", "careta", "pergunta", "presente", "tchau", "prazo", "prato", "seta", "virar", "fechar", "loja", "feira",
			"encomenda", "festa", "casa", "conversa", "hoje", "vizinhos", "carta", "terras", "ano", "album", "seca"]:
		Acervo.figura("vila_" + id)
	for id: String in ["machado", "picareta", "obra", "familia"]:
		Acervo.figura(id)
	for m in ajustes.moradores:
		Acervo.figura(m.id)
	for e: String in Ajustes.familias():
		for i in (Ajustes.familias()[e].parentes as Array).size():
			Acervo.figura("%s_%d" % [e, i + 1])
	for id in ajustes.itens():
		Acervo.figura(id)


static func tem_figura(id: String) -> bool:
	Acervo.figura(id)
	return not Acervo.faltaram.has("figura:" + id)


## O rosto de um vizinho num botao de massa da cor dele. Sem foto, a primeira letra do nome.
static func retrato(m: Morador, lado: float, escondido := false) -> Control:
	return _rosto(m.id, m.chama, Color(m.cor), lado, escondido)


## O rosto de um parente: {nome, cor}. `i` conta de 0, na ordem em que chegam.
static func retrato_parente(especie: String, i: int, lado: float) -> Control:
	var p: Dictionary = Ajustes.familias()[especie].parentes[i]
	var foto := "%s_%d" % [especie, i + 1]
	return _rosto(foto if tem_figura(foto) else especie, p.nome, Color(p.cor), lado, false)


static func _rosto(foto: String, nome: String, tom: Color, lado: float, escondido: bool) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(lado, lado)
	c.size = c.custom_minimum_size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var f := Panel.new()
	var cor := tom.lerp(Estilo.CREME, 0.55) if not escondido else APAGADO
	var s := Estilo.bola(cor)
	s.border_width_bottom = int(maxf(3.0, lado * 0.05))
	s.border_color = cor.darkened(0.18)
	f.add_theme_stylebox_override(&"panel", s)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(cheio(f))
	if escondido:
		c.add_child(cheio(Estilo.icone("vila_pergunta", lado * 0.6), Vector4.ONE * lado * 0.18))
	elif tem_figura(foto):
		var i := Estilo.icone(foto, lado)
		if _redondo == null:
			_redondo = ShaderMaterial.new()
			_redondo.shader = load("res://interface/vila_retrato.gdshader")
		i.material = _redondo
		c.add_child(cheio(i, Vector4(0, 0, 0, lado * 0.045)))
	else:
		var l := ao_meio(Estilo.rotulo(nome.get_slice(" ", nome.get_slice_count(" ") - 1).left(1), int(lado * 0.5), tom.darkened(0.35)))
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		c.add_child(cheio(l))
	return c


## A figura de um item com quantos no canto. `n` vazio nao mostra.
static func item(id: String, lado: float, n := "", cor := Estilo.TINTA) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(lado, lado)
	c.size = c.custom_minimum_size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var i := Estilo.icone(id, lado)
	i.name = "I"
	c.add_child(cheio(i))
	if n != "":
		c.add_child(ficha(n, clampi(int(lado * 0.3), 24, 34), cor))
	return c


## Um numero num botaozinho de massa, no canto de baixo do pai.
static func ficha(t: String, letra := 26, cor := Estilo.TINTA, fundo := PAPEL) -> PanelContainer:
	var p := PanelContainer.new()
	p.name = "N"
	var s := StyleBoxFlat.new()
	s.bg_color = fundo
	s.set_corner_radius_all(letra)
	s.corner_detail = 8
	s.content_margin_left = letra * 0.36
	s.content_margin_right = letra * 0.36
	s.shadow_color = Color(0.29, 0.2, 0.15, 0.3)
	s.shadow_size = 3
	p.add_theme_stylebox_override(&"panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := ao_meio(Estilo.rotulo(t, letra, cor))
	l.name = "T"
	l.add_theme_constant_override(&"line_spacing", 0)
	l.custom_minimum_size = Vector2(letra * 0.7, letra * 1.25)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	p.add_child(l)
	p.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	p.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	p.offset_right = 4
	p.offset_bottom = 4
	return p


## Moedas e coisas, lado a lado. O que falta fica vermelho e diz quanto a pessoa tem.
static func preco(e: Economia, moedas: int, itens: Dictionary, lado := 44.0, cobra := true) -> HBoxContainer:
	var l := linha(8, BoxContainer.ALIGNMENT_CENTER)
	if moedas > 0:
		l.add_child(Estilo.icone("moeda", lado))
		l.add_child(Estilo.rotulo(FazendaFolha.milhar(moedas), int(lado * 0.68), Estilo.TINTA if not cobra or e.moedas >= moedas else Estilo.CORAL.darkened(0.12)))
	for id: String in itens:
		var tem := e.total(id)
		var n := int(itens[id])
		l.add_child(Estilo.icone(id, lado))
		l.add_child(Estilo.rotulo(str(n) if not cobra or tem >= n else "%d/%d" % [tem, n], int(lado * 0.68), Estilo.TINTA if not cobra or tem >= n else Estilo.CORAL.darkened(0.12)))
	return l


## A mesma conta em fichas: figura grande em cima, o numero embaixo. O que falta fica vermelho, com quanto a pessoa tem.
static func conta(e: Economia, moedas: int, itens: Dictionary, lado := 92.0) -> HBoxContainer:
	var tudo := {"moeda": moedas} if moedas > 0 else {}
	tudo.merge(itens)
	var l := linha(8 if tudo.size() < 5 else 5, BoxContainer.ALIGNMENT_CENTER)
	for id: String in tudo:
		var n := int(tudo[id])
		var tem := e.moedas if id == "moeda" else e.total(id)
		var f := PanelContainer.new()
		var s := liso(PAPEL if tem >= n else Color("ffdccf"), 22, 4)
		s.content_margin_bottom = 2
		f.add_theme_stylebox_override(&"panel", s)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.custom_minimum_size.x = lado
		var c := coluna(-8, BoxContainer.ALIGNMENT_CENTER)
		f.add_child(c)
		var i := Estilo.icone(id, lado * 0.66)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(i)
		var falta := id != "moeda" and tem < n  # moeda ja aparece no alto da tela, e "4/10500" nao cabe
		c.add_child(ao_meio(Estilo.rotulo("%d/%d" % [tem, n] if falta else FazendaFolha.milhar(n), 28, Estilo.TINTA if tem >= n else Estilo.CORAL.darkened(0.2))))
		l.add_child(f)
	return l


## Quanto ja foi feito, de 0 a 1, numa barra de massa.
static func barra(parte: float, alto := 40.0, cor := Estilo.VERDE) -> Control:
	var b := Barra.new()
	b.parte = clampf(parte, 0.0, 1.0)
	b.cor = cor
	b.custom_minimum_size.y = alto
	return b


## Um lugar que ainda nao tem ninguem: a beirada tracejada de um retrato.
static func vaga(lado: float, figura := "mais") -> Control:
	var v := Vaga.new()
	v.custom_minimum_size = Vector2(lado, lado)
	v.size = v.custom_minimum_size
	var i := cheio(Estilo.icone(figura, lado * 0.4), Vector4.ONE * lado * 0.3)
	i.modulate.a = 0.5
	v.add_child(i)
	return v


## Para que serve uma coisa que a vila faz: [{id, nome}] do que da para ver em figura.
static func usos(ajustes: Ajustes, item_id: String, maximo := 5) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	match item_id:
		"pao": r.append({id = "mesa", nome = "Mesa da vila"})
		"selo": r.append({id = "vila_encomenda", nome = "Encomenda"})
		"cupom": r.append({id = "vila_loja", nome = "Loja do Nico"})
		"historia": r.append({id = "vila_album", nome = "Álbum"})
		"apito": r.append({id = "farelo", nome = "Ataque"})
		"cancao":
			for x: String in ["granja", "leiteria", "fiacao"]:
				r.append({id = x, nome = ajustes.construcao(x).nome})
		"tinta": r.append({id = "casa_capivara", nome = "Casas"})
	for c in ajustes.construcoes:
		if c.custa.has(item_id):
			r.append({id = c.id, nome = c.nome, nivel = c.nivel, tipo = c.tipo})
	for x in ajustes.roupas:
		if x.custa.has(item_id):
			r.append({id = x.id, nome = x.nome, nivel = x.nivel, tipo = "roupa"})
	for x in ajustes.receitas:
		if x.entra.has(item_id) and not r.any(func(o: Dictionary) -> bool: return o.id == x.sai):
			r.append({id = x.sai, nome = ajustes.itens()[x.sai].nome, nivel = x.nivel, tipo = "receita"})
	for m in ajustes.moradores:
		if m.especie != "" and (Ajustes.familias()[m.especie].casa as Array).any(func(o: Dictionary) -> bool: return (o.custa as Dictionary).has(item_id)):
			r.append({id = "casa_" + m.id, nome = "Casa %s %s" % [m.de, m.chama], tipo = "familia"})
	for t: Dictionary in Ajustes.terras():
		if (t.get("custa", {}) as Dictionary).has(item_id):
			r.append({id = "vila_terras", nome = t.nome, tipo = "terra"})
	# um pouco de cada tipo; em cada um, primeiro o que tem foto. As terras por ultimo
	var fila := func(x: Dictionary) -> int: return 2 if x.get("tipo", "") == "terra" else (0 if tem_figura(x.id) else 1)
	var com: Array[Dictionary] = []
	for vez in 3:
		com.append_array(r.filter(func(x: Dictionary) -> bool: return fila.call(x) == vez))
	var saida: Array[Dictionary] = []
	var tipos := {}
	for volta in 3:
		for x: Dictionary in com:
			var t: String = x.get("tipo", "")
			if saida.size() < maximo and not saida.has(x) and tipos.get(t, 0) <= volta * 2:
				tipos[t] = tipos.get(t, 0) + 1
				saida.append(x)
	return saida


## A figura de um uso: a dele, ou a do tipo quando ainda nao tem foto.
static func figura_do_uso(u: Dictionary) -> String:
	return u.id if tem_figura(u.id) else {"roupa": "linha", "terra": "vila_terras"}.get(u.get("tipo", ""), "construir")


## De onde vem uma roupa ou um enfeite, numa frase: a festa que da, a estacao em que se vende, quem libera e quanto custa.
static func de_onde(mundo: Mundo, x: Resource) -> String:
	var so := ""
	if x is Construcao:
		if x.festa != "":
			var f := Vila._da_tabela(x.festa)
			return "%s: fica com quem derruba o Grandão." % x.nome if f.is_empty() else "%s: prêmio de festa. %s, dia %d, %s." % [x.nome, f.nome, int(f.dia), Calendario.quando(int(f.estacao))]
		if x.estacao >= 0:
			so = "só %s, " % Calendario.quando(x.estacao)
	var precisa: Array[String] = []
	if falta_amizade(mundo, x):
		var m := mundo.ajustes.morador(x.morador)
		precisa.append("amizade %d com %s %s" % [x.nivel, m.de.right(1), m.nome])
	if x.preco > 0:
		precisa.append("%s %s" % [FazendaFolha.milhar(x.preco), "moeda" if x.preco == 1 else "moedas"])
	for id: String in x.custa:
		precisa.append(mundo.quantia(id, int(x.custa[id])))
	return "%s: %s%s." % [x.nome, so, ("por " if so != "" else "precisa de ") + Mundo._e_mais(precisa) if not precisa.is_empty() else "de graça"]


static func falta_amizade(mundo: Mundo, x: Resource) -> bool:
	return x.morador != "" and mundo.vila.nivel(x.morador) < x.nivel


static func prazo(ate: int, hoje: int) -> String:
	match ate - hoje:
		0: return "só até hoje"
		1: return "até amanhã"
	return "até " + Calendario.nome_do_dia(ate)


# ------------------------------------------------------------------ movimento (tela: liso)
static func entrar(c: Control, espera := 0.0, de := 0.86) -> Tween:
	c.show()
	c.pivot_offset_ratio = Vector2(0.5, 0.5)
	c.scale = Vector2.ONE * de
	c.modulate.a = 0.0
	var t := c.create_tween().set_parallel()
	t.tween_property(c, "scale", Vector2.ONE, PULO).from(Vector2.ONE * de).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(espera)
	t.tween_property(c, "modulate:a", 1.0, PULO * 0.5).set_delay(espera)
	return t


static func sair(c: Control, depois: Callable) -> Tween:
	c.pivot_offset_ratio = Vector2(0.5, 0.5)
	var t := c.create_tween()
	t.tween_property(c, "scale", Vector2.ONE * 0.9, PULO * 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(c, "modulate:a", 0.0, PULO * 0.7)
	t.tween_callback(func() -> void:
		c.hide()
		c.scale = Vector2.ONE
		c.modulate.a = 1.0
		if depois.is_valid():
			depois.call())
	return t


static func pular(c: Control, quanto := 1.2) -> Tween:
	c.pivot_offset_ratio = Vector2(0.5, 0.5)
	c.scale = Vector2.ONE * quanto
	var t := c.create_tween()
	t.tween_property(c, "scale", Vector2.ONE, 0.26).from(Vector2.ONE * quanto).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return t


## Nao da: balanca de um lado para o outro.
static func negar(c: Control) -> void:
	Som.tocar("erro", -6.0)
	c.pivot_offset_ratio = Vector2(0.5, 0.5)
	var t := c.create_tween()
	for g: float in [-3.0, 3.0, -2.0, 0.0]:
		t.tween_property(c, "rotation_degrees", g, 0.055)


## Figuras voando de um lugar para outro da tela, uma atras da outra. `chegou` roda quando a primeira encosta.
static func voar(pai: Control, id: String, de: Vector2, para: Vector2, n := 1, lado := 84.0, chegou := Callable()) -> void:
	for i in clampi(n, 1, 6):
		var f := Estilo.icone(id, lado)
		f.size = Vector2(lado, lado)
		f.z_index = 20
		pai.add_child(f)
		var o := pai.get_global_transform().affine_inverse()
		var a := o * de - f.size * 0.5 + Vector2(randf_range(-22, 22), randf_range(-14, 14)) * mini(i, 1)
		var b := o * para - f.size * 0.5
		var alto := minf(a.y, b.y) - 130.0
		f.position = a
		f.pivot_offset = f.size * 0.5
		var t := f.create_tween()
		t.tween_interval(i * 0.07)
		t.tween_method(func(k: float) -> void:
			f.position = a.lerp(Vector2((a.x + b.x) * 0.5, alto), k).lerp(Vector2((a.x + b.x) * 0.5, alto).lerp(b, k), k)
			f.scale = Vector2.ONE * (1.0 + 0.35 * sin(k * PI)) * lerpf(1.0, 0.6, k), 0.0, 1.0, 0.5).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
		if i == 0 and chegou.is_valid():
			t.tween_callback(chegou)
		t.tween_callback(f.queue_free)


class Barra extends Control:
	var parte := 0.0
	var cor := Estilo.VERDE

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var raio := int(size.y * 0.5)
		draw_style_box(Estilo.caixa(PAPEL.darkened(0.04), raio, 0, 0), Rect2(Vector2.ZERO, size))
		if parte > 0.0:
			draw_style_box(Estilo.caixa(cor, raio - 5, 4, 0), Rect2(5, 5, maxf(size.y - 6.0, (size.x - 10.0) * parte), size.y - 10.0))


class Vaga extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var r := size.x * 0.5
		draw_circle(size * 0.5, r - 2.0, Color(APAGADO, 0.28), true, -1, true)
		for i in 14:
			var a := TAU * i / 14.0
			draw_arc(size * 0.5, r - 4.0, a, a + TAU / 14.0 * 0.58, 6, APAGADO.darkened(0.12), 5.0, true)
