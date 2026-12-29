class_name VilaChuva
extends Control
## Coracoes, folhas ou petalas de massa que pulam de um ponto e caem. E massa: anda em 12 poses por segundo. Some sozinha.

var _coisas: Array[Dictionary] = []
var _bate := 0


## `figuras` = nomes de Acervo.figura. `onde` em pontos da tela.
static func soltar(pai: Control, figuras: Array, onde: Vector2, n := 14, forca := 1.0, lado := 46.0) -> VilaChuva:
	var c := VilaChuva.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.z_index = 15
	for i in n:
		var a := -PI * 0.5 + (float(i) / maxi(n - 1, 1) - 0.5) * 2.6 + randf_range(-0.15, 0.15)
		c._coisas.append({t = Acervo.figura(figuras[i % figuras.size()]), p = Vector2.ZERO, v = Vector2(cos(a), sin(a)) * randf_range(26.0, 46.0) * forca,
			g = randf_range(-0.6, 0.6), r = randf_range(-0.5, 0.5), l = lado * randf_range(0.6, 1.15)})
	pai.add_child(c)
	c.global_position = onde
	Compasso.bateu.connect(c._bateu)
	c.queue_redraw()
	return c


func _bateu(_n: int) -> void:
	_bate += 1
	if _bate > 20:
		queue_free()
		return
	for x in _coisas:
		x.p += x.v
		x.v = x.v * 0.94 + Vector2(0, 5.0)
		x.r += x.g * 0.4
	modulate.a = clampf((21 - _bate) / 6.0, 0.0, 1.0)
	queue_redraw()


func _draw() -> void:
	for x in _coisas:
		draw_set_transform(x.p, x.r)
		draw_texture_rect(x.t, Rect2(-Vector2.ONE * x.l * 0.5, Vector2.ONE * x.l), false)
	draw_set_transform(Vector2.ZERO)
