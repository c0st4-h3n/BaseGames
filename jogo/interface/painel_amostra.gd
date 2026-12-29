class_name PainelAmostra
extends Painel
## Escolher qual vila pronta visitar. Uma folha por estacao.

const FIGURAS := ["canteiro_rosa", "melancia", "uva", "morango"]
const CORES := [Color("#CFE8B4"), Color("#FFE08A"), Color("#F2B872"), Color("#CFE0F2")]
const DIZ := ["Flores, repolho e mesa cheia.", "Melancia, abacaxi e luau na praça.", "Uva, girassol e folha caindo.", "Morango, trigo e quadrilha."]

var folhas: Array[Button] = []


func montar(de: Mundo) -> void:
	super(de)
	var p := VilaPecas.painel(Estilo.CREME, 26, 40, 10)
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(p)
	var c := VilaPecas.coluna(16)
	p.add_child(c)
	var topo := VilaPecas.linha(14)
	c.add_child(topo)
	var t := Estilo.rotulo("Ver uma vila pronta", 42)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(t)
	var x := VilaPecas.redondo("vila_fechar", Estilo.CORAL)
	x.pressed.connect(fechou.emit)
	topo.add_child(x)
	var l := VilaPecas.linha(16)
	c.add_child(l)
	for i in 4:
		var b := VilaPecas.cartao(Vector2(300, 340), CORES[i], 34)
		b.mouse_filter = Control.MOUSE_FILTER_STOP
		var d := VilaPecas.coluna(6, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(d, Vector4(18, 10, 18, 16)))
		var f := Estilo.icone(FIGURAS[i], 150)
		f.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		d.add_child(f)
		d.add_child(VilaPecas.ao_meio(Estilo.rotulo(Ajustes.calendario().estacoes[i].nome, 36)))
		d.add_child(VilaPecas.ao_meio(VilaPecas.texto(DIZ[i], 25, Estilo.TINTA, 264)))
		b.pressed.connect(func() -> void: pediu.emit(&"visitar", {estacao = i}))
		l.add_child(b)
		folhas.append(b)
	c.add_child(VilaPecas.ao_meio(VilaPecas.texto("Os 12 vizinhos já moram lá, e à noite os Ressecados vêm. A sua fazenda fica guardada como está.", 27, Estilo.CLARO, 1240)))
