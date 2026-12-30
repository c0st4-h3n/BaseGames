class_name VilaTrabalho
extends Control
## A granja, a leiteria e a fiacao por dentro: quanto sai hoje e quanto ja saiu, quem trabalha ali, se jantou e o que isso muda. Nao tem
## receita para escolher: quem faz e a familia. Mora em PainelMaquina.

signal pediu(o_que: StringName, dados: Dictionary)

const LADO := 470.0
const FOTO := 148.0
const ANEL := 164.0

var mundo: Mundo
var pegar: Button
var _meio := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
var _lado := VilaPecas.coluna(12, BoxContainer.ALIGNMENT_CENTER)
var _agora: Control                             ## o anel, feito em `_o_dia`


func montar(de: Mundo) -> void:
	mundo = de
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := VilaPecas.linha(22)
	add_child(VilaPecas.cheio(l))
	var p := VilaPecas.mancha(VilaPecas.TRIGO, 34, 16)
	p.custom_minimum_size.x = LADO
	l.add_child(p)
	p.add_child(_meio)
	l.add_child(VilaPecas.esticar(_lado))


func limpar() -> void:
	pegar = null
	VilaPecas.esvaziar(_meio)
	VilaPecas.esvaziar(_lado)


func onde_sai() -> Vector2:
	return _agora.get_global_rect().get_center()


## Refaz tudo: chamado ao abrir e quando a bolsa muda. `ao_pegar` e do painel, que faz as coisas voarem.
func mostrar(o: Dictionary, ao_pegar: Callable) -> void:
	limpar()
	var e := mundo.producao.trabalho(o)
	var f: Dictionary = Ajustes.familias()[e]
	var quem := mundo.vila.da_especie(e)
	var m := mundo.ajustes.morador(quem)
	var mora := mundo.vila.chegou(quem)
	_o_dia(o, f, m, mora, ao_pegar)
	if not mora:
		_esperando(f, m)
		return
	_gente(e, quem)
	_jantar(m, VilaFamilia.conta(mundo, quem))


## O anel do que esta saindo agora, e a conta do dia.
func _o_dia(o: Dictionary, f: Dictionary, m: Morador, mora: bool, ao_pegar: Callable) -> void:
	var hoje: int = o.get("hoje", 0)
	var sairam := hoje - int(o.get("cota", 0))
	_agora = Control.new()
	_agora.custom_minimum_size = Vector2(ANEL, ANEL)
	_agora.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_agora.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_meio.add_child(_agora)
	var anel := FazendaAnel.new()
	anel.quanto = 0.0 if not mora or hoje == 0 else (1.0 if sairam >= hoje else mundo.producao.andamento(o))
	_agora.add_child(VilaPecas.cheio(anel))
	var i := Estilo.icone(f.faz, 110)
	i.modulate.a = 1.0 if mora else 0.45
	_agora.add_child(VilaPecas.cheio(i, Vector4.ONE * 27))
	if mundo.dia_de_cancao() and mora:
		_agora.add_child(VilaPecas.ficha("×2", 40, Color.WHITE, Estilo.CORAL))
	if o.rachada:
		_meio.add_child(VilaPecas.ao_meio(VilaPecas.texto("Precisa de conserto", 34, Estilo.CORAL.darkened(0.2), -1)))
	elif not mora:
		_meio.add_child(VilaPecas.ao_meio(VilaPecas.texto("Esperando %s" % mundo.quem(m.id), 34, Estilo.TINTA, -1)))
	else:
		_meio.add_child(VilaPecas.ao_meio(VilaPecas.texto("%s hoje: %d" % ["Sai" if hoje == 1 else "Saem", hoje], 38, Estilo.TINTA, -1)))
		_meio.add_child(VilaPecas.barra(float(sairam) / maxi(hoje, 1), 36))
		var diz := "Já saiu tudo. Amanhã tem mais." if sairam >= hoje else ("Ainda não saiu nenhum" if sairam == 0 else ("Já saiu 1" if sairam == 1 else "Já saíram %d" % sairam))
		_meio.add_child(VilaPecas.ao_meio(VilaPecas.texto(diz, 28, Estilo.CLARO, -1)))
	var n := 0
	for id: String in o.saida:
		n += int(o.saida[id])
	if n > 0:
		pegar = VilaPecas.botao("Pegar %d" % n, "mochila", Estilo.VERDE, int(LADO - 60), 36)
		pegar.custom_minimum_size.y = 98
		pegar.pressed.connect(ao_pegar)
		_meio.add_child(pegar)


func _esperando(f: Dictionary, m: Morador) -> void:
	var r := VilaPecas.retrato(m, 220)
	r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_lado.add_child(r)
	var item := Falas.do_item(mundo.ajustes.itens()[f.faz])
	_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto("Quando %s morar aqui, sai %s todo dia." % [mundo.quem(m.id), item], 32, Estilo.TINTA, -1)))


## Quem trabalha ali, do maior para o menor.
func _gente(e: String, quem: String) -> void:
	_lado.add_child(VilaPecas.ao_meio(Estilo.rotulo("Quem trabalha aqui", 28, Estilo.CLARO)))
	var l := VilaPecas.linha(22, BoxContainer.ALIGNMENT_CENTER)
	_lado.add_child(l)
	for i in mundo.vila.familia(quem):
		var v := VilaPecas.coluna(-10, BoxContainer.ALIGNMENT_CENTER)
		l.add_child(v)
		var r := VilaPecas.retrato(mundo.ajustes.morador(quem), FOTO) if i == 0 else VilaPecas.retrato_parente(e, i - 1, FOTO)
		r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(r)
		var nome := VilaPecas.ficha(mundo.ajustes.morador(quem).chama if i == 0 else mundo.vila.parentes(quem)[i - 1].nome, 27)
		nome.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(nome)


## Jantou ou nao, e o que muda. Em dia de cancao, a cancao tambem.
func _jantar(m: Morador, c: Dictionary) -> void:
	var p := VilaPecas.mancha(VilaPecas.MEL if c.comeu else VilaPecas.PAPEL, 30, 14)
	_lado.add_child(p)
	var l := VilaPecas.linha(16)
	p.add_child(l)
	var prato := VilaPecas.item("mesa", 92)
	prato.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(prato)
	if c.comeu:
		var ok := Estilo.icone("confirmar", 46)
		ok.position = Vector2(52, 48)
		ok.size = Vector2(46, 46)
		prato.add_child(ok)
	else:
		prato.get_node(^"I").modulate.a = 0.55
	var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	v.add_child(VilaPecas.texto("%s jantou: hoje rende bem mais." % m.chama if c.comeu else "%s não jantou ontem." % m.chama, 32, Estilo.TINTA, -1))
	v.add_child(VilaPecas.texto("Sem jantar, sairiam só %d." % (int(c.hoje) * int(Ajustes.familias()[c.especie].cada[0]) / int(Ajustes.familias()[c.especie].cada[1])) if c.comeu
		else "Com jantar, seriam %d por dia, e não %d." % [c.jantando, c.hoje], 28, Estilo.CLARO, -1))
	if not c.comeu:
		var b := VilaPecas.botao("Pôr a mesa", "mesa", Estilo.VERDE, 250, 32)
		b.name = "Mesa"
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(pediu.emit.bind(&"tela", {qual = &"mesa", aba = &"mesa"}))
		l.add_child(b)
	if c.dobro:
		var q := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
		_lado.add_child(q)
		q.add_child(Estilo.icone("cancao", 60))
		q.add_child(Estilo.rotulo("Dia de canção: tudo em dobro!", 30, Estilo.CORAL.darkened(0.2)))
