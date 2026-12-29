class_name VilaPagHoje
extends VilaPagina
## O dia de hoje: a folhinha na esquerda, e na direita os bilhetes do que esta esperando a pessoa.

var bilhetes: Dictionary[String, Button] = {}   ## "pedido_capivara", "portao", "cartas"...


func encher() -> void:
	bilhetes.clear()
	var vila := mundo.vila
	var dia := vila.dia()
	titulo("Hoje", vila.narrar("manha"))
	var l := VilaPecas.linha(20)
	add_child(VilaPecas.cheio(l))
	l.add_child(_folhinha(dia))
	var g := VilaPecas.grade(2, 12)
	l.add_child(VilaPecas.rolagem(g))
	if vila.esperando != "":
		var m := mundo.ajustes.morador(vila.esperando)
		_bilhete(g, "portao", VilaPecas.retrato(m, 100), "%s chegou para ficar" % m.chama, "Escolher o lugar da casa", caderno.ir.bind(&"construir", {aba = "vila", id = "casa_" + m.id}), VilaPecas.MEL)
	var f := vila.festa
	if not f.is_empty():
		_bilhete(g, "festa", _fig("vila_festa"), Vila._da_tabela(f.id).nome, "A mesa encheu!" if f.venceu else "Falta encher a mesa: %d de %d" % [f.porcoes, f.meta], caderno.ir.bind(&"tela", {qual = &"mesa", aba = &"festa"}), VilaPecas.MEL)
	var novas := vila.cartas.filter(func(c: Dictionary) -> bool: return not c.lida)
	if not novas.is_empty():
		_bilhete(g, "cartas", _fig("vila_carta"), "%d cartas por abrir" % novas.size() if novas.size() > 1 else "Chegou uma carta", _quem_escreveu(novas), caderno.trocar.bind(&"cartas"))
	if not vila.visita.is_empty() and not vila.visita.dada:
		var m := mundo.ajustes.morador(vila.visita.de)
		_bilhete(g, "visita", VilaPecas.retrato(m, 100), "%s veio ver você" % m.chama, "Está esperando no portão", caderno.trocar.bind(&"vizinhos", m.id))
	for p in vila.pedidos:
		_pedido(g, p)
	for e in vila.encomendas:
		if e.aceita:
			var tem := mundo.economia.total(e.item)
			_bilhete(g, "encomenda_" + e.item, VilaPecas.item(e.item, 96, "× %d" % e.n), "Encomenda da cidade", "%s · tem %d de %d" % [VilaPecas.prazo(e.ate, dia), mini(tem, e.n), e.n], caderno.trocar.bind(&"vizinhos", "angola"))
	if Calendario.feira(dia) and vila.chegou("quati"):
		_bilhete(g, "feira", _fig("vila_feira"), "Hoje é dia de feira", "Tudo vale metade a mais com o %s" % mundo.ajustes.morador("quati").chama, caderno.trocar.bind(&"vizinhos", "quati"))
	if vila.tem_banca() and not vila.banca.is_empty():
		_bilhete(g, "banca", _fig("banca", "vila_feira"), "A banca tem novidade", "A vila deixou %d coisa%s" % [Economia.soma(vila.banca), "s" if Economia.soma(vila.banca) > 1 else ""], caderno.ir.bind(&"tela", {qual = &"mesa", aba = &"banca"}))
	if vila.tem_mesa() and not vila.presentes().is_empty() and f.is_empty():
		var n := vila.presentes().size()
		var janta := mini(vila.porcoes_na_mesa(), n)
		if janta < n:
			_bilhete(g, "mesa", _fig("mesa", "vila_prato"), "A mesa está vazia" if janta == 0 else "Faltam %d pratos na mesa" % (n - janta) if n - janta > 1 else "Falta 1 prato na mesa", "Quem janta gosta mais de você", caderno.ir.bind(&"tela", {qual = &"mesa", aba = &"mesa"}))
	_do_joao(g)
	if bilhetes.is_empty():
		g.columns = 1
		var v := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
		g.add_child(v)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var i := Estilo.icone("vila_hoje", 170)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(i)
		v.add_child(VilaPecas.ao_meio(VilaPecas.texto("Um dia calmo. A roça e a vizinhança são todas suas.", 32, Estilo.CLARO, -1)))


## A obra que esta andando; ou, com o Joao parado e a conta fechando, o que ja da para pedir.
func _do_joao(g: Control) -> void:
	if not mundo.vila.chegou(Empreitada.QUEM):
		return
	var e := mundo.empreitada
	if not e.fila.is_empty():
		var s := e.servico(0)
		var frase := "O João %s." % {0: "acaba hoje", 1: "acaba amanhã"}.get(int(s.dias), "acaba em %d dias" % s.dias)
		if e.fila.size() > 1:
			frase += " Mais %d na fila" % (e.fila.size() - 1)
		_bilhete(g, "obra", _com_o_joao(VilaObras.figura(s)), VilaObras.nome(mundo, s), frase,
			caderno.trocar.bind(&"terras", s.id) if s.tipo == &"terra" else caderno.trocar.bind(&"vizinhos", s.id + "/familia"))
		return
	for id in mundo.terras.todas():
		if mundo.por_que_nao_chamar(id) == "":
			_bilhete(g, "terra", _com_o_joao("vila_seca"), "Já dá para chamar o João", mundo.terras.dados(id).nome, caderno.trocar.bind(&"terras", id))
			break
	for m in mundo.ajustes.moradores:
		if VilaFamilia.tem(mundo, m.id) and mundo.vila.pode_crescer(m.id) and mundo.por_que_nao_aumentar(m.id) == "":
			_bilhete(g, "casa", _com_o_joao("casa_" + m.id), "Dá para aumentar a casa %s %s" % [m.de, m.chama], "Chega mais um da família", caderno.trocar.bind(&"vizinhos", m.id + "/familia"))
			break


func _com_o_joao(figura: String) -> Control:
	var f := VilaPecas.item(figura, 96)
	var r := VilaPecas.retrato(VilaObras.o_joao(mundo), 52)
	r.position = Vector2(-8, 50)
	f.add_child(r)
	return f


func _fig(id: String, reserva := "") -> Control:
	return VilaPecas.item(id if reserva == "" or VilaPecas.tem_figura(id) else reserva, 92)


func _quem_escreveu(novas: Array) -> String:
	var nomes := {}
	for c: Dictionary in novas:
		nomes[VilaPagCartas.quem(mundo, c.de)] = true
	var lista := nomes.keys()
	return "De %s" % lista[0] if lista.size() == 1 else "De %s e mais" % lista[0]


func _pedido(g: Control, p: Dictionary) -> void:
	var m := mundo.ajustes.morador(p.de)
	var tem: int = mini(mundo.economia.total(p.item), p.n)
	var b := _bilhete(g, "pedido_" + p.de, VilaPecas.retrato(m, 96), m.chama, "", caderno.trocar.bind(&"vizinhos", m.id))
	var v: Control = b.get_child(0).get_child(1)
	VilaPecas.esvaziar(v)
	var l := VilaPecas.linha(8)
	v.add_child(l)
	var f := VilaPecas.item(p.item, 62)
	l.add_child(f)
	var faz := mundo.ajustes.morador(mundo.ajustes.itens()[p.item].de)
	if faz != null:
		var r := VilaPecas.retrato(faz, 34)
		r.position = Vector2(-8, 30)
		f.add_child(r)
	l.add_child(Estilo.rotulo("%d de %d" % [tem, p.n], 32, Estilo.VERDE.darkened(0.25) if tem >= p.n else Estilo.TINTA))
	if tem >= p.n:
		l.add_child(Estilo.icone("confirmar", 40))
	var h := VilaPecas.linha(6)
	v.add_child(h)
	h.add_child(Estilo.icone("vila_prazo", 28))
	h.add_child(Estilo.rotulo(VilaPecas.prazo(p.ate, mundo.vila.dia()), 24, Estilo.CORAL.darkened(0.12) if p.ate <= mundo.vila.dia() else Estilo.CLARO))
	h.add_child(Estilo.icone("moeda", 30))
	h.add_child(Estilo.rotulo(str(p.moedas), 25))
	for i: String in p.premio:
		h.add_child(Estilo.icone(i, 34))


func _bilhete(g: Control, nome: String, figura: Control, titulo_: String, frase: String, faz: Callable, cor := VilaPecas.PAPEL) -> Button:
	var b := VilaPecas.cartao(Vector2(0, 146), cor)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var l := VilaPecas.linha(14)
	b.add_child(VilaPecas.cheio(l, Vector4(16, 8, 10, 16)))
	figura.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(figura)
	var v := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	v.add_child(VilaPecas.texto(titulo_, 29, Estilo.TINTA, -1))
	v.add_child(VilaPecas.texto(frase, 24, Estilo.CLARO, -1))
	b.pressed.connect(faz)
	g.add_child(b)
	bilhetes[nome] = b
	return b


## A folhinha da parede: dia da semana, numero, estacao, a proxima festa e o aviso de ataque.
func _folhinha(dia: int) -> Control:
	var e := Calendario.da_estacao(dia)
	var p := VilaPecas.painel(VilaPecas.PAPEL, 0, 32, 8)
	p.custom_minimum_size.x = 268
	var v := VilaPecas.coluna(0)
	p.add_child(v)
	var cima := PanelContainer.new()
	var s := Estilo.caixa(Color(e.copa), 32, 0, 8)
	s.corner_radius_bottom_left = 0
	s.corner_radius_bottom_right = 0
	s.shadow_size = 0
	cima.add_theme_stylebox_override(&"panel", s)
	cima.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(cima)
	cima.add_child(VilaPecas.ao_meio(Estilo.rotulo(Calendario.nome_do_dia(dia).capitalize(), 36, Color.WHITE)))
	var lugar := Control.new()                  # a letra grande tem muito ar em volta: o lugar dela e menor
	lugar.custom_minimum_size.y = 112
	lugar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(lugar)
	var n := VilaPecas.ao_meio(Estilo.rotulo(str(Calendario.dia_da_estacao(dia)), 124, Estilo.CORAL.darkened(0.06)))
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lugar.add_child(VilaPecas.cheio(n, Vector4(0, -40, 0, -40)))
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo("de %s" % (e.nome as String).to_lower(), 28, Estilo.CLARO)))
	var embaixo := MarginContainer.new()
	for lado: String in ["margin_left", "margin_right", "margin_bottom"]:
		embaixo.add_theme_constant_override(lado, 14)
	embaixo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(VilaPecas.esticar(embaixo))
	var w := VilaPecas.coluna(8, BoxContainer.ALIGNMENT_END)
	embaixo.add_child(w)
	var f := mundo.vila.proxima_festa()
	if not f.is_empty():
		w.add_child(_aviso("vila_festa", f.nome, "é hoje!" if f.faltam == 0 else ("é amanhã" if f.faltam == 1 else "em %d dias" % f.faltam), VilaPecas.MEL))
	var a := mundo.sinal()
	if not a.is_empty():
		var lados := " e ".join((a.lados as Array).map(func(x: int) -> String: return Mapa.NOMES[x]))
		w.add_child(_aviso("farelo", {"hoje": "Hoje à noite", "amanha": "Amanhã à noite"}.get(a.quando, "Depois de amanhã"), lados, Estilo.CORAL, Color.WHITE))
	return p


func _aviso(figura: String, a: String, b: String, cor: Color, letra := Estilo.TINTA) -> Control:
	var p := VilaPecas.mancha(cor, 22, 8)
	var l := VilaPecas.linha(8)
	p.add_child(l)
	l.add_child(Estilo.icone(figura, 50))
	var v := VilaPecas.coluna(-9, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(v)
	v.add_child(Estilo.rotulo(a, 24, letra))
	v.add_child(Estilo.rotulo(b, 24, letra if letra == Color.WHITE else Estilo.CLARO))
	return p
