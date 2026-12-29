class_name VilaPintar
extends VilaBandeja
## Pintar com o Teo: escolhe a casa ou o enfeite, escolhe a cor, e gasta uma tinta.

var casas: Dictionary[Vector2i, Button] = {}
var potes: Array[Button] = []
var _q := Grade.NADA


## So quando as regras da fazenda ja sabem pintar.
static func pode(de: Mundo) -> bool:
	return de.has_method(&"pintar")


func encher() -> void:
	limpar()
	casas.clear()
	potes.clear()
	chamar("O que vamos pintar?", "tinta")
	bolsa(["tinta"])
	var lista: Array[Dictionary] = []
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		var c := mundo.ajustes.construcao(o.id)
		if c != null and (c.cores or c.mora != ""):
			lista.append(o)
	if lista.is_empty():
		vazio("tinta", "Ainda não tem casa nem enfeite para pintar.")
		return
	if not lista.any(func(o: Dictionary) -> bool: return o.q == _q):
		_q = lista[0].q
	var g := HFlowContainer.new()
	g.add_theme_constant_override(&"h_separation", 12)
	g.add_theme_constant_override(&"v_separation", 12)
	corpo.add_child(VilaPecas.rolagem(g))
	for o in lista:
		var c := mundo.ajustes.construcao(o.id)
		var b := VilaPecas.cartao(Vector2(160, 172))
		var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(v, Vector4(8, 6, 8, 12)))
		var i := Estilo.icone(o.id if VilaPecas.tem_figura(o.id) else "vila_casa", 100)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(i)
		var t := VilaPecas.ao_meio(Estilo.rotulo(c.nome.trim_prefix("Casa da ").trim_prefix("Casa do "), 22))
		t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		v.add_child(t)
		if int(o.get("cor", -1)) >= 0:
			b.add_child(_bola(Ajustes.aparencias().cores[o.cor], 34))
			b.get_child(-1).position = Vector2(116, 10)
		b.pressed.connect(_escolher.bind(o.q))
		g.add_child(b)
		casas[o.q] = b
	var baixo := VilaPecas.mancha(VilaPecas.TRIGO, 30, 10)
	corpo.add_child(baixo)
	var l := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
	baixo.add_child(l)
	for i in (Ajustes.aparencias().cores as Array).size():
		var b := Estilo.redondo(Color(Ajustes.aparencias().cores[i]), 96)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		Estilo.com_som(b)
		b.pressed.connect(_pintar.bind(i))
		l.add_child(b)
		potes.append(b)
	_escolher(_q)


static func _bola(cor: String, lado: float) -> Panel:
	var p := Panel.new()
	p.size = Vector2(lado, lado)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override(&"panel", Estilo.bola(Color(cor), 4))
	return p


func _escolher(q: Vector2i) -> void:
	if casas.has(_q):
		VilaPecas.pintar_cartao(casas[_q], VilaPecas.TRIGO)
	_q = q
	VilaPecas.pintar_cartao(casas[q], VilaPecas.MEL, 26, Estilo.CORAL)


func _pintar(cor: int) -> void:
	var o := mundo.obras.em(_q)
	if o.is_empty() or not mundo.call(&"pintar", _q, cor):
		VilaPecas.negar(potes[cor])
		avisou.emit("Já está dessa cor." if int(o.get("cor", -1)) == cor else "Falta tinta. O Téo deixa na banca quando janta.")
		return
	Som.tocar("tingir")
	VilaChuva.soltar(voo, ["tinta"], meio_de(casas[_q]), 8, 0.8)
	acenou.emit(&"gesto", {id = quem, gesto = &"comemorar"})
	encher()
