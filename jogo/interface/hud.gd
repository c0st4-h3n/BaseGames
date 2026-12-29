class_name Hud
extends CanvasLayer
## O que fica na tela enquanto joga: direcional, botao de acao, barra, dia, moedas e avisos.
## So mostra e avisa o que foi tocado. Quem decide e a principal.

signal apertou                                  ## o dedo encostou no botao de acao
signal soltou
signal escolheu(id: String)
signal pausou
signal quis_construir
signal quis_caderno
signal apertou_segunda                          ## o botao pequeno, em cima do grande

const LER := 0.055                              ## segundos por letra de recado
const BOTAO := 200.0
const CASA := 108.0                             ## cada lugar da barra
const JUNTO := 10
const FERRAMENTAS: Array[String] = [Mira.ENXADA, Mira.MACHADO] ## vem primeiro na barra, e nao tem conta
const CABEM := 5                                ## casas a mostra; mais que isso, a barra rola
const VAO := 14                                 ## a mais entre as ferramentas e as sementes: sao duas coisas
const SEGUNDA := 118.0
const LARGO := 700.0                            ## o texto mais largo de dica e recado
const DA_ESTACAO := ["da Primavera", "do Verão", "do Outono", "do Inverno"]
const CHEGOU := ["Chegou a primavera!", "Chegou o verão!", "Chegou o outono!", "Chegou o inverno!"]
const TOPO := 104.0                             ## embaixo dos botoes de cima: aqui comeca aviso e dica

var mundo: Mundo
var raiz := Control.new()                       ## os paineis entram aqui, por cima de tudo
var direcional: VirtualJoystick
var _area := Control.new()
var _acao: Button
var _acao_icone: TextureRect
var _acao_nome: Label
var _acao_atual := ["", ""]
var _segunda: Button
var _segunda_icone: TextureRect
var _segunda_nome := Estilo.rotulo("", 24)
var _casas: Dictionary[String, Button] = {}
var _contas: Dictionary[String, PanelContainer] = {}
var _barra := HBoxContainer.new()
var _rola: ScrollContainer
var _estacao := -1                              ## de que estacao sao as sementes da barra
var _escolha := ""
var _construir: Button
var _caderno: Button
var _bolinha: Panel                             ## tem novidade no caderno
var _vistas: Dictionary[String, bool] = {}      ## novidades de quando abriu o caderno
var _anel: Anel
var _dia: Label
var _numero := -1
var _hoje: TextureRect                          ## feira ou festa
var _moedas: Label
var _mochila: Label
var _rumo := Rumo.new()
var _rumo_barra := Rumo.new()                   ## aponta o que tocar na barra
var _chegou: PanelContainer                     ## a estacao virou hoje: o nome dela e as sementes novas
var _avisos: VBoxContainer                      ## a dica
var _virou := false                             ## ainda falta mostrar
var _dica: PanelContainer
var _dica_texto: Label
var _frase_da_dica := ""
var _recado: PanelContainer
var _aviso: PanelContainer
var _aviso_texto: Label
var _fichas: HBoxContainer                      ## dia, moedas e mochila
var _lugar_do_aviso := Vector3.ZERO             ## de onde, ate onde e que largura: so muda de lugar quando isto muda
var _recado_texto: Label
var _cortina := ColorRect.new()
var _cortina_texto: Label
var _some: Tween
var _pulos: Dictionary[Control, Tween] = {}


func _ready() -> void:
	raiz.theme = Estilo.tema()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	var margem := Recorte.new()
	raiz.add_child(margem)
	raiz.add_child(_rumo)
	raiz.move_child(_rumo, 0)
	_rumo.hide()
	_rumo_barra.rotation = PI / 2
	_rumo_barra.hide()
	_area.add_child(_rumo_barra)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margem.add_child(_area)
	direcional = Estilo.direcional()
	_area.add_child(direcional)
	_fazer_topo()
	_fazer_barra()
	_fazer_acao()
	_fazer_avisos()
	_fazer_cortina()
	if mundo == null and get_parent() != null and get_parent().get(&"mundo") is Mundo:
		montar(get_parent().get(&"mundo"))      # ate a principal chamar


## De onde vem a estacao, as sementes e as novidades.
func montar(de: Mundo) -> void:
	if mundo == de:
		return
	mundo = de
	mundo.mudou_bolsa.connect(_ver_novidades)
	mundo.virou_dia.connect(func(r: Dictionary) -> void:
		_ver_novidades()
		_virou = r.get("nova_estacao", false)
		if _virou and _area.visible:
			_mostrar_estacao.call_deferred())
	_numero = -1
	_encher_barra()
	_ver_novidades()


# ------------------------------------------------------------------ mostrar
func mostrar_acao(icone: String, nome: String) -> void:
	if _acao_atual == [icone, nome]:
		return
	_acao_atual = [icone, nome]
	_acao_icone.texture = Acervo.figura(icone)
	_escrever_acao(nome)
	Estilo.pintar_redondo(_acao, Estilo.CORAL if nome != "" else Color("c9b79d"), BOTAO)
	_acao_icone.modulate.a = 1.0 if nome != "" else 0.45


## "Pedir ao Joao" nao cabe numa linha do botao redondo: vai em duas, e a figura sobe e encolhe para dar lugar.
func _escrever_acao(nome: String) -> void:
	var letra := _acao_nome.get_theme_font(&"font")
	var duas := " " in nome and letra.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x > BOTAO * 0.78
	var corte := nome.rfind(" ")
	_acao_nome.text = nome.left(corte) + "\n" + nome.substr(corte + 1) if duas else nome
	_acao_nome.offset_top = -100.0 if duas else -78.0
	_acao_nome.offset_bottom = -26.0 if duas else -30.0
	var lado := 84.0 if duas else 104.0
	_acao_icone.custom_minimum_size = Vector2(lado, lado)
	_acao_icone.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	for x: StringName in [&"offset_top", &"offset_bottom"]:
		_acao_icone.set(x, _acao_icone.get(x) - (42.0 if duas else 22.0))


## O que mais da para fazer com o mesmo alvo. Nome vazio esconde.
func mostrar_segunda(icone: String, nome: String) -> void:
	_segunda.visible = nome != "" and nome != _acao_atual[1]    # o grande ja faz isso
	if nome != "" and _segunda_nome.text != nome:
		_segunda_nome.text = nome
		_segunda_icone.texture = Acervo.figura(icone)


func mostrar_bolsa(e: Economia) -> void:
	if _moedas.text != _curto(e.moedas):
		_moedas.text = _curto(e.moedas)
		pular(_moedas)
	if _mochila.text != str(e.na_mochila()):
		_mochila.text = str(e.na_mochila())
		pular(_mochila)
	for id in _contas:
		_contar(id, e.sementes[id])


func _contar(id: String, n: int) -> void:
	var t := _contas[id].get_node(^"T") as Label
	t.text = str(n)
	t.add_theme_color_override(&"font_color", Estilo.TINTA if n > 0 else Estilo.CORAL.darkened(0.12))
	_casas[id].get_child(0).modulate.a = 1.0 if n > 0 else 0.45


## 1240, 12,4 mil, 1,2 mi: cabe sempre no mesmo lugar.
static func _curto(n: int) -> String:
	if n < 10000:
		return str(n)
	var v := n / 1000000.0 if n >= 1000000 else n / 1000.0
	var t := "%d" % v if v >= 100.0 else ("%.1f" % (floorf(v * 10.0) / 10.0)).replace(".", ",").trim_suffix(",0")
	return t + (" mi" if n >= 1000000 else " mil")


func mostrar_escolha(id: String) -> void:
	_escolha = id
	for k in _casas:
		if k in ["construir", "caderno"]:
			continue
		VilaPecas.pintar_cartao(_casas[k], VilaPecas.MEL if k == id else Estilo.CREME, 28, Estilo.CORAL if k == id else Color.TRANSPARENT)
	if _casas.has(id):
		pular(_casas[id].get_child(0))
		_rola.ensure_control_visible(_casas[id])
	elif id not in FERRAMENTAS and mundo != null:
		_sem_estacao.call_deferred()


## A estacao virou com uma semente dela na mao: pega a primeira que serve agora, ou a enxada.
func _sem_estacao() -> void:
	if mundo == null:
		return
	_encher_barra()                             # o dia pode ter virado antes de a barra saber
	if _casas.has(_escolha):
		return
	for c in mundo.da_estacao():
		if mundo.economia.sementes[c.id] > 0 and _casas.has(c.id):
			escolheu.emit(c.id)
			return
	escolheu.emit(Mira.ENXADA)


## "4 da Primavera": a mesma conta de dia em toda tela.
static func por_extenso(numero: int) -> String:
	return "%d %s" % [Calendario.dia_da_estacao(numero), DA_ESTACAO[Calendario.estacao(numero)]]


func mostrar_dia(numero: int, parte: float, noite: float) -> void:
	if numero != _numero:
		_numero = numero
		_dia.text = "%s · %s" % [Calendario.nome_do_dia(numero).left(3).capitalize(), por_extenso(numero)]
		var festa := not Calendario.festa(numero).is_empty()
		var feira := Calendario.feira(numero) and mundo != null and mundo.vila.estado.has("quati")
		_hoje.visible = festa or feira
		if _hoje.visible:
			_hoje.texture = Acervo.figura("vila_festa" if festa else "vila_feira")
		_encher_barra()
	_anel.mostrar(parte, noite)


## Bolinha no caderno enquanto houver novidade que a pessoa ainda nao viu.
func _ver_novidades() -> void:
	if mundo != null and _bolinha != null and _area.visible:
		_bolinha.visible = mundo.vila.novidades().any(func(n: Dictionary) -> bool: return not _vistas.has(_nome_da(n)))


func _nome_da(n: Dictionary) -> String:
	return "%d %s %s %s" % [mundo.relogio.dia, n.tipo, n.get("de", ""), n.get("item", n.get("i", ""))]


func _abriu_caderno() -> void:
	if mundo != null:
		_vistas.clear()
		for n in mundo.vila.novidades():
			_vistas[_nome_da(n)] = true
		_bolinha.hide()
	quis_caderno.emit()


## Frase da dica do comeco. Vazia esconde.
func dica(frase: String) -> void:
	_dica.visible = frase != ""
	if frase != "" and _frase_da_dica != frase:
		_frase_da_dica = frase
		_caber(_dica_texto, frase)
		pular(_dica)


## Aviso que fica: o ataque de hoje a noite. Vazio esconde.
func aviso(frase: String) -> void:
	_aviso.visible = frase != ""
	if frase != "" and _aviso_texto.text != frase:
		_aviso_texto.text = frase
		pular(_aviso, 1.08)
	_por_aviso()


## Na linha de cima, entre as fichas e os botoes, se couber: assim a dica fica longe do rosto de quem joga.
## Com muito dinheiro ou frase comprida ele desce, e a dica desce junto.
func _por_aviso() -> void:
	var de := _fichas.size.x + 14.0
	var ate := _caderno.position.x - 14.0
	var largo := _aviso.get_combined_minimum_size().x
	var chave := Vector3(de, ate, largo if _aviso.visible else 0.0)
	if chave == _lugar_do_aviso:
		return
	_lugar_do_aviso = chave
	var cabe := largo <= ate - de
	_aviso.size = _aviso.get_combined_minimum_size()
	_aviso.position = Vector2(clampf((_area.size.x - largo) * 0.5, de, ate - largo) if cabe else (_area.size.x - largo) * 0.5, 0.0 if cabe else TOPO)
	_avisos.offset_top = TOPO if cabe or not _aviso.visible else TOPO + _aviso.size.y + 10.0


## O alvo da dica saiu da tela: uma seta em volta do personagem diz para que lado ir. Tudo em pontos da tela.
func apontar_fora(alvo: Vector2, heroi: Vector2, ligada: bool) -> void:
	_rumo.visible = ligada and not Rect2(Vector2.ZERO, raiz.size).grow(-30).has_point(alvo)
	if _rumo.visible:
		var d := (alvo - heroi).normalized()
		_rumo.position = heroi + d * 165.0
		_rumo.rotation = d.angle()


## Aponta uma casa da barra, ou nenhuma.
func apontar_barra(id: String) -> void:
	_rumo_barra.visible = _casas.has(id)
	var em_cima := id in ["construir", "caderno"]               # em cima, a seta fica embaixo do botao e aponta para o alto
	_rumo_barra.rotation = -PI / 2 if em_cima else PI / 2
	if _rumo_barra.visible:
		var c := _casas[id]
		var sobe := 6.0 if Time.get_ticks_msec() / 350 % 2 == 0 else 0.0
		_rumo_barra.global_position = c.global_position + Vector2(c.size.x * 0.5, c.size.y + 48.0 + sobe if em_cima else -48.0 - sobe)


## Solta o que os dedos estavam segurando. Ao sair do app, nem todo aparelho avisa que o dedo levantou.
static func soltar_dedos() -> void:
	for i in 10:
		var e := InputEventScreenTouch.new()
		e.index = i
		e.pressed = false
		e.canceled = true
		Input.parse_input_event(e)
	Input.flush_buffered_events()


## Recado curto que some sozinho. Sem dizer quantos segundos, fica o tempo de ler.
func recado(frase: String, segundos := 0.0) -> void:
	segundos = segundos if segundos > 0.0 else maxf(2.6, frase.length() * LER)
	var folhas := _em_folhas(frase)
	_recado_texto.text = folhas[0]
	_por_recado()
	_recado.show()
	_recado.modulate.a = 1.0
	pular(_recado, 1.08)
	if _some:
		_some.kill()
	_some = create_tween()
	for i in folhas.size():
		if i > 0:
			_some.tween_callback(func() -> void:
				_recado_texto.text = folhas[i]
				_por_recado()
				pular(_recado, 1.05))
		_some.tween_interval(maxf(segundos * folhas[i].length() / "".join(folhas).length(), 2.6))
	_some.tween_property(_recado, "modulate:a", 0.0, 0.3)
	_some.tween_callback(_recado.hide)


## Manha cheia de novidade nao cabe num balao so: a frase vira folhas de ate 4 linhas, sem partir um assunto no meio.
func _em_folhas(frase: String) -> Array[String]:
	var folhas: Array[String] = [""]
	for assunto in frase.split("\n"):
		_caber(_recado_texto, assunto)
		if folhas[-1] == "":
			folhas[-1] = _recado_texto.text
		elif folhas[-1].count("\n") + _recado_texto.text.count("\n") + 2 > 4:
			folhas.append(_recado_texto.text)
		else:
			folhas[-1] += "\n" + _recado_texto.text
	return folhas


## Fecha a cortina, chama `no_escuro` e abre de novo.
func escurecer(frase: String, no_escuro: Callable) -> Signal:
	_cortina_texto.text = frase
	_cortina.modulate.a = 0.0
	_cortina.show()
	var t := create_tween()
	t.tween_property(_cortina, "modulate:a", 1.0, 0.45)
	t.tween_callback(no_escuro)
	t.tween_interval(0.7)
	t.tween_property(_cortina, "modulate:a", 0.0, 0.5)
	t.tween_callback(_cortina.hide)
	return t.finished


## Esconde os controles quando um painel abre, para nada ficar tocavel embaixo dele.
func mostrar_controles(sim: bool) -> void:
	if _area.visible and not sim:
		_recado.hide()                          # falava de outra coisa, e cairia em cima do que a tela nova diz no alto
	_area.visible = sim
	_por_recado()
	if sim:
		_ver_novidades()
		if _virou:
			_mostrar_estacao()


## A estacao nova: um cartao com o nome, as plantas que passam a dar e os enfeites que so vendem agora. Some sozinho, e nao pega toque.
func _mostrar_estacao() -> void:
	if not _virou or mundo == null:
		return
	_virou = false
	var e := Calendario.estacao(mundo.relogio.dia)
	var cor := Color(Calendario.da_estacao(mundo.relogio.dia).copa)
	VilaPecas.esvaziar(_chegou)
	VilaPecas.pintar_painel(_chegou, cor.lerp(Color.WHITE, 0.72), 36, 8, 14)
	var v := VilaPecas.coluna(0)
	_chegou.add_child(v)
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo(CHEGOU[e], 38)))
	var l := VilaPecas.linha(16, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(l)
	for c in mundo.da_estacao():
		var x := VilaPecas.coluna(-8)
		var foto := Estilo.icone(c.id, 80)
		foto.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		x.add_child(foto)
		x.add_child(VilaPecas.ao_meio(Estilo.rotulo(c.nome, 25)))
		l.add_child(x)
	v.add_child(VilaPecas.ao_meio(Estilo.rotulo("sementes novas no caixote", 25, Estilo.CLARO)))
	var enfeites := VilaPecas.linha(6, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(enfeites)
	for c in mundo.enfeites_da_estacao(e):
		enfeites.add_child(Estilo.icone(c.id, 62))
	var t := Estilo.rotulo("enfeites\nnovos", 25, Estilo.CLARO)
	t.add_theme_constant_override(&"line_spacing", -10)
	enfeites.add_child(t)
	_chegou.reset_size()
	_avisos.modulate.a = 0.0                    # um de cada vez no mesmo lugar
	_aviso.modulate.a = 0.0
	VilaPecas.entrar(_chegou, 0.6, 0.7)
	var some := _chegou.create_tween()
	some.tween_interval(6.5)
	some.tween_property(_chegou, "modulate:a", 0.0, 0.3)
	some.tween_callback(_chegou.hide)
	some.tween_property(_avisos, "modulate:a", 1.0, 0.2)
	some.parallel().tween_property(_aviso, "modulate:a", 1.0, 0.2)


## Jogando, em cima da barra; com uma tela aberta, no alto, onde as telas nao tem botao.
func _por_recado() -> void:
	var em_cima := not _area.visible
	_recado.set_anchors_preset(Control.PRESET_CENTER_TOP if em_cima else Control.PRESET_CENTER_BOTTOM)
	_recado.grow_vertical = Control.GROW_DIRECTION_END if em_cima else Control.GROW_DIRECTION_BEGIN
	_recado.offset_top = 26.0 if em_cima else -156.0
	_recado.offset_bottom = _recado.offset_top
	_recado.offset_left = 0.0
	_recado.offset_right = 0.0
	_recado.reset_size()


## Quebra a frase em linhas parecidas, para nao sobrar uma palavra sozinha no fim. Quem quebra e o jogo, e nao o Label:
## o Label que quebra sozinho so sabe a propria altura depois de desenhado, e o balao abria enorme.
static func _caber(l: Label, frase: String, largo := LARGO) -> void:
	var letra := l.get_theme_font(&"font")
	var tamanho := l.get_theme_font_size(&"font_size")
	var pronto: Array[String] = []
	for parte in frase.split("\n"):
		var linhas := _quebrar(parte, letra, tamanho, largo)
		var aperta := largo
		while linhas.size() > 1 and aperta > largo * 0.5:       # a menor largura que ainda da as mesmas linhas
			aperta -= 20.0
			var x := _quebrar(parte, letra, tamanho, aperta)
			if x.size() > linhas.size():
				break
			linhas = x
		pronto.append_array(linhas)
	l.text = "\n".join(pronto)


static func _quebrar(frase: String, letra: Font, tamanho: int, largo: float) -> Array[String]:
	var linhas: Array[String] = [""]
	for palavra in frase.split(" "):
		var junto := palavra if linhas[-1] == "" else linhas[-1] + " " + palavra
		if linhas[-1] != "" and letra.get_string_size(junto, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x > largo:
			linhas.append(palavra)
		else:
			linhas[-1] = junto
	return linhas


func pular(c: Control, quanto := 1.22) -> void:
	if _pulos.has(c) and _pulos[c]:
		_pulos[c].kill()
	c.pivot_offset_ratio = Vector2(0.5, 0.5)
	c.scale = Vector2.ONE * quanto
	_pulos[c] = create_tween()
	_pulos[c].tween_property(c, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ------------------------------------------------------------------ montar
func _fazer_topo() -> void:
	var l := HBoxContainer.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_constant_override(&"separation", 12)
	_area.add_child(l)
	_fichas = l
	_anel = Anel.new()
	_dia = Estilo.rotulo("", 30)
	_hoje = Estilo.icone("vila_festa", 50)
	_hoje.hide()
	l.add_child(_ficha([_anel, _dia, _hoje]))
	_moedas = Estilo.rotulo("0", 32)
	_moedas.custom_minimum_size.x = 44
	l.add_child(_ficha([Estilo.icone("moeda", 48), _moedas]))
	_mochila = Estilo.rotulo("0", 32)
	_mochila.custom_minimum_size.x = 24
	l.add_child(_ficha([Estilo.icone("mochila", 48), _mochila]))

	_de_cima("pausa", 52, 0, Estilo.CREME).pressed.connect(pausou.emit)
	_construir = _de_cima("construir", 68, 1, VilaPecas.MEL)
	_construir.pressed.connect(quis_construir.emit)
	_casas["construir"] = _construir
	_caderno = _de_cima("caderno", 66, 2, VilaPecas.MEL)
	_caderno.pressed.connect(_abriu_caderno)
	_casas["caderno"] = _caderno
	_bolinha = Panel.new()
	_bolinha.add_theme_stylebox_override(&"panel", Estilo.bola(Estilo.CORAL, 4))
	_bolinha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bolinha.position = Vector2(Estilo.TOQUE - 22, -8)
	_bolinha.size = Vector2(32, 32)
	_bolinha.hide()
	_caderno.add_child(_bolinha)


## Botao do canto de cima, contando da direita.
func _de_cima(icone: String, lado: float, qual: int, cor: Color) -> Button:
	var b := Estilo.botao("", cor)
	b.material = VilaPecas.massa()
	b.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	b.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	b.offset_right = -qual * (Estilo.TOQUE + 16)
	b.offset_left = b.offset_right - Estilo.TOQUE
	_por_no_meio(b, Estilo.icone(icone, lado))
	_area.add_child(b)
	return b


func _ficha(coisas: Array) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 34, 6, 14))
	p.material = VilaPecas.massa()
	p.custom_minimum_size.y = 76
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := HBoxContainer.new()
	l.add_theme_constant_override(&"separation", 10)
	p.add_child(l)
	for c: Control in coisas:
		c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(c)
	return p


## A barra termina ao lado do botao pequeno, do lado do polegar.
func _fazer_barra() -> void:
	_rola = ScrollContainer.new()
	_rola.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_rola.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_rola.scroll_deadzone = 18
	_rola.clip_contents = false
	_rola.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_area.add_child(_rola)
	# rolar tira o dedo do botao sem avisar, e a Godot engoliria o proximo `button_down` dele
	_rola.scroll_started.connect(func() -> void:
		for b in _barra.get_children():
			b.notification(Control.NOTIFICATION_FOCUS_EXIT))
	_barra.add_theme_constant_override(&"separation", JUNTO)
	_barra.mouse_filter = Control.MOUSE_FILTER_PASS
	_rola.add_child(_barra)
	_encher_barra()


## Enxada, machado e as sementes da estacao. So refaz quando a estacao muda.
func _encher_barra() -> void:
	var e := Calendario.estacao(mundo.relogio.dia) if mundo != null else -1
	if _barra.get_child_count() > 0 and e == _estacao:
		return
	_estacao = e
	VilaPecas.esvaziar(_barra)
	var ids: Array[String] = FERRAMENTAS.duplicate()
	if mundo != null:
		for c in mundo.da_estacao():
			ids.append(c.id)
	for id: String in _contas:
		_casas.erase(id)
	for id in FERRAMENTAS:
		_casas.erase(id)
	_contas.clear()
	for id in ids:
		var ferramenta: bool = id in FERRAMENTAS
		if not ferramenta and id == ids[FERRAMENTAS.size()]:
			var vao := Control.new()
			vao.custom_minimum_size.x = VAO - JUNTO
			vao.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_barra.add_child(vao)
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.custom_minimum_size = Vector2(CASA, CASA)
		b.material = VilaPecas.massa()
		_por_no_meio(b, Estilo.icone(id if ferramenta else "semente_" + id, 84))
		if not ferramenta:
			_contas[id] = VilaPecas.ficha("0", 27)
			b.add_child(_contas[id])
		# escolher na hora em que o dedo encosta, sem esperar soltar; quando a barra rola, so ao soltar
		(b.button_down if ids.size() <= CABEM else b.pressed).connect(escolheu.emit.bind(id))
		Estilo.com_som(b, "escolher")
		_barra.add_child(b)
		_casas[id] = b
	var largo := mini(ids.size(), CABEM) * (CASA + JUNTO) - JUNTO + (VAO if ids.size() > FERRAMENTAS.size() else 0)
	_rola.clip_contents = ids.size() > CABEM
	_rola.offset_right = -14.0 - BOTAO - 18.0 - SEGUNDA - 22.0
	_rola.offset_left = _rola.offset_right - largo
	_rola.offset_top = -CASA - 4.0
	_rola.offset_bottom = -4.0
	if mundo != null:
		for id in _contas:
			_contar(id, mundo.economia.sementes[id])
	if _escolha != "":
		mostrar_escolha(_escolha)


func _fazer_acao() -> void:
	_acao = Estilo.redondo(Estilo.CORAL, BOTAO)
	_acao.material = VilaPecas.massa()
	_acao.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_acao.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_acao.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_acao.offset_right = -14
	_acao.offset_left = -14 - BOTAO
	_acao.offset_bottom = -10
	_acao.offset_top = -10 - BOTAO
	_acao.button_down.connect(apertou.emit)
	_acao.button_up.connect(soltou.emit)
	Estilo.soltar_ao_sumir(_acao)
	_area.add_child(_acao)
	_acao_icone = Estilo.icone("mao", 104)
	_por_no_meio(_acao, _acao_icone)
	_acao_icone.offset_top -= 22
	_acao_icone.offset_bottom -= 22
	_acao_nome = Estilo.rotulo("", 30, Color.WHITE)
	_acao_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_acao_nome.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_acao_nome.offset_top = -78
	_acao_nome.offset_bottom = -30
	_acao_nome.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_acao_nome.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_acao_nome.add_theme_constant_override(&"line_spacing", -14)
	_acao.add_child(_acao_nome)
	_segunda = Estilo.redondo(VilaPecas.MEL, SEGUNDA)
	_segunda.material = VilaPecas.massa()
	_segunda.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_segunda.offset_right = -14 - BOTAO - 18
	_segunda.offset_left = _segunda.offset_right - SEGUNDA
	_segunda.offset_bottom = -150
	_segunda.offset_top = _segunda.offset_bottom - SEGUNDA
	_segunda.pressed.connect(apertou_segunda.emit)
	_area.add_child(_segunda)
	_segunda_icone = Estilo.icone("mao", 66)
	_por_no_meio(_segunda, _segunda_icone)
	_segunda_icone.offset_top -= 12
	_segunda_icone.offset_bottom -= 12
	_segunda_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_segunda_nome.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_segunda_nome.offset_top = -46
	_segunda_nome.offset_bottom = -12
	_segunda_nome.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_segunda.add_child(_segunda_nome)
	_segunda.hide()


func _fazer_avisos() -> void:
	# a dica no meio, abaixo dos botoes de cima; o aviso na linha deles, ou em cima da dica: assim nunca encostam em nada
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 10)
	v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH
	v.offset_top = TOPO
	_area.add_child(v)
	_chegou = VilaPecas.painel(Estilo.CREME, 14, 36, 8)
	_chegou.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_chegou.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_chegou.offset_left = 117                   # o meio do que sobra entre as fichas e os botoes
	_chegou.offset_right = 117
	_chegou.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chegou.hide()
	_area.add_child(_chegou)
	_avisos = v
	_aviso_texto = Estilo.rotulo("", 27, Color.WHITE)
	_aviso = _ficha([Estilo.icone("farelo", 54), _aviso_texto])
	_aviso.add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CORAL, 34, 6, 16))
	_aviso.hide()
	_area.add_child(_aviso)
	for c: Control in [_fichas, _area, _aviso]: # o dinheiro cresceu, a tela mudou, ou a frase
		c.resized.connect(_por_aviso)
	_dica_texto = Estilo.rotulo("", 28)
	_dica = _balao(_dica_texto, VilaPecas.PAPEL)
	_dica.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(_dica)

	_recado_texto = Estilo.rotulo("", 28)
	_recado = _balao(_recado_texto, Estilo.CREME)
	_recado.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_recado.z_index = 5
	raiz.add_child(_recado)                     # fora da area dos controles: tem que aparecer com painel aberto


func _balao(texto: Label, cor: Color) -> PanelContainer:
	var p := VilaPecas.painel(cor, 26, 32, 6)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	texto.add_theme_constant_override(&"line_spacing", -6)
	p.add_child(texto)
	p.hide()
	return p


func _fazer_cortina() -> void:
	_cortina.color = Color("241a2e")
	_cortina.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cortina.hide()
	_cortina_texto = Estilo.rotulo("", 54, Estilo.CREME)
	_cortina_texto.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cortina_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cortina_texto.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_cortina.add_child(_cortina_texto)
	_cortina.z_index = 10
	raiz.add_child(_cortina)


static func _por_no_meio(pai: Control, c: Control) -> void:
	pai.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER)


class Rumo extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_circle(Vector2.ZERO, 38, Estilo.CREME, true, -1, true)
		# com cabo: um triangulo sozinho, girado, parece apontar para qualquer um dos tres cantos
		draw_colored_polygon(PackedVector2Array([Vector2(25, 0), Vector2(3, -19), Vector2(3, 19)]), Estilo.CORAL)
		draw_rect(Rect2(-20, -7.5, 24, 15), Estilo.CORAL)


## O relogio do dia: um anel que enche, com sol ou lua no meio.
class Anel extends Control:
	var _parte := 0.0
	var _noite := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(54, 54)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func mostrar(parte: float, noite: float) -> void:
		# so redesenha quando muda o bastante para aparecer
		if absf(parte - _parte) < 0.004 and absf(noite - _noite) < 0.05:
			return
		_parte = parte
		_noite = noite
		queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		draw_arc(c, 22, 0, TAU, 40, Estilo.BORDA, 9, true)
		var cor := Color("f2b632").lerp(Estilo.AZUL, _noite)
		if _parte > 0.01:
			draw_arc(c, 22, -PI / 2, -PI / 2 + TAU * _parte, 40, cor, 9, true)
		draw_circle(c, 11, cor, true, -1, true)
		if _noite > 0.5:
			draw_circle(c + Vector2(5, -4), 9, Estilo.CREME, true, -1, true)
