class_name PainelManha
extends PanelContainer
## O resumo da manha depois de um ataque: quantos cairam, o que se perdeu, quem veio ajudar, e o replay.

signal fechou
signal quis_replay

const LARGURA := 960.0

var _titulo: Label
var _cairam := VilaPecas.mancha(VilaPecas.MEL, 30, 12)
var _perdas := VilaPecas.grade(2, 8)
var _ajuda := VilaPecas.linha(8, BoxContainer.ALIGNMENT_CENTER)
var _roca: Label
var _ver: Button
var _ir: Button


func montar() -> void:
	add_theme_stylebox_override(&"panel", VilaPecas.caixa(Estilo.CREME, 42, 10, 24))
	material = VilaPecas.massa()
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VilaPecas.coluna(9)
	c.custom_minimum_size.x = LARGURA
	add_child(c)
	_titulo = VilaPecas.ao_meio(Estilo.rotulo("", 42))
	c.add_child(_titulo)
	c.add_child(_cairam)
	_perdas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(_perdas)
	c.add_child(_ajuda)
	_roca = VilaPecas.ao_meio(VilaPecas.texto("", 23, Estilo.CLARO, LARGURA))
	c.add_child(_roca)
	var b := VilaPecas.linha(14)
	c.add_child(b)
	_ver = VilaPecas.botao("Ver o replay", "replay", VilaPecas.TRIGO, 0, 33)
	_ver.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ver.pressed.connect(quis_replay.emit)
	b.add_child(_ver)
	_ir = VilaPecas.botao("Cuidar da roça", "regador", Estilo.VERDE, 0, 33)
	_ir.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ir.pressed.connect(func() -> void:
		VilaPecas.sair(self, func() -> void:
			show()
			fechou.emit()))
	b.add_child(_ir)


## `socorro` e o que veio em `resumo.socorro`: os vizinhos que ajudaram. Pode faltar.
func abrir(e: Dictionary, ajustes: Ajustes, roca: String, socorro := {}) -> void:
	for x: Control in [_cairam, _perdas, _ajuda]:
		VilaPecas.esvaziar(x)
	var perdeu: int = e.plantas + e.maquinas + e.itens
	_titulo.text = "Os Ressecados passaram por aqui" if perdeu > 0 else ("Você segurou todos!" if e.cairam == e.vieram else "Ninguém estragou nada!")
	var l := VilaPecas.linha(14, BoxContainer.ALIGNMENT_CENTER)
	_cairam.add_child(l)
	l.add_child(Estilo.icone("farelo", 72))
	l.add_child(Estilo.rotulo("%d de %d caíram" % [e.cairam, e.vieram], 34))
	var raspas: int = e.get("raspas", e.cairam)
	if raspas > 0 and e.cairam > 0:
		l.add_child(VilaPecas.item("raspa", 72, "+%d" % raspas))
	if e.plantas > 0:
		_perda("planta_perdida", "Comeram %s" % _quantas(e.plantas, "planta", "plantas"), "os canteiros continuam seus")
	if e.maquinas > 0:
		_perda("maquina_rachada", "Racharam %s" % _quantas(e.maquinas, "máquina", "máquinas"), "%d raspas ou %d moedas%s" % [ajustes.conserto.raspa, ajustes.conserto.moedas, "" if e.maquinas == 1 else " cada"])
	if e.itens > 0:
		_perda("caixote", "Levaram %s" % _quantas(e.itens, "item", "itens"), "de dentro do caixote")
	var caidos: Array[String] = []
	if e.cercas > 0:
		caidos.append(_quantas(e.cercas, "cerca", "cercas"))
	if e.get("enfeites", 0) > 0:
		caidos.append(_quantas(e.enfeites, "enfeite", "enfeites"))
	if not caidos.is_empty():
		_perda("cerca" if e.cercas > 0 else "vaso", "Caíram %s" % " e ".join(caidos), "já está de pé" if e.cercas + e.get("enfeites", 0) == 1 else "já estão de pé")
	_perdas.visible = _perdas.get_child_count() > 0
	_mostrar_ajuda(socorro, ajustes)
	_roca.text = roca
	VilaPecas.dizer(_ver, "Ver o replay" if perdeu > 0 else "Rever a noite")
	reset_size()
	VilaPecas.entrar(self)


static func _quantas(n: int, uma: String, varias: String) -> String:
	return "%d %s" % [n, uma if n == 1 else varias]


func _perda(figura: String, texto: String, detalhe: String) -> void:
	var p := VilaPecas.mancha(VilaPecas.PAPEL, 26, 8)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_perdas.add_child(p)
	var l := VilaPecas.linha(10)
	p.add_child(l)
	l.add_child(Estilo.icone(figura, 66))
	var v := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	v.add_child(VilaPecas.texto(texto, 26, Estilo.TINTA, 340))
	v.add_child(Estilo.rotulo(detalhe, 22, Estilo.CLARO))


## Os rostos de quem veio, o que trouxeram de semente, e uma frase so.
func _mostrar_ajuda(socorro: Dictionary, ajustes: Ajustes) -> void:
	var nomes: Array[String] = []
	var sementes := {}
	for a: Dictionary in socorro.get("ajudas", []):
		var m := ajustes.morador(a.de)
		nomes.append(m.chama)
		if nomes.size() <= 5:
			_ajuda.add_child(VilaPecas.retrato(m, 72))
		for id: String in a.get("sementes", {}):
			sementes[id] = sementes.get(id, 0) + int(a.sementes[id])
	_ajuda.visible = not nomes.is_empty()
	if nomes.is_empty():
		return
	var quem := nomes[0] if nomes.size() == 1 else ("%s e %s" % [nomes[0], nomes[1]] if nomes.size() == 2 else "%s e mais %d" % [nomes[0], nomes.size() - 1])
	_ajuda.add_child(Estilo.rotulo(" %s %s" % [quem, "veio ajudar!" if nomes.size() == 1 else "vieram ajudar!"], 28))
	for id: String in sementes:
		_ajuda.add_child(VilaPecas.item("semente_" + id, 68, "+%d" % sementes[id]))
