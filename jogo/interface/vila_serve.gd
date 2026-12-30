class_name VilaServe
extends Control
## Para que serve uma coisa que a vila faz: quem fez, uma frase e as figuras do que da para fazer com ela.

signal pronto


func montar(mundo: Mundo, item: String) -> void:
	var i: Item = mundo.ajustes.itens()[item]
	var m := mundo.ajustes.morador(i.de)
	custom_minimum_size = Vector2(940, 0)
	var p := VilaPecas.painel(Estilo.CREME, 34, 46, 11)
	add_child(VilaPecas.cheio(p))
	p.minimum_size_changed.connect(func() -> void: custom_minimum_size.y = p.get_combined_minimum_size().y)
	var v := VilaPecas.coluna(16, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(v)
	var l := VilaPecas.linha(26)
	v.add_child(l)
	var f := Control.new()
	f.custom_minimum_size = Vector2(210, 180)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(f)
	var g := Estilo.icone(item, 180)
	g.size = Vector2(180, 180)
	f.add_child(g)
	if m != null:
		var r := VilaPecas.retrato(m, 92)
		r.position = Vector2(118, 92)
		f.add_child(r)
	var d := VilaPecas.coluna(2, BoxContainer.ALIGNMENT_CENTER)
	d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(d)
	d.add_child(Estilo.rotulo(i.nome, 42))
	var para := i.para
	if para == "" and m != null and m.especie != "":
		para = "Sai todo dia da %s." % mundo.ajustes.construcao(Ajustes.familias()[m.especie].trabalho).nome
	d.add_child(VilaPecas.texto(para, 30, Estilo.CLARO, 500))
	var usos := VilaPecas.usos(mundo.ajustes, item)
	var h := VilaPecas.linha(8, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(h)
	for u in usos:
		var c := VilaPecas.mancha(VilaPecas.TRIGO, 24, 8)
		h.add_child(c)
		var k := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		k.custom_minimum_size = Vector2(150, 132)
		c.add_child(k)
		var x := Estilo.icone(VilaPecas.figura_do_uso(u), 86)
		x.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		k.add_child(x)
		var t := VilaPecas.ao_meio(VilaPecas.texto(u.nome, 24, Estilo.TINTA, 150))
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		t.custom_minimum_size.y = 62
		t.max_lines_visible = 2
		t.add_theme_constant_override(&"line_spacing", -8)
		k.add_child(t)
	# e quais vizinhos vivem pedindo: a vila tambem e freguesa dela mesma
	var pedem := mundo.vila.presentes().filter(func(x: String) -> bool: return (Pedidos.PRECISA.get(x, []) as Array).has(item))
	if not pedem.is_empty():
		var q := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(q)
		q.add_child(Estilo.rotulo("Também precisa" if pedem.size() == 1 else "Também precisam", 27, Estilo.CLARO))
		for x: String in pedem:
			q.add_child(VilaPecas.retrato(mundo.ajustes.morador(x), 74))
	custom_minimum_size.y = p.get_combined_minimum_size().y
	mouse_filter = Control.MOUSE_FILTER_STOP
	var ok := VilaPecas.redondo("vila_fechar", Estilo.CORAL, 96, 0.46)
	ok.name = "Pronto"
	add_child(ok)
	ok.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	ok.position += Vector2(34, -34)
	ok.pressed.connect(pronto.emit)
