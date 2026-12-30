class_name VilaPagVizinhos
extends VilaPagina
## Todo mundo: quem mora aqui, quem vem depois. Um toque abre a folha de cada um, com gostos, onde esta e o que a amizade traz.
## Quem tem familia ganha uma segunda folha: a casa, os parentes e a obra que traz o proximo (VilaFamilia).

## Rotina.fazendo -> o que a pessoa le
const FAZ := {&"esperar": "esperando você", &"visitar": "querendo falar com você", &"dormir": "dormindo", &"esconder": "com a porta trancada", &"vigiar": "de vigia",
	&"varrer": "varrendo a porta", &"cafe": "tomando café", &"regar_vaso": "regando os vasos", &"espreguicar": "se espreguiçando", &"trabalhar": "trabalhando",
	&"ajudar": "ajudando na fazenda", &"guardar": "guardando as coisas", &"conversar": "conversando", &"comer": "comendo", &"sentar": "sem pressa", &"tocar": "tocando viola",
	&"dancar": "dançando", &"vender": "vendendo", &"comprar": "fazendo compras", &"entregar": "entregando carta", &"andar": "andando", &"flores": "olhando as flores",
	&"olhar_agua": "olhando a água", &"cochilar": "cochilando", &"jantar": "jantando", &"janela": "na janela", &"descansar": "descansando"}
const LUGAR := {&"casa": "Em casa", &"oficio": "No serviço", &"praca": "Na praça", &"passeio": "Passeando", &"dentro": "Dentro de casa", &"portao": "No portão"}

const ALTO := 300.0                             ## o cartao de um vizinho nao passa disto

var casas: Dictionary[String, Button] = {}
var aberto := ""
var familia := VilaFamilia.new()
var folhas: Dictionary[StringName, Button] = {} ## amizade e familia, em cima, para quem tem as duas
var _na_familia := false
var _grade: GridContainer                       ## os dezesseis


func montar(de: Mundo, livro: PainelCaderno) -> void:
	super(de, livro)
	familia.montar(de, livro.voo)
	familia.pediu.connect(livro.ir)
	familia.avisou.connect(recado)


## "vaca", ou "vaca/familia" para cair direto na folha da familia.
func abrir_em(id: String) -> void:
	aberto = id.get_slice("/", 0)
	_na_familia = id.ends_with("/familia")


func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_PREDELETE and is_instance_valid(familia) and familia.get_parent() == null:
		familia.free()
	elif o_que == NOTIFICATION_RESIZED:
		_centrar()


func encher() -> void:
	casas.clear()
	if aberto != "" and mundo.vila.chegou(aberto):
		_folha(aberto)
	else:
		aberto = ""
		_todos()


func voltar() -> bool:
	if aberto == "":
		return false
	aberto = ""
	_na_familia = false
	caderno.reencher()
	return true


func limpar() -> void:
	if familia.get_parent() == self:            # a roda da casa e uma so, e fica guardada
		remove_child(familia)
		familia.limpar()
	super()
	casas.clear()
	folhas.clear()


## Na folha alta do tablet o cartao nao vira uma tripa: para de crescer e as duas fileiras ficam no meio.
func _centrar() -> void:
	if is_instance_valid(_grade):
		var sobra := maxf(0.0, (size.y - ALTO * 2.0 - 8.0) * 0.5)
		_grade.offset_top = sobra
		_grade.offset_bottom = -sobra


func _todos() -> void:
	var vila := mundo.vila
	titulo("Vizinhos", "%d de %d já %s aqui" % [vila.presentes().size(), mundo.ajustes.moradores.size(), "mora" if vila.presentes().size() == 1 else "moram"])
	var g := VilaPecas.grade(8, 8)              # duas fileiras de oito: os dezesseis de uma vez, sem rolar
	add_child(VilaPecas.cheio(g))
	_grade = g
	_centrar()
	var proximo := true
	for m in mundo.ajustes.moradores:
		var mora := vila.chegou(m.id)
		var b := VilaPecas.cartao(Vector2(0, 0), VilaPecas.TRIGO if mora else Estilo.CREME.darkened(0.035), 30)
		VilaPecas.esticar(b)
		var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(v, Vector4(2, 4, 2, 12)))
		var r := VilaPecas.retrato(m, 124, not mora and vila.esperando != m.id)
		r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(r)
		if mora:
			v.add_child(VilaPecas.ao_meio(Estilo.rotulo(m.chama, 25)))
			var c := VilaCoracoes.new(25, 1)
			c.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			c.mostrar(VilaCoracoes.quanto(vila, m.id))
			v.add_child(c)
			b.pressed.connect(_abrir.bind(m.id))
			if not vila._pedido_de(m.id).is_empty():
				var p := Estilo.icone("vila_conversa", 48)
				b.add_child(p)
				p.position = Vector2(8, 6)
		elif vila.esperando == m.id:
			v.add_child(VilaPecas.ao_meio(Estilo.rotulo(m.chama, 25)))
			v.add_child(VilaPecas.ao_meio(Estilo.rotulo("no portão", 24, Estilo.CORAL.darkened(0.12))))
			b.pressed.connect(caderno.ir.bind(&"construir", {aba = "vila", id = "casa_" + m.id}))
			proximo = false
		else:
			var falta: int = m.chega.get("amizade", 0) - vila.total()
			if proximo:                         # so de quem vem agora: o resto e surpresa
				var l := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
				v.add_child(l)
				if falta > 0:
					l.add_child(Estilo.rotulo("faltam %d" % falta if falta > 1 else "falta 1", 25, Estilo.CLARO))
					l.add_child(Estilo.icone("vila_coracao", 28))
				else:
					l.add_child(Estilo.rotulo("a caminho", 25, Estilo.CLARO))
			b.pressed.connect(recado.bind(_quando_vem(falta, proximo)))
			proximo = false
		g.add_child(b)
		casas[m.id] = b


static func _quando_vem(falta: int, proximo: bool) -> String:
	if not proximo:
		return "Vem mais gente depois do próximo vizinho."
	if falta > 0:
		return "Mais %d %s na vila e chega gente nova." % [falta, "coração" if falta == 1 else "corações"]
	return "Tem gente na estrada. Chega um dia desses."


func _abrir(id: String) -> void:
	aberto = id
	_na_familia = false
	caderno.reencher()


func _abas_da_folha() -> void:
	for x: Array in [[&"amizade", "Amizade", "vila_coracao", false], [&"familia", "Família", "familia", true]]:
		var b := VilaPecas.botao(x[1], x[2], VilaPecas.MEL if x[3] == _na_familia else Estilo.CREME, 208, 30)
		b.modulate.a = 1.0 if x[3] == _na_familia else 0.85
		b.pressed.connect(func() -> void:
			if _na_familia != x[3]:
				_na_familia = x[3]
				caderno.reencher())
		cabeca.add_child(b)
		folhas[x[0]] = b


## A folha de um vizinho.
func _folha(id: String) -> void:
	var vila := mundo.vila
	var m := mundo.ajustes.morador(id)
	var volta := VilaPecas.redondo("vila_virar", Estilo.AZUL, 96, 0.44)
	volta.name = "Volta"
	volta.pressed.connect(voltar)
	cabeca.add_child(volta)
	titulo(m.chama, "%s, %s" % [m.nome, m.oficio])
	if VilaFamilia.tem(mundo, id):
		_abas_da_folha()
		if _na_familia:
			add_child(VilaPecas.cheio(familia))
			familia.mostrar(id)
			return
	var l := VilaPecas.linha(20)
	add_child(VilaPecas.cheio(l))
	# quem e, a amizade e onde esta
	var a := VilaPecas.coluna(8, BoxContainer.ALIGNMENT_CENTER)
	a.custom_minimum_size.x = 264
	l.add_child(a)
	var r := VilaPecas.retrato(m, 230)
	r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	a.add_child(r)
	var c := VilaCoracoes.new(50)
	c.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	c.mostrar(VilaCoracoes.quanto(vila, id))
	a.add_child(c)
	var p := vila.para_subir(id)
	a.add_child(VilaPecas.ao_meio(Estilo.rotulo("faltam %d para o próximo" % p.falta if p.falta > 1 else ("falta 1 para o próximo" if p.falta == 1 else "amizade de verdade"), 24, Estilo.CLARO)))
	var o := vila.onde(id)
	if not o.is_empty():
		var x := VilaPecas.mancha(VilaPecas.MEL, 24, 10)
		a.add_child(x)
		var frase: String = LUGAR.get(o.lugar, "Por aí") + ", " + FAZ.get(o.fazendo, "por aí")
		if o.has("com"):
			frase += " com " + mundo.ajustes.morador(o.com).chama
		x.add_child(VilaPecas.ao_meio(VilaPecas.texto(frase, 25, Estilo.TINTA, 240)))
	# gostos: o que ainda nao provou fica com a pergunta
	var g := VilaPecas.coluna(10)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(g)
	for x: Array in [["vila_coracao", "Ama", m.ama], ["vila_gosta", "Gosta", m.gosta], ["vila_careta", "Não curte", m.nao_curte]]:
		var k := VilaPecas.mancha(VilaPecas.TRIGO, 28, 12)
		VilaPecas.esticar(k)
		g.add_child(k)
		var h := VilaPecas.linha(10)
		k.add_child(h)
		var t := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
		t.custom_minimum_size.x = 96
		h.add_child(t)
		var f := Estilo.icone(x[0], 56)
		f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		t.add_child(f)
		t.add_child(VilaPecas.ao_meio(Estilo.rotulo(x[1], 24, Estilo.CLARO)))
		for i: String in x[2]:
			var sabe := vila.sabe_o_gosto(id, i)
			var q := Estilo.icone(i if sabe else "vila_pergunta", minf(80.0, 330.0 / (x[2] as Array).size() - 10.0))
			q.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			q.modulate.a = 1.0 if sabe else 0.6
			h.add_child(q)
	# o caminho da amizade
	var b := VilaPecas.coluna(6)
	b.custom_minimum_size.x = 384
	l.add_child(b)
	var nivel := vila.nivel(id)
	for n in range(1, Vila.PONTOS.size()):
		b.add_child(VilaPecas.esticar(_degrau(m, n, n <= nivel)))


## Um nivel de amizade e o que ele traz: mais na banca, receita, peca, roupa.
func _degrau(m: Morador, n: int, ja: bool) -> Control:
	var k := VilaPecas.mancha(VilaPecas.MEL if ja else Estilo.CREME.darkened(0.045), 24, 6)
	var h := VilaPecas.linha(8)
	k.add_child(h)
	var c := Control.new()
	c.custom_minimum_size = Vector2(68, 68)
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(c)
	c.add_child(VilaPecas.cheio(Estilo.icone("vila_coracao" if ja else "vila_coracao_vazio", 68)))
	var t := VilaPecas.ao_meio(Estilo.rotulo(str(n), 34, Color.WHITE if ja else Estilo.CLARO))
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	c.add_child(VilaPecas.cheio(t, Vector4(0, 0, 0, 4)))
	var coisas: Array[Control] = []
	var so := "na banca"
	if m.especie != "":                         # o que a familia faz sai no lugar de trabalho; a amizade abre a obra da casa
		for o: Dictionary in Ajustes.familias()[m.especie].casa:
			if int(o.nivel) == n:
				coisas.append(Estilo.icone("familia", 62))
				so = "casa maior"
	elif Vila.rende(n, false) > Vila.rende(n - 1, false):
		coisas.append(VilaPecas.item(m.produz, 62, "× %d" % Vila.rende(n, false)))
	if m.id == Empreitada.QUEM and n == Mundo.FERRO:
		coisas.append(Estilo.icone("machado", 62))
		so = "machado de ferro"
	var novas := mundo.vila.libera(m.id, n)
	var cabem := 4 - coisas.size()
	for x in novas.slice(0, cabem):
		coisas.append(VilaPecas.item(x.id if VilaPecas.tem_figura(x.id) else {"receita": "forno", "roupa": "linha"}.get(x.tipo, "vaso"), 60))
	if novas.size() > cabem:
		coisas.append(Estilo.rotulo("+%d" % (novas.size() - cabem), 26, Estilo.CLARO))
	var diz := so if (coisas.size() == 1 or so == "machado de ferro") and novas.is_empty() else ("para fazer" if coisas.size() == 1 else "")
	if coisas.is_empty():                       # todo nivel traz ao menos uma carta com brinde
		coisas.append(Estilo.icone("vila_carta", 62))
		diz = "uma carta"
	for x in coisas:
		x.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		x.modulate.a = 1.0 if ja else 0.55
		h.add_child(x)
	if diz != "":
		h.add_child(Estilo.rotulo(diz, 26, Estilo.CLARO))
	return k
