class_name PainelMesa
extends VilaTela
## A mesa da vila e a banca. Cada lugar mostra o vizinho, o que ele janta e o que ele faz amanha. Ate oito, sentam de um lado so; mais que
## isso, dos dois lados da mesa: assim os dezesseis cabem de uma vez, sem rolar, e com o rosto grande.
## Em dia de festa entra uma terceira aba, a mesa da festa.

const ABAS := {&"mesa": ["Mesa", "mesa", "vila_prato"], &"banca": ["Banca", "banca", "vila_feira"], &"festa": ["Festa", "vila_festa", "vila_festa"]}
const COLUNA := 108.0                           ## largura minima de cada vizinho
const POSTO := 164.0                            ## prato e produto lado a lado, na mesa de dois lados
const UM_LADO := 8                              ## mais gente que isso, a mesa tem dois lados

var aba := &"mesa"
var abas: Dictionary[StringName, Button] = {}
var prateleira := VilaPrateleira.new()
var na_festa := VilaPrateleira.new(false)
var lugares: Dictionary[String, Dictionary] = {} ## vizinho -> {retrato, prato, produto}
var produtos: Dictionary[String, Button] = {}   ## o que esta na banca
var pegar: Button
var _conta: Label
var _corpos: Dictionary[StringName, Control] = {}
var _tabua: Panel
var _tampo := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
var _banca := Control.new()
var _festa := VilaPecas.coluna(12)
var _festa_alto := VilaPecas.coluna(0)
var _momento: VilaMomento


func montar(de: Mundo) -> void:
	super(de)
	var p := VilaPecas.painel(Estilo.CREME, 22, 44, 11)
	for lado: StringName in [&"content_margin_top", &"content_margin_bottom"]: # cada ponto de altura e da mesa
		p.get_theme_stylebox(&"panel").set(lado, 13)
	area.add_child(VilaPecas.cheio(p))
	var v := VilaPecas.coluna(6)
	p.add_child(v)
	var topo := VilaPecas.linha(12)
	v.add_child(topo)
	for k in ABAS:
		var b := VilaPecas.botao(ABAS[k][0], ABAS[k][1] if VilaPecas.tem_figura(ABAS[k][1]) else ABAS[k][2], Estilo.CREME, 210, 34)
		b.pressed.connect(trocar.bind(k))
		topo.add_child(b)
		abas[k] = b
	_conta = VilaPecas.ao_meio(Estilo.rotulo("", 34))
	_conta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(_conta)
	var x := VilaPecas.redondo("vila_fechar", Estilo.CORAL, 96, 0.46)
	x.pressed.connect(sair)
	topo.add_child(x)

	var mesa := VilaPecas.coluna(6)
	var fundo := Control.new()                  # o tampo atras de quem senta
	fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mesa.add_child(VilaPecas.esticar(fundo))
	_tabua = Panel.new()
	var s := VilaPecas.caixa(VilaPecas.MADEIRA, 34, 78, 0)
	s.border_color = VilaPecas.MADEIRA_ESCURA
	_tabua.add_theme_stylebox_override(&"panel", s)
	_tabua.material = VilaPecas.massa()
	_tabua.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tabua.set_anchors_preset(Control.PRESET_CENTER)
	fundo.add_child(_tabua)
	fundo.add_child(VilaPecas.cheio(_tampo))
	mesa.add_child(prateleira)
	prateleira.pos.connect(_por)
	prateleira.tirou.connect(_tirar)
	_corpos[&"mesa"] = mesa
	_corpos[&"banca"] = _banca
	_festa.add_child(VilaPecas.esticar(_festa_alto))
	_festa.add_child(na_festa)
	_corpos[&"festa"] = _festa
	na_festa.pos.connect(_levar_na_festa)
	for k in _corpos:
		_corpos[k].mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(VilaPecas.esticar(_corpos[k]))


## {aba: mesa | banca | festa}
func abrir(d := {}) -> void:
	super(d)
	var qual := StringName(d.get("aba", &"mesa"))
	abas[&"festa"].visible = not mundo.vila.festa.is_empty()
	if qual == &"mesa" and not mundo.vila.festa.is_empty() and not mundo.vila.festa.venceu:
		qual = &"festa"                         # hoje a mesa e da festa
	if not ABAS.has(qual) or (qual == &"festa" and mundo.vila.festa.is_empty()):
		qual = &"mesa"
	trocar(qual)
	VilaPecas.entrar(area)


func limpar() -> void:
	super()
	_momento = null
	VilaPecas.esvaziar(_tampo)
	lugares.clear()
	VilaPecas.esvaziar(_banca)
	VilaPecas.esvaziar(_festa_alto)
	produtos.clear()


func voltar() -> bool:
	if voo.get_child_count() > 0 and voo.get_child(voo.get_child_count() - 1) is ColorRect:
		VilaPecas.esvaziar(voo)
		_momento = null
		return true
	return super()


func trocar(qual: StringName) -> void:
	aba = qual
	for k in abas:
		var ligada := k == qual
		Estilo.pintar(abas[k], VilaPecas.MEL if ligada else Estilo.CREME)
		abas[k].modulate.a = 1.0 if ligada else 0.8
		_corpos[k].visible = ligada
	match qual:
		&"mesa": _mostrar_mesa(false)
		&"banca": _mostrar_banca()
		&"festa": _mostrar_festa()


# ------------------------------------------------------------------ a mesa
## Quem janta o que hoje a noite, com a propria regra da vila numa copia dela: a tela nunca promete diferente do que acontece.
## vizinho -> {prato, amou, comeu, rende, ajudou}. Quem fica sem: prato "". `ajudou`: tem produto de sobra, e vai dar uma mao para esse.
static func previsao(de: Mundo) -> Dictionary[String, Dictionary]:
	var bolso := Economia.new(de.ajustes)       # quem ve que ja tem bastante trabalha menos: a copia precisa saber o que se tem
	bolso.mochila = de.economia.mochila.duplicate()
	bolso.caixote = de.economia.caixote.duplicate()
	var copia := Vila.new(de.ajustes, bolso, de.relogio, de.obras, de.terras)
	copia.de_dados(de.vila.para_dados())
	for id in de.vila.estado:                   # a copia volta na ordem da tabela, e o empate de quem janta primeiro e pela ordem de chegada
		var e := copia.estado[id]
		copia.estado.erase(id)
		copia.estado[id] = e
	var comeram := copia._jantar()
	var r: Dictionary[String, Dictionary] = {}
	for id in de.vila.estado:
		r[id] = {prato = "", amou = copia.estado[id].amou, comeu = copia.estado[id].comeu, rende = 0, ajudou = ""}
	for x in comeram:
		r[x.de].prato = x.item
	for x in copia._trabalhar():
		r[x.de].rende = x.n
		r[x.de].ajudou = x.ajudou
	for id in r:                                # a familia nao poe na banca: o jantar conta no lugar de trabalho dela
		var e: String = de.ajustes.morador(id).especie
		if e != "":
			r[id].rende = de.vila.familia(id) * int(Ajustes.familias()[e].cada[1 if r[id].comeu else 0])
	return r


func _mostrar_mesa(devagar: bool) -> void:
	var vila := mundo.vila
	var antes := {}
	for id in lugares:
		antes[id] = lugares[id].tem
	VilaPecas.esvaziar(_tampo)
	lugares.clear()
	var vai := previsao(mundo)
	var janta := 0
	var dois := vai.size() > UM_LADO
	var filas: Array[HBoxContainer] = []
	for i in 2 if dois else 1:
		filas.append(VilaPecas.linha(0, BoxContainer.ALIGNMENT_CENTER))
		_tampo.add_child(filas[i])
	var k := 0
	for id in vai:
		var fila := filas[1 if dois and k >= ceili(vai.size() / 2.0) else 0]
		_sentar(fila, id, vai[id], devagar and antes.get(id, "") != vai[id].prato, dois, fila != filas[0])
		janta += 1 if vai[id].comeu else 0
		k += 1
	var meia := maxf(_lugar() * filas[0].get_child_count() + (44.0 if dois else 90.0), 640.0) * 0.5 # a mesa cresce com a vila
	_tabua.offset_left = -meia
	_tabua.offset_right = meia
	var f := _folgada()
	var alto := _rosto() + 84.0 if dois else 146.0 * f # metade do que a gente e os pratos ocupam
	_tabua.offset_top = -alto + (_rosto() * 0.55 if dois else 72.0 * f)
	_tabua.offset_bottom = alto - (_rosto() * 0.6 if dois else 4.0)
	(_tabua.get_theme_stylebox(&"panel") as StyleBoxFlat).border_width_bottom = 20 if dois else int(78 * f)
	if vai.is_empty():
		_conta.text = "Ninguém mora aqui ainda"
		for i in 3:                             # cadeiras esperando alguem
			var r := VilaPecas.retrato(mundo.ajustes.moradores[i], 96, true)
			r.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			r.modulate.a = 0.8
			filas[0].add_child(r)
			if i < 2:
				var vao := Control.new()
				vao.custom_minimum_size.x = 84
				filas[0].add_child(vao)
	elif janta == vai.size():
		_conta.text = "Hoje todo mundo janta!"
	else:
		_conta.text = "Jantam hoje: %d de %d" % [janta, vai.size()]
	var lista: Array[Dictionary] = []
	for id in mundo.ajustes.itens():
		var i := mundo.ajustes.itens()[id]
		var tem := mundo.economia.total(id)
		if i.porcoes <= 0 or tem + vila.mesa.get(id, 0) <= 0:
			continue
		var amam := vila.presentes().filter(func(v: String) -> bool: return vila.sabe_o_gosto(v, id) and vila.gosto(v, id) == &"ama")
		lista.append({id = id, tem = tem, posto = vila.mesa.get(id, 0), nome = i.nome, marca = "vila_coracao" if not amam.is_empty() else "",
			diz = "%s ama" % mundo.ajustes.morador(amam[0]).chama if not amam.is_empty() else ("serve %d" % i.porcoes)})
	lista.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.tem > 0 and b.tem <= 0)
	prateleira.encher(lista, "Nada de comer na mochila. Tudo que sai da roça serve.")


## Um lugar na mesa: retrato, prato e o que ele faz amanha. Com a mesa de dois lados, prato e produto vao lado a lado, e quem senta
## do lado de ca fica embaixo do prato.
func _sentar(fila: HBoxContainer, id: String, x: Dictionary, pula: bool, dois: bool, de_ca: bool) -> void:
	var m := mundo.ajustes.morador(id)
	var c := VilaPecas.coluna(0)
	c.custom_minimum_size.x = _lugar()
	fila.add_child(c)
	var f := _folgada()
	var lado := _rosto() if dois else 96.0 * f
	# o rosto, com o prato favorito num balaozinho. Ainda nao sabe? Aparece a pergunta
	var t := _toque(Vector2(maxf(COLUNA, lado + 24.0), lado + (0.0 if dois else 8.0)))
	var r := VilaPecas.retrato(m, lado)
	r.position = Vector2(8.0 if dois else 2.0, 0 if dois else 4)
	t.add_child(r)
	var ama: Array = m.ama.filter(func(i: String) -> bool: return mundo.vila.sabe_o_gosto(id, i))
	var b := Panel.new()
	b.size = Vector2(46, 46)
	b.position = Vector2(lado - (22.0 if dois else 30.0), -2)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_theme_stylebox_override(&"panel", Estilo.bola(VilaPecas.PAPEL))
	b.add_child(VilaPecas.cheio(Estilo.icone(ama[0] if not ama.is_empty() else "vila_pergunta", 34), Vector4.ONE * 6))
	t.add_child(b)
	t.pressed.connect(_dizer_de.bind(id, x))
	var p := _prato(x, 84.0 if dois else 104.0 * f)
	if pula and x.prato != "":
		VilaPecas.pular(p, 1.3)
	var o := _produto(id, m, x, dois)
	if not dois:
		for q: Control in [t, p, o]:
			c.add_child(q)
	else:
		var posto := VilaPecas.linha(-4, BoxContainer.ALIGNMENT_CENTER)
		posto.add_child(p)
		posto.add_child(o)
		for q: Control in [posto, t] if de_ca else [t, posto]:
			c.add_child(q)
	lugares[id] = {retrato = t, prato = p, produto = o, tem = x.prato}


static func _toque(tamanho: Vector2) -> Button:
	var t := Button.new()
	t.flat = true
	t.focus_mode = Control.FOCUS_NONE
	t.custom_minimum_size = tamanho
	t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
		t.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	return t


func _prato(x: Dictionary, lado: float) -> Control:
	var p := Control.new()
	p.custom_minimum_size = Vector2(lado, lado - (0.0 if lado < 100.0 else 12.0))
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var louca := Estilo.icone("vila_prato", lado)
	louca.size = Vector2(lado, lado)
	p.add_child(louca)
	if x.prato != "" or x.comeu:                # comeu sem prato: noite de festa, jantam la
		var f := Estilo.icone(x.prato if x.prato != "" else "vila_festa", lado * 0.72)
		f.size = Vector2.ONE * lado * 0.72
		f.position = Vector2(lado * 0.14, lado * 0.03)
		p.add_child(f)
	else:
		louca.modulate.a = 0.55
	if x.amou and x.prato != "":
		var h := Estilo.icone("vila_coracao", 34)
		h.size = Vector2(34, 34)
		h.position = Vector2(lado - 34, 0)
		p.add_child(h)
	return p


## O que ele faz com isso. Sem jantar, apagado; sem amizade, o coracao que falta.
func _produto(id: String, m: Morador, x: Dictionary, dois: bool) -> Button:
	var f := _folgada()
	var o := _toque(Vector2(84, 84) if dois else Vector2(100, 96) * f)
	var g := VilaPecas.item(m.produz, 66 if dois else 72.0 * f, "×%d" % x.rende if x.rende > 0 else "")
	g.position = Vector2(9, 8) if dois else Vector2(14, 18) * f
	g.get_node(^"I").modulate = Color.WHITE if x.rende > 0 else Color(1, 1, 1, 0.38)
	o.add_child(g)
	if mundo.vila.nivel(id) < 1 and m.especie == "":
		var um := Estilo.icone("vila_coracao_vazio", 36)
		um.size = Vector2(36, 36)
		um.position = Vector2(50, 0) if dois else Vector2(60, 12) * f
		o.add_child(um)
	if x.ajudou != "":                          # tem de sobra: vai ajudar outro, e o rosto diz quem
		var a := VilaPecas.retrato(mundo.ajustes.morador(x.ajudou), 46)
		a.position = Vector2(-6, 38) if dois else Vector2(-4, 44)
		o.add_child(a)
	o.pressed.connect(_para_que.bind(m.produz))
	return o


## Quanto cabe a cada um: poucos, sentam folgados.
func _lugar() -> float:
	var n := mundo.vila.estado.size()
	var largo := maxf(area.size.x, 1200.0) - 140.0
	return clampf(largo / maxi(n, 1), COLUNA, 200.0) if n <= UM_LADO else clampf(largo / ceili(n / 2.0), POSTO, 200.0)


## O rosto cresce com a altura que a tela tem, na mesa de dois lados. Nunca menor que o dedo.
func _rosto() -> float:
	return clampf((size.y - 2.0 * FOLGA - 516.0) * 0.5, 84.0, 122.0)


## Pouca gente numa tela alta: tudo na mesa de um lado so cresce junto.
func _folgada() -> float:
	return clampf(minf((size.y - 2.0 * FOLGA - 340.0) / 340.0, _lugar() / 108.0), 1.0, 1.5)


func _dizer_de(id: String, x: Dictionary) -> void:
	var m := mundo.ajustes.morador(id)
	var frase := ""
	if x.prato != "":
		frase = "%s vai jantar %s." % [m.chama, Falas.do_item(mundo.ajustes.itens()[x.prato])]
		if x.amou:
			frase += " É do que mais gosta!"
	elif x.comeu:
		frase = "%s janta na festa." % m.chama
	else:
		frase = "Ainda falta um prato para %s." % m.chama
	if x.ajudou != "":
		frase += "\nVocê já tem bastante %s. Amanhã a ajuda vai para %s." % [Falas.do_item(mundo.ajustes.itens()[m.produz]), mundo.ajustes.morador(x.ajudou).chama]
	if m.especie != "":
		var c := VilaFamilia.conta(mundo, id)
		var item := Falas.do_item(mundo.ajustes.itens()[m.produz])
		frase += "\nAmanhã saem %d de %s." % [x.rende, item] if x.comeu else "\nSem jantar, amanhã saem só %d de %s. Com jantar, %d." % [x.rende, item, c.n * int(Ajustes.familias()[m.especie].cada[1])]
	elif x.rende == 0 and mundo.vila.nivel(id) < 1:
		frase += "\nCom 1 coração, começa a deixar %s na banca." % Falas.do_item(mundo.ajustes.itens()[m.produz])
	pediu.emit(&"recado", {frase = frase})


func _por(id: String, n: int) -> void:
	var tinha := mundo.economia.total(id) if id != "" else 0
	if not mundo.vila.por_na_mesa(id, n):
		VilaPecas.negar(prateleira.botoes[&"um"])
		pediu.emit(&"recado", {frase = "Você não tem mais disso." if id != "" else "Colha alguma coisa para pôr na mesa."})
		return
	var de := prateleira.casas[id].get_global_rect().get_center()
	var alvos: Array[Vector2] = []
	_mostrar_mesa(true)
	await get_tree().process_frame              # o lugar dos pratos so existe depois de arrumar
	if not visible:
		return
	for q in lugares:
		if lugares[q].tem == id:
			alvos.append(lugares[q].prato.get_global_rect().get_center())
	for i in mini(mini(n, tinha), 6):
		VilaPecas.voar(voo, id, de, alvos[i % alvos.size()] if not alvos.is_empty() else _tampo.get_global_rect().get_center())


func _tirar(id: String) -> void:
	if not mundo.vila.tirar_da_mesa(id, 1):
		VilaPecas.negar(prateleira.botoes[&"tirar"])
		pediu.emit(&"recado", {frase = "Esse já começaram a comer." if mundo.vila.mesa.get(id, 0) > 0 else "Não tem disso na mesa."})
		return
	Som.tocar("pegar")
	_mostrar_mesa(true)


## Tocou no produto: para que ele serve.
func _para_que(item: String) -> void:
	var s := VilaServe.new()
	s.montar(mundo, item)
	var fecha := func() -> void: VilaPecas.esvaziar(voo)
	s.pronto.connect(fecha)
	por_cima(s, fecha)


# ------------------------------------------------------------------ a banca
func _mostrar_banca() -> void:
	VilaPecas.esvaziar(_banca)
	produtos.clear()
	var vila := mundo.vila
	var total := Economia.soma(vila.banca)
	_conta.text = "O que a vila fez para você" if total > 0 else "Nada na banca hoje"
	var barraca := Barraca.new()
	_banca.add_child(VilaPecas.cheio(barraca, Vector4(0, 0, 344, 0)))
	var g := HFlowContainer.new()
	g.alignment = FlowContainer.ALIGNMENT_CENTER
	g.add_theme_constant_override(&"h_separation", 4)
	g.add_theme_constant_override(&"v_separation", 8)
	var rola := VilaPecas.rolagem(g)
	barraca.add_child(VilaPecas.cheio(rola, Vector4(34, 104, 34, 16)))
	var ids: Array = vila.banca.keys()
	var fantasma := ids.is_empty()
	if fantasma:                                # o que daria, para dar vontade
		ids = vila.presentes().filter(func(v: String) -> bool: return mundo.ajustes.morador(v).especie == "").map(func(v: String) -> String: return mundo.ajustes.morador(v).produz)
	for id: String in ids:
		var i := mundo.ajustes.itens()[id]
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.custom_minimum_size = Vector2(172, 172)
		for e: StringName in [&"normal", &"hover", &"pressed", &"focus"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		var f := VilaPecas.item(id, 128, "× %d" % vila.banca[id] if not fantasma else "")
		f.position = Vector2(26, 2)
		b.add_child(f)
		var m := mundo.ajustes.morador(i.de)
		if m != null:
			var r := VilaPecas.retrato(m, 70)
			r.position = Vector2(0, 76)
			b.add_child(r)
		var n := VilaPecas.ao_meio(Estilo.rotulo(i.nome.get_slice(" da ", 0), 25, VilaPecas.PAPEL))
		n.position = Vector2(0, 134)
		n.size = Vector2(172, 34)
		b.add_child(n)
		if fantasma:                            # so a figura fica apagada: o nome tem de ser lido
			f.modulate.a = 0.45
		b.pressed.connect(_para_que.bind(id))
		g.add_child(b)
		produtos[id] = b
	var lado := VilaPecas.coluna(14, BoxContainer.ALIGNMENT_CENTER)
	_banca.add_child(lado)
	lado.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	lado.offset_left = -330
	var bolsa := Estilo.icone("mochila", 210)
	bolsa.name = "Bolsa"
	bolsa.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	lado.add_child(bolsa)
	if fantasma:
		lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Com 1 coração, quem janta hoje deixa aqui amanhã o que fez.", 27, Estilo.CLARO, 320)))
	pegar = VilaPecas.botao("Pegar tudo" if not fantasma else "Pôr a mesa", "" if not fantasma else "vila_prato", Estilo.VERDE, 330, 38)
	pegar.custom_minimum_size.y = 116
	pegar.pressed.connect(_pegar if not fantasma else trocar.bind(&"mesa"))
	lado.add_child(pegar)


func _pegar() -> void:
	var de := {}
	for id in produtos:
		de[id] = produtos[id].get_global_rect().get_center()
	var r := mundo.vila.pegar_da_banca()
	if r.is_empty():
		VilaPecas.negar(pegar)
		pediu.emit(&"recado", {frase = "A banca já está vazia."})
		_mostrar_banca()
		return
	_mostrar_banca()
	var bolsa: Control = _banca.get_child(1).get_node(^"Bolsa")
	await get_tree().process_frame              # o lugar da mochila so existe depois de arrumar
	if not visible or not is_instance_valid(bolsa):
		return
	var para := bolsa.get_global_rect().get_center()
	for id: String in r:
		VilaPecas.voar(voo, id, de.get(id, para), para, r[id], 120, func() -> void: if is_instance_valid(bolsa): VilaPecas.pular(bolsa, 1.12))


# ------------------------------------------------------------------ a mesa da festa
func _mostrar_festa() -> void:
	VilaPecas.esvaziar(_festa_alto)
	var f := mundo.vila.festa
	if f.is_empty():
		trocar(&"mesa")
		return
	var t := Vila._da_tabela(f.id)
	_conta.text = t.nome
	var cima := VilaPecas.painel(VilaPecas.MEL, 26, 34, 8)
	_festa_alto.add_child(VilaPecas.esticar(cima))
	var l := VilaPecas.linha(26, BoxContainer.ALIGNMENT_CENTER)
	cima.add_child(l)
	var v := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	v.add_child(VilaPecas.texto(t.texto, 34, Estilo.TINTA, -1))
	var barra := Barra.new()
	barra.parte = clampf(float(f.porcoes) / f.meta, 0.0, 1.0)
	barra.custom_minimum_size.y = 62
	v.add_child(barra)
	v.add_child(Estilo.rotulo("A mesa encheu!" if f.venceu else "%d de %d porções" % [f.porcoes, f.meta], 30, Estilo.CLARO))
	var premio := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(premio)
	premio.add_child(VilaPecas.ao_meio(Estilo.rotulo("Prêmio" if not f.venceu else "Já é seu", 26, Estilo.CLARO)))
	var h := VilaPecas.linha(10)
	premio.add_child(h)
	var c := mundo.ajustes.construcao(t.premio.construcao)
	h.add_child(Estilo.icone(c.id if VilaPecas.tem_figura(c.id) else "vila_festa", 120))
	for i: String in t.premio.item:
		h.add_child(VilaPecas.item(i, 100, "× %d" % int(t.premio.item[i])))
	premio.add_child(VilaPecas.ao_meio(Estilo.rotulo(c.nome, 25)))
	var lista: Array[Dictionary] = []
	for id in mundo.ajustes.itens():
		var vale := mundo.vila.serve_na_festa(id)
		if vale > 0 and mundo.economia.total(id) > 0 and not f.venceu:
			lista.append({id = id, tem = mundo.economia.total(id), posto = 0, nome = mundo.ajustes.itens()[id].nome, diz = "vale %d" % vale})
	na_festa.encher(lista, "Agora é só dançar!" if f.venceu else "Falta trazer: %s." % _o_que_pede(t))


func _o_que_pede(t: Dictionary) -> String:
	if t.pede.has("grupo"):
		return {"roca": "colheita da roça", "feito": "coisa feita nas máquinas"}.get(t.pede.grupo, "comida")
	var nomes: Array = (t.pede.itens as Array).map(func(i: String) -> String: return Falas.do_item(mundo.ajustes.itens()[i]))
	return ", ".join(nomes.slice(0, -1)) + " ou " + nomes[-1]


func _levar_na_festa(id: String, n: int) -> void:
	var falta: bool = not mundo.vila.festa.is_empty() and not mundo.vila.festa.venceu
	var de := na_festa.casas[id].get_global_rect().get_center() if na_festa.casas.has(id) else Vector2.ZERO
	var tinha := mundo.economia.total(id) if id != "" else 0
	if id == "" or not mundo.vila.entregar_na_festa(id, n):
		VilaPecas.negar(na_festa.botoes[&"um"])
		pediu.emit(&"recado", {frase = "Você não tem nada que sirva nesta festa." if falta else "A mesa já está cheia. Agora é dançar!"})
		return
	var foi := tinha - mundo.economia.total(id)
	_mostrar_festa()
	VilaPecas.voar(voo, id, de, _festa.get_global_rect().position + _festa.size * Vector2(0.35, 0.3), foi)
	if mundo.vila.festa.venceu:
		_festejar()


func _festejar() -> void:
	var t := Vila._da_tabela(mundo.vila.festa.id)
	var f := Estilo.icone("vila_festa", 270)
	f.size = Vector2(270, 270)
	var c := mundo.ajustes.construcao(t.premio.construcao)
	var l := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(VilaMomento.novidade({tipo = "premio", id = c.id, nome = c.nome}))
	for i: String in t.premio.item:
		l.add_child(VilaMomento.ganho(i, int(t.premio.item[i]), mundo.ajustes.itens()[i].nome))
	_momento = VilaMomento.new()
	_momento.montar(f, "A mesa encheu! A vila inteira ficou mais amiga.", [l], "Dançar!")
	var fim := func() -> void:
		if _momento != null and _momento.da_para_fechar():
			_momento = null
			VilaPecas.esvaziar(voo)
	_momento.pronto.connect(fim)
	por_cima(_momento, fim)
	VilaChuva.soltar(voo, ["vila_coracao", "estrela", "vila_festa"], size * Vector2(0.5, 0.4), 28, 1.4, 60)
	for id in mundo.vila.presentes():
		pediu.emit(&"gesto", {id = id, gesto = &"dancar"})


## A barraca: toldo de listras gordas e o balcao de madeira.
class Barraca extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var p := Panel.new()
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var s := VilaPecas.caixa(VilaPecas.MADEIRA, 30, 22, 0)
		s.border_color = VilaPecas.MADEIRA_ESCURA
		p.add_theme_stylebox_override(&"panel", s)
		p.material = VilaPecas.massa()
		add_child(VilaPecas.cheio(p, Vector4(16, 30, 16, 0)))
		var t := Toldo.new()
		t.material = VilaPecas.massa()
		add_child(t)
		t.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
		t.offset_bottom = 92


class Toldo extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var n := maxi(int(size.x / 74.0) | 1, 3)
		var w := size.x / n
		draw_rect(Rect2(20, 74, size.x - 40, 20), Color(0.29, 0.2, 0.15, 0.22))
		for i in n:
			var cor := Estilo.CORAL if i % 2 == 0 else Estilo.CREME
			var x := i * w
			draw_circle(Vector2(x + w * 0.5, 64), w * 0.5, cor.darkened(0.14), true, -1, true)
			draw_circle(Vector2(x + w * 0.5, 58), w * 0.5, cor, true, -1, true)
			draw_rect(Rect2(x, 12, w, 50), cor)
		draw_style_box(Estilo.caixa(Estilo.CORAL.darkened(0.12), 14, 4, 0), Rect2(-4, 0, size.x + 8, 26))


## Quanto da mesa da festa ja esta cheio.
class Barra extends Control:
	var parte := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_style_box(Estilo.caixa(VilaPecas.PAPEL, 28, 4, 0), Rect2(Vector2.ZERO, size))
		if parte > 0.0:
			draw_style_box(Estilo.caixa(Estilo.CORAL, 22, 5, 0), Rect2(7, 6, maxf(44.0, (size.x - 14) * parte), size.y - 16))
