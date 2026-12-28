class_name Recorte
extends MarginContainer
## Afasta a interface do furo da camera e da curva da tela.

const MINIMO := {left = 30.0, top = 24.0, right = 30.0, bottom = 24.0}
var _atual := {}


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_medir()
	get_viewport().size_changed.connect(_medir)
	# virar o celular de um lado para o outro muda o recorte sem mudar o tamanho, e nenhum sinal avisa
	var relogio := Timer.new()
	relogio.wait_time = 0.7
	relogio.autostart = true
	relogio.timeout.connect(_medir)
	add_child(relogio)


func _medir() -> void:
	var janela := Vector2(DisplayServer.window_get_size())
	var livre := Rect2(DisplayServer.get_display_safe_area())
	var escala := get_viewport().get_visible_rect().size / janela
	var m := MINIMO.duplicate()
	if OS.has_feature("mobile") and livre.has_area():
		m.left = maxf(m.left, livre.position.x * escala.x + 10)
		m.top = maxf(m.top, livre.position.y * escala.y + 10)
		m.right = maxf(m.right, (janela.x - livre.end.x) * escala.x + 10)
		m.bottom = maxf(m.bottom, (janela.y - livre.end.y) * escala.y + 10)
	if m == _atual:
		return
	_atual = m
	for lado: String in m:
		add_theme_constant_override("margin_" + lado, int(m[lado]))
