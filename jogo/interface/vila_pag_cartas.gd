class_name VilaPagCartas
extends VilaPagina
## As cartas da vizinhanca, da mais nova para a mais velha. O envelope fechado balanca; um toque abre e o brinde vai para a mochila.

var envelopes: Dictionary[int, Button] = {}     ## indice em vila.cartas -> botao


static func quem(de_mundo: Mundo, de: String) -> String:
	var m := de_mundo.ajustes.morador(de)
	return m.chama if m != null else "gente da cidade"


func limpar() -> void:
	super()
	envelopes.clear()


func encher() -> void:
	envelopes.clear()
	var vila := mundo.vila
	titulo("Cartas", "Toque num envelope para abrir" if vila.cartas.any(func(c: Dictionary) -> bool: return not c.lida) else "Todas lidas. Dá para reler quando quiser.")
	if vila.cartas.is_empty():
		var v := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
		add_child(VilaPecas.cheio(v))
		var i := Estilo.icone("vila_carta", 190)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(i)
		v.add_child(VilaPecas.ao_meio(Estilo.rotulo("A caixa de correio está vazia.", 32, Estilo.CLARO)))
		return
	var g := HFlowContainer.new()
	g.add_theme_constant_override(&"h_separation", 18)
	g.add_theme_constant_override(&"v_separation", 16)
	var m := MarginContainer.new()
	m.add_theme_constant_override(&"margin_top", 10)
	m.add_child(g)
	g.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(VilaPecas.cheio(VilaPecas.rolagem(m)))
	var ordem := range(vila.cartas.size() - 1, -1, -1)
	for i: int in ordem.filter(func(k: int) -> bool: return not vila.cartas[k].lida) + ordem.filter(func(k: int) -> bool: return vila.cartas[k].lida):
		var c: Dictionary = vila.cartas[i]
		var b := Envelope.new()
		b.lida = c.lida
		b.montar(mundo.ajustes.morador(c.de), quem(mundo, c.de), c.dia)
		b.pressed.connect(abrir_carta.bind(i))
		g.add_child(b)
		envelopes[i] = b


func abrir_carta(i: int) -> void:
	if i >= mundo.vila.cartas.size():
		return
	var de := envelopes[i].get_global_rect().get_center() if envelopes.has(i) else size * 0.5
	var nova: bool = not mundo.vila.cartas[i].lida
	var r := mundo.vila.abrir_carta(i)
	if r.is_empty():
		return
	if not nova:                                # a que se abre pela primeira vez ja faz barulho no jogo
		Som.tocar("carta")
	var m := mundo.ajustes.morador(r.de)
	var f := VilaLeitura.new()
	f.montar_carta(r, m.chama if m != null else "Gente da cidade", m, mundo.ajustes, r.brinde)
	var guarda := func() -> void:
		VilaPecas.esvaziar(caderno.voo)
		if not (r.brinde as Dictionary).is_empty():
			Som.tocar("pegar")
			for x: String in r.brinde:
				VilaPecas.voar(caderno.voo, x, caderno.size * Vector2(0.35, 0.8), Vector2(caderno.size.x * 0.5, caderno.size.y + 60), r.brinde[x], 110)
		caderno.trocar(&"cartas")
	f.pronto.connect(guarda)
	var veu := caderno.por_cima(f)
	# a folha sai de dentro do envelope
	f.pivot_offset_ratio = Vector2(0.5, 0.5)
	var t := f.create_tween().set_parallel()
	t.tween_property(f, "scale", Vector2.ONE, 0.28).from(Vector2(0.25, 0.12)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_property(f, "position:y", f.position.y, 0.28).from(de.y - veu.global_position.y - f.size.y * 0.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## O envelope de massa: fechado com o selo do rosto de quem mandou, ou aberto com a pontinha da folha.
class Envelope extends Button:
	const LADO := Vector2(280, 186)
	var lida := false
	var _bate := 0

	func montar(m: Morador, nome: String, dia: int) -> void:
		focus_mode = Control.FOCUS_NONE
		mouse_filter = Control.MOUSE_FILTER_PASS
		custom_minimum_size = LADO
		material = VilaPecas.massa()
		for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			add_theme_stylebox_override(e, StyleBoxEmpty.new())
		var r: Control = VilaPecas.retrato(m, 92) if m != null else Estilo.icone("vila_encomenda", 86)
		r.position = Vector2(94, 38 if not lida else 46)
		add_child(r)
		var l := VilaPecas.ao_meio(Estilo.rotulo(nome.left(1).to_upper() + nome.substr(1), 26))
		l.position = Vector2(0, 134)
		l.size = Vector2(LADO.x, 34)
		add_child(l)
		if not lida:
			var n := VilaPecas.ficha("nova", 24, Color.WHITE, Estilo.CORAL)
			add_child(n)
			n.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
			n.position += Vector2(-6, 2)
			pivot_offset = LADO * 0.5
			Compasso.bateu.connect(_bateu)
		Estilo.com_som(self, "escolher")

	func _bateu(_n: int) -> void:
		_bate = (_bate + 1) % 30
		rotation_degrees = [0.0, -2.0, 2.0, -1.5, 1.0][_bate] if _bate < 5 else 0.0

	func _draw() -> void:
		var cor := Color("fff3da") if not lida else Color("f6ebd6")
		var aba := cor.darkened(0.1)
		var meio := LADO.x * 0.5
		if lida:                                # a aba levantada e a folha saindo de dentro
			_aba(Vector2(16, 60), Vector2(meio, -2), aba)
			draw_style_box(Estilo.caixa(VilaPecas.PAPEL, 10, 3, 0), Rect2(30, 18, LADO.x - 60, 110))
			for i in 2:
				draw_line(Vector2(52, 32 + i * 13), Vector2(LADO.x - 52 - i * 40, 32 + i * 13), VilaPecas.APAGADO, 4, true)
		var s := VilaPecas.caixa(cor, 24, 7, 0)
		s.border_color = VilaPecas.APAGADO
		s.set_border_width_all(3)
		s.border_width_bottom = 8
		var r := Rect2(4, 44 if lida else 8, LADO.x - 8, LADO.y - (52 if lida else 16))
		draw_style_box(s, r)
		if not lida:
			_aba(Vector2(12, 14), Vector2(meio, 108), aba)
		for x: float in [0.0, 1.0]:             # as dobras de baixo
			draw_line(Vector2(lerpf(22, LADO.x - 22, x), LADO.y - 22), Vector2(lerpf(meio - 46, meio + 46, x), 112), aba, 4, true)

	## O triangulo de fechar, com a ponta redonda.
	func _aba(canto: Vector2, ponta: Vector2, cor: Color) -> void:
		var p := PackedVector2Array([canto])
		var outro := Vector2(LADO.x - canto.x, canto.y)
		for i in 9:
			p.append(canto.lerp(ponta, 0.88).bezier_interpolate(ponta, ponta, outro.lerp(ponta, 0.88), i / 8.0))
		p.append(outro)
		draw_colored_polygon(p, cor)
