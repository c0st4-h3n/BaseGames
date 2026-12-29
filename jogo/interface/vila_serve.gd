class_name VilaServe
extends Control
## Para que serve uma coisa que a vila faz: quem fez, uma frase e as figuras do que da para fazer com ela.

signal pronto


func montar(mundo: Mundo, item: String) -> void:
	var i: Item = mundo.ajustes.itens()[item]
	var m := mundo.ajustes.morador(i.de)
	custom_minimum_size = Vector2(880, 470)
	var p := VilaPecas.painel(Estilo.CREME, 34, 46, 11)
	add_child(VilaPecas.cheio(p))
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
	d.add_child(VilaPecas.texto(i.para, 30, Estilo.CLARO, 500))
	var usos := VilaPecas.usos(mundo.ajustes, item)
	var h := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(h)
	for u in usos:
		var c := VilaPecas.mancha(VilaPecas.TRIGO, 24, 8)
		h.add_child(c)
		var k := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		k.custom_minimum_size = Vector2(132, 128)
		c.add_child(k)
		var x := Estilo.icone(u.id if VilaPecas.tem_figura(u.id) else {"roupa": "linha", "terra": "vila_terras"}.get(u.get("tipo", ""), "construir"), 82)
		x.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		k.add_child(x)
		var t := VilaPecas.ao_meio(Estilo.rotulo(u.nome, 21))
		t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		k.add_child(t)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var ok := VilaPecas.redondo("vila_fechar", Estilo.CORAL, 96, 0.46)
	ok.name = "Pronto"
	add_child(ok)
	ok.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	ok.position += Vector2(34, -34)
	ok.pressed.connect(pronto.emit)
