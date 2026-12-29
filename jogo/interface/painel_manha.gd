class_name PainelManha
extends PanelContainer
## O resumo da manha depois de um ataque: o que segurou, o que perdeu, e o replay.

signal fechou
signal quis_replay

var _titulo: Label
var _linhas := VBoxContainer.new()
var _roca: Label
var _ver: Button


func montar() -> void:
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 36))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VBoxContainer.new()
	c.add_theme_constant_override(&"separation", 14)
	c.custom_minimum_size.x = 760
	add_child(c)
	_titulo = Estilo.rotulo("", 42)
	_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(_titulo)
	_linhas.add_theme_constant_override(&"separation", 6)
	c.add_child(_linhas)
	_roca = Estilo.rotulo("", 24, Estilo.CLARO)
	_roca.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(_roca)
	var b := HBoxContainer.new()
	b.add_theme_constant_override(&"separation", 14)
	c.add_child(b)
	_ver = Estilo.botao("Ver o replay", Estilo.AZUL)
	_ver.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ver.pressed.connect(quis_replay.emit)
	b.add_child(_ver)
	var ir := Estilo.botao("Cuidar da roça", Estilo.VERDE)
	ir.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ir.pressed.connect(fechou.emit)
	b.add_child(ir)


func abrir(e: Dictionary, ajustes: Ajustes, roca: String) -> void:
	for f in _linhas.get_children():
		_linhas.remove_child(f)
		f.queue_free()
	var perdeu: int = e.plantas + e.maquinas + e.itens
	_titulo.text = "Os Ressecados passaram por aqui" if perdeu > 0 else ("Você segurou todos!" if e.cairam == e.vieram else "Ninguém estragou nada!")
	_linha("farelo", "%d de %d caíram" % [e.cairam, e.vieram], "+%d raspa%s" % [e.get("raspas", e.cairam), "s" if e.get("raspas", e.cairam) > 1 else ""] if e.cairam > 0 else "")
	if e.plantas > 0:
		_linha("planta_perdida", "Comeram %s" % _quantas(e.plantas, "planta", "plantas"), "os canteiros continuam seus")
	if e.maquinas > 0:
		_linha("maquina_rachada", "Racharam %s" % _quantas(e.maquinas, "máquina", "máquinas"), ("%d raspas ou %d moedas" if e.maquinas == 1 else "%d raspas ou %d moedas cada") % [ajustes.conserto.raspa, ajustes.conserto.moedas])
	if e.itens > 0:
		_linha("caixote", "Levaram %s" % _quantas(e.itens, "item", "itens"), "")
	var caidos: Array[String] = []
	if e.cercas > 0:
		caidos.append(_quantas(e.cercas, "cerca", "cercas"))
	if e.get("enfeites", 0) > 0:
		caidos.append(_quantas(e.enfeites, "enfeite", "enfeites"))
	if not caidos.is_empty():
		_linha("cerca" if e.cercas > 0 else "vaso", "Derrubaram %s" % " e ".join(caidos), "já está de pé" if e.cercas + e.get("enfeites", 0) == 1 else "já estão de pé")
	_roca.text = roca
	_ver.text = "Ver o replay" if perdeu > 0 else "Rever a noite"
	show()


static func _quantas(n: int, uma: String, varias: String) -> String:
	return "%d %s" % [n, uma if n == 1 else varias]


func _linha(icone: String, texto: String, detalhe: String) -> void:
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 16)
	_linhas.add_child(l)
	l.add_child(Estilo.icone(icone, 64))
	var t := Estilo.rotulo(texto, 30)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(t)
	l.add_child(Estilo.rotulo(detalhe, 24, Estilo.CLARO))
