class_name FazendaAnel
extends Control
## Um anel de massa que enche de 0 a 1.

var quanto := 0.0:
	set(v):
		quanto = clampf(v, 0.0, 1.0)
		queue_redraw()


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	var meio := size * 0.5
	var raio := minf(size.x, size.y) * 0.5 - 9.0
	draw_circle(meio, raio + 7.0, VilaPecas.PAPEL)
	draw_arc(meio, raio, 0.0, TAU, 48, VilaPecas.APAGADO.lightened(0.35), 13.0, true)
	if quanto > 0.0:
		var fim := -PI * 0.5 + TAU * quanto
		draw_arc(meio, raio, -PI * 0.5, fim, maxi(6, int(48 * quanto)), Estilo.VERDE, 13.0, true)
		draw_circle(meio + Vector2.from_angle(-PI * 0.5) * raio, 6.5, Estilo.VERDE)
		draw_circle(meio + Vector2.from_angle(fim) * raio, 6.5, Estilo.VERDE)
