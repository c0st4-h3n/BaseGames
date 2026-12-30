class_name VizinhoBalao
extends CanvasLayer
## A frase curta de um parente, num balao em cima dele. Nao para o jogo nem pede toque: aparece, tagarela, e some sozinha.
## Vai atras da cabeca quadro a quadro, como toda a interface, para nao tremer contra a camera; so o surgir e em poses.
##
## dizer(quem, texto, segundos)   troca a frase na hora, se ja havia outra
## calar()                        some

const LARGO := 430.0                            ## em pontos da tela de 1600: duas linhas, no maximo tres
const BICO := 20.0
const SURGE := [0.5, 0.86, 1.09, 0.97, 1.0]
const SOME := [1.05, 0.6]
const BORDA := 26.0                             ## ate onde chega perto da beira da tela

var _quem: Vizinho
var _texto := Estilo.rotulo("", 28)
var _painel := PanelContainer.new()
var _bico := Bico.new()
var _caixa := Control.new()                     ## a ponta do bico e a origem: cresce a partir dela
var _frase := ""
var _k := -1
var _sai := -1
var _ate := 0
var _letras := 0.0
var _por_batida := 2.5


func _init() -> void:
	layer = 0                                   # por baixo dos botoes
	_caixa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caixa.theme = Estilo.tema()
	add_child(_caixa)
	_painel.add_theme_stylebox_override(&"panel", Estilo.caixa(Estilo.CREME, 28, 6, 22))
	_painel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_texto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painel.add_child(_texto)
	_caixa.add_child(_painel)
	_caixa.add_child(_bico)
	hide()
	set_process(false)


func _ready() -> void:
	Compasso.bateu.connect(_bateu)


func dizer(quem: Vizinho, texto: String, segundos: float) -> void:
	_quem = quem
	_frase = texto
	_texto.text = _em_linhas(texto)
	_painel.reset_size()
	_letras = 0.0
	_texto.visible_characters = 0
	_por_batida = texto.length() / maxf(segundos * Compasso.por_segundo * 0.92, 1.0)
	_k = 0
	_sai = -1
	_ate = int((segundos + clampf(texto.length() * 0.035, 1.2, 3.2)) * Compasso.por_segundo)
	_caixa.scale = Vector2.ONE * float(SURGE[0])
	show()
	set_process(true)
	_process(0.0)


func calar() -> void:
	if visible and _sai < 0:
		_sai = 0


func falando() -> bool:
	return visible and _sai < 0


func quem() -> Vizinho:
	return _quem if visible else null


func texto() -> String:
	return _frase


## Quebra em linhas do mesmo tanto, e nao uma cheia e um resto.
func _em_linhas(texto: String) -> String:
	var fonte := _texto.get_theme_font(&"font")
	var corpo := _texto.get_theme_font_size(&"font_size")
	var mede := func(t: String) -> float: return fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, corpo).x
	var inteira: float = mede.call(texto)
	var cabe := inteira / ceilf(inteira / LARGO)
	var linhas: PackedStringArray = [""]
	for palavra in texto.split(" "):
		var tenta := (linhas[-1] + " " + palavra).strip_edges()
		if linhas[-1] != "" and (mede.call(linhas[-1]) >= cabe * 0.96 or mede.call(tenta) > LARGO + 40.0):
			linhas.append(palavra)
		else:
			linhas[-1] = tenta
	return "\n".join(linhas)


func _bateu(_n: int) -> void:
	if not visible:
		return
	if _sai >= 0:
		if _sai >= SOME.size():
			hide()
			set_process(false)
			return
		_caixa.scale = Vector2.ONE * float(SOME[_sai])
		_sai += 1
		return
	_k += 1
	_caixa.scale = Vector2.ONE * float(SURGE[mini(_k, SURGE.size() - 1)])
	_letras += _por_batida
	_texto.visible_characters = -1 if _letras >= _texto.text.length() else int(_letras)
	if _k >= _ate:
		calar()


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not is_instance_valid(_quem) or not _quem.visible or camera.is_position_behind(_quem.topo()):
		hide()
		set_process(false)
		return
	var tela := get_viewport().get_visible_rect().size
	var p := camera.unproject_position(_quem.topo() + Vector3(0, 0.1, 0))
	var t := _painel.size
	p.y = maxf(p.y, t.y + BICO + BORDA)
	_caixa.position = p
	var x := clampf(p.x - t.x * 0.5, BORDA, maxf(BORDA, tela.x - BORDA - t.x)) - p.x
	_painel.position = Vector2(x, -BICO - t.y)
	_bico.position = Vector2(clampf(0.0, x + 40.0, x + t.x - 40.0), -BICO - 7.0)


class Bico extends Control:
	func _draw() -> void:
		draw_colored_polygon(PackedVector2Array([Vector2(-17, 0), Vector2(17, 0), Vector2(6, 19), Vector2(1, 27), Vector2(-3, 21)]), Estilo.BORDA)
		draw_colored_polygon(PackedVector2Array([Vector2(-16, -3), Vector2(16, -3), Vector2(4, 15), Vector2(1, 19), Vector2(-3, 14)]), Estilo.CREME)
