extends Node
## O relogio do stop motion. Todo mundo que se mexe troca de pose junto com ele.
## O jogo continua liso: so a pose anda em passos.

signal bateu(n: int)

var por_segundo := 12.0
var n := 0
var _resto := 0.0


func _process(delta: float) -> void:
	for i in avancar(delta):
		n += 1
		RenderingServer.global_shader_parameter_set(&"pose", float(n % 1024))
		bateu.emit(n)


## Quantas poses cabem neste quadro. No maximo 3, para um engasgo nao virar uma enxurrada de poses.
func avancar(delta: float) -> int:
	_resto += delta * por_segundo
	var quantas := int(_resto)
	_resto -= quantas
	return mini(quantas, 3)
