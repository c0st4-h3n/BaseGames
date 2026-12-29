class_name VilaFeira
extends VilaBandeja
## Sabado: a feira paga metade a mais, por dez coisas. Um toque vende uma, o dedo parado continua vendendo.

var casas: Dictionary[String, Dictionary] = {}
var _bolinhas: HBoxContainer
var _segura := FazendaSegurar.new("moeda")


func montar(de: Mundo, camada: Control) -> void:
	super(de, camada)
	add_child(_segura)


func encher() -> void:
	limpar()
	casas.clear()
	_segura.parar()
	chamar("Feira de sábado", "vila_feira")
	bolsa(["moeda"])
	var topo := VilaPecas.mancha(VilaPecas.MEL, 28, 12)
	corpo.add_child(topo)
	var l := VilaPecas.linha(18, BoxContainer.ALIGNMENT_CENTER)
	topo.add_child(l)
	l.add_child(Estilo.rotulo("Paga metade a mais. Cabem", 28))
	_bolinhas = VilaPecas.linha(8, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(_bolinhas)
	var g := HFlowContainer.new()
	g.add_theme_constant_override(&"h_separation", 12)
	g.add_theme_constant_override(&"v_separation", 12)
	corpo.add_child(VilaPecas.rolagem(g))
	for id in mundo.ajustes.itens():
		var i := mundo.ajustes.itens()[id]
		if i.venda <= 0 or mundo.economia.total(id) <= 0:
			continue
		var b := VilaPecas.cartao(Vector2(160, 172))
		var v := VilaPecas.coluna(-2, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(v, Vector4(8, 6, 8, 12)))
		var f := VilaPecas.item(id, 96, "× %d" % mundo.economia.total(id))
		f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(f)
		var p := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
		p.add_child(Estilo.icone("moeda", 34))
		p.add_child(Estilo.rotulo(str(roundi(i.venda * Vila.MAIS_FEIRA)), 28))
		v.add_child(p)
		_segura.ligar(b, _vender.bind(id))
		g.add_child(b)
		casas[id] = {botao = b, foto = f}
	if casas.is_empty():
		VilaPecas.esvaziar(corpo)
		vazio("vila_feira", "Traga colheita, queijo, doce… hoje tudo vale mais.")
		return
	atualizar()


func atualizar() -> void:
	bolsa(["moeda"])
	VilaPecas.esvaziar(_bolinhas)
	var cabe := mundo.vila.cabe_na_feira()
	for i in Vila.FEIRA:
		var p := Panel.new()
		p.custom_minimum_size = Vector2(30, 30)
		p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		p.add_theme_stylebox_override(&"panel", Estilo.bola(Estilo.CORAL if i < cabe else Estilo.BORDA))
		_bolinhas.add_child(p)
	for id in casas:
		var n := mundo.economia.total(id)
		(casas[id].foto.get_node(^"N/T") as Label).text = "× %d" % n
		casas[id].botao.modulate.a = 1.0 if n > 0 and cabe > 0 else 0.5


## Um por vez, mesmo segurando: sao so dez, e da tempo de soltar. Falso quando nao da mais.
func _vender(_quantos: int, id: String) -> bool:
	var c := casas[id]
	if not mundo.vila.vender_na_feira(id, 1):
		if not _segura.segurando():
			VilaPecas.negar(c.botao)
			avisou.emit("Você não tem mais disso." if mundo.economia.total(id) <= 0 else "A feira já comprou tudo que cabia. Sábado que vem tem mais.")
		return false
	_segura.nota()
	VilaPecas.voar(voo, id, meio_de(c.foto), onde_ele_esta(), 1, 90)
	VilaPecas.pular(c.foto, 1.12)
	atualizar()
	return true
