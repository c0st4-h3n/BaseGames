class_name FazendaCanteiros
extends Control
## A roca vista de cima, quadradinho por quadradinho: aberto, comprado, o proximo lote e a terra que ainda esta seca.

const TERRA := Color("a8704a")
const SULCO := Color("8a5836")
const CLARA := Color("e3bd8c")
const SECA := Color("dccbb0")
const POR_LINHA := 16

var total := 96
var abertos := 0
var comprados := 0
var cabem := 0                                  ## com as terras vivas de hoje
var lote := 0
var _novos := 0                                 ## os que acabaram de ser comprados pulam
var _pulo := 1.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func mostrar(a: int, c: int, m: int, proximo: int, todos: int) -> void:
	_novos = maxi(c - comprados, 0) if comprados > 0 else 0
	abertos = a
	comprados = c
	cabem = m
	lote = proximo
	total = maxi(todos, c)
	if _novos > 0:
		_pulo = 0.0
		var t := create_tween()
		t.tween_method(func(k: float) -> void:
			_pulo = k
			queue_redraw(), 0.0, 1.0, 0.45)
	queue_redraw()


func lado() -> float:
	var linhas := ceilf(float(total) / POR_LINHA)
	return minf(size.x / POR_LINHA, size.y / linhas)


## O meio de um quadrado, na tela.
func onde(i: int) -> Vector2:
	return global_position + _canto() + Vector2(i % POR_LINHA + 0.5, i / POR_LINHA + 0.5) * lado()


func _canto() -> Vector2:
	var linhas := ceilf(float(total) / POR_LINHA)
	return (size - Vector2(POR_LINHA, linhas) * lado()) * 0.5


func _draw() -> void:
	var l := lado()
	var canto := _canto()
	for i in total:
		var c := canto + Vector2(i % POR_LINHA + 0.5, i / POR_LINHA + 0.5) * l
		var k := 0.86
		var nasce := i - (comprados - _novos)
		if nasce >= 0 and i < comprados and _pulo < 1.0:
			var p := clampf(_pulo * 1.6 - 0.6 * nasce / _novos, 0.0, 1.0)
			k *= p * (1.0 + 0.6 * sin(p * PI))
		var r := Rect2(c - Vector2.ONE * l * k * 0.5, Vector2.ONE * l * k)
		if i < abertos:
			_caixa(r, TERRA, l)
			for s: float in [0.32, 0.6]:
				draw_line(r.position + Vector2(r.size.x * 0.2, r.size.y * s), r.position + Vector2(r.size.x * 0.8, r.size.y * s), SULCO, l * 0.09, true)
		elif i < comprados:
			_caixa(r, CLARA, l)
		elif i < comprados + lote:
			var s := VilaPecas.liso(Color(VilaPecas.MEL, 0.9), int(l * 0.22))
			s.set_border_width_all(int(maxf(3.0, l * 0.07)))
			s.border_color = VilaPecas.OURO
			draw_style_box(s, r)
			draw_line(c - Vector2(l * 0.17, 0), c + Vector2(l * 0.17, 0), VilaPecas.OURO, l * 0.1, true)
			draw_line(c - Vector2(0, l * 0.17), c + Vector2(0, l * 0.17), VilaPecas.OURO, l * 0.1, true)
		else:
			draw_style_box(VilaPecas.liso(Color(SECA, 0.75 if i < cabem else 0.42), int(l * 0.22)), r)
			if i >= cabem:                      # rachada: so com terra nova
				draw_polyline(PackedVector2Array([c + Vector2(-0.22, -0.16) * l, c + Vector2(-0.02, -0.02) * l, c + Vector2(-0.06, 0.2) * l]), Color(SULCO, 0.3), l * 0.045, true)
				draw_line(c + Vector2(-0.02, -0.02) * l, c + Vector2(0.2, -0.1) * l, Color(SULCO, 0.3), l * 0.045, true)


func _caixa(r: Rect2, cor: Color, l: float) -> void:
	var s := VilaPecas.liso(cor, int(l * 0.22))
	s.border_width_bottom = int(l * 0.09)
	s.border_color = cor.darkened(0.18)
	draw_style_box(s, r)
