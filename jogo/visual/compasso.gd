extends Node
## O relogio do stop motion. Todo mundo que se mexe troca de pose junto com ele.
## O jogo continua liso: so a pose anda em passos.

signal bateu(n: int)

var por_segundo := 12.0
var n := 0
var _resto := 0.0
var _calado := false                            ## trocando de cena: ninguem muda de pose


## Troca a cena inteira. Use sempre esta, e nao a da Godot: ela tira a cena velha da tela num quadro e so apaga no outro. Uma batida
## entre os dois faz gente que ja saiu procurar a camera, e no motor final (o do APK) isso fecha o jogo. Foi o defeito do 0.3.0.
func trocar_cena(caminho: String) -> void:
	_calado = true
	if get_tree().change_scene_to_file(caminho) == OK:
		await get_tree().scene_changed
	_calado = false


func _process(delta: float) -> void:
	if _calado:
		return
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
