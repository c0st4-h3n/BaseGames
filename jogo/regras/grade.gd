class_name Grade
extends RefCounted
## O mapa em quadrados de 1 metro. Diz o que ocupa cada um e converte de metro para quadrado.

const TAMANHO := Vector2i(32, 24)

var _fixo := PackedByteArray()                  ## 1 = casa, arvore, lago... 2 = so para passar


func _init() -> void:
	_fixo.resize(TAMANHO.x * TAMANHO.y)


static func centro(q: Vector2i) -> Vector2:
	return Vector2(q) - Vector2(TAMANHO) * 0.5 + Vector2(0.5, 0.5)


static func quadrado(p: Vector2) -> Vector2i:
	return Vector2i((p + Vector2(TAMANHO) * 0.5).floor())


static func dentro(q: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, TAMANHO).has_point(q)


func livre(q: Vector2i) -> bool:
	return dentro(q) and _fixo[q.y * TAMANHO.x + q.x] == 0


func fechar(q: Vector2i) -> void:
	if dentro(q):
		_fixo[q.y * TAMANHO.x + q.x] = 1


## Frente do caixote e do laboratorio: fica livre para a pessoa. Esteira pode, porque da para andar por cima.
func reservar(q: Vector2i) -> void:
	if dentro(q) and _fixo[q.y * TAMANHO.x + q.x] == 0:
		_fixo[q.y * TAMANHO.x + q.x] = 2


func reservado(q: Vector2i) -> bool:
	return dentro(q) and _fixo[q.y * TAMANHO.x + q.x] == 2


## Fecha todo quadrado que encosta num retangulo girado.
func fechar_area(meio: Vector2, meia: Vector2, giro: float, folga := 0.42) -> void:
	var alcance := Vector2.ONE * (meia.length() + 1.0)
	var a := quadrado(meio - alcance)
	var b := quadrado(meio + alcance)
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			var l := (centro(Vector2i(x, y)) - meio).rotated(giro).abs() - meia
			if l.x < folga and l.y < folga:
				fechar(Vector2i(x, y))
