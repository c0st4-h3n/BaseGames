class_name VilaLeitura
extends Control
## Ler com calma: a carta que sai do envelope e o livro de casos do Vo Tome. Uma folha por vez, com o texto inteiro a vista.

signal pronto

var folhas: Array = []                          ## [titulo, [paragrafos]]
var _qual := 0
var _titulo: Label
var _texto := VilaPecas.coluna(10)
var _rola: ScrollContainer
var _passa: Button
var _folha: PanelContainer


## Historia ou segredo, com o rosto de quem conta.
func montar_livro(paginas: Array, de: String, ajustes: Ajustes) -> void:
	folhas = paginas
	custom_minimum_size = Vector2(1130, 640)
	var capa := VilaPecas.painel(Estilo.VERDE.darkened(0.25), 18, 44, 12)
	add_child(VilaPecas.cheio(capa, Vector4(0, 0, 0, 50)))
	_folha = VilaPecas.painel(VilaPecas.PAPEL, 28, 30, 5)
	capa.add_child(_folha)
	_passa = VilaPecas.botao("", "", Estilo.VERDE, 270)
	add_child(_passa)                           # metade para fora do livro, como uma fita: sobra folha para o texto
	_passa.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_passa.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_passa.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_passa.offset_right = -46
	_passa.offset_bottom = 0
	_montar_folha("Fechar o livro")
	var m := ajustes.morador(de)
	if m != null:
		var r := VilaPecas.retrato(m, 130)
		add_child(r)
		r.position = Vector2(-62, -44)
	_virar(0)


## Carta: papel com a assinatura e o que veio dentro.
func montar_carta(carta: Dictionary, nome: String, m: Morador, ajustes: Ajustes, brinde: Dictionary) -> void:
	folhas = [["", carta.texto]]
	custom_minimum_size = Vector2(1000, 610)
	_folha = VilaPecas.painel(VilaPecas.PAPEL, 40, 26, 8)
	add_child(VilaPecas.cheio(_folha))
	_montar_folha("Guardar")
	var assina := VilaPecas.linha(12, BoxContainer.ALIGNMENT_END)
	assina.add_child(Estilo.rotulo(nome, 32, Estilo.CORAL.darkened(0.2)))
	_texto.get_parent().get_parent().add_child(assina)
	_texto.get_parent().get_parent().move_child(assina, 2)
	if m != null:
		var r := VilaPecas.retrato(m, 150)
		add_child(r)
		r.position = Vector2(900, -40)
	if not brinde.is_empty():
		var p := VilaPecas.mancha(VilaPecas.MEL, 28, 8)
		p.name = "Brinde"
		var l := VilaPecas.linha(10)
		p.add_child(l)
		l.add_child(Estilo.rotulo("Veio junto", 26, Estilo.CLARO))
		for i: String in brinde:
			l.add_child(VilaPecas.item(i, 78, "× %d" % brinde[i]))
		_passa.get_parent().add_child(p)
		_passa.get_parent().move_child(p, 0)
	_virar(0)


func _montar_folha(fim: String) -> void:
	var v := VilaPecas.coluna(8)
	_folha.add_child(v)
	_titulo = VilaPecas.ao_meio(Estilo.rotulo("", 40, Estilo.TINTA))
	v.add_child(_titulo)
	_rola = VilaPecas.rolagem(_texto)
	v.add_child(_rola)
	if _passa == null:
		var baixo := VilaPecas.linha(16, BoxContainer.ALIGNMENT_END)
		v.add_child(baixo)
		_passa = VilaPecas.botao(fim, "", Estilo.VERDE, 260)
		baixo.add_child(_passa)
	_passa.name = "Passa"
	_passa.set_meta(&"fim", fim)
	_passa.pressed.connect(func() -> void:
		if _qual + 1 < folhas.size():
			_virar(_qual + 1)
		else:
			pronto.emit())


func _virar(qual: int) -> void:
	_qual = qual
	var f: Array = folhas[qual]
	_titulo.text = f[0]
	_titulo.visible = f[0] != ""
	VilaPecas.esvaziar(_texto)
	for t: String in f[1]:
		var l := VilaPecas.texto(t, 29, Estilo.TINTA, -1)
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		_texto.add_child(l)
	_rola.scroll_vertical = 0
	VilaPecas.dizer(_passa, "Virar a folha" if qual + 1 < folhas.size() else str(_passa.get_meta(&"fim")))
	if qual > 0:
		Som.tocar("carta")
		VilaPecas.pular(_folha, 1.03)
