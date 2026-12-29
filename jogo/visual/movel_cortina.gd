class_name MovelCortina
extends CanvasLayer
## O corte de entrar e sair de casa: fecha em volta da pessoa, troca o lugar no escuro e abre de novo. Tudo em poses.

const FECHA: Array[float] = [1.15, 0.72, 0.44, 0.24, 0.10, 0.0]
const ABRE: Array[float] = [0.0, 0.12, 0.30, 0.58, 1.0, 1.6]

var fechando := false
var _k := -1
var _no_escuro := Callable()
var _onde := Callable()                         ## de onde sai o buraco, em pontos da tela
var _pano := ColorRect.new()
var _tinta := ShaderMaterial.new()


func _init() -> void:
	layer = 0                                   # por baixo dos controles, que estao na camada 1
	_tinta.shader = load("res://visual/movel_cortina.gdshader")
	_pano.material = _tinta
	_pano.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pano.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_pano)
	hide()


func passar(onde: Callable, no_escuro: Callable) -> void:
	_onde = onde
	_no_escuro = no_escuro
	fechando = true
	_k = 0
	_por(FECHA[0])
	show()


func parar() -> void:
	_k = -1
	fechando = false
	_no_escuro = Callable()
	hide()


## Uma pose. Falso quando acabou.
func mexer(n: int) -> bool:
	if _k < 0:
		return false
	_k += 1
	_tinta.set_shader_parameter(&"torto", float(n % 97))
	if fechando:
		if _k < FECHA.size():
			_por(FECHA[_k])
			return true
		fechando = false
		_k = 0
		_por(0.0)
		if _no_escuro.is_valid():
			_no_escuro.call()
		return true
	if _k < ABRE.size():
		_por(ABRE[_k])
		return true
	parar()
	return false


func _por(raio: float) -> void:
	var tela := get_viewport().get_visible_rect().size
	_tinta.set_shader_parameter(&"tela", tela)
	_tinta.set_shader_parameter(&"centro", (_onde.call() as Vector2) / tela)
	_tinta.set_shader_parameter(&"raio", raio)
