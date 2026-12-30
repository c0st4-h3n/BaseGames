class_name PainelLaboratorio
extends FazendaFolha
## O caminho das descobertas. Tres trilhas de massa: a cozinha e o que a vila rende, a agua, e a defesa. Cada parada e uma pesquisa;
## tocar nela mostra, no papel do lado, o que ela libera e o que falta levar.

const CALMA := 0.5                              ## segundos em que o botao recem-trocado ignora o toque que era para o de antes
const PAPEL := 372.0                            ## a coluna da direita
const NO := 138.0
## Onde fica cada parada: x de 0 a 1 na largura do mapa, fileira (0 ou 1) e um empurraozinho em y, para nao parecer tabela.
## Quatro em cima e cinco embaixo: cada fileira se espalha na largura toda, e nao sobra buraco.
const LUGAR := {"forno": [0.125, 0, 6], "esteira": [0.375, 0, -12], "queijeira": [0.625, 0, 10], "tear": [0.875, 0, -8],
	"tacho": [0.1, 1, 10], "irrigador": [0.3, 1, -10], "esguicho": [0.5, 1, 8], "virote": [0.7, 1, -8], "isca": [0.9, 1, 10]}
const TRILHAS := [[0, 0.0, 1.0, "ffe9c4"], [1, 0.0, 0.6, "d9ecf5"], [1, 0.6, 1.0, "f8d9cb"]] ## fileira, de x, ate x, cor

var _mapa := Control.new()
var _linhas := Trilha.new()
var _nos: Dictionary[String, Dictionary] = {}   ## pesquisa -> {botao, foto, sinal, nome}
var _escolhida := ""
var _foto: TextureRect
var _nome: Label
var _texto: Label
var _custo := VilaPecas.linha(14, BoxContainer.ALIGNMENT_CENTER)
var _dica: Label
var _pesquisar: Button
var _pisca: Tween
var _calma := Timer.new()


func montar(de: Mundo) -> void:
	super(de)
	fazer("Laboratório", "pesquisa")
	moedas.hide()
	_calma.one_shot = true
	add_child(_calma)
	var l := VilaPecas.linha(18)
	corpo.add_child(VilaPecas.cheio(l))
	_mapa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(VilaPecas.esticar(_mapa))
	_mapa.resized.connect(_arrumar_mapa)
	_mapa.add_child(VilaPecas.cheio(_linhas))
	for p in mundo.ajustes.pesquisas:
		_no(p)
	var papel := VilaPecas.painel(VilaPecas.PAPEL, 18, 34, 7)
	papel.custom_minimum_size.x = PAPEL
	l.add_child(papel)
	var v := VilaPecas.coluna(4)
	papel.add_child(v)
	var cima := VilaPecas.linha(10)
	v.add_child(cima)
	_foto = Estilo.icone("forno", 106)
	cima.add_child(_foto)
	_nome = VilaPecas.texto("", 32, Estilo.TINTA, PAPEL - 156)
	_nome.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cima.add_child(_nome)
	_texto = VilaPecas.ao_meio(VilaPecas.texto("", 24, Estilo.CLARO, PAPEL - 40))
	v.add_child(_texto)
	var meio := VilaPecas.coluna(2, BoxContainer.ALIGNMENT_CENTER)
	meio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(meio)
	meio.add_child(_custo)
	_dica = VilaPecas.ao_meio(VilaPecas.texto("", 24, Estilo.CLARO, PAPEL - 40))
	meio.add_child(_dica)
	_pesquisar = VilaPecas.botao("Pesquisar", "pesquisa", Estilo.VERDE, int(PAPEL - 40), 33)
	_pesquisar.pressed.connect(_ao_pesquisar)
	v.add_child(_pesquisar)


func abrir(d := {}) -> void:
	super(d)
	var melhor := _escolhida if _escolhida != "" and not _feita(_escolhida) else ""
	for p in mundo.ajustes.pesquisas:           # a primeira que da para fazer; senao a primeira que falta
		if mundo.pode_pesquisar(p.id):
			melhor = p.id
			break
		if melhor == "" and not _feita(p.id) and _aberta(p):
			melhor = p.id
	_escolhida = melhor if melhor != "" else mundo.ajustes.pesquisas[-1].id
	_calma.start(CALMA)                         # ele nasce embaixo do dedo que apertou o botao grande
	atualizar()


func ao_mudar() -> void:
	atualizar()


func limpar() -> void:
	super()
	if _pisca:
		_pisca.kill()


func _feita(id: String) -> bool:
	return mundo.economia.sabe.get(id, false)


func _aberta(p: Pesquisa) -> bool:
	return p.antes == "" or _feita(p.antes)


# ------------------------------------------------------------------ o caminho
func _no(p: Pesquisa) -> void:
	var b := Estilo.com_som(Button.new(), "escolher")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(NO, NO)
	b.size = b.custom_minimum_size
	b.material = VilaPecas.massa()
	b.pressed.connect(_escolher.bind(p.id))
	_mapa.add_child(b)
	var foto := Estilo.icone(p.icone, NO - 30)
	b.add_child(VilaPecas.cheio(foto, Vector4(15, 11, 15, 19)))
	var sinal := Estilo.icone("confirmar", 48)
	b.add_child(sinal)
	sinal.position = Vector2(NO - 44, NO - 52)
	sinal.size = Vector2(48, 48)
	var nome := VilaPecas.ao_meio(Estilo.rotulo(p.nome if p.nome.length() < 12 else p.nome.get_slice(" ", 0), 25))
	_mapa.add_child(nome)
	_nos[p.id] = {botao = b, foto = foto, sinal = sinal, nome = nome}


func _meio(id: String) -> Vector2:
	var x: Array = LUGAR[id]
	return Vector2(x[0] * _mapa.size.x, (x[1] + 0.5) * _mapa.size.y * 0.5 - 16.0 + x[2])


func _arrumar_mapa() -> void:
	_linhas.trechos.clear()
	_linhas.manchas.clear()
	var passo := Vector2(_mapa.size.x / 5.0, _mapa.size.y / 2.0)
	for t: Array in TRILHAS:
		_linhas.manchas.append([Rect2(t[1] * _mapa.size.x + 5.0, t[0] * passo.y + 5.0, (t[2] - t[1]) * _mapa.size.x - 10.0, passo.y - 10.0), Color(t[3])])
	for p in mundo.ajustes.pesquisas:
		var c := _meio(p.id)
		var x := _nos[p.id]
		(x.botao as Control).position = c - Vector2.ONE * NO * 0.5
		var l: Label = x.nome
		l.size = Vector2(passo.x, 34)
		l.position = Vector2(c.x - passo.x * 0.5, c.y + NO * 0.5 + 1.0)
		if p.antes != "":
			_linhas.trechos.append([_meio(p.antes), c, p.antes])
	_linhas.queue_redraw()


func _escolher(id: String) -> void:
	_escolhida = id
	atualizar()
	VilaPecas.pular(_nos[id].botao, 1.1)
	VilaPecas.pular(_foto, 1.12)


# ------------------------------------------------------------------ mostrar
func atualizar() -> void:
	for p in mundo.ajustes.pesquisas:
		_pintar_no(p)
	_linhas.feitas = mundo.economia.sabe
	_linhas.queue_redraw()
	_mostrar_papel()
	_piscar()


func _pintar_no(p: Pesquisa) -> void:
	var x := _nos[p.id]
	var feita := _feita(p.id)
	var aberta := _aberta(p)
	var cor := Color("bfe3b4") if feita else (VilaPecas.PAPEL if aberta else VilaPecas.APAGADO.lightened(0.25))
	for e: StringName in [&"normal", &"hover", &"pressed"]:
		var s := Estilo.bola(cor.darkened(0.05) if e == &"pressed" else cor)
		s.border_color = cor.darkened(0.16)
		s.border_width_bottom = 9 if e != &"pressed" else 4
		s.shadow_color = Color(0.29, 0.2, 0.15, 0.28)
		s.shadow_size = 6
		s.shadow_offset = Vector2(0, 4)
		if p.id == _escolhida:
			s.set_border_width_all(7)
			s.border_color = Estilo.CORAL
		(x.botao as Button).add_theme_stylebox_override(e, s)
	(x.foto as Control).modulate = Color.WHITE if aberta else Color(1, 1, 1, 0.45)
	var sinal: TextureRect = x.sinal
	sinal.visible = feita or not aberta
	sinal.texture = Acervo.figura("confirmar" if feita else "cadeado")
	(x.nome as Label).add_theme_color_override(&"font_color", Estilo.TINTA if aberta else Estilo.CLARO)


## A que ja da para fazer respira de leve, para chamar.
func _piscar() -> void:
	if _pisca:
		_pisca.kill()
		_pisca = null
	var quais: Array[Control] = []
	for id in _nos:
		(_nos[id].foto as Control).scale = Vector2.ONE
		if mundo.pode_pesquisar(id):
			quais.append(_nos[id].foto)
	if quais.is_empty():
		return
	for c in quais:
		c.pivot_offset_ratio = Vector2(0.5, 0.6)
	_pisca = create_tween().set_loops()
	for alvo: float in [1.12, 1.0]:
		_pisca.tween_method(func(k: float) -> void:
			for c in quais:
				c.scale = Vector2.ONE * k, 2.12 - alvo, alvo, 0.55).set_trans(Tween.TRANS_SINE)


func _mostrar_papel() -> void:
	var p := mundo.ajustes.pesquisa(_escolhida)
	_foto.texture = Acervo.figura(p.icone)
	_nome.text = p.nome
	_texto.text = p.texto
	VilaPecas.esvaziar(_custo)
	_dica.text = ""
	_dica.add_theme_color_override(&"font_color", Estilo.CLARO)
	_pesquisar.show()
	if _feita(p.id):
		_custo.add_child(Estilo.icone("confirmar", 64))
		_custo.add_child(Estilo.rotulo("Descoberto!", 32, Estilo.VERDE.darkened(0.25)))
		var c := mundo.ajustes.construcao(p.icone)
		_pesquisar.visible = c != null and pediu.has_connections()
		VilaPecas.dizer(_pesquisar, "Construir")
		(_pesquisar.get_node(^"L/I") as TextureRect).texture = Acervo.figura("construir")
		VilaPecas.acender(_pesquisar, true, Estilo.VERDE)
		return
	VilaPecas.dizer(_pesquisar, "Pesquisar")
	(_pesquisar.get_node(^"L/I") as TextureRect).texture = Acervo.figura("pesquisa")
	if not _aberta(p):
		var antes := mundo.ajustes.pesquisa(p.antes)
		_custo.add_child(Estilo.icone(antes.icone, 84))
		_dica.text = "Primeiro descubra: %s." % antes.nome.to_lower()
		VilaPecas.acender(_pesquisar, false, Estilo.VERDE)
		return
	var custo := mundo.custo(p.id)
	var falta := ""
	for id: String in custo:
		var n := mundo.economia.total(id)
		var quer: int = custo[id]
		var c := VilaPecas.coluna(-6)
		c.add_child(Estilo.icone(id, 80))
		c.add_child(VilaPecas.ao_meio(Estilo.rotulo("%d/%d" % [mini(n, 999), quer], 31, Estilo.VERDE.darkened(0.25) if n >= quer else Estilo.CORAL.darkened(0.12))))
		_custo.add_child(c)
		if falta == "" and n < quer:
			falta = id
	if falta != "":
		_dica.text = _de_onde(falta)
	VilaPecas.acender(_pesquisar, falta == "", Estilo.VERDE)


## Onde se arranja o que falta, em uma frase.
func _de_onde(id: String) -> String:
	var item := mundo.ajustes.itens()[id]
	if id == "raspa":
		return "Raspa é o que os Farelos deixam cair quando a defesa aguenta."
	if mundo.ajustes.cultivo(id) != null:
		return "%s dá na roça." % item.nome
	for r in mundo.ajustes.receitas:
		if r.sai == id:
			return "%s: quem faz é o %s." % [item.nome, mundo.ajustes.construcao(r.maquina).nome.to_lower()] if r.maquina != "queijeira" else "%s: quem faz é a queijeira." % item.nome
	if item.de != "":
		var m := mundo.ajustes.morador(item.de)
		if m.especie != "":                     # quem faz e a familia, no lugar de trabalho dela
			var lugar := mundo.ajustes.construcao(Ajustes.familias()[m.especie].trabalho).nome
			return "%s: sai da %s." % [item.nome, lugar] if mundo.vila.chegou(m.id) else "%s: quem faz ainda vai chegar na vila." % item.nome
		return "%s: %s %s deixa na banca da vila." % [item.nome, m.de.substr(1), m.chama] if mundo.vila.chegou(m.id) else "%s: quem faz ainda vai chegar na vila." % item.nome
	return item.para if item.grupo == "obra" else "Falta %s." % item.nome.to_lower()


# ------------------------------------------------------------------ descobrir
func _ao_pesquisar() -> void:
	if not _calma.is_stopped():
		return
	var p := mundo.ajustes.pesquisa(_escolhida)
	if _feita(p.id):
		ir(&"construir", {aba = ConstruirLoja.aba_de(mundo.ajustes.construcao(p.icone)), id = p.icone})
		return
	if not mundo.pode_pesquisar(p.id):
		VilaPecas.negar(_pesquisar)
		VilaPecas.pular(_dica, 1.08)
		return
	var custo := mundo.custo(p.id).duplicate()
	var de := _custo.get_global_rect().get_center()
	mundo.pesquisar(p.id)                       # o som e o recado sao da principal
	_calma.start(CALMA)
	atualizar()
	var no: Control = _nos[p.id].botao
	for id: String in custo:
		VilaPecas.voar(voo, id, de, no.get_global_rect().get_center(), mini(custo[id], 4), 72)
	VilaPecas.pular(_foto, 1.35)
	await get_tree().create_timer(0.5).timeout
	if not visible:
		return
	VilaPecas.pular(no, 1.3)
	_estrelar(no.get_global_rect().get_center())
	var atraso := 0.18
	for x in mundo.ajustes.pesquisas:           # o caminho anda ate as proximas
		if x.antes == p.id:
			var b: Control = _nos[x.id].botao
			get_tree().create_timer(atraso).timeout.connect(func() -> void: if visible: VilaPecas.pular(b, 1.22))
			atraso += 0.14
	_seguir_para(p.id)


## Depois de descobrir, o papel ja mostra a proxima que da para fazer. Sem nenhuma, fica na descoberta.
func _seguir_para(de: String) -> void:
	await get_tree().create_timer(1.3).timeout
	if not visible or _escolhida != de:
		return
	for p in mundo.ajustes.pesquisas:
		if mundo.pode_pesquisar(p.id):
			_escolher(p.id)
			_calma.start(CALMA)
			return


func _estrelar(onde: Vector2) -> void:
	var o := voo.get_global_transform().affine_inverse() * onde
	for i in 9:
		var f := Estilo.icone("estrela", 44)
		f.size = Vector2(44, 44)
		f.pivot_offset = f.size * 0.5
		f.position = o - f.size * 0.5
		voo.add_child(f)
		var t := f.create_tween().set_parallel()
		var a := TAU * i / 9.0
		t.tween_property(f, "position", f.position + Vector2.from_angle(a) * randf_range(100, 150), 0.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		t.tween_property(f, "rotation", randf_range(-2, 2), 0.6)
		t.tween_property(f, "scale", Vector2.ZERO, 0.25).set_delay(0.38)
		t.chain().tween_callback(f.queue_free)


## O chao do mapa: as tres manchas e as bolinhas de massa entre as paradas.
class Trilha extends Control:
	var trechos := []                           ## [de, para, pesquisa de onde sai]
	var manchas := []                           ## [Rect2, Color]
	var feitas := {}


	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE


	func _draw() -> void:
		for m: Array in manchas:
			draw_style_box(VilaPecas.liso(m[1], 44), m[0])
		for t: Array in trechos:
			var a: Vector2 = t[0]
			var b: Vector2 = t[1]
			var ok: bool = feitas.get(t[2], false)
			var dir := (b - a).normalized()
			var de := a + dir * (NO * 0.5 + 12.0)
			var ate := b - dir * (NO * 0.5 + 12.0)
			var n := maxi(2, int(de.distance_to(ate) / 24.0))
			for i in n + 1:
				var k := float(i) / n
				var p := de.lerp(ate, k) + Vector2(0, -sin(k * PI) * 10.0)
				draw_circle(p + Vector2(0, 2), 9.0, Color(0.29, 0.2, 0.15, 0.16))
				draw_circle(p, 8.0, Estilo.VERDE if ok else VilaPecas.PAPEL)
