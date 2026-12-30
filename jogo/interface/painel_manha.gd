class_name PainelManha
extends PanelContainer
## O resumo da manha depois de um ataque, para ler num relance: o que caiu e o que se perdeu em cartoes, o que a pessoa fez e quem
## da vila veio ajudar.

signal fechou
signal quis_replay

const LARGURA := 1180.0                         ## a noite cheia; a calma e mais estreita
const ESTREITA := 920.0
const CARTAO := Vector2(226, 172)
const OURO := Color("f7d063")
const AREIA := Color("fbe6c4")

var _titulo: Label
var _corpo: VBoxContainer
var _linhas := HBoxContainer.new()              ## os cartoes
var _gente := HBoxContainer.new()               ## voce ajudou, e quem da vila ajuda
var _roca: Label
var _ver: Button
var _pulo: Tween


func montar() -> void:
	add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 8, 30))
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	hide()
	# a altura de uma frase quebrada so se sabe depois de medir a largura: encolhe de volta quando souber
	minimum_size_changed.connect(func() -> void: reset_size.call_deferred())
	resized.connect(func() -> void: pivot_offset = size * 0.5)
	var c := VBoxContainer.new()
	_corpo = c
	c.add_theme_constant_override(&"separation", 14)
	c.custom_minimum_size.x = LARGURA
	add_child(c)
	_titulo = Estilo.rotulo("", 42)
	_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(_titulo)
	_linhas.alignment = BoxContainer.ALIGNMENT_CENTER
	_linhas.add_theme_constant_override(&"separation", 12)
	c.add_child(_linhas)
	_gente.add_theme_constant_override(&"separation", 12)
	c.add_child(_gente)
	_roca = Estilo.rotulo("", 26, Estilo.CLARO)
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


## `mundo` e para saber quem da vila esta ajudando; sem ele, so o ataque. `ajudas` sao as da vila nesta manha: o Joao sem obra cata material.
func abrir(e: Dictionary, ajustes: Ajustes, roca: String, mundo: Mundo = null, ajudas: Array = []) -> void:
	for caixa: Container in [_linhas, _gente]:
		for f in caixa.get_children():
			caixa.remove_child(f)
			f.queue_free()
	var perdeu: int = e.plantas + e.maquinas + e.itens
	var venceu: bool = e.get("venceu", false)
	_titulo.text = "O Grandão desmontou!" if venceu else "Os Ressecados passaram por aqui" if perdeu > 0 else "Você segurou todos!" if e.cairam == e.vieram else "Ninguém estragou nada!"
	if venceu:
		_cartao("grandao", "Vencido!", "e um troféu para a fazenda", OURO)
	var raspas: int = e.get("raspas", e.cairam)
	_cartao("farelo", "%d de %d" % [e.cairam, e.vieram], "caíram" + ("" if raspas == 0 else ": +1 raspa" if raspas == 1 else ": +%d raspas" % raspas))
	if e.plantas > 0:
		_cartao("planta_perdida", _quantas(e.plantas, "planta", "plantas"), "comida, o canteiro fica" if e.plantas == 1 else "comidas, os canteiros ficam")
	if e.maquinas > 0:
		_cartao("maquina_rachada", _quantas(e.maquinas, "máquina", "máquinas"), "%d raspas ou %d moedas%s" % [ajustes.conserto.raspa, ajustes.conserto.moedas, "" if e.maquinas == 1 else " cada"])
	if e.itens > 0:
		_cartao("caixote", _quantas(e.itens, "item", "itens"), "foi embora" if e.itens == 1 else "foram embora")
	var enfeites: int = e.get("enfeites", 0)
	if e.cercas > 0 or enfeites > 0:
		var n: int = e.cercas + enfeites
		_cartao("cerca" if e.cercas > 0 else "vaso", _quantas(n, "cerca", "cercas") if enfeites == 0 else _quantas(n, "enfeite", "enfeites") if e.cercas == 0 else "%d caídos" % n, "já está de pé" if n == 1 else "tudo de pé de novo")
	_ajudou(e, mundo)
	_vizinhos(ajustes, mundo)
	_o_joao(mundo, ajudas)
	_gente.visible = _gente.get_child_count() > 0
	var largura := LARGURA if _linhas.get_child_count() > 3 or _gente.get_child_count() > 1 else ESTREITA
	_corpo.custom_minimum_size.x = largura
	for f in _gente.get_children():             # a frase quebra na largura que sobra ao lado dos rostos
		var h := f.get_child(0)
		var rostos := h.get_child(0)
		var livre := (largura - 12.0 * (_gente.get_child_count() - 1)) / _gente.get_child_count() - 44.0
		(h.get_child(1).get_child(1) as Label).custom_minimum_size.x = livre - 78.0 - 56.0 * maxi(rostos.get_child_count() - 1, 0)
	_roca.text = roca
	_roca.visible = roca != ""
	_ver.text = "Ver o replay" if perdeu > 0 else "Rever a noite"
	show()
	reset_size()
	_entrar()


static func _quantas(n: int, uma: String, varias: String) -> String:
	return "%d\u00a0%s" % [n, uma if n == 1 else varias] # o numero nunca fica sozinho no fim da linha


# ------------------------------------------------------------------ as partes
func _cartao(icone: String, texto: String, detalhe: String, cor := AREIA) -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", Estilo.caixa(cor, 24, 5, 8))
	p.custom_minimum_size = CARTAO
	p.pivot_offset = CARTAO * 0.5
	_linhas.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", -4)
	p.add_child(v)
	v.add_child(Estilo.icone(icone, 78))
	var t := Estilo.rotulo(texto, 29)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var d := Estilo.rotulo(detalhe, 24, Estilo.CLARO)
	d.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	d.custom_minimum_size.x = CARTAO.x - 20.0
	d.add_theme_constant_override(&"line_spacing", -6)
	v.add_child(d)


## O que a pessoa fez, com as palavras dela na frente.
func _ajudou(e: Dictionary, mundo: Mundo) -> void:
	var fez: Array[String] = []
	if e.get("espantou", 0) > 0:
		fez.append("espantou %s" % _quantas(e.espantou, "Ressecado", "Ressecados"))
	if e.get("levantou", 0) > 0:
		fez.append("levantou %s" % _quantas(e.levantou, "cerca", "cercas"))
	if e.get("devolveu", 0) > 0:
		fez.append("salvou %s" % _quantas(e.devolveu, "item", "itens"))
	var recarregou: int = 0 if mundo == null else (mundo.foto.get("ajudas", []) as Array).filter(func(x: Array) -> bool: return str(x[1]) == "recarregar").size()
	if recarregou > 0 and fez.size() < 3:
		fez.append("recarregou uma besta" if recarregou == 1 else "fez %d\u00a0recargas" % recarregou)
	if e.get("ajudas", 0) <= 0 or fez.is_empty():
		return
	var ultimo: String = fez.pop_back()
	_faixa(["lanterna"], "Você ajudou!", _maiuscula(ultimo if fez.is_empty() else "%s e %s" % [", ".join(fez), ultimo]) + ".", OURO.lerp(Estilo.CREME, 0.35))


## Quem da vila ja esta ajudando a arrumar.
func _vizinhos(ajustes: Ajustes, mundo: Mundo) -> void:
	if mundo == null or mundo.vila.tarefas.is_empty():
		return
	var quem: Array = mundo.vila.tarefas.keys()
	var nomes := quem.map(func(id: String) -> String:
		var m := ajustes.morador(id)
		return "%s %s" % ["o" if m.de == "do" else "a", m.nome])
	var frase := ""
	if quem.size() == 1:
		frase = "%s já foi consertar a máquina rachada." % nomes[0] if mundo.vila.tarefas[quem[0]] != Grade.NADA else "%s veio ajudar." % nomes[0]
	elif quem.size() <= 3:
		frase = "%s e %s vieram ajudar." % [", ".join(nomes.slice(0, -1)), nomes[-1]]
	else:
		frase = "%s, %s e mais %d vieram ajudar." % [nomes[0], nomes[1], quem.size() - 2]
	var rostos := quem.filter(func(id: String) -> bool: return ResourceLoader.exists("res://interface/fotos/%s.png" % id)) # sem retrato, so a frase
	_faixa(rostos.slice(0, 3), "A vila veio junto", _maiuscula(frase), AREIA)


## A obra continua de manha: onde ele esta e quando acaba. Sem obra, o que ele catou. So quando sobra lugar.
func _o_joao(mundo: Mundo, ajudas: Array) -> void:
	if mundo == null or _gente.get_child_count() > 1:
		return
	if mundo.empreitada.fila.is_empty():
		for a: Dictionary in ajudas:
			if a.tipo == &"catou":
				_faixa(["joao", a.item], VilaObras.catou(mundo, a), "Está na banca, esperando você.", AREIA)
		return
	var s := mundo.empreitada.servico(0)
	_faixa(["joao"], "%s: %s" % [VilaObras.nome(mundo, s), VilaObras.falta(s.dias).to_lower()], "O Mestre João já voltou ao serviço.", AREIA)


static func _maiuscula(t: String) -> String:
	return t.left(1).to_upper() + t.substr(1)


func _faixa(rostos: Array, titulo: String, frase: String, cor: Color) -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", Estilo.caixa(cor, 24, 5, 16))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.size_flags_stretch_ratio = 1.0
	_gente.add_child(p)
	var h := HBoxContainer.new()
	h.add_theme_constant_override(&"separation", 12)
	p.add_child(h)
	var r := HBoxContainer.new()
	r.add_theme_constant_override(&"separation", -22)
	h.add_child(r)
	for id: String in rostos:
		r.add_child(Estilo.icone(id, 78))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", -4)
	h.add_child(v)
	v.add_child(Estilo.rotulo(titulo, 27))
	var f := Estilo.rotulo(frase, 24, Estilo.CLARO.darkened(0.15))
	f.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	f.add_theme_constant_override(&"line_spacing", -5)
	v.add_child(f)


## Entra com um pulinho, e os cartoes caem um atras do outro.
func _entrar() -> void:
	if _pulo:
		_pulo.kill()
	scale = Vector2.ONE * 0.85
	_pulo = create_tween()
	_pulo.tween_property(self, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for c: Control in _linhas.get_children():
		c.scale = Vector2.ONE * 0.01
		_pulo.tween_property(c, "scale", Vector2.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
