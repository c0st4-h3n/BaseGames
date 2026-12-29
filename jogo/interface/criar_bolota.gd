class_name CriarBolota
extends Button
## Amostra de cor: uma bolota de massa num botao grande. A escolhida cresce e ganha um aro.

const LADO := 96.0

static var _tinta: ShaderMaterial

var cor := Color.WHITE
var indice := -1
var _massa := ColorRect.new()
var _aro := Panel.new()
var _escolhida := false


static func tinta() -> ShaderMaterial:
	if _tinta == null:
		_tinta = ShaderMaterial.new()
		_tinta.shader = load("res://interface/criar_bolota.gdshader")
		_tinta.set_shader_parameter(&"relevo", load("res://arte/massa_normal.png"))
	return _tinta


func _init(de: Color, i: int, lado := LADO) -> void:
	cor = de
	indice = i
	flat = true
	focus_mode = Control.FOCUS_NONE
	mouse_filter = Control.MOUSE_FILTER_PASS
	custom_minimum_size = Vector2(lado, lado)
	for e: StringName in [&"normal", &"hover", &"pressed", &"disabled", &"focus"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())
	var s := StyleBoxFlat.new()
	s.bg_color = Color.TRANSPARENT
	s.set_corner_radius_all(200)
	s.corner_detail = 20
	s.set_border_width_all(7)
	s.border_color = Estilo.CORAL
	_aro.add_theme_stylebox_override(&"panel", s)
	_aro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_aro.hide()
	add_child(VilaPecas.cheio(_aro, Vector4.ONE))
	_massa.material = tinta()
	_massa.self_modulate = cor
	_massa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(VilaPecas.cheio(_massa, Vector4.ONE * lado * 0.12))
	button_down.connect(func() -> void: Som.tocar("escolher", -4.0))


func pintar(de: Color) -> void:
	cor = de
	_massa.self_modulate = de


func escolher(sim: bool) -> void:
	if sim == _escolhida:
		return
	_escolhida = sim
	_aro.visible = sim
	if sim and is_visible_in_tree():
		VilaPecas.pular(_massa, 1.25)
