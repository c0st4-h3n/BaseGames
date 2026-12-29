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
	jogo.mundo.aparencia.feito = true           # a tela de criar o personagem tem o teste dela (criar.gd)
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


# ------------------------------------------------------------------ o dedo
## Encosta, arrasta e solta. Os pontos sao da tela de 1600 x 720.
func _dedo(pontos: Array, quadros := 6, dedo := 0) -> void:
	var escala := Vector2(DisplayServer.window_get_size()) / get_viewport().get_visible_rect().size
	_encostar(pontos[0] * escala, true, dedo)
	await _quadros(2)
	for i in range(1, pontos.size()):
		for k in quadros:
			var p: Vector2 = pontos[i - 1].lerp(pontos[i], (k + 1.0) / quadros)
			var e := InputEventScreenDrag.new()
			e.index = dedo
			e.position = p * escala
			e.relative = (pontos[i] - pontos[i - 1]) / quadros * escala
			Input.parse_input_event(e)
			await _quadros(1)
	_encostar(pontos[-1] * escala, false, dedo)
	await _quadros(3)


func _encostar(p: Vector2, desce: bool, dedo: int) -> void:
	var e := InputEventScreenTouch.new()
	e.index = dedo
	e.position = p
	e.pressed = desce
	Input.parse_input_event(e)


func _apertar(c: Control) -> void:
	_certo(c.is_visible_in_tree() and Rect2(Vector2.ZERO, Vector2(1600, 720)).encloses(c.get_global_rect()), "%s tem que estar inteiro na tela: %s" % [c.get("text"), c.get_global_rect()])
	_certo(not (c is Button and c.disabled), "%s tem que estar ligado" % c.get("text"))
	await _dedo([c.get_global_rect().get_center()])


## Dedo nervoso: toca `vezes` no mesmo lugar, dez vezes por segundo. O que aparecer embaixo do dedo no meio leva o toque.
func _nervoso(c: Control, vezes := 6) -> void:
	await _nervoso_em(c.get_global_rect().get_center(), vezes)


func _nervoso_em(p: Vector2, vezes := 6) -> void:
	for i in vezes:
		await _dedo([p])
		await _quadros(1)
	await _quadros(40)
