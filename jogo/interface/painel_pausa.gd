class_name PainelPausa
extends PanelContainer
## Pausa: continuar, ajustes, rever o ataque, relatorio, teste de velocidade e fazenda nova.

signal fechou
signal mudou(chave: StringName, valor: Variant)
signal pediu_relatorio
signal pediu_teste
signal pediu_replay
signal pediu_recomeco
signal pediu_amostra

const LARGURA := 1190.0
const FIGURAS := {&"som": "som", &"musica": "musica", &"grafico": "estrela", &"passos": "mover", &"poses": "relogio", &"tremor": "tremor", &"joystick": "joystick", &"joystick_tamanho": "joystick"}

var _grupos: Dictionary[StringName, Array] = {}
var _copiar: Button
var _apagar: Button
var _replay: Button
var _continuar: Button
var amostra: Button


func montar(opcoes: Opcoes) -> void:
	add_theme_stylebox_override(&"panel", VilaPecas.caixa(Estilo.CREME, 40, 10, 26))
	material = VilaPecas.massa()
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	var c := VilaPecas.coluna(14)
	c.custom_minimum_size.x = LARGURA
	add_child(c)
	var topo := VilaPecas.linha(14)
	c.add_child(topo)
	topo.add_child(Estilo.icone("pausa", 66))
	topo.add_child(Estilo.rotulo("Pausa", 44))
	var versao := Estilo.rotulo("versão %s" % ProjectSettings.get_setting("application/config/version"), 24, Estilo.CLARO)
	versao.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	versao.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	topo.add_child(versao)
	_continuar = VilaPecas.botao("Continuar", "tocar", Estilo.VERDE, 300, 36)
	_continuar.pressed.connect(_sair)
	topo.add_child(_continuar)
	var papel := VilaPecas.mancha(VilaPecas.TRIGO, 34, 14)
	c.add_child(papel)
	var v := VilaPecas.coluna(8)
	papel.add_child(v)
	var filas: Array[HBoxContainer] = []
	for o: Array in Opcoes.LISTA:
		while filas.size() <= o[5]:
			filas.append(VilaPecas.linha(8))
			v.add_child(filas[-1])
		_opcao(filas[o[5]], o, opcoes.valores[o[0]])
	var fim := VilaPecas.linha(12)
	c.add_child(fim)
	_replay = _tarefa(fim, "replay", "Rever o ataque")
	_replay.pressed.connect(pediu_replay.emit)
	amostra = _tarefa(fim, "casinha_passaro" if not Amostra.aberta() else "sair", "Ver uma vila pronta" if not Amostra.aberta() else "Voltar para a minha fazenda")
	amostra.pressed.connect(pediu_amostra.emit)
	_copiar = _tarefa(fim, "livro", "Copiar relatório")
	_copiar.pressed.connect(func() -> void: pediu_relatorio.emit(); _dizer(_copiar, "Copiado! É só colar"))
	_tarefa(fim, "rapido", "Teste de velocidade").pressed.connect(pediu_teste.emit)
	_apagar = _tarefa(fim, "nova", "Fazenda nova")
	_apagar.pressed.connect(pediu_recomeco.emit)
	_apagar.visible = not Amostra.aberta()     # recomecar mexe na fazenda de verdade: so de dentro dela


## Um ajuste: a figura, o nome e as escolhas, uma do lado da outra.
func _opcao(l: HBoxContainer, o: Array, valor: Variant) -> void:
	if l.get_child_count() > 0:
		var folga := Control.new()
		folga.custom_minimum_size.x = 22
		l.add_child(folga)
	l.add_child(Estilo.icone(FIGURAS.get(o[0], "estrela"), 46))
	var r := Estilo.rotulo(o[1], 27)
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(r)
	var botoes: Array[Button] = []
	for i in o[2].size():
		var b := VilaPecas.cartao(Vector2(96 if o[2][i].length() < 3 else 146 if o[2][i].length() < 12 else 204, 86), VilaPecas.PAPEL, 30)
		b.mouse_filter = Control.MOUSE_FILTER_STOP
		var nome := VilaPecas.ao_meio(Estilo.rotulo(o[2][i], 27))
		nome.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		b.add_child(VilaPecas.cheio(nome, Vector4(0, 0, 0, 6)))
		b.pressed.connect(func() -> void:
			_marcar(o[0], i)
			VilaPecas.pular(b, 1.06)
			mudou.emit(o[0], o[3][i]))
		l.add_child(b)
		botoes.append(b)
	_grupos[o[0]] = botoes
	_marcar(o[0], (o[3] as Array).find(valor))


func _tarefa(pai: Control, figura: String, nome: String) -> Button:
	var b := VilaPecas.cartao(Vector2(0, 104), VilaPecas.PAPEL, 30)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_STOP
	var l := VilaPecas.linha(10, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(VilaPecas.cheio(l, Vector4(14, 2, 14, 10)))
	l.add_child(Estilo.icone(figura, 62))
	var t := VilaPecas.texto(nome, 26, Estilo.TINTA, 120)
	t.name = "T"
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(t)
	pai.add_child(b)
	return b


static func _dizer(b: Button, texto: String) -> void:
	(b.get_child(0).get_node(^"T") as Label).text = texto


func abrir(tem_replay := false) -> void:
	_replay.visible = tem_replay
	_dizer(_copiar, "Copiar relatório")
	reset_size()
	VilaPecas.entrar(self)


func _sair() -> void:
	VilaPecas.sair(self, func() -> void:
		show()
		fechou.emit())


func marcar(chave: StringName, valor: Variant) -> void:
	for o: Array in Opcoes.LISTA:
		if o[0] == chave:
			_marcar(chave, (o[3] as Array).find(valor))


func _marcar(chave: StringName, qual: int) -> void:
	for i in _grupos[chave].size():
		VilaPecas.pintar_cartao(_grupos[chave][i], VilaPecas.MEL if i == qual else VilaPecas.PAPEL, 30, Estilo.CORAL if i == qual else Color.TRANSPARENT)
