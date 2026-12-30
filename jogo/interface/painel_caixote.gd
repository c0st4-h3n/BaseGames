class_name PainelCaixote
extends FazendaFolha
## O caixote: vender o que foi colhido e feito, comprar semente da estacao e comprar terra.
## Toque faz um, dedo parado faz varios. O que alguem pediu, ama ou que foi presente so se vende no segundo toque.

const ABAS := [[&"vender", "Vender", "moeda", "f2b632"], [&"sementes", "Sementes", "semente_repolho", "5baa62"], [&"terra", "Terra", "terra", "c98b5e"]]
const CARTAO := Vector2(146, 156)
const LADO := 330.0                             ## a coluna da direita, na aba de vender
const POR_QUADRO := 7                           ## cartoes montados por quadro: abre na hora, e o resto chega atras
const FEITOS: Array[String] = ["vila", "obra"]  ## o que os vizinhos fazem e o que sai do chao: so se vende por querer
const CONTA := 0.12                             ## segundos entre duas contas do total, enquanto o dedo vende

var _segura := FazendaSegurar.new("moeda")
var _compra := FazendaSegurar.new("comprar")
var _paginas: Dictionary[StringName, Control] = {}
# vender
var _vender: Dictionary[String, Dictionary] = {}        ## id -> {botao, ficha, foto, sinais}
var _fila: Array[String] = []                   ## o que ainda falta montar
var _grade: GridContainer
var _rola: ScrollContainer
var _tudo: Button
var _vazio: Control
var _bandeja: VBoxContainer                     ## o que se sabe do item tocado
var _tocado := ""
var _avisou := ""                               ## item marcado que ja mostrou o aviso: agora vende
var _suja := false
var _passou := 0.0
# sementes
var _comprar: Dictionary[String, Dictionary] = {}       ## id -> {botao, tem, encher}
var _estacao := -1
var _semente_linha: HBoxContainer
var _depois: HBoxContainer
# terra
var _canteiros := FazendaCanteiros.new()
var _terra: Button
var _terra_texto: Label
var _terra_nota: Label
var _ver_terras: Button


func montar(de: Mundo) -> void:
	super(de)
	fazer("Caixote", "caixote", ABAS)
	add_child(_segura)
	add_child(_compra)
	for x: Array in ABAS:
		var p := Control.new()
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.hide()
		corpo.add_child(VilaPecas.cheio(p))
		_paginas[x[0]] = p
	_fazer_vender(_paginas[&"vender"])
	_fazer_sementes(_paginas[&"sementes"])
	_fazer_terra(_paginas[&"terra"])


func abrir(d := {}) -> void:
	_tocado = ""
	_avisou = ""
	super(d)
	trocar(StringName(d.get("aba", &"vender")))


func trocar(qual: StringName) -> void:
	if not _paginas.has(qual):
		qual = &"vender"
	_segura.parar()
	_compra.parar()
	super(qual)
	for k in _paginas:
		_paginas[k].visible = k == qual
	_avisou = ""
	atualizar()
	match qual:
		&"vender":
			_mostrar_todos()
			_rola.scroll_vertical = 0
			_contar_item(_tocado)
		&"sementes":
			_encher_sementes()


func limpar() -> void:
	super()
	_segura.parar()
	_compra.parar()


func ao_mudar() -> void:
	super()
	_suja = true


func _process(delta: float) -> void:
	super(delta)
	_passou += delta
	if not _fila.is_empty():
		for i in mini(POR_QUADRO, _fila.size()):
			_cartao(_fila.pop_front())
	if _suja and _passou >= CONTA:
		_suja = false
		_passou = 0.0
		atualizar()
	set_process(is_processing() or _suja or not _fila.is_empty())


func atualizar() -> void:
	match aba:
		&"vender": _atualizar_vender()
		&"sementes": _atualizar_sementes()
		&"terra": _atualizar_terra()


# ------------------------------------------------------------------ vender
func _fazer_vender(p: Control) -> void:
	var l := VilaPecas.linha(18)
	p.add_child(VilaPecas.cheio(l))
	var fundo := VilaPecas.mancha(VilaPecas.TRIGO.lerp(Estilo.CREME, 0.45), 30, 10)
	fundo.mouse_filter = Control.MOUSE_FILTER_PASS
	l.add_child(VilaPecas.esticar(fundo))
	_grade = VilaPecas.grade(6, 10)
	_rola = VilaPecas.rolagem(_grade)
	_grade.size_flags_horizontal = Control.SIZE_EXPAND | Control.SIZE_SHRINK_CENTER
	fundo.add_child(_rola)
	# pela pagina, e nao pelo fundo: o fundo estica com os cartoes, e a conta nunca mais diminuia quando o recorte da camera chegava depois
	p.resized.connect(func() -> void: _grade.columns = maxi(1, int((p.size.x - LADO - 18.0 - 10.0) / (CARTAO.x + 10.0))))
	_vazio = VilaPecas.coluna(4, BoxContainer.ALIGNMENT_CENTER)
	var i := Estilo.icone("caixote", 210)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	i.modulate.a = 0.75
	_vazio.add_child(i)
	_vazio.add_child(VilaPecas.ao_meio(Estilo.rotulo("Ainda não tem nada aqui.\nColha na roça e traga para vender.", 30, Estilo.CLARO)))
	fundo.add_child(_vazio)

	var dir := VilaPecas.coluna(10)
	dir.custom_minimum_size.x = LADO
	l.add_child(dir)
	var papel := VilaPecas.mancha(VilaPecas.PAPEL, 30, 14)
	dir.add_child(VilaPecas.esticar(papel))
	_bandeja = VilaPecas.coluna(4, BoxContainer.ALIGNMENT_CENTER)
	papel.add_child(_bandeja)
	_tudo = VilaPecas.botao("Vender a sobra", "moeda", Estilo.VERDE, int(LADO), 32)
	_tudo.custom_minimum_size.y = 108
	var letra := _tudo.get_node(^"L/T") as Label
	letra.add_theme_font_size_override(&"font_size", 29)
	letra.add_theme_constant_override(&"line_spacing", -10)
	_tudo.mouse_filter = Control.MOUSE_FILTER_STOP
	_tudo.pressed.connect(_vender_sobra)
	dir.add_child(_tudo)


func _mostrar_todos() -> void:
	_fila.clear()
	var tem := false
	var primeira := _vender.is_empty()
	for id in mundo.ajustes.itens():
		var n := mundo.economia.total(id)
		tem = tem or n > 0
		if _vender.has(id):
			_vender[id].botao.visible = n > 0
			_contar_cartao(id)
		elif n > 0:
			_fila.append(id)
	_vazio.visible = not tem
	_rola.visible = tem
	if primeira:
		for i in mini(POR_QUADRO * 2, _fila.size()):
			_cartao(_fila.pop_front())
	set_process(true)


## Sempre na ordem da tabela, mesmo que o item chegue depois.
func _cartao(id: String) -> void:
	var item: Item = mundo.ajustes.itens()[id]
	var b := VilaPecas.cartao(CARTAO, VilaPecas.PAPEL if item.venda > 0 else VilaPecas.TRIGO, 26)
	var foto := VilaPecas.item(id, 92, "0")
	foto.name = "F"
	b.add_child(foto)
	foto.position = Vector2((CARTAO.x - 92) * 0.5, 8)
	var ficha := foto.get_node(^"N") as Control
	ficha.offset_right = 26
	ficha.offset_bottom = 10
	var vale := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
	vale.name = "V"
	if item.venda > 0:
		vale.add_child(Estilo.icone("moeda", 34))
		vale.add_child(Estilo.rotulo(milhar(item.venda), 28))
	else:
		vale.add_child(Estilo.rotulo("não vende", 24, Estilo.CLARO))
	b.add_child(vale)
	vale.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	vale.offset_top = -50
	vale.offset_bottom = -12
	var sinais := VilaPecas.coluna(-4)
	sinais.position = Vector2(4, 4)
	b.add_child(sinais)
	_segura.ligar(b, _vender_um.bind(id))
	var ordem := mundo.ajustes.itens().keys()
	var lugar := 0
	for outro in _vender:
		if ordem.find(outro) < ordem.find(id):
			lugar += 1
	_grade.add_child(b)
	_grade.move_child(b, lugar)
	_vender[id] = {botao = b, foto = foto, sinais = sinais}
	_contar_cartao(id)
	_marcar(id)


func _contar_cartao(id: String) -> void:
	var n := mundo.economia.total(id)
	var f: Control = _vender[id].foto
	(f.get_node(^"N/T") as Label).text = "×%s" % milhar(n)
	f.get_node(^"I").modulate.a = 1.0 if n > 0 else 0.35


## Prancheta: alguem pediu. Coracao: alguem daqui ama, e a pessoa ja sabe disso.
func _marcar(id: String) -> void:
	var s: Control = _vender[id].sinais
	VilaPecas.esvaziar(s)
	if not _quem_pediu(id).is_empty():
		s.add_child(Estilo.icone("pedido", 46))
	if not _quem_ama(id).is_empty():
		s.add_child(Estilo.icone("amado", 42))


func _quem_ama(id: String) -> Array[String]:
	return mundo.vila.presentes().filter(func(m: String) -> bool: return mundo.vila.gosto(m, id) == &"ama" and mundo.vila.sabe_o_gosto(m, id))


## [{de, n}], com as encomendas da cidade que a pessoa aceitou.
func _quem_pediu(id: String) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for p: Dictionary in mundo.vila.pedidos:
		if p.item == id:
			r.append({de = p.de, n = p.n})
	for p: Dictionary in mundo.vila.encomendas:
		if p.item == id and p.aceita:
			r.append({de = "", n = p.n})
	return r


func _especial(id: String) -> bool:
	return mundo.ajustes.itens()[id].grupo in FEITOS or not _quem_pediu(id).is_empty() or not _quem_ama(id).is_empty()


## Falso para o dedo parado: acabou, ou chegou no que esta guardado para alguem.
func _vender_um(quantos: int, id: String) -> bool:
	var item: Item = mundo.ajustes.itens()[id]
	var b: Button = _vender[id].botao
	if _tocado != id:
		_tocado = id
		_avisou = ""
		_acender_cartao()
		_contar_item(id)
	var tem := mundo.economia.total(id)
	if item.venda <= 0 or tem == 0:
		VilaPecas.negar(b)
		return false
	if _especial(id) and _avisou != id:         # o primeiro toque so conta para quem isto importa
		_avisou = id
		_contar_item(id)
		VilaPecas.pular(b, 1.06)
		return false
	if _segura.segurando():
		var pode := tem - mundo.reserva(id) if item.grupo not in FEITOS else tem
		quantos = mini(quantos, pode)
		if quantos <= 0:
			VilaPecas.negar(b)
			return false
	_segura.nota()
	if not mundo.vender(id, quantos):
		return false
	_contar_cartao(id)
	VilaPecas.pular(_vender[id].foto, 1.12)
	if voo.get_child_count() < 9:
		VilaPecas.voar(voo, "moeda", b.get_global_rect().get_center(), onde_moedas(), 1, 60, pingar)
	_contar_item(id, true)
	return true


func _vender_sobra() -> void:
	var saiu: Array[String] = []
	for id in _vender:
		if mundo.economia.total(id) > mundo.reserva(id) and mundo.ajustes.itens()[id].venda > 0:
			saiu.append(id)
	_segura.nota()
	if mundo.vender_tudo() <= 0:
		VilaPecas.negar(_tudo)
		return
	# cada um solta a sua moeda, um atras do outro, com o som subindo
	var visivel := _rola.get_global_rect()
	var k := 0
	var t := create_tween()
	for id in saiu:
		var de: Vector2 = (_vender[id].botao as Button).get_global_rect().get_center()
		_contar_cartao(id)
		if visivel.has_point(de) and k < 12:
			k += 1
			t.tween_callback(func() -> void:
				_segura.nota()
				VilaPecas.pular(_vender[id].foto, 1.2)
				VilaPecas.voar(voo, "moeda", de, onde_moedas(), 2, 60, pingar))
			t.tween_interval(0.07)
	t.tween_callback(func() -> void: Som.tocar("pronto", -3.0))
	_contar_item(_tocado)


func _acender_cartao() -> void:
	for id in _vender:
		var venda: bool = mundo.ajustes.itens()[id].venda > 0
		VilaPecas.pintar_cartao(_vender[id].botao, VilaPecas.MEL if id == _tocado else (VilaPecas.PAPEL if venda else VilaPecas.TRIGO), 26, Estilo.CORAL if id == _tocado else Color.TRANSPARENT)


## O papel da direita: o que e, quem quer e para que serve. Vendendo, so o numero muda.
func _contar_item(id: String, so_numero := false) -> void:
	if so_numero:
		var n := _bandeja.find_child("N", true, false) as Label
		if n != null:
			n.text = _quantos(id)
		return
	VilaPecas.esvaziar(_bandeja)
	if id == "":
		_bandeja.add_theme_constant_override(&"separation", 10)
		_bandeja.add_child(VilaPecas.ao_meio(VilaPecas.texto("Toque para vender um.\nSegure para vender vários.", 26, Estilo.TINTA, LADO - 40)))
		_por_legenda("pedido", "alguém pediu")
		_por_legenda("amado", "alguém ama")
		_bandeja.add_child(VilaPecas.ao_meio(VilaPecas.texto("A sobra é o que ninguém pediu nem vai usar.", 24, Estilo.CLARO, LADO - 40)))
		return
	_bandeja.add_theme_constant_override(&"separation", 4)
	var item: Item = mundo.ajustes.itens()[id]
	var avisa := _avisou == id or item.venda <= 0
	var cima := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
	_bandeja.add_child(cima)
	cima.add_child(Estilo.icone(id, 96))
	var nome := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	cima.add_child(nome)
	nome.add_child(VilaPecas.texto(item.nome, 28, Estilo.TINTA, LADO - 146))
	var quantos := Estilo.rotulo(_quantos(id), 24, Estilo.CLARO)
	quantos.name = "N"
	nome.add_child(quantos)
	var linhas := 2 if avisa else 3             # o que cabe sem apertar
	for p in _quem_pediu(id).slice(0, 2):
		if linhas > 0:
			linhas -= 1
			_por_rostos([p.de], "pedido", "pediu %d" % p.n if p.de != "" else "encomenda: %d" % p.n)
	var amam := _quem_ama(id)
	if not amam.is_empty() and linhas > 0:
		linhas -= 1
		_por_rostos(amam.slice(0, 3), "amado", "ama" if amam.size() == 1 else "amam")
	var vira := _vira(id)
	if not vira.is_empty() and linhas > 0:
		var l := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
		l.add_child(Estilo.rotulo("vira", 24, Estilo.CLARO))
		for x in vira.slice(0, 4):
			l.add_child(Estilo.icone(x, 50))
		_bandeja.add_child(l)
	elif item.grupo in FEITOS and linhas > 0:   # nao vira nada na maquina: mostra o que se faz com isto
		var l := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
		for x in VilaPecas.usos(mundo.ajustes, id, 4):
			l.add_child(Estilo.icone(VilaPecas.figura_do_uso(x), 56))
		if l.get_child_count() > 0:
			_bandeja.add_child(VilaPecas.ao_meio(Estilo.rotulo("serve para", 24, Estilo.CLARO)))
			_bandeja.add_child(l)
	if avisa:
		_bandeja.add_child(VilaPecas.ao_meio(VilaPecas.texto("Isto não se vende." if item.venda <= 0 else "Quer vender mesmo?\nToque de novo.", 24, Estilo.CORAL.darkened(0.15), LADO - 40)))


func _quantos(id: String) -> String:
	var n := mundo.economia.total(id)
	return "nenhum agora" if n == 0 else "você tem %s" % milhar(n)


func _por_legenda(icone: String, frase: String) -> void:
	var l := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(Estilo.icone(icone, 46))
	l.add_child(Estilo.rotulo(frase, 25, Estilo.CLARO))
	_bandeja.add_child(l)


func _por_rostos(quem: Array, icone: String, frase: String) -> void:
	var l := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
	for id: String in quem:
		if id != "":
			l.add_child(VilaPecas.retrato(mundo.ajustes.morador(id), 56))
	l.add_child(Estilo.icone(icone, 40))
	l.add_child(Estilo.rotulo(frase, 25))
	_bandeja.add_child(l)


## O que se faz com isto, nas receitas que a pessoa ja sabe.
func _vira(id: String) -> Array[String]:
	var r: Array[String] = []
	for x in mundo.ajustes.receitas:
		if x.entra.has(id) and mundo.producao.sabe(x) and not r.has(x.sai):
			r.append(x.sai)
	return r


func _atualizar_vender() -> void:
	var ganho := mundo.sobra()
	VilaPecas.dizer(_tudo, "Vender a sobra\n+ %s" % milhar(ganho) if ganho > 0 else "Nada sobrando")
	(_tudo.get_node(^"L/I") as Control).visible = ganho > 0
	VilaPecas.acender(_tudo, ganho > 0, Estilo.VERDE)


# ------------------------------------------------------------------ sementes
func _fazer_sementes(p: Control) -> void:
	var v := VilaPecas.coluna(12)
	p.add_child(VilaPecas.cheio(v))
	_semente_linha = VilaPecas.linha(16)
	_semente_linha.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(_semente_linha)
	_depois = VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
	_depois.custom_minimum_size.y = 56
	v.add_child(_depois)


func _encher_sementes() -> void:
	var dia := mundo.relogio.dia
	if _estacao != Calendario.estacao(dia) or _comprar.is_empty():
		_estacao = Calendario.estacao(dia)
		_comprar.clear()
		VilaPecas.esvaziar(_semente_linha)
		for c in mundo.da_estacao():
			_semente(c)
		(abas[&"sementes"].find_child("I", true, false) as TextureRect).texture = Acervo.figura("semente_" + mundo.da_estacao()[0].id)
	VilaPecas.esvaziar(_depois)
	var falta := Calendario.restam(dia)
	_depois.add_child(Estilo.rotulo("Amanhã começa %s" % _a_estacao(dia + falta) if falta == 1 else "Daqui a %d dias vem %s" % [falta, _a_estacao(dia + falta)], 26, Estilo.CLARO))
	for c in mundo.ajustes.cultivos:
		if c.estacao == (_estacao + 1) % 4:
			_depois.add_child(Estilo.icone(c.id, 54))
	atualizar()


static func _a_estacao(dia: int) -> String:
	return ("a " if Calendario.estacao(dia) == Calendario.PRIMAVERA else "o ") + str(Calendario.da_estacao(dia).nome)


func _semente(c: Cultivo) -> void:
	var v := VilaPecas.coluna(10)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_semente_linha.add_child(v)
	var b := VilaPecas.cartao(Vector2(0, 0), VilaPecas.PAPEL, 34)
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(b)
	var d := VilaPecas.coluna(4, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(d, Vector4(12, 6, 12, 14)))
	var cima := VilaPecas.linha(18, BoxContainer.ALIGNMENT_CENTER)
	d.add_child(cima)
	var foto := VilaPecas.item("semente_" + c.id, 136, "0")
	cima.add_child(foto)
	var fatos := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
	cima.add_child(fatos)
	fatos.add_child(Estilo.rotulo(c.nome, 32))
	for x: Array in [["relogio", "1 dia" if c.dias == 1 else "%d dias" % c.dias], ["moeda", "vale %d" % c.venda]]:
		var l := VilaPecas.linha(8)
		l.add_child(Estilo.icone(x[0], 38))
		l.add_child(Estilo.rotulo(x[1], 26))
		fatos.add_child(l)
	var faz := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
	faz.custom_minimum_size.y = 58
	var vira := _vira(c.id)
	if not vira.is_empty():
		faz.add_child(Estilo.rotulo("vira", 24, Estilo.CLARO))
		for id in vira.slice(0, 5):
			faz.add_child(Estilo.icone(id, 54))
	d.add_child(faz)
	var preco := VilaPecas.mancha(Estilo.AZUL, 28, 6)
	preco.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var pl := VilaPecas.linha(8, BoxContainer.ALIGNMENT_CENTER)
	pl.custom_minimum_size = Vector2(170, 48)
	pl.add_child(Estilo.rotulo("1 por", 27, Color.WHITE))
	pl.add_child(Estilo.icone("moeda", 38))
	pl.add_child(Estilo.rotulo(str(c.semente), 29, Color.WHITE))
	preco.add_child(pl)
	d.add_child(preco)
	_compra.ligar(b, _comprar_um.bind(c.id))
	var encher := VilaPecas.botao(" ", "terra", VilaPecas.MEL, 0, 27)
	encher.mouse_filter = Control.MOUSE_FILTER_STOP
	encher.pressed.connect(func() -> void:
		if not _comprar_um(_para_encher(c), c.id):
			VilaPecas.negar(encher))
	v.add_child(encher)
	_comprar[c.id] = {botao = b, foto = foto, encher = encher, preco = preco}


func _vazios() -> int:
	var n := 0
	for q in mundo.cultivos.canteiros:
		if mundo.cultivos.vazio(q):
			n += 1
	return n


## Quantas sementes faltam para plantar em todo canteiro vazio, ate onde o dinheiro da.
func _para_encher(c: Cultivo) -> int:
	var faltam := _vazios()
	for x in mundo.da_estacao():
		faltam -= mundo.economia.sementes[x.id]
	return clampi(faltam, 0, mundo.economia.moedas / c.semente)


func _comprar_um(quantos: int, id: String) -> bool:
	var c := mundo.ajustes.cultivo(id)
	quantos = mini(quantos, mundo.economia.moedas / c.semente)
	var b: Button = _comprar[id].botao
	if quantos <= 0:
		VilaPecas.negar(b)
		return false
	_compra.nota()
	if not mundo.comprar_sementes(id, quantos):
		return false
	var foto: Control = _comprar[id].foto
	_contar_semente(id)
	VilaPecas.pular(foto, 1.1)
	if voo.get_child_count() < 9:
		VilaPecas.voar(voo, "semente_" + id, onde_moedas(), foto.get_global_rect().get_center(), mini(quantos, 3), 64)
	return true


func _contar_semente(id: String) -> void:
	(_comprar[id].foto.get_node(^"N/T") as Label).text = "×%s" % milhar(mundo.economia.sementes[id])


func _atualizar_sementes() -> void:
	for id in _comprar:
		var c := mundo.ajustes.cultivo(id)
		_contar_semente(id)
		var da := mundo.economia.moedas >= c.semente
		(_comprar[id].preco as Control).add_theme_stylebox_override(&"panel", VilaPecas.liso(Estilo.AZUL if da else VilaPecas.APAGADO, 28, 6))
		var n := _para_encher(c)
		var e: Button = _comprar[id].encher
		VilaPecas.dizer(e, "Encher a roça: %d por %s" % [n, milhar(n * c.semente)] if n > 0 else "Nenhum canteiro vazio" if _vazios() == 0 else "Já tem para a roça toda" if da else "Faltam moedas")
		VilaPecas.acender(e, n > 0, VilaPecas.MEL)


# ------------------------------------------------------------------ terra
func _fazer_terra(p: Control) -> void:
	var l := VilaPecas.linha(20)
	p.add_child(VilaPecas.cheio(l))
	var fundo := VilaPecas.mancha(Color("bfe0a0"), 34, 20)
	l.add_child(VilaPecas.esticar(fundo))
	fundo.add_child(VilaPecas.esticar(_canteiros))
	var dir := VilaPecas.coluna(12, BoxContainer.ALIGNMENT_CENTER)
	dir.custom_minimum_size.x = 350
	l.add_child(dir)
	var i := Estilo.icone("terra", 130)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	dir.add_child(i)
	_terra_texto = VilaPecas.ao_meio(Estilo.rotulo("", 38))
	dir.add_child(_terra_texto)
	_terra_nota = VilaPecas.ao_meio(VilaPecas.texto("", 25, Estilo.CLARO, 340))
	dir.add_child(_terra_nota)
	_terra = VilaPecas.botao(" ", "moeda", Estilo.VERDE, 340, 32)
	_terra.custom_minimum_size.y = 112
	_terra.pressed.connect(_comprar_terra)
	dir.add_child(_terra)
	_ver_terras = VilaPecas.botao("Ver as terras secas", "vila_terras", VilaPecas.MEL, 340, 27)
	_ver_terras.pressed.connect(func() -> void: ir(&"tela", {qual = &"caderno", aba = &"terras"}))
	dir.add_child(_ver_terras)


func _comprar_terra() -> void:
	var antes := mundo.economia.terra
	if not mundo.comprar_terra():
		VilaPecas.negar(_terra)
		return
	atualizar()
	for i in mundo.economia.terra - antes:
		VilaPecas.voar(voo, "terra", onde_moedas(), _canteiros.onde(antes + i), 1, 62)


func _atualizar_terra() -> void:
	var e := mundo.economia
	var todos := mundo.ajustes.maximo
	for t: Dictionary in Ajustes.terras():
		todos += int(t.get("canteiros", 0))
	var abertos := mundo.cultivos.canteiros.size()
	_canteiros.mostrar(abertos, e.terra, mundo.maximo(), mundo.lote(), todos)
	_terra_texto.text = "%d canteiros" % e.terra
	var falta_abrir := e.terra - abertos
	var acabou := mundo.lote() == 0
	_terra_nota.text = ("Falta abrir %d com a enxada." % falta_abrir if falta_abrir > 0 else "Todos abertos.") if not acabou else \
		("A roça está do maior tamanho!" if e.terra >= todos else "Para ter mais, abra uma terra nova com o Mestre João.")
	_terra.visible = not acabou
	VilaPecas.dizer(_terra, "+%d por %s" % [mundo.lote(), milhar(mundo.preco_da_terra())])
	VilaPecas.acender(_terra, mundo.pode_comprar_terra(), Estilo.VERDE)
	_ver_terras.visible = acabou and e.terra < todos and pediu.has_connections()
