class_name VilaFamilia
extends Control
## Uma familia de vizinhos: a casa em 3D, quem ja mora nela, quanto fazem por dia, quanto fariam com jantar e com mais gente, e a obra que
## traz o proximo. Mora na pagina do vizinho, no caderno, e na conversa com ele. Quem abre chama mostrar(id); quem fecha, limpar().

signal pediu(o_que: StringName, dados: Dictionary) ## vai para outra tela
signal avisou(frase: String)

const PALCO := 0.4                              ## da largura: a casa na roda
const FOTO := 116.0

var mundo: Mundo
var id := ""
var aumentar: Button
var rostos: Array[Control] = []                 ## quem mora e as vagas, na ordem
var voo: Control                                ## a camada do que voa, da tela
var _palco: PecaPalco                           ## so nasce quando alguem abre a primeira familia
var _janela := Panel.new()
var _legenda: Label
var _lado := VilaPecas.coluna(10, BoxContainer.ALIGNMENT_CENTER)


func montar(de: Mundo, camada: Control) -> void:
	mundo = de
	voo = camada
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	VilaPecas.esticar(self)
	# a janela da roda: tudo dentro dela fica com os cantos redondos
	_janela.add_theme_stylebox_override(&"panel", VilaPecas.liso(Color("f3c98f"), 34))
	_janela.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	_janela.gui_input.connect(_girar)
	add_child(_janela)
	_janela.anchor_right = PALCO
	_janela.anchor_bottom = 1.0
	_janela.offset_right = -12
	_lado.anchor_left = PALCO
	_lado.anchor_right = 1.0
	_lado.anchor_bottom = 1.0
	_lado.offset_left = 12
	add_child(_lado)
	var chapa := VilaPecas.mancha(Color(VilaPecas.PAPEL, 0.94), 24, 8)
	(chapa.get_theme_stylebox(&"panel") as StyleBoxFlat).content_margin_left = 22
	(chapa.get_theme_stylebox(&"panel") as StyleBoxFlat).content_margin_right = 22
	chapa.name = "Legenda"
	_legenda = Estilo.rotulo("", 28)
	chapa.add_child(_legenda)
	add_child(chapa)
	chapa.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	chapa.anchor_left = PALCO * 0.5
	chapa.anchor_right = PALCO * 0.5
	chapa.grow_horizontal = Control.GROW_DIRECTION_BOTH
	chapa.grow_vertical = Control.GROW_DIRECTION_BEGIN
	chapa.offset_bottom = -14
	_janela.resized.connect(_medir)
	visibility_changed.connect(func() -> void:
		if _palco != null:
			_palco.ligar(is_visible_in_tree() and id != ""))


static func tem(mundo: Mundo, morador: String) -> bool:
	var m := mundo.ajustes.morador(morador)
	return m != null and m.especie != "" and mundo.vila.chegou(morador)


func mostrar(morador: String) -> void:
	id = morador
	if _palco == null:
		_palco = PecaPalco.new()
		_janela.add_child(_palco)
		_palco.montar()
		_palco.cresceu.connect(_dizer_da_casa)
	_medir()
	_palco.ligar(is_visible_in_tree())
	_encher()


func limpar() -> void:
	id = ""
	if _palco != null:
		_palco.ligar(false)
	rostos.clear()
	aumentar = null
	VilaPecas.esvaziar(_lado)


func _medir() -> void:
	_lado.add_theme_constant_override(&"separation", int(clampf(10.0 + (size.y - 490.0) * 0.07, 10.0, 34.0))) # folha mais alta, respiro maior
	if _palco != null and _janela.size.x > 1.0:
		_palco.olhar(Rect2(Vector2(6, 16), _janela.size - Vector2(12, 92)))


func _girar(e: InputEvent) -> void:
	if _palco == null:
		return
	if e is InputEventScreenDrag:
		_palco.girar(e.relative.x)
	elif e is InputEventScreenTouch and not e.pressed:
		_palco.soltar()


func _dizer_da_casa(com_mais_um: bool) -> void:
	var m := mundo.ajustes.morador(id)
	if m != null:
		_legenda.text = "Com mais um quarto" if com_mais_um else "Casa %s %s" % [m.de, m.chama]


# ------------------------------------------------------------------ o que se le
## A especie, quantos sao, se jantaram, e o que isso da: {especie, faz, n, comeu, dobro, hoje, jantando, com_mais}
static func conta(mundo: Mundo, morador: String) -> Dictionary:
	var e: String = mundo.ajustes.morador(morador).especie
	var f: Dictionary = Ajustes.familias()[e]
	var n := mundo.vila.familia(morador)
	var comeu: bool = mundo.vila.estado[morador].comeu
	var vezes := 2 if mundo.dia_de_cancao() else 1
	return {especie = e, faz = f.faz, trabalho = f.trabalho, n = n, comeu = comeu, dobro = vezes == 2, hoje = n * int(f.cada[1 if comeu else 0]) * vezes,
		jantando = n * int(f.cada[1]) * vezes, com_mais = (n + 1) * int(f.cada[1 if comeu else 0]) * vezes, cabem = (f.parentes as Array).size() + 1}


func _encher() -> void:
	rostos.clear()
	aumentar = null
	VilaPecas.esvaziar(_lado)
	var m := mundo.ajustes.morador(id)
	var c := conta(mundo, id)
	var completa := not mundo.vila.pode_crescer(id)
	var em_obra := mundo.empreitada.tem(&"casa", id)
	_palco.mostrar_casa(id, c.n, not completa and not em_obra)
	_dizer_da_casa(false)
	_lado.add_child(_gente(m, c, completa))
	_lado.add_child(_por_dia(m, c, completa))
	if completa:
		_lado.add_child(_todos_aqui(m))
	elif em_obra:
		_lado.add_child(_na_obra())
	else:
		_a_obra()


## Quem mora na casa, cada um com o nome num paninho da cor da roupa, e as vagas de quem ainda vem.
func _gente(m: Morador, c: Dictionary, completa: bool) -> Control:
	var l := VilaPecas.linha(4, BoxContainer.ALIGNMENT_CENTER)
	for i in int(c.cabem):
		var v := VilaPecas.coluna(-10, BoxContainer.ALIGNMENT_CENTER)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_child(v)
		var mora: bool = i < int(c.n)
		var r := VilaPecas.retrato(m, FOTO) if i == 0 else (VilaPecas.retrato_parente(c.especie, i - 1, FOTO) if mora else VilaPecas.vaga(FOTO))
		r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(r)
		rostos.append(r)
		var p: Dictionary = Ajustes.familias()[c.especie].parentes[i - 1] if i > 0 else {}
		var cor := Color(p.cor) if i > 0 else Color(Vizinho.ficha_de(id).get("roupa", m.cor))
		var pano := VilaPecas.ficha((m.chama if i == 0 else p.nome) if mora else "vazio", 26, Color.WHITE if mora else Estilo.CLARO,
			cor.darkened(clampf((cor.get_luminance() - 0.3) * 1.1, 0.0, 0.5)) if mora else Estilo.CREME.darkened(0.07))
		pano.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(pano)
		if completa:
			VilaPecas.entrar(r, i * 0.07, 0.7)
	return l


## O que sai por dia agora, e as duas maneiras de sair mais: jantar, e mais gente em casa.
func _por_dia(m: Morador, c: Dictionary, completa: bool) -> Control:
	var l := VilaPecas.linha(10)
	l.add_child(_quanto("Hoje saem" if c.hoje != 1 else "Hoje sai", c.faz, c.hoje, -1, VilaPecas.MEL, "vila_festa" if c.dobro else ""))
	if c.comeu:
		l.add_child(_quanto("%s jantou" % m.chama, "mesa", -1, -1, VilaPecas.TRIGO, "confirmar"))
	else:
		l.add_child(_quanto("Se %s jantar" % m.chama, c.faz, c.hoje, c.jantando, VilaPecas.TRIGO))
	if not completa:
		l.add_child(_quanto("Com mais um", c.faz, c.hoje, c.com_mais, VilaPecas.TRIGO))
	return l


## Uma ficha: a frase em cima; embaixo a figura e "4", ou "4 -> 6". Sem numero, so a figura com o visto.
func _quanto(frase: String, figura: String, de: int, para: int, cor: Color, marca := "") -> Control:
	var p := VilaPecas.mancha(cor, 28, 8)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(v)
	var t := VilaPecas.ao_meio(Estilo.rotulo(frase, 26, Estilo.CLARO))
	v.add_child(t)
	var l := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
	l.custom_minimum_size.y = 68
	v.add_child(l)
	var f := VilaPecas.item(figura, 64)
	f.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(f)
	if marca != "":
		var i := Estilo.icone(marca, 32)
		f.add_child(i)
		i.position = Vector2(40, 34)
		i.size = Vector2(32, 32)
	if de >= 0:
		l.add_child(Estilo.rotulo(str(de), 40 if para < 0 else 34, Estilo.TINTA if para < 0 else Estilo.CLARO))
	if para >= 0:
		var s := Estilo.icone("seta", 30)
		s.modulate = VilaPecas.MADEIRA
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(s)
		l.add_child(Estilo.rotulo(str(para), 42, Estilo.VERDE.darkened(0.25)))
	return p


## O que a obra pede e o botao. O que falta, em palavras, embaixo.
func _a_obra() -> void:
	var obra := mundo.vila.proxima_obra(id)
	var nao := mundo.por_que_nao_aumentar(id)
	if not mundo.vila.chegou(Empreitada.QUEM):
		var no_portao := mundo.vila.esperando == Empreitada.QUEM
		var cartao := VilaObras.cartao(mundo, "É com o Mestre João" if no_portao else "Aumentar é com o Mestre João", "Está no portão." if no_portao else VilaObras.quando_vem(mundo), 104)
		_lado.add_child(cartao)
		if no_portao:                           # o passo e um so: a casa dele
			var casa := VilaPecas.botao("Pôr a\ncasa dele", "casa_joao", Estilo.VERDE, 250, 30)
			(casa.get_node(^"L/T") as Label).add_theme_constant_override(&"line_spacing", -12)
			casa.name = "Casa"
			casa.custom_minimum_size.y = 104
			casa.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			casa.pressed.connect(pediu.emit.bind(&"construir", {aba = "vila", id = "casa_joao"}))
			cartao.get_child(0).add_child(casa)
		return
	var p := VilaPecas.mancha(VilaPecas.TRIGO, 30, 10)
	_lado.add_child(p)
	var l := VilaPecas.linha(12, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(l)
	var estreita := _lado.size.x < 660          # a bandeja da conversa
	var c := VilaPecas.conta(mundo.economia, int(obra.moedas), obra.custa, 76 if estreita else 88)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(c)
	aumentar = VilaPecas.botao("Aumentar\na casa", "obra", Estilo.VERDE, 214 if estreita else 236, 30)
	(aumentar.get_node(^"L/T") as Label).add_theme_constant_override(&"line_spacing", -12)
	aumentar.custom_minimum_size.y = 104
	VilaPecas.acender(aumentar, nao == "", Estilo.VERDE)
	aumentar.pressed.connect(_aumentar)
	l.add_child(aumentar)
	var quando := "Fica pronta em um dia, e chega mais um da família."
	if not mundo.empreitada.fila.is_empty():
		quando = "Entra na fila do João. Na vez dela, leva um dia."
	elif not Calendario.festa(mundo.relogio.dia + 1).is_empty(): # em dia de festa ele nao trabalha
		quando = "Amanhã é festa: fica pronta em dois dias."
	_lado.add_child(VilaPecas.ao_meio(VilaPecas.texto(nao if nao != "" else quando, 27,
		Estilo.CORAL.darkened(0.2) if nao != "" else Estilo.CLARO, -1)))


func _aumentar() -> void:
	var nao := mundo.por_que_nao_aumentar(id)
	var de := aumentar.get_global_rect().get_center() - Vector2(260, 0)
	if not mundo.aumentar(id):
		VilaPecas.negar(aumentar)
		avisou.emit(nao if nao != "" else "Agora não deu. Tente de novo.")
		return
	Som.tocar("construir")
	var casa := _janela.get_global_rect().get_center()
	for x: String in ["madeira", "pedra", "tijolo"]:
		VilaPecas.voar(voo, x, de, casa, 2, 76)
	_palco.comemorar()
	_encher()


## O Joao ja sabe: quanto falta, e se tem coisa antes.
func _na_obra() -> Control:
	var i := VilaObras.lugar(mundo, &"casa", id)
	var s := mundo.empreitada.servico(i)
	var v := VilaPecas.coluna(8)
	v.add_child(VilaObras.cartao(mundo, VilaObras.falta(s.get("dias", 0)),
		(VilaObras.fazendo(mundo) if i == 0 else "Começa depois de: %s." % VilaObras.nome(mundo, mundo.empreitada.fila[i - 1])), 104))
	if s.get("feito", 0.0) > 0.0:
		v.add_child(VilaPecas.barra(s.feito, 38))
	return v


func _todos_aqui(m: Morador) -> Control:
	var p := VilaPecas.mancha(VilaPecas.MEL, 32, 14)
	var l := VilaPecas.linha(16, BoxContainer.ALIGNMENT_CENTER)
	p.add_child(l)
	l.add_child(Estilo.icone("vila_coracao", 84))
	var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
	l.add_child(v)
	v.add_child(Estilo.rotulo("A família inteira está em casa!", 34))
	v.add_child(Estilo.rotulo("Ninguém mais precisa morar longe %s %s." % ["da" if m.de == "da" else "do", m.chama], 27, Estilo.CLARO))
	return p
