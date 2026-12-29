class_name MovelChao
extends Cenario
## Por onde da para andar dentro do quarto. Toma o lugar do `Cenario` do personagem enquanto ele esta em casa.
## Nada aqui aparece: quem desenha e o `MovelQuarto`.

const BEIRA := 0.34                             ## da parede ate o meio da pessoa
## Quanto cada movel barra, do meio ate a beirada. O que falta barra o quadrado quase inteiro
const MEIA := {"cadeira": Vector2(0.24, 0.24), "luminaria": Vector2(0.14, 0.14), "planta_sala": Vector2(0.2, 0.2), "radio": Vector2(0.28, 0.24), "bau": Vector2(0.36, 0.28), "aquario": Vector2(0.32, 0.26),
	"mesa_jantar": Vector2(0.36, 0.36), "cama": Vector2(0.4, 0.42)}

var casa: Casa
var origem := Vector2.ZERO                      ## o meio do quarto, no mundo
var cama_no_chao := Casa.NADA                   ## onde esta o colchonete, enquanto nao ha cama


func andar(de: Vector2, para: Vector2) -> Vector2:
	var p := livre(para, 0.24)
	return de if dentro(p, 0.18) else p


func livre(p: Vector2, raio := 0.24) -> Vector2:
	var l := p - origem
	for vez in 3:
		l = _no_quarto(l)
		var mexeu := false
		for r in _barram(l):
			var d := l - r.get_center()
			var m := r.size * 0.5 + Vector2(raio, raio)
			if absf(d.x) >= m.x or absf(d.y) >= m.y:
				continue
			if m.x - absf(d.x) < m.y - absf(d.y):
				d.x = m.x if d.x >= 0.0 else -m.x
			else:
				d.y = m.y if d.y >= 0.0 else -m.y
			l = r.get_center() + d
			mexeu = true
		if not mexeu:
			break
	return l + origem


func dentro(p: Vector2, folga := 0.18) -> bool:
	var l := p - origem
	if not _no_quarto(l).is_equal_approx(l):
		return true
	return _barram(l).any(func(r: Rect2) -> bool: return r.grow(folga).has_point(l))


func vaga(p: Vector2) -> Vector2:
	var melhor := origem + MovelQuarto.PORTA
	var perto := INF
	for y in Casa.TAMANHO.y:
		for x in Casa.TAMANHO.x:
			var q := Vector2i(x, y)
			var c := MovelPecas.meio(q) + origem
			if casa.pisa(q) and q != cama_no_chao and c.distance_squared_to(p) < perto:
				perto = c.distance_squared_to(p)
				melhor = c
	return melhor


func _no_quarto(l: Vector2) -> Vector2:
	var m := MovelQuarto.TAMANHO * 0.5 - Vector2(BEIRA, BEIRA)
	return l.clamp(Vector2(-m.x, -m.y + 0.12), m)


## Os moveis nos nove quadrados em volta deste ponto.
func _barram(l: Vector2) -> Array[Rect2]:
	var r: Array[Rect2] = []
	var q := MovelPecas.quadrado(l)
	for y in range(q.y - 1, q.y + 2):
		for x in range(q.x - 1, q.x + 2):
			var s := Vector2i(x, y)
			var m: Dictionary = casa.moveis.get(s, {})
			if m.is_empty() and s != cama_no_chao:
				continue
			var meia: Vector2 = MEIA.get(m.get("id", "cama"), Vector2(0.42, 0.42))
			if int(m.get("giro", 0)) % 2 == 1:
				meia = Vector2(meia.y, meia.x)
			r.append(Rect2(MovelPecas.meio(s) - meia, meia * 2.0))
	return r


# o quarto nao tem terra, estacao nem mato: o que mais o jogo pergunta ao cenario nao muda nada aqui
func limpar_mato(_q: Vector2i) -> void:
	pass
