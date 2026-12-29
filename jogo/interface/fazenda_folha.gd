class_name FazendaFolha
extends VilaTela
## A folha de massa das telas da fazenda: titulo com a foto da coisa, moedas que contam, o X e as abas do lado direito.
## O meio do alto fica livre: e ali que o recado aparece.

const LARGURA := 150.0                          ## das abas

var fecha: Button
var cabeca := VilaPecas.linha(14)               ## entre o titulo e as moedas
var corpo := Control.new()
var folha: PanelContainer
var abas: Dictionary[StringName, Button] = {}
var aba := &""
var titulo: Label
var moedas: PanelContainer
var figura: TextureRect
var _cores: Dictionary[StringName, Color] = {}
var _mostra := 0.0                              ## moedas na tela, correndo atras das de verdade


## `lista` das abas: [[chave, nome, figura, cor]]
func fazer(nome: String, foto: String, lista := []) -> void:
	set_process(false)
	folha = VilaPecas.painel(Estilo.CREME, 0, 40, 11)
	area.add_child(VilaPecas.cheio(folha, Vector4(0, 0, LARGURA - 6 if not lista.is_empty() else 0.0, 0)))
	if not lista.is_empty():
		var lado := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)
		area.add_child(lado)
		area.move_child(lado, 0)
		lado.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
		lado.offset_left = -LARGURA
		for x: Array in lista:
			lado.add_child(_aba(x))
	var m := MarginContainer.new()
	for l: String in ["left", "right"]:
		m.add_theme_constant_override("margin_" + l, 26)
	m.add_theme_constant_override(&"margin_top", 12)
	m.add_theme_constant_override(&"margin_bottom", 18)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	folha.add_child(m)
	var v := VilaPecas.coluna(12)
	m.add_child(v)
	var topo := VilaPecas.linha(14)
	topo.custom_minimum_size.y = 96
	v.add_child(topo)
	figura = Estilo.icone(foto, 92)
	topo.add_child(figura)
	titulo = Estilo.rotulo(nome, 42)
	topo.add_child(titulo)
	cabeca.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cabeca.alignment = BoxContainer.ALIGNMENT_END
	topo.add_child(cabeca)
	moedas = PanelContainer.new()
	moedas.add_theme_stylebox_override(&"panel", VilaPecas.liso(VilaPecas.TRIGO, 34, 14))
	moedas.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := VilaPecas.linha(8)
	l.name = "L"
	l.add_child(Estilo.icone("moeda", 48))
	var t := Estilo.rotulo("0", 34)
	t.name = "T"
	t.custom_minimum_size.x = 60
	l.add_child(t)
	moedas.add_child(l)
	topo.add_child(moedas)
	fecha = VilaPecas.redondo("fechar", Estilo.CORAL, 96, 0.5)
	fecha.pressed.connect(sair)
	topo.add_child(fecha)
	corpo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(VilaPecas.esticar(corpo))
	mundo.mudou_bolsa.connect(func() -> void: if visible: ao_mudar())


func abrir(d := {}) -> void:
	super(d)
	_mostra = mundo.economia.moedas
	_escrever_moedas()
	VilaPecas.entrar(area)


## A bolsa mudou com a tela aberta.
func ao_mudar() -> void:
	set_process(true)


func trocar(qual: StringName) -> void:
	aba = qual
	for k in abas:
		var ligada := k == qual
		for e: StringName in [&"normal", &"hover", &"pressed"]:
			var s := VilaPecas.caixa(Estilo.CREME if ligada else _cores[k].lerp(Estilo.CREME, 0.35), 32, 7, 0)
			s.corner_radius_top_left = 0
			s.corner_radius_bottom_left = 0
			s.expand_margin_left = 10.0 if ligada else 0.0
			s.shadow_size = 0 if ligada else 5
			abas[k].add_theme_stylebox_override(e, s)
		abas[k].z_index = 1 if ligada else 0


func onde_moedas() -> Vector2:
	return (moedas.get_node(^"L").get_child(0) as Control).get_global_rect().get_center()


## Da um pulinho nas moedas: chegou mais.
func pingar() -> void:
	VilaPecas.pular(moedas, 1.1)


## O numero corre ate o valor de verdade, sem nunca parar antes.
func _process(delta: float) -> void:
	var alvo := float(mundo.economia.moedas)
	var falta := alvo - _mostra
	if absf(falta) < 1.0:
		_mostra = alvo
		set_process(false)
	else:
		_mostra += signf(falta) * minf(absf(falta), maxf(absf(falta) * 9.0, 40.0) * delta)
	_escrever_moedas()


func _escrever_moedas() -> void:
	(moedas.get_node(^"L/T") as Label).text = milhar(int(_mostra))


## 12480 -> 12.480
static func milhar(n: int) -> String:
	var t := str(absi(n))
	for i in range(t.length() - 3, 0, -3):
		t = t.insert(i, ".")
	return ("-" if n < 0 else "") + t


func _aba(x: Array) -> Button:
	var b := Estilo.com_som(Button.new(), "escolher")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(LARGURA, 128)
	b.material = VilaPecas.massa()
	var c := VilaPecas.coluna(-8, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(c, Vector4(0, 4, 0, 10)))
	var i := Estilo.icone(x[2], 76)
	i.name = "I"
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	c.add_child(i)
	c.add_child(VilaPecas.ao_meio(Estilo.rotulo(x[1], 26)))
	b.pressed.connect(func() -> void:
		if aba != x[0]:
			trocar(x[0]))
	abas[x[0]] = b
	_cores[x[0]] = Color(x[3])
	return b
