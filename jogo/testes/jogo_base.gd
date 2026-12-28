extends "res://testes/base.gd"
## Abre o jogo de verdade e mexe nele. Usado pelos testes de jogo e de telas.

var jogo: Node3D


func _abrir(do_zero := true) -> void:
	if do_zero:
		Salvamento.new().apagar()
	Compasso.por_segundo = 12.0
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(3)


func _fechar() -> void:
	Input.action_release(&"ui_right"); Input.action_release(&"ui_left"); Input.action_release(&"ui_up"); Input.action_release(&"ui_down")
	jogo.free()


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## Anda ate um ponto, como quem empurra o direcional.
func _ir(para: Vector2, perto := 0.12, limite := 900) -> bool:
	for i in limite:
		var d: Vector2 = para - jogo.heroi.lugar()
		if d.length() < perto:
			_empurrar(Vector2.ZERO)
			return true
		_empurrar(d.normalized() * clampf(d.length() * 2.0, 0.35, 1.0))
		await get_tree().process_frame
	_empurrar(Vector2.ZERO)
	return false


func _empurrar(d: Vector2) -> void:
	for par: Array in [[&"ui_right", d.x], [&"ui_left", -d.x], [&"ui_down", d.y], [&"ui_up", -d.y]]:
		if par[1] > 0.0:
			Input.action_press(par[0], par[1])
		else:
			Input.action_release(par[0])


func _tocar() -> void:
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(2)
	while jogo.heroi.ocupado():
		await get_tree().process_frame
	await _quadros(2)
