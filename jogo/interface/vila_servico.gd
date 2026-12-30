class_name VilaServico
extends VilaBandeja
## O servico do Mestre Joao: onde ele esta batendo agora, a ordem das obras e o que da para pedir (uma terra nova, ou uma casa maior).

signal casa(id: String)                         ## quer aumentar a casa desta familia

var botoes: Dictionary[String, Button] = {}     ## "terras" e uma por familia


func encher() -> void:
	limpar()
	chamar("O serviço do Mestre João", "obra")
	corpo.alignment = BoxContainer.ALIGNMENT_CENTER
	var e := mundo.empreitada
	var s := e.agora()
	var agora := VilaObras.cartao(mundo, "Sem serviço" if s.is_empty() else ("Árvore com a sua fita" if s.tipo == &"fita" else VilaObras.falta(s.dias)), VilaObras.fazendo(mundo),
		112, VilaPecas.MEL, "joao" if s.is_empty() else VilaObras.figura(s))
	corpo.add_child(agora)
	if s.get("feito", 0.0) > 0.0:
		var b := VilaPecas.barra(s.feito, 30)
		b.size_flags_vertical = Control.SIZE_SHRINK_END
		agora.get_node(^"L/V").add_child(b)
	if e.fila.size() > 1:                       # uma so ja esta contada em cima
		corpo.add_child(VilaObras.fila(mundo, {}, _ir))
	var l := VilaPecas.linha(12)
	corpo.add_child(l)
	var secas := mundo.terras.todas().filter(func(t: String) -> bool: return not mundo.terras.vivas.has(t) and not mundo.terras.em_obra.has(t)).size()
	_pedido(l, "terras", "vila_terras", "Terra nova", "todas já são suas" if secas == 0 else ("falta 1" if secas == 1 else "faltam %d" % secas), _ir.bind({tipo = &"terra", id = ""}))
	for m in mundo.ajustes.moradores:
		if VilaFamilia.tem(mundo, m.id):
			var n := mundo.vila.familia(m.id)
			_pedido(l, m.id, "casa_" + m.id, "Casa %s %s" % [m.de, m.chama], "na fila" if e.tem(&"casa", m.id) else ("cheia" if not mundo.vila.pode_crescer(m.id) else "%d de %d em casa" % [n, (Ajustes.familias()[m.especie].parentes as Array).size() + 1]), casa.emit.bind(m.id))
	if l.get_child_count() == 1:                # nenhuma familia ainda: diz o que mais ele faz
		var t := VilaPecas.texto("Quando chegar uma família, ele também aumenta a casa dela.", 28, Estilo.CLARO, -1)
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.add_child(t)


func limpar() -> void:
	super()
	botoes.clear()


func _pedido(l: Control, nome: String, figura: String, em_cima: String, embaixo: String, faz: Callable) -> void:
	var b := VilaPecas.cartao(Vector2(180, 180), VilaPecas.TRIGO, 30)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := VilaPecas.coluna(-8, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(v, Vector4(6, 2, 6, 10)))
	var i := Estilo.icone(figura, 92)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(i)
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo(em_cima, 28)))
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo(embaixo, 25, Estilo.CLARO)))
	b.pressed.connect(faz)
	l.add_child(b)
	botoes[nome] = b


func _ir(s: Dictionary) -> void:
	if s.tipo == &"casa":
		casa.emit(s.id)
	else:
		pediu.emit(&"tela", {qual = &"caderno", aba = &"terras", id = s.id} if s.id != "" else {qual = &"caderno", aba = &"terras"})
