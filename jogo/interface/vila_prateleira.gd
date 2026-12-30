class_name VilaPrateleira
extends HBoxContainer
## A comida que a pessoa tem, numa prateleira que rola, e os botoes de por 1, 5 ou tudo. Serve a mesa e a festa.

signal pos(id: String, n: int)
signal tirou(id: String)

var casas: Dictionary[String, Button] = {}
var botoes: Dictionary[StringName, Button] = {}
var escolhido := ""
var _lista := VilaPecas.linha(10)
var _foto := Control.new()
var _nome: Label
var _diz: Label
var _vazia: Label
var _lado: Control


func _init(com_tirar := true) -> void:
	add_theme_constant_override(&"separation", 14)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fundo := VilaPecas.mancha(VilaPecas.TRIGO, 30, 9)
	add_child(VilaPecas.esticar(fundo))
	fundo.add_child(VilaPecas.rolagem(_lista, false))
	_vazia = VilaPecas.ao_meio(VilaPecas.texto("", 28, Estilo.CLARO, -1))
	_vazia.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	fundo.add_child(_vazia)
	var lado := VilaPecas.coluna(8)
	_lado = lado
	add_child(lado)
	var l := VilaPecas.linha(12)
	lado.add_child(l)
	_foto.custom_minimum_size = Vector2(64, 64)
	l.add_child(_foto)
	var d := VilaPecas.coluna(-18, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(d)
	_nome = Estilo.rotulo("", 30)
	d.add_child(_nome)
	_diz = Estilo.rotulo("", 25, Estilo.CLARO)
	d.add_child(_diz)
	var b := VilaPecas.linha(8)
	lado.add_child(b)
	for x: Array in [[&"um", "+1", 1], [&"cinco", "+5", 5], [&"tudo", "Tudo", 999]]:
		var k := VilaPecas.botao(x[1], "", Estilo.VERDE, 116, 34)
		k.custom_minimum_size.y = 90
		k.pressed.connect(func() -> void: pos.emit(escolhido, x[2]))
		b.add_child(k)
		botoes[x[0]] = k
	if com_tirar:
		var k := VilaPecas.botao("Tirar", "", Estilo.CREME, 116, 30)
		k.custom_minimum_size.y = 90
		k.pressed.connect(func() -> void: tirou.emit(escolhido))
		b.add_child(k)
		botoes[&"tirar"] = k


## `lista` = [{id, tem, posto, diz, marca}] na ordem de mostrar. Mantem o escolhido se ele ainda existe.
func encher(lista: Array[Dictionary], frase_vazia: String) -> void:
	VilaPecas.esvaziar(_lista)
	casas.clear()
	_vazia.text = frase_vazia
	_vazia.visible = lista.is_empty()
	_lado.modulate.a = 0.45 if lista.is_empty() else 1.0
	for x in lista:
		var b := VilaPecas.cartao(Vector2(142, 142), VilaPecas.PAPEL)
		b.add_child(VilaPecas.cheio(VilaPecas.item(x.id, 100, "× %d" % x.tem), Vector4(20, 10, 20, 26)))
		b.modulate.a = 1.0 if x.tem > 0 else 0.7
		if x.posto > 0:                         # quantos destes ja estao na mesa
			var n := VilaPecas.ficha(str(x.posto), 25, Color.WHITE, Estilo.VERDE.darkened(0.12))
			b.add_child(n)
			n.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
			n.grow_horizontal = Control.GROW_DIRECTION_END
			n.grow_vertical = Control.GROW_DIRECTION_END
			n.position = Vector2(6, 5)
		if x.get("marca", "") != "":
			var i := Estilo.icone(x.marca, 42)
			i.position = Vector2(100, -4)
			b.add_child(i)
		b.pressed.connect(escolher.bind(x.id))
		b.set_meta(&"x", x)
		_lista.add_child(b)
		casas[x.id] = b
	if not casas.has(escolhido):
		escolhido = lista[0].id if not lista.is_empty() else ""
	escolher(escolhido)


func escolher(id: String) -> void:
	if casas.has(escolhido):
		VilaPecas.pintar_cartao(casas[escolhido], VilaPecas.PAPEL)
	escolhido = id
	VilaPecas.esvaziar(_foto)
	var x: Dictionary = casas[id].get_meta(&"x") if casas.has(id) else {}
	_nome.text = x.get("nome", "")
	_diz.text = x.get("diz", "")
	if casas.has(id):
		VilaPecas.pintar_cartao(casas[id], VilaPecas.MEL, 26, Estilo.CORAL)
		_foto.add_child(VilaPecas.cheio(Estilo.icone(id, 64)))
	for k: StringName in botoes:
		var pode: bool = x.get("posto", 0) > 0 if k == &"tirar" else x.get("tem", 0) > 0
		VilaPecas.acender(botoes[k], pode, Estilo.CREME if k == &"tirar" else Estilo.VERDE)
