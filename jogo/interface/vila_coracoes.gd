class_name VilaCoracoes
extends Control
## A amizade: cinco coracoes. O da vez enche de baixo para cima conforme os pontos.

var lado := 48.0
var junto := 4.0
var _cheios := 0.0                              ## 2.4 = dois inteiros e quase metade do terceiro
var _pulo := -1                                 ## o coracao que esta pulando
var _alto := 0.0
var _anda: Tween


func _init(tamanho := 48.0, espaco := 4.0) -> void:
	lado = tamanho
	junto = espaco
	custom_minimum_size = Vector2(lado * 5 + junto * 4, lado)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Quanto da para ver: o nivel inteiro mais a parte do proximo.
static func quanto(vila: Vila, id: String) -> float:
	var p := vila.para_subir(id)
	return vila.nivel(id) + (float(p.tenho) / p.de if p.de > 0 else 0.0)


func mostrar(cheios: float, devagar := false) -> void:
	if _anda != null:
		_anda.kill()
	_alto = 0.0
	if not devagar or not is_inside_tree():
		_cheios = cheios
		queue_redraw()
		return
	_pulo = clampi(floori(cheios - 0.001), 0, 4)
	_anda = create_tween()
	_anda.tween_method(_encher, _cheios, cheios, 0.55).set_trans(Tween.TRANS_SINE)
	_anda.parallel().tween_method(func(k: float) -> void: _alto = sin(k * PI) * lado * 0.35, 0.0, 1.0, 0.3)
	_anda.tween_callback(func() -> void: _alto = 0.0; queue_redraw())


func _encher(v: float) -> void:
	_cheios = v
	queue_redraw()


func _draw() -> void:
	var cheio := Acervo.figura("vila_coracao")
	var vazio := Acervo.figura("vila_coracao_vazio")
	var t := cheio.get_size()
	for i in 5:
		var r := Rect2(i * (lado + junto), -_alto if i == _pulo else 0.0, lado, lado)
		var k := clampf(_cheios - i, 0.0, 1.0)
		if k < 1.0:
			draw_texture_rect(vazio, r, false)
		if k > 0.0:
			k = 1.0 if k >= 1.0 else 0.12 + k * 0.76  # o desenho nao encosta nas beiradas da figura
			draw_texture_rect_region(cheio, Rect2(r.position + Vector2(0, lado * (1.0 - k)), Vector2(lado, lado * k)), Rect2(0, t.y * (1.0 - k), t.x, t.y * k))
