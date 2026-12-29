class_name VilaPagAno
extends VilaPagina
## A folhinha da estacao: duas semanas, com a feira, a festa, o ataque ja avisado, o que se planta e o enfeite que so vende agora.

var dias: Array[Button] = []
var enfeites: Array[Button] = []                ## os que so vendem na estacao a mostra
var _pulou := 0                                 ## estacoes para a frente ou para tras de hoje


func abrir_em(_id: String) -> void:
	_pulou = 0


func encher() -> void:
	dias.clear()
	var hoje := mundo.vila.dia()
	var primeiro := hoje - Calendario.dia_da_estacao(hoje) + 1 + _pulou * Calendario.ESTACAO
	if primeiro < 1:                            # antes do primeiro dia nao ha nada
		_pulou += 1
		primeiro += Calendario.ESTACAO
	var e := Calendario.da_estacao(primeiro)
	for x: Array in [["Antes", "vila_virar", -1, primeiro > 1], ["Depois", "vila_virar", 1, _pulou < 4]]:
		var b := VilaPecas.redondo(x[1], Color(e.copa) if x[3] else VilaPecas.APAGADO, 96, 0.44)
		b.name = x[0]
		b.disabled = not x[3]
		if x[2] > 0:
			(b.get_child(0) as TextureRect).flip_h = true
		b.pressed.connect(_andar.bind(x[2]))
		cabeca.add_child(b)
	var falta := Calendario.restam(hoje)
	titulo(e.nome, ("Falta%s %d dia%s para virar a estação" % ["m" if falta > 1 else "", falta, "s" if falta > 1 else ""]) if _pulou == 0 else "Ano %d" % Calendario.ano(primeiro))
	cabeca.move_child(cabeca.get_child(2), 1)   # seta, nome, seta, frase
	var v := VilaPecas.coluna(10)
	add_child(VilaPecas.cheio(v))
	var semana := VilaPecas.linha(10)
	v.add_child(semana)
	for i in Calendario.SEMANA:
		var t := VilaPecas.ao_meio(Estilo.rotulo((Ajustes.calendario().dias_da_semana[i] as String).left(3), 25, Estilo.CLARO))
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.custom_minimum_size.x = 60
		semana.add_child(t)
	var g := VilaPecas.grade(Calendario.SEMANA, 10)
	v.add_child(VilaPecas.esticar(g))
	var ataques := _ataques(hoje)
	for i in Calendario.ESTACAO:
		g.add_child(_casa(primeiro + i, hoje, ataques))
	# embaixo: o que se planta, e o enfeite que so vende agora
	var embaixo := VilaPecas.linha(12)
	v.add_child(embaixo)
	var estacao := Calendario.estacao(primeiro)
	var l := _faixa(embaixo, "Hora de\nplantar" if _pulou == 0 else "Para\nplantar")
	(l.get_parent() as Control).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for c in mundo.ajustes.cultivos:
		if c.estacao == estacao:
			var h := VilaPecas.linha(4)
			h.add_child(Estilo.icone(c.id, 72))
			var i: Item = mundo.ajustes.itens()[c.id]
			h.add_child(Estilo.rotulo(i.nome, 27))
			l.add_child(h)
	l = _faixa(embaixo, "Só " + Calendario.quando(estacao).replace(" ", "\n"))
	enfeites.clear()
	for c in mundo.enfeites_da_estacao(estacao):
		var b := VilaPecas.cartao(Vector2(96, 96), VilaPecas.PAPEL, 24)
		b.add_child(VilaPecas.cheio(Estilo.icone(c.id, 78), Vector4(8, 5, 8, 13)))
		b.pressed.connect(recado.bind(VilaPecas.de_onde(mundo, c)))
		b.set_meta(&"id", c.id)
		l.add_child(b)
		enfeites.append(b)


func _faixa(onde: Control, nome: String) -> HBoxContainer:
	var p := VilaPecas.mancha(VilaPecas.TRIGO, 28, 8)
	p.custom_minimum_size.y = 112
	onde.add_child(p)
	var l := VilaPecas.linha(10)
	p.add_child(l)
	var t := VilaPecas.ao_meio(Estilo.rotulo(nome, 25, Estilo.CLARO))
	t.add_theme_constant_override(&"line_spacing", -8)
	l.add_child(t)
	return l


func _andar(para: int) -> void:
	_pulou += para
	caderno.reencher()


## dia -> por onde vem, so do que ja foi avisado.
func _ataques(hoje: int) -> Dictionary:
	var a := mundo.sinal()
	if a.is_empty():
		return {}
	var d: int = hoje + {"hoje": 0, "amanha": 1}.get(a.quando, 2)
	return {d: " e ".join((a.lados as Array).map(func(x: int) -> String: return Mapa.NOMES[x]))}


func _casa(dia: int, hoje: int, ataques: Dictionary) -> Button:
	var f := Calendario.festa(dia)
	var cor := VilaPecas.PAPEL
	if not f.is_empty():
		cor = VilaPecas.MEL
	elif Calendario.feira(dia):
		cor = Color("d9ecf7")
	if dia < hoje:
		cor = Estilo.CREME.darkened(0.05)
	var b := VilaPecas.cartao(Vector2(96, 96), cor, 24)
	VilaPecas.esticar(b)
	b.set_meta(&"dia", dia)
	if dia == hoje:
		VilaPecas.pintar_cartao(b, cor, 24, Estilo.CORAL)
	var n := Estilo.rotulo(str(Calendario.dia_da_estacao(dia)), 40 if dia == hoje else 34, Estilo.CORAL.darkened(0.08) if dia == hoje else (Estilo.TINTA if dia > hoje else VilaPecas.APAGADO.darkened(0.1)))
	n.position = Vector2(16, 6)
	b.add_child(n)
	var figuras := []
	if not f.is_empty():
		figuras.append("vila_festa")
	if Calendario.feira(dia) and mundo.vila.chegou("quati"):
		figuras.append("vila_feira")
	if ataques.has(dia):
		figuras.append("farelo")
	if dia < hoje and figuras.is_empty():
		figuras.append("confirmar")
	var l := VilaPecas.linha(2, BoxContainer.ALIGNMENT_END)
	b.add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	l.offset_right = -10
	l.offset_bottom = -14
	l.offset_top = -86
	for x: String in figuras:
		var i := Estilo.icone(x, 34 if x == "confirmar" else (72 if figuras.size() == 1 else 54))
		i.size_flags_vertical = Control.SIZE_SHRINK_END
		i.modulate.a = 0.55 if dia < hoje else 1.0
		l.add_child(i)
	b.pressed.connect(recado.bind(_o_que_tem(dia, hoje, f, ataques)))
	dias.append(b)
	return b


func _o_que_tem(dia: int, hoje: int, f: Dictionary, ataques: Dictionary) -> String:
	var nome := Calendario.nome_do_dia(dia).capitalize()
	var x: Array[String] = []
	if not f.is_empty():
		x.append("%s. %s" % [f.nome, f.texto])
	if Calendario.feira(dia):
		x.append("Dia de feira: tudo vale metade a mais." if mundo.vila.chegou("quati") else "Dia de feira, quando tiver feirante na vila.")
	if ataques.has(dia):
		x.append("Os Ressecados vêm %s." % ataques[dia])
	if x.is_empty():
		return "%s já passou." % nome if dia < hoje else ("Hoje é %s." % nome.to_lower() if dia == hoje else "%s sem nada marcado." % nome)
	return "%s: %s" % [nome, " ".join(x)]
