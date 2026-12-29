class_name VilaMomento
extends Control
## Um momento de festa: uma figura enorme que pula, uma frase e o que mudou. Amizade que sobe, mesa da festa cheia, terra que revive.

signal pronto

const CALMA := 0.7                              ## segundos, para o toque de quem lia nao pular a festa
const CABEM := 4

var _idade := 0.0
var _figura := Control.new()
var _bate := 0
var _dentro := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_END)


## `figura` fica no alto, no meio, com 270 de lado, saindo para fora do painel.
func montar(figura: Control, titulo: String, conteudo: Array, sim := "Que bom!") -> void:
	custom_minimum_size = Vector2(900, 0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var p := VilaPecas.painel(Estilo.CREME, 36, 48, 12)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	p.add_child(_dentro)
	var folga := Control.new()                  # onde a figura invade o painel
	folga.custom_minimum_size.y = 116
	folga.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dentro.add_child(folga)
	_dentro.add_child(VilaPecas.ao_meio(VilaPecas.texto(titulo, 40, Estilo.TINTA, 760)))
	for c: Control in conteudo:
		c.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_dentro.add_child(c)
	var ok := VilaPecas.botao(sim, "", Estilo.VERDE, 320, 34)
	ok.name = "Pronto"
	ok.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ok.pressed.connect(pronto.emit)
	_dentro.add_child(ok)
	_figura.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_figura)
	_figura.add_child(figura)
	figura.position = Vector2(-135, -270)
	p.minimum_size_changed.connect(_medir.bind(p))
	_medir(p)
	Compasso.bateu.connect(_bateu)


func _medir(p: Control) -> void:
	var alto := p.get_combined_minimum_size().y
	custom_minimum_size.y = alto + 130.0
	p.position = Vector2(0, 130)
	p.size = Vector2(900, alto)
	_figura.position = Vector2(450, 270)


func botao_pronto() -> Button:
	return _dentro.get_node(^"Pronto")


func da_para_fechar() -> bool:
	return _idade >= CALMA


func _process(delta: float) -> void:
	_idade += delta


## Bate em poses, como tudo que e de massa: aperta, estica e volta, duas vezes, e descansa. O pe fica no lugar.
func _bateu(_n: int) -> void:
	_bate += 1
	var forma: Array[Vector2] = [Vector2(1, 1), Vector2(1.1, 0.9), Vector2(0.93, 1.13), Vector2(1.05, 0.96), Vector2(1, 1)]
	var i := _bate % 16
	_figura.scale = forma[i] if i < 5 else (forma[i - 5] if i < 10 else Vector2.ONE)


# ------------------------------------------------------------------ os momentos
static func amizade(mundo: Mundo, id: String, nivel: int) -> VilaMomento:
	var m := mundo.ajustes.morador(id)
	var f := Control.new()
	var c := Estilo.icone("vila_coracao", 270)
	c.size = Vector2(270, 270)
	f.add_child(c)
	var r := VilaPecas.retrato(m, 150)
	r.position = Vector2(60, 34)
	f.add_child(r)
	var n := VilaPecas.ficha(str(nivel), 50, Color.WHITE, Estilo.CORAL.darkened(0.15))
	n.set_anchors_preset(Control.PRESET_TOP_LEFT)
	n.position = Vector2(196, 120)
	f.add_child(n)
	var l := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
	# o que muda na banca: e a razao de ser amigo
	var agora := Vila.rende(nivel, false)
	var titulo := ("%s gosta mais de você!" if nivel < 5 else "%s: amizade para a vida toda!") % m.chama
	var diz := ""
	if m.especie != "":                         # a familia nao poe na banca: a amizade abre a obra da casa
		if (Ajustes.familias()[m.especie].casa as Array).any(func(o: Dictionary) -> bool: return int(o.nivel) == nivel):
			l.add_child(novidade({tipo = "obra", id = "casa_" + id, nome = "Casa maior"}))
	elif agora > Vila.rende(nivel - 1, false):
		l.add_child(ganho(m.produz, agora, "Na banca, quando janta"))
	if id == Empreitada.QUEM and nivel == Mundo.FERRO:
		l.add_child(novidade({tipo = "presente", id = "machado", nome = "Machado de ferro"}))
		titulo = "Um machado de ferro para você!"
		diz = "Agora árvore grande e rochedo também caem na sua mão."
	var novas := mundo.vila.libera(id, nivel)
	var cabem := CABEM + 1 - l.get_child_count()
	for x in novas.slice(0, cabem):
		l.add_child(novidade(x, mundo))
	if novas.size() > cabem:
		l.add_child(Estilo.rotulo("+%d" % (novas.size() - cabem), 34, Estilo.CLARO))
	if l.get_child_count() == 0:                # todo nivel traz ao menos uma carta
		l.add_child(novidade({tipo = "carta", id = "vila_carta", nome = "Vem carta aí"}))
	var v := VilaMomento.new()
	v.montar(f, titulo, [l] if diz == "" else [VilaPecas.ao_meio(VilaPecas.texto(diz, 28, Estilo.CLARO, 800)), l])
	return v


## Cartaozinho de uma coisa que vem em quantidade.
static func ganho(item: String, n: int, legenda: String) -> Control:
	var b := VilaPecas.mancha(VilaPecas.MEL, 24, 10)
	var c := VilaPecas.coluna(0, BoxContainer.ALIGNMENT_CENTER)
	b.add_child(c)
	var i := VilaPecas.item(item, 86, "× %d" % n)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	c.add_child(i)
	c.add_child(VilaPecas.ao_meio(VilaPecas.texto(legenda, 24, Estilo.TINTA, 160)))
	return b


## Cartaozinho do que se ganhou o direito de fazer: {tipo, id, nome}. Com o `mundo`, a roupa aparece vestida na pessoa.
static func novidade(x: Dictionary, mundo: Mundo = null) -> Control:
	var c := VilaPecas.mancha(VilaPecas.TRIGO, 24, 8)
	var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
	c.add_child(v)
	var i: Control
	if x.tipo == "roupa" and mundo != null:
		i = CriarRetrato.new()
		i.montar(mundo, 112.0, x.id)
	else:
		i = Estilo.icone(x.id if VilaPecas.tem_figura(x.id) else {"receita": "forno", "roupa": "linha", "premio": "vila_festa"}.get(x.tipo, "vaso"), 78)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(i)
	v.add_child(VilaPecas.ao_meio(VilaPecas.texto(x.nome, 24, Estilo.TINTA, 142)))
	var tipo: String = {"receita": "receita", "roupa": "roupa", "premio": "prêmio", "carta": "amanhã", "obra": "com o João", "presente": ""}.get(x.tipo, "peça")
	if tipo != "":
		v.add_child(VilaPecas.ao_meio(Estilo.rotulo(tipo, 24, Estilo.CLARO)))
	return c
