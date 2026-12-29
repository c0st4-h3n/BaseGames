class_name VilaLoja
extends VilaBandeja
## A sacola do Nico: o que tem hoje, cada coisa com o seu preco. Cupom sai da banca da vila.

const ONDE := {"cabeca": "Roupa para a cabeça.", "tronco": "Roupa para o corpo.", "pernas": "Roupa para as pernas.", "pes": "Roupa para os pés.", "extra": "Acessório de roupa."}

var botoes: Array[Button] = []                  ## um por oferta, na ordem da loja
var vende: Button


func encher() -> void:
	limpar()
	botoes.clear()
	chamar("O que tem hoje", "vila_loja")
	bolsa(["moeda", "cupom"])
	var vila := mundo.vila
	if vila.loja.is_empty():
		vazio("vila_loja", "O %s ainda está desempacotando. Amanhã tem novidade." % mundo.ajustes.morador(quem).chama)
		return
	var g := VilaPecas.grade(clampi(vila.loja.size(), 3, 4))
	corpo.add_child(VilaPecas.rolagem(g))
	for i in vila.loja.size():
		g.add_child(_oferta(i))
	if vila.nivel("quati") >= 1:
		var l := VilaPecas.linha(14)
		corpo.add_child(l)
		l.add_child(Estilo.icone("mochila", 56))
		var t := VilaPecas.texto("Se jantar, ele vende o que passar de %d na sua mochila." % Vila.SOBRA, 26, Estilo.CLARO, 500)
		l.add_child(t)
		vende = VilaPecas.botao("", "confirmar" if vila.quati_vende else "cancelar", VilaPecas.MEL if vila.quati_vende else Estilo.CREME, 230)
		VilaPecas.dizer(vende, "Pode vender" if vila.quati_vende else "Não vender")
		vende.pressed.connect(func() -> void:
			vila.quati_vende = not vila.quati_vende
			vila.mudou.emit()
			encher())
		l.add_child(vende)


## {nome, figura, quantos, diz} de uma oferta.
func _o_que_e(o: Dictionary) -> Dictionary:
	match o.tipo:
		"roupa":
			return {nome = mundo.ajustes.roupa(o.id).nome, figura = o.id if VilaPecas.tem_figura(o.id) else "linha", quantos = "", diz = ONDE[mundo.ajustes.roupa(o.id).parte]}
		"semente":
			var s: String = "semente_" + o.id
			var planta := mundo.ajustes.cultivo(o.id)
			return {diz = "Pronta em %d %s." % [planta.dias, "dia" if planta.dias == 1 else "dias"], nome = "Semente de " + Falas.do_item(mundo.ajustes.itens()[o.id]), figura = s if VilaPecas.tem_figura(s) else o.id, quantos = "× %d" % Loja.SEMENTES}
	var c := mundo.ajustes.construcao(o.id)
	return {diz = c.texto, nome = c.nome, figura = o.id if VilaPecas.tem_figura(o.id) else "construir", quantos = "× %d" % c.lote if c.lote > 1 else ""}


func _oferta(i: int) -> Control:
	var o := mundo.vila.loja[i]
	var x := _o_que_e(o)
	var c := VilaPecas.mancha(VilaPecas.TRIGO, 28, 10)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := VilaPecas.coluna(0)
	c.add_child(v)
	var f := VilaPecas.item(x.figura, 156, x.quantos)
	f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(f)
	var n := VilaPecas.ao_meio(VilaPecas.texto(x.nome, 27, Estilo.TINTA, -1))
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n.add_theme_constant_override(&"line_spacing", -10)
	n.custom_minimum_size.y = 66
	n.max_lines_visible = 2
	v.add_child(n)
	var d := VilaPecas.ao_meio(VilaPecas.texto(x.diz, 24, Estilo.CLARO, -1))
	d.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	d.add_theme_constant_override(&"line_spacing", -10)
	d.size_flags_vertical = Control.SIZE_EXPAND_FILL # os botoes ficam todos na mesma altura
	d.max_lines_visible = 2
	v.add_child(d)
	var b := Estilo.botao("", Estilo.VERDE)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pode := mundo.vila.pode_comprar(i)
	Estilo.pintar(b, VilaPecas.MEL if pode else VilaPecas.APAGADO.lightened(0.35))
	if o.resta <= 0:
		c.modulate = Color(1, 1, 1, 0.65)
		var fim := VilaPecas.ao_meio(Estilo.rotulo("Acabou", 28, Estilo.CLARO))
		fim.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		b.add_child(VilaPecas.cheio(fim, Vector4(0, 0, 0, 8)))
	else:
		var p := VilaPecas.preco(mundo.economia, o.moedas, {"cupom": o.cupons} if o.cupons > 0 else {}, 42)
		b.add_child(VilaPecas.cheio(p, Vector4(4, 0, 4, 8)))
	b.pressed.connect(_comprar.bind(i, b, f, x.figura))
	v.add_child(b)
	botoes.append(b)
	return c


func _comprar(i: int, b: Button, f: Control, figura: String) -> void:
	var o: Dictionary = mundo.vila.loja[i] if i < mundo.vila.loja.size() else {}
	if not mundo.vila.comprar(i):
		VilaPecas.negar(b)
		if o.is_empty() or o.resta <= 0:
			avisou.emit("Esse acabou. Amanhã tem outras coisas.")
		elif mundo.economia.moedas < o.moedas:
			avisou.emit(_faltam(o.moedas - mundo.economia.moedas, "moeda", "moedas"))
		else:
			avisou.emit("%s O Nico deixa na banca quando janta." % _faltam(o.cupons - mundo.economia.total("cupom"), "cupom", "cupons"))
		return
	VilaPecas.voar(voo, figura, meio_de(f), Vector2(global_position.x + 60, global_position.y + size.y - 40), 1, 110)
	acenou.emit(&"gesto", {id = quem, gesto = &"comemorar"})
	encher()


static func _faltam(n: int, uma: String, varias: String) -> String:
	return "%s %d %s." % ["Falta" if n == 1 else "Faltam", n, uma if n == 1 else varias]
