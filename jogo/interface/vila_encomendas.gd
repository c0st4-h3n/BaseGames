class_name VilaEncomendas
extends VilaBandeja
## As encomendas da cidade, na mesa da Pintadinha: um caixote cada. Os selos aceitam, e ai o prazo comeca a contar.

var botoes: Array[Button] = []


func encher() -> void:
	limpar()
	botoes.clear()
	chamar("Encomendas da cidade", "vila_encomenda")
	bolsa(["moeda", "selo"])
	if mundo.vila.encomendas.is_empty():
		vazio("vila_encomenda", "Nenhuma encomenda na mala hoje. A cidade escreve quase todo dia.")
		return
	var l := VilaPecas.linha(14)
	corpo.add_child(VilaPecas.esticar(l))
	for i in mundo.vila.encomendas.size():
		l.add_child(_caixote(i))
	for i in range(mundo.vila.encomendas.size(), Vila.ENCOMENDAS): # vaga, para a tela nao ficar torta
		var v := VilaPecas.mancha(Color(Estilo.BORDA, 0.35), 30, 12)
		l.add_child(VilaPecas.esticar(v))
		v.add_child(Estilo.icone("vila_encomenda", 90))
		(v.get_child(0) as Control).size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		(v.get_child(0) as Control).size_flags_vertical = Control.SIZE_SHRINK_CENTER
		(v.get_child(0) as Control).modulate.a = 0.3


func _caixote(i: int) -> Control:
	var e: Dictionary = mundo.vila.encomendas[i]
	var tenho := mundo.economia.total(e.item)
	var c := VilaPecas.painel(VilaPecas.PAPEL if e.aceita else VilaPecas.TRIGO, 16, 30, 7)
	VilaPecas.esticar(c)
	var v := VilaPecas.coluna(6, BoxContainer.ALIGNMENT_CENTER)
	c.add_child(v)
	var f := VilaPecas.item(e.item, 150, "× %d" % e.n)
	f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(f)
	var nome := VilaPecas.ao_meio(VilaPecas.texto(mundo.ajustes.itens()[e.item].nome, 27, Estilo.TINTA, -1))
	v.add_child(nome)
	v.add_child(VilaPecas.preco(mundo.economia, e.moedas, {}, 48, false))
	var h := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
	h.add_child(Estilo.icone("vila_prazo", 34))
	h.add_child(Estilo.rotulo("%d dias" % e.prazo if not e.aceita else VilaPecas.prazo(e.ate, mundo.vila.dia()), 25, Estilo.CLARO))
	v.add_child(h)
	var b: Button
	if not e.aceita:
		var selo := mundo.economia.total("selo") >= int(e.selos)
		b = VilaPecas.botao("Aceitar" if e.selos == 1 else "Aceitar com %d" % e.selos, "selo", Estilo.VERDE, 0, 28)
		VilaPecas.acender(b, selo, Estilo.VERDE)
		b.pressed.connect(_aceitar.bind(e, b))
	else:
		var pode := tenho >= int(e.n)
		b = VilaPecas.botao("Entregar" if pode else "Tem %d de %d" % [tenho, e.n], "confirmar" if pode else "", Estilo.VERDE)
		VilaPecas.acender(b, pode, Estilo.VERDE)
		b.pressed.connect(_entregar.bind(e, b, f))
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(b)
	botoes.append(b)
	return c


func _aceitar(e: Dictionary, b: Button) -> void:
	if not mundo.vila.aceitar(mundo.vila.encomendas.find(e)):
		VilaPecas.negar(b)
		var falta: int = e.selos - mundo.economia.total("selo")
		avisou.emit("%s %s deixa na banca quando janta." % ["Falta 1 selo." if falta == 1 else "Faltam %d selos." % falta, mundo.ajustes.morador(quem).chama])
		return
	acenou.emit(&"gesto", {id = quem, gesto = &"comemorar"})
	encher()


func _entregar(e: Dictionary, b: Button, f: Control) -> void:
	var de := meio_de(f)
	var falta: int = e.n - mundo.economia.total(e.item)
	if not mundo.vila.entregar_encomenda(mundo.vila.encomendas.find(e)):
		VilaPecas.negar(b)
		avisou.emit("%s %d %s." % ["Falta" if falta == 1 else "Faltam", falta, Falas.do_item(mundo.ajustes.itens()[e.item], falta)] if falta > 0 else "Essa encomenda já saiu.")
		return
	VilaPecas.voar(voo, e.item, de, onde_ele_esta(), e.n, 100)
	VilaPecas.voar(voo, "moeda", onde_ele_esta(), meio_de(_bolsa), 5, 60)
	acenou.emit(&"gesto", {id = quem, gesto = &"presente", item = e.item})
	encher()
