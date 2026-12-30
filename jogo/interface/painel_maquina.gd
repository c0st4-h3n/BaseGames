class_name PainelMaquina
extends FazendaFolha
## O que esta maquina sabe fazer. De um lado, ela e o que esta fazendo; do outro, um cartao por receita: o que entra,
## o que sai, quanto vale e quanto demora. Tocar num cartao fixa a receita; "Faz de tudo" solta.
## A granja, a leiteria e a fiacao nao tem receita: a mesma tela mostra o dia da familia que trabalha ali (VilaTrabalho).
## A principal abre com `abrir({q = <quadrado da obra>})`. O jogo para enquanto isso: so muda o que a pessoa muda aqui.

const LADO := 300.0
const CARTAO := Vector2(494, 146)
const POR_QUADRO := 3

var _q := Grade.NADA
var _agora := Control.new()                     ## o que ela esta fazendo
var _dentro := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
var _estado: Label
var _por: Button
var _pegar: Button
var _tudo: Button
var _lista := VilaPecas.grade(2, 14)
var _rola: ScrollContainer
var _cartoes: Dictionary[String, Dictionary] = {} ## chave da receita -> {botao, tem, alfinete}
var _falta: Array[Receita] = []
var _aviso: Label
var trabalho := VilaTrabalho.new()              ## no lugar das receitas, quando quem faz e uma familia
var _familia: Button
var _maquina: Control                           ## tudo que e so de maquina


func montar(de: Mundo) -> void:
	super(de)
	fazer("", "moinho")
	_lista.mouse_filter = Control.MOUSE_FILTER_PASS
	moedas.hide()
	_aviso = Estilo.rotulo("", 26, Estilo.CLARO)
	cabeca.add_child(_aviso)
	trabalho.montar(de)
	trabalho.pediu.connect(ir)
	corpo.add_child(VilaPecas.cheio(trabalho))
	var l := VilaPecas.linha(20)
	_maquina = l
	corpo.add_child(VilaPecas.cheio(l))
	var esq := VilaPecas.coluna(12)
	esq.custom_minimum_size.x = LADO
	l.add_child(esq)
	var p := VilaPecas.mancha(VilaPecas.TRIGO, 30, 12)
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	esq.add_child(p)
	var v := VilaPecas.coluna(4, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(v)
	_agora.custom_minimum_size = Vector2(150, 150)
	_agora.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_agora.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(_agora)
	_estado = VilaPecas.ao_meio(VilaPecas.texto("", 25, Estilo.TINTA, LADO - 24))
	v.add_child(_estado)
	_dentro.custom_minimum_size.y = 62
	v.add_child(_dentro)
	_pegar = VilaPecas.botao("Pegar", "mochila", Estilo.VERDE, int(LADO), 32)
	_pegar.pressed.connect(_ao_pegar)
	esq.add_child(_pegar)
	_por = VilaPecas.botao("Pôr", "abastecer", Estilo.VERDE, int(LADO), 32)
	_por.pressed.connect(_ao_por)
	esq.add_child(_por)
	_tudo = VilaPecas.cartao(Vector2(LADO - 20, 96), VilaPecas.PAPEL, 30)
	var t := VilaPecas.linha(8, BoxContainer.ALIGNMENT_CENTER)
	_tudo.add_child(VilaPecas.cheio(t, Vector4(8, 2, 8, 8)))
	t.add_child(Estilo.icone("automatico", 58))
	t.add_child(Estilo.rotulo("Faz de tudo", 30))
	_tudo.pressed.connect(_escolher.bind(""))
	cabeca.add_child(_tudo)
	_familia = VilaPecas.botao("Ver a família", "familia", VilaPecas.MEL, 320, 32)
	_familia.pressed.connect(func() -> void: ir(&"tela", {qual = &"caderno", aba = &"vizinhos", id = mundo.vila.da_especie(mundo.producao.trabalho(_obra())) + "/familia"}))
	cabeca.add_child(_familia)
	_rola = VilaPecas.rolagem(_lista)
	l.add_child(_rola)


func abrir(d := {}) -> void:
	_q = d.get("q", Grade.NADA)
	var o := mundo.obras.em(_q)
	if not mundo.producao.e_maquina(o):
		show()                                  # a obra sumiu no caminho: entra e ja sai
		fechou.emit.call_deferred()
		return
	var c := mundo.ajustes.construcao(o.id)
	titulo.text = c.nome
	figura.texture = Acervo.figura(o.id)
	super(d)
	VilaPecas.esvaziar(_lista)
	_cartoes.clear()
	var de_familia := mundo.producao.trabalho(o) != ""
	trabalho.visible = de_familia
	_maquina.visible = not de_familia
	_tudo.visible = not de_familia
	_familia.visible = de_familia and mundo.vila.chegou(mundo.vila.da_especie(mundo.producao.trabalho(o)))
	_aviso.text = ""
	if de_familia:
		_atualizar()
		return
	set_process(true)
	_rola.scroll_vertical = 0
	# as que a pessoa ja sabe primeiro, na ordem em que valem mais; as que faltam aprender no fim
	var sei: Array[Receita] = []
	var falta: Array[Receita] = []
	for r: Receita in mundo.producao.receitas_de(o.id):
		(sei if mundo.producao.sabe(r) else falta).append(r)
	falta.sort_custom(func(a: Receita, b: Receita) -> bool: return a.nivel < b.nivel)
	_falta = sei + falta
	_montar(4)
	_atualizar()


func limpar() -> void:
	super()
	_falta.clear()
	trabalho.limpar()


func ao_mudar() -> void:
	_atualizar()


func _process(_delta: float) -> void:
	if not _falta.is_empty():
		_montar(POR_QUADRO)
		_atualizar()
	set_process(not _falta.is_empty())


func _montar(n: int) -> void:
	for i in mini(n, _falta.size()):
		_cartao(_falta.pop_front())


func _obra() -> Dictionary:
	return mundo.obras.em(_q)


# ------------------------------------------------------------------ receitas
func _cartao(r: Receita) -> void:
	var sabe := mundo.producao.sabe(r)
	var chave := Producao.chave(r)
	var b := VilaPecas.cartao(CARTAO, VilaPecas.PAPEL if sabe else VilaPecas.TRIGO, 30)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(_escolher.bind(chave))
	_lista.add_child(b)
	var l := VilaPecas.linha(4)
	b.add_child(VilaPecas.cheio(l, Vector4(12, 4, 12, 10)))
	var entra := VilaPecas.linha(2)
	entra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(entra)
	var tem := {}
	entra.alignment = BoxContainer.ALIGNMENT_CENTER
	for id: String in r.entra:
		var f := VilaPecas.item(id, 96.0 if r.entra.size() < 3 else 68.0, " ") if sabe else VilaPecas.item(id, 62.0)
		f.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		entra.add_child(f)
		if sabe:
			tem[id] = f
		else:
			f.modulate.a = 0.6
	if not sabe:                                # quem ensina, e quando
		l.add_child(_quem_ensina(r))
	var seta := Estilo.icone("seta", 34)
	seta.modulate = VilaPecas.MADEIRA
	seta.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(seta)
	var sai := VilaPecas.item(r.sai, (104 if r.entra.size() < 3 else 94) if sabe else 84, "×%d" % r.quantos_sai if r.quantos_sai > 1 else "")
	sai.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(sai)
	if sabe:
		var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		v.custom_minimum_size.x = 126
		l.add_child(v)
		var nome := VilaPecas.texto(mundo.ajustes.itens()[r.sai].nome, 24, Estilo.TINTA, 126)
		nome.max_lines_visible = 2
		nome.add_theme_constant_override(&"line_spacing", -9)
		v.add_child(nome)
		v.add_child(_conta("moeda", milhar(mundo.ajustes.itens()[r.sai].venda * r.quantos_sai)))
		v.add_child(_conta("relogio", "%d s" % int(r.segundos)))
	else:
		sai.modulate.a = 0.6
	var pino := Estilo.icone("fixar", 54)
	pino.position = Vector2(-8, -10)
	pino.size = Vector2(54, 54)
	pino.hide()
	b.add_child(pino)
	_cartoes[chave] = {botao = b, tem = tem, pino = pino, receita = r, sabe = sabe}


static func _conta(figura_: String, texto: String) -> Control:
	var l := VilaPecas.linha(4)
	l.add_child(Estilo.icone(figura_, 30))
	l.add_child(Estilo.rotulo(texto, 24, Estilo.CLARO))
	return l


func _quem_ensina(r: Receita) -> Control:
	var m := mundo.ajustes.morador(r.morador)
	var chegou := mundo.vila.chegou(r.morador)
	var l := VilaPecas.linha(6)
	var rosto := VilaPecas.retrato(m, 64, not chegou)
	rosto.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(rosto)
	var v := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	v.custom_minimum_size.x = 78
	l.add_child(v)
	if chegou:
		var c := VilaPecas.linha(2)
		c.add_child(Estilo.rotulo("nível %d" % r.nivel, 24, Estilo.CLARO))
		v.add_child(c)
		var cora := VilaPecas.linha(0)
		for i in r.nivel:
			var x := Estilo.icone("amado", 24)
			x.modulate.a = 1.0 if mundo.vila.nivel(r.morador) > i else 0.3
			cora.add_child(x)
		v.add_child(cora)
	else:
		v.add_child(VilaPecas.texto("vai chegar", 24, Estilo.CLARO, 78))
	return l


func _escolher(chave: String) -> void:
	var o := _obra()
	if o.is_empty():
		return
	if chave != "":
		var x := _cartoes[chave]
		var r: Receita = x.receita
		if not x.sabe:
			VilaPecas.negar(x.botao)
			_dizer(_por_que_nao_sabe(r))
			return
		if o.get("so", "") == chave:            # tocar de novo solta
			chave = ""
	if chave == o.get("so", ""):
		VilaPecas.pular(_tudo, 1.04)
	elif mundo.escolher(_q, chave):
		var alvo: Control = _tudo if chave == "" else _cartoes[chave].botao
		VilaPecas.pular(alvo, 1.05)
		_dizer("Agora só faz %s." % mundo.ajustes.itens()[_cartoes[chave].receita.sai].nome.to_lower() if chave != "" else "Agora faz o que der, o melhor primeiro.")
	_atualizar()


func _por_que_nao_sabe(r: Receita) -> String:
	var m := mundo.ajustes.morador(r.morador)
	if not mundo.vila.chegou(r.morador):
		return "Quem ensina esta ainda vai chegar na vila."
	return "%s %s ensina no nível %d de amizade." % [m.de.substr(1).to_upper(), m.chama, r.nivel]


func _dizer(t: String) -> void:
	_aviso.text = t
	VilaPecas.pular(_aviso, 1.06)


# ------------------------------------------------------------------ por e pegar
func _ao_por() -> void:
	var vai := mundo.producao.para_por(_obra(), mundo.economia.mochila)
	if vai.is_empty() or mundo.abastecer(_q) <= 0:
		VilaPecas.negar(_por)
		_dizer(_por_que_nao_por())
		return
	for id: String in vai:
		VilaPecas.voar(voo, id, _por.get_global_rect().get_center(), _agora.get_global_rect().get_center(), mini(vai[id], 3), 72)
	VilaPecas.pular(_agora, 1.12)


func _por_que_nao_por() -> String:
	var o := _obra()
	if o.rachada:
		return "Rachou. Conserte primeiro."
	var so: String = o.get("so", "")
	for r: Receita in mundo.producao.receitas_de(o.id):
		if mundo.producao.sabe(r) and (so == "" or Producao.chave(r) == so) and mundo.economia.tem_itens(r.entra):
			return "Já tem bastante aqui dentro." if _tem_na_mochila(r) else "O que falta está no caixote."
	return "Falta ingrediente para isso." if so != "" else "Você não tem nada que sirva aqui."


func _tem_na_mochila(r: Receita) -> bool:
	for id in r.entra:
		if mundo.economia.mochila.get(id, 0) <= 0:
			return false
	return true


func _ao_pegar() -> void:
	var saida: Dictionary = _obra().get("saida", {}).duplicate()
	if trabalho.visible:
		var de := trabalho.onde_sai()
		var para := trabalho.pegar.get_global_rect().get_center() + Vector2(0, 200)
		if mundo.pegar(_q) <= 0:
			VilaPecas.negar(trabalho.pegar)
			return
		for id: String in saida:
			VilaPecas.voar(voo, id, de, para, mini(saida[id], 4), 96)
		return
	if mundo.pegar(_q) <= 0:
		VilaPecas.negar(_pegar)
		return
	for id: String in saida:
		VilaPecas.voar(voo, id, _agora.get_global_rect().get_center(), _pegar.get_global_rect().get_center() + Vector2(0, 200), mini(saida[id], 4), 84)
	VilaPecas.pular(_agora, 1.12)


# ------------------------------------------------------------------ mostrar
func _atualizar() -> void:
	var o := _obra()
	if o.is_empty() or not mundo.producao.e_maquina(o):
		return
	if mundo.producao.trabalho(o) != "":
		trabalho.mostrar(o, _ao_pegar)
		return
	var so: String = o.get("so", "")
	for k in _cartoes:
		var x := _cartoes[k]
		var r: Receita = x.receita
		var presa: bool = k == so
		(x.pino as Control).visible = presa
		VilaPecas.pintar_cartao(x.botao, VilaPecas.MEL if presa else (VilaPecas.PAPEL if x.sabe else VilaPecas.TRIGO), 30, Estilo.CORAL if presa else Color.TRANSPARENT)
		(x.botao as Control).modulate.a = 1.0 if so == "" or presa or not x.sabe else 0.72
		for id: String in x.tem:
			var n: int = mundo.economia.total(id) + int(o.entrada.get(id, 0))
			var l := (x.tem[id] as Control).get_node(^"N/T") as Label
			l.text = "%s/%d" % [_curto(n), r.entra[id]]
			l.add_theme_color_override(&"font_color", Estilo.TINTA if n >= r.entra[id] else Estilo.CORAL.darkened(0.12))
	VilaPecas.pintar_cartao(_tudo, VilaPecas.MEL if so == "" else VilaPecas.PAPEL, 28, Estilo.CORAL if so == "" else Color.TRANSPARENT)
	_mostrar_agora(o)
	var tem_pronto := not (o.saida as Dictionary).is_empty()
	_pegar.visible = tem_pronto or mundo.producao.esquecido(o)
	if _pegar.visible:
		var n := 0
		for id: String in o.saida:
			n += int(o.saida[id])
		VilaPecas.dizer(_pegar, "Pegar %d" % n if n > 0 else "Tirar o que sobrou")
	var vai := mundo.producao.para_por(o, mundo.economia.mochila)
	var quantos := 0
	for id in vai:
		quantos += vai[id]
	VilaPecas.dizer(_por, "Pôr %d" % quantos if quantos > 0 else "Pôr")
	VilaPecas.acender(_por, quantos > 0, Estilo.VERDE if not _pegar.visible else VilaPecas.MEL)


## A foto do que esta saindo, com um anel que enche; embaixo, o que ja esta la dentro.
func _mostrar_agora(o: Dictionary) -> void:
	VilaPecas.esvaziar(_agora)
	VilaPecas.esvaziar(_dentro)
	var r := mundo.producao.receita(o)
	var pronto := (o.saida as Dictionary).keys()
	var sai: String = r.sai if r != null else (str(pronto[0]) if not pronto.is_empty() else "")
	var anel := FazendaAnel.new()
	anel.quanto = mundo.producao.andamento(o) if r != null else (1.0 if sai != "" else 0.0)
	_agora.add_child(VilaPecas.cheio(anel))
	var f := Estilo.icone(sai if sai != "" else o.id, 100)
	f.modulate.a = 1.0 if sai != "" else 0.45
	_agora.add_child(VilaPecas.cheio(f, Vector4.ONE * 24))
	if o.rachada:
		_estado.text = "Precisa de conserto"
	elif r != null:
		_estado.text = "%s, faltam %d s" % [mundo.ajustes.itens()[r.sai].nome, ceili(float(o.falta) / Relogio.PASSOS_POR_SEGUNDO)]
	elif sai != "":
		_estado.text = "Pronto!"
	else:
		_estado.text = "Esperando ingrediente"
	for id: String in o.entrada:
		if _dentro.get_child_count() < 4:
			_dentro.add_child(VilaPecas.item(id, 62, str(int(o.entrada[id]))))


static func _curto(n: int) -> String:
	return str(n) if n < 1000 else "%d mil" % (n / 1000)
