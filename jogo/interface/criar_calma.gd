class_name CriarCalma
extends Timer
## Dedo nervoso: quando o que esta embaixo do dedo muda (Comprar vira Guardar, a tela abre ou fecha), os toques seguintes ali
## mesmo nao valem. Voltam a valer quando o dedo vai a outro lugar, ou depois de descansar um instante.

const DESCANSO := 0.35
const PERTO := 80.0                             ## ate aqui e o mesmo lugar

var so_em: Control                              ## so os toques que cairiam aqui. Vazio: qualquer um
var _dedo := Vector2.INF                        ## o ultimo toque
var _qual := 0
var _onde := Vector2.INF


func _init() -> void:
	one_shot = true
	wait_time = DESCANSO


## O que esta embaixo do dedo acabou de mudar.
func comecar() -> void:
	_onde = _dedo
	start()


func _input(e: InputEvent) -> void:
	if not (e is InputEventScreenTouch or e is InputEventMouseButton) or not e.pressed:
		return
	var foi: bool = e is InputEventScreenTouch and e.index == _qual
	_dedo = e.position
	if e is InputEventScreenTouch:
		_qual = e.index
	if is_stopped():
		return
	if _dedo.distance_to(_onde) >= PERTO:
		if foi:
			stop()
	elif so_em == null or so_em.get_global_rect().has_point(_dedo):
		get_viewport().set_input_as_handled()
		start()
